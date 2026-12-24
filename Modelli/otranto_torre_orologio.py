"""
Torre dell'Orologio di Otranto, in piazza del Popolo (1799): due ordini di lesene lisce, la porticina, lo stemma, la finestra ad arco ribassato,
il quadrante verde scuro coi numeri romani, il campanile a vela con le volute e le due campane una sopra l'altra. Attaccata a sinistra, la casetta bassa
con la terrazza: sportelli della cabina elettrica, finestrella, nicchia, pluviale, ringhiera coi vasi, cavi lungo il muro.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/otranto_torre_orologio.blend --python Modelli/otranto_torre_orologio.py [-- bozza]
    blender -b Modelli/otranto_torre_orologio.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite, la pianta di OpenStreetMap, l'ortofoto e la Carta Tecnica (Tools/sorgenti/otranto_torre_orologio/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = asse del quadrante, positivo a destra di chi guarda), d verso la piazza (0 = filo delle lesene), z dalla strada.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corigliano_torre_orologio import LAT, lathe_piano, nebbia, prisma_lato  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from lecce_carmine import balla, giro  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, nastro, posa, scolpisci, solido, specchia  # noqa: E402
from soleto_assunta import faccia  # noqa: E402

ID = "otranto_torre_orologio"
N, FILE = "oto_", "otranto_to_"
LB, MB, LA, MA, FI, CO, CC, VE, SP, TI, AR, ST, SL, QU, OR, NE, BZ, LG, VT, FE, BU, RM, CA, LM, GR, VD, CT, GI, BI = (N + n for n in (
    "lesene_basse", "muro_basso", "lesene_alte", "muro_alto", "fianco", "cornici", "cornici_chiare", "vela", "sporco", "tinta", "arancio", "stemma", "soglia", "quadrante", "orlo", "nero", "bronzo", "legno", "vetro", "ferro",
    "buio", "rame", "casetta", "lamiera", "grata", "verde", "cotto", "giallo", "bianco"))
kit.COLORS.update({
    LB: (0.805, 0.690, 0.555), MB: (0.785, 0.640, 0.510), LA: (0.810, 0.740, 0.655), MA: (0.815, 0.715, 0.630), FI: (0.795, 0.700, 0.610), CO: (0.780, 0.700, 0.585), CC: (0.800, 0.688, 0.570), VE: (0.775, 0.710, 0.620),
    SP: (0.430, 0.395, 0.330), TI: (0.812, 0.728, 0.645), AR: (0.725, 0.560, 0.415), ST: (0.790, 0.705, 0.555), SL: (0.740, 0.695, 0.620), QU: (0.175, 0.265, 0.290), OR: (0.700, 0.695, 0.665), NE: (0.045, 0.050, 0.055),
    BZ: (0.215, 0.235, 0.185), LG: (0.120, 0.100, 0.090), VT: (0.135, 0.140, 0.130), FE: (0.140, 0.135, 0.135), BU: (0.075, 0.060, 0.050), RM: (0.310, 0.215, 0.170),
    CA: (0.800, 0.695, 0.570), LM: (0.800, 0.750, 0.605), GR: (0.330, 0.335, 0.345), VD: (0.235, 0.350, 0.150), CT: (0.560, 0.270, 0.180), GI: (0.850, 0.680, 0.150), BI: (0.870, 0.870, 0.850)})
kit.TILE.update({LB: 3.0, MB: 3.0, LA: 3.0, MA: 3.0, FI: 3.6, CO: 2.0, CC: 2.0, VE: 2.4, SP: 1.6, TI: 2.0, AR: 1.0, ST: 1.2, SL: 1.4, QU: 1.4, OR: 1.0, NE: 1.0, BZ: 1.0, LG: 1.0, VT: 1.0, FE: 1.0, BU: 1.0, RM: 1.0, CA: 3.0, LM: 1.4, GR: 1.0, VD: 1.0, CT: 1.0, GI: 1.0, BI: 1.0})
A, B = (-1.55, -0.2), (1.55, -0.2)                         # il punto del luogo sta appena dentro la facciata: lì il terreno è alla quota della soglia

W1, L1, W2, L2 = 1.55, 0.90, 1.52, 0.95                    # mezza larghezza e bordo interno delle lesene, sotto e sopra la cornice
RI, P = 0.05, -5.0                                         # quanto rientra il fondo, retro della torre
Z1, Z2 = 7.43, 12.93                                       # cima delle due cornici
CQ, RQ = 10.88, 0.53                                       # quadrante


def catalogo():
    """stemma: scudo ovale bombato dentro un cartoccio di riccioli, con due orecchie in cima (le figure non si leggono)."""
    q = [("u", (0, 0, 0.03), (0.155, 0.215, 0.075)), ("c", (-0.07, 0.10, 0.09), (0.07, -0.10, 0.095), 0.016, 0.016), ("u", (0.055, 0.075, 0.09), (0.035, 0.035, 0.022)), ("u", (-0.055, -0.075, 0.09), (0.035, 0.040, 0.022))]
    for l in LAT:
        for a, r, g in ((1.05, 0.070, 1), (0.45, 0.062, -1), (-0.12, 0.066, 1), (-0.70, 0.062, -1), (-1.20, 0.055, 1)):
            x, z = l * 0.225 * math.cos(a), 0.290 * math.sin(a)
            for k in range(7):
                t0, t1 = 0.9 * k, 0.9 * (k + 1)
                r0, r1 = r * (1 - 0.11 * k), r * (1 - 0.11 * (k + 1))
                q.append(("c", (x + l * g * r0 * math.cos(t0), z + r0 * math.sin(t0), 0.045), (x + l * g * r1 * math.cos(t1), z + r1 * math.sin(t1), 0.055), 0.021, 0.019))
    for l in LAT:                                          # orecchie piatte in cima, piegate in fuori
        q += [("c", (l * 0.03, 0.315, 0.04), (l * 0.17, 0.345, 0.05), 0.038, 0.030), ("c", (l * 0.17, 0.345, 0.05), (l * 0.205, 0.300, 0.065), 0.030, 0.022)]
    q += [("u", (0, 0.275, 0.03), (0.165, 0.050, 0.055)), ("c", (0, -0.33, 0.03), (0, -0.25, 0.04), 0.030, 0.045)]
    return {"stemma": scolpisci("oto_stemma", q, 0.0085, 2600, 1)}


def arco(x0, x1, z0, zi, zc, n=8):
    """vano ad arco ribassato: imposta zi, colmo zc."""
    c, m = (x0 + x1) / 2, (x1 - x0) / 2
    return [(x0, z0), (x1, z0), (x1, zi)] + [(c + m * math.cos(math.pi * k / n), zi + (zc - zi) * math.sin(math.pi * k / n)) for k in range(1, n)] + [(x0, zi)]


# ---- ordine basso ----------------------------------------------------------------------------------------------------------------------------
def basso(D):
    porta, finestra = rett(-0.37, 0.40, 0.24, 1.65), arco(-0.355, 0.355, 4.95, 6.08, 6.20)
    solido(MB, rett(-L1 - 0.03, L1 + 0.03, -0.8, 7.30), [(porta, -0.36), (finestra, -0.27)], -0.70, -RI)
    box(FI, -W1 + 0.015, W1 - 0.015, -0.8, 7.35, P, -0.70)
    for s in LAT:
        a, b = sorted((s * L1, s * W1))
        box(LB, a, b, 0.4, 7.30, -0.11, 0.0)
        a, b = sorted((s * (L1 + 0.02), s * (W1 - 0.015)))
        box(FI, a, b, -0.8, 7.35, -0.70, -0.10)
        # zoccolo con lo smusso
        a, b = sorted((s * (L1 - 0.03), s * (W1 + 0.045)))
        prisma_lato(LB, a, b, [(-0.12, -0.8), (0.05, -0.8), (0.05, 0.52), (0.0, 0.57), (-0.12, 0.57)])
    for a, b in ((-L1, -0.61), (0.61, L1)):
        prisma_lato(MB, a, b, [(-0.12, -0.8), (0.0, -0.8), (0.0, 0.50), (-RI, 0.545), (-0.12, 0.545)])
    # porticina: soglia di pietra, cornice liscia, anta di tavole quasi nera in fondo allo sguincio
    prisma_lato(SL, -0.62, 0.62, [(-0.60, -0.8), (0.10, -0.8), (0.10, 0.215), (0.085, 0.24), (-0.60, 0.24)])
    f = [(-0.37, 0.24), (-0.37, 1.65), (0.40, 1.65), (0.40, 0.24)]
    g = [(-0.61, 0.24), (-0.61, 1.78), (0.61, 1.78), (0.61, 0.24)]
    cornice(CC, f, g, -RI - 0.02, -RI + 0.035)
    cornice(CC, [(-0.575, 0.24), (-0.575, 1.745), (0.575, 1.745), (0.575, 0.24)], g, -RI, -RI + 0.050)
    box(BU, -0.38, 0.41, 0.23, 1.66, -0.38, -0.27)
    for k in range(5):
        x = -0.365 + 0.153 * k
        box(LG, x, x + 0.146, 0.25, 1.645, -0.28, -0.245)
    for z in (0.52, 1.36):
        box(FE, -0.36, 0.20, z, z + 0.045, -0.25, -0.235)
    ball(FE, 0.30, 0.95, -0.235, 0.022, 6)
    # stemma
    prisma(CC, giro(-0.035, 3.76, 0.265, 0.355, 20), -RI - 0.02, -RI + 0.02)
    posa(ST, D["stemma"], -0.035, 3.765, -RI + 0.005, 1.0)
    lontana(ST, giro(-0.035, 3.77, 0.27, 0.38, 10), -RI, -RI + 0.08)
    # finestra: cornice di pietra a orecchie, davanzale, telaio
    b = arco(-0.355, 0.355, 4.95, 6.08, 6.20)
    prisma_foro(CC, rett(-0.60, 0.60, 4.885, 6.40), b, -RI - 0.03, -RI + 0.012)
    box(CC, -0.42, 0.42, 4.89, 4.95, -0.26, -RI + 0.035)
    box(VT, -0.36, 0.36, 4.94, 6.21, -0.27, -0.235)
    for x0, x1, z0, z1 in ((-0.355, -0.30, 4.95, 6.19), (0.30, 0.355, 4.95, 6.19), (-0.028, 0.028, 4.95, 6.19), (-0.35, 0.35, 4.95, 5.01), (-0.35, 0.35, 5.70, 5.745), (-0.35, 0.35, 6.10, 6.20)):
        box(LG, x0, x1, z0, z1, -0.24, -0.20)


# ---- casetta con la terrazza -----------------------------------------------------------------------------------------------------------------
CX, CF, CZ = -4.90, -0.035, 5.00                           # fianco contro il palazzo accanto, filo della facciata, piano della terrazza


def casetta():
    cab, fin, nic = rett(-3.35, -2.05, 0.16, 2.26), rett(-2.975, -2.53, 2.99, 3.64), arco(-1.83, -1.55, 0.97, 1.40, 1.50, 6)
    solido(CA, rett(CX, -1.45, -0.8, CZ - 0.02), [(cab, -0.16), (fin, -0.20), (nic, -0.20)], -0.40, CF)
    box(FI, CX, -1.45, -0.8, CZ - 0.02, P, -0.40)
    box(SL, CX + 0.02, -1.5, CZ - 0.05, CZ + 0.005, P + 0.02, -0.3)
    # bordo di pietra della terrazza
    corsa(CO, [(CX, 0.0 + CF), (-1.50, 0.0 + CF)], [(0.0, 4.985), (0.05, 5.0), (0.065, 5.02), (0.065, 5.085), (0.05, 5.10), (0.0, 5.105)], -0.32)
    # cabina elettrica: architrave di pietra, due sportelli di lamiera con le feritoie sopra e sotto
    prisma(CC, [(-3.42, 2.26), (-1.98, 2.26), (-2.03, 2.53), (-3.56, 2.53)], CF - 0.02, CF + 0.012)
    box(SL, -3.42, -1.98, -0.4, 0.16, -0.2, CF + 0.05)
    for a in (-3.345, -2.695):
        b, d = a + 0.64, -0.135
        box(LM, a, b, 0.165, 2.255, -0.17, d)
        for z0, z1 in ((0.165, 0.215), (0.53, 0.60), (1.80, 1.86), (2.205, 2.255)):
            box(LM, a, b, z0, z1, d - 0.01, d + 0.018)
        for x in (a, b - 0.045):
            box(LM, x, x + 0.045, 0.165, 2.255, d - 0.01, d + 0.018)
        for z0, z1, n in ((0.215, 0.53, 6), (1.86, 2.205, 7)):
            box(BU, a + 0.04, b - 0.04, z0, z1, d - 0.01, d + 0.003)
            h = (z1 - z0) / n
            for k in range(n):
                z = z0 + h * k
                prisma_lato(LM, a + 0.04, b - 0.04, [(d - 0.005, z + h * 0.45), (d + 0.016, z + h * 0.05), (d + 0.016, z + h * 0.25), (d - 0.005, z + h * 0.80)])
    box(FE, -2.76, -2.60, 1.16, 1.19, -0.13, -0.095)
    ball(FE, -2.62, 1.14, -0.10, 0.030, 6)
    prisma(GI, [(-3.13, 1.47), (-2.95, 1.47), (-3.04, 1.63)], -0.14, -0.128)       # cartello di pericolo, senza scritte
    prisma(NE, [(-3.045, 1.49), (-3.02, 1.545), (-3.05, 1.545), (-3.035, 1.60), (-3.065, 1.535), (-3.035, 1.535)], -0.13, -0.124)
    box(BI, -3.13, -2.95, 1.30, 1.44, -0.14, -0.129)
    box(BI, -2.51, -2.30, 1.40, 1.55, -0.14, -0.129)
    # finestrella con la persiana di ferro
    box(GR, -2.98, -2.52, 2.985, 3.645, -0.20, -0.15)
    for k in range(9):
        z = 3.01 + 0.07 * k
        prisma_lato(GR, -2.965, -2.54, [(-0.155, z), (-0.125, z), (-0.125, z + 0.02), (-0.155, z + 0.055)])
    # pluviale, faretto, cavi
    with faccia((-6.0, CF + 0.075), (6.0, CF + 0.075)):
        tube(RM, (-4.12, 0.05, 0.0), (-4.12, 4.50, 0.0), 0.055, seg=8)
        tube(BI, (-4.12, 4.50, 0.0), (-4.12, 4.60, 0.0), 0.062, seg=8)
        for z in (0.9, 2.3, 3.7):
            tube(FE, (-4.12, z, 0.0), (-4.12, z + 0.035, 0.0), 0.066, seg=8)
        lontana(RM, rett(-4.17, -4.07, 0.05, 4.55), -0.05, 0.05)
    box(FE, -3.37, -3.29, 4.66, 4.86, CF - 0.02, CF + 0.10)
    ball(BI, -3.33, 4.77, CF + 0.15, 0.085, 10)
    for pt, g, d in ((((CX + 0.05, 4.93), (-4.0, 4.845), (-3.13, 4.875), (-2.3, 4.835), (-1.60, 4.905), (-0.94, 4.95), (-0.76, 4.81), (0.3, 4.785), (1.33, 4.80), (1.53, 4.74)), 0.022, 0.03),
                     (((CX + 0.05, 4.34), (-3.2, 4.275), (-1.50, 4.255), (0.0, 4.225), (1.50, 4.27)), 0.011, 0.02), (((-3.74, 4.85), (-3.74, 3.5), (-3.68, 3.1), (-3.50, 2.68), (-3.62, 2.62), (-3.78, 2.74)), 0.016, 0.0)):
        with faccia((-6.0, d), (6.0, d)):
            for (xa, za), (xb, zb) in zip(pt, pt[1:]):
                tube(NE, (xa, za, 0.0), (xb, zb, 0.0), g, seg=5)
    # ringhiera sul filo, vaso di coccio, ciuffo verde, rampicante secco contro la torre
    with faccia((-6.0, -0.10), (6.0, -0.10)):
        for z, g in ((5.63, 0.016), (5.17, 0.010)):
            tube(FE, (CX + 0.03, z, 0.0), (-1.56, z, 0.0), g, seg=5)
        n = 27
        for k in range(n + 1):
            x = CX + 0.05 + (3.34 - 0.07) * k / n
            tube(FE, (x, 5.09, 0.0), (x, 5.63, 0.0), 0.008, seg=4)
        lontana(FE, rett(CX + 0.03, -1.56, 5.60, 5.64), -0.012, 0.012)
        for k in range(10):
            x = CX + 0.05 + 3.27 * k / 9
            lontana(FE, rett(x - 0.010, x + 0.010, 5.10, 5.60), -0.006, 0.006)
    vaso(-3.42, -0.42, 0.21, 0.36)
    vaso(-2.20, -0.55, 0.17, 0.27)
    rnd = random.Random(6)
    ciuffo(rnd, -2.72, -0.36, 5.05, 0.44, 0.34, 26)
    ciuffo(rnd, -2.20, -0.55, 5.26, 0.26, 0.30, 16)
    rami(rnd, -3.42, -0.42, 5.36)
    rami(rnd, -2.55, -0.60, 5.05)


def vaso(x, d, r0, h):
    with kit_piede(x, d):
        lathe(CT, 0.0, 0.0, CZ, [(0.0, r0 * 0.66), (h * 0.80, r0 * 0.93), (h * 0.80, r0 * 1.06), (h, r0 * 1.10), (h, r0 * 0.92), (h * 0.90, r0 * 0.88)], seg=12)
        lathe(LG, 0.0, 0.0, CZ + h * 0.9, [(0.0, r0 * 0.88), (0.012, 0.01)], seg=12)


def kit_piede(x, d):
    """piano di lavoro parallelo alla facciata con lo zero in (x, d)."""
    return faccia((x - 1.0, d), (x + 1.0, d))


def ciuffo(rnd, x, d, z, largo, alto, n):
    """foglie a lama che partono dallo stesso cespo e si piegano in fuori."""
    for _ in range(n):
        a, l = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.55, 1.0)
        bx, bd = x + rnd.uniform(-0.4, 0.4) * largo, d + rnd.uniform(-0.25, 0.25) * largo
        ca, sa = math.cos(a), math.sin(a) * 0.7
        g = 0.020
        pt = [(0.0, 0.0, g), (0.18, 0.62, g * 1.2), (0.45, 0.92, g * 0.8), (0.72, 0.80, 0.002)]
        v = []
        for o, h, w in pt:
            c = (bx + ca * o * largo * l * 0.7, z + h * alto * l, bd + sa * o * largo * l * 0.7)
            v += [kit.P(c[0] - sa * w, c[1], c[2] + ca * w), kit.P(c[0] + sa * w, c[1], c[2] - ca * w)]
        f = [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(3)]
        kit.add(VD, v + v, f + [[i + 8 for i in q[::-1]] for q in f])


def rami(rnd, x, d, z):
    """rampicante d'inverno: rami nudi che salgono verso il fianco della torre."""
    def ramo(p, a, b, l, g, liv):
        for _ in range(3):
            q = (min(p[0] + l * math.cos(a), -1.60), p[1] + l * math.sin(a), max(min(p[2] + l * b, -0.14), -0.95))
            tube(LG, p, q, g, seg=4)
            if liv and rnd.random() < 0.85:
                ramo(q, a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0), rnd.uniform(-0.4, 0.4), l * 0.72, g * 0.62, liv - 1)
            p, a, b = q, a + rnd.uniform(-0.38, 0.38), rnd.uniform(-0.3, 0.3)
    for a in (0.75, 1.35, 1.95):
        ramo((x, z, d), a + rnd.uniform(-0.1, 0.1), rnd.uniform(-0.3, 0.2), 0.26, 0.011, 2)


