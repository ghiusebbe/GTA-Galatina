#!/usr/bin/env python3
"""
Dettagli veri di un paese, aggiunti a Resources/Salento/towns/<paese>.json (da lanciare DOPO altezze_dbt.py):

  - larghezza delle carreggiate misurata sulle aree stradali del DBT Puglia (strato 51) e larghezza dei
    marciapiedi (strato 50, "su marciapiede"; 0 = la via non ha marciapiede)   -> ways[].width, ways[].marciapiede
  - piazze pedonali e sagrati (strato 50, "area solo pedonale") e aree verdi (strato 19)   -> areas
  - alberi, lampioni, panchine, fontane, fontanelle, cestini da OSM, monumenti (forma: monumenti.py) -> oggetti
  - muri, siepi e recinzioni da OSM, muri di sostegno dal DBT (strato 15)                          -> muri

Uso:   blender -b --python Tools/dettagli_citta.py -- galatina [altri paesi...]
Serve l'estratto OSM in Tools/osm_cache/<paese>.osm (Tools/osm_download.py --town <paese> --km 0.8 ...).
Gli strati DBT restano in Tools/dbt_cache/<paese>_<strato>.json. Rilanciarlo dà lo stesso risultato.

Dati © OpenStreetMap contributors (ODbL) e © Regione Puglia - SIT Puglia (DBT 2006): citare nei crediti.
"""
import json
import math
import os
import statistics
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monumenti  # noqa: E402
import zona  # noqa: E402
from altezze_dbt import CACHE, RES, QUI, area, centro, dentro, interroga  # noqa: E402

CARRABILI = {"primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "service",
             "trunk", "primary_link", "secondary_link", "tertiary_link"}
PASSO = 6.0          # m tra un campione e l'altro lungo la via
RAGGIO_MAX = 15.0    # m: oltre, il raggio non ha trovato il bordo della strada


def strato(town, n, campi, lat0, lon0, radius):
    os.makedirs(CACHE, exist_ok=True)
    percorso = os.path.join(CACHE, f"{town}_{n}.json")
    if os.path.exists(percorso):
        return json.load(open(percorso, encoding="utf-8"))
    dlat = (radius + 50) / 110574
    dlon = (radius + 50) / (111320 * math.cos(math.radians(lat0)))
    unici = {}
    for f in interroga(lon0 - dlon, lat0 - dlat, lon0 + dlon, lat0 + dlat, strato=n, campi=campi, z=False):
        unici[f["attributes"]["OBJECTID"]] = {"a": f["attributes"], "g": f["geometry"]}
    out = list(unici.values())
    json.dump(out, open(percorso, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"  {town}: strato DBT {n}, {len(out)} oggetti")
    return out


class Griglia:
    """Indice a celle per segmenti e poligoni (le città hanno migliaia di lati)."""
    def __init__(self, cella=8.0):
        self.c, self.celle = cella, {}

    def _range(self, x0, y0, x1, y1):
        c = self.c
        for i in range(int(math.floor(x0 / c)), int(math.floor(x1 / c)) + 1):
            for j in range(int(math.floor(y0 / c)), int(math.floor(y1 / c)) + 1):
                yield i, j

    def metti(self, box, ogg):
        for k in self._range(*box):
            self.celle.setdefault(k, []).append(ogg)

    def cerca(self, box):
        visti = set()
        for k in self._range(*box):
            for o in self.celle.get(k, ()):
                if id(o) not in visti:
                    visti.add(id(o))
                    yield o


def bordi_e_poligoni(feats, local, filtro=None):
    """Lati di contorno dell'unione (i lati in comune tra due aree si annullano) e poligoni per il test 'dentro'."""
    conta, poligoni = {}, Griglia(16)
    for f in feats:
        if filtro and not filtro(f["a"]):
            continue
        anelli = [[local(*p[:2]) for p in r] for r in f["g"].get("rings", [])]
        if not anelli:
            continue
        xs = [p[0] for r in anelli for p in r]
        ys = [p[1] for r in anelli for p in r]
        poligoni.metti((min(xs), min(ys), max(xs), max(ys)), anelli)
        for r in anelli:
            for a, b in zip(r, r[1:]):
                k = (min(a, b), max(a, b))
                conta[k] = conta.get(k, 0) + 1
    bordi = Griglia(8)
    for (a, b), n in conta.items():
        if n == 1 and a != b:
            bordi.metti((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), (a, b))
    return bordi, poligoni


def in_poligoni(p, poligoni):
    for anelli in poligoni.cerca((p[0], p[1], p[0], p[1])):
        if sum(dentro(p, r) for r in anelli) % 2:
            return True
    return False


def raggio(p, u, bordi, lmax=RAGGIO_MAX):
    """Distanza dal punto p, nella direzione u, al primo lato di contorno (None se oltre lmax)."""
    q = (p[0] + u[0] * lmax, p[1] + u[1] * lmax)
    best = None
    for (a, b) in bordi.cerca((min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))):
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = u[0] * ey - u[1] * ex
        if abs(den) < 1e-9:
            continue
        wx, wy = a[0] - p[0], a[1] - p[1]
        t = (wx * ey - wy * ex) / den
        s = (wx * u[1] - wy * u[0]) / den
        if 0.05 < t <= lmax and 0 <= s <= 1 and (best is None or t < best):
            best = t
    return best


