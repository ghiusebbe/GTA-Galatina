"""
Palazzo Marchesale Castriota di Melpignano (1636) in via Roma: la facciata lunga 50 metri con le finestre a timpano, il portale con le due colonne e il
balcone, il cornicione con l'iscrizione latina e il frontone; l'ala vecchia con la guardiola e il muro fino alla torre tonda; dietro, le logge sul
giardino e il cortile con la balaustra, un metro più basso della strada: ci si arriva dal portone, scendendo per l'androne.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/melpignano_palazzo_marchesale.blend --python Modelli/melpignano_palazzo_marchesale.py [-- bozza]
    blender -b Modelli/melpignano_palazzo_marchesale.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto con le macchine ricostruite, la pianta di OpenStreetMap, l'ortofoto e la Carta Tecnica (Tools/sorgenti/melpignano_palazzo_marchesale/).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = asse del portone, positivo a destra di chi guarda, cioè a ovest), d verso la strada (0 = filo della facciata),
z dalla strada. Sul giardino si lavora con retro(): x positivo a est (a destra di chi guarda dal giardino), d verso il giardino da -16,3.
"""
import math
import os
import sys
from contextlib import contextmanager

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corigliano_torre_orologio import LAT, lathe_piano, nebbia, prisma_lato  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, dente, fila, giro  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from otranto_torre_orologio import cornice  # noqa: E402
from scultura import chiocciola, corsa, curva, nastro, posa, punte, scolpisci, solido  # noqa: E402

ID = "melpignano_palazzo_marchesale"
N, FILE = "mpm_", "melpignano_pm_"
MU, MG, MV, MT, CO, CG, SC, SP, LT, IN, BU, LE, LP, TE, VT, FE, RU, CX, CY, TR, CH, BA, PR, GH, CR, PT, MN = (N + n for n in (
    "facciata", "giardino", "vecchio", "torre", "cornici", "cornici_giardino", "scultura", "sporco", "lettere", "volta", "buio", "legno", "pannelli", "telaio", "vetro", "ferro", "ruggine",
    "coppi_x", "coppi_y", "terrazza", "chianche", "balaustra", "prato", "ghiaia", "corrosa", "patina", "annerito"))
kit.COLORS.update({
    MU: (0.868, 0.815, 0.722), MG: (0.880, 0.802, 0.655), MV: (0.740, 0.675, 0.560), MT: (0.745, 0.680, 0.560), CO: (0.856, 0.800, 0.702), CG: (0.872, 0.800, 0.665), SC: (0.845, 0.788, 0.690), SP: (0.690, 0.650, 0.560),
    LT: (0.440, 0.395, 0.330), IN: (0.850, 0.775, 0.640), BU: (0.060, 0.050, 0.045), LE: (0.155, 0.105, 0.085), LP: (0.205, 0.140, 0.110), TE: (0.215, 0.120, 0.095), VT: (0.165, 0.205, 0.265), FE: (0.135, 0.125, 0.125), RU: (0.420, 0.235, 0.150),
    CX: (0.735, 0.505, 0.345), CY: (0.735, 0.505, 0.345), TR: (0.690, 0.655, 0.590), CH: (0.735, 0.690, 0.585), BA: (0.835, 0.760, 0.625), PR: (0.400, 0.430, 0.230), GH: (0.760, 0.690, 0.575), CR: (0.815, 0.755, 0.655), PT: (0.705, 0.620, 0.495), MN: (0.615, 0.580, 0.485)})
kit.TILE.update({MU: 5.2, MG: 4.6, MV: 5.0, MT: 4.4, CO: 2.0, CG: 2.0, SC: 1.4, SP: 1.6, LT: 1.0, IN: 3.6, BU: 1.0, LE: 1.0, LP: 1.0, TE: 1.0, VT: 1.8, FE: 1.0, RU: 1.0, CX: 2.0, CY: 2.0, TR: 3.0, CH: 3.6, BA: 1.8, PR: 3.0, GH: 2.6, CR: 2.6, PT: 1.6, MN: 4.6})

YF = -3.0                                                  # filo della facciata: il punto del luogo sta tre metri dentro
XE, XO, DR, DA = -25.9, 24.1, -14.1, -16.3                 # spigoli a est e a ovest, muro sul giardino, avancorpo sul giardino
ZC = -1.00                                                 # cortile
FIN = [(-19.95, 1), (-13.2, 0), (-6.93, 1), (-3.02, 0), (3.02, 0), (6.93, 1), (13.2, 0), (21.25, 1)]     # finestre del piano nobile: 1 = timpano ad arco


@contextmanager
def piano(x0, y0, ux, uy):
    prima = kit.frame[:]
    kit.frame[:] = [x0, y0, ux, uy, uy, -ux]
    yield
    kit.frame[:] = prima


def retro(d=DA):
    return piano(0.0, YF - d, -1.0, 0.0)                   # x positivo a est


def est(x):
    return piano(x, YF, 0.0, -1.0)                         # faccia che guarda a est: ascissa = d


def ovest(x):
    return piano(x, YF, 0.0, 1.0)                          # faccia che guarda a ovest: ascissa = -d


def arc(c, w, zi, zc, n=12):
    """arco (anche ribassato) da destra a sinistra, estremi compresi."""
    return [(c + w * math.cos(math.pi * k / n), zi + (zc - zi) * math.sin(math.pi * k / n)) for k in range(n + 1)]


def vano(c, w, z0, zi, zc, n=12):
    return [(c - w, z0), (c + w, z0)] + arc(c, w, zi, zc, n)


def mensola(mat, x0, x1, base, prof):
    """cornice breve attaccata al muro, coi risvolti ai due capi."""
    corsa(mat, [(x0, -0.03), (x0, base), (x1, base), (x1, -0.03)], prof, -0.12)


def ovulo(mat, z0, z1, d0, d1, pieno=0.80):
    """ovolo: largo in alto, a punta in basso, gonfio in mezzo."""
    def f(x, p):
        w, h = p * pieno / 2, z1 - z0
        v = [(x - w, z1, d0), (x - w, z0 + 0.45 * h, d0), (x, z0, d0), (x + w, z0 + 0.45 * h, d0), (x + w, z1, d0), (x, z0 + 0.62 * h, d1)]
        kit.add(mat, [kit.P(*q) for q in v], [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [4, 3, 2, 1, 0]])
    return f


def obliquo(mat, z0, z1, sp):
    """ovolo su una fascia che si apre in fuori verso l'alto di sp."""
    def f(x, p):
        w, h = p * 0.40, z1 - z0
        v = [(x - w, z1, sp), (x - w, z0 + 0.45 * h, 0.45 * sp), (x, z0, 0.0), (x + w, z0 + 0.45 * h, 0.45 * sp), (x + w, z1, sp), (x, z0 + 0.45 * h, 0.45 * sp + 0.045)]
        kit.add(mat, [kit.P(*q) for q in v], [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [4, 3, 2, 1, 0]])
    return f


def fila_ovoli(mat, x0, x1, z0, z1, d0, d1, passo):
    fila([(x0, 0.0), (x1, 0.0)], 0.0, passo, ovulo(mat, z0, z1, d0, d1))


def in_giro(D, mat, pts, passo, d, k):
    """ovoli lungo una linea del prospetto (falde e archi dei timpani), appesi sotto."""
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        ln = math.hypot(xb - xa, zb - za)
        n = max(1, round(ln / passo))
        for i in range(n):
            t = (i + 0.5) / n
            posa(mat, D["ovulo"], xa + (xb - xa) * t, za + (zb - za) * t, d, k, giro=math.atan2(zb - za, xb - xa))


# ---- sculture --------------------------------------------------------------------------------------------------------------------------------
def catalogo():
    v = [(-0.40, 0.0, 0.0), (-0.40, -0.55, 0.0), (0.0, -1.0, 0.0), (0.40, -0.55, 0.0), (0.40, 0.0, 0.0), (0.0, -0.38, 0.55)]
    D = {"ovulo": (v, [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [4, 3, 2, 1, 0]])}
    # rosetta e festone delle finestre
    q = [("u", (0, 0, 0.055), (0.030, 0.030, 0.030))]
    for k in range(8):
        a = math.pi * k / 4
        q.append(("u", (0.062 * math.cos(a), 0.062 * math.sin(a), 0.028), (0.034, 0.034, 0.024)))
    D["rosetta"] = scolpisci("mpm_rosetta", q, 0.008, 260, 1)
    q = []
    for s in LAT:
        for t in np.linspace(-1, 1, 9):
            r = 0.040 - 0.016 * abs(t)
            q.append(("u", (s * 0.20 + 0.155 * t, 0.055 - 0.085 * (1 - t * t), 0.030), (0.034, r, 0.032)))
        q += [("c", (s * 0.37, 0.06, 0.02), (s * 0.385, -0.05, 0.02), 0.018, 0.008)]
    q += [("u", (0, 0.05, 0.03), (0.030, 0.030, 0.026)), ("c", (0, 0.03, 0.02), (0.0, -0.07, 0.02), 0.018, 0.010)]
    D["festone"] = scolpisci("mpm_festone", q, 0.010, 620, 1)
    # stemma dei Castriota-de Luca sopra il balcone: leone rampante con la banda, cartoccio di foglie, corona, due putti (foto c9)
    q = [("u", (0, 0, 0.0), (0.225, 0.255, 0.050))]
    q += [("c", (0.02, -0.08, 0.05), (0.0, 0.06, 0.06), 0.045, 0.050), ("u", (0.035, 0.125, 0.065), (0.040, 0.045, 0.035)), ("c", (0.05, 0.13, 0.07), (0.075, 0.115, 0.075), 0.018, 0.012), ("c", (-0.01, 0.07, 0.06), (-0.075, 0.09, 0.06), 0.016, 0.012),
          ("c", (0.0, -0.08, 0.05), (-0.055, -0.15, 0.055), 0.024, 0.016), ("c", (0.03, -0.09, 0.05), (0.055, -0.16, 0.055), 0.024, 0.016), ("c", (0.04, -0.09, 0.05), (0.095, 0.0, 0.05), 0.014, 0.012), ("c", (0.095, 0.0, 0.05), (0.085, 0.07, 0.05), 0.012, 0.018),
          ("c", (-0.11, 0.05, 0.085), (0.10, -0.075, 0.085), 0.024, 0.024)]
    for s in LAT:                                          # cartoccio
        for a0, a1, r in ((-1.45, -0.75, 0.255), (-0.75, 0.0, 0.262), (0.0, 0.75, 0.262), (0.75, 1.40, 0.258)):
            q.append(("c", (s * r * math.cos(a0), 1.08 * r * math.sin(a0), 0.045), (s * r * math.cos(a1), 1.08 * r * math.sin(a1), 0.055), 0.024, 0.024))
        for x, z, r, g in ((0.265, 0.175, 0.052, 1), (0.290, 0.06, 0.044, -1), (0.255, -0.245, 0.060, 1), (0.155, -0.055, 0.032, -1), (0.085, 0.300, 0.038, 1), (0.215, 0.270, 0.050, -1), (0.290, -0.13, 0.038, 1)):
            for k in range(6):
                t0, t1, r0, r1 = 1.0 * k, 1.0 * (k + 1), r * (1 - 0.13 * k), r * (1 - 0.13 * (k + 1))
                q.append(("c", (s * (x + g * r0 * math.cos(t0)), z + r0 * math.sin(t0), 0.050), (s * (x + g * r1 * math.cos(t1)), z + r1 * math.sin(t1), 0.062), 0.017, 0.015))
    q += [("c", (0, -0.31, 0.03), (0, -0.20, 0.05), 0.050, 0.040), ("u", (0, -0.24, 0.085), (0.024, 0.036, 0.014))]
    D["stemma"] = scolpisci("mpm_stemma", q, 0.0088, 4200, 1)
    q = []
    for k in range(15):                                    # corona: cerchio sporgente, foglie, archetti
        t = math.pi * k / 14
        x, d = 0.275 * math.cos(t), 0.02 + 0.235 * math.sin(t)
        if k < 14:
            u = math.pi * (k + 1) / 14
            for z, r in ((0.0, 0.024), (0.045, 0.021), (0.175, 0.014)):
                g = 1 + z * 0.55
                q.append(("c", (0.275 * g * math.cos(t), z, 0.02 + 0.235 * g * math.sin(t)), (0.275 * g * math.cos(u), z, 0.02 + 0.235 * g * math.sin(u)), r, r))
        g = 1.10
        if k % 2 == 0:
            q += [("c", (x * 1.03, 0.05, d * 1.03), (x * g, 0.20, d * g), 0.017, 0.022), ("u", (x * g * 1.02, 0.225, d * g * 1.02), (0.036, 0.034, 0.028))]
        else:
            q.append(("u", (x * 1.05, 0.10, d * 1.05), (0.016, 0.024, 0.016)))
    D["corona"] = scolpisci("mpm_corona", q, 0.0088, 2600, 1)
    q = [("u", (0, 0.305, 0.045), (0.042, 0.048, 0.044)), ("u", (0, 0.325, 0.030), (0.048, 0.040, 0.044)), ("c", (0, 0.245, 0.035), (0.005, 0.12, 0.045), 0.046, 0.052), ("c", (0.035, 0.225, 0.04), (0.10, 0.245, 0.06), 0.022, 0.017),
         ("c", (0.10, 0.245, 0.06), (0.165, 0.315, 0.075), 0.017, 0.014), ("c", (-0.035, 0.225, 0.04), (-0.02, 0.14, 0.095), 0.022, 0.016), ("c", (0.02, 0.10, 0.05), (0.085, 0.095, 0.10), 0.036, 0.029), ("c", (0.085, 0.095, 0.10), (0.09, -0.01, 0.095), 0.028, 0.018),
         ("c", (-0.015, 0.09, 0.05), (-0.01, -0.03, 0.075), 0.036, 0.022), ("c", (-0.01, -0.03, 0.075), (-0.02, -0.075, 0.08), 0.022, 0.020)]
    D["putto"] = scolpisci("mpm_putto", q, 0.0085, 900, 1)
    # stemma piccolo del cancello e della porta di sopra: scudo fra due riccioli
    q = [("u", (0, 0, 0.04), (0.155, 0.200, 0.055)), ("c", (0, 0.20, 0.04), (0, 0.26, 0.045), 0.055, 0.040)]
    for s in LAT:
        q += [("c", (s * 0.15, 0.14, 0.04), (s * 0.20, 0.02, 0.045), 0.032, 0.028), ("c", (s * 0.20, 0.02, 0.045), (s * 0.13, -0.17, 0.04), 0.028, 0.034), ("u", (s * 0.16, 0.19, 0.045), (0.048, 0.048, 0.035)), ("u", (s * 0.17, -0.19, 0.045), (0.05, 0.045, 0.035)), ("u", (s * 0.045, 0.30, 0.045), (0.03, 0.035, 0.03))]
    D["scudo"] = scolpisci("mpm_scudo", q, 0.014, 900, 1)
    return D


