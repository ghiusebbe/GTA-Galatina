"""
Torre del Pizzo (Gallipoli): la torre tonda imbiancata a calce sulla punta a sud della città. Base a scarpa, cordone, tamburo con la porta al primo
piano, la scala che gira attorno al muro, il casotto della scala interna sul tetto; attorno la macchia, i sassi e il sentiero.

    blender -b Modelli/torrepizzo_torre.blend --python Modelli/torrepizzo_torre.py [-- bozza]
    blender -b Modelli/torrepizzo_torre.blend --python Tools/blender_landmark.py -- esporta

Misure, aperture, intonaco caduto e crepe sono letti sul rilievo in scala 1:100 della tesi di Loris Palese (Politecnico di Torino, 2020).
Fonti e stime: Tools/sorgenti/torrepizzo_torre/LEGGIMI.md.
Coordinate della ricetta: giro in gradi (0 = la porta, 90 = alla destra di chi la guarda), raggio dal centro, z da terra.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from roccia import distanza, liscio  # noqa: E402

ID = "torrepizzo_torre"
p_ = "pizzo_"
TF, TR, SF, SR, MS = TELE = tuple(p_ + s for s in ("tamburo_porta", "tamburo_dietro", "scarpa_porta", "scarpa_dietro", "muro_scala"))
TT, CA, CG, CO, OR, PI = (p_ + s for s in ("terrazza", "calce", "calce_grigia", "cordone", "orlo", "pietra"))
BU, VT, PV, PC, FE, RU, TB = (p_ + s for s in ("buio", "legno_verde", "vetro", "persiana", "ferro", "ruggine", "tubo"))
ER, PA, RO, BI, S2 = (p_ + s for s in ("erba", "terra", "scoglio", "sasso_bianco", "sasso"))
VI, VF, VO, SE, SM, GI, VL = (p_ + s for s in ("foglie_scure", "foglie", "foglie_vive", "secco", "secco_rosso", "fiori_gialli", "fiori_viola"))
kit.COLORS.update({TF: (0.8, 0.8, 0.8), TR: (0.8, 0.8, 0.8), SF: (0.8, 0.8, 0.8), SR: (0.8, 0.8, 0.8), MS: (0.8, 0.8, 0.8), TT: (0.765, 0.745, 0.70), CA: (0.765, 0.74, 0.69), CG: (0.625, 0.60, 0.555), CO: (0.68, 0.65, 0.595), OR: (0.40, 0.37, 0.32), PI: (0.685, 0.615, 0.51),
                   BU: (0.055, 0.05, 0.05), VT: (0.17, 0.215, 0.18), PV: (0.13, 0.165, 0.205), PC: (0.725, 0.725, 0.68), FE: (0.13, 0.115, 0.10), RU: (0.40, 0.235, 0.14), TB: (0.84, 0.83, 0.80),
                   ER: (0.555, 0.485, 0.315), PA: (0.655, 0.565, 0.445), RO: (0.73, 0.70, 0.635), BI: (0.835, 0.815, 0.765), S2: (0.70, 0.655, 0.575),
                   VI: (0.17, 0.215, 0.105), VF: (0.30, 0.355, 0.165), VO: (0.40, 0.45, 0.20), SE: (0.655, 0.555, 0.345), SM: (0.475, 0.33, 0.205), GI: (0.875, 0.735, 0.14), VL: (0.46, 0.22, 0.42)})
kit.TILE.update({TF: 1.0, TR: 1.0, SF: 1.0, SR: 1.0, MS: 1.0, TT: 10.0, CA: 2.5, CG: 2.5, CO: 1.5, OR: 1.5, PI: 1.5, BU: 1.0, VT: 0.8, PV: 1.0, PC: 1.0, FE: 1.0, RU: 1.0, TB: 1.0, ER: 4.0, PA: 4.0, RO: 3.0, BI: 1.5, S2: 1.5, VI: 1.0, VF: 1.0, VO: 1.0, SE: 1.0, SM: 1.0, GI: 1.0, VL: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + TELE + (TT, CA, CG, CO, OR, PI, BU, PV, PC, ER, PA, RO)

RT, RB, ZC, ZT, CIMA = 5.04, 5.75, 4.0, 9.5, 10.05          # raggio del tamburo e a terra, piede del tamburo, terrazza, orlo del parapetto
SOTTO = -0.55
DENTRO = 4.83                                               # la faccia interna del parapetto
A0, A1, SCALINI = 8.0, 60.0, 19                             # la scala: da dove a dove gira, quante alzate
ALTA = [(-20, 4.87), (8.9, 4.87), (23.7, 3.54), (44.7, 1.74), (60, 0.66)]             # l'orlo del suo muretto: (giro, quota)
# aperture: (giro da, giro a, quota da, quota a, quanto rientrano)
PORTA, FIN_S, FIN_D = (-6.3, 5.8, 4.0, 6.72, 0.45), (-31.0, -26.0, 7.22, 7.72, 0.42), (26.0, 33.5, 7.25, 7.97, 0.24)
P_DES, P_DIE, P_SIN = (86.8, 99.2, 5.55, 7.55, 0.07), (176.3, 188.2, 5.27, 6.75, 0.07), (260.0, 272.4, 5.50, 7.47, 0.07)
APERTE = (PORTA, FIN_S, FIN_D, P_DES, P_DIE, P_SIN)
N1, N2, N3 = roccia.Rumore(101), roccia.Rumore(102), roccia.Rumore(103)
ter = tc.terreno(ID)
interp = lambda x, tab: np.interp(x, [a for a, *_ in tab], [b for _, b, *_ in tab])

# ---- quello che si legge sul rilievo: (giro, quota) ---------------------------------------------------------------------------
# intonaco caduto: contorno, quanto pietra si vede (0 = solo ruvido, 1 = conci nudi), quanto è incavato
CADUTO = [
    ([(-25.5, 7.7), (-24.5, 7.95), (-22.5, 8.05), (-20, 8.12), (-17.5, 8.05), (-15.5, 8.12), (-14.5, 8.02), (-13.5, 7.8), (-12, 7.7), (-10.5, 7.78), (-9, 7.9), (-7, 7.84), (-5.5, 7.74), (-3.8, 7.86), (-3.2, 7.7), (-1.5, 7.45), (-3, 7.3), (-6, 7.22), (-10, 7.32), (-15, 7.2), (-19, 7.28), (-22, 7.18), (-25, 7.12)], 0.35, 0.016),
    ([(-49.5, 6.75), (-47, 6.72), (-44.8, 7.15), (-41, 7.22), (-38, 7.24), (-34, 7.17), (-31.5, 7.12), (-32.5, 6.6), (-33, 6.3), (-35, 6.2), (-34, 5.95), (-35, 5.7), (-39, 5.65), (-43, 5.6), (-44.5, 5.4), (-40, 5.3), (-36, 5.25), (-33, 5.15), (-31, 5.0), (-28, 4.88), (-24, 4.95), (-20, 4.9), (-15, 4.92), (-13.8, 4.6), (-13.8, 4.1),
      (-30, 4.1), (-60, 4.1), (-79, 4.1), (-82, 4.55), (-76, 4.75), (-68, 5.0), (-62, 4.95), (-56, 4.95), (-52, 5.12), (-49, 5.3), (-50, 5.8), (-49.5, 6.2)], 0.72, 0.020),
    ([(-70, 6.2), (-67, 6.1), (-66.5, 5.7), (-64, 5.65), (-61, 5.76), (-59.5, 5.7), (-57, 5.95), (-56.5, 5.5), (-60, 5.4), (-65, 5.2), (-68, 5.3), (-68.5, 5.9)], 0.75, 0.018),
    ([(-62, 7.02), (-58, 6.92), (-57.2, 6.78), (-60.5, 6.80)], 0.8, 0.018), ([(-41, 8.38), (-38.5, 8.55), (-39.3, 8.32), (-37.8, 8.12), (-40.6, 8.15)], 0.6, 0.018),
    ([(-47.3, 7.8), (-45.2, 7.76), (-45.2, 7.0), (-46.8, 7.12)], 0.9, 0.018), ([(-19.2, 9.38), (-18.4, 9.62), (-17.5, 9.72), (-16.2, 9.6), (-17.6, 9.52)], 0.4, 0.012), ([(-36.3, 9.0), (-35.6, 9.18), (-33.8, 9.2), (-35.2, 9.08)], 0.5, 0.012),
    ([(-68.5, 8.4), (-66.8, 8.55), (-64, 8.56), (-61.8, 8.78), (-62.8, 8.2), (-60, 7.75), (-61.2, 7.5), (-64.5, 7.45), (-63, 7.9), (-66, 8.2)], 0.45, 0.010),
    ([(187.5, 6.9), (192, 6.8), (200, 6.7), (207, 6.9), (213, 7.35), (219, 7.25), (226, 7.0), (231, 6.6), (232, 6.0), (230, 5.6), (226, 5.1), (232, 4.9), (240, 4.45), (236, 4.1), (200, 4.1), (192, 4.4), (190, 4.9), (188.6, 5.2), (189, 5.6), (188.5, 6.3)], 0.55, 0.026),
    ([(152, 5.4), (156, 5.6), (160, 6.1), (165, 6.1), (170, 5.7), (173, 5.35), (175, 5.2), (187, 5.15), (186, 4.6), (175, 4.45), (165, 4.5), (158, 4.5), (152, 4.9)], 0.30, 0.018),
    ([(245.5, 8.8), (250, 8.86), (252, 8.5), (257, 8.62), (264, 8.55), (267, 8.4), (266, 8.0), (272, 7.86), (271.8, 7.72), (262, 7.62), (252, 7.92), (247, 7.86), (249, 8.3)], 0.75, 0.010), ([(268.5, 8.08), (270, 8.26), (271.6, 8.1), (271, 7.86), (269, 7.88)], 0.7, 0.014),
    ([(258.8, 5.28), (264.8, 5.28), (268, 5.12), (272.5, 5.22), (273.2, 4.98), (270.5, 5.0), (268.5, 5.06), (264.5, 5.18), (259, 5.18)], 0.3, 0.012),
    ([(-25.5, 3.0), (-22, 3.16), (-20, 3.06), (-17.5, 2.9), (-15.2, 2.82), (-16.7, 2.55), (-15, 2.15), (-16, 1.4), (-18, 1.2), (-20, 1.9), (-24, 1.7), (-26, 2.0), (-25, 2.4), (-26.5, 2.6)], 0.30, 0.022),
    ([(61, 2.75), (63.5, 3.2), (66, 3.5), (69, 3.4), (72.5, 2.9), (73, 2.3), (70, 2.0), (66, 2.05), (64, 2.4)], 0.30, 0.014), ([(103.5, 2.82), (105.5, 2.86), (107.5, 2.68), (105.5, 2.55), (103.5, 2.6)], 0.5, 0.03),
]
# rappezzi lisci e più chiari (o più grigi): contorno, colore
TOPPE = [
    ([(134.5, 2.95), (141, 2.95), (143.5, 2.7), (147, 2.5), (149, 2.1), (152, 1.95), (156.5, 1.5), (158, 1.1), (157, 0.7), (152, 0.75), (149.5, 0.95), (147, 1.3), (142.5, 1.65), (138, 1.68), (133, 1.5), (132.3, 1.9), (134, 2.6)], (0.745, 0.74, 0.72)),
    ([(161, 1.4), (163.5, 1.45), (164, 0.7), (161, 0.7)], (0.73, 0.725, 0.705)),
]
CREPE = [[(-69, 8.3), (-67, 8.5), (-64, 8.55), (-62, 8.77)], [(-60.5, 9.0), (-59.8, 8.85)], [(-31, 9.38), (-30, 9.43), (-28, 9.42)], [(-27.5, 8.95), (-27.2, 8.75)], [(-14.8, 5.02), (-12, 5.2), (-9, 5.5), (-6.5, 5.85)], [(-80, 5.2), (-75, 5.22), (-70, 5.22), (-67, 5.24)], [(-57, 4.93), (-54, 4.95), (-51, 5.12)], [(-51, 6.72), (-45, 6.68), (-39, 6.69)],
         [(174, 8.86), (176.3, 8.7)], [(153, 8.3), (156.8, 8.33)], [(153.4, 8.22), (153.6, 8.06), (155.2, 7.92)], [(170.5, 5.05), (173, 5.22), (175.5, 5.33)], [(210, 5.5), (210.1, 5.32), (212.6, 5.25), (213.2, 5.08)], [(-13.7, 4.3), (-14.3, 3.4), (-15.2, 2.8), (-16.6, 2.52), (-15.2, 2.1), (-15.6, 1.2), (-16.2, 0.2)],
         [(249, 8.05), (251.5, 8.12)], [(281, 5.12), (283.5, 5.22)], [(276, 4.75), (280, 4.68)], [(131.5, 1.2), (133, 1.55), (135, 1.62), (138, 1.75), (142, 1.6), (146, 1.25), (149.5, 0.8)], [(273, 7.45), (275, 7.5)], [(188.5, 5.3), (190.5, 5.2)]]
# macchie: (giro, quota, largo in gradi, alto in metri, colore, forza)
MACCHIE = [(-6.5, 9.15, 4.5, 0.18, (0.66, 0.52, 0.36), 0.7), (-10, 8.75, 4.5, 0.55, (0.63, 0.55, 0.49), 0.75), (-4.5, 8.9, 1.8, 0.14, (0.60, 0.47, 0.32), 0.7), (250.2, 8.7, 1.5, 0.22, (0.33, 0.25, 0.17), 0.95), (251.3, 9.15, 0.8, 0.22, (0.42, 0.42, 0.43), 0.85), (264.9, 8.42, 0.8, 0.13, (0.72, 0.45, 0.27), 0.9),
           (-66.3, 5.42, 1.2, 0.2, (0.68, 0.46, 0.30), 0.9), (-42.5, 6.92, 1.2, 0.2, (0.68, 0.50, 0.36), 0.85), (-46, 7.35, 0.6, 0.25, (0.60, 0.46, 0.33), 0.9), (147.6, 4.66, 0.8, 0.18, (0.36, 0.31, 0.20), 0.9), (93.5, 4.42, 2.0, 0.09, (0.60, 0.46, 0.30), 0.8), (24, 4.6, 2.4, 0.15, (0.55, 0.45, 0.35), 0.7), (203.8, 5.14, 1.0, 0.09, (0.20, 0.15, 0.11), 1.0),
           (251.8, 3.0, 2.1, 1.5, (0.735, 0.68, 0.575), 0.85), (110, 3.0, 4.0, 1.0, (0.47, 0.42, 0.36), 0.8), (105.4, 2.7, 0.8, 0.10, (0.16, 0.13, 0.11), 1.0), (117.5, 2.1, 1.0, 0.12, (0.22, 0.19, 0.16), 0.8), (178, 1.4, 14, 0.7, (0.53, 0.49, 0.45), 0.5), (172, 2.8, 2.5, 0.8, (0.56, 0.49, 0.43), 0.6), (116.5, 7.4, 1.6, 0.16, (0.55, 0.57, 0.60), 0.6), (157.5, 6.52, 1.6, 0.13, (0.42, 0.40, 0.35), 0.7)]
# quanto è grigio il muro, lato per lato: 0 = calce pulita, 1 = tutto annerito
GRIGIO_T = [(-180, 0.36), (-160, 0.24), (-130, 0.10), (-100, 0.10), (-60, 0.10), (-25, 0.12), (-12, 0.32), (0, 0.62), (20, 0.72), (45, 0.66), (70, 0.66), (92, 0.56), (100, 0.30), (120, 0.34), (140, 0.52), (155, 0.40), (180, 0.36)]
GRIGIO_S = [(-180, 0.52), (-160, 0.40), (-150, 0.24), (-125, 0.20), (-60, 0.18), (-15, 0.20), (20, 0.48), (60, 0.56), (90, 0.58), (115, 0.72), (150, 0.76), (170, 0.66), (180, 0.52)]


def raggio(z):
    return RT + np.maximum(ZC - np.asarray(z, float), 0) * (RB - RT) / ZC


def T(giro, r, z):
    a = math.radians(giro)
    return (r * math.sin(a), -r * math.cos(a), z)


def tubo(mat, a, b, r0, r1=None, seg=8):
    """kit.tube con i punti già nel mondo."""
    kit.tube(mat, (a[0], a[2], -a[1]), (b[0], b[2], -b[1]), r0, r1, seg=seg)


def norma(a):
    """il giro riportato fra -180 e 180."""
    return (np.asarray(a, float) + 180) % 360 - 180


def caduto(A, Z, scala=0.055):
    """dove l'intonaco non c'è: (metri dentro il bordo, quanta pietra si vede, incavo). Lo usano sia la forma sia la pittura."""
    forma = np.shape(A)
    A, Z = np.atleast_1d(np.asarray(A, float)), np.atleast_1d(np.asarray(Z, float))
    s, nuda, cavo = np.full(A.shape, -9.0), np.zeros(A.shape), np.zeros(A.shape)
    a = np.radians(A)
    mosso = scala * N1(6 * np.sin(a) / 0.22, 6 * np.cos(a) / 0.22, Z / 0.22) + scala * 0.7 * N2(6 * np.sin(a) / 0.08, 6 * np.cos(a) / 0.08, Z / 0.08)
    for poli, n, c in CADUTO:
        g0 = poli[0][0]
        X = (norma(A - g0) * math.pi / 180) * raggio(Z)
        p = [((q - g0) * math.pi / 180 * float(raggio(z)), z) for q, z in poli]
        xs, zs = [q[0] for q in p], [q[1] for q in p]
        vicino = (X > min(xs) - 0.4) & (X < max(xs) + 0.4) & (Z > min(zs) - 0.4) & (Z < max(zs) + 0.4)
        if not vicino.any():
            continue
        t = roccia.firma(p, X[vicino], Z[vicino]) + mosso[vicino]
        i = np.nonzero(vicino)
        meglio = t > s[i]
        j = tuple(k[meglio] for k in i)
        s[j], nuda[j], cavo[j] = t[meglio], n, c
    return s.reshape(forma), nuda.reshape(forma), cavo.reshape(forma)


# ---- la forma ----------------------------------------------------------------------------------------------------------------
def tela(mat_f, mat_r, aa, zz, r, tieni, metti):
    """una pelle tonda a maglia: aa in gradi (chiusa), zz dal basso; r(A, Z) = raggio; tieni(a, z) = la cella c'è."""
    n = len(aa)
    A, Z = np.meshgrid(np.array(aa, float), np.array(zz, float), indexing="ij")
    q = r(A, Z)
    v = np.stack([q * np.sin(np.radians(A)), -q * np.cos(np.radians(A)), Z], 2)
    f, m = [], []
    for i in range(n):
        k = (i + 1) % n
        a = aa[i] + ((aa[k] - aa[i]) % 360) / 2
        for j in range(len(zz) - 1):
            if tieni(a, (zz[j] + zz[j + 1]) / 2):
                f.append([i * len(zz) + j, k * len(zz) + j, k * len(zz) + j + 1, i * len(zz) + j + 1])
                m.append(mat_f if abs(norma(a)) < 90 else mat_r)
    metti(v.reshape(-1, 3).tolist(), f, m)


