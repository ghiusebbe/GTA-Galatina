#!/usr/bin/env python3
"""Casarano, Via Roma: le scalinate che salgono alla collina di Via Vitali e il giardino della chiesa dell'Immacolata.
Senza Blender: solo numpy e pillow.

    python3 Tools/modelli/casarano_scalinate.py

  Props/casarano_scalinate.json        gradini, muri di sostegno e parapetti: fanno da muro fra i livelli del terreno
  Textures/props/casarano_gradini.png  lastre delle pedate, alzate e copertine dei muretti (64 pixel al metro, si ripete in orizzontale)

Metri dal centro di Casarano, x = est, y = nord, h = quota vera sul mare. Le stesse scale stanno in Tools/sorgenti/terrapieni.json
("casarano"): sotto ogni scala c'è una rampa di terreno, 6 cm più bassa dello spigolo interno dei gradini. Alla fine lo script
controlla che i due file vadano d'accordo. Fonti, misure e stime: Tools/sorgenti/casarano_via_roma/LEGGIMI.md.
"""
import json
import math
import os
import random
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from binario import Pezzo  # noqa: E402
from gallipoli_mercato import nuvole  # noqa: E402

RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
NOME = "casarano_scalinate"
PUNTO, POSATO = (94.5, -253.5), 104.7      # il luogo in world.json sta sul giardino, che è in piano: tutto il modello è alla sua quota
SOTTO = 0.06                               # quanto la rampa di terreno sta sotto lo spigolo interno dei gradini
G, M = "casa_gradini", "casa_muro"
PEZZI = {}


class Scala:
    """Scala dritta: 'da' = punto sul primo gradino, 'verso' = da che parte si sale, corsa in pianta, quote ai due capi.
    'campi' = pezzi della pianta: [(s0, s1, t0, t1)], s lungo la salita e t di traverso (a sinistra di chi sale è negativo)."""

    def __init__(self, nome, da, verso, corsa, q0, q1, n, campi, giro):
        self.nome, self.da, self.corsa, self.q0, self.q1, self.n, self.campi, self.giro = nome, da, corsa, q0, q1, n, campi, giro
        L = math.hypot(*verso)
        self.u = (verso[0] / L, verso[1] / L)
        self.w = (self.u[1], -self.u[0])   # a destra di chi sale
        self.alzata, self.pedata = (q1 - q0) / n, corsa / (n - 1)

    def p(self, s, t):
        return (self.da[0] + self.u[0] * s + self.w[0] * t, self.da[1] + self.u[1] * s + self.w[1] * t)

    def st(self, x, y):
        a, b = x - self.da[0], y - self.da[1]
        return a * self.u[0] + b * self.u[1], a * self.w[0] + b * self.w[1]

    def alta(self, s):
        """La linea che passa per gli spigoli interni dei gradini."""
        return self.q0 + self.alzata * s / self.pedata

    def gradino(self, s):
        return self.q0 + self.alzata * min(self.n, max(0, math.floor(s / self.pedata + 1e-6) + 1))

    def piano(self):
        """I tre punti della rampa di terreno per terrapieni.json."""
        return [[round(v, 3) for v in (*self.p(s, t), self.alta(s) - SOTTO)] for s, t in ((0, 0), (self.corsa, 0), (0, 5))]


# ------------------------------------------------------------------ le scale (linee dei gradini: Carta Tecnica, livello 22580000)

BASSO, ALTO = 101.6, 106.68                # Via Roma davanti a Via Vitali, Via Vitali in cima
VITALI = Scala("scalinata di Via Vitali", (42.5, -176.1), (-0.963, -0.269), 17.0, BASSO, ALTO, 31,
               [(0, 6.38, -10.46, 0.05), (6.38, 17.0, -10.46, -6.32)],
               [(42.45, -175.93), (36.25, -177.61), (37.94, -183.87), (33.42, -185.10), (32.39, -181.27), (30.55, -181.69),
                (31.63, -185.58), (27.68, -186.62), (28.93, -190.86), (45.32, -186.32)])
