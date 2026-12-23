"""
Cattedrale di Santa Maria Assunta a Nardò: facciata a due ordini di Ferdinando Sanfelice (1725), navata coi tetti di coppi,
campanile medievale col piano ottocentesco e la balaustrata, cappellone esagonale di San Gregorio Armeno.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/nardo_cattedrale.blend --python Modelli/nardo_cattedrale.py [-- bozza]
    blender -b Modelli/nardo_cattedrale.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto della facciata risolte insieme (Tools/sorgenti/nardo_cattedrale/misure.json); pianta, gronde e campanile dalla carta tecnica
regionale 1:5.000 e dalle ortofoto. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z dal lastricato della piazza, d sporgenza dal muro bianco dell'ordine inferiore (dietro è negativo).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, dentelli, lato, prisma, quattro  # noqa: E402
from galatone_crocifisso import ricciolo  # noqa: E402
from kit import ball, box, disc, lathe, tube, wedge  # noqa: E402
from scultura import anello, arco, arco_muro, chiocciola, corsa, curva, lastra, muro_forato, nastro, posa, sagoma, scolpisci, scosta, specchia, su_faccia, tornito  # noqa: E402

ID = "nardo_cattedrale"
P_ = "ncd_"
MU, ME, MF, MC, CO, SC, ZO, FI, FM = (P_ + n for n in ("muro", "membri", "fusti", "conci", "cornice", "cornice_scura", "zoccolo", "ornati", "metope"))
LP, LT, LE, VE, FE, BU, GR = (P_ + n for n in ("lapide", "lettere", "porta", "vetro", "ferro", "buio", "gradino"))
FL, FC, PN, TE, TT = (P_ + n for n in ("fianco", "fianco_cornici", "navata", "coppi", "terrazza"))
TM, TP, TC = (P_ + n for n in ("torre_medievale", "torre_alta", "torre_cornici"))
SB, SG, SR, SN = (P_ + n for n in ("smalto_blu", "smalto_oro", "smalto_rosso", "smalto_nero"))
kit.COLORS.update({
    MU: (0.92, 0.89, 0.83), ME: (0.85, 0.78, 0.68), MF: (0.88, 0.81, 0.72), MC: (0.83, 0.75, 0.65), CO: (0.80, 0.71, 0.59), SC: (0.62, 0.54, 0.44), ZO: (0.69, 0.49, 0.30),
    FI: (0.79, 0.68, 0.55), FM: (0.63, 0.58, 0.51), LP: (0.86, 0.84, 0.81), LT: (0.30, 0.25, 0.21), LE: (0.47, 0.53, 0.43), VE: (0.27, 0.285, 0.31), FE: (0.15, 0.15, 0.16),
    BU: (0.06, 0.05, 0.05), GR: (0.70, 0.63, 0.54), FL: (0.87, 0.74, 0.63), FC: (0.74, 0.65, 0.53), PN: (0.89, 0.82, 0.71), TE: (0.72, 0.49, 0.36), TT: (0.72, 0.67, 0.58),
    TM: (0.68, 0.62, 0.53), TP: (0.70, 0.62, 0.50), TC: (0.57, 0.50, 0.40),
    SB: (0.12, 0.30, 0.62), SG: (0.85, 0.66, 0.20), SR: (0.62, 0.14, 0.12), SN: (0.08, 0.08, 0.09)})
kit.TILE.update({MU: 5.0, ME: 3.0, MF: 3.3, MC: 3.3, CO: 3.0, SC: 3.0, ZO: 3.0, FI: 1.5, FM: 3.0, LP: 2.0, LE: 2.4, VE: 1.0, FE: 1.0, BU: 1.0, GR: 2.4, FL: 5.0, FC: 3.0, PN: 4.0, TE: 2.4, TT: 4.0,
                 TM: 3.6, TP: 3.3, TC: 3.0, SB: 1.0, SG: 1.0, SR: 1.0, SN: 1.0})
A, B = (-12.0, -12.0), (12.0, -12.0)                       # il punto del luogo sta 12 m dietro la facciata

SOGLIA = 0.50                                              # il pianerottolo davanti alle porte
CP, CO_X = 8.20, 8.10                                      # assi delle porte laterali e degli oculi
ANGOLO = [(11.35, 0.0), (11.78, -0.05), (12.18, -0.24), (12.46, -0.52), (12.65, -0.92)]     # smusso curvo verso il fianco sud


def pulita(pl):
    return [p for i, p in enumerate(pl) if i == 0 or math.dist(p, pl[i - 1]) > 1e-6]


def lati(pl, s):
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def riquadro(mat, x0, x1, z0, z1, l, d0, d1):
    """listello a cornice."""
    box(mat, x0, x1, z1 - l, z1, d0, d1)
    box(mat, x0, x1, z0, z0 + l, d0, d1)
    box(mat, x0, x0 + l, z0 + l, z1 - l, d0, d1)
    box(mat, x1 - l, x1, z0 + l, z1 - l, d0, d1)


def ovale(x, z, a, b, n=24):
    return [(x + a * math.cos(2 * math.pi * i / n), z + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---- ordine inferiore ----------------------------------------------------------------------------------------------------
# lesene: (x0, x1, sporgenza) e contropilastri
LESENE = [(3.60, 4.55, 0.55), (5.10, 6.03, 0.30), (10.12, 11.20, 0.35)]
CONTRO = [(3.27, 4.80, 0.34), (4.80, 6.28, 0.14), (9.90, 11.35, 0.12)]
# pianta della trabeazione, metà destra; a sinistra il muro va dritto fino al palazzo vescovile
TRAB = [(0.0, 0.26), (1.98, 0.26), (1.98, 0.14), (2.50, 0.14), (2.50, 0.0), (3.27, 0.0), (3.27, 0.34), (3.60, 0.34), (3.60, 0.55), (4.55, 0.55), (4.55, 0.34), (4.80, 0.34), (4.80, 0.14), (5.10, 0.14), (5.10, 0.30),
        (6.03, 0.30), (6.03, 0.14), (6.28, 0.14), (6.28, 0.0), (9.90, 0.0), (9.90, 0.12), (10.12, 0.12), (10.12, 0.35), (11.20, 0.35), (11.20, 0.12), (11.35, 0.12)]
CORN = [(0.0, 0.34), (2.02, 0.34), (2.02, 0.10), (3.62, 0.10), (3.62, 0.52), (4.50, 0.52), (4.50, 0.30), (6.00, 0.30), (6.00, 0.0), (10.14, 0.0), (10.14, 0.34), (11.10, 0.34)]
CODA_D, CODA_S = [*ANGOLO, (12.68, -1.6)], [(-12.25, 0.0)]


def intera(mezza, destra, sinistra=None):
    m = [(-x, d) for x, d in mezza[::-1]]
    if sinistra:
        m = [*sinistra, (m[0][0], sinistra[-1][1]), *m]
    return pulita(m + list(mezza) + destra)


def lesena_bassa(B_, s, x0, x1, d, z0=1.75):
    a, b = X(s, x0, x1)
    pl = [(a, -0.05), (a, d), (b, d), (b, -0.05)]
    corsa(MF, pl, [(0.0, z0), (0.0, 8.06)], -0.3)
    # capitello tuscanico con le roselline nel collarino
    corsa(ME, pl, [(0.0, 8.00), (0.05, 8.02), (0.05, 8.07), (0.0, 8.09), (0.0, 8.30), (0.04, 8.31), (0.04, 8.35), (0.12, 8.44), (0.15, 8.44), (0.15, 8.56), (0.0, 8.57)], -0.3)
    for k in (-1, 1):
        posa(FI, B_["fiore"], (a + b) / 2 + k * (b - a) * 0.27, 8.195, d - 0.01, 0.42)


def lontana(mat, x0, x1, z0, z1, d):
    """lastrina che si vede solo da lontano, al posto dei pezzetti fini."""
    p = lambda x, z, e: kit.P(x, z, d - 0.06 + e)
    scultura.lontano(mat, [p(x0, z0, 0.06), p(x1, z0, 0.06), p(x1, z1, 0.06), p(x0, z1, 0.06), p(x0, z0, 0.0), p(x1, z0, 0.0), p(x1, z1, 0.0), p(x0, z1, 0.0)],
                     [[0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], 1)


def triglifo(x, d, w=0.46):
    lontana(ME, x - w / 2, x + w / 2, 9.0, 9.95, d + 0.09)
    box(ME, x - w / 2, x + w / 2, 9.02, 9.93, d - 0.02, d + 0.035)
    for k in (-1, 0, 1):
        box(ME, x + k * w / 3 - w * 0.115, x + k * w / 3 + w * 0.115, 9.02, 9.80, d + 0.03, d + 0.075)
    box(ME, x - w / 2 - 0.03, x + w / 2 + 0.03, 9.86, 9.95, d, d + 0.10)
    for k in range(5):
        kit.wedge(ME, x + (k - 2) * w / 5 - 0.032, x + (k - 2) * w / 5 + 0.032, [(d, 8.80), (d + 0.115, 8.80), (d + 0.085, 8.90), (d, 8.90)])


ARCHI = [(0.012, 8.55), (0.012, 8.69), (0.025, 8.70), (0.025, 8.88), (0.06, 8.90), (0.10, 8.93), (0.10, 9.02), (0.0, 9.03)]
SOTTO = [(0.02, 9.90), (0.06, 9.93), (0.06, 9.98), (0.14, 10.05), (0.20, 10.07), (0.20, 10.13), (0.24, 10.14)]
GOCC = [(0.24, 10.12), (0.56, 10.14), (0.58, 10.12), (0.58, 10.33), (0.61, 10.34)]
CIMA = [(0.60, 10.33), (0.63, 10.37), (0.65, 10.45), (0.71, 10.52), (0.73, 10.52), (0.73, 10.60), (0.45, 10.66), (-0.25, 10.68)]


def ordine_basso(S, B_, sol):
    sol(True)
    muro_forato(MU, -3.30, 3.30, 0.30, 8.6, [(-1.42, 0.45), (1.42, 0.45), (1.42, 6.60), (-1.42, 6.60)], -1.0, 0.0)
    for s in (-1, 1):
        c, o = s * CP, s * CO_X
        a, b = X(s, 3.30, 11.35)
        muro_forato(MU, a, b, 0.30, 5.35, [(c - 1.12, 0.45), (c + 1.12, 0.45), (c + 1.12, 4.96), (c - 1.12, 4.96)], -1.0, 0.0)
        muro_forato(MU, a, b, 5.35, 8.6, ovale(o, 7.0, 1.20, 1.20, 28), -1.0, 0.0)
    box(MU, -12.25, -11.35, 0.0, 8.6, -1.0, 0.0)
    lastra(MU, [*ANGOLO, (12.68, -1.6), (11.35, -1.6)], 0.0, 10.4)
    box(FM, -12.25, 11.35, 8.6, 10.4, -1.0, 0.0)
    corsa(ME, [*ANGOLO, (12.68, -1.6)], [(0.012, 9.0), (0.012, 9.95)])
    sol(False)
    for s in (-1, 1):
        for (x0, x1, d), (y0, y1, e) in zip(LESENE, CONTRO):
            box(MF, *X(s, y0, y1), 1.70, 8.58, -0.1, e)
            lesena_bassa(B_, s, x0, x1, d)
            box(FM, *X(s, y0, y1), 9.0, 9.95, -0.1, e)
            box(ME, *X(s, x0, x1), 9.0, 9.95, -0.1, d)
            triglifo(s * (x0 + x1) / 2, d, 0.52)
        for x in (6.72, 7.86, 9.00):
            triglifo(s * x, 0.0)
        # testina scura accanto alla lesena
        posa(FI, B_["testina_piccola"], s * 6.36, 9.52, 0.02, 0.55)
        zoccolo(s)
        porta_laterale(B_, s)
        oculo(s)
    trab = intera(TRAB, CODA_D, CODA_S)
    corn = intera(CORN, CODA_D, CODA_S)
    corsa(ME, trab, ARCHI)
    corsa(ME, trab, SOTTO)
    corsa(CO, corn, GOCC, -0.4)
    corsa(SC, corn, CIMA, -0.5)
    box(ME, -1.98, 1.98, 9.0, 9.95, -0.1, 0.26)
    for s in (-1, 1):
        box(ME, *X(s, 1.98, 2.50), 9.0, 9.95, -0.1, 0.14)
        triglifo(s * 2.24, 0.14, 0.40)


def zoccolo(s):
    """fascia di carparo e piedistalli delle lesene."""
    for x0, x1, d in ((2.60, 3.10, 0.07), (6.50, 7.02, 0.07), (9.38, 9.72, 0.07)):
        box(ZO, *X(s, x0 - 0.35, x1 + 0.35) if x0 > 3 else X(s, x0, x1 + 0.3), 0.0, 1.18, -0.05, d)
        box(ZO, *X(s, x0 - 0.35, x1 + 0.35) if x0 > 3 else X(s, x0, x1 + 0.3), 1.18, 1.27, -0.05, d + 0.035)
    prof = [(0.12, 0.0), (0.12, 0.78), (0.08, 0.80), (0.06, 0.84), (0.06, 1.48), (0.10, 1.52), (0.14, 1.60), (0.14, 1.70), (0.04, 1.76)]
    corsa(ZO, lati(pulita([(3.27, -0.05), (3.27, 0.36), (3.56, 0.36), (3.56, 0.56), (4.60, 0.56), (4.60, 0.32), (6.18, 0.32), (6.18, -0.05)]), s), prof, -0.3)
    corsa(ZO, lati([(9.96, -0.05), (9.96, 0.36), (11.28, 0.36), (11.28, -0.05)], s), prof, -0.3)
    if s > 0:
        corsa(ZO, [(11.3, 0.0), *ANGOLO, (12.68, -1.6)], [(0.07, 0.0), (0.07, 1.18), (0.10, 1.19), (0.10, 1.27), (0.0, 1.29)])
    else:
        corsa(ZO, [(-12.25, 0.0), (-11.3, 0.0)], [(0.07, 0.0), (0.07, 1.18), (0.10, 1.19), (0.10, 1.27), (0.0, 1.29)])


def anta(c, w, z0, z1, d, righe):
    """porta di legno verde a due battenti: tavolato liscio con le giunte e poche borchie."""
    box(LE, c - w, c + w, z0, z1, d - 0.10, d)
    box(BU, c - 0.012, c + 0.012, z0, z1, d, d + 0.004)
    for z in righe:
        box(BU, c - w, c + w, z - 0.006, z + 0.006, d, d + 0.003)


def porta_laterale(B_, s):
    c = s * CP
    anta(c, 1.10, SOGLIA, 4.95, -0.42, (1.45, 2.40, 3.35, 4.20))
    vano = [(c - 1.08, SOGLIA), (c - 1.08, 4.92), (c + 1.08, 4.92), (c + 1.08, SOGLIA)]
    fuori = [(c - 1.42, SOGLIA), (c - 1.42, 5.26), (c + 1.42, 5.26), (c + 1.42, SOGLIA)]
    anello_aperto(ME, vano, fuori, [(0.0, -0.35), (0.0, 0.05), (0.25, 0.05), (0.32, 0.09), (0.68, 0.09), (0.76, 0.13), (1.0, 0.15), (1.0, -0.05)])
    # mostra esterna con le orecchie in alto: un gradino al centro e due ricaschi ai lati
    linea = [(-1.74, 3.95), (-1.74, 5.42), (-1.02, 5.42), (-1.02, 5.58), (1.02, 5.58), (1.02, 5.42), (1.74, 5.42), (1.74, 3.95)]
    prisma(ME, [(c + x, z) for x, z in ((-1.70, 3.95), (-1.70, 5.40), (-1.0, 5.40), (-1.0, 5.55), (1.0, 5.55), (1.0, 5.40), (1.70, 5.40), (1.70, 3.95), (1.46, 3.95), (1.46, 5.2), (-1.46, 5.2), (-1.46, 3.95))], -0.05, 0.05)
    for a, e in ((0.0, 0.10), (0.05, 0.15)):
        prof = [(-0.05 + a, e - 0.02), (-0.03 + a, e), (0.03 + a, e), (0.05 + a, e - 0.03)]
        sagoma(ME, [(c + x, z) for x, z in linea], prof, 0.0, -0.05)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 1.44, c + q * 1.62)), 1.2, 3.95, -0.05, 0.045)
        prisma(ME, [(c + q * 1.44, 3.55), (c + q * 1.80, 3.95), (c + q * 1.44, 3.95)], -0.05, 0.07)


def anello_aperto(mat, dentro, fuori, prof):
    """come scultura.anello ma senza la soglia: mostre delle porte che finiscono a terra."""
    n, m, v = len(dentro), len(prof), []
    for (xa, za), (xb, zb) in zip(dentro, fuori):
        v += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, d) for t, d in prof]
    f = [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n - 1) for k in range(m)]
    kit.add(mat, v, f + [list(range(m)), list(range((n - 1) * m, n * m))[::-1]])


def vetrata(xc, zc, contorno, d, r, m=0.045):
    """vetro grigio-blu con la raggiera di ferro: otto raggi doppi e il cerchietto al centro. contorno(t) = distanza del bordo dal centro."""
    n = 48
    prisma(VE, [(xc + contorno(2 * math.pi * i / n) * math.cos(2 * math.pi * i / n), zc + contorno(2 * math.pi * i / n) * math.sin(2 * math.pi * i / n)) for i in range(n)], d - 0.05, d)
    for i in range(8):
        t = math.pi * i / 4
        c, s_, e = math.cos(t), math.sin(t), contorno(t)
        for q in (-1, 1):
            o = q * m
            pts = [(xc + r * c - s_ * o, zc + r * s_ + c * o), (xc + e * c - s_ * o, zc + e * s_ + c * o)]
            nastro(FE, pts, 0.022, d - 0.01, d + 0.035)
    arco(FE, xc, zc, r, r, 0.035, d - 0.01, d + 0.045, n=20, t1=2 * math.pi)
    for i in range(4):                                     # da lontano: quattro aste sole
        t = math.pi * i / 4
        c, s_, a, b = math.cos(t), math.sin(t), contorno(t) * 0.97, contorno(t + math.pi) * 0.97
        v = [kit.P(xc + u * c - s_ * o, zc + u * s_ + c * o, d + 0.03) for u, o in ((-b, -0.06), (a, -0.06), (a, 0.06), (-b, 0.06))]
        scultura.lontano(FE, v, [[0, 1, 2, 3]], 1)


def oculo(s):
    o = s * CO_X
    tornito(ME, o, 7.0, [(0.98, -0.42), (1.00, -0.34), (1.05, -0.05), (1.07, 0.06), (1.13, 0.11), (1.20, 0.09), (1.25, 0.10), (1.33, 0.16), (1.40, 0.13), (1.43, 0.08), (1.43, -0.05), (1.22, -0.06), (1.22, -0.42)], 44)
    vetrata(o, 7.0, lambda t: 1.02, -0.32, 0.22)
    # filetti a riquadro, con le corde curve attorno alla mostra
    for q in (-1, 1):
        for z in (1, -1):
            pts = [(o + q * 1.66, 7.0 + z * 0.30), (o + q * 1.62, 7.0 + z * 0.62), (o + q * 1.50, 7.0 + z * 0.92)]
            nastro(ME, pts + [(o + q * 1.36, 7.0 + z * 1.12)], 0.045, -0.02, 0.03)
            nastro(ME, [(o + q * 1.36, 7.0 + z * 1.12), (o + q * 1.70, 7.0 + z * 1.12)], 0.045, -0.02, 0.03)
            nastro(ME, [(o + q * 1.70, 7.0 + z * 1.14), (o + q * 1.70, 7.0 + z * 0.30)], 0.045, -0.02, 0.03)


def portale(S, B_, sol):
    """mostra liscia, lesene col solco e capitello a volute, architrave con la lapide, cornice che si alza ad arco."""
    anta(0.0, 1.40, SOGLIA, 6.60, -0.42, (1.35, 2.30, 3.25, 4.22, 5.20))
    box(BU, -0.62, 0.62, SOGLIA, 4.22, -0.42, -0.41)       # il portello aperto sul buio della chiesa
    riquadro(LE, -0.70, 0.70, SOGLIA - 0.1, 4.30, 0.07, -0.42, -0.36)
    box(LE, 0.56, 0.62, SOGLIA, 4.22, -0.42, -0.22)
    vano = [(-1.38, SOGLIA), (-1.38, 6.55), (1.38, 6.55), (1.38, SOGLIA)]
    fuori = [(-1.70, SOGLIA), (-1.70, 6.88), (1.70, 6.88), (1.70, SOGLIA)]
    anello_aperto(ME, vano, fuori, [(0.0, -0.36), (0.0, 0.12), (0.20, 0.14), (0.40, 0.14), (0.46, 0.19), (0.80, 0.19), (0.86, 0.24), (1.0, 0.24), (1.0, -0.05)])
    # architrave liscio e lunetta con la lapide
    box(ME, -2.30, 2.30, 6.86, 7.16, -0.05, 0.22)
    box(ME, -1.72, 1.72, 7.14, 7.24, -0.05, 0.34)
    prisma(MU, [(-1.75, 7.2), (1.75, 7.2), (1.75, 7.9)] + [(1.62 * math.cos(t), 7.75 + 0.98 * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))] + [(-1.75, 7.9)], -0.05, 0.22)
    orlo = [(-1.42, 7.26), (1.42, 7.26), (1.36, 7.42), (1.20, 7.55), (1.17, 7.72), (1.02, 7.98), (0.76, 8.20), (0.42, 8.36), (0.0, 8.42), (-0.42, 8.36), (-0.76, 8.20), (-1.02, 7.98), (-1.17, 7.72), (-1.20, 7.55), (-1.36, 7.42)]
    prisma(LP, orlo, 0.18, 0.27)
    righe = (("D · O · M", 8.27, 0.28), ("CATHEDRALEM BASILICAM", 8.17, 0.58), ("IN HONOREM", 8.08, 0.32), ("DEIPARAE IN COELUM ASSUMPTAE DICATAM", 7.97, 0.86), ("VETUSTATE AC TERRAEMOTU LABENTEM", 7.87, 0.88),
             ("ANTONIUS SANFELICIUS EPISCOPUS", 7.77, 0.86), ("A FUNDAMENTIS RESTITUIT", 7.67, 0.62), ("NOVAMQUE FACIEM ADIECIT ET ARAM", 7.57, 0.90), ("ANNO SALUTIS MDCCXXV", 7.47, 0.62))
    for t, z, w in righe:
        kit.inscription(t, -w, w, z, 0.062, 0.276, LT, res=2)
    for s in (-1, 1):
        # contropilastro, lesena col solco, voluta di fianco
        box(ME, *X(s, 1.68, 2.62), 1.2, 6.10, -0.05, 0.14)
        box(ME, *X(s, 1.78, 1.88), 1.27, 6.02, 0.10, 0.36)
        box(ME, *X(s, 2.18, 2.28), 1.27, 6.02, 0.10, 0.36)
        box(ME, *X(s, 1.86, 2.20), 1.27, 6.02, 0.10, 0.27)
        box(ME, *X(s, 1.98, 2.08), 1.45, 5.86, 0.26, 0.33)
        box(ZO, *X(s, 1.40, 1.70), SOGLIA, 1.16, -0.3, 0.27)
        box(ZO, *X(s, 1.70, 2.36), 0.0, 1.18, -0.05, 0.42)
        box(ZO, *X(s, 1.66, 2.40), 1.18, 1.29, -0.05, 0.46)
        box(ZO, *X(s, 2.36, 2.66), 0.0, 1.18, -0.05, 0.22)
        c = s * 2.03
        corsa(ME, [(c - 0.27, 0.0), (c - 0.27, 0.36), (c + 0.27, 0.36), (c + 0.27, 0.0)], [(0.0, 5.98), (0.04, 6.00), (0.04, 6.06), (0.01, 6.09), (0.0, 6.10)])
        box(ME, c - 0.25, c + 0.25, 6.06, 6.80, -0.05, 0.36)
        for q in (-1, 1):                                  # doppia voluta e foglia
            wedge(FI, c + q * 0.17 - 0.075, c + q * 0.17 + 0.075, [(0.30, 6.12), (0.42, 6.12), (0.43, 6.32), (0.46, 6.52), (0.56, 6.62), (0.60, 6.74), (0.56, 6.86), (0.44, 6.90), (0.30, 6.88)])
        posa(FI, B_["acanto"], c, 6.42, 0.38, 0.62)
        posa(FI, B_["conchiglia"], c, 6.74, 0.42, 0.30)
        e = s * 2.44
        ricciolo(FI, e, 6.62, 0.17, 0.0, 0.20, s, 0.05)
        ricciolo(FI, s * 2.41, 6.17, 0.10, 0.0, 0.18, -s, 0.04)
        nastro(FI, curva([(s * 2.57, 6.60), (s * 2.53, 6.42), (s * 2.42, 6.30), (s * 2.33, 6.18)], 3), 0.09, 0.0, 0.18)
        # dado, balaustrino schiacciato
        corsa(ME, [(c - 0.27, 0.0), (c - 0.27, 0.38), (c + 0.27, 0.38), (c + 0.27, 0.0)], [(0.04, 6.86), (0.10, 6.93), (0.10, 7.00), (0.03, 7.03), (0.03, 7.16), (0.08, 7.20), (0.08, 7.26), (0.0, 7.28)])
        lathe(ME, c, 0.16, 7.24, [(0.0, 0.26), (0.06, 0.30), (0.17, 0.35), (0.28, 0.32), (0.36, 0.23), (0.44, 0.20), (0.50, 0.25), (0.55, 0.25)], seg=14)
    # cornice: rigira sulle lesene e in mezzo sale ad arco
    prof = [(0.0, 7.74), (0.05, 7.76), (0.05, 7.82), (0.12, 7.88), (0.20, 7.90), (0.20, 7.95), (0.36, 7.98), (0.36, 8.09), (0.42, 8.13), (0.46, 8.19), (0.0, 8.24)]
    for s in (-1, 1):
        corsa(ME, lati([(1.52, 0.44), (2.24, 0.44), (2.24, -0.05)], s), prof, -0.3)
        box(ME, *X(s, 1.62, 2.24), 7.72, 8.1, -0.05, 0.42)
    centro, ra = [], 1.52
    n = 14
    for i in range(n + 1):
        x = -ra + 2 * ra * i / n
        t = abs(x) / ra
        centro.append((x, 7.74 + 0.74 * math.sin(math.pi / 2 * min(1.0, max(0.0, (1 - t) / 0.94))) ** 0.95))
    sagoma(ME, centro, [(z - 7.74, e) for e, z in prof], 0.44, -0.40)
    # cartella "una delle sette chiese" coi fianchi svasati
    box(ME, -2.02, 2.02, 8.66, 9.06, -0.05, 0.42)
    box(ME, -2.10, 2.10, 9.00, 9.10, -0.05, 0.47)
    fianco = [(1.66, 9.80), (1.62, 9.62), (1.66, 9.44), (1.76, 9.28), (1.94, 9.16), (2.02, 9.10)]
    prisma(ME, [(-x, z) for x, z in fianco] + fianco[::-1], -0.05, 0.40)
    box(ME, -1.72, 1.72, 9.78, 9.88, -0.05, 0.45)
    prisma(LP, [(-x + 0.10, z) for x, z in fianco[1:-1]] + [(x - 0.10, z) for x, z in fianco[1:-1][::-1]], 0.38, 0.415)
    kit.inscription("VNA EX SEPTEM ECCLESIIS", -1.48, 1.48, 9.46, 0.27, 0.42, LT)


def smalti():
    """i due ovali smaltati ai lati del portale: stemma del papa a sinistra, del vescovo a destra (semplificati)."""
    for s in (-1, 1):
        x, z, d = s * 4.18, 5.46, 0.55
        prisma(SN, ovale(x, z, 0.315, 0.525, 28), d - 0.02, d + 0.03)
        prisma(LP, ovale(x, z, 0.285, 0.495, 28), d, d + 0.036)
        e = d + 0.036
        sc = [(-0.13, 0.12), (0.13, 0.12), (0.13, -0.08), (0.08, -0.17), (0.0, -0.21), (-0.08, -0.17), (-0.13, -0.08)]
        if s < 0:
            for q in (-1, 1):
                nastro(SG, [(x - q * 0.17, z - 0.26), (x + q * 0.17, z + 0.20)], 0.035, d, e + 0.006)
            prisma(SG, [(x + a * 1.12, z + b * 1.12 - 0.02) for a, b in sc], d, e + 0.010)
            prisma(SB, [(x + a, z + b - 0.02) for a, b in sc], d, e + 0.016)
            prisma(SG, ovale(x, z - 0.03, 0.055, 0.055, 12), d, e + 0.022)
            prisma(LP, [(x - 0.09, z + 0.14), (x + 0.09, z + 0.14), (x + 0.075, z + 0.32), (x, z + 0.40), (x - 0.075, z + 0.32)], d, e + 0.014)
            for h in (0.17, 0.24, 0.31):
                box(SG, x - 0.092, x + 0.092, z + h - 0.012, z + h + 0.012, d, e + 0.020)
        else:
            box(SG, x - 0.012, x + 0.012, z - 0.40, z + 0.36, d, e + 0.006)
            box(SG, x - 0.07, x + 0.07, z + 0.30, z + 0.32, d, e + 0.006)
            prisma(SN, [(x - 0.23, z + 0.17), (x + 0.23, z + 0.17), (x + 0.22, z + 0.21), (x + 0.10, z + 0.23), (x + 0.08, z + 0.28), (x - 0.08, z + 0.28), (x - 0.10, z + 0.23), (x - 0.22, z + 0.21)], d, e + 0.012)
            prisma(SB, [(x + a, z + b - 0.04) for a, b in sc], d, e + 0.014)
            box(SG, x - 0.015, x + 0.015, z - 0.18, z + 0.04, d, e + 0.020)
            for q in (-1, 1):
                for h, k in ((0.08, 0), (-0.02, 1), (-0.12, 2)):
                    for j in range(k + 1):
                        disc(SN, x + q * (0.17 + (j - k / 2) * 0.045), z + h - 0.05, 0.020, d, e + 0.008, seg=6)


# ---- attico, volute, ordine superiore ------------------------------------------------------------------------------------
US = [(1.25, 0.20), (3.25, 0.20)]
USOPRA = [(0.0, 0.45), (1.25, 0.45), (1.25, 0.20), (3.25, 0.20), (3.25, 0.32), (3.38, 0.32), (3.38, 0.52), (4.20, 0.52), (4.20, 0.32), (4.85, 0.32), (4.85, 0.46), (5.44, 0.46), (5.44, 0.32), (5.75, 0.32)]
UCORN = [(0.0, 0.45), (1.25, 0.45), (1.25, 0.20), (3.36, 0.20), (3.36, 0.52), (4.22, 0.52), (4.22, 0.34), (4.80, 0.34), (4.80, 0.46), (5.46, 0.46), (5.46, 0.30), (5.75, 0.30)]
DIETRO = -1.10
UCODA = [(5.75, DIETRO + 0.02)]
FIN = [(0.0, 14.05), (0.52, 14.05), (0.92, 13.88), (1.22, 13.60), (1.40, 13.25), (1.45, 12.90), (1.45, 12.35), (1.38, 12.02), (1.16, 11.66), (0.84, 11.40), (0.62, 11.35), (0.0, 11.35)]
FIN_F = [(0.0, 14.62), (0.95, 14.56), (1.14, 14.26), (1.58, 14.12), (1.94, 13.98), (1.95, 13.40), (1.95, 12.30), (1.95, 11.76), (1.60, 11.46), (1.32, 11.10), (1.24, 10.92), (0.0, 10.92)]


def ordine_alto(S, B_, sol):
    # muro coi due vani
    sol(True)
    muro_forato(MU, -3.40, 3.40, 10.4, 14.95, specchia([(x * 1.03, 12.7 + (z - 12.7) * 1.03) for x, z in FIN]), DIETRO, 0.20)
    muro_forato(MC, -1.25, 1.25, 14.95, 17.1, ovale(0.0, 15.87, 0.36, 0.28, 20), DIETRO, 0.45)
    for s in (-1, 1):
        box(MU, *X(s, 1.25, 3.40), 14.95, 17.1, DIETRO, 0.20)
        box(MC, *X(s, 3.25, 5.75), 10.4, 17.1, DIETRO, 0.32)
    box(MU, -5.75, 5.75, 17.1, 18.1, DIETRO, 0.20)
    sol(False)
    box(MC, -1.25, 1.25, 14.40, 15.0, 0.1, 0.45)
    box(MC, -3.30, 3.30, 10.4, 11.32, 0.1, 0.27)
    box(MC, -3.30, 3.30, 11.32, 11.40, 0.1, 0.31)
    for s in (-1, 1):
        for x0, x1, d in ((3.38, 4.20, 0.52), (4.85, 5.44, 0.46)):
            a, b = X(s, x0, x1)
            corsa(MC, [(a, 0.0), (a, d), (b, d), (b, 0.0)], [(0.0, 11.6), (0.0, 16.4)], -0.25)
            corsa(ME, [(a, 0.0), (a, d), (b, d), (b, 0.0)], [(0.08, 10.5), (0.08, 11.50), (0.12, 11.54), (0.12, 11.62), (0.06, 11.68), (0.0, 11.72)], -0.25)
            corsa(ME, [(a, 0.0), (a, d), (b, d), (b, 0.0)], [(0.0, 16.12), (0.04, 16.14), (0.04, 16.19), (0.0, 16.21)], -0.25)
            w = b - a
            posa(FI, S["capitello"], (a + b) / 2, 16.20, d - 0.06, w / 1.6, 1, 0.92 / 1.5)
            box(ME, *X(s, x0, x1), 17.1, 17.82, 0.0, d)
        # base continua del contropilastro
        corsa(ME, lati([(3.27, 0.0), (3.27, 0.32), (5.75, 0.32), (5.75, DIETRO)], s), [(0.06, 10.5), (0.06, 11.48), (0.09, 11.52), (0.09, 11.60), (0.0, 11.66)], -0.2)
        # filetto dei campi bianchi: sotto la trabeazione e giù lungo il contropilastro
        pts = [(1.25, 16.56), (2.92, 16.56), (2.92, 11.40)]
        for o, e in ((0.0, 0.235), (0.10, 0.22)):
            nastro(ME, [(s * x, z) for x, z in [(1.25, 16.56 - o), (2.92 - o, 16.56 - o), (2.92 - o, 11.40)]], 0.045, 0.15, e)
    # oculetto ovale nel riquadro
    anello(ME, ovale(0, 15.87, 0.33, 0.25, 24), ovale(0, 15.87, 0.62, 0.49, 24), [(0.0, 0.05), (0.0, 0.40), (0.35, 0.46), (0.5, 0.50), (0.85, 0.52), (1.0, 0.48), (1.0, 0.40)])
    riquadro(ME, -0.80, 0.80, 15.24, 16.44, 0.07, 0.40, 0.49)
    prisma(VE, ovale(0, 15.87, 0.36, 0.28, 20), 0.0, 0.06)
    box(FE, -0.012, 0.012, 15.6, 16.14, 0.06, 0.08)
    finestrone(B_)
    # trabeazione: architrave, fregio bianco, cornice
    sopra, corn = intera(USOPRA, UCODA, None), intera(UCORN, UCODA, None)
    sopra, corn = [(-5.75, DIETRO + 0.02)] + sopra, [(-5.75, DIETRO + 0.02)] + corn
    corsa(MC, sopra, [(0.012, 17.08), (0.012, 17.22), (0.03, 17.23), (0.03, 17.36), (0.07, 17.40), (0.09, 17.40), (0.09, 17.46), (0.0, 17.48)], -0.2)
    box(MU, -1.25, 1.25, 17.4, 17.9, 0.0, 0.45)
    corsa(ME, corn, [(0.02, 17.76), (0.06, 17.79), (0.10, 17.85), (0.16, 17.86), (0.16, 17.90), (0.20, 17.91)], -0.2)
    corsa(CO, corn, [(0.20, 17.89), (0.36, 17.91), (0.38, 17.90), (0.38, 18.01), (0.42, 18.04), (0.48, 18.11), (0.48, 18.16), (-0.25, 18.18)], -0.3)
    # la cornice gira dietro i risalti e si ferma: il retro della facciata è liscio
    box(MC, -5.75, 5.75, 18.1, 18.2, DIETRO, 0.15)
    for s in (-1, 1):                                      # rialzo sopra le due lesene, col suo listello
        pl = lati([(3.02, 0.0), (3.02, 0.92), (4.56, 0.92), (4.56, 0.76), (6.05, 0.76), (6.05, DIETRO + 0.1)], s)
        corsa(CO, pl, [(0.0, 18.14), (0.0, 18.24), (0.04, 18.27), (0.04, 18.34), (-0.6, 18.38)], -0.62)
        box(MC, *X(s, 3.3, 5.75), 18.1, 18.34, DIETRO, 0.2)


def finestrone(B_):
    d = 0.20
    vetrata(0.0, 12.70, raggio_fin, -0.20, 0.27, 0.05)
    anello(ME, specchia(FIN), specchia(FIN_F), [(0.0, -0.22), (0.0, d + 0.10), (0.16, d + 0.16), (0.30, d + 0.10), (0.42, d + 0.18), (0.72, d + 0.22), (0.82, d + 0.30), (1.0, d + 0.30), (1.0, d - 0.15)])
    for q in (-1, 1):
        nastro(ME, [(q * 1.90, 11.80), (q * 1.90, 14.02)], 0.10, 0.10, d + 0.34)
        box(ME, *sorted((q * 1.78, q * 2.02)), 11.66, 11.80, 0.10, d + 0.38)
        # ciuffo di foglie
        for x, z, k, g in ((1.90, 14.02, 0.90, -0.10), (1.72, 14.10, 1.05, -0.35), (1.52, 14.20, 0.85, 0.30), (1.36, 14.38, 0.95, 0.05), (1.62, 14.06, 0.70, -1.0)):
            posa(FI, B_["fronda"], q * x, z, d + 0.06, k, q, giro=q * g)
        ricciolo(FI, q * 1.82, 14.24, 0.13, d - 0.05, d + 0.24, q, 0.04)
        ricciolo(FI, q * 1.42, 14.42, 0.11, d - 0.05, d + 0.24, -q, 0.04)
    sagoma(ME, [(-0.98, 14.44), (-0.84, 14.66), (0.0, 14.70), (0.84, 14.66), (0.98, 14.44)], [(-0.04, d + 0.26), (0.0, d + 0.34), (0.06, d + 0.40), (0.09, d + 0.40)], 0.0, 0.1)
    box(ME, -1.24, 1.24, 10.86, 10.96, 0.1, d + 0.42)


def raggio_fin(t):
    """distanza dal centro (0; 12,70) al bordo del vetro del finestrone."""
    c, s = math.cos(t), math.sin(t)
    pts = specchia([(x * 1.02, 12.7 + (z - 12.7) * 1.02) for x, z in FIN])
    best = 1.5
    for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]):
        za, zb = za - 12.7, zb - 12.7
        den = c * (zb - za) - s * (xb - xa)
        if abs(den) < 1e-9:
            continue
        r = (xa * (zb - za) - za * (xb - xa)) / den
        u = ((r * c - xa) * (xb - xa) + (r * s - za) * (zb - za)) / max(1e-9, (xb - xa) ** 2 + (zb - za) ** 2)
        if r > 0 and -0.001 <= u <= 1.001:
            best = r
    return best


VOLUTA = [(5.98, 14.40), (6.02, 13.95), (6.12, 13.50), (6.28, 13.08), (6.52, 12.66), (6.86, 12.30), (7.28, 12.04), (7.74, 11.88), (8.02, 11.86)]


def attico(S, B_, sol):
    """muretto sopra il cornicione, pilastrini con lo stemma, chiocciola e grande voluta che lega i due ordini."""
    e0, e1 = -0.50, 0.12
    for s in (-1, 1):
        sol(True)
        box(MC, *X(s, 5.6, 9.95), 10.4, 11.52, e0, e1)
        box(MC, *X(s, 9.95, 10.95), 10.4, 12.10, e0 - 0.1, e1 + 0.12)
        linea = curva(VOLUTA, 3)
        prisma(MC, [(s * 5.6, 11.4), (s * 8.4, 11.4)] + [(s * x, z) for x, z in linea[::-1]] + [(s * 5.6, 14.40)], e0, e1 - 0.04)
        sol(False)
        corsa(ME, lati([(5.80, e1), (9.96, e1)], s), [(0.0, 10.6), (0.05, 10.62), (0.05, 10.78), (0.0, 10.80)])
        corsa(ME, lati([(8.85, e1), (9.96, e1)], s), [(0.0, 11.44), (0.05, 11.47), (0.05, 11.55), (-0.62, 11.58)], -0.62)
        # campo triangolare bianco col suo filetto
        campo = [(5.78, 13.55), (5.86, 13.10), (6.02, 12.72), (6.26, 12.36), (6.56, 12.08), (6.86, 11.92), (5.78, 11.92)]
        prisma(MU, [(s * x, z) for x, z in campo], 0.0, e1 - 0.03)
        nastro(ME, curva([(s * x, z) for x, z in campo[:6]], 2), 0.05, 0.0, e1 + 0.01)
        nastro(ME, [(s * 5.78, 11.90), (s * 6.90, 11.90)], 0.05, 0.0, e1 + 0.01)
        # foglie arricciate lungo il bordo
        for x, z, r in ((6.16, 14.46, 0.17), (6.20, 13.92, 0.13), (6.34, 13.46, 0.13), (6.55, 13.02, 0.12), (6.86, 12.60, 0.12)):
            ricciolo(FI, s * x, z, r, e0 + 0.08, e1 + 0.02, -s, 0.05)
            if z < 14.2:
                posa(FI, B_["alloro"], s * (x - 0.02), z + 0.12, e1 - 0.02, 0.62, s, giro=s * 1.1)
        nastro(FI, curva([(s * 6.02, 14.42), (s * 6.06, 14.10), (s * 6.16, 13.66), (s * 6.34, 13.20), (s * 6.62, 12.76), (s * 7.02, 12.36), (s * 7.40, 12.10)], 3), 0.09, e0 + 0.05, e1 + 0.03)
        # chiocciola
        disc(MC, s * 8.37, 12.10, 0.52, e0 + 0.02, e1 + 0.02, seg=28)
        chiocciola(ME, s * 8.37, 12.10, 0.50, e1 + 0.02, e1 + 0.09, s=-s, giri=2.0, spesso=0.26)
        # pilastrino: specchio, stemma, cimasa
        c = s * 10.45
        corsa(ME, lati([(9.95, e0 - 0.1), (9.95, e1 + 0.12), (10.95, e1 + 0.12), (10.95, e0 - 0.1)], s),
              [(0.0, 11.98), (0.04, 12.00), (0.04, 12.05), (0.12, 12.12), (0.12, 12.20), (-0.55, 12.27)], -0.55)
        for q in (-1, 1):
            nastro(ME, [(c + q * 0.42, 10.80), (c + q * 0.42, 11.92)], 0.06, 0.2, e1 + 0.15)
        posa(FI, S["scudo"], c, 11.42, e1 + 0.10, 0.92)
        posa(FI, S["festa"], c, 11.90, e1 + 0.14, 0.55)
        for q in (-1, 1):
            ricciolo(FI, c + q * 0.30, 11.72, 0.09, e1 + 0.05, e1 + 0.22, q, 0.04)
            posa(FI, B_["alloro"], c + q * 0.27, 11.12, e1 + 0.12, 0.60, q, giro=q * 0.9)
    # spalletta che scende: a destra sull'angolo tondo, a sinistra contro il palazzo
    prisma(MC, [(10.9, 10.5), (11.75, 10.5), (11.72, 10.95), (11.45, 11.12), (11.25, 11.28), (10.9, 11.30)], e0, 0.05)
    prisma(MC, [(-10.9, 10.5), (-12.2, 10.5), (-12.2, 11.0), (-11.4, 11.12), (-10.9, 11.25)], e0, 0.05)


def coronamento(S, B_, sol):
    """arco spezzato in tre: due ali in primo piano, due pezzi arretrati, il blocco centrale con lo stemma papale; pinnacoli e croce."""
    sotto = [(0.0, 0.0), (0.02, 0.05), (0.08, 0.07), (0.12, 0.13), (0.18, 0.13), (0.20, 0.0)]
    sopra = [(0.50, 0.0), (0.53, 0.08), (0.60, 0.10), (0.63, 0.20), (0.67, 0.22), (0.67, 0.36), (0.75, 0.38), (0.82, 0.46), (0.90, 0.46), (0.95, 0.0)]
    ali = curva([(4.86, 17.62), (4.42, 18.05), (3.82, 18.42), (3.10, 18.72)], 3)
    dentro = curva([(3.14, 18.42), (2.62, 18.66), (2.12, 18.82), (1.50, 18.92)], 3)
    for s in (-1, 1):
        g = lambda pts: [(s * x, z) for x, z in (pts if s < 0 else pts[::-1])]
        prisma(MU, [(s * 4.80, 18.1)] + [(s * x, z + 0.7) for x, z in ali] + [(s * 3.10, 18.1)], -0.9, 0.36)
        prisma(MU, [(s * 3.14, 18.1)] + [(s * x, z + 0.7) for x, z in dentro] + [(s * 1.45, 18.1)], -0.9, 0.16)
        for linea, d in ((ali, 0.38), (dentro, 0.18)):
            prisma(ME, [(s * x, z + 0.16) for x, z in linea] + [(s * x, z + 0.56) for x, z in linea[::-1]], -0.9, d + 0.02)
            sagoma(ME, g(linea), sotto, d, -0.3)
            sagoma(CO, g(linea), sopra, d, -1.2)
    sol(True)
    box(MC, -1.52, 1.52, 18.1, 19.9, -0.9, 0.26)
    box(MC, -1.12, 1.12, 18.1, 19.9, 0.0, 0.46)
    sol(False)
    pl = [(-1.52, -0.9), (-1.52, 0.26), (-1.12, 0.26), (-1.12, 0.46), (1.12, 0.46), (1.12, 0.26), (1.52, 0.26), (1.52, -0.9)]
    corsa(ME, pl, [(a, 19.36 + h) for h, a in sotto], -0.2)
    corsa(CO, pl, [(a, 19.36 + h) for h, a in sopra[:-1]] + [(-0.3, 20.32)], -0.3)
    box(CO, -1.45, 1.45, 20.0, 20.33, -1.1, 0.4)
    # piedistallo e croce di ferro
    box(MC, -0.72, 0.72, 20.28, 21.00, -0.75, 0.10)
    prisma(MC, [(-0.62, 20.98), (0.62, 20.98), (0.44, 21.3), (0.40, 22.12), (-0.40, 22.12), (-0.44, 21.3)], -0.62, 0.0)
    corsa(CO, [(-0.42, -0.62), (-0.42, 0.0), (0.42, 0.0), (0.42, -0.62)], [(0.0, 22.02), (0.08, 22.10), (0.08, 22.22), (-0.4, 22.34)], -0.35)
    box(FE, -0.035, 0.035, 22.25, 24.15, -0.33, -0.26)
    box(FE, -0.68, 0.68, 23.30, 23.37, -0.33, -0.26)
    # pinnacoli: i monti sovrapposti con la stella
    for s in (-1, 1):
        x, d = s * 4.86, 0.10
        box(MC, x - 0.54, x + 0.54, 18.3, 18.52, d - 0.54, d + 0.54)
        for q, h, r in ((-0.20, 1.20, 0.29), (0.20, 1.12, 0.29), (0.0, 1.95, 0.32)):
            for e in ((-0.15, 0.15) if q else (0.0,)):
                lathe(MC, x + q, d + e, 18.45, [(0.0, r + 0.04), (h * 0.45, r), (h * 0.75, r * 0.80), (h * 0.92, r * 0.52), (h, 0.05)], seg=9)
        z = 20.62
        tube(FI, (x, 20.25, d), (x, 20.45, d), 0.05, seg=5)
        for k in range(8):
            t = math.pi * k / 4
            u, w = math.cos(t), math.sin(t)
            prisma(FI, [(x + 0.24 * u, z + 0.24 * w), (x - 0.055 * w, z + 0.055 * u), (x + 0.055 * w, z - 0.055 * u)], d - 0.05, d + 0.05)
        ball(FI, x, z, d, 0.08, seg=6)
    stemma_papale(S, B_)


def foglia():
    """foglia d'acanto ricurva: alta 1, larga 0,75, origine in mezzo, punta che si arriccia in avanti."""
    q = [("u", (0, -0.06, 0.05), (0.21, 0.40, 0.065)), ("c", (0, -0.50, 0.04), (0, 0.10, 0.12), 0.085, 0.070), ("c", (0, 0.10, 0.12), (0, 0.38, 0.22), 0.070, 0.060), ("u", (0, 0.42, 0.27), (0.12, 0.08, 0.09))]
    for l in (-1, 1):
        for z, w, k in ((-0.34, 0.20, 0.13), (-0.08, 0.25, 0.14), (0.17, 0.20, 0.12)):
            q += [("c", (l * 0.03, z - 0.10, 0.06), (l * w, z + 0.05, 0.08), 0.075, 0.070), ("u", (l * (w + 0.04), z + 0.10, 0.13), (0.075, 0.085, 0.060))]
    return scolpisci("ncd_foglia", q, 0.028, 170, 1)


