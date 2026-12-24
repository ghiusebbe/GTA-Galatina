"""
Chiesa di Santo Stefano a Soleto (Trecento, voluta dagli Orsini del Balzo): facciata piccola d'intonaco rosa con gli archetti che scendono a scala,
il rosone a otto raggi col mezzo giro di foglie, il portale di pietra tarlata dal tempo e il campanile a vela; a sinistra il muro col portone ad arco.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/soleto_santo_stefano.blend --python Modelli/soleto_santo_stefano.py [-- bozza]
    blender -b Modelli/soleto_santo_stefano.blend --python Tools/blender_landmark.py -- esporta

Misure: sette foto risolte insieme e messe in scala sulla pianta (Tools/sorgenti/soleto_santo_stefano/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri delle foto (alla fine tutto si moltiplica per SCALA); x dall'asse della porta (a destra di chi guarda), d verso chi guarda, z = 0 poco sopra la soglia.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, corsa, cordone, lastra, nastro, sagoma, scolpisci, solido, su_faccia  # noqa: E402

ID = "soleto_santo_stefano"
P_ = "soss_"
IN, PI, PG, CR, FO, BI, TE, LE, VE, BU, FE, OM = (P_ + n for n in ("intonaco", "pietra", "spigoli", "tarlata", "foglie", "calce", "coppi", "portone", "vetro", "buio", "ferro", "ombra"))
kit.COLORS.update({
    IN: (0.765, 0.620, 0.505), PI: (0.815, 0.730, 0.580), PG: (0.665, 0.610, 0.505), CR: (0.700, 0.605, 0.450), FO: (0.765, 0.675, 0.510), BI: (0.900, 0.890, 0.860),
    TE: (0.660, 0.480, 0.370), LE: (0.315, 0.150, 0.095), VE: (0.110, 0.095, 0.085), BU: (0.055, 0.045, 0.040), FE: (0.130, 0.110, 0.100), OM: (0.250, 0.195, 0.140)})
kit.TILE.update({IN: 4.0, PI: 2.5, PG: 2.0, CR: 1.0, FO: 1.5, BI: 4.0, TE: 2.0, LE: 1.0, VE: 1.0, BU: 1.0, FE: 1.0, OM: 1.0})

A, B_ = (-10.0, -2.5), (10.0, -2.5)                        # il punto del luogo sta 2,5 m dietro la facciata
SCALA, SUOLO = 0.92, 0.20                                  # la strada è 20 cm sotto lo zero delle foto
GIU = -0.65
AX = 0.08                                                  # asse degli archetti
XL, XR = -3.35, 3.51                                       # spigoli della facciata
TL, TR = -1.38, 1.54                                       # torretta sotto il campanile
FO_ = -0.10                                                # piano del fondo, sotto gli archetti
caso = random.Random(1347)


def cerchio(x, z, r, n=24, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * math.pi * i / n), z + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def giro(x, z, r, a0, a1, n):
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def specchio(pts):
    return [(2 * AX - x, z) for x, z in pts][::-1]


# ---- archetti: ogni voce è il profilo interno, dalla mensola di sinistra a quella di destra (lato destro della facciata)
CENTRO = [(0.56, 6.95)] + giro(0.375, 7.43, 0.185, 0, 90, 5) + giro(AX, 7.62, 0.275, 8, 90, 7)
CENTRO = CENTRO[::-1]                                      # dalla chiave in giù
TRILOBO = [(0.76, 6.95)] + giro(0.85, 7.04, 0.09, 180, 85, 4) + giro(0.94, 7.17, 0.09, 200, -20, 8) + giro(1.03, 7.04, 0.09, 95, 0, 4) + [(1.12, 5.30)]
ARCHI = [
    [(1.24, 5.30), (1.24, 5.36), (1.255, 5.42), (1.29, 5.465), (1.335, 5.500), (1.375, 5.528), (1.41, 5.565), (1.445, 5.528), (1.485, 5.500), (1.53, 5.465), (1.565, 5.42), (1.58, 5.36), (1.58, 4.98)],
    [(1.78, 4.98)] + giro(1.95, 5.05, 0.17, 180, 0, 10) + [(2.12, 4.63)],
    [(2.34, 4.63), (2.34, 4.68), (2.355, 4.76), (2.40, 4.83), (2.46, 4.875), (2.52, 4.90), (2.58, 4.875), (2.64, 4.83), (2.685, 4.76), (2.70, 4.68), (2.70, 4.30)],
    [(2.93, 4.30)] + giro(3.085, 4.32, 0.155, 180, 0, 10) + [(3.24, GIU)]]
MENSOLE = [(1.06, 1.24, 5.36, 5.02), (1.56, 1.78, 5.05, 4.68), (2.12, 2.34, 4.70, 4.32), (2.71, 2.93, 4.37, 3.98)]
NUDO = [(XL, 6.00), (-2.86, 6.00), (TL + 0.04, 7.02)]      # filo del muro sotto la cornice, a sinistra


def muro():
    # fondo: porta e rosone bucati davvero
    bordo = [(XL, GIU), (-0.64, GIU), (-0.64, 2.76), (0.64, 2.76), (0.64, GIU), (XR, GIU), (XR, 5.96), (3.02, 5.96), (TR, 6.98), (1.36, 6.98), (1.36, 8.0), (-1.2, 8.0), (-1.2, 6.98), (TL, 6.98), (-2.86, 5.96), (XL, 5.96)]
    solido(IN, bordo, [(cerchio(0.11, 5.83, 0.46, 20), None)], -0.72, FO_)
    # davanti: il velo di muro che finisce in basso con gli archetti
    sotto = [p for a in ARCHI for p in a]
    k = 6 + 0                                              # chiave del primo archetto: qui la pietra della torretta lascia il posto all'intonaco
    destra = sotto[k:] + [(XR, GIU), (XR, 5.96), (3.02, 5.96), (TR + 0.02, 6.98), (1.41, 6.98)]
    solido(IN, destra, [], FO_ - 0.01, 0.0)
    solido(IN, specchio(destra), [], FO_ - 0.01, 0.0)
    mezzo = CENTRO + TRILOBO + sotto[:k + 1]
    solido(PI, specchio(mezzo)[:-1] + mezzo + [(1.41, 6.96), (TR, 6.96), (TR, 8.02), (TL, 8.02), (TL, 6.96), (2 * AX - 1.41, 6.96)], [], FO_ - 0.01, 0.0)


def ghiera(pts, largo=0.115):
    """la modanatura attorno a un archetto: fascia e due tondini."""
    off = lambda o: scultura.scosta(pts, o)
    nastro(PI, off(largo / 2), largo, -0.03, 0.018)
    for o, r in ((0.022, 0.022), (largo - 0.02, 0.020)):
        cordone(PI, [(x, z, 0.012) for x, z in off(o)], r, 0, seg=5)


def mensola(x0, x1, z1, z0, mat=PI, forte=1.0):
    h, p = z1 - z0, lambda d: d * forte
    kit.wedge(mat, x0, x1, [(-0.12, z1), (p(0.085), z1), (p(0.085), z1 - h * 0.17), (p(0.035), z1 - h * 0.27), (p(0.065), z1 - h * 0.33), (p(0.080), z1 - h * 0.40), (p(0.065), z1 - h * 0.47), (p(0.03), z1 - h * 0.52),
                           (p(0.03), z0 + h * 0.20), (p(0.055), z0 + h * 0.13), (p(0.045), z0), (-0.12, z0)][::-1])


def archetti():
    centro = specchio(CENTRO)[:-1] + CENTRO
    ghiera(centro, 0.10)
    for f in (lambda q: q, specchio):
        for a in [TRILOBO] + ARCHI:
            ghiera(f(a), 0.08 if a is TRILOBO else 0.115)
        for x0, x1, z1, z0 in MENSOLE + [(0.55, 0.75, 7.05, 6.70)]:
            (xa, _), (xb, _) = f([(x0, 0), (x1, 0)])
            mensola(min(xa, xb), max(xa, xb), z1, z0)


def spigoli():
    """cantonali di pietra grigia, mangiati verso il basso; a destra girano sul fianco."""
    for lato in (1, -1):
        z, i = 5.78, 0
        while z > GIU + 0.05:
            h = 0.25 + 0.17 * caso.random() if z > 4.6 else 0.36 + 0.16 * caso.random()
            z0 = max(GIU, z - h)
            largo = (0.54 if i % 3 != 2 else 0.30) if z0 > 4.62 else 0.145
            rode, m = (0.0, PG) if z0 > 2.6 else (0.016 * caso.random(), CR if i % 2 else PG)      # in basso la pietra è mangiata
            x1, x0 = XR + 0.014 - rode, XR - largo + 0.03 * caso.random() * (largo > 0.2)
            q = [(x0, 0.012), (x1 - 0.03, 0.014), (x1, -0.02), (x1 + 0.0, -0.24 - 0.22 * (i % 2)), (x0, -0.24 - 0.22 * (i % 2))]
            q = q if lato > 0 else [(2 * AX - x, d) for x, d in q][::-1]
            lastra(m, q, z0 + 0.008, z - 0.004)
            z, i = z0, i + 1
    # conci scoperti sulla torretta e croste d'intonaco
    for x0, x1, z0, z1, m in ((1.40, 1.66, 6.10, 6.42, PI), (1.40, 1.58, 5.72, 6.02, PI), (-1.62, -1.20, 6.02, 6.36, PI), (-1.45, -1.20, 6.42, 6.80, PI), (-0.16, 0.10, 7.98, 8.0, PI), (0.62, 1.05, 7.42, 7.70, IN), (-1.30, -0.80, 7.46, 7.72, IN),
                              (1.16, 1.40, 7.30, 7.62, IN), (-0.95, -0.62, 7.76, 7.98, IN), (1.20, 1.38, 5.80, 6.10, IN), (-1.2, -1.04, 5.75, 5.98, IN)):
        n = 11
        prisma(m, [((x0 + x1) / 2 + (x1 - x0) / 2 * c * (0.88 + 0.12 * caso.random()), (z0 + z1) / 2 + (z1 - z0) / 2 * s * (0.86 + 0.14 * caso.random())) for c, s in
                   ((max(-1, min(1, 1.35 * math.cos(2 * math.pi * i / n))), max(-1, min(1, 1.35 * math.sin(2 * math.pi * i / n)))) for i in range(n))], -0.02, 0.007)


def cornici():
    prof = [(0.0, 0.0), (0.06, 0.03), (0.10, 0.03), (0.13, 0.08), (0.18, 0.13), (0.27, 0.14), (0.285, 0.02)]
    sx = [(XL - 0.10, 5.80), (-2.90, 5.80), (TL + 0.02, 6.86)]
    dx = [(TR - 0.02, 6.86), (3.06, 5.80), (XR + 0.10, 5.80)]
    for l in (sx, dx):
        sagoma(PI, l, prof, 0.0, -0.74)
    for x, s in ((XL, -1), (XR, 1)):                       # il giro sul fianco
        for h0, h1, o in ((0.03, 0.12, 0.035), (0.10, 0.20, 0.08), (0.17, 0.283, 0.135)):
            box(PI, min(x, x + s * o), max(x, x + s * o), 5.80 + h0, 5.80 + h1, -0.78, o)
    pl = [(TL, -0.64), (TL, 0.0), (TR, 0.0), (TR, -0.64)]
    m = [(0.0, 8.00), (0.03, 8.02), (0.03, 8.07), (0.07, 8.10), (0.12, 8.18), (0.15, 8.24), (0.15, 8.34), (0.02, 8.38)]
    corsa(PI, pl, m, -0.35)
    corsa(PI, [(TR, -0.64), (TL, -0.64)], m, -0.35)
    box(PI, TL, TR, 6.6, 8.37, -0.64, -0.30)
    box(PI, TL, -1.2, 6.6, 8.1, -0.64, -0.02)
    box(PI, 1.36, TR, 6.6, 8.1, -0.64, -0.02)


_RETE = np.random.default_rng(1347).uniform(-1, 1, (64, 64))


def rumore(x, z, passo):
    """rumore morbido fra -1 e 1: le macchie sono grandi `passo`."""
    x, z = x / passo + 200.3, z / passo + 200.7
    i, k = int(x), int(z)
    a, b = x - i, z - k
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    q = lambda m, n: _RETE[(i + m) % 64, (k + n) % 64]
    return (q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b


def vermi(x, z, passo, fondo):
    """pietra mangiata dal sale: creste sottili che girano attorno a buche irregolari."""
    k = abs(0.7 * rumore(x, z, passo) + 0.45 * rumore(z + 7, x, passo * 0.55))
    return -fondo * min(1.0, k / 0.30) + 0.006 * rumore(x, z, 0.2)


def rilievo(mat, dove, nu, nv, d0):
    """superficie a griglia: dove(u, v) = (x, z, d) con u, v da 0 a 1; i bordi scendono fino a d0."""
    P, v = [[dove(i / nu, k / nv) for k in range(nv + 1)] for i in range(nu + 1)], []
    for i in range(nu + 1):
        for k in range(nv + 1):
            v.append(kit.P(*P[i][k]))
    q = lambda i, k: i * (nv + 1) + k
    f = [[q(i, k), q(i + 1, k), q(i + 1, k + 1), q(i, k + 1)] for i in range(nu) for k in range(nv)]
    giro_ = [(i, 0) for i in range(nu)] + [(nu, k) for k in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, k) for k in range(nv, 0, -1)]
    o, n = len(v), len(giro_)
    v += [kit.P(P[i][k][0], P[i][k][1], d0) for i, k in giro_]
    f += [[o + a, o + (a + 1) % n, q(*giro_[(a + 1) % n]), q(*giro_[a])] for a in range(n)] + [[o + a for a in range(n)][::-1]]
    kit.add(mat, v, f)


def tarlata(mat, x0, x1, z0, z1, d0, d1, passo=0.085, fondo=0.045, lato=0.034):
    nu, nv = max(3, round((x1 - x0) / lato)), max(3, round((z1 - z0) / lato))

    def dove(u, w):
        bordo = u in (0.0, 1.0) or w in (0.0, 1.0)
        a, b = (0, 0) if bordo else (lato * 0.32 * caso.uniform(-1, 1), lato * 0.32 * caso.uniform(-1, 1))
        x, z = x0 + (x1 - x0) * u + a, z0 + (z1 - z0) * w + b
        return x, z, d1 + vermi(x, z, passo, fondo) * (0.4 if bordo else 1.0)
    rilievo(mat, dove, nu, nv, d0)


def porta():
    d = -0.44
    box(BU, -0.66, 0.66, -0.2, 2.80, d - 0.12, d - 0.05)
    box(PI, -0.70, 0.70, GIU, -0.17, -0.72, 0.10)          # soglia
    for x0, x1 in ((-0.635, -0.006), (0.006, 0.635)):
        solido(LE, rett(x0, x1, -0.17, 2.755), [(rett(x0 + 0.10, x1 - 0.10, 2.10, 2.66), None)], d - 0.05, d)
        prisma(VE, rett(x0 + 0.08, x1 - 0.08, 2.08, 2.68), d - 0.045, d - 0.035)
        for k in range(1, 4):
            x = x0 + 0.10 + (x1 - x0 - 0.20) * k / 4
            box(FE, x - 0.008, x + 0.008, 2.10, 2.66, d - 0.035, d - 0.015)
        for z in (2.24, 2.38, 2.52):
            box(FE, x0 + 0.10, x1 - 0.10, z - 0.008, z + 0.008, d - 0.035, d - 0.015)
        for z0, z1 in ((0.05, 0.52), (0.66, 1.28), (1.42, 1.98)):
            anello(LE, rett(x0 + 0.15, x1 - 0.15, z0 + 0.07, z1 - 0.07), rett(x0 + 0.08, x1 - 0.08, z0, z1), [(0, d - 0.01), (0.2, d + 0.03), (0.7, d + 0.012), (1, d + 0.025), (1, d - 0.01)])
        box(LE, x0, x1, 2.02, 2.07, d, d + 0.03)
        kit.ball(FE, x1 - 0.06 if x0 < 0 else x0 + 0.06, 1.35, d + 0.04, 0.032, 8)


def portale():
    cx, cz = 0.05, 3.98
    # stipiti a conci tarlati, a scala verso il vano
    for s, x0, x1 in ((-1, -0.98, -0.64), (1, 0.64, 1.10)):
        z, i = -0.20, 0
        while z < 2.74:
            h = min(caso.uniform(0.34, 0.60), 2.76 - z)
            h = 2.76 - z if 2.76 - z - h < 0.15 else h
            a = caso.uniform(-0.015, 0.02)
            liscio = i % 3 == (0 if s < 0 else 2)
            xa, xb = (x0 - a, x1) if s < 0 else (x0, x1 + a)
            if liscio:
                box(FO, xa, xb, z + 0.006, z + h, -0.50, 0.045 + a)
            else:
                tarlata(CR, xa, xb, z + 0.006, z + h, -0.50, 0.060 + a, 0.10, 0.055, 0.042)
            z, i = z + h, i + 1
    # architrave: due fasce di trafori consumati e il giro di foglie che sta sopra
    tarlata(CR, -0.80, 0.82, 2.765, 3.225, -0.50, 0.060, 0.062, 0.050, 0.027)
    tarlata(CR, -0.80, 0.82, 3.235, 3.455, -0.50, 0.080, 0.058, 0.045, 0.027)
    box(CR, -0.62, 0.64, 2.78, 2.80, 0.0, 0.066)
    box(PI, -0.82, 0.84, 3.445, 3.485, -0.30, 0.09)
    def fronda(u, w):                                      # foglie aperte a ventaglio, sbocconcellate
        x, alto = -0.60 + 1.30 * u, 0.27 - 0.62 * (u - 0.5) ** 2
        ap = (u - 0.5) * 0.10 * w
        s = u * 13 + 0.35 * rumore(x, w * 0.3, 0.08) + 0.35 * abs(2 * w - 1)
        ramo = abs((s * 2) % 2 - 1)                          # 0 nel solco, 1 sulla costola
        return x + ap, 3.475 + alto * w, 0.015 + 0.075 * ramo * (0.6 + 0.4 * math.sin(math.pi * w)) - 0.035 * max(0, rumore(x, w * 0.27, 0.05)) + 0.02 * w
    rilievo(FO, fronda, 60, 6, -0.25)
    box(PI, -1.00, -0.80, 3.00, 3.47, -0.2, 0.015)         # pilastrini ai lati dell'architrave
    box(PI, -0.965, -0.925, 3.02, 3.45, 0.0, 0.045)
    box(PI, -0.875, -0.835, 3.02, 3.45, 0.0, 0.045)
    tarlata(CR, -1.22, -1.00, 3.0, 3.47, -0.2, 0.055, 0.10, 0.050, 0.040)
    tarlata(CR, 0.82, 1.12, 2.765, 3.97, -0.4, 0.055, 0.10, 0.050, 0.040)
    tarlata(CR, -0.98, -0.80, 2.765, 2.995, -0.2, 0.055, 0.10, 0.050, 0.040)
    tarlata(CR, -0.94, -0.64, 3.485, 3.97, -0.4, 0.055, 0.10, 0.050, 0.040)
    # lunetta e archivolti
    arc = lambda r, n=28: giro(cx, cz, r, 180, 0, n) + [(cx + r, 3.40), (cx - r, 3.40)]
    prisma(IN, arc(0.70), -0.40, -0.17)
    r0, r1 = 0.645, 1.17
    t = lambda r: (r - r0) / (r1 - r0)
    prof = [(t(r), e) for r, e in ((0.645, -0.25), (0.645, 0.0), (0.665, 0.03), (0.69, 0.02), (0.72, -0.03), (0.87, 0.005), (0.89, 0.045), (0.915, 0.05), (0.935, 0.02), (0.96, -0.01), (1.04, 0.005), (1.11, 0.06), (1.17, 0.085), (1.17, -0.15))]
    m = len(prof)
    v = [kit.P(cx + (r0 + (r1 - r0) * q) * math.cos(a), cz + (r0 + (r1 - r0) * q) * math.sin(a), e) for a in (math.pi * i / 32 for i in range(33)) for q, e in prof]
    f = [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(32) for k in range(m)]
    kit.add(FO, v, f + [list(range(m))[::-1], list(range(32 * m, 33 * m))])
    def ghiera_(ra, rb, base, forma):
        def dove(u, w):
            a, q = math.pi * (1 - u), ra + (rb - ra) * w
            return cx + q * math.cos(a), cz + q * math.sin(a), base + forma(u, w, a, q)
        return dove

    def foglie(u, w, a, q):                                # giro di foglie ridotto a bozze e creste
        s = (u * 26 + 0.35 * w) % 1.0
        return 0.030 * math.sin(math.pi * s) + vermi(u * 2.6, w * 0.2, 0.085, 0.045)
    rilievo(FO, ghiera_(0.695, 0.885, 0.0, foglie), 120, 5, -0.12)

    def larga(u, w, a, q):                                 # gola larga coi giunti dei conci; ai lati resta l'intaglio, in cima è liscia
        giunto = 0.020 if abs((u * 13 + 0.2) % 1.0 - 0.5) < 0.05 else 0.0
        vivo = min(1.0, abs(u - 0.47) * 3.2)
        return -0.030 * math.sin(math.pi * w) - giunto + vivo * vermi(u * 3.4, w * 0.24, 0.10, 0.045)
    rilievo(FO, ghiera_(0.935, 1.135, 0.040, larga), 84, 5, -0.10)
    passi = 132                                            # frangia: una fascia fitta di costole piegate, consumata in cima a sinistra
    v = []
    for i in range(passi + 1):
        a = math.pi * i / passi
        viva = (0.35 if 1.75 < a < 2.05 else (0.75 if a > 2.05 else 1.0)) * (0.80 + 0.25 * rumore(a, 0, 0.13))
        solco = 0.0 if i % 2 else 1.0
        re = 1.185 + (0.060 + 0.022 * math.sin(a * 11) * viva) * viva + 0.006 * solco
        for q, w, e in ((1.13, 0, 0.03), (1.145, 0, 0.080 - 0.008 * solco), (1.19, 0.03, 0.075 + 0.030 * solco * viva), (re, 0.07, 0.045 + 0.022 * solco * viva), (re - 0.01, 0.07, -0.13), (1.13, 0, -0.13)):
            b = min(math.pi, a + w * (1 if a < 3.0 else 0))
            v.append(kit.P(cx + q * math.cos(b), cz + q * math.sin(b), e))
    f = [[i * 6 + k, (i + 1) * 6 + k, (i + 1) * 6 + (k + 1) % 6, i * 6 + (k + 1) % 6] for i in range(passi) for k in range(6)]
    kit.add(CR, v, f + [list(range(6))[::-1], list(range(passi * 6, passi * 6 + 6))])
    for s, x0, x1 in ((-1, -1.32, -1.06), (1, 1.14, 1.46)):    # foglie voltate ai due capi
        tarlata(CR, x0, x1, 3.98, 4.06, -0.12, 0.09, 0.06, 0.03)
        xe = x0 if s < 0 else x1
        box(PI, min(xe, xe - s * 0.055), max(xe, xe - s * 0.055), 4.0, 4.29, -0.12, 0.13)
        o = (x1 if s < 0 else x0, 4.05)
        prisma(BU, [o, (xe - s * 0.05, 4.05), (xe - s * 0.05, 4.27), (o[0], 4.24)], -0.12, 0.05)
        for k in range(8):
            a = math.radians(4 + 78 * k / 7)
            ln = min((x1 - x0 - 0.06) / max(0.2, math.cos(a)), 0.22 / max(0.2, math.sin(a)))
            tube(FO, (*o, 0.05), (o[0] + s * ln * math.cos(a), o[1] + ln * math.sin(a), 0.115), 0.010, 0.017, seg=4)
    # resti del protiro: due mensole col leone ormai senza forma
    leone = scolpisci("soss_leone", [("b", (0, 0.045, -0.05), (0.14, 0.045, 0.20)), ("u", (0.0, 0.20, 0.0), (0.095, 0.11, 0.17)), ("u", (0.03, 0.27, 0.13), (0.075, 0.085, 0.075)), ("c", (-0.05, 0.08, 0.10), (-0.05, 0.20, 0.06), 0.035, 0.05),
                                     ("c", (0.06, 0.08, 0.11), (0.05, 0.20, 0.08), 0.035, 0.045), ("b", (0, 0.10, -0.18), (0.13, 0.10, 0.05))], 0.018, 420, 2)
    scultura.posa(CR, leone, 1.32, 2.99, 0.03)
    scultura.posa(CR, leone, -1.36, 2.98, 0.03, 0.98, -1, 0.85)
    # zoccoletti accanto alla porta
    for x0, x1 in ((-1.10, -0.65), (0.65, 1.14)):
        kit.wedge(PG, x0, x1, [(-0.4, GIU), (0.15, GIU), (0.15, 0.26), (0.11, 0.33), (0.10, 0.38), (-0.4, 0.38)][::-1])


def zoccolo():
    for x0, x1 in ((XL - 0.0, -1.10), (1.14, XR + 0.0)):
        kit.wedge(PG, x0, x1, [(-0.2, GIU), (0.0, GIU), (0.0, 0.17), (-0.03, 0.19), (-0.03, 0.25), (0.0, 0.27), (0.0, 0.33), (-0.06, 0.39), (-0.2, 0.39)][::-1])


def rosone():
    x, z, n = 0.11, 5.83, 32
    fori = []
    for i in range(24):                                    # tre giri di trafori: gocce grandi e buchi piccoli
        a = 2 * math.pi * (i + 0.5) / 24
        g = lambda r, w: (x + r * math.cos(w), z + r * math.sin(w))
        fori.append(([g(0.458, a - 0.035), g(0.452, a + 0.035), g(0.500, a + 0.090), g(0.530, a + 0.030), g(0.508, a - 0.065)][::1], -0.150))
        for r, b, q in ((0.556, a - 0.070, 0.017), (0.560, a + 0.075, 0.019)):
            c = g(r, b)
            fori.append((cerchio(*c, q, 5, a), -0.140))
    solido(FO, cerchio(x, z, 0.60, 48), [(cerchio(x, z, 0.425, n), None)] + fori, -0.24, -0.050)
    r = lambda q: (q - 0.40) / 0.045
    anello(PI, cerchio(x, z, 0.400, n), cerchio(x, z, 0.445, n), [(0, -0.35), (0, -0.055), (0.5, -0.028), (1, -0.045), (1, -0.35)])
    anello(PI, cerchio(x, z, 0.590, 40), cerchio(x, z, 0.650, 40), [(0, -0.20), (0, -0.042), (0.35, -0.012), (0.65, -0.022), (1, -0.070), (1, -0.20)])
    prisma(BU, cerchio(x, z, 0.455, 20), -0.42, -0.34)
    anello(OM, cerchio(x, z, 0.44, 24), cerchio(x, z, 0.60, 24), [(0, -0.16), (0, -0.092), (1, -0.092), (1, -0.16)])
    anello(PI, cerchio(x, z, 0.045, 12), cerchio(x, z, 0.080, 12), [(0, -0.24), (0, -0.13), (0.5, -0.115), (1, -0.13), (1, -0.24)])
    for i in range(8):                                     # otto colonnine: capitello verso il cerchio, base verso il mozzo
        a = math.radians(24 + 45 * i)
        c, s = math.cos(a), math.sin(a)
        p = lambda q: (x + q * c, z + q * s, -0.185)
        tube(FO, p(0.07), p(0.115), 0.030, 0.022, seg=6)
        tube(FO, p(0.115), p(0.315), 0.022, 0.024, seg=6)
        tube(FO, p(0.315), p(0.41), 0.026, 0.055, seg=6)
    # mezza corona: a destra le palmette vive e bucate, a sinistra la pietra è liscia dal tempo
    rx = lambda a: 0.90 + 0.05 * abs(math.cos(a)) - (0.10 * (-math.cos(a)) if math.cos(a) < 0 else 0)
    e = lambda q, a: (x + q * math.cos(a), z + 0.04 + q * math.sin(a))
    a0, a1 = math.radians(1), math.radians(179)
    n = 36
    est, dent = [e(rx(a), a) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))], [e(0.645, a) for a in (a1 + (a0 - a1) * i / n for i in range(n + 1))]
    fori, palme = [], 6
    for i in range(palme):
        a = math.radians(9 + 90 * i / (palme - 1))
        for q, b, s in ((0.70, 0.112, 0.022), (0.775, 0.125, 0.020), (0.845, 0.118, 0.016)):
            fori.append((cerchio(*e(q, a + b), s, 6), -0.085))
    solido(FO, est + dent, fori, -0.14, -0.045)
    anello_ = [(0.0, -0.10), (0.0, -0.02), (0.018, 0.005), (0.045, 0.0), (0.055, -0.05)]
    v = [kit.P(*e(rx(a) - q, a), dd * (1.0 if a < 1.75 else 0.6)) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1)) for q, dd in anello_]
    f = [[i * 5 + (k + 1) % 5, (i + 1) * 5 + (k + 1) % 5, (i + 1) * 5 + k, i * 5 + k] for i in range(n) for k in range(5)]
    kit.add(FO, v, f + [list(range(5)), list(range(n * 5, n * 5 + 5))[::-1]])
    for i in range(palme):
        a = math.radians(9 + 90 * i / (palme - 1))
        for j in range(-4, 5):
            b = a + j * 0.037
            tube(PI, (*e(0.665, a - 0.01 + j * 0.004), -0.045), (*e(rx(b) - 0.022, b), -0.004 - 0.003 * abs(j)), 0.008, 0.017, seg=4)
    def consumata(u, w):
        a = math.radians(108 + 70 * u)
        q = 0.665 + (rx(a) - 0.05 - 0.665) * w
        s = (u * 5.0 + 0.5 * abs(2 * w - 1)) % 1.0
        return (*e(q, a), -0.050 + 0.022 * s + vermi(u, w * 0.2, 0.09, 0.022))
    rilievo(FO, consumata, 30, 6, -0.13)
    box(PI, 1.06, 1.125, 5.90, 6.16, -0.12, 0.035)
    box(PI, -0.98, -0.72, 5.89, 6.03, -0.12, -0.03)
    # il fiore e il capitello in cima, che sporge
    pr = [(6.62, 0.075, 0.00), (6.70, 0.11, 0.04), (6.78, 0.085, 0.06), (6.80, 0.12, 0.10), (6.86, 0.115, 0.11), (6.87, 0.13, 0.14), (6.92, 0.125, 0.15), (6.93, 0.14, 0.18), (6.99, 0.135, 0.19), (7.00, 0.155, 0.23), (7.06, 0.15, 0.24), (7.07, 0.17, 0.28), (7.13, 0.165, 0.27)]
    v = [kit.P(0.05 + sx * w * 0.64, zz, dd * (0.8 if dd > 0 else 1)) for zz, w, dp in pr for sx, dd in ((-1, -0.12), (1, -0.12), (1, dp), (-1, dp))]
    f = [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for i in range(len(pr) - 1) for k in range(4)]
    kit.add(PI, v, f + [[3, 2, 1, 0], [len(v) - 4 + k for k in range(4)]])
    for j in (-1, 0, 1):
        tube(FO, (0.05, 6.60, 0.02), (0.05 + 0.08 * j, 6.74, 0.085), 0.018, 0.026, seg=5)


def campanile():
    d0, d1, z0 = -0.55, 0.0, 8.36
    fine = lambda x, r, z: giro(x, z, r, 180, 0, 12)
    r, za = 0.262, 9.70
    corpo = [(-1.25, z0), (-0.53, z0), (-0.53, za)] + fine(-0.268, r, za)[1:-1] + [(-0.006, za), (-0.006, z0), (0.33, z0), (0.33, za)] + fine(0.592, r, za)[1:-1] + [(0.854, za), (0.854, z0), (1.52, z0), (1.52, 9.70), (1.45, 9.70), (1.45, 10.34), (1.16, 10.36),
             (0.19, 11.42), (-0.80, 10.33), (-1.12, 10.33), (-1.12, 9.70), (-1.25, 9.70)]
    solido(PI, corpo, [(cerchio(*c, 0.07, 10), -0.14) for c in ((0.20, 10.94), (0.19, 10.38), (-0.93, 10.04), (1.29, 10.08))], -0.33, d1)
    for x0, x1 in ((-1.25, -0.56), (0.88, 1.52)):
        box(PI, x0, x1, z0, 9.70, d0, -0.05)
    box(PI, -1.12, -0.80, 9.70, 10.33, d0, -0.05)
    box(PI, 1.16, 1.45, 9.70, 10.36, d0, -0.05)
    for c in ((0.20, 10.94), (0.19, 10.38), (-0.93, 10.04), (1.29, 10.08)):
        prisma(BU, cerchio(*c, 0.068, 10), -0.15, -0.125)
    for x in (-0.268, 0.592):                              # ghiere sopra i fornici
        nastro(PI, giro(x, za, r + 0.045, 180, 0, 14), 0.075, -0.05, 0.035)
    # pilastri in fuori con la nicchia a punta, davanti e di fianco
    nic = lambda x, w, a, b: [(x - w, a), (x + w, a), (x + w, b), (x + w * 0.8, b + w * 0.6), (x + w * 0.42, b + w * 1.05), (x, b + w * 1.35), (x - w * 0.42, b + w * 1.05), (x - w * 0.8, b + w * 0.6), (x - w, b)]
    for x0, x1, c in ((-1.27, -0.55, -0.93), (0.87, 1.54, 1.20)):
        n = nic(c, 0.145, z0 + 0.05, 9.12)
        solido(PI, rett(x0, x1, z0, 9.58), [(n, 0.0)], -0.05, 0.055)
        nastro(PI, scultura.scosta(n[1:3] + n[3:] + [n[0]], -0.03)[::-1], 0.035, 0.04, 0.068)
        pl = [(x0, -0.52), (x0, 0.045), (x1, 0.045), (x1, -0.52)]
        corsa(PI, pl, [(0.0, 9.55), (0.02, 9.57), (0.02, 9.61), (0.06, 9.67), (0.075, 9.70), (0.075, 9.77), (0.0, 9.80)], -0.25)
        corsa(PI, [(x1, -0.55), (x0, -0.55)], [(0.0, 9.55), (0.06, 9.67), (0.075, 9.70), (0.075, 9.77), (0.0, 9.80)], -0.25)
        corsa(PI, [(x0 - 0.02, -0.59), (x0 - 0.02, 0.06), (x1 + 0.02, 0.06), (x1 + 0.02, -0.59)], [(0.02, z0), (0.02, z0 + 0.05), (0.0, z0 + 0.08)], -0.2)
    corsa(PI, [(-0.006, 0.0), (0.33, 0.0)], [(0.0, 9.52), (0.03, 9.56), (0.03, 9.66), (0.0, 9.69)], -0.33)
    for p, q in (((1.52, 0.0), (1.52, -0.55)), ((-1.25, -0.55), (-1.25, 0.0))):
        w, base = su_faccia(p, q)
        n = nic(0.0, 0.12, z0 + 0.12, 9.10)
        solido(PI, rett(-w, w, z0, 9.56), [(n, -0.015)], -0.05, 0.030)
        nastro(PI, scultura.scosta(n[1:3] + n[3:] + [n[0]], -0.025)[::-1], 0.03, 0.02, 0.042)
        kit.frame[:] = base
    # cornicette del timpano e spioventi
    pr = [(0.0, 0.0), (0.03, 0.03), (0.06, 0.06), (0.115, 0.075), (0.125, 0.0)]
    for l in ([(-1.13, 10.23), (-0.79, 10.23), (0.195, 11.33)], [(0.195, 11.33), (1.15, 10.27), (1.46, 10.27)]):
        sagoma(PI, l, pr, 0.0, -0.37)
    for x, s in ((-1.12, -1), (1.45, 1)):
        for a, b, o in ((0.04, 0.10, 0.045), (0.08, 0.125, 0.075)):
            z = 10.23 if s < 0 else 10.27
            box(PI, min(x, x + s * o), max(x, x + s * o), z + a, z + b, -0.62, o)


def navata():
    x0, x1, c, y0, y1 = -2.95, 2.15, -0.40, -0.72, -7.90
    zg, zc = 4.95, 6.40
    for a, b in ((x0, x0 + 0.5), (x1 - 0.5, x1)):
        box(BI, a, b, GIU, zg, y1, y0 + 0.02)
    prisma(BI, [(x0, GIU), (x1, GIU), (x1, zg), (c, zc), (x0, zg)], y1, y1 + 0.55)
    for l in ([(x0 - 0.14, zg - 0.07), (c, zc)], [(c, zc), (x1 + 0.14, zg - 0.07)]):
        (xa, za), (xb, zb) = l
        nastro(TE, [(xa, za + 0.05), (xb, zb + 0.05)], 0.12, y1 - 0.12, y0 + 0.02)
    tube(TE, (c, zc + 0.10, y1 - 0.12), (c, zc + 0.10, y0), 0.09, seg=6)
    box(IN, XL, x0 + 0.1, GIU, 5.80, -0.78, -0.70)
    box(IN, x1 - 0.1, XR, GIU, 5.80, -0.78, -0.70)


def portone():
    """il muro bianco accanto, con l'arco e il cancello del cortile."""
    x0, x1, zt, d1, d0 = -7.55, XL, 5.45, 0.03, -0.45
    c, r, zs = -4.95, 0.88, 2.62
    solido(BI, [(x0, GIU), (c - r, GIU), (c - r, zs)] + giro(c, zs, r, 180, 0, 16)[1:-1] + [(c + r, zs), (c + r, GIU), (x1, GIU), (x1, zt), (x0, zt)], [], d0, d1)
    box(PG, x0, x1 - 0.02, zt, zt + 0.07, d0 - 0.05, d1 + 0.07)
    larghi = [0.30 + 0.14 * caso.random() for _ in range(40)]
    v, i = [(180 - 180 * k / 11, 180 - 180 * (k + 1) / 11) for k in range(11)], 0
    for a, b in v:                                         # conci dell'arco, disuguali
        g = larghi[i]; i += 1
        prisma(PI, giro(c, zs, r - 0.012, a, b + 0.25, 2) + giro(c, zs, r + g, b + 0.25, a, 2), d0, d1 + 0.02)
    for s in (-1, 1):
        z = GIU
        while z < zs - 0.02:
            h = min(caso.uniform(0.32, 0.5), zs - z)
            g = larghi[i % 40]; i += 1
            xa, xb = c + s * (r - 0.012), c + s * (r + g)
            box(PI, min(xa, xb), max(xa, xb), z + 0.006, z + h, d0, d1 + 0.02)
            z += h
    for s in (-1, 1):
        xa, xb = c + s * 0.01, c + s * (r - 0.01)
        box(FE, min(xa, xb), max(xa, xb), -0.16, 2.50, -0.30, -0.25)
        for za, zb in ((0.0, 1.05), (1.20, 2.35)):
            anello(FE, rett(min(xa, xb) + 0.16, max(xa, xb) - 0.16, za + 0.06, zb - 0.06), rett(min(xa, xb) + 0.10, max(xa, xb) - 0.10, za, zb), [(0, -0.26), (0, -0.225), (1, -0.225), (1, -0.26)])
    box(PG, c - r, c + r, GIU, -0.17, d0, 0.05)
    tube(FE, (x0 + 0.12, GIU, 0.09), (x0 + 0.12, zt - 0.1, 0.09), 0.05, seg=8)
    tube(BI, (XL - 0.09, GIU, 0.075), (XL - 0.09, zt - 0.02, 0.075), 0.035, seg=6)


