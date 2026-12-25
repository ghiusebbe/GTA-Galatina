"""
Chiesa di San Domenico a Casarano, sulla piazza omonima all'angolo di Via Cavour: facciata intonacata coi fianchi a gola fra due pilastri, trabeazione
di pietra che si alza ad arco sul finestrone, attico col timpano spezzato e la croce, portale su sei gradini.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md; pezzi comuni in facciata.py.

    blender -b Modelli/casarano_san_domenico.blend --python Modelli/casarano_san_domenico.py [-- bozza]
    blender -b Modelli/casarano_san_domenico.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto frontale (Tools/sorgenti/casarano_san_domenico/misure.json), larghezza dalla carta, tetti dalla foto aerea. Stime: LEGGIMI.md.
"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facciata as F  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import scultura  # noqa: E402
from facciata import FONDO, LAT, anello, arco, box, conci, cornice, corsa, crosta, curva, dentelli, due, fascia, giro, grata, intonaco, lastra, lato, macchia, orecchie, pietra, prisma, rett, scala, solido, tra, tube  # noqa: E402

MU, PI, CO, CN, FR, DE, TL, NI, PO, PV, BU, VE, FE, GR, GT, IN, TE, UM = F.prepara("casarano_san_domenico", "casarano_sd_", "csd_", {
    "muro": ((0.675, 0.620, 0.525), 7.0), "pilastri": ((0.700, 0.637, 0.548), 5.0), "cornici": ((0.690, 0.590, 0.448), 2.0), "cornici_nere": ((0.455, 0.418, 0.345), 1.8),
    "fregio": ((0.700, 0.620, 0.500), 2.0), "dentelli": ((0.640, 0.545, 0.415), 1.6), "telai": ((0.575, 0.535, 0.460), 1.6), "nicchie": ((0.735, 0.610, 0.440), 3.0),
    "portale": ((0.655, 0.615, 0.545), 1.6), "porta": ((0.300, 0.190, 0.130), 1.0), "buio": ((0.070, 0.062, 0.055), 1.0), "vetri": ((0.125, 0.165, 0.250), 1.4),
    "ferro": ((0.085, 0.080, 0.080), 0.5), "gradini": ((0.500, 0.485, 0.450), 1.8), "grata": ((0.720, 0.680, 0.590), 1.2), "fianchi": ((0.700, 0.670, 0.605), 6.0),
    "tetti": ((0.760, 0.745, 0.705), 4.0), "umido": ((0.530, 0.500, 0.445), 3.0)}, ("cornici", "cornici_nere", "portale"))

# ---- misure (metà destra, z dal selciato) ------------------------------------------------------------------------------------------------------
W, WP, EP, DM = 10.62, 9.27, 0.15, -0.90                    # mezza facciata, filo interno dei pilastri, loro sporgenza, spessore
GOLA = [(9.35, 10.06), (8.96, 10.08), (8.43, 10.14), (7.92, 10.26), (7.47, 10.40), (7.03, 10.61), (6.64, 10.88), (6.28, 11.27), (5.99, 11.75), (5.75, 12.22), (5.60, 12.64), (5.51, 13.00), (5.47, 13.65)]
ZA0, ZA1 = 13.62, 14.80                                     # trabeazione
WF, FZ0, FZI = 0.77, 11.33, 13.45                           # finestrone
NA = (2.99, 0.55, 11.36, 12.98)                             # nicchie alte: asse, raggio, piede, imposta
NC = (0.0, 0.62, 7.16, 9.10)                                # nicchia di mezzo
FI = (7.58, 0.42, 6.50, 8.06)                               # finestrelle
NB = (7.56, 0.54, 3.97, 5.25)                               # nicchie basse
WD, ZSG, ZD = 1.065, 1.11, 5.25                             # porta: mezza luce, soglia, architrave


def muri():
    for s in LAT:                                            # un pannello per lato, dalla porta al pilastro, col profilo a gola
        b = [(0.80, 10.2), (0.80, 13.7), (5.47, 13.7)] + GOLA[::-1] + [(9.35, 6.40), (0.80, 6.40)]
        f = lambda c, r, z0, zi: [(s * c + x, z) for x, z in arco(0.0, r, z0, zi)]         # noqa: E731
        solido(MU, [(s * x, z) for x, z in b][::s], [(f(*NA), -0.20), (rett(*tra(s, FI[0] - FI[1], FI[0] + FI[1]), 6.501, FI[3]), None)], -0.60, 0.0)
        x0, x1 = tra(s, 1.60, 9.35)
        solido(MU, rett(x0, x1, FONDO, 6.42), [(f(*NB), -0.25)], -0.60, 0.0)
        box(MU, *tra(s, WD, 1.60), FONDO, 6.42, -0.60, 0.0)
        box(PI, *tra(s, WP, W), FONDO, 11.05, DM, EP)
        # cresta di pietra lungo la gola
        g = [(s * x, z) for x, z in GOLA]
        scultura.nastro(CN, g if s < 0 else g[::-1], 0.11, -0.62, 0.07)
    solido(MU, rett(-0.80, 0.80, 6.40, 10.22), [(arco(*NC), -0.22)], -0.60, 0.0)
    box(MU, -0.80, 0.80, 10.2, FZ0, -0.60, 0.0)
    box(MU, -1.60, 1.60, ZD, 6.42, -0.60, 0.0)
    box(MU, -WD, WD, FONDO, ZSG - 0.01, -0.60, -0.02)
    # fondo giallo delle nicchie
    for c, r, z0, zi in [(s * NA[0], *NA[1:]) for s in LAT] + [NC] + [(s * NB[0], *NB[1:]) for s in LAT]:
        prisma(NI, arco(c, r - 0.01, z0 + 0.01, zi), -0.30, -0.13)
    macchia(UM, -1.82, 1.82, 6.19, 6.66, 5, 0.014, 0.14)


def nicchie():
    """telai di pietra: nicchie, finestrelle con le orecchie, grate."""
    pr = [(0.0, -0.15), (0.0, 0.035), (0.30, 0.050), (0.36, 0.030), (0.80, 0.030), (0.86, 0.055), (1.0, 0.055)]
    for (c, r, z0, zi), w, rz, zb in ((NA, 0.80, 0.70, 11.09), (NB, 0.77, 0.78, 3.97)):
        for s in LAT:
            fascia(TL, arco(s * c, r, z0, zi), arco(s * c, w, zb if zb < z0 else z0, zi, rz=rz), pr)
            box(TL, s * c - w, s * c + w, z0 - 0.27, z0, -0.14, 0.055)
    box(TL, -0.85, 0.85, 6.92, 7.16, -0.14, 0.055)
    fascia(TL, arco(*NC), arco(0.0, 0.85, NC[2], NC[3], rz=0.83), pr)
    for s in LAT:
        x = s * NB[0]
        corsa(TL, [(x - 0.80, -0.02), (x - 0.80, 0.06), (x + 0.80, 0.06), (x + 0.80, -0.02)], [(0.0, 3.60), (0.02, 3.62), (0.06, 3.72), (0.10, 3.74), (0.10, 3.90), (0.0, 3.97)], -0.05)
        x = s * FI[0]
        dentro = [(x - FI[1], FI[2]), (x + FI[1], FI[2]), (x + FI[1], FI[3] - 0.28), (x + FI[1], FI[3] - 0.27), (x + FI[1], FI[3]), (x - FI[1], FI[3]), (x - FI[1], FI[3] - 0.27), (x - FI[1], FI[3] - 0.28)]
        anello(TL, dentro, orecchie(x, 0.70, 6.21, 8.38, 0.06, 0.34), [(0, -0.20), (0, 0.030), (0.72, 0.030), (0.80, 0.055), (1.0, 0.055), (1.0, -0.02)])
        grata(GT, BU, x, FI[1], FI[2], FI[3], 3, 5, -0.10, 0.075, 0.0)


def _pianta(o=0.0):
    """linea della trabeazione, metà destra: dall'arco di mezzo allo spigolo, più sporgente sulle ali."""
    return [(1.40, 0.0), (4.27 - o, 0.0), (4.27 - o, 0.09), (5.50, 0.09), (5.50, DM)]