def mesh(v, f, m):
    for k in sorted(set(m)):
        q = [a for a, b in zip(f, m) if b == k]
        usati = sorted({i for a in q for i in a})
        nuovi = {i: j for j, i in enumerate(usati)}
        kit.add(k, [v[i] for i in usati], [[nuovi[i] for i in a] for a in q])


def lontana(v, f, m):
    for k in sorted(set(m)):
        q = [a for a, b in zip(f, m) if b == k]
        usati = sorted({i for a in q for i in a})
        nuovi = {i: j for j, i in enumerate(usati)}
        scultura._LONTANO.append((k, [tuple(v[i]) for i in usati], [[nuovi[i] for i in a] for a in q]))


def urto(v, f, m=None):
    pt.solo_urto(v, [[a[0], a[i], a[i + 1]] for a in f for i in range(1, len(a) - 1)])


def righe(da, a, passo, fermi):
    """righe a passo quasi uguale che passano per forza dalle quote fissate."""
    p = sorted({da, a, *[q for q in fermi if da < q < a]})
    r = []
    for x, y in zip(p, p[1:]):
        n = max(1, round((y - x) / passo))
        r += [x + (y - x) * i / n for i in range(n)]
    return r + [a]


def rivolte(v, f, mira):
    """gira le facce perché guardino verso il punto mira."""
    v = np.array(v, float)
    return [q if np.dot(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]), np.array(mira) - v[q].mean(0)) > 0 else q[::-1] for q in f]


