#!/usr/bin/env python3
"""
Santa Maria di Leuca: la cascata monumentale dell'Acquedotto Pugliese con le due scalinate gemelle. Senza Blender: numpy e pillow.

    python3 Tools/modelli/leuca_cascata.py            # modello, acqua, texture, livelli del terreno e scheda del luogo
    python3 Tools/genera_rilievo.py                   # poi, se è cambiato qualche livello

  Props/leuca_cascata.json         gradini, muri, piazza della colonna, muro della fontana, letto di roccia
  Props/leuca_cascata_acqua.json   l'acqua: la accende World/Cascata.cs
  Textures/props/casc_*.png        muro, chianche, roccia, prato, edera, lastra con la carta della Puglia
  Tools/sorgenti/terrapieni.json   "leuca": i livelli del terreno sotto il modello (li scrive questo script: da _note a vieVia non si tocca a mano)
  world.json                       del luogo leuca_cascata: posizione, area libera, ingombro e piante

Si lavora sull'asse della cascata: s = metri in salita (0 = muro della fontana), T = metri di traverso (positivo = nord, a sinistra
di chi sale), h = quota sul mare. Le due metà sono uguali: ogni pezzo si fa con k = 1 (nord) e k = -1 (sud). Misure, fonti e
stime: Tools/sorgenti/leuca_cascata/LEGGIMI.md.
"""
import json
import math
import os
import random
import re
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from binario import Pezzo  # noqa: E402
from gallipoli_mercato import nuvole  # noqa: E402
from gallipoli_palazzo_vetro import salva  # noqa: E402

RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
SORGENTI = os.path.join(QUI, "..", "sorgenti")
SOTTO = 0.06                                # quanto il terreno sta sotto il pavimento del modello

# ------------------------------------------------------------------ l'asse

GIRO, O, ASSE = math.radians(17.45), (290.0, -38.5), -2.1
E, N = (math.cos(GIRO), math.sin(GIRO)), (-math.sin(GIRO), math.cos(GIRO))


def P(s, T):
    """Dall'asse della cascata ai metri dal centro di Leuca. La scala sud si apre di 0,8 gradi (Carta Tecnica e foto aerea)."""
    t = ASSE + T + (0.0135 * max(0.0, s - 5.6) * min(1.0, -T / 10) if T < 0 else 0.0)
    return O[0] + E[0] * s + N[0] * t, O[1] + E[1] * s + N[1] * t


# ------------------------------------------------------------------ quote e gradini

STRADA, PIAZZA, TERRAZZA, MEZZO0, MEZZO1, CIMA0, CIMA1, BELVEDERE = 10.0, 15.0, 19.9, 31.5, 33.7, 50.8, 55.15, 58.75
FUORI, DENTRO, MURO = 14.0, 10.65, 0.5      # le scale: fra 10,65 e 14 m dall'asse, muri da mezzo metro
FONDO = 18.9                                # il letto ai piedi della terrazza


def rampa(s0, s1, h0, h1, n, gruppo=None, riposo=1.5):
    """Linee dei gradini [(s, h dopo la linea)]; ogni 'gruppo' gradini un pianerottolo lungo, come nelle foto."""
    a, k = (h1 - h0) / n, []
    if not gruppo:
        return [(s0 + (s1 - s0) * i / n, h0 + a * (i + 1)) for i in range(n)]
    giri = n / gruppo
    lungo = (s1 - s0) / giri
    for i in range(n):
        g, j = divmod(i, gruppo)
        k.append((s0 + g * lungo + j * (lungo - riposo) / (gruppo - 1), h0 + a * (i + 1)))
    return k


A = rampa(-6.6, 1.8, PIAZZA, TERRAZZA, 29)
B = rampa(5.6, 43.4, TERRAZZA, MEZZO0, 70, 10)
C = rampa(50.0, 98.5, MEZZO1, CIMA0, 102, 17, 2.0)


def alta(s):
    """Quota del gradino a s metri, lungo le scale dritte."""
    if s < A[0][0]:
        return PIAZZA
    h = PIAZZA
    for linee in (A, B, C):
        for x, q in linee:
            if x > s:
                return h if not 43.4 < s < 50 else (MEZZO0 if s < 46.5 else MEZZO1)
            h = q
    return h


def letto(s):
    """Il letto della cascata ai lati del canale: circa un metro e mezzo sotto le scale."""
    return float(np.interp(s, (0, 9.0, 12, 39, 54, 68, 82, 97, 110), (FONDO, FONDO, FONDO + .75, 28.3, 33.5, 38.5, 43.5, 48.7, 48.7)))


ALA = ((-33.4, 10.0), (-30.2, 11.67), (-28.1, 11.67), (-25.1, 13.33), (-22.8, 13.33), (-18.2, 15.0))


def ala(s):
    return float(np.interp(s, *zip(*ALA)))


# il bordo del giardino roccioso (dalla Carta Tecnica), in giro da nord-ovest: verso le ali, la piazza e la strada
GIARDINO = [(-36.9, 8.1), (-35.9, 9.0), (-33.3, 13.4), (-30.1, 16.4), (-25.0, 17.8), (-21.3, 16.9), (-19.1, 15.1), (-18.2, 13.2), (-17.9, 12.1), (-17.2, 9.9), (-17.5, 8.0),
            (-18.3, 6.5), (-20.1, 5.9), (-22.7, 3.4), (-23.6, 0.0), (-22.9, -3.4), (-20.9, -5.8), (-18.3, -8.1), (-17.3, -10.4), (-17.8, -13.6), (-18.9, -16.0), (-21.2, -17.4),
            (-25.3, -17.8), (-29.1, -17.1), (-33.1, -14.6), (-36.1, -10.1), (-37.9, -5.2), (-38.5, -1.6), (-38.2, 2.6), (-37.2, 6.7)]
BORDO = {1: [(-36.6, 30.4), (-21.4, 30.3), (-15.4, 28.6), (-12.9, 26.8), (-10.4, 24.5), (-7.6, 20.2), (-6.7, 17.2), (-6.6, FUORI + MURO / 2)],
         -1: [(-36.6, -30.6), (-22.3, -30.4), (-17.2, -29.6), (-12.7, -27.2), (-10.0, -24.0), (-8.8, -15.6), (-6.6, -FUORI - MURO / 2)]}
CENTRO, RAGGIO = -12.1, 10.9                # la piazza tonda attorno alla colonna romana


def cima(T):
    """Dove passa, in alto, il muro curvo del belvedere sopra le rocce della sorgente."""
    return float(np.interp(T, (-10.4, -9.3, 1.5, 5.0, 10.5), (102.9, 102.9, 103.9, 105.0, 107.8)))


# ------------------------------------------------------------------ disegni

def celle(n, nx, ny, seme, scuoti=.8, filari=False):
    """Pietre irregolari che si ripetono ai bordi: per ogni pixel la distanza dalla commessura (in pixel) e il numero della pietra."""
    r = np.random.default_rng(seme)
    px, py = np.meshgrid(np.arange(nx) + .5, np.arange(ny) + .5)
    if filari:                              # pietre a corsi, sfalsate
        px = px + (np.arange(ny)[:, None] % 2) * .5
    c = np.stack([((px + r.uniform(-.5, .5, px.shape) * scuoti) / nx * n).ravel(), ((py + r.uniform(-.5, .5, py.shape) * (.35 if filari else scuoti)) / ny * n).ravel()], 1)
    tutti = np.concatenate([c + (a * n, b * n) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    quale = np.tile(np.arange(len(c)), 9)
    y, x = np.mgrid[:n, :n] + .5
    schiaccia = (nx / ny) if filari else 1.0
    d1, d2, q1 = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), int)
    for (cx, cy), k in zip(tutti, quale):
        if not (-n * .3 < cx < n * 1.3 and -n * .3 < cy < n * 1.3):
            continue
        d = np.hypot((x - cx) * schiaccia, y - cy)
        piu = d < d1
        d2 = np.where(piu, d1, np.minimum(d2, d))
        q1, d1 = np.where(piu, k, q1), np.where(piu, d, d1)
    return (d2 - d1) / 2 / max(1.0, schiaccia * .7), q1, len(c)


def pietre(nome, n, nx, ny, tinta, varia, giunto, largo, seme, filari=False, macchia=(118, 110, 96), nero=.3, buchi=.2, smusso=3.0):
    d, q, quanti = celle(n, nx, ny, seme, filari=filari)
    r = np.random.default_rng(seme + 9)
    a, b, c = nuvole(n, 4, seme), nuvole(n, 14, seme + 1), nuvole(n, 44, seme + 2, 2)
    k = (1 + r.uniform(-varia, varia, quanti))[q][..., None] * (1 + np.array([1, 0, -1.6]) * r.uniform(-.035, .035, quanti)[q][..., None])
    im = np.array(tinta, float) * k * (.84 + .26 * a + .20 * (b - .5) + .16 * (c - .5))[..., None]
    fine = r.random((n, n))
    im *= 1 - buchi * ((fine > .95) & (c > .45))[..., None]
    g = np.clip((nuvole(n, 6, seme + 5) - .5) * 2.6, 0, 1)[..., None] * nero
    im = im * (1 - g) + np.array(macchia) * g * (.8 + .4 * b[..., None])
    im *= (.80 + .20 * np.clip((d - largo) / smusso, 0, 1))[..., None]
    m = np.clip(1 - (d - largo * (.5 + b)) / 1.1, 0, 1)[..., None]
    im = im * (1 - m) + np.array(giunto) * (.75 + .5 * c[..., None]) * m
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), nome)


def roccia():
    """Calcare vivo: chiaro in cresta, crepe e buchi scuri, chiazze di terra."""
    n = 256
    a, b, c = nuvole(n, 5, 31), nuvole(n, 13, 32), nuvole(n, 40, 33, 2)
    crepe = np.minimum(np.abs(nuvole(n, 6, 34) - .5), np.abs(nuvole(n, 9, 35) - .5) * 1.4)
    im = np.array((203, 189, 163), float) * (.66 + .42 * a + .34 * (b - .5) + .26 * (c - .5))[..., None]
    t = np.clip((nuvole(n, 7, 36) - .52) * 4, 0, 1)[..., None] * .42
    im = im * (1 - t) + np.array((176, 136, 92)) * t * (.7 + .5 * b[..., None])
    g = np.clip((nuvole(n, 8, 37) - .55) * 4, 0, 1)[..., None] * .5
    im = im * (1 - g) + np.array((128, 126, 118)) * g * (.8 + .4 * c[..., None])
    im *= (1 - .24 * np.clip(1 - crepe / .014, 0, 1) * (.35 + b))[..., None]
    im *= 1 - .10 * (np.random.default_rng(3).random((n, n)) > .965)[..., None]
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), "casc_roccia")


def prato():
    """Il verde ai lati del canale: erba, secco, terra e qualche pietra."""
    n = 256
    r = random.Random(8)
    a, b, c = nuvole(n, 4, 51), nuvole(n, 12, 52), nuvole(n, 50, 53, 2)
    m = np.clip((a * .55 + b * .45 - .33) * 4, 0, 1)[..., None]
    im = np.array((86, 116, 46), float) * m + np.array((148, 132, 86), float) * (1 - m)
    im *= (.70 + .34 * b + .40 * (c - .3))[..., None]
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y, l, k = r.randrange(n), r.randrange(n), r.uniform(2, 6), r.random()
        col = (int(70 + 70 * k), int(104 + 56 * k), int(34 + 40 * k)) if m[y, x, 0] > r.random() * .9 else (int(150 + 40 * k), int(134 + 34 * k), int(84 + 30 * k))
        g = r.uniform(-1.2, 1.2)
        for ox in (0, -n):
            d.line((x + ox, y, x + ox + math.sin(g) * l, y - math.cos(g) * l), fill=col)
    for _ in range(26):
        x, y, w = r.randrange(n), r.randrange(n), r.uniform(2, 5)
        k = r.uniform(.8, 1.08)
        for ox in (0, -n):
            for oy in (0, -n):
                d.ellipse((x + ox - w, y + oy - w * .7, x + ox + w, y + oy + w * .7), fill=tuple(int(v * k) for v in (190, 178, 152)))
    salva(im, "casc_prato")