def cornice(mat, dentro, fuori, d0, d1):
    """mostra a tre lati: dentro e fuori sono due linee aperte con gli stessi punti."""
    n = len(dentro)
    v = [kit.P(x, z, d) for d in (d0, d1) for pl in (dentro, fuori) for x, z in pl]
    f = []
    for i in range(n - 1):
        a, b, c, e = 2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i
        f += [[a, b, c, e], [i, 2 * n + i, 2 * n + i + 1, i + 1][::-1], [n + i, n + i + 1, 3 * n + i + 1, 3 * n + i][::-1]]
    f += [[0, 2 * n, 3 * n, n], [n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1]]
    centro = np.mean([kit.P(x, z, d0 - 0.5) for x, z in dentro + fuori], 0)
    kit.add(mat, v, [verso(v, q, (dentro, fuori, d0, d1)) for q in f])


def verso(v, q, forma):
    """gira la faccia in modo che guardi fuori dalla mostra (in fuori, verso il vano o verso l'esterno)."""
    dentro, fuori, d0, d1 = forma
    a, b, c = (np.array(v[i]) for i in q[:3])
    nn = np.cross(b - a, c - a)
    m = np.mean([v[i] for i in q], 0)
    # punto interno alla mostra più vicino: la mezzeria fra le due linee, a metà spessore
    mez = [kit.P((xa + xb) / 2, (za + zb) / 2, (d0 + d1) / 2) for (xa, za), (xb, zb) in zip(dentro, fuori)]
    seg = [np.array(p) * (1 - t) + np.array(r) * t for p, r in zip(mez, mez[1:]) for t in (0.02, 0.25, 0.5, 0.75, 0.98)]
    g = min(seg, key=lambda p: np.linalg.norm(p - m))
    return q if np.dot(nn, m - g) > 0 else q[::-1]


