#!/usr/bin/env python3
"""Il Palazzo di Vetro di Gallipoli, la torre scura che si vede da tutta la citta vecchia. Senza Blender: solo numpy e pillow.

    python3 Tools/modelli/gallipoli_palazzo_vetro.py

  Props/gallipoli_palazzo_vetro.json            base a fasce chiare, piano arretrato, lastra di vetro, piano arretrato, scatola in cima
  Textures/props/palazzo_vetro.png              i suoi disegni: un riquadro da 64 pixel = una campata (3,7 m) per un piano
  Textures/props/palazzo_vetro_luci.png         dove c'e vetro, per le finestre accese di notte (shader Salento/Palazzo)

Metri dal centro di Gallipoli, x = est, y = nord, h = altezza da terra. Fonti, misure e stime: Tools/sorgenti/gallipoli_palazzo_vetro/LEGGIMI.md.
"""
import json
import math
import os
import random
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from binario import Pezzo  # noqa: E402
from gallipoli_mercato import nuvole  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")
PUNTO = (60.0, -20.0)                                 # il punto del luogo in world.json
C, LATO, K = 64, 1024, 2                              # riquadro, lato del disegno, quanto piu grande si disegna
CREMA, SCURO = (196, 186, 166), (44, 50, 54)

# altezze
TERRA, BASE, LASTRA0, LASTRA1, CIMA0, CIMA1 = 3.6, 23.1, 25.6, 45.6, 47.6, 51.4
BX0, BX1, BY0, BY1 = 53.6, 65.2, -46.0, 9.0           # base
LX0, LX1, LY0, LY1 = 52.2, 66.2, -26.0, 11.4          # lastra di vetro
TX0, TX1, TY0, TY1 = 55.2, 63.2, -22.4, 9.2           # scatola in cima
PEZZI = {}
STANZE = random.Random(77)


