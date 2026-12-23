"""
Monumento ai Caduti di Lecce (1928), in Piazza d'Italia davanti a Porta San Biagio: gradinata, muro lungo con le lastre bianche dei nomi,
quattro avancorpi con palma e corona, obelisco di pietra scura col globo rosso in cima, Vittoria alata di bronzo seduta all'ara e due vasi.

    blender -b Modelli/lecce_caduti.blend --python Modelli/lecce_caduti.py [-- bozza] [-- pietra]
    blender -b Modelli/lecce_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme (Tools/sorgenti/lecce_caduti/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate come nelle misure: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda dalla faccia delle lastre, in metri veri.
I nomi veri dei caduti non ci sono: sulle lastre solo righe che non si leggono.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, disc, lathe, prism, tube  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, catena, dipingi, foglia, gira, ingombro, patina, testa  # noqa: E402

ID = "lecce_caduti"
PI, GR, SO, LA, SE, BR, BF, BP, VA, GV, GM, TE, FO, FR = ("lec_pietra", "lec_gradini", "lec_solchi", "lec_lastre", "lec_selciato", "lec_bronzo", "lec_bronzo_fondo", "lec_palma",
                                                         "lec_vaso", "lec_globo", "lec_globo_ferro", "lec_terriccio", "lec_foglie", "lec_fiori")
kit.FLAT_SHEETS += (BP, FO)
kit.COLORS.update({
    PI: (0.440, 0.390, 0.332), GR: (0.470, 0.430, 0.372), SO: (0.330, 0.288, 0.242), LA: (0.860, 0.870, 0.880), SE: (0.700, 0.665, 0.610), BR: (0.300, 0.300, 0.250), BF: (0.100, 0.108, 0.095),
    BP: (0.375, 0.400, 0.325), VA: (0.830, 0.780, 0.690), GV: (0.700, 0.075, 0.050), GM: (0.200, 0.195, 0.180), TE: (0.270, 0.195, 0.140), FO: (0.250, 0.350, 0.170), FR: (0.720, 0.120, 0.100)})
kit.TILE.update({PI: 3.0, GR: 2.4, LA: 1.6, SE: 2.4, BR: 1.6, BP: 1.6, VA: 1.2, **{m: 0.8 for m in (SO, BF, GV, GM, TE, FO, FR)}})
S = scultura.scolpisci
AS = -0.25                                                             # asse del muro in profondità: davanti e dietro sono uguali (stimato)
PX = 5.96                                                              # asse degli avancorpi
lerp = lambda a, b, t: tuple(i + (j - i) * t for i, j in zip(a, b))


def pila(mat, cx, cd, livelli):
    """blocco a pianta rettangolare fatto di livelli (z, mezza larghezza, mezza profondità), con asse in (cx, cd)."""
    v = [kit.P(cx + sx * a, z, cd + sd * b) for z, a, b in livelli for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(livelli)
    kit.add(mat, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


# ---- pietra --------------------------------------------------------------------------------------------------------------
def terra(sol):
    """selciato davanti dall'orlo a denti, cordolo tondo nel prato, tre gradini attorno a tutto, pedana dei vasi."""
    rng = random.Random(5)
    sol(True)
    orlo = []
    for i in range(15):                                                # lastroni tagliati a denti, più avanti al centro
        x0, x1 = -7.6 + 15.2 * i / 15, -7.6 + 15.2 * (i + 1) / 15
        d = 2.2 + 3.9 * math.sqrt(max(0.0, 1 - ((x0 + x1) / 2 / 8.0) ** 2)) + rng.uniform(-0.16, 0.16)
        orlo += [(x0, d), (x1, d)]
    kit.slab(SE, [kit.P(x, 0, d)[:2] for x, d in orlo + [(7.95, 2.3), (7.95, -3.3), (-7.95, -3.3), (-7.95, 2.3)]], -0.15, 0.05)
    sol(False)
    n = 44
    for i in range(n):                                                 # cordolo ovale: solo davanti, dietro non si vede in nessuna foto
        a, b = (math.radians(-22 + 224 * (i + k) / n) for k in (0, 1))
        q = [((10.4 + e) * math.cos(t), (7.65 + e) * math.sin(t)) for t, e in ((a, 0), (a, 0.30), (b, 0.30), (b, 0))]
        kit.slab(SE, [kit.P(x, 0, d)[:2] for x, d in q], -0.08, 0.035)
    sol(True)
    for x, z, d in ((7.72, 0.235, 2.21), (7.38, 0.410, 1.88), (7.00, 0.590, 1.55)):
        box(GR, -x, x, 0.0, z, 2 * AS - d, d)
    box(GR, -2.98, 2.98, 0.0, 0.205, 2.0, 3.52)


def cornice(z0, z1, h, hd, s=0.13):
    """profilo della cornice di muro e avancorpi: listello, gola, fascia, piano appena spiovente."""
    e = z1 - z0
    return [(z0 - 0.002, h, hd), (z0, h + 0.022, hd + 0.022), (z0 + 0.22 * e, h + 0.022, hd + 0.022), (z0 + 0.36 * e, h + 0.045, hd + 0.045), (z0 + 0.54 * e, h + s * 0.82, hd + s * 0.82),
            (z0 + 0.58 * e, h + s, hd + s), (z0 + 0.88 * e, h + s, hd + s), (z1, h + s * 0.55, hd + s * 0.55)]


def muro(sol):
    """le due ali: zoccolo, ripiano, sei lastre per parte fra colonnine, architrave e cornice."""
    F = lambda d: d - AS                                               # mezza profondità di una faccia che sta alla sporgenza d
    sol(True)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.90, s * 5.35))
        cx, h = (x0 + x1) / 2, (x1 - x0) / 2
        box(PI, x0, x1, 0.585, 1.20, 2 * AS - 0.27, 0.27)
        box(PI, x0, x1, 1.19, 3.60, 2 * AS + 0.03, -0.03)
        sol(False)
        box(PI, x0, x1, 1.20, 1.232, 2 * AS - 0.215, 0.215)
        pila(PI, cx, AS, [(1.23, h, F(0.175)), (1.425, h, F(0.165)), (1.455, h, F(0.10)), (1.475, h, F(0.06))])
        box(PI, x0, x1, 3.045, 3.10, 2 * AS - 0.09, 0.09)
        box(PI, x0, x1, 3.10, 3.52, 2 * AS - 0.13, 0.13)
        pila(PI, cx, AS, [(z, h, b) for z, _, b in cornice(3.515, 3.74, 0, F(0.13), 0.12)])
        for k in range(6):                                             # lastre dagli angoli smussati
            a, b, c = 1.485 + 0.630 * k, 1.985 + 0.630 * k, 0.045
            q = [(a + c, 1.485), (b - c, 1.485), (b, 1.485 + 2 * c), (b, 3.0 - c), (b - c, 3.015), (a + c, 3.015), (a, 3.0 - c), (a, 1.485 + 2 * c)]
            prism(LA, [(s * x, z) for x, z in q][::s], -0.04, 0.0)
        for k in range(7):                                             # colonnine con base e capitello
            x = s * (1.420 + 0.630 * k)
            lathe(PI, x, 0.012, 0, [(1.465, 0.098), (1.505, 0.098), (1.522, 0.082), (1.545, 0.088), (1.565, 0.066), (1.60, 0.058), (2.93, 0.051), (2.945, 0.064), (2.965, 0.054), (3.000, 0.076), (3.012, 0.092), (3.055, 0.092)], seg=10)
        sol(True)


