"""
Chiesa dell'Immacolata a Casarano, dietro il giardino su Via Roma: facciata color crema fra due pilastri ionici, cornicione coi coppi, frontone a volute
con statue e vasi, finestra mistilinea, portale di pietra chiara; accanto l'edificio basso con la scaletta, dietro il corpo largo e la conchiglia.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md; pezzi comuni in facciata.py.

    blender -b Modelli/casarano_immacolata.blend --python Modelli/casarano_immacolata.py [-- bozza]
    blender -b Modelli/casarano_immacolata.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto di tre quarti con la macchina ricostruita (Tools/sorgenti/casarano_immacolata/misure.json), carta e foto aerea. Stime: LEGGIMI.md.
"""
import math
import os
import sys

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facciata as F  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import scultura  # noqa: E402
from facciata import FONDO, LAT, anello, arco, box, cornice, corsa, crosta, disco, fascia, intonaco, lastra, lato, pietra, prisma, rett, solido, tetto, tra, tube  # noqa: E402
from statue import filo, foglia  # noqa: E402

MU, IN, BA, CO, PO, ZO, CP, OR, ST, MD, ME, PV, PS, BU, VB, VE, FE, GL, GR, TE, CN, D1, D2, SG = F.prepara("casarano_immacolata", "casarano_im_", "cim_", {
    "muro": ((0.800, 0.732, 0.650), 6.0), "fianchi": ((0.805, 0.725, 0.640), 6.0), "basso": ((0.770, 0.692, 0.605), 6.0), "cornici": ((0.820, 0.765, 0.685), 2.0),
    "portale": ((0.810, 0.778, 0.722), 1.6), "zoccolo": ((0.700, 0.668, 0.612), 2.0), "coppi": ((0.500, 0.450, 0.375), 1.2), "orli": ((0.330, 0.300, 0.265), 1.2),
    "statue": ((0.500, 0.462, 0.400), 1.2), "madonna": ((0.560, 0.385, 0.340), 0.9), "medaglione": ((0.625, 0.605, 0.580), 1.4), "porta": ((0.245, 0.185, 0.155), 1.0),
    "portina": ((0.330, 0.170, 0.110), 1.0), "buio": ((0.070, 0.062, 0.055), 1.0), "velo_blu": ((0.050, 0.190, 0.400), 1.6), "vetri": ((0.250, 0.285, 0.310), 1.4),
    "ferro": ((0.085, 0.080, 0.085), 0.5), "globi": ((0.900, 0.900, 0.880), 0.5), "gradini": ((0.560, 0.545, 0.510), 1.6), "tetti": ((0.700, 0.680, 0.630), 4.0),
    "conchiglia": ((0.800, 0.775, 0.720), 5.0), "dipinto_a": ((0.620, 0.560, 0.470), 1.2), "dipinto_b": ((0.620, 0.560, 0.470), 1.2), "sguanci": ((0.780, 0.655, 0.510), 4.0)}, ("cornici", "portale"))

# ---- misure (z dal selciato davanti alla porta) --------------------------------------------------------------------------------------------------
W, WI, EP, PD = 4.215, 3.467, 0.207, -0.72                  # mezza facciata, filo interno dei pilastri, sporgenza, profondità sul fianco
ZC, ZT = 8.46, 10.05                                        # sopra il capitello, sotto i coppi
AX, AT = 0.09, 0.02                                         # portale e finestra stanno 9 cm a destra del mezzo, il frontone quasi in asse
XF, DF, HF = 4.17, -13.05, 10.25                            # fianchi: filo, fondo, gronda
WD, ZD, DD = 0.87, 3.46, -0.14                              # porta
PAN = (2.415, 5.25, 0.385, 0.525)                           # pannelli dipinti: asse, mezzo, metà lati
FI = [(0.0, 8.57), (0.26, 8.545), (0.48, 8.45), (0.48, 8.33), (0.53, 8.20), (0.57, 8.10), (0.625, 7.98), (0.625, 7.66), (0.55, 7.50), (0.49, 7.34), (0.475, 7.20), (0.475, 7.00), (0.42, 6.96),
      (0.39, 6.84), (0.31, 6.74), (0.17, 6.665), (0.0, 6.64)]
FO = [(0.0, 8.78), (0.30, 8.77), (0.80, 8.76), (0.82, 8.40), (0.82, 8.25), (0.83, 8.10), (0.85, 7.98), (0.85, 7.66), (0.82, 7.50), (0.75, 7.36), (0.70, 7.22), (0.69, 7.00), (0.60, 6.94),
      (0.56, 6.74), (0.45, 6.56), (0.25, 6.44), (0.0, 6.40)]


def specchia(m):
    """contorno chiuso dalla metà destra (dall'alto in basso), antiorario."""
    return [(-x, z) for x, z in m] + [(x, z) for x, z in m[::-1]][1:-1]


PIL = [(WI, 0.0), (WI, EP), (W, EP), (W, PD)]               # pianta di un pilastro, metà destra


def muri():
    b = [(-W + 0.02, FONDO), (W - 0.02, FONDO), (W - 0.02, 9.95), (-W + 0.02, 9.95)]
    fori = [(rett(*tra(s, PAN[0] - PAN[2], PAN[0] + PAN[2]), PAN[1] - PAN[3], PAN[1] + PAN[3]), -0.035) for s in LAT]
    solido(MU, b, fori + [([(x + AX, z) for x, z in specchia(FI)], None), (rett(AX - WD - 0.02, AX + WD + 0.02, FONDO + 0.4, ZD + 0.02), None)], -0.50, 0.0)
    for s, m in zip(LAT, (D1, D2)):
        x, z, a, c = s * PAN[0], *PAN[1:]
        prisma(m, rett(x - a + 0.001, x + a - 0.001, z - c + 0.001, z + c - 0.001), -0.05, -0.024)
        box(MU, *tra(s, WI, W), FONDO, 9.60, PD, EP)
        corsa(ZO, lato([(WI - 0.145, 0.0), (WI - 0.145, EP + 0.12), (W + 0.12, EP + 0.12), (W + 0.12, PD - 0.12)], s), [(0.0, FONDO), (0.0, 0.62), (-0.02, 0.66), (-0.10, 0.73)], -0.30)
        x0, x1 = sorted((s * 1.215 + AX, s * (WI - 0.10)))
        corsa(ZO, [(x0, 0.0), (x1, 0.0)], [(0.11, FONDO), (0.11, 0.50), (0.13, 0.52), (0.13, 0.57), (0.05, 0.63), (0.0, 0.66)], -0.10)


