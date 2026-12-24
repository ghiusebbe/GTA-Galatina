"""
San Domenico a Tricase, su Piazza Pisanelli: facciata di stucchi del 1688 (campi arancio, cornici bianche, tocchi di ocra, verde e rosso), finestrone a campana,
portale di pietra leccese con le quattro colonne e l'edicola del santo, scalinata a nove alzate, statue sul fastigio, navata a coppi e campanile a guglia.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/tricase_san_domenico.blend --python Modelli/tricase_san_domenico.py [-- bozza]
    blender -b Modelli/tricase_san_domenico.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme più le ortofoto (Tools/sorgenti/tricase_san_domenico/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della porta (a destra di chi guarda), d sporgenza verso chi guarda (0 = muro in mezzo alla facciata), z dalla base dell'intonaco:
la piazza sta ZT più in basso, ai piedi della scalinata.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402

import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import nuvole, salva, tondo, tufo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import allarga, anello, chiocciola, colonna, cordone, corsa, curva, lastra, nastro, posa, punte, sagoma, solido, specchia, su_faccia  # noqa: E402

ID = "tricase_san_domenico"
P_, FILE = "tsd_", "tricase_do_"
BI, RO, GL, VD, RS, CO, PT, PS, ST, ZO, GR, FI, FC, CP, CC, TE, CL, LA, VE, IF, LE, FE, BZ, BU = (P_ + n for n in (
    "stucco", "arancio", "ocra", "verde", "rosso", "cornici", "portale", "scanalato", "statue", "zoccolo", "gradini", "fianchi", "contrafforti", "campanile", "campanile_cornici", "coppi", "colmo", "terrazze",
    "vetro", "infissi", "porta", "ferro", "campana", "buio"))
kit.COLORS.update({
    BI: (0.90, 0.855, 0.78), RO: (0.80, 0.55, 0.385), GL: (0.80, 0.61, 0.315), VD: (0.475, 0.565, 0.445), RS: (0.56, 0.215, 0.19), CO: (0.765, 0.705, 0.61), PT: (0.83, 0.735, 0.605), PS: (0.83, 0.735, 0.605), ST: (0.795, 0.735, 0.635),
    ZO: (0.63, 0.56, 0.475), GR: (0.665, 0.615, 0.55), FI: (0.85, 0.755, 0.62), FC: (0.79, 0.685, 0.55), CP: (0.75, 0.67, 0.55), CC: (0.665, 0.60, 0.50), TE: (0.475, 0.385, 0.315), CL: (0.72, 0.47, 0.32), LA: (0.62, 0.58, 0.51),
    VE: (0.13, 0.16, 0.20), IF: (0.36, 0.225, 0.17), LE: (0.185, 0.135, 0.105), FE: (0.11, 0.11, 0.12), BZ: (0.13, 0.17, 0.145), BU: (0.05, 0.045, 0.04)})
kit.TILE.update({BI: 4.0, RO: 3.0, GL: 2.0, VD: 1.0, RS: 1.0, CO: 2.0, PT: 1.6, PS: 0.36, ST: 1.2, ZO: 2.4, GR: 2.4, FI: 4.0, FC: 2.6, CP: 2.6, CC: 2.0, TE: 2.6, CL: 1.0, LA: 3.0, VE: 1.0, IF: 1.0, LE: 1.0, FE: 1.0, BZ: 1.0, BU: 1.0})
A, B = (-9.1, -8.0), (9.1, -8.0)                           # il punto del luogo sta 8 m dietro la facciata, sull'asse

ZT = 2.10
FONDO = -3.3                                               # i muri scendono 1,2 m sotto la piazza: la via vera è in salita
_P = kit.P


def alza(x, z, d):
    return _P(x, z + ZT, d)


kit.P = alza                                               # tutte le quote di questo file partono dalla base dell'intonaco, il modello dalla piazza

LAT = (1, -1)
W, WA = 9.10, 6.20                                         # mezza larghezza dell'ordine basso e dell'alto
DR, FN = -1.55, -27.0                                      # dietro della facciata e fondo della navata


def lato(s, p):
    """contorno di destra portato a sinistra se s = -1."""
    return [(s * x, z) for x, z in p][::s]


def liscio(pts, n=2):
    """contorno chiuso con le curve morbide; i punti con un terzo numero sono spigoli vivi."""
    k = next((i for i, p in enumerate(pts) if len(p) > 2), 0)
    q = list(pts[k:]) + list(pts[:k + 1])
    out, tratto = [], [q[0][:2]]
    for p in q[1:]:
        tratto.append(p[:2])
        if len(p) > 2:
            out += (curva(tratto, n) if len(tratto) > 2 else tratto)[:-1]
            tratto = [p[:2]]
    if len(tratto) > 1:
        out += curva(tratto, n)[:-1]
    return out


def stucco(bordo, campi, d, fori=()):
    """lastra bianca con i campi colorati incassati: campi = [(contorno, materiale)], fori = contorni aperti da parte a parte."""
    solido(BI, bordo, [(c, None) for c, _ in campi] + [(c, None) for c in fori], d - 0.11, d)
    for c, m in campi:
        solido(m, c, [], d - 0.14, d - 0.035)


def disegno(mat, contorno, d0, d1, fori=()):
    solido(mat, contorno, [(c, None) for c in fori], d0, d1)


FOGLIA = [(0, 1), (0.16, 0.85), (0.22, 0.48), (0.62, 0.60), (1.0, 0.25), (0.92, -0.25), (0.32, -0.15), (0.34, -0.60), (0, -1)]


def pendente(x, z0, foglie, d, mat=BI):
    """fiocco di foglie che pende: foglie = [(quota, mezza larghezza, mezza altezza)]."""
    box(mat, x - 0.014, x + 0.014, foglie[-1][0], z0, d - 0.05, d + 0.012)
    for z, w, h in foglie:
        disegno(mat, specchia([(a * w, z + b * h) for a, b in FOGLIA], x) if x == 0 else [(x + a * w, z + b * h) for a, b in FOGLIA] + [(x - a * w, z + b * h) for a, b in FOGLIA[1:-1][::-1]], d - 0.05, d + 0.035)


# ---- facciata: contorni letti sulla foto raddrizzata (metà destra) -------------------------------------------------------------------------
FIN_F = [(0, 12.50), (0.27, 12.45), (0.52, 12.31), (0.70, 12.10), (0.79, 11.87), (0.85, 11.73), (0.85, 11.20), (0.91, 10.96), (1.07, 10.72), (1.29, 10.48), (1.47, 10.25), (1.53, 10.0), (1.51, 9.78), (1.40, 9.57), (1.20, 9.42), (0.88, 9.37), (0.86, 9.29)]
FIN_D = [(0, 12.20), (0.22, 12.15), (0.43, 12.01), (0.60, 11.80), (0.71, 11.55), (0.75, 11.45), (0.75, 11.05), (0.79, 10.86), (0.95, 10.64), (1.17, 10.42), (1.36, 10.20), (1.44, 9.97), (1.43, 9.79), (1.32, 9.61), (1.14, 9.48), (0.86, 9.40), (0.84, 9.35)]
CAMPO_ALTO = [(3.85, 9.08, 1), (3.85, 11.62, 1), (3.76, 11.66), (3.66, 11.69), (3.59, 11.80), (3.62, 11.92), (3.72, 11.92, 1), (3.73, 12.12), (3.70, 12.35), (3.61, 12.58), (3.45, 12.76), (3.22, 12.87), (3.06, 12.86, 1), (3.07, 12.75), (2.97, 12.67),
              (2.85, 12.72), (2.73, 12.79, 1), (2.60, 12.66), (2.47, 12.66), (2.34, 12.73), (2.40, 12.85, 1), (2.28, 12.91), (2.10, 12.90), (1.90, 12.82), (1.72, 12.65), (1.62, 12.42), (1.60, 12.15), (1.66, 11.95), (1.74, 11.84, 1), (1.86, 11.87),
              (1.96, 11.75), (1.86, 11.62), (1.72, 11.63, 1), (1.68, 11.45), (1.75, 11.22), (1.90, 11.06), (2.06, 11.01, 1), (2.16, 11.05), (2.25, 11.12), (2.36, 11.03, 1), (2.50, 11.06), (2.60, 10.92), (2.52, 10.76), (2.45, 10.66, 1), (2.42, 10.50, 1),
              (2.55, 10.50), (2.63, 10.36), (2.55, 10.25), (2.44, 10.18), (2.38, 10.27, 1), (2.25, 10.22), (2.17, 10.08), (2.10, 9.80), (2.08, 9.56, 1), (2.20, 9.61), (2.33, 9.68), (2.44, 9.61), (2.42, 9.46), (2.31, 9.43, 1), (2.16, 9.42), (2.05, 9.33),
              (1.98, 9.18), (1.96, 9.08, 1), (2.24, 9.08, 1), (2.31, 9.21), (2.45, 9.34), (2.62, 9.40), (2.82, 9.40), (3.00, 9.33), (3.13, 9.21), (3.20, 9.08, 1)]
CAMPO_BASSO = [(1.50, 0.25, 1), (3.50, 0.25, 1), (3.52, 0.36), (3.61, 0.47), (3.79, 0.52, 1), (3.79, 7.0, 1), (3.70, 6.95), (3.61, 6.95), (3.58, 7.06), (3.61, 7.18), (3.68, 7.20, 1), (3.73, 7.36), (3.73, 7.56), (3.68, 7.75, 1), (3.62, 7.78, 1), (3.58, 7.95),
               (3.55, 8.20), (3.58, 8.42), (3.65, 8.56), (3.73, 8.61, 1), (3.70, 8.65, 1), (3.20, 8.65, 1), (3.29, 8.60), (3.35, 8.48), (3.33, 8.33), (3.26, 8.18), (3.20, 8.08, 1), (3.31, 8.09), (3.38, 7.99), (3.32, 7.90), (3.24, 7.95, 1), (3.17, 7.90),
               (3.10, 7.76), (2.99, 7.61), (2.94, 7.49, 1), (2.98, 7.42), (2.93, 7.35, 1), (2.96, 7.24), (2.86, 7.16), (2.78, 7.20), (2.74, 7.25, 1), (2.68, 7.21), (2.61, 7.13), (2.55, 7.22), (2.58, 7.33, 1), (2.50, 7.43), (2.40, 7.45), (2.33, 7.42, 1),
               (2.24, 7.45), (2.27, 7.55, 1), (2.25, 7.68), (2.25, 7.80), (2.18, 7.89, 1), (2.22, 8.0), (2.12, 8.10, 1), (2.09, 8.23, 1), (2.17, 8.20), (2.27, 8.15, 1), (2.24, 8.30), (2.17, 8.42), (2.05, 8.48, 1), (1.99, 8.35), (1.90, 8.42), (1.82, 8.46, 1),
               (1.79, 8.55), (1.83, 8.63, 1), (1.65, 8.65, 1), (1.58, 8.56), (1.50, 8.57), (1.46, 8.52, 1), (1.38, 8.53), (1.40, 8.62, 1), (1.27, 8.65), (1.14, 8.57), (1.07, 8.40), (1.05, 8.18), (1.07, 7.95), (1.14, 7.77, 1), (1.24, 7.80), (1.28, 7.70),
               (1.22, 7.60, 1), (1.24, 7.50), (1.12, 7.45), (1.02, 7.50, 1), (0.93, 7.48, 1), (0.90, 5.80, 1), (1.50, 5.40, 1)]
CAMPO_CROCE = [(0, 9.14), (0.17, 9.12), (0.22, 9.02), (0.38, 8.95), (0.62, 8.93), (0.72, 8.87), (0.78, 8.73), (0.94, 8.68), (0.87, 8.50), (0.82, 8.30), (0.79, 8.05), (0, 8.05)]
OCRA_V = [(3.12, 8.42, 1), (2.96, 8.37), (2.80, 8.34), (2.64, 8.34), (2.50, 8.38), (2.39, 8.43, 1), (2.42, 8.20), (2.46, 8.0), (2.46, 7.86, 1), (2.50, 7.77), (2.58, 7.81), (2.69, 7.79), (2.73, 7.70, 1), (2.79, 7.78), (2.90, 8.0), (3.02, 8.22)]
ROSSO_F = [(3.86, 13.12, 1), (3.30, 13.11, 1), (3.45, 13.07), (3.62, 12.98), (3.77, 12.82), (3.86, 12.60, 1)]
ROSSO_D = [(1.45, 13.10, 1), (2.05, 13.08, 1), (1.88, 13.02), (1.66, 12.89), (1.51, 12.71), (1.45, 12.53, 1)]
VERDE_F = [(1.17, 11.78, 1), (1.24, 11.76, 1), (1.29, 11.47), (1.41, 11.16), (1.62, 10.88), (1.85, 10.65), (1.99, 10.47), (2.08, 10.31, 1), (2.0, 10.22), (1.99, 9.98), (1.93, 9.70), (1.81, 9.48), (1.60, 9.28, 1), (1.60, 9.37, 1), (1.71, 9.52), (1.79, 9.75), (1.82, 10.02), (1.78, 10.25),
           (1.65, 10.46), (1.45, 10.70), (1.26, 10.94), (1.15, 11.20), (1.13, 11.50)]
VERDINO = [(1.18, 12.33), (1.12, 12.31), (1.06, 12.33), (1.05, 12.20), (0.98, 12.03), (1.0, 11.95), (1.08, 12.05), (1.17, 12.14)]
MEDAGLIA = [(0, 6.56), (0.10, 6.54), (0.20, 6.56), (0.25, 6.45), (0.37, 6.47), (0.50, 6.36), (0.60, 6.13), (0.68, 6.22), (0.77, 6.10), (0.79, 5.90), (0.73, 5.72), (0.76, 5.50), (0.84, 5.33), (0.93, 5.31), (0.92, 5.18), (0.84, 5.13), (0.79, 5.05), (0.84, 4.92), (0.77, 4.83),
            (0.84, 4.74), (0.87, 4.50), (0.885, 4.0), (0.86, 3.64), (0.90, 3.50), (0.86, 3.26), (0.76, 3.07), (0.62, 3.02), (0.63, 2.86), (0.52, 2.76), (0.42, 2.80), (0.40, 2.92), (0.28, 2.82), (0.20, 2.64), (0.21, 2.47), (0.10, 2.38), (0, 2.45)]
OCRA_M = [(0, 5.62), (0.09, 5.66), (0.12, 5.80), (0.26, 5.86), (0.34, 5.97), (0.41, 5.55), (0.51, 5.25), (0.52, 4.98), (0.40, 5.06), (0.22, 5.13), (0.12, 5.21), (0, 5.21)]
MASCHERA = [(8.98, 7.05), (8.90, 6.93), (8.80, 6.79), (8.68, 6.72), (8.50, 6.70), (8.47, 6.86), (8.35, 6.92), (8.27, 6.76), (8.19, 6.92), (8.08, 6.86), (8.06, 6.72), (7.90, 6.70), (7.75, 6.74), (7.65, 6.90), (7.57, 7.07), (7.55, 6.94), (7.65, 6.75), (7.68, 6.50), (7.78, 6.35), (7.90, 6.43),
            (8.0, 6.45), (8.07, 6.28), (8.05, 6.06), (8.15, 6.0), (8.26, 6.08), (8.37, 6.0), (8.46, 6.08), (8.47, 6.25), (8.52, 6.42), (8.62, 6.41), (8.72, 6.34), (8.83, 6.45), (8.83, 6.62), (8.90, 6.80)]
CUORE = [(5.92, 13.04), (5.85, 13.13), (5.74, 13.13), (5.68, 13.07), (5.60, 13.07), (5.54, 13.14), (5.36, 13.14), (5.32, 13.05), (5.42, 12.93), (5.55, 12.85), (5.62, 12.72), (5.70, 12.85), (5.83, 12.93)]
ALA = [(6.20, 12.6), (6.17, 11.9), (6.17, 11.4), (6.23, 10.97), (6.41, 10.60), (6.59, 10.30), (6.80, 10.13), (7.05, 10.0), (7.34, 9.75)]
CAMPO_ALA = [(5.17, 9.45, 1), (7.02, 9.45, 1), (6.97, 9.62), (6.80, 9.80), (6.62, 9.98), (6.42, 10.24), (6.24, 10.58), (6.11, 10.92), (6.06, 11.28), (6.05, 11.7), (6.05, 12.95, 1), (5.98, 12.85), (5.85, 12.77), (5.72, 12.70), (5.68, 12.55, 1), (5.56, 12.55, 1), (5.53, 12.70), (5.40, 12.77), (5.25, 12.86),
             (5.17, 12.95, 1)]
ADD = 0.10                                                 # quanto sporgono le lesene


def cerchietto(x, z, r, n=14):
    return tondo(x, z, r, n)


def facciata():
    # nucleo: il muro pieno dietro gli stucchi, coi vani della porta, del finestrone e della nicchia
    fin = specchia(FIN_F)
    nucleo = [(-W + 0.03, FONDO), (W - 0.03, FONDO), (W - 0.03, 9.10), (WA - 0.03, 9.10), (WA - 0.03, 14.42), (-WA + 0.03, 14.42), (-WA + 0.03, 9.10), (-W + 0.03, 9.10)]
    nicchia, porta_ = rett(-0.46, 0.46, 5.52, 7.25), rett(-1.13, 1.13, -0.02, 4.17)
    solido(BI, nucleo, [(porta_, None), (fin, None), (nicchia, -0.44)], DR, -0.10)
    # campo di mezzo, tutto su un piano dai piedi alla trabeazione alta
    campi = [(specchia(CAMPO_CROCE), RO)]
    for s in LAT:
        campi += [(lato(s, liscio(p)), m) for p, m in ((CAMPO_ALTO, RO), (CAMPO_BASSO, RO), (OCRA_V, GL), (ROSSO_F, RS), (ROSSO_D, RS), (VERDE_F, VD), (VERDINO, VD))]
        campi += [(cerchietto(s * 2.72, 8.89, 0.165, 18), RS), (cerchietto(s * 2.71, 13.07, 0.06, 8), GL)]
    stucco(rett(-4.10, 4.10, 0.0, 13.20), campi, 0.0, [rett(-1.13, 1.13, 0.02, 4.17), [(x * 1.004, z) for x, z in fin], rett(-0.46, 0.46, 5.52, 7.25)])
    for s in LAT:
        lontana(RS, cerchietto(s * 2.72, 8.89, 0.165, 8), -0.04, -0.02, False)      # da lontano i dischi rossi si perderebbero
        lontana(RS, [(s * 4.53 + 0.115 * math.cos(t), 7.07 + 0.145 * math.sin(t)) for t in (math.pi * k / 4 for k in range(8))], ADD - 0.04, ADD - 0.02, False)
        anello(BI, cerchietto(s * 2.72, 8.89, 0.165, 18), cerchietto(s * 2.72, 8.89, 0.215, 18), [(0, -0.05), (0, 0.012), (0.5, 0.03), (1, 0.0), (1, -0.05)])
        pendente(s * 2.71, 12.80, [(12.37, 0.15, 0.17), (11.98, 0.11, 0.13), (11.64, 0.09, 0.13)], -0.035)
        pendente(s * 2.735, 7.30, [(7.02, 0.055, 0.13)], -0.035)
        ordine_basso(s)
        ordine_alto(s)
    finestrone()
    zoccolo()
    cornici()


def ordine_basso(s):
    """lesena interna, campata col medaglione, pilastro d'angolo."""
    c = 4.53
    giu = [(c + 0.17 * math.cos(t), 0.17 + 0.17 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]
    campo = [(4.80, 0.17)] + [(4.80, 7.20), (4.745, 7.20), (4.74, 6.93), (4.79, 6.88), (4.77, 6.76), (4.66, 6.68), (4.60, 6.64), (4.53, 6.66), (4.46, 6.64), (4.40, 6.68), (4.29, 6.76), (4.27, 6.88), (4.32, 6.93), (4.315, 7.20), (4.26, 7.20), (4.26, 0.17)] + giu[::-1]
    stucco(lato(s, rett(3.83, 5.24, 0.0, 7.50)), [(lato(s, campo), RO), (lato(s, [(c + 0.115 * math.cos(t), 7.07 + 0.145 * math.sin(t)) for t in (math.pi * k / 7 for k in range(14))]), RS)], ADD)
    pendente(s * c, 6.68, [(6.41, 0.10, 0.12), (6.13, 0.09, 0.13), (5.95, 0.045, 0.07)], ADD - 0.035)
    m = 6.11
    campo = [(5.47, 0.27, 1), (6.76, 0.27, 1), (6.77, 0.40), (6.86, 0.49), (7.0, 0.52, 1), (7.0, 7.0, 1), (6.85, 7.02), (6.73, 7.13), (6.69, 7.34, 1), (5.53, 7.34, 1), (5.49, 7.13), (5.37, 7.02), (5.21, 7.0, 1), (5.21, 0.52, 1), (5.36, 0.49), (5.46, 0.40)]
    stucco(lato(s, rett(5.10, 7.36, 0.0, 7.70)), [(lato(s, liscio(campo)), RO)], 0.0)
    medaglione(s * m)
    # pilastro d'angolo: a sinistra il mascherone intero, a destra quel che ne resta
    giu = [(8.24 + 0.27 * math.cos(t), 0.20 + 0.25 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]
    su = [(8.45, 7.61), (8.48, 7.54), (8.60, 7.55), (8.70, 7.48), (8.76, 7.53), (8.78, 7.61)] if s < 0 else [(7.92, 7.61), (7.95, 7.42), (8.10, 7.38), (8.24, 7.46), (8.22, 7.61)]
    campo = [(7.48, 0.20), (7.48, 7.61)] + su + [(9.02, 7.61), (8.97, 0.20)] + giu
    stucco(lato(s, rett(7.26, W, 0.0, 7.70)), [(lato(s, campo[::-1]), RO)], ADD)
    if s < 0:
        disegno(BI, lato(s, liscio(MASCHERA, 3)), ADD - 0.05, ADD + 0.03)
        disegno(BI, lato(s, [(7.87, 7.17), (7.80, 7.27), (7.68, 7.34), (7.61, 7.24), (7.63, 7.08), (7.73, 7.02), (7.86, 7.03)]), ADD - 0.05, ADD - 0.01)
        pendente(-8.265, 6.02, [(5.76, 0.10, 0.15), (5.40, 0.09, 0.14), (5.13, 0.055, 0.10)], ADD - 0.035)
    else:
        pendente(8.265, 5.92, [(5.76, 0.07, 0.15), (5.40, 0.08, 0.14), (5.13, 0.05, 0.10)], ADD - 0.035)


def medaglione(m):
    """cartoccio di stucco con l'ovale giallo e il fiore."""
    ov = lambda a, b, n=28: [(m + a * math.cos(2 * math.pi * k / n), 4.05 + b * math.sin(2 * math.pi * k / n)) for k in range(n)]
    verde = [(m + x, z) for x, z in ((0.30, 3.06), (0.15, 3.0), (0, 2.97), (-0.15, 3.0), (-0.30, 3.06), (-0.17, 2.93), (-0.06, 2.69), (0.06, 2.69), (0.17, 2.93))]
    ocra = specchia(OCRA_M, m)
    d = 0.035
    disegno(BI, specchia(curva(MEDAGLIA, 3), m), -0.06, d, [ov(0.57, 0.80), ocra, verde])
    for c, mat in ((ov(0.57, 0.80), GL), (ocra, GL), (verde, VD)):
        solido(mat, c, [], -0.055, -0.01)
    anello(BI, ov(0.57, 0.80), ov(0.675, 0.915), [(0, -0.02), (0, d + 0.035), (0.35, d + 0.055), (0.7, d + 0.02), (1, d + 0.035), (1, 0.0)])
    # fiore: quattro foglie in croce coi lobi, bottone giallo
    for k in range(4):
        t, larga, lunga = math.pi / 2 * k, *((0.20, 0.42) if k % 2 == 0 else (0.18, 0.49))
        petalo = [(0.05, -0.06), (0.17, -0.19), (0.28, -0.21), (0.37, -0.15), (lunga, 0), (0.37, 0.15), (0.28, 0.21), (0.17, 0.19), (0.05, 0.06)] if k % 2 == 0 else [(0.05, -0.05), (0.20, -0.14), (0.27, -0.10), (0.33, -0.17), (0.42, -0.10), (lunga, 0), (0.42, 0.10), (0.33, 0.17), (0.27, 0.10), (0.20, 0.14), (0.05, 0.05)]
        prisma(BI, [(m + a * math.cos(t) - b * math.sin(t), 4.05 + a * math.sin(t) + b * math.cos(t)) for a, b in petalo], -0.03, 0.035)
    prisma(BI, tondo(m, 4.05, 0.10, 10), -0.03, 0.045)
    prisma(GL, tondo(m, 4.05, 0.045, 8), 0.0, 0.055)
    # conchiglia in cima, riccioli e fiocco sotto
    posa(BI, scultura.bestiario()["conchiglia"], m, 6.36, d - 0.02, 0.62)
    for s in LAT:
        chiocciola(BI, m + s * 0.42, 6.27, 0.15, d - 0.02, d + 0.045, s, 1.4, 0.34)
        nastro(BI, curva([(m + s * x, z) for x, z in ((0.53, 6.18), (0.60, 5.90), (0.62, 5.60), (0.70, 5.32), (0.84, 5.22))], 3), 0.07, d - 0.02, d + 0.03)
        chiocciola(BI, m + s * 0.70, 3.36, 0.14, d - 0.02, d + 0.045, -s, 1.3, 0.34)
        nastro(BI, curva([(m + s * x, z) for x, z in ((0.52, 2.88), (0.36, 2.98), (0.22, 2.78), (0.12, 2.52))], 3), 0.05, d - 0.02, d + 0.025)
        prisma(BI, [(m + s * x, z) for x, z in ((0, 6.02), (0.10, 6.07), (0.24, 6.02), (0.29, 5.93), (0.22, 5.84), (0.12, 5.81), (0.08, 5.66), (0, 5.64))], -0.03, d + 0.012)
    nastro(BI, [(m + 0.62 * math.sin(t), 4.13 + 0.98 * math.cos(t)) for t in (math.pi * k / 24 for k in range(-10, 11))], 0.05, d - 0.02, d + 0.03)
    prisma(GL, tondo(m, 5.95, 0.04, 8), 0.0, d + 0.02)


def ordine_alto(s):
    c = 4.54
    giu = [(c + 0.18 * math.cos(t), 9.60 + 0.18 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]
    campo = [(4.80, 9.60), (4.81, 12.72), (4.75, 12.63), (4.66, 12.58), (4.60, 12.42), (4.54, 12.36), (4.48, 12.42), (4.42, 12.58), (4.33, 12.63), (4.28, 12.72), (4.28, 9.60)] + giu[::-1]
    luna = [(4.72, 12.86), (4.62, 12.79), (4.46, 12.79), (4.37, 12.86), (4.45, 12.72), (4.55, 12.61), (4.65, 12.72)]
    stucco(lato(s, rett(3.95, 5.13, 9.0, 13.20)), [(lato(s, campo), RO), (lato(s, luna), VD)], ADD)
    pendente(s * c, 12.42, [(12.14, 0.075, 0.13), (11.92, 0.085, 0.10)], ADD - 0.035)
    bordo = [(5.0, 9.05), (7.34, 9.05)] + ALA[::-1] + [(WA, 13.20), (5.0, 13.20)]
    stucco(lato(s, bordo), [(lato(s, liscio(CAMPO_ALA)), RO), (lato(s, liscio(CUORE)), VD)], 0.0)
    pendente(s * 5.62, 12.60, [(12.20, 0.11, 0.13), (11.93, 0.10, 0.11), (11.68, 0.085, 0.10)], -0.035)
    # spessore dell'ala curva e fogliame ai piedi
    solido(CO, lato(s, [(6.0, 9.05), (7.32, 9.05)] + [(x - 0.02, z - 0.02) for x, z in ALA[:1:-1]] + [(6.0, 11.4)]), [], -0.62, -0.10)
    chiocciola(BI, s * 7.42, 9.83, 0.15, -0.35, 0.06, -s, 1.3, 0.34)
    disegno(BI, lato(s, [(7.05, 9.99), (7.12, 10.16), (7.17, 10.05), (7.30, 10.0), (7.38, 9.90), (7.45, 9.70), (7.62, 9.55), (7.0, 9.55), (6.86, 9.72), (6.92, 9.84)]), -0.40, 0.045)
    # voluta con la statua sopra la cornice bassa
    x0, x1, m = 7.60, 8.86, 8.20
    box(CO, *sorted((s * x0, s * x1)), 9.12, 9.58, -0.75, ADD)
    corsa(CO, pianta(s, [(x0, -0.3), (x0, ADD), (x1, ADD), (x1, -0.75)]), [(0.0, 9.44), (0.05, 9.49), (0.05, 9.56), (0.0, 9.59)], -0.1)
    gobba = [(8.80, 9.58), (8.82, 9.85), (8.72, 10.12), (8.55, 10.30), (8.38, 10.42), (8.02, 10.42), (7.93, 10.22), (7.80, 10.05), (7.66, 9.80), (7.64, 9.58)]
    disegno(CO, lato(s, gobba), -0.62, 0.02)
    chiocciola(CO, s * 8.42, 9.93, 0.34, -0.05, 0.10, s, 1.7, 0.26)
    chiocciola(CO, s * 7.84, 9.72, 0.13, -0.05, 0.08, -s, 1.2, 0.34)
    box(ST, s * m - 0.24, s * m + 0.24, 10.40, 10.50, -0.52, -0.06)
    posa(ST, scultura.santi()["mano_alzata" if s < 0 else "pietro"], s * m, 10.49, -0.29, 0.70, s)


def zoccolo():
    for s in LAT:
        pl = [(2.55, 0.0), (3.83, 0.0), (3.83, ADD), (5.24, ADD), (5.24, 0.0), (7.26, 0.0), (7.26, ADD), (W, ADD), (W, DR)]
        pl = pl if s > 0 else [(-x, d) for x, d in pl][::-1]
        corsa(ZO, pl, [(0.07, FONDO), (0.07, -0.42), (0.035, -0.38), (0.035, -0.03), (0.0, 0.0)], -0.2)
    box(ZO, -2.7, 2.7, FONDO, 0.0, -0.3, 0.03)


def cornici():
    """trabeazioni: architrave bianco, fregio arancio, cornice di pietra; girano sulle lesene e di fianco."""
    for s in LAT:
        giro = lambda q: q if s > 0 else [(-x, d) for x, d in q][::-1]
        # ordine basso
        pl = giro([(5.24, 0.0), (7.26, 0.0), (7.26, ADD), (W, ADD), (W, DR), (W - 0.4, DR)])
        corsa(BI, pl, [(0.0, 7.60), (0.025, 7.63), (0.025, 7.88), (0.05, 7.90), (0.05, 8.06), (0.08, 8.09), (0.13, 8.18), (0.13, 8.26), (0.0, 8.28)], -0.1)
        box(BI, *sorted((s * 3.83, s * 5.24)), 7.48, 8.56, -0.1, ADD)
        pl = giro([(3.83, -0.05), (3.83, ADD), (5.24, ADD), (5.24, -0.05)])
        corsa(BI, pl, [(0.0, 7.42), (0.035, 7.45), (0.035, 7.60), (0.07, 7.63), (0.14, 7.70), (0.14, 7.76), (0.03, 7.79), (0.03, 7.93), (0.08, 7.99), (0.15, 8.10), (0.19, 8.17), (0.19, 8.25), (0.0, 8.28)], -0.1)
        tutto = giro([(3.83, -0.05), (3.83, ADD), (5.24, ADD), (5.24, 0.0), (7.26, 0.0), (7.26, ADD), (W, ADD), (W, DR), (W - 0.4, DR)])
        corsa(RO, tutto, [(0.004, 8.27), (0.004, 8.57)], -0.1)
        corsa(CO, tutto, [(0.0, 8.55), (0.05, 8.57), (0.07, 8.62), (0.16, 8.67), (0.22, 8.73), (0.24, 8.78), (0.42, 8.80), (0.42, 8.90), (0.47, 8.93), (0.55, 9.02), (0.60, 9.05), (0.60, 9.12), (0.0, 9.17)], -0.1)
        lastra(LA, [(s * x, d) for x, d in ((4.0, -0.05), (W, -0.05), (W, DR), (4.0, DR))][::-s], 9.0, 9.16)
        # ordine alto
        box(BI, *sorted((s * 3.95, s * 5.13)), 13.15, 14.05, -0.1, ADD)
        corsa(BI, giro([(3.95, -0.05), (3.95, ADD), (5.13, ADD), (5.13, -0.05)]), [(0.0, 13.12), (0.03, 13.15), (0.03, 13.28), (0.08, 13.33), (0.14, 13.44), (0.14, 13.52), (0.04, 13.54), (0.04, 13.72), (0.0, 13.73)], -0.1)
        corsa(BI, giro([(5.13, 0.0), (WA, 0.0), (WA, DR), (WA - 0.4, DR)]), [(0.0, 13.14), (0.025, 13.17), (0.025, 13.36), (0.05, 13.38), (0.05, 13.52), (0.11, 13.60), (0.11, 13.68), (0.0, 13.72)], -0.1)
    pl = [(-3.95, 0.0), (-1.30, 0.0), (1.30, 0.0), (3.95, 0.0)]
    corsa(BI, pl, [(0.0, 13.14), (0.025, 13.17), (0.025, 13.36), (0.05, 13.38), (0.05, 13.52), (0.11, 13.60), (0.11, 13.68), (0.0, 13.72)], -0.1)
    mezzo = [(3.95, 0.0), (3.95, ADD), (5.13, ADD), (5.13, 0.0), (WA, 0.0), (WA, DR), (WA - 0.4, DR)]
    tutto = [(-x, d) for x, d in mezzo[::-1]] + mezzo
    corsa(RO, tutto, [(0.004, 13.71), (0.004, 14.03)], -0.1)
    corsa(CO, tutto, [(0.0, 14.0), (0.04, 14.02), (0.05, 14.07), (0.13, 14.12), (0.17, 14.17), (0.31, 14.19), (0.31, 14.27), (0.36, 14.32), (0.41, 14.37), (0.41, 14.44), (0.0, 14.48)], -0.1)
    lastra(LA, [(-WA, -0.05), (WA, -0.05), (WA, DR), (-WA, DR)][::-1], 14.3, 14.47)


def finestrone():
    """il finestrone a campana del 1688: strombo, mostra a cordoni, vetrata, trabeazione col cartiglio, stemma e putti."""
    fuori, dentro = specchia(FIN_F), specchia(FIN_D)
    anello(BI, dentro, fuori, [(0, -1.0), (0, -0.88), (1, -0.05), (1, -1.0)])
    solido(VE, dentro, [], -1.0, -0.93)
    for z in (9.62, 9.92, 10.22, 10.52, 10.82, 11.12, 11.42, 11.72, 11.98):
        x = interpola(FIN_D, z)
        box(IF, -x, x, z - 0.018, z + 0.018, -0.94, -0.895)
    for x in (-1.2, -0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 1.2):
        alto = max(z for z in [9.4 + 0.05 * k for k in range(57)] if interpola(FIN_D, z) >= abs(x))
        box(IF, x - 0.014, x + 0.014, 9.36, alto, -0.94, -0.90)
    for z in (11.18, 10.05):
        x = interpola(FIN_D, z)
        box(IF, -x, x, z - 0.035, z + 0.035, -0.94, -0.88)
    banda = [(x, z) for x, z in specchia(FIN_F)]
    largo = allarga(banda[::-1], 0.245)[::-1] if area(banda) < 0 else allarga(banda, 0.245)
    anello(BI, banda, largo, [(0, -0.06), (0, 0.05), (0.14, 0.085), (0.30, 0.085), (0.36, 0.045), (0.62, 0.045), (0.72, 0.085), (0.90, 0.075), (1, 0.03), (1, -0.05)])
    # davanzale e grembiule
    box(BI, -0.90, 0.90, 9.18, 9.30, -0.3, 0.13)
    box(BI, -0.86, 0.86, 9.10, 9.19, -0.05, 0.075)
    for s in LAT:
        chiocciola(BI, s * 1.33, 9.16, 0.27, -0.02, 0.10, s, 1.3, 0.34)
        chiocciola(BI, s * 1.90, 8.52, 0.10, -0.02, 0.05, s, 1.1, 0.40)
        chiocciola(BI, s * 2.34, 9.55, 0.09, -0.02, 0.05, s, 1.1, 0.40)
        chiocciola(BI, s * 2.47, 10.92, 0.13, -0.02, 0.06, s, 1.2, 0.36)
        chiocciola(BI, s * 2.50, 10.38, 0.12, -0.02, 0.06, s, 1.2, 0.36)
        chiocciola(BI, s * 1.85, 11.74, 0.10, -0.02, 0.05, s, 1.1, 0.38)
        chiocciola(BI, s * 3.69, 11.80, 0.10, -0.02, 0.05, -s, 1.1, 0.38)
        chiocciola(BI, s * 2.98, 12.77, 0.09, -0.02, 0.05, s, 1.1, 0.38)
        chiocciola(BI, s * 2.42, 12.77, 0.09, -0.02, 0.05, -s, 1.1, 0.38)
        nastro(BI, curva([(s * x, z) for x, z in ((1.93, 10.95), (1.72, 11.12), (1.56, 11.40), (1.50, 11.75), (1.47, 12.15), (1.50, 12.45))], 4), 0.075, -0.02, 0.04)
        nastro(BI, curva([(s * x, z) for x, z in ((2.38, 10.72), (2.18, 10.50), (2.08, 10.18), (2.03, 9.85), (1.95, 9.50), (1.80, 9.24), (1.62, 9.08))], 4), 0.075, -0.02, 0.04)
        nastro(BI, curva([(s * x, z) for x, z in ((1.0, 8.60), (0.98, 8.35), (0.98, 8.10), (1.06, 7.86), (1.14, 7.66))], 3), 0.05, -0.02, 0.035)
        nastro(BI, curva([(s * x, z) for x, z in ((3.24, 8.55), (3.20, 8.30), (3.05, 8.02), (2.88, 7.70), (2.80, 7.45))], 3), 0.05, -0.02, 0.035)
        nastro(BI, curva([(s * x, z) for x, z in ((2.18, 8.55), (2.30, 8.32), (2.36, 8.0), (2.34, 7.65), (2.50, 7.52))], 3), 0.05, -0.02, 0.035)
        # ricciolo libero accanto alla croce
        nastro(BI, curva([(s * x, z) for x, z in ((0.55, 8.24), (0.56, 8.45), (0.51, 8.63), (0.41, 8.72), (0.31, 8.69))], 3), [0.05] + [0.10] * 11 + [0.08], -0.05, 0.04)
        prisma(BI, tondo(s * 0.32, 8.63, 0.085, 12), -0.05, 0.055)
        # lesenine e trabeazione
        a, b = 1.0, 1.24
        box(BI, *sorted((s * a, s * b)), 12.38, 13.0, -0.05, 0.13)
        corsa(BI, sorted([(s * a, 0.13), (s * b, 0.13)]), [(0.0, 12.72), (0.03, 12.75), (0.03, 12.80), (0.0, 12.83)], -0.1)
        prisma(BI, [(s * x, z) for x, z in ((1.0, 12.40), (1.24, 12.40), (1.22, 12.28), (1.16, 12.33), (1.12, 12.25), (1.08, 12.33), (1.02, 12.28))], 0.0, 0.10)
        pl = [(0.86, 0.0), (0.86, 0.15), (1.28, 0.15), (1.28, 0.0)]
        corsa(BI, pl if s > 0 else [(-x, d) for x, d in pl][::-1], [(0.0, 12.88), (0.03, 12.92), (0.06, 12.98), (0.13, 13.02), (0.17, 13.10), (0.17, 13.18), (0.0, 13.21)], -0.12)
        chiocciola(BI, s * 1.08, 13.37, 0.145, 0.02, 0.24, s, 1.5, 0.30)
        prisma(BI, [(s * x, z) for x, z in ((0.76, 13.19), (1.12, 13.19), (1.10, 13.50), (0.92, 13.50), (0.82, 13.32))], 0.0, 0.20)
        posa(BI, scultura.santi()["putto_ala"], s * 0.92, 13.42, 0.17, 0.58, s)
        chiocciola(BI, s * 0.60, 12.86, 0.115, 0.04, 0.12, -s, 1.4, 0.34)
    # architrave curvo, cartiglio con la data, piedistallo con la rosa, stemma
    arco = [(1.05 * math.sin(t), 11.10 + 2.0 * math.cos(t)) for t in (0.42 * k / 8 for k in range(-8, 9))]
    sagoma(BI, arco, [(-0.06, 0.05), (0.0, 0.07), (0.03, 0.12), (0.09, 0.15), (0.13, 0.20), (0.20, 0.20), (0.22, 0.05)], 0.0, -0.08)
    cart = specchia([(0, 13.03), (0.22, 13.01), (0.44, 12.95), (0.55, 12.99), (0.70, 12.95), (0.72, 12.80), (0.62, 12.70), (0.56, 12.58), (0.42, 12.52), (0.25, 12.58), (0, 12.60)])
    disegno(BI, cart, -0.02, 0.09)
    kit.inscription("A · D ·", -0.24, 0.24, 12.86, 0.10, 0.094, FE)
    kit.inscription("1 · 6 · 8 · 8", -0.38, 0.38, 12.69, 0.105, 0.094, FE)
    box(BI, -0.21, 0.21, 13.25, 13.64, -0.05, 0.20)
    corsa(BI, [(-0.21, 0.0), (-0.21, 0.20), (0.21, 0.20), (0.21, 0.0)], [(0.0, 13.60), (0.04, 13.63), (0.05, 13.67), (0.09, 13.71), (0.0, 13.73)], -0.1)
    posa(BI, scultura.bestiario()["fiore"], 0.0, 13.45, 0.20, 0.42)
    scudo = specchia([(0, 14.36), (0.12, 14.32), (0.20, 14.38), (0.33, 14.32), (0.36, 14.12), (0.31, 13.98), (0.33, 13.84), (0.42, 13.80), (0.56, 13.72), (0.60, 13.66), (0.30, 13.68), (0, 13.68)])
    verde = specchia([(0, 14.18), (0.07, 14.11), (0.13, 14.15), (0.19, 14.06), (0.21, 13.93), (0.16, 13.76), (0, 13.75)])
    disegno(BI, scudo, -0.05, 0.36, [verde])
    solido(VD, verde, [], 0.05, 0.32)
    cane = [(-0.11, 13.86), (-0.05, 13.90), (-0.03, 13.95), (0.04, 13.94), (0.08, 13.88), (0.12, 13.92), (0.15, 13.88), (0.10, 13.82), (0.09, 13.78), (0.02, 13.80), (-0.02, 13.77), (-0.08, 13.79), (-0.13, 13.80)]
    disegno(BI, cane, 0.30, 0.345)
    for s in LAT:
        chiocciola(BI, s * 0.24, 14.27, 0.10, 0.30, 0.41, s, 1.2, 0.36)


def area(p):
    return sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(p, p[1:] + p[:1]))


def interpola(mezzo, z):
    """mezza larghezza del contorno (dall'alto in basso) alla quota z."""
    out = [xa + (xb - xa) * (z - za) / (zb - za) for (xa, za), (xb, zb) in zip(mezzo, mezzo[1:]) if za != zb and min(za, zb) <= z <= max(za, zb)]
    return max(out) if out else 0.0


# ---- fastigio ----------------------------------------------------------------------------------------------------------------------------
def fastigio():
    ov = lambda a, b, n=24: [(a * math.cos(2 * math.pi * k / n), 15.45 + b * math.sin(2 * math.pi * k / n)) for k in range(n)]
    tri = [(-4.32, 14.44), (4.32, 14.44), (4.32, 14.60), (0, 17.36), (-4.32, 14.60)]
    solido(BI, tri, [(ov(0.47, 0.33), None)], -1.0, -0.11)
    solido(BU, ov(0.50, 0.36), [], -0.95, -0.80)
    alto = specchia([(0, 16.76), (0.10, 16.70), (0.13, 16.58), (0.30, 16.49), (0.50, 16.35), (0.65, 16.15), (0.78, 15.95), (0.77, 15.84), (0.66, 15.86), (0.55, 15.98), (0.36, 16.06), (0.25, 16.18), (0.10, 16.33), (0, 16.36)])
    campi = [(alto, RO)]
    lat_ = [(2.92, 14.56, 1), (2.95, 14.80, 1), (1.18, 15.95, 1), (1.24, 15.82), (1.30, 15.68), (1.16, 15.50), (1.04, 15.36), (1.02, 15.10), (0.90, 14.88), (0.86, 14.56, 1)]
    for s in LAT:
        campi.append((lato(s, liscio(lat_)), RO))
    stucco([(-4.0, 14.44), (4.0, 14.44), (0, 17.0)], campi, 0.0, [ov(0.47, 0.33)])
    anello(BI, ov(0.47, 0.33), ov(0.66, 0.52), [(0, -0.25), (0, 0.04), (0.25, 0.09), (0.55, 0.07), (0.8, 0.085), (1, 0.03), (1, -0.02)])
    for s in LAT:                                          # nastri dello stucco attorno all'oculo e rametti
        nastro(BI, curva([(s * x, z) for x, z in ((0.14, 16.62), (0.34, 16.62), (0.62, 16.42), (0.84, 16.16), (0.98, 15.92))], 4), 0.09, -0.02, 0.05)
        nastro(BI, curva([(s * x, z) for x, z in ((0.70, 15.98), (0.92, 15.86), (1.02, 15.66), (0.86, 15.48), (0.78, 15.25), (0.80, 14.95), (0.84, 14.66))], 4), 0.09, -0.02, 0.05)
        chiocciola(BI, s * 1.10, 15.78, 0.12, -0.02, 0.05, s, 1.2, 0.36)
        ramo = [(1.04, 15.02), (1.18, 15.14), (1.32, 15.22), (1.46, 15.36), (1.56, 15.44)]
        nastro(BI, [(s * x, z) for x, z in ramo], [0.05, 0.045, 0.04, 0.03, 0.02], -0.05, 0.0)
        for i, (x, z) in enumerate(ramo[:4]):
            for q in (-1, 1):
                prisma(BI, [(s * (x + a), z + b) for a, b in ((0, 0), (0.05 - 0.05 * q, 0.10 * q), (0.12, 0.09 * q + 0.03), (0.07, 0.02))], -0.05, 0.0)
    chiocciola(BI, 0.0, 16.42, 0.11, -0.02, 0.06, 1, 1.0, 0.40)
    # cornice in salita, con la gocciola di pietra
    linea = [(-4.42, 14.36), (0.0, 17.0), (4.42, 14.36)]
    sagoma(CO, linea, [(-0.05, 0.03), (0.02, 0.05), (0.06, 0.10), (0.11, 0.12), (0.13, 0.22), (0.22, 0.23), (0.27, 0.28), (0.32, 0.31), (0.38, 0.31), (0.41, 0.0)], 0.0, -0.5)
    attico()


def attico():
    """parapetto mosso sopra il timpano: dadi con le statue, riccioli, vasi e il piedistallo del santo in cima."""
    d0, d1 = -0.45, 0.06
    S = scultura.santi()
    for s in LAT:
        # dadi: quello esterno più basso, quello interno davanti e più alto
        esterno = [(5.05, 14.44), (6.22, 14.44), (6.22, 15.20), (5.05, 15.20)]
        stucco(lato(s, esterno), [(lato(s, [(5.18, 14.62), (6.05, 14.62), (6.05, 14.86), (5.90, 14.83), (5.80, 14.90), (5.45, 14.90), (5.36, 14.83), (5.18, 14.86)]), RS)], d1 - 0.02)
        box(CO, *sorted((s * 5.05, s * 6.20)), 14.44, 15.22, d0 - 0.3, d1 - 0.12)
        interno = [(4.08, 14.44), (5.06, 14.44), (5.06, 15.62), (4.08, 15.62)]
        cuore = [(4.57, 14.85), (4.40, 15.02), (4.36, 15.16), (4.44, 15.24), (4.57, 15.16), (4.70, 15.24), (4.78, 15.16), (4.74, 15.02)]
        stucco(lato(s, interno), [(lato(s, liscio([(4.25, 14.58, 1), (4.90, 14.58, 1), (4.90, 14.80, 1), (4.75, 14.92), (4.57, 14.76), (4.40, 14.92), (4.25, 14.80, 1)])), RO), (lato(s, liscio(cuore)), RS)], d1 + 0.08)
        box(CO, *sorted((s * 4.10, s * 5.04)), 14.44, 15.64, d0 - 0.3, d1 - 0.02)
        for a, b, z, d in ((5.05, 6.22, 15.41, d1 - 0.02), (4.08, 5.06, 15.87, d1 + 0.08)):
            pl = [(a, d0 - 0.3), (a, d), (b, d), (b, d0 - 0.3), (a + 0.3, d0 - 0.3)]
            corsa(CO, pl if s > 0 else [(-b, d0 - 0.3), (-b, d), (-a, d), (-a, d0 - 0.3), (-b + 0.3, d0 - 0.3)],
                  [(0.0, z - 0.25), (0.02, z - 0.22), (0.05, z - 0.15), (0.10, z - 0.10), (0.12, z - 0.07), (0.12, z), (0.0, z + 0.02)], -0.1)
            box(CO, *sorted((s * a, s * b)), z - 0.1, z + 0.01, d0 - 0.3, d)
        for x, z, h, chi in ((5.80, 15.41, 1.37, "orante"), (4.56, 15.88, 1.10, "immacolata")):
            posa(ST, S[chi], s * x, z, -0.24, h / 1.72, s)
        # ricciolo col fiocco e campo rosso
        muro = [(4.10, 14.85), (4.10, 15.62), (3.95, 15.74), (3.45, 15.82), (3.05, 15.82), (2.72, 15.95), (2.40, 16.17), (2.20, 16.42), (2.08, 16.70), (2.05, 16.93), (1.54, 16.93), (1.50, 16.70), (0.0, 17.32), (0.0, 16.9)]
        solido(CO, lato(s, muro), [], d0, 0.0)
        disegno(RS, lato(s, [(4.05, 15.0), (4.05, 15.58), (3.72, 15.60), (3.28, 15.64), (3.24, 15.58)]), -0.05, 0.03)
        solido(CO, tondo(s * 3.78, 16.02, 0.27, 16), [], d0 + 0.05, 0.03)
        chiocciola(CO, s * 3.78, 16.02, 0.27, 0.0, 0.10, -s, 1.6, 0.28)
        disegno(CO, lato(s, [(3.62, 16.24), (3.70, 16.34), (3.72, 16.46), (3.82, 16.56), (3.86, 16.49), (3.80, 16.42), (3.94, 16.32), (3.92, 16.22)]), -0.28, 0.05)
        disegno(CO, lato(s, [(3.56, 15.80), (3.52, 16.0), (3.44, 16.06), (3.42, 15.96), (3.34, 15.98), (3.34, 15.88), (3.20, 15.82)]), -0.28, 0.04)
        vaso_foglie(s * 1.795, 16.90, -0.20)
        # pilastrino col vaso, sulla cornice in salita
        pil = [(0.44, 16.95), (0.52, 17.52), (0.58, 17.62), (0.70, 17.68), (1.05, 17.68), (1.07, 17.60), (1.02, 17.40), (1.05, 16.55)]
        disegno(CO, lato(s, pil), -0.38, 0.24)
        disegno(GL, lato(s, [(0.60, 17.0), (0.62, 17.38), (0.70, 17.54), (0.94, 17.54), (0.92, 17.38), (0.93, 16.85)]), 0.0, 0.262)
        box(CO, *sorted((s * 0.62, s * 1.05)), 17.66, 17.74, -0.32, 0.20)
        posa(ST, S["pigna"], s * 0.82, 17.72, -0.06, 0.372)
        nastro(CO, curva([(s * x, z) for x, z in ((0.24, 17.62), (0.32, 17.50), (0.42, 17.48), (0.52, 17.56))], 3), 0.09, -0.30, 0.10)
        disegno(CO, lato(s, [(0.20, 17.0), (0.56, 16.9), (0.56, 17.50), (0.42, 17.46), (0.32, 17.48), (0.20, 17.62)]), -0.30, 0.08)
    box(CO, -0.27, 0.27, 16.9, 18.06, -0.38, 0.12)
    disegno(GL, rett(-0.14, 0.14, 17.42, 17.92), 0.0, 0.135)
    box(CO, -0.32, 0.32, 18.04, 18.16, -0.43, 0.17)
    posa(ST, S["mano_alzata"], 0.0, 18.15, -0.13, 0.75)


def vaso_foglie(x, z, d):
    """vaso a forma di carciofo: foglie d'acanto sovrapposte, bocciolo in cima."""
    box(ST, x - 0.24, x + 0.24, z - 0.02, z + 0.05, d - 0.22, d + 0.22)
    lathe(ST, x, d, z, [(0.04, 0.19), (0.25, 0.225), (0.50, 0.20), (0.75, 0.13), (0.90, 0.08), (0.93, 0.09), (0.98, 0.085), (1.05, 0.02)], seg=10)
    for j, (h, r, l, n) in enumerate(((0.06, 0.20, 0.34, 8), (0.30, 0.215, 0.32, 8), (0.52, 0.18, 0.28, 7), (0.70, 0.13, 0.20, 6))):
        for k in range(n):
            t = 2 * math.pi * (k + 0.5 * (j % 2)) / n
            c, q = math.cos(t), math.sin(t)
            w = r * 0.42
            punti = [(r, h, -w), (r, h, w), (r + 0.030, h + l * 0.6, w * 0.8), (r + 0.075, h + l, 0.0), (r + 0.030, h + l * 0.6, -w * 0.8), (r + 0.055, h + l * 0.45, 0.0)]
            v = [kit.P(x + a * c - b * q, z + e, d + a * q + b * c) for a, e, b in punti]
            kit.add(ST, v, [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [4, 3, 2, 1, 0]])


# ---- portale -----------------------------------------------------------------------------------------------------------------------------
def mezzo_busto(nome, da):
    """la parte di una statua sopra la quota da, chiusa sotto."""
    v, f = scultura.santi()[nome]
    bm = bmesh.new()
    vv = [bm.verts.new((a, -c, b)) for a, b, c in v]
    for q in f:
        try:
            bm.faces.new([vv[i] for i in q])
        except ValueError:
            pass
    g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, da), plane_no=(0, 0, 1), clear_inner=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)], sides=0)
    bm.verts.index_update()
    out = [(p.co.x, p.co.z - da, -p.co.y) for p in bm.verts], [[p.index for p in q.verts] for q in bm.faces]
    bm.free()
    return out


