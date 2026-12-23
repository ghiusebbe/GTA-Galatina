"""
Monumento ai Caduti di Copertino (Piazza Umberto I): pilastro di blocchi di pietra incastrati col fante di bronzo e la bandiera, e accanto,
su una base bassa, il gruppo di pietra con le figure avvinghiate. Attorno la siepe quadrata.

    blender -b Modelli/copertino_caduti.blend --python Modelli/copertino_caduti.py [-- bozza] [-- pietra]
    blender -b Modelli/copertino_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: tre cartoline degli anni Settanta-Ottanta e la foto aerea (Tools/sorgenti/copertino_caduti/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Coordinate: origine al centro della siepe; il davanti è il lato della lastra coi nomi (ovest), x verso destra di chi la guarda (sud), z da terra,
d verso chi guarda, in metri veri. V(px, py, d) vuole i pixel della cartolina di giorno raddrizzata (1776x1248). Il fante guarda verso -x (nord).
I nomi dei caduti sono righe che non si leggono.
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
from kit import box, tube  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, alleggerisci, catena, curva, dipingi, filo, gira, ingombro, patina, testa, tronco  # noqa: E402

ID = "copertino_caduti"
CH = "cop_chiara"
CE, CA, MA, NO, BL, GR, GO, GG, CO, PA, TE, SI, BR = ("cop_pietra", "cop_calda", "cop_marmo", "cop_nomi", "cop_base", "cop_gruppo", "cop_gruppo_ombra", "cop_gruppo_grigio", "cop_cordolo", "cop_cotto",
                                                      "cop_terra", "cop_siepe", "cop_bronzo")
kit.COLORS.update({CH: (0.725, 0.670, 0.580), CE: (0.690, 0.645, 0.570), CA: (0.735, 0.650, 0.530), MA: (0.850, 0.835, 0.785), NO: (0.850, 0.835, 0.785), BL: (0.790, 0.755, 0.670), GR: (0.590, 0.528, 0.432), GO: (0.425, 0.368, 0.290),
                   GG: (0.545, 0.500, 0.435), CO: (0.640, 0.600, 0.520), PA: (0.680, 0.545, 0.460), TE: (0.440, 0.350, 0.250), SI: (0.200, 0.265, 0.110), BR: (0.300, 0.262, 0.208)})
kit.TILE.update({CH: 1.9, CE: 2.1, CA: 1.7, MA: 1.8, NO: 1.3, BL: 2.2, GR: 1.6, GO: 1.6, GG: 1.6, CO: 2.0, PA: 1.6, TE: 1.5, SI: 1.2, BR: 2.4})
S = scultura.scolpisci
SX = (-1, 1)
_F = Ricalco(ID, "a")
V = _F.punto
W = lambda pt, r0, r1=None: catena([V(*q) for q in pt], r0, r1)               # rotolo per i punti letti sulla cartolina
U = lambda px, py, d, *r: ("u", V(px, py, d), r)


# ---- pietra --------------------------------------------------------------------------------------------------------------
def blocco(mat, x0, x1, z0, z1, d0, d1, s=0.008):
    """blocco con gli spigoli appena smussati: di sole pieno il filo di luce sullo spigolo stacca un blocco dall'altro."""
    a, b, x, d = (x1 - x0) / 2, (d1 - d0) / 2, (x0 + x1) / 2, (d0 + d1) / 2
    v = [kit.P(x + sx * (a - k), z, d + sd * (b - k)) for z, k in ((z0, s), (z0 + s, 0), (z1 - s, 0), (z1, s)) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(3) for k in range(4)]
    kit.add(mat, v, f + [[3, 2, 1, 0], [12, 13, 14, 15]])


def terra(sol):
    sol(True)
    for a, b, c, d in ((-3.6, 3.6, 3.45, 3.6), (-3.6, 3.6, -3.6, -3.45), (-3.6, -3.45, -3.45, 3.45), (3.45, 3.6, -3.45, 3.45)):
        box(CO, a, b, -0.10, 0.12, c, d)                                # cordolo
    sol(False)
    box(TE, -3.46, 3.46, -0.10, 0.060, -3.46, 3.46)
    box(PA, -2.55, 2.55, 0.0, 0.085, -2.55, 2.55)


def base_gruppo(sol):
    """blocco sotto il gruppo e la lastra bassa a L che gira attorno al pilastro, con la targhetta di bronzo coricata."""
    sol(True)
    blocco(BL, -1.72, -0.62, 0.0, 0.80, 0.62, 1.65, 0.014)
    v = [(-0.63, 0.0), (1.13, 0.0), (1.13, 0.525), (-0.63, 0.525)]
    kit.prism(BL, v, 0.72, 1.645)
    blocco(BL, 1.12, 2.03, 0.0, 0.605, -0.40, 1.65, 0.014)
    sol(False)
    a, b = V(1060, 1016, 0.90), V(1133, 1012, 0.90)
    box(BR, a[0], b[0], 0.52, 0.540, 0.80, 1.00)


