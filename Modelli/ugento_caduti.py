"""
Monumento ai Caduti della seconda guerra di Ugento (Piazza Immacolata): basamento di marmo fra due lapidi inclinate come un libro aperto, cippo con
un riquadro in rilievo, e in cima, su un gambo storto, un grande pannello di bronzo ondulato. Sul basamento quattro proiettili, due cannoncini e un elmetto.

    blender -b Modelli/ugento_caduti.blend --python Modelli/ugento_caduti.py [-- bozza] [-- pietra]
    blender -b Modelli/ugento_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: una tavola di concorso che lo mostra di fronte, con la scala presa dalla foto aerea (Tools/sorgenti/ugento_caduti/misure.json).
Fonti e stime: LEGGIMI.md nella stessa cartella. Coordinate: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda dalla fronte del cippo, in metri.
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
from kit import box, lathe, tube  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, catena, dipingi, filo, ingombro, patina  # noqa: E402

ID = "ugento_caduti"
MA, MS, SC, NO, BR, BF, RF, RI, VE = "ugm_marmo", "ugm_marmo_scuro", "ugm_scritta", "ugm_nomi", "ugm_bronzo", "ugm_bronzo_fronte", "ugm_riquadro", "ugm_rilievo", "ugm_verderame"
kit.COLORS.update({MA: (0.790, 0.795, 0.785), MS: (0.545, 0.550, 0.535), SC: (0.800, 0.805, 0.795), NO: (0.785, 0.790, 0.780), BR: (0.300, 0.315, 0.305), BF: (0.350, 0.368, 0.362),
                   RF: (0.480, 0.375, 0.350), RI: (0.235, 0.250, 0.245), VE: (0.370, 0.540, 0.470)})
kit.TILE.update({MA: 1.9, MS: 1.5, SC: 1.0, NO: 1.0, BR: 2.4, BF: 2.4, RF: 1.0, RI: 0.9, VE: 1.1})
S = scultura.scolpisci
SX = (-1, 1)
PIANO, CIMA, DIETRO = 0.33, 1.605, -0.42                               # piano del basamento, cima e retro del cippo
DP = -0.20                                                             # piano medio del pannello
_F = Ricalco(ID, "a")
PX = 1 / 567.0                                                         # metri per pixel dell'ingrandimento del pannello
Q = lambda x, y, h=0.0: _F.punto(472 + 0.4 * x, 72 + 0.4 * y, DP + h)  # pannello: pixel dell'ingrandimento
R = lambda x, y, h=0.0: _F.punto(648 + x / 4.5, 528 + y / 4.5, -0.018 + h)                    # riquadro sul cippo


# ---- marmo -----------------------------------------------------------------------------------------------------------------
def lastrone(mat, pianta, quote, sopra=None, smusso=0.012):
    """blocco con la pianta (x, d) data e la faccia di sopra inclinata (una quota per angolo), spigoli smussati."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pianta, pianta[1:] + pianta[:1])) > 0:
        pianta, quote = pianta[::-1], quote[::-1]
    n, P = len(pianta), [np.array(p, float) for p in pianta]
    dentro = []
    for i in range(n):
        a, b = P[i - 1] - P[i], P[(i + 1) % n] - P[i]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        dentro.append(P[i] + (a + b) * smusso / max(0.3, abs(a[0] * b[1] - a[1] * b[0])))
    v = [kit.P(p[0], -0.12, p[1]) for p in P] + [kit.P(p[0], z - smusso * 0.8, p[1]) for p, z in zip(P, quote)] + [kit.P(p[0], z, p[1]) for p, z in zip(dentro, quote)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in (0, 1) for i in range(n)]
    kit.add(mat, v, f + [list(range(n))[::-1]] + ([] if sopra else [list(range(2 * n, 3 * n))]))
    if sopra:
        kit.add(sopra, v[2 * n:], [list(range(n))])


SINISTRA = [(-2.22, 1.10), (-1.05, 0.43), (-1.50, -0.82), (-2.67, 0.05)]                      # davanti fuori, davanti dentro, dietro dentro, dietro fuori
DESTRA = [(1.74, 1.05), (2.98, 0.14), (2.17, -0.66), (0.945, 0.43)]                            # davanti basso, dietro basso, dietro alto, davanti alto


