"""
Porta San Biagio a Lecce (1774): l'arco fra Piazza d'Italia e il centro storico, voluto dal governatore Tommaso Ruffo. Due coppie di colonne lisce
su alti dadi, trabeazione dorica con le mensole grandi, stemma dei Borbone fra i due di Lecce (la lupa sotto il leccio), San Biagio in cima.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_porta_san_biagio.blend --python Modelli/lecce_porta_san_biagio.py [-- bozza]
    blender -b Modelli/lecce_porta_san_biagio.blend --python Tools/blender_landmark.py -- esporta

Misure: foto frontale messa in scala sull'altezza nota (17,3 m) e controllata con la cartografia (Tools/sorgenti/lecce_porta_san_biagio).
Unità: metri; x dall'asse dell'arco (a destra di chi guarda dalla piazza), z dalla piazza, d sporgenza dal filo dell'arco verso chi guarda.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import lettere  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import gobba, solo_urto, tronco  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe  # noqa: E402
from lecce_porta_rudiae import portico, spec, vescovo  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, nastro, posa, sagoma, scolpisci, solido  # noqa: E402

ID = "lecce_porta_san_biagio"
P_ = "lpsb_"
PI, MO, BA, AR, SC, LA, ST, RS, LE, FE = (P_ + n for n in ("pietra", "modanature", "basamento", "ocra", "scura", "lapide", "statue", "rilievi", "lettere", "ferro"))
kit.COLORS.update({
    PI: (0.755, 0.625, 0.43), MO: (0.765, 0.65, 0.465), BA: (0.735, 0.63, 0.46), AR: (0.735, 0.58, 0.385), SC: (0.43, 0.395, 0.325), LA: (0.575, 0.50, 0.375), ST: (0.575, 0.495, 0.365), RS: (0.765, 0.67, 0.505),
    LE: (0.30, 0.245, 0.17), FE: (0.17, 0.12, 0.10)})
kit.TILE.update({PI: 4.0, MO: 3.0, BA: 3.0, AR: 3.0, SC: 2.5, LA: 3.0, ST: 1.5, RS: 2.0, LE: 1.0, FE: 1.0})
kit.FLAT_SHEETS += (LE,)
A, B_ = (-1.0, -3.0), (1.0, -3.0)                          # il punto del luogo sta sotto l'arco, 3 m dietro il filo

FONDO = -0.40
R, IMP = 1.75, 4.80                                        # luce e imposta dell'arco
COL, DC, RC = (2.75, 4.75), 0.70, 0.43                     # colonne
DG = 0.12                                                  # muro dietro le colonne
SP, RETRO = -1.0, -6.2
ZP, ZC, ZF, ZT = 1.75, 8.02, 8.37, 9.56                    # cima dei dadi, dei capitelli, dell'architrave, della cornice
XF = 5.65                                                  # fianco della porta
ZA = 10.68                                                 # cima dello zoccolo scuro


def dietro(d):
    """piano di lavoro sul muro verso il centro storico, a sporgenza d. Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, -ux, -uy, -nx, -ny]
    return prima


