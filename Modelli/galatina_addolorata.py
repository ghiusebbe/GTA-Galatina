"""
Chiesa dell'Addolorata a Galatina, in Via Siciliani in fondo a Via Cavoti: facciata a due ordini di pietra leccese con due porte uguali, la nicchia con la
statua dell'Addolorata sul cartiglio del 1710, il finestrone tondo coi vetri a mosaico, i vasi sui pilastri e la croce luminosa in cima.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatina_addolorata.blend --python Modelli/galatina_addolorata.py [-- bozza]
    blender -b Modelli/galatina_addolorata.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto alte e una panoramica con le macchine ricostruite insieme, scala dalla mappa e dall'ortofoto
(Tools/sorgenti/galatina_addolorata/misure.json). Fonti e stime: LEGGIMI.md. Rilievi e statua stanno in galatina_addolorata_figure.py.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso la strada (0 = muro), z = 0 al marciapiede contro il muro;
GIU porta queste quote al terreno del gioco: la strada sta 20 cm sotto.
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

import galatina_addolorata_figure as figure  # noqa: E402
import galatina_battenti as gbt  # noqa: E402
import galatina_grazia as gzg  # noqa: E402
import galatina_san_biagio as gsb  # noqa: E402
import gallipoli_crocifisso as gcr  # noqa: E402
import gallipoli_immacolata as gim  # noqa: E402
import gallipoli_san_domenico as gsd  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra, scala  # noqa: E402
from galatina_grazia import due, fianco, giro, lato, snello, spec, striscia, tra  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_immacolata import lastra, parete, soffio  # noqa: E402
from gallipoli_san_domenico import dentelli, disco, tratti  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from kit import box, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, solido  # noqa: E402

ID = "galatina_addolorata"
N, FILE = "gad_", "galatina_ad_"
LAT = (-1, 1)

MU, MA, ML, FU, FR, CO, CQ, CN, NR, TR, SF, SB, SN, SX, FO, NI, ST, DE, SE, PP, PO, PR, SO, PM, V1, V2, V3, V4, LT, CH, FE, BL, MC, CR, GI, NE, IN, TG, BU, GL, SC, MB = (N + n for n in (
    "muro", "muro_alto", "muro_lati", "fusti", "fregio", "cornici", "cornici_fini", "cornici_nere", "conci_neri", "travertino", "rilievi", "incavi", "rilievi_scuri", "incavi_scuri", "fondi", "nicchia", "stucco",
    "dentelli", "segni", "portale", "porta", "riquadri", "soglia", "malta_vetri", "vetro_blu", "vetro_verde", "vetro_scuro", "vetro_viola", "bianco", "conci_chiari", "ferro", "azzurro", "marciapiede", "cordolo", "giallo", "nero",
    "intonaco", "tegole", "buio", "globo", "conci_grigi", "conci_bruni"))
kit.COLORS.update({
    MU: (0.748, 0.642, 0.528), MA: (0.765, 0.655, 0.550), ML: (0.664, 0.578, 0.482), FU: (0.722, 0.622, 0.515), FR: (0.712, 0.606, 0.482), CO: (0.692, 0.592, 0.480), CQ: (0.692, 0.592, 0.480), CN: (0.335, 0.310, 0.255),
    NR: (0.215, 0.195, 0.172), TR: (0.735, 0.660, 0.580), SF: (0.690, 0.572, 0.440), SB: (0.520, 0.405, 0.290), SN: (0.505, 0.440, 0.350), SX: (0.330, 0.285, 0.225), FO: (0.555, 0.440, 0.315), NI: (0.300, 0.225, 0.155),
    ST: (0.800, 0.755, 0.690), DE: (0.660, 0.545, 0.415), SE: (0.420, 0.335, 0.245), PP: (0.668, 0.565, 0.450), PO: (0.052, 0.080, 0.068), PR: (0.066, 0.100, 0.085), SO: (0.760, 0.745, 0.710), PM: (0.440, 0.375, 0.310),
    V1: (0.095, 0.150, 0.285), V2: (0.105, 0.265, 0.180), V3: (0.075, 0.080, 0.110), V4: (0.180, 0.085, 0.110), LT: (0.850, 0.850, 0.830), CH: (0.792, 0.690, 0.565), FE: (0.085, 0.085, 0.090), BL: (0.075, 0.095, 0.240),
    MC: (0.560, 0.535, 0.500), CR: (0.590, 0.570, 0.540), GI: (0.640, 0.505, 0.200), NE: (0.165, 0.160, 0.150), IN: (0.765, 0.680, 0.565), TG: (0.640, 0.400, 0.290), BU: (0.040, 0.036, 0.034), GL: (0.300, 0.300, 0.290), SC: (0.470, 0.415, 0.345), MB: (0.618, 0.528, 0.428)})
kit.TILE.update({MU: 5.0, MA: 5.0, ML: 5.0, FU: 5.0, FR: 2.4, CO: 2.4, CQ: 2.4, CN: 1.8, NR: 1.2, TR: 2.0, SF: 1.0, SB: 1.0, SN: 1.0, SX: 1.0, FO: 1.2, NI: 1.2, ST: 1.6, DE: 2.4, SE: 1.0, PP: 2.4, PO: 1.0, PR: 1.0, SO: 1.0,
                 PM: 1.0, V1: 1.0, V2: 1.0, V3: 1.0, V4: 1.0, LT: 1.0, CH: 1.0, FE: 1.0, BL: 1.0, MC: 2.4, CR: 1.6, GI: 1.6, NE: 1.6, IN: 5.0, TG: 3.0, BU: 1.0, GL: 1.0, SC: 1.6, MB: 1.6})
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


GIU = -(_suolo(0.0, 3.0) + 0.245)                           # la strada davanti sta 20 cm sotto il marciapiede


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto

# ---- misure (metà destra) --------------------------------------------------------------------------------------------------------------
LARGO = 4.87                                                # mezza facciata
L1, L2, L3 = (1.056, 1.813), (4.04, LARGO), 0.17            # lesene di sotto e quanto sporgono
M1 = [(0.0, 0.0), (1.056, 0.0), (1.056, L3), (1.813, L3), (1.813, 0.0), (4.04, 0.0), (4.04, L3), (LARGO, L3), (LARGO, -0.6)]
M2 = [(0.0, 0.0), (1.11, 0.0), (1.11, 0.178), (1.784, 0.178), (1.784, 0.05), (2.10, 0.05), (2.10, -0.95)]
PC, PV, PZ0, PZ1 = 2.885, 0.63, 0.26, 2.61                  # porte: asse, mezza luce, soglia, architrave
NR_, NZ0, NZI = 0.37, 4.97, 6.52                            # nicchia: mezza luce, piede, imposta
OZ, OX, OH = 9.36, 0.83, 0.79                               # finestrone: centro e mezzi assi
SOTTO = 8.87                                                # dove il cornicione copre il finestrone
RB = [(4.34, 11.86), (4.16, 11.72), (3.95, 11.66), (3.50, 11.69), (3.05, 11.83), (2.65, 12.07), (2.35, 12.40), (2.10, 12.80), (1.97, 13.20), (1.98, 13.52)]   # filo basso dei raccordi
VX_, VD = 4.47, -0.33                                       # asse dei vasi


def filo(o, n=4):
    """il filo dei raccordi portato in fuori di o."""
    p = curva(RB, n)
    out = []
    for i, (x, z) in enumerate(p):
        (xa, za), (xb, zb) = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]
        q = math.hypot(xb - xa, zb - za)
        out.append((x + o * (zb - za) / q, z - o * (xb - xa) / q))
    return out


def posa(mat, pezzo, *a, **k):
    """come scultura.posa; i rilievi grandi prendono lo scuro negli incavi."""
    if mat not in (SF, SN) or len(pezzo[1]) < 250:
        return scultura.posa(mat, pezzo, *a, **k)
    chiare, scure = gbt.ombre(pezzo, 0.88, 0.0)
    scultura.posa(mat, (pezzo[0], chiare), *a, **k)
    scultura.posa(SB if mat == SF else SX, (pezzo[0], scure), *a, **k)


def cornice(pl, prof, dietro=-0.25, tol=0.045, mat=None):
    """corsa ricca da vicino e lo stesso profilo con pochi punti da lontano."""
    corsa(CQ, pl, prof, dietro)
    g = snello(prof, tol)
    g, m = g + [(dietro, g[-1][1]), (dietro, g[0][1])], len(g)
    linee, n = [scultura.scosta(pl, o) for o, _ in g], len(g)
    v = [kit.P(linee[j][i][0], g[j][1], linee[j][i][1]) for i in range(len(pl)) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(pl) - 1) for j in range(n) if j != m]
    scultura._LONTANO.append((mat or CO, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]]))


def in_fila(mat, pezzo, pl, o, z, passo, largo, alto, prof, inc=0.0):
    for a, b in tratti(pl, o):
        with parete(a, b) as L:
            n = max(1, round(L / passo))
            m = scala(pezzo, largo * (L / n) / passo, alto, prof)
            for i in range(n):
                scultura.posa(mat, m, (i + 0.5) * L / n, z, 0.0, inc=inc)


def bordino(mat, pezzo, punti, passo, d, k=1.0, fuori=1):
    """foglioline tutte uguali lungo una spezzata (x, z), con la punta verso l'esterno."""
    for (xa, za), (xb, zb) in zip(punti, punti[1:]):
        L = math.hypot(xb - xa, zb - za)
        n, a = max(1, round(L / passo)), math.atan2(zb - za, xb - xa)
        for i in range(n):
            t = (i + 0.5) / n
            scultura.posa(mat, pezzo, xa + (xb - xa) * t, za + (zb - za) * t, d, k, giro=a + (0 if fuori > 0 else math.pi))


