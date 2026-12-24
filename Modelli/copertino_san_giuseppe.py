"""
Santuario di San Giuseppe da Copertino (Copertino, 1754-1758, Adriano Preite): facciata concava a due ordini alla maniera del Borromini, tiburio
ottagonale su quattro speroni e abside con la cupoletta del 1872.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/copertino_san_giuseppe.blend --python Modelli/copertino_san_giuseppe.py [-- bozza]
    blender -b Modelli/copertino_san_giuseppe.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme sulla larghezza vera della facciata (Tools/sorgenti/copertino_san_giuseppe/misure.json), il resto dalla carta
tecnica e dalle foto aeree. Fonti e stime: LEGGIMI.md lì accanto.
Piano di lavoro: x dall'asse della porta (a destra = ponente), d verso la via, z = 0 sulle chianche davanti alla chiesa; d = 0 sul filo delle lesene di fianco.
La facciata si disegna sulle piante a mezzo (dal centro verso destra) che doppia() specchia.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copertino_basilica as cb  # noqa: E402
import kit  # noqa: E402
import scultura  # noqa: E402
from copertino_basilica import cerchio, faccia, foglie, giro, miste, raggiera  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import conca, prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scosta, solido  # noqa: E402

ID = "copertino_san_giuseppe"
CA, LI, CN, RI, OM, PB, FI, TT, TZ, CU, LE, VE, BU, FE, PV, FO, BA, AZ, MA, BI = (("csg_" + n) for n in (
    "carparo", "lisce", "cornici", "rilievi", "ombra", "portale", "fianchi", "tetto", "terrazze", "cupola", "porta", "vetro", "buio", "ferro", "chianche", "foglie", "vasi",
    "azzurro", "mare", "bianco"))
kit.COLORS.update({
    CA: (0.715, 0.615, 0.505), LI: (0.690, 0.600, 0.490), CN: (0.620, 0.525, 0.420), RI: (0.650, 0.560, 0.450), OM: (0.350, 0.290, 0.225), PB: (0.770, 0.735, 0.670), FI: (0.745, 0.680, 0.575),
    TT: (0.430, 0.385, 0.315), TZ: (0.700, 0.665, 0.590), CU: (0.725, 0.700, 0.635), LE: (0.385, 0.215, 0.130), VE: (0.085, 0.090, 0.095), BU: (0.045, 0.040, 0.038), FE: (0.150, 0.150, 0.155), PV: (0.660, 0.620, 0.545),
    FO: (0.250, 0.340, 0.150), BA: (0.170, 0.135, 0.115), AZ: (0.560, 0.690, 0.820), MA: (0.130, 0.270, 0.520), BI: (0.840, 0.835, 0.810)})
kit.TILE.update({CA: 3.2, LI: 2.5, CN: 2.5, RI: 1.5, OM: 1.5, PB: 2.5, FI: 3.6, TT: 4.0, TZ: 5.0, CU: 4.0, LE: 1.2, VE: 1.0, BU: 1.0, FE: 1.0, PV: 3.0, FO: 0.8, BA: 1.0, AZ: 1.0, MA: 1.0, BI: 1.0})
cb.RI, cb.PL, cb.OM = RI, LI, OM                           # le modanature nate con la basilica, nei colori di questa pietra

A, B_ = (-10.0, -2.5), (10.0, -2.5)                        # il punto del luogo sta 2,5 m dietro il filo delle lesene
LAT = (-1, 1)
R0, W0 = 5.57, -1.88                                       # curva della facciata: raggio e fondo
GP = math.radians(38)                                      # di quanto è girata la lesena sull'orlo della curva
C3 = (3.42, -0.52)                                         # il suo centro
caso = random.Random(1753)


def arco_pianta(o=0.0, t1=32.5, n=6):
    """mezza curva della facciata, dal centro in fuori, sporgente di o."""
    return [((R0 - o) * math.sin(t), W0 + R0 - (R0 - o) * math.cos(t)) for t in (math.radians(t1) * i / n for i in range(n + 1))]


def su3(s, o):
    """punto sulla faccia girata: s metri dal suo mezzo, o in fuori."""
    return C3[0] + s * math.cos(GP) - o * math.sin(GP), C3[1] + s * math.sin(GP) + o * math.cos(GP)


def doppia(mezza):
    return [(-x, d) for x, d in mezza[::-1] if x > 1e-6] + list(mezza)


def spigolo(o3, d):
    """dove la faccia girata, sporgente di o3, incontra il filo d."""
    x, y = su3(0, o3)
    return x + (d - y) / math.tan(GP), d


def tra(s, a, b):
    return tuple(sorted((s * a, s * b)))


# piante a mezzo
MURO1 = arco_pianta() + [su3(-0.60, 0.0), su3(0.60, 0.0), (3.97, -0.22), (4.36, -0.12), (4.36, 0.0), (5.71, 0.0), (5.71, -0.14), (7.91, -0.14), (7.91, 0.0), (9.50, 0.0), (9.50, -1.30)]
ZOCC1 = arco_pianta(0.07) + [su3(-0.62, 0.17), spigolo(0.17, 0.16), (5.74, 0.16), (5.74, -0.06), (7.86, -0.06), (7.86, 0.16), (9.64, 0.16), (9.64, -1.30)]
TRAB1 = arco_pianta(0.05) + [su3(-0.62, 0.15), spigolo(0.15, 0.15), (5.74, 0.15), (5.74, -0.07), (7.86, -0.07), (7.86, 0.15), (9.60, 0.15), (9.60, -1.30)]
MURO2 = arco_pianta() + [su3(-0.56, -0.05), su3(0.54, -0.05), (3.92, -0.34), (4.15, -0.27), (4.15, -0.11), (5.41, -0.11), (5.41, -1.60)]
ZOCC2 = arco_pianta(0.10) + [su3(-0.58, 0.12), spigolo(0.12, 0.06), (5.52, 0.06), (5.52, -1.60)]
TRAB2 = arco_pianta(0.05) + [su3(-0.57, 0.10), spigolo(0.10, 0.02), (5.43, 0.02), (5.43, -1.60)]


class stretta:
    """le cornici sporgono di fianco meno che davanti: quello che esce oltre x = +-lim viene ridotto a k."""

    def __init__(self, lim, k):
        self.lim, self.k = lim, k

    def __enter__(self):
        self.prima = {m: len(v) for m, (v, _) in kit.parts.items()}

    def __exit__(self, *_):
        for m, (v, _) in kit.parts.items():
            for i in range(self.prima.get(m, 0), len(v)):
                x, y, z = v[i]
                if abs(x) > self.lim:
                    v[i] = (math.copysign(self.lim + (abs(x) - self.lim) * self.k, x), y, z)


def girata(s):
    """piano di lavoro sulla lesena girata: x = 0 nel suo mezzo."""
    return faccia(s * C3[0], C3[1], math.cos(GP), s * math.sin(GP))


# ---- modanature -----------------------------------------------------------------------------------------------------------
BASE_LESENA = [(0.10, 1.00), (0.12, 1.03), (0.13, 1.08), (0.11, 1.14), (0.07, 1.16), (0.07, 1.20), (0.10, 1.23), (0.10, 1.28), (0.06, 1.32), (0.0, 1.38)]
GOCCIA = [(0.00, 10.70), (0.05, 10.73), (0.08, 10.79), (0.17, 10.86), (0.25, 10.89), (0.28, 10.90), (0.28, 10.93), (0.52, 10.96), (0.54, 10.97), (0.54, 11.05), (0.59, 11.07), (0.70, 11.15), (0.75, 11.17), (0.75, 11.24), (0.0, 11.32)]
GOCCIA2 = [(0.00, 16.86), (0.05, 16.89), (0.07, 16.93), (0.15, 16.99), (0.21, 17.02), (0.21, 17.05), (0.42, 17.08), (0.44, 17.10), (0.44, 17.18), (0.48, 17.20), (0.57, 17.27), (0.61, 17.29), (0.61, 17.35), (0.0, 17.42)]


def corsa_corta(mat, pl, prof, dietro=-0.25):
    corsa(mat, doppia(pl), prof, dietro)


def tratto(mezza, s):
    return mezza if s > 0 else [(-x, d) for x, d in mezza[::-1]]


def capitello(x, z, d, w, alto):
    """capitello composito della lesena: quello scolpito del catalogo (nato per lesene larghe 1,6), stretto e allungato quanto quello vero."""
    box(LI, x - w, x + w, z - 0.02, z + alto * 0.9, d - 0.15, d)
    posa(RI, scultura.santi()["capitello_lesena"], x, z, d, w * 1.12 / 0.8, kz=alto / 1.5)


def capitello_conchiglia(x, z, d, w, alto):
    """capitello dell'ordine alto: due volute in cima e un festone con la conchiglia appeso in mezzo."""
    box(LI, x - w - 0.03, x + w + 0.03, z, z + 0.05, d - 0.1, d + 0.04)
    box(LI, x - 1.22 * w, x + 1.22 * w, z + 0.86 * alto, z + alto, d - 0.1, d + 0.15)
    for s in LAT:
        chiocciola(RI, x + s * 1.05 * w, z + 0.66 * alto, 0.13, d - 0.02, d + 0.14, s, 1.5, 0.36)
        prisma(RI, cerchio(x + s * 1.05 * w, z + 0.66 * alto, 0.11, 10), d - 0.05, d + 0.07)
        q = curva([(x + s * 0.90 * w, z + 0.60 * alto), (x + s * 0.66 * w, z + 0.32 * alto), (x + s * 0.30 * w, z + 0.12 * alto), (x, z + 0.06 * alto)], 4)
        nastro(RI, q, [0.11 + 0.05 * i / len(q) for i in range(len(q))], d - 0.02, d + 0.13)
        nastro(RI, [(a, b + 0.10) for a, b in q[:-2]], 0.05, d - 0.02, d + 0.08)
        nastro(RI, curva([(x + s * 1.12 * w, z + 0.52 * alto), (x + s * 1.16 * w, z + 0.30 * alto), (x + s * 1.0 * w, z + 0.12 * alto)], 3), 0.06, d - 0.02, d + 0.08)
    prisma(RI, [(x + 0.75 * w * math.cos(a), z + 0.55 * alto + 0.34 * alto * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(14))], d - 0.05, d + 0.05)
    raggiera(RI, x, z + 0.42 * alto, 0.05, 7, 0.24, d + 0.05, 0.06, 0.15, math.pi - 0.15)
    foglie(RI, [(x - 0.10, z + 0.30 * alto, -1.9), (x, z + 0.30 * alto, -math.pi / 2), (x + 0.10, z + 0.30 * alto, -1.2)], 0.10, 0.17, d + 0.08, 0.07)