def pilastro(sol):
    sol(True)
    blocco(CE, 1.16, 2.04, 0.0, 0.655, -2.02, -0.45, 0.012)             # zoccolo
    blocco(CE, 1.16, 1.92, 0.64, 1.250, -1.90, -0.555)                  # fusto, un po' rientrato in basso
    blocco(CE, 1.12, 1.98, 1.245, 3.335, -1.92, -1.00)
    blocco(CE, 1.20, 1.98, 1.245, 3.335, -1.05, -0.605)
    sol(False)
    # davanti (ovest)
    blocco(CE, 1.925, 1.995, 2.70, 3.335, -1.05, -0.560)                # lesena stretta a destra
    blocco(CE, 1.49, 2.00, 1.250, 1.90, -1.00, -0.545)                  # parete bassa a destra
    blocco(CE, 1.20, 1.462, 1.38, 1.952, -1.00, -0.500)                 # pannello sotto la lastra
    blocco(MA, 1.20, 1.768, 1.955, 3.262, -1.01, -0.500, 0.006)         # lastra dei nomi
    kit.add(NO, [kit.P(x, z, -0.4988) for x, z in ((1.222, 1.985), (1.748, 1.985), (1.748, 3.235), (1.222, 3.235))], [[0, 1, 2, 3]])
    blocco(CE, 1.155, 2.000, 3.325, 3.705, -1.92, -0.475)               # fascia sotto la cornice
    sol(True)
    blocco(CA, 1.612, 2.150, 1.825, 2.735, -0.745, -0.395)              # cassa
    blocco(CH, 1.145, 1.622, 0.980, 1.412, -0.62, -0.355)               # dado
    blocco(CE, 1.075, 2.030, 3.700, 3.845, -1.34, -0.430, 0.006)        # cornice
    # fianco nord (sinistra di chi guarda la lastra)
    blocco(CH, 1.000, 1.60, 3.430, 3.915, -1.76, -1.262)
    blocco(CE, 1.015, 1.30, 3.080, 3.395, -1.71, -1.195)
    sol(False)
    blocco(CE, 1.085, 1.30, 1.520, 2.665, -1.33, -0.790)
    blocco(CE, 1.020, 1.30, 1.210, 2.050, -1.67, -1.180)
    blocco(CE, 1.030, 1.30, 0.660, 1.605, -1.51, -0.880)
    # fianco sud
    sol(True)
    blocco(CH, 1.80, 2.195, 3.250, 3.950, -1.262, -0.632)
    blocco(CH, 1.90, 2.480, 3.215, 3.910, -1.76, -1.262)
    sol(False)
    blocco(CE, 1.90, 2.160, 2.680, 3.100, -1.14, -0.810)
    blocco(CH, 1.90, 2.060, 1.735, 2.940, -1.93, -1.360)
    blocco(CE, 1.90, 2.015, 1.390, 2.700, -1.38, -0.930)
    blocco(CH, 1.90, 2.110, 0.655, 1.210, -1.240, -0.740)
    blocco(CE, 1.90, 2.075, 0.300, 1.515, -2.02, -1.310)
    # dietro (est): nessuna foto, blocchi come sugli altri lati
    blocco(CE, 1.24, 1.72, 2.05, 3.10, -2.03, -1.85)
    blocco(CH, 1.62, 2.02, 0.98, 1.78, -2.00, -1.85)
    # il blocco alto alle spalle del fante
    sol(True)
    blocco(CE, 2.02, 2.410, 3.890, 4.440, -1.89, -1.50)
    blocco(CE, 2.02, 2.290, 4.430, 4.620, -1.87, -1.55)
    blocco(CE, 2.02, 2.390, 4.610, 5.320, -1.89, -1.56)
    blocco(CE, 1.55, 2.10, 3.700, 3.930, -1.92, -1.40)
    sol(False)


def siepe():
    """pitosforo basso: un nucleo scuro gobbo e sopra le foglie; varco sul lato nord come in foto."""
    rng = random.Random(1924)
    tratti = [(-3.25, 3.25, 2.45, 3.25), (-3.25, 3.25, -3.25, -2.45), (2.45, 3.25, -2.48, 2.48), (-3.25, -2.45, 1.18, 2.48), (-3.25, -2.45, -2.48, -0.95)]
    for x0, x1, d0, d1 in tratti:
        ingombro(x0, x1, 0.0, 0.55, d0, d1)
        nx, nd = max(2, round((x1 - x0) / 0.29)), max(2, round((d1 - d0) / 0.29))
        g = {}
        v, f = [], []

        def alto(x, d):
            return 0.56 + 0.075 * noise.noise(Vector((x * 1.9, d * 1.9, 3.0))) + 0.05 * noise.noise(Vector((x * 6, d * 6, 1.0)))
        for i in range(-1, nx + 2):
            for j in range(-1, nd + 2):
                bordo = i in (-1, nx + 1) or j in (-1, nd + 1)
                a, b = min(nx, max(0, i)), min(nd, max(0, j))
                x, d = x0 + (x1 - x0) * a / nx, d0 + (d1 - d0) * b / nd
                o = 0.055 * noise.noise(Vector((x * 4, d * 4, 7.0)))
                sx, sd = (-1 if a == 0 else 1 if a == nx else 0), (-1 if b == 0 else 1 if b == nd else 0)
                g[i, j] = len(v)
                v.append(kit.P(x + sx * (o - (0.03 if bordo else 0.09)), 0.05 if bordo else alto(x, d) - (0.07 if sx or sd else 0), d + sd * (o - (0.03 if bordo else 0.09))))
        for i in range(-1, nx + 1):
            for j in range(-1, nd + 1):
                f.append([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]])
        kit.add(SI, v, f)
        area = (x1 - x0) * (d1 - d0) + 2 * 0.55 * ((x1 - x0) + (d1 - d0))
        for _ in range(int(area * 62)):                                 # ciuffetti: tre foglie a rosetta
            lx, ld = x1 - x0, d1 - d0
            t = rng.random() * (lx * ld + 1.1 * (lx + ld))
            if t < lx * ld:
                x, d = rng.uniform(x0, x1), rng.uniform(d0, d1)
                o, n = (x, alto(x, d) - 0.015, d), (rng.uniform(-.5, .5), 1.0, rng.uniform(-.5, .5))
            else:
                z = rng.uniform(0.12, 0.52)
                if rng.random() < lx / (lx + ld):
                    s = rng.choice(SX)
                    o, n = (rng.uniform(x0, x1), z, (d1 if s > 0 else d0) - s * 0.045), (rng.uniform(-.5, .5), rng.uniform(0, .8), s)
                else:
                    s = rng.choice(SX)
                    o, n = ((x1 if s > 0 else x0) - s * 0.045, z, rng.uniform(d0, d1)), (s, rng.uniform(0, .8), rng.uniform(-.5, .5))
            ciuffo(rng, np.array(o), np.array(n, float))


