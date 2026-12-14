#!/usr/bin/env python3
"""
Semafori veri da OpenStreetMap -> "semafori" in towns/<paese>.json.

    python3 Tools/semafori.py [<paese>...]                    # senza paesi: tutti
    python3 Tools/semafori.py --controllo <cartella> [<paese>...]   # disegna gli incroci sulla foto aerea (pillow)

Legge Tools/osm_cache/<paese>.osm (osm_download.py --town). OSM segna i semafori in due modi: sul nodo dell'incrocio,
oppure uno per braccio prima dell'incrocio (o sulle strisce). Qui i segni vicini diventano un incrocio solo, con un
semaforo per ogni braccio percorribile. Un attraversamento semaforico lontano dagli incroci resta da solo.
  semafori: [{x, y, bracci: [x, y, dx, dy, larghezza, fase, ...]}]
  x, y = metri dal centro del paese; per ogni braccio: punto d'arresto sull'asse della via, verso di chi arriva,
  larghezza della via (negativa = senso unico), fase (0 = strada principale, 1 = le altre: hanno il verde a turno).
Di solito lo lancia Tools/viabilita.py, che prima mette i sensi unici: da una via in uscita non arriva nessuno, niente semaforo.
"""
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
PRIORITA = {"trunk": 3, "primary": 3, "secondary": 2, "tertiary": 2, "unclassified": 1, "residential": 1, "living_street": 0}
VICINO, UNITI = 28.0, 32.0     # segno -> incrocio lungo la via; incroci dello stesso impianto (doppie carreggiate)


def prio(kind):
    return PRIORITA.get(kind.replace("_link", ""))


def segni(osm, local):
    """Semafori [(x, y, solo_strisce)] e strisce pedonali [(x, y)]"""
    out, strisce = [], []
    for n in ET.parse(osm).getroot().iter("node"):
        g = {t.get("k"): t.get("v") for t in n.iter("tag")}
        auto = g.get("highway") == "traffic_signals"
        p = local(float(n.get("lon")), float(n.get("lat")))
        if g.get("highway") == "crossing" or g.get("crossing"):
            strisce.append(p)
        if auto or g.get("crossing") == "traffic_signals" or g.get("crossing:signals") == "yes":
            out.append((*p, not auto))
    return out, strisce


def rete(ways):
    """{vertice: [(vicino, via)]} con le sole vie dove passano le auto."""
    g = {}
    for w in ways:
        if prio(w["kind"]) is None:
            continue
        p = list(zip(w["points"][::2], w["points"][1::2]))
        for a, b in zip(p, p[1:]):
            if a != b:
                g.setdefault(a, []).append((b, w))
                g.setdefault(b, []).append((a, w))
    return g


def contromano(ways):
    """{(da, a)}: i tratti che non si possono percorrere in quel verso (campo "senso" messo da viabilita.py)."""
    no = set()
    for w in ways:
        if w.get("senso") and prio(w["kind"]) is not None:
            p = list(zip(w["points"][::2], w["points"][1::2]))
            no |= {(b, a) if w["senso"] > 0 else (a, b) for a, b in zip(p, p[1:])}
    return no


def aggancia(p, g, entro=7.0):
    """Punto della rete più vicino: (distanza, a, b, punto)"""
    best = None
    for a, vic in g.items():
        if abs(a[0] - p[0]) > 400 or abs(a[1] - p[1]) > 400:
            continue
        for b, _ in vic:
            vx, vy = b[0] - a[0], b[1] - a[1]
            t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy)))
            q = (a[0] + vx * t, a[1] + vy * t)
            d = math.dist(p, q)
            if d <= entro and (best is None or d < best[0]):
                best = (d, a, b, q)
    return best


def incroci_vicini(q, a, b, g, entro):
    """Incroci (3 vie o più) raggiungibili dal punto q del tratto a-b: {incrocio: metri}"""
    dist, coda = {}, [(math.dist(q, a), a), (math.dist(q, b), b)]
    while coda:
        coda.sort()
        d, v = coda.pop(0)
        if v in dist or d > entro:
            continue
        dist[v] = d
        if len(g[v]) < 3:          # oltre un incrocio non si va
            coda += [(d + math.dist(v, n), n) for n, _ in g[v]]
    return {v: d for v, d in dist.items() if len(g[v]) >= 3}


def lungo(v, n, g, metri):
    """Cammina da v verso n per 'metri': (punto, verso di chi torna a v). Si ferma prima dell'incrocio dopo."""
    fatto = 0.0
    while True:
        L = math.dist(v, n)
        ultimo = len(g[n]) != 2
        if fatto + L >= metri or ultimo:
            s = min(metri - fatto, L * (0.7 if ultimo else 1.0))
            u = ((v[0] - n[0]) / L, (v[1] - n[1]) / L)
            return (v[0] - u[0] * s, v[1] - u[1] * s), u, fatto + s
        fatto += L
        v, n = n, next(x for x, _ in g[n] if x != v)