# ---- primo ordine ----------------------------------------------------------------------------------------------------------
def lesena1(x, w, d):
    """fusto, base, capitello e dado d'architrave di una lesena bassa: d = filo del muro dietro."""
    box(CA, x - w, x + w, 1.2, 8.70, d - 0.2, d + 0.10)
    pl = [(x - w, d - 0.05), (x - w, d + 0.10), (x + w, d + 0.10), (x + w, d - 0.05)]
    corsa(CN, pl, [(o + 0.02, z) for o, z in BASE_LESENA], -0.1)
    corsa(CA, pl, [(0.135, -0.30), (0.135, 1.02), (0.10, 1.03)], -0.1)
    corsa(CN, pl, [(0.0, 8.50), (0.035, 8.53), (0.035, 8.59), (0.0, 8.62)], -0.1)
    capitello(x, 8.68, d + 0.10, w, 1.04)


def primo_ordine():
    f = scultura.Filo(doppia(MURO1))
    a, b = f.a_x(-1.16), f.a_x(1.16)
    n0, n1 = 6.945 - 0.62, 6.945 + 0.62                    # vano delle nicchie di fianco
    for p, q in ((0, f.a_x(-n1)), (f.a_x(-n0), a), (b, f.a_x(n0)), (f.a_x(n1), f.lungo)):
        corsa(CA, f.tratto(p, q), [(0, -0.30), (0, 9.8)], -1.1)
    for s in LAT:
        q = f.tratto(*sorted((f.a_x(s * n0), f.a_x(s * n1))))
        corsa(CA, q, [(0, -0.30), (0, 3.24)], -1.1)
        corsa(CA, q, [(0, 5.90), (0, 9.8)], -1.1)
    corsa(CA, f.tratto(a, b), [(0, 4.70), (0, 5.95)], -1.1)
    corsa(CA, f.tratto(a, b), [(0, 8.74), (0, 9.8)], -1.1)
    for s in LAT:
        corsa(CA, f.tratto(*((a, f.a_x(-0.84)) if s < 0 else (f.a_x(0.84), b))), [(0, 5.9), (0, 8.65)], -1.1)
    # zoccolo
    for s in LAT:
        z = scultura.Filo(tratto(ZOCC1, s))
        pl = z.tratto(z.a_x(1.75), z.lungo) if s > 0 else z.tratto(0, z.a_x(-1.75))
        corsa(CA, pl, [(0, -0.30), (0, 1.02), (-0.02, 1.05)], -0.4)
        corsa(CN, pl, [(-0.02, 1.05), (0.02, 1.08), (0.02, 1.14), (-0.03, 1.18), (-0.03, 1.22), (0.0, 1.25), (0.0, 1.30), (-0.06, 1.38), (-0.16, 1.41)], -0.4)
        lesena1(s * 4.92, 0.44, 0.0)
        lesena1(s * 8.82, 0.46, 0.0)
        with girata(s):
            lesena1(0.0, 0.42, 0.0)
        # cordoncino che gira sul muro all'altezza dei capitelli
        for q in ([p for p in arco_pianta(0.0, 32.5, 12) if p[0] > 1.6], [(5.71, -0.14), (7.91, -0.14)]):
            corsa(CN, tratto(q, s), [(0.0, 9.28), (0.035, 9.31), (0.05, 9.37), (0.0, 9.40)], -0.1)
            corsa(CN, tratto(q, s), [(0.0, 8.02), (0.025, 8.04), (0.025, 8.09), (0.0, 8.11)], -0.1)
    # trabeazione: architrave a due fasce, fregio liscio, cornice
    with stretta(9.60, 0.58):
        corsa_corta(CA, TRAB1, [(0.0, 9.70), (0.0, 9.86), (0.035, 9.87), (0.035, 9.99), (0.05, 10.0)], -0.9)
        corsa_corta(CN, TRAB1, [(0.05, 10.0), (0.08, 10.03), (0.15, 10.09), (0.17, 10.12), (0.17, 10.16), (0.0, 10.19)], -0.9)
        corsa_corta(CA, TRAB1, [(0.0, 10.17), (0.0, 10.73)], -0.9)
        corsa_corta(CN, TRAB1, GOCCIA, -0.95)


def nicchia_bassa(s):
    c, d = s * 6.945, -0.14
    w, zs = 0.52, 5.30
    vano = [(c - w, 3.27), (c + w, 3.27)] + giro(c, zs, w, 0, 180, 12)
    fuori = [(c - w - 0.13, 3.27), (c + w + 0.13, 3.27)] + giro(c, zs, w + 0.13, 0, 180, 12)
    # il muro della nicchia sta in primo_ordine(): qui la mostra è un pannello che sporge e porta il vano
    solido(LI, rett(c - 0.83, c + 0.83, 3.22, 6.02), [(vano, None)], d - 0.02, d + 0.13)
    with faccia(0.0, d + 0.10, 1.0, 0.0):
        conca(CA, c, w + 0.005, 3.27, zs, 0.50)
    anello(LI, vano, fuori, [(0, d + 0.10), (0, d + 0.155), (0.6, d + 0.17), (1, d + 0.15), (1, d + 0.10)])
    for i in range(9):                                     # coste della conchiglia, che si aprono dal piede della calotta
        a = math.pi * (i + 0.5) / 9
        q = [(c + w * t * math.cos(a), zs + 0.03 + w * t * math.sin(a), d + 0.11 - 0.47 * math.sqrt(max(0, 1 - 0.98 * t * t))) for t in (0.15, 0.55, 0.85, 0.985)]
        for p0, p1, r0, r1 in zip(q, q[1:], (0.015, 0.03, 0.045), (0.03, 0.045, 0.055)):
            tube(LI, p0, p1, r0, r1, seg=4)
    box(LI, c - w, c + w, zs - 0.02, zs + 0.04, d - 0.36, d - 0.30)
    kit.ball(RI, c, zs + w + 0.13, d + 0.19, 0.10, 6)
    for q in LAT:                                          # lesenine con dado e capitellino
        a, b = sorted((c + q * 0.66, c + q * 0.84))
        box(LI, a, b, 3.22, 5.95, d - 0.02, d + 0.20)
        box(LI, a - 0.03, b + 0.03, 3.22, 3.48, d - 0.02, d + 0.23)
        corsa(CN, [(a, d), (a, d + 0.20), (b, d + 0.20), (b, d)], [(0.0, 5.72), (0.03, 5.75), (0.03, 5.80), (0.05, 5.86), (0.05, 5.95)], -0.1)
    pl = [(c - 0.86, d), (c - 0.86, d + 0.19), (c - 0.62, d + 0.19), (c - 0.62, d + 0.13), (c + 0.62, d + 0.13), (c + 0.62, d + 0.19), (c + 0.86, d + 0.19), (c + 0.86, d)]
    corsa(LI, pl, [(0.0, 5.95), (0.0, 6.17)], -0.2)
    corsa(CN, pl, [(0.0, 6.15), (0.03, 6.18), (0.08, 6.23), (0.10, 6.27), (0.20, 6.31), (0.21, 6.38), (0.0, 6.41)], -0.2)
    # frontone curvo
    r, zc = 1.31, 5.60                                     # arco ribassato che passa per gli estremi e per la cima
    linea = giro(c, zc, r, 142, 38, 12)
    prisma(LI, [(c - 1.0, 6.36), (c + 1.0, 6.36)] + giro(c, zc, r + 0.02, 38, 142, 12), d - 0.05, d + 0.10)
    sagoma(CN, linea, [(-0.12, 0.10), (-0.10, 0.18), (-0.04, 0.22), (0.0, 0.34), (0.05, 0.39), (0.09, 0.39), (0.12, 0.05)], d, -0.05)
    for q in LAT:
        chiocciola(RI, c + q * 0.30, 6.54, 0.08, d + 0.08, d + 0.14, q, 1.1, 0.4)
    # davanzale e mensola a cartella
    pl = [(c - 0.86, d), (c - 0.86, d + 0.20), (c + 0.86, d + 0.20), (c + 0.86, d)]
    corsa(CN, pl, [(0.0, 3.02), (0.05, 3.05), (0.09, 3.10), (0.14, 3.13), (0.14, 3.20), (0.0, 3.24)], -0.2)
    g = [(c - 0.74, 3.04), (c - 0.66, 2.90), (c - 0.74, 2.72), (c - 0.58, 2.58), (c - 0.38, 2.60), (c - 0.30, 2.50), (c + 0.30, 2.50), (c + 0.38, 2.60), (c + 0.58, 2.58), (c + 0.74, 2.72), (c + 0.66, 2.90), (c + 0.74, 3.04)]
    prisma(LI, g, d - 0.05, d + 0.12)
    for q in LAT:
        chiocciola(RI, c + q * 0.60, 2.73, 0.12, d + 0.08, d + 0.17, q, 1.3, 0.36)
    corsa(CN, [(c - 0.48, d), (c - 0.48, d + 0.13), (c + 0.48, d + 0.13), (c + 0.48, d)], [(-0.02, 2.36), (0.02, 2.40), (0.05, 2.47), (0.0, 2.51)], -0.1)