def masse():
    def f():
        lastra(IN, [(XL, 0.03), (XR, 0.03), (XR, -0.8), (2.15, -0.8), (2.15, -7.9), (-2.95, -7.9), (-2.95, -0.8), (XL, -0.8)], GIU, 5.9)
        box(IN, TL, TR, 5.9, 11.0, -0.55, 0.0)
        box(IN, -7.55, XL, GIU, 5.5, -0.45, 0.03)
        for x0, x1 in ((-1.10, -0.65), (0.65, 1.14)):
            box(IN, x0, x1, GIU, 0.38, -0.2, 0.14)
        for x in (-1.36, 1.32):
            box(IN, x - 0.13, x + 0.13, 2.98, 3.3, -0.2, 0.18)
    solo_urto(f)


def macchia(rng, n, celle):
    a = rng.uniform(-1, 1, (celle, celle))
    i = np.arange(n) * celle / n
    i0, t = i.astype(int) % celle, i % 1
    t = t * t * (3 - 2 * t)
    r = lambda m: m[i0] * (1 - t)[:, None] + m[(i0 + 1) % celle] * t[:, None]
    return r(r(a).T).T


def intonaco(seme):
    """intonaco rosa antico: chiazze ocra e chiare, crepe, qualche goccia rosso scuro."""
    n, rng = 256, np.random.default_rng(seme)
    m = lambda *q: sum(k * macchia(rng, n, c) for k, c in q)
    t = np.array(kit.COLORS[IN]) * (1 + m((0.05, 4), (0.05, 16), (0.03, 64)) + rng.uniform(-0.035, 0.035, (n, n)))[..., None]
    for colore, soglia, forza in (((0.820, 0.715, 0.590), 0.18, 0.60), ((0.690, 0.490, 0.350), 0.28, 0.55), ((0.480, 0.265, 0.230), 0.62, 0.8)):
        q = forza * np.clip((m((0.55, 4), (0.35, 8), (0.25, 32), (0.18, 64)) - soglia) * 2.6, 0, 1)[..., None]
        t = t * (1 - q) + np.array(colore) * q
    c = np.abs(m((0.6, 8), (0.4, 16), (0.2, 64)))
    return t * np.where((c < 0.012) & (macchia(rng, n, 8) > 0.1), 0.84, 1.0)[..., None]


