"""
Torre dell'Alto, o di Santa Maria dell'Alto (Nardò, 1568-69): la torre quadrata in cima alla scogliera fra Porto Selvaggio e Santa Caterina. Doppio zoccolo,
piede a scarpa, cordone, beccatelli e caditoie, torretta sul terrazzo, scalone su tre archi con l'invito a mezzo tondo.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md. Pezzi comuni con le torri di Porto Cesareo: Modelli/torri_cesareo.py.

    blender -b Modelli/torrealto_torre.blend --python Modelli/torrealto_torre.py [-- bozza | arredi]    (arredi: i pini, scritti in world.json)
    blender -b Modelli/torrealto_torre.blend --python Tools/blender_landmark.py -- esporta

Misure lette sui prospetti e sulle piante di un rilievo laser pubblicato nel 2025, controllate su una foto (Tools/sorgenti/torrealto_torre/). Fonti e stime:
LEGGIMI.md lì accanto. Unità: metri; la facciata è quella di nord-est, con lo scalone: x a destra di chi la guarda (= nord-ovest), d verso chi guarda,
0 = centro della torre. Lo zero delle quote sta mezzo metro sopra l'angolo più basso dello zoccolo: davanti allo scalone la roccia sale di 80 cm.
"""
import json
import math
import os
import random
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(sys.path[0], "..", "Tools"))
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import proiezione  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from casarano_casaranello import pietrame  # noqa: E402
from galatone_crocifisso import prisma, quattro  # noqa: E402
from kit import ball, box, tube, wedge  # noqa: E402
from roccia import distanza, liscio  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torrealto_torre"
m = tc.materiali("alto_", {
    "PO": (0.725, 0.67, 0.585), "PE": (0.685, 0.62, 0.53), "PI": (0.775, 0.73, 0.65), "PN": (0.625, 0.58, 0.505), "PC": (0.49, 0.455, 0.40), "PR": (0.59, 0.54, 0.46),
    "MO": (0.575, 0.52, 0.43), "SC": (0.755, 0.655, 0.52), "CI": (0.76, 0.67, 0.53), "SL": (0.66, 0.60, 0.51), "LA": (0.66, 0.62, 0.55), "SE": (0.72, 0.645, 0.54),
    "BU": (0.10, 0.09, 0.08), "LE": (0.27, 0.17, 0.12), "FE": (0.20, 0.17, 0.15), "VI": (0.15, 0.185, 0.095), "VF": (0.29, 0.355, 0.165), "RO": (0.72, 0.675, 0.59),
    "CE": (0.60, 0.585, 0.55), "BI": (0.87, 0.845, 0.79), "SD": (0.60, 0.525, 0.42), "CO": (0.72, 0.62, 0.48), "VE": (0.40, 0.415, 0.235), "GH": (0.73, 0.665, 0.56),
    "TE": (0.36, 0.42, 0.32), "RS": (0.50, 0.43, 0.29), "RF": (0.60, 0.53, 0.42)})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (m.VE, m.GH, m.RO)

QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
H, ZT, ZC = 8.70, 8.60, 16.80                              # mezzo lato sopra il cordone, cordone, cornice
Z1, Z2, L1, L2 = 1.10, 2.30, 9.55, 9.24                    # i due gradoni dello zoccolo: quote e mezzi lati
PIEDE = 0.45                                               # quanto sporge la scarpa dove poggia sullo zoccolo
ZP, ZB = 16.75, 17.32                                      # terrazzo, parapetto fra i merli
OP, OQ = 0.52, 0.88                                        # aggetto del parapetto e delle caditoie


class Alta(tc.Torre):
    """la scarpa parte da sopra lo zoccolo, non da terra."""
    def esce(self, z):
        return PIEDE * min(1.0, (ZT - z) / (ZT - Z2)) if z < ZT else 0.0


T = Alta(m, H, PIEDE, ZT, ZC, 1569, fondo=Z2 - 0.06)
esce = T.esce


# ---- muri ------------------------------------------------------------------------------------------------------------------
def scende(x, z, c, w, cima, fondo, forza):
    """una colatura scura che si allarga e si spegne scendendo."""
    t = (cima - z) / (cima - fondo)
    return forza * max(0.0, 1 - abs(x - c) / (w * (1 + 0.6 * t))) * (1 - 0.55 * t) if 0 <= t <= 1 else 0.0


def nordest(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.45, 0.6, 1.4) + 0.5 * tc.macchie(x, z, 1.3, 1.7, 0.3)
    buio = (0.50 if z > ZT else 0.36) + 0.26 * s + 0.20 * q + scende(x, z, -3.1, 0.55, 16.7, 8.8, 0.9) - max(0.0, z - 15.6) * 0.25
    if z < ZT:                                             # calda e rosa ai due lati dello scalone, più scura agli angoli
        buio -= max(0.0, 0.75 - abs(abs(x) - 2.2) * 0.30)
    return m.PC if buio > 0.86 else m.PN if buio > 0.36 else m.PE if buio > 0.10 else m.PO


def sudest(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.5, 0.65, 3.1) + 0.5 * tc.macchie(x, z, 1.4, 1.8, 1.0)
    buio = 0.36 + 0.30 * s + 0.22 * q + scende(x, z, -0.1, 0.5, 16.6, 9.0, 0.6) + scende(x, z, 3.0, 0.6, 16.6, 8.0, 0.7)
    if z > ZT and abs(x) < 3.0:
        buio -= 0.30
    return m.PC if buio > 0.92 else m.PN if buio > 0.38 else m.PE if buio > 0.12 else m.PO


