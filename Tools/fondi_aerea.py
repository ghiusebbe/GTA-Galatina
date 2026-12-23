#!/usr/bin/env python3
"""
Fondo vero delle vie del centro visto dalla foto aerea: asfalto (grigio) o pietra (più calda o più chiara).

    python3 Tools/fondi_aerea.py <paese> [--mappa <file.png>]      # poi: python3 Tools/viabilita.py <paese>

OpenStreetMap dice il fondo di una via su cinque, e "paved" non dice niente (vuol dire solo "pavimentata": Via Matino a Casarano è
asfalto). Qui si legge il colore dell'ortofoto 2023 della Regione Puglia lungo l'asse di ogni via, sole e ombra leggera, e si scrive
Tools/sorgenti/fondi_aerea.json: {paese: [[x, y, fondo], ...]}, con x, y a metà del primo tratto della via. viabilita.py lo usa dove
OSM tace. Si decide solo quando il colore è netto: le vie strette, dove si vedono i tetti, restano a fondi_vicini().
Servono pillow, numpy e la rete; le foto restano in una cartella provvisoria.
"""
import json
import math
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controlla_aerea as aerea  # noqa: E402
import zona  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
USCITA = os.path.join(QUI, "sorgenti", "fondi_aerea.json")
MEZZO = 60.0                                # mezzo lato di una foto, metri (480 pixel: 25 cm l'uno)
GRIGIO, CALDO, CHIARO = 0.172, 0.20, 180    # tinta = (rosso - blu) / luce: sotto GRIGIO è asfalto, sopra CALDO pietra; sopra CHIARO pietra
A_MANO = {"casarano": {"Via Roma": 1}}      # viste a occhio, ingrandendo la foto: nome della via -> fondo
RAGGIO = 0.47                               # come il gioco: fuori dal centro le vie sono asfaltate comunque


def chiave(w):
    p = w["points"]
    return round((p[0] + p[2]) / 2, 1), round((p[1] + p[3]) / 2, 1)


def scarica(t, k, posti, cartella):
    def una(c):
        for prova in range(4):
            try:
                return c, np.asarray(aerea.foto(cartella, "2023", t["lat"] + c[1] / 110574, t["lon"] + c[0] / k, MEZZO, k)).astype(float)
            except Exception as e:  # il servizio ogni tanto risponde 500
                errore = e
        sys.exit(f"foto aerea non scaricata: {errore}")
    with ThreadPoolExecutor(4) as e:
        return dict(e.map(una, sorted(posti)))


def lungo(w, passo=1.0):
    p = np.array(w["points"], float).reshape(-1, 2)
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    for s in np.arange(1.5, l[-1] - 1, passo):
        j = min(int(np.searchsorted(l, s)), len(p) - 1)
        u = (p[j] - p[j - 1]) / (np.hypot(*(p[j] - p[j - 1])) + 1e-9)
        q = p[j - 1] + u * (s - l[j - 1])
        for o in (-.8, 0, .8):
            yield q[0] - u[1] * o, q[1] + u[0] * o


def main():
    nome = sys.argv[1]
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8-sig"))
    t = next(t for t in mondo["towns"] if t["id"] == nome)
    k = 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
    d = json.load(open(os.path.join(RES, "towns", nome + ".json"), encoding="utf-8-sig"))
    vie = [w for w in d["ways"] if w["kind"] in ("residential", "unclassified", "service", "tertiary", "secondary", "living_street")
           and min(zona.norma(d, x, y) for x, y in zip(w["points"][::2], w["points"][1::2])) < RAGGIO]
    lato = 2 * MEZZO
    quadro = lambda x, y: (round(x / lato) * lato, round(y / lato) * lato)
    with tempfile.TemporaryDirectory() as cartella:
        os.makedirs(os.path.join(cartella, "cache"))
        foto = scarica(t, k, {quadro(x, y) for w in vie for x, y in lungo(w)}, cartella)
    voci = []
    for w in vie:
        A = []
        for x, y in lungo(w):
            cx, cy = quadro(x, y)
            A.append(foto[cx, cy][min(max(int((MEZZO - (y - cy)) / lato * 480), 0), 479), min(max(int((x - cx + MEZZO) / lato * 480), 0), 479)])
        A = np.array(A).reshape(-1, 3)
        A = A[(A.mean(1) > 95) & (A.mean(1) < 235)]        # né ombra fonda né tetti bruciati dal sole
        if len(A) < 25:
            continue
        tinta, luce = float(np.median((A[:, 0] - A[:, 2]) / A.mean(1))), float(np.median(A.mean(1)))
        voci.append((w, 2 if luce > CHIARO or tinta > CALDO else 1 if tinta < GRIGIO else 0))
    # la pietra vera è un quartiere, non un vicolo solo in mezzo all'asfalto (lì di solito si vedono i tetti)
    mezzo = lambda w: (w["points"][len(w["points"]) // 4 * 2], w["points"][len(w["points"]) // 4 * 2 + 1])
    esito = []
    for w, f in voci:
        if f == 2:
            v = sorted((math.dist(mezzo(w), mezzo(q)), g) for q, g in voci if g and q is not w)[:6]
            f = 2 if sum(g == 2 for _, g in v) >= 4 else 0
        f = A_MANO.get(nome, {}).get(w.get("name"), f)
        if f:
            esito.append((w, f))
    tutti = json.load(open(USCITA, encoding="utf-8")) if os.path.exists(USCITA) else {}
    tutti[nome] = sorted([*chiave(w), f] for w, f in esito)
    with open(USCITA, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f'  "{n}": {json.dumps(v)}' for n, v in sorted(tutti.items())) + "\n}\n")
    km = lambda g: sum(math.hypot(w["points"][i + 2] - w["points"][i], w["points"][i + 3] - w["points"][i + 1])
                       for w, f in esito if f == g for i in range(0, len(w["points"]) - 2, 2)) / 1000
    print(f"{nome}: {len(vie)} vie del centro, asfalto {km(1):.1f} km, pietra {km(2):.1f} km, incerte {len(vie) - len(esito)}")
    if "--mappa" in sys.argv:
        from PIL import Image, ImageDraw
        r = max(abs(v) for w in vie for v in w["points"])
        im = Image.new("RGB", (1200, 1200), "white")
        g = ImageDraw.Draw(im)
        punti = lambda p: [((p[i] + r) * 600 / r, (r - p[i + 1]) * 600 / r) for i in range(0, len(p) - 1, 2)]
        for b in d["buildings"]:
            if len(b["points"]) > 5:
                g.polygon(punti(b["points"]), fill=(230, 225, 215))
        fatti = {id(w): f for w, f in esito}
        for w in vie:
            g.line(punti(w["points"]), fill={1: (210, 40, 30), 2: (30, 80, 220)}.get(fatti.get(id(w), 0), (170, 170, 170)), width=4)
        im.save(sys.argv[sys.argv.index("--mappa") + 1])


if __name__ == "__main__":
    main()
