"""
Chiesa di Sant'Antonio da Padova a Nardò, piazza Sant'Antonio: facciata chiara e gialla a due ordini di lesene ioniche, portale a colonnine
col cartiglio rosato, tondo con la croce, finestrone, fastigio a volute con due obelischi; a destra il muro a volute col vaso, a sinistra la
prima campata del convento; dietro, la navata col tetto a due falde e il coro col campanile a vela.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/nardo_santantonio.blend --python Modelli/nardo_santantonio.py [-- bozza]
    blender -b Modelli/nardo_santantonio.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite e ortofoto di più anni (Tools/sorgenti/nardo_santantonio/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo a destra di chi guarda), d verso chi guarda (0 = filo del muro), z dal sagrato.
L'origine del modello è sull'asse, 5 m dietro la facciata.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import nardo_teatro as teatro  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, corona_disco, giro, scaglia, tra  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, curva, lastra, nastro, posa, scolpisci, scosta, solido, su_faccia  # noqa: E402
from soleto_assunta import arco_vano  # noqa: E402

kit.P = _P                                                 # le altre ricette alzano il piano di terra: qui no
ID = "nardo_santantonio"
N, FILE = "nsa_", "nardo_sa_"
MU, FR, LE, CO, SC, SF, SP, PA, CA, SB, PO, LG, VT, FE, FI, GR, LA, CV, TE, TT, BR, BU, VD, ER, PT, LU, MR, BI, TC = (N + n for n in (
    "muro", "fregio", "lesene", "cornici", "scolpito", "scolpito_fine", "sporco", "pannelli", "cartiglio", "stipiti", "porta", "infisso", "vetro", "ferro", "ferro_fine", "sagrato",
    "fianchi", "convento", "coppi", "terrazza", "bronzo", "buio", "palme", "erba", "pietra_vecchia", "luce", "marrone", "bianco", "vasi"))
kit.COLORS.update({
    MU: (0.885, 0.815, 0.685), FR: (0.885, 0.755, 0.56), LE: (0.90, 0.845, 0.735), CO: (0.875, 0.815, 0.70), SC: (0.885, 0.83, 0.72), SF: (0.885, 0.83, 0.72), SP: (0.53, 0.49, 0.40), PA: (0.815, 0.72, 0.60),
    CA: (0.875, 0.765, 0.64), SB: (0.78, 0.68, 0.51), PO: (0.085, 0.16, 0.125), LG: (0.21, 0.095, 0.07), VT: (0.20, 0.26, 0.32), FE: (0.15, 0.165, 0.165), FI: (0.15, 0.165, 0.165), GR: (0.70, 0.64, 0.54),
    LA: (0.77, 0.70, 0.59), CV: (0.735, 0.695, 0.615), TE: (0.66, 0.44, 0.31), TT: (0.60, 0.57, 0.51), BR: (0.17, 0.225, 0.18), BU: (0.05, 0.05, 0.055), VD: (0.17, 0.27, 0.10), ER: (0.24, 0.33, 0.12),
    PT: (0.66, 0.56, 0.42), LU: (0.93, 0.90, 0.80), MR: (0.34, 0.145, 0.07), BI: (0.88, 0.88, 0.86), TC: (0.70, 0.62, 0.50)})
kit.TILE.update({MU: 5.0, FR: 2.4, LE: 4.0, CO: 2.0, SC: 1.6, SF: 1.6, SP: 1.6, PA: 1.5, CA: 1.6, SB: 1.2, PO: 1.4, LG: 1.0, VT: 1.0, FE: 1.0, FI: 1.0, GR: 2.4, LA: 5.0, CV: 5.0, TE: 2.4, TT: 4.0, BR: 1.2, BU: 1.0, VD: 1.0,
                 ER: 2.0, PT: 2.4, LU: 1.0, MR: 1.0, BI: 1.0, TC: 1.4})
A, B = (-8.62, -5.0), (8.62, -5.0)
LAT = (1, -1)
teatro.GH, teatro.LU = FE, LU                              # le lanterne della piazza, con la ghisa di questa ricetta

# ---- pianta (x, d) di mezza facciata, dal centro in fuori ------------------------------------------------------------------------
BASSA = [(0.0, 0.0), (1.84, 0.0), (1.84, 0.15), (2.10, 0.15), (2.10, 0.30), (2.70, 0.30), (2.70, 0.15), (2.95, 0.15), (2.95, 0.0), (4.26, 0.0), (4.26, 0.09), (4.86, 0.09), (4.86, -0.25)]
ALTA = [(0.0, 0.0), (1.87, 0.0), (1.87, 0.10), (2.13, 0.10), (2.13, 0.20), (2.68, 0.20), (2.68, 0.10), (2.94, 0.10), (2.94, 0.0), (4.27, 0.0), (4.27, 0.10), (4.78, 0.10), (4.78, -0.25)]
XM = 5.10                                                  # mezza larghezza del muro
Z1, Z2 = 6.77, 11.95                                       # cime delle due cornici
PC, QC = 3.60, 3.56                                        # assi dei riquadri, in basso e in alto


@contextmanager
def piano(p, q, s=1):
    """piano di lavoro sulla faccia p -> q della pianta, con lo zero in mezzo; rende la mezza larghezza."""
    h, prima = su_faccia(p, q, s)
    yield h
    kit.frame[:] = prima


def due(m):
    """pianta intera da mezza."""
    return [(-x, d) for x, d in m[::-1] if x > 1e-6] + [p for p in m if p[0] > 1e-6]


def fascia(mat, punti, d0, d1, n=5):
    """nastro morbido a larghezza variabile: punti = [(x, z, larghezza)]."""
    c = curva([p[:2] for p in punti], n)
    w = []
    for (_, _, a), (_, _, b) in zip(punti, punti[1:]):
        w += [a + (b - a) * i / n for i in range(n)]
    nastro(mat, c, w + [punti[-1][2]], d0, d1)


# ---- ornati ----------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = scolpisci("nsa_rosa", q, 0.045, 90, 1)
    return D


def capitello(D, a, b, d, z0, z1, dietro=-0.2):
    """capitello composito di lesena: collarino, due giri di foglie, ovoli fra le volute, abaco incavato col fiore."""
    H, w, c = z1 - z0, b - a, (a + b) / 2
    corsa(LE, [(a, dietro), (a, d), (b, d), (b, dietro)], [(0.0, z0 - 0.07), (0.025, z0 - 0.055), (0.035, z0 - 0.03), (0.025, z0 - 0.005), (0.0, z0)], -0.1)
    prisma(SC, [(a + 0.01, z0 - 0.01), (b - 0.01, z0 - 0.01), (b + 0.02, z1 - 0.08 * H), (a - 0.02, z1 - 0.08 * H)], dietro, d + 0.012)
    for x in (c - w * 0.25, c + w * 0.25):
        posa(SF, D["foglia"], x, z0 + 0.01, d - 0.005, w * 0.52, 1, kz=0.40 * H)
    for x in (a + 0.04, c, b - 0.04):
        posa(SF, D["foglia"], x, z0 + 0.14 * H, d - 0.02, w * 0.46, 1, kz=0.50 * H)
    zv, r = z1 - 0.33 * H, 0.20 * H
    box(SC, a + 0.06, b - 0.06, zv - 0.03 * H, zv + 0.12 * H, d - 0.02, d + 0.045)
    for x in (c - w * 0.17, c, c + w * 0.17):
        balla(SF, x, zv + 0.03 * H, d + 0.045, 0.055 * H, 6)
    for q, x in ((-1, a), (1, b)):
        kit.add(SC, *corona_disco(x, zv, r * 0.96, d - 0.10, d + 0.055, 14))
        chiocciola(SF, x, zv, r, d + 0.02, d + 0.10, -q, 1.7, 0.32)
        nastro(SF, curva([(x - q * r * 0.1, zv + r * 0.95), (x - q * w * 0.22, z1 - 0.17 * H), (c + q * w * 0.06, z1 - 0.12 * H)], 3), 0.05, d, d + 0.06)
    e = 0.13 * H
    lastra(LE, [(a - e, dietro), (a - e, d + e), (a - 0.2 * e, d + e * 1.15), (c - w * 0.2, d + e * 0.6), (c + w * 0.2, d + e * 0.6), (b + 0.2 * e, d + e * 1.15), (b + e, d + e), (b + e, dietro)], z1 - 0.10 * H, z1)
    posa(SF, D["foglia"], c, z1 - 0.26 * H, d + 0.02, w * 0.36, 1, kz=0.27 * H)
    lontana(SC, [(a, z0), (b, z0), (b + 0.03, z0 + 0.5 * H), (b + r, z0 + 0.55 * H), (b + r, z1), (a - r, z1), (a - r, z0 + 0.55 * H), (a - 0.03, z0 + 0.5 * H)], dietro, d + 0.06)


def _piatto(p):
    """da un punto nello spazio alle coordinate (x, z) del prospetto."""
    cx, cy, ux, uy, _, _ = kit.frame
    return (p[0] - cx) * ux + (p[1] - cy) * uy, p[2]


def conchiglia(D, c, z0, z1, rx, d, n=11, foglie=4):
    """conchiglia a coste col piede a due riccioli, fra due rami di foglie."""
    h = z1 - z0
    zh = z0 + 0.24 * h
    orlo = lambda t: (c + rx * math.cos(t), z0 + 0.40 * h + 0.60 * h * math.sin(t))
    a0, a1 = -0.42, math.pi + 0.42
    tt = ((0.12, 0.40), (0.40, 0.72), (0.70, 1.0), (0.92, 0.90), (1.0, 0.45))
    for i in range(n):                                     # spicchi gonfi accostati, con l'orlo a ondine
        v = []
        for t, su in tt:
            for e in range(5):
                x, z = orlo(a0 + (a1 - a0) * (i + e / 4) / n)
                q = t * (1 - (0.07 if e in (0, 4) else 0.0) * (t > 0.95))
                v.append(kit.P(c + (x - c) * q, zh + (z - zh) * q, d + 0.085 * su * (0.45, 0.88, 1.0, 0.88, 0.45)[e]))
        f = [[5 * j + e, 5 * j + e + 1, 5 * j + e + 6, 5 * j + e + 5] for j in range(4) for e in range(4)]
        o = len(v)
        giu = [0, 5, 10, 15, 20, 21, 22, 23, 24, 19, 14, 9, 4, 3, 2, 1]
        v += [kit.P(*(lambda x, z: (x, z, d - 0.02))(*_piatto(v[k]))) for k in giu]
        m = len(giu)
        f += [[giu[k], giu[(k + 1) % m], o + (k + 1) % m, o + k] for k in range(m)] + [list(range(o, o + m))]
        kit.add(SC if n > 11 else SF, v, f)
    for s in LAT:
        chiocciola(SF, c + s * 0.22 * rx, zh + 0.02, 0.17 * rx, d, d + 0.10, -s, 1.4, 0.38)
        fascia(SF, [(c + s * 0.05, z0 + 0.12 * h, 0.05), (c + s * 0.42 * rx, z0 + 0.02 * h, 0.08), (c + s * 0.88 * rx, z0 + 0.12 * h, 0.07), (c + s * 1.02 * rx, z0 + 0.34 * h, 0.04)], d - 0.01, d + 0.07, 3)
        for k in range(foglie):                            # il ramo di foglie che sale di fianco
            t = k / max(1, foglie - 1)
            posa(SF, D["foglia"], c + s * rx * (1.10 + 0.12 * math.sin(math.pi * t)), z0 + h * (0.10 + 0.58 * t), d - 0.005, 0.24 * h, 1, kz=0.29 * h, giro=-s * (0.95 - 0.55 * t))
    lontana(SC, [orlo(t) for t in (a0 + (a1 - a0) * k / 8 for k in range(9))] + [(c + 0.3 * rx, z0), (c - 0.3 * rx, z0)][::-1], d - 0.02, d + 0.05)


def mistilineo(c, h, a, z0, zs, zt, z1, n=5):
    """contorno del riquadro: mezza larghezza h, a = mezza larghezza in cima, angoli incavati a quarto di cerchio."""
    p = [(c - a, z0), (c + a, z0)]
    for cx, cz, t0 in ((c + h, z0, math.pi), (c + h, z1, 1.5 * math.pi), (c - h, z1, 0.0), (c - h, z0, 0.5 * math.pi)):
        rz = zs - z0 if cz == z0 else z1 - zt
        q = [(cx + (h - a) * math.cos(t0 - math.pi / 2 * k / n), cz + rz * math.sin(t0 - math.pi / 2 * k / n)) for k in range(n + 1)]
        p += q
    return p[1:2] + p[3:-1] + p[:1]


def riquadro(c, alto):
    if alto:
        d, f = mistilineo(c, 0.48, 0.23, 7.99, 8.21, 10.02, 10.27), mistilineo(c, 0.63, 0.33, 7.82, 8.10, 10.12, 10.36)
    else:
        d, f = mistilineo(c, 0.47, 0.19, 1.76, 2.00, 3.88, 4.12), mistilineo(c, 0.63, 0.31, 1.59, 1.88, 3.98, 4.21)
    prisma(PA, d, -0.05, 0.006)
    anello(LE, d, f, [(0, -0.03), (0, 0.030), (0.16, 0.036), (0.22, 0.020), (0.80, 0.020), (0.86, 0.034), (1, 0.030), (1, -0.03)])


# ---- muro e ordini ---------------------------------------------------------------------------------------------------------------
PORTA = rett(-0.88, 0.88, 0.17, 3.57)


def vano_alto(w, zs, a, za, z0=6.60, n=14):
    """finestrone: spalle diritte a zs, poi l'arco ribassato largo a fino a za."""
    return [(-w, z0), (w, z0), (w, zs)] + [(a * math.cos(math.pi * k / n), zs + (za - zs) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-w, zs)]