# ---- porta e finestra -------------------------------------------------------------------------------------------------------
DP = -1.60                                                 # filo della mostra della porta


# lettere a tratti in un quadrato 1 x 1, per la lapide
LETTERE = {"D": (((0, 0), (0, 1), (0.6, 1), (1, 0.7), (1, 0.3), (0.6, 0), (0, 0)),), "I": (((0.1, 0), (0.1, 1)),), "V": (((0, 1), (0.5, 0), (1, 1)),),
           "O": (((0.3, 0), (0, 0.3), (0, 0.7), (0.3, 1), (0.7, 1), (1, 0.7), (1, 0.3), (0.7, 0), (0.3, 0)),), "S": (((0, 0.05), (0.7, 0), (1, 0.25), (0, 0.75), (0.3, 1), (1, 0.95)),),
           "E": (((1, 0), (0, 0), (0, 1), (1, 1)), ((0, 0.5), (0.8, 0.5))), "P": (((0, 0), (0, 1), (0.8, 1), (1, 0.75), (0.8, 0.5), (0, 0.5)),),
           "H": (((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 0.5), (1, 0.5))), "C": (((1, 0.9), (0.6, 1), (0, 0.7), (0, 0.3), (0.6, 0), (1, 0.1)),),
           "U": (((0, 1), (0, 0.25), (0.3, 0), (0.7, 0), (1, 0.25), (1, 1)),), "R": (((0, 0), (0, 1), (0.8, 1), (1, 0.75), (0.8, 0.5), (0, 0.5)), ((0.5, 0.5), (1, 0))),
           "T": (((0, 1), (1, 1)), ((0.5, 0), (0.5, 1))), "N": (((0, 0), (0, 1), (1, 0), (1, 1)),), "A": (((0, 0), (0.5, 1), (1, 0)), ((0.25, 0.4), (0.75, 0.4))),
           "M": (((0, 0), (0, 1), (0.5, 0.4), (1, 1), (1, 0)),)}


def portale():
    w, z0, z1 = 1.15, 0.29, 4.75
    box(BU, -1.3, 1.3, 0.2, 4.9, DP - 0.75, DP - 0.66)
    box(CA, -1.3, 1.3, -0.3, 0.27, DP - 0.9, DP - 0.05)
    # portone: sopraluce fisso a due specchi, due ante larghe in mezzo e due strette ai lati
    y = DP - 0.52
    box(LE, -w, w, z0, z1, y - 0.06, y)

    def specchio(a, b, c, e):
        anello(LE, rett(a + 0.05, b - 0.05, c + 0.05, e - 0.05), rett(a, b, c, e), [(0, y - 0.02), (0, y + 0.012), (0.5, y + 0.05), (1, y + 0.035), (1, y - 0.02)])
        solido(LE, rett(a + 0.11, b - 0.11, c + 0.11, e - 0.11), [], y - 0.02, y + 0.03)
    for s in LAT:
        specchio(*tra(s, 0.06, 1.08), 3.72, 4.66)
        specchio(*tra(s, 0.26, 0.86), 3.94, 4.44)
        for z, h in ((0.36, 0.62), (1.06, 0.62), (1.76, 0.62), (2.46, 0.62), (3.12, 0.38)):
            specchio(*tra(s, 0.05, 0.60), z, z + h - 0.05)
        for z, h in ((0.36, 0.95), (1.40, 1.05), (2.55, 0.95)):
            specchio(*tra(s, 0.72, 1.08), z, z + h - 0.05)
        for x in (0.004, 0.66):
            box(BU, *tra(s, x - 0.007, x + 0.007), z0, 3.60, y, y + 0.012)
        kit.ball(FE, s * 0.10, 1.72, y + 0.05, 0.035, 6)
    box(LE, -w, w, 3.58, 3.68, y, y + 0.05)
    # mostra di pietra bianca, con le orecchie in alto
    for s in LAT:
        box(PB, *tra(s, w, w + 0.10), -0.2, z1 + 0.1, DP - 0.60, DP - 0.02)
        box(PB, *tra(s, w - 0.01, w + 0.60), 0.12, 0.72, DP - 0.35, DP + 0.10)
    d_ = lambda k: [(-w - k, 0.70), (-w - k, 4.32), (-w - k - 0.10, 4.32), (-w - k - 0.10, 4.99), (w + k + 0.10, 4.99), (w + k + 0.10, 4.32), (w + k, 4.32), (w + k, 0.70)]
    int_ = [(-w, 0.70), (-w, 4.32), (-w, 4.32), (-w, 4.75), (w, 4.75), (w, 4.32), (w, 4.32), (w, 0.70)]
    est = d_(0.52)
    prof = [(0, DP - 0.35), (0, DP), (0.24, DP + 0.02), (0.28, DP + 0.05), (0.60, DP + 0.06), (0.66, DP + 0.10), (0.92, DP + 0.12), (1, DP + 0.10), (1, DP - 0.35)]
    n, m, v = len(int_), len(prof), []
    for (xa, za), (xb, zb) in zip(int_, est):
        v += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, d) for t, d in prof]
    kit.add(PB, v, [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))[::-1]])
    # fascia fra porta e finestra: le spalle risalgono a curva fino ai riccioli
    spalla = curva([(1.80, 5.20), (1.83, 5.36), (1.66, 5.50), (1.42, 5.60), (1.24, 5.80), (1.16, 6.05)], 4)
    prisma(PB, [(-1.77, 4.90)] + [(-x, z) for x, z in spalla] + spalla[::-1] + [(1.77, 4.90)], DP - 0.35, DP + 0.04)
    for s in LAT:
        nastro(PB, [(s * x, z) for x, z in spalla], 0.13, DP - 0.3, DP + 0.15)
        chiocciola(PB, s * 1.86, 5.44, 0.13, DP - 0.3, DP + 0.17, s, 1.3, 0.38)
        # mensole a esse di fianco alla finestra, con la testina in cima
        esse = curva([(1.30, 5.74), (1.42, 5.98), (1.56, 6.24), (1.50, 6.60), (1.33, 7.00), (1.30, 7.34), (1.44, 7.62)], 4)
        prisma(PB, [(s * (x - 0.02), z) for x, z in esse] + [(s * 1.10, 7.62), (s * 1.10, 5.74)], DP - 0.35, DP + 0.02)
        nastro(PB, [(s * x, z) for x, z in esse], [0.24 - 0.05 * i / len(esse) for i in range(len(esse))], DP - 0.35, DP + 0.09)
        nastro(PB, [(s * (x + 0.06), z) for x, z in esse], 0.045, DP, DP + 0.13)
        chiocciola(PB, s * 1.40, 7.70, 0.21, DP - 0.30, DP + 0.13, s, 1.5, 0.34)
        prisma(PB, cerchio(s * 1.40, 7.70, 0.18, 12), DP - 0.35, DP + 0.04)
        box(PB, *tra(s, 1.14, 1.60), 7.86, 8.30, DP - 0.35, DP + 0.03)
        posa(PB, scultura.scolpisci("csg_mascherone", scultura.viso(0, 0, 0, 0.15, 0.0, 1), 0.013, 320, 2), s * 1.36, 8.12, DP + 0.08, 1.25)
        a, b = tra(s, 1.10, 1.54)
        corsa(PB, [(a, DP - 0.3), (a, DP + 0.04), (b, DP + 0.04), (b, DP - 0.3)], [(0.0, 8.52), (0.04, 8.56), (0.06, 8.62), (0.12, 8.68), (0.13, 8.76), (0.0, 8.80)], -0.2)
    # lapide con l'iscrizione
    box(BI, -0.64, 0.64, 5.14, 5.76, DP, DP + 0.075)
    for i, riga in enumerate(("DIVO IOSEPHO", "CIVI CUPERTINENSI", "DICATUM")):
        passo = [0.036 if c in "I " else 0.071 for c in riga]
        x, z = -(sum(passo) - 0.022) / 2, 5.582 - 0.19 * i
        for c, q in zip(riga, passo):
            for tratto in LETTERE.get(c, ()):
                for (x0, z0), (x1, z1) in zip(tratto, tratto[1:]):
                    x0, x1, z0, z1 = x + x0 * 0.049, x + x1 * 0.049, z + z0 * 0.115, z + z1 * 0.115
                    n = math.hypot(x1 - x0, z1 - z0)
                    ux, uz = (x1 - x0) / n * 0.0065, (z1 - z0) / n * 0.0065
                    prisma(MA, [(x0 - ux + uz, z0 - uz - ux), (x1 + ux + uz, z1 + uz - ux), (x1 + ux - uz, z1 + uz + ux), (x0 - ux - uz, z0 - uz + ux)], DP + 0.07, DP + 0.079)
            x += q
    for a in (-0.58, 0.58):
        for z in (5.20, 5.70):
            kit.ball(FE, a, z, DP + 0.08, 0.018, 5)