def palma(cx, d, s=1):
    """rilievo sull'avancorpo: foglia di palma con le punte in su e corona d'alloro legata in basso."""
    z0, z1 = 1.40, 3.34
    def lama(p0, p1, p2, w, h):
        """nervatura a spigolo, curva, che si assottiglia in punta: sezione a triangolo."""
        v, n = [], 6
        for i in range(n + 1):
            t = i / n
            x, z = ((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(p0, p1, p2))
            dx, dz = (2 * (1 - t) * (b - a) + 2 * t * (c - b) for a, b, c in zip(p0, p1, p2))
            ln, k = math.hypot(dx, dz) or 1, w * (1 - 0.75 * t * t)
            v += [kit.P(cx + x - dz / ln * k, z + dx / ln * k, d - 0.004), kit.P(cx + x, z, d + h * (1 - 0.35 * t)), kit.P(cx + x + dz / ln * k, z - dx / ln * k, d - 0.004)]
        kit.add(PI, v, [[3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3] for i in range(n) for j in (0, 1)] + [[3 * n, 3 * n + 1, 3 * n + 2]])
    lama((0, z0), (0.01, 2.3), (0, z1), 0.030, 0.055)
    for k in range(24):                                                # fitte e dritte, solo la punta sale; dentro la corona restano corte
        z = 1.50 + 0.070 * k
        w = 0.25 if 1.86 < z < 2.24 else 0.40 * min(1.0, 0.45 + 0.55 * (z - 1.45) / 0.9) if z < 2.55 else 0.42 * (1 - 0.80 * ((z - 2.55) / 0.60) ** 1.5)
        for l in (-1, 1):
            su = 0.10 + 0.22 * min(1.0, (z - 1.45) / 1.2)
            lama((0, z), (l * w * 0.62, z + su * 0.42), (l * w, min(z1 + 0.03, z + su)), 0.017, 0.046)
    v = []
    for i in range(30):                                                # corona a foglie, aperta in alto
        a = math.radians(112 + 316 * i / 29)
        x, z, t = 0.330 * math.cos(a), 2.10 + 0.345 * math.sin(a), a + (math.pi / 2 if i > 14 else -math.pi / 2)
        for e in (-0.55, 0.0, 0.55):
            ux, uz = math.cos(t + e), math.sin(t + e)
            o = len(v)
            v += [kit.P(cx + x + px, z + pz, d + h) for px, pz, h in ((-uz * 0.028, ux * 0.028, 0.004), (uz * 0.028, -ux * 0.028, 0.004), (ux * 0.105, uz * 0.105, 0.040), (ux * 0.035, uz * 0.035, 0.066))]
            kit.add(PI, v[o:], [[0, 1, 3], [1, 2, 3], [2, 0, 3]])
    for l in (-1, 1):                                                  # nastri
        lama((l * 0.02, 1.78), (l * 0.16, 1.74), (l * 0.20, 1.56), 0.030, 0.030)


def palmetta(cx, z, d, giro, w=0.96, h=0.98):
    """acroterio a palmetta: ventaglio di foglie a cucchiaio, due volute in basso, gambo in mezzo."""
    prima = scultura.volto(cx, d, giro)
    fondo = [(-w * 0.40, z)] + [(w * 0.47 * math.cos(a) * (0.86 + 0.14 * abs(math.sin(2 * a))), z + h * (0.34 + 0.60 * max(0, math.sin(a)) ** 0.8)) for a in (math.pi * (1 - k / 14) for k in range(15))] + [(w * 0.40, z)]
    prism(PI, fondo[::-1], -0.10, -0.01)
    for k in range(9):
        a = math.radians(14 + 152 * k / 8)
        ln = (0.50 + 0.12 * math.sin(a)) * h
        c, sn, n = math.cos(a), math.sin(a), 5
        v = []
        for i in range(n + 1):
            t = i / n
            r, k2 = 0.10 + (ln - 0.02) * t, (0.030 + 0.052 * math.sin(math.pi * min(1, t * 0.62 + 0.2))) * (1 if i < n else 0.45)
            x, y, u = r * c * w * 0.94, z + 0.30 * h + r * sn * 1.02 + (0.05 * t * t if abs(c) > 0.7 else 0), 0.045 + 0.075 * t * t
            v += [kit.P(x - sn * k2, y + c * k2, u + 0.012), kit.P(x, y, u - 0.022), kit.P(x + sn * k2, y - c * k2, u + 0.012), kit.P(x, y, -0.02)]
        kit.add(PI, v, [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(n) for j in range(4)] + [[4 * n + j for j in range(4)]])
    for l in (-1, 1):
        for r, u in ((0.135, 0.055), (0.090, 0.085), (0.040, 0.115)):
            disc(PI, l * w * 0.29, z + 0.135, r, -0.08, u, 14)
    box(PI, -0.05, 0.05, z, z + 0.36 * h, -0.05, 0.085)
    kit.frame[:] = prima


def avancorpi(sol):
    """blocco in linea col muro, avancorpo davanti e uno uguale dietro, palmette e piccolo obelisco sopra."""
    for s in (-1, 1):
        cx = s * PX
        sol(True)
        for h, cd, hd in ((0.60, AS, 0.99), (0.49, 0.97, 0.23), (0.49, 2 * AS - 0.97, 0.23)):
            b, cx = 0.145, s * (PX if h < 0.5 else PX - 0.12)          # il blocco dietro sporge solo verso il muro
            pila(PI, cx, cd, [(0.585, h + b, hd + b), (1.04, h + b, hd + b), (1.10, h + 0.115, hd + 0.115), (1.19, h + 0.060, hd + 0.060), (1.31, h + 0.012, hd + 0.012), (1.33, h, hd), (3.43, h, hd)])
            sol(False)
            pila(PI, cx, cd, cornice(3.42, 3.74, h, hd))
            sol(True)
        sol(False)
        cx = s * PX
        palma(cx, 1.20)
        for v, d in ((0.0, 1.12), (math.pi, 2 * AS - 1.12)):
            palmetta(cx, 3.70, d, v)
            for l in (-1, 1):
                palmetta(cx + l * 0.47, 3.70, 0.88 if v == 0 else 2 * AS - 0.88, l * math.pi / 2, 0.52, 0.90)
        for l in (-1, 1):                                              # più indietro, sui fianchi del piccolo obelisco
            palmetta(cx + l * (0.60 if l == s else 0.70), 3.70, AS, l * math.pi / 2, 0.70, 0.72)
        L, D, c = lambda z: 0.385 - 0.100 * (z - 4.20) / 1.55, lambda z: 0.320 - 0.080 * (z - 4.20) / 1.55, -0.02
        pila(PI, cx, c, [(3.70, 0.48, 0.42), (4.12, 0.48, 0.42), (4.20, 0.42, 0.36)])
        solchi(cx, c, L, D, 4.19, 5.75, (5.37, 5.48, 5.59), 0.016, 0.028)
        pila(PI, cx, c, [(5.75, L(5.75), D(5.75)), (5.825, 0.04, 0.04)])
        ingombro(cx - 0.40, cx + 0.40, 3.7, 5.75, c - 0.35, c + 0.35)


def solchi(cx, cd, L, D, z0, z1, quote, h, k):
    """fusto rastremato con le scanalature orizzontali alle quote date: L, D = mezza larghezza e profondità, h = altezza del solco, k = quanto entra."""
    z = z0
    for q in list(quote) + [None]:
        su = z1 if q is None else q - h / 2
        pila(PI, cx, cd, [(z, L(z), D(z)), (su, L(su), D(su))])
        if q is not None:
            pila(SO, cx, cd, [(q - h, L(q) - k, D(q) - k), (q + h, L(q) - k, D(q) - k)])
            z = q + h / 2


CD = 0.20                                                              # asse dell'obelisco in profondità: è largo 1,8 m e profondo 1,1
FD = 0.72                                                              # faccia davanti del dado


def obelisco(sol):
    sol(True)
    pila(PI, 0, 0, [(0.585, 1.245, 1.12), (1.17, 1.245, 1.12), (1.175, 1.17, 1.045), (1.27, 1.16, 1.035), (1.275, 1.11, 0.99), (1.54, 1.10, 0.98), (1.56, 1.00, 0.82), (1.66, 0.945, 0.735), (1.69, 0.93, FD)])
    # dado con la croce scavata: la faccia davanti è fatta di riquadri attorno alla croce
    h, f, k = 0.93, FD, 0.055
    box(PI, -h, h, 1.68, 3.94, -FD, f - k)
    sol(False)
    for s in (-1, 1):
        for z0, z1 in ((1.68, 3.015), (3.235, 3.94)):
            box(PI, *sorted((s * 0.095, s * h)), z0, z1, f - k - 0.01, f)
        box(PI, *sorted((s * 0.605, s * h)), 3.00, 3.25, f - k - 0.01, f)
    box(PI, -0.10, 0.10, 3.755, 3.94, f - k - 0.01, f)
    box(PI, -0.10, 0.10, 1.68, 2.02, f - k - 0.01, f)
    box(SO, -0.60, 0.60, 3.02, 3.23, f - k - 0.004, f - k + 0.003)
    box(SO, -0.095, 0.095, 2.00, 3.75, f - k - 0.004, f - k + 0.003)
    # paraste ioniche nell'angolo fra dado e muro
    for s in (-1, 1):
        x = s * 1.115
        box(PI, *sorted((s * 0.90, s * 1.30)), 1.45, 3.50, 2 * AS - 0.28, 0.28)
        box(PI, *sorted((s * 0.90, s * 1.33)), 1.45, 1.60, 2 * AS - 0.32, 0.32)
        for e in (-0.09, 0.0, 0.09):
            box(SO, x + e - 0.018, x + e + 0.018, 1.66, 3.40, 0.27, 0.2825)
        box(PI, *sorted((s * 0.90, s * 1.33)), 3.44, 3.50, 2 * AS - 0.31, 0.31)
        for r, u in ((0.120, 0.355), (0.080, 0.375), (0.036, 0.395)):
            disc(PI, s * 1.245, 3.645, r, 2 * AS - 0.30, u, 16)
        box(PI, *sorted((s * 0.90, s * 1.26)), 3.56, 3.74, 2 * AS - 0.33, 0.33)
        box(PI, *sorted((s * 0.90, s * 1.35)), 3.74, 3.94, 2 * AS - 0.36, 0.36)
    # cornice
    pila(PI, 0, 0, [(z, h + q, FD + q) for z, q in ((3.93, 0.004), (3.95, 0.035), (4.10, 0.035), (4.12, 0.055), (4.20, 0.080), (4.30, 0.150), (4.36, 0.215), (4.37, 0.250), (4.52, 0.250), (4.555, 0.235), (4.69, 0.035))])
    ingombro(-1.10, 1.10, 3.94, 4.60, -1.0, 1.0)
    # obelisco: gli angoli in basso sono incavati, quattro scanalature in alto
    T = lambda z: (z - 4.68) / (9.21 - 4.68)
    L, D, b = lambda z: 0.880 - 0.350 * T(z), lambda z: 0.540 - 0.160 * T(z), 0.055
    pila(PI, 0, CD, [(4.68, L(4.68) - b, D(4.68) - b), (5.29, L(5.29) - b, D(5.29) - b)])
    for giro in range(4):
        prima = scultura.volto(0, CD, giro * math.pi / 2)
        F, w = (L, 0.27) if giro % 2 else (D, 0.50)
        v = [kit.P(sx * w, z, d) for z in (4.68, 5.29) for sx, d in ((-1, F(z) - b - 0.01), (1, F(z) - b - 0.01), (1, F(z)), (-1, F(z)))]
        kit.add(PI, v, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        kit.frame[:] = prima
    solchi(0, CD, L, D, 5.28, 9.21, (8.12, 8.33, 8.54, 8.76), 0.028, 0.040)
    pila(PI, 0, CD, [(9.21, L(9.21), D(9.21)), (9.27, 0.12, 0.12)])
    ingombro(-0.72, 0.72, 4.60, 9.20, CD - 0.46, CD + 0.46)


def globo():
    """lampada votiva: sfera di vetro rosso stretta da fasce di bronzo, corona di punte in cima."""
    zc, r = 10.02, 0.480
    G = lambda r, a0=0, a1=180, n=14: [(r * -math.cos(math.radians(a0 + (a1 - a0) * i / n)), max(0.004, r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))) for i in range(n + 1)]
    lathe(GV, 0, CD, zc, G(r), seg=24)
    lathe(GM, 0, CD, 0, [(9.25, 0.20), (9.29, 0.20), (9.32, 0.11), (9.40, 0.09), (9.46, 0.17), (9.52, 0.24), (9.58, 0.265), (9.63, 0.25)], seg=16)
    lathe(GM, 0, CD, zc, [(z, q + 0.018) for z, q in G(r, 84, 108, 3)] + [(0.14, r * 0.90), (-0.04, r * 0.90)], seg=24)
    lathe(GM, 0, CD, zc, [(z, q + 0.022) for z, q in G(r, 146, 180, 4)], seg=20)
    for k in range(6):                                                 # costole
        a = math.pi * k / 3 + 0.26
        v, n = [], 14
        for i in range(n + 1):
            b = math.radians(-78 + 156 * i / n)
            for e, q in ((-0.040, r + 0.004), (-0.030, r + 0.030), (0.030, r + 0.030), (0.040, r + 0.004)):
                c = q * math.cos(b)
                v.append(kit.P(c * math.cos(a) - e * math.sin(a), zc + q * math.sin(b), CD + c * math.sin(a) + e * math.cos(a)))
        kit.add(GM, v, [[4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4] for i in range(n) for j in range(3)])
    for k in range(6):
        a = math.pi * k / 3
        tube(GM, (0.13 * math.cos(a), 10.46, CD + 0.13 * math.sin(a)), (0.19 * math.cos(a), 10.65, CD + 0.19 * math.sin(a)), 0.045, 0.012, 5)
    lathe(GM, 0, CD, 0, [(10.46, 0.10), (10.58, 0.09), (10.67, 0.055), (10.72, 0.008)], seg=8)


def vasi(sol):
    rng = random.Random(9)
    for s in (-1, 1):
        cx, cd = s * 2.155, 2.76
        sol(True)
        pila(GR, cx, cd, [(0.20, 0.525, 0.525), (0.415, 0.520, 0.520), (0.435, 0.490, 0.490), (0.470, 0.475, 0.475), (0.520, 0.450, 0.450), (0.545, 0.425, 0.425), (0.925, 0.400, 0.400), (0.94, 0.392, 0.392)])
        ingombro(cx - 0.29, cx + 0.29, 0.94, 1.45, cd - 0.29, cd + 0.29)
        sol(False)
        lathe(VA, cx, cd, 0, [(0.935, 0.215), (0.965, 0.222), (0.985, 0.205), (1.000, 0.178), (1.020, 0.172), (1.035, 0.190), (1.060, 0.215), (1.110, 0.262), (1.180, 0.298), (1.255, 0.312), (1.330, 0.306), (1.380, 0.296), (1.392, 0.318), (1.420, 0.334), (1.440, 0.330), (1.442, 0.290), (1.385, 0.270)], seg=26)
        for k in range(16):                                            # baccelli in basso
            a = 2 * math.pi * k / 16
            u = (math.cos(a), math.sin(a))
            tube(VA, (cx + 0.205 * u[0], 1.045, cd + 0.205 * u[1]), (cx + 0.296 * u[0], 1.215, cd + 0.296 * u[1]), 0.022, 0.034, 5)
        for l in (-1, 1):                                              # manici a testa d'ariete
            q = [("u", (l * 0.335, 0.0, 0), (0.050, 0.055, 0.050)), ("c", (l * 0.345, 0.0, 0), (l * 0.375, -0.075, 0), 0.036, 0.024)]
            q += [r for e in (-1, 1) for r in catena([(l * 0.330, 0.035, e * 0.035), (l * 0.320, 0.030, e * 0.085), (l * 0.345, -0.030, e * 0.098), (l * 0.365, -0.035, e * 0.065)], 0.019, 0.010)]
            posa(VA, S(f"vaso_ariete{l}", q, 0.010, 260, 1), cx, 1.375, cd)
        kit.cyl(TE, cx, cd, 1.38, 1.415, 0.28, seg=18)
        for _ in range(120):
            a, r = rng.uniform(0, 2 * math.pi), 0.29 * math.sqrt(rng.random())
            k, rosso = rng.uniform(0.026, 0.046), rng.random() < 0.33
            x, d, z = cx + r * math.cos(a), cd + r * math.sin(a), 1.44 + 0.085 * (1 - (r / 0.29) ** 2) + rng.uniform(-0.02, 0.02) + 0.045 * rosso
            t = [kit.P(x, z + k * 0.8, d)] + [kit.P(x + k * math.cos(b), z, d + k * math.sin(b)) for b in (a + 2 * math.pi * j / 5 for j in range(5))] + [kit.P(x, z - 0.06, d)]
            kit.add(FR if rosso else FO, t, [[0, 1 + j, 1 + (j + 1) % 5] for j in range(5)] + [[6, 1 + (j + 1) % 5, 1 + j] for j in range(5)])


def ara(sol):
    """l'ara davanti all'obelisco: gradini sfalsati, fila d'ovoli, dado con patera, teste d'ariete e festone, due rotoli in cima."""
    sol(True)
    box(GR, -1.25, 1.47, 0.20, 0.365, 0.95, 3.35)
    prism(PI, [(-0.80, 0.36), (0.97, 0.36), (0.97, 0.560), (0.37, 0.560), (0.08, 0.660), (-0.80, 0.660)], 0.95, 3.16)
    box(PI, -0.665, 0.795, 0.55, 0.770, 0.95, 3.03)
    box(PI, -0.630, 0.755, 0.765, 0.940, 0.95, 2.98)
    box(PI, 0.90, 1.42, 0.36, 0.615, 1.00, 2.62)                       # zoccolo sotto i piedi della Vittoria
    box(PI, -0.46, 0.605, 1.09, 1.885, 1.55, 2.76)
    sol(False)
    pila(PI, 0.068, 1.98, [(0.935, 0.665, 0.985), (0.975, 0.665, 0.985), (0.985, 0.625, 0.945), (1.045, 0.625, 0.945), (1.055, 0.660, 0.975), (1.090, 0.650, 0.965), (1.120, 0.565, 0.825), (1.130, 0.535, 0.785)])
    for k in range(27):                                                # ovoli
        x = -0.535 + 1.206 * k / 26
        v = [kit.P(x + a * 0.018, 1.014 + b * 0.028, 2.924 + c * 0.030) for a, b, c in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0.2, 1))]
        kit.add(PI, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    F = 2.76
    for r, u in ((0.160, 0.012), (0.095, 0.022), (0.050, 0.045), (0.022, 0.060)):       # patera
        disc(PI, 0.072, 1.580, r, F - 0.02, F + u, 24)
    scultura.arco(PI, 0.072, 1.580, 0.172, 0.172, 0.028, F - 0.01, F + 0.040, 26, 2 * math.pi)
    scultura_ara = []
    for c in (-0.355, 0.500):                                          # teste d'ariete con le corna a spirale e le bende
        scultura_ara += [("u", (c, 1.690, 0.030), (0.068, 0.075, 0.070)), ("c", (c, 1.690, 0.070), (c, 1.585, 0.100), 0.050, 0.034), ("u", (c, 1.575, 0.100), (0.036, 0.024, 0.030))]
        for l in (-1, 1):
            scultura_ara += catena([(c + l * 0.030, 1.745, 0.070), (c + l * 0.085, 1.760, 0.050), (c + l * 0.115, 1.700, 0.045), (c + l * 0.095, 1.640, 0.065), (c + l * 0.058, 1.655, 0.090), (c + l * 0.070, 1.695, 0.095)], 0.026, 0.014)
        scultura_ara += catena([(c, 1.60, 0.02), (c - 0.02, 1.42, 0.025), (c + 0.012, 1.28, 0.02), (c - 0.015, 1.15, 0.01)], 0.022, 0.030) + catena([(c + 0.042, 1.55, 0.004), (c + 0.050, 1.36, 0.006), (c + 0.040, 1.20, 0.004)], 0.016, 0.022)
    for i in range(25):                                                # festone
        t = i / 24
        x, z = -0.335 + 0.815 * t, 1.56 - 1.20 * t * (1 - t)
        for e, r in ((-0.024, 0.026), (0.024, 0.027), (0.0, 0.030)):
            scultura_ara.append(("u", (x + e * 0.4, z + e + 0.008 * math.sin(2.7 * i), 0.012 + 0.018 * math.sin(math.pi * t) + (0.015 if e == 0 else 0)), (r, r * 0.9, r)))
    posa(PI, S("ara_rilievo", scultura_ara, 0.0095, 4200, 1), 0, 0, F)
    for c in (-0.345, 0.492):                                          # rotoli: dischi con rosetta davanti, corpo che si stringe in mezzo
        prof = [(1.62, 0.098), (1.68, 0.106), (1.90, 0.080), (2.10, 0.062), (2.20, 0.062), (2.40, 0.080), (2.66, 0.104), (2.70, 0.124), (2.765, 0.124), (2.775, 0.112), (2.755, 0.100), (2.752, 0.036), (2.780, 0.026), (2.782, 0.002)]
        v, seg = [], 22
        for d, r in prof:
            v += [kit.P(c + r * math.cos(2 * math.pi * i / seg), 2.005 + r * math.sin(2 * math.pi * i / seg), d) for i in range(seg)]
        kit.add(PI, v, [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(len(prof) - 1) for i in range(seg)] + [list(range(seg)), [(len(prof) - 1) * seg + i for i in range(seg)]])
        for i in range(8):
            a = math.pi * i / 4
            tube(PI, (c + 0.030 * math.cos(a), 2.005 + 0.030 * math.sin(a), 2.752), (c + 0.094 * math.cos(a), 2.005 + 0.094 * math.sin(a), 2.752), 0.007, 0.011, 4)
        box(PI, c - 0.075, c + 0.075, 1.87, 1.92, 1.64, 2.74)


# ---- bronzo --------------------------------------------------------------------------------------------------------------
FG2 = Ricalco(ID, "fg2")                                               # la Vittoria è ricalcata su questa foto: V = un punto, W = una linea
V, W = FG2.punto, FG2.linea


def vittoria():
    """la Vittoria alata seduta all'ara: palma nella destra, elmo nella sinistra, un piede sull'elmo caduto a terra."""
    ingombro(0.62, 1.40, 0.6, 2.60, 1.85, 2.70)
    # corpo
    q = [("u", (0.87, 2.00, 2.20), (0.250, 0.200, 0.205)), ("c", (0.86, 2.08, 2.20), (0.90, 2.32, 2.21), 0.178, 0.158), ("u", (0.92, 2.45, 2.20), (0.225, 0.215, 0.165)), ("c", (0.68, 2.605, 2.17), (1.17, 2.605, 2.19), 0.092, 0.092),
         ("u", V(492, 203, 2.33), (0.092, 0.088, 0.082)), ("u", V(533, 205, 2.33), (0.090, 0.086, 0.080)), ("c", (0.965, 2.60, 2.21), (0.990, 2.86, 2.31), 0.092, 0.088), ("t", (0.955, 2.61, 2.215), (0.965, 2.71, 2.235), 0.150, 0.082)]
    sL, eL, mL = (0.615, 2.585, 2.17), V(413, 232, 2.33), V(357, 262, 2.60)
    sR, eR, mR = (1.235, 2.585, 2.19), (1.470, 2.330, 2.25), (1.425, 2.255, 2.48)
    q += [("u", sL, (0.098, 0.098, 0.095)), ("c", sL, eL, 0.088, 0.068), ("c", eL, mL, 0.066, 0.042), ("c", lerp(eL, mL, 0.1), lerp(eL, mL, 0.5), 0.070, 0.058), ("u", sR, (0.098, 0.096, 0.095)), ("c", sR, eR, 0.088, 0.068), ("c", eR, mR, 0.066, 0.046)]
    aL, gL, cL = (0.76, 1.94, 2.26), V(497, 338, 2.82), V(498, 492, 2.46)
    aR, gR, cR = (1.00, 1.94, 2.26), V(551, 352, 2.70), V(541, 492, 2.40)
    q += [("c", V(494, 350, 2.74), V(494, 425, 2.60), 0.115, 0.115), ("c", V(548, 360, 2.62), V(546, 440, 2.47), 0.110, 0.095), ("c", V(520, 335, 2.68), V(520, 435, 2.54), 0.120, 0.110), ("c", V(508, 440, 2.48), V(516, 490, 2.36), 0.130, 0.110)]     # panno teso fra le ginocchia
    q += [("c", aL, gL, 0.150, 0.110), ("c", aR, gR, 0.155, 0.112), ("c", gL, cL, 0.106, 0.066), ("c", gR, cR, 0.106, 0.066), ("u", gL, (0.108, 0.105, 0.105)), ("u", gR, (0.108, 0.108, 0.105))]
    q += [("t", (0.92, 1.95, 2.24), (0.965, 1.30, 2.36), 0.250, 0.235), ("t", (0.965, 1.40, 2.38), (0.965, 0.90, 2.30), 0.225, 0.165), ("c", (0.86, 1.80, 2.45), (0.93, 1.30, 2.55), 0.150, 0.120), ("c", (1.08, 1.80, 2.45), (1.06, 1.30, 2.48), 0.150, 0.110)]
    corpo = S("vittoria_corpo", q, 0.0165, 6500, 3)
    P = FG2.sopra(corpo)                                               # pieghe appoggiate sul corpo
    # veste: scollo, sbuffo sotto il seno, manica, pieghe del ventre
    q = []
    for pt, r0, r1 in (([(470, 172, 2.26), (487, 184, 2.36), (508, 195, 2.38), (530, 200, 2.38), (548, 196, 2.36)], 0.020, 0.016), ([(480, 172, 2.26), (498, 180, 2.34), (522, 187, 2.36), (546, 190, 2.34)], 0.016, 0.012), ([(462, 176, 2.24), (474, 196, 2.36), (486, 214, 2.42), (500, 222, 2.40)], 0.020, 0.014),
                       ([(468, 180, 2.27), (484, 196, 2.40), (500, 210, 2.42), (512, 221, 2.38)], 0.015, 0.012), ([(556, 180, 2.24), (548, 196, 2.36), (538, 212, 2.40), (526, 222, 2.38)], 0.018, 0.013), ([(454, 180, 2.22), (462, 200, 2.32), (474, 218, 2.36), (486, 226, 2.36)], 0.020, 0.015),
                       ([(464, 226, 2.28), (482, 231, 2.38), (504, 230, 2.40), (528, 228, 2.40), (548, 224, 2.34)], 0.024, 0.024), ([(466, 219, 2.28), (484, 224, 2.38), (506, 223, 2.40), (530, 221, 2.39)], 0.015, 0.015)):
        q += P(pt, r0, r1)
    for x0, x1, d0, d1 in ((470, 459, 2.30, 2.32), (478, 470, 2.36, 2.38), (487, 484, 2.385, 2.41), (497, 498, 2.39, 2.42), (506, 510, 2.39, 2.42), (516, 523, 2.385, 2.41), (527, 536, 2.37, 2.40), (538, 548, 2.34, 2.37)):
        q += P([(x0, 232, d0), ((x0 + x1) / 2 + 2 * math.sin(x0), 256, (d0 + d1) / 2), (x1, 284, d1)], 0.016, 0.020)
    q += [("u", V(446, 212, 2.24), (0.110, 0.165, 0.115))]                                                       # manica larga e floscia
    for k in range(7):
        x = 429 + 5.6 * k
        q += P([(442 + 3.0 * k, 178, 2.24), (x, 212 + 2 * k, 2.35), (x + 4 + 1.5 * k, 236 + 3.5 * math.sin(k * 1.9), 2.31)], 0.016, 0.019)
    # mantello attorno ai fianchi, pieghe in diagonale dal fianco sinistro al ginocchio destro
    for pt, r0, r1 in (([(452, 280, 2.28), (478, 285, 2.42), (508, 288, 2.46), (540, 292, 2.46), (574, 300, 2.38)], 0.036, 0.030), ([(452, 291, 2.30), (480, 293, 2.46), (512, 300, 2.54), (545, 312, 2.58), (574, 318, 2.46)], 0.032, 0.022),
                       ([(453, 299, 2.32), (482, 303, 2.52), (512, 317, 2.66), (538, 332, 2.76), (560, 338, 2.76)], 0.032, 0.020), ([(454, 307, 2.36), (484, 313, 2.62), (508, 330, 2.78), (530, 356, 2.82), (550, 378, 2.76), (566, 386, 2.62)], 0.030, 0.022),
                       ([(456, 316, 2.40), (480, 322, 2.68), (500, 338, 2.88), (516, 362, 2.90), (532, 388, 2.80), (548, 402, 2.70)], 0.028, 0.022), ([(490, 296, 2.52), (522, 318, 2.68), (548, 326, 2.72), (566, 322, 2.60)], 0.020, 0.014), ([(500, 322, 2.72), (524, 342, 2.82), (542, 362, 2.82), (558, 378, 2.72)], 0.018, 0.014),
                       ([(566, 340, 2.74), (570, 366, 2.68), (560, 392, 2.62), (562, 425, 2.54), (572, 452, 2.46)], 0.030, 0.020), ([(552, 384, 2.74), (555, 415, 2.62), (560, 450, 2.52), (568, 474, 2.44)], 0.030, 0.016), ([(545, 396, 2.70), (545, 425, 2.60), (551, 452, 2.52), (562, 466, 2.46)], 0.024, 0.014)):
        q += P(pt, r0, r1)
    for k in range(6):                                                 # sopravveste: cade dal ginocchio sinistro e finisce a orlo mosso
        x0, x1 = 466 + 10 * k, 470 + 9.6 * k
        q += P([(x0 + 2, 340 + 3 * k, 2.82 - 0.012 * k), (x0 + 4 * math.sin(k * 2.1), 382, 2.76), (x1, 424 + 7 * math.sin(k * 1.7 + 0.6), 2.70 - 0.02 * k)], 0.022, 0.032)
    q += P([(468, 420, 2.68), (482, 428, 2.70), (496, 422, 2.69), (512, 432, 2.68), (524, 426, 2.64)], 0.022)
    # sottoveste fino ai piedi
    for x0, x1, d0, d1, y1 in ((468, 482, 2.50, 2.34, 486), (476, 490, 2.60, 2.46, 494), (486, 499, 2.62, 2.50, 486), (497, 508, 2.62, 2.50, 490), (508, 517, 2.60, 2.48, 496), (520, 527, 2.58, 2.48, 498), (531, 536, 2.56, 2.48, 494), (541, 546, 2.52, 2.45, 492), (550, 555, 2.46, 2.40, 498)):
        q += P([(x0, 425, d0), ((x0 + x1) / 2 + 3 * math.sin(x0 * 1.3), 458, (d0 + d1) / 2 + 0.01), (x1, y1, d1)], 0.020, 0.028)
    for x, z in ((0.70, 0.98), (0.80, 0.93), (0.92, 0.92), (1.04, 0.92), (1.14, 0.95), (1.20, 1.05)):             # dietro: pieghe larghe, stimate
        q += catena([(x, 1.95, 2.02), (x + 0.02, 1.45, 2.06), (x * 0.6 + 0.4, z, 2.14)], 0.040, 0.050)
    vesti = S("vittoria_vesti", q, 0.0120, 9500, 1)
    # ali: spalla, penne corte, penne lunghe che scendono
    q = []
    for pt, r0, r1 in (([(528, 178, 2.06), (545, 152, 2.00), (560, 136, 1.96), (572, 138, 1.94), (586, 156, 1.92), (602, 188, 1.90), (612, 214, 1.89)], 0.046, 0.030), ([(478, 172, 2.05), (463, 152, 1.99), (448, 137, 1.95), (434, 138, 1.93), (417, 152, 1.91), (399, 182, 1.89), (388, 212, 1.88)], 0.046, 0.030)):
        q += W(pt, r0, r1)
    destra = ((142, 553, 576), (156, 548, 587), (170, 546, 594), (184, 548, 600), (198, 550, 606), (212, 552, 610), (226, 555, 613), (240, 558, 615), (254, 561, 617), (268, 564, 618), (282, 566, 620), (296, 568, 621), (310, 570, 623), (324, 572, 625), (338, 575, 626), (352, 578, 626), (366, 582, 627), (380, 590, 627), (392, 600, 626))
    sinistra = ((142, 430, 452), (156, 416, 464), (170, 407, 474), (184, 400, 478), (198, 394, 480), (212, 389, 480), (226, 386, 480), (240, 385, 480), (254, 386, 480), (268, 390, 480))
    for k in range(7):                                                 # penne basse di sinistra, appoggiate sull'ara
        q += W([(392 + 14 * k, 235, 1.92), (396 + 14 * k, 262, 1.92), (400 + 14 * k, 284 + 5 * (k % 2) + k, 1.91)], 0.036, 0.018)
    for righe in (destra, sinistra):                                   # il corpo dell'ala, sotto le penne
        for (y, x0, x1), (y2, x2, x3) in zip(righe, righe[1:]):
            q += W([(x0, y, 1.93), (x1, y, 1.90)], 0.030) + W([((x0 + x2) / 2, (y + y2) / 2, 1.93), ((x1 + x3) / 2, (y + y2) / 2, 1.90)], 0.030)
    punte = ((568, 318), (571, 344), (577, 366), (586, 384), (598, 398), (612, 410), (627, 417), (627, 390), (626, 360), (624, 332))
    for k, (x, y) in enumerate(punte):                                 # ala destra di chi guarda: dieci penne
        t = k / (len(punte) - 1)
        x0, y0 = 558 + 52 * t, 170 + 46 * t
        q += W([(x0, y0, 1.945), ((x0 + x) / 2 + 5 * (t - 0.3), (y0 + y) / 2, 1.938 + 0.010 * (k % 2)), (x, y, 1.90 + 0.020 * (k % 2))], 0.040, 0.021)
    for k in range(8):
        t = k / 7
        q += W([(554 + 50 * t, 150 + 50 * t, 1.965), (560 + 50 * t, 200 + 44 * t, 1.962), (564 + 52 * t, 246 + 26 * t, 1.950)], 0.028, 0.017)
        q += W([(470 - 70 * t, 158 + 34 * t, 1.96), (468 - 76 * t, 200 + 28 * t, 1.945), (474 - 82 * t, 236 + 18 * t, 1.93)], 0.032, 0.018)
        q += W([(468 - 72 * t, 180 + 30 * t, 1.92), (472 - 80 * t, 240, 1.905), (482 - 84 * t, 282 - 4 * t, 1.89)], 0.038, 0.016)
    ali = S("vittoria_ali", q, 0.0118, 7500, 1)
    # mani, sandali
    q = [("u", V(354, 268, 2.655), (0.058, 0.056, 0.034))]
    for k, (x0, y0, x1, y1, x2, y2) in enumerate(((349, 262, 343, 274, 345, 288), (353, 268, 349, 281, 350, 295), (358, 270, 356, 283, 357, 297), (363, 268, 363, 280, 363, 291))):
        q += W([(x0, y0, 2.68), (x1, y1, 2.715 - 0.004 * k), (x2, y2, 2.695)], 0.0205, 0.0155)
    q += W([(362, 260, 2.65), (369, 270, 2.68), (370, 281, 2.69)], 0.021, 0.016)
    q += [("u", V(596, 246, 2.50), (0.050, 0.060, 0.048))]
    for k in range(4):
        y = 236 + 7.6 * k
        q += W([(600, y, 2.51), (595, y - 1, 2.575), (586, y - 1, 2.60), (578, y, 2.585)], 0.0200, 0.0155)
    q += W([(594, 262, 2.52), (586, 270, 2.56), (576, 272, 2.565)], 0.022, 0.017)
    q += [("c", V(497, 488, 2.44), V(496, 503, 2.52), 0.058, 0.050), ("u", V(496, 508, 2.58), (0.066, 0.036, 0.105)), ("c", V(541, 488, 2.38), V(541, 500, 2.44), 0.056, 0.050)]
    q += [("u", V(488 + 5.0 * k, 509, 2.665 - 0.008 * abs(k - 1)), (0.017, 0.017, 0.026)) for k in range(4)]
    q += [("t", V(496, 515, 2.45), V(496, 518, 2.45), 0.05, 0.05)] + W([(482, 503, 2.52), (496, 499, 2.585), (510, 503, 2.52)], 0.012) + W([(484, 508, 2.60), (496, 504, 2.635), (508, 508, 2.60)], 0.011)
    mani = S("vittoria_mani", q, 0.0088, 3800, 1)
    for p in (corpo, vesti, ali, mani):
        posa(BR, p, 0, 0, 0)
    # testa: viso di una passante, capelli a onde raccolti dietro, corona d'alloro
    ce, gi, gu = (0.982, 2.975, 2.375), -24, 5
    posa(BR, testa("folla_donna_03", 0.360, gi, gu, 0, 2000), *ce)
    q = [("u", (0, 0.062, -0.030), (0.139, 0.118, 0.150)), ("u", (0, 0.010, -0.085), (0.124, 0.115, 0.100)), ("u", (0, -0.030, -0.165), (0.072, 0.068, 0.060))]
    for l in (-1, 1):
        for k in range(6):
            t = k / 5
            q += catena([(l * 0.012, 0.150 - 0.055 * t, 0.095 - 0.03 * t), (l * (0.075 + 0.010 * t), 0.118 - 0.050 * t, 0.090 - 0.045 * t), (l * 0.128, 0.050 - 0.045 * t, 0.028 - 0.040 * t), (l * (0.118 - 0.02 * t), 0.000 - 0.02 * t, -0.055 - 0.03 * t), (l * 0.05, -0.030, -0.140)], 0.019, 0.021)
    q += [("u", (0.045 * math.cos(2.4 * k), 0.165 + 0.012 * math.sin(1.9 * k), 0.02 + 0.06 * math.sin(2.4 * k)), (0.034, 0.028, 0.034)) for k in range(6)]
    posa(BR, gira(S("vittoria_capelli", q, 0.0095, 2400, 1), gi, gu), *ce, 1.05)
    v, f = [], []
    for l in (-1, 1):                                                  # foglie d'alloro, che si drizzano sopra la fronte
        for k in range(8):
            a = math.radians(78 - 24 * k)
            for g, e in ((0.030, 0.012), (-0.004, 0.030)):
                c = np.array((l * 0.145 * math.cos(a), 0.118 - 0.012 * k + g, -0.022 + 0.155 * math.sin(a)))
                t = np.array((-l * 0.070 * math.sin(a), 0.036 + 0.030 * (k < 2), 0.070 * math.cos(a)))
                w = np.array((0.0, 0.024, 0.0)) if k > 1 else np.array((l * 0.022, 0.008, 0.0))
                n = np.array((l * math.cos(a), 0.25, math.sin(a))) * (0.016 + e)
                o = len(v)
                v += [tuple(c), tuple(c + t * 0.5 - w + n * 0.5), tuple(c + t + n), tuple(c + t * 0.5 + w + n * 0.5), tuple(c + t * 0.5 + n), tuple(c + t * 0.5 - n * 0.4)]
                f += [[o, o + 1, o + 4], [o + 1, o + 2, o + 4], [o + 2, o + 3, o + 4], [o + 3, o, o + 4], [o, o + 5, o + 1], [o + 1, o + 5, o + 2], [o + 2, o + 5, o + 3], [o + 3, o + 5, o]]
    posa(BR, gira((v, f), gi, gu), *ce)
    # elmo tenuto dalla sinistra: guscio con la bocca verso chi guarda, falda, cresta
    def guscio(cx, cz, cd, rx, rz, h, giro, giu, piega=0.0):
        """elmo a coppa con la bocca in avanti: un guscio chiuso (dentro, orlo, fuori) e il fondo scuro."""
        prof, n = [(-0.62, 0.02), (-0.60, 0.40), (-0.40, 0.74), (-0.12, 0.90), (0.0, 0.98), (0.025, 1.12), (-0.02, 1.14), (-0.06, 1.03), (-0.45, 0.92), (-0.75, 0.68), (-0.93, 0.38), (-1.0, 0.02)], 26
        v = [(rx * r * math.cos(2 * math.pi * i / n), rz * r * math.sin(2 * math.pi * i / n), h * d) for d, r in prof for i in range(n)]
        f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]
        posa(BR, gira((v, f), giro, giu, piega), cx, cz, cd)
        e = [(rx * r * math.cos(2 * math.pi * i / n), rz * r * math.sin(2 * math.pi * i / n), h * d) for d, r in ((-0.58, 0.45), (-0.30, 0.80), (-0.26, 0.80)) for i in range(n)]
        posa(BF, gira((e, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in (0, 1) for i in range(n)] + [list(range(n)), [2 * n + i for i in range(n)]]), giro, giu, piega), cx, cz, cd)
    x, z, d = V(565, 235, 2.60)
    guscio(x, z, d, 0.150, 0.200, 0.235, -36, 6, 10)
    q = [("c", (0.165 * math.cos(a), 0.225 * math.sin(a), -0.05 - 0.05 * math.sin(a)), (0.165 * math.cos(b), 0.225 * math.sin(b), -0.05 - 0.05 * math.sin(b)), 0.024, 0.024) for a, b in ((math.radians(20 + 14 * k), math.radians(34 + 14 * k)) for k in range(10))]
    posa(BR, gira(S("vittoria_cresta", q, 0.011, 700, 1), -36, 6, 10), x, z, d)
    # elmo caduto, sotto il piede
    x, z, d = V(541, 527, 2.40)
    guscio(x, z, d, 0.110, 0.128, 0.250, 22, -4, -14)
    q = [("c", (-0.02, 0.105, -0.02), (-0.02, 0.120, -0.20), 0.034, 0.030), ("c", (-0.12, -0.06, -0.05), (-0.16, -0.10, 0.02), 0.030, 0.016), ("u", (-0.12, 0.02, -0.14), (0.12, 0.10, 0.12))]
    posa(BR, gira(S("elmo_terra", q, 0.012, 600, 1), 22, -4, -14), x, z, d)
    # palma: costola e foglioline
    costola = [V(*q) for q in ((330, 266, 2.690), (344, 268, 2.735), (357, 284, 2.785), (369, 306, 2.818), (378, 334, 2.832), (381, 364, 2.832), (377, 394, 2.828), (368, 418, 2.822))]
    for a, b in zip(costola, costola[1:]):
        tube(BP, a, b, 0.015, 0.013, 6)
    rng = random.Random(3)
    n = 46
    for k in range(n):
        t = k / (n - 1) * (len(costola) - 1.001)
        i = int(t)
        c, e = lerp(costola[i], costola[i + 1], t - i), np.array(costola[i + 1]) - np.array(costola[i])
        e /= np.linalg.norm(e)
        l = np.array((e[1], -e[0], 0.0))                               # di lato, nel piano della faccia dell'ara
        u = k / (n - 1)
        for s, lung in ((-1, 0.165 if u < 0.16 else 0.085 + 0.05 * u), (1, 0.14 + 0.20 * math.sin(math.pi * min(1, u * 0.95 + 0.08)) if u > 0.08 else 0.12)):
            v = l * s * (0.95 if s > 0 else 0.72) * (1 - 0.45 * u) + e * (0.55 + 0.45 * u)
            v /= np.linalg.norm(v)
            b = np.array(c) + v * lung * rng.uniform(0.88, 1.08) + np.array((0, -0.10 * lung, rng.uniform(-0.004, 0.016)))
            foglia(BP, c, b, 0.0155, (0, 0.05, 1), 0.012)