MEZZO = 101.9 + 12 * 0.1643                # il pianerottolo della scala d'angolo
ANGOLO1 = Scala("scalinata d'angolo, prima rampa", (60.82, -219.40), (0.364, -0.931), 3.96, 101.9, MEZZO, 12, [(0, 3.96, -2.42, 0.05)],
                [(60.77, -219.42), (63.13, -218.48), (64.60, -222.18), (62.24, -223.08), (61.33, -220.96)])
ANGOLO2 = Scala("scalinata d'angolo, seconda rampa", (61.87, -223.95), (-0.972, -0.235), 5.02, MEZZO, 106.42, 16, [(0, 5.02, -1.22, 0)],
                [(61.87, -223.95), (56.85, -225.15), (56.46, -226.46), (62.18, -225.17)])
AMEDEO = Scala("scalinata di Via Principe Amedeo", (75.52, -263.72), (-0.998, -0.062), 7.45, 102.76, 103.88, 6, [(0, 7.45, -2.82, 0.05)],
               [(75.52, -263.62), (68.0, -264.08), (68.2, -267.14), (75.72, -266.65)])
IMMACOLATA = Scala("scalinata del giardino", (80.14, -236.84), (0.570, -0.8215), 15.95, 102.04, 104.7, 17, [],
                   [(81.2, -236.1), (81.72, -235.72), (90.7, -248.9), (86.11, -252.05), (82.5, -240.3)])
SCALE = [VITALI, ANGOLO1, ANGOLO2, AMEDEO, IMMACOLATA]
PIANEROTTOLI = [("scalinata d'angolo, pianerottolo", round(MEZZO - SOTTO, 2),
                 [(62.24, -223.08), (64.60, -222.18), (64.80, -223.22), (62.77, -223.84), (63.17, -224.94), (62.18, -225.17), (61.87, -223.95)])]
TERRAZZA = 106.4                           # la piazzetta in cima alla scala d'angolo
GIARDINO = 104.7
# muro del giardino lungo il marciapiede di Via Roma: punti e quota del marciapiede (Carta Tecnica, livello 23110080)
MURO = [(82.45, -240.10, 102.16), (86.11, -252.05, 102.33), (89.15, -262.05, 102.36), (90.35, -271.0, 102.53), (91.68, -280.6, 102.78), (92.30, -285.1, 102.85),
        (92.65, -287.2, 102.88)]


# ------------------------------------------------------------------ disegno

PEDATE, ALZATE, COPERTINE = [(k * 40, k * 40 + 38) for k in range(4)], [(162 + k * 14, 174 + k * 14) for k in range(4)], (220, 254)


def disegno():
    """Lastre di pietra calcarea consumate: 256 pixel = 4 m."""
    r = random.Random(71)
    macchie, grana = nuvole(256, 5, 21), nuvole(256, 40, 22, 2)
    a = np.zeros((256, 256, 3), np.float32)
    im = Image.new("RGB", (256, 256), (150, 140, 118))
    d = ImageDraw.Draw(im)
    for (y0, y1), lungo, base in [(f, (52, 86), (188, 178, 154)) for f in PEDATE] + [(f, (52, 86), (158, 146, 120)) for f in ALZATE] + [(COPERTINE, (44, 64), (196, 184, 156))]:
        x, inizio = r.randrange(40), None
        inizio = x
        while x < inizio + 256:
            L = r.randint(*lungo)
            if inizio + 256 - x - L < lungo[0]:
                L = inizio + 256 - x
            k = r.uniform(.93, 1.06)
            c = tuple(int(v * k * r.uniform(.985, 1.015)) for v in base)
            for giro in (0, -256):
                d.rectangle((x + giro, y0 - 1, x + giro + L - 1, y1 + 1), fill=c)
                d.line((x + giro, y0 - 1, x + giro, y1 + 1), fill=tuple(int(v * .66) for v in base))
            x += L
        if (y0, y1) in PEDATE:              # il bordo davanti (in basso) è più chiaro e consumato, in fondo si ferma lo sporco
            b = np.asarray(im).astype(np.float32)
            for y in range(y0 - 1, y1 + 2):
                q = (y - y0) / (y1 - y0)
                b[y] *= 0.86 + 0.16 * min(1, max(0, q) * 3) + 0.06 * max(0, q - .8) / .2
            im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(im)
    a = np.asarray(im).astype(np.float32)
    a *= (0.90 + 0.20 * macchie + 0.10 * (grana - .5))[..., None]
    p = os.path.join(RES, "Textures", "props", "casarano_gradini.png")
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).quantize(128, dither=Image.Dither.FLOYDSTEINBERG).save(p, optimize=True)
    if not os.path.exists(p + ".meta"):
        with open(os.path.join(RES, "Textures", "props", "palazzo_vetro.png.meta"), encoding="utf-8") as f:
            righe = f.read().split("\n")
        righe[1] = "guid: " + uuid.uuid4().hex
        with open(p + ".meta", "w", encoding="utf-8") as f:
            f.write("\n".join(righe))
    print(f"casarano_gradini.png {os.path.getsize(p) // 1024} KB")