def in_apertura(a, z, m=0.0):
    return any(-m < (a - g0) % 360 < g1 - g0 + m and z0 - m < z < z1 + m for g0, g1, z0, z1, _ in APERTE)


def pelle(A, Z):
    """il raggio del muro col suo intonaco: ondulato a mano, più basso dove l'intonaco è caduto."""
    a = np.radians(A)
    s, nuda, cavo = caduto(A, Z)
    mosso = 0.012 * N1(5 * np.sin(a) / 0.9, 5 * np.cos(a) / 0.9, Z / 0.9) + 0.006 * N2(5 * np.sin(a) / 0.3, 5 * np.cos(a) / 0.3, Z / 0.3)
    dentro = liscio(-0.01, 0.05, s)
    return raggio(Z) + mosso - dentro * (cavo + 0.012 * nuda * (N3(5 * np.sin(a) / 0.16, 5 * np.cos(a) / 0.16, Z / 0.16) + 0.4))


def sotto_scala(a, z):
    """la parte di muro coperta dal corpo della scala: non si vede."""
    a = float(norma(a))
    return -11 < a < A1 - 1.5 and z < 4.0 - max(0.0, a - A0) * 4.0 / (A1 - A0) - 0.45


def torre(bozza):
    p, h = (2.4, 0.22) if bozza else (1.25, 0.105)
    bordi = [g % 360 for q in APERTE for g in q[:2]]
    aa = righe(0, 360, p, bordi)[:-1]
    zz = righe(ZC, CIMA, h, [z for q in APERTE for z in q[2:4]])
    vuoto = lambda a, z: not in_apertura(a, z)
    tela(TF, TR, aa, zz, pelle, vuoto, mesh)
    giri = [360 * i / (110 if bozza else 230) for i in range(110 if bozza else 230)]
    tela(SF, SR, giri, righe(SOTTO, ZC, 0.24 if bozza else 0.125, []), pelle, lambda a, z: not sotto_scala(a, z), mesh)
    tondo = lambda A, Z: raggio(Z)
    tela(TF, TR, [7.5 * i for i in range(48)], [ZC, 7.0, CIMA], tondo, lambda a, z: True, lontana)
    tela(SF, SR, [7.5 * i for i in range(48)], [SOTTO, 1.6, ZC], tondo, lambda a, z: True, lontana)
    urto(*guscio(24, [(RB + 0.10, SOTTO), (RT, ZC), (RT, CIMA + 0.02), (DENTRO, CIMA + 0.02), (DENTRO, ZT)], True))
    orlo(bozza)
    cordone(bozza)


def guscio(n, profilo, tappo=False):
    """un giro intero dal profilo (raggio, quota), da fuori in basso a dentro."""
    v = [T(360 * i / n, r, z) for i in range(n) for r, z in profilo]
    k = len(profilo)
    f = [[i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1] for i in range(n) for j in range(k - 1)]
    if tappo:
        v.append((0, 0, profilo[-1][1]))
        f += [[i * k + k - 1, (i + 1) % n * k + k - 1, n * k] for i in range(n)]
    return v, f


def orlo(bozza):
    """il parapetto in cima, annerito e sbrecciato, e la terrazza."""
    for n, metti in ((90 if bozza else 200, mesh), (48, lontana)):
        fine = metti is mesh
        v, f, m = [], [], []
        for i in range(n):
            g = 360 * i / n
            e = 0.022 * float(N1(g / 3.0, 1.0, 5.0)) + 0.016 * float(N2(g / 1.1, 2.0, 5.0)) - 0.03 * max(0.0, float(N3(g / 5.0, 4.0, 1.0)) - 0.45) if fine else 0.0
            v += [T(g, float(pelle(np.array(g), np.array(CIMA))) if fine else RT, CIMA), T(g, RT - 0.035, CIMA + 0.03 + e), T(g, DENTRO + 0.03, CIMA + 0.025 + e * 0.7), T(g, DENTRO, CIMA - 0.02), T(g, DENTRO - 0.01, ZT)]
        for i in range(n):
            k = (i + 1) % n
            for j in range(4):
                f.append([i * 5 + j, k * 5 + j, k * 5 + j + 1, i * 5 + j + 1])
                m.append(OR if j < 3 else CG)
        v.append((0, 0, ZT + 0.05))
        f += [[i * 5 + 4, (i + 1) % n * 5 + 4, n * 5] for i in range(n)]
        m += [TT] * n
        metti(v, f, m)


def cordone(bozza):
    """il toro fra scarpa e tamburo: si ferma contro la scala."""
    a0, a1 = 21.0, 346.3
    for n, giro, metti in ((60 if bozza else 170, 7, mesh), (40, 4, lontana)):
        v = []
        for i in range(n + 1):
            g = a0 + (a1 - a0) * i / n
            e = (0.010 * float(N1(g / 2.5, 7.0, 1.0)) + 0.010 * float(N2(g / 0.9, 7.0, 1.0))) if metti is mesh else 0.0
            z = 4.125 + 0.012 * float(N3(g / 9.0, 3.0, 1.0))
            for j in range(giro):
                t = math.pi * (j / (giro - 1) - 0.5)
                v.append(T(g, RT - 0.03 + (0.145 + e) * math.cos(t), z + (0.125 + e) * math.sin(t)))
        f = [[i * giro + j, (i + 1) * giro + j, (i + 1) * giro + j + 1, i * giro + j + 1] for i in range(n) for j in range(giro - 1)]
        f += [list(range(giro))[::-1] if False else list(range(giro)), [n * giro + j for j in range(giro)][::-1]]
        metti(v, f, [CO] * len(f))