def festone():
    """filza verticale di frutta e foglie, alta 2, larga 0,26."""
    rnd, q = random.Random(7), [("c", (0, 0.05, 0.0), (0, 1.97, 0.0), 0.035, 0.035)]
    z = 0.10
    while z < 1.95:
        for s in LAT:
            a = rnd.uniform(0.03, 0.09)
            q.append(("u", (s * a, z + rnd.uniform(-0.03, 0.03), 0.04), (rnd.uniform(0.045, 0.065), rnd.uniform(0.045, 0.065), 0.05)))
            if rnd.random() < 0.6:
                q.append(("c", (s * 0.05, z, 0.02), (s * 0.135, z + rnd.uniform(-0.08, 0.02), 0.03), 0.03, 0.014))
        z += 0.105
    return scultura.scolpisci("tsd_festone", q, 0.013, 900, 1)


def putto():
    q = scultura._uomo((0.0, 0.84, 0.03), (0, 0.60, 0.0), (0, 0.34, 0.0), ((-0.21, 0.56, 0.05), (0.22, 0.58, 0.02)), ((-0.04, 0.62, 0.15), (0.27, 0.42, 0.08)), ((-0.08, 0.19, 0.05), (0.09, 0.19, 0.02)), ((-0.09, 0.05, 0.0), (0.11, 0.05, -0.01)))
    q += [p for s in LAT for p in scultura._penne(s, 0.12 * s, 0.60, -0.08, 4, 0.24, 0.1, 1.1, 0.035)]
    q += [("b", (0, 0.02, 0), (0.17, 0.02, 0.12))]
    return scultura.scolpisci("tsd_putto", q, 0.0105, 1700, 1)