def fronda():
    """ciuffo di foglie a dita parallele che si arricciano in fuori verso destra: alto 0,5, largo 0,45, origine in basso."""
    q = []
    for k in range(5):
        a, h = (k - 2) * 0.055, 0.40 - 0.045 * abs(k - 2)
        pts = [(a, 0.0, 0.05), (a * 1.5 - 0.02, h * 0.50, 0.10), (a * 1.9 + 0.01, h * 0.92, 0.14), (a * 2.1 + 0.08, h * 1.10, 0.20), (a * 2.1 + 0.13, h * 0.94, 0.25)]
        q += [("c", p, w, 0.056 - 0.003 * i, 0.053 - 0.003 * i) for i, (p, w) in enumerate(zip(pts, pts[1:]))]
    return scolpisci("ncd_fronda", q, 0.0135, 300, 0)


def stemma_papale(S, B_):
    """scudo a cartoccio (rosa sopra, linea a onde, bande sotto), tiara, chiavi in croce, volute e due giri di fronde al piede."""
    d, z0 = 0.44, 18.20
    mezzo = [(0.0, 1.26), (0.28, 1.33), (0.52, 1.27), (0.54, 1.05), (0.49, 0.74), (0.33, 0.46), (0.0, 0.29)]
    giro = [(x, z0 + z) for x, z in specchia(mezzo)]
    prisma(FI, giro, d - 0.05, d + 0.15)
    nastro(FI, giro + giro[:2], 0.085, d, d + 0.22)
    nastro(FI, [(-0.48 + 0.08 * k, z0 + 0.90 + 0.022 * (1 if k % 2 else -1)) for k in range(13)], 0.045, d, d + 0.20)
    for k in range(4):
        x = -0.36 + 0.21 * k
        nastro(FI, [(x, z0 + 0.86), (x + 0.24, z0 + 0.42 + 0.05 * abs(k - 1))], 0.075, d, d + 0.20)
    posa(FI, B_["fiore"], 0.0, z0 + 1.08, d + 0.14, 0.75)
    prof = [(0.0, 0.17), (0.05, 0.21), (0.09, 0.25), (0.14, 0.25), (0.16, 0.22), (0.28, 0.24), (0.29, 0.27), (0.34, 0.27), (0.36, 0.23), (0.46, 0.22), (0.47, 0.25), (0.52, 0.24), (0.54, 0.19), (0.66, 0.11), (0.70, 0.04)]
    lathe(FI, 0.0, d + 0.06, z0 + 1.32, prof, seg=16)
    ball(FI, 0.0, z0 + 2.06, d + 0.06, 0.06, seg=7)
    for q in (-1, 1):
        tube(FI, (0.0, z0 + 1.18, d + 0.02), (q * 0.60, z0 + 1.66, d + 0.05), 0.045, seg=6)
        nastro(FI, [(q * 0.42, z0 + 1.76), (q * 0.60, z0 + 1.54)], 0.10, d - 0.02, d + 0.12)
        nastro(FI, [(q * 0.52, z0 + 1.80), (q * 0.68, z0 + 1.60)], 0.09, d - 0.02, d + 0.12)
        for x, z, rr, g in ((0.20, 1.33, 0.13, -1), (0.50, 1.32, 0.13, 1), (0.53, 0.72, 0.12, 1), (0.36, 0.42, 0.11, -1), (0.10, 0.27, 0.10, 1)):
            ricciolo(FI, q * x, z0 + z, rr, d, d + 0.22, q * g, 0.05)
        nastro(FI, curva([(q * 0.60, z0 + 1.28), (q * 0.68, z0 + 1.08), (q * 0.62, z0 + 0.86)], 3), 0.09, d, d + 0.17)
        # fronde che pendono ai fianchi e ventagli al piede
        for x, z, k, g in ((0.60, 0.72, 1.30, -0.75), (0.72, 0.62, 1.10, -1.25), (0.50, 0.50, 1.00, -0.95),
                           (1.08, 0.02, 1.35, -0.12), (0.84, 0.00, 1.10, -0.05), (0.62, 0.02, 1.05, 0.25), (0.40, 0.00, 0.95, -0.35), (0.18, 0.00, 0.85, 0.2)):
            posa(FI, B_["fronda"], q * x, z0 + z, d - 0.02, k, q, giro=q * g)