# ---- sculture --------------------------------------------------------------------------------------------------------------
def sculture():
    D = {}
    D["biagio"] = vescovo("sanbiagio_vescovo", ((-0.33, 1.06, 0.06), (0.35, 1.06, 0.06)), ((0.06, 1.14, 0.225), (-0.04, 1.10, 0.215)),
                          [("c", (-0.30, 1.02, 0.08), (-0.36, 0.72, 0.10), 0.080, 0.050), ("c", (0.33, 1.02, 0.08), (0.30, 0.62, 0.12), 0.085, 0.050), ("u", (0.05, 1.12, 0.235), (0.075, 0.045, 0.035)), ("u", (-0.03, 1.09, 0.245), (0.075, 0.045, 0.035)), ("c", (-0.20, 0.72, 0.17), (0.18, 0.50, 0.20), 0.034, 0.040)], 2000, 0.20)
    c = lambda x0, z0, x1, z1, r, r1=None, d=0.03: ("c", (x0, z0, d), (x1, z1, d), r, r1 or r)
    # stemma dei Borbone: scudo liscio nel cartoccio, corona, insegne incrociate, collare con le croci (origine al centro dello scudo)
    ov = lambda t, a=0.41, b=0.56: (a * math.cos(t) * (1.0 + 0.10 * math.sin(t)), b * math.sin(t))
    q = [("u", (0, 0.0, 0.03), (0.45, 0.60, 0.10)), ("u", (0, 0.0, -0.02), (0.68, 0.66, 0.085)), ("u", (0, 0.36, -0.02), (0.66, 0.30, 0.085)), ("u", (0, -0.42, -0.02), (0.54, 0.30, 0.085))]
    q += [c(*ov(a), *ov(a + math.pi / 10), 0.045, None, 0.075) for a in (math.pi * k / 10 for k in range(20))]
    for s in (-1, 1):
        q += [c(s * x0, z0, s * x1, z1, r0, r1, 0.05) for x0, z0, x1, z1, r0, r1 in ((0.10, 0.66, 0.36, 0.58, 0.06, 0.08), (0.36, 0.58, 0.60, 0.46, 0.08, 0.10), (0.60, 0.46, 0.68, 0.26, 0.10, 0.08), (0.68, 0.26, 0.58, 0.04, 0.08, 0.07), (0.58, 0.04, 0.63, -0.14, 0.07, 0.075),
                                                                                    (0.63, -0.14, 0.50, -0.38, 0.075, 0.07), (0.50, -0.38, 0.48, -0.60, 0.06, 0.075), (0.48, -0.60, 0.28, -0.74, 0.075, 0.06), (0.28, -0.74, 0.06, -0.66, 0.06, 0.05))]
        q += [("u", (s * 0.52, 0.42, 0.10), (0.07, 0.08, 0.06)), ("u", (s * 0.36, -0.56, 0.10), (0.08, 0.10, 0.05))]
        q += [c(s * 0.36, 0.60, s * 1.22, 1.08, 0.036), c(s * 0.44, 0.52, s * 1.27, 0.98, 0.036), ("b", (s * 0.84, 0.81, 0.06), (0.11, 0.11, 0.075)), c(s * 0.98, 0.96, s * 1.20, 1.14, 0.06, 0.025), c(s * 0.98, 0.70, s * 1.16, 0.80, 0.06, 0.09), c(s * 1.16, 0.80, s * 1.20, 0.96, 0.07, 0.04)]
        q += [("u", (s * (0.70 + 0.05 * math.sin(k)), 0.62 - 0.085 * k, 0.04), (0.030, 0.045, 0.035)) for k in range(6)]
        q += [c(s * 0.74 + 0.12 * math.cos(a), 0.06 + 0.12 * math.sin(a), s * 0.74, 0.06, 0.035, 0.05) for a in (math.pi * k / 4 for k in range(8))]
        q += [("u", (s * (0.60 - 0.105 * k), -0.62 - 0.045 * k + 0.004 * k * k, 0.04), (0.048, 0.036, 0.035)) for k in range(6)]
    q += [("b", (0, 0.76, 0.05), (0.26, 0.12, 0.08)), ("t", (0, 0.86, 0.06), (0, 0.98, 0.06), 0.42, 0.45), ("c", (0, 0.98, 0.10), (0, 1.22, 0.07), 0.05, 0.05), ("u", (0, 1.27, 0.07), (0.07, 0.06, 0.06))]
    for s in (-1, 1):
        q += [c(s * 0.36, 0.99, s * 0.46, 1.12, 0.055, 0.060, 0.12), c(s * 0.46, 1.12, s * 0.24, 1.20, 0.060, 0.055, 0.12), c(s * 0.24, 1.20, s * 0.05, 1.27, 0.055, 0.05, 0.10), c(s * 0.16, 0.99, s * 0.20, 1.14, 0.050, 0.05, 0.30)]
    q += [c(0.13 * math.cos(a), -0.99 + 0.13 * math.sin(a), 0, -0.99, 0.045, 0.045) for a in (math.pi / 4 + math.pi * k / 2 for k in range(4))] + [("u", (0, -0.85, 0.05), (0.07, 0.05, 0.05)), ("c", (-0.06, -1.17, 0.06), (0.06, -1.17, 0.06), 0.05, 0.05)]
    D["borbone"] = scolpisci("sanbiagio_borbone", q, 0.0165, 2600, 0)
    # stemma di Lecce: la lupa davanti al leccio, corona a punte (origine al centro dello scudo)
    q = [("u", (0, 0.0, 0.0), (0.30, 0.39, 0.055)), ("u", (0, 0.14, -0.02), (0.40, 0.32, 0.055)), ("u", (0, -0.20, -0.02), (0.38, 0.30, 0.055))]
    ov2 = lambda t: (0.29 * math.cos(t), 0.375 * math.sin(t))
    q += [c(*ov2(a), *ov2(a + math.pi / 9), 0.026, None, 0.050) for a in (math.pi * k / 9 for k in range(18))]
    # il leccio: tronco e chioma tonda a palle, tutta piena; la lupa di profilo, muso a sinistra, col ventre staccato da terra
    q += [c(0.03, -0.06, 0.02, 0.12, 0.034, 0.030, 0.050), ("u", (0.01, 0.20, 0.055), (0.175, 0.125, 0.045))]
    q += [("u", (0.01 + 0.125 * math.cos(a), 0.20 + 0.088 * math.sin(a), 0.082), (0.060, 0.052, 0.036)) for a in (math.pi * k / 4 for k in range(8))] + [("u", (0.01, 0.20, 0.10), (0.070, 0.058, 0.036))]
    q += [c(-0.075, -0.125, 0.105, -0.130, 0.052, 0.046, 0.075), c(-0.075, -0.11, -0.145, -0.050, 0.044, 0.036, 0.085), ("u", (-0.165, -0.040, 0.095), (0.044, 0.036, 0.036)), c(-0.18, -0.050, -0.235, -0.070, 0.024, 0.015, 0.095), c(-0.145, -0.015, -0.135, 0.020, 0.016, 0.008, 0.095)]
    q += [c(0.135, -0.115, 0.190, -0.150, 0.018, 0.018, 0.07), c(0.190, -0.150, 0.195, -0.225, 0.018, 0.012, 0.07)]
    q += [c(x, -0.15, x + e, -0.265, 0.024, 0.015, 0.075) for x, e in ((-0.100, -0.012), (0.115, 0.012))] + [c(x, -0.15, x + e, -0.255, 0.020, 0.014, 0.050) for x, e in ((-0.060, 0.010), (0.080, -0.010))]
    q += [("b", (0.0, -0.290, 0.055), (0.155, 0.012, 0.020))]
    for s in (-1, 1):
        q += [c(s * x0, z0, s * x1, z1, r0, r1, 0.04) for x0, z0, x1, z1, r0, r1 in ((0.24, 0.42, 0.36, 0.42, 0.055, 0.055), (0.36, 0.42, 0.40, 0.24, 0.055, 0.045), (0.40, 0.24, 0.36, 0.06, 0.045, 0.045), (0.36, 0.06, 0.42, -0.02, 0.040, 0.030),
                                                                                    (0.26, -0.12, 0.39, -0.14, 0.05, 0.055), (0.39, -0.14, 0.36, -0.32, 0.055, 0.05), (0.36, -0.32, 0.20, -0.44, 0.05, 0.045), (0.20, -0.44, 0.17, -0.56, 0.045, 0.040), (0.17, -0.56, 0.04, -0.50, 0.035, 0.040))]
    q += [("b", (0, 0.44, 0.04), (0.13, 0.08, 0.05)), ("b", (0, 0.56, 0.07), (0.40, 0.030, 0.09))]
    q += [("c", (x * 0.92, 0.59, 0.09), (x * 1.04, 0.72, 0.09), 0.040, 0.010) for x in (-0.36, -0.24, -0.12, 0.0, 0.12, 0.24, 0.36)]
    D["lecce"] = scolpisci("sanbiagio_lecce", q, 0.0105, 1900, 0)
    # festone di campanule e rose lungo l'orlo sinistro della lapide: x e z veri (x negativa)
    q = [("u", (-1.98, 12.42, 0.0), (0.15, 0.13, 0.10)), ("u", (-1.94, 12.22, 0.02), (0.17, 0.14, 0.12)), ("u", (-1.93, 11.98, 0.02), (0.15, 0.15, 0.11)), ("u", (-1.95, 11.76, 0.02), (0.19, 0.13, 0.12)), ("u", (-1.98, 11.55, 0.02), (0.16, 0.14, 0.11))]
    q += [("c", (-1.98 + x, 12.45, 0.06), (-1.96 + x * 1.9, 12.12, 0.06), 0.045, 0.030) for x in (-0.08, 0.0, 0.08)] + [("c", (-1.94 + x, 11.98, 0.07), (-1.94 + x * 1.9, 11.66, 0.07), 0.045, 0.030) for x in (-0.08, 0.0, 0.08)]
    for k, (x, z, r) in enumerate(((-2.00, 11.38, 0.125), (-2.13, 11.22, 0.12), (-2.03, 11.16, 0.10), (-2.28, 11.08, 0.125), (-2.44, 10.95, 0.115), (-2.36, 10.86, 0.10), (-2.62, 10.85, 0.12), (-2.78, 10.77, 0.09))):
        q += [("t", (x, z, -0.02), (x, z, 0.12), r, r * 0.95), ("u", (x, z, 0.13), (r * 0.42, r * 0.42, 0.05))]
    D["festone"] = scolpisci("sanbiagio_festone", q, 0.020, 560, 0)
    # foglia d'acanto delle volute grandi (origine in basso, alta 1): lobi larghi fusi attorno a una costa piegata
    q = [("c", (0.0, 0.0, 0.0), (0.06, 0.45, 0.06), 0.14, 0.13), ("c", (0.06, 0.45, 0.06), (0.30, 0.86, 0.06), 0.13, 0.10), ("u", (0.40, 0.92, 0.10), (0.12, 0.09, 0.09), 0.4), ("c", (0.02, 0.05, 0.13), (0.26, 0.80, 0.17), 0.030, 0.025)]
    for k, (x, z, s, r) in enumerate(((0.0, 0.12, -1, 0.17), (0.02, 0.12, 1, 0.17), (0.02, 0.36, -1, 0.17), (0.08, 0.34, 1, 0.16), (0.09, 0.58, -1, 0.15), (0.18, 0.56, 1, 0.14), (0.22, 0.78, -1, 0.11))):
        q += [("u", (x + s * 0.17, z + 0.02, 0.05), (r, 0.115, 0.07), s * 0.55), ("u", (x + s * 0.27, z + 0.11, 0.07), (0.07, 0.06, 0.06))]
    D["foglia"] = scolpisci("sanbiagio_foglia", q, 0.022, 420, 0)
    # base del santo: masso di festoni e cartocci
    q = [("t", (0, 0.0, 0.0), (0, 0.42, 0.0), 0.44, 0.34), ("u", (0, 0.20, 0.32), (0.20, 0.13, 0.08)), ("u", (-0.26, 0.28, 0.27), (0.10, 0.10, 0.07)), ("u", (0.26, 0.28, 0.27), (0.10, 0.10, 0.07)), ("c", (-0.30, 0.36, 0.26), (0, 0.14, 0.38), 0.05, 0.06), ("c", (0.30, 0.36, 0.26), (0, 0.14, 0.38), 0.05, 0.06)]
    D["base"] = scolpisci("sanbiagio_base", q, 0.020, 420, 0)
    return D


