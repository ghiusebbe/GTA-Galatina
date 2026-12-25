"""
Chiesa del Carmine a Nardò: facciata col grande arcone a cassettoni, il portale coi leoni, il timpano del Padre Eterno, l'Annunciazione nelle due
nicchie; a sinistra l'ala del convento col portale datato M·D, le due logge e il toro coronato; di fronte la testata del palazzo bianco.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/nardo_carmine.blend --python Modelli/nardo_carmine.py [-- bozza]
    blender -b Modelli/nardo_carmine.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto e una panoramica con la macchina ricostruita, pianta di OpenStreetMap, Carta Tecnica, ortofoto di più anni
(Tools/sorgenti/nardo_carmine/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = punto del luogo, positivo a destra di chi guarda), d verso la piazzetta (0 = filo della facciata),
z = 0 sul lastricato davanti alla porta, 12 cm sopra il terreno del gioco nel punto del luogo (5 m dietro la facciata).
Il muro del convento guarda a destra (x = CV): lì si lavora in s = d, con faccia(CV, 0, pi/2) e ascissa -s.
"""
import json
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import galatina_san_biagio as gsb  # noqa: E402
import lecce_angelo as lan  # noqa: E402
import lecce_carmine as lca  # noqa: E402
import lecce_grazia as lgr  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
import nardo_carmine_figure as figure  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_san_biagio import ammuffito, bacca, colatura, concio, gocce, intonaco, liscio, morbida, nervo, passi, piano, ricciolo, tralcio  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, curvo, dente, fila, fogliolina, giro, lungo, scaglia, tra  # noqa: E402
from lecce_grazia import aperto  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, arco, corsa, lastra, nastro, posa, solido, volto  # noqa: E402

ID = "nardo_carmine"
N, FILE = "ncm_", "nardo_cm_"
GIU = -0.12                                                # il lastricato davanti alla porta sta 12 cm sopra il punto del luogo (terreno.json)
kit.P = lambda x, z, d: _P(x, z - GIU, d)
LAT = (-1, 1)

ML, MA, MC, PB, CO, CF, SC, SF, ST, SO, SP, ZO, ZS, CV_, NI, LE, PO, VB, VC, VV, FE, PL, TE, TG, BU, IN, PV, LG, AL, CA, LA, LT, RO, MN, BI, FO, LC, LN, VO = (N + n for n in (
    "muro", "muro_alto", "muro_convento", "palazzo", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "statue", "solchi", "muschio", "zoccolo", "zoccolo_scuro", "portale_convento", "nicchia", "liscio", "porta",
    "vetro_bruno", "vetro_chiaro", "vetro_verde", "ferro", "pluviali", "tegole", "terrazzo", "buio", "androne", "pavimento", "legno", "telai", "campanile", "cartelli", "lettere", "rotta", "macchie", "bifore", "fondo", "logge", "leoni", "vetro_arancio"))
kit.COLORS.update({
    ML: (0.845, 0.755, 0.635), MA: (0.865, 0.81, 0.715), MC: (0.855, 0.80, 0.715), PB: (0.80, 0.745, 0.665), CO: (0.775, 0.655, 0.495), CF: (0.79, 0.67, 0.505), SC: (0.795, 0.675, 0.51), SF: (0.805, 0.685, 0.52), ST: (0.80, 0.69, 0.535),
    SO: (0.575, 0.465, 0.33), SP: (0.625, 0.53, 0.405), ZO: (0.695, 0.585, 0.445), ZS: (0.625, 0.52, 0.39), CV_: (0.835, 0.705, 0.53), NI: (0.80, 0.70, 0.56), LE: (0.80, 0.685, 0.525), PO: (0.085, 0.070, 0.067), VB: (0.21, 0.125, 0.095),
    VC: (0.47, 0.50, 0.50), VV: (0.47, 0.52, 0.48), FE: (0.165, 0.13, 0.125), PL: (0.33, 0.22, 0.18), TE: (0.63, 0.485, 0.355), TG: (0.69, 0.645, 0.575), BU: (0.045, 0.040, 0.037), IN: (0.74, 0.67, 0.565), PV: (0.60, 0.53, 0.44),
    LG: (0.145, 0.095, 0.075), AL: (0.70, 0.67, 0.65), CA: (0.755, 0.655, 0.515), LA: (0.87, 0.86, 0.84), LT: (0.17, 0.145, 0.12), RO: (0.795, 0.69, 0.535), MN: (0.505, 0.44, 0.37), BI: (0.085, 0.080, 0.078), FO: (0.70, 0.585, 0.435), LC: (0.85, 0.775, 0.665), LN: (0.655, 0.53, 0.38), VO: (0.52, 0.25, 0.085)})
kit.TILE.update({ML: 5.0, MA: 6.0, MC: 14.0, PB: 6.0, CO: 2.0, CF: 2.0, SC: 1.4, SF: 1.4, ST: 1.4, SO: 1.4, SP: 1.5, ZO: 2.4, ZS: 2.4, CV_: 2.4, NI: 3.0, LE: 2.4, PO: 1.0, VB: 1.0, VC: 1.0, VV: 3.0, FE: 1.0, PL: 1.0, TE: 1.6, TG: 4.0,
                 BU: 1.0, IN: 4.0, PV: 2.4, LG: 1.0, AL: 1.0, CA: 4.0, LA: 1.0, LT: 1.0, RO: 0.9, MN: 2.0, BI: 1.0, FO: 1.4, LC: 2.4, LN: 1.0, VO: 1.0})
A, B = (-16.0, -5.0), (16.0, -5.0)
for m_ in (lca, lgr, lsi, lan, gsb):                       # gli attrezzi delle altre chiese disegnano coi materiali di questa
    for k_, v_ in dict(MU=ML, LE=LE, LI=LE, SO=SO, CO=CO, CF=CF, SC=SC, SF=SF, OM=SO, ZO=ZO, NI=NI, SP=SP, PA=LE, FILE=FILE).items():
        setattr(m_, k_, v_)
lsi.FI, lsi.SO, lsi.SA = SF, SO, SO
lgr.TE, gsb.GIU = TE, GIU

# ---- quote e piante -----------------------------------------------------------------------------------------------------------------
OP = -1.546                                                # asse del portale
CX, CZ, RV = -1.52, 4.93, 2.48                             # centro e raggio dell'arcone
DP, DM, DA, DF, DQ, DU = -0.08, -0.10, -0.48, -1.60, -2.20, -2.27   # piloni, muro destro, arcone, fondo, porta, muro alto
CV, SV = -5.43, 3.745                                      # muro del convento, asse del suo portale (in s)
ZP = 10.75                                                 # d del palazzo bianco di fronte
NAVE = [(-5.93, DU), (2.47, DU), (2.75, -41.0), (-7.0, -38.6)]        # davanti a sinistra, davanti a destra, dietro a destra, dietro a sinistra
FIANCO = [(5.55, DM), (6.20, -26.8), (6.70, -41.3)]
RNG = np.random.default_rng(1500)
CASO = random.Random(1500)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs) nelle z di questo file."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return (a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v) + GIU


@contextmanager
def faccia(x, d, az):
    """lavora su un altro muro: origine in (x, d), girato di az."""
    prima = volto(x, d, az)
    yield
    kit.frame[:] = prima


@contextmanager
def spazio(f):
    """lavora su una superficie qualunque: f(u, v, h) = (x, z, d)."""
    p = kit.P
    kit.P = lambda u, v, h: p(*f(u, v, h))
    yield
    kit.P = p


def rotta(x0, x1, z0, z1, d, n, alto=0.05, mat=None):
    """pietra mangiata: gobbe e buchi irregolari al posto della modanatura."""
    for _ in range(n):
        x, z = CASO.uniform(x0, x1), CASO.uniform(z0, z1)
        w, h = CASO.uniform(0.03, 0.09), CASO.uniform(0.025, 0.07)
        p = [(x + w * math.cos(a) * CASO.uniform(0.7, 1.2), z + h * math.sin(a) * CASO.uniform(0.7, 1.2)) for a in (0.4, 1.4, 2.6, 3.6, 4.6, 5.7)]
        e = d + CASO.uniform(0.2, 1.0) * alto
        o = (CASO.uniform(-0.2, 0.2) * w, CASO.uniform(-0.2, 0.2) * h)
        v = [kit.P(a, b, d - 0.05) for a, b in p] + [kit.P(x + (a - x) * 0.62 + o[0], z + (b - z) * 0.62 + o[1], e + CASO.uniform(-0.12, 0.12) * alto) for a, b in p]
        kit.add(mat or RO, v, [[k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k] for k in range(6)] + [[6, 7, 8], [6, 8, 9], [6, 9, 10], [6, 10, 11]])


FONDI = []                                                 # centri dei fondi delle fughe: si vedono solo da spiragli, non vanno potati


def blocchi(x0, x1, z0, z1, righe, d, spesso=0.035):
    """zoccolo a grossi blocchi consumati."""
    kit.add(ZS, [kit.P(x, z, d + 0.010) for x, z in rett(x0 + 0.01, x1 - 0.01, z0, z1)], [[0, 1, 2, 3]])
    FONDI.append(kit.P((x0 + x1) / 2, (z0 + z1) / 2, d + 0.010))
    z = z0
    for k in range(righe):
        h = (z1 - z0) / righe * CASO.uniform(0.92, 1.08) if k < righe - 1 else z1 - z
        x = x0
        while x < x1 - 0.02:
            w = CASO.uniform(0.42, 0.95)
            w = x1 - x if x1 - x - w < 0.25 else w
            j = lambda: CASO.uniform(-0.006, 0.006)
            concio(ZS if CASO.random() < 0.22 else ZO, [(x + 0.008, z + 0.008 + j()), (x + w - 0.008, z + 0.008 + j()), (x + w - 0.008 + j(), z + h - 0.008), (x + 0.008 + j(), z + h - 0.008)], -0.2 + d, d + spesso + CASO.uniform(-0.015, 0.02), 0.022)
            x += w
        z += h


def tacche(x0, x1, z0, z1, t):
    """riquadro con gli angoli che rientrano."""
    return [(x0 + t, z0), (x1 - t, z0), (x1 - t, z0 + t), (x1, z0 + t), (x1, z1 - t), (x1 - t, z1 - t), (x1 - t, z1), (x0 + t, z1), (x0 + t, z1 - t), (x0, z1 - t), (x0, z0 + t), (x0 + t, z0 + t)]


# ---- facciata: piloni, muro destro, arcone --------------------------------------------------------------------------------------------
def nicchia(c, D, figura, k, dx):
    """nicchia di un pilone: guscio curvo, conchiglia, mostra, riquadro, dadi alla base, la figura."""
    r, zs, z0 = 0.47, 6.28, 5.10
    with faccia(0, DP, 0):
        lsi.conca(NI, None, c, r, z0, zs, 0.46, 0.0, 14, 6)
        lgr.conchiglia(c, zs, r, 0.385, 0.17, 11)
        g = lambda e: [(c + r + e, z0)] + [(c + (r + e) * math.cos(t), zs + (r + e) * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))] + [(c - r - e, z0)]
        aperto(CF, g(-0.005), g(0.115), [(0, -0.05), (0, 0.022), (0.30, 0.030), (0.36, 0.050), (0.78, 0.050), (0.84, 0.072), (1, 0.072), (1, -0.02)])
        for q in LAT:                                      # dadi alla base e fili del riquadro
            box(CF, *tra(1, c + q * 0.44, c + q * 0.625), 5.03, 5.20, -0.02, 0.085)
            box(CF, *tra(1, c + q * 0.660, c + q * 0.690), 5.04, 7.02, -0.02, 0.022)
        box(CF, c - 0.69, c + 0.69, 6.99, 7.02, -0.02, 0.022)
        box(NI, c - r, c + r, 5.0, 5.125, -0.46, 0.0)
    posa(ST, D[figura], c + dx, 5.12, DP - 0.36, k)


def giri_piloni():
    """piante delle cornici dei due piloni: girano dentro l'arcone fino al fondo."""
    return [(CV, DP), (-3.97, DP), (-4.0, DF)], [(0.72, DF), (0.96, DP), (2.42, DP), (2.42, -0.3)]