def sudovest(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.5, 0.65, 5.0) + 0.5 * tc.macchie(x, z, 1.4, 1.8, 2.0)
    buio = 0.14 + 0.32 * s + 0.26 * q + scende(x, z, -2.55, 0.9, 16.6, 2.4, 1.0)
    return m.PC if buio > 0.80 else m.PN if buio > 0.42 else m.PE if buio > 0.02 else m.PO


def nordovest(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.5, 0.65, 0.7) + 0.5 * tc.macchie(x, z, 1.4, 1.8, 4.0)
    buio = 0.10 + 0.30 * s + 0.20 * q + scende(x, z, 0.0, 0.5, 16.6, 11.0, 0.4) + (0.12 if z < ZT else 0.0)
    return m.PN if buio > 0.46 else m.PE if buio > 0.16 else m.PO if buio > -0.38 else m.PI


PORTA = (-0.52, 0.72, ZT + 0.05, 10.98, -0.45)
VANI = {0: [PORTA, (-3.72, -3.20, 9.70, 10.22, -0.5), (-8.02, -7.45, 10.40, 10.98, -0.3)], 1: [(-3.32, -2.60, 9.68, 11.08, -0.6)],
        2: [(-2.78, -2.04, 9.62, 11.08, -0.6), (2.06, 2.80, 9.62, 11.08, -0.6)], 3: [(-3.52, -2.62, 9.55, 10.80, -0.6), (2.60, 3.62, 9.90, 11.52, -0.6)]}
TELI = {0: (m.PN, m.PN), 1: (m.PO, m.PO), 2: (m.PE, m.PE), 3: (m.PE, m.PN)}


def zoccolo():
    """i due gradoni di fondazione, a conci grossi e rosi; lo spigolo di sopra è consumato."""
    caso = random.Random(41)
    for k, h in T.quattro():
        for r, (z0, z1, l) in enumerate(((-1.1, Z1, L1 - h), (Z1 - 0.05, Z2, L2 - h))):
            corsi = max(1, round((z1 - max(z0, -0.3)) / 0.30))
            giu = z1 - 0.30 * corsi
            for i in range(corsi):
                a, b = giu + 0.30 * i, giu + 0.30 * (i + 1)
                x, fine = -h - l, h + l
                while x < fine - 0.02:
                    p = min(caso.uniform(0.7, 1.6), fine - x)
                    if fine - x - p < 0.35:
                        p = fine - x
                    f = l - caso.uniform(0.0, 0.05) - (caso.uniform(0.02, 0.10) if i == corsi - 1 else 0.0)
                    mat = caso.choice((m.PEn, m.PEn, m.PNn, m.POn, m.SC))
                    zb = b - (caso.uniform(0.0, 0.10) if i == corsi - 1 else 0.0)
                    prisma(mat, [(x + 0.006, a + 0.004 if i else z0), (x + p - 0.006, a + 0.004 if i else z0), (x + p - 0.006, zb), (x + 0.006, zb + caso.uniform(-0.03, 0.0))], -0.75, f)
                    x += p
        wedge(m.PN, -h - L1 + h + 0.12, h + L1 - h - 0.12, [(-0.8, -1.1), (L1 - h - 0.12, -1.1), (L1 - h - 0.12, Z1 - 0.12), (-0.8, Z1 - 0.12)])
        wedge(m.PN, -L2 + 0.12, L2 - 0.12, [(-0.8, Z1 - 0.2), (L2 - h - 0.12, Z1 - 0.2), (L2 - h - 0.12, Z2 - 0.12), (-0.8, Z2 - 0.12)])


def torre():
    for k, f in enumerate((nordest, nordovest, sudovest, sudest)):
        T.parete(k, f, VANI[k])
        T.fondo_lontano(k, VANI[k], *TELI[k])
    zoccolo()
    # la porta: riquadro imbiancato, pannello liscio sopra il vano, lo stemmino in cima, grata
    f = H + 0.03
    x0, x1, z0, z1, _ = PORTA
    for a, b, p, q in ((-1.50, x0, ZT + 0.12, 12.74), (x1, 1.65, ZT + 0.12, 12.74), (x0, x1, 11.86, 12.74)):
        box(m.BI, a, b, p, q, H - 0.45, f)
    box(m.BI, x0, x1, z1, 11.86, H - 0.45, H - 0.10)
    box(m.BI, x0 - 0.02, x1 + 0.02, z1 - 0.02, z1 + 0.10, H - 0.45, H - 0.02)
    box(m.PIn, -1.56, 1.71, 12.70, 12.80, H - 0.2, f + 0.05)
    tc.scudo(m.PIn, 0.18, 13.02, 0.17, 0.26, H - 0.05, H + 0.07)
    box(m.PIn, -0.05, 0.41, 13.28, 13.36, H - 0.05, H + 0.08)
    for i in range(6):
        x = x0 + (x1 - x0) * (i + 0.5) / 6
        tube(m.FE, kit.P(x, z0, H - 0.32), kit.P(x, z1, H - 0.32), 0.016, 5)
    for z in (z0 + 0.3, z0 + 1.15, z1 - 0.25):
        box(m.FE, x0, x1, z - 0.025, z + 0.025, H - 0.335, H - 0.305)
    for k, h in T.quattro():                               # davanzali e piattabande
        for x0, x1, z0, z1, _ in VANI[k]:
            if k:
                box(m.PIn, x0 - 0.10, x1 + 0.10, z0 - 0.14, z0, -0.05, 0.02)
                box(m.PIn, x0 - 0.16, x1 + 0.16, z1, z1 + 0.27, -0.05, 0.012)
    corsa(m.MO, T.giro(), tc.tondo(0.02, ZT, 0.125, 6), -0.1)
    box(m.PR, -H + 0.3, H - 0.3, ZC - 0.35, ZP - 0.03, -H + 0.3, H - 0.3)
    lastra(m.LA, [(-H + 0.6, -H + 0.6), (H - 0.6, -H + 0.6), (H - 0.6, H - 0.6), (-H + 0.6, H - 0.6)], ZP - 0.1, ZP)
    corona()
    torretta()