# ------------------------------------------------------------------ forma

def pezzo(n):
    return PEZZI.setdefault(n, Pezzo())


def quad(nome, P, uv, verso):
    """P = 4 punti (x, y, h), uv in pixel del disegno (o già in giri di texture per i muri)."""
    pezzo(nome).faccia([(x, h, y) for x, y, h in P], uv, (verso[0], verso[2], verso[1]))


def riga(fascia, x0, x1, su=True):
    """Angoli uv di una striscia del disegno, da x0 a x1 metri: basso-sinistra, alto-sinistra, alto-destra, basso-destra."""
    v0, v1 = 1 - (fascia[1] - .5) / 256, 1 - (fascia[0] + .5) / 256
    return [(x0 / 4, v0), (x0 / 4, v1), (x1 / 4, v1), (x1 / 4, v0)]


def lastra(sc, s0, s1, t0, t1, h, r, naso=True, alzata=None, sotto=0.05):
    """Un gradino: pedata, alzata e il bordo che sporge di 2 cm."""
    f, sfasa = PEDATE[r.randrange(4)], r.uniform(0, 4)
    N = 0.02 if naso else 0.0
    a, b, c, d = sc.p(s0 - N, t0), sc.p(s1, t0), sc.p(s1, t1), sc.p(s0 - N, t1)
    quad(G, [(*a, h), (*b, h), (*c, h), (*d, h)], riga(f, sfasa, sfasa + t1 - t0), (0, 0, 1))
    if alzata is None:
        return
    indietro = (-sc.u[0], -sc.u[1], 0)
    g = ALZATE[r.randrange(4)]
    if naso:
        quad(G, [(*a, h - .035), (*a, h), (*d, h), (*d, h - .035)], riga((f[1] - 4, f[1]), sfasa, sfasa + t1 - t0), indietro)
        a, d = sc.p(s0, t0), sc.p(s0, t1)
        h -= .035
    quad(G, [(*a, h - alzata - sotto), (*a, h), (*d, h), (*d, h - alzata - sotto)], riga(g, sfasa, sfasa + t1 - t0), indietro)


def gradini(sc, r):
    for k in range(sc.n):
        s0, s1 = k * sc.pedata, (k + 1) * sc.pedata if k < sc.n - 1 else sc.corsa + 0.32
        for a, b, t0, t1 in sc.campi:
            u, v = max(s0, a), min(s1, b if b < sc.corsa else s1)
            if v - u < 0.01:
                continue
            h = sc.q0 + (k + 1) * sc.alzata + (0.012 if k == sc.n - 1 else 0)
            lastra(sc, u, v, t0, t1, h, r, u == s0, sc.alzata if u == s0 else None, 0.5 if k == 0 else 0.05)


