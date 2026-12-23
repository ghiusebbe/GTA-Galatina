"""
Chiesa Madre di San Nicola Vescovo, Corigliano d'Otranto: facciata liscia col rosone traforato, portale del 1573 di Gabriele Licciardi (Redentore,
Madonna e San Nicola nella lunetta), torre campanaria con le fasce di archetti e i leoni seduti, scala fra due aiuole tonde.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/corigliano_chiesa_madre.blend --python Modelli/corigliano_chiesa_madre.py [-- bozza]
    blender -b Modelli/corigliano_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta

Misure: sei foto risolte insieme (Tools/sorgenti/corigliano_chiesa_madre/misure.json), scala dall'ortofoto; fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x dall'asse della porta (destra di chi guarda), d sporgenza dal muro della facciata, z dalla soglia (la strada sta ALZA più in basso:
ci pensa kit.P). s = -1 a sinistra, 1 a destra.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, lathe, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, corsa, curva, lastra, muro_tondo, nastro, posa, sagoma, su_faccia, tornito, volto  # noqa: E402

ID = "corigliano_chiesa_madre"
ALZA = 1.26                                                # soglia sopra la strada: sette gradini da 18 cm
NOMI = ("muro", "liste", "carparo", "solco", "cornice", "muschio", "archetti", "fondo", "portale", "scuro", "intaglio", "statue", "lichene", "rosone", "traforo", "vetro",
        "legno", "ferro", "bronzo", "buio", "calce", "rosa", "crepa", "lettere", "fianco", "terrazza", "gradini", "muretti", "terra", "siepe", "siepe_scura")
MU, LI, CP, SO, CO, MS, AR, FO, PO, OM, IN, ST, LC, RO, TR, VE, LG, FE, BR, BU, CA, RS, CR, LE, FL, TT, GR, MR, TE, SI, SS = ("cor_" + n for n in NOMI)
kit.COLORS.update({
    MU: (0.85, 0.79, 0.66), LI: (0.87, 0.81, 0.68), CP: (0.80, 0.71, 0.55), SO: (0.60, 0.53, 0.42), CO: (0.74, 0.69, 0.58), MS: (0.50, 0.47, 0.37), AR: (0.85, 0.79, 0.67), FO: (0.66, 0.58, 0.46),
    PO: (0.82, 0.75, 0.62), OM: (0.52, 0.44, 0.33), IN: (0.78, 0.70, 0.57), ST: (0.84, 0.78, 0.66), LC: (0.61, 0.58, 0.47), RO: (0.64, 0.59, 0.48), TR: (0.80, 0.72, 0.58), VE: (0.33, 0.34, 0.36),
    LG: (0.13, 0.22, 0.22), FE: (0.14, 0.14, 0.15), BR: (0.33, 0.37, 0.33), BU: (0.09, 0.08, 0.07), CA: (0.88, 0.81, 0.68), RS: (0.81, 0.68, 0.55), CR: (0.42, 0.35, 0.26), LE: (0.45, 0.26, 0.19),
    FL: (0.79, 0.73, 0.61), TT: (0.74, 0.71, 0.63), GR: (0.72, 0.69, 0.61), MR: (0.77, 0.71, 0.58), TE: (0.40, 0.32, 0.22), SI: (0.23, 0.33, 0.13), SS: (0.12, 0.18, 0.08)})
kit.TILE.update({MU: 3.2, LI: 2.4, CP: 2.6, SO: 1.5, CO: 2.0, MS: 1.6, AR: 1.8, FO: 1.5, PO: 1.6, OM: 1.2, IN: 0.62, ST: 1.2, LC: 1.0, RO: 1.4, TR: 1.0, VE: 1.0, LG: 1.4, FE: 1.0, BR: 1.2, BU: 1.5,
                 CA: 2.0, RS: 2.0, CR: 1.0, LE: 1.0, FL: 4.0, TT: 4.0, GR: 2.0, MR: 2.0, TE: 2.0, SI: 1.2, SS: 1.2})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (LE,)
A, B = (-8.0, -12.0), (8.0, -12.0)

_P = kit.P
kit.P = lambda x, z, d: (lambda p: (p[0], p[1], p[2] + ALZA))(_P(x, z, d))

T1, T2, T3 = (-7.96, -2.33, 0.0, -5.63), (-7.90, -2.34, 0.0, -5.56), (-7.65, -2.39, -0.22, -5.48)      # i tre piani della torre: x0, x1, davanti, dietro
DX, ZF, ROS = 7.82, 10.50, (0.05, 8.29)                     # spigolo destro, cima della facciata, centro del rosone


def X(s, a, b):
    """tratto da a a b a destra (s = 1) o il suo specchio a sinistra (s = -1)."""
    return (s * a, s * b) if s > 0 else (-b, -a)


def prisma(mat, pts, d0, d1):
    area = sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]))
    kit.prism(mat, pts if area > 0 else pts[::-1], d0, d1)


def ricciolo(mat, x, z, r, d0, d1, s, d=0.03):
    """rotolo di pietra: disco con la spirale sulla faccia."""
    n = 12 if r > 0.09 else 8
    disc(mat, x, z, r, d0, d1, seg=n)
    nastro(mat, [(x + s * r * (1 - 0.80 * i / n) * math.cos(2.6 * math.pi * i / n), z - r * (1 - 0.80 * i / n) * math.sin(2.6 * math.pi * i / n)) for i in range(n + 1)],
           [0.27 * r * (1.1 - 0.06 * i) for i in range(n + 1)], d1, d1 + d)


# ---- sculture nuove -----------------------------------------------------------------------------------------------------
def foglia_acanto():
    """foglia d'acanto alta 1 (la stessa di Sant'Irene): lobi ai bordi, costola in mezzo, cima rovesciata, guscio chiuso."""
    lobi = [(0.00, 0.24, 0.07), (0.17, 0.42, 0.13), (0.27, 0.29, 0.13), (0.45, 0.45, 0.20), (0.55, 0.31, 0.20), (0.72, 0.41, 0.29), (0.84, 0.30, 0.36), (0.95, 0.27, 0.48), (0.89, 0.21, 0.60), (0.76, 0.08, 0.60)]
    v, f = [], []
    for k, (z, w, d) in enumerate(lobi):
        e = 0.04 if k % 2 and k < 7 else 0.0
        for a, su, piu in ((-1, 0.06, e + 0.03), (-0.50, 0.0, -0.05), (0, -0.01, 0.09), (0.50, 0.0, -0.05), (1, 0.06, e + 0.03)):
            v.append((a * w, z + (su if k < 8 else 0.0), d + piu))
    n = len(lobi)
    for k in range(n - 1):
        f += [[5 * k + c, 5 * k + c + 1, 5 * k + c + 6, 5 * k + c + 5] for c in range(4)]
    b = len(v)
    giu = [(0.0, -0.10)] * 6 + [(0.05, -0.07), (0.08, -0.02), (0.05, 0.06), (0.0, 0.06)]
    for (z, w, d), (dz, dd) in zip(lobi, giu):
        v += [(-0.8 * w, z + dz, d + dd), (0.8 * w, z + dz, d + dd)]
    for k in range(n - 1):
        f += [[b + 2 * k + 1, b + 2 * k, b + 2 * k + 2, b + 2 * k + 3], [5 * k, 5 * k + 5, b + 2 * k + 2, b + 2 * k], [5 * k + 9, 5 * k + 4, b + 2 * k + 1, b + 2 * k + 3]]
    f += [[0, b, b + 1, 4, 3, 2, 1], [5 * n - 5, 5 * n - 4, 5 * n - 3, 5 * n - 2, 5 * n - 1, b + 2 * n - 1, b + 2 * n - 2]]
    return v, f


def foglia_piatta():
    """fogliolina di rilievo, lunga 1 verso l'alto, con la costola: 14 triangoli, per tralci e corone."""
    bordo = [(0.0, 0.0), (0.20, 0.22), (0.27, 0.50), (0.16, 0.78), (0.0, 1.0), (-0.16, 0.78), (-0.27, 0.50), (-0.20, 0.22)]
    v = [(x, z, 0.0) for x, z in bordo] + [(0.0, 0.25, 0.16), (0.0, 0.70, 0.20)]
    f = [[0, 1, 8], [1, 2, 8], [2, 9, 8], [2, 3, 9], [3, 4, 9], [4, 5, 9], [5, 6, 9], [6, 8, 9], [6, 7, 8], [7, 0, 8], [7, 6, 5, 4, 3, 2, 1, 0]]
    return v, f