def _arco(r, h, o=0.0):
    """arco ribassato della cornice sul finestrone, da destra a sinistra."""
    q = (r * r + h * h) / (2 * h)
    a = math.asin(r / q)
    return [((q + o) * math.sin(t), 14.98 - q + (q + o) * math.cos(t)) for t in (a - 2 * a * i / 20 for i in range(21))]


def trabeazione():
    for s in LAT:
        p = lato(_pianta(), s)
        box(MU, *tra(s, 0.80, 5.47), 13.68, ZA1 - 0.06, DM, 0.0)
        cornice(CO, p, [(0.0, 13.60), (0.025, 13.61), (0.025, 13.71), (0.045, 13.72), (0.045, 13.83), (0.080, 13.86), (0.095, 13.90), (0.0, 13.92)], -0.10, 0.03)
        corsa(FR, p, [(0.020, 13.90), (0.020, 14.34)], -0.10)
        cornice(CO, p, [(0.0, 14.31), (0.035, 14.32), (0.055, 14.37), (0.055, 14.43)], -0.15, 0.03)
        dentelli(DE, p, 0.050, 14.425, 14.525, 0.115, 0.60, 0.060)
        cornice(CO, p, [(0.050, 14.42), (0.050, 14.53), (0.110, 14.545), (0.140, 14.575), (0.275, 14.590)], -0.20, 0.05)
        cornice(CN, p, [(0.270, 14.585), (0.285, 14.590), (0.285, 14.670), (0.310, 14.700), (0.335, 14.745), (0.335, 14.775), (0.0, 14.90)], -0.30, 0.05)
        # capo della cornice che piega in giu' verso l'arco
        box(CN, *tra(s, 1.22, 1.44), 14.18, 14.62, -0.05, 0.22)
        # lettere consumate della dedica: solo segni, non si leggono
        for x0, x1, d in ((1.62, 4.10, 0.020), (4.45, 5.40, 0.110)):
            n = int((x1 - x0) / 0.155)
            for i in range(n):
                if (i * 7 + (s > 0) * 3) % 6:
                    x, h = s * (x0 + (i + 0.5) * (x1 - x0) / n), 0.13
                    box(TL, x - 0.040, x - 0.022, 14.12 - h, 14.12 + h, d - 0.01, d + 0.006)
                    if i % 3:
                        box(TL, x - 0.040, x + 0.040, 14.12 + (h - 0.02) * (1 if i % 2 else -1) - 0.009, 14.12 + (h - 0.02) * (1 if i % 2 else -1) + 0.009, d - 0.01, d + 0.006)
                    if i % 3 != 1:
                        box(TL, x + 0.024, x + 0.040, 14.12 - h, 14.12 + h, d - 0.01, d + 0.006)
    # la parte di mezzo: archivolto del finestrone, fascia e cornice ad arco
    a = arco(0.0, WF, FZ0, FZI, 18)
    box(MU, -0.81, 0.81, 14.9, 15.0, DM, -0.02)
    prisma(FR, [(0.80, 13.45)] + giro(0.0, FZI, 0.80, 0.80, 18, 0.0, math.pi)[1:-1] + [(-0.80, 13.45), (-1.36, 13.45)] + _arco(1.36, 0.80, -0.02)[::-1] + [(1.36, 13.45)], -0.60, 0.030)
    fascia(CO, a, arco(0.0, 1.00, FZ0, FZI, 18), [(0.0, -0.28), (0.0, 0.055), (0.35, 0.060), (0.42, 0.085), (0.78, 0.090), (0.86, 0.120), (1.0, 0.120), (1.0, 0.0)])
    for o, d in ((0.0, 0.10), (0.09, 0.24), (0.17, 0.33)):  # cornice ad arco a tre gradini
        i, e = _arco(1.36, 0.80, -0.06 + o), _arco(1.36, 0.80, 0.04 + o)
        crosta(CN if o else CO, [[(x, z, d) for x, z in i], [(x, z, d) for x, z in e]], [[(x, z, -0.05) for x, z in i], [(x, z, -0.05) for x, z in e]])
    m = _arco(1.36, 0.80, 0.20)[7:14]                        # il tratto di chiave un po' piu' avanti
    n = _arco(1.36, 0.80, 0.02)[7:14]
    crosta(CN, [[(x, z, 0.40) for x, z in n], [(x, z, 0.40) for x, z in m]], [[(x, z, 0.0) for x, z in n], [(x, z, 0.0) for x, z in m]])
    for s in LAT:                                            # pilastrini ai lati della finestra con l'imposta
        box(CO, *tra(s, 1.02, 1.20), FZ0 - 0.10, 13.62, -0.02, 0.045)
        corsa(CO, lato([(0.99, 0.0), (0.99, 0.10), (1.22, 0.10), (1.22, 0.0)], s), [(0.0, 13.40), (0.03, 13.42), (0.05, 13.50), (0.05, 13.56), (0.0, 13.60)], -0.05)
    box(TL, -1.24, 1.24, FZ0 - 0.24, FZ0 - 0.02, -0.28, 0.08)
    # chiave con la testina consumata
    prisma(TL, [(-0.10, 14.22), (0.10, 14.22), (0.16, 14.74), (-0.16, 14.74)], 0.0, 0.16)
    for x, z, r, d in ((0.0, 14.50, 0.105, 0.17), (0.0, 14.36, 0.075, 0.17), (-0.085, 14.55, 0.055, 0.15), (0.085, 14.55, 0.055, 0.15)):
        F.disco(TL, x, z, r, 0.0, d + r * 0.45, 10)
    # vetrata coi ferri
    prisma(VE, arco(0.0, WF + 0.02, FZ0 - 0.03, FZI, 18), -0.36, -0.30)
    for x in (-0.27, 0.27):
        box(FE, x - 0.018, x + 0.018, FZ0, FZI + math.sqrt(WF ** 2 - x * x), -0.31, -0.27)
    for z in (11.98, 12.72, 13.42):
        box(FE, -WF, WF, z - 0.018, z + 0.018, -0.31, -0.27)