def prisma_foro(mat, bordo, foro, d0, d1):
    solido(mat, bordo, [(foro, None)], d0, d1)


def conci(elenco):
    """conci cambiati nel restauro, più bruni, sulle lesene dell'ordine alto."""
    for x, z, w, h in elenco:
        box(AR, x, x + w, z, z + h, -0.03, 0.004)


# ---- ordine alto -----------------------------------------------------------------------------------------------------------------------------
def alto():
    box(MA, -L2 - 0.03, L2 + 0.03, 7.35, 12.80, -0.70, -RI)
    box(FI, -W2 + 0.012, W2 - 0.012, 7.35, 12.80, P, -0.70)
    pl = [(-W1, -0.115), (-W1, 0.0), (-L1, 0.0), (-L1, -RI), (L1, -RI), (L1, 0.0), (W1, 0.0), (W1, -0.115)]
    corsa(CO, pl, [(0.0, 7.17), (0.035, 7.195), (0.04, 7.25), (0.055, 7.265), (0.095, 7.30), (0.105, 7.325), (0.165, 7.345), (0.17, 7.365), (0.19, 7.375), (0.19, 7.42), (0.0, 7.46)], -0.10)
    corsa(SP, pl, [(0.182, 7.412), (0.186, 7.428), (0.0, 7.485)], -0.05)
    for s in LAT:
        a, b = sorted((s * L2, s * W2))
        box(LA, a, b, 7.35, 12.80, -0.12, 0.0)
        a, b = sorted((s * (L2 + 0.02), s * (W2 - 0.012)))
        box(FI, a, b, 7.35, 12.80, -0.70, -0.11)
        a, b = sorted((s * (L2 - 0.025), s * (W2 + 0.03)))
        prisma_lato(LA, a, b, [(-0.14, 7.40), (0.03, 7.40), (0.03, 7.895), (0.0, 7.925), (-0.14, 7.925)])
    giro_alto = [(0.0, P), (-W2, P), (-W2, 0.0), (-L2, 0.0), (-L2, -RI), (L2, -RI), (L2, 0.0), (W2, 0.0), (W2, P), (0.0, P)]
    corsa(CO, giro_alto, [(0.0, 12.66), (0.02, 12.675), (0.02, 12.73), (0.04, 12.75), (0.075, 12.795), (0.085, 12.82), (0.145, 12.845), (0.15, 12.865), (0.165, 12.87), (0.165, 12.925), (0.0, 12.95)], -0.12)
    corsa(SP, giro_alto, [(0.158, 12.918), (0.162, 12.936), (0.0, 12.985)], -0.10)
    box(SL, -W2 + 0.05, W2 - 0.05, 12.78, 12.945, P + 0.05, -0.05)
    # botola di pietra in fondo al terrazzino
    box(VE, -1.30, 1.10, 12.9, 13.62, P + 0.12, -3.45)
    prisma_lato(SP, -1.36, 1.16, [(P + 0.06, 13.60), (-3.39, 13.60), (-3.39, 13.68), (P + 0.06, 13.82)])
    # disco d'intonaco più chiaro attorno al quadrante
    prisma(TI, giro(0.0, CQ, 0.90, 0.90, 40), -RI - 0.02, -RI + 0.006)
    conci(((-1.515, 8.20, 0.27, 0.27), (-1.235, 8.20, 0.28, 0.27), (-1.515, 8.48, 0.36, 0.26), (-1.145, 8.48, 0.19, 0.26), (-1.515, 8.75, 0.24, 0.25), (1.10, 8.36, 0.30, 0.27)))
    quadrante()
    fianchi()


