"""
Torre Mozza (Ugento): la torre tonda a tronco di cono sul lungomare, con la porta in alto senza scala, un pezzo solo di parapetto rimasto sulle
mensole e il lato a tramontana sbrecciato, con la nicchia. Attorno il giardino rialzato, il vialetto ocra e il muretto verso il mare.

    blender -b Modelli/torremozza_torre.blend --python Modelli/torremozza_torre.py [-- bozza]
    blender -b Modelli/torremozza_torre.blend --python Tools/blender_landmark.py -- esporta

Misure lette su sette foto risolte tutte insieme e sulle foto aeree. Fonti e stime: Tools/sorgenti/torremozza_torre/LEGGIMI.md.
Coordinate della ricetta: x = est, y = nord, azimut in gradi veri (0 = nord, 90 = est), quota z dal piede della torre. Alla fine tutto sale di
RIALZO, perché il giardino sta più in alto della strada: lo zero del modello è il terreno del gioco.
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
from roccia import distanza, firma, liscio  # noqa: E402
from torresantemiliano_torre import Corsi  # noqa: E402

ID = "torremozza_torre"
p_ = "mozza_"
TA, TB = TELE = tuple(p_ + s for s in ("muro_levante", "muro_ponente"))
NU, CI, MR, CV, BU, LI, AR, CO, CF = (p_ + s for s in ("pietrame", "cima", "dentro", "cavita", "buio", "blocchi", "blocchi_rossi", "conci", "conci_scuri"))
TT, TM, TZ = (p_ + s for s in ("tetto", "tetto_muro", "terrazzo"))
S1, S2, S3, S4 = (p_ + s for s in ("sasso_chiaro", "sasso", "sasso_grigio", "sasso_rosso"))
PR, P2, PA, VL, CD, MU, CP, MA = (p_ + s for s in ("prato", "prato_verde", "terra", "vialetto", "cordolo", "muretto", "copertina", "marciapiede"))
VI, VF, VO, SE, SM, AG, AO, FI, FC, FE, LU = (p_ + s for s in ("foglie_scure", "foglie", "foglie_vive", "secco", "secco_rosso", "agave", "agave_orlo", "fico", "fico_chiaro", "ferro", "lampada"))
TR = p_ + "tronco"
kit.COLORS.update({TA: (0.8, 0.8, 0.8), TB: (0.8, 0.8, 0.8), NU: (0.595, 0.485, 0.39), CI: (0.625, 0.53, 0.43), MR: (0.40, 0.31, 0.255), CV: (0.62, 0.51, 0.395), AR: (0.69, 0.53, 0.405), BU: (0.075, 0.065, 0.055), LI: (0.68, 0.60, 0.505), CO: (0.625, 0.525, 0.42), CF: (0.49, 0.405, 0.325),
                   TT: (0.25, 0.215, 0.195), TM: (0.80, 0.725, 0.585), TZ: (0.80, 0.785, 0.745), S1: (0.69, 0.615, 0.52), S2: (0.61, 0.505, 0.405), S3: (0.53, 0.475, 0.41), S4: (0.595, 0.455, 0.355),
                   PR: (0.43, 0.395, 0.27), P2: (0.335, 0.36, 0.21), PA: (0.525, 0.385, 0.28), VL: (0.665, 0.475, 0.335), CD: (0.67, 0.64, 0.585), MU: (0.67, 0.60, 0.505), CP: (0.71, 0.655, 0.57), MA: (0.575, 0.56, 0.53),
                   VI: (0.165, 0.20, 0.11), VF: (0.27, 0.33, 0.165), VO: (0.39, 0.425, 0.20), SE: (0.70, 0.585, 0.335), SM: (0.40, 0.325, 0.185), AG: (0.33, 0.44, 0.33), AO: (0.70, 0.68, 0.40), FI: (0.31, 0.41, 0.22), FC: (0.40, 0.50, 0.26), FE: (0.165, 0.16, 0.16), LU: (0.80, 0.79, 0.74), TR: (0.40, 0.325, 0.255)})
kit.TILE.update({**{k: 1.0 for k in TELE + (VI, VF, VO, SE, SM, AG, AO, FI, FC, FE, LU, TR)}, NU: 2.4, CI: 2.4, MR: 1.8, CV: 2.0, AR: 1.6, BU: 1.7, LI: 1.6, CO: 1.6, CF: 1.6, TT: 2.0, TM: 2.5, TZ: 3.0, S1: 1.5, S2: 1.5, S3: 1.5, S4: 1.5,
                 PR: 4.0, P2: 4.0, PA: 4.0, VL: 3.0, CD: 2.0, MU: 2.0, CP: 2.0, MA: 3.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + TELE + (NU, CI, MR, CV, BU, PR, P2, PA, VL, MA)
SASSI = (S1, S2, S2, S2, S3, S4)

RIALZO = 0.85                                               # quanto il giardino sta sopra la strada
SOTTO, ALTO = -0.9, 10.35
Z0, Z1 = -0.35, 10.25                                       # le due tele srotolate: quota sotto e sopra
LATI = {TA: (-3, 183), TB: (177, 363)}                      # e da che azimut a che azimut (tre gradi in più per parte)
R = lambda z: 7.017 - 0.1685 * np.asarray(z, float)         # il tronco di cono: 14 m di diametro a terra, meno di 11 in cima
interp = lambda x, tab, k=1: np.interp(x, [t[0] for t in tab], [t[k] for t in tab])
N1, N2, N3 = roccia.Rumore(281), roccia.Rumore(282), roccia.Rumore(283)
_ter = tc.terreno(ID)
ter = lambda x, y: _ter(x, -y) - RIALZO

TERRAZZO = 8.95
# per ogni azimut: dove finisce la faccia del muro, poi raggio e quota dell'orlo in cima. Fra 265 e 17 la faccia è caduta e resta il pietrame in salita
ORLO = [(0, 7.62, 4.0, 9.62), (6, 7.64, 4.2, 9.6), (10.5, 7.70, 4.5, 9.58), (13, 8.05, 4.7, 9.55), (15, 8.60, 5.0, 9.5), (17, 9.0, 5.25, 9.45), (18.5, 9.35, 5.36, 9.45), (22, 9.5, 5.36, 9.6), (25, 9.62, 5.36, 9.68), (32, 9.58, 5.34, 9.62), (40, 9.62, 5.34, 9.68), (48, 9.72, 5.33, 9.78), (56, 9.82, 5.33, 9.88), (61, 9.98, 5.3, 10.02),
        (67, 9.96, 5.3, 10.0), (72, 9.80, 5.32, 9.85), (82, 9.62, 5.34, 9.68), (95, 9.44, 5.36, 9.5), (105, 9.5, 5.35, 9.56), (118, 9.66, 5.34, 9.72), (128, 9.72, 5.33, 9.78), (138, 9.62, 5.34, 9.68), (150, 9.5, 5.36, 9.55), (164, 9.46, 5.36, 9.5), (199, 9.42, 5.36, 9.46), (207, 9.3, 5.38, 9.36),
        (216, 9.24, 5.39, 9.3), (226, 9.30, 5.38, 9.36), (236, 9.50, 5.35, 9.56), (247, 9.62, 5.34, 9.68), (258, 9.70, 5.32, 9.74), (264.6, 9.66, 5.32, 9.7), (265.6, 7.95, 5.3, 9.3), (268, 7.85, 4.95, 9.4), (272, 7.8, 4.5, 9.42), (276, 7.8, 4.2, 9.45), (283, 7.75, 3.95, 9.42), (290, 7.7, 3.85, 9.4), (298, 7.65, 3.8, 9.45),
        (308, 7.6, 3.75, 9.55), (318, 7.6, 3.7, 9.66), (326, 7.55, 3.7, 9.73), (335, 7.55, 3.8, 9.68), (345, 7.58, 3.85, 9.68), (352, 7.6, 3.9, 9.66), (360, 7.62, 4.0, 9.62)]
NICCHIA = (346.5, 0.62, 7.58, 8.12, 0.60, 4.28)             # azimut, mezza luce, piano, imposta dell'arco, freccia, fino a che raggio entra
PORTA = (55.0, 0.475, 5.25, 7.60, 9.12)                     # azimut, mezza luce, soglia, sotto l'architrave, cima dell'incavo
FINESTRE = {"P": (100.0, 0.27, 7.46, 8.27), "T1": (149.2, 0.18, 5.39, 6.44), "T2": (140.0, 0.155, 5.40, 6.38), "W1": (228.3, 0.54, 5.56, 6.45), "W2": (274.5, 0.51, 5.46, 6.35)}
SPACCO = [(212.5, 9.4), (212, 8.2), (211, 7.2), (213, 6.4), (211, 5.5), (209.5, 4.4), (210, 3.6)]                                 # la fenditura piena di piante
MERLO = [(162.9, 168.6, 10.13), (168.6, 170.5, 10.33), (170.5, 172.7, 10.68), (172.7, 184.2, 10.95), (184.2, 190.9, 10.72), (190.9, 192.3, 10.31), (192.3, 198.8, 10.02)]
MENSOLE = (164.3, 168.5, 172.6, 176.3, 180.2, 184.1, 188.4)
TETTO = [(3.52, -3.34), (4.52, 1.56), (1.6, 2.06), (0.62, -3.04)]                        # la copertura nuova della scala, sul terrazzo

# il tono del muro (chiaro = 0.36 + 0.03 n, caldo = 0.022 n): righe ogni 0,8 m da terra, colonne ogni 10 gradi da nord
CHIARO = ("434210002100312320877367432236589651", "646441137634544546878656765557799883", "778784566755557775877666766688987975", "689884677866676885757687667777979765", "677763587856677884657666666578988565", "545763486756566786766675566466967555",
          "565974789656555566656363455467977455", "566755799746565564534265655555757455", "686863789745566565533333266555657577", "787856888755665456533022344244647777", "578665687755544356553020036322455410", "578666654565222222212033557213885424")
CALDO = ("577543455533455563556467677664655666", "454444555444344456555467555564555555", "343445554334333335555345666542366443", "443345554333223224554334665422365644", "334345643232222235655345665532466544", "334245644232223234555235665534465543",
         "433126632232224445556236776544465444", "544223411132223446667345776334464554", "544223232122222345667336667544455634", "312122322222123445577245777443344321", "421212223222334345556234465321222213", "331123433323333334544123464111011123")
CHIARO, CALDO = (np.array([[int(c) for c in r] for r in t], float) for t in (CHIARO, CALDO))
# le zone di blocchi squadrati chiari: azimut da, a, quota da, a, quanto tirano all'arancio
BLOCCHI = [(221.5, 232.5, 0.1, 4.7, 0.25), (257.0, 265.0, 4.3, 9.7, 0.55), (241.0, 250.0, 6.7, 8.0, 0.8), (317.5, 326.5, 3.4, 7.7, 0.0), (334.5, 351.0, 2.1, 6.2, 0.0), (196.5, 206.0, 0.8, 8.2, 0.35), (292.0, 303.5, 4.6, 7.7, 0.1), (17.5, 26.0, 0.8, 7.2, 0.0),
           (37.0, 45.5, 0.9, 6.5, 0.0), (120.5, 130.5, 1.0, 4.6, 0.0), (143.0, 150.5, 1.2, 4.6, 0.0), (99.0, 111.0, 1.2, 3.1, 0.0), (60.5, 66.0, 1.2, 6.4, 0.0), (280.0, 291.0, 1.4, 6.6, 0.0), (180.5, 188.0, 1.5, 8.2, 0.3), (88.0, 105.0, 8.3, 9.2, 0.0), (221.0, 236.0, 6.5, 7.4, 0.2)]
# dove la pietra è scoperta di sicuro (azimut, quota) e dove resta l'intonaco: contorni
SCOPERTE = [[(45.5, 0), (46, 5.2), (59, 5.2), (64, 5.0), (65, 3.0), (66, 0)], [(88, 2.0), (97, 1.8), (98, 6.4), (92, 6.8), (87, 5.0)], [(265.6, 6.7), (300, 6.9), (330, 6.4), (330, 8.0), (265.6, 8.2)], [(304, 1.5), (318, 1.8), (317, 7.4), (304, 7.4)], [(327, 1.6), (335, 2.4), (334, 7.6), (326.6, 7.5)],
            [(168, 1.8), (180, 1.8), (181, 9.0), (168, 9.0)], [(188, 1.6), (197, 1.6), (198, 7.8), (188, 7.0)], [(206, 5.2), (257, 5.0), (257, 9.6), (206, 9.6)], [(268, 2.6), (280, 3.0), (280, 5.4), (268, 5.3)], [(233, 1.5), (257, 1.2), (258, 4.8), (233, 5.0)], [(30, 1.6), (37, 1.2), (36, 4.6), (30, 4.8)]]
# i ciuffi sul muro: azimut, quota, raggio, secco
CIUFFI = [(113, 6.9, 0.22, 0), (109.5, 6.85, 0.12, 0), (100, 6.3, 0.26, 0), (92, 6.25, 0.24, 1), (93.5, 6.7, 0.12, 0), (99, 4.7, 0.10, 1), (91, 4.5, 0.13, 0), (109, 4.55, 0.15, 0), (110.5, 4.2, 0.13, 0), (122, 3.95, 0.13, 0), (119.5, 3.4, 0.13, 0), (79, 3.6, 0.13, 0), (82, 3.0, 0.12, 0), (80.5, 2.75, 0.14, 0),
          (72, 5.4, 0.14, 0), (73.5, 4.75, 0.08, 0), (58.3, 4.85, 0.17, 0), (116.5, 5.4, 0.28, 0), (113.5, 5.25, 0.15, 0), (34, 6.6, 0.18, 1), (33, 6.1, 0.22, 0), (38, 6.1, 0.14, 0), (38.5, 5.55, 0.14, 0), (34, 5.5, 0.12, 0), (28.8, 3.2, 0.10, 0), (107, 1.1, 0.10, 0), (131.8, 5.5, 0.07, 1), (129.5, 4.7, 0.06, 0),
          (212, 9.0, 0.42, 1), (211.5, 8.3, 0.40, 1), (210, 7.5, 0.42, 1), (212.8, 7.6, 0.36, 0), (208, 8.2, 0.20, 1), (214, 6.95, 0.34, 0), (211.5, 6.6, 0.26, 1), (217.5, 6.45, 0.20, 0), (212.5, 6.1, 0.30, 0), (215.8, 5.75, 0.15, 0), (211, 5.2, 0.32, 0), (209.5, 4.35, 0.36, 0), (208.4, 4.05, 0.22, 0),
          (216.3, 4.7, 0.18, 0), (217, 4.45, 0.07, 0), (216.3, 2.45, 0.10, 0), (216.8, 1.5, 0.16, 0), (211.8, 0.8, 0.09, 0), (213, 0.3, 0.22, 0), (337.5, 7.1, 0.17, 0), (354, 6.8, 0.18, 0), (342, 6.3, 0.16, 0), (351, 5.75, 0.20, 0), (339.5, 5.1, 0.13, 0), (227.5, 6.55, 0.10, 1)]


def C(az, r, z):
    a = math.radians(az)
    return (r * math.sin(a), r * math.cos(a), z)


def scarto(a, b=0.0):
    return (np.asarray(a, float) - b + 180) % 360 - 180


# ---- le pietre: lo stesso disegno per la forma e per la pittura --------------------------------------------------------------
GROSSE, PICCOLE = Corsi(25, 0.128, 0.27 * 3.3 / 6.2), Corsi(26, 0.090, 0.205 * 3.3 / 6.2)


def conci(A, Z, alto=0.345, largo=0.56):
    """blocchi squadrati a corsi regolari: metri dal giunto e tono."""
    j = np.floor(Z / alto).astype(int)
    n = round(2 * math.pi * 6.2 / largo)
    X = (np.asarray(A, float) % 360) / 360 * n + 0.5 * (j % 2) + 0.17 * np.sin(j * 2.3)
    i = np.floor(X).astype(int)
    e = np.minimum(np.minimum(X - i, 1 - X + i) * largo, np.minimum(Z / alto - j, 1 - Z / alto + j) * alto)
    s = np.sin(i % n * 12.9898 + j * 78.233) * 43758.5453
    return e, 2 * (s - np.floor(s)) - 1


def tabella(t, A, Z):
    """una tabella 12 x 36 (azimut, quota) letta con dolcezza fra una casella e l'altra."""
    x, y = (np.asarray(A, float) % 360) / 10, np.clip(np.asarray(Z, float) / 0.8, 0, 10.999)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (t[j, i % 36] * (1 - u) + t[j, (i + 1) % 36] * u) * (1 - v) + (t[j + 1, i % 36] * (1 - u) + t[j + 1, (i + 1) % 36] * u) * v


