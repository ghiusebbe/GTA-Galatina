"""
Santuario di San Giuseppe da Copertino (1754-1758, su disegno del capomastro Adriano Preite), in via San Giuseppe: la facciata concavo-convessa a due ordini,
con le lesene ioniche messe di sbieco, il portale bianco unito al finestrone, le nicchie, l'edicola in alto, le grandi volute e lo stemma coronato sotto la
palla; dietro la navata ottagonale coi contrafforti, il presbiterio col cupolino bianco, le terrazze e i cortiletti; davanti i due lampioni a tre luci.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/copertino_san_giuseppe.blend --python Modelli/copertino_san_giuseppe.py [-- bozza]
    blender -b Modelli/copertino_san_giuseppe.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto con le macchine ricostruite, le foto aeree della Regione di tre anni, la Carta Tecnica (Tools/sorgenti/copertino_san_giuseppe/).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = asse del portone, positivo a destra di chi guarda, cioè a ovest), d verso la piazza (0 = filo delle ali), z dalla piazza.
La facciata è curva: tutto segue la pianta di WB (sotto) e WA (sopra); `piega()` stende un disegno piano sulla curva.
"""
import math
import os
import sys
from contextlib import contextmanager

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import casarano_annunziata as caa  # noqa: E402
import kit  # noqa: E402
import melpignano_palazzo_marchesale as mpm  # noqa: E402
import scultura  # noqa: E402
from casarano_annunziata import baccellato, foglie_attorno, lato, seg, tra, tutto_sesto  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corigliano_torre_orologio import LAT, lathe_piano, nebbia, prisma_lato  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from lecce_carmine import balla  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from melpignano_palazzo_marchesale import conci, ovulo  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import Filo, anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido, viso, volto  # noqa: E402
from soleto_assunta import faccia  # noqa: E402

ID = "copertino_san_giuseppe"
N, FILE = "cog_", "copertino_sg_"
MU, PI, CO, SC, LI, NI, BI, BS, LE, LP, BU, FE, VL, AZ, LT, CA, CF, TE, CP, GN = (N + n for n in (
    "muro", "pietra", "cornici", "scultura", "licheni", "nicchie", "bianco", "bianco_ombra", "legno", "pannelli", "buio", "ferro", "vetro_lampioni", "azzurro", "lettere",
    "conci_fianchi", "cornici_fianchi", "terrazza", "cupolino", "gradino"))
kit.COLORS.update({
    MU: (0.690, 0.620, 0.505), PI: (0.700, 0.630, 0.515), CO: (0.545, 0.475, 0.360), SC: (0.615, 0.545, 0.425), LI: (0.560, 0.500, 0.385), NI: (0.640, 0.565, 0.440), BI: (0.870, 0.825, 0.725), BS: (0.780, 0.735, 0.635),
    LE: (0.255, 0.145, 0.085), LP: (0.305, 0.175, 0.105), BU: (0.060, 0.058, 0.058), FE: (0.075, 0.080, 0.085), VL: (0.780, 0.800, 0.790), AZ: (0.330, 0.520, 0.680), LT: (0.420, 0.390, 0.340),
    CA: (0.765, 0.695, 0.565), CF: (0.735, 0.670, 0.545), TE: (0.690, 0.660, 0.590), CP: (0.880, 0.870, 0.835), GN: (0.600, 0.570, 0.505)})
kit.TILE.update({MU: 3.6, PI: 2.4, CO: 2.0, SC: 1.4, LI: 1.6, NI: 1.6, BI: 1.6, BS: 1.6, LE: 1.0, LP: 1.0, BU: 1.0, FE: 1.0, VL: 1.0, AZ: 1.0, LT: 1.0, CA: 4.4, CF: 2.0, TE: 3.4, CP: 2.4, GN: 2.6})
caa.NI, caa.CO, caa.SC, caa.PI = NI, CO, SC, PI            # le nicchie a conchiglia della Chiesa Madre di Casarano, coi colori di qui

YF = -3.0                                                  # filo delle ali: il punto del luogo sta tre metri dentro
XE = 9.95                                                  # spigolo della facciata


# ---- piante ----------------------------------------------------------------------------------------------------------------------------------
def intera(pl):
    """pianta intera dalla metà destra, data dal centro (x = 0 compreso) verso fuori."""
    return [(-x, d) for x, d in pl[::-1] if x > 1e-6] + list(pl)


def morbida(pl):
    """la metà destra della parte curva, con un punto in mezzo a ogni coppia."""
    return [(max(0.0, x), d) for x, d in curva(intera(pl), 2) if x > -1e-6]


CB = morbida([(0.0, -1.75), (0.6, -1.725), (1.1, -1.67), (1.7, -1.54), (2.2, -1.35), (2.6, -1.10), (2.97, -0.80)])
CAL = morbida([(0.0, -1.70), (0.6, -1.675), (1.1, -1.62), (1.7, -1.50), (2.2, -1.325), (2.6, -1.09), (2.97, -0.80)])
WB = CB + [(4.20, 0.35), (5.85, 0.35), (5.85, 0.0), (XE, 0.0), (XE, -1.10)]
WA = CAL + [(4.10, 0.255), (5.45, 0.255), (5.45, -1.25)]
KB = len(CB) - 1                                           # il tratto obliquo


def con_lesene(base, ris):
    """mette i risalti delle lesene: ris = {tratto: (centro, mezza larghezza, orlo, sporto dell'orlo, sporto)}. Rende la pianta e quella di ogni lesena."""
    out, sub = [], {}
    for k, p in enumerate(base):
        out.append(p)
        if k in ris:
            q, (c, w, e, o1, o2) = base[k + 1], ris[k]
            ln = math.dist(p, q)
            u = ((q[0] - p[0]) / ln, (q[1] - p[1]) / ln)
            su = lambda t, o: (p[0] + u[0] * t - u[1] * o, p[1] + u[1] * t + u[0] * o)
            t = [(c - w - e, 0), (c - w - e, o1), (c - w, o1), (c - w, o2), (c + w, o2), (c + w, o1), (c + w + e, o1), (c + w + e, 0)]
            out += [su(*v) for v in t]
            sub[k] = [su(c - w - e, -0.06)] + [su(*v) for v in t[1:-1]] + [su(c + w + e, -0.06)]
    return out, sub


LB = {KB: (0.90, 0.44, 0.13, 0.08, 0.19), KB + 1: (0.825, 0.445, 0.14, 0.08, 0.19), KB + 3: (3.32, 0.45, 0.16, 0.08, 0.19)}
LA = {KB: (0.76, 0.33, 0.12, 0.07, 0.15), KB + 1: (0.89, 0.33, 0.11, 0.07, 0.15)}
GB, SB = con_lesene(WB, LB)
GA, SA = con_lesene(WA, LA)
GC, _ = con_lesene(WB, {KB + 3: (3.33, 0.55, 0.05, 0.08, 0.14)})     # la cornice grande risalta solo sulla lesena d'angolo


def a_x(pl, x):
    """profondità della pianta (metà destra) a una certa x, nel tratto curvo."""
    return next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(pl, pl[1:]) if p[0] <= x <= q[0] and q[0] > p[0])


def oltre(pl, x):
    return [(x, a_x(pl, x))] + [p for i, p in enumerate(pl) if p[0] > x + 1e-6 or p[1] > a_x(pl, x) + 0.3]


FILA = Filo(intera(CAL + [(4.60, 0.722)]))                 # la curva di sopra, col tratto obliquo allungato oltre lo spigolo
S45 = FILA.lungo / 2 - math.dist((2.97, -0.80), (4.60, 0.722))      # metri dal centro a dove comincia il tratto obliquo


@contextmanager
def piega(filo, s=1):
    """stende il disegno sulla curva: x diventa metri lungo il filo dal centro, d la distanza dal muro."""
    prima = kit.P
    m = filo.lungo / 2

    def su(t, z, d):
        x, y, a, b = filo.in_(m + s * t)
        return prima(x + a * d, z, y + b * d)
    kit.P = su
    yield
    kit.P = prima


def su_tratto(pl, k, s):
    """il piano di lavoro sul tratto k della metà destra (s = 1) o sinistra."""
    p, q = pl[k], pl[k + 1]
    return faccia(p, q) if s > 0 else faccia((-q[0], q[1]), (-p[0], p[1]))