def impianti(segnali, strisce, g, contro=frozenset()):
    """Dai segni di OSM agli impianti veri: [{x, y, bracci}]"""
    nodi, soli = {}, []            # incrocio -> segni che gli appartengono
    for x, y, pedoni in segnali:
        h = aggancia((x, y), g)
        if not h:
            continue
        vic = incroci_vicini(h[3], h[1], h[2], g, VICINO)
        if vic:
            nodi.setdefault(min(vic, key=vic.get), []).append((h, pedoni, min(vic.values())))
        else:
            soli.append(h)
    for v in [v for v, s in nodi.items() if all(x[1] for x in s) and len(s) == 1 and s[0][2] > 12]:
        soli.append(nodi.pop(v)[0][0])      # strisce col semaforo a metà via, non un incrocio

    gruppi = []
    for v in nodi:
        dentro = [gr for gr in gruppi if any(math.dist(v, u) <= UNITI for u in gr)]
        gruppi = [gr for gr in gruppi if gr not in dentro] + [sum(dentro, []) + [v]]

    fuori = []
    for gr in gruppi:
        c = (sum(v[0] for v in gr) / len(gr), sum(v[1] for v in gr) / len(gr))
        segni_qui = [(h[3], 2.5) for v in gr for h, _, _ in nodi[v]] + [(q, 4.0) for q in strisce if math.dist(q, c) < 60]
        # l'impianto comprende anche gli incroci di mezzo (senza un segno loro) di una doppia carreggiata
        area = set(gr) | {v for v in g if len(g[v]) >= 3 and math.dist(v, c) < max([8.0] + [math.dist(c, u) for u in gr])}
        coda = list(area)                                 # e quelli attaccati (due bocche di via a pochi metri)
        while coda:
            v = coda.pop()
            for u in {x for n, _ in g[v] for x in incroci_vicini(v, n, n, {**g, v: []}, 12.0)}:
                if u not in area and math.dist(u, c) < 30:
                    area.add(u)
                    coda.append(u)
        bracci = []
        for v in area:
            larghe = [w["width"] for _, w in g[v]]
            for n, w in g[v]:
                if (n, v) in contro:
                    continue                              # senso unico in uscita: di lì non arriva nessuno
                # dove porta questa via? se a un altro incrocio dell'impianto non è un braccio
                p, u, fatto = lungo(v, n, g, 45.0)
                capo, prec = n, v
                while len(g[capo]) == 2:
                    prec, capo = capo, next((x for x, _ in g[capo] if x != prec), prec)
                    if capo == v or capo in area:
                        break
                if capo in area or fatto < 8.0:
                    continue
                stop = max([x for i, x in enumerate(larghe) if g[v][i][0] != n] or [6.0]) / 2 + 4.0
                for s, prima in segni_qui:                # la linea sta al segno di OSM su questo braccio, e prima delle strisce
                    for m in range(3, 29):
                        q = lungo(v, n, g, m)[0]
                        if math.dist(q, s) < 1.2 and stop - 5 < m < stop + 8:
                            stop = max(stop, m + prima)
                            break
                p, u, _ = lungo(v, n, g, min(stop, 28.0))
                bracci.append({"p": p, "u": u, "w": -w["width"] if w.get("senso") else w["width"], "k": prio(w["kind"])})
        # doppie carreggiate e vie parallele possono dare due punti quasi uguali
        tenuti = []
        for b in sorted(bracci, key=lambda b: (-b["k"], -abs(b["w"]))):
            if all(math.dist(b["p"], t["p"]) > 4 or b["u"][0] * t["u"][0] + b["u"][1] * t["u"][1] < 0.7 for t in tenuti):
                tenuti.append(b)
        if len(tenuti) < (1 if contro else 2):
            continue
        a0 = math.atan2(tenuti[0]["u"][1], tenuti[0]["u"][0])
        for b in tenuti:
            b["f"] = 0 if abs(math.cos(math.atan2(b["u"][1], b["u"][0]) - a0)) > 0.707 else 1
        fuori.append((c, tenuti))
    for d, a, b, q in soli:
        w = next(w for n, w in g[a] if n == b)
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        if all(math.dist(q, c) > 25 and all(math.dist(q, t["p"]) > 15 for t in bb) for c, bb in fuori):
            fuori.append((q, [{"p": (q[0] - u[0] * s * 3.5, q[1] - u[1] * s * 3.5), "u": (u[0] * s, u[1] * s), "w": -w["width"] if w.get("senso") else w["width"],
                               "k": prio(w["kind"]), "f": 0} for s in (1, -1) if ((a, b) if s > 0 else (b, a)) not in contro]))
    return [{"x": round(c[0], 1), "y": round(c[1], 1),
             "bracci": [round(v, 2) for b in bb for v in (*b["p"], *b["u"], b["w"], b["f"])]} for c, bb in fuori]


