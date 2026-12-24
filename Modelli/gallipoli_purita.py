"""
Santa Maria della Purità a Gallipoli (1662-1665), la chiesa bianca della confraternita dei Bastasi sulla Riviera: facciata intonacata con cornicione e
attico mistilineo di carparo, tre pannelli di maiolica, croce di ferro della Passione, portale del cortile, presbiterio rialzato e campanile a vela.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_purita.blend --python Modelli/gallipoli_purita.py [-- bozza]
    blender -b Modelli/gallipoli_purita.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme più le ortofoto (Tools/sorgenti/gallipoli_purita/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
I pannelli di maiolica sono ridisegnati qui (madonna, san_giuseppe, san_francesco): niente foto.
Unità: metri; x dall'asse della facciata (a destra di chi guarda = sud), d sporgenza verso chi guarda (0 = muro di facciata), z dal piede degli scalini.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import ribassato, salva, tondo, tufo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, lastra, nastro, solido, su_faccia  # noqa: E402

ID = "gallipoli_purita"
P_, FILE = "gpu_", "gallipoli_pu_"
IN, IA, CB, CC, CS, LE, IF, VE, VL, FE, GR, MT, TT, CT, MG, PL, RA, BZ, SC, MM, MG1, MG2 = (P_ + n for n in (
    "intonaco", "intonaco_attico", "carparo", "carparo_chiaro", "cornice", "porte", "infissi", "vetro", "vetro_fanale", "ferro", "gradini", "cancello", "lastrico", "cotto", "marmo", "pluviale",
    "rampa", "campana", "croce", "madonna", "san_giuseppe", "san_francesco"))
kit.COLORS.update({
    IN: (0.90, 0.885, 0.85), IA: (0.88, 0.85, 0.775), CB: (0.725, 0.575, 0.385), CC: (0.79, 0.66, 0.475), CS: (0.56, 0.435, 0.295), LE: (0.35, 0.155, 0.10), IF: (0.35, 0.185, 0.125),
    VE: (0.20, 0.245, 0.265), VL: (0.80, 0.78, 0.68), FE: (0.095, 0.10, 0.11), GR: (0.70, 0.635, 0.535), MT: (0.27, 0.165, 0.13), TT: (0.71, 0.685, 0.62), CT: (0.77, 0.60, 0.41), MG: (0.56, 0.575, 0.60), PL: (0.075, 0.24, 0.185),
    RA: (0.45, 0.48, 0.50), BZ: (0.12, 0.17, 0.145), SC: (0.90, 0.89, 0.86), MM: (0.86, 0.87, 0.90), MG1: (0.86, 0.87, 0.90), MG2: (0.86, 0.87, 0.90)})
kit.TILE.update({IN: 4.0, IA: 3.0, CB: 2.6, CC: 2.4, CS: 2.0, LE: 1.0, IF: 1.0, VE: 1.0, VL: 1.0, FE: 1.0, GR: 2.4, MT: 2.0, TT: 3.0, CT: 1.2, MG: 1.0, PL: 1.0, RA: 1.0, BZ: 1.0, SC: 1.0, MM: 1.0, MG1: 1.0, MG2: 1.0})
A, B = (-5.52, -8.0), (5.52, -8.0)                         # il punto del luogo sta 8 m dietro la facciata, sull'asse

FONDO = -0.60
W, LP, SP = 5.46, 1.41, 0.06                               # mezza facciata senza paraste, largo e sporgenza delle paraste d'angolo
ZM, ZC = 10.21, 11.05                                      # cima dell'intonaco e del cornicione
FN, FP = -12.70, -20.40                                    # fondo della navata e del presbiterio
xs = lambda d: W + 0.095 * d                               # la chiesa si stringe verso il fondo: fianco sud
xn = lambda d: -W - 0.085 * d                              # e fianco nord
ALTO = lambda v: 11.21 + (478.0 - v) * 0.01022
PARASTE = {1: (-1.1, -6.33, -7.33), -1: (-1.4, -6.45, -8.1)}   # dove finisce quella d'angolo, inizio e fine di quella in mezzo al fianco
ax = lambda u: (u - 642.0) * 0.01055                       # dai pixel della foto di fronte ai metri, per l'attico
az = ALTO


def specchio(p):
    return [(-x, z) for x, z in p][::-1]


# ---- facciata --------------------------------------------------------------------------------------------------------------------
PORTE = ((-2.76, -1.48), (1.49, 2.77))
FINESTRE = ((-2.58, -1.56), (1.58, 2.60))
ZS, ZP = 0.50, 3.13                                        # soglia e architrave delle porte
F0, F1 = 6.60, 8.40                                        # davanzale e cima delle finestre


def facciata():
    a = W - LP + SP
    pannelli = [(rett(-1.09, 1.09, 4.14, 6.68), -0.035)] + [(p, -0.03) for p in (gradinato(-2.60, 3.42), gradinato(1.62, 3.44))]
    solido(IN, rett(-a, a, FONDO, ZM + 0.05), [(rett(x0, x1, ZS, ZP), None) for x0, x1 in PORTE] + [(rett(x0, x1, F0, F1), None) for x0, x1 in FINESTRE] + pannelli, -0.55, 0.0)
    for s in (-1, 1):
        box(IN, *sorted((s * a, s * (W + SP))), FONDO, ZM + 0.05, -0.10, SP)
    for x0, x1 in PORTE:
        porta(x0, x1)
    for x0, x1 in FINESTRE:
        finestra(x0, x1)
    maiolica(MM, rett(-1.09, 1.09, 4.14, 6.68), -0.030)
    maiolica(MG1, gradinato(-2.60, 3.42), -0.025)
    maiolica(MG2, gradinato(1.62, 3.44), -0.025)
    # cornicione: gira sulle paraste e sui due fianchi fino al presbiterio
    def giro(x, s):
        a, b, c = PARASTE[s]
        return [(x(a) + s * SP, a), (x(a), a), (x(b), b), (x(b) + s * SP, b), (x(c) + s * SP, c), (x(c), c), (x(FN), FN)]
    pl = giro(xn, -1)[::-1] + [(-W - SP, SP), (-a, SP), (-a, 0.0), (a, 0.0), (a, SP), (W + SP, SP)] + giro(xs, 1)
    corsa(CB, pl, [(0.015, ZM), (0.015, 10.42), (0.045, 10.435), (0.045, 10.475), (0.010, 10.49), (0.010, 10.76)], -0.30)
    corsa(CC, pl, [(0.010, 10.745), (0.055, 10.76), (0.055, 10.80), (0.105, 10.835), (0.130, 10.875), (0.215, 10.885)], -0.30)
    corsa(CS, pl, [(0.215, 10.880), (0.225, 10.915), (0.300, 10.945), (0.330, 10.985), (0.345, 10.99), (0.345, 11.035), (0.0, 11.075)], -0.30)


def gradinato(x, z):
    """sagoma dei due pannelli piccoli: cinque piastrelle per cinque, più tre per due in cima."""
    q = 0.196
    return [(x, z), (x + 5 * q, z), (x + 5 * q, z + 5 * q), (x + 4 * q, z + 5 * q), (x + 4 * q, z + 7 * q), (x + q, z + 7 * q), (x + q, z + 5 * q), (x, z + 5 * q)]


def maiolica(mat, bordo, d):
    kit.add(mat, [kit.P(x, z, d) for x, z in bordo], [list(range(len(bordo)))])


def porta(x0, x1):
    """due battenti con tre specchi l'uno, in fondo a uno sguancio di 30 cm."""
    m, d = (x0 + x1) / 2, -0.32
    box(LE, x0 - 0.02, x1 + 0.02, ZS, ZP + 0.02, d - 0.06, d)
    box(GR, x0 + 0.002, x1 - 0.002, ZS - 0.10, ZS + 0.015, -0.42, 0.012)
    for a, b in ((x0 + 0.03, m - 0.008), (m + 0.008, x1 - 0.03)):
        for k in range(3):
            z0, z1 = ZS + 0.05 + k * 0.855, ZS + 0.05 + k * 0.855 + 0.80
            r, e = rett(a + 0.09, b - 0.09, z0 + 0.09, z1 - 0.06), rett(a + 0.135, b - 0.135, z0 + 0.135, z1 - 0.105)
            anello(LE, r, rett(a, b, z0 - 0.03, z1 + 0.025), [(0, d), (0, d + 0.05), (1, d + 0.05), (1, d)])
            anello(LE, e, r, [(0, d), (0, d + 0.022), (1, d + 0.004), (1, d)])
            prisma(LE, e, d, d + 0.022)
    box(LE, m - 0.022, m + 0.022, ZS + 0.02, ZP, d, d + 0.07)
    lathe(FE, m + 0.075, d + 0.055, 1.52, [(-0.022, 0.012), (0.0, 0.024), (0.022, 0.012)], seg=6)


def finestra(x0, x1, d=-0.26):
    """telaio di legno a dieci riquadri, col vetro scuro."""
    box(VE, x0 - 0.02, x1 + 0.02, F0 - 0.02, F1 + 0.02, d - 0.05, d - 0.02)
    anello(IF, rett(x0 + 0.06, x1 - 0.06, F0 + 0.06, F1 - 0.06), rett(x0 - 0.01, x1 + 0.01, F0 - 0.01, F1 + 0.01), [(0, d - 0.03), (0, d + 0.03), (1, d + 0.03), (1, d - 0.03)])
    m = (x0 + x1) / 2
    box(IF, m - 0.045, m + 0.045, F0 + 0.05, F1 - 0.05, d - 0.03, d + 0.026)
    for k in range(1, 5):
        z = F0 + (F1 - F0) * k / 5
        for a, b in ((x0 + 0.05, m - 0.045), (m + 0.045, x1 - 0.05)):
            box(IF, a, b, z - 0.028, z + 0.028, d - 0.03, d + 0.02)