# ---- sculture --------------------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    q = [("u", (0, 0, 0.045), (0.036, 0.036, 0.034))]
    for k in range(7):
        a = 2 * math.pi * k / 7
        q += [("c", (0.04 * math.cos(a), 0.04 * math.sin(a), 0.03), (0.11 * math.cos(a), 0.11 * math.sin(a), 0.030), 0.018, 0.036)]
    D["rosa"] = scolpisci("cog_rosa", q, 0.0095, 420, 1)
    # stemma: scudo gonfio nel cartoccio di riccioli, con la croce e le due braccia
    q = [("u", (0, 0.0, 0.03), (0.36, 0.45, 0.13)), ("c", (0, -0.24, 0.155), (0, 0.27, 0.165), 0.030, 0.030), ("c", (-0.13, 0.13, 0.165), (0.13, 0.13, 0.165), 0.028, 0.028)]
    q += [("c", (l * 0.23, -0.24, 0.11), (-l * 0.13, 0.05, 0.17), 0.050, 0.038) for l in LAT]
    n = 22
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        q.append(("c", (0.42 * math.cos(a), 0.51 * math.sin(a), 0.06), (0.42 * math.cos(b), 0.51 * math.sin(b), 0.06), 0.052, 0.052))
    for l in LAT:                                          # riccioli tutto attorno: in alto si aprono, di lato e in basso si arrotolano
        for x, z, r, g in ((0.46, 0.44, 0.115, 0.4), (0.565, 0.06, 0.110, -0.6), (0.47, -0.36, 0.120, -1.4)):
            for k in range(7):
                a, b = g + 0.75 * k, g + 0.75 * (k + 1)
                p = lambda t, i: (l * (x + r * (1 - 0.09 * i) * math.cos(t)), z + r * (1 - 0.09 * i) * math.sin(t), 0.05 + 0.012 * i)
                q.append(("c", p(a, k), p(b, k + 1), 0.036, 0.034))
        q += [("c", (l * 0.30, 0.50, 0.05), (l * 0.52, 0.56, 0.04), 0.060, 0.030), ("c", (l * 0.10, -0.55, 0.06), (l * 0.26, -0.66, 0.03), 0.060, 0.028), ("c", (l * 0.50, -0.10, 0.03), (l * 0.63, -0.24, 0.02), 0.055, 0.025)]
    q += [("u", (0, -0.58, 0.07), (0.10, 0.10, 0.08)), ("c", (0, -0.62, 0.05), (0, -0.76, 0.03), 0.045, 0.018), ("u", (0, 0.55, 0.06), (0.20, 0.08, 0.08))]
    D["stemma"] = scolpisci("cog_stemma", q, 0.0150, 5200, 1)
    # corona: cerchio, punte a fiore e archetti che si chiudono in cima
    q = [("c", (0.30 * math.cos(a), 0.0, 0.17 * math.sin(a)), (0.30 * math.cos(b), 0.0, 0.17 * math.sin(b)), 0.045, 0.045) for a, b in ((math.pi * k / 9, math.pi * (k + 1) / 9) for k in range(9))]
    for k in range(5):
        a = math.pi * (k + 0.5) / 5
        q += [("c", (0.32 * math.cos(a), 0.04, 0.18 * math.sin(a)), (0.37 * math.cos(a), 0.20, 0.21 * math.sin(a)), 0.030, 0.050), ("u", (0.375 * math.cos(a), 0.25, 0.21 * math.sin(a)), (0.055, 0.055, 0.050)),
              ("c", (0.36 * math.cos(a), 0.24, 0.20 * math.sin(a)), (0.06 * math.cos(a), 0.39, 0.06 * math.sin(a)), 0.030, 0.028)]
    q += [("u", (0, 0.12, 0.03), (0.27, 0.20, 0.13)), ("u", (0, 0.45, 0.04), (0.060, 0.065, 0.055))]
    D["corona"] = scolpisci("cog_corona", q, 0.0140, 1500, 1)
    # mascheroncino e conchiglia dei capitelli di sopra
    D["conchiglia"] = scolpisci("cog_conchiglia", [("c", (0, -0.05, 0.015), (0.15 * math.cos(a), -0.05 + 0.18 * math.sin(a), 0.030), 0.020, 0.034) for a in (math.pi * (k + 0.5) / 7 for k in range(7))] + [("u", (0, -0.055, 0.04), (0.050, 0.040, 0.035))], 0.0095, 520, 1)
    # ornato della mensola dell'edicola: due riccioli e una testina
    q = viso(0, 0.02, 0.06, 0.10)
    for l in LAT:
        q += [("c", (l * 0.10, 0.02, 0.03), (l * 0.30, 0.10, 0.03), 0.050, 0.045), ("c", (l * 0.30, 0.10, 0.03), (l * 0.44, 0.03, 0.03), 0.045, 0.050), ("c", (l * 0.44, 0.03, 0.03), (l * 0.36, -0.07, 0.04), 0.045, 0.035), ("c", (l * 0.08, -0.08, 0.03), (l * 0.24, -0.15, 0.02), 0.050, 0.030)]
    q += [("c", (0, -0.10, 0.03), (0, -0.24, 0.02), 0.060, 0.025)]
    D["cartoccio"] = scolpisci("cog_cartoccio", q, 0.0120, 1100, 1)
    # uncino: la fogliolina rampante arricciata sui bordi delle volute
    q = [("c", (-0.05, -0.05, 0.0), (0.0, 0.11, 0.0), 0.060, 0.062), ("c", (0.0, 0.11, 0.0), (0.07, 0.22, 0.0), 0.062, 0.058), ("c", (0.07, 0.22, 0.0), (0.16, 0.235, 0.0), 0.058, 0.055), ("c", (0.16, 0.235, 0.0), (0.195, 0.155, 0.0), 0.055, 0.045),
         ("c", (0.0, 0.10, 0.0), (-0.09, 0.19, 0.0), 0.050, 0.030), ("c", (0.03, 0.04, 0.0), (0.14, 0.05, 0.0), 0.045, 0.030), ("u", (0.02, 0.10, 0.0), (0.075, 0.10, 0.095))]
    D["uncino"] = scolpisci("cog_uncino", q, 0.0120, 420, 1)
    return D


# ---- capitelli -------------------------------------------------------------------------------------------------------------------------------
def capitello_basso(D, c, w, d=0.19):
    """ionico composito: due giri di foglie, ovuli, le due chiocciole grosse legate da un festoncino, abaco. c = centro sulla faccia, d = sporto della lesena."""
    pl = [(c - w, -0.05), (c - w, d), (c + w, d), (c + w, -0.05)]
    corsa(PI, pl, [(0.0, 8.42), (0.010, 8.70), (0.035, 9.00), (0.055, 9.20), (0.0, 9.44)], -0.04)
    for x, k, h in ((-0.29, 0.255, 0.33), (0.0, 0.265, 0.36), (0.29, 0.255, 0.33)):
        posa(SC, D["foglia"], c + x, 8.43, d + 0.005, k, 1, kz=h)
    for x in (-0.15, 0.15):
        posa(SC, D["foglia"], c + x, 8.45, d - 0.01, 0.235, 1, kz=0.60)
    for e in LAT:
        nastro(SC, curva([(c + e * 0.24, 8.74), (c + e * 0.30, 8.93), (c + e * 0.40, 9.03)], 3), 0.055, d - 0.02, d + 0.09)
        chiocciola(SC, c + e * 0.445, 9.255, 0.185, d - 0.10, d + 0.170, e, 2.0, 0.27)
        lathe_piano(SC, c + e * 0.445, 9.255, 0.115, d - 0.10, d + 0.120, 12)
        balla(SC, c + e * 0.445, 9.255, d + 0.150, 0.038, 7)
        for k in range(4):                                 # catenella di frutti appesa alla chiocciola
            balla(SC, c + e * (0.43 - 0.012 * k), 9.02 - 0.085 * k, d + 0.05 - 0.008 * k, 0.045 - 0.006 * k, 6)
    f = ovulo(SC, 9.17, 9.32, d + 0.02, d + 0.13, 0.86)
    for k in range(4):
        f(c - 0.225 + 0.15 * k, 0.15)
    nastro(SC, curva([(c - 0.40, 9.40), (c - 0.18, 9.355), (c + 0.18, 9.355), (c + 0.40, 9.40)], 3), 0.060, d - 0.02, d + 0.135)
    posa(SC, D["rosa"], c, 9.44, d + 0.11, 0.80)
    corsa(CO, pl, [(0.0, 9.41), (0.09, 9.43), (0.09, 9.475), (0.125, 9.50), (0.125, 9.555), (0.0, 9.57)], -0.04)
    lontana(SC, rett(c - w - 0.12, c + w + 0.12, 9.05, 9.44), d, d + 0.12)
    lontana(SC, [(c - w, 8.45), (c + w, 8.45), (c + w + 0.08, 9.05), (c - w - 0.08, 9.05)], d - 0.02, d + 0.06)


def capitello_alto(D, c, w, d=0.15):
    """capitello di fantasia del secondo ordine: conchiglia e panno appeso a tre pieghe, coi capi che ricadono."""
    pl = [(c - w, -0.05), (c - w, d), (c + w, d), (c + w, -0.05)]
    corsa(CO, pl, [(0.0, 15.88), (0.035, 15.90), (0.045, 15.94), (0.0, 15.965)], -0.04)
    corsa(CO, pl, [(0.0, 16.52), (0.06, 16.55), (0.06, 16.60), (0.095, 16.63), (0.095, 16.69), (0.0, 16.70)], -0.04)
    for k, (a, g, r) in enumerate(((0.36, 0.52, 0.085), (0.30, 0.40, 0.075), (0.23, 0.29, 0.065), (0.16, 0.18, 0.055))):
        nastro(SC, curva([(c - a, 16.50), (c - a * 0.72, 16.50 - g * 0.62), (c, 16.50 - g), (c + a * 0.72, 16.50 - g * 0.62), (c + a, 16.50)], 4), r, d - 0.02, d + 0.055 + 0.022 * k)
    for e in LAT:
        chiocciola(SC, c + e * (w + 0.045), 16.465, 0.095, d - 0.10, d + 0.135, e, 1.4, 0.38)
        lathe_piano(SC, c + e * (w + 0.045), 16.465, 0.055, d - 0.10, d + 0.11, 8)
        nastro(SC, curva([(c + e * (w + 0.05), 16.40), (c + e * (w + 0.075), 16.22), (c + e * (w + 0.02), 16.06)], 3), [0.095, 0.10, 0.10, 0.095, 0.085, 0.07, 0.045], d - 0.08, d + 0.075)
    posa(SC, D["conchiglia"], c, 16.44, d + 0.10, 0.95)
    posa(SC, D["foglia"], c, 16.10, d + 0.03, 0.22, 1, kz=0.20, giro=math.pi)
    lontana(SC, [(c - w - 0.1, 16.52), (c - w - 0.06, 16.10), (c - 0.15, 15.98), (c + 0.15, 15.98), (c + w + 0.06, 16.10), (c + w + 0.1, 16.52)], d - 0.02, d + 0.09)