def ribassato(w, zs, h, n=12):
    """contorno di finestra con l'arco ribassato: mezza luce w, imposta zs, freccia h."""
    r = (w * w + h * h) / (2 * h)
    a = math.degrees(math.asin(w / r))
    return giro(0, zs + h - r, r, 90 - a, 90 + a, n)


def finestra():
    w, z0, d = 0.83, 5.90, DP
    vano = [(-w, z0), (w, z0)] + ribassato(w, 8.28, 0.42)
    est = [(-w - 0.33, z0), (w + 0.33, z0)] + ribassato(w + 0.33, 8.62, 0.56)
    anello(PB, vano, est, [(0, d - 0.55), (0, d + 0.02), (0.22, d + 0.05), (0.30, d + 0.02), (0.72, d + 0.05), (0.78, d + 0.10), (1, d + 0.10), (1, d - 0.35)])
    prisma(VE, vano, d - 0.55, d - 0.46)
    for z in (6.42, 6.94, 7.46, 7.98, 8.36):
        box(FE, -w, w, z - 0.018, z + 0.018, d - 0.46, d - 0.42)
    for x in (-0.80, 0.80):
        box(FE, x - 0.03, x + 0.03, z0, 8.30, d - 0.46, d - 0.40)
    # cimasa: due tratti piani sulle mensole e l'arco che scavalca la finestra
    linea = [(-1.16, 8.80), (-1.10, 8.84)] + [(x, z + 0.02) for x, z in ribassato(w + 0.33, 8.62, 0.62, 12)[::-1]][1:-1] + [(1.10, 8.84), (1.16, 8.80)]
    sagoma(PB, linea, [(-0.02, -0.02), (0.0, 0.12), (0.04, 0.15), (0.06, 0.22), (0.11, 0.26), (0.16, 0.26), (0.18, -0.05)], d, -0.35)
    # cartella in chiave e tondo azzurro col veliero e la croce
    prisma(RI, [(-0.30, 9.40), (0.30, 9.40), (0.34, 9.62), (0.22, 9.78), (0.26, 10.10), (-0.26, 10.10), (-0.22, 9.78), (-0.34, 9.62)], W0 - 0.1, W0 + 0.16)
    dm, zm, r = -1.66, 10.47, 0.27
    prisma(BI, cerchio(0, zm, r + 0.035, 24), W0, dm)
    prisma(AZ, cerchio(0, zm, r, 24), W0, dm + 0.012)
    prisma(MA, giro(0, zm, r, 195, 345, 12), W0, dm + 0.018)
    for k in range(3):
        nastro(BI, [(-0.20 + 0.05 * i + 0.02 * k, zm - 0.10 - 0.055 * k + 0.012 * (-1) ** i) for i in range(8 - k)], 0.013, dm, dm + 0.026)
    nastro(CA, giro(0, zm + 0.06, 0.13, 210, 330, 6), 0.035, dm, dm + 0.026)
    box(LE, -0.010, 0.010, zm - 0.07, zm + 0.22, dm, dm + 0.026)
    box(LE, -0.065, 0.065, zm + 0.12, zm + 0.14, dm, dm + 0.026)


# ---- secondo ordine ---------------------------------------------------------------------------------------------------------
def lesena2(x, w, d):
    box(CA, x - w, x + w, 12.0, 15.76, d - 0.2, d + 0.09)
    pl = [(x - w, d - 0.05), (x - w, d + 0.09), (x + w, d + 0.09), (x + w, d - 0.05)]
    corsa(CN, pl, [(0.10, 11.2), (0.10, 11.95), (0.06, 12.0), (0.07, 12.06), (0.05, 12.10), (0.05, 12.13), (0.0, 12.20)], -0.1)
    capitello_conchiglia(x, 15.74, d + 0.09, w, 0.70)


def secondo_ordine():
    f = scultura.Filo(doppia(MURO2))
    a, b = f.a_x(-0.50), f.a_x(0.50)
    corsa(CA, f.tratto(0, a), [(0, 11.1), (0, 16.6)], -1.0)
    corsa(CA, f.tratto(b, f.lungo), [(0, 11.1), (0, 16.6)], -1.0)
    corsa(CA, f.tratto(a, b), [(0, 11.1), (0, 12.93)], -1.0)
    corsa(CA, f.tratto(a, b), [(0, 15.2), (0, 16.6)], -1.0)
    corsa_corta(CN, ZOCC2, [(0.0, 11.2), (0.0, 11.90), (-0.02, 11.94), (0.0, 11.98), (0.0, 12.04), (-0.07, 12.14), (-0.10, 12.16)], -0.4)
    for s in LAT:
        lesena2(s * 4.78, 0.30, -0.11)
        with girata(s):
            lesena2(0.0, 0.325, -0.05)
        lato = [p for p in arco_pianta(0.0, 32.5, 12) if p[0] > 0.9]
        corsa(CN, tratto(arco_pianta(), s), [(0.0, 16.22), (0.03, 16.25), (0.05, 16.31), (0.0, 16.34)], -0.1)
        corsa(CN, tratto(lato, s), [(0.0, 15.22), (0.02, 15.24), (0.02, 15.28), (0.0, 15.30)], -0.1)
    with stretta(5.43, 0.50):
        corsa_corta(CA, TRAB2, [(0.0, 16.42), (0.0, 16.54), (0.03, 16.55), (0.03, 16.64)], -0.9)
        corsa_corta(CN, TRAB2, [(0.03, 16.63), (0.06, 16.66), (0.10, 16.70), (0.10, 16.73), (0.0, 16.75)], -0.9)
        corsa_corta(CA, TRAB2, [(0.0, 16.74), (0.0, 16.88)], -0.9)
        corsa_corta(CN, TRAB2, GOCCIA2, -0.98)