def attico():
    box(PI, -5.20, 5.20, ZA1 - 0.10, 15.66, DM, -0.10)
    corsa(CN, [(-5.20, DM), (-5.20, -0.10), (5.20, -0.10), (5.20, DM)], [(0.0, 15.62), (0.04, 15.63), (0.04, 15.70), (-0.30, 15.76)], -0.45)
    box(PI, -4.10, 4.10, ZA1 - 0.10, 15.95, DM, 0.0)
    p = [(-4.10, DM), (-4.10, 0.0), (4.10, 0.0), (4.10, DM)]
    cornice(CO, p, [(0.0, 15.42), (0.025, 15.43), (0.025, 15.53), (0.050, 15.54), (0.065, 15.62), (0.065, 15.72)], -0.15, 0.03)
    dentelli(DE, p, 0.060, 15.625, 15.715, 0.115, 0.60, 0.050)
    cornice(CO, p, [(0.060, 15.71), (0.110, 15.725), (0.135, 15.76), (0.200, 15.775)], -0.20, 0.05)
    cornice(CN, p, [(0.195, 15.77), (0.210, 15.775), (0.210, 15.86), (0.235, 15.89), (0.255, 15.95), (0.255, 15.99), (0.0, 16.08)], -0.30, 0.05)
    for s in LAT:                                            # timpano spezzato
        prisma(CO, [(s * x, z) for x, z in ((1.80, 16.02), (0.50, 16.98), (0.50, 16.50), (0.72, 16.32), (0.72, 16.02))], -0.50, 0.02)
        q = [(s * x, z) for x, z in ((1.92, 16.05), (0.48, 17.06))]
        for w, d, o, m in ((0.13, 0.10, 0.0, CO), (0.13, 0.20, 0.10, CN)):
            scultura.nastro(m, [(x, z + o) for x, z in (q if s < 0 else q[::-1])], w, -0.52, d)
        box(TL, *tra(s, 1.94, 2.36), 16.0, 16.33, -0.36, 0.06)
        box(TL, *tra(s, 1.90, 2.40), 16.28, 16.35, -0.40, 0.10)
        c, r = [], (0.09, 0.145, 0.165, 0.150, 0.110, 0.05)
        for i, e in enumerate(r):
            c.append([(s * 2.15 + e * math.cos(t), -0.15 + e * math.sin(t), 16.35 + 0.35 * i / 5) for t in (2 * math.pi * k / 10 for k in range(10))])
        v = [F.kit.P(x, z, d) for g in c for x, d, z in g]
        F.kit.add(TL, v, [[j * 10 + k, (j + 1) * 10 + k, (j + 1) * 10 + (k + 1) % 10, j * 10 + (k + 1) % 10] for j in range(5) for k in range(10)] + [[50 + k for k in range(9, -1, -1)]])
    for w, z0, z1 in ((0.50, 16.0, 16.50), (0.33, 16.48, 16.74), (0.21, 16.72, 16.93)):
        box(TL, -w, w, z0, z1, -0.45, 0.02 if w > 0.4 else -0.04)
    box(FE, -0.050, 0.050, 16.90, 17.87, -0.28, -0.18)
    box(FE, -0.385, 0.385, 17.45, 17.55, -0.28, -0.18)