def capitelli():
    for s in LAT:
        p = lato(PIL, s)
        corsa(CO, p, [(0.0, 7.88), (0.030, 7.90), (0.040, 7.935), (0.030, 7.97), (0.0, 7.985)], -0.05)
        corsa(CO, p, [(0.0, 8.08), (0.022, 8.09), (0.022, 8.14), (0.055, 8.19), (0.085, 8.27), (0.085, 8.31)], -0.05)
        corsa(CO, p, [(0.085, 8.30), (0.125, 8.32), (0.125, 8.38), (0.165, 8.405), (0.165, 8.445), (0.145, 8.465), (0.0, 8.48)], -0.05)
        for k in range(7):                                   # ovoli fra le volute
            x = s * (WI + 0.10 + k * (W - WI - 0.20) / 6)
            scultura.posa(CO, scultura.scolpisci("cim_ovolo", [("u", (0, 0, 0), (0.030, 0.045, 0.030))], 0.012, 60, 1), x, 8.235, EP + 0.075)
        for x, v in ((WI - 0.13, -1), (W + 0.10, 1)):        # volute e rotoli verso il muro
            x, v = s * x, s * v
            scultura.chiocciola(CO, x, 8.18, 0.122, EP + 0.02, EP + 0.185, v, 1.7, 0.27)
            disco(CO, x, 8.18, 0.100, EP + 0.02, EP + 0.145, 14)
            fondo = 0.0 if v * s < 0 else PD
            for a, b, q0, q1 in ((EP + 0.10, (EP + fondo) / 2, 0.112, 0.082), ((EP + fondo) / 2, fondo, 0.082, 0.112)):
                tube(CO, (x, 8.18, a), (x, 8.18, b), q0, q1, 12)
    # il pezzo d'architrave sopra il capitello continua come fascia sul muro
    f = [(0.0, 8.44), (0.045, 8.445), (0.045, 8.52), (0.060, 8.53), (0.060, 8.70), (0.080, 8.71), (0.080, 8.83), (0.110, 8.86), (0.140, 8.885), (0.140, 8.945), (0.0, 8.98)]
    for s in LAT:
        cornice(CO, lato([(1.0, 0.0), (WI - 0.03, 0.0), (WI - 0.03, EP), (W, EP), (W, PD)], s), f, -0.05, 0.03)


CORN = [(0.0, 9.44), (0.022, 9.45), (0.022, 9.50), (0.075, 9.535), (0.125, 9.56), (0.125, 9.60), (0.155, 9.62), (0.180, 9.70), (0.235, 9.77), (0.290, 9.80), (0.290, 9.83), (0.330, 9.84), (0.330, 9.93), (0.350, 9.95), (0.350, 9.985), (0.0, 10.0)]
PIC = [(-W, PD - 0.48), (-W, EP), (-WI, EP), (-WI, 0.0), (WI, 0.0), (WI, EP), (W, EP), (W, PD - 0.48)]


def cornicione():
    cornice(CO, PIC, CORN, -0.35, 0.04)
    for k in range(3):                                       # gronda alla romana: tre file di coppi sfalsate
        F.gronda(CP, PIC, 9.945 + 0.085 * k, 0.365 + 0.012 * k, lungo=0.20 if k < 2 else 0.42, scende=0.0 if k < 2 else 0.06, sfasa=0.5 * (k % 2))
    lastra(OR, [(x, d) for x, d in scultura.scosta(PIC, 0.33)] + [(W - 0.4, -0.30), (-W + 0.4, -0.30)], 9.96, 10.145)
    box(MU, -W + 0.05, W - 0.05, 9.60, 10.15, -0.80, -0.02)
    crosta(CP, [[(-W, 10.13, 0.28), (W, 10.13, 0.28)], [(-W, 10.32, -0.16), (W, 10.32, -0.16)]], [[(-W, 10.0, 0.28), (W, 10.0, 0.28)], [(-W, 10.0, -0.16), (W, 10.0, -0.16)]])


TIM = [(1.93, 10.10), (1.905, 10.78), (1.77, 11.10), (1.57, 11.43), (1.29, 11.81), (1.04, 12.14), (0.76, 12.44), (0.62, 12.585), (0.48, 12.625), (0.36, 12.54), (0.31, 12.36), (0.0, 12.36)]


def frontone():
    dv, dr = -0.17, -0.52
    with F.spostato(AT):
        prisma(MU, TIM[:-1] + [(-x, z) for x, z in TIM[:-1][::-1]], dr, dv)
        box(MU, -0.30, 0.30, 10.10, 12.40, dr - 0.02, dv + 0.035)            # risalto di mezzo, coi piedi della statua
        corsa(OR, [(-0.30, dr), (-0.30, dv + 0.035), (0.30, dv + 0.035), (0.30, dr)], [(0.0, 12.33), (0.035, 12.34), (0.055, 12.40), (0.055, 12.48), (0.0, 12.51)], -0.30)
        for s in LAT:                                        # cresta scura e riccioli
            g = [(s * x, z) for x, z in TIM[1:-2]]
            scultura.nastro(OR, g if s < 0 else g[::-1], 0.055, dr - 0.04, dv + 0.055)
            scultura.chiocciola(OR, s * 0.50, 12.51, 0.150, dr, dv + 0.09, s, 1.4, 0.30)
            disco(OR, s * 0.50, 12.51, 0.105, dr, dv + 0.05, 14)
            for x, z, r in ((1.235, 12.07, 0.155), (2.085, 10.91, 0.160)):
                scultura.chiocciola(ST, s * x, z, r, dr, dv + 0.10, s, 1.5, 0.30)
                disco(ST, s * x, z, r * 0.74, dr, dv + 0.06, 14)
            scultura.posa(ST, _palmetta(), s * 1.60, 11.36, -0.33, 1.0, s)
        g = [(0.50 * math.cos(t) * (1 + 0.035 * math.cos(8 * t)), 11.52 + 0.45 * math.sin(t) * (1 + 0.035 * math.cos(8 * t))) for t in (2 * math.pi * k / 24 for k in range(24))]
        prisma(ME, g, dv, dv + 0.055)
        anello(MU, g, [(x * 1.09, 11.52 + (z - 11.52) * 1.09) for x, z in g], [(0, dv + 0.04), (0, dv + 0.085), (0.5, dv + 0.10), (1, dv + 0.07), (1, dv)])
        corsa(MU, [(-0.36, dv), (-0.36, dv + 0.05), (0.36, dv + 0.05), (0.36, dv)], [(0.0, 10.94), (0.03, 10.95), (0.05, 11.0), (0.05, 11.04), (0.0, 11.07)], -0.05)


def _palmetta():
    """ciuffo di foglie a ventaglio, tozzo, piegato verso fuori."""
    q = [("u", (0.02, 0.05, 0), (0.10, 0.09, 0.12))]
    for k in range(5):
        a = math.radians(82 - 27 * k)
        for d, r in ((-0.09, 0.9), (0.0, 1.0), (0.09, 0.9)):
            q += [("c", (0.03, 0.05, d * 0.6), (0.03 + 0.26 * r * math.cos(a), 0.05 + 0.26 * r * math.sin(a), d), 0.040, 0.030)]
    return scultura.scolpisci("cim_palmetta", q, 0.0135, 760, 1)


