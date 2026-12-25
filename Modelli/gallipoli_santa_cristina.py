"""
Cappella di Santa Cristina a Gallipoli, sul porto vicino alla Fontana Greca, com'è oggi: una scatola bianca col muro di facciata dritto
più alto del tetto di coppi, cimasa di tufo, pilastrino sopra una base a volute, frontoncino consumato e porta di legno coi quadrifogli.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_santa_cristina.blend --python Modelli/gallipoli_santa_cristina.py [-- bozza]
    blender -b Modelli/gallipoli_santa_cristina.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto con la macchina ricostruita, larghezza e profondità da carta e foto aerea (Tools/sorgenti/gallipoli_santa_cristina/misure.json). LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse del muro, positivo a destra di chi guarda), d verso la piazza (0 = filo della facciata), z dal terreno del gioco
nel punto del luogo; le altezze lette sulla foto partono dalla piazza davanti alla porta, che qui sta a ZB.
"""
import json
import math
import os
import random
import sys

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import leuca_pia as lpi  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from kit import ball, box, lathe, prism, tube  # noqa: E402
from leuca_daniele import lato, piana  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, nastro, solido  # noqa: E402

ID = "gallipoli_santa_cristina"
N, FILE = "gsc_", "gallipoli_sc_"
LAT = (-1, 1)
MU, TU, PI, LE, NE, CP, CT, FE, PN, TG, SA, RO, AZ = (N + n for n in (
    "intonaco", "tufo", "palle", "legno", "nero", "coppi", "coppi_lontani", "ferro", "pannello", "targa", "soglia", "maiolica_rossa", "maiolica_azzurra"))
TUF, LEF = N + "tufo_fine", N + "legno_fine"
GEMELLI = {TUF: TU, LEF: LE}                                # spariscono da lontano insieme ai coppi veri
kit.COLORS.update({
    MU: (0.830, 0.815, 0.790), TU: (0.590, 0.415, 0.255), PI: (0.690, 0.625, 0.530), LE: (0.275, 0.142, 0.066), NE: (0.012, 0.010, 0.010), CP: (0.560, 0.430, 0.310), CT: (0.500, 0.390, 0.290),
    FE: (0.022, 0.022, 0.026), PN: (0.780, 0.780, 0.770), TG: (0.590, 0.500, 0.370), SA: (0.560, 0.470, 0.360), RO: (0.620, 0.170, 0.150), AZ: (0.160, 0.430, 0.560)})
kit.TILE.update({MU: 5.0, TU: 1.8, PI: 1.2, LE: 0.9, NE: 1.0, CP: 1.4, CT: 2.6, FE: 1.0, PN: 0.52, TG: 1.0, SA: 1.4, RO: 0.4, AZ: 0.4})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


def _punto(x, z, d):
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z


# ---- misure --------------------------------------------------------------------------------------------------------------------------------
W, DR, SF = 2.42, -5.90, 0.45                               # mezza larghezza, retro, spessore del muro di facciata
ZB = round(terra(0.0, 0.3), 3)                              # piazza davanti alla porta
ZT, ZC = ZB + 3.99, ZB + 4.15                               # sotto e sopra la cimasa
ZG, ZK = ZB + 3.17, ZB + 3.93                               # gronda e colmo del tetto
PX, PW, PZ, PS, PD = 0.302, 0.496, 2.144, 0.12, -0.21       # porta: asse, mezza luce, architrave, soglia, rientro
TX, FX = 0.235, 0.285                                       # assi del frontoncino e del pilastrino
FONDO = -1.2