# ---- ordine di sotto ----------------------------------------------------------------------------------------------------------------------
def muri():
    arco = [(NR_, NZ0)] + giro(0.0, NZI, NR_, NR_, 16, 0.0, math.pi) + [(-NR_, NZ0)]
    solido(MU, [(-1.10, 4.40), (1.10, 4.40), (1.10, 8.86), (-1.10, 8.86)], [(arco, None)], -0.50, 0.0)
    box(MU, -1.10, 1.10, -1.2, 4.40, -0.50, 0.0)
    for s in LAT:
        c = s * PC
        solido(MU, [(p, z) for p, z in ((tra(s, 1.78, 4.06)[0], -1.2), (tra(s, 1.78, 4.06)[1], -1.2), (tra(s, 1.78, 4.06)[1], 8.86), (tra(s, 1.78, 4.06)[0], 8.86))],
               [([(c - PV, 0.0), (c + PV, 0.0), (c + PV, PZ1), (c - PV, PZ1)], None)], -0.50, 0.0)
        for x0, x1 in (L1, L2):
            box(FU, *tra(s, x0, x1), -1.2, 8.32, -0.05, L3)
            box(MU, *tra(s, x0, x1), 8.30, 8.86, -0.50, 0.0)
            box(MU, *tra(s, x0, x1), -1.2, 8.32, -0.50, -0.02)
    # fregio liscio, piu' giallo
    for s in LAT:
        box(FR, *tra(s, 1.80, 4.05), 7.74, 8.32, -0.05, 0.004)
        for x0, x1 in (L1, L2):
            box(FR, *tra(s, x0 - 0.003, x1 + 0.003), 7.74, 8.32, -0.05, L3 + 0.004)
    box(FR, -1.06, 1.06, 8.0, 8.32, -0.05, 0.004)


def zoccoli():
    box(TR, -0.98, 0.98, -1.2, 1.07, -0.05, 0.11)
    corsa(CQ, [(-1.06, 0.0), (1.06, 0.0)], [(0.115, 1.065), (0.120, 1.085), (0.095, 1.12), (0.060, 1.15), (0.035, 1.17), (0.0, 1.175)], -0.05)
    for s in LAT:
        for x0, x1, e in ((0.971, 1.873, 0.085), (3.955, LARGO + 0.02, 0.0)):
            box(TR, *tra(s, x0, x1), -1.2, 1.07, -0.05, 0.277)
        for (x0, x1), fine in ((L1, 0.0), (L2, None)):
            pl = lato([(x0, 0.0), (x0, L3), (x1, L3), (x1, 0.0 if fine is not None else -0.05)], s)
            corsa(CO, pl, [(0.080, 1.065), (0.100, 1.075), (0.112, 1.105), (0.100, 1.140), (0.070, 1.150), (0.060, 1.165), (0.066, 1.185), (0.078, 1.205), (0.070, 1.235), (0.045, 1.250), (0.030, 1.262), (0.0, 1.300)], -0.06)


def fasce():
    """capitelli lisci delle lesene, fascia che corre sul muro, cornicione nero di muschio."""
    for s in LAT:
        for x0, x1 in (L1, L2):
            pl = lato([(x0, 0.0), (x0, L3), (x1, L3), (x1, 0.0)], s)
            for z in (7.275, 7.395):
                corsa(DE, pl, [(0.0, z), (0.014, z + 0.005), (0.014, z + 0.022), (0.0, z + 0.027)], -0.02)
        pl = lato([(1.056, 0.0)] + M1[2:8] + [(LARGO, -0.05)], s)
        cornice(pl, [(0.0, 7.495), (0.030, 7.500), (0.030, 7.580), (0.045, 7.590), (0.065, 7.625), (0.110, 7.665), (0.138, 7.690), (0.150, 7.700), (0.150, 7.740), (0.0, 7.765)], -0.05, 0.03)
    pl = due(M1)
    cornice(pl, [(0.0, 8.270), (0.030, 8.285), (0.045, 8.330), (0.075, 8.375), (0.120, 8.430), (0.145, 8.475), (0.145, 8.505), (0.165, 8.515), (0.270, 8.530), (0.280, 8.540), (0.280, 8.560)], -0.10)
    corsa(CN, pl, [(0.262, 8.535), (0.292, 8.535), (0.295, 8.650), (0.312, 8.662), (0.325, 8.700), (0.345, 8.745), (0.350, 8.785), (0.330, 8.800), (0.0, 8.860), (-0.30, 8.865)], -0.40)


# ---- porte ---------------------------------------------------------------------------------------------------------------------------------
def battente(c):
    d = -0.27
    box(PO, c - PV, c + PV, 0.20, PZ1 + 0.02, d - 0.06, d)
    box(BU, c - PV - 0.05, c + PV + 0.05, 0.1, PZ1 + 0.1, -0.50, d - 0.05)
    file = ((0.36, 0.97), (1.01, 1.26), (1.30, 1.71), (1.75, 1.96), (2.00, 2.31), (2.35, 2.56))
    for s in LAT:
        for a, b in ((0.055, 0.300), (0.350, 0.595)):
            for z0, z1 in file:
                x0, x1 = tra(s, a, b)
                x0, x1, k = c + x0, c + x1, 0.045
                anello(PO, rett(x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02), rett(x0, x1, z0, z1), [(0, d), (0, d + 0.012), (1, d + 0.022), (1, d - 0.01)])
                v = [kit.P(x, z, e) for e, i in ((d - 0.006, 0.02), (d + 0.022, k)) for x, z in ((x0 + i, z0 + i), (x1 - i, z0 + i), (x1 - i, z1 - i), (x0 + i, z1 - i))]
                kit.add(PR, v, [[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j] for j in range(4)] + [[4, 5, 6, 7], [3, 2, 1, 0]])
    box(PO, c - 0.022, c + 0.022, 0.26, PZ1, d - 0.01, d + 0.030)
    disco(DE, c + 0.075, 1.22, 0.020, d, d + 0.050, 8)


def croce_bastoni(c, pezzi, d):
    for x0, z0, x1, z1, r0, r1 in pezzi:
        tube(SF, (c + x0, z0, d), (c + x1, z1, d), r0, r1, 6)