# ---- primo ordine ----------------------------------------------------------------------------------------------------------------------------
def primo_ordine(D):
    for s in LAT:                                          # muro: dal portale alla nicchia, attorno alla nicchia, lo spigolo; poi il pezzo sopra il portale
        lastra(MU, lato(s, [(1.25, -2.75)] + [p for p in oltre(WB, 1.25) if p[0] < 6.5] + [(6.52, 0.0), (6.52, -1.10), (4.9, -1.10), (3.2, -2.75)]), -0.3, 10.60)
        box(MU, *tra(s, 7.63, XE), -0.3, 10.60, -1.10, 0.0)
        for z0, z1, d in ((-0.3, 3.02, 0.0), (5.70, 10.60, 0.0), (2.9, 5.8, -0.55)):
            box(MU, *tra(s, 6.50, 7.65), z0, z1, -1.10, d)
        for g in SB.values():
            corsa(PI, lato(s, g), [(0.0, 1.0), (0.0, 8.40)], -0.02)
        g = oltre(GB, 1.90)
        corsa(PI, lato(s, g), [(0.12, -0.3), (0.12, 0.88), (0.145, 0.90), (0.155, 0.97), (0.120, 1.05), (0.080, 1.13), (0.070, 1.20), (0.030, 1.24), (0.0, 1.28)], -0.10)
        g = oltre(GB, 1.62)
        corsa(CO, lato(s, g), [(0.0, 8.30), (0.030, 8.315), (0.045, 8.35), (0.030, 8.385), (0.0, 8.40)], -0.06)
        # riquadri appena segnati nell'intonaco, con gli angoli rientranti
        corsa(CO, lato(s, [(x, a_x(CB, x)) for x in (1.86, 2.2, 2.55)]), [(0.0, 8.03), (0.025, 8.04), (0.025, 8.085), (0.0, 8.095)], -0.04)
        for x0, x1, z in ((6.34, 7.90, 8.20), (6.14, 6.36, 8.06), (7.88, 8.10, 8.06)):
            box(CO, *tra(s, x0, x1), z - 0.045, z, -0.02, 0.025)
        for x in (6.36, 7.88):
            box(CO, *tra(s, x - 0.022, x + 0.022), 8.02, 8.20, -0.02, 0.025)
        for k, w in ((KB, 0.44), (KB + 1, 0.445), (KB + 3, 0.45)):
            with su_tratto(WB, k, s) as h:
                capitello_basso(D, s * (LB[k][0] - h), w)
    c = [(x, d) for x, d in intera(CB) if abs(x) < 1.25]
    e = a_x(CB, 1.25)
    lastra(MU, [(-1.25, -2.75), (-1.25, e)] + c + [(1.25, e), (1.25, -2.75)], 8.95, 10.60)
    # trabeazione: architrave a tre fasce, fregio, letto della cornice sui risalti; la corona segue la curva
    g = intera(GB)
    corsa(CO, g, [(0.0, 9.54), (0.022, 9.55), (0.022, 9.69), (0.045, 9.70), (0.045, 9.86), (0.070, 9.87), (0.075, 9.92), (0.105, 9.97), (0.110, 10.02), (0.0, 10.05)], -0.10)
    corsa(PI, g, [(0.0, 10.03), (0.0, 10.50)], -0.10)
    corsa(CO, g, [(0.0, 10.46), (0.030, 10.47), (0.035, 10.53), (0.075, 10.60), (0.090, 10.66), (0.090, 10.74), (0.110, 10.76), (0.170, 10.85), (0.185, 10.92), (0.0, 10.94)], -0.10)
    gc = intera(GC)
    corsa(CO, gc, [(0.0, 10.86), (0.300, 10.88), (0.330, 10.98), (0.345, 11.02), (0.590, 11.03), (0.590, 11.165), (0.605, 11.18), (0.625, 11.24), (0.665, 11.31), (0.700, 11.345), (0.705, 11.395), (0.0, 11.42)], -0.10)
    corsa(LI, gc, [(0.690, 11.385), (0.695, 11.408), (0.35, 11.47), (0.02, 11.60)], -0.30)


# ---- nicchie delle ali -----------------------------------------------------------------------------------------------------------------------
def nicchie_ali(D):
    for s in LAT:
        c = s * 7.075
        prima = volto(c, 0.0, 0.0)
        r, z0, zi = 0.515, 3.06, 5.13
        solido(PI, rett(-0.985, 0.985, z0 - 0.06, 5.86), [(tutto_sesto(0.0, r, z0, zi, 18), None)], -0.05, 0.075)
        for e in LAT:
            for a, b, d in ((0.63, 0.955, 0.125), (0.70, 0.885, 0.165)):
                box(PI, *tra(e, a, b), z0, 5.56, 0.0, d)
            g = lato(e, [(0.60, 0.07), (0.60, 0.125), (0.69, 0.165), (0.895, 0.165), (0.955, 0.125), (0.985, 0.0)])
            corsa(CO, g, [(0.0, 5.46), (0.018, 5.47), (0.018, 5.50), (0.0, 5.515), (0.010, 5.60), (0.045, 5.68), (0.045, 5.735), (0.0, 5.74)], -0.05)
            corsa(CO, g, [(0.035, z0 - 0.01), (0.035, z0 + 0.10), (0.015, z0 + 0.14), (0.0, z0 + 0.16)], -0.05)
        anello(CO, tutto_sesto(0.0, r, z0, zi, 18), tutto_sesto(0.0, r + 0.085, z0, zi, 18), [(0, 0.0), (0, 0.105), (0.6, 0.115), (1, 0.095), (1, 0.0)])
        caa.nicchia(0.0, r, z0, zi, 0.42)
        lontana(NI, tutto_sesto(0.0, r + 0.03, z0 - 0.03, zi, 6), -0.22, -0.15, False)
        # trabeazione e frontone curvo
        g = [(-0.985, 0.0), (-0.985, 0.13), (0.985, 0.13), (0.985, 0.0)]
        corsa(CO, g, [(0.0, 5.72), (0.015, 5.73), (0.015, 5.85), (0.035, 5.86), (0.035, 5.90), (0.0, 5.92)], -0.10)
        box(PI, -0.985, 0.985, 5.85, 6.14, 0.0, 0.13)
        corsa(CO, g, [(0.0, 6.09), (0.030, 6.10), (0.050, 6.15), (0.110, 6.17), (0.115, 6.215), (0.135, 6.25), (0.0, 6.26)], -0.10)
        arco = [(-1.10 + 2.20 * k / 16, 6.25 + 0.50 * math.sin(math.pi * k / 16) ** 0.92) for k in range(17)]
        prisma(PI, arco, -0.02, 0.10)
        sagoma(CO, arco, [(-0.075, 0.10), (-0.055, 0.165), (-0.01, 0.175), (0.0, 0.225), (0.045, 0.250), (0.085, 0.265), (0.095, 0.0)], 0.0, -0.02)
        sagoma(LI, arco, [(0.075, 0.24), (0.10, 0.255), (0.115, 0.0)], 0.0, -0.02)
        # davanzale spezzato, fascia, mensola a tronco di piramide coi riccioli e la goccia
        for e in LAT:
            g = lato(e, [(0.44, 0.0), (0.44, 0.17), (1.00, 0.17), (1.00, 0.0)])
            corsa(CO, g, [(0.0, 2.83), (0.03, 2.84), (0.045, 2.89), (0.075, 2.92), (0.08, 2.985), (0.0, 3.0)], -0.10)
        box(PI, -0.95, 0.95, 2.62, 3.02, -0.02, 0.10)
        sagoma(CO, curva([(-0.50, 2.90), (-0.25, 2.80), (0.0, 2.77), (0.25, 2.80), (0.50, 2.90)], 3), [(-0.03, 0.10), (-0.02, 0.18), (0.05, 0.21), (0.055, 0.0)], 0.0, -0.02)
        corsa(CO, [(-0.98, 0.0), (-0.98, 0.15), (0.98, 0.15), (0.98, 0.0)], [(-0.04, 2.48), (0.0, 2.50), (0.02, 2.55), (0.07, 2.58), (0.08, 2.635), (0.0, 2.65)], -0.10)
        prisma(PI, [(-0.90, 2.50), (-0.62, 2.23), (-0.50, 2.17), (0.50, 2.17), (0.62, 2.23), (0.90, 2.50)], -0.02, 0.12)
        for e in LAT:
            chiocciola(SC, e * 0.74, 2.33, 0.085, 0.0, 0.185, -e, 1.4, 0.40)
            nastro(SC, curva([(e * 0.90, 2.49), (e * 0.86, 2.36), (e * 0.75, 2.24), (e * 0.55, 2.19)], 3), 0.05, 0.0, 0.165)
        corsa(CO, [(-0.46, 0.0), (-0.46, 0.09), (0.46, 0.09), (0.46, 0.0)], [(-0.02, 2.09), (0.0, 2.10), (0.03, 2.14), (0.035, 2.185), (0.0, 2.19)], -0.08)
        f = ovulo(SC, 1.98, 2.10, 0.0, 0.10, 0.92)
        for k in range(5):
            f(-0.34 + 0.17 * k, 0.17)
        kit.frame[:] = prima


# ---- portale e finestrone --------------------------------------------------------------------------------------------------------------------
PF = -1.40                                                 # faccia della mostra bianca
FIANCO = [(1.98, 5.22), (1.80, 5.29), (1.62, 5.42), (1.46, 5.60), (1.33, 5.83), (1.24, 6.17)]


def portone():
    f = -1.80
    box(LE, -1.21, 1.21, 0.20, 4.62, -2.02, f)
    def riquadro(x0, x1, z0, z1):
        for e, o in ((0.0, 0.045), (0.12, 0.030)):
            a, b = rett(x0 + e, x1 - e, z0 + e, z1 - e), 0.055
            if x1 - x0 - 2 * e < 0.2 or z1 - z0 - 2 * e < 0.2:
                continue
            anello(LP, rett(x0 + e + b, x1 - e - b, z0 + e + b, z1 - e - b), a, [(0, f - 0.01), (0, f + o * 0.6), (0.5, f + o), (1, f + o * 0.7), (1, f - 0.01)])
        q = rett(x0 + 0.20, x1 - 0.20, z0 + 0.20, z1 - 0.20)
        if x1 - x0 > 0.55 and z1 - z0 > 0.55:
            prisma(LP, q, f - 0.01, f + 0.035)
    for s in LAT:
        riquadro(*tra(s, 0.10, 1.08), 3.86, 4.50)
        for z0, z1 in ((0.45, 1.25), (1.37, 2.48), (2.60, 3.58)):
            riquadro(*tra(s, 0.10, 1.08), z0, z1)
        box(LP, *tra(s, 0.008, 0.055), 0.33, 3.68, f - 0.01, f + 0.055)
        lathe_piano(FE, s * 0.17, 1.95, 0.030, f, f + 0.075, 8)
    box(LP, -1.19, 1.19, 3.66, 3.78, f - 0.01, f + 0.070)
    box(BU, -0.008, 0.008, 0.33, 3.66, f - 0.01, f + 0.004)
    lontana(LP, rett(-1.15, 1.15, 0.35, 4.55), f - 0.05, f + 0.02, False)


