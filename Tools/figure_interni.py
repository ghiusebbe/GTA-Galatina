#!/usr/bin/env python3
"""
Disegna le figure che stanno appese negli interni dei locali (foto della squadra, lavagne, cartelloni, flipper, juke-box...): tutto
inventato e disegnato qui, niente foto e niente marchi veri. Ogni foglio è un PNG da 256 px in Modelli/textures, e accanto
Tools/sorgenti/<luogo>/figure.json dice in che riquadro sta ogni disegno: lo legge lo script del modello per metterlo al suo posto.

    blender -b --python Tools/foto_interni.py                          prima, solo se cambiano le "fotografie"
    python3 Tools/figure_interni.py [bar nonna pasticceria masseria] [--mostra <cartella>]        (--mostra: anche una copia ingrandita da guardare)
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

RADICE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = 4                                                                  # si disegna quattro volte più grande
FONT = {"grassetto": "DejaVuSans-Bold.ttf", "stretto": "DejaVuSans-Bold.ttf", "bastoni": "DejaVuSerif-Bold.ttf", "mano": "DejaVuSerif-Bold.ttf"}


def carattere(quale, alto):
    for c in ("/usr/share/fonts/truetype/dejavu/", "C:/Windows/Fonts/"):
        p = os.path.join(c, FONT[quale])
        if os.path.exists(p):
            return ImageFont.truetype(p, int(alto))
    return ImageFont.load_default(int(alto))


class Figura:
    """un disegno: coordinate in pixel finali, y in giù."""

    def __init__(self, w, h, fondo):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * S, h * S), fondo)
        self.d = ImageDraw.Draw(self.im)
        self.r, self.rng = random.Random(w * 1000 + h), np.random.default_rng(w * 1000 + h)

    def ret(self, x0, y0, x1, y1, c, bordo=None, sp=1):
        self.d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c, outline=bordo, width=int(sp * S))

    def tondo(self, x, y, r, c, bordo=None, sp=1, ry=None):
        ry = ry or r
        self.d.ellipse([(x - r) * S, (y - ry) * S, (x + r) * S, (y + ry) * S], fill=c, outline=bordo, width=int(sp * S))

    def poli(self, pp, c):
        self.d.polygon([(x * S, y * S) for x, y in pp], fill=c)

    def riga(self, pp, c, sp=1):
        self.d.line([(x * S, y * S) for x, y in pp], fill=c, width=max(1, int(sp * S)), joint="curve")

    def arco(self, x, y, r, a0, a1, c, sp=1):
        self.d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], a0, a1, fill=c, width=max(1, int(sp * S)))

    def testo(self, t, x, y, alto, c, font="stretto", centro=True, largo=None, ombra=None):
        f = carattere(font, alto * S)
        a = self.d.textbbox((0, 0), t, font=f)
        if largo and a[2] - a[0] > largo * S:
            f = carattere(font, alto * S * largo * S / (a[2] - a[0]))
            a = self.d.textbbox((0, 0), t, font=f)
        px = x * S - (a[0] + a[2]) / 2 if centro else x * S - a[0]
        py = y * S - (a[1] + a[3]) / 2
        if ombra:
            self.d.text((px + 0.7 * S, py + 0.7 * S), t, font=f, fill=ombra)
        self.d.text((px, py), t, font=f, fill=c)

    def sfuma(self, y0, y1, c0, c1, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        for y in range(int(y0 * S), int(y1 * S)):
            k = (y - y0 * S) / max(1, (y1 - y0) * S)
            self.d.line([(x0 * S, y), (x1 * S - 1, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))


# ---- Bar Sport ----------------------------------------------------------------------------------------------------------
PELLE = ((222, 172, 134), (205, 150, 112), (190, 134, 98))
NERO, BIANCO = (26, 26, 28), (242, 240, 234)                            # i colori del Galatina: bianco e nero, con la stella


def scatto(g, nome, x0, y0, x1, y1, luce=1.0, colore=1.0, vira=None, grana=5, taglia=(0, 0, 1, 1)):
    """una "fotografia" fatta in Blender ai personaggi del gioco (Tools/foto_interni.py), con la grana e i colori della stampa."""
    p = nome if os.path.exists(nome) else os.path.join(RADICE, "Tools", "sorgenti", *(["galatina_bar", "foto", nome] if "/" not in nome else [nome.split("/")[0], "foto", nome.split("/")[1]])) + ".png"
    im = Image.open(p).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * taglia[0]), int(h * taglia[1]), int(w * taglia[2]), int(h * taglia[3])))
    lw, lh = int((x1 - x0) * S), int((y1 - y0) * S)
    k = max(lw / im.width, lh / im.height)
    im = im.resize((max(lw, round(im.width * k)), max(lh, round(im.height * k))), Image.LANCZOS)
    a, b = (im.width - lw) // 2, (im.height - lh) // 2
    im = ImageEnhance.Color(ImageEnhance.Brightness(im.crop((a, b, a + lw, b + lh))).enhance(luce)).enhance(colore)
    if vira:
        q = ImageOps.autocontrast(im.convert("L"), cutoff=1)
        im = Image.merge("RGB", [q.point(lambda v, m=m, n=n: int(n + v * (m - n) / 255)) for m, n in zip(*vira)])
    if grana:
        q = Image.fromarray(np.uint8(np.clip(g.rng.normal(128, grana, (lh // S, lw // S)), 0, 255))).resize((lw, lh), Image.BILINEAR)
        im = ImageChops.add(im, Image.merge("RGB", (q, q, q)), 1, -128)
    g.im.paste(im, (int(x0 * S), int(y0 * S)))
    g.d = ImageDraw.Draw(g.im)


def squadra(w, h):
    g = Figura(w, h, (246, 242, 230))
    scatto(g, "squadra", 3, 3, w - 3, h - 14, 1.10, 1.06)
    g.testo("GALATINA F.C.  -  PROMOZIONE 1986", w / 2, h - 7, 8.5, (52, 44, 38), largo=w * 0.90)
    return g


def vecchia(w, h):
    g = Figura(w, h, (226, 208, 172))
    scatto(g, "vecchia", 3, 3, w - 3, h - 11, vira=((240, 218, 176), (44, 28, 18)), grana=8)
    g.testo("GALATINA F.C. 1974", w / 2, h - 5.6, 7, (70, 48, 32), "bastoni", largo=w * 0.76)
    return g


def gol(w, h):
    g = Figura(w, h, (246, 242, 230))
    scatto(g, "gol", 3, 3, w - 3, h - 11, 1.10, 1.08)
    g.testo("IL GOL DEL 1986", w / 2, h - 5.6, 7.5, (52, 44, 38), largo=w * 0.70)
    return g


def partita(w, h):
    g = Figura(w, h, (0, 0, 0))
    scatto(g, "partita", 0, 0, w, h, 1.12, 1.15)
    g.ret(5, 5, 58, 15, (20, 28, 66))
    g.ret(5, 5, 9, 15, BIANCO)
    g.testo("GAL 1  LUP 1", 34, 10, 7.5, (255, 240, 130), largo=46)
    g.ret(w - 23, 5, w - 5, 15, (186, 28, 32))
    g.testo("89'", w - 14, 10, 7.5, (255, 255, 255))
    g.ret(w - 34, h - 13, w - 5, h - 5, (230, 230, 230))
    g.testo("TELE SALENTO", w - 19.5, h - 9, 5, (30, 40, 90), largo=26)
    return g


def sagra(w, h):
    g = Figura(w, h, (246, 228, 184))
    scatto(g, "sagra", 0, 0, w, h * 0.735, 1.25, 1.12, grana=3)
    g.testo("SAGRA", w / 2, h * 0.795, h * 0.110, (184, 26, 32), "bastoni", largo=w * 0.80)
    g.testo("DE LA PITTULA", w / 2, h * 0.880, h * 0.066, (34, 40, 86), largo=w * 0.88)
    g.testo("musica · vino · pizzica", w / 2, h * 0.950, h * 0.046, (90, 66, 44), largo=w * 0.86)
    return g


def calendario(w, h):
    g = Figura(w, h, (248, 245, 236))
    scatto(g, os.path.join(RADICE, "Docs", "Salento", "modelli", "punta_palascia.png"), 0, 0, w, h * 0.44, 1.12, 1.35, grana=2, taglia=(0.12, 0.08, 0.80, 0.82))
    g.ret(0, 0, w, 2.4, (120, 116, 110))
    g.testo("AGOSTO", w / 2, h * 0.505, h * 0.085, (190, 34, 38), "grassetto")
    for r in range(5):
        for c in range(7):
            n = r * 7 + c - 2
            if 0 < n < 32:
                g.testo(str(n), w * (0.10 + 0.133 * c), h * (0.605 + 0.080 * r), h * 0.054, (190, 34, 38) if c == 6 else (50, 48, 46))
    g.tondo(w * (0.10 + 0.133 * 4), h * (0.605 + 0.08 * 2), h * 0.045, None, (30, 60, 170), 0.8)
    return g


def giornale(w, h):
    g = Figura(w, h, (236, 206, 196))                                  # rosa, come i giornali di sport
    g.testo("LU SPORTIVU", w / 2, h * 0.09, h * 0.13, (30, 26, 26), "bastoni", largo=w * 0.92)
    g.riga([(2, h * 0.17), (w - 2, h * 0.17)], (40, 34, 34), 0.6)
    g.testo("RIGORE", w / 2, h * 0.25, h * 0.10, (20, 20, 20), largo=w * 0.9)
    g.testo("NEGATO!", w / 2, h * 0.35, h * 0.10, (190, 30, 34), largo=w * 0.9)
    scatto(g, "partita", w * 0.08, h * 0.43, w * 0.60, h * 0.70, vira=((232, 206, 198), (40, 32, 34)), taglia=(0.34, 0.28, 0.68, 0.66))
    for i in range(12):
        y = h * (0.44 + 0.045 * i)
        g.riga([(w * (0.65 if y < h * 0.72 else 0.08), y), (w * 0.92, y)], (120, 100, 96), 0.5)
    return g


def licenza(w, h):
    g = Figura(w, h, (240, 234, 212))
    g.ret(2, 2, w - 2, h - 2, None, (150, 120, 60), 0.8)
    g.testo("LICENZA", w / 2, h * 0.20, h * 0.15, (50, 44, 40), "bastoni", largo=w * 0.76)
    for i in range(6):
        k = 0.36 - 0.03 * (i % 3)
        g.riga([(w * (0.5 - k), h * (0.36 + 0.07 * i)), (w * (0.5 + k), h * (0.36 + 0.07 * i))], (110, 104, 98), 0.5)
    g.tondo(w * 0.74, h * 0.82, h * 0.085, (184, 40, 40))
    return g


def orologio(w, h):
    g = Figura(w, h, (150, 30, 34))
    c = w / 2
    g.tondo(c, c, c * 0.98, (176, 36, 38))
    g.tondo(c, c, c * 0.80, (246, 242, 230))
    for k in range(12):
        a = math.pi * k / 6
        g.riga([(c + c * 0.62 * math.sin(a), c - c * 0.62 * math.cos(a)), (c + c * 0.74 * math.sin(a), c - c * 0.74 * math.cos(a))], (40, 36, 36), 1.4 if k % 3 == 0 else 0.7)
    g.testo("CAFFÈ", c, c * 0.62, c * 0.24, (176, 36, 38))
    g.riga([(c, c), (c + c * 0.36 * math.sin(4.0), c - c * 0.36 * math.cos(4.0))], (24, 22, 22), 1.6)      # si è fermato alle otto e dieci
    g.riga([(c, c), (c + c * 0.60 * math.sin(1.05), c - c * 0.60 * math.cos(1.05))], (24, 22, 22), 1.1)
    g.tondo(c, c, c * 0.06, (24, 22, 22))
    return g


def stella(g, x, y, r, c):
    g.poli([(x + (r if i % 2 == 0 else r * 0.40) * math.sin(math.pi * i / 5), y - (r if i % 2 == 0 else r * 0.40) * math.cos(math.pi * i / 5)) for i in range(10)], c)


def sciarpa(w, h):
    g = Figura(w, h, BIANCO)
    for s in (0, 1):
        for i in range(3):
            x = w * (0.03 + 0.055 * i)
            g.ret(x if s == 0 else w - x - w * 0.03, 0, x + w * 0.03 if s == 0 else w - x, h, NERO)
    g.ret(w * 0.21, 0, w * 0.79, h, NERO)
    g.testo("FORZA GALATINA", w / 2, h * 0.5, h * 0.52, BIANCO, "grassetto", largo=w * 0.42)
    for s in (0.245, 0.755):
        stella(g, w * s, h * 0.52, h * 0.34, BIANCO)
    return g


def santino(w, h):
    g = Figura(w, h, (206, 166, 78))
    scatto(g, "santino", 2.5, 2.5, w - 2.5, h - 2.5, 1.15, 1.1, grana=3)
    return g


def cartello(w, h, righe, fondo, colore, bordo=None):
    g = Figura(w, h, fondo)
    if bordo:
        g.ret(1, 1, w - 1, h - 1, None, bordo, 0.9)
    for i, t in enumerate(righe):
        g.testo(t, w / 2, h * (i + 0.5 + 0.12 * (1 if i == 0 else -1 if i == len(righe) - 1 else 0)) / len(righe), h * 0.78 / len(righe), colore, "grassetto", largo=w * 0.88)
    return g


def listino(w, h):
    g = Figura(w, h, (34, 40, 38))
    for _ in range(60):
        x, y = g.r.uniform(0, w), g.r.uniform(0, h)
        g.riga([(x, y), (x + g.r.uniform(4, 16), y + g.r.uniform(-1, 1))], (42, 49, 47), 1.5)
    g.testo("BAR SPORT", w / 2, h * 0.075, h * 0.095, (246, 226, 130), "bastoni", largo=w * 0.8)
    g.riga([(6, h * 0.14), (w - 6, h * 0.14)], (226, 222, 210), 0.6)
    voci = (("Caffè", "1,00"), ("Caffè in ghiaccio", "1,30"), ("  e mandorla", "1,80"), ("Cappuccino", "1,40"), ("Pasticciotto", "1,20"), ("Rustico", "1,80"), ("Cornetto", "1,00"),
            ("Birra", "2,00"), ("Quartino", "1,50"), ("Amaro", "2,00"), ("Consiglio di Gino", "gratis"))
    for i, (a, b) in enumerate(voci):
        y = h * (0.195 + 0.072 * i)
        c = (250, 196, 150) if i == len(voci) - 1 else (232, 230, 220)
        g.testo(a, 5, y, h * 0.052, c, centro=False)
        f = carattere("stretto", h * 0.052 * S)
        lar = g.d.textlength(b, font=f) / S
        g.testo(b, w - 5 - lar, y, h * 0.052, c, centro=False)
    return g


def segnapunti(w, h):
    g = Figura(w, h, (34, 40, 38))
    g.testo("NOI", w * 0.27, h * 0.11, h * 0.13, (236, 234, 224), "mano")
    g.testo("LORO", w * 0.73, h * 0.11, h * 0.13, (236, 234, 224), "mano", largo=w * 0.40)
    g.riga([(w * 0.5, h * 0.05), (w * 0.5, h * 0.93)], (222, 220, 210), 0.8)
    g.riga([(w * 0.06, h * 0.20), (w * 0.94, h * 0.20)], (222, 220, 210), 0.8)
    for lato, n in ((0.10, 11), (0.58, 8)):                            # le stanghette, a mazzi di cinque
        for i in range(n):
            m, j = divmod(i, 5)
            x, y = w * lato + 2.4 * j, h * (0.27 + 0.17 * m)
            if j == 4:
                g.riga([(w * lato - 1, y + h * 0.10), (w * lato + 9, y + h * 0.01)], (236, 234, 224), 0.8)
            else:
                g.riga([(x, y), (x + 0.4, y + h * 0.115)], (236, 234, 224), 0.8)
    g.testo("Ntoni paga!", w * 0.5, h * 0.86, h * 0.085, (250, 190, 150), "mano", largo=w * 0.8)
    return g


def gelati(w, h):
    g = Figura(w, h, (28, 110, 176))
    g.sfuma(0, h, (40, 150, 210), (20, 78, 150))
    g.testo("GELATI", w / 2, h * 0.075, h * 0.115, (255, 240, 120), "grassetto", largo=w * 0.84, ombra=(190, 30, 60))
    colori = ((246, 226, 176), (120, 72, 44), (244, 150, 170), (150, 210, 130), (250, 200, 90), (190, 60, 70), (240, 240, 236), (246, 160, 70), (110, 60, 120))
    for i in range(9):
        c, r = i % 3, i // 3
        x, y = w * (0.19 + 0.31 * c), h * (0.29 + 0.255 * r)
        g.tondo(x, y, w * 0.135, (232, 244, 250), ry=h * 0.115)
        col = colori[i]
        if i % 3 == 0:                                                 # cono
            g.poli([(x - 4, y), (x + 4, y), (x, y + h * 0.085)], (206, 150, 80))
            g.tondo(x, y - 2, 4.6, col)
            g.tondo(x, y - 6, 3.2, tuple(min(255, k + 16) for k in col))
        elif i % 3 == 1:                                               # stecco
            g.ret(x - 1, y + 3, x + 1, y + h * 0.085, (222, 190, 130))
            g.tondo(x, y - 5, 4.2, col)
            g.ret(x - 4.2, y - 5, x + 4.2, y + 4, col)
        else:                                                          # coppetta
            g.poli([(x - 5.4, y), (x + 5.4, y), (x + 3.4, y + h * 0.07), (x - 3.4, y + h * 0.07)], (214, 50, 60))
            g.tondo(x - 2, y - 1.5, 3.5, col)
            g.tondo(x + 2.2, y - 1.8, 3.4, colori[(i + 4) % 9])
        g.tondo(x + w * 0.09, y + h * 0.085, 4.6, (250, 214, 60))
        g.testo(("1,5", "1,0", "2,0")[i % 3], x + w * 0.09, y + h * 0.085, 5.4, (180, 30, 40), largo=8)
    return g


def vetro_flipper(w, h):
    g = Figura(w, h, (30, 16, 60))
    g.sfuma(0, h, (60, 20, 96), (214, 70, 40))
    for k in range(18):                                                # raggi
        a = 2 * math.pi * k / 18
        g.poli([(w / 2, h * 0.60), (w / 2 + w * math.cos(a), h * 0.60 + w * math.sin(a)), (w / 2 + w * math.cos(a + 0.17), h * 0.60 + w * math.sin(a + 0.17))], (232, 120, 50) if k % 2 else (120, 34, 110))
    x, y = w * 0.5, h * 0.60                                           # la taranta
    for s in (-1, 1):
        for k in range(4):
            q = 0.5 + 0.35 * k
            g.riga([(x, y), (x + s * w * 0.20, y - h * 0.24 + h * 0.15 * k), (x + s * w * (0.36 - 0.02 * k), y - h * 0.08 + h * 0.16 * k * 0.9 * q)], (18, 12, 22), 1.8)
    g.tondo(x, y + h * 0.09, w * 0.125, (26, 16, 30), ry=h * 0.16)
    g.tondo(x, y - h * 0.09, w * 0.075, (26, 16, 30))
    g.tondo(x, y + h * 0.09, w * 0.05, (222, 40, 40), ry=h * 0.075)
    for s in (-1, 1):
        g.tondo(x + s * 2, y - h * 0.11, 1.0, (255, 230, 90))
    g.testo("TARANTA", w / 2, h * 0.13, h * 0.22, (255, 226, 80), "grassetto", largo=w * 0.90, ombra=(120, 16, 30))
    g.ret(w * 0.06, h * 0.87, w * 0.94, h * 0.985, (16, 12, 16))
    g.testo("PALLA 1     086 550", w / 2, h * 0.928, h * 0.085, (255, 120, 40), largo=w * 0.8)
    return g


def piano_flipper(w, h):
    g = Figura(w, h, (22, 70, 120))
    g.sfuma(0, h, (30, 100, 150), (70, 24, 96))
    g.poli([(0, h * 0.60), (w * 0.34, h * 0.86), (w * 0.34, h), (0, h)], (196, 40, 50))
    g.poli([(w * 0.90, h * 0.60), (w * 0.58, h * 0.86), (w * 0.58, h), (w * 0.90, h)], (196, 40, 50))
    for x, y, c in ((0.30, 0.24, (240, 60, 60)), (0.60, 0.20, (250, 200, 60)), (0.46, 0.37, (70, 200, 120))):      # i funghi
        g.tondo(w * x, h * y, w * 0.125, (250, 246, 236))
        g.tondo(w * x, h * y, w * 0.095, c)
        g.testo("100", w * x, h * y, w * 0.09, (255, 255, 255))
    for k in range(5):
        g.poli([(w * (0.16 + 0.14 * k), h * 0.54), (w * (0.21 + 0.14 * k), h * 0.50), (w * (0.26 + 0.14 * k), h * 0.54)], (255, 224, 90))
    for k in range(7):
        g.tondo(w * 0.46 + w * 0.20 * math.cos(math.pi * k / 6), h * 0.68 - h * 0.05 * math.sin(math.pi * k / 6), 1.3, (255, 240, 150))
    for a, b in (((0.30, 0.885), (0.43, 0.925)), ((0.62, 0.885), (0.49, 0.925))):
        g.riga([(w * a[0], h * a[1]), (w * b[0], h * b[1])], (250, 250, 244), 2.6)
    g.ret(w * 0.90, h * 0.12, w, h, (150, 110, 70))
    g.ret(w * 0.925, h * 0.86, w * 0.975, h * 0.97, (190, 190, 196))
    g.tondo(w * 0.66, h * 0.60, 1.8, (232, 236, 240))
    return g


def jukebox(w, h):
    g = Figura(w, h, (60, 30, 22))
    for k, c in enumerate(((226, 60, 44), (246, 170, 50), (250, 226, 120), (90, 190, 120), (60, 130, 200))):       # l'arco di luci
        q = 1.0 - 0.075 * k
        g.tondo(w / 2, w / 2, w / 2 * q, c)
        g.ret(w / 2 * (1 - q), w / 2, w / 2 * (1 + q), h, c)
    q = 0.62
    g.tondo(w / 2, w / 2, w / 2 * q, (34, 26, 30))
    g.ret(w / 2 * (1 - q), w / 2, w / 2 * (1 + q), h, (44, 28, 24))
    g.tondo(w / 2, w * 0.50, w * 0.21, (16, 14, 16))                   # il disco
    for r in (0.17, 0.13):
        g.tondo(w / 2, w * 0.50, w * r, None, (54, 50, 54), 0.5)
    g.tondo(w / 2, w * 0.50, w * 0.075, (214, 50, 50))
    g.tondo(w / 2, w * 0.50, w * 0.012, (240, 236, 226))
    g.ret(w * 0.20, h * 0.52, w * 0.80, h * 0.66, (246, 240, 220))     # i titoli
    for r in range(4):
        for c in range(2):
            y = h * (0.538 + 0.033 * r)
            g.riga([(w * (0.24 + 0.30 * c), y), (w * (0.44 + 0.30 * c), y)], (190, 50, 50) if r % 2 else (70, 66, 70), 0.9)
    for k in range(10):
        g.ret(w * (0.21 + 0.059 * k), h * 0.675, w * (0.255 + 0.059 * k), h * 0.70, (246, 240, 226) if k % 3 else (214, 60, 50))
    for k in range(9):                                                 # la griglia dell'altoparlante
        g.riga([(w * 0.22 + w * 0.07 * k, h * 0.74), (w * 0.22 + w * 0.07 * k, h * 0.96)], (206, 160, 76), 1.4)
    for k in range(3):
        g.riga([(w * 0.21, h * (0.77 + 0.08 * k)), (w * 0.79, h * (0.77 + 0.08 * k))], (206, 160, 76), 1.0)
    return g


def carte(w, h):
    """dieci carte da gioco, due righe da cinque: i quattro semi stilizzati e due dorsi."""
    g = Figura(w, h, (30, 90, 60))
    cw, ch = w / 5, h / 2
    oro, rosso, blu, verde = (226, 170, 50), (206, 50, 46), (60, 110, 180), (70, 130, 60)
    for i in range(10):
        x, y = cw * (i % 5), ch * (i // 5)
        g.ret(x, y, x + cw, y + ch, (246, 242, 228), (120, 108, 96), 0.4)
        if i % 5 == 4:
            g.ret(x + 1.6, y + 1.6, x + cw - 1.6, y + ch - 1.6, (40, 70, 140) if i == 4 else (170, 40, 40))
            continue
        n = (1, 2, 4, 3)[i % 4] if i < 5 else (4, 3, 1, 2)[i % 4]
        for px, py in {1: ((0.5, 0.5),), 2: ((0.5, 0.28), (0.5, 0.72)), 3: ((0.3, 0.28), (0.5, 0.52), (0.7, 0.76)), 4: ((0.3, 0.28), (0.7, 0.28), (0.3, 0.74), (0.7, 0.74))}[n]:
            px, py, k = x + cw * px, y + ch * py, 1.7 if n == 1 else 1.0
            if i % 4 == 0:
                g.tondo(px, py, 2.2 * k, oro, rosso, 0.6)
            elif i % 4 == 1:
                g.poli([(px - 2.1 * k, py - 2.4 * k), (px + 2.1 * k, py - 2.4 * k), (px, py + 0.8 * k)], rosso)
                g.ret(px - 1.3 * k, py + 0.8 * k, px + 1.3 * k, py + 2.2 * k, oro)
            elif i % 4 == 2:
                g.riga([(px, py - 3 * k), (px, py + 2.6 * k)], blu, 1.1)
                g.riga([(px - 1.6 * k, py + 1.0 * k), (px + 1.6 * k, py + 1.0 * k)], oro, 0.9)
            else:
                g.riga([(px, py - 2.8 * k), (px, py + 2.8 * k)], verde, 1.8)
    return g


def campetto(w, h):
    g = Figura(w, h, (44, 128, 62))
    c = (232, 240, 226)
    g.ret(1.5, 1.5, w - 1.5, h - 1.5, None, c, 0.8)
    g.riga([(w / 2, 1.5), (w / 2, h - 1.5)], c, 0.8)
    g.tondo(w / 2, h / 2, h * 0.17, None, c, 0.8)
    for s in (0, 1):
        x = 1.5 if s == 0 else w - 1.5 - w * 0.12
        g.ret(x, h * 0.26, x + w * 0.12, h * 0.74, None, c, 0.8)
    return g


def videogioco(w, h):
    g = Figura(w, h, (10, 12, 28))
    for i in range(3):
        for c in range(6):
            x, y, k = w * (0.16 + 0.135 * c), h * (0.18 + 0.15 * i), ((240, 90, 80), (250, 210, 80), (110, 220, 140))[i]
            g.ret(x - 1.7, y - 1.5, x + 1.7, y + 1.3, k)
            for s in (-1, 1):
                g.ret(x + s * 2.0 - 0.5, y - 0.4, x + s * 2.0 + 0.5, y + 2.0, k)
    g.poli([(w * 0.46, h * 0.88), (w * 0.54, h * 0.88), (w * 0.50, h * 0.78)], (236, 236, 240))
    g.riga([(w * 0.5, h * 0.74), (w * 0.5, h * 0.62)], (255, 255, 255), 0.9)
    g.testo("1UP 03480", w * 0.30, h * 0.065, h * 0.075, (120, 200, 250))
    return g


BAR = {
    "bar_foto": [("sagra", 100, 152, sagra), ("squadra", 156, 104, squadra), ("partita", 112, 80, partita), ("calendario", 64, 96, calendario), ("vecchia", 96, 71, vecchia), ("giornale", 44, 60, giornale), ("gol", 94, 72, gol)],
    "bar_figure": [("orologio", 56, 56, orologio), ("licenza", 40, 54, licenza), ("sciarpa", 128, 22, sciarpa), ("santino", 48, 68, santino), ("carte", 120, 60, carte),
                   ("credito", 100, 54, lambda w, h: cartello(w, h, ("OGGI NON SI FA", "CREDITO.", "DOMANI SÌ"), (246, 236, 200), (176, 34, 38), (176, 34, 38))),
                   ("bestemmie", 100, 46, lambda w, h: cartello(w, h, ("VIETATO", "BESTEMMIARE", "(anche a briscola)"), (240, 240, 236), (30, 50, 110), (30, 50, 110))),
                   ("bagno", 48, 20, lambda w, h: cartello(w, h, ("BAGNO",), (240, 236, 224), (40, 40, 44), (90, 80, 60))),
                   ("privato", 48, 20, lambda w, h: cartello(w, h, ("PRIVATO",), (240, 236, 224), (40, 40, 44), (90, 80, 60)))],
    "bar_giochi": [("listino", 88, 112, listino), ("gelati", 76, 112, gelati), ("jukebox", 66, 112, jukebox), ("vetro", 96, 72, vetro_flipper), ("piano", 60, 128, piano_flipper), ("segnapunti", 44, 62, segnapunti),
                   ("campetto", 80, 46, campetto), ("video", 52, 44, videogioco)],
}

# ---- casa di nonna Tetta ------------------------------------------------------------------------------------------------
CASA = "galatina_casa_nonna/"
SEPPIA = ((238, 218, 182), (46, 32, 22))


def stampa(nome, scritta=None, vira=None, luce=1.08, taglia=(0, 0, 1, 1), bordo=3, carta=(244, 238, 222)):
    """una foto di famiglia stampata, col margine bianco e se serve due parole a penna."""
    def f(w, h):
        g = Figura(w, h, carta)
        scatto(g, CASA + nome, bordo, bordo, w - bordo, h - (bordo if not scritta else 11), luce, 1.06, vira, 6, taglia)
        if scritta:
            g.testo(scritta, w / 2, h - 5.6, 6.6, (58, 62, 110), "mano", largo=w * 0.84)
        return g
    return f


def poster(w, h):
    g = Figura(w, h, NERO)
    scatto(g, "gol", 0, 0, w, h * 0.72, 1.15, 1.1, taglia=(0.16, 0, 0.84, 1))
    g.ret(0, h * 0.72, w, h * 0.735, BIANCO)
    g.testo("GALATINA", w / 2, h * 0.815, h * 0.115, BIANCO, "grassetto", largo=w * 0.88)
    for k in (-1, 0, 1):
        stella(g, w * (0.5 + 0.17 * k), h * 0.925, h * 0.038, BIANCO)
    return g


def maiolica(w, h):
    """rivestimento della cucina: mattonelle da 15 cm, bianche con un fiore blu e giallo."""
    n = 4
    k = w / n
    g = Figura(w, h, (236, 233, 222))
    for i in range(n):
        for j in range(int(h / k + 0.5)):
            x, y = (i + 0.5) * k, (j + 0.5) * k
            for q in range(4):
                a = math.pi / 4 + math.pi * q / 2
                g.tondo(x + k * 0.21 * math.cos(a), y + k * 0.21 * math.sin(a), k * 0.115, (52, 88, 160))
                b = math.pi * q / 2
                g.riga([(x, y), (x + k * 0.36 * math.cos(b), y + k * 0.36 * math.sin(b))], (76, 128, 84), 0.7)
            g.tondo(x, y, k * 0.10, (232, 176, 48))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    g.tondo(x + sx * k / 2, y + sy * k / 2, k * 0.10, (52, 88, 160))
            g.ret(x - k / 2, y - k / 2, x + k / 2, y + k / 2, None, (190, 184, 168), 0.5)
    return g


def tovaglia(w, h):
    g = Figura(w, h, (242, 236, 222))
    k = w / 8
    for i in range(8):
        for j in range(int(h / k + 0.5)):
            c = ((242, 236, 222), (216, 108, 98), (216, 108, 98), (178, 34, 38))[(i % 2) + 2 * (j % 2)]
            g.ret(i * k, j * k, (i + 1) * k, (j + 1) * k, c)
    return g


def coperta(w, h):
    """la coperta di Uccio: righe blu di lana."""
    g = Figura(w, h, (38, 58, 104))
    for i, (y, a, c) in enumerate(((0.08, 0.05, (222, 216, 196)), (0.17, 0.02, (222, 216, 196)), (0.42, 0.09, (150, 44, 44)), (0.55, 0.02, (222, 216, 196)), (0.80, 0.05, (222, 216, 196)), (0.90, 0.02, (150, 44, 44)))):
        g.ret(0, h * y, w, h * (y + a), c)
    for j in range(0, h, 2):
        g.riga([(0, j), (w, j)], (30, 46, 84), 0.25)
    return g


def copriletto(w, h):
    """il copriletto all'uncinetto della nonna: rosoni bianchi su fondo crema."""
    g = Figura(w, h, (216, 200, 170))
    n = 4
    k = w / n
    for i in range(n):
        for j in range(int(h / k + 0.5)):
            x, y = (i + 0.5) * k, (j + 0.5) * k
            g.tondo(x, y, k * 0.46, (244, 238, 222))
            for q in range(8):
                a = math.pi * q / 4
                g.tondo(x + k * 0.29 * math.cos(a), y + k * 0.29 * math.sin(a), k * 0.075, (206, 188, 156))
            g.tondo(x, y, k * 0.10, (206, 188, 156))
    return g