def portale():
    D, Q = scultura.santi(), scultura.bestiario()
    # mostra della porta a tre fasce, con la fila di foglie
    anello(PT, rett(-1.09, 1.09, -0.02, 4.13), rett(-1.52, 1.52, -0.03, 4.60), [(0, -0.45), (0, 0.05), (0.20, 0.05), (0.23, 0.085), (0.44, 0.085), (0.47, 0.12), (0.56, 0.13), (0.80, 0.13), (0.86, 0.17), (1, 0.17), (1, -0.05)])
    for s in LAT:
        punte(PT, 0.15, 4.35, s * 1.385, 0.125, 34, 0.045, 0.045, True)
    punte(PT, -1.30, 1.30, 4.455, 0.125, 22, 0.045, 0.045)
    # fondo di pietra dietro le colonne, piedistalli, colonne
    fs, busto = festone(), {-1: mezzo_busto("pietro", 0.78), 1: mezzo_busto("orante", 0.78)}
    for s in LAT:
        sx = lambda a, b: sorted((s * a, s * b))
        box(PT, *sx(1.50, 2.70), -0.05, 5.14, -0.15, 0.10)
        pl = [(1.57, 0.0), (1.57, 0.68), (2.62, 0.68), (2.62, 0.0)]
        pl = pl if s > 0 else [(-x, d) for x, d in pl][::-1]
        box(PT, *sx(1.57, 2.62), -0.40, 1.48, 0.0, 0.68)
        corsa(PT, pl, [(0.085, -0.40), (0.085, 0.10), (0.06, 0.13), (0.06, 0.17), (0.02, 0.21), (0.0, 0.23)], -0.1)
        corsa(PT, pl, [(0.0, 1.27), (0.02, 1.29), (0.02, 1.33), (0.06, 1.40), (0.09, 1.43), (0.09, 1.50), (0.0, 1.51)], -0.1)
        for a, b in ((1.67, 2.05), (2.14, 2.52)):          # specchi a macchie di licheni: solo due riquadri appena rilevati
            anello(PT, sorted_rett(s * (a + 0.05), s * (b - 0.05), 0.36, 1.14), sorted_rett(s * a, s * b, 0.31, 1.19), [(0, 0.67), (0, 0.70), (1, 0.70), (1, 0.67)])
        for x in (1.79, 2.38):
            colonna(PT, PS, s * x, 0.43, 1.50, 3.17, 0.17, seg=18)
            q = 0.20
            giro = [(s * x - q, 0.0), (s * x - q, 0.43 + q), (s * x + q, 0.43 + q), (s * x + q, 0.0)]
            box(PT, s * x - q, s * x + q, 4.66, 5.14, 0.0, 0.43 + q)
            corsa(PT, giro, [(-0.02, 4.66), (0.0, 4.70), (0.02, 4.76), (0.05, 4.82), (0.05, 4.90), (0.0, 4.92)], -0.1)
            posa(PT, Q["fiore"], s * x, 5.02, 0.43 + q, 0.36)
            box(PT, s * x - 0.17, s * x + 0.17, 1.5, 4.66, 0.08, 0.16)
        posa(PT, fs, s * 2.085, 1.85, 0.10, 1.08, s)
        posa(PT, fs, s * 2.70, 1.95, 0.04, 0.80, s)
        posa(PT, scultura.figure()["erma"], s * 2.72, 3.55, 0.05, 0.42, s)
        # busti sulle coppie di colonne, coi loro dadi a gola
        m = s * 2.08
        base = [(m - 0.30, 0.10), (m - 0.30, 0.66), (m + 0.30, 0.66), (m + 0.30, 0.10)]
        box(PT, m - 0.30, m + 0.30, 5.47, 5.74, 0.10, 0.66)
        corsa(PT, base, [(0.05, 5.47), (0.05, 5.51), (-0.02, 5.56), (-0.02, 5.60), (0.05, 5.68), (0.05, 5.74), (0.0, 5.75)], -0.1)
        posa(ST, busto[s], m, 5.74, 0.38, 1.06, s)
        # putti sui dadi inclinati
        box(PT, s * 1.23 - 0.19, s * 1.23 + 0.19, 5.47, 5.60, -0.02, 0.26)
        posa(ST, putto(), s * 1.23, 5.59, 0.12, 0.96, s)
    # trabeazione
    box(PT, -1.52, 1.52, 4.58, 5.14, -0.1, 0.14)
    corsa(PT, [(-1.50, 0.14), (1.50, 0.14)], [(0.0, 4.60), (0.03, 4.62), (0.03, 4.68), (0.055, 4.71), (0.055, 4.75), (0.0, 4.77)], -0.1)
    for x in (-1.05, 0.0, 1.05):                           # fregio: tre mazzi di girali
        for k in LAT:
            posa(PT, Q["girale"], x - k * 0.175, 4.94, 0.13, 0.62, k)
        posa(PT, Q["fiore"], x, 4.94, 0.14, 0.40)
    pl = [(-2.66, 0.0), (-2.66, 0.64), (-1.52, 0.64), (-1.52, 0.14), (1.52, 0.14), (1.52, 0.64), (2.66, 0.64), (2.66, 0.0)]
    corsa(PT, pl, [(0.0, 5.10), (0.025, 5.12), (0.025, 5.16), (0.045, 5.17), (0.045, 5.25), (0.10, 5.27), (0.13, 5.30), (0.15, 5.31), (0.15, 5.38), (0.18, 5.42), (0.18, 5.47), (0.0, 5.49)], -0.14)
    box(PT, -2.66, -1.52, 5.13, 5.48, 0.0, 0.64)
    box(PT, 1.52, 2.66, 5.13, 5.48, 0.0, 0.64)
    for a, b, d in ((-1.44, 1.44, 0.14), (-2.62, -1.56, 0.64), (1.56, 2.62, 0.64)):
        n = round((b - a) / 0.125)
        for k in range(n):
            x = a + (b - a) * (k + 0.5) / n
            box(PT, x - 0.036, x + 0.036, 5.175, 5.25, d + 0.03, d + 0.085)
    # targa ovale sopra la porta
    ov = lambda a, b, n=20: [(a * math.cos(2 * math.pi * k / n), 4.36 + b * math.sin(2 * math.pi * k / n)) for k in range(n)]
    prisma(PT, ov(0.25, 0.19), 0.05, 0.20)
    anello(PT, ov(0.225, 0.165), ov(0.27, 0.21), [(0, 0.18), (0, 0.215), (0.6, 0.235), (1, 0.21), (1, 0.1)])
    for t in range(8):
        a = math.pi * (t + 0.5) / 4
        ball(PT, 0.285 * math.cos(a), 4.36 + 0.225 * math.sin(a), 0.17, 0.05, 6)
    for k, l in enumerate((0.20, 0.32, 0.24)):              # le righe della scritta, troppo piccole per leggersi
        box(ZO, -l / 2, l / 2, 4.41 - 0.055 * k - 0.010, 4.41 - 0.055 * k + 0.010, 0.19, 0.203)
    porta()
    edicola()