def portale(D):
    specchiato = lambda pl: [(-x, z) for x, z in pl[::-1]]
    bordo = [(-1.82, 0.10), (1.82, 0.10), (1.82, 3.56), (1.98, 3.56)] + FIANCO + [(1.20, 6.17), (1.20, 5.69)] + specchiato(FIANCO + [(1.20, 6.17), (1.20, 5.69)]) + [(-1.98, 3.56), (-1.82, 3.56)]
    solido(BI, bordo, [(rett(-1.19, 1.19, 0.30, 4.60), -1.98)], -2.02, PF)
    portone()
    # fasce della mostra, orecchie, gocce
    for a, b, d in ((0.0, 0.055, 0.03), (0.055, 0.075, 0.0), (0.075, 0.23, 0.045), (0.23, 0.36, 0.075), (0.36, 0.435, 0.115)):
        if d:
            for s in LAT:
                box(BI, *tra(s, 1.19 + a, 1.19 + b), 0.30, 4.60 + min(b, 0.30), PF - 0.02, PF + d)
            if a < 0.3:
                box(BI, -1.19 - a, 1.19 + a, 4.60 + a, 4.60 + min(b, 0.30), PF - 0.02, PF + d)
    for s in LAT:
        box(BI, *tra(s, 1.625, 1.98), 3.58, 4.90, PF - 0.02, PF + 0.060)
        box(BI, *tra(s, 1.90, 2.075), 3.56, 4.06, PF - 0.12, PF + 0.075)
        box(BS, *tra(s, 1.88, 2.09), 4.02, 4.075, PF - 0.12, PF + 0.095)
        box(BI, *tra(s, 1.62, 1.88), 0.10, 0.62, PF - 0.02, PF + 0.13)
        for k in range(3):
            lathe_piano(BI, s * 1.80, 3.50 - 0.075 * k, 0.036 - 0.004 * k, PF - 0.02, PF + 0.05, 8)
    corsa(BI, [(-1.98, -1.55), (-1.98, PF), (1.98, PF), (1.98, -1.55)], [(0.0, 4.84), (0.05, 4.85), (0.07, 4.89), (0.075, 4.925), (0.0, 4.935)], -0.10)
    # lastra con la dedica fra due riccioli
    q = [(-1.10, 5.50), (-1.09, 5.24), (-1.16, 5.04), (-1.28, 4.93), (1.28, 4.93), (1.16, 5.04), (1.09, 5.24), (1.10, 5.50)]
    prisma(BI, q, PF - 0.02, PF + 0.035)
    for z, t, w in ((5.365, "DIVO IOSEPHO", 0.40), (5.225, "CIVI CVPERTINENSI", 0.56), (5.085, "DICATVM", 0.27)):
        kit.inscription(t, -w, w, z, 0.105, PF + 0.038, LT, 2)
    corsa(BI, [(-1.12, -1.55), (-1.12, PF + 0.05), (1.12, PF + 0.05), (1.12, -1.55)], [(0.0, 5.50), (0.03, 5.51), (0.05, 5.56), (0.10, 5.585), (0.105, 5.645), (0.0, 5.66)], -0.10)
    box(BI, -1.12, 1.12, 5.64, 5.72, -1.98, PF + 0.06)
    for s in LAT:
        S = lambda pl: [(s * x, z) for x, z in pl]
        c = curva(FIANCO, 3)
        for o, w, d in ((0.045, 0.085, 0.115), (0.155, 0.075, 0.075), (0.255, 0.080, 0.095), (0.36, 0.06, 0.055)):
            nastro(BI, S([(x - o * 0.72, z - o * 0.70) for x, z in c if x - o * 0.72 > 1.10 or z > 5.7]), w, PF - 0.04, PF + d)
        nastro(BI, curva(S([(1.52, 5.50), (1.70, 5.42), (1.88, 5.44), (1.97, 5.56), (1.95, 5.69)]), 3), 0.055, PF - 0.10, PF + 0.13)
        chiocciola(BI, s * 1.845, 5.645, 0.130, PF - 0.12, PF + 0.13, s, 1.7, 0.36)
        chiocciola(BI, s * 1.205, 5.005, 0.090, PF - 0.02, PF + 0.115, -s, 1.4, 0.40)
        nastro(BI, curva(S([(1.105, 5.50), (1.10, 5.28), (1.15, 5.12), (1.26, 5.05)]), 3), 0.055, PF - 0.02, PF + 0.10)
    # finestrone: mostra a fasce col colmo ribassato, cimasa che si allarga sui cappelli
    n = 12
    dentro, fuori = seg(0.87, 5.70, 8.50, 8.71, n), seg(1.21, 5.70, 8.90, 9.33, n)
    anello(BI, dentro, fuori, [(0, -1.96), (0, PF - 0.02), (0.10, PF + 0.02), (0.40, PF + 0.02), (0.45, PF + 0.055), (0.74, PF + 0.07), (0.80, PF + 0.125), (1, PF + 0.125), (1, -1.96)])
    arco = fuori[2:][::-1]
    sagoma(BI, [(x * 1.02, z) for x, z in arco], [(-0.035, 0.12), (0.0, 0.17), (0.045, 0.19), (0.055, 0.245), (0.105, 0.265), (0.115, 0.0)], PF, -0.40)
    sagoma(BS, [(x * 1.02, z) for x, z in arco], [(0.10, 0.250), (0.125, 0.258), (0.135, 0.0)], PF, -0.40)
    for s in LAT:
        S = lambda *pl: [(s * x, z) for x, z in pl]
        g = lato(s, [(1.17, PF + 0.02), (1.66, PF + 0.02), (1.66, -1.75)])
        corsa(BI, g, [(0.0, 8.79), (0.03, 8.80), (0.045, 8.85), (0.09, 8.885), (0.095, 8.955), (0.0, 8.965)], -0.12)
        corsa(BS, g, [(0.08, 8.950), (0.09, 8.972), (0.0, 8.985)], -0.12)
        prisma(BI, S((1.19, 6.17), (1.58, 6.17), (1.50, 6.34), (1.40, 6.62), (1.385, 6.95), (1.44, 7.25), (1.55, 7.50), (1.61, 7.75), (1.56, 8.02), (1.60, 8.35), (1.64, 8.82), (1.19, 8.82)), -1.90, PF - 0.02)
        nastro(BI, curva(S((1.62, 6.24), (1.51, 6.36), (1.42, 6.60), (1.40, 6.95), (1.45, 7.25), (1.55, 7.48), (1.60, 7.70), (1.56, 7.90), (1.43, 7.97)), 3), [0.075] * 10 + [0.09] * 15, PF - 0.25, PF + 0.10)
        nastro(BI, curva(S((1.30, 6.24), (1.28, 6.55), (1.27, 6.95), (1.30, 7.22), (1.36, 7.42)), 3), 0.055, PF - 0.10, PF + 0.055)
        chiocciola(BI, s * 1.395, 7.735, 0.205, PF - 0.15, PF + 0.135, s, 2.2, 0.27)
        lathe_piano(BI, s * 1.395, 7.735, 0.12, PF - 0.15, PF + 0.075, 12)
        for k in range(5):
            balla(BI, s * (1.285 - 0.004 * k), 7.44 - 0.085 * k, PF + 0.05, 0.042 - 0.005 * k, 6)
        for x, z, k, kz, g_ in ((1.40, 7.92, 0.330, 0.40, 0.12), (1.47, 8.16, 0.300, 0.42, -0.10), (1.33, 8.24, 0.220, 0.42, 0.10)):
            posa(BI, D["foglia"], s * x, z, PF - 0.03, k, 1, kz=kz, giro=-s * g_)
        posa(BI, D["rosa"], s * 1.44, 8.62, PF - 0.01, 1.05)
        corsa(BI, lato(s, [(1.19, PF - 0.02), (1.58, PF - 0.02), (1.58, -1.75)]), [(0.0, 6.13), (0.03, 6.14), (0.05, 6.18), (0.055, 6.235), (0.0, 6.245)], -0.12)
        lontana(BI, S((1.19, 6.17), (1.60, 6.17), (1.40, 6.70), (1.62, 7.70), (1.62, 8.80), (1.19, 8.80)), -1.90, PF + 0.04)
        lontana(BI, S((1.12, 4.95), (1.98, 5.22), (1.62, 5.42), (1.33, 5.83), (1.24, 6.17), (1.12, 6.17)), PF - 0.02, PF + 0.05)
    # vetrata scura coi ferri
    box(BU, -0.95, 0.95, 5.66, 8.80, -1.99, -1.90)
    for z in (6.22, 6.78, 7.34, 7.90):
        tube(FE, (-0.87, z, -1.88), (0.87, z, -1.88), 0.014, seg=4)
    a = seg(0.72, 5.72, 8.36, 8.55, 8)[1:] + [(-0.72, 5.72)]
    for p, q in zip(a, a[1:]):
        tube(FE, (*p, -1.88), (*q, -1.88), 0.016, seg=4)
    # tondo con la croce sopra il mare, sulla trabeazione
    lathe_piano(BI, 0.0, 10.395, 0.335, -1.76, -1.545, 24)
    lathe_piano(AZ, 0.0, 10.395, 0.295, -1.56, -1.530, 24)
    box(BI, -0.024, 0.024, 10.33, 10.62, -1.54, -1.512)
    box(BI, -0.100, 0.100, 10.49, 10.535, -1.54, -1.512)
    for k, z in enumerate((10.30, 10.22, 10.15)):
        nastro(BI, [(-0.24 + 0.03 * k + (0.48 - 0.06 * k) * i / 8, z + 0.022 * math.sin(math.pi * i / 2 + k)) for i in range(9)], 0.030, -1.54, -1.518)
    # soglia e gradino
    box(GN, -1.95, 1.95, -0.3, 0.155, -1.9, -0.98)
    box(GN, -1.50, 1.50, 0.10, 0.31, -1.9, -1.16)