# ---- corpo della chiesa --------------------------------------------------------------------------------------------------
NW, GRONDA, COLMO = 5.65, 15.95, 17.95
FINE_N = -41.5                                             # dove la navata incontra il presbiterio
SUD = [(12.65, -0.92), (13.15, -38.8)]
CAMPATE = [2.3, 9.2, 16.1, 23.0, 29.9, 36.8]


def corpo(B_, sol):
    sol(True)
    lastra(FL, [(-12.25, -0.9), (12.65, -0.92), (13.15, -38.8), (11.85, -39.8), (11.85, -40.4), (-10.6, -40.4)], 0.0, 10.45)
    lastra(FL, [(-10.6, -40.3), (11.85, -40.3), (11.85, -52.2), (10.0, -56.9), (4.6, -55.0), (-8.1, -55.0), (-9.2, -54.2), (-10.15, -52.2)], 0.0, 8.55)
    box(PN, -NW, NW, 8.4, GRONDA - 0.15, FINE_N, -1.05)
    box(PN, -5.85, 5.15, 8.4, 18.55, -52.5, FINE_N)
    abside = [(5.0 - 13.0 * i / 14, -54.8 - 2.75 * math.sin(math.pi * i / 14)) for i in range(15)]
    lastra(FL, abside, 0.0, 7.4)
    sol(False)
    corsa(FC, abside, [(0.0, 7.2), (0.10, 7.26), (0.10, 7.40), (0.22, 7.52), (0.22, 7.60), (-0.4, 7.70)], -0.5)
    lastra(TT, abside, 7.4, 7.66)
    # tetti di coppi: navata, presbiterio, navatelle
    P = kit.P
    for x0, x1, z0, zc, d0, d1 in ((-NW - 0.30, NW + 0.30, GRONDA + 0.02, COLMO, FINE_N, -1.05), (-6.15, 5.45, 18.72, 20.65, -52.8, FINE_N + 0.3)):
        xm = (x0 + x1) / 2
        v = [P(x, z, d) for d in (d1, d0) for x, z in ((x0, z0), (x1, z0), (xm, zc))]
        kit.add(TE, v, [[0, 1, 2], [3, 5, 4], [1, 4, 5, 2], [0, 2, 5, 3], [0, 3, 4, 1]])
        tube(TE, (xm, zc, d1), (xm, zc, d0), 0.11, seg=6)
    # timpano fra navata e presbiterio, dietro e davanti
    prisma(PN, [(-5.85, 18.4), (5.15, 18.4), (5.15, 18.72), (-0.35, 20.5), (-5.85, 18.72)], -52.5, FINE_N)
    prisma(PN, [(-NW, 15.7), (NW, 15.7), (NW, 15.95), (0, 17.8), (-NW, 15.95)], -40.0, -1.05)
    for s in (-1, 1):
        a, b = (NW, 12.72) if s > 0 else (-11.0, -NW)
        zz = (11.05, 10.55) if s > 0 else (10.55, 11.05)
        xa, xb = (NW, 11.95) if s > 0 else (-9.6, -NW)
        xe = 12.40 if s > 0 else -9.2
        d1, d0 = -1.05, -40.3
        q = [(xa, 10.4, d1), (xb, 10.4, d1), (xb, zz[1], d1), (xa, zz[0], d1), (xa, 10.4, d0), ((xe if s > 0 else xb), 10.4, d0), ((xe if s > 0 else xb), zz[1], d0), ((xa if s > 0 else xe), zz[0], d0)]
        kit.add(TE, [P(*k) for k in q], [[0, 1, 2, 3], [7, 6, 5, 4], [3, 2, 6, 7], [0, 4, 5, 1], [1, 5, 6, 2], [0, 3, 7, 4]])
    lastra(TT, [(-11.9, -1.05), (-9.55, -1.05), (-9.15, -40.4), (-10.6, -40.4)], 10.4, 10.62)
    lastra(TT, [(11.9, -1.05), (12.55, -1.05), (13.05, -38.7), (11.85, -39.6), (11.85, -40.3), (12.3, -40.3)][:4], 10.4, 10.60)
    lastra(TT, [(5.1, -40.4), (11.75, -40.4), (11.75, -52.1), (9.9, -56.6), (4.6, -54.8), (-8.0, -54.8), (-10.0, -52.0), (-10.5, -40.4)], 8.5, 8.62)
    corsa(FC, [(4.6, -55.0), (-8.1, -55.0), (-9.2, -54.2), (-10.15, -52.2), (-10.5, -44.0)][::1], [(0.0, 8.2), (0.10, 8.28), (0.10, 8.4), (0.20, 8.5), (0.20, 8.9), (-0.25, 8.95)], -0.25)
    corsa(FC, [(11.85, -40.4), (11.85, -52.2), (10.0, -56.9), (4.6, -55.0)][::-1], [(0.0, 8.2), (0.10, 8.28), (0.10, 8.4), (0.20, 8.5), (0.20, 8.9), (-0.25, 8.95)], -0.25)
    fianco_navata(B_)
    presbiterio()
    fianco_sud(B_)