ROMANI = ("I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII")


def quadrante():
    f = -RI
    prof = [(0, f - 0.05), (0, f + 0.045), (0.35, f + 0.060), (0.75, f + 0.055), (1, f + 0.030), (1, f - 0.02)]
    anello(OR, giro(0, CQ, RQ - 0.030, RQ - 0.030, 40), giro(0, CQ, RQ + 0.035, RQ + 0.035, 40), prof)
    q = f + 0.030
    solido(QU, giro(0, CQ, RQ - 0.01, RQ - 0.01, 40), [], f - 0.05, q)

    def asta(t, ra, oa, rb, ob, g):                       # tratto fra due punti in coordinate del numero: r dal centro, o di traverso
        c, s = math.cos(t), math.sin(t)
        p = lambda r, o: (r * c + o * s, CQ + r * s - o * c)
        (xa, za), (xb, zb) = p(ra, oa), p(rb, ob)
        n = math.hypot(xb - xa, zb - za)
        ex, ez = -(zb - za) / n * g / 2, (xb - xa) / n * g / 2
        v = [(xa + ex, za + ez), (xa - ex, za - ez), (xb - ex, zb - ez), (xb + ex, zb + ez)]
        prisma(NE, v, q - 0.005, q + 0.008)
    r0, r1 = 0.320, 0.435                                 # le cifre guardano il centro: la testa sta verso l'orlo
    for k, r in enumerate(ROMANI, 1):
        t = math.pi / 2 - math.pi / 6 * k
        largo = {"I": 0.034, "V": 0.066, "X": 0.066}
        o = -sum(largo[c] for c in r) / 2
        for c in r:
            w = largo[c]
            m = o + w / 2
            if c == "I":
                asta(t, r0, m, r1, m, 0.015)
            elif c == "V":
                asta(t, r1, m - w * 0.36, r0, m, 0.016)
                asta(t, r1, m + w * 0.36, r0, m, 0.010)
            else:
                asta(t, r1, m - w * 0.36, r0, m + w * 0.36, 0.016)
                asta(t, r1, m + w * 0.36, r0, m - w * 0.36, 0.010)
            o += w
    for k in range(60):                                   # minuti
        t = 2 * math.pi * k / 60
        c, s = math.cos(t), math.sin(t)
        a, b, g = (0.452, 0.478, 0.009) if k % 5 == 0 else (0.462, 0.474, 0.005)
        prisma(NE, [(a * c + g * s, CQ + a * s - g * c), (b * c + g * s, CQ + b * s - g * c), (b * c - g * s, CQ + b * s + g * c), (a * c - g * s, CQ + a * s + g * c)], q - 0.005, q + 0.005)
    for t, l, w in ((math.pi / 2 - math.radians(211), 0.27, 0.026), (math.pi / 2 - math.radians(6), 0.42, 0.019)):       # le sette e un minuto, come nella foto
        p = lambda r, o: (r * math.cos(t) - o * math.sin(t), CQ + r * math.sin(t) + o * math.cos(t))
        prisma(NE, [p(-0.10, w * 0.8), p(-0.10, -w * 0.8), p(l * 0.62, -w * 0.5), p(l * 0.72, -w * 1.25), p(l, 0.0), p(l * 0.72, w * 1.25), p(l * 0.62, w * 0.5)], q + 0.018, q + 0.030)
    prisma(NE, giro(0, CQ, 0.036, 0.036, 10), q, q + 0.040)
    lontana(QU, giro(0, CQ, RQ, RQ, 12), f, q + 0.004, False)


