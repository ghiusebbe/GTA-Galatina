"""
Chiesa di Santa Maria della Grazia a Galatina, su Corso Re d'Italia: facciata a due ordini di pietra leccese col portale degli angeli, il finestrone, il
frontone spezzato e i raccordi a voluta; dietro, le cappelle scoperte, il transetto di muratura scura e il campaniletto; davanti, il sagrato a tre gradini
con la rampa, e a destra il cancello coi pilastri. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatina_grazia.blend --python Modelli/galatina_grazia.py [-- bozza]
    blender -b Modelli/galatina_grazia.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto con le macchine ricostruite insieme, scala dal campaniletto della Carta Tecnica e pianta dall'ortofoto
(Tools/sorgenti/galatina_grazia/misure.json). Fonti e stime: LEGGIMI.md. Rilievi e figure stanno in galatina_grazia_figure.py.
Unità: metri; x lungo la facciata (0 = asse della porta, positivo a destra di chi guarda), d verso la strada (0 = muro), z = 0 alla soglia;
GIU porta queste quote al terreno del gioco: la strada sta 70 cm sotto la soglia.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import galatina_grazia_figure as figure  # noqa: E402
import galatina_san_biagio as gsb  # noqa: E402
import gallipoli_crocifisso as gcr  # noqa: E402
import gallipoli_immacolata as gim  # noqa: E402
import gallipoli_san_domenico as gsd  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra, scala  # noqa: E402
from galatina_san_biagio import intonaco, morbida, piano  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_immacolata import lastra, parete, soffio  # noqa: E402
from gallipoli_san_domenico import dentelli, disco, perle, tratti  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, solido, taglia, volto  # noqa: E402

ID = "galatina_grazia"
N, FILE = "gzg_", "galatina_gz_"
LAT = (-1, 1)

MU, MB, FU, MA, CO, CN, SF, SB, FO, FA, CB, CP, NI, PO, PR, VT, VC, VV, VB, VR, PM, FE, GR, GT, SG, RM, MC, CR, PG, PT, TF, BU, GL, LT, BL, VE, CH, SE, FG, SN, PP, SX, DE, CQ = (N + n for n in (
    "muro", "muro_basso", "fusti", "muro_alto", "cornici", "cornici_nere", "rilievi", "incavi", "fondi", "raccordi", "cappelle", "muratura", "nicchione", "porta", "riquadri", "vetro", "vetro_chiaro",
    "vetro_verde", "vetro_blu", "vetro_viola", "piombo", "ferro", "gradini", "graniglia", "sagrato", "rampa", "marciapiede", "cordolo", "pilastri", "prato", "tetto", "buio", "globi", "bianco", "azzurro",
    "lampione_verde", "conci_chiari", "segni", "fregi", "rilievi_scuri", "portale", "incavi_scuri", "dentelli", "cornici_fini"))
kit.COLORS.update({
    MU: (0.784, 0.634, 0.500), MB: (0.680, 0.562, 0.436), FU: (0.800, 0.638, 0.500), MA: (0.725, 0.630, 0.528), CO: (0.720, 0.602, 0.470), CN: (0.420, 0.375, 0.305), SF: (0.765, 0.632, 0.490), SB: (0.640, 0.510, 0.382),
    FO: (0.560, 0.450, 0.340), FA: (0.690, 0.605, 0.500), CB: (0.700, 0.578, 0.450), CP: (0.432, 0.370, 0.300), NI: (0.620, 0.475, 0.300), PO: (0.060, 0.054, 0.060), PR: (0.155, 0.145, 0.155), VT: (0.115, 0.105, 0.125),
    VC: (0.250, 0.275, 0.320), VV: (0.165, 0.150, 0.105), VB: (0.070, 0.115, 0.265), VR: (0.120, 0.070, 0.100), PM: (0.065, 0.065, 0.070), FE: (0.105, 0.105, 0.110), GR: (0.500, 0.480, 0.455), GT: (0.515, 0.415, 0.380),
    SG: (0.700, 0.592, 0.515), RM: (0.740, 0.665, 0.565), MC: (0.690, 0.650, 0.595), CR: (0.600, 0.580, 0.550), PG: (0.560, 0.442, 0.322), PT: (0.285, 0.375, 0.150), TF: (0.560, 0.525, 0.465), BU: (0.080, 0.070, 0.060),
    GL: (0.930, 0.930, 0.910), LT: (0.830, 0.815, 0.780), BL: (0.150, 0.220, 0.420), VE: (0.115, 0.215, 0.165), CH: (0.830, 0.742, 0.628), SE: (0.600, 0.480, 0.360),
    FG: (0.650, 0.572, 0.480), SN: (0.560, 0.487, 0.397), PP: (0.762, 0.612, 0.468), SX: (0.425, 0.372, 0.300), DE: (0.720, 0.602, 0.470), CQ: (0.720, 0.602, 0.470)})
kit.TILE.update({MU: 5.0, MB: 4.0, FU: 5.0, MA: 5.0, CO: 2.4, CN: 1.8, SF: 1.0, SB: 1.0, FO: 1.2, FA: 2.4, CB: 5.0, CP: 5.0, NI: 3.0, PO: 1.0, PR: 1.0, VT: 1.0, VC: 1.0, VV: 1.0, VB: 1.0, VR: 1.0, PM: 1.0, FE: 1.0, GR: 1.6, GT: 1.0,
                 SG: 2.0, RM: 2.0, MC: 2.4, CR: 1.6, PG: 3.0, PT: 3.0, TF: 4.0, BU: 1.0, GL: 1.0, LT: 1.0, BL: 1.0, VE: 1.0, CH: 1.0, SE: 1.0, FG: 2.4, SN: 1.0, PP: 2.4, SX: 1.0, DE: 2.4, CQ: 2.4})
A, B = (-12.0, -5.0), (12.0, -5.0)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def _suolo(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


GIU = -(_suolo(0.0, 10.0) + 0.70)                           # la strada davanti sta 70 cm sotto la soglia
MARC = 0.13                                                 # il marciapiede sopra la strada


def zmar(x, d):
    return _suolo(x, d) + GIU + MARC


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto

# ---- piante (metà destra) ------------------------------------------------------------------------------------------------------------
FONDO_A = -1.55                                             # quanto l'ordine basso gira sul fianco
M1 = [(0.0, 0.0), (2.50, 0.0), (2.50, 0.20), (3.04, 0.20), (3.04, 0.66), (3.98, 0.66), (3.98, 0.20), (4.62, 0.20), (4.62, 0.0), (8.97, 0.0), (8.97, 0.19), (9.38, 0.19), (9.38, 0.47), (10.72, 0.47), (10.72, 0.19), (11.05, 0.19),
      (11.05, FONDO_A)]
A1 = [(2.60, -0.15), (2.60, 0.03), (3.05, 0.03), (3.05, 0.63), (3.98, 0.63), (3.98, 0.03), (4.43, 0.03), (4.43, -0.15), (9.02, -0.15), (9.02, 0.0), (9.56, 0.0), (9.56, 0.27), (10.52, 0.27), (10.52, 0.0), (10.89, 0.0), (10.89, FONDO_A)]
M2 = [(0.0, -0.15), (2.66, -0.15), (2.66, 0.0), (3.13, 0.0), (3.13, 0.08), (3.90, 0.08), (3.90, 0.0), (4.36, 0.0), (4.36, -0.14), (4.80, -0.14), (4.80, -0.95)]
XC, DC, RC = 3.53, 0.33, 0.52                               # colonne
VX, VZ = 1.30, 5.18                                         # vano della porta: mezza luce e cima
OZ, ORX, ORZ = 6.44, 0.82, 1.02                             # ovale: centro, mezzi assi del bordo di fuori
AZ, AR = 6.46, 1.96                                         # arco del portale: centro e raggio di fuori
FZ, FI_, FR = 12.95, 16.0, 1.10                             # finestrone: davanzale, imposta, raggio
VOLO = 0.38                                                 # sporto della cornice alta


def due(m):
    """pianta intera da sinistra a destra."""
    return [(-x, d) for x, d in m[::-1]] + [p for p in m if p[0] > 0]


def lato(m, s):
    return m if s > 0 else [(-x, d) for x, d in m[::-1]]


def spec(s, pts):
    """linea (x, z) dalla parte s: a sinistra è specchiata e girata, così il verso non cambia."""
    return pts if s > 0 else [(-x, z) for x, z in pts[::-1]]


def tra(s, a, b):
    return (a, b) if s > 0 else (-b, -a)


def giro(x, z, rx, rz, n, a0=0.0, a1=2 * math.pi):
    k = n if abs(a1 - a0 - 2 * math.pi) < 1e-6 else n + 1
    return [(x + rx * math.cos(a0 + (a1 - a0) * i / n), z + rz * math.sin(a0 + (a1 - a0) * i / n)) for i in range(k)]


def posa(mat, pezzo, *a, **k):
    """come scultura.posa; i rilievi grandi prendono lo scuro negli incavi."""
    if mat not in (SF, SN) or len(pezzo[1]) < 250:
        return scultura.posa(mat, pezzo, *a, **k)
    chiare, scure = gbt.ombre(pezzo, 0.88, 0.0)
    scultura.posa(mat, (pezzo[0], chiare), *a, **k)
    scultura.posa(SB if mat == SF else SX, (pezzo[0], scure), *a, **k)


def snello(l, tol):
    """i punti di un profilo che contano davvero."""
    if len(l) < 3:
        return l
    (xa, za), (xb, zb) = l[0], l[-1]
    q = max(1e-9, math.hypot(xb - xa, zb - za))
    h = [abs((xb - xa) * (za - z) - (xa - x) * (zb - za)) / q for x, z in l[1:-1]]
    k = max(range(len(h)), key=h.__getitem__)
    return [l[0], l[-1]] if h[k] < tol else snello(l[:k + 2], tol)[:-1] + snello(l[k + 1:], tol)


def cornice(pl, prof, dietro=-0.25, tol=0.045):
    """corsa ricca da vicino e lo stesso profilo con pochi punti da lontano."""
    corsa(CQ, pl, prof, dietro)
    giro_ = snello(prof, tol)
    giro_, m = giro_ + [(dietro, giro_[-1][1]), (dietro, giro_[0][1])], len(giro_)
    linee, n = [scultura.scosta(pl, o) for o, _ in giro_], len(giro_)
    v = [kit.P(linee[j][i][0], giro_[j][1], linee[j][i][1]) for i in range(len(pl)) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(pl) - 1) for j in range(n) if j != m]   # senza il retro
    scultura._LONTANO.append((CO, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]]))


def in_fila(mat, pezzo, pl, o, z, passo, largo, alto, prof, inc=0.0):
    for a, b in tratti(pl, o):
        with parete(a, b) as L:
            n = max(1, round(L / passo))
            m = scala(pezzo, largo * (L / n) / passo, alto, prof)
            for i in range(n):
                scultura.posa(mat, m, (i + 0.5) * L / n, z, 0.0, inc=inc)


def fianco(s, x=0.0):
    """porta il piano di lavoro sul fianco: le ascisse diventano la profondità (verso la facciata)."""
    return volto(s * x, 0, s * math.pi / 2)


# ---- muri ------------------------------------------------------------------------------------------------------------------------------
ZB = 2.02                                                   # sotto questa quota la pietra è cavata dal sale


def muri():
    for s in LAT:
        for mat, z0, z1 in ((MB, -1.3, ZB), (MU, ZB, VZ)):
            box(mat, *tra(s, VX, 9.2), z0, z1, -0.9, 0.0)
        for mat, z0, z1 in ((MB, -1.3, ZB), (MU, ZB, 12.0)):
            lastra(mat, lato([(8.97, -0.9), (8.97, 0.19), (11.05, 0.19), (11.05, FONDO_A), (10.3, FONDO_A), (10.3, -0.9)], s), z0, z1)
            box(mat, *tra(s, 9.38, 10.72), z0, z1, 0.1, 0.47)
            box(mat, *tra(s, 2.50, 4.62), z0, z1, -0.1, 0.20)
        box(MU, *tra(s, 3.04, 3.98), 10.05, 12.0, 0.1, 0.66)
    box(MU, -9.2, 9.2, VZ, 12.0, -0.9, 0.0)
    # attico
    lastra(MA, due([(0.0, -0.15)] + A1[:1] + A1[1:3] + [(4.43, 0.03), (4.43, -0.15)] + A1[8:10] + [(10.89, 0.0), (10.89, FONDO_A), (10.2, FONDO_A), (10.2, -0.9)]), 12.0, FZ)
    for s in LAT:
        lastra(MA, lato([(2.40, -0.9), (2.40, -0.15), (2.60, -0.15), (2.60, 0.03), (4.43, 0.03), (4.43, -0.15), (9.02, -0.15), (9.02, 0.0), (10.89, 0.0), (10.89, FONDO_A), (10.2, FONDO_A), (10.2, -0.9)], s), FZ, 14.20)
        box(MA, *tra(s, 3.05, 3.98), 12.0, 15.28, -0.1, 0.63)
        box(MA, *tra(s, 9.56, 10.52), 12.0, 14.25, -0.1, 0.27)
        lastra(MA, lato([(2.40, -0.95), (2.40, -0.15), (2.66, -0.15), (2.66, 0.0), (4.36, 0.0), (4.36, -0.14), (4.80, -0.14), (4.80, -0.95)], s), 14.20, 20.25)
        box(MA, *tra(s, 3.13, 3.90), 14.20, 20.25, -0.1, 0.08)
    foro = [(1.20, FZ), (1.20, FI_)] + giro(0.0, FI_, FR, FR, 18, 0.0, math.pi) + [(-1.20, FI_), (-1.20, FZ)]
    solido(MA, [(-2.40, FZ - 0.01), (2.40, FZ - 0.01), (2.40, 20.25), (-2.40, 20.25)], [([(x, max(z, FZ + 0.005)) for x, z in foro], None)], -0.80, -0.15)
    # riquadri mistilinei ai lati
    for s in LAT:
        c = s * 6.80
        f = lambda k: ([(1.095 - k, 1.515 - k), (0.72 - k * 0.6, 1.515 - k)] + giro(0.0, 1.62, 0.62 - k, 0.55 - k * 0.7, 6, 0.12, math.pi - 0.12) + [(-0.72 + k * 0.6, 1.515 - k), (-1.095 + k, 1.515 - k), (-1.095 + k, 0.72 - k * 0.6)]
                       + giro(-1.02, 0.03, 0.55 - k * 0.8, 0.62 - k, 6, math.pi / 2 + 0.12, 1.5 * math.pi - 0.12) + [(-1.095 + k, -0.72 + k * 0.6), (-1.095 + k, -1.515 + k), (-0.72 + k * 0.6, -1.515 + k)]
                       + giro(0.0, -1.58, 0.62 - k, 0.55 - k * 0.7, 6, math.pi + 0.12, 2 * math.pi - 0.12) + [(0.72 - k * 0.6, -1.515 + k), (1.095 - k, -1.515 + k), (1.095 - k, -0.72 + k * 0.6)]
                       + giro(1.02, 0.03, 0.55 - k * 0.8, 0.62 - k, 6, -math.pi / 2 + 0.12, math.pi / 2 - 0.12) + [(1.095 - k, 0.72 - k * 0.6)])
        q = lambda k: [(c + x, 5.285 + z) for x, z in f(k)]
        anello(CO, q(0.23), q(0.0), [(0, -0.02), (0, 0.030), (0.15, 0.060), (0.40, 0.085), (0.62, 0.050), (0.85, 0.045), (1, 0.020), (1, -0.02)])


def conci():
    """conci di restauro chiari e conci cavati, letti uno a uno sulle foto."""
    c = random.Random(12)
    chiari = [(-5.32, 8.02, 0.62, 0.24), (-4.95, 7.52, 0.50, 0.26), (-5.55, 7.24, 0.55, 0.25), (-7.95, 6.02, 0.55, 0.26), (-6.70, 3.62, 0.60, 0.26), (-7.55, 2.70, 0.66, 0.27), (-5.05, 3.12, 0.52, 0.26), (-8.30, 8.35, 0.58, 0.26),
              (5.45, 2.62, 0.62, 0.27), (6.10, 2.05, 1.10, 0.26), (7.10, 2.32, 0.72, 0.26), (5.35, 2.32, 0.50, 0.26), (7.85, 7.72, 0.60, 0.26), (5.20, 8.20, 0.56, 0.25), (8.10, 3.05, 0.55, 0.26), (-2.32, 2.10, 0.36, 0.52), (-2.38, 1.62, 0.40, 0.30),
              (2.05, 2.05, 0.38, 0.55), (-9.0, 9.0, 0.02, 0.02)]
    for x, z, w, h in chiari[:-1]:
        prisma(CH, [(x + c.uniform(0, 0.02), z), (x + w, z + c.uniform(0, 0.02)), (x + w - c.uniform(0, 0.02), z + h), (x, z + h - c.uniform(0, 0.02))], -0.02, 0.012)
    for x, z, w, h, d in ((9.62, 1.42, 0.52, 0.27, 0.47), (9.90, 7.95, 0.55, 0.26, 0.47), (-10.35, 1.80, 0.60, 0.28, 0.47), (-10.05, 3.10, 0.50, 0.26, 0.47), (10.02, 4.30, 0.60, 0.27, 0.47), (-9.80, 6.60, 0.52, 0.26, 0.47)):
        prisma(CH, rett(x, x + w, z, z + h), d - 0.02, d + 0.010)


def basi():
    prof = [(0.06, 0.54), (0.130, 0.56), (0.155, 0.60), (0.160, 0.66), (0.135, 0.72), (0.085, 0.755), (0.060, 0.78), (0.050, 0.83), (0.075, 0.855), (0.085, 0.89), (0.075, 0.92), (0.030, 0.945), (0.0, 0.96)]
    for s in LAT:
        col = lato([(2.50, -0.1), (2.50, 0.20), (2.97, 0.20), (2.97, 0.88), (4.09, 0.88), (4.09, 0.20), (4.62, 0.20), (4.62, -0.1)], s)
        ang = lato([(8.97, -0.1)] + M1[10:], s)
        for pl in (col, ang):
            cornice(pl, prof, -0.15)
            corsa(MB, pl, [(0.105, -1.3), (0.105, 0.50), (0.085, 0.545)], -0.15)
        box(MB, *tra(s, 2.97, 4.09), 0.50, 0.96, 0.1, 0.88)
        cornice(lato([(4.62, 0.0), (8.97, 0.0)], s), [(0.0, 0.70), (0.045, 0.72), (0.050, 0.80), (0.022, 0.84), (0.030, 0.90), (0.0, 0.95)], -0.1)
        x0, x1 = tra(s, 4.72, 8.86)
        c = random.Random(int(3 + s))
        n = 9                                                # il piede del muro, mangiato
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        prisma(MB, [(x0, -1.3), (x1, -1.3)] + [(x, 0.44 + c.uniform(-0.09, 0.10)) for x in xs[::-1]], -0.05, 0.028)


# ---- colonne e capitelli bassi ----------------------------------------------------------------------------------------------------------
def colonne(D):
    for s in LAT:
        x = s * XC
        lathe(MB, x, DC, 0.90, [(0.0, RC + 0.03), (0.06, RC + 0.012), (0.10, RC), (1.12, RC)], seg=28)
        lathe(FU, x, DC, ZB, [(0.0, RC), (2.6, RC - 0.004), (5.2, RC - 0.022), (7.28, RC - 0.050)], seg=28)
        lathe(CO, x, DC, 9.28, [(0.0, 0.470), (0.02, 0.505), (0.05, 0.520), (0.085, 0.510), (0.10, 0.492), (0.13, 0.490), (0.15, 0.470), (0.46, 0.468), (0.49, 0.500), (0.52, 0.505), (0.70, 0.610), (0.72, 0.610)], seg=24)
        for k in range(-5, 6):                               # ovoli attorno
            a = k * math.radians(17)
            prima = volto(x + 0.515 * math.sin(a), DC + 0.515 * math.cos(a), a)
            scultura.posa(SF, scala(D["ovolo"], 0.150, 0.200, 0.115), 0.0, 9.785, 0.0, inc=0.42)
            kit.frame[:] = prima
        for k in (-60, -20, 20, 60):
            a = math.radians(k)
            prima = volto(x + 0.468 * math.sin(a), DC + 0.468 * math.cos(a), a)
            posa(SF, D["rosa"], 0.0, 9.615, 0.0, 1.0)
            kit.frame[:] = prima
        q = 0.665
        pl = [(x - q, 0.05), (x - q, DC + q - 0.06), (x + q, DC + q - 0.06), (x + q, 0.05)]
        corsa(CO, pl, [(-0.03, 9.985), (0.0, 9.99), (0.0, 10.045), (0.018, 10.055), (0.040, 10.085), (0.045, 10.12), (0.0, 10.135)], -0.3)
        box(CO, x - q + 0.02, x + q - 0.02, 9.99, 10.13, 0.0, DC + q - 0.1)
        for a, b in tratti(pl, 0.028):
            with parete(a, b) as L:
                perle(SF, [(0.0, 10.075), (L, 10.075)], 0.055, 0.020, 0.0)


def capitelli_bassi(D):
    for s in LAT:
        for pl, larghe in ((lato([(2.50, 0.0), (2.50, 0.20), (4.62, 0.20), (4.62, 0.0)], s), (0.30,)), (lato([(8.97, 0.0)] + M1[10:], s), ())):
            cornice(pl, [(0.0, 9.72), (0.02, 9.74), (0.035, 9.77), (0.060, 9.79), (0.150, 9.975), (0.175, 9.985), (0.175, 10.035), (0.190, 10.045), (0.215, 10.075), (0.215, 10.11), (0.0, 10.14)], -0.10)
            in_fila(SF, D["ovolo"], pl, 0.040, 9.785, 0.142, 0.138, 0.205, 0.105, 0.42)
            for a, b in tratti(pl, 0.0):
                with parete(a, b) as L:
                    if L > 0.25:
                        for x in ([L / 2] if L < 0.8 else [0.16, L / 2, L - 0.16] if L < 1.6 else [0.18, L - 0.18]):
                            posa(SF, D["rosa"], x, 9.60, 0.002, 0.88)
            for a, b in tratti(pl, 0.200):
                with parete(a, b) as L:
                    perle(SF, [(0.0, 10.062), (L, 10.062)], 0.055, 0.018, 0.0)


# ---- trabeazioni ------------------------------------------------------------------------------------------------------------------------
def trabeazioni():
    pl = due(M1)
    liscia = due([p for p in M1 if not (3.0 < p[0] < 4.0)])    # il collarino corre su tutto il muro, dietro le colonne
    cornice(liscia, [(0.0, 9.28), (0.030, 9.295), (0.055, 9.325), (0.060, 9.355), (0.045, 9.385), (0.020, 9.395), (0.020, 9.425), (0.0, 9.44)], -0.10)
    cornice(pl, [(0.0, 10.19), (0.018, 10.20), (0.018, 10.375), (0.036, 10.385), (0.036, 10.555), (0.050, 10.575), (0.070, 10.625), (0.075, 10.665), (0.075, 10.700), (0.015, 10.725), (0.0, 10.735)], -0.12)
    cornice(pl, [(0.0, 11.40), (0.040, 11.43), (0.055, 11.48), (0.090, 11.49), (0.105, 11.52), (0.105, 11.82), (0.175, 11.835), (0.215, 11.87), (0.255, 11.925), (0.270, 11.935), (0.500, 11.940), (0.500, 12.050), (0.530, 12.060),
                   (0.550, 12.095), (0.620, 12.145), (0.680, 12.170), (0.695, 12.180), (0.695, 12.195)], -0.12)
    corsa(FO, pl, [(0.109, 11.535), (0.109, 11.805)], 0.02)
    corsa(FG, pl, [(0.012, 10.72), (0.012, 11.42)], -0.10)
    dentelli(DE, pl, 0.105, 11.545, 11.790, 0.205, 0.60, 0.115)
    corsa(CN, pl, [(0.560, 12.100), (0.628, 12.146), (0.690, 12.172), (0.712, 12.190), (0.708, 12.235), (0.40, 12.300), (0.0, 12.345)], -0.12)
    # ordine alto
    pl = due(M2)
    cornice(pl, [(0.0, 20.19), (0.015, 20.20), (0.015, 20.36), (0.030, 20.37), (0.030, 20.51), (0.045, 20.53), (0.070, 20.58), (0.078, 20.61), (0.078, 20.645), (0.0, 20.665), (0.0, 21.02), (0.025, 21.03), (0.045, 21.07), (0.070, 21.08),
                   (0.070, 21.27), (0.110, 21.28), (0.135, 21.315), (0.150, 21.325), (0.290, 21.330), (0.290, 21.410), (0.310, 21.420), (0.330, 21.455), (VOLO - 0.02, 21.490), (VOLO, 21.510)], -0.55)
    corsa(FO, pl, [(0.074, 21.09), (0.074, 21.265)], 0.02)
    corsa(FG, pl, [(0.012, 20.655), (0.012, 21.035)], -0.50)
    dentelli(DE, pl, 0.070, 21.095, 21.255, 0.150, 0.58, 0.080)
    corsa(CN, pl, [(VOLO - 0.03, 21.485), (VOLO + 0.012, 21.510), (VOLO + 0.010, 21.560), (0.0, 21.640)], -0.55)
    box(MA, -4.7, 4.7, 20.2, 21.60, -0.95, -0.20)
    cornice([p for p in due(M2)], [(0.0, 19.17), (0.020, 19.18), (0.045, 19.205), (0.050, 19.235), (0.035, 19.265), (0.0, 19.28)], -0.10)


def capitelli_alti(D):
    for s in LAT:
        pl = lato(M2[1:], s)
        corsa(CO, pl, [(0.02, 19.27), (0.045, 19.60), (0.080, 19.95), (0.10, 20.04), (0.135, 20.055), (0.160, 20.09), (0.165, 20.135), (0.190, 20.150), (0.195, 20.195), (0.0, 20.215)], -0.12)
        corsa(CN, pl, [(0.185, 20.150), (0.205, 20.165), (0.203, 20.205), (0.0, 20.235)], -0.12)
        for x, d, w in ((2.86, 0.0, 0.44), (3.515, 0.08, 0.84), (4.14, 0.0, 0.46), (4.58, -0.14, 0.42)):
            posa(SN, D["frutta"], s * x, 19.285, d + 0.030, 1.0 if w > 0.6 else 0.72, s, kz=0.92) if w > 0.6 else posa(SN, D["frutta_"], s * x, 19.285, d + 0.030, 0.62, s, kz=0.90)
        posa(SN, D["valva"], s * 3.515, 19.80, 0.165, 1.02)
        for x, d, v, r in ((3.225, 0.08, -1, 0.165), (3.805, 0.08, 1, 0.165), (2.74, 0.0, -1, 0.150), (4.24, 0.0, 1, 0.150), (4.70, -0.14, 1, 0.150)):
            z = 19.865
            disco(SN, s * x, z, r, d - 0.02, d + 0.135, 16)
            chiocciola(SN, s * x, z, r * 0.98, d + 0.12, d + 0.205, s * v, 1.6, 0.36)
            scultura.posa(SN, scala(D["foglia"], 0.11, 0.20, 0.10), s * (x + v * 0.05), z - 0.10, d + 0.07)
        prima = volto(s * 4.80, -0.14, s * math.pi / 4)
        posa(SN, D["spigolo"], 0.0, 19.0, -0.02, 1.0, s)
        kit.frame[:] = prima
        prima = fianco(s, 4.80)                              # lo stesso capitello gira sul fianco
        for u in (-0.55, -0.80):
            z = 19.865
            x = -u if s > 0 else u
            disco(SN, x, z, 0.145, -0.02, 0.12, 14)
            chiocciola(SN, x, z, 0.142, 0.11, 0.19, 1 if s > 0 else -1, 1.5, 0.36)
        posa(SN, D["frutta_"], s * 0.62, 19.285, 0.03, 0.72, s, kz=0.9)
        kit.frame[:] = prima


# ---- attico, raccordi, acroteri ---------------------------------------------------------------------------------------------------------
RAC = [(4.70, 19.02), (4.86, 18.55), (5.10, 18.00), (5.60, 17.00), (6.30, 16.00), (7.10, 15.00), (7.80, 14.24)]


def attico(D):
    for s in LAT:
        pl = lato(A1, s)
        cornice(pl, [(0.0, 12.33), (0.030, 12.34), (0.030, 12.52), (0.0, 12.56)], -0.12)
        cornice(pl, [(0.0, 13.70), (0.020, 13.72), (0.035, 13.77), (0.060, 13.79), (0.070, 13.83), (0.150, 13.85), (0.150, 13.93), (0.170, 13.95), (0.195, 14.02), (0.215, 14.05), (0.215, 14.07)], -0.12)
        corsa(CN, pl, [(0.200, 14.035), (0.228, 14.065), (0.224, 14.11), (0.09, 14.20), (0.0, 14.27)], -0.12)
        # dadi sopra le colonne
        q = lato([(3.05, 0.0), (3.05, 0.63), (3.98, 0.63), (3.98, 0.0)], s)
        cornice(q, [(0.05, 14.20), (0.05, 14.30), (0.0, 14.34)], -0.1)
        cornice(q, [(0.0, 15.13), (0.030, 15.15), (0.075, 15.21), (0.080, 15.26), (0.0, 15.28)], -0.1)
        corsa(CN, q, [(0.075, 15.24), (0.092, 15.262), (0.088, 15.30), (0.0, 15.345)], -0.30)
        lastra(CN, [(a, max(-0.1, min(d, 0.40))) for a, d in lato([(3.12, -0.1), (3.12, 0.40), (3.91, 0.40), (3.91, -0.1)], s)], 15.27, 15.350)
        # raccordi: muro sotto la curva e fascia rilevata sull'orlo
        orlo = curva(RAC, 4)
        dentro = [(x - 0.27 * a, z - 0.27 * b) for (x, z), (a, b) in zip(orlo, normali(orlo))]
        prisma(FA, spec(s, [(4.60, 13.9), (4.60, 19.02)] + orlo + [(7.80, 13.9)])[::-s], -0.78, -0.34)
        gcr.aperto(CO, *(spec(s, l) for l in (dentro, orlo)), [(0.0, -0.40), (0.0, -0.215), (0.10, -0.195), (0.90, -0.195), (1.0, -0.215), (1.0, -0.80)])
        su = [(x + 0.022 * a, z + 0.022 * b) for (x, z), (a, b) in zip(orlo, normali(orlo))]
        gcr.aperto(CN, *(spec(s, l) for l in ([(x - 0.05 * a, z - 0.05 * b) for (x, z), (a, b) in zip(orlo, normali(orlo))], su)), [(0.0, -0.81), (0.0, -0.185), (1.0, -0.20), (1.0, -0.81)])
        # la voluta grande
        x, z, r = s * 8.42, 14.72, 0.46
        disco(CO, x, z, r, -0.74, -0.18, 26)
        chiocciola(CO, x, z, r * 1.0, -0.20, -0.075, s, 2.1, 0.40)
        gcr.aperto(CN, *(spec(s, l) for l in ([(8.42 + 0.455 * math.cos(a), z + 0.455 * math.sin(a)) for a in np.linspace(2.5, 0.35, 12)], [(8.42 + 0.485 * math.cos(a), z + 0.485 * math.sin(a)) for a in np.linspace(2.5, 0.35, 12)])),
                   [(0.0, -0.76), (0.0, -0.17), (1.0, -0.17), (1.0, -0.76)])
        # acroterio coi fianchi incavati
        a0, a1 = tra(s, 9.54, 10.54)
        box(MA, a0, a1, 14.15, 15.24, -0.70, 0.27)
        prisma(MA, spec(s, [(9.02, 14.15)] + curva([(9.04, 14.24), (9.20, 14.44), (9.32, 14.78), (9.38, 15.24)], 3) + [(9.60, 15.24), (9.60, 14.15)])[::-s], -0.62, 0.0)
        prisma(MA, spec(s, [(10.48, 14.15), (10.48, 15.24)] + curva([(10.70, 15.24), (10.76, 14.86), (10.90, 14.50), (11.02, 14.28)], 3) + [(11.02, 14.15)])[::-s], -1.45, 0.0)
        q = lato([(9.38, -0.62), (9.38, 0.0), (9.54, 0.0), (9.54, 0.27), (10.54, 0.27), (10.54, 0.0), (10.70, 0.0), (10.70, -1.45)], s)
        cornice(q, [(0.0, 15.20), (0.02, 15.22), (0.055, 15.27), (0.060, 15.31), (0.0, 15.33)], -0.1)
        corsa(CN, q, [(0.055, 15.295), (0.075, 15.315), (0.072, 15.35), (0.0, 15.385)], -0.12)
        lastra(CN, [(x_, min(d, 0.17)) for x_, d in lato([(9.46, -0.62), (9.46, -0.08), (9.62, 0.17), (10.46, 0.17), (10.62, -0.08), (10.62, -1.40), (10.0, -1.40), (10.0, -0.62)], s)], 15.20, 15.380)
        cornice(lato([(9.54, 0.0), (9.54, 0.27), (10.54, 0.27), (10.54, 0.0)], s), [(0.045, 14.20), (0.045, 14.36), (0.0, 14.41)], -0.1)


def normali(l):
    """normale verso l'esterno (in su e verso destra) di una linea che scende verso destra."""
    out = []
    for i in range(len(l)):
        (xa, za), (xb, zb) = l[max(0, i - 1)], l[min(len(l) - 1, i + 1)]
        q = math.hypot(xb - xa, zb - za)
        out.append(((za - zb) / q, (xb - xa) / q))
    return out