def apri(q, fondo, spalle=CA, r0=None):
    """le spalle di un'apertura, dai bordi del muro fino al suo fondo piatto: rende i quattro angoli del fondo."""
    g0, g1, z0, z1, rientro = q
    a, b = T(g0, 1, 0), T(g1, 1, 0)
    m = np.array(T((g0 + g1) / 2, 1, 0)[:2])
    r = float(raggio(z0 + 0.5)) if r0 is None else r0
    p0, p1 = np.array(a[:2]) * r, np.array(b[:2]) * r
    i0, i1 = p0 - m * rientro, p1 - m * rientro
    nz = max(1, round((z1 - z0) / 0.5))
    bocca, fine = [], []
    for z in (z0, z1):
        bocca += [(*p0, z), (*p1, z)]
        fine += [(*i0, z), (*i1, z)]
    c = np.append((p0 + p1) / 2 - m * rientro / 2, (z0 + z1) / 2)
    v = bocca + fine
    f = [[0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    # la bocca è curva come il muro: due spicchi sopra e sotto chiudono fra la corda e l'arco
    kit.add(spalle, v, rivolte(v, f, c))
    for z in (z0, z1):
        n = 8
        arco = [T(g0 + (g1 - g0) * i / n, r + 0.004, z) for i in range(n + 1)]
        kit.add(spalle, arco, [list(range(n + 1))] if z == z0 else [list(range(n + 1))[::-1]])
        kit.add(spalle, arco, [list(range(n + 1))[::-1]] if z == z0 else [list(range(n + 1))])
    if fondo:
        kit.add(fondo, fine, rivolte(fine, [[0, 1, 3, 2]], np.append(m * 9, (z0 + z1) / 2)))
    return np.array(fine), m, nz


class Piano:
    """un piano di lavoro nel fondo di un'apertura: u lungo la larghezza (0-1 o metri), z, s verso fuori."""

    def __init__(self, q, sporge=0.0):
        g0, g1, z0, z1, rientro = q
        r = float(raggio(z0 + 0.5))
        self.m = np.array(T((g0 + g1) / 2, 1, 0)[:2])
        self.t = np.array([self.m[1] * -1, self.m[0]])
        a, b = np.array(T(g0, r, 0)[:2]), np.array(T(g1, r, 0)[:2])
        self.c, self.l = (a + b) / 2 - self.m * (rientro - sporge), float(np.linalg.norm(b - a)) / 2
        if np.dot(b - a, self.t) < 0:
            self.t = -self.t

    def __call__(self, u, z, s):
        p = self.c + self.t * u + self.m * s
        return (float(p[0]), float(p[1]), z)

    def scatola(self, mat, u0, u1, z0, z1, s0, s1, metti=None):
        v = [self(u, z, s) for s in (s0, s1) for z in (z0, z1) for u in (u0, u1)]
        f = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
        c = np.mean(v, 0)
        f = [q[::-1] for q in rivolte(v, f, c)]
        kit.add(mat, v, f[1:]) if metti is None else metti(v, f, [mat] * 6)


def aperture():
    # la porta: due ante verdi coi vetri in alto
    apri(PORTA, BU)
    q = Piano(PORTA)
    z0, z1, l = 4.27, PORTA[3], q.l
    q.scatola(CG, -l, l, 3.9, 4.25, 0.0, 0.40)
    q.scatola(VT, -l, -l + 0.07, z0, z1, 0.0, 0.07)
    q.scatola(VT, l - 0.07, l, z0, z1, 0.0, 0.07)
    q.scatola(VT, -l, l, z1 - 0.07, z1, 0.0, 0.07)
    for s in (-1, 1):
        a, b = sorted((s * 0.012, s * (l - 0.07)))
        for u0, u1, w0, w1 in ((a, a + 0.085, z0, z1 - 0.07), (b - 0.085, b, z0, z1 - 0.07), (a, b, z0, z0 + 0.12), (a, b, 5.52, 5.64), (a, b, z1 - 0.18, z1 - 0.07)):
            q.scatola(VT, u0, u1, w0, w1, 0.0, 0.05)
        q.scatola(VT, a + 0.08, b - 0.08, z0 + 0.1, 5.54, 0.0, 0.028)
        q.scatola(PV, a + 0.08, b - 0.08, 5.62, z1 - 0.17, 0.0, 0.022)
        q.scatola(VT, a + 0.08, b - 0.08, 6.06, 6.09, 0.0, 0.034)
    q.scatola(FE, 0.03, 0.055, 5.44, 5.60, 0.05, 0.075)
    tubo(TB, T(8.1, RT - 0.02, 6.77), T(8.1, RT + 0.14, 6.76), 0.05, 0.055, seg=8)           # il lumino accanto alla porta
    # le due finestrelle: a sinistra un buco nero, a destra il vetro con la cornice
    apri(FIN_S, BU, PI)
    apri(FIN_D, PV)
    q = Piano(FIN_D)
    a, b, l = FIN_D[2], FIN_D[3], q.l
    for u0, u1, w0, w1 in ((-l, -l + 0.055, a, b), (l - 0.055, l, a, b), (-l, l, a, a + 0.055), (-l, l, b - 0.055, b)):
        q.scatola(TB, u0, u1, w0, w1, 0.0, 0.05)
    # le persiane chiuse, di plastica chiara, con le fessure in alto; quella di dietro ha il telaio
    for w, telaio in ((P_DES, False), (P_SIN, False), (P_DIE, True)):
        apri(w, BU)
        q = Piano(w)
        a, b, l = w[2], w[3], q.l
        if telaio:
            for u0, u1, w0, w1 in ((-l + 0.01, -l + 0.075, a + 0.02, b - 0.01), (l - 0.075, l - 0.01, a + 0.02, b - 0.01), (-l + 0.01, l - 0.01, a + 0.02, a + 0.10), (-l + 0.01, l - 0.01, b - 0.08, b - 0.01), (-0.045, 0.045, a + 0.06, b - 0.05)):
                q.scatola(PC, u0, u1, w0, w1, 0.0, 0.115)
            for s in (-1, 1):
                u0, u1 = sorted((s * 0.05, s * (l - 0.08)))
                q.scatola(PC, u0 + 0.012, u1 - 0.012, a + 0.115, b - 0.095, 0.0, 0.065)
            q.scatola(CG, -l - 0.04, l + 0.04, a - 0.05, a + 0.012, 0.02, 0.13)
            continue
        for s in (-1, 1):
            u0, u1 = sorted((s * 0.007, s * (l - 0.032)))
            q.scatola(PC, u0, u1, a + 0.02, b - 0.038, 0.0, 0.085)
            c = (u0 + u1) / 2
            for riga, n in ((b - 0.17, 5), (b - 0.27, 3)):                                           # le fessure
                for i in range(n):
                    q.scatola(BU, c + (i - (n - 1) / 2) * 0.05 - 0.016, c + (i - (n - 1) / 2) * 0.05 + 0.016, riga, riga + 0.018, 0.084, 0.088)
            q.scatola(FE, s * (l + 0.10) - 0.025, s * (l + 0.10) + 0.025, a + 0.03, a + 0.09, 0.0, 0.13)       # i ferma-persiana
        q.scatola(CA, -l - 0.10, l + 0.10, a - 0.30, a + 0.005, -0.12, 0.155)                      # il davanzale
        q.scatola(CG, -l - 0.12, l + 0.12, a - 0.035, a + 0.012, -0.12, 0.175)
    for w in (P_DES, P_DIE, P_SIN):                         # da lontano: una faccia chiara
        q = Piano(w, w[4] + 0.03)
        lontana([q(-q.l, w[2], 0), q(q.l, w[2], 0), q(q.l, w[3], 0), q(-q.l, w[3], 0)], rivolte([q(-q.l, w[2], 0), q(q.l, w[2], 0), q(q.l, w[3], 0), q(-q.l, w[3], 0)], [[0, 1, 2, 3]], (*(q.m * 20), 6)), [PC])
    for w, m in ((PORTA, VT), (FIN_S, BU), (FIN_D, PV)):
        q = Piano(w, w[4] + 0.03)
        v = [q(-q.l, max(w[2], 4.25), 0), q(q.l, max(w[2], 4.25), 0), q(q.l, w[3], 0), q(-q.l, w[3], 0)]
        lontana(v, rivolte(v, [[0, 1, 2, 3]], (*(q.m * 20), 6)), [m])
    tubo(RU, T(251.2, RT - 0.05, 9.36), T(251.2, RT + 0.30, 9.31), 0.055, 0.06, seg=8)         # il doccione di ferro
    tubo(BU, T(251.2, RT + 0.295, 9.311), T(251.2, RT + 0.302, 9.31), 0.045, 0.045, seg=8)


# ---- la scala ----------------------------------------------------------------------------------------------------------------
def fuori(g, z):
    """raggio della faccia esterna del muro della scala."""
    return 6.17 + (4.87 - z) * 0.150


def capo(z):
    """il giro dove il muro della scala finisce, dalla parte sinistra della porta."""
    return math.degrees(math.asin((-1.15 - 0.05 * (4.87 - z)) / fuori(0, z)))


def scala(bozza):
    alto = lambda g: float(interp(g, ALTA))
    passo = (A1 - A0) / SCALINI
    # la faccia di fuori: liscia, ondulata a mano
    for n, r_, metti in ((26 if bozza else 60, 10 if bozza else 24, mesh), (12, 3, lontana), (10, 1, urto)):
        fine = metti is mesh
        v = []
        for i in range(n + 1):
            for j in range(r_ + 1):
                g = -11.0 + (A1 + 11.0) * i / n
                z = SOTTO + (alto(g) - SOTTO) * j / r_
                g = capo(z) + (A1 - capo(z)) * i / n
                z = SOTTO + (alto(g) - SOTTO) * j / r_
                e = 0.016 * float(N1(g / 7, z / 0.8, 11.0)) + 0.008 * float(N2(g / 2.4, z / 0.27, 11.0)) if fine and j < r_ else 0.0
                v.append(T(g, fuori(g, z) + e, z))
        f = [[i * (r_ + 1) + j, (i + 1) * (r_ + 1) + j, (i + 1) * (r_ + 1) + j + 1, i * (r_ + 1) + j + 1] for i in range(n) for j in range(r_)]
        metti(v, f, [MS] * len(f))
        # la cima del muretto e la sua faccia interna
        v = []
        for i in range(n + 1):
            g = capo(4.87) + (A1 - capo(4.87)) * i / n
            z = alto(g)
            r, w = fuori(g, z), z + (0.012 * float(N3(g / 1.5, 2.0, 2.0)) if fine else 0)
            giu = min(4.0, 4.0 - (g - A0) / passo * (4.0 / SCALINI)) - 0.32
            v += [T(g, r, z), T(g, r - 0.03, w + 0.022), T(g, r - 0.17, w + 0.022), T(g, r - 0.20, z), T(g, r - 0.20, giu)]
        f = [[i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1] for i in range(n) for j in range(4)]
        metti(v, f, ([OR, CG, CG, CA] if metti is not urto else [CA] * 4) * n)
    # il fianco a sinistra della porta: sale dritto fino al muretto del pianerottolo
    zz, k = [SOTTO + (4.87 - SOTTO) * i / 12 for i in range(13)], 4
    v = []
    for z in zz:
        x = -1.15 - 0.05 * (4.87 - z)
        r0, r1 = float(raggio(z)) - 0.05, fuori(0, z)
        d0, d1 = math.sqrt(r0 * r0 - x * x), math.sqrt(r1 * r1 - x * x)
        v += [(x, -(d0 + (d1 - d0) * i / k), z) for i in range(k + 1)]
    f = [[j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i] for j in range(12) for i in range(k)]
    f = rivolte(v, f, (-9, -5.5, 2))
    kit.add(CA, v, f)
    lontana(v, f, [CA] * len(f))
    urto(v, f)
    x, d0, d1 = -1.15, 4.86, 6.06
    q = [(x, -d0, 4.87), (x, -d1, 4.87), (x + 0.2, -d1, 4.89), (x + 0.2, -d0, 4.89), (x + 0.2, -d0, 3.9), (x + 0.2, -d1, 3.9)]
    for metti in (mesh, lontana, urto):
        metti(q, rivolte(q, [[0, 1, 2, 3]], (0, -5, 9)) + rivolte(q, [[3, 2, 5, 4]], (5, -5, 4.5)), [CG, CA])
    # il pianerottolo e gli scalini
    def gradone(ga, gb, z, sotto, mat):
        n = 3 if gb - ga < 5 else 6
        v = []
        for i in range(n + 1):
            g = ga + (gb - ga) * i / n
            v += [T(g, float(raggio(z)) - 0.06, z), T(g, fuori(g, alto(g)) - 0.19, z)]
        a, b = T(ga, float(raggio(z)) - 0.06, sotto), T(ga, fuori(ga, alto(ga)) - 0.19, sotto)
        f = [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(n)]
        kit.add(mat, v, rivolte(v, f, (0, -5.5, 30)))
        c, e = T(gb, float(raggio(z)) - 0.06, sotto), T(gb, fuori(gb, alto(gb)) - 0.19, sotto)
        w = [v[-2], v[-1], e, c]
        kit.add(CG, w, rivolte(w, [[0, 1, 2, 3]], T(gb + 30, 6, z)))
        lontana(v + [e, c], rivolte(v, f, (0, -5.5, 30)), [mat] * n)
        del a, b
    alza = 4.0 / SCALINI
    gradone(-11.0, A0, 4.0, 4.0 - alza - 0.02, CA)
    for i in range(SCALINI - 1):
        gradone(A0 + i * passo, A0 + (i + 1) * passo, 4.0 - (i + 1) * alza, 4.0 - (i + 2) * alza - 0.02, CA if i % 3 else CG)
    # la testata in basso
    z1 = alto(A1)
    v = [T(A1, fuori(A1, SOTTO), SOTTO), T(A1, fuori(A1, z1), z1), T(A1, fuori(A1, z1) - 0.2, z1), T(A1, fuori(A1, z1) - 0.2, SOTTO)]
    f = rivolte(v, [[0, 1, 2, 3]], T(A1 + 40, 6, 0))
    for metti in (mesh, lontana, urto):
        metti(v, f, [CA])
    # dove si cammina: il pianerottolo in piano e una rampa liscia sugli scalini
    g = [-11.0, -5, 0, A0] + [A0 + (A1 + 2 - A0) * i / 9 for i in range(1, 10)]
    v = [T(a, r, 4.0 if a <= A0 else 4.0 - (a - A0) * 4.02 / (A1 + 2 - A0)) for a in g for r in (4.6, 6.75)]
    urto(v, rivolte(v, [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(len(g) - 1)], (0, -5.5, 30)))
    cancello()


def cancello():
    """il cancelletto di rete in fondo alla scala, spalancato contro il muro, e il triangolo di rete sul muretto."""
    def rete(P, dentro, l, h, passo=0.075):
        u = passo
        while u < l:
            z0, z1 = dentro(u)
            if z1 - z0 > 0.03:
                kit.add(FE, [P(u - 0.0035, z0), P(u + 0.0035, z0), P(u + 0.0035, z1), P(u - 0.0035, z1)], [[0, 1, 2, 3], [3, 2, 1, 0]])
            u += passo
        z = passo
        while z < h:
            q = [i / 40 * l for i in range(41) if dentro(i / 40 * l)[0] <= z <= dentro(i / 40 * l)[1]]
            if len(q) > 1:
                kit.add(FE, [P(q[0], z - 0.0035), P(q[-1], z - 0.0035), P(q[-1], z + 0.0035), P(q[0], z + 0.0035)], [[0, 1, 2, 3], [3, 2, 1, 0]])
            z += passo
    # l'anta
    a, b = np.array([5.16, 3.02]), np.array([5.60, 1.92])
    l = float(np.linalg.norm(b - a))
    P = lambda u, z: (float(a[0] + (b - a)[0] * u / l), float(-(a[1] + (b - a)[1] * u / l)), z)
    z0, z1 = 0.10, 1.74
    rete(P, lambda u: (z0, z1), l, z1)
    for p, q in (((0, z0), (0, z1)), ((l, 0.0), (l, z1 + 0.03)), ((0, z1), (l, z1)), ((0, z0), (l, z0))):
        tubo(FE, P(*p), P(*q), 0.019, seg=4)
    c = P(-0.09, 0)
    tubo(FE, (c[0], c[1], -0.2), (c[0], c[1], 1.78), 0.022, seg=5)                               # il paletto dei cardini
    for z in (0.45, 1.5):
        tubo(RU, (c[0], c[1], z), P(0.02, z), 0.016, seg=4)
    # il paletto alto in capo al muretto, e il triangolo
    r = lambda g: fuori(g, float(interp(g, ALTA))) - 0.10
    p = T(A1 - 0.3, r(A1), 0)
    tubo(FE, (p[0], p[1], 0.5), (p[0], p[1], 2.05), 0.020, seg=5)
    g0, zt = 48.2, 1.45
    s = math.radians(A1 - 0.8 - g0) * r(55)
    Q = lambda u, z: T(g0 + (A1 - 0.8 - g0) * u / s, r(g0 + (A1 - 0.8 - g0) * u / s), z)
    sotto = lambda u: float(interp(g0 + (A1 - 0.8 - g0) * u / s, ALTA)) + 0.03
    rete(Q, lambda u: (sotto(u), zt), s, zt)
    for i in range(4):
        u, w = s * i / 4, s * (i + 1) / 4
        tubo(FE, Q(u, zt), Q(w, zt), 0.016, seg=4)
        tubo(FE, Q(u, sotto(u)), Q(w, sotto(w)), 0.016, seg=4)
    tubo(FE, Q(s, sotto(s)), Q(s, zt), 0.016, seg=4)


# ---- sul tetto ---------------------------------------------------------------------------------------------------------------
def tetto():
    """il casotto a spiovente sopra la scala interna con la porticina verde, il comignolo e uno sfiato."""
    d0, d1 = 2.89, 4.28
    p = [(-0.94, ZT), (-0.94, 11.57), (-0.42, 11.57), (1.42, 10.05), (1.98, ZT)]
    for metti in (mesh, lontana, urto):
        v = [(x, -d, z) for d in (d0, d1) for x, z in p]
        f = [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9]] + [[i, i + 1, i + 6, i + 5] for i in range(4)]
        metti(v, [q[::-1] for q in rivolte(v, f, (0.1, -3.6, 10.2))], [CA, CA, CG, CG, CG, CG])
    kit.box(CG, -1.0, -0.38, 11.55, 11.62, d0 - 0.05, d1 + 0.05)
    a, b = d0 + 0.31, d0 + 1.08
    kit.box(BU, -0.955, -0.93, ZT, 11.33, a - 0.03, b + 0.03)
    for i in range(4):                                      # la porticina di tavole
        w = (b - a) / 4
        kit.box(VT, -0.985, -0.95, ZT + 0.04, 11.30, a + i * w + 0.006, a + (i + 1) * w - 0.006)
    for z in (9.85, 10.95):
        kit.box(VT, -1.01, -0.98, z, z + 0.10, a + 0.02, b - 0.02)
    kit.box(FE, -1.03, -1.0, 10.40, 10.52, b - 0.12, b - 0.08)
    v = [(-0.96, -a, ZT + 0.06), (-0.96, -b, ZT + 0.06), (-0.96, -b, 11.30), (-0.96, -a, 11.30)]
    lontana(v, rivolte(v, [[0, 1, 2, 3]], (-20, -3.6, 10)), [VT])
    x, d, s = 2.42, -3.53, 0.20
    kit.box(CA, x - s, x + s, ZT, 10.32, d - s, d + s)
    kit.box(BU, x - s + 0.05, x + s - 0.05, 10.32, 10.44, d - s + 0.05, d + s - 0.05)
    for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        kit.box(CG, x + i * 0.17 - 0.035, x + i * 0.17 + 0.035, 10.30, 10.44, d + j * 0.17 - 0.035, d + j * 0.17 + 0.035)
    kit.prism(CG, [(x - 0.25, 10.43), (x + 0.25, 10.43), (x, 10.68)], d - 0.24, d + 0.24)
    v = [(x + i, -d + j, z) for z in (ZT, 10.55) for i, j in ((-s, -s), (s, -s), (s, s), (-s, s))]
    urto(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])
    tubo(TB, T(98, 4.05, ZT), T(98, 4.05, ZT + 0.42), 0.055, seg=8)
    tubo(TB, T(98, 4.05, ZT + 0.42), T(98, 4.05, ZT + 0.47), 0.085, seg=8)


