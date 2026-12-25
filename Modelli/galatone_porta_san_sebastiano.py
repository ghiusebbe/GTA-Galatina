"""
Porta San Sebastiano a Galatone (1748), com'è oggi: muro di conci caldi con quattro mezze colonne su piedistalli, cornicione che al centro si
piega ad arco sopra tre stemmi, pinnacoli, statua del santo in cima e passaggio voltato che si allarga verso il centro storico.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatone_porta_san_sebastiano.blend --python Modelli/galatone_porta_san_sebastiano.py [-- bozza]
    blender -b Modelli/galatone_porta_san_sebastiano.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto con le macchine ricostruite insieme, scala da carta e foto aerea (Tools/sorgenti/galatone_porta_san_sebastiano/misure.json).
Unità: metri; x lungo la facciata (0 = asse dell'arco, positivo a destra di chi guarda), d verso la piazza (0 = filo del muro), z dal terreno del gioco
nel punto del luogo; le altezze lette sulle foto partono dal marciapiede davanti alla porta, che qui sta a ZB.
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
import statue  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import leuca_pia as lpi  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from kit import ball, box, lathe, prism, tube  # noqa: E402
from leuca_daniele import lato  # noqa: E402
from scultura import corsa, lastra, nastro, onda, solido  # noqa: E402

ID = "galatone_porta_san_sebastiano"
N, FILE = "gps_", "galatone_ps_"
LAT = (-1, 1)
CA, CR, CB, CO, CC, CN, PV, ST, SE, MA, LE, FE, BA, CD, IN, LU = (N + n for n in (
    "conci", "conci_rosa", "conci_base", "colonne", "cornici", "cornici_scure", "volta", "stucco", "stemmi", "marmo", "legno", "ferro", "marciapiede", "cordolo", "retro", "lastra"))
SEF, CCF, CBF = N + "stemmi_fini", N + "cornici_fini", N + "conci_base_fini"
GEMELLI = {SEF: SE, CCF: CC, CBF: CB}                       # spariscono da lontano
kit.COLORS.update({
    CA: (0.665, 0.520, 0.365), CR: (0.675, 0.515, 0.370), CB: (0.615, 0.500, 0.355), CO: (0.680, 0.525, 0.380), CC: (0.630, 0.490, 0.340), CN: (0.450, 0.370, 0.275), PV: (0.440, 0.365, 0.275),
    ST: (0.800, 0.755, 0.690), SE: (0.690, 0.585, 0.420), MA: (0.730, 0.690, 0.620), LE: (0.105, 0.075, 0.055), FE: (0.060, 0.045, 0.038), BA: (0.520, 0.480, 0.415), CD: (0.545, 0.500, 0.430),
    IN: (0.640, 0.540, 0.405), LU: (0.560, 0.530, 0.485)})
kit.TILE.update({CA: 3.18, CR: 1.6, CB: 3.10, CO: 1.5, CC: 1.6, CN: 1.5, PV: 2.7, ST: 1.8, SE: 0.9, MA: 0.9, LE: 1.0, FE: 0.5, BA: 1.6, CD: 1.6, IN: 3.6, LU: 1.0})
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
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z + ZB


# ---- misure (z dal marciapiede: ZB lo aggiunge kit.P) -----------------------------------------------------------------------------------------
ZB = round(terra(0.0, 1.0) + 0.14, 3)
XL, XR, DR = -8.72, 8.70, -6.80                             # capi del muro, retro
COL = (-7.60, -2.57, 2.58, 7.54)                            # assi delle colonne
RA, ZA, DM = 1.755, 3.98, -0.95                             # arco davanti: raggio, imposta, spessore del muro
ZBAS, ZCOR, ZPAR = 2.42, 6.93, 7.83                         # fine del basamento, piede del cornicione, cima del parapetto
WC, SC = 1.93, 0.61                                         # cornicione curvo: mezza corda e saetta
_RC = (WC * WC + SC * SC) / (2 * SC)
FONDO = -1.3
W0, W1, ZV = 2.0, 2.62, 5.76                                # passaggio: mezza luce davanti e dietro, chiave della volta
PCOR = [(0.0, ZCOR), (0.055, ZCOR + 0.02), (0.065, ZCOR + 0.075), (0.130, ZCOR + 0.095), (0.165, ZCOR + 0.165), (0.290, ZCOR + 0.195), (0.315, ZCOR + 0.205),
        (0.325, ZCOR + 0.270), (0.400, ZCOR + 0.300), (0.420, ZCOR + 0.350), (0.170, ZCOR + 0.500)]


def gobba(x):
    """quanto sale il cornicione al centro."""
    return max(0.0, math.sqrt(_RC * _RC - x * x) - (_RC - SC)) if abs(x) < WC else 0.0


def arco_pts(r=RA, z=ZA, n=20, a0=0.0, a1=math.pi):
    return [(r * math.cos(a0 + (a1 - a0) * i / n), z + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def risalti(h, sp, colonne, piano=0.0):
    """pianta che gira attorno ai risalti delle colonne: mezza larghezza h, sporgenza sp."""
    return [q for c in colonne for q in ((c - h, piano), (c - h, sp), (c + h, sp), (c + h, piano))]


def corroso(pl, caso, passo=0.75, z=0.009):
    """la stessa linea coi lati lunghi spezzati e un dislivello minimo a ogni punto: cornici consumate, non tirate col righello."""
    out, dz = [], []
    for (a, b), (c, e) in zip(pl, pl[1:]):
        n = max(1, round(abs(c - a) / passo)) if b == e else 1
        for i in range(n):
            out.append((a + (c - a) * i / n, b + (e - b) * i / n))
            dz.append(caso.uniform(-z, z))
    return out + [pl[-1]], dz + [caso.uniform(-z, z)]


# ---- muro davanti ---------------------------------------------------------------------------------------------------------------------------
def muro():
    foro = [(-RA, FONDO), (-RA, ZA)] + arco_pts()[::-1][1:-1] + [(RA, ZA), (RA, FONDO)]
    for a, b in ((XL, -RA), (RA, XR)):                      # basamento
        box(CB, a, b, FONDO, 2.10, DM, 0.04)
    cima = [(WC * i / 9, ZCOR + 0.12 + gobba(WC * i / 9)) for i in range(9, -10, -1)]
    alto = [(XL, 2.0), (-RA, 2.0)] + [q for q in foro if q[1] >= ZA - 1e-6] + [(RA, 2.0), (XR, 2.0), (XR, ZCOR + 0.44), (WC + 0.01, ZCOR + 0.44)] + cima + [(-WC - 0.01, ZCOR + 0.44), (XL, ZCOR + 0.44)]
    prism(CA, alto, DM, 0.0)
    # ghiera: conci a filo, appena mossi
    caso, a = random.Random(4), 0.0
    giunti = [0.0]
    while a < math.pi - 0.16:
        a += caso.uniform(0.125, 0.175)
        giunti.append(min(a, math.pi))
    giunti[-1] = math.pi
    for a, b in zip(giunti, giunti[1:]):
        e, r = 0.0035, 2.045 + caso.uniform(-0.02, 0.03)
        prism(CR if caso.random() < 0.4 else CC, arco_pts(RA, ZA, 2, a + e, b - e) + arco_pts(r, ZA, 2, a + e, b - e)[::-1], -0.10, caso.uniform(0.006, 0.014))


def conci_mossi():
    """conci che sporgono di pochi millimetri e di tinta un po' diversa: senza, un muro di 17 metri sembra carta da parati."""
    caso = random.Random(21)
    def file(z0, z1, corsi, tratti, d, quota, mats):
        h = (z1 - z0) / corsi
        for r in range(corsi):
            for a, b in tratti:
                x = a - caso.uniform(0.0, 0.5)
                while x < b:
                    l = caso.uniform(0.38, 0.78)
                    p, q = max(x, a) + 0.005, min(x + l, b) - 0.005
                    if caso.random() < quota and q - p > 0.14:
                        e = caso.uniform(0.005, 0.016)
                        box(caso.choice(mats), p, q, z0 + r * h + 0.005, z0 + (r + 1) * h - 0.005, d - 0.03, d + e)
                    x += l
    campi = [(XL, COL[0] - 0.27), (COL[0] + 0.27, COL[1] - 0.27), (COL[2] + 0.27, COL[3] - 0.27), (COL[3] + 0.27, XR)]
    file(ZBAS + 0.02, 5.70, 12, campi, 0.0, 0.30, (CA, CA, CR, CC))
    file(6.40, 6.90, 2, campi, 0.0, 0.34, (CA, CR, CC))
    file(ZBAS + 0.02, 3.66, 5, ((COL[1] + 0.27, -RA - 0.005), (RA + 0.005, COL[2] - 0.27)), 0.0, 0.40, (CA, CR, CC))
    bassi = [(XL, COL[0] - 0.46), (COL[0] + 0.46, COL[1] - 0.46), (COL[2] + 0.46, COL[3] - 0.46), (COL[3] + 0.46, XR)]
    file(0.21, 1.94, 6, bassi, 0.04, 0.30, (CB,))
    for x in (3.46, 4.25, 5.05):                            # tre buche tappate con malta chiara
        box(LU, x - 0.05, x + 0.05, 0.84, 0.97, 0.0, 0.048)