# ---- secondo ordine --------------------------------------------------------------------------------------------------------------------------
def secondo_ordine(D):
    for s in LAT:
        lastra(MU, lato(s, [(0.60, -2.45)] + oltre(WA, 0.60)[:-1] + [(5.45, -1.25), (4.7, -1.25), (3.1, -2.45)]), 11.35, 17.72)
        for k, g in SA.items():
            corsa(PI, lato(s, g), [(0.0, 11.9), (0.0, 15.90)], -0.02)
            corsa(PI, lato(s, g), [(0.055, 11.80), (0.055, 12.04), (0.075, 12.06), (0.080, 12.11), (0.045, 12.15), (0.030, 12.19), (0.0, 12.22)], -0.06)
            with su_tratto(WA, k, s) as h:
                capitello_alto(D, s * (LA[k][0] - h), 0.33)
        corsa(CO, lato(s, oltre(GA, 1.05)), [(0.0, 15.835), (0.025, 15.85), (0.035, 15.88), (0.025, 15.91), (0.0, 15.925)], -0.06)
    c = [(x, d) for x, d in intera(CAL) if abs(x) < 0.60]
    e = a_x(CAL, 0.60)
    for z0, z1 in ((11.35, 12.78), (15.58, 17.72)):
        lastra(MU, [(-0.60, -2.45), (-0.60, e)] + c + [(0.60, e), (0.60, -2.45)], z0, z1)
    box(MU, -0.7, 0.7, 12.7, 15.7, -2.45, -2.15)
    g = intera(GA)
    corsa(PI, g, [(0.09, 11.35), (0.09, 11.72), (0.07, 11.76), (0.03, 11.80), (0.0, 11.84)], -0.08)
    corsa(CO, g, [(0.0, 16.66), (0.020, 16.67), (0.020, 16.79), (0.040, 16.80), (0.040, 16.92), (0.065, 16.94), (0.085, 16.99), (0.090, 17.03), (0.0, 17.05)], -0.08)
    corsa(PI, g, [(0.0, 17.03), (0.0, 17.14)], -0.08)
    corsa(CO, g, [(0.0, 17.10), (0.030, 17.11), (0.060, 17.18), (0.075, 17.23), (0.0, 17.25)], -0.08)
    w = intera(WA)
    corsa(CO, w, [(0.0, 17.19), (0.250, 17.21), (0.275, 17.28), (0.290, 17.315), (0.450, 17.325), (0.450, 17.440), (0.465, 17.455), (0.480, 17.51), (0.520, 17.585), (0.550, 17.625), (0.555, 17.700), (0.0, 17.72)], -0.08)
    corsa(LI, w, [(0.540, 17.690), (0.546, 17.715), (0.25, 17.765), (-0.05, 17.82)], -0.30)
    edicola(D)


def edicola(D):
    """la nicchia vuota col timpano, fra due pilastrini scolpiti."""
    d0 = -1.60
    prima = volto(0.0, d0, 0.0)
    r, z0, zi = 0.50, 12.80, 14.93
    solido(PI, rett(-1.02, 1.02, 12.60, 15.64), [(tutto_sesto(0.0, r, z0, zi, 18), None)], -0.20, 0.055)
    caa.nicchia(0.0, r, z0, zi, 0.46)
    lontana(NI, tutto_sesto(0.0, r + 0.03, z0 - 0.03, zi, 6), -0.22, -0.15, False)
    anello(CO, tutto_sesto(0.0, r, z0, zi, 18), tutto_sesto(0.0, r + 0.07, z0, zi, 18), [(0, 0.0), (0, 0.075), (0.6, 0.090), (1, 0.075), (1, 0.0)])
    for s in LAT:
        c = s * 0.80
        box(PI, c - 0.19, c + 0.19, 12.70, 13.20, 0.0, 0.24)
        g = [(c - 0.19, 0.0), (c - 0.19, 0.24), (c + 0.19, 0.24), (c + 0.19, 0.0)]
        corsa(CO, g, [(0.0, 13.12), (0.02, 13.13), (0.04, 13.17), (0.045, 13.21), (0.0, 13.22)], -0.10)
        corsa(CO, g, [(0.03, 12.70), (0.03, 12.80), (0.0, 12.83)], -0.10)
        box(PI, c - 0.155, c + 0.155, 13.18, 15.62, 0.0, 0.10)
        lathe(PI, c, 0.125, 13.20, [(0.0, 0.135), (0.05, 0.140), (0.08, 0.115), (0.11, 0.125), (0.14, 0.105)], seg=12)
        baccellato(PI, c, 0.125, [(13.32, 0.100, 0.10), (13.95, 0.112, 0.14), (14.02, 0.100, 0.10)], 9)
        lathe(SC, c, 0.125, 14.00, [(0.0, 0.118), (0.03, 0.125), (0.06, 0.110), (0.09, 0.105), (0.60, 0.100), (1.22, 0.090)], seg=12)
        for k, z in enumerate((14.12, 14.42, 14.72)):       # mazzetti legati al fusto
            for e in (-0.6, 0.6):
                posa(SC, D["foglia"], c + e * 0.09, z, 0.195, 0.130, 1, kz=0.20, giro=-e * 0.5)
            posa(SC, D["rosa"], c, z + 0.05, 0.215, 0.50)
        for e in (-0.075, 0.0, 0.075):
            posa(SC, D["foglia"], c + e, 15.20, 0.195 if e else 0.215, 0.115, 1, kz=0.22)
        for e in LAT:
            chiocciola(SC, c + e * 0.125, 15.47, 0.060, 0.02, 0.25, e, 1.4, 0.40)
        corsa(CO, [(c - 0.16, 0.0), (c - 0.16, 0.225), (c + 0.16, 0.225), (c + 0.16, 0.0)], [(0.0, 15.52), (0.02, 15.53), (0.03, 15.60), (0.0, 15.61)], -0.10)
        # mensola di fianco, con la foglia che pende
        S = lambda *p: [(s * x, z) for x, z in p]
        nastro(SC, curva(S((1.00, 14.35), (1.10, 14.18), (1.14, 13.90), (1.12, 13.62), (1.03, 13.45)), 4), [0.05 + 0.055 * math.sin(math.pi * k / 16) for k in range(17)], -0.05, 0.13)
        chiocciola(SC, s * 1.075, 13.42, 0.085, -0.05, 0.16, s, 1.4, 0.40)
        nastro(SC, curva(S((1.00, 15.30), (1.06, 15.05), (1.03, 14.75), (1.00, 14.45)), 3), 0.045, -0.05, 0.10)
        # peduccio sotto il davanzale
        posa(SC, D["foglia"], c, 12.53, 0.10, 0.24, 1, kz=0.26, giro=math.pi)
        box(CO, c - 0.12, c + 0.12, 12.44, 12.56, 0.0, 0.15)
        lontana(SC, rett(c - 0.12, c + 0.12, 13.25, 15.55), 0.05, 0.22)
    g = caa.specchio([(0.60, 0.10), (0.60, 0.235), (0.985, 0.235), (0.985, 0.0)])
    corsa(CO, g, [(0.0, 15.60), (0.015, 15.61), (0.015, 15.70), (0.035, 15.72), (0.035, 15.75), (0.0, 15.76)], -0.10)
    corsa(PI, g, [(0.0, 15.74), (0.0, 15.92)], -0.10)
    g = [(-0.985, -0.05), (-0.985, 0.235), (0.985, 0.235), (0.985, -0.05)]
    corsa(CO, g, [(0.0, 15.88), (0.030, 15.89), (0.060, 15.94), (0.150, 15.955), (0.155, 16.01), (0.175, 16.04), (0.0, 16.05)], -0.10)
    prisma(PI, [(-1.02, 16.03), (1.02, 16.03), (0.0, 16.56)], -0.05, 0.13)
    sagoma(CO, [(-1.20, 16.03), (0.0, 16.62), (1.20, 16.03)], [(-0.045, 0.13), (-0.02, 0.22), (0.0, 0.32), (0.045, 0.34), (0.095, 0.385), (0.10, 0.0)], 0.0, -0.05)
    sagoma(LI, [(-1.20, 16.03), (0.0, 16.62), (1.20, 16.03)], [(0.088, 0.37), (0.110, 0.378), (0.125, 0.0)], 0.0, -0.05)
    g = [(-1.05, -0.05), (-1.05, 0.26), (1.05, 0.26), (1.05, -0.05)]
    corsa(CO, g, [(-0.02, 12.53), (0.0, 12.54), (0.02, 12.58), (0.07, 12.61), (0.08, 12.665), (0.10, 12.70), (0.0, 12.715)], -0.20)
    corsa(LI, g, [(0.085, 12.695), (0.092, 12.716), (0.0, 12.735)], -0.20)
    posa(BS, D["cartoccio"], 0.0, 12.33, -0.03, 1.02)
    kit.frame[:] = prima


# ---- coronamento -----------------------------------------------------------------------------------------------------------------------------
SV, ZV, RV = S45 + 0.66, 18.63, 0.735                      # occhio dei volutoni: metri lungo la curva, quota, raggio
LINEA = [(0.88, 19.62), (0.90, 19.32), (0.99, 19.02), (1.18, 18.71), (1.45, 18.45), (1.74, 18.30), (2.02, 18.255), (2.32, 18.30), (2.62, 18.44), (2.90, 18.66), (SV - 0.60, 18.94), (SV - 0.50, 19.17)]


def velo(mat, pts, zb, d0, d1):
    """muretto dal profilo in cima pts = [(x, z)], fino a zb: a fette, così segue la curva."""
    n = len(pts)
    v = [kit.P(x, z, d) for x, zt in pts for z, d in ((zb, d1), (zt, d1), (zt, d0), (zb, d0))]
    f = [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)]
    a, b = np.array(v[4]) - np.array(v[0]), np.array(v[1]) - np.array(v[0])
    fuori = np.array(kit.P(pts[0][0], zb, d1 + 1)) - np.array(kit.P(pts[0][0], zb, d1))
    giusto = float(np.dot(np.cross(a, b), fuori)) > 0      # specchiato, il giro delle facce si inverte
    f += [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]]
    kit.add(mat, v, f if giusto else [q[::-1] for q in f])