def pilastri():
    for s in LAT:
        p = lato([(WP, -0.45), (WP, EP), (W, EP), (W, DM)], s)
        corsa(CO, p, [(0.0, 9.86), (0.030, 9.875), (0.055, 9.92), (0.055, 9.97), (0.030, 10.01), (0.0, 10.03)], -0.05)
        cornice(CO, p, [(0.0, 10.34), (0.030, 10.35), (0.050, 10.42), (0.050, 10.52), (0.110, 10.55), (0.170, 10.61), (0.230, 10.62)], -0.20, 0.05)
        dentelli(DE, p, 0.045, 10.43, 10.52, 0.115, 0.60, 0.050)
        cornice(CN, p, [(0.225, 10.615), (0.250, 10.62), (0.250, 10.70), (0.280, 10.735), (0.300, 10.80), (0.300, 10.83), (0.0, 10.98)], -0.30, 0.05)
        x0, x1 = tra(s, WP + 0.02, W - 0.02)
        q = [[(x0, 0.13), (x1, 0.13), (x1, -0.55), (x0, -0.55)], [(x0 + 0.14, 0.0), (x1 - 0.14, 0.0), (x1 - 0.14, -0.42), (x0 + 0.14, -0.42)]]
        v = [F.kit.P(x, z, d) for g, z in ((q[0], 10.90), (q[0], 11.20), (q[1], 11.40)) for x, d in g]
        F.kit.add(PI, v, [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for j in (0, 1) for k in range(4)] + [[8, 9, 10, 11]])
        box(GT, *tra(s, WP - 0.03, W + 0.03), FONDO, F.terra(s * 10.6, 0.0) - F.ZB + 0.14, -0.02, EP + 0.03)