def figure_nuove():
    f, D = scultura.scolpisci, {}
    D["acanto"], D["foglia"] = foglia_acanto(), foglia_piatta()
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = f("cor_rosa", q, 0.045, 90, 1)
    naso = lambda x, z, d, r: ("c", (x, z + r * 0.15, d + r * 0.84), (x, z - r * 0.16, d + r * 0.94), r * 0.10, r * 0.13)
    # il Redentore alla colonna: nudo col panno ai fianchi, braccia lungo il corpo legate dietro, capo un po' chino coi capelli lunghi; alto 1,72
    vis = scultura.viso(0.02, 1.56, 0.075, 0.110, 0.05)
    vis[2] = naso(0.02, 1.56, 0.075, 0.110)
    q = [("b", (0, 0.03, 0), (0.24, 0.03, 0.17)), ("u", (0, 1.20, 0.0), (0.168, 0.16, 0.108)), ("u", (0, 1.30, -0.01), (0.190, 0.068, 0.088)), ("u", (0, 1.04, 0.005), (0.150, 0.17, 0.100)), ("u", (0, 0.88, 0.0), (0.168, 0.11, 0.115)),
         ("u", (-0.075, 1.245, 0.066), (0.090, 0.062, 0.030)), ("u", (0.075, 1.245, 0.066), (0.090, 0.062, 0.030)), ("u", (0, 1.05, 0.085), (0.065, 0.10, 0.025)), ("c", (0, 1.34, 0.01), (0.01, 1.46, 0.04), 0.062, 0.058)] + vis
    for l in (-1, 1):
        q += [("c", (l * 0.185, 1.29, -0.01), (l * 0.232, 1.02, -0.05), 0.052, 0.041), ("c", (l * 0.232, 1.02, -0.05), (l * 0.215, 0.76, -0.02), 0.040, 0.028), ("u", (l * 0.212, 0.72, -0.01), (0.030, 0.050, 0.032)),
              ("c", (0.02 + l * 0.088, 1.56, 0.02), (0.02 + l * 0.080, 1.40, 0.02), 0.036, 0.030)]                                     # capelli
    q += [("c", (-0.085, 0.80, 0.0), (-0.090, 0.46, 0.045), 0.098, 0.062), ("c", (-0.090, 0.46, 0.045), (-0.085, 0.12, 0.0), 0.060, 0.038), ("u", (-0.095, 0.085, 0.06), (0.045, 0.032, 0.095)),
          ("c", (0.090, 0.80, 0.0), (0.120, 0.47, 0.085), 0.098, 0.062), ("c", (0.120, 0.47, 0.085), (0.130, 0.12, 0.02), 0.060, 0.038), ("u", (0.145, 0.085, 0.08), (0.045, 0.032, 0.095))]
    q += [("c", (-0.165, 0.94, 0.02), (0.0, 0.87, 0.125), 0.036, 0.040), ("c", (0.0, 0.87, 0.125), (0.170, 0.95, 0.02), 0.040, 0.034), ("c", (-0.165, 0.86, 0.03), (0.02, 0.77, 0.125), 0.040, 0.044), ("c", (0.02, 0.77, 0.125), (0.170, 0.86, 0.03), 0.044, 0.040),
          ("c", (-0.15, 0.80, 0.06), (0.10, 0.68, 0.11), 0.038, 0.042), ("c", (0.02, 0.74, 0.11), (0.155, 0.80, 0.07), 0.040, 0.036), ("c", (0.150, 0.90, 0.09), (0.180, 0.56, 0.08), 0.038, 0.022)]
    D["redentore"] = f("cor_redentore", q, 0.0115, 3200, 1)
    # la Madonna, in piedi e girata verso il Figlio: velo, mani giunte, manto lungo; guarda a destra (x positivo)
    vis = scultura.viso(0.075, 1.50, 0.105, 0.098, 0.0, 0)
    vis[2] = naso(0.075, 1.50, 0.105, 0.095)
    q = [("b", (0, 0.03, 0), (0.30, 0.03, 0.19)), ("t", (-0.04, 0.05, 0), (0.0, 0.62, 0.0), 0.245, 0.185), ("t", (0.0, 0.60, 0), (0.02, 1.10, 0.0), 0.185, 0.150), ("u", (0.03, 1.16, 0.0), (0.185, 0.17, 0.125)), ("u", (0.03, 1.28, -0.01), (0.19, 0.075, 0.105)),
         ("c", (0.05, 1.30, 0.01), (0.09, 1.42, 0.04), 0.062, 0.058), ("u", (0.075, 1.545, 0.035), (0.122, 0.130, 0.112)), ("u", (0.05, 1.40, -0.03), (0.135, 0.17, 0.09)), ("c", (-0.035, 1.50, 0.07), (-0.03, 1.28, 0.08), 0.038, 0.045), ("c", (0.185, 1.50, 0.07), (0.175, 1.28, 0.08), 0.036, 0.042),
         ("c", (0.20, 1.20, 0.03), (0.24, 1.00, 0.12), 0.066, 0.056), ("c", (0.24, 1.00, 0.12), (0.29, 1.12, 0.20), 0.052, 0.036), ("c", (-0.13, 1.20, 0.05), (-0.06, 0.99, 0.17), 0.066, 0.056), ("c", (-0.06, 0.99, 0.17), (0.25, 1.11, 0.22), 0.052, 0.036),
         ("u", (0.30, 1.15, 0.21), (0.045, 0.075, 0.040))]
    for e in range(9):
        t = math.pi * (e + 0.4) / 8.8
        q.append(("c", (-0.03 + 0.275 * math.cos(t), 0.08, 0.235 * math.sin(t)), (0.02 + 0.15 * math.cos(t + 0.25), 0.92 + 0.05 * (e % 3), 0.13 * math.sin(t + 0.25)), 0.040 + 0.012 * (e % 2), 0.020))
    q += [("c", (-0.10, 1.45, 0.02), (-0.24, 1.05, 0.03), 0.060, 0.065), ("c", (-0.24, 1.05, 0.03), (-0.32, 0.30, 0.03), 0.065, 0.080), ("c", (-0.20, 1.00, 0.10), (-0.26, 0.25, 0.14), 0.040, 0.050), ("c", (-0.32, 0.30, 0.03), (-0.36, 0.08, 0.05), 0.080, 0.075),
          ("c", (-0.14, 1.02, 0.14), (0.12, 0.70, 0.17), 0.030, 0.036), ("c", (-0.17, 0.86, 0.14), (0.14, 0.50, 0.17), 0.030, 0.036)]
    D["madonna"] = f("cor_madonna", q + vis, 0.0115, 3000, 1)
    # San Nicola: mitria, piviale chiuso sul petto, libro in mano; guarda a sinistra (x negativo)
    vis = scultura.viso(-0.08, 1.42, 0.085, 0.104, 0.07, 0)
    vis[2] = naso(-0.08, 1.42, 0.085, 0.100)
    q = [("b", (0, 0.03, 0), (0.30, 0.03, 0.19)), ("t", (0.0, 0.05, 0), (0.0, 0.62, 0.0), 0.235, 0.190), ("t", (0.0, 0.60, 0), (-0.01, 1.06, 0.0), 0.190, 0.160), ("u", (-0.02, 1.12, 0.0), (0.20, 0.17, 0.130)), ("u", (-0.02, 1.22, -0.01), (0.205, 0.075, 0.110)),
         ("c", (-0.04, 1.24, 0.01), (-0.08, 1.36, 0.04), 0.064, 0.060), ("t", (-0.08, 1.475, 0.070), (-0.08, 1.60, 0.060), 0.102, 0.118), ("t", (-0.08, 1.60, 0.060), (-0.08, 1.82, 0.05), 0.118, 0.018), ("c", (-0.08, 1.50, 0.168), (-0.08, 1.74, 0.105), 0.014, 0.012),
         ("c", (-0.21, 1.14, 0.03), (-0.26, 0.94, 0.12), 0.070, 0.058), ("c", (-0.26, 0.94, 0.12), (-0.27, 1.02, 0.21), 0.052, 0.036), ("u", (-0.27, 1.04, 0.22), (0.040, 0.050, 0.040)), ("b", (-0.25, 0.93, 0.22), (0.030, 0.105, 0.075)),
         ("c", (0.14, 1.14, 0.05), (0.08, 0.92, 0.17), 0.070, 0.058), ("c", (0.08, 0.92, 0.17), (-0.18, 0.90, 0.22), 0.052, 0.036)]
    for e in range(9):
        t = math.pi * (e + 0.4) / 8.8
        q.append(("c", (0.255 * math.cos(t), 0.08, 0.235 * math.sin(t)), (-0.01 + 0.15 * math.cos(t + 0.25), 0.88 + 0.05 * (e % 3), 0.135 * math.sin(t + 0.25)), 0.038 + 0.012 * (e % 2), 0.020))
    q += [("c", (0.12, 1.22, 0.02), (0.24, 0.90, 0.03), 0.070, 0.075), ("c", (0.24, 0.90, 0.03), (0.33, 0.20, 0.02), 0.075, 0.095), ("c", (0.18, 0.95, 0.10), (0.27, 0.18, 0.13), 0.045, 0.058), ("c", (0.10, 1.10, 0.13), (0.17, 0.35, 0.18), 0.030, 0.036),
          ("c", (-0.20, 1.18, 0.05), (-0.24, 0.60, 0.10), 0.040, 0.045), ("c", (0.15, 1.24, 0.03), (-0.02, 1.06, 0.14), 0.036, 0.030), ("c", (-0.18, 1.24, 0.03), (-0.05, 1.06, 0.14), 0.036, 0.030)]
    D["nicola"] = f("cor_nicola", q + vis, 0.0115, 3000, 1)
    # leone seduto della torre: criniera a ciocche, muso avanti, zampe dritte; alto 1
    q = [("u", (0, 0.24, -0.16), (0.19, 0.22, 0.22)), ("c", (0, 0.30, -0.08), (0, 0.62, 0.05), 0.175, 0.150), ("u", (0, 0.80, 0.10), (0.125, 0.125, 0.135)), ("u", (0, 0.755, 0.22), (0.070, 0.058, 0.080)), ("b", (0, 0.03, 0.0), (0.24, 0.03, 0.34))]
    for l in (-1, 1):
        q += [("c", (l * 0.105, 0.52, 0.10), (l * 0.115, 0.10, 0.20), 0.070, 0.050), ("u", (l * 0.115, 0.075, 0.25), (0.055, 0.035, 0.075)), ("u", (l * 0.175, 0.17, -0.10), (0.075, 0.13, 0.16)), ("u", (l * 0.185, 0.075, 0.03), (0.05, 0.035, 0.09)),
              ("u", (l * 0.085, 0.92, 0.07), (0.035, 0.045, 0.030))]
    q += [("u", (0.155 * math.cos(t), 0.77 + 0.150 * math.sin(t), 0.05), (0.052, 0.062, 0.075)) for t in (2 * math.pi * k / 9 for k in range(9))] + [("u", (0.12 * k, 0.60 - 0.05 * abs(k), 0.15), (0.05, 0.085, 0.05)) for k in (-1, 0, 1)]
    q += [("c", (0.0, 0.06, -0.33), (0.20, 0.10, -0.30), 0.035, 0.035), ("c", (0.20, 0.10, -0.30), (0.24, 0.32, -0.14), 0.035, 0.050)]
    D["leone"] = f("cor_leone", q, 0.0150, 1100, 1)
    return D


# ---- archetti -----------------------------------------------------------------------------------------------------------
def striscia(mat, curva_, x0, passo, n, zt, d0, d1, pend=0.0):
    """lastra continua con n aperture uguali: curva_ = [(t, z)] del bordo basso di una campata, t da 0 a 1. Un solido chiuso; pend = quanto sale per metro."""
    pts = []
    for i in range(n):
        for t, z in curva_[(1 if i else 0):]:
            pts.append((x0 + passo * (i + t), z))
    v = []
    for x, z in pts:
        q = pend * (x - x0)
        v += [kit.P(x, z + q, d0), kit.P(x, z + q, d1), kit.P(x, zt + q, d1), kit.P(x, zt + q, d0)]
    m = len(pts)
    kit.add(mat, v, [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(m - 1) for k in range(4)] + [[0, 1, 2, 3], [4 * m - 1, 4 * m - 2, 4 * m - 3, 4 * m - 4]])