def _angelo():
    """angelo in piedi con le ali chiuse sulle spalle: figura consumata, alta un metro."""
    q = [("t", (0, 0.0, 0), (0, 0.34, 0.0), 0.165, 0.135), ("t", (0, 0.32, 0), (0, 0.62, 0.0), 0.135, 0.105), ("u", (0, 0.66, 0), (0.135, 0.075, 0.085)), ("c", (0, 0.66, 0.01), (0, 0.78, 0.02), 0.045, 0.04),
         ("u", (0, 0.855, 0.03), (0.062, 0.080, 0.066)), ("u", (0, 0.875, 0.00), (0.074, 0.078, 0.066)), ("c", (-0.13, 0.66, 0.02), (-0.13, 0.47, 0.09), 0.045, 0.038), ("c", (-0.13, 0.47, 0.09), (0.02, 0.56, 0.16), 0.036, 0.026),
         ("c", (0.13, 0.66, 0.02), (0.14, 0.47, 0.08), 0.045, 0.038), ("c", (0.14, 0.47, 0.08), (0.03, 0.58, 0.16), 0.036, 0.026), ("b", (0, 0.02, 0), (0.19, 0.03, 0.15))]
    for s in LAT:
        q += [("u", (s * 0.135, 0.60, -0.10), (0.085, 0.20, 0.050), s * 0.25), ("u", (s * 0.150, 0.38, -0.11), (0.080, 0.27, 0.042), s * -0.12), ("u", (s * 0.105, 0.78, -0.09), (0.070, 0.075, 0.045), s * 0.5)]
    for x, a in ((-0.09, 0.02), (-0.03, -0.02), (0.035, 0.015), (0.09, -0.015)):
        q += filo([(x + a, 0.03, 0.135), (x, 0.25, 0.130), (x * 0.7, 0.48, 0.105)], 0.020, 0.010)
    return scultura.scolpisci("cim_angelo", q, 0.0125, 2400, 1)


def _velata():
    """figura seduta col capo velato e il manto largo."""
    q = [("t", (0, 0.0, 0.02), (0, 0.34, 0.03), 0.265, 0.205), ("u", (0.03, 0.36, 0.08), (0.200, 0.105, 0.150)), ("t", (-0.02, 0.32, -0.03), (-0.01, 0.64, -0.02), 0.165, 0.105), ("u", (-0.01, 0.64, -0.02), (0.155, 0.080, 0.095)),
         ("c", (-0.01, 0.66, 0.0), (0.0, 0.76, 0.02), 0.05, 0.045), ("u", (0.0, 0.815, 0.035), (0.058, 0.076, 0.062)), ("u", (-0.01, 0.825, -0.005), (0.086, 0.095, 0.082)), ("u", (-0.02, 0.70, -0.055), (0.115, 0.155, 0.065)),
         ("c", (-0.15, 0.62, 0.0), (-0.17, 0.43, 0.10), 0.050, 0.040), ("c", (-0.17, 0.43, 0.10), (0.02, 0.42, 0.20), 0.038, 0.028), ("c", (0.13, 0.62, 0.0), (0.18, 0.44, 0.08), 0.050, 0.040), ("c", (0.18, 0.44, 0.08), (0.05, 0.50, 0.17), 0.038, 0.028),
         ("b", (0, 0.02, 0.01), (0.25, 0.03, 0.22))]
    for x, a in ((-0.17, 0.05), (-0.09, -0.03), (-0.01, 0.03), (0.08, -0.02), (0.16, 0.03)):
        q += filo([(x + a, 0.03, 0.235), (x, 0.20, 0.235), (x * 0.8, 0.36, 0.215)], 0.024, 0.012)
    q += filo([(-0.09, 0.80, 0.03), (-0.13, 0.66, 0.07), (-0.08, 0.52, 0.13), (0.06, 0.45, 0.18)], 0.018, 0.022) + filo([(0.08, 0.80, 0.03), (0.11, 0.66, 0.07), (0.06, 0.54, 0.12)], 0.018, 0.020)
    return scultura.scolpisci("cim_velata", q, 0.0125, 2400, 1)


def _madonna():
    """la Madonna in cima: braccia alzate, manto che si gonfia a sinistra."""
    q = [("t", (0, 0.0, 0), (0, 0.45, 0), 0.165, 0.125), ("t", (0, 0.43, 0), (0, 0.72, 0), 0.125, 0.10), ("u", (0, 0.74, 0), (0.13, 0.07, 0.08)), ("c", (0, 0.74, 0.01), (0, 0.85, 0.02), 0.042, 0.038),
         ("u", (0, 0.915, 0.03), (0.055, 0.075, 0.060)), ("u", (0, 0.925, -0.005), (0.072, 0.085, 0.070)), ("u", (-0.02, 0.76, -0.04), (0.125, 0.13, 0.065)), ("u", (-0.115, 0.36, -0.02), (0.105, 0.24, 0.10), 0.10),
         ("c", (-0.12, 0.74, 0.0), (-0.22, 0.71, 0.04), 0.045, 0.036), ("c", (-0.22, 0.71, 0.04), (-0.35, 0.82, 0.07), 0.034, 0.018), ("c", (0.12, 0.74, 0.0), (0.18, 0.88, 0.02), 0.045, 0.036), ("c", (0.18, 0.88, 0.02), (0.13, 1.10, 0.04), 0.033, 0.017),
         ("u", (0, 0.03, 0), (0.20, 0.06, 0.17))]
    for x, a in ((-0.10, 0.03), (-0.045, -0.02), (0.01, 0.02), (0.06, -0.01), (0.11, 0.015)):
        q += filo([(x + a, 0.05, 0.140), (x, 0.28, 0.130), (x * 0.75, 0.52, 0.105), (x * 0.6, 0.68, 0.085)], 0.020, 0.009)
    q += filo([(-0.10, 0.72, 0.07), (-0.02, 0.55, 0.115), (0.10, 0.42, 0.115), (0.15, 0.30, 0.05)], 0.022, 0.016)
    return scultura.scolpisci("cim_madonna", q, 0.0120, 3200, 1)


def vaso(x, d, z):
    """vaso a spicchi con la fiamma a pigna."""
    n = 32
    prof = [(0.0, 0.12, 0), (0.05, 0.12, 0), (0.08, 0.085, 0), (0.17, 0.155, 1), (0.28, 0.235, 1), (0.40, 0.285, 1), (0.50, 0.270, 1), (0.60, 0.170, 1), (0.66, 0.100, 0), (0.70, 0.125, 0), (0.73, 0.125, 0)]
    v = [F.kit.P(x + r * (1 - 0.115 * k * (i % 2)) * math.cos(t), z + h, d + r * (1 - 0.115 * k * (i % 2)) * math.sin(t)) for h, r, k in prof for i, t in ((i, 2 * math.pi * i / n) for i in range(n))]
    F.kit.add(ST, v, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n][::-1] for j in range(len(prof) - 1) for i in range(n)] + [[(len(prof) - 1) * n + i for i in range(n)], list(range(n))[::-1]])
    q = [("u", (0, 0.11, 0), (0.115, 0.125, 0.115)), ("u", (0.02, 0.27, 0), (0.085, 0.10, 0.085)), ("c", (0, 0.30, 0), (0.0, 0.44, 0.0), 0.06, 0.018)]
    for k in range(5):
        t = 2 * math.pi * k / 5
        q += [("c", (0.06 * math.cos(t), 0.20, 0.06 * math.sin(t)), (0.115 * math.cos(t + 0.5), 0.36, 0.115 * math.sin(t + 0.5)), 0.036, 0.012)]
    scultura.posa(ST, scultura.scolpisci("cim_fiamma", q, 0.0125, 620, 1), x, z + 0.72, d)