def muro():
    solido(MU, rett(-XM, XM, -0.4, 6.60), [(PORTA, None)], -0.55, 0.0)
    f = vano_alto(0.70, 9.60, 0.50, 9.92)
    solido(MU, [(-XM, 6.50), (XM, 6.50), (XM, 12.02), (-XM, 12.02)], [(f, None)], -0.55, 0.0)
    for s in LAT:
        for a, b in ((0.0, 1.84), (2.95, 4.26)):           # il fregio giallo fra una lesena e l'altra
            box(FR, *tra(s, a, b), 5.95, 6.36, -0.1, 0.006)
            box(FR, *tra(s, a, b), 11.26, 11.58, -0.1, 0.006)


def lesene(D):
    for s in LAT:
        for (a, b, d, cap), z in (((1.84, 2.95, 0.15, 0), 0), ((2.10, 2.70, 0.30, 1), 0), ((4.26, 4.86, 0.09, 1), 0), ((1.87, 2.94, 0.10, 0), 1), ((2.13, 2.68, 0.20, 1), 1), ((4.27, 4.78, 0.10, 1), 1)):
            x0, x1 = tra(s, a, b)
            z0, zc, zt, ze = (-0.4, 5.02, 5.65, 6.40) if not z else (6.70, 10.40, 11.0, 11.62)
            box(LE, x0, x1, z0, ze, -0.2, d)
            pl = [(x0, -0.15), (x0, d), (x1, d), (x1, -0.15)]
            if not z:                                      # dado, toro e scozia
                corsa(LE, pl, [(0.055, -0.4), (0.055, 0.66), (0.075, 0.68), (0.085, 0.73), (0.075, 0.78), (0.045, 0.80), (0.05, 0.86), (0.02, 0.89), (0.0, 0.92)], -0.1)
            else:
                corsa(LE, pl, [(0.05, 6.72), (0.05, 6.93), (0.06, 6.95), (0.06, 7.00), (0.03, 7.02), (0.035, 7.06), (0.0, 7.09)], -0.1)
            if cap:
                capitello(D, x0, x1, d, zc, zt)
            else:                                          # le strisce dietro hanno solo il collarino
                corsa(LE, pl, [(0.0, zc - 0.07), (0.025, zc - 0.05), (0.025, zc - 0.01), (0.0, zc)], -0.1)
    corsa(MU, [(-1.80, 0.0), (1.80, 0.0)], [(0.0, 4.96), (0.015, 4.97), (0.015, 5.02), (0.0, 5.03)], -0.05)


ARCH = [(0.0, 0.0), (0.0, 0.07), (0.014, 0.075), (0.016, 0.155), (0.030, 0.16), (0.034, 0.23), (0.060, 0.26), (0.070, 0.31), (0.0, 0.32)]
CORN = [(0.0, 0.0), (0.025, 0.02), (0.05, 0.06), (0.09, 0.10), (0.10, 0.13), (0.125, 0.135), (0.125, 0.21), (0.16, 0.225), (0.37, 0.265), (0.38, 0.27)]
CIMA = [(0.36, 0.262), (0.375, 0.27), (0.375, 0.335), (0.395, 0.345), (0.42, 0.375), (0.455, 0.405), (0.46, 0.44), (0.0, 0.50)]


def cornici():
    for m, z, zf, zt in ((BASSA, 5.65, 6.33, Z1), (ALTA, 10.97, 11.53, Z2)):
        pl, k = due(m), (zt - zf) / 0.44
        corsa(CO, pl, [(o, z + h) for o, h in ARCH], -0.2)
        corsa(CO, pl, [(o, zf + h * k) for o, h in CORN], -0.3)
        corsa(SP, pl, [(o, zf + h * k) for o, h in CIMA], -0.3)