def pietra(sol):
    sol(True)
    lastrone(MA, SINISTRA, [0.145, 0.445, 0.400, 0.115], SC)
    lastrone(MA, DESTRA, [0.130, 0.110, 0.405, 0.440], NO)
    # basamento: riempie lo spazio fra le lapidi, più largo dietro (il retro è stimato)
    lastrone(MA, [(-1.046, 0.428), (0.940, 0.428), (1.640, -0.180), (1.640, -0.840), (-1.504, -0.840)], [PIANO] * 5)
    # cippo: la parte bassa è di marmo pulito, quella alta è annerita dalla pioggia; davanti c'è l'incasso del riquadro
    x0, x1, zb, sm = -0.636, 0.632, 0.780, 0.010
    a, b, c, e = -0.322, 0.312, 0.548, 1.302                           # luce del riquadro
    for z0, z1, m in ((PIANO - 0.02, zb, MA), (zb, CIMA, MS)):
        giro = [(x0 + sm, 0.0), (x1 - sm, 0.0), (x1, -sm), (x1, DIETRO + sm), (x1 - sm, DIETRO), (x0 + sm, DIETRO), (x0, DIETRO + sm), (x0, -sm)]
        v = [kit.P(x, z, d) for z in (z0, z1) for x, d in giro]
        kit.add(m, v, [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(1, 8)])
        alto, basso = min(z1, e), max(z0, c)
        for p in ([(x0 + sm, z0), (a, z0), (a, z1), (x0 + sm, z1)], [(b, z0), (x1 - sm, z0), (x1 - sm, z1), (b, z1)], [(a, z0), (b, z0), (b, c), (a, c)] if m == MA else [(a, e), (b, e), (b, z1), (a, z1)]):
            kit.add(m, [kit.P(x, z, 0.0) for x, z in p], [[0, 1, 2, 3]])
        for s, x in ((1, a), (-1, b)):                                 # spallette dell'incasso
            kit.add(m, [kit.P(x, basso, 0), kit.P(x, basso, -0.03), kit.P(x, alto, -0.03), kit.P(x, alto, 0)], [[0, 1, 2, 3][::s]])
    kit.add(MA, [kit.P(a, c, 0), kit.P(b, c, 0), kit.P(b, c, -0.03), kit.P(a, c, -0.03)], [[0, 1, 2, 3]])
    kit.add(MS, [kit.P(a, e, 0), kit.P(b, e, 0), kit.P(b, e, -0.03), kit.P(a, e, -0.03)], [[3, 2, 1, 0]])
    giro = [(x0 + sm, 0.0), (x1 - sm, 0.0), (x1, -sm), (x1, DIETRO + sm), (x1 - sm, DIETRO), (x0 + sm, DIETRO), (x0, DIETRO + sm), (x0, -sm)]
    k = lambda x, d: (x - math.copysign(0.012, x), d - math.copysign(0.012, d - DIETRO / 2))
    v = [kit.P(x, CIMA, d) for x, d in giro] + [kit.P(*[(q := k(x, d))[0], CIMA + 0.010, q[1]]) for x, d in giro]
    kit.add(MS, v, [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] + [list(range(8, 16))])
    kit.add(RF, [kit.P(a - 0.002, c - 0.002, -0.022), kit.P(b + 0.002, c - 0.002, -0.022), kit.P(b + 0.002, e + 0.002, -0.022), kit.P(a - 0.002, e + 0.002, -0.022)], [[0, 1, 2, 3]])
    sol(False)


# ---- riquadro: pochi pixel, quindi soldati generici ---------------------------------------------------------------------------
def riquadro():
    """gruppo di fanti con la bandiera a sinistra, una figura china a destra, terreno mosso: basso rilievo di 2-5 centimetri."""
    C = lambda pt, r0, r1=None: catena([R(*p) for p in pt], r0, r1)
    E = lambda x, y, h, a, b, c: ("u", R(x, y, h), (a, b, c))

    def fante(x, y, h, k=1.0, piega=0.0, braccio=None, gambe=((-22, 190), (24, 190))):
        """elmetto in (x, y); il corpo scende di circa 300 pixel per k."""
        p = lambda a, b, c: (x + a * k + piega * b, y + b * k, h + c)
        q = [E(*p(0, -4, 0.006), 0.027 * k, 0.020 * k, 0.026), E(*p(0, 9, 0.004), 0.033 * k, 0.0085 * k, 0.031), E(*p(0, 22, 0.006), 0.018 * k, 0.022 * k, 0.018)]
        q += C([p(-28, 58, 0), p(28, 58, 0)], 0.018 * k) + C([p(0, 62, 0.004), p(0, 150, 0.0)], 0.036 * k, 0.034 * k)
        for s, (gx, gy) in zip((-1, 1), gambe):
            q += C([p(s * 12, 140, 0), p(gx, (140 + gy) / 2 + 18, 0.006), p(gx * 1.1, gy + 40, -0.004)], 0.019 * k, 0.012 * k)
        for b in (braccio if braccio is not None else (((-34, 60), (-42, 100), (-10, 118)), ((34, 60), (44, 98), (12, 112)))):
            q += C([p(*b[0], 0.008), p(*b[1], 0.014), p(*b[2], 0.018)], 0.012 * k, 0.009 * k)
        return q
    q = fante(186, 494, 0.012, 1.22, -0.05) + fante(272, 476, 0.018, 1.24, 0.0, (((-34, 60), (-20, 100), (20, 88)), ((34, 60), (58, 40), (92, 18))))
    q += fante(372, 484, 0.022, 1.20, 0.05, (((-34, 60), (-40, 20), (-22, -20)), ((34, 60), (48, 100), (20, 120))), ((-26, 150), (40, 185)))
    q += fante(322, 556, 0.032, 1.05, 0.10, None, ((-40, 150), (42, 160)))
    posa(RI, S("ugm_fanti", q, 0.0056, 8000, 1), 0, 0, 0)
    q = C([(548, 556, 0.012), (524, 622, 0.010)], 0.032, 0.029) + [E(574, 500, 0.022, 0.028, 0.022, 0.026), E(575, 514, 0.018, 0.034, 0.0085, 0.030), E(570, 528, 0.016, 0.019, 0.020, 0.018)]     # figura china a destra
    q += C([(556, 562, 0.020), (600, 566, 0.026), (640, 528, 0.024)], 0.0135, 0.010) + C([(518, 628, 0.010), (494, 676, 0.016), (456, 716, 0.006)], 0.020, 0.013) + C([(528, 628, 0.006), (566, 682, 0.012), (550, 752, 0.004)], 0.020, 0.014)
    posa(RI, S("ugm_figura", q, 0.0056, 2200, 1), 0, 0, 0)
    q, rng = [], random.Random(8)
    for i in range(13):                                                # terreno
        q.append(E(95 + 51 * i, 782 + rng.uniform(-10, 8), rng.uniform(-0.012, 0.0), 0.034, rng.uniform(0.016, 0.034), 0.022))
    q += [E(640, 752, -0.006, 0.060, 0.040, 0.028), E(690, 768, -0.004, 0.036, 0.034, 0.026), E(600, 772, 0.0, 0.040, 0.022, 0.024)]
    posa(RI, S("ugm_terreno", q, 0.0085, 900, 2), 0, 0, 0)
    tube(RI, R(384, 470, 0.030), R(78, 92, 0.012), 0.0060, 0.0050, seg=6)                      # asta e drappo raccolto dal vento
    q = []
    for a, b, h in (((150, 150), (352, 176), 0.012), ((172, 184), (362, 206), 0.018), ((200, 214), (350, 236), 0.012), ((225, 244), (318, 262), 0.010)):
        q += C([(*a, h), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 14, h + 0.007), (*b, h - 0.004)], 0.017, 0.014)
    posa(RI, S("ugm_drappo", q, 0.0068, 900, 1), 0, 0, 0)