# ---- il terreno attorno ------------------------------------------------------------------------------------------------------
VIA = [(1.5, 8.4), (-3.0, 11.2), (-9.0, 14.6), (-16.5, 17.6), (-24.0, 18.6), (-31.0, 18.2), (-35.0, 17.4)]        # il sentiero fino alla sterrata di Punta Pizzo
ALTRI = [[(1.0, -8.0), (2.2, -11.0), (2.0, -15.2)], [(8.2, 2.4), (11.0, 3.4), (15.0, 4.2)], [(3.0, 8.6), (6.5, 12.0), (8.0, 15.0)]]


def bordo(x, d):
    """metri dal bordo del terreno del modello: positivi dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    return np.maximum(14.4 - np.hypot(x, d) + 0.9 * N1(x / 4.0, d / 4.0, 71.0), 2.1 - distanza([VIA], x, d, False))


def quota(x, d):
    x, d = np.asarray(x, float), np.asarray(d, float)
    b = bordo(x, d)
    h = np.vectorize(ter, otypes=[float])(x, d) + 0.05 + 0.05 * np.abs(N1(x / 2.3, d / 2.3, 2.0)) + 0.025 * N2(x / 0.8, d / 0.8, 3.0)
    return h - 0.36 * liscio(1.3, 0.0, b)


def suolo(x, d):
    return max(ter(x, d), float(quota(x, d))) if float(bordo(x, d)) > 0.9 else ter(x, d)


def terra(x, d):
    """la terra battuta: l'anello che gira attorno alla torre e i sentieri. Positiva dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    r = np.hypot(x, d)
    anello = 0.75 - np.abs(r - 8.9) + 0.5 * liscio(2.0, 8.0, x)
    s = np.maximum(anello, np.maximum(1.05 - distanza([VIA], x, d, False), 0.55 - distanza(ALTRI, x, d, False)))
    return s + 0.40 * N1(x / 1.3, d / 1.3, 21.0) + 0.18 * N2(x / 0.45, d / 0.45, 21.0)