def porte(D):
    for s in LAT:
        c = s * PC
        battente(c)
        box(MU, c - PV - 0.03, c + PV + 0.03, -1.2, 0.215, -0.50, 0.03)
        box(SO, c - PV - 0.055, c + PV + 0.055, 0.21, 0.275, -0.32, 0.075)
        # stipite: fascia interna, campo incavato con le foglie, modanatura esterna
        f = lambda o: [(c + PV + o, -0.30), (c + PV + o, PZ1 + o), (c - PV - o, PZ1 + o), (c - PV - o, -0.30)]
        gcr.aperto(PP, f(0.0), f(0.37), [(0.0, -0.30), (0.0, 0.070), (0.030, 0.082), (0.190, 0.082), (0.225, 0.070), (0.245, 0.040), (0.275, 0.026), (0.860, 0.026), (0.875, 0.055), (0.895, 0.090), (0.935, 0.102), (0.985, 0.102), (1.0, 0.090), (1.0, -0.05)])
        for q in LAT:
            for z in (2.635, 1.695):
                posa(SF, D["mazzetto"], c + q * 0.835, z, 0.024, 1.0, q)
            posa(SF, D["giglio"], c + q * 0.835, 0.0, 0.024, 1.0, q)
            box(PP, c + q * 0.835 - 0.10, c + q * 0.835 + 0.10, -0.3, 0.40, 0.0, 0.070)
        posa(SF, D["alata"], c, 2.850, 0.045, 1.0)
        # listello, fregio coi simboli della Passione, dentelli, cornicione con le foglie
        pl = [(c - 1.0, 0.0), (c - 1.0, 0.090), (c + 1.0, 0.090), (c + 1.0, 0.0)]
        cornice(pl, [(0.0, 2.972), (0.020, 2.980), (0.038, 3.010), (0.075, 3.040), (0.110, 3.050), (0.110, 3.078), (0.0, 3.090)], -0.10, 0.03)
        box(FO, c - 1.0, c + 1.0, 3.07, 3.46, -0.05, 0.085)
        for k in range(4):
            if s < 0 or k in (0, 3):
                posa(SF, D["girale_"], c - 0.985 + 0.246 * (2 * k + 1) + 0.246, 3.222, 0.080, 1.36, 1, kz=1.36, giro=math.pi / 2)
        if s < 0:                                            # martello, tenaglia, chiodi
            croce_bastoni(c, ((-0.120, 3.13, 0.105, 3.33, 0.014, 0.012), (0.075, 3.355, 0.135, 3.295, 0.027, 0.027), (0.120, 3.13, 0.0, 3.24, 0.013, 0.013), (0.0, 3.24, -0.100, 3.335, 0.013, 0.020), (0.095, 3.115, -0.020, 3.24, 0.012, 0.013),
                              (-0.020, 3.24, -0.060, 3.345, 0.013, 0.018), (0.0, 3.10, 0.0, 3.20, 0.010, 0.013)), 0.100)
        else:                                                # la lancia e la canna con la spugna, incrociate sulla colonna
            croce_bastoni(c, ((-0.545, 3.120, 0.545, 3.290, 0.016, 0.014), (-0.500, 3.290, 0.545, 3.130, 0.014, 0.016), (-0.560, 3.292, -0.470, 3.288, 0.036, 0.026), (0.530, 3.288, 0.600, 3.302, 0.030, 0.006), (0.0, 3.100, 0.0, 3.345, 0.034, 0.028),
                              (-0.10, 3.150, 0.09, 3.265, 0.012, 0.012), (0.10, 3.150, -0.09, 3.265, 0.012, 0.012)), 0.102)
        cornice(pl, [(0.0, 3.352), (0.012, 3.360), (0.012, 3.372), (0.0, 3.375)], -0.05, 0.03)
        dentelli(DE, pl, 0.0, 3.372, 3.402, 0.040, 0.55, 0.028)
        corsa(CN, pl, [(0.030, 3.400), (0.045, 3.408), (0.045, 3.430), (0.060, 3.445), (0.085, 3.500), (0.130, 3.560), (0.150, 3.575), (0.195, 3.585), (0.200, 3.625), (0.215, 3.640), (0.215, 3.665), (0.150, 3.690), (-0.02, 3.720)], -0.10)
        in_fila(SN, D["gola"], pl, 0.045, 3.440, 0.095, 0.088, 0.135, 0.070, 0.45)


# ---- nicchia -------------------------------------------------------------------------------------------------------------------------------
def crosta(mat, dentro, fuori):
    """guscio chiuso fra due griglie uguali di punti (x, z, d): cosi' il verso delle facce viene giusto."""
    n, m = len(dentro[0]), len(dentro)
    v = [kit.P(*p) for g in (dentro, fuori) for r in g for p in r]
    q = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]
    bordo = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    k = n * m
    kit.add(mat, v, q + [[a + k for a in p[::-1]] for p in q] + [[a, b, b + k, a + k] for a, b in zip(bordo, bordo[1:] + bordo[:1])])


def nel_nicchio(c):
    """la nicchia e i triangoli attorno all'arco: coperti quasi del tutto da statua e riccioli, non si toccano."""
    return abs(c[0]) < 0.56 and 4.90 < c[2] + GIU < 7.20 and -0.52 < -5 - c[1] < 0.03