def pietra(nome, seme, scuro, quanto, punti):
    """pietra leccese vecchia: fondo caldo, licheni e nero in chiazze, buchetti."""
    n, rng = 256, np.random.default_rng(seme)
    m = lambda *q: sum(k * macchia(rng, n, c) for k, c in q)
    t = np.array(kit.COLORS[nome]) * (1 + m((0.05, 4), (0.05, 16), (0.05, 64)) + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    q = 0.7 * np.clip((m((0.6, 8), (0.4, 32), (0.3, 64)) - quanto) * 2.2, 0, 1)[..., None]
    t = t * (1 - q) + np.array(scuro) * q
    if nome in (CR, FO):                                   # vermicolature: solchi scuri che girano attorno alle creste
        k = np.abs(m((0.7, 32), (0.45, 64)))
        t = t * (1 - (0.42 if nome == CR else 0.26) * np.clip(1 - k / 0.10, 0, 1))[..., None]
    b = rng.random((n, n)) < punti
    b = b | np.roll(b, 1, 0) | np.roll(b, 1, 1)
    return np.where(b[..., None], t * 0.72, t)


def coppi(seme):
    n, rng = 128, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    file, righe = 9, 5
    onda = 0.70 + 0.38 * np.abs(np.sin(math.pi * file * x / n))
    tono = 1 + rng.uniform(-0.18, 0.14, (righe, file))[y * righe // n, x * file // n]
    t = np.array(kit.COLORS[TE]) * (onda * tono * np.where(y * righe % n < righe * 2, 0.7, 1.0) + rng.uniform(-0.04, 0.04, (n, n)))[..., None]
    return t


def immagine(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "soleto_ss_" + nome.split("_", 1)[1] + ".png")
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
    sol = scultura.collisioni_inizio()
    sol(False)
    for f in (muro, archetti, spigoli, cornici, zoccolo, porta, portale, rosone, campanile, navata, portone, masse):
        f()
    in_scala = lambda vs: [(x * SCALA, -2.5 + (y + 2.5) * SCALA, (z + SUOLO) * SCALA) for x, y, z in vs]
    for m, (vs, _) in kit.parts.items():
        vs[:] = in_scala(vs)
    scultura._COLL["v"][:] = in_scala(scultura._COLL["v"])
    scultura._LONTANO[:] = [(m, in_scala(v), f) for m, v, f in scultura._LONTANO]
    ob = kit.build(ID)
    ob["lod1_min"] = 0.20
    ob["lod1_fermi"] = ",".join((IN, BI, VE, TE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    img = scultura.pietre_texture("soleto_ss_", 1347, {LE: rumore(0.12, 0.0), VE: rumore(0.10, 0.0), BU: rumore(0.04, 0.0), FE: rumore(0.10, 0.0), OM: rumore(0.10, 0.0)})
    img[IN], img[TE] = immagine(IN, intonaco(3)), immagine(TE, coppi(5))
    img[BI] = immagine(BI, np.array(kit.COLORS[BI]) * (1 + 0.025 * macchia(np.random.default_rng(2), 128, 4) + 0.012 * macchia(np.random.default_rng(3), 128, 32))[..., None])
    img[PI] = immagine(PI, pietra(PI, 7, (0.600, 0.510, 0.395), 0.42, 0.004))
    img[PG] = immagine(PG, pietra(PG, 8, (0.470, 0.430, 0.365), 0.32, 0.006))
    img[CR] = immagine(CR, pietra(CR, 9, (0.520, 0.430, 0.310), 0.25, 0.012))
    img[FO] = immagine(FO, pietra(FO, 10, (0.560, 0.470, 0.345), 0.35, 0.006))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