# ---- coronamento -----------------------------------------------------------------------------------------------------------
CAD = {0: [(-3.62, -2.38), (-0.42, 0.82), (2.63, 3.87)], 1: [(-3.52, -2.28), (-0.48, 0.76), (2.58, 3.82)], 2: [(-3.22, -1.98), (-0.72, 0.52), (1.88, 3.12)], 3: [(-3.82, -2.58), (-0.72, 0.52), (2.23, 3.47)]}
MERLI = {0: [(-H - OP, -7.30), (-6.35, -4.45), (-1.95, -0.98), (1.30, 2.20), (4.35, 4.60), (5.25, H + OP)], 1: [(-H - OP, -7.10), (-6.00, -4.30), (-1.80, -0.95), (1.20, 2.15), (4.40, 6.20), (7.20, H + OP)],
         2: [(-H - OP, -7.20), (-6.10, -4.00), (-1.55, -1.10), (0.95, 1.45), (3.60, 5.50), (7.25, H + OP)], 3: [(-H - OP, -7.10), (-6.20, -4.40), (-2.10, -1.20), (1.00, 1.80), (4.10, 6.00), (7.00, H + OP)]}


def corona():
    for k, h in T.quattro():
        cad = CAD[k]
        e = OP if k % 2 == 0 else -0.02
        wedge(m.PR, -h - e, h + e, [(-0.1, ZC - 0.17), (OP - 0.05, ZC - 0.17), (OP - 0.05, ZC + 0.03), (-0.1, ZC + 0.03)])
        corsa(m.MO, scultura.scosta(T.linea(h, OP, OQ, cad), 0.0), tc.tondo(-0.02, ZC, 0.115, 6), -0.12)
        ball(m.MO, h + OP - 0.02, ZC, OP - 0.02, 0.118, 8)
        n = 30
        for i in range(n + 1):                             # beccatelli a mensola unica, fitti
            x = -h - 0.28 + (2 * h + 0.56) * i / n
            if any(a - 0.20 < x < b + 0.20 for a, b in cad) or (k % 2 and i in (0, n)):
                continue
            T.mensola(x + T.caso.uniform(-0.03, 0.03), 0.125, ZC - 0.52, ZC - 0.15, OP - 0.10)
        for a, b in cad:                                   # caditoie su doppie mensole
            cima = 17.86 + T.caso.uniform(-0.10, 0.06)
            for c in (a + 0.15, b - 0.15):
                T.mensola(c, 0.15, ZC - 0.98, ZC - 0.50, 0.40)
                T.mensola(c, 0.15, ZC - 0.60, ZC - 0.08, OQ - 0.04)
            T.merlo(a, b, ZC + 0.02, [cima + T.caso.uniform(-0.04, 0.03) for _ in range(3)], OQ - 0.26, OQ)
            for p, q in ((a, a + 0.26), (b - 0.26, b)):
                box(m.PR, p, q, ZC + 0.02, cima - 0.03, -0.05, OQ - 0.26)
            box(m.MO, a - 0.02, b + 0.02, cima - 0.02, cima + 0.05, OQ - 0.28, OQ + 0.03)
        if k == 2:                                         # la quarta, meno sporgente
            T.merlo(5.85, 7.0, ZC + 0.02, 17.72, -0.4, OP + 0.12)
        di = 0.02 if k % 2 else 0.0
        T.merlo(-h - OP + di, h + OP - di, ZC - 0.02, ZB, -0.90, OP)
        for a, b in MERLI[k]:
            T.merlo(max(a, -h - OP + di), min(b, h + OP - di), ZB - 0.05, 17.78 + T.caso.uniform(-0.12, 0.05), -0.88, OP - 0.004)
        for i in range(9):                                 # erbe secche fra le pietre del parapetto
            x = T.caso.uniform(-h, h)
            ox, oy, oz = kit.P(x, ZB + 0.02, T.caso.uniform(-0.6, 0.2))
            pt.ciuffo(T.caso, T.caso.choice((m.RS, m.VF)), ox, oy, oz, 0.35, 0.3, 6)