def nicchia(D):
    # guscio: mezzo cilindro e semicatino a raggi dietro la testa
    n, prof, m = 14, 0.44, 28
    G = [math.pi * i / n for i in range(n + 1)]
    crosta(NI, *([[(NR_ * k * math.cos(a), z, -prof * k * math.sin(a)) for a in G] for z in (NZ0 - 0.02, 5.6, NZI)] for k in (1.0, 1.08)))
    dentro = []
    for j in range(7):
        b = math.pi / 2 * 0.965 * j / 6
        k = [1 - (0.07 if i % 2 else 0.0) * math.sin(b * 2) ** 0.7 for i in range(m + 1)]
        dentro.append([(NR_ * math.cos(math.pi * i / m) * math.cos(b) * k[i], NZI + NR_ * math.sin(math.pi * i / m) * math.cos(b) * k[i], -prof * math.sin(b)) for i in range(m + 1)])
    crosta(NI, dentro, [[(x * 1.10, NZI + (z - NZI) * 1.10, d * 1.10) for x, z, d in r] for r in dentro])
    # cornice: bordo di foglie, fascia di girali, bordo di foglie, campo
    f = lambda o: [(o, 4.72), (o, 6.60 + o), (-o, 6.60 + o), (-o, 4.72)]
    gcr.aperto(CO, f(0.515), f(0.855), [(0.0, -0.02), (0.0, 0.085), (0.06, 0.100), (0.12, 0.085), (0.235, 0.080), (0.255, 0.050), (0.66, 0.050), (0.68, 0.082), (0.78, 0.090), (0.95, 0.075), (1.0, 0.060), (1.0, -0.02)])
    bordino(SF, D["fogliolina"], [(0.525, 4.76), (0.525, 7.125), (-0.525, 7.125), (-0.525, 4.76)], 0.050, 0.080, 1.05, -1)
    bordino(SF, D["fogliolina"], [(0.765, 4.76), (0.765, 7.365), (-0.765, 7.365), (-0.765, 4.76)], 0.060, 0.076, 1.30, -1)
    for s in LAT:
        for k in range(7):
            posa(SF, D["girale"], s * 0.670, 4.755 + 0.3585 * k, 0.045, 0.93, s, kz=0.996)
        posa(SF, D["girale"], s * 0.02, 7.270, 0.045, 0.93, 1, kz=1.58, giro=-s * math.pi / 2)
    arco = [(NR_, NZ0)] + giro(0.0, NZI, NR_, NR_, 16, 0.0, math.pi) + [(-NR_, NZ0)]
    solido(CO, [(-0.53, 4.96), (0.53, 4.96), (0.53, 7.14), (-0.53, 7.14)], [(arco, None)], -0.03, 0.022)
    g = lambda r: giro(0.0, NZI, r, r, 18, 0.0, math.pi)
    gcr.aperto(CQ, g(NR_), g(0.500), [(0.0, -0.10), (0.0, 0.055), (0.10, 0.075), (0.30, 0.062), (0.42, 0.070), (0.62, 0.092), (0.80, 0.105), (0.95, 0.100), (1.0, 0.080), (1.0, 0.0)])
    scultura._LONTANO.append((CO, *_fascia(g(NR_), g(0.500), 0.0, 0.085)))
    for s in LAT:                                            # pilastrini e capitellini
        box(CO, *tra(s, 0.385, 0.505), 5.14, NZI, 0.0, 0.070)
        box(CO, *tra(s, 0.372, 0.518), 4.96, 5.15, 0.0, 0.100)
        corsa(CQ, lato([(0.385, 0.0), (0.385, 0.070), (0.505, 0.070), (0.505, 0.0)], s), [(0.0, 6.420), (0.014, 6.430), (0.014, 6.450), (0.006, 6.460), (0.030, 6.500), (0.036, 6.505), (0.036, 6.530), (0.0, 6.540)], -0.03)
        posa(SF, D["pennacchio"], 0.0, 0.0, 0.026, 1.0, s)
    posa(SF, D["chiave_n"], 0.0, 0.0, 0.080, 1.0)
    # base e statua
    box(SF, -0.300, 0.270, 4.90, 5.190, -0.34, 0.070)
    scultura.posa(SF, D["base"], 0.0, 0.0, 0.070)
    for t, x0, x1, z in (("ET TVAM", -0.115, 0.115, 5.178), ("IPSIVS ANIMAM", -0.180, 0.155, 5.128), ("PERTRANSIBIT GLADIVS", -0.240, 0.200, 5.076)):
        kit.inscription(t, x0, x1, z, 0.034, 0.089, SE, 2)
    chiare, scure = gbt.ombre(D["addolorata"], 0.93, 0.0)
    scultura.posa(SF, (D["addolorata"][0], chiare), 0.0, 0.0, -0.060)
    scultura.posa(SB, (D["addolorata"][0], scure), 0.0, 0.0, -0.060)
    a, b = (0.118, 6.240, 0.085), (0.330, 6.625, 0.145)      # lo stiletto nel petto
    m = lambda t: tuple(p + (q - p) * t for p, q in zip(a, b))
    tube(FE, a, m(0.80), 0.0045, 0.0075, 5), tube(FE, m(0.80), b, 0.012, 0.011, 6)
    q = m(0.80)
    tube(FE, (q[0] - 0.040, q[1] + 0.020, q[2]), (q[0] + 0.040, q[1] - 0.020, q[2]), 0.008, 0.008, 5)
    # fregio e cornicetta in cima
    pl = [(-0.885, 0.0), (-0.885, 0.055), (0.885, 0.055), (0.885, 0.0)]
    box(CO, -0.885, 0.885, 7.44, 7.86, -0.02, 0.055)
    cornice(pl, [(0.0, 7.470), (0.020, 7.480), (0.040, 7.500), (0.045, 7.520), (0.045, 7.555), (0.0, 7.570)], -0.05, 0.03)
    for k in range(3):
        posa(SF, D["girale"], 0.84 - 0.56 * k, 7.680, 0.050, 1.35, 1, kz=1.555, giro=math.pi / 2)
    dentelli(DE, pl, 0.0, 7.785, 7.835, 0.055, 0.55, 0.045)
    cornice(pl, [(0.0, 7.830), (0.050, 7.835), (0.055, 7.850), (0.080, 7.870), (0.105, 7.880), (0.170, 7.885), (0.172, 7.920), (0.190, 7.935), (0.205, 7.960)], -0.05, 0.03)
    corsa(CN, pl, [(0.195, 7.940), (0.215, 7.955), (0.212, 7.985), (0.0, 8.045)], -0.055)


def _fascia(dentro, fuori, d0, d1):
    n = len(dentro)
    v = [kit.P(x, z, d) for l, d in ((dentro, d0), (dentro, d1), (fuori, d1), (fuori, d0)) for x, z in l]
    return v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(3) for i in range(n - 1)]


def mensola(D):
    fronte = [(-0.640, 0.0), (-0.640, 0.085), (-0.520, 0.095), (-0.515, 0.130)] + [(x, 0.195 - 0.060 * (x / 0.515) ** 2) for x in (-0.40, -0.20, 0.0, 0.20, 0.40)] + [(0.515, 0.130), (0.520, 0.095), (0.640, 0.085), (0.640, 0.0)]
    cornice(fronte, [(-0.045, 4.795), (-0.010, 4.803), (0.004, 4.823), (-0.004, 4.845), (-0.030, 4.860), (-0.035, 4.880), (0.0, 4.893), (0.012, 4.905), (0.012, 4.935), (-0.02, 4.945)], -0.30, 0.03)
    lastra(CO, [(x * 0.94, d - 0.02 if d > 0.05 else -0.42) for x, d in fronte], 4.84, 4.942)
    # la coppa: si stringe scendendo fino al peduccio
    righe = []
    for t in np.linspace(0, 1, 6):
        w, e, z = 0.215 + 0.365 * t ** 1.45, 0.140 + 0.045 * t ** 1.3, 4.59 + 0.235 * t
        righe.append([(x * w, z, max(0.0, e * (1 - abs(x) ** 2.6))) for x in (-1, -0.92, -0.72, -0.42, 0, 0.42, 0.72, 0.92, 1)])
    v, k = [kit.P(*p) for r in righe for p in r], 9
    kit.add(CO, v, [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(5) for i in range(8)])
    corsa(CQ, [(-0.205, 0.0), (-0.205, 0.105), (-0.10, 0.150), (0.10, 0.150), (0.205, 0.105), (0.205, 0.0)], [(0.0, 4.585), (0.018, 4.592), (0.010, 4.605), (0.022, 4.615), (0.022, 4.630), (0.0, 4.640)], -0.05)
    posa(SF, D["peduccio"], 0.0, 0.0, 0.0)
    posa(SF, D["ricciolo_m"], 0.0, 4.715, 0.165, 0.95, inc=0.22)
    for s in LAT:
        posa(SF, D["voluta_m"], 0.0, 0.0, 0.0, 1.0, s)
        posa(SF, D["foglia_m"], s * 0.340, 4.825, 0.150, 1.05, s, giro=s * -0.55, inc=0.25)
    posa(SF, D["cartiglio"], 0.0, 0.0, 0.0)
    righe = (("DOLORVM MATRI ORATORIVM", -0.250, 0.258, 4.277), ("HOC DEVOTIONIS ERE OPE OPERE", -0.268, 0.268, 4.232), ("ET LABORE AD DEIPARE SOLAMEN", -0.262, 0.268, 4.187), ("AD NATI GLORIAM CIVIVM FRA=", -0.250, 0.258, 4.143),
             ("TRVMQ PIETAS EREXIT", -0.198, 0.212, 4.102), ("ANNO DNI 1710", -0.150, 0.145, 4.061))
    for t, x0, x1, z in righe:
        kit.inscription(t, x0, x1, z, 0.029, 0.0915, SE, 2)


# ---- finestrone ----------------------------------------------------------------------------------------------------------------------------
def finestrone(D):
    d = -0.25
    disco(PM, 0.0, OZ, 0.80, d - 0.03, d, 28, 0.80)
    box(BU, -0.9, 0.9, 8.4, 10.3, -0.74, d - 0.025)
    r = random.Random(17)
    anelli = ((0.0, 0.0, 1), (0.105, 0.190, 7), (0.215, 0.290, 12), (0.312, 0.382, 18), (0.404, 0.474, 23), (0.496, 0.570, 27), (0.592, 0.665, 31), (0.687, 0.770, 34))
    disco(V1, 0.0, OZ, 0.080, d - 0.02, d + 0.006, 6)
    for j, (ra, rb, n) in enumerate(anelli[1:]):
        for i in range(n):
            largo = r.uniform(0.20, 0.30)
            a0, a1 = 2 * math.pi * (i + 0.5 - largo * 1.35) / n, 2 * math.pi * (i + 0.5 + largo * 1.35) / n
            m = (a0 + a1) / 2
            p = [(u * math.cos(a), OZ + u * math.sin(a)) for u, a in ((q + r.uniform(-0.009, 0.009), a) for q, a in ((ra, a0), (rb, a0), (rb, a1), (ra, a1)))]
            c = r.choice((V1, V1, V3)) if j < 2 else r.choice((V2, V2, V3)) if j in (2, 3) and abs(math.cos(m)) > 0.35 else r.choice((V3, V3, V1, V3, V4))
            kit.add(c, [kit.P(x, z, d + 0.006) for x, z in p], [[0, 1, 2, 3]])
    a0 = math.asin((SOTTO - OZ) / OH)
    g = lambda kx, kz, n=30: giro(0.0, OZ, kx, kz, n, a0, math.pi - a0)
    gcr.aperto(ST, g(OX - 0.07, OH - 0.03), g(OX, OH), [(0.0, d - 0.01), (0.55, -0.10), (1.0, 0.030), (1.0, -0.02)])
    f = [(x * (1 + 0.012 * math.sin(9 * i)), z + 0.012 * math.sin(7 * i)) for i, (x, z) in enumerate(g(OX + 0.200, OH + 0.210))]
    gcr.aperto(ST, g(OX, OH), f, [(0.0, -0.02), (0.0, 0.030), (0.12, 0.042), (0.80, 0.036), (1.0, 0.012), (1.0, -0.02)])
    for s in LAT:
        posa(ST, D["occhio"], 0.0, 0.0, 0.022, 1.0, s)
    posa(ST, D["occhio_c"], 0.0, 0.010, 0.030, 1.0)