def cima():
    scultura.posa(MD, _madonna(), 0.05, 12.50, -0.32, 1.03)
    for x, z, figura in ((-3.90, 10.83, _velata), (-2.77, 10.81, None), (2.90, 10.85, None), (3.82, 10.88, _angelo)):
        box(CP, x - 0.21, x + 0.21, 10.0, z - 0.04, -0.42, 0.0)            # dado, da terra nascosto dai coppi
        box(OR, x - 0.24, x + 0.24, z - 0.06, z + 0.01, -0.45, 0.03)
        if figura:
            scultura.posa(ST, figura(), x, z, -0.21, 1.0)
        else:
            vaso(x, -0.21, z)


def finestra():
    with F.spostato(AX):
        i, o = specchia(FI), specchia(FO)
        anello(CO, i, o, [(0.0, -0.32), (0.0, 0.050), (0.22, 0.055), (0.28, 0.080), (0.55, 0.085), (0.62, 0.110), (0.88, 0.110), (1.0, 0.075), (1.0, -0.02)])
        prisma(VB, specchia([(x + (0.03 if x > 0 else 0.0), z + (0.03 if z > 8 else -0.03 if z < 7 else 0.0)) for x, z in FI]), -0.34, -0.27)
        prisma(CO, [(-0.80, 8.74), (0.80, 8.74), (0.80, 8.86), (0.52, 8.88), (0.26, 8.97), (0.0, 9.0), (-0.26, 8.97), (-0.52, 8.88), (-0.80, 8.86)], -0.02, 0.070)
        # cimasa che sale al centro
        pl = [(-0.82, -0.02), (-0.82, 0.07), (-0.55, 0.07)] + [(-0.55 + 1.10 * k / 14, 0.07) for k in range(1, 14)] + [(0.55, 0.07), (0.82, 0.07), (0.82, -0.02)]
        dz = [0.0, 0.0, 0.0] + [0.125 * math.sin(math.pi * k / 14) ** 0.9 for k in range(1, 14)] + [0.0, 0.0, 0.0]
        _cimasa(pl, dz)
        q = [("u", (0, 0.0, 0.05), (0.085, 0.13, 0.06)), ("u", (-0.05, 0.12, 0.05), (0.055, 0.05, 0.05)), ("u", (0.05, 0.12, 0.05), (0.055, 0.05, 0.05)), ("u", (0, 0.15, 0.06), (0.05, 0.055, 0.055)), ("u", (0, -0.13, 0.07), (0.05, 0.05, 0.05))]
        for x in (-0.055, 0.0, 0.055):
            q += filo([(x * 0.5, -0.14, 0.11), (x, 0.0, 0.125), (x * 1.4, 0.12, 0.10)], 0.012, 0.016)
        scultura.posa(CO, scultura.scolpisci("cim_mensola", q, 0.0095, 620, 1), 0.0, 8.68, 0.06)
        for s in LAT:                                        # riccioli ai lati e in fondo
            scultura.chiocciola(CO, s * 0.875, 7.53, 0.062, 0.0, 0.085, s, 1.3, 0.34)
            scultura.nastro(CO, [(s * 0.86, 7.48), (s * 0.80, 7.36), (s * 0.755, 7.22), (s * 0.74, 7.05)][::s], [0.05, 0.05, 0.04, 0.02][::s], 0.0, 0.060)
            box(CO, *tra(s, 0.50, 0.70), 6.72, 6.98, 0.0, 0.060)
            corsa(CO, lato([(0.48, 0.0), (0.48, 0.06), (0.71, 0.06), (0.71, 0.0)], s), [(0.0, 6.90), (0.025, 6.92), (0.045, 6.965), (0.045, 6.99), (0.0, 7.01)], -0.04)
            scultura.chiocciola(CO, s * 0.085, 6.285, 0.072, 0.0, 0.075, s, 1.4, 0.32)
            scultura.nastro(CO, [(s * 0.40, 6.51), (s * 0.24, 6.42), (s * 0.13, 6.365)][::s], [0.045, 0.055, 0.05][::s], 0.0, 0.070)


def _cimasa(pl, dz):
    prof = [(0.0, 8.83), (0.030, 8.84), (0.045, 8.875), (0.085, 8.895), (0.100, 8.90), (0.100, 8.935), (0.135, 8.95), (0.165, 8.985), (0.165, 9.01), (0.0, 9.03)]
    g = prof + [(-0.06, 9.03), (-0.06, 8.83)]
    L = [scultura.scosta(pl, o) for o, _ in g]
    n = len(g)
    v = [F.kit.P(L[j][i][0], g[j][1] + dz[i], L[j][i][1]) for i in range(len(pl)) for j in range(n)]
    F.kit.add(CO, v, [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(pl) - 1) for j in range(n)] + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]])


