"""
Monumento ai Caduti di Casarano, la "Vittoria Alata" (Renato Brozzi, 1927-1929), nella villetta di Piazza Garibaldi: tre gradini tondi, zoccolo a otto lati,
dado di marmo coi nomi, cippo di pietra chiara; davanti l'aquila di bronzo che stringe la lapide, in cima la Vittoria coi rami in mano.

    blender -b Modelli/casarano_caduti.blend --python Modelli/casarano_caduti.py [-- bozza] [-- pietra]
    blender -b Modelli/casarano_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme (Tools/sorgenti/casarano_caduti/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate come nelle misure: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda dal centro del cippo, in metri veri.
La Vittoria è ricalcata sulla foto c, l'aquila su una foto presa di fronte (funzione A). I nomi dei caduti sono righe che non si leggono.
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
from kit import box, lathe  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, catena, dipingi, foglia, gira, ingombro, patina, testa  # noqa: E402

ID = "casarano_caduti"
PI, GR, LA, NO, LE, BR, BS, BP, BF = "cas_pietra", "cas_gradini", "cas_marmo", "cas_nomi", "cas_lettere", "cas_bronzo", "cas_bronzo_scuro", "cas_foglie", "cas_bronzo_fondo"
kit.FLAT_SHEETS += (BP,)
kit.COLORS.update({PI: (0.800, 0.745, 0.640), GR: (0.660, 0.620, 0.545), LA: (0.850, 0.830, 0.780), NO: (0.850, 0.830, 0.780), LE: (0.190, 0.165, 0.140),
                   BR: (0.285, 0.245, 0.200), BS: (0.170, 0.145, 0.120), BP: (0.285, 0.262, 0.208), BF: (0.085, 0.072, 0.060)})
kit.TILE.update({PI: 2.6, GR: 2.4, LA: 1.8, NO: 1.27, BR: 2.2, BS: 2.2, BP: 1.6, LE: 0.8, BF: 0.8})
S = scultura.scolpisci
SX = (-1, 1)
_F, _A = Ricalco(ID, "c"), Ricalco(ID, "a")
PASSO = lambda py: float(np.interp(py, (750, 1020, 1668), (0.0, -0.09, -0.19)))                         # la figura si protende: i piedi stanno più indietro del petto
V = lambda px, py, d: _F.punto(px + 150, py + 150, d + PASSO(py))      # pixel del ritaglio C.png (150 px di margine), profondità in metri
Q = lambda px, py, d: _A.punto(px + 80, py + 40, d)                    # lo stesso sulla foto a, presa da sinistra
W = lambda pt, r0, r1=None: catena([V(*q) for q in pt], r0, r1)


def pila(mat, cx, cd, livelli):
    """blocco a pianta rettangolare fatto di livelli (z, mezza larghezza, mezza profondità), con asse in (cx, cd)."""
    v = [kit.P(cx + sx * a, z, cd + sd * b) for z, a, b in livelli for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(livelli)
    kit.add(mat, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


def otto(mat, livelli):
    """blocco a otto lati: livelli (z, mezza larghezza, mezza fronte)."""
    v = [kit.P(x, z, d) for z, a, b in livelli for x, d in ((-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b))]
    n = len(livelli)
    kit.add(mat, v, [[8 * i + k, 8 * i + (k + 1) % 8, 8 * i + 8 + (k + 1) % 8, 8 * i + 8 + k] for i in range(n - 1) for k in range(8)] + [list(range(8))[::-1], [8 * n - 8 + k for k in range(8)]])


# ---- pietra --------------------------------------------------------------------------------------------------------------
def pietra(sol):
    sol(True)
    for r, z in ((5.05, 0.14), (4.65, 0.28), (4.25, 0.42)):            # gradini tondi, col bordo appena smussato
        lathe(GR, 0, 0, 0, [(-0.10, r), (z - 0.015, r), (z, r - 0.015), (z + 0.001, 0.02)], seg=48)
    otto(PI, [(0.40, 2.40, 1.75), (0.735, 2.40, 1.75), (0.750, 2.385, 1.74), (1.135, 1.275, 1.245)])
    pila(LA, 0, 0, [(1.10, 1.265, 1.265), (1.690, 1.265, 1.265), (1.710, 1.245, 1.245)])
    # cippo: piede, fusto rastremato coi filari appena segnati, ultimo corso rientrato
    f = lambda z: 0.640 - (z - 1.70) * (0.640 - 0.530) / 4.41
    lv = [(1.70, f(1.70), f(1.70))]
    for z in (2.62, 3.10, 3.62, 4.12, 4.62, 5.12, 5.62):
        lv += [(z - 0.006, f(z), f(z)), (z, f(z) - 0.008, f(z) - 0.008), (z + 0.006, f(z), f(z))]
    pila(PI, 0, 0, lv + [(6.10, 0.530, 0.530), (6.11, 0.512, 0.512), (6.235, 0.512, 0.512)])
    for s in SX:                                                       # spalle ai lati: blocco smussato e, sopra, lastra di marmo
        v = [kit.P(s * x, z, d) for d in (-0.60, 0.60) for x, z in ((0.55, 1.70), (1.01, 1.70), (1.01, 2.25), (0.845, 2.63), (0.55, 2.63))]
        kit.add(PI, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5] for k in range(5)])
        v = [kit.P(s * x, z, e * d) for z, x, d in ((2.60, 0.795, 0.42), (4.115, 0.715, 0.40), (4.130, 0.700, 0.385)) for x, e in ((0.50, -1), (x, -1), (x, 1), (0.50, 1))]
        kit.add(LA, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in (0, 1) for k in range(4)] + [[3, 2, 1, 0], [8, 9, 10, 11]])
    box(PI, -0.570, 0.570, 1.70, 2.23, -0.98, 0.98)                    # basetta davanti (e dietro, stimata)
    box(LA, -0.610, 0.610, 2.23, 2.335, -0.95, 0.95)
    sol(False)
    for giro in (0, 1, 3):                                             # lastre coi nomi sul dado: davanti e ai lati
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[giro]
        for k in range(3):
            x0, x1, d = -1.19 + 0.80 * k, -0.41 + 0.80 * k, 1.277
            v = [kit.P(x * c + e * s, z, e * c - x * s) for e in (1.25, d) for x, z in ((x0, 1.165), (x1, 1.165), (x1, 1.665), (x0, 1.665))]
            kit.add(NO, v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    # lapide con la dedica: cima appena ad arco
    n = 9
    orlo = [(-0.390, 2.335), (0.390, 2.335)] + [(0.390 - 0.78 * k / (n - 1), 3.640 + 0.055 * math.sin(math.pi * k / (n - 1))) for k in range(n)]
    v = [kit.P(x, z, d) for d in (0.55, 0.800) for x, z in orlo]
    m = len(orlo)
    kit.add(LA, v, [list(range(m))[::-1], list(range(m, 2 * m))] + [[k, (k + 1) % m, m + (k + 1) % m, m + k] for k in range(m)])
    for testo, py, x0, x1, h in (("CASARANO", 452, 202, 496, 38), ("AI SUOI FIGLI", 528, 202, 496, 32), ("MORTI", 600, 278, 416, 31), ("PER LA PATRIA", 668, 202, 494, 31), ("MCMXV", 776, 212, 300, 19), ("MCMXVIII", 776, 366, 484, 19)):
        a, b = A(x0, py, 0), A(x1, py, 0)
        kit.inscription(testo, a[0], b[0], a[1], abs(A(345, py - h / 2, 0)[1] - A(345, py + h / 2, 0)[1]), 0.8015, LE, 2)
    box(BR, -0.470, 0.470, 6.235, 6.375, -0.470, 0.470)


# ---- aquila --------------------------------------------------------------------------------------------------------------
def _piano():
    """dalla foto dell'aquila (675x900) al piano della lapide: i quattro spigoli della lapide dicono come raddrizzarla."""
    M = []
    for (u, v), (x, z) in (((178, 292), (-0.39, 3.640)), ((522, 292), (0.39, 3.640)), ((503, 802), (0.39, 2.335)), ((189, 802), (-0.39, 2.335))):
        M += [[u, v, 1, 0, 0, 0, -u * x, -v * x, -x], [0, 0, 0, u, v, 1, -u * z, -v * z, -z]]
    return np.linalg.svd(np.array(M, float))[2][-1].reshape(3, 3)