# ---- ordine di sopra -----------------------------------------------------------------------------------------------------------------------
def sopra(D):
    a0 = math.asin((SOTTO - OZ) / OH)
    foro = [(x, max(z, SOTTO)) for x, z in giro(0.0, OZ, OX, OH, 26, a0, math.pi - a0)]
    solido(MA, [(-1.14, 8.80), (1.14, 8.80), (1.14, 14.70), (-1.14, 14.70)], [(foro, None)], -0.75, 0.0)
    b = filo(0.05)
    for s in LAT:
        prisma(ML, spec(s, [(1.12, 8.80), (LARGO - 0.02, 8.80), (LARGO - 0.02, 11.70), (4.0, 11.70)] + [p for p in b if p[0] < 4.0] + [(2.0, 13.6), (2.0, 14.70), (1.12, 14.70)]), -0.75, 0.0)
        # scalino in basso, dadi, basi
        corsa(SC, lato([(1.84, 0.0), (4.05, 0.0)], s), [(0.075, 8.80), (0.075, 9.555), (0.060, 9.600), (0.0, 9.650)], -0.05)
        box(FU, *tra(s, 1.0, 1.87), 8.80, 9.61, -0.05, 0.235)
        pl = lato([(1.11, 0.0), (1.11, 0.178), (1.784, 0.178), (1.784, 0.0)], s)
        corsa(CO, pl, [(0.080, 9.590), (0.095, 9.600), (0.108, 9.630), (0.095, 9.660), (0.065, 9.670), (0.055, 9.685), (0.072, 9.710), (0.050, 9.740), (0.028, 9.750), (0.0, 9.790)], -0.06)
        box(FU, *tra(s, 1.11, 1.784), 9.60, 14.69, -0.05, 0.178)
        box(ML, *tra(s, 1.77, 2.10), 9.60, 14.69, -0.70, 0.050)
        box(ML, *tra(s, 1.70, 2.10), 12.9, 14.69, -0.95, -0.02)
        corsa(DE, lato([(1.11, 0.0), (1.11, 0.178), (1.784, 0.178), (1.784, 0.05), (2.10, 0.05), (2.10, -0.95)], s), [(0.0, 13.930), (0.022, 13.942), (0.028, 13.965), (0.022, 13.988), (0.0, 14.0)], -0.05)
        # capitelli
        posa(SF, D["capitello"], s * 1.447, 13.995, 0.165, 1.0, s)
        posa(SF, D["mezzo_cap"], s * 1.795, 13.995, 0.035, 0.94, s, kz=1.0)
        prima = fianco(s, 2.10)
        posa(SF, D["mezzo_cap"], s * 0.32, 13.995, -0.010, 1.0, -s)
        posa(SF, D["mezzo_cap"], s * 0.44, 13.995, -0.012, 1.0, s)
        kit.frame[:] = prima
        chiocciola(SF, s * 1.955, 13.70, 0.095, 0.03, 0.095, s, 1.3, 0.34)
    trabeazione()


def trabeazione():
    pl = due(M2)
    interno = [(-2.10, -0.95)] + pl[1:-1] + [(2.10, -0.95)]
    lastra(MA, interno, 14.66, 14.99)
    lastra(FR, [(x, d + 0.004) for x, d in interno], 14.98, 15.60)
    lastra(CO, interno, 15.58, 16.06)
    cornice(pl, [(0.0, 14.670), (0.022, 14.680), (0.022, 14.768), (0.038, 14.775), (0.038, 14.866), (0.054, 14.873), (0.054, 14.925), (0.070, 14.935), (0.095, 14.962), (0.095, 14.985), (0.0, 15.000)], -0.05, 0.03)
    cornice(pl, [(0.0, 15.520), (0.025, 15.535), (0.035, 15.565), (0.060, 15.600), (0.105, 15.640), (0.130, 15.680), (0.130, 15.695), (0.150, 15.705), (0.245, 15.715), (0.250, 15.730), (0.250, 15.780)], -0.05)
    corsa(CN, pl, [(0.232, 15.745), (0.262, 15.745), (0.264, 15.835), (0.285, 15.848), (0.292, 15.890), (0.320, 15.940), (0.370, 15.985), (0.392, 16.000), (0.396, 16.045), (0.0, 16.130)], -0.40)
    box(CN, -2.0, 2.0, 16.0, 16.13, -0.95, 0.0)


def raccordi(D):
    pr = [(0.0, -0.75), (0.0, 0.045), (0.12, 0.070), (0.24, 0.055), (0.30, 0.040), (0.72, 0.040), (0.78, 0.060), (0.90, 0.075), (1.0, 0.055), (1.0, -0.75)]
    b, a, m = filo(0.0), filo(0.27), filo(0.140, 4)
    for s in LAT:
        gcr.aperto(ML, spec(s, b), spec(s, a), pr)
        gcr.aperto(CN, spec(s, filo(0.262)), spec(s, filo(0.300)), [(0.0, -0.80), (0.0, 0.080), (1.0, 0.070), (1.0, -0.80)])
        lun = [0.0]
        for p, q in zip(m, m[1:]):
            lun.append(lun[-1] + math.dist(p, q))
        n = round((lun[-1] - 0.45) / 0.150)
        for i in range(n):
            u = 0.42 + (i + 0.5) * (lun[-1] - 0.45) / n
            x, z = (float(np.interp(u, lun, [p[k] for p in m])) for k in (0, 1))
            x1, z1 = (float(np.interp(u + 0.03, lun, [p[k] for p in m])) for k in (0, 1))
            scultura.posa(SN, D["maglia"], s * x, z, 0.034, 1.0, -s, giro=(math.atan2(z1 - z, x - x1)) * -s)
        # ricciolo in alto con la foglia che pende
        c, z, r = s * 2.44, 13.63, 0.235
        disco(ML, c, z, r * 0.94, -0.42, 0.030, 18)
        chiocciola(SN, c, z, r, 0.02, 0.095, -s, 1.6, 0.36)
        scultura.nastro(CN, spec(s, giro(2.44, 13.63, r + 0.015, r + 0.015, 12, -0.25, math.pi + 0.15)), 0.040, -0.44, 0.050)
        posa(SN, D["pendula"], c + s * 0.075, z - 0.06, 0.02, 1.05, s)
        # ricciolo grande sul pilastro
        c, z, r = s * 4.555, 11.840, 0.330
        chiocciola(SF, c, z, r, 0.15, 0.235, s, 1.75, 0.34)
        disco(SF, c, z, 0.075, 0.15, 0.225, 10)


