#!/usr/bin/env python3
"""
Genera la minimappa del gioco e la geometria delle strade extraurbane.

  Assets/Salento/Resources/Salento/strade.json          curve delle strade fra i paesi (le usa anche il gioco,
                                                        così mappa e strade coincidono)
  Assets/Salento/Resources/Salento/Minimappa/r<riga>c<col>.jpg   riquadri 2048x2048 della mappa
  Assets/Salento/Resources/Salento/Minimappa/minimappa.json      estensione in coordinate di gioco

Disegna, piatto e chiaro (niente rilievo: rendeva la mappa poco leggibile), con gli stessi colori della mappa grande
(tavolozza in Scripts/World/Carta.cs): mare (più chiaro sotto costa) e costa (anche quella vera dei paesi di mare),
strade statali/provinciali, vie, piazze, parchi ed edifici dei paesi importati da OpenStreetMap. Questi riquadri li usa la
minimappa nell'angolo; la mappa grande (tasto Tab) se la disegna il gioco, e li mostra solo finché non è pronta.
I nomi li scrive il gioco: qui compaiono solo nell'anteprima Docs/Salento/minimappa.png.

Uso:  python3 Tools/genera_minimappa.py      (rilanciarlo dopo aver cambiato world.json, i paesi o i colori di Carta.cs)
      python3 Tools/genera_minimappa.py --anteprima <cartella> [paese ...]
                                             (solo immagini di prova in <cartella>: non tocca i file del gioco)
      python3 Tools/genera_minimappa.py --paesi <paese> [paese ...]     (solo quei riquadri, senza toccare strade.json)
      python3 Tools/genera_minimappa.py --solo-strade        (solo strade.json, mezzo minuto)

Le strade già in strade.json restano come sono, muretti compresi: si tracciano solo quelle che mancano (strade_nuove.py).
Così anche la ferrovia: un paese o una tratta nuova in sorgenti/ferrovia.json fa tracciare solo quello che manca.
Per rifarne una, toglila da strade.json. Con --da-capo si ritracciano tutte, anche la ferrovia e le superstrade: sposta
strade già provate, quindi solo se serve davvero. Dopo una strada nuova: genera_rilievo.py, bordi_veri.py,
bordi_strade.py, genera_cartelli.py, di nuovo questo per i riquadri e di nuovo bordi_strade.py.
Richiede numpy e pillow (pip install numpy pillow).
"""
import heapq
import json
import math
import multiprocessing
import os
import re
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from proiezione import Proiezione  # noqa: E402
from costa_osm import semplifica  # noqa: E402
import strade_nuove  # noqa: E402

Image.MAX_IMAGE_PIXELS = None

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")
OUT = os.path.join(RES, "Minimappa")
TILES = 3
TILE_PX = 2048



def tavolozza():
    """I colori della mappa grande, letti da Carta.cs: così le due mappe sono sempre uguali."""
    testo = open(os.path.join(HERE, "..", "Assets", "Salento", "Scripts", "World", "Carta.cs"), encoding="utf-8").read()
    return {n: tuple(map(int, c)) for n, *c in re.findall(r"(\w+) = T\((\d+), (\d+), (\d+)\)", testo)}


C = tavolozza()
SCRITTE = (58, 44, 34)
SCRITTE_ALONE = (255, 250, 236)
SCRITTE_MARE = (230, 245, 255)
# vie dei paesi dove passano le auto (come RoadNetwork.Drivable nel gioco)
CARRABILI = {"trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street",
             "trunk_link", "primary_link", "secondary_link", "tertiary_link"}
MARI = [("MAR IONIO", -9900, -7000), ("MARE\nADRIATICO", 10200, 7900)]   # nome, x, z di gioco (solo per l'anteprima)


def principale(via):
    """Come Carta.Principale nel gioco."""
    return via["kind"].startswith(("primary", "secondary", "tertiary"))


def ritaglia(campo, x0, z_alto, passo, nodi, min_x, min_z, size, N):
    """Ricampiona un campo del mondo (immagine 'F', nord in alto) sul riquadro della mappa, N x N pixel.
    nodi=True: i valori stanno sui nodi (x0 è il primo nodo); False: sui pixel (x0 è il bordo sinistro)."""
    o = 0.5 if nodi else 0.0
    box = ((min_x - x0) / passo + o, (z_alto - (min_z + size)) / passo + o,
           (min_x + size - x0) / passo + o, (z_alto - min_z) / passo + o)
    return np.asarray(campo.transform((N, N), Image.EXTENT, box, Image.BICUBIC), dtype=np.float32)


