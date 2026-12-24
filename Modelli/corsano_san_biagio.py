"""
Chiesa di San Biagio a Corsano, la parrocchiale moderna (inaugurata nel 1967): aula esagonale alta sopra un corpo basso rivestito di travertino,
portico coi pilastri di cemento lungo la piazza, statua del santo dentro il taglio della pensilina, campanile a tre punte di mattoni alto 31 m.
Com'è oggi: esagono intonacato di rosa, tetto e gronda color mattone, campanile rifatto uguale nel 2024.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/corsano_san_biagio.blend --python Modelli/corsano_san_biagio.py [-- bozza]
    blender -b Modelli/corsano_san_biagio.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme, scala da ortofoto e Carta Tecnica (Tools/sorgenti/corsano_san_biagio/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x dal centro dell'esagono (a destra di chi guarda), d verso la piazza (0 = centro dell'esagono), z dalla piazza.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import lastra, scolpisci, solido, specchia, su_faccia, viso  # noqa: E402

ID = "corsano_san_biagio"
P_ = "cosb_"
TR, PI, IN, RO, MA, TE, CE, MT, PO, BR, MB, VE, AZ, BU, LE, SO, RS, FE, GR = (P_ + n for n in (
    "travertino", "gradini", "intonaco", "rosa", "gronda", "tetto", "cemento", "mattoni", "porfido", "bronzo", "marmo", "vetrata", "vetro_chiaro", "buio", "portone",
    "soffitto", "grata", "ferro", "terrazza"))
kit.COLORS.update({
    TR: (0.800, 0.715, 0.560), PI: (0.790, 0.760, 0.690), IN: (0.840, 0.700, 0.480), RO: (0.880, 0.700, 0.570), MA: (0.600, 0.300, 0.170), TE: (0.730, 0.520, 0.440), CE: (0.605, 0.570, 0.490),
    MT: (0.710, 0.435, 0.230), PO: (0.320, 0.185, 0.160), BR: (0.200, 0.265, 0.240), MB: (0.830, 0.805, 0.740), VE: (0.200, 0.290, 0.350), AZ: (0.400, 0.540, 0.590), BU: (0.050, 0.045, 0.045),
    LE: (0.400, 0.240, 0.150), SO: (0.740, 0.735, 0.710), RS: (0.440, 0.170, 0.115), FE: (0.130, 0.120, 0.115), GR: (0.760, 0.720, 0.630)})
kit.TILE.update({TR: 2.0, PI: 3.0, IN: 4.0, RO: 4.0, MA: 2.0, TE: 4.0, CE: 3.0, MT: 2.4, PO: 1.5, BR: 1.0, MB: 2.0, VE: 1.0, AZ: 1.0, BU: 1.0, LE: 1.0, SO: 4.0, RS: 0.6, FE: 1.0, GR: 5.0})

A, B_ = (-10.0, 12.0), (10.0, 12.0)                        # il punto del luogo sta 12 m davanti al centro dell'esagono
AP, RV, HV = 9.29, 10.38, 0.60                             # esagono: apotema dei muri, distanza e mezza larghezza degli spigoli smussati
ZM, ZE, ZC = 16.20, 16.72, 18.10                           # muro, orlo della gronda, colmo
REG = 11.80                                                # vertici della gronda
ZP, Z0, Z1, ZR = 0.60, 5.43, 6.75, 6.25                    # pedana, sotto e sopra della fascia gialla, terrazza
DF, DM = 21.50, 16.60                                      # filo della pensilina, muro della facciata
XF0, XF1 = -9.59, 19.88
PIL = (-7.62, -2.42, 2.78, 8.30, 13.65)                    # pilastri del portico
PIANTA = [(-12.54, 16.6), (9.8, 16.6), (17.2, 5.0), (14.2, 0.0), (8.6, -9.3), (5.7, -14.0), (-5.1, -14.0), (-8.0, -9.6), (-12.1, -2.5), (-16.8, 4.5), (-11.5, 12.8), (-13.55, 14.92)]
PENSILINA = [(-13.55, 14.92), (XF0, DF), (XF1, DF), (20.85, 18.2), (20.7, 16.9), (9.6, 16.9), (9.6, 16.5), (-12.54, 16.5)]
CX, CD = 18.73, 15.89                                      # campanile
TT_ = (5.60, 10.92, 16.20, 21.51, 27.66)                   # fasce di cemento


def polo(r, a):
    return r * math.cos(a), r * math.sin(a)


def verso(p, q, f):
    """disegna f(mezza larghezza) sulla faccia p -> q della pianta."""
    w, base = su_faccia(p, q)
    f(w)
    kit.frame[:] = base


# ---- aula esagonale ----------------------------------------------------------------------------------------------------------
def esagono():
    lati = []
    for k in range(6):
        a = math.pi / 3 * (2 - k)                             # da sinistra a destra per chi guarda da fuori
        n, t = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))
        lati.append(((RV * n[0] - HV * t[0], RV * n[1] - HV * t[1]), (RV * n[0] + HV * t[0], RV * n[1] + HV * t[1])))
    for k in range(6):
        (p, q), (r, _) = lati[k], lati[(k + 1) % 6]
        verso(p, q, spigolo)
        davanti = abs((q[0] + r[0]) / 2) < 0.1 and q[1] > 0
        verso(q, r, vetrata if davanti else (lambda w: box(RO, -w, w, Z1 - 0.6, ZM, -0.4, 0.0)))
        if k == 5:                                         # il pluviale accanto alla finestra d'angolo
            verso(q, r, lambda w: tube(MA, (w - 0.25, 6.2, 0.07), (w - 0.25, 10.2, 0.07), 0.05, seg=6))


def spigolo(w):
    e = 0.44
    alta = [(-e, 14.18), (e, 14.18), (e, 15.27), (0.20, 15.95), (-0.20, 15.95), (-e, 15.27)]
    solido(RO, rett(-w, w, Z1 - 0.6, ZM), [(rett(-e, e, 7.4, 9.30), None), (rett(-e, e, 10.24, 13.21), None), (alta, None)], -0.40, 0.0)
    for z0, z1, zv in ((7.4, 9.30, 8.6), (10.24, 13.21, 11.7), (14.18, 15.27, 14.3)):
        box(VE, -e, e, z0, zv, -0.24, -0.20)
        box(AZ, -e, e, zv, z1, -0.24, -0.20)
        for x in (-e + 0.035, e - 0.035):
            box(FE, x - 0.035, x + 0.035, z0, z1, -0.22, -0.13)
        for z in (z0 + 0.03, zv, z1 - 0.03):
            box(FE, -e, e, z - 0.03, z + 0.03, -0.22, -0.13)
        box(PI, -e - 0.03, e + 0.03, z0 - 0.05, z0, -0.2, 0.05)
    v = [kit.P(*p) for p in ((-e, 15.27, -0.01), (e, 15.27, -0.01), (0.20, 15.95, -0.24), (-0.20, 15.95, -0.24), (-e, 15.27, -0.34), (e, 15.27, -0.34), (0.20, 15.95, -0.34), (-0.20, 15.95, -0.34))]
    kit.add(MA, v, [[0, 1, 2, 3], [5, 4, 7, 6], [4, 5, 1, 0], [1, 5, 6, 2], [3, 2, 6, 7], [4, 0, 3, 7]])


def vetrata(w):
    """la faccia verso la piazza, con la vetrata esagonale legata a piombo."""
    hw, hh, zc = 1.70, 1.46, 11.73
    es = lambda k: [(hw * k, zc), (hw * k / 2, zc + hh * k), (-hw * k / 2, zc + hh * k), (-hw * k, zc), (-hw * k / 2, zc - hh * k), (hw * k / 2, zc - hh * k)]
    solido(RO, rett(-w, w, Z1 - 0.6, ZM), [(es(0.95), None)], -0.45, 0.0)
    scultura.anello(MA, es(0.90), es(1.0), [(0, -0.05), (0, 0.10), (1, 0.10), (1, -0.05)])
    scultura.anello(SO, es(0.86), es(0.93), [(0, -0.33), (0, -0.05), (1, -0.05), (1, -0.33)])
    prisma(VE, es(0.92), -0.36, -0.31)
    raggio = lambda t: 0.90 / max(abs(math.sin(t)) / hh, abs(math.cos(t)) / hw + abs(math.sin(t)) / (2 * hh))
    for r, n in ((0.40, 18), (0.80, 24)):
        pt = [(polo(r, 2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            tube(BU, (pt[i][0], zc + pt[i][1], -0.30), (pt[(i + 1) % n][0], zc + pt[(i + 1) % n][1], -0.30), 0.018, seg=4)
    prisma(AZ, [(0.385 * math.cos(math.pi * i / 8), zc + 0.385 * math.sin(math.pi * i / 8)) for i in range(16)], -0.32, -0.305)
    for i in range(10):
        t = 2 * math.pi * (i + 0.5) / 10
        (x0, y0), (x1, y1) = polo(0.40, t), polo(0.80, t)
        tube(BU, (x0, zc + y0, -0.30), (x1, zc + y1, -0.30), 0.016, seg=4)
        t += math.pi / 10
        (x0, y0), (x1, y1) = polo(0.80, t), polo(raggio(t), t)
        tube(BU, (x0, zc + y0, -0.30), (x1, zc + y1, -0.30), 0.016, seg=4)


def tetto():
    def giro(mat, prof):
        """fascia chiusa che gira attorno all'esagono: prof = [(raggio ai vertici, z)] in cerchio."""
        n = len(prof)
        v = [kit.P(x, z, d) for r, z in prof for x, d in (polo(r, math.pi / 3 * k) for k in range(6))]
        kit.add(mat, v, [[6 * j + k, 6 * j + (k + 1) % 6, 6 * ((j + 1) % n) + (k + 1) % 6, 6 * ((j + 1) % n) + k] for j in range(n) for k in range(6)])
    # la gronda col soffitto inclinato; sopra, l'orlo, il canale e le falde
    giro(MA, [(AP / 0.866 - 0.05, ZM - 0.10), (REG - 0.04, ZE - 0.27), (REG, ZE - 0.24), (REG, ZE), (10.0, ZE)])
    giro(TE, [(REG - 0.02, ZE - 0.05), (REG - 0.02, ZE + 0.01), (REG - 0.14, ZE + 0.01), (REG - 0.18, ZE - 0.09), (10.45, ZE - 0.09), (10.40, ZE + 0.12), (0.25, ZC), (0.25, ZM)])
    for k in range(6):                                     # costoloni e pilette
        x, d = polo(1.0, math.pi / 3 * k)
        tube(MA, (10.3 * x, ZE + 0.13, 10.3 * d), (0.2 * x, ZC + 0.01, 0.2 * d), 0.06, seg=4)
    box(CE, -0.32, 0.32, ZC - 0.2, ZC + 0.22, -0.32, 0.32)
    box(CE, -0.055, 0.055, ZC, 22.04, -0.055 + 0.1, 0.155)
    box(CE, -0.66, 0.66, 21.08, 21.19, 0.05, 0.15)