def nicchia_alta():
    d, w, zs = -1.70, 0.48, 14.80
    vano = [(-w, 12.90), (w, 12.90)] + giro(0, zs, w, 0, 180, 12)
    solido(LI, rett(-0.90, 0.90, 12.80, 15.78), [(vano, None)], d - 0.3, d)
    with faccia(0.0, d - 0.02, 1.0, 0.0):
        conca(CA, 0.0, w + 0.005, 12.90, zs, 0.50)
    anello(LI, vano, [(-w - 0.11, 12.90), (w + 0.11, 12.90)] + giro(0, zs, w + 0.11, 0, 180, 12), [(0, d - 0.05), (0, d + 0.04), (1, d + 0.03), (1, d - 0.05)])
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        q = [(w * t * math.cos(a), zs + 0.03 + w * t * math.sin(a), d - 0.02 - 0.47 * math.sqrt(max(0, 1 - 0.98 * t * t))) for t in (0.15, 0.55, 0.85, 0.985)]
        for p0, p1, r0, r1 in zip(q, q[1:], (0.015, 0.03, 0.04), (0.03, 0.04, 0.05)):
            tube(LI, p0, p1, r0, r1, seg=4)
    box(LI, -w, w, zs - 0.02, zs + 0.04, d - 0.50, d - 0.42)
    for s in LAT:                                          # colonnina-lesena con dado, festoncini e testina
        a, b = tra(s, 0.62, 0.90)
        box(LI, a, b, 12.80, 15.50, d - 0.1, d + 0.12)
        box(LI, a - 0.03, b + 0.03, 12.80, 13.18, d - 0.1, d + 0.16)
        c = (a + b) / 2
        for z in (13.30, 13.55, 13.80, 14.05, 14.30):      # calata di foglie
            foglie(RI, [(c - 0.05, z, -math.pi / 2 - 0.35), (c + 0.05, z, -math.pi / 2 + 0.35)], 0.10, 0.20, d + 0.115, 0.045)
        box(LI, c - 0.11, c + 0.11, 14.70, 14.98, d + 0.1, d + 0.17)
        corsa(CN, [(a, d), (a, d + 0.12), (b, d + 0.12), (b, d)], [(0.0, 15.02), (0.03, 15.05), (0.03, 15.12), (0.0, 15.14)], -0.1)
        nastro(RI, curva([(c - 0.10, 15.40), (c, 15.27), (c + 0.10, 15.40)], 3), 0.06, d + 0.1, d + 0.18)
        kit.ball(RI, c, 15.28, d + 0.14, 0.06, 6)
        # ali a ricciolo sul fianco
        ala = curva([(0.96, 14.62), (1.00, 14.30), (0.96, 13.90), (1.02, 13.50), (1.12, 13.20)], 4)
        nastro(RI, [(s * x, z) for x, z in ala], [0.10 + 0.08 * i / len(ala) for i in range(len(ala))], d - 0.2, d + 0.05)
        chiocciola(RI, s * 1.06, 13.16, 0.15, d - 0.2, d + 0.08, s, 1.3, 0.36)
        chiocciola(RI, s * 1.00, 14.68, 0.09, d - 0.2, d + 0.06, s, 1.2, 0.40)
        chiocciola(RI, s * 0.36, 13.02, 0.10, d - 0.02, d + 0.05, -s, 1.2, 0.36)
    pl = [(-0.94, d - 0.1), (-0.94, d + 0.14), (-0.58, d + 0.14), (-0.58, d + 0.05), (0.58, d + 0.05), (0.58, d + 0.14), (0.94, d + 0.14), (0.94, d - 0.1)]
    corsa(LI, pl, [(0.0, 15.48), (0.0, 15.64)], -0.2)
    corsa(CN, pl, [(0.0, 15.62), (0.04, 15.65), (0.08, 15.70), (0.18, 15.73), (0.20, 15.79), (0.0, 15.82)], -0.2)
    prisma(LI, [(-0.96, 15.80), (0.96, 15.80), (0.0, 16.28)], d - 0.2, d + 0.04)
    pr = [(0.0, 0.05), (0.03, 0.14), (0.07, 0.18), (0.09, 0.30), (0.16, 0.34), (0.18, -0.05)]
    sagoma(CN, [(-1.16, 15.78), (0.0, 16.27), (1.16, 15.78)], pr, d, -0.2)
    kit.ball(RI, 0, 15.98, d + 0.06, 0.09, 6)
    # davanzale su due mensoline e il fregio sotto
    pl = [(-0.96, d - 0.15), (-0.96, d + 0.17), (0.96, d + 0.17), (0.96, d - 0.15)]
    corsa(CN, pl, [(-0.02, 12.56), (0.03, 12.60), (0.09, 12.66), (0.14, 12.69), (0.14, 12.77), (0.0, 12.82)], -0.25)
    for s in LAT:
        chiocciola(RI, s * 0.76, 12.40, 0.13, W0 - 0.05, d + 0.10, s, 1.2, 0.42)
        chiocciola(RI, s * 0.20, 12.34, 0.14, W0 - 0.05, d + 0.02, -s, 1.3, 0.34)
    raggiera(RI, 0, 12.34, 0.02, 5, 0.17, W0 + 0.05, 0.08, 0.3, math.pi - 0.3)


# ---- volute, pinnacoli e fastigio ---------------------------------------------------------------------------------------------
def gattone(x, z, r, s, d0, d1):
    """ricciolo di foglia che sale sull'orlo delle volute."""
    chiocciola(RI, x, z, r, d0, d1, s, 1.15, 0.52)
    prisma(RI, cerchio(x, z, r * 0.55, 8), d0 + 0.02, d1 - 0.02)
    prisma(RI, [(x - r * 0.5, z - r * 2.0), (x + r * 0.5, z - r * 2.0), (x + r * 0.6, z - r * 0.4), (x - r * 0.6, z - r * 0.4)], d0 + 0.02, d1 - 0.03)


def rocchio(x, z, r, d0, d1, s, giri=1.9):
    """la grande voluta: un tamburo liscio con la spirale incisa sulle due facce."""
    prisma(CN, cerchio(x, z, r, 26), d0 + 0.05, d1 - 0.05)
    n = int(giri * 18)
    q = [(x + s * r * (0.82 - 0.70 * i / n) * math.cos(2 * math.pi * giri * i / n - 0.5), z - r * (0.82 - 0.70 * i / n) * math.sin(2 * math.pi * giri * i / n - 0.5)) for i in range(n + 1)]
    nastro(LI, q, [0.37 * r * (1.0 - 0.30 * i / n) for i in range(n + 1)], d0, d1)


def pinnacolo(x, d, z0, z1, zc, alto, w, ric, vaso):
    """dado con cornice, riccioli ai piedi e un finale: vaso = True il cespo con la punta delle ali, False la pera dell'ordine alto."""
    box(CN, x - w * 1.45, x + w * 1.45, z0, z1, d - w * 1.45, d + w * 1.45)
    box(CA, x - w, x + w, z1 - 0.02, zc, d - w, d + w)
    solido(LI, rett(x - w * 0.62, x + w * 0.62, z1 + 0.18, zc - 0.10), [], d, d + w + 0.03)
    pl = [(x - w, d - w), (x - w, d + w), (x + w, d + w), (x + w, d - w), (x - w, d - w)]
    corsa(CN, [(x, d - w)] + pl[::1][:4] + [(x, d - w)], [(0.0, zc - 0.10), (0.04, zc - 0.07), (0.06, zc), (0.13, zc + 0.05), (0.14, zc + 0.12), (0.0, zc + 0.17)], -0.2)
    for s in LAT:
        chiocciola(CN, x + s * (w + ric * 0.95), z1 + ric * 0.98, ric, d - w * 0.7, d + w * 0.95, s, 1.4, 0.40)
        prisma(CN, cerchio(x + s * (w + ric * 0.95), z1 + ric * 0.98, ric * 0.86, 10), d - w * 0.7 + 0.03, d + w * 0.95 - 0.04)
    z = zc + 0.15
    if vaso:
        lathe(CN, x, d, z, [(0, 0.30), (0.07, 0.28), (0.13, 0.17), (0.20, 0.17), (0.34, 0.34), (0.42, 0.36)], 1.0, 10)
        for k in range(9):                                 # cespo che trabocca
            a = 2 * math.pi * k / 9
            with faccia(x, d, math.cos(a), math.sin(a)):
                chiocciola(RI, 0.0, z + 0.44, 0.13, 0.26, 0.45, 1 if k % 2 else -1, 1.1, 0.5)
                foglie(RI, [(0.0, z + 0.40, -math.pi / 2)], 0.20, 0.20, 0.34, 0.08)
        lathe(CN, x, d, z + 0.50, [(0, 0.33), (0.10, 0.22), (0.13, 0.25), (0.20, 0.25), (0.30, 0.20), (alto - 0.72, 0.075), (alto - 0.66, 0.085), (alto - 0.60, 0.06), (alto - 0.50, 0.01)], 1.0, 8)
        lontano_tornito(CN, x, d, [(z, 0.25), (z + 0.45, 0.42), (z + 0.70, 0.22), (z + alto, 0.03)], 5)
    else:
        lathe(CN, x, d, z, [(0, 0.26), (0.10, 0.25), (0.22, 0.20), (0.34, 0.13), (0.42, 0.09), (0.48, 0.10), (0.55, 0.145), (0.66, 0.165), (0.78, 0.145), (0.88, 0.08), (0.92, 0.01)], 1.0, 10)
        lontano_tornito(CN, x, d, [(z, 0.25), (z + 0.42, 0.10), (z + 0.66, 0.17), (z + 0.90, 0.04)], 5)


def volute():
    for s in LAT:
        x, z, r = s * 6.96, 12.62, 0.66                    # voluta grande sul primo ordine e la rampa che sale alla parete
        rocchio(x, z, r, -0.62, -0.04, s)
        box(CN, *tra(s, 6.55, 7.40), 11.2, 12.1, -0.60, -0.08)
        q = curva([(6.62, 12.02), (6.25, 12.28), (5.92, 12.72), (5.72, 13.22), (5.58, 13.80), (5.46, 14.42)], 4)
        prisma(CN, [(s * a, b) for a, b in q] + [(s * 5.36, 14.42), (s * 5.36, 11.2), (s * 6.95, 11.2), (s * 6.95, 12.02)], -0.55, -0.12)
        nastro(CN, [(s * a, b) for a, b in q], 0.12, -0.62, -0.05)
        for a, b, k in ((6.02, 12.86, 0.10), (5.86, 13.42, 0.12), (5.76, 14.16, 0.17)):
            gattone(s * a, b, k, s, -0.45, -0.18)
        pinnacolo(s * 8.62, -0.34, 11.2, 11.92, 13.14, 1.88, 0.36, 0.20, True)
        pinnacolo(s * 4.74, -0.38, 17.3, 18.20, 18.84, 1.02, 0.27, 0.16, False)