def tondo(z, r, p=0.07, n=8):
    """campata ad arco tondo: piedritto largo p, raggio r in altezza, imposta a z."""
    return [(0.0, z), (p, z)] + [(0.5 - (0.5 - p) * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(1, n)] + [(1 - p, z), (1.0, z)]


def acuto(z, h, p=0.06):
    m = [(p, z), (p + 0.03, z + 0.30 * h), (0.20, z + 0.58 * h), (0.34, z + 0.82 * h), (0.5, z + h)]
    return [(0.0, z)] + m + [(1 - t, q) for t, q in m[-2::-1]] + [(1.0, z)]


def trilobo(z, h):
    """tre lobi dentro l'archetto, con le due cuspidi."""
    m = [(0.12, z - 0.02), (0.14, z + 0.22 * h), (0.24, z + 0.36 * h), (0.33, z + 0.24 * h), (0.34, z + 0.55 * h), (0.42, z + 0.78 * h), (0.5, z + 0.84 * h)]
    return [(0.0, z - 0.02)] + m + [(1 - t, q) for t, q in m[-2::-1]] + [(1.0, z - 0.02)]


def fascia_archi(h, n, z0, z1, zt, d0, d1, punta, capo=0.36):
    """fascia di archetti trilobi su mensoline: mensole da z0 a z1, archi da z1 a zt; dal muro d0 alla sporgenza d1. h = mezza larghezza della faccia."""
    a, b = -h + capo, h - capo
    p, s = (b - a) / n, d1 - d0
    r = (zt - z1) * 0.80
    box(FO, a - 0.02, b + 0.02, z1 - 0.03, zt + 0.01, d0 - 0.1, d0 + 0.35 * s)
    if punta:
        striscia(AR, acuto(z1, r), a, p, n, zt, d0 - 0.05, d1)
        for i in range(1, n):                              # i triangolini scuri fra un arco e l'altro
            x = a + p * i
            prisma(FO, [(x - 0.26 * p, zt - 0.02), (x + 0.26 * p, zt - 0.02), (x, zt - 0.46 * r)], d1 - 0.02, d1 + 0.006)
    else:
        striscia(AR, tondo(z1, r), a, p, n, zt, d0 - 0.05, d1)
    striscia(AR, trilobo(z1, r), a, p, n, zt - 0.02, d0 - 0.05, d0 + 0.72 * s)
    m = (z0 + z1) / 2
    for i in range(1, n):                                  # mensola a due scalini
        x = a + p * i
        w = 0.21 * p
        wedge(AR, x - w, x + w, [(d0 - 0.05, z0), (d0 + 0.42 * s, z0), (d0 + 0.50 * s, z0 + 0.03), (d0 + 0.50 * s, m - 0.02), (d0 + 0.88 * s, m + 0.01), (d1 + 0.012, m + 0.05), (d1 + 0.012, z1 + 0.02), (d0 - 0.05, z1 + 0.02)])


def facce(t, dietro=True):
    """le facce di un piano della torre, viste da fuori: davanti, destra, dietro, sinistra."""
    x0, x1, d0, d1 = t
    q = [(x0, d0), (x1, d0), (x1, d1), (x0, d1)]
    for k in range(4):
        h, prima = su_faccia(q[k], q[(k + 1) % 4])
        yield k, h
        kit.frame[:] = prima


def giro(mat, t, prof, dietro=-0.4):
    x0, x1, d0, d1 = t
    q = [(x0, d0), (x1, d0), (x1, d1), (x0, d1)]
    m = ((x0 + x1) / 2, d1 - 0.0)
    corsa(mat, [((x0 + x1) / 2, d0), q[1], q[2], q[3], q[0], ((x0 + x1) / 2, d0)], prof, dietro)


def toppa(x0, x1, z0, z1, seme, dente=0.30, alto=0.36, d=0.012):
    """il muro grezzo di carparo in mezzo alle liste chiare: corsi alterni che si ammorsano."""
    n = round((z1 - z0) / alto)
    for i in range(n):
        e, g = (0.5 + 0.5 * math.sin(seme + 2.3 * i)) * dente, (0.5 + 0.5 * math.sin(seme * 1.7 + 3.1 * i)) * dente
        box(CP, x0 + e, x1 - g, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, -0.1, d)


def torre(D, sol):
    for (x0, x1, d0, d1), z0, z1 in ((T1, -ALZA - 0.2, 6.6), (T2, 6.6, 13.7), (T3, 13.7, 14.93), (T3, 17.66, 20.75)):
        sol(True)
        box(MU, x0, x1, z0, z1, d1, d0)
    sol(False)
    # ---- primo piano
    for k, h in facce(T1):
        for s in (-1, 1):
            box(LI, *X(s, h - 0.36, h + 0.04), -ALZA - 0.2, 5.33, -0.1, 0.04)
        fascia_archi(h, 11, 5.24, 5.47, 5.74, 0.0, 0.09, False)
        box(MU, -h, h, 5.74, 6.05, -0.1, 0.09)
        fascia_archi(h, 11, 6.00, 6.25, 6.56, 0.09, 0.18, False)
        if k != 1:
            toppa(-1.90, 1.95, -ALZA, 5.15, 1.0 + k)
    giro(CO, T1, [(0.09, 6.55), (0.18, 6.57), (0.19, 6.62), (0.205, 6.63), (0.21, 6.69), (0.24, 6.72), (0.24, 6.74), (0.16, 6.76)])
    giro(MS, T1, [(0.20, 6.74), (0.27, 6.75), (0.275, 6.81), (0.0, 6.90)])
    # ---- secondo piano
    for k, h in facce(T2):
        for s in (-1, 1):
            box(LI, *X(s, h - 0.34, h + 0.035), 6.8, 12.15, -0.1, 0.035)
        fascia_archi(h, 11, 12.05, 12.32, 12.63, 0.0, 0.08, True)
        box(MU, -h, h, 12.63, 12.95, -0.1, 0.08)
        fascia_archi(h, 12, 12.90, 13.19, 13.54, 0.08, 0.16, True, 0.22)
        toppa(-1.90, 1.92, 7.10, 11.95, 4.0 + k, 0.55, 0.27)
        if k != 1:                                         # finestrina quadrata
            box(BU, -0.17, 0.17, 10.08, 10.56, -0.05, 0.020)
            for a, b, c, e in ((-0.25, -0.17, 10.0, 10.62), (0.17, 0.25, 10.0, 10.62), (-0.25, 0.25, 10.56, 10.66), (-0.25, 0.25, 9.98, 10.08)):
                box(LI, a, b, c, e, -0.05, 0.035)
    giro(CO, T2, [(0.08, 13.53), (0.16, 13.55), (0.17, 13.62), (0.19, 13.63), (0.195, 13.70), (0.225, 13.73), (0.225, 13.76), (0.14, 13.78)])
    giro(MS, T2, [(0.19, 13.76), (0.25, 13.77), (0.255, 13.83), (-0.10, 13.96)], -0.6)
    # spigoli: capitelli delle liste e dadi fra le due fasce
    for t, zz in ((T1, ((5.33, 5.55, 0.04, 0.13), (5.55, 6.02, 0.075, 0.075), (6.02, 6.36, 0.10, 0.22), (6.36, 6.58, 0.185, 0.185))), (T2, ((12.12, 12.40, 0.03, 0.12), (12.40, 12.92, 0.09, 0.09), (12.90, 13.22, 0.10, 0.17), (13.22, 13.56, 0.165, 0.165)))):
        x0, x1, d0, d1 = t
        for cx, cd in ((x0, d0), (x1, d0), (x1, d1), (x0, d1)):
            sx, sd = (1 if cx == x0 else -1), (-1 if cd == d0 else 1)
            for za, zb, e0, e1 in zz:
                w = 0.36 if t is T1 or zb < 12.95 else 0.24
                if e0 == e1:
                    corpi = [(za, zb, e0)]
                else:                                      # echino a tre scalini
                    a = (zb - za) / 4
                    corpi = [(za, za + a, e0 + (e1 - e0) * 0.35), (za + a, za + 2 * a, e0 + (e1 - e0) * 0.15), (za + 2 * a, za + 3 * a, e0 + (e1 - e0) * 0.65), (za + 3 * a, zb, e1)]
                for p, q, e in corpi:
                    xs, ds = sorted((cx - sx * e, cx + sx * w)), sorted((cd - sd * e, cd + sd * w))
                    box(LI, *xs, p, q, *ds)
    for k, h in facce(T1):                                 # rosetta nei dadi
        for s in (-1, 1):
            for z in (5.80, 6.47):
                posa(LI, D["foglia"], s * (h - 0.14), z + 0.10, 0.075 if z < 6 else 0.185, 0.19, 1, giro=math.pi)
    # ---- cella campanaria
    x0, x1, d0, d1 = T3
    v = 0.535
    sol(True)
    for k, h in facce(T3):
        for s in (-1, 1):
            box(MU, *X(s, v, h), 14.93, 17.66, -0.48, 0.0)
    sol(False)
    box(BU, x0 + 0.46, x1 - 0.46, 14.90, 14.96, d1 + 0.46, d0 - 0.46)
    box(BU, x0 + 0.22, x1 - 0.22, 17.60, 17.70, d1 + 0.22, d0 - 0.22)
    for k, h in facce(T3):
        for s in (-1, 1):
            box(LI, *X(s, h - 0.34, h + 0.04), 13.75, 19.00, -0.1, 0.04)
            box(BU, *X(s, v + 0.002, h - 0.50), 14.93, 17.6, -0.51, -0.475)
            # capitello a foglie in cima alla lista
            box(LI, *X(s, h - 0.35, h + 0.07), 19.00, 19.06, -0.1, 0.07)
            box(CO, *X(s, h - 0.33, h + 0.05), 19.06, 19.33, -0.1, 0.05)
            for j in range(2):
                posa(LI, D["acanto"], s * (h - 0.23 + 0.19 * j), 19.06, 0.03, 0.20, 1, kz=0.27)
            box(LI, *X(s, h - 0.37, h + 0.10), 19.33, 19.41, -0.1, 0.10)
            # stipiti a due fasce, imposte e davanzale
            box(LI, *X(s, v, v + 0.24), 15.22, 17.55, -0.2, 0.045)
            box(LI, *X(s, v + 0.24, v + 0.40), 15.22, 17.55, -0.1, 0.085)
            box(LI, *X(s, v + 0.02, v + 0.43), 15.10, 15.22, -0.1, 0.10)
            for z, a, e in ((17.55, 0.44, 0.10), (17.63, 0.48, 0.14), (17.74, 0.52, 0.18)):
                box(CO if z > 17.7 else LI, *X(s, v - 0.02, v + a), z, z + (0.08 if z < 17.6 else 0.11), -0.1, e)
            for z, e in ((17.58, 0.07), (17.67, 0.11), (17.76, 0.14)):
                box(CO if z > 17.7 else LI, *X(s, v + 0.40, v + 0.86), z, z + 0.09, -0.1, e)
        for z, w, e in ((14.72, 0.98, 0.10), (14.80, 1.01, 0.15), (14.89, 1.04, 0.19)):
            box(CO if z > 14.85 else LI, -w, w, z, z + 0.09, -0.3, e)
        # lunetta scolpita: due foglie a cuore, archivolto a tre giri
        zc = 17.85
        kit.half_disc(FO, 0.0, zc, 0.60, -0.1, 0.012, seg=12)
        box(FO, -0.56, 0.56, 17.62, zc, -0.2, 0.012)
        for s in (-1, 1):
            for a, l in ((0.25, 0.36), (0.85, 0.32), (1.5, 0.27), (2.2, 0.24)):
                posa(LI, D["foglia"], s * 0.06, 17.96, 0.01, l, 1, giro=-s * a)
            posa(LI, D["rosa"], s * 0.16, 17.78, 0.01, 0.22)
        arco(LI, 0.0, zc, 0.66, 0.66, 0.12, -0.1, 0.07, n=16)
        arco(LI, 0.0, zc, 0.80, 0.80, 0.16, -0.1, 0.11, n=18)
        arco(CO, 0.0, zc, 0.93, 0.93, 0.15, -0.1, 0.17, n=18)
        fascia_archi(h, 11, 18.90, 19.12, 19.45, 0.0, 0.08, False, 0.38)
        box(MU, -h, h, 19.45, 19.85, -0.1, 0.08)
        fascia_archi(h, 11, 19.78, 20.02, 20.40, 0.08, 0.16, False, 0.20)
        box(LI, -h, -h + 0.22, 19.72, 20.42, -0.1, 0.165)
        box(LI, h - 0.22, h, 19.72, 20.42, -0.1, 0.165)
    for cx, cd in ((x0, d0), (x1, d0), (x1, d1), (x0, d1)):
        box(LI, cx - 0.165, cx + 0.165, 19.72, 20.42, cd - 0.165, cd + 0.165)
        box(LI, cx - 0.10, cx + 0.10, 19.62, 19.74, cd - 0.10, cd + 0.10)
    giro(CO, T3, [(0.08, 20.39), (0.16, 20.41), (0.17, 20.50), (0.20, 20.52), (0.205, 20.62), (0.24, 20.66), (0.24, 20.70), (0.15, 20.72)])
    giro(MS, T3, [(0.20, 20.69), (0.27, 20.71), (0.275, 20.80), (0.0, 20.86)])
    box(TT, x0, x1, 20.72, 20.80, d1, d0)
    sol(True)
    box(MS, x0 + 0.05, x1 - 0.05, 20.70, 20.83, d1 + 0.05, d0 - 0.05)
    sol(False)
    box(CO, -5.75, -4.35, 20.8, 21.08, -3.6, -2.2)          # la botola sul tetto
    # il castello di legno in mezzo, scuro, e una campana davanti a ogni finestra a ponente e a mezzogiorno
    c, dc = (x0 + x1) / 2, (d0 + d1) / 2
    box(BU, c - 0.85, c + 0.85, 14.93, 17.62, dc - 0.85, dc + 0.85)
    for k, h in facce(T3):
        if k > 1:
            continue
        q = -1.02
        lathe(BR, 0.0, q, 0.0, [(16.24, 0.42), (16.28, 0.46), (16.36, 0.43), (16.50, 0.365), (16.74, 0.31), (17.00, 0.28), (17.10, 0.24), (17.17, 0.14), (17.19, 0.04)], seg=16)
        lathe(BR, 0.0, q, 0.0, [(16.56, 0.345), (16.59, 0.372), (16.62, 0.335)], seg=16)
        box(FE, -0.95, 0.95, 17.28, 17.48, q - 0.10, q + 0.10)
        for e in (-0.10, 0.10):
            box(FE, e - 0.02, e + 0.02, 17.12, 17.52, q - 0.12, q + 0.12)
        tube(FE, (0.0, 16.72, q), (0.0, 16.18, q), 0.025, 0.05, seg=6)
    # i due leoni sugli spigoli davanti
    for s, x in ((-1, T2[0] + 0.02), (1, T2[1] - 0.02)):
        prima = volto(x, 0.02, s * 0.62)
        posa(ST, D["leone"], 0.0, 13.90, 0.0, 1.0, s)
        kit.frame[:] = prima


def murata():
    """l'arco murato ai piedi della torre, con quel che resta dell'intonaco, e le due crepe."""
    c, r, zs = -4.87, 1.50, 2.40
    bordo = [(c - r, -ALZA)] + [(c - r * math.cos(math.pi * i / 14), zs + r * math.sin(math.pi * i / 14)) for i in range(15)] + [(c + r, -ALZA)]
    prisma(CP, bordo, -0.05, 0.022)
    arco(SO, c, zs, r + 0.02, r + 0.02, 0.035, -0.05, 0.026, n=20)
    calce = [(-6.36, 2.05), (-6.34, 2.62), (-6.10, 3.22), (-5.72, 3.42), (-5.60, 3.66), (-5.20, 3.70), (-4.96, 3.86), (-4.60, 3.78), (-4.36, 3.82), (-3.98, 3.55), (-3.62, 3.18), (-3.42, 2.62), (-3.55, 2.32),
             (-4.05, 2.42), (-4.30, 2.16), (-4.42, 1.55), (-4.86, 1.32), (-5.35, 1.45), (-5.62, 1.20), (-6.05, 1.50)]
    m = (-4.95, 2.6)
    for a, b in zip(calce, calce[1:] + calce[:1]):         # a spicchi: il bordo è irregolare
        prisma(CA, [m, a, b], -0.05, 0.034)
    rosa = [(-4.28, 2.12), (-4.02, 2.38), (-3.56, 2.28), (-3.42, 2.50), (-3.40, 1.30), (-3.62, 0.62), (-4.10, 0.40), (-4.36, 0.95)]
    m = (-3.90, 1.5)
    for a, b in zip(rosa, rosa[1:] + rosa[:1]):
        prisma(RS, [m, a, b], -0.05, 0.030)
    for pt, w in (([(-6.38, 4.36), (-6.05, 4.42), (-5.80, 4.35), (-5.40, 4.44), (-5.05, 4.40), (-4.72, 4.46)], 0.055), ([(-5.35, 4.68), (-5.05, 4.72), (-4.85, 4.82), (-4.60, 4.80), (-4.45, 4.90)], 0.040), ([(-3.95, 4.95), (-3.60, 5.02), (-3.30, 5.12)], 0.030)):
        nastro(CR, pt, [w * (0.25 if i in (0, len(pt) - 1) else 1) for i in range(len(pt))], -0.05, 0.028)


# ---- facciata e rosone --------------------------------------------------------------------------------------------------
def facciata(sol):
    sol(True)
    box(MU, T1[1], DX, -ALZA - 0.2, 0.0, -1.0, 0.0)
    box(MU, T1[1], -0.99, 0.0, 3.68, -1.0, 0.0)
    box(MU, 0.99, DX, 0.0, 3.68, -1.0, 0.0)
    box(MU, T1[1], DX, 3.68, 4.82, -1.0, 0.0)
    box(MU, T1[1], -1.10, 4.82, 4.93, -1.0, 0.0)
    box(MU, 1.10, DX, 4.82, 4.93, -1.0, 0.0)
    arco_muro(MU, 0.0, 4.93, 1.10, T1[1], DX, 6.85, -1.0, 0.0, 16)
    muro_tondo(MU, *ROS, 1.12, T1[1], DX, 6.85, 9.85, -1.0, 0.0, 16)
    box(MU, T1[1], DX, 9.85, 10.40, -1.0, 0.0)
    sol(False)
    box(SO, -2.40, -2.345, -ALZA, 10.1, -0.3, 0.004)       # il taglio fra torre e facciata
    box(LI, 7.46, DX + 0.03, -ALZA - 0.2, 10.14, -0.4, 0.03)
    prima = volto(DX, 0.0, math.pi / 2)
    box(LI, -0.02, 0.42, -ALZA - 0.2, 10.14, -0.4, 0.03)
    kit.frame[:] = prima
    pl = [(T2[1] - 0.06, 0.0), (DX, 0.0), (DX, -4.5)]
    corsa(CO, pl, [(0.0, 10.12), (0.03, 10.14), (0.035, 10.21), (0.05, 10.22), (0.05, 10.29), (0.075, 10.33), (0.075, 10.36), (0.03, 10.37)], -0.3)
    corsa(MS, pl, [(0.05, 10.35), (0.095, 10.36), (0.10, 10.44), (0.0, 10.50)], -0.6)


def rosone(D):
    x, z = ROS
    # fuori un cordone di foglie annerito, poi un giro d'acanto, un listello liscio, la gola coi dentelli, il filo di perle e la transenna
    tornito(RO, x, z, [(1.06, -0.1), (1.40, -0.1), (1.41, 0.07), (1.36, 0.13), (1.29, 0.14), (1.24, 0.09), (1.20, 0.05), (1.10, 0.05), (1.06, 0.04)], 40)
    n = 52
    for i in range(n):
        a = 2 * math.pi * i / n
        posa(RO, D["foglia"], x + 1.27 * math.cos(a), z + 1.27 * math.sin(a), 0.115, 0.155, 1, giro=a - math.pi / 2 - 0.5)
    for i in range(36):
        a = 2 * math.pi * (i + 0.5) / 36
        posa(PO, D["foglia"], x + 1.085 * math.cos(a), z + 1.085 * math.sin(a), 0.045, 0.15, 1, giro=a - math.pi / 2)
    tornito(PO, x, z, [(1.00, -0.30), (1.13, -0.30), (1.13, 0.045), (1.09, 0.06), (1.03, 0.03), (1.00, -0.05)], 40)
    tornito(IN, x, z, [(0.86, -0.62), (1.13, -0.62), (1.13, -0.20), (1.01, -0.20), (0.97, -0.28), (0.95, -0.30), (0.90, -0.36), (0.87, -0.42)], 40)
    for i in range(30):                                    # dadini nella gola
        prima = kit.frame[:]
        a = 2 * math.pi * (i + 0.5) / 30
        q = [(x + r * math.cos(a + e / r), z + r * math.sin(a + e / r)) for r, e in ((0.955, -0.032), (1.02, -0.032), (1.02, 0.032), (0.955, 0.032))]
        prisma(LI, q, -0.35, -0.10)
        kit.frame[:] = prima
    for i in range(44):
        a = 2 * math.pi * i / 44
        q = [(x + r * math.cos(a + e / r), z + r * math.sin(a + e / r)) for r, e in ((0.885, -0.028), (0.945, -0.030), (0.945, 0.030), (0.885, 0.028))]
        prisma(LI, q, -0.45, -0.285)
    # transenna di pietra: sette colonne di fori ottagonali
    disc(VE, x, z, 1.0, -0.70, -0.56, seg=24)
    px, pz, r = 0.243, 0.288, 0.092
    for i in range(-3, 4):
        for j in range(-3, 3):
            cx, cz = x + i * px, z + 0.02 + (j + 0.5) * pz
            if math.hypot(cx - x, cz - z) > 0.90:
                box(TR, cx - px / 2, cx + px / 2, cz - pz / 2, cz + pz / 2, -0.54, -0.45)
                continue
            foro = [(cx + r * math.cos(math.pi * (k + 0.5) / 4), cz + 1.12 * r * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)]
            scultura.muro_forato(TR, cx - px / 2, cx + px / 2, cz - pz / 2, cz + pz / 2, foro, -0.54, -0.45)
            for q in (-1, 1):                              # le borchiette fra un foro e l'altro
                box(TR, cx + q * px * 0.36 - 0.016, cx + q * px * 0.36 + 0.016, cz + pz / 2 - 0.05, cz + pz / 2 - 0.018, -0.46, -0.432)


# ---- portale del 1573 ---------------------------------------------------------------------------------------------------
XC, DCOL = 1.315, 0.33                                      # asse delle colonne e loro distanza dal muro


def cornice(mat, pl, prof, dente=None, scuro=OM):
    corsa(mat, pl, prof, -0.2)
    if dente:
        z0, z1, o0, o1, passo = dente
        for a, b in zip(scultura.scosta(pl, o0), scultura.scosta(pl, o0)[1:]):
            l = math.dist(a, b)
            if l < 0.12:
                continue
            n = max(1, round(l / passo))
            h, prima = su_faccia(a, b)
            for i in range(n):
                c = -h + 2 * h * (i + 0.5) / n
                box(mat, c - passo * 0.30, c + passo * 0.30, z0, z1, -0.03, o1 - o0)
            kit.frame[:] = prima


def voluta(D, mat, x, z, r, d, s, sp=0.045):
    """girale: stelo a spirale che si assottiglia, foglie sul giro esterno, rosetta nel centro. s = verso; si attacca in basso."""
    n, giri = 20, 1.30
    P_ = []
    for i in range(n + 1):
        a, q = -math.pi / 2 - s * 0.25 + s * 2 * math.pi * giri * i / n, r * (1 - 0.72 * i / n)
        P_.append((x + q * math.cos(a), z + q * math.sin(a), a))
    nastro(mat, [p[:2] for p in P_], [r * (0.24 - 0.10 * i / n) for i in range(n + 1)], d - 0.02, d + sp)
    for i in (2, 5, 8, 11, 14):
        px, pz, a = P_[i]
        posa(mat, D["foglia"], px, pz, d + sp * 0.3, r * (0.62 if i < 12 else 0.45), 1, giro=a - math.pi / 2 + s * 0.8)
    posa(mat, D["rosa"], P_[-1][0], P_[-1][1], d, r * 0.85)


def tralcio(D, mat, x0, x1, zc, alto, d, n):
    """fregio a girali: volute alternate legate da uno stelo a onda, foglie negli attacchi."""
    p, r = (x1 - x0) / n, min((x1 - x0) / n, alto) * 0.44
    for i in range(n):
        c, s = x0 + p * (i + 0.5), 1 if i < n / 2 else -1
        voluta(D, mat, c, zc, r, d, s if i % 2 else -s)
        for q in (-1, 1):
            posa(mat, D["foglia"], c + p * 0.5 * s, zc + q * alto * 0.10, d, alto * 0.38, 1, giro=(0.0 if q > 0 else math.pi) + s * 0.35)


def candelabra(D, mat, x, z0, z1, d, w, passo=0.24):
    """motivo verticale: vasetti e coppie di foglie su uno stelo."""
    box(mat, x - 0.008, x + 0.008, z0, z1, d - 0.02, d + 0.010)
    n = round((z1 - z0) / passo)
    for i in range(n):
        z = z0 + (z1 - z0) * i / n
        for s in (-1, 1):
            posa(mat, D["foglia"], x, z + 0.02, d, w * 0.95, 1, giro=-s * 0.75)
        if i % 2:
            posa(mat, D["rosa"], x, z + passo * 0.80, d, w * 0.75)


def capitello(D, mat, x, d, r, z0, z1):
    H = z1 - z0
    zt = z1 - 0.12 * H
    lathe(FO, x, d, 0.0, [(z0, r), (z0 + 0.55 * H, r * 1.02), (zt - 0.03 * H, r * 1.25), (zt, r * 1.30)], seg=14)
    lathe(mat, x, d, 0.0, [(z0 - 0.02, r + 0.005), (z0 - 0.02, r + 0.03), (z0 + 0.03, r + 0.03), (z0 + 0.03, r)], seg=16)
    scultura.abaco(mat, x, d, zt, z1, r * 1.42, 0.16)
    for k, (z, alto, fase) in enumerate(((0.05, 0.46, 0.0), (0.26, 0.48, math.pi / 8))):
        for i in range(8):
            az = 2 * math.pi * i / 8 + fase
            if math.cos(az) < -0.40:
                continue
            prima = volto(x, d, az)
            posa(mat, D["acanto"], 0.0, z0 + z * H, r * 0.99, 0.42 * H, 1, kz=alto * H)
            kit.frame[:] = prima
    for az in (-math.pi / 4, math.pi / 4, -3 * math.pi / 4, 3 * math.pi / 4):
        prima = volto(x, d, az)
        for q in (-1, 1):
            p2 = volto(0.0, r * 1.45, q * math.pi / 4)
            ricciolo(mat, -q * 0.13 * H, zt - 0.13 * H, 0.14 * H, -0.12 * H, -0.02 * H, q, 0.018)
            kit.frame[:] = p2
        kit.frame[:] = prima
    for az in (0.0, -math.pi / 2, math.pi / 2):
        prima = volto(x, d, az)
        posa(mat, D["rosa"], 0.0, z1 - 0.08 * H, r * 1.16, 0.24 * H)
        kit.frame[:] = prima


def portale(D, sol):
    # piedistalli coi pannelli scolpiti
    for s in (-1, 1):
        x = s * XC
        sol(True)
        box(PO, x - 0.225, x + 0.225, 0.0, 1.03, -0.1, 0.60)
        sol(False)
        corsa(PO, [(x - 0.225, 0.0), (x - 0.225, 0.60), (x + 0.225, 0.60), (x + 0.225, 0.0)], [(0.0, -0.02), (0.045, 0.0), (0.045, 0.08), (0.03, 0.10), (0.012, 0.14), (0.0, 0.15)], -0.1)
        corsa(PO, [(x - 0.225, 0.0), (x - 0.225, 0.60), (x + 0.225, 0.60), (x + 0.225, 0.0)], [(0.0, 0.93), (0.02, 0.95), (0.05, 0.99), (0.055, 1.04), (0.0, 1.06)], -0.2)
        for p, q in (((x - 0.225, 0.60), (x + 0.225, 0.60)), ((x + 0.225, 0.60), (x + 0.225, 0.02)), ((x - 0.225, 0.02), (x - 0.225, 0.60))):
            h, prima = su_faccia(p, q)
            w = h - 0.055
            box(PO, -w, w, 0.20, 0.88, -0.02, 0.004)
            for a, b, c, e in ((-w, w, 0.18, 0.205), (-w, w, 0.875, 0.90), (-w, -w + 0.025, 0.18, 0.90), (w - 0.025, w, 0.18, 0.90)):
                box(PO, a, b, c, e, -0.02, 0.018)
            for q_ in (-1, 0, 1):
                posa(PO, D["foglia"], 0.0, 0.30, 0.004, 0.17, 1, giro=q_ * 0.95)
            posa(PO, D["rosa"], 0.0, 0.62, 0.004, 0.20)
            for q_ in (-1, 1):
                posa(PO, D["foglia"], 0.0, 0.70, 0.004, 0.14, 1, giro=q_ * 0.6)
            kit.frame[:] = prima
        # colonna: base attica, terzo basso scolpito, collarino di foglie, fusto scanalato
        r = 0.178
        lathe(PO, x, DCOL, 0.0, [(1.04, 0.225), (1.05, 0.245), (1.09, 0.250), (1.13, 0.235), (1.14, 0.205), (1.18, 0.200), (1.19, 0.215), (1.22, 0.215), (1.24, 0.190), (1.27, r)], seg=20)
        lathe(IN, x, DCOL, 0.0, [(1.25, r + 0.004), (2.02, r + 0.004)], seg=20)
        lathe(PO, x, DCOL, 0.0, [(2.00, r), (2.02, r + 0.028), (2.05, r + 0.032), (2.08, r + 0.028), (2.10, r)], seg=20)
        for az in range(7):
            prima = volto(x, DCOL, math.pi * (az / 6 - 0.5) * 1.25)
            posa(PO, D["foglia"], 0.0, 1.27, r - 0.002, 0.20, 1, kz=0.26)
            posa(PO, D["rosa"], 0.0, 1.70, r + 0.0, 0.13)
            for q in (-1, 1):
                posa(PO, D["foglia"], 0.0, 1.74, r, 0.15, 1, giro=q * 0.5)
            posa(PO, D["foglia"], 0.0, 2.10, r - 0.004, 0.18, 1, kz=0.24)
            kit.frame[:] = prima
        lathe(SO, x, DCOL, 0.0, [(2.08, r - 0.018), (2.60, r - 0.018), (3.46, r * 0.90 - 0.018)], seg=20)
        n = 18
        for i in range(n):
            a = 2 * math.pi * i / n
            if math.sin(a) < -0.75:
                continue
            v = []
            for z, q in ((2.09, r), (3.46, r * 0.90)):
                e = math.pi / n * 0.52
                v += [kit.P(x + p * math.cos(a + w), z, DCOL + p * math.sin(a + w)) for p, w in ((q - 0.05, e), (q, e), (q, -e), (q - 0.05, -e))]
            kit.add(PO, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k][::-1] for k in range(4)])
        lathe(PO, x, DCOL, 0.0, [(3.43, r * 0.90), (3.44, r * 0.90 + 0.022), (3.48, r * 0.90 + 0.022), (3.50, r * 0.90)], seg=20)
        capitello(D, PO, x, DCOL, r * 0.90, 3.50, 3.98)
        # pilastrini intagliati dietro le colonne e lungo la porta
        box(PO, *X(s, 1.115, 1.62), 0.0, 3.98, -0.1, 0.10)
        for a, b, d in ((1.495, 1.605, 0.108), (1.125, 1.165, 0.108)):
            box(IN, *X(s, a, b), 1.10, 3.90, 0.0, d)
        candelabra(D, PO, s * 1.55, 1.12, 3.85, 0.108, 0.10)
        box(PO, *X(s, 0.985, 1.025), 0.0, 3.70, -0.36, 0.05)
        box(IN, *X(s, 1.025, 1.115), 0.02, 3.82, -0.1, 0.060)
        candelabra(D, PO, s * 1.07, 0.10, 3.75, 0.060, 0.085)
        box(PO, *X(s, 1.105, 1.13), 0.0, 3.82, -0.1, 0.085)
    # architrave della porta: fascia intagliata e tre listelli
    box(PO, -1.0, 1.0, 3.66, 3.70, -0.36, 0.05)
    box(IN, -1.12, 1.12, 3.70, 3.81, -0.1, 0.060)
    for i in range(17):
        c = -1.04 + 2.08 * i / 16
        posa(PO, D["foglia"], c, 3.71 if i % 2 else 3.80, 0.060, 0.095, 1, giro=0.0 if i % 2 else math.pi)
    for z0, z1, d in ((3.81, 3.87, 0.085), (3.87, 3.93, 0.105), (3.93, 4.00, 0.125)):
        box(PO, -1.12, 1.12, z0, z1, -0.1, d)
    # trabeazione con i risalti sulle colonne
    a, b, dr = XC - 0.175, XC + 0.175, 0.50
    pl = [(-b - 0.08, 0.0), (-b, 0.02), (-b, dr), (-a, dr), (-a, 0.12), (a, 0.12), (a, dr), (b, dr), (b, 0.02), (b + 0.08, 0.0)]
    pl = [(-b, 0.0), (-b, dr), (-a, dr), (-a, 0.12), (a, 0.12), (a, dr), (b, dr), (b, 0.0)]
    cornice(PO, pl, [(0.0, 3.98), (0.02, 4.00), (0.02, 4.05), (0.035, 4.06), (0.04, 4.10), (0.075, 4.14), (0.08, 4.18), (0.0, 4.20)])
    sol(True)
    box(PO, -1.45, 1.45, 4.0, 4.80, -0.1, 0.12)
    for s in (-1, 1):
        box(PO, *X(s, a, b), 3.98, 4.80, -0.1, dr)
    sol(False)
    box(FO, -a, a, 4.20, 4.56, 0.0, 0.128)
    tralcio(D, PO, -a + 0.02, a - 0.02, 4.38, 0.34, 0.125, 8)
    for s in (-1, 1):                                      # dadi del fregio sopra le colonne: anfora e fogliame
        x = s * XC
        for p, q in (((x - 0.175, dr), (x + 0.175, dr)), ((x + 0.175, dr), (x + 0.175, 0.14)), ((x - 0.175, 0.14), (x - 0.175, dr))):
            h, prima = su_faccia(p, q)
            box(FO, -h + 0.02, h - 0.02, 4.21, 4.55, -0.02, 0.005)
            for q_ in (-1, 1):
                for z, g, l in ((4.22, 0.45, 0.17), (4.33, 0.75, 0.16), (4.42, 1.2, 0.13)):
                    posa(PO, D["foglia"], 0.0, z, 0.004, l, 1, giro=q_ * g)
            posa(PO, D["rosa"], 0.0, 4.47, 0.006, 0.16)
            kit.frame[:] = prima
    cornice(PO, pl, [(0.0, 4.54), (0.02, 4.55), (0.025, 4.58), (0.03, 4.585), (0.03, 4.655), (0.13, 4.67), (0.15, 4.68), (0.18, 4.72), (0.03, 4.73)], (4.585, 4.65, 0.028, 0.085, 0.085))
    corsa(OM, scultura.scosta(pl, 0.0), [(0.0, 4.60), (0.034, 4.60), (0.034, 4.64), (0.0, 4.64)], -0.1)
    corsa(PO, pl, [(0.12, 4.70), (0.215, 4.71), (0.235, 4.76), (0.25, 4.77), (0.05, 4.78)], -0.2)
    corsa(LC, pl, [(0.18, 4.765), (0.275, 4.77), (0.28, 4.80), (0.0, 4.845)], -0.3)
    porta()
    lunetta(D, sol)