# ---- fronte sulla piazza -----------------------------------------------------------------------------------------------------
def dadi(sol):
    for s in (-1, 1):
        sol(True)
        box(BA, *sorted((s * 1.75, s * 2.20)), FONDO, IMP + 0.005, SP, 0.0)                # piedritti dell'arco
        box(PI, *sorted((s * 2.10, s * XF)), FONDO, ZC + 0.02, SP, 0.0)
        for a, b in ((2.09, 3.36), (4.11, 5.43)):
            box(BA, *sorted((s * a, s * b)), FONDO, ZP - 0.02, -0.1, 1.24)
        sol(False)
        box(BA, *sorted((s * 3.30, s * 4.15)), FONDO, ZP - 0.02, -0.1, 0.40)
        box(BA, *sorted((s * 5.40, s * 5.72)), FONDO, ZP - 0.02, -0.1, 0.42)
        pl = spec(s, [(2.09, 0.0), (2.09, 1.24), (3.36, 1.24), (3.36, 0.40), (4.11, 0.40), (4.11, 1.24), (5.43, 1.24), (5.43, 0.42), (5.72, 0.42), (5.72, -0.05)])
        corsa(BA, pl, [(0.06, FONDO), (0.06, 0.06), (0.0, 0.09)], -0.1)
        corsa(MO, pl, [(0.0, 1.50), (0.025, 1.52), (0.025, 1.57), (0.07, 1.61), (0.10, 1.65), (0.14, 1.67), (0.14, ZP), (0.0, ZP + 0.01)], -0.25)
        corsa(MO, spec(s, [(2.20, DG), (5.68, DG), (5.68, -0.05)]), [(0.16, ZP), (0.16, 1.90), (0.10, 1.95), (0.10, 2.05), (0.03, 2.13), (0.0, 2.15)], -0.1)
        lontana(BA, [(s * a, z) for a, z in ((2.0, FONDO), (3.45, FONDO), (3.45, ZP), (2.0, ZP))][::s], 0.0, 1.27)
        lontana(BA, [(s * a, z) for a, z in ((4.02, FONDO), (5.55, FONDO), (5.55, ZP), (4.02, ZP))][::s], 0.0, 1.27)
        # specchio incassato fra le colonne: cornice larga e pannello stretto
        m = 3.76
        solido(PI, rett(*sorted((s * 2.15, s * 5.32)), 2.10, ZC), [(rett(s * m - 0.27, s * m + 0.27, 2.95, 7.28), 0.055)], -0.05, DG)
        box(PI, *sorted((s * 5.25, s * 5.66)), 2.10, 7.45, -0.05, 0.30)
        corsa(MO, spec(s, [(5.22, 0.30), (5.66, 0.30), (5.66, -0.05)]), [(0.0, 7.40), (0.04, 7.42), (0.04, 7.48), (0.0, 7.50), (0.0, 7.66), (0.05, 7.70), (0.12, 7.80), (0.14, 7.82), (0.14, 7.90), (0.18, 7.92), (0.18, ZC)], -0.15)
        for x in COL:
            x *= s
            box(MO, x - 0.56, x + 0.56, ZP - 0.01, 1.86, DC - 0.56, DC + 0.50)
            lathe(MO, x, DC, 1.86, [(0.0, 0.53), (0.05, 0.57), (0.12, 0.57), (0.17, 0.53), (0.20, 0.48), (0.24, 0.46), (0.31, RC)], seg=18)
            # fusto liscio: rocchi dorati, con quelli di mezzo più rossi
            f = lambda z: RC if z < 3.9 else RC - (RC - 0.365) * ((z - 3.9) / 3.6) ** 1.25
            for (za, zb), mm in zip(((2.16, 4.15), (4.15, 6.62 if abs(x) > 4 else 6.95), (6.62 if abs(x) > 4 else 6.95, 7.50)), (BA, AR, PI)):
                lathe(mm, x, DC, za, [(0.0, f(za)), ((zb - za) / 2, f((za + zb) / 2)), (zb - za, f(zb))], seg=18)
            lathe(MO, x, DC, 7.40, [(0.0, 0.37), (0.02, 0.41), (0.07, 0.41), (0.09, 0.37), (0.27, 0.37), (0.29, 0.40), (0.33, 0.41), (0.42, 0.485), (0.47, 0.51)], seg=18)
            box(MO, x - 0.52, x + 0.52, 7.86, 7.94, DC - 0.52, DC + 0.50)
            box(MO, x - 0.56, x + 0.56, 7.94, ZC, DC - 0.56, DC + 0.54)
            # da lontano: tre rocchi, un filo più larghi di quelli tondi che restano dentro
            for mm, an in ((BA, [(ZP, 0.60), (2.15, 0.49), (4.15, 0.47)]), (AR, [(4.15, 0.47), (6.75, 0.435)]), (PI, [(6.75, 0.435), (7.45, 0.41), (7.7, 0.45), (ZC, 0.60)])):
                lontano_tornito(mm, x, DC, an, 8)
            solo_urto(lambda: box(PI, x - 0.38, x + 0.38, ZP, ZC, DC - 0.38, DC + 0.38))