# ---- facciata --------------------------------------------------------------------------------------------------------------------------------
W, Z0, Z1 = 0.55, 5.72, 7.85                               # vano delle finestre del piano nobile
ATT = [-20.3, -13.6, -7.0, 13.0, 21.3]                     # finestrelle cieche dell'attico
TERRA = [-20.3, -13.5, -6.9, 7.0, 13.1]                    # finestre a terra
PW, PI_, PC = 1.10, 2.86, 3.96                             # portone


def muro_facciata():
    b = [(XE, -0.6), (-PW, -0.6)] + arc(0.0, PW, PI_, PC, 20)[::-1] + [(PW, -0.6), (XO, -0.6), (XO, 13.0), (XE, 13.0)]
    f = [(rett(c - W, c + W, Z0, Z1), -0.16) for c, _ in FIN]
    f += [(rett(-0.77, 0.77, 5.30, 8.27), -0.25)]
    f += [(rett(c - 0.65, c + 0.65, 10.45, 11.65), -0.14) for c in ATT]
    f += [(rett(c - 0.55, c + 0.55, 2.42, 3.45), -0.22) for c in TERRA]
    f += [(vano(20.6, 1.2, -0.3, 2.24, 3.44, 14), -0.50)]
    solido(MU, b, f, -0.90, 0.0)


def finestra(D, c, ad_arco):
    box(VT, c - W - 0.01, c + W + 0.01, Z0 - 0.02, Z1 + 0.02, -0.17, -0.13)
    for a, b, p, q in ((-W, -W + 0.075, Z0, Z1), (W - 0.075, W, Z0, Z1), (-0.055, 0.055, Z0, Z1), (-W, W, Z0, Z0 + 0.08), (-W, W, Z1 - 0.08, Z1), (-W, W, 6.40, 6.445), (-W, W, 7.105, 7.15)):
        box(TE, c + a, c + b, p, q, -0.14, -0.085)
    # davanzale con gli ovoli
    mensola(CO, c - 0.86, c + 0.86, 0.0, [(0.0, 5.40), (0.045, 5.42), (0.045, 5.455), (0.075, 5.47), (0.105, 5.575), (0.155, 5.585), (0.155, 5.62), (0.20, 5.65), (0.215, 5.705), (0.0, 5.72)])
    fila_ovoli(CO, c - 0.92, c + 0.92, 5.462, 5.572, 0.07, 0.135, 0.088)
    # mostra: fascia, listello di fuori, fila di perle lungo il vano, orecchie in cima
    U = lambda e, z: [(c - W - e, Z0), (c - W - e, z), (c + W + e, z), (c + W + e, Z0)]
    cornice(CO, U(0.0, Z1), U(0.255, 8.05), -0.02, 0.050)
    cornice(CO, U(0.185, 7.985), U(0.255, 8.05), 0.0, 0.085)
    for s in LAT:
        fila_perle(c + s * (W + 0.045), Z0 + 0.06, Z1 - 0.02, 0.050, 0.078)
        a, b = sorted((c + s * (W + 0.20), c + s * (W + 0.335)))
        box(CO, a, b, 7.68, 8.06, -0.02, 0.085)
        box(CO, a - 0.012, b + 0.012, 7.655, 7.695, -0.02, 0.100)
    fila([(c - W, 0.0), (c + W, 0.0)], 0.0, 0.105, ovulo(CO, 7.875, 7.925, 0.048, 0.078))
    # trabeazione che viene avanti sui due dadi con le rosette
    pl = [(c - 0.885, -0.03), (c - 0.885, 0.125), (c - 0.50, 0.125), (c - 0.50, 0.055), (c + 0.50, 0.055), (c + 0.50, 0.125), (c + 0.885, 0.125), (c + 0.885, -0.03)]
    corsa(CO, pl, [(0.0, 8.04), (0.030, 8.05), (0.030, 8.09), (0.052, 8.115), (0.052, 8.14), (0.0, 8.145)], -0.10)
    corsa(PT, scultura.scosta(pl, -0.035), [(0.0, 8.13), (0.0, 8.37)], -0.06)
    for s in LAT:
        posa(CO, D["rosetta"], c + s * 0.69, 8.252, 0.088, 1.02)
    posa(CO, D["festone"], c, 8.262, 0.018, 1.12)
    corsa(PT, pl, [(0.0, 8.35), (0.012, 8.36), (0.012, 8.405), (0.045, 8.41), (0.150, 8.53), (0.0, 8.535)], -0.10)
    fila(pl, 0.010, 0.062, dente(CO, 8.362, 8.405, 0.042), 0.10)
    fila(pl, 0.045, 0.088, obliquo(CO, 8.412, 8.528, 0.105), 0.07)
    # gocciolatoio e timpano
    mensola(CO, c - 0.72, c + 0.72, 0.08, [(0.0, 8.52), (0.33, 8.525), (0.335, 8.60), (0.350, 8.605), (0.365, 8.655), (0.0, 8.66)])
    fila([(c - 1.05, 0.0), (c + 1.05, 0.0)], 0.0, 0.070, ovulo(CO, 8.605, 8.648, 0.42, 0.452))
    if ad_arco:
        R = (1.09 ** 2 + 0.50 ** 2) / 1.0
        t = math.asin(1.09 / R)
        fuori = [(c + R * math.sin(a), 9.16 - R + R * math.cos(a)) for a in np.linspace(-t, t, 15)]
    else:
        fuori = [(c - 1.09, 8.655), (c, 9.165), (c + 1.09, 8.655)]
    falde(D, c, fuori)
    lontana(CO, [(c - 0.88, 5.42), (c + 0.88, 5.42), (c + 0.88, 5.71), (c - 0.88, 5.71)], 0.0, 0.19)
    lontana(CO, [(c - 1.02, 8.36), (c + 1.02, 8.36), (c + 1.09, 8.62)] + fuori[::-1][:: (2 if ad_arco else 1)] + [(c - 1.09, 8.62)], 0.0, 0.40)


def fila_perle(x, z0, z1, d, passo):
    n = round((z1 - z0) / passo)
    v, f = [], []
    for i in range(n):
        z, o, r = z0 + (z1 - z0) * (i + 0.5) / n, len(v), 0.017
        v += [kit.P(x - r, z, d - 0.003), kit.P(x, z - r * 1.6, d - 0.003), kit.P(x + r, z, d - 0.003), kit.P(x, z + r * 1.6, d - 0.003), kit.P(x, z, d + 0.016)]
        f += [[o, o + 1, o + 4], [o + 1, o + 2, o + 4], [o + 2, o + 3, o + 4], [o + 3, o, o + 4], [o + 3, o + 2, o + 1, o]]
    kit.add(CO, v, f)


def dentro(c, fuori, e):
    """linea dei timpani tirata verso il basso di e (misura presa sulla normale) e tagliata alla quota della cornice."""
    p = scultura.scosta(fuori, -e)
    z = 8.655
    a, b = p[0], p[1]
    out = p[1:-1]
    k = (z - a[1]) / (b[1] - a[1])
    x = a[0] + (b[0] - a[0]) * k
    return [(x, z)] + [q for q in out if q[1] > z + 0.004] + [(2 * c - x, z)]


def falde(D, c, fuori):
    """timpano a triangolo o ad arco: cornice che gira, ovoli e dentelli che la seguono, campo rientrato."""
    for e0, e1, d1 in ((-0.002, 0.060, 0.445), (0.050, 0.135, 0.405)):
        a, b = dentro(c, fuori, e0) if e0 > 0 else fuori, dentro(c, fuori, e1)
        n = min(len(a), len(b))
        if len(a) != len(b):                               # negli archi la linea di dentro perde punti: si rilegge con lo stesso passo
            a, b = passo_pari(a, 13), passo_pari(b, 13)
            n = 13
        for i in range(n - 1):
            prisma(CO, [a[i], b[i], b[i + 1], a[i + 1]], 0.0, d1)
    m = dentro(c, fuori, 0.130)
    prisma(PT, m, -0.02, 0.075)
    in_giro(D, CO, dentro(c, fuori, 0.075)[::1], 0.075, 0.402, 0.050)
    in_giro(D, CO, dentro(c, fuori, 0.142), 0.092, 0.072, 0.115)
    p = dentro(c, fuori, 0.285)
    for (xa, za), (xb, zb) in zip(p, p[1:]):
        k = max(1, round(math.hypot(xb - xa, zb - za) / 0.07))
        for i in range(k):
            t = (i + 0.5) / k
            x, z = xa + (xb - xa) * t, za + (zb - za) * t
            box(CO, x - 0.018, x + 0.018, max(8.655, z - 0.005), z + 0.040, 0.07, 0.115)


def passo_pari(p, n):
    s = [0.0]
    for a, b in zip(p, p[1:]):
        s.append(s[-1] + math.dist(a, b))
    return [(float(np.interp(t, s, [q[0] for q in p])), float(np.interp(t, s, [q[1] for q in p]))) for t in np.linspace(0, s[-1], n)]


def porta_balcone(D):
    """porta-finestra con lo stemma coronato fra i due putti."""
    box(LE, -0.78, 0.78, 5.28, 8.28, -0.27, -0.18)
    for s in LAT:
        for c in (0.20, 0.57):
            for z in (5.55, 6.15, 6.75, 7.35, 7.95):
                o = [(s * c - 0.145, z - 0.18), (s * c - 0.085, z - 0.235), (s * c + 0.085, z - 0.235), (s * c + 0.145, z - 0.18), (s * c + 0.145, z + 0.22), (s * c - 0.145, z + 0.22)]
                prisma(LP, o, -0.19, -0.155)
    box(LP, -0.02, 0.02, 5.30, 8.26, -0.19, -0.15)
    U = lambda e, z: [(-0.77 - e, 5.30), (-0.77 - e, z), (0.77 + e, z), (0.77 + e, 5.30)]
    cornice(CO, U(0.0, 8.27), U(0.24, 8.475), -0.02, 0.050)
    cornice(CO, U(0.0, 8.27), U(0.055, 8.32), 0.0, 0.072)
    for s in LAT:
        fila_perle(s * 0.965, 5.40, 8.40, 0.050, 0.075)
    fila([(-0.92, 0.0), (0.92, 0.0)], 0.0, 0.065, ovulo(CO, 8.395, 8.445, 0.045, 0.080))
    pl = [(-1.015, -0.03), (-1.015, 0.105), (-0.765, 0.105), (-0.765, 0.050), (0.765, 0.050), (0.765, 0.105), (1.015, 0.105), (1.015, -0.03)]
    corsa(CO, pl, [(0.0, 8.47), (0.020, 8.48), (0.020, 8.51), (0.045, 8.535), (0.045, 8.55), (0.0, 8.555)], -0.10)
    corsa(CO, scultura.scosta(pl, -0.030), [(0.0, 8.54), (0.0, 8.83)], -0.06)
    o = [(-0.66, 8.68), (-0.58, 8.60), (0.58, 8.60), (0.66, 8.68), (0.58, 8.76), (-0.58, 8.76)]
    prisma(SC, o, 0.0, 0.028)
    for s in LAT:
        prisma(SC, [(s * 0.89 + a, 8.685 + b) for a, b in ((-0.07, -0.05), (-0.04, -0.08), (0.04, -0.08), (0.07, -0.05), (0.07, 0.05), (0.04, 0.08), (-0.04, 0.08), (-0.07, 0.05))], 0.0, 0.088)
    corsa(PT, pl, [(0.0, 8.81), (0.012, 8.815), (0.012, 8.865), (0.040, 8.87), (0.120, 8.955), (0.0, 8.96)], -0.10)
    fila(pl, 0.010, 0.066, dente(CO, 8.818, 8.865, 0.034), 0.10)
    fila(pl, 0.040, 0.092, obliquo(CO, 8.868, 8.954, 0.080), 0.07)
    mensola(CO, -0.92, 0.92, 0.08, [(0.0, 8.945), (0.24, 8.95), (0.245, 9.035), (0.262, 9.06), (0.0, 9.065)])
    fila([(-1.18, 0.0), (1.18, 0.0)], 0.0, 0.072, ovulo(CO, 9.030, 9.066, 0.32, 0.350))
    for s in LAT:                                          # volute del timpano spezzato
        g = curva([(s * 0.95, 9.065), (s * 0.72, 9.13), (s * 0.58, 9.30), (s * 0.46, 9.43), (s * 0.30, 9.475)], 4)
        g = g if s > 0 else g[::-1]
        for e, w, d1 in ((0.0, 0.065, 0.30), (-0.055, 0.075, 0.27)):
            nastro(CO, [(x, z + e) for x, z in g], w, 0.0, d1)
        h = [(x, z - 0.085) for x, z in g if z > 9.17]
        in_giro(D, CO, h if s < 0 else h[::-1], 0.075, 0.262, 0.045)
        prisma(PT, [(s * 0.30, 9.06), (s * 0.74, 9.06), (s * 0.60, 9.19), (s * 0.47, 9.33), (s * 0.30, 9.39)], -0.02, 0.07)
        for x, z in ((0.60, 9.13), (0.52, 9.21), (0.43, 9.28), (0.35, 9.32)):
            posa(CO, D["ovulo"], s * x, z + 0.06, 0.07, 0.11, giro=-s * 0.75)
        posa(SC, D["putto"], s * 0.395, 9.53, 0.06, 1.0, -s)
    box(PT, -0.31, 0.31, 9.06, 9.64, -0.02, 0.07)
    posa(SC, D["stemma"], 0.03, 9.375, 0.075, 1.0)
    posa(SC, D["corona"], 0.03, 9.755, 0.03, 1.0)
    lontana(SC, [(-0.95, 9.06), (0.95, 9.06), (0.55, 9.35), (0.30, 9.50), (0.30, 9.98), (-0.27, 9.98), (-0.30, 9.50), (-0.55, 9.35)], 0.0, 0.16)
    lontana(CO, rett(-1.18, 1.18, 8.86, 9.06), 0.0, 0.34)


