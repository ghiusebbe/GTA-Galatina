"""
Monumento ai Caduti di Galatone (Largo Sant'Antonio, su via Savoia): tre gradini, piedistallo di travertino con le lastre dei nomi sui quattro lati e,
in cima, il gruppo di marmo: un angelo chino bacia il soldato morente, seduto su una roccia, col fucile e l'elmetto ai piedi.

    blender -b Modelli/galatone_caduti.blend --python Modelli/galatone_caduti.py [-- bozza] [-- pietra]
    blender -b Modelli/galatone_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto di fronte e una di tre quarti della base (Tools/sorgenti/galatone_caduti/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate come nelle misure: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda dal centro del piedistallo, in metri veri.
Il gruppo è ricalcato sulla foto di fronte: V(px, py, d) vuole i pixel della foto da 1280x1707. I nomi dei caduti sono righe che non si leggono.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, lathe  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, alleggerisci, catena, curva, dipingi, elmetto, filo, foglia, gira, ingombro, patina, testa, tronco  # noqa: E402

ID = "galatone_caduti"
TR, GR, SE, LA, NO, LE, BO, MA, MS, MG = "gal_travertino", "gal_gradini", "gal_selciato", "gal_lastre", "gal_nomi", "gal_lettere", "gal_borchie", "gal_marmo", "gal_marmo_ombra", "gal_marmo_grigio"
kit.COLORS.update({TR: (0.745, 0.695, 0.615), GR: (0.640, 0.595, 0.520), SE: (0.560, 0.535, 0.490), LA: (0.850, 0.845, 0.825), NO: (0.850, 0.845, 0.825), LE: (0.200, 0.190, 0.185),
                   BO: (0.250, 0.215, 0.150), MA: (0.775, 0.750, 0.695), MS: (0.705, 0.680, 0.625), MG: (0.735, 0.711, 0.658)})
kit.TILE.update({TR: 2.2, GR: 1.9, SE: 2.4, LA: 1.8, NO: 2.24, LE: 0.8, BO: 0.8, MA: 1.9, MS: 1.9, MG: 1.9})
S = scultura.scolpisci
SX = (-1, 1)
_F = Ricalco(ID, "a")
V = _F.punto
W = lambda pt, r0, r1=None: catena([V(*q) for q in pt], r0, r1)        # rotolo per i punti dati
CF = lambda pt, r0, r1=None: filo([V(*q) for q in curva(pt, 9)], r0, r1)      # lo stesso, morbido: orli e pieghe che pendono libere
U = lambda px, py, d, *r: ("u", V(px, py, d), r)
B0, B1, B2, B3, ZO = 0.17, 0.51, 1.315, 2.585, 2.830                   # quote: due gradini, zoccolo, piedistallo, base del marmo


# ---- pietra --------------------------------------------------------------------------------------------------------------
def pietra(sol):
    sol(True)
    lathe(SE, 0, 0, 0, [(-0.12, 3.40), (0.030, 3.40), (0.040, 3.38), (0.041, 0.02)], seg=40)               # selciato tondo attorno
    q = lambda mat, a, b, z0, z1, k=0.012: tronco(mat, [(z0, a, b), (z1 - k, a, b), (z1, a - k, b - k)])
    q(GR, 1.30, 1.34, 0.0, B0)
    q(GR, 1.02, 1.06, B0 - 0.01, B1)
    q(TR, 0.79, 0.79, B1 - 0.01, B2)
    box(TR, -0.75, 0.75, B2 - 0.01, B3, -0.75, 0.75)
    for s in SX:                                                       # contrafforti bassi in mezzo ai fianchi
        a, b = sorted((s * 0.70, s * 0.915))
        box(TR, a, b, B1 - 0.01, 1.19, -0.26, 0.26)
    sol(False)
    ingombro(-0.75, 0.75, B3, 2.75, -0.75, 0.75)
    for sx in SX:                                                      # i quattro spigoli salgono più del centro, col bordo smussato
        for sd in SX:
            g = [(B3 - 0.05, 0.335, 0.75), (2.722, 0.335, 0.75), (2.748, 0.360, 0.725)]
            v = [kit.P(sx * x, z, sd * d) for z, a, b in g for x, d in ((a, a), (b, a), (b, b), (a, b))]
            f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in (0, 1) for k in range(4)] + [[8, 9, 10, 11]]
            kit.add(TR, v, f if sx * sd < 0 else [k[::-1] for k in f])
    tronco(TR, [(B3 - 0.01, 0.712, 0.712), (B3 + 0.055, 0.712, 0.712), (B3 + 0.062, 0.700, 0.700), (ZO - 0.010, 0.700, 0.700), (ZO, 0.690, 0.690)])
    for giro in range(4):
        lastra_nomi(giro)
    prima, sans = kit._font, "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    if os.path.exists(sans):
        kit._font = bpy.data.fonts.load(sans)
    a, b = V(529, 1081, 0.785), V(847, 1086, 0.785)
    kit.inscription("ELENCO DEI MILITARI DISPERSI IN GUERRA", a[0], b[0], (a[1] + b[1]) / 2, 0.05, 0.7815, LE, 1)
    kit._font = prima


def lastra_nomi(giro):
    """lastra di marmo con la tacca in alto, due borchie di bronzo e le righe dei nomi; giro = lato (0 davanti)."""
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[giro]
    P = lambda x, z, d: kit.P(x * c + d * s, z, d * c - x * s)
    alto, tacca, m, n, D = 2.560, 2.420, 0.622, 0.272, 0.780
    orlo = [(-m, B2), (m, B2), (m, alto), (n, alto), (n, tacca), (-n, tacca), (-n, alto), (-m, alto)]
    v = [P(x, z, d) for d in (0.745, D) for x, z in orlo]
    kit.add(LA, v, [[8 + k for k in (0, 1, 2, 3, 4)] + [8 + k for k in (5, 6, 7)]] + [[k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k] for k in range(8)])
    su, giu = (2.285, 1.35) if giro == 0 else (2.40, 1.45)
    for x0, x1, z0 in (((-0.56, 0.0, giu), (0.0, 0.56, 1.86)) if giro == 0 else ((-0.56, 0.56, giu),)):
        kit.add(NO, [P(x, z, D + 0.0012) for x, z in ((x0, z0), (x1, z0), (x1, su), (x0, su))], [[0, 1, 2, 3]])
    for x, r in ((-0.445, 0.0), (0.437, 0.42)):                        # borchie a punta di diamante, una girata
        o = [(math.cos(r + math.pi * (k + 0.5) / 2) * 0.043, math.sin(r + math.pi * (k + 0.5) / 2) * 0.043) for k in range(4)]
        v = [P(x + a, 2.425 + b, d) for d in (D - 0.002, D + 0.012) for a, b in o] + [P(x, 2.425, D + 0.032)]
        kit.add(BO, v, [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[4 + k, 4 + (k + 1) % 4, 8] for k in range(4)])


# ---- gruppo di marmo ------------------------------------------------------------------------------------------------------
def masso(pt, d0, d1, stretto=0.0, avanti=None):
    """blocco dal contorno in pixel: faccia davanti a d1 (o avanti(px, py)), dietro a d0, ristretto di `stretto`."""
    a = [V(px, py, avanti(px, py) if avanti else d1) for px, py in pt]
    cx, cz = sum(q[0] for q in a) / len(a), sum(q[1] for q in a) / len(a)
    b = [(x + (cx - x) * stretto, z + (cz - z) * stretto * 0.5, d0) for x, z, _ in a]
    n = len(a)
    return [("m", a + b, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)])]


def scatola(px, py, d, hx, hz, hd, gradi, volta=0.0):
    """scatoletta girata nel piano della foto (giberne); volta = quanto gira attorno al corpo."""
    x, z, _ = V(px, py, d)
    a, b = math.radians(gradi), math.radians(volta)
    v = []
    for i in SX:
        for j in SX:
            for k in SX:
                p, q, r = i * hx, j * hz, k * hd
                p, r = p * math.cos(b) + r * math.sin(b), -p * math.sin(b) + r * math.cos(b)
                v.append((x + p * math.cos(a) - q * math.sin(a), z + p * math.sin(a) + q * math.cos(a), d + r))
    return [("m", v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])]


def grezza(pezzo, forza=1.0, passo=1.0):
    """la mano dello scalpello: gobbe di pochi millimetri."""
    v, f = pezzo
    out = []
    for p in v:
        n, m = noise.noise_vector(Vector(p) * 7.0 * passo), noise.noise_vector(Vector(p) * 27.0 * passo)
        out.append(tuple(c + forza * (0.012 * n[i] + 0.005 * m[i]) for i, c in enumerate(p)))
    return out, f


def gruppo():
    ingombro(-0.64, 0.62, ZO, 4.30, -0.50, 0.50)
    ingombro(-0.60, 0.42, 4.30, 5.75, -0.40, 0.35)
    corpi = {}

    def corpo(nome, q, voxel, tris, liscia=2, forza=0.35, passo=1.0, righe=()):
        """righe = pieghe: (larga in pixel, alta in centimetri, (px, py), (px, py), ...)"""
        p = S("gal_" + nome, q, voxel, 10 ** 6 if righe else tris, liscia)
        if righe:
            p = alleggerisci(_F.scolpisci_pieghe(p, [(pt, w, h / 100) for w, h, *pt in righe]), tris)
        corpi[nome] = grezza(p, forza, passo)
        posa(MA, corpi[nome], 0, 0, 0)

    def pelle(*nomi, staccato=0.07):
        v, f = [], []
        for n in nomi:
            k = len(v)
            v += corpi[n][0]
            f += [[i + k for i in q] for q in corpi[n][1]]
        bassa, orlo = _F.sopra((v, f), staccato, filo, -0.45), _F.sopra((v, f), staccato, filo, 0.05)

        def su(pt, r0, r1=None, netto=False):
            """piega larga e affondata nel panno; netto = orlo o cucitura, sottile e in rilievo."""
            k = 1.0 if netto else 2.1
            return (orlo if netto else bassa)(curva(pt, 7), r0 * k, (r0 if r1 is None else r1) * k)
        return su

    pezzo = lambda nome, q, tris, voxel=0.0085, liscia=1, forza=0.25: posa(MA, grezza(S("gal_" + nome, q, voxel, tris, liscia), forza), 0, 0, 0)
    roccia(corpo)
    soldato(corpo, pezzo, pelle)
    angelo(corpo, pezzo, pelle)
    ali()
    panno(pezzo, pelle)
    trofei(pezzo, pelle)


def roccia(corpo):
    q = masso([(519, 958), (521, 905), (525, 862), (531, 836), (536, 806), (600, 800), (700, 806), (790, 808), (832, 813), (843, 845), (848, 900), (853, 962)], -0.50, 0.49, 0.03, lambda px, py: 0.49 - 0.06 * max(0, 850 - py) / 50)
    q += masso([(532, 830), (536, 768), (533, 749), (541, 733), (592, 722), (650, 728), (700, 775), (705, 830)], -0.34, 0.42, 0.05, lambda px, py: 0.44 - 0.10 * max(0, 800 - py) / 80)
    q += masso([(590, 800), (590, 724), (593, 670), (600, 652), (604, 614), (640, 611), (690, 622), (737, 638), (742, 652), (731, 686), (714, 714), (699, 746), (690, 800)], -0.24, 0.36, 0.05, lambda px, py: 0.37 - 0.10 * max(0, 700 - py) / 90 - 0.05 * max(0, px - 680) / 60)
    corpo("roccia", q, 0.0170, 4200, 1, 1.9, 0.62)


def soldato(corpo, pezzo, pelle):
    """abbandonato all'indietro col capo verso sinistra di chi guarda; un braccio pende, l'altro cade sulla coscia."""
    q = [U(664, 585, 0.13, 0.185, 0.17, 0.165), U(655, 535, 0.12, 0.170, 0.17, 0.150), U(636, 475, 0.10, 0.195, 0.20, 0.155), U(655, 445, 0.08, 0.160, 0.15, 0.130)]
    q += W([(582, 455, 0.08), (640, 437, 0.08), (712, 432, 0.04)], 0.082, 0.080) + W([(640, 430, 0.09), (616, 414, 0.12), (600, 410, 0.14)], 0.080, 0.066) + [U(692, 486, 0.075, 0.135, 0.190, 0.125)]
    corpo("petto", q, 0.0085, 6000, 3, 0.2, righe=[
        (6, 2.4, (572, 434), (588, 428), (606, 426), (626, 429), (640, 437)), (5, 2.0, (574, 438), (585, 445), (598, 451), (592, 436)), (4.5, 1.8, (592, 436), (606, 441), (622, 437), (639, 441)),
        (6, 2.6, (641, 402), (641, 428), (643, 450), (651, 474), (658, 498), (661, 516)), (7, -1.3, (634, 440), (637, 460), (645, 484), (652, 512)), (6, 2.2, (662, 410), (677, 432), (687, 456), (692, 482)), (7, 1.2, (642, 440), (652, 425), (663, 408)),
        (11, 1.5, (606, 446), (620, 468), (630, 494)), (10, 1.3, (596, 456), (606, 478), (616, 502)), (10, 1.2, (668, 440), (672, 462), (676, 486)), (9, -1.0, (612, 440), (628, 462), (638, 488))])
    q = W([(575, 456, 0.09), (563, 495, 0.09), (558, 536, 0.08)], 0.074, 0.071) + W([(558, 536, 0.08), (557, 580, 0.10), (560, 614, 0.12)], 0.071, 0.056) + W([(560, 606, 0.115), (560, 617, 0.12)], 0.058, 0.061)
    q += W([(734, 436, 0.02), (751, 474, 0.05), (758, 505, 0.09)], 0.072, 0.074) + W([(758, 505, 0.09), (761, 531, 0.13)], 0.074, 0.064) + W([(760, 522, 0.115), (761, 532, 0.13)], 0.066, 0.068)
    corpo("maniche", q, 0.0080, 4400, 2, 0.2, righe=[
        (8, 1.0, (556, 450), (560, 474), (572, 500)), (9, 1.1, (548, 478), (554, 502), (570, 526)), (7, 0.9, (542, 512), (554, 528), (576, 538)), (6, -0.8, (541, 530), (556, 536), (572, 532)), (8, 1.0, (570, 545), (560, 566), (550, 596)),
        (7, 0.8, (544, 552), (549, 576), (548, 600)), (7, 0.7, (572, 566), (567, 586), (560, 602)), (4, -0.7, (543, 610), (559, 612), (576, 610)),
        (8, 1.0, (742, 446), (748, 466), (762, 488)), (8, 1.0, (736, 474), (750, 492), (770, 500)), (7, 0.9, (768, 478), (764, 498), (752, 518)), (6, -0.7, (740, 502), (756, 508), (774, 504)), (4, -0.7, (743, 524), (760, 526), (777, 523))])
    # cosce coi calzoni a sbuffo, poi fasce e scarponi
    q = W([(680, 598, 0.18), (730, 608, 0.32), (764, 622, 0.38)], 0.118, 0.098) + W([(700, 580, 0.08), (755, 592, 0.18), (789, 610, 0.24)], 0.105, 0.078)
    q += [U(757, 632, 0.37, 0.088, 0.085, 0.090), U(787, 628, 0.24, 0.060, 0.085, 0.075)]
    corpo("cosce", q, 0.0085, 4400, 2, 0.2, righe=[
        (10, 1.8, (694, 604), (724, 612), (752, 628), (770, 646)), (9, 1.6, (690, 618), (722, 628), (746, 642)), (10, 1.6, (706, 592), (742, 600), (772, 618), (782, 636)), (9, 1.4, (722, 574), (758, 582), (788, 600)),
        (9, 1.4, (712, 584), (746, 592), (782, 608)), (7, 1.2, (738, 634), (752, 646), (764, 650)), (7, 1.2, (776, 618), (786, 632), (792, 648)), (7, 1.0, (790, 606), (797, 624), (798, 645)), (6, -1.2, (736, 642), (756, 649), (776, 645))])
    q = masso([(610, 541), (601, 568), (595, 597), (604, 605), (628, 608), (660, 600), (703, 588), (707, 566), (702, 545), (684, 524), (662, 510), (640, 520)], 0.10, 0.30, 0.10, lambda px, py: 0.335 - 0.0000085 * (px - 650) ** 2 - 0.02 * max(0, 560 - py) / 45)
    q += masso([(664, 508), (690, 520), (716, 540), (740, 558), (766, 567), (758, 574), (724, 572), (700, 560), (680, 545)], 0.05, 0.27, 0.0, lambda px, py: 0.292 - 0.0006 * max(0, px - 700))
    corpo("falda", q, 0.0085, 3200, 2, 0.2, righe=[
        (14, 1.0, (622, 545), (616, 572), (606, 600)), (16, 0.8, (644, 535), (640, 568), (634, 602)), (12, 1.2, (664, 525), (676, 560), (680, 592)), (9, 0.9, (682, 530), (692, 556), (696, 586)), (6, 0.8, (598, 596), (610, 603), (630, 605), (662, 597), (703, 585)),
        (9, 1.4, (668, 512), (694, 526), (720, 546), (744, 562)), (8, -1.2, (676, 524), (698, 542), (716, 560))])
    q = W([(756, 645, 0.36), (755, 675, 0.33), (756, 715, 0.30), (762, 752, 0.28)], 0.074, 0.046) + W([(790, 640, 0.23), (789, 690, 0.21), (788, 730, 0.20), (790, 755, 0.20)], 0.056, 0.047)
    q += W([(792, 755, 0.20), (800, 785, 0.20), (806, 797, 0.21)], 0.050, 0.052) + W([(806, 797, 0.21), (830, 802, 0.25), (848, 809, 0.28)], 0.048, 0.034) + W([(764, 752, 0.28), (772, 790, 0.28), (790, 800, 0.30)], 0.048, 0.045)
    corpo("gambe", q, 0.0075, 3600, 1, 0.15, righe=[(2.2, -0.32, (772, y), (789, y + 3), (804, y - 1)) for y in range(660, 756, 9)] + [(2.2, -0.30, (738, y), (756, y + 3), (776, y - 1)) for y in range(664, 756, 9)]
          + [(3.5, -0.8, (800, 806), (826, 813), (852, 817)), (5, 0.9, (780, 768), (796, 772), (812, 766)), (5, 0.8, (786, 780), (802, 782), (816, 776))])
    P = pelle("petto", "maniche", "cosce", "gambe")
    # cinturone e giberne
    q = P([(585, 536, 0.1), (610, 528, 0.2), (640, 516, 0.2), (664, 507, 0.2), (690, 500, 0.2), (715, 490, 0.1)], 0.022, netto=True)
    q += scatola(622, 518, 0.275, 0.108, 0.058, 0.045, 25, -14) + scatola(703, 492, 0.225, 0.066, 0.070, 0.045, 16, 26)
    q += scatola(605, 527, 0.300, 0.034, 0.050, 0.030, 25, -14) + scatola(636, 512, 0.296, 0.052, 0.050, 0.030, 25, -14) + scatola(690, 497, 0.250, 0.028, 0.060, 0.030, 16, 26) + scatola(714, 489, 0.238, 0.030, 0.060, 0.030, 16, 26)
    pezzo("giberne", q, 2400, 0.0066, 1, 0.15)
    # mani: quella che pende e quella sulla coscia
    q = W([(560, 616, 0.12), (562, 632, 0.13), (566, 646, 0.135)], 0.034, 0.036) + W([(556, 634, 0.14), (555, 650, 0.15), (560, 662, 0.15)], 0.014, 0.010)
    for k in range(4):
        q += W([(560 + 4.5 * k, 645, 0.15 - 0.012 * k), (563 + 4.6 * k, 660 - k, 0.158 - 0.012 * k), (571 + 3.0 * k, 671 - 2 * k, 0.140 - 0.012 * k)], 0.0125, 0.0085)
    q += W([(761, 532, 0.13), (760, 545, 0.17), (756, 553, 0.20)], 0.036, 0.036)
    for k in range(4):
        q += W([(763 - 5.2 * k, 552 + 1.5 * k, 0.225), (757 - 5.4 * k, 562 + 1.2 * k, 0.250), (749 - 4.2 * k, 566 + 0.6 * k, 0.262)], 0.0125, 0.0085)
    pezzo("mani_soldato", q, 2200, 0.0062, 1, 0.1)
    # testa con la fascia
    x, z, d = V(567, 409, 0.155)
    posa(MA, grezza(testa("folla_uomo_02", 0.236, -28, -4, -78, 1900), 0.12), x, z, d)
    q, a = [], math.radians(-80)
    asse = lambda e, r, t: (x + e * math.sin(a) + r * math.cos(t) * math.cos(a), z + e * math.cos(a) - r * math.cos(t) * math.sin(a), d - 0.012 + r * 1.12 * math.sin(t))
    for e in (0.050, 0.063, 0.076):
        q += filo([asse(e, 0.080 - 0.30 * (e - 0.05), 2 * math.pi * k / 20) for k in range(21)], 0.0125)
    q += [("u", asse(0.056, 0.0, 0.0), (0.074, 0.073, 0.086)), ("u", asse(0.005, 0.02, -1.57), (0.080, 0.078, 0.075))]
    pezzo("fascia", q, 1100, 0.0078, 1, 0.1)


def angelo(corpo, pezzo, pelle):
    """in piedi dietro la roccia, chino da destra: una mano sotto l'ascella del soldato, l'altra che lo cinge."""
    q = W([(640, 760, -0.27), (648, 660, -0.27), (668, 570, -0.22)], 0.235, 0.205) + W([(610, 780, -0.24), (590, 690, -0.20), (598, 600, -0.20), (630, 520, -0.19), (668, 455, -0.15)], 0.085, 0.095) + W([(700, 770, -0.26), (700, 660, -0.24), (690, 560, -0.20)], 0.150, 0.170)
    q += W([(674, 560, -0.20), (686, 500, -0.17), (690, 430, -0.12), (676, 380, -0.08)], 0.190, 0.165) + W([(676, 380, -0.08), (650, 350, -0.03), (622, 338, 0.02)], 0.165, 0.120)
    for k in range(10):                                                # la scapola: un ventaglio fitto che si assottiglia dentro le penne, così l'ala nasce dalla schiena
        t = k / 9
        q += W([(664 + 4 * t, 356 + 84 * t, -0.18 + 0.03 * t), (624 + 6 * t, 342 + 82 * t, -0.225 + 0.03 * t), (572 + 14 * t, 326 + 90 * t, -0.290 + 0.035 * t)], 0.120, 0.030)
    q += W([(670, 372, -0.17), (660, 326, -0.26)], 0.130, 0.055)
    q += [("t", (-0.07, 4.05, -0.21), (-0.07, 3.38, -0.20), 0.235, 0.285), ("c", (-0.28, 3.80, -0.18), (-0.33, 3.44, -0.17), 0.110, 0.120), ("c", (0.10, 3.85, -0.22), (0.17, 3.44, -0.22), 0.150, 0.160)]
    q += [U(650, 338, -0.10, 0.130, 0.110, 0.120), U(705, 398, -0.02, 0.100, 0.100, 0.110)] + W([(628, 340, 0.02), (598, 342, 0.06), (575, 348, 0.10)], 0.092, 0.075)
    q += W([(706, 392, 0.00), (728, 412, 0.06), (738, 428, 0.10)], 0.098, 0.072) + W([(738, 428, 0.10), (724, 440, 0.16), (712, 448, 0.19)], 0.066, 0.042)
    q += W([(610, 372, 0.05), (640, 384, 0.10), (680, 404, 0.10), (712, 426, 0.13)], 0.062, 0.064) + W([(575, 366, 0.08), (610, 372, 0.05), (650, 372, 0.04)], 0.062, 0.080) + W([(576, 356, 0.10), (592, 366, 0.09), (614, 370, 0.06)], 0.078, 0.082)        # la manica larga che ricade sul petto di lui
    q += W([(612, 378, 0.02), (640, 398, -0.02), (690, 420, -0.02)], 0.075, 0.085) + W([(730, 640, -0.14), (764, 700, -0.10), (770, 800, -0.08)], 0.085, 0.080)
    corpo("angelo", q, 0.0105, 12000, 2, 0.25, righe=[
        (12, 2.0, (640, 306), (656, 330), (663, 356), (676, 388)), (12, 2.4, (655, 308), (673, 334), (684, 366), (696, 402)), (12, 2.2, (668, 318), (692, 346), (704, 378), (714, 412)), (12, 2.0, (686, 334), (708, 356), (726, 380), (742, 404)),
        (11, 2.0, (600, 364), (628, 370), (652, 382), (674, 394)), (11, 2.2, (602, 380), (630, 390), (656, 398), (690, 418), (712, 432)), (9, 1.6, (640, 350), (650, 366), (664, 382)), (9, 1.8, (712, 418), (718, 404), (728, 394), (744, 390)),
        (9, 1.5, (722, 424), (736, 416), (749, 412)), (9, 1.5, (726, 436), (738, 432), (750, 428)), (9, 1.4, (612, 352), (632, 354), (648, 364)), (8, -1.6, (596, 374), (626, 382), (650, 392), (668, 396)),
        (9, 2.0, (704, 496), (715, 520), (723, 552)), (9, 1.8, (717, 492), (728, 520), (734, 552)), (9, 1.8, (692, 500), (702, 525), (710, 552)),
        (9, 2.0, (604, 545), (600, 600), (594, 650), (588, 696)), (8, 1.8, (594, 550), (590, 600), (584, 650), (576, 692)), (8, 2.2, (590, 640), (581, 680), (575, 706), (565, 722)), (8, 2.2, (594, 672), (587, 694), (580, 714), (573, 726)), (7, 2.0, (596, 690), (590, 708), (584, 726))])
    # la schiena e la veste di dietro (stimate): pieghe lunghe che scendono dalla spalla ai piedi
    v, f = corpi_di("angelo")
    albero = BVHTree.FromPolygons([Vector(p) for p in v], f)

    def dietro(pt, r0, r1):
        h = []
        for x, z in curva(pt, 0.05):
            c = albero.ray_cast(Vector((x, z, -3.0)), Vector((0, 0, 1)))[0]
            if c is not None:
                h.append((c.x, c.y, c.z + r0 * 0.45))
        return filo(h, r0, r1) if len(h) > 2 else []
    q = []
    for k in range(18):
        t = k / 17 * 2 - 1
        q += dietro([(0.01 + 0.20 * t, 4.80), (-0.01 + 0.23 * t + 0.02 * math.sin(3 * k), 4.50), (-0.05 + 0.27 * t, 4.10), (-0.07 + 0.32 * t + 0.02 * math.sin(2.3 * k), 3.70), (-0.08 + 0.40 * t, 3.41)], 0.018 + 0.005 * (k % 3), 0.036 + 0.010 * (k % 2))
    for z, r in ((4.815, 0.026), (4.785, 0.026)):                      # la cintura copre dove nascono le pieghe
        q += dietro([(-0.21, z + 0.05), (-0.10, z + 0.01), (0.02, z), (0.14, z + 0.01), (0.25, z + 0.05)], r, r)
    pezzo("veste", q, 4500, 0.0110, 2)
    # mani
    q = W([(598, 470, 0.02), (586, 478, 0.14), (584, 484, 0.19)], 0.046, 0.036) + [U(586, 484, 0.205, 0.030, 0.050, 0.030)]
    for k in range(4):
        q += W([(580 + 1.5 * k, 473 + 8.0 * k, 0.225 - 0.004 * k), (594 + k, 473 + 7.4 * k, 0.258), (608 - 1.5 * k, 476 + 6.8 * k, 0.262)], 0.0175, 0.0125)
    q += W([(585, 470, 0.20), (592, 464, 0.24), (597, 466, 0.25)], 0.014, 0.010)
    q += W([(722, 442, 0.17), (716, 455, 0.19)], 0.040, 0.040) + [U(716, 462, 0.185, 0.046, 0.055, 0.028)]
    for k in range(4):
        q += W([(709 + 6.2 * k, 443 + 1.0 * k, 0.215), (705 + 7.2 * k, 460 + 1.0 * k, 0.232), (704 + 7.0 * k, 479 - 0.6 * k, 0.215)], 0.0165, 0.0115)
    pezzo("mani_angelo", q, 2600, 0.0062, 1, 0.1)
    # testa china sul volto di lui: si vede il capo dall'alto, coi capelli tirati indietro, il serto e i riccioli sulla nuca
    x, z, d = V(558, 364, 0.105)
    posa(MA, grezza(testa("folla_donna_03", 0.240, -30, 78, -70, 1300), 0.12), x, z, d)
    q, rng = [U(543, 339, 0.140, 0.112, 0.128, 0.125), U(552, 352, 0.130, 0.105, 0.095, 0.110), U(575, 356, 0.090, 0.085, 0.075, 0.085), U(560, 326, 0.090, 0.095, 0.085, 0.100), U(580, 318, 0.060, 0.080, 0.060, 0.075), U(604, 312, 0.040, 0.080, 0.062, 0.070)], random.Random(8)
    for _ in range(40):                                                # riccioli e fiorellini dietro l'orecchio e sulla nuca
        a, r = rng.uniform(0, 6.28), rng.uniform(0.2, 1) ** 0.5
        px, py = 594 + 32 * r * math.cos(a), 320 + 22 * r * math.sin(a)
        q.append(U(px, py, 0.125 - 0.0012 * (px - 575) - 0.03 * r + rng.uniform(-.008, .008), rng.uniform(.017, .027), rng.uniform(.017, .027), .022))
    for t in range(7):                                                 # riccioli bassi sulla tempia
        q.append(U(523 + 3.2 * t, 353 + 2.6 * t + rng.uniform(-1.5, 1.5), 0.170 - 0.004 * t, 0.024, 0.022, 0.026))
    corpo("capelli", q, 0.0068, 5200, 1, 0.1, righe=[(3.0, 0.28, (518 + 0.5 * abs(k - 4) ** 1.6, 311 + 7.0 * k), (536, 306 + 7.4 * k), (554, 307 + 6.6 * k), (572, 311 + 5.2 * k)) for k in range(9)])


def corpi_di(nome):
    """la pelle di un pezzo già scolpito (prima della grana): serve da appoggio per le pieghe di dietro."""
    return scultura._SCULTURE["gal_" + nome]


def lungo(pt, t):
    p = np.array(pt, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.array([np.interp(t * s[-1], s, p[:, k]) for k in range(3)])


def ali():
    """le ali nascono dentro la schiena, non sul bordo: di lato e da dietro si vede. Sinistra distesa di lato, destra dritta in alto: orlo d'attacco e punte delle penne letti sulla foto."""
    osso = {-1: [V(650, 362, -.19), V(592, 338, -.27), V(556, 309, -.30), V(528, 289, -.33), V(490, 271, -.36), V(440, 262, -.39), V(385, 262, -.42), V(325, 268, -.45), V(276, 276, -.47)],
            1: [V(672, 385, -.17), V(664, 340, -.24), V(655, 300, -.28), V(650, 250, -.31), V(655, 198, -.35), V(668, 152, -.38), V(690, 108, -.41), V(717, 64, -.44), V(742, 28, -.46), V(778, -8, -.49)]}
    orlo = {-1: [V(664, 440, -.17), V(604, 430, -.24), V(556, 424, -.27), V(515, 411, -.31), V(480, 396, -.34), V(456, 366, -.37), V(446, 334, -.39), V(440, 320, -.40), V(390, 315, -.43), V(352, 303, -.45), V(318, 294, -.46), V(276, 293, -.48)],
            1: [V(694, 440, -.15), V(708, 392, -.23), V(728, 364, -.27), V(748, 338, -.30), V(760, 306, -.32), V(766, 272, -.34), V(771, 236, -.36), V(764, 200, -.38), V(752, 170, -.39), V(733, 160, -.40), V(745, 116, -.42), V(758, 68, -.44), V(772, 38, -.46), V(790, 6, -.49)]}
    for s in SX:
        F = lambda t, u: (lambda a, b: a + (b - a) * u)(lungo(osso[s], min(1, max(0, t))), lungo(orlo[s], min(1, max(0, t + 0.05 * u))))
        fondo = []
        for k in range(48):
            fondo += [("c", tuple(F(k / 47, .30 * i)), tuple(F(k / 47, .30 * i + .30)), .038 - .006 * i, .032 - .006 * i) for i in range(3)]
        posa(MA, grezza(S(f"gal_ala_fondo{s}", fondo, 0.0170, 1700, 2), 0.3), 0, 0, 0)
        for g in SX:                                                   # davanti e dietro: penne lunghe, poi due file di penne corte
            for n, u0, u1, alto in ((17, .30, 1.02, .019), (21, .16, .62, .029), (24, .05, .36, .038)):
                for k in range(n):
                    penna(F, g, (k + .5) / n, 1 / n, u0, u1 - .03 * (k % 2), alto)
        posa(MA, grezza(S(f"gal_ala_osso{s}", filo([tuple(p) for p in curva([tuple(q) for q in osso[s]], .06)], .058, .026), .0130, 900, 1), 0.2), 0, 0, 0)