def piloni(D):
    sin_, des = giri_piloni()
    for x0, x1, c in ((-5.44, -3.97, -4.75), (0.96, 2.42, 1.68)):
        solido(ML, rett(x0, x1, -1.0, 7.9), [([(c + 0.47, 5.1)] + [(c + 0.47 * math.cos(t), 6.28 + 0.47 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))] + [(c - 0.47, 5.1)], None)], -0.62, DP)
    nicchia(-4.75, D, "angelo", 0.97, 0.0)
    nicchia(1.68, D, "annunziata", 0.97, -0.02)
    # fianchi dentro l'arcone: a sinistra la nicchia sfondata, a destra (muro obliquo) quella con la conchiglia
    with faccia(-3.985, 0, math.pi / 2):
        buco = [(1.12, 2.60), (1.16, 3.4), (1.13, 4.05), (1.02, 4.42), (0.80, 4.62), (0.56, 4.56), (0.42, 4.25), (0.38, 3.6), (0.42, 2.60)]
        solido(ML, rett(0.10, 1.75, -1.0, 5.2), [(buco[::-1], -0.36)], -0.5, 0.0)
        for i, (a, b) in enumerate(zip(buco, buco[1:])):
            nastro(RO, [a, b], 0.10, -0.33, -0.02 - 0.02 * (i % 2))
        rotta(0.45, 1.10, 3.35, 4.55, -0.34, 40, 0.13)
        rotta(0.36, 0.46, 2.7, 4.4, -0.05, 14, 0.06)
        rotta(1.08, 1.18, 2.7, 4.4, -0.05, 14, 0.06)
        prisma(NI, [(0.44, 2.58), (1.12, 2.58), (1.12, 3.30), (0.80, 3.46), (0.44, 3.36)], -0.37, -0.30)
    de = math.atan2(0.24, 1.55)
    with faccia(0.96, -0.05, -math.pi / 2 + de):
        c, r, zs = -0.62, 0.35, 3.98
        g = lambda e: [(c + r + e, 2.55)] + [(c + (r + e) * math.cos(t), zs + (r + e) * 1.30 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))] + [(c - r - e, 2.55)]
        solido(ML, rett(-1.80, -0.02, -1.0, 5.2), [(g(0), None)], -0.42, 0.0)
        lsi.conca(NI, None, c, r, 2.5, zs, 0.32, 0.0, 10, 5)
        lgr.conchiglia(c, zs, r, 0.265, 0.12, 9)
        aperto(CF, g(0), g(0.13), [(0, -0.05), (0, 0.02), (0.4, 0.03), (0.45, 0.055), (1, 0.055), (1, -0.02)])
        box(NI, c - r, c + r, 2.4, 2.57, -0.34, 0.01)
    with faccia(-3.968, 0, math.pi / 2):
        blocchi(0.05, 1.60, -0.35, 1.06, 3, 0.0)
    with faccia(0.96, -0.05, -math.pi / 2 + de):
        blocchi(-1.57, -0.04, -0.35, 1.06, 3, 0.0)
    # zoccolo, toro consumato, cornicetta, mensola
    for pl, x0, x1 in ((sin_, -5.42, -3.95), (des, 0.93, 2.42)):
        blocchi(x0, x1, -0.35, 1.06, 3, DP)
        corsa(ZO, pl, [(0.0, 1.04), (0.075, 1.08), (0.095, 1.13), (0.085, 1.19), (0.045, 1.25), (0.0, 1.29)], -0.3)
        corsa(CO, pl, [(0.0, 2.32), (0.02, 2.33), (0.035, 2.385), (0.065, 2.40), (0.095, 2.445), (0.10, 2.49), (0.12, 2.50), (0.12, 2.535), (0.0, 2.56)], -0.3)
        corsa(CO, pl, [(0.0, 4.66), (0.02, 4.67), (0.03, 4.73), (0.055, 4.745), (0.075, 4.79), (0.10, 4.81), (0.115, 4.87), (0.155, 4.885), (0.165, 4.95), (0.185, 4.965), (0.19, 5.03), (0.0, 5.05)], -0.3)
        corsa(SP, pl, [(0.182, 5.01), (0.198, 5.02), (0.196, 5.042), (0.0, 5.062)], -0.3)
        rotta(x0 + 0.1, x1 - 0.1, 1.08, 1.26, DP + 0.05, 18, 0.06, ZO)
        # attico: fascia, tondo, cornice
        corsa(CO, [(x0, DP), (x1, DP), (x1, DP - 0.3)] if x0 < 0 else [(x0, DP - 0.3), (x0, DP), (x1, DP), (x1, DP - 0.3)], [(0.0, 7.03), (0.03, 7.05), (0.035, 7.13), (0.055, 7.15), (0.075, 7.21), (0.08, 7.28), (0.0, 7.31)], -0.2)
    rotta(-4.85, -3.95, 2.36, 2.56, DP + 0.04, 30, 0.10)
    rotta(-5.35, -4.0, 2.44, 2.56, DP + 0.07, 16, 0.07)
    with faccia(0.96, -0.05, -math.pi / 2 + de):
        rotta(-1.4, -0.1, 2.34, 2.56, 0.04, 26, 0.10)
    for c, testa in ((-4.74, "consumata"), (1.66, "donna")):
        tondo(D, c, 7.54, 0.255, DP, testa)
        for q in LAT:
            box(CF, *tra(1, c + q * 0.60, c + q * 0.625), 7.34, 7.76, DP - 0.02, DP + 0.018)


def tondo(D, c, z, r, d, testa, s=1, foglie=0):
    prisma(FO, giro(c, z, r, r, 22), d - 0.05, d + 0.012)
    anello(CF, giro(c, z, r * 0.86, r * 0.86, 22), giro(c, z, r * 1.06, r * 1.06, 22), [(0, d - 0.02), (0, d + 0.030), (0.5, d + 0.045), (1, d + 0.032), (1, d - 0.02)])
    if testa:
        posa(ST, D[testa], c, z - 0.02 * r, d + 0.005, r * 0.92, s)
    if foglie:
        posa(SC, D["frasca"], c - foglie * r * 0.95, z, d, r * 0.80, foglie)


def muro_destro(D):
    f = rett(3.50, 4.13, 4.80, 5.62)
    solido(ML, rett(2.40, 5.55, -1.0, 8.0), [(f, None)], -0.62, DM)
    anello(ML, rett(3.60, 4.05, 4.90, 5.53), f, [(0, -0.60), (0, -0.42), (1, DM), (1, -0.55)])
    box(BU, 3.55, 4.10, 4.85, 5.58, -0.56, -0.48)
    for x in (3.60, 3.81, 4.02):
        box(LG, x, x + 0.03, 4.90, 5.53, -0.49, -0.45)
    box(LG, 3.60, 4.05, 5.50, 5.54, -0.49, -0.45)
    box(LG, 3.60, 4.05, 4.89, 4.93, -0.49, -0.45)
    blocchi(2.42, 5.57, -0.35, 1.06, 3, DM)
    with faccia(*FIANCO[0], math.pi / 2):
        blocchi(-0.03, 3.2, -0.35, 1.06, 3, 0.0)
    corsa(ZO, [(2.42, DM), (5.55, DM), (5.62, -3.0)], [(0.0, 1.04), (0.05, 1.06), (0.06, 1.12), (0.02, 1.20), (0.0, 1.22)], -0.3)
    rotta(2.5, 5.5, 1.04, 1.20, DM + 0.02, 34, 0.05, ZO)
    # archetti con le conchiglie: sopra, il muro sporge di qualche centimetro
    n, p, x0 = 6, 0.45, 2.68
    bordo = [(2.42, 6.12)]
    for k in range(n):
        c = x0 + p * k
        bordo += [(c - p * 0.44 * math.cos(t), 6.13 + p * 0.44 * math.sin(t)) for t in (math.pi * i / 8 for i in range(9))]
    bordo += [(5.60, 6.12), (5.60, 8.0), (2.42, 8.0)]
    solido(ML, bordo, [], DM - 0.1, DM + 0.065)
    box(ML, 5.45, 5.60, 6.12, 8.0, -3.0, DM + 0.065)
    for k in range(n):
        c = x0 + p * k
        arco(CO, c, 6.13, p * 0.46, p * 0.46, 0.032, DM - 0.05, DM + 0.082, 10)
        lca.conchiglia(c, 6.135, p * 0.40, DM - 0.005, 0.045, 7, SF)
    for k in range(n + 1):
        c = x0 + p * (k - 0.5)
        if 2.45 < c:
            nervo(CO, [(c, 5.92), (c, 5.98), (c, 6.06), (c, 6.13)], [0.03, 0.09, 0.13, 0.15], DM - 0.02, DM + 0.07)
            box(CO, c - 0.075, c + 0.075, 6.09, 6.135, DM - 0.05, DM + 0.088)
    box(LA, 2.52, 2.77, 2.55, 2.72, DM - 0.02, DM + 0.014)
    for k in range(3):
        box(LT, 2.55, 2.74 - 0.04 * (k % 2), 2.585 + 0.042 * k, 2.60 + 0.042 * k, DM + 0.012, DM + 0.0155)


CIMA = [(0.0, 7.79), (0.025, 7.80), (0.035, 7.86), (0.075, 7.875), (0.095, 7.93), (0.16, 7.955), (0.175, 8.01), (0.215, 8.03), (0.225, 8.10), (0.0, 8.13)]


def cornice_bassa():
    pl = [(CV, DP), (-3.97, DP), (-3.97, DA), (0.96, DA), (0.96, DP), (2.42, DP), (2.42, DP - 0.4)]
    corsa(CO, pl, CIMA, -0.3)
    corsa(SP, pl, [(0.172, 7.99), (0.225, 8.03), (0.238, 8.09), (0.236, 8.125), (0.0, 8.15)], -0.3)
    for p in (pl[:3], pl[3:]):                             # sui piloni un listello in piu'
        corsa(CO, p[:2] + [(p[1][0], -0.6)] if p[0][0] < -4 else [(0.96, -0.6)] + p[1:], [(0.17, 8.10), (0.20, 8.12), (0.21, 8.18), (0.0, 8.20)], -0.25)
    for x in np.arange(-3.7, 0.8, 0.095):                  # gola a fogliette sotto la cornice di mezzo
        scaglia(SO, x, 7.905, 0, 1, 0.05, 0.05, DA + 0.085, 0.010)
    q = [(2.62, DM + 0.065), (5.60, DM + 0.065), (5.68, -3.0), FIANCO[1], FIANCO[2]]
    corsa(CO, q, [(0.0, 7.93), (0.03, 7.95), (0.045, 8.02), (0.10, 8.05), (0.12, 8.12), (0.13, 8.18), (0.0, 8.20)], -0.4)
    corsa(SP, q, [(0.125, 8.15), (0.14, 8.165), (0.138, 8.20), (0.0, 8.225)], -0.4)
    box(CO, 2.60, 2.72, 7.95, 8.19, DM, DM + 0.15)
    lastra(TG, [(-5.95, DU - 0.1), (-5.42, -0.25), (-3.8, -0.25), (-3.8, -0.65), (0.8, -0.65), (0.8, -0.25), (5.45, -0.25), (5.50, -2.6), (2.3, DU - 0.1)], 7.9, 8.13)


def arcone(D):
    g = [(CX + RV * math.cos(t), CZ + RV * math.sin(t)) for t in (math.pi * i / 44 for i in range(45))]
    f = [(CX + (RV + 0.30) * math.cos(t), CZ + (RV + 0.30) * math.sin(t)) for t in (math.pi * i / 44 for i in range(45))]
    m = [(CX + (RV + 0.06) * math.cos(t), CZ + (RV + 0.06) * math.sin(t)) for t in (math.pi * i / 44 for i in range(45))]
    solido(ML, [(-4.10, 7.9), (-4.10, CZ)] + m[::-1] + [(1.06, CZ), (1.06, 7.9)], [], -0.75, DA)
    aperto(CO, g, f, [(0, DA - 0.30), (0, DA + 0.02), (0.08, DA + 0.035), (0.30, DA + 0.035), (0.34, DA + 0.060), (0.64, DA + 0.060), (0.70, DA + 0.095), (0.92, DA + 0.110), (1, DA + 0.095), (1, DA - 0.05)])
    arco(FO, CX, CZ, RV + 0.16, RV + 0.16, 0.16, DF - 0.02, DA - 0.28, 44)
    # serraglia con le squame
    nervo(CO, [(-1.57, 7.40), (-1.57, 7.56), (-1.57, 7.78)], [0.17, 0.20, 0.235], DA, DA + 0.10)
    prisma(CO, [(-1.655, 7.38), (-1.485, 7.38), (-1.45, 7.80), (-1.69, 7.80)], DA - 0.05, DA + 0.115)
    for q in (-0.055, 0.0, 0.055):
        lungo(SF, [(-1.57 + q, 7.76), (-1.57 + q * 0.8, 7.42)], 0.05, 0.045, 0.055, DA + 0.115, 0.016)
    # pennacchi: a sinistra il guerriero con le foglie, a destra la pietra e' mangiata
    tondo(D, -3.50, 7.54, 0.255, DA, "guerriero", 1, 1)
    tondo(D, 0.40, 7.54, 0.255, DA, None, 1, -1)
    rotta(0.12, 0.66, 7.10, 7.76, DA + 0.01, 90, 0.07)
    rotta(0.50, 0.95, 6.55, 7.15, DA + 0.01, 60, 0.07)
    rotta(-3.9, -3.3, 6.95, 7.05, DA + 0.01, 10, 0.04)
    # cassettoni: si lavora sulla volta srotolata (u = arco dal colmo, v = profondita', h = verso il centro)
    su = lambda u, v, h: (CX + (RV - h) * math.sin(u / RV), CZ + (RV - h) * math.cos(u / RV), v)
    a, b = DF, DA - 0.06
    gr = lambda t: RV * math.radians(t)
    with spazio(su):
        for u in (-0.36, -0.12, 0.12, 0.36):
            box(CF, u - 0.013, u + 0.013, a, b, -0.02, 0.026)
        for v in np.arange(a + 0.06, b - 0.05, 0.125):     # fascia di mezzo a foglie, ai lati i candelabri coi vasi
            posa(SF, D["acantino"], 0.0, v, 0.0, 0.10, 1, kz=0.125)
            for s in LAT:
                k = round((v - a) / 0.125)
                if k % 3 == 1:
                    bacca(SF, s * 0.24, v + 0.06, 0.0, 0.060, 7)
                else:
                    posa(SF, D["acantino"], s * 0.24, v, 0.0, 0.13, 1, kz=0.115)
        for s in LAT:
            for k in range(6):
                u = s * gr(15.6 + 13.5 * k)
                for e in (-0.135, 0.135):
                    box(CF, u + e - 0.016, u + e + 0.016, a, b, -0.02, 0.022)
                    box(CF, u + e * 1.27 - 0.010, u + e * 1.27 + 0.010, a, b, -0.02, 0.014)
                for j in range(4):
                    v = a + (b - a) * (j + 0.55) / 4
                    posa(SF, D["rosetta"], u, v, 0.0, 0.155)
                if k < 5:
                    u = s * gr(22.35 + 13.5 * k)
                    nervo(CO, [(u, a), (u, b)], 0.150, 0.0, 0.050)
                    lungo(SF, [(u - 0.022, a + 0.02), (u + 0.022, b - 0.02)] if k % 2 else [(u, a + 0.02), (u, b - 0.02)], 0.085, 0.075, 0.095, 0.034, 0.028)
    # fondo dell'arcone, col vano della porta
    w = 1.47
    solido(ML, [(-4.1, -1.0), (OP - w, -1.0), (OP - w, 4.60), (OP + w, 4.60), (OP + w, -1.0), (1.0, -1.0), (1.0, 7.5), (-4.1, 7.5)], [], -2.45, DF)
    blocchi(-4.0, OP - 1.90, -0.35, 1.02, 3, DF)
    blocchi(OP + 1.90, 0.78, -0.35, 1.02, 3, DF)