def arcone(D, sol):
    n = 20
    sol(True)
    solido(PI, portico(-2.25, 2.25, IMP, ZT - 0.05, R, n), [], SP, 0.0)
    sol(False)
    for s in (-1, 1):
        corsa(MO, spec(s, [(R, SP), (R, 0.0), (2.22, 0.0)]), [(0.0, IMP - 0.36), (0.02, IMP - 0.35), (0.02, IMP - 0.30), (0.0, IMP - 0.29), (0.0, IMP - 0.17), (0.05, IMP - 0.13), (0.09, IMP - 0.08), (0.12, IMP - 0.07), (0.12, IMP), (0.0, IMP + 0.005)], -0.3)
    m = 24
    giro = lambda r: [(r * math.cos(t), IMP + r * math.sin(t)) for t in (math.pi - math.pi * k / m for k in range(m + 1))]
    sagoma(MO, giro(R), [(0.0, 0.03), (0.14, 0.03), (0.145, 0.055), (0.30, 0.055), (0.305, 0.08), (0.36, 0.12), (0.42, 0.13), (0.42, 0.0)], 0.0, -0.1)
    lontana(MO, giro(R + 0.42) + giro(R)[::-1], -0.1, 0.10)
    # chiave a cuneo, con la gola in mezzo
    for a, b, d in ((-0.225, -0.08, 0.30), (-0.09, 0.09, 0.23), (0.08, 0.225, 0.30)):
        prisma(RS, [(a * 0.72, 6.48), (b * 0.72, 6.48), (b, 7.06), (a, 7.06)], 0.0, d)
    corsa(RS, [(-0.23, 0.0), (-0.23, 0.30), (0.23, 0.30), (0.23, 0.0)], [(0.0, 7.0), (0.05, 7.05), (0.06, 7.12), (0.0, 7.14)], -0.1)
    posa(RS, D["borbone"], 0.0, 8.06, 0.17, 0.93)
    gobba(RS, [(-0.5, 7.6), (0.5, 7.6), (0.7, 8.6), (0.4, 9.35), (-0.4, 9.35), (-0.7, 8.6)], 0.15, 0.32)
    for s in (-1, 1):
        posa(RS, D["lecce"], s * 1.60, 7.17, 0.02, 1.0)
        gobba(RS, [(s * 1.6 - 0.3, 6.65), (s * 1.6 + 0.3, 6.65), (s * 1.6 + 0.4, 7.5), (s * 1.6 + 0.4, 7.9), (s * 1.6 - 0.4, 7.9), (s * 1.6 - 0.4, 7.5)], 0.0, 0.12)


