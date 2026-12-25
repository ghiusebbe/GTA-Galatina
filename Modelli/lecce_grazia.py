"""
Chiesa di Santa Maria della Grazia a Lecce, piazza Sant'Oronzo: facciata di fine Cinquecento a due ordini, colonne e lesene scanalate, grande
timpano curvo sul portale coi putti e la Madonna, due santi nelle nicchie, finestrone col balcone, timpano con la statua; gradinata su tre lati;
dietro, la navata col tetto a due falde, il transetto e il coro.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_grazia.blend --python Modelli/lecce_grazia.py [-- bozza]
    blender -b Modelli/lecce_grazia.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto frontale con la macchina ricostruita sui gradini, pianta di OpenStreetMap, gronda della Carta Tecnica, ortofoto di più anni
(Tools/sorgenti/lecce_grazia/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo a destra di chi guarda), d verso chi guarda (0 = filo del muro), z dalla piazza.
L'origine del modello è sull'asse, 5 m dietro la facciata.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import lecce_carmine as lca  # noqa: E402
import lecce_santa_chiara as lsc  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
import soleto_assunta as soleto  # noqa: E402
import statue  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, corona_disco, fila, giro, lungo, scaglia, tra  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, scosta, solido, viso  # noqa: E402
from soleto_assunta import arco_vano  # noqa: E402

kit.P = _P                                                 # le altre ricette alzano il piano di terra: qui no
ID = "lecce_grazia"
N, FILE = "lgr_", "lecce_gr_"
MU, LE, LI, SO, CO, CF, SC, SF, ZO, SP, NI, OM, PO, LG, VT, FE, GR, GB, LA, TE, TT, BU, LS, SL, PA = (N + n for n in (
    "muro", "lesene", "listelli", "solchi", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "zoccolo", "sporco", "nicchia", "ombra", "porta", "infisso", "vetro", "ferro", "gradini", "gradini_bordo",
    "fianchi", "coppi", "terrazza", "buio", "solcato", "fogliame", "pannelli"))
kit.COLORS.update({
    MU: (0.805, 0.685, 0.52), LE: (0.82, 0.70, 0.54), LI: (0.82, 0.70, 0.54), SO: (0.66, 0.54, 0.39), CO: (0.79, 0.665, 0.49), CF: (0.79, 0.665, 0.49), SC: (0.79, 0.655, 0.47), SF: (0.80, 0.665, 0.48),
    ZO: (0.60, 0.475, 0.345), SP: (0.50, 0.45, 0.37), NI: (0.72, 0.595, 0.425), OM: (0.45, 0.345, 0.23), PO: (0.27, 0.225, 0.195), LG: (0.12, 0.085, 0.07), VT: (0.17, 0.185, 0.21), FE: (0.10, 0.10, 0.105),
    GR: (0.76, 0.655, 0.57), GB: (0.83, 0.74, 0.66), LA: (0.80, 0.69, 0.54), TE: (0.70, 0.52, 0.39), TT: (0.70, 0.66, 0.58), BU: (0.05, 0.045, 0.045), LS: (0.82, 0.70, 0.54), SL: (0.80, 0.665, 0.48), PA: (0.81, 0.70, 0.545)})
kit.TILE.update({MU: 4.0, LE: 4.0, LI: 3.0, SO: 3.0, CO: 2.0, CF: 2.0, SC: 1.6, SF: 1.6, ZO: 3.0, SP: 2.0, NI: 3.0, OM: 1.2, PO: 1.2, LG: 1.0, VT: 1.0, FE: 1.0, GR: 2.4, GB: 2.4, LA: 5.0, TE: 2.4, TT: 4.0, BU: 1.0, LS: 0.70, SL: 0.56, PA: 2.4})
A, B = (-10.3, -5.0), (10.3, -5.0)
LAT = (1, -1)
for m_ in (lca, lsc):                                      # gli attrezzi delle altre chiese disegnano coi materiali di questa
    for k_, v_ in dict(MU=MU, LE=LS, LI=LI, SO=SO, CO=CO, CF=CF, SC=SC, SF=SF, OM=OM, ZO=ZO, NI=NI, LS=LS, SL=SL, FILE=FILE).items():
        setattr(m_, k_, v_)
lsi.FI, lsi.SO, lsi.SA = SF, SO, SO

# ---- pianta (x, d) di mezza facciata, dal centro in fuori ------------------------------------------------------------------------
XB, DB, RB = 2.425, 0.40, (0.29, 0.26)                     # colonna di sotto: asse, sporgenza, raggi
XA, DA, RA = 2.395, 0.30, (0.24, 0.225)                    # colonna di sopra
BASSA = [(0.0, 0.0), (2.13, 0.0), (2.13, 0.66), (2.72, 0.66), (2.72, 0.12), (3.04, 0.12), (3.04, 0.0), (4.24, 0.0), (4.24, 0.14), (4.83, 0.14), (4.83, -0.45)]
ALTA = [(0.0, 0.0), (2.15, 0.0), (2.15, 0.53), (2.64, 0.53), (2.64, 0.10), (2.93, 0.10), (2.93, 0.0), (4.19, 0.0), (4.19, 0.12), (4.70, 0.12), (4.70, -0.45)]
DADI = [(2.08, -0.1), (2.08, 0.62), (2.77, 0.62), (2.77, 0.14), (3.02, 0.14), (3.02, 0.03), (4.14, 0.03), (4.14, 0.20), (4.83, 0.20), (4.83, -0.45)]
ZB, ZF, ZK, ZC, ZA, ZR, ZT = 2.40, 2.70, 7.44, 8.07, 8.49, 8.92, 9.47          # sotto: basamento, piede e cima dei fusti, capitello, architrave, fregio, cornice
YB, YF, YK, YC, YA, YR, YT = 11.05, 11.22, 14.72, 15.28, 15.62, 15.95, 16.36  # sopra
CN = 3.60                                                  # asse delle nicchie
SOGLIA = 1.65
PORTA = rett(-1.08, 1.08, SOGLIA - 0.4, 5.92)
FIN = rett(-0.74, 0.74, 11.42, 14.07)
OCCHIO = giro(-0.03, 16.92, 0.25, 0.25, 24)


def due(m):
    """pianta intera da mezza."""
    return [(-x, d) for x, d in m[::-1] if x > 1e-6] + [p for p in m if p[0] > 1e-6]


def lato(m, s):
    """mezza pianta da un lato, sempre percorsa da sinistra a destra."""
    return m if s > 0 else [(-x, d) for x, d in m[::-1]]


def in_fila(linea, passo):
    """punti a passo regolare lungo una linea del prospetto: (x, z, tx, tz)."""
    lun = [0.0]
    for a, b in zip(linea, linea[1:]):
        lun.append(lun[-1] + math.dist(a, b))
    n, out = max(1, round(lun[-1] / passo)), []
    for i in range(n):
        g = lun[-1] * (i + 0.5) / n
        k = next(j for j in range(1, len(lun)) if lun[j] >= g) - 1
        l = lun[k + 1] - lun[k]
        (xa, za), (xb, zb), u = linea[k], linea[k + 1], (g - lun[k]) / l
        out.append((xa + (xb - xa) * u, za + (zb - za) * u, (xb - xa) / l, (zb - za) / l))
    return out


def dentelli_su(linea, h0, h1, d0, d1, passo, pieno=0.58):
    """dentelli sotto una cornice curva o inclinata, fra h0 e h1 dalla linea."""
    for x, z, tx, tz in in_fila(linea, passo):
        e = passo * pieno / 2
        prisma(CF, [(x + tx * a - tz * h, z + tz * a + tx * h) for a, h in ((-e, h0), (e, h0), (e, h1), (-e, h1))], d0, d1)


def uovo(x, z, tx, tz, w, h, d, alto):
    """ovolo della fascia: mezzo uovo con la punta in giù, fra due lancette."""
    q = lambda a, b, e: kit.P(x + tx * a * w - tz * b * h, z + tz * a * w + tx * b * h, d + e)
    kit.add(CF, [q(-0.32, 0.45, 0), q(-0.34, 0.0, 0), q(0, -0.5, 0), q(0.34, 0.0, 0), q(0.32, 0.45, 0), q(0, 0.12, alto), q(0, 0.45, alto * 0.7)],
            [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 6, 5], [6, 0, 5], [4, 3, 2, 1, 0, 6]])


def ovoli(pl, o, z0, z1, passo, alto):
    fila(pl, o, passo, lambda x, p: uovo(x, (z0 + z1) / 2, 1, 0, p, z1 - z0, 0.0, alto), 0.14)


# ---- sculture --------------------------------------------------------------------------------------------------------------------
def ala(x, z, d, l, k, n=5, su=0.75):
    """penne di un'ala aperta di lato (l = verso), k = lunghezza."""
    q = [("c", (x, z, d), (x + l * k * 0.45, z + k * su * 0.55, d - 0.01), 0.10 * k + 0.012, 0.09 * k)]
    for i in range(n):
        a = 1.05 - 1.75 * i / (n - 1)
        r = k * (1.0 - 0.10 * i)
        b = (x + l * k * 0.30 * (1 - 0.6 * i / n), z + k * 0.30 * (1 - 0.9 * i / n), d)
        q.append(("c", b, (x + l * r * math.cos(a), z + r * math.sin(a) * 0.95, d - 0.02), 0.085 * k, 0.060 * k))
    return q


class Figura:
    """una statua letta sulla foto raddrizzata (420 pixel al metro): cx = l'asse, base = la riga dei piedi."""

    def __init__(self, cx, base):
        self.cx, self.base = cx, base

    def p(self, x, y, d):
        return (x - self.cx) / 420, (self.base - y) / 420, d

    def corpo(self, righe):
        """volume chiuso che riempie la sagoma vista: righe = (y, sinistra, destra, sporgenza davanti, dietro)."""
        self.righe, n = sorted(righe), 22                  # np.interp le vuole in ordine
        v = [self.p((a + b) / 2 + (b - a) / 2 * math.cos(t), y, (f if math.sin(t) > 0 else k) * math.sin(t)) for y, a, b, f, k in righe for t in (2 * math.pi * i / n for i in range(n))]
        m = len(righe)
        return [("m", v, [tuple(range(n))[::-1], tuple(range(n * m - n, n * m))] + [(n * r + i, n * r + (i + 1) % n, n * r + n + (i + 1) % n, n * r + n + i) for r in range(m - 1) for i in range(n)])]

    def fuori(self, x, y):
        """quanto sporge la pelle in quel punto della foto."""
        r = self.righe
        a, b, f = (np.interp(y, [q[0] for q in r], [q[k] for q in r]) for k in (1, 2, 3))
        return f * math.sqrt(max(0.04, 1 - ((x - (a + b) / 2) / ((b - a) / 2)) ** 2))

    def piega(self, punti, r0, r1=None, su=0.0):
        """piega appoggiata sul corpo, lungo i punti letti."""
        c = statue.curva([(x, y, 0.0) for x, y in punti], 16)
        return statue.filo([self.p(x, y, self.fuori(x, y) - 0.3 * r0 + su) for x, y, _ in c], r0, r1, 7)

    def tubo(self, punti, r0, r1=None):
        """braccio, asta o lembo: punti (x, y, sporgenza)."""
        return statue.filo([self.p(*q) for q in statue.curva(punti, 16)], r0, r1, 9)


def testa_santo(nome, file, giro, giu, barba):
    """viso generico dei passanti (statue.testa) con ricci e barba scolpiti; alta 0,235 dal mento alla cima, centro nell'origine."""
    q = [("u", (0, 0.045, -0.030), (0.086, 0.088, 0.094))]
    for i in range(9):                                     # ricci: dalla fronte, sulle tempie e giù fino alla nuca
        for h, (z, r) in enumerate(((0.100, 0.060), (0.060, 0.088), (0.015, 0.092), (-0.035, 0.086), (-0.085, 0.078))):
            a = math.pi * (-0.06 + 1.12 * i / 8) + 0.12 * (h % 2)
            if h == 0 or not (0.93 < (a / math.pi) % 1.0 or i in (0, 8)) or h < 4:
                x, y = r * math.cos(a), -0.028 - r * 1.05 * math.sin(a)
                q.append(("c", (x, z, y), (x * 1.06, z - 0.034, y * 1.03 - 0.004 * (i % 2)), 0.026, 0.019))
    q += [("c", (0.028 * n, 0.108, 0.050), (0.046 * n, 0.078, 0.066), 0.020, 0.014) for n in (-1.6, -0.9, -0.2, 0.6, 1.4)]
    for n in (-1, 1):
        q += [("c", (n * 0.070, -0.010, 0.012), (n * 0.062, -0.075, 0.046), 0.018, 0.022), ("c", (n * 0.060, -0.078, 0.048), (n * 0.030, -0.106, 0.074), 0.022, 0.022), ("c", (0.004 * n, -0.047, 0.107), (n * 0.036, -0.068, 0.090), 0.010, 0.008)]
        if barba > 0.05:                                   # barba piena, che copre guance e mento
            q += [("c", (n * 0.068, -0.020, 0.018), (n * 0.056, -0.100, 0.058), 0.024, 0.030), ("c", (n * 0.050, -0.090, 0.066), (n * 0.030, -0.170, 0.080), 0.034, 0.022), ("c", (n * 0.022, -0.080, 0.094), (n * 0.014, -0.200, 0.092), 0.022, 0.014)]
    for n in range(-3, 4):
        q.append(("c", (n * 0.016, -0.090, 0.082 - 0.003 * n * n), (n * 0.015 + 0.006 * (n % 2), -0.108 - barba * (1 - 0.10 * abs(n)), 0.078 - 0.002 * n * n), 0.017, 0.010))
    return [statue.testa(file, 0.235, giro, giu, 0, 1300), statue.gira(scolpisci(nome, q, 0.0070, 1700, 1), giro, giu, 0)]