def porta():
    box(LG, -1.0, 1.0, 0.0, 3.68, -0.44, -0.34)
    for s in (-1, 1):
        for z0, z1 in ((0.10, 0.62), (0.74, 1.55), (1.67, 2.50), (2.62, 3.58)):
            box(LG, *X(s, 0.10, 0.92), z0, z1, -0.36, -0.327)
    box(LG, -0.03, 0.03, 0.02, 3.66, -0.36, -0.318)
    for x in (-0.60, 0.72):                                # il portello
        box(BU, x - 0.006, x + 0.006, 0.25, 2.47, -0.36, -0.3255)
    box(BU, -0.60, 0.72, 2.464, 2.476, -0.36, -0.3255)
    arco(FE, -0.11, 1.24, 0.07, 0.05, 0.014, -0.33, -0.30, n=20, t1=-math.pi)
    box(LG, -0.98, 0.98, 0.0, 0.10, -0.36, -0.32)
    for z in (0.0,):
        box(GR, -1.0, 1.0, -0.05, 0.02, -0.45, 0.12)


def lunetta(D, sol):
    zc = 4.93
    kit.half_disc(CA, 0.0, zc, 1.14, -0.45, -0.32, seg=18)
    box(CA, -1.14, 1.14, 4.80, zc, -0.45, -0.32)
    # telaio col rettangolo, pilastrini a candelabra, fascia con la data
    for s in (-1, 1):
        box(PO, *X(s, 1.10, 1.70), 4.80, 6.44, -0.1, 0.045)
        box(PO, *X(s, 1.46, 1.70), 4.84, 6.22, -0.1, 0.085)
        box(IN, *X(s, 1.495, 1.665), 5.30, 6.20, 0.0, 0.090)
        candelabra(D, PO, s * 1.58, 5.32, 6.18, 0.090, 0.12, 0.21)
        corsa(PO, [(s * 1.58 - 0.12, 0.0), (s * 1.58 - 0.12, 0.085), (s * 1.58 + 0.12, 0.085), (s * 1.58 + 0.12, 0.0)], [(0.0, 6.20), (0.02, 6.22), (0.02, 6.25), (0.0, 6.27), (0.03, 6.36), (0.05, 6.38), (0.05, 6.43), (0.0, 6.44)], -0.1)
        for q in (-1, 1):
            posa(PO, D["foglia"], s * 1.58 + q * 0.055, 6.26, 0.09, 0.13)
        box(PO, *X(s, 1.40, 1.425), 5.0, 6.36, 0.0, 0.07)
    arco_muro(PO, 0.0, zc, 1.42, -1.46, 1.46, 6.44, -0.1, 0.045, 20)
    corsa(PO, [(-1.70, 0.0), (-1.70, 0.05), (1.70, 0.05), (1.70, 0.0)], [(0.0, 6.42), (0.04, 6.435), (0.045, 6.46), (0.065, 6.47), (0.065, 6.495), (0.0, 6.51)], -0.1)
    box(PO, -1.70, 1.70, 6.48, 6.74, -0.1, 0.055)
    for s in (-1, 1):
        for x, q in ((1.24, 1), (1.45, -1)):
            voluta(D, PO, s * x, 6.615, 0.095, 0.055, s * q, 0.03)
        posa(PO, D["foglia"], s * 1.54, 6.53, 0.055, 0.17, 1, giro=-s * 0.6)
        posa(PO, D["foglia"], s * 1.54, 6.70, 0.055, 0.15, 1, giro=-s * 2.2)
    for t, x in (("1", -0.94), ("5", -0.58), ("7", 0.50), ("3", 0.86)):
        kit.inscription(t, x - 0.05, x + 0.05, 6.61, 0.14, 0.060, LE, 2)
    for x in (-1.06, -0.80, -0.40, 0.33, 0.68, 1.03):
        disc(LE, x, 6.61, 0.011, 0.0, 0.060, seg=6)
    pl = [(-1.70, 0.0), (-1.70, 0.055), (1.70, 0.055), (1.70, 0.0)]
    corsa(OM, pl, [(0.0, 6.735), (0.03, 6.74), (0.03, 6.775), (0.0, 6.78)], -0.1)
    cornice(PO, pl, [(0.0, 6.725), (0.035, 6.73), (0.035, 6.745), (0.0, 6.745)])
    cornice(PO, pl, [(0.02, 6.77), (0.075, 6.775), (0.09, 6.80), (0.11, 6.805), (0.02, 6.815)], (6.735, 6.778, 0.028, 0.06, 0.062))
    corsa(LC, pl, [(0.05, 6.805), (0.145, 6.81), (0.15, 6.835), (0.0, 6.875)], -0.2)
    # archivolto: bastone liscio, corona di foglie, cordone annerito con la punta in mezzo
    arco(PO, 0.0, zc, 1.17, 1.17, 0.09, -0.35, 0.10, n=26)
    arco(IN, 0.0, zc, 1.40, 1.40, 0.24, -0.1, 0.075, n=26)
    arco(PO, 0.0, zc, 1.19, 1.19, 0.03, -0.1, 0.125, n=26)
    linea = [(1.455 * math.cos(t), zc + 1.455 * math.sin(t)) for t in (math.pi * (1 - i / 28) for i in range(29))]
    linea = [(x, z + 0.09 * max(0.0, 1 - abs(x) / 0.26) ** 2) for x, z in linea]
    sagoma(LC, linea, [(-0.075, 0.09), (-0.05, 0.13), (-0.02, 0.145), (0.015, 0.125), (0.02, 0.05)], 0.0, -0.1)
    n = 22
    for i in range(n):                                     # tralcio che sale dai due lati verso la cima
        t = math.pi * (i + 0.5) / n
        s = 1 if t < math.pi / 2 else -1
        c = (1.285 * math.cos(t), zc + 1.285 * math.sin(t))
        posa(PO, D["rosa"] if i % 2 else D["foglia"], c[0], c[1], 0.075, 0.17, 1, giro=t - math.pi / 2 + s * 1.57)
        for q in (-1, 1):
            posa(PO, D["foglia"], c[0], c[1], 0.075, 0.15, 1, giro=t - math.pi / 2 + (0.45 if q > 0 else math.pi - 0.45) * 1.0 + s * 0.5)
    for i in range(30):                                    # ricciolini sul cordone
        t = math.pi * (i + 0.5) / 30
        posa(LC, D["foglia"], 1.465 * math.cos(t), zc + 1.465 * math.sin(t) + 0.09 * max(0.0, 1 - abs(1.465 * math.cos(t)) / 0.26) ** 2, 0.10, 0.085, 1, giro=t - math.pi / 2 + (0.9 if t < math.pi / 2 else -0.9))
    for i in range(23):                                    # le mensoline a ricciolo sotto l'arco
        t = math.pi * (i + 0.5) / 23
        p2 = kit.frame[:]
        c, s_ = math.cos(t), math.sin(t)
        q = [((1.085 - r) * c - e * s_, zc + (1.085 - r) * s_ + e * c) for r, e in ((-0.01, -0.043), (-0.01, 0.043), (0.085, 0.030), (0.085, -0.030))]
        prisma(PO, q, -0.26, 0.03)
        for e in (-0.028, 0.028):
            disc(PO, (1.085 - 0.072) * c - e * s_, zc + (1.085 - 0.072) * s_ + e * c, 0.026, -0.10, 0.055, seg=6)
        kit.frame[:] = p2
    arco(OM, 0.0, zc, 1.09, 1.09, 0.012, -0.34, -0.01, n=26)
    # volute ai piedi dell'arco, stemmi e fogliame nei pennacchi
    for s in (-1, 1):
        ricciolo(LC, s * 1.60, 5.00, 0.135, -0.05, 0.16, -s, 0.03)
        ricciolo(LC, s * 1.56, 5.22, 0.10, -0.05, 0.14, s, 0.025)
        posa(LC, D["acanto"], s * 1.62, 5.27, 0.05, 0.24, 1, kz=0.27)
        nastro(LC, curva([(s * 1.45, 4.88), (s * 1.50, 5.05), (s * 1.66, 5.18), (s * 1.70, 5.34)], 3), 0.05, 0.0, 0.13)
        for z, g, l in ((5.52, -0.5, 0.17), (5.62, 0.7, 0.15), (5.74, -0.6, 0.15)):
            posa(PO, D["foglia"], s * 1.34, z, 0.045, l, 1, giro=-s * g)
        for x, z, g, l in ((0.86, 6.24, 1.2, 0.19), (0.93, 6.30, 0.3, 0.13), (1.02, 6.20, 1.9, 0.14), (0.72, 6.35, 1.4, 0.13)):
            posa(PO, D["foglia"], s * x, z, 0.045, l, 1, giro=-s * g)
    # sinistra: scudo partito, la croce e lo scaccato
    x, z = -1.255, 6.09
    prisma(PO, [(x - 0.16, z + 0.24), (x + 0.16, z + 0.24), (x + 0.16, z - 0.05), (x + 0.10, z - 0.19), (x, z - 0.27), (x - 0.10, z - 0.19), (x - 0.16, z - 0.05)], 0.0, 0.080)
    box(PO, x - 0.095, x - 0.080, z - 0.12, z + 0.20, 0.0, 0.095)
    box(PO, x - 0.140, x - 0.035, z + 0.09, z + 0.105, 0.0, 0.095)
    for i in range(3):
        for j in range(7):
            if (i + j) % 2 == 0:
                box(PO, x + 0.01 + 0.047 * i, x + 0.057 + 0.047 * i, z + 0.20 - 0.047 * j - 0.040, z + 0.20 - 0.047 * j, 0.0, 0.097)
    ricciolo(PO, x + 0.17, z + 0.25, 0.045, 0.0, 0.10, 1, 0.015)
    for g in (-2.4, -1.7, -1.0):
        posa(PO, D["foglia"], x + 0.18, z + 0.10, 0.045, 0.15, 1, giro=g)
    # destra: cartoccio con lo scudo liscio inciso
    x, z = 1.255, 6.10
    prisma(PO, [(x - 0.13, z + 0.20), (x + 0.13, z + 0.20), (x + 0.15, z), (x + 0.09, z - 0.17), (x, z - 0.24), (x - 0.09, z - 0.17), (x - 0.15, z)], 0.0, 0.095)
    for q in (-1, 1):
        nastro(OM, [(x + q * 0.055, z + 0.05), (x, z - 0.10)], 0.012, 0.0, 0.099)
        ricciolo(PO, x + q * 0.12, z + 0.24, 0.050, 0.0, 0.11, q, 0.015)
        nastro(PO, curva([(x + q * 0.16, z + 0.20), (x + q * 0.19, z + 0.02), (x + q * 0.14, z - 0.16), (x + q * 0.05, z - 0.27)], 3), 0.035, 0.0, 0.105)
    posa(PO, D["rosa"], x, z + 0.27, 0.045, 0.16)
    # le tre statue
    d = -0.02
    posa(ST, D["redentore"], 0.0, 4.83, d - 0.04, 0.665)
    prima = volto(-0.60, d - 0.02, 0.55)
    posa(ST, D["madonna"], 0.0, 4.83, 0.0, 0.545, kz=0.545)
    kit.frame[:] = volto(0.0, 0.0, 0.0) and prima
    prima = volto(0.62, d - 0.02, -0.55)
    posa(ST, D["nicola"], 0.0, 4.83, 0.0, 0.525, kz=0.505)
    kit.frame[:] = prima