def muro(A, Z):
    """cosa c'è in ogni punto della faccia: pietra nuda (0-1), blocchi squadrati (0-1) e quanto arancio, metri dal giunto, tono, tinta, pietre grosse."""
    A, Z = np.broadcast_arrays(np.asarray(A, float) % 360, np.asarray(Z, float))
    a = np.radians(A)
    cx, cy = 6.2 * np.sin(a), 6.2 * np.cos(a)
    f = lambda N, l, lz, k=0.0: N(cx / l + k, cy / l, Z / lz + k)
    mosso = 0.50 * f(N1, 0.45, 0.95) + 0.42 * f(N2, 0.21, 0.24, 3.0) + 0.26 * f(N3, 0.09, 0.070, 5.0)
    am, zm = A + 2.0 * f(N1, 0.7, 0.55, 7.0) + 0.7 * f(N2, 0.2, 0.16, 7.0), Z + 0.12 * f(N2, 0.35, 0.4, 9.0)
    q = 0.40 + 0.075 * (tabella(CALDO, A, Z) - 4.0) - 0.045 * (tabella(CHIARO, A, Z) - 5.5)
    for poli in SCOPERTE:
        g0, r = poli[0][0], 0.108 * 0.95
        q = np.maximum(q, 0.95 * liscio(-0.30, 0.35, firma([((p - g0) * r, z) for p, z in poli], scarto(am, g0) * r, zm)))
    cima = interp(A, ORLO)
    q = np.maximum(q, liscio(1.05, 0.55, np.minimum(cima, 9.9) - Z + 0.25 * f(N1, 0.9, 0.6, 12.0)))
    q = np.where((A > 265) | (A < 20), np.maximum(q, liscio(0.9, 0.2, cima - Z)), q)
    blo, aran = np.zeros(A.shape), np.zeros(A.shape)
    for a0, a1, z0, z1, k in BLOCCHI:
        s = np.minimum(np.minimum(am - a0, a1 - am) * 0.108, np.minimum(zm - z0, z1 - zm))
        s = 0.88 * liscio(-0.06, 0.10, s + 0.20 * f(N2, 0.3, 0.35, 14.0) + 0.30 * np.minimum(f(N1, 0.8, 0.6, 15.0) + 0.15, 0))
        aran = np.where(s > blo, k, aran)
        blo = np.maximum(blo, s)
    s = q - 0.5 + 0.60 * mosso * liscio(1.0, 0.7, q) * liscio(0.0, 0.2, q)
    nuda, velo = liscio(-0.05, 0.07, s) * (1 - blo), liscio(-0.42, 0.24, s) * (1 - blo)
    grossa = liscio(8.9, 9.2, Z) + ((A > 45) & (A < 66) & (Z < 5.2)) + liscio(6.4, 6.8, Z) * ((A > 266) & (A < 330)) + 0.30 * f(N2, 0.5, 0.4, 8.0) > 0.42
    e, t, c = (np.where(grossa, p, w) for p, w in zip(GROSSE(A + 0.5 * f(N2, 0.25, 0.18, 1.0), Z + 0.035 * f(N1, 0.28, 0.22, 2.0)), PICCOLE(A + 0.33 * f(N2, 0.17, 0.12, 1.0), Z + 0.022 * f(N1, 0.18, 0.15, 2.0))))
    return nuda, velo, blo, aran, e, t, c, grossa, mosso


MAPPA = {}