def sorted_rett(a, b, z0, z1):
    return rett(min(a, b), max(a, b), z0, z1)


def porta():
    """bussola scura a formelle: i due battenti bassi e la parte fissa sopra."""
    d = -0.42
    box(LE, -1.12, 1.12, 0.0, 4.16, d - 0.10, d)
    box(GR, -1.10, 1.10, -0.32, 0.0, -0.45, 0.42)
    for c in (-0.55, 0.55):
        for z0, z1 in ((0.10, 0.62), (0.70, 1.22), (1.30, 1.82), (1.90, 2.42), (2.62, 3.27), (3.37, 4.02)):
            f = rett(c - 0.46, c + 0.46, z0, z1)
            g = rett(c - 0.36, c + 0.36, z0 + 0.08, z1 - 0.08)
            anello(LE, g, f, [(0, d), (0, d + 0.025), (0.4, d + 0.055), (1, d + 0.045), (1, d)])
            v = [kit.P(x, z, d + 0.005) for x, z in rett(c - 0.30, c + 0.30, z0 + 0.13, z1 - 0.13)] + [kit.P(c, (z0 + z1) / 2, d + 0.05)]
            kit.add(LE, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
    box(LE, -0.03, 0.03, 0.02, 4.13, d, d + 0.075)
    box(LE, -1.10, 1.10, 2.46, 2.57, d, d + 0.085)


def edicola():
    """nicchia di San Domenico: lesene fiorite, cordone, volute ai lati, cornice, croce."""
    Q = scultura.bestiario()
    d = 0.13
    arco = [(0.37, 5.62)] + [(0.37 * math.cos(t), 6.76 + 0.37 * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))] + [(-0.37, 5.62)]
    solido(PT, rett(-0.80, 0.80, 5.47, 7.60), [(arco[::-1], None)], -0.02, d)
    solido(PT, rett(-0.45, 0.45, 5.53, 7.24), [(arco[::-1], None)], -0.40, 0.0)
    solido(PT, [(x * 1.02, z) for x, z in arco[::-1]], [], -0.40, -0.36)
    cordone(PT, [(x * 1.13, z if z < 6 else 6.76 + (z - 6.76) * 1.13, d + 0.01) for x, z in arco], 0.042, 0.16, 5)
    box(PT, -0.27, 0.27, 5.47, 5.70, -0.30, 0.13)
    posa(ST, scultura.figure()["santo"], 0.0, 5.69, -0.10, 0.745)
    for s in LAT:
        sx = lambda a, b: sorted((s * a, s * b))
        box(PT, *sx(0.51, 0.80), 5.47, 7.16, 0.0, d + 0.05)
        for z in (5.86, 6.70):
            posa(PT, Q["fiore"], s * 0.655, z, d + 0.05, 0.46)
        for z in (6.12, 6.28, 6.44, 6.94):
            prisma(PT, [(s * 0.655 + a, z + b) for a, b in ((0, -0.06), (0.05, 0), (0, 0.06), (-0.05, 0))], d, d + 0.075)
        corsa(PT, pianta(s, [(0.51, d), (0.51, d + 0.05), (0.80, d + 0.05), (0.80, 0.0)]), [(0.0, 7.10), (0.03, 7.13), (0.05, 7.20), (0.05, 7.26), (0.0, 7.28)], -0.1)
        corsa(PT, pianta(s, [(0.51, d), (0.51, d + 0.05), (0.80, d + 0.05), (0.80, 0.0)]), [(0.04, 5.47), (0.04, 5.56), (0.0, 5.60)], -0.1)
        # volute laterali a S
        nastro(PT, curva([(s * x, z) for x, z in ((0.84, 5.55), (0.99, 5.62), (1.02, 5.80), (0.92, 5.98), (0.88, 6.15), (0.93, 6.32), (1.0, 6.45), (0.95, 6.62), (0.86, 6.78), (0.86, 6.98), (0.92, 7.08))], 3), 0.075, -0.02, d - 0.02)
        for x, z, r, q in ((0.90, 5.72, 0.10, 1), (0.90, 6.42, 0.085, 1), (0.88, 6.98, 0.07, 1)):
            chiocciola(PT, s * x, z, r, -0.02, d + 0.01, s * q, 1.3, 0.38)
        prisma(PT, [(s * x, z) for x, z in ((0.80, 6.0), (0.90, 6.05), (0.97, 6.20), (0.90, 6.30), (0.80, 6.30))], -0.02, d - 0.05)
        prisma(PT, tondo(s * 0.44, 7.24, 0.055, 10), d, d + 0.06)
        chiocciola(PT, s * 0.62, 7.93, 0.15, -0.02, d + 0.04, -s, 1.3, 0.36)
        nastro(PT, [(s * x, z) for x, z in ((0.62, 8.09), (0.50, 8.05), (0.42, 7.92), (0.40, 7.80))], 0.07, -0.02, d)
        prisma(PT, tondo(s * 0.85, 7.88, 0.08, 10), -0.02, d)
    fr = d + 0.0
    pl = [(-0.80, 0.0), (-0.80, d + 0.05), (-0.51, d + 0.05), (-0.51, fr), (0.51, fr), (0.51, d + 0.05), (0.80, d + 0.05), (0.80, 0.0)]
    corsa(PT, pl, [(0.0, 7.26), (0.03, 7.28), (0.03, 7.33), (0.0, 7.34), (0.0, 7.52), (0.03, 7.54), (0.05, 7.58), (0.10, 7.62), (0.13, 7.67), (0.17, 7.71), (0.18, 7.73), (0.18, 7.78), (0.0, 7.80)], -0.12)
    for x, k in ((-0.24, 1), (0.24, -1)):
        posa(PT, Q["girale"], x, 7.43, fr, 0.30, k)
    for s in LAT:
        posa(PT, Q["fiore"], s * 0.655, 7.43, d + 0.05, 0.30)
    prisma(PT, [(-0.18, 7.78), (0.18, 7.78), (0.13, 7.92), (0.055, 8.04), (-0.055, 8.04), (-0.13, 7.92)], 0.0, 0.18)
    m = 0.10
    box(ST, -0.045, 0.045, 8.02, 8.68, m - 0.035, m + 0.035)
    box(ST, -0.20, 0.20, 8.41, 8.50, m - 0.035, m + 0.035)
    for x, z in ((-0.20, 8.455), (0.20, 8.455), (0.0, 8.68)):
        for a, b in ((0, 0.045), (0, -0.045), (0.045, 0), (-0.045, 0)):
            ball(ST, x + a, z + b, m, 0.034, 6)