def penna(F, g, t, dt, u0, u1, alto):
    """una penna a lama sulla pelle dell'ala F(t, u), coricata verso la punta; un orlo più alto dell'altro come le tegole. g = faccia davanti o dietro."""
    giri = []
    for u, w in ((0, .62), (.35, .64), (.70, .62), (.90, .48), (1.0, .18)):
        e = u0 + (u1 - u0) * u
        k = t + 0.045 * (u - 0.5)
        c, l, lungo_ = F(k, e), (F(k + .02, e) - F(k - .02, e)) / .04 * dt * w, F(k, e + .02) - F(k, e - .02)
        n = np.cross(l, lungo_)
        n = n / (np.linalg.norm(n) or 1) * g
        h = alto * (1 - .35 * u) + .006
        giri.append([c - l - n * .004, c - l + n * (h - .009), c + n * (h + .005), c + l + n * h, c + l - n * .004])
    v = [kit.P(*q) for r in giri for q in r]
    f = [[5 * i + k, 5 * i + k + 1, 5 * i + 6 + k, 5 * i + 5 + k] for i in range(4) for k in range(4)] + [[20, 21, 22, 23, 24]]
    fuori = np.array(kit.P(*(giri[1][2] - giri[1][0]))) - np.array(kit.P(0, 0, 0))
    q = np.cross(np.array(v[f[5][1]]) - np.array(v[f[5][0]]), np.array(v[f[5][2]]) - np.array(v[f[5][0]]))
    kit.add(MA, v, f if q @ fuori > 0 else [x[::-1] for x in f])