def muri():
    with lato((-W, 0.0), (W, 0.0)) as m:
        solido(MU, rett(-m, m, FONDO, ZT + 0.02), [(rett(PX - PW, PX + PW, ZB + 0.01, ZB + PZ), PD - 0.03)], -SF, 0.0)
    for s in LAT:                                           # fianchi: lisci
        a, b = ((-W, DR), (-W, -SF + 0.01)) if s < 0 else ((W, -SF + 0.01), (W, DR))
        with lato(a, b) as m:
            solido(MU, rett(-m, m, FONDO, ZG + 0.02), [], -0.35, 0.0)
    with lato((W, DR), (-W, DR)) as m:                      # retro a capanna
        prism(MU, [(-m, FONDO), (m, FONDO), (m, ZG + 0.02), (0.0, ZK - 0.03), (-m, ZG + 0.02)], -0.35, 0.0)
    # cimasa di tufo, consumata: due filari appena sporgenti e il dorso smussato
    g = [(0.2, -SF), (-W, -SF), (-W, 0.0), (W, 0.0), (W, -SF), (0.2, -SF)]
    corsa(TU, g, [(0.0, ZT), (0.020, ZT + 0.010), (0.026, ZT + 0.075), (0.012, ZT + 0.085), (0.030, ZT + 0.095), (0.036, ZT + 0.135), (0.0, ZC), (-0.10, ZC + 0.014)], -0.23)
    caso = random.Random(11)                                # tegole rotte murate sul dorso
    x = -W + 0.02
    while x < W - 0.1:
        l = caso.uniform(0.16, 0.34)
        if not FX - 0.45 < x + l / 2 < FX + 0.45:
            box(TUF, x, min(W, x + l - 0.02), ZC - 0.01, ZC + caso.uniform(0.012, 0.030), -SF + 0.06, caso.uniform(-0.03, 0.012))
        x += l


def tetto():
    """due falde di coppi veri: file di coperte bombate sopra i canali; da lontano due piani."""
    caso = random.Random(5)
    d0, d1 = DR - 0.10, -SF + 0.01
    for s in LAT:
        eave, alto = W + 0.10, ZG - 0.02
        lung = math.hypot(eave, ZK - alto)
        ux, uz = -s * eave / lung, (ZK - alto) / lung       # verso il colmo
        nx, nz = s * abs(uz), abs(ux)                       # normale in fuori
        def pt(t, h, d):
            return kit.P(s * eave + ux * t + nx * h, alto + uz * t + nz * h, d)
        v = [pt(0, 0.012, d0), pt(0, 0.012, d1), pt(lung, 0.012, d1), pt(lung, 0.012, d0), pt(0, -0.07, d0), pt(0, -0.07, d1), pt(lung, -0.07, d1), pt(lung, -0.07, d0)]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [2, 6, 7, 3], [0, 3, 7, 4], [1, 5, 6, 2]]
        kit.add(CT, v, f if s > 0 else [q[::-1] for q in f])
        n = 27
        w = (d1 - d0) / n
        righe = 7
        for i in range(n):
            c0 = d0 + w * (i + 0.5)
            for r in range(righe):
                t0, t1 = lung * r / righe - (0.03 if r == 0 else 0.0), lung * (r + 1) / righe + 0.045
                c, a, b = c0 + caso.uniform(-0.010, 0.010), 0.068 + caso.uniform(-0.004, 0.004), 0.054
                v = [pt(t0, 0.006 + (0.030 + 0.068 * math.sin(k)) , c + a * math.cos(k)) for k in (math.pi * j / 4 for j in range(5))]
                v += [pt(t1, 0.006 + (0.008 + 0.054 * math.sin(k)), c + b * math.cos(k)) for k in (math.pi * j / 4 for j in range(5))]
                q = [[j, j + 1, j + 6, j + 5] for j in range(4)] + [[4, 3, 2, 1, 0]]
                kit.add(CP, v, q if s > 0 else [e[::-1] for e in q])
    n = 14                                                  # coppi di colmo
    for i in range(n):
        a, b = d0 + (d1 - d0) * i / n - 0.03, d0 + (d1 - d0) * (i + 1) / n
        r0, r1 = 0.115, 0.095
        v = [kit.P(r * math.cos(k), ZK + 0.005 + r * math.sin(k), d) for r, d in ((r0, a), (r1, b)) for k in (math.pi * j / 5 for j in range(6))]
        kit.add(CP, v, [[j, j + 1, j + 7, j + 6] for j in range(5)] + [[5, 4, 3, 2, 1, 0]])
    prism(CP, [(-0.10, ZK - 0.12), (0.10, ZK - 0.12), (0.075, ZK + 0.045), (-0.075, ZK + 0.045)], d0 + 0.02, d1)      # malta del colmo


