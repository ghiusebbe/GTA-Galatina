#!/usr/bin/env python3
"""
Muretti e guard rail veri lungo le strade fra i paesi: OpenStreetMap (barrier=guard_rail, wall=dry_stone) e carta tecnica
della Regione Puglia (DBT, strato 15: 51.000 muri nel solo Salento, dove OpenStreetMap ne ha pochi).

    python3 Tools/bordi_veri.py               # scarica una volta sola (Tools/osm_cache/) e scrive Tools/sorgenti/bordi_veri.json
                                              # (solo le strade che mancano; --tutte per rifarle da capo)
    python3 Tools/bordi_strade.py             # poi: li riporta sulle strade del gioco

Le strade del gioco sono più corte di quelle vere e non passano negli stessi punti, quindi non si possono copiare le
coordinate. Per ogni strada fra due paesi si cerca il percorso vero fra gli stessi due paesi, si guarda che cosa c'è
accanto e si scrive lato e posizione in metri veri dal primo paese.

  {"<id strada>|<da>|<a>": {"lunga": m, "bordi": [lato, tipo, da, a, ...]}}
      lato -1 = sinistra, 1 = destra andando da <da> ad <a>; tipo 1 = muretto, 2 = guard rail

Dati (c) OpenStreetMap contributors, ODbL; Regione Puglia - SIT Puglia.
"""
import heapq
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import zona

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
CACHE, USCITA = os.path.join(QUI, "osm_cache"), os.path.join(QUI, "sorgenti", "bordi_veri.json")
SERVER = ("https://overpass-api.de/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter")
DBT = "http://webapps.sit.puglia.it/arcgis/rest/services/Operationals/DBTICoperturaTopologica/MapServer/15/query"
RIQUADRO = "(39.78,17.70,40.47,18.53)"
DOMANDE = {
    "barriere.json": f'(way["barrier"="guard_rail"]{RIQUADRO};way["wall"="dry_stone"]{RIQUADRO};);',
    "strade_vere.json": f'way["highway"~"^(trunk|primary|secondary|tertiary|unclassified|trunk_link|primary_link|secondary_link)$"]{RIQUADRO};',
}
# quanto "costa" un metro di ogni strada: le provinciali vere sono secondarie e terziarie, non le superstrade
COSTO = {"trunk": 1.5, "trunk_link": 1.6, "primary": 1.0, "primary_link": 1.1, "secondary": 1.0, "secondary_link": 1.1, "tertiary": 1.05, "unclassified": 1.8}
SIGLE = {"ss275": ("SS275",), "litoranea": ("SP358", "SS173"), "litoranea_adriatica": ("SP366",), "litoranea_ionica": ("SP215", "SP91", "SP214"),
         "litoranea_cesareo": ("SP286",)}      # queste seguono la strada vera con quella sigla
ACCANTO = {1: 15.0, 2: 14.0}  # m dall'asse: più in là è il muro di un campo, non della strada
LUOGHI = {"sp_selvaggio": "portoselvaggio", "litoranea_cesareo": "portoselvaggio", "litoranea_santamaria": "portoselvaggio",
          "sp_corigliano_galatina": "galatina_cementificio"}                          # tappa che non è un paese
MX, MZ = 111320 * math.cos(math.radians(40.17)), 110574


def leggi(nome):
    p = os.path.join(CACHE, nome)
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        corpo = urllib.parse.urlencode({"data": f"[out:json][timeout:50];{DOMANDE[nome]}out tags geom;"}).encode()
        for url in SERVER:
            try:
                r = urllib.request.urlopen(urllib.request.Request(url, data=corpo, headers={"User-Agent": "salento-map-importer/1.0"}), timeout=60).read()
                json.loads(r)
                open(p, "wb").write(r)
                break
            except (OSError, ValueError) as e:
                print(f"  {url}: {e}")
        else:
            sys.exit("Nessun server di OpenStreetMap risponde: riprova più tardi")
    return json.load(open(p, encoding="utf-8"))["elements"]


def grafo(strade, sigle):
    g = {}
    for e in strade:
        t = e["tags"]
        c = COSTO[t["highway"]]
        if sigle:
            c *= 1.0 if t.get("ref", "").replace(" ", "") in sigle else 2.5
        p = [(q["lon"] * MX, q["lat"] * MZ) for q in e["geometry"]]
        for a, b in zip(p, p[1:]):      # i sensi unici non contano: interessa dove passa la strada
            L = math.dist(a, b) * c
            g.setdefault(a, []).append((b, L))
            g.setdefault(b, []).append((a, L))
    return g