def ciuffo(rng, o, n):
    n /= np.linalg.norm(n)
    u = np.cross(n, (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
    u /= np.linalg.norm(u) or 1
    w, a0 = np.cross(n, u), rng.uniform(0, 6.28)
    for k in range(3):
        a = a0 + 2.09 * k + rng.uniform(-.4, .4)
        t, l = u * math.cos(a) + w * math.sin(a), w * math.cos(a) - u * math.sin(a)
        L = rng.uniform(0.085, 0.135)
        p = [o, o + t * L * .55 + n * L * .42 - l * L * .27, o + t * L + n * L * .50, o + t * L * .55 + n * L * .42 + l * L * .27]
        kit.add("cop_foglie", [kit.P(*q) for q in p], [[0, 1, 2, 3]])


kit.COLORS["cop_foglie"], kit.TILE["cop_foglie"] = (0.255, 0.340, 0.135), 0.7


# ---- figure --------------------------------------------------------------------------------------------------------------
def grezza(pezzo, forza=1.0, passo=1.0):
    """la mano dello scultore: gobbe di pochi millimetri."""
    v, f = pezzo
    out = []
    for p in v:
        n, m = noise.noise_vector(Vector(p) * 7.0 * passo), noise.noise_vector(Vector(p) * 27.0 * passo)
        out.append(tuple(c + forza * (0.012 * n[i] + 0.005 * m[i]) for i, c in enumerate(p)))
    return out, f


def pelle(mat, nome, q, voxel, tris, liscia=2, forza=0.3, righe=()):
    """righe = pieghe viste sulla cartolina: (larga in pixel, alta in centimetri, (px, py), (px, py), ...)"""
    p = S("cop_" + nome, q, voxel, 10 ** 6 if righe else tris, liscia)
    if righe:
        p = alleggerisci(_F.scolpisci_pieghe(p, [(pt, w, h / 100) for w, h, *pt in righe]), tris)
    p = grezza(p, forza)
    posa(mat, p, 0, 0, 0)
    return p


def giro_schiena(albero, c, gradi, z):
    a = math.radians(gradi)
    u = Vector((math.cos(a), 0, -math.sin(a)))
    return albero.ray_cast(Vector((c.x, z, c.z)) + u * .9, -u)[0] or Vector((c.x, z, c.z))


def gruppo():
    """tre corpi nudi avvinghiati, sbozzati nella pietra. Z(a, b, d) = punto letto sull'ingrandimento della cartolina (5,5 volte, da 730,600)."""
    ingombro(-1.62, -0.70, 0.80, 2.80, 0.72, 1.55)
    Z = lambda a, b, d: V(730 + a / 5.5, 600 + b / 5.5, d)
    R = lambda pt, r0, r1=None: catena([Z(*q) for q in pt], r0, r1)
    O = lambda a, b, d, *r: ("u", Z(a, b, d), r[:3], *r[3:])
    P = lambda a, b: (730 + a / 5.5, 600 + b / 5.5)
    tutto, pieghe = [], []
    # zolla di pietra ai piedi
    q = [O(620, 2075, 1.13, .56, .095, .42), O(330, 2070, 1.20, .27, .100, .34), O(900, 2070, 1.10, .31, .095, .34), O(480, 2085, 1.28, .30, .085, .30), O(800, 2085, .98, .33, .085, .30), O(620, 1990, 1.05, .30, .10, .26)]
    q += R([(110, 2010, 1.30), (230, 2040, 1.36), (350, 2030, 1.40), (520, 1990, 1.38)], .045, .075) + R([(640, 1975, 1.42), (800, 1968, 1.44), (930, 1935, 1.40), (1070, 1905, 1.30)], .062, .036)
    # dietro: la schiena curva e nuda che si vede di notte da sud; dai fianchi in giù un panno (il lato est è stimato)
    q += R([(480, 330, 1.06), (560, 470, 1.00), (640, 600, 0.97)], .125, .150) + R([(470, 640, 1.02), (520, 760, 0.99), (560, 900, 0.95)], .150, .150) + R([(640, 600, 0.98), (640, 800, 0.95), (640, 1000, 0.92)], .145, .150)
    q += R([(400, 420, 1.03), (440, 540, 0.99)], .100, .115) + R([(690, 440, 1.02), (720, 560, 0.99)], .105, .115)                                      # scapole
    q += [O(500, 1130, 0.94, .185, .165, .165), O(760, 1130, 0.94, .185, .165, .165), O(560, 1350, 0.95, .20, .24, .17), O(740, 1350, 0.95, .20, .24, .17)]
    q += R([(560, 1400, 0.97), (570, 1950, 0.99)], .165, .180) + R([(740, 1400, 0.96), (740, 1950, 0.98)], .160, .175)
    base = S("cop_schiena", q, .0180, 5000, 1)
    albero, rng = BVHTree.FromPolygons([Vector(p) for p in base[0]], base[1]), random.Random(12)
    c = Vector(Z(650, 1400, 1.02))

    def panno(gradi, giu, su_, r0, r1, storto=0.0):
        """piega che scende lungo la schiena: gradi attorno all'asse (0 = sud, 90 = est, dietro)."""
        pt = []
        for k in range(9):
            z, a = su_ + (giu - su_) * k / 8, math.radians(gradi + storto * k / 8 + 4 * math.sin(k * 1.3 + gradi))
            u = Vector((math.cos(a), 0, -math.sin(a)))
            h = albero.ray_cast(Vector((c.x, z, c.z)) + u * .9, -u)[0]
            if h:
                pt.append(tuple(h + u * r0 * .25))
        return filo(pt, r0, r1) if len(pt) > 3 else []
    for k in range(15):
        q += panno(-22 + 14.5 * k + rng.uniform(-3, 3), .93, 1.74 - .10 * (k % 3) + rng.uniform(-.04, .04), .018 + .006 * (k % 2), .034 + .010 * (k % 3), rng.uniform(-10, 12))
    for k in range(3):
        q += filo([tuple(giro_schiena(albero, c, g, 1.74 + .036 * k + .03 * math.sin(g * .045))) for g in range(-20, 190, 14)], .022)
    tutto += q
    # la figura in alto: capo chino, braccio che scende con la mano aperta, petto arcuato
    q = [O(438, 215, 1.17, .094, .132, .110), O(430, 145, 1.16, .062, .075, .075), O(440, 285, 1.17, .100, .070, .115), O(625, 325, 1.10, .078, .085, .090), O(600, 385, 1.10, .10, .055, .095)]
    q += R([(300, 365, 1.16), (292, 440, 1.20), (318, 540, 1.24)], .062, .066) + R([(318, 540, 1.24), (350, 690, 1.31), (420, 830, 1.38), (470, 910, 1.42)], .068, .050)
    q += R([(385, 372, 1.24), (500, 360, 1.27), (620, 392, 1.24), (700, 450, 1.18)], .062, .070) + R([(340, 380, 1.16), (420, 400, 1.12)], .070, .080)
    q += [O(445, 610, 1.15, .115, .100, .135), O(655, 625, 1.16, .165, .098, .145), O(560, 560, 1.10, .20, .11, .13), O(560, 700, 1.07, .17, .10, .12), O(590, 800, 1.04, .15, .12, .11)]
    q += R([(700, 445, 1.17), (780, 495, 1.20), (845, 590, 1.20), (850, 640, 1.21)], .066, .052)
    q += [O(420, 490, 1.21, .075, .042, .060), O(452, 512, 1.255, .030, .030, .035), O(400, 440, 1.22, .040, .024, .045), O(570, 475, 1.20, .055, .030, .050)]      # il volto rovesciato nell'ombra
    tutto += q
    pieghe += [(3.2, -2.0, P(520, 560), P(518, 640), P(530, 700)), (5, 1.2, P(400, 690), P(470, 705), P(520, 690)), (6, 1.4, P(540, 690), P(660, 690), P(770, 655)), (4, -1.4, P(385, 415), P(470, 430), P(560, 425), P(620, 440)),
          (4, -1.2, P(395, 545), P(470, 545), P(560, 520), P(615, 500)), (4, .9, P(300, 480), P(330, 600), P(380, 740)), (3.5, .9, P(715, 480), P(790, 560), P(835, 640)), (4, -.8, P(360, 310), P(440, 322), P(520, 300)), (4, .7, P(560, 760), P(600, 790), P(650, 770))]
    # il corpo di mezzo: gambe piegate che salgono fra le braccia, dorso riverso
    q = R([(815, 690, 1.24), (755, 745, 1.29), (705, 820, 1.32)], .052, .060) + R([(705, 820, 1.32), (727, 905, 1.31)], .060, .088) + R([(727, 905, 1.31), (745, 1010, 1.29), (775, 1150, 1.24)], .088, .078)
    q += R([(862, 660, 1.21), (890, 760, 1.17), (930, 890, 1.13), (985, 1040, 1.09)], .040, .066) + R([(985, 1040, 1.09), (1030, 1150, 1.09)], .070, .098)
    q += [O(790, 1170, 1.20, .118, .105, .125), O(1010, 1165, 1.10, .125, .088, .130), O(900, 1110, 1.14, .12, .070, .12), O(925, 1240, 1.10, .055, .10, .08)]
    q += [O(620, 1300, 1.23, .205, .125, .165, -.35), O(530, 1230, 1.24, .13, .085, .13), O(690, 1375, 1.24, .17, .085, .16), O(800, 1330, 1.16, .12, .10, .13)]
    q += R([(500, 1290, 1.30), (455, 1330, 1.33), (450, 1440, 1.33), (500, 1500, 1.32)], .050, .045)
    tutto += q
    pieghe += [(5, -1.5, P(840, 1165), P(865, 1230), P(905, 1300)), (4, -1.0, P(720, 1200), P(790, 1215), P(840, 1185)), (6, 1.2, P(560, 1200), P(680, 1230), P(720, 1330)), (7, -1.2, P(600, 1290), P(690, 1330), P(790, 1350)), (4, .9, P(690, 780), P(715, 900), P(745, 1010)),
          (4, .9, P(880, 740), P(925, 880), P(980, 1010)), (5, -.9, P(930, 1180), P(1020, 1200), P(1090, 1195))]
    # chioma fra le mani, e le dita
    rng, q = random.Random(9), [O(590, 960, 1.20, .115, .135, .13), O(560, 1080, 1.22, .10, .075, .11), O(410, 980, 1.17, .085, .13, .12), O(450, 1090, 1.19, .10, .070, .12)]
    for k in range(34):
        a, b = rng.uniform(365, 660), rng.uniform(865, 1085)
        q += filo([Z(a, b, 1.330 - .0006 * abs(a - 560)), Z(a + rng.uniform(-28, 28), b + 38, 1.345 - .0006 * abs(a - 560)), Z(a + rng.uniform(-34, 34), b + 76, 1.325 - .0006 * abs(a - 560))], .017, .012, 6)
    q += R([(470, 910, 1.42), (505, 975, 1.45), (520, 1010, 1.45)], .046, .050)
    for k in range(4):
        q += R([(497 + 26 * k, 1010, 1.475), (497 + 33 * k, 1058, 1.485), (505 + 36 * k, 1112 - 5 * abs(k - 1), 1.450)], .0185, .0125)
    q += R([(540, 985, 1.46), (585, 1005, 1.48), (612, 1035, 1.465)], .018, .012)
    tutto += q
    # la figura in basso: il braccio-gamba a sinistra, la coscia, il ginocchio, la testa abbandonata
    q = R([(400, 940, 1.14), (375, 1040, 1.20), (375, 1130, 1.24), (380, 1240, 1.27), (415, 1400, 1.30)], .070, .064) + R([(415, 1400, 1.30), (440, 1560, 1.32), (435, 1700, 1.35), (450, 1800, 1.38)], .080, .058)
    q += [O(395, 1010, 1.14, .080, .075, .10)]
    for k in range(4):
        q += R([(425 + 24 * k, 1800, 1.40), (428 + 31 * k, 1855, 1.415), (432 + 36 * k, 1905 - 8 * k, 1.40)], .022, .015)
    q += R([(560, 1530, 1.27), (700, 1545, 1.36), (850, 1590, 1.45)], .100, .092) + R([(850, 1590, 1.45), (790, 1690, 1.47), (700, 1800, 1.45), (640, 1880, 1.42)], .090, .048)
    q += R([(520, 1690, 1.30), (565, 1790, 1.36), (610, 1890, 1.40)], .050, .042) + R([(630, 1880, 1.42), (590, 1950, 1.43), (510, 1990, 1.43)], .050, .034)
    q += [O(650, 1520, 1.20, .20, .095, .15), O(870, 1500, 1.24, .12, .09, .12)]
    q += [O(1000, 1440, 1.26, .112, .138, .125, .15), O(985, 1500, 1.31, .085, .075, .085), O(925, 1400, 1.24, .070, .080, .09), O(955, 1440, 1.375, .020, .040, .024), O(1000, 1412, 1.365, .050, .018, .020), O(970, 1492, 1.385, .034, .014, .018)]
    tutto += q
    pieghe += [(4, 1.1, P(350, 1040), P(372, 1180), P(400, 1340)), (4, -1.0, P(400, 1420), P(450, 1480), P(500, 1530)), (4, .9, P(410, 1540), P(420, 1660), P(432, 1770)), (6, 1.4, P(530, 1500), P(660, 1480), P(800, 1470)), (6, -1.3, P(560, 1590), P(680, 1600), P(780, 1580)),
          (4, 1.0, P(830, 1650), P(760, 1760), P(680, 1850)), (3, -.8, P(930, 1385), P(980, 1395), P(1030, 1385)), (3, -.7, P(945, 1520), P(985, 1530), P(1020, 1515))]
    pelle(GR, "gruppo", tutto, .0105, 30000, 1, .75, pieghe)


def elmo():
    """elmetto a calotta liscia con la falda corta tutt'attorno; origine al centro della falda, lungo in d."""
    prof = [(0.142, -0.010), (0.160, -0.008), (0.163, 0.000), (0.146, 0.012), (0.136, 0.030), (0.132, 0.068), (0.119, 0.106), (0.092, 0.138), (0.052, 0.158), (0.004, 0.164)]
    n, v = 28, []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((r * 0.84 * math.cos(a), z - 0.016 * abs(math.cos(a)) * (r > 0.14), r * 1.06 * math.sin(a)))
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]
    return v, f + [list(range(n))[::-1], list(range(n * len(prof) - n, n * len(prof)))]


def fante():
    """il fante in piedi rivolto a nord: fucile spianato al fianco destro, bandiera nella mano sinistra, col drappo che ricade sul braccio."""
    ingombro(1.15, 1.95, 3.845, 6.10, -1.65, -0.50)
    C = -1.03                                                          # asse del corpo
    tronco_ = [(3.840, .30, .33), (3.925, .285, .315), (3.935, .27, .30)]
    v = [kit.P(1.60 + sx * a, z, -0.98 + sd * b) for z, a, b in tronco_ for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(BR, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in (0, 1) for k in range(4)] + [[8, 9, 10, 11]])
    # giubba e maniche
    q = [U(1099, 284, C, .172, .250, .275), U(1101, 266, C, .150, .130, .290), U(1099, 322, C, .160, .200, .240), U(1096, 350, C, .180, .170, .250), U(1096, 364, C, .188, .130, .262)]
    q += W([(1112, 269, -0.79), (1107, 260, -0.90), (1105, 256, C), (1107, 260, -1.16), (1112, 270, -1.27)], .084, .084) + W([(1106, 258, C), (1103, 238, C)], .086, .074) + [("t", V(1098, 336, C), V(1095, 374, C), .190, .222), *[("t", V(1098, 338, C + k * .7), V(1096, 374, C + k), .180, .215) for k in (-.10, -.05, .05, .10)], ("t", V(1104, 338, -1.13), V(1105, 376, -1.17), .165, .200)]
    q += W([(1115, 265, -0.75), (1136, 281, -0.67), (1151, 295, -0.625)], .090, .080) + W([(1151, 295, -0.625), (1145, 330, -0.61), (1138, 358, -0.625)], .080, .060) + W([(1139, 353, -0.62), (1137, 364, -0.625)], .062, .064)
    gd, pd = (1.745, 5.285, -1.385), (1.475, 4.985, -1.375)
    q += [("c", V(1114, 271, -1.265), gd, .084, .072), ("c", gd, pd, .070, .054), ("c", (1.51, 5.03, -1.383), (1.48, 4.99, -1.377), .062, .064)]
    p0 = S("cop_nudo", q, .0150, 4000, 1)
    albero = BVHTree.FromPolygons([Vector(p) for p in p0[0]], p0[1])

    def lato(pt, r0, r1, verso=(0, 0, 1), da=-1.62):
        """piega appoggiata al corpo dal lato che nessuna cartolina mostra (stimata): pt = (x, z)."""
        h = [albero.ray_cast(Vector((x, z, da)), Vector(verso))[0] for x, z, *_ in curva([(x, z, 0) for x, z in pt], .03)]
        h = [tuple(k - Vector(verso) * r0 * .1) for k in h if k is not None]
        return filo(h, r0, r1) if len(h) > 3 and max(math.dist(a, b) for a, b in zip(h, h[1:])) < .12 else []
    for k in range(8):
        z = 5.58 - 0.085 * k
        q += lato([(1.68 - .03 * (k % 2), z + .03), (1.55, z - .03 - .02 * (k % 3)), (1.40, z - .06), (1.30, z - .05 + .02 * (k % 2))], .021, .012)
    for k in range(6):
        q += lato([(1.36 + .07 * k, 5.13), (1.35 + .085 * k, 5.00), (1.33 + .10 * k, 4.86)], .012, .022)
    a, b = np.array(V(1114, 271, -1.265)), np.array(gd)
    for k in range(5):
        m = a * (1 - .19 * k - .12) + b * (.19 * k + .12)
        q += catena([tuple(m + (-.078, .02, -.01)), tuple(m + (-.02, -.012, -.080)), tuple(m + (.066, -.04, -.040))], .017, .011)
    righe = [(5, 2.7, (1080, 282), (1090, 274), (1104, 268), (1116, 262)), (4, 2.5, (1086, 292), (1094, 300), (1100, 314), (1098, 326)), (4, -2.0, (1094, 276), (1096, 292), (1098, 308), (1094, 322)), (4, 2.5, (1106, 274), (1106, 292), (1103, 310), (1098, 322)),
             (4, 2.4, (1112, 282), (1112, 300), (1107, 316), (1100, 328)), (5, 3.1, (1078, 312), (1086, 322), (1096, 324)), (4, 2.5, (1118, 296), (1112, 312), (1104, 326), (1094, 332)), (4, -2.4, (1076, 328), (1088, 332), (1102, 330), (1116, 324)),
             (4, 0.9, (1092, 346), (1106, 342), (1118, 338)), (4, 1.1, (1086, 362), (1098, 366), (1112, 362), (1120, 354)), (5, -0.8, (1084, 350), (1094, 354), (1108, 352)), (4, 1.0, (1076, 340), (1078, 356), (1076, 370)),
             (4, 2.5, (1147, 276), (1146, 290), (1140, 304)), (4, 2.2, (1156, 284), (1150, 298), (1140, 308)), (4, 2.0, (1155, 306), (1147, 314), (1137, 320)), (4, 1.7, (1149, 326), (1143, 336), (1135, 342)), (3, -1.5, (1130, 356), (1138, 357), (1146, 354))]
    corpo = pelle(BR, "corpo", q, .0108, 8500, 2, .22, righe)
    # calzoni, fasce, scarponi
    aS, gS, cS = V(1099, 374, -0.90), V(1108, 424, -0.83), V(1114, 476, -0.80)
    aD, gD, cD = V(1108, 374, -1.155), V(1129, 424, -1.08), V(1131, 478, -1.04)
    q = []
    for a, g in ((aS, gS), (aD, gD)):
        m = tuple((np.array(a) * .45 + np.array(g) * .55))
        q += [("c", a, m, .122, .118), ("c", m, g, .118, .090), ("u", tuple(np.array(g) + (0, .04, 0)), (.100, .080, .095))]
    pelle(BR, "calzoni", q, .0098, 3800, 2, .2, [(4, 1.4, (1084, 388), (1094, 394), (1106, 390)), (4, 1.3, (1090, 400), (1100, 406), (1112, 402)), (4, 1.2, (1094, 412), (1104, 418), (1118, 412)), (4, -1.0, (1098, 380), (1104, 396), (1108, 414)), (4, 1.0, (1124, 396), (1128, 410), (1128, 424)), (4, 1.1, (1096, 424), (1106, 429), (1118, 426))])
    q = []
    for g, c in ((gS, cS), (gD, cD)):
        g, c, r = np.array(g) + (0, -.02, 0), np.array(c), (.090, .096, .095, .090, .082, .073, .066, .062, .060)
        for i in range(8):                                             # fasce: ogni giro monta sul precedente
            q.append(("t", tuple(g + (c - g) * i / 8), tuple(g + (c - g) * (i + 1.15) / 8), r[i] * .95, r[i] * 1.05))
        x, z, d = c
        q += [("c", (x, 4.10, d), (x + .02, 4.00, d), .060, .060), ("c", (x + .035, 3.985, d), (x - .13, 3.980, d + .02), .055, .052), ("u", (x - .165, 3.972, d + .025), (.085, .045, .060)), ("c", (x, 4.06, d), (x - .11, 4.005, d + .015), .052, .042),
              ("c", (x + .055, 3.948, d), (x - .20, 3.946, d + .025), .034, .040)]
    pelle(BR, "gambe", q, .0088, 4600, 1, .12)
    # cinturone, giberne, tracolla
    albero = BVHTree.FromPolygons([Vector(p) for p in corpo[0]], corpo[1])

    def giro(z, x0, n=30, r=.016, a0=0.0, a1=2 * math.pi, dz=0.0):
        pt = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            u = Vector((math.cos(a), 0, math.sin(a)))
            h = albero.ray_cast(Vector((x0, z + dz * math.sin(a), C)) + u * .30, -u)[0]
            if h:
                pt.append((h.x + u.x * r * .3, h.y, h.z + u.z * r * .3))
        return pt
    z = V(1096, 329, C)[1]
    q = filo(giro(z, 1.44), .020) + filo(giro(z + .022, 1.44), .017) + filo(giro(z - .022, 1.44), .017)
    for a in (2.45, 2.85, 3.43, 3.83):                                 # giberne sul davanti (verso -x)
        u = np.array((math.cos(a), 0, math.sin(a)))
        p = np.array(giro(z, 1.44, 1, .016, a, a + .001)[0]) + u * .030
        q += [("b", tuple(p + (0, -.012, 0)), (.040, .056, .044)), ("b", tuple(p + (0, .022, 0) + u * .006), (.043, .024, .047)), ("u", tuple(p + (0, -.004, 0) + u * .046), (.011, .011, .011))]
    pelle(BR, "cuoi", q, .0078, 3200, 1, .08)
    # testa ed elmetto
    x, z, d = V(1101.5, 223, C)
    posa(BR, testa("folla_uomo_02", .250, -90, -2, 0, 1900), x - .015, z - .008, d)
    x, z, d = V(1099.5, 214.5, C)
    posa(BR, gira(elmo(), -90, -5, 0), x + .012, z + .004, d, 1.0)
    # fucile al fianco: canna in avanti, calcio dietro il gomito
    a, b = np.array(V(1038.5, 381.5, -1.32)), np.array((1.90, 5.085, -1.58))
    m = lambda t: tuple(a + (b - a) * t)
    tube(BR, m(0), m(.30), .019, .021, 9)
    tube(BR, m(.10), m(.62), .028, .034, 9)
    tube(BR, m(.60), m(.74), .034, .026, 9)
    u = (b - a) / np.linalg.norm(b - a)                                # calcio piatto, più alto in fondo
    l = np.cross(u, (0, 1, 0))
    l /= np.linalg.norm(l)
    h = np.cross(l, u)
    v = [kit.P(*(np.array(m(t)) + l * w * i + h * (g + k * j))) for t, w, k, g in ((.70, .020, .026, 0), (.80, .021, .032, -.010), (1.0, .023, .062, -.034)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(BR, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in (0, 1) for k in range(4)] + [[3, 2, 1, 0], [8, 9, 10, 11]])
    p = np.array(m(.42))
    q = [("u", tuple(p + (0, -.012, .015)), (.060, .040, .040)), ("c", pd, tuple(p + (.02, .0, .0)), .044, .042)]
    for k in range(4):
        q += catena([tuple(p + (.040 - .027 * k, .035, -.045)), tuple(p + (.036 - .027 * k, -.022, -.058)), tuple(p + (.034 - .027 * k, -.052, -.010)), tuple(p + (.034 - .027 * k, -.036, .035))], .0165, .0130)
    # mano sinistra sull'asta
    x, z, d = V(1134, 377, -0.635)
    q += [("u", (x, z, d + .008), (.045, .062, .046)), ("c", V(1137, 364, -0.625), (x, z + .01, d), .044, .046)]
    for k in range(4):
        q += catena([(x + .046, z + .046 - .030 * k, d - .015), (x + .020, z + .040 - .031 * k, d + .056), (x - .030, z + .030 - .031 * k, d + .058), (x - .054, z + .026 - .030 * k, d + .010)], .0175, .0135)
    pelle(BR, "mani", q, .0070, 3000, 1, .06)
    # asta, puntale a lancia e drappo
    p0, p1 = np.array(V(1143.2, 74, -0.41)), np.array(V(1131, 392, -0.645))
    A = lambda t: tuple(p0 + (p1 - p0) * t)
    tube(BR, A(.10), A(.45), .017, .017, 8)
    c = [np.array(A(t)) for t in (0.0, .075, .118, .128)]
    v = []
    for p, r in zip(c, (.002, .046, .012, .016)):
        v += [kit.P(p[0] + r * a, p[1], p[2] + r * .45 * b) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    kit.add(BR, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k][::-1] for i in range(3) for k in range(4)] + [[12, 13, 14, 15]])
    drappo()


def drappo():
    """bandiera raccolta attorno all'asta: anelli letti sulla cartolina (py, px sinistra, px destra, d, mezza profondità) con pieghe che girano scendendo."""
    giri = [(112, 1136.5, 1143, -.440, .030), (122, 1133.5, 1144, -.450, .055), (140, 1129, 1145, -.465, .085), (165, 1125.5, 1147.5, -.490, .115), (190, 1122.5, 1150, -.520, .140), (212, 1121.5, 1153.5, -.550, .155), (232, 1122.5, 1155, -.590, .160),
            (250, 1123, 1156, -.640, .150), (268, 1122, 1154, -.690, .125), (288, 1121, 1149, -.715, .105), (310, 1121, 1143, -.705, .090), (332, 1122, 1140, -.690, .075), (352, 1124, 1139, -.665, .062), (372, 1127, 1138, -.650, .045), (386, 1128, 1139, -.645, .046), (396, 1128, 1139, -.650, .030)]
    P = np.array(giri, float)
    y = np.linspace(P[0, 0], P[-1, 0], 74)
    n, v = 64, []
    for py in y:
        a, b, d, h = (np.interp(py, P[:, 0], P[:, k]) for k in range(1, 5))
        s, (x0, z0, _), (x1, _, _) = (py - y[0]) / (y[-1] - y[0]), V(a, py, d), V(b, py, d)
        for k in range(n):
            t = 2 * math.pi * k / n
            f = 0.84 + 0.19 * math.sin(6 * t + 4.5 * s + 0.9 * math.sin(6 * s)) + 0.10 * math.sin(11 * t - 5 * s) + 0.05 * math.sin(3 * t + 21 * s) + 0.05 * math.sin(17 * t + 6 * s)
            f = 1 - (1 - f) * min(1, s * 7 + .15)
            v.append(((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(t) * f, z0 + .012 * math.sin(3 * t + 12 * s), d + h * math.sin(t) * f))
    m = len(y)
    f = [[n * i + k, n * i + (k + 1) % n, n * i + n + (k + 1) % n, n * i + n + k][::-1] for i in range(m - 1) for k in range(n)] + [list(range(n)), list(range(n * m - n, n * m))[::-1]]
    q = [("m", v, f)]
    # il lembo che ricade sul braccio e dietro la spalla
    for a in range(9):
        t = a / 8
        q += filo([V(1128 + 22 * t, 222 + 4 * t, -.60 + .02 * t), V(1130 + 24 * t, 246 + 6 * t, -.560 + .02 * math.sin(a * 2)), V(1133 + 22 * t, 268 + 10 * t, -.560 + .015 * math.sin(a * 3)), V(1135 + 17 * t, 284 + 14 * t + 5 * math.sin(a * 2.2), -.575)], .020, .013)
    pelle(BR, "drappo", q, .0100, 9000, 1, .10)


def tinte(ob):
    """la pietra del gruppo a tre tinte: scura dove è incavata, grigia dove la pioggia ci batte da sopra."""
    me = ob.data
    m = {n: me.materials.find(n) for n in (GR, GO, GG)}
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    giro = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) for b, n in ((0.45, 5), (1.0, 8), (1.6, 8), (2.2, 5)) for a in (2 * math.pi * i / n for i in range(n))]
    luce, vicini = {}, {}
    for p in me.polygons:
        if p.material_index == m[GR]:
            o = p.center + p.normal * 0.004
            v = [g for g in giro if g.dot(p.normal) > 0.1]
            luce[p.index] = sum(bvh.ray_cast(o, g, 0.25)[0] is None for g in v) / max(1, len(v))
            for k in p.vertices:
                vicini.setdefault(k, []).append(p.index)
    media = luce
    for _ in range(3):                                                 # sfuma: senza, il confine fra le tinte è seghettato
        media = {i: sum(media[j] for v in me.polygons[i].vertices for j in vicini[v]) / sum(len(vicini[v]) for v in me.polygons[i].vertices) for i in luce}
    for i in luce:
        p = me.polygons[i]
        q = [j for v in p.vertices for j in vicini[v]]
        k, su = sum(media[j] for j in q) / len(q), sum(me.polygons[j].normal.z for j in q) / len(q)
        p.material_index = m[GO] if k < 0.40 else m[GG] if su > 0.78 and k > 0.80 else m[GR]