def fastigio():
    """parapetto curvo sopra l'ultima cornice: basso ai lati del pilastro, risale fino alle volute sulla lesena girata."""
    DF = 0.42                                              # quanto sta avanti rispetto al muro
    f = scultura.Filo(doppia(arco_pianta(DF, 31.0, 8) + [su3(-0.42, 0.04), su3(0.10, 0.04)]))
    alt = lambda x: float(np.interp(abs(x), (0, 0.86, 0.95, 1.10, 1.30, 1.55, 1.85, 2.15, 2.50, 2.85, 3.10, 3.6), (19.2, 19.2, 19.0, 18.62, 18.32, 18.13, 18.02, 18.03, 18.14, 18.38, 18.66, 18.9)))
    xs = sorted({s * x for x in (0, 0.45, 0.86, 0.95, 1.10, 1.30, 1.55, 1.85, 2.15, 2.50, 2.85, 3.10) for s in LAT})
    pl = [f.in_(f.a_x(x)) for x in xs]
    v = []
    for x, (px, pd, a, b) in zip(xs, pl):
        h = alt(x)
        v += [kit.P(px, 17.2, pd), kit.P(px, h, pd), kit.P(px - 0.62 * a, h, pd - 0.62 * b), kit.P(px - 0.62 * a, 17.2, pd - 0.62 * b)]
    n = len(xs)
    kit.add(CA, v, [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)] + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])
    for s in LAT:                                          # orlo rilevato
        q = [(x, p) for x, p in zip(xs, pl) if s * x > 0.8]
        v = []
        for x, (px, pd, a, b) in q:
            h = alt(x)
            v += [kit.P(px + o * a, h + e, pd + o * b) for o, e in ((0.0, -0.12), (0.07, -0.10), (0.09, 0.05), (-0.70, 0.05), (-0.70, -0.08))]
        n = len(q)
        kit.add(CN, v, [[5 * i + k, 5 * i + 5 + k, 5 * i + 5 + (k + 1) % 5, 5 * i + (k + 1) % 5] for i in range(n - 1) for k in range(5)] + [[0, 1, 2, 3, 4], [5 * n - 1 - k for k in range(5)]])
        with girata(s):
            rocchio(-s * 0.02, 18.70, 0.61, -0.62, 0.14, s)
            box(CN, -0.5, 0.5, 17.2, 18.2, -0.60, 0.08)
        dg = -1.42
        for a, b, k in ((1.62, 18.32, 0.09), (1.33, 18.62, 0.10), (1.10, 19.02, 0.13)):
            gattone(s * a, b, k, s, dg - 0.35, dg - 0.02)
    # pilastro con lo stemma, la palla e la croce
    d = -1.40
    box(CA, -0.80, 0.80, 17.2, 19.86, d - 0.62, d)
    pl = [(-0.80, d - 0.62), (-0.80, d), (0.80, d), (0.80, d - 0.62)]
    corsa(CN, pl, [(0.0, 19.24), (0.04, 19.28), (0.10, 19.38), (0.12, 19.46), (0.12, 19.50)], -0.2)
    corsa(CA, pl, [(0.10, 19.46), (0.10, 19.86)], -0.2)
    corsa(CN, pl, [(0.10, 19.84), (0.13, 19.88), (0.16, 19.95), (0.22, 20.00), (0.24, 20.03), (0.24, 20.12), (0.0, 20.18)], -0.45)
    corsa(CN, pl[::-1], [(0.0, 20.10), (0.0, 20.17)], -0.3)
    cp = d - 0.31
    box(CN, -0.80, 0.80, 20.10, 20.30, cp - 0.28, cp + 0.28)
    lathe(CN, 0, cp, 20.28, [(0, 0.74), (0.05, 0.72), (0.12, 0.58), (0.22, 0.46), (0.34, 0.38), (0.38, 0.40), (0.42, 0.34)], 1.0, 14)
    kit.ball(LI, 0, 21.03, cp, 0.43, 16)
    for s in LAT:
        chiocciola(CN, s * 0.92, 20.46, 0.15, cp - 0.2, d + 0.05, s, 1.4, 0.42)
        prisma(CN, cerchio(s * 0.92, 20.46, 0.12, 10), cp - 0.17, d + 0.02)
        box(CN, *tra(s, 0.72, 1.0), 20.10, 20.36, cp - 0.15, d)
    posa(RI, scultura.santi()["stemma_corona"], 0.0, 18.36, d - 0.02, 1.80)
    for s in LAT:
        nastro(RI, curva([(s * 0.42, 18.95), (s * 0.66, 18.70), (s * 0.60, 18.35), (s * 0.70, 18.02), (s * 0.42, 17.80), (0.0, 17.62)], 4), 0.13, d - 0.05, d + 0.12)
        chiocciola(RI, s * 0.62, 18.98, 0.15, d - 0.05, d + 0.13, s, 1.3, 0.4)
    # croce di ferro a doppio filo coi raggi
    zc = 22.40
    for e in (-0.045, 0.045):
        tube(FE, (e, 21.42, cp), (e, 23.26, cp), 0.017, seg=4)
        tube(FE, (-0.80, zc + e, cp), (0.80, zc + e, cp), 0.017, seg=4)
    tube(FE, (0, 21.42, cp), (0, 21.74, cp), 0.05, seg=6)
    for x, z, a in ((0, 23.26, 90), (0.80, zc, 0), (-0.80, zc, 180)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        for s in LAT:
            tube(FE, (x - 0.06 * s * q, z + 0.06 * s * c, cp), (x + 0.13 * c, z + 0.13 * q, cp), 0.017, seg=4)
            tube(FE, (x - 0.045 * s * q, z + 0.045 * s * c, cp), (x - 0.11 * s * q, z + 0.11 * s * c, cp), 0.015, seg=4)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        tube(FE, (0, zc, cp), (0.26 * math.cos(a), zc + 0.26 * math.sin(a), cp), 0.014, seg=4)
    lontana(FE, rett(-0.05, 0.05, 21.4, 23.36), cp - 0.04, cp + 0.04, False)
    lontana(FE, rett(-0.90, 0.90, zc - 0.05, zc + 0.05), cp - 0.04, cp + 0.04, False)


# ---- il corpo della chiesa ------------------------------------------------------------------------------------------------------
CO, STORTA = (0.55, -11.50), math.radians(3.6)             # centro del tiburio; la chiesa è girata di poco rispetto alla facciata


def pianta(*q):
    """punti dati sull'asse della chiesa (a = di fianco, b = verso il fondo dal centro del tiburio) portati nel piano della facciata."""
    c, s = math.cos(STORTA), math.sin(STORTA)
    return [(CO[0] + a * c - b * s, CO[1] - a * s - b * c) for a, b in q]


def oriz(pl):
    """in senso antiorario visto dall'alto con d in su, come vuole lastra()."""
    area = sum(xa * db - xb * da for (xa, da), (xb, db) in zip(pl, pl[1:] + pl[:1]))
    return pl if area > 0 else pl[::-1]


def anello_pianta(mat, pl, prof, dietro=-0.3):
    """modanatura tutto attorno a una pianta chiusa."""
    q = oriz(pl)[::-1]                                     # corsa() vuole l'esterno a sinistra di chi va
    m = ((q[0][0] + q[-1][0]) / 2, (q[0][1] + q[-1][1]) / 2)
    corsa(mat, [m] + q + [m], prof, dietro)


def terrazza(pl, z, muro=0.45, spesso=0.32):
    """corpo col tetto piano alla quota z e il parapetto alto `muro`."""
    q = oriz(pl)
    lastra(FI, q, -0.3, z)
    dentro = scultura.allarga(q, -spesso)
    n = len(q)
    v = [kit.P(x, h, d) for g, h in ((q, z - 0.3), (q, z + muro), (dentro, z + muro), (dentro, z - 0.3)) for x, d in g]
    kit.add(FI, v, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(3) for i in range(n)])
    lastra(TZ, scultura.allarga(q, -0.05), z - 0.05, z + 0.03)
    anello_pianta(CN, q, [(0.0, z + muro - 0.10), (0.05, z + muro - 0.07), (0.05, z + muro + 0.02), (0.0, z + muro + 0.04)], -spesso - 0.04)


OTT = [(-2.9, -5.45), (2.9, -5.45), (5.35, -3.05), (5.35, 3.05), (2.9, 5.45), (-2.9, 5.45), (-5.35, 3.05), (-5.35, -3.05)]