# ---- scala, pianerottolo e aiuole ---------------------------------------------------------------------------------------
GRADI, PEDATA = 7, 0.41
ALZATA, FRONTE, MEZZA = ALZA / GRADI, 4.10, 1.18            # ripiano fino a FRONTE, mezza larghezza fra i parapetti
ELL = lambda s, a, k=1.0, e=0.0: (s * (1.42 + (2.20 + e) * math.cos(a)), (4.05 + e) * math.sin(a))      # balaustra curva del ripiano


def muro_basso(mat, pl, z0, z1, sp):
    """muretto lungo la linea pl (il filo esterno), spesso sp."""
    corsa(mat, pl, [(0.0, z0), (0.0, z1)], -sp)


def sagrato(D, sol):
    lancia = acuto(0.0, 0.20, 0.10)
    n = 9
    sol(True)
    for s in (-1, 1):
        a = [ELL(s, math.pi / 2 * i / n) for i in range(n + 1)]                          # dal muro della chiesa alla scala
        p = [(0.0, -0.1), (s * 3.62, -0.1)] + a[:] + [(0.0, 4.05)]
        lastra(GR, p[::1] if s < 0 else p[::-1], -ALZA - 0.1, 0.0)
    box(GR, -1.42, 1.42, -ALZA - 0.1, 0.0, 3.9, FRONTE)
    sol(False)
    for s in (-1, 1):
        a = [ELL(s, math.pi / 2 * i / n) for i in range(n + 1)]
        pl = a[::-1] if s > 0 else a                       # sempre da sinistra a destra di chi guarda
        sol(True)
        muro_basso(MR, pl, -ALZA - 0.1, 0.90, 0.24)
        sol(False)
        corsa(CO, pl, [(0.0, 0.86), (0.05, 0.89), (0.07, 0.93), (0.07, 0.98), (0.0, 1.01)], -0.30)
        corsa(MR, pl, [(0.0, 0.10), (0.05, 0.11), (0.05, 0.18), (0.02, 0.21), (0.0, 0.22)], -0.1)
        for p, q in zip(pl, pl[1:]):                       # archetti acuti ciechi, tre o quattro per tratto
            h, prima = su_faccia(p, q)
            m = max(2, round(2 * h / 0.165))
            box(FO, -h, h, 0.22, 0.86, -0.02, 0.006)
            striscia(MR, [(t, 0.62 + z) if 0.09 < t < 0.91 else (t, 0.22) for t, z in lancia], -h, 2 * h / m, m, 0.87, -0.02, 0.035)
            for i in range(m + 1):
                x = -h + 2 * h * i / m
                box(MR, max(-h, x - 0.03), min(h, x + 0.03), 0.52, 0.55, 0.0, 0.055)
            kit.frame[:] = prima
        # parapetti inclinati della scala: pieni, coi conci grezzi in cima e un pilastrino sul ripiano
        sol(True)
        x0, x1 = X(s, MEZZA, MEZZA + 0.34)
        k, d1 = ALZATA / PEDATA, FRONTE + PEDATA * GRADI + 0.12
        wedge(MR, x0, x1, [(FRONTE - 0.05, -ALZA - 0.1), (d1, -ALZA - 0.1), (d1, 0.88 - k * (d1 - FRONTE)), (FRONTE - 0.05, 0.88 + 0.02)])
        box(MR, x0 - 0.03, x1 + 0.03, -0.1, 1.00, FRONTE - 0.36, FRONTE + 0.02)
        sol(False)
        wedge(CO, x0 - 0.05, x1 + 0.05, [(FRONTE - 0.02, 0.86), (d1 + 0.05, 0.86 - k * (d1 + 0.05 - FRONTE)), (d1 + 0.05, 1.00 - k * (d1 + 0.05 - FRONTE)), (FRONTE - 0.02, 1.01)])
        box(CO, x0 - 0.08, x1 + 0.08, 1.00, 1.10, FRONTE - 0.41, FRONTE + 0.07)
        for lato in (-1, 1):                               # archetti anche sui fianchi, che scendono con la scala
            xx = x1 if lato > 0 else x0
            p, q = ((xx, d1), (xx, FRONTE)) if lato > 0 else ((xx, FRONTE), (xx, d1))
            h, prima = su_faccia(p, q)
            m = 17
            zz = (0.88 - k * (d1 - FRONTE)) if lato > 0 else 0.88
            striscia(MR, [(t, zz - 0.28 + z) if 0.09 < t < 0.91 else (t, zz - 0.66) for t, z in lancia], -h, 2 * h / m, m, zz - 0.02, -0.02, 0.022, k if lato > 0 else -k)
            kit.frame[:] = prima
    # gradini, con la rampa liscia per le collisioni
    for i in range(GRADI):
        z, d = -ALZATA * i, FRONTE + PEDATA * i
        if i:
            box(GR, -MEZZA - 0.02, MEZZA + 0.02, -ALZA - 0.1, z - 0.045, FRONTE - 0.2, d)
            box(GR, -MEZZA - 0.02, MEZZA + 0.02, z - 0.045, z, FRONTE - 0.2, d + 0.025)
    box(GR, -MEZZA - 0.02, MEZZA + 0.02, -0.045, 0.001, FRONTE - 0.3, FRONTE + 0.025)
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    f = FRONTE + PEDATA * GRADI
    wedge(GR, -MEZZA - 0.02, MEZZA + 0.02, [(FRONTE - 0.2, -ALZA - 0.1), (f, -ALZA - 0.1), (f, -ALZA - 0.02), (FRONTE, 0.0), (FRONTE - 0.2, 0.0)])
    sol(False)
    scultura._COLL["add"] = vera
    # aiuole a quarto di cerchio
    for s in (-1, 1):
        cx, cd, r, e = MEZZA + 0.30, 2.50, 4.57, MEZZA + 0.30     # fino a 6,05 dall'asse: foto aerea 2016 e muri del DBT
        fuori = [(cx + r * math.cos(t), cd + r * math.sin(t)) for t in (math.pi / 2 * (1 - i / 10) for i in range(11))] + [(cx + r, -0.05)]
        pl = fuori if s > 0 else [(-x, d) for x, d in fuori[::-1]]
        sol(True)
        muro_basso(MR, pl, -ALZA - 0.15, -0.46, 0.32)
        sol(False)
        corsa(CO, pl, [(0.0, -0.50), (0.05, -0.48), (0.06, -0.38), (0.03, -0.36)], -0.36)
        dentro = [(s * (e - 0.2), -0.05), (s * (e - 0.2), cd + r - 0.16)] + [(s * (cx + (r - 0.16) * math.cos(t)), cd + (r - 0.16) * math.sin(t)) for t in (math.pi / 2 * (1 - i / 10) for i in range(11))] + [(s * (cx + r - 0.16), -0.05)]
        sol(True)
        lastra(TE, dentro[::-1] if s > 0 else dentro, -ALZA - 0.1, -0.58)
        sol(False)
    for x, d, r, h, k in ((-2.95, 5.35, 0.60, 1.60, 1), (-3.95, 4.55, 0.74, 1.95, 2), (-4.85, 3.50, 0.68, 1.65, 3), (-5.20, 2.30, 0.52, 1.35, 4), (3.35, 4.90, 0.62, 1.50, 5), (4.25, 4.05, 0.68, 1.68, 6)):
        siepe(x, d, r, h, k)