def pianta(s, pl):
    """linea di pianta (x, d) di destra portata a sinistra se s = -1, sempre percorsa da sinistra a destra."""
    return pl if s > 0 else [(-x, d) for x, d in pl][::-1]


# ---- scalinata ---------------------------------------------------------------------------------------------------------------------------
def giro_scala(k, e=0.0):
    x, d, r = 5.70 + 0.37 * k + e, 5.40 + 0.37 * k + e, 1.0 + 0.20 * k + e
    arco = [(math.sin(t), math.cos(t)) for t in (math.pi / 2 * i / 7 for i in range(8))]
    destra = [(x - r + r * a, d - r + r * b) for a, b in arco] + [(x, -0.05)]
    return [(-a, b) for a, b in destra[::-1]] + destra


def scalinata():
    for k in range(9):
        z = -0.30 - 0.20 * k
        lastra(GR, giro_scala(k, -0.035)[::-1], FONDO if k == 8 else z - 0.30, z - 0.05)
        lastra(GR, giro_scala(k)[::-1], z - 0.065, z)
    lastra(GR, [(-2.95, 0.0), (-2.95, 1.05), (2.95, 1.05), (2.95, 0.0)][::-1], -0.4, -0.15)


# ---- fianchi, tetti, cappelle, coro -----------------------------------------------------------------------------------------------------------
def faccia(s, x, d0, d1):
    """piano di lavoro sul fianco: rende mezza larghezza, funzione dalla d della pianta alla x della faccia, piano di prima."""
    w, base = su_faccia((x, d0), (x, d1)) if s > 0 else su_faccia((-x, d1), (-x, d0))
    return w, (lambda d: s * (-w + (d0 - d))), base