def santo_sinistro():
    """barba corta, tunica a pieghe fitte, manto raccolto in diagonale dal fianco, scatolina nella mano a destra di chi guarda."""
    F = Figura(215, 820)
    q = F.corpo([(818, 62, 318, 0.17, 0.15), (780, 74, 306, 0.18, 0.15), (690, 78, 300, 0.18, 0.15), (600, 86, 302, 0.18, 0.15), (500, 98, 306, 0.175, 0.15), (440, 118, 304, 0.16, 0.14), (395, 135, 298, 0.145, 0.13), (330, 136, 300, 0.155, 0.13), (285, 132, 304, 0.14, 0.12), (255, 150, 292, 0.10, 0.10), (238, 180, 262, 0.07, 0.07)])
    q += [("b", (0, 0.02, 0.0), (0.33, 0.02, 0.20))]
    for x, b in ((146, 0), (163, 1), (180, 0), (198, 1), (217, 0), (236, 1), (254, 0), (272, 1), (288, 0)):
        q += F.piega([(x * 0.7 + 66, 262), (x + 1, 310), (x - 2 * b, 383)], 0.014, 0.019)
    q += F.piega([(136, 380), (160, 387), (185, 381), (210, 388), (235, 381), (262, 387), (296, 380)], 0.017)
    q += F.piega([(168, 246), (190, 256), (222, 258), (256, 246)], 0.013)
    for x in (150, 172, 196, 222):
        q += F.piega([(x, 392), (x - 3, 432)], 0.012)
    # manto: rotolo in vita e pieghe che scendono a ventaglio dal polso
    q += F.piega([(100, 462), (150, 452), (205, 436), (255, 410), (300, 378)], 0.036, 0.024, 0.012) + F.piega([(106, 482), (160, 470), (215, 450), (265, 424), (300, 398)], 0.026, 0.018, 0.012)
    for a, m, r in (((96, 540), (210, 474), 0.018), ((88, 590), (212, 500), 0.020), ((84, 640), (205, 540), 0.017), ((80, 700), (198, 575), 0.020)):
        q += F.piega([a, ((a[0] + m[0]) / 2 - 6, (a[1] + m[1]) / 2 + 12), m, (296, 408)], r, r * 0.6, 0.004)
    q += F.piega([(80, 792), (92, 720), (134, 652), (196, 590), (250, 520), (288, 440), (300, 400)], 0.024, 0.016, 0.010)
    for x0, y0, x1, r in ((150, 668, 128, 0.018), (176, 630, 162, 0.020), (204, 600, 198, 0.017), (228, 575, 232, 0.022), (250, 540, 258, 0.017), (270, 500, 280, 0.021), (288, 470, 300, 0.017)):
        q += F.piega([(x0, y0), ((x0 + x1) / 2 + 2, (y0 + 800) / 2), (x1, 802)], r * 0.7, r)
    q += F.piega([(70, 806), (110, 800), (150, 806), (200, 799), (250, 806), (312, 800)], 0.016)
    q += [("u", F.p(118, 811, 0.19), (0.042, 0.030, 0.060)), ("u", F.p(238, 811, 0.20), (0.042, 0.030, 0.060))]
    # il lembo che cade a destra, a zig zag
    q += F.tubo([(318, 392, 0.10), (330, 480, 0.09), (338, 560, 0.08), (346, 612, 0.07)], 0.030, 0.034) + F.tubo([(306, 400, 0.13), (314, 500, 0.12), (320, 610, 0.10), (322, 676, 0.09)], 0.026, 0.030) + F.tubo([(300, 420, 0.14), (302, 560, 0.13), (300, 700, 0.12)], 0.022, 0.026)
    q += F.tubo([(346, 612, 0.08), (328, 628, 0.10), (334, 660, 0.09), (312, 690, 0.11)], 0.020)
    # braccia: maniche larghe, avambracci in avanti
    q += F.tubo([(152, 268, 0.0), (112, 310, 0.02), (98, 362, 0.06)], 0.062, 0.066) + F.tubo([(98, 366, 0.06), (106, 356, 0.14), (114, 335, 0.20)], 0.064, 0.050) + F.tubo([(114, 330, 0.18), (116, 312, 0.25)], 0.032, 0.036)
    q += F.tubo([(286, 262, 0.0), (330, 306, 0.02), (350, 362, 0.06)], 0.062, 0.068) + F.tubo([(350, 368, 0.06), (344, 364, 0.14), (334, 340, 0.20)], 0.064, 0.050) + F.tubo([(334, 334, 0.18), (320, 322, 0.24), (306, 322, 0.26)], 0.032, 0.032)
    for x, y, l in ((90, 330, -1), (86, 350, -1), (92, 376, -1), (366, 330, 1), (370, 352, 1), (364, 378, 1)):
        q += F.tubo([(x, y - 14, 0.06), (x - l * 4, y, 0.13), (x - l * 18, y - 6, 0.19)], 0.014, 0.010)
    q += [("b", F.p(308, 329, 0.275), (0.021, 0.150, 0.022))] + [("c", F.p(294, 306 + 9 * k, 0.285), F.p(322, 308 + 9 * k, 0.29), 0.010, 0.011) for k in range(4)] + [("c", F.p(104 + 4 * k, 300, 0.27), F.p(110 + 5 * k, 316, 0.285), 0.010, 0.012) for k in range(4)]
    q += [("c", F.p(214, 250, 0.0), F.p(219, 205, 0.02), 0.070, 0.060)]
    return scolpisci("lgr_santo_sx", q, 0.0092, 5200, 1)


def santo_destro():
    """barba lunga, mantellina, bastone, libro nella mano a destra di chi guarda; il disco dell'aureola si aggiunge fuori."""
    F = Figura(724, 812)
    q = F.corpo([(808, 640, 880, 0.17, 0.15), (770, 642, 858, 0.18, 0.15), (680, 638, 838, 0.18, 0.15), (580, 632, 824, 0.18, 0.15), (480, 632, 806, 0.17, 0.14), (420, 634, 796, 0.155, 0.13), (376, 640, 782, 0.145, 0.13), (320, 636, 790, 0.155, 0.13), (270, 622, 806, 0.14, 0.12), (240, 630, 796, 0.10, 0.10), (218, 672, 756, 0.07, 0.07)])
    q += [("b", (0.02, 0.02, 0.0), (0.36, 0.02, 0.20))]
    for x in (652, 672, 692, 712, 732, 752, 770):
        q += F.piega([(x, 296), (x + 1, 335), (x - 2, 368)], 0.011, 0.014)
    q += F.piega([(638, 372), (662, 366), (690, 376), (720, 364), (750, 374), (784, 372)], 0.017)
    for x0, y0, x1, r in ((652, 560, 646, 0.018), (672, 640, 660, 0.020), (694, 620, 688, 0.017), (716, 650, 712, 0.021), (738, 640, 744, 0.018), (762, 610, 780, 0.022), (786, 560, 814, 0.019), (806, 520, 846, 0.018)):
        q += F.piega([(x0, y0), ((x0 + x1) / 2 + 2, (y0 + 795) / 2), (x1, 798)], r * 0.6, r)
    for k in range(9):                                     # la veste di pelo: piccoli ciuffi
        for h in range(5):
            x, y = 652 + 17 * k + 8 * (h % 2), 400 + 38 * h + 9 * (k % 3)
            if x < 800:
                q += F.piega([(x, y), (x + 3, y + 22)], 0.009, 0.004)
    q += F.piega([(650, 802), (700, 796), (750, 804), (800, 798), (870, 804)], 0.016) + [("u", F.p(816, 802, 0.20), (0.050, 0.030, 0.060)), ("u", F.p(700, 803, 0.19), (0.042, 0.028, 0.055))]
    # mantellina sulle spalle e mantello che cade ai due lati
    q += F.tubo([(716, 226, 0.03), (660, 236, 0.06), (612, 252, 0.04)], 0.062, 0.050) + F.tubo([(720, 226, 0.03), (780, 238, 0.06), (826, 290, 0.05), (852, 348, 0.05)], 0.064, 0.060)
    q += F.piega([(604, 244), (640, 262), (690, 280), (745, 288), (800, 305)], 0.020, 0.017, 0.030) + F.tubo([(800, 305, 0.14), (836, 322, 0.12), (866, 340, 0.06)], 0.018) + F.piega([(622, 232), (680, 256), (740, 264), (800, 270)], 0.015, 0.012, 0.030)
    for x0, x1, y1, d, r in ((598, 566, 640, -0.01, 0.040), (606, 580, 690, 0.0, 0.036), (616, 600, 690, 0.03, 0.030), (588, 556, 606, -0.02, 0.026)):
        q += F.tubo([(x0, 300, 0.02), ((x0 + x1) / 2 - 2, 460, d), (x1, y1, d)], r, r)
    for x0, x1, y1, d, r in ((816, 852, 640, 0.0, 0.034), (806, 830, 684, 0.02, 0.032), (826, 862, 636, -0.03, 0.026)):
        q += F.tubo([(x0, 440, 0.03), ((x0 + x1) / 2 - 3, 540, d + 0.02), (x1, y1, d)], r, r)
    # braccia
    q += F.tubo([(622, 262, 0.02), (598, 320, 0.03), (594, 372, 0.08)], 0.058, 0.058) + F.tubo([(594, 372, 0.08), (590, 352, 0.16), (592, 338, 0.20)], 0.050, 0.036) + [("u", F.p(592, 338, 0.215), (0.050, 0.052, 0.045))]
    q += [("c", F.p(566 + 3 * k, 326 + 11 * k, 0.24), F.p(606 + 2 * k, 322 + 13 * k, 0.255), 0.012, 0.013) for k in range(4)]
    q += F.tubo([(602, 268, 0.215), (602, 540, 0.205), (602, 802, 0.195)], 0.028, 0.027)
    q += F.tubo([(832, 300, 0.03), (858, 370, 0.04), (856, 440, 0.07)], 0.056, 0.058) + F.tubo([(856, 446, 0.07), (842, 462, 0.14), (822, 456, 0.19)], 0.052, 0.032)
    q += [("m", [F.p(x, y, d) for x, y in ((796, 314), (820, 312), (836, 428), (806, 432)) for d in (0.10, 0.245)], [(0, 2, 4, 6), (1, 7, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)])]
    for y in (380, 400, 420, 442, 462):
        q += F.tubo([(872, y - 10, 0.05), (864, y, 0.11), (842, y + 6, 0.13)], 0.013, 0.009)
    q += [("c", F.p(714, 236, 0.0), F.p(706, 180, 0.02), 0.068, 0.058)]
    return scolpisci("lgr_santo_dx", q, 0.0092, 5600, 1)


