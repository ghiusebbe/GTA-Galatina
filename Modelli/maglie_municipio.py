"""
Municipio di Maglie, in Piazza Aldo Moro: portico a cinque archi col bugnato e i draghi di ferro che reggono i globi, balcone lungo quanto la facciata,
piano nobile con le lesene ioniche, attico col quadrante dell'orologio fra il Tempo alato e un putto, le due campane una sull'altra.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/maglie_municipio.blend --python Modelli/maglie_municipio.py [-- bozza]
    blender -b Modelli/maglie_municipio.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto della facciata risolte insieme (Tools/sorgenti/maglie_municipio/misure.json), pianta di OpenStreetMap, ortofoto di tre anni e Carta Tecnica.
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x dall'asse della facciata (positivo a destra di chi guarda, verso sud), d verso la piazza (0 = filo dei piloni), z dalla piazza.
L'origine del modello è sull'asse, 8 m dietro la facciata.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
from corsano_immacolata import solo_urto  # noqa: E402
from kit import ball, box, disc, lathe, prism, tube, wedge  # noqa: E402
from nardo_teatro import bugna, lontana, rett  # noqa: E402
from scultura import arco_muro, chiocciola, corsa, posa, solido, tornito  # noqa: E402
from soleto_assunta import faccia  # noqa: E402

kit.P = _P
ID = "maglie_municipio"
P_, FILE = "mgm_", "maglie_mu_"
MU, LE, FR, AT, CO, SP, BG, BP, FU, LI, ZO, GR, IN, VO, PO, OR, FI, QU, NE, BR, DR, RI, RA, GL, IF, VT, LG, BU, FN, RT, TE, LM, CL, VA, VE, LP, BL, V_, B_, R_, GI = (P_ + n for n in (
    "muro", "membri", "fregio", "attico", "cornici", "cornice_scura", "bugnato", "bugnato_piloni", "fughe", "liscia", "zoccolo", "gradini", "portico", "volte", "pavimento", "orologio", "figure",
    "quadrante", "nero", "bronzo", "draghi", "ringhiera", "ricami", "globi", "infissi", "vetri", "legno", "buio", "fianchi", "retro", "terrazza", "lamiera", "condizionatori", "vasi", "foglie", "lapide",
    "blu", "verde", "bianco", "rosso", "giallo"))
kit.COLORS.update({
    MU: (0.845, 0.785, 0.655), LE: (0.875, 0.82, 0.70), FR: (0.775, 0.735, 0.635), AT: (0.735, 0.705, 0.625), CO: (0.835, 0.775, 0.65), SP: (0.455, 0.43, 0.385), BG: (0.865, 0.82, 0.715), BP: (0.835, 0.755, 0.595),
    FU: (0.56, 0.48, 0.35), LI: (0.815, 0.745, 0.60), ZO: (0.82, 0.74, 0.59), GR: (0.68, 0.625, 0.525), IN: (0.765, 0.69, 0.545), VO: (0.79, 0.735, 0.62), PO: (0.46, 0.43, 0.385), OR: (0.725, 0.70, 0.625),
    FI: (0.69, 0.665, 0.60), QU: (0.90, 0.905, 0.90), NE: (0.055, 0.055, 0.06), BR: (0.215, 0.235, 0.225), DR: (0.115, 0.115, 0.12), RI: (0.145, 0.135, 0.13), RA: (0.145, 0.135, 0.13), GL: (0.93, 0.925, 0.89),
    IF: (0.145, 0.105, 0.09), VT: (0.33, 0.375, 0.41), LG: (0.40, 0.17, 0.10), BU: (0.055, 0.05, 0.045), FN: (0.745, 0.68, 0.545), RT: (0.79, 0.735, 0.625), TE: (0.715, 0.69, 0.635), LM: (0.60, 0.60, 0.585),
    CL: (0.83, 0.82, 0.78), VA: (0.60, 0.285, 0.195), VE: (0.27, 0.36, 0.17), LP: (0.90, 0.88, 0.835), BL: (0.075, 0.135, 0.42), V_: (0.10, 0.40, 0.22), B_: (0.90, 0.90, 0.87), R_: (0.68, 0.11, 0.12), GI: (0.86, 0.67, 0.13)})
kit.TILE.update({MU: 4.4, LE: 3.0, FR: 4.4, AT: 8.0, CO: 3.0, SP: 3.0, BG: 3.0, BP: 2.4, FU: 3.0, LI: 3.0, ZO: 2.4, GR: 2.4, IN: 4.4, VO: 4.0, PO: 3.2, OR: 4.0, FI: 1.4, QU: 1.0, NE: 1.0, BR: 1.0, DR: 1.0, RI: 1.0, GL: 1.0, IF: 1.0,
                 VT: 2.0, LG: 1.3, BU: 1.0, FN: 4.4, RT: 5.0, TE: 5.0, LM: 2.0, CL: 1.0, VA: 1.0, VE: 0.6, LP: 1.6, BL: 1.0, V_: 1.0, B_: 1.0, R_: 1.0, GI: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (RA,)           # fogli a due facce: il verso lo decide la ricetta
A, B = (-10.0, -8.0), (10.0, -8.0)
LAT = (-1, 1)

W = 14.03                                                  # mezza facciata
ASSI = (-10.47, -5.19, 0.0, 5.19, 10.47)                   # archi
R, ZA = 1.74, 5.47                                         # raggio e imposta
PIL = ((-14.03, -12.21), (-8.73, -6.93), (-3.45, -1.74), (1.74, 3.45), (6.93, 8.73), (12.21, 14.03))
MEZZI = [(a + b) / 2 for a, b in PIL]
SPESSO, FONDO = -2.0, -7.5                                 # spessore dei piloni, parete di fondo del portico
SOGLIA = 0.77
CORSI = [1.45 + 0.435 * k for k in range(9)]               # corsi dei piloni
LINEE = (5.50, 5.90, 6.29, 6.67, 7.06, 7.45, 7.85)         # giunti orizzontali sopra l'imposta
GOMITI = {1: (1.79, 1.70), 2: (1.65, 1.56), 3: (1.49, 1.37), 4: (1.30, 1.11), 5: (1.05, 0.81)}     # dove il giunto piega verso l'arco, e dove lo tocca
BALC, ZP = 0.56, 8.38                                      # sporgenza e piano del balcone
MP, LS = -0.18, -0.08                                      # filo del muro del piano nobile, delle lesene
LESENE = (-7.87, -2.63, 2.63, 7.87)
FIN = (-10.49, -5.20, 0.0, 5.20, 10.49)
TERR = 15.30                                               # terrazza dietro il parapetto
CQ, RQ = 22.29, 0.90                                       # quadrante


FUGA = (0.006, 0.004, 0.013)                               # mezza fuga, smusso, profondità del giunto


def X(s, a, b):
    return tuple(sorted((s * a, s * b)))


def chiusa_lontana(mat, v, f):
    """pelle chiusa per il LOD1: il verso si decide dal volume, non da una faccia sola come fa scultura.lontano."""
    from mathutils import Vector
    w = [Vector(p) for p in v]
    if sum(w[q[0]].dot(w[q[i]].cross(w[q[i + 1]])) for q in f for i in range(1, len(q) - 1)) < 0:
        f = [list(q)[::-1] for q in f]
    fuori = Vector(kit.P(0, 0, 1)) - Vector(kit.P(0, 0, 0))
    f = sorted(f, key=lambda q: -(w[q[1]] - w[q[0]]).cross(w[q[2]] - w[q[0]]).normalized().dot(fuori))
    scultura.lontano(mat, v, f, 1)


def palla_lontana(mat, x, z, d, r):
    v = [kit.P(x + a * r, z + b * r, d + c * r) for a, b, c in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1))]
    chiusa_lontana(mat, v, [[0, 2 + i, 2 + (i + 1) % 4] for i in range(4)] + [[1, 2 + (i + 1) % 4, 2 + i] for i in range(4)])


def gira(cx, cz, a, pts):
    """punti (di fianco, in su) riportati attorno a (cx, cz), con l'alto nella direzione a (radianti dall'orizzontale)."""
    c, s = math.cos(a), math.sin(a)
    return [(cx + u * s + v * c, cz - u * c + v * s) for u, v in pts]


def crociera(mat, x0, x1, d0, d1, zs, zt, alto, n=10):
    """volta a crociera in un pezzo solo (come quella della Cappella di San Paolo): sotto due botti incrociate, sopra piana a quota zt."""
    v, m = [], n + 1
    for j in range(m):
        for i in range(m):
            a, b = 2 * i / n - 1, 2 * j / n - 1
            v.append(kit.P(x0 + (x1 - x0) * i / n, zs + alto * max(math.sqrt(max(0, 1 - a * a)), math.sqrt(max(0, 1 - b * b))), d0 + (d1 - d0) * j / n))
    f = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(n) for i in range(n)]
    bordo = list(range(n)) + [j * m + n for j in range(n)] + [n * m + i for i in range(n, 0, -1)] + [j * m for j in range(n, 0, -1)]
    o, k = len(v), len(bordo)
    v += [(v[i][0], v[i][1], zt) for i in bordo]
    kit.add(mat, v, f + [[bordo[i], bordo[(i + 1) % k], o + (i + 1) % k, o + i] for i in range(k)] + [list(range(o, o + k))])


# ---- portico -------------------------------------------------------------------------------------------------------------
def arco_punti(xc, q, dx0, dx1, n=3):
    """punti sull'intradosso fra due distanze dall'asse (esclusi gli estremi)."""
    a0, a1 = math.acos(min(1, dx0 / R)), math.acos(min(1, dx1 / R))
    return [(xc + q * R * math.cos(a0 + (a1 - a0) * k / n), ZA + R * math.sin(a0 + (a1 - a0) * k / n)) for k in range(1, n)]


def su(dx):
    return ZA + math.sqrt(max(0.0, R * R - dx * dx))


def spalle(xc, q, fuori, tagli):
    """corsi da un arco (centro xc, lato q) fino a `fuori`; tagli[k] = giunti verticali del corso k (ascisse vere), dal più vicino all'arco."""
    for k in range(6):
        g = [t for t in tagli[k]] + [fuori]
        for a, b in zip(g, g[1:]):
            if abs(b - a) > 0.05:
                bugna(BG, rett(*sorted((a, b)), LINEE[k], LINEE[k + 1]), -0.10, 0.0, *FUGA)
        x, z0, z1 = g[0], LINEE[k], LINEE[k + 1]
        e = lambda j, i: (xc + q * GOMITI[j][i], LINEE[j] if i == 0 else su(GOMITI[j][1]))
        if k == 0:
            pts = [(x, z0), (xc + q * R, z0)] + arco_punti(xc, q, R, 1.70, 2) + [e(1, 1), e(1, 0), (x, z1)]
        elif k < 5:
            pts = [(x, z0), e(k, 0), e(k, 1)] + arco_punti(xc, q, GOMITI[k][1], GOMITI[k + 1][1]) + [e(k + 1, 1), e(k + 1, 0), (x, z1)]
        else:
            pts = [(x, z0), e(5, 0), e(5, 1)] + arco_punti(xc, q, 0.81, 0.50) + [(xc + q * 0.50, su(0.50)), (xc + q * 0.69, z1), (x, z1)]
        bugna(BG, pts, -0.10, 0.0, *FUGA)