def carica(paese):
    d = json.load(open(os.path.join(RES, "towns", paese + ".json"), encoding="utf-8"))
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    return d, math.cos(math.radians(w["origin"]["lat"])), [t["id"] for t in w["towns"]]


def elabora(paese):
    osm = os.path.join(QUI, "osm_cache", paese + ".osm")
    if not os.path.exists(osm):
        print(f"  {paese}: manca {osm} (osm_download.py --town {paese}), saltato")
        return
    d, cos0, _ = carica(paese)
    s = impianti(*segni(osm, lambda lon, lat: ((lon - d["centerLon"]) * 111320 * cos0, (lat - d["centerLat"]) * 110574)), rete(d["ways"]), contromano(d["ways"]))
    if not s and not d.get("semafori"):
        return
    d["semafori"] = s
    json.dump(d, open(os.path.join(RES, "towns", paese + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"  {paese}: {len(d['semafori'])} impianti, {sum(len(s['bracci']) // 6 for s in d['semafori'])} semafori")


def controllo(paese, cartella):
    from PIL import ImageDraw
    import controlla_aerea as ca
    os.makedirs(os.path.join(cartella, "cache"), exist_ok=True)
    d, cos0, _ = carica(paese)
    tiles, lato = [], 45.0
    for i, s in enumerate(d.get("semafori", [])):
        x0, y0 = s["x"], s["y"]
        im = ca.foto(cartella, 2023, d["centerLat"] + y0 / 110574, d["centerLon"] + x0 / (111320 * cos0), lato, 111320 * cos0)
        z = ca.LATO / 2 / lato

        def px(x, y):
            return ca.LATO / 2 + (x - x0) * z, ca.LATO / 2 - (y - y0) * z

        dr = ImageDraw.Draw(im)
        for w in d["ways"]:
            if prio(w["kind"]) is not None:
                dr.line([px(x, y) for x, y in zip(w["points"][::2], w["points"][1::2])], fill=(255, 235, 60), width=1)
        b = s["bracci"]
        for k in range(0, len(b), 6):
            x, y, dx, dy, w, f = b[k:k + 6]
            w = abs(w)
            col = (60, 255, 90) if f == 0 else (255, 60, 60)
            dr.line([px(x, y), px(x + dy * w / 2, y - dx * w / 2)], fill=col, width=4)
            dr.line([px(x - dx * 8, y - dy * 8), px(x, y)], fill=col, width=2)
        dr.text((6, 4), f"{paese} {i}", fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(im)
    if tiles:
        from PIL import Image
        n = 4
        L = tiles[0].width
        o = Image.new("RGB", (n * L, (len(tiles) + n - 1) // n * L))
        for i, t in enumerate(tiles):
            o.paste(t, (i % n * L, i // n * L))
        o.save(os.path.join(cartella, f"semafori_{paese}.jpg"), quality=88)


def _verifica():
    # incrocio a croce con un segno sul nodo: quattro bracci, due fasi, ognuno guarda verso il centro
    ways = [{"kind": "secondary", "width": 8, "points": [-60, 0, 0, 0, 60, 0]}, {"kind": "residential", "width": 6, "points": [0, -60, 0, 0, 0, 60]}]
    s = impianti([(0.5, 0.3, False)], [(20, 0)], rete(ways))
    b = [s[0]["bracci"][i:i + 6] for i in range(0, 24, 6)]
    assert len(s) == 1 and len(s[0]["bracci"]) == 24 and [x[5] for x in b].count(0) == 2
    assert all(x[0] * x[2] + x[1] * x[3] < 0 for x in b) and all(x[5] == (0 if abs(x[2]) > 0.9 else 1) for x in b)
    assert max(x[0] for x in b) == 8.0       # strisce a 20 m: troppo lontane, la linea resta a mezza via larga + 4
    assert max(x[0] for x in [impianti([(0, 0, False)], [(6, 0)], rete(ways))[0]["bracci"][i:i + 6] for i in range(0, 24, 6)]) == 9.0
    # lo stesso incrocio segnato braccio per braccio resta un impianto solo; strisce a metà via: due semafori
    assert len(impianti([(12, 0, False), (-12, 0, False), (0, 11, True)], [], rete(ways))) == 1
    assert len(impianti([(45, 0, True)], [], rete(ways))[0]["bracci"]) == 12


if __name__ == "__main__":
    _verifica()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cart = argv[argv.index("--controllo") + 1] if "--controllo" in argv else None
    paesi = [a for a in argv if not a.startswith("--") and a != cart] or carica("galatina")[2]
    for t in paesi:
        controllo(t, cart) if cart else elabora(t)
