#!/usr/bin/env python3
"""Fa posto alla ferrovia nei paesi già importati (towns/<paese>.json):

  - il binario di corsa di Tools/sorgenti/ferrovia.json lo disegna il gioco da strade.json: i doppioni importati da
    OpenStreetMap si tolgono (restano i binari di servizio, tranne quelli sotto una stazione o che tagliano una via);
  - via le case, i muri e gli arredi sul binario e sotto le stazioni (luoghi "stazione" di world.json).

Va rilanciato dopo osm_to_salento.py / altezze_dbt.py / dettagli_citta.py, PRIMA di genera_negozi.py e
genera_minimappa.py. Rilanciarlo dà lo stesso risultato.

    python3 Tools/ferrovia.py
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


def main():
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    binari = json.load(open(os.path.join(QUI, "sorgenti", "ferrovia.json"), encoding="utf-8"))["binari"]
    # anche il binario fra un paese e l'altro (già tracciato): i muri del bordo del paese possono attraversarlo
    gioco = Proiezione(mondo).gioco
    centri = {t["id"]: (*gioco(t["lat"], t["lon"]), t["radius"]) for t in mondo["towns"]}
    tratte = [fitti(coppie(r["points"])) for r in json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"]
              if r["id"] == "ferrovia"]
    for t, b in binari.items():
        percorso = os.path.join(RES, "towns", t + ".json")
        d = json.load(open(percorso, encoding="utf-8"))
        linea = fitti(coppie(b["punti"]))
        st = next((p for p in mondo["pois"] if p.get("town") == t and p.get("modello") == "stazione"), None)

        cx, cz, raggio = centri[t]
        fuori = {(round(x - cx), round(z - cz)) for l in tratte for x, z in l if math.hypot(x - cx, z - cz) < raggio + 400}

        def sulla_tratta(x, z):
            return any((round(x) + i, round(z) + j) in fuori for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2))

        def nella_stazione(x, z):
            if not st:
                return False
            h = math.radians(st["heading"])
            dx, dz = x - st["offset"]["x"], z - st["offset"]["y"]
            lx, lz = dx * math.cos(h) - dz * math.sin(h), dx * math.sin(h) + dz * math.cos(h)
            return any(x0 < lx < x1 and z0 < lz < z1 for x0, x1, z0, z1 in (FABBRICATO, BANCHINA))

        def sul_binario(x, z, m):
            return any(abs(x - a) < m and abs(z - c) < m and math.hypot(x - a, z - c) < m for a, c in linea)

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
            if v["kind"] == "rail" and (all(sul_binario(*q, 1.2) for q in p) or any(nella_stazione(*q) for q in p)
                                        or any(taglia(coppie(v["points"]), s) for s in strade)):
                continue
            vie.append(v)
        d["ways"] = vie
        dopo = [len(d.get(k, [])) for k in ("buildings", "muri", "oggetti", "ways")]
        json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(f"{t}: via {prima[0] - dopo[0]} edifici, {prima[1] - dopo[1]} muri, {prima[2] - dopo[2]} arredi, {prima[3] - dopo[3]} binari doppi")


if __name__ == "__main__":
    main()