# ---- corpo basso ---------------------------------------------------------------------------------------------------------------
def parete(w, luci=(), lesene=(), a=None, b=None, vano=None):
    """muro di travertino con la fascia gialla: luci = feritoie sotto la fascia, lesene = pilastrini di cemento (posizioni lungo il muro)."""
    a, b = -w if a is None else a, w if b is None else b
    fori = [(rett(x0, x1, 5.06, 5.40), -0.25) for x0, x1 in luci]
    solido(TR, rett(a, b, -0.1, Z0 + 0.02), fori + ([(vano, None)] if vano else []), -0.35, 0.0)
    for x0, x1 in luci:
        box(BU, x0, x1, 5.06, 5.40, -0.249, -0.22)
        for i in range(1, int((x1 - x0) / 0.42)):
            x = x0 + (x1 - x0) * i / int((x1 - x0) / 0.42)
            box(CE, x - 0.02, x + 0.02, 5.06, 5.40, -0.24, -0.12)
    for x in lesene:
        box(CE, x - 0.15, x + 0.15, -0.1, Z0, -0.1, 0.035)
    box(IN, a, b, Z0, Z1, -0.25, 0.05)
    box(CE, a, b, Z1, Z1 + 0.035, -0.28, 0.08)


PORTA = specchia([(0.0, 4.20), (1.30, 4.20), (1.30, 0.58)], 0.0)
MOSTRA = [(0.27, 5.42), (0.27, 5.27), (0.36, 5.27), (0.36, 5.05), (0.46, 5.05), (0.46, 4.90), (0.56, 4.90), (0.56, 4.74), (1.55, 4.74), (1.55, 4.84), (1.87, 4.84), (1.87, 4.14), (1.80, 4.14), (1.80, 3.74), (1.73, 3.74),
          (1.73, 3.44), (1.66, 3.44), (1.66, 3.18), (1.58, 3.18), (1.58, 1.56), (1.66, 1.56), (1.66, 1.26), (1.73, 1.26), (1.73, 0.98), (1.80, 0.98), (1.80, 0.58)]