ARCO_F = [(0, 11.80), (0.41, 11.72), (0.75, 11.50), (0.98, 11.16), (1.06, 10.74), (1.06, 10.36), (1.06, 9.98), (1.06, 9.60), (1.06, 9.20)]
ARCO_D = [(0, 11.42), (0.20, 11.36), (0.37, 11.20), (0.45, 10.96), (0.46, 10.66), (0.54, 10.34), (0.74, 10.10), (0.80, 9.82), (0.70, 9.52)]
FIN_N = (-3.20, -8.10, -12.90, -17.80, -23.60)
CONTRO = (-4.75, -9.55, -14.35, -19.25, -25.70)


def navata():
    for s in LAT:
        w, u, base = faccia(s, 6.10, DR, FN)
        fori = [specchia([(x * (0.88 if i == 4 else 1), z + (0.35 if i == 4 else 0)) for x, z in ARCO_F], u(d)) for i, d in enumerate(FIN_N)]
        solido(FI, rett(-w, w, 6.0, 14.16), [(f, None) for f in fori], -0.70, 0.0)
        for i, d in enumerate(FIN_N):
            c, k, h = u(d), 0.88 if i == 4 else 1, 0.35 if i == 4 else 0
            den = specchia([(x * k, z + h) for x, z in ARCO_D], c)
            anello(CO, den, fori[i], [(0, -0.70), (0, -0.52), (1, -0.01), (1, -0.70)])
            solido(VE, den, [], -0.68, -0.58)
            for z in (9.80, 10.12, 10.44, 10.76, 11.08):
                x = interpola(ARCO_D, z) * k
                box(IF, c - x, c + x, z + h - 0.02, z + h + 0.02, -0.60, -0.545)
            for q in (-0.45, -0.15, 0.15, 0.45):
                alto = max(z for z in [9.55 + 0.05 * j for j in range(40)] if interpola(ARCO_D, z) >= abs(q))
                box(IF, c + q * k - 0.02, c + q * k + 0.02, 9.52 + h, alto + h, -0.60, -0.55)
        for d in CONTRO:
            box(FC, u(d) - 0.37, u(d) + 0.37, 6.0, 14.10, -0.1, 0.32)
            box(FC, u(d) - 0.42, u(d) + 0.42, 14.02, 14.20, -0.1, 0.40)
        box(CO, -w, w, 14.08, 14.22, -0.3, 0.13)
        if s > 0:
            tube(FE, (u(-24.6), 9.6, 0.10), (u(-24.6), 13.8, 0.10), 0.07, seg=6)
            box(FE, u(-24.6) - 0.17, u(-24.6) + 0.17, 13.75, 14.05, 0.0, 0.26)
        kit.frame[:] = base
    prisma(TE, [(-6.38, 14.20), (6.38, 14.20), (6.38, 14.28), (0, 17.42), (-6.38, 14.28)], FN, -0.97)
    prisma(CL, [(-0.16, 17.32), (0.16, 17.32), (0.09, 17.47), (-0.09, 17.47)], FN, -0.6)
    gradoni = [(0.36, 17.95)]
    for i in range(9):
        x, z = 0.36 + 0.66 * i, 17.95 - 0.375 * i
        gradoni += [(x, z - 0.375), (x + 0.66, z - 0.375)]
    prisma(FI, [(-x, z) for x, z in gradoni[::-1]] + gradoni + [(6.30, 9.0), (-6.30, 9.0)], FN - 0.45, FN + 0.02)


