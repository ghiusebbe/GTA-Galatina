#!/usr/bin/env python3
"""
Converte un estratto di OpenStreetMap (.osm XML) nel formato letto da OsmTownBuilder.cs,
così un paese viene costruito con le sue VIE, PIAZZE, PARCHI, BINARI ed EDIFICI reali
invece della griglia procedurale.

1) Scarica i dati del paese dall'API ufficiale di OpenStreetMap (max 50.000 nodi per richiesta:
   per un paese intero scarica a riquadri, vedi --help di Tools/osm_download.py):

   python3 Tools/osm_download.py galatina 18.150 40.160 18.190 40.188 galatina.osm

2) Converti:

   python3 Tools/osm_to_salento.py galatina.osm galatina

   Crea Assets/Salento/Resources/Salento/towns/galatina.json. Il secondo argomento è l'id della città
   in world.json: da lì vengono presi il centro e il raggio (tutto ciò che è fuori dal raggio viene scartato,
   perché fra un paese e l'altro la mappa è in scala ridotta).

   Riempimento: in molti paesi salentini OSM ha le vie complete ma solo una parte degli edifici.
   Lo script aggiunge case a schiera lungo le vie vere dove OSM non ha nulla (kind = "procedurale").
   Per disattivarlo:  python3 Tools/osm_to_salento.py galatina.osm galatina --no-fill
   (il riempimento richiede numpy e pillow: pip install numpy pillow)

Dati © OpenStreetMap contributors, licenza ODbL: se pubblichi il gioco, cita la fonte nei crediti.
"""
import json
import math
import os
import random
import zlib
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")

ROAD_WIDTH = {
    "primary": 11, "secondary": 10, "tertiary": 9, "unclassified": 7, "residential": 7,
    "living_street": 5, "service": 4.5, "pedestrian": 6, "footway": 2.5, "track": 4, "trunk": 13,
}
SKIP_HIGHWAY = {"path", "steps", "cycleway", "bridleway", "construction", "proposed", "platform", "corridor", "elevator"}
AREA_KINDS = {  # tag -> tipo di superficie disegnata a terra
    ("place", "square"): "piazza",
    ("highway", "pedestrian"): "piazza",
    ("leisure", "park"): "parco",
    ("leisure", "garden"): "parco",
    ("landuse", "grass"): "parco",
    ("leisure", "pitch"): "campo",
    ("amenity", "parking"): "parcheggio",
}
CHURCH = {"church", "basilica", "chapel", "cathedral"}