def portale():
    c = 0.29
    gira = lambda pl: [(c + x, z) for x, z in pl]
    solido_ = lambda mezzo, foro, d0, d1: solido(PO, gira(specchia(mezzo)), [(gira(foro), None)], d0, d1)
    foro = [(-1.30, 0.62), (1.30, 0.62), (1.30, 4.20), (-1.30, 4.20)]
    solido_([(0.27, 5.42)] + MOSTRA[1:-1] + [(1.80, 0.56)], foro, DM - 0.30, DM + 0.09)
    m2 = [(0.17, 5.34), (0.17, 5.12), (0.27, 5.12), (0.27, 4.92), (0.37, 4.92), (0.37, 4.62), (1.72, 4.62), (1.72, 4.22), (1.62, 4.22), (1.62, 3.60), (1.48, 3.60), (1.48, 1.10), (1.62, 1.10), (1.62, 0.57)]
    solido_(m2, foro, DM, DM + 0.17)
    m3 = [(0.08, 5.22), (0.08, 4.94), (0.17, 4.94), (0.17, 4.50), (1.40, 4.50), (1.40, 0.58)]
    solido_(m3, foro, DM, DM + 0.25)
    # il portone: quadri tutto intorno, porta piccola con gli angoli smussati
    d = DM - 0.22
    box(LE, c - 1.30, c + 1.30, 0.58, 4.20, d - 0.08, d)
    pic = [(c - 0.52, 0.70), (c + 0.52, 0.70), (c + 0.52, 3.18), (c + 0.36, 3.36), (c - 0.36, 3.36), (c - 0.52, 3.18)]
    prisma(BU, pic, d - 0.02, d + 0.015)
    gr = [(c + (x - c) * 1.13, z + (0.07 if z > 2 else -0.0)) for x, z in pic]
    scultura.anello(LE, pic, gr, [(0, d - 0.02), (0, d + 0.05), (1, d + 0.05), (1, d - 0.02)])
    for s in (-1, 1):
        for i in range(5):
            z = 0.72 + i * 0.56
            box(LE, *sorted((c + s * 0.66, c + s * 1.22)), z, z + 0.48, d - 0.02, d + 0.045)
    for i in range(4):
        x = c - 1.22 + i * 0.62
        box(LE, x, x + 0.56, 3.54, 4.10, d - 0.02, d + 0.045)
    box(MB, c - 1.42, c + 1.42, ZP - 0.02, ZP + 0.11, DM - 0.35, DM + 0.42)