def aperture_minori():
    for c in ATT:                                          # attico: telaio a orecchie coi dentelli, vano murato
        for a, b, p, q in ((-0.80, 0.80, 11.65, 11.80), (-0.80, 0.80, 10.32, 10.45), (-0.80, -0.65, 10.45, 11.65), (0.65, 0.80, 10.45, 11.65)):
            box(CO, c + a, c + b, p, q, -0.02, 0.045)
        cornice(CO, [(c - 0.74, 10.36), (c - 0.74, 11.74), (c + 0.74, 11.74), (c + 0.74, 10.36)], [(c - 0.80, 10.36), (c - 0.80, 11.80), (c + 0.80, 11.80), (c + 0.80, 10.36)], 0.0, 0.080)
        fila([(c - 0.72, 0.0), (c + 0.72, 0.0)], 0.0, 0.075, dente(CO, 11.690, 11.735, 0.070))
        for s in LAT:
            a, b = sorted((c + s * 0.76, c + s * 0.90))
            box(CO, a, b, 11.58, 11.80, -0.02, 0.070)
            a, b = sorted((c + s * 0.56, c + s * 0.86))
            box(CO, a, b, 10.27, 10.34, -0.02, 0.075)
        lontana(CO, rett(c - 0.80, c + 0.80, 11.65, 11.80), 0.0, 0.05)
    for c in TERRA:
        box(VT, c - 0.56, c + 0.56, 2.40, 3.46, -0.23, -0.18)
        for a, b, p, q in ((-0.55, -0.48, 2.42, 3.45), (0.48, 0.55, 2.42, 3.45), (-0.035, 0.035, 2.42, 3.45), (-0.55, 0.55, 2.42, 2.49), (-0.55, 0.55, 3.38, 3.45)):
            box(TE, c + a, c + b, p, q, -0.19, -0.13)
        box(CO, c - 0.60, c + 0.60, 2.36, 2.42, -0.15, 0.012)
    # portone di servizio ad arco
    p = vano(20.6, 1.18, -0.28, 2.24, 3.42, 14)
    prisma(LE, p, -0.52, -0.42)
    for k in range(9):
        x = 19.47 + 0.265 * k
        h = 2.24 + 1.17 * math.sqrt(max(0.0, 1 - ((x + 0.10 - 20.6) / 1.18) ** 2)) - 0.10
        box(LP, x, x + 0.225, -0.2, h, -0.43, -0.40)
    box(CR, 19.35, 21.85, -0.5, 0.07, -0.45, 0.06)
    e, i = arc(20.6, 1.52, 2.24, 3.78, 14), arc(20.6, 1.2, 2.24, 3.44, 14)
    for k in range(14):
        prisma(CO, [i[k], e[k], e[k + 1], i[k + 1]][::-1], -0.02, 0.018)
    for x, z in [(x, 9.5) for x in (-25.35, -18.75, -17.95, -12.0, -11.2, -5.3, -4.45, 4.4)] + [(x, 3.2) for x in (-18.6, -17.8, -5.0)] + [(-25.35, 4.65)]:
        capochiave(x, z)


def capochiave(x, z):
    box(FE, x - 0.19, x + 0.19, z - 0.15, z + 0.15, -0.01, 0.025)
    for s in LAT:
        nastro(FE, [(x - 0.175, z - s * 0.135), (x + 0.175, z + s * 0.135)], 0.045, 0.02, 0.055)
    for a, b, p, q in ((-0.19, 0.19, -0.15, -0.125), (-0.19, 0.19, 0.125, 0.15), (-0.19, -0.165, -0.15, 0.15), (0.165, 0.19, -0.15, 0.15)):
        box(FE, x + a, x + b, z + p, z + q, 0.02, 0.045)
    tube(FE, (x, z, 0.03), (x, z + 0.01, 0.14), 0.026, seg=6)


# ---- cornicione ------------------------------------------------------------------------------------------------------------------------------
SCRITTA = [("HANC", -8.62, -7.72), ("DOMVM", -7.42, -5.85), ("NON", -5.67, -5.18), ("SIBI", -5.12, -4.77), ("CVM", -4.63, -4.10), ("IAM", -3.90, -3.48), ("SEPTVAGENARIVS", -3.33, -1.08), ("ALTIORA", -0.92, 0.10), ("OB", 0.31, 0.60), ("MAGNAM", 0.66, 1.97),
           ("DEI", 2.17, 2.58), ("OMNIPOTENTIS", 2.80, 4.95), ("MISERICORDIAM", 5.17, 7.55), ("EXPEC", 7.82, 8.72)]


def quadrilobo(z0, z1, sp):
    """un quadrifoglio e tre rulli su una fascia che si apre in fuori di sp: il disegno che si ripete nel fregio e sotto il balcone."""
    h, zc = z1 - z0, (z0 + z1) / 2
    dd = lambda z: sp * (z - z0) / h

    def f(x, p):
        r = h * 0.235
        for a, b in ((-r, -r), (r, -r), (-r, r), (r, r)):
            v = [(x - p * 0.21 + a + r * math.cos(k * math.pi / 3), zc + b + r * math.sin(k * math.pi / 3)) for k in range(6)]
            kit.add(CO, [kit.P(u, z, dd(z)) for u, z in v] + [kit.P(x - p * 0.21 + a, zc + b, dd(zc + b) + 0.030)], [[k, (k + 1) % 6, 6] for k in range(6)] + [[5, 4, 3, 2, 1, 0]])
        for k in range(3):
            c, w = x + p * (0.13 + 0.135 * k), p * 0.058
            v = [(c - w, z0, 0.0), (c, z0, 0.034), (c + w, z0, 0.0), (c - w, z1, sp), (c, z1, sp + 0.034), (c + w, z1, sp)]
            kit.add(CO, [kit.P(*q) for q in v], [[0, 1, 4, 3], [1, 2, 5, 4], [2, 1, 0], [3, 4, 5], [2, 0, 3, 5]])
    return f


def foglia_mensola(x, p):
    """mensolina con la foglia d'acanto: ricade in avanti e si arriccia."""
    w = 0.078
    prisma_lato(CO, x - w, x + w, [(-0.02, 11.80), (0.02, 11.80), (0.075, 11.845), (0.100, 11.905), (0.145, 11.965), (0.145, 12.0), (-0.02, 12.0)])
    for a, h, k in ((0.0, 0.0, 1.0), (-0.055, 0.045, 0.7), (0.055, 0.045, 0.7)):
        c, r = x + a, 0.032 * k
        v = [(c - r, 11.97, 0.142), (c + r, 11.97, 0.142), (c + r * 1.25, 11.86 + h, 0.115), (c + 0.4 * r, 11.812 + h, 0.150), (c - 0.4 * r, 11.812 + h, 0.150), (c - r * 1.25, 11.86 + h, 0.115), (c, 11.875 + h, 0.150), (c, 11.97, 0.175)]
        kit.add(CO, [kit.P(*q) for q in v], [[0, 5, 6, 7], [7, 6, 2, 1], [5, 4, 6], [4, 3, 6], [3, 2, 6], [1, 2, 3, 4, 5, 0], [0, 7, 1]])


def parola(testo, x0, x1, z0, z1, d):
    """una parola dell'iscrizione stirata fra i suoi estremi, come nella foto."""
    presi, vero = [], kit.add
    kit.add = lambda mat, v, f: presi.append((v, f))
    prima, kit.P = kit.P, lambda x, z, d: (x, z, d)
    kit.inscription(testo, 0.0, 100.0, 0.0, 1.0, 0.0, LT, res=3)
    kit.add, kit.P = vero, prima
    v, f = presi[0]
    a, b = min(p[0] for p in v), max(p[0] for p in v)
    kit.add(LT, [kit.P(x0 + (x - a) / (b - a) * (x1 - x0), z0 + (z + 0.5) * (z1 - z0), d) for x, z, _ in v], f)


def cornicione():
    pl = [(XE, DR), (XE, 0.0), (XO, 0.0), (XO, -3.80)]
    corsa(PT, pl, [(0.0, 11.97), (0.262, 11.997), (0.262, 12.083), (0.0, 12.09)], -0.30)
    corsa(PT, pl, [(0.0, 12.41), (0.318, 12.42), (0.443, 12.570), (0.0, 12.58)], -0.30)
    corsa(PT, pl, [(0.0, 12.68), (0.537, 12.682), (0.537, 12.773), (0.0, 12.775)], -0.30)
    corsa(CO, pl, [(0.0, 11.73), (0.035, 11.745), (0.035, 11.775), (0.10, 11.79), (0.10, 11.99), (0.255, 11.995), (0.255, 12.085), (0.290, 12.09), (0.290, 12.415), (0.305, 12.42), (0.430, 12.570), (0.495, 12.572), (0.510, 12.58),
                   (0.510, 12.675), (0.535, 12.68), (0.535, 12.775), (0.560, 12.78), (0.615, 12.865), (0.615, 12.905)], -0.30)
    corsa(SP, pl, [(0.0, 12.90), (0.622, 12.905), (0.600, 12.965), (0.0, 13.06)], -0.92)
    fila(pl, 0.10, 0.530, foglia_mensola)
    fila(pl, 0.255, 0.105, ovulo(CO, 11.997, 12.083, 0.0, 0.045))
    fila(pl, 0.313, 0.300, quadrilobo(12.422, 12.568, 0.125))
    fila(pl, 0.533, 0.125, ovulo(CO, 12.685, 12.772, 0.0, 0.035))
    for t, a, b in SCRITTA:
        parola(t, a, b, 12.145, 12.365, 0.2925)
    lontana(CO, rett(XE - 0.27, XO + 0.27, 11.80, 12.08), 0.0, 0.25, False)
    # frontone: muro, cornice delle falde, copertina con la patina
    g = [(-5.05, 12.98), (5.05, 12.98), (5.05, 13.16), (0.0, 15.27), (-5.05, 13.16)]
    prisma(MU, g, -0.75, -0.12)
    for s in LAT:
        a = [(s * 5.22, 13.10), (s * 0.0, 15.22), (s * 0.0, 15.32), (s * 5.22, 13.20)]
        prisma(CO, a if s > 0 else a[::-1], -0.78, -0.02)
        a = [(s * 5.30, 13.18), (s * 0.0, 15.315), (s * 0.0, 15.375), (s * 5.30, 13.24)]
        prisma(SP, a if s > 0 else a[::-1], -0.80, 0.03)