# ---- attico ------------------------------------------------------------------------------------------------------------------------
SOPRA = [(264, 329), (282, 323.6), (300, 323), (312, 329), (321, 341), (330, 348.5), (348, 353), (378, 354.5), (410, 354.8), (438.7, 354), (460, 351), (477.7, 346.9), (497, 342), (516.7, 332), (536, 317.6), (549, 303),
         (562, 285), (575, 265.6), (586, 246)]             # bordo alto della voluta e della curva, in pixel della foto di fronte
LARGO = 0.182                                              # fascia di carparo che segue la curva
DA, DB = -0.04, -0.44                                      # davanti e dietro del muro d'attico


def attico():
    n = len(SOPRA)
    mezzo = []
    for i, (u, v) in enumerate(SOPRA[3:], 3):              # linea di mezzo della fascia: il bordo alto spostato in dentro
        (a, b), (c, e) = SOPRA[i - 1], SOPRA[min(i + 1, n - 1)]
        q = math.hypot(c - a, e - b)
        mezzo.append((ax(u) - (e - b) / q * LARGO / 2 * -1 * -1, az(v) - (c - a) / q * LARGO / 2))
    alto = [(x, z - 0.02) for x, z in mezzo]
    for s in (-1, 1):
        g = (lambda p: p) if s < 0 else specchio
        bordo = [(-3.75, 11.0), (0.0, 11.0), (0.0, alto[-1][1])] + alto[::-1] + [(-3.75, alto[0][1])]
        solido(IA, g(bordo), [], DB, DA)
        linea = g(mezzo)
        nastro(CC, linea, LARGO, DB - 0.05, DA + 0.075)
        nastro(CB, [(x, z + 0.052) for x, z in linea], LARGO * 0.46, DB - 0.09, DA + 0.125)
        voluta(s)
        pilastrino(s)
        # toppe di carparo a vista ai piedi della curva
        r = 0.45
        c = [(ax(307.5) + r * math.cos(t), 11.03 + (az(429.5) - 11.03) * math.sin(t)) for t in (math.pi / 2 * k / 6 for k in range(7))]
        prisma(CB, g([(ax(307.5), 11.03)] + c), DA - 0.03, DA + 0.012)
    pilone()


def voluta(s):
    """il ricciolo grande sul suo dado, con la foglia che si stacca dalla curva."""
    c, z = ax(280.5), az(363)
    solido(CC, [(s * x, y) for x, y in tondo(c, z, 0.33, 20)][::-s], [], DB, DA + 0.05)
    chiocciola(CB, s * c, z, 0.385, DA, DA + 0.145, -s, 2.1, 0.17)
    lathe(CB, s * c, DA + 0.05, z - 0.05, [(0.0, 0.03), (0.05, 0.07), (0.10, 0.03)], seg=8)
    x0, x1 = sorted((s * ax(241.5), s * ax(306)))
    box(CC, x0, x1, 11.0, az(424), DB, DA + 0.06)
    pl = [(x0, DB + 0.05), (x0, DA + 0.06), (x1, DA + 0.06), (x1, DB + 0.05)]
    corsa(CB, pl, [(0.0, az(424)), (0.035, az(423)), (0.035, az(419)), (0.0, az(416)), (0.0, az(405)), (0.05, az(400)), (0.05, az(395.5)), (0.0, az(393))], -0.1)
    foglia = [(ax(u), az(v)) for u, v in ((322, 347), (330, 343.5), (348, 341.5), (360, 338), (371, 334.5))]
    nastro(CC, foglia if s < 0 else specchio(foglia), [0.10, 0.09, 0.08, 0.07, 0.06][::-s], DB + 0.08, DA + 0.05)
    punta = [(ax(u), az(v)) for u, v in ((348, 348), (362, 346.5), (376, 341), (380.5, 333))]
    nastro(CC, punta if s < 0 else specchio(punta), [0.10, 0.11, 0.09, 0.05][::-s], DB + 0.10, DA + 0.03)


def pilastrino(s):
    """dado d'angolo con lo specchio intonacato, cornice e pinnacolo coi quattro ricci."""
    x0, x1 = sorted((s * ax(133.5), s * ax(241.5)))
    d0, d1 = -0.66, 0.045
    c, m = (x0 + x1) / 2, (d0 + d1) / 2
    box(CC, x0, x1, 11.0, az(346), d0, d1)
    giro = lambda e: [(x0 - e, m), (x0 - e, d1 + e), (x1 + e, d1 + e), (x1 + e, d0 - e), (x0 - e, d0 - e), (x0 - e, m)]
    corsa(CB, giro(0.0), [(0.085, 11.03), (0.085, az(458)), (0.055, az(455)), (0.085, az(452)), (0.075, az(448)), (0.0, az(444))], -0.1)
    corsa(CB, giro(0.0), [(0.0, az(349)), (0.025, az(346)), (0.03, az(340)), (0.075, az(333)), (0.10, az(327)), (0.10, az(322)), (0.0, az(318))], -0.1)
    box(CB, x0 + 0.01, x1 - 0.01, az(323), az(310), d0 + 0.01, d1 - 0.01)
    box(CC, x0 + 0.09, x1 - 0.09, az(312), az(302) + 0.07, d0 + 0.09, d1 - 0.09)
    # specchio con gli angoli smussati, davanti e sul fianco esterno
    sm = lambda a, b, z0, z1, r: [(a + r, z0), (b - r, z0), (b, z0 + r), (b, z1 - r * 0.9), (b - r * 0.5, z1 - r * 0.8), (b - r * 0.5, z1), (a + r * 0.5, z1), (a + r * 0.5, z1 - r * 0.8), (a, z1 - r * 0.9), (a, z0 + r)]
    prisma(IA, sm(x0 + 0.14, x1 - 0.12, az(436), az(358.5), 0.12), d1 - 0.03, d1 + 0.012)
    p, q = ((x0, d0), (x0, d1)) if s < 0 else ((x1, d1), (x1, d0))
    w, base = su_faccia(p, q)
    prisma(IA, sm(-w + 0.11, w - 0.11, az(436), az(358.5), 0.10), -0.03, 0.012)
    kit.frame[:] = base
    # pinnacolo: guglia quadra che si allarga in quattro ricci
    zb = az(302) + 0.07
    prof = [(0.0, 0.27), (0.10, 0.25), (0.16, 0.17), (0.40, 0.155), (0.52, 0.125), (0.66, 0.105), (0.86, 0.085), (1.02, 0.065), (1.045, 0.085), (1.07, 0.085), (1.12, 0.02)]
    v, n = [], len(prof)
    for h, r in prof:
        v += [kit.P(c + a * r, zb + h, m + b * r) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    kit.add(CC, v, [[3, 2, 1, 0], [4 * n - 4 + i for i in range(4)]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(n - 1) for i in range(4)])
    for p, q in (((c - 1, m), (c + 1, m)), ((c, m + 1), (c, m - 1))):       # due lastre in croce, coi ricci ai capi
        w, base = su_faccia(p, q)
        for t in (-1, 1):
            costa = [(t * x, zb + z) for x, z in ((0.085, 0.98), (0.10, 0.72), (0.145, 0.50), (0.215, 0.36), (0.285, 0.27))]
            nastro(CB, costa, [0.05, 0.06, 0.07, 0.08, 0.07], -0.075, 0.075)
            prisma(CB, [(t * x, zb + z) for x, z in tondo(0.245, 0.225, 0.095, 10)][::t], -0.105, 0.105)
            prisma(CC, [(t * x, zb + z) for x, z in tondo(0.245, 0.225, 0.045, 8)][::t], -0.125, 0.125)
            nastro(CB, [(t * x, zb + z) for x, z in ((0.13, 0.15), (0.19, 0.09), (0.27, 0.03))], 0.07, -0.13, 0.13)
        kit.frame[:] = base


def pilone():
    """pilastro centrale di conci consumati, col capitello a riccioli e la croce di marmo."""
    x0, x1 = ax(605.4), ax(684)
    d = 0.13
    az = lambda v: ALTO(v) - 0.14      # le quote della foto valgono per il piano dell'attico: qui si è più avanti
    box(CC, ax(593), ax(700), 11.0, az(222), DB - 0.10, DA + 0.075)
    box(CB, x0, x1, 11.0, az(222), DB - 0.05, d)
    rnd, z, k = random.Random(5), 11.10, 0
    while z < az(232):                                     # qualche concio più sporgente degli altri
        h = rnd.uniform(0.17, 0.25)
        t = x0 + (x1 - x0) * rnd.choice((0.35, 0.5, 0.65))
        for a, b in ((x0, t), (t, x1)):
            if rnd.random() < 0.55:
                box(CB, a + 0.012, b - 0.012, z + 0.012, min(z + h, az(224)) - 0.012, d - 0.02, d + rnd.uniform(0.012, 0.03))
        z, k = z + h, k + 1
    for s in (-1, 1):                                      # patta intonacata ai piedi e spalle coi riccioli
        r = [(ax(642) + s * x, z) for x, z in [(0.44, 11.0), (0.97, 11.0)] + [(0.52 + 0.46 * math.cos(t), 11.12 + 0.50 * math.sin(t)) for t in (math.pi / 2 * k / 6 for k in range(1, 7))] + [(0.44, 11.62)]]
        prisma(CC, r[::s], DA - 0.03, DA + 0.03)
        q = [(0.40, az(262)), (0.62, az(262)), (0.70, az(232)), (0.82, az(222)), (0.40, az(222))]
        prisma(CC, [(s * a, b) for a, b in q][::s], DB, DA + 0.10)
        chiocciola(CB, s * 0.775, az(245), 0.155, DB - 0.02, DA + 0.17, -s, 1.4, 0.30)
        box(CB, *sorted((s * 0.40, s * 0.84)), az(236), az(221), DB - 0.02, DA + 0.15)
        nastro(CC, [(s * a, b) for a, b in ((0.42, az(206)), (0.58, az(208)), (0.72, az(207)), (0.80, az(203)))], [0.10, 0.09, 0.08, 0.06], DB + 0.04, DA + 0.08)
        chiocciola(CC, s * 0.765, az(207), 0.085, DB + 0.02, DA + 0.10, -s, 1.2, 0.34)
    giro = lambda a, b, e, f: [(a, (e + f) / 2), (a, f), (b, f), (b, e), (a, e), (a, (e + f) / 2)]
    corsa(CB, giro(-0.80, 0.80, DB - 0.02, DA + 0.10), [(0.0, az(223)), (0.05, az(221)), (0.09, az(217)), (0.09, az(213.5)), (0.0, az(211))], -0.1)
    corsa(CB, giro(x0, x1, DB - 0.05, d), [(0.0, az(224)), (0.05, az(220)), (0.08, az(215)), (0.08, az(208.5)), (0.0, az(206))], -0.1)
    box(CC, x0 + 0.01, x1 - 0.01, az(212), az(184), DB - 0.04, d - 0.01)
    corsa(CS, giro(x0, x1, DB - 0.05, d), [(0.0, az(188)), (0.03, az(185)), (0.05, az(179)), (0.085, az(175)), (0.085, az(168.5)), (0.0, az(167))], -0.1)
    box(CS, x0, x1, az(172), az(167.5), DB - 0.05, d)
    m = -0.16
    zc = az(168)
    box(SC, 0.045 - 0.055, 0.045 + 0.055, zc, ALTO(109), m - 0.045, m + 0.045)
    box(SC, 0.045 - 0.27, 0.045 + 0.27, ALTO(138), ALTO(127.5), m - 0.045, m + 0.045)


# ---- fianchi, tetto, presbiterio ------------------------------------------------------------------------------------------------------
def fianco(s):
    """fianco della navata con le due paraste e il nicchione ad arco. s = 1 sud, -1 nord."""
    x = xs if s > 0 else xn
    p, q = ((x(0.0), 0.0), (x(FN), FN)) if s > 0 else ((x(FN), FN), (x(0.0), 0.0))
    w, base = su_faccia(p, q)
    u = lambda d: s * (-w + 2 * w * d / FN)                # dalla sporgenza di facciata alla x di questa faccia
    c, r, z0, zi = u(-4.30), 0.69, 7.25, 9.32
    arco = [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))]
    solido(IN, rett(*sorted((u(-0.25), u(FN))), FONDO, ZM + 0.05), [([(c - r, z0), (c + r, z0)] + arco, -0.80)], -0.95, 0.0)
    for a, b in ((0.0, PARASTE[s][0]), PARASTE[s][1:]):
        box(IN, *sorted((u(a), u(b))), FONDO, ZM + 0.05, -0.1, SP)
    v = [kit.P(a, z, d) for a in (c - r, c + r) for z, d in ((z0, 0.004), (z0 + 0.45, -0.80), (z0 - 0.02, -0.80), (z0 - 0.02, 0.004))]
    kit.add(CT, v, [[0, 4, 5, 1], [3, 2, 6, 7], [0, 3, 7, 4], [0, 1, 2, 3], [4, 7, 6, 5]])          # davanzale di cotto in pendenza
    a = u(-7.62 if s > 0 else -9.6)                        # pluviale verde con la vaschetta
    tube(PL, (a, 5.0, 0.09), (a, 10.0, 0.09), 0.055, seg=6)
    lathe(PL, a, 0.10, 9.95, [(0.0, 0.06), (0.10, 0.09), (0.22, 0.15), (0.26, 0.15)], seg=4)
    kit.frame[:] = base