def muro(punti, spesso, parapetto=True, dentro=1, testa=(True, True)):
    """Muro a filari. punti = (x, y, piede fuori, piede dentro, cima): 'fuori' è la faccia sul filo dei punti, a destra di chi li
    percorre se dentro = 1; lo spessore va dall'altra parte. In cima la copertina di lastre, che sporge di 4 cm."""
    n = len(punti)
    lati = []
    for (ax, ay, *_), (bx, by, *_) in zip(punti, punti[1:]):
        L = math.dist((ax, ay), (bx, by))
        lati.append((-(by - ay) / L * dentro, (bx - ax) / L * dentro))
    spigoli = []
    for i in range(n):                      # lo spigolo di là dal muro: sulla bisettrice
        a, b = lati[max(0, i - 1)], lati[min(n - 2, i)]
        k = 1 + a[0] * b[0] + a[1] * b[1]
        spigoli.append(((a[0] + b[0]) / k, (a[1] + b[1]) / k))
    q = lambda i, d, h: (punti[i][0] + spigoli[i][0] * d, punti[i][1] + spigoli[i][1] * d, h)
    x = 0.0
    for i in range(n - 1):
        a, b = punti[i], punti[i + 1]
        L, d = math.dist(a[:2], b[:2]), lati[i]
        uv = lambda h0, h1, h2, h3: [(x / 4, h0 / 4), (x / 4, h1 / 4), ((x + L) / 4, h2 / 4), ((x + L) / 4, h3 / 4)]
        C, S = 0.10, 0.04
        quad(M, [q(i, 0, a[2]), q(i, 0, a[4] - C), q(i + 1, 0, b[4] - C), q(i + 1, 0, b[2])], uv(a[2], a[4] - C, b[4] - C, b[2]), (-d[0], -d[1], 0))
        quad(M, [q(i, spesso, a[3]), q(i, spesso, a[4] - C), q(i + 1, spesso, b[4] - C), q(i + 1, spesso, b[3])], uv(a[3], a[4] - C, b[4] - C, b[3]), (d[0], d[1], 0))
        u = riga(COPERTINE, x, x + L)
        quad(G, [q(i, -S, a[4]), q(i, spesso + S, a[4]), q(i + 1, spesso + S, b[4]), q(i + 1, -S, b[4])], u, (0, 0, 1))
        for z, v in ((-S, -1), (spesso + S, 1)):
            quad(G, [q(i, z, a[4] - C), q(i, z, a[4]), q(i + 1, z, b[4]), q(i + 1, z, b[4] - C)], riga(ALZATE[0], x, x + L), (d[0] * v, d[1] * v, 0))
            quad(G, [q(i, z, a[4] - C), q(i, z + S * -v, a[4] - C), q(i + 1, z + S * -v, b[4] - C), q(i + 1, z, b[4] - C)], riga(ALZATE[1], x, x + L), (0, 0, -1))
        x += L
    for i, v in ((0, -1), (n - 1, 1)):      # le testate
        if not testa[0 if i == 0 else 1]:
            continue
        p, d = punti[i], lati[0 if i == 0 else -1]
        fuori = (d[1] * v * dentro, -d[0] * v * dentro, 0)
        giu = min(p[2], p[3])
        quad(M, [q(i, 0, giu), q(i, 0, p[4] - C), q(i, spesso, p[4] - C), q(i, spesso, giu)], [(0, giu / 4), (0, (p[4] - C) / 4), (spesso / 4, (p[4] - C) / 4), (spesso / 4, giu / 4)], fuori)
        quad(G, [q(i, -S, p[4] - C), q(i, -S, p[4]), q(i, spesso + S, p[4]), q(i, spesso + S, p[4] - C)], riga(ALZATE[2], 0, spesso), fuori)


def levante(s):
    """Il filo a levante della scala del giardino (t di traverso a s metri dal primo gradino)."""
    return IMMACOLATA.st(81.72 + 8.98 * s / 15.95, -235.72 - 13.18 * s / 15.95)[1]