def torretta():
    """la stanzetta della vedetta sull'angolo est del terrazzo: volta a botte, porta verso nord-ovest, scaletta di fianco."""
    x0, x1, d0, d1, z = -6.74, -1.75, 2.34, 6.56, 20.22
    caso = random.Random(6)
    porta = (3.30, 4.10, ZP, ZP + 1.95)
    n = 14
    for i in range(n):                                     # corsi di conci, a fasce
        a, b = ZP - 0.05 + (z - ZP + 0.05) * i / n, ZP - 0.05 + (z - ZP + 0.05) * (i + 1) / n
        mat, e = caso.choice((m.POn, m.PEn, m.POn, m.PNn)), caso.uniform(-0.008, 0.008)
        box(mat, x0 - e, x1 + e, a, b + 0.002, d1 - 0.35, d1 + e)
        box(mat, x0 - e, x1 + e, a, b + 0.002, d0 - e, d0 + 0.35)
        box(mat, x0 - e, x0 + 0.35, a, b + 0.002, d0 + 0.34, d1 - 0.34)
        for p, q in ([(d0 + 0.34, porta[0]), (porta[1], d1 - 0.34)] if (a + b) / 2 < porta[3] else [(d0 + 0.34, d1 - 0.34)]):
            box(mat, x1 - 0.35, x1 + e, a, b + 0.002, p, q)
    box(m.BU, x1 - 0.50, x1 - 0.46, ZP, porta[3] + 0.1, porta[0] - 0.2, porta[1] + 0.2)
    lastra(m.LA, [(x0 - 0.05, d0 - 0.05), (x1 + 0.05, d0 - 0.05), (x1 + 0.05, d1 + 0.05), (x0 - 0.05, d1 + 0.05)], z, z + 0.10)
    box(m.BU, -6.76, -6.70, 18.1, 18.8, 3.2, 3.9)          # finestrella verso il mare di Gallipoli
    for i in range(9):                                     # scaletta esterna contro il lato di sud-ovest
        box(m.SL, x1 + 0.30 - 0.36 * (i + 1), x1 + 0.30 - 0.36 * i, ZP - 0.05, ZP + 0.36 * (i + 1), d0 - 0.85, d0 - 0.005)
    box(m.PR, -6.95, -6.15, ZP - 0.05, 17.95, 0.6, 1.5)    # il cassone della canna fumaria e il comignolo dall'altra parte
    box(m.PR, 5.05, 5.85, ZP - 0.05, 18.22, 6.5, 7.2)
    box(m.MO, 4.98, 5.92, 18.22, 18.32, 6.43, 7.27)
    tube(m.FE, kit.P(-6.5, z, 6.3), kit.P(-6.5, z + 1.55, 6.3), 0.022, 6)                                        # l'antenna
    tube(m.FE, kit.P(-6.5, z + 1.0, 6.3), kit.P(-5.8, z + 0.05, 6.0), 0.012, 5)


# ---- scalone ---------------------------------------------------------------------------------------------------------------
FU, IN, DA, FINE = 1.10, 0.80, 8.72, 23.95                 # filo esterno e interno dei parapetti, contro la torre, in fondo
ARCHI = ((9.62, 0.94, 7.05), (14.73, 1.08, 5.06), (19.90, 1.06, 3.07))         # centro (d), raggio, imposta
CRESTA = [(DA, 9.32), (13.50, 9.32), (15.60, 7.20), (17.50, 7.18), (19.68, 5.04), (21.65, 5.03), (23.90, 3.46), (FINE, 3.44)]
RAMPE = [(ZT + 0.03, 13.75, 15.95, 6.50, 10), (6.50, 17.70, 19.95, 4.36, 10), (4.36, 21.80, 23.98, 2.25, 10)]      # quota, prima e ultima alzata, quota, alzate
TERRA, R0, PASSO = 0.80, 4.22, 0.42                        # invito a mezzo tondo: quota della roccia, raggio di fuori, pedata


def pancia(n, a):
    q = [(a, -0.8)]
    for c, r, zi in ARCHI[::-1]:
        q += [(c + r, -0.8)] + [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))]
        if c > 11:
            q.append((c - r, -0.8))
    return q + [(DA, ARCHI[0][2])]


def gradoni(liscia=False):
    q = [(DA, RAMPE[0][0])]
    for za, da, db, zb, n in RAMPE:
        if liscia:
            q += [(da - 0.05, za), (db, zb)]
            continue
        a, p = (za - zb) / n, (db - da) / (n - 1)
        for i in range(n):
            q += [(da + p * i, za - a * i), (da + p * i, za - a * (i + 1))]
    return q


def alta(d):
    return next((za + (zb - za) * (d - da) / (db - da) for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:]) if da <= d <= db), 0.0)


