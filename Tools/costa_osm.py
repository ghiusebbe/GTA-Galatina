#!/usr/bin/env python3
"""
Costa vera del Salento da OpenStreetMap (natural=coastline) -> world.json "coastline".

Prende la linea di costa della terraferma (non le isole), la taglia dentro il riquadro della mappa
(a ovest il meridiano OVEST, a nord il parallelo NORD: un chilometro di gioco oltre il "confine" di world.json) e la semplifica
(Douglas-Peucker, TOLLERANZA metri veri). Vicino ai paesi di mare la costa è "piegata" (vedi piega())
perché combaci con la costa vera del paese: i punti salvati NON sono più coordinate geografiche esatte.

Uso:   blender -b --python Tools/costa_osm.py          (oppure python3 Tools/costa_osm.py)
       python3 Tools/costa_osm.py --paese castro          (rifà solo la costa attorno a un paese, da osm_cache/<paese>.osm: il resto
                                                           non si muove di un millimetro. Si usa quando cambiano i suoi "lobi")
       python3 Tools/costa_osm.py --allunga               (dopo aver spostato OVEST o NORD più in fuori: aggiunge solo i due pezzi
                                                           nuovi, a nord e a ovest; i vertici che c'erano non si toccano)
Dopo va rilanciato Tools/punte.py, che rimette le punte a misura vera (torri di Porto Cesareo).
Il download resta in Tools/osm_cache/costa_salento.json: per riscaricarlo cancella il file.
Dati © OpenStreetMap contributors (ODbL).
"""
import json, math, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from functools import partial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from proiezione import LARGHI, LUNGHI, Piega, Proiezione  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "world.json")
CACHE = os.path.join(QUI, "osm_cache", "costa_salento.json")
OVEST, NORD = 17.666, 40.55
SERVER = ("https://overpass-api.de/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter")
TOLLERANZA = 80.0   # m veri (in gioco la mappa è in scala 0.35: ~28 m)


def scarica():
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    q = f'[out:json][timeout:50];way["natural"="coastline"](39.70,{OVEST - 0.10:.2f},{NORD + 0.06:.2f},18.60);out geom;'
    for url in SERVER:
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "salento-map-importer/1.0"})
            data = json.load(urllib.request.urlopen(req, timeout=60))
            break
        except (OSError, ValueError) as e:
            print(f"  {url}: {e}")
    else:
        sys.exit("Nessun server di OpenStreetMap risponde: riprova più tardi")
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
    """Funzione (lat, lon) -> coordinate di gioco della costa, allineata ai paesi di mare (vedi proiezione.Piega)."""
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
                    r = d.get("radius") or t["radius"]
                    paesi.append((reale(t["lat"], t["lon"]), partial(zona.raggio, {"radius": r, "lobi": t.get("lobi")}) if t["id"] in LARGHI else r))

    pi = Piega(pro, paesi)

    def f(lat, lon):
        """(x, z di gioco, vicino a un paese di mare?, "" oppure "dentro" un paese lungo o "salta": lì accanto, dove non c'è posto)"""
        px, py = reale(lat, lon)
        x, y = (float(v) for v in pi.gioco(px, py))
        vicino, posto = any(math.hypot(px - cx, py - cy) < 3.5 * (R(px - cx, py - cy) if callable(R) else R) for (cx, cy), R in paesi), []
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


def solo_paese(nome):
    """La costa vera attorno a un paese al posto di quella che c'è in world.json; i due capi si attaccano ai vertici più vicini."""
    ways = []
    r = ET.parse(os.path.join(QUI, "osm_cache", nome + ".osm")).getroot()
    nodi = {n.get("id"): {"lat": float(n.get("lat")), "lon": float(n.get("lon"))} for n in r.iter("node")}
    for w in r.iter("way"):
        if any(t.get("k") == "natural" and t.get("v") == "coastline" for t in w.iter("tag")):
            refs = [n.get("ref") for n in w.iter("nd") if n.get("ref") in nodi]
            ways.append({"id": w.get("id"), "nodes": refs, "geometry": [nodi[i] for i in refs]})
    world = json.load(open(WORLD, encoding="utf-8"))
    pro, (f, inversa, _) = Proiezione(world), piega(world)
    t = next(t for t in world["towns"] if t["id"] == nome)
    cx, cy = pro.metri(t["lat"], t["lon"])
    vera = max(catene(ways), key=len)
    vera = [p for p in vera if math.hypot(pro.metri(*p)[0] - cx, pro.metri(*p)[1] - cy) < 1900][::-1]       # stesso verso di world.json
    nuova = semplifica(vera, [f(*p)[:2] for p in vera], lambda i: 4.0)
    nuova = [f(*p)[:2] for p in nuova]
    c = [pro.gioco(p["lat"], p["lon"]) for p in world["coastline"]]
    vicino = lambda q: min(range(len(c)), key=lambda i: math.dist(c[i], q))
    a, b = vicino(nuova[0]), vicino(nuova[-1])
    assert a < b, "costa al contrario"
    def gomito(p, q, r):
        """Gradi di svolta in q."""
        g = math.degrees(math.atan2(r[1] - q[1], r[0] - q[0]) - math.atan2(q[1] - p[1], q[0] - p[0]))
        return abs((g + 180) % 360 - 180)
    while a > 1 and gomito(c[a - 2], c[a - 1], nuova[0]) > 50:   # la costa vecchia rientrava: si riattacca un vertice più in là
        a -= 1
    while b < len(c) - 2 and gomito(nuova[-1], c[b + 1], c[b + 2]) > 50:
        b += 1
    print(f"{nome}: vertici {a}-{b} di {len(c)} sostituiti con {len(nuova)}; ai due capi si attacca a {math.dist(c[a], nuova[0]):.1f} e {math.dist(c[b], nuova[-1]):.1f} m")
    punti = [(p["lat"], p["lon"]) for p in world["coastline"]]
    scrivi(punti[:a] + [inversa(*q) for q in nuova] + punti[b + 1:])