def scalinate():
    r = random.Random(5)
    for sc in (VITALI, ANGOLO1, ANGOLO2, AMEDEO):
        gradini(sc, r)
    # il rientro fra le case a metà di Via Vitali: un pianetto alla quota del gradino che ha davanti
    s0, s1 = VITALI.st(33.34, -185.24)[0], VITALI.st(31.74, -185.67)[0]
    lastra(VITALI, s0 - .05, s1 + .05, -6.35, -2.40, VITALI.gradino(s1) + .01, r, False, 1.0)

    # scala d'angolo: pianerottolo, muretto verso Via Roma, muro della terrazza di sopra
    giro = PIANEROTTOLI[0][2]
    P = [(x, y, MEZZO) for x, y in giro]
    pezzo(G).faccia([(x, h, y) for x, y, h in P[:1] + P[1:4] + P[6:]], [(x / 4, 1 - (18 + (y + 223.5) * 8) / 256) for x, y, _ in P[:1] + P[1:4] + P[6:]], (0, 1, 0))
    pezzo(G).faccia([(x, h, y) for x, y, h in P[3:7]], [(x / 4, 1 - (58 + (y + 224.5) * 12) / 256) for x, y, _ in P[3:7]], (0, 1, 0))
    a = ANGOLO1
    lungo = [(*a.p(s, -2.50), 101.4, a.alta(s) - .4, a.alta(s) + .16 + .85) for s in (-.02, a.corsa)]
    muro(lungo + [(64.95, -223.33, 101.4, MEZZO - .4, MEZZO + .95)], .22, dentro=-1, testa=(True, False))
    b = ANGOLO2
    cima = TERRAZZA + .95
    muro([(61.36, -220.98, a.alta(a.st(61.36, -220.98)[0]) - .4, TERRAZZA - .4, cima), (62.24 - .02, -223.08, MEZZO - .4, TERRAZZA - .4, cima),
          (61.87, -223.95, MEZZO - .4, TERRAZZA - .4, cima), (*b.p(b.corsa, 0), b.alta(b.corsa) - .4, TERRAZZA - .4, cima)], .25, dentro=-1, testa=(False, True))

    # giardino dell'Immacolata: gradini larghi un metro (i primi quattro si stringono a punta contro il marciapiede)
    sc = IMMACOLATA
    def ponente(s):
        return levante(s) + min(1.88, .62 + 1.26 * max(0, s) / 4.0)
    for k in range(sc.n):
        s0, s1 = k * sc.pedata, (k + 1) * sc.pedata if k < sc.n - 1 else sc.corsa + .35
        h = sc.q0 + (k + 1) * sc.alzata + (0.012 if k == sc.n - 1 else 0)
        f, g, z = PEDATE[r.randrange(4)], ALZATE[r.randrange(4)], r.uniform(0, 4)
        D0, D1, S0, S1 = ponente(s0), ponente(s1), *(levante(s) + (.12 if k > 2 else 0) for s in (s0, s1))   # .12: dentro il muretto
        A, B, C, D = sc.p(s0, D0), sc.p(s1, D1), sc.p(s1, S1), sc.p(s0, S0)
        quad(G, [(*A, h), (*B, h), (*C, h), (*D, h)], riga(f, z, z + abs(S0 - D0)), (0, 0, 1))
        quad(G, [(*A, h - sc.alzata - (.5 if k == 0 else .08)), (*A, h), (*D, h), (*D, h - sc.alzata - (.5 if k == 0 else .08))], riga(g, z, z + abs(S0 - D0)), (-sc.u[0], -sc.u[1], 0))
        for lato, t0, t1 in ((1, D0, D1), (-1, S0, S1)):   # i fianchi, dove il gradino sporge dal terreno
            A, B = sc.p(s0, t0), sc.p(s1, t1)
            giu = sc.alta(s0) - .45
            m = ((A[0] + B[0]) / 2 - sc.p(sc.st(*A)[0], (D0 + S0) / 2)[0], (A[1] + B[1]) / 2 - sc.p(sc.st(*A)[0], (D0 + S0) / 2)[1], 0)
            quad(G, [(*A, giu), (*A, h), (*B, h), (*B, giu)], riga(g, z, z + sc.pedata), m)