def mezzaluna(r, z0, z1, mat, n=20):
    p = [(r * math.cos(math.pi * i / n), FINE + 0.02 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    v = [kit.P(x, z, d) for z in (z0, z1) for x, d in p]
    k = n + 1
    kit.add(mat, v, [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)] + [list(range(k, 2 * k)), list(range(k - 1, -1, -1))])


def scala():
    n = 14
    wedge(m.SL, -IN - 0.01, IN + 0.01, gradoni() + [(FINE, 1.9), (21.6, 3.9), (17.6, 6.0), (13.6, 8.1), (DA, 8.1)])
    wedge(m.SD, -IN - 0.02, IN + 0.02, [(DA, 8.35), (13.5, 8.35), (15.95, 6.2), (17.6, 6.2), (19.9, 4.1), (21.7, 4.1), (23.5, 2.1), (FINE - 0.02, 2.1)] + pancia(n, FINE - 0.02))
    for za, da, db, zb, q in RAMPE:
        a, p = (za - zb) / q, (db - da) / (q - 1)
        for i in range(q):
            box(m.CI, -IN, IN, za - a * i - 0.05, za - a * i + 0.008, da + p * i - 0.12, da + p * i + 0.022)
    caso = random.Random(3)
    F = quattro(0.0, 0.0, 0.0, 0.0)
    for k, s in ((1, -1), (3, 1)):                         # i due fianchi: x del piano = s * d
        x0, x1 = (IN, FU) if k == 1 else (-FU, -IN)
        wedge(m.SC, x0, x1, [(d, z - 0.03) for d, z in CRESTA] + pancia(n, FINE))
        kit.frame[:] = F[k][0]
        for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:-1]):                    # la cimasa, alta mezzo metro, un dito in fuori
            q = max(1, round((db - da) / 0.62))
            for i in range(q):
                a, b = da + (db - da) * i / q + 0.006, da + (db - da) * (i + 1) / q - 0.006
                h = lambda d: za + (zb - za) * (d - da) / (db - da)
                p = [(s * a, h(a) - 0.72), (s * b, h(b) - 0.72), (s * b, h(b) - caso.uniform(0, 0.03)), (s * a, h(a) - caso.uniform(0, 0.03))]
                prisma(caso.choice((m.CI, m.CI, m.SC)), p, IN - 0.012, FU + caso.uniform(0.035, 0.050))
        for r in range(0, 36):                             # conci in fuori, corso per corso
            z, d = 0.25 * r + 0.01, 9.0 + 0.25 * (r % 2)
            while d < FINE - 0.4:
                lungo = caso.uniform(0.32, 0.6)
                libero = all(abs(d + lungo / 2 - c) > q + 0.62 or z > zi + q + 0.42 for c, q, zi in ARCHI)
                if libero and z + 1.05 < min(alta(d), alta(d + lungo)) and caso.random() < (0.45 if z < 2.6 else 0.24):
                    a, b = sorted((s * (d + 0.01), s * (d + lungo - 0.01)))
                    box(caso.choice((m.SC, m.SC, m.SC, m.PEn)), a, b, z + 0.012, z + 0.238, FU - 0.03, FU + caso.uniform(0.010, 0.034))
                d += lungo
        for c, r, zi in ARCHI:                             # ghiere degli archi e spalle a conci
            q = 11
            for i in range(q):
                t0, t1 = math.pi * i / q, math.pi * (i + 1) / q
                if c < 11 and t1 > 2.3:
                    continue
                fuori = 0.30 + 0.05 * (i % 2)
                p = [(s * (c + w * math.cos(t)), zi + w * math.sin(t)) for w, t in ((r, t0 + 0.01), (r + fuori, t0 + 0.01), (r + fuori, t1 - 0.01), (r, t1 - 0.01))]
                prisma(m.SC, p, FU - 0.02, FU + (0.022 if i % 2 else 0.012))
            for lato in (1, -1):
                if c < 11 and lato < 0:
                    continue
                for i in range(int(zi / 0.25)):
                    w = 0.52 if i % 2 else 0.30
                    a, b = sorted((s * (c + lato * r), s * (c + lato * (r + w * caso.uniform(0.85, 1.15)))))
                    if caso.random() < 0.8:
                        box(caso.choice((m.SC, m.SC, m.PEn)), a, b, 0.25 * i + 0.008, 0.25 * i + 0.242, FU - 0.03, FU + caso.uniform(0.008, 0.028))
        kit.frame[:] = QUADRO
    # muro di testa: scende a sbieco dai parapetti verso i due lati dell'invito
    for s in (-1, 1):
        prisma(m.SC, [(s * x, z) for x, z in ((0.80, -0.8), (R0 - 0.15, -0.8), (R0 - 0.15, 1.05), (3.55, 1.12), (1.10, 3.30), (0.80, 3.40))][::s], FINE - 0.36, FINE + 0.03)
        for i in range(5):
            f = lambda t: (1.05 + 2.55 * t, 3.36 - 2.22 * t)
            a, b = f(i / 5 + 0.004), f((i + 1) / 5 - 0.004)
            prisma(m.CI, [(s * a[0], a[1] - 0.30), (s * b[0], b[1] - 0.30), (s * b[0], b[1]), (s * a[0], a[1])][::s], FINE - 0.40, FINE + 0.05 + caso.uniform(0, 0.012))
    for i in range(8):                                     # invito: otto gradini a mezzo tondo
        z1 = TERRA + (RAMPE[-1][3] - TERRA) * (i + 1) / 8
        r = R0 - PASSO * i
        mezzaluna(r - 0.03, -0.8, z1 - 0.055, m.SL)
        mezzaluna(r, z1 - 0.06, z1, m.CI)
    # il cancelletto nel pilone, dentro il secondo arco
    d = ARCHI[1][0] - ARCHI[1][1]
    box(m.BU, -0.42, 0.42, 0.7, 2.55, d - 0.02, d + 0.006)
    box(m.MO, -0.55, 0.55, 2.55, 2.75, d - 0.02, d + 0.03)
    for i in range(7):
        x = -0.36 + 0.12 * i
        box(m.FE, x - 0.010, x + 0.010, 0.75, 2.52, d + 0.03, d + 0.05)
    for z in (0.95, 1.65, 2.35):
        box(m.FE, -0.40, 0.40, z - 0.015, z + 0.015, d + 0.025, d + 0.055)


# ---- attorno ---------------------------------------------------------------------------------------------------------------
N1, N2 = roccia.Rumore(61), roccia.Rumore(62)
ter = tc.terreno(ID)
SLARGO = (16.0, 27.8, 6.6)                                 # lo spiazzo tondo davanti allo scalone (x, d, raggio)
VIA = [[(0.0, 29.0), (6.0, 30.5), (13.0, 28.5)], [(0.0, 29.0), (-3.5, 33.0), (-6.0, 40.0)], [(-2.0, 28.5), (-6.5, 25.0), (-11.5, 17.0), (-13.0, 8.0), (-13.5, -4.0), (-10.0, -13.0), (2.0, -15.0), (13.0, -12.5), (14.5, -2.0), (14.0, 9.0), (11.0, 19.0), (12.0, 24.0)]]
MURO = [(-10.5, 40.5), (-7.2, 36.6), (4.6, 36.2), (8.0, 35.8), (9.4, 34.4)]


