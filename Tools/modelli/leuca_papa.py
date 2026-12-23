#!/usr/bin/env python3
"""
La statua di bronzo di papa Benedetto XVI davanti al portico del santuario di Leuca (Giacinto Bosco, 2009), senza Blender.

    python3 Tools/modelli/leuca_papa.py            # scrive Resources/Salento/Props/leuca_papa.json e le texture

Le vesti sono scolpite con scolpire.py; testa e mani sono maglie di MakeHuman (CC0) già pronte in Tools/sorgenti/leuca_papa/testa_mani.npz.
Misure e fonti: Tools/sorgenti/leuca_papa/LEGGIMI.md. Metri; x = destra di chi guarda, y = in alto dal piano della base, z = indietro.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "..")]
from bagnanti import sfoltisci  # noqa: E402
from gallipoli_mercato import carattere, nuvole  # noqa: E402
from gallipoli_palazzo_vetro import salva  # noqa: E402
from leuca_monumenti import Modello, quadrato  # noqa: E402
from scolpire import Statua, catena, curva, normali  # noqa: E402

PUNTO, GUARDA = (483.66, -67.70), 96.0         # davanti a un pilastro del portico, verso il piazzale
BASE = .61                                      # altezza del basamento
MAGLIE = np.load(os.path.join(QUI, "..", "sorgenti", "leuca_papa", "testa_mani.npz"))
PIEDE, NODO, CIMA = np.array((.150, .0, -.185)), np.array((.345, 1.65, -.265)), np.array((.405, 2.17, -.315))      # il bastone


def giro(asse, gradi):
    a, g = np.array(asse, float) / np.linalg.norm(asse), math.radians(gradi)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(g) * K + (1 - math.cos(g)) * K @ K


# ------------------------------------------------------------------ stoffa

def griglia(righe, passo):
    """Righe di punti (stesso numero per riga) -> superficie fitta e morbida: punti [riga][colonna]."""
    R = np.array([curva(r, 6) for r in righe])                       # lungo le righe
    C = np.array([curva(R[:, j], 6) for j in range(R.shape[1])])     # lungo le colonne: [colonna][riga]
    alto = np.linalg.norm(np.diff(C, axis=1), axis=2).sum(1).max()
    n = max(2, int(alto / passo) + 1)
    k = np.linspace(0, C.shape[1] - 1, n)
    i = np.minimum(k.astype(int), C.shape[1] - 2)
    f = (k - i)[None, :, None]
    return (C[:, i] * (1 - f) + C[:, i + 1] * f).transpose(1, 0, 2)


def telo(s, righe, r=.012, morbido=.004):
    """Un lembo di stoffa spesso 2r che passa per le righe di punti date (dall'alto in basso)."""
    for q in griglia(righe, r * 1.15):
        s.rulli(catena([tuple(p) for p in q[::2]] + ([tuple(q[-1])] if len(q) % 2 == 0 else []), r), morbido)


DESTRA = giro((0, 0, 1), 3) @ giro((1, 0, 0), -14) @ giro((0, 1, 0), -8), (-.391, 1.632, -.305)       # la mano alzata: assi e polso


def manica(s, verso, tagli):
    """Manica larga e aperta: anelli attorno al braccio (centro, raggio, quanto pende sotto), ondulati dove la stoffa cade."""
    e = np.array(verso, float) / np.linalg.norm(verso)
    su = np.array((0, 1, 0)) - e * e[1]; su /= np.linalg.norm(su)
    lato = np.cross(e, su)
    telo(s, [[tuple(np.array(c) + su * r * math.cos(a) - np.array((0, 1, 0)) * giu * (1 - math.cos(a)) / 2 * (1 + .22 * math.sin(3 * a)) + lato * r * .92 * math.sin(a) * (1 - .35 * min(giu / .13, 1) * (1 - math.cos(a)) / 2))
              for a in np.linspace(0, 2 * math.pi, 9)] for c, r, giu in tagli], .0105)


def presa():
    """La mano sinistra sul bastone: assi della maglia (pollice, dita, dorso) e posto del polso."""
    asta = (NODO - PIEDE) / np.linalg.norm(NODO - PIEDE)
    Y = np.array((-.30, .22, -.92)); Y /= np.linalg.norm(Y)
    Z = np.cross(Y, asta); Z /= np.linalg.norm(Z)
    Z = Z if Z[0] > 0 else -Z
    X = np.cross(Y, Z); X = X if X[1] > 0 else -X
    assi = np.stack([X, Y, Z])
    q = NODO + (PIEDE - NODO) * ((NODO[1] - 1.365) / NODO[1])
    return assi, q - np.array((.0, .415, -.215)) * .215 @ assi


def corpo():
    """Il camice con la fascia, il torso e tutta la casula: davanti, dietro, le due pieghe dal braccio alzato e il lembo al vento."""
    s = Statua(.0112, .016)
    # camice a pieghe larghe: dietro si allunga in un piccolo strascico
    s.veste([(0, .02, .052, .290, .240, 1), (.10, .02, .050, .278, .226, 1), (.30, .02, .045, .250, .196, 1), (.60, .015, .035, .222, .165, .7), (.98, .01, .02, .195, .140, .3),
             (1.02, .01, .02, .200, .146, 0), (1.19, .01, .015, .212, .150, 0), (1.21, .01, .015, .205, .140, 0), (1.40, .01, .0, .215, .135, 0)], 12, .060, 6, .10)
    for x, z in ((-.135, -.165), (.060, -.170)):                       # le punte delle scarpe
        s.palla((x, .026, z), (.046, .034, .075), morbido=.008)
    # torso e spalle spioventi sotto la casula
    s.veste([(1.10, .01, 0, .225, .140, 0), (1.30, .01, -.005, .245, .140, 0), (1.42, .0, -.005, .245, .130, 0), (1.50, .0, -.005, .222, .120, 0), (1.555, .0, -.008, .172, .106, 0), (1.59, -.0, -.014, .134, .094, 0), (1.62, -.0, -.02, .096, .080, 0)], 3, .001, 1, morbido=.03)
    # casula, davanti: liscia sul petto, finisce a U poco sopra i piedi
    telo(s, [[(-.250, 1.49, -.02), (-.150, 1.505, -.095), (0, 1.50, -.125), (.140, 1.505, -.100), (.250, 1.49, -.02)],
             [(-.262, 1.30, -.04), (-.150, 1.30, -.135), (0, 1.30, -.165), (.160, 1.30, -.140), (.272, 1.32, -.04)],
             [(-.252, 1.00, -.05), (-.150, 1.00, -.140), (.01, 1.00, -.180), (.160, 1.00, -.155), (.262, 1.02, -.05)],
             [(-.230, .70, -.05), (-.140, .70, -.145), (.02, .70, -.190), (.165, .70, -.165), (.245, .72, -.06)],
             [(-.205, .46, -.07), (-.130, .42, -.155), (.02, .40, -.205), (.150, .42, -.180), (.215, .48, -.08)],
             [(-.165, .33, -.10), (-.100, .235, -.180), (.03, .200, -.215), (.130, .250, -.195), (.185, .37, -.11)]], .013)
    s.rulli(catena(curva([(-.205, .46, -.075), (-.165, .325, -.108), (-.100, .230, -.185), (.03, .195, -.220), (.130, .245, -.200), (.185, .365, -.118), (.215, .48, -.085)], 4), .0165), .006)
    # le due pieghe grandi che scendono dal braccio alzato: rotoli di stoffa aperti in fondo
    A = [[(-.300, 1.40, -.05), (-.270, 1.44, -.110), (-.215, 1.495, -.125), (-.190, 1.50, -.115)],
         [(-.300, 1.25, -.05), (-.262, 1.27, -.150), (-.200, 1.29, -.190), (-.160, 1.31, -.172)],
         [(-.262, 1.03, -.06), (-.225, 1.04, -.180), (-.150, 1.06, -.232), (-.105, 1.09, -.215)],
         [(-.240, .85, -.07), (-.195, .85, -.195), (-.105, .85, -.262), (-.030, .87, -.245)],
         [(-.222, .73, -.09), (-.180, .71, -.200), (-.105, .70, -.268), (-.045, .77, -.255)],
         [(-.200, .665, -.11), (-.165, .635, -.205), (-.115, .620, -.255), (-.070, .690, -.256)]]
    B = [[(-.200, 1.49, -.10), (-.150, 1.50, -.125), (-.100, 1.50, -.138), (-.075, 1.49, -.140)],
         [(-.160, 1.30, -.13), (-.090, 1.30, -.175), (-.020, 1.30, -.205), (.026, 1.29, -.202)],
         [(-.110, 1.09, -.15), (-.030, 1.09, -.205), (.055, 1.09, -.235), (.110, 1.09, -.222)],
         [(-.050, .90, -.17), (-.010, .90, -.215), (.035, .92, -.240), (.070, .94, -.232)],
         [(-.030, .77, -.18), (.005, .76, -.222), (.040, .76, -.246), (.070, .78, -.238)],
         [(-.010, .670, -.19), (.015, .635, -.220), (.045, .625, -.240), (.066, .665, -.236)]]
    # la piega larga che gira verso il fianco sotto le altre due, fino all'orlo
    telo(s, [[(-.205, .72, -.10), (-.120, .72, -.185), (.008, .70, -.214)], [(-.205, .57, -.09), (-.120, .57, -.190), (.012, .575, -.222)], [(-.195, .46, -.09), (-.125, .46, -.186), (-.015, .475, -.226)],
             [(-.170, .38, -.11), (-.130, .37, -.176), (-.075, .385, -.216)], [(-.145, .315, -.135), (-.122, .295, -.176), (-.098, .290, -.202)]], .013)
    for q in (A, B):
        telo(s, q, .0135)
        bordo = [r[-1] for r in q] + q[-1][-2::-1]                      # l'orlo libero, più grosso: fa la riga scura accanto
        s.rulli(catena(curva(bordo, 6), .0165), .005)
    # casula, dietro: cade più corta e si gonfia un poco
    telo(s, [[(-.275, 1.44, .02), (-.150, 1.52, .085), (0, 1.55, .095), (.150, 1.52, .085), (.270, 1.46, .02)],
             [(-.285, 1.22, .03), (-.170, 1.23, .135), (0, 1.24, .150), (.170, 1.23, .135), (.300, 1.24, .03)],
             [(-.265, .95, .03), (-.170, .95, .160), (0, .95, .185), (.180, .95, .165), (.300, .95, .04)],
             [(-.250, .70, .04), (-.160, .70, .195), (.01, .68, .185), (.170, .70, .200), (.280, .72, .06)],
             [(-.215, .50, .07), (-.130, .47, .235), (.02, .46, .205), (.150, .48, .235), (.240, .55, .09)],
             [(-.180, .43, .09), (-.110, .40, .225), (.02, .40, .215), (.130, .41, .230), (.200, .47, .11)]], .013)
    # il lembo che il vento porta via, alla destra di chi guarda
    telo(s, [[(.240, 1.49, -.03), (.300, 1.47, -.02), (.345, 1.41, .00), (.392, 1.345, .01)],
             [(.260, 1.33, -.05), (.350, 1.32, -.02), (.430, 1.30, .02), (.512, 1.265, .05)],
             [(.262, 1.18, -.05), (.340, 1.17, .02), (.430, 1.16, .04), (.520, 1.165, .08)],
             [(.255, 1.00, -.05), (.310, 1.00, .04), (.390, 1.01, .05), (.466, 1.02, .11)],
             [(.250, .85, -.05), (.290, .84, .04), (.370, .84, .06), (.450, .84, .13)],
             [(.245, .70, -.05), (.280, .69, .03), (.340, .67, .06), (.400, .66, .12)],
             [(.232, .57, -.06), (.265, .56, .03), (.320, .55, .07), (.385, .555, .12)],
             [(.215, .47, -.07), (.240, .455, .02), (.280, .445, .06), (.330, .470, .10)]], .013)
    for q in ([(.350, 1.32, -.026), (.400, 1.17, .018), (.372, 1.00, .036), (.345, .84, .042), (.312, .66, .042), (.280, .50, .045)], [(.470, 1.28, .025), (.475, 1.16, .045), (.430, 1.02, .070), (.415, .84, .082), (.372, .66, .082), (.332, .54, .075)]):
        s.rulli(catena(curva(q, 4), .024, .015), .014)                   # creste del lembo
    # braccio alzato (il suo destro): omero sotto la casula, manica larga del camice che cade indietro
    s.rulli(catena([(-.205, 1.46, -.01), (-.300, 1.375, -.09)], .080, .082), .02)
    manica(s, (-.36, .72, -.59), (((-.280, 1.365, -.070), .078, .02), ((-.318, 1.430, -.130), .086, .05), ((-.354, 1.520, -.208), .080, .05), ((-.384, 1.600, -.280), .068, .035)))
    s.rulli(catena([(-.285, 1.365, -.075), (-.335, 1.455, -.165)], .070, .060), .01)
    e = np.array((-.36, .72, -.59)) / np.linalg.norm((-.36, .72, -.59))
    su = np.array((0, 1, 0)) - e * e[1]; su /= np.linalg.norm(su)
    lato = np.cross(e, su)
    for k, (d, giu) in enumerate(((.000, .055), (.055, .075), (.112, .070))):      # pieghe a V che pendono dal polso
        c, r = np.array((-.384, 1.605, -.283)) - e * d, .070 + d * .10
        s.rulli(catena(curva([tuple(c + lato * r * .92 + su * .012), tuple(c + lato * r * .55 - su * r * .80 - np.array((0, giu * .45, 0))), tuple(c - su * (r + .003) - np.array((0, giu, 0))),
                              tuple(c - lato * r * .60 - su * r * .78 - np.array((0, giu * .40, 0))), tuple(c - lato * r * .92 + su * .012)], 4), .0145, .0145), .005)
    for a, m, b in (((-.225, 1.42, -.115), (-.285, 1.385, -.175), (-.355, 1.480, -.290)), ((-.225, 1.36, -.110), (-.290, 1.330, -.165), (-.372, 1.450, -.285)), ((-.235, 1.31, -.080), (-.310, 1.290, -.120), (-.405, 1.420, -.235))):
        s.rulli(catena(curva([a, m, b], 5), .017, .012), .010)           # pieghe che pendono sotto il braccio
    w, su = np.array(DESTRA[1]), DESTRA[0][1]                         # polsino stretto del camice, in linea con la mano
    s.rulli(catena([(-.345, 1.480, -.190), tuple(w - su * .080)], .052, .036), .006)
    manica(s, su, ((w - su * .085, .037, 0), (w - su * .045, .037, 0), (w - su * .008, .038, 0)))
    # braccio che tiene il bastone (il suo sinistro): la manica pende aperta dal polso
    q = presa()[1]
    g = np.array((.392, 1.250, -.035))
    s.rulli(catena([(.215, 1.45, -.01), tuple(g)], .076, .074), .02)
    s.rulli(catena([tuple(g), tuple(q)], .060, .038), .010)
    manica(s, q - g, ((g * .8 + q * .2, .070, .02), (g * .5 + q * .5, .068, .07), (g * .18 + q * .82, .060, .13)))
    # colletto
    s.rulli(catena(curva([(-.075, 1.590, -.055), (-.050, 1.572, -.110), (0, 1.560, -.128), (.050, 1.572, -.110), (.075, 1.590, -.055), (.05, 1.61, .03), (-.05, 1.61, .03), (-.075, 1.590, -.055)], 4), .020), .008)
    v, t, n, luce = s.pelle(10500, 5, .045)
    return v, t, n, luce * .92


def pallio():
    """Il pallio, a parte perché è sottile: striscia sul petto che passa sotto la piega e torna fuori in basso, collare, riquadro e crocette."""
    s = Statua(.0062, .004)
    telo(s, [[(-.022, 1.50, -.150), (.044, 1.50, -.150)], [(-.016, 1.40, -.168), (.056, 1.40, -.168)], [(-.010, 1.30, -.182), (.062, 1.30, -.182)], [(-.004, 1.18, -.190), (.068, 1.18, -.192)]], .0085, .003)
    telo(s, [[(.000, .70, -.206), (.076, .70, -.203)], [(-.002, .55, -.212), (.078, .55, -.208)], [(-.002, .42, -.221), (.078, .42, -.216)], [(.000, .32, -.226), (.075, .32, -.220)], [(.020, .272, -.226), (.056, .272, -.223)]], .0085, .003)
    dentro = [(0, 1.625, .088), (.088, 1.640, .015), (.088, 1.618, -.060), (.050, 1.575, -.125), (.012, 1.535, -.146)]       # collare a V, dalla nuca al petto
    fuori = [(0, 1.550, .118), (.158, 1.565, .015), (.146, 1.545, -.075), (.086, 1.507, -.140), (.030, 1.468, -.158)]
    for k in (-1, 1):
        g = [[(k * x + .008 * (z < -.1), y, z) for x, y, z in r] for r in (dentro, [tuple((np.array(a) + b) / 2 + (0, .006, 0)) for a, b in zip(dentro, fuori)], fuori)]
        telo(s, g, .0085, .003)
    s.blocco((.008, 1.505, -.162), (.076, .078, .026), giro((1, 0, 0), 12), .005, .002)
    v, t, n, luce = s.pelle(2400, 2, .022)
    out = [(v, t, n, luce * .82)]
    for x, y, z, l in ((.008, 1.506, -.1745, .024), (.026, 1.350, -.183, .021), (.036, .40, -.231, .020)):      # crocette in rilievo
        for a in (0, 90):
            u = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * l * (1.2 if a else 1)
            out.append(canna(np.array((x, y, z)) - u, np.array((x, y, z)) + u, .0052, .0052, 6, luce=.84))
    return out


def ORLO(z):
    """Quota dell'orlo della mitra: alta sulla fronte, più bassa sulla nuca."""
    return 1.786 - .048 * np.clip((np.asarray(z) + .20) / .245, 0, 1)


def mitra():
    """Mitra a due punte: davanti e dietro due ogive che si staccano a metà altezza; dietro pendono le due strisce."""
    s = Statua(.0068, .006)
    y0, yv, y1 = 1.735, 1.915, 2.130

    def d(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        t = np.clip((y - y0) / (y1 - y0), 0, 1)
        largo = np.interp(y, [1.775, 1.84, 1.90, 1.96, 2.01, 2.05, 2.085, 2.11, 2.13, 2.15], [.111, .129, .141, .139, .124, .099, .068, .040, .009, -.02])
        cz = np.interp(y, [1.735, 1.79, 1.90, 2.13], [-.072, -.078, -.048, .002])
        prof = np.interp(y, [1.735, 1.79, 1.90, 2.13], [.124, .122, .106, .058])
        e = np.sqrt((x / np.maximum(largo, .02)) ** 2 + (np.abs(z - cz) / prof) ** 2 * (1 - .45 * t))
        fuori = np.maximum((e - 1) * np.minimum(np.maximum(largo, .02), prof) * .9, np.abs(x) - largo)
        apre = np.interp(y, [yv, y1 - .03, y1 + .02], [-.004, .040, .062])                # lo spacco fra le due punte
        fuori = np.maximum(fuori, np.where(y > yv, apre - np.abs(z - cz), -1))
        return np.maximum(fuori, ORLO(z) - y)
    s.forma((-.155, y0, -.24), (.155, y1 + .01, .10), d)
    s.rulli(catena([(.1115 * math.sin(a), ORLO(-.077 - .122 * math.cos(a)) + .006, -.077 - .122 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 33)], .0062), .003)      # l'orlo
    for k in (-1, 1):
        telo(s, [[(k * .030, 1.78, .040), (k * .075, 1.78, .032)], [(k * .034, 1.69, .075), (k * .080, 1.69, .064)], [(k * .040, 1.58, .118), (k * .090, 1.575, .104)],
                 [(k * .045, 1.42, .150), (k * .098, 1.42, .135)], [(k * .050, 1.25, .172), (k * .108, 1.25, .158)], [(k * .052, 1.15, .195), (k * .112, 1.15, .182)]], .009, .003)
    v, t, n, luce = s.pelle(3000, 6, .030)
    e = np.eye(3) * .004                                              # normali prese dalla forma, non dai cubetti: superficie liscia
    g = np.stack([d(v + k) - d(v - k) for k in e], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    liscio = np.einsum("ij,ij->i", g, n) > .80
    return v, t, np.where(liscio[:, None], g, n), np.where(liscio, .72 + (luce - .6) * .25, luce * .85)


def capelli():
    """I capelli bianchi che escono dalla mitra: tempie, sopra le orecchie e nuca."""
    s = Statua(.0060, .007)
    r = np.random.default_rng(4)
    for k in (-1, 1):
        for i in range(11):
            a = math.radians(38 + i * 13)
            x, z = k * .098 * math.sin(a), -.080 - .100 * math.cos(a)
            alto, basso = 1.790, np.interp(i, [0, 2, 4, 6, 10], [1.745, 1.712, 1.735, 1.690, 1.655]) + r.uniform(-.008, .008)
            f = 1.0 if i < 5 else .94
            s.rulli(catena(curva([(x * .98, alto, z), (x * 1.02 * f, (alto + basso) / 2, z + .012), (x * .95 * f, basso, z + .020)], 3), .013, .008), .005)
    v, t, n, luce = s.pelle(1500, 2, .03)
    return v, t, n, luce * .88


def crocifisso():
    """La figura piccola in cima al bastone, abbozzata: braccia tese ai due capi della traversa, corpo che pende in avanti."""
    s = Statua(.0050, .006)
    a, b = np.array((.292, 2.062, -.312)), np.array((.535, 2.030, -.312))
    spalla = np.array((.400, 1.965, -.330))
    for m, k in ((a, -1), (b, 1)):
        s.rulli(catena(curva([tuple(m), tuple((m + spalla) / 2 + (k * -.012, .004, -.004)), tuple(spalla + (k * .024, 0, 0))], 3), .0085, .0120), .005)
    s.rulli(catena([tuple(spalla), (.392, 1.900, -.330), (.382, 1.845, -.316)], .026, .021), .008)
    s.palla(spalla + (.012, .030, -.020), (.018, .023, .020), morbido=.004)
    s.palla((.380, 1.838, -.316), (.027, .020, .022), morbido=.006)
    for k in (-1, 1):
        s.rulli(catena([(.380 + k * .010, 1.832, -.316), (.382 + k * .009, 1.765, -.335), (.354 + k * .005, 1.700, -.294)], .0145, .0085), .004)
    v, t, n, luce = s.pelle(1100, 1, .02)
    return v, t, n, luce * .86


# ------------------------------------------------------------------ maglie pronte

def cava(v, t, n, giri=2):
    """Luce per una maglia pronta: scura dove la superficie rientra rispetto ai vicini (rughe, orbite, fra le dita)."""
    i = np.r_[t[:, 0], t[:, 1], t[:, 2], t[:, 1], t[:, 2], t[:, 0]]
    j = np.r_[t[:, 1], t[:, 2], t[:, 0], t[:, 0], t[:, 1], t[:, 2]]
    q = np.maximum(np.bincount(i, minlength=len(v)), 1).astype(float)
    lato = np.bincount(i, np.linalg.norm(v[i] - v[j], axis=1), len(v)) / q
    c = np.einsum("ij,ij->i", np.stack([np.bincount(i, v[j, k], len(v)) for k in range(3)], 1) / q[:, None] - v, n) / np.maximum(lato, 1e-6)
    for _ in range(giri):
        c = .5 * c + .5 * np.bincount(i, c[j], len(v)) / q
    return np.clip(.73 - c * 2.0, .05, .90)


def maglia(nome, assi, scala, dove, quanti, tieni=None, ritocco=None):
    v, t = MAGLIE[nome + "_v"].astype(float), MAGLIE[nome + "_t"].astype(int)
    if ritocco:
        v = ritocco(v)
    if tieni is not None:
        t = t[tieni(v)[t].any(1)]
    v = v * scala @ np.array(assi, float) + np.array(dove, float)
    if np.linalg.det(np.array(assi, float)) < 0:
        t = t[:, ::-1]
    n = normali(v, t)
    luce = cava(v, t, n)
    t, _ = sfoltisci(v, t, luce[:, None] * .3, np.zeros(len(t), int), quanti)
    u, k = np.unique(t, return_inverse=True)
    return v[u], k.reshape(-1, 3), n[u], luce[u]


def testa():
    def nuca(v):                                 # la nuca sta tutta dentro la mitra
        v = v.copy()
        z = v[:, 2]
        v[:, 2] = np.where((z > .05) & (v[:, 1] > .1), .05 + (z - .05) * (1 - .45 * np.clip((v[:, 1] - .1) / .5, 0, 1)), z)
        return v
    return maglia("testa", giro((1, 0, 0), -9), .187, (-.004, 1.618, -.048), 4300, lambda v: (v[:, 1] < 1.20) & (v[:, 1] > -.42), nuca)


def mani():
    """La destra aperta in alto col palmo in fuori; la sinistra stretta sul bastone, col pollice verso l'alto."""
    d = maglia("destra", DESTRA[0], .222, DESTRA[1], 2100)
    assi, polso = presa()
    s = maglia("sinistra", assi, .215, polso, 1900)
    return [d, s]


# ------------------------------------------------------------------ tinte

def bronzo():
    """Tavolozza del bronzo: in orizzontale da fondo piega a spigolo lucido, in verticale dal bronzo pulito (sotto) alla patina verde (sopra)."""
    w, h = 64, 128
    x, y = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, 0, h))
    X = [0, .30, .52, .68, .82, 1]
    pulito = np.stack([np.interp(x, X, c) for c in ((10, 23, 41, 64, 102, 160), (9, 19, 32, 49, 76, 119), (8, 15, 23, 33, 48, 74))], -1)
    verde = np.stack([np.interp(x, X, c) for c in ((14, 30, 48, 68, 94, 128), (15, 33, 54, 76, 103, 134), (12, 25, 41, 56, 75, 100))], -1)
    k = np.clip((y - .55) / .45, 0, 1)[..., None] ** 1.2
    im = (pulito * (1 - k) + verde * k) * (.90 + .20 * np.clip(y / .55, 0, 1))[..., None]
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), "leuca_bronzo")