def spacco(A, Z):
    """metri dal filo della fenditura."""
    return np.abs(scarto(A, np.interp(Z, [z for _, z in SPACCO[::-1]], [a for a, _ in SPACCO[::-1]]))) * 0.098


def rilievo(A, Z):
    """quanto la faccia sporge o rientra (metri), letto da una mappa fitta fatta una volta sola."""
    n, m = 3000, 900
    if not MAPPA:
        a, z = np.meshgrid((np.arange(n) + 0.5) / n * 360, SOTTO + (ALTO - SOTTO) * (np.arange(m) + 0.5) / m)
        nuda, _, blo, _, e, t, _, grossa, mosso = muro(a, z)
        gonfio = np.clip(e / np.where(grossa, 0.055, 0.036), 0, 1) ** 0.55
        pietra = np.where(grossa, 0.080, 0.036) * (gonfio - 0.72) + np.where(grossa, 0.024, 0.012) * t
        ec, tc_ = conci(a, z)
        r = pietra * nuda + (0.014 * mosso + 0.012) * (1 - nuda) * (1 - blo) + (0.022 * (np.clip(ec / 0.03, 0, 1) - 0.6) + 0.010 * tc_) * blo
        r -= 0.16 * liscio(0.16, 0.03, spacco(a, z) + 0.06 * mosso) * liscio(3.5, 4.3, z)
        r += 0.035 * ((a > 257) & (a < 265)) * (z > 6.3)
        MAPPA["r"] = r.astype(np.float32)
    i = np.floor((np.asarray(A) % 360) / 360 * n).astype(int) % n
    j = np.clip(((np.asarray(Z) - SOTTO) / (ALTO - SOTTO) * m).astype(int), 0, m - 1)
    return MAPPA["r"][j, i]


# ---- la massa ----------------------------------------------------------------------------------------------------------------
def cima(x, y):
    """la quota della torre in ogni punto della pianta: la faccia, il pietrame che sale all'orlo, il terrazzo dentro."""
    r, g = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 360
    zo, ro, zc = (interp(g, ORLO, k) for k in (1, 2, 3))
    fuori = R(zo)
    t = np.clip((fuori - r) / np.maximum(fuori - ro, 0.05), 0, 1)
    cavo = liscio(351, 354, (g + 180) % 360 + 180) * liscio(373, 369, (g + 180) % 360 + 180)      # accanto alla nicchia: un ripiano, poi la parete scavata
    sale = zo + (zc - zo) * (t * (1 - cavo) + liscio(0.42, 0.62, t) * (0.62 + 0.38 * t) * cavo)
    dentro = np.minimum(ro - 0.55, 4.25) + 0.12 * N1(x / 0.7, y / 0.7, 3.0)
    return np.where(r > dentro, sale, TERRAZZO + (zc - TERRAZZO) * liscio(dentro - 0.30, dentro, r))


def scatola(x, y, z, az, mezza, z0, z1, da, a=9.0):
    """positivo dentro un foro radiale: mezza luce, quote, da che raggio."""
    s, c = math.sin(math.radians(az)), math.cos(math.radians(az))
    t, r = x * c - y * s, x * s + y * c
    return np.minimum(np.minimum(mezza - np.abs(t), r - da), np.minimum(z - z0, z1 - z)), t, r


def vuoti(x, y, z):
    """porta, finestre e nicchia: positivo dove non c'è pietra."""
    az, m, z0, z1, z2 = PORTA
    v = scatola(x, y, z, az, m, z0, z1 + 0.02, 4.55)[0]
    v = np.maximum(v, scatola(x, y, z, az, m, z0, z2, float(R(8.0)) - 0.50)[0])
    for k, (a, m, z0, z1) in FINESTRE.items():              # dove ci sono gli stipiti a filo il foro è un dito più largo
        o = 0.0 if k[0] == "W" else 0.05
        v = np.maximum(v, scatola(x, y, z, a, m + o, z0 - o, z1 + o, float(R(z0)) - 1.05)[0])
    a, m, z0, zi, su, da = NICCHIA
    s, t, _ = scatola(x, y, z, a, m, z0, 9.9, da)
    arco = zi + su * np.sqrt(np.clip(1 - (t / m) ** 2, 0, 1))
    return np.maximum(v, np.minimum(s, arco - z))


def campo(p, fine=True):
    """il volume: positivo dentro la pietra."""
    x, z = np.arange(-7.4, 7.41, p), np.arange(SOTTO - 0.25, ALTO + 0.21, p)
    XX, YY = np.meshgrid(x, x, indexing="ij")
    RR, G = np.hypot(XX, YY), np.degrees(np.arctan2(XX, YY)) % 360
    f = (R(z)[None, None].astype(np.float32) - RR[..., None].astype(np.float32))
    if fine:
        i, j, k = np.nonzero(np.abs(f) < 0.32)
        f[i, j, k] += rilievo(G[i, j], z[k])
    alto = cima(XX, YY)
    pietre = liscio(TERRAZZO + 0.05, TERRAZZO + 0.35, alto)
    if fine:                                                # il pietrame scende a strati, corso per corso
        q = alto / 0.17 + 0.45 * N1(XX / 0.9, YY / 0.9, 5.0)
        lato = liscio(262, 268, G) + liscio(18, 14, G)
        alto = alto + 0.17 * (np.floor(q) + liscio(0.25, 0.95, q - np.floor(q)) - q) * lato * liscio(9.5, 9.2, alto)
    alto = alto + ((0.10 * N1(XX / 0.45, YY / 0.45, 1.0) + 0.09 * N2(XX / 0.19, YY / 0.19, 2.0)) * pietre if fine else 0)
    f = np.minimum(f, ((alto[..., None] - z[None, None]) * 0.66).astype(np.float32))
    i, j, k = np.nonzero((RR > 3.9)[..., None] & (z > 5.1)[None, None] & (f > -0.6))
    v = vuoti(x[i], x[j], z[k])
    f[i, j, k] = np.minimum(f[i, j, k], -v)
    return f, x, z


def che_pietra(c, n):
    """il materiale di ogni triangolo dal suo centro e dalla normale."""
    x, y, z = c.T
    r, g = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 360
    fuori = (n[:, 0] * x + n[:, 1] * y) / np.maximum(r, 1e-6)
    m = np.full(len(c), NU, object)
    alto = cima(x, y)
    m[(np.abs(alto - z) < 0.42) & (n[:, 2] > 0.5) & (z > 8.7)] = CI
    m[(z < TERRAZZO + 0.16) & (n[:, 2] > 0.8) & (r < 4.4)] = TZ
    v = vuoti(x, y, z) > -0.10
    porta = (np.abs(scarto(g, PORTA[0])) < 9) & v
    nicchia = (np.abs(scarto(g, NICCHIA[0])) < 14) & v
    faccia = (np.abs(r - R(z)) < 0.17) & (fuori > 0.25) & (z < interp(g, ORLO) + 0.06)
    m[faccia] = np.where(g[faccia] < 180, TA, TB)
    m[v & ~faccia] = BU
    m[porta & (r > 5.0) & (z > 5.4)] = LI
    m[porta & (r < 5.0)] = BU
    m[porta & (r > 5.0) & (z < 5.4)] = LI
    m[nicchia & ~faccia] = MR
    q = (g + 180) % 360 + 180
    m[(q > 352) & (q < 372) & (z > 7.45) & (z < 8.75) & (r < 5.75) & (r > 4.3) & ~nicchia & ~faccia] = CV      # la parete liscia scavata
    return m


def massa(p, tris, fine=True):
    f, x, z = campo(p, fine)
    v, q = roccia.superficie(f, x[0], x[0], z[0], p, p)
    pesi = None
    if fine and p < 0.1:                                    # più triangoli attorno ai fori e in cima
        pesi = np.clip(0.12 * liscio(8.9, 9.2, v[:, 2]) + 0.60 * liscio(-0.35, -0.12, vuoti(*v.T)) * (np.hypot(v[:, 0], v[:, 1]) > 4), 0, 0.85)
    v, t = roccia.alleggerisci(v, q, tris, pesi)
    c = v[t].mean(1)
    n = roccia.normali(v, t)
    su = (c[:, 2] > SOTTO - 0.1)
    return v, t[su], c[su], n[su]


def torre(bozza):
    v, t, c, n = massa(0.095 if bozza else 0.062, 60000 if bozza else 104000)
    m = che_pietra(c, n)
    pt.posa(v, t, m)
    print("pietre:", {k[len(p_):]: int((m == k).sum()) for k in sorted(set(m))})
    vl, tl, cl, nl = massa(0.19, 8200)
    pt.lontano(vl, tl, che_pietra(cl, nl))
    vu, tu, _, _ = massa(0.40, 1500, False)
    pt.solo_urto(vu, tu)
    caso, k = random.Random(8), 0.45 if bozza else 1.0
    su = t[(m == NU) & (c[:, 2] > 7.6)]
    print("sassi del pietrame:", pt.semina(caso, v, su, int(700 * k), 0.05, 0.135, (S2, S2, S3, S4, S2, S1), -0.12, 0.45))
    su = t[(m == CI) & (c[:, 2] > 9.1)]
    print("sassi in cima:", pt.semina(caso, v, su, int(420 * k), 0.05, 0.15, SASSI, 0.0, 0.55))


# ---- porta, finestre, parapetto, tetto ---------------------------------------------------------------------------------------
def spicchio(mat, a0, a1, r0, r1, z0, z1, d0=0.0, n=None):
    """un blocco curvo fra due azimut; d0 = quanto rientra in basso il lato fuori."""
    n = n or max(1, round((a1 - a0) / 3))
    v = [C(a0 + (a1 - a0) * i / n, r, z) for r, z in ((r0, z0), (r1 - d0, z0), (r1, z1), (r0, z1)) for i in range(n + 1)]
    q = n + 1
    f = [[s * q + i, s * q + i + 1, (s + 1) % 4 * q + i + 1, (s + 1) % 4 * q + i] for s in range(4) for i in range(n)]
    kit.add(mat, v, f + [[0, q, 2 * q, 3 * q], [q - 1, 4 * q - 1, 3 * q - 1, 2 * q - 1]])


