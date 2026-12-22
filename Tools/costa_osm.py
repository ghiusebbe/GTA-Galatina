#!/usr/bin/env python3
"""
Costa vera del Salento da OpenStreetMap (natural=coastline) -> world.json "coastline".

Prende la linea di costa della terraferma (non le isole), la taglia dentro il riquadro della mappa
(a ovest il meridiano 17.70, a nord il parallelo 40.45, come la costa a mano di prima) e la semplifica
(Douglas-Peucker, TOLLERANZA metri veri). Vicino ai paesi di mare la costa è "piegata" (vedi piega())
perché combaci con la costa vera del paese: i punti salvati NON sono più coordinate geografiche esatte.

Uso:   blender -b --python Tools/costa_osm.py          (oppure python3 Tools/costa_osm.py)
Il download resta in Tools/osm_cache/costa_salento.json: per riscaricarlo cancella il file.
Dati © OpenStreetMap contributors (ODbL).
"""
import json, math, os, re, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from proiezione import Proiezione  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "world.json")
CACHE = os.path.join(QUI, "osm_cache", "costa_salento.json")
OVEST, NORD = 17.70, 40.45
# Paesi di più cerchi lungo la riva, con altri luoghi vicini che non si devono spostare: in scala vera solo dentro, e fuori la costa resta
# dov'era. In mezzo si salta il pezzo che non ci sta (qualche km vero in cento metri di gioco) con una linea dritta.
LUNGHI = ("santamaria",)
TOLLERANZA = 80.0   # m veri (in gioco la mappa è in scala 0.35: ~28 m)


def scarica():
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    q = '[out:json][timeout:120];way["natural"="coastline"](39.70,17.60,40.55,18.60);out geom;'
    req = urllib.request.Request("https://overpass-api.de/api/interpreter",
                                 data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "salento-map-importer/1.0"})
    data = json.load(urllib.request.urlopen(req, timeout=180))
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(data, open(CACHE, "w", encoding="utf-8"))
    return data


def catene(ways):
    """Unisce i tratti di costa (fine di uno = inizio del successivo) in linee continue."""
    per_inizio = {}
    for w in ways:
        per_inizio.setdefault(w["nodes"][0], []).append(w)
    usati, linee = set(), []
    for w in ways:
        if w["id"] in usati:
            continue
        usati.add(w["id"])
        pts, nodi = list(w["geometry"]), list(w["nodes"])
        # avanti
        while True:
            nxt = [x for x in per_inizio.get(nodi[-1], []) if x["id"] not in usati]
            if not nxt:
                break
            usati.add(nxt[0]["id"]); pts += nxt[0]["geometry"][1:]; nodi += nxt[0]["nodes"][1:]
        # indietro
        per_fine = {x["nodes"][-1]: x for x in ways if x["id"] not in usati}
        while nodi[0] in per_fine and per_fine[nodi[0]]["id"] not in usati:
            p = per_fine.pop(nodi[0]); usati.add(p["id"])
            pts = p["geometry"][:-1] + pts; nodi = p["nodes"][:-1] + nodi
        linee.append([(g["lat"], g["lon"]) for g in pts])
    return linee