def figura_in_cima():
    """la giovane in cima al timpano: veste stretta sotto il seno, manto dietro le spalle, un oggetto tondo nella mano a destra di chi guarda."""
    F = Figura(235, 600)
    q = F.corpo([(600, 122, 338, 0.15, 0.13), (500, 124, 340, 0.15, 0.13), (400, 132, 326, 0.155, 0.13), (300, 148, 318, 0.145, 0.12), (240, 160, 304, 0.125, 0.11), (208, 168, 296, 0.115, 0.10), (170, 162, 296, 0.140, 0.11), (135, 164, 292, 0.115, 0.10), (112, 192, 274, 0.07, 0.07)])
    q += [("b", (0, 0.015, 0.0), (0.27, 0.015, 0.17))]
    q += F.piega([(166, 206), (200, 212), (235, 208), (298, 214)], 0.014) + F.piega([(178, 128), (205, 146), (240, 146), (280, 126)], 0.014)
    for x0, y0, x1, r in ((152, 320, 142, 0.017), (166, 400, 160, 0.017), (182, 410, 184, 0.014), (206, 250, 206, 0.018), (226, 232, 224, 0.021), (247, 236, 244, 0.019), (268, 262, 272, 0.015), (288, 250, 294, 0.020), (306, 290, 314, 0.018)):
        q += F.piega([(x0, y0), ((x0 + x1) / 2 + 2, (y0 + 590) / 2), (x1, 592)], r * 0.55, r)
    q += [("u", F.p(180, 345, 0.075), (0.060, 0.115, 0.080)), ("u", F.p(178, 160, 0.075), (0.060, 0.060, 0.060)), ("u", F.p(262, 160, 0.075), (0.060, 0.060, 0.060))]
    for d, r in ((-0.05, 0.034), (-0.09, 0.040)):          # il manto dietro, liscio a sinistra e a onde a destra
        q += F.tubo([(128, 210, d), (120, 400, d), (124, 594, d)], r)
        q += F.tubo([(148, 200, d), (140, 400, d), (142, 594, d)], r) + F.tubo([(312, 220, d), (320, 400, d), (322, 594, d)], r)
        q += F.tubo([(326, 250, d), (338, 340, d), (354, 408, d + 0.02), (334, 452, d + 0.03), (356, 520, d + 0.02), (334, 560, d + 0.03), (342, 594, d)], r * 0.8)
    q += F.tubo([(168, 142, 0.0), (128, 180, 0.0), (106, 222, 0.03)], 0.052, 0.050) + F.tubo([(106, 226, 0.04), (132, 226, 0.12), (164, 214, 0.17)], 0.048, 0.034) + [("u", F.p(170, 212, 0.18), (0.036, 0.036, 0.036))]
    q += F.tubo([(292, 142, 0.0), (326, 182, 0.0), (350, 246, 0.03)], 0.052, 0.050) + F.tubo([(350, 252, 0.03), (350, 244, 0.11), (346, 232, 0.17)], 0.046, 0.034) + [("u", F.p(346, 222, 0.20), (0.055, 0.062, 0.050))]
    q += [("c", F.p(234, 128, -0.01), F.p(226, 75, 0.01), 0.062, 0.050)]
    return scolpisci("lgr_figura", q, 0.0095, 3600, 1)


def lunghi_capelli():
    """capelli sciolti fin sulle spalle, con la riga in mezzo; attorno a una testa di 0,225 col centro nell'origine."""
    q = [("u", (0, 0.045, -0.030), (0.084, 0.086, 0.092))]
    for n in (-1, 1):
        q += [("c", (n * 0.012, 0.118, 0.045), (n * 0.062, 0.078, 0.052), 0.018, 0.020), ("c", (n * 0.062, 0.078, 0.050), (n * 0.082, 0.0, 0.022), 0.022, 0.024), ("c", (n * 0.082, 0.0, 0.020), (n * 0.092, -0.110, 0.020), 0.026, 0.028), ("c", (n * 0.092, -0.110, 0.020), (n * 0.110, -0.225, 0.045), 0.028, 0.018),
              ("c", (n * 0.045, 0.03, -0.085), (n * 0.055, -0.170, -0.085), 0.045, 0.040)]
    return scolpisci("lgr_capelli", q, 0.0080, 800, 1)


def catalogo():
    D = {"foglia": foglia_acanto()}
    D["foglia_su"] = D["foglia"]
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = scolpisci("lgr_rosa", q, 0.045, 90, 1)
    D["santo_sx"], D["santo_dx"] = santo_sinistro(), santo_destro()
    D["testa_sx"] = testa_santo("lgr_testa_sx", "folla_uomo_02", 24, 2, 0.006), (219 - 215) / 420, (820 - 168) / 420, 0.045, 1.04
    D["testa_dx"] = testa_santo("lgr_testa_dx", "folla_uomo_05", -4, 4, 0.125), (704 - 724) / 420, (812 - 144) / 420, 0.055, 1.00
    D["figura"] = figura_in_cima()
    D["testa_figura"] = [statue.testa("folla_donna_03", 0.225, -4, 4, 0, 1200), lunghi_capelli()]
    # telamone: ragazzo in piedi col panno ai fianchi e le braccia dietro; origine ai piedi, alto 0,75
    q = [("u", (0, 0.40, 0.02), (0.088, 0.070, 0.062)), ("u", (0, 0.50, 0.02), (0.078, 0.10, 0.055)), ("u", (0, 0.565, 0.035), (0.092, 0.060, 0.058)), ("c", (0, 0.60, 0.03), (0, 0.64, 0.04), 0.030, 0.030)] + viso(0.0, 0.685, 0.055, 0.064)
    for l in (-1, 1):
        q += [("c", (l * 0.045, 0.38, 0.02), (l * 0.058, 0.20, 0.045), 0.050, 0.036), ("c", (l * 0.058, 0.20, 0.045), (l * 0.055, 0.04, 0.02), 0.036, 0.024), ("u", (l * 0.060, 0.022, 0.045), (0.026, 0.020, 0.045)),
              ("c", (l * 0.088, 0.595, 0.02), (l * 0.142, 0.485, 0.0), 0.032, 0.028), ("c", (l * 0.142, 0.485, 0.0), (l * 0.092, 0.405, 0.015), 0.027, 0.022)]
        q += [("c", (l * 0.02 + 0.035 * k * l, 0.435, 0.065), (l * 0.02 + 0.04 * k * l, 0.315, 0.060), 0.020, 0.024) for k in range(3)]
    D["telamone"] = scolpisci("lgr_telamone", q, 0.0095, 1300, 1)
    q = [("u", (0, 0, 0.02), (0.10, 0.12, 0.08)), ("u", (0, -0.02, 0.10), (0.022, 0.035, 0.025)), ("u", (0, -0.070, 0.075), (0.045, 0.018, 0.025)), ("c", (-0.07, 0.045, 0.07), (0.07, 0.045, 0.07), 0.020, 0.020)]
    q += [("c", (l * 0.09, 0.08, 0.03), (l * 0.105, -0.11, 0.035), 0.035, 0.030) for l in (-1, 1)] + [("u", (l * 0.10, 0.10, 0.04), (0.035, 0.035, 0.04)) for l in (-1, 1)] + [("c", (0, -0.10, 0.04), (0, -0.15, 0.03), 0.05, 0.02)]
    D["maschera"] = scolpisci("lgr_maschera", q, 0.0105, 520, 1)
    # putto seduto sullo spiovente (quello di sinistra): una mano sul petto, l'altra appoggiata, gambe verso l'esterno; alto 0,70
    q = [("u", (0.02, 0.20, 0.02), (0.115, 0.105, 0.105)), ("u", (0.03, 0.34, 0.03), (0.098, 0.135, 0.088)), ("u", (0.035, 0.29, 0.085), (0.075, 0.075, 0.055)), ("c", (0.02, 0.45, 0.03), (0.01, 0.50, 0.04), 0.042, 0.042)] + viso(0.0, 0.585, 0.055, 0.092)
    q += [("c", (0.11, 0.42, 0.03), (0.21, 0.31, 0.07), 0.046, 0.040), ("c", (0.21, 0.31, 0.07), (0.05, 0.36, 0.13), 0.036, 0.028), ("c", (-0.07, 0.42, 0.03), (-0.13, 0.27, 0.05), 0.046, 0.038), ("c", (-0.13, 0.27, 0.05), (-0.20, 0.15, 0.09), 0.036, 0.028),
          ("c", (0.0, 0.17, 0.05), (-0.17, 0.11, 0.13), 0.078, 0.060), ("c", (-0.17, 0.11, 0.13), (-0.19, -0.06, 0.09), 0.054, 0.034), ("u", (-0.22, -0.09, 0.11), (0.050, 0.026, 0.034)),
          ("c", (0.02, 0.15, 0.06), (-0.10, 0.02, 0.15), 0.076, 0.058), ("c", (-0.10, 0.02, 0.15), (-0.14, -0.12, 0.10), 0.052, 0.032), ("u", (-0.18, -0.145, 0.12), (0.050, 0.026, 0.034))]
    D["seduto"] = scolpisci("lgr_seduto", q + ala(0.07, 0.42, -0.04, 1, 0.23) + ala(-0.04, 0.42, -0.05, -1, 0.18), 0.0105, 1700, 1)
    # putto in ginocchio (quello di sinistra guarda a destra): mani giunte, ali dietro; alto 0,68
    q = [("u", (0.0, 0.24, 0.02), (0.100, 0.100, 0.095)), ("u", (0.01, 0.38, 0.02), (0.092, 0.135, 0.085)), ("c", (0.01, 0.49, 0.02), (0.02, 0.53, 0.03), 0.042, 0.042)] + viso(0.03, 0.605, 0.05, 0.090)
    q += [("c", (0.08, 0.45, 0.05), (0.15, 0.36, 0.08), 0.044, 0.038), ("c", (0.15, 0.36, 0.08), (0.27, 0.44, 0.08), 0.036, 0.026), ("c", (0.02, 0.44, 0.08), (0.12, 0.35, 0.12), 0.042, 0.036), ("c", (0.12, 0.35, 0.12), (0.26, 0.45, 0.10), 0.034, 0.026),
          ("c", (0.27, 0.44, 0.09), (0.31, 0.47, 0.09), 0.026, 0.018), ("c", (0.02, 0.20, 0.05), (0.17, 0.17, 0.09), 0.076, 0.060), ("c", (0.17, 0.17, 0.09), (0.13, 0.05, 0.07), 0.052, 0.038), ("c", (-0.01, 0.18, 0.02), (0.0, 0.04, 0.05), 0.078, 0.056),
          ("c", (0.0, 0.04, 0.05), (-0.20, -0.04, 0.03), 0.050, 0.030), ("u", (-0.24, -0.05, 0.03), (0.045, 0.026, 0.030))]
    D["orante"] = scolpisci("lgr_orante", q + ala(-0.05, 0.42, -0.04, -1, 0.27), 0.0105, 1700, 1)
    # il Bambino benedicente in cima al medaglione, col globo e la croce; origine ai piedi, alto 0,87
    q = [("u", (0, 0.45, 0.02), (0.100, 0.085, 0.080)), ("u", (0, 0.58, 0.03), (0.096, 0.125, 0.076)), ("u", (0, 0.53, 0.075), (0.070, 0.070, 0.045)), ("c", (0, 0.68, 0.03), (0, 0.72, 0.04), 0.038, 0.038)] + viso(0.0, 0.785, 0.055, 0.080)
    q += [("c", (-0.09, 0.65, 0.03), (-0.17, 0.57, 0.06), 0.042, 0.036), ("c", (-0.17, 0.57, 0.06), (-0.17, 0.73, 0.10), 0.034, 0.026), ("c", (-0.17, 0.73, 0.10), (-0.165, 0.80, 0.11), 0.026, 0.012), ("c", (0.09, 0.65, 0.03), (0.16, 0.54, 0.05), 0.042, 0.036),
          ("c", (0.16, 0.54, 0.05), (0.21, 0.56, 0.10), 0.034, 0.028), ("u", (0.22, 0.62, 0.10), (0.072, 0.072, 0.072)), ("c", (0.22, 0.68, 0.10), (0.22, 0.80, 0.10), 0.014, 0.012), ("c", (0.18, 0.76, 0.10), (0.26, 0.76, 0.10), 0.012, 0.012)]
    for l in (-1, 1):
        q += [("c", (l * 0.048, 0.40, 0.02), (l * 0.058, 0.21, 0.05), 0.060, 0.044), ("c", (l * 0.058, 0.21, 0.05), (l * 0.055, 0.05, 0.02), 0.042, 0.028), ("u", (l * 0.060, 0.025, 0.045), (0.028, 0.022, 0.050))]
    q += [("c", (-0.10, 0.47, 0.06), (0.10, 0.44, 0.07), 0.034, 0.034), ("c", (-0.09, 0.41, 0.07), (0.10, 0.39, 0.07), 0.034, 0.034), ("c", (-0.12, 0.45, 0.03), (-0.16, 0.24, 0.02), 0.032, 0.026)]
    D["bambino"] = scolpisci("lgr_bambino", q, 0.0105, 1900, 1)
    # Madonna col Bambino del medaglione, a mezza figura; origine al centro dell'ovale
    q = [("u", (0.0, 0.215, 0.0), (0.105, 0.125, 0.060)), ("u", (0.03, 0.02, 0.0), (0.19, 0.16, 0.055)), ("u", (0.05, -0.17, 0.0), (0.24, 0.16, 0.050)), ("c", (-0.07, 0.18, 0.02), (-0.12, 0.0, 0.03), 0.030, 0.035), ("c", (0.09, 0.17, 0.02), (0.20, -0.10, 0.02), 0.032, 0.045)] + viso(-0.01, 0.205, 0.045, 0.070, capelli=0)
    q += [("c", (0.20, -0.02, 0.04), (0.08, -0.08, 0.08), 0.035, 0.026), ("c", (0.08, -0.08, 0.08), (0.06, -0.01, 0.09), 0.022, 0.014)] + [("c", (-0.03 + 0.05 * k, 0.07, 0.05), (-0.02 + 0.07 * k, -0.22, 0.05), 0.012, 0.018) for k in range(4)]
    q += [("u", (-0.17, -0.06, 0.06), (0.050, 0.075, 0.045)), ("c", (-0.15, -0.11, 0.07), (-0.05, -0.16, 0.09), 0.035, 0.028), ("c", (-0.05, -0.16, 0.09), (-0.03, -0.22, 0.08), 0.024, 0.016), ("c", (-0.17, -0.11, 0.07), (-0.15, -0.23, 0.08), 0.032, 0.020), ("c", (-0.15, -0.01, 0.08), (-0.07, 0.03, 0.09), 0.020, 0.014)] + viso(-0.175, 0.055, 0.075, 0.046)
    D["madonna"] = scolpisci("lgr_madonna", q, 0.0085, 1700, 1)
    # testina alata, ali larghe e abbassate
    q = viso(0, 0.03, 0.085, 0.098)
    for l in (-1, 1):
        q += [("c", (l * 0.05, 0.03, 0.03), (l * 0.20, 0.075, 0.035), 0.050, 0.030)]
        for g, (r, a0, a1, m) in enumerate(((0.33, 0.24, -0.95, 7), (0.22, 0.10, -1.0, 5))):
            q += [("c", (l * 0.07, 0.02 - 0.01 * k, 0.015 + 0.025 * g), (l * r * math.cos(a0 + (a1 - a0) * k / (m - 1)), 0.02 + 0.62 * r * math.sin(a0 + (a1 - a0) * k / (m - 1)), 0.018 + 0.022 * g), 0.024, 0.026) for k in range(m)]
    D["cherubino"] = scolpisci("lgr_cherubino", q, 0.0080, 1200, 1)
    # angioletto in volo che tende il panno sull'architrave (quello di sinistra); origine sul petto
    q = [("u", (0.0, 0.0, 0.03), (0.075, 0.060, 0.045)), ("u", (-0.075, -0.045, 0.03), (0.060, 0.050, 0.042))] + viso(0.055, 0.095, 0.045, 0.052)
    q += [("c", (0.05, 0.02, 0.05), (0.13, -0.01, 0.06), 0.026, 0.021), ("c", (0.13, -0.01, 0.06), (0.21, 0.05, 0.05), 0.020, 0.015), ("c", (0.02, -0.02, 0.05), (0.12, -0.07, 0.06), 0.025, 0.020), ("c", (0.12, -0.07, 0.06), (0.20, -0.04, 0.05), 0.019, 0.015),
          ("c", (-0.10, -0.06, 0.04), (-0.18, -0.02, 0.05), 0.043, 0.032), ("c", (-0.18, -0.02, 0.05), (-0.27, -0.05, 0.03), 0.028, 0.018), ("c", (-0.09, -0.08, 0.04), (-0.19, -0.11, 0.04), 0.042, 0.031), ("c", (-0.19, -0.11, 0.04), (-0.27, -0.13, 0.03), 0.027, 0.016)]
    D["volante"] = scolpisci("lgr_volante", q + ala(-0.03, 0.03, 0.0, -1, 0.19, 5, 0.9), 0.0075, 1000, 1)
    # mezzo fregio del portale (x da -1,45 a 0): putto, vaso, putto, uccello, sui girali; alto 0,40
    q = []
    for c, l in ((-1.27, 1), (-0.58, -1)):                 # i due putti che escono dal fogliame e reggono il vaso
        q += viso(c + l * 0.02, 0.135, 0.045, 0.050) + [("u", (c, 0.02, 0.03), (0.055, 0.075, 0.038)), ("u", (c - l * 0.01, -0.07, 0.03), (0.058, 0.050, 0.040)), ("c", (c + l * 0.04, 0.05, 0.04), (c + l * 0.13, 0.03, 0.045), 0.022, 0.018), ("c", (c + l * 0.13, 0.03, 0.045), (c + l * 0.20, 0.08, 0.04), 0.017, 0.013),
              ("c", (c, -0.09, 0.04), (c + l * 0.10, -0.11, 0.05), 0.038, 0.028), ("c", (c + l * 0.10, -0.11, 0.05), (c + l * 0.05, -0.18, 0.04), 0.025, 0.016), ("c", (c - l * 0.02, -0.09, 0.04), (c - l * 0.07, -0.18, 0.04), 0.036, 0.018)]
        q += [("c", (c - l * 0.03, 0.06, 0.015), (c - l * (0.12 + 0.02 * k), 0.14 - 0.045 * k, 0.012), 0.020, 0.014) for k in range(4)]
    q += [("t", (-0.95, -0.12, 0.02), (-0.95, -0.06, 0.02), 0.030, 0.026), ("u", (-0.95, 0.0, 0.02), (0.080, 0.065, 0.045)), ("t", (-0.95, 0.05, 0.02), (-0.95, 0.08, 0.02), 0.050, 0.075)] + [("u", (-0.95 + 0.045 * k, 0.12 + 0.03 * (1 - abs(k) / 2), 0.03), (0.030, 0.034, 0.028)) for k in (-2, -1, 0, 1, 2)]
    q += [("u", (-0.26, -0.03, 0.035), (0.085, 0.060, 0.040)), ("c", (-0.20, -0.01, 0.035), (-0.16, 0.10, 0.04), 0.030, 0.018), ("u", (-0.155, 0.125, 0.045), (0.028, 0.026, 0.026)), ("c", (-0.15, 0.12, 0.05), (-0.11, 0.105, 0.05), 0.012, 0.005), ("c", (-0.28, -0.08, 0.03), (-0.27, -0.15, 0.03), 0.014, 0.012)]
    q += [("c", (-0.27, 0.0, 0.02), (-0.40 - 0.02 * k, 0.12 - 0.05 * k, 0.02), 0.026, 0.018) for k in range(4)]
    for c in (-1.13, -0.77, -0.42, -0.10):                 # girali e foglie in basso
        for l in (-1, 1):
            q += [("c", (c + 0.16 * math.cos(a) * l, -0.13 + 0.055 * math.sin(a), 0.02), (c + 0.16 * math.cos(b) * l, -0.13 + 0.055 * math.sin(b), 0.02), 0.013, 0.013) for a, b in ((-1.57, -0.8), (-0.8, 0.0), (0.0, 0.9))]
        q += [("u", (c, -0.115, 0.02), (0.020, 0.045, 0.022)), ("u", (c - 0.035, -0.10, 0.02), (0.016, 0.034, 0.018)), ("u", (c + 0.035, -0.10, 0.02), (0.016, 0.034, 0.018))]
    q += [("c", (-1.44, -0.185, 0.01), (0.0, -0.185, 0.01), 0.014, 0.014)]
    D["fregio"] = scolpisci("lgr_fregio", q, 0.0082, 3600, 1)
    # il busto d'angelo in mezzo al fregio
    q = viso(0, 0.125, 0.05, 0.055) + [("u", (0, 0.0, 0.035), (0.062, 0.085, 0.042)), ("c", (0, -0.06, 0.03), (0, -0.17, 0.02), 0.050, 0.075)]
    for l in (-1, 1):
        q += [("c", (l * 0.04, 0.05, 0.02), (l * (0.10 + 0.02 * k), 0.14 - 0.05 * k, 0.015), 0.022, 0.016) for k in range(4)]
    D["busto"] = scolpisci("lgr_busto", q, 0.0085, 560, 1)
    return D