def edera():
    n = 128
    r = random.Random(4)
    im = Image.new("RGBA", (n * 2, n * 2), (58, 84, 40, 0))
    d = ImageDraw.Draw(im)
    for _ in range(620):
        x, y = r.uniform(6, 250), 256 * r.random() ** 1.0
        if r.random() < (y / 256) ** 1.5 * .85 or abs(x - 128) > 122 - 40 * (y / 256) + 18 * math.sin(y * .09):
            continue
        l, g, k = r.uniform(8, 15), r.uniform(-.9, .9), r.uniform(.6, 1.35)
        col = tuple(int(v * k) for v in ((62, 92, 40) if r.random() < .8 else (104, 118, 54))) + (255,)
        pt = [(0, 1), (.42, .45), (1, .35), (.55, -.05), (.62, -.7), (0, -.45), (-.62, -.7), (-.55, -.05), (-1, .35), (-.42, .45)]
        d.polygon([(x + (u * math.cos(g) - v * math.sin(g)) * l * .5, y + (u * math.sin(g) + v * math.cos(g)) * l * .5) for u, v in pt], fill=col)
    im = im.resize((n, n), Image.LANCZOS)
    b = np.asarray(im).copy()
    b[..., 3] = np.where(b[..., 3] > 110, 255, 0)
    salva(Image.fromarray(b), "casc_edera")


# contorno della Puglia (gradi, a mano libera dalla carta geografica) e i confini fra le province
PUGLIA = [(15.14, 41.92), (15.35, 41.91), (15.6, 41.93), (15.88, 41.94), (16.01, 41.95), (16.18, 41.89), (16.19, 41.78), (16.05, 41.71), (15.91, 41.63), (15.98, 41.49), (16.15, 41.39),
          (16.29, 41.32), (16.42, 41.28), (16.60, 41.21), (16.87, 41.13), (17.09, 41.06), (17.30, 40.95), (17.47, 40.84), (17.62, 40.77), (17.80, 40.71), (18.00, 40.65), (18.10, 40.52),
          (18.33, 40.36), (18.44, 40.26), (18.51, 40.12), (18.44, 39.99), (18.36, 39.80), (18.20, 39.83), (18.05, 39.92), (17.98, 40.05), (18.00, 40.16), (17.89, 40.26), (17.72, 40.30),
          (17.50, 40.30), (17.32, 40.33), (17.22, 40.45), (17.05, 40.52), (16.88, 40.43), (16.74, 40.60), (16.52, 40.72), (16.38, 40.82), (16.10, 40.94), (15.99, 41.08), (15.70, 41.10),
          (15.45, 41.09), (15.29, 41.16), (15.13, 41.30), (15.04, 41.50), (14.95, 41.60), (15.09, 41.75)]
PROVINCE = [[(16.15, 41.39), (15.96, 41.27), (15.99, 41.08)], [(17.47, 40.84), (17.20, 40.75), (17.08, 40.68), (16.74, 40.60)], [(17.38, 40.83), (17.42, 40.62), (17.62, 40.48), (17.72, 40.30)],
            [(18.10, 40.52), (17.86, 40.46), (17.80, 40.36), (17.72, 40.30)], [(15.35, 41.91), (15.42, 41.62), (15.70, 41.45), (15.45, 41.09)], [(16.42, 41.28), (16.35, 41.05), (16.38, 40.82)]]


def carta():
    """Il blocco di marmo in mezzo alla fontana: la Puglia in rilievo, la rosa dei venti, l'iscrizione (solo righe: nelle foto non si legge)."""
    W, H, K = 256, 256, 3
    fondo = Image.new("L", (W * K, H * K), 0)
    d = ImageDraw.Draw(fondo)
    q = lambda p: ((26 + (p[0] - 14.93) * 57.5) * K, (24 + (41.97 - p[1]) * 57.5 * 1.18) * K)     # noqa: E731
    d.polygon([q(p) for p in PUGLIA], fill=255)
    alto = np.asarray(fondo.resize((W, H), Image.LANCZOS)).astype(float) / 255
    a, b, c = nuvole(W, 5, 61), nuvole(W, 14, 62), nuvole(W, 40, 63, 2)
    im = np.array((222, 208, 184), float) * (.86 + .18 * a + .12 * (b - .5) + .06 * (c - .5))[..., None]
    im = im * (1 - alto[..., None]) + np.array((168, 160, 146)) * (.80 + .26 * a + .22 * (b - .5) + .14 * (c - .5))[..., None] * alto[..., None]
    luce = np.roll(alto, (1, 1), (0, 1)) - np.roll(alto, (-1, -1), (0, 1))                       # il bordo in rilievo: chiaro in alto a sinistra, scuro sotto
    im *= (1 - .34 * np.clip(luce, -1, 1))[..., None]
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((W * K, H * K), Image.BICUBIC)
    d = ImageDraw.Draw(im)
    for l in PROVINCE:
        d.line([q(p) for p in l], fill=(112, 104, 92), width=3, joint="curve")
    cx, cy = 206 * K, 40 * K                                                                     # rosa dei venti
    for i in range(16):
        g, l = i * math.pi / 8, (15 if i % 4 == 0 else 10 if i % 2 == 0 else 5) * K
        for z, col in ((.16, (170, 150, 120)), (-.16, (128, 112, 90))):
            d.polygon([(cx, cy), (cx + math.sin(g) * l, cy - math.cos(g) * l), (cx + math.sin(g + z) * l * .34, cy - math.cos(g + z) * l * .34)], fill=col)
    r = random.Random(2)
    for y, x0, x1, t in ((160, 22, 234, 7), (176, 70, 190, 5), (188, 60, 198, 6), (199, 92, 166, 5), (210, 70, 188, 5), (221, 84, 172, 5)):
        x = x0 * K
        while x < x1 * K:                                                                        # lettere consumate
            l = r.uniform(3, 5.5) * K
            if r.random() > .15:
                for _ in range(2):
                    u = x + r.uniform(0, l * .6)
                    d.line((u, y * K, u + r.choice((0, 0, l * .3)), (y + t) * K), fill=(158, 134, 104), width=3)
                d.line((x, (y + r.choice((0, t / 2, t))) * K, x + l * .6, (y + r.choice((0, t / 2, t))) * K), fill=(162, 138, 108), width=2)
            x += l
    d.rectangle((4 * K, 150 * K, 251 * K, 152 * K), fill=(178, 160, 132))
    salva(im.resize((W, H), Image.LANCZOS), "casc_carta")


def disegni():
    pietre("casc_muro", 256, 8, 12, (202, 193, 172), .10, (156, 146, 124), .5, 11, filari=True, nero=.30, buchi=.09)
    pietre("casc_lastre", 256, 5, 5, (190, 183, 165), .08, (148, 142, 118), .7, 23, nero=.24, buchi=.07, smusso=2.0)
    roccia()
    prato()
    edera()
    carta()


# ------------------------------------------------------------------ forma

PEZZI = {}
MURI, LASTRE, ROCCIA, BLOCCO, VERDE, TONDO, MARMO, CARTA, BAGNATO, FERRO, EDERA = (
    "casc_muro", "casc_lastre", "casc_roccia", "casc_blocco", "casc_verde", "casc_tondo", "casc_marmo", "casc_carta", "casc_bagnato", "casc_ferro", "deco_casc_edera_foglie")
MATERIALI = {MURI: ("props/casc_muro", (1, 1, 1)), LASTRE: ("props/casc_lastre", (1, 1, 1)), ROCCIA: ("props/casc_roccia", (1, 1, 1)), BLOCCO: ("props/casc_roccia", (.97, .98, 1)),
             VERDE: ("props/casc_prato", (1, 1, 1)), TONDO: ("props/leuca_lastre", (.86, .84, .80)), MARMO: ("props/casc_roccia", (1, 1, .98)), CARTA: ("props/casc_carta", (1, 1, 1)),
             BAGNATO: ("props/casc_muro", (.80, .68, .54)), FERRO: (None, (.13, .33, .62)), EDERA: ("props/casc_edera", (1, 1, 1))}
METRI = {MURI: 3.4, LASTRE: 3.4, ROCCIA: 2.8, BLOCCO: 2.2, VERDE: 4.0, TONDO: 2.2, MARMO: 9.0, BAGNATO: 3.4, FERRO: 1.0}


def pz(m):
    return PEZZI.setdefault(m, Pezzo())


def verso(ds, dT, dh=0.0):
    return (E[0] * ds + N[0] * dT, dh, E[1] * ds + N[1] * dT)


def F(mat, punti, uv, v):
    """Faccia piana: punti (s, T, h), uv già in giri di texture, v = da che parte guarda (ds, dT, dh)."""
    q = []
    for s, T, h in punti:
        x, y = P(s, T)
        q.append((x, h, y))
    n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
    if len(q) == 4:
        n = n + np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[0]))
    if np.linalg.norm(n) < 1e-7:
        return
    pz(mat).faccia(q, [tuple(p) for p in uv], verso(*v))


def piatto(mat, punti, h, sposta=(0, 0), M=None):
    M = M or METRI[mat]
    F(mat, [(s, T, h) for s, T in punti], [((s + sposta[0]) / M, (T + sposta[1]) / M) for s, T in punti], (0, 0, 1))


def quadro(mat, a, b, ha0, ha1, hb0, hb1, v, u=0.0):
    """Parete fra due punti in pianta, con le quote sotto e sopra ai due capi."""
    M, L = METRI[mat], math.dist(a, b)
    F(mat, [(*a, ha0), (*a, ha1), (*b, hb1), (*b, hb0)], [(u / M, ha0 / M), (u / M, ha1 / M), ((u + L) / M, hb1 / M), ((u + L) / M, hb0 / M)], v)


def triangola(poli):
    """Triangoli di un poligono qualsiasi (via un'orecchia alla volta)."""
    p = list(poli)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0:
        p.reverse()
    c = lambda a, b, d: (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])            # noqa: E731
    fuori = []
    while len(p) > 3:
        for i in range(len(p)):
            a, b, d = p[i - 1], p[i], p[(i + 1) % len(p)]
            if c(a, b, d) <= 1e-9 or any(c(a, b, q) >= 0 and c(b, d, q) >= 0 and c(d, a, q) >= 0 for q in p if q not in (a, b, d)):
                continue
            fuori.append((a, b, d))
            del p[i]
            break
        else:
            raise SystemExit("poligono che si incrocia")
    return fuori + [tuple(p)]


def dentro(poli, s, T):
    s, T = np.asarray(s, float), np.asarray(T, float)
    d = np.zeros(np.broadcast(s, T).shape, bool)
    for (a, b), (c, e) in zip(poli, poli[1:] + poli[:1]):
        if b != e:
            d ^= ((b > T) != (e > T)) & (s < (c - a) * (T - b) / (e - b) + a)
    return d


def lontano(linea, s, T):
    """Distanza da una spezzata e metri lungo la spezzata del punto più vicino."""
    s, T = np.asarray(s, float), np.asarray(T, float)
    m, dove, l0 = np.full(np.broadcast(s, T).shape, 1e9), np.zeros(np.broadcast(s, T).shape), 0.0
    for (a, b), (c, e) in zip(linea, linea[1:]):
        L = math.dist((a, b), (c, e))
        u = np.clip(((s - a) * (c - a) + (T - b) * (e - b)) / L ** 2, 0, 1)
        d = np.hypot(s - a - (c - a) * u, T - b - (e - b) * u)
        dove, m = np.where(d < m, l0 + u * L, dove), np.minimum(m, d)
        l0 += L
    return m, dove


def nastro(linee, piede=None, mat=LASTRE, r=None):
    """Gradini: linee = [(punto di qua, punto di là, quota dopo la linea)], l'ultima chiude. L'alzata va dalla quota di prima a quella dopo."""
    r = r or random.Random(len(linee))
    prima = piede
    for (a, b, h), (c, d, _) in zip(linee, linee[1:]):
        o = (r.uniform(0, 9), r.uniform(0, 9))
        piatto(mat, [a, c, d, b], h, o)
        if prima is not None and h > prima + .001:
            m, z = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2)
            L, w, M = math.dist(a, b), r.uniform(0, 9), METRI[BLOCCO]
            F(BLOCCO, [(*a, prima - .03), (*a, h), (*b, h), (*b, prima - .03)], [(w, w), (w, w + .08), (w + L / M, w + .08), (w + L / M, w)], (m[0] - z[0], m[1] - z[1], 0))
        prima = h