def frontoncino():
    z, m = ZB, 0.735                                        # base, mezza larghezza al muro
    corsa(TU, [(TX - m, -0.02), (TX - m, 0.0), (TX + m, 0.0), (TX + m, -0.02)], [(0.0, z + 2.395), (0.045, z + 2.405), (0.060, z + 2.440), (0.095, z + 2.455), (0.120, z + 2.500), (0.165, z + 2.520), (0.172, z + 2.560), (0.0, z + 2.575)], -0.08)
    e, a, t = m + 0.172, z + 2.950, z + 2.545
    def falda(giu, su, d0, d1, mat, stacco=0.0):
        """fascia inclinata sui due lati, con la punta in mezzo."""
        x = e - stacco
        k = (a - t) / e
        prism(mat, [(TX - x, a - k * x - giu), (TX, a - giu), (TX + x, a - k * x - giu), (TX + x, a - k * x - su), (TX, a - su), (TX - x, a - k * x - su)], d0, d1)
    falda(0.050, 0.0, -0.05, 0.172, TU), falda(0.090, 0.045, -0.05, 0.130, TU, 0.05), falda(0.125, 0.085, -0.05, 0.075, TUF, 0.16)
    prism(TU, [(TX - 0.62, z + 2.56), (TX + 0.62, z + 2.56), (TX, z + 2.85)], -0.05, 0.022)
    prism(TUF, [(TX + 0.02, z + 2.57), (TX + 0.50, z + 2.57), (TX + 0.02, z + 2.80)], 0.0, 0.040)      # la lastra di destra e' piu' in fuori
    caso = random.Random(3)
    for k in range(9):                                      # pietra mangiata dal salmastro
        x = TX - 0.50 + 0.055 * k
        box(TUF, x, x + 0.05, z + 2.565, z + 2.565 + min(0.05 + 0.03 * k, 0.2) * caso.uniform(0.5, 1.0), 0.0, caso.uniform(0.028, 0.050))


def pilastrino():
    """base a volute col pilastrino e la corona di foglie, al centro della cimasa."""
    z, x, d0, d1 = ZC - 0.01, FX, -0.36, -0.10
    s1 = [(0.36, 0.0), (0.345, 0.05), (0.265, 0.10), (0.232, 0.17), (0.205, 0.26), (0.170, 0.34), (0.115, 0.40), (0.075, 0.415)]
    prism(PI, [(x - a, z + b) for a, b in s1] + [(x + a, z + b) for a, b in s1[::-1]], d0, d1)
    for s in LAT:                                           # riccioli
        lathe_(x + s * 0.295, z + 0.085, 0.088, d0 - 0.015, d1 + 0.030)
        nastro(PI, [(x + s * (0.285 + 0.050 * math.cos(k) * (1 - k / 14)), z + 0.085 + 0.050 * math.sin(k) * (1 - k / 14)) for k in (0.6 * j for j in range(15))], 0.020, d1 + 0.02, d1 + 0.048)
        nastro(PI, [(x + s * 0.24, z + 0.17), (x + s * 0.195, z + 0.21), (x + s * 0.165, z + 0.29), (x + s * 0.120, z + 0.35), (x + s * 0.060, z + 0.345), (x + s * 0.045, z + 0.31), (x + s * 0.075, z + 0.295)], 0.034, d1 - 0.01, d1 + 0.030)
        nastro(PI, [(x + s * 0.21, z + 0.05), (x + s * 0.13, z + 0.045), (x + s * 0.10, z + 0.09), (x + s * 0.14, z + 0.13), (x + s * 0.175, z + 0.10)], 0.030, d1 - 0.01, d1 + 0.034)
    ball(PI, x, z + 0.225, d1 - 0.005, 0.052, seg=8), ball(PI, x, z + 0.115, d1 - 0.010, 0.045, seg=8)
    box(TU, x - 0.066, x + 0.066, z + 0.40, z + 0.715, -0.295, -0.163)
    c = z + 0.795                                           # corona: foglie a raggiera davanti e dietro
    for k in range(9):
        a = math.pi * (-0.30 + 1.60 * k / 8)
        p, q = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        r = 0.112 if k % 2 == 0 else 0.095
        prism(TU, [(x + p[0] * u + q[0] * w, c + p[1] * u + q[1] * w) for u, w in ((0.02, -0.026), (0.065, -0.030), (r, 0.0), (0.065, 0.030), (0.02, 0.026))], -0.275, -0.183)
    lathe(TU, x, -0.229, c - 0.085, [(0.0, 0.066), (0.02, 0.092), (0.045, 0.080), (0.10, 0.072), (0.145, 0.040)], seg=8)