def siepe(x, d, r, h, seme):
    """cipressina bassa e tonda: massa scura e ciuffi a fiamma, più chiari in cima."""
    z = -0.60
    lathe(SS, x, d, z, [(0.0, r * 0.45), (h * 0.12, r * 0.80), (h * 0.35, r * 0.92), (h * 0.60, r * 0.80), (h * 0.80, r * 0.50), (h * 0.92, r * 0.18)], seg=10)
    giri = 8
    for j in range(giri):
        t = (j + 0.4) / giri
        q = r * (0.98 * math.sin(math.pi * min(0.97, 0.22 + 0.72 * t)) ** 0.7)
        n = max(4, round(14 * q / r))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n + 0.6 * math.sin(seme * 3.1 + 5.7 * i + j)
            l = h * (0.13 + 0.05 * math.sin(seme + 2.9 * i + 1.3 * j))
            p = (x + q * 0.88 * math.cos(a), z + h * t * 0.86, d + q * 0.88 * math.sin(a))
            tube(SI if (i + j + seme) % 3 else SS, p, (x + q * 1.04 * math.cos(a), p[1] + l, d + q * 1.04 * math.sin(a)), r * 0.22, r * 0.05, seg=4)


# ---- navata, transetto, presbiterio (pianta di OpenStreetMap, ortofoto, quote della CTR: dalla strada quasi non si vedono) ----------------
NAV, ALA, RET = 13.0, 9.3, 11.2                              # cime di navata e transetto, navatelle, presbiterio


