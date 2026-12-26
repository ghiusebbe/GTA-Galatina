#!/usr/bin/env python3
"""
Stacca dalle case dei paesi la parte che sta sotto il modello di un luogo.

Il gioco toglie una casa solo se il suo centro cade nella `clearArea` del luogo (world.json). Un isolato grande che entra
nel modello solo in parte restava quindi intero, col muro sul filo della piazza: a Nardò riempiva il loggiato del Palazzo
di Città e copriva una vetrata del Sedile. Qui la casa si divide lungo la `clearArea`, che deve comprendere anche i volumi
del modello: il pezzo di sotto lo toglie il gioco (e non ci rimette case generate), quello dietro resta. Nei dati ci sono
tutti e due, così la minimappa non cambia. I lati del taglio diventano "comuni" (muri fra due case: niente porte e finestre).

Si può rilanciare quante volte si vuole; va rilanciato dopo altezze_ctr.py, che riscrive le case.

Con --strisce toglie anche le strisce sottili (da 0,5 m²) dove una facciata è più larga della sua navata e copre il capo delle case
accanto: lì il cornicione della casa bucherebbe lo spigolo del modello. La striscia sparisce dai dati, la casa resta una.

Uso:  python3 Tools/stacca_case.py [--strisce] <id luogo> [id luogo ...]          es. nardo_piazza
"""
import json
import math
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from altezze_dbt import SPECIALI, allarga, area, dentro, differenza  # noqa: E402

RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
MINIMO = 14.0           # m²: sotto, il pezzo è una scheggia
SPESSO = 1.3            # m: larghezza media minima di un pezzo


def antiorario(p):
    p = p[:-1] if p[0] == p[-1] else list(p)
    return p if area(p + [p[0]]) > 0 else p[::-1]


def meno(a, b, margine):
    """a meno b allargato: i pezzi buoni, senza schegge e senza vertici doppi. Il pelo in più evita lati sovrapposti."""
    b = [(x + 0.0031 * math.sin(i), y + 0.0029 * math.cos(2 * i)) for i, (x, y) in enumerate(allarga(b, margine))]
    out = []
    for p in differenza(a, b):
        p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 0.12]
        if len(p) < 3:
            continue
        s, giro = area(p + [p[0]]), sum(math.dist(p[i], p[i - 1]) for i in range(len(p)))
        if s > MINIMO and 2 * s / giro > SPESSO:
            out.append(p)
    return out


def sul_lato(p, a, b, entro=0.3):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy or 1)))
    return math.dist(p, (a[0] + vx * t, a[1] + vy * t)) < entro


def casa(b, pezzo):
    """La casa b ridotta a un suo pezzo: i lati che non aveva, e quelli già comuni, sono muri fra due case."""
    vecchi = list(zip(b["points"][::2], b["points"][1::2]))
    vecchi = vecchi[:-1] if vecchi[0] == vecchi[-1] else vecchi
    comuni = []
    for i, p in enumerate(pezzo):
        q = pezzo[(i + 1) % len(pezzo)]
        lati = [k for k in range(len(vecchi)) if sul_lato(p, vecchi[k], vecchi[(k + 1) % len(vecchi)])
                and sul_lato(q, vecchi[k], vecchi[(k + 1) % len(vecchi)])]
        if not lati or all(k in b.get("comuni", ()) for k in lati):
            comuni.append(i)
    n = dict(b, points=[round(v, 1) for q in pezzo + [pezzo[0]] for v in q])
    n.pop("comuni", None)
    if comuni:
        n["comuni"] = comuni
    return n