def tappeto(w, h):
    g = Figura(w, h, (120, 34, 34))
    g.ret(3, 3, w - 3, h - 3, None, (214, 178, 110), 1.2)
    g.ret(6, 6, w - 6, h - 6, None, (40, 52, 84), 1.6)
    for k in range(5):
        x = w * (0.18 + 0.16 * k)
        g.poli([(x, h * 0.28), (x + w * 0.065, h * 0.5), (x, h * 0.72), (x - w * 0.065, h * 0.5)], (214, 178, 110))
        g.poli([(x, h * 0.38), (x + w * 0.035, h * 0.5), (x, h * 0.62), (x - w * 0.035, h * 0.5)], (40, 52, 84))
    return g


def giugno(w, h):
    """il calendario della cucina: il ventinove, San Pietro e Paolo, è cerchiato."""
    g = Figura(w, h, (248, 245, 236))
    scatto(g, os.path.join(RADICE, "Docs", "Salento", "modelli", "galatina_san_biagio.png"), 0, 0, w, h * 0.42, 1.1, 1.25, grana=2, taglia=(0.05, 0.05, 0.60, 0.80))
    g.testo("GIUGNO", w / 2, h * 0.485, h * 0.085, (190, 34, 38), "grassetto")
    for r in range(5):
        for c in range(7):
            n = r * 7 + c + 1
            if n < 31:
                g.testo(str(n), w * (0.10 + 0.133 * c), h * (0.590 + 0.080 * r), h * 0.052, (190, 34, 38) if c == 6 or n == 29 else (50, 48, 46))
    g.tondo(w * 0.10, h * (0.590 + 0.32), h * 0.050, None, (186, 28, 32), 1.1)
    return g