_H = _piano()


def A(px, py, d):
    x, z, w = _H @ (px, py, 1.0)
    return x / w, z / w, d


def aquila():
    """l'aquila che abbraccia la lapide: ali chiuse ai lati fino in fondo, artigli sul bordo, testa voltata a destra col becco aperto."""
    ingombro(-0.70, 0.70, 2.34, 4.05, 0.5, 0.98)
    C = lambda pt, r0, r1=None: catena([A(*q) for q in pt], r0, r1)
    for s in SX:
        m = lambda x: x if s < 0 else 694 - x                          # ala destra = sinistra specchiata
        fondo, q = [], []
        for (y0, a0, b0), (y1, a1, b1) in zip(ORLO, ORLO[1:]):
            for k in range(4):
                t = k / 4
                y, a, b = y0 + (y1 - y0) * t, a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
                e = min(0.048, 0.010 + (b - a) * 0.0011)
                fondo += C([(m(a + 10), y, 0.665), (m((a + b) / 2), y, 0.800), (m(max(b - 26, (a + b) / 2)), y, 0.800)], e)
        posa(BS, S(f"aquila_fondo{s}", fondo, 0.0150, 1500, 2), 0, 0, 0)
        q += C([(m(172), 236, 0.80), (m(135), 208, 0.83), (m(95), 206, 0.83), (m(55), 238, 0.80), (m(32), 300, 0.75), (m(28), 370, 0.72)], 0.085, 0.070)      # spalla dell'ala
        for k in range(6):                                             # penne lunghe: partono a ventaglio e finiscono in punta
            u = k / 5
            q += C([(m(22 + 116 * u), 400 + 40 * u, 0.735 + 0.105 * u), (m(50 + 96 * u), 530 + 20 * u, 0.800 + 0.055 * u), (m(112 + 46 * u), 680 - 20 * u, 0.835 + 0.012 * u), (m(174), 790 - 62 * u, 0.830)], 0.034, 0.012)
        posa(BR, S(f"aquila_ala{s}", q, 0.0105, 4200, 0), 0, 0, 0)
        q = []
        for j in range(9):                                             # penne corte a squama
            y = 232 + 24 * j
            for k in range(7):
                x = 34 + 21 * k + 10 * (j % 2)
                if x < 168 - max(0, 3 - j) * 6 and x > 22 + max(0, 2 - j) * 22:
                    p, g = A(m(x), y, 0.822 + 0.060 * math.sin(math.pi * min(1, x / 170)) - 0.004 * j), A(m(x + 4), y + 24, 0.832 + 0.060 * math.sin(math.pi * min(1, x / 170)) - 0.004 * j)
                    q.append(("c", p, g, 0.029, 0.017))
        posa(BR, S(f"aquila_squame{s}", q, 0.0090, 3400, 0), 0, 0, 0)
        q = []
        for a, b, c, e in (((140, 268), (188, 262), (222, 292), 226), ((140, 296), (184, 296), (216, 322), 224), ((142, 326), (176, 330), (196, 346), 200)):
            q += C([(m(a[0]), a[1], 0.86), (m(b[0]), b[1], 0.905), (m(c[0]), c[1], 0.880)], 0.040, 0.030) + C([(m(c[0]), c[1], 0.880), (m(e), c[1] + 26, 0.835)], 0.026, 0.008)
        posa(BR, S(f"aquila_artigli{s}", q, 0.0085, 1500, 1), 0, 0, 0)
    q = C([(168, 232, 0.72), (260, 232, 0.76), (345, 236, 0.76), (440, 240, 0.76), (530, 240, 0.72)], 0.085)                      # petto dietro la lapide
    q += C([(262, 235, 0.78), (262, 175, 0.82), (290, 125, 0.88), (330, 95, 0.92)], 0.150, 0.125) + C([(330, 215, 0.76), (300, 170, 0.80)], 0.12)
    q += [("u", A(345, 96, 0.93), (0.150, 0.115, 0.115)), ("u", A(388, 92, 0.94), (0.110, 0.095, 0.095)), ("c", A(350, 66, 1.00), A(425, 80, 1.005), 0.040, 0.030), ("c", A(350, 66, 0.86), A(425, 80, 0.865), 0.040, 0.030)]
    q += C([(415, 92, 0.94), (452, 94, 0.94), (480, 106, 0.94), (493, 132, 0.94), (490, 163, 0.94)], 0.072, 0.012) + C([(372, 142, 0.94), (420, 160, 0.94), (468, 174, 0.94)], 0.050, 0.020)
    for k in range(17):                                                # piume del collo
        u = k / 16
        q += C([(300 + 50 * math.sin(2.6 * u), 62 + 120 * u, 0.985 - 0.02 * abs(u - .5)), (262 + 40 * math.sin(2.8 * u), 100 + 110 * u, 1.000 - 0.05 * u), (228 + 46 * u, 152 + 78 * u, 0.95 - 0.06 * u)], 0.018, 0.026)
    posa(BR, S("aquila_testa", q, 0.0110, 5200, 1), 0, 0, 0)
    for d in (1.030, 0.845):
        x, z, _ = A(384, 101, 0)
        posa(BF, S("aquila_occhio", [("u", (0, 0, 0), (0.024, 0.022, 0.012))], 0.005, 90, 1), x, z, d)