def asse(az):
    """(t, r, z) -> mondo, per i pezzi dritti davanti a un foro: t a destra di chi guarda la torre da fuori verso azimut calanti."""
    s, c = math.sin(math.radians(az)), math.cos(math.radians(az))
    return lambda t, r, z: (t * c + r * s, -t * s + r * c, z)


def trave(mat, W, t0, t1, r0, r1, z0, z1, piu=0.0):
    """un blocco dritto (r1 può seguire la pendenza del muro); piu = quanto è più alto in mezzo (l'architrave a punta)."""
    if not piu:
        v = [W(t, r(z) if callable(r) else r, z) for t, r in ((t0, r0), (t1, r0), (t1, r1), (t0, r1)) for z in (z0, z1)]
        kit.add(mat, v, [[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6], [6, 7, 1, 0], [1, 7, 5, 3], [0, 2, 4, 6]])
        return
    k = [(t0, z0), (t1, z0), (t1, z1), ((t0 + t1) / 2, z1 + piu), (t0, z1)]
    v = [W(t, r, z) for r in (r0, r1) for t, z in k]
    kit.add(mat, v, [[4, 3, 2, 1, 0], [5, 6, 7, 8, 9]] + [[i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5] for i in range(5)])


def aperture():
    caso = random.Random(3)
    az, m, z0, z1, z2 = PORTA
    W, r = asse(az), lambda z: float(R(z))
    trave(LI, W, -m - 0.16, m + 0.14, r(z0) - 0.62, r(z0) + 0.05, z0 - 0.17, z0 + 0.012)                     # la soglia
    fondo = r(8.0) - 0.50
    for za, zb, fu in ((z1, 8.02, 0.10), (8.13, 8.46, 0.13), (8.47, 8.79, 0.05), (8.80, 9.14, 0.05)):        # gli architravi, uno sull'altro
        if za < 8.46:
            trave(LI, W, -m - 0.05, m + 0.05, fondo - 0.25, fondo + fu, za, zb)
        else:
            j = caso.uniform(-0.1, 0.12)
            trave(LI, W, -m - 0.05, j - 0.004, fondo - 0.25, fondo + fu, za, zb)
            trave(LI, W, j + 0.004, m + 0.05, fondo - 0.25, fondo + fu + 0.008, za, zb)
    trave(BU, W, -m, m, fondo - 0.3, fondo + 0.02, 8.0, 8.14)
    trave(BU, W, -m - 0.05, m + 0.05, 4.40, 4.62, z0 - 0.05, z1 + 0.1)                                       # il buio in fondo
    for z in np.arange(z0 + 0.02, z2, 0.34):                                                                # gli stipiti a blocchi
        for lato in (-1, 1):
            l = caso.uniform(0.20, 0.42)
            t0, t1 = sorted((lato * (m - 0.012), lato * (m + l)))
            trave(LI, W, t0, t1, fondo - 0.1, r(z + 0.17) + caso.uniform(-0.01, 0.03), z, min(z + 0.332, z2))
    for lato in (-1, 1):                                                                                    # i due battenti di ferro, bassi, aperti in fuori
        t, r0 = lato * (m - 0.02), r(z0) - 0.44
        u = lato * 0.10
        v = [W(t + a * u + s * 0.018, r0 + a * 0.80, z) for a in (0, 1) for s in (-1, 1) for z in (z0 + 0.04, z0 + 1.12)]
        kit.add(FE, v, [[0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6], [1, 3, 7, 5], [0, 4, 6, 2]])
        for h in (0.06, 0.55, 1.04):
            trave(FE, W, t - 0.03, t + 0.03, r0 - 0.03, r0 + 0.80, z0 + 0.04 + h, z0 + 0.07 + h)
    for k, (a, m, z0, z1) in FINESTRE.items():
        W, f = asse(a), r(z0)
        trave(BU, W, -m - 0.05, m + 0.05, f - 1.15, f - 0.92, z0 - 0.05, z1 + 0.05)
        if k == "W2":                                                                                       # l'architrave a punta di due conci
            for s in (-1, 1):
                q = [(0.004, z1), (m + 0.17, z1 - 0.01), (m + 0.17, z1 + 0.19), (0.004, z1 + 0.27)]
                v = [W(s * t, r(z1) + d, z) for d in (-0.28, 0.035) for t, z in q]
                kit.add(AR, v, [list(range(4))[::s], [7, 6, 5, 4][::s]] + [[i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4][::s] for i in range(4)])
        if k == "P":
            trave(LI, W, -m - 0.14, m + 0.14, f - 0.3, r(z1) + 0.02, z1, z1 + 0.16)
        if k in ("P", "T1", "T2"):                                                                          # gli stipiti a filo del muro
            for s in (-1, 1):
                t0, t1 = sorted((s * m, s * (m + 0.09)))
                trave(CO, W, t0, t1, f - 0.16, lambda z: r(z) + 0.012, z0 - 0.02, z1 + 0.02)
            trave(CO, W, -m - 0.09, m + 0.09, f - 0.16, lambda z: r(z) + 0.012, z0 - 0.09, z0)
            if k != "P":
                trave(CO, W, -m - 0.09, m + 0.09, f - 0.16, lambda z: r(z) + 0.012, z1, z1 + 0.10)
        if k in ("W1", "W2"):
            trave(LI, W, -m - 0.07, m + 0.07, f - 0.30, f + 0.025, z0 - 0.13, z0)
            for s in (-1, 1):
                t0, t1 = sorted((s * (m - 0.01), s * (m + 0.10)))
                trave(LI, W, t0, t1, f - 0.28, lambda z: r(z) + 0.014, z0, z1)


def parapetto():
    """l'unico pezzo di parapetto rimasto, verso il mare: mensole, archetti e blocchi consumati a gradoni."""
    caso = random.Random(17)
    r0, r1 = float(R(9.45)) - 0.42, float(R(9.2)) + 0.45
    for a in MENSOLE:
        for z0, z1, s in ((9.02, 9.17, 0.20), (9.17, 9.32, 0.34), (9.32, 9.47, 0.44)):
            m = 1.02 + caso.uniform(-0.1, 0.08)
            spicchio(CO, a - m, a + m, 5.2, float(R(9.2)) + s, z0, z1, 0.07, 1)
    spicchio(CF, 163.2, 190.6, 5.3, r1 - 0.10, 9.455, 9.50)
    z = 9.47
    corsi = [0.30, 0.30, 0.31, 0.29, 0.31]
    for k, h in enumerate(corsi):
        a = 162.9
        while a < 198.6:
            top = next(c for x0, x1, c in MERLO if x0 <= a + 0.01 < x1 or x1 == 198.8)
            fine = min(a + caso.uniform(3.6, 6.4), 198.8)
            for x0, x1, c in MERLO:                          # i gradoni cadono dove finisce un blocco
                if a + 0.5 < x1 < fine + 1.5 and abs(c - next((d for y0, _, d in MERLO if y0 == x1), c)) > 0.15 and z + h > min(c, next((d for y0, _, d in MERLO if y0 == x1), c)) - 0.1:
                    fine = x1
            z0, z1 = z, min(z + h, top)
            giu = a >= 190.8 and k == 0                      # a ponente resta solo la lastra alta, senza mensole sotto
            if z1 - z0 > 0.06 and not giu:
                s = caso.uniform(-0.02, 0.018)
                spicchio(CO if caso.random() < 0.72 else LI, a + 0.05, fine - 0.05, r0 if k < 2 else r0 + 0.10, r1 + s, z0 + 0.006, z1 - (0.0 if z1 == top else 0.006), caso.uniform(-0.01, 0.015))
            a = fine
        z += h
    spicchio(CF, 163.1, 190.7, r0 + 0.02, r1 - 0.03, 9.48, 9.98)                                             # il cuore, più scuro nei giunti
    spicchio(CF, 169.0, 190.3, r0 + 0.13, r1 - 0.03, 9.98, 10.30)
    spicchio(CF, 172.9, 190.3, r0 + 0.13, r1 - 0.03, 10.30, 10.62)
    spicchio(CF, 191.2, 198.4, r0 + 0.02, r1 - 0.03, 9.78, 9.96)
    spicchio(CF, 190.4, 198.0, 4.95, float(R(9.5)) + 0.07, 9.2, 9.80)
    for _ in range(46):                                                                                     # la cima consumata
        a = caso.uniform(163.5, 198)
        top = next(c for x0, x1, c in MERLO if x0 <= a < x1)
        x, y, z = C(a, caso.uniform(r0 + 0.15, r1 - 0.10), top)
        pt.sasso(caso, x, y, z, caso.uniform(0.05, 0.14), caso.choice((S1, S2, S2, S4)), 0.7)


def tetto():
    """la copertura nuova della scala: muri crema e una lastra piana scura."""
    cx, cy = (sum(p[i] for p in TETTO) / 4 for i in (0, 1))
    def giro(k):
        return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in TETTO]
    for mat, k, z0, z1 in ((TM, 0.90, TERRAZZO - 0.1, 10.24), (TT, 1.0, 10.22, 10.44)):
        g = giro(k)
        v = [(x, y, z) for z in (z0, z1) for x, y in g]
        kit.add(mat, v, [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)] + [[4, 5, 6, 7], [3, 2, 1, 0]])


# ---- le piante sul muro ------------------------------------------------------------------------------------------------------
def sul_muro(g, z, du, dz, fuori):
    r = float(R(z + dz))
    return C(g + math.degrees(du / r), r + fuori, z + dz)