def tiburio():
    pl = pianta(*OTT)
    q = oriz(pl)
    lastra(FI, q, 8.0, 18.55)
    anello_pianta(CN, pl, [(0.0, 17.55), (0.05, 17.58), (0.05, 17.68), (0.0, 17.71)])
    anello_pianta(CN, pl, [(0.0, 18.20), (0.06, 18.24), (0.10, 18.34), (0.22, 18.42), (0.26, 18.52), (0.26, 18.62), (0.0, 18.68)], -0.4)
    # parapetto e tetto a padiglione
    dentro = scultura.allarga(q, -0.38)
    n = len(q)
    v = [kit.P(x, h, d) for g, h in ((q, 18.5), (q, 19.0), (dentro, 19.0), (dentro, 18.5)) for x, d in g]
    kit.add(FI, v, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(3) for i in range(n)])
    zt, zk = 18.72, 20.15
    v = [kit.P(x, zt, d) for x, d in dentro] + [kit.P(CO[0], zk, CO[1])]
    kit.add(TT, v, [[i, (i + 1) % n, n] for i in range(n)])
    for x, d in dentro:                                    # costoloni chiari
        tube(CU, (x, zt + 0.02, d), (CO[0], zk + 0.03, CO[1]), 0.10, 0.08, seg=4)
    kit.ball(CU, CO[0], zk + 0.08, CO[1], 0.22, 8)
    for x, d in q:                                         # pilastrini sui vertici
        lastra(CN, oriz([(x + a, d + b) for a, b in ((-0.30, -0.30), (0.30, -0.30), (0.30, 0.30), (-0.30, 0.30))]), 18.4, 19.22)
    # speroni in diagonale, coperti a spiovente
    sper = [[(-3.0, -7.35), (-3.9, -7.35), (-6.35, -4.9), (-6.35, -4.0), (-5.2, -2.9), (-2.8, -5.3)],
            [(2.6, -7.6), (3.2, -7.65), (7.1, -4.5), (7.15, -3.5), (5.2, -2.9), (2.8, -5.3)],
            [(-5.2, 2.9), (-6.0, 4.1), (-6.0, 4.5), (-3.9, 6.95), (-2.6, 6.95), (-2.8, 5.3)],
            [(5.2, 2.9), (7.1, 1.75), (8.05, 1.80), (8.05, 2.7), (5.45, 6.55), (4.5, 6.90), (2.8, 5.3)]]
    for p in sper:
        s = pianta(*p)
        lastra(FI, oriz(s), -0.3, 17.55)
        anello_pianta(CN, s, [(0.0, 17.35), (0.10, 17.45), (0.14, 17.55), (0.14, 17.65), (0.0, 17.72)], -0.3)
        lastra(TZ, oriz(s), 17.5, 17.70)
    for b0, b1 in ((-3.45, -1.45), (2.35, 4.45)):           # i due contrafforti in fuori sul lato di levante
        s = pianta((-9.0, b0), (-5.3, b0), (-5.3, b1), (-9.0, b1))
        lastra(FI, oriz(s), -0.3, 18.05)
        anello_pianta(CN, s, [(0.0, 17.80), (0.08, 17.88), (0.12, 17.98), (0.12, 18.08), (0.0, 18.14)], -0.3)
    # i bracci della croce fra gli speroni
    for p, z in (([(-3.2, -8.9), (3.2, -8.9), (3.2, -5.0), (-3.2, -5.0)], 13.2), ([(5.0, -3.2), (6.55, -3.2), (6.55, 2.2), (5.0, 2.2)], 14.2), ([(-6.0, -1.6), (-5.0, -1.6), (-5.0, 2.5), (-6.0, 2.5)], 14.2)):
        s = pianta(*p)
        lastra(FI, oriz(s), -0.3, z)
        lastra(TZ, oriz(s), z - 0.02, z + 0.05)
        anello_pianta(CN, s, [(0.0, z - 0.25), (0.08, z - 0.18), (0.12, z - 0.08), (0.12, z + 0.02), (0.0, z + 0.06)], -0.3)


AP = [(-1.6, -18.6), (-2.85, -21.6), (-2.7, -24.1), (-0.1, -26.5), (3.3, -26.3), (5.6, -23.6), (5.4, -20.8), (4.2, -18.4)]


def abside():
    lastra(FI, oriz(AP), -0.3, 14.1)
    anello_pianta(CN, AP, [(0.0, 13.65), (0.05, 13.70), (0.10, 13.82), (0.22, 13.92), (0.26, 14.02), (0.26, 14.12), (0.0, 14.18)], -0.4)
    dentro, n = scultura.allarga(oriz(AP), -0.35), len(AP)
    v = [kit.P(x, h, d) for g, h in ((oriz(AP), 14.05), (oriz(AP), 14.42), (dentro, 14.42), (dentro, 14.05)) for x, d in g]
    kit.add(FI, v, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(3) for i in range(n)])
    lastra(TZ, scultura.allarga(oriz(AP), -0.2), 14.05, 14.15)
    r, h = 3.12, 2.35
    lathe(CU, 1.45, -22.35, 14.1, [(0, r + 0.10), (0.16, r + 0.10), (0.18, r)] + [(0.18 + h * math.sin(t), r * math.cos(t)) for t in (math.radians(a) for a in (12, 24, 36, 48, 60, 72, 82))] + [(0.18 + h, 0.06)], 1.0, 28)
    lathe(CN, 1.45, -22.35, 16.55, [(0, 0.24), (0.10, 0.24), (0.14, 0.12), (0.30, 0.17), (0.44, 0.13), (0.56, 0.02)], 1.0, 8)


def fianchi():
    """stanze basse e muri ai lati: dalla strada si vede un muro liscio, dall'alto le terrazze."""
    terrazza([(-9.45, -1.0), (-4.6, -1.0), (-5.4, -9.2), (-9.02, -9.2)], 10.05)
    terrazza([(-8.98, -12.6), (-5.4, -12.6), (-3.0, -18.0), (-2.6, -21.5), (-8.45, -21.8)], 7.40)
    lastra(FI, oriz([(-9.02, -9.0), (-8.70, -9.0), (-8.50, -12.8), (-8.82, -12.8)]), -0.3, 7.85)
    terrazza([(9.45, -1.0), (10.02, -8.9), (6.6, -8.9), (4.5, -1.0)], 5.45, 4.50)
    terrazza([(10.02, -8.7), (10.42, -14.4), (6.0, -14.4), (6.0, -8.7)], 9.75)
    terrazza([(10.40, -14.2), (10.92, -20.5), (5.2, -20.6), (4.0, -18.0), (6.0, -14.2)], 9.75)
    for s, pl in ((-1, [(-8.45, -21.8), (-9.50, -1.2)]), (1, [(9.50, -1.2), (10.92, -20.5)])):       # zoccolo e fascia dei due fianchi
        q = pl if s < 0 else pl
        corsa(CA, q, [(0.06, -0.3), (0.06, 1.02), (0.0, 1.10)], -0.3)
    corsa(CN, [(9.50, -1.2), (10.92, -20.5)], [(0.0, 8.95), (0.05, 8.98), (0.10, 9.08), (0.10, 9.16), (0.0, 9.20)], -0.3)
    corsa(CN, [(-9.02, -9.2), (-9.50, -1.2)], [(0.0, 9.55), (0.05, 9.58), (0.10, 9.68), (0.10, 9.76), (0.0, 9.80)], -0.3)
    for x, d, z in ((-9.40, -3.6, 9.6), (10.18, -10.0, 9.0), (10.70, -16.4, 9.0)):
        s = 1 if x > 0 else -1
        tube(FE, (x + s * 0.07, 0.0, d), (x + s * 0.07, z, d), 0.05, seg=6)


# ---- sagrato ---------------------------------------------------------------------------------------------------------------------
VASI = [(-7.15, 1.10, 1), (-2.90, 0.85, 1), (2.30, 0.85, 0), (7.05, 1.05, 1)]
PEDANA = [(-4.05, 0.42), (-3.05, -1.0), (-2.0, -1.6), (2.0, -1.6), (3.05, -1.0), (3.85, 0.42)]


