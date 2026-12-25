"""
Chiesa di Sant'Angelo a Lecce (Santa Maria di Costantinopoli): facciata barocca mai finita, ricostruita nel 1663. Due colonne e otto
lesene scanalate, quattro nicchie vuote, portale col timpano curvo, la Madonna fra due figure sedute, l'iscrizione retta dai putti;
sopra, colonne e lesene interrotte a metà, due finestre cieche e le volute ai lati; dietro, navata, navatelle, transetto e coro.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_angelo.blend --python Modelli/lecce_angelo.py [-- bozza]
    blender -b Modelli/lecce_angelo.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto di scorcio dallo stesso marciapiede con la macchina ricostruita (obiettivo decentrabile, in bolla), pianta di
OpenStreetMap, gronda della Carta Tecnica, ortofoto di più anni (Tools/sorgenti/lecce_angelo/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo a destra di chi guarda), d verso chi guarda (0 = filo del muro), z dalla via.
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
import lecce_grazia as lgr  # noqa: E402
import lecce_santa_chiara as lsc  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
import soleto_assunta as soleto  # noqa: E402
import statue  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, fila, giro, scaglia, tra  # noqa: E402
from lecce_grazia import aperto, dentelli_su, ovoli, uovo  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido, viso, volto  # noqa: E402
from soleto_assunta import arco_vano  # noqa: E402

kit.P = _P                                                 # le altre ricette alzano il piano di terra: qui no
ID = "lecce_angelo"
N, FILE = "lan_", "lecce_an_"
MU, LE, LI, SO, CO, CF, SC, SF, ZO, SP, NI, OM, PO, LG, VT, GR, GB, LA, TE, TT, BU, LS, SL, GN, GG, VE = (N + n for n in (
    "muro", "lesene", "listelli", "solchi", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "zoccolo", "sporco", "nicchia", "ombra", "porta", "infisso", "vetro", "gradini", "gradini_bordo",
    "fianchi", "coppi", "terrazza", "buio", "solcato", "fogliame", "grana", "grigio", "vetrata"))
kit.COLORS.update({
    MU: (0.84, 0.745, 0.60), LE: (0.845, 0.75, 0.607), LI: (0.845, 0.75, 0.607), SO: (0.69, 0.59, 0.46), CO: (0.82, 0.73, 0.59), CF: (0.82, 0.73, 0.59), SC: (0.84, 0.745, 0.60), SF: (0.825, 0.72, 0.565),
    ZO: (0.70, 0.60, 0.465), SP: (0.555, 0.51, 0.43), NI: (0.80, 0.69, 0.53), OM: (0.45, 0.345, 0.23), PO: (0.20, 0.235, 0.215), LG: (0.55, 0.56, 0.56), VT: (0.42, 0.50, 0.55), VE: (0.56, 0.66, 0.70),
    GR: (0.66, 0.60, 0.51), GB: (0.70, 0.64, 0.55), LA: (0.80, 0.72, 0.595), TE: (0.56, 0.41, 0.33), TT: (0.60, 0.57, 0.51), BU: (0.05, 0.045, 0.045), LS: (0.845, 0.76, 0.63), SL: (0.825, 0.73, 0.585),
    GN: (0.78, 0.68, 0.53), GG: (0.77, 0.735, 0.665)})
kit.TILE.update({MU: 4.0, LE: 4.0, LI: 3.0, SO: 3.0, CO: 2.0, CF: 2.0, SC: 1.6, SF: 1.6, ZO: 3.0, SP: 2.0, NI: 3.0, OM: 1.2, PO: 1.2, LG: 1.0, VT: 1.0, GR: 2.4, GB: 2.4, LA: 5.0, TE: 2.4, TT: 4.0, BU: 1.0,
                 LS: 0.70, SL: 0.55, GN: 0.80, GG: 5.0, VE: 3.2})
A, B = (-10.3, -5.0), (10.3, -5.0)
LAT = (1, -1)
for m_ in (lca, lsc, lsi, lgr):                            # gli attrezzi delle altre chiese disegnano coi materiali di questa
    for k_, v_ in dict(MU=MU, LE=LE if m_ is lgr else LS, LI=LI, SO=SO, CO=CO, CF=CF, SC=SC, SF=SF, OM=OM, ZO=ZO, NI=NI, LS=LS, SL=SL, SP=SP, PA=MU, FILE=FILE).items():
        setattr(m_, k_, v_)
lsi.FI, lsi.SO, lsi.SA = SF, SO, SO

# ---- quote e pianta (x, d) di mezza facciata ---------------------------------------------------------------------------------------
XB, DB, RB = 2.10, 0.32, (0.35, 0.315)                     # colonna di sotto: asse, sporgenza, raggi
XA, DA, RA = 2.05, 0.22, (0.285, 0.275)                    # colonna di sopra
ZS, ZD, ZF, ZK, ZC, ZR, ZG, ZT = 2.28, 2.58, 2.97, 8.45, 9.32, 9.74, 10.20, 10.68   # cimasa dello zoccolo, base, fusti, capitelli, architrave, fregio, cornice, cima
L1, L2 = (4.58, 5.45), (7.47, 8.53)                        # lesene; ai lati di ognuna c'è una striscia più arretrata
S1, S2 = (4.27, 5.76), (7.16, 8.90)
DL, DS = 0.17, 0.08
NIC = ((3.63, 0.485), (6.67, 0.535))                       # nicchie: asse e mezza luce
ORD = [(0.0, 0.05), (1.74, 0.05), (1.74, 0.70), (2.46, 0.70), (2.46, 0.11), (2.85, 0.11), (2.85, 0.05), (S1[0], 0.05), (S1[0], 0.11), (L1[0], 0.11), (L1[0], 0.21), (L1[1], 0.21), (L1[1], 0.11), (S1[1], 0.11),
       (S1[1], 0.05), (S2[0], 0.05), (S2[0], 0.11), (L2[0], 0.11), (L2[0], 0.21), (L2[1], 0.21), (L2[1], 0.11), (S2[1], 0.11), (S2[1], -0.50)]
DN = -0.35                                                 # muro grigio della navata, dietro l'ordine alto
SOGLIA = 0.48


def due(m):
    """pianta intera da mezza."""
    return [(-x, d) for x, d in m[::-1] if x > 1e-6] + [p for p in m if p[0] > 1e-6]


def lato(m, s):
    """mezza pianta da un lato, sempre percorsa da sinistra a destra."""
    return m if s > 0 else [(-x, d) for x, d in m[::-1]]


# ---- muri --------------------------------------------------------------------------------------------------------------------------
def muri():
    solido(MU, rett(-2.9, 2.9, -0.4, 10.3), [(rett(-1.165, 1.165, 0.1, 4.93), None)], -0.80, 0.0)
    for s in LAT:
        for (c, r), a, b in zip(NIC, (2.85, 5.15), (5.10, 8.90)):
            solido(MU, rett(*tra(s, a, b), -0.4, 10.3), [(arco_vano(s * c, 3.72, 5.45, r - 0.015, 16), None)], -0.80, 0.0)
    for a, b in ((-9.0, -5.72), (5.72, 9.0)):              # il muro finisce dietro la cornice; in mezzo sale l'ordine alto
        box(MU, a, b, 10.2, 10.70, -0.80, 0.02)


def zoccolo():
    for s in LAT:
        q = [(1.62, 0.10), (1.62, 0.74), (2.64, 0.74), (2.64, 0.10), (9.10, 0.10), (9.10, -0.5)]
        pl = lato(q, s)
        corsa(ZO, pl, [(0.0, 0.80), (0.0, 2.06)], -0.3)
        corsa(ZO, pl, [(0.18, -0.4), (0.18, 0.61), (0.16, 0.63), (0.10, 0.70), (0.045, 0.82), (0.0, 0.88)], -0.3)
        corsa(CO, pl, [(0.0, 2.02), (0.03, 2.04), (0.03, 2.08), (0.06, 2.10), (0.10, 2.17), (0.12, 2.18), (0.12, 2.25), (0.0, ZS)], -0.3)
        box(ZO, *tra(s, 1.66, 2.60), -0.4, ZS - 0.01, -0.3, 0.70)
        # secondo gradino, che sporge sotto le lesene
        p = [(1.70, -0.2), (1.70, 0.70), (2.54, 0.70), (2.54, 0.14), (2.92, 0.14), (2.92, 0.06), (S1[0] - 0.08, 0.06), (S1[0] - 0.08, 0.16), (L1[0] - 0.07, 0.16), (L1[0] - 0.07, 0.26), (L1[1] + 0.07, 0.26), (L1[1] + 0.07, 0.16),
             (S1[1] + 0.08, 0.16), (S1[1] + 0.08, 0.06), (S2[0] - 0.08, 0.06), (S2[0] - 0.08, 0.16), (L2[0] - 0.07, 0.16), (L2[0] - 0.07, 0.26), (L2[1] + 0.07, 0.26), (L2[1] + 0.07, 0.16), (S2[1] + 0.06, 0.16), (S2[1] + 0.06, -0.5)]
        corsa(ZO, lato(p, s), [(0.0, ZS - 0.03), (0.0, ZD - 0.03), (-0.02, ZD)], -0.24)
        box(ZO, *tra(s, 1.75, 2.50), ZS - 0.05, ZD - 0.01, -0.2, 0.66)
        for a, b in ((2.85, S1[0]), (S1[1], S2[0])):       # fascia bassa sotto le nicchie
            box(MU, *tra(s, a, b), ZD - 0.05, 3.02, -0.1, 0.030)


def base(pl, d2=-0.3):
    """base attica che segue la lesena e le due strisce."""
    h = ZF - ZD
    corsa(CO, pl, [(0.065, ZD - 0.01), (0.065, ZD + 0.26 * h), (0.085, ZD + 0.32 * h), (0.085, ZD + 0.50 * h), (0.045, ZD + 0.57 * h), (0.035, ZD + 0.67 * h), (0.055, ZD + 0.73 * h), (0.055, ZD + 0.86 * h), (0.0, ZF + 0.03)], d2)


def ordine_basso(D):
    for s in LAT:
        for (a, b), (e, g), chiusa in ((L1, S1, -0.05), (L2, S2, -0.45)):
            base(lato([(e, -0.05), (e, DS), (a, DS), (a, DL), (b, DL), (b, DS), (g, DS), (g, chiusa)], s), -0.12)
            lca.lesena(*tra(s, a, b), DL, ZF, ZK, 3.55, 7 if b - a < 0.95 else 8)
            for x0, x1 in ((e, a), (b, g)):
                lca.lesena(*tra(s, x0, x1), DS, ZF, ZK, 3.55, 3)
        base(lato([(2.42, DS), (2.85, DS), (2.85, -0.05)], s), -0.12)
        lca.lesena(*tra(s, 2.40, 2.85), DS, ZF, ZK, 3.55, 4)
        box(LE, *tra(s, 1.46, 1.90), 4.9, ZK, -0.1, DS)
        colonna(D, s)
        # il listello che corre sotto i capitelli
        pl = lato([(0.0, 0.0), (1.46, 0.0), (1.46, DS), (1.95, DS)], s)
        pr = [(0.0, ZK - 0.03), (0.03, ZK - 0.02), (0.045, ZK + 0.02), (0.045, ZK + 0.04), (0.0, ZK + 0.06)]
        corsa(CO, pl, pr, -0.05)
        corsa(CO, lato([(2.40, DS), (2.85, DS), (2.85, 0.0), (S1[0], 0.0), (S1[0], DS), (L1[0], DS), (L1[0], DL), (L1[1], DL), (L1[1], DS), (S1[1], DS), (S1[1], 0.0), (S2[0], 0.0), (S2[0], DS), (L2[0], DS), (L2[0], DL),
                         (L2[1], DL), (L2[1], DS), (S2[1], DS), (S2[1], -0.45)], s), pr, -0.05)


def colonna(D, s):
    x, (r0, r1), h = s * XB, RB, ZF - ZD
    box(CO, x - r0 - 0.08, x + r0 + 0.08, ZD - 0.01, ZD + 0.24 * h, -0.1, DB + r0 + 0.08)
    lathe(CO, x, DB, 0.0, [(ZD + 0.22 * h, r0 + 0.05), (ZD + 0.30 * h, r0 + 0.085), (ZD + 0.48 * h, r0 + 0.085), (ZD + 0.55 * h, r0 + 0.045), (ZD + 0.67 * h, r0 + 0.035), (ZD + 0.74 * h, r0 + 0.06), (ZD + 0.86 * h, r0 + 0.06),
                           (ZD + 0.92 * h, r0 + 0.02), (ZF + 0.05, r0 - 0.01)], seg=24)
    lsi.fusto(LI, SO, x, DB, ZF - 0.01, ZK - 0.09, r0, r1, 4.40, 22)
    lontano_tornito(LS, x, DB, [(ZF, r0), (ZK, r1)], 12)
    lontano_tornito(LE, x, DB, [(ZD, r0 + 0.09), (ZF - 0.03, r0 + 0.05), (ZF + 0.02, r0 - 0.05)], 12)


# ---- trabeazione -------------------------------------------------------------------------------------------------------------------
ARCH = [(0.0, 0.0), (0.03, 0.005), (0.04, 0.025), (0.03, 0.05), (0.005, 0.055), (0.005, 0.10), (0.02, 0.105), (0.045, 0.16), (0.045, 0.175), (0.015, 0.18), (0.015, 0.27), (0.03, 0.275), (0.065, 0.36), (0.075, 0.37), (0.075, 0.40), (0.0, 0.42)]
CORN = [(0.0, -0.02), (0.03, -0.01), (0.055, 0.02), (0.06, 0.045), (0.06, 0.055), (0.06, 0.165), (0.145, 0.17), (0.16, 0.19), (0.235, 0.265), (0.245, 0.285), (0.55, 0.285), (0.55, 0.205), (0.575, 0.20), (0.585, 0.32), (0.0, 0.33)]
CIMA = [(0.57, 0.31), (0.595, 0.32), (0.605, 0.345), (0.635, 0.385), (0.675, 0.435), (0.685, 0.445), (0.685, 0.475), (0.0, 0.50)]


def trabeazione():
    pl = due(ORD)
    corsa(CO, pl, [(o, ZC + h) for o, h in ARCH], -0.25)
    corsa(GN, pl, [(-0.002, ZR - 0.02), (-0.002, ZG)], -0.25)
    corsa(CO, pl, [(o, ZG + h) for o, h in CORN], -0.3)
    corsa(SP, pl, [(o, ZG + h) for o, h in CIMA], -0.35)
    fila(pl, 0.022, 0.075, lca.fogliolina(CF, ZC + 0.108, ZC + 0.150, 0.0, 0.028, 0.9, 0.01), 0.12)
    fila(pl, 0.018, 0.048, lca.perla(CF, ZC + 0.200, 0.018), 0.12)
    fila(pl, 0.032, 0.085, lca.fogliolina(CF, ZC + 0.285, ZC + 0.355, 0.0, 0.036, 0.9, 0.012), 0.12)
    lsi.dentelli(CF, pl, ZG + 0.06, ZG + 0.165, 0.06, 0.145, 0.125, 0.10)
    ovoli(pl, 0.17, ZG + 0.18, ZG + 0.275, 0.10, 0.055)
    fila(pl, 0.618, 0.150, lambda x, p: scaglia(SP, x, ZG + 0.396, 0, 1, p * 0.90, 0.125, 0.0, 0.052), 0.10)
    for s in LAT:
        box(CO, *tra(s, 1.78, 2.42), ZC, ZT - 0.02, -0.1, 0.66)


def lettere(D):
    """l'iscrizione: una lettera per volta dov'è nella foto (x lungo la facciata), retta da un putto."""
    testo = ((-7.33, "P"), (-6.99, "A"), (-6.70, "R"), (-6.26, "A"), (-5.84, "C"), (-5.55, "O"), (-5.14, "N"), (-4.78, "S"), (-4.42, "T"), (-4.08, "A"), (-3.74, "N"), (-3.40, "T"), (-3.08, "I"), (-2.64, "N"),
             (-2.27, "O"), (-1.92, "P"), (-1.14, "O"), (-0.86, "L"), (-0.62, "I"), (-0.36, "T"), (-0.06, "A"), (0.24, "N"), (0.52, "A"), (0.80, "B"), (1.03, "I"), (1.24, "N"), (1.58, "T"),
             (1.93, "O"), (2.27, "D"), (2.66, "N"), (3.15, "V"), (3.52, "M"), (3.90, "T"), (4.42, "R"), (4.80, "E"), (5.20, "E"), (5.60, "D"), (5.92, "I"), (6.15, "F"), (6.40, "I"), (6.62, "C"), (6.84, "A"), (7.06, "T"),
             (7.31, "V"), (7.66, "M"), (7.86, "1"), (8.03, "6"), (8.24, "6"), (8.44, "3"))
    pl = due(ORD)

    def dove(x):
        return next(d0 for (a, d0), (b, d1) in zip(pl, pl[1:]) if a - 1e-6 <= x <= b + 1e-6 and abs(d0 - d1) < 1e-6)
    for i, (x, t) in enumerate(testo):
        d = dove(x)
        lettera(t, x, ZR + 0.235, 0.385, d + 0.045)
    for i, x in enumerate((-7.20, -6.85, -6.42, -5.98, -5.30, -4.95, -4.45, -3.92, -3.25, -2.72, -2.10, -0.98, -0.50, 0.12, 0.66, 1.38, 2.10, 2.72, 3.34, 4.05, 4.60, 5.05, 5.42, 6.02, 6.98, 7.42, 7.78, 8.32)):
        posa(SF, D["putto_a" if i % 2 else "putto_b"], x, ZR + 0.005, dove(x) - 0.01, 1.0, 1 if i % 4 < 2 else -1)


def lettera(t, x, z, alto, d):
    """capitale a rilievo: faccia davanti e spessore di 2 cm."""
    preso, P, add = [], kit.P, kit.add
    kit.P, kit.add = (lambda a, b, c: (a, b, c)), (lambda m, v, f: preso.append((v, f)))
    kit.inscription(t, -9, 9, 0.0, alto, 0.0, CF, 1)
    kit.P, kit.add = P, add
    (v, f), = preso
    lar = max(p[0] for p in v) - min(p[0] for p in v)
    k = min(1.0, 0.235 / lar)                              # strette, come nella foto
    lati = {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1]):
            lati[(a, b)] = 1
    bordo = [(a, b) for a, b in lati if (b, a) not in lati]
    n = len(v)
    kit.add(CF, [kit.P(x + a * k, z + b, d + 0.02) for a, b, _ in v] + [kit.P(x + a * k, z + b, d - 0.05) for a, b, _ in v], f + [[b, a, n + a, n + b] for a, b in bordo] + [[n + i for i in q[::-1]] for q in f])


# ---- ordine alto, interrotto -------------------------------------------------------------------------------------------------------
UW, UD = 5.72, -0.10                                       # mezza larghezza e filo del muro di sopra


def rotto(mat, a, b, z0, z1, d0, d1, seme, passo=0.09, salto=0.05):
    """cima spezzata: blocchetti di altezze diverse in fila."""
    rng = np.random.default_rng(seme)
    n = max(1, round((b - a) / passo))
    for i in range(n):
        box(mat, a + (b - a) * i / n, a + (b - a) * (i + 1) / n, z0, z1 + rng.uniform(-salto, salto), d0, d1)


def ordine_alto(D):
    z0 = ZT - 0.12
    vani = [(rett(*tra(s, 2.94, 3.92), 12.93, 14.79), None) for s in LAT]
    fin = [(-0.79, 12.78), (0.79, 12.78), (0.79, 15.12)] + [(0.79 * math.cos(t), 15.12 + 0.44 * math.sin(t)) for t in (math.pi * k / 12 for k in range(1, 12))] + [(-0.79, 15.12)]
    solido(MU, [(-UW, z0), (UW, z0), (UW, 14.45), (5.05, 14.45), (5.05, 14.92), (2.66, 14.92), (2.66, 15.14), (1.36, 15.14), (1.05, 15.66), (0.55, 15.86), (-0.55, 15.86), (-1.05, 15.66), (-1.36, 15.14), (-2.66, 15.14), (-2.66, 14.92),
                (-5.05, 14.92), (-5.05, 14.45), (-UW, 14.45)], [(fin, None)] + vani, DN - 0.02, UD)
    for s in LAT:
        # vano cieco: fondo e fianchi
        x0, x1 = tra(s, 2.94, 3.92)
        aperto(NI, [(x0, 12.92), (x0, 14.79), (x1, 14.79), (x1, 12.92)], [(x0 - 0.06, 12.92), (x0 - 0.06, 14.85), (x1 + 0.06, 14.85), (x1 + 0.06, 12.92)], [(0, UD - 0.02), (1, UD - 0.03), (1, -1.0), (0, -1.0)])
        box(NI, x0 - 0.05, x1 + 0.05, 12.85, 14.85, -1.05, -0.95)
        box(NI, x0 - 0.05, x1 + 0.05, 12.85, 12.935, -1.0, UD - 0.02)
        # lesena scanalata e strisce ai lati, con la fascia di capitello a metà altezza
        for a, b, d, n, zt in ((4.47, 5.10, -0.015, 8, 14.98), (4.20, 4.47, -0.06, 3, 14.72), (5.10, 5.40, -0.06, 3, 14.50)):
            u, v = tra(s, a, b)
            lca.lesena(u, v, d, z0, zt - 0.05, z0 + 0.01, n)
            rotto(SP, u + 0.01, v - 0.01, zt - 0.10, zt + 0.02, -0.30, d - 0.01, int(a * 100))
        for a, b in ((1.36, 1.72), (2.30, 2.66)):
            u, v = tra(s, a, b)
            lca.lesena(u, v, -0.05, z0, 15.05, z0 + 0.01, 3)
            rotto(SP, u + 0.01, v - 0.01, 15.0, 15.15, -0.30, -0.055, int(a * 100))
        rotto(MU, *tra(s, 5.44, 5.68), z0, 14.32, -0.35, -0.04, 7 + s, 0.08, 0.10)
        # dado e colonna interrotta
        x = s * XA
        r0, r1 = RA
        lsi.fusto(LI, SO, x, DA, z0, 14.98, r0, r1, z0 + 0.01, 20)
        lathe(SP, x, DA, 0.0, [(14.80, r1 - 0.03), (15.02, r1 - 0.03), (15.05, 0.02)], seg=16)
        for k in range(16):
            a = 2 * math.pi * k / 16
            box(SP, x + (r1 - 0.05) * math.cos(a) - 0.045, x + (r1 - 0.05) * math.cos(a) + 0.045, 14.9, 15.05 + 0.04 * math.sin(3.1 * k), DA + (r1 - 0.05) * math.sin(a) - 0.045, DA + (r1 - 0.05) * math.sin(a) + 0.045)
        lontano_tornito(LS, x, DA, [(z0, r0), (15.05, r1)], 10)
        lontano_tornito(SP, x, DA, [(15.03, r1), (15.07, 0.01)], 10)
    finestrone(D)


def finestrone(D):
    d = -0.31
    box(VE, -0.85, 0.85, 12.7, 15.62, d - 0.04, d)
    for x in (-0.27, 0.27):
        box(LG, x - 0.014, x + 0.014, 12.78, 15.5, d - 0.02, d + 0.025)
    for z in (13.55, 14.72):
        box(LG, -0.79, 0.79, z - 0.014, z + 0.014, d - 0.02, d + 0.025)


# ---- corpo della chiesa ------------------------------------------------------------------------------------------------------------
NAV, HN = 4.9, 17.60                                       # mezza larghezza e gronda della navata


def corpi():
    # navata: davanti il muro grigio, liscio; tetto a padiglione davanti e addossato al transetto dietro
    box(GG, -NAV, NAV, 14.87, HN, -1.15, DN)
    lastra(LA, [(-NAV, -1.10), (NAV, -1.10), (NAV, -27.2), (-NAV, -27.2)], 9.5, HN)
    for s in LAT:                                          # i fianchi del muro davanti, dietro l'ordine alto
        box(LA, *tra(s, NAV - 0.4, NAV), 9.5, 14.90, -1.15, DN)
    corsa(GG, [(NAV, -27.0), (NAV, DN), (-NAV, DN), (-NAV, -27.0)][::-1], [(0.0, HN - 0.16), (0.03, HN - 0.14), (0.08, HN - 0.07), (0.08, HN), (0.0, HN + 0.02)], -0.2)
    a, b, z, zc = NAV + 0.20, DN + 0.10, HN + 0.01, HN + 1.45
    v = [kit.P(-a, z, b), kit.P(a, z, b), kit.P(a, z, -27.3), kit.P(-a, z, -27.3), kit.P(0, zc, b - 5.1), kit.P(0, zc, -27.3)]
    kit.add(TE, v, [[0, 1, 4], [1, 2, 5, 4], [3, 0, 4, 5], [2, 3, 5], [3, 2, 1, 0]])
    for p, q in (((-a, z, b), (0, zc, b - 5.1)), ((a, z, b), (0, zc, b - 5.1)), ((0, zc, b - 5.1), (0, zc, -27.3))):
        tube(TE, p, q, 0.10, seg=6)
    for s in LAT:                                          # fianchi alti: cinque finestre fra le lesene; sotto, la terrazza delle navatelle
        p, q = ((NAV, DN), (NAV, -27.0)) if s > 0 else ((-NAV, -27.0), (-NAV, DN))
        h, prima = scultura.su_faccia(p, q)
        for k in range(6):
            x = -h + 0.4 + (2 * h - 0.8) * k / 5
            box(LA, x - 0.32, x + 0.32, 9.9, HN - 0.16, -0.1, 0.28)
        for k in range(5):
            x = -h + 0.4 + (2 * h - 0.8) * (k + 0.5) / 5
            solido(VT, rett(x - 0.62, x + 0.62, 12.6, 15.4), [], -0.05, 0.012)
            anello(CO, rett(x - 0.62, x + 0.62, 12.6, 15.4), rett(x - 0.80, x + 0.80, 12.42, 15.58), [(0, -0.02), (0, 0.10), (1, 0.09), (1, -0.02)])
            box(LG, x - 0.025, x + 0.025, 12.6, 15.4, 0.0, 0.035)
            box(LG, x - 0.62, x + 0.62, 13.98, 14.02, 0.0, 0.035)
        kit.frame[:] = prima
        x0, x1 = tra(s, NAV - 0.1, 9.0)
        lastra(LA, [(x0, -0.78), (x1, -0.78), (x1, -27.2), (x0, -27.2)], -0.4, 10.0)
        lastra(TT, [(x0 + 0.02, -0.79), (x1 - 0.02, -0.79), (x1 - 0.02, -27.19), (x0 + 0.02, -27.19)], 9.95, 10.04)
        u = s * 9.0
        corsa(LA, [(u, -0.6), (u, -27.2)] if s > 0 else [(u, -27.2), (u, -0.6)], [(0.0, 9.9), (0.0, 10.42), (-0.02, 10.45)], -0.25)
    # transetto e coro a terrazza (nella foto aerea non ci sono tegole)
    t = [(-8.4, -27.1), (10.4, -27.1), (10.4, -36.0), (-8.4, -36.0)]
    lastra(LA, t, -0.4, HN)
    lastra(TT, scultura.scosta(t + t[:1], -0.3)[:4], HN - 0.05, HN + 0.06)
    corsa(LA, [t[3], t[0], t[1], t[2]], [(0.0, HN - 0.10), (0.05, HN - 0.06), (0.10, HN + 0.04), (0.10, HN + 0.10), (0.0, HN + 0.12), (0.0, HN + 0.42), (-0.25, HN + 0.42)], -0.25)
    corsa(LA, [t[2], t[3]], [(0.0, HN - 0.10), (0.05, HN - 0.06), (0.10, HN + 0.04), (0.10, HN + 0.10), (0.0, HN + 0.12), (0.0, HN + 0.42), (-0.25, HN + 0.42)], -0.25)
    for p, q in (((10.4, -27.1), (10.4, -36.0)), ((-8.4, -36.0), (-8.4, -27.1))):
        h, prima = scultura.su_faccia(p, q)
        solido(VT, rett(-0.75, 0.75, 12.3, 15.0), [], -0.05, 0.012)
        anello(CO, rett(-0.75, 0.75, 12.3, 15.0), rett(-0.93, 0.93, 12.12, 15.18), [(0, -0.02), (0, 0.10), (1, 0.09), (1, -0.02)])
        kit.frame[:] = prima
    lastra(LA, [(-4.2, -35.9), (6.8, -35.9), (6.8, -45.2), (-4.2, -45.2)], -0.4, 15.6)
    lastra(TT, [(-3.9, -36.05), (6.5, -36.05), (6.5, -44.9), (-3.9, -44.9)], 15.55, 15.66)
    corsa(LA, [(6.8, -36.05), (6.8, -45.2), (-4.2, -45.2), (-4.2, -36.05)], [(0.0, 15.5), (0.05, 15.54), (0.10, 15.64), (0.10, 15.70), (0.0, 15.72), (0.0, 16.00), (-0.25, 16.00)], -0.25)
    h, prima = scultura.su_faccia((6.8, -45.2), (-4.2, -45.2))
    solido(VT, rett(-0.7, 0.7, 11.0, 13.2), [], -0.05, 0.012)
    anello(CO, rett(-0.7, 0.7, 11.0, 13.2), rett(-0.87, 0.87, 10.83, 13.37), [(0, -0.02), (0, 0.10), (1, 0.09), (1, -0.02)])
    kit.frame[:] = prima


# ---- scalini, collisioni -----------------------------------------------------------------------------------------------------------
GRA = (([(-3.55, 0.0), (-3.55, 0.35), (-2.15, 1.84), (2.15, 1.84), (3.55, 0.35), (3.55, 0.0)], -0.3, 0.19), ([(-2.95, 0.0), (-2.95, 0.35), (-2.0, 1.32), (2.0, 1.32), (2.95, 0.35), (2.95, 0.0)], 0.0, 0.40))


def scalini():
    for pl, z0, z1 in GRA:
        lastra(GR, pl, z0, z1 - 0.055)
        corsa(GB, pl, [(0.0, z1 - 0.065), (0.02, z1 - 0.055), (0.03, z1 - 0.035), (0.025, z1 - 0.005), (0.0, z1)], -0.35)
        lastra(GR, scultura.scosta(pl, -0.30), z1 - 0.10, z1 - 0.003)
    box(GR, -1.16, 1.16, 0.0, SOGLIA, -0.78, 0.22)


def masse():
    def f():
        for pl, z0, z1 in GRA:
            lastra(GR, pl, z0, z1)
        for s in LAT:                                      # muro in due metà più l'architrave: in mezzo c'è la porta chiusa
            box(MU, *tra(s, 1.165, 9.0), -0.4, 10.6, -0.8, 0.03)
            box(ZO, *tra(s, 1.62, 2.64), -0.4, 10.6, -0.1, 0.74)
            box(ZO, *tra(s, 2.6, 9.10), -0.4, 2.3, -0.1, 0.24)
            box(LE, *tra(s, S1[0], S1[1]), 2.2, 9.8, -0.1, 0.17)
            box(LE, *tra(s, S2[0], S2[1]), 2.2, 9.8, -0.1, 0.17)
            box(LA, *tra(s, 4.8, 9.0), -0.4, 10.4, -27.2, -0.7)
            box(CO, *tra(s, 1.10, 1.66), 0.2, 6.0, -0.1, 0.27)
            box(MU, *tra(s, 5.7, 8.4), 10.5, 11.6, -0.8, 0.15)
            box(MU, *tra(s, 7.2, 8.3), 11.4, 12.7, -0.8, 0.15)
        box(MU, -1.2, 1.2, 4.93, 10.6, -0.8, 0.03)
        box(PO, -1.2, 1.2, 0.0, 5.0, -0.8, -0.2)
        box(GR, -1.2, 1.2, 0.0, SOGLIA, -0.7, 0.25)
        box(CO, -9.5, 9.5, 10.35, 10.66, -0.3, 0.75)
        prisma(CO, [(-1.9, 5.6), (1.9, 5.6), (1.2, 6.8), (0.0, 7.2), (-1.2, 6.8)], -0.1, 0.60)
        box(MU, -UW, UW, 10.5, 15.0, -0.9, 0.0)
        a = NAV
        v = [kit.P(x, z, d) for z in (10.3, HN) for x, d in ((-a, DN), (a, DN), (a, -27.2), (-a, -27.2))] + [kit.P(0, HN + 1.45, -5.4), kit.P(0, HN + 1.45, -27.2)]
        kit.add(LA, v, [[3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 8], [5, 6, 9, 8], [6, 7, 9], [7, 4, 8, 9]])
        lastra(LA, [(-8.4, -27.1), (10.4, -27.1), (10.4, -36.0), (-8.4, -36.0)], -0.4, HN + 0.3)
        v = [kit.P(x, z, d) for d in (-35.9, -45.2) for x, z in ((-4.2, -0.4), (6.8, -0.4), (6.8, 15.6), (1.3, 17.0), (-4.2, 15.6))]
        kit.add(LA, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)])
    solo_urto(f)


# ---- sculture ----------------------------------------------------------------------------------------------------------------------
def tubo(pt, r0, r1=None, passo=0.02):
    """tubo morbido per i punti dati (x, z, d), in metri."""
    return statue.filo(statue.curva(pt, passo), r0, r1, 8)


def spira(x, z, d, r, s, g0, g1=None, giri=1.2, a0=0.0, esce=0.02):
    """ricciolo a chiocciola fatto di un tubo: parte da fuori (angolo a0) e si chiude al centro, che sporge un poco."""
    n = int(giri * 14)
    return statue.filo([(x + s * r * (1 - 0.80 * i / n) * math.cos(a0 + 2 * math.pi * giri * i / n), z + r * (1 - 0.80 * i / n) * math.sin(a0 + 2 * math.pi * giri * i / n), d + esce * i / n) for i in range(n + 1)], g0, g1, 7)


def incidi(pezzo, righe, passo=0.02):
    """pieghe e venature scolpite nella pelle (statue.Ricalco.scolpisci_pieghe, ma viste di fronte e in metri): righe = [(punti (x, z), larga, alta)];
    alta > 0 = cresta con un solco per lato, < 0 = incisione. Vuole una pelle fitta, da alleggerire dopo."""
    v, f = np.array(pezzo[0], float), pezzo[1]
    n = np.zeros_like(v)
    for q in f:
        n[q] += np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    if np.median(n[np.argsort(-v[:, 2])[:200], 2]) < 0:
        n = -n
    alza = np.zeros(len(v))
    for pt, largo, alto in righe:
        linea = np.array([q[:2] for q in statue.curva([(*q, 0.0) for q in pt], passo)])
        uv = v[:, :2]
        vivo = np.nonzero((n[:, 2] > 0.05) & (uv > linea.min(0) - 3 * largo).all(1) & (uv < linea.max(0) + 3 * largo).all(1))[0]
        a, ab = linea[:-1], np.diff(linea, axis=0)
        q = uv[vivo][:, None, :] - a[None]
        k = np.clip((q * ab).sum(2) / np.maximum((ab ** 2).sum(1), 1e-9), 0, 1)
        e = np.hypot(*np.moveaxis(q - k[..., None] * ab, 2, 0))
        j = e.argmin(1)
        t, r = (j + k[np.arange(len(j)), j]) / len(ab), e.min(1) / largo
        capo = np.clip(np.minimum(t, 1 - t) * 5 + 0.25, 0, 1)
        alza[vivo] += alto * capo * (1.35 * np.exp(-(r * 1.5) ** 2) - 0.45 * np.exp(-(r / 1.3) ** 2)) * np.clip(n[vivo, 2] * 2.5, 0, 1)
    return [tuple(q) for q in v + n * alza[:, None]], f


def frutti(punti, r, seme=3):
    """palline di frutta: punti (x, z, d)."""
    rng = np.random.default_rng(seme)
    return [("u", p, tuple(r * k for k in rng.uniform(0.85, 1.15, 3))) for p in punti]


def putto(x, z, d, k, testa, braccia, gambe, s=1, faccia=1.0, g=1.18):
    """putto di altezza 1 per k: (x, z, d) = il bacino; testa, mani, gomiti, ginocchia e piedi sono punti attorno al bacino (x, z, d)."""
    P = lambda q: (x + s * k * q[0], z + k * q[1], d + k * q[2])
    tx, tz = testa[0], testa[1]
    q = [("u", P((0, 0.02, 0.0)), (0.125 * k, 0.105 * k, 0.105 * k)), ("u", P((tx * 0.42, tz * 0.42, testa[2] * 0.4)), (0.115 * k * g, 0.165 * k, 0.098 * k * g), s * math.atan2(tx, tz)), ("c", P((tx * 0.66, tz * 0.66, testa[2] * 0.6)), P((tx * 0.85, tz * 0.85, testa[2] * 0.8)), 0.052 * k, 0.045 * k)]
    q += viso(*P(testa), 0.098 * k * faccia)
    (hx, hz, hd), r = P(testa), 0.098 * k * faccia          # riccioli attorno alla testa
    q += [("u", (hx + r * 0.92 * math.cos(t), hz + r * (0.30 + 0.82 * math.sin(t)), hd - r * 0.10), (r * 0.40, r * 0.36, r * 0.46)) for t in (math.pi * n / 6 for n in range(-1, 8))]
    for l, (go, ma) in zip((-1, 1), braccia):
        sp = (tx * 0.62 + l * 0.115, tz * 0.62, testa[2] * 0.5)
        q += [("c", P(sp), P(go), 0.050 * k * g, 0.042 * k * g), ("c", P(go), P(ma), 0.041 * k * g, 0.028 * k * g), ("u", P(ma), (0.034 * k, 0.034 * k, 0.034 * k))]
    for l, (gi, pi) in zip((-1, 1), gambe):
        q += [("c", P((l * 0.055, -0.02, 0.01)), P(gi), 0.082 * k * g, 0.060 * k * g), ("c", P(gi), P(pi), 0.057 * k * g, 0.032 * k * g), ("u", P((pi[0], pi[1] - 0.02, pi[2] + 0.03)), (0.036 * k, 0.026 * k, 0.055 * k))]
    return q


def madonna():
    """la Madonna sopra il portale, ricalcata sulla foto raddrizzata a 420 pixel al metro: manto pieno a sinistra, piatto nella mano col Bambino in piedi sopra."""
    F = lgr.Figura(130, 692)
    q = F.corpo([(692, 6, 218, 0.17, 0.15), (650, 16, 222, 0.17, 0.15), (600, 28, 232, 0.175, 0.15), (550, 36, 246, 0.18, 0.15), (505, 40, 262, 0.185, 0.16), (470, 24, 268, 0.20, 0.17), (430, 8, 272, 0.205, 0.17), (380, 8, 270, 0.20, 0.17), (330, 18, 250, 0.185, 0.16),
                 (280, 34, 238, 0.17, 0.15), (240, 58, 232, 0.16, 0.14), (205, 86, 226, 0.145, 0.13), (178, 118, 214, 0.115, 0.11), (160, 146, 206, 0.085, 0.09)])
    q += [("b", F.p(125, 690, 0.0), (0.26, 0.018, 0.17))]
    # manto: la grande conca a sinistra, coi giri che si raccolgono sulle ginocchia
    q += F.piega([(118, 178), (70, 232), (38, 300), (20, 372), (24, 430), (48, 478), (96, 492)], 0.030, 0.024, 0.012) + F.piega([(130, 176), (92, 228), (62, 300), (44, 372), (56, 422), (104, 440), (160, 428), (220, 398), (275, 372)], 0.022, 0.018, 0.020)
    q += F.piega([(96, 262), (92, 320), (84, 372), (104, 410), (150, 408), (205, 378), (262, 358)], 0.018, 0.022, 0.030) + F.piega([(60, 466), (110, 462), (160, 440), (215, 408), (258, 388)], 0.022, 0.014, 0.016)
    q += F.piega([(120, 330), (136, 352), (150, 366), (190, 362)], 0.014, 0.012, 0.030)
    # veste: canne dritte a sinistra, ginocchio in fuori a destra
    for x0, x1, r in ((62, 30, 0.017), (80, 52, 0.021), (98, 82, 0.016), (114, 106, 0.020), (131, 128, 0.015), (150, 150, 0.018)):
        q += F.piega([(x0, 486), ((x0 + x1) / 2 + 2, 580), (x1, 676)], r * 0.75, r)
    q += F.tubo([(205, 440, 0.17), (222, 500, 0.21), (206, 580, 0.18), (186, 655, 0.17)], 0.068, 0.052) + F.piega([(178, 500), (172, 570), (166, 660)], 0.014, 0.018, 0.010)
    q += F.tubo([(262, 396, 0.10), (276, 450, 0.09), (284, 520, 0.08), (268, 562, 0.08)], 0.026, 0.020) + F.tubo([(250, 400, 0.13), (258, 470, 0.13), (246, 560, 0.12), (228, 640, 0.12)], 0.022, 0.018)
    q += F.piega([(20, 688), (70, 676), (120, 672), (170, 664), (222, 640)], 0.018, 0.013) + [("u", F.p(164, 684, 0.18), (0.040, 0.024, 0.055)), ("u", F.p(208, 676, 0.17), (0.038, 0.022, 0.050))]
    # busto e braccia: manica larga a sinistra, l'altro avambraccio in fuori col piatto
    q += F.piega([(170, 215), (188, 235), (214, 240)], 0.012, 0.010, 0.006) + F.piega([(176, 262), (200, 274), (238, 268)], 0.012, 0.010, 0.006)
    q += F.tubo([(150, 198, 0.02), (128, 250, 0.10), (112, 300, 0.12)], 0.070, 0.072) + F.piega([(106, 210), (92, 262), (96, 304), (130, 318)], 0.015, 0.017, 0.055) + F.tubo([(112, 312, 0.12), (150, 338, 0.18), (188, 344, 0.20)], 0.044, 0.030)
    q += F.tubo([(214, 206, 0.02), (232, 262, 0.10), (262, 312, 0.17)], 0.062, 0.056) + F.tubo([(262, 312, 0.17), (292, 338, 0.21), (318, 352, 0.23)], 0.042, 0.026)
    for t in range(6):                                     # maniche a pieghette
        q += F.tubo([(204 + 10 * t, 238 + 17 * t, 0.12 + 0.012 * t), (222 + 10 * t, 236 + 15 * t, 0.165 + 0.012 * t), (242 + 9 * t, 230 + 14 * t, 0.12 + 0.012 * t)], 0.010, 0.007)
    q += [("c", F.p(320, 350, 0.23), F.p(336 + 4 * k, 358 - 7 * k, 0.24 - 0.012 * k), 0.013, 0.009) for k in range(4)]
    q += [("u", F.p(338, 342, 0.17), (0.130, 0.046, 0.115)), ("t", F.p(338, 334, 0.17), F.p(338, 322, 0.17), 0.128, 0.140), ("c", F.p(292, 384, 0.12), F.p(330, 366, 0.15), 0.045, 0.060)]
    q += [("c", F.p(182, 168, 0.0), F.p(202, 130, 0.02), 0.062, 0.054)]
    # velo
    q += F.tubo([(206, 62, 0.0), (172, 92, -0.02), (150, 140, -0.01), (128, 184, 0.0)], 0.062, 0.050) + F.tubo([(226, 58, 0.045), (188, 74, 0.050), (166, 112, 0.045), (160, 158, 0.040)], 0.024, 0.026) + F.tubo([(236, 60, 0.02), (246, 92, 0.01), (244, 132, 0.02), (226, 168, 0.03)], 0.022, 0.024)
    q += [("u", F.p(200, 96, -0.035), (0.098, 0.110, 0.095))]
    return scolpisci("lan_madonna", q, 0.0092, 6400, 1)


def bambino():
    """il Bambino ritto sul piatto, un braccio al collo della madre; origine come la Madonna."""
    F = lgr.Figura(130, 692)
    p = F.p
    q = [("u", p(320, 186, 0.17), (0.078, 0.085, 0.062)), ("u", p(316, 222, 0.17), (0.080, 0.062, 0.066))] + viso(*p(368, 116, 0.20), 0.068)
    q += [("c", p(338, 158, 0.17), p(352, 138, 0.18), 0.034, 0.032)] + F.tubo([(376, 88, 0.20), (340, 98, 0.18), (308, 122, 0.15), (286, 156, 0.13)], 0.032, 0.022) + F.tubo([(388, 92, 0.21), (398, 112, 0.20), (392, 130, 0.21)], 0.018, 0.013) + F.tubo([(362, 84, 0.22), (330, 116, 0.18), (300, 158, 0.15)], 0.026, 0.016)
    q += F.tubo([(300, 174, 0.17), (272, 190, 0.19), (240, 186, 0.17)], 0.033, 0.019) + F.tubo([(346, 172, 0.17), (386, 178, 0.19), (398, 190, 0.20)], 0.035, 0.032) + F.tubo([(398, 192, 0.20), (384, 216, 0.24), (364, 226, 0.25)], 0.030, 0.020)
    q += F.tubo([(300, 230, 0.17), (300, 268, 0.20), (302, 306, 0.17)], 0.050, 0.026) + F.tubo([(334, 230, 0.17), (336, 268, 0.20), (330, 306, 0.17)], 0.050, 0.026) + [("u", p(x, 309, 0.19), (0.024, 0.014, 0.040)) for x in (304, 332)]
    return scolpisci("lan_bambino", q, 0.0078, 1700, 1)


def seduta(nome, F, q, righe, tris=6400):
    """fonde i pezzi in una pelle fitta, ci scolpisce le pieghe (letti in pixel) e la alleggerisce."""
    pelle = scolpisci(nome, q, 0.0092, 10 ** 6, 2)
    m = lambda pt: [((x - F.cx) / 420, (F.base - y) / 420) for x, y in pt]
    return statue.alleggerisci(incidi(pelle, [(m(pt), w / 420, h) for pt, w, h in righe]), tris)


def seduta_sinistra():
    """donna seduta sull'arco, a sinistra: capelli lunghi, spalla nuda, un braccio alzato (la mano manca), gambe verso l'esterno."""
    F = lgr.Figura(300, 480)
    p = F.p
    q = F.corpo([(590, 165, 205, 0.11, 0.08), (560, 110, 262, 0.18, 0.12), (530, 66, 318, 0.225, 0.14), (500, 40, 372, 0.255, 0.15), (470, 20, 430, 0.270, 0.16), (440, 26, 428, 0.265, 0.16), (410, 60, 412, 0.240, 0.15), (385, 190, 396, 0.190, 0.14), (360, 214, 372, 0.150, 0.12),
                 (330, 222, 356, 0.140, 0.12), (300, 226, 352, 0.145, 0.12), (270, 222, 358, 0.155, 0.12), (245, 224, 364, 0.135, 0.11), (222, 250, 344, 0.095, 0.09)])
    q += [("u", p(262, 286, 0.10), (0.062, 0.058, 0.058)), ("u", p(326, 280, 0.10), (0.062, 0.058, 0.058)), ("c", p(286, 226, 0.02), p(292, 178, 0.04), 0.052, 0.048)]
    q += F.tubo([(352, 236, 0.01), (405, 250, 0.03), (446, 252, 0.05)], 0.070, 0.060) + F.tubo([(446, 252, 0.05), (456, 212, 0.06), (440, 172, 0.06)], 0.060, 0.058)
    q += F.tubo([(236, 244, 0.02), (222, 300, 0.07), (250, 342, 0.13)], 0.070, 0.064) + F.tubo([(250, 342, 0.13), (310, 350, 0.17), (368, 344, 0.14)], 0.054, 0.036)
    # panno in diagonale sul petto e il grosso lembo spezzato che si allarga a sinistra
    q += F.tubo([(224, 238, 0.07), (258, 302, 0.12), (312, 334, 0.14), (372, 342, 0.12)], 0.052, 0.032)
    q += F.tubo([(206, 262, -0.02), (130, 318, 0.0), (16, 380, 0.0)], 0.105, 0.100) + F.tubo([(210, 320, 0.02), (120, 350, 0.02), (14, 388, 0.02)], 0.110, 0.085) + F.tubo([(170, 222, -0.05), (120, 286, -0.04), (40, 345, -0.03)], 0.060, 0.060) + F.tubo([(150, 356, 0.03), (184, 352, 0.03)], 0.042, 0.034)
    # ginocchia, gambe, piedi
    q += F.tubo([(180, 440, 0.10), (62, 452, 0.13)], 0.120, 0.095) + F.tubo([(60, 456, 0.13), (74, 540, 0.10), (70, 622, 0.08)], 0.090, 0.050) + F.tubo([(70, 628, 0.09), (90, 646, 0.13), (100, 662, 0.16)], 0.044, 0.028)
    q += F.tubo([(230, 480, 0.13), (122, 512, 0.17)], 0.115, 0.092) + F.tubo([(118, 514, 0.17), (138, 560, 0.16), (152, 592, 0.15)], 0.084, 0.050) + F.tubo([(152, 594, 0.16), (178, 596, 0.20), (198, 594, 0.22)], 0.042, 0.026)
    # capelli: ciocche lunghe tirate all'indietro; a destra riccioli e il capo del velo
    q += [("u", p(282, 134, -0.02), (0.092, 0.098, 0.088)), ("u", p(232, 176, -0.01), (0.080, 0.115, 0.070), 0.80), ("u", p(204, 214, -0.01), (0.066, 0.090, 0.060), 0.70)]
    q += F.tubo([(304, 92, 0.03), (328, 134, 0.05), (324, 178, 0.05), (308, 208, 0.05)], 0.026, 0.030) + F.tubo([(362, 128, -0.04), (388, 116, -0.02), (396, 170, 0.0), (388, 222, 0.0)], 0.036, 0.026) + F.tubo([(362, 290, 0.02), (374, 350, 0.05), (404, 388, 0.06)], 0.026, 0.016)
    r = [([(140, 398), (200, 432), (246, 488), (300, 528)], 15, 0.026), ([(190, 398), (246, 436), (280, 482), (332, 502)], 16, 0.024), ([(104, 412), (160, 462), (200, 520), (258, 556)], 16, 0.026), ([(84, 440), (134, 496), (176, 552), (214, 582)], 13, 0.022),
         ([(270, 392), (320, 424), (342, 468), (334, 504)], 15, 0.022), ([(330, 380), (366, 412), (380, 452), (376, 486)], 14, 0.020), ([(372, 384), (404, 420), (416, 462)], 13, 0.020), ([(220, 408), (262, 440), (300, 452), (340, 446)], 12, 0.014),
         ([(64, 512), (104, 500), (152, 516)], 11, 0.018), ([(72, 526), (110, 512), (156, 530)], 10, 0.016), ([(228, 250), (262, 306), (316, 338), (368, 342)], 12, 0.018), ([(214, 262), (240, 322), (296, 354)], 11, 0.016), ([(250, 262), (288, 306), (340, 330)], 9, 0.012),
         ([(196, 262), (130, 312), (30, 366)], 15, 0.022), ([(200, 296), (130, 338), (24, 392)], 14, 0.022), ([(176, 236), (110, 290), (50, 326)], 12, 0.018), ([(196, 330), (130, 360), (40, 404)], 12, 0.018)]
    for a, b, c in (((298, 88), (240, 116), (180, 190)), ((288, 96), (228, 138), (178, 212)), ((274, 108), (226, 162), (182, 234)), ((262, 132), (226, 188), (194, 246)), ((304, 86), (250, 100), (196, 160)), ((254, 158), (234, 200), (212, 240))):
        r.append(([a, b, c], 6, 0.013))
    return seduta("lan_seduta_sx", F, q, r)


def seduta_destra():
    """donna seduta sull'arco, a destra: braccio sopra la testa, un oggetto a conchiglia nella mano, gambe verso l'esterno."""
    F = lgr.Figura(200, 440)
    p = F.p
    q = F.corpo([(580, 356, 404, 0.12, 0.09), (550, 316, 440, 0.19, 0.12), (520, 262, 462, 0.235, 0.14), (490, 200, 462, 0.260, 0.15), (460, 126, 466, 0.265, 0.16), (430, 78, 468, 0.260, 0.16), (400, 96, 450, 0.230, 0.15), (375, 108, 330, 0.175, 0.13), (350, 112, 324, 0.160, 0.12),
                 (315, 128, 336, 0.165, 0.12), (280, 150, 342, 0.150, 0.12), (250, 176, 328, 0.115, 0.10), (232, 214, 296, 0.080, 0.08)])
    q += [("u", p(214, 306, 0.11), (0.066, 0.060, 0.056)), ("u", p(270, 300, 0.10), (0.060, 0.058, 0.052)), ("c", p(262, 246, 0.04), p(268, 208, 0.06), 0.054, 0.050)]
    q += F.tubo([(186, 266, 0.05), (130, 272, 0.08), (86, 262, 0.08)], 0.076, 0.070) + F.tubo([(86, 260, 0.08), (116, 190, 0.05), (166, 124, 0.02)], 0.076, 0.044) + [("u", p(188, 106, 0.02), (0.050, 0.040, 0.042)), ("c", p(196, 104, 0.02), p(212, 112, 0.05), 0.028, 0.018)]
    q += F.tubo([(322, 268, 0.02), (358, 312, 0.06), (388, 338, 0.11)], 0.068, 0.052) + F.tubo([(388, 338, 0.11), (412, 344, 0.14), (436, 344, 0.16)], 0.042, 0.032)
    q += [("u", p(442, 346, 0.14), (0.118, 0.032, 0.085)), ("c", p(480, 350, 0.14), p(494, 356, 0.13), 0.018, 0.012)] + [("c", p(406 + 18 * k, 342, 0.15), p(404 + 20 * k, 316 + 2 * abs(k - 2), 0.14), 0.017, 0.012) for k in range(5)]
    q += F.tubo([(430, 372, 0.08), (380, 378, 0.08), (320, 372, 0.10)], 0.036, 0.060)
    q += F.tubo([(118, 158, -0.04), (66, 240, -0.03), (38, 320, 0.0), (34, 380, 0.0)], 0.036, 0.076) + F.tubo([(110, 290, 0.0), (104, 350, 0.03), (88, 396, 0.03)], 0.076, 0.080)
    q += F.tubo([(296, 226, 0.03), (344, 258, 0.06), (352, 306, 0.09), (300, 344, 0.12), (170, 358, 0.12)], 0.050, 0.044)
    q += F.tubo([(320, 420, 0.12), (440, 424, 0.13)], 0.118, 0.090) + F.tubo([(444, 428, 0.13), (436, 490, 0.13), (412, 588, 0.11)], 0.086, 0.050) + F.tubo([(410, 596, 0.12), (420, 612, 0.17), (424, 624, 0.20)], 0.044, 0.028)
    q += F.tubo([(290, 470, 0.13), (398, 500, 0.17)], 0.115, 0.092) + F.tubo([(398, 504, 0.17), (386, 552, 0.15), (388, 594, 0.14)], 0.084, 0.050) + F.tubo([(390, 598, 0.15), (398, 606, 0.21), (402, 614, 0.23)], 0.042, 0.028)
    q += [("u", p(268, 158, -0.01), (0.094, 0.095, 0.092)), ("u", p(214, 168, 0.0), (0.080, 0.110, 0.070), 0.95), ("u", p(180, 202, 0.0), (0.066, 0.085, 0.060), 0.75)]
    q += F.tubo([(296, 118, 0.05), (322, 140, 0.05), (326, 176, 0.05), (306, 212, 0.05)], 0.028, 0.030) + [("u", p(x, y, 0.080), (0.022, 0.022, 0.022)) for x, y in ((276, 118), (296, 122), (316, 132), (328, 152), (330, 172), (320, 192))]
    r = [([(336, 392), (290, 424), (210, 452), (120, 462)], 14, 0.022), ([(392, 396), (350, 440), (270, 482), (206, 494)], 16, 0.026), ([(430, 402), (398, 460), (330, 506), (266, 520)], 16, 0.026), ([(446, 440), (426, 492), (366, 532), (300, 546)], 14, 0.022), ([(458, 508), (430, 524), (380, 548), (340, 568)], 12, 0.020),
         ([(300, 380), (296, 404), (250, 430), (160, 438)], 12, 0.018), ([(228, 384), (244, 408), (288, 414), (314, 396)], 11, 0.016), ([(360, 392), (330, 424), (262, 456)], 11, 0.014),
         ([(292, 232), (340, 262), (340, 308), (292, 340), (170, 352)], 10, 0.018), ([(306, 224), (360, 264), (358, 320), (300, 358), (150, 376)], 10, 0.018), ([(284, 240), (314, 282), (294, 322), (180, 336)], 9, 0.014), ([(120, 310), (150, 352), (230, 366)], 10, 0.014),
         ([(112, 170), (62, 250), (28, 330), (26, 390)], 11, 0.018), ([(96, 290), (70, 340), (60, 392)], 12, 0.018), ([(120, 300), (104, 350), (96, 400)], 11, 0.016)]
    for a, b, c in (((286, 114), (224, 124), (172, 170)), ((266, 118), (210, 148), (162, 202)), ((252, 134), (206, 178), (166, 226)), ((244, 160), (214, 196), (184, 230)), ((292, 112), (246, 110), (196, 136))):
        r.append(([a, b, c], 6, 0.013))
    return seduta("lan_seduta_dx", F, q, r)


def rilievi(D):
    # testina alata con le volute e il frutto, a metà delle lesene; origine in mezzo al viso
    q = viso(0, 0, 0.085, 0.100) + [("c", (l * 0.02, 0.105, 0.06), (l * 0.085, 0.04, 0.07), 0.026, 0.028) for l in (-1, 1)] + [("c", (l * 0.085, 0.04, 0.07), (l * 0.095, -0.06, 0.06), 0.026, 0.022) for l in (-1, 1)]
    for l in (-1, 1):
        q += tubo([(l * 0.09, -0.06, 0.04), (l * 0.20, 0.03, 0.06), (l * 0.30, 0.095, 0.05), (l * 0.42, 0.06, 0.04)], 0.040, 0.030) + spira(l * 0.455, 0.045, 0.05, 0.080, l, 0.024, 0.016, 1.15, 1.9)
        q += [("c", (l * (0.15 + 0.055 * k), 0.02 + 0.012 * k, 0.05), (l * (0.17 + 0.062 * k), -0.105 + 0.022 * k, 0.03), 0.030, 0.020) for k in range(5)]
        q += tubo([(l * 0.06, -0.16, 0.05), (l * 0.20, -0.13, 0.05), (l * 0.28, -0.20, 0.05), (l * 0.36, -0.25, 0.05), (l * 0.43, -0.19, 0.05), (l * 0.40, -0.13, 0.05)], 0.026, 0.026) + spira(l * 0.125, -0.235, 0.05, 0.048, l, 0.018, 0.014, 1.0)
        q += tubo([(0, 0.10, 0.03), (l * 0.030, 0.17, 0.03), (l * 0.062, 0.235, 0.03), (l * 0.030, 0.262, 0.03)], 0.022, 0.016) + [("u", (l * 0.44, -0.225, 0.05), (0.028, 0.028, 0.028))]
    q += [("u", (0, 0.31, 0.03), (0.030, 0.034, 0.026)), ("u", (0, -0.17, 0.05), (0.040, 0.050, 0.035)), ("u", (0, -0.30, 0.06), (0.105, 0.034, 0.055))] + frutti([(x, z, 0.075 - abs(x) * 0.3) for x, z in ((-0.055, -0.35), (0.0, -0.345), (0.055, -0.35), (-0.03, -0.395), (0.032, -0.40), (0.0, -0.44))], 0.038)
    D["testina"] = scolpisci("lan_testina", q, 0.0100, 1450, 1)
    # figura nuda distesa sulle foglie del capitello (quella di sinistra: testa in fuori); origine in mezzo al capitello, al piede
    q = viso(-0.415, 0.755, 0.150, 0.068) + [("c", (-0.390, 0.700, 0.120), (-0.350, 0.660, 0.110), 0.036, 0.040), ("u", (-0.325, 0.635, 0.110), (0.100, 0.066, 0.062), 0.35), ("u", (-0.225, 0.600, 0.110), (0.095, 0.056, 0.056), 0.15), ("u", (-0.130, 0.590, 0.105), (0.080, 0.062, 0.062)),
          ("c", (-0.120, 0.585, 0.110), (-0.010, 0.610, 0.130), 0.052, 0.036), ("c", (-0.010, 0.610, 0.130), (0.035, 0.520, 0.120), 0.034, 0.022), ("c", (-0.120, 0.565, 0.095), (0.000, 0.530, 0.100), 0.050, 0.032), ("c", (-0.390, 0.640, 0.140), (-0.470, 0.590, 0.130), 0.034, 0.028),
          ("c", (-0.470, 0.590, 0.130), (-0.430, 0.530, 0.150), 0.026, 0.018), ("c", (-0.310, 0.690, 0.100), (-0.245, 0.770, 0.100), 0.034, 0.028), ("c", (-0.245, 0.770, 0.100), (-0.200, 0.700, 0.130), 0.026, 0.018)]
    D["disteso"] = scolpisci("lan_disteso", q, 0.0100, 560, 1)
    # candelabra di frutti e girali per i pannelli stretti; origine in basso, alta 0,70 e larga 0,19
    q = [("u", (0, 0.030, 0.02), (0.022, 0.026, 0.020)), ("u", (0, 0.645, 0.02), (0.022, 0.050, 0.020))]
    for z, w in ((0.10, 0.050), (0.235, 0.075), (0.385, 0.062), (0.515, 0.075)):
        for l in (-1, 1):
            q += tubo([(0, z - 0.055, 0.02), (l * w * 0.9, z - 0.030, 0.02), (l * w, z + 0.030, 0.02), (l * w * 0.35, z + 0.045, 0.02), (l * w * 0.40, z, 0.025)], 0.016, 0.014, 0.012)
        q += frutti([(0, z + 0.075, 0.025), (-0.026, z + 0.055, 0.02), (0.026, z + 0.055, 0.02)], 0.022)
    D["candelabra"] = scolpisci("lan_candelabra", q, 0.0072, 420, 1)
    # tiara col triregno, con le due fettucce sotto; origine all'orlo di sotto, alta 0,42
    q = [("t", (0, 0.0, 0.02), (0, 0.03, 0.02), 0.090, 0.100), ("t", (0, 0.03, 0.02), (0, 0.17, 0.02), 0.092, 0.108), ("t", (0, 0.17, 0.02), (0, 0.29, 0.02), 0.104, 0.085), ("u", (0, 0.285, 0.02), (0.084, 0.060, 0.080)), ("c", (0, 0.33, 0.02), (0, 0.40, 0.02), 0.014, 0.012), ("c", (-0.03, 0.38, 0.02), (0.03, 0.38, 0.02), 0.011, 0.011)]
    q += [("t", (0, z, 0.02), (0, z + 0.022, 0.02), r, r) for z, r in ((0.055, 0.112), (0.145, 0.121), (0.225, 0.110))] + [("u", (0.10 * math.sin(a), z, 0.02 + 0.10 * math.cos(a)), (0.017, 0.022, 0.017)) for z in (0.095, 0.185, 0.262) for a in (-1.1, -0.55, 0.0, 0.55, 1.1)]
    for l in (-1, 1):
        q += tubo([(l * 0.02, 0.0, 0.03), (l * 0.06, -0.075, 0.035), (l * 0.17, -0.095, 0.03)], 0.026, 0.030)
    D["tiara"] = scolpisci("lan_tiara", q, 0.0090, 650, 1)
    # mostro alato ai capi dei riquadri, con un panno che pende; origine in alto, alto 0,62, muso verso destra
    q = [("u", (0.02, -0.10, 0.05), (0.060, 0.055, 0.050)), ("c", (0.05, -0.11, 0.06), (0.12, -0.14, 0.05), 0.034, 0.022), ("c", (0.03, -0.06, 0.06), (0.085, -0.085, 0.06), 0.016, 0.014), ("u", (0.055, -0.085, 0.09), (0.012, 0.012, 0.012))]
    q += tubo([(-0.04, -0.02, 0.03), (-0.06, -0.12, 0.04), (-0.02, -0.22, 0.05), (0.04, -0.27, 0.04)], 0.030, 0.026) + tubo([(0.0, -0.05, 0.03), (-0.03, 0.03, 0.03), (0.02, 0.06, 0.03)], 0.020, 0.012)
    for k in range(4):
        q += tubo([(0.02 - 0.012 * k, -0.17, 0.045), (0.0 - 0.018 * k, -0.34, 0.04), (0.035 - 0.026 * k, -0.52, 0.03)], 0.014, 0.022)
    q += [("u", (-0.005, -0.545, 0.03), (0.060, 0.022, 0.028)), ("u", (-0.005, -0.60, 0.03), (0.040, 0.040, 0.026))]
    D["mostro"] = scolpisci("lan_mostro", q, 0.0085, 440, 1)
    aquila_corona(D)


def aquila_corona(D):
    # aquila a due teste coronata; origine al piede, larga 1,06 e alta 0,74: una pelle sola con le penne incise
    q = [("u", (0, 0.33, 0.03), (0.110, 0.170, 0.075)), ("c", (0, 0.45, 0.03), (0, 0.54, 0.03), 0.066, 0.056), ("t", (0, 0.655, 0.045), (0, 0.720, 0.060), 0.085, 0.120)] + [("u", (0.110 * math.sin(a), 0.738, 0.05 + 0.105 * math.cos(a)), (0.020, 0.028, 0.018)) for a in (-1.2, -0.6, 0, 0.6, 1.2)]
    r = [([(x, 0.47 - 0.055 * h), (x + 0.020, 0.435 - 0.055 * h), (x + 0.040, 0.47 - 0.055 * h)], 0.011, -0.014) for h in range(5) for x in (-0.080 + 0.040 * k + 0.02 * (h % 2) for k in range(4))]
    for l in LAT:
        q += tubo([(l * 0.015, 0.50, 0.04), (l * 0.05, 0.585, 0.045), (l * 0.12, 0.620, 0.050), (l * 0.19, 0.600, 0.050)], 0.046, 0.036) + tubo([(l * 0.19, 0.605, 0.055), (l * 0.250, 0.592, 0.055), (l * 0.270, 0.545, 0.05)], 0.024, 0.011) + [("t", (l * 0.19, 0.640, 0.045), (l * 0.205, 0.680, 0.055), 0.036, 0.055), ("u", (l * 0.205, 0.612, 0.082), (0.011, 0.011, 0.010))]
        q += tubo([(l * 0.10, 0.37, 0.03), (l * 0.24, 0.43, 0.040), (l * 0.36, 0.490, 0.040), (l * 0.45, 0.44, 0.03)], 0.055, 0.045)
        q += [("u", (l * (0.17 + 0.062 * k), 0.355 + 0.016 * k, 0.034), (0.050, 0.090, 0.034)) for k in range(5)]
        for k in range(8):                                 # penne lunghe, dalla punta dell'ala al corpo, staccate in fondo
            t = k / 7
            a, b = (l * (0.455 - 0.33 * t), 0.44 - 0.12 * t, 0.030), (l * (0.535 - 0.37 * t), 0.040 + 0.120 * t + 0.06 * math.sin(math.pi * t), 0.020 + 0.010 * (k % 2))
            q += tubo([a, (a[0] * 1.07, (a[1] + b[1]) / 2, 0.034), b], 0.033, 0.021)
            r.append(([(a[0] + l * 0.022, a[1] - 0.06), (a[0] * 1.07 + l * 0.022, (a[1] + b[1]) / 2), (b[0] + l * 0.022, b[1])], 0.012, -0.016))
        r += [([(l * (0.14 + 0.058 * k + 0.029 * (h % 2)), 0.415 - 0.050 * h + 0.014 * k), (l * (0.17 + 0.058 * k + 0.029 * (h % 2)), 0.375 - 0.050 * h + 0.014 * k), (l * (0.198 + 0.058 * k + 0.029 * (h % 2)), 0.425 - 0.050 * h + 0.014 * k)], 0.012, -0.014) for h in range(3) for k in range(5)]
        for k in range(3):                                 # coda e zampe
            q += tubo([(l * 0.012, 0.20, 0.035), (l * (0.03 + 0.030 * k), 0.10, 0.030), (l * (0.045 + 0.055 * k), 0.012, 0.022)], 0.024, 0.019)
        q += tubo([(l * 0.06, 0.24, 0.05), (l * 0.12, 0.16, 0.06), (l * 0.17, 0.06, 0.050)], 0.034, 0.016)
    D["aquila"] = statue.alleggerisci(incidi(scolpisci("lan_aquila", q, 0.0075, 10 ** 6, 1), r, 0.012), 4200)
    # corona aperta vista da sotto, col bordo che si inarca; origine all'orlo di sotto (in mezzo), larga 0,66
    arco = lambda h, o, r, giu=1.0: statue.filo([(0.300 * math.cos(math.pi * k / 16), 0.035 + h + 0.060 * giu * math.sin(math.pi * k / 16), o + 0.050 * max(0.2, giu) * math.sin(math.pi * k / 16)) for k in range(17)], r, r, 7)
    q = arco(-0.020, 0.020, 0.016, -0.55) + arco(0.0, 0.050, 0.020) + arco(0.098, 0.050, 0.020)
    for h in (0.022, 0.050, 0.076):
        q += arco(h, 0.040, 0.023)
    for k in range(-3, 4):
        t = math.pi / 2 - 0.44 * k
        x, z, o = 0.300 * math.cos(t), 0.140 + 0.060 * math.sin(t), 0.045 + 0.050 * math.sin(t)
        q.append(("u", (x * 1.01, z - 0.055, o + 0.024), (0.022, 0.022, 0.014)))
        if k % 2 == 0:
            q += [("c", (x, z - 0.01, o), (x * 1.05, z + 0.12, o), 0.030, 0.022), ("u", (x * 1.06, z + 0.185, o + 0.008), (0.032, 0.050, 0.022))] + [("u", (x * 1.06 + e, z + 0.135, o + 0.006), (0.036, 0.030, 0.020)) for e in (-0.042, 0.042)]
        else:
            q += [("c", (x, z - 0.01, o), (x * 1.04, z + 0.065, o), 0.022, 0.018), ("u", (x * 1.05, z + 0.090, o), (0.032, 0.032, 0.026))]
    D["corona"] = scolpisci("lan_corona", q, 0.0082, 1700, 1)
    q = []                                                 # mazzo di piume; origine al gambo, lungo 0,45 verso destra in alto
    for k in range(6):
        q += tubo([(0, 0, 0.02), (0.14 - 0.012 * k, 0.045 + 0.014 * k, 0.04), (0.29 - 0.010 * k, 0.09 + 0.034 * k, 0.035), (0.42 - 0.022 * k, 0.11 + 0.050 * k, 0.02)], 0.014, 0.022)
    D["piume"] = scolpisci("lan_piume", q, 0.0082, 520, 1)


def gruppi(D):
    # anello delle colonne: testina alata grande; origine in mezzo al viso
    q = viso(0, 0, 0.060, 0.125) + [("c", (l * 0.10, 0.02, 0.02), (l * 0.11, -0.10, 0.015), 0.030, 0.026) for l in (-1, 1)]
    for l in (-1, 1):
        q += tubo([(l * 0.09, -0.02, 0.02), (l * 0.17, 0.08, 0.02), (l * 0.25, 0.10, -0.02)], 0.036, 0.028) + [("c", (l * (0.13 + 0.040 * k), 0.05, 0.02 - 0.012 * k), (l * (0.15 + 0.045 * k), -0.10 + 0.012 * k, 0.0 - 0.014 * k), 0.026, 0.018) for k in range(4)]
    D["testona"] = scolpisci("lan_testona", q, 0.0110, 700, 1)
    # uccello che becca, di profilo verso destra; origine ai piedi, lungo 0,28
    q = [("u", (0, 0.075, 0.02), (0.080, 0.050, 0.040), 0.35)] + tubo([(0.055, 0.10, 0.02), (0.095, 0.150, 0.025), (0.125, 0.145, 0.03)], 0.030, 0.018) + tubo([(0.125, 0.145, 0.03), (0.155, 0.115, 0.03)], 0.012, 0.006) + tubo([(-0.05, 0.06, 0.02), (-0.13, 0.03, 0.015), (-0.17, 0.05, 0.01)], 0.026, 0.014)
    q += tubo([(0.03, 0.105, 0.04), (-0.04, 0.11, 0.055), (-0.11, 0.07, 0.04)], 0.026, 0.012) + [("c", (0.01 + 0.03 * k, 0.04, 0.02), (0.015 + 0.03 * k, -0.005, 0.025), 0.010, 0.009) for k in range(2)]
    D["uccello"] = scolpisci("lan_uccello", q, 0.0080, 260, 1)
    # grappolo appeso con fiocco; origine all'attacco, lungo 0,38
    q = tubo([(-0.10, 0.0, 0.01), (0, -0.045, 0.02), (0.10, 0.0, 0.01)], 0.016, 0.016) + tubo([(0, -0.03, 0.02), (0, -0.13, 0.03)], 0.020, 0.030)
    q += frutti([(x, z, 0.075 - 0.35 * abs(x)) for x, z in ((-0.075, -0.19), (-0.025, -0.175), (0.028, -0.18), (0.078, -0.19), (-0.098, -0.24), (-0.05, -0.235), (0.0, -0.23), (0.052, -0.238), (0.096, -0.245), (-0.07, -0.29), (-0.02, -0.285), (0.032, -0.29), (0.075, -0.295), (-0.035, -0.335), (0.015, -0.34), (0.045, -0.335))], 0.033)
    D["grappolo"] = scolpisci("lan_grappolo", q, 0.0110, 300, 1)
    # tratto di cascata di frutti e foglie, lungo 0,50, appeso in alto
    rng = np.random.default_rng(12)
    q = []
    for k in range(9):
        z = -0.03 - 0.055 * k
        q += frutti([(rng.uniform(-0.055, 0.055), z + rng.uniform(-0.012, 0.012), rng.uniform(0.04, 0.085)) for _ in range(3)], 0.034 if k % 3 else 0.026, k) + [("c", (l * 0.05, z, 0.03), (l * 0.098, z + 0.030 - 0.055 * (k % 2), 0.015), 0.024, 0.012) for l in (-1, 1)]
    D["cascata"] = scolpisci("lan_cascata", q, 0.0110, 400, 1)
    # due putti di schiena che reggono un fiore: capitello degli stipiti; origine in mezzo al piede, alto 0,40
    q = []
    for l in (-1, 1):
        q += putto(l * 0.125, 0.150, 0.09, 0.40, (l * 0.02, 0.50, 0.05), (((-0.20 if l > 0 else -0.26, 0.20, 0.08), (-0.30 if l > 0 else -0.30, 0.40, 0.06)), ((0.26 if l > 0 else 0.20, 0.20, 0.08), (0.30, 0.40, 0.06))), ((((-0.16 if l > 0 else -0.24), -0.10, 0.20), (-0.10 if l > 0 else -0.14, -0.33, 0.05)), ((0.24 if l > 0 else 0.16, -0.10, 0.20), (0.14 if l > 0 else 0.10, -0.33, 0.05))))
        q += lgr.ala(l * 0.05, 0.30, 0.05, -l, 0.12, 3, 0.8) + spira(l * 0.05, 0.10, 0.08, 0.040, -l, 0.014, 0.012, 1.0)
    q += [("u", (0, 0.32, 0.10), (0.050, 0.045, 0.045)), ("u", (0, 0.10, 0.10), (0.035, 0.060, 0.035)), ("u", (0, 0.02, 0.09), (0.030, 0.040, 0.030))]
    D["coppia"] = scolpisci("lan_coppia", q, 0.0082, 1800, 1)
    # corteo di putti e canestri del fregio del portale: un tratto da 1,08, alto 0,31, origine a sinistra in basso
    q, r = [], np.random.default_rng(21)
    for x, s, posa_ in ((0.07, 1, 0), (0.245, -1, 1), (0.52, 1, 2), (0.70, 1, 0), (0.985, -1, 2)):
        t = (0.05, 0.50, 0.04) if posa_ != 1 else (-0.06, 0.50, 0.04)
        b = (((-0.20, 0.18, 0.08), (-0.06, 0.06, 0.12)), ((0.24, 0.24, 0.06), (0.40, 0.10 if posa_ else 0.36, 0.08)))
        g = (((-0.14, -0.22, 0.10), (-0.20, -0.44, 0.0)), ((0.16, -0.18, 0.12), (0.12, -0.44, 0.04))) if posa_ < 2 else (((-0.24, -0.08, 0.14), (-0.10, -0.34, 0.08)), ((0.26, -0.02, 0.14), (0.40, -0.24, 0.08)))
        q += putto(x, 0.150 + 0.03 * (posa_ == 2), 0.030, 0.310, t, b, g, s, 1.12, 1.42)
    for c in (0.385, 0.845):                               # canestri d'uva, coi manici e le foglie
        q += frutti([(c + (0.105 - 0.02 * h) * (2 * k / 4 - 1), 0.030 + 0.036 * h, 0.040 - 0.01 * abs(k - 2)) for h in range(4) for k in range(5)], 0.024, 5) + tubo([(c - 0.12, 0.11, 0.02), (c - 0.05, 0.20, 0.03), (c + 0.07, 0.19, 0.03), (c + 0.13, 0.10, 0.02)], 0.013, 0.013)
    q += [("c", (x, 0.02, 0.012), (x + 0.05 * math.sin(3.0 * x * 7), 0.17 + 0.05 * math.cos(x * 23), 0.018), 0.024, 0.012) for x in (0.02 + 0.075 * k for k in range(15))]
    D["corteo"] = scolpisci("lan_corteo", q, 0.0075, 4000, 1)


def barca(D):
    """il gruppo nel timpano: una valva di frutta con quattro putti e le due cornucopie; origine in mezzo, larga 1,72."""
    q = [("u", (0, -0.05, 0.05), (0.42, 0.160, 0.14)), ("u", (0, -0.17, 0.05), (0.20, 0.075, 0.11))] + [("u", (0.115 * math.cos(2 * math.pi * k / 8), 0.02 + 0.105 * math.sin(2 * math.pi * k / 8), 0.185), (0.040, 0.040, 0.026)) for k in range(8)] + [("u", (0, 0.02, 0.195), (0.045, 0.045, 0.035))]
    q += frutti([(0.30 * math.cos(a), -0.03 + 0.15 * math.sin(a), 0.11) for a in (2 * math.pi * k / 14 for k in range(14))], 0.042, 8)
    for l in (-1, 1):
        q += tubo([(l * 0.18, -0.10, 0.07), (l * 0.40, -0.04, 0.11), (l * 0.60, 0.11, 0.11), (l * 0.74, 0.24, 0.09)], 0.034, 0.092) + tubo([(l * 0.40, -0.10, 0.06), (l * 0.58, 0.02, 0.07), (l * 0.86, 0.02, 0.05)], 0.030, 0.012)     # cornucopia e nastro
        q += tubo([(l * 0.62, 0.13, 0.07), (l * 0.46, 0.0, 0.12), (l * 0.26, -0.10, 0.15), (l * 0.06, -0.19, 0.12)], 0.062, 0.052) + tubo([(l * 0.56, 0.02, 0.07), (l * 0.36, -0.12, 0.11), (l * 0.10, -0.23, 0.08)], 0.040, 0.034)
        q += [("t", (l * 0.73, 0.23, 0.09), (l * 0.785, 0.285, 0.085), 0.092, 0.118)] + frutti([(l * (0.80 + 0.050 * a), 0.31 + 0.045 * b, 0.09 + 0.045 * c) for a, b, c in ((-1, 1, 0), (0, 0, 1), (1, -1, 0), (0, 1.2, 0), (1, 0.4, 0.4), (-0.6, 0.2, 1.2), (0.6, -1.0, 1.1))], 0.046, 4)
        q += [("c", (l * (0.42 + 0.075 * k), 0.035 + 0.055 * k, 0.17 + 0.012 * k), (l * (0.47 + 0.075 * k), -0.055 + 0.055 * k, 0.12), 0.018, 0.014) for k in range(4)]
        q += putto(l * 0.370, 0.10, 0.14, 0.56, (l * -0.05, 0.45, 0.06), (((-0.22, 0.20, 0.10), (-0.34, 0.06, 0.16)), ((0.22, 0.20, 0.10), (0.34, 0.06, 0.16))), ((((-0.12 if l < 0 else -0.20), -0.12, 0.24), (-0.14, -0.38, 0.14)), ((0.20 if l < 0 else 0.12, -0.12, 0.24), (0.14, -0.38, 0.14))))
        q += putto(l * 0.130, 0.185, 0.09, 0.50, (l * 0.04, 0.44, 0.05), (((-0.24, 0.20, 0.06), (-0.34, 0.02, 0.14)), ((0.24, 0.20, 0.06), (0.34, 0.02, 0.14))), (((-0.14, -0.10, 0.22), (-0.10, -0.32, 0.18)), ((0.14, -0.10, 0.22), (0.10, -0.32, 0.18))))
        q += lgr.ala(l * 0.17, 0.30, 0.02, l, 0.15, 4, 0.9)
    D["barca"] = scolpisci("lan_barca", q, 0.0105, 6800, 1)


def catalogo():
    D = {}
    # foglia d'acanto (larga 1, alta 1): tre lobi tondi per lato, costola in mezzo, cima che si rovescia in fuori
    q = [("u", (0, 0.22, 0.02), (0.26, 0.30, 0.075)), ("u", (0, 0.50, 0.07), (0.32, 0.28, 0.090)), ("u", (0, 0.74, 0.16), (0.34, 0.17, 0.12)), ("c", (-0.17, 0.87, 0.30), (0.17, 0.87, 0.30), 0.095, 0.095), ("c", (-0.12, 0.79, 0.40), (0.12, 0.79, 0.40), 0.070, 0.070), ("c", (0, 0.0, 0.07), (0, 0.80, 0.25), 0.050, 0.050)]
    for l in LAT:
        q += [("u", (l * 0.24, 0.24, 0.05), (0.115, 0.125, 0.075)), ("u", (l * 0.33, 0.48, 0.10), (0.125, 0.130, 0.085)), ("u", (l * 0.33, 0.73, 0.20), (0.125, 0.125, 0.095)), ("u", (l * 0.23, 0.88, 0.32), (0.105, 0.095, 0.085))]
    pelle = scolpisci("lan_foglia", q, 0.030, 10 ** 6, 1)
    r = [([(l * 0.045, 0.06), (l * 0.075, 0.40), (l * 0.10, 0.88)], 0.045, -0.040) for l in LAT] + [([(l * 0.10, a), (l * 0.24, a + 0.08), (l * 0.44, a + 0.11)], 0.045, -0.050) for l in LAT for a in (0.26, 0.50, 0.73)]
    D["foglia"] = D["foglia_su"] = statue.alleggerisci(incidi(pelle, r, 0.04), 320)
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = scolpisci("lan_rosa", q, 0.045, 90, 1)
    # putti che reggono le lettere, alti 0,42: uno in piedi, uno di sbieco
    q = putto(0, 0.165, 0.02, 0.41, (0.03, 0.42, 0.03), (((-0.22, 0.12, 0.05), (-0.14, 0.0, 0.10)), ((0.24, 0.14, 0.05), (0.32, 0.28, 0.06))), (((-0.09, -0.20, 0.08), (-0.10, -0.36, 0.0)), ((0.13, -0.19, 0.08), (0.10, -0.36, 0.0)))) + lgr.ala(-0.03, 0.26, 0.005, -1, 0.11, 4, 0.6)
    D["putto_a"] = scolpisci("lan_putto_a", q, 0.0085, 320, 1)
    q = putto(0, 0.155, 0.02, 0.41, (0.10, 0.40, 0.03), (((-0.20, 0.36, 0.04), (-0.28, 0.48, 0.05)), ((0.30, 0.26, 0.06), (0.36, 0.12, 0.08))), (((0.02, -0.20, 0.12), (0.0, -0.34, 0.04)), ((-0.16, -0.20, 0.04), (-0.30, -0.33, 0.0)))) + lgr.ala(-0.03, 0.24, 0.0, -1, 0.10, 3, 0.4)
    D["putto_b"] = scolpisci("lan_putto_b", q, 0.0085, 320, 1)
    # putto alato dei vani ciechi, ritto su una mensolina, che regge i festoni; origine ai piedi, alto 0,72
    q = putto(0, 0.33, 0.03, 0.70, (0.04, 0.42, 0.05), (((-0.24, 0.16, 0.02), (-0.40, 0.12, 0.06)), ((0.26, 0.20, 0.02), (0.38, 0.06, 0.06))), (((-0.10, -0.22, 0.10), (-0.10, -0.44, 0.02)), ((0.05, -0.23, 0.13), (0.02, -0.44, 0.06)))) + tubo([(-0.10, 0.36, 0.06), (0, 0.33, 0.12), (0.10, 0.37, 0.06)], 0.026, 0.022)
    D["putto_vano"] = scolpisci("lan_putto_vano", q + lgr.ala(-0.05, 0.50, -0.02, -1, 0.21, 4, 0.2) + lgr.ala(0.06, 0.50, -0.02, 1, 0.21, 4, 0.2), 0.0105, 1500, 1)
    q = viso(0, 0, 0.07, 0.105) + [("c", (l * 0.09, 0.05, 0.05), (l * 0.12, -0.08, 0.04), 0.036, 0.024) for l in (-1, 1)] + [("c", (l * 0.02, 0.11, 0.06), (l * 0.12, 0.13, 0.04), 0.036, 0.026) for l in (-1, 1)] + [("c", (0, -0.10, 0.07), (0, -0.19, 0.04), 0.050, 0.020)]
    D["maschera"] = scolpisci("lan_maschera", q, 0.0110, 520, 1)
    rilievi(D)
    gruppi(D)
    barca(D)
    D["madonna"], D["bambino"], D["seduta_sx"], D["seduta_dx"] = madonna(), bambino(), seduta_sinistra(), seduta_destra()
    # visi generici dei passanti (statue.testa): x, z dall'origine della figura, sporgenza, scala
    D["testa_madonna"] = statue.testa("folla_donna_03", 0.235, 34, 2, 0, 1300), (212 - 130) / 420, (692 - 106) / 420, 0.045, 1.0
    D["testa_sx"] = statue.testa("folla_donna_03", 0.240, 14, 10, -6, 1300), (296 - 300) / 420, (480 - 142) / 420, 0.055, 1.0
    D["testa_dx"] = statue.testa("folla_donna_03", 0.240, 18, 22, 14, 1300), (270 - 200) / 420, (440 - 172) / 420, 0.075, 1.0
    return D


# ---- ornati: capitelli, nicchie, rilievi -------------------------------------------------------------------------------------------
def gira_su(x, d, az, f):
    """disegna f() sul piano che guarda verso az, col centro in (x, d)."""
    prima = volto(x, d, az)
    f()
    kit.frame[:] = prima


def perlina(x, z, d, r):
    """pallina di un filo di perle: mezza, a otto facce."""
    kit.add(SF, [kit.P(x + r * math.cos(k * math.pi / 2), z + r * math.sin(k * math.pi / 2), d - 0.3 * r) for k in range(4)] + [kit.P(x + 0.55 * r * math.cos((k + 0.5) * math.pi / 2), z + 0.55 * r * math.sin((k + 0.5) * math.pi / 2), d + 0.8 * r) for k in range(4)],
            [[k, (k + 1) % 4, 4 + k] for k in range(4)] + [[(k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[4, 5, 6, 7], [3, 2, 1, 0]])


def ricciolino(mat, x, z, r, d0, d1, s):
    """girale piccolo, a pochi tratti."""
    n = 9
    nastro(mat, [(x + s * r * (1 - 0.80 * i / n) * math.cos(6.6 * i / n), z - r * (1 - 0.80 * i / n) * math.sin(6.6 * i / n)) for i in range(n + 1)], [0.42 * r * (1.1 - 0.6 * i / n) for i in range(n + 1)], d0, d1)


def stella(x, z, d, r):
    """stella a otto punte, a piramide."""
    p = [(r * (1 if k % 2 == 0 else 0.42) * math.sin(math.pi * k / 8), r * (1 if k % 2 == 0 else 0.42) * math.cos(math.pi * k / 8)) for k in range(16)]
    kit.add(SF, [kit.P(x + a, z + b, d) for a, b in p] + [kit.P(x, z, d + r * 0.55), kit.P(x, z, d - 0.02)], [[(k + 1) % 16, k, 16] for k in range(16)] + [[k, (k + 1) % 16, 17] for k in range(16)])


def capitelli(D):
    H = ZC - ZK
    for s in LAT:
        for (a, b), (e, g) in ((L1, S1), (L2, S2)):
            x0, x1 = tra(s, a, b)
            c = (x0 + x1) / 2
            lsi.capitello(D, SF, x0, x1, DL, ZK, ZC + 0.03, lati=(0.0, 0.0))
            prisma(CO, [(x0 + 0.01, ZK), (x1 - 0.01, ZK), (x1 + 0.02, ZC - 0.05), (x0 - 0.02, ZC - 0.05)], DL - 0.4, DL - 0.02)
            lontana(SL, [(x0 - 0.01, ZK), (x1 + 0.01, ZK), (x1 + 0.04, ZK + 0.55 * H), (x1 + 0.11, ZC - 0.05), (x1 + 0.11, ZC), (x0 - 0.11, ZC), (x0 - 0.11, ZC - 0.05), (x0 - 0.04, ZK + 0.55 * H)], DL - 0.2, DL + 0.10)
            for q in LAT:
                posa(SF, D["disteso"], c, ZK, DL, 0.96, -q)
            for u, v in ((e, a), (b, g)):                  # strisce accanto: pannello a sassolini con la candelabra
                u, v = tra(s, u, v)
                m = (u + v) / 2
                box(LE, u, v, ZK, ZC + 0.03, -0.1, DS)
                box(GN, u + 0.045, v - 0.045, ZK + 0.13, ZC - 0.09, -0.05, DS + 0.004)
                h = (v - u) / 2 - 0.045
                anello(CF, rett(m - h, m + h, ZK + 0.13, ZC - 0.09), rett(m - h - 0.022, m + h + 0.022, ZK + 0.108, ZC - 0.068), [(0, DS - 0.02), (0, DS + 0.016), (1, DS + 0.016), (1, DS - 0.02)])
                posa(SF, D["candelabra"], m, ZK + 0.135, DS, 1.0 if v - u > 0.33 else 0.92, 1)
                corsa(CF, [(u, DS), (v, DS)], [(0.0, ZC - 0.035), (0.02, ZC - 0.03), (0.035, ZC), (0.035, ZC + 0.02), (0.0, ZC + 0.03)], -0.05)
        u, v = tra(s, 2.42, 2.85)
        box(LE, u, v, ZK, ZC + 0.03, -0.1, DS)
        posa(SF, D["candelabra"], (u + v) / 2 + s * 0.05, ZK + 0.12, DS, 1.0)
        # colonna: capitello tondo con le figure distese davanti, anello di testine a mezza altezza
        x = s * XB
        lsi.capitello_tondo(D, SF, x, DB, RB[1], ZK, ZC + 0.03)
        lathe(CO, x, DB, 0.0, [(ZK - 0.1, RB[1] - 0.05), (ZK + 0.4, RB[1] - 0.01), (ZC - 0.05, RB[1] + 0.08)], seg=14)
        lontano_tornito(SL, x, DB, [(ZK - 0.02, RB[1] + 0.01), (ZK + 0.45, RB[1] + 0.09), (ZC, RB[1] + 0.20)], 10)
        for q in LAT:
            gira_su(x, DB, q * 0.30, lambda q=q: posa(SF, D["disteso"], q * -0.02, ZK + 0.03, RB[1] - 0.02, 0.86, -q))
        anello_colonna(D, x)
        for c in (5.015, 8.0):
            posa(SF, D["testina"], s * c, 4.86, DL - 0.015, 1.02)
            lontana(SL, [(s * c + p, z) for p, z in ((-0.13, 4.45), (0.13, 4.45), (0.16, 4.66), (0.50, 4.68), (0.55, 4.92), (0.10, 4.97), (0.0, 5.17), (-0.10, 4.97), (-0.55, 4.92), (-0.50, 4.68), (-0.16, 4.66))], DL - 0.02, DL + 0.09)


def anello_colonna(D, x):
    r = RB[0]
    lathe(CO, x, DB, 0.0, [(4.36, r - 0.03), (4.37, r + 0.02), (4.42, r + 0.03), (4.47, r + 0.015), (4.76, r + 0.015), (4.80, r + 0.035), (4.85, r + 0.035), (4.87, r - 0.03)], seg=22)
    scultura.cordone(CF, [(x + (r + 0.045) * math.sin(t), 4.815, DB + (r + 0.045) * math.cos(t)) for t in (-2.2 + 4.4 * k / 22 for k in range(23))], 0.038, 0.13, 6, 0.45, 2)
    for k in range(15):                                    # la ghirlanda di sotto, che scende fra una testina e l'altra
        a = -2.0 + 4.0 * k / 14
        z = 4.455 - 0.035 * abs(math.sin(a * 2.0))
        gira_su(x, DB, a, lambda z=z, k=k: (balla(SF, -0.03, z + 0.01, r + 0.035, 0.040, 6), scaglia(SF, 0.035, z - 0.008, 0.3, -1.0 if k % 2 else 1.0, 0.085, 0.095, r + 0.025, 0.045)))
    for a in (-1.57, 0.0, 1.57):
        gira_su(x, DB, a, lambda: posa(SF, D["testona"], 0, 4.63, r + 0.005, 0.98))
    for a, q in ((-0.80, -1), (0.80, 1)):
        gira_su(x, DB, a, lambda q=q: posa(SF, D["uccello"], 0, 4.50, r + 0.01, 0.95, q))
    lontano_tornito(SL, x, DB, [(4.36, r), (4.40, r + 0.09), (4.82, r + 0.09), (4.87, r)], 10)


def nicchie(D):
    for s in LAT:
        for (c, r) in NIC:
            nicchia(D, s * c, r)


def nicchia(D, c, r):
    z0, zs = 3.72, 5.45
    lsi.conca(NI, None, c, r - 0.008, z0, zs, 0.50, -0.01, 14, 5)
    box(NI, c - r, c + r, z0 - 0.04, z0 + 0.02, -0.55, 0.0)
    w = 0.125
    pr = [(0, -0.05), (0, 0.030), (0.10, 0.045), (0.34, 0.045), (0.38, 0.025), (0.44, 0.045), (0.92, 0.050), (1, 0.030), (1, -0.05)]
    arco = lambda q: arco_vano(c, z0 - 0.02, zs, q, 18)[1:] + [(c - q, z0 - 0.02)]
    aperto(CO, arco(r), arco(r + w), pr)
    corsa(CO, [(c - r - w, 0.0), (c + r + w, 0.0)], [(0.0, z0 - 0.115), (0.03, z0 - 0.11), (0.05, z0 - 0.09), (0.05, z0 - 0.02), (0.03, z0), (0.0, z0 + 0.005)], -0.08)
    lp, lf = arco(r + 0.027), arco(r + 0.085)
    for x, z, tx, tz in lgr.in_fila(lp, 0.052):            # cordoncino di perle
        perlina(x, z, 0.045, 0.023)
    lca.lungo(SF, lf, 0.070, 0.060, 0.082, 0.046, 0.034, 0.5, 1)
    lca.lungo(SF, [(c - r - 0.06, z0 - 0.055), (c + r + 0.06, z0 - 0.055)], 0.070, 0.055, 0.080, 0.045, 0.030)
    # riquadro attorno, coi fogliami negli angoli
    h = r + w + 0.075
    aperto(CO, [(c - h + 0.055, 3.56), (c - h + 0.055, 6.17), (c + h - 0.055, 6.17), (c + h - 0.055, 3.56)], [(c - h, 3.56), (c - h, 6.21), (c + h, 6.21), (c + h, 3.56)], [(0, -0.03), (0, 0.020), (0.4, 0.034), (1, 0.034), (1, -0.03)])
    for q in LAT:
        e = h - 0.075
        tri = [(c + q * e, 6.15), (c + q * (e - 0.36), 6.15), (c + q * (e - 0.18), 6.03), (c + q * (e - 0.06), 5.86), (c + q * e, 5.70)]
        prisma(GN, tri if q < 0 else tri[::-1], -0.03, 0.014)
        for a, b, g in ((0.055, 6.10, 0.052), (0.150, 6.105, 0.044), (0.050, 5.99, 0.044), (0.235, 6.115, 0.030), (0.040, 5.90, 0.032), (0.12, 6.03, 0.036)):
            scaglia(SF, c + q * (e - a), b, q * 0.6, 0.6, g * 1.5, g * 1.9, 0.012, 0.036)
    pl = [(c - h - 0.02, 0.0), (c - 0.17, 0.0), (c - 0.17, 0.035), (c + 0.17, 0.035), (c + 0.17, 0.0), (c + h + 0.02, 0.0)]
    corsa(CO, pl, [(0.0, 6.17), (0.03, 6.18), (0.04, 6.22), (0.075, 6.24), (0.08, 6.29), (0.0, 6.31)], -0.06)
    corsa(CO, [(c - h - 0.03, 0.0), (c + h + 0.03, 0.0)], [(0.0, 3.47), (0.03, 3.49), (0.045, 3.54), (0.06, 3.555), (0.0, 3.57)], -0.06)
    # tabella coi fianchi concavi e tre pannelli di girali
    a = h - 0.02
    f = [(c - a, 6.29), (c + a, 6.29)] + [(c + a - 0.17 * math.sin(t), 6.31 + 0.32 * (1 - math.cos(t))) for t in (math.pi / 2 * k / 5 for k in range(6))]
    f += [(2 * c - x, z) for x, z in f[2:][::-1]]
    prisma(CO, f, -0.05, 0.045)
    box(CO, c - 0.125, c + 0.125, 6.29, 6.64, 0.0, 0.080)
    for m, g, d in ((c, 0.085, 0.080), (c - 0.335 * a / 0.66, 0.175, 0.045), (c + 0.335 * a / 0.66, 0.175, 0.045)):
        box(GN, m - g, m + g, 6.345, 6.590, 0.0, d + 0.003)
        for q in LAT:
            for t in LAT:
                ricciolino(SF, m + q * g * 0.52, 6.468 + t * 0.060, 0.050, d, d + 0.024, -q * t)
        scaglia(SF, m, 6.52, 0, 1, 0.05, 0.09, d, 0.030)
        scaglia(SF, m, 6.415, 0, -1, 0.05, 0.09, d, 0.030)
    p2 = [(c - 0.60 * a / 0.66, -0.05), (c - 0.60 * a / 0.66, 0.03), (c - 0.17, 0.03), (c - 0.17, 0.075), (c + 0.17, 0.075), (c + 0.17, 0.03), (c + 0.60 * a / 0.66, 0.03), (c + 0.60 * a / 0.66, -0.05)]
    corsa(CO, p2, [(0.0, 6.60), (0.03, 6.62), (0.045, 6.655), (0.075, 6.67), (0.125, 6.75), (0.15, 6.765), (0.15, 6.80), (0.17, 6.81), (0.19, 6.85), (0.0, 6.87)], -0.06)
    fila(p2, 0.085, 0.058, lca.fogliolina(CF, 6.672, 6.755, 0.0, 0.045, 0.8, 0.012), 0.10)
    # frontone spezzato in due ricci, dado e vaso a baccelli
    for q in LAT:
        K = lambda x, z: (c + q * x, z)
        l = [K(0.72 * a / 0.66, 6.865), K(0.61 * a / 0.66, 6.93), K(0.52, 7.05), K(0.42, 7.19), K(0.31, 7.25), K(0.215, 7.225), K(0.19, 7.15), K(0.215, 7.09)]
        g = [K(0.25, 7.10), K(0.30, 7.13), K(0.345, 7.06), K(0.30, 6.865)]
        l = curva(l, 2) + g
        prisma(CO, l if q > 0 else l[::-1], -0.03, 0.115)
        nastro(CO, curva([K(0.74 * a / 0.66, 6.875), K(0.62 * a / 0.66, 6.94), K(0.53, 7.06), K(0.42, 7.21), K(0.30, 7.27), K(0.20, 7.235), K(0.175, 7.15), K(0.21, 7.085)], 3), 0.035, -0.02, 0.165)
        chiocciola(SF, *K(0.245, 7.155), 0.060, 0.08, 0.180, -q, 1.2, 0.36)
        chiocciola(SF, *K(0.50, 7.11), 0.040, 0.05, 0.150, q, 1.0, 0.36)
    box(CO, c - 0.145, c + 0.145, 6.86, 6.99, -0.03, 0.155)
    corsa(CO, [(c - 0.145, -0.03), (c - 0.145, 0.155), (c + 0.145, 0.155), (c + 0.145, -0.03)], [(0.0, 6.965), (0.03, 6.985), (0.035, 7.03), (0.0, 7.04)], -0.12)
    vaso(c, 7.03, 0.07)
    # sotto: tre grappoli, due uccelli, i drappi
    box(GN, c - h + 0.03, c + h - 0.03, 3.09, 3.475, -0.03, 0.036)
    for x in (-0.62 * a / 0.66, 0.0, 0.62 * a / 0.66):
        posa(SF, D["grappolo"], c + x, 3.48, 0.035, 0.98)
    for q in LAT:
        posa(SF, D["uccello"], c + q * 0.30, 3.33, 0.04, 0.92, -q)
        nastro(SF, curva([(c + q * 0.55, 3.45), (c + q * 0.42, 3.34), (c + q * 0.28, 3.29), (c + q * 0.16, 3.34)], 3), [0.03 + 0.035 * math.sin(math.pi * k / 9) for k in range(10)], 0.02, 0.085)
    # da lontano
    n = 9
    est = [(c - h, 3.56), (c - h, 6.21), (c + h, 6.21), (c + h, 3.56)]
    for k, (p, q) in enumerate(zip(est, est[1:])):
        x0, x1, z0_, z1_ = min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])
        lontana(CO, rett(x0, x1, z1_ - 0.05, 6.23) if k == 1 else rett(*((x0, x0 + 0.19) if k == 0 else (x1 - 0.19, x1)), z0_, z1_), -0.02, 0.045)
    t = [(c + (r + 0.12) * math.cos(math.pi * k / n), zs + (r + 0.12) * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for q in LAT:                                          # i due angoli pieni sopra l'arco
        m = [(c + q * (h - 0.05), zs)] + [(x, z) for x, z in (t if q > 0 else t[::-1])[:n // 2 + 1]] + [(c + q * 0.05, 6.21), (c + q * (h - 0.05), 6.21)]
        lontana(SL, m if q < 0 else m, -0.02, 0.035, False)
    lontana(CO, rett(c - 0.75, c + 0.75, 6.75, 6.87), 0.0, 0.20)
    lontana(SL, rett(c - 0.52, c + 0.52, 6.33, 6.62), 0.0, 0.05, False)
    for q in LAT:
        m = [(c + q * x, z) for x, z in ((0.70, 6.87), (0.42, 7.21), (0.20, 7.23), (0.28, 6.87))]
        lontana(CO, m if q > 0 else m, 0.0, 0.15)
    lontana(SL, [(c + x, z) for x, z in ((-0.62, 3.12), (-0.45, 3.30), (0.0, 3.12), (0.45, 3.30), (0.62, 3.12), (0.70, 3.48), (-0.70, 3.48))], 0.0, 0.10)


def vaso(c, z, d, k=1.0):
    """vasetto a baccelli con la fiamma, in cima ai frontoni delle nicchie; alto 0,70."""
    d += 0.10
    lathe(CO, c, d, z, [(0.0, 0.075 * k), (0.03, 0.06 * k), (0.06, 0.05 * k), (0.12, 0.10 * k), (0.18, 0.12 * k), (0.21, 0.085 * k), (0.25, 0.12 * k), (0.30, 0.125 * k), (0.33, 0.08 * k), (0.37, 0.10 * k), (0.42, 0.175 * k), (0.445, 0.205 * k), (0.475, 0.20 * k), (0.485, 0.12 * k),
                       (0.525, 0.11 * k), (0.55, 0.135 * k), (0.57, 0.12 * k), (0.59, 0.07 * k), (0.63, 0.075 * k), (0.66, 0.05 * k), (0.70, 0.012 * k)], seg=14)
    for zz, r, m, g in ((0.145, 0.105, 8, 0.046), (0.275, 0.115, 8, 0.040), (0.455, 0.185, 12, 0.030)):
        for i in range(m):
            a = 2 * math.pi * i / m
            if math.cos(a) > -0.6:
                gira_su(c, d, a, lambda zz=zz, r=r, g=g: balla(SF, 0, z + zz, r * k, g * k, 5))
    lontano_tornito(CO, c, d, [(z, 0.07), (z + 0.15, 0.12), (z + 0.34, 0.09), (z + 0.46, 0.20), (z + 0.70, 0.02)], 6)


def riquadro_fascia(x0, x1):
    """fondo a sassolini con la cornicetta, fra i capitelli."""
    box(GN, x0, x1, 8.55, 9.225, -0.05, 0.022)
    anello(CF, rett(x0 + 0.05, x1 - 0.05, 8.60, 9.185), rett(x0 + 0.025, x1 - 0.025, 8.575, 9.21), [(0, 0.0), (0, 0.040), (1, 0.040), (1, 0.0)])
    corsa(CO, [(x0, 0.0), (x1, 0.0)], [(0.0, 9.22), (0.035, 9.225), (0.05, 9.25), (0.05, 9.275), (0.035, 9.30), (0.0, 9.31)], -0.05)


def fascia_rilievi(D):
    for s in LAT:
        riquadro_fascia(*tra(s, S1[1], S2[0]))
        c = s * 6.46
        for q in LAT:                                      # due tiare e due aste con le chiavi, incrociate
            posa(SF, D["tiara"], c + q * 0.275, 8.705, 0.035, 1.0)
            p0, p1 = (c - q * 0.52, 8.585, 0.045), (c + q * 0.50, 9.150, 0.060)
            tube(SF, p0, p1, 0.026, seg=6)
            for t in (0.05, 0.30, 0.72, 0.92):
                balla(SF, p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, 0.05 + 0.012 * t, 0.040, 6)
            for t in (0.86, 0.94):
                x, z = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
                nastro(SF, [(x, z), (x - q * 0.050, z + 0.085)], 0.030, 0.03, 0.085)
            nastro(SF, curva([(c + q * 0.05, 9.12), (c + q * 0.14, 9.17), (c + q * 0.22, 9.12), (c + q * 0.30, 9.10)], 3), 0.040, 0.02, 0.060)
            nastro(SF, curva([(c + q * 0.06, 8.86), (c + q * 0.03, 8.74), (c + q * 0.10, 8.66), (c + q * 0.05, 8.60)], 3), 0.045, 0.02, 0.070)
            for k in range(4):                             # drappi appesi agli angoli
                nastro(SF, curva([(c + q * 0.64, 9.10 - 0.02 * k), (c + q * (0.55 - 0.03 * k), 8.86 - 0.02 * k), (c + q * (0.36 - 0.05 * k), 8.74 - 0.012 * k)], 3), 0.030, 0.015, 0.045 + 0.012 * (k % 2))
            posa(SF, D["mostro"], c + q * 0.61, 9.19, 0.025, 0.98, -q)
        box(SF, c - 0.022, c + 0.022, 8.60, 9.23, 0.0, 0.055)
        balla(SF, c, 8.90, 0.075, 0.060, 7)
        lontana(SL, [(c + x, z) for x, z in ((-0.42, 8.62), (0.42, 8.62), (0.40, 9.02), (0.16, 9.06), (0.0, 8.82), (-0.16, 9.06), (-0.40, 9.02))], 0.0, 0.09)
        riquadro_fascia(*tra(s, 2.85, S1[0]))
        c = s * 3.56
        posa(SF, D["aquila"], c, 8.53, 0.025, 0.97)
        lontana(SL, [(c + x, z) for x, z in ((-0.52, 8.58), (-0.15, 8.75), (0.0, 8.54), (0.15, 8.75), (0.52, 8.58), (0.42, 9.02), (0.12, 8.98), (0.20, 9.20), (-0.20, 9.20), (-0.12, 8.98), (-0.42, 9.02))], 0.0, 0.08)
        for q in LAT:
            posa(SF, D["mostro"], c + q * 0.62, 9.17, 0.025, 0.95, -q)
        # corona, piume e nastro al centro
        c = s * 1.07
        posa(SF, D["corona"], c, 8.79, 0.020, 1.0)
        posa(SF, D["piume"], c - s * 0.10, 8.70, 0.030, 0.62, -s, giro=-0.3)
        posa(SF, D["piume"], c + s * 0.05, 8.80, 0.010, 0.90, -s, giro=0.35)
        nastro(SF, curva([(c + s * 0.42, 8.66), (c + s * 0.30, 8.72), (c + s * 0.10, 8.70), (c - s * 0.08, 8.76)], 3), 0.045, 0.02, 0.060)
        nastro(SF, curva([(c - s * 0.10, 8.76), (c - s * 0.26, 8.66), (c - s * 0.42, 8.68), (c - s * 0.52, 8.82), (c - s * 0.62, 8.80)], 3), 0.055, 0.02, 0.070)
        lontana(SL, [(c + x, z) for x, z in ((-0.30, 8.76), (0.30, 8.76), (0.36, 8.98), (0.20, 9.18), (0.0, 9.10), (-0.20, 9.18), (-0.36, 8.98))], 0.0, 0.10)
    riquadro_fascia(-1.74, 1.74)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        stella(0.09 + 0.31 * math.sin(a), 8.99 + 0.25 * math.cos(a), 0.022, 0.056)


# ---- portale -----------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.23
    box(BU, -1.3, 1.3, 0.3, 5.05, -0.78, -0.62)
    box(PO, -1.18, 1.18, SOGLIA - 0.02, 4.95, d - 0.07, d)
    anello(PO, rett(-1.05, 1.05, 0.62, 4.79), rett(-1.165, 1.165, SOGLIA, 4.91), [(0, d - 0.02), (0, d + 0.03), (0.3, d + 0.045), (0.8, d + 0.045), (1, d + 0.03), (1, d - 0.02)])
    for x in (-0.50, 0.50):                                # la portina, chiusa
        box(PO, x - 0.022, x + 0.022, 0.55, 2.66, d - 0.01, d + 0.035)
    box(PO, -0.522, 0.522, 2.62, 2.665, d - 0.01, d + 0.035)
    box(PO, -0.012, 0.012, 0.50, 2.62, d - 0.01, d + 0.018)
    lathe(PO, 0.10, d + 0.03, 1.52, [(-0.03, 0.012), (0.0, 0.028), (0.03, 0.012)], seg=8)
    for s in LAT:
        def G(pt, w=0.055, h=0.034):
            nastro(PO, curva([(s * x, z) for x, z in pt], 4), w, d - 0.01, d + h)
        def V(x, z, r, q, h=0.042, giri=1.5):
            chiocciola(PO, s * x, z, r, d - 0.01, d + h, s * q, giri, 0.26)
        for x, z, r, q in ((0.79, 0.98, 0.15, -1), (0.79, 1.42, 0.17, 1), (0.79, 1.92, 0.18, -1), (0.79, 2.42, 0.17, 1), (0.74, 2.96, 0.20, -1), (0.36, 2.95, 0.15, 1), (0.80, 3.48, 0.17, 1), (0.78, 4.44, 0.20, -1), (0.34, 4.55, 0.13, 1), (0.84, 3.92, 0.13, -1)):
            V(x, z, r, q)
        G([(0.94, 0.70), (0.62, 1.20), (0.96, 1.66), (0.61, 2.16), (0.96, 2.66), (0.94, 3.22), (0.62, 3.62), (0.96, 4.16), (0.60, 4.70)])
        G([(0.0, 2.74), (0.14, 2.86), (0.20, 3.08), (0.06, 3.18)])
        G([(0.10, 4.66), (0.20, 4.42), (0.50, 4.30)])
        for x, z, a, b in ((0.60, 2.72, 0.7, 0.7), (0.97, 3.20, -0.4, 0.9), (0.60, 3.16, 0.5, -0.8), (0.60, 4.18, -0.7, 0.6), (0.96, 4.70, -0.8, -0.4), (0.63, 1.68, 0.8, 0.5), (0.95, 1.18, -0.8, 0.5), (0.63, 0.74, 0.9, 0.3), (0.95, 2.18, -0.8, 0.4)):
            scaglia(PO, s * x, z, s * a, b, 0.09, 0.17, d, 0.036)
        nastro(PO, [(s * 0.27, 3.34), (s * 0.02, 3.86)], 0.055, d - 0.01, d + 0.045)       # il monogramma: A e M intrecciate
        nastro(PO, [(s * 0.23, 3.34), (s * 0.23, 3.82), (0.0, 3.50)], 0.050, d - 0.01, d + 0.040)
        for k in range(3):                                 # corona
            balla(PO, s * 0.115 * k, 4.20 - 0.012 * k * k, d + 0.02, 0.040, 6)
            nastro(PO, [(s * 0.105 * k, 4.02), (s * 0.115 * k, 4.17)], 0.028, d - 0.01, d + 0.035)
    box(PO, -0.17, 0.17, 3.50, 3.55, d - 0.01, d + 0.042)
    nastro(PO, curva([(-0.27, 4.02), (0.0, 3.97), (0.27, 4.02)], 4), 0.075, d - 0.01, d + 0.045)


def portale(D):
    for s in LAT:
        # stipite: dado in basso, pannelli a sassolini con le candelabre, capitellino di putti
        a, b = tra(s, 1.165, 1.64)
        c = (a + b) / 2
        x0, x1 = tra(s, 1.13, 1.70)
        box(CO, a, b, 0.0, 5.0, -0.78, 0.24)
        prisma(ZO, [(x0 - 0.02, 0.0), (x1 + 0.02, 0.0), (x1 + 0.02, 1.02), (x1 - 0.02, 1.14), (x1 - 0.05, 1.30), (x0 + 0.05, 1.30), (x0 + 0.02, 1.14), (x0 - 0.02, 1.02)], -0.2, 0.31)
        for z0, z1, cand in ((1.42, 2.02, 0), (2.68, 2.92, 0), (2.99, 4.33, 1), (4.38, 4.56, 2)):
            u, v = a + 0.055, b - 0.055
            box(GN if cand else CO, u, v, z0, z1, 0.0, 0.243)
            anello(CF, rett(u + 0.02, v - 0.02, z0 + 0.02, z1 - 0.02), rett(u - 0.012, v + 0.012, z0 - 0.012, z1 + 0.012), [(0, 0.22), (0, 0.262), (1, 0.262), (1, 0.22)])
        posa(SF, D["candelabra"], c, 3.62, 0.24, 1.0, kz=0.95)
        anello(CF, rett(c - 0.08, c + 0.08, 3.12, 3.24), rett(c - 0.11, c + 0.11, 3.09, 3.27), [(0, 0.23), (0, 0.262), (1, 0.262), (1, 0.23)])
        for q in LAT:
            chiocciola(SF, c + q * 0.105, 3.30, 0.035, 0.24, 0.272, q, 1.0, 0.4)
            scaglia(SF, c + q * 0.075, 4.50, 0, -1, 0.07, 0.09, 0.24, 0.026)
        scaglia(SF, c, 4.47, 0, -1, 0.08, 0.13, 0.24, 0.032)
        pl = [(x0 + 0.03, -0.1), (x0 + 0.03, 0.24), (x1 - 0.03, 0.24), (x1 - 0.03, -0.1)]
        corsa(CO, pl, [(0.0, 2.02), (0.03, 2.04), (0.05, 2.13), (0.085, 2.17), (0.085, 2.25), (0.0, ZS)], -0.2)
        corsa(CO, pl, [(0.0, 2.52), (0.035, 2.54), (0.035, 2.60), (0.01, 2.66), (0.0, 2.67)], -0.2)
        corsa(CO, pl, [(0.0, 4.56), (0.025, 4.57), (0.05, 4.61), (0.05, 4.65), (0.0, 4.66)], -0.2)
        posa(SF, D["coppia"], c, 4.655, 0.215, 0.80, 1)
        lontana(SL, rett(a - 0.04, b + 0.04, 4.64, 4.95), 0.1, 0.36)
        lontana(SL, rett(c - 0.14, c + 0.14, 3.05, 4.30), 0.2, 0.255, False)
        x = s * 1.165                                      # strombo: fila di perle sullo spigolo del vano
        for i in range(48):
            perlina(x - s * 0.004, 0.70 + 0.081 * i, 0.235, 0.028)
    # architrave, fregio, cornice
    pl = [(-1.66, -0.1), (-1.66, 0.33), (-1.16, 0.33), (-1.16, 0.26), (1.16, 0.26), (1.16, 0.33), (1.66, 0.33), (1.66, -0.1)]
    box(CO, -1.66, 1.66, 4.90, 5.95, -0.3, 0.25)
    corsa(CO, pl, [(0.0, 4.90), (0.0, 4.915), (0.025, 4.93), (0.03, 4.985), (0.0, 5.0), (0.0, 5.075), (0.02, 5.08), (0.02, 5.115), (0.012, 5.12), (0.012, 5.195), (0.03, 5.20), (0.055, 5.265), (0.055, 5.285), (0.0, 5.29)], -0.12)
    fila(pl, 0.026, 0.062, lca.fogliolina(CF, 4.922, 4.988, 0.0, 0.026, 0.9, 0.01), 0.06)
    fila(pl, 0.018, 0.040, lca.perla(CF, 5.098, 0.017), 0.06)
    fila(pl, 0.030, 0.062, lca.fogliolina(CF, 5.205, 5.265, 0.0, 0.028, 0.9, 0.01), 0.06)
    box(SO, -1.60, 1.60, 5.285, 5.63, 0.0, 0.262)
    for k in range(3):
        posa(SF, D["corteo"], (-1.62 + 1.08 * k) * (1 if k != 1 else -1), 5.285, 0.255 if k == 1 else 0.262, 1.0, 1 if k != 1 else -1)
    lontana(SL, rett(-1.60, 1.60, 5.30, 5.60), 0.2, 0.30, False)
    corsa(CO, pl, [(-0.02, 5.60), (0.0, 5.61), (0.02, 5.63), (0.025, 5.645), (0.025, 5.735), (0.075, 5.74), (0.085, 5.755), (0.125, 5.83), (0.135, 5.85), (0.20, 5.852), (0.20, 5.905), (0.215, 5.91), (0.235, 5.94), (0.0, 5.95)], -0.12)
    lsi.dentelli(CF, pl, 5.65, 5.73, 0.025, 0.075, 0.070, 0.06)
    ovoli(pl, 0.085, 5.752, 5.835, 0.066, 0.042)
    timpano(D)


def timpano(D):
    n, r, zc = 30, 2.059, 5.11
    a = math.asin(1.885 / r)
    linea = [(r * math.sin(t), zc + r * math.cos(t)) for t in (-a + 2 * a * k / n for k in range(n + 1))]
    p = [(-0.40, 0.0), (-0.38, 0.13), (-0.355, 0.15), (-0.275, 0.15), (-0.27, 0.20), (-0.19, 0.25), (-0.18, 0.27), (-0.115, 0.315), (-0.11, 0.42), (-0.045, 0.425), (-0.035, 0.45), (-0.01, 0.50), (0.0, 0.50)]
    sagoma(CO, linea, p, 0.0, -0.1)
    sagoma(SP, linea, [(-0.012, 0.495), (0.004, 0.504), (0.014, 0.45), (0.014, 0.05)], 0.0, -0.1)
    dentelli_su(linea, -0.355, -0.28, 0.10, 0.20, 0.078)
    for x, z, tx, tz in lgr.in_fila(linea, 0.066):         # ovoli e foglie
        uovo(x + tz * 0.225, z - tx * 0.225, tx, tz, 0.064, 0.068, 0.225, 0.040)
    for x, z, tx, tz in lgr.in_fila(linea, 0.070):
        scaglia(CF, x + tz * 0.145, z - tx * 0.145, tz, -tx, 0.058, 0.066, 0.30, 0.030)
    m = [(x * 0.80, zc + (z - zc) * 0.80) for x, z in linea]
    prisma(MU, [p_ for p_ in m[::-1] if p_[1] > 5.95] + [(-1.36, 5.93), (1.36, 5.93)], -0.1, 0.09)
    posa(SF, D["barca"], 0.0, 6.44, 0.16, 0.98)
    lontana(SL, [(-0.85, 6.72), (-0.45, 6.33), (0.0, 6.22), (0.45, 6.33), (0.85, 6.72), (0.40, 6.78), (0.0, 6.62), (-0.40, 6.78)], 0.08, 0.30)
    # dado con i girali, Madonna e le due donne sedute
    prisma(CO, [(-0.52, 7.0), (0.52, 7.0), (0.44, 7.50), (-0.44, 7.50)], -0.1, 0.40)
    corsa(CO, [(-0.44, -0.05), (-0.44, 0.40), (0.44, 0.40), (0.44, -0.05)], [(0.0, 7.48), (0.02, 7.49), (0.04, 7.53), (0.055, 7.545), (0.055, 7.59), (0.0, 7.61)], -0.4)
    box(CO, -0.42, 0.42, 7.5, 7.605, -0.1, 0.38)
    for q in LAT:
        for x, z, g, v in ((0.12, 7.33, 0.065, 1), (0.28, 7.36, 0.060, -1), (0.13, 7.45, 0.040, -1), (0.36, 7.27, 0.040, 1)):
            chiocciola(SF, q * x, z, g, 0.39, 0.425, q * v, 1.3, 0.32)
        scaglia(SF, q * 0.05, 7.42, q * 0.4, 0.9, 0.05, 0.09, 0.40, 0.03)
    posa(SC, D["madonna"], -0.040, 7.600, 0.195)
    posa(SC, D["bambino"], -0.040, 7.600, 0.195)
    lontana(SC, [(x, z) for x, z in ((-0.33, 7.60), (0.18, 7.60), (0.30, 8.30), (0.60, 8.40), (0.62, 8.95), (0.42, 9.02), (0.25, 8.80), (0.27, 9.12), (0.10, 9.13), (-0.10, 8.75), (-0.34, 8.35))], 0.05, 0.38)
    for nome, cx, cz, d in (("madonna", -0.040, 7.600, 0.195), ("sx", -1.75 + 300 / 420, 8.20 - 480 / 420, 0.265), ("dx", 0.60 + 200 / 420, 8.20 - 440 / 420, 0.265)):
        if nome != "madonna":
            posa(SC, D["seduta_" + nome], cx, cz, d)
        t, x, z, e, k = D["testa_" + nome]
        posa(SC, t, cx + x, cz + z, d + e, k)
    lontana(SC, [(x, z) for x, z in ((-1.70, 6.65), (-1.35, 6.78), (-0.72, 7.10), (-0.85, 7.45), (-0.66, 7.60), (-0.68, 7.86), (-0.95, 7.98), (-1.12, 8.00), (-1.36, 7.65), (-1.74, 7.35))], 0.10, 0.42)
    lontana(SC, [(x, z) for x, z in ((0.78, 7.15), (1.45, 6.85), (1.62, 6.78), (1.70, 7.20), (1.48, 7.35), (1.42, 7.70), (1.36, 7.90), (1.02, 7.98), (0.80, 7.65))], 0.10, 0.42)


# ---- ornati del piano alto ---------------------------------------------------------------------------------------------------------
def ornati_alti(D):
    d = UD
    # finestrone: cornice di foglie, spalle con le foglie arricciate, cascate di frutta
    fin = [(-0.79, 12.76), (-0.79, 15.12)] + [(-0.79 * math.cos(t), 15.12 + 0.44 * math.sin(t)) for t in (math.pi * k / 12 for k in range(1, 12))] + [(0.79, 15.12), (0.79, 12.76)]
    fuo = [(-0.94, 12.76), (-0.94, 15.17)] + [(-0.94 * math.cos(t), 15.17 + 0.55 * math.sin(t)) for t in (math.pi * k / 12 for k in range(1, 12))] + [(0.94, 15.17), (0.94, 12.76)]
    aperto(CO, fin, fuo, [(0, DN - 0.02), (0, d + 0.04), (0.2, d + 0.06), (0.9, d + 0.075), (1, d + 0.05), (1, d - 0.05)])
    mez = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(fin, fuo)]
    lca.lungo(SF, mez, 0.075, 0.095, 0.085, d + 0.06, 0.036)
    lca.lungo(SP, [((a[0] * 0.1 + b[0] * 0.9), a[1] * 0.1 + b[1] * 0.9 + 0.035) for a, b in zip(fin[2:13], fuo[2:13])], 0.13, 0.11, 0.13, d + 0.05, 0.05)
    corsa(CO, [(-1.00, d), (1.00, d)], [(0.0, 12.64), (0.03, 12.66), (0.06, 12.71), (0.09, 12.73), (0.09, 12.785), (0.0, 12.80)], -0.15)
    fila([(-0.98, d), (0.98, d)], 0.06, 0.055, lca.fogliolina(SP, 12.735, 12.795, 0.02, 0.05, 0.9, 0.01))
    for s in LAT:
        for k in range(5):
            posa(SF, D["cascata"], s * 1.07, 15.20 - 0.485 * k, d, 1.05, s if k % 2 else -s)
        lontana(SL, rett(*tra(s, 0.97, 1.17), 12.80, 15.25), d - 0.05, d + 0.08)
        lontana(CO, rett(*tra(s, 0.79, 0.94), 12.76, 15.20), d - 0.25, d + 0.07)
        for x, z, r, v in ((1.03, 15.36, 0.085, -1), (0.98, 15.22, 0.060, 1), (0.98, 12.88, 0.065, 1), (1.05, 12.99, 0.060, -1), (0.76, 15.44, 0.070, 1)):
            chiocciola(SP if z > 15.3 else SF, s * x, z, r, d - 0.02, d + 0.085, s * v, 1.3, 0.34)
        # grembiule: grandi volute, palmette sulle mensoline
        x = s * 0.30
        prisma(CO, giro(x, 12.42, 0.205, 0.225, 18), d - 0.02, d + 0.10)
        chiocciola(CO, x, 12.42, 0.200, d + 0.05, d + 0.165, s, 1.7, 0.26)
        nastro(CO, curva([(s * 0.03, 12.14), (s * 0.10, 12.28), (s * 0.24, 12.27), (s * 0.31, 12.17), (s * 0.24, 12.10)], 4), 0.045, d - 0.02, d + 0.10)
        c = s * 0.80
        prisma(CO, [(c - 0.055, 12.03), (c + 0.055, 12.03), (c + 0.10, 12.16), (c - 0.10, 12.16)], d - 0.02, d + 0.11)
        for k in range(-2, 3):
            scaglia(SF, c + 0.055 * k, 12.27 - 0.010 * abs(k), 0.22 * k, 1.0, 0.085, 0.23, d + 0.03, 0.075)
        for q in LAT:
            nastro(CO, curva([(c + q * 0.03, 12.42), (c + q * 0.12, 12.50), (c + q * 0.24, 12.48), (c + q * 0.31, 12.38), (c + q * 0.26, 12.32)], 4), 0.070, d - 0.02, d + 0.09)
            chiocciola(SF, c + q * 0.115, 12.60, 0.055, d - 0.01, d + 0.07, -q, 1.2, 0.36)
        lontana(CO, [(c - 0.10, 12.05), (c + 0.10, 12.05), (c + 0.30, 12.45), (c + 0.15, 12.64), (c - 0.15, 12.64), (c - 0.30, 12.45)], d - 0.05, d + 0.09)
        vano(D, s)
        ionico(D, s)
        # corona di foglie della colonna interrotta
        x = s * XA
        lathe(CO, x, DA, 0.0, [(12.42, RA[0] - 0.03), (12.43, RA[0] + 0.02), (12.47, RA[0] + 0.045), (12.51, RA[0] + 0.02), (12.60, RA[0] + 0.025), (12.74, RA[0] + 0.065), (12.80, RA[0] + 0.095), (12.86, RA[0] + 0.095), (12.90, RA[0] - 0.03)], seg=20)
        for k in range(14):
            a = 2 * math.pi * k / 14
            if math.cos(a) > -0.5:
                gira_su(x, DA, a, lambda: posa(SF, D["foglia"], 0, 12.50, RA[0] + 0.01, 0.150, 1, kz=0.30))
            gira_su(x, DA, a, lambda: scaglia(SP, 0, 12.83, 0, 1, 0.12, 0.09, RA[0] + 0.085, 0.03))
        lontano_tornito(SL, x, DA, [(12.42, RA[0]), (12.55, RA[0] + 0.05), (12.86, RA[0] + 0.11), (12.90, RA[0])], 9)
    posa(SF, D["maschera"], 0.0, 12.46, d + 0.03, 1.10)
    for k in range(-2, 3):
        scaglia(SF, 0.035 * k, 12.63 - 0.008 * k * k, 0.12 * k, 1.0, 0.055, 0.12, d + 0.05, 0.05)
    lontana(CO, [(-0.48, 12.25), (0.48, 12.25), (0.48, 12.62), (-0.48, 12.62)], d - 0.05, d + 0.09)


def vano(D, s):
    """riquadro cieco del piano alto: cornice di foglie, cascate ai lati, volute e festoni sotto, col putto sulla mensolina."""
    d, (x0, x1) = UD, tra(s, 2.94, 3.92)
    c = (x0 + x1) / 2
    aperto(CO, [(x0, 12.90), (x0, 14.79), (x1, 14.79), (x1, 12.90)], [(x0 - 0.12, 12.90), (x0 - 0.12, 14.91), (x1 + 0.12, 14.91), (x1 + 0.12, 12.90)], [(0, d - 0.05), (0, d + 0.035), (0.2, d + 0.055), (0.9, d + 0.065), (1, d + 0.04), (1, d - 0.05)])
    lca.lungo(SF, [(x0 - 0.065, 12.92), (x0 - 0.065, 14.79)], 0.070, 0.080, 0.080, d + 0.05, 0.034)
    lca.lungo(SF, [(x1 + 0.065, 12.92), (x1 + 0.065, 14.79)], 0.070, 0.080, 0.080, d + 0.05, 0.034)
    lca.lungo(SP, [(x0 - 0.10, 14.86), (x1 + 0.10, 14.86)], 0.070, 0.080, 0.080, d + 0.05, 0.034)
    for k in range(7):                                     # cresta rovinata di foglie e riccioli
        chiocciola(SP, x0 - 0.06 + (x1 - x0 + 0.12) * k / 6, 14.955 + 0.02 * (k % 2), 0.060, d - 0.05, d + 0.06, 1 if k % 2 else -1, 1.1, 0.40)
    corsa(CO, [(x0 - 0.16, d), (x1 + 0.16, d)], [(0.0, 12.80), (0.03, 12.81), (0.06, 12.86), (0.085, 12.875), (0.085, 12.925), (0.0, 12.94)], -0.15)
    for q in LAT:
        x = c + q * (0.49 + 0.19)
        for k in range(3):
            posa(SF, D["cascata"], x, 14.62 - 0.48 * k, d, 0.95, q if k % 2 else -q)
        for z, r, v in ((14.74, 0.065, 1), (14.86, 0.060, -1), (13.10, 0.060, 1), (12.98, 0.060, -1)):
            chiocciola(SP if z > 14.8 else SF, x, z, r, d - 0.02, d + 0.08, q * v, 1.2, 0.36)
        lontana(SL, rett(x - 0.09, x + 0.09, 13.0, 14.80), d - 0.05, d + 0.075)
        lontana(CO, rett(c + q * 0.55 - 0.06, c + q * 0.55 + 0.06, 12.9, 14.91), d - 0.05, d + 0.06)
        x = c + q * 0.52                                   # voluta tonda col mazzetto appeso
        prisma(CO, giro(x, 12.615, 0.185, 0.160, 18), d - 0.02, d + 0.13)
        chiocciola(CO, x, 12.615, 0.165, d + 0.05, d + 0.175, q, 1.6, 0.24)
        posa(SF, D["grappolo"], x, 12.56, d + 0.12, 1.15)
        lsi.festone(D, SF, *sorted((c + q * 0.10, c + q * 0.47)), 12.60, 0.10, d + 0.02, 0.062, 5, 6)
        lontana(CO, giro(x, 12.60, 0.19, 0.19, 7), d - 0.05, d + 0.13)
    posa(SF, D["putto_vano"], c + s * 0.0, 12.30, d + 0.05, 0.93, 1)
    prisma(CO, [(c - 0.045, 12.03), (c + 0.045, 12.03), (c + 0.095, 12.20), (c + 0.105, 12.315), (c - 0.105, 12.315), (c - 0.095, 12.20)], d - 0.02, d + 0.14)
    lontana(SL, [(c - 0.10, 12.05), (c + 0.10, 12.05), (c + 0.45, 12.45), (c + 0.10, 12.90), (c - 0.10, 12.90), (c - 0.45, 12.45)], d - 0.05, d + 0.12)


def ionico(D, s):
    """la fascia con le volute a metà delle lesene di sopra."""
    x0, x1 = tra(s, 4.36, 5.22)
    c, d = (x0 + x1) / 2, -0.015
    box(CO, x0 + 0.06, x1 - 0.06, 12.86, 13.10, d - 0.3, d + 0.03)
    corsa(SP, [(x0 + 0.08, d - 0.1), (x0 + 0.08, d + 0.03), (x1 - 0.08, d + 0.03), (x1 - 0.08, d - 0.1)], [(0.0, 13.08), (0.04, 13.09), (0.06, 13.13), (0.0, 13.15)], -0.1)
    for q in LAT:
        x = c + q * 0.37
        prisma(CO, giro(x, 12.93, 0.150, 0.155, 16), d - 0.12, d + 0.09)
        chiocciola(CO, x, 12.93, 0.145, d + 0.04, d + 0.135, q, 1.6, 0.25)
        scaglia(SF, x - q * 0.02, 12.76, -q * 0.3, -1, 0.17, 0.20, d + 0.02, 0.06)
        nastro(SF, curva([(c + q * 0.03, 13.02), (c + q * 0.13, 13.03), (c + q * 0.19, 12.93), (c + q * 0.13, 12.82), (c + q * 0.05, 12.80), (c + q * 0.04, 12.72)], 4), [0.045 + 0.05 * math.sin(math.pi * k / 20) for k in range(21)], d - 0.02, d + 0.075)
        balla(SF, c + q * 0.10, 12.90, d + 0.05, 0.040, 6)
    lontana(SL, rett(x0 - 0.05, x1 + 0.05, 12.76, 13.14), d - 0.1, d + 0.09)


def volute_laterali(D):
    """le due grandi volute che legano il piano alto ai fianchi, col pilastrino e la chiocciola."""
    for s in LAT:
        K = lambda x, z: (s * x, z)
        d0, d1 = -0.75, -0.04
        box(MU, *tra(s, 5.35, 7.30), 10.5, 11.52, d0, d1 - 0.02)
        corsa(CO, [(tra(s, 5.42, 7.32)[0], d1 - 0.02), (tra(s, 5.42, 7.32)[1], d1 - 0.02)], [(0.0, 11.42), (0.04, 11.43), (0.05, 11.50), (0.0, 11.54)], -0.3)
        filo = curva([K(5.80, 12.62), K(5.62, 12.62), K(5.48, 12.32), K(5.58, 12.02), K(5.90, 11.80), K(6.40, 11.73), K(6.90, 11.78), K(7.30, 11.92)], 5)
        n = len(filo)
        nastro(CO, filo, [0.10 + 0.27 * min(1.0, i / 9) for i in range(n)], d0, d1)
        nastro(CO, filo, [0.05 + 0.13 * min(1.0, i / 9) for i in range(n)], d0, d1 + 0.045)
        nastro(SP, [(x + (0.0 if i < 8 else 0.0), z + (0.02 if i < 9 else 0.175)) for i, (x, z) in enumerate(filo)][9:], 0.045, d0 - 0.02, d1 + 0.03)
        prisma(SP, giro(*K(5.75, 12.62), 0.115, 0.105, 12), d0 - 0.02, d1 + 0.05)
        # pilastrino, cimasa in salita, grande chiocciola, orecchietta
        box(CO, *tra(s, 7.32, 8.14), 10.5, 11.46, -0.62, 0.0)
        box(CO, *tra(s, 7.36, 8.10), 11.4, 12.50, -0.66, -0.02)
        p = [(tra(s, 7.36, 8.10)[0], -0.66), (tra(s, 7.36, 8.10)[0], -0.02), (tra(s, 7.36, 8.10)[1], -0.02), (tra(s, 7.36, 8.10)[1], -0.66)]
        corsa(CO, p, [(0.0, 12.38), (0.02, 12.40), (0.05, 12.44), (0.13, 12.50), (0.14, 12.54), (0.20, 12.56), (0.0, 12.58)], -0.3)
        corsa(SP, p, [(0.0, 12.55), (0.21, 12.555), (0.25, 12.60), (0.26, 12.69), (0.0, 12.72)], -0.3)
        x, z = K(7.80, 11.88)
        prisma(CO, giro(x, z, 0.44, 0.42, 26), -0.60, 0.03)
        chiocciola(CO, x, z, 0.40, 0.0, 0.10, s, 1.5, 0.25)
        prisma(CO, giro(x + s * 0.02, z - 0.02, 0.13, 0.15, 14), 0.0, 0.10)
        prisma(CO, giro(*K(8.27, 11.98), 0.075, 0.13, 10), -0.45, -0.02)
        for a, r in ((0.12, 0.075), (0.30, 0.085)):
            chiocciola(SF, s * (7.42 + a * 1.6), 12.32, r, -0.05, 0.05, s if a > 0.2 else -s, 1.0, 0.42)
        nastro(CO, curva([K(7.02, 11.98), K(7.12, 12.20), K(7.26, 12.40), K(7.36, 12.48)], 4), 0.10, -0.55, -0.06)


# ---- tutto insieme -----------------------------------------------------------------------------------------------------------------
def grana(seme=5, n=256, lato=19):
    """fondo a sassolini dei rilievi: palline chiare quasi in fila, coi vuoti appena più scuri."""
    rng = np.random.default_rng(seme)
    c = (np.stack(np.meshgrid(np.arange(lato), np.arange(lato)), -1).reshape(-1, 2) + 0.5 + rng.uniform(-0.24, 0.24, (lato * lato, 2))) * n / lato
    y, x = np.mgrid[0:n, 0:n]
    d = np.full((n, n), 1e9)
    for a, b in c:
        dx, dy = np.abs(x - a), np.abs(y - b)
        d = np.minimum(d, np.hypot(np.minimum(dx, n - dx), np.minimum(dy, n - dy)))
    k = np.sqrt(np.clip(1 - (d / (0.60 * n / lato)) ** 2, 0, 1))
    return salva(GN, np.clip(np.array(kit.COLORS[GN]) * (0.70 + 0.42 * k + rng.uniform(-0.03, 0.03, (n, n)))[..., None], 0, 1), FILE)


def vetrata(n=256):
    """il finestrone: vetri azzurri coi piombi, fregio verde scuro ai bordi, monogramma, corona e tondo con l'alberello (disegni semplificati)."""
    t, q = np.ones((n, n, 3)) * np.array(kit.COLORS[VE]), 3.2
    a, b = np.meshgrid((np.arange(n) + 0.5) / n * q, (np.arange(n) + 0.5) / n * q)
    x = (a + q / 2) % q - q / 2                            # metri dall'asse
    z = b + 4 * q                                          # quota: da 12,8 a 16
    t *= (1 + 0.05 * nuvole(np.random.default_rng(3), n, 8))[..., None]
    cupo, chiaro, piombo = np.array((0.36, 0.43, 0.43)), np.array((0.68, 0.74, 0.74)), np.array((0.46, 0.54, 0.58))
    onda = 0.62 + 0.075 * np.sin(z * 13) + 0.03 * np.sin(z * 31)
    t[np.abs(x) > onda] = cupo
    t[(np.abs(x) > onda + 0.05) & (np.sin(z * 26 + 2 * np.sign(x)) > 0.2)] = (0.44, 0.47, 0.38)
    t[(z > 15.02) & (np.abs(np.sin(9 * np.arctan2(x, z - 14.75))) > 0.35)] = cupo * 1.18
    for zc, r, col in ((13.14, 0.235, piombo), (13.14, 0.205, chiaro)):
        t[np.hypot(x, z - zc) < r] = col
    albero = (np.hypot(x * 0.9, z - 13.20) < 0.11) & (np.sin(x * 90) * np.sin(z * 80) > -0.3) | (np.abs(x) < 0.013) & (np.abs(z - 13.06) < 0.09)
    t[albero] = piombo
    for s in LAT:                                          # monogramma e corona
        t[np.abs((x - s * 0.15) + s * (z - 14.10) * 0.55) + 9 * (np.abs(z - 14.10) > 0.17) < 0.014] = piombo
        t[(np.abs(x - s * 0.10) < 0.012) & (np.abs(z - 14.55) < 0.09)] = piombo
    t[(np.abs(z - 14.45) < 0.014) & (np.abs(x) < 0.17)] = piombo
    t[((z * 2.5) % 1 < 0.035) & (np.abs(x) < onda) & (np.abs(x) > 0.25)] = piombo * 1.25
    return salva(VE, np.clip(t, 0, 1), FILE)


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
    zoccolo()
    ordine_basso(D)
    capitelli(D)
    nicchie(D)
    fascia_rilievi(D)
    trabeazione()
    lettere(D)
    porta()
    portale(D)
    ordine_alto(D)
    ornati_alti(D)
    volute_laterali(D)
    scalini()
    corpi()
    masse()
    for m in (LS, SL, BU, OM, PO, SC):                     # materiali usati solo da lontano: un sassolino murato li fa esistere
        box(m, -0.02, 0.02, 8.0, 8.04, -0.5, -0.46)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((MU, LE, ZO, NI, LA, TE, TT, GR, GB, VT, VE, GN, GG))
    ob["lod1_via"] = ",".join((LI, SO, CF, SF, OM))        # al loro posto le sagome semplici messe con lontana()
    if not bozza:
        # chi guarda dalla via vede anche il sotto di nicchie e cornici
        piazza = [(x, -5 - d, z) for x, d, z in ((0, 7, 1.7), (-5, 6, 1.7), (5, 6, 1.7), (-10, 10, 1.7), (9, 9, 1.7), (0, 14, 1.7), (-5, 9, 11), (5, 9, 11))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=piazza))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1663, {
        SC: r(0.08), SF: r(0.08), CO: r(0.10), CF: r(0.08), LI: r(0.09), SO: r(0.09), SP: r(0.26, 0.05), OM: r(0.05, 0.0), PO: r(0.13, 0.012), LG: r(0.10, 0.004), VT: r(0.07, 0.0), GR: r(0.09, 0.01), GB: r(0.08, 0.01),
        TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.08), TT: ("conci", 128, 6, 6, 0.06, 0.88, 0.10), BU: r(0.05, 0.0), NI: ("conci", 128, 5, 3, 0.05, 0.88, 0.08)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, larghi, var, macchie, buchi, giunto, seme in ((MU, 14, 36, 0.026, 0.055, 160, 0.91, 4), (LE, 14, 40, 0.024, 0.06, 100, 0.93, 6), (ZO, 7, 60, 0.050, 0.13, 900, 0.84, 7), (LA, 17, 34, 0.030, 0.075, 260, 0.91, 9),
                                                                  (GG, 14, 36, 0.030, 0.10, 400, 0.93, 11)):
        img[nome] = soleto.conci(nome, corsi, larghi, var, macchie, buchi, giunto, seme)
    img[GN], img[VE] = grana(), vetrata()
    img.update(lsc.tinte_lontane())
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