def basamento():
    for c in COL:
        box(CB, c - 0.45, c + 0.45, FONDO, 2.10, 0.0, 0.48)
        corsa(CB, [(c - 0.45, 0.0), (c - 0.45, 0.48), (c + 0.45, 0.48), (c + 0.45, 0.0)], [(0.0, FONDO), (0.045, FONDO), (0.050, 0.225), (0.0, 0.255)], -0.2)
    for a, b in ((XL, COL[0] - 0.45), (COL[0] + 0.45, COL[1] - 0.45), (COL[2] + 0.45, COL[3] - 0.45), (COL[3] + 0.45, XR)):
        corsa(CB, [(a, 0.04), (b, 0.04)], [(0.0, FONDO), (0.040, FONDO), (0.045, 0.165), (0.0, 0.195)], -0.1)
    caso = random.Random(8)                                 # cimasa consumata che gira attorno ai piedistalli
    prof = [(0.0, 1.965), (0.035, 1.985), (0.050, 2.045), (0.120, 2.075), (0.150, 2.105), (0.155, 2.155), (0.105, 2.205), (0.055, 2.255), (0.0, 2.275)]
    for pl in ([(XL, -1.3), (XL, 0.04)] + risalti(0.45, 0.48, COL[:2], 0.04), risalti(0.45, 0.48, COL[2:], 0.04) + [(XR, 0.04), (XR, -1.3)]):
        p, dz = corroso(pl, caso, 0.6, 0.008)
        onda(CC, p, prof, dz, -0.12)
    for a, b in ((XL, COL[0] - 0.3), (COL[0] + 0.3, COL[1] - 0.3), (COL[1] + 0.3, COL[1] + 0.45), (COL[2] - 0.45, COL[2] - 0.3), (COL[2] + 0.3, COL[3] - 0.3), (COL[3] + 0.3, XR)):
        corsa(CC, [(a, 0.0), (b, 0.0)], [(0.04, 2.20), (0.04, 2.27), (0.018, 2.36), (0.0, ZBAS)], -0.1)      # scivolo sopra la cimasa


def colonne():
    for i, c in enumerate(COL):
        d = 0.22
        lathe(CC, c, d, 0.0, [(2.20, 0.395), (2.245, 0.405), (2.295, 0.375), (2.315, 0.335), (2.355, 0.345), (2.385, 0.318), (2.42, 0.302)], seg=18)
        lathe(CO, c, d, 0.0, [(2.40, 0.302), (3.45, 0.300), (4.60, 0.287), (5.74, 0.265)], seg=18)
        lathe(CC, c, d, 0.0, [(5.735, 0.265), (5.745, 0.292), (5.775, 0.300), (5.805, 0.290), (5.82, 0.262), (5.95, 0.262), (5.985, 0.285), (6.055, 0.345), (6.075, 0.350)], seg=18)
        box(CC, c - 0.235, c + 0.235, 6.05, ZCOR + 0.10, 0.0, 0.45)
        for z in (3.38, 4.42):                              # giunti dei rocchi
            lathe(CCF, c, d, 0.0, [(z, 0.297), (z + 0.004, 0.3015), (z + 0.010, 0.3015), (z + 0.014, 0.297)], seg=18)


def fasce():
    """fascia all'altezza dei capitelli (fa anche da abaco), cornicetta sotto e collarino."""
    caso = random.Random(9)
    prof = [(0.0, 6.075), (0.045, 6.085), (0.060, 6.120), (0.110, 6.140), (0.140, 6.170), (0.145, 6.235), (0.105, 6.255), (0.095, 6.310), (0.035, 6.350), (0.0, 6.365)]
    pl = [(XL, -1.3), (XL, 0.0)] + risalti(0.235, 0.43, COL[:2]) + [(-0.24, 0.0), (-0.24, 0.17), (0.24, 0.17), (0.24, 0.0)] + risalti(0.235, 0.43, COL[2:]) + [(XR, 0.0), (XR, -1.3)]
    p, dz = corroso(pl, caso, 0.8, 0.006)
    onda(CC, p, prof, dz, -0.12)
    for a, b in ((COL[0] + 0.27, COL[1] - 0.27), (COL[2] + 0.27, COL[3] - 0.27)):
        p, dz = corroso([(a, 0.0), (b, 0.0)], caso, 0.7, 0.006)
        onda(CC, p, [(0.0, 5.735), (0.028, 5.75), (0.034, 5.80), (0.020, 5.835), (0.0, 5.85)], dz, -0.1)
    for s, a, b in ((-1, XL, COL[0] - 0.27), (1, COL[3] + 0.27, XR)):
        p = [(XL, -1.3), (XL, 0.0), (b, 0.0)] if s < 0 else [(a, 0.0), (XR, 0.0), (XR, -1.3)]
        corsa(CC, p, [(0.0, 5.735), (0.028, 5.75), (0.034, 5.80), (0.020, 5.835), (0.0, 5.85)], -0.1)
    for s in LAT:                                           # imposte dell'arco, girano nel vano
        p = [(-2.12, -0.02), (-2.12, 0.0), (-RA, 0.0), (-RA, DM)]
        if s > 0:
            p = [(-x, d) for x, d in p[::-1]]
        corsa(CC, p, [(0.0, 3.690), (0.035, 3.705), (0.045, 3.775), (0.085, 3.815), (0.100, 3.850), (0.105, 3.945), (0.070, 3.975), (0.0, 3.985)], -0.1)