FILL_STREETS = {"primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "pedestrian"}


def fill_frontage(ways, buildings, areas, keep_out, radius, seed):
    """Case a schiera generate lungo le vie, solo dove non c'è già niente (raster a 1 m)."""
    import numpy as np
    from PIL import Image, ImageDraw

    size = int(2 * radius + 60)
    off = size / 2

    def px(x, y):
        return (x + off, off - y)

    occ_img = Image.new("1", (size, size), 0)
    d = ImageDraw.Draw(occ_img)
    for w in ways:
        pts = [px(w["points"][i], w["points"][i + 1]) for i in range(0, len(w["points"]) - 1, 2)]
        width = w["width"] + (6 if w["kind"] == "rail" else 1.6)
        d.line(pts, fill=1, width=max(1, int(round(width))), joint="curve")
        r = width / 2
        for x, y in pts:  # giunti arrotondati
            d.ellipse([x - r, y - r, x + r, y + r], fill=1)
    for poly in [b["points"] for b in buildings] + [a["points"] for a in areas]:
        d.polygon([px(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1, outline=1)
    for (x, y, r) in keep_out:
        cx, cy = px(x, y)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=1)
    occ = np.array(occ_img, dtype=bool)

    rng = random.Random(seed)
    added = []
    for w in ways:
        kind = w["kind"]
        pts = [(w["points"][i], w["points"][i + 1]) for i in range(0, len(w["points"]) - 1, 2)]
        if len(pts) < 2:
            continue
        mid_dist = min(math.hypot(x, y) for x, y in pts) / radius
        # nel centro storico molti vicoli sono mappati come pedonali / footway / service
        if kind not in FILL_STREETS and not (kind in ("footway", "service") and mid_dist < 0.45):
            continue
        # lunghezza cumulata, per camminare lungo tutta la via anche se è fatta di tratti cortissimi
        cum = [0.0]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            cum.append(cum[-1] + math.hypot(bx - ax, by - ay))
        total = cum[-1]
        if total < 6:
            continue

        def at(t):
            i = max(0, min(len(pts) - 2, next((k for k in range(len(cum) - 1) if cum[k + 1] >= t), len(cum) - 2)))
            seg = max(cum[i + 1] - cum[i], 1e-6)
            u = (t - cum[i]) / seg
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            return ax + (bx - ax) * u, ay + (by - ay) * u, (bx - ax) / seg, (by - ay) / seg

        half = max(w["width"], 3.0) / 2 + 0.8  # marciapiede
        for side in (1, -1):
            t = rng.uniform(0, 3)
            while t < total - 4:
                x0_, y0_, _, _ = at(t)
                dist = math.hypot(x0_, y0_) / radius
                centro = dist < 0.45
                wlot = rng.uniform(6, 10.5) if centro else rng.uniform(8, 13)
                wlot = min(wlot, total - t)
                depth = rng.uniform(12, 18) if centro else rng.uniform(8.5, 12)
                t0, t1 = t, t + wlot
                t += wlot
                if dist > 1.0 or rng.random() > (0.98 - 0.45 * dist):
                    continue
                # orientamento del lotto: direzione media fra inizio e fine
                ax, ay, _, _ = at(t0)
                bx, by, _, _ = at(t1)
                L = math.hypot(bx - ax, by - ay)
                if L < 4:
                    continue
                dx, dy = (bx - ax) / L, (by - ay) / L
                nx, ny = -dy * side, dx * side
                corners = [(ax + nx * half, ay + ny * half), (bx + nx * half, by + ny * half),
                           (bx + nx * (half + depth), by + ny * (half + depth)), (ax + nx * (half + depth), ay + ny * (half + depth))]
                # per il controllo il lotto è ristretto di ~0.5 m su ogni lato (nel suo sistema di riferimento),
                # così le case a schiera possono toccarsi fra loro e col marciapiede
                i0, i1, n0, n1 = 0.6, L - 0.6, half + 0.6, half + depth - 0.4
                shrunk = [(ax + dx * u + nx * v, ay + dy * u + ny * v) for u, v in ((i0, n0), (i1, n0), (i1, n1), (i0, n1))]
                pc = [px(x, y) for x, y in shrunk]
                x0, y0 = int(min(p[0] for p in pc)) - 1, int(min(p[1] for p in pc)) - 1
                x1, y1 = int(max(p[0] for p in pc)) + 2, int(max(p[1] for p in pc)) + 2
                if x0 < 0 or y0 < 0 or x1 >= size or y1 >= size:
                    continue
                m = Image.new("1", (x1 - x0, y1 - y0), 0)
                ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pc], fill=1)
                mask = np.array(m, dtype=bool)
                if (occ[y0:y1, x0:x1] & mask).any():
                    continue
                occ[y0:y1, x0:x1] |= mask
                added.append({"levels": 0, "height": 0.0, "kind": "procedurale", "name": "",
                              "points": [round(c, 1) for p in corners + [corners[0]] for c in p]})
    return added