def portale():
    dd = -0.22
    box(PV, -WD - 0.02, WD + 0.02, ZSG, ZD + 0.02, dd - 0.10, dd)
    for i in range(8):                                       # porta a formelle: due battenti da quattro
        x = -WD + (i + 0.5) * WD / 4
        for j in range(15):
            z = ZSG + 0.10 + j * 0.272
            box(PV, x - 0.095, x + 0.095, z, z + 0.205, dd - 0.01, dd + 0.022)
    for x, z0, z1 in ((0.0, ZSG, ZD), (-0.545, ZSG, 3.99), (0.545, ZSG, 3.99)):
        box(BU, x - 0.008, x + 0.008, z0, z1, dd, dd + 0.024)
    box(BU, -0.545, 0.545, 3.975, 3.991, dd, dd + 0.024)
    box(FE, 0.12, 0.20, 2.35, 2.43, dd, dd + 0.05)
    z1 = 5.74
    dentro = [(WD, ZSG), (WD, z1 - 0.62), (WD, z1 - 0.61), (WD, ZD), (-WD, ZD), (-WD, z1 - 0.61), (-WD, z1 - 0.62), (-WD, ZSG)]
    fuori = [(1.48, ZSG), (1.48, z1 - 0.62), (1.56, z1 - 0.61), (1.56, z1), (-1.56, z1), (-1.56, z1 - 0.61), (-1.48, z1 - 0.62), (-1.48, ZSG)]
    fascia(F.fini(PO), dentro, fuori, [(0.0, dd - 0.02), (0.0, 0.050), (0.30, 0.055), (0.34, 0.080), (0.66, 0.085), (0.70, 0.110), (0.82, 0.135), (1.0, 0.140), (1.0, 0.0)])
    g = [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(dentro, fuori)] for t, d in ((0.0, dd), (0.0, 0.05), (1.0, 0.14), (1.0, 0.0))]
    n = len(dentro)
    scultura._LONTANO.append((PO, [F.kit.P(*p) for r in g for p in r], [[(j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1, j * n + i] for j in range(3) for i in range(n - 1)]))
    for s in LAT:
        box(PO, *tra(s, WD - 0.02, 1.54), ZSG - 0.06, ZSG + 0.20, -0.10, 0.165)
        box(NI, *tra(s, 1.56, 1.76), ZSG - 0.05, 5.95, -0.02, 0.012)       # striscia d'intonaco giallo attorno agli stipiti
    box(PO, -1.50, 1.50, z1 - 0.02, 6.00, -0.02, 0.070)
    q = [(-1.50, -0.02), (-1.50, 0.07), (1.50, 0.07), (1.50, -0.02)]
    cornice(PO, q, [(0.0, 5.88), (0.030, 5.89), (0.050, 5.94), (0.110, 5.98), (0.130, 5.99), (0.130, 6.06), (0.170, 6.09), (0.210, 6.16), (0.215, 6.19), (0.0, 6.24)], -0.07, 0.04)
    box(PO, -WD, WD, ZSG - 0.05, ZSG, -0.30, 0.02)


GRAD = [(3.14, 2.20), (2.78, 1.85), (2.42, 1.50), (2.07, 1.15), (1.72, 0.80), (1.60, 0.42)]


def gradini():
    scala(GR, GRAD, ZSG / 6)
    for s in LAT:                                            # corrimano di ferro fissati al muro
        p = [(s * 1.92, 1.88, 0.10), (s * 3.55, 1.20, 0.10), (s * 3.62, 1.14, 0.10), (s * 3.60, 1.05, 0.10)]
        for a, b in zip(p, p[1:]):
            tube(FE, a, b, 0.022, 0.022, 6)
        for t in (0.06, 0.94):
            x, z = p[0][0] + (p[1][0] - p[0][0]) * t, p[0][1] + (p[1][1] - p[0][1]) * t
            tube(FE, (x, z, -0.01), (x, z, 0.10), 0.012, 0.012, 5)


# ---- corpo della chiesa: pianta della carta, altezze dalla foto aerea e dalla carta tecnica, finestre stimate --------------------------------------
def tetto(x0, x1, d0, d1, z, colmo, asse="d"):
    """tetto bianco a due falde bassissime (colmo lungo d oppure lungo x) con il cordolo attorno."""
    v = [(x0, z, d0), (x1, z, d0), (x1, z, d1), (x0, z, d1)]
    v += [((x0 + x1) / 2, z + colmo, d0), ((x0 + x1) / 2, z + colmo, d1)] if asse == "d" else [(x0, z + colmo, (d0 + d1) / 2), (x1, z + colmo, (d0 + d1) / 2)]
    f = [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]] if asse == "d" else [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]]
    F.kit.add(TE, [F.kit.P(*p) for p in v], f)