def cornicione():
    caso = random.Random(10)
    def tratto(pl, prof=PCOR, mat=CN):
        p, dz = corroso(pl, caso, 0.55, 0.010)
        onda(mat, p, prof, [q + gobba(x) if d == 0.0 else q for (x, d), q in zip(p, dz)], -0.2)
    h, s = 0.255, 0.42
    tratto([(XL, -1.3), (XL, 0.0)] + risalti(h, s, COL[:2]) + [(-WC + 0.02, 0.0)])
    tratto([(COL[2] + 0.42, 0.0)] + risalti(h, s, COL[3:]) + [(XR, 0.0), (XR, -1.3)])
    # sopra la terza colonna la parte alta è caduta: restano le modanature di sotto, rotte ai lati
    rotto = [(0.0, ZCOR - 0.05), (0.045, ZCOR - 0.03), (0.060, ZCOR + 0.05), (0.105, ZCOR + 0.10), (0.115, ZCOR + 0.19), (0.030, ZCOR + 0.26)]
    c = COL[2]
    tratto([(c - h, 0.0), (c - h, s), (c + h, s), (c + h, 0.0)], rotto)
    box(CN, c - 0.25, c + 0.25, ZCOR + 0.1, ZCOR + 0.46, -0.3, 0.44)
    prism(CN, [(c + 0.16, ZCOR + 0.02), (c + 0.44, ZCOR + 0.02), (c + 0.44, ZCOR + 0.42), (c + 0.33, ZCOR + 0.36), (c + 0.27, ZCOR + 0.20), (c + 0.18, ZCOR + 0.14)], -0.2, 0.20)
    # arco: il giro basso si interrompe in chiave, dove sale la corona dello stemma
    n = 9
    for l in LAT:
        xs = [-WC + 0.0 + (WC - 0.075) * i / n for i in range(n + 1)]
        xs = xs if l < 0 else [-x for x in xs[::-1]]
        p, dz = [(x, 0.0) for x in xs], [gobba(x) + caso.uniform(-0.006, 0.006) for x in xs]
        onda(CN, p, PCOR, dz, -0.2)
    p = [(-0.09, 0.0), (0.0, 0.0), (0.09, 0.0)]
    onda(CN, p, [(0.0, ZCOR + 0.27), (0.330, ZCOR + 0.275), (0.395, ZCOR + 0.30), (0.415, ZCOR + 0.350), (0.170, ZCOR + 0.500)], [SC - 0.004, SC, SC - 0.004], -0.2)


def parapetto():
    caso = random.Random(12)
    z0, zc = ZCOR + 0.42, 7.715
    def linea(x):
        return max(z0, ZCOR + 0.30 + gobba(x)) if abs(x) < WC else z0
    xf = next(x / 100 for x in range(193, 0, -1) if linea(x / 100) > zc)    # dove l'arco copre il parapetto
    for s in LAT:
        xs = [xf + (WC - xf) * i / 4 for i in range(5)]
        giu = [(s * x, linea(x)) for x in xs]
        fine = XL + 0.02 if s < 0 else XR - 0.02
        prism(CN, [(s * xf, zc)] + giu + [(fine, z0), (fine, zc)], -0.30, 0.17)
        x = xf - 0.12                                       # copertina di lastre, una per una
        while x < abs(fine) - 0.05:
            l = min(caso.uniform(0.55, 1.05), abs(fine) - x)
            if abs(fine) - x - l < 0.25:
                l = abs(fine) - x
            a, b = sorted((s * (x + 0.006), s * (x + l - 0.006)))
            if not any(abs(c - (a + b) / 2) < 0.1 for c in COL):
                box(CN, a, b, zc - 0.005, ZPAR + caso.uniform(-0.022, 0.016), -0.32, 0.17 + caso.uniform(0.012, 0.036))
            x += l
        box(CN, *sorted((s * 1.0, fine)), zc - 0.01, zc + 0.05, -0.29, 0.165)
    for x in (-4.62, 0.98 - 4.6, 5.6, 6.95):                # ferri rimasti nella copertina
        tube(FE, (x, 7.55, 0.20), (x + 0.01, 8.03, 0.19), 0.010, seg=4)


def pinnacoli():
    caso = random.Random(13)
    for i, c in enumerate(COL):
        d, dz = 0.36, (-0.05, 0.0, 0.0, -0.03)[i]
        box(CN, c - 0.232, c + 0.232, ZCOR + 0.30, 7.86, d - 0.60, d + 0.232)
        box(CN, c - 0.215, c + 0.215, 7.86, 8.14 + dz, d - 0.215, d + 0.215)
        prism(CN, [(c - 0.205, 8.135 + dz), (c + 0.205, 8.135 + dz), (c + 0.13, 8.20 + dz), (c - 0.13, 8.20 + dz)], d - 0.16, d + 0.16)
        lathe(CN, c, d, dz, [(8.18, 0.140), (8.215, 0.150), (8.245, 0.105), (8.285, 0.085), (8.315, 0.125), (8.385, 0.205), (8.465, 0.232), (8.535, 0.222), (8.585, 0.165), (8.605, 0.180), (8.635, 0.172),
                              (8.665, 0.115), (8.745, 0.085), (8.815, 0.078), (8.835, 0.120), (8.865, 0.125), (8.885, 0.100)], seg=14)
        k = 9                                               # fiamma: spicchi in piedi, come una pigna aperta
        for g, (z, r, h) in enumerate(((8.875, 0.105, 0.17), (8.955, 0.060, 0.18))):
            for j in range(k if g == 0 else 5):
                t = 2 * math.pi * (j + 0.5 * g) / (k if g == 0 else 5) + 0.3 * i
                x, y, m = c + r * math.cos(t), d + r * math.sin(t), caso.uniform(0.92, 1.08)
                lathe(CN, x, y, dz, [(z, 0.030), (z + h * 0.35 * m, 0.047), (z + h * 0.75 * m, 0.034), (z + h * m, 0.006)], seg=5)
        lathe(CN, c, d, dz, [(8.88, 0.10), (9.02, 0.075), (9.13, 0.050), (9.19, 0.010)], seg=6)