def lathe_(x, z, r, d0, d1, n=12):
    prism(PI, [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], d0, d1)


def quadrifoglio(x, z, r):
    """contorno a quattro lobi."""
    out = []
    for q in range(4):
        cx, cz = x + 0.55 * r * math.cos(math.pi * q / 2), z + 0.55 * r * math.sin(math.pi * q / 2)
        for k in range(7):
            a = math.pi * q / 2 + math.radians(-100 + 200 * k / 6)
            out.append((cx + 0.45 * r * math.cos(a), cz + 0.45 * r * math.sin(a)))
    return out


def porta():
    z0, z1, d = ZB + PS, ZB + PZ - 0.004, PD
    box(LE, PX - PW, PX + PW, z0 - 0.02, z1, d - 0.05, d)
    for s in LAT:
        c = PX + s * 0.250
        for a, b in ((0.085, 0.725), (0.865, 1.180), (1.305, 1.960)):      # tre specchi con la cornice dagli angoli rientrati
            x0, x1, q0, q1, n = c - 0.178, c + 0.178, z0 + a, z0 + b, 0.045
            g = [(x0 + n, q0), (x1 - n, q0), (x1 - n, q0 + n * 0.6), (x1, q0 + n), (x1, q1 - n), (x1 - n, q1 - n * 0.6), (x1 - n, q1), (x0 + n, q1), (x0 + n, q1 - n * 0.6), (x0, q1 - n), (x0, q0 + n), (x0 + n, q0 + n * 0.6), (x0 + n, q0)]
            nastro(LEF, g, 0.030, d - 0.01, d + 0.022)
            box(LEF, x0 + 0.055, x1 - 0.055, q0 + 0.055, q1 - 0.055, d - 0.01, d + 0.010)
        solido(NE, quadrifoglio(c, z0 + 1.632, 0.120), [], d - 0.01, d + 0.0135)
        box(LE, *sorted((PX + s * PW, PX + s * (PW - 0.035))), z0 - 0.02, z1, d - 0.02, d + 0.012)
    box(LEF, PX - 0.035, PX + 0.012, z0, z1, d - 0.01, d + 0.030)          # battuta
    box(NE, PX + 0.0, PX + 0.004, z0, z1, d, d + 0.031)
    ball(NE, PX - 0.055, z0 + 1.00, d + 0.035, 0.022, seg=8), box(NE, PX - 0.155, PX - 0.09, z0 + 1.20, z0 + 1.27, d, d + 0.018)
    box(SA, PX - PW - 0.02, PX + PW + 0.05, ZB - 0.3, ZB + PS - 0.006, PD - 0.02, 0.055)


def palle():
    """due palle di pietra sui conci, agli spigoli."""
    for x, d in ((-2.30, 0.27), (2.36, 0.27)):
        z = terra(x, d)
        r = 0.205
        g = [(x - r, d - r + 0.03), (x - r + 0.03, d - r), (x + r - 0.03, d - r), (x + r, d - r + 0.03), (x + r, d + r - 0.05), (x + r - 0.05, d + r), (x - r + 0.05, d + r), (x - r, d + r - 0.05)]
        scultura.lastra(SA, g[::-1], z - 0.4, z + 0.335)
        lathe(SA, x, d, z + 0.32, [(0.0, 0.14), (0.035, 0.11)], seg=10)
        c = z + 0.335 + 0.205
        lathe(PI, x, d, c - 0.215, [(0.215 * (1 - math.cos(t)), 0.215 * math.sin(t)) for t in (math.pi * i / 9 for i in range(1, 9))], seg=16)