def quota(X, D):
    """la roccia attorno: mezzo metro sotto l'angolo più basso, 80 cm davanti allo scalone, con gli scalini naturali."""
    X, D = np.asarray(X, float), np.asarray(D, float)
    a = 0.80 * liscio(9.0, 14.0, D) * liscio(38.0, 31.0, D) * liscio(21.0, 13.0, np.abs(X - 3.0))
    a = np.maximum(a, 0.42 * liscio(8.0, 2.0, np.abs(X)) * liscio(-19.0, -14.0, D) * (D < 0))
    piede = np.maximum(np.maximum(np.abs(X), np.abs(D)) - L1, 0)
    a = a + (0.15 * N1(X / 2.4, D / 2.4, 2.0) + 0.08 * N2(X / 0.9, D / 0.9, 3.0) + 0.12) * liscio(0.0, 1.5, piede) + 0.08
    fuori = np.maximum(np.hypot(X, D * 1.0) - 17.0, 0) * (D < 8) + np.maximum(np.hypot(X - 3.0, np.maximum(D - 18.0, 0)) - 18.0, 0) * (D >= 8)
    return a - 0.5 * liscio(0.0, 4.0, fuori + 1.4 * N1(X / 4.0, D / 4.0, 7.0))


def suolo(x, d):
    return max(ter(x, d), ter(x, d) + float(quota(np.array([x]), np.array([d]))[0]))


def terra():
    p = 0.62
    x, d = np.arange(-22.0, 26.1, p), np.arange(-22.0, 42.1, p)
    X, D = np.meshgrid(x, d, indexing="ij")
    base = np.array([[ter(a, b) for b in d] for a in x])
    Z, n = quota(X, D) + base, len(d)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(len(x) - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    sopra = (quota(X, D)).reshape(-1)
    dentro = np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1])) < L1 - 0.7
    t = t[(sopra[t].max(1) > -0.02) & ~dentro[t].all(1)]
    vu, tu = roccia.alleggerisci(v, t, 900)
    pt.solo_urto(vu, tu)
    erba = lambda x, y: 0.9 * N1(x / 2.6, y / 2.6, 41.0) + 0.7 * N2(x / 1.0, y / 1.0, 42.0) - 0.42 + 0.55 * liscio(8.0, 18.0, x) * liscio(18.0, 6.0, -y)
    via = lambda x, y: np.maximum(1.05 - distanza([[(a, -b) for a, b in g] for g in VIA], x, y, False), SLARGO[2] - np.hypot(x - SLARGO[0], -y - SLARGO[1])) + 0.5 * N1(x / 1.7, y / 1.7, 21.0)
    fitta = v, t
    for tris, metti in ((6500, pt.posa), (2400, pt.lontano)):
        v, t = roccia.alleggerisci(*fitta, tris)
        for s in (erba, via):
            v, t = roccia.taglia_su(v, t, s(v[:, 0], v[:, 1]), np.ones(len(t), bool))
        c = v[t].mean(1)
        mat = np.full(len(t), m.RO, object)
        mat[erba(c[:, 0], c[:, 1]) > 0] = m.VE
        mat[via(c[:, 0], c[:, 1]) > 0] = m.GH
        metti(v, t, mat)


def libero(x, d, o=0.0):
    return max(abs(x), abs(d)) > L1 + 0.5 + o and not (abs(x) < 5.0 + o and 8 < d < 30) and math.hypot(x - SLARGO[0], d - SLARGO[1]) > SLARGO[2] - 0.5 + o \
        and float(distanza([[(a, -b) for a, b in g] for g in VIA], np.array([[x]]), np.array([[-d]]), False)[0, 0]) > 0.9 + o


def attorno(bozza):
    caso = random.Random(12)
    for _ in range(90 if bozza else 330):                  # pietre e lastre di roccia
        x, d = caso.uniform(-21, 25), caso.uniform(-21, 41)
        if libero(x, d, -0.2):
            r = 0.10 + 0.42 * caso.random() ** 2.4
            pt.sasso(caso, x, -d, suolo(x, d) + r * 0.05, r, caso.choice((m.RO, m.RO, m.SE)), 0.8)
    for _ in range(80 if bozza else 260):
        x, d = caso.uniform(-22, 26), caso.uniform(-22, 42)
        if libero(x, d) and N1(np.array([x / 4.5]), np.array([d / 4.5]), 60.0)[0] > -0.2:
            pt.ciuffo(caso, caso.choice((m.RS, m.RS, m.VF)), x, -d, suolo(x, d), caso.uniform(0.25, 0.55), 0.5, 8)
    for g in (MURO[:2], MURO[1:]):                         # muretti a secco che chiudono lo spiazzo verso la pineta
        q = []
        for (xa, da), (xb, db) in zip(g, g[1:]):
            k = max(1, round(math.hypot(xb - xa, db - da) / 1.0))
            q += [(xa + (xb - xa) * i / k, da + (db - da) * i / k) for i in range(k)]
        q.append(g[-1])
        for i, ((xa, da), (xb, db)) in enumerate(zip(q, q[1:])):
            L = math.hypot(xb - xa, db - da)
            nx, nd = -(db - da) / L, (xb - xa) / L
            za, zb = suolo(xa, da), suolo(xb, db)
            v = [kit.P(a + s * nx * w, z, b + s * nd * w) for a, b, z0 in ((xa, da, za), (xb, db, zb)) for s, w, z in ((-1, 0.36, z0 - 0.5), (1, 0.36, z0 - 0.5), (1, 0.24, z0 + 0.72), (-1, 0.24, z0 + 0.72))]
            f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
            kit.add(m.SE, v, f)
            pt.solo_urto(v, [t for a, b, c, e in f for t in ([a, b, c], [a, c, e])])
            for _ in range(4 if bozza else 12):
                t, o = caso.random(), caso.choice((-1, 1)) * caso.uniform(0.05, 0.36)
                r = caso.uniform(0.12, 0.22)
                h = caso.uniform(0.05, 0.75)
                pt.sasso(caso, xa + (xb - xa) * t + nx * o, -(da + (db - da) * t + nd * o), za + (zb - za) * t + (h if abs(o) > 0.22 else 0.74), r, caso.choice((m.SE, m.RO)))
    # lentischi ai bordi e ai piedi del muro verso il mare; l'agave davanti all'angolo
    for i, (x, d, r, h) in enumerate(((-13.2, 11.5, 1.2, 1.1), (-16.5, 3.5, 1.6, 1.5), (-15.2, -9.0, 1.3, 1.2), (11.2, 1.6, 0.8, 0.9), (17.5, 6.5, 1.5, 1.3), (17.0, 14.5, 1.2, 1.0), (-7.0, -17.5, 1.4, 1.2), (5.5, -17.8, 1.7, 1.5), (-12.5, 27.5, 1.5, 1.6),
                                      (-10.0, 31.5, 1.1, 1.0), (21.5, -5.0, 1.4, 1.2), (3.4, 34.0, 0.9, 0.8), (23.5, 20.5, 1.2, 1.1), (-17.5, 21.0, 1.7, 1.8), (-18.5, 15.5, 1.3, 1.3))):
        tc.cespo(m, x, d, r, h, 90 + i, int((60 if bozza else 150) * r), z0=suolo(x, d) - 0.05)
    for x, d, k in ((9.0, 14.6, 1.0), (10.3, 13.9, 0.8), (9.6, 15.9, 0.7)):
        agave(caso, x, d, 1.25 * k)