def pianta():
    """trabeazione, metà destra: sporge sopra ogni coppia di colonne."""
    return [(0.0, 0.13), (2.37, 0.13), (2.37, 1.08), (5.13, 1.08), (5.13, 0.30), (XF, 0.30), (XF, SP)]


def trabeazione(sol):
    m = pianta()
    pl = spec(-1, m)[:-1] + m[1:]
    corsa(MO, pl, [(0.0, ZC - 0.01), (0.0, ZF - 0.08), (0.05, ZF - 0.07), (0.07, ZF - 0.05), (0.07, ZF), (0.0, ZF + 0.01)], -0.3)
    corsa(PI, pl, [(0.0, ZF - 0.02), (0.0, 9.16)], -0.3)
    corsa(MO, pl, [(0.0, 8.98), (0.03, 9.00), (0.03, 9.05), (0.10, 9.12), (0.16, 9.15), (0.16, 9.24)], -0.3)
    # soffitto profondo e lastra scura in cima
    corsa(MO, pl, [(0.0, 9.20), (0.50, 9.22), (0.50, 9.32), (0.53, 9.34), (0.53, 9.42), (0.0, 9.44)], -0.4)
    corsa(SC, pl, [(0.52, 9.40), (0.57, 9.44), (0.60, 9.48), (0.60, ZT), (0.35, ZT + 0.03)], -0.45)
    # triglifi con le gocce, e una mensola larga sopra ognuno
    posti = [(-1.55, 0.13), (1.55, 0.13)] + [(s * x, 1.08) for s in (-1, 1) for x in (2.66, 3.75, 4.84)]
    for x, d in posti:
        for k in (-1, 0, 1):
            tronco(MO, x + 0.115 * k, d + 0.015, ZF, 8.95, 0.047, 0.03, 0.047, 0.03)
            tronco(MO, x + 0.115 * k, d + 0.02, ZF - 0.135, ZF - 0.085, 0.045, 0.02, 0.025, 0.012)
        box(MO, x - 0.17, x + 0.17, 8.90, 9.0, d - 0.02, d + 0.06)
        box(MO, x - 0.17, x + 0.17, ZF - 0.09, ZF - 0.06, d - 0.02, d + 0.035)
    for x, d in posti + [(0.52, 0.13), (-0.52, 0.13)]:
        box(MO, x - 0.29, x + 0.29, 9.10, 9.23, d - 0.02, d + 0.44)
    for s in (-1, 1):
        for d in (0.60, -0.3):                             # e sui fianchi
            xx = 5.13 if d > 0.3 else XF
            box(MO, *sorted((s * xx, s * (xx + 0.44))), 9.10, 9.23, d - 0.25, d + 0.25)
    sol(True)
    box(PI, -XF, XF, ZC, ZT, SP, 0.10)
    for s in (-1, 1):
        box(PI, *sorted((s * 2.40, s * 5.10)), ZC, 9.30, 0.0, 1.05)
        solo_urto(lambda: box(PI, *sorted((s * 2.4, s * 5.5)), 9.2, ZT, 0.0, 1.5))
    sol(False)
    lontana(MO, [(-5.8, ZC), (5.8, ZC), (5.8, 9.18), (6.2, 9.40), (6.2, ZT), (-6.2, ZT), (-6.2, 9.40), (-5.8, 9.18)], -0.4, 0.30)
    for s in (-1, 1):
        a = 2.37
        lontana(MO, [(s * x, z) for x, z in ((a, ZC), (5.13, ZC), (5.13, 9.18), (5.7, 9.40), (5.7, ZT), (a - 0.6, ZT), (a - 0.6, 9.40), (a, 9.18))][::s], 0.2, 1.62)