def panno(pezzo, pelle):
    """la mantella che scende fra la roccia e le gambe e si allarga a terra."""
    q = masso([(728, 688), (741, 690), (752, 730), (752, 770), (735, 812), (690, 812), (694, 775), (712, 730)], 0.02, 0.24, 0.0, lambda px, py: 0.20 + 0.14 * max(0, py - 700) / 110)
    for a in (((731, 684, .21), (714, 722, .26), (700, 758, .32), (689, 800, .37)), ((733, 684, .22), (722, 724, .27), (712, 764, .33), (702, 806, .39)), ((734, 686, .22), (728, 728, .27), (722, 770, .33), (716, 810, .39)), ((737, 688, .22), (736, 730, .27), (731, 772, .32), (728, 806, .37)),
              ((741, 690, .21), (745, 728, .25), (748, 762, .28), (744, 796, .32)), ((729, 690, .19), (708, 728, .24), (694, 762, .30), (681, 798, .36))):
        q += CF(a, 0.017, 0.023)
    q += CF([(700, 806, .42), (722, 818, .47), (748, 826, .50), (772, 826, .50), (781, 812, .48)], 0.016, 0.012) + CF([(710, 802, .42), (734, 813, .47), (760, 818, .50), (778, 812, .49)], 0.018, 0.014) + CF([(690, 800, .40), (706, 815, .46), (722, 824, .49)], 0.016, 0.012)
    pezzo("mantella", q, 3400, 0.0080, 2)