def scoglio(x, d):
    return 0.6 * N1(x / 1.9, d / 1.5, 41.0) + 0.8 * N2(x / 0.8, d / 0.7, 42.0) - 0.95 - 0.8 * liscio(9.5, 7.5, np.hypot(x, d))


def prato(bozza):
    p = 0.42
    X, D = np.meshgrid(np.arange(-37.8, 16.1, p), np.arange(-16.0, 21.1, p), indexing="ij")
    Z, B = quota(X, D), bordo(X, D)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    nx, nd = X.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(nd - 1), indexing="ij"))
    a, b, c, e = i * nd + j, (i + 1) * nd + j, (i + 1) * nd + j + 1, i * nd + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    q, k = v[t], B.reshape(-1)[t]
    t = t[(k.min(1) > 0.0) & (np.hypot(q[:, :, 0], q[:, :, 1]).max(1) > 5.3)]
    vu, tu = roccia.alleggerisci(v, t, 380)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 3500 if bozza else 7000)
    for s in (terra, scoglio):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], -v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    m = np.full(len(t), ER, object)
    m[scoglio(c[:, 0], -c[:, 1]) > 0] = RO
    m[terra(c[:, 0], -c[:, 1]) > 0] = PA
    pt.posa(v, t, m)


def libero(x, d, k=0.0):
    """fuori dalla torre e dalla scala, sul terreno del modello."""
    r, g = math.hypot(x, d), math.degrees(math.atan2(x, d))
    return r > (7.0 if -14 < g < 66 else 5.85) + k and float(bordo(x, d)) > 1.0


def cardo(caso, x, d, h):
    """un cardo coi capolini viola."""
    z = suolo(x, d) - 0.05
    for _ in range(caso.randint(3, 5)):
        g, l = caso.uniform(0, 6.3), h * caso.uniform(0.65, 1.0)
        c = (x + 0.30 * l * math.cos(g), -d + 0.30 * l * math.sin(g), z + l)
        m = (x + 0.10 * l * math.cos(g), -d + 0.10 * l * math.sin(g), z + l * 0.5)
        tubo(VF, (x, -d, z), m, 0.012, 0.010, seg=3)
        tubo(VF, m, c, 0.010, 0.007, seg=3)
        for i in range(6):                                  # le foglie spinose, più grandi in basso
            t, a = caso.uniform(0.05, 0.85), caso.uniform(0, 6.3)
            q = [x + (c[0] - x) * t, -d + (c[1] + d) * t, z + l * t]
            w = 0.20 * l * (1.15 - t)
            kit.add(caso.choice((VF, VO)), [(q[0] - 0.02 * math.sin(a), q[1] + 0.02 * math.cos(a), q[2]), (q[0] + 0.02 * math.sin(a), q[1] - 0.02 * math.cos(a), q[2]), (q[0] + w * math.cos(a), q[1] + w * math.sin(a), q[2] + 0.5 * w)], [[0, 1, 2], [2, 1, 0]])
        kit.ball(VF, *(c[0], c[2] - 0.01, -c[1]), 0.026, seg=6)
        kit.lathe(VL, c[0], -c[1], c[2], [(0.0, 0.016), (0.03, 0.034), (0.045, 0.026)], seg=6)