TESTO = ((0.17, 13.33, 0.62, "D · O · M"), (0.145, 13.02, 1.36, "QVEM VRBIS DIGNITATI PAREM HINC ADITV"), (0.145, 12.78, 1.27, "CIVES CONVENÆQ· DIV EXOPTAVERANT"), (0.145, 12.55, 1.25, "TANDEM EXCITANTE D· THOMA RVFFO"), (0.145, 12.32, 0.83, "EX REGNI OPTIMATIBVS"),
         (0.145, 12.09, 0.83, "PROVINCIÆ MODERATORE"), (0.145, 11.86, 1.05, "INQ· EXERCITIBVS INVICTISSIMI REGIS"), (0.145, 11.63, 1.10, "FERDINANDI IV CASTRORVM PRÆFECTO"), (0.14, 11.40, 1.14, "D· OR· NICOLAVS PRATO GEN· VIRTVTEQ· CLARVS"), (0.14, 11.18, 0.74, "PATRIÆ CVRATOR ITERVM"),
         (0.14, 10.98, 1.27, "ÆRE PVB· EXSTRVXIT AN· DOM· MDCCLXXIV"), (0.135, 10.77, 1.40, "EIVSDEMQ· TVTELARI DIVO BLASIO STATVAM POS·"))


def fastigio(D, sol):
    d0, d1 = -0.95, 0.02
    sol(True)
    box(SC, -5.70, 5.70, ZT - 0.02, 10.22, SP, 0.10)
    box(SC, -5.62, 5.62, 10.20, ZA, SP, 0.02)
    # corpo della lapide, svasato come una campana
    orlo = curva([(1.90, 13.86), (1.86, 13.20), (1.80, 12.55), (1.76, 12.05), (1.80, 11.62), (1.98, 11.25), (2.24, 10.98), (2.62, 10.78), (2.95, ZA - 0.02)], 2)
    prisma(LA, [(-x, z) for x, z in orlo[::-1]] + orlo, d0, d1)
    sol(False)
    box(SC, -3.62, -2.60, ZA, 11.28, SP, SP + 0.55)
    corsa(SC, [(-5.70, SP), (-5.70, 0.10), (5.70, 0.10), (5.70, SP)], [(0.0, 10.12), (0.05, 10.16), (0.05, 10.22), (0.0, 10.26)], -0.2)
    # specchio della lapide in risalto
    m = [(1.42, 13.22), (1.42, 12.72)] + curva([(1.34, 12.66), (1.22, 12.42), (1.14, 12.0), (1.14, 11.6), (1.20, 11.25), (1.36, 10.92), (1.56, 10.70)], 2)
    prisma(LA, [(-x, z) for x, z in m[::-1]] + m, d1 - 0.02, d1 + 0.045)
    prisma(PI, [(-1.42, 12.74), (1.42, 12.74), (1.42, 13.225), (-1.42, 13.225)], d1, d1 + 0.050)
    for h, z, w, t in TESTO:
        lettere.riga(LE, t, -w, w, z - 0.02, h, d1 + (0.007 if z > 13.2 else 0.058 if z > 12.76 else 0.053), 0.13, 0.80)
    # cornice in alto
    corsa(MO, [(-1.92, d0), (-1.92, d1), (1.92, d1), (1.92, d0)], [(0.0, 13.62), (0.03, 13.64), (0.03, 13.70), (0.0, 13.72)], -0.2)
    corsa(MO, [(-1.92, d0), (-1.92, d1), (1.92, d1), (1.92, d0)], [(0.0, 13.80), (0.05, 13.84), (0.08, 13.92), (0.16, 13.96), (0.18, 14.0)], -0.3)
    corsa(SC, [(-1.92, d0), (-1.92, d1), (1.92, d1), (1.92, d0)], [(0.17, 13.98), (0.20, 14.0), (0.20, 14.12), (0.10, 14.15)], -0.48)
    box(SC, -1.92, 1.92, 14.0, 14.13, d0, d1)
    for s in (-1, 1):
        # volute sull'orlo: in alto il ricciolo, sotto la foglia, poi il ricciolino e il festone
        chiocciola(MO, s * 1.86, 13.36, 0.215, -0.30, 0.12, -s, 1.5, 0.36)
        kit.disc(MO, s * 1.86, 13.36, 0.19, -0.30, 0.07, 12)
        q = curva([(1.98, 13.53), (2.12, 13.30), (2.13, 13.05), (2.03, 12.80), (1.98, 12.62)], 3)
        nastro(MO, [(s * a, b) for a, b in q], [0.13 - 0.05 * k / len(q) for k in range(len(q))], -0.25, 0.08)
        chiocciola(MO, s * 2.10, 12.60, 0.115, -0.20, 0.09, s, 1.2, 0.42)
        nastro(MO, [(s * a, b) for a, b in ((1.80, 12.50), (1.92, 12.52), (2.04, 12.50))], [0.05] * 3, -0.2, 0.08)
        posa(ST, D["festone"], 0.0, 0.0, -0.05, 1.0, -s)
        # volute sul tetto della lapide
        chiocciola(ST, s * 1.93, 14.24, 0.125, -0.75, -0.10, -s, 1.2, 0.42)
        kit.disc(ST, s * 1.93, 14.24, 0.10, -0.75, -0.14, 10)
        corpo = [(1.90, 14.13), (0.72, 14.13), (0.74, 14.22), (0.92, 14.45), (1.02, 14.70), (1.30, 14.74), (1.42, 14.45), (1.62, 14.25), (1.90, 14.20)]
        prisma(ST, [(s * a, b) for a, b in corpo][::-s], -0.72, -0.16)
        q = curva([(1.92, 14.20), (1.64, 14.27), (1.44, 14.46), (1.36, 14.72)], 3)
        nastro(ST, [(s * a, b) for a, b in q], [0.09] * len(q), -0.76, -0.10)
        q = curva([(0.68, 14.15), (0.82, 14.28), (0.96, 14.46), (1.02, 14.64)], 3)
        nastro(ST, [(s * a, b) for a, b in q], [0.09] * len(q), -0.76, -0.10)
        kit.disc(ST, s * 1.13, 14.80, 0.29, -0.76, -0.12, 16)
        chiocciola(ST, s * 1.13, 14.80, 0.32, -0.80, -0.06, s, 1.5, 0.34)
        # grandi volute di fianco, appoggiate allo zoccolo
        corpo = curva([(5.22, 11.62), (4.90, 11.78), (4.62, 11.98), (4.40, 12.18), (4.16, 12.32), (3.90, 12.34), (3.66, 12.18), (3.58, 11.94), (3.72, 11.74), (3.86, 11.62), (3.78, 11.44), (3.62, 11.36), (3.56, 11.20), (3.66, 11.06), (3.84, 10.98), (3.96, ZA)], 2)
        prisma(SC, [(s * a, b) for a, b in [(5.10, ZA), (5.12, 11.30)] + corpo][::s], -0.60, -0.08)
        su = curva([(5.24, 11.64), (4.90, 11.80), (4.62, 12.00), (4.40, 12.20), (4.14, 12.35), (3.88, 12.36), (3.64, 12.22), (3.55, 11.98), (3.66, 11.80), (3.84, 11.80), (3.92, 11.94)], 3)
        nastro(ST, [(s * a, b) for a, b in su], [0.11] * len(su), -0.64, 0.02)
        chiocciola(ST, s * 3.74, 11.20, 0.21, -0.62, 0.0, s, 1.4, 0.40)
        q = curva([(5.24, 11.64), (5.10, 11.45), (5.06, 11.20), (5.16, 10.98), (5.34, 10.86)], 3)
        nastro(ST, [(s * a, b) for a, b in q], [0.09] * len(q), -0.60, 0.0)
        chiocciola(ST, s * 5.46, 10.92, 0.22, -0.62, 0.0, -s, 1.5, 0.38)
        kit.disc(ST, s * 5.46, 10.90, 0.17, -0.60, -0.06, 12)
        posa(ST, D["foglia"], s * 4.62, ZA + 0.02, -0.08, 1.20, -s, giro=0.0)
        posa(ST, D["foglia"], s * 4.10, ZA + 0.02, -0.10, 0.95, s)
        lontana(ST, [(s * a, b) for a, b in ((5.6, ZA), (5.55, 11.1), (5.2, 11.1), (5.2, 11.7), (4.4, 12.2), (4.0, 12.4), (3.6, 12.1), (3.85, 11.6), (3.55, 11.2), (3.9, ZA))][::s], -0.6, -0.05)
        lontana(ST, [(s * a, b) for a, b in ((2.05, 14.13), (2.05, 14.35), (1.5, 14.4), (1.4, 14.95), (1.0, 15.1), (0.85, 14.7), (0.7, 14.13))][::s], -0.75, -0.1)
        prima = dietro(-0.75)                              # la stessa, vista dal centro storico
        lontana(ST, [(s * a, b) for a, b in ((2.05, 14.13), (2.05, 14.35), (1.5, 14.4), (1.4, 14.95), (1.0, 15.1), (0.85, 14.7), (0.7, 14.13))][::s], -0.6, 0.0)
        kit.frame[:] = prima
        lontana(ST, [(s * a, b) for a, b in ((1.8, 13.5), (2.15, 13.4), (2.1, 12.4), (2.05, 11.6), (2.6, 11.05), (2.6, 10.8), (2.0, 11.2), (1.76, 12.0))][::-s], -0.3, 0.06)
    posa(ST, D["base"], 0.0, 14.12, -0.42, 1.0)
    for s in (-1, 1):
        chiocciola(ST, s * 0.50, 14.27, 0.13, -0.60, -0.08, s, 1.2, 0.42)
    box(ST, -0.40, 0.40, 14.52, 14.62, -0.78, -0.08)
    box(ST, -0.35, 0.35, 14.61, 14.74, -0.74, -0.12)
    posa(ST, D["biagio"], 0.0, 14.72, -0.43, 1.31)
    lontano_tornito(ST, 0.0, -0.43, [(14.12, 0.5), (14.7, 0.40), (15.5, 0.36), (16.3, 0.45), (16.55, 0.2), (16.9, 0.18), (17.33, 0.03)], 6)
    solo_urto(lambda: box(ST, -0.42, 0.42, 14.1, 17.2, -0.8, -0.05))