def scrivi(poligono):
    testo = open(WORLD, encoding="utf-8").read()
    righe = ",\n".join(f'    {{ "lat": {la:.6f}, "lon": {lo:.6f} }}' for la, lo in poligono)
    nuovo, n = re.subn(r'"coastline": \[.*?\]', '"coastline": [\n' + righe + "\n  ]", testo, count=1, flags=re.S)
    assert n == 1
    open(WORLD, "w", encoding="utf-8", newline="\n").write(nuovo)
    print("world.json aggiornato")


def terraferma():
    data = scarica()
    ways = [e for e in data["elements"] if e["type"] == "way" and e.get("geometry")]
    linee = catene(ways)
    terra = max(linee, key=len)   # la terraferma: la linea con più punti
    print(f"{len(ways)} tratti di costa, {len(linee)} linee; terraferma {len(terra)} punti")
    return terra


def ritaglia(terra, ovest, nord):
    """La costa OSM ha la terra a SINISTRA: dallo Ionio scende a Leuca e risale sull'Adriatico.
    Si tiene il tratto dentro il riquadro: dall'ingresso da ovest (lon 'ovest') all'uscita a nord (lat 'nord')."""
    def taglia(a, b, lon=None, lat=None):
        t = (lon - a[1]) / (b[1] - a[1]) if lon is not None else (lat - a[0]) / (b[0] - a[0])
        return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))

    i0 = next(i for i in range(len(terra) - 1)
              if terra[i][1] < ovest <= terra[i + 1][1] and terra[i][0] < nord)
    i1 = next(i for i in range(i0 + 1, len(terra) - 1)
              if terra[i][0] <= nord < terra[i + 1][0] and terra[i][1] > 18.0)
    return [taglia(terra[i0], terra[i0 + 1], lon=ovest)] + terra[i0 + 1:i1 + 1] + \
           [taglia(terra[i1], terra[i1 + 1], lat=nord)]


def allunga():
    """Aggiunge a world.json la costa fra il riquadro di prima e quello di OVEST e NORD; i vertici che c'erano restano al loro posto."""
    world = json.load(open(WORLD, encoding="utf-8"))
    pro, (f, inversa, _) = Proiezione(world), piega(world)
    c = [(p["lat"], p["lon"]) for p in world["coastline"]]
    nord, ovest = c[0]                                           # l'angolo di prima
    if nord >= NORD - 1e-6 and ovest <= OVEST + 1e-6:
        return print("costa già lunga fin qui: niente da aggiungere")
    terra = terraferma()
    grande, piccolo = ritaglia(terra, OVEST, NORD), ritaglia(terra, ovest, nord)
    da, a = grande.index(piccolo[1]), grande.index(piccolo[-2])
    pezzi = []
    for nome, p, capo in (("ovest", grande[:da] + piccolo[:1], c[-1]), ("nord", piccolo[-1:] + grande[a + 1:], c[1])):
        W = [f(*q) for q in p]
        p = semplifica(p, [w[:2] for w in W], lambda i: 4.0 if W[i][2] else TOLLERANZA * world["mapScale"])
        p = [tuple(round(float(v), 6) for v in inversa(*f(*q)[:2])) for q in p]
        comune, p = (p[-1], p[:-1]) if nome == "ovest" else (p[0], p[1:])      # il capo comune c'è già: è il vertice tagliato sul vecchio bordo
        print(f"{nome}: {len(p)} punti nuovi; il capo comune cade a {math.dist(pro.gioco(*comune), pro.gioco(*capo)):.1f} m da quello che c'era")
        pezzi.append(p[::-1])                                    # nel verso di world.json
    scrivi([(NORD, OVEST)] + pezzi[1] + c[1:] + pezzi[0])


def main():
    if "--paese" in sys.argv:
        return solo_paese(sys.argv[sys.argv.index("--paese") + 1])
    if "--allunga" in sys.argv:
        return allunga()
    tratto = ritaglia(terraferma(), OVEST, NORD)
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

    scrivi(poligono)


if __name__ == "__main__":
    main()