def frontone():
    zb = 21.60
    for s in LAT:
        dentro = curva([(1.62, 21.62), (1.80, 21.86), (2.05, 22.08), (2.23, 22.45), (2.28, 23.00), (2.24, 23.45), (2.10, 23.93)], 4)
        prisma(MA, spec(s, [(4.80, zb)] + dentro[::-1])[::-s] if s > 0 else spec(s, [(4.80, zb)] + dentro[::-1]), -0.93, -0.12)
        su, giu = [(2.09, 23.96), (4.96, 21.86)], [(2.27, 23.30), (4.27, 21.84)]
        a, b = spec(s, giu), spec(s, su)
        gcr.aperto(CO, a, b, [(0.0, -0.80), (0.0, -0.085), (0.10, -0.065), (0.16, -0.050), (0.42, -0.050), (0.46, 0.010), (0.52, 0.030), (0.56, 0.090), (0.70, 0.095), (0.74, 0.115), (0.92, 0.155), (1.0, 0.160), (1.0, -0.95)])
        t = lambda k: [(x + (u - x) * k, z + (w - z) * k) for (x, z), (u, w) in zip(a, b)]
        gcr.aperto(FO, t(0.17), t(0.41), [(0.0, -0.10), (0.0, -0.047), (1.0, -0.047), (1.0, -0.10)])
        gcr.aperto(CN, t(0.90), t(1.045), [(0.0, -0.10), (0.0, 0.150), (0.4, 0.170), (1.0, 0.165), (1.0, -0.97)])
        l0, l1 = t(0.18), t(0.40)
        n = 21
        for k in range(n):                                   # dentelli lungo lo spiovente
            u0, u1 = (k + 0.22) / n, (k + 0.80) / n
            p = [(l[0][0] + (l[1][0] - l[0][0]) * u, l[0][1] + (l[1][1] - l[0][1]) * u) for l, u in ((l0, u0), (l0, u1), (l1, u1), (l1, u0))]
            prisma(DE, p, -0.06, 0.012)
    # il dado in mezzo, a campana, con la croce di ferro
    f = curva([(1.02, 21.62), (0.80, 21.86), (0.56, 22.14), (0.44, 22.52), (0.40, 23.22)], 4)
    prisma(MA, f + [(-x, z) for x, z in f[::-1]], -0.90, -0.10)
    pl = [(-0.40, -0.90), (-0.40, -0.10), (0.40, -0.10), (0.40, -0.90)]
    corsa(CO, pl, [(0.0, 23.10), (0.02, 23.12), (0.03, 23.16), (0.05, 23.17), (0.05, 23.27), (0.12, 23.29), (0.16, 23.33), (0.20, 23.37), (0.20, 23.40)], -0.3)
    dentelli(DE, pl, 0.050, 23.175, 23.265, 0.085, 0.58, 0.040)
    corsa(CN, pl, [(0.19, 23.385), (0.215, 23.40), (0.212, 23.44), (0.0, 23.49)], -0.38)
    box(MA, -0.33, 0.33, 23.40, 23.70, -0.82, -0.18)
    box(CN, -0.345, 0.345, 23.68, 23.725, -0.835, -0.165)
    box(MA, -0.22, 0.22, 23.70, 24.00, -0.72, -0.28)
    x, d, z = 0.0, -0.50, 24.0
    box(BU, x - 0.026, x + 0.026, z - 0.05, z + 1.42, d - 0.026, d + 0.026)
    box(BU, x - 0.40, x + 0.40, z + 0.86, z + 0.908, d - 0.022, d + 0.022)
    for a, b in ((x - 0.40, z + 0.884), (x + 0.40, z + 0.884), (x, z + 1.30)):
        disco(BU, a, b, 0.062, d - 0.02, d + 0.02, 8)
        prisma(BU, [(a - 0.034, b), (a, b - 0.034), (a + 0.034, b), (a, b + 0.034)] if a == x else [(a - 0.13, b), (a, b - 0.05), (a + 0.13, b), (a, b + 0.05)], d - 0.012, d + 0.012)
    prisma(BU, [(x - 0.02, z + 1.42), (x + 0.02, z + 1.42), (x + 0.012, z + 1.82), (x - 0.012, z + 1.82)], d - 0.012, d + 0.012)
    prisma(BU, [(x - 0.01, z + 1.50), (x + 0.0, z + 1.80), (x - 0.12, z + 1.84), (x - 0.30, z + 1.83), (x - 0.22, z + 1.72), (x - 0.10, z + 1.64)], d - 0.008, d + 0.008)