def fianchi():
    """fianco sud: due sfiati inclinati e il pluviale con la tramoggia; quello nord e il retro sono coperti dalle case e lasciati lisci."""
    with faccia((-W2 + 0.012, P), (-W2 + 0.012, 0.0)) as h:
        z = lambda d: d + h                              # da d (profondità) a x sul fianco
        for d, zc in ((-1.62, 9.35), (-4.65, 9.25)):        # buchi storti, tagliati di sbieco nella pietra
            c, n, l, m = z(d), math.radians(-48), 0.20, 0.10
            q = [(c + a * math.cos(n) - e * math.sin(n), zc + a * math.sin(n) + e * math.cos(n)) for a, e in ((-l, -m), (l, -m), (l, m), (-l, m))]
            prisma(BU, q, -0.02, 0.006)
            nastro(CO, [q[3], q[2]], 0.035, -0.02, 0.020)
        x = z(-3.6)
        prisma(RM, [(x - 0.07, 12.20), (x + 0.07, 12.20), (x + 0.13, 12.42), (x - 0.13, 12.42)], 0.0, 0.16)
        with faccia((-h, 0.075), (h, 0.075)):
            tube(RM, (x, 12.22, 0.0), (x, 4.6, 0.0), 0.050, seg=8)
            for zz in (11.4, 9.4, 7.8, 6.2):
                tube(FE, (x, zz, 0.0), (x, zz + 0.04, 0.0), 0.060, seg=8)
        lontana(RM, rett(x - 0.05, x + 0.05, 4.6, 12.4), 0.0, 0.10)