def coronamento(D):
    linea = curva(LINEA, 3)
    for s in LAT:
        with piega(FILA, s):
            velo(MU, [(0.60, 19.62)] + linea + [(SV, 19.17), (SV + 0.55, 18.95)], 17.70, -0.42, 0.02)
            t = linea[2:]
            nastro(CO, [(x, z - 0.03) for x, z in t], 0.15, -0.46, 0.13)
            nastro(LI, [(x, z + 0.050) for x, z in t], 0.030, -0.45, 0.12)
            nastro(PI, [(x + 0.03, z - 0.17) for x, z in t[3:]], 0.05, -0.05, 0.060)
            # volutone: rotolo spesso con la spirale in faccia
            m = 28
            cer = [(SV + RV * math.cos(2 * math.pi * k / m), ZV + RV * math.sin(2 * math.pi * k / m)) for k in range(m)]
            prisma(PI, cer, -0.62, 0.10)
            chiocciola(CO, SV, ZV, RV, 0.02, 0.165, 1, 2.15, 0.155)
            lathe_piano(CO, SV, ZV, 0.13, 0.0, 0.175, 12)
            nastro(LI, [(SV + (RV + 0.012) * math.cos(a), ZV + (RV + 0.012) * math.sin(a)) for a in (math.radians(12 + 13 * k) for k in range(13))], 0.030, -0.61, 0.09)
            for x, z, k, g in ((1.02, 19.06, 0.95, -0.95), (1.25, 18.72, 1.0, -0.75), (1.62, 18.42, 0.95, -0.40)):
                posa(SC, D["uncino"], x, z, -0.12, k, s, giro=g)
            lontana(PI, cer[::2], -0.62, 0.10)
        # pinnacolo sulla spalla: dado a gola coi riccioli, cappello, dadino, bocciolo; palline agli spigoli
        c, dc = s * 4.84, -0.30
        gola = lambda w, d: [(c - w, dc - d), (c - w, dc + d), (c + w, dc + d), (c + w, dc - d)]
        corsa(PI, gola(0.30, 0.30), [(0.12, 17.70), (0.12, 17.92), (0.07, 17.98), (0.02, 18.20), (0.0, 18.50), (0.01, 18.76), (0.03, 18.80)], -0.20)
        lastra(PI, gola(0.28, 0.28), 17.7, 18.85)
        corsa(CO, gola(0.30, 0.30), [(0.0, 18.76), (0.03, 18.77), (0.05, 18.85), (0.09, 18.90), (0.115, 18.95), (0.12, 19.10), (0.0, 19.12)], -0.20)
        lastra(LI, gola(0.41, 0.41), 19.085, 19.125)
        lastra(PI, gola(0.17, 0.17), 19.10, 19.62)
        lastra(CO, gola(0.21, 0.21), 19.56, 19.66)
        lathe(SC, c, dc, 19.64, [(0.0, 0.11), (0.05, 0.07), (0.12, 0.10), (0.20, 0.125), (0.28, 0.10), (0.34, 0.055), (0.40, 0.085), (0.47, 0.080), (0.55, 0.02)], seg=10)
        for e in LAT:
            balla(SC, c + e * 0.33, 19.22, dc + 0.30, 0.095, 8)
            chiocciola(SC, c + e * 0.42, 17.98, 0.17, dc - 0.12, dc + 0.30, e, 1.5, 0.38)
            lathe_piano(SC, c + e * 0.42, 17.98, 0.10, dc - 0.12, dc + 0.24, 10)
            nastro(SC, curva([(c + e * 0.40, 18.14), (c + e * 0.33, 18.30), (c + e * 0.31, 18.55)], 3), 0.07, dc - 0.10, dc + 0.27)
        lontano_tornito(PI, c, dc, [(17.75, 0.55), (18.2, 0.42), (18.75, 0.42), (18.95, 0.58), (19.11, 0.58), (19.12, 0.24), (19.65, 0.24), (19.9, 0.12), (20.2, 0.03)], 4)
    acroterio(D)


def acroterio(D):
    d0, d1 = -2.10, -1.52
    box(MU, -0.88, 0.88, 17.7, 19.75, d0, d1)
    g = [(-0.88, d0), (-0.88, d1), (0.88, d1), (0.88, d0)]
    corsa(CO, g, [(0.0, 19.56), (0.03, 19.57), (0.045, 19.62), (0.03, 19.66), (0.0, 19.68)], -0.10)
    corsa(CO, g, [(0.0, 19.80), (0.03, 19.81), (0.05, 19.88), (0.10, 19.92), (0.12, 19.99), (0.17, 20.01), (0.17, 20.13), (0.20, 20.20), (0.235, 20.25), (0.24, 20.36), (0.0, 20.40)], -0.20)
    lastra(PI, g, 19.7, 20.36)
    lastra(LI, [(-1.09, d0 - 0.2), (-1.09, d1 + 0.21), (1.09, d1 + 0.21), (1.09, d0 - 0.2)], 20.345, 20.395)
    dc = (d0 + d1) / 2
    lathe(PI, 0.0, dc, 20.36, [(0.0, 0.74), (0.04, 0.74), (0.07, 0.68), (0.13, 0.55), (0.22, 0.44), (0.33, 0.365), (0.46, 0.325), (0.52, 0.32), (0.53, 0.375), (0.59, 0.375), (0.60, 0.30)], seg=20)
    ball(PI, 0.0, 21.42, dc, 0.50, 20)
    for s in LAT:
        for d in (d1 + 0.05, d0 - 0.05):
            lathe(SC, s * 0.94, d, 20.38, [(0.0, 0.07), (0.05, 0.05), (0.09, 0.12), (0.17, 0.15), (0.25, 0.12), (0.30, 0.03)], seg=10)
        chiocciola(SC, s * 0.99, 19.42, 0.12, d0 + 0.1, d1 + 0.02, s, 1.4, 0.40)
        nastro(SC, curva([(s * 0.95, 19.66), (s * 1.04, 19.58), (s * 1.09, 19.46)], 3), 0.06, d0 + 0.12, d1)
    posa(SC, D["stemma"], 0.0, 18.66, d1 - 0.02, 1.0)
    posa(SC, D["corona"], 0.0, 19.30, d1 + 0.02, 1.0)
    lontana(SC, [(-0.35, 17.95), (0.35, 17.95), (0.62, 18.45), (0.58, 19.05), (0.36, 19.30), (0.36, 19.62), (-0.36, 19.62), (-0.36, 19.30), (-0.58, 19.05), (-0.62, 18.45)], d1 - 0.02, d1 + 0.11)
    lontano_tornito(PI, 0.0, dc, [(20.38, 0.72), (20.6, 0.42), (20.92, 0.33), (21.15, 0.42), (21.42, 0.50), (21.72, 0.38), (21.92, 0.02)], 8)


def ali_alte(D):
    """sopra le ali: il muretto, il ricciolo che scende dallo spigolo, la voluta grande e il piedistallo con la fiamma."""
    for s in LAT:
        S = lambda *p: [(s * x, z) for x, z in p]
        box(MU, *tra(s, 5.40, XE - 0.05), 11.35, 12.05, -0.75, 0.06)
        box(LI, *tra(s, 5.45, 8.72), 12.04, 12.08, -0.75, 0.07)
        c = curva([(5.66, 14.66), (5.84, 14.36), (5.97, 14.05), (6.10, 13.70), (6.28, 13.26), (6.46, 12.84), (6.64, 12.44), (6.82, 12.12)], 3)
        prisma(MU, S((5.35, 11.9), (6.82, 11.9), *c[::-1], (5.35, 14.66)), -0.42, -0.06)
        nastro(CO, S(*[(x - 0.01, z - 0.01) for x, z in c]), 0.115, -0.46, 0.05)
        nastro(PI, S(*[(x - 0.13, z - 0.08) for x, z in c[3:-2]]), 0.045, -0.07, -0.01)
        chiocciola(CO, s * 6.06, 14.47, 0.155, -0.40, 0.05, s, 1.5, 0.40)
        nastro(CO, curva(S((5.52, 14.60), (5.70, 14.70), (5.86, 14.58), (5.93, 14.36)), 3), 0.10, -0.46, 0.05)
        for x, z, g in ((6.05, 13.88, 0.80), (6.23, 13.40, 0.85), (6.45, 12.92, 0.85)):
            posa(SC, D["uncino"], s * x, z, -0.18, 1.12, s, giro=-s * g)
        v = (7.17, 12.74, 0.665)
        m = 28
        cer = [(s * v[0] + v[2] * math.cos(2 * math.pi * k / m), v[1] + v[2] * math.sin(2 * math.pi * k / m)) for k in range(m)]
        prisma(PI, cer, -0.48, 0.06)
        chiocciola(CO, s * v[0], v[1], v[2], 0.0, 0.125, -s, 2.15, 0.155)
        lathe_piano(CO, s * v[0], v[1], 0.12, 0.0, 0.135, 12)
        nastro(LI, [(s * v[0] + (v[2] + 0.012) * math.cos(a), v[1] + (v[2] + 0.012) * math.sin(a)) for a in (math.radians(10 + 13.3 * k) for k in range(13))], 0.030, -0.47, 0.05)
        lontana(PI, cer[::2], -0.48, 0.07)
        # piedistallo d'angolo: gola, cappello mosso, vaso di foglie e fiamma
        c, dc = s * 9.20, -0.56
        q = lambda w, d: [(c - w, dc - d), (c - w, dc + d), (c + w, dc + d), (c + w, dc - d)]
        corsa(PI, q(0.36, 0.36), [(0.12, 12.0), (0.12, 12.24), (0.09, 12.28), (0.05, 12.46), (0.02, 12.72), (0.01, 12.95), (0.03, 13.10)], -0.25)
        lastra(PI, q(0.35, 0.35), 11.4, 13.2)
        corsa(CO, q(0.36, 0.36), [(0.0, 13.02), (0.03, 13.03), (0.05, 13.10), (0.11, 13.17), (0.14, 13.22), (0.16, 13.24), (0.17, 13.37), (0.0, 13.42)], -0.25)
        lastra(LI, q(0.50, 0.50), 13.355, 13.395)
        lastra(PI, q(0.24, 0.24), 13.37, 13.55)
        for e in LAT:
            chiocciola(SC, c + e * 0.63, 12.32, 0.250, dc - 0.18, dc + 0.36, e, 1.6, 0.36)
            lathe_piano(SC, c + e * 0.63, 12.32, 0.15, dc - 0.18, dc + 0.30, 10)
            nastro(SC, curva([(c + e * 0.66, 12.57), (c + e * 0.48, 12.68), (c + e * 0.40, 12.95)], 3), 0.09, dc - 0.15, dc + 0.32)
        lathe(SC, c, dc, 13.53, [(0.0, 0.17), (0.05, 0.12), (0.12, 0.17), (0.24, 0.34), (0.40, 0.44), (0.55, 0.40), (0.68, 0.24), (0.76, 0.14), (0.90, 0.14)], seg=12)
        foglie_attorno(D, c, dc, 13.62, 0.17, 7, 0.25, 0.44)
        foglie_attorno(D, c, dc, 13.86, 0.30, 7, 0.24, 0.40, fase=0.5)
        foglie_attorno(D, c, dc, 14.08, 0.20, 5, 0.18, 0.28)
        baccellato(SC, c, dc, [(14.36, 0.12, 0.0), (14.46, 0.215, 0.16), (14.62, 0.240, 0.20), (14.82, 0.205, 0.20), (15.06, 0.140, 0.18), (15.29, 0.080, 0.12), (15.47, 0.020, 0.0)], 7, 4)
        lontano_tornito(PI, c, dc, [(12.0, 0.76), (12.4, 0.62), (12.95, 0.50), (13.22, 0.70), (13.40, 0.70), (13.42, 0.32)], 4)
        lontano_tornito(SC, c, dc, [(13.42, 0.2), (13.62, 0.20), (13.98, 0.55), (14.30, 0.18), (14.58, 0.24), (15.46, 0.01)], 6)