# ---- portale ----------------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.30
    box(PO, -1.40, 1.40, -0.02, 5.24, d - 0.06, d - 0.012)
    box(BU, -1.42, 1.42, -0.1, 5.3, -0.9, d - 0.05)
    zs = (0.02, 0.46, 1.22, 1.98, 2.74, 3.51, 4.28, 5.06)
    for s in LAT:
        box(PO, *tra(s, 0.030, 0.128), 0.02, 5.06, d - 0.02, d + 0.012)
        box(PO, *tra(s, 0.735, 0.830), 0.02, 5.06, d - 0.02, d + 0.012)
        box(PO, *tra(s, 1.215, 1.40), 0.0, 5.24, d - 0.02, d + 0.030)
        for z0, z1 in zip(zs, zs[1:]):
            box(PO, *tra(s, 0.030, 1.24), z1 - 0.045, z1 + 0.045, d - 0.02, d + 0.012)
            box(PR, *tra(s, 0.128, 0.735), z1 - 0.012, z1 + 0.012, d, d + 0.026)
            for x0, x1 in ((0.128, 0.735), (0.830, 1.215)):
                a, b = tra(s, x0 + 0.030, x1 - 0.030)
                k = 0.035
                v = [kit.P(x, z, e) for e, i in ((d - 0.012, 0.0), (d + 0.010, k), (d + 0.010, k)) for x, z in ((a + i, z0 + 0.075 + i), (b - i, z0 + 0.075 + i), (b - i, z1 - 0.075 - i), (a + i, z1 - 0.075 - i))]
                kit.add(PR, v[:8], [[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j] for j in range(4)] + [[4, 5, 6, 7], [3, 2, 1, 0]])
    box(PO, -0.036, 0.036, 0.02, 5.06, d, d + 0.030)
    box(PO, -1.40, 1.40, 5.04, 5.24, d - 0.02, d + 0.030)
    disco(LT, 0.072, 1.245, 0.026, d, d + 0.040, 8)
    box(PP, -1.45, 1.45, -0.6, 0.0, -0.5, 0.215)