def agave(caso, x, d, alta):
    z = suolo(x, d)
    for i in range(15):                                    # foglie a lama carnosa: due falde a V
        g, su = 2.399 * i, 0.35 + 0.95 * i / 15
        ux, ud = math.cos(g), math.sin(g)
        l = alta * (1.05 - 0.35 * i / 15) * caso.uniform(0.9, 1.1)
        p = lambda t, w, giu: kit.P(x + ux * l * t * math.cos(su) - ud * w, z + 0.05 + l * t * math.sin(su) * (1 - 0.18 * t) - giu, d + ud * l * t * math.cos(su) + ux * w)
        w = 0.085 * alta
        v = [p(0.02, 0, 0.03)] + [q for t, k in ((0.10, 0.75), (0.45, 1.0), (0.78, 0.6)) for q in (p(t, -w * k, 0), p(t, 0, 0.035), p(t, w * k, 0))] + [p(1.0, 0, 0)]
        kit.add(m.TE, v, [[0, 2, 1], [0, 3, 2], [1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 8, 7], [5, 6, 9, 8], [7, 8, 10], [8, 9, 10], [0, 1, 4, 7, 10, 9, 6, 3]])


def edera():
    """il verde cresciuto nella colatura del lato verso il mare e ai suoi piedi."""
    caso = random.Random(33)
    telaio, h = quattro(0.0, 0.0, H, H)[2]
    kit.frame[:] = telaio
    for cx, cz, rx, rz, quante in ((-2.55, 13.8, 0.55, 2.6, 260), (-2.6, 5.6, 0.6, 1.6, 90), (-3.9, 2.5, 1.5, 0.75, 300), (-2.0, 1.2, 1.8, 0.8, 240), (-0.6, 13.2, 0.25, 0.3, 24)):
        for _ in range(quante):
            a, r = caso.uniform(0, 6.283), caso.random() ** 0.6
            x, z = cx + rx * r * math.cos(a), cz + rz * r * math.sin(a)
            if z < 0.1:
                continue
            f = (esce(z) if z > Z2 else (L2 if z > Z1 else L1) - h) + caso.uniform(0.02, 0.16) * (1.3 - r)
            s, g, e = caso.uniform(0.09, 0.17), caso.uniform(0, 6.283), caso.uniform(-0.05, 0.05)
            p = [(x + s * math.cos(g + t), z + s * 0.8 * math.sin(g + t), f + e * math.cos(t)) for t in (0.0, 1.9, 3.14, 4.4)]
            kit.add(caso.choice((m.VI, m.VF, m.VF)), [kit.P(*q) for q in p], [[0, 1, 2, 3]])
    kit.frame[:] = QUADRO


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(m.PO, -L1, L1, -1.2, Z1, -L1, L1)
        box(m.PO, -L2, L2, Z1, Z2, -L2, L2)
        tc.tronco(m.PO, H + PIEDE, Z2, H, ZT)
        tc.tronco(m.PO, H, ZT, H, ZC)
        for k, h in T.quattro():
            e = OP if k % 2 == 0 else -0.9
            box(m.PR, -h - e, h + e, ZC - 0.1, 17.6, -0.90, OP)
        box(m.PR, -H, H, ZC - 0.1, ZP, -H, H)
        box(m.PR, -6.74, -1.75, ZP, 20.3, 2.34, 6.56)
        wedge(m.SL, -IN - 0.02, IN + 0.02, gradoni(True) + pancia(6, FINE))
        for s in (-1, 1):
            x0, x1 = sorted((s * IN, s * FU))
            wedge(m.SC, x0, x1, CRESTA + pancia(6, FINE))
            prisma(m.SC, [(s * x, z) for x, z in ((0.80, -0.8), (R0 - 0.15, -0.8), (R0 - 0.15, 1.05), (3.55, 1.12), (1.10, 3.30), (0.80, 3.40))][::s], FINE - 0.36, FINE)
        for i in range(8):
            mezzaluna(R0 - PASSO * i, -0.8, TERRA + (RAMPE[-1][3] - TERRA) * (i + 1) / 8, m.SL, 8)
    tc.solo_urto(f)