def rete(g):
    """Solo la rete che collega tutto: i pezzetti staccati (cortili, strade tagliate dal riquadro) farebbero perdere la via."""
    grande, visti = set(), set()
    for n in g:
        if n in visti:
            continue
        pezzo, coda = {n}, [n]
        while coda:
            for m, _ in g[coda.pop()]:
                if m not in pezzo:
                    pezzo.add(m)
                    coda.append(m)
        visti |= pezzo
        grande = max(grande, pezzo, key=len)
    return {n: v for n, v in g.items() if n in grande}


def percorso(g, a, b):
    a, b = (min(g, key=lambda n: (n[0] - p[0]) ** 2 + (n[1] - p[1]) ** 2) for p in (a, b))
    d, da, coda = {a: 0.0}, {}, [(math.dist(a, b), a)]
    while coda:
        _, n = heapq.heappop(coda)
        if n == b:
            break
        for m, L in g[n]:
            if d[n] + L < d.get(m, 1e18):
                d[m], da[m] = d[n] + L, n
                heapq.heappush(coda, (d[m] + math.dist(m, b), m))
    out = [b]
    while out[-1] != a:
        out.append(da[out[-1]])
    return out[::-1]


def muri_regione(nome, p):
    """Muri della carta regionale a meno di 20 m dal percorso, chiesti a pezzi di 2 km."""
    file = os.path.join(CACHE, "muri_" + nome.replace("|", "_") + ".json")
    if os.path.exists(file):
        return json.load(open(file, encoding="utf-8"))
    pezzi = [p[k:k + 501:5] + p[min(k + 500, len(p) - 1):][:1] for k in range(0, len(p) - 1, 500)]

    def chiedi(pezzo):
        # la fascia va disegnata: il server accetta "distance" ma non la applica
        lati = []
        for k, (x, z) in enumerate(pezzo):
            u, v = pezzo[max(0, k - 1)], pezzo[min(len(pezzo) - 1, k + 1)]
            L = math.dist(u, v) or 1.0
            lati.append(((v[1] - u[1]) / L * 20, -(v[0] - u[0]) / L * 20))
        giro = [(x + a, z + b) for (x, z), (a, b) in zip(pezzo, lati)] + [(x - a, z - b) for (x, z), (a, b) in zip(pezzo[::-1], lati[::-1])]
        fascia = {"rings": [[[x / MX, z / MZ] for x, z in giro + giro[:1]]], "spatialReference": {"wkid": 4326}}
        corpo = urllib.parse.urlencode({"f": "json", "where": "1=1", "geometry": json.dumps(fascia), "geometryType": "esriGeometryPolygon", "inSR": 4326,
                                        "outSR": 4326, "outFields": "OBJECTID"}).encode()
        for prova in range(3):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(DBT, data=corpo, headers={"User-Agent": "salento-map-importer/1.0"}), timeout=30))
                assert "features" in r and not r.get("exceededTransferLimit"), str(r)[:200]
                return r["features"]
            except (OSError, ValueError):
                if prova == 2:
                    raise
    with ThreadPoolExecutor(3) as pool:
        unici = {f["attributes"]["OBJECTID"]: f["geometry"]["paths"] for fs in pool.map(chiedi, pezzi) for f in fs}
    linee = [[(x * MX, z * MZ) for x, z in l] for ps in unici.values() for l in ps]
    json.dump(linee, open(file, "w", encoding="utf-8"), separators=(",", ":"))
    return linee


def fuori_dai_paesi(p, A, B, da, db):
    """Il pezzo di percorso fra l'uscita dal primo paese e l'ingresso nel secondo (i paesi nel gioco sono a grandezza vera)."""
    fitto = []
    for u, v in zip(p, p[1:]):
        n = max(1, round(math.dist(u, v) / 4))
        fitto += [(u[0] + (v[0] - u[0]) * k / n, u[1] + (v[1] - u[1]) * k / n) for k in range(n)]
    i = max((k for k, q in enumerate(fitto) if zona.fuori(da, q[0] - A[0], q[1] - A[1]) < 0), default=0)
    j = min((k for k, q in enumerate(fitto) if k > i and zona.fuori(db, q[0] - B[0], q[1] - B[1]) < 0), default=len(fitto) - 1)
    return fitto[i:j + 1]