def corpo_basso():
    n = len(PIANTA)
    for i in range(n):
        p, q = PIANTA[i], PIANTA[(i + 1) % n]
        w = math.dist(p, q) / 2
        if i == 0:
            m = (p[0] + q[0]) / 2
            foro = [(0.29 + x - m, z) for x, z in ((-1.42, 0.3), (1.42, 0.3), (1.42, 4.45), (-1.42, 4.45))]
            f = lambda w: parete(w, [(a - m, b - m) for a, b in ((-12.1, -9.50), (-9.20, -7.45), (-7.10, -5.60), (6.00, 7.58), (7.90, 9.45))], [-7.26 - m, 7.74 - m, -12.39 - m, 9.64 - m], vano=foro)
        elif i in (1, 9):
            v = 1 if i == 9 else -1                        # le ali: feritoie e lesena centrale, misurate a sinistra e ripetute a destra
            luci = [(4.92 - b, 4.92 - a) for a, b in ((0.35, 2.60), (2.86, 4.68), (5.02, 6.85), (7.10, 9.40))]
            f = lambda w, luci=luci, v=v: parete(w, sorted((a, b) if v > 0 else (-b, -a) for a, b in luci), [v * 0.07, -w + 0.15, w - 0.15])
        elif i == 5:
            f = lambda w: parete(w, [(-4.6, -1.6), (1.6, 4.6)], [-w + 0.15, 0.0, w - 0.15])
        else:
            f = lambda w: parete(w, [(-w + 0.7, -0.4), (0.4, w - 0.7)] if w > 3 else [], [-w + 0.15, w - 0.15])
        verso(p, q, f)
    lastra(GR, PIANTA, ZR - 0.2, ZR)
    # i due corpi piccoli dietro (altezza stimata)
    for pl in ([(14.2, 0.0), (16.1, -2.3), (11.4, -9.6), (8.6, -9.3)], [(-8.0, -9.6), (-9.1, -10.4), (-13.1, -3.4), (-12.1, -2.5)]):
        lastra(TR, pl, -0.1, 3.30)
        lastra(IN, pl, 3.30, 3.62)
        lastra(GR, pl, 3.60, 3.64)
    # cordoli sulla terrazza, dalle punte dell'esagono verso gli spigoli
    for p, q in (((-5.6, 9.2), (-11.6, 12.7)), ((-10.4, 0.4), (-16.4, 4.4)), ((5.6, 9.2), (12.2, 12.6)), ((10.4, 0.6), (16.8, 4.9)), ((-4.2, 9.0), (-4.2, 16.5)), ((5.4, 9.0), (5.4, 16.5))):
        verso(p, q, lambda w: box(IN, -w, w, ZR - 0.1, ZR + 0.32, -0.15, 0.15))


# ---- portico ---------------------------------------------------------------------------------------------------------------------
def portico():
    dentro = [(-13.4, 14.92), (XF0 + 0.05, DF - 0.12), (XF1 - 0.08, DF - 0.12), (20.72, 18.2), (20.58, 17.0), (9.6, 17.0), (9.6, 16.5), (-12.44, 16.5)]
    lastra(SO, dentro, Z0 + 0.03, Z0 + 0.12)
    lastra(GR, dentro, 5.75, 5.92)
    f = lambda p, q, z1=Z1: verso(p, q, lambda w: (box(IN, -w, w, Z0, z1, -0.18, 0.0), box(CE, -w, w, z1, z1 + 0.035, -0.22, 0.035)))
    f((-13.52, 14.98), (XF0, DF))
    f((XF0, DF), (-3.13, DF))
    f((-2.85, DF), (3.15, DF), 5.96)
    f((3.43, DF), (XF1, DF))
    f((XF1, DF), (20.85, 18.2))
    f((20.85, 18.2), (20.7, 16.9))
    f((20.7, 16.9), (9.8, 16.9))
    box(IN, -8.9, -3.1, 5.9, 6.30, 18.95, 19.25)
    box(IN, 3.4, 20.4, 5.9, 6.30, 18.95, 19.25)
    for x in PIL:
        box(CE, x - 0.225, x + 0.225, ZP - 0.05, Z0 + 0.05, 18.68, 19.13)
    # il taglio della pensilina attorno alla statua: due spalle che scendono all'indietro, fondo a tre lati
    for x0, x1 in ((-3.13, -2.85), (3.15, 3.43)):
        kit.wedge(IN, x0, x1, [(DF + 0.03, Z0), (DF + 0.03, 7.30), (19.4, 6.98), (19.4, Z0 + 0.2)])
        kit.wedge(CE, x0 - 0.02, x1 + 0.02, [(DF + 0.05, 7.30), (DF + 0.05, 7.335), (19.4, 7.015), (19.4, 6.98)])
    for p, q in (((-2.97, 19.45), (-1.45, 17.45)), ((-1.45, 17.45), (1.75, 17.45)), ((1.75, 17.45), (3.29, 19.45))):
        verso(p, q, lambda w: (box(IN, -w - 0.05, w + 0.05, 5.8, 6.95, -0.10, 0.10), box(CE, -w - 0.05, w + 0.05, 6.95, 6.985, -0.12, 0.12)))
    lastra(PI, [(-2.9, 19.4), (-2.9, DF - 0.15), (3.2, DF - 0.15), (3.2, 19.4), (1.7, 17.5), (-1.4, 17.5)], 5.90, 5.94)
    kit.inscription("SAN BIAGIO", -1.05, 1.45, 5.735, 0.205, DF + 0.03, FE, 2)
    kit.inscription("SAN BIAGIO", -1.05, 1.45, 5.735, 0.205, DF + 0.012, BU, 2)
    for x in (-5.4, 0.1, 5.4, 11.0, 16.2):                 # lampade sotto la pensilina
        box(FE, x - 0.45, x + 0.45, Z0 - 0.05, Z0 + 0.04, 20.15, 20.30)
        box(MB, x - 0.42, x + 0.42, Z0 - 0.06, Z0, 20.17, 20.28)