def pendola(w, h):
    g = Figura(w, h, (92, 58, 34))
    c = w / 2
    g.tondo(c, c, c * 0.88, (240, 232, 208), (176, 138, 66), 1.4)
    for k in range(12):
        a = math.pi * k / 6
        g.riga([(c + c * 0.62 * math.sin(a), c - c * 0.62 * math.cos(a)), (c + c * 0.76 * math.sin(a), c - c * 0.76 * math.cos(a))], (40, 34, 30), 1.4 if k % 3 == 0 else 0.7)
    g.riga([(c, c), (c + c * 0.38 * math.sin(3.77), c - c * 0.38 * math.cos(3.77))], (24, 22, 22), 1.5)       # sette e dodici: l'ora in cui Uccio si fa rubare il borsone
    g.riga([(c, c), (c + c * 0.62 * math.sin(1.26), c - c * 0.62 * math.cos(1.26))], (24, 22, 22), 1.0)
    return g


def televisore(w, h):
    """il telegiornale della sera, coi colori di una volta."""
    g = Figura(w, h, (20, 24, 40))
    g.sfuma(0, h, (40, 96, 150), (16, 36, 84))
    for k in range(4):
        g.tondo(w * 0.78, h * 0.36, h * (0.27 - 0.05 * k), ((96, 160, 200), (60, 116, 170), (96, 160, 200), (46, 90, 150))[k])
    g.tondo(w * 0.36, h * 0.40, h * 0.13, PELLE[1])
    g.poli([(w * 0.17, h * 0.80), (w * 0.24, h * 0.58), (w * 0.48, h * 0.58), (w * 0.55, h * 0.80)], (40, 42, 58))
    g.poli([(w * 0.32, h * 0.58), (w * 0.40, h * 0.58), (w * 0.36, h * 0.74)], (240, 240, 236))
    g.tondo(w * 0.36, h * 0.32, h * 0.115, (40, 30, 26), ry=h * 0.07)
    g.ret(0, h * 0.78, w, h * 0.93, (196, 40, 40))
    g.testo("SCIROCCO: 41 GRADI", w / 2, h * 0.855, h * 0.11, (255, 250, 240), largo=w * 0.9)
    return g