# ---- campanile a vela ------------------------------------------------------------------------------------------------------------------------
DV0, DV1 = -0.88, -0.16
CIMA = [(1.10, 16.43), (0.98, 16.43), (0.82, 16.435), (0.70, 16.49), (0.56, 16.575), (0.42, 16.66), (0.28, 16.725), (0.14, 16.765), (0.0, 16.78)]


def vela():
    vano = [(-0.40, 12.955), (0.33, 12.955), (0.33, 15.80), (0.31, 15.88), (0.24, 15.92), (0.17, 16.05), (-0.24, 16.05), (-0.31, 15.92), (-0.38, 15.88), (-0.40, 15.80)]
    sagoma = [(0.0, 16.74), (0.14, 16.725), (0.28, 16.69), (0.42, 16.625), (0.56, 16.54), (0.70, 16.45), (0.82, 16.39), (1.03, 16.39), (1.03, 12.90)]
    alto = specchia(sagoma, 0.0)
    solido(VE, alto[:-1] + [alto[-1]], [([(x, max(z, 12.96)) for x, z in vano], None)], DV0, DV1)
    DV = -0.30                                             # le volute stanno un palmo dietro il filo della vela
    for s in LAT:                                          # spalle basse, riccioli
        a, b = sorted((s * 1.00, s * 1.46))
        box(VE, a, b, 12.90, 13.44, DV0 + 0.01, DV1 - 0.01)
        a, b = sorted((s * 1.028, s * 1.47))
        prisma_lato(SP, a, b, [(DV0, 13.43), (DV1, 13.43), (DV1, 13.475), ((DV0 + DV1) / 2, 13.50), (DV0, 13.475)])
        # gambo a esse: dal ricciolo grande in basso al ricciolino che si stacca in alto
        gambo = [(s * 1.03, 13.49), (s * 1.24, 13.50), (s * 1.30, 13.60), (s * 1.26, 13.80), (s * 1.15, 13.92), (s * 1.12, 14.02), (s * 1.155, 14.10), (s * 1.15, 14.20), (s * 1.08, 14.24), (s * 1.03, 14.20)]
        prisma(VE, curva(gambo, 3) if s > 0 else curva(gambo, 3)[::-1], DV - 0.15, DV - 0.01)
        lathe_piano(VE, s * 1.290, 13.665, 0.155, DV - 0.16, DV, 16)
        lathe_piano(VE, s * 1.115, 14.165, 0.070, DV - 0.16, DV, 10)
        d0, d1 = DV - 0.01, DV + 0.040
        chiocciola(CC, s * 1.290, 13.665, 0.155, d0, d1, s, 1.75, 0.26)
        chiocciola(CC, s * 1.115, 14.165, 0.070, d0, d1, -s, 1.3, 0.34)
        nastro(CC, curva([(s * 1.17, 13.815), (s * 1.10, 13.92), (s * 1.085, 14.02), (s * 1.12, 14.10)], 3), 0.045, d0, d1)
        balla(CC, s * 1.290, 13.665, d1, 0.032, 6)
    # ghiera del vano: due fasce
    for e, d in ((0.062, 0.030), (0.118, 0.016)):
        for q0, q1 in ((DV1 - 0.03, DV1 + d), (DV0 - d, DV0 + 0.03)):
            f = [(-0.40, 12.93), (-0.40, 15.80), (-0.38, 15.88), (-0.31, 15.92), (-0.24, 16.05), (0.17, 16.05), (0.24, 15.92), (0.31, 15.88), (0.33, 15.80), (0.33, 12.93)]
            nastro(CC, allarga(f, e / 2 if e < 0.1 else 0.09), 0.062 if e < 0.1 else 0.056, q0, q1)
    # cornice in cima: fascia sottile, gola, listello; gira anche sui fianchi
    c = CIMA + [(-x, z) for x, z in CIMA[::-1][1:]]
    for e, w, sp, g in ((-0.055, 0.05, 0.035, 0.035), (-0.012, 0.05, 0.085, 0.09), (0.028, 0.045, 0.130, 0.155)):
        pt = [(x * (1.03 + g) / 1.10, z + e) for x, z in c]
        nastro(CO, pt, w, DV0 - sp, DV1 + sp)
    nastro(SP, [(x * 1.18 / 1.10, z + 0.056) for x, z in c], 0.022, DV0 - 0.120, DV1 + 0.122)
    # cubetto e banderuola
    m = -0.21
    prisma(VE, [(-0.20, 16.76), (0.20, 16.76), (0.135, 16.95), (0.10, 17.055), (-0.10, 17.055), (-0.135, 16.95)], m - 0.16, m + 0.16)
    tube(FE, (0.0, 17.03, m), (0.0, 18.02, m), 0.011, seg=5)
    for z, l in ((17.82, 0.075), (17.90, 0.055)):
        tube(FE, (-l, z - 0.01, m), (l, z + 0.01, m), 0.008, seg=5)
    ball(FE, 0.0, 18.02, m, 0.016, 6)
    kit.add(FE, [kit.P(x, z, m + e) for e in (0.004, -0.004) for x, z in ((0.01, 17.29), (0.16, 17.27), (0.12, 17.31), (0.16, 17.35), (0.01, 17.36))], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]])
    campane()