def corpo(x0, x1, d0, d1, z, colmo=0.0, asse="d", orlo=True):
    """blocco intonacato (d0 = dietro) col tetto e il cornicione semplice."""
    box(IN, x0, x1, FONDO, z, d0, d1)
    tetto(x0 - 0.12, x1 + 0.12, d0 - 0.12, d1 + 0.12, z + 0.10, colmo, asse)
    if orlo:
        corsa(CO, [(x1, d1), (x1, d0), (x0, d0), (x0, d1), (x1, d1)][::-1], [(0.0, z - 0.42), (0.05, z - 0.40), (0.05, z - 0.22), (0.13, z - 0.14), (0.13, z + 0.02), (0.02, z + 0.11)], -0.05)


NAV, TRA, CORO, SAG = (-5.25, 5.25, -17.9, -0.55), (-11.72, 12.05, -27.71, -17.77), (-4.4, 5.10, -37.85, -27.6), (-11.75, -4.3, -43.35, -27.6)


def navata():
    corpo(*NAV, 14.30, 0.85)
    corpo(*TRA, 14.30, 0.85, "x")
    corpo(*CORO, 12.1, 0.6)
    corpo(*SAG, 10.6, 0.0)
    for x0, x1 in ((0.03 - W, -5.2), (5.2, W - 0.03)):       # cappelle basse; dietro resta il cortiletto col muro sulla strada
        box(IN, x0, x1, FONDO, 7.35, -15.3, -0.6)
        tetto(x0, x1, -15.3, -0.6, 7.42, 0.0)
        box(CN, *((x0 - 0.06, x0 + 0.25) if x0 < 0 else (x1 - 0.25, x1 + 0.06)), 7.35, 7.80, -17.8, -0.6)
        box(IN, *((x0, x0 + 0.45) if x0 < 0 else (x1 - 0.45, x1)), FONDO, 7.40, -17.8, -15.2)
        box(TE, x0 + 0.2, x1 - 0.2, FONDO, 0.30, -17.9, -15.2)
    for s in LAT:                                            # finestre alte della navata (quattro per lato: posto dalla foto aerea, forma stimata)
        a, b = ((-5.25, -17.77), (-5.25, -0.55)) if s < 0 else ((5.25, -0.55), (5.25, -17.77))
        with ldn.lato(a, b) as m:
            for k in range(4):
                x = -m + 2.5 + k * (2 * m - 5.0) / 3
                g = arco(x, 0.55, 9.60, 11.70, 10)
                prisma(VE, g, -0.05, 0.020)
                fascia(TL, g, arco(x, 0.75, 9.60, 11.70, 10), [(0.0, 0.0), (0.0, 0.07), (1.0, 0.07), (1.0, -0.02)])
                box(TL, x - 0.80, x + 0.80, 9.42, 9.60, -0.05, 0.12)
                box(FE, x - 0.02, x + 0.02, 9.60, 12.20, 0.0, 0.035)
                box(FE, x - 0.55, x + 0.55, 10.9, 10.94, 0.0, 0.035)
    with ldn.lato((0.03 - W, -15.3), (0.03 - W, -0.6)) as m:             # finestrelle delle cappelle su Via Cavour (stimate)
        for k in range(3):
            x = -m + 2.6 + k * (2 * m - 5.2) / 2
            box(BU, x - 0.45, x + 0.45, 4.70, 5.60, -0.05, 0.012)
            anello(TL, rett(x - 0.45, x + 0.45, 4.70, 5.60), rett(x - 0.62, x + 0.62, 4.53, 5.77), [(0, 0.0), (0, 0.05), (1.0, 0.05), (1.0, -0.02)])
            for i in range(1, 3):
                box(FE, x - 0.45 + 0.3 * i - 0.014, x - 0.45 + 0.3 * i + 0.014, 4.70, 5.60, 0.0, 0.035)
                box(FE, x - 0.45, x + 0.45, 4.70 + 0.3 * i - 0.014, 4.70 + 0.3 * i + 0.014, 0.0, 0.035)
    with ldn.lato((TRA[0], TRA[2]), (TRA[0], TRA[3])) as m:  # testata del transetto sulla strada
        g = arco(0.0, 0.75, 8.40, 10.70, 12)
        prisma(VE, g, -0.05, 0.020)
        fascia(TL, g, arco(0.0, 1.0, 8.40, 10.70, 12), [(0.0, 0.0), (0.0, 0.08), (1.0, 0.08), (1.0, -0.02)])
        box(TL, -1.1, 1.1, 8.18, 8.40, -0.05, 0.14)
        for x in (-0.25, 0.25):
            box(FE, x - 0.02, x + 0.02, 8.40, 11.3, 0.0, 0.035)
        for z in (9.2, 10.0, 10.7):
            box(FE, -0.75, 0.75, z - 0.02, z + 0.02, 0.0, 0.035)
        for x in (-4.55, 4.55):
            box(PI, x - 0.42, x + 0.42, FONDO, 13.9, -0.05, 0.10)
    with ldn.lato((SAG[0], SAG[2]), (SAG[0], SAG[3])) as m:  # sagrestia: due piani di finestre semplici
        for z0, z1 in ((1.9, 3.6), (6.6, 8.3)):
            for k in range(3):
                x = -m + 2.6 + k * (2 * m - 5.2) / 2
                box(BU, x - 0.45, x + 0.45, z0, z1, -0.05, 0.012)
                anello(TL, rett(x - 0.45, x + 0.45, z0, z1), rett(x - 0.60, x + 0.60, z0 - 0.15, z1 + 0.15), [(0, 0.0), (0, 0.04), (1.0, 0.04), (1.0, -0.02)])
                box(PV, x - 0.03, x + 0.03, z0, z1, 0.0, 0.030)
    # campaniletto a vela fra sagrestia e coro: posto e lunghezza dall'ombra sulla foto aerea
    with ldn.lato((-4.65, -37.2), (-4.65, -31.6)) as m:
        a = [arco(x, 0.62, 12.2, 13.5, 12) for x in (-1.25, 1.25)]
        solido(PI, rett(-m, m, 10.4, 14.75), [(q, None) for q in a], -0.65, 0.0)
        for d in (0.0, -0.65):
            corsa(CN, [(-m, d), (m, d)] if d == 0 else [(m, d), (-m, d)], [(0.0, 14.62), (0.08, 14.66), (0.14, 14.76), (0.14, 14.86), (-0.32, 14.95)], -0.32)
        solido(PI, rett(-0.95, 0.95, 14.80, 16.35), [(arco(0.0, 0.42, 15.0, 15.65, 10), None)], -0.60, -0.05)
        prisma(CN, [(-1.15, 16.30), (1.15, 16.30), (0.0, 16.95)], -0.70, 0.05)
        for x, z, r in ((-1.25, 13.55, 0.36), (1.25, 13.55, 0.36), (0.0, 15.72, 0.24)):
            box(FE, x - r * 1.8, x + r * 1.8, z + 0.08, z + 0.17, -0.40, -0.26)
            c = [[(x + r * k * math.cos(t), z + 0.05 - r * h, -0.33 + r * k * math.sin(t)) for t in (2 * math.pi * i / 12 for i in range(12))] for k, h in ((0.30, 0.0), (0.52, 0.15), (0.62, 0.9), (0.80, 1.45), (1.0, 1.75))]
            F.kit.add(DE, [F.kit.P(*p) for g in c for p in g], [[j * 12 + i, (j + 1) * 12 + i, (j + 1) * 12 + (i + 1) % 12, j * 12 + (i + 1) % 12] for j in range(4) for i in range(12)] + [list(range(12)), [48 + i for i in range(11, -1, -1)]])