def finestra(c, z0, z1, w):
    box(BU, c - w, c + w, z0, z1, 0.0, 0.02)
    for a, b, p, q in ((c - w - 0.14, c - w, z0 - 0.06, z1 + 0.14), (c + w, c + w + 0.14, z0 - 0.06, z1 + 0.14), (c - w, c + w, z1, z1 + 0.14)):
        box(LI, a, b, p, q, 0.0, 0.06)
    box(CO, c - w - 0.20, c + w + 0.20, z0 - 0.18, z0 - 0.06, 0.0, 0.12)
    for k in (1, 2):
        z = z0 + (z1 - z0) * k / 3
        box(FE, c - w, c + w, z - 0.015, z + 0.015, 0.02, 0.04)
    box(FE, c - 0.015, c + 0.015, z0, z1, 0.02, 0.04)


def corpo(D, sol):
    g, tt = -ALZA - 0.2, 0.32

    def blocco(x0, x1, y0, y1, z, muretto=0.35, lati=(1, 1, 1, 1), piede=g):
        """corpo a terrazza: muri, lastrico e muretto con la cimasa. lati = davanti, destra, dietro, sinistra."""
        sol(True)
        box(FL, x0, x1, piede, z, -y1, -y0)
        sol(False)
        box(TT, x0 + 0.05, x1 - 0.05, z - 0.05, z + 0.03, -y1 + 0.05, -y0 - 0.05)
        q = [(x0, -y0), (x1, -y0), (x1, -y1), (x0, -y1)]
        for k in range(4):
            if lati[k]:
                h, prima = su_faccia(q[k], q[(k + 1) % 4])
                box(FL, -h, h, z - 0.1, z + muretto, -tt, 0.0)
                box(CO, -h - 0.05, h + 0.05, z + muretto, z + muretto + 0.09, -tt - 0.04, 0.06)
                kit.frame[:] = prima

    blocco(T1[1] - 0.1, 7.55, 0.95, 4.5, 9.95, 0.0, (0, 0, 0, 0))                        # subito dietro la facciata
    prima = volto(7.55, 0.0, math.pi / 2)
    box(FL, 0.9, 4.5, 9.8, 10.42, -0.3, 0.0)
    kit.frame[:] = prima
    blocco(3.4, 7.42, 4.5, 21.3, ALA, 0.30, (0, 1, 0, 0))
    blocco(-7.78, -4.1, 5.6, 21.2, ALA, 0.30, (0, 0, 0, 1))
    blocco(-4.5, 3.8, 4.5, 21.3, NAV, 0.25, (1, 1, 0, 1), 8.0)
    blocco(-12.45, 10.70, 21.15, 31.0, NAV, 0.30)
    blocco(-5.2, 3.92, 30.9, 39.7, RET, 0.30, (0, 1, 1, 1))
    blocco(-11.4, -5.0, 30.9, 39.8, 7.6, 0.30, (0, 0, 1, 1))
    sol(True)
    for x0, x1, y0, y1 in ((10.6, 11.6, 20.8, 22.5), (10.6, 11.6, 28.6, 30.4), (-13.25, -12.4, 21.0, 23.5), (-12.85, -12.4, 29.1, 31.0)):      # contrafforti del transetto
        wedge(FL, x0, x1, [(-y1, g), (-y0, g), (-y0, 10.4), (-(y0 + y1) / 2, 11.0), (-y1, 10.4)])
    for y in (8.4, 12.4, 16.6):                            # i muri rampanti sopra le navatelle
        for pts in ([(3.7, ALA - 0.1), (7.42, ALA - 0.1), (7.42, ALA + 0.75), (3.7, NAV - 0.9)], [(-7.78, ALA - 0.1), (-4.4, ALA - 0.1), (-4.4, NAV - 0.9), (-7.78, ALA + 0.75)]):
            prisma(FL, pts, -y - 0.75, -y)
            box(FL, *((7.40, 7.72) if pts[0][0] > 0 else (-8.08, -7.76)), g, ALA + 0.1, -y - 0.85, -y + 0.10)
    sol(False)
    for s, x, y0 in ((1, 7.42, 4.5), (-1, -7.78, 5.9)):    # finestre dei fianchi
        for xx, zz, z1, w in ((x, 5.6, 7.4, 0.42), (3.8 if s > 0 else -4.5, 10.6, 12.0, 0.40)):
            prima = volto(xx, 0.0, s * math.pi / 2)
            for y in (6.5, 10.8, 14.9, 19.2):
                if s < 0 and y < 7 and zz < 9:
                    continue
                finestra(s * y, zz, z1, w)
            kit.frame[:] = prima
    for s, x in ((1, 10.70), (-1, -12.45)):
        prima = volto(x, 0.0, s * math.pi / 2)
        finestra(s * 26.0, 7.8, 10.6, 0.60)
        kit.frame[:] = prima
    for y, zs in ((39.7, ((-0.6, 5.4, 8.2, 0.60),)), (39.8, ((-8.2, 4.4, 6.0, 0.42),))):
        prima = volto(0.0, -y, math.pi)
        for c, z0, z1, w in zs:
            finestra(-c, z0, z1, w)
        kit.frame[:] = prima
    # la cupoletta a gradoni, come un trullo, sull'angolo di nord-est
    x, d, z = -8.05, -35.05, 7.6
    lathe(FL, x, d, z, [(-0.2, 2.85), (0.55, 2.85)], seg=22)
    sol(True)
    lathe(FL, x, d, z, [(0.0, 2.75), (1.0, 2.55), (3.4, 0.35)], seg=10)
    sol(False)
    for i in range(8):
        r = 2.62 - 0.29 * i
        lathe(TT if i % 2 else FL, x, d, z + 0.50 + 0.36 * i, [(0.0, r + 0.02), (0.34, r), (0.38, r - 0.08)], seg=22 - i)
    lathe(CO, x, d, z + 3.3, [(0.0, 0.30), (0.30, 0.26), (0.36, 0.34), (0.44, 0.34), (0.62, 0.12), (0.80, 0.16), (0.92, 0.03)], seg=10)