def stipiti(D):
    est = 1.71
    d0, d1 = [(VX, -0.10), (VX, VZ), (-VX, VZ), (-VX, -0.10)], [(est, -0.10), (est, 5.52), (-est, 5.52), (-est, -0.10)]
    gcr.aperto(PP, d0, d1, [(0.0, -0.36), (0.0, 0.165), (0.05, 0.185), (0.42, 0.185), (0.45, 0.165), (0.52, 0.160), (0.56, 0.185), (0.62, 0.200), (0.66, 0.190), (0.70, 0.170), (0.90, 0.170), (0.93, 0.150), (1.0, 0.145), (1.0, -0.05)])
    for s in LAT:
        # la fascia di fianco: voluta in basso, listello, campanule, voluta, testina alata
        box(MU, *tra(s, 1.68, 2.16), 0.34, 1.36, -0.05, 0.035)
        c, z = s * 1.885, 0.655
        disco(PP, c, z, 0.225, 0.02, 0.085, 22)
        chiocciola(SF, c, z, 0.222, 0.08, 0.135, -s, 1.9, 0.36)
        gcr.aperto(PP, *(spec(s, l) for l in ([(1.70, 1.36), (1.72, 1.20), (1.79, 1.07), (1.90, 0.98), (1.94, 0.86)], [(1.845, 1.36), (1.86, 1.22), (1.93, 1.13), (2.07, 1.04), (2.13, 0.72)])), [(0, 0.0), (0, 0.075), (0.2, 0.090), (0.8, 0.090), (1, 0.075), (1, 0.0)])
        box(PP, *tra(s, 1.70, 1.845), 1.36, 2.26, -0.02, 0.075)
        for z in (3.265, 2.995, 2.725, 2.485):
            posa(SF, D["campanula"], s * 1.815, z, 0.055, 1.18, s)
        posa(SF, D["bocciolo"], s * 1.86, 3.315, 0.07, 1.15, s)
        box(PP, *tra(s, 1.72, 1.92), 2.24, 3.30, -0.02, 0.045)
        c, z = s * 1.80, 3.63
        disco(PP, c, z, 0.150, 0.02, 0.085, 18)
        chiocciola(SF, c, z, 0.150, 0.08, 0.130, s, 1.7, 0.36)
        gcr.aperto(PP, *(spec(s, l) for l in ([(1.72, 3.80), (1.86, 3.80), (1.95, 3.70), (1.93, 3.50), (1.82, 3.46)], [(1.72, 3.92), (1.92, 3.90), (2.035, 3.72), (2.00, 3.46), (1.80, 3.38)])), [(0, 0.0), (0, 0.07), (0.3, 0.095), (0.7, 0.095), (1, 0.07), (1, 0.0)])
        gcr.aperto(PP, *(spec(s, l) for l in ([(1.775, 4.22), (1.785, 4.05), (1.84, 3.93), (1.94, 3.90)], [(1.86, 4.22), (1.87, 4.10), (1.92, 4.00), (1.985, 3.96)])), [(0, 0.0), (0, 0.055), (1, 0.055), (1, 0.0)])
        posa(SF, D["cherubino"], s * 1.915, 4.005, 0.045, 1.0, s)


SPALLA = [(1.70, 5.00), (1.72, 5.16), (1.80, 5.42), (1.98, 5.76), (2.09, 6.02), (2.08, 6.20), (1.98, 6.34), (1.84, 6.42), (1.815, 6.60), (1.80, 6.78), (1.70, 6.92), (1.69, 7.16)]


def tavola(D):
    """il pannello sopra la porta: contorno a orecchie, arco a gola fra i due monconi di cornice, ovale, ghirlanda."""
    o = curva(SPALLA, 3)
    a0 = math.asin((7.60 - AZ) / AR)
    arco = giro(0.0, AZ, AR - 0.10, AR - 0.10, 24, a0, math.pi - a0)
    solido(PP, [(1.45, 5.20)] + o + arco + [(-x, z) for x, z in o[::-1]] + [(-1.45, 5.20)], [(giro(0.0, OZ, ORX - 0.10, ORZ - 0.10, 40), 0.015)], -0.05, 0.110)
    for s in LAT:                                            # orlo rilevato del contorno e la voluta dell'orecchia
        p = curva(SPALLA[2:], 3)
        n = [(-(b[1] - a[1]), b[0] - a[0]) for a, b in zip([p[0]] + p[:-1], p[1:] + [p[-1]])]
        n = [(x / math.hypot(x, z), z / math.hypot(x, z)) for x, z in n]
        gcr.aperto(PP, *(spec(s, l) for l in ([(x + 0.075 * a, z + 0.075 * b) for (x, z), (a, b) in zip(p, n)], p)), [(0, 0.06), (0, 0.130), (0.3, 0.155), (0.8, 0.165), (1, 0.150), (1, -0.02)])
        disco(PP, s * 1.925, 6.10, 0.135, 0.08, 0.150, 16)
        chiocciola(SF, s * 1.925, 6.10, 0.135, 0.145, 0.185, -s, 1.6, 0.34)
        for l, w in (([(1.62, 5.40), (1.60, 5.80), (1.55, 6.02), (1.63, 6.22), (1.60, 6.46), (1.50, 6.66), (1.32, 6.74), (1.20, 6.78)], 0.030), ([(0.72, 5.54), (0.88, 5.70), (0.98, 5.90), (1.02, 6.06)], 0.035)):
            l = curva(l, 3)
            scultura.nastro(PP, spec(s, l), w, 0.09, 0.128)
    # architrave liscio sopra la porta
    box(PP, -1.32, 1.32, 5.50, 5.545, 0.05, 0.150)
    # ovale
    n = 36
    g = lambda k: giro(0.0, OZ, ORX - k, ORZ - k, n)
    anello(PP, g(0.20), g(0.0), [(0, 0.02), (0.05, 0.085), (0.14, 0.095), (0.18, 0.130), (0.30, 0.140), (0.34, 0.175), (0.46, 0.215), (0.62, 0.225), (0.78, 0.205), (0.88, 0.165), (0.90, 0.140), (1.0, 0.130), (1.0, 0.05)])
    posa(SF, D["madonna"], 0.0, OZ, 0.020, 1.0)
    # arco a gola
    a0, m = math.asin((7.68 - AZ) / AR), 30
    g = lambda r: giro(0.0, AZ, r, r, m, a0, math.pi - a0)
    r0 = 1.42
    t = lambda r: (r - r0) / (AR - r0)
    gcr.aperto(PP, g(r0), g(AR), [(0, 0.05), (0, 0.120), (t(1.46), 0.150), (t(1.50), 0.150), (t(1.52), 0.190), (t(1.58), 0.215), (t(1.62), 0.215), (t(1.64), 0.250), (t(1.70), 0.300), (t(1.74), 0.345), (t(1.76), 0.350), (t(1.77), 0.385), (t(1.84), 0.395),
                                  (t(1.85), 0.430), (t(1.90), 0.470), (t(1.93), 0.510), (1, 0.520), (1, -0.05)])
    gcr.aperto(FG, g(1.905), g(AR + 0.025), [(0, 0.40), (0, 0.480), (0.4, 0.530), (1, 0.535), (1, -0.05)])
    prisma(PP, [(1.52, 7.20)] + giro(0.0, AZ, 1.55, 1.55, 24, math.asin((7.4 - AZ) / 1.55), math.pi - math.asin((7.4 - AZ) / 1.55)) + [(-1.52, 7.20)], 0.0, 0.118)
    # i due monconi di cornice
    for s in LAT:
        pl = lato([(1.44, -0.05), (1.44, 0.18), (1.70, 0.18), (1.70, -0.05)], s)
        corsa(PP, pl, [(0.0, 6.98), (0.025, 7.00), (0.030, 7.06), (0.055, 7.10), (0.060, 7.15), (0.030, 7.17), (0.030, 7.30), (0.060, 7.33), (0.080, 7.36), (0.080, 7.40), (0.130, 7.44), (0.180, 7.46), (0.190, 7.50), (0.270, 7.505), (0.270, 7.57), (0.300, 7.59),
                       (0.330, 7.635), (0.340, 7.66)], -0.10)
        box(PP, *tra(s, 1.46, 1.68), 6.99, 7.64, -0.03, 0.17)
        corsa(FG, pl, [(0.325, 7.630), (0.355, 7.650), (0.352, 7.695), (0.05, 7.715)], -0.10)
        lastra(FG, lato([(1.15, -0.03), (1.15, 0.44), (1.98, 0.44), (1.98, -0.03)], s), 7.640, 7.705)
    # ghirlanda di campanule attorno all'ovale
    for s in LAT:
        l = curva([(0.30, 7.72), (0.56, 7.60), (0.80, 7.32), (0.95, 7.02), (1.03, 6.70), (1.05, 6.36), (1.09, 6.08), (1.19, 5.82), (1.34, 5.58)], 6)
        lun = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(l, l[1:])])]
        for k in range(12):
            u = lun[-1] * (k + 0.02) / 12
            x, z = (float(np.interp(u, lun, [p[i] for p in l])) for i in (0, 1))
            x1, z1 = (float(np.interp(u + 0.2, lun, [p[i] for p in l])) for i in (0, 1))
            posa(SF, D["campanula"], s * x, z, 0.112, 1.22, s, giro=math.atan2(z1 - z, s * (x1 - x)) + math.pi / 2)
        for u in (0.18, 0.42):                               # riccioli in chiave
            posa(SF, D["foglia"], s * u * 0.62, 7.99 - 0.10 * u, 0.13, 0.26, s, giro=s * (0.55 + u))
        chiocciola(SF, s * 0.115, 7.70, 0.105, 0.115, 0.20, -s, 1.4, 0.36)
    posa(SF, D["chiave"], 0.0, 8.185, 0.50, 1.02)


