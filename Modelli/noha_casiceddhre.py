"""
Le Casiceddhre di Noha: tre palazzetti in miniatura di pietra leccese scolpiti da Cosimo Mariano (Noha 1882 - Galatina 1924), in fila sul terrazzo sopra
il portale di Via Castello. Dalla strada se ne vedono i piani alti che spuntano dal muro.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/noha_casiceddhre.blend --python Modelli/noha_casiceddhre.py [-- bozza]
    blender -b Modelli/noha_casiceddhre.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto dalla strada risolta sul portale, passo fra le casette e spigolo del muro dalle ortofoto (Tools/sorgenti/noha_casiceddhre/misure.json).
Unità: metri; x dall'asse del portale (a destra di chi guarda), d sporgenza verso chi guarda (0 = muro sulla via), z dal marciapiede.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto, tronco  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, lastra, posa, scolpisci, solido  # noqa: E402

ID = "noha_casiceddhre"
P_ = "nocs_"
PT, AR, RS, CO, CS, CM, OC, CE, LE, FE, TT, GR, CG, BU, VD = (P_ + n for n in (
    "portale", "arco", "rosa", "coronamento", "casette", "cornici", "ocra", "celeste", "portone", "ferro", "chianche", "grezza", "copertine", "buio", "capperi"))
kit.COLORS.update({
    PT: (0.675, 0.595, 0.48), AR: (0.70, 0.62, 0.50), RS: (0.695, 0.505, 0.465), CO: (0.58, 0.51, 0.41), CS: (0.70, 0.655, 0.545), CM: (0.655, 0.61, 0.50), OC: (0.74, 0.65, 0.47), CE: (0.50, 0.545, 0.60), LE: (0.43, 0.42, 0.415),
    FE: (0.22, 0.20, 0.19), TT: (0.635, 0.605, 0.53), GR: (0.50, 0.475, 0.41), CG: (0.50, 0.47, 0.40), BU: (0.055, 0.05, 0.045), VD: (0.235, 0.28, 0.17)})
kit.TILE.update({PT: 3.0, AR: 2.0, RS: 4.0, CO: 3.0, CS: 1.0, CM: 1.0, OC: 1.0, CE: 1.0, LE: 1.5, FE: 1.0, TT: 3.0, GR: 1.0, CG: 1.5, BU: 1.0, VD: 1.0})
A, B_ = (0.35 - 5.0, -8.0), (0.35 + 5.0, -8.0)             # il punto del luogo sta 8 m dietro il muro e 35 cm a sinistra dell'asse

FONDO = -0.25                                              # il marciapiede sale verso destra
XA, XB = -5.80, 4.45                                       # capi del muro
PA, PB = -2.35, 2.50                                       # portale di pietra
ALTO, TERR = 5.35, 4.72                                    # testa del muro, pavimento del terrazzo
RETRO = -8.9
MEZZA, IMP = 1.275, 2.83                                   # mezza luce e imposta dell'arco


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def arco(xc, r, z0, zs, n=12, punta=1.0):
    """vano ad arco (punta > 1 = arco acuto o rialzato)."""
    return [(xc - r, z0), (xc + r, z0)] + [(xc + r * math.cos(t), zs + r * punta * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]


def lati(x0, x1, d0, d1, quali="fsdr"):
    """piano di lavoro sulle facce di un corpo: f = via, d = destra, r = terrazzo, s = sinistra. x = 0 in mezzo, d = 0 sulla faccia."""
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    xm, dm = (x0 + x1) / 2, (d0 + d1) / 2
    for k in quali:
        c, s, px, pd, w = {"f": (1, 0, xm, d1, x1 - x0), "d": (0, 1, x1, dm, d1 - d0), "r": (-1, 0, xm, d0, x1 - x0), "s": (0, -1, x0, dm, d1 - d0)}[k]
        kit.frame[:] = [cx + ux * px + nx * pd, cy + uy * px + ny * pd, ux * c - nx * s, uy * c - ny * s, nx * c + ux * s, ny * c + uy * s]
        yield k, w / 2
    kit.frame[:] = base


def giro(x0, x1, d0, d1):
    xm = (x0 + x1) / 2
    return [(xm, d0), (x0, d0), (x0, d1), (x1, d1), (x1, d0), (xm, d0)]


def guscio(mat, x0, x1, d0, d1, z0, z1, vani, sp=0.07):
    """muri di una casetta coi vani veri e il buio dentro: vani = {faccia: [contorno, ...]}."""
    for k, w in lati(x0, x1, d0, d1):
        solido(mat, rett(-w + (0.0 if k in "fr" else sp), w - (0.0 if k in "fr" else sp), z0, z1), [(v, None) for v in vani.get(k, [])], -sp, 0.0)
    box(BU, x0 + sp + 0.03, x1 - sp - 0.03, z0, z1 - 0.01, d0 + sp + 0.03, d1 - sp - 0.03)


def mostra(x, w, z0, z1, m=CM, cap=0.03):
    """cornice di una finestrella rettangolare col cappello."""
    for s in (-1, 1):
        box(m, *sorted((x + s * w, x + s * (w + 0.028))), z0, z1 + 0.028, -0.02, 0.014)
    box(m, x - w, x + w, z1, z1 + 0.028, -0.02, 0.014)
    box(m, x - w - 0.03, x + w + 0.03, z1 + 0.028, z1 + 0.075, -0.02, 0.008)
    corsa(m, [(x - w - 0.03, -0.01), (x - w - 0.03, 0.008), (x + w + 0.03, 0.008), (x + w + 0.03, -0.01)], [(0.0, z1 + 0.07), (cap * 0.5, z1 + 0.082), (cap, z1 + 0.10), (cap, z1 + 0.112), (0.0, z1 + 0.12)], -0.02)


def ghiera(x, r, z0, zs, m=CM, punta=1.0, sp=0.032, e=0.016):
    """mostra di un vano ad arco."""
    a, b = arco(x, r, z0, zs, 8, punta)[1:], arco(x, r + sp, z0, zs, 8, punta)[1:]
    a, b = a + [(x - r, z0)], b + [(x - r - sp, z0)]
    for i in range(len(a) - 1):
        prisma(m, [a[i], b[i], b[i + 1], a[i + 1]], -0.02, e)


def cornice(m, x0, x1, d0, d1, z, sporto, alto):
    corsa(m, giro(x0, x1, d0, d1), [(0.0, z), (sporto * 0.25, z + alto * 0.15), (sporto * 0.35, z + alto * 0.42), (sporto * 0.85, z + alto * 0.62), (sporto, z + alto * 0.72), (sporto, z + alto), (-0.05, z + alto * 1.12)], -0.08)


def bugne(m, x0, x1, d0, d1, z0, z1, n, lar=0.13, e=0.013):
    """bozze sugli spigoli."""
    p = (z1 - z0) / n
    for x, sx in ((x0, 1), (x1, -1)):
        for d, sd in ((d0, 1), (d1, -1)):
            for k in range(n):
                l = lar if k % 2 else lar * 0.72
                box(m, *sorted((x - sx * e, x + sx * l)), z0 + p * k + 0.008, z0 + p * (k + 1) - 0.004, *sorted((d - sd * e, d + sd * l)))


# ---- il muro e il portale -------------------------------------------------------------------------------------------------------
def muro(D):
    n = 20
    solido(PT, rett(PA, PB, FONDO, ALTO - 0.10), [(arco(0.0, MEZZA, FONDO, IMP, n), None)], -0.75, 0.05)
    # conci dell'arco, appena in rilievo
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        q = lambda r, t: (r * math.cos(t), IMP + r * math.sin(t))
        prisma(AR, [q(MEZZA, t0 + 0.004), q(MEZZA + 0.36, t0 + 0.004), q(MEZZA + 0.36, t1 - 0.004), q(MEZZA, t1 - 0.004)], -0.05, 0.066)
    # portone di doghe grigie: due battenti, lunetta di tavole orizzontali
    d = -0.20
    prisma(BU, arco(0.0, MEZZA + 0.05, FONDO, IMP, 12), d - 0.2, d - 0.07)
    k0 = 16
    for k in range(k0):
        a, b = -MEZZA + 2 * MEZZA * k / k0, -MEZZA + 2 * MEZZA * (k + 1) / k0
        e = (0.0, 0.012, 0.004, 0.010, 0.002)[k % 5]
        box(LE, a + 0.004, b - 0.004, FONDO, 2.93, d - 0.06, d + e)
    for k in range(5):
        z = 2.99 + 0.235 * k
        zz = min(z + 0.228, IMP + MEZZA - 0.01)
        w = lambda h: math.sqrt(max(0.0, (MEZZA + 0.02) ** 2 - max(0.0, h - IMP) ** 2))
        if zz > z:
            prisma(LE, [(-w(z), z), (w(z), z), (w(zz), zz), (-w(zz), zz)], d - 0.06, d + (0.004, 0.012, 0.0, 0.010, 0.006)[k])
    box(LE, -MEZZA, MEZZA, 2.90, 2.99, d - 0.05, d + 0.05)
    box(LE, 0.02, 0.075, -0.02, 2.92, d - 0.02, d + 0.035)
    for z in (0.28, 2.05):                                 # sportellino nel battente destro
        box(FE, 0.10, 1.12, z, z + 0.035, d, d + 0.022)
    box(FE, 0.14, 0.20, 1.02, 1.17, d, d + 0.035)
    # muri di fianco: intonaco rosa consumato, corona di pietra
    for a, b, zr in ((XA, PA, 4.78), (PB, XB, 4.72)):
        box(RS, a, b, FONDO, zr, -0.60, 0.0)
        box(CO, a, b, zr - 0.02, ALTO - 0.10, -0.60, 0.035)
        corsa(CO, [(a, 0.0), (b, 0.0)], [(0.0, zr - 0.05), (0.05, zr - 0.02), (0.05, zr + 0.03), (0.0, zr + 0.06)], -0.1)
    # pietra scoperta dove l'intonaco è caduto
    for p in (((PA, -0.25), (PA, 0.62), (-2.85, 0.80), (-3.40, 0.62), (-4.10, 0.75), (-4.9, 0.50), (XA, 0.60), (XA, -0.25)), ((-2.62, 1.00), (-2.70, 1.45), (-3.15, 1.62), (-3.62, 1.40), (-3.55, 1.05), (-3.05, 0.92)),
              ((4.45, -0.25), (4.45, 3.35), (3.95, 3.10), (3.70, 2.30), (3.15, 2.05), (2.95, 1.55), (2.50, 1.30), (2.50, -0.25)), ((2.52, 2.55), (2.95, 2.75), (3.10, 3.35), (2.75, 3.60), (2.52, 3.50))):
        prisma(PT, list(p) if scultura_area(p) > 0 else list(p)[::-1], -0.03, 0.012)
    # copertina, terrazzo e retro
    box(CG, XA, XB, ALTO - 0.12, ALTO, -0.34, 0.075)
    box(PT, XA, XB, TERR - 0.1, ALTO - 0.1, -0.32, -0.02)
    for a, b in ((XA, XA + 0.3), (XB - 0.3, XB)):
        dv = -0.33 if a == XA else -1.18                   # a destra il parapetto si ferma dietro la terza casetta
        box(RS, a, b, FONDO, TERR, RETRO, -0.55)
        box(RS, a, b, TERR - 0.01, ALTO - 0.10, RETRO, dv)
        box(CG, a - 0.03, b + 0.03, ALTO - 0.12, ALTO, RETRO, dv)
    box(RS, XA, XB, FONDO, ALTO - 0.45, RETRO, RETRO + 0.3)
    box(CG, XA, XB, ALTO - 0.47, ALTO - 0.35, RETRO - 0.03, RETRO + 0.33)
    lastra(TT, [(XA + 0.02, RETRO + 0.02), (XA + 0.02, -0.28), (XB, -0.28), (XB, RETRO + 0.02)][::-1], TERR - 0.2, TERR)
    for x, z, k in ((-1.95, 4.42, 0.9), (-2.45, 3.95, 0.75), (2.95, 3.55, 1.25), (3.45, 3.10, 0.8)):      # capperi nelle fughe
        posa(VD, D["cappero"], x, z, 0.03, k)


def scultura_area(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2


# ---- casetta col campanile --------------------------------------------------------------------------------------------------------
def casa_torre():
    x0, x1, d0, d1 = -0.48, 0.54, -1.52, -0.34
    g, p, t = TERR, TERR + 0.77, TERR + 1.24               # terra, piano nobile, architrave
    guscio(CS, x0, x1, d0, d1, g, p, {"d": [arco(-0.28, 0.10, g + 0.05, g + 0.42), rett(0.16, 0.30, g + 0.22, g + 0.52)], "r": [arco(-0.2, 0.13, g, g + 0.45), rett(0.16, 0.28, g + 0.06, g + 0.45)], "s": [arco(0.25, 0.12, g, g + 0.45)]})
    cornice(CM, x0, x1, d0, d1, p - 0.035, 0.045, 0.06)
    due = [arco(-0.225, 0.080, p + 0.05, p + 0.265), arco(0.235, 0.080, p + 0.05, p + 0.265)]
    tre = [rett(x - 0.055, x + 0.055, p + 0.06, p + 0.30) for x in (-0.36, -0.06, 0.24)]
    guscio(CS, x0, x1, d0, d1, p, t, {"f": due, "r": due, "d": tre, "s": [rett(0.10, 0.22, p + 0.05, p + 0.29)]})
    for k, w in lati(x0, x1, d0, d1):
        if k in "fr":
            for x in (-0.225, 0.235):
                ghiera(x, 0.080, p + 0.05, p + 0.265)
        elif k == "d":
            for x in (-0.36, -0.06, 0.24):
                mostra(x, 0.055, p + 0.06, p + 0.30)
        else:
            mostra(0.16, 0.06, p + 0.05, p + 0.29)
        for s in (-1, 1):                                  # lesene d'angolo
            box(CM, *sorted((s * w, s * (w - 0.075))), p + 0.03, t, -0.02, 0.014)
    bugne(CS, x0, x1, d0, d1, g, p - 0.03, 7)
    corsa(CM, giro(x0, x1, d0, d1), [(0.0, t - 0.10), (0.014, t - 0.09), (0.014, t - 0.075), (0.0, t - 0.07)], -0.05)
    cornice(CM, x0, x1, d0, d1, t, 0.075, 0.13)
    lastra(CG, [(x0, d0), (x0, d1), (x1, d1), (x1, d0)][::-1], t, t + 0.125)
    # torretta sul retro a sinistra: scende fino a terra e sporge dal fianco
    a0, a1, b0, b1 = -0.63, -0.02, -1.36, -0.76
    u, v = TERR + 1.86, TERR + 2.0
    guscio(CS, a0, a1, b0, b1, g, u, {k: [rett(-0.065, 0.065, TERR + 1.42, TERR + 1.70)] for k in "frd"} | {"s": [arco(0.0, 0.07, TERR + 1.34, TERR + 1.62)]})
    bugne(CS, a0, a1, b0, b1, p, t, 5, 0.09, 0.010)
    corsa(CM, giro(a0, a1, b0, b1), [(0.0, t + 0.02), (0.03, t + 0.04), (0.03, t + 0.065), (0.0, t + 0.08)], -0.05)
    for k, w in lati(a0, a1, b0, b1):
        if k == "s":                                       # finestra col timpano e balconcino a mensola
            ghiera(0.0, 0.07, TERR + 1.34, TERR + 1.62)
            z = TERR + 1.735
            prisma(CM, [(-0.15, z), (0.15, z), (0.15, z + 0.022), (0.0, z + 0.085), (-0.15, z + 0.022)], -0.02, 0.040)
            box(CM, -0.16, 0.16, TERR + 1.29, TERR + 1.325, -0.02, 0.135)
            for s in (-1, 1):
                prisma(CM, [(s * 0.13, TERR + 1.13), (s * 0.13, TERR + 1.29), (s * 0.08, TERR + 1.29), (s * 0.08, TERR + 1.13)][::s], -0.02, 0.05)
                box(CM, *sorted((s * 0.13, s * 0.08)), TERR + 1.21, TERR + 1.29, 0.04, 0.10)
        else:
            mostra(0.0, 0.065, TERR + 1.42, TERR + 1.70, CM, 0.03)
        for s in (-1, 1):
            box(CM, *sorted((s * w, s * (w - 0.05))), t + 0.07, u, -0.02, 0.010)
    cornice(CM, a0, a1, b0, b1, u, 0.085, 0.14)
    xm, dm = (a0 + a1) / 2, (b0 + b1) / 2
    lastra(CG, [(a0, b0), (a0, b1), (a1, b1), (a1, b0)][::-1], u, v)
    tronco(CS, xm, dm, v - 0.01, v + 0.07, 0.19, 0.19, 0.17, 0.17)
    corsa(CM, giro(xm - 0.17, xm + 0.17, dm - 0.17, dm + 0.17), [(0.0, v + 0.055), (0.035, v + 0.075), (0.035, v + 0.095), (0.0, v + 0.11)], -0.05)
    tronco(CS, xm, dm, v + 0.09, v + 0.52, 0.125, 0.125, 0.012, 0.012)
    ball(CS, xm, v + 0.53, dm, 0.026, 6)
    lontana_corpo(CS, x0, x1, d0, d1, g, t + 0.13)
    lontana_corpo(CS, a0, a1, b0, b1, t, v)
    q = [kit.P(xm + i * 0.15, v, dm + j * 0.15) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(xm, v + 0.52, dm)]
    scultura.lontano(CS, q, [[2, 3, 4], [1, 2, 4], [0, 1, 4], [3, 0, 4]], 1)


def lontana_corpo(m, x0, x1, d0, d1, z0, z1):
    lontana(m, rett(x0, x1, z0, z1), d0, d1)


# ---- casetta col balcone -----------------------------------------------------------------------------------------------------------
def casa_balcone():
    x0, x1, d0, d1 = 1.67, 2.42, -1.22, -0.34
    g, p, t = TERR, TERR + 0.72, TERR + 1.36
    # sotto: pilastri di pietra grezza e la grotta scura
    for x, d, a, b in ((x0 + 0.13, d1 - 0.14, 0.14, 0.14), (x1 - 0.13, d1 - 0.14, 0.14, 0.14), (x0 + 0.12, d0 + 0.16, 0.13, 0.15), (x1 - 0.14, d0 + 0.15, 0.15, 0.14), ((x0 + x1) / 2 + 0.02, d0 + 0.12, 0.10, 0.11), (1.30, d0 + 0.2, 0.12, 0.13), (1.28, d1 - 0.30, 0.12, 0.13)):
        lathe(GR, x, d, g, [(0.0, a * 1.02), (0.12, a * 1.10), (0.30, a * 0.98), (0.48, a * 1.06), (0.66, a * 0.92)], seg=7, squash=b / a)
    box(GR, 1.18, x1 - 0.02, p - 0.08, p, d0 + 0.02, d1 - 0.02)
    # corpo alto
    guscio(CS, x0, x1, d0, d1, p, t, {"f": [arco(0.06, 0.085, p + 0.15, p + 0.40, 8, 0.55)], "s": [arco(-0.08, 0.055, p + 0.04, p + 0.34, 8, 1.9)], "r": [rett(x - 0.045, x + 0.045, p + 0.10, p + 0.36) for x in (-0.20, 0.0, 0.20)], "d": [rett(-0.06, 0.06, p + 0.10, p + 0.38)]})
    corsa(CM, giro(x0, x1, d0, d1), [(0.04, p - 0.02), (0.04, p + 0.02), (0.025, p + 0.035), (0.025, p + 0.055), (0.0, p + 0.075)], -0.05)
    for k, w in lati(x0, x1, d0, d1):
        for s in (-1, 1):                                  # lesene ioniche
            a, b = sorted((s * (w - 0.015), s * (w - 0.105)))
            box(CM, a, b, p + 0.06, t - 0.17, -0.02, 0.016)
            box(CM, a - 0.008, b + 0.008, t - 0.195, t - 0.165, -0.02, 0.030)
            if k in "fs":
                for l in (-1, 1):
                    chiocciola(CM, (a + b) / 2 + l * 0.045, t - 0.205, 0.026, -0.01, 0.034, l, 1.2, 0.42)
        if k == "f":
            ghiera(0.06, 0.085, p + 0.12, p + 0.40, CM, 0.55, 0.045, 0.030)
            for s in (-1, 1):                              # tortiglione degli stipiti
                for j in range(9):
                    box(CM, *sorted((0.06 + s * 0.090, 0.06 + s * 0.128)), p + 0.135 + 0.030 * j, p + 0.155 + 0.030 * j, 0.02, 0.042)
            balconcino(0.06, p + 0.10)
        elif k == "s":
            ghiera(-0.08, 0.055, p + 0.04, p + 0.34, CM, 1.9, 0.030, 0.016)
        elif k == "d":
            mostra(0.0, 0.06, p + 0.10, p + 0.38)
        else:
            for x in (-0.20, 0.0, 0.20):
                mostra(x, 0.045, p + 0.10, p + 0.36, CM, 0.015)
        nd = int(w * 2 / 0.034)                            # dentelli del cornicione
        for j in range(nd):
            x = -w + 2 * w * (j + 0.5) / nd
            box(CM, x - 0.009, x + 0.009, t + 0.028, t + 0.055, 0.0, 0.040)
    corsa(CM, giro(x0, x1, d0, d1), [(0.0, t - 0.165), (0.022, t - 0.155), (0.022, t - 0.12), (0.032, t - 0.11), (0.032, t - 0.095), (0.0, t - 0.085)], -0.05)
    corsa(CM, giro(x0, x1, d0, d1), [(0.02, t), (0.02, t + 0.05), (0.055, t + 0.058), (0.075, t + 0.085), (0.100, t + 0.10), (0.105, t + 0.135), (-0.05, t + 0.15)], -0.08)
    lastra(CG, [(x0, d0), (x0, d1), (x1, d1), (x1, d0)][::-1], t, t + 0.145)
    for x, d, a, b, z in ((x0 + 0.30, d0 + 0.25, 0.22, 0.13, 0.03), (x0 + 0.46, d0 + 0.42, 0.20, 0.15, 0.05)):       # lastre smosse sul tetto
        tronco(CG, x, d, t + 0.13 + z, t + 0.175 + z, a, b, a * 0.94, b * 0.9)
    # ala bassa a sinistra, col tetto rotto
    a0, a1, b0, b1 = 1.16, x0 + 0.02, -1.10, -0.44
    h = TERR + 1.08
    guscio(CS, a0, a1, b0, b1, p, h, {"f": [arco(-0.02, 0.085, p + 0.02, p + 0.21, 8, 1.25)], "s": [rett(-0.07, 0.07, p + 0.06, p + 0.28)], "r": [rett(-0.05, 0.05, p + 0.06, p + 0.28)]})
    for k, w in lati(a0, a1, b0, b1, "f"):
        ghiera(-0.02, 0.085, p + 0.02, p + 0.21, CM, 1.25)
        box(CM, -w, -w + 0.075, p, h, -0.02, 0.016)
    lathe(CM, a1 - 0.03, b1 + 0.02, p, [(0.0, 0.038), (0.03, 0.032), (0.30, 0.029), (0.31, 0.042), (0.36, 0.045)], seg=8)
    corsa(CM, [(a0, b0), (a0, b1), (a0 + 0.24, b1)], [(0.0, h - 0.02), (0.03, h), (0.05, h + 0.03), (0.05, h + 0.06), (-0.04, h + 0.075)], -0.08)
    box(CG, a0 + 0.02, a1, h, h + 0.05, b0, b1 - 0.24)
    tronco(CG, a0 + 0.30, b1 - 0.08, h + 0.055, h + 0.095, 0.26, 0.07, 0.25, 0.065)
    lontana_corpo(CS, x0, x1, d0, d1, p, t + 0.14)
    lontana_corpo(CS, a0, a1, b0, b1, p, h + 0.06)
    lontana_corpo(GR, 1.2, x1 - 0.05, d0 + 0.05, d1 - 0.05, g, p)


def balconcino(x, z):
    """balcone in miniatura con la transenna a losanghe."""
    a, s, h = 0.165, 0.115, 0.105
    corsa(CM, [(x - a, 0.0), (x - a, s), (x + a, s), (x + a, 0.0)], [(-0.02, z - 0.045), (0.0, z - 0.02), (0.012, z - 0.012), (0.012, z)], -0.06)
    box(CM, x - a, x + a, z - 0.02, z - 0.002, 0.0, s)
    for j in range(6):                                     # mensoline
        q = x - a + 0.028 + (2 * a - 0.056) * j / 5
        box(CM, q - 0.012, q + 0.012, z - 0.085, z - 0.02, -0.01, 0.075)
    base = kit.frame[:]
    for p, q in (((x - a, 0.0), (x - a, s)), ((x - a, s), (x + a, s)), ((x + a, s), (x + a, 0.0))):
        w, prima = scultura.su_faccia(p, q)
        box(CM, -w, w, z + h - 0.018, z + h, -0.018, 0.004)
        box(CM, -w, w, z, z + 0.012, -0.016, 0.002)
        n = max(2, round(2 * w / 0.055))
        for j in range(n):
            u0, u1 = -w + 2 * w * j / n, -w + 2 * w * (j + 1) / n
            for e in (0, 1):
                (xa, xb) = (u0, u1) if e else (u1, u0)
                prisma(CM, [(xa - 0.006, z + 0.01), (xa + 0.006, z + 0.01), (xb + 0.006, z + h - 0.014), (xb - 0.006, z + h - 0.014)], -0.013, 0.0)
        kit.frame[:] = prima
    kit.frame[:] = base


# ---- casetta con la cupolina ----------------------------------------------------------------------------------------------------------
def casa_cupola():
    x0, x1, d0, d1 = 3.70, 4.33, -1.02, -0.36
    g, p, t = TERR, TERR + 0.74, TERR + 1.30
    guscio(CS, x0, x1, d0, d1, g, p, {"r": [arco(0.0, 0.17, g, g + 0.36)], "s": [arco(0.0, 0.13, g, g + 0.38)], "d": [rett(-0.06, 0.06, g + 0.2, g + 0.48)]})
    for k, w in lati(x0, x1, d0, d1, "rs"):
        ghiera(0.0, 0.17 if k == "r" else 0.13, g, g + (0.36 if k == "r" else 0.38))
        for s in (-1, 1):
            box(CM, *sorted((s * w, s * (w - 0.08))), g, p, -0.02, 0.016)
    cornice(CM, x0, x1, d0, d1, p - 0.03, 0.04, 0.055)
    f = rett(-0.055, 0.055, p + 0.05, p + 0.33)
    guscio(CS, x0, x1, d0, d1, p, t, {"f": [f], "r": [f], "s": [f], "d": [f]})
    for k, w in lati(x0, x1, d0, d1):
        mostra(0.0, 0.055, p + 0.05, p + 0.33, CM, 0.032)
        for s in (-1, 1):                                  # resti di azzurro attorno alla finestra
            for z0, z1, a, b in ((0.10, 0.20, 0.095, 0.15), (0.24, 0.40, 0.09, 0.165), (0.42, 0.47, 0.06, 0.18)):
                c = 0.02 if s * (1 if k in "fr" else -1) > 0 else 0.0
                box(CE, *sorted((s * a, s * (b + c))), p + z0 + c, p + z1 + c, -0.02, 0.003)
        for s in (-1, 1):                                  # lesene gialle a filo, bozze verso lo spigolo
            box(OC, *sorted((s * w, s * (w - 0.055))), p + 0.02, t, -0.02, 0.010)
            for j in range(8):
                box(CS, *sorted((s * (w - 0.055), s * (w - 0.125))), p + 0.035 + 0.062 * j, p + 0.088 + 0.062 * j, -0.02, 0.008 if j % 2 else 0.016)
    corsa(CM, giro(x0, x1, d0, d1), [(0.012, t - 0.085), (0.012, t + 0.005)], -0.05)
    cornice(CM, x0, x1, d0, d1, t, 0.055, 0.075)
    lastra(CG, [(x0, d0), (x0, d1), (x1, d1), (x1, d0)][::-1], t, t + 0.075)
    xm, dm = (x0 + x1) / 2, (d0 + d1) / 2
    z = t + 0.07
    box(CS, xm - 0.20, xm + 0.20, z, z + 0.10, dm - 0.20, dm + 0.20)
    corsa(CM, giro(xm - 0.20, xm + 0.20, dm - 0.20, dm + 0.20), [(0.0, z + 0.09), (0.03, z + 0.105), (0.03, z + 0.125), (0.0, z + 0.135)], -0.08)
    lathe(CS, xm, dm, z + 0.12, [(0.0, 0.185), (0.04, 0.180), (0.09, 0.145), (0.13, 0.110), (0.15, 0.105)], seg=8)
    zc = z + 0.265
    lathe(BU, xm, dm, zc, [(0.0, 0.070), (0.19, 0.070)], seg=8)
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    for k in range(8):                                     # lanterna ottagona traforata
        a = math.pi / 4 * k
        c, s = math.cos(a), math.sin(a)
        kit.frame[:] = [cx + ux * xm + nx * dm, cy + uy * xm + ny * dm, ux * c + nx * s, uy * c + ny * s, nx * c - ux * s, ny * c - uy * s]
        w = 0.108 * math.tan(math.pi / 8)
        solido(CS, rett(-w, w, zc, zc + 0.185), [(arco(0.0, 0.021, zc + 0.035, zc + 0.115, 6), None)], 0.085, 0.108)
    kit.frame[:] = base
    lathe(CM, xm, dm, zc + 0.175, [(0.0, 0.112), (0.015, 0.145), (0.035, 0.150), (0.045, 0.12)], seg=8)
    # cuspide scanalata
    n, v, r_ = 24, [], [(0.0, 0.118), (0.09, 0.104), (0.21, 0.088), (0.32, 0.072), (0.36, 0.030)]
    for h, r in r_:
        v += [kit.P(xm + (r * (0.86 if i % 2 else 1.0)) * math.cos(2 * math.pi * i / n), zc + 0.21 + h, dm + (r * (0.86 if i % 2 else 1.0)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(r_) - 1) for i in range(n)]
    kit.add(CS, v, f + [list(range(n))[::-1], list(range((len(r_) - 1) * n, len(r_) * n))])
    # ala crollata a sinistra: muretti e la lastra del tetto caduta di sbieco
    box(CS, 3.18, x0, g, g + 0.70, -0.98, -0.90)
    box(CS, 3.18, 3.26, g, g + 0.86, -0.98, -0.42)
    box(CS, 3.26, x0, g, g + 0.74, -0.50, -0.42)
    v = [kit.P(x, zz, d) for d in (-0.92, -0.46) for x, zz in ((3.22, g + 0.86), (3.66, g + 1.05), (3.67, g + 1.10), (3.22, g + 0.91))]
    kit.add(CG, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    lontana_corpo(CS, x0, x1, d0, d1, g, t + 0.07)
    lontana(CS, [(xm - 0.18, z), (xm + 0.18, z), (xm + 0.11, zc), (xm + 0.11, zc + 0.24), (xm, zc + 0.54), (xm - 0.11, zc + 0.24), (xm - 0.11, zc)], dm - 0.11, dm + 0.11)


# ---- erba e collisioni ------------------------------------------------------------------------------------------------------------------
def sculture():
    q = [("u", (0.0, 0.0, 0.02), (0.12, 0.10, 0.07))]
    for k in range(13):
        a, r = 2.4 * k, 0.07 + 0.012 * k
        q += [("u", (r * math.cos(a), r * 0.8 * math.sin(a) - 0.03, 0.07 + 0.03 * math.sin(3 * a)), (0.055, 0.045, 0.040))]
    return {"cappero": scolpisci("noha_cappero1", q, 0.018, 260, 0)}


def masse():
    def f():
        box(PT, XA, XB, FONDO, TERR, RETRO, 0.02)
        box(PT, XA, XB, TERR, ALTO, -0.33, 0.06)
        for a, b in ((XA, XA + 0.3), (XB - 0.3, XB)):
            box(RS, a, b, TERR, ALTO, RETRO, -0.33 if a == XA else -1.18)
        box(RS, XA, XB, TERR, ALTO - 0.35, RETRO, RETRO + 0.3)
        for q in ((-0.48, 0.54, TERR, TERR + 1.37, -1.52, -0.34), (-0.63, -0.02, TERR, TERR + 2.4, -1.36, -0.76), (1.16, 2.42, TERR, TERR + 1.1, -1.22, -0.34), (1.67, 2.42, TERR, TERR + 1.5, -1.22, -0.34),
                  (3.70, 4.33, TERR, TERR + 1.37, -1.02, -0.36), (3.86, 4.17, TERR, TERR + 2.0, -0.85, -0.53)):
            box(CS, *q)
    solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    muro(D)
    casa_torre()
    casa_balcone()
    casa_cupola()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((PT, AR, RS, CO, TT, CG, LE))
    ob["lod1_via"] = ",".join((CS, CM, OC, CE, GR, BU, VD, FE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.12))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("noha_cs_", 1924, {
        PT: ("conci", 256, 8, 4, 0.085, 0.80, 0.16), AR: rumore(0.10, 0.004), RS: rumore(0.15, 0.004), CO: ("conci", 128, 8, 5, 0.10, 0.78, 0.18), CS: ("conci", 256, 9, 5, 0.085, 0.76, 0.14), CM: rumore(0.09, 0.002), OC: rumore(0.12, 0.006), CE: rumore(0.12, 0.0),
        LE: rumore(0.06, 0.0), FE: rumore(0.12), TT: ("conci", 256, 7, 5, 0.09, 0.76, 0.14), GR: rumore(0.16, 0.05), CG: rumore(0.14, 0.006), BU: rumore(0.05), VD: rumore(0.25, 0.05)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