def scala(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


# ------------------------------------------------------------------ disegni

def disegni():
    r = random.Random(12)
    im, lu = Image.new("RGB", (LATO * K, LATO * K), CREMA), Image.new("L", (LATO * K, LATO * K), 0)
    d, dl = ImageDraw.Draw(im), ImageDraw.Draw(lu)
    R = lambda x0, y0, x1, y1, c, e=d: e.rectangle((round(x0 * K), round(y0 * K), round(x1 * K) - 1, round(y1 * K) - 1), fill=c)
    # la lastra: cielo riflesso (piu chiaro a nord e in alto, con le nuvole), reticolo dei pannelli
    n1, n2 = nuvole(512, 3, 4), nuvole(512, 7, 9)
    for x0, campate in ((0, 10), (640, 4)):
        for i in range(campate * 5):
            for j in range(7 * 3):
                x, y = x0 + i * C / 5, j * C / 3
                nord = 1 - i / (campate * 5) if x0 == 0 else .75
                q = .30 + .28 * nord + .55 * (n1[int(y) % 512, int(x) % 512] - .4) + .25 * (n2[int(y * 1.3) % 512, int(x * .8) % 512] - .5) + .10 * (1 - j / 21)
                q = max(0, min(1, q)) + r.uniform(-.035, .035)
                vetro = (int(44 + 86 * q), int(58 + 92 * q), int(72 + 92 * q))
                if j % 3 == 2:                          # davanti ai solai il vetro e un filo piu scuro
                    vetro = scala(vetro, .93)
                R(x, y, x + C / 5, y + C / 3, vetro)
                R(x, y, x + C / 5, y + .8, scala(vetro, .62))
                R(x, y, x + .8, y + C / 3, scala(vetro, .66))
        for i in range(campate):
            for j in range(7):
                R(x0 + i * C + 3, j * C + 3, x0 + (i + 1) * C - 3, j * C + 41, 255, dl)
                for a in range(1, 5):
                    R(x0 + i * C + a * C / 5 - 1, j * C, x0 + i * C + a * C / 5 + 1, j * C + C, 60, dl)
    for i, j in ((1, 2), (7, 2), (8, 2), (4, 5)):       # finestre aperte a ribalta
        R(i * C + 26, j * C + 10, i * C + 38, j * C + 34, (206, 214, 218))
    # quattro file di finestre a nastro, tutte diverse
    for riga in range(4):
        y0 = 448 + riga * C
        for i in range(10):
            x0 = i * C
            R(x0, y0, x0 + C, y0 + C, CREMA)
            for a in range(4):                          # lastre di cemento
                R(x0 + a * C / 4, y0, x0 + a * C / 4 + .7, y0 + C, scala(CREMA, .86))
            R(x0, y0 + 12, x0 + C, y0 + 12.8, scala(CREMA, .84))
            R(x0, y0 + 25, x0 + C, y0 + C, SCURO)       # il nastro: vetri a gruppi di quattro
            for a in range(4):
                q = r.uniform(.2, .62) + .15 * nuvole(64, 4, riga)[i * 6 % 64, a * 9]
                v = (int(40 + 92 * q), int(50 + 98 * q), int(58 + 100 * q))
                R(x0 + a * 14 + 6, y0 + 27, x0 + a * 14 + 19, y0 + C - 2, v)
                R(x0 + a * 14 + 6, y0 + 27, x0 + a * 14 + 19, y0 + 33, scala(v, .7))
                R(x0 + a * 14 + 6, y0 + 28, x0 + a * 14 + 19, y0 + C - 3, 255, dl)
                if r.random() < .16:                    # tendina abbassata
                    h = r.randint(8, 26)
                    R(x0 + a * 14 + 6, y0 + 27, x0 + a * 14 + 19, y0 + 27 + h, (134, 134, 126))
            R(x0, y0 + 25, x0 + 5, y0 + C, (206, 204, 178) if (i + riga) % 3 else (120, 122, 116))   # il piedritto chiaro
            if r.random() < .07:
                R(x0 + 22, y0 + 27, x0 + 31, y0 + 56, (224, 228, 228))                               # ribalta aperta
    y0 = 704                                            # piani arretrati: vetrate scure fra i pilastri
    R(0, y0, 640, y0 + C, scala(CREMA, .78))
    for i in range(10):
        R(i * C + 8, y0 + 12, i * C + 56, y0 + C - 4, SCURO)
        for a in range(3):
            q = r.uniform(.1, .5)
            R(i * C + 10 + a * 15, y0 + 14, i * C + 23 + a * 15, y0 + C - 5, (int(40 + 60 * q), int(48 + 66 * q), int(54 + 70 * q)))
        R(i * C + 10, y0 + 14, i * C + 54, y0 + C - 6, 170, dl)
    y0 = 768                                            # piano terra: vetrine scure, l'ingresso nella quarta campata
    R(0, y0, 640, y0 + C, (74, 72, 68))
    for i in range(10):
        for a in range(2):
            q = r.uniform(.1, .55)
            x = i * C + 3 + a * 31
            R(x, y0 + 8, x + 28, y0 + C - 3, (int(38 + 50 * q), int(44 + 54 * q), int(48 + 56 * q)))
            R(x, y0 + 8, x + 28, y0 + 13, (30, 32, 34))
            R(x + 1, y0 + 14, x + 27, y0 + C - 4, 210, dl)
        if i in (3, 4):
            R(i * C + 3, y0 + 8, i * C + 62, y0 + C - 3, (150, 134, 96))
            R(i * C + 30, y0 + 8, i * C + 33, y0 + C, (40, 40, 40))
            R(i * C + 20, y0 + 34, i * C + 22, y0 + 50, (220, 214, 190))
            R(i * C + 41, y0 + 34, i * C + 43, y0 + 50, (220, 214, 190))
    y0 = 832                                            # la scatola in cima: cemento con una fila di finestre
    R(0, y0, 640, y0 + C, scala(CREMA, 1.03))
    for i in range(10):
        R(i * C, y0, i * C + .8, y0 + C, scala(CREMA, .82))
        R(i * C + 3, y0 + 12, i * C + 61, y0 + 33, SCURO)
        q = r.uniform(.35, .7)
        R(i * C + 5, y0 + 14, i * C + 59, y0 + 32, (int(50 + 86 * q), int(62 + 92 * q), int(74 + 94 * q)))
        R(i * C + 5, y0 + 14, i * C + 59, y0 + 32, 230, dl)
        R(i * C, y0 + 44, i * C + C, y0 + 45, scala(CREMA, .84))
    R(0, 896, 256, 1024, CREMA)                         # cemento
    for a in range(4):
        R(a * 64, 896, a * 64 + .8, 1024, scala(CREMA, .84))
        R(0, 896 + a * 32, 256, 896.8 + a * 32, scala(CREMA, .86))
    R(256, 896, 512, 1024, (164, 160, 152))             # tetto
    R(512, 896, 576, 1024, (52, 50, 48))                # metallo scuro
    R(576, 896, 608, 1024, (212, 206, 176))             # pilastrino chiaro
    R(608, 896, 640, 1024, (34, 38, 42))                # pilastrino in ombra
    R(640, 896, 896, 1024, (112, 106, 96))              # sotto i solai
    im = im.resize((LATO, LATO), Image.LANCZOS)
    a = np.asarray(im, float)
    sporco = np.ones((LATO, LATO))
    sporco[448:1024] = .92 + .13 * np.tile(nuvole(512, 6, 31), (2, 2))[448:1024]
    im = Image.fromarray(np.clip(a * sporco[..., None], 0, 255).astype(np.uint8))
    salva(im, "palazzo_vetro")
    salva(lu.resize((LATO // 2, LATO // 2), Image.BOX), "palazzo_vetro_luci")


META = open(os.path.join(RES, "Textures", "facciata_r1.png.meta"), encoding="utf-8").read()


def salva(im, nome):
    p = os.path.join(RES, "Textures", "props", nome + ".png")
    (im.quantize(220, dither=Image.Dither.FLOYDSTEINBERG) if im.mode == "RGB" else im).save(p, optimize=True)
    if not os.path.exists(p + ".meta"):
        righe = META.split("\n")
        righe[1] = "guid: " + uuid.uuid4().hex
        open(p + ".meta", "w", encoding="utf-8").write("\n".join(righe))
    print(f"{nome}.png {im.size[0]}x{im.size[1]} {os.path.getsize(p) // 1024} KB")


# ------------------------------------------------------------------ forma

def uv(x0, y0, x1, y1, m=.5):
    """Riquadro del disegno in pixel (y dall'alto) -> basso-sinistra, alto-sinistra, alto-destra, basso-destra."""
    s = 1 if x1 > x0 else -1
    a, b, c, e = (x0 + m * s) / LATO, (x1 - m * s) / LATO, 1 - (y1 - m) / LATO, 1 - (y0 + m) / LATO
    return [(a, c), (a, e), (b, e), (b, c)]


CEMENTO, TETTO, METALLO, CHIARO, OMBRA, SOTTO = (2, 898, 254, 1022), (258, 898, 510, 1022), (514, 898, 574, 1022), (578, 898, 606, 1022), (610, 898, 638, 1022), (642, 898, 894, 1022)


def muro(nome, a, b, h0, h1, z):
    """Parete da a a b (viste da fuori: a sinistra e b destra), dalla quota h0 a h1, col riquadro z. Il disegno si ripete, quindi
    spostarlo di numeri interi non lo cambia: cambia solo quali finestre si accendono di notte (lo shader le numera dalle uv)."""
    (ax, ay), (bx, by) = a, b
    su, sv = STANZE.randint(0, 40), STANZE.randint(0, 40)
    PEZZI.setdefault(nome, Pezzo()).faccia([(ax, h0, ay), (ax, h1, ay), (bx, h1, by), (bx, h0, by)], [(u + su, v + sv) for u, v in uv(*z)], (by - ay, 0, ax - bx))


def piano(nome, x0, y0, x1, y1, h, z, su=1):
    PEZZI.setdefault(nome, Pezzo()).faccia([(x0, h, y0), (x0, h, y1), (x1, h, y1), (x1, h, y0)], uv(*z), (0, su, 0))


def scatola(nome, x0, y0, x1, y1, h0, h1, z, sopra=None, sotto=None):
    for a, b in (((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1))):
        muro(nome, a, b, h0, h1, z)
    piano(nome, x0, y0, x1, y1, h1, sopra or z)
    if sotto:
        piano(nome, x0, y0, x1, y1, h0, sotto, -1)


V, D = "palazzo_vetro", "deco_palazzo_vetro"


def giro(x0, y0, x1, y1, smusso=0.0):
    """Contorno in senso antiorario visto dall'alto: di ogni lato, visto da fuori, il primo punto e a sinistra. Angolo nord-ovest smussato."""
    p = [(x0, y1 - smusso), (x0, y0), (x1, y0), (x1, y1), (x0 + smusso, y1)]
    return p + [p[0]] if smusso else [(x0, y1), (x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def fascia(nome, pianta, h0, h1, y, campata=3.7, inizio=0, quante=10, alto=C, sfasa=0):
    """Una fila di riquadri (riga y del disegno) lungo tutto il giro, una campata alla volta a gruppi di quattro."""
    k = inizio
    for a, b in zip(pianta, pianta[1:]):
        L = math.dist(a, b)
        n = max(1, round(L / campata))
        i = 0
        while i < n:
            g = min(4, n - i, quante - k % quante)
            p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            muro(nome, p(i / n), p((i + g) / n), h0, h1, (k % quante * C, y, (k % quante + g) * C, y + alto))
            i, k = i + g, k + g


def palazzo():
    r = random.Random(4)
    base = giro(BX0, BY0, BX1, BY1, 2.4)
    # piano terra: vetrine arretrate sotto il portico, pilastri tondi a filo
    fascia(V, giro(BX0 + 2.0, BY0 + .6, BX1 - .3, BY1 - 2.0), 0, TERRA, 768, inizio=1)
    piano(D, BX0, BY0, BX1, BY1 - 1.2, TERRA, SOTTO, -1)
    n = 14
    for i in range(n + 1):
        y = BY0 + .4 + (BY1 - 2.9 - BY0) * i / n
        scatola(V, BX0 + .15, y - .22, BX0 + .6, y + .22, 0, TERRA, CEMENTO)
    for x in (57.2, 61.0, 64.8):
        scatola(V, x - .22, BY1 - .6, x + .22, BY1 - .15, 0, TERRA, CEMENTO)
    # sei piani: fascia di cemento a filo, nastro di finestre rientrato di 25 cm
    alto = (BASE - 1.25 - TERRA) / 6
    dentro = giro(BX0 + .25, BY0 + .25, BX1 - .25, BY1 - .25, 2.5)
    for f in range(6):
        h, riga = TERRA + alto * f, 448 + C * ((f * 3 + 1) % 4)
        fascia(V, base, h, h + alto * .40, riga + .5, inizio=f * 3, alto=C * .385)
        fascia(V, dentro, h + alto * .40, h + alto, riga + C * .39, inizio=f * 3, alto=C * .605)
        for p, q in zip(base, base[1:]):               # davanzale
            quad_su(p, q, h + alto * .40, .25)
            if f < 6:
                quad_su(p, q, h + alto, .25, giu=True)
    h = BASE - 1.25
    fascia(V, base, h, BASE + .5, 448.5, inizio=5, alto=C * .385)
    piano(V, BX0 + .1, BY0 + .1, BX1, BY1 - 2.3, BASE, TETTO)
    piano(V, BX0 + 2.4, BY1 - 2.3, BX1, BY1 - .1, BASE, TETTO)
    for p, q in zip(base, base[1:]):                    # il parapetto visto dal tetto
        muro(V, q, p, BASE, BASE + .5, CEMENTO)
    # dietro, verso il cinema: la parte bassa di servizio
    scatola(V, BX1 - .1, BY0, 68.5, 0.0, 0, 19.6, CEMENTO, TETTO)
    # piano arretrato e lastra
    fascia(V, giro(BX0 + 2.6, LY0 + 2.0, BX1 - 2.0, BY1 - 5.0), BASE, LASTRA0, 704, inizio=2)
    for i in range(10):
        y = LY0 + 1.2 + (LY1 - LY0 - 4.6) * i / 9
        for x in (BX0 + .5, BX1 - .9):
            scatola(V, x - .3, y - .3, x + .3, y + .3, BASE, LASTRA0, CEMENTO)
    piano(D, LX0, LY0, LX1, LY1, LASTRA0, SOTTO, -1)
    lastra = giro(LX0, LY0, LX1, LY1)
    muro(V, *lastra[0:2], LASTRA0, LASTRA1, (0, 0, 640, 448))
    muro(V, *lastra[1:3], LASTRA0, LASTRA1, (640, 0, 896, 448))
    muro(V, *lastra[2:4], LASTRA0, LASTRA1, (640, 0, 0, 448))
    muro(V, *lastra[3:5], LASTRA0, LASTRA1, (896, 0, 640, 448))
    piano(V, LX0, LY0, LX1, LY1, LASTRA1, TETTO)
    passo = (LY1 - LY0) / 10
    for i in range(1, 11):                              # i pilastrini verticali: meta chiari, meta in ombra; a nord non ci sono
        y = LY1 - passo * i
        for x, s in ((LX0, -1), (LX1, 1)):
            if i < 3:
                continue
            a, b = (y, y + .28) if i == 10 else (y - .20, y + .20)
            xs = sorted((x, x + .22 * s))
            scatola(D, xs[0], a, xs[1], b, LASTRA0 + .2, LASTRA1 - .1, OMBRA)
            muro(D, *(((x + .23 * s, b), (x + .23 * s, a)) if s < 0 else ((x + .23 * s, a), (x + .23 * s, b))), LASTRA0 + .2, LASTRA1 - .1, CHIARO)
    # secondo piano arretrato, col telaio agli angoli
    fascia(V, giro(LX0 + 1.8, LY0 + 1.2, LX1 - 1.8, LY1 - 5.4), LASTRA1, CIMA0, 704, inizio=4)
    for x in (LX0 + .2, LX1 - .5):
        scatola(D, x, LY0 + .1, x + .3, LY1 - .1, CIMA0 - .35, CIMA0 - .02, CEMENTO, sotto=SOTTO)
        for y in [LY0 + .2 + passo * k for k in range(10)] + [LY1 - .5]:
            scatola(D, x, y, x + .3, y + .3, LASTRA1, CIMA0 - .3, CEMENTO)
    for y in (LY1 - .4, LY1 - 3.9, LY0 + .1):
        scatola(D, LX0 + .2, y, LX1 - .2, y + .3, CIMA0 - .35, CIMA0 - .02, CEMENTO, sotto=SOTTO)
    # la scatola in cima e il suo tetto sottile a tesa, un filo inclinato
    piano(D, TX0, TY0, TX1, TY1, CIMA0, SOTTO, -1)
    fascia(V, giro(TX0, TY0, TX1, TY1), CIMA0, CIMA1, 832, campata=4.0)
    p = PEZZI.setdefault(V, Pezzo())
    x0, y0, x1, y1, su = TX0 - 1.0, TY0 - 1.0, TX1 + 1.0, TY1 + 1.8, .35
    q = lambda x, y, t: (x, CIMA1 + (y - y0) / (y1 - y0) * su + t, y)
    p.faccia([q(x0, y0, .3), q(x0, y1, .3), q(x1, y1, .3), q(x1, y0, .3)], uv(*TETTO), (0, 1, 0))
    p.faccia([q(x0, y0, 0), q(x0, y1, 0), q(x1, y1, 0), q(x1, y0, 0)], uv(*METALLO), (0, -1, 0))
    for a, b, v in (((x0, y1), (x0, y0), (-1, 0, 0)), ((x0, y0), (x1, y0), (0, 0, -1)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 0, 1))):
        p.faccia([q(*a, 0), q(*a, .3), q(*b, .3), q(*b, 0)], uv(*METALLO), v)
    # sul tetto della base: casotto e macchine; sulla cima le antenne
    scatola(V, 58.0, -31.5, 61.2, -28.6, BASE, BASE + 2.3, CEMENTO, TETTO)
    for k in range(5):
        x, y = r.uniform(55.5, 62.5), -34.5 - k * 2.3
        scatola(D, x, y, x + 1.4, y + 1.0, BASE, BASE + 1.2, CHIARO, TETTO)
    for x, y, h in ((57.0, 5.0, 2.6), (61.5, -12.0, 1.8), (59.0, -18.0, 3.2)):
        scatola(D, x, y, x + .07, y + .07, CIMA1 + .3, CIMA1 + .5 + h, METALLO)
    # il corpo basso a vetri verso nord-est, davanti al Corso
    fascia(V, giro(BX1 - .5, 0.2, 68.3, 8.4), 0, 4.2, 768, inizio=6)
    piano(V, BX1 - .5, 0.2, 68.3, 8.4, 4.2, TETTO)


def quad_su(a, b, h, largo, giu=False):
    """Mensolina orizzontale larga 'largo' verso l'interno del giro, lungo il lato a-b."""
    L = math.dist(a, b)
    nx, ny = (a[1] - b[1]) / L * largo, (b[0] - a[0]) / L * largo
    P = [(a[0], h, a[1]), (a[0] + nx, h, a[1] + ny), (b[0] + nx, h, b[1] + ny), (b[0], h, b[1])]
    PEZZI.setdefault(D, Pezzo()).faccia(P, uv(*(SOTTO if giu else CEMENTO)), (0, -1 if giu else 1, 0))


def scrivi():
    mats, parti, tot = [], [], 0
    for nome, p in PEZZI.items():
        m = {"name": nome, "color": [1, 1, 1], "tex": "props/palazzo_vetro", "luci": "props/palazzo_vetro_luci", "celle": [LATO // C, LATO // C], "accese": .45}
        v = np.array(p.v) - np.array((PUNTO[0], 0, PUNTO[1]))
        parti.append({"m": len(mats), "v": [round(float(c), 3) for c in v.ravel()], "n": [round(float(c), 3) for c in np.array(p.n).ravel()],
                      "uv": [round(float(c), 4) for c in np.array(p.uv).ravel()], "t": p.t})
        mats.append(m)
        tot += len(p.t) // 3
    f = os.path.join(RES, "Props", "gallipoli_palazzo_vetro.json")
    json.dump({"materials": mats, "parts": parti}, open(f, "w"), separators=(",", ":"))
    if not os.path.exists(f + ".meta"):
        open(f + ".meta", "w").write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"gallipoli_palazzo_vetro: {tot} triangoli")


if __name__ == "__main__":
    disegni()
    palazzo()
    scrivi()