def fianco_navata(B_):
    """muro alto della navata: archetti ciechi, dentelli e gronda; finestrelle una campata sì e una no."""
    for s in (-1, 1):
        lungo = 40.4
        base = lato(s, NW, -1.1 - lungo / 2)
        h = lungo / 2
        box(PN, -h, h, 15.72, 15.84, -0.1, 0.22)
        box(FC, -h, h, 15.84, 15.99, -0.1, 0.34)
        box(PN, -h, h, 15.36, 15.44, -0.1, 0.13)
        dentelli(PN, -h, h, 15.56, 15.72, 0.0, 0.17, 0.26)
        n = 46
        p = 2 * h / n
        for i in range(n):                                 # archetti pensili ritagliati in una fascia sporgente
            x = -h + p * (i + 0.5)
            arco_muro(PN, x, 14.98, p / 2 - 0.07, x - p / 2, x + p / 2, 15.40, -0.02, 0.09, 6)
            box(PN, x - p / 2 - 0.07, x - p / 2 + 0.07, 14.86, 14.98, -0.02, 0.09)
        for i in range(5):
            x = -h * 0.72 + 2 * h * 0.72 * i / 4
            box(VE, x - 0.55, x + 0.55, 12.4, 14.1, 0.0, 0.02)
            for q in (-1, 1):
                box(PN, *sorted((x + q * 0.55, x + q * 0.75)), 12.3, 14.1, -0.02, 0.09)
            disc(VE, x, 14.1, 0.55, 0.0, 0.02, seg=14)
            arco(PN, x, 14.1, 0.75, 0.75, 0.20, -0.02, 0.09, n=10)
            box(PN, x - 0.85, x + 0.85, 12.16, 12.32, -0.02, 0.14)
            box(FE, x - 0.02, x + 0.02, 12.32, 14.6, 0.02, 0.05)
            box(FE, x - 0.55, x + 0.55, 13.2, 13.24, 0.02, 0.05)
        kit.frame[:] = base