def campioni(pts):
    """Punti ogni PASSO metri lungo la via (lontani dagli estremi, dove ci sono gli incroci), con la direzione."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 1e-6:
            continue
        ux, uy = (bx - ax) / L, (by - ay) / L
        n = int(L // PASSO)
        for k in range(n):
            t = (k + 0.5) * L / n
            if 4 < t < L - 4:
                yield (ax + ux * t, ay + uy * t), (ux, uy)


def larghezze(data, local, strada, pedonale):
    vie_b, vie_p = bordi_e_poligoni(strada, local)
    marc_b, marc_p = bordi_e_poligoni(pedonale, local, lambda a: a.get("AC_PED_ZON") == "01")
    misurate = 0
    for w in data["ways"]:
        if w["kind"] not in CARRABILI:
            continue
        pts = [(w["points"][i], w["points"][i + 1]) for i in range(0, len(w["points"]), 2)]
        larg, marc, lati = [], [], 0
        for p, (ux, uy) in campioni(pts):
            if not in_poligoni(p, vie_p):
                continue
            n1, n2 = (-uy, ux), (uy, -ux)
            a, b = raggio(p, n1, vie_b), raggio(p, n2, vie_b)
            if a is None or b is None:
                continue
            larg.append(a + b)
            for t, n in ((a, n1), (b, n2)):
                lati += 1
                q = (p[0] + n[0] * (t + 0.3), p[1] + n[1] * (t + 0.3))
                if in_poligoni(q, marc_p):
                    s = raggio(q, n, marc_b, 8.0)
                    if s:
                        marc.append(s + 0.3)
        if len(larg) < 2:
            continue
        L = statistics.median(larg)
        if not 2.5 <= L <= 30:
            continue
        if marc and len(marc) * 3 >= lati:
            # marciapiede vero del DBT (strato 50), fuori dall'area stradale
            m, carr = min(statistics.median(marc), 5.0), L
        else:
            # nel DBT l'area stradale va da facciata a facciata: il marciapiede è dentro, si stima dal totale
            # ponytail: soglie a occhio sulle vie salentine; con un rilievo dei marciapiedi si misurerebbero
            m = 0.0 if L < 6.5 else 0.9 if L < 9 else 1.5 if L < 14 else 2.5
            carr = L - 2 * m
        if w["kind"] == "service":
            carr = min(carr, 7.0)   # le "service" larghe sono parcheggi: l'asfalto vero lo danno le aree
        w["width"], w["marciapiede"] = round(carr, 1), round(m, 1)
        misurate += 1
    return misurate


def aree_dbt(data, local, pedonale, verde):
    """Piazze pedonali (strato 50, zona 09) e verde (strato 19) che OSM non ha già."""
    esistenti = [[(a["points"][i], a["points"][i + 1]) for i in range(0, len(a["points"]), 2)] for a in data["areas"]
                 if a.get("fonte") != "dbt"]
    data["areas"] = [a for a in data["areas"] if a.get("fonte") != "dbt"]
    nuove = 0
    for feats, filtro, tipo in ((pedonale, lambda a: a.get("AC_PED_ZON") == "09", lambda a: "piazza"),
                                (verde, lambda a: a.get("AR_VRD_TY") in ("01", "02", "03", "04"),
                                 lambda a: "parco" if a.get("AR_VRD_TY") == "03" else "verde")):
        for f in feats:
            if not filtro(f["a"]):
                continue
            for r in f["g"].get("rings", []):
                pts = [local(*p[:2]) for p in r]
                if len(pts) < 4 or area(pts) >= 0 or abs(area(pts)) < 15:   # solo anelli esterni (orari), non minuscoli
                    continue
                if any(zona.fuori(data, x, y) > 0 for x, y in pts):
                    continue
                c = centro(pts)
                if any(dentro(c, e) for e in esistenti):
                    continue
                data["areas"].append({"kind": tipo(f["a"]), "name": "", "fonte": "dbt",
                                      "points": [round(v, 1) for q in pts[::-1] for v in q]})
                nuove += 1
    return nuove


def togli_verde_su_strade(data):
    """Il DBT è del 2006: dove una via è passata dopo, l'aiuola resterebbe sopra l'asfalto (in gioco il prato è più alto)."""
    vie = Griglia(16)
    for w in data["ways"]:
        if w["kind"] in CARRABILI:
            pts = list(zip(w["points"][::2], w["points"][1::2]))
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                n = int(math.hypot(bx - ax, by - ay) // 2)
                for k in range(n):
                    p = (ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n)
                    vie.metti((*p, *p), p)

    def coperta(a):
        q = list(zip(a["points"][::2], a["points"][1::2]))
        xs, ys = zip(*q)
        return sum(dentro(p, q) for p in vie.cerca((min(xs), min(ys), max(xs), max(ys)))) >= 2   # 4 m di mezzeria

    prima = len(data["areas"])
    data["areas"] = [a for a in data["areas"] if a.get("fonte") != "dbt" or a["kind"] == "piazza" or not coperta(a)]
    return prima - len(data["areas"])


def da_osm(osm_path, local, data, muri_dbt):
    root = ET.parse(osm_path).getroot()
    nodi = {}
    for n in root.iter("node"):
        nodi[n.get("id")] = local(float(n.get("lon")), float(n.get("lat")))
    oggetti, muri = [], []

    def ogg(kind, p):
        if zona.fuori(data, *p) <= 0:
            oggetti.append({"kind": kind, "x": round(p[0], 1), "y": round(p[1], 1)})

    PUNTI = {("natural", "tree"): "albero", ("highway", "street_lamp"): "lampione", ("amenity", "bench"): "panchina",
             ("amenity", "fountain"): "fontana", ("amenity", "drinking_water"): "fontanella",
             ("amenity", "waste_basket"): "cestino"}
    ricordi = []                                           # monumenti: punti e sagome, la forma la decide monumenti.py
    for n in root.iter("node"):
        tags = {t.get("k"): t.get("v") for t in n.iter("tag")}
        for (k, v), kind in PUNTI.items():
            if tags.get(k) == v:
                ogg(kind, nodi[n.get("id")])
                break
        if monumenti.forma(tags):
            ricordi.append((tags, "n" + n.get("id"), *nodi[n.get("id")]))

    MURI = {"wall": ("muro", 1.9), "retaining_wall": ("muro", 1.6), "city_wall": ("muro", 4.0),
            "hedge": ("siepe", 1.3), "fence": ("recinzione", 1.4)}
    for w in root.iter("way"):
        tags = {t.get("k"): t.get("v") for t in w.iter("tag")}
        pts = [nodi[nd.get("ref")] for nd in w.iter("nd") if nd.get("ref") in nodi]
        if len(pts) >= 2 and monumenti.forma(tags):
            ricordi.append((tags, "w" + w.get("id"), *centro(pts)))
        if len(pts) < 2 or "building" in tags:
            continue
        if tags.get("barrier") in MURI:
            kind, h = MURI[tags["barrier"]]
            try:
                h = float(tags.get("height", "").replace("m", "")) or h
            except ValueError:
                pass
            muri.append({"kind": kind, "height": h, "points": pts})
        elif tags.get("natural") == "tree_row":
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                L = math.hypot(bx - ax, by - ay)
                for k in range(max(1, int(L // 8))):
                    t = (k + 0.5) / max(1, int(L // 8))
                    ogg("albero", (ax + (bx - ax) * t, ay + (by - ay) * t))
        elif tags.get("amenity") == "fountain" and pts[0] == pts[-1]:
            ogg("fontana", centro(pts))

    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    oggetti += monumenti.scegli(data["town"], data, ricordi, math.cos(math.radians(mondo["origin"]["lat"])), mondo["pois"])

    # muri di sostegno del DBT, se OSM non ha già un muro lì vicino
    osm_seg = [(a, b) for m in muri for a, b in zip(m["points"], m["points"][1:])]

    def vicino_osm(p):
        for a, b in osm_seg:
            vx, vy = b[0] - a[0], b[1] - a[1]
            L2 = vx * vx + vy * vy or 1e-9
            t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
            if math.hypot(a[0] + vx * t - p[0], a[1] + vy * t - p[1]) < 2.0:
                return True
        return False

    for f in muri_dbt:
        for path in f["g"].get("paths", []):
            pts = [local(*p[:2]) for p in path]
            if len(pts) >= 2 and not vicino_osm(pts[len(pts) // 2]):
                muri.append({"kind": "muro", "height": 1.6, "points": pts})

    # solo dentro il raggio del paese
    tenuti = []
    for m in muri:
        if any(zona.fuori(data, x, y) <= 0 for x, y in m["points"]):
            m["points"] = [round(v, 1) for q in m["points"] for v in q]
            tenuti.append(m)
    return oggetti, tenuti


def elabora(town_id, cos0):
    path = os.path.join(RES, "towns", town_id + ".json")
    osm_path = os.path.join(QUI, "osm_cache", town_id + ".osm")
    if not os.path.exists(osm_path):
        print(f"  {town_id}: manca {osm_path}, saltato")
        return
    data = json.load(open(path, encoding="utf-8"))
    lat0, lon0, radius = data["centerLat"], data["centerLon"], zona.mezzo(data)

    def local(lon, lat):
        return (lon - lon0) * 111320 * cos0, (lat - lat0) * 110574

    strada = strato(town_id, 51, "OBJECTID,AC_VEI_ZON", lat0, lon0, radius)
    pedonale = strato(town_id, 50, "OBJECTID,AC_PED_ZON", lat0, lon0, radius)
    verde = strato(town_id, 19, "OBJECTID,AR_VRD_TY", lat0, lon0, radius)
    sostegno = strato(town_id, 15, "OBJECTID", lat0, lon0, radius)

    misurate = larghezze(data, local, strada, pedonale)
    nuove = aree_dbt(data, local, pedonale, verde) - togli_verde_su_strade(data)
    data["oggetti"], data["muri"] = da_osm(osm_path, local, data, sostegno)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    conta = {}
    for o in data["oggetti"]:
        conta[o["kind"]] = conta.get(o["kind"], 0) + 1
    carr = [w for w in data["ways"] if w["kind"] in CARRABILI]
    con_marc = sum(1 for w in carr if w.get("marciapiede", 0) > 0)
    print(f"  {town_id}: {misurate}/{len(carr)} vie con larghezza DBT, {con_marc} con marciapiede, "
          f"{nuove} aree DBT, {len(data['muri'])} muri, oggetti {conta}")


def _verifica():
    # strada larga 8 m (due aree che si toccano a x = 0: il lato in comune non è un bordo) e punto al centro
    a = {"a": {}, "g": {"rings": [[(-10, -4), (-10, 4), (0, 4), (0, -4), (-10, -4)]]}}
    b = {"a": {}, "g": {"rings": [[(0, -4), (0, 4), (10, 4), (10, -4), (0, -4)]]}}
    bordi, poli = bordi_e_poligoni([a, b], lambda x, y: (x, y))
    assert in_poligoni((0.5, 0), poli) and not in_poligoni((0, 5), poli)
    assert abs(raggio((0.5, 0), (0, 1), bordi) - 4) < 1e-6 and abs(raggio((0.5, 0), (0, -1), bordi) - 4) < 1e-6
    assert abs(raggio((-5, 0), (1, 0), bordi) - 15) < 1e-6   # il lato in comune a x = 0 non conta

    # l'aiuola attraversata da una via se ne va, quella accanto e la piazza restano
    q = lambda x: [x, -5, x + 10, -5, x + 10, 5, x, 5, x, -5]
    d = {"ways": [{"kind": "residential", "points": [5, -20, 5, 20]}],
         "areas": [{"kind": k, "fonte": "dbt", "points": q(x)} for k, x in (("verde", 0), ("verde", 20), ("piazza", 0))]}
    assert togli_verde_su_strade(d) == 1 and [a["kind"] for a in d["areas"]] == ["verde", "piazza"]


def main():
    _verifica()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    cos0 = math.cos(math.radians(world["origin"]["lat"]))
    paesi = [t["id"] for t in world["towns"]] if "--tutti" in argv else [a for a in argv if not a.startswith("--")]
    for t in paesi:
        elabora(t, cos0)


if __name__ == "__main__":
    main()