def trofei(pezzo, pelle):
    """fucile, elmetto, manico, foglie e fiori sulla roccia."""
    q = masso([(510, 801), (585, 800), (600, 797), (614, 797), (668, 803), (670, 815), (612, 812), (592, 818), (574, 829), (513, 837)], 0.485, 0.545)
    q += W([(664, 808, .515), (740, 813, .515), (838, 820, .515)], 0.027, 0.024) + CF([(618, 814, .515), (622, 825, .515), (634, 828, .515), (650, 826, .515), (656, 815, .515)], 0.0085) + W([(618, 792, .515), (640, 795, .515), (672, 798, .515)], 0.012, 0.012) + W([(620, 793, .53), (618, 790, .56)], 0.011, 0.013)
    pezzo("fucile", q, 1500, 0.0072, 1, 0.1)
    q = W([(688, 796, .47), (679, 813, .54), (671, 828, .56)], 0.026, 0.024) + W([(672, 826, .56), (670, 830, .562)], 0.029, 0.029) + W([(682, 795, .47), (696, 797, .47)], 0.014, 0.014)
    pezzo("manico", q, 420, 0.0085, 1, 0.1)
    x, z, d = V(761, 803, 0.385)
    posa(MA, gira(elmetto(), 62, 0, 4), x, z, d, 0.98)
    P, rng = pelle("roccia", staccato=0.5), random.Random(1922)
    _, su = None, lambda px, py: np.array(P([(px, py, 0.3), (px + 1, py, 0.3)], 0.004, netto=True)[0][1][8])

    def ramo(px, py, ang, n, l, w):
        """rametto di foglie sdraiato sulla roccia: ang in gradi, 0 = verso destra, 90 = in alto."""
        for i in range(n):
            t, lato = i / max(1, n - 1), 1 if i % 2 else -1
            a = math.radians(ang + lato * 48 * (1 - t * 0.8) + rng.uniform(-12, 12))
            o = su(px + math.cos(math.radians(ang)) * 9.0 * i, py - math.sin(math.radians(ang)) * 9.0 * i) + (0, 0, 0.006)
            foglia(MA, o, o + np.array((math.cos(a), math.sin(a), rng.uniform(0.02, 0.22))) * l * rng.uniform(.8, 1.2), w, (rng.uniform(-.25, .25), rng.uniform(-.1, .3), 1), .012)
    for px, py, ang, n in ((655, 846, 185, 9), (655, 850, 205, 7), (660, 852, 235, 5), (668, 852, 270, 4), (676, 846, -12, 8), (680, 842, 14, 7), (672, 856, -40, 6), (600, 842, 170, 5), (610, 862, 215, 4), (560, 770, 75, 4), (585, 775, 60, 5), (620, 765, 15, 5), (612, 745, 95, 5), (600, 740, 140, 4), (640, 740, 35, 4), (565, 735, -80, 6), (628, 772, -25, 3), (640, 838, 170, 9), (700, 838, 8, 9), (690, 856, -28, 7), (640, 868, 215, 6), (655, 866, 255, 4), (618, 852, 190, 8), (730, 846, -8, 5), (548, 742, -85, 6), (556, 738, -75, 6), (600, 760, 190, 5), (606, 768, 250, 4), (630, 752, 60, 4), (618, 738, 75, 5)):
        ramo(px, py, ang, n, 0.058, 0.018)
    q = []
    for cx, cy, sx, sy, n in ((618, 750, 20, 13, 30), (590, 748, 13, 10, 12), (668, 846, 11, 8, 14), (600, 864, 14, 10, 12), (645, 860, 9, 7, 8)):
        for _ in range(n):
            o = su(rng.gauss(cx, sx * .55), rng.gauss(cy, sy * .55))
            r = rng.uniform(.010, .019)
            q.append(("u", tuple(o + (0, 0, .006)), (r, r, r * .9)))
    q += P([(655, 846, .4), (620, 846, .4), (585, 840, .4)], .008, netto=True) + P([(670, 846, .4), (710, 850, .4), (745, 842, .4)], .008, netto=True) + P([(800, 822, .4), (806, 840, .4), (820, 856, .4), (842, 858, .4)], .010, .008, netto=True)
    pezzo("fiori", q, 2600, 0.0068, 1, 0.1)