# ---- muri ------------------------------------------------------------------------------------------------------------------------
def muri():
    solido(MU, rett(-3.05, 3.05, -0.4, 9.5), [(PORTA, None)], -0.72, 0.0)
    solido(MU, rett(-3.05, 3.05, 9.5, 16.20), [(FIN, None)], -0.72, 0.0)
    solido(MU, [(-3.05, 16.20), (3.05, 16.20), (0, 17.62)], [(OCCHIO, None)], -0.72, 0.0)
    for s in LAT:
        solido(MU, rett(*tra(s, 3.05, 4.80), -0.4, 9.5), [(arco_vano(s * CN, 3.98, 5.55, 0.465, 16), None)], -0.72, 0.0)
        solido(MU, rett(*tra(s, 3.05, 4.66), 9.5, 16.30), [(arco_vano(s * CN, 11.66, 13.24, 0.475, 16), None)], -0.72, 0.0)
    prisma(BU, giro(-0.03, 16.92, 0.27, 0.27, 16), -0.80, -0.60)
    # occhio lobato
    lobi = [(-0.03 + r * math.cos(t), 16.92 + r * math.sin(t)) for t, r in ((2 * math.pi * k / 48, 0.165 + 0.055 * abs(math.sin(4 * math.pi * k / 48))) for k in range(48))]
    anello(CO, lobi, giro(-0.03, 16.92, 0.255, 0.255, 48), [(0, -0.35), (0, 0.015), (1, 0.03), (1, -0.35)])


def basamento():
    """blocchi scuri sotto gli ordini: due corsi, quello di sotto più in fuori."""
    for s in LAT:
        for m, z0, z1 in (([(1.97, -0.2), (1.97, 0.78), (2.90, 0.78), (2.90, 0.05), (4.15, 0.05), (4.15, 0.26), (5.0, 0.26), (5.0, -0.5)], 1.70, ZB),
                          ([(1.93, -0.2), (1.93, 0.82), (2.95, 0.82), (2.95, 0.12), (4.10, 0.12), (4.10, 0.32), (5.06, 0.32), (5.06, -0.5)], -0.4, 1.74)):
            corsa(ZO, lato(m, s), [(-0.012, z0), (0.0, z0 + 0.01), (0.0, z1 - 0.03), (-0.03, z1)], -0.22)
        box(ZO, *tra(s, 2.05, 2.80), -0.4, ZB - 0.02, -0.1, 0.62)
        box(MU, *tra(s, 1.99, 4.80), ZB - 0.02, ZB + 0.24, -0.1, 0.035)
        corsa(CO, lato([(3.05, 0.0), (4.22, 0.0)], s), [(0.0, ZB + 0.21), (0.05, ZB + 0.225), (0.05, ZB + 0.27), (0.0, ZB + 0.30)], -0.05)
        corsa(CO, lato([(1.74, 0.0), (2.13, 0.0)], s), [(0.0, ZB + 0.21), (0.05, ZB + 0.225), (0.05, ZB + 0.27), (0.0, ZB + 0.30)], -0.05)


# ---- ordini ----------------------------------------------------------------------------------------------------------------------
def base(a, b, d, z0, z1):
    """base attica di lesena."""
    h = z1 - z0
    corsa(CO, [(a, -0.3), (a, d), (b, d), (b, -0.3)], [(0.075, z0), (0.075, z0 + 0.30 * h), (0.085, z0 + 0.34 * h), (0.085, z0 + 0.50 * h), (0.045, z0 + 0.56 * h), (0.035, z0 + 0.66 * h), (0.055, z0 + 0.72 * h), (0.055, z0 + 0.84 * h), (0.0, z1 + 0.02)], -0.2)


def lesena(D, a, b, d, n, alto=False):
    z0, zf, zk, zc = (YB, YF, YK, YC) if alto else (ZB, ZF, ZK, ZC)
    base(a, b, d, z0 - 0.01, zf)
    lca.lesena(a, b, d, zf - 0.02, zk, zf + 0.01 if alto else 4.42, n)
    lsi.capitello(D, SF, a, b, d, zk, zc)
    h = zc - zk
    prisma(CO, [(a + 0.01, zk), (b - 0.01, zk), (b + 0.02, zc - 0.05), (a - 0.02, zc - 0.05)], d - 0.4, d - 0.02)
    lontana(SL, [(a - 0.01, zk), (b + 0.01, zk), (b + 0.03, zk + 0.55 * h), (b + 0.09, zc - 0.05), (b + 0.09, zc), (a - 0.09, zc), (a - 0.09, zc - 0.05), (a - 0.03, zk + 0.55 * h)], d - 0.2, d + 0.09)


def colonna(D, x, d, r, alto=False):
    z0, zf, zk, zc = (YB, YF, YK, YC) if alto else (ZB, ZF, ZK, ZC)
    h, k = zf - z0, r[0] / 0.29
    box(CO, x - r[0] - 0.10 * k, x + r[0] + 0.10 * k, z0 - 0.01, z0 + 0.28 * h, -0.1, d + r[0] + 0.10 * k)
    lathe(CO, x, d, 0.0, [(z0 + 0.26 * h, r[0] + 0.07 * k), (z0 + 0.34 * h, r[0] + 0.095 * k), (z0 + 0.48 * h, r[0] + 0.095 * k), (z0 + 0.55 * h, r[0] + 0.055 * k), (z0 + 0.66 * h, r[0] + 0.040 * k), (z0 + 0.72 * h, r[0] + 0.060 * k), (z0 + 0.84 * h, r[0] + 0.060 * k), (z0 + 0.90 * h, r[0] + 0.02), (zf + 0.04, r[0] - 0.01)], seg=24)
    lsi.fusto(LI, SO, x, d, zf - 0.01, zk - 0.08, r[0], r[1], zf + 0.01 if alto else 4.42, 20)
    lsi.capitello_tondo(D, SF, x, d, r[1], zk, zc)
    lathe(CO, x, d, 0.0, [(zk - 0.1, r[1] - 0.05), (zk + 0.3, r[1] - 0.02), (zc - 0.05, r[1] + 0.06)], seg=12)
    lontano_tornito(LS, x, d, [(zf, r[0]), (zk, r[1])], 10)
    lontano_tornito(LE, x, d, [(z0, r[0] + 0.10), (zf - 0.03, r[0] + 0.05), (zf + 0.02, r[0] - 0.05)], 10)
    lontano_tornito(SL, x, d, [(zk - 0.05, r[1] + 0.01), (zk + 0.4, r[1] + 0.07), (zc, r[1] + 0.15)], 8)


