#!/usr/bin/env python3
"""
Disegna i segnali stradali italiani (forme e colori del Regolamento del Codice della strada): cartelli, scritte e simboli
sull'asfalto, lettere per le targhe delle vie e i segnali di direzione.

    python3 Tools/genera_segnali.py                    (serve Pillow)
    python3 Tools/genera_segnali.py --foglio <file>    solo un foglio col nome sotto ogni segnale, per guardarli

Scrive in Assets/Salento/Resources/Salento/:
  Textures/segnali.png        16 x 8 caselle da 128 px (la sagoma la ritaglia Segnaletica.cs)
  Textures/segnali_terra.png  8 x 4 caselle da 256 px: frecce, scritte e simboli sull'asfalto, col fondo trasparente
  Textures/segnali_scritte.png  un alfabeto per ogni colore di targa (STILI), 32 caselle da 32 px per riga
  Cartelli/paese_<id>.png     cartello di inizio centro abitato, e fine_<id>.png quello di fine, sbarrato
  segnali.json                segni:   casella, lato in metri, lati della sagoma (3, -3, 4, -4 = rombo, 8, 12 = tondo), l e h =
                                       parte della casella occupata in larghezza e in altezza (senza: tutta)
                              terra:   casella, larghezza e lunghezza in metri sull'asfalto
                              lettere, passi: le lettere dell'alfabeto e la larghezza di ognuna in pixel
Dove vanno messi lo decidono Tools/viabilita.py (paesi) e Tools/segnali_strade.py (fuori); li monta Scripts/World/Segnaletica.cs.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genera_cartelli import RES, carattere  # noqa: E402

L = 512                                       # si disegna a 512 e si rimpicciolisce a 128
ROSSO, BLU, BIANCO, NERO, GIALLO = (200, 16, 30), (0, 78, 158), (250, 250, 250), (18, 18, 18), (250, 200, 20)
MARRONE, GRIGIO, VERDE, ARANCIO = (104, 58, 28), (120, 122, 124), (0, 120, 70), (240, 120, 20)
LIMITI, ALTEZZE = (20, 30, 40, 60, 70, 80, 90, 10, 50, 110), (2.3, 2.8, 3.0, 3.5, 4.0)
COLONNE, RIGHE = 16, 8                        # caselle di segnali.png


def tela():
    im = Image.new("RGBA", (L, L), (128, 128, 128, 0))
    return im, ImageDraw.Draw(im)


def cerchio(d, r, colore, c=(256, 256)):
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=colore)


def testo(d, t, alto, colore, c=(256, 256), largo=None):
    f = carattere(alto / 0.7)
    while largo and f.getlength(t) > largo:
        alto *= 0.95
        f = carattere(alto / 0.7)
    d.text((c[0], c[1] + alto / 2), t, font=f, fill=colore, anchor="ms")


def gira(pts, gradi, c=(256, 256)):
    a = math.radians(gradi)
    return [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)) for x, y in pts]


FRECCIA = [(0, -165), (95, -55), (34, -55), (34, 165), (-34, 165), (-34, -55), (-95, -55)]


def freccia(d, gradi, colore, scala=1.0):
    d.polygon(gira([(x * scala, y * scala) for x, y in FRECCIA], gradi), fill=colore)


def curva(d, lato, colore):
    """Freccia che sale dal basso e gira: lato +1 destra, -1 sinistra."""
    s = lambda x, y: (256 + lato * x, y)
    d.polygon([s(-75, 400), s(-75, 250), s(-60, 205), s(-20, 185), s(35, 185), s(35, 130), s(135, 215), s(35, 300), s(35, 247),
               s(-8, 247), s(-15, 262), s(-15, 400)], fill=colore)


def inversione(d, colore):
    d.arc((170, 130, 330, 290), 180, 360, fill=colore, width=48)
    d.rectangle((282, 208, 330, 390), fill=colore)
    d.polygon([(124, 210), (264, 210), (194, 310)], fill=colore)


def divieto(d, sbarra=True):
    """Cerchio bianco bordato di rosso; la sbarra va messa dopo il simbolo con sbarra()."""
    cerchio(d, 250, BIANCO)
    cerchio(d, 242, ROSSO)
    cerchio(d, 190, BIANCO)


def sbarra(d, gradi=-45, larga=40):
    d.polygon(gira([(-195, -larga / 2), (195, -larga / 2), (195, larga / 2), (-195, larga / 2)], gradi + 90), fill=ROSSO)


def triangolo(d, giu=False, fondo=BIANCO):
    """Triangolo di pericolo, o rovesciato (precedenza). Fondo giallo per i segnali dei cantieri."""
    for r, col in ((1.0, fondo), (0.965, ROSSO), (0.70, fondo)):
        p = [(0, -290 * r), (251 * r, 145 * r), (-251 * r, 145 * r)]
        if giu:
            p = [(x, -y) for x, y in p]
        d.polygon([(256 + x, (200 if giu else 312) + y) for x, y in p], fill=col)


def quadro(d, colore=BLU):
    d.rounded_rectangle((4, 4, 508, 508), 36, fill=BIANCO)
    d.rounded_rectangle((16, 16, 496, 496), 28, fill=colore)


def omino(d, x, y, s, colore):
    """Pedone che cammina verso sinistra."""
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]
    cx, cy = x + 2 * s, y - 88 * s
    d.ellipse((cx - 15 * s, cy - 15 * s, cx + 15 * s, cy + 15 * s), fill=colore)
    d.polygon(P((-12, -68), (20, -70), (24, -5), (-10, -5)), fill=colore)
    d.line(P((4, -10), (-22, 35), (-44, 78)), fill=colore, width=int(17 * s), joint="curve")
    d.line(P((12, -10), (26, 35), (48, 76)), fill=colore, width=int(17 * s), joint="curve")
    d.line(P((-4, -60), (-32, -30), (-46, -8)), fill=colore, width=int(11 * s), joint="curve")
    d.line(P((16, -60), (38, -32), (44, -6)), fill=colore, width=int(11 * s), joint="curve")


def auto(d, x, y, s, colore):
    """Auto vista da dietro."""
    R = lambda a, b, c, e: (x + a * s, y + b * s, x + c * s, y + e * s)
    d.polygon([(x + a * s, y + b * s) for a, b in ((-34, -50), (34, -50), (50, 0), (-50, 0))], fill=colore)
    d.rectangle(R(-56, -4, 56, 44), fill=colore)
    d.rectangle(R(-50, 40, -28, 64), fill=colore)
    d.rectangle(R(28, 40, 50, 64), fill=colore)
    d.polygon([(x + a * s, y + b * s) for a, b in ((-26, -42), (26, -42), (34, -8), (-34, -8))], fill=BIANCO)


def camion(d, colore):
    d.rectangle((205, 190, 385, 300), fill=colore)
    d.polygon([(122, 250), (145, 212), (196, 212), (196, 300), (122, 300)], fill=colore)
    d.polygon([(136, 250), (152, 224), (176, 224), (176, 250)], fill=BIANCO)
    for x in (160, 290, 345):
        cerchio(d, 27, BIANCO, (x, 305))
        cerchio(d, 21, colore, (x, 305))


def bici(d, x, y, s, colore, sp=11):
    """Bicicletta di profilo, larga circa 200 * s."""
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]
    for cx in (-62, 62):
        r = 42 * s
        d.ellipse((x + cx * s - r, y + 20 * s - r, x + cx * s + r, y + 20 * s + r), outline=colore, width=max(1, int(sp * s)))
    for q in (P((-62, 20), (-30, -42), (38, -42), (62, 20)), P((-30, -42), (2, 20), (38, -42)), P((-62, 20), (2, 20)), P((-38, -62), (-30, -42)), P((30, -66), (38, -42)),
              P((-54, -62), (-22, -62)), P((30, -66), (58, -66))):
        d.line(q, fill=colore, width=max(1, int(sp * s)), joint="curve")


def carrozzina(d, x, y, s, colore):
    """Simbolo delle persone con disabilità."""
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]
    r = 17 * s
    d.ellipse((x - 18 * s - r, y - 104 * s - r, x - 18 * s + r, y - 104 * s + r), fill=colore)
    d.line(P((-16, -80), (-10, 0), (44, 0), (68, 64), (90, 56)), fill=colore, width=int(20 * s), joint="curve")
    d.line(P((-12, -44), (34, -44)), fill=colore, width=int(14 * s))
    d.arc((x - 74 * s, y - 36 * s, x + 50 * s, y + 88 * s), 60, 262, fill=colore, width=int(16 * s))


def treno(d, x, y, s, colore, fondo):
    """Muso di un treno."""
    R = lambda a, b, c, e: (x + a * s, y + b * s, x + c * s, y + e * s)
    d.rounded_rectangle(R(-72, -100, 72, 70), 26 * s, fill=colore)
    d.rounded_rectangle(R(-52, -76, 52, -14), 10 * s, fill=fondo)
    for a in (-44, 44):
        d.ellipse(R(a - 14, 18, a + 14, 46), fill=fondo)
    for a in (-1, 1):
        d.line([(x + a * 40 * s, y + 70 * s), (x + a * 70 * s, y + 116 * s)], fill=colore, width=int(14 * s))
    d.rectangle(R(-60, 92, 60, 104), fill=colore)


def via_curva(d, punti, colore=NERO, sp=44, punta=True):
    """Freccia che segue una linea: per le curve pericolose."""
    d.line(punti, fill=colore, width=sp, joint="curve")
    for q in punti[1:-1]:
        cerchio(d, sp / 2 - 1, colore, q)
    if punta:
        (ax, ay), (bx, by) = punti[-2:]
        a = math.degrees(math.atan2(by - ay, bx - ax)) + 90
        d.polygon([(bx + u, by + v) for u, v in gira([(0, -sp * 1.05), (sp * 1.05, sp * 0.35), (-sp * 1.05, sp * 0.35)], a, (0, 0))], fill=colore)


def liscia(p, n=8):
    """Linea morbida per i punti dati (Catmull-Rom)."""
    q = [p[0]] + list(p) + [p[-1]]
    fuori = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            fuori.append(tuple(0.5 * (2 * q[i][c] + (q[i + 1][c] - q[i - 1][c]) * t + (2 * q[i - 1][c] - 5 * q[i][c] + 4 * q[i + 1][c] - q[i + 2][c]) * t * t
                                      + (3 * q[i][c] - q[i - 1][c] - 3 * q[i + 1][c] + q[i + 2][c]) * t ** 3) for c in (0, 1)))
    return fuori + [p[-1]]


SAGOME = {"stop": 8, "precedenza": -3, "senso_unico": 4, "pedoni": 4, "fermata": 4, "diritto_precedenza": -4, "fine_precedenza": -4}


def disegni_nuovi(s):
    """I segnali oltre ai primi 32: s(nome, metri, funzione, sagoma, l, h)."""
    def peric(nome, f, fondo=BIANCO):
        s(nome, 0.85, lambda d: (triangolo(d, fondo=fondo), f(d)), 3)

    def quad(nome, f, colore=BLU, metri=0.6, **k):
        s(nome, metri, lambda d: (quadro(d, colore), f(d)), 4, **k)

    def tondo(nome, f, blu=False):
        def g(d):
            divieto(d) if not blu else (cerchio(d, 250, BIANCO), cerchio(d, 240, BLU))
            f(d)
        s(nome, 0.62, g, 12)

    def barra(d, larga=30, colore=ROSSO, da=(70, 442), a=(442, 70)):      # sbarra dei segnali di "fine"
        d.line((da, a), fill=colore, width=larga)

    def cinque_nere(d):                                                     # le righe nere sottili di "fine divieto"
        for k in range(-2, 3):
            d.line(((110 + k * 26, 402 + k * 26), (402 + k * 26, 110 + k * 26)), fill=NERO, width=11)

    # ---- pericolo
    M = lambda q: [(512 - x, y) for x, y in q]                              # a specchio
    curva_d = [(214, 410), (214, 330), (232, 285), (262, 262), (300, 250)]
    doppia = [(222, 420), (222, 370), (240, 335), (276, 316), (292, 286), (292, 236)]
    peric("incrocio", lambda d: [d.line(q, fill=NERO, width=40) for q in (((196, 258), (316, 402)), ((316, 258), (196, 402)))])
    peric("incrocio_strada", lambda d: (d.polygon([(256, 208), (292, 268), (276, 268), (276, 410), (236, 410), (236, 268), (220, 268)], fill=NERO), d.rectangle((178, 322, 334, 344), fill=NERO)))
    peric("confluenza", lambda d: (d.polygon([(246, 208), (282, 268), (266, 268), (266, 410), (226, 410), (226, 268), (210, 268)], fill=NERO), d.line(((330, 408), (250, 318)), fill=NERO, width=20)))

    def rot(d):
        for k in range(3):
            a = -90 + k * 120
            d.arc((190, 272, 322, 404), a + 20, a + 100, fill=NERO, width=24)
            b = math.radians(a + 12)
            px, py, t = 256 + 54 * math.cos(b), 338 + 54 * math.sin(b), math.radians(a + 12 - 90)
            d.polygon([(px + u * math.cos(t) - v * math.sin(t), py + u * math.sin(t) + v * math.cos(t)) for u, v in ((34, 0), (-12, -34), (-12, 34))], fill=NERO)
    peric("pericolo_rotatoria", rot)

    def semaforo(d, fondo=BIANCO):
        d.rounded_rectangle((216, 222, 296, 420), 14, fill=NERO)
        for k, c in enumerate(((230, 30, 30), (250, 180, 20), (30, 170, 70))):
            cerchio(d, 25, c, (256, 256 + k * 64))
    peric("semaforo", semaforo)
    peric("curva_destra", lambda d: via_curva(d, liscia(curva_d), sp=34))
    peric("curva_sinistra", lambda d: via_curva(d, liscia(M(curva_d)), sp=34))
    peric("curve_destra", lambda d: via_curva(d, liscia(doppia), sp=32))
    peric("curve_sinistra", lambda d: via_curva(d, liscia(M(doppia)), sp=32))

    def pendenza(sale):
        def f(d):
            d.polygon([(150, 408), (362, 408), (362 if sale else 150, 316)], fill=NERO)
            testo(d, "10%", 52, NERO, (256, 276), 130)
        return f
    peric("discesa", pendenza(False))
    peric("salita", pendenza(True))
    peric("strettoia", lambda d: [d.line([(256 + s_ * x, y) for x, y in ((64, 412), (64, 360), (30, 316), (30, 236))], fill=NERO, width=24, joint="curve") for s_ in (-1, 1)])
    su = [(0, -100), (40, -40), (16, -40), (16, 70), (-16, 70), (-16, -40), (-40, -40)]

    def doppio(d):
        d.polygon([(302 + x * 0.95, 344 + y * 0.95) for x, y in su], fill=NERO)
        d.polygon([(210 - x * 0.95, 318 - y * 0.95) for x, y in su], fill=NERO)
    peric("doppio_senso", doppio)

    def cancello(d):
        for x in range(176, 340, 32):
            d.rectangle((x, 290, x + 14, 410), fill=NERO)
        for y in (316, 376):
            d.rectangle((164, y, 348, y + 14), fill=NERO)
    peric("pl_barriere", cancello)

    def vapore(d):
        d.rectangle((176, 318, 300, 368), fill=NERO)
        d.rectangle((286, 276, 338, 368), fill=NERO)
        d.rectangle((300, 290, 326, 316), fill=BIANCO)
        d.rectangle((196, 280, 216, 320), fill=NERO)
        for x in (200, 248, 312):
            cerchio(d, 23, NERO, (x, 384))
        for k in range(4):
            cerchio(d, 11 + k * 3, NERO, (212 + k * 21, 264 - k * 6))
    peric("pl_libero", vapore)

    def zebra(d):
        omino(d, 256, 326, 0.78, NERO)
        for x in range(168, 336, 40):
            d.rectangle((x, 396, x + 22, 412), fill=NERO)
    peric("pericolo_pedoni", zebra)
    peric("pericolo_bici", lambda d: bici(d, 256, 356, 0.98, NERO))
    peric("bambini", lambda d: (omino(d, 220, 342, 0.82, NERO), omino(d, 300, 354, 0.68, NERO)))
    peric("animali", lambda d: (                                            # la mucca
        d.polygon([(178, 300), (196, 288), (322, 290), (338, 306), (340, 352), (328, 352), (326, 330), (318, 340), (318, 402), (300, 402), (298, 352), (238, 352), (236, 402), (218, 402), (214, 344), (200, 330)], fill=NERO),
        d.polygon([(200, 284), (170, 282), (146, 318), (160, 332), (188, 324), (206, 306)], fill=NERO), d.line(((168, 286), (160, 266), (170, 262)), fill=NERO, width=9)))
    peric("animali_selvatici", lambda d: (                                  # il cervo che salta
        d.polygon([(196, 292), (232, 312), (298, 330), (326, 360), (346, 410), (330, 410), (302, 372), (258, 364), (232, 384), (190, 392), (188, 378), (220, 366), (222, 344), (196, 318), (172, 312), (170, 300)], fill=NERO),
        [d.line(q, fill=NERO, width=9) for q in (((200, 296), (212, 246)), ((206, 272), (236, 252)), ((210, 256), (190, 236)))]))

    def scivola(d):
        auto(d, 256, 292, 0.95, NERO)
        for x in (206, 280):
            d.line(liscia([(x, 356), (x + 34, 374), (x - 6, 392), (x + 28, 412)]), fill=NERO, width=13, joint="curve")
    peric("sdrucciolevole", scivola)
    peric("strada_deformata", lambda d: (d.chord((168, 330, 258, 420), 180, 360, fill=NERO), d.chord((254, 330, 344, 420), 180, 360, fill=NERO), d.rectangle((152, 374, 360, 398), fill=NERO)))

    def massi(d):
        d.polygon([(154, 410), (154, 318), (192, 262), (206, 306), (232, 352), (240, 410)], fill=NERO)
        for x, y, r in ((262, 300, 15), (290, 346, 20), (268, 392, 17), (322, 394, 16)):
            d.regular_polygon((x, y, r), 6, 20, fill=NERO)
    peric("caduta_massi", massi)

    def banchina(d):
        d.polygon([(290, 410), (290, 356), (362, 410)], fill=NERO)
        d.rectangle((150, 398, 292, 410), fill=NERO)
        d.polygon(gira([(-52, -34), (22, -34), (38, -6), (56, -2), (56, 24), (-56, 24), (-56, -6)], 24, (262, 326)), fill=NERO)
        for x in (-32, 32):
            (qx, qy), = gira([(x, 28)], 24, (262, 326))
            cerchio(d, 15, NERO, (qx, qy))
    peric("banchina", banchina)
    peric("vento", lambda d: (d.line(((178, 410), (178, 268)), fill=NERO, width=13), [d.polygon([(184 + k * 44, 270 + k * 7), (224 + k * 44, 277 + k * 7), (224 + k * 44, 317 - k * 5), (184 + k * 44, 324 - k * 5)],
                                                                                                   fill=NERO if k % 2 == 0 else ROSSO) for k in range(4)]))
    peric("pericolo", lambda d: (d.polygon([(232, 214), (280, 214), (270, 352), (242, 352)], fill=NERO), cerchio(d, 25, NERO, (256, 392))))
    peric("molo", lambda d: (d.polygon([(150, 356), (246, 356), (246, 412), (150, 412)], fill=NERO), [d.line(liscia([(258 + k * 22, y + (7 if k % 2 else -7)) for k in range(5)]), fill=NERO, width=9) for y in (384, 406)],
                             d.polygon(gira([(-46, -28), (18, -28), (32, -4), (48, 0), (48, 20), (-48, 20), (-48, -4)], 34, (272, 304)), fill=NERO)))

    def scavo(d):
        d.polygon([(258, 410), (302, 352), (324, 366), (362, 410)], fill=NERO)
        cerchio(d, 17, NERO, (232, 256))
        d.line(((226, 280), (212, 332)), fill=NERO, width=28)
        d.line(((212, 332), (236, 362), (226, 408)), fill=NERO, width=17, joint="curve")
        d.line(((208, 332), (190, 368), (168, 406)), fill=NERO, width=17, joint="curve")
        d.line(((232, 288), (262, 322)), fill=NERO, width=12)
        d.line(((210, 300), (300, 372)), fill=NERO, width=9)
    peric("lavori", scavo, GIALLO)
    peric("strettoia_lavori", lambda d: [d.line([(256 + s_ * x, y) for x, y in ((64, 412), (64, 360), (30, 316), (30, 236))], fill=NERO, width=24, joint="curve") for s_ in (-1, 1)], GIALLO)

    # ---- precedenza
    def rombo(d):
        for r, c in ((252, BIANCO), (240, NERO), (232, BIANCO), (166, GIALLO)):
            d.polygon([(256, 256 - r), (256 + r, 256), (256, 256 + r), (256 - r, 256)], fill=c)
    s("diritto_precedenza", 0.8, rombo, -4)
    s("fine_precedenza", 0.8, lambda d: (rombo(d), [d.line(((178 + k * 17, 300 + k * 17), (300 + k * 17, 178 + k * 17)), fill=NERO, width=8) for k in (-2, -1, 0, 1, 2)]), -4)

    def alterni(d, giu, sale):
        for x, col, g in ((196, giu, 180), (316, sale, 0)):
            d.polygon([(x + a, 256 + b) for a, b in gira([(u * 0.72, v * 0.86) for u, v in FRECCIA], g, (0, 0))], fill=col)
    tondo("alternato_dai", lambda d: alterni(d, NERO, ROSSO))
    quad("alternato_hai", lambda d: alterni(d, ROSSO, BIANCO))

    # ---- divieto
    tondo("no_bici", lambda d: bici(d, 256, 262, 1.25, NERO))
    tondo("no_pedoni", lambda d: omino(d, 256, 270, 1.35, NERO))
    tondo("peso_35", lambda d: testo(d, "3,5 t", 110, NERO, largo=300))
    tondo("larghezza_20", lambda d: (testo(d, "2 m", 100, NERO, largo=190), d.polygon([(140, 256), (84, 222), (84, 290)], fill=NERO), d.polygon([(372, 256), (428, 222), (428, 290)], fill=NERO)))

    def tromba(d):
        d.polygon([(330, 206), (330, 306), (214, 268), (150, 268), (150, 244), (214, 244)], fill=NERO)
        d.ellipse((108, 224, 170, 288), fill=NERO)
        sbarra(d, 45)
    tondo("no_clacson", tromba)

    def via_libera(d):
        cerchio(d, 250, GRIGIO)
        cerchio(d, 238, BIANCO)
        cinque_nere(d)
    s("fine_divieti", 0.62, via_libera, 12)

    def fine_sorpasso(d):
        cerchio(d, 250, GRIGIO)
        cerchio(d, 238, BIANCO)
        auto(d, 186, 250, 1.05, GRIGIO)
        auto(d, 326, 250, 1.05, (90, 90, 92))
        cinque_nere(d)
    s("fine_sorpasso", 0.62, fine_sorpasso, 12)

    # ---- obbligo
    def bivio(sx, su_, dx):
        def f(d):
            d.rectangle((234, 250, 278, 410), fill=BIANCO)
            if su_:
                d.polygon([(256, 88), (322, 176), (278, 176), (278, 260), (234, 260), (234, 176), (190, 176)], fill=BIANCO)
            for c, segno in ((sx, -1), (dx, 1)):
                if c:
                    d.polygon([(256 + segno * x, y) for x, y in ((0, 236), (92, 236), (92, 190), (176, 260), (92, 330), (92, 284), (0, 284))], fill=BIANCO)
        return f
    tondo("obbligo_dritto_destra", bivio(0, 1, 1), True)
    tondo("obbligo_dritto_sinistra", bivio(1, 1, 0), True)
    tondo("obbligo_destra_sinistra", bivio(1, 0, 1), True)
    tondo("passa_destra", lambda d: freccia(d, 135, BIANCO), True)
    tondo("passa_sinistra", lambda d: freccia(d, 225, BIANCO), True)
    tondo("passa_entrambi", lambda d: [d.polygon([(x + a * 0.62, 268 + b * 0.62) for a, b in gira(FRECCIA, g, (0, 0))], fill=BIANCO) for x, g in ((180, 205), (332, 155))], True)
    tondo("ciclabile", lambda d: bici(d, 256, 262, 1.45, BIANCO, 13), True)
    tondo("pedonale", lambda d: omino(d, 256, 270, 1.45, BIANCO), True)
    tondo("ciclopedonale", lambda d: (omino(d, 160, 262, 0.95, BIANCO), bici(d, 338, 270, 0.92, BIANCO, 13), d.rectangle((250, 70, 262, 442), fill=BIANCO)), True)
    tondo("fine_ciclabile", lambda d: (bici(d, 256, 262, 1.45, BIANCO, 13), barra(d, 34)), True)

    # ---- indicazione
    quad("parcheggio", lambda d: testo(d, "P", 340, BIANCO))
    quad("parcheggio_disabili", lambda d: (testo(d, "P", 200, BIANCO, (150, 256)), carrozzina(d, 350, 270, 1.15, BIANCO)))
    quad("parcheggio_pagamento", lambda d: (testo(d, "P", 230, BIANCO, (150, 256)), [cerchio(d, r, c, q) for q in ((350, 190), (380, 330)) for r, c in ((64, BIANCO), (50, BLU))],
                                            testo(d, "€", 62, BIANCO, (350, 190)), testo(d, "€", 62, BIANCO, (380, 330))))
    quad("parcheggio_disco", lambda d: (testo(d, "P", 230, BIANCO, (150, 256)), d.rounded_rectangle((262, 170, 450, 350), 14, fill=BIANCO), d.pieslice((286, 210, 426, 350), 180, 360, fill=NERO),
                                        d.line(((356, 276), (392, 232)), fill=BIANCO, width=11)))
    quad("senza_uscita", lambda d: (d.rectangle((222, 170, 290, 440), fill=BIANCO), d.rectangle((120, 90, 392, 168), fill=BIANCO), d.rectangle((132, 102, 380, 156), fill=ROSSO)))
    quad("ospedale", lambda d: (testo(d, "H", 290, BIANCO)))
    quad("pronto_soccorso", lambda d: (d.rounded_rectangle((90, 90, 422, 422), 14, fill=BIANCO), d.rectangle((216, 130, 296, 382), fill=ROSSO), d.rectangle((130, 216, 382, 296), fill=ROSSO)))
    quad("attraversamento_bici", lambda d: (d.polygon([(256, 60), (470, 430), (42, 430)], fill=BIANCO), bici(d, 256, 330, 1.05, NERO), [d.rectangle((120 + k * 58, 396, 152 + k * 58, 416), fill=NERO) for k in range(5)]))
    quad("rifornimento", lambda d: (d.rounded_rectangle((150, 100, 310, 420), 16, fill=BIANCO), d.rectangle((176, 130, 284, 220), fill=BLU), d.line(((310, 180), (360, 210), (360, 350), (330, 350), (330, 280), (310, 280)), fill=BIANCO, width=18, joint="curve")))
    quad("stazione", lambda d: treno(d, 256, 250, 1.5, BIANCO, BLU))
    quad("taxi", lambda d: testo(d, "TAXI", 130, BIANCO, largo=400))

    def zona(titolo, disegno, fine):
        def f(d):
            d.rounded_rectangle((60, 4, 452, 508), 26, fill=(40, 40, 40) if titolo else BIANCO)
            d.rounded_rectangle((68, 12, 444, 500), 20, fill=BIANCO if titolo else BLU)
            disegno(d)
            if fine:
                d.polygon([(84, 470), (108, 488), (428, 42), (404, 24)], fill=ROSSO if not titolo else (60, 60, 60))
        return f

    def area30(d):
        testo(d, "ZONA", 92, NERO, (256, 88), 320)
        cerchio(d, 150, ROSSO, (256, 318))
        cerchio(d, 116, BIANCO, (256, 318))
        testo(d, "30", 120, NERO, (256, 318))

    def area_ped(d):
        omino(d, 256, 200, 1.35, BIANCO)
        testo(d, "AREA", 58, BIANCO, (256, 382), 330)
        testo(d, "PEDONALE", 58, BIANCO, (256, 456), 330)

    def residenziale(d):
        d.polygon([(290, 250), (355, 180), (420, 250), (420, 380), (290, 380)], fill=BIANCO)
        d.rectangle((336, 310, 372, 380), fill=BLU)
        omino(d, 170, 190, 0.95, BIANCO)
        omino(d, 232, 322, 0.66, BIANCO)
        auto(d, 146, 400, 0.8, BIANCO)
        d.polygon([(146 + x * 0.8, 400 + y * 0.8) for x, y in ((-26, -42), (26, -42), (34, -8), (-34, -8))], fill=BLU)
    for nome, titolo, disegno in (("zona_30", 1, area30), ("area_pedonale", 0, area_ped), ("zona_residenziale", 0, residenziale)):
        s(nome, 0.95, zona(titolo, disegno, False), 4, 0.77)
        s("fine_" + nome, 0.95, zona(titolo, disegno, True), 4, 0.77)

    def fine_ztl(d):
        d.rounded_rectangle((90, 4, 422, 508), 22, fill=NERO)
        d.rounded_rectangle((96, 10, 416, 502), 18, fill=BIANCO)
        cerchio(d, 112, GRIGIO, (256, 140))
        cerchio(d, 86, BIANCO, (256, 140))
        for k, t in enumerate(("ZONA", "TRAFFICO", "LIMITATO")):
            testo(d, t, 48, GRIGIO, (256, 310 + k * 72), 290)
        d.polygon([(112, 470), (134, 486), (400, 42), (378, 26)], fill=(60, 60, 60))
    s("fine_ztl", 0.95, fine_ztl, 4, 0.65)

    def velox(d):
        d.rounded_rectangle((4, 90, 508, 422), 26, fill=BIANCO)
        d.rounded_rectangle((16, 102, 496, 410), 20, fill=BLU)
        for k, t in enumerate(("CONTROLLO", "ELETTRONICO", "DELLA VELOCITÀ")):
            testo(d, t, 54, BIANCO, (256, 170 + k * 88), 420)
    s("velox", 1.35, velox, 4, 1, 0.65)

    def rimozione(d):
        d.rounded_rectangle((4, 128, 508, 384), 18, fill=NERO)
        d.rounded_rectangle((14, 138, 498, 374), 12, fill=BIANCO)
        d.polygon([(90, 330), (90, 268), (120, 220), (176, 220), (176, 296), (260, 296), (260, 330)], fill=NERO)
        d.line(((190, 296), (300, 190), (300, 250)), fill=NERO, width=12)
        d.polygon(gira([(-80, -4), (-46, -40), (30, -40), (62, -4), (84, 0), (84, 30), (-84, 30), (-84, 0)], 12, (370, 278)), fill=NERO)
        for x, y in ((126, 334), (226, 334), (318, 306), (424, 330)):
            cerchio(d, 20, NERO, (x, y))
    s("rimozione", 0.5, rimozione, 4, 1, 0.5)

    def lamella(verso):
        def f(d):
            d.rounded_rectangle((4, 192, 508, 320), 14, fill=BIANCO)
            d.rounded_rectangle((12, 200, 500, 312), 10, fill=BLU)
            d.polygon([(256 + verso * x, y) for x, y in ((-216, 236), (120, 236), (120, 210), (222, 256), (120, 302), (120, 276), (-216, 276))], fill=BIANCO)
            testo(d, "senso unico", 30, BLU, (256 - verso * 50, 254), 260)
        return f
    s("senso_unico_destra", 1.0, lamella(1), 4, 1, 0.25)
    s("senso_unico_sinistra", 1.0, lamella(-1), 4, 1, 0.25)

    def carraio(d):
        d.rounded_rectangle((36, 4, 476, 508), 20, fill=GRIGIO)
        d.rounded_rectangle((44, 12, 468, 500), 16, fill=BIANCO)
        testo(d, "PASSO", 60, NERO, (256, 70), 370)
        testo(d, "CARRABILE", 60, NERO, (256, 440), 370)
        for r, c in ((140, ROSSO), (110, BLU)):
            cerchio(d, r, c, (256, 256))
        d.polygon(gira([(-118, -13), (118, -13), (118, 13), (-118, 13)], 45, (256, 256)), fill=ROSSO)
    s("passo_carrabile", 0.45, carraio, 4, 0.86)

    def specchio(d):                                                        # specchio parabolico: cielo, case e la via
        cerchio(d, 250, ROSSO)
        cerchio(d, 222, BIANCO)
        cerchio(d, 212, (150, 186, 214))
        d.chord((44, 44, 468, 468), 8, 172, fill=(122, 118, 110))
        d.polygon([(52, 300), (90, 190), (190, 220), (222, 296)], fill=(214, 194, 150))
        d.polygon([(460, 300), (428, 176), (322, 222), (290, 296)], fill=(232, 222, 200))
        d.polygon([(236, 288), (276, 288), (350, 440), (162, 440)], fill=(84, 84, 88))
        d.chord((70, 60, 300, 200), 180, 300, fill=(206, 224, 238))
    s("specchio", 0.62, specchio, 12)

    def galloni(verso, n):
        def f(d):
            d.rectangle((0, 0, 512, 512), fill=NERO)
            for k in range(n):
                x = 256 + verso * ((k - (n - 1) / 2) * 512 / n - 70 / n)
                q = 210 / n + 36
                d.polygon([(x + verso * a, b) for a, b in ((-q, 20), (0, 20), (q, 256), (0, 492), (-q, 492), (0, 256))], fill=BIANCO)
        return f
    s("curva_modulo_destra", 0.6, galloni(1, 1), 4)                          # delineatori modulari di curva
    s("curva_modulo_sinistra", 0.6, galloni(-1, 1), 4)

    def tacche(n):
        def f(d):
            d.rectangle((176, 4, 336, 508), fill=BIANCO)
            for k in range(n):
                y = 400 - k * 130
                d.polygon([(184, y), (328, y - 84), (328, y - 30), (184, y + 54)], fill=ROSSO)
        return f
    for n in (1, 2, 3):
        s(f"pl_tacche_{n}", 1.1, tacche(n), 4, 0.31)

    def fasce(d):
        d.rectangle((0, 192, 512, 320), fill=BIANCO)
        for k in range(-1, 6):
            d.polygon([(k * 104, 320), (k * 104 + 52, 320), (k * 104 + 122, 192), (k * 104 + 70, 192)], fill=ROSSO)
    s("barriera", 1.6, fasce, 4, 1, 0.25)

    def ostacolo(d):                                                        # testa delle isole spartitraffico
        d.rectangle((156, 4, 356, 508), fill=GIALLO)
        for k in range(-1, 6):
            for lato in (-1, 1):
                d.polygon([(256, 40 + k * 110), (256 + lato * 100, 100 + k * 110), (256 + lato * 100, 155 + k * 110), (256, 95 + k * 110)], fill=NERO)
        d.rectangle((156, 0, 356, 4), fill=(0, 0, 0, 0))
    s("ostacolo", 0.8, ostacolo, 4, 0.38)
    quad("piazzola", lambda d: (testo(d, "P", 250, BIANCO, (256, 200)), testo(d, "SOS", 80, BIANCO, (256, 420))))
    s("telecamera", 0.6, lambda d: (d.rounded_rectangle((4, 128, 508, 384), 18, fill=NERO), d.rounded_rectangle((14, 138, 498, 374), 12, fill=BIANCO), d.rectangle((70, 200, 230, 290), fill=NERO),
                                    d.polygon([(230, 236), (276, 206), (276, 284), (230, 254)], fill=NERO), d.rectangle((130, 290, 150, 340), fill=NERO),
                                    testo(d, "VARCO", 44, NERO, (386, 222), 190), testo(d, "ATTIVO", 44, NERO, (386, 290), 190)), 4, 1, 0.5)


def disegni():
    def s(nome, metri, f, forma=None, l=1.0, h=1.0):
        im, d = tela()
        f(d)
        fatti.append((nome, metri, im, forma or SAGOME.get(nome, 12), l, h))
    fatti = []

    def stop(d):
        for r, c in ((254, BIANCO), (240, ROSSO)):
            d.polygon([(256 + r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4) * 0.985,
                        256 + r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4) * 0.985) for k in range(8)], fill=c)
        testo(d, "STOP", 150, BIANCO, largo=410)

    def accesso(d):
        cerchio(d, 250, BIANCO)
        cerchio(d, 242, ROSSO)
        d.rectangle((76, 212, 436, 300), fill=BIANCO)

    def sosta(doppia):
        def f(d):
            cerchio(d, 250, BIANCO)
            cerchio(d, 242, ROSSO)
            cerchio(d, 195, BLU)
            sbarra(d, 135)
            if doppia:
                sbarra(d, 45)
        return f

    def obbligo(f):
        def g(d):
            cerchio(d, 250, BIANCO)
            cerchio(d, 240, BLU)
            f(d)
        return g

    def vieta(f, gradi=-45):
        def g(d):
            divieto(d)
            f(d)
            sbarra(d, gradi)
        return g

    def rotatoria(d):
        for k in range(3):
            a = -90 + k * 120
            d.arc((126, 126, 386, 386), a + 22, a + 100, fill=BIANCO, width=52)
            b = math.radians(a + 14)
            px, py = 256 + 104 * math.cos(b), 256 + 104 * math.sin(b)
            t = a + 14 - 90                     # antiorario
            d.polygon([(px + u * math.cos(math.radians(t)) - v * math.sin(math.radians(t)),
                        py + u * math.sin(math.radians(t)) + v * math.cos(math.radians(t))) for u, v in ((62, 0), (-22, -62), (-22, 62))], fill=BIANCO)

    def pedoni(d):
        quadro(d)
        d.polygon([(256, 60), (470, 430), (42, 430)], fill=BIANCO)
        for k in range(5):
            x = 130 + k * 56
            d.polygon([(x, 415), (x + 28, 415), (x + 34, 380), (x + 8, 380)], fill=NERO)
        omino(d, 258, 290, 1.12, NERO)

    def fermata(d):
        quadro(d)
        d.rounded_rectangle((70, 70, 442, 330), 22, fill=BIANCO)
        d.rounded_rectangle((105, 125, 407, 262), 26, fill=NERO)
        for k in range(4):
            d.rectangle((122 + k * 70, 144, 178 + k * 70, 196), fill=BIANCO)
        for x in (165, 345):
            cerchio(d, 27, NERO, (x, 266))
            cerchio(d, 12, BIANCO, (x, 266))
        testo(d, "FERMATA", 70, BIANCO, (256, 412), 420)

    def ztl(d):
        d.rounded_rectangle((90, 4, 422, 508), 22, fill=NERO)
        d.rounded_rectangle((96, 10, 416, 502), 18, fill=BIANCO)
        cerchio(d, 112, ROSSO, (256, 140))
        cerchio(d, 86, BIANCO, (256, 140))
        for k, t in enumerate(("ZONA", "TRAFFICO", "LIMITATO")):
            testo(d, t, 48, NERO, (256, 310 + k * 72), 290)

    def sorpasso(d):
        divieto(d)
        auto(d, 186, 250, 1.05, ROSSO)
        auto(d, 326, 250, 1.05, NERO)

    def dosso(d):
        triangolo(d)
        d.chord((176, 290, 336, 450), 180, 360, fill=NERO)
        d.rectangle((140, 366, 372, 386), fill=NERO)

    def senso(d):
        quadro(d)
        freccia(d, 0, BIANCO, 1.2)

    s("stop", 0.75, stop)
    s("precedenza", 0.85, lambda d: triangolo(d, True))
    s("divieto_accesso", 0.62, accesso)
    s("senso_unico", 0.6, senso)
    s("divieto_transito", 0.62, divieto)
    s("divieto_sosta", 0.62, sosta(False))
    s("divieto_fermata", 0.62, sosta(True))
    s("obbligo_dritto", 0.62, obbligo(lambda d: freccia(d, 0, BIANCO)))
    s("obbligo_destra", 0.62, obbligo(lambda d: curva(d, 1, BIANCO)))
    s("obbligo_sinistra", 0.62, obbligo(lambda d: curva(d, -1, BIANCO)))
    s("vieta_destra", 0.62, vieta(lambda d: curva(d, 1, NERO), 45))
    s("vieta_sinistra", 0.62, vieta(lambda d: curva(d, -1, NERO)))
    s("vieta_inversione", 0.62, vieta(lambda d: inversione(d, NERO)))
    s("rotatoria", 0.62, obbligo(rotatoria))
    s("pedoni", 0.6, pedoni)
    s("fermata", 0.6, fermata)
    s("ztl", 0.95, ztl, 4, 0.65)
    s("no_camion", 0.62, lambda d: (divieto(d), camion(d, NERO)))
    s("no_sorpasso", 0.62, sorpasso)
    s("dosso", 0.85, dosso, 3)
    for v in LIMITI:
        s(f"limite_{v}", 0.62, lambda d, v=v: (divieto(d), testo(d, str(v), 190 if v < 100 else 150, NERO)))
    for v in ALTEZZE:
        def alt(d, v=v):
            divieto(d)
            testo(d, f"{v:g} m".replace(".", ","), 92, NERO, largo=300)
            d.polygon([(256, 180), (222, 112), (290, 112)], fill=NERO)
            d.polygon([(256, 332), (222, 400), (290, 400)], fill=NERO)
        s(f"altezza_{int(v * 10)}", 0.62, alt)
    disegni_nuovi(s)
    return fatti


# ---- sull'asfalto

def a_terra():
    """[(nome, largo, lungo in metri, immagine 256 x 256)]: simboli allungati, da leggere di scorcio. In alto = più lontano."""
    G = (250, 196, 30)
    N = 1024
    fatti = []

    def foglio():
        im = Image.new("L", (N, N), 0)
        return im, ImageDraw.Draw(im)

    def t(nome, largo, lungo, f, colore=BIANCO):
        """f(d) disegna in bianco su nero in un foglio che sta a 1024 px, già deformato: x e y da 0 a 1024."""
        m, d = foglio()
        f(d)
        im = Image.new("RGBA", (256, 256), colore + (0,))
        im.putalpha(m.resize((256, 256), Image.LANCZOS))
        fatti.append((nome, largo, lungo, im))

    def parola(testo_):
        def f(d):
            fo = carattere(400, 900)
            w = Image.new("L", (int(fo.getlength(testo_)) + 20, 430), 0)
            ImageDraw.Draw(w).text((10, 350), testo_, font=fo, fill=255, anchor="ls")
            w = w.crop(w.getbbox()).resize((N - 48, N - 48), Image.LANCZOS)
            d._image.paste(w, (24, 24))
        return f

    P = lambda d, q: d.polygon([(512 + x, y) for x, y in q], fill=255)
    gambo = [(-62, 1000), (62, 1000), (62, 330), (-62, 330)]
    punta = [(0, 24), (250, 400), (-250, 400)]

    def ramo(d, lato, alto=430):                                            # il pezzo che gira, con la sua punta
        s_ = lambda q: [(lato * x, y) for x, y in q]
        P(d, s_([(-62, alto + 250), (62, alto + 250), (62, alto + 200), (180, alto + 110), (180, alto - 60), (62, alto + 30)]))
        P(d, s_([(62, alto + 30), (190, alto - 66), (190, alto + 96), (62, alto + 200)]))
        P(d, s_([(180, alto - 200), (440, alto + 10), (180, alto + 230)]))
    dritto = lambda d: (P(d, gambo), P(d, punta))
    t("freccia_dritto", 0.9, 5.0, dritto)
    for nome, lato in (("destra", 1), ("sinistra", -1)):
        t("freccia_" + nome, 1.35, 5.0, lambda d, lato=lato: (P(d, [(-62 - 180 * lato, 1000), (62 - 180 * lato, 1000), (62 - 180 * lato, 330), (-62 - 180 * lato, 330)]),
                                                                    P(d, [(-180 * lato - 62 * lato, 330), (-180 * lato + 62 * lato, 330), (150 * lato, 210), (150 * lato, 60)]),
                                                                    P(d, [(120 * lato, 24), (480 * lato, 110), (120 * lato, 330)])))
        t("freccia_dritto_" + nome, 1.6, 5.0, lambda d, lato=lato: (dritto(d), ramo(d, lato, 560)))
    t("freccia_destra_sinistra", 1.8, 5.0, lambda d: (P(d, [(-62, 1000), (62, 1000), (62, 460), (-62, 460)]), ramo(d, 1, 330), ramo(d, -1, 330)))
    t("freccia_rientro", 1.4, 6.0, lambda d: (P(d, [(-330, 1000), (-210, 1000), (260, 330), (140, 330)]), P(d, [(-20, 360), (420, 24), (440, 480)])))
    t("stop", 1.8, 1.8, parola("STOP"))
    t("triangolo", 1.2, 3.0, lambda d: (P(d, [(-480, 24), (480, 24), (0, 1000)]), d.polygon([(512 - 300, 110), (512 + 300, 110), (512, 730)], fill=0)))
    t("scuola", 2.7, 2.2, parola("SCUOLA"))
    t("bus", 2.2, 2.2, parola("BUS"), G)
    t("taxi", 2.0, 2.0, parola("TAXI"), G)
    t("ztl", 2.0, 2.2, parola("ZTL"))
    t("lento", 2.4, 2.2, parola("LENTO"))
    t("rallentare", 2.9, 2.2, parola("RALLENTARE"))
    for v in (30, 50, 70, 90):
        t(f"limite_{v}", 1.5, 3.4, lambda d, v=v: (d.ellipse((20, 20, 1004, 1004), outline=255, width=70), (lambda w: d._image.paste(w.crop(w.getbbox()).resize((560, 560), Image.LANCZOS), (232, 232)))(numero(v))))
    t("bici", 1.1, 1.9, lambda d: bici(d, 512, 560, 4.4, 255, 13))
    t("pedone", 0.9, 1.9, lambda d: omino(d, 512, 540, 5.0, 255))
    t("disabili", 1.4, 1.4, lambda d: carrozzina(d, 500, 540, 4.2, 255), G)
    t("bambini", 1.6, 2.4, lambda d: (omino(d, 330, 520, 4.4, 255), omino(d, 740, 620, 3.4, 255)))

    def passaggio(d):                                                       # croce con P e L ai lati
        for q in (((130, 40), (894, 984)), ((894, 40), (130, 984))):
            d.line(q, fill=255, width=86)
        for c, x in (("P", 150), ("L", 874)):
            w = numero(c)
            w = w.crop(w.getbbox()).resize((210, 330), Image.LANCZOS)
            d._image.paste(w, (x - 105, 347))
    t("pl", 2.4, 5.5, passaggio)
    t("carico", 1.9, 4.6, lambda d: [d.line(q, fill=255, width=46) for q in (((10, 10), (1014, 1014)), ((1014, 10), (10, 1014)))], G)
    t("moto", 0.9, 1.5, lambda d: (bici(d, 512, 560, 4.2, 255, 24), d.polygon([(400, 440), (640, 440), (600, 600), (440, 600)], fill=255)))
    t("mezzi_soccorso", 2.4, 2.0, lambda d: (d.rectangle((432, 60, 592, 964), fill=255), d.rectangle((60, 432, 964, 592), fill=255)), G)
    t("freccia_inversione", 1.5, 4.0, lambda d: (P(d, [(120, 1000), (240, 1000), (240, 300), (120, 300)]), d.arc((512 - 240, 60, 512 + 240, 540), 180, 360, fill=255, width=120), P(d, [(-400, 300), (40, 300), (-180, 640)])))
    return fatti


def numero(v):
    w = Image.new("L", (900, 460), 0)
    ImageDraw.Draw(w).text((20, 380), str(v), font=carattere(460, 900), fill=255, anchor="ls")
    return w


# ---- lettere delle targhe: nome della via, direzioni, chilometri

LETTERE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÀÈÉÌÒÙabcdefghijklmnopqrstuvwxyzàèéìòù .'-/,()°^%+[]←→↑↖↗"
STILI = ("marmo", "blu", "bianco", "marrone", "giallo")      # tre righe di segnali_scritte.png per ognuno
CASA, MAIUSCOLA = 32, 19                                         # lato della casella e altezza delle maiuscole, in pixel


def scritte():
    """L'alfabeto in tutti i colori. '[' e ']' sono i due bordi del cartello. Torna l'immagine e la larghezza di ogni lettera."""
    q = 8
    C, base = CASA * q, 24 * q
    fo = carattere(MAIUSCOLA * q / 0.7, 700)
    im = Image.new("RGB", (32 * CASA, 16 * CASA), (90, 90, 90))
    passi = []
    for r, (fondo, inchiostro) in enumerate((((226, 220, 204), (38, 36, 34)), ((0, 78, 158), BIANCO), (BIANCO, NERO), (MARRONE, BIANCO), (GIALLO, NERO))):
        riquadro = r > 0
        for i, c in enumerate(LETTERE):
            t = Image.new("RGB", (C, C), fondo)
            d = ImageDraw.Draw(t)
            if c in "←→↑↖↗":
                w = 26
                d.polygon(gira([(x * 0.58, y * 0.58) for x, y in FRECCIA], {"←": 270, "→": 90, "↑": 0, "↖": 315, "↗": 45}[c], (C / 2, C / 2)), fill=inchiostro)
            elif c in "[]":
                w = 5
            else:
                w = 8 if c == " " else max(4, math.ceil(fo.getlength(c) / q) + 1)
                d.text((C / 2, base), c, font=fo, fill=inchiostro, anchor="ms")
            if riquadro:                                                 # il filetto sopra e sotto continua da una lettera all'altra
                for y in (1.4, CASA - 2.6):
                    d.rectangle((0, y * q, C, (y + 1.2) * q), fill=inchiostro)
                if c in "[]":
                    x = C / 2 - 1.1 * q if c == "[" else C / 2 - 0.1 * q
                    d.rectangle((0 if c == "[" else x + 1.2 * q, 0, x if c == "[" else C, C), fill=fondo)
                    d.rectangle((x, 1.4 * q, x + 1.2 * q, (CASA - 1.4) * q), fill=inchiostro)
            im.paste(t.resize((CASA, CASA), Image.LANCZOS), (i % 32 * CASA, (r * 3 + i // 32) * CASA))
            if r == 0:
                passi.append(w)
    return im, passi


def paese(nome, fine=False):
    im = Image.new("RGB", (512, 128), BIANCO)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 5, 506, 122), 14, outline=NERO, width=5)
    testo(d, nome.upper(), 52, NERO, (256, 64), 450)
    if fine:
        d.line(((14, 114), (498, 14)), fill=ROSSO, width=13)
    return im.resize((256, 64), Image.LANCZOS)


def foglio(dove):
    """Tutti i segnali col nome sotto, su fondo grigio: serve solo a guardarli."""
    voci = [(n, im) for n, _, im, *_ in disegni()] + [("terra: " + n, im) for n, _, _, im in a_terra()]
    im = Image.new("RGB", (14 * 150, math.ceil(len(voci) / 14) * 168), (96, 98, 100))
    d = ImageDraw.Draw(im)
    for i, (n, q) in enumerate(voci):
        x, y = i % 14 * 150, i // 14 * 168
        q = q.resize((136, 136), Image.LANCZOS)
        im.paste(q, (x + 7, y + 4), q)
        d.text((x + 75, y + 158), n, font=carattere(14, 600), fill=BIANCO, anchor="ms")
    im.save(dove)


def main():
    if "--foglio" in sys.argv:
        return foglio(sys.argv[-1])
    atlante = Image.new("RGB", (COLONNE * 128, RIGHE * 128), BIANCO)
    elenco, terra = [], []
    for i, (nome, metri, im, forma, l, h) in enumerate(disegni()):
        assert i < COLONNE * RIGHE
        p = im.resize((128, 128), Image.LANCZOS)
        atlante.paste(p, (i % COLONNE * 128, i // COLONNE * 128), p)
        elenco.append({"k": nome, "c": i, "m": metri, "f": forma} | ({"l": l} if l != 1 else {}) | ({"h": h} if h != 1 else {}))
    atlante.save(os.path.join(RES, "Textures", "segnali.png"))
    suolo = Image.new("RGBA", (2048, 1024), BIANCO + (0,))
    for i, (nome, largo, lungo, im) in enumerate(a_terra()):
        assert i < 32
        suolo.paste(im, (i % 8 * 256, i // 8 * 256))
        terra.append({"k": nome, "c": i, "l": largo, "h": lungo})
    suolo.save(os.path.join(RES, "Textures", "segnali_terra.png"), optimize=True)
    alfabeto, passi = scritte()
    alfabeto.save(os.path.join(RES, "Textures", "segnali_scritte.png"), optimize=True)
    for t in json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))["towns"]:
        for f in t.get("frazioni") or [t]:               # più località nella stessa zona: ognuna ha il suo cartello
            for fine in (False, True):
                paese(f["name"], fine).save(os.path.join(RES, "Cartelli", f"{'fine' if fine else 'paese'}_{f['id']}.png"))
    json.dump({"colonne": COLONNE, "righe": RIGHE, "segni": elenco, "terra": terra, "lettere": LETTERE, "passi": passi, "stili": list(STILI)},
              open(os.path.join(RES, "segnali.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(len(elenco), "segnali,", len(terra), "disegni a terra,", len(LETTERE), "lettere")


if __name__ == "__main__":
    main()