# ---- portale -----------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.30
    box(BU, -0.95, 0.95, 0.0, 3.7, -0.62, -0.52)
    box(GR, -0.88, 0.88, 0.0, 0.17, -0.55, 0.02)
    for s in LAT:
        box(PO, *tra(s, 0.006, 0.87), 0.18, 3.56, d - 0.06, d)
        for z0, z1 in ((0.36, 1.52), (1.68, 2.80), (2.94, 3.42)):
            x0, x1 = tra(s, 0.12, 0.76)
            anello(PO, rett(x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05), rett(x0, x1, z0, z1), [(0, d - 0.01), (0, d + 0.012), (0.6, d + 0.034), (1, d + 0.026), (1, d - 0.01)])
            box(PO, x0 + 0.10, x1 - 0.10, z0 + 0.10, z1 - 0.10, d - 0.02, d + 0.016)
    box(PO, -0.028, 0.028, 0.18, 3.56, d - 0.01, d + 0.035)
    tube(FE, (0.10, 1.40, d + 0.05), (0.10, 1.62, d + 0.05), 0.012, seg=5)
    balla(FE, -0.10, 1.50, d + 0.03, 0.03, 6)


def colonnina(D, x, d=0.17):
    box(CO, x - 0.20, x + 0.20, -0.4, 0.47, -0.05, d + 0.20)
    lathe(CO, x, d, 0.0, [(0.45, 0.19), (0.47, 0.205), (0.52, 0.205), (0.55, 0.175), (0.58, 0.170), (0.61, 0.185), (0.64, 0.180), (0.67, 0.158), (1.9, 0.155), (3.66, 0.133), (3.67, 0.150), (3.70, 0.150), (3.71, 0.135), (3.95, 0.150), (4.12, 0.175)], seg=18)
    for r, z, kz, a in ((0.135, 3.70, 0.19, 0.0), (0.140, 3.77, 0.23, 0.5)):
        for k in range(-2, 3):
            t = (k + a) * 0.80
            if abs(t) < 1.75:
                q, w = math.sin(t), math.cos(t)
                with piano((x + r * q - w * 0.1, d + r * w + q * 0.1), (x + r * q + w * 0.1, d + r * w - q * 0.1)):
                    posa(SF, D["foglia"], 0, z, -0.01, 0.125, 1, kz=kz)
    for q in LAT:
        kit.add(SC, *corona_disco(x + q * 0.135, 4.035, 0.078, 0.05, d + 0.17, 12))
        chiocciola(SF, x + q * 0.135, 4.035, 0.08, d + 0.14, d + 0.20, -q, 1.6, 0.32)
    for k in (-1, 0, 1):
        balla(SF, x + 0.045 * k, 4.03, d + 0.165, 0.024, 6)
    lastra(CO, [(x - 0.20, 0.0), (x - 0.20, d + 0.20), (x - 0.08, d + 0.17), (x + 0.08, d + 0.17), (x + 0.20, d + 0.20), (x + 0.20, 0.0)], 4.115, 4.16)
    posa(SF, D["foglia"], x, 4.02, d + 0.13, 0.11, 1, kz=0.17)
    lontano_tornito(CO, x, d, [(0.45, 0.20), (0.66, 0.16), (3.68, 0.135), (4.12, 0.21)], 8)


def cartiglio():
    """cartiglio rosato: specchio mosso, bordo a volute, filo di perle in alto, ali a scaglie."""
    d = 0.05
    su = [(0.0, 4.19), (0.16, 4.10), (0.36, 3.98), (0.56, 4.00), (0.70, 4.13)]
    giu = [(0.74, 3.86), (0.66, 3.70), (0.46, 3.67), (0.26, 3.76), (0.12, 3.80), (0.0, 3.68)]
    c = curva([(0.70, 4.13), (0.80, 4.05), (0.74, 3.86)], 3)
    lato = curva(su, 3)[:-1] + c[:-1] + curva(giu, 3)
    prisma(CA, lato[::-1] + [(-x, z) for x, z in lato[1:-1]], d - 0.04, d + 0.03)
    for s in LAT:
        X = lambda p: [(s * a, z, w) for a, z, w in p]
        fascia(CA, X([(0.05, 4.14, 0.05), (0.18, 4.08, 0.06), (0.36, 3.97, 0.06), (0.56, 3.99, 0.07), (0.70, 4.10, 0.07)]), d, d + 0.065, 4)
        fascia(CA, X([(0.66, 4.20, 0.05), (0.78, 4.18, 0.08), (0.87, 4.04, 0.10), (0.84, 3.84, 0.11), (0.74, 3.69, 0.10), (0.56, 3.62, 0.08), (0.36, 3.67, 0.08), (0.20, 3.76, 0.07), (0.10, 3.74, 0.05)]), d, d + 0.08, 4)
        chiocciola(CA, s * 0.70, 4.17, 0.075, d, d + 0.10, s, 1.5, 0.36)
        chiocciola(CA, s * 0.10, 4.20, 0.065, d, d + 0.10, -s, 1.5, 0.36)
        chiocciola(CA, s * 0.09, 3.69, 0.070, d, d + 0.10, s, 1.5, 0.36)
        for k in range(8):                                 # filo di perle
            t = k / 7
            balla(SF, s * (0.18 + 0.44 * t), 4.20 - 0.10 * math.sin(math.pi * t * 0.62) - 0.02 * t, d + 0.05, 0.026, 6)
        for k in range(7):                                 # l'ala: penne lunghe che scendono verso il centro
            t = k / 6
            fascia(CA, X([(1.13 - 0.02 * k, 4.13 - 0.055 * k, 0.03), (1.03 - 0.03 * k, 4.05 - 0.062 * k, 0.062), (0.88 - 0.045 * k, 3.90 - 0.042 * k, 0.05)]), d - 0.02, d + 0.045 - 0.004 * k, 3)
    balla(SF, 0, 4.24, d + 0.05, 0.05, 7)
    balla(SF, 0, 3.63, d + 0.05, 0.035, 6)
    lontana(CA, [(1.10, 4.10), (0.70, 4.24), (0.36, 4.06), (0.0, 4.24), (-0.36, 4.06), (-0.70, 4.24), (-1.10, 4.10), (-0.80, 3.62), (0.0, 3.64), (0.80, 3.62)], 0.0, d + 0.07)


def portale(D):
    for s in LAT:
        box(CO, *tra(s, 0.90, 1.17), 3.36, 3.62, -0.1, 0.035)
    anello(CO, rett(-0.88, 0.88, 0.10, 3.57), rett(-0.905, 0.905, 0.10, 3.60), [(0, -0.50), (0, 0.04), (1, 0.04), (1, -0.50)])
    rnd = random.Random(1497)
    for s in LAT:                                          # stipiti antichi: rilievo consumato, e in alto i conci rifatti lisci
        box(SB, *tra(s, 0.90, 1.16), 0.0, 3.32, -0.1, 0.045)
        box(CO, *tra(s, 0.89, 1.17), 3.30, 3.37, -0.1, 0.055)
        for k in range(29):
            z = 0.24 + 0.088 * k
            for j in LAT:
                scaglia(SB, s * 1.03 + j * (0.040 + 0.012 * rnd.random()), z + 0.044 * (j > 0), 0.55 * j, 0.8, 0.055, 0.095, 0.045, 0.012 + 0.012 * rnd.random())
        box(CO, *tra(s, 0.90, 1.16), 2.84, 3.31, -0.1, 0.050)
        colonnina(D, s * 1.32)
        box(CO, *tra(s, 1.17, 1.47), 4.15, 4.64, -0.1, 0.29)
        box(MU, *tra(s, 1.18, 1.46), -0.2, 4.2, -0.1, 0.012)
    pl = [(-1.47, -0.1), (-1.47, 0.29), (-1.17, 0.29), (-1.17, 0.06), (1.17, 0.06), (1.17, 0.29), (1.47, 0.29), (1.47, -0.1)]
    corsa(CO, pl, [(0.0, 4.15), (0.0, 4.21), (0.012, 4.215), (0.014, 4.28), (0.04, 4.33), (0.045, 4.375), (0.0, 4.38)], -0.15)
    box(CO, -1.18, 1.18, 4.15, 4.64, -0.1, 0.060)
    kit.inscription("VNA EX SEPTEM ECCLESIIS", -0.42, 0.52, 4.44, 0.062, 0.0615, LG)
    corsa(CO, pl, [(0.0, 4.58), (0.02, 4.60), (0.05, 4.65), (0.06, 4.685), (0.085, 4.69), (0.085, 4.74), (0.10, 4.75), (0.19, 4.775), (0.19, 4.83)], -0.15)
    corsa(SP, pl, [(0.18, 4.772), (0.192, 4.78), (0.192, 4.825), (0.21, 4.835), (0.25, 4.89), (0.255, 4.93), (0.0, 4.97)], -0.15)
    cartiglio()


