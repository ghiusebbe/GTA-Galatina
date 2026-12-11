#!/usr/bin/env python3
"""
Genera la minimappa del gioco e la geometria delle strade extraurbane.

  Assets/Salento/Resources/Salento/strade.json          curve delle strade fra i paesi (le usa anche il gioco,
                                                        così mappa e strade coincidono)
  Assets/Salento/Resources/Salento/Minimappa/r<riga>c<col>.jpg   riquadri 2048x2048 della mappa
  Assets/Salento/Resources/Salento/Minimappa/minimappa.json      estensione in coordinate di gioco

Disegna: mare e costa (anche quella vera dei paesi di mare), strade statali/provinciali, vie, piazze, parchi
ed edifici dei paesi importati da OpenStreetMap, nomi dei paesi.

Uso:  python3 Tools/genera_minimappa.py      (rilanciarlo dopo aver cambiato world.json o i paesi)
Richiede pillow (pip install pillow).
"""
import heapq
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")
OUT = os.path.join(RES, "Minimappa")
TILES = 3
TILE_PX = 2048

SEA = (52, 108, 140)
LAND = (196, 168, 132)
TOWN_GROUND = (214, 196, 168)
STREET = (250, 250, 245)
STATALE = (245, 200, 70)
PROVINCIALE = (255, 255, 255)
STERRATA = (170, 140, 100)
BUILDING = (166, 150, 128)
CHURCH = (190, 150, 90)
PARK = (130, 165, 95)
PIAZZA = (236, 226, 205)
RAIL = (90, 90, 95)


def h(s):
    v = 23
    for ch in s:
        v = (v * 31 + ord(ch)) & 0x7fffffff
    return v


def smooth_noise(seed, x):
    """Rumore morbido deterministico (somma di sinusoidi con fasi dal seme), in [0, 1]."""
    a = (seed % 1000) * 0.0137
    b = (seed % 777) * 0.0211
    return 0.5 + 0.28 * math.sin(1.7 * x + a) + 0.17 * math.sin(3.3 * x + b) + 0.05 * math.sin(7.1 * x + a + b)