# ---- tinte e texture -----------------------------------------------------------------------------------------------------
def tinte(ob):
    """il marmo a tre tinte: sporco dove è incassato, grigio dove la pioggia ci batte da sopra."""
    me = ob.data
    m = {n: me.materials.find(n) for n in (MA, MS, MG)}
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    giro = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) for b, n in ((0.45, 5), (1.0, 8), (1.6, 8), (2.2, 5)) for a in (2 * math.pi * i / n for i in range(n))]
    luce = {}
    for p in me.polygons:
        if p.material_index == m[MA]:
            o = p.center + p.normal * 0.004
            v = [g for g in giro if g.dot(p.normal) > 0.1]
            luce[p.index] = sum(bvh.ray_cast(o, g, 0.22)[0] is None for g in v) / max(1, len(v))
    vicini = {}
    for i in luce:
        for v in me.polygons[i].vertices:
            vicini.setdefault(v, []).append(i)
    for i in luce:
        q = [j for v in me.polygons[i].vertices for j in vicini[v]]
        p, k, su = me.polygons[i], sum(luce[j] for j in q) / len(q), sum(me.polygons[j].normal.z for j in q) / len(q)
        p.material_index = m[MS] if k < 0.34 else m[MG] if su > 0.80 and k > 0.80 else m[MA]