def portale():
    with F.spostato(AX):
        box(PV, -WD - 0.03, WD + 0.03, 0.02, ZD + 0.03, DD - 0.10, DD)
        for s in LAT:                                        # due battenti con tre specchi ciascuno
            for z0, z1 in ((0.18, 1.12), (1.26, 2.36), (2.50, ZD - 0.14)):
                box(PV, *tra(s, 0.10, WD - 0.10), z0, z1, DD - 0.01, DD + 0.022)
                for k in range(1, 5):
                    x = s * (0.10 + (WD - 0.20) * k / 5)
                    box(BU, x - 0.004, x + 0.004, z0 + 0.03, z1 - 0.03, DD, DD + 0.024)
        box(BU, -0.008, 0.008, 0.05, ZD, DD, DD + 0.012)
        i = [(WD, 0.0), (WD, 3.05), (WD, 3.06), (WD, ZD), (-WD, ZD), (-WD, 3.06), (-WD, 3.05), (-WD, 0.0)]
        o = [(1.21, 0.0), (1.21, 3.24), (1.38, 3.25), (1.38, 3.96), (-1.38, 3.96), (-1.38, 3.25), (-1.21, 3.24), (-1.21, 0.0)]
        fascia(F.fini(PO), i, o, [(0.0, DD - 0.02), (0.0, 0.040), (0.20, 0.045), (0.24, 0.065), (0.46, 0.070), (0.50, 0.095), (0.74, 0.100), (0.80, 0.125), (0.92, 0.130), (1.0, 0.110), (1.0, 0.0)])
        g = [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(i, o)] for t, d in ((0.0, DD), (0.0, 0.045), (1.0, 0.12), (1.0, 0.0))]
        scultura._LONTANO.append((PO, [F.kit.P(*p) for r in g for p in r], [[(j + 1) * 8 + k, (j + 1) * 8 + k + 1, j * 8 + k + 1, j * 8 + k] for j in range(3) for k in range(7)]))
        box(PO, -0.76, 0.76, 3.80, 4.02, 0.0, 0.155)         # lastra con la scritta consumata
        for k in range(14):
            if k % 5 != 3:
                x = -0.62 + k * 0.095
                box(OR, x, x + 0.010, 3.87, 3.95, 0.14, 0.157), box(OR, x, x + (0.045 if k % 3 else 0.020), 3.90 + 0.02 * (k % 2), 3.91 + 0.02 * (k % 2), 0.14, 0.157)
        for s in LAT:                                        # mensolette a ricciolo sotto le orecchie, basi degli stipiti
            for z, r in ((3.17, 0.070), (2.90, 0.050)):
                scultura.chiocciola(PO, s * 1.295, z, r, 0.0, 0.10, s, 1.3, 0.34)
            scultura.nastro(PO, [(s * 1.34, 3.12), (s * 1.31, 3.02), (s * 1.27, 2.93)][::s], [0.05, 0.05, 0.04][::s], 0.0, 0.085)
            box(PO, *tra(s, WD - 0.005, 1.23), 0.0, 0.22, -0.10, 0.140)
            box(PO, *tra(s, 0.80, 1.31), 4.22, 4.62, -0.02, 0.150)         # dadi col rilievo
            x = s * 1.055
            anello(PO, rett(x - 0.175, x + 0.175, 4.30, 4.54), rett(x - 0.21, x + 0.21, 4.265, 4.575), [(0, 0.14), (0, 0.170), (1, 0.170), (1, 0.14)])
            for v in LAT:
                scultura.chiocciola(PO, x + v * 0.085, 4.42, 0.075, 0.14, 0.172, v, 1.4, 0.30)
            disco(PO, x, 4.42, 0.030, 0.14, 0.180, 8)
        box(PO, -0.82, 0.82, 4.20, 4.62, -0.02, 0.085)
        p = lato([(0.0, 0.085), (0.76, 0.085), (0.76, 0.155), (1.34, 0.155), (1.34, 0.0)], 1)
        p = [(-x, d) for x, d in p[::-1]][:-1] + p[1:]
        cornice(PO, p, [(0.0, 3.99), (0.020, 4.0), (0.020, 4.05), (0.040, 4.06), (0.040, 4.11), (0.075, 4.14), (0.095, 4.19), (0.095, 4.235), (0.0, 4.27)], -0.07, 0.03)
        cornice(PO, p, [(0.0, 4.58), (0.020, 4.585), (0.035, 4.63), (0.080, 4.66), (0.110, 4.665), (0.110, 4.70), (0.150, 4.715), (0.150, 4.79), (0.180, 4.81), (0.225, 4.86), (0.225, 4.885)], -0.07, 0.035)
        corsa(ZO, p, [(0.0, 4.86), (0.232, 4.882), (0.240, 4.91), (0.225, 4.945), (0.0, 5.0)], -0.07)
        box(GR, -1.25, 1.25, FONDO, 0.05, -0.30, 0.18)


def lampade():
    """applique di ferro coi tre globi."""
    for s in LAT:
        x = s * 2.0 + AX
        disco(FE, x, 3.05, 0.115, -0.01, 0.035, 14), disco(FE, x, 3.05, 0.045, 0.0, 0.065, 10)
        for v in LAT:                                        # riccioli di ferro
            scultura.chiocciola(FE, x + v * 0.20, 3.27, 0.075, 0.075, 0.095, v, 1.4, 0.22)
            tube(FE, (x + v * 0.03, 3.07, 0.05), (x + v * 0.16, 3.205, 0.085), 0.011, 0.011, 5)
        for a, d, z in ((-0.27, 0.16, 3.52), (0.0, 0.34, 3.56), (0.27, 0.16, 3.52)):
            p = [(x, 3.06, 0.03), (x + a * 0.45, 3.00, d * 0.45), (x + a * 0.95, 3.10, d * 0.95), (x + a * 1.08, 3.27, d * 1.05), (x + a, z - 0.12, d)]
            for u, v in zip(p, p[1:]):
                tube(FE, u, v, 0.012, 0.012, 6)
            F.kit.lathe(FE, x + a, d, z - 0.13, [(0.0, 0.02), (0.02, 0.055), (0.045, 0.06)], seg=10)
            scultura.posa(GL, scultura.scolpisci("cim_globo", [("u", (0, 0, 0), (0.108, 0.108, 0.108))], 0.02, 150, 0), x + a, z + 0.01, d)


# ---- fianchi, corpi dietro e accanto -------------------------------------------------------------------------------------------------------------
FIN = ((3.55, 0.73, 6.60, 8.25), (9.60, 0.73, 6.60, 8.25))  # finestroni sul fianco: distanza dalla facciata, mezza luce, piede, imposta


def fianchi():
    for s in LAT:
        a, b = ((XF, 0.0), (XF, DF)) if s > 0 else ((-XF, DF), (-XF, 0.0))
        with ldn.lato(a, b) as m:
            x = lambda q: s * (q - m)                        # noqa: E731  distanza dalla facciata -> ascissa sul fianco
            solido(IN, rett(-m, m, FONDO, HF - 0.10), [(arco(x(c), r, z0, zi, 12), None) for c, r, z0, zi in FIN], -0.45, 0.0)
            for c, r, z0, zi in FIN:                         # sguanci giallini, il vetro in fondo
                a0, a1 = arco(x(c), r - 0.012, z0 + 0.012, zi, 12), arco(x(c), r + 0.02, z0 - 0.02, zi, 12)
                crosta(SG, [[(p, z, d) for p, z in a0 + a0[:1]] for d in (-0.44, 0.004)], [[(p, z, d) for p, z in a1 + a1[:1]] for d in (-0.44, -0.02)])
                prisma(VE, arco(x(c), r + 0.01, z0 - 0.01, zi, 12), -0.45, -0.40)
                for k in (-0.25, 0.25):
                    box(FE, x(c) + k - 0.018, x(c) + k + 0.018, z0, zi + 0.66, -0.41, -0.375)
                for z in (7.15, 7.70, 8.25):
                    box(FE, x(c) - r, x(c) + r, z - 0.018, z + 0.018, -0.41, -0.375)
            x0, x1 = sorted((x(1.21), x(-DF)))
            corsa(IN, [(x0, 0.0), (x1, 0.0)], [(0.0, 10.02), (0.020, 10.03), (0.020, 10.12)], -0.20)
            corsa(ZO, [(x0, 0.0), (x1, 0.0)], [(0.020, 10.10), (0.045, 10.12), (0.045, 10.18), (0.0, 10.26)], -0.20)
            y0, y1 = sorted((x(6.10), x(6.90)))
            box(IN, y0, y1, FONDO, 9.82, -0.05, 0.055)
            z0, z1 = sorted((x(0.84), x(-DF)))
            corsa(ZO, [(z0, 0.0), (z1, 0.0)], [(0.12, FONDO), (0.12, 0.64), (0.06, 0.72), (0.0, 0.74)], -0.10)
            tube(IN, (x(6.05), 0.5, 0.05), (x(6.05), 9.85, 0.05), 0.045, 0.045, 8)       # pluviale
    tetto(TE, -XF - 0.05, XF + 0.05, DF - 0.3, -0.45, HF - 0.02, 0.35)