def presbiterio():
    pl = [(5.15, FINE_N), (5.15, -52.5), (-5.85, -52.5), (-5.85, FINE_N)][::-1]
    corsa(FC, pl[::1], [(0.0, 18.10), (0.08, 18.16), (0.08, 18.30), (0.24, 18.44), (0.30, 18.46), (0.30, 18.62), (-0.2, 18.70)], -0.3)
    for s in (-1, 1):
        base = lato(s, 5.15 if s > 0 else 5.85, -47.0)
        for x in (-2.6, 2.6):
            box(VE, x - 0.6, x + 0.6, 13.0, 15.0, 0.0, 0.02)
            disc(VE, x, 15.0, 0.6, 0.0, 0.02, seg=14)
            arco(PN, x, 15.0, 0.8, 0.8, 0.20, -0.02, 0.09, n=10)
            for q in (-1, 1):
                box(PN, *sorted((x + q * 0.6, x + q * 0.8)), 12.9, 15.0, -0.02, 0.09)
            box(PN, x - 0.9, x + 0.9, 12.76, 12.92, -0.02, 0.14)
        kit.frame[:] = base


def fianco_sud(B_):
    """lato verso via del Duomo: lesene ioniche, trabeazione col fregio, portale a colonne del Cinquecento, finestre mistilinee."""
    (xa, da), (xb, db) = SUD
    h, base = su_faccia(SUD[0], SUD[1])
    lx = lambda y: y - 0.92 - h
    corsa(FC, [(-h, 0.0), (h, 0.0)], [(0.0, 9.10), (0.05, 9.12), (0.05, 9.34), (0.10, 9.37), (0.10, 9.44), (0.03, 9.46), (0.03, 9.95), (0.09, 9.98), (0.09, 10.02), (0.16, 10.02)], -0.05)
    corsa(FC, [(-h, 0.0), (h, 0.0)], [(0.16, 10.12), (0.30, 10.16), (0.42, 10.20), (0.42, 10.34), (0.50, 10.46), (0.50, 10.54), (-0.3, 10.66)], -0.3)
    dentelli(FC, -h, h, 10.01, 10.14, -0.02, 0.22, 0.30)
    box(ZO, -h, h, 0.0, 0.55, -0.05, 0.08)
    for y in CAMPATE:
        c = lx(y)
        box(FL, c - 0.36, c + 0.36, 0.0, 8.72, -0.05, 0.16)
        box(FC, c - 0.40, c + 0.40, 8.70, 9.12, -0.05, 0.20)
        box(FC, c - 0.48, c + 0.48, 9.02, 9.12, -0.05, 0.28)
        box(FC, c - 0.38, c + 0.38, 9.10, 10.05, -0.05, 0.22)
        posa(FC, B_["fiore"], c, 9.70, 0.22, 0.80)
        for q in (-1, 1):
            ricciolo(FC, c + q * 0.40, 8.86, 0.15, -0.02, 0.24, q, 0.04)
        if y < 36:
            m = c + 3.45
            for q in (-1, 1):
                ricciolo(FC, m + q * 0.16, 9.70, 0.12, 0.0, 0.06, q, 0.04)
            posa(FC, B_["fiore"], m, 9.72, 0.03, 0.55)
    for y in (12.65, 26.45, 33.35, 5.75):                  # finestre con l'arco mistilineo e la chiave
        c = lx(y)
        mezza = [(0.0, 7.42), (0.42, 7.38), (0.62, 7.26), (0.66, 7.18), (0.82, 7.18), (0.82, 6.20), (0.0, 6.20)]
        fuori = [(0.0, 7.66), (0.50, 7.61), (0.74, 7.48), (0.80, 7.40), (1.06, 7.40), (1.06, 5.98), (0.0, 5.98)]
        prisma(VE, specchia(mezza, c), -0.02, 0.012)
        anello(FC, specchia(mezza, c), specchia(fuori, c), [(0.0, 0.0), (0.0, 0.10), (0.35, 0.13), (0.5, 0.09), (0.8, 0.16), (1.0, 0.16), (1.0, -0.03)])
        prisma(FC, [(c - 0.09, 7.36), (c + 0.09, 7.36), (c + 0.14, 7.80), (c - 0.14, 7.80)], 0.0, 0.24)
        for k in range(5):
            box(FE, c - 0.6 + k * 0.3 - 0.012, c - 0.6 + k * 0.3 + 0.012, 6.2, 7.3, 0.0, 0.05)
        for z in (6.5, 6.85, 7.15):
            box(FE, c - 0.8, c + 0.8, z - 0.012, z + 0.012, 0.0, 0.05)
    portale_sud(B_, lx(19.55))
    kit.frame[:] = base