def cappelle():
    """le due file di cappelle basse, il blocco del transetto a nord, la scaletta con la porta laterale."""
    d1 = -19.40
    w, u, base = faccia(1, W, DR, d1)
    solido(FI, rett(-w, w, FONDO, 7.02), [(rett(u(-18.0) - 0.75, u(-18.0) + 0.75, 0.0, 2.75), -0.30)], -0.5, 0.0)
    for d in (-4.85, -9.75, -14.72):
        box(FC, u(d) - 0.42, u(d) + 0.42, FONDO, 6.92, -0.1, 0.13)
    pl = [(-w, 0.0)] + [p for d in (-4.85, -9.75, -14.72) for p in ((u(d) - 0.42, 0.0), (u(d) - 0.42, 0.13), (u(d) + 0.42, 0.13), (u(d) + 0.42, 0.0))] + [(w, 0.0)]
    corsa(CO, pl, [(0.0, 6.88), (0.03, 6.90), (0.03, 6.96), (0.10, 7.02), (0.15, 7.06), (0.15, 7.14), (0.0, 7.17)], -0.1)
    for d in (-7.0, -12.6):                                # doccioni di pietra
        box(CO, u(d) - 0.16, u(d) + 0.16, 6.05, 6.25, -0.1, 0.62)
    # porta laterale con la cornice, il portone chiuso
    c = u(-18.0)
    anello(CO, rett(c - 0.75, c + 0.75, 0.0, 2.75), rett(c - 1.02, c + 1.02, -0.02, 3.05), [(0, -0.28), (0, 0.05), (0.5, 0.05), (0.6, 0.09), (1, 0.09), (1, -0.05)])
    box(FI, c - 1.0, c + 1.0, 3.03, 3.55, -0.05, 0.05)
    corsa(CO, [(c - 1.08, -0.02), (c - 1.08, 0.05), (c + 1.08, 0.05), (c + 1.08, -0.02)], [(0.0, 3.50), (0.04, 3.54), (0.06, 3.62), (0.18, 3.70), (0.24, 3.78), (0.24, 3.87), (0.0, 3.93)], -0.06)
    box(LE, c - 0.77, c + 0.77, 0.0, 2.77, -0.29, -0.22)
    for a in (c - 0.38, c + 0.38):
        for z0, z1 in ((0.15, 0.95), (1.05, 1.80), (1.90, 2.62)):
            anello(LE, rett(a - 0.24, a + 0.24, z0 + 0.07, z1 - 0.07), rett(a - 0.33, a + 0.33, z0, z1), [(0, -0.23), (0, -0.20), (1, -0.185), (1, -0.23)])
    # scaletta lungo il muro: dieci gradini, pianerottolo, parapetto
    n, di, df = 10, -13.10, -16.35
    for k in range(n):
        a = di + (df - di) * k / n
        box(GR, *sorted((u(a), u(df))), FONDO, -ZT + 0.21 * (k + 1), 0.0, 1.20)
    box(GR, *sorted((u(df), u(d1 + 0.02))), FONDO, 0.0, 0.0, 1.20)
    v = [kit.P(x, z, d) for d in (1.20, 1.45) for x, z in ((u(di + 0.1), FONDO), (u(d1 + 0.02), FONDO), (u(d1 + 0.02), 0.92), (u(df), 0.92), (u(di + 0.1), -ZT + 1.02))]
    kit.add(FC, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
    kit.frame[:] = base
    lastra_storta(LA, [(W + 0.02, DR), (W + 0.02, d1), (6.0, d1), (6.0, DR)], (7.12, 7.12, 7.50, 7.50), 0.25)
    # transetto a nord
    x, a, b = 9.30, -19.35, -26.90
    corpo(FI, [(6.0, a), (x, a), (x, b), (6.0, b)], FONDO, 9.60)
    w, u, base = faccia(1, x, a, b)
    anello(FC, rett(u(-23.6) - 0.62, u(-23.6) + 0.62, 6.32, 8.92), rett(u(-23.6) - 0.76, u(-23.6) + 0.76, 6.18, 9.06), [(0, -0.05), (0, 0.05), (1, 0.05), (1, -0.05)])
    box(FC, u(-23.6) - 0.62, u(-23.6) + 0.62, 6.32, 8.92, -0.05, 0.012)
    kit.frame[:] = base
    corsa(CO, [(6.1, a), (x, a), (x, b), (6.1, b)], [(0.0, 9.55), (0.05, 9.58), (0.08, 9.66), (0.08, 9.74), (0.0, 9.76)], -0.35)
    lastra(LA, [(6.0, a - 0.2), (x - 0.2, a - 0.2), (x - 0.2, b + 0.2), (6.0, b + 0.2)], 9.3, 9.62)
    # cappelle a sud: il muro segue la pianta della mappa, un po' aperta verso il fondo
    pt = [(-9.10, DR), (-9.60, -18.80), (-9.80, -27.10), (-6.0, -27.10), (-6.0, DR)]
    corpo(FI, pt, FONDO, 7.02)
    corsa(CO, [(-6.1, -27.10), (-9.80, -27.10), (-9.60, -18.80), (-9.10, DR)], [(0.0, 6.88), (0.03, 6.90), (0.03, 6.96), (0.10, 7.02), (0.15, 7.06), (0.15, 7.14), (0.0, 7.17)], -0.1)
    lastra(LA, [(-8.95, DR), (-9.45, -18.80), (-9.62, -26.9), (-6.0, -26.9), (-6.0, DR)], 6.9, 7.10)
    # coro e sacrestia dietro
    corpo(FI, [(-6.20, -27.0), (-6.30, -34.10), (3.30, -34.30), (4.40, -31.5), (7.55, -31.5), (7.60, -26.9)], FONDO, 9.05)
    corsa(CO, [(7.60, -26.9), (7.55, -31.5), (4.40, -31.5), (3.30, -34.30), (-6.30, -34.10), (-6.20, -27.0)], [(0.0, 8.95), (0.06, 9.0), (0.10, 9.06), (0.10, 9.14), (0.0, 9.16)], -0.3)
    lastra(LA, [(-6.1, -27.0), (-6.15, -34.0), (3.25, -34.15), (4.3, -31.4), (7.45, -31.4), (7.45, -26.9)], 8.8, 9.09)


def corpo(mat, pt, z0, z1):
    """blocco in pianta (x, d) qualunque, senza badare al verso dei punti."""
    lastra(mat, pt, z0, z1)


def lastra_storta(mat, pt, quote, spesso):
    """tetto piano in pendenza: una quota per ogni punto della pianta."""
    n = len(pt)
    v = [kit.P(x, z, d) for (x, d), z in zip(pt, quote)] + [kit.P(x, z - spesso, d) for (x, d), z in zip(pt, quote)]
    kit.add(mat, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])


# ---- campanile -----------------------------------------------------------------------------------------------------------------------------
XC, DC = 6.05, -29.40


def quadro(h, chiudi=True):
    """giro quadrato di mezzo lato h attorno all'asse del campanile, da percorrere con corsa()."""
    m = (XC, DC + h)
    return [m, (XC + h, DC + h), (XC + h, DC - h), (XC - h, DC - h), (XC - h, DC + h), m]


def quattro(h):
    """porta il piano di lavoro sulle quattro facce, una per volta."""
    c = [(XC - h, DC + h), (XC + h, DC + h), (XC + h, DC - h), (XC - h, DC - h)]
    for i in range(4):
        w, base = su_faccia(c[i], c[(i + 1) % 4])
        yield i
        kit.frame[:] = base


def pinnacolo(x, d, z, k, mat=CC):
    lathe(mat, x, d, z, [(0.0, 0.26 * k), (0.22 * k, 0.26 * k), (0.26 * k, 0.20 * k), (0.40 * k, 0.12 * k), (0.52 * k, 0.24 * k), (0.62 * k, 0.24 * k), (0.70 * k, 0.12 * k), (0.95 * k, 0.09 * k), (1.02 * k, 0.15 * k), (1.10 * k, 0.15 * k), (1.18 * k, 0.05 * k), (1.36 * k, 0.0)], seg=8)