ALTO = [(4.17, -12.95), (5.91, -13.03), (7.92, -15.0), (7.90, -20.6), (6.7, -22.1), (4.25, -22.2), (3.75, -24.7), (2.1, -26.1), (-2.1, -26.1), (-3.8, -24.7), (-3.9, -22.1), (-5.9, -22.1), (-7.5, -20.5), (-7.5, -15.0), (-5.9, -13.05), (-4.17, -12.95)]
BASSO = [(-7.9, -14.7), (0.0, -20.0), (4.0, -24.0), (3.42, -25.2), (3.26, -26.4), (3.36, -27.6), (4.05, -29.35), (4.95, -30.3), (-8.36, -30.28)]
OVEST = [(-4.20, 10.35), (-4.20, -12.62), (-7.38, -12.60), (-7.42, -14.08), (-7.98, -14.58), (-8.36, -30.28), (-12.38, -30.25), (-11.72, 10.38)]
ZALTO, ZBASSO, ZOV = 10.20, 5.0, 5.62


def _giro(p):
    return p[::-1] if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p


def blocco(mat, pianta, z, orlo, oz=0.12, sporge=0.10):
    """volume a pianta qualsiasi col tetto piano e il cordolo."""
    p = _giro(pianta)
    lastra(mat, p, FONDO, z)
    lastra(TE, scultura.scosta(p + p[:1], -0.25)[:-1], z - 0.05, z + 0.03)
    g = p[::-1] + [p[-1]]
    corsa(orlo, g, [(0.0, z - 0.06), (sporge * 0.6, z - 0.04), (sporge, z + 0.02), (sporge, z + oz), (0.0, z + oz + 0.04)], -0.25)


def finestrina(x, z0, w, h, telaio=0.13):
    """finestra semplice con la cornice e l'inferriata (posto e misure stimati)."""
    box(BU, x - w / 2, x + w / 2, z0, z0 + h, -0.05, 0.012)
    q = rett(x - w / 2, x + w / 2, z0, z0 + h)
    anello(CO, q, rett(x - w / 2 - telaio, x + w / 2 + telaio, z0 - telaio, z0 + h + telaio), [(0, 0.0), (0, 0.05), (1.0, 0.05), (1.0, -0.02)])
    for i in range(1, 4):
        box(FE, x - w / 2 + w * i / 4 - 0.012, x - w / 2 + w * i / 4 + 0.012, z0, z0 + h, 0.0, 0.034)
    for z in (z0 + h / 3, z0 + 2 * h / 3):
        box(FE, x - w / 2, x + w / 2, z - 0.012, z + 0.012, 0.0, 0.034)


def dietro():
    blocco(IN, ALTO, ZALTO, OR)
    blocco(IN, BASSO, ZBASSO, CO)
    with ldn.lato((4.17, -12.95), (5.91, -13.03)) as m:       # porticina sul giardino (rialzata: lì il terreno del gioco sale)
        c, z = 0.02, 0.92
        box(BU, c - 0.50, c + 0.50, z, z + 1.90, -0.05, 0.012)
        box(PV, c - 0.50, c + 0.02, z, z + 1.90, 0.0, 0.030)
        fascia(PO, [(c + 0.50, z), (c + 0.50, z + 1.90), (c - 0.50, z + 1.90), (c - 0.50, z)], [(c + 0.72, z), (c + 0.72, z + 2.12), (c - 0.72, z + 2.12), (c - 0.72, z)], [(0, 0.0), (0, 0.06), (0.5, 0.08), (1, 0.08), (1, 0.0)])
        corsa(PO, [(c - 0.74, 0.0), (c - 0.74, 0.08), (c + 0.74, 0.08), (c + 0.74, 0.0)], [(0.0, z + 2.10), (0.05, z + 2.13), (0.08, z + 2.19), (0.08, z + 2.23), (0.0, z + 2.27)], -0.05)
        box(GR, c - 0.75, c + 0.75, FONDO, z, -0.10, 0.30)
    with ldn.lato((7.92, -15.0), (7.90, -20.6)) as m:        # testata del braccio destro: finestrone come sul fianco (stimato)
        q = arco(0.0, 0.73, 6.60, 8.25, 12)
        prisma(VE, q, -0.05, 0.015)
        fascia(CO, q, arco(0.0, 0.92, 6.60, 8.25, 12), [(0.0, 0.0), (0.0, 0.07), (1.0, 0.07), (1.0, -0.02)])
        box(CO, -1.0, 1.0, 6.42, 6.60, -0.05, 0.12)
        for x in (-0.25, 0.25):
            box(FE, x - 0.018, x + 0.018, 6.60, 8.90, 0.0, 0.035)
        for z in (7.15, 7.70, 8.25):
            box(FE, -0.73, 0.73, z - 0.018, z + 0.018, 0.0, 0.035)
    with ldn.lato((5.2, -30.3), (-8.36, -30.28)) as m:
        for x in (-4.6, -1.5, 1.6, 4.7):
            finestrina(x, 2.35, 0.95, 1.35)
    # campaniletto a vela sulla giuntura, a sinistra: si vede solo dall'alto
    solido(MU, rett(-6.4, -1.4, 10.0, 12.55), [(arco(x, 0.52, 10.75, 11.55, 10), None) for x in (-5.35, -3.9, -2.45)], -15.25, -14.70)
    for d, w in ((-14.70, 1), (-15.25, -1)):
        corsa(CO, [(-6.45, d), (-1.35, d)][::w], [(0.0, 12.44), (0.06, 12.47), (0.11, 12.55), (0.11, 12.63), (-0.27, 12.74)], -0.27)
    for x in (-5.35, -3.9, -2.45):
        box(FE, x - 0.52, x + 0.52, 11.62, 11.71, -15.04, -14.91)
        F.kit.lathe(ST, x, -14.975, 11.05, [(0.0, 0.30), (0.05, 0.27), (0.20, 0.215), (0.42, 0.18), (0.52, 0.11), (0.56, 0.03)], seg=12)