# ---- stemmi, chiave, statua -----------------------------------------------------------------------------------------------------------------
def stemmi():
    campo = [(-1.29, 6.36), (1.29, 6.36), (1.29, 6.94)] + [(x, ZCOR + gobba(x) + 0.05) for x in (1.2, 0.9, 0.6, 0.3, 0.0, -0.3, -0.6, -0.9, -1.2)] + [(-1.29, 6.94)]
    prism(ST, campo, -0.05, 0.018)
    # lastra di mezzo
    box(SE, -0.42, 0.375, 6.36, 7.26, 0.0, 0.062)
    for a, b in (((-0.42, 6.36), (-0.385, 7.26)), ((0.34, 6.36), (0.375, 7.26))):
        box(SEF, a[0], b[0], a[1], b[1], 0.05, 0.080)
    def ov(c, z, rx, rz, n=18):
        return [(c + rx * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for c, s in ((-0.135, 1), (0.141, -1)):
        prism(SE, ov(c, 6.80, 0.110, 0.185), 0.05, 0.088)
        scultura.anello(SE, ov(c, 6.80, 0.100, 0.172), ov(c, 6.80, 0.132, 0.208), [(0.0, 0.05), (0.0, 0.100), (0.4, 0.122), (1.0, 0.098), (1.0, 0.05)])
        nastro(SEF, [(c - s * 0.055, 6.71), (c - s * 0.010, 6.78), (c + s * 0.045, 6.85), (c + s * 0.030, 6.92), (c - s * 0.030, 6.91)], [0.022, 0.034, 0.030, 0.024, 0.014], 0.08, 0.108)
        nastro(SEF, [(c - s * 0.010, 6.78), (c - s * 0.050, 6.83), (c - s * 0.060, 6.88)], [0.026, 0.020, 0.010], 0.08, 0.102)
        nastro(SEF, [(c + s * 0.010, 6.79), (c + s * 0.050, 6.75), (c + s * 0.030, 6.68)], [0.026, 0.020, 0.010], 0.08, 0.102)
    for s in LAT:                                           # nastri che scendono dalla corona, ricci sotto
        x = lambda t: 0.003 + s * t                         # noqa: E731
        nastro(SE, [(x(0.02), 7.225), (x(0.075), 7.17), (x(0.150), 7.115), (x(0.235), 7.060), (x(0.285), 7.045)], [0.07, 0.085, 0.080, 0.055, 0.015], 0.05, 0.110)
        nastro(SEF, [(x(0.03), 6.50), (x(0.12), 6.475), (x(0.20), 6.50), (x(0.26), 6.55), (x(0.235), 6.60)], [0.045, 0.035, 0.030, 0.026, 0.012], 0.05, 0.088)
        nastro(SEF, [(x(0.06), 6.44), (x(0.16), 6.42), (x(0.28), 6.45)], [0.020, 0.030, 0.012], 0.05, 0.080)
    # corona a turbante: due guance bombate, filo di perle, globo
    q = [("u", (0.0, 0.165, 0.02), (0.20, 0.155, 0.135)), ("u", (-0.17, 0.125, 0.02), (0.145, 0.125, 0.115)), ("u", (0.17, 0.125, 0.02), (0.145, 0.125, 0.115)), ("u", (0.0, 0.375, 0.05), (0.070, 0.070, 0.070)),
         ("c", (0.0, 0.28, 0.05), (0.0, 0.34, 0.05), 0.060, 0.040), ("b", (0.0, 0.14, -0.04), (0.20, 0.12, 0.05))]
    q += statue.catena([(-0.245, 0.025, 0.05), (-0.13, 0.060, 0.110), (0.0, 0.075, 0.130), (0.13, 0.060, 0.110), (0.245, 0.025, 0.05)], 0.028)
    for i in range(6):                                      # spicchi
        a = (i - 2.5) * 0.36
        q += statue.catena([(0.29 * math.sin(a), 0.07, 0.08 + 0.05 * math.cos(a)), (0.27 * math.sin(a), 0.20, 0.10 + 0.05 * math.cos(a)), (0.10 * math.sin(a), 0.315, 0.09)], 0.018, 0.010)
    scultura.posa(SE, scultura.scolpisci("corona", q, 0.0095, 1100, 1), 0.012, 7.225, 0.05, 1.04, kz=1.20)
    # stemma a sinistra: lastra quadrata con un albero di frutti; a destra scudo con cartoccio a volute (consumati: forme, non insegne precise)
    box(SE, -1.12, -0.625, 6.36, 6.865, 0.0, 0.055)
    for x, z, r in ((-0.93, 6.66, 0.050), (-0.83, 6.68, 0.052), (-0.735, 6.655, 0.048), (-0.88, 6.57, 0.046), (-0.785, 6.57, 0.046), (-0.86, 6.76, 0.042), (-0.77, 6.765, 0.040), (-0.83, 6.48, 0.050), (-0.74, 6.48, 0.040), (-0.93, 6.49, 0.036)):
        ball(SE, x, z, 0.055, r, seg=8)
    nastro(SEF, [(-1.10, 6.845), (-0.95, 6.825), (-0.80, 6.845), (-0.645, 6.825)], [0.03, 0.045, 0.035, 0.03], 0.04, 0.080)
    nastro(SEF, [(-1.06, 6.45), (-1.02, 6.53), (-1.045, 6.62)], [0.03, 0.05, 0.02], 0.04, 0.076)
    c, z = 0.865, 6.625
    scudo = [(c - 0.16, z + 0.15), (c - 0.05, z + 0.175), (c + 0.05, z + 0.175), (c + 0.16, z + 0.15), (c + 0.165, z - 0.02), (c + 0.11, z - 0.13), (c, z - 0.18), (c - 0.11, z - 0.13), (c - 0.165, z - 0.02)]
    prism(SE, [(c + (x - c) * 1.50, z + (y - z) * 1.38) for x, y in scudo], 0.0, 0.058)
    prism(SE, scudo, 0.05, 0.095)
    for i in range(5):
        x = c - 0.11 + 0.055 * i
        box(SEF, x - 0.014, x + 0.014, z - 0.12 + 0.02 * abs(i - 2), z + 0.14, 0.09, 0.110)
    for x, y, r in ((-0.22, 0.13, 0.050), (-0.245, -0.02, 0.046), (-0.185, -0.155, 0.048), (0.22, 0.13, 0.050), (0.245, -0.02, 0.046), (0.185, -0.155, 0.048), (-0.075, 0.225, 0.046), (0.075, 0.225, 0.046), (0.0, -0.22, 0.044)):
        u = [(math.cos(2 * math.pi * i / 10), math.sin(2 * math.pi * i / 10)) for i in range(10)]
        prism(SE, [(c + x + a * r, z + y + b * r) for a, b in u], 0.0, 0.066)
        scultura.anello(SE, [(c + x + a * r * 0.45, z + y + b * r * 0.45) for a, b in u], [(c + x + a * r * 1.05, z + y + b * r * 1.05) for a, b in u], [(0.0, 0.05), (0.15, 0.080), (0.55, 0.098), (1.0, 0.075), (1.0, 0.02)])


def mensola():
    """voluta scanalata in chiave d'arco, con la foglia che pende."""
    prof = [(0.0, 6.09), (0.300, 6.09), (0.330, 6.06), (0.325, 6.00), (0.270, 5.945), (0.200, 5.885), (0.165, 5.815), (0.175, 5.765), (0.150, 5.730), (0.0, 5.700)]
    lar = lambda z: 0.105 + 0.100 * min(1.0, max(0.0, (z - 5.70) / 0.30))      # noqa: E731
    n, v = len(prof), []
    for s in LAT:
        v += [kit.P(0.01 + s * lar(z), z, d) for d, z in prof]
    kit.add(CC, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])
    for k in (-0.72, -0.24, 0.24, 0.72):                    # costole
        a = [(d + 0.018, z) for d, z in prof[1:9]]
        w = 0.030
        v = []
        for o in (-w, w):
            v += [kit.P(0.01 + k * lar(z) + o * lar(z) / 0.2, z, d) for d, z in a] + [kit.P(0.01 + k * lar(z) + o * lar(z) / 0.2, z, d - 0.06) for d, z in a[::-1]]
        m = len(a) * 2
        kit.add(CCF, v, [list(range(m)), list(range(m, 2 * m))[::-1]] + [[i, m + i, m + (i + 1) % m, (i + 1) % m] for i in range(m)])
    scultura.posa(CC, scultura.scolpisci("goccia", [("u", (0, 0.07, 0.05), (0.085, 0.055, 0.075)), ("u", (0, 0.0, 0.06), (0.055, 0.075, 0.055)), ("u", (-0.05, 0.045, 0.07), (0.04, 0.05, 0.04)), ("u", (0.05, 0.045, 0.07), (0.04, 0.05, 0.04))], 0.010, 260, 1), 0.01, 5.735, 0.05)


def dado_statua():
    """piedistallo di stucco bianco coi fianchi svasati, sopra il cornicione curvo."""
    d1, d0 = 0.40, -0.42
    sotto = [(x, ZCOR + 0.33 + gobba(x)) for x in (-1.16, -0.8, -0.4, 0.0, 0.4, 0.8, 1.16)]      # appoggia sull'arco
    mezzo = [(1.16, 7.875), (0.97, 7.935), (0.80, 8.030), (0.68, 8.160), (0.595, 8.320), (0.548, 8.490), (0.530, 8.660), (0.530, 8.870)]
    prism(ST, sotto + mezzo + [(-x, z) for x, z in mezzo[::-1]], d0, d1)
    # riquadro in rilievo che segue la svasatura
    dentro = [(max(0.0, x - 0.13) if z > 8.0 else x * 0.70, z) for x, z in ((0.80, 8.03), (0.68, 8.16), (0.595, 8.32), (0.548, 8.49), (0.530, 8.74))]
    prism(ST, dentro + [(-x, z) for x, z in dentro[::-1]], d1 - 0.05, d1 + 0.014)
    pts = [(-0.60, 7.955)] + [(-0.60 + 1.20 * i / 8, 8.045 + 0.050 * math.sin(math.pi * i / 8)) for i in range(9)] + [(0.60, 7.955)]
    prism(LU, [(x * (1 - 0.10 * (z > 8.0)), z) for x, z in pts][::-1], d1 - 0.05, d1 + 0.030)
    corsa(LU, [(0.1, d0), (-0.53, d0), (-0.53, d1), (0.53, d1), (0.53, d0), (0.1, d0)], [(0.0, 8.79), (0.055, 8.82), (0.110, 8.88), (0.125, 8.885), (0.130, 8.990), (0.0, 9.015)], -0.2)
    caso = random.Random(3)
    zoc = [(-0.43, -0.36), (0.44, -0.36), (0.47, 0.10), (0.44, 0.40), (0.10, 0.45), (-0.30, 0.42), (-0.45, 0.25)]
    lastra(MA, [(x + 0.03, d) for x, d in zoc], 9.0, 9.10)
    lastra(MA, [((x + 0.03) * 0.95 + caso.uniform(-0.015, 0.015), d * 0.94 - 0.005) for x, d in zoc], 9.09, 9.165)


def santo():
    """San Sebastiano: figura generica di giovane, braccio destro sopra la testa, drappo ai fianchi, tronco dietro, una freccia nel fianco.
    Punti letti sulla foto grande (st) in pixel dell'ingrandimento, profondità stimate."""
    def q(px, py, d):
        return (px - 215) * 0.00297 - 0.05, (790 - py) * 0.00327 + 0.065, d
    c = statue.catena
    corpo = [("u", q(231, 300, 0.010), (0.238, 0.185, 0.142)), ("u", q(240, 440, 0.0), (0.205, 0.140, 0.128)), ("u", q(238, 372, 0.0), (0.212, 0.210, 0.135))]     # torace, bacino, addome
    corpo += c([q(230, 300, 0.012), q(238, 375, 0.008), q(240, 440, -0.01)], 0.160, 0.135)
    corpo += [("u", q(202, 294, 0.098), (0.118, 0.082, 0.042)), ("u", q(266, 292, 0.094), (0.118, 0.082, 0.042))]                                                    # pettorali larghi e bassi
    corpo += [("u", q(219 + 37 * (i % 2), 341 + 18 * (i // 2), 0.118 - 0.003 * (i // 2)), (0.054, 0.030, 0.030)) for i in range(4)]                                       # addominali appena accennati
    corpo += c([q(180, 270, 0.0), q(228, 264, 0.0), q(286, 268, 0.0)], 0.104) + c([q(228, 268, 0.0), q(220, 196, 0.050)], 0.096, 0.090) + [("u", q(208, 212, 0.080), (0.085, 0.080, 0.080))] + c([q(172, 262, -0.01), q(224, 228, 0.01), q(290, 262, -0.01)], 0.070)
    corpo += c([q(160, 268, 0.0), q(136, 210, 0.015), q(120, 142, 0.05)], 0.094, 0.066) + c([q(120, 142, 0.05), q(166, 96, 0.11), q(234, 64, 0.13)], 0.066, 0.043)      # braccio alzato
    corpo += [("u", q(142, 206, 0.03), (0.075, 0.085, 0.080)), ("u", q(152, 108, 0.09), (0.080, 0.060, 0.062))]
    corpo += c([q(306, 270, -0.01), q(322, 330, -0.05), q(334, 372, -0.02)], 0.090, 0.060) + c([q(334, 372, -0.02), q(338, 392, 0.09)], 0.054, 0.042)                 # braccio al fianco
    corpo += c([q(196, 455, 0.01), q(197, 530, 0.045), q(205, 600, 0.060), q(200, 668, 0.025), q(201, 740, 0.0)], 0.132, 0.058)                                        # gamba portante
    corpo += c([q(286, 455, 0.02), q(292, 530, 0.085), q(299, 598, 0.115), q(304, 668, 0.065), q(318, 742, 0.035)], 0.130, 0.056)
    for a, b, l in ((201, 196, 0.0), (318, 338, 0.035)):
        corpo += c([q(a, 765, l - 0.02), q(b, 782, l + 0.115), q(b, 786, l + 0.175)], 0.056, 0.034)
    corpo += [("u", q(205, 596, 0.092), (0.070, 0.070, 0.060)), ("u", q(299, 594, 0.147), (0.070, 0.070, 0.060)), ("u", q(195, 652, -0.012), (0.074, 0.12, 0.080)), ("u", q(303, 652, 0.028), (0.074, 0.12, 0.080))]
    corpo += c([q(262, 780, -0.17), q(268, 640, -0.16), q(272, 520, -0.13), q(290, 420, -0.15)], 0.125, 0.085) + c([q(290, 706, 0.0), q(318, 712, -0.06), q(345, 700, -0.10)], 0.040, 0.03)   # tronco col ramo tagliato
    corpo += c([q(290, 420, -0.15), q(350, 418, -0.12), q(385, 405, -0.12)], 0.085, 0.062)
    pelle = scultura.scolpisci("sebastiano_corpo", corpo, 0.0125, 5200, 2)
    # drappo: fascia di pieghe attorno ai fianchi, un capo che cade a sinistra
    dr = [("u", q(242, 432, 0.0), (0.240, 0.108, 0.170))]
    for i, (a, m, b, g) in enumerate(((398, 404, 374, 0.022), (408, 424, 384, 0.030), (418, 444, 396, 0.024), (430, 460, 410, 0.032), (440, 476, 428, 0.026), (450, 488, 446, 0.022))):
        s = 0.026 * (i % 2)
        dr += statue.filo(statue.curva([q(143, a, -0.06), q(166, (a * 2 + m) / 3, 0.105 + s), q(214, m, 0.186 + s), q(266, (m * 2 + b) / 3 + 5, 0.190 + s), q(314, (m + 3 * b) / 4, 0.125 + s), q(340, b, -0.03)], 0.05), g)
        dr += statue.filo(statue.curva([q(143, a, -0.06), q(180, a + 4, -0.18), q(240, a + 6, -0.215), q(300, b + 12, -0.18), q(340, b, -0.03)], 0.06), g)
    for x, y0, y1, d in ((140, 402, 505, 0.02), (128, 410, 528, 0.055), (118, 424, 500, 0.03), (134, 415, 540, -0.02), (150, 408, 470, 0.07)):
        dr += c([q(x + 14, y0, d), q(x, (y0 + y1) / 2, d + 0.03), q(x - 2, y1, d)], 0.034, 0.024)
    dr += c([q(330, 405, -0.02), q(368, 400, -0.06), q(388, 425, -0.08)], 0.050, 0.036) + c([q(345, 425, -0.04), q(372, 436, -0.08)], 0.040, 0.026)
    panno = scultura.scolpisci("sebastiano_panno", dr, 0.0095, 3600, 1)
    # mani
    m = [("u", q(248, 60, 0.13), (0.055, 0.042, 0.032))]
    for i, (e, f) in enumerate((((272, 50), (300, 92)), ((268, 56), (290, 98)), ((262, 62), (279, 98)), ((256, 66), (268, 94)))):
        m += c([q(250 + i, 54 + 3 * i, 0.135), q(*e, 0.150 - 0.012 * i), q((e[0] + f[0]) / 2 + 4, (e[1] + f[1]) / 2, 0.155 - 0.012 * i), q(*f, 0.145 - 0.012 * i)], 0.0165, 0.012)
    m += c([q(238, 64, 0.145), q(248, 80, 0.170), q(262, 88, 0.172)], 0.019, 0.013)
    m += [("u", q(338, 398, 0.115), (0.050, 0.055, 0.032))]
    for i, (x, y) in enumerate(((322, 432), (331, 440), (341, 438), (350, 428))):
        m += c([q(329 + 6 * i, 404, 0.128), q(x + 1, y - 16, 0.150), q(x, y, 0.140)], 0.0165, 0.012)
    m += c([q(326, 392, 0.12), q(314, 402, 0.150), q(310, 414, 0.158)], 0.018, 0.013)
    mani = scultura.scolpisci("sebastiano_mani", m, 0.0068, 1500, 1)
    # testa rivolta in su verso la sua destra, capelli lunghi che scendono sulla spalla sinistra
    tx, tz, td = q(214, 168, 0.075)
    tv, tf = statue.testa("folla_uomo_05", 0.320, 0.0, 0.0, 0.0, 1600)
    tv, tf = statue.gira((tv, [g for g in tf if max(tv[i][1] for i in g) > -0.176 or max(tv[i][2] for i in g) < -0.02 and max(tv[i][1] for i in g) > -0.20]), -32.0, -17.0, 6.0)      # senza il collo: c'è già
    testa = [(x + tx, z + tz, d + td) for x, z, d in tv], tf
    qx, qz, qd, tx, tz, td = tx, tz, td, 0.0, 0.0, 0.0       # i capelli nascono dritti e poi si girano con la testa
    cap = [("u", (tx + 0.012, tz + 0.050, td - 0.050), (0.122, 0.122, 0.122))]
    caso = random.Random(6)
    for i in range(17):                                     # ciocche mosse: corte dalla parte dove guarda, fino alla spalla dall'altra e dietro
        a = -1.35 + 3.05 * i / 16
        sx, cx = math.sin(a), math.cos(a)
        l = 0.10 + 0.17 * min(1.0, max(0.0, (a + 0.9) / 1.2)) + caso.uniform(-0.03, 0.03)
        w, k = caso.uniform(-0.020, 0.020), 1.0 + 0.10 * (-1) ** i
        cap += c([(tx + 0.02 + r * k * sx + w * (-1) ** j, tz + z, td - 0.045 - r * k * cx) for j, (r, z) in enumerate(((0.050, 0.155), (0.110, 0.115), (0.140, 0.050), (0.136, -0.02 - 0.3 * l), (0.146, -0.02 - 0.65 * l), (0.120, -l - 0.02)))], 0.036, 0.024)
    for s, n in ((-1, 3), (1, 6)):                          # ricci attorno al viso, a destra scendono sul collo
        for i in range(n):
            a = 0.35 * i
            p = (tx - 0.02 + s * (0.060 + 0.022 * min(i, 3)), tz + 0.128 - 0.046 * i, td + 0.060 - 0.034 * i + 0.016 * (i % 2))
            cap += [("u", p, (0.036, 0.034, 0.032))] + c([p, (p[0] + s * 0.022, p[1] - 0.030, p[2] + 0.012 * math.cos(a)), (p[0] + s * 0.004, p[1] - 0.052, p[2])], 0.024, 0.016)
    cap += c([(tx - 0.105, tz + 0.085, td + 0.030), (tx - 0.050, tz + 0.140, td + 0.075), (tx + 0.020, tz + 0.158, td + 0.070), (tx + 0.090, tz + 0.120, td + 0.040)], 0.028)
    chioma = statue.gira(scultura.scolpisci("sebastiano_chioma", cap, 0.0085, 2200, 1), -32.0, -13.0, 6.0)
    chioma = [(x + qx, z + qz, d + qd) for x, z, d in chioma[0]], chioma[1]
    for p in (pelle, panno, mani, testa, chioma):
        scultura.posa(MA, p, 0.0, 9.10, 0.06)
    p = [(q(*a)[0], q(*a)[1] + 9.10, q(*a)[2] + 0.06) for a in ((322, 306, -0.02), (408, 305, 0.02))]       # freccia nel braccio
    tube(FE, *p, 0.008, seg=5)
    lathe_o(FE, p[1], 0.022)


def lathe_o(mat, p, r):
    ball(mat, p[0], p[1], p[2], r, seg=6)


# ---- passaggio, dietro, terra ---------------------------------------------------------------------------------------------------------------
def luce(d):
    return W0 + (W1 - W0) * min(1.0, max(0.0, (DM - d) / (DM - DR)))


def passaggio():
    """due mezzi blocchi con la volta a botte che si allarga: la chiave resta alla stessa altezza, l'imposta scende."""
    n, passi = 12, [DM + 0.002, -2.4, -3.8, -5.2, DR + 0.10]
    for s in LAT:
        fuori = XL if s < 0 else XR
        v = []
        for d in passi:
            w = luce(d)
            v += [(fuori, FONDO, d), (fuori, 7.30, d), (0.0, 7.30, d)] + [(s * w * math.sin(math.pi / 2 * i / n), ZV - w + w * math.cos(math.pi / 2 * i / n), d) for i in range(n + 1)] + [(s * w, FONDO, d)]
        k = n + 5
        f = [[k * j + i, k * j + (i + 1) % k, k * j + k + (i + 1) % k, k * j + k + i] for j in range(len(passi) - 1) for i in range(k)] + [list(range(k)), list(range(k * (len(passi) - 1), k * len(passi)))[::-1]]
        kit.add(PV, [kit.P(*q) for q in v], f if s < 0 else [q[::-1] for q in f])
        corsa_dentro = [(s * luce(d), d) for d in passi]
        # cornicetta all'imposta: segue la discesa
        pl = corsa_dentro if s < 0 else corsa_dentro[::-1]
        dz = [ZV - luce(d) for _, d in pl]
        onda(PV, pl, [(0.0, -0.085), (0.045, -0.070), (0.055, -0.010), (0.0, 0.0)], dz, -0.1)


def ante():
    """i due battenti di legno rimasti aperti contro i muri."""
    for s in LAT:
        a, b = (s * (luce(-1.02) - 0.02), -1.02), (s * (luce(-2.66) - 0.02), -2.66)
        p, q = (a, b) if s < 0 else (b, a)
        with lato(p, q) as m:
            z0, z1 = -0.11, 2.11
            box(LE, -m, m, z0, z1, 0.02, 0.065)
            for x in (-m, m - 0.13, -0.065):
                box(LE, x, x + 0.13, z0, z1, 0.06, 0.098)
            for z in (z0, 0.66, 1.32, z1 - 0.14):
                box(LE, -m, m, z, z + 0.14, 0.06, 0.094)
            for z in (z0 + 0.07, 0.73, 1.39, z1 - 0.07):
                for i in range(6):
                    ball(FE, -m + 0.10 + (2 * m - 0.2) * i / 5, z, 0.096, 0.017, seg=5)


def dietro():
    """fronte interno verso via Milano e terrazza: nessuna foto, muro liscio stimato."""
    with lato((XR, DR), (XL, DR)) as m:
        o = (XL + XR) / 2                                   # l'asse dell'arco nel piano girato
        w = luce(DR)
        foro = [(o - w, FONDO), (o - w, ZV - w)] + [(o - q[0], q[1]) for q in arco_pts(w, ZV - w, 16)][1:-1] + [(o + w, ZV - w), (o + w, FONDO)]
        prism(IN, [(-m, FONDO)] + foro + [(m, FONDO), (m, 7.72), (-m, 7.72)], -0.12, 0.0)
        for a, b in ((-m, o - w - 0.02), (o + w + 0.02, m)):
            box(CB, a, b, FONDO, 0.62, -0.05, 0.035)
        corsa(CC, [(-m, 0.0), (m, 0.0)], [(0.0, 6.98), (0.04, 7.0), (0.09, 7.08), (0.13, 7.10), (0.13, 7.17), (0.0, 7.22)], -0.1)
        corsa(CC, [(-m, 0.0), (m, 0.0)], [(0.0, 7.70), (0.03, 7.70), (0.03, 7.78), (0.0, 7.80)], -0.34)
        box(IN, -m, m, 7.0, 7.72, -0.32, -0.10)
        est, inn = arco_pts(w + 0.24, ZV - w, 16), arco_pts(w - 0.01, ZV - w, 16)
        prism(CC, [(o + x, z) for x, z in est] + [(o + x, z) for x, z in inn[::-1]], -0.08, 0.022)
        for s in LAT:
            box(CC, *sorted((o + s * (w - 0.01), o + s * (w + 0.24))), 0.60, ZV - w, -0.08, 0.022)
    box(CD, XL, XR, 7.25, 7.36, DR + 0.30, -0.28)           # terrazza
    for s, x in ((-1, XL), (1, XR)):
        box(IN, *sorted((x, x - s * 0.25)), 7.0, 7.74, DR + 0.05, -0.28)


def marciapiede():
    """due pezzi di marciapiede col cordolo che gira verso il passaggio."""
    sx = [(XL, 3.18), (-4.5, 3.26), (-2.75, 3.32), (-2.42, 3.16), (-2.22, 2.86), (-2.12, 2.40), (-2.10, 0.0)]
    dx = [(2.34, 0.0), (2.33, 2.55), (2.40, 2.95), (2.62, 3.16), (3.60, 3.20), (XR, 3.08)]
    for pl, chiudi in ((sx, (XL, 0.0)), (dx, (XR, 0.0))):
        interno = scultura.scosta(pl, -0.16)
        interno = [(max(XL, min(XR, x)), max(0.0, d)) for x, d in interno]
        lastra(BA, (interno + [chiudi])[::-1], -0.9, 0.0)
        n = len(pl)
        v = [kit.P(x, z, d) for x, d, z in [(*q, -0.9) for q in pl] + [(*q, -0.012) for q in pl] + [(*q, 0.010) for q in scultura.scosta(pl, -0.02)] + [(*q, 0.010) for q in interno] + [(*q, -0.9) for q in interno]]
        f = [[r * n + i, r * n + i + 1, (r + 1) % 5 * n + i + 1, (r + 1) % 5 * n + i] for r in range(5) for i in range(n - 1)] + [[r * n for r in range(5)][::-1], [r * n + n - 1 for r in range(5)]]
        kit.add(CD, v, f)


def masse():
    """collisioni: pochi blocchi."""
    def f():
        for s, x in ((-1, XL), (1, XR)):
            lastra(CA, [(x, 0.03), (s * RA, 0.03), (s * RA, DM), (s * W0, DM), (s * W1, DR), (x, DR)][::s], FONDO, 3.4)
            box(CA, *sorted((x, s * 1.2)), 5.2, 7.36, DR, 0.03), box(CA, *sorted((x, s * RA)), 3.4, 5.2, DM, 0.03), box(CA, *sorted((x, s * 2.45)), 3.4, 5.2, DR, DM)
            box(CN, *sorted((x, s * 1.3)), 7.3, ZPAR, -0.3, 0.19)
        box(CA, -1.2, 1.2, ZV, 7.36, DR, 0.03), box(CN, -1.35, 1.35, 7.0, 7.92, -0.3, 0.35), box(IN, XL, XR, 7.3, 7.80, DR, DR + 0.3)
        for c in COL:
            box(CB, c - 0.47, c + 0.47, FONDO, 2.22, 0.0, 0.52), box(CO, c - 0.27, c + 0.27, 2.2, 8.2, 0.0, 0.47)
            box(CN, c - 0.2, c + 0.2, 8.1, 9.1, 0.16, 0.56)
        box(ST, -0.62, 0.62, 7.8, 9.05, -0.42, 0.45), box(MA, -0.3, 0.35, 9.0, 11.5, -0.2, 0.28)
        for s in LAT:
            a, b = s * (luce(-1.02) - 0.12), s * (luce(-2.66) - 0.12)
            lastra(LE, [(a, -1.0), (b, -2.68), (b + s * 0.2, -2.68), (a + s * 0.2, -1.0)][::s], -0.4, 2.11)
        lastra(BA, [(XL, 3.2), (-2.6, 3.3), (-2.12, 2.6), (-2.10, 0.0), (XL, 0.0)][::-1], -0.6, 0.0)
        lastra(BA, [(2.34, 0.0), (2.33, 2.6), (2.62, 3.16), (XR, 3.1), (XR, 0.0)][::-1], -0.6, 0.0)
    solo_urto(f)


FERMI = (CA, CR, CB, CO, CC, CN, PV, ST, SE, LE, BA, CD, IN, LU)
VIA = tuple(GEMELLI)


def main():
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gbt.FILE = ldn.FILE = lpi.FILE = FILE
    kit.start()
    kit.set_frame((-8.0, -5.0), (8.0, -5.0))
    sol = scultura.collisioni_inizio()
    sol(False)
    prima = 0
    for f in (muro, conci_mossi, basamento, colonne, fasce, cornicione, parapetto, pinnacoli, stemmi, mensola, dado_statua, santo, passaggio, ante, dietro, marciapiede, masse):
        f()
        n = sum(len(q) - 2 for p in kit.parts.values() for q in p[1])
        if bozza:
            print("pezzo", f.__name__, n - prima)
        prima = n
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"], ob["lod1_via"] = 0.10, ",".join(FERMI), ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-6.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    img = scultura.pietre_texture(FILE, 1748, {FE: r(0.12, 0.01)})
    img[CA] = lpi.conci(CA, 301, 12, (0.665, 0.520, 0.365), 0.84, 0.060, (((0.700, 0.545, 0.400), 0.30), ((0.605, 0.465, 0.315), 0.24), ((0.725, 0.605, 0.460), 0.15)))
    img[CB] = lpi.conci(CB, 302, 10, (0.620, 0.505, 0.360), 0.80, 0.065, (((0.550, 0.455, 0.330), 0.32), ((0.670, 0.565, 0.420), 0.24), ((0.530, 0.440, 0.320), 0.18)), lunghi=(30, 58))
    img[PV] = lpi.conci(PV, 303, 9, (0.470, 0.395, 0.300), 0.84, 0.055, (((0.410, 0.345, 0.262), 0.34), ((0.530, 0.450, 0.340), 0.22)), lunghi=(34, 60))
    img[IN] = pietra(IN, 304, 0.050, (((0.700, 0.605, 0.470), 0.30), ((0.560, 0.460, 0.335), 0.28)), 0.004)
    img[CR] = pietra(CR, 305, 0.085, (((0.715, 0.560, 0.420), 0.32), ((0.600, 0.450, 0.310), 0.26)), 0.03)
    img[CO] = pietra(CO, 306, 0.060, (((0.725, 0.580, 0.440), 0.30), ((0.615, 0.465, 0.330), 0.24)), 0.012)
    img[CC] = pietra(CC, 307, 0.095, (((0.700, 0.560, 0.405), 0.30), ((0.500, 0.390, 0.275), 0.28)), 0.03)
    img[CN] = pietra(CN, 308, 0.130, (((0.570, 0.470, 0.345), 0.32), ((0.310, 0.265, 0.205), 0.30)), 0.03)
    img[ST] = pietra(ST, 309, 0.030, (((0.840, 0.805, 0.750), 0.28), ((0.700, 0.640, 0.560), 0.24)), 0.002)
    img[SE] = pietra(SE, 310, 0.060, (((0.760, 0.665, 0.500), 0.30), ((0.560, 0.460, 0.320), 0.28)), 0.02)
    img[MA] = pietra(MA, 311, 0.045, (((0.765, 0.730, 0.665), 0.32), ((0.670, 0.630, 0.560), 0.24)), 0.001)
    img[LU] = pietra(LU, 312, 0.080, (((0.640, 0.610, 0.565), 0.28), ((0.420, 0.390, 0.350), 0.32)), 0.01)
    img[LE] = pietra(LE, 313, 0.120, (((0.160, 0.115, 0.080), 0.30), ((0.060, 0.045, 0.035), 0.30)), 0.0)
    img[BA] = lpi.conci(BA, 314, 5, (0.540, 0.500, 0.435), 0.80, 0.050, (((0.610, 0.570, 0.500), 0.28), ((0.440, 0.405, 0.350), 0.28)), 128, lunghi=(24, 40))
    img[CD] = pietra(CD, 315, 0.070, (((0.620, 0.580, 0.510), 0.28), ((0.440, 0.400, 0.340), 0.30)), 0.02)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, 1.6) for x in (-14, -10, -7.6, -5, -2.5, 0, 2.5, 5, 7.6, 10, 14) for d in (1.2, 2.5, 5, 9, 15)] + [(x, d, h) for x in (-9, -5, -1.5, 1.5, 5, 9) for d in (3, 8) for h in (5, 9)]
    p += [(x, d, 1.5) for x in (-1.2, 0, 1.2) for d in (-0.3, -1.5, -3, -4.5, -6)] + [(x, d, h) for x in (-10, -6, -2, 0, 2, 6, 10) for d in (-8, -11, -16) for h in (1.6, 6)]
    p += [(x, d, h) for x in (-12, -6, 0, 6, 12) for d in (-10, -3, 4, 10) for h in (13, 20)] + [(0, 1.5, 6.5), (0, 1.5, 9), (0.8, 1.2, 10.5), (-0.8, 1.2, 10.5), (0, -1.5, 10.5), (0.9, -0.8, 10), (-0.9, -0.8, 10), (0, 1.3, 7), (0.5, 0.9, 5.4), (-0.5, 0.9, 5.4)]
    p += [(c + s * 0.9, 1.4, h) for c in COL for s in LAT for h in (1, 3, 5.4, 6.2, 8.2)]
    return [(x, -5 - d, z + ZB) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