def allarga(pl, e):
    """sposta una linea aperta in fuori di e (il vano sta in mezzo)."""
    out = []
    for i, (x, z) in enumerate(pl):
        n = np.zeros(2)
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < len(pl):
                t = np.array(pl[b]) - np.array(pl[a])
                n += np.array((-t[1], t[0])) / np.linalg.norm(t)
        n /= max(np.linalg.norm(n), 1e-6)
        out.append((x + n[0] * e, z + n[1] * e))
    return out


def campane():
    m, c = (DV0 + DV1) / 2 + 0.02, -0.033
    prof = [(0.0, 1.0), (0.05, 1.0), (0.11, 0.90), (0.26, 0.73), (0.52, 0.62), (0.76, 0.58), (0.88, 0.51), (0.95, 0.34), (1.0, 0.10)]
    for z, k, h, cz in ((13.82, 0.355, 0.72, 14.55), (14.80, 0.305, 0.56, 15.38)):
        lathe(BZ, c, m, z, [(a * h, r * k) for a, r in prof], seg=20)
        lathe(BU, c, m, z + 0.015, [(0.0, 0.93 * k), (0.03, 0.02)], seg=12)
        for e in (0.16, 0.62, 0.66):
            lathe(BZ, c, m, z, [(e * h, 0.655 * k if e > 0.3 else 0.875 * k), ((e + 0.025) * h, 0.655 * k if e > 0.3 else 0.865 * k)], seg=20)
        lathe(FE, c, m, z - 0.10, [(0.0, 0.020), (0.035, 0.044), (0.08, 0.034), (0.12, 0.013), (0.24, 0.013)], seg=6)
        # ceppo di legno coi tiranti di ferro, da stipite a stipite
        box(LG, -0.395, 0.325, cz, cz + 0.155, m - 0.11, m + 0.11)
        box(LG, -0.30, 0.23, cz + 0.15, cz + 0.235, m - 0.085, m + 0.085)
        for e in (-0.13, 0.0, 0.13):
            box(FE, c + e - 0.018, c + e + 0.018, z + h - 0.03, cz + 0.25, m - 0.118, m + 0.118)
        for e in (-0.26, 0.19):
            tube(FE, (e, cz + 0.20, m), (e, cz + 0.29, m), 0.012, seg=5)
        lontana(LG, rett(-0.39, 0.32, cz, cz + 0.20), m - 0.1, m + 0.1)
        lontano_tornito(BZ, c, m, [(z, k), (z + 0.24 * h, 0.74 * k), (z + 0.86 * h, 0.52 * k), (z + h, 0.1 * k)], 7)