ORLO = ((232, 78, 165), (265, 34, 158), (330, 14, 166), (400, 20, 174), (470, 40, 178), (540, 66, 180), (610, 92, 182), (680, 122, 184), (740, 154, 186), (785, 182, 190))


# ---- Vittoria ------------------------------------------------------------------------------------------------------------
def vittoria():
    """alta 2,9 m (4 con le ali): braccio destro alzato con la palma, sinistro lungo il fianco col ramo di quercia, ali spiegate all'indietro."""
    ingombro(-0.36, 0.36, 6.37, 9.25, -0.30, 0.30)
    u = lambda px, py, d, *r: ("u", V(px, py, d), r)
    c = lambda a, b, r0, r1: ("c", V(*a), V(*b), r0, r1)
    q = [u(488, 775, 0.00, 0.285, 0.400, 0.205), c((385, 690, 0.00), (605, 712, -0.02), 0.125, 0.120), u(480, 900, 0.00, 0.262, 0.260, 0.210), u(488, 1010, 0.00, 0.345, 0.270, 0.260), u(425, 748, 0.165, 0.125, 0.120, 0.105), u(560, 742, 0.160, 0.122, 0.118, 0.105)]
    q += [c((490, 700, 0.00), (487, 600, 0.05), 0.098, 0.088), c((404, 1050, 0.06), (424, 1335, 0.19), 0.200, 0.140), c((424, 1335, 0.19), (438, 1640, 0.10), 0.135, 0.095), c((534, 1050, 0.00), (528, 1200, 0.05), 0.178, 0.160), c((528, 1200, 0.05), (574, 1370, 0.08), 0.158, 0.148), c((572, 1370, 0.08), (536, 1640, 0.02), 0.145, 0.120)]
    q += [("t", V(478, 1080, -0.01), V(496, 1380, 0.0), 0.262, 0.205), ("t", V(496, 1370, 0.0), V(486, 1668, 0.0), 0.200, 0.180)]
    q += [c((548, 1330, 0.10), (560, 1420, 0.12), 0.140, 0.135), c((395, 1560, 0.10), (392, 1655, 0.12), 0.055, 0.062), c((600, 1580, 0.02), (582, 1650, 0.04), 0.062, 0.055)]
    sL, eL, mL = (358, 662, 0.05), (226, 522, 0.36), (238, 380, 0.46)
    sR, eR, mR = (612, 705, -0.02), (634, 895, -0.02), (636, 1050, 0.10)
    q += [c(sL, eL, 0.118, 0.092), c(eL, mL, 0.090, 0.058), u(*sL, 0.128, 0.125, 0.12), c(sR, eR, 0.112, 0.085), c(eR, mR, 0.084, 0.058)]
    q += [("t", (V(486, 1650, 0)[0], 6.60, V(486, 1650, 0)[2]), (V(486, 1650, 0)[0], 6.365, V(486, 1650, 0)[2]), 0.180, 0.200)]
    corpo = S("vittoria_corpo", q, 0.0205, 6500, 3)
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromPolygons([Vector(v) for v in corpo[0]], corpo[1])

    def posata(raggi, r0, r1):
        """piega larga e bassa appoggiata sul corpo; dove il raggio non lo incontra la piega finisce."""
        h = []
        for o, v in raggi:
            v = Vector(v).normalized()
            q = albero.ray_cast(Vector(o), v)[0]
            if q is not None:
                h.append(tuple(q + v * r0 * .35))
        return catena(h, r0 * 1.45, r1 * 1.45) if len(h) > 1 else []

    def fitti(pt, n=3):
        """punti in mezzo, perché la piega segua le curve del corpo."""
        return [tuple(np.array(a) + (np.array(b) - np.array(a)) * k / n) for a, b in zip(pt, pt[1:]) for k in range(n)] + [pt[-1]]

    occhio = _F.cam[4:7]
    P = lambda pt, r0, r1: posata([(occhio, np.array(V(x, y, 0.2)) - np.array(occhio)) for x, y in fitti(pt)], r0, r1)
    q = []
    # pieghe lette una per una sulla foto c (pixel): scollo e petto, cintura, sbuffo, orlo rimboccato, gonna
    for r0, r1, *pt in ((.017, .015, (387, 643), (437, 714), (508, 735), (558, 776)), (.019, .017, (408, 635), (483, 706), (541, 743), (606, 726)), (.013, .012, (376, 664), (420, 738), (480, 768), (530, 790)), (.012, .012, (618, 700), (612, 760), (590, 805)),
                        (.013, .013, (366, 700), (379, 768), (387, 836)), (.012, .013, (392, 735), (402, 780), (413, 838)), (.011, .014, (483, 801), (498, 838), (516, 876)), (.011, .013, (503, 805), (520, 842), (534, 882)), (.010, .013, (558, 801), (558, 884)), (.010, .012, (450, 800), (454, 860)), (.010, .012, (580, 806), (580, 886)),
                        (.017, .017, (328, 848), (370, 857), (416, 864), (500, 869), (541, 891), (596, 892)),
                        (.012, .015, (379, 876), (379, 955), (368, 1010)), (.012, .015, (404, 880), (408, 968), (392, 1020)), (.011, .013, (433, 880), (429, 940)), (.012, .018, (516, 922), (429, 993), (375, 1047)), (.013, .020, (549, 934), (483, 993), (392, 1062)), (.012, .018, (566, 951), (516, 1018), (462, 1052)),
                        (.012, .017, (591, 960), (562, 1022), (541, 1046)), (.011, .014, (470, 905), (440, 950), (400, 990)), (.012, .014, (352, 890), (346, 950), (334, 990)),
                        (.022, .028, (326, 1001), (371, 1055), (408, 1086), (466, 1057), (541, 1052), (600, 1060)), (.016, .020, (338, 990), (384, 1036), (420, 1062), (470, 1036)),
                        (.013, .018, (419, 1105), (398, 1230), (385, 1338), (388, 1450), (398, 1560), (375, 1684)), (.014, .020, (438, 1105), (420, 1240), (409, 1329), (402, 1449), (406, 1546), (388, 1684)), (.013, .018, (458, 1090), (440, 1240), (430, 1330), (419, 1425), (424, 1546), (410, 1684)),
                        (.015, .020, (477, 1080), (462, 1240), (455, 1320), (442, 1450), (445, 1546), (434, 1684)), (.020, .026, (532, 1075), (514, 1240), (507, 1320), (505, 1425), (500, 1546), (478, 1684)), (.012, .018, (505, 1085), (492, 1200), (484, 1300)), (.015, .022, (556, 1080), (560, 1220), (548, 1400), (549, 1522), (530, 1684)),
                        (.013, .019, (580, 1085), (576, 1305), (580, 1420), (582, 1530), (565, 1684)), (.014, .022, (598, 1130), (596, 1305), (610, 1400), (612, 1500), (598, 1600), (592, 1684)), (.012, .017, (526, 1330), (524, 1480), (512, 1684)), (.013, .018, (618, 1360), (628, 1440), (618, 1520), (626, 1590), (606, 1684))):
        q += P(pt, r0, r1)
    # dietro e di lato (stimato): cintura, orlo dello sbuffo e pieghe continuano attorno al corpo; angolo 0 = schiena, 90 = fianco sinistro
    def attorno(pt, r0, r1):
        raggi = []
        for py, a in fitti(pt, 2):
            c, v = np.array(V(486, py, 0.0)), np.array((math.sin(math.radians(a)), 0, -math.cos(math.radians(a))))
            raggi.append((tuple(c + v), tuple(-v)))
        return posata(raggi, r0, r1)
    q += attorno([(866 + (2 if a > 0 else -.15) * abs(a) * .1, a) for a in range(-96, 60, 12)], .017, .017) + attorno([(1046 + 7 * math.sin(a * .11) + max(0, -a - 40) * -.5, a) for a in range(-100, 72, 9)], .024, .024)
    for k in range(-7, 9):
        a = 11.5 * k + 3 * math.sin(2.3 * k)
        q += attorno([(1062, a), (1180, a + 2 * math.sin(k)), (1330, a + 5 * math.sin(1.7 * k)), (1500, a + 3 * math.sin(2.1 * k)), (1640, a + 4 * math.sin(k)), (1696, a + 5 * math.sin(k))], .016 + .006 * (k % 2), .025 + .006 * (k % 3 == 0))
        if k < 5:
            q += attorno([(882, a), (950, a + 4 * math.sin(1.3 * k)), (1035, a * .95 + 5 * math.sin(2.7 * k))], .011, .016)
        if -6 < k < 5:
            q += attorno([(700 + 3 * abs(k), a * .7), (780, a * .9 + 3 * math.sin(2 * k)), (858, a)], .013, .013)
    base, _, fondo = V(486, 1650, 0)
    for k in range(15):                                                # orlo che si allarga a terra
        t = math.pi * 2 * k / 15
        q.append(("u", (base + 0.190 * math.cos(t), 6.400 + 0.012 * math.sin(3 * k), fondo + 0.200 * math.sin(t)), (0.048 + 0.012 * math.sin(2.3 * k), 0.040, 0.048)))
    posa(BR, corpo, 0, 0, 0)
    posa(BR, S("vittoria_vesti", q, 0.0110, 16000, 1), 0, 0, 0)
    q = []                                                             # piedi e mani
    for x, d in ((404, .24), (508, .22)):
        a = V(x, 1668, d)
        q += [("u", (a[0], 6.415, a[2]), (.058, .042, .125))] + [("c", (a[0] - .040 + .020 * k, 6.402, a[2] + .09), (a[0] - .042 + .021 * k, 6.394, a[2] + .145 - .008 * abs(k - 1)), .018, .013) for k in range(5)]
    q += [c((238, 385, .46), (262, 328, .48), .056, .050), u(272, 318, .485, .062, .050, .042)]
    for k in range(4):
        q += W([(276 + 5 * k, 300 + 8 * k, .52 - .015 * k), (312 + 5 * k, 286 + 12 * k, .545 - .015 * k), (342 + 2 * k, 302 + 9 * k, .52), (336, 318 + 6 * k, .485)], .020, .014)
    q += W([(270, 335, .50), (300, 340, .53), (326, 330, .54)], .022, .017)
    q += [c((636, 1045, .10), (622, 1100, .15), .056, .048), u(618, 1108, .165, .052, .062, .045)]
    for k in range(4):
        q += W([(630 - 9 * k, 1112 + 5 * k, .19), (618 - 9 * k, 1140 + 5 * k, .215), (604 - 7 * k, 1138 + 4 * k, .20)], .018, .014)
    posa(BR, S("vittoria_mani", q, 0.0098, 3000, 1), 0, 0, 0)
    # testa, capelli mossi raccolti ai lati
    ce, gi, gu = V(486, 536, 0.085), 9, 9
    posa(BR, testa("folla_donna_03", 0.322, gi, gu, 0, 1800), *ce)
    q = [("u", (0, 0.062, -0.030), (0.152, 0.122, 0.155)), ("u", (0, 0.010, -0.085), (0.130, 0.118, 0.105)), ("u", (0, -0.030, -0.165), (0.080, 0.075, 0.065))]
    for l in SX:
        for k in range(7):
            t = k / 6
            q += catena([(l * 0.010, 0.152 - 0.058 * t, 0.098 - 0.03 * t), (l * (0.060 + 0.012 * t), 0.132 - 0.050 * t, 0.104 - 0.050 * t), (l * (0.118 + .010 * math.sin(3 * k)), 0.078 - 0.050 * t, 0.060 - 0.045 * t), (l * (0.166 - 0.01 * t), 0.018 - 0.045 * t, 0.012 - 0.050 * t),
                         (l * (0.128 - 0.02 * t), -0.030 - 0.02 * t, -0.055 - 0.03 * t), (l * 0.05, -0.035, -0.150)], 0.020, 0.023)
        q += [("u", (l * (0.158 + .012 * math.sin(2.2 * k)), 0.055 - 0.034 * k, 0.030 - .012 * k), (0.034, 0.028, 0.036)) for k in range(5)]
    posa(BR, gira(S("vittoria_capelli", q, 0.0092, 2800, 1), gi, gu), *ce, 0.95)
    ali()
    rami()