def pedana():
    """tre gradini e il piano del portico, che gira anche lungo l'ala sinistra; davanti alla porta il blocco con la scritta."""
    def giro(i):
        e = 0.32 * i
        return [(-18.1 + e, 3.4), (-15.7 + e * 1.05, 14.5), (-15.8 + e * 1.05, 16.3), (-12.0 + e * 0.8, 24.5 - e), (21.4 - e, 24.5 - e), (22.9 - e, 14.0), (22.9 - e, 12.4), (12.6, 12.4), (9.9, 16.4), (-12.5, 16.4), (-13.4, 14.8), (-11.7, 12.7), (-16.9, 4.4), (-16.6, 3.4)]
    for i in range(4):
        z = ZP * (i + 1) / 4
        lastra(PI, giro(i), z - 0.19, z)
    b = [(-2.95, 21.0), (-2.95, 24.7), (-2.35, 25.3), (1.85, 25.3), (2.45, 24.7), (2.45, 21.0)]
    lastra(MB, b, -0.1, ZP + 0.004)
    for t, x0, x1, z in (("QUESTA È PROPRIO", -1.55, -0.45, 0.515), ("LA CASA DI DIO", -1.25, -0.35, 0.375), ("QUESTA È", -0.85, -0.25, 0.235), ("LA PORTA DEL CIELO", -0.9, 0.35, 0.095)):
        kit.inscription(t, x0, x1, z, 0.075, 25.304, FE, 2)
    tube(FE, (-14.05, 0.6, 14.5), (-14.05, 1.45, 14.5), 0.025, seg=6)
    tube(FE, (-14.05, 1.45, 14.5), (-13.3, 1.5, 12.9), 0.025, seg=6)
    tube(FE, (-13.3, 1.5, 12.9), (-13.3, 0.6, 12.9), 0.025, seg=6)


# ---- statua ----------------------------------------------------------------------------------------------------------------------
def santo(m):
    """San Biagio vescovo, 2,00 con la mitra: piviale largo aperto davanti, mano alzata a benedire, l'altra (in m) sull'asta."""
    q = [("b", (0, 0.03, 0.0), (0.30, 0.03, 0.22)), ("t", (0, 0.05, 0.02), (0, 1.00, 0.0), 0.255, 0.185), ("u", (0, 1.12, 0.0), (0.24, 0.27, 0.165)), ("u", (0, 1.29, -0.01), (0.285, 0.095, 0.150)), ("c", (0, 1.30, 0.01), (0, 1.44, 0.03), 0.080, 0.064)]
    q += viso(0.0, 1.545, 0.050, 0.122, 0.13, 0)
    q += [("t", (0, 1.60, 0.02), (0, 1.70, 0.015), 0.122, 0.146), ("t", (0, 1.69, 0.015), (0, 1.84, 0.01), 0.146, 0.100), ("t", (0, 1.83, 0.01), (0, 2.00, 0.0), 0.100, 0.022)]
    for s in (-1, 1):                                      # il piviale: spalle, lati fino a terra, orlo davanti e bavero
        q += [("c", (s * 0.255, 1.22, -0.02), (s * 0.315, 0.74, 0.0), 0.095, 0.092), ("c", (s * 0.315, 0.74, 0.0), (s * 0.330, 0.24 if s < 0 else 0.34, 0.0), 0.092, 0.080), ("c", (s * 0.24, 1.10, -0.10), (s * 0.25, 0.10, -0.12), 0.10, 0.10),
              ("c", (s * 0.075, 1.36, 0.12), (s * 0.115, 1.10, 0.185), 0.036, 0.034), ("c", (s * 0.115, 1.10, 0.185), (s * 0.235, 0.62, 0.180), 0.034, 0.030), ("c", (s * 0.235, 0.62, 0.180), (s * 0.290, 0.20, 0.150), 0.030, 0.034)]
        q += [("c", (s * 0.355, 0.95 - 0.1 * i, 0.06 - 0.06 * i), (s * 0.385, 0.32 + 0.05 * i, 0.07 - 0.07 * i), 0.026, 0.034) for i in range(3)]
    q += [("c", (0, 1.15, -0.10), (0, 0.10, -0.13), 0.12, 0.13), ("u", (0.0, 1.13, 0.195), (0.045, 0.040, 0.030))]
    q += [("c", (a, za, 0.165), (b, 0.09, 0.235 - abs(b) * 0.25), r0, r1) for a, za, b, r0, r1 in ((-0.10, 0.86, -0.17, 0.018, 0.034), (-0.055, 0.98, -0.085, 0.016, 0.028), (0.00, 0.90, -0.01, 0.017, 0.036), (0.045, 1.00, 0.075, 0.015, 0.027), (0.09, 0.84, 0.155, 0.018, 0.035))]
    q += [("u", (a, 0.075, 0.235), (0.055, 0.036, 0.085)) for a in (-0.10, 0.11)]
    q += [("c", (-0.27, 1.23, 0.02), (-0.345, 1.06, 0.09), 0.080, 0.074), ("c", (-0.345, 1.06, 0.09), (-0.335, 1.34, 0.17), 0.070, 0.040), ("c", (-0.345, 1.10, 0.10), (-0.365, 0.80, 0.10), 0.062, 0.040), ("u", (-0.333, 1.40, 0.18), (0.044, 0.060, 0.032))]
    q += [("c", (-0.333 + 0.02 * i, 1.42, 0.18), (-0.336 + 0.036 * i, 1.55 - 0.03 * abs(i), 0.19), 0.019, 0.013) for i in (-1, 0, 1)]
    g = (0.33, 1.05, 0.08)
    q += [("c", (0.27, 1.23, 0.02), g, 0.080, 0.074), ("c", g, m, 0.070, 0.038), ("c", (0.34, 1.08, 0.10), (0.36, 0.78, 0.09), 0.062, 0.040), ("u", m, (0.050, 0.050, 0.046))]
    return q