def tondo():
    c, z, r = 0.0, 5.60, 0.50
    prisma(MU, giro(c, z, r, r, 40), -0.02, 0.20)
    prisma(LE, giro(c, z, r * 0.985, r * 0.985, 40), 0.19, 0.215)
    anello(LE, giro(c, z, 0.365, 0.365, 32), giro(c, z, 0.385, 0.385, 32), [(0, 0.2), (0, 0.228), (1, 0.228), (1, 0.2)])
    for k in range(4):                                     # croce patente: quattro braccia che si allargano
        a = math.pi / 2 * k
        R = lambda x, y: (c + x * math.cos(a) - y * math.sin(a), z + x * math.sin(a) + y * math.cos(a))
        prisma(LE, [R(*p) for p in ((0.0, -0.055), (0.24, -0.060), (0.33, -0.085), (0.395, -0.145), (0.41, 0.0), (0.395, 0.145), (0.33, 0.085), (0.24, 0.060), (0.0, 0.055))], 0.205, 0.238)
        for q in LAT:
            nastro(LE, [R(*p) for p in curva([(0.055, q * 0.055), (0.24, q * 0.060), (0.33, q * 0.085), (0.40, q * 0.150)], 3)], 0.014, 0.21, 0.250)
            scaglia(SF, *R(0.425, q * 0.150), math.cos(a + q * 0.4), math.sin(a + q * 0.4), 0.035, 0.07, 0.215, 0.02)
        scaglia(SF, *R(0.435, 0.0), math.cos(a), math.sin(a), 0.035, 0.06, 0.215, 0.02)


# ---- finestrone ------------------------------------------------------------------------------------------------------------------
def finestrone(D):
    d = -0.34
    solido(VT, vano_alto(0.70, 9.47, 0.52, 9.86), [], d - 0.05, d - 0.02)
    cima = lambda x: 9.47 + 0.36 * math.sqrt(max(0.0, 1 - (x / 0.52) ** 2)) if abs(x) < 0.52 else 9.47
    for x in (-0.345, 0.0, 0.345):
        box(LG, x - 0.027, x + 0.027, 6.6, cima(x), d - 0.05, d + 0.03)
    for s in LAT:
        box(LG, *tra(s, 0.655, 0.71), 6.6, 9.62, d - 0.05, d + 0.035)
    for z in (6.98, 7.33, 7.68, 8.03, 8.39, 8.74, 9.10, 9.46):
        box(LG, -0.66, 0.66, z - 0.026, z + 0.026, d - 0.05, d + 0.022)
    nastro(LG, [(0.56 * math.cos(math.pi * k / 12), 9.44 + 0.42 * math.sin(math.pi * k / 12)) for k in range(13)], 0.06, d - 0.05, d + 0.03)
    box(CO, -0.70, 0.70, 6.60, 6.90, -0.55, 0.0)
    # mostra a due fasce, con le spalle e l'arco
    f = [vano_alto(w, zs, a, za) for w, zs, a, za in ((0.70, 9.60, 0.50, 9.92), (0.785, 9.68, 0.52, 9.985), (0.935, 9.86, 0.60, 10.17))]
    anello(LE, f[0], f[1], [(0, -0.33), (0, 0.040), (0.85, 0.045), (1, 0.02), (1, -0.33)])
    anello(LE, f[1], f[2], [(0, -0.05), (0, 0.055), (0.45, 0.060), (0.55, 0.085), (0.92, 0.095), (1, 0.08), (1, -0.05)])
    conchiglia(D, 0.0, 10.20, 11.02, 0.36, 0.0, 13, 5)


# ---- fastigio --------------------------------------------------------------------------------------------------------------------
ORLO = [(4.12, 13.00), (3.90, 12.88), (3.60, 12.77), (3.27, 12.73), (3.00, 12.78), (2.75, 12.92), (2.40, 13.25), (2.10, 13.62), (1.95, 13.95), (1.87, 14.30), (1.78, 14.55), (1.62, 14.75), (1.40, 14.88), (1.15, 14.93),
        (0.95, 14.91), (0.80, 14.84), (0.70, 14.80)]
VOLUTA = [(4.12, 12.80, 0.40), (3.55, 12.60, 0.34), (3.15, 12.58, 0.32), (2.62, 12.82, 0.33), (2.15, 13.26, 0.37), (1.84, 13.72, 0.38), (1.72, 14.15, 0.36), (1.62, 14.47, 0.36), (1.42, 14.69, 0.36), (1.15, 14.75, 0.37), (0.91, 14.66, 0.35),
          (0.78, 14.43, 0.31), (0.79, 14.20, 0.27), (0.90, 14.01, 0.23), (1.08, 13.95, 0.19), (1.23, 14.03, 0.16), (1.27, 14.18, 0.13), (1.19, 14.29, 0.10), (1.09, 14.26, 0.07), (1.08, 14.19, 0.05)]

OCCHIO = giro(0, 12.40, 0.28, 0.27, 22)                    # occhio ovale ai piedi del piedistallo