def cima_portale(D):
    posa(SF, D["angelo1"], 0.0, 0.03, 0.0, 1.0)
    posa(SF, D["angelo2"], 0.0, 0.03, 0.0, 1.0)
    posa(SF, D["stemma"], 0.015, 9.045, 0.28, 1.0)
    box(PP, -0.25, 0.25, 8.40, 9.55, -0.02, 0.30)
    c = random.Random(5)
    # i cartigli: rotoli di pietra, con segni al posto delle scritte
    for s, giu, su in ((-1, [(1.955, 8.33, 0.52), (1.985, 8.10, 0.56), (1.975, 7.90, 0.56), (1.955, 7.78, 0.60), (2.03, 7.735, 0.66)], [(0.985, 8.90, 0.50), (1.03, 8.62, 0.44), (1.10, 8.38, 0.40), (1.20, 8.20, 0.36)]),
                       (1, [(1.985, 8.40, 0.52), (1.955, 8.15, 0.55), (1.925, 7.90, 0.57), (1.895, 7.77, 0.62), (1.82, 7.735, 0.68)], [(0.975, 8.62, 0.56), (1.10, 8.60, 0.44), (1.16, 8.40, 0.36), (1.16, 8.18, 0.34)])):
        rotolo([(s * x, z, d) for x, z, d in giu], 0.175, c)
        rotolo([(s * x, z, d) for x, z, d in su], 0.150, c)
        rotolo([(s * 0.985, 8.88 if s < 0 else 8.62, 0.50), (s * 0.86, 8.70 if s < 0 else 8.545, 0.47), (s * 0.70, 8.60 if s < 0 else 8.53, 0.42), (s * 0.52, 8.62 if s < 0 else 8.58, 0.36), (s * 0.38, 8.68, 0.32)], 0.200, c, True)


def rotolo(p, w, c, steso=False):
    """nastro di pietra che passa per i punti (x, z, d): largo w (in verticale se steso, in orizzontale se pende)."""
    q = curva([(x, z) for x, z, d in p], 4)
    e = [k[0] for k in curva([(d, 0.0) for x, z, d in p], 4)]
    v = []
    for (x, z), d in zip(q, e):
        for a, b in ((-1, 0), (1, 0), (1, -0.035), (-1, -0.035)):
            v.append(kit.P(x + (0 if steso else a * w / 2), z + (a * w / 2 if steso else 0), d + b))
    n = len(q)
    kit.add(SF, v, [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)] + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])
    for i in range(1, n - 2, 2):                             # segni al posto delle lettere, che nelle foto si leggono solo a pezzi
        (x, z), (x1, z1) = q[i], q[i + 1]
        d = (e[i] + e[i + 1]) / 2
        if steso:
            h = w * c.uniform(-0.04, 0.10)
            prisma(SE, rett(min(x, x1) + 0.012, min(x, x1) + 0.020, (z + z1) / 2 + h - 0.030, (z + z1) / 2 + h + 0.030), d - 0.01, d + 0.006)
        else:
            m = c.uniform(0.26, 0.34) * w
            zz = (z + z1) / 2
            prisma(SE, rett(x - m, x + m * c.uniform(0.6, 1.0), zz - 0.005, zz + 0.004), d - 0.01, d + 0.007)


# ---- finestrone -------------------------------------------------------------------------------------------------------------------------
def finestrone(D):
    # vetrata a fasce colorate coi piombi
    d = -0.72
    R, zc = 1.24, 16.05
    f = lambda r: [(r, FZ - 0.05), (r, zc)] + giro(0.0, zc, r, r, 18, 0.0, math.pi) + [(-r, zc), (-r, FZ - 0.05)]
    prisma(VR, f(R), d - 0.03, d)
    prisma(VV, f(0.66), d - 0.02, d + 0.004)
    prisma(VC, [(0.25, 13.95), (0.25, 16.05), (-0.25, 16.05), (-0.25, 13.95)], d - 0.02, d + 0.008)
    disco(VR, 0.0, 16.08, 0.25, d - 0.02, d + 0.010, 14)
    box(VB, -0.25, 0.25, FZ - 0.05, 13.95, d - 0.02, d + 0.008)
    for s in LAT:
        box(VC, *tra(s, 0.27, 0.64), FZ - 0.05, 13.60, d - 0.02, d + 0.006)
        box(VE, *tra(s, 0.27, 0.64), FZ - 0.05, 13.58, d - 0.02, d + 0.0075)
        box(VB, *tra(s, 0.69, 1.20), FZ - 0.05, 13.36, d - 0.02, d + 0.006)
        disco(VC, s * 0.93, 15.10, 0.165, d - 0.02, d + 0.006, 12)
        disco(VR, s * 0.93, 15.10, 0.145, d - 0.02, d + 0.008, 12)
        for x in (0.26, 0.67):
            box(PM, *tra(s, x - 0.014, x + 0.014), FZ - 0.05, 16.05, d - 0.01, d + 0.020)
        for z in (13.36, 14.42, 15.10, 15.60):
            box(PM, *tra(s, 0.67 if z == 13.36 else 0.26, 1.24), z - 0.010, z + 0.010, d - 0.01, d + 0.016)
        for a in (32, 62):
            b = math.radians(a)
            p, q = (0.68 * math.cos(b), zc + 0.68 * math.sin(b)), (1.24 * math.cos(b), zc + 1.24 * math.sin(b))
            u = (-math.sin(b) * 0.011, math.cos(b) * 0.011)
            prisma(PM, spec(s, [(p[0] - u[0], p[1] - u[1]), (q[0] - u[0], q[1] - u[1]), (q[0] + u[0], q[1] + u[1]), (p[0] + u[0], p[1] + u[1])]), d - 0.01, d + 0.016)
    box(PM, -1.24, 1.24, 16.03, 16.07, d - 0.01, d + 0.024)
    for z in (13.95, 14.75, 15.35):
        box(PM, -0.26, 0.26, z - 0.008, z + 0.008, d - 0.01, d + 0.018)
    for r in (0.67, 1.22):
        gcr.aperto(PM, giro(0, zc, r - 0.014, r - 0.014, 16, 0, math.pi), giro(0, zc, r + 0.014, r + 0.014, 16, 0, math.pi), [(0, d - 0.01), (0, d + 0.020), (1, d + 0.020), (1, d - 0.01)])
    box(BU, -1.4, 1.4, FZ - 0.2, 17.6, -1.0, d - 0.025)
    box(PM, -1.24, 1.24, FZ - 0.05, FZ + 0.03, d - 0.01, d + 0.03)
    # cordone e cornice attorno al vano
    dentro = [(1.20, FZ - 0.02), (1.20, FI_), (FR, FI_)] + giro(0.0, FI_, FR, FR, 22, 0.0, math.pi)[1:-1] + [(-FR, FI_), (-1.20, FI_), (-1.20, FZ - 0.02)]
    fuori = [(1.46, FZ - 0.02), (1.46, FI_), (FR + 0.24, FI_)] + giro(0.0, FI_, FR + 0.24, FR + 0.24, 22, 0.0, math.pi)[1:-1] + [(-FR - 0.24, FI_), (-1.46, FI_), (-1.46, FZ - 0.02)]
    e = -0.15
    gcr.aperto(CO, dentro, fuori, [(0, e - 0.4), (0, e + 0.030), (0.10, e + 0.055), (0.34, e + 0.060), (0.38, e + 0.085), (0.50, e + 0.090), (0.55, e + 0.115), (0.92, e + 0.125), (1.0, e + 0.110), (1.0, e - 0.02)])
    m = lambda t: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(dentro, fuori)]
    l = m(0.22)
    perle(SF, l[:2], 0.098, 0.040, e + 0.052)
    perle(SF, l[2:-2], 0.098, 0.040, e + 0.052)
    perle(SF, l[-2:], 0.098, 0.040, e + 0.052)
    perle(SF, [(-1.16, FZ - 0.12), (1.16, FZ - 0.12)], 0.098, 0.036, e + 0.075)
    cornice([(-1.40, e), (1.40, e)], [(0.0, 12.55), (0.06, 12.57), (0.06, 12.70), (0.09, 12.72), (0.06, 12.76), (0.055, 12.90), (0.10, 12.915), (0.10, 12.965), (-0.40, 12.975)], -0.50)
    for s in LAT:
        # pilastrini, capitellini, volutine
        box(CO, *tra(s, 1.44, 1.80), 12.50, 17.50, e - 0.05, e + 0.045)
        box(CO, *tra(s, 1.52, 1.72), 12.62, 16.02, e, e + 0.095)
        perle(SF, [(s * 1.62, 12.75), (s * 1.62, 14.80)], 0.075, 0.026, e + 0.093)
        pl = lato([(1.10, e), (1.10, e + 0.10), (1.44, e + 0.10), (1.44, e + 0.115), (1.80, e + 0.115), (1.80, e)], s)
        cornice(pl, [(0.0, 16.02), (0.030, 16.04), (0.030, 16.10), (0.050, 16.13), (0.055, 16.20), (0.090, 16.24), (0.100, 16.27), (0.100, 16.32), (0.0, 16.35)], -0.08)
        box(CO, *tra(s, 1.53, 1.71), 16.34, 17.50, e, e + 0.085)
        box(FO, *tra(s, 1.555, 1.685), 16.50, 17.30, e, e + 0.088)
        box(CO, *tra(s, 1.54, 1.70), 15.72, 16.03, e, e + 0.105)
        posa(SF, D["volutina"], s * 1.86, 15.20, e + 0.02, 1.06, s)
        box(CO, *tra(s, 1.76, 1.88), 12.80, 14.75, e - 0.02, e + 0.030)
        posa(SF, D["fregetto"], s * 2.12, 12.82, e + 0.005, 1.0, s)
        # triangoli fra arco e cornice
        a = giro(0.0, FI_, FR + 0.30, FR + 0.30, 8, 0.16, math.pi / 2 - 0.22)
        prisma(CO, spec(s, a + [(1.40, 17.36)])[::-s] if s < 0 else a + [(1.40, 17.36)], e - 0.02, e + 0.045)
        c, z = s * 2.28, 17.66
        disco(CO, c, z, 0.085, e, e + 0.17, 12)
        chiocciola(SF, c, z, 0.085, e + 0.16, e + 0.20, s, 1.3, 0.36)
    # cornice
    pl = due([(0.40, e + 0.17), (0.48, e + 0.17), (0.48, e + 0.115), (1.78, e + 0.115), (1.78, e)])
    cornice(pl, [(0.0, 17.40), (0.020, 17.42), (0.020, 17.47), (0.045, 17.49), (0.045, 17.61), (0.080, 17.63), (0.130, 17.69), (0.145, 17.71), (0.235, 17.715), (0.235, 17.80), (0.260, 17.82), (0.300, 17.89), (0.315, 17.91), (0.315, 17.94)], -0.10)
    dentelli(DE, pl, 0.045, 17.500, 17.600, 0.100, 0.58, 0.045)
    corsa(CN, pl, [(0.300, 17.905), (0.330, 17.93), (0.327, 17.985), (0.0, 18.02)], -0.12)
    posa(SF, D["foglia"], 0.0, 17.50, e + 0.12, 0.42, 1, kz=0.44)
    posa(SF, D["bocciolo"], 0.0, 17.43, e + 0.22, 1.4)
    # cimasa
    for s in LAT:
        posa(SN, D["fastigio"], 0.0, 18.005, e + 0.06, 1.0, s)
    posa(SN, D["mensolina"], 0.0, 18.00, e + 0.10, 1.0)
    cornice([(-0.38, e), (-0.38, e + 0.24), (0.38, e + 0.24), (0.38, e)], [(0.0, 18.36), (0.03, 18.38), (0.05, 18.42), (0.10, 18.45), (0.12, 18.47), (0.12, 18.50)], -0.15)
    corsa(CN, [(-0.38, e), (-0.38, e + 0.24), (0.38, e + 0.24), (0.38, e)], [(0.115, 18.485), (0.135, 18.50), (0.132, 18.545), (0.0, 18.57)], -0.20)
    box(CO, -0.24, 0.24, 18.50, 19.70, e - 0.02, e + 0.12)
    posa(SN, D["stemma_alto"], 0.02, 19.30, e + 0.10, 1.0)


# ---- fianchi, transetto, retro -----------------------------------------------------------------------------------------------------------
XF, DT, DR = 10.60, -18.70, -30.50                          # muro delle cappelle, fronte e retro del transetto
TX = 13.60


def cresta(x0, x1, z, forte, passo, seme):
    """orlo di un muro sbrecciato."""
    c = random.Random(seme)
    n = max(2, round(abs(x1 - x0) / passo))
    out = []
    for i in range(n):
        h = z + c.uniform(-forte, forte)
        out += [(x0 + (x1 - x0) * (i + 0.02) / n, h), (x0 + (x1 - x0) * (i + 0.98) / n, h + c.uniform(-0.03, 0.03))]
    return out