def statua():
    x, d = 0.08, 19.45
    # il piede di porfido, in due metà che si allargano a gradini
    for s in (-1, 1):
        for i, (b, z0, z1) in enumerate(((0.42, 5.92, 6.22), (0.50, 6.22, 6.40), (0.58, 6.40, 6.58), (0.67, 6.58, 6.76), (0.76, 6.76, 7.02))):
            box(PO, *sorted((x + s * 0.08, x + s * b)), z0, z1, d - b, d + b)
    box(PO, x - 0.10, x + 0.10, 5.92, 8.0, d - 0.55, d + 0.55)
    box(PO, x - 1.0, x + 1.0, 6.98, 7.98, d - 0.10, d + 0.10)
    box(PO, x - 0.10, x + 0.10, 6.98, 7.98, d - 1.0, d + 1.0)
    # quattro blocchi di pietra chiara, intagliati a elle una dentro l'altra
    for sx in (-1, 1):
        for sd in (-1, 1):
            for i in range(6):                             # la lastra davanti è la più sporgente, le altre rientrano di 5 cm l'una
                b, f, z0 = 0.72 + 0.05 * i, 1.22 - 0.05 * i, 7.50 - 0.105 * i
                for ax, ad in ((b, f), (f, b)):
                    box(MB, *sorted((x + sx * 0.10, x + sx * ax)), z0, 8.02 - 0.004 * i, *sorted((d + sd * 0.10, d + sd * ad)))
    box(PO, x - 0.78, x + 0.78, 7.98, 8.12, d - 0.78, d + 0.78)
    box(PO, x - 0.62, x + 0.62, 8.12, 8.24, d - 0.62, d + 0.62)
    box(PO, x - 0.46, x + 0.46, 8.24, 8.33, d - 0.46, d + 0.46)
    # quinte di marmo ai lati
    prisma(MB, [(-2.25, 5.94), (-0.62, 5.94), (-0.62, 6.72), (-1.35, 6.72), (-2.25, 6.42)], 18.35, 18.50)
    prisma(MB, [(2.41, 5.94), (0.78, 5.94), (0.78, 6.72), (1.51, 6.72), (2.41, 6.42)], 18.35, 18.50)
    # San Biagio benedice con la mano a sinistra di chi guarda e tiene la croce a due bracci nell'altra
    asta0, asta1 = (0.17, 0.06, 0.30), (0.52, 1.99, 0.17)
    m = tuple(a + (b - a) * 0.66 for a, b in zip(asta0, asta1))
    fig = scolpisci("corsano_biagio", santo(m), 0.0115, 5600, 1)
    scultura.posa(BR, fig, x, 8.31, d - 0.02, 1.25)
    p = lambda q: (x + 1.25 * q[0], 8.31 + 1.25 * q[1], d - 0.02 + 1.25 * q[2])
    tube(BR, p(asta0), p(asta1), 0.022, seg=6)
    for t, l in ((0.90, 0.11), (0.96, 0.08)):
        c = [a + (b - a) * t for a, b in zip(asta0, asta1)]
        tube(BR, p((c[0] - l, c[1] + l * 0.17, c[2])), p((c[0] + l, c[1] - l * 0.17, c[2])), 0.018, seg=6)


# ---- campanile -------------------------------------------------------------------------------------------------------------------
def punta(k, l, r, h):
    """spigolo della punta k (0 = verso la piazza, 1 = a sinistra, 2 = a destra); l = lato in senso orario o antiorario."""
    t = math.pi / 2 + 2 * math.pi / 3 * k
    return CX + r * math.cos(t) - l * h * math.sin(t), CD + r * math.sin(t) + l * h * math.cos(t)


def stella(r, h, rc):
    q = []
    for k in range(3):
        q += [punta(k, -1, r, h), punta(k, 1, r, h), punta(k + 0.5, 0, rc, 0)]
    return q[::-1]