# ---- portale e balcone ------------------------------------------------------------------------------------------------------------------------
def portale(D):
    # lesene bugnate dietro le colonne: fasce modanate ogni 44 centimetri
    for s in LAT:
        a, b = sorted((s * 1.42, s * 2.00))
        box(CO, a, b, -0.4, 4.06, -0.02, 0.16)
        for z in (0.62, 1.06, 1.50, 1.94, 2.38, 2.82, 3.26, 3.70):
            corsa(CO, [(a, -0.03), (a, 0.16), (b, 0.16), (b, -0.03)], [(0.0, z - 0.17), (0.030, z - 0.155), (0.055, z - 0.12), (0.055, z + 0.03), (0.030, z + 0.055), (0.0, z + 0.07)], -0.10)
        corsa(CO, [(a, -0.03), (a, 0.16), (b, 0.16), (b, -0.03)], [(0.0, 4.02), (0.03, 4.04), (0.03, 4.10), (0.09, 4.17), (0.12, 4.18), (0.12, 4.25), (0.15, 4.28), (0.15, 4.47), (0.0, 4.48)], -0.12)
        corsa(CO, [(a, -0.03), (a, 0.18), (b, 0.18), (b, -0.03)], [(0.0, -0.4), (0.07, -0.4), (0.07, 0.25), (0.03, 0.29), (0.0, 0.33)], -0.12)
        # bugne fra la lesena e l'arco, tagliate dall'arco
        for z0, z1 in ((0.36, 0.84), (0.90, 1.28), (1.34, 1.72), (1.78, 2.16), (2.22, 2.60), (2.66, 3.04), (3.10, 3.48), (3.54, 4.00)):
            R = 1.155
            zz = np.linspace(z0, z1, 5)
            orlo = [(max(0.30, math.sqrt(max(0.0, R * R - max(0.0, z - PI_) ** 2))), z) for z in zz]
            if z1 > 3.9:
                orlo = [q for q in orlo if q[1] < 3.93] + [(0.52, 4.00)]
            v = [(1.40, z0), (1.40, z1)][::-1] + orlo
            v = [(s * x, z) for x, z in v]
            prisma(CO, v if s < 0 else v[::-1], -0.02, 0.055)
    e, i = arc(0.0, PW + 0.055, PI_, PC + 0.055, 20), arc(0.0, PW, PI_, PC, 20)
    for k in range(20):
        prisma(CO, [i[k], e[k], e[k + 1], i[k + 1]][::-1], -0.02, 0.075)
    # mensola in chiave
    prisma_lato(CO, -0.15, 0.15, [(0.0, 3.93), (0.16, 3.93), (0.20, 3.97), (0.19, 4.06), (0.24, 4.18), (0.33, 4.24), (0.33, 4.29), (0.0, 4.29)])
    prisma_lato(CO, -0.215, 0.215, [(0.0, 4.28), (0.36, 4.28), (0.40, 4.34), (0.40, 4.46), (0.0, 4.46)])
    prisma_lato(CC_, -0.11, 0.11, [(0.10, 3.99), (0.215, 3.985), (0.225, 4.05), (0.255, 4.15), (0.10, 4.15)])
    # colonne tuscaniche, un po' mangiate dal tempo
    for s in LAT:
        x, d = s * 1.66, 0.92
        box(CR, x - 0.36, x + 0.36, -0.4, 0.20, d - 0.36, d + 0.36)
        lathe(CR, x, d, 0.20, [(0.0, 0.335), (0.05, 0.355), (0.12, 0.345), (0.15, 0.300), (0.19, 0.285), (0.24, 0.265)], seg=20)
        lathe(CR, x, d, 0.44, [(0.0, 0.255), (1.1, 0.252), (2.2, 0.238), (3.30, 0.214), (3.34, 0.214)], seg=20)
        lathe(CO, x, d, 3.76, [(0.0, 0.216), (0.02, 0.245), (0.055, 0.245), (0.075, 0.220), (0.16, 0.220), (0.18, 0.245), (0.20, 0.250), (0.27, 0.305), (0.31, 0.318), (0.33, 0.300)], seg=20)
        q = [(x - 0.30, d - 0.30), (x - 0.30, d + 0.30), (x + 0.30, d + 0.30), (x + 0.30, d - 0.30)]
        chiuso(CO, q, [(0.02, 4.08), (0.02, 4.155), (0.045, 4.165), (0.055, 4.205), (0.03, 4.215)])
        chiuso(CO, q, [(-0.02, 4.20), (-0.02, 4.38), (0.02, 4.40), (0.045, 4.45), (0.045, 4.505), (0.0, 4.51)])
        lontano_tornito(CR, x, d, [(-0.1, 0.30), (0.4, 0.27), (3.9, 0.22), (4.1, 0.32), (4.5, 0.33)], 8)
    # architrave su tre lati, soffitto, fregio coi quadrilobi, cornice, lastra
    pl = [(-1.99, -0.03), (-1.99, 1.25), (1.99, 1.25), (1.99, -0.03)]
    corsa(CR, pl, [(-0.05, 4.49), (-0.05, 4.83), (-0.03, 4.84), (-0.05, 5.02)], -0.62)
    box(CR, -1.45, 1.45, 4.66, 4.76, 0.0, 0.70)
    corsa(CO, pl, [(-0.05, 4.825), (0.0, 4.83), (0.0, 4.855), (-0.02, 4.86)], -0.30)
    corsa(PT, pl, [(-0.05, 4.852), (-0.024, 4.858), (0.090, 5.012), (-0.05, 5.02)], -0.30)
    fila(pl, -0.022, 0.300, quadrilobo(4.862, 5.012, 0.110), 0.4)
    corsa(CO, pl, [(-0.03, 4.855), (0.085, 5.010), (0.135, 5.015), (0.14, 5.10), (0.165, 5.105), (0.170, 5.18), (0.190, 5.185), (0.235, 5.235), (0.240, 5.29), (0.0, 5.30)], -0.62)
    box(CO, -1.6, 1.6, 5.00, 5.295, 0.0, 0.9)
    fila(pl, 0.150, 0.078, ovulo(CO, 5.110, 5.178, 0.0, 0.030), 0.4)
    # balaustra: pilastrini agli angoli e a un terzo, quattro balaustri quadri fra uno e l'altro
    q = [(-2.115, 0.0), (-2.115, 1.215), (2.115, 1.215), (2.115, 0.0)]
    corsa(CO, q, [(0.10, 5.285), (0.10, 5.31), (0.0, 5.315)], -0.10)
    corsa(CO, q, [(0.075, 5.825), (0.105, 5.835), (0.105, 5.875), (0.135, 5.90), (0.150, 5.955), (0.175, 5.965), (0.175, 6.025), (0.150, 6.035)], -0.15)
    for x in (-2.115, -0.705, 0.705, 2.115):
        balaustrino(x, 1.215, 1)
        if abs(x) < 2.2 and x < 2.0:
            for k in range(4):
                balaustrino(x + 1.41 * (k + 1) / 5, 1.215, 0)
    for s in LAT:
        for d in (0.10, 0.47, 0.84):
            balaustrino(s * 2.115, d, 0)
    lontana(CO, rett(-2.29, 2.29, 5.84, 6.03), 1.05, 1.39)
    lontana(CO, rett(-2.23, 2.23, 5.0, 5.29), 0.0, 1.48)


CC_ = CO


def chiuso(mat, q, prof):
    """modanatura attorno a una pianta chiusa (dadi e abachi): q in senso orario visto dall'alto come le altre piante."""
    n, m, v = len(q), len(prof), []
    c = np.mean(q, 0)
    for x, d in q:
        for o, z in prof:
            v.append(kit.P(x + o * np.sign(x - c[0]), z, d + o * np.sign(d - c[1])))
    f = [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1] for i in range(n) for j in range(m - 1)]
    kit.add(mat, v, f + [[i * m for i in range(n)][::-1], [i * m + m - 1 for i in range(n)]])


def balaustrino(x, d, pilastro):
    """pilastrini e balaustri del balcone: tutti a pianta quadra, i primi più larghi."""
    p = [(0.115, 5.30), (0.115, 5.36), (0.085, 5.385), (0.085, 5.42), (0.115, 5.50), (0.115, 5.56), (0.080, 5.66), (0.080, 5.74), (0.110, 5.77), (0.110, 5.835)] if pilastro else \
        [(0.092, 5.30), (0.092, 5.375), (0.076, 5.385), (0.046, 5.445), (0.044, 5.50), (0.066, 5.60), (0.078, 5.69), (0.080, 5.76), (0.092, 5.77), (0.092, 5.835)]
    if pilastro:
        p = [(r * 1.18, z) for r, z in p]
    chiuso(CO, [(x - 0.01, d - 0.01), (x - 0.01, d + 0.01), (x + 0.01, d + 0.01), (x + 0.01, d - 0.01)], [(r - 0.01, z) for r, z in p])