def masse():
    """pochi blocchi al posto dei pezzi fini."""
    for s in LAT:
        prisma(MU, [(0.0, FONDO)] + [(s * 9.35, FONDO)] + [(s * x, z) for x, z in GOLA[::3]] + [(s * 5.5, 14.7), (0.0, 14.7)], DM, 0.03)
        box(PI, *tra(s, WP, W), FONDO, 11.3, DM, EP)
        box(PO, *tra(s, WD, 1.55), 1.0, 6.2, -0.1, 0.16)
        box(CN, *tra(s, 1.2, 5.85), 14.5, 14.85, -0.5, 0.40)
    box(PI, -5.2, 5.2, 14.6, 15.7, DM, -0.10), box(PI, -4.2, 4.2, 14.6, 16.0, DM, 0.15), box(PO, -1.7, 1.7, 5.9, 6.22, 0.0, 0.28)
    prisma(PI, [(-1.8, 16.0), (1.8, 16.0), (0.45, 16.9), (-0.45, 16.9)], -0.5, 0.1)
    for i, (w, e) in enumerate(GRAD):
        box(GR, -w, w, FONDO if i == 0 else ZSG / 6 * i - 0.05, ZSG / 6 * (i + 1), -0.1, e)
    for x0, x1, d0, d1, z in ((*NAV, 14.6), (*TRA, 14.6), (*CORO, 12.3), (*SAG, 10.7), (-W, -5.2, -15.3, -0.6, 7.45), (5.2, W, -15.3, -0.6, 7.45), (-W, -W + 0.45, -17.8, -15.2, 7.4), (W - 0.45, W, -17.8, -15.2, 7.4), (-5.3, -4.65, -37.2, -31.6, 14.9)):
        box(IN, x0, x1, FONDO, z, d0, d1)