def muri():
    sc = IMMACOLATA
    alto = GIARDINO + .9
    # lungo il marciapiede: sale con la scala, poi parapetto del giardino in piano
    punti = []
    for x, y, giu in MURO:
        s = sc.st(x, y)[0]
        su = GIARDINO if s >= sc.corsa - .01 else sc.alta(s)
        punti.append((x, y, giu - .5, su - .4, (alto if s >= sc.corsa - .01 else su + .16 + .75)))
    muro(punti, .30, dentro=1, testa=(True, False))
    # verso l'aiuola bassa: fianco della scala, poi il muro fino alla casa
    e = [sc.p(s, levante(s)) for s in (3.2, 15.95)]
    muro([(*e[0], 101.4, sc.alta(3.2) - .4, sc.alta(3.2) + .16 + .75), (*e[1], 101.4, GIARDINO - .4, alto), (97.0, -246.80, 101.0, GIARDINO - .4, alto)], .25, dentro=-1, testa=(True, False))
    # cordolo fra la terra lungo la scala e il giardino
    a, b = (86.35, -251.88), (89.2, -249.93)
    muro([(*a, GIARDINO - .5, GIARDINO - .4, GIARDINO + .10), (*b, GIARDINO - .5, GIARDINO - .4, GIARDINO + .10)], .22, dentro=-1)
    # di qua dalla chiesa il giardino finisce sopra il recinto basso della piazza
    muro([(92.65, -287.2, 102.3, GIARDINO - .4, alto), (100.75, -288.17, 102.2, GIARDINO - .4, alto)], .28, dentro=1, testa=(False, False))
    muro([(92.65, -287.2, 102.4, 102.4, 103.75), (93.3, -292.1, 102.5, 102.5, 103.85), (98.2, -291.2, 102.4, 102.4, 103.80), (97.6, -289.2, 102.4, 102.4, 103.75)], .28, dentro=1, testa=(False, True))


# ------------------------------------------------------------------ scrittura e controllo

def scrivi():
    mats = {G: {"name": G, "color": [1, 1, 1], "tex": "props/casarano_gradini"}, M: {"name": M, "color": [.95, .93, .90], "tex": "pietra_vecchia"}}
    fuori, parti, tot = [], [], 0
    for nome, p in PEZZI.items():
        v = np.array(p.v) - np.array((PUNTO[0], POSATO, PUNTO[1]))
        a_terra = np.abs(v[:, 1]) < .021    # sotto i 2 cm il gioco crede che il punto stia a terra e gli fa seguire il terreno
        v[a_terra, 1] = .022
        parti.append({"m": len(fuori), "v": [round(float(c), 3) for c in v.ravel()], "n": [round(float(c), 3) for c in np.array(p.n).ravel()],
                      "uv": [round(float(c), 4) for c in np.array(p.uv).ravel()], "t": p.t})
        fuori.append(mats[nome])
        tot += len(p.t) // 3
    f = os.path.join(RES, "Props", NOME + ".json")
    with open(f, "w") as o:
        json.dump({"materials": fuori, "parts": parti}, o, separators=(",", ":"))
    if not os.path.exists(f + ".meta"):
        with open(f + ".meta", "w") as o:
            o.write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"{NOME}: {tot} triangoli")


def controllo():
    """Le rampe di terreno di terrapieni.json devono essere quelle di queste scale."""
    with open(os.path.join(QUI, "..", "sorgenti", "terrapieni.json"), encoding="utf-8") as f:
        strati = {t["nome"]: t for t in json.load(f)["casarano"]["strati"]}
    for sc in SCALE:
        t = strati.get(sc.nome)
        ok = t and all(abs(a - b) < .011 for p, q in zip(t["piano"], sc.piano()) for a, b in zip(p, q))
        print(f"{sc.nome}: {sc.n} gradini da {sc.alzata * 100:.1f} cm, pedata {sc.pedata * 100:.0f} cm, da {sc.q0:.2f} a {sc.q1:.2f} m" + ("" if ok else f"   ATTENZIONE: in terrapieni.json ci vuole \"piano\": {sc.piano()}"))
    for nome, q, _ in PIANEROTTOLI:
        if strati.get(nome, {}).get("quota") != q:
            print(f"{nome}   ATTENZIONE: in terrapieni.json ci vuole \"quota\": {q}")


if __name__ == "__main__":
    disegno()
    scalinate()
    muri()
    scrivi()
    controllo()