def radio(w, h):
    g = Figura(w, h, (122, 76, 42))
    g.ret(2, 2, w - 2, h - 2, None, (74, 44, 24), 1)
    for k in range(9):
        g.riga([(w * 0.09 + w * 0.05 * k, h * 0.18), (w * 0.09 + w * 0.05 * k, h * 0.82)], (206, 178, 124), 1.1)
    g.ret(w * 0.58, h * 0.18, w * 0.93, h * 0.48, (240, 226, 176))
    for k in range(6):
        g.riga([(w * (0.62 + 0.055 * k), h * 0.24), (w * (0.62 + 0.055 * k), h * 0.36)], (90, 60, 40), 0.5)
    g.riga([(w * 0.76, h * 0.20), (w * 0.76, h * 0.46)], (196, 36, 36), 0.8)
    for x in (0.66, 0.85):
        g.tondo(w * x, h * 0.68, h * 0.12, (232, 220, 190), (74, 44, 24), 0.6)
    return g


def biglietto(w, h):
    g = Figura(w, h, (250, 236, 150))
    for i, r in enumerate(("Uccio,", "le purpette", "stannu intra.", "MANGIA!")):
        g.testo(r, w / 2, h * (0.16 + 0.225 * i), h * 0.17, (40, 48, 110) if i < 3 else (180, 30, 36), "mano", largo=w * 0.84)
    return g


def conti(w, h):
    """il quaderno dei conti della nonna."""
    g = Figura(w, h, (246, 242, 226))
    for k in range(9):
        g.riga([(0, h * (0.10 + 0.10 * k)), (w, h * (0.10 + 0.10 * k))], (170, 190, 214), 0.35)
    g.riga([(w * 0.5, 0), (w * 0.5, h)], (150, 140, 124), 0.8)
    for i, (a, b) in enumerate((("fave", "12"), ("oju", "85"), ("Gino", "-20"), ("Uccio", "500.000"))):
        g.testo(a, w * 0.05, h * (0.18 + 0.18 * i), h * 0.105, (40, 48, 110), "mano", centro=False, largo=w * 0.4)
        g.testo(b, w * 0.74, h * (0.18 + 0.18 * i), h * 0.105, (180, 30, 36) if i > 1 else (40, 48, 110), "mano", largo=w * 0.4)
    return g


def capezzale(w, h):
    """la Madonna col Bambino sopra il letto, da stampa popolare."""
    g = Figura(w, h, (150, 118, 60))
    g.sfuma(3, h - 3, (246, 214, 140), (150, 176, 206), 3, w - 3)
    x, y = w * 0.47, h * 0.42
    g.tondo(x, y, h * 0.27, (252, 232, 160))
    g.poli([(x - h * 0.42, h - 3), (x - h * 0.23, y + h * 0.10), (x, y - h * 0.24), (x + h * 0.23, y + h * 0.10), (x + h * 0.46, h - 3)], (44, 84, 156))
    g.poli([(x - h * 0.17, h - 3), (x - h * 0.12, y + h * 0.16), (x + h * 0.12, y + h * 0.16), (x + h * 0.20, h - 3)], (178, 54, 58))
    g.tondo(x, y - h * 0.02, h * 0.105, PELLE[0], ry=h * 0.13)
    bx, by = x + h * 0.23, y + h * 0.16
    g.tondo(bx, by, h * 0.12, (252, 232, 160))
    g.tondo(bx, by, h * 0.070, PELLE[0], ry=h * 0.080)
    g.poli([(bx - h * 0.09, h * 0.90), (bx - h * 0.07, by + h * 0.07), (bx + h * 0.07, by + h * 0.07), (bx + h * 0.10, h * 0.90)], (244, 238, 222))
    for k in (-1, 1):
        for q in range(3):
            g.tondo(w * 0.5 + k * w * (0.33 + 0.05 * q), h * (0.86 - 0.02 * q), h * 0.055, (230, 170, 178))
    return g


def motore(w, h):
    """manifesto inventato di una moto."""
    g = Figura(w, h, (228, 92, 40))
    g.sfuma(0, h, (246, 176, 60), (206, 56, 40))
    g.tondo(w * 0.5, h * 0.42, w * 0.36, (252, 226, 150))
    n = (28, 26, 30)
    for x in (0.25, 0.75):
        g.tondo(w * x, h * 0.58, w * 0.155, None, n, 2.2)
        g.tondo(w * x, h * 0.58, w * 0.04, n)
    g.poli([(w * 0.34, h * 0.56), (w * 0.40, h * 0.46), (w * 0.62, h * 0.46), (w * 0.60, h * 0.57), (w * 0.46, h * 0.60)], n)
    g.poli([(w * 0.40, h * 0.455), (w * 0.60, h * 0.405), (w * 0.66, h * 0.45), (w * 0.60, h * 0.48), (w * 0.42, h * 0.48)], (186, 28, 34))
    g.poli([(w * 0.16, h * 0.435), (w * 0.40, h * 0.445), (w * 0.40, h * 0.47), (w * 0.22, h * 0.465)], n)
    g.riga([(w * 0.75, h * 0.58), (w * 0.64, h * 0.38), (w * 0.57, h * 0.375)], n, 1.6)
    g.riga([(w * 0.25, h * 0.58), (w * 0.45, h * 0.57)], n, 1.6)
    g.testo("125", w / 2, h * 0.80, h * 0.16, (250, 240, 214), "grassetto", ombra=(90, 20, 20))
    g.testo("SCIROCCO", w / 2, h * 0.93, h * 0.075, (250, 240, 214), largo=w * 0.82)
    return g