def fastigio():
    o = curva(ORLO, 3)
    solido(MU, [(-4.4, 11.9), (4.4, 11.9), (4.4, 13.0)] + o + [(0.50, 14.79), (-0.50, 14.79)] + [(-x, z) for x, z in o[::-1]] + [(-4.4, 13.0)], [(OCCHIO, -0.31)], -0.50, 0.0)
    for s in LAT:
        fascia(LE, [(s * x, z, w) for x, z, w in VOLUTA], -0.03, 0.055, 4)
        nastro(SP, [(s * x, z + 0.004) for x, z in o], 0.03, -0.50, 0.04)
        # dadi con gli obelischi
        x0, x1 = tra(s, 4.10, 5.05)
        box(MU, x0, x1, 11.9, 13.08, -0.80, 0.12)
        pl = [(x0, -0.80), (x0, 0.12), (x1, 0.12), (x1, -0.80), (x0, -0.80)]
        corsa(LE, pl, [(0.0, 13.02), (0.02, 13.05), (0.025, 13.10), (0.05, 13.13), (0.055, 13.20), (0.0, 13.23)], -0.3)
        box(SP, x0 + 0.02, x1 - 0.02, 13.17, 13.235, -0.78, 0.10)
        c, d = (x0 + x1) / 2, -0.34
        v = [kit.P(c + a * r, z, d + b * r) for z, r in ((13.22, 0.39), (14.62, 0.095)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        kit.add(LE, v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[3, 2, 1, 0], [4, 5, 6, 7]])
        lathe(LE, c, d, 14.58, [(0.0, 0.09), (0.05, 0.11), (0.14, 0.155), (0.22, 0.150), (0.32, 0.09), (0.39, 0.045), (0.41, 0.055), (0.46, 0.055), (0.50, 0.02)], seg=10)
    # piedistallo in mezzo: occhio ovale, riquadro centinato, gradoni e croce
    solido(MU, rett(-0.61, 0.61, 11.9, 14.94), [(OCCHIO, None)], -0.02, 0.09)
    box(MU, -0.61, 0.61, 11.9, 14.94, -0.62, -0.45)
    prisma(BU, giro(0, 12.40, 0.279, 0.269, 22), -0.33, -0.24)
    anello(LE, OCCHIO, giro(0, 12.40, 0.39, 0.38, 22), [(0, -0.05), (0, 0.13), (0.5, 0.15), (1, 0.12), (1, 0.05)])
    d_, f_ = (vano_p(w, z0, zs, a, za) for w, z0, zs, a, za in ((0.45, 12.84, 14.50, 0.33, 14.78), (0.52, 12.77, 14.57, 0.37, 14.86)))
    prisma(PA, d_, 0.05, 0.096)
    anello(LE, d_, f_, [(0, 0.05), (0, 0.115), (0.5, 0.13), (1, 0.115), (1, 0.05)])
    pl = [(-0.61, -0.62), (-0.61, 0.09), (0.61, 0.09), (0.61, -0.62), (-0.61, -0.62)]
    corsa(LE, pl, [(0.0, 14.90), (0.02, 14.93), (0.05, 14.98), (0.055, 15.03), (0.0, 15.06)], -0.2)
    box(SP, -0.60, 0.60, 15.0, 15.065, -0.62, 0.10)
    for z0, z1, w in ((15.05, 15.20, 0.54), (15.20, 15.36, 0.475), (15.36, 15.56, 0.395), (15.56, 15.71, 0.31), (15.71, 15.83, 0.275)):
        p = [(-w, -0.27 - w * 0.62), (-w, -0.27 + w * 0.62), (w, -0.27 + w * 0.62), (w, -0.27 - w * 0.62), (-w, -0.27 - w * 0.62)]
        corsa(CO, p, [(0.0, z0 - 0.02), (0.0, z1 - 0.07), (-0.02, z1 - 0.02), (-0.06, z1)], -0.2)
        box(CO, -w + 0.03, w - 0.03, z0 - 0.02, z1, -0.27 - w * 0.6, -0.27 + w * 0.6)
    croce()


def vano_p(w, z0, zs, a, za, n=14):
    return [(-w, z0), (w, z0), (w, zs)] + [(a * math.cos(math.pi * k / n), zs + (za - zs) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-w, zs)]


def croce():
    """croce di ferro coi capi a trifoglio e i raggi."""
    d, z = -0.30, 17.05
    box(FE, -0.075, 0.075, 15.80, 15.97, d - 0.06, d + 0.06)
    for a, b in (((0, 15.85), (0, 17.68)), ((-0.60, z), (0.60, z))):
        tube(FE, (a[0], a[1], d), (b[0], b[1], d), 0.024, seg=5)
    for cx, cz, ux, uz in ((-0.56, z, -1, 0), (0.56, z, 1, 0), (0, 17.66, 0, 1)):
        for a, b in ((0.07, 0.0), (0.0, 0.065), (0.0, -0.065)):
            arco(FI, cx + ux * a - uz * b, cz + uz * a + ux * b, 0.048, 0.048, 0.017, d - 0.012, d + 0.012, 12, 2 * math.pi)
    for k in range(4):
        for q in (-0.16, 0.0, 0.16):
            a = math.pi / 4 + math.pi / 2 * k + q
            r = 0.23 if q == 0 else 0.18
            tube(FI, (0.03 * math.cos(a), z + 0.03 * math.sin(a), d), (r * math.cos(a), z + r * math.sin(a), d), 0.009, 0.003, seg=4)


# ---- muro a volute a destra ------------------------------------------------------------------------------------------------------
MURO_D = [(5.0, -0.4), (8.62, -0.4), (8.62, 5.73), (8.42, 6.65), (8.25, 6.65), (8.13, 6.42), (7.91, 6.38), (7.91, 5.73), (7.82, 5.73), (7.82, 6.67), (7.42, 6.69), (7.47, 6.98), (7.64, 7.28), (7.72, 7.70), (7.63, 8.02), (7.36, 8.31),
          (7.08, 8.60), (7.00, 8.94), (6.50, 8.94), (6.33, 8.93), (6.12, 9.15), (5.98, 9.60), (5.88, 10.20), (5.85, 10.72), (5.93, 10.98), (5.95, 11.20), (5.87, 11.42), (5.68, 11.52), (5.48, 11.47), (5.35, 11.30), (5.0, 11.28)]


def muro_volute(D):
    solido(MU, MURO_D, [(rett(6.36, 7.00, 2.42, 3.33), -0.28)], -0.50, 0.0)
    fascia(LE, [(5.74, 10.86, 0.20), (5.74, 10.50, 0.22), (5.79, 10.00, 0.22), (5.89, 9.50, 0.22), (6.05, 9.06, 0.24), (6.28, 8.83, 0.22), (6.62, 8.80, 0.20)], -0.02, 0.05, 4)
    kit.add(LE, *corona_disco(5.64, 11.20, 0.31, -0.03, 0.03, 24))
    chiocciola(LE, 5.64, 11.20, 0.30, 0.0, 0.065, 1, 1.7, 0.26)
    fascia(LE, [(6.90, 8.80, 0.20), (6.98, 8.50, 0.23), (7.22, 8.20, 0.28), (7.45, 7.94, 0.31), (7.54, 7.62, 0.33), (7.44, 7.24, 0.33), (7.12, 6.93, 0.32), (6.72, 6.88, 0.30), (6.42, 7.08, 0.26), (6.31, 7.40, 0.22), (6.43, 7.73, 0.19),
                (6.70, 7.88, 0.16), (6.94, 7.78, 0.14), (7.01, 7.56, 0.12), (6.90, 7.37, 0.10), (6.76, 7.37, 0.08), (6.70, 7.49, 0.06), (6.76, 7.56, 0.04)], -0.02, 0.055, 4)
    # grata della finestrella
    box(BU, 6.36, 7.0, 2.42, 3.33, -0.29, -0.26)
    for k in range(1, 7):
        x = 6.36 + 0.64 * k / 7
        box(FI, x - 0.009, x + 0.009, 2.42, 3.33, -0.10, -0.08)
    for k in range(1, 6):
        z = 2.42 + 0.91 * k / 6
        box(FI, 6.36, 7.0, z - 0.009, z + 0.009, -0.11, -0.09)
    lontana(FE, rett(6.36, 7.0, 2.42, 3.33), -0.25, -0.09, False)
    # piedistallo e vaso a scaglie
    x, d = 6.89, -0.22
    box(LE, 6.50, 7.27, 8.94, 9.05, -0.52, 0.06)
    box(SP, 6.48, 7.29, 9.04, 9.13, -0.54, 0.08)
    p = [(0.0, 0.20), (0.06, 0.20), (0.10, 0.15), (0.20, 0.13), (0.26, 0.19), (0.40, 0.30), (0.56, 0.335), (0.74, 0.31), (0.90, 0.22), (0.98, 0.18), (1.10, 0.165), (1.18, 0.20), (1.23, 0.24), (1.36, 0.245), (1.41, 0.21)]
    lathe(PT, x, d, 9.12, p, seg=14)
    for j in range(5):                                     # scaglie sulla pancia
        z = 9.42 + 0.115 * j
        r = float(np.interp(z - 9.12, [a for a, _ in p], [b for _, b in p]))
        for k in range(12):
            t = 2 * math.pi * (k + 0.5 * (j % 2)) / 12
            q, w = math.sin(t), math.cos(t)
            with piano((x + r * q - w * 0.1, d + r * w + q * 0.1), (x + r * q + w * 0.1, d + r * w - q * 0.1)):
                scaglia(PT, 0, z, 0, -1, 0.155, 0.15, -0.012, 0.022)


# ---- convento, a sinistra --------------------------------------------------------------------------------------------------------------
XC = -11.60


def convento():
    archi = [(-10.87, 0.3), (-8.0, 0.3)] + [(-8.0 - 1.435 * (1 - math.cos(t)) * 1.0, 2.75 + 1.62 * math.sin(t)) for t in (math.pi / 2 * k / 8 for k in range(1, 8))] + [(-9.435, 4.42)]
    archi += [(-18.87 - x, z) for x, z in archi[2:-1][::-1]]
    solido(CV, rett(XC, -5.05, -0.4, 5.60), [(archi, -0.07)], -0.8, 0.08)
    v = arco_vano(-6.28, 6.22, 9.20, 1.05, 18)
    solido(CV, rett(XC, -5.05, 5.50, 10.60), [(v, None)], -0.8, -0.02)
    solido(VT, arco_vano(-6.28, 6.22, 9.20, 1.04, 18), [], -0.30, -0.26)
    nastro(FE, [(-5.27, 6.22), (-5.27, 9.2)] + [(-6.28 + 1.01 * math.cos(math.pi * k / 16), 9.20 + 1.01 * math.sin(math.pi * k / 16)) for k in range(1, 16)] + [(-7.29, 9.2), (-7.29, 6.22)], 0.05, -0.29, -0.20)
    box(FE, -7.33, -5.23, 6.22, 6.27, -0.29, -0.18)
    box(FE, -7.33, -5.23, 6.98, 7.02, -0.29, -0.22)
    box(BU, -7.4, -5.2, 6.1, 10.4, -0.82, -0.78)
    box(CV, -7.40, -5.10, 6.14, 6.22, -0.1, 0.03)
    corsa(SP, [(XC, 0.08), (-5.05, 0.08)], [(0.0, 5.56), (0.02, 5.58), (0.02, 5.63), (-0.10, 5.66)], -0.15)
    corsa(SP, [(XC, -0.02), (-5.05, -0.02)], [(0.0, 10.55), (0.05, 10.57), (0.05, 10.63), (0.0, 10.65)], -0.8)
    # blocco di pietra vecchia accanto alla lesena d'angolo
    box(PT, -5.30, -4.50, -0.4, 2.50, -0.05, 0.42)
    box(SP, -5.33, -4.47, 2.48, 2.57, -0.05, 0.45)
    # aiuola rialzata col muretto
    box(ER, XC, -5.1, -0.3, 0.60, 0.0, 5.75)
    box(GR, XC - 0.04, XC + 0.26, -0.4, 0.62, 0.05, 5.98)
    box(CO, XC - 0.07, XC + 0.29, 0.60, 0.675, 0.05, 5.72)
    box(GR, XC, -4.95, -0.4, 0.62, 5.70, 6.02)
    box(PT, -5.25, -4.95, -0.4, 0.72, 0.42, 5.72)
    box(CO, XC, -4.90, 0.60, 0.68, 5.67, 6.05)
    box(CO, -5.28, -4.90, 0.70, 0.78, 0.42, 6.05)
    for k in range(4):
        d0 = 5.20 - 1.12 * k
        with piano((-5.09, d0), (-5.09, d0 - 0.98)) as h:
            archetto(h, 0.78, 0.0)


# ---- navata, corridoi, coro ---------------------------------------------------------------------------------------------------------
GRONDA, COLMO, DN = 12.10, 13.35, -32.0
XR, DR = 3.7, -40.5


NICCHIE = [(3.1, 0.62, 11.28), (8.3, 0.72, 11.36), (13.1, 0.76, 11.38), (18.0, 0.62, 11.25), (23.0, 0.72, 11.45), (27.3, 0.66, 11.30)]     # arcate cieche: distanza dalla facciata, raggio, cima


def navata():
    lastra(LA, [(-XM, -0.5), (XM - 0.34, -0.5), (XM - 0.34, DN), (-XM, DN)], -0.4, 11.95)
    with piano((XM, -0.5), (XM, DN)) as h:
        arch = [arco_vano(d - 0.5 - h, 9.2, z - r, r, 10) for d, r, z in NICCHIE]
        solido(LA, rett(-h, h, 6.0, 11.95), [(v, -0.30) for v in arch], -0.36, 0.0)
        corsa(LA, [(-h, 0.0), (h, 0.0)], [(0.0, 11.70), (0.05, 11.76), (0.08, 11.88), (0.18, 11.96), (0.20, 12.06), (0.0, 12.10)], -0.3)
        tube(FE, (15.6 - h, 6.4, 0.10), (15.6 - h, 11.9, 0.10), 0.055, seg=6)
        lontana(FE, rett(15.54 - h, 15.66 - h, 6.4, 11.9), 0.0, 0.10, False)
    with piano((-XM, DN), (-XM, -0.5)) as h:
        corsa(LA, [(-h, 0.0), (h, 0.0)], [(0.0, 11.70), (0.05, 11.76), (0.08, 11.88), (0.18, 11.96), (0.20, 12.06), (0.0, 12.10)], -0.3)
    e = XM + 0.24
    v = [kit.P(x, z, d) for d in (-0.50, DN - 0.05) for x, z in ((-e, GRONDA - 0.02), (0, COLMO), (e, GRONDA - 0.02), (e, GRONDA - 0.10), (-e, GRONDA - 0.10))]
    kit.add(TE, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)])
    tube(TE, (0, COLMO + 0.03, -0.5), (0, COLMO + 0.03, DN), 0.12, seg=6)
    # corridoi del convento lungo il fianco sinistro
    lastra(LA, [(-8.0, -0.7), (-XM + 0.1, -0.7), (-XM + 0.1, DN), (-8.0, DN)], -0.4, 9.9)
    lastra(TT, [(-8.0, -0.7), (-XM + 0.1, -0.7), (-XM + 0.1, DN), (-8.0, DN)], 9.85, 9.93)
    lastra(LA, [(XC, -0.7), (-7.9, -0.7), (-7.9, DN), (XC, DN)], -0.4, 9.2)
    lastra(TT, [(XC, -0.7), (-7.9, -0.7), (-7.9, DN), (XC, DN)], 9.15, 9.23)
    corsa(LA, [(XC, DN), (XC, -0.7)], [(0.0, 9.1), (0.0, 9.45)], -0.25)