def anta(s, d):
    """anta del portone, piano di chi la guarda: x da 0 (battuta) a 1,08; pannelli a ottagono."""
    n = 10
    a = [(1.12 * math.sin(math.pi / 2 * k / n), PI_ + 1.12 * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
    v = [(0.0, 0.05), (1.12, 0.05)] + a[::-1]
    prisma(LE, [(s * x, z) for x, z in v][::s], d - 0.09, d)
    for r in range(6):
        for c in (0.29, 0.79):
            z, w, h = 0.42 + 0.60 * r, 0.185, 0.245
            if (c + w) ** 2 + max(0.0, z + h - PI_) ** 2 > 1.0:
                continue
            o = [(c - w, z - h * 0.6), (c - w * 0.6, z - h), (c + w * 0.6, z - h), (c + w, z - h * 0.6), (c + w, z + h * 0.6), (c + w * 0.6, z + h), (c - w * 0.6, z + h), (c - w, z + h * 0.6)]
            for k, e in ((1.0, 0.022), (0.72, 0.040)):
                q = [(s * (c + (x - c) * k), z + (y - z) * k) for x, y in o]
                prisma(LP, q[::s], d - 0.01, d + e)
                prisma(LP, q[::s], d - 0.11, d - 0.09 - e * 0.6)


# ---- androne ------------------------------------------------------------------------------------------------------------------------------------
E0, E1 = -3.80, 3.48                                       # muri dell'androne e dell'arcone, in ascissa del giardino (est positivo)


def rampa(d):
    """quota del pavimento dal portone (d = 0) al cortile."""
    return 0.03 if d > -1.4 else max(ZC, 0.03 + (d + 1.4) * (0.03 - ZC) / 9.4)


def androne(D):
    # pavimento in discesa
    P = [2.0, 0.0, -1.4, -10.8, DR]
    for a, b in zip(P, P[1:]):
        x0, x1 = (-7.0, 7.4) if a > 0 else (-PW - 0.05, PW + 0.05) if a > -0.9 else (-3.5, 4.3)
        if a > -1.0 >= b or a == 0.0:                      # soglia, poi l'androne largo
            box(CH, -PW - 0.03, PW + 0.03, -0.5, 0.03, -0.92, 0.0)
            box(CH, -3.5, 4.3, -0.5, 0.03, -1.4, -0.90)
            continue
        prisma_lato(CH, x0, x1, [(a, rampa(a) - 0.4), (a, rampa(a)), (b, rampa(b)), (b, rampa(b) - 0.4)])
    # muri lunghi, muro dietro il portone
    solido_porta = [(-10.8, -9.0), (-6.0, -4.6)]
    lg = 12.75
    with ovest(-E1):                                       # muro a est, con la porta e l'arco della scala (foto c10): ascissa = -d
        por, sca = rett(4.55, 5.75, rampa(-5.1), rampa(-5.1) + 2.25), vano(9.85, 0.80, ZC, 1.22, 2.02, 12)
        solido(MG, rett(0.9, 0.9 + lg, -2.2, 3.0), [(por, -0.30), (sca, -1.6)], -1.8, 0.0)
        porta_androne(D, 5.15, rampa(-5.1))
        scala(D, 9.85)
        prisma_lato(CG, 0.9, 0.9 + lg, [(-0.02, 2.30), (0.03, 2.31), (0.05, 2.36), (0.05, 2.40), (0.10, 2.44), (0.11, 2.49), (-0.02, 2.50)])
    with est(-E0):
        box(MG, -0.9 - lg, -0.9, -2.2, 3.0, -0.6, 0.0)
        prisma_lato(CG, -0.9 - lg, -0.9, [(-0.02, 2.30), (0.03, 2.31), (0.05, 2.36), (0.05, 2.40), (0.10, 2.44), (0.11, 2.49), (-0.02, 2.50)])
    with retro(-0.90):
        for a, b in ((E0, -PW - 0.02), (PW + 0.02, E1)):
            box(MG, a, b, -0.6, 4.2, -0.05, 0.02)
        i = arc(0.0, PW + 0.02, PI_, PC + 0.02, 12)
        prisma(MG, [(PW + 0.02, 4.2)] + [(-PW - 0.02, 4.2)] + i[::-1], -0.05, 0.02)
    volta()
    # ante: quella di sinistra chiusa, quella di destra aperta contro il muro
    anta(-1, -0.42)
    with ovest(1.10):
        with piano(kit.frame[0] - 0.0, kit.frame[1] + 0.80, 0.0, 1.0):
            anta(1, 0.0)


def volta():
    """botte ribassata con le unghie appuntite sopra i muri: una superficie sola, più spessa in alto."""
    c, w = (E0 + E1) / 2, (E1 - E0) / 2
    es = np.array(sorted({*np.linspace(0, 1, 9).tolist(), 0.03, 0.06, 0.10, 0.155, 0.21}))
    x = np.concatenate([E0 + es[es <= 0.5] * 2 * w, E1 - es[es < 0.5][::-1] * 2 * w])
    x = np.unique(np.round(x, 4))
    n, passo, lu = 8, 12.6 / 8, 1.12
    ys = sorted({round(0.9 + passo * (k + 0.5) + lu / 2 * t, 4) for k in range(n) for t in (-1.0, -0.97, -0.66, -0.33, 0.0, 0.33, 0.66, 0.97, 1.0)} | {0.88, 13.7})

    def quota(e, y):
        z = 2.48 + 1.42 * math.sqrt(max(0.0, 1 - ((e - c) / w) ** 2)) ** 1.0
        k = (y - 0.9) / passo
        t = abs((k - math.floor(k)) - 0.5) * passo / (lu / 2)
        if 0 <= k < n and t < 1:
            z = max(z, 2.48 + 1.22 * (1 - t ** 1.7))       # unghia: arco a punta che entra in piano
        return z

    v = [(-e, YF + y, quota(e, y)) for y in ys for e in x]
    m, q = len(x), len(ys)
    f = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(q - 1) for j in range(m - 1)]
    o = len(v)
    v += [(-e, YF + y, 4.6) for y in (ys[0], ys[-1]) for e in (x[0], x[-1])]
    # chiude il solido sopra e ai lati
    f += [[o, o + 2, o + 3, o + 1], [i for i in range(m)][::-1] + [o, o + 1], [(q - 1) * m + i for i in range(m)] + [o + 3, o + 2],
          [i * m for i in range(q)] + [o + 2, o], [i * m + m - 1 for i in range(q)][::-1] + [o + 1, o + 3]]
    kit.add(IN, v, f)


def porta_androne(D, c, z):
    box(LE, c - 0.62, c + 0.62, z, z + 2.26, -0.32, -0.24)
    for a in (-0.29, 0.29):
        for q0, q1 in ((0.15, 0.75), (0.85, 1.45), (1.55, 2.15)):
            box(LP, c + a - 0.21, c + a + 0.21, z + q0, z + q1, -0.25, -0.215)
    U = lambda e, h: [(c - 0.60 - e, z), (c - 0.60 - e, z + h), (c + 0.60 + e, z + h), (c + 0.60 + e, z)]
    cornice(CG, U(0.0, 2.25), U(0.26, 2.47), -0.02, 0.06)
    cornice(CG, U(0.17, 2.40), U(0.26, 2.47), 0.0, 0.11)
    for s in LAT:
        a, b = sorted((c + s * 0.80, c + s * 0.98))
        box(CG, a, b, z + 2.05, z + 2.47, -0.02, 0.10)


def scala(D, c):
    """arco della scala con la conchiglia in chiave; dietro salgono i primi gradini."""
    for k in range(8):
        box(CH, c - 0.80, c + 0.80, ZC - 0.1, ZC + 0.165 * (k + 1), -0.30 - 0.29 * (k + 1) + 0.20, -0.02 - 0.29 * k - (0.0 if k else 0.0))
    e, i = arc(c, 1.06, 1.22, 2.27, 14), arc(c, 0.80, 1.22, 2.02, 14)
    g = arc(c, 0.93, 1.22, 2.15, 14)
    for k in range(14):
        prisma(CG, [i[k], g[k], g[k + 1], i[k + 1]][::-1], -0.02, 0.055)
        prisma(CG, [g[k], e[k], e[k + 1], g[k + 1]][::-1], -0.02, 0.085)
    for s in LAT:
        a, b = sorted((c + s * 0.80, c + s * 1.04))
        box(CG, a, b, ZC, 1.09, -0.02, 0.055)
        box(CG, a - 0.04, b + 0.04, ZC, ZC + 0.22, -0.02, 0.10)
        corsa(CG, [(a, -0.03), (a, 0.055), (b, 0.055), (b, -0.03)], [(0.0, 1.05), (0.03, 1.07), (0.03, 1.12), (0.065, 1.16), (0.065, 1.22), (0.0, 1.225)], -0.08)
    posa(CG, D["scudo"], c, 2.17, 0.07, 0.62)


# ---- lato giardino ------------------------------------------------------------------------------------------------------------------------------------
AI, AC = 2.41, 3.98                                        # arcone: imposta e chiave
ZL, ZI, ZA = 5.28, 8.22, 9.02                              # loggia nobile: pavimento, imposta e chiave degli archi
COL = [-1.83, 0.96]                                        # colonne libere
LOG = [(-3.23, 1.20), (-0.435, 1.20), (2.385, 1.20)]       # centri e mezze luci dei tre archi
LE1 = [(11.15, 0.985), (13.78, 0.985), (16.41, 0.985)]     # logge a est, piano nobile e attico
BAS = [(10.85, 0.80), (13.19, 1.00), (15.69, 0.955), (18.20, 1.00), (20.70, 0.99)]
PO = -0.18                                                 # asse della porta della loggia


def arcata():
    """vano unico della loggia nobile: tre archi che nascono dai capitelli."""
    p = [(LOG[0][0] - LOG[0][1], ZL), (LOG[2][0] + LOG[2][1], ZL)]
    for c, w in LOG[::-1]:
        p += arc(c, w, ZI, ZA, 12)
    return p


def lato_giardino(D):
    with retro():
        b = [(-6.2, -2.0), (E0, -2.0)] + arc((E0 + E1) / 2, (E1 - E0) / 2, AI, AC, 22)[::-1] + [(E1, -2.0), (23.6, -2.0), (23.6, 5.48), (18.0, 5.48), (18.0, 12.50), (9.75, 12.50), (9.75, 11.04), (4.02, 11.04), (4.02, 10.68), (-6.2, 10.68)]
        f = [(arcata(), None)]
        f += [(vano(c, w, 5.40, 7.86, 8.40, 12), None) for c, w in LE1] + [(vano(c, w, 9.90, 11.45, 11.89, 12), None) for c, w in LE1] + [(vano(c, w, 2.26, 3.42, 3.95, 10), None) for c, w in BAS]
        f += [(rett(4.40, 5.20, 9.84, 10.80), -0.30), (rett(8.60, 9.57, 7.49, 9.23), -0.32), (rett(8.86, 9.28, 5.15, 5.65), -0.30), (rett(6.60, 7.55, 2.53, 4.36), -0.34), (rett(6.70, 7.40, 0.13, 0.60), -0.30)]
        solido(MG, b, f, -0.50, 0.0)
        arcone(D)
        loggia_nobile(D)
        logge_est(D)
        finestre_giardino()
        # cornici in cima, coi risvolti
        pr = lambda z, k=1.0: [(0.0, z - 0.20 * k), (0.05, z - 0.18 * k), (0.05, z - 0.12 * k), (0.12, z - 0.06 * k), (0.16, z - 0.05 * k), (0.16, z), (0.0, z + 0.02)]
        corsa(CG, [(-6.2, -2.2), (-6.2, 0.0), (4.02, 0.0)], pr(10.70), -0.5)
        corsa(CG, [(4.02, -2.2), (4.02, 0.0), (9.75, 0.0)], pr(11.07), -0.5)
        corsa(CG, [(9.72, -2.2), (9.72, 0.0), (18.0, 0.0), (18.0, -2.2)], pr(12.52, 0.9), -0.5)
        corsa(CG, [(9.72, 0.0), (23.6, 0.0), (23.6, -2.2)], [(0.0, 5.22), (0.05, 5.24), (0.09, 5.30), (0.13, 5.31), (0.13, 5.39), (0.0, 5.42)], -0.2)
        corsa(CG, [(9.72, 0.0), (18.0, 0.0), (18.0, -2.2)], [(0.0, 9.71), (0.05, 9.73), (0.09, 9.78), (0.11, 9.79), (0.11, 9.87), (0.0, 9.90)], -0.2)
        prisma_lato(CG, 9.72, 18.0, [(-0.02, 8.66), (0.05, 8.68), (0.07, 8.75), (-0.02, 8.79)])
        prisma_lato(CG, 9.72, 23.6, [(-0.02, 4.48), (0.04, 4.50), (0.06, 4.56), (-0.02, 4.60)])
        # scatola: fianchi, solai, terrazzi
        box(MG, -6.2, -5.7, -2.0, 10.66, -2.2, -0.5)
        box(MG, 17.60, 18.0, 5.0, 12.49, -2.2, -0.5)
        box(MG, 23.1, 23.6, -2.0, 5.46, -2.2, -0.5)
        box(MG, 9.75, 10.14, 9.85, 12.49, -2.2, -0.5)
        box(MG, 9.70, 10.02, 2.0, 9.85, -2.2, -0.5)
        box(MG, 3.60, 4.10, 4.9, 10.3, -2.2, -0.5)
        box(MG, -5.7, -4.44, 4.9, 10.3, -2.2, -0.5)
        box(TR, -5.8, 9.8, 10.12, 10.40, -2.3, -0.45)
        box(TR, 17.9, 23.2, 5.10, 5.38, -2.3, -0.45)
        box(TR, 10.0, 17.7, 9.60, 9.88, -2.3, -0.45)
        box(CH, 10.0, 17.7, 5.08, 5.38, -2.3, -0.45)
        box(CH, 10.0, 23.2, 1.95, 2.24, -2.3, -0.45)
        box(CH, -5.0, 3.8, 5.0, ZL - 0.01, -2.3, -0.45)
        for a, b, c, d in ((10.0, 17.7, 8.60, 9.62), (10.0, 23.2, 4.12, 5.10)):
            box(IN, a, b, c, d, -2.25, -0.48)
        # pluviali
        for x, z0, z1 in ((25.2, 5.2, 11.2), (-12.2, 0.0, 10.6)):
            with retro(DR):
                tube(FE, (x, z0, 0.10), (x, z1, 0.10), 0.065, seg=8)
                prisma(FE, [(x - 0.07, z1 - 0.05), (x + 0.07, z1 - 0.05), (x + 0.14, z1 + 0.22), (x - 0.14, z1 + 0.22)], 0.0, 0.20)
                for z in np.arange(z0 + 0.6, z1, 1.9):
                    tube(FE, (x, z, 0.10), (x, z + 0.05, 0.10), 0.080, seg=8)


def arcone(D):
    """grande arco ribassato sul cortile, con la volta fino all'arco più stretto dell'androne."""
    c, w = (E0 + E1) / 2, (E1 - E0) / 2
    a = arc(c, w, AI, AC, 22)
    prisma(IN, [(E1 + 0.5, 5.02), (E0 - 0.5, 5.02), (E0 - 0.5, AI)] + a[::-1] + [(E1 + 0.5, AI)], -2.65, -0.49)
    for s, x in ((1, E1), (-1, E0)):
        p, q = sorted((x, x + s * 0.5))
        box(MG, p, q, -2.0, AI + 0.02, -2.65, -0.49)
    # secondo arco: pilastri coi capitelli modanati e la ghiera a due fasce
    P0, P1, zi, zc = -2.42, 1.77, 2.50, 4.03
    ci, wi = (P0 + P1) / 2, (P1 - P0) / 2
    b = [(E0 - 0.1, -2.0), (P0, -2.0)] + arc(ci, wi, zi, zc, 18)[::-1] + [(P1, -2.0), (E1 + 0.1, -2.0), (E1 + 0.1, 5.0), (E0 - 0.1, 5.0)]
    solido(MG, b, [], -3.15, -2.45)
    for e0, e1, d in ((0.0, 0.14, -2.40), (0.14, 0.30, -2.36)):
        i, e = arc(ci, wi + e0, zi, zc + e0 * 0.6, 18), arc(ci, wi + e1, zi, zc + e1 * 0.6, 18)
        for k in range(18):
            prisma(CG, [i[k], e[k], e[k + 1], i[k + 1]][::-1], -2.47, d)
    for x0, x1 in ((E0, P0), (P1, E1)):
        pl = [(x0, -3.15), (x0, -2.45), (x1, -2.45), (x1, -3.15)]
        corsa(CG, pl, [(0.0, zi - 0.57), (0.03, zi - 0.56), (0.03, zi - 0.47), (0.07, zi - 0.36), (0.10, zi - 0.33), (0.10, zi - 0.17), (0.14, zi - 0.11), (0.15, zi - 0.01), (0.0, zi + 0.005)], -0.2)
        corsa(CG, pl, [(0.0, ZC - 0.2), (0.07, ZC - 0.2), (0.07, ZC + 0.20), (0.04, ZC + 0.26), (0.0, ZC + 0.28)], -0.2)
    # porticine nei fianchi, con la cornice in cima
    for s, x in ((1, E1), (-1, E0)):
        with (ovest(-x) if s > 0 else est(-x)):
            c, zt = (-DA - 1.32) * (1 if s > 0 else -1), 1.07
            box(BU, c - 0.46, c + 0.46, ZC, zt, -0.02, 0.008)
            U = lambda e, h: [(c - 0.46 - e, ZC), (c - 0.46 - e, h), (c + 0.46 + e, h), (c + 0.46 + e, ZC)]
            cornice(CG, U(0.0, zt), U(0.16, zt + 0.15), -0.02, 0.06)
            box(CG, c - 0.52, c + 0.52, zt + 0.15, zt + 0.46, -0.02, 0.04)
            mensola(CG, c - 0.58, c + 0.58, 0.02, [(0.0, zt + 0.44), (0.05, zt + 0.47), (0.12, zt + 0.53), (0.14, zt + 0.54), (0.14, zt + 0.60), (0.0, zt + 0.62)])
            prisma_lato(CG, *sorted((c - 1.15, c + 1.15)), [(-0.02, AI - 0.10), (0.03, AI - 0.09), (0.05, AI - 0.03), (0.05, AI + 0.02), (-0.02, AI + 0.03)])


def loggia_nobile(D):
    corsa(CG, [(-6.2, -0.4), (-6.2, 0.0), (3.95, 0.0), (3.95, -0.02)], [(0.0, 5.00), (0.05, 5.02), (0.08, 5.10), (0.13, 5.13), (0.13, 5.22), (0.10, 5.27), (0.0, 5.29)], -0.3)
    k = (ZI - 0.24 - ZL) / 3.0
    for x in COL:
        lathe(CG, x, -0.25, ZL, [(h * k, r) for h, r in ((0.0, 0.235), (0.07, 0.24), (0.12, 0.215), (0.15, 0.185), (0.19, 0.178), (2.66, 0.155), (2.69, 0.180), (2.73, 0.180), (2.76, 0.158), (2.85, 0.160), (2.90, 0.190), (2.97, 0.225), (3.00, 0.225))], seg=16)
        q = [(x - 0.22, -0.47), (x - 0.22, -0.03), (x + 0.22, -0.03), (x + 0.22, -0.47)]
        chiuso(CG, q, [(0.0, ZI - 0.27), (0.02, ZI - 0.25), (0.02, ZI - 0.18), (0.05, ZI - 0.14), (0.06, ZI - 0.06), (0.03, ZI - 0.01), (0.0, ZI)])
        lontano_tornito(CG, x, -0.25, [(ZL, 0.2), (ZI - 0.3, 0.16), (ZI, 0.28)], 6)
    for x in (LOG[0][0] - LOG[0][1], LOG[2][0] + LOG[2][1]):  # mezze colonne contro le spalle
        s = 1 if x < 0 else -1
        lathe(CG, x + s * 0.03, -0.12, ZL, [(h * k, r) for h, r in ((0.0, 0.20), (0.12, 0.20), (0.18, 0.165), (2.68, 0.150), (2.76, 0.165), (2.90, 0.19), (2.98, 0.215))], seg=12)
        q = [(x - 0.16, -0.32), (x - 0.16, 0.02), (x + 0.16, 0.02), (x + 0.16, -0.32)]
        chiuso(CG, q, [(0.0, ZI - 0.27), (0.02, ZI - 0.25), (0.02, ZI - 0.18), (0.05, ZI - 0.14), (0.06, ZI - 0.06), (0.0, ZI)])
    for c, w in LOG:                                       # ghiere a due fasce
        for e0, e1, d in ((-0.01, 0.075, 0.030), (0.075, 0.165, 0.055)):
            i, e = arc(c, w + e0, ZI, ZA + e0, 14), arc(c, w + e1, ZI, ZA + e1, 14)
            for j in range(14):
                prisma(CG, [i[j], e[j], e[j + 1], i[j + 1]][::-1], -0.02, d)
        # volta: più larga e più alta dell'arco, scende sui peducci
        a = arc(c, 1.39, ZI, ZA + 0.26, 14)
        prisma(IN, [(c + 1.41, 10.2), (c - 1.41, 10.2), (c - 1.41, ZI)] + a[::-1] + [(c + 1.41, ZI)], -2.22, -0.49)
    for x in COL + [LOG[2][0] + LOG[2][1] + 0.10, LOG[0][0] - LOG[0][1] - 0.10]:      # chiavi di ferro in croce sopra i capitelli
        for s in LAT:
            nastro(RU, [(x - 0.06, ZI + 0.24 - s * 0.13), (x + 0.06, ZI + 0.24 + s * 0.13)], 0.045, 0.02, 0.06)
    for x in COL:                                          # peducci e tiranti
        tube(FE, (x, ZI + 0.04, -0.3), (x, ZI + 0.04, -2.2), 0.018, seg=5)
        prisma_lato(CG, x - 0.16, x + 0.16, [(-2.22, ZI - 0.37), (-2.12, ZI - 0.32), (-2.02, ZI - 0.12), (-2.0, ZI), (-2.22, ZI)])
    # fondo: porta con l'iscrizione e il busto nel timpano spezzato, due finestre con la grata (foto c7 e c2)
    with retro(DR):
        w, zt = 0.575, 7.18
        box(LE, PO - w - 0.02, PO + w + 0.02, ZL, zt + 0.02, -0.30, -0.22)
        for s in LAT:
            for z0, z1 in ((5.42, 6.15), (6.27, 7.05)):
                box(LP, *sorted((PO + s * 0.07, PO + s * 0.50)), z0, z1, -0.23, -0.20)
        U = lambda e, h: [(PO - w - e, ZL), (PO - w - e, h), (PO + w + e, h), (PO + w + e, ZL)]
        cornice(CG, U(0.0, zt), U(0.28, zt + 0.26), -0.02, 0.07)
        cornice(CG, U(0.19, zt + 0.18), U(0.28, zt + 0.26), 0.0, 0.12)
        box(CG, PO - 0.95, PO + 0.95, zt + 0.26, 7.94, -0.02, 0.06)
        rng = np.random.default_rng(7)
        for r in range(3):                                 # iscrizione che nelle foto non si legge: solo i solchi
            x = PO - 0.84
            while x < PO + 0.78:
                l = rng.uniform(0.07, 0.20)
                box(PT, x, x + l, 7.815 - 0.13 * r, 7.84 - 0.13 * r, 0.05, 0.062)
                x += l + rng.uniform(0.02, 0.05)
        mensola(CG, PO - 1.02, PO + 1.02, 0.04, [(0.0, 7.92), (0.05, 7.94), (0.13, 8.04), (0.18, 8.05), (0.18, 8.14), (0.21, 8.20), (0.0, 8.22)])
        for s in LAT:
            g = curva([(s * 1.20 + PO, 8.24), (s * 0.95 + PO, 8.68), (s * 0.52 + PO, 9.02)], 5)
            nastro(CG, g if s > 0 else g[::-1], 0.13, -0.02, 0.24)
        prisma(PT, [(PO - 1.10, 8.20), (PO + 1.10, 8.20), (PO + 0.90, 8.62), (PO + 0.50, 8.96), (PO - 0.50, 8.96), (PO - 0.90, 8.62)], -0.02, 0.05)
        posa(CG, D["scudo"], PO, 8.58, 0.05, 1.45)
        for c, w in ((-3.16, 0.54), (2.75, 0.56)):
            box(BU, c - w - 0.01, c + w + 0.01, ZL + 0.02, 7.58, -0.22, -0.14)
            U = lambda e, h: [(c - w - e, ZL), (c - w - e, h), (c + w + e, h), (c + w + e, ZL)]
            cornice(CG, U(0.0, 7.57), U(0.17, 7.74), -0.02, 0.055)
            mensola(CG, c - w - 0.12, c + w + 0.12, 0.02, [(0.0, 7.80), (0.04, 7.82), (0.09, 7.88), (0.10, 7.94), (0.0, 7.96)])
            for j in range(7):
                x = c - w + 2 * w * (j + 0.5) / 7
                box(RU, x - 0.007, x + 0.007, ZL, 7.57, -0.10, -0.088)
            for j in range(13):
                z = ZL + 0.10 + 0.175 * j
                box(RU, c - w, c + w, z - 0.007, z + 0.007, -0.10, -0.088)


def logge_est(D):
    for fila_, za, zc in ((LE1, 7.86, 8.40), (LE1, 11.45, 11.89), (BAS, 3.42, 3.95)):
        for c, w in fila_:
            for e0, e1, d in ((0.0, 0.07, 0.025), (0.07, 0.15, 0.045)):
                i, e = arc(c, w + e0, za, zc + e0, 12), arc(c, w + e1, za, zc + e1, 12)
                for k in range(12):
                    prisma(CG, [i[k], e[k], e[k + 1], i[k + 1]][::-1], -0.02, d)
    for c0, c1 in ((12.465, 0.31), (15.095, 0.31), (17.58, 0.16), (9.98, 0.16)):      # capitelli piatti dei pilastri
        for z in (7.81, 11.40):
            mensola(CG, c0 - c1, c0 + c1, 0.0, [(0.0, z - 0.10), (0.025, z - 0.09), (0.045, z - 0.02), (0.045, z + 0.04), (0.0, z + 0.05)])
    with retro(DR):
        for x0, x1, z0, z1 in ((10.30, 11.38, 5.40, 7.10), (13.42, 14.58, 5.40, 7.10)):
            box(VT, x0, x1, z0, z1, -0.20, -0.14)
            for a, b, p, q in ((x0, x0 + 0.09, z0, z1), (x1 - 0.09, x1, z0, z1), ((x0 + x1) / 2 - 0.05, (x0 + x1) / 2 + 0.05, z0, z1), (x0, x1, z1 - 0.09, z1), (x0, x1, z0, z0 + 0.12)):
                box(TE, a, b, p, q, -0.15, -0.09)


def mostra(mat, x0, x1, z0, z1, e, d, davanzale=True):
    """cornice liscia attorno a una finestra del lato giardino, con davanzale e cappello."""
    U = lambda k: [(x0 - k, z0), (x0 - k, z1 + k), (x1 + k, z1 + k), (x1 + k, z0)]
    cornice(mat, U(0.0), U(e), -0.02, d)
    cornice(mat, U(e * 0.65), U(e), 0.0, d + 0.03)
    if davanzale:
        mensola(mat, x0 - e, x1 + e, 0.0, [(0.0, z0 - 0.24), (0.04, z0 - 0.22), (0.07, z0 - 0.12), (0.12, z0 - 0.10), (0.13, z0), (0.0, z0 + 0.01)])


def finestre_giardino():
    def vetri(x0, x1, z0, z1, d, traverse=1):
        box(VT, x0 - 0.01, x1 + 0.01, z0 - 0.01, z1 + 0.01, d - 0.05, d)
        m = (x0 + x1) / 2
        for a, b, p, q in [(x0, x0 + 0.07, z0, z1), (x1 - 0.07, x1, z0, z1), (m - 0.04, m + 0.04, z0, z1), (x0, x1, z0, z0 + 0.08), (x0, x1, z1 - 0.08, z1)] + [(x0, x1, z0 + (z1 - z0) * k / (traverse + 1) - 0.02, z0 + (z1 - z0) * k / (traverse + 1) + 0.02) for k in range(1, traverse + 1)]:
            box(TE, a, b, p, q, d - 0.01, d + 0.05)
    mostra(CG, 4.40, 5.20, 9.84, 10.74, 0.09, 0.03)
    vetri(4.40, 5.20, 9.84, 10.80, -0.28, 0)
    mostra(CG, 8.60, 9.57, 7.49, 9.23, 0.13, 0.05)
    vetri(8.60, 9.57, 7.49, 9.23, -0.30, 2)
    mensola(CG, 8.44, 9.68, 0.02, [(0.0, 9.42), (0.05, 9.44), (0.10, 9.52), (0.12, 9.53), (0.12, 9.59), (0.0, 9.61)])
    vetri(8.86, 9.28, 5.15, 5.65, -0.26, 0)
    mostra(CG, 6.60, 7.55, 2.53, 4.36, 0.18, 0.05)
    vetri(6.60, 7.55, 2.53, 4.36, -0.32, 2)
    box(BU, 6.69, 7.41, 0.12, 0.61, -0.31, -0.22)
    for x0, z0, x1, z1 in ((3.42, 2.92, 3.78, 1.95), (4.53, 2.80, 4.68, 1.94)):               # paletti dei tiranti
        nastro(RU, [(x0, z0), (x1, z1)], 0.045, 0.02, 0.07)
    tube(RU, (3.50, 2.62, 0.09), (4.85, 2.26, 0.09), 0.016, seg=5)
    with retro(DR):                                        # a est, sul muro più indietro
        mostra(CG, 19.82, 20.94, 11.35, 12.45, 0.22, 0.05)
        mostra(CG, 19.97, 21.20, 6.00, 6.94, 0.10, 0.03, False)
        vetri(19.97, 21.20, 6.00, 6.94, -0.20, 0)
        prisma_lato(CG, 18.05, 22.3, [(-0.02, 8.66), (0.10, 8.68), (0.12, 8.76), (-0.02, 8.80)])


def corpo(D):
    """muri di dietro, fianchi, attico senza tetto a est, tetti di coppi."""
    with retro(DR):
        c, w = (E0 + E1) / 2, (E1 - E0) / 2
        b = [(-XO, -1.0), (E0 - 0.3, -1.0), (E0 - 0.3, 4.9), (E1 + 0.3, 4.9), (E1 + 0.3, -1.9), (-XE, -1.9), (-XE, 13.0), (5.05, 13.0), (5.05, 13.16), (0.0, 15.27), (-5.05, 13.16), (-5.05, 11.0), (-XO, 11.0)]
        f = [(rett(PO - 0.575, PO + 0.575, ZL, 7.18), -0.30), (rett(-3.70, -2.62, ZL, 7.57), -0.20), (rett(2.19, 3.31, ZL, 7.57), -0.20), (rett(10.30, 11.38, 5.40, 7.10), -0.22), (rett(13.42, 14.58, 5.40, 7.10), -0.22),
             (rett(13.0, 14.02, 11.36, 12.42), None), (rett(6.6, 7.62, 11.27, 12.33), None), (rett(19.82, 20.94, 11.35, 12.45), None), (rett(19.97, 21.20, 6.00, 6.94), -0.22)]
        solido(MG, b, f, -0.55, 0.0)
        for s in LAT:
            a = [(s * 5.30, 13.10), (0.0, 15.30), (0.0, 15.40), (s * 5.30, 13.20)]
            prisma(CG, a if s > 0 else a[::-1], -0.60, 0.12)
        prisma_lato(CG, -5.15, 5.15, [(-0.02, 12.95), (0.05, 12.97), (0.10, 13.05), (0.12, 13.06), (0.12, 13.13), (-0.02, 13.16)])
        prisma_lato(CG, 5.05, -XE, [(-0.55, 13.0), (-0.02, 12.82), (0.05, 12.84), (0.10, 12.92), (0.14, 12.93), (0.14, 13.0), (0.0, 13.03), (-0.55, 13.04)])
        prisma_lato(CG, -XO, -5.05, [(-0.02, 10.82), (0.05, 10.84), (0.10, 10.92), (0.14, 10.93), (0.14, 11.0), (0.0, 11.03), (-0.55, 11.04), (-0.55, 10.9)])
    box(MU, XE, XE + 0.6, -0.6, 13.0, DR + 0.5, -0.85)
    box(MV, XO - 0.6, XO, -0.6, 13.0, DR + 0.5, -0.85)
    # attico a est: pavimento, muri di spina, stanze scoperte, lucernari
    box(TR, XE + 0.5, -4.9, 9.95, 10.30, DR + 0.5, -0.85)
    for x0, x1, d0, d1, z in ((-19.1, -18.6, -13.6, -0.9, 12.6), (-25.4, -19.0, -7.75, -7.25, 12.6), (-5.55, -5.05, -13.6, -0.9, 13.12)):
        box(MU, x0, x1, 10.2, z, d0, d1)
        box(SP, x0 - 0.04, x1 + 0.04, z - 0.02, z + 0.06, d0, d1)
    for x, d in ((-13.6, -4.2), (-11.0, -6.4)):
        box(TR, x - 0.75, x + 0.75, 10.2, 10.62, d - 0.75, d + 0.75)
        box(VT, x - 0.62, x + 0.62, 10.60, 10.68, d - 0.62, d + 0.62)
    # tetto a capanna sul corpo di mezzo e muretti ai lati
    box(MU, 5.05, 5.50, 10.6, 13.12, -13.6, -0.9)
    for s in LAT:
        prisma(CX, [(s * 5.42, 13.03), (0.0, 15.17), (0.0, 15.27), (s * 5.42, 13.13)][::s], DR + 0.5, -0.70)
    prisma(CX, giro(0.0, 15.25, 0.13, 0.10, 8), DR + 0.45, -0.70)
    # tre campate basse di coppi, l'ultima con le falde verso la strada e verso il giardino
    for v0, m, v1 in ((5.45, 8.0, 11.6), (11.6, 14.2, 17.5)):
        prisma(CX, [(v0, 10.8), (v1, 10.8), (v1, 10.95), (m, 11.72), (v0, 10.95)], DR + 0.3, -1.7)
        prisma(CX, giro(m, 11.72, 0.12, 0.09, 8), DR + 0.3, -1.7)
    prisma_lato(CY, 17.5, XO - 0.55, [(DR + 0.3, 10.9), (-1.7, 10.9), (-1.7, 11.25), (-4.4, 11.8), (-10.6, 11.7), (DR + 0.3, 11.0)])
    box(TR, 5.4, XO - 0.5, 10.6, 11.0, -1.8, -0.85)


# ---- ala vecchia, muro e torre --------------------------------------------------------------------------------------------------------------------------------
def ala(D):
    F, B = -3.80, -3.10                                    # muro di sopra; muro sotto la guardiola e muro vecchio, piu' avanti (foto it)
    solido(MV, rett(XO, 32.2, -0.6, 10.0), [(rett(26.3, 27.02, 7.20, 7.85), F - 0.45), (rett(29.9, 30.55, 7.55, 8.65), F - 0.05)], F - 0.70, F)
    box(BU, 26.29, 27.03, 7.19, 7.86, F - 0.46, F - 0.40)
    solido(MV, rett(XO, 29.76, -0.6, 4.90), [(rett(27.52, 28.46, -0.3, 2.69), B - 0.40)], F - 0.1, B)
    box(LE, 27.50, 28.48, -0.3, 2.70, B - 0.42, B - 0.33)
    box(CR, 27.40, 28.60, 2.69, 2.90, B - 0.3, B + 0.02)
    box(CR, 27.42, 28.56, -0.4, 0.06, B - 0.35, B + 0.05)
    box(MV, 31.6, 32.2, -0.6, 10.0, -8.9, F - 0.7)
    box(MV, XO, 32.2, -0.6, 10.0, -8.9, -8.4)
    box(TR, XO, 31.7, 9.6, 9.95, -8.5, F - 0.6)
    pl = [(XO - 0.05, F), (32.2, F), (32.2, -8.9)]
    corsa(CR, pl, [(0.0, 9.78), (0.04, 9.79), (0.04, 9.89), (0.10, 9.90), (0.15, 9.98), (0.15, 10.05), (0.0, 10.08)], -0.4)
    fila(pl, 0.035, 0.125, dente(CR, 9.80, 9.885, 0.055))
    # quello che resta della loggia sopra la cornicetta: pilastrini e muro spezzato
    for x0, x1, z in ((24.1, 24.75, 12.1), (25.55, 25.85, 11.5), (26.75, 27.2, 11.2), (28.1, 28.4, 10.75)):
        box(MV, x0, x1, 10.0, z, F - 0.55, F - 0.06)
    box(CR, 24.70, 25.60, 11.40, 11.62, F - 0.58, F - 0.02)
    rovina(MV, 24.1, 32.2, 10.0, F - 0.58, F - 0.02, [0.30, 0.22, 0.42, 0.28, 0.55, 0.35, 0.20, 0.48, 0.30, 0.62, 0.40, 0.25])
    # guardiola su sette mensole, tre feritoie
    a, b, g = XO, 29.7, -2.65
    fe = [(24.62, 6.02, 0.30), (26.62, 6.05, 0.30), (29.05, 6.02, 0.30)]
    solido(MV, rett(a, b, 4.98, 6.55), [(rett(x, x + w, z, z + 0.42), g - 0.25) for x, z, w in fe], g - 0.30, g)
    for x, z, w in fe:
        box(BU, x - 0.01, x + w + 0.01, z - 0.01, z + 0.43, g - 0.26, g - 0.20)
    box(MV, a, b, 4.98, 5.25, F - 0.02, g - 0.28)
    with ovest(b):
        solido(MV, rett(-g + 0.0, -F + 0.1, 4.98, 6.55), [(rett(-g + 0.10, -g + 0.36, 6.02, 6.44), -0.25)], -0.30, 0.0)
        box(BU, -g + 0.09, -g + 0.37, 6.01, 6.45, -0.26, -0.20)
    corsa(CR, [(a - 0.05, g), (b, g), (b, F - 0.02)], [(0.0, 6.44), (0.05, 6.46), (0.09, 6.54), (0.16, 6.58), (0.20, 6.60), (0.20, 6.70), (0.0, 6.74)], -0.4)
    corsa(CR, [(a - 0.05, g), (b, g), (b, F - 0.02)], [(0.0, 4.86), (0.03, 4.87), (0.09, 4.93), (0.11, 4.94), (0.11, 5.02), (0.0, 5.05)], -0.4)
    box(MV, a, b, 4.80, 4.99, F - 0.02, g)
    box(PR, a, b - 0.05, 6.70, 6.76, F - 0.02, g + 0.05)
    rovina(MV, a, b, 6.70, g - 0.32, g + 0.02, [0.07, 0.04, 0.11, 0.05, 0.09, 0.14, 0.06, 0.10])
    for k in range(7):
        x = 24.35 + 0.858 * k
        prisma_lato(CR, x - 0.12, x + 0.12, [(B - 0.05, 4.46), (B + 0.12, 4.47), (B + 0.21, 4.54), (B + 0.23, 4.62), (g - 0.10, 4.65), (g - 0.02, 4.71), (g + 0.02, 4.82), (B - 0.05, 4.82)])
    # muro più vecchio, a destra, con la cima mangiata
    box(MN, 29.75, 36.5, -0.6, 5.06, F - 0.6, B)
    box(MN, 29.75, 36.5, 5.05, 6.62, F - 0.6, B - 0.07)
    prisma_lato(CR, 29.76, 36.5, [(B - 0.10, 4.98), (B + 0.03, 5.0), (B + 0.03, 5.05), (B - 0.10, 5.12)])
    rovina(MN, 29.75, 36.5, 6.60, F - 0.55, B - 0.08, [0.16, 0.24, 0.20, 0.32, 0.28, 0.36, 0.25, 0.30, 0.18, 0.12, 0.05])
    box(MT, 35.9, 36.5, -0.6, 5.8, -13.9, F - 0.5)
    box(MT, XO, 36.5, -1.0, 5.8, -13.9, -13.3)
    box(TR, XO, 36.0, 5.2, 5.5, -13.4, F - 0.55)


def rovina(mat, x0, x1, z, d0, d1, alti):
    """cima di muro mangiata dal tempo: conci di altezze diverse."""
    n = len(alti)
    for i, h in enumerate(alti):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        s = 0.05 * math.sin(i * 2.4)
        box(mat, a, b, z - 0.03, z + h, d0 + max(0, s), d1 + min(0, s))


CT, RT = (60.3, -2.8), 2.9                                 # torre tonda all'angolo: centro e raggio


def muro_torre(D):
    """camminamento fra due parapetti e torre tonda sventrata verso il palazzo (foto c8)."""
    x0, x1, zw = 36.45, 58.2, 5.15
    box(MT, x0, x1, -0.6, zw, -6.2, -3.95)
    box(GH, x0, x1, zw - 0.02, zw + 0.03, -5.85, -4.30)
    for d0, d1, f in ((-4.32, -3.93, 0.0), (-6.22, -5.83, 1.7)):
        n = 26
        for i in range(n):
            a = x0 + (x1 - 0.6 - x0) * i / n
            h = 0.52 + 0.09 * math.sin(i * 1.9 + f)
            box(MT, a, a + (x1 - 0.6 - x0) / n - 0.03 * (i % 3), zw - 0.02, zw + h, d0, d1)
    cx, cd = CT
    n = 28
    base = [(cx + RT * math.cos(2 * math.pi * k / n), cd + RT * math.sin(2 * math.pi * k / n)) for k in range(n)]
    scultura.lastra(MT, base[::-1] if False else base, -0.6, zw)
    scultura.lastra(GH, [(cx + 2.2 * math.cos(2 * math.pi * k / 16), cd + 2.2 * math.sin(2 * math.pi * k / 16)) for k in range(16)], zw - 0.02, zw + 0.03)
    # guscio sopra il camminamento: intero verso la strada, a scalini verso il palazzo
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        m = (a0 + a1) / 2
        t = abs(((m - math.radians(205) + math.pi) % (2 * math.pi)) - math.pi)      # 205° = verso il camminamento
        if t < 0.42:
            continue
        h = zw + min(3.05, 0.9 + (t - 0.42) * 2.6) if m < math.radians(205) else zw + min(2.75, 1.1 + (t - 0.42) * 2.2)
        q = [(cx + r * math.cos(a), cd + r * math.sin(a)) for r, a in ((RT, a0), (RT, a1), (RT - 0.75, a1), (RT - 0.75, a0))]
        scultura.lastra(MT, q, zw - 0.03, h)
        if t > 1.15:
            q = [(cx + r * math.cos(a), cd + r * math.sin(a)) for r, a in ((RT + 0.07, a0), (RT + 0.07, a1), (RT - 0.75, a1), (RT - 0.75, a0))]
            scultura.lastra(CR, q, h - 0.02, h + 0.24)
            if k % 3:
                q = [(cx + r * math.cos(a), cd + r * math.sin(a)) for r, a in ((RT - 0.02, a0), (RT - 0.02, a1), (RT - 0.62, a1), (RT - 0.62, a0))]
                scultura.lastra(MT, q, h + 0.22, h + 0.32 + 0.20 * abs(math.sin(k * 1.7)))


# ---- cortile --------------------------------------------------------------------------------------------------------------------------------------
Q0, Q1, QD, GC = -7.5, 8.63, 11.7, -1.35                               # cortile: lato ovest, lato est, fondo, asse del cancello (ascisse del giardino)


@contextmanager
def alzato(h):
    """disegna h metri più in alto."""
    prima = kit.P
    kit.P = lambda x, z, d: prima(x, z + h, d)
    yield
    kit.P = prima


ZB = -1.50                                                 # la balaustra è misurata da qui: poi si alza col cortile


def balaustro_tornito(x, d):
    z0, k = -0.03, 1.46
    p = [(0.0, 0.095), (0.05, 0.098), (0.075, 0.075), (0.15, 0.058), (0.24, 0.072), (0.32, 0.112), (0.355, 0.118), (0.375, 0.085), (0.40, 0.118), (0.435, 0.118), (0.46, 0.076), (0.52, 0.074), (0.62, 0.100), (0.70, 0.106), (0.735, 0.072), (0.76, 0.098), (0.785, 0.072), (0.87, 0.100), (0.93, 0.088), (1.0, 0.040)]
    lathe(BA, x, d, z0, [(h * k, r) for h, r in p[:: 1]], seg=8)


def tratto(x0, x1, campate, capi=(1, 1)):
    """un tratto di balaustra col filo di dentro a d = 0 (in fuori verso il cortile): muro, punte di diamante, balaustri, corrimano."""
    box(MG, x0, x1, ZB - 0.3, -0.85, -0.50, 0.0)
    box(BA, x0, x1, -0.86, -0.05, -0.48, -0.015)
    box(BA, x0, x1, -0.09, 0.0, -0.50, 0.03)
    n = max(2, round((x1 - x0) / 0.265))
    e = (x1 - x0) / n / 2
    for z, lato, alto in ((-0.72, 0.125, 0.12), (-0.45, 0.125, 0.12), (-0.215, 0.10, 0.08)):
        punte(BA, x0 + e, x1 - e, z, -0.012, n, lato, alto)
    corsa(BA, [(x0, 0.0), (x1, 0.0)], [(0.02, 1.44), (0.05, 1.45), (0.05, 1.50), (0.01, 1.54), (0.01, 1.70), (0.06, 1.76), (0.09, 1.78), (0.09, 1.88), (0.04, 1.92)], -0.54)
    m = (x1 - x0) / campate
    for i in range(campate + 1):
        c = x0 + m * i
        if i in (0, campate):
            if not capi[0 if i == 0 else 1]:
                continue
            c += 0.12 if i == 0 else -0.12
        box(BA, c - 0.12, c + 0.12, -0.02, 1.46, -0.36, -0.10)
        punte(BA, 0.10, 1.34, c, -0.10, 7, 0.10, 0.07, True)
    for i in range(campate):
        a, b = x0 + m * i + (0.12 if i or not capi[0] else 0.24), x0 + m * (i + 1) - (0.12 if i < campate - 1 or not capi[1] else 0.24)
        k = max(2, round((b - a) / 0.345))
        for j in range(k):
            balaustro_tornito(a + (b - a) * (j + 0.5) / k, -0.24)
    lontana(BA, rett(x0, x1, 1.46, 1.90), -0.5, 0.05)


def cortile(D):
    with retro():
        # chianche, bordo di prato e ghiaia che copre lo scalino del terreno
        prisma_lato(CH, Q0, Q1, [(-2.3, ZC - 0.3), (QD, ZC - 0.3), (QD, ZC), (-2.3, ZC)])
        box(CH, E0, E1, ZC - 0.3, ZC, -3.6, -2.2)
        for x0, x1, d0, d1 in ((-11.3, Q0 - 0.45, -2.2, QD + 4.1), (Q1 + 0.45, 12.8, 0.0, QD + 4.1), (Q0 - 0.45, GC - 1.35, QD + 0.45, QD + 4.1), (GC + 1.35, Q1 + 0.45, QD + 0.45, QD + 4.1), (GC - 1.35, GC + 1.35, QD + 2.45, QD + 6.0)):
            box(GH if d1 == QD + 6.0 else PR, x0, x1, -0.35, 0.03, d0, d1)
    with piano(-GC, YF - DA, -1.0, 0.0):
        with alzato(ZC - ZB):
            cancello(D)
        scalini()
    # le tre ali della balaustra: il piano guarda il cortile
    with alzato(ZC - ZB):
        with piano(0.0, YF - DA + QD, 1.0, 0.0):           # fondo: guarda la facciata, ascissa = x (ovest positivo)
            tratto(-Q1, -GC - 1.12, 4, (1, 1))
            tratto(-GC + 1.12, -Q0, 3, (1, 1))
        with ovest(-Q1):                                   # lato est
            tratto(-DA, -DA + QD, 5, (1, 0))
        with est(-Q0):                                     # lato ovest: arriva fino al muro del palazzo
            tratto(DA - QD, DR, 6, (0, 1))
        with retro():
            for x in (Q1 + 0.25, Q0 - 0.25):               # dadi d'angolo
                box(BA, x - 0.27, x + 0.27, ZB - 0.3, 1.93, QD - 0.02, QD + 0.52)
                box(BA, x - 0.30, x + 0.30, 1.93, 2.0, QD - 0.05, QD + 0.55)
            chiocciola(BA, Q1 + 0.22, 2.08, 0.17, 0.03, 0.18, 1, 1.4, 0.26)


def cancello(D):
    """portale del cancello: lesene a punte di diamante, trabeazione, stemma fra due volute; fuori, cinque gradini risalgono al giardino."""
    d0, d1 = QD - 0.10, QD + 0.55
    for s in LAT:
        a, b = sorted((s * 0.75, s * 1.12))
        box(BA, a, b, ZB - 0.3, 2.42, d0 + 0.02, d1 - 0.02)
        box(BA, a - 0.05, b + 0.05, ZB - 0.3, ZB + 0.32, d0 - 0.05, d1 + 0.03)
        with piano(-GC, YF - DA + d0 + 0.02, 1.0, 0.0):
            punte(BA, ZB + 0.55, 2.15, -s * 0.935, 0.0, 10, 0.125, 0.09, True)
            mensola(BA, *sorted((-s * 0.75, -s * 1.12)), 0.0, [(0.0, 2.26), (0.03, 2.28), (0.06, 2.36), (0.06, 2.42), (0.0, 2.43)])
    box(BA, -1.12, 1.12, 2.42, 2.80, d0 + 0.02, d1 - 0.02)
    chiuso(BA, [(-1.12, d0), (-1.12, d1), (1.12, d1), (1.12, d0)], [(0.0, 2.78), (0.03, 2.80), (0.05, 2.86), (0.13, 2.92), (0.14, 3.02), (0.10, 3.06)])
    box(BA, -0.75, 0.75, ZB - 0.3, ZB + 0.14, d0 - 0.18, d1)
    with piano(-GC, YF - DA + d0 + 0.10, 1.0, 0.0):
        for s in LAT:
            pts = curva([(s * 0.98, 3.10), (s * 0.74, 3.16), (s * 0.52, 3.28), (s * 0.36, 3.42)], 3)
            nastro(BA, pts if s > 0 else pts[::-1], 0.16, -0.32, 0.0)
            chiocciola(BA, s * 0.95, 3.19, 0.14, -0.33, 0.02, s, 1.3, 0.28)
        prisma(BA, [(-0.78, 3.04), (0.78, 3.04), (0.50, 3.24), (0.30, 3.42), (-0.30, 3.42), (-0.50, 3.24)], -0.28, -0.04)
        posa(BA, D["scudo"], 0.0, 3.62, -0.10, 1.35)
        for s in LAT:                                      # battenti di ferro, aperti verso il giardino
            pass
    for s in LAT:
        with (ovest(-GC - s * 0.70) if s > 0 else est(-GC - s * 0.70)):
            u = 1 if s > 0 else -1
            c0 = -DA + d1
            tg = lambda t: u * (c0 + t)
            for t in np.linspace(0.03, 0.70, 7):
                tube(FE, (tg(t), ZB + 0.18, 0.0), (tg(t), 2.20, 0.0), 0.011, seg=5)
            for z in (ZB + 0.22, ZB + 1.25, 1.35, 2.12):
                a, b = sorted((tg(0.02), tg(0.72)))
                box(FE, a, b, z - 0.018, z + 0.018, -0.012, 0.012)


def scalini():
    """dal cancello al giardino: cinque gradini fra due muretti, nel terreno."""
    d1 = QD + 0.55
    for k in range(5):
        box(CH, -1.0, 1.0, ZC - 0.3, ZC + 0.14 + 0.178 * (k + 1), d1 + 0.28 * k + 0.10, QD + 2.5)
    box(CH, -1.0, 1.0, ZC - 0.3, ZC + 0.14, d1 - 0.05, d1 + 0.2)
    for s in LAT:
        a, b = sorted((s * 1.0, s * 1.36))
        box(MG, a, b, ZC - 0.3, 0.16, d1 - 0.05, QD + 2.5)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for a, b in ((XE, -PW), (PW, XO)):
            box(MU, a, b, -0.6, 13.0, -0.9, 0.0)
        box(MU, -PW, PW, 3.6, 13.0, -0.9, 0.0)
        box(MU, XE, -E1, -0.6, 13.0, DR, -0.9)
        box(MU, -E0, XO, -0.6, 11.5, DR, -0.9)
        prisma(MU, [(-E1, 3.3), (-E0, 3.3), (-E0, 13.1), (0.0, 15.3), (-E1, 13.1)], DR, -0.9)
        anta_ = box(LE, -PW, 0.0, 0.0, 3.6, -0.52, -0.42)
        box(LE, 1.02, 1.15, 0.0, 3.0, -1.85, -0.85)
        for a, b in ((2.0, 0.0), (0.0, -1.4), (-1.4, -10.8), (-10.8, DR)):
            prisma_lato(CH, -7.0 if a > 0 else -3.5, 7.4 if a > 0 else 4.3, [(a, rampa(a) - 0.4), (a, rampa(a)), (b, rampa(b)), (b, rampa(b) - 0.4)])
        for s in LAT:
            box(CR, s * 1.66 - 0.3, s * 1.66 + 0.3, -0.4, 4.5, 0.62, 1.22)
            a, b = sorted((s * 1.15, s * 2.05))
            box(CR, a, b, -0.4, 4.5, 0.0, 0.2)
        box(CO, -2.2, 2.2, 4.5, 5.30, 0.0, 1.45)
        for a, b, c, d in ((-2.25, 2.25, 1.05, 1.38), (-2.25, -1.95, 0.0, 1.1), (1.95, 2.25, 0.0, 1.1)):
            box(CO, a, b, 5.3, 6.03, c, d)
        for z0, z1, o in ((11.8, 12.6, 0.3), (12.6, 13.05, 0.6)):
            box(CO, XE - o, XO + o, z0, z1, -0.2, o)
        # ala, guardiola, muro, torre
        box(MV, XO, 32.2, -0.6, 10.1, -8.9, -3.8)
        box(MV, XO, 36.5, -0.6, 5.8, -13.9, -3.8)
        box(MV, 29.75, 36.5, -0.6, 6.85, -4.4, -3.12)
        box(MV, XO, 29.75, -0.6, 4.9, -3.9, -3.1)
        box(MV, XO, 29.7, 4.5, 6.7, -3.9, -2.6)
        box(MT, 36.4, 58.2, -0.6, 5.18, -6.2, -3.95)
        for d0, d1 in ((-4.32, -3.93), (-6.22, -5.83)):
            box(MT, 36.4, 57.6, 5.1, 5.7, d0, d1)
        cx, cd = CT
        scultura.lastra(MT, [(cx + RT * math.cos(math.pi * k / 6), cd + RT * math.sin(math.pi * k / 6)) for k in range(12)], -0.6, 5.18)
        for k in range(-3, 6):
            a0, a1 = math.pi * k / 6, math.pi * (k + 1) / 6
            scultura.lastra(MT, [(cx + r * math.cos(a), cd + r * math.sin(a)) for r, a in ((RT, a0), (RT, a1), (RT - 0.7, a1), (RT - 0.7, a0))], 5.1, 7.9)
        with retro():
            box(MG, -6.2, E0, -2.0, ZL, -2.2, 0.0)
            box(MG, -6.2, -4.43, ZL, 10.7, -2.2, 0.0)
            box(MG, E1 + 0.1, 9.75, -2.0, 11.05, -2.2, 0.0)
            box(MG, E0, E1 + 0.1, 3.55, ZL, -3.2, 0.0)
            box(MG, -4.43, E1 + 0.1, 8.7, 10.7, -2.2, 0.0)
            box(MG, 9.75, 23.6, -2.0, 5.38, -2.2, 0.0)
            box(MG, 9.75, 18.0, 5.35, 12.5, -2.2, 0.0)
            for a, b in ((E0, -2.42), (1.77, E1)):
                box(MG, a, b, -2.0, 3.6, -3.15, -2.45)
            box(CH, Q0, Q1, ZC - 0.3, ZC, -2.3, QD + 0.1)
            for a, b, c, d in ((Q1, Q1 + 0.5, 0.0, QD + 0.5), (Q0 - 0.5, Q0, -2.2, QD + 0.5), (Q0, GC - 0.75, QD, QD + 0.5), (GC + 0.75, Q1, QD, QD + 0.5)):
                box(BA, a, b, ZC - 0.3, 2.42, c, d)
            box(BA, GC - 1.1, GC + 1.1, 2.9, 3.9, QD, QD + 0.5)
            for a, b, c, d in ((-11.3, Q0 - 0.45, -2.2, QD + 4.1), (Q1 + 0.45, 12.8, 0.0, QD + 4.1), (Q0 - 0.45, GC - 1.35, QD + 0.45, QD + 4.1), (GC + 1.35, Q1 + 0.45, QD + 0.45, QD + 4.1), (GC - 1.35, GC + 1.35, QD + 2.45, QD + 6.0)):
                box(PR, a, b, -0.35, 0.03, c, d)
            prisma_lato(CH, GC - 1.0, GC + 1.0, [(QD + 0.0, ZC - 0.3), (QD + 2.5, ZC - 0.3), (QD + 2.5, 0.03), (QD + 0.4, ZC + 0.10), (QD - 0.2, ZC)])
            for s in LAT:
                a, b = sorted((GC + s * 1.0, GC + s * 1.36))
                box(MG, a, b, ZC - 0.3, 0.16, QD + 0.5, QD + 2.5)
    solo_urto(f)


# ---- texture -----------------------------------------------------------------------------------------------------------------------------------
def conci(nome, corsi, tinte, seme, n=256, malta=1.05, giunto=0.45, largo=(26, 52), sporco=0.0, colature=0.0, macchie=0.10):
    """filari di pietra leccese: ogni concio col suo tono, giunti stretti, macchie larghe; sporco = nero dei licheni, colature = righe d'acqua."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    t, bordo, tinte = np.ones((n, n, 3)), np.zeros((n, n), bool), np.array(tinte)
    passi = np.round(np.linspace(0, n, corsi + 1)).astype(int)
    for z0, z1 in zip(passi, passi[1:]):
        tagli = np.cumsum(rng.integers(largo[0], largo[1], 24))
        lim, gira = [0, *tagli[tagli < n - 14].tolist(), n], int(rng.integers(0, n))
        for a, b in zip(lim, lim[1:]):
            xx = (x + gira) % n
            q = (y >= z0) & (y < z1) & (xx >= a) & (xx < b)
            t[q] = tinte[rng.integers(0, len(tinte))] * rng.uniform(0.980, 1.018)
            bordo |= q & ((xx == a) | (y == z0))
    k = 1 - macchie / 2 + macchie * nebbia(rng, n, 1.7)
    t *= np.stack((k ** 0.8, k, k ** 1.15), -1)
    t[bordo] = t[bordo] * (1 - giunto) + giunto * malta * np.array((0.90, 0.875, 0.84))
    if sporco:
        v = np.clip((nebbia(rng, n, 1.25) - (1 - sporco)) * 1.9, 0, 1)[..., None] * 0.42
        t = t * (1 - v) + v * np.array((0.62, 0.62, 0.62))
    if colature:
        righe = np.repeat(nebbia(rng, n, 1.0)[:1], n, 0) * 0.7 + 0.3 * nebbia(rng, n, 1.8)
        t *= (1 - colature * np.clip((righe - 0.62) * 3, 0, 1))[..., None]
    t *= 1 + rng.uniform(-0.03, 0.03, (n, n))[..., None]
    t[rng.random((n, n)) < 0.004] *= 0.90
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t, 0, 1), FILE)


def coppi(nome, lungo_x, seme, n=128):
    """file di coppi: canali scuri, dorsi chiari, ogni coppo col suo colore."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    u, w = (y, x) if lungo_x else (x, y)                   # u attraverso le file, w lungo la pendenza
    file_, pezzi = 9, 5
    f = u * file_ / n
    onda = np.cos((f % 1 - 0.5) * math.pi) ** 0.8
    r = (f.astype(int), ((w * pezzi / n + (f.astype(int) % 2) * 0.5) % pezzi).astype(int))
    tono = rng.uniform(0.82, 1.14, (file_, pezzi))[r]
    caldo = rng.uniform(-0.06, 0.06, (file_, pezzi))[r]
    t = (0.55 + 0.50 * onda) * tono * (0.92 + 0.16 * nebbia(rng, n, 1.2))
    giunto = ((w * pezzi / n + (f.astype(int) % 2) * 0.5) % 1) < 0.10
    t = np.where(giunto, t * 0.80, t)
    c = np.array(kit.COLORS[nome]) * np.stack((t * (1 + caldo), t, t * (1 - caldo)), -1)
    return salva(nome, np.clip(c, 0, 1), FILE)


def lastre(nome, seme, n=256):
    """chianche del cortile, con l'erba nelle giunte."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    t, bordo = np.ones((n, n, 3)), np.zeros((n, n), bool)
    passi = np.round(np.linspace(0, n, 9)).astype(int)
    for z0, z1 in zip(passi, passi[1:]):
        tagli = np.cumsum(rng.integers(28, 58, 14))
        lim, gira = [0, *tagli[tagli < n - 20].tolist(), n], int(rng.integers(0, n))
        for a, b in zip(lim, lim[1:]):
            xx = (x + gira) % n
            q = (y >= z0) & (y < z1) & (xx >= a) & (xx < b)
            t[q] = rng.uniform(0.86, 1.08) * np.array((1.0, rng.uniform(0.98, 1.01), rng.uniform(0.93, 1.02)))
            bordo |= q & ((xx - a < 2) | (y - z0 < 2))
    t[bordo] *= 0.72
    v = np.clip((nebbia(rng, n, 1.6) - 0.72) * 4, 0, 1)[..., None] * 0.45
    t = t * (1 - v) + v * np.array((0.74, 0.86, 0.55))
    t *= (0.94 + 0.12 * nebbia(rng, n, 1.0))[..., None]
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t, 0, 1), FILE)


CREMA = ((1.0, 1.0, 1.0), (1.005, 1.0, 0.990), (0.990, 0.985, 0.980), (1.0, 0.988, 0.968), (0.985, 0.985, 0.988))
ORO = ((1.0, 1.0, 1.0), (1.01, 1.0, 0.97), (0.985, 0.975, 0.955), (1.015, 1.015, 1.025), (0.965, 0.945, 0.905))


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, YF), (1.0, YF))
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    muro_facciata()
    for c, t in FIN:
        finestra(D, c, t)
    porta_balcone(D)
    aperture_minori()
    cornicione()
    portale(D)
    androne(D)
    lato_giardino(D)
    corpo(D)
    ala(D)
    muro_torre(D)
    cortile(D)
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((MU, MG, MV, VT, LE, CX, CY, CH, PR, GH, TR, BU))
    ob["lod1_via"] = ",".join((TE, LP, LT, FE, RU))
    if not bozza:
        def tieni(p):                                      # androne e arcone si vedono da dentro
            return -4.6 < p[0] < 5.0 and 0.0 < p[1] - YF < 16.5 and p[2] < 5.0
        cortile_ = [(x, YF - DA + y, ZC + 1.7) for x in (-7.5, 0.0, 6.0) for y in (3.0, 9.5)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9, tieni=tieni, occhi=cortile_))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1636, {
        CO: r(0.07, 0.0), CG: r(0.08, 0.001), SC: r(0.05, 0.0), SP: r(0.12, 0.02), LT: r(0.05, 0.0), IN: r(0.10, 0.004), BU: r(0.05, 0.0), LE: r(0.14, 0.0), LP: r(0.14, 0.0), TE: r(0.10, 0.0), VT: r(0.12, 0.0), FE: r(0.10, 0.0),
        RU: r(0.20, 0.02), TR: r(0.07, 0.01), BA: r(0.10, 0.01), PR: r(0.12, 0.05), GH: r(0.12, 0.05), CR: r(0.10, 0.004), PT: r(0.10, 0.0)})
    img[MU] = conci(MU, 18, CREMA, 3, colature=0.03, macchie=0.07)
    img[MG] = conci(MG, 16, ORO, 5, giunto=0.40, macchie=0.08)
    img[IN] = conci(IN, 13, ORO[:3], 6, giunto=0.30)
    img[MV] = conci(MV, 17, ORO, 9, giunto=0.35, sporco=0.36, colature=0.08)
    img[MN] = conci(MN, 13, ORO, 17, giunto=0.30, sporco=0.50, colature=0.06)
    img[MT] = conci(MT, 14, ORO, 13, giunto=0.30, sporco=0.38, colature=0.10)
    img[CX], img[CY] = coppi(CX, True, 4), coppi(CY, False, 8)
    img[CH] = lastre(CH, 21)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