def pineta():
    """i pini d'Aleppo che arrivano fino allo spiazzo, a levante: sono `arredi` del luogo (copie della libreria), non parte del modello."""
    mondo = os.path.join(kit.HERE, "..", "Assets/Salento/Resources/Salento")
    f = os.path.join(mondo, "world.json")
    righe = open(f, encoding="utf-8").read().split("\n")
    i = next(k for k, r in enumerate(righe) if '"id": "%s"' % ID in r)
    luogo = json.loads(righe[i].strip().rstrip(","))
    g = math.radians(luogo["heading"])
    qui = proiezione.Proiezione(json.loads("\n".join(righe))).gioco(luogo["lat"], luogo["lon"])
    vie = []
    for r in json.load(open(os.path.join(mondo, "strade.json"), encoding="utf-8"))["roads"]:
        q = np.array(r["points"], float).reshape(-1, 2) - qui
        vie += [(a, b) for a, b in zip(q, q[1:]) if min(np.hypot(*a), np.hypot(*b)) < 160]
    caso, messi, voci = random.Random(1568), [], []
    for _ in range(9000):
        e, n = caso.uniform(12, 84), caso.uniform(-52, 66)
        x, d = e * math.cos(g) - n * math.sin(g), -(e * math.sin(g) + n * math.cos(g))
        orlo = 23.0 + 5.0 * math.sin(n / 13.0) + 3.0 * math.sin(n / 5.1 + 1.0) - 6.0 * liscio(26.0, 40.0, n)
        if e < orlo or min((math.hypot(e - a, n - b) for a, b in messi), default=99) < 5.4 or math.hypot(x - SLARGO[0], d - SLARGO[1]) < SLARGO[2] + 2.5:
            continue
        if float(distanza(VIA, np.array([[x]]), np.array([[d]]), False)[0, 0]) < 2.4 or (abs(x) < 7.5 and 5 < d < 33) or max(abs(x), abs(d)) < L1 + 5:
            continue
        if vie and min(lungo(np.array((e, n)), a, b) for a, b in vie) < 7.5:
            continue
        messi.append((e, n))
        k, grande = caso.random(), 0.52 + 0.34 * liscio(0.0, 26.0, e - orlo)
        voci.append("%s:%.1f,%.1f,%.2f,%d,-0.12" % ("pino_3" if k < 0.46 else "pino_4" if k < 0.92 else "pino_1", x, -d, grande * caso.uniform(0.85, 1.2), caso.randrange(360)))
    r = re.sub(r', "arredi": "[^"]*"', "", righe[i]).rstrip()
    coda = "," if r.endswith(",") else ""
    righe[i] = r.rstrip(",").rstrip()[:-1].rstrip() + ', "arredi": "%s" }%s' % (";".join(voci), coda)
    json.loads("\n".join(righe))
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(righe))
    print("pini:", len(voci))


def lungo(p, a, b):
    t = min(1.0, max(0.0, float(np.dot(p - a, b - a)) / (float(np.dot(b - a, b - a)) or 1.0)))
    return float(np.hypot(*(a + (b - a) * t - p)))


def main():
    if "arredi" in sys.argv:
        pineta()
        return
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = QUADRO
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    edera()
    scala()
    terra()
    attorno(bozza)
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_spigoli"] = 0.60, True
    ob["lod1_fermi"] = ",".join(m.MURI + (m.LA, m.BU, m.SC, m.SD, m.SL, m.BI, m.PEn, m.PNn, m.POn))
    ob["lod1_via"] = ",".join((m.VF, m.RS, m.FE, m.TE, m.VE, m.GH, m.RO))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-1.0, gira=False))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture("alto_", 1569))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture(prefisso, seme):
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    conci = lambda v, fuga, macchia: ("conci", 256, 8, 4, v, fuga, macchia)             # 8 corsi in 2 metri = 25 cm
    img = scultura.pietre_texture(prefisso, seme, {
        m.PO: conci(0.035, 0.86, 0.08), m.PE: conci(0.045, 0.82, 0.10), m.PI: conci(0.04, 0.92, 0.06), m.PN: conci(0.045, 0.88, 0.11), m.PC: conci(0.10, 1.06, 0.12),
        m.POn: conci(0.055, 0.86, 0.08), m.PEn: conci(0.085, 0.80, 0.09), m.PIn: rumore(0.05, 0.004), m.PNn: conci(0.09, 0.90, 0.10),
        m.PR: conci(0.09, 0.84, 0.12), m.MO: rumore(0.14, 0.02), m.SC: conci(0.07, 0.84, 0.09), m.CI: rumore(0.09, 0.015), m.SL: rumore(0.10, 0.01),
        m.LA: rumore(0.09, 0.02, 256), m.BU: rumore(0.05, 0.0), m.LE: rumore(0.12, 0.0), m.FE: rumore(0.06, 0.0), m.VI: rumore(0.20, 0.05), m.VF: rumore(0.18, 0.0),
        m.RO: rumore(0.17, 0.05, 256), m.CE: rumore(0.07, 0.01), m.BI: rumore(0.08, 0.02), m.SD: conci(0.07, 0.84, 0.10), m.CO: rumore(0.16, 0.05), m.VE: rumore(0.18, 0.09, 256),
        m.GH: rumore(0.11, 0.05, 256), m.TE: rumore(0.10, 0.0), m.RS: rumore(0.10, 0.0), m.RF: rumore(0.10, 0.0)})
    img[m.SE] = pietrame(m.SE, 11, seme, prefisso=prefisso)
    return img


if __name__ == "__main__":
    main()
