#!/usr/bin/env python3
"""I condomini anni '60-'80: disegni delle facciate e pezzi 3D. Senza Blender: solo numpy e pillow.

    python3 Tools/modelli/palazzi.py            # tutto; con "disegni" o "pezzi" solo una parte

  Textures/palazzo_<a-f>.png          sedici riquadri (4 x 4), ognuno una campata di 3,6 m per un piano di 3,05 m: muro, finestre con le
                                      tapparelle su, a metà e giù, portefinestre, vetrocemento delle scale, finestrino del bagno
  Textures/palazzo_terra.png          sedici riquadri da 3,6 x 4,1 m per il piano terra: botteghe, saracinesche, garage, portoni
  Textures/palazzo_insegne.png        ventiquattro insegne di botteghe da mettere sulle vetrine
  Textures/palazzo_luci.png, palazzo_terra_luci.png   dove c'e vetro: di notte lo shader Salento/Palazzo ne accende qualcuno
  Textures/props/palazzo_*.png        cemento e copertine dei balconi, ringhiere, tende, panni, verande, condizionatori
  Props/palazzo_*.json                i pezzi: balconi (cinque forme), fianchi, divisori, tende, panni, condizionatori, parabole...

Li monta il gioco: Scripts/World/OsmTownBuilder.Palazzi.cs, che ha gli stessi numeri (campata, piano, ordine dei riquadri).
Insegne inventate e generiche, niente foto.
"""
import json
import math
import os
import random
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from binario import Pezzo  # noqa: E402
from gallipoli_mercato import carattere, nuvole  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")
CAMPATA, PIANO, TERRA = 3.6, 3.05, 4.1
LATO, K = 256, 2                                      # pixel di un riquadro; si disegna K volte più grande
PROFONDO = 1.25                                       # sporgenza dei balconi

# rivestimento, colore del muro, tapparelle, infissi, fascia dei solai
TIPI = {
    "a": ("intonaco", (236, 232, 222), (196, 196, 190), (232, 232, 228), (214, 210, 200)),
    "b": ("intonaco", (238, 230, 210), (112, 78, 54), (96, 70, 52), (226, 220, 206)),
    "c": ("klinker", (156, 86, 62), (226, 216, 194), (236, 234, 228), (224, 220, 210)),
    "d": ("intonaco", (236, 224, 190), (70, 98, 76), (226, 224, 216), (216, 208, 188)),
    "e": ("klinker", (206, 178, 132), (104, 74, 54), (88, 66, 52), (228, 224, 214)),
    "f": ("mosaico", (176, 192, 194), (220, 214, 200), (228, 230, 228), (226, 226, 220)),
}


