#!/usr/bin/env python3
"""Fa posto alla ferrovia nei paesi già importati (towns/<paese>.json):

  - il binario di corsa di Tools/sorgenti/ferrovia.json lo disegna il gioco da strade.json: i doppioni importati da
    OpenStreetMap si tolgono (restano i binari di servizio, tranne quelli sotto una stazione o che tagliano una via);
  - via le case, i muri e gli arredi sul binario e sotto le stazioni (luoghi "stazione" di world.json);
  - dove Tools/sorgenti/ferrovia.json ha uno scalo ("scali") i binari di servizio sono quelli, con le loro banchine; i
    sottopassaggi pedonali, che sono sotto terra, spariscono dalle vie;
  - un tronchino ("paraurti", con `verso` in gradi) in fondo a ogni binario di servizio che non finisce in uno scambio.

Va rilanciato dopo osm_to_salento.py / altezze_dbt.py / dettagli_citta.py, PRIMA di genera_negozi.py e
genera_minimappa.py. Rilanciarlo dà lo stesso risultato.

    python3 Tools/ferrovia.py [paese ...]
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proiezione import Proiezione  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
FABBRICATO, BANCHINA = (-11.0, 11.0, -8.0, 5.0), (-28.0, 28.0, 3.0, 14.5)      # x0, x1, z0, z1 (z = dietro la facciata)


def coppie(p):
    return list(zip(p[::2], p[1::2]))


def fitti(pts, passo=1.0):
    """I punti della linea, uno ogni metro circa."""
    out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, bz - az) / passo))
        out += [(ax + (bx - ax) * k / n, az + (bz - az) * k / n) for k in range(n)]
    return out + [pts[-1]]


def taglia(a, b):
    """Le due linee si incrociano?"""
    lato = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return any(lato(p, q, r) * lato(p, q, s) < 0 and lato(r, s, p) * lato(r, s, q) < 0 for p, q in zip(a, a[1:]) for r, s in zip(b, b[1:]))


def dentro(p, poly):
    ok = False
    for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
        if (az > p[1]) != (bz > p[1]) and p[0] < (bx - ax) * (p[1] - az) / (bz - az) + ax:
            ok = not ok
    return ok


def distanza(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dz * dz
    k = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n)) if n else 0.0
    return math.hypot(p[0] - a[0] - dx * k, p[1] - a[1] - dz * k)


def vicini(linee, m):
    """Funzione (x, z) -> True se il punto è a meno di m metri da un punto delle linee (già fitte)."""
    celle = {}
    for x, z in (p for l in linee for p in l):
        celle.setdefault((int(x // m), int(z // m)), []).append((x, z))
    return lambda x, z: any(math.hypot(x - a, z - c) < m for i in (-1, 0, 1) for j in (-1, 0, 1)
                            for a, c in celle.get((int(x // m) + i, int(z // m) + j), ()))


def scalo(d, s):
    """I binari di uno scalo al posto di quelli importati, coi muri aperti dove passano."""
    rotaie = [fitti(coppie(b), 0.5) for b in s["binari"]]
    via = [coppie(q) for q in s["sottopassi"]]
    d["ways"] = [v for v in d["ways"] if v["kind"] != "rail" and not (v["kind"] == "footway" and coppie(v["points"]) in via)]
    d["ways"] += [{"kind": "rail", "width": 3.0, "name": "", "points": b} for b in s["binari"]]
    tocca, ingombro, muri = vicini(rotaie, 1.6), vicini(rotaie, 1.9), []      # si taglia più largo: a rilanciarlo non cambia
    for m in d["muri"]:
        p = coppie(m["points"])
        f = fitti(p, 0.5)
        if not any(tocca(*q) for q in f):
            muri.append(m)
            continue
        pezzo = []                              # restano i pezzi fuori dai binari, coi loro angoli
        for q in f + [None]:
            if q and not ingombro(*q):
                pezzo.append(q)
                continue
            if len(pezzo) > 3:
                punti = [pezzo[0]] + [c for c in pezzo[1:-1] if c in p] + [pezzo[-1]]
                muri.append({**m, "points": [round(c, 1) for c in sum(punti, ())]})
            pezzo = []
    d["muri"] = muri
    banchine = [coppie(b) for b in s["banchine"]]
    sopra = banchine + [coppie(a["points"]) for a in d["areas"] if a["kind"] == "banchina"]       # nuove e di prima
    d["oggetti"] = [o for o in d["oggetti"] if not any(dentro((o["x"], o["y"]), b) for b in sopra)]
    d["areas"] = [a for a in d["areas"] if a["kind"] != "banchina" and not (a["kind"] == "piazza" and any(
        dentro(p, coppie(a["points"])) for b in banchine for p in [tuple(sum(c) / len(b) for c in zip(*b))]))]
    d["areas"] += [{"kind": "banchina", "name": "", "points": b} for b in s["banchine"]]
    libero = vicini(rotaie, 2.4)
    nuovi = [{"kind": k, "x": x, "y": y} for k, x, y in s["arredi"]]
    d["oggetti"] = [o for o in d["oggetti"] if not libero(o["x"], o["y"])] + nuovi


def paraurti(d, corsa):
    """In fondo ai binari di servizio: non dove c'è uno scambio, né dove entrano in un capannone."""
    linee = [coppie(v["points"]) for v in d["ways"] if v["kind"] == "rail"]
    case = [coppie(e["points"]) for e in d["buildings"]]
    out = []
    for l in linee:
        if sum(math.dist(a, b) for a, b in zip(l, l[1:])) < 15:
            continue
        for capo, prima in ((l[0], l[1]), (l[-1], l[-2])):
            if any(distanza(capo, a, b) < 1.7 for o in linee + corsa if o is not l for a, b in zip(o, o[1:])):
                continue
            if any(dentro(capo, c) or any(distanza(capo, a, b) < 2.5 for a, b in zip(c, c[1:] + c[:1])) for c in case
                   if math.dist(c[0], capo) < 150):
                continue
            out.append({"kind": "paraurti", "x": capo[0], "y": capo[1],
                        "verso": round(math.degrees(math.atan2(capo[0] - prima[0], capo[1] - prima[1])) % 360, 1)})
    d["oggetti"] = [o for o in d["oggetti"] if o["kind"] != "paraurti"] + out
    return len(out)