def lunetta(c, z0, h):
    """finestrone a mezza luna in fondo a un arcone ribassato (piano di lavoro sulla parete)."""
    d = -h
    sag = [(c - 1.08, 11.47), (c + 1.08, 11.47), (c + 1.08, 11.87), (c + 0.24, 12.55), (c - 0.24, 12.55), (c - 1.08, 11.87)]
    prisma(VE, sag, d - 0.03, d + 0.012)
    den = [(c - 0.99, 11.56), (c + 0.99, 11.56), (c + 0.99, 11.83), (c + 0.20, 12.46), (c - 0.20, 12.46), (c - 0.99, 11.83)]
    anello(LE, den, sag, [(0, d), (0, d + 0.06), (1, d + 0.06), (1, d)])
    box(LE, c - 0.05, c + 0.05, 11.5, 12.5, d, d + 0.055)
    for z, m in ((11.83, 0.98), (12.12, 0.64)):
        box(LE, c - m, c + m, z - 0.025, z + 0.025, d, d + 0.045)
    for k in (-0.62, -0.32, 0.32, 0.62):
        box(LE, c + k - 0.022, c + k + 0.022, 11.5, 12.38 if abs(k) < 0.5 else 12.14, d, d + 0.045)


def presbiterio():
    """corpo rialzato dietro la navata, un arcone per lato con la finestra a mezza luna."""
    x0, x1, zt = -5.28, 3.52, 13.52
    facce = (((x0, FN), (x1, FN), -0.62), ((x1, FN), (x1, FP), None), ((x1, FP), (x0, FP), 1), ((x0, FP), (x0, FN), None))
    for p, q, c in facce:
        w, base = su_faccia(p, q)
        c = c - (x0 + x1) / 2 if c == -0.62 else c
        if c == 1:
            solido(IN, rett(-w, w, FONDO, zt), [], -0.6, 0.0)
        else:
            c = c if c is not None else (w - 4.45 if p[0] == x1 else -w + 4.45) * -1
            solido(IN, rett(-w, w, FONDO, zt), [(ribassato(c - 1.39, c + 1.39, 10.9, 12.38, 13.0, 12), -0.40)], -0.6, 0.0)
            lunetta(c, 10.9, 0.40)
        corsa(IN, [(-w, 0.0), (w, 0.0)], [(0.0, zt - 0.02), (0.035, zt), (0.035, zt + 0.07), (0.0, zt + 0.09)], -0.45)
        kit.frame[:] = base
    box(TT, x0 + 0.4, x1 - 0.4, zt - 0.3, zt - 0.04, FP + 0.4, FN - 0.4)
    tube(PL, (-3.62, 11.0, FN + 0.07), (-3.62, 13.1, FN + 0.07), 0.05, seg=6)
    lastra(TT, [(xn(-0.3) + 0.2, -0.3), (xs(-0.3) - 0.2, -0.3), (xs(FN) - 0.2, FN), (xn(FN) + 0.2, FN)][::-1], 10.4, 10.99)
    a, b = (xs(-0.6) - 0.95, -0.6), (xs(FN) - 0.95, FN)    # cordolo sul tetto, lungo il fianco sud
    lastra(TT, [a, (a[0] + 0.14, a[1]), (b[0] + 0.14, b[1]), b][::-1], 10.9, 11.13)


# ---- campanile a vela -------------------------------------------------------------------------------------------------------------------
def campanile():
    d0, d1, c = -9.80, -9.30, 6.17
    h = 1.36
    archi = []
    for m in (c - 0.56, c + 0.62):
        r = 0.36
        archi.append(([(m - r, 10.45), (m + r, 10.45)] + [(m + r * math.cos(t), 11.88 + r * 0.95 * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))], None))
    solido(IN, rett(c - h, c + h, 6.0, 12.62), archi, d0, d1)
    for x0, x1 in ((c - h, c - h + 0.40), (c - 0.17, c + 0.23), (c + h - 0.40, c + h)):
        for e0, e1, q in ((d1 - 0.05, d1 + 0.06, 1), (d0 - 0.06, d0 + 0.05, -1)):
            box(IN, x0, x1, 7.4, 11.92, e0, e1)
            box(IN, x0 - 0.05, x1 + 0.05, 11.90, 11.98, *sorted((e0 if q > 0 else e0 - 0.05, e1 + 0.05 if q > 0 else e1)))
            box(IN, x0 - 0.09, x1 + 0.09, 11.98, 12.10, *sorted((e0 if q > 0 else e0 - 0.09, e1 + 0.09 if q > 0 else e1)))
    for m in (c - 0.56, c + 0.62):
        for s in (-1, 1):
            box(IN, *sorted((m + s * 0.36, m + s * 0.27)), 11.78, 11.90, d0 - 0.01, d1 + 0.01)
    m = (d0 + d1) / 2
    pl = [(c - h, m), (c - h, d1), (c + h, d1), (c + h, d0), (c - h, d0), (c - h, m)]
    corsa(IN, pl, [(0.0, 12.18), (0.05, 12.20), (0.05, 12.27), (0.0, 12.30)], -0.1)
    corsa(IN, pl, [(0.0, 12.54), (0.06, 12.57), (0.09, 12.64), (0.20, 12.70), (0.24, 12.75), (0.24, 12.80), (0.0, 12.84)], -0.1)
    f = [(4.91, 12.82), (4.93, 13.07), (4.99, 13.26), (5.09, 13.35), (5.24, 13.36), (5.36, 13.29), (5.46, 13.22), (5.60, 13.31), (5.70, 13.45), (5.73, 13.60), (5.86, 13.66), (5.95, 13.77), (6.10, 13.83), (6.25, 13.84), (6.40, 13.80),
         (6.52, 13.68), (6.66, 13.62), (6.74, 13.50), (6.82, 13.36), (6.95, 13.25), (7.05, 13.33), (7.20, 13.38), (7.36, 13.36), (7.49, 13.26), (7.55, 13.08), (7.56, 12.82)]
    f = [(x - 0.06, z) for x, z in f]
    prisma(IN, [f[0], f[-1]] + f[1:-1][::-1], m - 0.17, m + 0.17)
    box(CB, c - 0.09 - 0.045, c - 0.09 + 0.045, 13.78, 14.27, m - 0.04, m + 0.04)
    box(CB, c - 0.09 - 0.18, c - 0.09 + 0.18, 14.0, 14.09, m - 0.04, m + 0.04)
    for x in (c - 0.56, c + 0.62):
        lathe(BZ, x, m, 11.0, [(0.0, 0.235), (0.03, 0.24), (0.09, 0.19), (0.26, 0.14), (0.40, 0.125), (0.47, 0.08), (0.50, 0.02)], seg=12)
        tube(FE, (x - 0.37, 11.58, m), (x + 0.37, 11.58, m), 0.03, seg=6)
        for k in (-0.05, 0.05):
            box(FE, x + k - 0.012, x + k + 0.012, 11.46, 11.70, m - 0.03, m + 0.03)