def accanto(p, barriere):
    """Che cosa c'è ai lati del percorso p (punti ogni 4 m circa)."""
    s, griglia = [0.0], {}
    for a, b in zip(p, p[1:]):
        s.append(s[-1] + math.dist(a, b))
    for k, q in enumerate(p):
        griglia.setdefault((int(q[0] // 20), int(q[1] // 20)), []).append(k)
    visti = {(lato, tipo): set() for lato in (-1, 1) for tipo in (1, 2)}
    x0, x1, z0, z1 = min(q[0] for q in p) - 20, max(q[0] for q in p) + 20, min(q[1] for q in p) - 20, max(q[1] for q in p) + 20
    for tipo, linea in barriere:
        if not (x0 < linea[0][0] < x1 and z0 < linea[0][1] < z1 or x0 < linea[-1][0] < x1 and z0 < linea[-1][1] < z1):
            continue
        for a, b in zip(linea, linea[1:]):
            L = math.dist(a, b)
            if L < 0.3:
                continue
            for h in range(max(1, round(L / 3))):
                t = (h + 0.5) / max(1, round(L / 3))
                x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                cx, cz = int(x // 20), int(z // 20)
                vicini = [k for u in (-1, 0, 1) for v in (-1, 0, 1) for k in griglia.get((cx + u, cz + v), ())]
                k = min(vicini, key=lambda k: math.dist(p[k], (x, z)), default=None)
                if k is None or not 1.5 < math.dist(p[k], (x, z)) < ACCANTO[tipo]:
                    continue
                u, v = p[max(0, k - 2)], p[min(len(p) - 1, k + 2)]
                dx, dz = v[0] - u[0], v[1] - u[1]
                # deve correre lungo la strada, non allontanarsi nei campi
                if abs(dx * (b[0] - a[0]) + dz * (b[1] - a[1])) < 0.86 * math.hypot(dx, dz) * L:
                    continue
                destra = (x - p[k][0]) * dz - (z - p[k][1]) * dx > 0
                visti[1 if destra else -1, tipo].add(k)
    out = []
    for (lato, tipo), ks in visti.items():
        pezzi = []
        for k in sorted(ks):
            if pezzi and k - pezzi[-1][1] <= 2:         # punti ogni 4 m: qui non c'è un varco vero
                pezzi[-1][1] = k
            else:
                pezzi.append([k, k])
        out += [v for i, j in pezzi if s[j] - s[i] > 5 for v in (lato, tipo, round(s[i], 1), round(s[j], 1))]
    return out, s[-1]


def strada(lavoro):
    """Una strada del gioco, tappa per tappa."""
    r, paesi = lavoro
    g = rete(grafo(leggi("strade_vere.json"), SIGLE.get(r["id"])))
    osm = [(2 if e["tags"].get("barrier") == "guard_rail" else 1, [(q["lon"] * MX, q["lat"] * MZ) for q in e["geometry"]]) for e in leggi("barriere.json")]
    out = {}
    for a, b in zip(r["towns"], r["towns"][1:]):
        (A, da), (B, db), nome = paesi[a], paesi[b], f"{r['id']}|{a}|{b}"
        p = fuori_dai_paesi(percorso(g, A, B), A, B, da, db)
        lista, lunga = accanto(p, osm + [(1, l) for l in muri_regione(nome, p)])
        out[nome] = {"lunga": round(lunga), "bordi": lista}
    return out


def main():
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    m = lambda lat, lon: (lon * MX, lat * MZ)
    paesi = {t["id"]: (m(t["lat"], t["lon"]), t) for t in w["towns"]}
    paesi.update({p["id"]: (m(p["lat"], p["lon"]), {"radius": 60}) for p in w["pois"] if p["id"] in LUOGHI.values()})
    lavori = [(r, paesi) for r in w["roads"] if r["kind"] not in ("ferrovia", "superstrada", "sterrata")]    # le sterrate vanno a luoghi inventati
    servono = {f"{r['id']}|{a}|{b}" for r, _ in lavori for a, b in zip(r["towns"], r["towns"][1:])}
    out = {}
    if "--tutte" not in sys.argv and os.path.exists(USCITA):
        out = {k: v for k, v in json.load(open(USCITA, encoding="utf-8")).items() if k in servono}
        lavori = [(r, p) for r, p in lavori if any(f"{r['id']}|{a}|{b}" not in out for a, b in zip(r["towns"], r["towns"][1:]))]
    for nome in DOMANDE:
        leggi(nome)
    with ProcessPoolExecutor() as pool:
        for o in pool.map(strada, lavori):
            out.update(o)
            for nome, v in o.items():
                q = [sum(y - x for l, t, x, y in zip(*[iter(v["bordi"])] * 4) if t == k) / 2 / max(v["lunga"], 1) for k in (1, 2)]
                print(f"  {nome:42} {v['lunga'] / 1000:5.1f} km veri   muretto {q[0]:4.0%}   guard rail {q[1]:4.0%}", flush=True)
    json.dump(out, open(USCITA, "w", encoding="utf-8"), separators=(",", ":"))


if __name__ == "__main__":
    main()