def texture():
    rng = np.random.default_rng(1918)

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

    def liscio(nome, a, macchie=0.0, grigio=0.0):
        def f(u, v):
            t = np.array(kit.COLORS[nome]) * (1 + morbido(256, 5, 4) * a + morbido(256, 26, 6) * a * 0.8 + morbido(256, 50, 50) * a * 0.6 + rng.uniform(-0.025, 0.025, (256, 256)))[..., None]
            m = np.clip(morbido(256, 70, 60) + 0.5 * morbido(256, 7, 6) - 0.75, 0, 1)[..., None] * macchie
            g = np.clip(morbido(256, 9, 4) + morbido(256, 22, 12) * 0.6 - 0.35, 0, 0.6)[..., None] * grigio
            return (t * (1 - g) + np.array((0.500, 0.490, 0.450)) * g) * (1 - m)
        return f

    def nomi(u, v):
        """colonne di righe rotte: nessun nome vero."""
        n = 256
        t = np.array(kit.COLORS[NO]) * (1 + morbido(n, 9, 5) * 0.03 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
        px, py = np.meshgrid(np.arange(n), np.arange(n))
        c, x = px // 32, (px % 32) / 32
        fine = rng.uniform(0.62, 0.90, (52, 8))[np.clip(py // 5, 0, 51), np.clip(c, 0, 7)]
        scritto = (py % 5 > 0) & (py % 5 < 4) & (x > 0.12) & (x < fine)
        return np.where((scritto & (rng.random((n, n)) < 0.55))[..., None], t * 0.62, t)

    fai = lambda nome, f, n=256: dipingi(nome, n, f, "galatone_cad_" + nome.split("_", 1)[1])
    piccola = lambda m: fai(m, lambda u, v: np.array(kit.COLORS[m]) * (1 + rng.uniform(-0.07, 0.07, (32, 32)))[..., None], 32)
    return {TR: fai(TR, liscio(TR, 0.06, 0.35)), GR: fai(GR, liscio(GR, 0.09, 0.35)), SE: fai(SE, liscio(SE, 0.10, 0.30)), LA: fai(LA, liscio(LA, 0.03, 0.05, 0.25)), NO: fai(NO, nomi), MA: fai(MA, liscio(MA, 0.045, 0.05, 0.40)),
            MS: fai(MS, liscio(MS, 0.06, 0.10, 0.45)), MG: fai(MG, liscio(MG, 0.08, 0.16, 0.6)), LE: piccola(LE), BO: piccola(BO)}


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    pietra(sol)
    if not solo_pietra:
        gruppo()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not solo_pietra:
        for m in (MS, MG):                                             # le altre due tinte del marmo: stesso materiale, altra texture
            if m in bpy.data.materials:
                bpy.data.materials.remove(bpy.data.materials[m])
            c = ob.data.materials[ob.data.materials.find(MA)].copy()
            c.name = m
            ob.data.materials.append(c)
        patina(ob, MA)
        tinte(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.025
    ob["lod1_fermi"] = ",".join((LE, NO, BO))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
