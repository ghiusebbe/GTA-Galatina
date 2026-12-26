#!/usr/bin/env python3
"""
Altezze delle case misurate su una foto, dove la Carta Tecnica non basta.

La carta dà una gronda per ogni corpo, ma non tutti i corpi ne hanno una: un isolato grande con un palazzo alto da una parte
diventa alto dappertutto. Accanto a Santa Maria della Grazia, a Lecce, due casette di 10,5 m diventavano di 19 e coprivano la chiesa.
Le correzioni stanno in Tools/sorgenti/altezze_foto.json: paese, un punto dentro la casa (metri dal centro del paese), la zona che
cambia, l'altezza vera e come è stata misurata. La parte di casa dentro la zona viene staccata e prende l'altezza nuova;
i lati del taglio diventano muri fra due case (`comuni`), come in stacca_case.py. Dove la carta non ha proprio le altezze (Frigole a
ovest) una voce sola ne ha tante: vedi in_blocco().

Si può rilanciare quante volte si vuole: chi ha già l'altezza giusta non si tocca. Va rilanciato dopo altezze_ctr.py, che riscrive le
case; poi genera_negozi.py --senza-insegne --fermi e genera_minimappa.py --paesi <paese>.

Uso:  python3 Tools/altezze_foto.py [paese ...]          senza paesi: tutte le correzioni
"""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from altezze_dbt import SPECIALI, area, dentro  # noqa: E402
from stacca_case import RES, antiorario, casa, meno  # noqa: E402

CAPANNI = {"shed", "hut", "greenhouse", "garage", "garages", "roof", "carport", "cabin", "container"}   # questi restano bassi


def alta(b, h):
    """la casa con l'altezza nuova: la gronda scende quanto l'altezza."""
    n = dict(b, height=h)
    if "gronda" in n:
        n["gronda"] = round(n["gronda"] - b["height"] + h, 1)
    n.pop("sopra", None)
    return n


def correggi(case, voce):
    """Rende (case, quante cambiate): ogni casa che tocca la zona ci perde un pezzo."""
    zona, h, out, fatte = antiorario([tuple(q) for q in voce["zona"]]), voce["altezza"], [], 0
    for b in case:
        p = antiorario(list(zip(b["points"][::2], b["points"][1::2])))
        punto = any(dentro(tuple(q), p) for q in voce["dentro"])
        if not punto or b["kind"] in SPECIALI or abs(b["height"] - h) < 0.05:
            out.append(b)
            continue
        resto = meno(p, zona, 0.0)                         # quello che resta com'era
        pezzi = [p]
        for r in resto:
            pezzi = [q for s in pezzi for q in meno(s, r, 0.02)]
        out += [casa(b, q) for q in resto] + [alta(casa(b, q), h) for q in pezzi]
        fatte += 1
        print(f"{voce['paese']}: {b['name'] or 'casa'} alta {b['height']} m, {area(p + [p[0]]):.0f} m² -> "
              f"{sum(area(q + [q[0]]) for q in pezzi):.0f} m² alti {h} m, {len(resto)} pezzi com'erano")
    return out, fatte


def in_blocco(case, voce):
    """Tante case in una volta: "case" = [x, y, altezza] di un punto dentro ognuna; "almeno" = [m², altezza]: le case più grandi di così
    che la carta non misura ("gronda" manca) non stanno più basse. Rende quante cambiate."""
    fatte = 0
    for b in case:
        if b["kind"] in SPECIALI or "gronda" in b:
            continue
        p = [tuple(q) for q in zip(b["points"][::2], b["points"][1::2])]
        h = next((h for x, y, h in voce.get("case", ()) if dentro((x, y), p)), b["height"])
        if "almeno" in voce and abs(area(p)) >= voce["almeno"][0] and b["kind"] not in CAPANNI:
            h = max(h, voce["almeno"][1])
        fatte += abs(h - b["height"]) > 0.05
        b["height"] = h
    return fatte


def main(paesi):
    voci = json.load(open(os.path.join(QUI, "sorgenti", "altezze_foto.json"), encoding="utf-8"))["voci"]
    for paese in sorted({v["paese"] for v in voci}):
        if paesi and paese not in paesi:
            continue
        f = os.path.join(RES, "towns", paese + ".json")
        testo = open(f, encoding="utf-8", newline="").read()
        d, quante = json.loads(testo), 0
        if json.dumps(d, ensure_ascii=False, separators=(",", ":")) != testo.strip():
            sys.exit(f"{f}: formato inatteso, non lo riscrivo")
        for v in (v for v in voci if v["paese"] == paese):
            if "zona" in v:
                d["buildings"], n = correggi(d["buildings"], v)
            else:
                n = in_blocco(d["buildings"], v)
            quante += n
        if quante:
            open(f, "w", encoding="utf-8", newline="").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + testo[len(testo.rstrip()):])
        print(f"{paese}: {quante} case corrette")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