def targa():
    """La targa di bronzo sul basamento. Si legge il nome, come nella foto; le altre righe sono solo segni."""
    w, h = 256, 192
    r = np.random.default_rng(12)
    n = nuvole(256, 6, 3)[:h, :w, None] * .6 + nuvole(256, 25, 4)[:h, :w, None] * .4
    im = np.array((74, 58, 44)) * (.72 + .55 * n)
    m = np.clip((n - .60) * 5, 0, 1)
    im = Image.fromarray(np.clip(im * (1 - m * .6) + np.array((74, 104, 84)) * m * .6, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)

    def segni(y, largo, alto=5):
        x = (w - largo) / 2
        while x < (w + largo) / 2:
            l = r.uniform(7, 26)
            u = min(x + l, (w + largo) / 2)
            while x < u - 2:
                d.line((x, y, x, y + alto), fill=(26, 20, 15)); d.line((x + 1, y + (0 if r.random() < .5 else alto), x + 3, y + (0 if r.random() < .5 else alto)), fill=(26, 20, 15))
                x += 4.2
            x += 5
    for y, l in ((14, 190), (27, 206), (40, 176), (53, 210), (66, 150), (79, 196)):
        segni(y, l)
    f = carattere(21)
    t = "BENEDETTO XVI"
    d.text(((w - d.textlength(t, font=f)) / 2, 90), t, font=f, fill=(24, 18, 13))
    for y, l in ((119, 110), (132, 130), (145, 178), (158, 140), (171, 104)):
        segni(y, l)
    d.rectangle((0, 0, w - 1, h - 1), outline=(40, 31, 23), width=3)
    salva(im, "leuca_papa_targa")


# ------------------------------------------------------------------ insieme

class Bronzo(Modello):
    def posa(self, pelle, quota):
        """Come scolpito(), ma la texture è una tavolozza: u = luce, v = quanta patina."""
        v, t, n, luce = pelle
        a = math.radians(GUARDA)
        R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        P, i = self.p("deco_leuca_bronzo"), len(self.p("deco_leuca_bronzo").v)
        x, y, z = np.asarray(v).T
        mosso = .5 + .25 * np.sin(7.1 * x + 3.3 * y + 1.7) * np.sin(5.3 * y - 6.1 * z + .4) + .25 * np.sin(17 * x - 11 * y + 9 * z) * np.sin(13 * z + 8 * y + 2)
        # il verde sta nel lembo al vento, dietro e dove l'acqua ristagna in basso
        verde = mosso * (.42 + .75 * np.clip((x - .27) / .12, 0, 1) * (y < 1.35) * (z > -.07) + .35 * np.clip(z / .12, 0, 1) + .25 * np.clip((.12 - y) / .10, 0, 1))
        P.v += list(v @ R.T + np.array([self.punto[0], quota, self.punto[1]]))
        P.n += list(n @ R.T)
        verde = np.clip(verde * np.clip(luce * 1.6, .25, 1), 0, 1)
        luce = np.clip(luce + (mosso - .5) * .10, 0, 1)                # il bronzo non è tutto dello stesso tono
        P.uv += [(.03 + .94 * float(l), .03 + .94 * float(k)) for l, k in zip(luce, verde)]
        P.t += [int(q) + i for q in np.asarray(t).ravel()]


def canna(a, b, r0, r1, lati=8, capi=True, luce=.66):
    """Tubo dritto da a a b, con le normali tonde (fuori dalla fusione: il voxel lo farebbe storto)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    e = np.cross(d, (1, 0, 0) if abs(d[0]) < .8 else (0, 0, 1)); e /= np.linalg.norm(e)
    f = np.cross(d, e)
    g = [e * math.cos(2 * math.pi * k / lati) + f * math.sin(2 * math.pi * k / lati) for k in range(lati)]
    v = np.array([a + q * r0 for q in g] + [b + q * r1 for q in g] + [a, b])
    n = np.array(g + g + [-d, d])
    t = []
    for k in range(lati):
        j = (k + 1) % lati
        t += [(k, j, lati + j), (k, lati + j, lati + k)] + ([(2 * lati, j, k), (2 * lati + 1, lati + k, lati + j)] if capi else [])
    t = np.array(t)
    q = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t].sum(1)) < 0
    t[q] = t[q][:, ::-1]
    return v, t, n, np.full(len(v), luce)


def bastone():
    """La ferula: asta dritta con un anello, poi la croce con la traversa piegata in giù."""
    out = [canna(PIEDE, NODO, .0125, .0135), canna(NODO - (.003, .022, -.001), NODO + (.003, .022, -.001), .0195, .0195)]
    p = [tuple(NODO), (.362, 1.82, -.275), (.385, 1.98, -.300), tuple(CIMA)]
    out += [canna(a, b, .0135, .0135) for a, b in zip(p, p[1:])]
    q = [(.278, 2.052, -.302), (.345, 2.072, -.304), (.430, 2.066, -.306), (.560, 2.022, -.304)]
    out += [canna(a, b, .0105, .0105) for a, b in zip(q, q[1:])]
    out.append(canna(CIMA - (.004, .034, 0), CIMA + (.002, .006, -.001), .018, .021))
    return out


def basamento(m):
    """Dado di pietra chiara con zoccolo, cornice e la targa davanti."""
    c, g = m.punto, 90 - GUARDA
    m.modanatura("leuca_lastre", quadrato(c, .72, .72, g), [(.035, -.25), (.035, .105), (.028, .115), (.006, .128), (0, .135), (0, .530), (.006, .538), (.012, .548), (.028, .560), (.030, .605), (.024, BASE)], 1.1)
    a = math.radians(GUARDA)
    f, d = np.array((-math.sin(a), -math.cos(a))), np.array((math.cos(a), -math.sin(a)))      # verso chi guarda, verso la sua destra
    p, L, h0, h1 = np.array(c) + f * .372, .24, .155, .500
    A, B = p - d * L, p + d * L
    m.p("deco_leuca_papa_targa").faccia([(A[0], h0, A[1]), (A[0], h1, A[1]), (B[0], h1, B[1]), (B[0], h0, B[1])], [(0, 0), (0, 1), (1, 1), (1, 0)], (f[0], 0, f[1]))
    for a0, b0, k0, k1 in ((A, B, h0, h0), (A, B, h1, h1), (A, A, h0, h1), (B, B, h0, h1)):     # lo spessore della targa
        q = [(a0[0], k0, a0[1]), (b0[0], k1, b0[1]), (b0[0] - f[0] * .013, k1, b0[1] - f[1] * .013), (a0[0] - f[0] * .013, k0, a0[1] - f[1] * .013)]
        fuori = (0, -1 if k0 == h0 else 1, 0) if k0 == k1 else (*((d if a0 is B else -d)[:1]), 0, (d if a0 is B else -d)[1])
        m.p("deco_leuca_papa_targa").faccia(q, [(.02, .5), (.03, .5), (.03, .52), (.02, .52)], fuori)


def fai(f):
    """Un pezzo o una lista di pezzi (per nome, così si fanno insieme su più processori)."""
    p = globals()[f]()
    if f == "corpo":                          # normali e luce mediate coi vicini: via le ammaccature lasciate dai triangoli; le creste sono più lucide
        v, t, n, luce = p
        luce = luce * .80 + np.clip(cava(v, t, n, 4) - .73, -.14, .13) * 1.15
        i, j = np.r_[t[:, 0], t[:, 1], t[:, 2]], np.r_[t[:, 1], t[:, 2], t[:, 0]]
        q = np.maximum(np.bincount(i, minlength=len(v)), 1)
        n = n + np.stack([np.bincount(i, n[j, k], len(v)) for k in range(3)], 1) / q[:, None]
        p = v, t, n / np.linalg.norm(n, axis=1, keepdims=True), (luce + np.bincount(i, luce[j], len(v)) / q) / 2
    return p if isinstance(p, list) else [p]


def pezzi(quali=("corpo", "pallio", "mitra", "testa", "capelli", "crocifisso", "mani", "bastone")):
    from multiprocessing import Pool
    with Pool(3) as p:
        return dict(zip(quali, p.map(fai, quali, 1)))


def main():
    bronzo()
    targa()
    m = Bronzo("leuca_papa", PUNTO)
    basamento(m)
    for pp in pezzi().values():
        for p in pp:
            m.posa(p, BASE - .004)
    m.scrivi()


if __name__ == "__main__":
    main()