def blocchi(linea, r, corto=.55, lungo=.95):
    """Divide una spezzata in conci di lunghezza diversa; gli spigoli restano spigoli."""
    p = [linea[0]]
    for a, b in zip(linea, linea[1:]):
        L = math.dist(a, b)
        if L < .05:
            continue
        w = []
        while sum(w) < L:
            w.append(r.uniform(corto, lungo))
        if len(w) > 1 and sum(w) - L > w[-1] * .5:
            w.pop()
        k, x = L / sum(w), 0.0
        for v in w:
            x += v * k
            p.append((a[0] + (b[0] - a[0]) * x / L, a[1] + (b[1] - a[1]) * x / L))
    return p


def muro(linea, su, giu_sin, giu_des, spesso=MURO, seme=1, corto=.40, lungo=.75, cappello=.24, sporge=.03, scabro=.045, mat=MURI, testate=(True, True), chiuso=False, quando=None):
    """Muro di pietra coi conci grossi in cima, ognuno in piano alla sua quota: in salita la cima viene a gradoni, come dal vero.
    su, giu_sin, giu_des = quote (numeri o funzioni di s, T): cima, piede a sinistra e a destra di chi percorre la linea."""
    r = random.Random(seme)
    p = blocchi(linea, r, corto, lungo)
    q = lambda f, a, b: f((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) if callable(f) else f          # noqa: E731
    n, lati = len(p), []
    for a, b in zip(p, p[1:]):
        L = math.dist(a, b)
        lati.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))             # a sinistra
    sp = []
    for i in range(n):
        a, b = (lati[i - 1], lati[i % (n - 1)]) if chiuso else (lati[max(0, i - 1)], lati[min(n - 2, i)])
        k = max(.35, 1 + a[0] * b[0] + a[1] * b[1])
        sp.append(((a[0] + b[0]) / k, (a[1] + b[1]) / k))
    X = lambda i, d: (p[i][0] + sp[i][0] * d, p[i][1] + sp[i][1] * d)                          # noqa: E731
    cime = [q(su, a, b) + r.uniform(-scabro, scabro) for a, b in zip(p, p[1:])]
    x, m = 0.0, spesso / 2
    for i in range(n - 1):
        a, b, L, d, c = p[i], p[i + 1], math.dist(p[i], p[i + 1]), lati[i], cime[i]
        if quando and not quando((a[0] + b[0]) / 2, (a[1] + b[1]) / 2):
            x += L
            continue
        gs, gd = q(giu_sin, a, b), q(giu_des, a, b)
        z = c - .05                     # la faccia sale dietro il concio: da sotto non si vede luce fra muro e concio
        quadro(mat, X(i, m), X(i + 1, m), gs, z, gs, z, (*d, 0), x)
        quadro(mat, X(i, -m), X(i + 1, -m), gd, z, gd, z, (-d[0], -d[1], 0), x)
        w, M = (r.uniform(0, 5), r.uniform(0, 5)), METRI[BLOCCO]
        A, B = X(i, m + sporge + r.uniform(-.01, .03)), X(i + 1, m + sporge + r.uniform(-.01, .03))
        Cc, D = X(i + 1, -m - sporge - r.uniform(-.01, .03)), X(i, -m - sporge - r.uniform(-.01, .03))
        g = 2 * m + 2 * sporge
        F(BLOCCO, [(*A, c), (*B, c), (*Cc, c), (*D, c)], [(w[0], w[1]), (w[0] + L / M, w[1]), (w[0] + L / M, w[1] + g / M), (w[0], w[1] + g / M)], (0, 0, 1))
        for u, v, z, k in ((A, B, 1, 0), (D, Cc, -1, g / M)):
            F(BLOCCO, [(*u, c - cappello), (*u, c), (*v, c), (*v, c - cappello)], [(w[0], w[1] + k - z * cappello / M), (w[0], w[1] + k), (w[0] + L / M, w[1] + k), (w[0] + L / M, w[1] + k - z * cappello / M)], (d[0] * z, d[1] * z, 0))
        lungo_ = (d[1], -d[0])
        for (u, v), j, z in (((A, D), i - 1, -1), ((B, Cc), i + 1, 1)):                       # le teste dei conci che spuntano sul vicino
            if chiuso:
                j %= n - 1
            capo = j < 0 or j >= n - 1 or (quando and not quando((p[j][0] + p[j + 1][0]) / 2, (p[j][1] + p[j + 1][1]) / 2))
            vicino = min(gs, gd) if capo else cime[j]
            if capo and not testate[0 if z < 0 else 1]:
                continue
            if capo:
                quadro(mat, X(i if z < 0 else i + 1, m), X(i if z < 0 else i + 1, -m), vicino, c - cappello, vicino, c - cappello, (lungo_[0] * z, lungo_[1] * z, 0))
                vicino = c - cappello
            if c - vicino > .02:
                F(BLOCCO, [(*u, vicino - .02), (*u, c), (*v, c), (*v, vicino - .02)], [(w[1], w[0]), (w[1] + (c - vicino) / M, w[0]), (w[1] + (c - vicino) / M, w[0] + g / M), (w[1], w[0] + g / M)], (lungo_[0] * z, lungo_[1] * z, 0))
        x += L


def scatola(mat, s0, s1, T0, T1, h0, h1, sotto=False, uv=None):
    for a, b, v in (((s0, T0), (s0, T1), (-1, 0, 0)), ((s1, T0), (s1, T1), (1, 0, 0)), ((s0, T0), (s1, T0), (0, -1, 0)), ((s0, T1), (s1, T1), (0, 1, 0))):
        quadro(mat, a, b, h0, h1, h0, h1, v if T1 > T0 or v[1] == 0 else (0, -v[1], 0), sum(a))
    piatto(mat, [(s0, T0), (s1, T0), (s1, T1), (s0, T1)], h1)
    if sotto:
        F(mat, [(s0, T0, h0), (s1, T0, h0), (s1, T1, h0), (s0, T1, h0)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, -1))


# ------------------------------------------------------------------ roccia e massi

def sassi(s, T, lato, seme, pieno=.85):
    """Dossi tondi messi a caso, uno per quadretto: quanto sporge la roccia (0-1) in ogni punto."""
    r = np.random.default_rng(seme)
    n = 997
    caso = r.random((4, n))
    i, j = np.floor(s / lato).astype(int), np.floor(T / lato).astype(int)
    esce = np.zeros(np.shape(s))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            k = ((i + a) * 73 + (j + b) * 179 + 5003) % n
            cs, cT, raggio, alto = (i + a + caso[0, k]) * lato, (j + b + caso[1, k]) * lato, lato * (.45 + .45 * caso[2, k]), caso[3, k]
            d = np.hypot(s - cs, (T - cT) * 1.15) / raggio
            esce = np.maximum(esce, np.where(alto < pieno, np.sqrt(np.clip(1 - d * d, 0, 1)) * (.35 + .65 * alto / pieno), 0))
    return esce


def campo(S, TT, H, quale, dove=None):
    """Superficie a maglia: S, TT, H = matrici dei punti, quale = materiale di ogni maglia (matrice di nomi)."""
    SUPERFICI.append((S, TT, H))
    X = np.zeros(S.shape + (3,))
    for i in np.ndindex(S.shape):
        x, y = P(S[i], TT[i])
        X[i] = (x, H[i], y)
    du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1)
    n = np.cross(du, dv)
    n *= np.sign(n[..., 1:2])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    for mat in set(quale.ravel().tolist()) - {""}:
        m, M = pz(mat), METRI[mat]
        nuovo = {}
        for i, j in zip(*np.nonzero(quale == mat)):
            v = []
            for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)):
                if (a, b) not in nuovo:
                    nuovo[a, b] = len(m.v)
                    m.v.append(X[a, b])
                    m.n.append(n[a, b])
                    m.uv.append((TT[a, b] / M, (S[a, b] * .75 + H[a, b] * .8) / M))
                v.append(nuovo[a, b])
            giri = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))
            for a, b, c in giri:
                w = np.cross(X_(m, v[b]) - X_(m, v[a]), X_(m, v[c]) - X_(m, v[a]))
                m.t += [v[a], v[b], v[c]] if w[1] > 0 else [v[a], v[c], v[b]]


def X_(m, i):
    return np.asarray(m.v[i])


def _ico():
    f = (1 + 5 ** .5) / 2
    v = [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]
    t = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [np.array(p) / math.hypot(1, f) for p in v]
    w, mezzi, piu = list(v), {}, []

    def a_meta(a, b):
        k = (min(a, b), max(a, b))
        if k not in mezzi:
            mezzi[k] = len(w)
            m = v[a] + v[b]
            w.append(m / np.linalg.norm(m))
        return mezzi[k]
    for a, b, c in t:
        x, y, z = a_meta(a, b), a_meta(b, c), a_meta(c, a)
        piu += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
    return (np.array(v), t), (np.array(w), piu)


PICCOLO, GRANDE = _ico()


def masso(s, T, h, raggio, r, fine=False, mat=BLOCCO, piatto_=.72):
    """Un masso di calcare: tondeggiante, storto, coi fianchi smussati. h = quota del centro."""
    v, t = GRANDE if fine else PICCOLO
    m = pz(mat)
    rr = np.random.default_rng(r.randrange(1 << 30))
    scala = np.array([rr.uniform(.8, 1.35), rr.uniform(.8, 1.05) * piatto_, rr.uniform(.75, 1.1)])
    q = v.copy()
    for _ in range(4):                       # tagli piani: spigoli da pietra spaccata
        d = rr.normal(size=3)
        d /= np.linalg.norm(d)
        k = rr.uniform(.62, .85)
        q -= np.maximum(q @ d - k, 0)[:, None] * d
    q *= (1 + rr.uniform(-.13, .13, len(q)))[:, None]
    q *= scala * raggio
    g, i = rr.uniform(0, 6.28), rr.uniform(-.3, .3)
    c, z = math.cos(g), math.sin(g)
    q = q @ np.array([[1, 0, 0], [0, math.cos(i), -math.sin(i)], [0, math.sin(i), math.cos(i)]]) @ np.array([[c, 0, z], [0, 1, 0], [-z, 0, c]])
    norm = np.zeros_like(q)
    for a, b, d in t:
        w = np.cross(q[b] - q[a], q[d] - q[a])
        if w @ (q[a] + q[b] + q[d]) < 0:
            w = -w
        for k in (a, b, d):
            norm[k] += w
    norm /= np.linalg.norm(norm, axis=1, keepdims=True) + 1e-9
    x, y = P(s, T)
    base, o, M = len(m.v), rr.uniform(0, 4, 2), METRI[mat]
    m.v += [p + (x, h, y) for p in q]
    m.n += list(norm)
    d = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
    giu = np.arccos(np.clip(d[:, 1], -1, 1)) * raggio / M / np.maximum(np.hypot(d[:, 0], d[:, 2]), .02)
    m.uv += [(a * p[0] + o[0], a * p[2] + o[1]) for a, p in zip(giu, d)]
    for a, b, d in t:
        w = np.cross(q[b] - q[a], q[d] - q[a])
        m.t += [base + a, base + b, base + d] if w @ (q[a] + q[b] + q[d]) > 0 else [base + a, base + d, base + b]


def foglia_edera(a, b, alto, giu, v, r):
    """Edera che pende da un muro: un cartoncino appena staccato."""
    ds, dT = v[0] * .07, v[1] * .07
    u = r.choice(((0, 1), (1, 0)))
    F(EDERA, [(a[0] + ds, a[1] + dT, alto - giu), (a[0] + ds, a[1] + dT, alto), (b[0] + ds, b[1] + dT, alto), (b[0] + ds, b[1] + dT, alto - giu)], [(u[0], 0), (u[0], 1), (u[1], 1), (u[1], 0)], (*v, 0))


# ------------------------------------------------------------------ le parti