def texture():
    chiaro, bruno, grigio, nero = (0.770, 0.700, 0.575), (0.590, 0.470, 0.320), (0.545, 0.515, 0.455), (0.300, 0.275, 0.225)
    t = {MU: intonaco(MU, 11, (((0.590, 0.548, 0.470), 0.40, 0.55), ((0.725, 0.662, 0.545), 0.30, 0.60), ((0.525, 0.490, 0.425), 0.14, 0.45)), (((0.500, 0.468, 0.405), 0.95, 0.32),)),
         PI: intonaco(PI, 12, (((0.630, 0.585, 0.510), 0.40, 0.65), ((0.750, 0.676, 0.570), 0.28, 0.65)), (((0.480, 0.455, 0.410), 0.90, 0.40),)),
         IN: intonaco(IN, 13, (((0.620, 0.595, 0.540), 0.38, 0.65), ((0.760, 0.735, 0.675), 0.30, 0.60)), (((0.500, 0.480, 0.435), 0.90, 0.45),)),
         TE: intonaco(TE, 14, (((0.660, 0.648, 0.612), 0.36, 0.55), ((0.835, 0.825, 0.790), 0.30, 0.55)), (), 128),
         UM: intonaco(UM, 15, (((0.400, 0.380, 0.340), 0.45, 0.70), ((0.560, 0.530, 0.475), 0.25, 0.60)), (((0.360, 0.340, 0.305), 0.80, 0.45),), 128),
         NI: intonaco(NI, 16, (((0.690, 0.505, 0.310), 0.36, 0.65), ((0.775, 0.690, 0.555), 0.34, 0.70)), (), 128),
         CO: pietra(CO, 21, 0.055, ((chiaro, 0.25), (bruno, 0.30), (grigio, 0.18)), 0.010, lungo=2.0), CN: pietra(CN, 22, 0.085, (((0.580, 0.530, 0.430), 0.38), ((0.310, 0.290, 0.235), 0.42)), 0.035),
         FR: pietra(FR, 23, 0.050, ((chiaro, 0.25), (bruno, 0.22), (grigio, 0.20)), 0.010, lungo=2.0), DE: pietra(DE, 24, 0.050, ((chiaro, 0.20), (bruno, 0.30)), 0.006),
         TL: pietra(TL, 25, 0.060, (((0.640, 0.600, 0.530), 0.32), ((0.420, 0.395, 0.350), 0.36)), 0.015), PO: pietra(PO, 26, 0.050, (((0.735, 0.690, 0.605), 0.32), ((0.540, 0.495, 0.425), 0.28)), 0.012),
         GR: conci(GR, 27, 9, 0.060, (((0.570, 0.555, 0.515), 0.30), ((0.400, 0.385, 0.350), 0.30)), 0.004, 0.80, 128, (28, 60)), PV: F.legno(PV, 28)}
    return t


def _tieni(x, d, z):
    """nicchie, vetrata e finestrelle: si vedono solo di sbieco."""
    x = abs(x)
    return -0.40 < d < 0.02 and (x < 0.95 and (7.0 < z < 9.9 or 11.2 < z < 14.4) or abs(x - 3.0) < 0.7 and 11.2 < z < 13.7 or abs(x - 7.57) < 0.65 and 3.8 < z < 8.3)


if __name__ == "__main__":
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    F.costruisci([muri, nicchie, trabeazione, attico, pilastri, portale, gradini, navata], masse, (MU, PI, CO, CN, FR, TL, NI, PO, PV, BU, VE, FE, GR, GT, IN, TE, UM), (DE,), texture,
                 F.occhi(W, 16.5, -43.0), _tieni, {FE: r(0.12, 0.01), BU: r(0.08, 0.0), VE: r(0.14, 0.02), GT: r(0.05, 0.006)})