def muro_alto(D):
    fin = [(-1.63 + 0.79, 8.0)] + [(-1.63 + 0.79 * math.cos(t), 11.15 + 0.79 * math.sin(t)) for t in (math.pi * i / 16 for i in range(17))] + [(-1.63 - 0.79, 8.0)]
    ocu = giro(-1.65, 13.6, 0.28, 0.28, 16)
    x0, x1 = NAVE[0][0], NAVE[1][0]
    solido(MA, rett(x0, x1, 7.4, 15.0), [(fin, None), (ocu, -0.45 + DU)], DU - 0.7, DU)
    # vetrata: quadri bruni, croce smerigliata, cerchio bianco
    e = -2.70
    prisma(VB, fin, e - 0.10, e)
    for x, z in ((-2.42, 9.3), (-2.24, 8.9), (-1.41, 9.7), (-1.02, 9.3), (-2.24, 10.1), (-1.41, 8.9), (-2.24, 11.3), (-1.41, 10.92)):
        box(VO, x, x + (0.18 if x in (-2.42, -1.02) else 0.39), z, z + 0.39, e - 0.05, e + 0.003)
    box(VC, -1.85, -1.41, 8.0, 11.9, e - 0.05, e + 0.006)
    box(VC, -2.42, -0.84, 10.50, 10.92, e - 0.05, e + 0.0065)
    prisma(LA, giro(-1.55, 10.70, 0.30, 0.30, 18), e - 0.05, e + 0.012)
    anello(FE, giro(-1.55, 10.70, 0.28, 0.28, 18), giro(-1.55, 10.70, 0.31, 0.31, 18), [(0, e), (0, e + 0.022), (1, e + 0.022), (1, e)])
    for x in (-2.24, -1.85, -1.41, -1.02):
        h = 11.15 + math.sqrt(max(0, 0.79 ** 2 - (x + 1.63) ** 2))
        box(FE, x - 0.011, x + 0.011, 8.0, h, e, e + 0.020)
    for z in (8.9, 9.3, 9.7, 10.1, 10.5, 10.92, 11.3, 11.65):
        h = 0.79 if z < 11.15 else math.sqrt(0.79 ** 2 - (z - 11.15) ** 2)
        box(FE, -1.63 - h, -1.63 + h, z - 0.011, z + 0.011, e, e + 0.020)
    # mostra: stipiti, orecchie, archivolto, voluta in chiave
    arc = lambda r: [(-1.63 + r * math.cos(t), 11.15 + r * math.sin(t)) for t in (math.pi * i / 16 for i in range(17))]
    aperto(MA, [(-0.84, 8.1)] + arc(0.79) + [(-2.42, 8.1)], [(-0.60, 8.1)] + arc(1.03) + [(-2.66, 8.1)], [(0, DU - 0.05), (0, DU + 0.03), (0.4, DU + 0.035), (0.45, DU + 0.06), (0.85, DU + 0.06), (0.9, DU + 0.09), (1, DU + 0.09), (1, DU - 0.02)])
    for q in LAT:
        box(MA, *tra(1, -1.63 + q * 0.98, -1.63 + q * 1.19), 11.38, 11.50, DU - 0.02, DU + 0.09)
        box(MA, *tra(1, -1.63 + q * 1.00, -1.63 + q * 1.10), 8.1, 11.38, DU - 0.02, DU + 0.04)
    lsi.mensola(MA, -1.66, 11.95, 12.46, 0.30, DU + 0.02, 0.22)
    with faccia(0, DU, 0):
        box(BU, -1.95, -1.35, 13.3, 13.9, -0.50, -0.42)
        anello(MA, giro(-1.65, 13.6, 0.27, 0.27, 16), giro(-1.65, 13.6, 0.35, 0.35, 16), [(0, -0.1), (0, 0.02), (1, 0.02), (1, -0.05)])
        for k in range(5):
            box(FE, -1.90 + 0.125 * k - 0.006, -1.90 + 0.125 * k + 0.006, 13.32, 13.88, -0.10, -0.088)
            box(FE, -1.93, -1.37, 13.35 + 0.125 * k - 0.006, 13.35 + 0.125 * k + 0.006, -0.10, -0.088)
    # lesene, capitelli
    for a, b in ((-5.90, -5.0), (1.45, 2.42)):
        pl = [(a, DU), (a, DU + 0.12), (b, DU + 0.12), (b, DU)]
        box(MA, a, b, 7.6, 13.8, DU - 0.1, DU + 0.12)
        corsa(MA, pl, [(0.0, 13.50), (0.03, 13.52), (0.03, 13.57), (0.0, 13.59)], -0.1)
        corsa(MA, pl, [(0.0, 13.66), (0.03, 13.68), (0.05, 13.74), (0.09, 13.80), (0.10, 13.90), (0.0, 13.92)], -0.1)
    # trabeazione: segue la facciata coi risalti sulle lesene e gira sui fianchi
    (a, _), (b, _), (c1, d1), (c0, d0) = NAVE
    pl = [(c0, d0), (a, DU - 0.5), (a, DU + 0.12), (-5.0, DU + 0.12), (-5.0, DU), (1.45, DU), (1.45, DU + 0.12), (b, DU + 0.12), (b, DU - 0.5), (c1, d1)]
    corsa(MA, pl, [(0.0, 13.86), (0.02, 13.88), (0.02, 14.02), (0.035, 14.03), (0.035, 14.10), (0.075, 14.12), (0.075, 14.18), (0.01, 14.20), (0.01, 14.60), (0.06, 14.62), (0.07, 14.68), (0.12, 14.70), (0.14, 14.76), (0.26, 14.79), (0.28, 14.90), (0.34, 14.93), (0.38, 15.02), (0.38, 15.06)], -0.35)
    corsa(SP, pl, [(0.27, 14.885), (0.345, 14.925), (0.390, 15.015), (0.392, 15.065), (0.0, 15.09)], -0.35)
    for k in range(-3, 4):
        x = -1.73 + 0.86 * k
        triglifo(x, DU + 0.01)
    for x in (-5.45, 1.93):
        triglifo(x, DU + 0.13)


def triglifo(x, d):
    for q in (-0.110, 0.0, 0.110):
        box(MA, x + q - 0.040, x + q + 0.040, 14.20, 14.58, d - 0.02, d + 0.040)
        box(MA, x + q - 0.026, x + q + 0.026, 14.045, 14.115, d, d + 0.050)
    box(MA, x - 0.165, x + 0.165, 14.20, 14.58, d - 0.02, d + 0.016)
    box(MA, x - 0.180, x + 0.180, 14.555, 14.62, d - 0.02, d + 0.055)
    box(MA, x - 0.175, x + 0.175, 14.11, 14.185, d, d + 0.085)


def corpi_dietro():
    """navata col tetto a padiglione, corpo basso sul Corso, retro, campanile (visti solo dall'alto: stimati)."""
    (a, da), (b, _), (c1, d1), (c0, d0) = NAVE
    lastra(MA, [(a + 0.02, DU - 0.65), (c0, d0), (c1, d1), (b - 0.02, DU - 0.65)], 5.0, 14.9)
    m0, m1 = (a + b) / 2, (c0 + c1) / 2
    e, zg, zc = 0.42, 15.07, 16.45
    q = [(a - e, DU + 0.42), (b + e, DU + 0.42), (c1 + e, d1 - 0.35), (c0 - e, d0 - 0.35), (m0, DU - 3.9), (m1 - 0.1, (d0 + d1) / 2 - 0.35)]
    z = [zg, zg, zg, zg, zc, zc]
    v = [kit.P(x, h, d) for (x, d), h in zip(q, z)] + [kit.P(x, zg - 0.05, d) for x, d in q[:4]]
    kit.add(TE, v, [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5], [6, 9, 8, 7]] + [[i, 6 + i, 6 + (i + 1) % 4, (i + 1) % 4] for i in range(4)])
    for p0, p1 in ((q[0], q[4]), (q[1], q[4])):
        tube(TE, (p0[0], zg, p0[1]), (p1[0], zc, p1[1]), 0.10, 0.10, 6)
    tube(TE, (q[4][0], zc + 0.02, q[4][1]), (q[5][0], zc + 0.02, q[5][1]), 0.11, 0.11, 6)
    n = 34
    for k in range(n):                                     # la fila di coppi in gronda
        x = a - 0.36 + (b - a + 0.72) * (k + 0.5) / n
        tube(TE, (x, zg + 0.18, DU - 0.10), (x, zg + 0.025, DU + 0.47), 0.085, 0.095, 6)
    # finestre alte sul fianco destro (stimate)
    al = math.atan2(c1 - b, DU - d1)
    with faccia(b, DU, math.pi / 2 - al):
        for x in (6.0, 13.0, 20.0, 27.0):
            f = [(x + 0.55, 10.2), (x + 0.55, 12.2)] + [(x + 0.55 * math.cos(t), 12.2 + 0.55 * math.sin(t)) for t in (math.pi * i / 8 for i in range(1, 8))] + [(x - 0.55, 12.2), (x - 0.55, 10.2)]
            prisma(BI, f, -0.05, 0.012)
            g = [(x + (u - x) * 1.36, 10.2 + (h - 10.2) * 1.07) for u, h in f]
            aperto(MA, f, g, [(0, -0.02), (0, 0.06), (1, 0.06), (1, -0.02)])
            box(MA, x - 0.80, x + 0.80, 10.02, 10.2, -0.02, 0.10)
    # corpo basso
    lastra(ML, [(5.50, -0.55), (2.3, -0.55), (2.3, DU - 0.1), (c1 - 0.2, d1), FIANCO[2], FIANCO[1]], -2.0, 8.0)
    lastra(TG, [(5.2, -2.4), (2.4, -2.4), (c1, d1 + 0.1), (FIANCO[2][0] - 0.25, FIANCO[2][1] + 0.3), (FIANCO[1][0] - 0.25, FIANCO[1][1])], 7.8, 8.14)
    lastra(ML, [(c0, d0), (-6.95, -39.1), (6.70, -41.3), (c1, d1 + 0.5)], -2.0, 13.9)
    lastra(ML, [(-6.95, -34.2), (-6.95, -39.0), (0, -40.0), (0, -34.2)], -2.0, 14.0)
    corsa(MA, [(FIANCO[2][0], d1 + 0.6), (FIANCO[2][0], FIANCO[2][1]), (c0 + 0.05, -39.1), (c0 + 0.05, -34.0)], [(0.0, 13.55), (0.06, 13.60), (0.10, 13.72), (0.20, 13.80), (0.24, 13.95), (0.0, 14.0)], -0.3)
    for p, q_ in zip(FIANCO, FIANCO[1:]):
        al = math.atan2(q_[0] - p[0], p[1] - q_[1])
        L = math.dist(p, q_)
        with faccia(*p, math.pi / 2 - al):
            box(ZO, 0.0 if p is not FIANCO[0] else 3.2, L, -2.0, 0.95, -0.2, 0.05)
            for x in np.arange(5.0, L - 2, 7.2) if p is FIANCO[0] else (6.5,):      # finestrelle come quella della facciata (stimate)
                anello(ML, rett(x - 0.25, x + 0.25, 4.90, 5.60), rett(x - 0.36, x + 0.36, 4.80, 5.72), [(0, -0.05), (0, 0.02), (1, 0.03), (1, -0.05)])
                box(BI, x - 0.26, x + 0.26, 4.89, 5.61, -0.05, 0.012)
    campanile()