def bugnato():
    for i, xc in enumerate(ASSI):
        x0 = -W if i == 0 else (ASSI[i - 1] + xc) / 2
        x1 = W if i == 4 else (ASSI[i + 1] + xc) / 2
        arco_muro(LI, xc, ZA, R, x0, x1, 7.86, SPESSO, -0.04, 18)
        arco_muro(FU, xc, ZA, R + 0.012, x0 + 0.004 * (i == 0), x1 - 0.004 * (i == 4), 7.86, -0.05, -0.022, 18)
        for q in LAT:                                      # conci a ventaglio e chiave
            p = [(xc + q * 0.50, su(0.50)), *arco_punti(xc, q, 0.50, 0.155, 2), (xc + q * 0.155, su(0.155)), (xc + q * 0.22, 7.85), (xc + q * 0.69, 7.85)]
            bugna(BG, p, -0.10, 0.0, *FUGA)
        bugna(BG, [(xc - 0.155, su(0.155)), (xc, ZA + R), (xc + 0.155, su(0.155)), (xc + 0.22, 7.85), (xc - 0.22, 7.85)], -0.10, 0.0, *FUGA)
    for i in range(6):                                     # sopra i piloni
        if 0 < i < 5:
            a, b, m = ASSI[i - 1], ASSI[i], (ASSI[i - 1] + ASSI[i]) / 2
            for q, xc in ((1, a), (-1, b)):
                f = -q
                spalle(xc, q, m, [[m + f * 0.43], [m], [m + f * 0.43], [m + f * 0.93], [m + f * 0.43], [m + f * 0.93]])
        else:
            s = -1 if i == 0 else 1
            t = lambda *d: [s * (10.47 + v) for v in d]
            spalle(s * 10.47, s, s * W, [t(2.21, 3.04), t(2.64), t(2.21, 3.04), t(1.70, 2.64), t(2.21, 3.04), t(1.68, 2.64)])
    for (a, b), m in zip(PIL, MEZZI):                      # piloni
        box(LI, a, b, 0.30, ZA + 0.02, SPESSO, -0.04)
        box(FU, a + 0.006, b - 0.006, 1.40, 5.00, -0.05, -0.022)
        for k in range(8):
            g = [a, m, b] if k % 2 else [a, m - 0.43, m + 0.43, b]
            for p, q in zip(g, g[1:]):
                bugna(BP if k < 5 else BG, rett(p, q, CORSI[k], CORSI[k + 1]), -0.10, 0.0, *FUGA)
        pl = [(a, SPESSO), (a, 0.0), (b, 0.0), (b, SPESSO)]
        if a == -W:
            pl[0] = (a, -2.6)
        if b == W:
            pl[3] = (b, -2.6)
        corsa(CO, pl, [(0.0, 4.94), (0.0, 5.12), (0.022, 5.135), (0.022, 5.24), (0.035, 5.25), (0.045, 5.31), (0.085, 5.36), (0.105, 5.375), (0.105, 5.465), (0.0, 5.505)], -0.12)
        corsa(ZO, pl, [(0.245, 0.20), (0.245, 1.10), (0.21, 1.115), (0.21, 1.15), (0.19, 1.17), (0.12, 1.25), (0.055, 1.35), (0.04, 1.38), (0.04, 1.43), (0.0, 1.452)], -0.12)


def scala(sol):
    box(GR, -W - 0.08, W + 0.08, -0.5, 0.51, -1.9, 0.55)
    box(GR, -W - 0.45, W + 0.45, -0.5, 0.26, -1.9, 0.95)
    for a, b in zip(PIL, PIL[1:]):                         # soglia fra un pilone e l'altro
        box(GR, a[1] - 0.02, b[0] + 0.02, 0.40, SOGLIA, -0.36, 0.12)
    box(PO, -12.3, 12.3, 0.30, SOGLIA - 0.004, FONDO - 0.1, -0.30)


def porta(c, w, z1, d, mat=IF, ante=2, vetri=True, luce=0.42):
    """porta a due ante col sopraluce, dentro un vano profondo."""
    box(BU, c - w, c + w, SOGLIA, z1, d - 0.10, d - 0.06)
    zt = z1 - luce
    for a, b, p, q in ((c - w, c + w, z1 - 0.09, z1), (c - w, c + w, zt - 0.05, zt + 0.05), (c - w, c - w + 0.09, SOGLIA, z1), (c + w - 0.09, c + w, SOGLIA, z1)):
        box(mat, a, b, p, q, d - 0.08, d)
    if vetri:
        box(VT, c - w + 0.05, c + w - 0.05, zt, z1 - 0.05, d - 0.07, d - 0.04)
    for k in range(ante):
        a = c - w + 0.09 + (2 * w - 0.18) * k / ante
        b = a + (2 * w - 0.18) / ante
        box(mat, a + 0.008, b - 0.008, SOGLIA, zt - 0.05, d - 0.07, d - 0.02)
        if vetri:
            box(VT, a + 0.09, b - 0.09, SOGLIA + 0.45, zt - 0.16, d - 0.04, d - 0.012)
        else:
            for p, q in ((SOGLIA + 0.12, 1.55), (1.68, zt - 0.17)):
                box(mat, a + 0.10, b - 0.10, p, q, d - 0.04, d + 0.004)
    box(BR, c - 0.05, c - 0.03, 1.75, 1.95, d - 0.02, d + 0.04)