def portale_sud(B_, c):
    w, zt = 0.98, 3.75
    box(ZO, c - 1.6, c + 1.6, 0.0, 0.16, -0.05, 0.55)
    box(LE, c - w, c + w, 0.16, zt, 0.0, 0.04)
    box(BU, c - 0.01, c + 0.01, 0.16, zt, 0.04, 0.046)
    for q in (-1, 1):
        for i in range(2):
            x = c + q * (0.25 + 0.47 * i)
            for k in range(6):
                box(LE, x - 0.18, x + 0.18, 0.32 + 0.57 * k, 0.76 + 0.57 * k, 0.04, 0.065)
        # stipite a foglie, colonna sul piedistallo, risalto e cimasa a mensola
        box(FC, *sorted((c + q * w, c + q * (w + 0.12))), 0.16, zt + 0.1, -0.02, 0.22)
        box(FC, *sorted((c + q * (w + 0.12), c + q * (w + 0.30))), 0.16, zt + 0.1, -0.02, 0.15)
        for k in range(11):
            posa(FC, B_["alloro"], c + q * (w + 0.21), 0.40 + 0.32 * k, 0.14, 0.55, q, giro=q * math.pi / 2)
        e = c + q * (w + 0.62)
        box(FC, e - 0.27, e + 0.27, 0.0, 0.95, -0.02, 0.62)
        box(FC, e - 0.31, e + 0.31, 0.88, 0.98, -0.02, 0.67)
        lathe(FC, e, 0.34, 0.98, [(0.0, 0.27), (0.08, 0.27), (0.12, 0.22), (0.16, 0.25), (0.22, 0.21), (1.2, 0.215), (2.75, 0.18), (2.78, 0.21), (2.82, 0.21)], seg=14)
        lathe(FC, e, 0.34, 3.80, [(0.0, 0.18), (0.18, 0.22), (0.32, 0.29)], seg=10)
        for k in range(6):
            t = math.pi * k / 5
            tube(FC, (e + 0.17 * math.cos(t), 3.82, 0.34 + 0.17 * math.sin(t)), (e + 0.27 * math.cos(t), 4.08, 0.34 + 0.27 * math.sin(t)), 0.06, 0.04, seg=5)
        box(FC, e - 0.32, e + 0.32, 4.10, 4.18, -0.02, 0.67)
        box(FC, e - 0.24, e + 0.24, 4.18, 4.95, -0.02, 0.58)
        posa(FC, B_["fiore"], e, 4.70, 0.58, 0.75)
        for k in (-1, 1):
            ricciolo(FC, e + k * 0.22, 5.42, 0.12, 0.30, 0.66, k, 0.04)
        box(FC, e - 0.22, e + 0.22, 5.28, 5.56, 0.1, 0.66)
    box(FC, c - w - 0.40, c + w + 0.40, zt, 4.28, -0.02, 0.30)
    corsa(FC, [(c - w - 0.4, 0.30), (c + w + 0.4, 0.30)], [(0.0, 4.26), (0.05, 4.30), (0.05, 4.36), (0.0, 4.38), (0.0, 4.82)])
    pl = [(c - w - 0.90, 0.0), (c - w - 0.90, 0.58), (c - w - 0.34, 0.58), (c - w - 0.34, 0.30), (c + w + 0.34, 0.30), (c + w + 0.34, 0.58), (c + w + 0.90, 0.58), (c + w + 0.90, 0.0)]
    corsa(FC, pl, [(0.0, 4.80), (0.06, 4.86), (0.06, 4.94), (0.16, 5.04), (0.24, 5.08), (0.24, 5.20), (0.30, 5.28), (-0.2, 5.34)])
    for k in range(5):                                     # girali del fregio
        x = c + (k - 2) * 0.46
        ricciolo(FC, x, 4.60, 0.15, 0.28, 0.33, 1 if k % 2 else -1, 0.04)
    for k in range(3):
        posa(FC, B_["alloro"], c + (k - 1) * 0.62, 4.02, 0.29, 0.75, 1, giro=0.2)
    dentelli(FC, c - w - 0.3, c + w + 0.3, 4.94, 5.04, 0.28, 0.40, 0.14)