# ---- portale del cortile ---------------------------------------------------------------------------------------------------------------------
XP, RP, ZI = 7.37, 0.95, 2.62                              # asse, raggio e imposta dell'arco


def portale():
    x0, x1 = 5.40, 9.20
    arco = [(XP + RP * math.cos(t), ZI + RP * math.sin(t)) for t in (math.pi * k / 16 for k in range(17))]
    solido(CB, [(x0, FONDO), (XP - RP, FONDO), (XP - RP, ZI)] + arco[::-1][1:-1] + [(XP + RP, ZI), (XP + RP, FONDO), (x1, FONDO), (x1, 4.80), (x0, 4.80)], [], -0.50, 0.0)
    for k in range(13):                                    # conci dell'arco, appena staccati l'uno dall'altro
        t = [math.pi * (k + e) / 13 for e in (0.02, 0.98)]
        prisma(CC, [(XP + q * math.cos(a), ZI + q * math.sin(a)) for q, a in ((RP, t[0]), (RP + 0.27, t[0]), (RP + 0.27, t[1]), (RP, t[1]))], -0.03, 0.022)
    for s in (-1, 1):                                      # piedritti con l'imposta
        a = XP + s * RP
        box(CC, *sorted((a, a + s * 0.27)), 0.0, ZI - 0.20, -0.03, 0.024)
        pl = [(a - s * 0.0, -0.30), (a, 0.024), (a + s * 0.27, 0.024), (a + s * 0.27, -0.02)]
        corsa(CC, pl if s > 0 else pl[::-1], [(0.0, ZI - 0.21), (0.03, ZI - 0.19), (0.035, ZI - 0.13), (0.07, ZI - 0.07), (0.07, ZI - 0.01), (0.0, ZI)], -0.05)
    # due battenti di lamiera, con la traversa
    prisma(MT, [(XP - RP - 0.02, 0.05), (XP + RP + 0.02, 0.05), (XP + RP + 0.02, ZI)] + arco[1:-1] + [(XP - RP - 0.02, ZI)], -0.40, -0.34)
    for a, b in ((XP - RP, XP - 0.015), (XP + 0.015, XP + RP)):
        anello(MT, rett(a + 0.06, b - 0.06, 0.13, 1.86), rett(a, b, 0.07, 1.92), [(0, -0.35), (0, -0.32), (1, -0.32), (1, -0.35)])
        box(MT, a, b, 1.95, 2.01, -0.35, -0.32)
    box(MT, XP - 0.03, XP + 0.03, 0.07, ZI + RP - 0.02, -0.35, -0.305)
    # lesene coi capitelli bianchi: quella di destra larga, quella di sinistra mezza murata nella chiesa
    for a, b, q in ((5.62, 6.12, 0.05), (8.62, 9.20, 0.08)):
        box(CB, a, b, FONDO, 3.30, -0.05, q)
        box(CC, a - 0.03, b + 0.03, 0.0, 0.32, -0.05, q + 0.03)
        capitello(a, b, q)
        box(CB, a, b, 3.76, 4.55, -0.05, q)
    corsa(CC, [(5.62, -0.02), (5.62, 0.05), (6.12, 0.05), (6.12, 0.0), (8.62, 0.0), (8.62, 0.08), (9.20, 0.08), (9.20, -0.5)], [(0.02, 3.78), (0.02, 3.90), (0.045, 3.91), (0.045, 4.02), (0.085, 4.06), (0.085, 4.10), (0.0, 4.12)], -0.05)
    pl = [(5.52, -0.02), (5.52, 0.08), (6.16, 0.08), (6.16, 0.0), (8.05, 0.0), (8.05, 0.10), (9.20, 0.10), (9.20, -0.80)]
    corsa(CC, pl, [(0.0, 4.48), (0.04, 4.50), (0.05, 4.55), (0.10, 4.59), (0.15, 4.62)], -0.06)
    corsa(CS, pl, [(0.15, 4.615), (0.24, 4.66), (0.30, 4.70), (0.32, 4.72), (0.32, 4.82), (0.0, 4.93)], -0.06)
    box(CB, 5.45, 9.20, 4.4, 4.92, -0.50, 0.0)
    # muro del cortile: parapetto bianco sopra il portale e fianco verso la casa accanto
    xe, zt, df = 9.20, 6.28, -2.95
    box(IN, 5.30, xe, 4.85, zt, -0.30, 0.0)
    box(CC, 5.30, xe + 0.02, zt, zt + 0.045, -0.32, 0.02)
    box(IA, xe - 0.30, xe - 0.002, FONDO, 6.12, df, -0.30)
    box(IA, xe - 0.30, xe - 0.003, FONDO, zt, -0.50, -0.001)
    box(CC, xe - 0.32, xe + 0.02, 6.12, 6.165, df, -0.30)
    lastra(TT, [(xs(-0.4) - 0.1, -0.4), (xe - 0.05, -0.4), (xe - 0.05, -8.1), (xs(-8.1) - 0.1, -8.1)][::-1], 4.7, 5.02)
    fanale(8.95, 5.30)


def capitello(a, b, q):
    """capitello imbiancato: campana di foglie dritte, abaco, due riccioli."""
    m, h = (a + b) / 2, (b - a) / 2
    box(IN, a + 0.01, b - 0.01, 3.28, 3.52, -0.05, q + 0.02)
    corsa(IN, [(a, -0.02), (a, q), (b, q), (b, -0.02)], [(0.02, 3.50), (0.04, 3.56), (0.10, 3.64), (0.17, 3.69)], -0.05)
    corsa(IN, [(a, -0.02), (a, q), (b, q), (b, -0.02)], [(0.17, 3.68), (0.20, 3.70), (0.20, 3.76), (0.0, 3.78)], -0.05)
    n = 7 if h > 0.27 else 6
    for k in range(n):
        x = a - 0.05 + (b - a + 0.10) * (k + 0.5) / n
        v = [kit.P(x + e, z, d) for z, d, r in ((3.50, q + 0.02, 0.030), (3.60, q + 0.085, 0.040), (3.68, q + 0.185, 0.030)) for e in (-r, r)] + [kit.P(x, z, d) for z, d in ((3.50, q + 0.045), (3.60, q + 0.125), (3.66, q + 0.215))]
        kit.add(IN, v, [[0, 6, 7, 2], [6, 1, 3, 7], [2, 7, 8, 4], [7, 3, 5, 8]])
    for s, x in ((-1, a - 0.10), (1, b + 0.10)):
        prisma(IN, tondo(x, 3.615, 0.085, 10), -0.02, q + 0.20)


def fanale(x, z):
    """lampione a mensola: braccio di ferro battuto e lanterna a quattro vetri."""
    box(FE, x - 0.03, x + 0.03, z - 0.25, z + 0.30, 0.0, 0.03)
    tube(FE, (x, z + 0.20, 0.02), (x, z + 0.05, 1.05), 0.018, seg=5)
    tube(FE, (x, z - 0.18, 0.02), (x, z + 0.02, 0.75), 0.014, seg=5)
    for k in range(6):
        t = [math.pi * 1.5 * (k + e) / 6 for e in (0, 1)]
        tube(FE, (x, z + 0.02 + 0.09 * math.sin(t[0]), 0.36 + 0.09 * math.cos(t[0])), (x, z + 0.02 + 0.09 * math.sin(t[1]), 0.36 + 0.09 * math.cos(t[1])), 0.011, seg=4)
    d, zb = 1.05, z + 0.05
    lathe(FE, x, d, zb, [(0.0, 0.02), (0.05, 0.05), (0.10, 0.03), (0.14, 0.12), (0.17, 0.12)], seg=4)
    lathe(VL, x, d, zb, [(0.17, 0.115), (0.50, 0.205)], seg=4)
    for k in range(4):
        t = math.pi / 2 * k
        tube(FE, (x + 0.125 * math.cos(t), zb + 0.16, d + 0.125 * math.sin(t)), (x + 0.215 * math.cos(t), zb + 0.51, d + 0.215 * math.sin(t)), 0.012, seg=4)
    lathe(FE, x, d, zb, [(0.50, 0.27), (0.53, 0.27), (0.66, 0.13), (0.70, 0.13), (0.76, 0.07), (0.80, 0.03), (0.86, 0.035), (0.90, 0.0)], seg=4)