NONNA = {
    "nonna_foto": [("nozze", 84, 108, stampa("nozze", vira=SEPPIA, taglia=(0.10, 0.17, 0.95, 1))), ("poster", 78, 108, poster), ("ritratto", 58, 76, stampa("ritratto", vira=SEPPIA, taglia=(0.12, 0.10, 0.88, 0.86))),
                   ("uliveto", 104, 74, stampa("uliveto", "la raccolta de lu '98", taglia=(0.06, 0, 0.98, 0.9))), ("mare", 80, 62, stampa("mare", "iu e Gino", taglia=(0.08, 0.05, 1, 0.95))),
                   ("torino", 70, 72, stampa("torino", "Turinu, primu viernu", taglia=(0.12, 0.0, 0.92, 1))), ("motore", 44, 66, motore), ("biglietto", 44, 40, biglietto)],
    "nonna_figure": [("copriletto", 64, 64, copriletto), ("tovaglia", 64, 64, tovaglia), ("coperta", 64, 64, coperta), ("maiolica", 64, 48, maiolica), ("giugno", 56, 88, giugno), ("santino", 48, 68, santino),
                     ("capezzale", 76, 56, capezzale), ("tappeto", 76, 46, tappeto), ("tv", 56, 42, televisore), ("radio", 56, 32, radio), ("pendola", 40, 40, pendola), ("conti", 48, 34, conti), ("sciarpa", 128, 22, sciarpa)],
}

# ---- Pasticceria De Paolis ----------------------------------------------------------------------------------------------
PASTI = "galatina_pasticceria/"
VERDONE, ORO, AVORIO = (30, 62, 46), (206, 166, 84), (246, 238, 216)


def cornice(g, c=ORO, m=2.5, sp=0.8):
    """filetto con gli angoli rientrati, da etichetta di inizio secolo."""
    w, h, q = g.w, g.h, 5
    g.riga([(m + q, m), (w - m - q, m), (w - m - q, m + q), (w - m, m + q), (w - m, h - m - q), (w - m - q, h - m - q), (w - m - q, h - m), (m + q, h - m), (m + q, h - m - q), (m, h - m - q), (m, m + q), (m + q, m + q), (m + q, m)], c, sp)


def fondazione(w, h):
    g = Figura(w, h, (232, 216, 182))
    scatto(g, PASTI + "fondazione", 3, 3, w - 3, h - 11, 1.0, 1.0, SEPPIA, 7)
    g.testo("1961", w / 2, h - 5.6, 7.5, (78, 54, 36), "bastoni")
    return g


def fatia(w, h):
    g = Figura(w, h, (246, 242, 230))
    scatto(g, PASTI + "fatia", 3, 3, w - 3, h - 12, 1.02, 1.10)
    g.testo("Uccio, primu giurnu de fatìa", w / 2, h - 6, 7, (58, 62, 110), "mano", largo=w * 0.90)
    return g


def premio(w, h):
    g = Figura(w, h, (246, 242, 230))
    scatto(g, PASTI + "premio", 3, 3, w - 3, h - 3, 1.25, 1.15)
    return g


def targa(w, h):
    """la targa d'oro su fondo verde sopra lo scaffale."""
    g = Figura(w, h, VERDONE)
    cornice(g)
    g.testo("Pasticceria De Paolis", w / 2, h * 0.42, h * 0.36, ORO, "bastoni", largo=w * 0.84)
    g.testo("DAL 1961", w / 2, h * 0.74, h * 0.17, AVORIO, "bastoni")
    return g


def prezzi(w, h):
    g = Figura(w, h, AVORIO)
    cornice(g, VERDONE)
    g.testo("LISTINO", w / 2, h * 0.11, h * 0.085, VERDONE, "bastoni")
    g.riga([(w * 0.2, h * 0.175), (w * 0.8, h * 0.175)], ORO, 0.8)
    voci = (("Pasticciotto", "1,20"), ("Fruttone", "1,50"), ("Bocca di dama", "1,50"), ("Cannolo", "1,80"), ("Pasta reale", "3 l'etto"), ("Torta", "20 al chilo"), ("Rustico", "1,80"), ("Caffè", "1,00"))
    for i, (a, b) in enumerate(voci):
        y = h * (0.245 + 0.084 * i)
        g.testo(a, w * 0.09, y, h * 0.048, (60, 48, 40), centro=False, largo=w * 0.50)
        lar = g.d.textlength(b, font=carattere("stretto", h * 0.048 * S)) / S
        g.testo(b, w * 0.91 - lar, y, h * 0.048, (150, 40, 40), centro=False)
    g.testo("A credito: no", w / 2, h * 0.925, h * 0.046, (150, 40, 40), "mano", largo=w * 0.7)
    return g


def diploma(w, h):
    g = Figura(w, h, AVORIO)
    cornice(g)
    g.testo("PASTICCIOTTO", w / 2, h * 0.22, h * 0.16, VERDONE, "bastoni", largo=w * 0.76)
    g.testo("D'ORO 1994", w / 2, h * 0.41, h * 0.16, (170, 120, 40), "bastoni", largo=w * 0.62)
    g.testo("a Cosimo De Paolis", w / 2, h * 0.58, h * 0.10, (60, 48, 40), "mano", largo=w * 0.70)
    for k in range(2):
        g.riga([(w * 0.14, h * (0.72 + 0.09 * k)), (w * 0.46, h * (0.72 + 0.09 * k))], (120, 112, 100), 0.5)
    g.tondo(w * 0.74, h * 0.77, h * 0.105, (184, 40, 40))
    g.tondo(w * 0.74, h * 0.77, h * 0.065, (214, 84, 70))
    return g


def cuntu(w, h):
    """il quaderno dei crediti: una pagina sola, tutta di Gino."""
    g = Figura(w, h, (246, 242, 226))
    for k in range(9):
        g.riga([(0, h * (0.10 + 0.10 * k)), (w, h * (0.10 + 0.10 * k))], (170, 190, 214), 0.35)
    g.testo("GINO", w * 0.25, h * 0.12, h * 0.14, (180, 30, 36), "mano")
    g.riga([(w * 0.5, 0), (w * 0.5, h)], (150, 140, 124), 0.8)
    for c in (0, 1):
        for i in range(4 if c == 0 else 5):
            x0, y = w * (0.05 + 0.5 * c), h * ((0.32 if c == 0 else 0.14) + 0.17 * i)
            for k in range(4):
                g.riga([(x0 + w * (0.03 + 0.045 * k), y - h * 0.055), (x0 + w * (0.02 + 0.045 * k), y + h * 0.055)], (40, 48, 110), 0.7)
            g.riga([(x0, y + h * 0.04), (x0 + w * 0.19, y - h * 0.04)], (40, 48, 110), 0.7)
            if (i + c) % 2 == 0:
                for k in range(3):
                    g.riga([(x0 + w * (0.26 + 0.045 * k), y - h * 0.055), (x0 + w * (0.25 + 0.045 * k), y + h * 0.055)], (40, 48, 110), 0.7)
    return g


def ricetta(w, h):
    g = Figura(w, h, (240, 228, 196))
    g.testo("PASTICCIOTTI", w / 2, h * 0.11, h * 0.085, (120, 40, 36), "mano", largo=w * 0.86)
    for i, r in enumerate(("farina     1 kg", "strutto    500", "zucchero 500", "uova        6", "la crema:")):
        g.testo(r, w * 0.09, h * (0.25 + 0.105 * i), h * 0.062, (56, 50, 80), "mano", centro=False, largo=w * 0.82)
    g.testo("NU TE LA DICU", w / 2, h * 0.83, h * 0.085, (180, 30, 36), "mano", largo=w * 0.88)
    g.tondo(w * 0.78, h * 0.30, h * 0.07, None, (190, 160, 110), 1.2)      # il segno del bicchiere
    return g


def cartellino(nome, prezzo):
    def f(w, h):
        g = Figura(w, h, AVORIO)
        g.ret(1, 1, w - 1, h - 1, None, VERDONE, 0.8)
        g.testo(nome, w / 2, h * 0.33, h * 0.36, VERDONE, "bastoni", largo=w * 0.86)
        g.testo("€ " + prezzo, w / 2, h * 0.73, h * 0.32, (170, 36, 36))
        return g
    return f


def sacco(nome, colore):
    """stampa sul sacco di carta."""
    def f(w, h):
        g = Figura(w, h, (214, 190, 146))
        g.ret(0, h * 0.10, w, h * 0.17, colore)
        g.ret(0, h * 0.86, w, h * 0.93, colore)
        g.testo(nome, w / 2, h * 0.31, h * 0.13, colore, "grassetto", largo=w * 0.86)
        g.tondo(w / 2, h * 0.57, w * 0.20, None, colore, 1.2)
        for k in range(5):                                             # la spiga
            for s in (-1, 1):
                g.tondo(w / 2 + s * w * 0.045, h * (0.49 + 0.035 * k), w * 0.030, colore, ry=w * 0.045)
        g.testo("KG 25", w / 2, h * 0.79, h * 0.075, colore)
        return g
    return f


def stecca(w, h):
    """stecca di sigarette di contrabbando, marca inventata."""
    g = Figura(w, h, (236, 232, 220))
    g.ret(0, 0, w, h * 0.34, (176, 30, 36))
    g.poli([(0, h * 0.34), (w, h * 0.34), (w / 2, h * 0.52)], (176, 30, 36))
    g.testo("LEVANTE", w / 2, h * 0.68, h * 0.30, (30, 34, 70), "bastoni", largo=w * 0.78)
    g.testo("200 SIGARETTE", w / 2, h * 0.90, h * 0.13, (90, 84, 76), largo=w * 0.6)
    g.tondo(w / 2, h * 0.20, h * 0.10, ORO)
    return g


def scatolone(w, h):
    """cartone con su scritto quello che non c'è dentro."""
    g = Figura(w, h, (186, 142, 92))
    for _ in range(26):
        y = g.r.uniform(0, h)
        g.riga([(0, y), (w, y)], (178, 134, 86), 0.6)
    g.ret(w * 0.44, 0, w * 0.56, h, (206, 170, 120))
    g.testo("MANDORLE", w / 2, h * 0.44, h * 0.24, (58, 40, 30), "grassetto", largo=w * 0.86)
    g.testo("FRAGILE", w / 2, h * 0.76, h * 0.15, (170, 36, 36), "grassetto", largo=w * 0.5)
    return g