def campanile():
    x0, x1, d0, d1 = -11.15, -7.05, -38.05, -34.0
    pl = [(x0, d1), (x1, d1), (x1, d0), (x0, d0), (x0, d1)]
    lastra(CA, pl[:4][::-1], -2.0, 27.6)
    for z in (13.9, 20.4):
        corsa(CA, pl, [(0.0, z - 0.45), (0.05, z - 0.42), (0.07, z - 0.28), (0.16, z - 0.20), (0.22, z - 0.05), (0.22, z), (0.0, z + 0.06)], -0.3)
    corsa(CA, pl, [(0.0, 26.7), (0.06, 26.74), (0.08, 26.95), (0.20, 27.05), (0.30, 27.25), (0.36, 27.42), (0.36, 27.52), (0.0, 27.6)], -0.4)
    c, m = ((x0 + x1) / 2, (d0 + d1) / 2), 2.05
    for az in (0, math.pi / 2, math.pi, -math.pi / 2):
        with faccia(*c, az):
            for q in LAT:
                box(CA, *tra(q, m - 0.55, m), 14.0, 26.7, m - 0.1, m + 0.07)
            for zb, zs, w in ((15.2, 17.6, 0.62), (21.6, 24.3, 0.78)):
                f = [(w, zb), (w, zs)] + [(w * math.cos(t), zs + w * math.sin(t)) for t in (math.pi * i / 8 for i in range(1, 8))] + [(-w, zs), (-w, zb)]
                prisma(BI, f, m - 0.1, m + 0.015)
                aperto(CA, f, [(u * 1.28, zb + (h - zb) * 1.06) for u, h in f], [(0, m - 0.05), (0, m + 0.08), (1, m + 0.08), (1, m - 0.05)])
                box(CA, -w * 1.4, w * 1.4, zb - 0.22, zb, m - 0.05, m + 0.12)
    v = [kit.P(x, 27.58, d) for x, d in ((x0 - 0.3, d1 + 0.3), (x1 + 0.3, d1 + 0.3), (x1 + 0.3, d0 - 0.3), (x0 - 0.3, d0 - 0.3))] + [kit.P(c[0], 28.6, c[1])]
    kit.add(TE, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])


# ---- portale della chiesa -------------------------------------------------------------------------------------------------------------
def fusto(mat, x, d, z0, z1, r0, r1, n=20, cavo=0.018):
    """colonna scanalata in un pezzo solo."""
    v, m = [], 3 * n
    zz = [z0, z0 + (z1 - z0) * 0.33, z1]
    for z, r in zip(zz, (r0, r0, r1)):
        for i in range(n):
            for e, g in ((0.10, 0.0), (0.5, cavo), (0.90, 0.0)):
                a = 2 * math.pi * (i + e) / n
                v.append(kit.P(x + (r - g) * math.cos(a), z, d + (r - g) * math.sin(a)))
    kit.add(mat, v, [[j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m] for j in range(2) for i in range(m)] + [list(range(m)), list(range(2 * m, 3 * m))[::-1]])


def gruppi(mat, x0, x1, z0, z1, d, passo, n=3, w=0.022, p=0.042):
    """terne di scanalature a distanza regolare."""
    k = max(1, round((x1 - x0) / passo))
    for i in range(k):
        c = x0 + (x1 - x0) * (i + 0.5) / k
        for j in range(n):
            box(mat, c + (j - (n - 1) / 2) * p - w / 2, c + (j - (n - 1) / 2) * p + w / 2, z0, z1, d - 0.02, d + 0.0025)


def rampante(mat, prof, zi=6.176, zb=5.49, k=0.495):
    """cornice a due spioventi tagliata in piano al piede: prof = [(h sopra la linea di dentro, d)]."""
    co = 1 / math.sqrt(1 + k * k)
    v = []
    for h, d in prof:
        c = zi + h / co
        e = (c - zb) / k
        v += [kit.P(OP - e, zb, d), kit.P(OP, c, d), kit.P(OP + e, zb, d)]
    n = len(prof)
    kit.add(mat, v, [[3 * i + j, 3 * i + j + 1, 3 * ((i + 1) % n) + j + 1, 3 * ((i + 1) % n) + j] for i in range(n) for j in (0, 1)] + [[3 * i for i in range(n)], [3 * i + 2 for i in range(n)][::-1]])