def masse():
    def f():
        box(LB, -W1, W1, -0.5, 7.2, P, 0.0)
        box(CA, CX, -1.5, -0.5, 5.10, P, CF)
        box(CA, CX, -1.5, 5.0, 5.65, -0.16, -0.04)
        box(CO, -1.72, 1.72, 7.2, 7.45, -0.3, 0.18)
        box(LA, -W2, W2, 7.2, 12.7, P, 0.0)
        box(CO, -1.68, 1.68, 12.7, 12.95, P - 0.16, 0.16)
        box(VE, -1.30, 1.10, 12.9, 13.7, P + 0.12, -3.45)
        for s in LAT:
            a, b = sorted((s * 0.37, s * 1.05))
            box(VE, a, b, 12.9, 16.4, DV0, DV1)
            a, b = sorted((s * 1.0, s * 1.45))
            box(VE, a, b, 12.9, 13.8, DV0, DV1)
        box(VE, -1.1, 1.1, 16.05, 16.8, DV0, DV1)
    solo_urto(f)


# ---- texture -----------------------------------------------------------------------------------------------------------------------------------
def conci_vivi(nome, corsi, tinte, seme, velo=0.0, malta=1.10, largo=(38, 62), n=256):
    """conci restaurati: ognuno col suo colore fra il dorato, il rosato e il bruno, giunti di malta chiara; velo = quanto intonaco è rimasto sopra."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    base = np.array(kit.COLORS[nome])
    t = np.zeros((n, n, 3))
    bordo = np.zeros((n, n), bool)
    passi = np.round(np.linspace(0, n, corsi + 1)).astype(int)
    tinte = np.array(tinte)
    for z0, z1 in zip(passi, passi[1:]):
        tagli = np.cumsum(rng.integers(largo[0], largo[1], 12))
        lim = [0, *tagli[tagli < n - 20].tolist(), n]
        gira = int(rng.integers(0, n))
        for a, b in zip(lim, lim[1:]):
            q = (y >= z0) & (y < z1) & ((x + gira) % n >= a) & ((x + gira) % n < b)
            c = tinte[rng.choice(len(tinte), p=np.array([4, 4, 3, 2, 1][:len(tinte)]) / sum([4, 4, 3, 2, 1][:len(tinte)]))]
            t[q] = c * rng.uniform(0.94, 1.05)
            bordo |= q & (((x + gira) % n == a) | (y == z0))
    macchia = nebbia(rng, n, 1.5)
    k = 0.90 + 0.20 * nebbia(rng, n, 1.1)
    t *= np.stack((k ** 0.6, k, k ** 1.4), -1)          # le ombre della pietra sono calde, non grigie
    t[bordo] = t[bordo] * 0.35 + 0.65 * malta
    v = np.clip((macchia - (1 - velo)) * 4, 0, 1)[..., None] * 0.85
    t = t * (1 - v) + v * (np.array((1.01, 1.01, 1.00)) * (0.95 + 0.10 * nebbia(rng, n, 0.9))[..., None])
    t *= 1 + rng.uniform(-0.035, 0.035, (n, n))[..., None]
    t[rng.random((n, n)) < 0.012] *= 0.80
    return salva(nome, np.clip(base * t, 0, 1), FILE)


CALDE = ((1.01, 1.02, 1.00), (1.00, 0.985, 0.96), (1.035, 0.950, 0.92), (0.96, 0.91, 0.85), (0.94, 0.835, 0.74))


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    basso(D)
    casetta()
    alto()
    vela()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.115
    ob["lod1_fermi"] = ",".join((LB, MB, LA, MA, FI, TI, NE, QU, BU, VT, CA, GR))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1799, {
        CO: r(0.13, 0.010), CC: r(0.09, 0.004), SP: r(0.22, 0.04), TI: r(0.08, 0.004), AR: r(0.12, 0.01), ST: r(0.11, 0.01), SL: r(0.11, 0.01), QU: r(0.07, 0.0), OR: r(0.06, 0.0), NE: r(0.03, 0.0), BZ: ("colature", 128, 0.22, (0.36, 0.42, 0.33)),
        LG: r(0.16, 0.0), VT: r(0.10, 0.0), FE: r(0.08, 0.0), BU: r(0.05, 0.0), RM: r(0.10, 0.0), LM: ("colature", 128, 0.10, (0.62, 0.56, 0.42)), GR: r(0.08, 0.0), VD: r(0.25, 0.0), CT: r(0.12, 0.0), GI: r(0.04, 0.0), BI: r(0.05, 0.0)})
    img[MB] = conci_vivi(MB, 11, CALDE, 5, 0.10)
    img[LB] = conci_vivi(LB, 11, CALDE[:4], 8, 0.12)
    img[CA] = conci_vivi(CA, 11, ((1.01, 1.00, 0.97), (1.05, 1.07, 1.10), (0.975, 0.93, 0.86), (0.95, 0.88, 0.79), (1.02, 0.96, 0.92)), 27, 0.14)
    img[MA] = conci_vivi(MA, 11, CALDE[:3], 11, 0.60, 1.03)
    img[LA] = conci_vivi(LA, 10, CALDE[:3], 14, 0.45, 1.05)
    img[FI] = conci_vivi(FI, 12, CALDE[:3], 17, 0.80, 1.02)
    img[VE] = conci_vivi(VE, 8, CALDE[:2], 21, 0.60, 1.02)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