def ciuffo_muro(caso, g, z, r, secco, foglie):
    """una pianta che esce dal giunto: massa scura e foglie (o rametti secchi) che ricadono."""
    n, giri = 8, []
    la, giu, r = caso.uniform(0.65, 1.2), caso.uniform(0.9, 1.6), r * 0.92
    verdi = caso.choice(((VF, VF, VI), (VI, VF, VF), (VI, VI, SM), (VI, VI, VF)))
    for f, o in ((0.95, -0.05), (0.78, 0.26), (0.40, 0.44)):
        giri += [sul_muro(g, z, la * r * f * caso.uniform(0.6, 1.1) * math.cos(2 * math.pi * i / n), r * f * caso.uniform(0.6, 1.05) * (giu if i > n / 2 else 0.8) * math.sin(2 * math.pi * i / n) - 0.14 * r * (o > 0), r * o) for i in range(n)]
    kit.add(VI, giri, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(2) for i in range(n)] + [list(range(3 * n - 1, 2 * n - 1, -1))])
    for _ in range(foglie):
        a, q = caso.uniform(0, 6.3), math.sqrt(caso.random()) * 1.12
        pu, pz, o = la * r * q * math.cos(a), r * q * math.sin(a) * (giu if math.sin(a) < 0 else 0.8) - 0.1 * r, r * 0.50 * (1 - 0.75 * q * q) + 0.015
        if secco:
            l, w = r * caso.uniform(0.35, 1.0), 0.007 + 0.010 * r
            p = [(pu - w, pz, o), (pu + w, pz, o), (pu + l * caso.uniform(-0.5, 0.5), pz + l * caso.uniform(-0.7, 0.9), max(0.02, o + l * caso.uniform(-0.1, 0.4)))]
            kit.add(caso.choice((SM, SM, VI, VF, VF)), [sul_muro(g, z, *s) for s in p], [[0, 1, 2], [2, 1, 0]])
            continue
        l, b, e = caso.uniform(0.045, 0.080) * (0.75 + 1.2 * r), caso.uniform(0, 6.3), caso.uniform(-0.2, 0.8)
        p = [(pu + l * (1.25 * i * math.cos(b) - j * math.sin(b)), pz + l * (1.25 * i * math.sin(b) + j * math.cos(b)), o + l * e * i) for i, j in ((1.2, 0), (0, 0.55), (-0.9, 0), (0, -0.55))]
        kit.add(caso.choice(verdi), [sul_muro(g, z, *s) for s in p], [[0, 1, 2, 3], [3, 2, 1, 0]])


def alto(x, y):
    return float(cima(np.array(float(x)), np.array(float(y))))


class _M:
    VI, VF = VI, VF


cesto = lambda x, y, r, h, seme, foglie, z0, scuro=None, chiaro=None: tc.cespo(_M, x, -y, r, h, seme, foglie, z0=z0, scuro=scuro, chiaro=chiaro)


def verde(bozza):
    caso, k = random.Random(21), 0.4 if bozza else 1.0
    for g, z, r, secco in CIUFFI:
        ciuffo_muro(caso, g, z, r, secco, int((26 + 210 * r) * k))
    for a, r, m, h in ((322, 5.2, 0.24, 0.26), (335, 4.6, 0.30, 0.30), (284, 5.15, 0.26, 0.30), (287, 5.25, 0.20, 0.20), (270, 5.3, 0.16, 0.18), (337, 4.9, 0.18, 0.2)):   # le piante nel pietrame
        x, y, _ = C(a, r, 0)
        cesto(x, y, m, h, int(a), int(150 * m * k) + 12, alto(x, y) - 0.05)
    for a0, a1, quanti, h0, h1 in ((104, 124, 70, 0.20, 0.52), (240, 252, 46, 0.18, 0.50), (205, 211, 26, 0.3, 0.6), (186, 191, 8, 0.12, 0.25), (281, 285, 26, 0.25, 0.55), (20, 260, 150, 0.08, 0.24)):              # l'erba secca in cima
        for _ in range(int(quanti * k)):
            x, y, _ = C(caso.uniform(a0, a1), caso.uniform(4.75, 5.25), 0)
            pt.ciuffo(caso, caso.choice((SE, SE, SM, SM, VO)), x, y, alto(x, y), caso.uniform(h0, h1), 0.30, 6)


# ---- il giardino -------------------------------------------------------------------------------------------------------------
MARE, LUNGO = 227.0, 137.0                                  # da che parte guarda il muretto, e la direzione del giardino
_s, _n = (tuple(f(math.radians(a)) for f in (math.sin, math.cos)) for a in (LUNGO, MARE))
sn = lambda x, y: (np.asarray(x) * _s[0] + np.asarray(y) * _s[1], np.asarray(x) * _n[0] + np.asarray(y) * _n[1])
xy = lambda s, n: (s * _s[0] + n * _n[0], s * _s[1] + n * _n[1])
FILO, CAPI = 8.72, (-12.6, 26.0)                            # il muretto: distanza dal centro, da dove a dove
# la striscia di giardino fra le due strade, dalla foto aerea (lungo, verso il mare): il lato di terra coi due capi, poi il filo del marciapiede
TERRA = [(-22.0, FILO), (-22.6, 2.0), (-22.4, -10.5), (-18.0, -14.3), (-14.0, -15.0), (-6.0, -15.1), (0.0, -14.9), (8.0, -13.6), (18.0, -12.0), (23.6, -11.4), (25.0, -8.6), (40.0, -4.4), (43.0, -1.0), (43.0, FILO)]
BASSO = (-16.0, 17.6)                                       # dove il giardino è retto dal muretto basso anche dal lato di terra
VIALE = [(-21.4, -13.0), (-19.0, -11.2), (-15.5, -10.3), (-9.5, -9.75), (-5.0, -9.35), (0.0, -9.2), (5.0, -9.3), (9.5, -9.55), (15.0, -9.9), (19.0, -10.2), (23.4, -10.6)]      # il vialetto dal lato di terra
GIRO = (6.6, 9.75)                                          # l'anello di ghiaia ocra attorno alla torre
PIANO = [(-23, -0.80), (-12.6, -0.60), (-9.2, -0.12), (-6, -0.03), (6, -0.03), (9.5, -0.10), (14, -0.24), (26, -0.56), (43, -0.86)]                       # la quota del giardino lungo l'asse


def viale(x, y):
    """metri dentro il vialetto: positivi sulla ghiaia."""
    s, n = sn(x, y)
    r = np.hypot(x, y)
    return np.maximum(0.95 - distanza([VIALE], s, n, False), np.minimum(GIRO[1] - r, FILO - 0.35 - n))


def bordo(x, y):
    """metri dal bordo del giardino: positivi dentro."""
    s, n = sn(x, y)
    return firma(TERRA, s, n)


def cimaz(s):
    """la cima del muretto verso il mare."""
    return np.interp(s, [-12.6, -9.8, 10.0, 26.0], [-0.66, -0.15, -0.15, -0.58])


def quota(x, y):
    """il giardino: in piano attorno alla torre, poi scende verso i capi e verso la strada di terra."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    s, n = sn(x, y)
    fondo = np.vectorize(ter, otypes=[float])(x, y)
    r = np.hypot(x, y)
    h = np.interp(s, *zip(*PIANO)) * liscio(6.5, 10.5, r)
    h = h + (0.05 * N1(x / 2.6, y / 2.6, 2.0) + 0.02 * N2(x / 0.9, y / 0.9, 3.0)) * liscio(0.1, -0.4, viale(x, y)) * liscio(7.4, 9.5, r)
    h = np.where((s > CAPI[0]) & (s < CAPI[1]) & (n > FILO - 0.9), np.minimum(h, cimaz(s) - 0.05), h)
    orlo = distanza([TERRA], s, n, False)
    regge = 0.30 * liscio(BASSO[0] - 1.5, BASSO[0], s) * liscio(BASSO[1] + 1.5, BASSO[1], s)
    h = fondo + 0.04 + regge + (h - fondo - 0.04 - regge) * liscio(0.0, 4.6, orlo)
    senza = liscio(1.0, 0.0, FILO - n) * np.maximum(liscio(CAPI[0] + 0.3, CAPI[0] - 0.6, s), liscio(CAPI[1] - 0.3, CAPI[1] + 0.6, s))
    return h * (1 - senza) + (fondo + 0.12) * senza


def suolo(x, y):
    return max(ter(x, y), float(quota(x, y))) if float(bordo(x, y)) > 0.5 else ter(x, y)


verdi = lambda x, y: N1(x / 1.9, y / 1.9, 61.0) + 0.55 * N2(x / 0.7, y / 0.7, 61.0) - 0.28
rossa = lambda x, y: N1(x / 2.4, y / 2.0, 41.0) + 0.55 * N2(x / 0.8, y / 0.8, 42.0) - 0.42


def giardino(bozza):
    p = 0.30                                                 # la griglia va lungo il giardino
    S, N = np.meshgrid(np.arange(-24.0, 44.1, p), np.arange(FILO - 0.05 - 82 * p, FILO, p), indexing="ij")
    X, Y = S * _s[0] + N * _n[0], S * _s[1] + N * _n[1]
    Z, B = quota(X, Y), bordo(X, Y)
    v = np.stack([X, Y, Z], 2).reshape(-1, 3)
    nx, ny = X.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"))
    a, b, c, e = i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    q, k = v[t], B.reshape(-1)[t]
    t = t[(k.max(1) > 0) & (np.hypot(q[:, :, 0], q[:, :, 1]).max(1) > 6.3)]
    v, t = roccia.taglia_su(v, t, bordo(v[:, 0], v[:, 1]), None, 0.04)                          # il bordo pulito, non a denti
    c = v[t].mean(1)
    t = t[bordo(c[:, 0], c[:, 1]) > 0]
    usati, t = np.unique(t, return_inverse=True)
    v, t = v[usati], t.reshape(-1, 3)
    vu, tu = roccia.alleggerisci(v, t, 900)
    pt.solo_urto(vu, tu)
    for quanti, metti in ((7500, pt.posa), (2300, pt.lontano)):                                   # da vicino, e più semplice da lontano
        w, u = roccia.alleggerisci(v, t, quanti)
        for f in (viale, verdi, rossa):
            w, u = roccia.taglia_su(w, u, f(w[:, 0], w[:, 1]), np.ones(len(u), bool), 0.03 if f is viale else 0.12)
        c = w[u].mean(1)
        x, y = c[:, 0], c[:, 1]
        m = np.full(len(u), PR, object)
        m[rossa(x, y) > 0] = PA
        m[verdi(x, y) > 0] = P2
        m[viale(x, y) > 0] = VL
        metti(w, u, m)


def striscia(mat, linea, largo, alto, sopra=0.03, giu=0.18):
    """un cordolo basso lungo una linea di punti (x, y), appoggiato al suolo."""
    for (x0, y0), (x1, y1) in zip(linea, linea[1:]):
        l = math.hypot(x1 - x0, y1 - y0)
        if l < 0.05:
            continue
        ux, uy = (x1 - x0) / l, (y1 - y0) / l
        v = []
        for x, y in ((x0, y0), (x1, y1)):
            z = suolo(x, y)
            v += [(x - uy * k * largo / 2, y + ux * k * largo / 2, h) for k, h in ((1, z - giu), (1, z + alto), (-1, z + alto), (-1, z - giu))]
        kit.add(mat, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 2, 1, 0], [4, 5, 6, 7]])


def cordoli():
    """i cordoli chiari: attorno all'anello dove tocca il prato, e ai lati del vialetto."""
    linea = []
    ds = lambda s, n: float(distanza([VIALE], np.array(float(s)), np.array(float(n)), False))
    for i in range(0, 361, 4):
        x, y, _ = C(i, GIRO[1] + 0.06, 0)
        s, n = sn(x, y)
        fuori = n < FILO - 0.5 and ds(s, n) > 1.0
        if fuori:
            linea.append((x, y))
        elif linea:
            striscia(CD, linea, 0.11, 0.045)
            linea = []
    if linea:
        striscia(CD, linea, 0.11, 0.045)
    P = [(s0 + (s1 - s0) * k / 4, n0 + (n1 - n0) * k / 4) for (s0, n0), (s1, n1) in zip(VIALE, VIALE[1:]) for k in range(4)] + [VIALE[-1]]
    for lato in (-1, 1):
        linea = []
        for i, (s, n) in enumerate(P):
            a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            x, y = xy(s - (b[1] - a[1]) / l * lato * 1.0, n + (b[0] - a[0]) / l * lato * 1.0)
            if math.hypot(x, y) > GIRO[1] + 0.1:
                linea.append((x, y))
            elif linea:
                striscia(CD, linea, 0.11, 0.045)
                linea = []
        striscia(CD, linea, 0.11, 0.045)