# ---- lampioni --------------------------------------------------------------------------------------------------------------------------------
def lanterna(x, z, d):
    """fanale a sei lati: z = attacco in basso."""
    lathe(FE, x, d, z, [(0.0, 0.02), (0.03, 0.05), (0.06, 0.03), (0.09, 0.075), (0.11, 0.085)], seg=6)
    lathe(VL, x, d, z + 0.10, [(0.0, 0.075), (0.31, 0.130)], seg=6)
    lathe(FE, x, d, z + 0.40, [(0.0, 0.135), (0.0, 0.165), (0.035, 0.165), (0.05, 0.135), (0.13, 0.085), (0.17, 0.050), (0.18, 0.065), (0.21, 0.065), (0.23, 0.02), (0.28, 0.035), (0.35, 0.005)], seg=6)
    for k in range(6):
        a = math.pi / 3 * k
        tube(FE, (x + 0.082 * math.cos(a), z + 0.10, d + 0.082 * math.sin(a)), (x + 0.140 * math.cos(a), z + 0.41, d + 0.140 * math.sin(a)), 0.009, seg=4)
    lontano_tornito(FE, x, d, [(z, 0.04), (z + 0.41, 0.14), (z + 0.45, 0.16), (z + 0.62, 0.02)], 4)


def lampioni():
    for s in LAT:
        x, d = s * 2.36, 2.0
        lathe(GN, x, d, -0.10, [(0.0, 0.24), (0.16, 0.24), (0.19, 0.20)], seg=12)
        lathe(FE, x, d, 0.07, [(0.0, 0.15), (0.05, 0.15), (0.08, 0.115), (0.32, 0.10), (0.36, 0.12), (0.40, 0.085), (0.62, 0.065), (0.66, 0.080), (0.70, 0.055), (1.90, 0.042), (1.94, 0.062), (1.98, 0.045), (2.70, 0.036), (2.74, 0.058), (2.79, 0.032), (3.29, 0.028)], seg=10)
        for e in LAT:
            S = lambda *p: [(x + e * a * 1.03, b + 0.54, d) for a, b in curva(p, 4)]
            for r, l in ((0.017, S((0.03, 2.10), (0.12, 2.32), (0.28, 2.36), (0.40, 2.22), (0.52, 2.10), (0.64, 2.16), (0.68, 2.32))), (0.012, S((0.28, 2.36), (0.20, 2.22), (0.27, 2.14), (0.34, 2.20), (0.29, 2.26))), (0.012, S((0.52, 2.10), (0.42, 2.04), (0.36, 2.10), (0.40, 2.16)))):
                for p, q in zip(l, l[1:]):
                    tube(FE, p, q, r, seg=5)
            lanterna(x + e * 0.70, 2.86, d)
        lanterna(x, 3.35, d)
        lontano_tornito(FE, x, d, [(0.05, 0.13), (0.45, 0.10), (0.7, 0.05), (3.35, 0.03)], 4)
        lontana(FE, rett(x - 0.70, x + 0.70, 2.72, 2.78), d - 0.02, d + 0.02)


# ---- dietro: navata, terrazze, presbiterio -----------------------------------------------------------------------------------------------------
CN, AN = (0.0, -12.10), 6.40                               # navata ottagonale: centro e semilarghezza
CR, AR = (-0.55, -22.70), 4.20                             # presbiterio


CONTRAFFORTI = ((2.72, 3.92, -7.4, -4.70, 17.9), (-3.92, -2.72, -7.4, -4.70, 17.9), (-7.20, -5.0, -9.10, -7.10, 17.9), (-7.20, -5.0, -17.10, -15.10, 17.9), (5.0, 7.20, -9.10, -7.10, 17.9), (5.0, 7.20, -17.10, -15.10, 17.9))


def ottagono(c, a):
    """giro dell'ottagono da sinistra a destra di chi lo guarda da davanti."""
    r = a / math.cos(math.pi / 8)
    return [(c[0] + r * math.sin(t), c[1] + r * math.cos(t)) for t in (math.pi / 8 * (2 * k - 1) for k in range(8))]


def anello_pianta(mat, pl, prof, dietro):
    """corsa() su un giro chiuso: comincia e finisce in mezzo all'ultimo lato."""
    m = ((pl[-1][0] + pl[-2][0]) / 2, (pl[-1][1] + pl[-2][1]) / 2)
    corsa(mat, [m, pl[-1]] + list(pl[:-1]) + [m], prof, dietro)


def gronda(mat, pl, z, sp, chiuso=True, dietro=-0.30):
    p = [(0.0, z - 0.36), (0.03, z - 0.35), (0.05, z - 0.28), (sp * 0.7, z - 0.20), (sp, z - 0.17), (sp, z - 0.05), (sp - 0.02, z - 0.02), (0.0, z)]
    (anello_pianta if chiuso else corsa)(mat, pl, p, dietro)


def corpi():
    # muri dei fianchi, alti fino alle terrazze
    for x0, x1, a, b in ((9.38, 9.90, -21.5, -1.05), (-9.90, -9.38, -21.0, -1.05), (3.5, 9.6, -21.5, -21.0), (-9.6, -4.6, -21.0, -20.5)):
        box(CA, x0, x1, -0.3, 10.36, a, b)
    gronda(CF, [(9.90, -1.10), (9.90, -21.5), (3.6, -21.5)], 10.40, 0.13, False, -0.45)
    gronda(CF, [(-4.75, -21.0), (-9.90, -21.0), (-9.90, -1.10)], 10.40, 0.13, False, -0.45)
    for g in ([(9.90, -1.10), (9.90, -21.5), (3.6, -21.5)], [(-4.75, -21.0), (-9.90, -21.0), (-9.90, -1.10)]):
        corsa(CF, g, [(0.09, -0.3), (0.09, 0.80), (0.06, 0.86), (0.0, 0.92)], -0.10)
    # terrazze a dieci metri, tetti bassi dei cortiletti, corpo d'ingresso dietro la facciata
    for pl, z in (([(4.0, -21.2), (9.5, -21.2), (9.5, -8.0), (4.0, -8.0)], 10.02), ([(-9.5, -20.7), (-4.0, -20.7), (-4.0, -14.0), (-9.5, -14.0)], 10.02), ([(3.0, -8.2), (9.5, -8.2), (9.5, -0.9), (3.0, -0.9)], 5.60), ([(-9.5, -14.2), (-3.0, -14.2), (-3.0, -0.9), (-9.5, -0.9)], 5.60)):
        lastra(CA, pl, 4.8, z)
        x, y = [p[0] for p in pl], [p[1] for p in pl]
        box(TE, min(x) + 0.05, max(x) - 0.05, z - 0.10, z + 0.02, min(y) + 0.05, max(y) - 0.05)
    box(CA, 7.95, 8.32, 5.5, 9.2, -8.1, -1.0)
    box(CF, 7.90, 8.37, 9.15, 9.27, -8.1, -1.05)
    box(CA, -3.3, 3.3, -0.3, 10.9, -6.2, -2.60)
    box(TE, -3.25, 3.25, 10.85, 11.0, -6.2, -2.55)
    # navata
    o = ottagono(CN, AN)
    lastra(CA, o, -0.3, 18.40)
    anello_pianta(CA, o, [(0.0, 18.35), (0.0, 18.80)], -0.42)
    gronda(CF, o, 18.92, 0.16, True, -0.44)
    anello_pianta(CF, o, [(0.0, 15.05), (0.05, 15.07), (0.05, 15.22), (0.0, 15.27)], -0.05)
    i = ottagono(CN, AN - 0.40)
    kit.add(TE, [kit.P(x, 18.42, d) for x, d in i] + [kit.P(CN[0], 18.80, CN[1])] + [kit.P(x, 18.3, d) for x, d in i], [[k, (k + 1) % 8, 8] for k in range(8)] + [[k, 9 + k, 9 + (k + 1) % 8, (k + 1) % 8] for k in range(8)] + [list(range(9, 17))[::-1]])
    for k in range(8):
        prima = volto(*CN, math.pi / 8 * (2 * k + 1))
        prisma_lato(CF, -0.10, 0.10, [(0.0, 18.6), (6.42, 18.3), (6.42, 18.50), (0.0, 18.90)])
        kit.frame[:] = prima
    lathe(CF, *CN, 18.75, [(0.0, 0.32), (0.16, 0.30), (0.20, 0.05)], seg=8)
    # contrafforti stretti contro la navata: due davanti, due per fianco; a sinistra un muretto li lega al muro esterno
    for x0, x1, a, b, z in CONTRAFFORTI:
        box(CA, x0, x1, 4.8, z, a, b)
        corsa(CF, [(x0, a), (x0, b), (x1, b), (x1, a), (x0, a)], [(0.0, z - 0.14), (0.07, z - 0.12), (0.09, z - 0.02), (0.0, z + 0.02)], -0.25)
        lastra(TE, [(x0 + 0.1, a + 0.1), (x1 - 0.1, a + 0.1), (x1 - 0.1, b - 0.1), (x0 + 0.1, b - 0.1)], z - 0.2, z + 0.03)
    box(CA, -9.45, -7.0, 5.0, 9.95, -10.30, -9.00)
    box(TE, -9.42, -7.0, 9.90, 10.05, -10.36, -8.94)
    # presbiterio, tamburo e cupolino
    o = ottagono(CR, AR)
    lastra(CA, o, -0.3, 14.10)
    gronda(CF, o, 14.22, 0.14, True, -0.44)
    lastra(TE, ottagono(CR, AR - 0.35), 13.9, 14.15)
    box(CA, -3.4, 2.6, 10.0, 14.10, -19.2, -17.8)
    anello_pianta(CF, o, [(0.09, -0.3), (0.09, 0.80), (0.06, 0.86), (0.0, 0.92)], -0.10)
    lathe(CA, *CR, 14.05, [(0.0, 3.30), (1.28, 3.30)], seg=28)
    lathe(CF, *CR, 15.18, [(0.0, 3.30), (0.05, 3.38), (0.14, 3.44), (0.22, 3.44), (0.26, 3.30)], seg=28)
    lathe(CP, *CR, 15.40, [(0.0, 3.18), (0.35, 3.15), (0.95, 2.97), (1.55, 2.62), (2.10, 2.12), (2.55, 1.50), (2.85, 0.85), (3.00, 0.30), (3.02, 0.0001)], seg=28)
    lathe(FE, *CR, 18.38, [(0.0, 0.16), (0.10, 0.16), (0.14, 0.05), (0.75, 0.02)], seg=6)
    # discendenti
    tube(CF, (9.96, 0.0, -10.2), (9.96, 10.1, -10.2), 0.05, seg=6)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in LAT:
            g = lato(s, [(0.0, -2.75), (0.0, -1.70), (1.1, -1.62), (2.2, -1.30), (2.97, -0.72), (4.20, 0.45), (5.85, 0.45), (5.85, 0.06), (XE, 0.10), (XE, -1.10), (4.9, -1.10), (3.2, -2.75)])
            lastra(MU, g, -0.3, 11.0)
            g = lato(s, [(0.0, -2.30), (0.0, -1.20), (1.0, -1.05), (2.1, -0.65), (4.0, 1.05), (6.0, 1.05), (6.0, 0.70), (10.6, 0.75), (10.6, -1.10), (4.9, -1.10), (3.2, -2.30)])
            lastra(MU, g, 10.95, 11.42)
            g = lato(s, [(0.0, -2.45), (0.0, -1.62), (1.1, -1.54), (2.2, -1.25), (4.10, 0.38), (5.50, 0.38), (5.50, -1.25), (4.7, -1.25), (3.1, -2.45)])
            lastra(MU, g, 11.4, 17.7)
            box(MU, *tra(s, 5.4, XE - 0.05), 11.4, 12.07, -0.75, 0.06)
            box(PI, *tra(s, 6.5, 7.84), 12.0, 13.40, -0.48, 0.06)
            box(PI, *tra(s, 8.72, 9.68), 12.0, 13.4, -1.04, -0.08)
            box(PI, *tra(s, 4.45, 5.25), 17.7, 19.1, -0.7, 0.1)
            box(PI, *tra(s, 6.05, 8.10), 2.2, 6.3, 0.0, 0.18)
            box(FE, *tra(s, 2.23, 2.49), -0.2, 3.6, 1.87, 2.13)
            with faccia((-3.9, -0.3) if s < 0 else (2.7, -1.35), (-2.7, -1.35) if s < 0 else (3.9, -0.3)) as h:
                box(PI, -h, h, 17.7, 19.3, -0.5, 0.05)
        box(BI, -1.98, 1.98, -0.3, 9.4, -2.7, PF)
        box(GN, -1.95, 1.95, -0.3, 0.155, -1.9, -0.98)
        box(GN, -1.50, 1.50, -0.3, 0.31, -1.9, -1.16)
        box(MU, -0.95, 0.95, 17.6, 20.4, -2.2, -1.45)
        box(PI, -0.45, 0.45, 20.3, 21.9, -2.2, -1.40)
        box(CA, 9.4, 9.95, -0.3, 10.4, -21.5, -1.0)
        box(CA, -9.95, -9.4, -0.3, 10.4, -21.0, -1.0)
        box(CA, 4.0, 9.5, -0.3, 10.03, -21.5, -8.0)
        box(CA, -9.5, -4.0, -0.3, 10.03, -21.0, -14.0)
        box(CA, 3.0, 9.5, -0.3, 5.62, -8.1, -0.9)
        box(CA, -9.5, -3.0, -0.3, 5.62, -14.1, -0.9)
        box(CA, -3.3, 3.3, -0.3, 11.0, -6.2, -2.6)
        lastra(CA, ottagono(CN, AN), -0.3, 18.85)
        for x0, x1, a, b, z in CONTRAFFORTI:
            box(CA, x0, x1, 4.8, z, a, b)
        box(CA, -9.45, -7.0, 4.8, 10.05, -10.36, -8.94)
        lastra(CA, ottagono(CR, AR), -0.3, 14.2)
        lathe(CP, *CR, 14.1, [(0.0, 3.35), (1.3, 3.35), (2.9, 2.6), (4.2, 0.6)], seg=8)
    solo_urto(f)