def rattoppo(w, h):
    """il cartone sul vetro rotto, tenuto col nastro da pacchi."""
    g = Figura(w, h, (184, 142, 94))
    for k in range(int(w / 2)):
        g.riga([(2 * k, 0), (2 * k, h)], (174, 131, 84), 0.7)
    for pp in ([(0, 0), (w * 0.30, 0), (0, h * 0.24)], [(w, 0), (w, h * 0.24), (w * 0.70, 0)], [(0, h), (0, h * 0.76), (w * 0.30, h)], [(w, h), (w * 0.70, h), (w, h * 0.76)]):
        g.poli(pp, (150, 98, 54))
    g.ret(0, h * 0.47, w, h * 0.55, (156, 104, 58))
    g.testo("VENTO", w / 2, h * 0.32, h * 0.13, (48, 36, 30), "mano", largo=w * 0.62)
    g.testo("APERTO", w / 2, h * 0.70, h * 0.15, (150, 32, 34), "grassetto", largo=w * 0.72)
    return g


def confezione(w, h):
    """carta da pacchi della pasticceria."""
    g = Figura(w, h, AVORIO)
    for i in range(5):
        for j in range(5):
            x, y = w * (0.1 + 0.2 * i), h * (0.1 + 0.2 * j)
            if (i + j) % 2:
                g.tondo(x, y, w * 0.055, (206, 142, 70), ry=w * 0.040)
            else:
                g.testo("DP", x, y, w * 0.075, VERDONE, "bastoni")
    return g


def orologio_verde(w, h):
    g = Figura(w, h, VERDONE)
    c = w / 2
    g.tondo(c, c, c * 0.97, VERDONE, ORO, 0.9)
    g.tondo(c, c, c * 0.80, AVORIO)
    for k in range(12):
        a = math.pi * k / 6
        g.riga([(c + c * 0.60 * math.sin(a), c - c * 0.60 * math.cos(a)), (c + c * 0.73 * math.sin(a), c - c * 0.73 * math.cos(a))], (40, 36, 36), 1.4 if k % 3 == 0 else 0.7)
    g.riga([(c, c), (c + c * 0.36 * math.sin(2.88), c - c * 0.36 * math.cos(2.88))], (24, 22, 22), 1.5)       # le cinque e mezza: l'ora delle consegne
    g.riga([(c, c), (c, c + c * 0.60)], (24, 22, 22), 1.0)
    return g


PASTICCERIA = {
    "past_foto": [("fatia", 128, 96, fatia), ("fondazione", 124, 100, fondazione), ("prezzi", 84, 112, prezzi), ("premio", 84, 98, premio), ("ricetta", 52, 72, ricetta), ("cuntu", 60, 42, cuntu), ("diploma", 84, 46, diploma), ("orologio", 40, 40, orologio_verde)],
    "past_figure": [("targa", 160, 36, targa), ("farina", 44, 60, sacco("FARINA 00", (40, 70, 130))), ("zucchero", 44, 60, sacco("ZUCCHERO", (160, 40, 40))), ("rattoppo", 72, 72, rattoppo), ("scatolone", 72, 50, scatolone),
                    ("confezione", 64, 64, confezione), ("stecca", 64, 30, stecca), ("c_pasticciotti", 60, 24, cartellino("PASTICCIOTTI", "1,20")), ("c_fruttoni", 60, 24, cartellino("FRUTTONI", "1,50")),
                    ("c_dame", 60, 24, cartellino("BOCCHE DI DAMA", "1,50")), ("c_cannoli", 60, 24, cartellino("CANNOLI", "1,80")), ("c_reale", 60, 24, cartellino("PASTA REALE", "3 l'etto"))],
}
# --------------------------------------------------------------------- Masseria Li Ragni
MASS = "masseria_li_ragni/"
VINO, SABBIA = (112, 26, 38), (232, 214, 172)


def foto_mass(nome, taglia=(0, 0, 1, 1), luce=1.1, colore=1.12):
    def f(w, h):
        g = Figura(w, h, (246, 242, 230))
        scatto(g, MASS + nome, 2.5, 2.5, w - 2.5, h - 2.5, luce, colore, taglia=taglia)
        return g
    return f


def lato_ragno(g, x, y, k, c):
    """il ragno di casa: corpo a otto con le zampe piegate."""
    for s in (-1, 1):
        for a, b in ((-0.62, -1.30), (-0.20, -0.62), (0.22, 0.34), (0.60, 1.10)):
            g.riga([(x, y + k * 0.05), (x + s * k * 0.62, y + k * a), (x + s * k * 1.02, y + k * b)], c, k * 0.085)
    g.tondo(x, y - k * 0.24, k * 0.24, c)
    g.tondo(x, y + k * 0.32, k * 0.40, c, ry=k * 0.48)


def stemma(w, h):
    g = Figura(w, h, (60, 40, 30))
    c = w / 2
    g.tondo(c, c, c * 0.98, ORO)
    g.tondo(c, c, c * 0.90, VINO)
    g.tondo(c, c, c * 0.82, None, ORO, 0.7)
    lato_ragno(g, c, c * 0.96, c * 0.50, ORO)
    return g


def mappa(w, h):
    """il Salento con uno spillo su ogni festa e un filo rosso da ogni spillo alla masseria: viene fuori una ragnatela."""
    with open(os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "world.json"), encoding="utf-8") as f:
        d = json.load(f)
    g = Figura(w, h, (166, 196, 204))
    x0, x1, y1 = 17.72, 18.60, 40.47
    kx = (w - 6) / (x1 - x0)
    ky = kx / math.cos(math.radians(40.1))
    q = lambda p: (3 + (p["lon"] - x0) * kx, 5 + (y1 - p["lat"]) * ky)
    g.poli([q(p) for p in d["coastline"]], SABBIA)
    g.riga([q(p) for p in d["coastline"]], (120, 98, 66), 0.7)
    casa = q(next(p for p in d["pois"] if p["id"] == "masseria_li_ragni"))
    dove = [(t["id"], q(t)) for t in d["towns"]]
    for a, b in (("gallipoli", "ugento"), ("ugento", "tricase"), ("tricase", "otranto"), ("otranto", "sanfoca"), ("sanfoca", "lecce"), ("lecce", "copertino"), ("copertino", "nardo"), ("nardo", "gallipoli"),
                 ("casarano", "maglie"), ("maglie", "melpignano"), ("galatone", "casarano"), ("galatone", "copertino")):
        g.riga([dict(dove)[a], dict(dove)[b]], (196, 60, 52), 0.4)
    for _, b in dove:
        g.riga([casa, b], (196, 40, 40), 0.55)
    for i, (_, (x, y)) in enumerate(dove):
        g.tondo(x, y, 1.9, ((196, 30, 34), (32, 82, 160), (226, 172, 40), (40, 120, 70))[i % 4], (60, 40, 30), 0.35)
    lato_ragno(g, casa[0], casa[1], 6.5, (24, 18, 18))
    g.testo("FESTE", w * 0.80, h * 0.055, h * 0.070, VINO, "bastoni")
    g.ret(0.5, 0.5, w - 0.5, h - 0.5, None, (120, 98, 66), 1)
    return g