# ---- pannello e gambo di bronzo ------------------------------------------------------------------------------------------------
BORDO = [(45, 90), (150, 87), (250, 92), (330, 84), (400, 82), (470, 70), (560, 60), (620, 49), (700, 42), (760, 45), (805, 60), (850, 80), (890, 92), (960, 86), (1050, 82), (1150, 82), (1230, 91), (1262, 98), (1262, 160), (1274, 220),
         (1252, 300), (1262, 360), (1250, 430), (1266, 500), (1290, 560), (1301, 620), (1311, 700), (1300, 768), (1270, 812), (1230, 813), (1195, 782), (1165, 760), (1100, 758), (1020, 772), (960, 770), (900, 762), (850, 769), (800, 764), (700, 800),
         (600, 800), (530, 766), (495, 788), (440, 826), (390, 815), (330, 800), (290, 820), (240, 816), (190, 800), (163, 758), (130, 710), (95, 650), (90, 600), (110, 540), (105, 480), (60, 430), (45, 380), (60, 320), (40, 230), (46, 160)]
# (punti, larghezza in pixel, alzata in metri): creste e solchi letti sull'ingrandimento
CRESTE = [([(405, 60), (404, 300), (408, 560), (415, 830)], 9, 0.020), ([(892, 90), (900, 190), (862, 270), (872, 340), (900, 395), (902, 560), (890, 765)], 10, 0.022), ([(1002, 85), (998, 180), (1002, 290)], 10, 0.014),      # giunte fra i fogli
          ([(150, 210), (250, 190), (345, 215), (392, 290)], 22, 0.026), ([(148, 372), (190, 320), (240, 304), (305, 306), (360, 336), (392, 390)], 20, 0.024), ([(60, 240), (140, 262), (210, 230)], 18, 0.018),
          ([(100, 560), (150, 548), (205, 560)], 20, 0.022), ([(300, 440), (322, 500), (318, 570)], 26, 0.026), ([(330, 610), (372, 600), (396, 560)], 16, 0.020), ([(140, 690), (200, 742), (300, 760), (385, 745)], 26, 0.030),
          ([(470, 90), (476, 200), (468, 330), (470, 380)], 16, 0.016), ([(524, 80), (530, 240), (520, 400), (500, 560), (478, 700)], 18, 0.022), ([(615, 70), (625, 200), (606, 300)], 16, 0.018), ([(700, 60), (706, 130), (690, 190)], 20, 0.022),
          ([(800, 160), (750, 235), (690, 285), (640, 312)], 30, 0.036), ([(652, 420), (650, 500), (655, 575)], 20, 0.030), ([(700, 330), (708, 440), (702, 560)], 13, 0.018), ([(744, 318), (748, 420), (742, 510)], 12, 0.018),
          ([(792, 300), (800, 400), (790, 500)], 13, 0.018), ([(448, 415), (470, 450), (448, 485), (426, 450), (448, 415)], 10, 0.012), ([(640, 610), (590, 680), (540, 740)], 22, 0.030), ([(760, 580), (700, 640), (640, 720), (610, 790)], 26, 0.038),
          ([(862, 600), (806, 680), (762, 760)], 24, 0.032), ([(930, 210), (1010, 196), (1110, 192), (1180, 200), (1240, 172)], 24, 0.032), ([(1010, 330), (1020, 390), (1068, 432), (1130, 415), (1205, 380)], 20, 0.030),
          ([(985, 565), (1040, 540), (1110, 518), (1225, 505)], 16, 0.044), ([(955, 660), (1000, 590), (1100, 566), (1280, 548)], 16, 0.022), ([(1000, 745), (1020, 672), (1078, 610), (1150, 592), (1200, 600)], 18, 0.044), ([(1150, 130), (1215, 150), (1240, 172)], 16, 0.016),
          ([(1010, 330), (996, 420), (972, 500), (948, 610), (944, 720)], 15, 0.026), ([(1262, 395), (1190, 440), (1120, 462), (1060, 492), (985, 505)], 12, 0.024), ([(1040, 250), (1046, 320), (1090, 380), (1110, 420)], 13, 0.018),
          ([(1150, 235), (1140, 300), (1160, 370)], 12, 0.018), ([(1210, 240), (1206, 310), (1228, 380)], 12, 0.020), ([(80, 120), (150, 150), (260, 140), (370, 100)], 13, 0.016), ([(230, 470), (222, 560), (190, 640), (196, 730)], 14, 0.022),
          ([(300, 600), (290, 680), (310, 780)], 14, 0.022), ([(350, 640), (356, 720), (344, 800)], 12, 0.018), ([(560, 440), (600, 520), (590, 600)], 13, 0.020), ([(930, 100), (936, 150), (920, 200)], 10, 0.014)]