def portale(D):
    # stipiti consunti coi candelabri, architrave della porta
    box(ZO, OP - 1.25, OP + 1.25, -0.5, 0.08, -2.6, -1.70)
    for s in LAT:
        box(CO, *tra(1, OP + s * 1.10, OP + s * 1.50), -0.4, 4.30, -2.40, -1.72)
        for a, b in ((1.10, 1.14), (1.425, 1.47)):
            box(CF, *tra(1, OP + s * a, OP + s * b), 1.15, 3.98, -1.75, -1.685)
        tralcio(D, OP + s * 1.283, 1.35, 3.96, 0.082, -1.72, s)
        rotta(*tra(1, OP + s * 1.10, OP + s * 1.47), 0.1, 1.35, -1.715, 60, 0.05)
        rotta(*tra(1, OP + s * 1.12, OP + s * 1.45), 1.35, 2.1, -1.71, 14, 0.035)
        with faccia(OP + s * 1.10, 0, -s * math.pi / 2):   # la spalletta, verso la porta
            rotta(*tra(-s, 1.74, 2.15), 0.1, 1.5, 0.0, 26, 0.03)
    box(CO, OP - 1.50, OP + 1.50, 4.02, 4.60, -2.40, -1.72)
    gruppi(SO, OP - 1.10, OP + 1.10, 4.06, 4.17, -1.72, 0.17, 3, 0.018, 0.034)
    for s in LAT:
        lca.conchiglia(OP + s * 1.27, 4.04, 0.13, -1.72, 0.03, 7, SF)
    fila([(OP - 1.46, -1.72), (OP + 1.46, -1.72)], 0.0, 0.062, fogliolina(SF, 4.20, 4.27, 0.0, 0.045), 0.1)
    corsa(CF, [(OP - 1.47, -1.72), (OP + 1.47, -1.72)], [(0.05, 4.27), (0.06, 4.30), (0.04, 4.31), (0.04, 4.40), (0.10, 4.42), (0.12, 4.47), (0.0, 4.50)], -0.05)
    fila([(OP - 1.46, -1.68), (OP + 1.46, -1.68)], 0.0, 0.062, dente(CF, 4.31, 4.395, 0.045), 0.1)
    # cartella a nuvola sopra la porta
    nu = [(0.20, 0.0), (0.185, 0.045), (0.12, 0.055), (0.09, 0.095), (0.0, 0.085), (-0.09, 0.095), (-0.12, 0.055), (-0.185, 0.045), (-0.20, 0.0), (-0.185, -0.045), (-0.12, -0.055), (-0.09, -0.095), (0.0, -0.085), (0.09, -0.095), (0.12, -0.055), (0.185, -0.045)]
    prisma(CF, [(OP + x, 4.13 + z) for x, z in nu], -1.75, -1.655)
    anello(SF, [(OP + x * 0.84, 4.13 + z * 0.80) for x, z in nu], [(OP + x, 4.13 + z) for x, z in nu], [(0, -1.67), (0, -1.645), (1, -1.645), (1, -1.70)])
    for k in range(3):
        for j in range(7 - (k != 1)):
            box(LT, OP - 0.115 + 0.034 * j + 0.012 * (k != 1), OP - 0.093 + 0.034 * j + 0.012 * (k != 1), 4.086 + 0.032 * k, 4.106 + 0.032 * k, -1.66, -1.6525)
    # lesene dietro le colonne
    for s in LAT:
        x0, x1 = tra(1, OP + s * 1.47, OP + s * 1.95)
        box(CO, x0, x1, -0.4, 4.60, -1.75, DF + 0.055)
        for x in (x0 + 0.02, x1 - 0.02):
            box(CF, x - 0.02, x + 0.02, 1.2, 3.98, DF, DF + 0.085)
        corsa(CO, [(x0, DF), (x0, DF + 0.055), (x1, DF + 0.055), (x1, DF)], [(0.0, 3.96), (0.03, 3.98), (0.03, 4.01), (0.0, 4.02)], -0.05)
        for k in range(4):
            posa(SF, D["acantino"], x0 + 0.48 * (k + 0.5) / 4, 4.03, DF + 0.055, 0.13, 1, kz=0.20)
        for k in range(3):
            posa(SF, D["acantino"], x0 + 0.48 * (k + 1) / 4, 4.14, DF + 0.070, 0.13, 1, kz=0.20)
        corsa(CF, [(x0, DF), (x0, DF + 0.055), (x1, DF + 0.055), (x1, DF)], [(0.05, 4.35), (0.075, 4.38), (0.08, 4.44), (0.0, 4.46)], -0.05)
        tralcio(D, (x0 + x1) / 2 + s * 0.06, 1.4, 3.9, 0.075, DF + 0.055, s)
        rotta(x0, x1, 0.1, 1.5, DF + 0.05, 34, 0.05)
        a, b = tra(1, OP + s * 1.86, OP + s * 2.32)        # cornicetta all'altezza del fregio
        corsa(CO, [(a, DF), (b, DF)], [(0.0, 5.03), (0.03, 5.05), (0.05, 5.12), (0.10, 5.15), (0.12, 5.22), (0.0, 5.26)], -0.1)
    # piedistalli dei leoni, colonne
    for s in LAT:
        a, b = tra(1, OP + s * 1.40, OP + s * 1.785)
        pl = [(a, DF), (a, -0.745), (b, -0.745), (b, DF)]
        box(ZO, a + 0.02, b - 0.02, -0.4, 1.21, DF, -0.76)
        corsa(ZO, pl, [(0.13, -0.5), (0.13, 0.27), (0.095, 0.31), (0.07, 0.39), (0.03, 0.43), (0.0, 0.50), (0.0, 0.97), (0.03, 1.0), (0.05, 1.07), (0.10, 1.10), (0.115, 1.19), (0.0, 1.225)], -0.1)
        n = 26 if s < 0 else 60
        rotta(a - 0.10, b + 0.10, 0.02, 0.40, -0.63, n, 0.05, ZS)
        rotta(a + 0.02, b - 0.02, 0.45, 1.0, -0.74, n, 0.05, ZS)
        rotta(a - 0.08, b + 0.08, 1.02, 1.20, -0.66, n // 2, 0.05, ZS)
        for q in LAT:
            with faccia(a if q < 0 else b, 0, q * math.pi / 2):
                rotta(*tra(q, 0.78, 1.55), 0.05, 1.15, 0.03, n, 0.06, ZS)
        x = OP + s * 1.59
        posa(LN, D["leone"], x, 1.225, -0.955, 1.0, -s)
        lathe(CO, x, -1.35, 0.0, [(1.20, 0.215), (1.26, 0.215), (1.29, 0.225), (1.33, 0.205), (1.36, 0.180), (1.39, 0.200), (1.43, 0.195), (1.46, 0.165)], seg=18)
        fusto(CO, x, -1.35, 1.46, 4.08, 0.160, 0.146)
        lathe(CF, x, -1.35, 0.0, [(4.06, 0.146), (4.075, 0.170), (4.10, 0.176), (4.12, 0.166), (4.13, 0.150)], seg=18)
        for i in range(12):
            az = 2 * math.pi * i / 12
            if math.cos(az) > -0.5:
                with faccia(x, -1.35, az):
                    scaglia(SF, 0.0, 4.165, 0, 1, 0.075, 0.085, 0.150, 0.020)
        gsb.capitello(D, x, -1.35, 0.150, 4.20, 4.49)
        box(CO, x - 0.20, x + 0.20, 4.485, 4.56, -1.55, -1.15)
    # architrave: soffitto a lacunari, perle, terne di scanalature, foglie
    a, b = OP - 1.84, OP + 1.84
    pl = [(a, DF), (a, -1.11), (b, -1.11), (b, DF)]
    box(CO, a + 0.02, b - 0.02, 4.555, 5.48, DF - 0.05, -1.14)
    corsa(CO, pl, [(-0.02, 4.55), (-0.02, 4.585), (0.0, 4.59), (0.0, 4.70), (0.02, 4.715), (0.02, 4.73), (0.0, 4.74), (0.045, 4.815), (0.055, 4.83), (0.0, 4.845)], -0.1)
    fila(pl, -0.012, 0.042, lca.perla(SF, 4.572, 0.016), 0.1)
    gruppi(SO, a, b, 4.605, 4.695, -1.11, 0.245, 3, 0.020, 0.040)
    fila(pl, 0.0, 0.083, fogliolina(SF, 4.742, 4.825, 0.0, 0.055, 1.0, 0.028), 0.1)
    with spazio(lambda u, v, h: (u, 4.556 - h, v)):
        n = 12
        for k in range(n):
            x0, x1 = a + 0.06 + (3.56 / n) * k, a + 0.06 + (3.56 / n) * (k + 1)
            if abs((x0 + x1) / 2 - OP) > 1.36:
                continue
            for v0, v1 in ((-1.57, -1.365), (-1.335, -1.15)):
                anello(CF, rett(x0 + 0.045, x1 - 0.045, v0 + 0.035, v1 - 0.035), rett(x0 + 0.01, x1 - 0.01, v0, v1), [(0, -0.01), (0, 0.022), (1, 0.030), (1, -0.01)])
                posa(SF, D["rosetta"], (x0 + x1) / 2, (v0 + v1) / 2, 0.0, 0.115)
    # fregio col toro, i girali, i putti; ai capi i rotoli scritti
    box(FO, a + 0.01, b - 0.01, 4.84, 5.19, -1.5, -1.122)
    kf = 0.985
    for s in LAT:
        posa(ST, D["fregio"], OP, 4.848, -1.115, kf, s)
    posa(ST, D["toro_fregio"], OP, 4.848, -1.112, kf)
    for s in LAT:
        x0, x1 = tra(1, OP + s * 1.615, OP + s * 1.785)
        prisma(LE, [(x0, 4.88), (x1, 4.88), (x1 + 0.02, 5.15), (x0 - 0.01, 5.17)], -1.13, -1.082)
        for k, r in enumerate((0.046, 0.030)):
            tube(LE, (x0 - 0.02, 5.165 if k == 0 else 4.875, -1.075), (x1 + 0.03, 5.165 if k == 0 else 4.875, -1.075), r, r, 8)
        for k in range(6):
            w = 0.135 - 0.02 * (k % 3)
            for j in range(4):
                if CASO.random() < 0.9:
                    x = x0 + 0.022 + w * j / 4
                    box(SO, x, x + 0.010, 4.92 + 0.036 * k, 4.943 + 0.036 * k, -1.09, -1.0805)
                    box(SO, x + 0.010, x + 0.022, *((4.92, 4.927) if j % 2 else (4.936, 4.943)), -1.09, -1.0805) if k == 0 else None
    # ovoli e cornice con le scanalature a gruppi
    corsa(CO, pl, [(0.0, 5.18), (0.01, 5.19), (0.055, 5.26), (0.12, 5.285), (0.125, 5.32), (0.175, 5.335), (0.185, 5.42), (0.215, 5.44), (0.215, 5.488), (0.0, 5.49)], -0.1)
    lgr.ovoli(pl, 0.018, 5.195, 5.275, 0.092, 0.045)
    gruppi(SO, a - 0.17, b + 0.17, 5.35, 5.41, -0.93, 0.265, 4, 0.020, 0.038)
    timpano(D)


def timpano(D):
    d0, d1 = -1.17, -0.90
    zi, k = 6.176, 0.495
    prisma(FO, [(OP - 1.95, 5.49), (OP + 1.95, 5.49), (OP, 6.45)], DF - 0.05, d0)
    fila([(OP - 2.03, d1 - 0.02), (OP + 2.03, d1 - 0.02)], 0.0, 0.056, fogliolina(SF, 5.49, 5.535, -0.02, 0.018, 1.0, 0.012), 0.1)
    box(CO, OP - 2.03, OP + 2.03, 5.485, 5.505, d0, d1 - 0.012)
    rampante(CO, [(0.0, d0 - 0.05), (0.0, d0 + 0.03), (0.015, d0 + 0.035), (0.060, d0 + 0.085), (0.075, d0 + 0.10), (0.115, d0 + 0.12), (0.145, d1 - 0.065), (0.150, d1 - 0.065), (0.225, d1 - 0.065), (0.235, d1 - 0.035), (0.245, d1 - 0.035), (0.29, d1), (0.31, d1), (0.30, DF - 0.05)])
    rampante(SP, [(0.285, d1 - 0.02), (0.300, d1 + 0.006), (0.318, d1 + 0.004), (0.312, DF)])
    co = 1 / math.sqrt(1 + k * k)
    for s in LAT:
        L = lambda h, t0, t1: [(OP + s * ((zi + h / co - z) / k), z) for z in (t0, t1)]
        q = L(0.0, 5.56, zi - 0.03)
        for x, z, tx, tz in lgr.in_fila(q if s < 0 else q[::-1], 0.092):
            with spazio(lambda u, v, h, p=kit.P: (x + u * tx - v * tz, z + u * tz + v * tx, h)):
                uovo_(0.0, 0.040, d0 + 0.050, 0.031, 0.036, 0.034)
                for e in LAT:
                    nervo(SF, [(e * 0.040, 0.004), (e * 0.040, 0.040), (e * 0.036, 0.076)], 0.014, d0 + 0.04, d0 + 0.085)
        q = L(0.0, 5.52, zi + 0.06)
        lgr.dentelli_su(q if s < 0 else q[::-1], 0.150, 0.222, d1 - 0.075, d1 - 0.036, 0.052)
        for x, z, tx, tz in lgr.in_fila(L(0.268, 5.52, zi + 0.268 / co), 0.066):
            scaglia(SF, x, z, s * abs(tz), abs(tx), 0.056, 0.050, d1 - 0.018, 0.022)
    # nel campo: Padre Eterno, nuvola di testine, angeli distesi
    kf = 0.985
    posa(ST, D["padre"], OP, 5.505, d0 - 0.005, kf)
    posa(ST, D["nuvola"], OP, 5.500, d0 + 0.02, kf)
    for s in LAT:
        posa(ST, D["angioletti"], OP + (0.02 if s < 0 else 0), 5.505, d0, kf, s)


def uovo_(x, z, d, rx, rz, alto, n=8):
    v = [kit.P(x + rx * q * math.cos(2 * math.pi * k / n), z + rz * q * math.sin(2 * math.pi * k / n), d + e * alto) for q, e in ((1.0, 0.0), (0.70, 0.75)) for k in range(n)] + [kit.P(x, z, d + alto)]
    kit.add(SF, v, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [[n + k, n + (k + 1) % n, 2 * n] for k in range(n)])


def porta():
    d, w, z0, z1 = DQ, 1.10, 0.08, 4.18
    box(BU, OP - w - 0.1, OP + w + 0.1, 0.0, 4.4, d - 0.5, d - 0.10)
    box(PO, OP - w - 0.03, OP + w + 0.03, z0, z1, d - 0.12, d)
    c = 2 * w / 4
    alt = (z1 - 0.62) / 8
    for i in range(4):
        x0, x1 = OP - w + c * i, OP - w + c * (i + 1)
        for j in range(8):
            a, b = 0.62 + alt * j, 0.62 + alt * (j + 1)
            t = tacche(x0 + 0.065, x1 - 0.065, a + 0.045, b - 0.045, 0.040)
            g = tacche(x0 + 0.100, x1 - 0.100, a + 0.080, b - 0.080, 0.040)
            anello(PO, g, t, [(0, d - 0.02), (0, d + 0.012), (0.4, d + 0.030), (1, d + 0.030), (1, d - 0.02)])
        for a, b in ((0.12, 0.34), (0.38, 0.59)):
            box(PO, x0 + 0.02, x1 - 0.02, a, b, d - 0.02, d + 0.018)
    for x, e in ((OP - c, 0.012), (OP, 0.030), (OP + c, 0.012)):
        box(BU, x - 0.006, x + 0.006, 0.10, 2.42 if e < 0.02 else z1, d - 0.01, d + 0.0035)
    box(PO, OP - 0.035, OP + 0.035, 0.10, z1, d - 0.02, d + 0.026)
    box(PO, OP - c, OP + c, 2.40, 2.45, d - 0.02, d + 0.024)
    for s in LAT:                                          # borchie lungo il bordo
        for k in range(15):
            bacca(FE, OP + s * (w - 0.032), 0.30 + 0.26 * k, d, 0.017, 5)
    for k in range(9):
        bacca(FE, OP - 1.0 + 0.25 * k, z1 - 0.20, d, 0.015, 5)


# ---- convento: ala a sinistra ------------------------------------------------------------------------------------------------------------
LOGGE = (3.05, 7.72)                                       # mezzo delle due logge (in s)
ARCO_L = [(1.50, 9.98), (1.42, 10.14), (1.27, 10.29), (1.09, 10.38), (1.07, 10.46), (0.88, 10.50), (0.70, 10.58), (0.57, 10.74), (0.545, 10.84), (0.45, 10.95), (0.26, 11.08), (0.0, 11.14)]


def loggia(m, e=0.0):
    """contorno dell'apertura (ascissa = -s), allargato di e."""
    r = []
    for x, z in ARCO_L:
        l = math.hypot(x * 0.45, z - 9.6)
        r.append((x + e * x * 0.45 / l * 1.0, z + e * (z - 9.6) / l))
    r[0] = (1.50 + e, 9.98)
    des = [(m + x, z) for x, z in r]
    return [(m + 1.50 + e, 7.80)] + des + [(m - x, z) for x, z in r[::-1][1:]] + [(m - 1.50 - e, 7.80)]


def muro_convento(D):
    x = lambda s: -s
    arch = [(x(SV) + 1.10, -1.0)] + [(x(SV) + 1.10 * math.cos(t), 2.96 + 1.10 * math.sin(t)) for t in (math.pi * i / 18 for i in range(19))] + [(x(SV) - 1.10, -1.0)]
    vani = [(rett(-8.60, -7.35, 0.22, 2.95), -0.32), (rett(-8.55, -7.45, 3.58, 4.45), -0.40), (rett(-10.72, -10.15, 0.35, 1.0), -0.10), (rett(-0.82, -0.15, 5.52, 6.30), -0.38),
            ([(1.40, 8.0)] + [(1.0 + 0.40 * math.cos(t), 9.0 + 0.40 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))] + [(0.60, 8.0)], -0.34)]
    with faccia(CV, 0, math.pi / 2):
        bordo = [(-10.80, -1.0)] + arch[::-1] + [(2.40, -1.0), (2.40, 12.40), (-10.80, 12.40)]
        solido(MC, bordo, vani + [(loggia(x(m)), None) for m in LOGGE], -0.55, 0.0)
        # porta-finestra e finestre
        box(LG, -8.60, -7.35, 0.22, 2.95, -0.36, -0.29)
        for a, b in ((-8.55, -8.00), (-7.95, -7.40)):
            box(BI, a + 0.09, b - 0.09, 0.85, 2.80, -0.30, -0.282)
            anello(LG, rett(a + 0.09, b - 0.09, 0.85, 2.80), rett(a, b, 0.26, 2.92), [(0, -0.30), (0, -0.255), (1, -0.255), (1, -0.31)])
            anello(LG, rett(a + 0.12, b - 0.12, 0.40, 0.72), rett(a + 0.08, b - 0.08, 0.36, 0.76), [(0, -0.27), (0, -0.25), (1, -0.235), (1, -0.27)])
        box(LA, -7.80, -7.62, 1.85, 1.97, -0.285, -0.279)
        box(TG, -8.68, -7.28, 0.12, 0.24, -0.3, 0.06)
        box(BU, -8.55, -7.45, 3.58, 4.45, -0.42, -0.36)
        for a in (-8.52, -8.01, -7.50):
            box(LG, a - 0.03, a + 0.03, 3.60, 4.44, -0.38, -0.33)
        box(TG, -8.62, -7.38, 3.49, 3.585, -0.38, 0.05)
        box(AL, -10.72, -10.15, 0.35, 1.0, -0.12, -0.055)
        box(BU, -0.80, -0.17, 5.54, 6.28, -0.40, -0.35)
        for a in (-0.76, -0.49, -0.21):
            box(LG, a - 0.025, a + 0.025, 5.56, 6.27, -0.37, -0.32)
        prisma(BI, [(1.42, 8.0)] + [(1.0 + 0.42 * math.cos(t), 9.0 + 0.42 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))] + [(0.58, 8.0)], -0.36, -0.30)
        box(LG, 0.975, 1.025, 8.0, 9.4, -0.31, -0.27)
        box(LG, 0.60, 1.40, 8.95, 9.0, -0.31, -0.27)
        # risalto liscio fra le due logge
        box(MC, -5.90, -5.05, -0.5, 11.55, -0.1, 0.035)
        # marcapiano, mensole, davanzali
        mens = [1.27, 4.83, 6.07, 9.40]
        pl = [(-10.80, 0.0)]
        for s in mens[::-1]:
            pl += [(-s - 0.20, 0.0), (-s - 0.20, 0.10), (-s + 0.20, 0.10), (-s + 0.20, 0.0)]
        pl += [(0.0, 0.0)]
        corsa(LC, pl, [(0.0, 7.46), (0.02, 7.47), (0.03, 7.53), (0.06, 7.545), (0.075, 7.60), (0.12, 7.62), (0.13, 7.69), (0.165, 7.715), (0.17, 7.80), (0.0, 7.825)], -0.12)
        corsa(SP, pl, [(0.128, 7.68), (0.172, 7.71), (0.182, 7.79), (0.180, 7.82), (0.0, 7.845)], -0.12)
        for s in mens:
            lsi.mensola(LC, -s, 6.88, 7.48, 0.235, 0.0, 0.225)
            for q in LAT:
                ricciolo(SF, -s + q * 0.055, 7.36, 0.055, 0.17, 0.245, q, 1.1, 0.4)
            posa(SF, D["acantino"], -s, 6.90, 0.10, 0.20, 1, kz=0.24)
        for m in LOGGE:
            finestrone(D, -m)
        # pluviale bruno
        tube(PL, (-0.90, 2.1, 0.08), (-0.90, 7.30, 0.08), 0.055, 0.055, 8)
        gomito = [(-0.90, 7.30, 0.08), (-0.84, 7.62, 0.22), (-0.70, 7.95, 0.33), (-0.64, 8.12, 0.32), (-0.74, 8.20, 0.24), (-0.88, 8.08, 0.12), (-0.91, 8.0, 0.08)]
        for p, q in zip(gomito, gomito[1:]):
            tube(PL, p, q, 0.055, 0.055, 8)
        tube(PL, (-0.91, 7.98, 0.08), (-0.91, 11.0, 0.08), 0.052, 0.052, 8)
        lathe(PL, -0.91, 0.15, 0.0, [(11.0, 0.05), (11.12, 0.10), (11.42, 0.18), (11.72, 0.20), (11.74, 0.14)], seg=10)
        for z in (2.9, 5.0, 6.9, 9.0, 10.6):
            box(PL, -0.985, -0.825, z, z + 0.035, -0.01, 0.145)
        # tondi: il toro coronato e lo scudo
        c, z, r = -3.05, 7.13, 0.375
        prisma(CF, giro(c, z, r, r, 26), -0.02, 0.045)
        anello(CF, giro(c, z, r * 0.92, r * 0.92, 26), giro(c, z, r * 1.03, r * 1.03, 26), [(0, 0.0), (0, 0.062), (1, 0.062), (1, 0.0)])
        posa(ST, D["toro"], c + 0.02, z + 0.02, 0.035, r * 0.88)
        intorno("TAVRO", c, z, r * 0.80, math.radians(200), math.radians(118), 0.046, 0.0465)
        intorno("NON BOVI", c, z, r * 0.80, math.radians(66), math.radians(-28), 0.046, 0.0465)
        c = -7.72
        z = 7.0
        prisma(CF, giro(c, z, r, r, 26), -0.02, 0.040)
        anello(CF, giro(c, z, r * 0.84, r * 0.84, 26), giro(c, z, r * 1.03, r * 1.03, 26), [(0, 0.0), (0, 0.075), (1, 0.075), (1, 0.0)])
        sc = [(-0.17, 0.20), (0.0, 0.15), (0.17, 0.20), (0.19, 0.08), (0.17, -0.10), (0.0, -0.25), (-0.17, -0.10), (-0.19, 0.08)]
        prisma(CO, [(c + a, z + b) for a, b in sc], 0.0, 0.075)
        anello(CF, [(c + a * 0.82, z + b * 0.82 + 0.004) for a, b in sc], [(c + a, z + b) for a, b in sc], [(0, 0.05), (0, 0.092), (1, 0.092), (1, 0.05)])
        portale_convento(D)
        cornicione_convento()