def pilastri(D):
    """i due pilastri coi vasi, ai capi della facciata."""
    for s in LAT:
        box(ML, *tra(s, 4.03, LARGO), 8.80, 12.30, -0.75, 0.165)
        box(ML, *tra(s, 3.99, LARGO + 0.02), 8.80, 9.68, -0.75, 0.205)
        pl = lato([(4.03, 0.0), (4.03, 0.165), (LARGO, 0.165), (LARGO, -0.75), (4.03, -0.75)], s)
        corsa(CO, pl, [(0.045, 9.670), (0.055, 9.690), (0.045, 9.725), (0.020, 9.740), (0.0, 9.780)], -0.05)
        anello(FU, rett(*tra(s, 4.165, 4.735), 9.98, 10.96), rett(*tra(s, 4.075, 4.825), 9.88, 11.06), [(0, 0.16), (0, 0.170), (0.5, 0.182), (0.85, 0.182), (1, 0.166), (1, 0.15)])
        cornice(pl, [(0.0, 11.080), (0.018, 11.090), (0.030, 11.125), (0.060, 11.160), (0.085, 11.170), (0.085, 11.215)], -0.05, 0.03, ML)
        corsa(CN, pl, [(0.075, 11.200), (0.105, 11.210), (0.108, 11.270), (0.0, 11.315)], -0.05)
        cornice(pl, [(0.0, 12.130), (0.018, 12.140), (0.030, 12.180), (0.070, 12.225), (0.085, 12.235), (0.085, 12.270)], -0.05, 0.03, ML)
        corsa(CN, pl, [(0.075, 12.255), (0.110, 12.265), (0.115, 12.350), (0.0, 12.390)], -0.10)
        lastra(CN, scultura.scosta(pl, 0.0), 12.25, 12.392)
        prima = kit.frame[:]
        kit.frame[:] = [prima[0] + prima[2] * s * VX_ + prima[4] * VD, prima[1] + prima[3] * s * VX_ + prima[5] * VD] + list(prima[2:])
        posa(SN, D["vaso"], 0.0, 12.385, 0.0, 1.03, s)
        kit.frame[:] = prima