def murato(c, z0, zi, r, mat, arco_, fondo):
    """vano ad arco murato sul piano del fianco: ghiera e tamponamento arretrato. Rende il contorno del vano."""
    v = [(c + r, z0)] + giro(c, zi, r, r, 10, 0.0, math.pi) + [(c - r, z0)]
    if arco_:
        gcr.aperto(arco_, giro(c, zi, r, r, 10, 0.0, math.pi), giro(c, zi, r + 0.24, r + 0.24, 10, 0.0, math.pi), [(0, -0.05), (0, 0.030), (1, 0.030), (1, -0.05)])
    prisma(mat, [(c + r + 0.02, z0 - 0.02)] + giro(c, zi, r + 0.02, r + 0.02, 10, 0.0, math.pi) + [(c - r - 0.02, z0 - 0.02)], fondo - 0.1, fondo)
    return v


def cappelle():
    """le cappelle ai lati sono senza volta: restano il muro di fuori, sbrecciato, e gli speroni che salgono alla navata."""
    for s in LAT:
        prima = fianco(s, XF)
        u = (lambda d: -d) if s > 0 else (lambda d: d)
        a, b = sorted((u(-1.50), u(DT)))
        box(CB, a, b, -1.3, 6.95, -0.75, 0.0)
        prisma(CB, [(a, 6.40), (b, 6.40)] + cresta(b, a, 6.82, 0.16, 0.55, 9 + s), -0.1, 0.012)
        box(CP, a, b, 3.35, 3.45, -0.1, 0.018)
        fori = [(murato(u(c), 7.05, 7.98, 0.74, CB, CP, -0.22), -0.24) for c in (-4.55, -11.50, -17.30)]
        fori = [([(x, max(z, 7.05)) for x, z in f], g) for f, g in fori]
        solido(CP, [(a, 6.95), (b, 6.95)] + cresta(b, a, 9.62 if s > 0 else 8.7, 0.20, 0.85, 4 + s), fori, -0.75, 0.0)
        if s > 0:                                            # pluviali bianchi
            for c, z0 in ((-8.10, 5.75), (-15.00, 5.75)):
                tube(LT, (u(c), 9.30, 0.07), (u(c), z0, 0.07), 0.052, 0.052, 7)
                box(LT, u(c) - 0.12, u(c) + 0.12, 9.25, 9.50, 0.0, 0.20)
            tube(LT, (u(-15.0), 5.78, 0.07), (u(-6.70), 5.68, 0.07), 0.052, 0.052, 7)
            tube(LT, (u(-6.70), 5.70, 0.07), (u(-6.70), -0.55, 0.07), 0.052, 0.052, 7)
        kit.frame[:] = prima
        # speroni a voluta
        for d in (-5.20, -11.80):
            l = curva([(5.0, 17.3), (5.55, 16.6), (6.30, 14.9), (7.30, 13.1), (8.60, 11.5), (10.55, 10.1)], 3)
            prisma(CP, spec(s, [(5.0, -1.0)] + l + [(10.55, -1.0)])[::-s] if s > 0 else spec(s, [(5.0, -1.0)] + l + [(10.55, -1.0)]), d - 0.62, d)
            gcr.aperto(CB, *(spec(s, q) for q in ([(x - 0.10, z - 0.16) for x, z in l], [(x + 0.04, z + 0.06) for x, z in l])), [(0, d - 0.66), (0, d + 0.04), (1, d + 0.04), (1, d - 0.66)])
        lastra(MC, lato([(5.0, DT + 0.1), (5.0, -0.8), (10.0, -0.8), (10.0, DT + 0.1)], s), -1.6, zmar(8.0, -9.0) - 0.04)


def navata():
    lastra(CP, [(-5.15, DT - 0.2), (-5.15, -1.05), (5.15, -1.05), (5.15, DT - 0.2)], -1.3, 18.95)
    lastra(TF, [(-4.85, DT - 0.2), (-4.85, -0.9), (4.85, -0.9), (4.85, DT - 0.2)], 18.9, 19.02)
    for s in LAT:
        box(CP, *tra(s, 4.80, 5.15), 18.9, 19.30, DT, -0.90)
        prima = fianco(s, 5.15)
        u = (lambda d: -d) if s > 0 else (lambda d: d)
        for c in (-8.50, -15.20):                            # le finestre della navata (stimate)
            f = [(u(c) + 0.55, 14.6), (u(c) + 0.55, 16.4)] + giro(u(c), 16.4, 0.55, 0.55, 8, 0.0, math.pi)[1:] + [(u(c) - 0.55, 14.6)]
            anello(CB, f, [(u(c) + 0.75, 14.4), (u(c) + 0.75, 16.45)] + giro(u(c), 16.45, 0.75, 0.75, 8, 0.0, math.pi)[1:] + [(u(c) - 0.75, 14.4)], [(0, -0.02), (0, 0.025), (1, 0.025), (1, -0.02)])
            prisma(BU, f, -0.05, 0.012)
        kit.frame[:] = prima


def transetto():
    zc = 18.80
    # corpo in croce, sagoma di OpenStreetMap
    for s in LAT:
        x0, x1 = tra(s, 5.0, TX)
        c = s * 9.05                                         # fronte verso la piazza, col nicchione
        v = [(c + 1.35, 12.92), (c + 1.35, 16.10)] + giro(c, 16.10, 1.35, 1.35, 14, 0.0, math.pi)[1:] + [(c - 1.35, 12.92)]
        solido(CP, [(x0, 6.0), (x1, 6.0), (x1, zc), (x0, zc)], [(v, DT - 0.60)], DT - 0.75, DT)
        prisma(CB, [(p, q) for p, q in v], DT - 0.70, DT - 0.585)
        w = [(c + 1.10, 12.95), (c + 1.10, 16.05)] + giro(c, 16.05, 1.10, 1.10, 14, 0.0, math.pi)[1:] + [(c - 1.10, 12.95)]
        gcr.aperto(NI, w, v, [(0, DT - 0.60), (0, DT - 0.25), (1, DT + 0.012), (1, DT - 0.5)])
        box(CP, x0, x1, -1.3, 6.0, DT - 0.75, DT)
        prima = fianco(s, TX)
        u = (lambda d: -d) if s > 0 else (lambda d: d)
        a, b = sorted((u(DT), u(DR)))
        f = [(u(-25.25) + 1.10, 13.25), (u(-25.25) + 1.10, 16.45)] + giro(u(-25.25), 16.45, 1.10, 1.10, 12, 0.0, math.pi)[1:] + [(u(-25.25) - 1.10, 13.25)]
        a1, b1 = sorted((u(DT - 0.75), u(DR + 0.75)))
        solido(CB, [(a1, 6.0), (b1, 6.0), (b1, zc), (a1, zc)], [(f, -0.55)], -0.75, 0.0)
        prisma(BU, [(x * 1.0, z) for x, z in f], -0.6, -0.535)
        box(CB, a1, b1, -1.3, 6.0, -0.75, 0.0)
        kit.frame[:] = prima
        # scarpa in basso allo spigolo e contrafforte di dietro
        v = [kit.P(s * x, z, d) for x, z, d in ((12.0, -1.3, DT - 2.4), (12.0, -1.3, DT + 0.75), (14.35, -1.3, DT + 0.75), (14.35, -1.3, DT - 2.4), (12.0, 5.35, DT - 2.4), (12.0, 5.35, DT + 0.01), (13.61, 5.35, DT + 0.01), (13.61, 5.35, DT - 2.4))]
        kit.add(CP, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        lastra(CP, lato([(12.6, -33.0), (12.6, -28.5), (15.30, -28.5), (15.30, -33.0)], s), -1.3, 18.5)
        for x in (6.2, 7.6, 10.6, 12.0, 13.2):               # mensoline sotto il parapetto
            box(CB, s * x - 0.09, s * x + 0.09, 17.50, 17.72, DT - 0.02, DT + 0.22)
        pl = lato([(5.0, DT), (TX, DT), (TX, DR), (5.0, DR)], s)
        corsa(CB, pl, [(0.0, 17.95), (0.05, 17.98), (0.05, 18.08), (0.0, 18.11)], -0.2)
        lastra(TF, lato([(5.0, DR + 0.4), (5.0, DT - 0.4), (TX - 0.4, DT - 0.4), (TX - 0.4, DR + 0.4)], s), 18.20, 18.42)
        box(CP, x0, x1, -1.3, zc, DR, DR + 0.75)
    lastra(CP, [(-5.15, DR), (-5.15, DT + 0.12), (5.15, DT + 0.12), (5.15, DR)], 17.8, 19.55)
    lastra(TF, [(-4.8, DR + 0.35), (-4.8, DT - 0.25), (4.8, DT - 0.25), (4.8, DR + 0.35)], 19.5, 19.62)
    # coro e corpo dietro il braccio destro (stimati nell'alzato)
    coro = [(3.7, -30.1), (4.1, -35.5), (3.4, -36.6), (-3.1, -37.4), (-5.8, -34.9), (-5.9, -30.3)]
    lastra(CP, coro, -1.3, 15.2)
    corsa(CB, coro[1:], [(0.0, 14.75), (0.06, 14.82), (0.10, 14.95), (0.10, 15.05), (0.0, 15.12)], -0.3)
    lastra(TF, [(x * 0.92, d + (0.4 if d < -33 else 0)) for x, d in coro], 15.15, 15.24)
    # campaniletto a vela
    x0, x1, d0, d1 = 6.85, 7.95, -30.95, -30.10
    box(CP, x0, x1, 18.0, 21.4, d0, d1)
    for a, b in ((x0, x0 + 0.27), (x1 - 0.27, x1)):
        box(CP, a, b, 21.4, 23.0, d0, d1)
    scultura.arco_muro(CP, (x0 + x1) / 2, 22.72, 0.28, x0, x1, 24.2, d0, d1, 8)
    box(CB, x0 - 0.08, x1 + 0.08, 23.95, 24.10, d0 - 0.08, d1 + 0.08)
    box(CP, x0 + 0.1, x1 - 0.1, 24.10, 24.45, d0 + 0.1, d1 - 0.1)
    tube(FE, (x0 + 0.2, 22.72, (d0 + d1) / 2), (x1 - 0.2, 22.72, (d0 + d1) / 2), 0.03, 0.03, 6)
    lathe(FE, (x0 + x1) / 2, (d0 + d1) / 2, 22.12, [(0.0, 0.225), (0.05, 0.205), (0.20, 0.155), (0.40, 0.135), (0.52, 0.10), (0.56, 0.03)], seg=10)


# ---- sagrato, rampa, marciapiede ---------------------------------------------------------------------------------------------------------
ORLO = [(-10.30, 0.05), (-10.30, 4.90), (-6.90, 7.80), (6.90, 7.80), (10.20, 4.60), (10.04, 2.15)]
ALZATE = ((0.0, -0.150), (0.33, -0.310), (0.66, -0.470))
XL, DL = 3.57, 7.93                                          # lampioncini
VIA = [(-18.4, -3.6), (-16.9, 5.0), (-15.3, 8.3), (-13.0, 9.8), (-9.0, 10.1), (0.0, 9.95), (5.0, 9.45), (10.0, 8.75), (12.2, 7.9), (13.6, 6.0), (14.9, 3.5), (16.5, 2.9), (22.4, 2.6)]
MURETTO = [(7.83, 2.20, 0.01), (10.42, 2.76, 0.06), (14.64, 0.42, -0.55)]


def striscia(mat, righe, giu):
    """lastra che passa per una griglia di punti (x, z, d), profonda giu."""
    n, m = len(righe[0]), len(righe)
    v = [kit.P(*p) for r in righe for p in r] + [kit.P(x, z - giu, d) for r in righe for x, z, d in r]
    k = n * m
    q = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]
    bordo = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    kit.add(mat, v, q + [[a + k for a in p[::-1]] for p in q] + [[a, b, b + k, a + k] for a, b in zip(bordo, bordo[1:] + bordo[:1])])


def orlo_via(x):
    return float(np.interp(x, [p[0] for p in VIA], [p[1] for p in VIA]))


def dietro_via(x):
    return -3.62 if x < -11.0 else -0.30 if x < 11.0 else -2.4


def zrampa(x):
    return float(np.interp(x, [10.0, 10.42, 14.64, 30.0], [-0.075, -0.075, zmar(14.64, 0.4) + 0.012, zmar(14.64, 0.4) + 0.012]))