SOLCHI = [([(60, 230), (150, 212), (205, 172), (290, 190), (380, 122)], 14, -0.018), ([(172, 398), (190, 352), (238, 335), (300, 336), (346, 362), (366, 410)], 12, -0.022), ([(285, 372), (264, 450), (270, 540), (230, 592), (172, 622), (160, 690)], 13, -0.028),
          ([(562, 100), (580, 220), (588, 310), (562, 420), (546, 560), (542, 640), (510, 752)], 12, -0.026), ([(668, 100), (680, 180), (660, 240)], 10, -0.014), ([(792, 210), (742, 285), (668, 348), (622, 382)], 11, -0.026), ([(828, 250), (786, 318), (724, 380)], 9, -0.014), ([(742, 172), (690, 228), (642, 262)], 9, -0.012),
          ([(850, 262), (820, 330), (842, 420), (822, 520)], 14, -0.028), ([(680, 392), (680, 480), (684, 570)], 9, -0.018), ([(724, 330), (728, 450), (722, 540)], 8, -0.014), ([(770, 310), (775, 420), (768, 510)], 8, -0.014),
          ([(692, 575), (628, 640), (562, 700), (512, 762)], 12, -0.030), ([(786, 590), (724, 652), (676, 712)], 16, -0.036), ([(868, 600), (860, 690), (842, 760)], 12, -0.022), ([(905, 246), (1000, 228), (1100, 226), (1200, 226), (1255, 196)], 11, -0.018),
          ([(978, 424), (1030, 418), (1072, 466), (1130, 448), (1205, 412)], 11, -0.028), ([(970, 528), (1030, 508), (1100, 488), (1180, 474)], 11, -0.026), ([(955, 600), (1000, 575), (1120, 548), (1270, 530)], 9, -0.022)]
# (x, y, raggio x, raggio y, alzata): gobbe e conche larghe
MASSE = [(270, 420, 80, 60, -0.045), (330, 510, 45, 80, 0.030), (120, 320, 60, 60, -0.022), (230, 250, 120, 50, 0.020), (240, 700, 120, 70, 0.028), (200, 130, 120, 40, -0.012), (740, 90, 90, 45, 0.035), (560, 300, 60, 170, 0.020),
         (740, 180, 70, 60, 0.030), (740, 430, 80, 120, -0.030), (650, 640, 110, 100, 0.030), (740, 625, 45, 40, -0.035), (960, 310, 40, 50, -0.035), (1085, 300, 60, 50, -0.036), (1190, 330, 60, 60, 0.022), (1110, 460, 100, 28, -0.022),
         (1085, 690, 58, 52, -0.085), (1245, 725, 66, 78, 0.070), (1240, 610, 60, 40, 0.024), (950, 690, 50, 80, 0.022), (470, 650, 60, 120, 0.022), (480, 450, 26, 28, -0.020)]


def spezzata(pt, passo=6.0):
    out = [np.array(pt[0], float)]
    for a, b in zip(pt, pt[1:]):
        n = max(1, round(math.dist(a, b) / passo))
        out += [np.array(a) + (np.array(b) - np.array(a)) * i / n for i in range(1, n + 1)]
    return np.array(out)


def morbida(pt, n=6):
    """linea che passa per i punti senza spigoli."""
    P = [np.array(p, float) for p in pt]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (i / n for i in range(n))]
    return np.array(out + [P[-2]])