def dentro():
    """parete di fondo con le porte, volte a crociera, globi appesi, lapide, androne."""
    arcata = [(R * math.cos(math.pi * k / 18), ZA + 0.03 + R * math.sin(math.pi * k / 18)) for k in range(19)]
    porte = ((-10.50, 0.655, 3.92, True), (-5.25, 0.67, 3.95, False))
    fori = [([(-R, SOGLIA), (R, SOGLIA)] + arcata, None)] + [(rett(c - w, c + w, SOGLIA + 0.02, z), FONDO - 0.32) for c, w, z, _ in porte]
    fori[0] = ([(R, SOGLIA + 0.001)] + arcata + [(-R, SOGLIA + 0.001)], None)
    solido(IN, rett(-12.4, 12.4, 0.5, 7.9), fori, FONDO - 0.5, FONDO)
    for c, w, z, vetri in porte:
        porta(c, w, z, FONDO - 0.20, IF, vetri=vetri)
        box(GR, c - w - 0.08, c + w + 0.08, SOGLIA, SOGLIA + 0.035, FONDO - 0.3, FONDO + 0.04)
    for s in LAT:                                          # testate chiuse
        box(IN, *X(s, 12.21, 12.6), 0.5, 7.9, FONDO, SPESSO + 0.02)
    rng = [-12.21] + [(ASSI[k] + ASSI[k + 1]) / 2 for k in range(4)] + [12.21]
    for k, x in enumerate(rng):                            # pilastrini sotto le vele, con la loro imposta
        a, b = (x, x + 0.36) if k == 0 else (x - 0.36, x) if k == 5 else (x - 0.36, x + 0.36)
        box(IN, a, b, 0.6, 5.45, FONDO - 0.05, FONDO + 0.07)
        for z0, z1, e in ((5.33, 5.40, 0.03), (5.40, 5.50, 0.08), (5.50, 5.56, 0.05)):
            box(CO, a - e * (k > 0), b + e * (k < 5), z0, z1, FONDO - 0.05, FONDO + 0.07 + e)
    for a, b in ((-12.21, -11.2), (-9.80, -5.95), (-4.55, -R), (R, 12.21)):   # zoccolo della parete
        box(IN, a, b, 0.6, 1.58, FONDO - 0.05, FONDO + 0.03)
    for x0, x1 in zip(rng, rng[1:]):
        crociera(VO, x0, x1, FONDO, SPESSO, 5.52, 8.0, 1.80, 10)
    for xc in ASSI:
        tube(NE, (xc, 7.32, -4.7), (xc, 4.76, -4.7), 0.014, seg=5)
        for z in (5.95, 6.25):
            box(NE, xc - 0.045, xc + 0.045, z, z + 0.018, -4.71, -4.69)
        lathe(NE, xc, -4.7, 4.70, [(0.0, 0.10), (0.04, 0.09), (0.08, 0.02)], seg=8)
        ball(GL, xc, 4.60, -4.7, 0.165, 10)
        palla_lontana(GL, xc, 4.60, -4.7, 0.19)
    # lapide di marmo e bacheca
    box(LP, 4.22, 5.98, 3.12, 4.42, FONDO, FONDO + 0.05)
    for k in range(10):
        e = 0.62 if k in (0, 9) else 0.10 + 0.05 * (k % 3)
        box(NE, 4.22 + 0.05 + e, 5.98 - 0.05 - e, 4.20 - 0.105 * k, 4.225 - 0.105 * k, FONDO + 0.04, FONDO + 0.053)
    rnd = random.Random(9)                                 # bacheca dell'albo pretorio sulla testata a sud
    dentro_ = lambda u, z, e: kit.P(12.21 - e, z, -4.25 + u)
    def lastra_(mat, u0, u1, z0, z1, e0, e1):
        v = [dentro_(u, z, e) for e in (e0, e1) for z in (z0, z1) for u in (u0, u1)]
        kit.add(mat, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    lastra_(IF, -1.65, 1.65, 2.10, 3.75, 0.0, 0.10)
    for u0, u1 in ((-1.58, -0.54), (-0.50, 0.50), (0.54, 1.58)):
        lastra_(VT, u0, u1, 2.17, 3.68, 0.05, 0.105)
        for r_ in range(3):
            for c_ in range(3):
                if rnd.random() < 0.75:
                    u, z = u0 + 0.10 + c_ * 0.31, 2.25 + r_ * 0.46
                    lastra_(LP, u, u + 0.21, z, z + 0.30, 0.09, 0.11)
    # androne: pareti, volta a botte, archi trasversi, porta rossiccia a destra, cancello in fondo
    a1 = -13.6
    for s in LAT:
        box(IN, *X(s, R, R + 0.3), 0.5, ZA + 0.1, a1, FONDO - 0.4)
        box(CO, *X(s, R - 0.05, R + 0.1), 5.36, 5.50, a1, FONDO - 0.5)
    n = 12
    v = [(R * math.cos(math.pi * k / n), ZA + 0.03 + R * math.sin(math.pi * k / n)) for k in range(n + 1)]
    prism(VO, v + [(-R - 0.2, ZA), (-R - 0.2, 7.9), (R + 0.2, 7.9), (R + 0.2, ZA)], a1, FONDO - 0.45)
    for d in (-9.55, -12.4):                               # archi trasversi
        r = R - 0.16
        for s in LAT:
            box(IN, *X(s, r, R + 0.05), 0.6, ZA + 0.03, d - 0.45, d)
        scultura.arco(IN, 0.0, ZA + 0.03, R + 0.05, R + 0.05, 0.21, d - 0.45, d, 14)
    box(PO, -R - 0.05, R + 0.05, 0.30, SOGLIA - 0.004, a1 - 0.2, FONDO)
    box(LG, R - 0.05, R + 0.02, SOGLIA, 3.45, -9.50, -8.30)
    for a, b in ((-9.42, -8.94), (-8.86, -8.38)):
        for p, q in ((0.95, 1.75), (1.90, 3.30)):
            box(LG, R - 0.075, R, p, q, a + 0.06, b - 0.06)
    d = a1 + 0.05
    box(BU, -R, R, SOGLIA, 7.3, a1 - 0.1, a1)
    for x in (-1.70, -0.86, -0.04, 0.82, 1.62):
        box(IF, x, x + 0.08, SOGLIA, 5.5, d, d + 0.07)
    for z in (0.80, 1.75, 3.60, 5.42):
        box(IF, -R, R, z, z + 0.08, d, d + 0.06)
    box(VT, -R, R, 3.68, 5.42, d - 0.03, d + 0.02)


ALA = [(0.03, -0.02), (0.09, 0.09), (0.20, 0.175), (0.31, 0.185), (0.42, 0.13), (0.52, 0.035), (0.44, 0.045), (0.405, -0.045), (0.335, -0.03), (0.30, -0.125), (0.225, -0.10), (0.185, -0.205), (0.12, -0.17), (0.06, -0.27), (0.03, -0.22)]


def drago():
    """drago di ferro battuto: testa crestata china in avanti, petto, cosce e zampe artigliate; origine sul muro, all'altezza delle ali."""
    q = [("c", (0, -0.42, 0.09), (0, -0.08, 0.16), 0.072, 0.095), ("c", (0, -0.08, 0.16), (0, 0.06, 0.24), 0.090, 0.060), ("c", (0, 0.06, 0.24), (0, 0.15, 0.31), 0.058, 0.046),
         ("u", (0, 0.18, 0.345), (0.058, 0.056, 0.075)), ("c", (0, 0.17, 0.39), (0, 0.09, 0.455), 0.036, 0.012), ("c", (0, 0.125, 0.37), (0, 0.06, 0.42), 0.024, 0.011)]
    q += [("c", (0.0, 0.215 - 0.055 * k, 0.31 - 0.045 * k), (0.0, 0.275 - 0.06 * k, 0.24 - 0.045 * k), 0.018, 0.007) for k in range(5)]        # cresta
    for s in LAT:
        q += [("c", (s * 0.035, 0.21, 0.32), (s * 0.085, 0.275, 0.27), 0.016, 0.007), ("u", (s * 0.05, -0.44, 0.12), (0.055, 0.14, 0.075), s * 0.12),
              ("c", (s * 0.055, -0.56, 0.13), (s * 0.04, -0.74, 0.06), 0.040, 0.023), ("c", (s * 0.04, -0.74, 0.06), (s * 0.07, -0.90, 0.11), 0.023, 0.019), ("c", (s * 0.05, -0.02, 0.13), (s * 0.12, 0.10, 0.10), 0.035, 0.022)]
        q += [("c", (s * 0.07, -0.90, 0.11), (s * (0.07 + 0.045 * k), -0.935, 0.175), 0.017, 0.009) for k in (-1, 0, 1)]
    q += [("c", (0, -0.45, 0.07), (0.02, -0.72, 0.03), 0.040, 0.025), ("c", (0.02, -0.72, 0.03), (-0.03, -0.92, 0.05), 0.025, 0.011)]     # coda
    return scultura.scolpisci("mgm_drago", q, 0.0115, 1000, 1)


def ala(m, z, s):
    """ala di pipistrello: membrana sottile a festoni, un po' curva, con le stecche in rilievo."""
    fondo = lambda x, h: 0.085 + 0.10 * math.sin(min(1.0, x / 0.52) * 2.6) + 0.05 * h
    n, v = len(ALA), []
    for e in (0.0, 0.016):
        v += [kit.P(m + s * x, z + h, fondo(x, h) + e) for x, h in ALA]
    kit.add(DR, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    for x, h in ((0.52, 0.035), (0.405, -0.045), (0.30, -0.125), (0.185, -0.205), (0.06, -0.27)):
        tube(DR, (m + s * 0.17, z + 0.155, fondo(0.17, 0.155) + 0.02), (m + s * x, z + h, fondo(x, h) + 0.016), 0.012, 0.006, seg=4)
    scultura.lontano(DR, [kit.P(m + s * x, z + h, fondo(x, h)) for x, h in ALA[:6] + ALA[7::2]], [list(range(6 + len(ALA[7::2])))], 1)


def draghi():
    D = drago()
    L = scultura.leggera("mgm_drago", 200)
    z = 4.47
    for m in MEZZI:
        posa(DR, D, m, z, 0.0)
        for s in LAT:
            ala(m, z, s)
        v, f = L
        chiusa_lontana(DR, [kit.P(m + a, z + h, e) for a, h, e in v], f)
        tube(DR, (m, z + 0.08, 0.44), (m, 3.84, 0.44), 0.007, seg=4)
        lathe(DR, m, 0.44, 3.78, [(0.0, 0.085), (0.03, 0.07), (0.07, 0.02)], seg=8)
        ball(GL, m, 3.66, 0.44, 0.16, 10)
        palla_lontana(GL, m, 3.66, 0.44, 0.185)
        box(DR, m - 0.16, m + 0.16, 3.515, 3.54, 0.0, 0.20)


# ---- balcone e piano nobile ----------------------------------------------------------------------------------------------
def ricamo(x0, x1, z, d, r=0.052, passo=0.148):
    """fila di anelli fra due correnti: rombi vuoti piatti, a due facce."""
    n = max(1, round((x1 - x0) / passo))
    for k in range(n):
        c = x0 + (x1 - x0) * (k + 0.5) / n
        v = [kit.P(c + q * a, z + q * b, d) for q in (r, r - 0.017) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        f = [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]
        kit.add(RA, v + v, f + [[8 + j for j in q[::-1]] for q in f])


def tratto_ringhiera(w):
    """ringhiera su una faccia larga 2w: correnti, anelli in alto e in basso, bacchette."""
    for z, h in ((9.36, 0.022), (9.215, 0.012), (8.55, 0.012), (8.415, 0.012)):
        box(RI, -w, w, z - h, z + h, -0.014, 0.014)
    lontana(RI, rett(-w, w, 9.20, 9.38), 0, 0.0, False)
    lontana(RI, rett(-w, w, 8.41, 8.55), 0, 0.0, False)
    for z in (9.285, 8.482):
        ricamo(-w, w, z, 0.0)
    n = max(1, round(2 * w / 0.125))
    for k in range(n + 1):
        x, grosso = -w + 2 * w * k / n, k % 24 == 0 or k == n
        r, za, zb = (0.017, ZP - 0.02, 9.36) if grosso else (0.0075, 8.55, 9.215)
        v = [kit.P(x + r * a, z, r * b) for z in (za, zb) for a, b in ((0, 1.2), (1.0, -0.6), (-1.0, -0.6))]
        kit.add(RI, v, [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])
        if k % 2 == 0:
            lontana(RI, rett(x - 0.012, x + 0.012, 8.5, 9.25), 0, 0.0, False)


def balcone():
    pl = [(-W, -2.35), (-W, 0.0), (W, 0.0), (W, -2.35)]
    corsa(CO, pl, [(0.0, 7.835), (0.045, 7.85), (0.045, 7.90), (0.085, 7.93), (0.085, 8.05), (0.12, 8.06), (0.17, 8.10), (0.24, 8.135), (0.34, 8.15), (0.34, 8.185), (0.46, 8.20), (0.485, 8.24), (BALC, 8.27), (BALC, ZP)], -0.5)
    box(GR, -W, W, ZP - 0.05, ZP + 0.004, -0.4, 0.0)
    q = 0.50
    giro = [(-W - q, -2.30), (-W - q, q), (W + q, q), (W + q, -2.30)]
    for a, b in zip(giro, giro[1:]):
        with faccia(a, b) as w:
            tratto_ringhiera(w)
    for s in LAT:                                          # il parapetto si chiude contro il fianco
        x0, x1 = X(s, W, W + q)
        with faccia((x0, -2.30), (x1, -2.30)) as w:
            tratto_ringhiera(w)


def mensola(x, z0, z1, w=0.16):
    """mensolina a doppia voluta sotto la cornice della finestra."""
    prof = [(MP, z1), (0.13, z1), (0.13, z1 - 0.10), (0.085, z1 - 0.20), (0.05, z1 - 0.40), (0.045, z0 + 0.36), (0.075, z0 + 0.30), (0.075, z0 + 0.20), (0.03, z0 + 0.13), (0.03, z0 + 0.05), (-0.02, z0), (MP, z0)]
    wedge(LE, x - w / 2, x + w / 2, prof)
    for z, d, r in ((z1 - 0.10, 0.06, 0.075), (z0 + 0.25, 0.02, 0.055)):
        wedge(LE, x - w / 2 - 0.012, x + w / 2 + 0.012, [(d + r * math.cos(math.pi * k / 4), z + r * math.sin(math.pi * k / 4)) for k in range(8)])
    lontana(LE, rett(x - w / 2, x + w / 2, z0, z1), MP, 0.07)


def finestra(c):
    w, zt = 0.70, 12.18
    # mostra a due fasce, fregio, cornice
    for s in LAT:
        box(LE, *X(1, c + s * w, c + s * 0.97) if s > 0 else (c - 0.97, c - w), ZP, 12.33, MP - 0.1, MP + 0.10)
        box(LE, *((c + 0.88, c + 0.97) if s > 0 else (c - 0.97, c - 0.88)), ZP, 12.33, MP - 0.1, MP + 0.135)
        mensola(c + s * 0.93, 11.83, 12.67)
    box(LE, c - 0.97, c + 0.97, zt, 12.33, MP - 0.1, MP + 0.10)
    box(LE, c - 0.97, c + 0.97, 12.25, 12.33, MP - 0.1, MP + 0.135)
    box(LE, c - 0.86, c + 0.86, 12.33, 12.67, MP - 0.1, MP + 0.07)
    for k in range(17):                                    # baccellature del fregio
        x = c - 0.78 + 1.56 * (k + 0.5) / 17
        box(LE, x - 0.026, x + 0.026, 12.50, 12.61, MP, MP + 0.088)
    corsa(CO, [(c - 1.02, MP), (c - 1.02, -0.03), (c + 1.02, -0.03), (c + 1.02, MP)],
          [(0.0, 12.66), (0.05, 12.67), (0.07, 12.72), (0.17, 12.735), (0.17, 12.80), (0.20, 12.82), (0.235, 12.88), (0.25, 12.93), (0.0, 12.97)], -0.2)
    # infisso scuro
    d = MP - 0.17
    box(BU, c - w, c + w, ZP, zt, MP - 0.50, MP - 0.44)
    for a, b, p, q in ((c - w, c + w, zt - 0.10, zt), (c - w, c + w, 11.26, 11.46), (c - w, c - w + 0.11, ZP, zt), (c + w - 0.11, c + w, ZP, zt), (c - 0.07, c + 0.07, ZP, 11.26)):
        box(IF, a, b, p, q, d - 0.08, d)
    box(IF, c - w, c + w, ZP, 9.05, d - 0.07, d - 0.015)
    box(VT, c - w + 0.05, c + w - 0.05, 9.0, zt - 0.05, d - 0.07, d - 0.045)


def capitello(c):
    """capitello ionico di lesena: abaco, due volute, ovoli fra l'una e l'altra."""
    d = LS
    box(LE, c - 0.39, c + 0.39, 14.40, 14.62, MP, d + 0.012)
    box(LE, c - 0.40, c + 0.40, 14.44, 14.475, MP, d + 0.04)
    box(LE, c - 0.45, c + 0.45, 14.62, 14.86, MP, d + 0.06)
    for k in range(5):
        x = c - 0.24 + 0.12 * k
        disc(LE, x, 14.73, 0.052, d + 0.05, d + 0.11, 8)
    prism(LE, [(c - 0.60, 14.97), (c - 0.60, 14.93), (c - 0.46, 14.885), (c, 14.86), (c + 0.46, 14.885), (c + 0.60, 14.93), (c + 0.60, 14.97)], MP, d + 0.14)
    ball(LE, c, 14.93, d + 0.13, 0.055, 7)
    for s in LAT:
        x = c + s * 0.445
        disc(LE, x, 14.71, 0.175, MP + 0.02, d + 0.10, 16)
        chiocciola(LE, x, 14.71, 0.178, d + 0.08, d + 0.135, s, 1.8, 0.26)
        ball(LE, x, 14.71, d + 0.115, 0.035, 6)
        lontana(LE, [(x + 0.17 * math.cos(math.pi * k / 4), 14.71 + 0.17 * math.sin(math.pi * k / 4)) for k in range(8)], MP, d + 0.12)
    lontana(LE, rett(c - 0.60, c + 0.60, 14.86, 14.97), MP, d + 0.14)


def piano_nobile():
    fori = [(rett(c - 0.70, c + 0.70, ZP + 0.01, 12.18), MP - 0.45) for c in FIN]
    solido(MU, rett(-W + 0.10, W - 0.10, ZP - 0.1, 15.0), fori, MP - 0.6, MP)
    for s in LAT:                                          # lesene d'angolo
        box(MU, *X(s, 12.79, W), ZP - 0.1, 14.98, -1.2, LS)
    for c in LESENE:
        box(LE, c - 0.39, c + 0.39, ZP, 14.62, MP - 0.1, LS)
        box(LE, c - 0.46, c + 0.46, ZP, 8.74, MP - 0.1, LS + 0.07)
        wedge(LE, c - 0.43, c + 0.43, [(MP, 8.70), (LS + 0.06, 8.74), (LS + 0.05, 8.82), (LS + 0.01, 8.86), (MP, 8.88)])
        capitello(c)
    for c in FIN:
        finestra(c)


def stemma():
    """stemma di bronzo: tre anelli intrecciati nello scudo, due rami, la corona turrita staccata sopra; dietro la lastra murata."""
    d = MP + 0.02
    prism(LE, [(-0.55, 15.0), (-0.55, 13.72), (-0.36, 13.44), (0.36, 13.44), (0.55, 13.72), (0.55, 15.0)], MP - 0.05, d)
    prism(BR, [(-0.215, 14.24), (-0.215, 13.92), (-0.17, 13.83), (0.0, 13.78), (0.17, 13.83), (0.215, 13.92), (0.215, 14.24)], d, d + 0.07)
    for x, z in ((-0.075, 13.985), (0.075, 13.985), (0.0, 14.085)):
        scultura.tornito(BR, x, z, [(0.052, d + 0.06), (0.052, d + 0.095), (0.080, d + 0.095), (0.080, d + 0.06)], 14)
    # corona
    prism(BR, [(-0.15, 14.62), (-0.13, 14.46), (0.13, 14.46), (0.15, 14.62)], d, d + 0.12)
    for k in range(5):
        x = -0.135 + 0.0675 * k
        box(BR, x - 0.024, x + 0.024, 14.60, 14.71, d + 0.01, d + 0.12)
    # rami di quercia e d'alloro
    rnd = random.Random(5)
    for s in LAT:
        gambo = [(s * -0.20, 13.60), (s * 0.04, 13.72), (s * 0.27, 13.84), (s * 0.37, 14.05), (s * 0.35, 14.30)]
        for (xa, za), (xb, zb) in zip(gambo, gambo[1:]):
            tube(BR, (xa, za, d + 0.04), (xb, zb, d + 0.04), 0.016, seg=5)
        for k in range(11):
            t = 0.35 + 0.65 * k / 10
            i = min(3, int(t * 4))
            u = t * 4 - i
            x, z = gambo[i][0] + (gambo[i + 1][0] - gambo[i][0]) * u, gambo[i][1] + (gambo[i + 1][1] - gambo[i][1]) * u
            a = math.atan2(gambo[i + 1][1] - gambo[i][1], gambo[i + 1][0] - gambo[i][0]) + (0.75 if k % 2 else -0.75)
            l = 0.115 + rnd.uniform(-0.02, 0.02)
            p = [(0, 0), (0.035, 0.5 * l), (0, l), (-0.035, 0.5 * l)]
            c, e = math.cos(a), math.sin(a)
            prism(BR, [(x + v * c - u2 * e, z + v * e + u2 * c) for u2, v in p], d + 0.03, d + 0.055 + 0.01 * (k % 2))
    lontana(BR, [(-0.42, 14.2), (-0.3, 13.8), (0.0, 13.7), (0.3, 13.8), (0.42, 14.2)], d, d + 0.06)
    lontana(BR, [(-0.15, 14.71), (-0.13, 14.46), (0.13, 14.46), (0.15, 14.71)], d, d + 0.10)


def trabeazione():
    pl = [(-W, -1.0), (-W, -0.10), (W, -0.10), (W, -1.0)]
    corsa(LE, pl, [(0.02, 14.965), (0.02, 15.10), (0.04, 15.105), (0.04, 15.28), (0.06, 15.285), (0.06, 15.44), (0.10, 15.47), (0.10, 15.51), (0.03, 15.52)], -0.5)
    corsa(FR, pl, [(0.025, 15.50), (0.025, 16.12)], -0.5)
    corsa(CO, pl, [(0.03, 16.09), (0.06, 16.13), (0.075, 16.17), (0.075, 16.38), (0.18, 16.385), (0.20, 16.42), (0.26, 16.45), (0.42, 16.455), (0.42, 16.56)], -0.5)
    corsa(SP, pl, [(0.42, 16.555), (0.44, 16.565), (0.47, 16.66), (0.54, 16.74), (0.56, 16.755), (0.56, 16.79), (-0.1, 16.86)], -0.5)
    n = 214
    for k in range(n):
        x = -W - 0.10 + (2 * W + 0.20) * (k + 0.5) / n
        box(CO, x - 0.038, x + 0.038, 16.19, 16.37, -0.05, 0.075)
    for s in LAT:
        with faccia((s * W, -1.0), (s * W, -0.02)) if s < 0 else faccia((W, -0.02), (W, -1.0)) as w:
            for k in range(7):
                x = -w + 2 * w * (k + 0.5) / 7
                box(CO, x - 0.038, x + 0.038, 16.19, 16.37, -0.02, 0.175)


def attico():
    d0, d1 = -0.72, -0.30
    for s in LAT:
        box(AT, *X(s, 8.2, W), 16.6, 18.28, d0, d1)
        box(SP, *X(s, 8.2, W + 0.02), 18.28, 18.35, d0 - 0.03, d1 + 0.03)
    box(AT, -8.28, 8.28, 16.6, 19.74, d0 - 0.10, d1 + 0.02)
    corsa(AT, [(-8.28, d0 - 0.1), (-8.28, d1 + 0.02), (8.28, d1 + 0.02), (8.28, d0 - 0.1)], [(0.0, 19.70), (0.04, 19.73), (0.04, 19.78), (0.08, 19.83), (0.17, 19.93), (0.20, 19.96), (0.20, 20.06)], -0.4)
    corsa(SP, [(-8.28, d0 - 0.1), (-8.28, d1 + 0.02), (8.28, d1 + 0.02), (8.28, d0 - 0.1)], [(0.20, 20.055), (0.20, 20.11), (0.0, 20.16)], -0.5)
    box(SP, -8.3, 8.3, 20.0, 20.15, d0 - 0.12, d1 - 0.05)


# ---- orologio ------------------------------------------------------------------------------------------------------------
ROMANI = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")


def numero(testo, cx, cz, a, d, h=0.17):
    """cifra romana a trattini, col piede verso il centro del quadrante (il IIII è quello degli orologi)."""
    larghi = {"I": 0.036, "V": 0.092, "X": 0.092}
    tot = sum(larghi[c] for c in testo)
    k = min(1.0, 0.205 / tot)
    x = -tot * k / 2
    for c in testo:
        w = larghi[c] * k
        if c == "I":
            tratti = [((x + w / 2, 0), (x + w / 2, h), 0.0105)]
        elif c == "V":
            tratti = [((x + w * 0.12, h), (x + w / 2, 0), 0.0115), ((x + w * 0.88, h), (x + w / 2, 0), 0.006)]
        else:
            tratti = [((x + w * 0.10, h), (x + w * 0.90, 0), 0.0115), ((x + w * 0.90, h), (x + w * 0.10, 0), 0.006)]
        for (xa, za), (xb, zb), t in tratti:
            prism(NE, gira(cx, cz, a, [(xa - t, za), (xa + t, za), (xb + t, zb), (xb - t, zb)]), d - 0.01, d + 0.008)
        x += w


def orologio(sol):
    d1, d0 = -0.30, -2.60
    blocco = [(2.33, 20.10), (2.33, 21.08), (2.12, 21.10), (2.12, 21.70), (1.64, 22.19), (1.62, 22.92), (0.80, 23.36)]
    prism(OR, [(-2.33, 20.10), (2.33, 20.10), (2.33, 21.08), (-2.33, 21.08)], d0, d1)
    prism(OR, [(x, z - 0.02 * (z < 21.2)) for x, z in blocco[2:]] + [(-x, z - 0.02 * (z < 21.2)) for x, z in blocco[2:][::-1]], d0 + 0.35, d1 - 0.12)
    box(OR, -2.33, 2.33, 15.3, 20.2, d0, d0 + 0.5)         # la spalla dietro l'attico
    for s in LAT:
        box(OR, *X(s, 1.85, 2.33), 15.3, 20.2, d0 + 0.4, -0.6)
        box(BU, *X(s, 2.10, 2.135), 21.35, 21.75, -1.75, -1.30)       # finestrella sul fianco
    cx = -0.02
    tornito(OR, cx, CQ, [(0.93, -0.45), (0.93, -0.18), (0.98, -0.12), (1.04, -0.08), (1.10, -0.02), (1.16, -0.02), (1.17, -0.06), (1.20, -0.08), (1.23, -0.14), (1.23, -0.45)], 44)
    disc(QU, cx, CQ, 0.94, -0.45, -0.20, 36)
    tornito(NE, cx, CQ, [(0.885, -0.22), (0.885, -0.155), (0.945, -0.155), (0.945, -0.22)], 44)
    d = -0.20
    for k in range(12):
        a = math.pi / 2 - 2 * math.pi * k / 12
        numero(ROMANI[k], cx + 0.60 * math.cos(a), CQ + 0.60 * math.sin(a), a, d)
        disc(NE, cx + 0.835 * math.cos(a), CQ + 0.835 * math.sin(a), 0.020, d - 0.01, d + 0.008, 6)
    ora, minuti = math.pi / 2 - 2 * math.pi * (1.25 / 12), 0.0           # l'una e un quarto, come nella foto
    prism(NE, gira(cx, CQ, ora, [(-0.030, -0.16), (0.030, -0.16), (0.022, 0.40), (0.05, 0.42), (0.0, 0.52), (-0.05, 0.42), (-0.022, 0.40)]), d + 0.012, d + 0.022)
    prism(NE, gira(cx, CQ, minuti, [(-0.035, -0.18), (0.035, -0.18), (0.020, 0.55), (0.038, 0.56), (0.030, 0.80), (-0.030, 0.80), (-0.038, 0.56), (-0.020, 0.55)]), d + 0.026, d + 0.036)
    disc(NE, cx, CQ, 0.05, d, d + 0.045, 10)
    # campane di ghisa e bronzo una sull'altra, castello di ferro, banderuola
    dc = -1.45
    campana = lambda z, r, h: lathe(BR, -0.02, dc, z, [(0.0, r), (0.03 * h, r), (0.12 * h, r * 0.90), (0.35 * h, r * 0.68), (0.70 * h, r * 0.58), (0.90 * h, r * 0.53), (0.97 * h, r * 0.40), (h, r * 0.12)], seg=18)
    campana(24.42, 0.41, 0.86)
    campana(25.44, 0.345, 0.72)
    for z, r in ((24.42, 0.36), (25.44, 0.30)):
        lathe(BU, -0.02, dc, z - 0.004, [(0.0, r), (0.002, r)], seg=14)
    tube(BR, (-0.02, 23.2, dc), (-0.02, 27.0, dc), 0.030, seg=6)
    for a, b in ((-0.27, -0.24), (0.27, -0.24), (-0.27, 0.24), (0.27, 0.24)):
        tube(DR, (-0.02 + a, 23.2, dc + b), (-0.02 + a * 0.35, 24.55, dc + b * 0.35), 0.024, seg=5)
    for z, k in ((23.75, 0.75), (24.15, 0.5)):
        for a, b in (((-0.27, -0.24), (0.27, -0.24)), ((0.27, -0.24), (0.27, 0.24)), ((0.27, 0.24), (-0.27, 0.24)), ((-0.27, 0.24), (-0.27, -0.24))):
            tube(DR, (-0.02 + a[0] * k, z, dc + a[1] * k), (-0.02 + b[0] * k, z, dc + b[1] * k), 0.014, seg=4)
    tube(DR, (0.10, 23.3, dc + 0.30), (0.02, 24.4, dc + 0.20), 0.018, seg=4)       # martello
    for z0, z1, x in ((23.2, 24.95, -0.52), (23.2, 25.95, -0.46)):
        tube(DR, (x, z0, dc - 0.2), (x, z1, dc - 0.2), 0.022, seg=4)
        tube(DR, (x, z1, dc - 0.2), (-0.1, z1, dc), 0.018, seg=4)
    lathe(BR, -0.02, dc, 26.14, [(0.0, 0.10), (0.05, 0.06), (0.10, 0.03)], seg=8)
    ball(BR, -0.02, 26.74, dc, 0.095, 8)
    prism(GI, [(-0.06, 27.17), (-0.06, 26.92), (-0.28, 26.84), (-0.40, 26.90), (-0.40, 27.14), (-0.22, 27.13)], dc - 0.008, dc + 0.008)
    tube(DR, (-0.10, 27.06, dc), (0.16, 27.06, dc), 0.012, seg=4)
    prism(DR, [(0.14, 27.12), (0.14, 27.00), (0.24, 27.06)], dc - 0.01, dc + 0.01)
    tube(DR, (-0.02, 26.9, dc), (-0.02, 27.46, dc), 0.016, 0.006, seg=5)
    for s in LAT:                                          # ringhierina di servizio sul blocco
        tube(DR, (s * 0.72, 23.3, -2.1), (s * 0.72, 23.9, -2.1), 0.016, seg=4)
    tube(DR, (-0.72, 23.9, -2.1), (0.72, 23.9, -2.1), 0.016, seg=4)
    tempo()
    putto()


def tempo():
    """il Tempo: vecchio alato e barbuto, di tre quarti, le braccia tese a girare la mostra dell'orologio, il manto che scende dietro."""
    V = lambda *q: [("c", a, b, r, s) for a, b, r, s in q]
    q = scultura.viso(0.50, 2.40, 0.20, 0.17, 0.35)
    q += [("u", (0.24, 1.86, 0.08), (0.31, 0.36, 0.225), -0.10), ("u", (0.20, 1.44, 0.09), (0.245, 0.30, 0.195), 0.05), ("u", (0.19, 1.16, 0.08), (0.265, 0.22, 0.205)), ("c", (0.34, 2.08, 0.10), (0.46, 2.26, 0.16), 0.125, 0.105),
          ("u", (0.08, 2.06, 0.16), (0.135, 0.14, 0.135)), ("u", (0.45, 2.05, 0.10), (0.13, 0.13, 0.13))]
    for l in (-1, 1):                                      # petto e costole
        q += [("u", (0.24 + l * 0.125, 1.93, 0.25), (0.125, 0.095, 0.06))]
        q += [("c", (0.23 + l * 0.03, 1.66 - 0.085 * k, 0.285 - 0.012 * k), (0.23 + l * 0.20, 1.61 - 0.085 * k, 0.17), 0.026, 0.016) for k in range(3)]
    q += V(((0.08, 2.06, 0.18), (0.46, 1.76, 0.36), 0.120, 0.092), ((0.46, 1.76, 0.36), (0.84, 1.62, 0.33), 0.094, 0.062), ((0.84, 1.62, 0.33), (0.98, 1.60, 0.30), 0.072, 0.050),       # braccio davanti, verso le dieci del quadrante
           ((0.45, 2.06, 0.08), (0.68, 2.12, 0.20), 0.108, 0.086), ((0.68, 2.12, 0.20), (0.94, 2.40, 0.17), 0.086, 0.060), ((0.94, 2.40, 0.17), (1.03, 2.47, 0.16), 0.068, 0.052),        # quello dietro, sulla cima
           ((0.10, 1.12, 0.13), (0.05, 0.62, 0.29), 0.175, 0.115), ((0.05, 0.62, 0.29), (-0.07, 0.14, 0.15), 0.112, 0.064), ((-0.07, 0.14, 0.15), (-0.05, 0.05, 0.32), 0.070, 0.048),      # gamba avanti
           ((0.28, 1.10, 0.07), (0.37, 0.60, 0.20), 0.170, 0.110), ((0.37, 0.60, 0.20), (0.52, 0.14, 0.12), 0.106, 0.062), ((0.52, 0.14, 0.12), (0.57, 0.05, 0.28), 0.068, 0.046))
    q += [("u", (0.05, 0.64, 0.345), (0.085, 0.09, 0.07)), ("u", (0.38, 0.62, 0.26), (0.085, 0.09, 0.07)), ("u", (-0.02, 0.42, 0.18), (0.10, 0.17, 0.11)), ("u", (0.44, 0.42, 0.13), (0.095, 0.17, 0.10))]
    for x, fondo, r, e in ((-0.20, 0.04, 0.070, 0.02), (-0.10, 0.05, 0.055, 0.05), (0.02, 0.03, 0.075, 0.00), (0.15, 0.04, 0.060, 0.04), (0.25, 0.03, 0.080, 0.01), (0.40, 0.04, 0.060, 0.03), (0.53, 0.03, 0.075, 0.00), (0.66, 0.04, 0.055, 0.02)):    # manto a terra
        q += V(((0.16 + (x - 0.16) * 0.55, 1.18, e), (x, 0.52, e), r * 0.85, r), ((x, 0.52, e), (x + 0.03, fondo, e + 0.02), r, r * 0.8))
    q += V(((-0.06, 1.28, 0.17), (0.18, 1.08, 0.31), 0.062, 0.068), ((0.18, 1.08, 0.31), (0.42, 1.12, 0.22), 0.066, 0.055), ((-0.04, 1.18, 0.20), (0.20, 0.99, 0.31), 0.045, 0.050))      # fascia sui fianchi
    for k in range(9):                                     # ala raccolta e alta: penne lunghe accostate, sotto un arco grosso
        t = k / 8
        q += V(((0.10 - 0.31 * t, 2.34 - 0.20 * t * t, 0.0), (0.03 - 0.25 * t, 0.98 - 0.36 * t, -0.03 + 0.03 * (k % 2)), 0.062, 0.042))
        q += V(((0.10 - 0.33 * t, 2.36 - 0.18 * t * t, 0.06), (0.02 - 0.27 * t, 1.60 - 0.12 * t, 0.045), 0.056, 0.034))
    q += V(((0.14, 1.95, 0.03), (0.11, 2.36, 0.05), 0.100, 0.095), ((0.11, 2.36, 0.05), (-0.08, 2.42, 0.03), 0.095, 0.090), ((-0.08, 2.42, 0.03), (-0.22, 2.20, 0.02), 0.088, 0.070), ((-0.22, 2.20, 0.02), (-0.25, 1.80, 0.0), 0.070, 0.050))
    q += V(((0.47, 2.31, 0.30), (0.45, 2.07, 0.30), 0.090, 0.045), ((0.41, 2.32, 0.27), (0.38, 2.11, 0.27), 0.065, 0.035), ((0.55, 2.31, 0.29), (0.55, 2.12, 0.28), 0.060, 0.032))       # barba
    q += [("u", (0.49 + 0.145 * math.cos(a), 2.50 + 0.10 * math.sin(a), 0.14), (0.062, 0.060, 0.080)) for a in (0.1, 0.7, 1.4, 2.1, 2.8, 3.3)]
    posa(FI, scultura.scolpisci("mgm_tempo", q, 0.0185, 6500, 1), -1.80, 21.07, -0.34, 1.0)
    v, f = scultura.leggera("mgm_tempo", 900)
    chiusa_lontana(FI, [kit.P(-1.80 + a, 21.07 + h, -0.34 + e) for a, h, e in v], f)


def putto():
    """putto seduto sullo spigolo, a gambe penzoloni, che si aggrappa alla mostra."""
    V = lambda *q: [("c", a, b, r, s) for a, b, r, s in q]
    q = scultura.viso(0.08, 1.50, 0.18, 0.170, -0.35)
    q += [("u", (0.08 + 0.15 * math.cos(a), 1.58 + 0.11 * math.sin(a), 0.13), (0.070, 0.065, 0.095)) for a in (-0.2, 0.4, 1.0, 1.6, 2.2, 2.8, 3.4)]                                     # ricci
    q += [("u", (0.08, 1.08, 0.10), (0.225, 0.29, 0.185), 0.10), ("u", (0.05, 0.89, 0.19), (0.165, 0.17, 0.135)), ("u", (0.08, 0.74, 0.12), (0.25, 0.18, 0.21)), ("c", (0.08, 1.26, 0.11), (0.08, 1.38, 0.15), 0.105, 0.090),
          ("u", (-0.02, 1.17, 0.23), (0.09, 0.07, 0.05)), ("u", (0.17, 1.17, 0.22), (0.09, 0.07, 0.05))]
    q += V(((-0.08, 1.23, 0.13), (-0.32, 1.21, 0.27), 0.092, 0.074), ((-0.32, 1.21, 0.27), (-0.54, 1.42, 0.23), 0.073, 0.054), ((-0.54, 1.42, 0.23), (-0.60, 1.49, 0.21), 0.062, 0.046),
           ((0.26, 1.22, 0.08), (0.37, 0.96, 0.08), 0.090, 0.072), ((0.37, 0.96, 0.08), (0.29, 0.73, 0.20), 0.070, 0.052),
           ((-0.01, 0.73, 0.18), (-0.34, 0.68, 0.46), 0.140, 0.105), ((-0.34, 0.68, 0.46), (-0.39, 0.22, 0.38), 0.103, 0.062), ((-0.39, 0.22, 0.38), (-0.39, 0.11, 0.50), 0.066, 0.046),
           ((0.16, 0.72, 0.18), (-0.06, 0.50, 0.50), 0.145, 0.110), ((-0.06, 0.50, 0.50), (0.08, 0.10, 0.38), 0.106, 0.064), ((0.08, 0.10, 0.38), (0.06, 0.00, 0.50), 0.066, 0.046))
    for x, z1, r in ((-0.12, 0.44, 0.060), (0.00, 0.34, 0.075), (0.10, 0.16, 0.060), (0.19, -0.18, 0.075), (0.28, -0.02, 0.060), (0.36, 0.30, 0.060)):      # drappo che cade sotto e di lato
        q += V(((0.10 + (x - 0.10) * 0.8, 0.76, 0.12), (x, z1, 0.05), r, r * 0.6))
    q += V(((0.24, 0.66, 0.26), (-0.04, 0.58, 0.44), 0.055, 0.050), ((0.27, 0.58, 0.22), (0.02, 0.48, 0.42), 0.045, 0.042), ((0.30, 0.66, 0.18), (0.44, 0.54, 0.10), 0.075, 0.05))
    q += [("b", (0.08, 0.52, 0.02), (0.30, 0.24, 0.10))]
    posa(FI, scultura.scolpisci("mgm_putto", q, 0.0165, 4200, 1), 1.60, 20.58, -0.36, 1.0)
    v, f = scultura.leggera("mgm_putto", 600)
    chiusa_lontana(FI, [kit.P(1.60 + a, 20.58 + h, -0.36 + e) for a, h, e in v], f)


# ---- cose sul balcone ----------------------------------------------------------------------------------------------------
def condizionatore(x, d, w=0.46, h=0.62):
    z = ZP
    box(CL, x - w, x + w, z + 0.05, z + 0.05 + h, d - 0.16, d + 0.16)
    disc(NE, x - 0.13, z + 0.05 + h / 2, 0.245, d + 0.15, d + 0.168, 16)
    for k in range(6):
        a = math.pi * k / 6
        c, s = 0.235 * math.cos(a), 0.235 * math.sin(a)
        tube(CL, (x - 0.13 - c, z + 0.05 + h / 2 - s, d + 0.172), (x - 0.13 + c, z + 0.05 + h / 2 + s, d + 0.172), 0.005, seg=3)
    lontana(CL, rett(x - w, x + w, z + 0.05, z + 0.05 + h), d - 0.16, d + 0.155)
    for s in LAT:
        box(CL, x + s * 0.30 - 0.05, x + s * 0.30 + 0.05, z, z + 0.05, d - 0.15, d + 0.15)


def vaso(x, d, w, seme):
    rnd = random.Random(seme)
    wedge(VA, x - w, x + w, [(d - 0.09, ZP), (d + 0.09, ZP), (d + 0.12, ZP + 0.22), (d - 0.12, ZP + 0.22)])
    for k in range(int(w * 40)):                           # foglie a ciuffo, a due facce
        cx, cd, a = x + rnd.uniform(-w, w) * 0.9, d + rnd.uniform(-0.08, 0.08), rnd.uniform(0, 6.28)
        h, l = rnd.uniform(0.10, 0.26), rnd.uniform(0.05, 0.10)
        v = [kit.P(cx, ZP + 0.20, cd), kit.P(cx + l * math.cos(a), ZP + 0.20 + h * 0.7, cd + l * math.sin(a)), kit.P(cx + 1.2 * l * math.cos(a + 0.5), ZP + 0.20 + h, cd + 1.2 * l * math.sin(a + 0.5)), kit.P(cx + l * math.cos(a + 1.1), ZP + 0.20 + h * 0.6, cd + l * math.sin(a + 1.1))]
        kit.add(VE, v + [kit.P(cx, ZP + 0.24, cd)], [[0, 1, 2], [0, 2, 3], [4, 2, 1], [4, 3, 2]])


def bandiera(x, colori, giro, seme):
    """asta inclinata dalla ringhiera e telo floscio a pieghe."""
    p0, p1 = (x, 8.70, 0.48), (x + giro * 0.10, 12.20, 1.20)
    tube(NE, p0, p1, 0.017, seg=6)
    ball(GI, *p1, 0.035, 6)
    rnd, n = random.Random(seme), 7
    file = []
    for j in range(8):                                     # il telo scende dall'asta: in alto stretto, sotto a onde
        t = j / 7
        zc = 12.05 - 2.05 * t
        k = min(1.0, max(0.0, (zc - p0[1]) / (p1[1] - p0[1])))
        ax, ad = p0[0] + (p1[0] - p0[0]) * k, p0[2] + (p1[2] - p0[2]) * k
        largo = 0.10 + 0.24 * t ** 0.7
        file.append([(ax + giro * largo * i / n * 0.6, zc - 0.10 * (i / n) * (1 - t), ad + 0.055 * math.sin(i * 2.4 + seme + t) * (0.4 + t) + 0.10 * i / n * t) for i in range(n + 1)])
    per = len(colori)
    for k, c in enumerate(colori):                         # da lontano: una striscia per colore, davanti e dietro
        a, b = k * n // per, (k + 1) * n // per
        q = [file[0][a], file[0][b], file[-1][b], file[-1][a]]
        scultura.lontano(c, [kit.P(*p) for p in q] + [kit.P(p[0], p[1], p[2] - 0.01) for p in q], [[3, 2, 1, 0], [4, 5, 6, 7]], 1)
    for j in range(7):
        for i in range(n):
            c = colori[min(per - 1, i * per // n)]
            a, b, c2, d = file[j][i], file[j][i + 1], file[j + 1][i + 1], file[j + 1][i]
            e = 0.006
            v = [kit.P(q[0], q[1], q[2] + s) for s in (e, -e) for q in (a, b, c2, d)]
            kit.add(c, v, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def arredo():
    for x, d in ((-12.40, 0.0), (-3.68, 0.02), (-1.60, 0.0), (6.45, 0.0), (9.02, 0.0)):
        condizionatore(x, d)
    for k, (x, w) in enumerate(((-12.35, 0.55), (-8.80, 0.27), (-7.67, 0.30), (3.75, 0.30), (7.60, 0.27), (12.3, 0.45))):
        vaso(x, 0.27 if k else 0.34, w, k)
    bandiera(-2.72, [BL], 1, 1.0)
    bandiera(0.14, [V_, B_, R_], 1, 2.0)
    bandiera(2.60, [GI], 1, 3.5)


# ---- corpi dietro --------------------------------------------------------------------------------------------------------
def corpi():
    """dalle ortofoto e dalla Carta Tecnica: corpo sulla piazza, pozzo di luce, corpo di mezzo, ala nord, corpo alto a sud; finestre del retro stimate."""
    def parapetto(x0, x1, d0, d1, z, h=0.75, lati="nsoe", mat=RT):
        t = 0.28
        for c, (a, b, p, q) in dict(n=(x0, x0 + t, d0, d1), s=(x1 - t, x1, d0, d1), o=(x0, x1, d1 - t, d1), e=(x0, x1, d0, d0 + t)).items():
            if c in lati:
                box(mat, a, b, z - 0.1, z + h, p, q)
                box(CO, a - 0.03, b + 0.03, z + h, z + h + 0.06, p - 0.03, q + 0.03)
    # corpo sulla piazza: fianchi in conci, solaio
    for s in LAT:
        box(FN, *X(s, 12.6, W - 0.004), -0.3, 16.7, FONDO, SPESSO + 0.01)
        box(FN, *X(s, 12.6, W - 0.004), 5.52, 16.7, SPESSO, -0.35)
        box(FN, *X(s, W - 0.05, W + 0.003), 1.40, 7.86, -2.7, -0.06)      # il risvolto del pilone d'angolo è in conci come il fianco
    box(TE, -W + 0.1, W - 0.1, TERR - 0.25, TERR, -7.45, -0.6)
    box(RT, -W + 0.1, W - 0.1, 7.95, TERR - 0.2, -7.5, -7.2)
    box(RT, -W + 0.4, W - 0.4, TERR - 0.1, 16.1, -7.5, -7.25)
    box(BU, -W + 0.3, W - 0.3, 8.0, 8.2, -7.2, -0.9)
    # ala nord
    box(FN, -13.98, -13.55, -0.3, 16.05, -27.3, FONDO)
    box(RT, -13.6, -4.9, -0.3, TERR, -27.3, -13.9)
    box(TE, -13.6, -5.1, TERR - 0.05, TERR + 0.03, -27.1, -14.1)
    parapetto(-13.98, -4.88, -27.32, -13.88, TERR, lati="soe")
    # pozzo di luce: fondo a terrazza sopra il primo solaio, passaggio alto lungo la strada
    box(TE, -13.6, -6.9, 7.9, 8.6, -13.95, -7.4)
    box(RT, -13.6, -11.6, 8.5, TERR, -13.95, -7.4)
    box(TE, -13.6, -11.55, TERR - 0.02, TERR + 0.03, -13.95, -7.4)
    box(RT, -11.85, -11.6, TERR, 16.05, -13.95, -7.4)
    # corpo di mezzo, sopra l'androne
    box(RT, -6.9, -2.0, -0.3, 8.2, -13.95, -7.98)
    box(RT, -6.9, -2.0, 8.0, 17.6, -13.95, -7.45)
    box(RT, -2.05, 2.05, 7.85, 17.6, -13.95, -7.45)
    box(TE, -6.7, 1.9, 17.55, 17.63, -13.8, -7.6)
    parapetto(-6.92, 2.05, -13.97, -7.43, 17.6, 0.55)
    box(RT, -2.05, 2.05, -0.3, 7.9, -13.95, -13.65)
    # tettoia di lamiera fra le due ali
    box(RT, -4.95, 1.05, -0.3, 11.6, -25.25, -13.9)
    wedge(LM, -4.95, 1.05, [(-25.3, 11.55), (-25.3, 11.75), (-13.9, 12.75), (-13.9, 11.55)])
    for k in range(24):
        d = -25.1 + 11.1 * k / 23
        z = 11.77 + (d + 25.3) * 1.0 / 11.4
        box(LM, -4.95, 1.05, z - 0.05, z + 0.035, d - 0.05, d + 0.05)
    box(RT, -4.9, -0.7, -0.3, 9.2, -27.9, -25.2)
    box(TE, -4.95, -0.65, 9.2, 9.32, -27.95, -25.2)
    for x in (-1.7, -0.7):                                 # lucernario
        box(VT, x, x + 0.85, 12.5, 12.95, -15.9, -14.3)
        box(CL, x - 0.04, x + 0.89, 12.5, 12.90, -15.95, -14.25)
    # corpo alto a sud
    box(RT, 2.01, 12.46, -0.3, 8.2, -18.65, -7.98)
    box(RT, 2.01, 12.46, 8.0, 19.0, -18.65, -7.45)
    box(TE, 2.2, 12.3, 18.95, 19.05, -18.5, -7.6)
    parapetto(2.0, 12.47, -18.66, -7.43, 19.0, 0.5)
    box(RT, 12.4, 13.3, -0.3, 9.6, -7.6, -6.2)
    box(RT, 5.0, 8.2, 19.0, 21.2, -13.5, -10.5)            # torrino della scala
    box(TE, 4.9, 8.3, 21.2, 21.32, -13.6, -10.4)
    # finestre del retro
    def finestrina(x, z, w=0.55, h=1.7):
        box(IF, x - w, x + w, z, z + h, -0.05, 0.012)
        for a, b in ((x - w + 0.06, x - 0.03), (x + 0.03, x + w - 0.06)):
            box(VT, a, b, z + 0.06, z + h - 0.06, 0.0, 0.02)
        box(LE, x - w - 0.12, x + w + 0.12, z - 0.12, z, -0.05, 0.09)
        for a, b, p, q in ((x - w - 0.12, x - w, z, z + h), (x + w, x + w + 0.12, z, z + h), (x - w - 0.12, x + w + 0.12, z + h, z + h + 0.14)):
            box(LE, a, b, p, q, -0.05, 0.045)
    with faccia((12.46, -18.65), (2.01, -18.65)):
        for z in (6.4, 10.6, 14.8):
            for x in (-3.8, -1.3, 1.3, 3.8):
                finestrina(x, z)
    with faccia((-4.9, -27.3), (-13.98, -27.3)):
        for z in (1.6, 6.4, 11.0):
            for x in (-2.9, 0.0, 2.9):
                finestrina(x, z)
    with faccia((12.46, -7.5), (12.46, -18.65)):
        for x in (-2.6, 0.6, 3.6):
            finestrina(x, 14.8)
    with faccia((-6.9, -13.9), (-6.9, -7.4)):
        for x in (-1.4, 1.4):
            finestrina(x, 9.6)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse():
    """collisioni: scatole semplici. Il portico e l'androne restano aperti, i gradini sono una rampa."""
    for a, b in PIL:
        box(LI, a, b, -0.3, 5.6, SPESSO, 0.0)
        box(LI, a - 0.22, b + 0.22, 0.2, 1.25, SPESSO, 0.23)
    for i, xc in enumerate(ASSI):                          # rinfianchi degli archi: tre gradoni bastano
        for s in LAT:
            for u, z in ((1.42, 6.45), (0.85, 6.98)):
                box(LI, *sorted((xc + s * u, xc + s * 1.9)), 5.5 if u > 1 else z - 0.6, 7.9, SPESSO, 0.0)
        box(LI, xc - 1.0, xc + 1.0, 7.2, 7.9, SPESSO, 0.0)
    wedge(GR, -W - 0.3, W + 0.3, [(-0.05, -0.4), (1.35, -0.4), (1.35, 0.0), (0.10, SOGLIA), (-0.05, SOGLIA)])
    box(PO, -12.6, 12.6, -0.4, SOGLIA, FONDO - 0.3, 0.0)
    box(PO, -R, R, -0.4, SOGLIA, -13.7, FONDO)
    for a, b in ((-W, -R), (R, W)):
        box(IN, a, b, -0.3, 7.9, FONDO - 0.6, FONDO)
    for s in LAT:
        box(IN, *X(s, 12.21, W), -0.3, 7.9, FONDO, SPESSO)
        box(IN, *X(s, R, R + 0.4), 0.0, 7.0, -13.7, FONDO)
    box(IN, -R, R, 0.0, 7.0, -13.8, -13.5)
    box(VO, -W, W, 7.3, 8.2, FONDO, 0.0)
    box(CO, -W - BALC, W + BALC, 8.1, ZP, -2.3, BALC)
    box(RI, -W - 0.5, W + 0.5, ZP, 9.38, 0.47, 0.53)
    for s in LAT:
        box(RI, *X(s, W + 0.47, W + 0.53), ZP, 9.38, -2.3, 0.5)
        box(RI, *X(s, W, W + 0.5), ZP, 9.38, -2.33, -2.27)
    box(MU, -W, W, 8.0, TERR, FONDO, MP)
    box(CO, -W - 0.5, W + 0.5, 16.4, 16.8, -1.0, 0.45)
    for s in LAT:
        box(AT, *X(s, 8.2, W), TERR, 18.3, -0.72, -0.30)
        box(FN, *X(s, W - 0.42, W), TERR, 16.7, FONDO, -0.3)
    box(AT, -8.4, 8.4, TERR, 20.14, -0.82, -0.20)
    box(OR, -2.3, 2.3, TERR, 21.1, -2.6, -0.3)
    box(OR, -1.65, 1.65, 21.0, 23.2, -2.25, -0.1)
    lathe(BR, -0.02, -1.45, 23.2, [(0.0, 0.35), (2.9, 0.35)], seg=6)
    box(FN, -13.98, -4.9, -0.3, TERR, -27.3, -13.9)
    box(FN, -13.98, -13.55, TERR, 16.05, -27.3, FONDO)
    box(RT, -13.98, -6.9, -0.3, 8.6, -13.95, FONDO)
    box(RT, -13.98, -11.6, 8.0, TERR, -13.95, FONDO)
    box(RT, -6.9, -R - 0.3, -0.3, 17.6, -13.95, FONDO - 0.05)
    box(RT, -2.1, 2.05, 7.9, 17.6, -13.95, FONDO - 0.05)
    box(RT, -4.95, 1.05, -0.3, 12.2, -25.25, -13.8)
    box(RT, -4.9, -0.7, -0.3, 9.3, -27.9, -25.2)
    box(RT, 2.01, 12.46, -0.3, 19.0, -18.65, FONDO - 0.05)
    box(RT, 12.4, 13.3, -0.3, 9.6, -7.6, -6.2)
    box(RT, 5.0, 8.2, 19.0, 21.3, -13.5, -10.5)


def sporca(img, seme, forza, colore=(0.20, 0.19, 0.17), passo=32):
    """colature scure e chiazze di lichene che scendono dall'alto, sopra una texture già fatta: l'attico è annerito dalla pioggia."""
    n, rng = img.size[0], np.random.default_rng(seme)
    t = np.array(img.pixels[:], dtype=np.float32).reshape(n, n, 4)
    y, x = np.mgrid[0:n, 0:n] / n

    def nube(k):
        """rumore morbido che si ripete ai bordi, k macchie per lato."""
        g = rng.random((k, k))
        a, b = x * k, y * k
        i, j = a.astype(int) % k, b.astype(int) % k
        u, v = a % 1, b % 1
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (g[j, i] * (1 - u) + g[j, (i + 1) % k] * u) * (1 - v) + (g[(j + 1) % k, i] * (1 - u) + g[(j + 1) % k, (i + 1) % k] * u) * v

    m, storta = np.zeros((n, n)), nube(9) - 0.5
    for _ in range(passo):
        c, w, z0, l, f = rng.random(), rng.uniform(0.003, 0.017), rng.random(), rng.uniform(0.07, 0.34), rng.uniform(0.25, 1.0)
        dx = np.abs((x - c + 0.5 + 0.022 * storta) % 1 - 0.5)
        dz = (z0 - y) % 1.0
        m = np.maximum(m, f * np.clip(1 - dx / (w * (1.1 - 0.5 * dz / l)).clip(1e-4), 0, 1) ** 0.8 * np.clip(1 - dz / l, 0, 1) * np.clip(dz / 0.03, 0, 1))
    m = np.clip((m * (0.35 + 0.9 * nube(40)) + 0.22 * np.clip(nube(6) + 0.5 * nube(23) - 0.85, 0, 1)) * forza, 0, 0.82)[..., None]
    t[..., :3] = t[..., :3] * (1 - m) + np.array(colore) * m
    img.pixels[:] = t.ravel()
    img.save()


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    bugnato()
    scala(sol)
    dentro()
    draghi()
    balcone()
    piano_nobile()
    stemma()
    trabeazione()
    attico()
    orologio(sol)
    arredo()
    corpi()
    solo_urto(masse)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.55
    ob["lod1_fermi"] = ",".join((MU, FR, AT, CO, SP, FU, LI, ZO, GR, IN, VO, PO, FN, RT, TE, LM, IF, VT, OR, QU, GL, LG, BU, LP))
    ob["lod1_via"] = ",".join((BG, BP, RI, RA, DR, FI, VE, CL, VA))
    if not bozza:
        occhi = [kit.P(x, 2.5, d) for x, d in ((-10.5, -4.7), (-5.2, -4.7), (0.0, -4.7), (5.2, -4.7), (10.5, -4.7), (0.0, -11.0))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rum = lambda v, p=0.006, n=128: ("rumore", n, v, p)
    img = scultura.pietre_texture(FILE, 1896, {
        MU: ("conci", 512, 16, 6, 0.055, 0.93, 0.05), FR: ("conci", 256, 16, 6, 0.07, 0.90, 0.10), AT: ("conci", 512, 28, 10, 0.085, 0.86, 0.12), FN: ("conci", 256, 16, 7, 0.05, 0.91, 0.08), IN: ("conci", 256, 16, 6, 0.035, 0.95, 0.05),
        OR: ("conci", 256, 13, 6, 0.06, 0.88, 0.14), LE: rum(0.035, 0.0), CO: rum(0.06, 0.004), SP: rum(0.22, 0.03), BG: rum(0.04, 0.0), BP: rum(0.075, 0.012), FU: rum(0.05, 0.0), LI: rum(0.045, 0.002), ZO: rum(0.10, 0.014),
        GR: ("conci", 128, 3, 2, 0.06, 0.86, 0.12), VO: rum(0.035, 0.0), PO: ("conci", 256, 8, 8, 0.05, 0.80, 0.06), FI: rum(0.16, 0.01), QU: rum(0.015, 0.0), NE: rum(0.05, 0.0), BR: rum(0.16, 0.0), DR: rum(0.12, 0.0),
        RI: rum(0.10, 0.0), RA: rum(0.10, 0.0), GL: rum(0.015, 0.0), IF: rum(0.05, 0.0), VT: rum(0.10, 0.0), LG: rum(0.09, 0.0), BU: rum(0.05, 0.0), RT: rum(0.05, 0.002, 256), TE: rum(0.09, 0.006, 256), LM: rum(0.05, 0.0),
        CL: rum(0.03, 0.0), VA: rum(0.08, 0.0), VE: rum(0.20, 0.0), LP: rum(0.02, 0.0), BL: rum(0.05, 0.0), V_: rum(0.04, 0.0), B_: rum(0.03, 0.0), R_: rum(0.05, 0.0), GI: rum(0.05, 0.0)})
    sporca(img[AT], 41, 1.25, (0.17, 0.16, 0.145), 95)
    sporca(img[OR], 42, 0.9, passo=30)
    sporca(img[FN], 43, 0.40, (0.36, 0.33, 0.28), 22)
    sporca(img[FR], 44, 0.25, (0.40, 0.38, 0.34), 16)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