def suolo(passo=1.0):
    xs = sorted({p[0] for p in VIA} | {-11.0, -10.99, 10.99, 11.0} | {float(x) for x in np.arange(-18.0, 22.3, passo)})
    R = lambda f: [[(x, zmar(x, f(x, t)), f(x, t)) for x in xs] for t in np.linspace(0, 1, max(3, round(5 / passo)))]
    striscia(MC, R(lambda x, t: dietro_via(x) + (orlo_via(x) - 0.26 - dietro_via(x)) * t), 0.8)
    o = scultura.scosta(VIA, -0.27)
    striscia(CR, [[(x, zmar(x, d) + 0.004, d) for x, d in o], [(x, zmar(x, d) + 0.004, d) for x, d in VIA]], 0.8)
    # pavimento rosato, appena in pendenza, e i gradini col bordo di graniglia
    righe = [[(-10.30, 0.05), (-6.9, -0.10), (0.0, -0.10), (6.9, -0.10), (10.12, -0.10)], [(-10.30, 2.6), (-6.9, 3.9), (0.0, 3.9), (6.9, 3.9), (10.05, 2.15)], [(-10.30, 4.90), (-6.9, 7.8), (0.0, 7.8), (6.9, 7.8), (10.20, 4.60)]]
    striscia(SG, [[(x, z, d) for x, d in r] for r, z in zip(righe, (-0.030, -0.090, -0.150))], 0.03)
    for k, z in ALZATE:
        corsa(GR, ORLO, [(k, -1.3), (k, z - 0.05)], k - 0.36)
        corsa(GT, ORLO, [(k + 0.025, z - 0.048), (k + 0.025, z + 0.003)], k - 0.34)
    # rampa e muretto
    xs = [10.0, 10.42, 11.02, 11.06, 12.0, 13.0, 14.0, 14.64]
    fuori = lambda x: float(np.interp(x, [p[0] for p in MURETTO], [p[1] for p in MURETTO])) - 0.02
    striscia(MC, [[(x, zrampa(x), a + (fuori(x) - a) * t) for x in xs for a in (0.0 if x < 11.05 else -0.95,)] for t in (0, 0.5, 1)], 1.0)
    pl = [(x, d) for x, d, z in MURETTO]
    q0, q1 = scultura.scosta(pl, 0.0), scultura.scosta(pl, 0.24)
    striscia(RM, [[(x, z, d) for (x, d), (_, _, z) in zip(q, MURETTO)] for q in (q0, q1)], 1.3)


def lampioncini():
    for s in LAT:
        x, d = s * XL, DL
        box(GR, x - 0.55, x + 0.55, -1.3, -0.165, d - 0.50, d + 0.52)
        box(GT, x - 0.57, x + 0.57, -0.170, -0.118, d - 0.52, d + 0.54)
        box(GT, x - 0.40, x + 0.40, -0.12, -0.035, d - 0.40, d + 0.40)
        box(GT, x - 0.29, x + 0.29, -0.04, 0.045, d - 0.29, d + 0.29)
        kit.lathe(FE, x, d, 0.04, [(0.0, 0.150), (0.22, 0.140), (0.25, 0.115), (0.30, 0.120), (0.34, 0.095), (0.60, 0.085), (0.86, 0.070), (0.88, 0.090), (0.95, 0.098), (1.02, 0.090), (1.05, 0.065), (1.16, 0.062), (1.18, 0.075), (1.21, 0.060), (2.40, 0.042),
                                   (2.42, 0.062), (2.46, 0.062), (2.48, 0.036), (2.82, 0.030), (2.84, 0.065), (2.88, 0.075), (2.90, 0.050)], seg=10)
        kit.ball(GL, x, 3.03, d, 0.115, 10)
        for q in LAT:
            g = lambda l: [(x + q * a, b) for a, b in curva(l, 4)]
            for l, w in (([(0.03, 2.47), (0.14, 2.38), (0.30, 2.40), (0.41, 2.52), (0.42, 2.64)], 0.024), ([(0.03, 2.80), (0.15, 2.88), (0.27, 2.80), (0.26, 2.66), (0.17, 2.62), (0.12, 2.69), (0.17, 2.74)], 0.020),
                         ([(0.03, 2.62), (0.20, 2.58), (0.36, 2.60)], 0.018), ([(0.41, 2.52), (0.33, 2.55), (0.28, 2.50), (0.33, 2.45)], 0.016)):
                scultura.nastro(FE, g(l), w, d - 0.011, d + 0.011)
            lathe(FE, x + q * 0.42, d, 2.62, [(0.0, 0.02), (0.02, 0.045), (0.06, 0.065), (0.07, 0.05)], seg=8)
            kit.ball(GL, x + q * 0.42, 2.79, d, 0.115, 10)


def lampioni():
    """i due pali verdi della strada, col braccio verso sinistra."""
    for x, d in ((-9.60, 8.30), (9.55, 8.25)):
        z = zmar(x, d)
        lathe(VE, x, d, z - 0.1, [(0.0, 0.105), (3.9, 0.095), (3.95, 0.080), (7.3, 0.068), (7.35, 0.055), (9.95, 0.048)], seg=10)
        tube(VE, (x + 0.02, z + 9.82, d), (x - 0.22, z + 10.0, d), 0.034, 0.030, 8)
        prisma(CR, [(x - 0.18, z + 9.93), (x - 0.16, z + 10.04), (x - 0.34, z + 10.16), (x - 0.62, z + 10.24), (x - 0.80, z + 10.22), (x - 0.78, z + 10.15), (x - 0.50, z + 10.06)], d - 0.12, d + 0.12)
        prisma(LT, [(x - 0.76, z + 10.13), (x - 0.50, z + 10.045), (x - 0.36, z + 10.05), (x - 0.50, z + 10.075), (x - 0.72, z + 10.15)], d - 0.09, d + 0.09)


# ---- cancello -----------------------------------------------------------------------------------------------------------------------------
PIL = ((11.00, 11.85, -0.62), (13.58, 14.73, -0.66), (17.80, 18.95, -0.76), (21.02, 22.17, -0.97))
CF, CR_ = -0.80, -1.92                                       # fronte e retro dei pilastri


def cinta(x0, x1, d0, d1):
    m = (x0 + x1) / 2
    return [(m, d1), (x0, d1), (x0, d0), (x1, d0), (x1, d1), (m, d1)]


def cancello():
    c = random.Random(8)
    for i, (x0, x1, zp) in enumerate(PIL):
        box(PG, x0 + 0.02, x1 - 0.02, -1.6, 3.46, CR_ + 0.02, CF - 0.05)
        pl = cinta(x0, x1, CF, CR_)
        corsa(PG, pl, [(0.10, -1.6), (0.10, 0.26), (0.075, 0.30), (0.085, 0.36), (0.055, 0.42), (0.02, 0.46), (0.0, 0.52)], -0.10)
        for u in np.arange(zp + 0.30, 0.2, 0.31):            # i blocchi dello zoccolo
            box(CP, x0 - 0.102, x1 + 0.102, u, u + 0.016, CR_ - 0.102, CF + 0.102)
        b = 0.20
        if i:
            anello(PG, rett(x0 + b + 0.03, x1 - b - 0.03, 0.64, 2.71), rett(x0, x1, 0.45, 3.00), [(0, CF - 0.06), (0, CF - 0.012), (0.35, CF - 0.012), (0.42, CF), (1, CF), (1, CF - 0.06)])
            for u in np.arange(0.66, 1.75, 0.27):             # la pietra mangiata in basso
                w = c.uniform(0.02, 0.07)
                box(PG, x0 + b + 0.05 + w, x1 - b - 0.05 - c.uniform(0.0, 0.08), u, u + 0.20, CF - 0.06, CF - 0.036)
        else:
            box(PG, x0, x1, 0.45, 3.0, CF - 0.06, CF)
        corsa(PG, pl, [(0.0, 2.95), (0.025, 2.97), (0.03, 3.02), (0.0, 3.05), (0.0, 3.24), (0.04, 3.27), (0.07, 3.33), (0.15, 3.39), (0.17, 3.41), (0.17, 3.46), (0.20, 3.49)], -0.10)
        corsa(CN, pl, [(0.195, 3.475), (0.222, 3.495), (0.218, 3.545), (0.02, 3.60)], -0.30)
        for a, b_ in ((0.06, 0.50), (0.52, 0.95)):           # i blocchi in cima
            h = c.uniform(3.76, 3.86)
            prisma(CP, [(x0 + (x1 - x0) * a, 3.5), (x0 + (x1 - x0) * b_, 3.5), (x0 + (x1 - x0) * b_ - 0.02, h), (x0 + (x1 - x0) * a + 0.02, h + 0.03)], CR_ + 0.15, CF - 0.14)
        for _ in range(9):                                   # erba
            x, d, h = c.uniform(x0 + 0.1, x1 - 0.1), c.uniform(CR_ + 0.2, CF - 0.2), c.uniform(0.07, 0.17)
            prisma(PT, [(x - 0.06, 3.80), (x + 0.06, 3.80), (x + c.uniform(-0.05, 0.05), 3.84 + h)], d - 0.02, d + 0.02)
    d = -1.33
    for (a, b, za), (a1, b1, zb) in ((PIL[0], PIL[1]), (PIL[2], PIL[3])):
        x0, x1 = b + 0.08, a1 - 0.08
        box(RM, x0, x1, -1.6, 0.42, d - 0.18, d + 0.18)
        box(MC, x0, x1, 0.415, 0.475, d - 0.20, d + 0.20)
        for z in (0.60, 1.45, 2.32):
            box(FE, x0 - 0.05, x1 + 0.05, z - 0.018, z + 0.018, d - 0.010, d + 0.010)
        n = max(2, round((x1 - x0) / 0.215))
        for k in range(2 * n - 1):
            x = x0 + (x1 - x0) * (k + 1) / (2 * n)
            alto = 2.60 if k % 2 == 0 else 1.62
            prisma(FE, [(x - 0.009, 0.46), (x + 0.009, 0.46), (x + 0.009, alto), (x - 0.009, alto)], d - 0.009, d + 0.009)
            prisma(FE, [(x - 0.009, alto - 0.01), (x + 0.009, alto - 0.01), (x + 0.028, alto + 0.05), (x, alto + 0.15), (x - 0.028, alto + 0.05)], d - 0.006, d + 0.006)
    # dietro: vialetto, prato, sedile di pietra
    G = lambda xs, ds, h: [[(x, _suolo(x, e) + GIU + h, e) for x in xs] for e in ds]
    striscia(MC, G([10.62, 12.5, 14.4, 18.0, 22.3], [-20.9, -14.0, -7.0, -2.3], 0.085), 0.5)
    striscia(PT, G([14.15, 18.0, 22.0], [-20.6, -14.0, -7.4], 0.125), 0.5)
    z = _suolo(12.6, -11.4) + GIU
    box(RM, 11.0, 13.3, z + 0.40, z + 0.50, -11.75, -11.25)
    for x in (11.35, 12.95):
        box(CP, x - 0.12, x + 0.12, z - 0.2, z + 0.41, -11.70, -11.30)