def campanile():
    R, H, C = 3.19, 0.85, 1.87
    lastra(TR, stella(R, H, C), -0.1, Z0 + 0.3)
    lastra(CE, stella(R + 0.03, H + 0.02, C + 0.03), Z0 + 0.28, TT_[0] + 0.25)
    zt = TT_[-1]
    for k in range(3):
        kc = [punta(k + 0.5, 0, C, 0), punta(k - 0.5, 0, C, 0)]
        for l, c in ((1, kc[0]), (-1, kc[1])):
            a = punta(k, l, R, H)
            p, q = (c, a) if l > 0 else (a, c)
            p, q = (p, q) if (q[0] - p[0]) * ((p[1] + q[1]) / 2 - CD) - (q[1] - p[1]) * ((p[0] + q[0]) / 2 - CX) > 0 else (q, p)
            capo = 1 if math.dist(q, c) < 1e-6 else -1     # da che parte sta l'angolo rientrante

            def faccia(w, capo=capo):
                box(MT, -w, w, TT_[0], zt - 0.3, -0.28, 0.0)
                box(CE, *sorted((capo * (w - 0.19), capo * (w + 0.012))), TT_[0], zt - 0.3, -0.2, 0.022)
                for z in TT_[1:-1]:
                    box(CE, -w, w, z - 0.17, z, -0.30, 0.02)
                # parapetto della cella: grata rossa in un telaio di cemento
                box(RS, -w + 0.05, w - 0.05, zt + 0.12, zt + 0.92, -0.16, -0.08)
                for z in (zt + 0.06, zt + 0.92):
                    box(CE, -w, w, z, z + 0.09, -0.20, -0.02)
                for x in (-w + 0.05, w - 0.05):
                    box(CE, x - 0.05, x + 0.05, zt, zt + 0.95, -0.20, -0.02)
            verso(p, q, faccia)
        a, b = punta(k, 1, R, H), punta(k, -1, R, H)

        def testa(w):
            for z in TT_[1:-1]:
                box(CE, -w + 0.02, w - 0.02, z - 0.55, z + 0.03, -0.42, -0.06)
            box(CE, -w, w, zt - 0.75, zt - 0.2, -0.42, -0.02)
            box(BU, -w + 0.25, w - 0.25, TT_[0], zt - 0.3, -1.42, -1.36)
            box(RS, -w + 0.05, w - 0.05, zt + 0.12, zt + 0.92, -0.16, -0.08)
            for z in (zt + 0.06, zt + 0.92):
                box(CE, -w, w, z, z + 0.09, -0.20, -0.02)
        verso(a, b, testa)
        if k == 0:                                         # targa e feritoia sulla punta verso la piazza
            verso(a, b, lambda w: (box(BU, -0.45, 0.45, 5.02, 5.36, -0.1, 0.01), box(MB, -0.42, 0.42, 2.6, 4.2, -0.1, 0.03)))
        x, d = kc[0]
        kx, kd = CX + (x - CX) * 0.90, CD + (d - CD) * 0.90
        kit.cyl(CE, kx, kd, zt, 30.6, 0.21, seg=8)
        # campana col suo castello di ferro
        t = math.pi / 2 + 2 * math.pi / 3 * k
        bx, bd = CX + 1.75 * math.cos(t), CD + 1.75 * math.sin(t)
        kit.lathe(BR, bx, bd, 28.72, [(0.0, 0.44), (0.06, 0.42), (0.25, 0.32), (0.55, 0.26), (0.72, 0.17), (0.78, 0.05)], seg=12)
        ox, od = -math.sin(t) * 0.62, math.cos(t) * 0.62
        tube(FE, (bx - ox, 29.58, bd - od), (bx + ox, 29.58, bd + od), 0.05, seg=6)
        for s in (-1, 1):
            tube(FE, (bx + s * ox, zt, bd + s * od), (bx + s * ox, 30.5, bd + s * od), 0.04, seg=6)
    lastra(CE, stella(R + 0.13, H + 0.10, C + 0.12), zt - 0.32, zt)
    # cappello: una stella a tre punte che si apre verso l'alto
    n = 9
    giri = [(stella(R - 0.25, H - 0.15, C - 0.15), 30.40), (stella(3.40, 0.98, 1.85), 30.62), (stella(3.40, 0.98, 1.85), 31.05), (stella(3.25, 0.90, 1.70), 31.09)]
    v = [kit.P(x, z, d) for pl, z in giri for x, d in pl]
    kit.add(CE, v, [list(range(n))[::-1], list(range(3 * n, 4 * n))] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)])
    for k in range(3):
        x, d, _, _ = *punta(k + 0.5, 0, 1.25, 0), 0, 0
        tube(CE, (x, 31.0, d), (CX, 32.75, CD), 0.10, 0.08, seg=6)
    kit.lathe(CE, CX, CD, 32.55, [(0, 0.10), (0.1, 0.24), (0.3, 0.26), (0.42, 0.12), (0.8, 0.12), (0.92, 0.24), (1.02, 0.10)], seg=8)
    box(CE, CX - 0.11, CX + 0.11, 33.5, 35.95, CD - 0.11, CD + 0.11)
    box(CE, CX - 0.80, CX + 0.80, 34.70, 34.92, CD - 0.10, CD + 0.10)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        lastra(TR, PIANTA, -0.1, ZR)
        n = len(PIANTA)
        for i in range(n):
            verso(PIANTA[i], PIANTA[(i + 1) % n], lambda w: box(IN, -w, w, ZR - 0.1, Z1, -0.25, 0.05))
        lastra(RO, [polo(10.6, math.pi / 3 * k)[::1] for k in range(6)][::-1], ZR - 0.1, ZM)
        kit.add(TE, [kit.P(x, z, d) for x, d, z in [(*polo(REG, math.pi / 3 * k), ZE) for k in range(6)] + [(0, 0, ZC), (0, 0, ZM - 0.2)]], [[k, (k + 1) % 6, 6] for k in range(6)] + [[(k + 1) % 6, k, 7] for k in range(6)])
        lastra(SO, PENSILINA, Z0, 5.92)
        for p, q in (((-13.52, 14.98), (XF0, DF)), ((XF0, DF), (-2.85, DF)), ((3.15, DF), (XF1, DF)), ((XF1, DF), (20.85, 18.2))):
            verso(p, q, lambda w: box(IN, -w, w, 5.8, Z1, -0.18, 0.0))
        for x in PIL:
            box(CE, x - 0.225, x + 0.225, 0.4, Z0, 18.68, 19.13)
        box(MB, -1.15, 1.3, 5.9, 8.2, 18.25, 20.65)
        kit.cyl(BR, 0.08, 19.43, 8.2, 10.8, 0.45, 0.2, seg=8)
        for pl in ([(14.2, 0.0), (16.1, -2.3), (11.4, -9.6), (8.6, -9.3)], [(-8.0, -9.6), (-9.1, -10.4), (-13.1, -3.4), (-12.1, -2.5)]):
            lastra(TR, pl, -0.1, 3.62)
        lastra(MT, stella(3.19, 0.85, 1.87), -0.1, 27.7)
        lastra(CE, stella(3.40, 0.98, 1.85), 30.4, 31.05)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------