def conchiglia():
    """grande nicchia a mezza cupola aperta verso Via Roma: pianta dalla carta, altezza dalla Carta Tecnica, resto stimato dalla foto aerea."""
    cx, cd, r, zi, n = 8.28, -26.6, 4.60, 6.15, 20
    A = [math.pi / 2 + math.pi * k / n for k in range(n + 1)]                      # da un capo all'altro passando dietro
    p = lambda a, b, q: (cx + q * math.cos(a) * math.cos(b), zi + q * math.sin(b), cd + q * math.sin(a) * math.cos(b))      # noqa: E731
    dritto = lambda k, q: [(cx + 0.62, k, cd + q)] + [(cx + q * math.cos(a), k, cd + q * math.sin(a)) for a in A] + [(cx + 0.62, k, cd - q)]      # noqa: E731
    crosta(CN, [dritto(z, r) for z in (FONDO, 3.0, zi)], [dritto(z, r + 0.32) for z in (FONDO, 3.0, zi)])
    B = [math.pi / 2 * k / 9 * 0.985 for k in range(10)]
    giro = lambda b, q: [(cx + 0.62, zi + q * math.sin(b), cd + q * math.cos(b))] + [p(a, b, q) for a in A] + [(cx + 0.62, zi + q * math.sin(b), cd - q * math.cos(b))]      # noqa: E731
    crosta(CN, [giro(b, r) for b in B], [giro(b, r + 0.32) for b in B])
    # ghiera sull'apertura
    with ldn.lato((cx + 0.62, cd + 6.0), (cx + 0.62, cd - 6.0)):
        fascia(CO, arco(0.0, r - 0.02, FONDO, zi, 26), arco(0.0, r + 0.42, FONDO, zi, 26), [(0.0, -0.10), (0.0, 0.05), (0.30, 0.05), (0.36, 0.09), (0.86, 0.09), (1.0, 0.05), (1.0, -0.12)])


def ovest():
    """edificio basso accanto al sagrato, con la porta in cima alla scaletta."""
    blocco(BA, OVEST, ZOV, OR, 0.10, 0.05)
    with ldn.lato((-4.20, 10.35), (-4.20, 0.25)) as m:       # la parete sul sagrato: x = verso la chiesa
        x = lambda d: 10.35 - m - d                          # noqa: E731
        a, b = x(3.12), x(1.50)
        box(BU, a, b, 0.87, 3.37, -0.05, 0.010)
        for k in range(12):
            u = a + 0.05 + (b - a - 0.10) * k / 12
            box(PS, u + 0.004, u + (b - a - 0.10) / 12 - 0.004, 0.87, 2.86, 0.0, 0.030)
        box(VE, a + 0.08, b - 0.08, 2.96, 3.27, 0.0, 0.018)
        anello(PS, rett(a + 0.08, b - 0.08, 2.96, 3.27), rett(a + 0.02, b - 0.02, 2.88, 3.35), [(0, 0.0), (0, 0.035), (1, 0.035), (1, 0.0)])
        fascia(BA, [(b, 0.87), (b, 3.37), (a, 3.37), (a, 0.87)], [(b + 0.10, 0.87), (b + 0.10, 3.47), (a - 0.10, 3.47), (a - 0.10, 0.87)], [(0, 0.0), (0, 0.045), (1, 0.045), (1, 0.0)])
        for k in range(5):                                   # cinque alzate, l'ultima è la soglia; il primo gradino serve al terreno del gioco, che lì scende
            z, e = 0.696 - 0.174 * k, 0.32 + 0.30 * k
            corsa(GR, [(a - 0.05, 0.0), (a - 0.05, e), (b + 0.05, e), (b + 0.05, 0.0)], [(-0.02, FONDO if k == 4 else z - 0.19), (-0.02, z - 0.04), (0.0, z - 0.035), (0.0, z - 0.005), (-0.01, z)], -0.30)
        box(GR, a - 0.03, b + 0.03, 0.80, 0.872, -0.05, 0.05)
        for q in (a - 0.03, b + 0.03):                       # ringhiere
            tube(FE, (q, 1.80, 0.05), (q, 0.98, 1.20), 0.018, 0.018, 6), tube(FE, (q, 0.93, 0.05), (q, 0.16, 1.20), 0.012, 0.012, 5), tube(FE, (q, 0.05, 1.20), (q, 1.0, 1.20), 0.022, 0.022, 6)
            for k in range(1, 9):
                t = k / 9
                tube(FE, (q, 0.93 - 0.77 * t, 0.05 + 1.15 * t), (q, 1.80 - 0.82 * t, 0.05 + 1.15 * t), 0.008, 0.008, 4)
    with ldn.lato((-11.72, 10.38), (-4.20, 10.35)) as m:     # testata e fianco sulla strada: finestre stimate
        for x in (-1.9, 1.9):
            finestrina(x, 1.75, 1.0, 1.55)
    with ldn.lato((-12.38, -30.25), (-11.72, 10.38)) as m:
        for k in range(8):
            finestrina(-m + 3.0 + k * (2 * m - 6.0) / 7, 1.75, 1.0, 1.55)