def gradino(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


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


def lavora(tid):
    """Un paese per volta, nei processi in parallelo (il lavoro vero lo prepara main)."""
    return lavora.paese(tid)


def main():
    if {"-h", "--help"} & set(sys.argv):      # senza questo partirebbe la rigenerazione di tutto
        print(__doc__)
        return
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    cos0 = math.cos(math.radians(w["origin"]["lat"]))
    pro = Proiezione(w)
    to_world = lambda lat, lon: tuple(float(v) for v in pro.gioco(lat, lon))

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
        R, cell, n = zona.mezzo(d), d["maskCell"], d["maskSize"]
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

    # celle da 20 m ad almeno 40 m dalla costa in scala: lì la risposta è già pronta (il poligono ha 1300 lati)
    ex0, ez0 = min(p[0] for p in coast), min(p[1] for p in coast)
    im = Image.new("L", (int((max(p[0] for p in coast) - ex0) / 20) + 1, int((max(p[1] for p in coast) - ez0) / 20) + 1))
    ImageDraw.Draw(im).polygon([((x - ex0) / 20, (z - ez0) / 20) for x, z in coast], fill=255)
    entroterra = np.asarray(im.filter(ImageFilter.MinFilter(5))) > 0

    def is_land(x, z):
        for tid, d in osm.items():
            cx, cz = tc[tid]
            if zona.fuori(d, x - cx, z - cz) < 0:
                v = town_land(tid, x - cx, z - cz)
                if v is not None:
                    return v
        c, r = int((x - ex0) / 20), int((z - ez0) / 20)
        if 0 <= c < entroterra.shape[1] and 0 <= r < entroterra.shape[0] and entroterra[r, c]:
            return True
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
    base = json.load(open(os.path.join(RES, "aeroporto.json"), encoding="utf-8"))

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

    def uscite(tid):
        """Le uscite vere del paese: capi delle vie carrabili tagliati dal bordo dell'importazione OSM e collegati
        al resto del paese. Lista di (x, z, direzione verso fuori, tipo di via, nome)."""
        d, (cx, cz) = osm[tid], tc[tid]
        grado, padre, capi = {}, {}, []

        def radice(n):
            while padre.setdefault(n, n) != n:
                n = padre[n]
            return n

        for wy in d["ways"]:
            if wy["kind"] not in CARRABILI:
                continue
            q = list(zip(wy["points"][::2], wy["points"][1::2]))
            for i, n in enumerate(q):
                grado[n] = grado.get(n, 0) + (1 if i in (0, len(q) - 1) else 2)
                padre[radice(n)] = radice(q[0])
            capi += [(q[0], q[1], wy), (q[-1], q[-2], wy)]
        gruppi = {}
        for n in grado:
            gruppi[radice(n)] = gruppi.get(radice(n), 0) + 1
        centro = max(gruppi, key=gruppi.get)
        out = []
        for n, dentro, wy in capi:
            a, b, _ = min(zona.cerchi(d), key=lambda c: math.dist(n, c[:2]) - c[2])      # il cerchio sul cui bordo sta l'uscita
            fx, fz = n[0] - a, n[1] - b
            r = math.hypot(fx, fz)
            L = math.hypot(n[0] - dentro[0], n[1] - dentro[1])
            if grado[n] != 1 or zona.fuori(d, *n) < -0.03 * d["radius"] or radice(n) != centro or L < 0.1 or town_land(tid, *n) is False:
                continue
            ux, uz = (n[0] - dentro[0]) / L, (n[1] - dentro[1]) / L
            if ux * fx + uz * fz < 0.5 * r:                      # via che corre lungo il bordo: si esce dritti verso fuori
                ux, uz = fx / r, fz / r
            out.append((cx + n[0], cz + n[1], (ux, uz), wy["kind"], wy["name"]))
        return out

    usate = {}      # uscita -> quante strade ci arrivano già

    def uscita(tid, verso, nome_verso):
        """L'uscita del paese per andare verso un punto: dalla sua parte, meglio se via principale, ancora meglio se
        porta il nome della meta ("Via Soleto" a Galatina). Ritorna (punto sul bordo, punto libero più fuori)."""
        cx, cz = tc[tid]
        a0 = math.atan2(verso[1] - cz, verso[0] - cx)

        def costo(u):
            gradi = abs(math.degrees((math.atan2(u[1] - cz, u[0] - cx) - a0 + math.pi) % (2 * math.pi) - math.pi))
            peso = {"residential": 40, "living_street": 60, "unclassified": 25}.get(u[3], 0)
            return gradi + peso + 50 * usate.get(u[:2], 0) - (60 if any(n in u[4].lower() for n in nome_verso.lower().split("|")) else 0)

        for u in sorted(uscite(tid), key=costo):
            for k in (45, 70, 100):
                fuori_ = (u[0] + u[2][0] * k, u[1] + u[2][1] * k)
                if not ingombro(*fuori_) and tratto_ok(u[:2], fuori_, 1):
                    usate[u[:2]] = usate.get(u[:2], 0) + 1
                    print(f"  {towns[tid]['name']} -> {nome_verso}: {u[4] or u[3]}")
                    return u[:2], fuori_
        print(f"  ATTENZIONE: nessuna uscita da {tid} verso {nome_verso}")
        return porta(tid, verso), None

    # cosa una strada nuova non può attraversare: case e muri che sporgono dal cerchio del paese, luoghi con un modello
    ostacoli = []                                                # (x0, z0, a 2 m per pixel: tutto gonfiato di ~8 m, solo le case di ~3 m)
    for tid, data in osm.items():
        R = zona.mezzo(data) + 100
        im = Image.new("L", (int(R), int(R)))
        d = ImageDraw.Draw(im)
        for b in data["buildings"]:
            d.polygon([((x + R) / 2, (z + R) / 2) for x, z in zip(b["points"][::2], b["points"][1::2])], fill=255)
        case_ = np.asarray(im.filter(ImageFilter.MaxFilter(3))) > 0
        for m in data.get("muri", []):
            d.line([((x + R) / 2, (z + R) / 2) for x, z in zip(m["points"][::2], m["points"][1::2])], fill=255)
        ostacoli.append((tc[tid][0] - R, tc[tid][1] - R, np.asarray(im.filter(ImageFilter.MaxFilter(9))) > 0, case_))
    tondi = [(tc[t][0] + a, tc[t][1] + b, r - 5) for t in osm for a, b, r in zona.cerchi(osm[t])]      # dentro i paesi ci sono già le vie vere
    # luoghi con un modello o con uno spiazzo loro (cava, masseria, Porto Selvaggio): la strada ci arriva accanto
    # (l'aeroporto è troppo lungo per un cerchio: le strade gli girano attorno seguendo la sua sagoma e finiscono ai cancelli)
    for p in w["pois"]:
        if p.get("landmark") in ("aeroporto", "pista"):
            sagoma = [(pois[p["id"]][0] + x, pois[p["id"]][1] + z) for x, z in (map(float, v.split(",")) for v in p["clearArea"].split(";"))]
            ax, az = min(q[0] for q in sagoma), min(q[1] for q in sagoma)
            im = Image.new("L", (int((max(q[0] for q in sagoma) - ax) / 2) + 6, int((max(q[1] for q in sagoma) - az) / 2) + 6))
            ImageDraw.Draw(im).polygon([((x - ax) / 2, (z - az) / 2) for x, z in sagoma], fill=255)
            ostacoli.append((ax, az, np.asarray(im) > 0, np.asarray(im) > 0))
            continue
        largo = max([p.get("clearRadius", 0)] + [math.hypot(*map(float, v.split(","))) for v in p.get("clearArea", "").split(";") if v])
        if largo >= 40 and (not p.get("town") or math.dist(pois[p["id"]], tc[p["town"]]) > towns[p["town"]]["radius"]):
            tondi.append((*pois[p["id"]], largo + 8))

    def ingombro(x, z, stretto=0):
        """stretto=1: basta non entrare nelle case (le uscite dei paesi le hanno a filo, e i muri in carreggiata
        il gioco non li mette)."""
        if any((x - a) ** 2 + (z - b) ** 2 < r * r for a, b, r in tondi):
            return True
        for x0, z0, *ims in ostacoli:
            im = ims[stretto]
            c, r = int((x - x0) / 2), int((z - z0) / 2)
            if 0 <= c < im.shape[1] and 0 <= r < im.shape[0] and im[r, c]:
                return True
        return False

    def tratto_ok(a, b, stretto=0):
        """Il tratto a-b sta tutto a terra, anche 12 m ai lati (carreggiata e banchina), e non attraversa niente."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        k = max(1, int(L / 3))
        if any(ingombro(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k, stretto) for j in range(k + 1)):
            return False
        n = max(1, int(L / 15))
        ox, oz = (b[1] - a[1]) / L * 12, -(b[0] - a[0]) / L * 12
        return all(is_land(a[0] + (b[0] - a[0]) * j / n + ox * e, a[1] + (b[1] - a[1]) * j / n + oz * e)
                   for j in range(n + 1) for e in (-1, 0, 1))

    def giro(a, b, C=40, margine=6, peso=None):
        """Percorso libero da a a b: A* su una griglia di C metri, a 30 m almeno dalla riva."""
        libero = {}

        def ok(c):
            if c not in libero:
                x, z = c[0] * C, c[1] * C
                libero[c] = not any(ingombro(x + dx, z + dz) for dx in (-margine, margine) for dz in (-margine, margine)) and all(is_land(x + dx, z + dz) for dx, dz in ((0, 0), (30, 0), (-30, 0), (0, 30), (0, -30)))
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
            if len(costo) > 120000:
                return None
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (c[0] + dx, c[1] + dz)
                nc = costo[c] + math.hypot(dx, dz) * (1 + peso((n[0] * C, n[1] * C)) if peso else 1)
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

    def smussa(line):
        """Addolcisce le curve secche tagliando gli angoli oltre 12°, dove il taglio resta libero."""
        for _ in range(3):
            out = [line[0]]
            for a, b, c in zip(line, line[1:], line[2:]):
                la, lc = math.dist(a, b), math.dist(b, c)
                cos = ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / max(la * lc, 1e-6)
                k = min(la, lc, 160) * 0.25
                p = (b[0] + (a[0] - b[0]) * k / max(la, 1e-6), b[1] + (a[1] - b[1]) * k / max(la, 1e-6))
                q = (b[0] + (c[0] - b[0]) * k / max(lc, 1e-6), b[1] + (c[1] - b[1]) * k / max(lc, 1e-6))
                out += [p, q] if cos < 0.978 and k > 2 and tratto_ok(p, q) else [b]
            line = out + [line[-1]]
        return line

    # le strade già in strade.json restano dove sono: si tracciano solo quelle che mancano (strade_nuove.py)
    vecchie = []
    percorso = os.path.join(RES, "strade.json")
    if "--da-capo" not in sys.argv and os.path.exists(percorso):
        vecchie = [{**{k: v for k, v in s.items() if k != "points"}, "line": list(zip(s["points"][::2], s["points"][1::2]))}
                   for s in json.load(open(percorso, encoding="utf-8"))["roads"] if s["id"] in {r["id"] for r in w["roads"]}]
    da_tracciare = [] if vecchie else w["roads"]

    # --- strade extraurbane curve: un pezzo per ogni coppia di tappe, dall'uscita vera di un paese all'uscita vera
    #     dell'altro. Prima la linea puntava al centro e attraversava l'ultima fascia di case.
    roads_out, fatte, superstrade = [], set(), []
    for r in da_tracciare:
        if r["kind"] == "ferrovia":                              # si traccia per ultima: vedi ferrovia()
            continue
        tappe = [s for s in r["towns"] if s in tc or s in pois]
        pos = {s: tc[s] if s in tc else pois[s] for s in tappe}
        for s, prima in zip(tappe[1:], tappe):                   # luogo con un modello: la strada ci passa accanto
            if s not in tc and ingombro(*pos[s]):
                (x, z), (ax, az) = pos[s], pos[prima]
                L, k = math.hypot(ax - x, az - z) or 1, 0
                while ingombro(x + (ax - x) / L * k, z + (az - z) / L * k):
                    k += 2
                pos[s] = (x + (ax - x) / L * (k + 4), z + (az - z) / L * (k + 4))
        if r["kind"] == "superstrada":                           # si traccia dopo: deve sapere chi incrocia
            superstrade.append((r, uscita(tappe[0], pos[tappe[1]], towns[tappe[1]]["name"]),
                                uscita(tappe[-1], pos[tappe[-2]], towns[tappe[-2]]["name"])))
            continue
        for leg, (ta, tb) in enumerate(zip(tappe, tappe[1:])):
            if frozenset((ta, tb)) in fatte:                    # Noha–Galatina sta in due provinciali: è la stessa strada
                continue
            fatte.add(frozenset((ta, tb)))
            nome = lambda t: towns[t]["name"] if t in towns else t
            ga, ea = uscita(ta, pos[tb], nome(tb)) if ta in osm else (pos[ta], None)
            gb, eb = uscita(tb, pos[ta], nome(ta)) if tb in osm else (pos[tb], None)
            pts = [ga, gb]
            (ax, az), (bx, bz) = ea or ga, eb or gb
            seed = h(r["id"])
            line = [ga] if ea else []
            L = math.hypot(bx - ax, bz - az)
            steps = max(2, math.ceil(L / 120))
            dx, dz = (bx - ax) / max(L, 1e-6), (bz - az) / max(L, 1e-6)
            sx, sz = dz, -dx                                    # lato destro (come Vector3.Cross(up, dir))
            for s in range(steps + 1):
                t = s / steps
                wob = (smooth_noise(seed + leg * 101, t * 3) - 0.5) * min(L * 0.12, 250) * math.sin(t * math.pi)
                line.append((ax + (bx - ax) * t + sx * wob, az + (bz - az) * t + sz * wob))
            if eb:
                line.append(gb)
            # con la costa vera alcune curve (litoranee) uscivano in mare: fuori dai paesi si riportano a 150 m dalla riva
            fuori = lambda x, z: all(math.hypot(x - tc[t][0], z - tc[t][1]) >= osm[t]["radius"] for t in osm)
            line = [dentro_terra(x, z, 150) if fuori(x, z) and not point_in_poly(coast, x, z) else (x, z) for x, z in line]
            # via i punti finiti dentro un paese, una casa o in mare (i capi restano)
            line = [p for i, p in enumerate(line) if i in (0, len(line) - 1) or (is_land(*p) and not ingombro(*p))]
            # i punti sono liberi ma i tratti fra l'uno e l'altro possono tagliare baie o paesi: quei pezzi si rifanno
            # cercando un percorso libero
            guasti = [i for i in range(len(line) - 1) if not tratto_ok(line[i], line[i + 1])]
            while guasti:
                i1 = guasti.pop()
                i0 = i1
                while guasti and guasti[-1] >= i0 - 3:          # tratti guasti vicini: un pezzo solo
                    i0 = guasti.pop()
                da, a_ = max(0, i0 - 1), min(len(line) - 1, i1 + 2)
                if eb:
                    a_ = min(a_, len(line) - 2)                 # i primi metri fuori dal paese restano dritti
                if ea:
                    da = max(da, 1)
                via = giro(line[da], line[a_], 12 if math.dist(line[da], line[a_]) < 1500 else 40) or giro(line[da], line[a_])
                if via is None:
                    print(f"  ATTENZIONE: la strada {r['id']} non ha un percorso libero vicino a {line[i0]}")
                    continue
                line[da:a_ + 1] = raddrizza([line[da]] + via + [line[a_]])
            # via i gomiti rimasti (oltre 80°), se il punto si può saltare restando a terra; i capi restano
            i = 1
            while i < len(line) - 1:
                (ax, az), (bx, bz), (cx, cz) = line[i - 1], line[i], line[i + 1]
                cos = ((bx - ax) * (cx - bx) + (bz - az) * (cz - bz)) / ((math.hypot(bx - ax, bz - az) or 1) * (math.hypot(cx - bx, cz - bz) or 1))
                if cos < 0.17 and line[i] not in pts and tratto_ok(line[i - 1], line[i + 1]):
                    del line[i]
                    i = max(1, i - 1)
                else:
                    i += 1
            line = smussa(line)
            for p, q in zip(line, line[1:]):
                if not tratto_ok(p, q, 1):
                    print(f"  ATTENZIONE: {r['id']} {ta}-{tb} non è libera fra {p} e {q}")
            roads_out.append({"id": r["id"], "line": line, "tratta": [t for t in (ta, tb) if t in towns]})

    # --- superstrade: una linea sola che passa fuori dai paesi; le altre strade la scavalcano con un cavalcavia
    #     ("ponti") e vicino ai paesi ci sono svincoli a rombo (rampe a senso unico, nel verso di marcia)
    def punto(line, s):
        """Punto a s metri dall'inizio e direzione."""
        for a, b in zip(line, line[1:]):
            L = math.dist(a, b)
            if s <= L or b is line[-1]:
                ux, uz = (b[0] - a[0]) / (L or 1), (b[1] - a[1]) / (L or 1)
                return (a[0] + ux * s, a[1] + uz * s), (ux, uz)
            s -= L

    def lunga(line):
        return sum(math.dist(a, b) for a, b in zip(line, line[1:]))

    def con_vertice(line, s):
        """La linea con un vertice in più a s metri (ci si attacca una rampa)."""
        fatto = 0
        for i, (a, b) in enumerate(zip(line, line[1:])):
            L = math.dist(a, b)
            if fatto + L >= s:
                return line[:i + 1] + [punto(line, s)[0]] + line[i + 1:] if 2 < s - fatto < L - 2 else line
            fatto += L
        return line

    def tratto_largo(a, b, m=10):
        """Come tratto_ok, per una carreggiata doppia: libero anche m metri ai lati."""
        L = math.dist(a, b) or 1
        ox, oz = (b[1] - a[1]) / L * m, -(b[0] - a[0]) / L * m
        return all(tratto_ok((a[0] + ox * e, a[1] + oz * e), (b[0] + ox * e, b[1] + oz * e)) for e in (-1, 0, 1))

    def curve_larghe(line, libero):
        """Curve da superstrada: taglia gli angoli per un quarto dei tratti, finché la piega è dolce."""
        for _ in range(5):
            out = [line[0]]
            for a, b, c in zip(line, line[1:], line[2:]):
                la, lc = math.dist(a, b), math.dist(b, c)
                cos = ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / max(la * lc, 1e-6)
                k = min(la, lc, 900) * 0.25
                p = (b[0] + (a[0] - b[0]) * k / (la or 1), b[1] + (a[1] - b[1]) * k / (la or 1))
                q = (b[0] + (c[0] - b[0]) * k / (lc or 1), b[1] + (c[1] - b[1]) * k / (lc or 1))
                out += [p, q] if cos < 0.9992 and k > 3 and libero(p, q) else [b]
            line = out + [line[-1]]
        return line

    def incroci(a, b):
        """Dove la linea a incrocia la linea b: (metri lungo a, metri lungo b, seno dell'angolo)."""
        out, sa = [], 0
        for p, q in zip(a, a[1:]):
            rx, rz = q[0] - p[0], q[1] - p[1]
            sb = 0
            for u, v in zip(b, b[1:]):
                tx, tz = v[0] - u[0], v[1] - u[1]
                den = rx * tz - rz * tx
                L = math.hypot(tx, tz)
                if abs(den) > 1e-9:
                    t = ((u[0] - p[0]) * tz - (u[1] - p[1]) * tx) / den
                    k = ((u[0] - p[0]) * rz - (u[1] - p[1]) * rx) / den
                    if 0 <= t < 1 and 0 <= k < 1:
                        lr = math.hypot(rx, rz)
                        out.append((sa + t * lr, sb + k * L, abs(den) / (lr * L)))
                sb += L
            sa += math.hypot(rx, rz)
        return out

    RAMPA = 125                                                 # metri fra l'asse della superstrada e l'attacco delle rampe

    def rampe(via, s, altra, s2):
        """Le quattro rampe dello svincolo dove `altra` scavalca `via`, nel verso di marcia; None se non c'è posto."""
        if not 240 < s < lunga(via) - 240 or not RAMPA <= s2 <= lunga(altra) - RAMPA + 1:
            return None
        def di_lato(m, lat):
            (x, z), (ux, uz) = punto(via, m)
            return x + uz * lat, z - ux * lat
        out = []
        ux, uz = punto(via, s)[1]
        for capo in (s2 - RAMPA, s2 + RAMPA):
            P, (mx, mz) = punto(altra, capo)
            X = punto(via, s)[0]
            lato = 1 if (P[0] - X[0]) * uz - (P[1] - X[1]) * ux > 0 else -1
            nx, nz = (mz, -mx) if mz * ux - mx * uz > 0 else (-mz, mx)   # perpendicolare all'altra strada, nel verso della via
            for verso in (-1, 1):                              # prima e dopo lo svincolo, lungo la via
                A = di_lato(s + verso * 170, lato * 12.5)
                c1 = (A[0] - ux * verso * 75, A[1] - uz * verso * 75)
                c2 = (P[0] + nx * verso * 75, P[1] + nz * verso * 75)
                curva = [tuple((1 - t) ** 3 * A[i] + 3 * t * (1 - t) ** 2 * c1[i] + 3 * t * t * (1 - t) * c2[i] + t ** 3 * P[i] for i in (0, 1))
                         for t in (k / 12 for k in range(13))]
                r_ = [di_lato(s + verso * 235, lato * 6.75)] + curva
                if not all(tratto_ok(a, b) for a, b in zip(r_, r_[1:])):
                    return None
                out.append(r_ if verso == -lato else r_[::-1])  # si esce prima dello svincolo e si entra dopo
        return out

    strade_ = roads_out[:]
    # binario dentro i paesi (Tools/sorgenti/ferrovia.json), in coordinate di gioco
    ferro = json.load(open(os.path.join(HERE, "sorgenti", "ferrovia.json"), encoding="utf-8")) if any(r["kind"] == "ferrovia" for r in w["roads"]) else {"binari": {}}
    scali = {t: s for t, s in ferro.get("scali", {}).items() if isinstance(s, dict) and s.get("fabbricato")}
    binari = {t: [(tc[t][0] + x, tc[t][1] + z) for x, z in zip(b["punti"][::2], b["punti"][1::2])] for t, b in ferro["binari"].items()}
    # dove una linea vera esce dalla mappa: due punti (lat, lon), poco prima del confine e in fondo alla campagna che si vede di là
    oltre = {t: [to_world(*v[:2]), to_world(*v[2:])] for t, v in ferro.get("oltre", {}).items()}
    fuori_binari = []
    for t, l in binari.items():
        for l_ in (l, l[::-1]):
            if math.dist(l_[-1], tc[t]) > towns[t]["radius"] - 30:
                i = max(0, len(l_) - 4)
                L = math.dist(l_[i], l_[-1]) or 1
                fuori_binari += [(l_[-1][0] + (l_[-1][0] - l_[i][0]) / L * k, l_[-1][1] + (l_[-1][1] - l_[i][1]) / L * k) for k in range(40, 401, 40)]
    nomi_strada = {r["id"]: r for r in w["roads"]}
    for r, (ga, ea), (gb, eb) in superstrade:
        mezzi = [t for t in r["towns"][1:-1]]
        tappe = [ea or ga]
        for i, t in enumerate(mezzi):                           # accanto al paese, dove la linea è più corta e non si infila fra due paesi
            dopo = tc[r["towns"][i + 2]]
            giro_ = [(tc[t][0] + math.cos(math.radians(g)) * (osm[t]["radius"] + D), tc[t][1] + math.sin(math.radians(g)) * (osm[t]["radius"] + D))
                     for g in range(0, 360, 5) for D in (330, 600, 900)]
            giro_ = [p for p in giro_ if all(o == t or math.dist(p, tc[o]) > osm[o]["radius"] + 330 for o in osm)]
            prima = tappe[-1]
            def costo_(p):                                      # metri, più 900 per ogni radiante di svolta: niente curve secche
                svolta = math.atan2(dopo[1] - p[1], dopo[0] - p[0]) - math.atan2(p[1] - prima[1], p[0] - prima[0])
                return math.dist(p, prima) + math.dist(p, dopo) + 900 * abs((svolta + math.pi) % (2 * math.pi) - math.pi) + (math.dist(p, tc[t]) - osm[t]["radius"]) * 0.7
            tappe.append(min(giro_, key=costo_))
        tappe.append(eb or gb)
        line = [tappe[0]]
        for a, b in zip(tappe, tappe[1:]):
            pezzo = [a, b]
            if not tratto_largo(a, b, 40):
                via = giro(a, b, 40, 70) or giro(a, b, 40, 40)
                if via is None:
                    print(f"  ATTENZIONE: superstrada {r['id']} senza percorso fra {a} e {b}")
                else:
                    pezzo, i, via = [a], 0, [a] + via + [b]
                    while i < len(via) - 1:
                        j = len(via) - 1
                        while j > i + 1 and not tratto_largo(via[i], via[j], 40):
                            j -= max(1, (j - i) // 12)
                        j = max(j, i + 1)
                        pezzo.append(via[j])
                        i = j
            line += pezzo[1:]
        line = [ga] * bool(ea) + line + [gb] * bool(eb)
        line = curve_larghe(line, lambda p, q: tratto_largo(p, q))
        # i primi e gli ultimi metri, attaccati alle vie del paese, sono una strada normale
        tot, capo = lunga(line), 150
        line = con_vertice(con_vertice(line, capo), tot - capo)
        i0 = min(range(len(line)), key=lambda i: abs(lunga(line[:i + 1]) - capo))
        i1 = min(range(len(line)), key=lambda i: abs(lunga(line[:i + 1]) - tot + capo))
        raccordi = [{"id": r["id"], "tipo": "raccordo", "line": line[:i0 + 1]}, {"id": r["id"], "tipo": "raccordo", "line": line[i1:]}]
        via = line[i0:i1 + 1]
        for p, q in zip(via, via[1:]):
            if not tratto_largo(p, q, 6):
                print(f"  ATTENZIONE: superstrada {r['id']} non è libera fra {p} e {q}")
        raggio = min((math.dist(punto(via, m - 60)[0], punto(via, m + 60)[0]) / 2 / math.sin(max(1e-3, math.acos(max(-1, min(1, sum(
            p * q for p, q in zip(punto(via, m - 60)[1], punto(via, m + 60)[1])))))) / 2), m) for m in range(60, int(lunga(via)) - 60, 20))
        print(f"  {r['id']}: {lunga(via):.0f} m, curva più stretta raggio {raggio[0]:.0f} m a {raggio[1]} m, {[round(c) for c in punto(via, raggio[1])[0]]}")
        # svincoli: sulla provinciale che la incrocia vicino al paese, se c'è; altrimenti con una bretella nuova
        svincoli = []
        tondi_strade = len(tondi)
        tondi.extend((x, z, 45) for x, z in fuori_binari)       # dove escono i binari niente rampe: di lì passa la ferrovia
        for t in mezzi:
            cand = []
            for s_ in strade_:
                if t in s_.get("tratta", ()):
                    for sa, sb, sen in incroci(via, s_["line"]):
                        if math.dist(punto(via, sa)[0], tc[t]) < osm[t]["radius"] + 1300 and sen > 0.6:
                            cand.append((sa, sb, s_))
            fatto = None
            for sa, sb, s_ in cand:
                rr = rampe(via, sa, s_["line"], sb)
                if rr and all(abs(sa - x[0]) > 520 for x in svincoli):
                    s_["line"] = con_vertice(con_vertice(s_["line"], sb - RAMPA), sb + RAMPA)
                    fatto = (sa, rr, "|".join(towns[x]["name"] for x in s_["tratta"]))
                    break
            for _ in range(4):                                  # bretella nuova: se da un'uscita non si passa, la successiva
                if fatto:
                    break
                u, e = uscita(t, min((punto(via, m)[0] for m in range(300, int(lunga(via)) - 300, 40)), key=lambda p: math.dist(p, tc[t])), "SS")
                e = e or u
                for m in sorted(range(300, int(lunga(via)) - 300, 40), key=lambda m: math.dist(punto(via, m)[0], e))[:120]:
                    X, (ux, uz) = punto(via, m)
                    lato = 1 if (e[0] - X[0]) * uz - (e[1] - X[1]) * ux > 0 else -1
                    q = lambda d: (X[0] + uz * lato * d, X[1] - ux * lato * d)
                    if not all(abs(m - x[0]) > 520 for x in svincoli) or any(math.dist(X, p) < 330 for p in fuori_binari):
                        continue
                    br = [u, e, q(RAMPA + 50), q(-RAMPA)]
                    if not tratto_ok(e, br[2]):
                        via2 = giro(e, br[2], 20)
                        if not via2:
                            continue
                        br = [u] + raddrizza([e] + via2 + [br[2]]) + br[3:]
                    if not tratto_ok(q(RAMPA + 50), q(-RAMPA)):
                        continue
                    br = smussa(br)
                    inc = incroci(via, br)
                    if len(inc) != 1 or any(incroci(br, o["line"]) for o in strade_):
                        continue
                    rr = rampe(via, m, br, inc[0][1])
                    if rr:
                        br = con_vertice(br, inc[0][1] - RAMPA)
                        nuova = {"id": r["id"], "tipo": "raccordo", "line": br}
                        strade_.append(nuova)
                        raccordi.append(nuova)
                        fatto = (m, rr, towns[t]["name"])
                        break
            if fatto:
                svincoli.append(fatto)
                print(f"  {r['id']}: svincolo {fatto[2]} a {fatto[0]:.0f} m")
            else:
                print(f"  ATTENZIONE: {r['id']} senza svincolo per {t}")
        del tondi[tondi_strade:]
        strade_ = [x for x in strade_ if not any(x is y for y in raccordi)]
        strade_ += [{"id": r["id"], "line": via}] + raccordi
        for m, rr, nome in svincoli:
            strade_ += [{"id": r["id"], "tipo": "rampa", "nome": nome, "line": x} for x in rr]
            for k in (-235, 235):
                via = con_vertice(via, m + k)
        next(x for x in strade_ if x["id"] == r["id"] and "tipo" not in x)["line"] = via
    # cavalcavia: ogni strada che incrocia una superstrada ci passa sopra
    scavalchi = []
    for s_ in strade_:
        for o in strade_:
            if o is s_ or nomi_strada[o["id"]]["kind"] != "superstrada" or "tipo" in o or s_.get("tipo") == "rampa":
                continue
            for sa, sb, sen in incroci(s_["line"], o["line"]):
                mezza = (11 + nomi_strada[s_["id"]]["width"] / 2 * math.sqrt(max(0, 1 - sen * sen))) / sen   # metà luce, anche di sbieco
                posto = min(sa, lunga(s_["line"]) - sa) - mezza
                print(f"  cavalcavia {s_['id']} su {o['id']} a {[round(c) for c in punto(s_['line'], sa)[0]]}: luce {mezza * 2:.0f} m, spazio rampa {posto:.0f} m")
                if sen < 0.4 or posto < 60:
                    print("    ATTENZIONE: non ci sta, incrocio a raso")
                    continue
                s_.setdefault("ponti", []).extend([round(sa, 1), round(mezza, 1)])
                scavalchi.append(punto(s_["line"], sa)[0])

    # --- ferrovia: dentro i paesi il binario vero (Tools/sorgenti/ferrovia.json), fuori un percorso nuovo che taglia le
    #     strade di traverso. Dove una strada la incrocia si fa come nella realtà (incroci_ferrovia.json, da OSM):
    #     passaggio a livello, strada sopra i binari o binari sopra la strada.
    def ferrovia(prima=()):
        """prima: le linee già in strade.json. Le loro tratte ancora in ferrovia.json restano dove sono, con incroci e ponti;
        si tracciano solo quelle che mancano (e se una tratta non c'è più, spariscono anche i cavalcavia che le stavano sopra)."""
        sorgenti = os.path.join(HERE, "sorgenti")
        dati = ferro
        veri = []
        for lat, lon, tipo, classe in json.load(open(os.path.join(sorgenti, "incroci_ferrovia.json"), encoding="utf-8"))["incroci"]:
            veri.append((lat, lon, tipo, classe))
        dentro_ = {**binari, **oltre}

        # fasce attorno alle strade: attraversarle costa, corrervi dentro no; svincoli e cavalcavia sono vietati
        PX = 5
        allx = [x for x, _ in coast]; allz = [z for _, z in coast]
        mx, mz = min(allx) - 500, min(allz) - 500
        misura = (int((max(allx) - mx + 500) / PX), int((max(allz) - mz + 500) / PX))
        fascia, vietato = Image.new("L", misura), Image.new("L", misura)
        dF, dV = ImageDraw.Draw(fascia), ImageDraw.Draw(vietato)
        P = lambda p: ((p[0] - mx) / PX, (p[1] - mz) / PX)
        tondo = lambda d, p, r: d.ellipse((P(p)[0] - r / PX, P(p)[1] - r / PX, P(p)[0] + r / PX, P(p)[1] + r / PX), fill=255)
        for s_ in strade_:
            super_ = nomi_strada[s_["id"]]["kind"] == "superstrada"
            dF.line([P(p) for p in s_["line"]], fill=2 if super_ else 1, width=int((60 if super_ else 34) / PX))
            if s_.get("tipo") == "rampa":
                for p in s_["line"]:
                    tondo(dV, p, 130)
        for p in scavalchi:
            tondo(dV, p, 260)
        def legge(im, p):                                        # aV cambia a ogni tratta
            c, r = int((p[0] - mx) / PX), int((p[1] - mz) / PX)
            return int(im[r, c]) if 0 <= c < misura[0] and 0 <= r < misura[1] else 0
        aF, aV = np.asarray(fascia), np.asarray(vietato)

        def libero(a, b, curva=False):
            """Il tratto attraversa le strade di traverso (oltre 45 gradi circa) e non tocca svincoli né altri binari."""
            if not tratto_ok(a, b) or curva and (legge(aF, a) or legge(aF, b)):
                return False
            n, di_fila = max(1, int(math.dist(a, b) / 5)), 0
            for j in range(n + 1):
                p = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
                if legge(aV, p):
                    return False
                f = legge(aF, p)
                di_fila = di_fila + 5 if f else 0
                if di_fila > (85 if f == 2 else 50):
                    return False
            return True

        def da_treno(line, ta, tb):
            """Curve da treno (raggio di 150-200 m almeno): la linea si piega come un righello elastico, restando vicina al
            percorso trovato; dove toccherebbe case, mare o svincoli la si tiene più stretta al percorso."""
            passo, tot = 15, lunga(line)
            n = int(tot / passo) + 1
            P0 = np.array([punto(line, tot * i / (n - 1))[0] for i in range(n)])
            for g, t, e, i in ((line[0], ta, 1, 0), (line[-1], tb, -1, n - 1)):      # agli estremi continua il binario del paese
                l = dentro_[t] if g == dentro_[t][-1] else dentro_[t][::-1]
                q = punto(l, lunga(l) - 15)[0]
                P0[i + e] = np.array(g) + (np.array(g) - np.array(q)) * passo / (math.dist(g, q) or 1)
            D = np.diff(np.eye(n), 2, axis=0)
            peso = np.ones(n)
            peso[[0, 1, -2, -1]] = 1e6
            for giri in range(12):
                p = np.linalg.solve(np.diag(peso) + 1500 * D.T @ D, peso[:, None] * P0)
                male = [i for i in range(2, n - 2) if ingombro(*p[i]) or not is_land(*p[i]) or legge(aV, p[i])
                        if not (ingombro(*P0[i]) or not is_land(*P0[i]) or legge(aV, P0[i]))]
                if not male:
                    break
                for i in male:
                    peso[max(2, i - 3):min(n - 2, i + 4)] *= 1.6
            a, b, c = p[:-2], p[1:-1], p[2:]
            giro_ = np.abs((b - a)[:, 0] * (c - b)[:, 1] - (b - a)[:, 1] * (c - b)[:, 0])
            r = passo ** 3 / np.maximum(giro_, 1e-6)
            if r.min() < 120:
                print(f"  ATTENZIONE: ferrovia {ta}-{tb}, curva da {r.min():.0f} m a {[round(float(v)) for v in b[r.argmin()]]}")
            linea = [line[0]] + [tuple(map(float, q)) for q in p[1:-1]] + [line[-1]]
            return semplifica(linea, linea, lambda i: 0.15)

        linee, posati, nuovi = [list(l) for l in dentro_.values()], [], []

        def attacca(pezzo, ga, gb):
            """Al binario del paese, se quel capo è ancora libero; se no è una diramazione."""
            for g in (ga, gb):
                for l in linee:
                    if l is not pezzo and (l[0] == g or l[-1] == g) and (pezzo[0] == g or pezzo[-1] == g):
                        l = l if l[-1] == g else l[::-1]
                        linee[:] = [x for x in linee if x is not l and x != l and x != l[::-1]]
                        pezzo = l + (pezzo if pezzo[0] == g else pezzo[::-1])[1:]
                        break
            linee.append(pezzo)

        paese = {tuple(round(v, 2) for v in c): t for t, l in dentro_.items() for c in (l[0], l[-1])}      # capo del binario -> paese
        pronte, visti, tolti = {}, set(), []                     # tratte già fatte; paesi che il treno serviva già; tratte levate
        volute = {frozenset(x.split(":")[0] for x in coppia) for coppia in dati["tratte"]}
        for s_ in prima:
            l = s_["line"]
            tagli = [i for i, p in enumerate(l) if tuple(round(v, 2) for v in p) in paese]
            if not tagli or tagli[0] != 0 or tagli[-1] != len(l) - 1:
                raise SystemExit("La ferrovia di strade.json non comincia e finisce ai binari di ferrovia.json: serve --da-capo")
            for i, j in zip(tagli, tagli[1:]):
                ta, tb = (paese[tuple(round(v, 2) for v in l[k])] for k in (i, j))
                visti |= {ta, tb}
                if ta != tb and frozenset((ta, tb)) in volute:
                    # gli estremi esatti del binario del paese, non quelli arrotondati al centimetro
                    capo = lambda p, t: min((dentro_[t][0], dentro_[t][-1]), key=lambda c: math.dist(c, p))
                    pronte[frozenset((ta, tb))] = [capo(l[i], ta)] + l[i + 1:j] + [capo(l[j], tb)]
                elif ta != tb:
                    tolti.append(l[i:j + 1])
                    print(f"  ferrovia {ta}-{tb}: tolta")
        for s_ in strade_ if prima else ():
            luci = s_.get("ponti", [])
            sopra = lambda k, linee_: any(abs(sb - luci[k]) < 30 for l in linee_ for _, sb, _ in incroci(l, s_["line"]))
            treno = {luci[k] for k in range(0, len(luci), 2) if sopra(k, pronte.values())}
            resta = [q for k in range(0, len(luci), 2) for q in luci[k:k + 2] if luci[k] in treno or not sopra(k, tolti)]
            if len(resta) < len(luci):
                print(f"  {s_['id']}: via {(len(luci) - len(resta)) // 2} cavalcavia sulla ferrovia tolta")
                s_["ponti"] = resta
                if not resta:
                    del s_["ponti"]
            for q in resta[::2]:                                 # dai ponti che restano si sta lontani, tranne dove i binari escono insieme da un paese
                X = punto(s_["line"], q)[0]
                if q not in treno or min(math.dist(X, c) for c in paese) > 480:
                    tondo(dV, X, 260)
            for c in (s_["line"][0], s_["line"][-1]):            # e anche dai bivi: il passaggio a livello non sta in mezzo
                if any(math.dist(c, p) < 1 for o_ in strade_ if o_ is not s_ for p in o_["line"]):
                    tondo(dV, c, 70)
        aV = np.asarray(vietato)
        posati += pronte.values()                                # tutte prima: una tratta nuova non deve tagliarne una scritta dopo
        for ta, tb in dati["tratte"]:
            fatta = pronte.get(frozenset(x.split(":")[0] for x in (ta, tb)))
            # "paese:0" o "paese:1": da quale capo del binario si parte; senza, quello più vicino
            (ta, ka), (tb, kb) = ((x.split(":") + [""])[:2] for x in (ta, tb))
            scelta = lambda t, k: [dentro_[t][-int(k)]] if k else [dentro_[t][0]] if t in oltre else [dentro_[t][0], dentro_[t][-1]]
            capi = [(a, b) for a in scelta(ta, ka) for b in scelta(tb, kb)
                    if all(t in oltre or math.dist(c, tc[t]) > towns[t]["radius"] - 30 for c, t in ((a, ta), (b, tb)))]
            ga, gb = (fatta[0], fatta[-1]) if fatta else min(capi, key=lambda c: math.dist(*c))
            def fuori_(g, t):                                    # si esce dritti dal paese, nella direzione del binario
                l = dentro_[t] if g == dentro_[t][-1] else dentro_[t][::-1]
                i = max(0, len(l) - 4)
                L = math.dist(l[i], g) or 1
                for k in (420, 330, 250, 180, 90, 60, 35):
                    e = (g[0] + (g[0] - l[i][0]) / L * k, g[1] + (g[1] - l[i][1]) / L * k)
                    if not ingombro(*e) and (k <= 90 or k < distanza * 0.3 and libero(fuori_al(g, l[i], 10), e)):
                        return e
                return g
            if fatta:
                attacca(fatta, ga, gb)
                continue
            distanza = math.dist(ga, gb)
            fuori_al = lambda g, p, k: (g[0] + (g[0] - p[0]) / (math.dist(g, p) or 1) * k, g[1] + (g[1] - p[1]) / (math.dist(g, p) or 1) * k)
            ea, eb = fuori_(ga, ta), fuori_(gb, tb)
            # gli altri binari già posati non si tagliano, tranne accanto al capo in comune (è una diramazione)
            vietato_ = vietato.copy()
            d_ = ImageDraw.Draw(vietato_)
            for l in posati:                                     # nei primi 300 m da un capo in comune si può correre insieme
                insieme = [c for c in (ga, gb) if c in (l[0], l[-1])]
                for p, q in zip(l, l[1:]):
                    if all(min(math.dist(c, p), math.dist(c, q)) > 300 for c in insieme):
                        d_.line([P(p), P(q)], fill=255, width=8)     # 40 m: la griglia da 25 m non deve poterlo saltare
            for c in (ga, gb, ea, eb):
                tondo_ = (P(c)[0] - 14, P(c)[1] - 14, P(c)[0] + 14, P(c)[1] + 14)
                vietato_.paste(vietato.crop(tuple(int(v) for v in tondo_)), tuple(int(v) for v in tondo_[:2]))
            aV = np.asarray(vietato_)
            passa = [to_world(*v) for v in ferro.get("passa", {}).get(f"{ta}-{tb}", [])]      # dove passa la linea vera, se da sola tirerebbe dritto
            tappe, pezzo = [ea] + passa + [eb], [ea]
            for a_, b_ in zip(tappe, tappe[1:]):
                via = giro(a_, b_, 25, 10, lambda p: (40 if legge(aV, p) else 0) + (6 if legge(aF, p) else 0)) or giro(a_, b_, 25, 6)
                if via is None:
                    break
                via, i = [a_] + via + [b_], 0
                while i < len(via) - 1:
                    j = len(via) - 1
                    while j > i + 1 and not libero(via[i], via[j]):
                        j -= max(1, (j - i) // 12)
                    j = max(j, i + 1)
                    pezzo.append(via[j])
                    i = j
            if via is None:
                print(f"  ATTENZIONE: ferrovia {ta}-{tb} senza percorso")
                continue
            pezzo = da_treno(curve_larghe([ga] + pezzo + [gb], lambda p, q: libero(p, q, True)), ta, tb)
            posati.append(pezzo)
            print(f"  ferrovia {ta}-{tb}: {lunga(pezzo):.0f} m")
            nuovi.append(pezzo)
            attacca(pezzo, ga, gb)

        for i, l in enumerate(linee):                            # nel verso di prima: da lì dipende la pendenza che le dà genera_rilievo.py
            dove = {tuple(round(v, 2) for v in p): k for k, p in enumerate(l)}
            for s_ in prima:
                comuni = [dove[q] for q in (tuple(round(v, 2) for v in p) for p in s_["line"]) if q in dove]
                if len(comuni) > 20 and comuni[0] > comuni[-1]:
                    linee[i] = l[::-1]
                    break

        # tutto quello che la incrocia: strade fra i paesi e vie dei paesi (lì le posizioni sono quelle vere, al metro)
        altre = [(s_["line"], s_, None, None) for s_ in strade_]
        for t in osm:
            for wy in osm[t]["ways"]:
                if wy["kind"] != "rail":
                    altre.append(([(tc[t][0] + x, tc[t][1] + z) for x, z in zip(wy["points"][::2], wy["points"][1::2])], None, t, wy))
        PICCOLE = ("footway", "steps", "path", "track", "cycleway", "pedestrian", "service")
        GRANDI = ("trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "ferrovia", "full", "yes")
        conta = {}

        def accanto(p, l):
            """Distanza di p dalla linea e metri lungo la linea fin lì."""
            a = np.array(l)
            d = np.diff(a, axis=0)
            n = np.maximum((d ** 2).sum(1), 1e-9)
            k = np.clip(((np.array(p) - a[:-1]) * d).sum(1) / n, 0, 1)
            r = np.hypot(*(a[:-1] + d * k[:, None] - np.array(p)).T)
            i = int(r.argmin())
            return float(r[i]), float(np.sqrt(n[:i]).sum() + k[i] * math.sqrt(n[i]))

        tracciati = nuovi + [l for t, l in dentro_.items() if t not in visti]
        vecchi_rialzi = [(punto(s_["line"], a)[0], b) for s_ in prima for a, b in zip(s_["rialzi"][::2], s_["rialzi"][1::2])]
        vecchi_incroci = [s_["incroci"][i:i + 7] for s_ in prima for i in range(0, len(s_["incroci"]), 7)]
        for l in linee:
            x0, x1, z0, z1 = min(p[0] for p in l), max(p[0] for p in l), min(p[1] for p in l), max(p[1] for p in l)
            o = {"id": "ferrovia", "line": l, "incroci": [], "rialzi": []}
            for p, luce in vecchi_rialzi:
                d_, m_ = accanto(p, l)
                if d_ < 0.5:
                    o["rialzi"] += [round(m_, 1), luce]
            for v in vecchi_incroci:
                if v is not None and accanto(v[:2], l)[0] < 0.5:
                    o["incroci"] += v
                    vecchi_incroci[vecchi_incroci.index(v)] = None      # ognuno su una linea sola, anche alle diramazioni
            for line, s_, t, wy in altre:
                if max(p[0] for p in line) < x0 or min(p[0] for p in line) > x1 or max(p[1] for p in line) < z0 or min(p[1] for p in line) > z1:
                    continue
                for sa, sb, sen in incroci(l, line):
                    (x, z), (ux, uz) = punto(line, sb)
                    if prima and min(accanto((x, z), n)[0] for n in tracciati) > 0.5:      # questo c'era già
                        continue
                    if t:
                        kind, larga = wy["kind"], wy["width"]
                        tt = towns[t]
                        d = lambda v: math.hypot(*(a - b for a, b in zip(real_m(tt["lat"], tt["lon"], v[0], v[1]), (x - tc[t][0], z - tc[t][1]))))
                        vicini = [v for v in veri if d(v) < 30]
                        piccola = kind in PICCOLE
                        if vicini:
                            v = min(vicini, key=lambda v: d(v) + (0 if v[2] == "livello" else 4))
                            tipo, sbarre = v[2], v[3] in ("full", "yes")
                        else:                                    # binario spostato rispetto al vero: il caso di 188 incroci su 202
                            tipo, sbarre = "livello", not piccola
                        if piccola and (tipo != "livello" or sen < 0.4):
                            continue                             # sottopassi pedonali: il vialetto non sale sui binari
                        if tipo == "strada_sopra":               # in mezzo alle case la via non ha posto per salire: si alza il binario
                            tipo = "strada_sotto"
                        nome = f"{t}, {wy['name'] or kind}"
                    else:
                        r_ = nomi_strada[s_["id"]]
                        larga = 6 if s_.get("tipo") == "rampa" else 9 if s_.get("tipo") == "raccordo" else r_["width"]
                        nome = s_["id"]
                        if r_["kind"] == "superstrada" and "tipo" not in s_:
                            tipo = "strada_sopra"                # SS101, SS16, SS274: quelle vere scavalcano sempre la ferrovia
                        else:                                    # il più vicino fra quelli veri delle strade di quel genere
                            lat, lon = pro.vero(x, z)
                            v = min((v for v in veri if v[3] in GRANDI and v[3] != "trunk"), key=lambda v: math.hypot(*real_m(lat, lon, v[0], v[1])))
                            tipo = v[2] if r_["kind"] != "sterrata" else "livello"
                        sbarre = r_["kind"] != "sterrata"
                    if tipo == "strada_sopra":
                        mezza = round((5 + larga / 2 * math.sqrt(max(0, 1 - sen * sen))) / max(sen, 0.3), 1)
                        if any(abs(sb - q) < 30 for q in s_.get("ponti", [])[::2]):     # due binari affiancati: un ponte solo
                            k = next(k for k, q in enumerate(s_["ponti"]) if k % 2 == 0 and abs(sb - q) < 30)
                            s_["ponti"][k + 1] = round(max(s_["ponti"][k + 1], mezza + abs(sb - s_["ponti"][k])), 1)
                        elif min(sb, lunga(line) - sb) - mezza > 60 and sen > 0.35 and not any(abs(sb - q) < 230 for q in s_.get("ponti", [])[::2]):
                            s_.setdefault("ponti", []).extend([round(sb, 1), mezza])
                        else:
                            tipo = "strada_sotto" if nomi_strada[s_["id"]]["kind"] == "superstrada" else "livello"
                    if tipo == "strada_sotto":
                        # metà luce: mezza strada, 1,7 m fino alle spalle e, di sbieco, l'angolo del ponte (largo 5,2 m) che viene avanti
                        k = max(sen, 0.35)
                        o["rialzi"] += [round(sa, 1), round((larga / 2 + 1.7 + 2.6 * math.sqrt(1 - min(1, k * k))) / k, 1)]
                    if tipo == "livello":
                        o["incroci"] += [round(x, 2), round(z, 2), round(ux, 3), round(uz, 3), larga, round(max(sen, 0.35), 2), 2 if sbarre else 1 if larga >= 4.5 else 0]
                    conta[tipo] = conta.get(tipo, 0) + 1
                    print(f"  ferrovia x {nome}: {tipo}, angolo {math.degrees(math.asin(min(1, sen))):.0f} gradi a {[round(x), round(z)]}")
            strade_.append(o)
        print("  incroci della ferrovia:", conta, f"- {sum(lunga(l) for l in linee) / 1000:.1f} km in {len(linee)} linee")
        for i, a in enumerate(linee):
            for b in linee[i + 1:]:
                for sa, _, _ in incroci(a, b):
                    X = punto(a, sa)[0]                          # vicino all'uscita di un paese è una diramazione, va bene
                    if min(math.dist(X, c) for l in binari.values() for c in (l[0], l[-1])) > 480:
                        print("  ATTENZIONE: due binari si incrociano a", [round(c) for c in X])
    if "ferrovia" in nomi_strada and not vecchie:
        ferrovia()
    if not vecchie and any("da" in r for r in w["roads"]):       # --da-capo: le stradine si tracciano comunque per ultime
        vecchie = strade_
    if vecchie:
        nuove = [r for r in w["roads"] if r["id"] not in {s["id"] for s in vecchie}]
        if any(r["kind"] in ("superstrada", "ferrovia") for r in nuove):
            raise SystemExit("Superstrade e ferrovia nuove si tracciano solo con --da-capo")
        binari_ = {t for t, l in binari.items()}
        linee_ = [s for s in vecchie if s["id"] == "ferrovia"]
        fermate = {t for t in binari_ for s in linee_ for p in s["line"] if math.dist(p, binari[t][0]) < 0.02}
        capi_ = {tuple(round(v, 2) for v in c): t for t, l in {**binari, **oltre}.items() for c in (l[0], l[-1])}
        fatte = set()
        for s in linee_:
            soste = [capi_[q] for q in (tuple(round(v, 2) for v in p) for p in s["line"]) if q in capi_]
            fatte |= {frozenset(c) for c in zip(soste, soste[1:])}
        mancano = [c for c in ferro.get("tratte", []) if frozenset(x.split(":")[0] for x in c) not in fatte]
        if linee_ and (binari_ - fermate or mancano):            # un paese o una tratta nuova in ferrovia.json: solo quello che manca
            print("  ferrovia: mancano", ", ".join("-".join(x.split(":")[0] for x in c) for c in mancano))
            strade_ = [s for s in vecchie if s["id"] != "ferrovia"]
            ferrovia(linee_)
            vecchie = strade_
        for s in vecchie:                                        # le uscite dei paesi già occupate
            for t in osm:
                for u in uscite(t):
                    if min(math.dist(u[:2], s["line"][0]), math.dist(u[:2], s["line"][-1])) < 2:
                        usate[u[:2]] = usate.get(u[:2], 0) + 2
        incroci_veri = [v for v in json.load(open(os.path.join(HERE, "sorgenti", "incroci_ferrovia.json"), encoding="utf-8"))["incroci"]
                        if v[3] in ("primary", "secondary", "tertiary", "unclassified", "full", "yes")]

        def vero(x, z):
            """Come si incrociano strada e binari nel punto vero più vicino: "sopra" (cavalcavia) o "livello"."""
            lat, lon = pro.vero(x, z)
            v = min(incroci_veri, key=lambda v: math.hypot(*real_m(lat, lon, v[0], v[1])))
            return "sopra" if v[2] == "strada_sopra" else "livello"

        strade_ = strade_nuove.aggiungi(SimpleNamespace(
            coast=coast, tondi=tondi, ostacoli=ostacoli, osm=osm, tc=tc, pois=pois, strade=nomi_strada, uscita=uscita, punto=punto, lunga=lunga,
            incroci=incroci, tratto_ok=tratto_ok, vero=vero, gioco=to_world, nome=lambda t: towns[t]["name"] if t in towns else t,
            luoghi=[pois[p["id"]] for p in w["pois"] if not p.get("town")]), vecchie, nuove)
    roads_out = [{**{k: v for k, v in s_.items() if k not in ("line", "tratta")}, "points": [round(c, 2) for p in s_["line"] for c in p]} for s_ in strade_]
    anteprima = sys.argv[sys.argv.index("--anteprima") + 1:] if "--anteprima" in sys.argv else None
    solo = sys.argv[sys.argv.index("--paesi") + 1:] if "--paesi" in sys.argv else None
    if solo is not None:                 # si ridisegnano solo quei riquadri, con le strade che il gioco ha già
        roads_out = json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"]
    elif anteprima is None:
        json.dump({"note": "Generato da Tools/genera_minimappa.py: curve delle strade extraurbane in coordinate di gioco.",
                   "roads": roads_out}, open(os.path.join(RES, "strade.json"), "w", encoding="utf-8"), separators=(",", ":"))

    if "--solo-strade" in sys.argv:      # per provare le curve senza ridisegnare i riquadri (un minuto o due)
        return

    # --- estensione della mappa
    xs = [p[0] for p in coast]
    zs = [p[1] for p in coast]
    pad = 400
    min_x, min_z = min(xs) - pad, min(zs) - pad
    size = max(max(xs) - min(xs), max(zs) - min(zs)) + 2 * pad

    acqua = {}      # campo "acqua bassa" di tutta la mappa: lo riempie il primo disegno (quello intero)

    def disegna(min_x, min_z, size, N):
        """Disegna la mappa del riquadro (min_x, min_z, size) in N x N pixel."""
        k = N / size

        def px(x, z):
            return ((x - min_x) * k, (min_z + size - z) * k)

        # --- 1. terra e mare (maschera), terreno chiaro dei paesi (sfumato al bordo)
        terra = Image.new("L", (N, N), 0)
        d = ImageDraw.Draw(terra)
        d.polygon([px(*p) for p in coast], fill=255)
        abitato = np.zeros((N, N), np.float32)
        for tid, data in osm.items():
            cx, cz = tc[tid]
            R = zona.mezzo(data)
            (xa, ya), (xb, yb) = px(cx - R, cz + R), px(cx + R, cz - R)
            if xb < 0 or yb < 0 or xa > N or ya > N:
                continue
            c0, c1, r0, r1 = max(0, int(xa)), min(N, int(xb) + 1), max(0, int(ya)), min(N, int(yb) + 1)
            xx = (np.arange(c0, c1) + 0.5) / k + min_x - cx
            zz = min_z + size - (np.arange(r0, r1) + 0.5) / k - cz
            R = data["radius"]
            dist = zona.fuori(data, xx[None, :], zz[:, None]) + R
            abitato[r0:r1, c0:c1] = np.maximum(abitato[r0:r1, c0:c1], 1 - gradino(0.72 * R, R, dist))
            if data.get("maskRuns"):
                cell, n, R = data["maskCell"], data["maskSize"], zona.mezzo(data)
                town_land(tid, 0, 0)  # prepara le righe
                for row, runs in enumerate(data["_rows"]):
                    for col in range(n):
                        x, z = cx - R + (col + 0.5) * cell, cz - R + (row + 0.5) * cell
                        if zona.fuori(data, x - cx, z - cz) >= 0:
                            continue
                        land = any(a <= col < b for a, b in runs)      # dentro il paese vale solo la costa vera, come nel gioco
                        d.rectangle([px(x - cell / 2, z + cell / 2), px(x + cell / 2, z - cell / 2)], fill=255 if land else 0)

        # --- 2. acqua bassa: distanza sfumata dalla costa, calcolata una volta sola sulla mappa intera
        #        (i riquadri dei paesi la ritagliano da lì, così combaciano con la mappa sotto)
        if not acqua:
            n2 = 1536
            piccola = terra.resize((n2, n2), Image.BILINEAR)
            m_px = size / n2
            vicino = np.asarray(piccola.filter(ImageFilter.GaussianBlur(260 / m_px)), np.float32) / 255
            lontano = np.asarray(piccola.filter(ImageFilter.GaussianBlur(900 / m_px)), np.float32) / 255
            acqua.update(campo=Image.fromarray(np.clip(0.65 * vicino + 0.75 * lontano, 0, 1).astype(np.float32)),
                         x0=min_x, z_alto=min_z + size, passo=m_px)
        bassa = ritaglia(acqua["campo"], acqua["x0"], acqua["z_alto"], acqua["passo"], False, min_x, min_z, size, N)
        riva = np.asarray(terra.filter(ImageFilter.GaussianBlur(max(1.0, 7 * k))), np.float32) / 255
        m = np.asarray(terra, np.float32) / 255

        # --- 3. colori di fondo, piatti
        def tinta(sotto, colore, quanto):
            q = quanto[..., None]
            return sotto * (1 - q) + np.array(C[colore], np.float32) * q

        out = np.empty((N, N, 3), np.uint8)
        for r0 in range(0, N, 512):                      # a fasce, per non riempire la memoria
            f = slice(r0, min(N, r0 + 512))
            uno = np.ones_like(m[f])
            col = tinta(tinta(np.zeros(m[f].shape + (3,), np.float32), "Terra", uno), "Abitato", abitato[f])
            col = tinta(col, "Sabbia", (1 - gradino(0.55, 0.98, riva[f])) * 0.7)
            mare = tinta(tinta(np.zeros_like(col), "Mare", uno), "MareVicino", gradino(0.10, 0.30, bassa[f]))
            mare = tinta(mare, "MareRiva", gradino(0.45, 0.65, bassa[f]))
            out[f] = np.clip(mare * (1 - m[f][..., None]) + col * m[f][..., None], 0, 255).astype(np.uint8)
        del abitato, bassa, riva, m

        img = Image.fromarray(out)
        d = ImageDraw.Draw(img)
        bordi = k > 0.5          # da vicino vie ed edifici hanno il bordo; nella mappa intera sarebbe solo sporco

        # --- 4. paesi: piazze, parchi, vie, binari, edifici
        for tid, data in osm.items():
            cx, cz = tc[tid]
            R = zona.mezzo(data)
            (xa, ya), (xb, yb) = px(cx - R, cz + R), px(cx + R, cz - R)
            if xb < 0 or yb < 0 or xa > N or ya > N:
                continue

            def tp(flat):
                return [px(cx + flat[i], cz + flat[i + 1]) for i in range(0, len(flat) - 1, 2)]

            for a in data["areas"]:
                c = C[{"piazza": "Piazza", "parco": "Parco", "campo": "Parco", "verde": "Verde", "acqua": "MareRiva"}.get(a["kind"], "Parcheggio")]
                d.polygon(tp(a["points"]), fill=c)
            vie = [(tp(wy["points"]), wy) for wy in data["ways"] if wy["kind"] != "footway"]
            vie = [(pts, wy) for pts, wy in vie if len(pts) > 1]
            if bordi:
                for pts, wy in vie:
                    if wy["kind"] != "rail":
                        d.line(pts, fill=C["CorsoOrlo" if principale(wy) else "ViaOrlo"], width=max(1, int(wy["width"] * k * 1.3)) + 2, joint="curve")
            vie.sort(key=lambda v: principale(v[1]))               # le vie principali, gialle, sopra alle altre
            for pts, wy in vie:
                if wy["kind"] == "rail":
                    d.line(pts, fill=C["Binario"], width=max(1, int(2.5 * k)))
                else:
                    d.line(pts, fill=C["Corso" if principale(wy) else "Via"], width=max(1, int(wy["width"] * k * 1.3)), joint="curve")
            if tid in scali:                                     # il fabbricato della stazione: è un modello, non è fra le case
                d.polygon(tp(scali[tid]["fabbricato"]), fill=C["Casa"], outline=C["CasaOrlo"] if bordi else None)
            for b in data["buildings"]:
                church = b["kind"] in ("church", "basilica", "chapel", "cathedral")
                d.polygon(tp(b["points"]), fill=C["Chiesa" if church else "Casa"],
                          outline=C["ChiesaOrlo" if church else "CasaOrlo"] if bordi else None)
            for b in data["buildings"] if bordi else ():         # niente contorno sui muri fra due case dello stesso isolato
                p = tp(b["points"])
                for i in b.get("comuni", ()):
                    d.line([p[i], p[(i + 1) % len(p)]], fill=C["Casa"], width=1)

        # --- la base aerea (Tools/aeroporto.py): prato, piazzali, raccordi, pista, vie, edifici, recinto
        for p in w["pois"]:
            if p.get("landmark") != "aeroporto":
                continue
            ax, az = pois[p["id"]]
            tp = lambda flat: [px(ax + flat[i], az + flat[i + 1]) for i in range(0, len(flat) - 1, 2)]
            ry = [q_[1] for q_ in tp(base["recinto"])]
            if max(ry) < 0 or min(ry) > N:
                continue
            largo = lambda m_: max(1, int(m_ * k))
            d.polygon(tp(base["recinto"]), fill=C["BasePrato"])
            for v in base["strade"]:
                d.line(tp(v["p"]), fill=C["Via"], width=largo(v["w"] * 1.2), joint="curve")
            for v in base["raccordi"]:
                d.line(tp(v["p"]), fill=C["Cemento"], width=largo(v["w"] * 1.2), joint="curve")
            for v in base["piazzali"]:
                d.polygon(tp(v["p"]), fill=C["Cemento"])
            (pxa, pza), (pxb, pzb) = base["pista"]["a"], base["pista"]["b"]
            d.line(tp([pxa, pza, pxb, pzb]), fill=C["Pista"], width=max(3, largo(base["pista"]["largo"])))
            L = math.dist((pxa, pza), (pxb, pzb))
            for s_ in range(40, int(L) - 40, 90) if k > 0.25 else ():
                q_ = [(pxa + (pxb - pxa) * t / L, pza + (pzb - pza) * t / L) for t in (s_, s_ + 45)]
                d.line(tp([v for c in q_ for v in c]), fill=C["Via"], width=max(1, largo(2.5)))
            for e_ in base["edifici"]:
                d.polygon(tp(e_["p"]), fill=C["Casa"], outline=C["CasaOrlo"] if bordi else None)
            for m_ in base["modelli"]:
                if m_["a"] * m_["b"] < 60:
                    continue
                t = math.radians(m_["r"])
                angoli = [(m_["x"] + i * m_["a"] / 2 * math.cos(t) + j * m_["b"] / 2 * math.sin(t),
                           m_["y"] - i * m_["a"] / 2 * math.sin(t) + j * m_["b"] / 2 * math.cos(t)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                d.polygon(tp([v for c in angoli for v in c]), fill=C["Hangar"], outline=C["HangarOrlo"] if bordi else None)
            for v in base["reti"]:
                d.line(tp(v["p"]), fill=C["Rete"], width=max(1, largo(3)), joint="curve")

        for p in w["pois"]:                                      # la pista di guerra di San Pancrazio (Tools/pista_guerra.py)
            if p.get("landmark") == "pista":
                x, z = pois[p["id"]]
                pg = json.load(open(os.path.join(RES, "pista_guerra.json"), encoding="utf-8"))
                sn, cs = math.sin(math.radians(pg["rotta"])), math.cos(math.radians(pg["rotta"]))
                for f_, riga in enumerate(pg["righe"]):
                    for tratto in re.finditer(r"[0-4]+", riga):
                        q_ = [(pg["v0"] + (f_ + a) * pg["lato"], pg["u0"] + b * pg["lato"]) for a, b in ((0, tratto.start()), (1.02, tratto.start()), (1.02, tratto.end()), (0, tratto.end()))]
                        d.polygon([px(x + v * sn + u * cs, z + v * cs - u * sn) for v, u in q_], fill=C["Cemento"])

        for p in w["pois"]:                                      # laghetti (World/Laghi.cs)
            if p.get("lago"):
                x, z = pois[p["id"]]
                d.polygon([px(x + a, z + b) for a, b in (map(float, v.split(",")) for v in p["lago"]["giro"].split(";"))], fill=C["MareVicino"])

        # --- 5. strade extraurbane (fuori dai paesi importati, come nel gioco)
        pezzi = []
        tipi = {r["id"]: r for r in w["roads"]}
        for geo in roads_out:
            r, flat = tipi[geo["id"]], geo["points"]
            line = [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]
            tipo = geo.get("tipo") or r["kind"]                  # "rampa" e "raccordo": i pezzi attorno a una superstrada
            stile = {"superstrada": "Superstrada", "rampa": "Superstrada", "statale": "Statale", "sterrata": "Sterrato", "ferrovia": "Binario"}.get(tipo, "Provinciale")
            larga = 2.6 if k < 0.5 else 1.3    # nella mappa intera più larghe del vero
            width = max(2, int({"rampa": 6, "raccordo": 9}.get(geo.get("tipo"), r["width"]) * k * larga))
            pezzi.append((line, stile, width, tipo))
        pezzi = [(p, c, wd, kind) for p, c, wd, kind in pezzi if len(p) > 1]
        pezzi.sort(key=lambda t: {"ferrovia": -1, "sterrata": 0, "statale": 2, "rampa": 3, "superstrada": 4}.get(t[3], 1))     # le statali sopra
        for piece, stile, width, kind in pezzi:          # prima tutti i bordi, poi i colori: gli incroci restano puliti
            d.line([px(*q_) for q_ in piece], fill=C.get(stile + "Orlo", C["ProvincialeOrlo"]), width=width + max(2, int(width * 0.5)), joint="curve")
        for piece, stile, width, kind in pezzi:
            d.line([px(*q_) for q_ in piece], fill=C[stile], width=width, joint="curve")
            if kind == "ferrovia":                               # a tratti chiari e scuri, come sulle carte
                tot = sum(math.dist(a, b) for a, b in zip(piece, piece[1:]))
                for s in range(0, int(tot) - 45, 90):
                    d.line([px(*punto(piece, s + j)[0]) for j in (0, 15, 30, 45)], fill=C["BinarioChiaro"], width=max(1, width // 2))
            if kind == "superstrada" and width >= 6:
                d.line([px(*q_) for q_ in piece], fill=C["Spartitraffico"], width=max(1, width // 6), joint="curve")

        return img

    def scrivi_paesi(img, min_x, min_z, size):
        """Nomi dei mari e dei paesi, solo per l'anteprima in Docs: nel gioco li scrive SalentoMinimap sopra la mappa."""
        N = img.width
        k, e = N / size, N / 6144.0
        d = ImageDraw.Draw(img)

        def px(x, z):
            return ((x - min_x) * k, (min_z + size - z) * k)

        def carattere(nome, punti):
            try:
                return ImageFont.truetype(nome, max(8, int(punti * e)))
            except OSError:
                return ImageFont.load_default()

        # nomi dei mari: corsivo largo, chiaro
        f = carattere("LiberationSerif-Italic.ttf", 120)
        for nome, x, z in MARI:
            x, y = px(x, z)
            for i, riga in enumerate(nome.split("\n")):
                larga = "  ".join(riga)
                d.text((x - d.textlength(larga, font=f) / 2, y + i * f.size * 1.25), larga, font=f, fill=SCRITTE_MARE)

        # nomi dei paesi: più grandi i paesi più grandi; se il posto sopra è occupato si prova sotto e ai lati
        messi = []
        voci = [(t, tc[tid]) if not t.get("frazioni") else (f, (tc[tid][0] + f["x"], tc[tid][1] + f["y"]))
                for tid, t in towns.items() for f in t.get("frazioni") or [None]]
        for t, posto in sorted(voci, key=lambda v: -v[0]["radius"]):
            f = carattere("DejaVuSans-Bold.ttf", 34 + min(22, t["radius"] / 45))
            x, y = px(*posto)
            nome = t["name"].upper()
            tw, th, rr = d.textlength(nome, font=f), f.size * 1.15, t["radius"] * k
            posti = [(x - tw / 2, y - rr - th - 8 * e), (x - tw / 2, y + rr + 8 * e),
                     (x + rr + 10 * e, y - th / 2), (x - rr - 10 * e - tw, y - th / 2)]
            libero = lambda p: all(p[0] + tw < a or p[0] > c or p[1] + th < b or p[1] > dd for a, b, c, dd in messi)
            p = next((p for p in posti if libero(p)), posti[0])
            messi.append((p[0] - 6 * e, p[1] - 4 * e, p[0] + tw + 6 * e, p[1] + th + 4 * e))
            d.text(p, nome, font=f, fill=SCRITTE, stroke_width=max(2, int(5 * e)), stroke_fill=SCRITTE_ALONE)
        return img

    if anteprima is not None:       # solo immagini di prova, senza toccare i file del gioco
        os.makedirs(anteprima[0], exist_ok=True)
        xs, zs = [p[0] for p in coast], [p[1] for p in coast]
        mx, mz = min(xs) - 400, min(zs) - 400
        lato = max(max(xs) - min(xs), max(zs) - min(zs)) + 800
        intera = disegna(mx, mz, lato, TILES * TILE_PX)
        intera.resize((2048, 2048), Image.LANCZOS).save(os.path.join(anteprima[0], "mappa_gioco.png"))        # come nel gioco
        scrivi_paesi(intera, mx, mz, lato).resize((2048, 2048), Image.LANCZOS).save(os.path.join(anteprima[0], "mappa_intera.png"))
        cx, cz = tc["galatina"]
        px0, py0 = (cx - mx) / lato * intera.width, (mz + lato - cz) / lato * intera.height
        intera.crop((int(px0 - 900), int(py0 - 700), int(px0 + 900), int(py0 + 700))).save(
            os.path.join(anteprima[0], "mappa_zoom_galatina.png"))
        for tid in anteprima[1:]:
            R = zona.mezzo(osm[tid]) + 60
            disegna(tc[tid][0] - R, tc[tid][1] - R, 2 * R, min(2048, int(2 * R / 0.75))).save(
                os.path.join(anteprima[0], f"paese_{tid}.png"))
        print("anteprime in", anteprima[0])
        return

    def riquadro_base():
        """La base aerea ha il suo riquadro di dettaglio, come un paese."""
        ax, az = pois[next(p["id"] for p in w["pois"] if p.get("landmark") == "aeroporto")]
        r = base["recinto"]
        lato = max(max(r[::2]) - min(r[::2]), max(r[1::2]) - min(r[1::2])) + 160
        x0, z0 = ax + (max(r[::2]) + min(r[::2]) - lato) / 2, az + (max(r[1::2]) + min(r[1::2]) - lato) / 2
        disegna(x0, z0, lato, 2048).save(os.path.join(OUT, "paese_aeroporto.png"), optimize=True)
        return {"id": "aeroporto", "minX": round(x0, 2), "minZ": round(z0, 2), "size": round(lato, 2)}

    if solo is not None:
        disegna(min_x, min_z, size, 1536)         # serve solo per l'acqua bassa
        indice = json.load(open(os.path.join(OUT, "minimappa.json"), encoding="utf-8"))
        if "aeroporto" in solo:
            solo.remove("aeroporto")
            indice["paesi"] = [v for v in indice["paesi"] if v["id"] != "aeroporto"] + [riquadro_base()]
        for tid in solo:
            R = zona.mezzo(osm[tid]) + 60
            disegna(tc[tid][0] - R, tc[tid][1] - R, 2 * R, min(2048, int(2 * R / 0.75))).save(os.path.join(OUT, f"paese_{tid}.png"), optimize=True)
            voce = next(v for v in indice["paesi"] if v["id"] == tid)
            voce.update(minX=round(tc[tid][0] - R, 2), minZ=round(tc[tid][1] - R, 2), size=round(2 * R, 2))
        json.dump(indice, open(os.path.join(OUT, "minimappa.json"), "w", encoding="utf-8"), indent=1)
        print("riquadri rifatti:", ", ".join(solo))
        return

    N = TILES * TILE_PX
    os.makedirs(OUT, exist_ok=True)
    # i file vecchi non si cancellano prima: vengono sovrascritti. Cancellarli faceva buttare a Unity (se aperto)
    # i loro .meta, cioè le impostazioni d'importazione delle immagini

    # dettaglio dei paesi: 0.75 m per pixel (la mappa intera è a ~4 m/px e nei vicoli si vede sgranata)
    def paese(tid):
        cx, cz = tc[tid]
        R = zona.mezzo(osm[tid]) + 60
        n = min(2048, int(2 * R / 0.75))
        disegna(cx - R, cz - R, 2 * R, n).save(os.path.join(OUT, f"paese_{tid}.png"), optimize=True)
        return {"id": tid, "minX": round(cx - R, 2), "minZ": round(cz - R, 2), "size": round(2 * R, 2)}

    lavora.paese = paese
    disegna(min_x, min_z, size, 1536)             # l'acqua bassa, prima dei riquadri: se no il mare dei paesi viene piatto
    if hasattr(os, "fork"):         # Linux e Mac: i paesi in parallelo, mentre qui si disegna la mappa intera
        with multiprocessing.get_context("fork").Pool(max(1, min(3, (os.cpu_count() or 1) - 1))) as squadra:
            attesa = squadra.map_async(lavora, list(osm), chunksize=1)
            img = disegna(min_x, min_z, size, N)
            paesi = attesa.get()
    else:
        paesi = [paese(tid) for tid in osm]
        img = disegna(min_x, min_z, size, N)
    paesi.append(riquadro_base())

    for r in range(TILES):          # r = 0 è la riga più a NORD (in alto)
        for c in range(TILES):
            tile = img.crop((c * TILE_PX, r * TILE_PX, (c + 1) * TILE_PX, (r + 1) * TILE_PX))
            tile.save(os.path.join(OUT, f"r{r}c{c}.jpg"), quality=86, optimize=True)
    json.dump({"minX": round(min_x, 2), "minZ": round(min_z, 2), "size": round(size, 2), "tiles": TILES, "tilePx": TILE_PX,
               "paesi": paesi,
               "note": "Riquadro r<riga>c<col>: riga 0 = nord. Generato da Tools/genera_minimappa.py"},
              open(os.path.join(OUT, "minimappa.json"), "w", encoding="utf-8"), indent=1)
    scrivi_paesi(img, min_x, min_z, size).resize((1024, 1024), Image.LANCZOS).save(os.path.join(HERE, "..", "Docs", "Salento", "minimappa.png"))
    print(f"minimappa {N}x{N} px ({size / N:.1f} m/px), {len(roads_out)} tratti di strada -> {OUT}")


if __name__ == "__main__":
    main()