# ---- texture ---------------------------------------------------------------------------------------------------------------
def texture():
    rng = np.random.default_rng(1928)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        A = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (A(0, 0) * (1 - fx) + A(1, 0) * fx) * (1 - fy) + (A(0, 1) * (1 - fx) + A(1, 1) * fx) * fy

    def lava(nome, licheni, forza=0.055):
        """pietra scura a grana grossa: puntini, aloni, colature verticali, licheni chiari a chiazze."""
        def f(u, v):
            n = 256
            t = 1 + morbido(n, 5, 4) * forza + morbido(n, 22, 7) * forza * 0.7 + morbido(n, 60, 60) * 0.05 + rng.uniform(-0.085, 0.085, (n, n))
            t = np.array(kit.COLORS[nome]) * t[..., None]
            l = np.clip((morbido(n, 100, 90) + 0.6 * morbido(n, 9, 7) - (1.02 - licheni)) * 1.8, 0, 1)[..., None] * 0.50
            return t * (1 - l) + np.array((0.720, 0.700, 0.620)) * l
        return f

    def lastre(u, v):
        """tre lastre affiancate (vedi volta): due colonne di righe rotte, niente nomi veri."""
        n = 256
        t = np.array(kit.COLORS[LA]) * (1 + morbido(n, 9, 5) * 0.035 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
        px, py = np.meshgrid(np.arange(n), np.arange(n))
        c, x = px // 85, (px % 85) / 85
        riga, k = py % 5, py // 5
        nome, cogn = rng.uniform(0.26, 0.42, (60, 4)), rng.uniform(0.60, 0.86, (60, 4))
        q = np.clip(k, 0, 59), np.clip(c, 0, 3)
        scritto = (riga > 0) & (riga < 4) & (py > 12) & (py < 243) & (((x > 0.09) & (x < 0.16)) | ((x > 0.20) & (x < nome[q])) | ((x > 0.47) & (x < cogn[q])))
        return np.where((scritto & (rng.random((n, n)) < 0.55))[..., None], t * 0.62, t)

    def bronzo(nome, chiaro):
        def f(u, v):
            t = np.ones((256, 256, 3)) * np.array(kit.COLORS[nome])
            r = morbido(256, 58, 10) * 0.45 + morbido(256, 26, 9) * 0.45 + morbido(256, 7, 6) * 0.45 + rng.uniform(-0.22, 0.22, (256, 256))
            q = np.clip(0.30 + r * 0.65, 0, 1)[..., None]
            t = t * (1 - q) + t * np.array((1.14, 1.20, 1.10)) * q
            c = np.clip(morbido(256, 34, 11) * 1.1 + morbido(256, 9, 7) * 0.5 - 0.40, 0, 0.50)[..., None] * chiaro
            return (t * (1 - c) + np.array((0.560, 0.610, 0.510)) * c) * (1 + rng.uniform(-0.05, 0.05, (256, 256)))[..., None]
        return f

    liscio = lambda nome, a: lambda u, v: np.array(kit.COLORS[nome]) * (1 + morbido(256, 6, 6) * a + morbido(256, 30, 30) * a + rng.uniform(-0.03, 0.03, (256, 256)))[..., None]
    fai = lambda nome, f: dipingi(nome, 256, f, "lecce_cad_" + nome.split("_", 1)[1])
    # tinte unite: anche loro con una texture piccola, se no il colore è preso come lineare e viene molto più chiaro
    piccola = lambda m: dipingi(m, 32, lambda u, v: np.array(kit.COLORS[m]) * (1 + rng.uniform(-0.07, 0.07, (32, 32)))[..., None], "lecce_cad_" + m.split("_", 1)[1])
    return {PI: fai(PI, lava(PI, 0.22)), GR: fai(GR, lava(GR, 0.38)), LA: fai(LA, lastre), SE: fai(SE, liscio(SE, 0.07)), VA: fai(VA, liscio(VA, 0.05)), BR: fai(BR, bronzo(BR, 1.0)), BP: fai(BP, bronzo(BP, 0.9)),
            **{m: piccola(m) for m in (SO, BF, GV, GM, TE, FO, FR)}}


def volta(ob):
    """ogni lastra prende per intero uno dei tre disegni affiancati nella texture."""
    me = ob.data
    uv, k = me.uv_layers[0].data, me.materials.find(LA)
    for p in me.polygons:
        if p.material_index != k:
            continue
        cx = abs(p.center.x)
        n = int((cx - 1.42) // 0.630)
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            x = c.x - (1.485 + 0.630 * n) if p.center.x > 0 else c.x + 1.985 + 0.630 * n
            uv[li].uv = ((n + (p.center.x < 0)) % 3 * 85 / 256 + min(1, max(0, x / 0.50)) * 85 / 256, (c.z - 1.485) / 1.53)


def main():
    bozza, pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    terra(sol)
    muro(sol)
    avancorpi(sol)
    obelisco(sol)
    globo()
    ara(sol)
    vasi(sol)
    if not pietra:
        vittoria()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not pietra:
        patina(ob, BR)
    volta(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.14                                              # anche da lontano la Vittoria tiene testa, mani e ali
    ob["lod1_fermi"] = ",".join((LA, SO))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