ARCH = [(0.0, 0.0), (0.0, 0.10), (0.012, 0.105), (0.015, 0.23), (0.028, 0.235), (0.035, 0.32), (0.055, 0.345), (0.060, 0.40), (0.0, 0.415)]
#        letto, fondo dei dentelli, ovoli, gocciolatoio
CORN = [(0.0, 0.0), (0.025, 0.02), (0.045, 0.055), (0.050, 0.065), (0.050, 0.195), (0.115, 0.20), (0.150, 0.275), (0.30, 0.282), (0.30, 0.375), (0.325, 0.385), (0.35, 0.43), (0.0, 0.445)]
CIMA = [(0.30, 0.425), (0.355, 0.43), (0.36, 0.45), (0.385, 0.47), (0.415, 0.515), (0.415, 0.545), (0.0, 0.57)]


def trabeazione(m, za, zr, zc, zt, uova):
    """architrave, fregio liscio, cornice a dentelli; la gola più alta sta solo ai lati, in mezzo passa al timpano."""
    pl = due(m)
    k, c = (zr - za) / 0.85, (zt - zc) / 0.55
    corsa(CO, pl, [(o, za + h * k) for o, h in ARCH], -0.2)
    corsa(MU, pl, [(-0.002, za + 0.40 * k), (-0.002, zc + 0.01)], -0.2)
    corsa(CO, pl, [(o, zc + h * c) for o, h in CORN], -0.3)
    lsi.dentelli(CF, pl, zc + 0.075 * c, zc + 0.19 * c, 0.05, 0.115, 0.135 if uova else 0.115, 0.14)
    if uova:
        ovoli(pl, 0.115, zc + 0.198 * c, zc + 0.276 * c, 0.105, 0.045)
    for s in LAT:
        q = [p for p in m if p[0] > m[3][0] + 0.02]        # dal fianco della colonna in fuori
        q = [(m[3][0] + 0.40, q[0][1])] + q[1:] if q[1][0] > m[3][0] + 0.40 else [(m[3][0] + 0.42, 0.0)] + q[2:]
        corsa(SP, lato(q, s), [(o, zc + h * c) for o, h in CIMA], -0.4)


def ordini(D):
    for s in LAT:
        lesena(D, *tra(s, 4.24, 4.83), 0.14, 7)
        lesena(D, *tra(s, 2.32, 3.04), 0.12, 8)
        colonna(D, s * XB, DB, RB)
        lesena(D, *tra(s, 4.19, 4.70), 0.12, 7, True)
        lesena(D, *tra(s, 2.32, 2.93), 0.10, 8, True)
        colonna(D, s * XA, DA, RA, True)
        # piedistalli dell'ordine alto
        pl = lato(DADI, s)
        corsa(MU, pl, [(0.0, ZT - 0.2), (0.0, 10.88)], -0.2)
        corsa(CO, pl, [(0.0, 10.84), (0.02, 10.88), (0.045, 10.93), (0.085, 10.97), (0.09, 11.03), (0.0, 11.055)], -0.25)
        corsa(SP, pl, [(0.05, 11.03), (0.075, 11.035), (0.0, 11.075)], -0.25)
        box(MU, *tra(s, 2.10, 2.75), 9.3, 11.06, -0.1, 0.60)
        # la fascetta che corre fra i collarini, sopra le nicchie
        for a, b, z in ((3.05, 4.24, 7.44), (2.94, 4.19, 14.70)):
            corsa(CO, lato([(a, 0.0), (b, 0.0)], s), [(0.0, z - 0.03), (0.03, z - 0.02), (0.045, z + 0.03), (0.045, z + 0.05), (0.0, z + 0.07)], -0.05)
    trabeazione(BASSA, ZC, ZR, ZR, ZT, True)
    trabeazione(ALTA, YC, YR, YR, YT, False)


# ---- timpani ---------------------------------------------------------------------------------------------------------------------
def cornice_timpano(linea, d, uova, e=1.0):
    """cornice a dentelli lungo una linea del prospetto; d = filo della trabeazione sulle colonne, linea = l'orlo di sopra."""
    p = [(-0.60, d), (-0.57, d + 0.03), (-0.54, d + 0.05), (-0.41, d + 0.05), (-0.40, d + 0.115), (-0.31, d + 0.15), (-0.305, d + 0.30), (-0.19, d + 0.30), (-0.17, d + 0.35), (-0.13, d + 0.36), (-0.03, d + 0.415), (0.0, d + 0.415)]
    sagoma(CO, linea, [(h * e, o) for h, o in p], 0.0, -0.15)
    sagoma(SP, linea, [(-0.05 * e, d + 0.405), (-0.03 * e, d + 0.419), (0.004, d + 0.419), (0.02, d + 0.36)], 0.0, -0.15)
    dentelli_su(linea, -0.535 * e, -0.42 * e, d - 0.05, d + 0.115, 0.135 if uova else 0.115)
    if uova:
        for x, z, tx, tz in in_fila(linea, 0.105):
            uovo(x + tz * 0.355 * e, z - tx * 0.355 * e, tx, tz, 0.105, 0.09, d + 0.12, 0.045)


def timpani():
    n, r, zc = 28, 4.38, 6.40
    a = math.asin(3.21 / r)
    cornice_timpano([(r * math.sin(t), zc + r * math.cos(t)) for t in (-a + 2 * a * k / n for k in range(n + 1))], 0.66, True)
    cornice_timpano([(-3.03, 16.225), (0.0, 17.73), (3.03, 16.225)], 0.53, False, 0.92)
    for s in LAT:
        box(MU, *tra(s, 2.12, 2.75), 16.2, 17.45, -0.70, -0.20)
        box(SP, *tra(s, 2.08, 2.79), 17.43, 17.52, -0.74, -0.16)


def lingua(r, z, h, w, esce):
    """foglia liscia che sale e si arriccia in fuori; r = dove nasce, esce = quanto sporge la punta."""
    v, n = [], 0
    for o, t, k in ((0.0, 0.0, 0.60), (0.02, 0.30, 0.90), (0.10, 0.58, 1.05), (0.34, 0.80, 1.10), (0.70, 0.95, 1.05), (0.98, 0.94, 0.85), (1.02, 0.80, 0.45)):
        a, b, m = r + esce * o, z + h * t, w * k / 2
        su = 0.55 if o > 0.2 else 0.15                     # verso la punta lo spessore è in altezza, non in fuori
        v += [kit.P(-m, b - m * su, a - m * 0.35), kit.P(0, b + 0.010 * su, a + 0.022 * (1 - su)), kit.P(m, b - m * su, a - m * 0.35), kit.P(0, b - 0.045 * su, a - 0.035 * (1 - su))]
        n += 1
    kit.add(SF, v, [[4 * i + e, 4 * i + (e + 1) % 4, 4 * i + 4 + (e + 1) % 4, 4 * i + 4 + e] for i in range(n - 1) for e in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


def pigna(D, x, z, d):
    """pinnacolo: un vaso di foglie lisce arricciate con la pigna in punta."""
    box(CO, x - 0.17, x + 0.19, z - 0.1, z + 0.09, d - 0.18, d + 0.18)
    lathe(CO, x, d, z, [(0.08, 0.155), (0.13, 0.150), (0.17, 0.130), (0.22, 0.143), (0.30, 0.150), (0.40, 0.138), (0.52, 0.112), (0.64, 0.112), (0.76, 0.108), (0.88, 0.090), (1.04, 0.084), (1.10, 0.092), (1.20, 0.090), (1.28, 0.066), (1.33, 0.025)], seg=10)
    for zf, r, h, w, esce, m, a in ((0.24, 0.145, 0.22, 0.12, 0.060, 5, 0.0), (0.42, 0.115, 0.40, 0.15, 0.140, 5, 0.63), (0.56, 0.105, 0.36, 0.13, 0.090, 5, 0.0), (0.84, 0.082, 0.20, 0.09, 0.035, 5, 0.63), (1.04, 0.080, 0.22, 0.10, -0.012, 5, 0.0)):
        for i in range(m):
            prima = scultura.volto(x, d, 2 * math.pi * i / m + a)
            lingua(r - 0.012, z + zf, h, w, esce)
            kit.frame[:] = prima
    for i in range(12):                                    # la punta a scaglie
        prima = scultura.volto(x, d, 2.4 * i)
        balla(SF, 0, z + 1.27 + 0.010 * i, 0.062 - 0.0045 * i, 0.022, 5)
        kit.frame[:] = prima
    lontano_tornito(SL, x, d, [(z + 0.09, 0.15), (z + 0.30, 0.16), (z + 0.55, 0.12), (z + 0.80, 0.24), (z + 0.90, 0.10), (z + 1.15, 0.10), (z + 1.38, 0.02)], 7)


# ---- campate con le nicchie ------------------------------------------------------------------------------------------------------
def mostra(c, zg, zs, r, w):
    """fascia modanata attorno a una nicchia: dritta sui lati, ad arco sopra."""
    d, f = [arco_vano(c, zg, zs, q, 18)[1:] + [(c - q, zg)] for q in (r, r + w)]
    aperto(CO, d, f, [(0, -0.06), (0, 0.025), (0.30, 0.03), (0.36, 0.055), (0.85, 0.065), (1, 0.05), (1, -0.06)])


def aperto(mat, dentro, fuori, prof):
    """come anello(), ma la fascia comincia e finisce: non si richiude sotto."""
    m = len(prof)
    v = [kit.P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, e) for a, b in zip(dentro, fuori) for t, e in prof]
    kit.add(mat, v, [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(len(dentro) - 1) for k in range(m)] + [list(range(m)), list(range(len(v) - m, len(v)))[::-1]])


def conchiglia(c, zs, r, fondo, giu, n):
    """la valva nella calotta. Ogni spicchio è fatto di tre tratti corti: intero e così curvo, Blender ne sbaglia il verso delle facce."""
    a0, a1, h = -0.50, math.pi + 0.50, giu / r

    def punto(x, z, su):
        q = 1 - x * x - (z * z if z > 0 else 0)
        k = 1 - su / r                                     # la costola esce verso il centro della nicchia, non verso la piazza
        return kit.P(c + r * x * k, zs + r * z * k, -0.015 - fondo * 0.95 * math.sqrt(max(0.0, q)) * k)
    for i in range(n):
        a, b = (a0 + (a1 - a0) * (i + e) / n for e in (0.05, 0.95))
        for j, (q0, q1) in enumerate(((0.12, 0.40), (0.39, 0.70), (0.69, 0.97))):
            v = []
            for q in (q0, q1):
                for e, su in ((a, 0.0), ((a + b) / 2, 0.012 + 0.075 * q * r / 0.44), (b, 0.0)):
                    v.append(punto(math.cos(e) * 0.985 * q, -h + (math.sin(e) * 0.985 + h) * q, su + 0.002 * j))
            kit.add(CF, v, [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5], [2, 1, 0], [3, 4, 5]])
    balla(CF, c, zs - giu, -fondo * 0.80, 0.15 * r, 6)