def campagna(m, bozza):
    caso, k = random.Random(12), 0.4 if bozza else 1.0
    polare = lambda g, r: (r * math.sin(math.radians(g)), r * math.cos(math.radians(g)))
    # l'erba alta e secca al piede del muro, con le macchie rosse e gialle
    for i in range(int(1500 * k)):
        g = caso.uniform(-180, 180)
        if 60 < g < 73:                                     # si passa verso la scala
            continue
        r = (6.95 if -14 < g < 61 else 5.80) + 1.5 * caso.random() ** 1.8
        x, d = polare(g, r)
        rosso = -120 < g < -40 or 150 < g or g < -150
        pt.ciuffo(caso, caso.choice((SE, SE, SE, VO, SM if rosso else SE)), x, -d, suolo(x, d), caso.uniform(0.28, 0.78) * (1.15 - 0.5 * (r - 5.8) / 2.6), 0.5, 9)
    for g, r, h in ((-49, 6.05, 0.85), (-46, 6.1, 1.0), (-52, 6.15, 0.75), (-17, 6.3, 1.15), (-15, 7.0, 0.8), (228, 6.1, 0.8), (250, 6.1, 0.95), (178, 6.05, 0.65), (174, 6.1, 0.7), (205, 6.1, 0.6), (112, 6.1, 0.5), (152, 6.1, 0.6)):       # i fusti verdi contro il muro
        x, d = polare(g, r)
        for _ in range(3):
            pt.ciuffo(caso, caso.choice((VF, VO)), x + caso.uniform(-0.15, 0.15), -d + caso.uniform(-0.15, 0.15), suolo(x, d), h, 0.25, 7)
    for _ in range(int(420 * k)):                           # i fiori gialli: fitti a sinistra della scala
        g = caso.gauss(-32, 7) if caso.random() < 0.55 else caso.uniform(-180, 180)
        x, d = polare(g, 6.0 + 1.3 * caso.random())
        if libero(x, d, -0.05) and not 60 < g < 73:
            z, a = suolo(x, d) + caso.uniform(0.22, 0.55), caso.uniform(0, 6.3)
            kit.add(GI, [(x + 0.04 * math.cos(a + q), -d + 0.04 * math.sin(a + q), z + 0.02 * math.sin(q)) for q in (0, 1.57, 3.14, 4.71)], [[0, 1, 2, 3], [3, 2, 1, 0]])
    for g, r, h in ((19.5, 7.25, 1.0), (21.5, 7.35, 0.9), (24, 7.2, 1.05), (26, 7.45, 0.8), (28.5, 7.3, 0.7), (-140, 6.7, 0.7)):
        cardo(caso, *polare(g, r), h)
    # la macchia: lentisco e cespugli bassi
    for i, (g, r, a, h) in enumerate(((-171, 12.6, 1.15, 1.0), (-158, 13.0, 0.8, 0.7), (-133, 12.4, 1.0, 0.8), (-112, 12.9, 0.9, 0.65), (-92, 12.6, 1.25, 1.05), (-70, 12.8, 0.8, 0.6), (-24, 12.9, 0.9, 0.7), (-8, 12.6, 0.7, 0.5), (12, 12.4, 0.85, 0.6), (47, 12.8, 1.1, 0.95), (58, 12.3, 0.6, 0.5), (92, 12.8, 1.0, 0.85), (112, 12.4, 0.8, 0.7), (131, 12.9, 1.2, 1.0),
                                                                       (152, 12.5, 0.7, 0.55), (-120, 10.9, 0.45, 0.35), (103, 11.0, 0.5, 0.4), (150, 11.2, 0.5, 0.35), (36, 11.4, 0.5, 0.4))):
        x, d = polare(g, r)
        if float(terra(x, d)) < -a * 0.5:
            tc.cespo(m, x, d, a, h, 70 + i, int(260 * a * k), z0=suolo(x, d) - 0.05)
            tc.cespo(m, x + 0.7 * a, d + 0.3 * a, a * 0.62, h * 0.66, 170 + i, int(170 * a * k), z0=suolo(x + 0.7 * a, d + 0.3 * a) - 0.05)
    for i, (x, d, a) in enumerate(((-13.0, 19.4, 0.55), (-20.2, 15.9, 0.6), (-27.4, 20.4, 0.5), (-31.5, 15.9, 0.5))):
        tc.cespo(m, x, d, a, a * 0.75, 300 + i, int(260 * a * k), z0=ter(x, d) - 0.05)
    for _ in range(int(1000 * k)):
        x, d = caso.uniform(-14, 14), caso.uniform(-14, 14)
        if libero(x, d, 1.0) and float(terra(x, d)) < -0.1:
            pt.ciuffo(caso, caso.choice((SE, SE, SE, VO, VF, SM)), x, -d, suolo(x, d), caso.uniform(0.14, 0.42), 0.5, 6)
    for _ in range(int(120 * k)):
        i = caso.randrange(len(VIA) - 1)
        t, s = caso.random(), caso.choice((-1, 1)) * caso.uniform(1.25, 1.9)
        (x0, y0), (x1, y1) = VIA[i], VIA[i + 1]
        l = math.hypot(x1 - x0, y1 - y0)
        x, d = x0 + (x1 - x0) * t - (y1 - y0) / l * s, y0 + (y1 - y0) * t + (x1 - x0) / l * s
        if libero(x, d, 1.0) and float(terra(x, d)) < 0.0:
            pt.ciuffo(caso, caso.choice((SE, SE, VO)), x, -d, suolo(x, d), caso.uniform(0.14, 0.36), 0.5, 6)
    for _ in range(int(420 * k)):                           # i sassi bianchi della murgia
        g, r = caso.uniform(-180, 180), 6.6 + 7.2 * caso.random() ** 0.6
        x, d = polare(g, r)
        if libero(x, d, 0.4) and (float(terra(x, d)) < 0.1 or caso.random() < 0.10):
            pt.sasso(caso, x, -d, suolo(x, d) + 0.015, 0.05 + 0.24 * caso.random() ** 2.2, caso.choice((BI, BI, BI, S2)), 0.8)
    for i, (g, r, a) in enumerate(((-178, 9.9, 0.5), (-166, 10.8, 0.65), (-60, 10.6, 0.55), (-45, 11.4, 0.7), (28, 10.8, 0.5), (75, 11.8, 0.55), (121, 10.4, 0.6), (165, 11.2, 0.75), (-104, 11.0, 0.5), (16, 6.95, 0.0))):
        x, d = polare(g, r)
        if a:
            tc.masso(RO, x, d, suolo(x, d) - 0.03, a, 400 + i, 0.30)