def scala(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


class Foglio:
    """Un riquadro disegnato in metri: x da sinistra, y dal pavimento in su."""

    def __init__(self, largo, alto, colore=(0, 0, 0)):
        self.w, self.h, self.L = largo, alto, LATO * K
        self.im = Image.new("RGB", (self.L, self.L), colore)
        self.d = ImageDraw.Draw(self.im)
        self.luci = Image.new("L", (self.L, self.L), 0)
        self.dl = ImageDraw.Draw(self.luci)

    def luce(self, x0, y0, x1, y1, q):
        self.dl.rectangle((round(self.x(x0)), round(self.y(y1)), round(self.x(x1)) - 1, round(self.y(y0)) - 1), fill=q)

    def x(self, v):
        return v / self.w * self.L

    def y(self, v):
        return self.L - v / self.h * self.L

    def r(self, x0, y0, x1, y1, c):
        self.d.rectangle((round(self.x(x0)), round(self.y(y1)), round(self.x(x1)) - 1, round(self.y(y0)) - 1), fill=c)

    def scritta(self, x, y, t, alto, c, largo=9.0):
        p = int(alto / self.h * self.L)
        while self.d.textlength(t, font=carattere(p)) > self.x(largo) and p > 8:
            p -= 1
        self.d.text((self.x(x), self.y(y)), t, font=carattere(p), fill=c, anchor="mm")


# ------------------------------------------------------------------ muri

def muro(tipo, seme):
    """Il muro di un riquadro, che si ripete: rivestimento, fascia chiara del solaio in basso, ombra sotto quello di sopra."""
    genere, c, _, _, fascia = TIPI[tipo]
    r, f = random.Random(seme), Foglio(CAMPATA, PIANO, c)
    if genere == "klinker":
        file = 44
        for i in range(file):
            y0, y1 = i * PIANO / file, (i + 1) * PIANO / file
            n = 15
            for j in range(-1, n + 1):
                x0 = (j + (.5 if i % 2 else 0)) * CAMPATA / n
                k = random.Random(i * 97 + (j % n) + (i % 2) * 7919 + seme).uniform(.82, 1.12)
                f.r(x0 + .012, y0 + .012, x0 + CAMPATA / n, y1, scala(c, k))
        base = Image.new("RGB", f.im.size, scala(c, .72))
        f.im = Image.blend(base, f.im, .86)
        f.d = ImageDraw.Draw(f.im)
    elif genere == "mosaico":
        n, m = 60, 50
        g = np.random.default_rng(seme).normal(1, .075, (m, n, 1)) * np.array(c) + np.random.default_rng(seme + 1).normal(0, 5, (m, n, 3))
        f.im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize(f.im.size, Image.NEAREST)
        f.d = ImageDraw.Draw(f.im)
        for i in range(n):
            f.d.line((i * f.L / n, 0, i * f.L / n, f.L), fill=scala(c, .86))
        for i in range(m):
            f.d.line((0, i * f.L / m, f.L, i * f.L / m), fill=scala(c, .86))
    a = np.asarray(f.im, float)
    S = f.L
    a = a * (.93 + .14 * nuvole(S, 3, seme + 5))[..., None]
    if genere == "intonaco":
        a *= (.97 + .06 * nuvole(S, 40, seme + 6, 2))[..., None]
    f.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    f.d = ImageDraw.Draw(f.im)
    f.r(0, 0, CAMPATA, .20, fascia)                                                 # il solaio in cemento dipinto
    f.r(0, .185, CAMPATA, .20, scala(fascia, 1.06))
    f.r(0, 0, CAMPATA, .015, scala(fascia, .78))
    for i in range(3):                                                              # l'ombra della fascia di sopra
        f.r(0, PIANO - .045 * (i + 1), CAMPATA, PIANO - .045 * i, tuple(int(v * (.66 + .11 * i)) for v in (f.im.getpixel((5, int(f.y(PIANO - .3)))))))
    return f


def colature(im, seme, forza=.15):
    """Il nero che scende dalla fascia di sopra: diverso in ogni riquadro, e spento ai bordi perche i riquadri si affianchino."""
    S = im.size[0]
    g = np.random.default_rng(seme)
    righe = np.asarray(Image.fromarray(g.random((3, 34)).astype(np.float32)).resize((S, S), Image.BICUBIC))
    dove = np.asarray(Image.fromarray(g.random((1, 5)).astype(np.float32)).resize((S, 1), Image.BICUBIC))
    x = np.linspace(0, 1, S)
    bordo = np.clip(np.minimum(x, 1 - x) / .12, 0, 1)[None]
    lungo = .35 + .65 * dove
    giu = np.clip(1 - np.linspace(0, 1, S)[:, None] / lungo, 0, 1) ** 1.3
    k = forza * np.clip((righe - .55) / .3, 0, 1) * np.clip((dove - .3) / .4, 0, 1) * giu * bordo
    a = np.asarray(im, float) * (1 - k)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ finestre

def vetro(f, x0, y0, x1, y1, infisso, r, ante=2, tende=True):
    """Vetrata scura con le ante, la tenda chiara dietro e un riflesso di cielo."""
    f.r(x0, y0, x1, y1, infisso)
    b, passo = .055, (x1 - x0) / ante
    for i in range(ante):
        u0, u1 = x0 + i * passo + b, x0 + (i + 1) * passo - b
        v0, v1 = y0 + b, y1 - b
        f.luce(u0, v0, u1, v1, 255)
        n = 14
        for k in range(n):                                                          # in alto riflette il cielo
            q = k / (n - 1)
            f.r(u0, v0 + (v1 - v0) * k / n, u1, v0 + (v1 - v0) * (k + 1) / n + .01, (int(34 + 40 * q), int(42 + 50 * q), int(50 + 58 * q)))
        if tende:
            lato, quanto = r.choice((0, 1)), r.uniform(.35, .95)
            t0, t1 = (u0, u0 + (u1 - u0) * quanto) if lato == 0 else (u1 - (u1 - u0) * quanto, u1)
            c = r.choice(((196, 192, 180), (186, 184, 178), (200, 186, 160), (176, 184, 188)))
            m = max(3, int((t1 - t0) / .07))
            for k in range(m):
                f.r(t0 + (t1 - t0) * k / m, v0, t0 + (t1 - t0) * (k + 1) / m, v1 - .04, scala(c, .62 + .16 * (k % 2) + r.uniform(-.03, .03)))
        for s in (.12, .2):                                                         # riflesso obliquo
            p = u0 + (u1 - u0) * (s + .3)
            f.d.line((f.x(p), f.y(v1), f.x(max(u0, p - .22)), f.y(v0 + (v1 - v0) * .45)), fill=(126, 146, 160), width=2)


def tapparella(f, x0, y0, x1, y1, giu, colore):
    """Le stecche dall'alto fino a coprire la frazione 'giu' della finestra."""
    if giu <= 0:
        return
    b = y1 - (y1 - y0) * giu
    f.luce(x0, b, x1, y1, 0)
    f.r(x0, b, x1, y1, colore)
    y = y1
    while y > b + .02:
        f.r(x0, y - .055, x1, y - .043, scala(colore, .74))
        f.r(x0, y - .012, x1, y, scala(colore, 1.08))
        y -= .055
    f.r(x0, b, x1, b + .05, scala(colore, .86))
    if giu < .99:
        f.r(x0, b - .07, x1, b, (24, 28, 32))                                       # la sua ombra sul vetro


def foro(f, x0, y0, x1, y1, giu, tipo, r, ante=2, davanzale=True, bordo=True):
    """Un vano: cornice, vetrata incassata, tapparella, davanzale di marmo con la colatura."""
    genere, c, tapp, infisso, fascia = TIPI[tipo]
    if bordo:
        f.r(x0 - .09, y0 - (.02 if davanzale else 0), x1 + .09, y1 + .09, scala(fascia, .98))
        f.r(x1 + .075, y0, x1 + .09, y1 + .09, scala(fascia, .78))
    vetro(f, x0, y0, x1, y1, infisso, r, ante)
    tapparella(f, x0, y0, x1, y1, giu, scala(tapp, r.uniform(.94, 1.05)))
    f.r(x0, y1 - .10, x1, y1, scala(tapp, .42) if giu <= 0 else scala(tapp, .62))   # ombra del vano
    f.r(x0, y0, x0 + .035, y1, scala(infisso, .5))
    if davanzale:
        f.r(x0 - .14, y0 - .065, x1 + .14, y0, (226, 222, 212))
        f.r(x0 - .14, y0 - .10, x1 + .14, y0 - .065, scala(c, .62))
        for x in (x0 - .10, x1 + .10):
            for k in range(8):
                l = .05 - .004 * k
                col = f.im.getpixel((min(f.L - 1, max(0, int(f.x(x)))), min(f.L - 1, int(f.y(y0 - .16 - .07 * k)))))
                f.r(x - l / 2, y0 - .19 - .07 * k, x + l / 2, y0 - .11 - .07 * k, scala(col, .86 + .016 * k))


def facciata(tipo):
    r = random.Random(ord(tipo) * 31)
    im, luci = Image.new("RGB", (LATO * 4 * K, LATO * 4 * K)), Image.new("L", (LATO * 4 * K, LATO * 4 * K))
    seme = ord(tipo) * 10
    C = CAMPATA / 2
    base = muro(tipo, seme).im
    for i in range(16):
        f = Foglio(CAMPATA, PIANO)
        f.im = colature(base, seme * 100 + i, .04 if i == 0 else .15 if TIPI[tipo][0] == "intonaco" else .10)   # il muro cieco si ripete: quasi pulito
        f.d = ImageDraw.Draw(f.im)
        if i in (1, 2, 3):                                                          # finestra
            foro(f, C - .65, 1.0, C + .65, 2.42, (0, .5, 1)[i - 1], tipo, r)
        elif i in (4, 5, 6):                                                        # portafinestra e finestra
            g = ((0, 0), (1, .45), (1, 1))[i - 4]
            foro(f, .55, .20, 1.45, 2.42, g[0] if i != 4 else 0, tipo, r, 1 if i == 5 else 2, False)
            foro(f, 2.0, 1.0, 3.1, 2.42, g[1], tipo, r)
        elif i in (7, 8):                                                           # vetrata scorrevole
            foro(f, .75, .20, 2.85, 2.42, (0, .4)[i - 7], tipo, r, 2, False)
        elif i == 9:                                                                # bagno
            foro(f, C - .32, 1.45, C + .32, 2.42, .3, tipo, r, 1)
        elif i == 10:                                                               # scala: vetrocemento da solaio a solaio
            f.r(C - .75, 0, C + .75, PIANO, scala(TIPI[tipo][4], .94))
            n, m = 6, 14
            for a in range(n):
                for b in range(m):
                    k = r.uniform(.78, 1.1)
                    x, y = C - .66 + a * 1.32 / n, b * PIANO / m
                    f.r(x + .015, y + .015, x + 1.32 / n - .015, y + PIANO / m - .015, scala((134, 158, 158), k))
                    f.r(x + .05, y + .11, x + .11, y + .17, scala((206, 220, 218), k))
                    f.luce(x + .015, y + .015, x + 1.32 / n - .015, y + PIANO / m - .015, 130)
        elif i == 11:                                                               # due finestre strette
            for x, g in ((.95, .25), (2.65, 1)):
                foro(f, x - .42, 1.0, x + .42, 2.42, g, tipo, r, 1)
        elif i == 12:                                                               # portafinestra singola
            foro(f, C - .5, .20, C + .5, 2.42, .15, tipo, r, 2, False)
        elif i == 13:                                                               # finestra grande a tre ante
            foro(f, C - 1.05, 1.0, C + 1.05, 2.42, .2, tipo, r, 3)
        elif i == 14:                                                               # portafinestra e finestra, tapparelle diverse
            foro(f, 2.15, .20, 3.05, 2.42, .55, tipo, r, 2, False)
            foro(f, .5, 1.0, 1.6, 2.42, 0, tipo, r)
        elif i == 15:                                                               # muro macchiato, col tubo del gas
            f.r(2.9, 0, 2.94, PIANO, (206, 178, 74))
            f.r(2.94, 0, 2.955, PIANO, scala(TIPI[tipo][1], .6))
        im.paste(f.im, (i % 4 * LATO * K, i // 4 * LATO * K))
        luci.paste(f.luci, (i % 4 * LATO * K, i // 4 * LATO * K))
    return im.resize((LATO * 4, LATO * 4), Image.LANCZOS), luci.resize((LATO * 2, LATO * 2), Image.BOX)


# ------------------------------------------------------------------ piano terra

def travertino(seme, c=(214, 204, 184)):
    f, r = Foglio(CAMPATA, TERRA, c), random.Random(seme)
    for i in range(6):
        for j in range(3):
            k = r.uniform(.93, 1.05)
            f.r(j * 1.2 + .006, i * TERRA / 6 + .008, (j + 1) * 1.2 - .006, (i + 1) * TERRA / 6, scala(c, k))
            for _ in range(9):
                y, x = (i + r.random()) * TERRA / 6, j * 1.2 + r.uniform(0, .8)
                f.r(x, y, x + r.uniform(.1, .4), y + .012, scala(c, k * r.uniform(.84, .93)))
    a = np.asarray(f.im, float)
    S = f.L
    a *= (.90 + .16 * nuvole(S, 4, seme + 3))[..., None]
    a *= (1 - .24 * np.clip(1 - (S - np.arange(S)) / (S * .13), 0, 1))[:, None, None]    # sporco in basso
    f.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    f.d = ImageDraw.Draw(f.im)
    f.r(0, 0, CAMPATA, .28, (104, 98, 92))                                          # zoccolo di marmo scuro
    f.r(0, .265, CAMPATA, .28, (134, 128, 120))
    f.r(0, TERRA - .22, CAMPATA, TERRA, (222, 218, 208))                            # il solaio
    f.r(0, TERRA - .26, CAMPATA, TERRA - .22, (120, 112, 100))
    return f


BOTTEGHE = [  # nomi di mestiere, generici o inventati
    ("FERRAMENTA", (206, 60, 44), (250, 244, 226)), ("OTTICA", (240, 240, 236), (26, 70, 140)), ("LAVANDERIA", (54, 140, 180), (255, 255, 250)),
    ("MERCERIA", (244, 226, 170), (120, 40, 60)), ("AUTOSCUOLA", (250, 206, 40), (30, 30, 36)), ("CARTOLIBRERIA", (44, 104, 70), (246, 240, 214)),
    ("MACELLERIA", (240, 238, 232), (180, 30, 36)), ("PANIFICIO", (150, 92, 48), (252, 236, 196)), ("PIZZERIA", (30, 96, 60), (250, 250, 240)),
    ("CASALINGHI", (230, 120, 40), (255, 252, 240)), ("ELETTRODOMESTICI", (30, 60, 130), (250, 220, 60)), ("CALZATURE", (70, 50, 44), (232, 214, 170)),
    ("INTIMO DONNA", (236, 190, 200), (110, 30, 70)), ("GIOCATTOLI", (220, 50, 60), (252, 220, 60)), ("FIORI", (240, 244, 236), (190, 50, 110)),
    ("PARRUCCHIERE", (40, 40, 46), (236, 200, 120)), ("ASSICURAZIONI", (24, 74, 110), (240, 244, 246)), ("VIAGGI", (60, 170, 190), (255, 250, 220)),
    ("TENDAGGI", (120, 40, 50), (246, 230, 200)), ("COLORI E VERNICI", (250, 250, 246), (40, 120, 60)), ("PESCHERIA", (40, 110, 160), (240, 250, 252)),
    ("ORTOFRUTTA", (90, 150, 50), (255, 250, 210)), ("BAR DELLO SPORT", (160, 30, 36), (250, 240, 220)), ("ALIMENTARI", (246, 214, 80), (150, 34, 30))]


def insegne():
    """Due colonne da dodici, 256 x 42 pixel l'una (3,1 x 0,5 m)."""
    im = Image.new("RGB", (512 * K, 512 * K), (90, 88, 84))
    d = ImageDraw.Draw(im)
    for i, (t, fondo, c) in enumerate(BOTTEGHE):
        x, y, w, h = i % 2 * 256 * K, i // 2 * 42 * K, 256 * K, 42 * K
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=scala(fondo, .62))
        d.rectangle((x + 4, y + 4, x + w - 5, y + h - 5), fill=fondo)
        p = 60
        while d.textlength(t, font=carattere(p)) > w * .88:
            p -= 1
        d.text((x + w / 2, y + h / 2), t, font=carattere(p), fill=c, anchor="mm")
        if i % 3 == 0:
            d.rectangle((x + 12, y + h - 13, x + w - 13, y + h - 10), fill=c)
    return im.resize((512, 512), Image.LANCZOS)


def vetrina(f, r, telaio, roba):
    f.r(.25, .04, 3.35, 2.92, telaio)
    for x0, x1 in ((.34, 1.95), (2.06, 3.26)):
        porta = x0 > 1
        y0 = .10 if porta else .45
        f.luce(x0, y0, x1, 2.84, 235)
        for k in range(12):
            q = k / 11
            f.r(x0, y0 + (2.84 - y0) * k / 12, x1, y0 + (2.84 - y0) * (k + 1) / 12 + .01, (int(40 + 34 * q), int(46 + 40 * q), int(50 + 46 * q)))
        if not porta:
            for _ in range(26):                                                     # merce in vetrina
                x, y = r.uniform(x0 + .05, x1 - .2), y0 + r.choice((0, .62, 1.2))
                w, h = r.uniform(.08, .26), r.uniform(.12, .46)
                f.r(x, y, min(x1, x + w), y + h, scala(r.choice(roba), r.uniform(.6, .95)))
            for y in (y0 + .58, y0 + 1.16):
                f.r(x0, y, x1, y + .035, (150, 146, 138))
        else:
            f.r(x0 + .56, y0, x0 + .60, 2.84, telaio)
            f.r(x0 + .46, 1.0, x0 + .52, 1.4, (206, 206, 200))
            f.r(x0, 2.30, x1, 2.35, telaio)
        f.d.line((f.x(x0 + .3), f.y(2.8), f.x(x0 + .02), f.y(1.7)), fill=(140, 158, 168), width=3)
    f.r(.25, 2.84, 3.35, 2.92, scala(telaio, .7))


def serranda(f, x0, x1, alto, c, r):
    f.r(x0 - .06, 0, x1 + .06, alto + .06, (94, 90, 86))
    f.r(x0, .02, x1, alto, c)
    y = .02
    while y < alto:
        f.r(x0, y, x1, y + .025, scala(c, .70))
        f.r(x0, y + .025, x1, y + .05, scala(c, 1.10))
        y += .105
    f.r(x0, .02, x1, .12, scala(c, .8))
    for _ in range(7):                                                              # ruggine e ammaccature
        x, y = r.uniform(x0, x1 - .2), r.uniform(.05, .9)
        f.r(x, y, x + r.uniform(.03, .12), y + r.uniform(.02, .06), (136, 96, 66))


def terra():
    im, luci = Image.new("RGB", (LATO * 4 * K, LATO * 4 * K)), Image.new("L", (LATO * 4 * K, LATO * 4 * K))
    r = random.Random(77)
    roba = [(200, 60, 50), (230, 200, 80), (80, 140, 190), (220, 220, 214), (90, 160, 100), (170, 110, 70), (210, 140, 160)]
    for i in range(16):
        f = travertino(300 + i % 3)
        if i < 6:
            vetrina(f, r, ((196, 196, 190), (92, 72, 56), (206, 204, 198), (60, 58, 56), (188, 188, 182), (96, 70, 50))[i], roba)
        elif i in (6, 7, 8):
            c = ((168, 170, 168), (150, 154, 156), (76, 108, 92))[i - 6]
            serranda(f, .35, 3.25, 3.0, c, r)
            if i == 6:                                                              # cartello scritto a mano
                f.r(1.25, 1.35, 2.35, 1.95, (244, 240, 224))
                f.scritta(1.8, 1.75, "AFFITTASI", .24, (190, 40, 34), 1.0)
                f.scritta(1.8, 1.48, "vani 2", .17, (50, 50, 60), .8)
            elif i == 7:                                                            # scritte con la bomboletta
                for k, (c1, w) in enumerate((((40, 90, 170), 16), ((226, 226, 220), 6), ((200, 60, 120), 10))):
                    p = [(f.x(.55 + .17 * j), f.y(1.1 + .32 * math.sin(j * 1.35 + k * .7) + .04 * k)) for j in range(15)]
                    f.d.line(p, fill=c1, width=w, joint="curve")
            else:
                f.r(1.1, 3.1, 2.5, 3.45, (216, 210, 196))
                f.scritta(1.8, 3.27, "MAGAZZINO", .24, (70, 74, 78), 1.25)
        elif i in (9, 10):                                                          # garage: basculante o due porte
            for x0, x1 in (((.45, 3.15),) if i == 9 else ((.2, 1.68), (1.92, 3.4))):
                c = (182, 184, 180) if i == 9 else (118, 92, 70)
                f.r(x0 - .07, 0, x1 + .07, 2.57, (120, 116, 110))
                f.r(x0, 0, x1, 2.5, c)
                n = int((x1 - x0) / .17)
                for k in range(n):
                    f.r(x0 + k * (x1 - x0) / n, 0, x0 + k * (x1 - x0) / n + .02, 2.5, scala(c, .74))
                f.r(x0, 1.2, x1, 1.24, scala(c, .66))
                f.r((x0 + x1) / 2 - .1, 1.02, (x0 + x1) / 2 + .1, 1.08, (60, 58, 56))
                for k in range(4):
                    f.r(x0 + .15 + k * (x1 - x0 - .3) / 4, 2.18, x0 + .15 + (k + .7) * (x1 - x0 - .3) / 4, 2.32, (52, 56, 58))
            f.r(1.5, 2.75, 2.1, 3.15, (240, 240, 236))                              # passo carrabile
            f.d.ellipse((f.x(1.68), f.y(3.10), f.x(1.92), f.y(2.80)), fill=(40, 80, 160), outline=(200, 40, 40), width=5)
        elif i in (11, 12):                                                         # portone del palazzo
            tel = (186, 176, 150) if i == 11 else (112, 82, 58)
            f.r(.5, .04, 3.1, 3.05, (150, 140, 124) if i == 11 else (92, 84, 80))
            f.r(.68, .10, 2.92, 2.90, tel)
            for x0, x1, y0, y1 in ((.76, 1.24, .18, 2.2), (1.32, 1.80, .18, 2.2), (1.90, 2.38, .18, 2.2), (2.46, 2.84, .18, 2.2), (.76, 2.84, 2.32, 2.82)):
                f.luce(x0, y0, x1, y1, 200)
                for k in range(10):                                                 # si vede l'androne con la luce in fondo
                    q = k / 9
                    f.r(x0, y0 + (y1 - y0) * k / 10, x1, y0 + (y1 - y0) * (k + 1) / 10 + .01, (int(96 + 62 * q), int(88 + 54 * q), int(70 + 40 * q)))
                f.d.line((f.x(x0 + (x1 - x0) * .7), f.y(y1), f.x(x0 + .02), f.y(y0 + (y1 - y0) * .6)), fill=(196, 196, 186), width=3)
            for x in (1.74, 1.92):
                f.r(x, 1.0, x + .035, 1.45, (226, 216, 180))
            f.r(3.14, 1.2, 3.36, 1.72, (196, 196, 190))                             # citofono e targhette
            for k in range(6):
                f.r(3.17, 1.25 + k * .075, 3.24, 1.29 + k * .075, (60, 60, 60))
                f.r(3.26, 1.25 + k * .075, 3.33, 1.29 + k * .075, (244, 240, 226))
            f.r(.18, 1.95, .42, 2.19, (238, 238, 232))                              # numero civico
            f.scritta(.30, 2.07, "17" if i == 11 else "42", .17, (30, 60, 130), .2)
        elif i == 13:                                                               # studio al piano terra: finestra con la grata
            f.r(.9, 1.2, 2.7, 2.75, (226, 222, 212))
            vetro(f, 1.0, 1.3, 2.6, 2.65, (222, 222, 216), r, 2)
            for k in range(13):
                f.r(1.0 + k * 1.6 / 12 - .012, 1.25, 1.0 + k * 1.6 / 12 + .012, 2.7, (46, 48, 50))
            for y in (1.55, 2.4):
                f.r(.95, y, 2.65, y + .03, (46, 48, 50))
            f.r(.35, 1.5, .7, 1.75, (214, 196, 128))
            f.scritta(.525, 1.625, "STUDIO", .10, (50, 44, 30), .32)
        elif i == 15:                                                               # contatori, locandine strappate
            for x in (.5, 1.0, 1.5):
                f.r(x, .7, x + .42, 1.35, (176, 178, 176))
                f.r(x + .03, .73, x + .39, 1.32, (190, 192, 190))
                f.r(x + .32, 1.0, x + .36, 1.06, (70, 70, 70))
            for x, y, c in ((2.3, 1.2, (232, 206, 70)), (2.62, 1.32, (214, 90, 70)), (2.34, 1.75, (236, 232, 220)), (2.7, 1.86, (110, 160, 190))):
                f.r(x, y, x + .28, y + .4, c)
                for k in range(4):
                    f.r(x + .04, y + .07 + k * .07, x + .24, y + .09 + k * .07, scala(c, .5))
        im.paste(f.im, (i % 4 * LATO * K, i // 4 * LATO * K))
        luci.paste(f.luci, (i % 4 * LATO * K, i // 4 * LATO * K))
    return im.resize((LATO * 4, LATO * 4), Image.LANCZOS), luci.resize((LATO * 2, LATO * 2), Image.BOX)


# ------------------------------------------------------------------ texture dei pezzi

PZ = 512                                              # palazzo_pezzi.png: riquadri in pixel (x0, y0, x1, y1)
MURO, SOTTO, SOPRA, COPERTINA, PANNELLI = (0, 0, 256, 84), (0, 86, 256, 174), (0, 176, 256, 264), (0, 266, 256, 278), (0, 280, 256, 346)
VERANDA, VERANDA_L, CLIMA, CLIMA_L, PORTA = (258, 0, 512, 118), (258, 120, 340, 238), (344, 120, 404, 162), (408, 120, 434, 162), (438, 120, 486, 218)
BIANCO, FERRO, SCURO, DIVISORIO, VASO = (490, 120, 510, 140), (490, 144, 510, 164), (490, 168, 510, 188), (258, 242, 342, 370), (346, 222, 376, 252)
SBARRE, SESSANTA, PANNI_1, PANNI_2, VERDE_1, VERDE_2 = (0, 0, 256, 72), (0, 74, 256, 146), (258, 0, 512, 72), (258, 74, 512, 146), (0, 150, 256, 200), (258, 150, 512, 200)


def tex_pezzi():
    r = random.Random(5)
    im = Image.new("RGB", (PZ * 2, PZ * 2), (200, 198, 192))
    d = ImageDraw.Draw(im)

    def q(z, x0, y0, x1, y1, c):                       # rettangolo in frazioni del riquadro, y dall'alto
        X, Y, W, H = z[0] * 2, z[1] * 2, (z[2] - z[0]) * 2, (z[3] - z[1]) * 2
        d.rectangle((X + x0 * W, Y + y0 * H, X + x1 * W - 1, Y + y1 * H - 1), fill=c)

    def intonaco(z, c, forza=.12):
        W, H = (z[2] - z[0]) * 2, (z[3] - z[1]) * 2
        n = nuvole(512, 5, z[1] + 3)[:H, :W] * .7 + nuvole(512, 60, z[1] + 4, 2)[:H, :W] * .3
        im.paste(Image.fromarray(np.clip(np.array(c, float) * (1 - forza / 2 + forza * n)[..., None], 0, 255).astype(np.uint8)), (z[0] * 2, z[1] * 2))

    intonaco(MURO, (236, 234, 230))
    for _ in range(46):                                # colature sotto la copertina
        x, l = r.random(), r.uniform(.1, .8)
        for k in range(8):
            c = im.getpixel((min(511, int((MURO[0] + x * 256) * 2)), int((MURO[1] + 84 * l * k / 8) * 2)))
            q(MURO, x, l * k / 8, x + .004, l * (k + 1) / 8, scala(c, .93 + .008 * k))
    q(MURO, 0, .84, 1, .855, (176, 172, 164))          # dove attacca il solaio
    intonaco(SOTTO, (214, 212, 206), .18)
    for i in range(15):                                # gres del pavimento
        for j in range(6):
            q(SOPRA, i / 15 + .003, j / 6 + .008, (i + 1) / 15, (j + 1) / 6, scala((182, 134, 104), r.uniform(.9, 1.08)))
    intonaco(COPERTINA, (222, 220, 212))
    q(PANNELLI, 0, 0, 1, 1, (120, 120, 120))           # tre lastre bianche (si tingono) coi montanti
    for i in range(3):
        for k in range(8):
            q(PANNELLI, i / 3 + .012, .06 + .88 * k / 8, (i + 1) / 3 - .012, .06 + .88 * (k + 1) / 8, scala((240, 240, 240), .90 + .016 * k))
        for k in range(11):
            q(PANNELLI, i / 3 + .012 + k * .0285, .06, i / 3 + .016 + k * .0285, .94, (206, 206, 206))
    q(VERANDA, 0, 0, 1, 1, (226, 226, 222))            # alluminio e vetro
    for i in range(5):
        for y0, y1 in ((.05, .30), (.34, .95)):
            for k in range(9):
                t = k / 8
                q(VERANDA, i / 5 + .014, y0 + (y1 - y0) * k / 9, (i + 1) / 5 - .014, y0 + (y1 - y0) * (k + 1) / 9, (int(98 - 44 * t), int(116 - 48 * t), int(128 - 50 * t)))
        if i in (0, 3):                                # tendine
            for k in range(6):
                q(VERANDA, i / 5 + .014 + k * .0285, .36, i / 5 + .014 + (k + 1) * .0285, .95, scala((206, 200, 184), .78 + .14 * (k % 2)))
    q(VERANDA_L, 0, 0, 1, 1, (222, 222, 218))
    for i in range(2):
        for y0, y1 in ((.05, .30), (.34, .95)):
            q(VERANDA_L, i / 2 + .035, y0, (i + 1) / 2 - .035, y1, (78, 92, 102))
    q(CLIMA, 0, 0, 1, 1, (232, 232, 226))
    X, Y = CLIMA[0] * 2, CLIMA[1] * 2
    d.ellipse((X + 10, Y + 8, X + 78, Y + 76), fill=(70, 72, 74), outline=(190, 190, 186), width=3)
    for k in range(6):
        d.ellipse((X + 14 + k * 5, Y + 12 + k * 5, X + 74 - k * 5, Y + 72 - k * 5), outline=(168, 168, 164))
    for k in range(9):
        q(CLIMA, .72, .14 + k * .08, .94, .16 + k * .08, (160, 160, 156))
    q(CLIMA, .72, .02, .94, .08, (90, 120, 170))
    q(CLIMA_L, 0, 0, 1, 1, (216, 216, 210))
    for k in range(10):
        q(CLIMA_L, .15, .1 + k * .08, .85, .12 + k * .08, (150, 150, 146))
    q(PORTA, 0, 0, 1, 1, (120, 128, 132))
    q(PORTA, .08, .04, .92, 1, (146, 152, 154))
    q(PORTA, .74, .5, .86, .54, (50, 50, 50))
    for k in range(5):
        q(PORTA, .2, .12 + k * .03, .8, .135 + k * .03, (96, 100, 104))
    q(BIANCO, -.1, -.1, 1.1, 1.1, (238, 238, 234))
    q(FERRO, -.1, -.1, 1.1, 1.1, (126, 126, 124))
    q(SCURO, -.1, -.1, 1.1, 1.1, (58, 56, 54))
    q(DIVISORIO, 0, 0, 1, 1, (196, 196, 192))
    for i in range(2):
        for k in range(12):
            q(DIVISORIO, i / 2 + .04, .03 + .94 * k / 12, (i + 1) / 2 - .04, .03 + .94 * (k + 1) / 12, scala((206, 190, 146), r.uniform(.94, 1.04)))
    intonaco(VASO, (190, 112, 76))
    return im.resize((PZ, PZ), Image.LANCZOS)


def tex_ritagli():
    """Ringhiere, panni stesi e verde: tutto ritagliato."""
    r = random.Random(8)
    im = Image.new("RGBA", (512, 200), (150, 150, 150, 0))
    d = ImageDraw.Draw(im)
    X0, Y0, X1, Y1 = SBARRE
    for k in range(32):
        d.rectangle((X0 + k * 8 + 3, Y0, X0 + k * 8 + 4, Y1), fill=(228, 228, 228, 255))
    for y in (Y0, Y0 + 1, Y0 + 2, Y0 + 62, Y0 + 63):
        d.line((X0, y, X1 - 1, y), fill=(238, 238, 238, 255))
    X0, Y0, X1, Y1 = SESSANTA                         # disegno anni '60: rombi fra due correnti
    for k in range(8):
        a = X0 + k * 32
        d.rectangle((a, Y0, a + 1, Y1), fill=(228, 228, 228, 255))
        d.line((a, Y0 + 8, a + 32, Y0 + 60), fill=(224, 224, 224, 255), width=2)
        d.line((a, Y0 + 60, a + 32, Y0 + 8), fill=(224, 224, 224, 255), width=2)
        d.ellipse((a + 9, Y0 + 27, a + 22, Y0 + 40), outline=(232, 232, 232, 255), width=2)
    for y in (Y0, Y0 + 7, Y0 + 60):
        d.rectangle((X0, y, X1 - 1, y + 1), fill=(238, 238, 238, 255))
    stoffe = [(238, 238, 234), (90, 130, 180), (214, 90, 80), (240, 214, 120), (120, 170, 130), (232, 190, 200), (60, 70, 100), (200, 200, 206)]
    for z, seme in ((PANNI_1, 1), (PANNI_2, 2)):
        rr, x = random.Random(seme), z[0] + 4
        d.line((z[0], z[1] + 2, z[2] - 1, z[1] + 2), fill=(230, 230, 230, 255))
        while x < z[2] - 24:
            c, genere = rr.choice(stoffe), rr.choice(("telo", "maglia", "calzoni", "telo", "asciugamano"))
            w = {"telo": 54, "maglia": 26, "calzoni": 18, "asciugamano": 22}[genere]
            w = min(w, z[2] - 4 - x)
            y, h = z[1] + 3, {"telo": 62, "maglia": 32, "calzoni": 44, "asciugamano": 38}[genere] - rr.randint(0, 6)
            pieno = (*c, 255)
            if genere == "maglia":
                d.rectangle((x + 5, y, x + w - 5, y + h), fill=pieno)
                d.rectangle((x, y, x + w, y + 10), fill=pieno)
            elif genere == "calzoni":
                d.rectangle((x, y, x + w, y + 14), fill=pieno)
                d.rectangle((x, y, x + w // 2 - 2, y + h), fill=pieno)
                d.rectangle((x + w // 2 + 2, y, x + w, y + h), fill=pieno)
            else:
                d.rectangle((x, y, x + w, y + h), fill=pieno)
                for k in range(0, w, 9):               # pieghe
                    d.line((x + k, y + 1, x + k, y + h), fill=(*scala(c, .88), 255), width=2)
                if genere == "asciugamano":
                    d.rectangle((x, y + h - 9, x + w, y + h - 6), fill=(*scala(c, .7), 255))
            x += w + rr.randint(3, 12)
    for z, fiori in ((VERDE_1, (206, 60, 70)), (VERDE_2, (214, 110, 170))):
        for _ in range(620):
            x = r.uniform(z[0] + 3, z[2] - 4)
            cima = z[1] + 6 + 16 * abs(math.sin(x * .07 + z[0])) + r.uniform(0, 10)
            y = r.uniform(cima, z[3])
            c = scala(r.choice(((74, 110, 52), (92, 128, 60), (58, 92, 46), (110, 140, 70))), r.uniform(.85, 1.1))
            d.ellipse((x - 3, y - 2.5, x + 3, y + 2.5), fill=(*c, 255))
        for _ in range(46):
            x = r.uniform(z[0] + 6, z[2] - 6)
            y = z[1] + 8 + 16 * abs(math.sin(x * .07 + z[0])) + r.uniform(2, 22)
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(*scala(fiori, r.uniform(.9, 1.15)), 255))
    return im.resize((512, 200))


def tex_tela():
    im = Image.new("RGB", (128, 128), (242, 240, 236))
    d = ImageDraw.Draw(im)
    for k in range(8):                                # sopra righe larghe, sotto righe sottili (si tingono)
        d.rectangle((k * 16, 0, k * 16 + 7, 63), fill=(150, 150, 150))
        for a in (2, 6):
            d.rectangle((k * 16 + a, 64, k * 16 + a + 1, 127), fill=(190, 190, 190))
    a = np.asarray(im, float) * (.92 + .12 * nuvole(128, 4, 9))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ forme dei pezzi (x lungo il muro, y dal pavimento del piano, z in fuori)

MAT = {
    "muro": {"name": "palazzo_muro", "tex": "props/palazzo_pezzi"},          # si tinge come il palazzo
    "pezzi": {"name": "palazzo_pezzi", "tex": "props/palazzo_pezzi"},
    "pannelli": {"name": "palazzo_pannelli", "tex": "props/palazzo_pezzi"},  # si tinge
    "ringhiera": {"name": "palazzo_ringhiera", "tex": "props/palazzo_ritagli", "cutout": True},   # si tinge
    "ritagli": {"name": "palazzo_ritagli", "tex": "props/palazzo_ritagli", "cutout": True},
    "tela": {"name": "palazzo_tela", "tex": "props/palazzo_tela"},           # si tinge
}
H = CAMPATA / 2
GIU, SU, CIMA = .02, .20, 1.20                        # sotto e sopra della soletta, cima del parapetto


def zona(z, W=PZ, A=PZ, m=.6, u0=0., u1=1.):
    a, b = z[0] + (z[2] - z[0]) * u0, z[0] + (z[2] - z[0]) * u1
    x0, x1, y0, y1 = (a + m) / W, (b - m) / W, 1 - (z[3] - m) / A, 1 - (z[1] + m) / A
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


class Modello:
    def __init__(self):
        self.p = {}

    def m(self, nome):
        return self.p.setdefault(nome, Pezzo())

    def fronte(self, mat, x0, x1, y0, y1, z, uv, verso=1, z1=None):
        """Rettangolo che guarda in fuori (verso 1) o verso il muro (-1); z1 = profondita in cima, se inclinato."""
        z1 = z if z1 is None else z1
        self.m(mat).faccia([(x0, y0, z), (x0, y1, z1), (x1, y1, z1), (x1, y0, z)], list(uv), (0, 0, verso))

    def piano(self, mat, x0, x1, y, z0, z1, uv, verso=1):
        self.m(mat).faccia([(x0, y, z1), (x0, y, z0), (x1, y, z0), (x1, y, z1)], list(uv), (0, verso, 0))

    def lato(self, mat, x, y0, y1, z0, z1, uv, verso):
        self.m(mat).faccia([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], list(uv), (verso, 0, 0))

    def scatola(self, mat, x0, x1, y0, y1, z0, z1, uv, fronte=None, sotto=False, dietro=False, lati=True):
        self.fronte(mat, x0, x1, y0, y1, z1, fronte or uv)
        self.piano(mat, x0, x1, y1, z0, z1, uv)
        if lati:
            self.lato(mat, x0, y0, y1, z0, z1, uv, -1)
            self.lato(mat, x1, y0, y1, z0, z1, uv, 1)
        if sotto:
            self.piano(mat, x0, x1, y0, z0, z1, uv, -1)
        if dietro:
            self.fronte(mat, x0, x1, y0, y1, z0, uv, -1)

    def salva(self, nome):
        mats, parti, tri = [], [], 0
        for k, p in self.p.items():
            m = {"name": MAT[k]["name"], "color": [1, 1, 1], "tex": MAT[k]["tex"]}
            if MAT[k].get("cutout"):
                m["cutout"] = True
            parti.append({"m": len(mats), "v": [round(float(c), 3) for q in p.v for c in q], "n": [round(float(c), 3) for q in p.n for c in q],
                          "uv": [round(float(c), 4) for q in p.uv for c in q], "t": p.t})
            mats.append(m)
            tri += len(p.t) // 3
        f = os.path.join(RES, "Props", "palazzo_" + nome + ".json")
        json.dump({"materials": mats, "parts": parti}, open(f, "w"), separators=(",", ":"))
        if not os.path.exists(f + ".meta"):
            open(f + ".meta", "w").write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
        print(f"palazzo_{nome}: {tri} triangoli")


def parte(z, y0, y1, alto=CIMA - GIU):                # la fetta di un riquadro fra due altezze del parapetto
    a, b = (y0 - GIU) / alto, (y1 - GIU) / alto
    return (z[0], z[3] - (z[3] - z[1]) * b, z[2], z[3] - (z[3] - z[1]) * a)


def soletta(m, davanti=True):
    m.piano("muro", -H, H, GIU, 0, PROFONDO, zona(SOTTO), -1)
    m.piano("muro", -H, H, SU, 0, PROFONDO, zona(SOPRA))
    if davanti:
        m.fronte("muro", -H, H, GIU, SU, PROFONDO, zona(parte(MURO, GIU, SU)))


def corrimano(m, y, z, mat="ringhiera", z_uv=(0, 0, 256, 3)):
    uv = zona(z_uv, 512, 200, .4)
    m.fronte(mat, -H, H, y, y + .05, z + .03, uv)
    m.piano(mat, -H, H, y + .05, z - .03, z + .03, uv)
    m.fronte(mat, -H, H, y, y + .05, z - .03, uv, -1)


def balconi():
    P = PROFONDO
    rit = lambda z, u0=0., u1=1.: zona(z, 512, 200, .5, u0, u1)
    for forma in range(1, 6):
        m, f = Modello(), Modello()                   # il modulo da una campata e il fianco che chiude la fila
        s = .05
        if forma == 1:                                # muretto pieno
            soletta(m, False)
            m.fronte("muro", -H, H, GIU, CIMA, P, zona(MURO))
            m.fronte("muro", -H, H, SU, CIMA, P - .10, zona(parte(MURO, SU, CIMA)), -1)
            m.piano("muro", -H, H, CIMA + .035, P - .13, P + .03, zona(COPERTINA))
            m.fronte("muro", -H, H, CIMA, CIMA + .035, P + .03, zona(COPERTINA))
            m.piano("muro", -H, H, CIMA, P, P + .03, zona(COPERTINA), -1)
            f.scatola("muro", -s, s, GIU, CIMA + .037, 0, P, zona(MURO, u1=.3))
        elif forma in (2, 3):                         # ringhiera a bacchette, o lastre colorate
            soletta(m)
            f.lato("muro", -s, GIU, SU, 0, P, zona(parte(MURO, GIU, SU), u1=.3), -1)
            f.lato("muro", s, GIU, SU, 0, P, zona(parte(MURO, GIU, SU), u1=.3), 1)
            mat, z, uvz = ("ringhiera", SBARRE, rit) if forma == 2 else ("pannelli", PANNELLI, lambda z, u0=0., u1=1.: zona(z, u0=u0, u1=u1))
            y0 = SU if forma == 2 else SU + .08
            for v in (1, -1):
                m.fronte(mat, -H, H, y0, CIMA, P - .06 + .008 * v, uvz(z), v)
                f.lato(mat, .008 * v, y0, CIMA, 0, P - .05, uvz(z, 0, .3333), v)
            corrimano(m, CIMA, P - .06)
            f.scatola("ringhiera", -.03, .03, CIMA, CIMA + .05, 0, P - .03, zona((0, 0, 256, 3), 512, 200, .4))
        elif forma == 4:                              # muretto basso e ringhiera anni '60
            soletta(m, False)
            mezzo = .72
            m.fronte("muro", -H, H, GIU, mezzo, P, zona(parte(MURO, GIU, mezzo)))
            m.fronte("muro", -H, H, SU, mezzo, P - .10, zona(parte(MURO, SU, mezzo)), -1)
            m.piano("muro", -H, H, mezzo, P - .10, P, zona(COPERTINA))
            f.scatola("muro", -s, s, GIU, mezzo + .002, 0, P, zona(parte(MURO, GIU, mezzo), u1=.3))
            for v in (1, -1):
                m.fronte("ringhiera", -H, H, mezzo, CIMA, P - .05 + .008 * v, rit(SESSANTA), v)
                f.lato("ringhiera", .008 * v, mezzo, CIMA, 0, P - .05, rit(SESSANTA, 0, .3333), v)
            corrimano(m, CIMA, P - .05)
            f.scatola("ringhiera", -.03, .03, CIMA, CIMA + .05, 0, P - .02, zona((0, 0, 256, 3), 512, 200, .4))
        else:                                         # fioriera di cemento che sporge
            soletta(m, False)
            e = .28
            m.fronte("muro", -H, H, GIU, .55, P, zona(parte(MURO, GIU, .55)))
            m.fronte("muro", -H, H, .55, .72, P, zona(parte(MURO, .55, .72)), z1=P + e)
            m.fronte("muro", -H, H, .72, 1.10, P + e, zona(parte(MURO, .72, 1.10)))
            m.fronte("muro", -H, H, SU, 1.10, P - .08, zona(parte(MURO, SU, 1.10)), -1)
            m.piano("muro", -H, H, 1.10, P - .08, P + e, zona(COPERTINA))
            m.piano("pezzi", -H + .1, H - .1, 1.105, P + .02, P + e - .07, zona(SCURO))
            for v in (1, -1):
                m.fronte("ritagli", -H + .08, H - .08, 1.10, 1.62, P + .12 + .01 * v, rit(VERDE_1), v)
            f.scatola("muro", -s, s, GIU, 1.102, 0, P, zona(MURO, u1=.3))
            f.scatola("muro", -s, s, .72, 1.102, P, P + e, zona(MURO, u1=.1), sotto=True)
        m.salva(f"balcone_{forma}")
        f.salva(f"fianco_{forma}")


def altri():
    P = PROFONDO
    rit = lambda z, u0=0., u1=1.: zona(z, 512, 200, .5, u0, u1)
    m = Modello()                                     # lastra fra due appartamenti
    m.scatola("pezzi", -.02, .02, SU, 2.1, 0, P - .12, zona(FERRO), dietro=False)
    for v in (1, -1):
        m.lato("pezzi", .025 * v, SU + .02, 2.08, .02, P - .14, zona(DIVISORIO), v)
    m.salva("divisorio")

    m = Modello()                                     # balcone chiuso a veranda
    A = 3.05
    m.fronte("pezzi", -H, H, CIMA, A, P - .03, zona(VERANDA))
    for v in (1, -1):
        m.lato("pezzi", (H - .01) * v, CIMA, A, 0, P - .03, zona(VERANDA_L), v)
    m.salva("veranda")

    tela = lambda riga, giri: [(0, .5 * (1 - riga) + .01), (0, .5 * (2 - riga) - .01), (giri, .5 * (2 - riga) - .01), (giri, .5 * (1 - riga) + .01)]
    for k, (riga, fuori, basso) in enumerate(((0, 1.45, 1.95), (1, 1.45, 1.95), (0, .75, 2.35)), 1):      # tende a braccio: aperte, o mezze chiuse
        m, L = Modello(), H - .12
        for v in (1, -1):
            m.fronte("tela", -L, L, basso, 2.72, fuori + .006 * v, tela(riga, 3), v, z1=.12 + .006 * v)
            m.fronte("tela", -L, L, basso - .22, basso, fuori + .006 * v, [(a, b * .4 if riga else b) for a, b in tela(riga, 3)], v)
        m.scatola("pezzi", -L - .03, L + .03, 2.68, 2.82, 0, .16, zona(BIANCO), sotto=True)
        for x in (-L + .05, L - .05):
            m.scatola("pezzi", x - .015, x + .015, basso - .02, basso + .01, .1, fuori, zona(FERRO), sotto=True)
        m.salva(f"tenda_{k}")
    m, L = Modello(), H - .12                         # tenda a caduta, davanti al balcone
    for v in (1, -1):
        m.fronte("tela", -L, L, 1.30, 2.80, P + .02 + .006 * v, tela(0, 3), v)
    m.scatola("pezzi", -L, L, 2.78, 2.86, P - .04, P + .06, zona(BIANCO), sotto=True, dietro=True)
    m.salva("tenda_4")

    for k, z in ((1, PANNI_1), (2, PANNI_2)):         # panni stesi fuori dalla ringhiera
        m = Modello()
        for v in (1, -1):
            m.fronte("ritagli", -1.45, 1.45, .28, 1.10, P + .33 + .006 * v, rit(z), v)
        for x in (-1.45, 1.45):
            m.scatola("pezzi", x - .012, x + .012, 1.08, 1.105, P, P + .36, zona(BIANCO), sotto=True)
        m.salva(f"panni_{k}")

    m = Modello()                                     # condizionatore sulle sue staffe
    m.scatola("pezzi", -.42, .42, 0, .58, .06, .38, zona(CLIMA_L), fronte=zona(CLIMA), sotto=True)
    for x in (-.3, .3):
        m.scatola("pezzi", x - .02, x + .02, -.05, 0, 0, .4, zona(FERRO), sotto=True)
    m.scatola("pezzi", .43, .46, -1.6, .25, .01, .04, zona(BIANCO))                 # il tubo che scende
    m.salva("clima")

    m, n = Modello(), 10                              # parabola sul suo braccio
    c, R = np.array((0, .55, .42)), .42
    asse = np.array((.35, .38, .86)); asse /= np.linalg.norm(asse)
    a = np.cross((0, 1, 0), asse); a /= np.linalg.norm(a); b = np.cross(asse, a)
    giro = [c + asse * .09 + (a * math.cos(t) + b * math.sin(t)) * R for t in np.linspace(0, 2 * math.pi, n + 1)]
    for i in range(n):
        for v in (1, -1):
            m.m("pezzi").faccia([c, giro[i], giro[i + 1]], zona(BIANCO)[:3], asse * v)
    m.scatola("pezzi", -.02, .02, .3, .34, 0, .42, zona(FERRO), sotto=True)
    m.scatola("pezzi", -.02, .02, .3, .55, .38, .42, zona(FERRO), dietro=True)
    t = c + asse * .42
    m.scatola("pezzi", t[0] - .04, t[0] + .04, t[1] - .04, t[1] + .04, t[2] - .06, t[2] + .02, zona(BIANCO), sotto=True, dietro=True)
    m.salva("parabola")

    for k, z in ((1, VERDE_1), (2, VERDE_2)):         # vasi sul balcone, dietro la ringhiera
        m, r = Modello(), random.Random(k)
        for x in ((-1.1, -.75, .2, .9) if k == 1 else (-.5, -.1, 1.2)):
            q = r.uniform(.12, .17)
            m.scatola("pezzi", x - q, x + q, SU, SU + .30, P - .5, P - .5 + 2 * q, zona(VASO), dietro=True)
            u = r.uniform(0, .75)
            for v in (1, -1):
                m.fronte("ritagli", x - .34, x + .34, SU + .26, SU + r.uniform(.8, 1.35), P - .35 + .01 * v, rit(z, u, u + .22), v)
        m.salva(f"piante_{k}")

    m = Modello()                                     # pensilina sopra il portone
    m.scatola("muro", -1.6, 1.6, 3.12, 3.30, 0, 1.5, zona(COPERTINA), sotto=True)
    m.salva("pensilina")

    m = Modello()                                     # torrino delle scale e dell'ascensore, in mezzo al tetto
    for x0, x1, y1, z0, z1 in ((-1.7, 1.7, 2.75, -2.4, 2.4), (-1.1, 1.1, 4.0, -2.3, .2)):
        m.scatola("muro", x0, x1, 0 if y1 < 3 else 2.7, y1, z0, z1, zona(MURO, u1=.6), dietro=True)
        m.scatola("muro", x0 - .15, x1 + .15, y1, y1 + .16, z0 - .15, z1 + .15, zona(COPERTINA), sotto=True, dietro=True)
    m.fronte("pezzi", -.45, .45, 0, 2.05, 2.41, zona(PORTA))
    m.fronte("pezzi", .85, 1.35, 1.3, 1.9, 2.41, zona(SCURO))
    for v in (1, -1):
        m.lato("pezzi", 1.71 * v, 1.2, 2.0, -.9, .9, zona(VERANDA_L), v)
    m.salva("torrino")

    m = Modello()                                     # antenne di mezzo condominio sullo stesso palo
    m.scatola("pezzi", -.025, .025, 0, 4.4, -.025, .025, zona(FERRO), dietro=True)
    for y, l, giro_z in ((4.2, .62, 0), (3.7, .8, 1), (3.1, .5, 0)):
        if giro_z:
            m.scatola("pezzi", -.012, .012, y, y + .025, -l, l, zona(FERRO), sotto=True)
            for q in range(7):
                z = -l + q * l / 3
                m.scatola("pezzi", -.28 + .02 * q, .28 - .02 * q, y + .025, y + .045, z - .008, z + .008, zona(FERRO), sotto=True, dietro=True)
        else:
            m.scatola("pezzi", -l, l, y, y + .025, -.012, .012, zona(FERRO), sotto=True, dietro=True)
            for q in range(6):
                x = -l + q * l / 2.5
                m.scatola("pezzi", x - .008, x + .008, y + .025, y + .045, -.24 + .02 * q, .24 - .02 * q, zona(FERRO), sotto=True)
    m.salva("antenne")


# ------------------------------------------------------------------ salvataggio

META = open(os.path.join(RES, "Textures", "facciata_r1.png.meta"), encoding="utf-8").read()


def salva(im, nome, colori=200):
    p = os.path.join(RES, "Textures", nome + ".png")
    if im.mode == "RGB" and colori:
        im = im.quantize(colori, dither=Image.Dither.FLOYDSTEINBERG)
    im.save(p, optimize=True)
    if not os.path.exists(p + ".meta"):
        righe = META.split("\n")
        righe[1] = "guid: " + uuid.uuid4().hex
        t = "\n".join(righe)
        if im.mode == "RGBA":
            t = t.replace("mipMapsPreserveCoverage: 0", "mipMapsPreserveCoverage: 1").replace("alphaIsTransparency: 0", "alphaIsTransparency: 1")
        open(p + ".meta", "w", encoding="utf-8").write(t)
    print(f"{nome}.png {im.size[0]}x{im.size[1]} {os.path.getsize(p) // 1024} KB")


if __name__ == "__main__":
    che = sys.argv[1:] or ["disegni", "pezzi"]
    if "disegni" in che:
        for t in TIPI:
            uno, luci = facciata(t)
            salva(uno, "palazzo_" + t)
        salva(luci, "palazzo_luci")                   # le finestre stanno nello stesso posto in tutti i tipi
        uno, luci = terra()
        salva(uno, "palazzo_terra")
        salva(luci, "palazzo_terra_luci")
        salva(insegne(), "palazzo_insegne")
    if "pezzi" in che:
        salva(tex_pezzi(), "props/palazzo_pezzi")
        salva(tex_ritagli(), "props/palazzo_ritagli")
        salva(tex_tela(), "props/palazzo_tela", 64)
        balconi()
        altri()