def cima():
    d0, d1 = -0.72, 0.03
    prisma(SC, [(-1.95, 16.05), (1.95, 16.05), (1.60, 16.36), (-1.60, 16.36)], d0, 0.0)
    for s in LAT:                                            # le due volute sdraiate
        prisma(FU, spec(s, [(2.26, 16.10), (2.20, 16.42), (2.02, 16.80), (1.86, 17.02), (1.66, 17.12), (1.48, 17.06), (1.40, 16.86), (1.30, 16.62), (1.05, 16.40), (0.95, 16.10)]), d0, d1 - 0.05)
        dorso = curva([(2.27, 16.42), (2.13, 16.72), (1.98, 16.98), (1.82, 17.14), (1.64, 17.19), (1.44, 17.15), (1.26, 17.13), (1.12, 17.09), (1.04, 17.02), (1.06, 16.95)], 4)
        g = [0.20 - 0.09 * max(0.0, i / (len(dorso) - 1) - 0.55) / 0.45 for i in range(len(dorso))]
        scultura.nastro(CN, spec(s, dorso), g if s > 0 else g[::-1], d0 - 0.04, d1 + 0.045)
        giu = [(x, z - 0.035) for x, z in dorso[3:-4]]
        for e in (d0 - 0.01, d1 + 0.015):                    # il cordone di foglie sul dorso
            scultura.cordone(SN, [(s * x, z, e) for x, z in giu], 0.105, 0.42, 6)
        chiocciola(SN, s * 2.17, 16.44, 0.200, d1 - 0.06, d1 + 0.055, s, 1.5, 0.36)
        disco(ML, s * 2.17, 16.44, 0.180, d0, d1 - 0.02, 14)
        chiocciola(SN, s * 1.62, 16.74, 0.170, d1 - 0.07, d1 - 0.005, -s, 1.4, 0.36)
        box(ML, *tra(s, 1.98, 2.34), 16.05, 16.36, d0, d1 - 0.04)
    # piedistallo coi fianchi svasati e croce luminosa
    p = curva([(1.10, 16.34), (0.78, 16.46), (0.56, 16.66), (0.41, 16.90), (0.335, 17.20)], 3)
    prisma(SC, p + [(-x, z) for x, z in p[::-1]], -0.68, 0.02)
    pl = [(0.0, -0.68), (-0.325, -0.68), (-0.325, 0.02), (0.325, 0.02), (0.325, -0.68), (0.0, -0.68)]
    corsa(ML, pl, [(0.0, 17.170), (0.025, 17.185), (0.040, 17.235), (0.075, 17.290), (0.090, 17.300), (0.090, 17.350)], -0.12)
    corsa(CN, pl, [(0.080, 17.335), (0.115, 17.345), (0.118, 17.415), (0.0, 17.465)], -0.20)
    box(CN, -0.33, 0.33, 17.3, 17.463, -0.68, 0.02)
    c, d = -0.02, -0.25
    box(FE, c - 0.13, c + 0.13, 17.44, 17.50, d - 0.13, d + 0.13)
    for x0, x1, z0, z1 in ((c - 0.075, c + 0.075, 17.46, 19.25), (c - 0.43, c + 0.43, 18.695, 18.845)):
        box(FE, x0, x1, z0, z1, d - 0.058, d + 0.058)
        box(LT, x0 + 0.018, x1 - 0.018, z0 + 0.018, z1 - 0.018, d - 0.064, d + 0.064)
    for x, z, a in ((c, 19.25, 0.0), (c - 0.43, 18.77, math.pi / 2), (c + 0.43, 18.77, -math.pi / 2)):   # gli archetti alle punte
        q = [(0.065 * math.cos(t), 0.075 * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
        scultura.nastro(FE, [(x + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a)) for u, v in q], 0.012, d - 0.012, d + 0.012)


def conci():
    """i conci anneriti accanto alle lesene alte, la fascia scura sopra il cornicione e qualche concio rifatto, letti sulle foto."""
    c = random.Random(5)
    b = filo(0.0)
    limite = lambda x: float(np.interp(x, [p[0] for p in b[::-1]], [p[1] for p in b[::-1]])) if x > 1.97 else 13.0
    for s, x0, x1, forte in ((-1, 2.10, 3.80, 1.0), (1, 2.10, 3.80, 0.30)):
        z, k = 9.66, 0
        while z < 12.4:
            x = x0 + (0.0 if k % 2 else -0.17)
            while x < x1:
                w = c.uniform(0.30, 0.58)
                a, e = max(x, x0), min(x + w, x1 + 0.1)
                m = (a + e) / 2
                p = forte * (1.18 - 0.62 * max(0.0, (m - 2.55) / 0.8) - 0.80 * max(0.0, (10.05 - z) / 0.6) - 0.50 * max(0.0, (z - 11.4) / 0.6)) - 0.42 * c.random() + 0.10
                if z + 0.27 < min(limite(a), limite(e)) - 0.03 and e - a > 0.12 and p > 0.18:
                    box(NR if p > 0.72 else CN if p > 0.60 else SC, *tra(s, a, e), z, z + 0.268, -0.02, 0.008 if p > 0.60 else 0.006)
                x += w
            z, k = z + 0.268, k + 1
    for k in range(4):                                       # i corsi bruni in basso, fra le due porte
        x = -1.056 + (0.0 if k % 2 else -0.2)
        while x < 1.05:
            w = c.uniform(0.34, 0.60)
            a, e = max(x, -1.056), min(x + w, 1.056)
            if e - a > 0.12 and c.random() < (0.45, 0.85, 1.0, 0.60)[k] - 0.25 * (a > 0.35):
                box(SC if c.random() < 0.16 else MB, a, e, 1.30 + 0.27 * k, 1.57 + 0.27 * k, -0.02, 0.006)
            x += w
    for x, z, w, h, d in ((-3.30, 6.15, 0.55, 0.26, 0.0), (2.60, 4.90, 0.52, 0.27, 0.0), (0.45, 2.30, 0.55, 0.26, 0.0)):
        box(CH, x - w / 2, x + w / 2, z - h / 2, z + h / 2, d - 0.02, d + 0.006)


# ---- navata, strada, arredi ----------------------------------------------------------------------------------------------------------------
NX, DR, GR_, COLMO = 4.72, -16.95, 11.70, 13.05             # muro della navata, retro, gronda, colmo


def navata():
    for s in LAT:
        box(IN, *tra(s, NX - 0.45, NX), -1.3, GR_, DR, -0.50)
    box(IN, -NX, NX, -1.3, GR_, DR, DR + 0.45)
    prisma(IN, [(-NX, GR_ - 0.02), (NX, GR_ - 0.02), (0.0, COLMO - 0.05)], DR, DR + 0.45)
    p = [(-NX - 0.14, GR_ - 0.03), (0.0, COLMO), (NX + 0.14, GR_ - 0.03)]
    v = [kit.P(x, z + h, d) for d in (DR - 0.12, -0.74) for h in (0.0, 0.11) for x, z in p]
    kit.add(TG, v, [[0, 3, 4, 1], [1, 4, 5, 2], [6, 7, 10, 9], [7, 8, 11, 10], [3, 9, 10, 4], [4, 10, 11, 5], [0, 1, 7, 6], [1, 2, 8, 7], [0, 6, 9, 3], [2, 5, 11, 8]])
    tube(IN, (0.0, COLMO + 0.10, DR - 0.12), (0.0, COLMO + 0.10, -0.74), 0.10, 0.10, 6)
    for s in LAT:
        prima = fianco(s, NX)
        g = lambda a, b: (min(-s * a, -s * b), max(-s * a, -s * b))
        box(CO, *g(-0.6, DR), GR_ - 0.16, GR_ - 0.02, -0.05, 0.10)
        if s < 0:                                            # la finestrella ad arco sopra la casa bianca
            x0, x1 = g(-3.02, -2.18)
            c = (x0 + x1) / 2
            arco = lambda r: [(c + 0.40 + r, 9.50 - r)] + giro(c, 9.72, 0.40 + r, 0.40 + r, 12, 0.0, math.pi) + [(c - 0.40 - r, 9.50 - r)]
            anello(CO, arco(0.0), arco(0.13), [(0, -0.05), (0, 0.03), (1, 0.03), (1, -0.05)])
            prisma(BU, arco(0.01), -0.05, 0.012)
            for x in (c - 0.13, c + 0.13):
                box(FE, x - 0.012, x + 0.012, 9.5, 10.08, 0.005, 0.030)
        kit.frame[:] = prima


def zm(x, d):
    return 0.05 - 0.094 * d


def suolo():
    xs = [-4.98, -2.5, 0.0, 2.5, 4.98]
    striscia(MC, [[(x, zm(x, d), d) for x in xs] for d in (-0.05, 0.36, 0.72)], 0.9)
    x, k = -4.98, 0
    while x < 4.97:                                          # cordolo giallo e nero
        w = min(4.98, x + (1.05 if k % 2 else 0.95))
        striscia(GI if k % 2 else NE, [[(a, zm(a, d) + h, d) for a in (x, w)] for d, h in ((0.72, 0.004), (0.845, 0.004), (0.870, -0.022))], 0.9)
        x, k = w, k + 1


def lanterne():
    for s in LAT:
        x, z, d = s * 4.41, 4.28, L3
        gira = lambda l: [(d + a, z + b) for a, b in curva(l, 4)]
        prisma(FE, [(x - 0.030, z - 0.24), (x + 0.030, z - 0.24), (x + 0.045, z), (x + 0.030, z + 0.22), (x, z + 0.27), (x - 0.030, z + 0.22), (x - 0.045, z)], d - 0.01, d + 0.022)
        for q in LAT:
            chiocciola(FE, x + q * 0.055, z + 0.125, 0.052, d, d + 0.020, q, 1.2, 0.28)
            chiocciola(FE, x + q * 0.055, z - 0.125, 0.052, d, d + 0.020, q, 1.2, 0.28)
        for l, r in (([(0.0, -0.05), (0.18, -0.17), (0.42, -0.20), (0.66, -0.12), (0.80, 0.02)], 0.014), ([(0.0, 0.08), (0.12, 0.02), (0.24, -0.06), (0.32, -0.16)], 0.010), ([(0.42, -0.19), (0.50, -0.07), (0.60, -0.05), (0.62, -0.11)], 0.009)):
            p = gira(l)
            for (a, h), (b, k) in zip(p, p[1:]):
                tube(FE, (x, h, a), (x, k, b), r, r, 5)
        e = d + 0.80
        kit.lathe(FE, x, e, z - 0.01, [(0.0, 0.030), (0.03, 0.060), (0.07, 0.075), (0.09, 0.050)], seg=8)
        kit.lathe(GL, x, e, z + 0.06, [(0.0, 0.080), (0.05, 0.150), (0.13, 0.190), (0.23, 0.195), (0.31, 0.160)], seg=8)
        for k in range(8):
            a = 2 * math.pi * k / 8
            pr = [(0.0, 0.082), (0.05, 0.153), (0.13, 0.194), (0.23, 0.199), (0.31, 0.164)]
            for (h0, r0), (h1, r1) in zip(pr, pr[1:]):
                tube(FE, (x + r0 * math.cos(a), z + 0.06 + h0, e + r0 * math.sin(a)), (x + r1 * math.cos(a), z + 0.06 + h1, e + r1 * math.sin(a)), 0.006, 0.006, 3)
        kit.lathe(FE, x, e, z + 0.36, [(0.0, 0.180), (0.02, 0.175), (0.06, 0.120), (0.09, 0.060), (0.11, 0.030), (0.15, 0.036), (0.18, 0.010)], seg=8)


def minuti():
    """numeri civici e cavi."""
    for x, d, t in ((-4.37, L3, "99"), (1.55, L3, "97")):
        box(BL, x - 0.098, x + 0.098, 2.923, 3.057, d - 0.01, d + 0.010)
        box(LT, x - 0.084, x + 0.084, 2.937, 3.043, d - 0.01, d + 0.012)
        kit.inscription(t, x - 0.050, x + 0.050, 2.990, 0.078, d + 0.0145, BL, 2)
    c = [(-4.87, 3.74, 0.19), (-4.02, 3.72, 0.19), (-3.98, 3.735, 0.02), (-1.86, 3.74, 0.02), (-1.83, 3.72, 0.19), (-1.04, 3.60, 0.19), (-1.01, 3.575, 0.02), (0.0, 3.535, 0.02), (1.01, 3.575, 0.02), (1.04, 3.60, 0.19), (1.83, 3.72, 0.19), (1.86, 3.74, 0.02), (3.98, 3.735, 0.02), (4.02, 3.72, 0.19), (4.87, 3.74, 0.19)]
    for z in (0.0, 0.028):
        for (xa, za, da), (xb, zb, db) in zip(c, c[1:]):
            tube(NE, (xa, za + z, da), (xb, zb + z, db), 0.0065, 0.0065, 4)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        box(MU, -LARGO, LARGO, -1.2, 8.8, -0.7, 0.0)
        box(TR, -0.98, 0.98, -1.2, 1.1, -0.1, 0.11)
        corsa(CO, due(M1), [(0.0, 8.25), (0.34, 8.6), (0.34, 8.79), (0.0, 8.86)], -0.4)
        box(MA, -4.0, 4.0, 8.8, 11.65, -0.75, 0.0)
        box(CO, -0.86, 0.86, 4.6, 8.0, -0.1, 0.12)
        box(TG, -NX, NX, -1.3, GR_, DR, -0.5)
        prisma(TG, [(-NX - 0.1, GR_), (NX + 0.1, GR_), (0.0, COLMO + 0.1)], DR - 0.1, -0.7)
        box(MA, -2.10, 2.10, 11.6, 15.6, -0.95, 0.05)
        corsa(CO, due(M2), [(0.0, 15.5), (0.39, 15.95), (0.39, 16.05), (0.0, 16.13)], -0.4)
        box(MA, -2.0, 2.0, 15.5, 16.13, -0.95, 0.0)
        prisma(MA, [(-0.78, 16.1), (0.78, 16.1), (0.42, 17.46), (-0.42, 17.46)], -0.7, 0.05)
        box(FE, -0.1, 0.06, 17.4, 19.25, -0.31, -0.19)
        for s in LAT:
            for (x0, x1) in (L1, L2):
                box(FU, *tra(s, x0, x1), -1.2, 8.6, -0.1, L3)
                box(TR, *tra(s, x0 - 0.085, x1 + 0.03), -1.2, 1.15, -0.1, 0.277)
            box(CO, s * PC - 1.0, s * PC + 1.0, 2.62, 3.6, -0.1, 0.12)
            box(CO, s * PC - 1.2, s * PC + 1.2, 3.45, 3.7, -0.1, 0.29)
            box(ML, *tra(s, 4.0, LARGO), 8.8, 12.39, -0.75, 0.2)
            kit.lathe(SN, s * VX_, VD, 12.38, [(0.0, 0.25), (0.6, 0.42), (1.8, 0.20)], seg=8)
            prisma(ML, spec(s, [(4.05, 11.5)] + [p for p in filo(0.29, 1)][2:] + [(1.98, 11.5)]), -0.75, 0.05)
            prisma(ML, spec(s, [(2.32, 16.1), (1.7, 17.28), (1.0, 17.15), (0.95, 16.1)]), -0.75, 0.06)
        striscia(MC, [[(x, zm(x, d), d) for x in (-4.98, 4.98)] for d in (-0.05, 0.86)], 0.9)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------
def travertino(nome, seme, n=256):
    """lastre di travertino a vena verticale: righe strette piu' scure, giunti ogni mezzo quadro."""
    rng = np.random.default_rng(seme)
    t = 1 + 0.030 * soffio(rng, n, 1.6, 40) + 0.022 * soffio(rng, n, 5, 60) + 0.018 * soffio(rng, n, 20, 20)
    vene = np.clip(soffio(rng, n, 0.9, 9) - 1.15, 0, 1.5)
    t -= 0.13 * vene
    lx = n // 3
    for k in range(3):
        t[:, k * lx:(k + 1) * lx] *= 1 + rng.uniform(-0.035, 0.035)
        t[:, k * lx] *= 0.86
    c = np.array(kit.COLORS[nome]) * t[..., None] * (1 + 0.10 * vene[..., None] * np.array((0.4, -0.1, -0.8)))
    return salva(nome, np.clip(c, 0, 1), FILE)


FERMI = (SC, MB, MU, MA, ML, FU, FR, CO, CN, NR, TR, ST, PP, PO, PM, V1, V2, V3, V4, LT, MC, GI, NE, IN, TG, BU, FO, NI)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gzg.FILE = gbt.FILE = gsb.FILE = gim.FILE = gsd.FILE = FILE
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
    for f, a in ((muri, ()), (zoccoli, ()), (fasce, ()), (porte, (D,)), (nicchia, (D,)), (mensola, (D,)), (finestrone, (D,)), (sopra, (D,)), (raccordi, (D,)), (pilastri, (D,)), (cima, ()), (conci, ()), (navata, ()), (suolo, ()), (lanterne, ()),
                 (minuti, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((SE, DE, CQ))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 9, 1.0), (-2.9, 1.6, 1.5), (2.9, 1.6, 1.5), (0, 3, 1.6), (-4.5, 3, 1.6), (4.5, 3, 1.6), (0, 0.55, 6.7), (0.25, 0.5, 6.45), (-0.25, 0.5, 6.45), (0.28, 0.5, 5.6), (-0.28, 0.5, 5.6), (0, 6, 1.6), (0, 1.5, 5.8), (0.6, 1.2, 6.2), (-0.6, 1.2, 6.2), (0, 1.0, 4.0), (0, 2, 9.6), (0, 3, 12), (3, 2, 12), (-3, 2, 12), (-9, 6, 1.6), (9, 7, 1.6), (-9, 9, 14),
                                                 (9, 9, 14), (0, 4, 16), (0, 8, 20), (-5.6, -3, 9.6), (-8, -6, 14), (8, -6, 14), (0, -8, 18), (0, -24, 14), (-6, -24, 8), (6, -24, 8), (-3.2, -1.6, 14.5), (3.2, -1.6, 14.5), (0, -3, 17), (-12, 14, 1.6), (12, 14, 1.6))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.3, tieni=nel_nicchio))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1710, {
        PO: r(0.12, 0.004), PR: r(0.10, 0.004), V1: r(0.10, 0.0), V2: r(0.10, 0.0), V3: r(0.10, 0.0), V4: r(0.10, 0.0), PM: r(0.08, 0.01), FE: r(0.12, 0.01), LT: r(0.03, 0.0), BL: r(0.05, 0.0), BU: r(0.06, 0.0), SE: r(0.08, 0.0), CH: r(0.030, 0.0),
        GL: r(0.08, 0.0), SO: r(0.05, 0.01), GI: r(0.12, 0.05), NE: r(0.12, 0.04), CR: r(0.08, 0.03), MC: ("conci", 128, 4, 4, 0.08, 0.80, 0.08), TG: ("conci", 128, 14, 8, 0.16, 0.72, 0.05)})
    chiaro, bruno, nero = (0.830, 0.725, 0.590), (0.580, 0.440, 0.300), (0.300, 0.270, 0.215)
    img[MU] = gzg.conci_tenui(MU, 41, 18, 0.021, chiari=0.05)
    img[MA] = gzg.conci_tenui(MA, 42, 18, 0.022, chiari=0.06)
    img[ML] = gzg.conci_tenui(ML, 43, 18, 0.052, giunto=0.12)
    img[FU] = gzg.conci_tenui(FU, 44, 16, 0.021, largo=(36, 60), chiari=0.04)
    img[TR] = travertino(TR, 45)
    img[FR] = pietra(FR, 46, 0.034, ((chiaro, 0.25), ((0.640, 0.480, 0.270), 0.30), (nero, 0.08)), 0.004, lungo=2.0)
    img[CO] = pietra(CO, 48, 0.034, ((chiaro, 0.25), (bruno, 0.32), (nero, 0.16)), 0.004, lungo=2.0)
    img[CQ] = img[CO]
    img[CN] = pietra(CN, 49, 0.085, (((0.520, 0.465, 0.365), 0.50), ((0.185, 0.180, 0.135), 0.60), ((0.265, 0.290, 0.150), 0.25)), 0.05)
    img[NR] = pietra(NR, 47, 0.090, (((0.400, 0.360, 0.305), 0.45), ((0.130, 0.120, 0.110), 0.50)), 0.05)
    img[SC] = pietra(SC, 57, 0.070, (((0.620, 0.540, 0.440), 0.45), ((0.250, 0.230, 0.190), 0.50)), 0.03)
    img[MB] = pietra(MB, 59, 0.045, (((0.700, 0.605, 0.500), 0.40), ((0.470, 0.390, 0.300), 0.40)), 0.02)
    img[SF] = pietra(SF, 50, 0.026, ((chiaro, 0.25), (bruno, 0.22)), 0.0)
    img[SB] = pietra(SB, 51, 0.032, (((0.600, 0.470, 0.340), 0.30), ((0.380, 0.285, 0.195), 0.30)), 0.0)
    img[DE] = pietra(DE, 61, 0.030, ((chiaro, 0.25), (bruno, 0.32)), 0.0)
    img[SX] = pietra(SX, 62, 0.040, (((0.430, 0.375, 0.295), 0.30), ((0.225, 0.200, 0.155), 0.35)), 0.0)
    img[SN] = pietra(SN, 58, 0.050, (((0.640, 0.560, 0.450), 0.35), ((0.310, 0.280, 0.220), 0.45)), 0.03)
    img[PP] = pietra(PP, 60, 0.034, ((chiaro, 0.25), ((0.540, 0.430, 0.310), 0.35)), 0.02)
    img[FO] = pietra(FO, 52, 0.040, (((0.650, 0.520, 0.380), 0.35), ((0.420, 0.320, 0.215), 0.40)), 0.02)
    img[NI] = pietra(NI, 54, 0.060, (((0.420, 0.330, 0.235), 0.40), ((0.175, 0.140, 0.105), 0.50)), 0.02)
    img[ST] = pietra(ST, 55, 0.024, (((0.870, 0.840, 0.790), 0.40), ((0.680, 0.590, 0.480), 0.22)), 0.01)
    img[IN] = pietra(IN, 56, 0.024, (((0.840, 0.775, 0.680), 0.40), ((0.640, 0.540, 0.420), 0.30)), 0.004, n=256)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