def masse(sol):
    """collisioni semplici delle colonne e della porta."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for s in (-1, 1):
        box(PO, *X(s, XC - 0.19, XC + 0.19), 1.0, 4.0, 0.0, 0.52)
    box(PO, -1.0, 1.0, 0.0, 3.7, -0.9, -0.34)
    box(PO, -1.15, 1.15, 4.8, 6.2, -0.9, -0.32)
    box(PO, -1.2, 1.2, 7.0, 9.6, -0.9, -0.45)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = figure_nuove()
    torre(D, sol)
    murata()
    facciata(sol)
    rosone(D)
    portale(D, sol)
    sagrato(D, sol)
    corpo(D, sol)
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.60, ",".join((MU, CP, FL, MS, LI, VE, TT, GR, MR, SS))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.0012: ("rumore", 128, v, p)
    img = scultura.pietre_texture("corigliano_chiesa_", 1573, {
        MU: ("conci", 256, 11, 5, 0.035, 0.90, 0.050), LI: ("conci", 256, 7, 3, 0.035, 0.90, 0.040), CP: ("conci", 256, 10, 5, 0.060, 0.86, 0.070), FL: ("conci", 256, 13, 6, 0.045, 0.90, 0.06), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.06),
        MR: ("conci", 128, 5, 2, 0.05, 0.88, 0.07), SO: r(0.05, 0.0), CO: r(0.10, 0.006), MS: r(0.15, 0.010), AR: r(0.05), FO: r(0.06, 0.0), PO: r(0.06, 0.002), OM: r(0.05, 0.0), ST: r(0.05, 0.002), LC: r(0.15, 0.008), RO: r(0.12, 0.006), TR: r(0.06, 0.002),
        VE: r(0.12, 0.0), LG: ("colature", 128, 0.16, (0.23, 0.33, 0.32)), FE: r(0.05, 0.0), BR: ("colature", 128, 0.25, (0.45, 0.52, 0.46)), BU: r(0.05, 0.0), CA: r(0.045, 0.004), RS: r(0.06, 0.004), CR: r(0.08, 0.0), LE: r(0.06, 0.0), TT: r(0.10, 0.006),
        TE: r(0.12, 0.02), SI: r(0.20, 0.03), SS: r(0.15, 0.0)})
    img[IN] = scultura.girali(IN, "corigliano_chiesa_intaglio.png", 128, 0.75)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