def pietra_vecchia(nome, corsi, seme, largo, n=256, licheni=0.34):
    """conci di carparo consumati: giunti di malta chiara, pietra bucherellata, chiazze grigie dei licheni e colature sotto le cornici."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    t, malta = np.ones((n, n)), np.zeros((n, n))
    passi = np.round(np.linspace(0, n, corsi + 1) + np.r_[0, rng.uniform(-1.6, 1.6, corsi - 1), 0]).astype(int)
    for z0, z1 in zip(passi, passi[1:]):
        xs = np.cumsum(rng.integers(largo[0], largo[1], 30))
        xs, gira = [0, *xs[xs < n - largo[0] * 0.7].tolist(), n], int(rng.integers(0, n))
        for a, b in zip(xs, xs[1:]):
            q = (y >= z0) & (y < z1) & ((x + gira) % n >= a) & ((x + gira) % n < b)
            t[q] = 1 + rng.normal(0, 0.028)
            malta[q & (((x + gira) % n == a) | (y == z0))] = 1
    malta = np.maximum(malta, 0.35 * np.roll(malta, 1, 0)) * np.clip(nebbia(rng, n, 1.2) * 2.6 - 0.35, 0.15, 1)      # qua e là la malta è caduta
    grana = nebbia(rng, n, 0.5)
    buchi = np.clip((grana - 0.80) * 5, 0, 1) * np.clip(nebbia(rng, n, 1.5) * 2 - 0.5, 0, 1)
    t *= (0.925 + 0.15 * nebbia(rng, n, 1.7)) * (0.97 + 0.06 * grana) * (1 - 0.30 * buchi)
    c = np.array(kit.COLORS[nome]) * np.stack((t, t, t), -1)
    m = (malta * 0.72)[..., None]
    c = c * (1 - m) + m * np.array(kit.COLORS[nome]) * np.array((1.27, 1.30, 1.34))
    v = (np.clip((nebbia(rng, n, 1.35) - 0.66) * 2.6, 0, 1) * licheni)[..., None]
    c = c * (1 - v) + v * np.array((0.50, 0.485, 0.45)) * (0.9 + 0.2 * grana[..., None])
    return salva(nome, np.clip(c, 0, 1), FILE)


def licheni(nome, seme, n=128):
    """sopra delle cornici: pietra slavata, chiazze scure e il muschio giallo-bruno che si vede nella foto a colori."""
    rng = np.random.default_rng(seme)
    c = np.array(kit.COLORS[nome]) * (0.90 + 0.20 * nebbia(rng, n, 1.4))[..., None] * (0.95 + 0.10 * nebbia(rng, n, 0.4))[..., None]
    for soglia, forte, colore in ((0.60, 0.75, (0.33, 0.31, 0.26)), (0.66, 0.85, (0.50, 0.37, 0.14)), (0.80, 0.80, (0.34, 0.35, 0.17))):
        v = (np.clip((nebbia(rng, n, 1.25) - soglia) * 5, 0, 1) * forte)[..., None]
        c = c * (1 - v) + v * np.array(colore) * (0.85 + 0.3 * nebbia(rng, n, 0.6))[..., None]
    return salva(nome, np.clip(c, 0, 1), FILE)


def srotola(ob):
    """sui muri curvi la trama va contata lungo il muro, non di fronte: se no i conci di sbieco si allungano."""
    f = Filo(CB + [(4.20, 0.35)])
    me = ob.data
    uv = me.uv_layers["UVMap"].data
    for p in me.polygons:
        n = p.normal
        if abs(n.z) > 0.7 or abs(n.y) < abs(n.x):
            continue
        v = [me.vertices[me.loops[i].vertex_index].co for i in p.loop_indices]
        if all(abs(c.x) < 4.9 and 0.2 < c.z < 20 and -1.45 < YF - c.y - 0 + 0 < 1.6 or abs(c.x) < 3.2 and -2.2 < YF - c.y < 0.4 for c in v):
            tile = kit.TILE.get(me.materials[p.material_index].name)
            for i, c in zip(p.loop_indices, v):
                x = abs(c.x)
                s = f.a_x(x) if x < 4.2 else f.lungo + x - 4.2
                uv[i].uv = (math.copysign(s, c.x) / tile, c.z / tile)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, YF), (1.0, YF))
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    primo_ordine(D)
    nicchie_ali(D)
    portale(D)
    secondo_ordine(D)
    coronamento(D)
    ali_alte(D)
    lampioni()
    corpi()
    masse()
    ob = kit.build(ID)
    srotola(ob)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((MU, CA, TE, CP, BU, GN, LE, AZ))
    ob["lod1_via"] = ",".join((SC, LP, LT, FE, VL, NI, BS))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1754, {
        CO: r(0.13, 0.012), SC: r(0.10, 0.006), NI: r(0.06, 0.002), BI: r(0.045, 0.002), BS: r(0.12, 0.01), LE: r(0.12, 0.0), LP: r(0.12, 0.0), BU: r(0.05, 0.0), FE: r(0.08, 0.0), VL: r(0.04, 0.0), AZ: r(0.05, 0.0), LT: r(0.05, 0.0),
        CF: r(0.09, 0.01), CP: r(0.05, 0.002)})
    mpm.FILE = FILE                                        # conci() scrive col prefisso del suo modulo
    img[MU] = pietra_vecchia(MU, 14, 17, (24, 52))
    img[PI] = pietra_vecchia(PI, 9, 58, (34, 76))
    img[CA] = pietra_vecchia(CA, 17, 7, (20, 42), licheni=0.18)
    img[LI] = licheni(LI, 5)
    img[TE] = conci(TE, 8, ((1.0, 1.0, 1.0), (0.96, 0.96, 0.96), (1.04, 1.03, 1.01)), 11, giunto=0.35, largo=(28, 34), malta=0.80, sporco=0.42)
    img[GN] = conci(GN, 7, ((1.0, 1.0, 1.0), (0.97, 0.97, 0.975), (1.025, 1.02, 1.01)), 5, giunto=0.5, malta=0.72, largo=(50, 90), macchie=0.20)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