def main():
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    sorgente = json.load(open(os.path.join(QUI, "sorgenti", "ferrovia.json"), encoding="utf-8"))
    binari, scali = sorgente["binari"], sorgente["scali"]
    scelti = [a for a in sys.argv[1:] if a in binari]
    # anche il binario fra un paese e l'altro (già tracciato): i muri del bordo del paese possono attraversarlo
    gioco = Proiezione(mondo).gioco
    centri = {t["id"]: (*gioco(t["lat"], t["lon"]), t["radius"]) for t in mondo["towns"]}
    tratte = [fitti(coppie(r["points"])) for r in json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"]
              if r["id"] == "ferrovia"]
    for t, b in binari.items():
        if scelti and t not in scelti:
            continue
        percorso = os.path.join(RES, "towns", t + ".json")
        d = json.load(open(percorso, encoding="utf-8"))
        linea = fitti(coppie(b["punti"]))
        st = next((p for p in mondo["pois"] if p.get("town") == t and p.get("landmark") == "stazione" and p.get("modello")), None)

        cx, cz, raggio = centri[t]
        fuori = {(round(x - cx), round(z - cz)) for l in tratte for x, z in l if math.hypot(x - cx, z - cz) < raggio + 400}

        def sulla_tratta(x, z):
            return any((round(x) + i, round(z) + j) in fuori for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2))

        sua = scali.get(t, {}).get("fabbricato")          # la stazione di Lecce non è quella uguale per tutti: ha la sua pianta
        sua = sua and [coppie(sua), coppie(scali[t]["banchine"][0])]

        def nella_stazione(x, z):
            if not st:
                return False
            if sua:
                return any(dentro((x, z), q) for q in sua)
            h = math.radians(st["heading"])
            dx, dz = x - st["offset"]["x"], z - st["offset"]["y"]
            lx, lz = dx * math.cos(h) - dz * math.sin(h), dx * math.sin(h) + dz * math.cos(h)
            return any(x0 < lx < x1 and z0 < lz < z1 for x0, x1, z0, z1 in (FABBRICATO, BANCHINA))

        griglie = {m: vicini([linea], m) for m in (1.2, 2.3, 2.8)}
        intera = [[(x - cx, z - cz) for x, z in l if math.hypot(x - cx, z - cz) < raggio + 400] for l in tratte]     # anche fuori dal paese
        di_corsa = vicini([linea] + intera, 1.2)

        def sul_binario(x, z, m):
            return griglie[m](x, z)

        prima = [len(d.get(k, [])) for k in ("buildings", "muri", "oggetti", "ways")]
        case = []
        for e in d["buildings"]:
            poly = coppie(e["points"])
            bordo = fitti(poly + poly[:1])
            if any(nella_stazione(*p) or sul_binario(*p, 2.3) for p in bordo) or any(dentro(p, poly) for p in linea[::3]) \
                    or st and dentro((st["offset"]["x"], st["offset"]["y"]), poly):
                continue
            case.append(e)
        d["buildings"] = case
        if "muri" in d:
            d["muri"] = [m for m in d["muri"] if not any(nella_stazione(*p) or sul_binario(*p, 2.3) or sulla_tratta(*p)
                                                     for p in fitti(coppie(m["points"])))]
        if "oggetti" in d:
            d["oggetti"] = [o for o in d["oggetti"] if not (nella_stazione(o["x"], o["y"]) or sul_binario(o["x"], o["y"], 2.8))]
        strade = [coppie(v["points"]) for v in d["ways"] if v["kind"] != "rail"]
        vie = []
        for v in d["ways"]:
            p = fitti(coppie(v["points"]), 4.0)
            if v["kind"] == "rail" and (all(di_corsa(*q) for q in p) or any(nella_stazione(*q) for q in p)
                                        or any(taglia(coppie(v["points"]), s) for s in strade)):
                continue
            vie.append(v)
        d["ways"] = vie
        if t in scali:
            scalo(d, scali[t])
        tronchi = paraurti(d, [c[::4] for c in intera + [linea] if len(c) > 4])
        dopo = [len(d.get(k, [])) for k in ("buildings", "muri", "oggetti", "ways")]
        json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(f"{t}: via {prima[0] - dopo[0]} edifici, {prima[1] - dopo[1]} muri, {prima[2] - dopo[2]} arredi, {prima[3] - dopo[3]} vie e binari doppi, {tronchi} tronchini")


if __name__ == "__main__":
    main()