def scale(k):
    """Una delle due scalinate, dalla piazza al belvedere."""
    r = random.Random(20 + k)
    a, b = k * DENTRO, k * FUORI
    seme = 100 if k > 0 else 200
    for linee, fine, piede in ((A, 1.8, PIAZZA), (B, 43.4, TERRAZZA), (C, 98.5, MEZZO1)):
        nastro([((s, a), (s, b), h) for s, h in linee] + [((fine, a), (fine, b), 0)], piede, r=r)
    lato = lambda f: (lambda s, T: f(s)) if not callable(f) or f.__code__.co_argcount == 1 else f                 # noqa: E731
    sotto = lambda s, T: alta(s) - .45                                                                           # noqa: E731
    bosco = lambda s, T: alta(s) - 3.4                                                                           # noqa: E731
    cresta = lambda s, T: alta(s) + .86                                                                          # noqa: E731
    fondo = lambda s, T: letto(s) - .7 if s > 5.6 else PIAZZA - .5                                                # noqa: E731
    va = lambda x, y: (x, y) if k > 0 else (y, x)     # piede verso nord, piede verso sud -> sinistra, destra di chi sale                                                  # noqa: E731
    T1, T2 = k * (DENTRO - MURO / 2), k * (FUORI + MURO / 2)
    muro([(-6.6, T1), (1.8, T1)], cresta, *va(sotto, fondo), seme=seme)
    muro([(5.35, T1), (46.25, T1)], cresta, *va(sotto, fondo), seme=seme + 1, testate=(True, False))
    muro([(46.25, T1), (50.0, T1)], lambda s, T: MEZZO1 + .86, *va(lambda s, T: MEZZO0 - .4, fondo), seme=seme + 2, testate=(True, False))
    muro([(50.0, T1), (98.5, T1)], cresta, *va(sotto, fondo), seme=seme + 3, testate=(False, False))
    muro([(-6.6, T2), (42.7, T2)], cresta, *va(bosco, sotto), seme=seme + 4)
    muro([(50.3, T2), (98.5, T2)], cresta, *va(bosco, sotto), seme=seme + 5, testate=(True, False))

    # il pianerottolo a metà: un muro lo taglia, e si gira attorno per il semicerchio che sporge nel bosco
    cs, cT = 46.5, k * 14.2
    nastro([((43.4, a), (43.4, cT), MEZZO0), ((46.25, a), (46.25, cT), 0)], r=r)
    nastro([((46.75, a), (46.75, cT), MEZZO1), ((50.0, a), (50.0, cT), 0)], r=r)
    fuori = lambda g: (cs - 3.5 * math.cos(g), cT + k * 4.7 * math.sin(g))                                       # noqa: E731
    dentro_ = lambda g: (cs - 1.15 * math.cos(g), cT + k * 1.9 * math.sin(g))                                     # noqa: E731
    n = 13
    giri = [math.pi * (.06 + .88 * i / (n - 1)) for i in range(n)]
    linee = [(dentro_(0), fuori(0), MEZZO0)] + [(dentro_(g), fuori(g), MEZZO0 + (MEZZO1 - MEZZO0) * (i + 1) / n) for i, g in enumerate(giri)] + [(dentro_(math.pi), fuori(math.pi), 0)]
    nastro(linee, MEZZO0, r=r)

    def quota_giro(s, T):
        g = math.atan2(max(0.0, k * (T - cT)) / 4.7, -(s - cs) / 3.5) / math.pi
        return MEZZO0 + (MEZZO1 - MEZZO0) * min(1.0, max(0.0, (g - .03) / .94))
    arco = [(cs - 3.75 * math.cos(g), cT + k * 4.95 * math.sin(g)) for g in np.linspace(0, math.pi, 15)]
    muro(arco, lambda s, T: quota_giro(s, T) + .86, *va(lambda s, T: MEZZO0 - 3.0, lambda s, T: quota_giro(s, T) - .4), seme=seme + 6, testate=(False, False))
    muro([(cs - 1.0 * math.cos(g), cT + k * 1.75 * math.sin(g)) for g in np.linspace(0, math.pi, 10)], lambda s, T: quota_giro(s, T) + .55, *va(lambda s, T: quota_giro(s, T) - .5, 31.2),
         spesso=.3, seme=seme + 7, testate=(False, False))
    for x0, x1, h in ((-1.15, -.2, MEZZO0), (.2, 1.15, MEZZO1)):        # e il muretto che chiude l'aiuola verso la scala
        muro([(cs + x0, cT), (cs + x1, cT)], h + .55, h - .5, h - .5, spesso=.3, seme=seme + 17)
    orlo = [(cs - .95 * math.cos(g), cT + k * 1.7 * math.sin(g)) for g in np.linspace(0, math.pi, 10)]
    orlo = [(s, T, quota_giro(s, T) + .28) for s, T in orlo]
    for p, q in zip(orlo, orlo[1:]):
        m = (cs, cT, 32.9)
        F(VERDE, [m, p, q], [(v[0] / METRI[VERDE], v[1] / METRI[VERDE]) for v in (m, p, q)], (0, 0, 1))
    muro([(cs, a), (cs, cT + k * .2)], MEZZO1 + 1.0, *va(MEZZO0 - .4, MEZZO1 - .4), seme=seme + 8, corto=.7, lungo=1.1, testate=(False, True))
    # la panchina di pietra contro il muro, dalla parte di monte
    q = sorted((k * 11.35, k * 13.25))
    scatola(BLOCCO, 46.85, 47.38, q[0], q[1], MEZZO1 + .36, MEZZO1 + .50, sotto=True)
    for T in (q[0] + .22, q[1] - .47):
        scatola(BLOCCO, 46.92, 47.30, T, T + .25, MEZZO1, MEZZO1 + .37)

    # la girata in cima: si esce, si gira attorno al muro e si torna al belvedere
    M0, M1, S1 = 101.65, 102.15, 105.3
    piatto(LASTRE, [(98.5, a), (M0, a), (M0, b), (98.5, b)], CIMA0)
    su1, giro, su2 = 12, 14, 21
    passo = (BELVEDERE - CIMA0) / (su1 + giro + su2)
    h1, h2 = CIMA0 + su1 * passo, CIMA0 + (su1 + giro) * passo
    Tg, Tb = 19.3, 12.7
    nastro([((98.5, k * (FUORI + (Tg - FUORI) * i / su1)), (M0, k * (FUORI + (Tg - FUORI) * i / su1)), CIMA0 + passo * (i + 1)) for i in range(su1)] + [((98.5, k * Tg), (M0, k * Tg), 0)], CIMA0, r=r)
    cs = (M0 + M1) / 2
    if k > 0:                               # a nord il giro è tondo, a sud è squadrato
        fuori = lambda g: (cs - 3.4 * math.cos(g), k * (Tg + 3.3 * math.sin(g)))                                 # noqa: E731
    else:
        def fuori(g):
            c, z = math.cos(g), math.sin(g)
            q = min(3.4 / max(1e-6, abs(c)), 3.3 / max(1e-6, z))
            return cs - q * c, k * (Tg + q * z)
    dentro_ = lambda g: (cs - .25 * math.cos(g), k * (Tg + .25 * math.sin(g)))                                    # noqa: E731
    giri = [math.pi * i / giro for i in range(giro + 1)]
    nastro([(dentro_(g), fuori(g), h1 + passo * (i + 1)) for i, g in enumerate(giri)], h1, r=r)
    if k < 0:                               # i due angoli del quadrato
        for g0, g1 in zip(giri, giri[1:]):
            if g0 < math.atan2(3.3, 3.4) < g1 or g0 < math.pi - math.atan2(3.3, 3.4) < g1:
                h = h1 + passo * (giri.index(g0) + 1)
                v = (cs + (-3.4 if g0 < 1.5 else 3.4), k * (Tg + 3.3))
                piatto(LASTRE, [fuori(g0), v, fuori(g1)], h)
    nastro([((M1, k * (Tg - (Tg - Tb) * i / su2)), (S1, k * (Tg - (Tg - Tb) * i / su2)), h2 + passo * (i + 1)) for i in range(su2)] + [((M1, k * Tb), (S1, k * Tb), 0)], h2, r=r)

    def quota_cima(s, T):
        T = k * T
        if T > Tg:
            g = math.atan2(T - Tg, -(s - cs))
            return h1 + (h2 - h1) * min(1, max(0, g / math.pi))
        if s < cs:
            return CIMA0 + (h1 - CIMA0) * min(1, max(0, (T - FUORI) / (Tg - FUORI)))
        return h2 + (BELVEDERE - h2) * min(1, max(0, (Tg - T) / (Tg - Tb)))
    if k > 0:
        giro_ = [(cs - 3.65 * math.cos(g), Tg + 3.55 * math.sin(g)) for g in np.linspace(0, math.pi, 13)]
    else:
        giro_ = [(cs - 3.65, -Tg), (cs - 3.65, -Tg - 3.55), (cs + 3.65, -Tg - 3.55), (cs + 3.65, -Tg)]
    fine = [(S1 + .25, k * (13.6 if k > 0 else 12.6))]
    parapetto = lambda s, T: quota_cima(s, T) + .9 if k > 0 or s < 105.2 else BELVEDERE + .95        # a sud, di là c'è il piazzale          # noqa: E731
    muro([(98.25, k * (FUORI + .0))] + giro_ + fine, parapetto, *va(lambda s, T: 47.2 if s < 102 else 49.6, lambda s, T: quota_cima(s, T) - .4),
         seme=seme + 9, testate=(False, True))
    muro([(cs, k * 9.5), (cs, k * Tg)], lambda s, T: max(quota_cima(103, T), CIMA0) + .9, *va(CIMA0 - 1.6, lambda s, T: quota_cima(103, T) - .4), seme=seme + 10)
    muro([(98.5, T1), (cs - .25, T1)], CIMA0 + .9, *va(CIMA0 - .4, 47.6), seme=seme + 11, testate=(False, False))
    v = [(1.95 + math.cos(g) * .62, 1.55 + math.sin(g) * .62) for g in np.linspace(0, math.pi, 9)]
    arco_ = [(1.33, 0.0)] + v[::-1] + [(2.57, 0.0)]
    for i in range(1, len(arco_) - 1):
        F(FERRO_SCURO, [(M0 - .012, k * (DENTRO + q[0]), CIMA0 + q[1]) for q in (arco_[0], arco_[i], arco_[i + 1])], [(0, 0)] * 3, (-1, 0, 0))
    for (x0, y0), (x1, y1) in zip([(1.33, 0.0)] + v[::-1], v[::-1] + [(2.57, 0.0)]):      # la ghiera di conci
        cx, cy = 1.95, 1.55
        fuo = lambda x, y: (x + (.24 if x > cx else -.24), y) if y < cy + .01 else (cx + (x - cx) * 1.39, cy + (y - cy) * 1.39)              # noqa: E731
        q = [(x0, y0), fuo(x0, y0), fuo(x1, y1), (x1, y1)]
        F(BLOCCO, [(M0 - .03, k * (DENTRO + a_), CIMA0 + b_) for a_, b_ in q], [(a_ / 2.2, b_ / 2.2) for a_, b_ in q], (-1, 0, 0))
    if k > 0:                               # a nord si esce verso est, lungo il muro del belvedere
        piatto(LASTRE, [(M1, a), (108.6, a), (108.6, 13.35), (S1, 13.35), (S1, Tb), (M1, Tb)], BELVEDERE + .012)
        muro([(cs - .25, T1), (cima(T1) + .1, T1)], BELVEDERE + .85, CIMA0 - .4, 47.6, seme=seme + 12, testate=(False, False))
        muro([(S1 + .25, 13.6), (124.6, 13.6)], lambda s, T: BELVEDERE + .9 + max(0, s - 110) * .035, 52.0, BELVEDERE - .5, seme=seme + 13, testate=(False, True))
    else:
        muro([(cs - .25, T1), (103.0, T1)], BELVEDERE + .85, 47.6, 47.6, seme=seme + 12, testate=(False, False))
        muro([(105.55, -22.6), (102.6, -37.0), (101.9, -39.6)], lambda s, T: BELVEDERE + .95 + max(0, -23 - T) * .03, BELVEDERE - .6, 49.0, seme=seme + 14)       # il ciglio del piazzale
        piatto(LASTRE, [(M1, -10.0), (107.0, -10.0), (107.0, -Tb), (M1, -Tb)], BELVEDERE + .012)