def campanile():
    a, b = 1.50, 1.42
    # primo ordine: canna di conci, colonne agli angoli su alti dadi, arcone cieco
    lastra(CP, [(XC - 1.95, DC + 1.95), (XC + 1.95, DC + 1.95), (XC + 1.95, DC - 1.95), (XC - 1.95, DC - 1.95)][::-1], 8.9, 9.95)
    corsa(CC, quadro(1.95), [(0.0, 9.80), (0.06, 9.86), (0.10, 9.92), (0.10, 9.99), (0.0, 10.02)], -0.2)
    lastra(CP, [(XC - a, DC + a), (XC + a, DC + a), (XC + a, DC - a), (XC - a, DC - a)][::-1], 9.9, 17.1)
    box(FI, 3.60, 4.75, 9.0, 16.30, DC + 0.4, FN - 0.4)
    for i in quattro(a):
        c = [(0.62 * math.cos(t), 14.6 + 0.62 * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))]
        anello(CC, [(-0.50, 10.6), (0.50, 10.6)] + [(x * 0.81, 14.6 + (z - 14.6) * 0.81) for x, z in c], [(-0.62, 10.5), (0.62, 10.5)] + c, [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
        for x in (-0.95, 0.95):
            box(CC, x - 0.14, x + 0.14, 10.0, 16.4, -0.05, 0.08)
    for i in (-1, 1):
        for j in (-1, 1):
            x, d = XC + i * 1.60, DC + j * 1.60
            box(CC, x - 0.28, x + 0.28, 9.98, 10.40, d - 0.28, d + 0.28)
            lathe(CC, x, d, 10.40, [(0, 0.27), (0.08, 0.28), (0.16, 0.24), (0.22, 0.215), (5.0, 0.185), (5.05, 0.21), (5.12, 0.19), (5.35, 0.20), (5.62, 0.30)], seg=12)
            box(CC, x - 0.28, x + 0.28, 16.0, 16.14, d - 0.28, d + 0.28)
            box(CC, x - 0.24, x + 0.24, 16.12, 17.05, d - 0.24, d + 0.24)
            pinnacolo(x + i * 0.12, d + j * 0.12, 17.42, 1.02)
    corsa(CC, quadro(a + 0.05), [(0.0, 16.35), (0.04, 16.38), (0.04, 16.55), (0.08, 16.60), (0.0, 16.62)], -0.2)
    corsa(CC, quadro(a + 0.33), [(0.0, 16.95), (0.03, 16.98), (0.08, 17.08), (0.18, 17.14), (0.20, 17.25), (0.28, 17.33), (0.28, 17.42), (0.0, 17.46)], -0.5)
    lastra(CC, [(XC - a, DC + a), (XC + a, DC + a), (XC + a, DC - a), (XC - a, DC - a)][::-1], 17.2, 17.47)
    # cella con quattro archi e la campana
    r, zi = 0.60, 20.28
    vano = [(-r, 17.95), (r, 17.95)] + [(r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))]
    for i in quattro(b):
        solido(CP, rett(-b, b, 17.40, 22.0), [(vano, None)], -0.42, 0.0)
        anello(CC, vano, [(-r - 0.16, 17.90), (r + 0.16, 17.90)] + [((r + 0.16) * math.cos(t), zi + (r + 0.16) * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))], [(0, -0.05), (0, 0.04), (1, 0.05), (1, -0.05)])
        for s in LAT:
            box(CC, *sorted((s * r, s * (r + 0.20))), zi - 0.12, zi, -0.43, 0.09)
            box(CP, *sorted((s * (b - 0.40), s * (b + 0.09))), 17.44, 21.45, -0.1, 0.09)
            box(CP, *sorted((s * (b - 0.56), s * (b - 0.40))), 17.44, 21.45, -0.1, 0.045)
    corsa(CC, quadro(b + 0.09), [(0.0, 20.86), (0.03, 20.90), (0.03, 21.02), (0.08, 21.10), (0.14, 21.18), (0.14, 21.26), (0.0, 21.28)], -0.1)
    corsa(CC, quadro(b + 0.09), [(0.0, 21.55), (0.03, 21.58), (0.03, 21.80), (0.08, 21.88), (0.20, 21.97), (0.22, 22.08), (0.33, 22.20), (0.39, 22.24), (0.39, 22.34), (0.0, 22.42)], -0.5)
    lastra(CC, [(XC - b, DC + b), (XC + b, DC + b), (XC + b, DC - b), (XC - b, DC - b)][::-1], 21.9, 22.42)
    lathe(BZ, XC, DC, 18.75, [(0.0, 0.46), (0.05, 0.47), (0.16, 0.38), (0.50, 0.28), (0.78, 0.25), (0.90, 0.16), (0.94, 0.03)], seg=14)
    box(IF, XC - 1.02, XC + 1.02, 19.70, 19.86, DC - 0.08, DC + 0.08)
    # attico coi balaustrini, pinnacoli, tamburo e guglia a gattoni
    h = 1.50
    for i in (-1, 1):
        for j in (-1, 1):
            x, d = XC + i * (h - 0.24), DC + j * (h - 0.24)
            box(CP, x - 0.27, x + 0.27, 22.38, 23.62, d - 0.27, d + 0.27)
            pinnacolo(x, d, 23.92, 1.0)
    for i in quattro(h):
        for k in range(4):
            x = -0.69 + 0.46 * k
            lathe(CC, x, -0.22, 22.42, [(0.0, 0.11), (0.08, 0.11), (0.12, 0.07), (0.28, 0.13), (0.42, 0.13), (0.60, 0.065), (0.80, 0.075), (0.98, 0.12), (1.06, 0.08), (1.12, 0.12), (1.20, 0.12)], seg=6)
    corsa(CC, quadro(h), [(0.0, 23.58), (0.04, 23.62), (0.06, 23.70), (0.13, 23.76), (0.16, 23.82), (0.16, 23.90), (0.0, 23.93)], -0.5)
    box(CP, XC - 1.0, XC + 1.0, 22.40, 23.88, DC - 1.0, DC + 1.0)
    lathe(CP, XC, DC, 23.80, [(0.0, 1.02), (0.50, 1.02)], seg=16)
    lathe(CC, XC, DC, 24.28, [(0.0, 1.03), (0.05, 1.10), (0.14, 1.12), (0.20, 1.02), (0.26, 0.96)], seg=16)
    lathe(CP, XC, DC, 24.50, [(0.0, 0.93), (0.60, 0.80), (1.25, 0.58), (1.95, 0.30)], seg=8)
    for k in range(8):
        t = 2 * math.pi * k / 8
        for j in range(8):
            z = 24.62 + 0.235 * j
            q = interpola([(0.30, 26.45), (0.58, 25.75), (0.80, 25.10), (0.93, 24.50)], z) + 0.03
            x, d = XC + q * math.sin(t), DC + q * math.cos(t)
            v = [kit.P(x + e * math.cos(t) * 0.075 + o * math.sin(t), z + y, d - e * math.sin(t) * 0.075 + o * math.cos(t)) for e, y, o in ((-1, -0.05, 0), (1, -0.05, 0), (1, 0.08, -0.02), (-1, 0.08, -0.02))] + [kit.P(x + 0.10 * math.sin(t), z + 0.10, d + 0.10 * math.cos(t))]
            kit.add(CC, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
    box(BU, XC - 0.14, XC + 0.14, 24.86, 25.38, DC + 0.5, DC + 0.775)
    prisma(CC, [(XC - 0.20, 24.80), (XC + 0.20, 24.80), (XC + 0.20, 25.38), (XC, 25.62), (XC - 0.20, 25.38)], DC + 0.5, DC + 0.77)
    lathe(CC, XC, DC, 26.40, [(0.0, 0.32), (0.05, 0.38), (0.13, 0.38), (0.18, 0.30), (0.40, 0.24), (0.62, 0.13), (0.76, 0.08), (0.80, 0.12), (0.88, 0.17), (0.97, 0.12), (1.0, 0.0)], seg=10)


# ---- collisioni, montaggio ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in LAT:
            box(BI, *sorted((s * 1.10, s * W)), FONDO, 9.1, DR, ADD)
            box(PT, *sorted((s * 1.57, s * 2.68)), FONDO, 5.4, 0.0, 0.72)
        box(BI, -1.10, 1.10, FONDO, 9.1, DR, -0.42)
        box(BI, -WA, WA, 9.1, 14.5, DR, 0.05)
        prisma(BI, [(-6.2, 14.5), (6.2, 14.5), (4.9, 15.8), (1.0, 17.6), (-1.0, 17.6), (-4.9, 15.8)], -0.8, 0.0)
        box(FI, -6.45, 6.45, 6.0, 14.25, FN - 0.4, DR)
        prisma(TE, [(-6.40, 14.20), (6.40, 14.20), (0, 17.42)], FN - 0.4, DR)
        lastra(FI, [(-9.1, DR), (W, DR), (W, -19.4), (9.3, -19.4), (9.3, -26.9), (-9.8, -27.1), (-9.6, -18.8)], FONDO, 7.12)
        box(FI, 6.0, 9.3, 7.0, 9.7, -26.9, -19.35)
        lastra(FI, [(-6.20, -27.0), (-6.30, -34.10), (3.30, -34.30), (4.40, -31.5), (7.55, -31.5), (7.60, -26.9)], FONDO, 9.12)
        box(CP, XC - 1.8, XC + 1.8, 9.0, 17.4, DC - 1.8, DC + 1.8)
        box(CP, XC - 1.5, XC + 1.5, 17.4, 24.3, DC - 1.5, DC + 1.5)
        # scale: piani inclinati, così si sale lisci
        su, giu = giro_scala(0, 0.0), giro_scala(8, 0.37)
        n = len(su)
        v = [kit.P(x, -0.30, d) for x, d in su] + [kit.P(x, -ZT, d) for x, d in giu] + [kit.P(x, FONDO, d) for x, d in giu]
        kit.add(GR, v, [list(range(n)), list(range(2 * n, 3 * n))[::-1]] + [[i + k * n, (i + 1) % n + k * n, (i + 1) % n + (k + 1) * n, i + (k + 1) * n] for k in (0, 1) for i in range(n)])
        v = [kit.P(x, z, d) for x in (-2.95, 2.95) for d, z in ((0.0, -0.4), (1.35, -0.4), (1.35, -0.30), (1.05, -0.15), (0.45, -0.15), (0.0, 0.0), (-0.45, 0.0))]
        kit.add(GR, v, [list(range(7)), list(range(7, 14))[::-1]] + [[i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i] for i in range(7)])
        v = [kit.P(x, z, d) for x in (W, 10.30) for d, z in ((-12.80, FONDO), (-12.80, -ZT), (-16.35, 0.0), (-19.38, 0.0), (-19.38, FONDO))]
        kit.add(GR, v, [list(range(5)), list(range(5, 10))[::-1]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
        v = [kit.P(x, z, d) for x in (10.30, 10.55) for d, z in ((-13.0, FONDO), (-13.0, -1.08), (-16.35, 0.92), (-19.38, 0.92), (-19.38, FONDO))]
        kit.add(FC, v, [list(range(5)), list(range(5, 10))[::-1]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
    solo_urto(f)


def calce(nome, macchie, grana, n=128):
    """intonaco dipinto: nuvole larghe e grana leggera, senza buchi."""
    rng = np.random.default_rng(1688 + len(nome))
    t = 1 + nuvole(rng, n, 4) * macchie + nuvole(rng, n, 16) * macchie * 0.8 + rng.uniform(-grana, grana, (n, n))
    return salva(nome, np.array(kit.COLORS[nome]) * t[..., None], FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    facciata()
    fastigio()
    portale()
    scalinata()
    navata()
    cappelle()
    campanile()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.55
    ob["lod1_fermi"] = ",".join((RO, GL, VD, RS, FI, TE, LA, GR))
    ob["lod1_via"] = ",".join((IF, FE, BZ, CL))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1688, {
        VD: rumore(0.05, 0.0), RS: rumore(0.05, 0.0), CO: rumore(0.055, 0.02), PT: rumore(0.05, 0.007), PS: rumore(0.04, 0.007), ST: rumore(0.07, 0.002), ZO: rumore(0.075, 0.03),
        GR: ("conci", 128, 6, 3, 0.05, 0.88, 0.09), FI: rumore(0.045, 0.002), FC: rumore(0.09, 0.02), CC: rumore(0.14, 0.03), TE: ("conci", 128, 14, 14, 0.12, 0.60, 0.12), CL: rumore(0.10, 0.0), LA: rumore(0.12, 0.01), VE: rumore(0.08, 0.0),
        IF: rumore(0.10, 0.0), LE: rumore(0.12, 0.0), FE: rumore(0.06, 0.0), BZ: rumore(0.12, 0.0), BU: rumore(0.02, 0.0)})
    for nome, a, b in ((BI, 0.012, 0.020), (RO, 0.045, 0.030), (GL, 0.045, 0.030)):
        img[nome] = calce(nome, a, b)
    scultura.righe(img[PS], 6, 0.72)
    img[CP] = tufo(CP, 9, 34, 0.045, 700, 0.88, 52, prefisso=FILE)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