def travertino():
    """lastrine verticali strette, a file alte 50 cm: striate, con qualche colatura più scura in basso."""
    n, rng = 256, np.random.default_rng(1967)
    y, x = np.mgrid[0:n, 0:n]
    file, col = y * 4 // n, x * 16 // n
    tono = 1 + rng.uniform(-0.055, 0.045, (4, 16))[file, col] + np.repeat(rng.uniform(-0.05, 0.05, (1, n)), n, 0) + rng.uniform(-0.02, 0.02, (n, n))
    t = np.array(kit.COLORS[TR]) * tono[..., None]
    t[(x * 16 % n) < 16] *= 0.90
    t[(y * 4 % n) < 5] *= 0.86
    ombra = np.clip(1 - (y * 4 % n) / n * 2.2, 0, 1) * np.repeat(np.clip(rng.uniform(-0.6, 1, (1, 64)), 0, 1).repeat(4, 1), n, 0)
    return t * (1 - 0.13 * ombra)[..., None]


def grata():
    n = 64
    y, x = np.mgrid[0:n, 0:n]
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[RS])
    t[((x // 4) % 4 < 2) & ((y // 4) % 4 < 2)] *= 0.35
    return t


def immagine(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "corsano_sb_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    esagono()
    tetto()
    corpo_basso()
    portale()
    portico()
    pedana()
    sol(True)
    for i in range(4):
        z, e = ZP * (i + 1) / 4, 0.32 * i
        lastra(PI, [(-15.8 + e * 1.05, 16.3), (-12.0 + e * 0.8, 24.5 - e), (21.4 - e, 24.5 - e), (22.9 - e, 14.0), (22.9 - e, 12.4), (-16.9, 3.4), (-18.1 + e, 3.4), (-15.7 + e * 1.05, 14.5)], z - 0.19, z)
    lastra(MB, [(-2.95, 21.0), (-2.95, 24.7), (-2.35, 25.3), (1.85, 25.3), (2.45, 24.7), (2.45, 21.0)], -0.1, ZP)
    sol(False)
    statua()
    campanile()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((TR, IN, RO, TE, MA, MT, CE, GR, SO, BU))
    ob["lod1_via"] = ",".join((FE,))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    img = scultura.pietre_texture("corsano_sb_", 1967, {
        PI: ("conci", 128, 3, 2, 0.02, 0.95, 0.05), IN: rumore(0.05, 0.002), RO: rumore(0.03, 0.0), MA: rumore(0.05, 0.0), TE: rumore(0.05, 0.002), CE: rumore(0.09, 0.01), MT: ("conci", 256, 32, 10, 0.17, 0.80, 0.06), PO: rumore(0.10, 0.01),
        BR: ("colature", 128, 0.35, (0.36, 0.44, 0.38)), MB: rumore(0.05, 0.004), VE: ("conci", 64, 8, 8, 0.22, 0.8, 0.10), AZ: rumore(0.08, 0.0), BU: rumore(0.04, 0.0), LE: rumore(0.12, 0.0), SO: rumore(0.03, 0.0), FE: rumore(0.08, 0.0),
        GR: ("conci", 128, 5, 5, 0.03, 0.93, 0.10)})
    img[TR], img[RS] = immagine(TR, travertino()), immagine(RS, grata())
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