def terrazza():
    """Il muro della fontana, coi due veli d'acqua ai lati del blocco di marmo, e la terrazza che ci sta sopra."""
    r = random.Random(41)
    L = FUORI
    piatto(LASTRE, [(1.8, -L), (5.6, -L), (5.6, L), (1.8, L)], TERRAZZA)
    muro([(5.6, -DENTRO + .3), (5.6, DENTRO - .3)], TERRAZZA + .48, TERRAZZA - .3, FONDO - .6, spesso=.55, seme=42, corto=.7, lungo=1.2, testate=(False, False))
    # sotto il parapetto, dalla parte del letto: pietre grezze e archetti da cui esce l'acqua
    for i in range(10):
        T = -9.2 + i * 2.04
        scatola(FERRO_SCURO, 5.78, 5.93, T - .28, T + .28, FONDO - .1, FONDO + .42)
        for z in (-1, 1):
            masso(5.98, T + z * .55, FONDO + .2, r.uniform(.30, .38), r)
        masso(5.98, T, FONDO + .62, r.uniform(.32, .40), r)
        masso(5.96, T + 1.02, FONDO + r.uniform(.2, .5), r.uniform(.30, .42), r)

    # muro della fontana: bagnato dove scende l'acqua
    for T0, T1, m in ((-10.15, -8.6, MURI), (-8.6, -2.3, BAGNATO), (-2.3, 2.0, MURI), (2.0, 8.3, BAGNATO), (8.3, 10.15, MURI)):
        quadro(m, (1.55, T0), (1.55, T1), PIAZZA - .4, TERRAZZA + .02, PIAZZA - .4, TERRAZZA + .02, (-1, 0, 0), T0)
    for T0, T1 in ((-10.15, -2.25), (1.95, 10.15)):                                             # orlo da cui trabocca, e il parapetto dietro
        scatola(BLOCCO, 1.35, 1.85, T0, T1, TERRAZZA - .16, TERRAZZA + .03, sotto=True)
        muro([(2.05, T0), (2.05, T1)], TERRAZZA + .62, TERRAZZA - .1, TERRAZZA - .1, spesso=.42, seme=43 + int(T0), corto=.8, lungo=1.3)
    # il blocco: zoccolo, lastra con la carta, cornicione, balcone con la ringhiera blu
    a, b = -1.95, 1.65
    scatola(MARMO, -.12, 1.6, a - .12, b + .12, PIAZZA, PIAZZA + .62)
    scatola(MARMO, .08, 1.6, a, b, PIAZZA + .62, TERRAZZA + .12)
    F(CARTA, [(.07, b, PIAZZA + .72), (.07, b, TERRAZZA + .05), (.07, a, TERRAZZA + .05), (.07, a, PIAZZA + .72)], [(0, 0), (0, 1), (1, 1), (1, 0)], (-1, 0, 0))
    scatola(MARMO, -.02, 1.9, a - .10, b + .10, TERRAZZA + .08, TERRAZZA + .18, sotto=True)
    scatola(MARMO, -.17, 2.0, a - .25, b + .25, TERRAZZA + .18, TERRAZZA + .38, sotto=True)
    for T in (a - .05, b - .35):
        scatola(MURI, .1, .55, T, T + .40, TERRAZZA + .38, TERRAZZA + 1.42)
        scatola(BLOCCO, .06, .60, T - .04, T + .44, TERRAZZA + 1.42, TERRAZZA + 1.54)
        scatola(MURI, .55, 1.95, T + .06, T + .34, TERRAZZA + .38, TERRAZZA + 1.05)
        scatola(BLOCCO, .55, 2.0, T + .02, T + .38, TERRAZZA + 1.05, TERRAZZA + 1.17)
    for h in (.62, .90, 1.18):
        scatola(FERRO, .28, .34, a + .3, b - .3, TERRAZZA + h, TERRAZZA + h + .055, sotto=True)
    for i in (1, 2):
        T = a + .3 + (b - a - .6) * i / 3
        scatola(FERRO, .28, .34, T - .03, T + .03, TERRAZZA + .38, TERRAZZA + 1.2)
    piatto(LASTRE, [(.55, a + .3), (2.0, a + .3), (2.0, b - .3), (.55, b - .3)], TERRAZZA + .395)
    # rocce ai due fianchi della vasca, e aiuole con gli arbusti
    for k in (1, -1):
        for _ in range(9):
            T, s = k * r.uniform(8.4, 9.9), r.uniform(-1.6, 1.5)
            masso(s, T, PIAZZA + r.uniform(.1, 1.0) + max(0, s) * .9, r.uniform(.55, .95), r, True)
        for i in range(5):
            masso(1.45, k * (8.5 + i * .35), PIAZZA + 1.4 + i * .55, r.uniform(.45, .62), r)
        piatto(VERDE, [(-6.3, k * 7.6), (-6.3, k * 10.15), (1.55, k * 10.15), (1.55, k * 8.3)], PIAZZA + .42)
        muro([(-6.45, k * 10.1), (-6.45, k * 7.75), (-4.9, k * 7.75)], PIAZZA + .62, PIAZZA - .3, PIAZZA - .3, spesso=.36, seme=47 + k, corto=.6, lungo=1.0)


FERRO_SCURO = "casc_buio"
MATERIALI[FERRO_SCURO] = (None, (.10, .09, .08))
METRI[FERRO_SCURO] = 1.0


def piazza():
    """Il giro attorno alla colonna romana: chianche, cordoli tondi, parapetto sul giardino, muretto della vasca."""
    r = random.Random(51)
    for t in triangola(anello()):
        piatto(LASTRE, t, PIAZZA)
    giri = np.linspace(0, 2 * math.pi, 49)
    c = lambda R, g: (CENTRO + R * math.cos(g), R * math.sin(g))                                                  # noqa: E731
    for g0, g1 in zip(giri, giri[1:]):                                                                           # disco di lastre chiare e due cordoli
        piatto(TONDO, [(CENTRO, 0), c(10.0, g0), c(10.0, g1)], PIAZZA + .01)
        for R in (10.0, 5.4):
            piatto(BLOCCO, [c(R, g0), c(R + .34, g0), c(R + .34, g1), c(R, g1)], PIAZZA + .022, (r.uniform(0, 3), 0))
    # il muretto tondo fra la piazza e la vasca della fontana
    v = [c(RAGGIO, g) for g in np.linspace(-.80, .80, 17)]
    muro(v, PIAZZA + .62, PIAZZA - .3, PIAZZA - .3, spesso=.52, seme=52, corto=.7, lungo=1.1, cappello=.2)
    # il muro attorno al giardino: basso sulla strada, a gradoni lungo le ali, parapetto sulla piazza
    def su(s, T):
        if s > -24.5 and abs(T) < 16.6:
            return PIAZZA + .92
        return STRADA + .55 if s < -33.4 else ala(s) + .62
    def giu(s, T):
        return (PIAZZA if s > -24.5 and abs(T) < 16.6 else min(STRADA, naturale(s, T) + .1) if s < -33.4 else ala(s)) - .5
    g = list(reversed(GIARDINO))            # in senso antiorario: il giardino a sinistra... dentro
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(g, g[1:] + g[:1]))
    if area < 0:
        g.reverse()
    muro(g + g[:1], su, 9.0, giu, seme=53, corto=.6, lungo=1.0, chiuso=True)
    for k in (1, -1):
        s0 = 20.9 if k > 0 else 20.4
        def fuori(s, T):
            return (ala(s) if s < -18.2 else PIAZZA) + (1.02 if k > 0 else .95)
        d, w = (lambda s, T: (ala(s) if s < -18.2 else PIAZZA) - .5), (lambda s, T: 8.6 if s < -14 else 11.5)
        muro(BORDO[k], fuori, *((w, d) if k > 0 else (d, w)), seme=54 + k, corto=.75, lungo=1.25)


def anello():
    """Tutto quello che sta alla quota della piazza."""
    e = GIARDINO[GIARDINO.index((-21.3, 16.9)):GIARDINO.index((-21.2, -17.4)) + 1]
    n = [(-15.4, 28.6)] + [p for p in BORDO[1] if p[0] > -15] + [(-6.6, DENTRO - MURO), (1.55, DENTRO - MURO)]
    s = [(1.55, -DENTRO + MURO), (-6.6, -DENTRO + MURO)] + [p for p in reversed(BORDO[-1]) if p[0] > -17] + [(-15.4, -29.0)]
    return n + s + e[::-1]


# quote del terreno normale attorno al monumento, sui nodi della griglia del gioco (Carta Tecnica; qualcuna ritoccata perché la strada in
# basso arrivi in piano ai primi gradini)
NODI = [[238.86, -31.75, 9.6], [263.86, -31.75, 10.4], [288.86, -31.75, 18.5], [313.86, -31.75, 25.6], [338.86, -31.75, 31.8],
        [238.86, -56.75, 10.3], [263.86, -56.75, 10.2], [288.86, -56.75, 15.4], [313.86, -56.75, 23.3],
        [263.86, -81.75, 10.0], [288.86, -81.75, 15.6], [238.86, -6.75, 10.3], [263.86, -6.75, 12.2], [288.86, -6.75, 20.6], [313.86, -6.75, 27.4], [338.86, -6.75, 35.0],
        [363.86, -6.75, 43.0], [388.86, -6.75, 58.45], [413.86, -6.75, 59.6], [363.86, 18.25, 44.2], [388.86, 18.25, 54.0], [413.86, 18.25, 59.4], [388.86, -31.75, 48.8],
        [238.86, 18.25, 14.9], [263.86, 18.25, 18.8]]