def convert(osm_path, town_id, radius=None, fill=True):
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    town = next((t for t in world["towns"] if t["id"] == town_id), None)
    if town is None:
        sys.exit(f"Città '{town_id}' non trovata in world.json")
    lat0, lon0 = town["lat"], town["lon"]
    radius = radius or town["radius"]
    cos0 = math.cos(math.radians(world["origin"]["lat"]))

    def local(lat, lon):
        return round((lon - lon0) * 111320 * cos0, 1), round((lat - lat0) * 110574, 1)

    root = ET.parse(osm_path).getroot()
    nodes = {n.get("id"): local(float(n.get("lat")), float(n.get("lon"))) for n in root.iter("node")}

    def inside(pts):
        # tieni l'elemento se almeno un punto è dentro il raggio
        return any(math.hypot(x, y) <= radius for x, y in pts)

    ways, buildings, areas = [], [], []
    for w in root.iter("way"):
        tags = {t.get("k"): t.get("v") for t in w.iter("tag")}
        pts = [nodes[nd.get("ref")] for nd in w.iter("nd") if nd.get("ref") in nodes]
        if len(pts) < 2 or not inside(pts):
            continue
        flat = [c for p in pts for c in p]
        closed = len(pts) > 3 and pts[0] == pts[-1]

        if "building" in tags and closed:
            kind = tags.get("building", "yes")
            if kind in ("roof", "no", "construction"):
                continue
            if tags.get("amenity") == "place_of_worship" and kind not in CHURCH:
                kind = "church"
            levels = tags.get("building:levels", "")
            height = tags.get("height", "").replace("m", "").strip()
            buildings.append({
                "levels": int(float(levels)) if levels.replace(".", "", 1).isdigit() else 0,
                "height": float(height) if height.replace(".", "", 1).isdigit() else 0.0,
                "kind": kind,
                "name": tags.get("name", ""),
                "points": flat,
            })
            continue

        area_kind = next((k for (tk, tv), k in AREA_KINDS.items() if tags.get(tk) == tv), None)
        if area_kind and closed and (tags.get("area") == "yes" or "highway" not in tags):
            areas.append({"kind": area_kind, "name": tags.get("name", ""), "points": flat})
            continue

        if tags.get("railway") in ("rail", "light_rail"):
            ways.append({"kind": "rail", "width": 3.0, "name": "", "points": flat})
            continue

        if "highway" in tags and tags["highway"] not in SKIP_HIGHWAY:
            hw = tags["highway"]
            width = ROAD_WIDTH.get(hw.replace("_link", ""), 6)
            if "width" in tags:
                try:
                    width = float(tags["width"].replace("m", ""))
                except ValueError:
                    pass
            elif hw in ("residential", "unclassified", "living_street", "service") and \
                    min(math.hypot(x, y) for x, y in pts) < radius * 0.4:
                width = 4.5  # vicoli del centro storico
            ways.append({"kind": hw, "width": width, "name": tags.get("name", ""), "points": flat})

    filled = []
    if fill:
        # niente case generate attorno ai luoghi della storia (piazze, monumenti, negozi inventati)
        keep_out = []
        for p in world["pois"]:
            if p.get("town") != town_id:
                continue
            x, y = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
            if p.get("lat"):
                lx, ly = local(p["lat"], p["lon"])
                x, y = x + lx, y + ly
            keep_out.append((x, y, max(p.get("clearRadius", 0), 6)))
        filled = fill_frontage(ways, buildings, areas, keep_out, radius, zlib.crc32(town_id.encode()) & 0xffff)
        buildings += filled

    out = {"town": town_id, "centerLat": lat0, "centerLon": lon0, "radius": radius,
           "ways": ways, "buildings": buildings, "areas": areas}
    os.makedirs(os.path.join(RES, "towns"), exist_ok=True)
    out_path = os.path.join(RES, "towns", town_id + ".json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    churches = sum(1 for b in buildings if b["kind"] in CHURCH)
    print(f"{out_path}: {len(ways)} strade/binari, {len(buildings) - len(filled)} edifici OSM + {len(filled)} generati "
          f"({churches} chiese), "
          f"{len(areas)} piazze/parchi, raggio {radius} m, {os.path.getsize(out_path) // 1024} KB")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) not in (2, 3):
        print(__doc__)
        sys.exit(1)
    convert(args[0], args[1], float(args[2]) if len(args) == 3 else None, fill="--no-fill" not in sys.argv)