def muretto(sol):
    """il muretto che regge il giardino verso il mare con la copertina, quello basso dal lato di terra, il marciapiede coi lastroni."""
    caso = random.Random(31)

    def pezzo(p0, p1, dentro, fuori, z0, z1, giu, mat):
        """un pezzo di muro fra due punti (lungo, mare), con la cima che segue la pendenza."""
        l = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        ux, uy = (p1[0] - p0[0]) / l, (p1[1] - p0[1]) / l
        v = [(*xy(p[0] - uy * k, p[1] + ux * k), z) for p, zt in ((p0, z0), (p1, z1)) for k, z in ((dentro, zt - giu), (dentro, zt), (fuori, zt), (fuori, zt - giu))]
        kit.add(mat, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 2, 1, 0], [4, 5, 6, 7]])

    def fila(P, cima, w, urto=False):
        for (s0, n0), (s1, n1) in zip(P, P[1:]):
            l = math.hypot(s1 - s0, n1 - n0)
            k = 1 if urto else max(1, round(l / caso.uniform(0.95, 1.15)))
            for i in range(k):
                a, b = [(s0 + (s1 - s0) * t, n0 + (n1 - n0) * t) for t in ((i + 0.003) / k, (i + 0.997) / k)]
                za, zb = cima(*a), cima(*b)
                if urto:
                    pezzo(a, b, -w, w, za, zb, 1.2, MU)
                    continue
                pezzo(a, b, -w, w, za - 0.07, zb - 0.07, 0.95, MU)
                pezzo(a, b, -w - 0.035, w + 0.035, za, zb, 0.07, CP)
    mare = [(CAPI[0], FILO), (-9.8, FILO), (10.0, FILO), CAPI[1:] + (FILO,)]
    terra_ = [(BASSO[0], -14.65)] + [p for p in TERRA if BASSO[0] < p[0] < BASSO[1] and p[1] < 0] + [(BASSO[1], -12.06)]
    bassa = lambda s, n: ter(*xy(s, n)) + 0.40
    fila(mare, lambda s, n: float(cimaz(s)), 0.125)
    fila(terra_, bassa, 0.11)
    fuori = lambda s: FILO + 1.55 + 1.25 * float(liscio(-6.0, -3.0, s) * liscio(9.0, 6.0, s))                  # davanti alla torre il marciapiede si allarga
    S0, S1, Q = -22.0, 43.0, 52
    for i in range(Q):
        a, b = S0 + (S1 - S0) * i / Q, S0 + (S1 - S0) * (i + 1) / Q
        for mat, d, n0, n1, h in ((MA, 0.008, (FILO + 0.10,) * 2, (fuori(a), fuori(b)), 0.13), (CD, 0.004, (fuori(a), fuori(b)), (fuori(a) + 0.15, fuori(b) + 0.15), 0.145)):
            q = [xy(a + d, n0[0]), xy(b - d, n0[1]), xy(b - d, n1[1]), xy(a + d, n1[0])]
            v = [(x, y, ter(x, y) + z) for z in (-0.3, h) for x, y in q]
            kit.add(mat, v, [[7, 6, 5, 4], [6, 7, 3, 2], [7, 4, 0, 3], [5, 6, 2, 1]])

    def urto():
        fila(mare, lambda s, n: float(cimaz(s)), 0.15, True)
        fila(terra_, bassa, 0.14, True)
        for i in range(9):
            a, b = S0 + (S1 - S0) * i / 9, S0 + (S1 - S0) * (i + 1) / 9
            q = [xy(a, FILO + 0.05), xy(b, FILO + 0.05), xy(b, fuori(b) + 0.15), xy(a, fuori(a) + 0.15)]
            v = [(x, y, ter(x, y) + z) for z in (-0.3, 0.14) for x, y in q]
            kit.add(MU, v, [[7, 6, 5, 4], [1, 0, 4, 5], [6, 7, 3, 2], [7, 4, 0, 3], [5, 6, 2, 1]])
    tc.solo_urto(urto)


def pala(mat, base, az, su, l, w, sp=0.030):
    """una pala di fico d'India: ovale spesso; rende la punta."""
    n, c, s = 9, math.cos(az), math.sin(az)
    v = []
    for lato in (-1, 1):
        for i in range(n):
            a = 2 * math.pi * i / n
            t, k = l * (0.5 - 0.5 * math.cos(a)), w / 2 * math.sin(a) * (0.75 + 0.25 * (0.5 - 0.5 * math.cos(a)))
            v.append((base[0] + c * t * math.cos(su) - s * k + lato * sp / 2 * c * math.sin(su), base[1] + s * t * math.cos(su) + c * k + lato * sp / 2 * s * math.sin(su), base[2] + t * math.sin(su) - lato * sp / 2 * math.cos(su)))
    kit.add(mat, v, [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)])
    return (base[0] + c * l * 0.95 * math.cos(su), base[1] + s * l * 0.95 * math.cos(su), base[2] + l * 0.95 * math.sin(su))


def fico(caso, x, y, z, alto):
    vivi, quante = [((x + caso.uniform(-0.45, 0.45), y + caso.uniform(-0.45, 0.45), z - 0.08), caso.uniform(0, 6.3), caso.uniform(0.5, 1.3), 0) for _ in range(7)], 0
    while vivi and quante < 64:
        base, az, su, g = vivi.pop(0)
        quante += 1
        l = caso.uniform(0.25, 0.35)
        punta = pala(caso.choice((FI, FI, FC) if g < 2 else (FI, FC, FC)), base, az, su, l, l * caso.uniform(0.60, 0.74))
        if punta[2] - z < alto and g < 5:
            vivi += [(punta, az + caso.uniform(-1.5, 1.5) + (math.pi if caso.random() < 0.3 else 0), min(1.65, max(0.45, su + caso.uniform(-0.7, 0.45))), g + 1) for _ in range(caso.choice((1, 2, 2, 3) if g < 3 else (0, 1, 1, 2)))]


def agave(caso, x, y, z, r):
    """l'agave a righe: foglie a spada che si piegano, verdi con l'orlo giallo."""
    for i in range(26):
        a, su, l = 2.399 * i, 0.22 + 1.22 * i / 25, r * caso.uniform(0.85, 1.12)
        c, s, w, piega = math.cos(a), math.sin(a), r * 0.075, caso.uniform(0.1, 0.9) * (1 - i / 25)
        T, B = (0.02, 0.22, 0.45, 0.70, 1.0), (0.75, 0.9, 1.0, 0.75, 0.0)
        px = [l * t * math.cos(su) * (1 + 0.1 * piega * t) for t in T]
        pz = [l * (t * math.sin(su) - piega * 0.55 * t ** 3) for t in T]
        P = lambda j, k, h=0.0: (x + c * px[j] - s * w * B[j] * k, y + s * px[j] + c * w * B[j] * k, z + max(pz[j], 0.02) + h)
        for j in range(4):
            for k0, k1, h0, h1, mat in ((-1, -0.72, 0.028, 0.018, AO), (-0.72, 0.72, 0.018, 0.018, AG), (0.72, 1, 0.018, 0.028, AO)):
                q = [P(j, k0, h0 * B[j]), P(j, k1, h1 * B[j]), P(j + 1, k1, h1 * B[j + 1]), P(j + 1, k0, h0 * B[j + 1])]
                kit.add(mat, q, [[0, 3, 2, 1], [0, 1, 2, 3]] if j < 3 else [[0, 2, 1], [0, 1, 2]])


def palma_nana(caso, x, y, z, r):
    """il ciuffo di foglie rigide a ventaglio."""
    for i in range(20):
        a, su, l = 2.399 * i, 0.30 + 1.2 * i / 19, r * caso.uniform(0.8, 1.05)
        c, s = math.cos(a), math.sin(a)
        b = (x + c * l * 0.5 * math.cos(su), y + s * l * 0.5 * math.cos(su), z + l * 0.5 * math.sin(su))
        kit.add(VF, [(x, y, z), (x - s * 0.02, y + c * 0.02, z), (b[0] - s * 0.01, b[1] + c * 0.01, b[2]), b], [[0, 1, 2, 3], [3, 2, 1, 0]])
        for j in range(9):
            k = (j - 4) * 0.30
            t, w = l * (0.55 - 0.05 * abs(j - 4)), 0.018
            d = (c * math.cos(su) * math.cos(k) - s * math.sin(k), s * math.cos(su) * math.cos(k) + c * math.sin(k), math.sin(su) * math.cos(k))
            kit.add(VF if (i + j) % 3 else VO, [(b[0] + s * w, b[1] - c * w, b[2]), (b[0] - s * w, b[1] + c * w, b[2]), (b[0] + d[0] * t, b[1] + d[1] * t, b[2] + d[2] * t)], [[0, 1, 2], [2, 1, 0]])