def nicchie(D):
    for s, santo in ((-1, "santo_sx"), (1, "santo_dx")):
        c = s * CN
        lsi.conca(NI, None, c, 0.465, 3.90, 5.55, 0.50, -0.02, 14, 5)
        mostra(c, 3.80, 5.55, 0.458, 0.117)
        box(NI, c - 0.46, c + 0.46, 3.90, 3.985, -0.55, 0.0)
        corsa(CO, [(c - 0.40, 0.0), (c + 0.40, 0.0)], [(0.0, 3.80), (0.03, 3.82), (0.05, 3.87), (0.085, 3.90), (0.09, 3.97), (0.0, 3.985)], -0.1)
        box(SC, c - 0.37, c + 0.37, 3.97, 4.035, -0.45, 0.04)
        cs = c + (0.02 if s < 0 else 0.04)
        posa(SC, D[santo], cs, 4.02, -0.17)
        pezzi, x, z, d, k = D[santo.replace("santo", "testa")]
        for q in pezzi:
            posa(SC, q, cs + x, 4.02 + z, -0.17 + d, k)
        lontana(SC, [(c + x, z) for x, z in ((-0.27, 4.02), (0.28, 4.02), (0.33, 5.2), (0.10, 5.42), (0.10, 5.70), (-0.10, 5.70), (-0.10, 5.42), (-0.33, 5.2))], -0.35, 0.02)
        if s > 0:                                          # l'aureola, un disco piatto
            v = [kit.P(c - 0.01 + r * math.cos(t), 5.715 + h + 0.30 * r * math.sin(t), -0.13 + r * math.sin(t)) for r, h in ((0.05, 0.0), (0.158, 0.0), (0.166, 0.012), (0.158, 0.026), (0.05, 0.030)) for t in (2 * math.pi * k / 20 for k in range(20))]
            kit.add(SC, v, [list(range(20)), list(range(80, 100))[::-1]] + [[20 * r + k, 20 * r + 20 + k, 20 * r + 20 + (k + 1) % 20, 20 * r + (k + 1) % 20] for r in range(4) for k in range(20)])
        # specchio di sotto e tabella di sopra con la testina alata
        anello(CO, rett(c - 0.45, c + 0.45, 2.95, 3.54), rett(c - 0.48, c + 0.48, 2.92, 3.57), [(0, -0.01), (0, 0.012), (1, 0.012), (1, -0.01)])
        prisma(PA, [(c + x, z) for x, z in ((-0.49, 6.47), (-0.30, 6.47), (-0.30, 6.64), (0.30, 6.64), (0.30, 6.47), (0.49, 6.47), (0.49, 7.36), (-0.49, 7.36))], -0.05, 0.035)
        for p, q in (((-0.49, 7.36), (-0.49, 6.47)), ((-0.49, 6.47), (-0.30, 6.47)), ((-0.30, 6.47), (-0.30, 6.64)), ((-0.30, 6.64), (0.30, 6.64)), ((0.30, 6.64), (0.30, 6.47)), ((0.30, 6.47), (0.49, 6.47)), ((0.49, 6.47), (0.49, 7.36))):
            nastro(CO, [(c + p[0], p[1]), (c + q[0], q[1])], 0.035, 0.0, 0.055)
        posa(SF, D["cherubino"], c, 6.52, 0.02, 0.92)
        lontana(SC, [(c + x, z) for x, z in ((-0.29, 6.60), (-0.20, 6.38), (0.20, 6.38), (0.29, 6.60), (0.08, 6.66), (-0.08, 6.66))], 0.0, 0.07)
        ghirlanda(D, c, 7.95, 0.52, 0.43, 0.088)
        # ordine alto: nicchia vuota con la conchiglia, davanzale, cartella, festone
        lsi.conca(NI, None, c, 0.475, 11.60, 13.24, 0.46, -0.02, 14, 5)
        conchiglia(c, 13.24, 0.475, 0.46, 0.22, 17)
        mostra(c, 11.62, 13.24, 0.468, 0.117)
        corsa(CO, [(c - 0.60, -0.02), (c - 0.60, 0.0), (c + 0.60, 0.0), (c + 0.60, -0.02)], [(0.0, 11.48), (0.03, 11.50), (0.045, 11.56), (0.08, 11.59), (0.085, 11.65), (0.0, 11.67)], -0.1)
        box(NI, c - 0.47, c + 0.47, 11.58, 11.67, -0.50, 0.0)
        cartella(D, c, 14.28)
        ghirlanda(D, c, 15.18, 0.50, 0.40, 0.080)


def ghirlanda(D, c, z, h, giu, grosso):
    """festone di foglie sotto l'architrave, col nastro annodato sopra."""
    lsi.festone(D, SF, c - h, c + h, z - 0.06, giu, 0.0, grosso)
    for s in LAT:
        nastro(SF, curva([(c + s * h * 0.98, z - 0.05), (c + s * h * 0.70, z + 0.045), (c + s * h * 0.42, z - 0.01), (c + s * h * 0.30, z - 0.10), (c + s * h * 0.12, z - 0.12)], 3), 0.045, -0.01, 0.045)
        chiocciola(SF, c + s * h * 0.10, z - 0.06, 0.070, -0.01, 0.055, -s, 1.4, 0.36)
    q = [(c - h * math.cos(math.pi * k / 8), z - 0.02 - giu * math.sin(math.pi * k / 8)) for k in range(9)]
    lontana(SL, q + [(c + h * 0.5, z - 0.22 * giu), (c, z - 0.45 * giu), (c - h * 0.5, z - 0.22 * giu)], 0.0, 0.10)


def cartella(D, c, z):
    """targa liscia dentro una cornice di cuoio arrotolato."""
    prisma(PA, rett(c - 0.44, c + 0.44, z - 0.27, z + 0.27), -0.03, 0.045)
    anello(CO, rett(c - 0.40, c + 0.40, z - 0.23, z + 0.23), rett(c - 0.44, c + 0.44, z - 0.27, z + 0.27), [(0, 0.0), (0, 0.055), (1, 0.065), (1, 0.0)])
    for s in LAT:
        for t in LAT:
            K = lambda a, b: (c + s * a, z + t * b)
            nastro(CO, [K(0.30, 0.355), K(0.52, 0.355), K(0.52, 0.24), K(0.475, 0.20)], 0.045, -0.02, 0.060)
            nastro(CO, curva([K(0.30, 0.355), K(0.24, 0.31), K(0.10, 0.30), K(0.05, 0.36)], 3), 0.045, -0.02, 0.060)
            nastro(CO, curva([K(0.475, 0.20), K(0.50, 0.12), K(0.485, 0.03)], 3), 0.045, -0.02, 0.060)
            chiocciola(SF, *K(0.17, 0.325), 0.055, -0.01, 0.080, s * t, 1.2, 0.40)
            chiocciola(SF, *K(0.50, 0.085), 0.050, -0.01, 0.075, -s * t, 1.2, 0.40)
    box(CO, c - 0.03, c + 0.03, z + 0.27, z + 0.37, -0.02, 0.055)
    lontana(CO, rett(c - 0.52, c + 0.52, z - 0.35, z + 0.35), -0.02, 0.05)