def masse():
    """pochi blocchi al posto dei pezzi fini."""
    box(MU, -W, W, FONDO, 10.1, -0.8, 0.0)
    for s in LAT:
        box(MU, *tra(s, WI, W), FONDO, 9.9, PD, EP)
        box(MU, *tra(s, WI, W + 0.1), 8.1, 10.0, PD, EP + 0.3)
        box(PO, *tra(s, WD, 1.4), FONDO, 4.9, -0.1, 0.12)
        for x in (2.92, 3.90):
            box(OR, s * x - 0.2, s * x + 0.2, 10.0, 11.8, -0.56, -0.14)
    prisma(MU, [(-1.9, 10.0), (1.9, 10.0), (0.6, 12.6), (-0.6, 12.6)], -0.52, -0.17)
    lastra(IN, _giro([(XF, 0.0), (XF, DF), (-XF, DF), (-XF, 0.0)]), FONDO, HF)
    for p, z in ((ALTO, ZALTO), (BASSO, ZBASSO), (OVEST, ZOV)):
        lastra(IN, _giro(p), FONDO, z)
    box(MU, -6.4, -1.4, 10.0, 12.6, -15.25, -14.7)
    for k in range(5):
        box(GR, -4.25, -3.88 + 0.30 * k, FONDO, 0.696 - 0.174 * k, 1.42, 3.20)
    for d in (1.45, 3.17):
        F.kit.add(FE, [F.kit.P(*p) for p in [(x, z, d + e) for e in (-0.02, 0.02) for x, z in ((-4.2, 0.2), (-3.0, -0.4), (-3.0, 1.0), (-4.2, 1.8))]], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    cx, cd, r = 8.28, -26.6, 4.60
    A = [math.pi / 2 + math.pi * k / 8 for k in range(9)]
    P = [(cx + 0.7, cd + r)] + [(cx + r * math.cos(a), cd + r * math.sin(a)) for a in A] + [(cx + 0.7, cd - r)]
    Q = [(cx + (x - cx) * 1.07 if x < cx else x, cd + (d - cd) * 1.07) for x, d in P]
    for a, b, c, e in zip(P, P[1:], Q[1:], Q):
        lastra(CN, _giro([a, b, c, e]), FONDO, 7.0)


def texture():
    chiaro, ocra, grigio, nero = (0.870, 0.830, 0.765), (0.760, 0.640, 0.480), (0.640, 0.610, 0.560), (0.235, 0.215, 0.190)
    col = lambda c, s=1.0, f=0.35: ((c, s, f),)              # noqa: E731
    t = {MU: intonaco(MU, 11, (((0.768, 0.690, 0.605), 0.34, 0.40), ((0.845, 0.785, 0.710), 0.30, 0.45)), col((0.660, 0.605, 0.520), 1.15, 0.30)),
         IN: intonaco(IN, 12, (((0.750, 0.660, 0.560), 0.36, 0.40), ((0.850, 0.785, 0.700), 0.28, 0.45)), col((0.640, 0.570, 0.490), 1.05, 0.32)),
         BA: intonaco(BA, 13, (((0.690, 0.605, 0.515), 0.36, 0.45), ((0.795, 0.725, 0.635), 0.28, 0.45)), col((0.590, 0.520, 0.445), 1.05, 0.35)),
         TE: intonaco(TE, 14, (((0.610, 0.595, 0.555), 0.38, 0.55), ((0.790, 0.775, 0.730), 0.28, 0.55)), (), 128),
         CN: intonaco(CN, 15, (((0.720, 0.695, 0.640), 0.36, 0.50), ((0.850, 0.830, 0.785), 0.30, 0.50)), col((0.620, 0.595, 0.545), 0.95, 0.40)),
         SG: intonaco(SG, 17, (((0.730, 0.590, 0.440), 0.34, 0.40), ((0.830, 0.730, 0.600), 0.28, 0.40)), (), 128),
         VB: intonaco(VB, 16, (((0.020, 0.080, 0.270), 0.40, 0.75), ((0.120, 0.300, 0.600), 0.26, 0.60)), (), 128),
         CO: pietra(CO, 21, 0.035, ((chiaro, 0.35), (ocra, 0.10), (grigio, 0.10)), 0.004, lungo=2.0), PO: pietra(PO, 22, 0.035, ((chiaro, 0.35), (grigio, 0.18)), 0.004, lungo=2.0),
         ZO: pietra(ZO, 23, 0.060, (((0.800, 0.775, 0.730), 0.34), ((0.500, 0.475, 0.430), 0.24)), 0.020), OR: pietra(OR, 24, 0.080, (((0.460, 0.420, 0.360), 0.25), (nero, 0.35)), 0.030),
         CP: pietra(CP, 25, 0.080, (((0.640, 0.570, 0.460), 0.30), ((0.250, 0.225, 0.195), 0.38)), 0.020), ST: pietra(ST, 26, 0.070, (((0.640, 0.595, 0.515), 0.28), ((0.275, 0.255, 0.225), 0.36)), 0.020),
         MD: pietra(MD, 27, 0.060, (((0.660, 0.500, 0.450), 0.26), ((0.360, 0.260, 0.245), 0.32)), 0.012), ME: pietra(ME, 28, 0.040, (((0.690, 0.672, 0.645), 0.30), ((0.500, 0.490, 0.475), 0.28)), 0.008),
         GR: pietra(GR, 29, 0.050, (((0.660, 0.645, 0.610), 0.30), ((0.430, 0.415, 0.385), 0.30)), 0.008), PV: F.legno(PV, 30, vena=0.06), PS: F.legno(PS, 31, vena=0.16)}
    bianco, rosa, blu, rosso, nube, bruno = (0.800, 0.770, 0.730), (0.780, 0.580, 0.470), (0.400, 0.490, 0.600), (0.600, 0.270, 0.215), (0.740, 0.700, 0.640), (0.330, 0.255, 0.195)
    x, z, a, c = PAN
    # figure sbiadite, appena accennate come nella foto: a sinistra una figura in piedi, a destra un angelo in volo di traverso
    t[D1] = F.dipinto(D1, 41, -x, z, 2 * a, 2 * c, ((0.500, 0.465, 0.400), (0.690, 0.535, 0.360)), [(nube, 0.50, 0.08, 0.50, 0.14, 0.7), (bruno, 0.50, 0.42, 0.30, 0.40, 0.35), (blu, 0.40, 0.36, 0.17, 0.32, 0.75), (rosso, 0.58, 0.42, 0.13, 0.28, 0.65),
                      (bianco, 0.50, 0.62, 0.13, 0.12, 0.75), (rosa, 0.34, 0.60, 0.10, 0.04, 0.8), (bruno, 0.50, 0.80, 0.095, 0.070, 0.6), (rosa, 0.51, 0.785, 0.065, 0.055, 0.95)])
    t[D2] = F.dipinto(D2, 42, x, z, 2 * a, 2 * c, ((0.440, 0.430, 0.380), (0.680, 0.530, 0.355)), [(nube, 0.26, 0.36, 0.30, 0.14, 0.7), (bianco, 0.22, 0.72, 0.18, 0.09, 0.7), (bianco, 0.44, 0.60, 0.17, 0.10, 0.7), (bruno, 0.62, 0.30, 0.26, 0.18, 0.4), (rosso, 0.66, 0.48, 0.18, 0.13, 0.75),
                      (rosso, 0.78, 0.34, 0.13, 0.17, 0.70), (rosa, 0.40, 0.44, 0.17, 0.05, 0.8), (rosa, 0.56, 0.72, 0.065, 0.055, 0.95), (rosso, 0.70, 0.78, 0.15, 0.05, 0.6), (bianco, 0.82, 0.70, 0.10, 0.12, 0.5)])
    return t


def _tieni(x, d, z):
    """intradossi di porta e finestra, e l'interno della conchiglia: si vedono solo di sbieco."""
    return -0.36 < d < 0.02 and abs(x - AX) < 1.0 and (z < 3.6 or 6.5 < z < 8.7) or x > 3.4 and d < -21.9


if __name__ == "__main__":
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    F.costruisci([muri, capitelli, cornicione, frontone, cima, finestra, portale, lampade, fianchi, dietro, conchiglia, ovest], masse, (MU, IN, BA, CO, PO, ZO, OR, MD, ME, PV, PS, BU, VB, VE, FE, GR, TE, CN, D1, D2, SG), (), texture,
                 F.occhi(W, 13.0, -31.0, altri=[(x, d, z) for x in (12, 16, 24) for d in (-22, -26, -30, -35) for z in (1.6, 6, 12)] + [(x, d, z) for x in (-3.0, -1.0, 1.5) for d in (0.6, 2.3, 6.0, 9.0) for z in (1.6, 3.2)] + [(x, d, z) for x in (-14, -18) for d in (12, 0, -15, -32) for z in (1.6, 7, 14)]), _tieni,
                 {FE: r(0.12, 0.01), BU: r(0.08, 0.0), VE: r(0.10, 0.01), GL: r(0.03, 0.0)})