def palma(caso, x, y, z):
    """la palma a ventaglio: tronco ruvido, chioma di foglie rigide che ricadono coi lembi."""
    n, giri = 9, []
    prof = [(-0.3, 0.30), (0.0, 0.31), (0.5, 0.24), (1.2, 0.22), (1.7, 0.25), (2.15, 0.27), (2.35, 0.16)]
    giri = [(x + r * math.cos(6.2832 * i / n), y + r * math.sin(6.2832 * i / n), z + h) for h, r in prof for i in range(n)]
    kit.add(TR, giri, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)])
    for i in range(70):                                      # i monconi delle foglie tagliate
        a, h = 2.399 * i, 1.0 + 1.25 * i / 70
        r, c, s = 0.23, math.cos(a), math.sin(a)
        kit.add(TR, [(x + c * r - s * 0.05, y + s * r + c * 0.05, z + h), (x + c * r + s * 0.05, y + s * r - c * 0.05, z + h), (x + c * (r + 0.13), y + s * (r + 0.13), z + h + 0.12)], [[0, 1, 2], [2, 1, 0]])
    for i in range(34):
        a, su, l = 2.399 * i, -0.55 + 1.95 * i / 33, caso.uniform(0.85, 1.05)
        c, s, e = math.cos(a), math.sin(a), math.sin(su)
        g = math.cos(su)
        b0 = (x + c * 0.1, y + s * 0.1, z + 2.2)
        b1 = (x + c * (0.1 + l * g), y + s * (0.1 + l * g), z + 2.2 + l * e)
        kit.add(VO, [(b0[0] - s * 0.018, b0[1] + c * 0.018, b0[2]), (b0[0] + s * 0.018, b0[1] - c * 0.018, b0[2]), (b1[0] + s * 0.012, b1[1] - c * 0.012, b1[2]), (b1[0] - s * 0.012, b1[1] + c * 0.012, b1[2])], [[0, 1, 2, 3], [3, 2, 1, 0]])
        col = VI if i < 9 and i % 3 == 0 else caso.choice((VF, VF, VO, VI))
        for j in range(17):                                  # i lembi del ventaglio
            k = (j - 8) * 0.205
            t = caso.uniform(0.62, 0.76) * (1 - 0.018 * (j - 8) ** 2 * 0.35)
            d = (c * g * math.cos(k) - s * math.sin(k), s * g * math.cos(k) + c * math.sin(k), e * math.cos(k))
            m = [b1[q] + d[q] * t * 0.55 for q in range(3)]
            p = (b1[0] + d[0] * t * 0.95, b1[1] + d[1] * t * 0.95, b1[2] + d[2] * t * 0.95 - t * caso.uniform(0.16, 0.34))
            w = (-(c * g * -math.sin(k) - s * math.cos(k)) * 0.034, -(s * g * -math.sin(k) + c * math.cos(k)) * 0.034, e * math.sin(k) * 0.034)
            kit.add(col, [b1, tuple(m[q] - w[q] for q in range(3)), tuple(m[q] + w[q] for q in range(3)), p], [[0, 1, 2], [2, 1, 0], [1, 3, 2], [2, 3, 1]])