def lontano_da(L, X, chiuso=False):
    """per ogni punto di X: distanza dalla linea L, posizione lungo la linea (0-1) e punto più vicino."""
    if chiuso:
        L = np.vstack([L, L[:1]])
    d, t, piede = np.full(len(X), 1e9), np.zeros(len(X)), np.zeros((len(X), 2))
    for i, (a, b) in enumerate(zip(L, L[1:])):
        ab = b - a
        k = np.clip(((X - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
        q = a + k[:, None] * ab
        e = np.hypot(*(X - q).T)
        m = e < d
        d[m], t[m], piede[m] = e[m], (i + k[m]) / (len(L) - 1), q[m]
    return d, t, piede


RIL = {}
TELA = (-1.20, 1.70, 2.46, 1.64)                                      # x e z di partenza, larga e alta in metri: la texture del pannello


def pannello(tris):
    """foglio di bronzo spesso, in rilievo davanti; dietro (nessuna foto) lo stesso movimento, più piatto."""
    passo = 6.2
    B = morbida(BORDO + BORDO[:1], 5)[:-1]
    xs, ys = np.arange(30, 1325, passo), np.arange(30, 840, passo)
    g = np.stack(np.meshgrid(xs, ys), -1)
    nx, ny = len(xs), len(ys)
    X = g.reshape(-1, 2)
    e, _, piede = lontano_da(B, X, True)
    dentro = np.zeros(len(X), bool)
    for (x0, y0), (x1, y1) in zip(B, np.roll(B, -1, 0)):
        if y0 != y1:
            dentro ^= ((y0 > X[:, 1]) != (y1 > X[:, 1])) & (X[:, 0] < (x1 - x0) * (X[:, 1] - y0) / (y1 - y0) + x0)
    vivo = dentro | (e < passo * 0.5)
    orlo = vivo & (e < passo * 0.72)
    X = np.where(orlo[:, None], piede, X)
    prof = np.where(orlo, 0.0, e)
    h = np.zeros(len(X))
    for pt, largo, alto in CRESTE + SOLCHI:
        d, t, _ = lontano_da(morbida(pt), X)
        h += alto * np.exp(-(d / largo) ** 2) * np.clip(np.minimum(t, 1 - t) * 6 + 0.25, 0, 1)
    for x, y, rx, ry, alto in MASSE:
        h += alto * np.exp(-((X[:, 0] - x) / rx) ** 2 - ((X[:, 1] - y) / ry) ** 2)
    onda = 0.030 * np.sin(X[:, 0] / 118 + 0.6) + 0.018 * np.sin(X[:, 0] / 57 + X[:, 1] / 210) + 0.014 * np.sin(X[:, 1] / 95 + X[:, 0] / 330)        # il foglio non è piano
    rng = np.random.default_rng(5)
    mosso = sum(a * np.sin(X[:, 0] / p * math.cos(q) + X[:, 1] / p * math.sin(q) + r) for a, p, q, r in [(0.0022, rng.uniform(7, 16), rng.uniform(0, 3.1), rng.uniform(0, 6)) for _ in range(9)])
    for i, x0 in enumerate(np.arange(60, 1290, 23.0)):                 # stoffa fitta: pieghe sottili quasi verticali, a passo irregolare
        x0, y0, l = x0 + rng.uniform(-8, 8), rng.uniform(80, 520), rng.uniform(120, 420)
        L = morbida([(x0, y0), (x0 + rng.uniform(-14, 14), y0 + l * 0.4), (x0 + rng.uniform(-16, 16), y0 + l * 0.7), (x0 + rng.uniform(-22, 22), y0 + l)])
        d, t, _ = lontano_da(L, X)
        mosso = mosso + rng.uniform(0.006, 0.011) * (np.exp(-(d / 5.5) ** 2) - 0.5 * np.exp(-(d / 12) ** 2)) * np.clip(np.minimum(t, 1 - t) * 4, 0, 1)
    for _ in range(70):                                                # pieghe medie che seguono il verso di ogni zona: a sinistra girano, in mezzo cadono, a destra corrono di traverso
        x0, y0, l = rng.uniform(70, 1260), rng.uniform(90, 770), rng.uniform(70, 190)
        a = math.pi / 2 + rng.uniform(-0.35, 0.35) + (math.sin((x0 - 90) / 95) * 0.7 if x0 < 400 else -1.15 if x0 > 900 and rng.random() < 0.65 else 0.45 if y0 > 540 else 0.0)
        c, s, k = math.cos(a), math.sin(a), rng.uniform(-24, 24)
        L = morbida([(x0 + c * l * (q - 0.5) - s * k * (1 - (2 * q - 1) ** 2), y0 + s * l * (q - 0.5) + c * k * (1 - (2 * q - 1) ** 2)) for q in (0, 0.33, 0.67, 1)], 4)
        w = rng.uniform(8, 14)
        d, t, _ = lontano_da(L, X)
        mosso = mosso + rng.uniform(0.007, 0.015) * (np.exp(-(d / w) ** 2) - 0.45 * np.exp(-(d / (2.1 * w)) ** 2)) * np.clip(np.minimum(t, 1 - t) * 4, 0, 1)
    tondo = 0.030 * np.sqrt(1 - np.clip(1 - prof / 22, 0, 1) ** 2)     # bordo arrotondato
    davanti = onda + h * np.clip(prof / 16, 0.35, 1) + mosso + tondo
    retro = onda + 0.45 * np.clip(h, -0.05, 0.03) - tondo - 0.012
    davanti = np.maximum(davanti, retro + 0.022 * np.clip(prof / 10, 0, 1) + 0.006)
    RIL.update(xs=xs, ys=ys, h=(h + mosso).reshape(ny, nx))            # serve a dipingere la patina
    num = np.cumsum(vivo) - 1
    v = [Q(x, y, a) for (x, y), a, s in zip(X, davanti, vivo) if s] + [Q(x, y, a) for (x, y), a, s in zip(X, retro, vivo) if s]
    n, f, lati = int(vivo.sum()), [], {}
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = [j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i]
            q = [k for k in q if vivo[k]]
            if len(q) < 3:
                continue
            q = [int(num[k]) for k in q]
            f += [q[::-1], [k + n for k in q]]
            for a, b in zip(q, q[1:] + q[:1]):
                lati[(a, b)] = 1
    f += [[a, b, b + n, a + n] for a, b in lati if (b, a) not in lati]
    # gambo: panni attorcigliati che salgono dal cippo e si allargano nel pannello
    G = lambda pt, r0, r1=None: filo([Q(*p) for p in morbida(pt, 3)], r0, r1)
    q = [("m", v, f)] + G([(612, 992, 0.0), (612, 880, 0.0), (622, 790, 0.0), (610, 700, -0.01)], 0.098, 0.105) + G([(688, 992, 0.0), (690, 890, 0.0), (706, 800, 0.0), (720, 700, -0.01)], 0.092, 0.105)
    q += G([(570, 860, 0.050), (612, 912, 0.090), (660, 975, 0.085)], 0.030, 0.034) + G([(585, 800, 0.060), (650, 862, 0.105), (722, 950, 0.080)], 0.036, 0.030) + G([(775, 770, 0.050), (712, 836, 0.100), (640, 850, 0.100)], 0.038, 0.026)
    q += G([(566, 985, 0.030), (572, 900, 0.030), (590, 800, 0.040)], 0.034, 0.030) + G([(716, 880, 0.060), (746, 854, 0.075), (768, 836, 0.080)], 0.024, 0.021)
    q += G([(600, 880, -0.085), (660, 930, -0.090), (700, 985, -0.080)], 0.034, 0.034)
    base = _F.punto(472 + 0.4 * 650, 72 + 0.4 * 985, DP)
    q.append(("b", (base[0], CIMA + 0.012, DP), (0.150, 0.026, 0.105)))
    posa(BR, S("ugm_pannello", q, 0.0100, tris, 0), 0, 0, 0)


# ---- proiettili, cannoncini, elmetto ------------------------------------------------------------------------------------------
def residuati():
    for x, d in ((-0.95, 0.07), (-1.06, -0.55), (0.87, 0.03), (1.03, -0.62)):
        lathe(VE, x, d, PIANO, [(0.0, 0.050), (0.012, 0.052), (0.020, 0.047), (0.075, 0.047), (0.080, 0.050), (0.100, 0.050), (0.105, 0.047), (0.500, 0.047), (0.560, 0.043), (0.620, 0.033), (0.665, 0.021), (0.690, 0.012), (0.705, 0.0)], seg=12)
        ingombro(x - 0.05, x + 0.05, PIANO, PIANO + 0.7, d - 0.05, d + 0.05)
    for cul, vol, att in (((-0.350, 0.392, 0.24), (-1.430, 0.625, 0.22), 0.27), ((0.400, 0.392, 0.20), (1.150, 0.655, 0.62), 0.27)):
        a, b = np.array(cul), np.array(vol)
        p = lambda t, su=0.0: tuple(a + (b - a) * t + np.array((0, su, 0)))
        tube(VE, p(0.46), p(0.985), 0.0290, 0.0240, seg=10)            # canna
        tube(VE, p(0.965), p(1.0), 0.0305, 0.0305, seg=10)
        tube(VE, p(0.20), p(0.47), 0.0400, 0.0370, seg=10)             # manicotto
        tube(VE, p(0.445), p(0.475), 0.0440, 0.0440, seg=10)
        tube(VE, p(0.0), p(0.215), 0.0330, 0.0500, seg=8)              # culatta
        tube(VE, p(-0.03), p(0.02), 0.0180, 0.0340, seg=8)
        tube(VE, p(0.10, 0.052), p(0.40, 0.050), 0.0140, 0.0120, seg=6)                       # freno di sparo
        c, w = p(att), (b - a) / np.linalg.norm(b - a)
        f = np.array((-w[2], 0, w[0])) / math.hypot(w[0], w[2])        # perni e affusto basso
        tube(VE, tuple(np.array(c) - f * 0.075), tuple(np.array(c) + f * 0.075), 0.0150, seg=8)
        for s in SX:
            g = np.array(c) + f * 0.062 * s
            k = np.array((w[0], 0, w[2])) / math.hypot(w[0], w[2])
            pro = [(-0.075, PIANO), (0.075, PIANO), (0.028, c[1] + 0.026), (-0.028, c[1] + 0.026)]
            v = [kit.P(g[0] + k[0] * u + f[0] * e, z, g[2] + k[2] * u + f[2] * e) for e in (-0.009, 0.009) for u, z in pro]
            kit.add(VE, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        g = np.array(c)
        v = [kit.P(g[0] + k[0] * u + f[0] * e, z, g[2] + k[2] * u + f[2] * e) for z in (PIANO - 0.005, PIANO + 0.014) for u, e in ((-0.095, -0.085), (0.095, -0.085), (0.095, 0.085), (-0.095, 0.085))]
        kit.add(VE, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    # elmetto liscio posato sul marmo
    giro, v, n = [(0.0, 0.138), (0.006, 0.142), (0.018, 0.134), (0.050, 0.126), (0.088, 0.108), (0.118, 0.082), (0.138, 0.050), (0.147, 0.022)], [], 20
    for z, r in giro:
        for i in range(n):
            t = 2 * math.pi * i / n
            v.append(kit.P(0.052 + r * 0.92 * math.cos(t), PIANO + z + (0.012 * max(0, -math.sin(t)) if z < 0.02 else 0), 0.185 + r * 1.10 * math.sin(t)))
    kit.add(VE, v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(giro) - 1) for i in range(n)] + [[(len(giro) - 1) * n + i for i in range(n)]])


# ---- tinte e texture --------------------------------------------------------------------------------------------------------------
def fronte_dipinta(ob):
    """le facce del pannello che guardano avanti prendono la patina dipinta sul rilievo; tutto il resto la tinta che si ripete."""
    me = ob.data
    k, w = me.materials.find(BR), me.materials.find(BF)
    uv = me.uv_layers[0].data
    for p in me.polygons:
        if p.material_index == k and p.normal.y < -0.12 and p.center.z > 1.85:
            p.material_index = w
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = ((c.x - TELA[0]) / TELA[2], (c.z - TELA[1]) / TELA[3])


def scritte(ob):
    """la faccia di sopra delle due lapidi prende la sua texture intera, girata nel verso di chi legge."""
    me = ob.data
    uv = me.uv_layers[0].data
    for mat, angoli in ((SC, SINISTRA), (NO, DESTRA)):
        k = me.materials.find(mat)
        for p in me.polygons:
            if p.material_index == k:
                for li in p.loop_indices:
                    c = me.vertices[me.loops[li].vertex_index].co
                    i = min(range(4), key=lambda j: math.dist((c.x, -c.y), angoli[j]))
                    uv[li].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[i]
    k = me.materials.find(VE)                                          # verderame: una proiezione sola, niente rettangoli sull'elmetto
    for p in me.polygons:
        if p.material_index == k:
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = ((c.x + 0.7 * c.y) / kit.TILE[VE], (c.z - 0.25 * c.y) / kit.TILE[VE])
    k = me.materials.find(RF)
    for p in me.polygons:
        if p.material_index == k:
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = (0.0 if c.x < 0 else 1.0, 0.0 if c.z < 0.9 else 1.0)


def texture():
    rng = np.random.default_rng(1943)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        B = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (B(0, 0) * (1 - fx) + B(1, 0) * fx) * (1 - fy) + (B(0, 1) * (1 - fx) + B(1, 1) * fx) * fy
    grana = lambda n, a: rng.uniform(-a, a, (n, n))
    tinta = lambda nome, k: np.array(kit.COLORS[nome]) * np.asarray(k)[..., None]

    def marmo(nome, n, vene=1.0, macchie=0.0):
        """bianco a nuvole grigie, vene oblique larghe e sfumate."""
        v, u = (np.mgrid[0:n, 0:n] + 0.5) / n
        t = 1 + morbido(n, 6, 5) * 0.045 + morbido(n, 14, 12) * 0.040 + morbido(n, 37, 33) * 0.022 + grana(n, 0.012)
        for a, b, forza, storta, fino in ((3, 2, 0.110, 0.45, 1.6), (5, -2, 0.070, 0.35, 2.6), (2, 5, 0.050, 0.30, 3.5)):
            onda = np.sin(2 * math.pi * (a * u + b * v + storta * (morbido(n, 5, 6) * 0.6 + morbido(n, 13, 12) * 0.25)))
            t = t - vene * forza * np.clip(1 - np.abs(onda) * fino, 0, 1) ** 1.5 * np.clip(morbido(n, 7, 6) * 1.2 + 0.25, 0, 1)
        t = t - macchie * np.clip(morbido(n, 26, 8) * 0.5 + morbido(n, 9, 9) * 0.7 + morbido(n, 90, 60) * 0.18 - 0.08, 0, 1)
        return tinta(nome, t)

    def lettere(u, v):
        """due righe di lettere grandi: sulla tavola si contano ma non si leggono, quindi solo aste rotte."""
        t, n = marmo(SC, 512, 0.8), 512
        nero = np.zeros((n, n))
        for riga, (v0, v1) in enumerate(((0.560, 0.775), (0.205, 0.420))):
            for k in range(8):
                x0 = 0.105 + 0.066 * k + riga * 0.004
                q, w = (u - x0) / 0.050, (v - v0) / (v1 - v0)
                in_ = (q > 0) & (q < 1) & (w > 0) & (w < 1)
                a = rng.random(6)
                asta = (q < 0.27) | ((q > 0.73) & (a[0] < 0.75)) | ((w > 0.87) & (a[1] < 0.5)) | ((w < 0.13) & (a[2] < 0.5)) | ((np.abs(w - 0.5) < 0.065) & (a[3] < 0.6))
                nero = np.maximum(nero, (in_ & asta).astype(float))
        rotto = morbido(n, 60, 40) + 0.7 * morbido(n, 23, 17) + grana(n, 0.35)
        nero *= np.clip(1.10 - 2.6 * np.clip(rotto + 0.10, 0, 1), 0, 1)
        return t * (1 - 0.74 * nero[..., None])

    def nomi(u, v):
        """due colonne di righe incise, niente nomi veri."""
        t, n = marmo(NO, 512, 0.8), 512
        scritto = np.zeros((n, n), bool)
        for x0 in (0.130, 0.590):
            for k in range(12):
                z = 0.630 - 0.0425 * k
                l = rng.uniform(0.21, 0.34)
                scritto |= (v > z - 0.026) & (v < z) & (u > x0) & (u < x0 + l) & (np.abs(u - x0 - l * rng.uniform(0.35, 0.6)) > 0.006)
        return np.where((scritto & (np.kron(rng.random((128, 256)), np.ones((4, 2))) < 0.68))[..., None], t * 0.34, t)

    def bronzo(nome):
        def f(u, v):
            n = 512
            t = tinta(nome, 1 + morbido(n, 9, 8) * 0.16 + morbido(n, 40, 14) * 0.10 + grana(n, 0.05))
            g = np.clip(morbido(n, 9, 6) * 0.9 + morbido(n, 34, 15) * 0.6 - 0.40, 0, 0.6)[..., None]                # verderame
            r = np.clip(morbido(n, 11, 9) * 0.9 + morbido(n, 37, 29) * 0.5 - 0.42, 0, 0.7)[..., None]                # rame scoperto, bruno rosato
            t = t * (1 - g) + t * np.array((0.88, 1.26, 1.24)) * g
            t = t * (1 - r) + t * np.array((1.36, 1.03, 0.92)) * r
            c = np.clip(morbido(n, 96, 9) * 1.1 - 0.62, 0, 0.45)[..., None]                                              # colature corte
            return t * (1 - c) + t * np.array((1.30, 1.46, 1.42)) * c
        return f

    def sfuma(a, r):
        """media a campana, larga r caselle."""
        k = np.exp(-(np.arange(-3 * r, 3 * r + 1) / r) ** 2 / 2)
        for asse in (0, 1):
            a = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 3 * r, mode="edge"), k / k.sum(), mode="valid"), asse, a)
        return a

    def fronte(u, v):
        """patina del pannello: scura nei solchi e sotto le pieghe, verderame nelle conche, rame rosato dove sporge."""
        n, h = 1024, RIL["h"]
        x, z = TELA[0] + u * TELA[2], TELA[1] + v * TELA[3]
        px = _F.pixel(np.c_[x.ravel(), z.ravel(), np.full(n * n, DP)])[0]
        X, Y = ((px[:, 0] - 472) / 0.4).reshape(n, n), ((px[:, 1] - 72) / 0.4).reshape(n, n)
        gx, gy = np.clip((X - RIL["xs"][0]) / 6.2, 0, h.shape[1] - 1.01), np.clip((Y - RIL["ys"][0]) / 6.2, 0, h.shape[0] - 1.01)
        ix, iy = gx.astype(int), gy.astype(int)
        fx, fy = gx - ix, gy - iy

        def leggi(a):
            return (a[iy, ix] * (1 - fx) + a[iy, ix + 1] * fx) * (1 - fy) + (a[iy + 1, ix] * (1 - fx) + a[iy + 1, ix + 1] * fx) * fy
        cavo = leggi(sfuma(h, 2) - h) * 26 + leggi(sfuma(h, 6) - h) * 15                                             # > 0 nei solchi
        sotto = leggi(np.gradient(h, axis=0)) * -26                                                                   # > 0 dove la piega guarda in giù
        macchia = lambda q: sum(np.exp(-((X - a) / rx) ** 2 - ((Y - b) / ry) ** 2) for a, b, rx, ry in q)
        verde = macchia([(225, 352, 55, 18), (960, 310, 45, 55), (1085, 300, 60, 50), (750, 430, 75, 110), (275, 790, 60, 22), (450, 455, 22, 26), (765, 630, 32, 22), (1080, 700, 60, 45), (110, 200, 60, 60), (600, 330, 40, 90)])
        rosa = macchia([(320, 510, 32, 75), (740, 220, 75, 50), (660, 310, 42, 32), (650, 520, 32, 60), (945, 480, 36, 36), (770, 530, 42, 32), (200, 710, 32, 42), (1040, 640, 52, 42), (440, 300, 42, 85), (490, 580, 52, 75)])
        t = tinta(BF, 1 + morbido(n, 9, 8) * 0.09 + morbido(n, 64, 18) * 0.10 + morbido(n, 90, 70) * 0.06 + grana(n, 0.045))
        g = np.clip(0.55 * verde + 0.35 * np.clip(cavo, 0, 1) + morbido(n, 12, 8) * 0.45 + morbido(n, 60, 20) * 0.45 - 0.22, 0, 0.8)[..., None]
        r = np.clip(0.50 * rosa - 0.30 * cavo + morbido(n, 13, 10) * 0.45 + morbido(n, 50, 36) * 0.40 - 0.30, 0, 0.7)[..., None]
        t = t * (1 - g) + t * np.array((0.80, 1.20, 1.20)) * g
        t = t * (1 - r) + t * np.array((1.34, 1.04, 0.95)) * r
        c = np.clip(morbido(n, 150, 14) * 1.1 - 0.55, 0, 0.45)[..., None]                                            # colature corte e chiare
        t = t * (1 - c) + t * np.array((1.32, 1.42, 1.38)) * c
        return t * np.clip(1.03 - 0.46 * np.clip(cavo, -0.45, 1.1) - 0.20 * np.clip(sotto, -0.5, 1), 0.38, 1.35)[..., None]

    def fondo(u, v):
        """fondo del riquadro: patina rossiccia, più chiara in basso; a destra in alto una macchia rossa."""
        n = 256
        t = tinta(RF, 1 + morbido(n, 7, 6) * 0.10 + morbido(n, 25, 20) * 0.07 + grana(n, 0.03)) * (1.04 - 0.10 * v)[..., None]
        k = (np.clip(1.6 - np.abs(u - 0.74) / 0.09, 0, 1) * np.clip((v - 0.745) / 0.10, 0, 1) * np.clip((0.852 - v) / 0.012, 0, 1) * (0.8 + 0.5 * morbido(n, 30, 30))).clip(0, 0.55)[..., None]
        return t * (1 - k) + np.array((0.500, 0.215, 0.175)) * k

    def verde(u, v):
        n = 256
        t = tinta(VE, 1 + morbido(n, 11, 9) * 0.08 + morbido(n, 40, 12) * 0.07 + grana(n, 0.03))
        s = np.clip(morbido(n, 14, 10) + 0.6 * morbido(n, 45, 30) - 0.55, 0, 0.6)[..., None]
        return t * (1 - s) + t * np.array((0.62, 0.70, 0.70)) * s
    fai = lambda nome, f, n: dipingi(nome, n, f, "ugento_cad_" + nome.split("_", 1)[1])
    rilievo = lambda u, v: tinta(RI, 1 + morbido(256, 12, 12) * 0.16 + morbido(256, 50, 40) * 0.12 + grana(256, 0.05)) * (1 + np.clip(morbido(256, 17, 13), 0, 1)[..., None] * np.array((0.0, 0.22, 0.18)))
    return {MA: fai(MA, lambda u, v: marmo(MA, 512), 512), MS: fai(MS, lambda u, v: marmo(MS, 512, 0.5, 0.42), 512), SC: fai(SC, lettere, 512), NO: fai(NO, nomi, 512), BR: fai(BR, bronzo(BR), 512),
            **({BF: fai(BF, fronte, 1024)} if RIL else {}), RF: fai(RF, fondo, 256), RI: fai(RI, rilievo, 256), VE: fai(VE, verde, 256)}


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    pietra(sol)
    residuati()
    if not solo_pietra:
        riquadro()
        pannello(9000 if bozza else 19000)
    ingombro(-1.00, 1.07, 1.92, 3.20, DP - 0.09, DP + 0.09)
    ingombro(-0.19, 0.15, CIMA, 1.95, DP - 0.12, DP + 0.12)
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not solo_pietra:
        if BF in bpy.data.materials:                                   # stesso bronzo, con la patina dipinta sul rilievo
            bpy.data.materials.remove(bpy.data.materials[BF])
        c = ob.data.materials[ob.data.materials.find(BR)].copy()
        c.name = BF
        ob.data.materials.append(c)
        patina(ob, BR)
        fronte_dipinta(ob)
    scritte(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.025
    ob["lod1_fermi"] = ",".join((MA, MS, SC, NO, RF))                  # da lontano le pietre restano intere
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