def intorno(testo, c, z, r, a0, a1, alto, d):
    """lettere in tondo."""
    n = len(testo)
    for i, l in enumerate(testo):
        if l == " ":
            continue
        a = a0 + (a1 - a0) * (i + 0.5) / n
        with spazio(lambda u, v, h: (c + r * math.cos(a) + u * math.sin(a) + v * math.cos(a), z + r * math.sin(a) - u * math.cos(a) + v * math.sin(a), h)):
            kit.inscription(l, -alto * 0.42, alto * 0.42, 0.0, alto, d, LT, 3)


def finestrone(D, c):
    """loggia vetrata: pilastrini, arco mistilineo coi riccioli, chiave a voluta, vetri verdini."""
    e = -0.52
    prisma(VV, loggia(c, 0.0), e - 0.05, e)
    g0, g1 = loggia(c, 0.0), loggia(c, 0.125)
    aperto(LC, g0[1:-1], g1[1:-1], [(0, -0.10), (0, 0.055), (0.30, 0.060), (0.36, 0.085), (0.80, 0.085), (0.86, 0.120), (1, 0.120), (1, -0.02)])
    corsa(LG, [(c - 1.50, e), (c + 1.50, e)], [(0.0, 9.28), (0.06, 9.29), (0.06, 9.33), (0.09, 9.35), (0.09, 9.42), (0.0, 9.43)], -0.03)
    for x in (-0.78, 0.0, 0.72):
        box(AL, c + x - 0.045, c + x + 0.045, 7.80, 9.28, e, e + 0.055)
        box(BI, c + x - 0.012, c + x + 0.012, 7.80, 9.28, e, e + 0.058)
    box(AL, c - 0.78, c + 0.72, 9.20, 9.28, e, e + 0.050)
    box(AL, c - 0.78, c + 0.72, 7.80, 7.88, e, e + 0.050)
    for q in LAT:
        a, b = tra(1, c + q * 1.50, c + q * 1.86)
        pl = [(a, 0.0), (a, 0.055), (b, 0.055), (b, 0.0)]
        box(LC, a, b, 7.80, 9.90, -0.12, 0.055)
        box(LC, a + 0.075, b - 0.075, 7.95, 9.62, -0.02, 0.085)
        corsa(LC, pl, [(0.0, 7.82), (0.035, 7.84), (0.035, 7.92), (0.0, 7.95)], -0.05)
        corsa(LC, pl, [(0.0, 9.70), (0.015, 9.72), (0.03, 9.80), (0.065, 9.84), (0.075, 9.90), (0.10, 9.92), (0.105, 10.0), (0.0, 10.02)], -0.1)
        ricciolo(SF, c + q * 1.46, 10.04, 0.085, 0.02, 0.15, q, 1.4, 0.36)
        # mensolina a foglia dentro l'arco, sotto il ricciolo
        with faccia(c + q * 1.50, -0.14, -q * math.pi / 2):
            posa(SF, D["acantino"], 0.0, 9.42, 0.0, 0.20, 1, kz=0.26)
            nervo(LC, [(0.0, 9.36), (0.0, 9.60), (0.0, 9.98)], [0.08, 0.12, 0.16], 0.0, 0.095)
    lsi.mensola(LC, c - 0.0, 11.10, 11.82, 0.20, 0.04, 0.20)


def cornicione_convento():
    pl = [(-10.80, 0.12), (-10.60, 0.12), (-10.60, 0.0), (-6.0, 0.0), (-6.0, 0.12), (-4.92, 0.12), (-4.92, 0.0), (-0.22, 0.0), (-0.22, 0.12), (2.42, 0.12)]
    corsa(MC, pl, [(0.0, 11.30), (0.02, 11.31), (0.03, 11.40), (0.055, 11.42), (0.055, 11.54), (0.10, 11.57), (0.12, 11.63), (0.0, 11.66)], -0.15)
    corsa(MC, pl, [(0.0, 11.80), (0.03, 11.82), (0.06, 11.90), (0.16, 11.95), (0.18, 12.05), (0.25, 12.08), (0.27, 12.18), (0.0, 12.22)], -0.15)
    corsa(SP, pl, [(0.18, 12.04), (0.262, 12.075), (0.285, 12.17), (0.283, 12.20), (0.0, 12.24)], -0.15)
    corsa(MC, pl, [(0.02, 12.15), (0.02, 12.52), (0.06, 12.54), (0.07, 12.62), (0.0, 12.66)], -0.20)
    corsa(SP, pl, [(0.025, 12.50), (0.068, 12.535), (0.080, 12.615), (0.078, 12.65), (-0.20, 12.68)], -0.22)
    for a, b in ((-6.0, -4.92), (-0.22, 2.42), (-10.80, -10.60)):
        box(MC, a - 0.02, b + 0.02, 12.6, 12.85, -0.25, 0.17)
        box(SP, a - 0.04, b + 0.04, 12.83, 12.88, -0.27, 0.19)


def portale_convento(D):
    c = -SV
    M = CV_
    # basi, lesene con lo specchio, mezze paraste di fuori
    for s in LAT:
        a, b = tra(1, c + s * 1.155, c + s * 1.645)
        f0, f1 = tra(1, c + s * 1.60, c + s * 1.80)
        h0, h1 = tra(1, c + s * 1.03, c + s * 1.17)
        box(M, a, b, 0.0, 4.21, -0.1, 0.27)
        anello(M, rett(a + 0.095, b - 0.095, 0.62, 3.84), rett(a, b, 0.52, 3.94), [(0, 0.24), (0, 0.27), (0.35, 0.30), (1, 0.30), (1, 0.20)])
        box(FO, a + 0.095, b - 0.095, 0.62, 3.84, 0.2, 0.262)
        box(M, a + 0.135, b - 0.135, 0.68, 3.78, 0.2, 0.285)
        box(M, f0, f1, 0.0, 4.4, -0.1, 0.17)
        box(M, h0, h1, 0.0, 2.80, -0.5, 0.13)
        pl = [(min(a, f0), 0.0), (min(a, f0), 0.30), (max(b, f1), 0.30), (max(b, f1), 0.0)]
        t = [(f0, 0.0), (f0, 0.17), (a, 0.17), (a, 0.30), (b, 0.30), (b, 0.10), (h1, 0.10)] if s < 0 else [(h0, 0.10), (a, 0.10), (a, 0.30), (b, 0.30), (b, 0.17), (f1, 0.17), (f1, 0.0)]
        corsa(M, t, [(0.15, -0.5), (0.15, 0.24), (0.10, 0.27), (0.12, 0.33), (0.06, 0.37), (0.07, 0.42), (0.0, 0.47)], -0.05)
        corsa(M, [(f0, 0.0), (f0, 0.17), (f1, 0.17), (f1, 0.0)], [(0.0, 2.74), (0.02, 2.76), (0.025, 2.84), (0.06, 2.88), (0.07, 2.95), (0.0, 2.97)], -0.05)
        corsa(M, [(h0, -0.5), (h0, 0.13), (h1, 0.13)] if s > 0 else [(h0, 0.13), (h1, 0.13), (h1, -0.5)], [(0.0, 2.72), (0.02, 2.74), (0.025, 2.82), (0.05, 2.86), (0.06, 2.95), (0.0, 2.97)], -0.05)
        # capitello ionico
        x = (a + b) / 2
        corsa(M, [(a, 0.0), (a, 0.30), (b, 0.30), (b, 0.0)], [(0.0, 3.94), (0.02, 3.95), (0.02, 3.985), (0.0, 3.99)], -0.05)
        corsa(M, [(a, 0.0), (a, 0.30), (b, 0.30), (b, 0.0)], [(0.02, 4.13), (0.06, 4.15), (0.07, 4.20), (0.0, 4.21)], -0.1)
        lgr.ovoli([(a + 0.03, 0.30), (b - 0.03, 0.30)], 0.0, 4.02, 4.10, 0.085, 0.04)
        nervo(M, [(a - 0.02, 4.115), (b + 0.02, 4.115)], 0.045, 0.28, 0.375)
        for q in LAT:
            ricciolo(SF, x + q * 0.225, 4.035, 0.095, 0.28, 0.385, q, 1.6, 0.34)
            with faccia(b if q > 0 else a, 0.18, q * math.pi / 2):
                ricciolo(SF, 0.0, 4.035, 0.085, 0.0, 0.07, q, 1.4, 0.34)
    # arco, pennacchi, serraglia
    g = lambda r: [(c + r * math.cos(t), 2.96 + r * math.sin(t)) for t in (math.pi * i / 20 for i in range(21))]
    solido(FO, [(c - 1.17, 2.9)] + g(1.05)[::-1] + [(c + 1.17, 2.9), (c + 1.17, 4.25), (c - 1.17, 4.25)], [], -0.10, 0.09)
    aperto(M, g(1.03), g(1.205), [(0, -0.52), (0, 0.115), (0.30, 0.125), (0.36, 0.145), (0.72, 0.145), (0.78, 0.175), (1, 0.175), (1, 0.05)])
    aperto(LE, g(1.028), g(1.06), [(0, -0.60), (0, -0.05), (1, -0.05), (1, -0.60)])
    lsi.mensola(M, c, 3.86, 4.30, 0.235, 0.10, 0.20)
    for s in LAT:
        posa(SF, D["rosa"], c + s * 0.93, 3.92, 0.09, 0.20)
        for a, z, k, gi in ((0.70, 4.06, 0.17, 1.35), (0.45, 4.13, 0.12, 1.5), (1.05, 3.62, 0.16, 3.0)):
            posa(SF, D["acantino"], c + s * a, z, 0.09, k, 1, giro=s * gi)
        lungo(SF, curvo([(c + s * 0.80, 4.02), (c + s * 0.55, 4.12), (c + s * 0.25, 4.17)], 3), 0.07, 0.05, 0.07, 0.09, 0.022, 0.5, 1 if s > 0 else -1)
    # architrave a fasce, fregio con l'iscrizione, dentelli, cornice: coi risalti sulle lesene
    w0, w1 = 1.155, 1.645
    pl = [(c - w1 - 0.02, 0.0), (c - w1 - 0.02, 0.30), (c - w0, 0.30), (c - w0, 0.18), (c + w0, 0.18), (c + w0, 0.30), (c + w1 + 0.02, 0.30), (c + w1 + 0.02, 0.0)]
    box(M, c - w1, c + w1, 4.2, 5.2, -0.1, 0.17)
    for s in LAT:
        box(M, *tra(1, c + s * w0, c + s * w1), 4.2, 5.2, 0.0, 0.29)
    corsa(M, pl, [(0.0, 4.20), (0.0, 4.27), (0.015, 4.275), (0.015, 4.35), (0.03, 4.355), (0.03, 4.39), (0.045, 4.41), (0.05, 4.435), (0.0, 4.445)], -0.1)
    corsa(M, pl, [(0.0, 4.44), (0.0, 4.735), (0.02, 4.745), (0.035, 4.76), (0.035, 4.86), (0.10, 4.885), (0.12, 4.93), (0.17, 4.95), (0.18, 5.03), (0.22, 5.05), (0.26, 5.13), (0.265, 5.20), (0.0, 5.235)], -0.1)
    corsa(SP, pl, [(0.225, 5.06), (0.268, 5.13), (0.275, 5.20), (0.273, 5.222), (0.0, 5.25)], -0.1)
    fila(pl, 0.035, 0.078, dente(M, 4.768, 4.858, 0.055), 0.08)
    for t, a, b, z, d in (("ANTIQVI", c - 1.58, c - 1.21, 4.625, 0.302), ("NERITINA", c - 1.61, c - 1.18, 4.515, 0.302), ("CIVITAS", c + 1.21, c + 1.58, 4.625, 0.302), ("LXXXVI", c + 1.22, c + 1.57, 4.515, 0.302),
                          ("SSIMÆ CARMELITARVM FAMILIÆ DOMVM HANC", c - 1.11, c + 1.11, 4.625, 0.182), ("EX IMIS EREXIT · DIE PRIMO FEBRVARII · M · D", c - 1.11, c + 1.11, 4.515, 0.182)):
        scritta(t, a, b, z, 0.082, d)
    # cancello: l'anta di sinistra chiusa, l'altra aperta contro il muro dell'androne
    anta(c - 1.02, c - 0.01, -0.36)
    with faccia(c + 1.00, -0.40, -math.pi / 2 + 0.12):
        anta(-1.01, -0.02, 0.0)
    box(LA, c - 0.80, c - 0.28, 0.72, 1.0, -0.345, -0.325)
    for k in range(4):
        box(LT, c - 0.74, c - 0.36 - 0.05 * (k % 2), 0.77 + 0.05 * k, 0.785 + 0.05 * k, -0.33, -0.3235)
    box(TG, c - 0.32, c + 0.32, -0.3, 0.012, 0.52, 0.92)
    for k in range(9):
        box(BU, c - 0.27 + 0.066 * k, c - 0.24 + 0.066 * k, -0.1, 0.0155, 0.56, 0.88)