def lampione(x, y, z, verso):
    """il palo del lungomare, col braccio corto e il faro piatto."""
    n = 8
    giri = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z + h) for h, r in ((-0.25, 0.085), (7.3, 0.045)) for i in range(n)]
    kit.add(FE, giri, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [list(range(n, 2 * n))])
    c, s = math.cos(verso), math.sin(verso)
    for mat, a, b, w, z0, z1 in ((FE, -0.04, 0.75, 0.03, 7.22, 7.29), (FE, 0.45, 1.05, 0.13, 7.27, 7.36), (LU, 0.50, 1.0, 0.10, 7.25, 7.272)):
        v = [(x + c * p - s * q, y + s * p + c * q, z + h) for h in (z0, z1) for p, q in ((a, -w), (b, -w), (b, w), (a, w))]
        kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def prato(bozza):
    caso, k = random.Random(12), 0.4 if bozza else 1.0
    qui = lambda s, n: (lambda x, y: (x, y, suolo(x, y)))(*xy(s, n))
    agave(caso, *qui(-10.9, 0.9), 1.02)
    agave(caso, *qui(-13.4, 2.4), 0.95)
    palma_nana(caso, *qui(-11.9, -5.6), 0.80)
    fico(caso, *qui(11.6, 6.3), 0.80)
    palma(caso, *qui(36.0, 4.4))
    for (x, y, z), r, h in ((qui(36.0, 4.4), 0.24, 2.3), (qui(-13.3, 9.9), 0.08, 3.0)):             # nel tronco e nel palo ci si sbatte
        tc.solo_urto(lambda: kit.add(MU, [(x + a * r, y + b * r, z + c) for c in (-0.2, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]))
    palma_nana(caso, *qui(37.0, -2.2), 1.15)
    agave(caso, *qui(40.2, -2.2), 0.95)
    palma_nana(caso, *qui(15.4, -6.9), 0.70)
    lampione(*qui(-13.3, 9.9), math.radians(90 - MARE))
    for i in range(int(620 * k)):                            # l'erba a cuscinetti
        s, n = caso.uniform(-22, 42), caso.uniform(-15, 9)
        x, y = xy(s, n)
        if float(bordo(x, y)) > 0.6 and float(viale(x, y)) < -0.12 and float(verdi(x, y)) > -0.12:
            r = caso.uniform(0.10, 0.27)
            z = suolo(x, y)
            for _ in range(int(5 + 26 * r)):
                a, q = caso.uniform(0, 6.3), r * math.sqrt(caso.random())
                l, b = caso.uniform(0.035, 0.07), caso.uniform(0, 6.3)
                cx, cy, h = x + q * math.cos(a), y + q * math.sin(a), z + 0.025 + 0.06 * caso.random()
                kit.add(caso.choice((VF, VF, VI, VO)), [(cx + l * math.cos(b + t), cy + l * math.sin(b + t), h + (0.03 if t in (0, 3.14) else 0)) for t in (0, 1.57, 3.14, 4.71)], [[0, 1, 2, 3], [3, 2, 1, 0]])
    for _ in range(int(2100 * k)):                           # l'erba bassa e secca
        x, y = xy(caso.uniform(-22, 42.5), caso.uniform(-15, 8.6))
        if float(bordo(x, y)) > 0.4 and float(viale(x, y)) < -0.12:
            pt.ciuffo(caso, caso.choice((SM, SM, VO, VF, VI)), x, y, suolo(x, y), caso.uniform(0.06, 0.16), 0.75, 7)
    for a, r0, m, h in ((50, 7.25, 0.42, 0.42), (56, 7.3, 0.50, 0.95), (46, 7.3, 0.34, 0.30), (71, 7.2, 0.24, 0.45), (84, 7.25, 0.34, 0.40), (96, 7.3, 0.42, 0.55), (103, 7.25, 0.34, 0.5), (110, 7.3, 0.44, 0.45), (115, 7.25, 0.30, 0.35), (167, 7.25, 0.30, 0.55), (165, 7.3, 0.18, 0.7),
                         (190, 7.2, 0.24, 0.18), (212, 7.2, 0.26, 0.5), (217, 7.25, 0.30, 0.28), (227, 7.3, 0.36, 0.25), (260, 7.2, 0.22, 0.25), (268, 7.2, 0.22, 0.38), (279, 7.2, 0.20, 0.18), (12, 7.25, 0.28, 0.35), (345, 7.2, 0.18, 0.15)):
        x, y, _ = C(a, r0, 0)
        for i in range(3):
            q, u = caso.uniform(0.35, 0.62), caso.uniform(-0.8, 0.8) * m
            px, py, _ = C(a + math.degrees(u / 7.2), r0 + caso.uniform(0, 0.10), 0)
            cesto(px, py, m * q, h * q * caso.uniform(0.8, 1.35), int(a * 3) + i, int(170 * m * k) + 8, suolo(px, py) - 0.05)
        for _ in range(int(60 * m * k) + 3):
            px, py, _ = C(a + math.degrees(caso.gauss(0, 0.55) * m / 7.2), r0 + caso.uniform(-0.15, 0.28), 0)
            pt.ciuffo(caso, caso.choice((VF, VF, VO, VI, SM)), px, py, suolo(px, py), h * caso.uniform(0.5, 1.15), 0.4, 6)
    for a in (293, 304, 297):                                # i rametti secchi appoggiati al muro
        for _ in range(int(14 * k)):
            x, y, _ = C(a + caso.uniform(-2, 2), 7.12, 0)
            pt.ciuffo(caso, SM, x, y, suolo(x, y), caso.uniform(0.4, 0.95), 0.35, 3)
    for _ in range(int(240 * k)):                            # erbacce e sassolini al piede
        x, y, _ = C(caso.uniform(0, 360), 7.02 + 0.45 * caso.random() ** 1.8, 0)
        if caso.random() < 0.6:
            pt.ciuffo(caso, caso.choice((VF, VO, SE, SM)), x, y, suolo(x, y), caso.uniform(0.07, 0.24), 0.4, 6)
        else:
            pt.sasso(caso, x, y, suolo(x, y) + 0.01, caso.uniform(0.03, 0.08), caso.choice(SASSI), 0.8)


# ---- la pittura --------------------------------------------------------------------------------------------------------------
def dipingi(nome, w=1024, h=1024):
    """la faccia del muro srotolata: resti d'intonaco grigio, pietrame rossiccio, blocchi chiari, giunti e colature ai posti letti sulle foto."""
    a0, a1 = LATI[nome]
    A, Z = np.meshgrid(a0 + (a1 - a0) * (np.arange(w) + 0.5) / w, Z0 + (Z1 - Z0) * (np.arange(h) + 0.5) / h)
    a, g = np.radians(A), A % 360
    cx, cy = 6.2 * np.sin(a), 6.2 * np.cos(a)
    f = lambda N, l, lz=None, k=0.0: N(cx / l + k, cy / l, Z / (lz or l) + k)
    nuda, velo, blo, aran, e, tono, tinta, grossa, mosso = muro(A, Z)
    ch, ca = tabella(CHIARO, A + 1.6 * f(N1, 0.6, 1.5, 51.0), Z + 0.2 * f(N2, 0.7, 0.7, 51.0)), tabella(CALDO, A, Z)
    luce = 0.592 + 0.0225 * (ch - 5.0)
    caldo = 0.022 * (ca - 4.0)
    # l'intonaco: grigio chiaro, ruvido, con le pietre che si indovinano sotto
    t = np.stack([luce * 1.085 + 0.30 * caldo, luce * 0.995, luce * 0.875 - 0.45 * caldo], -1)
    bianco = liscio(0.10, 0.60, f(N3, 0.75, 0.55, 13.0) + 0.45 * f(N1, 0.20, 0.15, 13.0) + 0.05 * (ch - 5))[..., None]
    t = t * (1 - 0.34 * bianco) + np.array((0.725, 0.695, 0.64)) * 0.34 * bianco
    gr = 1 + 0.075 * f(N2, 0.13, 0.09, 5.0) + 0.085 * f(N3, 0.055, 0.042, 6.0) + 0.05 * f(N1, 0.030, 0.026, 7.0)
    gr -= 0.22 * liscio(0.50, 0.80, f(N1, 0.062, 0.040, 15.0)) + 0.15 * liscio(0.45, 0.75, f(N2, 0.12, 0.040, 16.0))
    gr -= 0.12 * liscio(0.016, 0.003, e) * liscio(-0.45, 0.15, mosso)
    t = t * gr[..., None]
    # le pietre: brune e rossicce
    base = np.stack([luce * 1.00 + 0.25 * caldo, luce * 0.855 - 0.10 * caldo, luce * 0.705 - 0.30 * caldo], -1)
    s = base * (1 + 0.17 * tono + 0.07 * f(N2, 0.08, 0.06, 21.0) + 0.10 * f(N3, 0.036, 0.030, 22.0))[..., None]
    rosse = (tinta > 0.45)[..., None] * 0.26 * liscio(3.0, 6.0, ca)[..., None]
    s = s * (1 - rosse) + np.array((0.56, 0.415, 0.32)) * rosse
    largo = np.where(grossa, 0.026, 0.016)
    orlo = np.clip(e / largo + 0.30 * f(N2, 0.06, 0.06, 25.0), 0, 1)
    fondo = 0.52 + 0.30 * liscio(-0.10, 0.40, f(N3, 0.40, 0.22, 27.0) + 0.5 * f(N2, 0.12, 0.08, 27.0))
    s = s * (fondo + (1 - fondo) * orlo ** 0.7)[..., None]
    malta = (liscio(0.020, 0.0, e) * liscio(-0.10, 0.40, f(N1, 0.7, 0.5, 26.0)) * 0.80 * liscio(3.0, 5.5, ch))[..., None]
    s = s * (1 - malta) + np.array((0.71, 0.65, 0.565)) * malta
    # i blocchi squadrati, chiari o arancio
    ec, tc_ = conci(A, Z)
    b = np.stack([luce * 1.09 + 0.20 * caldo, luce * 0.965, luce * 0.805 - 0.30 * caldo], -1)
    b = b * (1 - 0.34 * aran[..., None]) + np.array((0.735, 0.55, 0.405)) * 0.34 * aran[..., None]
    b = b * (1 + 0.055 * tc_ + 0.06 * f(N2, 0.10, 0.07, 41.0) + 0.06 * f(N3, 0.04, 0.035, 42.0))[..., None] * (0.86 + 0.14 * np.clip(ec / 0.016 + 0.6 * f(N3, 0.3, 0.3, 43.0), 0, 1))[..., None]
    # sotto l'intonaco sottile si vedono le pietre: il passaggio è sfumato, a macchie
    v = np.clip(0.30 * liscio(-0.35, 0.35, f(N2, 0.30, 0.50, 45.0) + 0.6 * f(N3, 0.10, 0.10, 45.0)) + 0.62 * velo, 0, 0.80)[..., None]
    t = t * (1 - v) + (0.80 * s + 0.20 * t) * v
    n, q = 0.86 * nuda[..., None], blo[..., None]
    t = t * (1 - n) + s * n
    t = t * (1 - q) + b * q
    t = t * (1 - 0.13 * (4 * nuda * (1 - nuda)))[..., None]
    # le croste bianche che salgono fra le pietre rosse, le due righe orizzontali, la colatura sotto la fenditura
    rete = (liscio(0.30, 0.62, f(N1, 0.16, 0.30, 34.0) + 0.5 * f(N2, 0.07, 0.10, 34.0)) * np.maximum(liscio(262, 272, g) * liscio(312, 300, g) * liscio(5.6, 4.2, Z), liscio(162, 170, g) * liscio(216, 206, g) * liscio(1.0, 1.8, Z)) * (0.10 + 0.42 * liscio(0.030, 0.004, e)) * (1 - 0.8 * blo))[..., None]
    t = t * (1 - rete) + np.array((0.745, 0.705, 0.635)) * rete
    for g0, g1, z in ((111, 134, 1.95), (157, 168, 1.02), (95, 118, 1.88)):
        t = t * (1 - 0.42 * liscio(0.030, 0.008, np.abs(Z - z - 0.02 * np.sin(g * 0.4))) * liscio(g0, g0 + 2, g) * liscio(g1, g1 - 2, g))[..., None]
    cola = (liscio(4.0, 1.0, np.abs(g - 214)) * liscio(5.4, 4.0, Z) * liscio(0.2, 1.4, Z) * (0.55 + 0.45 * f(N1, 0.20, 1.2, 33.0)))[..., None] * 0.62
    t = t * (1 - cola) + np.array((0.775, 0.765, 0.735)) * cola
    nero = (liscio(0.55, 0.10, spacco(g, Z) + 0.12 * mosso) * liscio(3.4, 4.6, Z) * 0.50)[..., None]
    t = t * (1 - nero) + np.array((0.315, 0.30, 0.275)) * nero
    umido = (liscio(0.1, 0.7, f(N1, 0.45, 2.6, 36.0) + 0.4 * f(N2, 0.16, 1.0, 36.0)) * liscio(20, 40, g) * liscio(165, 140, g) * 0.16)[..., None]
    t = t * (1 - umido)                                                                       # le colature scure a levante
    piede = (0.42 * liscio(0.50, 0.02, Z + 0.25 * mosso))[..., None]
    t = t * (1 - piede) + np.array((0.52, 0.415, 0.315)) * piede
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 2910, {LI: r(0.13, 0.05), CV: r(0.13, 0.06), AR: r(0.13, 0.05), CO: r(0.15, 0.06), CF: r(0.16, 0.06), TT: r(0.06, 0.02), TM: r(0.05, 0.02), TZ: r(0.07, 0.03), S1: r(0.12, 0.05), S2: r(0.13, 0.05), S3: r(0.14, 0.05), S4: r(0.14, 0.05), PR: r(0.20, 0.08, 256), P2: r(0.22, 0.08, 256), PA: r(0.16, 0.06, 256), VL: r(0.13, 0.05, 256),
                                             CD: r(0.10, 0.04), MU: r(0.15, 0.06), CP: r(0.11, 0.04), MA: r(0.09, 0.03, 256), VI: r(0.20, 0.05), VF: r(0.18, 0.0), VO: r(0.15, 0.0), SE: r(0.10, 0.0), SM: r(0.12, 0.0), AG: r(0.10, 0.0), AO: r(0.08, 0.0), FI: r(0.10, 0.0), FC: r(0.10, 0.0), FE: r(0.05, 0.01), LU: r(0.03, 0.0, 32), TR: r(0.22, 0.05)})
    for n, corsi, riga, seme, fuga, var in ((NU, 12, 7, 42, 0.40, 0.17), (CI, 11, 7, 41, 0.38, 0.17), (MR, 13, 6, 43, 0.30, 0.13), (BU, 11, 7, 45, 0.45, 0.14)):
        img[n] = pt.texture(n, 256, corsi, riga, seme, fuga, var)
    if "bozza" in sys.argv and all(os.path.exists(os.path.join(kit.HERE, "textures", n + ".png")) for n in TELE) and "dipingi" not in sys.argv:
        import bpy
        return {**img, **{n: bpy.data.images.load(os.path.join(kit.HERE, "textures", n + ".png"), check_existing=True) for n in TELE}}
    for n in TELE:
        img[n] = dipingi(n)
    return img


def avvolgi(ob):
    """le due tele tornano al loro posto sul muro: u = azimut, v = quota."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    for p in me.polygons:
        k = nomi[p.material_index]
        if k in LATI:
            a0, a1 = LATI[k]
            c = (a0 + a1) / 2
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                g = c + (math.degrees(math.atan2(q.x, q.y)) - c + 180) % 360 - 180
                uv[l].uv = (min(max((g - a0) / (a1 - a0), 0.001), 0.999), min(max((q.z - Z0) / (Z1 - Z0), 0.001), 0.999))


def main():
    import bpy
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    aperture()
    parapetto()
    tetto()
    verde(bozza)
    giardino(bozza)
    cordoli()
    muretto(sol)
    prato(bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.40, ",".join(TELE + (NU, CI, MR, CV, BU, TZ, S1, S2, S3, S4, SE, SM, VO, PR, P2, PA, VL))
    ob["lod1_fermi"] = ",".join((MU, CP, CD, MA, CO, CF, LI, AR, TT, TM, FE, TR))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(ID)]:        # il giardino sta più in alto della strada
        for v in o.data.vertices:
            v.co.z += RIALZO
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