def lungo(pt, t):
    """punto a t (0-1) lungo una spezzata."""
    p = np.array(pt, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.array([np.interp(t * s[-1], s, p[:, k]) for k in range(3)])


def ali():
    """ogni ala: braccio (osso) da cui partono le penne fino all'orlo; prima la massa piena, poi penne lunghe e penne corte sopra, davanti e dietro."""
    osso = {-1: [V(420, 700, -.20), V(400, 590, -.24), V(345, 440, -.26), V(285, 300, -.28), V(205, 165, -.32), V(135, 82, -.38)],
            1: [V(585, 720, -.20), V(588, 600, -.24), V(620, 440, -.24), V(690, 330, -.24), V(765, 275, -.24), V(822, 262, -.26)]}
    orlo = {-1: [Q(446, 345, -.42), Q(432, 318, -.50), Q(412, 262, -.60), Q(384, 214, -.66), Q(356, 176, -.68), Q(338, 128, -.64), Q(334, 92, -.56), V(112, 74, -.44)],
            1: [V(662, 815, -.36), V(668, 720, -.50), V(705, 602, -.68), V(768, 540, -.84), V(856, 532, -.98), V(948, 526, -1.08), V(1046, 470, -1.12), V(980, 388, -.92), V(905, 318, -.62), V(832, 262, -.32)]}
    for s in SX:
        F = lambda t, u: (lambda a, b: a + (b - a) * u)(lungo(osso[s], 0.02 + 0.96 * min(1, max(0, t)) ** 0.9), lungo(orlo[s], min(1, max(0, t))))
        fondo = []
        for k in range(56):
            fondo += [("c", tuple(F(k / 55, .30 * i)), tuple(F(k / 55, .30 * i + .30)), .036 - .007 * i, .029 - .007 * i) for i in range(3)]
        posa(BS, S(f"vittoria_ala_fondo{s}", fondo, 0.0190, 1800, 2), 0, 0, 0)
        for g in SX:                                                   # davanti e dietro: penne lunghe, poi due file di penne corte
            for n, u0, u1, alto in ((19, .22, 1.03, .026), (23, .10, .56, .042), (25, .02, .32, .056)):
                for k in range(n):
                    penna(F, g, (k + .5) / n * (1 if u1 > 1 else .92), 1 / n, u0, u1 - (.03 * (k % 2) if u1 > 1 else 0), alto)
        posa(BR, S(f"vittoria_osso{s}", catena([tuple(p) for p in osso[s]], .076, .034), .016, 700, 1), 0, 0, 0)


def penna(F, g, t, dt, u0, u1, alto):
    """una penna a lama sulla pelle dell'ala F(t, u): larga quanto il suo posto, un orlo più alto dell'altro come le tegole, punta tonda. g = faccia davanti o dietro."""
    giri = []
    for u, w in ((0, .62), (.35, .64), (.70, .62), (.90, .46), (1.0, .14)):
        e = u0 + (u1 - u0) * u
        c, l, lungo_ = F(t, e), (F(t + .02, e) - F(t - .02, e)) / .04 * dt * w, F(t, e + .02) - F(t, e - .02)
        n = np.cross(l, lungo_)
        n = n / (np.linalg.norm(n) or 1)
        n = n * g
        h = alto * (1 - .35 * u) + .006
        giri.append([c - l - n * .004, c - l + n * (h - .010), c + n * (h + .006), c + l + n * h, c + l - n * .004])
    v = [kit.P(*q) for r in giri for q in r]
    f = [[5 * i + k, 5 * i + k + 1, 5 * i + 6 + k, 5 * i + 5 + k] for i in range(4) for k in range(4)] + [[20, 21, 22, 23, 24]]
    # verso delle facce: fuori dall'ala
    fuori = np.array(kit.P(*(giri[1][2] - giri[1][0]))) - np.array(kit.P(0, 0, 0))
    q = np.cross(np.array(v[f[5][1]]) - np.array(v[f[5][0]]), np.array(v[f[5][2]]) - np.array(v[f[5][0]]))
    kit.add(BR, v, f if q @ fuori > 0 else [x[::-1] for x in f])


def rami():
    """palma nella destra alzata, ramo di quercia nella sinistra: foglie sciolte su un rametto."""
    rng = random.Random(27)
    q = W([(256, 350, .50), (330, 318, .52), (400, 300, .53), (476, 266, .52)], .016, .010) + W([(400, 300, .53), (450, 330, .54)], .012, .008) + W([(622, 1150, .20), (608, 1060, .24), (592, 1010, .25)], .014, .009)
    q += [("u", V(440, 268, .52), (.075, .055, .055)), ("u", V(450, 318, .53), (.055, .035, .045)), ("u", V(600, 1030, .23), (.050, .060, .035))]
    posa(BR, S("vittoria_rami", q, 0.0095, 900, 1), 0, 0, 0)

    def ciuffo(px, py, d, ax, az, n, l, w, largo):
        o = np.array(V(px, py, d))
        for _ in range(n):
            t = np.array((ax, az, 0.0)) + np.array([rng.uniform(-1, 1) for _ in range(3)]) * largo
            t /= np.linalg.norm(t)
            a = o + np.array([rng.uniform(-1, 1) for _ in range(3)]) * .035
            foglia(BP, a, a + t * l * rng.uniform(.75, 1.15), w, (rng.uniform(-.6, .6), rng.uniform(-.2, .6), 1), .016)
    for px, py, ax, az in ((398, 268, -.1, 1), (430, 250, .1, 1), (462, 248, .5, .9), (482, 256, 1, .5), (478, 280, 1, 0), (455, 312, .8, -.5), (430, 325, .2, -.8), (398, 322, -.2, -.9), (372, 312, .3, -.7), (360, 296, .4, .7), (440, 285, .4, .3)):
        ciuffo(px, py, .53, ax, az, 7, .125, .026, .55)
    for px, py, ax, az in ((590, 1020, -.6, .7), (610, 1005, .2, 1), (628, 1025, .7, .6), (585, 1050, -.9, 0), (600, 1070, -.2, -.6)):
        ciuffo(px, py, .245, ax, az, 6, .095, .024, .55)


# ---- texture -------------------------------------------------------------------------------------------------------------
def texture():
    rng = np.random.default_rng(1927)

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

    def liscio(nome, a, macchie=0.0):
        def f(u, v):
            t = np.array(kit.COLORS[nome]) * (1 + morbido(256, 5, 4) * a + morbido(256, 26, 6) * a * 0.8 + morbido(256, 50, 50) * a * 0.6 + rng.uniform(-0.025, 0.025, (256, 256)))[..., None]
            m = np.clip(morbido(256, 70, 60) + 0.5 * morbido(256, 7, 6) - 0.75, 0, 1)[..., None] * macchie
            return t * (1 - m)
        return f

    def nomi(u, v):
        """due colonne di righe rotte: nessun nome vero."""
        n = 256
        t = np.array(kit.COLORS[NO]) * (1 + morbido(n, 9, 5) * 0.03 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
        px, py = np.meshgrid(np.arange(n), np.arange(n))
        c, x = px // 64, (px % 64) / 64
        fine = rng.uniform(0.60, 0.92, (52, 4))[np.clip(py // 5, 0, 51), np.clip(c, 0, 3)]
        scritto = (py % 5 > 0) & (py % 5 < 4) & (x > 0.12) & (x < fine) & ((x < 0.40) | (x > 0.46))
        return np.where((scritto & (rng.random((n, n)) < 0.52))[..., None], t * 0.74, t)

    def bronzo(nome, chiaro):
        def f(u, v):
            t = np.ones((256, 256, 3)) * np.array(kit.COLORS[nome])
            q = np.clip(0.35 + (morbido(256, 58, 10) + morbido(256, 26, 9) + morbido(256, 7, 6)) * 0.32 + rng.uniform(-0.12, 0.12, (256, 256)), 0, 1)[..., None]
            t = t * (1 - q) + t * np.array((1.30, 1.24, 1.16)) * q
            k = np.clip(morbido(256, 30, 9) + morbido(256, 8, 7) * 0.5 - 0.62, 0, 0.45)[..., None] * chiaro
            return t * (1 - k) + np.array((0.430, 0.460, 0.370)) * k
        return f

    fai = lambda nome, f, n=256: dipingi(nome, n, f, ID.split("_")[0] + "_cad_" + nome.split("_", 1)[1])
    piccola = lambda m: fai(m, lambda u, v: np.array(kit.COLORS[m]) * (1 + rng.uniform(-0.07, 0.07, (32, 32)))[..., None], 32)
    return {PI: fai(PI, liscio(PI, 0.05, 0.06)), GR: fai(GR, liscio(GR, 0.09, 0.22)), LA: fai(LA, liscio(LA, 0.035)), NO: fai(NO, nomi), BR: fai(BR, bronzo(BR, 0.8)), BS: fai(BS, bronzo(BS, 0.4)), BP: fai(BP, bronzo(BP, 0.7)), LE: piccola(LE), BF: piccola(BF)}


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    pietra(sol)
    if not solo_pietra:
        aquila()
        vittoria()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not solo_pietra:
        patina(ob, BR)
        patina(ob, BS)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.025                                             # da lontano restano testa, mani, ali, foglie e scritta
    ob["lod1_fermi"] = ",".join((LE, NO, BP))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