# ---- sagrato: scalini, rampa, croce della Passione, recinto delle croci ------------------------------------------------------------------------
def sagrato():
    for z, d, a0, a1, b0, b1 in ((0.47, 1.36, -3.20, -3.20, 3.40, 3.74), (0.31, 1.73, -3.36, -3.20, 3.75, 4.10), (0.155, 2.10, -3.72, -3.40, 4.00, 4.40)):
        lastra(GR, [(a1, -0.05), (a1, d - 0.36), (a0, d), (b0, d), (b1, d - 0.36), (b1, -0.05)] if a0 == a1 else [(a1, -0.05), (a1, d - 0.4), (a0, d - 0.30), (a0, d), (b0, d), (b1, d - 0.36), (b1, -0.05)], FONDO, z)
        lastra(GR, [(a0, d - 0.30), (a0, d + 0.03), (b0 + 0.01, d + 0.03), (b1 + 0.03, d - 0.36), (b1 - 0.25, d - 0.36), (b0 - 0.1, d - 0.30)], z - 0.045, z + 0.004)
    # rampa di lamiera col corrimano
    v = [kit.P(x, z, d) for d in (0.02, 1.12) for x, z in ((-5.25, FONDO), (-3.20, FONDO), (-3.20, 0.465), (-5.25, 0.02))]
    kit.add(RA, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    p = [(-5.18, 0.0), (-5.18, 1.02), (-3.92, 1.32), (-3.80, 1.28), (-3.80, 0.30)]
    for a, b in zip(p, p[1:]):
        tube(FE, (*a, 1.08), (*b, 1.08), 0.022, seg=6)
    tube(FE, (-5.18, 0.52, 1.08), (-3.80, 0.82, 1.08), 0.012, seg=5)
    croce_passione()
    # cortiletto murato a sinistra, coi due crocioni neri
    a, b, dv, zt = -6.98, -W - SP, -0.34, 0.92
    box(IN, a, b, FONDO, zt, dv - 0.22, dv)
    box(IN, a, a + 0.22, FONDO, zt, -2.55, dv - 0.22)
    box(GR, a - 0.03, b, zt, zt + 0.05, dv - 0.25, dv + 0.03)
    box(GR, a - 0.03, a + 0.25, zt, zt + 0.05, -2.55, dv - 0.25)
    box(CT, a + 0.2, b, FONDO, 0.70, -2.55, dv - 0.2)
    ringhiera((a + 0.10, dv - 0.10), (b - 0.05, dv - 0.10), zt + 0.05, 1.0, 11, True)
    for x, z in ((-6.52, 2.30), (-5.90, 2.55)):
        box(FE, x - 0.045, x + 0.045, 0.6, z, -1.24, -1.18)
        box(FE, x - 0.33, x + 0.33, z - 0.40, z - 0.31, -1.235, -1.185)


def ringhiera(p, q, z, h, n, punte=False):
    """ferri dritti fra due correnti, da p a q in pianta."""
    ln = math.dist(p, q)
    for e, r in ((0.07, 0.014), (h - (0.12 if punte else 0.0), 0.017)):
        tube(FE, (p[0], z + e, p[1]), (q[0], z + e, q[1]), r, seg=4)
    for k in range(n + 1):
        x, d = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
        tube(FE, (x, z, d), (x, z + h, d), 0.0105, seg=4)
        if punte:
            lathe(FE, x, d, z + h - 0.05, [(0.0, 0.01), (0.05, 0.03), (0.13, 0.0)], seg=4)
    return ln


def croce_passione():
    """croce di ferro a traliccio coi simboli della Passione, sul basamento a gradoni dentro la ringhiera."""
    x0, x1, dv, z0 = 3.98, 6.02, 1.30, 0.30
    lastra(IN, [(x0, -0.05), (x0, dv), (x1, dv), (x1, -0.05)], FONDO, z0)
    lastra(GR, [(x0 - 0.02, -0.05), (x0 - 0.02, dv + 0.02), (x1 + 0.02, dv + 0.02), (x1 + 0.02, -0.05)], z0, z0 + 0.045)
    lastra(GR, [(4.30, dv - 0.1), (4.30, dv + 0.42), (x1 + 0.10, dv + 0.42), (x1 + 0.10, dv - 0.1)], FONDO, 0.13)
    z0 += 0.045
    for p, q, n in (((x0 + 0.05, 0.04), (x0 + 0.05, dv - 0.05), 9), ((x0 + 0.05, dv - 0.05), (x1 - 0.05, dv - 0.05), 15), ((x1 - 0.05, dv - 0.05), (x1 - 0.05, 0.04), 9)):
        ringhiera(p, q, z0, 0.85, n)
    c, m = 4.98, 0.46
    a, b, e0, e1 = c - 0.525, c + 0.525, 0.0, 0.92
    box(IN, a, b, z0, 1.42, e0 - 0.05, e1)
    pl = [(a, e0), (a, e1), (b, e1), (b, e0)]
    corsa(IN, pl, [(0.06, z0), (0.05, z0 + 0.10), (0.0, z0 + 0.22)], -0.1)
    corsa(IN, pl, [(0.0, 1.40), (0.035, 1.42), (0.035, 1.49), (0.0, 1.52), (-0.03, 1.58), (-0.08, 1.64), (-0.13, 1.67), (-0.13, 1.76), (-0.18, 1.80), (-0.24, 1.86), (-0.27, 1.94), (-0.27, 2.22)], -0.46)
    box(IN, a + 0.27, b - 0.27, 1.5, 2.22, e0 + 0.10, e1 - 0.27)
    prisma(MG, [(c - 0.38, 0.62), (c + 0.38, 0.62), (c + 0.38, 1.28), (c + 0.32, 1.28), (c + 0.32, 1.33), (c - 0.32, 1.33), (c - 0.32, 1.28), (c - 0.38, 1.28)], e1 - 0.02, e1 + 0.025)
    c, d = 4.93, 0.42
    zb, zt, zm, g = 2.20, 6.42, 5.28, 0.095
    for s in (-1, 1):                                      # montanti e traversi doppi
        tube(FE, (c + s * g, zb, d), (c + s * g, zt, d), 0.016, seg=4)
        for x in (-1, 1):
            tube(FE, (c + x * g, zm + s * g, d), (c + x * 1.08, zm + s * g, d), 0.016, seg=4)
    k, z = 0, zb + 0.05
    while z < zt - 0.1:                                    # gli esse fra i montanti
        s = 1 if k % 2 else -1
        if abs(z + 0.1 - zm) > 0.2:
            tube(FE, (c - s * g, z, d), (c + s * g, z + 0.11, d), 0.011, seg=4)
            tube(FE, (c + s * g, z + 0.11, d), (c + s * g * 0.2, z + 0.2, d), 0.011, seg=4)
        z, k = z + 0.2, k + 1
    for x in (-1, 1):
        for k in range(7):
            u = c + x * (0.2 + 0.125 * k)
            s = 1 if k % 2 else -1
            tube(FE, (u, zm - s * g, d), (u + x * 0.125, zm + s * g, d), 0.011, seg=4)
    for u, z, e, f in ((c, zt, 0, 1), (c - 1.08, zm, -1, 0), (c + 1.08, zm, 1, 0)):       # trifogli ai tre capi
        for a, b in ((e * 0.13, f * 0.13), (f * 0.085, e * 0.085 + f * 0.04), (-f * 0.085, -e * 0.085 + f * 0.04)):
            t = tondo(u + a + (e * 0.04 if f == 0 else 0), z + b, 0.075, 10)
            anello(FE, tondo(u + a + (e * 0.04 if f == 0 else 0), z + b, 0.055, 10), t, [(0, d - 0.012), (0, d + 0.012), (1, d + 0.012), (1, d - 0.012)])
    cuore = [(0.0, -0.24), (0.10, -0.13), (0.155, 0.0), (0.12, 0.09), (0.04, 0.10), (0.0, 0.06), (-0.04, 0.10), (-0.12, 0.09), (-0.155, 0.0), (-0.10, -0.13)]
    prisma(FE, [(c + x, zm - 0.02 + z) for x, z in cuore], d - 0.03, d + 0.05)
    prisma(FE, tondo(c, zm + 0.13, 0.13, 12), d - 0.02, d + 0.045)
    box(SC, c - 0.018, c + 0.018, zm + 0.05, zm + 0.21, d + 0.04, d + 0.056)
    box(SC, c - 0.06, c + 0.06, zm + 0.125, zm + 0.16, d + 0.04, d + 0.056)
    for s in (-1, 1):                                      # la lancia e la canna con la spugna
        tube(FE, (c + s * 0.98, 5.56, d + 0.05), (c - s * 0.40, 2.92, d + 0.05), 0.013, seg=4)
    prisma(FE, [(c - 0.98 - 0.045, 5.53), (c - 0.98 + 0.045, 5.55), (c - 1.04, 5.72)], d + 0.04, d + 0.06)
    lathe(FE, c + 0.99, d + 0.05, 5.53, [(0.0, 0.03), (0.05, 0.06), (0.10, 0.03)], seg=6)


# ---- maioliche dipinte -----------------------------------------------------------------------------------------------------------------------------
class Tela:
    """disegno a campiture piatte, misurato in piastrelle, reso liscio dal ricampionamento."""

    def __init__(self, lx, lz, n=256, k=3):
        self.lx, self.lz, self.n, self.k = lx, lz, n, k
        self.t = np.ones((n * k, n * k, 3))
        self.x, self.z = np.meshgrid((np.arange(n * k) + 0.5) * lx / (n * k), (np.arange(n * k) + 0.5) * lz / (n * k))

    def _metti(self, m, col, ombra=0.0):
        c = np.array(col, float)
        if ombra:                                          # più scuro verso destra e in basso, come nel dipinto
            ys, xs_ = np.nonzero(m)
            if len(xs_):
                u = (xs_ - xs_.min()) / max(1, np.ptp(xs_))
                self.t[ys, xs_] = c * (1 + ombra * (0.5 - u))[:, None]
            return
        self.t[m] = c

    def poli(self, p, col, ombra=0.0):
        m = np.zeros(self.x.shape, bool)
        for (x0, z0), (x1, z1) in zip(p, p[1:] + p[:1]):
            if z0 != z1:
                m ^= ((z0 > self.z) != (z1 > self.z)) & (self.x < (x1 - x0) * (self.z - z0) / (z1 - z0) + x0)
        self._metti(m, col, ombra)

    def ell(self, x, z, a, b, col, giro=0.0, ombra=0.0):
        c, s = math.cos(giro), math.sin(giro)
        u, v = (self.x - x) * c + (self.z - z) * s, (self.z - z) * c - (self.x - x) * s
        self._metti((u / a) ** 2 + (v / b) ** 2 < 1, col, ombra)

    def linea(self, p, w, col):
        for (x0, z0), (x1, z1) in zip(p, p[1:]):
            q = (x1 - x0) ** 2 + (z1 - z0) ** 2 or 1e-9
            t = np.clip(((self.x - x0) * (x1 - x0) + (self.z - z0) * (z1 - z0)) / q, 0, 1)
            self._metti(np.hypot(self.x - x0 - t * (x1 - x0), self.z - z0 - t * (z1 - z0)) < w / 2, col)

    def rosa(self, x, z, r=0.30, seme=0):
        rnd = random.Random(int(x * 97 + z * 31 + seme))
        for _ in range(5):
            a = rnd.uniform(0, 6.3)
            self.ell(x + 1.45 * r * math.cos(a), z + 1.45 * r * math.sin(a), 0.62 * r, 0.40 * r, VERDE, a)
        for a, b in ((0, 0), (0.75, 0.25), (-0.65, 0.35), (0.1, -0.65)):
            self.ell(x + a * r, z + b * r, 0.55 * r, 0.50 * r, ROSA)
            self.ell(x + a * r - 0.05, z + b * r + 0.05, 0.28 * r, 0.24 * r, ROSA2)

    def acanto(self, x, z, r, a, s=1):
        """foglia d'oro arricciata: gambo, tre lobi e un'ombra."""
        for k, (u, v, p, q, g) in enumerate(((0.0, 0.0, 1.0, 0.36, 0.0), (0.45, 0.34 * s, 0.55, 0.24, 0.7 * s), (0.10, 0.36 * s, 0.50, 0.22, 0.8 * s), (0.65, -0.18 * s, 0.45, 0.22, -0.5 * s))):
            c, t = math.cos(a), math.sin(a)
            self.ell(x + r * (u * c - v * t), z + r * (u * t + v * c), r * p, r * q, ORO if k != 2 else ORO2, a + g)
        self.linea([(x - r * 0.8 * math.cos(a), z - r * 0.8 * math.sin(a)), (x + r * 0.8 * math.cos(a), z + r * 0.8 * math.sin(a))], 0.07, BRUNO)

    def piastrelle(self, nome, seme, rotte=()):
        rng = np.random.default_rng(seme)
        n, k = self.n, self.k
        t = self.t.reshape(n, k, n, k, 3).mean((1, 3))
        cx, cz = (np.arange(n) + 0.5) * self.lx / n, (np.arange(n) + 0.5) * self.lz / n
        i, j = cx.astype(int), cz.astype(int)
        lume = t @ np.array((0.3, 0.59, 0.11))
        velo = np.kron(rng.normal(0, 0.022, (64, 64)), np.ones((n // 64, n // 64))) + np.kron(rng.normal(0, 0.022, (16, 16)), np.ones((n // 16, n // 16)))
        t = (lume[..., None] + (t - lume[..., None]) * 0.68) * np.array((0.90, 0.885, 0.86)) * (1 + (velo + np.roll(velo, 1, 0) + np.roll(velo, 1, 1)) / 3)[..., None]      # smalto spento dal sole e dal salmastro
        t *= (1 + rng.normal(0, 0.022, (self.lz, self.lx)))[j][:, i][..., None] * (1 + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
        for a, b, r in rotte:                              # smalto saltato: si vede il cotto
            q = np.hypot(cx[None] - a, (cz[:, None] - b) * 1.5) + rng.uniform(-0.12, 0.12, (n, n)) < r
            t[q] = t[q] * 0.35 + np.array((0.60, 0.42, 0.33)) * 0.65
        giunto = (np.minimum(cx % 1, 1 - cx % 1)[None] < 0.028) | (np.minimum(cz % 1, 1 - cz % 1)[:, None] < 0.028)
        t[giunto] = t[giunto] * 0.55 + np.array((0.80, 0.79, 0.76)) * 0.45
        return salva(nome, t, FILE)


FONDO_M, GIALLO, ORO, ORO2, BRUNO = (0.86, 0.87, 0.90), (0.93, 0.79, 0.42), (0.86, 0.65, 0.24), (0.94, 0.79, 0.42), (0.45, 0.30, 0.14)
VERDE, ROSA, ROSA2, BLU, BLU2 = (0.22, 0.36, 0.32), (0.55, 0.25, 0.31), (0.78, 0.50, 0.53), (0.27, 0.46, 0.72), (0.15, 0.25, 0.46)
NUBE, NUBE2, PELLE, PELLE2, CAPO = (0.73, 0.72, 0.79), (0.58, 0.56, 0.66), (0.93, 0.80, 0.69), (0.80, 0.62, 0.52), (0.25, 0.17, 0.14)


def madonna():
    """la Madonna della Purità col Bambino sulle nuvole, in una cornice di foglie d'oro e rose; sotto, il mare coi velieri."""
    t = Tela(11, 13)
    t.t[:] = FONDO_M
    t.ell(5.5, 7.0, 4.3, 5.4, GIALLO)
    for k in range(28):                                    # raggi
        a = 2 * math.pi * k / 28
        t.linea([(5.5 + 1.8 * math.cos(a), 9.6 + 1.8 * math.sin(a)), (5.5 + 3.6 * math.cos(a), 9.6 + 3.4 * math.sin(a))], 0.05, (0.88, 0.70, 0.32))
    t.poli([(1.6, 5.2), (9.4, 5.2), (9.2, 3.2), (7.4, 1.9), (3.6, 1.9), (1.8, 3.2)], (0.55, 0.68, 0.84))
    for x, w, h in ((2.6, 1.3, 0.7), (4.0, 1.4, 0.9), (7.6, 1.5, 0.8), (8.7, 1.0, 0.6)):
        t.poli([(x - w, 3.35), (x + w, 3.35), (x + 0.2, 3.35 + h), (x - 0.2, 3.35 + h * 0.9)], (0.42, 0.55, 0.78))
    t.poli([(1.9, 3.38), (9.1, 3.38), (7.4, 1.9), (3.6, 1.9)], (0.40, 0.56, 0.78))
    for x, z, k in ((4.7, 3.1, 1.0), (4.0, 2.95, 0.6), (7.0, 2.95, 0.8)):
        t.poli([(x - 0.35 * k, z - 0.1), (x + 0.35 * k, z - 0.1), (x + 0.25 * k, z - 0.35 * k), (x - 0.25 * k, z - 0.35 * k)], CAPO)
        for e in (-0.18, 0.12):
            t.poli([(x + e * k - 0.12 * k, z), (x + e * k + 0.13 * k, z), (x + e * k + 0.02, z + 0.8 * k)], (0.93, 0.92, 0.88))
    rnd = random.Random(3)
    for x, z, r in [(1.9, 7.6, 0.55), (2.3, 8.5, 0.5), (9.0, 7.6, 0.55), (8.8, 8.5, 0.5)] + [(1.9 + 0.8 * k, 6.6 + 0.35 * math.sin(k * 2.1), 0.75) for k in range(10)] + [(2.2 + 0.85 * k, 5.6 + 0.3 * math.cos(k * 1.7), 0.72) for k in range(9)] + [(4.0 + 0.8 * k, 4.9, 0.55) for k in range(5)]:
        t.ell(x, z, r, r * 0.8, NUBE2)
        t.ell(x - 0.08, z + 0.10, r * 0.90, r * 0.70, NUBE)
        t.ell(x - 0.18, z + 0.22, r * 0.5, r * 0.36, (0.86, 0.85, 0.89))
    # Madonna: aureola, manto, veste, volto, corona
    t.ell(5.55, 10.15, 1.22, 1.22, (0.80, 0.62, 0.30))
    t.ell(5.55, 10.15, 1.16, 1.16, (0.96, 0.92, 0.80))
    t.poli([(4.9, 10.5), (5.1, 10.95), (5.55, 11.1), (6.0, 10.95), (6.25, 10.4), (6.35, 9.5), (7.3, 8.9), (7.9, 7.9), (8.0, 6.7), (6.6, 6.3), (4.2, 6.3), (3.3, 6.6), (3.35, 7.7), (4.1, 8.8), (4.7, 9.4)], BLU, 0.55)
    t.poli([(5.15, 9.6), (6.0, 9.6), (6.6, 8.6), (6.7, 6.9), (4.6, 6.8), (4.7, 8.6)], (0.52, 0.20, 0.22), 0.4)
    for p in ([(6.4, 9.3), (6.9, 8.0), (6.7, 6.6)], [(7.0, 9.0), (7.5, 7.8), (7.4, 6.6)], [(4.4, 8.8), (3.9, 7.8), (4.0, 6.7)], [(4.9, 9.5), (4.8, 10.4), (5.2, 10.95)], [(6.2, 9.6), (6.2, 10.4), (5.9, 10.95)]):
        t.linea(p, 0.09, BLU2)
    t.poli([(4.2, 7.1), (6.8, 7.0), (7.1, 6.5), (4.0, 6.45)], (0.45, 0.62, 0.84))
    t.ell(5.55, 10.1, 0.42, 0.56, PELLE, 0.0, 0.25)
    t.poli([(5.35, 9.7), (5.75, 9.7), (5.85, 9.2), (5.25, 9.2)], PELLE2)
    t.linea([(5.2, 10.45), (5.55, 10.66), (5.9, 10.45)], 0.13, CAPO)
    for e in (-0.16, 0.18):
        t.linea([(5.55 + e - 0.08, 10.14), (5.55 + e + 0.08, 10.13)], 0.06, CAPO)
    t.linea([(5.47, 9.80), (5.66, 9.80)], 0.07, (0.70, 0.30, 0.28))
    t.poli([(5.0, 10.85), (6.1, 10.85), (6.25, 11.45), (5.95, 11.25), (5.75, 11.6), (5.55, 11.35), (5.35, 11.6), (5.15, 11.25), (4.85, 11.45)], ORO)
    t.linea([(5.02, 10.95), (6.08, 10.95)], 0.12, BRUNO)
    t.linea([(5.55, 11.5), (5.55, 11.95)], 0.08, ORO)
    # Bambino
    t.ell(4.25, 9.35, 0.78, 0.78, (0.80, 0.62, 0.30))
    t.ell(4.25, 9.35, 0.72, 0.72, (0.96, 0.92, 0.80))
    t.linea([(4.7, 8.6), (5.3, 8.75), (5.75, 9.15)], 0.24, PELLE)
    t.ell(4.65, 8.25, 0.48, 0.68, PELLE, 0.25, 0.25)
    t.linea([(4.8, 7.75), (5.5, 7.75), (5.45, 6.95)], 0.36, PELLE)
    t.linea([(4.6, 7.6), (5.05, 7.3), (5.0, 6.7)], 0.34, PELLE2)
    t.ell(4.35, 9.25, 0.36, 0.40, PELLE, 0.0, 0.2)
    t.poli([(4.0, 9.35), (4.08, 9.72), (4.5, 9.75), (4.68, 9.45), (4.4, 9.55)], CAPO)
    t.poli([(3.95, 9.65), (4.62, 9.75), (4.65, 10.12), (4.35, 9.95), (4.2, 10.15), (3.95, 9.98)], ORO)
    t.ell(4.35, 7.35, 0.55, 0.22, PELLE, 0.5)
    t.ell(6.15, 6.95, 0.50, 0.17, PELLE, -0.25)
    # angioletti
    for x, z, g in ((6.1, 5.6, 0.5), (7.9, 5.6, -0.6)):
        t.ell(x, z, 0.62, 0.22, NUBE2, g)
        t.ell(x, z + 0.06, 0.52, 0.12, (0.84, 0.83, 0.87), g)
    t.linea([(6.9, 5.0), (7.0, 4.2), (6.4, 3.5), (5.9, 3.4)], 0.46, PELLE)
    t.linea([(7.0, 4.2), (6.9, 3.4), (6.4, 2.95)], 0.30, PELLE2)
    t.linea([(7.4, 5.1), (8.0, 4.7), (7.8, 4.2)], 0.34, PELLE)
    for x, z in ((6.35, 5.7), (6.75, 5.25), (7.45, 5.75), (7.6, 5.2)):
        t.ell(x, z + 0.07, 0.33, 0.34, CAPO)
        t.ell(x + 0.02, z - 0.03, 0.25, 0.27, PELLE)
    # cornice: foglie e rose lungo un giro ovale
    for k in range(9):
        z = 2.0 + k * 1.12
        w = 3.75 + 0.45 * math.sin(math.pi * (z - 1.2) / 10.5)
        for s in (-1, 1):
            t.acanto(5.5 + s * w, z + 0.1, 0.72, math.pi / 2 + s * (0.55 if k % 2 else -0.35), s)
    for k in range(4):
        for s in (-1, 1):
            t.acanto(5.5 + s * (0.7 + 0.95 * k), 12.05 - 0.10 * k * k, 0.58, (0.0 if s > 0 else math.pi) - s * 0.10 * k, -s)
    for s in (-1, 1):
        for x, z in ((4.35, 4.6), (4.55, 6.7), (4.55, 8.7), (4.05, 10.5), (3.1, 11.75), (0.0, 12.5), (0.75, 12.45), (3.6, 3.2)):
            t.rosa(5.5 + s * x, z, 0.30)
        t.linea([(5.5, 2.0), (5.5 + s * 1.0, 2.15), (5.5 + s * 2.0, 2.6), (5.5 + s * 2.9, 3.2)], 0.34, ORO)
        t.linea([(5.5 + s * 0.2, 2.15), (5.5 + s * 1.0, 2.28), (5.5 + s * 2.0, 2.72)], 0.08, BRUNO)
        t.linea([(5.5 + s * 3.2, 3.3), (5.5 + s * 3.4, 2.4), (5.5 + s * 3.15, 1.9)], 0.26, (0.60, 0.72, 0.88))
        for k in range(5):
            t.rosa(5.5 + s * (0.35 + 0.72 * k), 0.75 + 0.075 * k * k, 0.26, k)
    t.ell(5.5, 2.35, 0.42, 0.42, ORO2)
    t.ell(5.5, 2.35, 0.17, 0.17, BRUNO)
    nastro_ = [(3.3 + 0.55 * k, 1.35 + 0.10 * (k - 4) ** 2 * 0.62) for k in range(9)]
    t.linea(nastro_, 0.50, (0.62, 0.74, 0.90))
    for (a, b), (c, e) in zip(nastro_, nastro_[1:]):       # la scritta, a lettere troppo piccole per leggersi
        for q in (0.2, 0.45, 0.70):
            t.linea([(a + (c - a) * q, b + (e - b) * q - 0.12), (a + (c - a) * q + 0.02, b + (e - b) * q + 0.12)], 0.08, CAPO)
    return t.piastrelle(MM, 11, ((0.42, 2.3, 0.34), (0.35, 1.3, 0.30), (1.35, 2.2, 0.12), (2.65, 11.0, 0.24), (10.8, 3.6, 0.16)))


def cornice_santo(t):
    """il piedistallo dorato fra due volute con le rose, uguale nei due pannelli piccoli."""
    for s in (-1, 1):
        t.ell(2.5 + s * 1.95, 1.2, 0.52, 0.56, ORO)
        t.ell(2.5 + s * 1.95, 1.2, 0.34, 0.36, ORO2)
        t.ell(2.5 + s * 1.97, 1.22, 0.13, 0.15, BRUNO)
        t.linea([(2.5 + s * 1.6, 0.95), (2.5 + s * 1.05, 0.45), (2.5 + s * 0.45, 0.18), (2.5, 0.14)], 0.17, ORO)
        t.acanto(2.5 + s * 1.30, 2.15, 0.62, math.pi / 2 - s * 0.15, s)
        t.acanto(2.5 + s * 1.10, 1.15, 0.45, math.pi / 2 + s * 0.5, -s)
        t.rosa(2.5 + s * 1.32, 1.55, 0.25)
        t.rosa(2.5 + s * 1.75, 2.6, 0.17)
        t.rosa(2.5 + s * 0.55, 0.42, 0.14)
    t.poli([(1.55, 0.55), (3.45, 0.55), (3.35, 0.72), (3.15, 0.80), (3.15, 0.95), (3.3, 1.08), (1.7, 1.08), (1.85, 0.95), (1.85, 0.80), (1.65, 0.72)], ORO2)
    t.linea([(1.6, 0.60), (3.4, 0.60)], 0.05, BRUNO)
    for k in range(9):
        t.linea([(1.95 + 0.135 * k, 0.78), (1.97 + 0.135 * k, 0.92)], 0.05, CAPO)
    t.ell(2.5, 0.30, 0.24, 0.18, ORO2)
    t.ell(2.5, 0.30, 0.09, 0.08, BRUNO)


def san_giuseppe():
    t = Tela(5, 7)
    t.t[:] = FONDO_M
    cornice_santo(t)
    t.ell(2.2, 5.75, 0.88, 0.88, (0.94, 0.89, 0.52))
    t.poli([(1.75, 4.9), (2.6, 4.95), (3.3, 4.55), (3.55, 3.9), (3.45, 3.1), (3.2, 2.4), (3.25, 1.08), (1.75, 1.08), (1.5, 1.7), (1.35, 2.8), (1.25, 3.8), (1.4, 4.5)], ORO, 0.5)
    t.poli([(1.75, 4.75), (2.55, 4.85), (3.0, 4.4), (3.35, 3.85), (3.1, 3.5), (2.75, 3.6), (2.9, 2.6), (3.05, 1.08), (2.3, 1.08), (2.25, 2.4), (1.95, 2.0), (1.6, 2.3), (1.5, 3.6)], (0.40, 0.33, 0.47), 0.5)
    t.poli([(2.0, 1.1), (2.55, 1.1), (3.05, 3.3), (2.75, 3.7), (2.2, 2.4)], ORO2, 0.5)
    for p in ([(2.2, 1.2), (2.5, 2.4), (2.9, 3.4)], [(2.6, 1.2), (2.8, 2.4), (3.1, 3.2)], [(1.5, 4.4), (1.42, 3.3), (1.6, 2.0)], [(3.35, 4.3), (3.4, 3.2)], [(1.9, 4.5), (2.0, 3.4), (1.8, 2.5)]):
        t.linea(p, 0.06, BRUNO)
    t.linea([(2.95, 3.3), (2.75, 5.0), (3.1, 5.4)], 0.07, (0.40, 0.46, 0.25))
    t.linea([(3.1, 5.35), (3.35, 6.0)], 0.10, VERDE)
    t.rosa(3.05, 5.3, 0.17)
    t.linea([(3.3, 3.7), (2.85, 4.25), (2.35, 4.35)], 0.30, (0.40, 0.33, 0.47))
    t.ell(2.35, 4.33, 0.30, 0.13, PELLE, -0.15)
    t.ell(1.95, 1.75, 0.13, 0.30, PELLE, 0.2)
    t.poli([(2.05, 5.2), (2.45, 5.2), (2.5, 4.75), (2.0, 4.8)], PELLE2)
    t.ell(2.25, 5.62, 0.40, 0.48, PELLE, -0.15, 0.3)
    t.poli([(1.72, 5.5), (1.70, 6.0), (2.05, 6.32), (2.5, 6.25), (2.6, 6.05), (2.2, 6.05), (1.98, 5.85), (1.95, 5.5)], (0.42, 0.34, 0.30))
    t.poli([(2.2, 5.35), (2.55, 5.45), (2.68, 5.25), (2.55, 5.0), (2.25, 5.05)], (0.38, 0.30, 0.27))
    t.linea([(2.32, 5.72), (2.45, 5.74)], 0.05, CAPO)
    return t.piastrelle(MG1, 12, ((4.0, 3.15, 0.13), (0.1, 5.0, 0.1), (1.0, 0.55, 0.10)))


def san_francesco():
    t = Tela(5, 7)
    t.t[:] = FONDO_M
    cornice_santo(t)
    saio, scuro = (0.52, 0.36, 0.20), (0.33, 0.22, 0.13)
    t.ell(2.9, 5.95, 0.85, 0.80, (0.94, 0.89, 0.52))
    t.linea([(1.95, 4.55), (1.4, 3.75), (0.85, 3.6)], 0.62, saio)
    t.linea([(3.25, 4.5), (3.85, 3.65), (3.85, 4.1)], 0.60, saio)
    t.poli([(1.75, 4.8), (3.4, 4.8), (3.45, 4.0), (3.05, 3.4), (3.2, 2.4), (3.25, 1.08), (1.75, 1.08), (1.85, 2.4), (1.95, 3.4), (1.6, 4.1)], saio, 0.4)
    for p in ([(2.1, 3.3), (2.0, 1.2)], [(2.4, 3.3), (2.35, 1.2)], [(2.75, 3.3), (2.8, 1.2)], [(1.5, 3.9), (1.1, 3.6)], [(3.5, 4.0), (3.75, 3.6)], [(2.2, 4.6), (2.3, 3.6)], [(2.9, 4.6), (2.8, 3.6)]):
        t.linea(p, 0.06, scuro)
    t.linea([(1.95, 3.42), (3.08, 3.42)], 0.10, (0.85, 0.82, 0.74))
    t.ell(2.5, 4.85, 0.72, 0.30, (0.60, 0.43, 0.25))
    t.ell(2.5, 4.95, 0.45, 0.14, scuro)
    t.ell(0.42, 3.55, 0.36, 0.13, PELLE, 0.25)
    t.ell(4.12, 4.65, 0.16, 0.36, PELLE, -0.45)
    t.ell(2.42, 5.55, 0.40, 0.48, PELLE, 0.35, -0.3)
    t.poli([(2.6, 5.1), (2.95, 5.3), (3.02, 5.8), (2.85, 6.15), (2.5, 6.2), (2.75, 5.85), (2.7, 5.5)], CAPO)
    t.poli([(1.95, 5.45), (2.2, 5.25), (2.45, 5.0), (2.15, 4.85), (1.88, 5.1)], CAPO)
    t.linea([(2.15, 5.72), (2.28, 5.74)], 0.05, CAPO)
    return t.piastrelle(MG2, 13, ((0.4, 6.5, 0.05),))


# ---- collisioni, montaggio -----------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        lastra(IN, [(-5.6, 0.05), (5.6, 0.05), (xs(FN), FN), (xn(FN), FN)][::-1], FONDO, 11.05)
        box(IA, -5.4, 5.4, 11.05, 12.3, -0.45, 0.0)
        box(IN, -5.28, 3.52, FONDO, 13.6, FP, FN)
        lastra(IN, [(5.3, 0.05), (9.2, 0.05), (9.2, -8.1), (4.7, -8.1)][::-1], FONDO, 6.1)
        box(IN, 4.8, 7.55, 7.4, 13.3, -9.8, -9.3)
        for z, d, a, b in ((0.47, 1.36, -3.2, 3.6), (0.31, 1.73, -3.36, 3.98), (0.155, 2.10, -3.7, 4.2)):
            box(GR, a, b, FONDO, z, 0.0, d)
        v = [kit.P(x, z, d) for d in (0.0, 1.12) for x, z in ((-5.25, FONDO), (-3.20, FONDO), (-3.20, 0.465), (-5.25, 0.02))]
        kit.add(RA, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        box(IN, 3.98, 6.02, FONDO, 1.2, 0.0, 1.30)
        box(IN, 4.45, 5.5, 1.2, 2.2, 0.0, 0.92)
        box(IN, -6.98, -5.5, FONDO, 1.9, -2.55, -0.34)
    solo_urto(f)


def da_lontano():
    """quello che la versione leggera perderebbe: la croce di ferro e gli infissi."""
    for x0, x1 in FINESTRE:
        m = (x0 + x1) / 2
        lontana(IF, rett(m - 0.05, m + 0.05, F0, F1), -0.25, -0.225, False)
        for k in range(1, 5):
            z = F0 + (F1 - F0) * k / 5
            lontana(IF, rett(x0, x1, z - 0.03, z + 0.03), -0.25, -0.23, False)
    for r in (rett(4.93 - 0.07, 4.93 + 0.07, 2.2, 6.6), rett(3.70, 6.16, 5.21, 5.35)):
        lontana(FE, r, 0.41, 0.43, False)


def dipingi(ob):
    """stende ogni pannello intero sulla sua faccia: dai metri del modello alle coordinate della texture."""
    me = ob.data
    uv = me.uv_layers.active.data
    for mat, x, z, lx, lz in ((MM, -1.09, 4.14, 2.18, 2.54), (MG1, -2.60, 3.42, 5 * 0.196, 7 * 0.196), (MG2, 1.62, 3.44, 5 * 0.196, 7 * 0.196)):
        i = [m.name.split(".")[0] for m in me.materials].index(mat)
        for p in me.polygons:
            if p.material_index == i:
                for li in p.loop_indices:
                    c = me.vertices[me.loops[li].vertex_index].co
                    uv[li].uv = ((c.x - x) / lx, (c.z - z) / lz)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    facciata()
    attico()
    fianco(1)
    fianco(-1)
    presbiterio()
    campanile()
    portale()
    sagrato()
    da_lontano()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.55
    ob["lod1_fermi"] = ",".join((IN, IA, TT, MM, MG1, MG2, GR))
    ob["lod1_via"] = ",".join((FE, BZ, PL, VL))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1662, {
        IN: rumore(0.011, 0.0), IA: rumore(0.028, 0.002), VL: rumore(0.03, 0.0), CC: ("conci", 128, 7, 4, 0.045, 0.90, 0.07), CS: rumore(0.16, 0.05), LE: rumore(0.12, 0.0), IF: rumore(0.10, 0.0), VE: rumore(0.09, 0.0), FE: rumore(0.06, 0.0),
        GR: ("conci", 128, 6, 3, 0.06, 0.86, 0.06), MT: rumore(0.05, 0.0), TT: ("conci", 128, 6, 5, 0.05, 0.88, 0.07), CT: ("conci", 128, 10, 5, 0.12, 0.80, 0.08), MG: rumore(0.06, 0.02), PL: rumore(0.06, 0.0), RA: rumore(0.05, 0.0),
        BZ: rumore(0.12, 0.0), SC: rumore(0.03, 0.0)})
    img[CB] = tufo(CB, 10, 34, 0.040, 1300, 0.86, 51, prefisso=FILE)
    img[MM], img[MG1], img[MG2] = madonna(), san_giuseppe(), san_francesco()
    scultura.vesti(ob, img)
    dipingi(ob)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