def naturale(s, T):
    """Il terreno normale ai piedi delle gradinate: la stessa interpolazione del gioco (Rilievo.Interpola)."""
    x, y = P(s, T)
    h = {(a, b): q for a, b, q in NODI + [[238.86, -81.75, 11.4]]}
    a, b = 213.86 + 25 * ((x - 213.86) // 25), -106.75 + 25 * ((y + 106.75) // 25)
    m = [[h[round(a + 25 * i, 2), round(b + 25 * j, 2)] for i in (0, 1)] for j in (0, 1)]
    u, v = (x - a) / 25, (y - b) / 25
    return m[0][0] + ((m[0][1] - m[0][0]) * u + (m[1][1] - m[0][1]) * v if u >= v else (m[1][1] - m[1][0]) * u + (m[1][0] - m[0][0]) * v)


def ali(k):
    """Le due gradinate larghe che dalla strada salgono alla piazza: tre rampe da dieci gradini."""
    r = random.Random(60 + k)
    meta = [(s, T) for s, T in GIARDINO if T * k > 7 and s < -20.8]
    meta = sorted(meta) + [(-21.3, 16.9) if k > 0 else (-21.2, -17.4)]
    f = sorted((s, T) for s, T in BORDO[k] if s < -15) + ([(-15.4, 28.6)] if k > 0 else [(-15.4, -29.0)])
    qui = lambda s: (s, float(np.interp(s, *zip(*meta))))                                                         # noqa: E731
    la = lambda s: (s, float(np.interp(s, *zip(*sorted(set(f))))))                                                # noqa: E731
    fine = (meta[-1], (-15.4, f[-1][1]))

    def linea(s):                           # l'ultima rampa si apre a ventaglio
        if s <= -22.8:
            return qui(s), la(s)
        u = (s + 22.8) / 4.6
        a, b = qui(-22.8), la(-22.8)
        q = qui(-22.8 + (fine[0][0] + 22.8) * u), la(-22.8 + (fine[1][0] + 22.8) * u)
        return q if u < 1 else fine
    linee = []
    for (s0, h0), (s1, h1), n in ((ALA[0], ALA[1], 10), (ALA[2], ALA[3], 10), (ALA[4], ALA[5], 10)):
        linee += [(*linea(s0 + (s1 - s0) * i / n), h0 + (h1 - h0) * (i + 1) / n) for i in range(n)]
        if s1 < -20:
            linee.append((*linea(s1 + 1.0), h1))
    nastro(linee + [(*fine, 0)], STRADA - .3, r=r)
    # tra la strada e il primo gradino
    a, b = linea(-33.4)
    TT, S = np.linspace(8.2 if k > 0 else -11.7, b[1], 15), np.array((-36.7, -35.6, -34.5, -33.4, -32.6, -31.8))
    H = [[naturale(s, T) + .035 for T in TT] for s in S]
    for i in range(len(S) - 1):             # segue la strada, che sale verso nord: gli ultimi metri coprono i primi gradini
        for j in range(len(TT) - 1):
            q = [(S[i], TT[j], H[i][j]), (S[i + 1], TT[j], H[i + 1][j]), (S[i + 1], TT[j + 1], H[i + 1][j + 1]), (S[i], TT[j + 1], H[i][j + 1])]
            F(LASTRE, q, [(s / 3.4, T / 3.4) for s, T, _ in q], (0, 0, 1))


def giardino():
    """La roccia sotto la piazza, da cui l'acqua ricade nella vasca bassa sulla strada."""
    r = random.Random(71)
    s, T = np.arange(-38.8, -16.6, .62), np.arange(-18.4, 18.5, .62)
    S, TT = np.meshgrid(s, T, indexing="ij")
    chiuso = GIARDINO + GIARDINO[:1]
    d, dove = lontano(chiuso, S, TT)
    H = np.full(S.shape, 10.25)
    for (a, b), (c, e) in zip(GIARDINO, GIARDINO[1:] + GIARDINO[:1]):
        L = max(1, int(math.dist((a, b), (c, e)) / .8))
        for u in np.linspace(0, 1, L + 1):
            x, y = a + (c - a) * u, b + (e - b) * u
            if x < -33.4:
                continue
            alto = (PIAZZA if x > -24.5 and abs(y) < 16.6 else ala(x)) - .15
            largo = 3.3 if x > -24.5 and abs(y) < 9 else 5.0
            q = np.clip(1 - np.hypot(S - x, TT - y) / largo, 0, 1)
            H = np.maximum(H, 10.25 + (alto - 10.25) * (q ** .62 if largo < 4 else q ** 1.1))
    rocce = sassi(S, TT, 1.7, 5)
    H = H + rocce * .85 + sassi(S, TT, .9, 6) * .35 - .35
    vasca = np.hypot((S + 31.2) / 4.4, (TT) / 6.6)
    H = np.where(vasca < 1, np.minimum(H, 9.75 + .15 * rocce), H)
    m = (H[:-1, :-1] + H[1:, 1:]) / 2
    ripido = np.maximum(np.abs(np.diff(H, axis=0))[:, :-1], np.abs(np.diff(H, axis=1))[:-1]) > .42
    verde = nuvole(128, 9, 77)[:S.shape[0] - 1, :S.shape[1] - 1] > .52
    dentro_ = dentro(GIARDINO, S[:-1, :-1] + .31, TT[:-1, :-1] + .31) | (d[:-1, :-1] < .5)
    erba = ~ripido & verde & (vasca[:-1, :-1] > 1.05)
    for _ in range(3):                      # chiazze intere, non quadretti sparsi: vince la maggioranza attorno
        q = np.pad(erba.astype(int), 1, mode="edge")
        erba = sum(q[1 + a:q.shape[0] - 1 + a, 1 + b:q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5
    quale = np.where(dentro_, np.where(erba, VERDE, ROCCIA), "")
    campo(S, TT, H, quale)
    quota = lambda x, y: float(H[np.clip(int(round((x + 38.8) / .62)), 0, H.shape[0] - 1), np.clip(int(round((y + 18.4) / .62)), 0, H.shape[1] - 1)])       # noqa: E731
    for i in range(22):                     # l'orlo della vasca e i massi grossi della parete
        g = 2 * math.pi * i / 22 + r.uniform(-.1, .1)
        x, y = -31.2 + 4.6 * math.cos(g), 6.8 * math.sin(g)
        if x > -35.3:
            masso(x, y, quota(x, y) + .1, r.uniform(.38, .7), r)
    for _ in range(46):
        x, y = r.uniform(-36, -18.5), r.uniform(-16.5, 16.5)
        if dentro(GIARDINO, x, y) and math.hypot((x + 31.2) / 4.9, y / 7.2) > 1 and float(lontano(chiuso, x, y)[0]) > .9:
            masso(x, y, quota(x, y) + r.uniform(-.05, .2), r.uniform(.3, .85), r)
    for i in range(20):
        g = r.uniform(-1, 1)
        x, y = -23.4 - r.uniform(-.3, 2.6) + 5 * g * g, g * 9.5
        if dentro(GIARDINO, x - .8, y):
            masso(x, y, quota(x, y) + .1, r.uniform(.6, 1.15), r, True)
    return quota


def canale(s):
    """Le due file di massi che chiudono il canale (T a sud e a nord) a s metri."""
    apre = max(0.0, (s - 88) / 9) ** 2 * 3.2
    return -3.05 - apre + .22 * math.sin(s * .31), 3.75 + apre + .2 * math.sin(s * .27 + 2)


def roccioso():
    """Il letto della cascata: canale di roccia al centro, prati in pendenza ai lati, rocce della sorgente in cima."""
    r = random.Random(81)
    s = np.concatenate([[5.6, 6.6, 7.6, 8.4], np.arange(9.0, 97.01, .52)])
    T = np.concatenate([[-10.2, -9.1, -8.0, -6.9, -5.8, -4.9, -4.2], np.arange(-3.7, 4.5, .47), [5.0, 5.7, 6.7, 7.8, 9.0, 10.2]])
    S, TT = np.meshgrid(s, T, indexing="ij")
    base = np.array([letto(v) for v in s])[:, None]
    bordi = np.array([canale(v) for v in s])
    nel = (TT > bordi[:, :1]) & (TT < bordi[:, 1:])
    argine = np.exp(-(np.minimum(np.abs(TT - bordi[:, :1]), np.abs(TT - bordi[:, 1:])) / .55) ** 2)
    morbido = nuvole(256, 11, 82)[(S * 2).astype(int) % 256, ((TT + 12) * 6).astype(int) % 256]
    grossi, fini = sassi(S, TT, 1.75, 83), sassi(S, TT, .85, 84)
    H = base + np.where(nel, -.42 + .55 * grossi + .30 * fini, (morbido - .45) * .9 + .16 * grossi) + argine * .30
    piano = np.clip((S - 8.6) / 2.4, 0, 1)
    H = np.where(S < 11, FONDO + (H - FONDO) * piano + .05 * fini * (1 - piano), H)
    # la cima: la vasca ad arco e la parete da cui esce l'acqua
    righe = np.linspace(0, 1, 15)[1:]
    Sc = np.array([[97 + u * (cima(t) - 97) for t in T] for u in righe])
    Tc = np.repeat(T[None], len(righe), 0)
    u = righe[:, None] + 0 * Tc
    parete = np.clip((u - .22) / .70, 0, 1)
    g2, f2 = sassi(Sc + 300, Tc + (u * 9), 1.9, 85), sassi(Sc + 300, Tc + u * 6, .95, 86)
    H2 = letto(97) - .35 + parete ** .8 * 9.0 + (g2 * 1.0 + f2 * .35) * np.clip(u * 3, 0, 1) * np.clip((1.02 - u) * 6, .15, 1)
    H2 = np.minimum(H2, BELVEDERE + .1)
    S, TT, H = np.concatenate([S, Sc]), np.concatenate([TT, Tc]), np.concatenate([H, H2])
    n = len(s) - 1
    sm, tm = (S[:-1, :-1] + S[1:, 1:]) / 2, (TT[:-1, :-1] + TT[1:, 1:]) / 2
    b2 = np.array([[canale(v) for v in riga] for riga in sm])
    dentro_ = (tm > b2[..., 0] - .25) & (tm < b2[..., 1] + .25)
    erba = ~dentro_ & (sm > 9) & (np.arange(len(sm))[:, None] < n + 4)
    macchie = nuvole(256, 9, 87)[(sm * 2).astype(int) % 256, ((tm + 12) * 5).astype(int) % 256] > .66
    campo(S, TT, H, np.where(erba & ~macchie, VERDE, ROCCIA))
    for j, v in ((0, -1), (-1, 1)):         # i due fianchi delle rocce della sorgente, più alte del muretto delle scale
        for i in range(n, len(S) - 1):
            p = [(S[k, j], TT[k, j], h) for k, h in ((i, 47.0), (i + 1, 47.0), (i + 1, H[i + 1, j]), (i, H[i, j]))]
            F(ROCCIA, p, [(q[0] / METRI[ROCCIA], q[2] / METRI[ROCCIA]) for q in p], (0, v, 0))
    # massi: due file ai bordi del canale, una manciata dentro e sui prati, quelli grossi della sorgente
    for i in (0, 1):
        x = 9.2
        while x < 98.5:
            g = r.uniform(.34, .62) * (1.25 if r.random() < .12 else 1)
            t = canale(x)[i] + r.uniform(-.16, .16)
            masso(x, t, letto(x) + .30 + r.uniform(-.05, .16), g, r, g > .60)
            if r.random() < .30:
                masso(x + r.uniform(-.4, .4), t + (1 if i else -1) * r.uniform(.5, .9), letto(x) + r.uniform(.05, .2), g * .75, r)
            x += g * r.uniform(1.25, 1.75)
    for _ in range(95):
        x = r.uniform(11, 96)
        a, b = canale(x)
        masso(x, r.uniform(a + .6, b - .6), letto(x) - .05 + r.uniform(-.1, .15), r.uniform(.28, .62), r)
    for _ in range(70):
        x, k = r.uniform(12, 97), r.choice((-1, 1))
        masso(x, k * r.uniform(5.2, 9.7), letto(x) + r.uniform(-.1, .12), r.uniform(.25, .6), r)
    for i in range(17):                     # l'orlo tondo della vasca: a valle, verso il canale
        g = math.pi * (i / 16) + r.uniform(-.05, .05)
        masso(99.0 - 3.5 * math.sin(g), .35 + 3.7 * math.cos(g), letto(97) + .02 + r.uniform(-.05, .1), r.uniform(.28, .45), r)
    for _ in range(42):
        t, u = r.uniform(-9.6, 9.6), r.uniform(.25, .95)
        x = 97 + u * (cima(t) - 97)
        masso(x, t, letto(97) - .2 + max(0, (u - .22) / .70) ** .8 * 9.0 + r.uniform(0, .5), r.uniform(.55, 1.15), r, True)


def belvedere():
    linea = [(cima(T), T) for T in (-10.6, -9.3, -4, 1.5, 3.2, 5.0, 7.5, 10.2)]
    muro(linea, BELVEDERE + .9, 54.5, BELVEDERE - .6, seme=91, corto=.6, lungo=1.0)


def rampicanti():
    r = random.Random(95)
    for k in (1, -1):
        T = k * (DENTRO - MURO)
        s = 7.0
        while s < 97:
            largo = r.uniform(1.4, 2.6)
            if r.random() < (.5 if s < 45 else .28):
                alto = min(alta(s), alta(s + largo)) + r.uniform(.5, .8)
                foglia_edera((s, T), (s + largo, T), alto, min(alto - letto(s) + .1, r.uniform(1.4, 2.6)), (0, -k), r)
            s += largo * r.uniform(.6, 1.6)
    for k, linea in ((1, BORDO[1]), (-1, BORDO[-1])):
        for _ in range(4):
            i = r.randrange(1, len(linea) - 2)
            (a, b), (c, e) = linea[i], linea[i + 1]
            L = math.dist((a, b), (c, e))
            u = r.uniform(0, max(0, L - 2.2)) / L
            v = (-(e - b) / L * k * -1, (c - a) / L * k * -1)
            w = min(1, u + 2.0 / L)
            p, q = [(a + (c - a) * z + v[0] * MURO / 2, b + (e - b) * z + v[1] * MURO / 2) for z in (u, w)]
            foglia_edera(p, q, PIAZZA + .8, r.uniform(1.0, 1.7), v, r)


# ------------------------------------------------------------------ l'acqua (la accende e la fa scorrere World/Cascata.cs)

FERMA, VELO, SCHIUMA, BOLLE = "ferma", "velo", "schiuma", "bolle"


def acqua():
    """Specchi fermi, che ci sono sempre, e l'acqua della cascata aperta. Le uv scorrono: v cala nel verso della corrente."""
    global PEZZI
    tieni, PEZZI = PEZZI, {}
    METRI.update({FERMA: 4.0, VELO: 2.0, SCHIUMA: 3.0, BOLLE: 5.0})
    c = lambda cs, cT, a, b, n=20: [(cs + a * math.cos(2 * math.pi * i / n), cT + b * math.sin(2 * math.pi * i / n)) for i in range(n)]                  # noqa: E731
    piatto(FERMA, [(99.2 - 3.3 * math.sin(g), .35 + 3.5 * math.cos(g)) for g in np.linspace(0, math.pi, 13)], letto(97) + .02)
    piatto(FERMA, c(-31.2, 0, 4.3, 6.5), 10.02)
    # la vasca della fontana, e quella bassa: bolle quando la cascata è aperta
    arco = [(CENTRO + (RAGGIO + .2) * math.cos(g), (RAGGIO + .2) * math.sin(g)) for g in np.linspace(-.78, .78, 13)]
    piatto(BOLLE, arco + [(1.6, 8.6), (1.6, -8.6)], PIAZZA + .34)
    piatto(BOLLE, c(-31.0, 0, 4.0, 6.0), 10.10)
    # il canale, dal piede della sorgente al fondo
    S = np.concatenate([np.arange(98.8, 10, -1.6), [9.0, 7.6, 6.1]])
    prima = None
    for x in S:
        a, b = canale(x) if x > 9.5 else (-8.8, 8.8) if x < 8 else (-5.0, 5.4)
        h = letto(x) + (.20 if x > 11 else .12)
        riga = [((x, a + (b - a) * u, h + .16 * math.sin(math.pi * u) + .05 * math.sin(x * 2.1 + u * 9)), ((a + (b - a) * u) / 3.0, x * 1.05 / 3.0)) for u in np.linspace(0, 1, 6)]
        if prima:
            for (p, up), (q, uq), (p1, u1), (q1, v1) in zip(prima, prima[1:], riga, riga[1:]):
                F(SCHIUMA, [p, q, q1, p1], [up, uq, v1, u1], (0, 0, 1))
        prima = riga
    # la sorgente: l'acqua esce in alto fra le rocce e viene giù seguendole, sempre più larga
    for T0, T1, da, ondeggia in ((-3.4, -1.7, .62, 1), (-.9, 1.7, .10, 5), (2.9, 4.3, .48, 3)):
        prima, lungo, x0 = None, 0.0, 99.3 + (cima((T0 + T1) / 2) - .5 - 99.3) * (1 - da)
        for i in range(15):
            u = i / 14
            x, a, b = x0 + (99.0 - x0) * u, T0 - .9 * u + .3 * math.sin(u * 7 + ondeggia), T1 + .8 * u + .3 * math.sin(u * 6 + ondeggia * 2)
            riga = [(x, a + (b - a) * j / 4) for j in range(5)]
            riga = [(s, T, max(letto(97) + .1, liscia(s, T) + (.16 if 0 < j < 4 else .04))) for j, (s, T) in enumerate(riga)]
            if prima:
                lungo += math.dist(prima[0], riga[2])
                for p, q, p1, q1 in zip(prima[1], prima[1][1:], riga, riga[1:]):
                    v0, v1 = -prima[2] / METRI[SCHIUMA], -lungo / METRI[SCHIUMA]
                    F(SCHIUMA, [p, q, q1, p1], [(p[1] / 3.0, v0), (q[1] / 3.0, v0), (q1[1] / 3.0, v1), (p1[1] / 3.0, v1)], (-.5, 0, .8))
            prima = (riga[2], riga, lungo)
    # i due veli della fontana e i due getti nel giardino
    for T0, T1 in ((-8.6, -2.35), (2.05, 8.3)):
        cade(VELO, (1.38, T0, T1), TERRAZZA + .06, (.75, T0 - .05, T1 + .05), PIAZZA + .3, 5)
    for T0, T1, su in ((-4.6, -3.2, 13.3), (-1.7, 1.5, 13.9), (3.0, 4.2, 13.0)):
        cade(VELO, (-25.0, T0, T1), su, (-27.8, T0 - .5, T1 + .5), 10.0, 7)
    scrivi("leuca_cascata_acqua", {n: (None, (1, 1, 1)) for n in PEZZI})
    PEZZI = tieni


def cade(mat, da, h0, a, h1, n=8):
    """Un velo d'acqua che si stacca dall'orlo e cade: parabola, più larga in basso."""
    prima, lungo = None, 0.0
    for i in range(n + 1):
        u = i / n
        s, T0, T1, h = da[0] + (a[0] - da[0]) * u ** .5, da[1] + (a[1] - da[1]) * u, da[2] + (a[2] - da[2]) * u, h0 - (h0 - h1) * u
        if prima:
            lungo += math.dist((prima[0], prima[3]), (s, h))
        q = (s, T0, T1, h, lungo)
        if prima:
            M, z, w = METRI[mat], 5, prima
            for j in range(z):
                x0, x1, y0, y1 = [k[1] + (k[2] - k[1]) * v / z for k, v in ((w, j), (w, j + 1), (q, j), (q, j + 1))]
                F(mat, [(w[0], x0, w[3]), (w[0], x1, w[3]), (q[0], y1, q[3]), (q[0], y0, q[3])], [(x0 / M, -w[4] / M), (x1 / M, -w[4] / M), (y1 / M, -q[4] / M), (y0 / M, -q[4] / M)], (-1, 0, .3))
        prima = q


# ------------------------------------------------------------------ scrittura

PUNTO = P(-5.0, 0.0)                        # il luogo in world.json: sulla piazza, che è in piano
POSATO = PIAZZA - SOTTO


def corti(v, cifre):
    """Numeri arrotondati, quelli interi senza ".0": il file pesa un quinto in meno."""
    v = [round(float(c), cifre) for c in np.asarray(v, float).ravel()]
    return [int(c) if c == int(c) else c for c in v]


def scrivi(nome, materiali):
    fuori, parti, tot = [], [], 0
    for m, p in PEZZI.items():
        v = np.array(p.v) - np.array((PUNTO[0], POSATO, PUNTO[1]))
        v[np.abs(v[:, 1]) < .021, 1] = .022  # sotto i 2 cm il gioco crede che il punto stia a terra e gli fa seguire il terreno
        fine = 2 if m in (BLOCCO, ROCCIA, VERDE) else 3                # sulle pietre grezze bastano i centimetri
        parti.append({"m": len(fuori), "v": corti(v, fine), "n": corti(p.n, 2), "uv": corti(p.uv, fine), "t": p.t})
        tex, colore = materiali[m]
        q = {"name": m, "color": list(colore)}
        if tex:
            q["tex"] = tex
        if m == EDERA:
            q["cutout"] = True
        fuori.append(q)
        tot += len(p.t) // 3
        print(f"    {m}: {len(p.t) // 3} triangoli, {len(p.v)} punti")
    f = os.path.join(RES, "Props", nome + ".json")
    with open(f, "w") as o:
        json.dump({"materials": fuori, "parts": parti}, o, separators=(",", ":"))
    if not os.path.exists(f + ".meta"):
        with open(f + ".meta", "w") as o:
            o.write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"{nome}: {tot} triangoli, {os.path.getsize(f) // 1024} KB")


def arrotonda(punti):
    return [[round(v, 2) for v in P(*p)] for p in punti]


def strati():
    """I livelli del terreno sotto il modello: vale il primo che contiene il punto."""
    q = []

    def piano(nome, giro, a, b):            # a, b = (s, quota) di due punti lungo l'asse
        T = giro[0][1]
        d = P(a[0], T), P(b[0], T), (P(a[0], T)[0] + N[0] * 5, P(a[0], T)[1] + N[1] * 5)
        q.append({"nome": nome, "piano": [[round(v, 3) for v in (*p, h)] for p, h in zip(d, (a[1], b[1], a[1]))], "giro": arrotonda(giro)})

    def fermo(nome, giro, h):
        q.append({"nome": nome, "quota": round(h, 2), "giro": arrotonda(giro)})
    I, U = DENTRO - MURO, FUORI + MURO
    for k, dove in ((1, "nord"), (-1, "sud")):
        r = lambda s0, s1: [(s0, k * I), (s1, k * I), (s1, k * U), (s0, k * U)]                                    # noqa: E731
        piano(f"scala {dove}, dalla piazza", r(-6.6, 1.8), (-6.6, PIAZZA - SOTTO), (1.8, TERRAZZA - SOTTO - .17))
        piano(f"scala {dove}, prima rampa", r(5.6, 42.9), (5.6, TERRAZZA - SOTTO), (43.4, MEZZO0 - SOTTO))
        giro = [(46.5 - 4.0 * math.cos(g), k * (14.2 + 5.2 * math.sin(g))) for g in np.linspace(0, math.pi, 13)]
        fermo(f"scala {dove}, pianerottolo di sotto", [(42.9, k * I), (46.5, k * I)] + [(46.5, k * 19.4)] + giro[1:6][::-1] + [(42.9, k * U)], MEZZO0 - SOTTO - .04)
        fermo(f"scala {dove}, pianerottolo di sopra", [(46.5, k * I), (50.0, k * I), (50.0, k * U)] + giro[7:12][::-1] + [(46.5, k * 19.4)], MEZZO0 + 1.0)
        piano(f"scala {dove}, seconda rampa", r(50.0, 98.5), (50.0, MEZZO1 - SOTTO), (98.5, CIMA0 - SOTTO))
        if k > 0:
            f = [(101.9 - 3.9 * math.cos(g), 19.3 + 3.8 * math.sin(g)) for g in np.linspace(0, math.pi, 13)]
            a, b = f[:7], f[6:]
        else:
            a, b = [(98.0, -19.3), (98.0, -23.1), (101.9, -23.1)], [(101.9, -23.1), (105.8, -23.1), (105.8, -19.3)]
        fermo(f"scala {dove}, girata di sotto", [(98.5, k * I), (101.9, k * I)] + a[::-1] + [(98.0, k * U), (98.5, k * U)], CIMA0 - SOTTO)
        fermo(f"scala {dove}, girata di sopra", [(101.9, k * I), (105.6, k * I), (105.6, k * 13.8)] + b[::-1], CIMA0 + 3.0)
    fermo("terrazza della fontana", [(1.8, -U), (5.6, -U), (5.6, U), (1.8, U)], TERRAZZA - SOTTO)
    fermo("letto, il fondo", [(5.6, -I), (9.0, -I), (9.0, I), (5.6, I)], FONDO - .95)
    for a, b in ((9.0, 39.0), (39.0, 97.0)):
        piano(f"letto, da {a:.0f} a {b:.0f} m", [(a, -I), (b, -I), (b, I), (a, I)], (a, letto(a) - .95), (b, letto(b) - .95))
    fermo("letto, le rocce della sorgente", [(97.0, -I), (cima(-I), -I), (cima(-4), -4), (cima(1.5), 1.5), (cima(5.0), 5.0), (cima(I), I), (97.0, I)], letto(97) - .95)
    fermo("piazza della colonna", anello(), PIAZZA - SOTTO)
    for k, dove in ((1, "nord"), (-1, "sud")):
        g = [(s, T) for s, T in GIARDINO if T * k > 7 and -33.5 < s < -20.8]
        g = sorted(g, key=lambda p: p[0])
        dentro_ = [(-33.4, float(np.interp(-33.4, *zip(*sorted((s, T) for s, T in GIARDINO if T * k > 5 and s < -30)))))] + [p for p in g if p[0] < -21.35] + [(-21.3, 16.9) if k > 0 else (-21.2, -17.4)]
        b = BORDO[k]
        fuori = [(-15.4, 28.6), (-21.4, 30.55), (-22.8, 30.55), (-33.4, 30.6)] if k > 0 else [(-15.4, -29.0), (-17.2, -29.85), (-22.3, -30.65), (-22.8, -30.65), (-33.4, -30.8)]
        T = float(np.interp(-22.8, *zip(*sorted((s, T) for s, T in GIARDINO if T * k > 10))))
        fermo(f"gradinata {dove}, ultima rampa", [(-22.8, T)] + [p for p in dentro_ if p[0] > -22.8] + [p for p in fuori if p[0] >= -22.8], 13.2)
        piano(f"gradinata {dove}", [p for p in dentro_ if p[0] < -22.8] + [(-22.8, T)] + [p for p in fuori if p[0] <= -22.8], (-33.4, STRADA - .12), (-22.8, 13.33 - .12))
    fermo("giardino roccioso", GIARDINO, 9.5)
    return q


def scrivi_livelli():
    q = strati()
    for t in q:                             # niente punti doppi
        t["giro"] = [p for i, p in enumerate(t["giro"]) if math.dist(p, t["giro"][i - 1]) > .03]
    alto = {"nome": "piazzale del belvedere", "nodi": [[388.86, -31.75, 58.45], [388.86, -6.75, 58.45], [388.86, 18.25, 58.6]],
            "giro": arrotonda([(cima(T), T) for T in (-10.15, -9.3, -4, 1.5, 5.0, 7.5, 10.15)] + [(108.0, 10.4), (108.0, 13.7), (124.5, 13.7)])
            + [[413.86, 9.9], [413.86, -31.75]] + arrotonda([(101.9, -39.4), (102.6, -37.0), (105.8, -23.1), (105.6, -10.15)])}
    q.append(alto)
    d = {"_note": "La cascata monumentale: scale, terrazza, letto, piazza della colonna e giardino roccioso stanno ognuno alla sua quota; i muri fra un livello e l'altro li ha il modello. Scritto da Tools/modelli/leuca_cascata.py (da _note a vieVia: non toccare a mano).",
         "strati": q, "nodi": NODI,
         "giunti": [[[413.86, 9.8], [413.86, -31.0]], [[413.0, -32.6], [400.0, -45.6]], [[406.0, 9.9], [413.0, 9.9]]],
         "muriVia": [[253.0, -43.8], [295.2, -49.8], [273.7, -64.2], [297.8, -27.8]], "vieVia": [[282.3, -48.6], [291.1, -28.6], [276.9, -32.9]]}
    f = os.path.join(SORGENTI, "terrapieni.json")
    testo = open(f, encoding="utf-8").read()
    altro = {k: v for k, v in json.loads(testo).get("leuca", {}).items() if k not in d}      # lungomare, porto e rotonda: scritti a mano, restano
    righe = ['  "leuca": {', '    "_note": ' + json.dumps(d["_note"], ensure_ascii=False) + ",", '    "strati": [']
    righe += ["      " + json.dumps(t, ensure_ascii=False) + ("," if t is not q[-1] else "") for t in q] + ["    ],"]
    resto = [(k, d[k]) for k in ("nodi", "giunti", "muriVia", "vieVia")] + list(altro.items())
    righe += [f'    "{k}": {json.dumps(v, ensure_ascii=False)}' + ("," if k != resto[-1][0] else "") for k, v in resto] + ["  }"]
    nuovo = "\n".join(righe)
    vecchio = re.search(r'  "leuca": \{\n.*?\n  \}', testo, re.S)
    testo = testo.replace(vecchio.group(0), nuovo) if vecchio else re.sub(r"\n  \}\n\}\s*$", lambda _: "\n  },\n" + nuovo + "\n}\n", testo)
    json.loads(testo)
    open(f, "w", encoding="utf-8", newline="\n").write(testo)
    print(f"terrapieni.json: {len(q)} livelli")


def terreno(s, T, livelli=[]):
    """Quota del terreno del gioco sotto il modello (il primo livello che contiene il punto)."""
    if not livelli:
        livelli += strati()
    x, y = P(s, T)
    for t in livelli:
        if dentro([tuple(p) for p in t["giro"]], x, y):
            if "quota" in t:
                return t["quota"]
            a, b, c = (np.array(p, float) for p in t["piano"])
            n = np.cross(b - a, c - a)
            return a[2] - (n[0] * (x - a[0]) + n[1] * (y - a[1])) / n[2]
    raise SystemExit(f"pianta fuori dal monumento: {s:.1f}, {T:.1f}")


SUPERFICI = []                              # le superfici sagomate, per appoggiarci le piante


def sopra(s, T):
    m = [(float(d.min()), float(H.ravel()[d.argmin()])) for S, TT, H in SUPERFICI for d in [((S - s) ** 2 + (TT - T) ** 2).ravel()]]
    return min(m)[1]


def liscia(s, T):
    """Come sopra(), ma a metà strada fra i punti vicini: per l'acqua che scorre sulla roccia."""
    v = []
    for S, TT, H in SUPERFICI:
        d = ((S - s) ** 2 + (TT - T) ** 2).ravel()
        i = np.argsort(d)[:5]
        v.append((float(d[i[0]]), float((H.ravel()[i] / (d[i] + .02)).sum() / (1 / (d[i] + .02)).sum())))
    return min(v)[1]


def relativi(punti):
    return ";".join(f"{x - PUNTO[0]:.1f},{y - PUNTO[1]:.1f}" for x, y in (P(*p) for p in punti))


def pianta():
    """Contorno di tutto il monumento, in senso antiorario."""
    U = FUORI + MURO + .3
    # davanti alle gradinate comincia dal primo scalino: sul marciapiede ci stanno i cartelli della strada
    n = [(-38.8, 18.9), (-34.2, 18.9), (-34.2, 31.2), (-21.4, 31.2), (-14.8, 29.3), (-9.8, 25.4), (-6.8, 21), (-5.9, 17.5), (-5.9, U), (42.4, U), (43.2, 18.0), (46.5, 19.8), (49.8, 18.0), (50.6, U), (97.7, U), (97.7, 19.5), (99, 22.4), (101.9, 23.5), (104.8, 22.4), (106.1, 19.5), (106.1, 14.2), (124.8, 14.2)]
    s = [(124.8, 12.9), (112, 12.9), (112, -11.5), (106.1, -11.5), (106.1, -23.5), (102.4, -39.8), (101.3, -39.8), (104.9, -23.5), (97.7, -23.5), (97.7, -U), (50.6, -U), (49.8, -18.0), (46.5, -19.8), (43.2, -18.0), (42.4, -U), (-5.9, -U), (-8.2, -16), (-9.4, -24.4), (-12.4, -27.9), (-17.2, -30.4), (-22.3, -31.4), (-34.2, -31.6), (-34.2, -18.9), (-38.8, -18.9)]
    return n + s


def verde_():
    """Le piante del letto, delle aiuole e del giardino, come pezzi della libreria: nome:x,z,scala,giro."""
    r = random.Random(7)
    voci, messi = [], []

    def metti(nome, s, T, scala, vicino=.9, quota=None):
        if any(math.dist((s, T), q) < vicino for q in messi):
            return
        messi.append((s, T))
        x, y = P(s, T)
        voci.append(f"{nome}:{x - PUNTO[0]:.1f},{y - PUNTO[1]:.1f},{scala:.2f},{r.randrange(360)},{(quota or sopra(s, T) - .06) - terreno(s, T):.2f}")
    for _ in range(420):                    # fitti in basso, radi verso la cima (foto dall'alto)
        s = 10.0 + 87 * r.random() ** 1.35
        k = r.choice((-1, 1))
        T = k * r.uniform(5.1 if k > 0 else 4.5, 9.3)
        w, folto = r.random(), 1 + .75 * min(1, max(0, (62 - s) / 45))
        if w < .22:
            metti(f"arbusto_oleandro_{r.randint(1, 2)}", s, T, r.uniform(.8, 1.4) * folto, 1.6)
        elif w < .70:
            metti(f"arbusto_lentisco_{r.randint(1, 2)}", s, T, r.uniform(.8, 1.6) * folto, 1.25)
        elif w < .78:
            metti("arbusto_palma", s, T, r.uniform(.8, 1.3), 1.1)
        else:
            metti(r.choice(("erba_secca", "erba_fiorita", "erba_secca")), s, T, r.uniform(.8, 1.3))
    for k in (1, -1):                       # aiuole accanto alla fontana, aiuola del pianerottolo
        metti("arbusto_lentisco_1", -4.8, k * 9.0, 1.0, quota=PIAZZA + .40)
        metti("arbusto_lentisco_2", -3.0, k * 9.1, .95, quota=PIAZZA + .40)
        metti("arbusto_oleandro_1", 46.3, k * 15.0, .7, quota=32.72)
    for _ in range(150):
        s, T = r.uniform(-36.5, -18.5), r.uniform(-17, 17)
        if dentro(GIARDINO, s, T) and math.hypot((s + 31.2) / 5.4, T / 7.8) > 1 and lontano(GIARDINO + GIARDINO[:1], s, T)[0] > .8 and not (abs(T) < 6.5 and s > -29):
            w = r.random()
            metti("arbusto_oleandro_%d" % r.randint(1, 2) if w < .22 else "arbusto_lentisco_%d" % r.randint(1, 2) if w < .70 else "arbusto_palma" if w < .82 else "erba_secca" if w < .92 else "erba_fiorita",
                  s, T, r.uniform(.75, 1.35), 1.35)
    for s, T, n, z in ((-26, 14.5, "arbusto_lentisco_1", 1.2), (-22.6, 13.2, "arbusto_oleandro_1", 1.0), (-21, 9.5, "arbusto_lentisco_2", 1.1), (-29.5, 13.0, "arbusto_palma", 1.2), (-33, 9.4, "arbusto_lentisco_2", .9),
                       (-20.6, -10.6, "arbusto_lentisco_1", 1.2), (-22, -14.0, "arbusto_oleandro_2", 1.1), (-26.5, -15.0, "arbusto_lentisco_2", 1.2), (-30, -12.6, "arbusto_palma", 1.3), (-33.6, -9.6, "arbusto_lentisco_1", .8),
                       (-25.5, 9.4, "erba_fiorita", 1.2), (-26.5, -9.8, "erba_fiorita", 1.2), (-24.2, -11.8, "fico_india_2", .8)):
        metti(n, s, T, z)
    return ";".join(voci)


def scrivi_luogo():
    f = os.path.join(RES, "world.json")
    testo = open(f, encoding="utf-8").read()
    I = DENTRO - .3
    q = {"id": "leuca_cascata", "name": "Cascata monumentale", "town": "leuca", "lat": 0, "lon": 0, "offset": {"x": round(PUNTO[0], 2), "y": round(PUNTO[1], 2)}, "landmark": "insegna",
         "modello": "leuca_cascata", "rigido": True, "clearRadius": 0, "clearArea": relativi(pianta()),
         "ingombro": relativi([(-.3, -I), (102.5, -I), (103.9, 0), (107, I), (-.3, I)]), "heading": 0}
    vecchio = re.search(r'\{ "id": "leuca_cascata",[^\n]*\}', testo)
    if vecchio:                             # quello che è scritto a mano resta (acqua e orari)
        prima = json.loads(vecchio.group(0))
        q.update({k: v for k, v in prima.items() if k not in q})
    else:
        q["cascata"] = {"acqua": "leuca_cascata_acqua", "dalle": 20.5, "alle": 23.5}
    q["cascata"]["fari"] = ";".join(f"{x - PUNTO[0]:.1f},{h - POSATO:.1f},{y - PUNTO[1]:.1f}" for (x, y), h in ((P(s, T), h) for s, T, h in (
        (100.0, 0.3, 51.5), (76, 0.3, 43.6), (52, 0.3, 35.3), (28, 0.3, 27.0), (-1.6, 5.3, 17.0), (-1.6, -5.3, 17.0), (-28.5, 0, 12.0))))
    q["cascata"]["tonfi"] = ";".join(f"{x - PUNTO[0]:.1f},{h - POSATO:.1f},{y - PUNTO[1]:.1f},{w}" for (x, y), h, w in ((P(s, T), h, w) for s, T, h, w in (
        (99.4, 0.2, 48.9, 2.2), (6.4, -3, 19.0, 2.0), (6.4, 3, 19.0, 2.0), (.7, -7, 15.4, 1.2), (.7, -3.8, 15.4, 1.2), (.7, 3.6, 15.4, 1.2), (.7, 6.8, 15.4, 1.2), (-27.8, -.1, 10.2, 1.8), (-27.8, 3.6, 10.2, .7), (-27.8, -3.9, 10.2, .7))))
    q["arredi"] = verde_()
    nuovo = "{ " + json.dumps(q, ensure_ascii=False)[1:-1] + " }"
    if vecchio:
        testo = testo.replace(vecchio.group(0), nuovo)
    else:
        testo = re.sub(r'\n(\s*)(\{ "id": "leuca_colonna_romana",)', lambda m: "\n" + m.group(1) + nuovo + ",\n" + m.group(1) + m.group(2), testo, count=1)
    assert any(p["id"] == "leuca_cascata" for p in json.loads(testo)["pois"])
    open(f, "w", encoding="utf-8", newline="\n").write(testo)
    print(f"world.json: leuca_cascata, {q['arredi'].count(';') + 1} piante")


def main():
    if "--forma" not in sys.argv:
        disegni()
    for k in (1, -1):
        scale(k)
        ali(k)
    terrazza()
    piazza()
    giardino()
    roccioso()
    belvedere()
    rampicanti()
    scrivi("leuca_cascata", MATERIALI)
    acqua()
    scrivi_livelli()
    scrivi_luogo()


if __name__ == "__main__":
    main()