def vicolo():
    """navatella e sagrestia lungo via San Giovanni: muro liscio, cornicetta di coppi, finestrelle, pluviali con la cassetta di pietra."""
    X = 8.62
    lastra(LA, [(XM - 0.1, -0.45), (X, -0.45), (X, DR + 0.03), (XR - 0.05, DR + 0.03), (XR - 0.05, DN - 0.03), (XM - 0.1, DN - 0.03)], -0.42, 6.22)
    lastra(TT, [(XM - 0.12, -0.47), (X - 0.1, -0.47), (X - 0.1, DR + 0.1), (XR - 0.07, DR + 0.1), (XR - 0.07, DN - 0.05), (XM - 0.12, DN - 0.05)], 6.18, 6.26)
    with piano((X, -0.42), (X, DR)) as h:
        q = lambda d: d - 0.42 - h                         # dai metri dietro la facciata al piano del fianco
        for a, b, z in ((0.42, 15.6, 6.54), (15.6, 33.0, 6.80), (33.0, 40.5, 7.10)):
            box(LA, q(a), q(b), 5.9, z - 0.10, -0.30, 0.0)
            corsa(CO, [(q(a), 0.0), (q(b), 0.0)], [(0.0, z - 0.22), (0.05, z - 0.18), (0.16, z - 0.10), (0.16, z - 0.07), (0.0, z - 0.04)], -0.32)
            corsa(SP, [(q(a), 0.0), (q(b), 0.0)], [(0.13, z - 0.10), (0.17, z - 0.09), (0.17, z - 0.02), (0.0, z)], -0.32)
        for d in (0.95, 5.0, 10.5, 16.7, 27.6, 31.2, 37.0):
            tube(FE, (q(d), 2.10, 0.07), (q(d), 5.62, 0.07), 0.055, seg=6)
            tube(FE, (q(d), 2.12, 0.07), (q(d), 2.02, 0.22), 0.055, seg=6)
            box(CO, q(d) - 0.12, q(d) + 0.12, 5.58, 5.70, -0.05, 0.42)
            for s in LAT:
                box(CO, q(d) + s * 0.10 - 0.025, q(d) + s * 0.10 + 0.025, 5.68, 5.80, -0.05, 0.42)
            lontana(FE, rett(q(d) - 0.06, q(d) + 0.06, 2.05, 5.6), 0.0, 0.10)
        for d, w, z0, z1 in ((6.2, 0.36, 2.72, 3.90), (9.2, 0.33, 2.72, 3.90), (13.9, 0.17, 3.10, 3.90), (19.2, 0.50, 3.92, 4.75), (25.6, 0.36, 3.25, 4.20), (29.4, 0.36, 3.25, 4.20)):
            c = q(d)
            box(BU, c - w, c + w, z0, z1, -0.05, 0.004)
            anello(LA, rett(c - w, c + w, z0, z1), rett(c - w - 0.05, c + w + 0.05, z0 - 0.05, z1 + 0.05), [(0, -0.02), (0, 0.022), (1, 0.014), (1, -0.02)])
            box(FI, c - 0.01, c + 0.01, z0, z1, 0.0, 0.015)
        c = q(19.9)                                        # porta di servizio con la cornice di pietra
        box(PO, c - 0.62, c + 0.62, 0.02, 2.95, -0.05, 0.012)
        box(PO, c - 0.015, c + 0.015, 0.02, 2.95, 0.0, 0.03)
        for a, b, z0, z1 in ((-0.86, -0.62, -0.2, 3.20), (0.62, 0.86, -0.2, 3.20), (-0.62, 0.62, 2.95, 3.20)):
            box(CO, c + a, c + b, z0, z1, -0.05, 0.05)