# ---- tinte e texture -----------------------------------------------------------------------------------------------------
def texture():
    rng = np.random.default_rng(1924)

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

    def liscio(nome, a, macchie=0.0, grigio=0.0, scuro=(0.44, 0.42, 0.37)):
        def f(u, v):
            t = np.array(kit.COLORS[nome]) * (1 + morbido(256, 5, 4) * a + morbido(256, 26, 6) * a * 0.8 + morbido(256, 50, 50) * a * 0.6 + rng.uniform(-0.025, 0.025, (256, 256)))[..., None]
            m = np.clip(morbido(256, 70, 60) + 0.5 * morbido(256, 7, 6) - 0.75, 0, 1)[..., None] * macchie
            g = np.clip(morbido(256, 9, 4) + morbido(256, 22, 12) * 0.6 - 0.35, 0, 0.6)[..., None] * grigio
            return (t * (1 - g) + np.array(scuro) * g) * (1 - m)
        return f

    def nomi(u, v):
        """due colonne di righe rotte: nessun nome vero."""
        n = 256
        t = np.array(kit.COLORS[NO]) * (1 + morbido(n, 9, 5) * 0.03 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
        px, py = np.meshgrid(np.arange(n), np.arange(n))
        c, x = px // 51, (px % 51) / 51
        fine = rng.uniform(0.55, 0.92, (52, 6))[np.clip(py // 5, 0, 51), np.clip(c, 0, 5)]
        scritto = (py % 5 > 1) & (x > 0.10) & (x < fine)
        return np.where((scritto & (rng.random((n, n)) < 0.55))[..., None], t * 0.66, t)

    def cotto(u, v):
        n = 256
        px, py = np.meshgrid(np.arange(n), np.arange(n))
        r = py // 16
        x = (px + (r % 2) * 16) % n
        tono = rng.uniform(-0.09, 0.08, (16, 8))[r, x // 32]
        fuga = (py % 16 == 0) | (x % 32 == 0)
        return np.array(kit.COLORS[PA]) * ((1 + tono + morbido(n, 6, 6) * 0.06 + rng.uniform(-.03, .03, (n, n))) * np.where(fuga, 0.82, 1))[..., None]

    def verde(nome, forza):
        return lambda u, v: np.array(kit.COLORS[nome]) * (1 + forza * morbido(256, 9, 9) + forza * morbido(256, 40, 40) + rng.uniform(-.12, .12, (256, 256)))[..., None]

    def bronzo(u, v):
        """bruno scuro, verde spento largo e sfumato, qualche colatura corta."""
        n = 256
        t = np.array(kit.COLORS[BR]) * (1 + 0.16 * morbido(n, 6, 5) + 0.10 * morbido(n, 30, 12) + rng.uniform(-.03, .03, (n, n)))[..., None]
        g = np.clip(morbido(n, 7, 5) + 0.5 * morbido(n, 18, 7) - 0.25, 0, 0.7)[..., None]
        c = np.clip(morbido(n, 60, 7) + morbido(n, 9, 5) * 0.6 - 0.62, 0, 0.6)[..., None]
        return t * (1 - g) * (1 - c) + np.array((0.292, 0.288, 0.228)) * g * (1 - c) + np.array((0.375, 0.362, 0.295)) * c

    fai = lambda nome, f, n=256: dipingi(nome, n, f, "copertino_cad_" + nome.split("_", 1)[1])
    return {CH: fai(CH, liscio(CH, 0.045, 0.25, 0.10)), CE: fai(CE, liscio(CE, 0.05, 0.25, 0.14)), CA: fai(CA, liscio(CA, 0.05, 0.30, 0.15)), MA: fai(MA, liscio(MA, 0.03, 0.05, 0.12)), NO: fai(NO, nomi), BL: fai(BL, liscio(BL, 0.05, 0.30, 0.40)),
            GR: fai(GR, liscio(GR, 0.09, 0.45, 0.30)), GO: fai(GO, liscio(GO, 0.09, 0.40, 0.30)), GG: fai(GG, liscio(GG, 0.10, 0.45, 0.45)), CO: fai(CO, liscio(CO, 0.08, 0.35, 0.3)), PA: fai(PA, cotto),
            TE: fai(TE, liscio(TE, 0.12, 0.4)), SI: fai(SI, verde(SI, 0.22)), "cop_foglie": fai("cop_foglie", verde("cop_foglie", 0.20)), BR: fai(BR, bronzo)}


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    terra(sol)
    base_gruppo(sol)
    pilastro(sol)
    sol(False)
    siepe()
    if not solo_pietra:
        gruppo()
        fante()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not solo_pietra:
        for m in (GO, GG):                                             # le altre due tinte del gruppo: stesso materiale, altra texture
            if m in bpy.data.materials:
                bpy.data.materials.remove(bpy.data.materials[m])
            c = ob.data.materials[ob.data.materials.find(GR)].copy()
            c.name = m
            ob.data.materials.append(c)
        patina(ob, GR)
        patina(ob, BR)
        tinte(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.03
    ob["lod1_fermi"] = ",".join((NO, MA, CE, CH, CA, BL, CO, PA, TE))     # pietra a blocchi: dimezzata si arrotonda
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