# ---- cappellone di San Gregorio Armeno -----------------------------------------------------------------------------------
ESA = [(13.15, -38.8), (18.65, -35.7), (25.5, -38.0), (25.5, -46.75), (18.7, -49.1), (11.85, -46.3), (11.85, -39.8)]


def cappellone(sol):
    sol(True)
    lastra(FL, ESA, 0.0, 14.2)
    sol(False)
    giro = [ESA[5], ESA[6], *ESA[:6]]
    giro = [(11.85, -43.0), ESA[6], ESA[0], ESA[1], ESA[2], ESA[3], ESA[4], ESA[5], (11.85, -43.2)]
    corsa(FC, giro[::1] if area(ESA) < 0 else giro, [(0.0, 13.10), (0.06, 13.13), (0.06, 13.32), (0.0, 13.34)], -0.05)
    corsa(FC, giro, [(0.0, 13.60), (0.10, 13.66), (0.10, 13.78), (0.30, 13.92), (0.36, 13.94), (0.36, 14.10), (0.42, 14.20), (-0.35, 14.46)], -0.35)
    corsa(ZO, giro, [(0.0, 0.0), (0.08, 0.0), (0.08, 0.8), (0.0, 0.84)], -0.05)
    lastra(TT, ESA, 14.1, 14.32)
    for i in (0, 1, 2, 3, 4):
        h, base = su_faccia(ESA[i], ESA[i + 1])
        for q in (-1, 1):
            box(FL, *sorted((q * (h - 0.05), q * (h - 0.75))), 0.0, 13.2, -0.05, 0.12)
            box(FC, *sorted((q * (h + 0.02), q * (h - 0.82))), 12.72, 13.12, -0.05, 0.18)
        box(VE, -0.75, 0.75, 9.2, 11.2, 0.0, 0.02)
        disc(VE, 0.0, 11.2, 0.75, 0.0, 0.02, seg=16)
        arco(FC, 0.0, 11.2, 0.98, 0.98, 0.23, -0.02, 0.10, n=12)
        for q in (-1, 1):
            box(FC, *sorted((q * 0.75, q * 0.98)), 9.1, 11.2, -0.02, 0.10)
            box(FE, q * 0.25 - 0.015, q * 0.25 + 0.015, 9.2, 11.88, 0.02, 0.05)
        for z in (9.9, 10.6, 11.25):
            box(FE, -0.75, 0.75, z - 0.015, z + 0.015, 0.02, 0.05)
        box(FC, -1.08, 1.08, 8.95, 9.12, -0.02, 0.18)
        kit.frame[:] = base


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


# ---- campanile -----------------------------------------------------------------------------------------------------------
TX0, TD0, TH = -13.05, -41.05, 2.95                        # centro e mezzo lato


def anello_quadro(mat, h, z0, z1, sporge):
    corsa_quadra(mat, h, [(sporge, z0), (sporge, z1)])