def point_in_poly(poly, x, y):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def main():
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    lat0, lon0, scale = w["origin"]["lat"], w["origin"]["lon"], w["mapScale"]
    cos0 = math.cos(math.radians(lat0))

    def to_world(lat, lon):
        return ((lon - lon0) * 111320 * cos0 * scale, (lat - lat0) * 110574 * scale)

    def real_m(lat_a, lon_a, lat_b, lon_b):
        return ((lon_b - lon_a) * 111320 * cos0, (lat_b - lat_a) * 110574)

    coast = [to_world(c["lat"], c["lon"]) for c in w["coastline"]]
    towns = {t["id"]: t for t in w["towns"]}
    tc = {t["id"]: to_world(t["lat"], t["lon"]) for t in w["towns"]}

    # dati OSM dei paesi
    osm = {}
    for tid in towns:
        p = os.path.join(RES, "towns", tid + ".json")
        if os.path.exists(p):
            osm[tid] = json.load(open(p, encoding="utf-8"))

    def town_land(tid, x, y):
        """Maschera della costa vera (coordinate locali in metri)."""
        d = osm.get(tid)
        if not d or not d.get("maskRuns"):
            return None
        R, cell, n = d["radius"], d["maskCell"], d["maskSize"]
        col, row = int((x + R) / cell), int((y + R) / cell)
        if not (0 <= col < n and 0 <= row < n):
            return None
        if "_rows" not in d:
            rows, i = [], 0
            runs = d["maskRuns"]
            for _ in range(n):
                cnt = runs[i]; i += 1
                rr = []
                for _ in range(cnt):
                    rr.append((runs[i], runs[i] + runs[i + 1])); i += 2
                rows.append(rr)
            d["_rows"] = rows
        return any(a <= col < b for a, b in d["_rows"][row])

    def is_land(x, z):
        for tid, d in osm.items():
            cx, cz = tc[tid]
            if math.hypot(x - cx, z - cz) < d["radius"]:
                v = town_land(tid, x - cx, z - cz)
                if v is not None:
                    return v
        return point_in_poly(coast, x, z)

    def dentro_terra(x, z, k):
        """Punto sul bordo della costa più vicino a (x, z), spostato di k metri verso terra
        (stesso calcolo di PolygonUtil.ClosestPointOnPolygonEdge)."""
        best, bp, bn = 1e18, (x, z), (0, 0)
        for i in range(len(coast)):
            a, b = coast[i - 1], coast[i]
            abx, abz = b[0] - a[0], b[1] - a[1]
            t = max(0, min(1, ((x - a[0]) * abx + (z - a[1]) * abz) / max(abx * abx + abz * abz, 1e-6)))
            cx, cz = a[0] + abx * t, a[1] + abz * t
            d2 = (cx - x) ** 2 + (cz - z) ** 2
            if d2 < best:
                L = math.hypot(abx, abz) or 1
                ex, ez = abx / L, abz / L
                best, bp, bn = d2, (cx, cz), ((-ez, ex) if coast_ccw else (ez, -ex))
        return bp[0] + bn[0] * k, bp[1] + bn[1] * k

    coast_ccw = sum(coast[j][0] * coast[i][1] - coast[i][0] * coast[j][1]
                    for i, j in zip(range(len(coast)), [len(coast) - 1] + list(range(len(coast) - 1)))) > 0

    # posizioni dei luoghi (come ResolvePois nel gioco, compresa la spinta dentro terra)
    def poi_world(p):
        if p.get("town"):
            t = towns[p["town"]]
            cx, cz = tc[p["town"]]
            lx, lz = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
            if p.get("lat"):
                mx, mz = real_m(t["lat"], t["lon"], p["lat"], p["lon"])
                lx, lz = lx + mx, lz + mz
            return cx + lx, cz + lz
        x, z = to_world(p["lat"], p["lon"])
        x += p.get("offset", {}).get("x", 0)
        z += p.get("offset", {}).get("y", 0)
        if not point_in_poly(coast, x, z):
            return dentro_terra(x, z, p.get("clearRadius", 14) + 10)
        return x, z

    pois = {p["id"]: poi_world(p) for p in w["pois"]}

    def porta(tid, verso):
        """Punto di terraferma a 0.85 R dal centro del paese di mare, nella direzione più vicina a `verso`
        (il gioco taglia le strade extraurbane a 0.8 R: dentro ci sono le vie vere)."""
        cx, cz = tc[tid]
        R = towns[tid]["radius"]
        a0 = math.atan2(verso[1] - cz, verso[0] - cx)
        for passo in range(0, 180, 3):
            for a in (a0 + math.radians(passo), a0 - math.radians(passo)):
                if all(town_land(tid, R * f * math.cos(a), R * f * math.sin(a)) for f in (0.75, 0.85, 0.95)):
                    return cx + R * 0.85 * math.cos(a), cz + R * 0.85 * math.sin(a)
        return cx, cz

    def tratto_ok(a, b):
        """Il tratto a-b sta tutto a terra, anche 12 m ai lati (carreggiata e banchina)."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        n = max(1, int(L / 15))
        ox, oz = (b[1] - a[1]) / L * 12, -(b[0] - a[0]) / L * 12
        return all(is_land(a[0] + (b[0] - a[0]) * j / n + ox * e, a[1] + (b[1] - a[1]) * j / n + oz * e)
                   for j in range(n + 1) for e in (-1, 0, 1))

    def giro(a, b, C=40):
        """Percorso a terra da a a b: A* su una griglia di C metri, a 30 m almeno dalla riva."""
        libero = {}

        def ok(c):
            if c not in libero:
                x, z = c[0] * C, c[1] * C
                libero[c] = all(is_land(x + dx, z + dz) for dx, dz in ((0, 0), (30, 0), (-30, 0), (0, 30), (0, -30)))
            return libero[c]

        def cella(p):
            c0 = (round(p[0] / C), round(p[1] / C))
            for rr in range(12):
                for dx in range(-rr, rr + 1):
                    for dz in range(-rr, rr + 1):
                        if max(abs(dx), abs(dz)) == rr and ok((c0[0] + dx, c0[1] + dz)):
                            return (c0[0] + dx, c0[1] + dz)
            return None

        s, g = cella(a), cella(b)
        if s is None or g is None:
            return None
        coda, da, costo = [(0, s)], {s: None}, {s: 0}
        while coda:
            c = heapq.heappop(coda)[1]
            if c == g:
                break
            if len(costo) > 60000:
                return None
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (c[0] + dx, c[1] + dz)
                nc = costo[c] + math.hypot(dx, dz)
                if (n not in costo or nc < costo[n]) and ok(n):
                    costo[n], da[n] = nc, c
                    heapq.heappush(coda, (nc + math.hypot(g[0] - n[0], g[1] - n[1]), n))
        if g not in da:
            return None
        via, c = [], g
        while c is not None:
            via.append((c[0] * C, c[1] * C))
            c = da[c]
        return via[::-1]

    def raddrizza(pts, avanti=12):
        """Toglie la scaletta della griglia: da ogni punto salta al più lontano raggiungibile restando a terra."""
        out, i = [pts[0]], 0
        while i < len(pts) - 1:
            j = min(len(pts) - 1, i + avanti)
            while j > i + 1 and not tratto_ok(pts[i], pts[j]):
                j -= 1
            out.append(pts[j])
            i = j
        return out

    # --- strade extraurbane curve (stessa forma che usava il gioco, ma calcolata qui una volta sola)
    roads_out = []
    for r in w["roads"]:
        tappe = [s for s in r["towns"] if s in tc or s in pois]
        pts = [tc[s] if s in tc else pois[s] for s in tappe]
        # nei paesi di mare la strada non punta al centro (la retta può passare sulle baie, es. Gallipoli):
        # finisce su una "porta" di terraferma al bordo del paese, verso la tappa vicina
        for k in (0, len(pts) - 1):
            if len(pts) > 1 and tappe[k] in tc and osm.get(tappe[k], {}).get("maskRuns"):
                pts[k] = porta(tappe[k], pts[1] if k == 0 else pts[-2])
        seed = h(r["id"])
        line = []
        for i in range(len(pts) - 1):
            (ax, az), (bx, bz) = pts[i], pts[i + 1]
            L = math.hypot(bx - ax, bz - az)
            steps = max(2, math.ceil(L / 120))
            dx, dz = (bx - ax) / max(L, 1e-6), (bz - az) / max(L, 1e-6)
            sx, sz = dz, -dx                                    # lato destro (come Vector3.Cross(up, dir))
            for s in range(steps):
                t = s / steps
                wob = (smooth_noise(seed + i * 101, t * 3) - 0.5) * min(L * 0.12, 250) * math.sin(t * math.pi)
                line.append((ax + (bx - ax) * t + sx * wob, az + (bz - az) * t + sz * wob))
        if pts:
            line.append(pts[-1])
        # con la costa vera alcune curve (litoranee) uscivano in mare: fuori dai paesi si riportano a 150 m dalla riva
        fuori = lambda x, z: all(math.hypot(x - tc[t][0], z - tc[t][1]) >= osm[t]["radius"] for t in osm)
        line = [dentro_terra(x, z, 150) if fuori(x, z) and not point_in_poly(coast, x, z) else (x, z) for x, z in line]
        # dentro un paese di mare i punti in mare (prima della porta) si tolgono: la strada va dritta alla porta
        line = [p for i, p in enumerate(line) if i in (0, len(line) - 1) or fuori(*p) or is_land(*p)]
        # i punti stanno a terra ma i tratti fra l'uno e l'altro possono tagliare le baie (es. Porto Selvaggio–Gallipoli):
        # quei pezzi si rifanno cercando un percorso a terra
        guasti = [i for i in range(len(line) - 1) if not tratto_ok(line[i], line[i + 1])]
        while guasti:
            i1 = guasti.pop()
            i0 = i1
            while guasti and guasti[-1] >= i0 - 3:          # tratti guasti vicini: un pezzo solo
                i0 = guasti.pop()
            da, a_ = max(0, i0 - 1), min(len(line) - 1, i1 + 2)
            via = giro(line[da], line[a_])
            if via is None:
                print(f"  ATTENZIONE: la strada {r['id']} passa ancora sul mare vicino a {line[i0]}")
                continue
            line[da:a_ + 1] = raddrizza([line[da]] + via + [line[a_]])
        # via i gomiti rimasti (oltre 80°) fuori dai paesi, se il punto si può saltare restando a terra; le tappe restano
        i = 1
        while i < len(line) - 1:
            (ax, az), (bx, bz), (cx, cz) = line[i - 1], line[i], line[i + 1]
            cos = ((bx - ax) * (cx - bx) + (bz - az) * (cz - bz)) / ((math.hypot(bx - ax, bz - az) or 1) * (math.hypot(cx - bx, cz - bz) or 1))
            if cos < 0.17 and line[i] not in pts and fuori(bx, bz) and tratto_ok(line[i - 1], line[i + 1]):
                del line[i]
                i = max(1, i - 1)
            else:
                i += 1
        roads_out.append({"id": r["id"], "points": [round(c, 2) for p in line for c in p]})
    json.dump({"note": "Generato da Tools/genera_minimappa.py: curve delle strade extraurbane in coordinate di gioco.",
               "roads": roads_out}, open(os.path.join(RES, "strade.json"), "w", encoding="utf-8"), separators=(",", ":"))

    if "--solo-strade" in sys.argv:      # per provare le curve senza ridisegnare i riquadri (10 minuti)
        return

    # --- estensione della mappa
    xs = [p[0] for p in coast]
    zs = [p[1] for p in coast]
    pad = 400
    min_x, min_z = min(xs) - pad, min(zs) - pad
    size = max(max(xs) - min(xs), max(zs) - min(zs)) + 2 * pad

    def disegna(min_x, min_z, size, N, nomi):
        """Disegna la mappa del riquadro (min_x, min_z, size) in N x N pixel."""
        k = N / size

        def px(x, z):
            return ((x - min_x) * k, (min_z + size - z) * k)

        img = Image.new("RGB", (N, N), SEA)
        d = ImageDraw.Draw(img)
        d.polygon([px(*p) for p in coast], fill=LAND)

        # paesi: terreno, costa vera, piazze, parchi, vie, binari, edifici
        for tid, data in osm.items():
            cx, cz = tc[tid]
            R = data["radius"]

            def tp(flat):
                return [px(cx + flat[i], cz + flat[i + 1]) for i in range(0, len(flat) - 1, 2)]

            d.ellipse([px(cx - R, cz + R), px(cx + R, cz - R)], fill=TOWN_GROUND)
            if data.get("maskRuns"):
                cell, n = data["maskCell"], data["maskSize"]
                town_land(tid, 0, 0)  # prepara le righe
                for row, runs in enumerate(data["_rows"]):
                    for col in range(n):
                        x, z = cx - R + (col + 0.5) * cell, cz - R + (row + 0.5) * cell
                        if math.hypot(x - cx, z - cz) >= R:
                            continue
                        land = any(a <= col < b for a, b in runs)
                        in_poly = point_in_poly(coast, x, z)
                        if land:
                            col_ = TOWN_GROUND
                        elif not in_poly:
                            col_ = SEA
                        else:
                            continue  # nel gioco resta terra (la mappa in scala non viene "scavata")
                        d.rectangle([px(x - cell / 2, z + cell / 2), px(x + cell / 2, z - cell / 2)], fill=col_)
            for a in data["areas"]:
                c = PIAZZA if a["kind"] == "piazza" else PARK if a["kind"] in ("parco", "campo") else (150, 150, 150)
                d.polygon(tp(a["points"]), fill=c)
            for wy in data["ways"]:
                pts = tp(wy["points"])
                if len(pts) < 2:
                    continue
                if wy["kind"] == "rail":
                    d.line(pts, fill=RAIL, width=max(1, int(2.5 * k)))
                    continue
                if wy["kind"] in ("footway",):
                    continue
                d.line(pts, fill=STREET, width=max(1, int(wy["width"] * k * 1.3)), joint="curve")
            for b in data["buildings"]:
                church = b["kind"] in ("church", "basilica", "chapel", "cathedral")
                d.polygon(tp(b["points"]), fill=CHURCH if church else BUILDING)

        # strade extraurbane (fuori dai paesi importati, come nel gioco)
        circles = [(tc[t], towns[t]["radius"] * 0.8) for t in osm]
        for r, geo in zip(w["roads"], roads_out):
            flat = geo["points"]
            line = [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]
            color = STATALE if r["kind"] == "statale" else STERRATA if r["kind"] == "sterrata" else PROVINCIALE
            width = max(2, int(r["width"] * k * 2.2))
            piece = []
            for p in line:
                inside = any(math.hypot(p[0] - c[0], p[1] - c[1]) < rad for c, rad in circles)
                if inside:
                    if piece:
                        piece.append(p)
                        if len(piece) > 1:
                            d.line([px(*q) for q in piece], fill=(60, 60, 60), width=width + 4, joint="curve")
                            d.line([px(*q) for q in piece], fill=color, width=width, joint="curve")
                    piece = []
                else:
                    piece.append(p)
            if len(piece) > 1:
                d.line([px(*q) for q in piece], fill=(60, 60, 60), width=width + 4, joint="curve")
                d.line([px(*q) for q in piece], fill=color, width=width, joint="curve")

        if nomi:
            # nomi dei paesi
            try:
                f = ImageFont.truetype("DejaVuSans-Bold.ttf", 46)
            except OSError:
                f = ImageFont.load_default()
            for tid, t in towns.items():
                x, y = px(*tc[tid])
                tw = d.textlength(t["name"].upper(), font=f)
                d.text((x - tw / 2, y - t["radius"] * k - 60), t["name"].upper(), font=f, fill=(40, 40, 40),
                       stroke_width=5, stroke_fill=(255, 255, 255))

        return img

    N = TILES * TILE_PX
    img = disegna(min_x, min_z, size, N, True)

    os.makedirs(OUT, exist_ok=True)
    # i file vecchi non si cancellano prima: vengono sovrascritti. Cancellarli faceva buttare a Unity (se aperto)
    # i loro .meta, cioè le impostazioni d'importazione delle immagini

    # dettaglio dei paesi: 0.75 m per pixel (la mappa intera è a ~4 m/px e nei vicoli si vede sgranata)
    paesi = []
    for tid, data in osm.items():
        cx, cz = tc[tid]
        R = data["radius"] + 60
        n = min(2048, int(2 * R / 0.75))
        disegna(cx - R, cz - R, 2 * R, n, False).save(os.path.join(OUT, f"paese_{tid}.png"), optimize=True)
        paesi.append({"id": tid, "minX": round(cx - R, 2), "minZ": round(cz - R, 2), "size": round(2 * R, 2)})

    for r in range(TILES):          # r = 0 è la riga più a NORD (in alto)
        for c in range(TILES):
            tile = img.crop((c * TILE_PX, r * TILE_PX, (c + 1) * TILE_PX, (r + 1) * TILE_PX))
            tile.save(os.path.join(OUT, f"r{r}c{c}.jpg"), quality=86, optimize=True)
    json.dump({"minX": round(min_x, 2), "minZ": round(min_z, 2), "size": round(size, 2), "tiles": TILES, "tilePx": TILE_PX,
               "paesi": paesi,
               "note": "Riquadro r<riga>c<col>: riga 0 = nord. Generato da Tools/genera_minimappa.py"},
              open(os.path.join(OUT, "minimappa.json"), "w", encoding="utf-8"), indent=1)
    img.resize((1024, 1024), Image.LANCZOS).save(os.path.join(HERE, "..", "Docs", "Salento", "minimappa.png"))
    print(f"minimappa {N}x{N} px ({size / N:.1f} m/px), {len(roads_out)} strade -> {OUT}")


if __name__ == "__main__":
    main()