def nel_gioco(b, zona):
    """Come OsmTownBuilder: il centro è la media di tutti i punti scritti, compreso l'ultimo che ripete il primo."""
    p = b["points"]
    return dentro((sum(p[::2]) / (len(p) // 2), sum(p[1::2]) / (len(p) // 2)), zona)


def pezzo_di(b, pezzo, zona, sotto):
    """La casa ridotta al pezzo; si ferma se il centro, l'unica cosa che guarda il gioco, cade dalla parte sbagliata (forme a L)."""
    n = casa(b, pezzo)
    if nel_gioco(n, zona) != sotto:
        raise SystemExit(f"casa '{b['name']}' vicino a {n['points'][:2]}: il centro del pezzo {'sotto' if sotto else 'dietro'} il modello "
                         "cade dall'altra parte. Cambia la forma della clearArea")
    return n


def dividi_a_elle(b, pezzo, zona):
    """I pezzi sotto il modello. Uno a L ha il centro fuori dalla L e il gioco lo lascerebbe lì: si taglia da un angolo rientrante."""
    if nel_gioco(casa(b, pezzo), zona):
        return [pezzo]
    n, lungo = len(pezzo), 500.0
    for i in range(n):
        a, p, c = pezzo[i - 1], pezzo[i], pezzo[(i + 1) % n]
        if (p[0] - a[0]) * (c[1] - p[1]) - (p[1] - a[1]) * (c[0] - p[0]) >= -0.01:      # angolo sporgente
            continue
        for q in (a, c):
            d = math.dist(p, q)
            ux, uy = (p[0] - q[0]) / d, (p[1] - q[1]) / d
            meta = [[(p[0] - ux * lungo, p[1] - uy * lungo), (p[0] + ux * lungo, p[1] + uy * lungo),
                     (p[0] + ux * lungo - s * uy * lungo, p[1] + uy * lungo + s * ux * lungo),
                     (p[0] - ux * lungo - s * uy * lungo, p[1] - uy * lungo + s * ux * lungo)] for s in (1, -1)]
            parti = [r for m in meta for r in meno(pezzo, antiorario(m), 0.0)]
            if len(parti) > 1 and all(nel_gioco(casa(b, r), zona) for r in parti):
                return parti
    return [pezzo]


def separa(p):
    """Due pezzi uniti solo da un lato percorso avanti e indietro (gli isolati del DBT tagliati al bordo del foglio): un poligono per pezzo."""
    n = len(p)
    for i in range(n):
        for j in range(i + 2, n):
            a, b, c, d = p[i], p[(i + 1) % n], p[j], p[(j + 1) % n]
            l = math.dist(a, b) or 1
            ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            if any(abs((q[0] - a[0]) * uy - (q[1] - a[1]) * ux) > 0.06 for q in (c, d)):
                continue
            s, r = ((q[0] - a[0]) * ux + (q[1] - a[1]) * uy for q in (d, c))
            if min(l, r) - max(0, s) > 1.0:              # stessa linea, verso opposto, più di un metro in comune
                return [x for q in (p[i + 1:j + 1], p[j + 1:] + p[:i + 1]) if len(q) > 2 for x in separa(q)]
    return [p]


def main(ids):
    minimo = 0.5 if "--strisce" in ids else MINIMO
    ids = [i for i in ids if i != "--strisce"]
    if not ids:
        sys.exit(__doc__)
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    cos0 = 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
    for i in ids:
        luogo = next((p for p in mondo["pois"] if p["id"] == i), None)
        if not luogo or not luogo.get("clearArea") or not luogo.get("town"):
            sys.exit(f"{i}: serve un luogo di un paese con la clearArea")
        f = os.path.join(RES, "towns", luogo["town"] + ".json")
        testo = open(f, encoding="utf-8", newline="").read()
        d = json.loads(testo)
        if json.dumps(d, ensure_ascii=False, separators=(",", ":")) != testo.strip():
            sys.exit(f"{f}: formato inatteso, non lo riscrivo")
        o = luogo.get("offset") or {}
        x0, y0 = ((luogo["lon"] - d["centerLon"]) * cos0, (luogo["lat"] - d["centerLat"]) * 110574) if luogo.get("lat") else (0, 0)
        x0, y0 = x0 + o.get("x", 0), y0 + o.get("y", 0)
        zona = antiorario([(x0 + float(x), y0 + float(y)) for x, y in (v.split(",") for v in luogo["clearArea"].split(";"))])
        case, divise, tutte = [], 0, []
        for b in d["buildings"]:                         # "tutta sotto il modello" ma col centro fuori: la sagoma tocca sé stessa
            p = antiorario(list(zip(b["points"][::2], b["points"][1::2])))
            rotta = b["kind"] not in SPECIALI and not nel_gioco(b, zona) and not meno(p, zona, 0.15) and area(p + [p[0]]) > MINIMO
            parti = separa(p) if rotta else [p]
            tutte += [casa(b, q) for q in parti] if len(parti) > 1 else [b]
        for b in tutte:
            p = antiorario(list(zip(b["points"][::2], b["points"][1::2])))
            resto = [p] if b["kind"] in SPECIALI else meno(p, zona, 0.15)
            tolto = area(p + [p[0]]) - sum(area(q + [q[0]]) for q in resto)
            if minimo < MINIMO and resto:                                  # il margine già tolto la volta prima non conta: si può rilanciare
                tolto = area(p + [p[0]]) - sum(area(q + [q[0]]) for q in meno(p, zona, 0.0))
            if b["kind"] in SPECIALI or not resto or tolto < minimo:       # fuori, tutta dentro, o appena sfiorata
                case.append(b)
                continue
            sotto = [p]
            for r in resto:
                sotto = [q for s in sotto for q in meno(s, r, 0.02)]
            fuori = [pezzo_di(b, q, zona, False) for q in resto]
            dentro_ = [pezzo_di(b, r, zona, True) for q in sotto for r in dividi_a_elle(b, q, zona)]
            case += fuori + dentro_
            divise += 1
            print(f"{i}: {b['name'] or 'casa'} alta {b['height']} m, {area(p + [p[0]]):.0f} m² -> {len(fuori)} dietro, "
                  f"{len(dentro_)} sotto il modello ({tolto:.0f} m²)")
        if divise or len(tutte) != len(d["buildings"]):
            d["buildings"] = case
            open(f, "w", encoding="utf-8", newline="").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + testo[len(testo.rstrip()):])
        print(f"{i}: {divise} case divise")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