def targhe():
    box(LT, -2.36, -2.14, 3.00, 3.16, 0.0, 0.022)             # numero civico
    q = lambda x0, x1, z0, z1: box(BL, x0, x1, z0, z1, 0.018, 0.026)
    for z in (3.045, 3.078, 3.111):                          # 5
        q(-2.312, -2.264, z, z + 0.009)
    q(-2.312, -2.303, 3.078, 3.120), q(-2.273, -2.264, 3.045, 3.087)
    for z in (3.045, 3.111):                                 # 0
        q(-2.243, -2.195, z, z + 0.009)
    q(-2.243, -2.234, 3.045, 3.120), q(-2.204, -2.195, 3.045, 3.120)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        box(MU, -10.9, 10.9, -1.3, 12.0, -0.9, 0.02)
        box(CO, -1.35, 1.35, -1.3, 0.0, -0.1, 0.215)
        corsa(CO, due([p for p in M1 if not (2.6 < p[0] < 4.5)]), [(0.0, 11.4), (0.10, 11.8), (0.69, 12.18), (0.0, 12.33)], -0.3)
        for s in LAT:
            box(MU, *tra(s, 8.97, 11.05), -1.3, 12.2, FONDO_A, 0.19)
            box(MU, *tra(s, 9.38, 10.72), -1.3, 12.2, 0.0, 0.47)
            box(MU, *tra(s, 2.97, 4.09), -1.3, 0.96, -0.1, 0.88)
            lathe(FU, s * XC, DC, 0.9, [(0.0, 0.52), (9.2, 0.47)], seg=8)
            box(MU, *tra(s, 2.4, 4.7), 10.0, 12.2, -0.1, 0.9)
            box(MA, *tra(s, 9.02, 10.89), 12.0, 14.2, FONDO_A, 0.1)
            box(MA, *tra(s, 9.45, 10.60), 14.0, 15.35, -1.0, 0.25)
            prisma(FA, spec(s, [(4.6, 14.0)] + [(4.6, 19.0)] + RAC[::2] + [(8.8, 15.1), (8.8, 14.0)])[::-s], -0.78, -0.20)
            prisma(MA, spec(s, [(4.9, 21.6), (2.1, 23.9), (1.7, 21.6)]), -0.9, -0.1)
            box(CO, *tra(s, 1.31, 1.72), -0.1, 5.5, -0.1, 0.18)
            box(CO, *tra(s, 1.2, 2.05), 7.0, 7.7, -0.1, 0.45)
            box(CB, *tra(s, 9.90, XF), -1.3, 9.6 if s > 0 else 8.7, DT, FONDO_A)
            for d in (-5.2, -11.8):
                prisma(CP, spec(s, [(5.0, -1.0), (5.0, 17.3), (6.3, 14.9), (8.6, 11.5), (10.0, 10.3), (10.0, -1.0)])[::-s], d - 0.62, d)
            lastra(CP, lato([(12.6, -33.0), (12.6, -28.5), (15.30, -28.5), (15.30, -33.0)], s), -1.3, 18.5)
            x, d = s * XL, DL
            box(GR, x - 0.57, x + 0.57, -1.3, -0.12, d - 0.52, d + 0.54)
            box(FE, x - 0.12, x + 0.12, -0.1, 3.1, d - 0.12, d + 0.12)
        box(MA, -9.1, 9.1, 12.0, 14.1, -0.9, -0.10)
        box(MA, -4.8, 4.8, 14.0, 21.6, -0.95, -0.05)
        box(MA, -0.42, 0.42, 21.5, 23.8, -0.85, -0.1)
        box(CP, -5.15, 5.15, -1.3, 19.1, DT, -0.9)
        box(CP, -TX, TX, -1.3, 18.5, DR, DT)
        lastra(CP, [(3.7, -30.1), (4.1, -35.5), (3.4, -36.6), (-3.1, -37.4), (-5.8, -34.9), (-5.9, -30.3)], -1.3, 15.2)
        box(CP, 6.85, 7.95, 18.0, 24.2, -30.95, -30.10)
        for x, d in ((-9.60, 8.30), (9.55, 8.25)):
            box(VE, x - 0.09, x + 0.09, -0.9, 9.3, d - 0.09, d + 0.09)
        for x0, x1, zp in PIL:
            box(PG, x0 - 0.05, x1 + 0.05, -1.6, 3.7, CR_ - 0.05, CF + 0.05)
        for a, b in ((11.8, 13.7), (18.9, 21.1)):
            box(RM, a, b, -1.6, 2.6, -1.5, -1.15)
        suolo(3.0)
        G = lambda xs, ds, h: [[(x, _suolo(x, e) + GIU + h, e) for x in xs] for e in ds]
        striscia(MC, G([10.62, 14.4, 22.3], [-20.9, -10.0, -2.3], 0.10), 0.5)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------
def cavata(nome, seme, corsi, n=256):
    """pietra leccese mangiata dal sale: a ogni corso il suo tono, nidi d'ape fitti e scuri, giunti che restano in fuori più chiari."""
    rng = np.random.default_rng(seme)
    t = np.ones((n, n)) * (1 + 0.045 * soffio(rng, n, 14, 7) + 0.030 * soffio(rng, n, 4, 3))
    nidi = np.clip(soffio(rng, n, 1.5, 1.1) * 0.55 + soffio(rng, n, 9, 6) * 0.45 - 0.15, 0, 1.6)
    t -= 0.095 * nidi
    b = np.round(np.linspace(0, n, corsi + 1)).astype(int)
    for a, z in zip(b, b[1:]):
        t[a:z] *= 1 + rng.uniform(-0.055, 0.045)
        t[a] *= 1.05
        x = int(rng.integers(0, 30))
        while x < n:
            t[a:z, x] *= 1.04
            x += int(rng.integers(26, 52))
    c = np.array(kit.COLORS[nome]) * t[..., None] * (1 + 0.03 * soffio(rng, n, 20, 14)[..., None] * np.array((1.0, 0.0, -1.4)))
    return salva(nome, np.clip(c, 0, 1), FILE)


def conci_tenui(nome, seme, corsi, forte=0.034, n=256, largo=(24, 48), giunto=0.055, chiari=0.10):
    """conci di pietra leccese quasi tutti uguali: tinte vicine, giunti appena più scuri, aloni larghi e qualche concio più chiaro."""
    rng = np.random.default_rng(seme)
    b = np.round(np.concatenate([[0], np.cumsum(q := rng.uniform(0.88, 1.14, corsi)) / q.sum()]) * n).astype(int)
    t, tinta = np.ones((n, n)), np.zeros((n, n))
    for a, z in zip(b, b[1:]):
        x = x0 = int(rng.integers(0, 30))
        while x < n + x0 - 5:
            w = int(rng.integers(*largo))
            w = n + x0 - x if n + x0 - x - w < largo[0] - 2 else w
            ii = np.arange(x, x + w) % n
            t[np.ix_(np.arange(a, z), ii)] = 1 + rng.normal(0, forte) + (rng.uniform(0.05, 0.10) if rng.random() < chiari else 0)
            tinta[np.ix_(np.arange(a, z), ii)] = rng.normal(0, 0.007)
            t[a:z, ii[0]] *= 1 - giunto * rng.uniform(0.2, 1.0)
            x += w
        t[a, :] *= 1 - giunto * np.clip(0.55 + 0.35 * soffio(rng, n, 9, 1)[0], 0, 1)
    t = t * (1 + 0.030 * soffio(rng, n, 26, 20) + 0.022 * soffio(rng, n, 7, 6) + 0.014 * soffio(rng, n, 1.5, 1.2) + rng.uniform(-0.014, 0.014, (n, n)))
    tinta = tinta + 0.012 * soffio(rng, n, 22, 22)
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None] * (1 + tinta[..., None] * np.array((0.8, 0.0, -1.6))), 0, 1), FILE)


FERMI = (MU, MB, FU, MA, CO, FG, PP, CN, FO, FA, CB, CP, NI, PO, VT, VC, VV, VB, VR, GR, GT, SG, RM, MC, CR, PG, PT, TF, BU, GL, VE)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gbt.FILE = gsb.FILE = gim.FILE = gsd.FILE = FILE
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = figure.catalogo({})
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 1500})
            prec[0] = tot
    for f, a in ((muri, ()), (conci, ()), (basi, ()), (colonne, (D,)), (capitelli_bassi, (D,)), (trabeazioni, ()), (capitelli_alti, (D,)), (attico, (D,)), (frontone, ()), (porta, ()), (stipiti, (D,)), (tavola, (D,)), (cima_portale, (D,)),
                 (finestrone, (D,)), (cappelle, ()), (navata, ()), (transetto, ()), (suolo, ()), (lampioncini, ()), (lampioni, ()), (cancello, ()), (targhe, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((SE, DE, CQ))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 9, 1.0), (-2.2, 1.6, 1.7), (2.2, 1.6, 1.7), (0, 1.2, 1.7), (0, 0.6, 2.4), (-6, 5, 1.6), (6.4, 4, 1.6), (0, 5, 1.6), (12.6, 3, 1.0), (16.2, -1.3, 1.0), (16.2, -6, 1.0), (12.5, -4, 1.0), (19, -12, 1.0), (0, 14, 9), (8, 12, 14),
                                                 (-8, 12, 14), (0, 3, 7), (0, 4, 12), (2.4, 2, 6), (-2.4, 2, 6), (0, 2, 9.5), (0, 3, 17), (0, 2, 20), (18, 12, 24), (-18, 12, 24), (22, -20, 24), (-22, -20, 24), (0, -44, 22), (0, 16, 26), (7.8, -3, 14), (-7.8, -3, 14), (7.8, -9, 12),
                                                 (-7.8, -9, 12), (7.8, -15, 12), (-7.8, -15, 12), (12, 2, 5), (-13, 2, 5), (12, 1, 13), (-12, 1, 13), (6.5, 1.5, 11), (-6.5, 1.5, 11), (9, 0.9, 17), (-9, 0.9, 17), (0, 0.8, 23), (0, 0.5, 14.5), (4.2, 2.2, 9.4), (-4.2, 2.2, 9.4))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.7))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1601, {
        PO: r(0.16, 0.004), PR: r(0.14, 0.004), VC: r(0.06, 0.0), VV: r(0.06, 0.0), VB: r(0.06, 0.0), VR: r(0.06, 0.0), PM: r(0.08, 0.0), FE: r(0.12, 0.01), GL: r(0.02, 0.0), LT: r(0.04, 0.0), BL: r(0.05, 0.0), VE: r(0.08, 0.01),
        BU: r(0.06, 0.0), SE: r(0.08, 0.0), PT: r(0.22, 0.02), GT: r(0.13, 0.05), CH: r(0.035, 0.01), CR: ("conci", 128, 2, 2, 0.10, 0.80, 0.08), MC: ("conci", 128, 5, 5, 0.07, 0.82, 0.05), SG: ("conci", 128, 9, 9, 0.09, 0.80, 0.07)})
    chiaro, bruno, nero = (0.850, 0.745, 0.610), (0.590, 0.445, 0.310), (0.300, 0.270, 0.225)
    img[MU] = conci_tenui(MU, 41, 18)
    img[MA] = conci_tenui(MA, 42, 18, 0.042, chiari=0.14)
    img[CB] = conci_tenui(CB, 43, 18, 0.060, giunto=0.10)
    img[CP] = conci_tenui(CP, 44, 17, 0.095, largo=(18, 40), giunto=0.16)
    img[MB] = cavata(MB, 45, 14)
    img[PG] = cavata(PG, 46, 10)
    img[FU] = pietra(FU, 47, 0.026, ((chiaro, 0.30), (bruno, 0.12)), 0.0)
    img[CO] = pietra(CO, 48, 0.034, ((chiaro, 0.30), (bruno, 0.35), (nero, 0.12)), 0.004, lungo=2.0)
    img[CN] = pietra(CN, 49, 0.080, (((0.560, 0.500, 0.400), 0.60), ((0.235, 0.215, 0.175), 0.55)), 0.05)
    img[SF] = pietra(SF, 50, 0.022, ((chiaro, 0.30), (bruno, 0.16)), 0.0)
    img[CQ] = img[CO]
    img[DE] = pietra(DE, 61, 0.030, ((chiaro, 0.30), (bruno, 0.30)), 0.0)
    img[SX] = pietra(SX, 62, 0.040, (((0.500, 0.440, 0.355), 0.30), ((0.300, 0.262, 0.210), 0.30)), 0.0)
    img[SN] = pietra(SN, 58, 0.050, (((0.690, 0.610, 0.505), 0.35), ((0.360, 0.315, 0.255), 0.40)), 0.03)
    img[FG] = pietra(FG, 59, 0.035, (((0.740, 0.660, 0.560), 0.30), ((0.520, 0.450, 0.365), 0.25)), 0.004)
    img[PP] = pietra(PP, 60, 0.030, ((chiaro, 0.30), (bruno, 0.24)), 0.004)
    img[SB] = pietra(SB, 51, 0.030, (((0.650, 0.520, 0.385), 0.30), ((0.470, 0.350, 0.240), 0.25)), 0.0)
    img[FO] = pietra(FO, 52, 0.040, (((0.660, 0.530, 0.390), 0.40), ((0.430, 0.330, 0.230), 0.40)), 0.03)
    img[FA] = pietra(FA, 53, 0.050, (((0.770, 0.690, 0.580), 0.35), ((0.480, 0.420, 0.340), 0.45)), 0.03)
    img[NI] = pietra(NI, 54, 0.050, (((0.720, 0.590, 0.390), 0.40), ((0.430, 0.330, 0.220), 0.45)), 0.02)
    img[RM] = pietra(RM, 55, 0.035, (((0.830, 0.770, 0.690), 0.40), ((0.560, 0.480, 0.390), 0.35)), 0.02)
    img[TF] = pietra(TF, 56, 0.050, (((0.640, 0.600, 0.530), 0.40), ((0.360, 0.335, 0.290), 0.40)), 0.03)
    img[GR] = pietra(GR, 57, 0.040, (((0.590, 0.570, 0.545), 0.40), ((0.360, 0.345, 0.325), 0.35)), 0.03)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