def coro():
    """blocco del coro in fondo, col tetto piano e il campanile a vela messo di taglio."""
    s = [(-12.5, DN + 0.1), (XR, DN + 0.1), (XR, DR), (-12.5, DR)]
    lastra(LA, s, -0.4, 10.0)
    lastra(TT, scosta(s, 0.04), 9.96, 10.04)
    pl = [(-12.5, DR), (-12.5, DN + 0.1), (XR, DN + 0.1), (XR, DR), (-12.5, DR)]
    corsa(LA, pl, [(0.0, 9.9), (0.0, 10.28)], -0.28)
    corsa(SP, pl, [(0.02, 10.26), (0.04, 10.28), (0.04, 10.33), (0.0, 10.35)], -0.30)
    with piano((XR, DR), (-12.5, DR)) as h:                # retro: poche finestre, stimate
        for x in (-5.0, 0.0, 5.0):
            for z0, z1 in ((1.6, 3.0), (6.0, 7.4)):
                box(BU, x - 0.5, x + 0.5, z0, z1, -0.05, 0.004)
                anello(CO, rett(x - 0.5, x + 0.5, z0, z1), rett(x - 0.62, x + 0.62, z0 - 0.12, z1 + 0.12), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
                for k in (-0.25, 0.0, 0.25):
                    box(FI, x + k - 0.01, x + k + 0.01, z0, z1, 0.0, 0.03)
    # campanile a vela: tre archi, uno con la campana per parte
    with piano((-4.20, -34.2), (-4.20, -38.8)) as h:
        vani = [arco_vano(c, 10.9, 12.75, 0.45, 12) for c in (-1.42, 0.0, 1.42)]
        solido(LA, rett(-h, h, 9.9, 13.70), [(v, None) for v in vani], -0.80, 0.0)
        for z, o in ((10.70, 0.06), (13.62, 0.12)):
            p = [(-h, -0.80), (-h, 0.0), (h, 0.0), (h, -0.80), (-h, -0.80)]
            corsa(CO, p, [(0.0, z - 0.14), (o * 0.5, z - 0.10), (o, z - 0.04), (o, z + 0.02), (0.0, z + 0.05)], -0.2)
        box(SP, -h - 0.10, h + 0.10, 13.64, 13.74, -0.90, 0.10)
        prisma(LA, [(-0.95, 13.72), (0.95, 13.72), (0.0, 14.45)], -0.70, -0.10)
        for c in (-1.42, 0.0, 1.42):
            z, d = 12.62, -0.40
            box(LG, c - 0.46, c + 0.46, z - 0.05, z + 0.08, d - 0.07, d + 0.07)
            lathe(BR, c, d, z - 0.78, [(0.0, 0.30), (0.05, 0.30), (0.11, 0.255), (0.26, 0.20), (0.48, 0.17), (0.62, 0.15), (0.70, 0.08), (0.74, 0.02)], seg=12)


# ---- sagrato ---------------------------------------------------------------------------------------------------------------------
SAG = [(-4.95, 0.0), (8.10, 0.0), (8.10, 4.75), (7.95, 5.30), (7.55, 5.80), (7.05, 6.02), (-4.95, 6.05)]


def archetto(h, z, d, alto=1.06):
    """transenna di ferro ad arco, con la croce di sant'Andrea e il tondo in mezzo."""
    zs = z + alto - 0.24
    p = [(-h, z), (-h, zs)] + [(-h * math.cos(math.pi * k / 10), zs + 0.24 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(h, zs), (h, z)]
    for a, b in zip(p, p[1:]):
        tube(FE, (a[0], a[1], d), (b[0], b[1], d), 0.032, seg=6)
    tube(FE, (-h, zs - 0.03, d), (h, zs - 0.03, d), 0.018, seg=5)
    for s in LAT:
        tube(FI, (-h, z + (0.10 if s > 0 else alto - 0.34), d), (h, z + (alto - 0.34 if s > 0 else 0.10), d), 0.014, seg=5)
    kit.add(FI, *corona_disco(0, z + (alto - 0.24) / 2, 0.07, d - 0.022, d + 0.022, 12))
    q = [(-h * math.cos(math.pi * k / 6), zs + 0.24 * math.sin(math.pi * k / 6)) for k in range(7)]       # da lontano: l'arco come nastro piatto, visibile dai due lati
    v = [kit.P(a * (1 - o / h), b - o, d) for o in (0.0, 0.06) for a, b in q]
    f = [[7 + i, 8 + i, i + 1, i] for i in range(6)]
    scultura.lontano(FE, v + v, f + [[14 + j for j in g[::-1]] for g in f], 6)


def catena(a, b, z, d):
    p = [(a + (b - a) * k / 5, z - 0.13 * math.sin(math.pi * k / 5)) for k in range(6)]
    for u, v in zip(p, p[1:]):
        tube(FI, (u[0], u[1], d), (v[0], v[1], d), 0.011, seg=4)


def lampione(x, d):
    """lampione di ghisa a quattro lanterne su piedistallo di pietra."""
    pl = [(x - 0.30, d - 0.30), (x - 0.30, d + 0.30), (x + 0.30, d + 0.30), (x + 0.30, d - 0.30), (x - 0.30, d - 0.30)]
    box(LE, x - 0.30, x + 0.30, 0.0, 0.80, d - 0.30, d + 0.30)
    corsa(LE, pl, [(0.05, 0.0), (0.05, 0.10), (0.0, 0.14)], -0.1)
    corsa(LE, pl, [(0.0, 0.70), (0.03, 0.73), (0.06, 0.78), (0.06, 0.84), (0.0, 0.86)], -0.3)
    box(LE, x - 0.30, x + 0.30, 0.78, 0.86, d - 0.30, d + 0.30)
    lathe(FE, x, d, 0.86, [(0.0, 0.21), (0.10, 0.20), (0.14, 0.16), (0.72, 0.145), (0.76, 0.19), (0.82, 0.19), (0.86, 0.12), (0.98, 0.09), (1.10, 0.075), (1.16, 0.09), (1.20, 0.055), (2.55, 0.045), (2.60, 0.075), (2.72, 0.075), (2.76, 0.05), (3.32, 0.04)], seg=10)
    lontano_tornito(FE, x, d, [(0.86, 0.21), (1.0, 0.15), (1.65, 0.16), (1.9, 0.07), (3.4, 0.05), (4.18, 0.045)], 6)
    teatro.lanterna(x, 4.14, d, 0.74)
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * k / 3 + 0.35
        c, s = math.cos(a), math.sin(a)
        p = [(0.04, 3.62), (0.13, 3.50), (0.26, 3.46), (0.38, 3.52), (0.45, 3.66), (0.46, 3.80)]
        for (ra, za), (rb, zb) in zip(p, p[1:]):
            tube(FE, (x + ra * c, za, d + ra * s), (x + rb * c, zb, d + rb * s), 0.018, seg=5)
        teatro.lanterna(x + 0.46 * c, 3.78, d + 0.46 * s, 0.70)


def palma(x, d, rnd, k=1.0):
    """vaso di pietra con la palma nana: ventagli di foglie a punta."""
    lathe(TC, x, d, 0.05, [(0.0, 0.33 * k), (0.06, 0.36 * k), (0.42, 0.43 * k), (0.46, 0.47 * k), (0.55, 0.47 * k), (0.56, 0.40 * k), (0.50, 0.38 * k)], seg=16)
    lathe(ER, x, d, 0.05, [(0.44, 0.39 * k), (0.50, 0.37 * k), (0.53, 0.05)], seg=10)
    for i in range(19):
        a, e = 2.4 * i + rnd.uniform(-0.2, 0.2), rnd.uniform(0.35, 1.35)
        l = rnd.uniform(0.35, 0.78) * k
        ux, uz, ud = math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)
        c = (x + ux * l, 0.55 + uz * l, d + ud * l)
        tube(VD, (x, 0.52, d), c, 0.010, seg=3)
        t = (-math.sin(a), 0.0, math.cos(a))
        g = (-math.cos(a) * math.sin(e), math.cos(e), -math.sin(a) * math.sin(e))
        v, f = [], []
        for j in range(9):                                 # ventaglio: nove lamine doppie
            b = -1.25 + 2.5 * j / 8
            r = 0.36 * k * (1 - 0.18 * abs(b))
            u = [ux * math.cos(b) + t[0] * math.sin(b), uz * math.cos(b) + t[1] * math.sin(b), ud * math.cos(b) + t[2] * math.sin(b)]
            w = [t[m] * math.cos(b) - (ux, uz, ud)[m] * math.sin(b) for m in range(3)]
            o = len(v)
            m0 = [c[m] + u[m] * r * 0.45 for m in range(3)]
            v += [kit.P(*c), kit.P(*[m0[m] + w[m] * 0.028 * k for m in range(3)]), kit.P(*[c[m] + u[m] * r - g[m] * 0.05 for m in range(3)]), kit.P(*[m0[m] - w[m] * 0.028 * k for m in range(3)]), kit.P(*[m0[m] + g[m] * 0.012 for m in range(3)])]
            f += [[o, o + 1, o + 4], [o + 1, o + 2, o + 4], [o + 2, o + 3, o + 4], [o + 3, o, o + 4], [o, o + 3, o + 2, o + 1]]
        kit.add(VD, v, f)
        giro_ = [c]                                        # da lontano: lo stesso ventaglio piatto, a cinque punte, con due facce
        for j in range(9):
            b, q = -1.25 + 2.5 * j / 8, 0.36 * k * (1.0 if j % 2 == 0 else 0.55)
            giro_.append(tuple(c[m] + q * ((ux, uz, ud)[m] * math.cos(b) + t[m] * math.sin(b)) for m in range(3)))
        w = [kit.P(*p) for p in giro_]
        scultura.lontano(VD, w + w, [list(range(10)), list(range(10, 20))[::-1]], 1)


def cartello(x, d):
    tube(FE, (x, 0.0, d - 0.03), (x, 3.38, d - 0.03), 0.030, seg=6)
    box(BI, x - 0.32, x + 0.32, 2.45, 3.38, d, d + 0.018)
    box(MR, x - 0.30, x + 0.30, 2.47, 3.36, d + 0.004, d + 0.022)
    prisma(BI, [(x - 0.21, 2.86), (x + 0.21, 2.86), (x + 0.21, 3.28), (x - 0.21, 3.28)], d + 0.01, d + 0.025)
    prisma(BU, [(x - 0.10, 2.90), (x + 0.17, 2.90), (x + 0.17, 3.03), (x + 0.035, 3.14), (x - 0.10, 3.03)], d + 0.02, d + 0.028)
    prisma(BU, [(x - 0.17, 2.90), (x - 0.11, 2.90), (x - 0.11, 3.16), (x - 0.14, 3.23), (x - 0.17, 3.16)], d + 0.02, d + 0.028)
    for t, z in (("chiesa", 2.785), ("s. antonio", 2.70), ("di padova", 2.615), ("sec. XV", 2.53)):
        kit.inscription(t, x - 0.24, x + 0.24, z, 0.062, d + 0.0235, BI)


PALME = [(6.25, 2.80, 1.15), (7.15, 1.90, 1.05), (5.70, 1.45, 1.20)]
DF = 5.82                                                  # filo delle transenne
FERMI = [(-3.54, 1.02), (-2.20, 1.02), (-0.88, 1.02), (2.12, 1.04), (3.42, 1.05), (4.68, 1.05), (5.93, 1.05), (7.02, 0.92)]      # transenne sul davanti: centro e larghezza


def sagrato():
    dentro = [(7.87, 0.0), (7.87, 4.70), (7.75, 5.18), (7.42, 5.60), (6.98, 5.78), (-4.95, 5.80)]
    lastra(GR, [(-4.95, 0.0), (-4.95, 5.82), (6.99, 5.80), (7.435, 5.615), (7.77, 5.185), (7.89, 4.70), (7.89, 0.0)], -0.3, 0.05)
    for a, b, c, e in zip(SAG[1:], SAG[2:], dentro[1:], dentro):       # il cordolo di pietra chiara
        lastra(CO, [a, e, c, b], -0.35, 0.065)
    for c, w in FERMI:
        with piano((c - w / 2, DF), (c + w / 2, DF)) as h:
            archetto(h, 0.05, 0.0)
    for (c0, w0), (c1, w1) in zip(FERMI, FERMI[1:]):
        if c1 - c0 < 2:
            catena(c0 + w0 / 2, c1 - w1 / 2, 0.76, DF)
    lathe(FE, 0.05, DF, 0.05, [(0.0, 0.045), (0.94, 0.045), (0.95, 0.03), (0.99, 0.055), (1.04, 0.05), (1.08, 0.01)], seg=8)
    catena(FERMI[2][0] + 0.52, 0.05, 0.76, DF)
    for d in (4.6, 3.35, 2.1, 0.85):
        with piano((7.98, d + 0.50), (7.98, d - 0.50)) as h:
            archetto(h, 0.05, 0.0)
    lampione(-2.45, 5.36)
    lampione(2.22, 5.36)
    rnd = random.Random(33)
    for x, d, k in PALME:
        palma(x, d, rnd, k)
    cartello(7.88, 0.62)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in LAT:                                      # muro in due metà più l'architrave: in mezzo c'è la porta chiusa
            box(MU, *tra(s, 0.88, XM), -0.4, 12.0, -0.6, 0.0)
            box(LE, *tra(s, 1.84, 2.95), -0.4, 12.0, -0.1, 0.20)
            box(LE, *tra(s, 4.26, 4.86), -0.4, 12.0, -0.1, 0.10)
            box(CO, *tra(s, 1.12, 1.52), -0.4, 4.9, -0.1, 0.36)
            box(MU, *tra(s, 4.10, 5.05), 11.9, 13.2, -0.8, 0.12)
            box(LE, *tra(s, 4.36, 4.79), 13.2, 15.0, -0.55, -0.12)
            box(MU, *tra(s, 0.6, 2.1), 11.9, 14.6, -0.5, 0.0)
        box(MU, -0.9, 0.9, 3.57, 12.0, -0.6, 0.0)
        box(PO, -0.9, 0.9, -0.4, 3.6, -0.6, -0.30)
        box(GR, -0.88, 0.88, -0.1, 0.17, -0.35, 0.02)
        box(CO, -5.2, 5.2, 6.55, 6.8, -0.1, 0.55)
        box(CO, -5.2, 5.2, 11.75, 11.97, -0.1, 0.55)
        box(MU, -4.2, 4.2, 11.9, 12.75, -0.5, 0.0)
        box(MU, -0.61, 0.61, 11.9, 16.0, -0.6, 0.09)
        box(MU, 5.0, 8.62, -0.4, 6.6, -0.5, 0.0)
        box(MU, 5.0, 7.6, 6.5, 9.05, -0.5, 0.0)
        box(MU, 5.0, 5.95, 9.0, 11.5, -0.5, 0.0)
        box(PT, 6.6, 7.2, 9.0, 10.5, -0.5, 0.05)
        box(CV, XC, -5.05, -0.4, 10.6, -0.8, 0.05)
        box(PT, -5.32, -4.48, -0.4, 2.55, -0.1, 0.44)
        box(ER, XC, -4.92, -0.4, 0.68, 0.0, 6.02)
        lastra(LA, [(-XM, -0.5), (XM, -0.5), (XM, DN), (-XM, DN)], -0.4, 12.05)
        e = XM + 0.2
        v = [kit.P(x, z, d) for d in (-0.5, DN) for x, z in ((-e, 12.0), (0, COLMO), (e, 12.0))]
        kit.add(TE, v, [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])
        lastra(LA, [(-8.0, -0.7), (-XM, -0.7), (-XM, DN), (-8.0, DN)], -0.4, 9.93)
        lastra(LA, [(XC, -0.7), (-7.9, -0.7), (-7.9, DN), (XC, DN)], -0.4, 9.3)
        lastra(LA, [(XM - 0.1, -0.4), (8.62, -0.4), (8.62, DR), (XR, DR), (XR, DN), (XM - 0.1, DN)], -0.4, 6.5)
        lastra(LA, [(-12.5, DN), (XR, DN), (XR, DR), (-12.5, DR)], -0.4, 10.3)
        box(LA, -5.0, -4.2, 10.0, 13.8, -38.8, -34.2)
        lastra(GR, SAG[::-1], -0.4, 0.05)
        for c, w in FERMI:
            box(FE, c - w / 2, c + w / 2, 0.0, 1.11, DF - 0.04, DF + 0.04)
        for d in (4.6, 3.35, 2.1, 0.85):
            box(FE, 7.94, 8.02, 0.0, 1.11, d - 0.5, d + 0.5)
        for x, d in ((-2.45, 5.36), (2.22, 5.36)):
            box(LE, x - 0.34, x + 0.34, 0.0, 0.88, d - 0.34, d + 0.34)
            box(FE, x - 0.12, x + 0.12, 0.8, 4.8, d - 0.12, d + 0.12)
        for x, d, r in [(x, d, 0.45 * k) for x, d, k in PALME]:
            box(TC, x - r, x + r, 0.0, 0.62, d - r, d + r)
        box(FE, 7.84, 7.92, 0.0, 3.4, 0.55, 0.65)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------
def intonaco(m, seme, chiazze, colature, grana=0.03, tinta=(1.0, 0.94, 0.84), n=256):
    """intonaco dipinto a calce: chiazze larghe, dove il colore cambia verso `tinta`, colature d'acqua e grana fine."""
    rng = np.random.default_rng(seme)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
    def macchia(largo):                                    # rumore filtrato: chiazze tonde che si ripetono senza giunte
        q = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * np.exp(-(f / largo) ** 2)).real
        return q / (2.2 * q.std())
    a, b = macchia(3), macchia(9)
    k = 1 + chiazze * a + 0.5 * chiazze * b + grana * rng.standard_normal((n, n))
    riga = macchia(22)[:1] * np.linspace(1.0, 0.25, n)[:, None]
    k -= colature * np.clip(riga, 0, None)
    t = np.clip(0.5 + 0.8 * macchia(4), 0, 1)[..., None] * 0.6
    return salva(m, np.clip(np.array(kit.COLORS[m]) * k[..., None] * (1 - t + t * np.array(tinta)), 0, 1), FILE)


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
    muro()
    lesene(D)
    cornici()
    for s in LAT:
        riquadro(s * PC, False)
        riquadro(s * QC, True)
        conchiglia(D, s * PC, 4.26, 4.96, 0.30, 0.0)
        conchiglia(D, s * QC, 10.38, 10.96, 0.27, 0.0)
    porta()
    portale(D)
    tondo()
    finestrone(D)
    fastigio()
    muro_volute(D)
    convento()
    navata()
    vicolo()
    coro()
    sagrato()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.4
    ob["lod1_fermi"] = ",".join((MU, FR, LE, LA, CV, TE, TT, GR, VT, PA, MR, BI))
    ob["lod1_via"] = ",".join((SF, FI, VD))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1497, {
        SC: r(0.07), SF: r(0.07), CO: r(0.10), SP: r(0.26, 0.05), CA: r(0.11), SB: r(0.20, 0.03), PO: r(0.10, 0.0), LG: r(0.16, 0.004), VT: r(0.12, 0.0), FE: r(0.06, 0.0), FI: r(0.06, 0.0), GR: ("conci", 128, 4, 3, 0.07, 0.80, 0.10),
        TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.08), TT: ("conci", 128, 6, 6, 0.06, 0.88, 0.10), BR: r(0.20, 0.02), BU: r(0.05, 0.0), VD: r(0.22, 0.0), ER: r(0.24, 0.02), PT: ("conci", 128, 5, 3, 0.10, 0.74, 0.16), LU: r(0.03, 0.0),
        MR: r(0.03, 0.0), BI: r(0.02, 0.0), TC: r(0.14, 0.02)})
    for m, seme, ch, co, ti in ((MU, 3, 0.05, 0.05, (1.0, 0.95, 0.85)), (FR, 4, 0.06, 0.0, (1.0, 0.92, 0.78)), (LE, 5, 0.04, 0.05, (1.0, 0.98, 0.94)), (PA, 6, 0.06, 0.05, (1.0, 0.90, 0.80)), (LA, 7, 0.055, 0.075, (0.95, 0.93, 0.90)),
                                (CV, 8, 0.07, 0.17, (0.94, 0.94, 0.94))):
        img[m] = intonaco(m, seme, ch, co, tinta=ti)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