def scritta(testo, x0, x1, z, alto, d):
    """capitali scure incise, larghe da x0 a x1."""
    preso, P, add = [], kit.P, kit.add
    kit.P, kit.add = (lambda x, zz, dd: (x, zz, dd)), (lambda m, v, f: preso.append((v, f)))
    kit.inscription(testo, x0, x1, 0.0, 99.0, d, LT, 3)
    kit.P, kit.add = P, add
    (v, f), = preso
    h = max(p[1] for p in v) - min(p[1] for p in v)
    kit.add(LT, [kit.P(x, z + zz * alto / h, dd) for x, zz, dd in v], f)


def anta(x0, x1, d):
    """anta di ferro: zoccolo pieno a riquadri, sbarre con le lance."""
    for x in (x0 + 0.02, x1 - 0.02):
        box(FE, x - 0.02, x + 0.02, 0.05, 2.62, d - 0.02, d + 0.02)
    for z in (0.08, 0.47, 1.30, 2.53):
        box(FE, x0, x1, z, z + 0.035, d - 0.018, d + 0.018)
    box(FE, x0, x1, 0.08, 0.48, d - 0.006, d + 0.006)
    m = (x0 + x1) / 2
    for a, b in ((x0 + 0.06, m - 0.03), (m + 0.03, x1 - 0.06)):
        anello(FE, tacche(a + 0.03, b - 0.03, 0.17, 0.42, 0.03), tacche(a, b, 0.14, 0.45, 0.03), [(0, d), (0, d + 0.018), (1, d + 0.018), (1, d)])
    n = 8
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        tube(FE, (x, 0.48, d), (x, 2.72, d), 0.010, 0.010, 4)
        nervo(FE, [(x, 2.68), (x, 2.74), (x, 2.86)], [0.012, 0.045, 0.004], d - 0.002, d + 0.012)
        nervo(FE, [(x, 2.68), (x, 2.74), (x, 2.86)][::-1], [0.004, 0.045, 0.012], d + 0.002, d - 0.012)


def androne():
    """primo tratto del portico: due campate a crociera; in fondo un portone chiuso (nella realta' si entra nel chiostro)."""
    r, zs = 1.28, 2.95
    x0, L = CV - 0.55, 2 * r
    s0, s1 = SV - r, SV + r
    for d0, d1 in ((s0 - 0.3, s0), (s1, s1 + 0.3)):
        box(IN, x0 - 2 * L - 0.1, x0 + 0.02, -0.5, 4.6, d0, d1)
    box(IN, x0 - 2 * L - 0.3, x0 - 2 * L, -0.5, 4.6, s0, s1)
    n = 12
    h = lambda t: math.sqrt(max(0.0, 1 - t * t))
    tt = [-math.cos(math.pi * i / n) for i in range(n + 1)]
    for k in range(2):
        c = x0 - r - L * k
        v = [kit.P(c + r * u, zs + r * 0.94 * max(h(u), h(w)), SV + r * w) for w in tt for u in tt]
        m = n + 1
        kit.add(IN, v + [kit.P(c + r * u, 4.7, SV + r * w) for w, u in ((-1, -1), (-1, 1), (1, 1), (1, -1))],
                [q for j in range(n) for i in range(n) for q in ([j * m + i, j * m + i + 1, (j + 1) * m + i + 1], [j * m + i, (j + 1) * m + i + 1, (j + 1) * m + i])])
        for s in (s0, s1):                                 # peducci delle volte
            for e in LAT:
                box(IN, *tra(1, c + e * r - 0.10, c + e * r + 0.10), 0.0, 3.0, *tra(1, s, s + (0.05 if s == s0 else -0.05)))
    with faccia(x0 - 2 * L, SV, math.pi / 2):
        f = [(0.85, 0.0), (0.85, 2.4)] + [(0.85 * math.cos(t), 2.4 + 0.85 * math.sin(t)) for t in (math.pi * i / 10 for i in range(1, 10))] + [(-0.85, 2.4), (-0.85, 0.0)]
        prisma(LG, f, -0.05, 0.03)
        aperto(IN, f, [(x * 1.2, z * 1.045) for x, z in f], [(0, 0.0), (0, 0.08), (1, 0.08), (1, 0.0)])
        for x0_, x1_ in ((-0.74, -0.06), (0.06, 0.74)):
            for a, b in ((0.15, 0.95), (1.05, 2.15)):
                anello(LG, rett(x0_ + 0.08, x1_ - 0.08, a + 0.08, b - 0.08), rett(x0_, x1_, a, b), [(0, 0.0), (0, 0.05), (1, 0.07), (1, 0.0)])
        box(BU, -0.008, 0.008, 0.02, 3.2, 0.0, 0.034)


def pavimenti():
    f = lambda x, d: max(0.0, terra(x, d) + 0.025)
    piano(PV, [-4.0, -2.8, -1.5, -0.3, 0.96], [DQ + 0.1, -1.2, -0.45, -0.02], f)
    r = 1.28
    piano(PV, passi(CV - 0.55 - 4 * r, CV + 0.12, 1.4), [SV - r, SV, SV + r], lambda x, d: max(0.0, terra(x, d) + 0.025))


def corpo_convento():
    """il volume dell'ala: tetto piano, lati ciechi verso le case del gioco."""
    x0 = -11.5
    r = 1.28
    s0, s1 = SV - r - 0.28, SV + r + 0.28
    for a, b in ((-3.3, s0), (s1, 14.7)):
        box(MC, x0, CV - 0.5, -2.0, 7.7, a, b)
    box(MC, x0, CV - 0.5, 4.65, 7.7, s0, s1)
    box(MC, x0, CV - 0.6, 7.7, 11.9, -3.3, 14.7)
    box(TG, x0, CV - 0.2, 11.8, 12.42, -3.3, 14.6)
    box(MC, x0, x0 + 0.3, 12.0, 12.75, -3.3, 14.7)
    box(MC, x0, CV - 0.2, 12.0, 12.75, -3.3, -3.0)
    box(MC, x0, CV - 0.1, 12.0, 12.75, 14.4, 14.7)
    with faccia(CV, 0, math.pi / 2):                       # tratto dietro il filo della chiesa
        box(MC, 2.38, 3.3, 5.0, 12.4, -0.6, 0.0)


# ---- palazzo bianco di fronte alla chiesa --------------------------------------------------------------------------------------------------
def palazzo(D):
    """testata bassa del palazzo che chiude la piazzetta: guarda la chiesa. Ascissa = -x."""
    x0, x1 = -1.50, 5.55
    lastra(PB, [(-x0, ZP), (-5.6, ZP), (-5.6, 14.7), (-x0, 14.7)][::-1], -2.0, 11.3)
    box(TG, -5.6, 1.45, 11.2, 11.42, ZP + 0.1, 14.6)
    with faccia(0, ZP, math.pi):
        muro_palazzo(D, x0, x1, [(-1.50, -0.50), (1.85, 2.60), (5.05, 5.55)], (0.15, 3.275), True)
    with faccia(1.50, 0, math.pi / 2):                     # il fianco sul Corso (stimato, uguale alla testata)
        muro_palazzo(D, -14.7, -ZP, [(-14.7, -14.2), (-ZP - 0.5, -ZP)], (-ZP - 2.0,), False)
    # colonna d'angolo
    x, d = 1.50, ZP
    lathe(PB, x, d, 0.0, [(-0.5, 0.34), (0.72, 0.34), (0.74, 0.30), (0.86, 0.30), (0.92, 0.25), (1.02, 0.29), (1.10, 0.27), (1.14, 0.235), (2.8, 0.235), (5.20, 0.205), (5.22, 0.23), (5.27, 0.23), (5.29, 0.20)], seg=20)
    lathe(CF, x, d, 0.0, [(5.29, 0.21), (5.36, 0.235), (5.44, 0.27), (5.46, 0.27)], seg=16)
    for az in (math.pi / 4, 3 * math.pi / 4, -3 * math.pi / 4):
        with faccia(x, d, az):
            for q in LAT:
                ricciolo(SF, q * 0.02, 5.42, 0.095, 0.24, 0.36, q, 1.5, 0.34)
    lastra(CF, [(x - 0.33, d - 0.33), (x + 0.33, d - 0.33), (x + 0.33, d + 0.33), (x - 0.33, d + 0.33)], 5.50, 5.66)


def muro_palazzo(D, x0, x1, lesene, finestre, pluv):
    corsa(PB, [(x0, 0.0), (x1, 0.0)], [(0.09, -0.6), (0.09, 1.02), (0.05, 1.08), (0.0, 1.12)], -0.1)
    for a, b in lesene:
        box(PB, a, b, -0.5, 10.9, -0.1, 0.075)
        box(PB, a - 0.03, b + 0.03, -0.5, 1.0, -0.1, 0.12)
    ls = sorted(lesene)
    for (_, a), (b, _) in zip(ls, ls[1:]):
        anello(PB, rett(a + 0.16, b - 0.16, 1.32, 5.50), rett(a + 0.06, b - 0.06, 1.20, 5.62), [(0, -0.02), (0, 0.02), (0.4, 0.04), (1, 0.04), (1, -0.02)])
    corsa(PB, [(x0, 0.0), (x1, 0.0)], [(0.0, 5.63), (0.09, 5.66), (0.10, 5.76), (0.12, 5.78), (0.12, 6.10), (0.16, 6.13), (0.19, 6.22), (0.20, 6.30), (0.0, 6.35)], -0.1)
    corsa(SP, [(x0, 0.0), (x1, 0.0)], [(0.185, 6.27), (0.21, 6.285), (0.208, 6.32), (0.0, 6.375)], -0.1)
    corsa(CO, [(x0, 0.0), (x1, 0.0)], [(0.0, 7.04), (0.06, 7.06), (0.08, 7.14), (0.14, 7.17), (0.16, 7.28), (0.18, 7.30), (0.18, 7.35), (0.0, 7.37)], -0.1)
    for c in finestre:
        box(BU, c - 0.31, c + 0.31, 7.36, 8.40, -0.02, 0.012)
        for x in (-0.29, 0.0, 0.29):
            box(LG, c + x - 0.025, c + x + 0.025, 7.38, 8.38, 0.0, 0.028)
        box(LG, c - 0.31, c + 0.31, 7.95, 8.0, 0.0, 0.028)
        aperto(PB, [(c + 0.31, 7.37), (c + 0.31, 8.40), (c - 0.31, 8.40), (c - 0.31, 7.37)], [(c + 0.44, 7.37), (c + 0.44, 8.53), (c - 0.44, 8.53), (c - 0.44, 7.37)], [(0, 0.0), (0, 0.07), (1, 0.09), (1, -0.02)])
    pl = [(x0, 0.0)]
    for a, b in ls:
        pl += [(max(a, x0 + 0.002), 0.0), (max(a, x0 + 0.002), 0.075), (min(b, x1 - 0.002), 0.075), (min(b, x1 - 0.002), 0.0)]
    corsa(PB, pl[1:-1], [(0.0, 10.88), (0.03, 10.90), (0.04, 11.0), (0.10, 11.04), (0.12, 11.12), (0.24, 11.17), (0.27, 11.28), (0.33, 11.32), (0.34, 11.42), (0.0, 11.47)], -0.2)
    corsa(SP, pl[1:-1], [(0.26, 11.27), (0.335, 11.31), (0.352, 11.42), (0.35, 11.45), (0.0, 11.50)], -0.2)
    if pluv:
        tube(PL, (2.05, 2.1, 0.14), (2.05, 9.35, 0.14), 0.055, 0.055, 8)
        tube(PL, (2.05, 9.33, 0.14), (1.76, 9.85, 0.14), 0.055, 0.055, 8)
        lathe(PL, 1.75, 0.17, 0.0, [(9.83, 0.05), (9.95, 0.10), (10.2, 0.17), (10.42, 0.18), (10.44, 0.12)], seg=10)