def leggio():
    """pannello turistico con sotto la targa di pietra e il tondo di maiolica: scritte solo accennate."""
    p, q = (-3.45, 1.06), (-2.90, 1.02)
    z = terra(-3.2, 1.0)
    with lato(p, q) as m:
        for s in LAT:
            x = s * m
            for a, b in (((z - 0.3, 0.0), (z + 1.05, 0.0)), ((z + 1.05, 0.0), (z + 1.37, -0.17)), ((z + 1.37, -0.17), (z + 1.33, -0.20))):
                tube(FE, (x, a[0], a[1]), (x, b[0], b[1]), 0.021, seg=6)
        for a, b in ((z + 1.06, 0.0), (z + 1.365, -0.168)):
            tube(FE, (-m, a, b), (m, a, b), 0.013, seg=5)
        v = [kit.P(x, z + h, d) for h, d in ((1.075, 0.004), (1.350, -0.144)) for x in (-m + 0.022, m - 0.022)]
        w = [kit.P(x, z + h, d) for h, d in ((1.069, -0.010), (1.343, -0.158)) for x in (-m + 0.022, m - 0.022)]
        kit.add(PN, v + w, [[0, 1, 3, 2], [6, 7, 5, 4], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
        for k in range(8):                                  # righe grigie, niente testo
            t = 0.16 + 0.095 * k
            h, d = 1.075 + 0.275 * (1 - t), 0.004 - 0.148 * (1 - t)
            l = (m - 0.06) * (0.55 if k == 0 else 1.0 if k % 3 else 0.9)
            y = [kit.P(x, z + h + e, d + 0.003 - 0.54 * e) for e in (0.0, 0.007) for x in (-m + 0.055, -m + 0.055 + 2 * l)]
            kit.add(FE, y, [[0, 1, 3, 2]])
        box(FE, -m, m, z + 0.77, z + 0.92, -0.012, 0.004)
        g = [(-m + 0.03, z + 0.52), (m - 0.03, z + 0.52), (m - 0.03, z + 0.74), (m - 0.015, z + 0.78), (0.14, z + 0.86), (0.075, z + 0.915), (0.0, z + 0.930), (-0.075, z + 0.915), (-0.14, z + 0.86), (-m + 0.015, z + 0.78), (-m + 0.03, z + 0.74)]
        prism(TG, g, -0.01, 0.035)
        for k, l in enumerate((0.15, 0.17, 0.16, 0.12)):
            box(SA, -l, l, z + 0.685 - 0.040 * k, z + 0.697 - 0.040 * k, 0.03, 0.0385)
        o = lambda r, e=1.25, cz=z + 0.815: [(r * math.cos(2 * math.pi * k / 14), cz + r * e * math.sin(2 * math.pi * k / 14)) for k in range(14)]
        prism(AZ, o(0.066), 0.03, 0.044), prism(RO, o(0.030, 1.5, z + 0.800), 0.04, 0.048), prism(TG, o(0.016, 1.1, z + 0.852), 0.04, 0.049)


def masse():
    """collisioni: pochi blocchi."""
    def f():
        box(MU, -W, W, FONDO, ZC, -SF, 0.0), box(MU, -W, W, FONDO, ZG, DR, -SF)
        prism(MU, [(-W - 0.1, ZG), (W + 0.1, ZG), (0.0, ZK + 0.08)], DR - 0.1, -SF)
        box(SA, PX - PW - 0.02, PX + PW + 0.05, ZB - 0.3, ZB + PS - 0.006, -0.05, 0.055)
        box(TU, TX - 0.85, TX + 0.85, ZB + 2.42, ZB + 2.70, -0.05, 0.16)
        for x, d in ((-2.30, 0.27), (2.36, 0.27)):
            box(PI, x - 0.21, x + 0.21, terra(x, d) - 0.4, terra(x, d) + 0.72, d - 0.21, d + 0.21)
        with lato((-3.45, 1.06), (-2.90, 1.02)) as m:
            box(FE, -m - 0.02, m + 0.02, terra(-3.2, 1.0) - 0.3, terra(-3.2, 1.0) + 1.35, -0.12, 0.03)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
def tetto_dipinto(seme):
    """falda vista da lontano: file di coppi con l'ombra dei canali."""
    n, rng = 128, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    file, righe = 13, 7
    onda = 0.58 + 0.50 * np.abs(np.sin(math.pi * file * x / n))
    c = rng.random((righe, file))[y * righe // n, x * file // n][..., None]
    base = np.where(c < 0.30, (0.420, 0.330, 0.250), np.where(c < 0.62, (0.560, 0.450, 0.330), (0.610, 0.480, 0.350)))
    return base * (onda * np.where(y * righe % n < 14, 0.72, 1.0) + rng.uniform(-0.04, 0.04, (n, n)))[..., None]


FERMI = (MU, TU, PI, LE, NE, CT, FE, PN, TG, SA, RO, AZ)
VIA = (TUF, LEF, CP)


def main():
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gbt.FILE = ldn.FILE = lpi.FILE = FILE
    kit.start()
    kit.set_frame((-W, -5.0), (W, -5.0))
    sol = scultura.collisioni_inizio()
    sol(False)
    prima = 0
    for f in (muri, tetto, frontoncino, pilastrino, porta, palle, leggio, masse):
        f()
        n = sum(len(q) - 2 for p in kit.parts.values() for q in p[1])
        if bozza:
            print("pezzo", f.__name__, n - prima)
        prima = n
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"], ob["lod1_via"] = 0.05, ",".join(FERMI), ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-6.0, tieni=lambda c: c.z > ZC - 0.02 or (abs(c.x) < 0.2 and c.y > -4.6 and c.z > ZK - 0.1)))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1865, {NE: r(0.05, 0.0), FE: r(0.10, 0.01), PN: r(0.03, 0.0), RO: r(0.12, 0.0), AZ: r(0.14, 0.0)})
    img[MU] = pietra(MU, 201, 0.012, (((0.855, 0.843, 0.820), 0.26), ((0.785, 0.765, 0.735), 0.16)), 0.0006)
    img[TU] = pietra(TU, 202, 0.110, (((0.700, 0.520, 0.340), 0.34), ((0.400, 0.265, 0.160), 0.34)), 0.05)
    img[PI] = pietra(PI, 203, 0.075, (((0.780, 0.725, 0.640), 0.34), ((0.520, 0.440, 0.345), 0.30)), 0.03)
    img[SA] = pietra(SA, 204, 0.090, (((0.680, 0.590, 0.470), 0.32), ((0.430, 0.330, 0.230), 0.34)), 0.05)
    img[TG] = pietra(TG, 205, 0.050, (((0.660, 0.575, 0.440), 0.30), ((0.500, 0.410, 0.290), 0.24)), 0.02)
    img[LE] = pietra(LE, 206, 0.110, (((0.360, 0.195, 0.092), 0.34), ((0.170, 0.084, 0.042), 0.30)), 0.0)
    img[CP] = pietra(CP, 207, 0.120, (((0.660, 0.545, 0.410), 0.34), ((0.380, 0.290, 0.215), 0.36)), 0.03)
    img[CT] = gbt.salva(CT, np.clip(tetto_dipinto(208), 0, 1), FILE)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(max(-14, min(14, x)), min(9, d)) + 1.6) for x in (-9, -6, -4, -2.5, -1, 0.3, 1.5, 3, 5, 8) for d in (1.5, 3, 5, 9)] + [(s * k, d, 1.7) for s in LAT for k in (3.6, 5, 8) for d in (0.6, -1.5, -3.5, -5.5, -8)]
    p += [(x, d, 1.6) for x in (-6, -3, 0, 3, 6) for d in (-7.2, -9, -12)] + [(x, d, h) for x, d, h in ((0, 6, 6), (-5, 5, 6), (5, 5, 6), (-7, -3, 7), (7, -3, 7), (0, -11, 7), (0, -3, 16), (-6, -9, 6), (6, -9, 6), (0.3, 0.9, 0.9), (0.3, 1.2, 0.5))]
    p += [(-3.2, 1.9, 1.5), (-3.2, 0.4, 1.4), (-2.6, 1.7, 1.2), (-3.9, 1.7, 1.2), (-0.8, 2.2, 5.2), (1.4, 2.2, 5.2), (0.3, -2.0, 6.0)]
    return [(x, -5 - d, z) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