def semplifica(pts, P, tol):
    """Douglas-Peucker su P (coordinate di gioco); tol(i) = tolleranza ammessa sul punto i."""
    tieni = [False] * len(pts); tieni[0] = tieni[-1] = True
    pila = [(0, len(pts) - 1)]
    while pila:
        a, b = pila.pop()
        (ax, ay), (bx, by) = P[a], P[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-9
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            d = abs((P[i][0] - ax) * dy - (P[i][1] - ay) * dx) / L
            if d > best:
                best, bi = d, i
        if bi >= 0 and best > tol(bi):
            tieni[bi] = True
            pila += [(a, bi), (bi, b)]

    # la semplificazione può far incrociare la linea (lingue di terra strette): lì si rimette il punto
    # originale a metà del tratto, finché nessun lato ne taglia un altro (il gioco triangola il poligono)
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    while True:
        ids = [i for i, k in enumerate(tieni) if k]
        rotti = set()
        for u in range(len(ids) - 1):
            a, b = P[ids[u]], P[ids[u + 1]]
            for v in range(u + 2, len(ids) - 1):
                c, d = P[ids[v]], P[ids[v + 1]]
                if cr(a, b, c) * cr(a, b, d) < 0 and cr(c, d, a) * cr(c, d, b) < 0:
                    rotti |= {u, v}
        if not rotti:
            break
        if all(ids[u + 1] - ids[u] == 1 for u in rotti):
            raise SystemExit(f"la costa si incrocia da sola attorno a {[tuple(round(c) for c in P[ids[u]]) for u in sorted(rotti)]}")
        for u in rotti:
            if ids[u + 1] - ids[u] > 1:
                tieni[(ids[u] + ids[u + 1]) // 2] = True
    return [p for p, k in zip(pts, tieni) if k]


def piega(world):
    """
    Funzione (lat, lon) -> coordinate di gioco della costa, allineata ai paesi di mare.
    Il gioco mette i paesi in scala vera attorno al loro centro e la campagna in scala mapScale: senza
    correzione, al bordo del paese la costa vera e quella in scala non combaciano (cuneo di mare a Gallipoli).
    Ogni punto si sposta in direzione radiale dal centro del paese: entro il raggio R è in scala vera
    (combacia con la maschera del paese), oltre lo spostamento cala come exp(-(d-R)/L) con L = 2.5 R,
    abbastanza piano da non ripiegare la linea (serve L > R (1-s)/s).
    """
    s = world["mapScale"]
    assert 2.5 > (1 - s) / s, "scala troppo piccola per L = 2.5 R: la costa si ripiegherebbe"
    pro = Proiezione(world)
    reale = pro.metri

    paesi, lunghi = [], []
    for t in world["towns"]:
        p = os.path.join(os.path.dirname(WORLD), "towns", t["id"] + ".json")
        if os.path.exists(p):
            d = json.load(open(p, encoding="utf-8"))
            if d.get("maskSize", 0) > 0 and d.get("maskRuns"):
                if t["id"] in LUNGHI:
                    lunghi.append((reale(t["lat"], t["lon"]), d))
                else:
                    paesi.append((reale(t["lat"], t["lon"]), d.get("radius") or t["radius"]))

    def f(lat, lon):
        """(x, z di gioco, vicino a un paese di mare?, "" oppure "dentro" un paese lungo o "salta": lì accanto, dove non c'è posto)"""
        px, py = reale(lat, lon)
        (x, y), vicino, posto = pro.accorcia(px, py), False, []
        for (cx, cy), R in paesi:
            dx, dy = px - cx, py - cy
            d = math.hypot(dx, dy)
            if d < 1e-6:
                continue
            # quanto manca alla scala vera nel punto (o sul bordo del paese, se è fuori)
            k = min(d, R) / d
            gx, gy = pro.accorcia(cx + dx * k, cy + dy * k)
            ox, oy = pro.accorcia(cx, cy)
            cala = math.exp(-max(0.0, d - R) / (2.5 * R))
            x += (ox + dx * k - gx) * cala
            y += (oy + dy * k - gy) * cala
            vicino |= d < 3.5 * R
        for (cx, cy), zona_ in lunghi:
            dx, dy = px - cx, py - cy
            d = math.hypot(dx, dy)
            if d < 1e-6:
                continue
            e = zona.fuori(zona_, dx, dy)                         # metri fuori dal paese, e il punto del bordo più vicino
            qx, qy = dx, dy
            if e > 0:
                a, b, r = min(zona.cerchi(zona_), key=lambda c: math.hypot(dx - c[0], dy - c[1]) - c[2])
                m = math.hypot(dx - a, dy - b)
                qx, qy = a + (dx - a) * r / m, b + (dy - b) * r / m
            gx, gy = pro.accorcia(cx + qx, cy + qy)
            ox, oy = pro.accorcia(cx, cy)
            sx, sy = ox + qx - gx, oy + qy - gy                  # quanto manca lì alla scala vera
            manca, R = math.hypot(sx, sy), math.hypot(qx, qy)
            if e < 1.1 * manca * R / max(1, R - manca):          # dentro, o dove in scala ridotta ci cadrebbe ancora
                x, y, vicino = x + sx, y + sy, True
                posto.append("dentro" if e <= 0 else "salta")
        return x, y, vicino, posto[0] if posto else ""

    def inversa(x, y):
        return pro.vero(x, y)

    return f, inversa, len(paesi) + len(lunghi)


def main():
    data = scarica()
    ways = [e for e in data["elements"] if e["type"] == "way" and e.get("geometry")]
    linee = catene(ways)
    terra = max(linee, key=len)   # la terraferma: la linea con più punti
    print(f"{len(ways)} tratti di costa, {len(linee)} linee; terraferma {len(terra)} punti")

    # la costa OSM ha la terra a SINISTRA: dallo Ionio scende a Leuca e risale sull'Adriatico.
    # Si tiene il tratto dentro il riquadro: dall'ingresso da ovest (lon 17.70) all'uscita a nord (lat 40.45).
    def taglia(a, b, lon=None, lat=None):
        t = (lon - a[1]) / (b[1] - a[1]) if lon is not None else (lat - a[0]) / (b[0] - a[0])
        return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))

    i0 = next(i for i in range(len(terra) - 1)
              if terra[i][1] < OVEST <= terra[i + 1][1] and terra[i][0] < NORD)
    i1 = next(i for i in range(i0 + 1, len(terra) - 1)
              if terra[i][0] <= NORD < terra[i + 1][0] and terra[i][1] > 18.0)
    tratto = [taglia(terra[i0], terra[i0 + 1], lon=OVEST)] + terra[i0 + 1:i1 + 1] + \
             [taglia(terra[i1], terra[i1 + 1], lat=NORD)]
    world = json.load(open(WORLD, encoding="utf-8"))
    f, inversa, n_paesi = piega(world)
    posto = [f(*p)[3] for p in tratto]                           # prima e dopo un paese lungo si salta il pezzo che non ci sta
    if "dentro" in posto:
        a, b = posto.index("dentro"), len(posto) - posto[::-1].index("dentro")
        tratto = tratto[:posto.index("salta")] + tratto[a:b] + tratto[len(posto) - posto[::-1].index("salta"):]
    W = [f(la, lo) for la, lo in tratto]
    # lontano dai paesi basta TOLLERANZA; vicino serve il dettaglio della maschera (celle da 4 m)
    tratto = semplifica(tratto, [(x, y) for x, y, *_ in W],
                        lambda i: 4.0 if W[i][2] else TOLLERANZA * world["mapScale"])
    tratto = [inversa(*f(la, lo)[:2]) for la, lo in tratto]
    print(f"piegata attorno a {n_paesi} paesi di mare")

    # stesso verso della costa a mano: angolo NO, lungo il nord, giù per l'Adriatico, Leuca, su per lo Ionio
    poligono = [(NORD, OVEST)] + tratto[::-1]
    print(f"costa: {len(poligono)} punti (ovest {tratto[0][0]:.4f}N, nord {tratto[-1][1]:.4f}E)")

    testo = open(WORLD, encoding="utf-8").read()
    righe = ",\n".join(f'    {{ "lat": {la:.6f}, "lon": {lo:.6f} }}' for la, lo in poligono)
    nuovo, n = re.subn(r'"coastline": \[.*?\]', '"coastline": [\n' + righe + "\n  ]", testo, count=1, flags=re.S)
    assert n == 1
    open(WORLD, "w", encoding="utf-8", newline="\n").write(nuovo)
    print("world.json aggiornato")


if __name__ == "__main__":
    main()