# ---- portale ---------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.30
    box(BU, -1.2, 1.2, SOGLIA - 0.1, 6.1, -0.72, -0.60)
    for s in LAT:
        box(PO, *tra(s, 0.006, 1.075), SOGLIA, 5.90, d - 0.07, d)
        for a, b in ((0.03, 0.27), (0.335, 0.755), (0.82, 1.055)):
            for z0, z1 in ((1.73, 1.88), (1.95, 2.55), (2.64, 2.87), (2.94, 3.57), (3.63, 3.85), (3.92, 4.55), (4.62, 4.85), (4.91, 5.50), (5.56, 5.83)):
                x0, x1 = tra(s, a, b)
                anello(PO, rett(x0 + 0.045, x1 - 0.045, z0 + 0.04, z1 - 0.04), rett(x0, x1, z0, z1), [(0, d - 0.01), (0, d + 0.008), (0.55, d + 0.034), (1, d + 0.028), (1, d - 0.01)])
                cx, cz, e = (x0 + x1) / 2, (z0 + z1) / 2, 0.055
                if z1 - z0 > 0.2:                          # cuscino a punta di diamante
                    hx, hz = (x1 - x0) / 2 - 0.055, (z1 - z0) / 2 - 0.055
                    k = max(0.0, 1 - e / min(hx, hz))
                    v = [kit.P(cx + p * hx * q, cz + r * hz * q, d + o) for q, o in ((1, 0.0), (k, 0.030)) for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    kit.add(PO, v, [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    box(PO, -0.022, 0.022, SOGLIA, 5.90, d - 0.01, d + 0.045)
    box(PO, -1.07, 1.07, 3.87, 3.90, d - 0.01, d + 0.04)


def candelabro(s):
    """fascio di frutti e foglie legati, dallo scalino fino al mascherone."""
    c = s * 1.625
    box(CO, *tra(s, 1.52, 1.735), SOGLIA - 0.4, 5.90, -0.1, 0.085)
    n, p = 12, 0.350
    for i in range(n):
        z = 5.70 - p * i
        for zz, righe in ((z + 0.085, (-0.042, 0.042)), (z + 0.015, (-0.070, 0.0, 0.070)), (z - 0.06, (-0.045, 0.045)), (z - 0.115, (0.0,))):
            for x in righe:
                if i % 3 == 2:
                    balla(SF, c + x * 1.1, zz, 0.125, 0.046, 6)
                else:
                    scaglia(SF, c + x * 1.1, zz, 0.0, 1.0 if i % 3 else -1.0, 0.092, 0.120, 0.085, 0.085)
        box(CO, c - 0.075, c + 0.075, z - 0.215, z - 0.185, 0.0, 0.118)
        box(CO, c - 0.030, c + 0.030, z - 0.26, z - 0.14, 0.0, 0.110)
        lontana(SL, [(c - 0.05, z - 0.14), (c + 0.05, z - 0.14), (c + 0.095, z), (c + 0.06, z + 0.12), (c - 0.06, z + 0.12), (c - 0.095, z)], 0.0, 0.135)


def portale(D):
    # stipiti e architrave a fasce, con l'ultima fascia a foglioline
    w = 0.42
    d = [(-1.08, SOGLIA - 0.4), (-1.08, 5.92), (1.08, 5.92), (1.08, SOGLIA - 0.4)]
    prof = [(0, -0.45), (0, 0.055), (0.28, 0.055), (0.31, 0.075), (0.50, 0.075), (0.53, 0.095), (0.72, 0.10), (0.75, 0.125), (0.97, 0.130), (1.0, 0.115), (1.0, -0.1)]
    f = [(-1.08 - w, SOGLIA - 0.4), (-1.08 - w, 5.92 + w), (1.08 + w, 5.92 + w), (1.08 + w, SOGLIA - 0.4)]
    aperto(CO, d, f, prof)
    r = 1.08 + 0.86 * w
    for s in LAT:                                          # tralcio: foglioline a destra e a sinistra di un filo che ondeggia
        for i in range(37):
            z = 1.75 + 0.123 * i
            q = 1 if i % 2 else -1
            scaglia(SF, s * r + 0.018 * q, z, 0.75 * q, 0.65, 0.050, 0.085, 0.125, 0.024)
    for i in range(24):
        q = 1 if i % 2 else -1
        scaglia(SF, -1.42 + 0.1235 * i, 5.92 + 0.86 * w + 0.018 * q, 0.65, 0.75 * q, 0.050, 0.085, 0.125, 0.024)
    for s in LAT:
        candelabro(s)
        c = s * 1.625
        box(CO, *tra(s, 1.50, 1.75), 5.88, 6.86, -0.1, 0.075)
        posa(SF, D["maschera"], c, 5.99, 0.10, 0.95)
        box(CO, c - 0.125, c + 0.125, 6.085, 6.125, -0.05, 0.24)
        posa(SF, D["telamone"], c, 6.12, 0.13, 0.93, s)
        lontana(SC, [(c + x, z) for x, z in ((-0.09, 6.10), (0.09, 6.10), (0.13, 6.62), (0.05, 6.84), (-0.05, 6.84), (-0.13, 6.62))], 0.0, 0.20)
        for q in LAT:
            chiocciola(SF, c + q * 0.105, 6.80, 0.05, 0.02, 0.24, -q, 1.2, 0.4)
        posa(SF, D["fregio"], 0, 6.585, 0.055, 1.0, -s)
        posa(SF, D["volante"], s * -0.36 * -1, 6.12, 0.12, 0.95, -s)
    posa(SF, D["busto"], 0, 6.585, 0.055)
    box(CO, -1.51, 1.51, 6.33, 6.86, -0.1, 0.055)
    box(SO, -1.47, 1.47, 6.385, 6.775, -0.1, 0.060)
    lontana(SL, rett(-1.47, 1.47, 6.40, 6.76), 0.05, 0.085, False)
    # il panno teso fra i due angioletti
    p = curva([(-0.17, 6.265), (-0.09, 6.245), (0.0, 6.24), (0.09, 6.245), (0.17, 6.265)], 2)
    prisma(SC, [(-0.185, 5.95), (0.185, 5.95)] + [(x, z) for x, z in p[::-1]], 0.08, 0.158)
    for x in (-0.165, -0.12, 0.12, 0.165):
        nastro(SC, [(x, 6.25), (x * 1.08, 5.955)], 0.022, 0.10, 0.176)
    # trabeazione del portale
    pl = [(-1.76, -0.1), (-1.76, 0.20), (-1.49, 0.20), (-1.49, 0.06), (1.49, 0.06), (1.49, 0.20), (1.76, 0.20), (1.76, -0.1)]
    corsa(CO, pl, [(0.0, 6.78), (0.02, 6.80), (0.045, 6.85), (0.05, 6.86), (0.05, 6.985), (0.11, 6.99), (0.14, 7.05), (0.29, 7.055), (0.29, 7.13), (0.31, 7.14), (0.335, 7.17), (0.0, 7.18)], -0.12)
    lsi.dentelli(CF, pl, 6.875, 6.98, 0.05, 0.11, 0.092, 0.12)
    ovoli(pl, 0.11, 6.985, 7.05, 0.085, 0.036)
    timpano_portale(D)
    # targa di marmo scuro e capochiave a croce
    box(LG, -2.10, -1.86, 4.82, 4.98, 0.0, 0.02)
    for a, b, h, k in ((-4.55, 6.72, 0.035, 0.17), (-4.55, 6.75, 0.13, 0.03)):
        prisma(LG, [(a - h, b), (a, b - k), (a + h, b), (a, b + k)], 0.12, 0.185)


def timpano_portale(D):
    fin = 0.44                                             # dove si spezza, per far posto al medaglione
    for s in LAT:
        q = [(-2.12, 7.215), (-fin, 7.215 + (2.12 - fin) * 0.385)]
        linea = q if s < 0 else [(-x, z) for x, z in q[::-1]]
        o = 0.20
        sagoma(CO, linea, [(-0.33, o), (-0.31, o + 0.03), (-0.22, o + 0.04), (-0.215, o + 0.10), (-0.165, o + 0.13), (-0.16, o + 0.27), (-0.10, o + 0.27), (-0.08, o + 0.30), (-0.02, o + 0.335), (0.0, o + 0.335)], 0.0, -0.1)
        for a, b, tx, tz in in_fila(linea, 0.092):
            if abs(a) < 1.55:
                e = 0.026
                prisma(CF, [(a + tx * u - tz * h, b + tz * u + tx * h) for u, h in ((-e, -0.31), (e, -0.31), (e, -0.225), (-e, -0.225))], o - 0.03, o + 0.10)
                uovo(a + tz * 0.19, b - tx * 0.19, tx, tz, 0.09, 0.06, o + 0.105, 0.036)
        prisma(MU, [(s * 1.95, 7.16), (s * 0.2, 7.16), (s * 0.2, 7.80), (s * 0.44, 7.70)][::-s], -0.05, 0.10)
        for i in range(6):                                 # il mazzo di frutta accanto al medaglione
            z = 7.60 - 0.075 * i
            for x in ((-0.045, 0.045) if i % 2 else (-0.075, 0.0, 0.075)):
                balla(SF, s * 0.455 + x * (0.75 + 0.06 * i), z, 0.32 + 0.02 * (x == 0), 0.052, 6)
        lontana(SL, [(s * 0.455 + x, z) for x, z in ((-0.10, 7.18), (0.10, 7.18), (0.08, 7.65), (-0.08, 7.65))], 0.1, 0.38)
        posa(SC, D["seduto"], s * 1.53, 7.52, 0.36, 0.98, -s)
        lontana(SC, [(s * x, z) for x, z in ((1.78, 7.36), (1.40, 7.52), (1.32, 7.95), (1.45, 8.18), (1.60, 8.18), (1.68, 7.80))][::s], 0.22, 0.50)
        posa(SC, D["orante"], s * 0.80, 7.78, 0.36, 0.98, -s)
        lontana(SC, [(s * x, z) for x, z in ((1.00, 7.68), (0.72, 7.84), (0.52, 8.22), (0.70, 8.46), (0.86, 8.46), (1.05, 8.25), (0.88, 8.05))][::s], 0.22, 0.48)
    # medaglione: ovale con la Madonna, cornice accartocciata, testine alate sotto e sopra, il Bambino in cima
    c, z, n = -0.02, 7.68, 28
    d0 = 0.30
    prisma(SO, giro(c, z, 0.31, 0.39, n), -0.05, d0 + 0.03)
    anello(CO, giro(c, z, 0.295, 0.375, n), giro(c, z, 0.40, 0.47, n), [(0, 0.0), (0, d0 + 0.075), (0.35, d0 + 0.095), (0.60, d0 + 0.075), (1, d0 + 0.055), (1, 0.0)])
    posa(SC, D["madonna"], c - 0.01, z + 0.02, d0 + 0.02, 1.02)
    kit.add(CO, *corona_disco(c - 0.015, z + 0.23, 0.135, d0, d0 + 0.040, 18))
    for s in LAT:
        for x, zz, r, v in ((0.40, 8.03, 0.085, -s), (0.43, 7.62, 0.070, s), (0.30, 8.13, 0.075, s), (0.34, 7.30, 0.075, s)):
            kit.add(CO, *corona_disco(c + s * x, zz, r * 0.93, 0.05, d0 + 0.07, 10))
            chiocciola(SF, c + s * x, zz, r, d0 + 0.02, d0 + 0.115, v, 1.4, 0.34)
        nastro(CO, curva([(c + s * 0.40, 7.98), (c + s * 0.36, 7.86), (c + s * 0.42, 7.68)], 3), 0.075, 0.05, d0 + 0.075)
        nastro(CO, curva([(c + s * 0.42, 7.58), (c + s * 0.39, 7.44), (c + s * 0.32, 7.34)], 3), 0.075, 0.05, d0 + 0.075)
        nastro(CO, curva([(c + s * 0.40, 8.09), (c + s * 0.24, 8.20), (c + s * 0.08, 8.16)], 3), 0.085, 0.05, d0 + 0.075)
    lontana(SC, giro(c, z, 0.46, 0.53, 12), 0.0, d0 + 0.06)
    lontana(PA, giro(c, z, 0.29, 0.37, 10), d0, d0 + 0.07, False)
    posa(SF, D["cherubino"], c, 7.29, d0 + 0.03, 0.80)
    posa(SF, D["cherubino"], c, 8.25, d0 + 0.05, 0.92)
    box(CO, c - 0.16, c + 0.16, 8.18, 8.35, 0.1, d0 + 0.17)
    posa(SC, D["bambino"], c, 8.345, d0 + 0.05, 1.0)
    lontana(SC, [(c + x, z) for x, z in ((-0.10, 8.34), (0.10, 8.34), (0.10, 8.75), (0.27, 8.95), (0.10, 9.02), (0.07, 9.22), (-0.07, 9.22), (-0.10, 9.02), (-0.18, 9.10), (-0.16, 8.90), (-0.10, 8.75))], d0 - 0.05, d0 + 0.13)


# ---- finestrone ------------------------------------------------------------------------------------------------------------------
def finestrone(D):
    d = -0.10
    box(VT, -0.75, 0.75, 11.4, 14.08, d - 0.05, d - 0.02)
    for x in (-0.36, 0.0, 0.36):
        box(LG, x - 0.017, x + 0.017, 11.42, 14.07, d - 0.05, d + 0.02)
    for s in LAT:
        box(LG, *tra(s, 0.69, 0.75), 11.42, 14.07, d - 0.05, d + 0.03)
    for z in (12.38, 12.78, 13.19, 13.60, 14.03):
        box(LG, -0.70, 0.70, z - 0.02, z + 0.02, d - 0.05, d + 0.025)
    pr = [(0, -0.40), (0, 0.045), (0.45, 0.045), (0.52, 0.06), (0.90, 0.07), (1, 0.05), (1, -0.05)]
    aperto(CO, [(-0.74, 11.3), (-0.74, 14.07), (0.74, 14.07), (0.74, 11.3)], [(-0.89, 11.3), (-0.89, 14.23), (0.89, 14.23), (0.89, 11.3)], pr)
    # balcone finto: mensola, dadi a punta di diamante, balaustri, corrimano
    pl = [(-1.38, -0.05), (-1.38, 0.27), (1.38, 0.27), (1.38, -0.05)]
    corsa(CO, pl, [(-0.05, 11.18), (0.0, 11.24), (0.03, 11.28), (0.04, 11.36), (0.0, 11.37)], -0.3)
    box(CO, -1.36, 1.36, 11.3, 11.365, -0.1, 0.26)
    pl = [(-1.33, -0.05), (-1.33, 0.22), (1.33, 0.22), (1.33, -0.05)]
    corsa(CO, pl, [(0.0, 11.96), (0.02, 11.98), (0.045, 12.01), (0.045, 12.06), (0.0, 12.08)], -0.17)
    for s in LAT:
        x0, x1 = tra(s, 0.99, 1.33)
        box(MU, x0, x1, 11.34, 12.0, -0.05, 0.22)
        c, z, a, b = (x0 + x1) / 2, 11.67, 0.115, 0.235
        kit.add(CO, [kit.P(c - a, z - b, 0.215), kit.P(c + a, z - b, 0.215), kit.P(c + a, z + b, 0.215), kit.P(c - a, z + b, 0.215), kit.P(c, z - b + a, 0.275), kit.P(c, z + b - a, 0.275)], [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]])
        # colonnina scanalata, capitello, mensola a foglia
        x, e = s * 1.135, 0.13
        box(CO, x - 0.135, x + 0.135, 12.07, 12.11, -0.05, e + 0.135)
        lathe(CO, x, e, 0.0, [(12.10, 0.120), (12.14, 0.125), (12.17, 0.105), (12.19, 0.110), (12.22, 0.098), (13.0, 0.098), (13.90, 0.085), (13.91, 0.098), (13.94, 0.098), (13.95, 0.082), (14.1, 0.088), (14.20, 0.105)], seg=14)
        for k in range(12):
            t = 2 * math.pi * k / 12
            if math.sin(t) > -0.3:
                tube(LI, (x + 0.096 * math.cos(t), 12.25, e + 0.096 * math.sin(t)), (x + 0.083 * math.cos(t), 13.89, e + 0.083 * math.sin(t)), 0.013, seg=4)
        lsi.capitello_tondo(D, SF, x, e, 0.075, 13.95, 14.27)
        lontano_tornito(LS, x, e, [(12.1, 0.12), (12.2, 0.10), (13.93, 0.09), (14.27, 0.14)], 7)
        prisma(CO, rett(x - 0.115, x + 0.115, 14.26, 14.58), -0.05, 0.12)
        posa(SF, D["foglia"], x, 14.28, 0.11, 0.24, 1, kz=0.26)
        for q in LAT:
            chiocciola(SF, x + q * 0.075, 14.50, 0.055, 0.10, 0.20, -q, 1.2, 0.4)
    for k in range(6):
        x = -0.74 + 1.48 * (k + 0.5) / 6
        lathe(CF, x, 0.12, 11.36, [(0.0, 0.070), (0.05, 0.070), (0.08, 0.040), (0.20, 0.095), (0.30, 0.070), (0.46, 0.038), (0.53, 0.048), (0.55, 0.070), (0.61, 0.070)], seg=8)
        lontano_tornito(CO, x, 0.12, [(11.36, 0.07), (11.56, 0.09), (11.82, 0.04), (11.97, 0.06)], 5)
    # cornicetta e timpano curvo spezzato
    pl = [(-1.26, -0.05), (-1.26, 0.16), (-1.01, 0.16), (-1.01, 0.05), (1.01, 0.05), (1.01, 0.16), (1.26, 0.16), (1.26, -0.05)]
    corsa(CO, pl, [(0.0, 14.55), (0.03, 14.57), (0.035, 14.655), (0.08, 14.66), (0.095, 14.69), (0.18, 14.70), (0.18, 14.755), (0.215, 14.79), (0.0, 14.80)], -0.12)
    lsi.dentelli(CF, pl, 14.585, 14.65, 0.035, 0.080, 0.072, 0.1)
    for s in LAT:
        q = curva([(-1.485, 14.81), (-1.20, 15.01), (-0.88, 15.17), (-0.54, 15.26)], 4)
        linea = q if s < 0 else [(-x, z) for x, z in q[::-1]]
        sagoma(CO, linea, [(-0.20, 0.05), (-0.185, 0.16), (-0.125, 0.17), (-0.12, 0.22), (-0.085, 0.24), (-0.08, 0.32), (-0.03, 0.33), (0.0, 0.37), (0.012, 0.36)], 0.0, -0.05)
        for a, b, tx, tz in in_fila(linea, 0.072):
            if abs(a) < 1.17:
                prisma(CF, [(a + tx * u - tz * h, b + tz * u + tx * h) for u, h in ((-0.02, -0.18), (0.02, -0.18), (0.02, -0.13), (-0.02, -0.13))], 0.1, 0.205)


# ---- gradinata -------------------------------------------------------------------------------------------------------------------
ALZ, PED, NG = SOGLIA / 9, 0.405, 9


def gradinata():
    for i in range(NG):
        h, f, z = 2.156 + PED * i, 0.85 + PED * i, SOGLIA - ALZ * i
        pl = [(-h, -0.04), (-h, f), (h, f), (h, -0.04)]
        lastra(GR, pl, z - ALZ - 0.25, z - 0.045)
        corsa(GB, pl, [(0.0, z - 0.055), (0.022, z - 0.045), (0.030, z - 0.025), (0.022, z - 0.004), (0.0, z)], -0.41)
        lastra(GR, [(-h + 0.35, -0.04), (-h + 0.35, f - 0.35), (h - 0.35, f - 0.35), (h - 0.35, -0.04)], z - 0.10, z - 0.003)
    box(GR, -1.10, 1.10, 1.0, SOGLIA - 0.002, -0.62, 0.9)
    for s in LAT:                                          # corrimano di ferro sul basamento
        for (x0, z0), (x1, z1), d in (((2.10, 2.31), (2.90, 2.08), 0.88), ((3.02, 2.00), (4.90, 1.06), 0.40)):
            tube(FE, (s * x0, z0, d), (s * x1, z1, d), 0.020, seg=6)
            for t in (0.12, 0.88):
                x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                tube(FE, (s * x, z - 0.05, d - 0.28 if d < 0.5 else d - 0.12), (s * x, z, d), 0.012, seg=5)
                balla(FE, s * x, z - 0.055, d - 0.02, 0.030, 6)


# ---- corpo della chiesa ----------------------------------------------------------------------------------------------------------
NAV, TRA, COR = (4.85, -2.40, -15.65, 16.9, 18.15), (8.82, -15.65, -24.95, 17.3, 18.9), (4.25, -24.95, -30.55, 15.6, 16.7)


def falde(asse, a, b, c, e, zg, zc, sporto=0.22, capi=(1, 1)):
    """tetto a due falde: asse 'd' (colmo verso il fondo) o 'x'; a..b lungo il colmo, c..e di traverso; capi = dove sporge sul timpano."""
    m = (c + e) / 2
    P = (lambda u, w, z: kit.P(w, z, u)) if asse == "d" else (lambda u, w, z: kit.P(u, z, w))
    a, b = a - 0.12 * capi[0], b + 0.12 * capi[1]
    k = (zc - zg) / abs(e - m) * sporto
    q = [(c - sporto, zg - k), (m, zc), (e + sporto, zg - k), (e + sporto, zg - k - 0.09), (m, zc - 0.09), (c - sporto, zg - k - 0.09)]
    v = [P(u, w, z) for u in (a, b) for w, z in q]
    f = [[0, 1, 4, 5], [1, 2, 3, 4], [6, 11, 10, 7], [7, 10, 9, 8]] + [[i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6] for i in range(6)]
    kit.add(TE, v, f)
    p0, p1 = ((m, zc + 0.02, a), (m, zc + 0.02, b)) if asse == "d" else ((a, zc + 0.02, m), (b, zc + 0.02, m))
    tube(TE, p0, p1, 0.11, seg=6)


def corpi():
    # terrazzino dietro la facciata
    lastra(LA, [(-4.60, -0.70), (4.60, -0.70), (4.60, -2.38), (-4.60, -2.38)], -0.4, 15.72)
    lastra(TT, [(-4.58, -0.71), (4.58, -0.71), (4.58, -2.39), (-4.58, -2.39)], 15.68, 15.76)
    w, d0, d1, zg, zc = NAV
    lastra(LA, [(-w, d0), (w, d0), (w, d1), (-w, d1)], -0.4, zg - 0.02)
    prisma(LA, [(-w, zg - 0.05), (w, zg - 0.05), (0, zc - 0.06)], d0 - 0.5, d0)
    falde("d", d1 - 1.5, d0, -w, w, zg, zc, 0.22, (0, 1))
    for s in LAT:                                          # fianchi: paraste e lunette (quelle a sud si vedono nella foto aerea)
        p, q = ((w, d0), (w, d1)) if s > 0 else ((-w, d1), (-w, d0))
        h, prima = scultura.su_faccia(p, q)
        pl = [(-h, 0.0), (h, 0.0)]
        corsa(CO, pl, [(0.0, zg - 0.42), (0.05, zg - 0.36), (0.08, zg - 0.26), (0.17, zg - 0.16), (0.18, zg - 0.08), (0.0, zg - 0.05)], -0.2)
        for k in range(4):
            x = -h + 0.35 + (2 * h - 0.7) * k / 3
            box(LE, x - 0.35, x + 0.35, 9.0, zg - 0.40, -0.1, 0.18)
        for k in range(3):
            x = -h + 0.35 + (2 * h - 0.7) * (k + 0.5) / 3
            v = [(x - 1.05, 14.6), (x + 1.05, 14.6)] + [(x + 1.05 * math.cos(t), 14.6 + 1.05 * math.sin(t)) for t in (math.pi * j / 12 for j in range(1, 12))]
            solido(VT, v, [], -0.05, 0.012)
            anello(CO, v, [(x + (a - x) * 1.13, 14.6 + (b - 14.6) * 1.13 - (0.13 if b < 14.61 else 0.0)) for a, b in v], [(0, -0.02), (0, 0.10), (1, 0.09), (1, -0.02)])
            for a in (-0.36, 0.36):
                box(LG, x + a - 0.03, x + a + 0.03, 14.6, 15.55, 0.0, 0.035)
        kit.frame[:] = prima
    w, d0, d1, zg, zc = TRA
    lastra(LA, [(-w, d0 - 0.02), (w, d0 - 0.02), (w, d1), (-w, d1)], -0.4, zg - 0.02)
    falde("x", -w, w, d1, d0, zg, zc)
    for s in LAT:
        p, q = ((w, d0), (w, d1)) if s > 0 else ((-w, d1), (-w, d0))
        h, prima = scultura.su_faccia(p, q)
        prisma(LA, [(-h, zg - 0.05), (h, zg - 0.05), (0, zc - 0.08)], -0.5, 0.0)
        corsa(CO, [(-h, 0.0), (h, 0.0)], [(0.0, zg - 0.42), (0.05, zg - 0.36), (0.08, zg - 0.26), (0.14, zg - 0.16), (0.15, zg - 0.08), (0.0, zg - 0.05)], -0.2)
        solido(VT, rett(-0.65, 0.65, 12.6, 14.9), [], -0.05, 0.012)
        anello(CO, rett(-0.65, 0.65, 12.6, 14.9), rett(-0.82, 0.82, 12.43, 15.07), [(0, -0.02), (0, 0.10), (1, 0.09), (1, -0.02)])
        kit.frame[:] = prima
    for a, b in ((-w, -4.9), (4.9, w)):
        corsa(CO, [(a, d0 - 0.02), (b, d0 - 0.02)], [(0.0, zg - 0.42), (0.05, zg - 0.36), (0.08, zg - 0.26), (0.17, zg - 0.16), (0.18, zg - 0.08), (0.0, zg - 0.05)], -0.2)
    corsa(CO, [(w, d1), (-w, d1)], [(0.0, zg - 0.42), (0.05, zg - 0.36), (0.08, zg - 0.26), (0.17, zg - 0.16), (0.18, zg - 0.08), (0.0, zg - 0.05)], -0.2)
    w, d0, d1, zg, zc = COR
    lastra(LA, [(-w, d0 - 0.01), (w, d0 - 0.01), (w, d1), (-w, d1)], -0.4, zg - 0.02)
    falde("d", d1, d0 + 0.3, -w, w, zg, zc, 0.18, (1, 0))
    prisma(LA, [(-w, zg - 0.05), (w, zg - 0.05), (0, zc - 0.08)], d1 - 0.003, d1 + 0.5)
    h, prima = scultura.su_faccia((w, d1), (-w, d1))
    solido(VT, rett(-0.7, 0.7, 11.2, 13.4), [], -0.05, 0.012)
    anello(CO, rett(-0.7, 0.7, 11.2, 13.4), rett(-0.87, 0.87, 11.03, 13.57), [(0, -0.02), (0, 0.10), (1, 0.09), (1, -0.02)])
    kit.frame[:] = prima
    # sagrestia col tetto piano, sull'angolo di dietro
    s = [(4.35, -21.15), (10.25, -21.15), (10.25, -30.5), (4.35, -30.5)]
    lastra(LA, s, -0.4, 12.2)
    lastra(TT, scosta(s + s[:1], -0.3)[:4], 12.15, 12.24)
    corsa(LA, [s[3], s[0], s[1], s[2], s[3]][1:4] + [s[3]], [(0.0, 12.1), (0.0, 12.55)], -0.25)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for i in range(NG):
            box(GR, -2.156 - PED * i, 2.156 + PED * i, -0.4, SOGLIA - ALZ * i, -0.3, 0.85 + PED * i)
        for s in LAT:                                      # muro in due metà più l'architrave: in mezzo c'è la porta chiusa
            box(MU, *tra(s, 1.08, 4.80), -0.4, 16.2, -0.7, 0.02)
            box(CO, *tra(s, 1.08, 1.76), -0.4, 7.2, -0.1, 0.14)
            box(ZO, *tra(s, 1.95, 2.92), -0.4, 11.0, -0.1, 0.78)
            box(ZO, *tra(s, 4.12, 5.05), -0.4, 2.4, -0.4, 0.30)
            box(LE, *tra(s, 4.20, 4.83), 2.3, 16.0, -0.1, 0.16)
            box(LE, *tra(s, 2.12, 2.72), 11.0, 16.0, -0.1, 0.55)
            box(CO, *tra(s, 4.12, 4.52), 16.2, 17.7, -0.05, 0.35)
        box(MU, -1.1, 1.1, 5.92, 16.2, -0.7, 0.02)
        box(PO, -1.1, 1.1, 0.0, 6.0, -0.7, -0.29)
        box(CO, -5.2, 5.2, 9.0, 9.45, -0.1, 0.55)
        box(CO, -5.0, 5.0, 16.0, 16.33, -0.1, 0.50)
        for z0, z1, w, d in ((9.4, 17.0, 3.2, 1.05), (16.2, 17.7, 3.0, 0.9)):
            p = [(-w, z0), (w, z0), (0, z1)] if z0 > 12 else [(-w, 9.4), (w, 9.4), (1.7, 10.4), (0, 10.78), (-1.7, 10.4)]
            prisma(CO, p, -0.7, d)
        lastra(LA, [(-4.85, -0.7), (4.85, -0.7), (4.85, -15.6), (-4.85, -15.6)], -0.4, 15.75)
        for asse, a, b, c, e, z0, zg, zc in (("d", -15.65, -2.4, -4.85, 4.85, 15.0, 16.9, 18.15), ("x", -8.82, 8.82, -24.95, -15.65, -0.4, 17.3, 18.9), ("d", -30.55, -24.9, -4.25, 4.25, -0.4, 15.6, 16.7)):
            P = (lambda u, w, z: kit.P(w, z, u)) if asse == "d" else (lambda u, w, z: kit.P(u, z, w))
            v = [P(u, w, z) for u in (a, b) for w, z in ((c, z0), (c, zg), ((c + e) / 2, zc), (e, zg), (e, z0))]
            kit.add(LA, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)])
        lastra(LA, [(4.3, -21.1), (10.25, -21.1), (10.25, -30.5), (4.3, -30.5)], -0.4, 12.5)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    muri()
    basamento()
    ordini(D)
    timpani()
    nicchie(D)
    porta()
    portale(D)
    finestrone(D)
    # in cima: la giovane sul suo dado e le due pigne
    box(CO, -0.40, 0.26, 17.55, 18.05, 0.30, 0.86)
    posa(SC, D["figura"], -0.08, 18.03, 0.58, 0.98)
    for q in D["testa_figura"]:
        posa(SC, q, -0.105, 18.03 + 1.315, 0.60, 0.98)
    lontana(SC, [(-0.08 + x, z) for x, z in ((-0.23, 18.03), (0.23, 18.03), (0.28, 19.05), (0.10, 19.25), (0.09, 19.50), (-0.09, 19.50), (-0.10, 19.25), (-0.28, 19.05))], 0.44, 0.74)
    for s in LAT:
        pigna(D, s * 4.33, 16.34, 0.14)
    gradinata()
    corpi()
    masse()
    for m in (LS, SL):                                     # materiali usati solo da lontano: un sassolino murato li fa esistere
        box(m, -0.02, 0.02, 8.0, 8.04, -0.5, -0.46)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((MU, LE, ZO, NI, LA, TE, TT, GR, GB, VT, PA))
    ob["lod1_via"] = ",".join((LI, SO, CF, SF, OM))        # al loro posto le sagome semplici messe con lontana()
    if not bozza:
        # chi guarda dalla piazza vede anche il sotto di nicchie, conchiglie e cornici
        piazza = [(x, -5 - d, z) for x, d, z in ((0, 7, 1.7), (-3.6, 6, 1.7), (3.6, 6, 1.7), (-9, 12, 1.7), (9, 12, 1.7), (0, 24, 1.7), (-3.6, 9, 12), (3.6, 9, 12))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=piazza))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1590, {
        SC: r(0.08), SF: r(0.08), CO: r(0.10), CF: r(0.08), LI: r(0.11), SO: r(0.09), SP: r(0.26, 0.05), OM: r(0.05, 0.0), PA: r(0.08), PO: r(0.13, 0.012), LG: r(0.10, 0.004), VT: r(0.12, 0.0), FE: r(0.05, 0.0), GR: r(0.07, 0.004), GB: r(0.06, 0.004),
        TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.08), TT: ("conci", 128, 6, 6, 0.06, 0.88, 0.10), BU: r(0.05, 0.0), NI: ("conci", 128, 5, 3, 0.05, 0.88, 0.08)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, larghi, var, macchie, buchi, giunto, seme in ((MU, 14, 36, 0.026, 0.055, 160, 0.91, 4), (LE, 14, 40, 0.024, 0.06, 100, 0.93, 6), (ZO, 7, 60, 0.060, 0.16, 900, 0.80, 7), (LA, 17, 34, 0.030, 0.075, 260, 0.91, 9)):
        img[nome] = soleto.conci(nome, corsi, larghi, var, macchie, buchi, giunto, seme)
    img.update(lsc.tinte_lontane())
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