def corsa_quadra(mat, h, prof, dietro=-0.3):
    """modanatura che gira attorno alla torre: un anello chiuso."""
    giro = list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]
    n, v = len(giro), []
    for sx, sd in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        v += [kit.P(TX0 + sx * (h + o), z, TD0 + sd * (h + o)) for o, z in giro]
    kit.add(mat, v, [[i * n + j, ((i + 1) % 4) * n + j, ((i + 1) % 4) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(4) for j in range(n)])


def vano_torre(mat, h, w, zs, z0, z1, za, sp, b=None):
    """faccia della torre con il vano ad arco: spalle, arco, davanzale."""
    for q in (-1, 1):
        box(mat, *X(q, w, h), z0, zs, -sp, 0.0)
    box(mat, -w, w, z0, za, -sp, 0.0)
    if b is None:
        arco_muro(mat, 0.0, zs, w, -h, h, z1, -sp, 0.0, 14)
    else:                                                  # arco ribassato
        pts = [(-w + 2 * w * i / 10, zs + b * (1 - (2 * i / 10 - 1) ** 2)) for i in range(11)]
        prisma(mat, [(-h, zs), (-w, zs)] + pts[1:-1] + [(w, zs), (h, zs), (h, z1), (-h, z1)], -sp, 0.0)


def campanile(S, B_, sol):
    """le quote qui dentro sono quelle lette in proporzione sulla foto; kit.P le porta a quelle vere (cornicione a 30,4 m)."""
    base, piano = kit.frame[:], kit.P
    kit.P = lambda x, z, d: piano(x, z + 1.6 * min(1.0, max(0.0, (z - 13.0) / 15.8)), d)
    h2 = 2.55                                              # piano alto, arretrato sopra il cornicione a beccatelli
    sol(True)
    box(TM, TX0 - TH, TX0 + TH, 0.0, 13.4, TD0 - TH, TD0 + TH)
    sol(False)
    box(BU, TX0 - TH + 0.8, TX0 + TH - 0.8, 13.0, 21.4, TD0 - TH + 0.8, TD0 + TH - 0.8)
    box(BU, TX0 - 0.55, TX0 + 0.55, 21.0, 28.6, TD0 - 0.55, TD0 + 0.55)
    box(TC, TX0 - h2 + 0.1, TX0 + h2 - 0.1, 22.0, 22.5, TD0 - h2 + 0.1, TD0 + h2 - 0.1)
    corsa_quadra(TC, TH, [(0.0, 12.9), (0.10, 12.96), (0.10, 13.08), (0.0, 13.12)])
    for f, _ in quattro(TX0, TD0, TH, TH):
        kit.frame[:] = f
        # monofora grande: vano ad arco ribassato dentro la mostra a tutto sesto a tre gole
        w = 0.86
        vano_torre(TM, TH, w, 18.35, 13.3, 21.6, 14.3, 0.8, 0.22)
        for i, (r, e) in enumerate(((1.66, 0.14), (1.44, 0.09), (1.24, 0.05))):
            arco(TC, 0.0, 18.45, r, r, 0.20, -0.05, e, n=16)
            for q in (-1, 1):
                box(TC, *sorted((q * r, q * (r - 0.20))), 14.2, 18.45, -0.05, e)
        box(TC, -1.80, 1.80, 14.06, 14.22, -0.05, 0.22)
        box(FE, -w, w, 16.3, 16.36, -0.32, -0.28)
        for k in range(5):
            box(FE, -w + (k + 1) * 2 * w / 6 - 0.012, -w + (k + 1) * 2 * w / 6 + 0.012, 14.3, 18.5, -0.32, -0.29)
        for q in (-1, 1):
            # formelle quadrate col bocciolo
            c = q * 1.95
            box(BU, c - 0.27, c + 0.27, 19.75, 20.29, 0.0, 0.012)
            riquadro(TC, c - 0.38, c + 0.38, 19.64, 20.40, 0.11, -0.02, 0.10)
            box(TC, c - 0.46, c + 0.46, 20.40, 20.50, -0.02, 0.16)
            posa(TC, B_["fiore"], c, 20.02, 0.0, 0.85)
        disc(TC, 0.0, 20.62, 0.34, 0.0, 0.10, seg=18)
        arco(TC, 0.0, 20.62, 0.40, 0.40, 0.10, 0.0, 0.17, n=20, t1=2 * math.pi)
        posa(TC, B_["fiore"], 0.0, 20.62, 0.10, 0.80)
        # beccatelli a tre rotoli
        for i in range(13):
            x = -TH - 0.10 + (2 * TH + 0.2) * i / 12
            wedge(TC, x - 0.105, x + 0.105, [(-0.05, 20.92), (0.12, 20.94), (0.17, 21.02), (0.15, 21.12), (0.28, 21.15), (0.34, 21.24), (0.32, 21.34), (0.46, 21.38), (0.52, 21.48), (0.50, 21.60), (-0.05, 21.60)])
        kit.frame[:] = base
    # colonnine a zig-zag sugli spigoli
    for sx in (-1, 1):
        for sd in (-1, 1):
            x, d = TX0 + sx * (TH - 0.02), TD0 + sd * (TH - 0.02)
            prof = [(13.1 + 0.18 * k, 0.17 if k % 2 else 0.11) for k in range(43)]
            lathe(TC, x, d, 0.0, prof, seg=6)
    corsa_quadra(TC, TH, [(0.50, 21.56), (0.66, 21.60), (0.66, 21.74), (0.76, 21.82), (0.76, 21.92), (-0.55, 22.20)], -0.55)
    # piano ottocentesco
    for f, _ in quattro(TX0, TD0, h2, h2):
        kit.frame[:] = f
        vano_torre(TP, h2, 0.62, 25.75, 21.9, 28.3, 23.35, 0.75)
        for q in (-1, 1):
            box(TP, *X(q, h2 - 0.80, h2), 22.1, 27.70, -0.05, 0.07)
            box(TC, *X(q, h2 - 0.86, h2 + 0.04), 27.56, 27.74, -0.05, 0.13)
        arco(TP, 0.0, 25.75, 0.86, 0.86, 0.24, -0.02, 0.05, n=14)
        # campana sul ceppo
        lathe(FE, 0.0, -0.52, 23.95, [(0.0, 0.46), (0.05, 0.47), (0.20, 0.36), (0.55, 0.29), (0.78, 0.25), (0.90, 0.10)], seg=14)
        box(FE, -0.62, 0.62, 24.86, 25.08, -0.62, -0.42)
        kit.frame[:] = base
    corsa_quadra(TC, h2, [(0.0, 27.95), (0.06, 27.98), (0.06, 28.10), (0.16, 28.18), (0.16, 28.24), (0.44, 28.32), (0.44, 28.48), (0.54, 28.58), (0.54, 28.66), (-0.5, 28.82)], -0.5)
    sol(True)
    box(TT, TX0 - h2, TX0 + h2, 28.2, 28.80, TD0 - h2, TD0 + h2)
    sol(False)
    # balaustrata: pilastrini, colonnine, corrimano, pigne agli angoli
    hb = h2 + 0.10
    for f, _ in quattro(TX0, TD0, hb, hb):
        kit.frame[:] = f
        box(TC, -hb, hb, 28.72, 28.98, -0.30, 0.0)
        box(TC, -hb, hb, 29.78, 29.98, -0.33, 0.03)
        box(TC, -0.36, 0.36, 28.9, 29.86, -0.30, 0.0)
        arco(TC, 0.0, 29.38, 0.24, 0.24, 0.07, -0.02, 0.05, n=16, t1=2 * math.pi)
        disc(TC, 0.0, 29.38, 0.09, -0.02, 0.05, seg=10)
        for q in (-1, 1):
            for i in range(5):
                x = q * (0.60 + 0.37 * i)
                lathe(TC, x, -0.15, 28.98, [(0.0, 0.10), (0.06, 0.10), (0.10, 0.06), (0.26, 0.13), (0.38, 0.11), (0.58, 0.055), (0.66, 0.09), (0.72, 0.10), (0.80, 0.10)], seg=7)
        kit.frame[:] = base
    for sx in (-1, 1):
        for sd in (-1, 1):
            x, d = TX0 + sx * (hb - 0.15), TD0 + sd * (hb - 0.15)
            box(TC, x - 0.26, x + 0.26, 28.7, 30.06, d - 0.26, d + 0.26)
            lathe(TC, x, d, 30.04, [(0.0, 0.22), (0.10, 0.22), (0.16, 0.12), (0.24, 0.15), (0.38, 0.22), (0.55, 0.20), (0.72, 0.11), (0.86, 0.03)], seg=9)
    kit.P = piano


# ---- pianerottolo e gradini ----------------------------------------------------------------------------------------------
def sagrato(sol):
    """tre gradini lunghi quanto la facciata; il capo di sinistra è tagliato in diagonale, quello destro gira."""
    sol(True)
    orlo = [(-11.55, -0.05), (-10.6, 1.30), (-9.2, 2.10), (10.6, 2.10), (11.35, 1.55), (11.35, -0.05)]
    for j in range(3):
        q = scosta(orlo[::-1], -0.36 * (2 - j))
        z1 = SOGLIA - SOGLIA / 3 * (2 - j)
        lastra(GR, q, -0.3, z1 - 0.05)
        lastra(GR, scosta(orlo[::-1], -0.36 * (2 - j) - 0.03), z1 - 0.05, z1)
    sol(False)
    for x, d in ((-8.3, 3.7), (11.9, 2.2)):               # dissuasori di pietra
        lathe(GR, x, d, 0.0, [(0.0, 0.21), (0.46, 0.20), (0.54, 0.16), (0.58, 0.05)], seg=10)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni delle parti traforate o curve: scatole semplici e invisibili."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for x0, x1, z0, z1, d0, d1 in ((-3.3, 3.3, 18.1, 19.5, -0.9, 0.3), (TX0 - TH, TX0 + TH, 13.3, 23.6, TD0 - TH, TD0 + TH), (TX0 - 2.55, TX0 + 2.55, 23.5, 30.4, TD0 - 2.55, TD0 + 2.55)):
        box(MU, x0, x1, z0, z1, d0, d1)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    fi, S, B_ = scultura.figure(), dict(scultura.santi()), dict(scultura.bestiario())
    B_["acanto"], B_["fronda"] = foglia(), fronda()
    S["scudo"], S["scudo_g"], S["capitello"], S["festa"] = (scultura.leggera(n, t) for n, t in (("stemma", 600), ("stemma", 900), ("capitello_lesena", 2200), ("testina_piccola", 170)))
    ordine_basso(S, B_, sol)
    portale(S, B_, sol)
    smalti()
    attico(S, B_, sol)
    ordine_alto(S, B_, sol)
    coronamento(S, B_, sol)
    corpo(B_, sol)
    cappellone(sol)
    campanile(S, B_, sol)
    sagrato(sol)
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.80
    ob["lod1_fermi"] = ",".join(m for m in kit.COLORS if m.startswith(P_) and m not in (FI, ME, TC, FC, PN, FE, LT, LE))
    ob["lod1_via"] = ",".join((LT, SN, SG, SB, SR))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("nardo_cd_", 1725, {
        MU: rumore(0.022, 0.0), ME: rumore(0.040, 0.001), MF: ("conci", 256, 11, 5, 0.030, 0.94, 0.06), MC: ("conci", 256, 11, 5, 0.045, 0.90, 0.09), CO: rumore(0.07, 0.003), SC: rumore(0.12, 0.004), ZO: ("conci", 128, 5, 3, 0.07, 0.84, 0.16),
        FI: rumore(0.07, 0.002), FM: rumore(0.14, 0.010), LP: rumore(0.02, 0.0), LE: rumore(0.05, 0.0008), VE: rumore(0.10, 0.0), FE: rumore(0.05, 0.0), BU: rumore(0.05, 0.0),
        GR: ("conci", 128, 3, 2, 0.06, 0.86, 0.10), FL: rumore(0.025, 0.0008), FC: rumore(0.06, 0.003), PN: rumore(0.03, 0.0), TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.10),
        TT: rumore(0.05, 0.006), TM: ("conci", 256, 13, 6, 0.14, 0.84, 0.07), TP: ("conci", 256, 12, 6, 0.10, 0.82, 0.14), TC: rumore(0.08, 0.012),
        SB: rumore(0.03, 0.0), SG: rumore(0.03, 0.0), SR: rumore(0.03, 0.0), SN: rumore(0.03, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