def arredi():
    # colonnina informativa e leggio davanti al muro del convento
    with faccia(CV + 0.62, 0.55, math.pi / 2 - 0.55):
        z = terra(CV + 0.62, 0.55) + 0.04
        box(AL, -0.13, 0.13, z - 0.2, z + 0.03, -0.10, 0.10)
        box(PL, -0.05, 0.05, z, z + 1.05, -0.03, 0.03)
        box(PL, -0.29, 0.29, z + 1.02, z + 2.30, -0.045, 0.045)
        box(LA, -0.245, 0.245, z + 1.08, z + 2.24, 0.03, 0.050)
        for k in range(8):
            box(LT, -0.19, 0.19 - 0.07 * (k % 3), z + 1.18 + 0.10 * k, z + 1.205 + 0.10 * k, 0.045, 0.0515)
        box(FE, -0.19, 0.19, z + 2.05, z + 2.14, 0.045, 0.0515)
    with faccia(CV + 0.75, 6.85, math.pi / 2):
        z = terra(CV + 0.75, 6.85) + 0.04
        lathe(FE, 0.0, 0.0, z - 0.05, [(0.0, 0.14), (0.07, 0.14), (0.08, 0.02)], seg=10)
        tube(FE, (0.0, z, 0.0), (0.0, z + 1.12, 0.0), 0.018, 0.018, 7)
        v = [(-0.26, z + 1.05, 0.16), (0.26, z + 1.05, 0.16), (0.26, z + 1.33, -0.14), (-0.26, z + 1.33, -0.14)]
        kit.add(LA, [kit.P(*p) for p in v] + [kit.P(x, h - 0.03, d) for x, h, d in v], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)])
        t = lambda x, u: (x, z + 1.05 + 0.28 * u + 0.004, 0.16 - 0.30 * u + 0.004)
        for u, w in ((0.75, 0.15), (0.55, 0.20), (0.42, 0.20), (0.29, 0.16)):
            kit.add(LT, [kit.P(*t(-w, u)), kit.P(*t(w, u)), kit.P(*t(w, u + 0.06)), kit.P(*t(-w, u + 0.06))], [[0, 1, 2, 3]])


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        box(ML, -5.44, -3.97, -1.5, 8.1, DU, DP + 0.03)
        lastra(ML, [(0.96, DP), (0.72, DF), (0.72, DU), (2.42, DU), (2.42, DP)], -1.5, 8.1)
        for z0, z1, e in ((4.66, 5.05, 0.17),):
            box(CO, -5.43, -3.80, z0, z1, -1.6, DP + e)
            box(CO, 0.80, 2.60, z0, z1, -1.6, DP + e)
        box(ML, 2.42, 5.57, -1.5, 8.2, -0.6, DM + 0.03)
        for a, b in ((-4.1, OP - 1.10), (OP + 1.10, 1.0)):
            box(ML, a, b, -1.0, 4.5, -2.4, DF)
        box(ML, -4.1, 1.0, 4.02, 7.5, -2.4, DF)
        box(PO, OP - 1.15, OP + 1.15, -0.5, 4.1, DQ - 0.4, DQ)
        for s in LAT:
            box(ZO, *tra(1, OP + s * 1.30, OP + s * 1.90), -0.5, 1.2, DF, -0.62)
            box(ST, *tra(1, OP + s * 1.35, OP + s * 1.83), 1.2, 4.5, DF, -0.72)
        box(CO, OP - 1.9, OP + 1.9, 4.55, 5.5, DF, -0.95)
        prisma(CO, [(OP - 2.0, 5.5), (OP + 2.0, 5.5), (OP, 6.5)], DF, -0.95)
        g = [(CX + RV * math.cos(t), CZ + RV * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))]
        solido(ML, [(-4.02, 8.1), (-4.02, CZ)] + g[::-1][1:-1] + [(0.98, CZ), (0.98, 8.1)], [], DU, DA)
        lastra(MA, NAVE[::-1], 5.0, 15.1)
        lastra(ML, [(5.55, -0.5), (2.3, -0.5), (2.55, -40.5), FIANCO[2], FIANCO[1]], -2.0, 8.2)
        lastra(ML, [(-7.0, -34.2), (-6.95, -39.1), (6.70, -41.3), (2.7, -36.0)], -2.0, 14.0)
        lastra(CA, [(-11.15, -34.0), (-11.15, -38.05), (-7.05, -38.05), (-7.05, -34.0)], -2.0, 27.6)
        r = 1.28
        s0, s1, x0 = SV - 1.03, SV + 1.03, CV - 0.55 - 4 * r
        for a, b in ((-3.3, SV - r), (SV + r, 14.7)):
            box(MC, -11.5, CV, -2.0, 12.7, a, b)
        for a, b in ((SV - r - 0.1, s0), (s1, SV + r + 0.1)):
            box(MC, CV - 0.6, CV, -0.5, 4.4, a, b)
        box(MC, -11.5, CV, 4.2, 12.7, SV - r, SV + r)
        prisma_x(MC, [(s0, 2.96), (s0, 4.3), (s1, 4.3), (s1, 2.96), (SV + 0.73, 3.70), (SV, 3.99), (SV - 0.73, 3.70)], CV - 0.6, CV)
        box(LG, -11.5, x0, -0.5, 4.4, SV - r, SV + r)
        for a, b in ((SV - 1.98, SV - 1.10), (SV + 1.10, SV + 1.98)):
            box(CV_, CV, CV + 0.32, -0.5, 5.2, a, b)
        box(CV_, CV, CV + 0.45, 4.3, 5.2, SV - 1.98, SV + 1.98)
        box(FE, CV - 0.38, CV - 0.34, 0.0, 2.7, SV + 0.0, s1)
        lastra(PB, [(1.5, ZP), (-5.6, ZP), (-5.6, 14.7), (1.5, 14.7)][::-1], -2.0, 11.4)
        box(PB, 1.24, 1.78, -0.6, 5.6, ZP - 0.28, ZP + 0.28)
        box(PL, CV + 0.45, CV + 0.80, -0.3, 2.3, 0.30, 0.80)
        box(FE, CV + 0.62, CV + 0.88, -0.3, 1.3, 6.65, 7.05)
        pavimenti()
    solo_urto(f)


def prisma_x(mat, punti, x0, x1):
    """come prisma ma disteso lungo x: punti = [(d, z)]."""
    with faccia(0, 0, math.pi / 2):
        prisma(mat, [(-d, z) for d, z in punti], x0, x1)


# ---- texture -----------------------------------------------------------------------------------------------------------------------
def coppi(nome, n=128):
    """tegole a canale: colmi chiari, canali scuri, file sfalsate di tinta."""
    rng = np.random.default_rng(6)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    f = 8
    u = (x * f) % 1
    onda = 0.72 + 0.36 * np.sin(math.pi * np.clip(u / 0.62, 0, 1)) * (u < 0.62) - 0.10 * (u >= 0.62)
    tinta = 1 + rng.uniform(-0.14, 0.12, (4, f))[(y * 4).astype(int), (x * f).astype(int)]
    orlo = 1 - 0.28 * (((y * 4) % 1) < 0.10)
    t = np.array(kit.COLORS[nome]) * (onda * tinta * orlo * (1 + 0.10 * morbida(rng, n, 8) + rng.uniform(-0.05, 0.05, (n, n))))[..., None]
    lichene = np.clip(morbida(rng, n, 16) - 0.25, 0, 1)[..., None]
    return salva(nome, np.clip(t * (1 - 0.7 * lichene) + np.array((0.47, 0.43, 0.36)) * 0.7 * lichene, 0, 1), FILE)


def vetri(nome, n=128):
    """vetrata verdina con dentro, appena visibile, l'arco della loggia."""
    rng = np.random.default_rng(9)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    t = 1 + 0.10 * morbida(rng, n, 4) + 0.16 * (y - 0.5) + rng.uniform(-0.01, 0.01, (n, n))
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = figure.catalogo({})
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 2500})
            prec[0] = tot
    for f, a in ((piloni, 1), (muro_destro, 1), (cornice_bassa, 0), (arcone, 1), (muro_alto, 1), (corpi_dietro, 0), (portale, 1), (porta, 0), (muro_convento, 1), (androne, 0), (pavimenti, 0), (corpo_convento, 0), (palazzo, 1), (arredi, 0), (masse, 0)):
        f(*([D] if a else []))
        conta(f.__name__)
    fermi = (FO, LC, ML, MA, MC, PB, CO, CV_, NI, LE, PO, VB, VC, VV, TE, TG, BU, IN, PV, LG, CA, ZO, ZS, SP, BI, AL, PL)
    leggeri = (ZO, ZS, PO, NI, PL, TE)                     # questi da lontano si possono semplificare
    for i, m in enumerate(fermi):                          # un sassolino murato fa esistere anche i materiali usati solo da lontano
        box(m, -4.5 + 0.1 * i, -4.46 + 0.1 * i, 12.0, 12.04, -5.0, -4.96)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join(m for m in fermi if m not in leggeri)
    ob["lod1_via"] = ",".join((SF, SC, CF, SO, LT, FE, RO, MN))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((-1.5, 6, 1.7), (2, 5, 1.7), (-3.5, 3.7, 1.7), (-1, 9, 1.7), (4, 9, 1.8), (9, 2, 1.8), (9, -12, 1.4), (9, -30, 1.2), (-1.5, -1.2, 1.6), (-6.5, 3.6, 1.6), (-9.5, 3.7, 1.6), (0.5, -0.8, 1.7), (-3.6, -0.6, 1.7), (-3, 1, 1.8), (6, 14, 1.8),
                                                 (0, 9, 9), (6, 8, 14), (14, 10, 22), (16, -20, 18), (-1.5, 16, 24), (-22, 5, 24), (-20, -40, 30), (6, -52, 20), (14, -45, 26), (-9, -20, 32), (-3, 5, 5.5), (0, 3, 4), (3, 12, 3))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-1.6, tieni=lambda c: any(math.dist(c, f) < 0.01 for f in FONDI)))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1500, {
        CO: r(0.09, 0.010), CF: r(0.06), SC: r(0.07), SF: r(0.06), ST: r(0.07, 0.006), SO: r(0.08), SP: r(0.13, 0.018), ZO: r(0.09, 0.012), ZS: r(0.11, 0.015), FO: r(0.07, 0.006), LC: r(0.05, 0.006), LN: r(0.13, 0.02), VO: r(0.12, 0.0), NI: r(0.08, 0.010), LE: r(0.07, 0.006), PO: r(0.10, 0.008), VB: r(0.22, 0.01), VC: r(0.10, 0.01), FE: r(0.10, 0.004),
        PL: r(0.08, 0.004), TG: r(0.10, 0.012), BU: r(0.05, 0.0), PV: ("conci", 128, 4, 3, 0.10, 0.80, 0.06), LG: r(0.10, 0.008), AL: r(0.04, 0.0), LA: r(0.04, 0.0), LT: r(0.04, 0.0), RO: r(0.12, 0.02), MN: r(0.20, 0.03), BI: r(0.08, 0.0)})
    img[ML], img[MA], img[CV_], img[CA] = liscio(ML, 21, 12, 0.016, 0.028), intonaco(MA, 22, 0.030), liscio(CV_, 23, 6, 0.035, 0.08), liscio(CA, 24, 10, 0.05, 0.14)
    img[PB], img[IN], img[VV], img[TE] = intonaco(PB, 25, 0.045), intonaco(IN, 26, 0.06), vetri(VV), coppi(TE)
    # muro del convento: ascissa della texture = -5 - s
    img[MC] = ammuffito(MC, 27, [(-5 - b, -5 - a, z1, z0, q) for a, b, z1, z0, q in ((1.0, 5.1, 7.6, 5.6, 0.10), (5.9, 9.8, 7.6, 5.3, 0.11), (-2.4, 10.8, 12.9, 12.0, 0.50), (9.5, 10.9, 7.6, 4.4, 0.15), (-2.4, 1.2, 11.4, 9.4, 0.12))], scuro=(0.50, 0.44, 0.37))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