# ---- passaggio e lato verso il centro ---------------------------------------------------------------------------------------
def passaggio(sol):
    """volta a botte che si allarga verso il centro: un solido solo."""
    n = 16
    sez = []
    for xa, d, zs, zc, larg, tetto in ((2.02, SP + 0.02, 5.0, 6.98, 3.6, 8.15), (2.32, RETRO, 5.15, 7.50, 3.6, 8.15)):
        v = [(-xa, FONDO), (-xa, zs - 0.01)] + [(-xa * math.cos(math.pi * k / n), zs + (zc - zs) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(xa, zs - 0.01), (xa, FONDO)]
        e = [(-larg, FONDO), (-larg, zs)] + [(-larg + 2 * larg * k / n, tetto) for k in range(n + 1)] + [(larg, zs), (larg, FONDO)]
        sez.append([kit.P(x, z, d) for x, z in v] + [kit.P(x, z, d) for x, z in e])
    m = n + 5
    f = []
    for i in range(m - 1):
        f += [[i, i + 1, 2 * m + i + 1, 2 * m + i], [m + i, 3 * m + i, 3 * m + i + 1, m + i + 1], [i, m + i, m + i + 1, i + 1], [2 * m + i, 2 * m + i + 1, 3 * m + i + 1, 3 * m + i]]
    f += [[0, 2 * m, 3 * m, m], [m - 1, 2 * m - 1, 4 * m - 1, 3 * m - 1]]
    sol(True)
    kit.add(BA, sez[0] + sez[1], f)
    for s in (-1, 1):                                      # le stanze ai lati, dietro la facciata
        box(BA, *sorted((s * 3.55, s * XF)), FONDO, 8.15, RETRO + 0.25, SP + 0.1)
    sol(False)
    box(SC, -XF, XF, 8.10, 8.22, RETRO + 0.05, SP + 0.02)
    prima = dietro(RETRO)
    corsa(SC, [(-3.62, -0.4), (-3.62, 0.0), (3.62, 0.0), (3.62, -0.4)], [(0.0, 7.94), (0.05, 7.97), (0.06, 8.04), (0.16, 8.10), (0.16, 8.20), (0.0, 8.24)], -0.3)
    k = 18
    giro = lambda r: [(r * math.cos(t), 5.15 + (r + 0.03) * math.sin(t)) for t in (math.pi - math.pi * i / k for i in range(k + 1))]
    sagoma(BA, giro(2.32), [(0.0, 0.008), (0.26, 0.008), (0.26, 0.0)], 0.0, -0.05)
    # pluviale: imbuto e tubo di ferro
    box(FE, 2.62, 2.92, 7.55, 7.72, 0.0, 0.18)
    kit.tube(FE, (2.77, 7.55, 0.09), (2.95, 7.25, 0.09), 0.06, seg=8)
    kit.tube(FE, (2.95, 7.25, 0.09), (3.32, 7.18, 0.09), 0.055, seg=8)
    kit.tube(FE, (3.32, 7.22, 0.09), (3.32, 2.2, 0.09), 0.055, seg=8)
    kit.frame[:] = prima
    # il retro della trabeazione e dello zoccolo, di conci a vista
    box(BA, -XF, XF, 8.2, ZT, SP - 0.06, SP + 0.05)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    dadi(sol)
    arcone(D, sol)
    trabeazione(sol)
    fastigio(D, sol)
    passaggio(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join((PI, BA, SC, LA))
    ob["lod1_via"] = ",".join((ST, MO, RS, LE, FE, AR))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("lecce_sb_", 1774, {
        PI: ("conci", 256, 9, 4, 0.050, 0.90, 0.10), MO: rumore(0.08), BA: ("conci", 256, 8, 4, 0.060, 0.87, 0.10), AR: ("conci", 256, 4, 2, 0.060, 0.90, 0.14), SC: ("conci", 256, 8, 4, 0.080, 0.82, 0.22), LA: ("conci", 256, 9, 4, 0.050, 0.90, 0.18),
        ST: rumore(0.16, 0.004), RS: rumore(0.08), LE: rumore(0.05), FE: rumore(0.08)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