# ---- la pittura --------------------------------------------------------------------------------------------------------------
def dipingi(nome, a0, a1, z0, z1, w, h, r_=raggio, grigio=None, scala=False):
    """l'intonaco srotolato: calce, patina, colature, pietra scoperta, crepe e macchie ai posti del rilievo."""
    A, Z = np.meshgrid(a0 + (a1 - a0) * (np.arange(w) + 0.5) / w, z0 + (z1 - z0) * (np.arange(h) + 0.5) / h)
    a = np.radians(A)
    cx, cy = 5.5 * np.sin(a), 5.5 * np.cos(a)
    f = lambda N, l, lz=None, k=0.0: N(cx / l + k, cy / l, Z / (lz or l) + k)
    fitto = lambda k: 0.5 * f(N1, 0.42, 0.55, k) + 0.32 * f(N2, 0.16, 0.24, k) + 0.24 * f(N3, 0.065, 0.10, k) + 0.16 * f(N1, 0.03, 0.05, k)
    g = norma(A)
    q = interp(g, GRIGIO_S if grigio is None else grigio)
    bianco, patina, fondo, nero = (np.array(c) for c in ((0.795, 0.77, 0.715), (0.585, 0.57, 0.535), (0.665, 0.62, 0.545), (0.30, 0.28, 0.24)))
    larga = 0.5 + 0.5 * f(N2, 1.5, 1.2, 4.0)
    cola = 0.6 * f(N3, 0.20, 2.2, 6.0) + 0.4 * f(N1, 0.07, 1.0, 6.0)
    m = 0.62 * liscio(-0.46, 0.46, 0.8 * fitto(0.0) + 0.95 * (q - 0.50) + 0.34 * (larga - 0.5) + 0.26 * cola) + 0.38 * liscio(-0.12, 0.12, fitto(3.0) + 0.95 * (q - 0.52) + 0.20 * cola)
    m2 = liscio(-0.12, 0.22, fitto(9.0) + 0.75 * (q - 0.66) + 0.20 * f(N1, 1.1, 0.8, 7.0)) * 0.7
    t = bianco * (1 - m[..., None] * 0.92) + patina * m[..., None] * 0.92
    t = t * (1 - m2[..., None]) + fondo * m2[..., None]
    righe_ = 0.6 * f(N1, 0.11, 1.9, 3.0) + 0.4 * f(N2, 0.045, 0.9, 3.0)                                    # la calce data col pennello, le colature
    luce = 1 + 0.055 * righe_ + 0.045 * f(N3, 0.6, 0.45, 2.0) + 0.05 * f(N2, 0.028, 0.028, 5.0)
    luce -= 0.05 * liscio(0.42, 0.75, f(N1, 0.30, 0.055, 8.0)) * liscio(0.35, 0.6, q)                      # i corsi che si indovinano sotto la calce
    luce *= 1 - 0.22 * liscio(0.70, 0.90, f(N3, 0.045, 0.040, 12.0)) * liscio(-0.2, 0.3, f(N2, 0.5, 0.4, 13.0))                                           # i buchini
    t = t * luce[..., None]
    for poli, colore in ([] if scala else TOPPE):
        p = [((x - poli[0][0]) * math.pi / 180 * float(r_(z)), z) for x, z in poli]
        s = roccia.firma(p, norma(A - poli[0][0]) * math.pi / 180 * r_(Z), Z) + 0.05 * f(N1, 0.2) + 0.03 * f(N2, 0.07)
        k = liscio(0, 0.03, s)[..., None]
        t = t * (1 - k) + np.array(colore) * (1 + 0.05 * f(N1, 0.3, 0.3, 6.0) + 0.03 * f(N3, 0.04))[..., None] * k
        t *= (1 - 0.42 * liscio(0.030, 0.0, np.abs(s + 0.01)) * liscio(-0.35, 0.35, f(N2, 0.45, 0.45, 15.0) + 0.5 * f(N1, 0.15, 0.15, 15.0)))[..., None]
    if not scala:
        s, nuda, _ = caduto(A, Z)
        dz, dx = np.gradient(s)
        x = np.radians(g) * r_(Z)
        corso = np.floor(Z / 0.245)
        mezzo = (x / 0.50 + 0.5 * (corso % 2) + 0.23 * np.sin(corso * 12.9))
        giunto = np.minimum(np.abs((Z / 0.245) % 1 - 0.0), 1 - (Z / 0.245) % 1) * 0.245
        giunto = np.minimum(giunto, np.minimum(mezzo % 1, 1 - mezzo % 1) * 0.50) + 0.010 * f(N2, 0.10) + 0.006
        tono = 1 + 0.11 * np.sin(np.floor(mezzo) * 78.2 + corso * 37.7)
        conci = np.array(kit.COLORS[PI]) * (tono * (1 + 0.10 * f(N1, 0.14, 0.14, 2.0) + 0.09 * f(N3, 0.04, 0.04, 3.0)))[..., None]
        conci *= (1 - 0.52 * liscio(0.016, 0.004, giunto))[..., None]
        conci *= (1 - 0.36 * liscio(0.42, 0.72, f(N2, 0.05, 0.035, 5.0)))[..., None]                               # la pietra bucherellata
        ruvido = np.array((0.745, 0.71, 0.645)) * (1 + 0.13 * f(N2, 0.10, 0.07, 1.0) + 0.12 * f(N3, 0.04, 0.035, 1.0))[..., None]
        ruvido *= (1 - 0.40 * liscio(0.34, 0.70, f(N1, 0.055, 0.035, 9.0)))[..., None]
        ruvido *= (1 - 0.40 * liscio(0.014, 0.004, giunto) * liscio(-0.2, 0.3, f(N3, 0.7, 0.4, 6.0)))[..., None]
        k = liscio(0.0, 0.14, nuda - 0.5 + 0.62 * fitto(20.0))[..., None]
        sotto = ruvido * (1 - k) + conci * k
        k = liscio(-0.004, 0.008, s)[..., None]
        t = t * (1 - k) + sotto * k
        orlo_ = np.sqrt(dz ** 2 + dx ** 2) + 1e-6
        su, lato = -dz / orlo_, dx / orlo_
        t *= (1 - np.clip(0.62 * su + 0.30 * lato + 0.10, 0, 0.72) * liscio(0.034, 0.0, np.abs(s - 0.014)))[..., None]     # l'ombra sotto l'orlo che resta
        t *= (1 + 0.10 * liscio(0.02, 0.0, np.abs(s + 0.018)))[..., None]
    for c in ([] if scala else CREPE):
        p = [((x - c[0][0]) * math.pi / 180 * float(r_(z)), z) for x, z in c]
        s = distanza([p], norma(A - c[0][0]) * math.pi / 180 * r_(Z) + 0.03 * f(N1, 0.12), Z + 0.03 * f(N2, 0.12), False)
        t *= (1 - 0.70 * liscio(0.016 + 0.014 * np.clip(f(N3, 0.2), 0, 1), 0.004, s))[..., None]
    for x, z, l, alto, colore, forza in ([] if scala else MACCHIE):
        s = np.hypot(norma(A - x) / l, (Z - z) / alto) + 0.55 * fitto(x % 7)
        k = (forza * liscio(1.15, 0.65, s))[..., None]
        t = t * (1 - k) + np.array(colore) * (1 + 0.10 * f(N3, 0.05))[..., None] * k
    # il nero che scende dall'orlo, e lo sporco in basso
    giu = CIMA - Z
    lungo = 0.10 + (0.16 + 0.55 * interp(g, GRIGIO_T)) * np.clip(0.55 + 0.75 * f(N1, 0.35, 90.0, 1.0) + 0.45 * f(N2, 0.11, 90.0, 1.0), 0, 2)
    k = (0.85 * liscio(1.0, 0.15, giu / lungo + 0.35 * fitto(30.0)))[..., None]
    if grigio is not None:
        t = t * (1 - k) + nero * (1 + 0.15 * f(N3, 0.05))[..., None] * k
    k = (0.55 * liscio(0.75, 0.10, Z + 0.30 * fitto(40.0)))[..., None]
    t = t * (1 - k) + np.array((0.60, 0.52, 0.41)) * k
    if scala:                                               # il muro della scala: il rappezzo di cemento grigio e le macchie brune
        for poli, colore, forza in (([(14, 2.3), (19, 2.9), (27, 3.0), (25, 2.6), (34, 2.5), (43, 2.35), (38, 2.1), (30, 2.0), (26, 1.8), (20, 1.65), (10.5, 1.35), (13.5, 1.9)], (0.575, 0.575, 0.555), 0.75), ([(19, 2.4), (18, 3.0), (21, 3.35), (27, 3.4), (28, 3.0), (25.5, 2.55), (22, 2.45)], (0.64, 0.555, 0.43), 0.75), ([(30, 1.9), (36, 1.95), (44, 1.55), (47, 0.9), (38, 0.8), (31, 1.2)], (0.58, 0.545, 0.49), 0.55)):
            p = [((x - poli[0][0]) * math.pi / 180 * 6.4, z) for x, z in poli]
            s = roccia.firma(p, (A - poli[0][0]) * math.pi / 180 * 6.4, Z) + 0.16 * f(N1, 0.4) + 0.08 * f(N2, 0.12)
            k = (forza * liscio(-0.03, 0.09, s))[..., None]
            t = t * (1 - k) + np.array(colore) * (1 + 0.06 * f(N1, 0.3) + 0.05 * f(N3, 0.05))[..., None] * k
        s = distanza([[(25.3 * 0.1117, 1.85), (26.6 * 0.1117, 1.97), (28.5 * 0.1117, 2.0)]], A * 0.1117, Z, False)
        t *= (1 - 0.6 * liscio(0.030, 0.006, s + 0.03 * f(N2, 0.1)))[..., None]
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def calce(nome, grigio, n=256):
    """la stessa calce macchiata, a piastrella: spalle delle finestre, fianco della scala, casotto."""
    rng = np.random.default_rng(len(nome))
    m = np.clip(grigio + 0.15 * roccia.nuvole(rng, n, 6000) + 0.10 * roccia.nuvole(rng, n, 900) + 0.05 * roccia.nuvole(rng, n, 120), 0, 1)[..., None]
    t = np.array(kit.COLORS[CA]) * (1 - m) + np.array((0.585, 0.565, 0.525)) * m
    t *= (1 + 0.018 * roccia.nuvole(rng, n, 12) + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def terrazza():
    """il lastrico solare: bianco, con le ombre d'acqua più scure verso sinistra e dietro."""
    n = 512
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 10 - 5
    r = np.hypot(x, y)
    m = 0.6 * N1(x / 1.3, y / 1.3, 5.0) + 0.4 * N2(x / 0.4, y / 0.4, 5.0) + 0.2 * N3(x / 0.1, y / 0.1, 5.0)
    k = np.clip(0.20 + 0.45 * m + 0.35 * liscio(2.0, 4.8, r) * liscio(1.0, -3.5, x), 0, 0.75)[..., None]
    t = np.array(kit.COLORS[TT]) * (1 - k) + np.array((0.56, 0.54, 0.50)) * k
    t *= (1 + 0.05 * N3(x / 0.05, y / 0.05, 1.0) - 0.30 * liscio(4.72, 4.84, r))[..., None]
    return roccia.immagine(TT, t, os.path.join(kit.HERE, "textures"))


ZS0, ZS1, ZD1 = -0.55, 4.05, 10.10                          # quote delle tele: la scarpa e il tamburo
MS_A = (-14.0, 61.0)


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 1710, {CA: r(0.06, 0.012, 256), CG: r(0.10, 0.03, 256), CO: r(0.18, 0.04), OR: r(0.24, 0.05), PI: r(0.16, 0.06), BU: r(0.05, 0.0, 32), VT: r(0.16, 0.02), PV: r(0.10, 0.0, 32), PC: r(0.03, 0.0, 32), FE: r(0.20, 0.05), RU: r(0.25, 0.08), TB: r(0.05, 0.0, 32),
                                             ER: r(0.20, 0.07, 256), PA: r(0.09, 0.03, 256), RO: r(0.12, 0.07), BI: r(0.10, 0.03), S2: r(0.12, 0.04), VI: r(0.20, 0.05), VF: r(0.18, 0.0), VO: r(0.15, 0.0), SE: r(0.10, 0.0), SM: r(0.12, 0.0), GI: r(0.04, 0.0, 32), VL: r(0.08, 0.0, 32)})
    img[CA], img[CG] = calce(CA, 0.22), calce(CG, 0.62)
    if "bozza" in sys.argv and os.path.exists(os.path.join(kit.HERE, "textures", MS + ".png")) and "dipingi" not in sys.argv:
        import bpy
        return {**img, **{n: bpy.data.images.load(os.path.join(kit.HERE, "textures", n + ".png"), check_existing=True) for n in TELE + (TT,)}}
    img[TF] = dipingi(TF, -90, 90, ZC - 0.02, ZD1, 1024, 512, grigio=GRIGIO_T)
    img[TR] = dipingi(TR, 90, 270, ZC - 0.02, ZD1, 1024, 512, grigio=GRIGIO_T)
    img[SF] = dipingi(SF, -90, 90, ZS0, ZS1, 1024, 256)
    img[SR] = dipingi(SR, 90, 270, ZS0, ZS1, 1024, 256)
    img[MS] = dipingi(MS, *MS_A, SOTTO, 4.90, 512, 256, scala=True)
    img[TT] = terrazza()
    return img


def avvolgi(ob):
    """ogni tela torna al suo posto sul muro: u = giro, v = quota."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    dove = {TF: (-90, 90, ZC - 0.02, ZD1), TR: (90, 270, ZC - 0.02, ZD1), SF: (-90, 90, ZS0, ZS1), SR: (90, 270, ZS0, ZS1), MS: (*MS_A, SOTTO, 4.90)}
    for p in me.polygons:
        k = nomi[p.material_index]
        if k == TT:
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                uv[l].uv = (q.x / 10 + 0.5, -q.y / 10 + 0.5)
        elif k in dove:
            a0, a1, z0, z1 = dove[k]
            c = (a0 + a1) / 2
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                g = c + (math.degrees(math.atan2(q.x, -q.y)) - c + 180) % 360 - 180
                uv[l].uv = (min(max((g - a0) / (a1 - a0), 0.001), 0.999), min(max((q.z - z0) / (z1 - z0), 0.004), 0.996))


def main():
    import bpy
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

    class M:
        SE, CO, VI, VF = S2, BI, VI, VF
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    aperture()
    scala(bozza)
    tetto()
    prato(bozza)
    campagna(M, bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.55, ",".join(TELE + (CO, OR, TT, PC, VT, PV, FE, RU, TB, SE, SM, GI, VL, VO, BU, PI))
    ob["lod1_fermi"] = ",".join((ER, PA, RO, CA, CG))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