def sagrato():
    lastra(PV, oriz(PEDANA), -0.30, 0.14)
    lastra(PV, oriz([(-1.5, -1.12), (-1.5, -2.2), (1.5, -2.2), (1.5, -1.12)]), -0.30, 0.285)
    for x, d, palma in VASI:
        lathe(BA, x, d, 0.0, [(0, 0.16), (0.05, 0.18), (0.08, 0.16), (0.14, 0.30), (0.26, 0.48), (0.36, 0.58), (0.42, 0.61), (0.42, 0.55), (0.36, 0.50)], 1.0, 14)
        lathe(FO, x, d, 0.34, [(0, 0.50), (0.06, 0.40), (0.10, 0.05)], 1.0, 10)
        for j in range(150 if not palma else 110):         # cespuglio basso che trabocca dalla ciotola
            a, h = 2 * math.pi * caso.random(), caso.uniform(-0.25, 1.0)
            r = caso.uniform(0.30, 0.62)
            p = (x + r * math.cos(a), 0.40 + 0.10 * h, d + r * math.sin(a))
            l = caso.uniform(0.14, 0.24)
            g = a + caso.uniform(-0.6, 0.6)
            q = (p[0] + l * math.cos(g), p[1] + l * h * 0.8, p[2] + l * math.sin(g))
            foglia(p, q, 0.045)
        zc = 0.85 if palma else 0.45
        if palma:
            tube(BA, (x, 0.35, d), (x + 0.03, zc, d), 0.05, 0.04, seg=6)
        for j in range(34 if palma else 60):
            a = 2 * math.pi * caso.random()
            if palma:                                      # palmetta: ogni fronda è un arco con la punta che ricade
                e, l = caso.uniform(0.2, 1.35), caso.uniform(0.45, 0.70)
                m = (x + 0.55 * l * math.cos(a) * math.cos(e), zc + 0.70 * l * math.sin(e) + 0.06, d + 0.55 * l * math.sin(a) * math.cos(e))
                q = (x + l * math.cos(a) * (math.cos(e) + 0.25), zc + 0.70 * l * math.sin(e) - 0.05, d + l * math.sin(a) * (math.cos(e) + 0.25))
                foglia((x, zc - 0.03, d), m, 0.030)
                foglia(m, q, 0.028)
            else:
                e, r = caso.uniform(0.0, 0.95), 0.30
                p = (x + r * math.cos(a) * (1 - 0.5 * e), 0.50 + 0.75 * e, d + r * math.sin(a) * (1 - 0.5 * e))
                foglia(p, (p[0] + 0.16 * math.cos(a), p[1] + 0.12, p[2] + 0.16 * math.sin(a)), 0.05)
        lontano_tornito(FO, x, d, [(0.38, 0.58), (0.60, 0.50), (1.05, 0.40), (1.35, 0.05)], 6)
    # leggio delle notizie
    x, d = 4.94, 0.85
    tube(FE, (x, -0.1, d), (x, 1.10, d), 0.035, seg=6)
    box(FE, x - 0.29, x + 0.29, 1.03, 1.97, d - 0.03, d + 0.03)
    box(BI, x - 0.25, x + 0.25, 1.08, 1.92, d - 0.035, d + 0.035)
    box(AZ, x - 0.22, x + 0.22, 1.14, 1.42, d + 0.03, d + 0.039)
    # paracarro sullo spigolo di levante
    lathe(CA, -9.95, 0.25, -0.1, [(0, 0.24), (0.35, 0.22), (0.62, 0.17), (0.74, 0.08), (0.76, 0.0)], 1.0, 9)


def foglia(p, q, w):
    a = math.atan2(q[2] - p[2], q[0] - p[0])
    m = [(g + k) / 2 for g, k in zip(p, q)]
    b = (w * math.sin(a), 0, -w * math.cos(a))
    kit.add(FO, [kit.P(*p), kit.P(m[0] + b[0], m[1], m[2] + b[2]), kit.P(*q), kit.P(m[0] - b[0], m[1], m[2] - b[2]), kit.P(m[0], m[1] - 0.025, m[2])], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]])


def masse():
    def f():
        fr = lambda h: [(0, W0 + h), (1.6, W0 + 0.25 + h), (3.0, -0.95 + h), (3.95, -0.05 + h), (9.50, 0.0 + h), (9.50, -2.6)]
        tutto = doppia(fr(0.10))
        lastra(CA, oriz(tutto), 1.3, 11.3)
        for s in LAT:
            lastra(CA, oriz([(s * x, d) for x, d in ((1.16, -1.68), (3.0, -0.80), (3.95, 0.16), (9.64, 0.16), (9.64, -2.6), (1.16, -2.6))]), -0.3, 1.41)
            box(CA, *tra(s, 4.36, 5.48), -0.3, 1.41, -0.1, 0.24)
            box(CA, *tra(s, 8.22, 9.42), -0.3, 1.41, -0.1, 0.24)
        box(LE, -1.2, 1.2, 0.0, 1.41, -2.4, DP - 0.45)
        lastra(CA, oriz([(x, d) for x, d in doppia([(0, W0), (3.0, -0.95), (3.95, -0.1), (5.45, -0.1), (5.45, -1.2), (3.0, -2.2), (0, -3.0)])]), 11.2, 17.4)
        lastra(PV, oriz(PEDANA), -0.30, 0.14)
        box(PV, -1.5, 1.5, -0.3, 0.285, -2.4, -1.12)
        lastra(FI, oriz([(-9.45, -2.6), (9.60, -2.6), (10.45, -14.4), (-8.75, -14.4)]), -0.3, 10.2)
        lastra(FI, oriz([(-8.75, -14.4), (10.45, -14.4), (10.95, -20.5), (5.2, -20.6), (-2.6, -21.5), (-8.45, -21.8)]), -0.3, 9.9)
        lastra(FI, oriz(pianta(*OTT)), 10.0, 19.6)
        lastra(FI, oriz(AP), -0.3, 15.0)
        for x, d, _ in VASI:
            lathe(BA, x, d, 0.0, [(0, 0.20), (0.42, 0.60), (0.9, 0.35)], 1.0, 8)
        box(FE, 4.65, 5.23, 0.0, 1.97, 0.80, 0.90)
        lathe(CA, -9.95, 0.25, -0.1, [(0, 0.24), (0.76, 0.12)], 1.0, 6)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------
def carparo(nome, seme, corsi, malta, spento=0.0, patina=0.30):
    """filari di carparo: conci lunghi e corti dal grigio al ruggine, malta chiara sottile, buchetti."""
    n, rng = 256, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    t = np.zeros((n, n, 3))
    base = np.array(kit.COLORS[nome])
    toni = np.array([(1.0, 1.0, 1.0), (0.96, 0.97, 0.98), (1.04, 1.04, 1.03), (1.01, 0.965, 0.925), (0.985, 0.935, 0.885), (0.93, 0.945, 0.96), (1.01, 0.975, 0.93)])
    giunto = np.zeros((n, n), bool)
    for c in range(corsi):
        r0, r1 = n * c // corsi, n * (c + 1) // corsi
        tagli = np.cumsum(rng.uniform(0.7, 1.4, 8))
        tagli = (tagli / tagli[-1] * n).astype(int)
        off = rng.integers(0, n)
        a = 0
        for b in tagli:
            k = toni[rng.choice(7, p=(0.26, 0.18, 0.16, 0.11, 0.07, 0.10, 0.12))] * (1 + rng.uniform(-0.05, 0.05))
            k = k * (1 - spento) + spento
            col = (np.arange(a, b) + off) % n
            t[r0:r1, col] = base * k
            giunto[r0:r1, (a + off) % n] = True
            a = b
        giunto[r0, :] = True
    t = t * (1 + miste(rng, n, (0.05, 4), (0.05, 16), (0.06, 64)) + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    q = patina * np.clip((miste(rng, n, (0.4, 4), (0.4, 16), (0.4, 64)) - 0.18) * 2.0, 0, 1)[..., None]
    t = t * (1 - q) + np.array((0.500, 0.465, 0.410)) * q  # patina grigia
    t = np.where((rng.random((n, n)) < 0.02)[..., None], t * 0.72, t)
    g = (0.75 * giunto * np.clip(0.85 + cb.macchia(rng, n, 16), 0, 1))[..., None]
    return t * (1 - g) + np.array(malta) * g


def cocciopesto(seme):
    """tetto a padiglione: battuto bruno-grigio granuloso."""
    n, rng = 256, np.random.default_rng(seme)
    t = np.array(kit.COLORS[TT]) * (1 + miste(rng, n, (0.10, 4), (0.10, 16), (0.10, 64)) + rng.uniform(-0.12, 0.12, (n, n)))[..., None]
    q = 0.5 * np.clip((miste(rng, n, (0.6, 8), (0.4, 32)) - 0.25) * 2, 0, 1)[..., None]
    return t * (1 - q) + np.array((0.600, 0.570, 0.480)) * q


def salva(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "copertino_sg_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    scultura.collisioni_inizio()(False)
    scultura.figure(), scultura.santi()
    for f in (primo_ordine, portale, finestra, secondo_ordine, nicchia_alta, volute, fastigio, tiburio, abside, fianchi, sagrato, masse):
        f()
    for s in LAT:
        nicchia_bassa(s)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((CA, FI, TZ, TT, CU, PV))
    ob["lod1_via"] = FO
    scultura.lontano_fine(ob, ID + "_lontano")
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.6, raggi=16))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("copertino_sg_", 1753, {k: rumore(v) for k, v in {LE: 0.16, VE: 0.10, BU: 0.05, FE: 0.10, BA: 0.10, OM: 0.12, FO: 0.30, AZ: 0.06, MA: 0.08, BI: 0.05}.items()})
    img[CA] = salva(CA, carparo(CA, 1, 12, (0.760, 0.690, 0.590)))
    img[FI] = salva(FI, carparo(FI, 2, 12, (0.830, 0.785, 0.700), 0.35, 0.15))
    img[LI] = salva(LI, cb.pietra(LI, 3, (0.500, 0.440, 0.365), 0.30, 0.006))
    img[CN] = salva(CN, cb.pietra(CN, 4, (0.450, 0.390, 0.315), 0.20, 0.010))
    img[RI] = salva(RI, cb.pietra(RI, 5, (0.420, 0.360, 0.285), 0.22, 0.010))
    img[PB] = salva(PB, cb.pietra(PB, 6, (0.640, 0.590, 0.510), 0.30, 0.003))
    img[CU] = salva(CU, cb.pietra(CU, 7, (0.560, 0.540, 0.480), 0.24, 0.003))
    img[TT] = salva(TT, cocciopesto(8))
    cb.PV, cb.GU = PV, TZ
    img[PV], img[TZ] = salva(PV, cb.chianche(9)), salva(TZ, cb.guaina(10))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