def tableau(w, h):
    """i tavoli degli sposi di Milano, coi nomi in salentino."""
    g = Figura(w, h, AVORIO)
    cornice(g, (150, 156, 112))
    g.testo("Giulia & Marco", w / 2, h * 0.115, h * 0.070, VINO, "mano", largo=w * 0.78)
    for i, n in enumerate(("SULE", "MARE", "IENTU", "PIZZICA", "TARANTA", "CICERI E TRIA")):
        x, y = w * (0.28 + 0.44 * (i % 2)), h * (0.235 + 0.245 * (i // 2))
        g.testo(n, x, y, h * 0.042, (92, 100, 60), "bastoni", largo=w * 0.38)
        for k in range(5):
            g.riga([(x - w * (0.13 + 0.02 * ((k + i) % 3)), y + h * (0.045 + 0.030 * k)), (x + w * (0.13 + 0.02 * ((k * 2 + i) % 3)), y + h * (0.045 + 0.030 * k))], (150, 142, 130), 0.5)
    return g


def registro(w, h):
    """il registro dei contributi per le luminarie."""
    g = Figura(w, h, (244, 238, 220))
    for c in (0, 1):
        for i in range(8):
            g.riga([(w * (0.03 + 0.5 * c), h * (0.17 + 0.10 * i)), (w * (0.47 + 0.5 * c), h * (0.17 + 0.10 * i))], (186, 196, 206), 0.35)
    g.testo("LUMINARIE", w * 0.25, h * 0.085, h * 0.10, VINO, "bastoni", largo=w * 0.36)
    for i, (a, b) in enumerate((("ferramenta", "2000"), ("pasticceria", "1000"), ("giostre", "ok"), ("bar", "500"), ("fioraio", "700"), ("macelleria", "1500"))):
        y = h * (0.225 + 0.10 * i)
        g.testo(a, w * 0.04, y, h * 0.070, (40, 48, 110), "mano", centro=False, largo=w * 0.25)
        g.testo(b, w * 0.41, y, h * 0.070, (40, 48, 110), "mano", largo=w * 0.11)
    for i in range(7):
        y = h * (0.125 + 0.10 * i)
        g.riga([(w * 0.55, y + h * 0.02), (w * (0.70 + 0.02 * (i % 3)), y + h * 0.02)], (60, 66, 120), 1.0)
        g.riga([(w * 0.86, y + h * 0.02), (w * 0.94, y + h * 0.02)], (60, 66, 120), 1.0)
    g.riga([(w * 0.5, 0), (w * 0.5, h)], (150, 140, 124), 0.9)
    return g


def slot(w, h):
    """frontale di una slot delle sue: marca e gioco inventati."""
    g = Figura(w, h, (54, 14, 60))
    g.ret(2, 2, w - 2, h * 0.24, (226, 60, 40), ORO, 1)
    g.testo("TARANTA", w / 2, h * 0.095, h * 0.085, (255, 226, 110), "bastoni", largo=w * 0.84)
    g.testo("D'ORO", w / 2, h * 0.180, h * 0.065, (255, 255, 255), "bastoni")
    g.ret(3, h * 0.27, w - 3, h * 0.60, (20, 14, 24), ORO, 1.2)
    for i in range(3):
        a, b = 6 + (w - 12) / 3 * i + 0.8, 6 + (w - 12) / 3 * (i + 1) - 0.8
        g.ret(a, h * 0.295, b, h * 0.575, (246, 242, 230))
        for j, y in enumerate((0.335, 0.435, 0.535)):
            x, y, k = (a + b) / 2, h * y, w * 0.085
            q = (i + j * 2) % 4 if j != 1 else (0, 0, 3)[i]                # due uguali e il terzo no: come sempre
            if q == 0:
                lato_ragno(g, x, y, k * 0.72, (30, 20, 24))
            elif q == 1:
                g.tondo(x, y + k * 0.1, k * 0.72, (236, 150, 40))
            elif q == 2:
                g.testo("7", x, y, k * 1.9, (200, 30, 34), "bastoni")
            else:
                for u in (-0.42, 0.42):
                    g.tondo(x + u * k, y + k * 0.35, k * 0.42, (200, 30, 44))
                g.riga([(x - 0.42 * k, y), (x, y - k * 0.8), (x + 0.42 * k, y)], (50, 120, 50), 0.6)
    g.riga([(4, h * 0.435), (w - 4, h * 0.435)], (220, 40, 40), 0.6)
    g.ret(3, h * 0.63, w - 3, h * 0.72, (84, 82, 90))
    for i, c in enumerate(((230, 50, 40), (240, 200, 50), (70, 190, 90), (60, 120, 220))):
        g.tondo(w * (0.18 + 0.21 * i), h * 0.675, w * 0.060, c, (30, 26, 30), 0.6)
    g.ret(3, h * 0.75, w - 3, h * 0.96, (96, 22, 88), ORO, 0.8)
    g.testo("GUASTA", w / 2, h * 0.855, h * 0.060, (255, 226, 110), largo=w * 0.7)
    return g


def fuochi(w, h):
    g = Figura(w, h, (176, 134, 84))
    for k in range(4):
        g.ret(0, h * k / 4, w, h * (k + 0.94) / 4, (190 - 7 * (k % 2), 148 - 7 * (k % 2), 96 - 6 * (k % 2)))
    g.testo("FUOCHI", w * 0.40, h * 0.26, h * 0.25, (150, 28, 30), "grassetto", largo=w * 0.62)
    g.testo("D'ARTIFICIO", w * 0.40, h * 0.54, h * 0.19, (150, 28, 30), "grassetto", largo=w * 0.66)
    g.testo("29 GIUGNO", w * 0.40, h * 0.81, h * 0.15, (50, 36, 28), "grassetto", largo=w * 0.5)
    c, q = (w * 0.86, h * 0.44), h * 0.25                               # rombo del pericolo
    g.poli([(c[0], c[1] - q), (c[0] + q, c[1]), (c[0], c[1] + q), (c[0] - q, c[1])], (232, 120, 30))
    for k in range(8):
        a = math.pi * k / 4
        g.riga([c, (c[0] + q * 0.42 * math.cos(a), c[1] + q * 0.42 * math.sin(a))], (30, 22, 20), 0.9)
    return g


def pannello(w, h):
    """un pannello di luminarie spento: legno bianco traforato e lampadine colorate."""
    g = Figura(w, h, (74, 60, 46))
    bianco, luci = (232, 228, 214), ((206, 40, 36), (44, 128, 66), (236, 184, 52), (44, 92, 178))
    for a in (0.5, h - 2.5):
        g.ret(0, a, w, a + 2, bianco)
    n = 2
    r = w / n / 2
    for i in range(n):
        cx = r * (2 * i + 1)
        for j in range(int(h / (2 * r) + 0.5)):
            cy = r * (2 * j + 1)
            for q, m in ((0.88, 16), (0.52, 8)):
                g.tondo(cx, cy, r * q, None, bianco, 1.7)
                for k in range(m):
                    b = 2 * math.pi * k / m
                    g.tondo(cx + r * q * math.cos(b), cy + r * q * math.sin(b), 1.35, luci[(k + i + j) % 4 if q > 0.6 else (i + j) % 4])
            for k in range(4):
                b = math.pi / 4 + math.pi * k / 2
                g.riga([(cx + r * 0.52 * math.cos(b), cy + r * 0.52 * math.sin(b)), (cx + r * 0.88 * math.cos(b), cy + r * 0.88 * math.sin(b))], bianco, 1.4)
            g.tondo(cx, cy, 2.2, luci[(i * 2 + j) % 4])
    return g


def grancassa(w, h):
    g = Figura(w, h, (40, 40, 44))
    c = w / 2
    g.tondo(c, c, c * 0.99, (150, 30, 36))
    g.tondo(c, c, c * 0.88, (238, 232, 214))
    g.testo("BANDA", c, c * 0.62, c * 0.26, VINO, "bastoni")
    g.testo("LI RAGNI", c, c * 1.52, c * 0.20, VINO, "bastoni")
    lato_ragno(g, c, c * 1.04, c * 0.24, (30, 22, 22))
    return g


def evviva(w, h):
    g = Figura(w, h, (246, 240, 228))
    g.ret(1, 1, w - 1, h - 1, None, (190, 60, 70), 0.8)
    for x in (w * 0.07, w * 0.93):
        for q in (-1, 1):
            g.tondo(x + q * h * 0.10, h * 0.42, h * 0.125, (190, 40, 56))
        g.poli([(x - h * 0.215, h * 0.48), (x + h * 0.215, h * 0.48), (x, h * 0.78)], (190, 40, 56))
    g.testo("EVVIVA GLI SPOSI", w / 2, h * 0.52, h * 0.52, VINO, "bastoni", largo=w * 0.74)
    return g


def etichetta(w, h):
    """il rosato della casa."""
    g = Figura(w, h, AVORIO)
    g.ret(0, h * 0.62, w, h * 0.80, (214, 96, 96))
    lato_ragno(g, w / 2, h * 0.32, w * 0.20, (40, 26, 26))
    g.testo("LI RAGNI", w / 2, h * 0.71, h * 0.12, AVORIO, "bastoni", largo=w * 0.8)
    g.testo("rosato", w / 2, h * 0.90, h * 0.10, VINO, "mano")
    return g


def menu_nozze(w, h):
    g = Figura(w, h, AVORIO)
    g.ret(1, 1, w - 1, h - 1, None, (150, 156, 112), 0.6)
    g.testo("MENU", w / 2, h * 0.12, h * 0.11, VINO, "bastoni")
    for k in range(9):
        g.riga([(w * (0.22 - 0.05 * (k % 2)), h * (0.24 + 0.080 * k)), (w * (0.78 + 0.05 * (k % 2)), h * (0.24 + 0.080 * k))], (150, 142, 130), 0.55)
    return g


def monitor(nome, taglia=(0, 0, 1, 1)):
    """una telecamera della masseria: le riprese si fanno dal modello (come: LEGGIMI.md della masseria)."""
    def f(w, h):
        g = Figura(w, h, (14, 18, 18))
        scatto(g, MASS + "cam_" + nome, 0, 0, w, h, 0.85, 0.35, ((206, 232, 216), (10, 18, 18)), 9, taglia)
        for k in range(int(h / 2)):
            g.riga([(0, 2 * k), (w, 2 * k)], (30, 44, 42), 0.18)
        g.testo(nome.upper(), 2.5, h - 5, 4.6, (226, 240, 226), centro=False)
        g.tondo(w - 4.5, 4.5, 1.5, (230, 40, 36))
        return g
    return f


# ---- la sala della masseria: ceramiche, tamburelli, cartellini ---------------------------------------------------------------------
SMALTO, COBALTO, RAMINA, FERRACCIA, MANGANESE = (244, 238, 220), (34, 70, 140), (52, 120, 74), (222, 158, 48), (96, 52, 44)


def olivo(g, x, y, h, foglia=(92, 128, 78)):
    """un olivo di maiolica: tronco storto e chioma a pennellate."""
    g.riga([(x - h * 0.05, y), (x + h * 0.04, y - h * 0.22), (x - h * 0.03, y - h * 0.45)], MANGANESE, h * 0.13)
    g.riga([(x + h * 0.02, y - h * 0.25), (x + h * 0.20, y - h * 0.55)], MANGANESE, h * 0.07)
    g.riga([(x, y - h * 0.32), (x - h * 0.22, y - h * 0.58)], MANGANESE, h * 0.07)
    for i in range(26):
        a, r = 2.4 * i, h * 0.085 * math.sqrt(i)
        g.tondo(x + r * math.cos(a), y - h * 0.74 + r * 0.62 * math.sin(a), h * 0.105, tuple(int(c * (0.82 + 0.12 * (i % 4))) for c in foglia), ry=h * 0.075)
    for i in range(12):
        a = 1.7 * i
        g.tondo(x + h * 0.28 * math.cos(a), y - h * 0.74 + h * 0.18 * math.sin(a * 1.3), h * 0.016, (44, 52, 60))


def maioliche(w, h):
    """pannello di mattonelle dipinte: la masseria, il sole, gli olivi e il mare in fondo."""
    g = Figura(w, h, SMALTO)
    g.sfuma(0, h * 0.52, (176, 206, 224), (240, 226, 188))
    x, y = w * 0.76, h * 0.30
    for i in range(16):
        a = math.pi * i / 8
        g.poli([(x + h * 0.13 * math.cos(a - 0.12), y + h * 0.13 * math.sin(a - 0.12)), (x + h * (0.26 if i % 2 else 0.21) * math.cos(a), y + h * (0.26 if i % 2 else 0.21) * math.sin(a)),
                (x + h * 0.13 * math.cos(a + 0.12), y + h * 0.13 * math.sin(a + 0.12))], FERRACCIA)
    g.tondo(x, y, h * 0.125, (240, 186, 66), (200, 124, 34), 0.7)
    g.ret(0, h * 0.50, w, h * 0.57, COBALTO)
    for i in range(9):
        g.riga([(w * (0.03 + 0.115 * i), h * 0.535), (w * (0.08 + 0.115 * i), h * 0.525)], (150, 182, 214), 0.6)
    g.poli([(0, h * 0.60), (w * 0.4, h * 0.55), (w, h * 0.58), (w, h), (0, h)], (206, 170, 92))
    for i in range(7):
        g.riga([(w * 0.5, h * 0.58), (w * (-0.25 + 0.25 * i), h)], (168, 112, 62), 0.7)
    a, b = w * 0.33, w * 0.60                                          # la masseria, con la torre
    g.ret(a, h * 0.40, b, h * 0.66, (250, 244, 228), MANGANESE, 0.6)
    g.ret(a - w * 0.055, h * 0.20, a + w * 0.055, h * 0.66, (232, 208, 150), MANGANESE, 0.6)
    for i in range(4):
        g.ret(a - w * 0.060 + w * 0.032 * i, h * 0.165, a - w * 0.040 + w * 0.032 * i, h * 0.21, (232, 208, 150), MANGANESE, 0.5)
    for i in range(3):
        q = a + w * (0.095 + 0.062 * i)
        g.tondo(q, h * 0.55, w * 0.019, MANGANESE)
        g.ret(q - w * 0.019, h * 0.55, q + w * 0.019, h * 0.66, MANGANESE)
    g.ret(a - w * 0.014, h * 0.30, a + w * 0.014, h * 0.37, MANGANESE)
    olivo(g, w * 0.13, h * 0.90, h * 0.56)
    olivo(g, w * 0.86, h * 0.94, h * 0.44, (112, 138, 84))
    for i in range(4):                                                 # muretto a secco
        g.tondo(w * (0.36 + 0.10 * i), h * 0.86, w * 0.05, (226, 214, 186), MANGANESE, 0.4, ry=h * 0.040)
    for x in range(1, 6):                                              # le fughe
        g.riga([(w * x / 6, 0), (w * x / 6, h)], (206, 196, 172), 0.55)
    for y in range(1, 4):
        g.riga([(0, h * y / 4), (w, h * y / 4)], (206, 196, 172), 0.55)
    g.ret(0, 0, w, h, None, COBALTO, 2.2)
    g.ret(2.6, 2.6, w - 2.6, h - 2.6, None, FERRACCIA, 0.9)
    return g


def piatto(motivo, orlo):
    def f(w, h):
        g = Figura(w, h, SMALTO)
        c = w / 2
        g.tondo(c, c, c, orlo)
        g.tondo(c, c, c * 0.93, SMALTO)
        for i in range(18):
            a = math.pi * i / 9
            g.tondo(c + c * 0.80 * math.cos(a), c + c * 0.80 * math.sin(a), c * 0.060, (COBALTO, RAMINA, FERRACCIA)[i % 3])
        g.arco(c, c, c * 0.69, 0, 360, orlo, c * 0.05)
        motivo(g, c)
        return g
    return f


def galletto(g, c):
    """il galletto dei piatti di Grottaglie."""
    p = lambda x, y: (c + c * x, c + c * y)
    for i, k in enumerate((COBALTO, RAMINA, COBALTO)):                 # la coda
        g.arco(*p(0.27, 0.02 - 0.06 * i), c * (0.20 + 0.07 * i), 180, 350, k, c * 0.075)
    g.poli([p(-0.26, -0.05), p(-0.04, 0.10), p(0.22, -0.02), p(0.16, 0.22), p(-0.04, 0.30), p(-0.24, 0.16)], COBALTO)
    g.poli([p(-0.30, -0.30), p(-0.16, -0.32), p(-0.08, 0.06), p(-0.28, 0.08)], COBALTO)
    g.tondo(*p(-0.24, -0.33), c * 0.095, COBALTO)
    g.poli([p(-0.32, -0.36), p(-0.45, -0.30), p(-0.32, -0.28)], FERRACCIA)
    for i in range(3):
        g.tondo(*p(-0.31 + 0.07 * i, -0.44 + 0.01 * i), c * 0.050, (196, 48, 40))
    g.tondo(*p(-0.30, -0.22), c * 0.042, (196, 48, 40))
    g.tondo(*p(-0.26, -0.35), c * 0.022, SMALTO)
    for x in (-0.08, 0.06):
        g.riga([p(x, 0.28), p(x - 0.03, 0.46), p(x - 0.12, 0.48)], FERRACCIA, c * 0.040)
    g.poli([p(-0.10, 0.08), p(0.14, 0.04), p(0.02, 0.20)], FERRACCIA)


def rosa_dipinta(g, c):
    for i in range(8):
        a = math.pi * i / 4
        g.tondo(c + c * 0.30 * math.cos(a), c + c * 0.30 * math.sin(a), c * 0.155, FERRACCIA if i % 2 else (196, 70, 48))
        g.riga([(c + c * 0.36 * math.cos(a + 0.39), c + c * 0.36 * math.sin(a + 0.39)), (c + c * 0.60 * math.cos(a + 0.39), c + c * 0.60 * math.sin(a + 0.39))], RAMINA, c * 0.075)
    g.tondo(c, c, c * 0.17, MANGANESE)
    g.tondo(c, c, c * 0.10, FERRACCIA)


def pesce(g, c):
    g.tondo(c * 0.92, c, c * 0.36, COBALTO, ry=c * 0.19)
    g.poli([(c * 1.20, c), (c * 1.52, c * 0.78), (c * 1.44, c), (c * 1.52, c * 1.22)], COBALTO)
    g.tondo(c * 0.72, c * 0.94, c * 0.045, SMALTO)
    for i in range(3):
        g.arco(c * (0.86 + 0.13 * i), c, c * 0.13, -60, 60, (150, 182, 214), c * 0.035)
    for s in (-1, 1):
        g.riga([(c * (0.55 + 0.11 * i), c + s * c * (0.40 + 0.05 * (i % 2))) for i in range(9)], RAMINA, c * 0.05)


def tamburello(w, h, sole=True):
    """la pelle di un tamburello, dipinta."""
    g = Figura(w, h, (96, 62, 38))
    c = w / 2
    g.tondo(c, c, c * 0.98, (232, 212, 172))
    g.tondo(c, c, c * 0.62, (238, 222, 188))
    if sole:
        for i in range(12):
            a = math.pi * i / 6
            g.poli([(c + c * 0.36 * math.cos(a - 0.2), c + c * 0.36 * math.sin(a - 0.2)), (c + c * 0.72 * math.cos(a), c + c * 0.72 * math.sin(a)), (c + c * 0.36 * math.cos(a + 0.2), c + c * 0.36 * math.sin(a + 0.2))],
                   (200, 74, 40) if i % 2 else FERRACCIA)
        g.tondo(c, c, c * 0.36, FERRACCIA, (170, 70, 36), 0.7)
        for s in (-1, 1):
            g.tondo(c + s * c * 0.12, c * 0.95, c * 0.035, MANGANESE)
        g.arco(c, c * 1.02, c * 0.15, 20, 160, MANGANESE, c * 0.04)
    else:
        lato_ragno(g, c, c, c * 0.42, (120, 26, 30))
        g.arco(c, c, c * 0.84, 0, 360, (150, 34, 36), c * 0.06)
    return g


def tavolo_nome(nome):
    def f(w, h):
        g = Figura(w, h, AVORIO)
        g.ret(0.8, 0.8, w - 0.8, h - 0.8, None, (150, 156, 112), 0.5)
        g.testo(nome, w / 2, h * 0.52, h * 0.50, VINO, "bastoni", largo=w * 0.84)
        return g
    return f


def iniziali(w, h):
    """G & M, gli sposi del cartello."""
    g = Figura(w, h, AVORIO)
    g.tondo(w / 2, h / 2, w * 0.46, None, FERRACCIA, 0.8)
    for i in range(10):
        a = math.pi * (0.15 + 0.7 * i / 9)
        for s in (-1, 1):
            g.tondo(w / 2 + w * 0.39 * math.cos(a), h / 2 + s * h * 0.39 * math.sin(a), w * 0.035, (120, 146, 96), ry=w * 0.022)
    g.testo("G & M", w / 2, h * 0.50, h * 0.22, VINO, "mano", largo=w * 0.60)
    return g


def tamburello_ragno(w, h):
    return tamburello(w, h, False)


MASSERIA = {
    "mass_foto": [("mappa", 116, 148, mappa), ("festa", 124, 88, foto_mass("festa")), ("sposi", 66, 88, foto_mass("sposi", luce=1.0)), ("tableau", 74, 104, tableau), ("erede", 92, 74, foto_mass("erede", (0.12, 0.10, 0.88, 1))),
                  ("registro", 62, 42, registro), ("menu", 28, 40, menu_nozze), ("etichetta", 28, 34, etichetta)],
    "mass_figure": [("slot", 62, 124, slot), ("pannello", 96, 96, pannello), ("evviva", 180, 30, evviva), ("stemma", 72, 72, stemma), ("fuochi", 78, 46, fuochi), ("grancassa", 56, 56, grancassa),
                    ("cam_cortile", 58, 44, monitor("cortile")), ("cam_cancello", 58, 44, monitor("cancello")), ("cam_salone", 58, 44, monitor("salone")), ("cam_cantina", 58, 44, monitor("cantina"))],
    "mass_sala": [("maioliche", 150, 100, maioliche), ("gallo", 60, 60, piatto(galletto, COBALTO)), ("fiore", 46, 46, piatto(rosa_dipinta, RAMINA)), ("pesce", 46, 46, piatto(pesce, FERRACCIA)),
                  ("tamburo_sole", 56, 56, tamburello), ("tamburo_ragno", 56, 56, tamburello_ragno), ("iniziali", 40, 40, iniziali)]
                 + [("tavolo_" + n.lower(), 40, 16, tavolo_nome(n)) for n in ("SULE", "MARE", "IENTU", "PIZZICA")]
                 + [("cibo_" + n.lower(), 34, 12, tavolo_nome(n)) for n in ("PITTULE", "RUSTICI", "FRISE", "TARALLI")],
}
FOGLI = {"masseria": ("masseria_li_ragni", MASSERIA), "bar": ("galatina_bar", BAR), "nonna": ("galatina_casa_nonna", NONNA), "pasticceria": ("galatina_pasticceria", PASTICCERIA)}


def riempi(nome, pezzi):
    """mette i disegni nel foglio da 256: ognuno nel primo posto libero più in alto, nell'ordine dell'elenco (prima i grandi)."""
    im, dove = Image.new("RGB", (256, 256), (120, 110, 96)), {}
    for n, w, h, f in pezzi:
        xs = {0} | {x + a for x, _, a, _ in dove.values()}
        ys = {0} | {y + b for _, y, _, b in dove.values()}
        posti = [(y, x) for y in ys for x in xs if x + w <= 256 and y + h <= 256
                 and all(x >= p + a or p >= x + w or y >= q + b or q >= y + h for p, q, a, b in dove.values())]
        if not posti:
            sys.exit(f"{nome}: non ci sta {n} ({w}x{h})")
        y, x = min(posti)
        g = f(w, h)
        im.paste(g.im.filter(ImageFilter.GaussianBlur(S * 0.18)).resize((w, h), Image.LANCZOS), (x, y))
        dove[n] = [x, y, w, h]
    print(f"{nome}: {len(dove)} disegni")
    return im, dove


def main():
    args = sys.argv[1:]
    mostra = args[args.index("--mostra") + 1] if "--mostra" in args else None
    for k in [a for a in args if a in FOGLI] or FOGLI:
        luogo, fogli = FOGLI[k]
        tutti = {}
        for nome, pezzi in fogli.items():
            im, dove = riempi(nome, pezzi)
            im.save(os.path.join(RADICE, "Modelli", "textures", nome + ".png"))
            tutti[nome] = dove
            if mostra:
                im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(mostra, nome + ".png"))
        d = os.path.join(RADICE, "Tools", "sorgenti", luogo)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "figure.json"), "w", encoding="utf-8") as f:
            json.dump(tutti, f, indent=1, ensure_ascii=False)
            f.write("\n")


if __name__ == "__main__":
    main()
