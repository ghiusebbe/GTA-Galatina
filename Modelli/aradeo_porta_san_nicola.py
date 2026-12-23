"""
Porta San Nicola ad Aradeo, con la Torre dell'Orologio: l'unica porta rimasta del vecchio paese murato (Piazzetta Indipendenza, verso Viale della Repubblica).
Arco a sesto leggermente acuto fra due avancorpi coi riccioli, stemma del Comune, San Nicola nella nicchia, orologio e campana dell'Ottocento.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/aradeo_porta_san_nicola.blend --python Modelli/aradeo_porta_san_nicola.py [-- bozza]
    blender -b Modelli/aradeo_porta_san_nicola.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme alla pianta della Regione (Tools/sorgenti/aradeo_porta_san_nicola/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse dell'arco (a destra di chi guarda da levante), z dal selciato, d sporgenza dal muro dell'arco (negativa = verso la piazzetta).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, anello, arco, chiocciola, corsa, curva, muro_forato, nastro, posa, scolpisci, specchia, tornito, viso  # noqa: E402

ID = "aradeo_porta_san_nicola"
P_ = "arps_"
PI, MO, SC, SB, GB, GT, IN, NI, ST, BL, QU, NU, MA, MI, FE, BZ, TT = (P_ + n for n in (
    "pietra", "modanature", "cornice_scura", "zoccolo", "giallo_basso", "giallo_torre", "intonaco", "nicchia", "statue", "balaustri", "quadrante", "numeri", "marmo", "marmo_scuro", "ferro", "bronzo", "lastrico"))
kit.COLORS.update({
    PI: (0.81, 0.76, 0.655), MO: (0.835, 0.785, 0.685), SC: (0.50, 0.475, 0.415), SB: (0.66, 0.625, 0.54), GB: (0.875, 0.735, 0.455), GT: (0.87, 0.80, 0.60), IN: (0.87, 0.83, 0.745), NI: (0.29, 0.33, 0.36),
    ST: (0.79, 0.745, 0.65), BL: (0.82, 0.775, 0.675), QU: (0.90, 0.90, 0.88), NU: (0.09, 0.09, 0.10), MA: (0.62, 0.63, 0.63), MI: (0.52, 0.53, 0.53), FE: (0.12, 0.12, 0.13),
    BZ: (0.21, 0.20, 0.17), TT: (0.62, 0.59, 0.52)})
kit.TILE.update({PI: 2.0, MO: 3.0, SC: 2.0, SB: 2.0, GB: 4.0, GT: 4.0, IN: 4.0, NI: 2.0, ST: 1.5, BL: 1.5, QU: 1.5, NU: 1.0, MA: 1.5, MI: 1.5, FE: 1.0, BZ: 1.0, TT: 3.0})
A, B = (-1.0, -1.0), (1.0, -1.0)                           # il punto del luogo sta sotto l'arco, 1 m dietro il muro

FONDO = -0.6
DR = -2.25                                                 # muro verso la piazzetta, a filo col retro della torre
DP, XI, XE = 2.71, 2.17, 4.50                              # avancorpi: quanto escono, spigolo interno ed esterno
ZP = 5.53                                                  # cima degli avancorpi
ZM = 6.38                                                  # cima del muro dell'arco
DT, H1, H2 = -0.50, 1.98, 1.93                             # torre: filo davanti, mezza larghezza sotto e sopra
Z1, Z2, Z3 = 11.20, 15.86, 16.64                           # cornice di mezzo, cornice alta, corrimano
QX, QZ = 0.0, 13.28                                        # centro dell'orologio
VANO = specchia([(1.30, FONDO), (1.30, 2.85), (1.265, 3.14), (1.17, 3.42), (1.01, 3.67), (0.79, 3.88), (0.53, 4.05), (0.26, 4.17), (0.0, 4.24)])
BORDO = specchia([(1.60, FONDO - 0.02), (1.60, 2.85), (1.565, 3.19), (1.46, 3.53), (1.27, 3.84), (1.00, 4.10), (0.67, 4.31), (0.33, 4.46), (0.0, 4.54)])


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def dietro(d):
    """gira il piano di lavoro verso la piazzetta, sul muro a sporgenza d. Rende il piano di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, -ux, -uy, -nx, -ny]
    return prima


def ottagono(x0, x1, z0, z1, s):
    return [(x0 + s, z0), (x1 - s, z0), (x1, z0 + s), (x1, z1 - s), (x1 - s, z1), (x0 + s, z1), (x0, z1 - s), (x0, z0 + s)]


def giro(h, d0=DR, d1=DT):
    """pianta della torre, tutto il giro, cominciando da dietro in mezzo."""
    return [(0.0, d0), (-h, d0), (-h, d1), (h, d1), (h, d0), (0.0, d0)]


def pianta_avancorpo(s):
    q = [(XI, 0.0), (XI, DP), (XE, DP), (XE, 0.4)]
    return q if s > 0 else [(-x, d) for x, d in q[::-1]]


def listello(mat, sagoma, t, d0, d1):
    """cordoncino attorno a uno specchio incassato."""
    cx, cz = sum(p[0] for p in sagoma) / len(sagoma), sum(p[1] for p in sagoma) / len(sagoma)
    fuori = []
    for x, z in sagoma:
        fuori.append((x + math.copysign(t, x - cx), z + math.copysign(t, z - cz)))
    sagoma = [(x - math.copysign(0.008, x - cx), z - math.copysign(0.008, z - cz)) for x, z in sagoma]        # non sullo stesso piano del bordo
    anello(mat, sagoma, fuori, [(0, d0), (0, d1), (1, d1), (1, d0)])


def stemma():
    """stemma sopra l'arco: scudo in un cartoccio a riccioli con la corona bassa. Consumato: del campo si riconosce solo un calice (il simbolo del Comune)."""
    ov = lambda t, a, b: (a * math.cos(t), -0.02 + b * math.sin(t))
    q = [("u", (0, -0.02, 0.0), (0.36, 0.42, 0.07)), ("u", (0, -0.02, 0.03), (0.255, 0.29, 0.075))]
    q += [("c", (*ov(math.pi * k / 9, 0.27, 0.31), 0.07), (*ov(math.pi * (k + 1) / 9, 0.27, 0.31), 0.07), 0.026, 0.026) for k in range(18)]
    q += [("t", (0, 0.03, 0.105), (0, 0.15, 0.105), 0.045, 0.105), ("c", (0, -0.12, 0.112), (0, 0.05, 0.122), 0.028, 0.026), ("u", (0, -0.03, 0.12), (0.048, 0.028, 0.035)), ("t", (0, -0.17, 0.09), (0, -0.10, 0.09), 0.10, 0.03)]
    for l in (-1, 1):
        for x, z, r in ((0.36, 0.17, 0.070), (0.39, 0.00, 0.050), (0.36, -0.17, 0.075), (0.21, -0.37, 0.080), (0.22, 0.29, 0.060)):
            q += [("t", (l * x, z, -0.02), (l * x, z, 0.09), r, r * 0.9), ("t", (l * x, z, 0.085), (l * x, z, 0.12), r * 0.45, r * 0.38)]
        q += [("c", (l * 0.36, -0.17, 0.03), (l * 0.21, -0.37, 0.03), 0.04, 0.04), ("c", (l * 0.36, 0.17, 0.03), (l * 0.36, -0.17, 0.03), 0.035, 0.04), ("c", (l * 0.21, -0.41, 0.03), (0, -0.44, 0.03), 0.05, 0.05)]
    # corona bassa: cerchio e palline
    giro_ = [(0.24 * math.cos(a), 0.35 + 0.05 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
    q += [("c", (*a, 0.06), (*b, 0.06), 0.035, 0.035) for a, b in zip(giro_, giro_[1:])] + [("u", (0.225 * math.cos(a), 0.41 + 0.065 * math.sin(a), 0.06), (0.032, 0.036, 0.032)) for a in (math.pi * k / 6 for k in range(7))]
    return scolpisci("aradeo_stemma", q, 0.0125, 2600, 1)


# ---- il muro con l'arco -----------------------------------------------------------------------------------------------------
def muro(sol):
    mezzo = [((a + c) / 2, (b + e) / 2) for (a, b), (c, e) in zip(VANO, BORDO)]
    muro_forato(GB, -3.3, 3.5, FONDO - 0.05, 5.90, mezzo, -0.35, 0.0)
    muro_forato(IN, -3.3, 3.5, FONDO - 0.05, 5.90, mezzo, DR, -0.35)
    sol(True)
    # 4 cm più largo del vano, dentro lo spessore della ghiera: sullo stesso piano le due facce sfarfallano
    muro_forato(IN, -3.28, 3.48, FONDO - 0.04, 6.30, [(x * 1.03, z + (0.04 if z > 0 else 0.0)) for x, z in VANO if abs(x) in (1.30, 1.17, 0.79, 0.0)], DR + 0.05, -0.05)
    sol(False)
    anello(PI, VANO, BORDO, [(0, DR - 0.05), (0, 0.05), (0.86, 0.05), (1, 0.035), (1, DR - 0.05)])
    box(TT, -3.28, 3.48, 6.15, ZM - 0.02, DR, 0.05)
    fascia = [(0.03, 5.85), (0.03, 6.13)]
    cima = [(0.07, 6.15), (0.09, 6.20), (0.19, 6.24), (0.19, 6.31)]
    corsa(PI, [(-3.3, 0.0), (3.5, 0.0)], [(0.0, 5.84)] + fascia, -0.3)
    corsa(MO, [(-3.3, 0.0), (3.5, 0.0)], [(0.03, 6.12)] + cima[:3], -0.3)
    corsa(SC, [(-3.3, 0.0), (3.5, 0.0)], [(0.18, 6.235), (0.20, 6.26), (0.22, 6.36), (0.0, ZM)], -0.55)
    prima = dietro(DR)
    corsa(PI, [(-3.5, 0.0), (3.3, 0.0)], [(0.0, 5.84)] + fascia, -0.3)
    corsa(MO, [(-3.5, 0.0), (3.3, 0.0)], [(0.03, 6.12)] + cima[:3], -0.3)
    corsa(SC, [(-3.5, 0.0), (3.3, 0.0)], [(0.18, 6.235), (0.20, 6.26), (0.22, 6.36), (0.0, ZM)], -0.3)
    kit.frame[:] = prima
    posa(ST, stemma(), 0.0, 5.05, 0.0, 0.80)
    lontana(ST, [(0.30 * math.cos(a), 5.05 + 0.36 * math.sin(a)) for a in (math.pi * k / 4 for k in range(8))], 0.0, 0.08)


# ---- i due avancorpi coi riccioli -------------------------------------------------------------------------------------------
def avancorpo(s, sol):
    pl = pianta_avancorpo(s)
    sol(True)
    box(IN, *X(s, 3.2, XE), FONDO, ZP - 0.06, -0.1, DP - 0.10)
    box(GB, *X(s, XI, 3.25), FONDO, ZP - 0.06, -0.1, DP - 0.10)
    sol(False)
    a, b = X(s, 2.52, 4.08)
    specchio = ottagono(a, b, 1.08, 4.58, 0.32)
    muro_forato(PI, *X(s, XI, XE), FONDO, 5.10, specchio, DP - 0.10, DP)
    box(GB, a - 0.1, b + 0.1, 1.0, 4.66, DP - 0.12, DP - 0.045)
    listello(MO, specchio, 0.035, DP - 0.05, DP + 0.012)
    corsa(PI, pl, [(0.07, FONDO), (0.07, 0.60)], -0.2)
    corsa(SB, pl, [(0.07, 0.595), (0.12, 0.62), (0.15, 0.67), (0.14, 0.71), (0.09, 0.73), (0.0, 0.80)], -0.2)
    corsa(MO, pl, [(0.015, 4.95), (0.05, 4.97), (0.06, 5.04), (0.02, 5.07), (0.02, 5.28), (0.05, 5.30), (0.08, 5.35), (0.15, 5.38), (0.15, 5.41)], -0.2)
    corsa(SC, pl, [(0.15, 5.405), (0.18, 5.43), (0.20, 5.50), (0.20, 5.53), (0.0, 5.56)], -0.2)
    box(TT, *X(s, XI + 0.05, XE - 0.05), ZP - 0.1, ZP + 0.02, -0.1, DP - 0.05)
    ricciolo(s * 3.36)
    piedistallo(s)


def ricciolo(xc):
    """fastigio a riccioli sull'orlo dell'avancorpo: due coppie di volute, specchio incavato, vaso con la fiamma spezzata."""
    d0, d1 = 2.12, 2.58
    lato = curva([(0.93, 5.56), (0.74, 5.72), (0.60, 5.94), (0.51, 6.20), (0.455, 6.48), (0.44, 6.70)], 4)
    prisma(PI, [(xc + x, z) for x, z in lato] + [(xc + 0.44, 6.86), (xc - 0.44, 6.86)] + [(xc - x, z) for x, z in lato[::-1]], d0 + 0.05, d1 - 0.05)
    lontana(ST, [(xc - 1.0, 5.56), (xc + 1.0, 5.56), (xc + 0.62, 5.95), (xc + 0.46, 6.86), (xc - 0.46, 6.86), (xc - 0.62, 5.95)], d0, d1)
    for q in (-1, 1):
        # nastro che scende dalla voluta alta a quella bassa, con lo spessore del fastigio
        filo = curva([(0.50, 6.62), (0.52, 6.40), (0.57, 6.18), (0.66, 5.95), (0.80, 5.75), (0.98, 5.61)], 4)
        nastro(MO, [(xc + q * x, z) for x, z in filo], [0.11 + 0.05 * i / len(filo) for i in range(len(filo))], d0, d1)
        nastro(ST, [(xc + q * (x - 0.13), z + 0.01) for x, z in filo], 0.035, d1 - 0.07, d1 - 0.015)
        for x, z, r in ((1.03, 5.785, 0.215), (0.65, 6.545, 0.17)):
            chiocciola(ST, xc + q * x, z, r * 0.93, d1 - 0.03, d1 + 0.03, -q if z < 6 else q, 1.5, 0.30)
            prima = kit.frame[:]
            tornito(MO, xc + q * x, z, [(0.0, d0), (r * 0.97, d0), (r, d0 + 0.03), (r, d1 - 0.03), (r * 0.94, d1), (0.0, d1)], 18)
            kit.frame[:] = prima
    nastro(ST, [(xc - 0.33 + 0.066 * k, 6.72 - 0.05 * math.sin(math.pi * k / 10)) for k in range(11)], 0.03, d1 - 0.07, d1 - 0.015)
    nastro(ST, [(xc - 0.62 + 0.124 * k, 5.60 + 0.09 * math.sin(math.pi * k / 10)) for k in range(11)], 0.035, d1 - 0.07, d1 - 0.015)
    dm = (d0 + d1) / 2
    for m, h, z0, z1, e in ((MO, 0.46, 6.85, 6.90, 0.25), (SC, 0.52, 6.90, 6.96, 0.30), (SC, 0.44, 6.96, 7.02, 0.24)):
        box(m, xc - h, xc + h, z0, z1, dm - e, dm + e)
    lathe(SC, xc, dm, 7.01, [(0.0, 0.26), (0.05, 0.25), (0.07, 0.17), (0.10, 0.17), (0.15, 0.27), (0.21, 0.29), (0.26, 0.25), (0.27, 0.0)], seg=14)
    f = scolpisci("aradeo_fiamma", [("c", (-0.05, 0.02, 0), (-0.01, 0.16, 0), 0.10, 0.075), ("c", (-0.01, 0.16, 0), (0.085, 0.29, 0), 0.07, 0.018), ("c", (0.05, 0.02, 0), (0.06, 0.15, 0.0), 0.08, 0.05)]
                  + [("c", (-0.10 + 0.05 * k, 0.03, 0.08), (0.01 + 0.03 * k, 0.24, 0.035), 0.022, 0.010) for k in range(3)], 0.012, 260, 1)
    posa(ST, f, xc - 0.02, 7.25, dm)


def statuette():
    """le due figure sui piedistalli, dalle foto: un guerriero col cappello piumato, la spada alzata e lo scudo; una figura in veste lunga col braccio alzato."""
    capo = [("u", (0.02, 1.665, 0.0), (0.19, 0.030, 0.16)), ("u", (0.02, 1.71, -0.01), (0.10, 0.075, 0.095)), ("c", (0.08, 1.75, 0.0), (-0.02, 1.82, -0.05), 0.035, 0.020)]
    spada = [("c", (-0.37, 1.66, 0.12), (0.00, 1.715, 0.20), 0.022, 0.012), ("c", (-0.36, 1.60, 0.12), (-0.375, 1.71, 0.12), 0.018, 0.018)]
    scudo = [("u", (0.36, 1.05, 0.16), (0.16, 0.25, 0.045)), ("u", (0.36, 1.05, 0.195), (0.10, 0.17, 0.03))]
    manto = [("c", (-0.12, 1.25, -0.08), (-0.34, 0.66, -0.08), 0.08, 0.10), ("c", (0.10, 1.22, -0.10), (0.16, 0.60, -0.12), 0.09, 0.09)]
    roccia = [("u", (-0.14, 0.05, 0.06), (0.20, 0.10, 0.17)), ("u", (0.15, 0.06, 0.03), (0.20, 0.11, 0.18)), ("u", (0.02, 0.05, 0.16), (0.17, 0.08, 0.12))]
    a = scolpisci("aradeo_guerriero", _ritto(((-0.33, 1.30, 0.05), (0.31, 1.02, 0.05)), ((-0.36, 1.58, 0.12), (0.32, 1.06, 0.14)), viso(0.02, 1.535, 0.045, 0.118), capo + spada + scudo + manto + roccia,
                                                 gonna=False, manto=0), 0.013, 2400, 2)
    bimbo = [("u", (0.36, 0.78, 0.10), (0.10, 0.17, 0.09)), ("u", (0.37, 1.00, 0.12), (0.075, 0.085, 0.075)), ("c", (0.34, 0.68, 0.12), (0.30, 0.42, 0.10), 0.05, 0.035), ("c", (0.40, 0.68, 0.12), (0.41, 0.44, 0.10), 0.05, 0.035)]
    b = scolpisci("aradeo_veste", _ritto(((-0.30, 1.22, 0.06), (0.30, 1.04, 0.05)), ((-0.35, 1.60, 0.10), (0.31, 0.92, 0.17)), viso(0.02, 1.535, 0.045, 0.122), bimbo, manto=1), 0.013, 2400, 2)
    return a, b


def piedistallo(s):
    x, d = s * 2.60, -0.02
    box(PI, x - 0.29, x + 0.29, ZM - 0.05, 6.72, d - 0.27, d + 0.27)
    box(SC, x - 0.35, x + 0.35, 6.72, 6.79, d - 0.33, d + 0.33)
    box(SC, x - 0.29, x + 0.29, 6.79, 7.02, d - 0.27, d + 0.27)
    posa(ST, statuette()[0 if s < 0 else 1], x, 7.02, d, 0.58)
    lontana(ST, [(x - 0.13, 7.02), (x + 0.13, 7.02), (x + 0.14, 7.60), (x + 0.05, 7.98), (x - 0.05, 7.98), (x - 0.14, 7.60)], d - 0.08, d + 0.08)


def lapide():
    """lapide di marmo sull'avancorpo di destra: cornice, borchie, cartiglio in cima. Le righe del testo non si leggono dalle foto."""
    d, xc = DP - 0.045, 3.30
    a, b, z0, z1 = xc - 0.64, xc + 0.64, 1.50, 2.54
    prisma(MA, [(a - 0.03, z0 - 0.03), (a + 0.22, z0), (b - 0.22, z0), (b + 0.03, z0 - 0.03), (b, z0 + 0.22), (b, z1 - 0.22), (b + 0.03, z1 + 0.03), (b - 0.22, z1), (a + 0.22, z1), (a - 0.03, z1 + 0.03), (a, z1 - 0.22), (a, z0 + 0.22)], d - 0.02, d + 0.06)
    prisma(MA, [(xc - 0.12, z1 - 0.02), (xc + 0.12, z1 - 0.02), (xc + 0.12, z1 + 0.10), (xc + 0.17, z1 + 0.17), (xc + 0.10, z1 + 0.24), (xc - 0.10, z1 + 0.24), (xc - 0.17, z1 + 0.17), (xc - 0.12, z1 + 0.10)], d - 0.02, d + 0.05)
    for e, f, g, h in ((a + 0.16, b - 0.16, z0 + 0.14, z0 + 0.18), (a + 0.16, b - 0.16, z1 - 0.18, z1 - 0.14), (a + 0.16, a + 0.20, z0 + 0.14, z1 - 0.14), (b - 0.20, b - 0.16, z0 + 0.14, z1 - 0.14)):
        box(MA, e, f, g, h, d, d + 0.095)
    box(MI, a + 0.19, b - 0.19, z0 + 0.17, z1 - 0.17, d, d + 0.066)
    for k in range(8):
        w = (0.40, 0.34, 0.42, 0.38, 0.42, 0.36, 0.41, 0.22)[k]
        box(MA, xc - w, xc + w, z1 - 0.26 - 0.075 * k, z1 - 0.245 - 0.075 * k, d, d + 0.069)
    for x in (a + 0.08, a + 0.27, b - 0.27, b - 0.08):
        for z in (z0 + 0.08, z1 - 0.08):
            box(NU, x - 0.022, x + 0.022, z - 0.022, z + 0.022, d, d + 0.075)


# ---- la torre ---------------------------------------------------------------------------------------------------------------
def san_nicola():
    """vescovo benedicente: mitra, pianeta corta sul camice a pieghe, stola col gallone, libro con le tre palle d'oro."""
    q = _ritto(((-0.31, 1.10, 0.10), (0.30, 1.02, 0.06)), ((-0.36, 1.42, 0.17), (0.17, 1.10, 0.21)), viso(0.02, 1.52, 0.045, 0.122, 0.10), manto=0)
    q += [("t", (0.02, 1.60, 0.02), (0.02, 1.70, 0.02), 0.120, 0.130), ("t", (0.02, 1.69, 0.02), (0.02, 1.86, 0.02), 0.130, 0.070), ("t", (0.02, 1.85, 0.02), (0.02, 1.99, 0.02), 0.072, 0.014)]
    q += [("c", (0.02, 1.64, 0.145), (0.02, 1.90, 0.065), 0.018, 0.014), ("c", (-0.075, 1.625, 0.12), (0.115, 1.625, 0.12), 0.018, 0.018)]      # mitra
    q += [("t", (0.02, 0.66, 0.0), (0.02, 1.20, 0.0), 0.245, 0.185), ("u", (0.02, 0.70, 0.02), (0.245, 0.10, 0.215)), ("c", (0.02, 0.72, 0.235), (0.02, 1.24, 0.165), 0.030, 0.026)]                    # pianeta e gallone
    q += [("c", (0.02 + l * 0.02, 1.20, 0.17), (0.02 + l * 0.16, 1.36, 0.05), 0.026, 0.026) for l in (-1, 1)]
    q += [("c", (0.02 + 0.235 * math.cos(t), 0.66, 0.02 + 0.215 * math.sin(t)), (0.02 + 0.20 * math.cos(t), 0.80, 0.02 + 0.18 * math.sin(t)), 0.022, 0.014) for t in (math.pi * (k + 0.5) / 9 for k in range(9))]
    q += [("b", (0.17, 1.13, 0.24), (0.105, 0.018, 0.075))] + [("u", (0.17 + x, 1.175 + h, 0.25), (0.034, 0.034, 0.034)) for x, h in ((-0.045, 0), (0.045, 0), (0.0, 0.05))]
    q += [("c", (-0.36, 1.44, 0.18), (-0.35, 1.53, 0.20), 0.016, 0.012), ("c", (-0.375, 1.44, 0.18), (-0.385, 1.52, 0.20), 0.015, 0.011)]                                                                        # dita
    return scolpisci("aradeo_san_nicola", q, 0.0105, 4200, 2)


def torre_bassa(sol):
    sol(True)
    box(IN, -H1, H1, ZM - 0.1, Z1 - 0.1, DR, -0.95)
    box(IN, -H1, H1, 8.42, Z1 - 0.1, -1.0, DT - 0.06)
    for s in (-1, 1):
        box(IN, *X(s, 0.50, H1), ZM - 0.1, 8.45, -1.0, DT - 0.06)
    sol(False)
    arcata = lambda r, zb: specchia([(r, zb)] + [(r * math.cos(math.pi * k / 16), 7.82 + r * math.sin(math.pi * k / 16)) for k in range(9)])
    s, z0, z1, w = 0.36, 6.92, 10.52, 1.60
    # lastra di pietra con lo specchio smussato e, sotto, il posto della nicchia
    muro_forato(PI, -H1, H1, ZM - 0.06, Z1 - 0.1, specchia([(0.47, ZM - 0.02), (0.47, z0), (w - s, z0), (w, z0 + s), (w, z1 - s), (w - s, z1), (0.0, z1)]), DT - 0.06, DT)
    muro_forato(GT, -w - 0.06, w + 0.06, ZM - 0.04, z1 + 0.06, arcata(0.47, ZM - 0.01), DT - 0.08, DT - 0.045)
    nastro(MO, [(0.56, z0), (w - s, z0), (w, z0 + s), (w, z1 - s), (w - s, z1), (s - w, z1), (-w, z1 - s), (-w, z0 + s), (s - w, z0), (-0.56, z0)], 0.05, DT - 0.05, DT + 0.008)
    anello(MO, arcata(0.40, ZM - 0.005), arcata(0.57, ZM - 0.005), [(0, DT - 0.46), (0, DT + 0.03), (0.45, DT + 0.06), (0.85, DT + 0.06), (1, DT + 0.02), (1, DT - 0.1)])
    box(NI, -0.5, 0.5, ZM - 0.05, 8.35, DT - 0.47, DT - 0.40)
    box(SC, -0.40, 0.40, ZM - 0.05, ZM + 0.05, DT - 0.42, DT + 0.02)
    posa(ST, san_nicola(), 0.0, ZM + 0.05, DT - 0.17, 0.855)
    lontana(ST, [(-0.22, ZM + 0.05), (0.22, ZM + 0.05), (0.20, 7.45), (0.06, 7.85), (0.0, 8.08), (-0.06, 7.85), (-0.20, 7.45)], DT - 0.30, DT - 0.10)
    corsa(MO, giro(H1), [(0.0, 10.90), (0.05, 10.92), (0.05, 10.98), (0.10, 11.02), (0.14, 11.06)], -0.3)
    corsa(SC, giro(H1), [(0.13, 11.055), (0.16, 11.08), (0.18, 11.16), (0.0, 11.24)], -0.3)


def asta(mat, x, z, a, r0, r1, w0, w1, d0, d1, lato=0.0, lato1=None):
    """stanghetta sul quadrante, da r0 a r1 dal punto (x, z) nella direzione a, spostata di lato."""
    c, s = math.cos(a), math.sin(a)
    l1 = lato if lato1 is None else lato1
    p = lambda r, t: (x + r * c + t * s, z + r * s - t * c)
    prisma(mat, [p(r0, lato - w0), p(r1, l1 - w1), p(r1, l1 + w1), p(r0, lato + w0)], d0, d1)


NUMERI = {1: "I", 2: "II", 3: "III", 4: "IIII", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII"}


def orologio():
    d = DT - 0.05
    tornito(MO, QX, QZ, [(0.66, d - 0.05), (0.66, d + 0.03), (0.70, d + 0.06), (0.80, d + 0.12), (0.86, d + 0.13), (0.885, d + 0.10), (0.89, d - 0.05)], 36)
    tornito(QU, QX, QZ, [(0.0, d - 0.03), (0.68, d - 0.03), (0.68, d + 0.02), (0.0, d + 0.02)], 36)
    for k in range(60):
        a = 2 * math.pi * k / 60
        asta(NU, QX, QZ, a, 0.60, 0.628, 0.011 if k % 5 else 0.018, 0.011 if k % 5 else 0.018, d, d + 0.025)
    for h, t in NUMERI.items():
        a = math.pi / 2 - 2 * math.pi * h / 12
        larghi = {"I": 0.036, "V": 0.074, "X": 0.074}
        x = -sum(larghi[c] for c in t) / 2
        for c in t:                                        # si leggono dal centro: la testa della lettera guarda fuori
            w = larghi[c]
            m = x + w / 2
            if c == "I":
                asta(NU, QX, QZ, a, 0.43, 0.575, 0.010, 0.010, d, d + 0.026, m)
            elif c == "V":
                asta(NU, QX, QZ, a, 0.43, 0.575, 0.010, 0.011, d, d + 0.026, m, m - 0.027)
                asta(NU, QX, QZ, a, 0.43, 0.575, 0.006, 0.006, d, d + 0.027, m, m + 0.027)
            else:
                asta(NU, QX, QZ, a, 0.43, 0.575, 0.011, 0.011, d, d + 0.026, m + 0.027, m - 0.027)
                asta(NU, QX, QZ, a, 0.43, 0.575, 0.006, 0.006, d, d + 0.027, m - 0.027, m + 0.027)
            x += w
    for giro_, lungo, w in (((10 + 50 / 60) / 12, 0.36, 0.030), (50 / 60, 0.55, 0.022)):
        a = math.pi / 2 - 2 * math.pi * giro_
        asta(NU, QX, QZ, a, -0.12, lungo * 0.72, w * 0.8, w, d, d + 0.040)
        asta(NU, QX, QZ, a, lungo * 0.72, lungo, w, 0.003, d, d + 0.040)
    kit.disc(NU, QX, QZ, 0.045, d, d + 0.05, 10)
    # da lontano: dodici tacche e le lancette
    raggio = lambda a, r0, r1, w: [(QX + r * math.cos(a) + q * math.sin(a), QZ + r * math.sin(a) - q * math.cos(a)) for r, q in ((r0, -w), (r0, w), (r1, w), (r1, -w))]
    for k in range(12):
        lontana(NU, raggio(math.pi * k / 6, 0.45, 0.60, 0.022), d, d + 0.035, fianchi=False)
    for giro_, lungo in ((10.833 / 12, 0.36), (50 / 60, 0.55)):
        lontana(NU, raggio(math.pi / 2 - 2 * math.pi * giro_, -0.10, lungo, 0.028), d, d + 0.045, fianchi=False)


def torre_alta(sol):
    sol(True)
    box(IN, -H2, H2, Z1 - 0.1, Z2 - 0.3, DR, DT - 0.10)
    sol(False)
    w, zt = 1.49, 15.04
    q = [(1.49, Z1), (1.49, zt - 0.14), (1.43, zt - 0.11), (1.38, zt - 0.06), (1.35, zt), (0.0, zt)]
    muro_forato(PI, -H2, H2, Z1 - 0.05, Z2 - 0.3, specchia(q), DT - 0.10, DT - 0.022)
    box(GT, -w - 0.05, w + 0.05, Z1 - 0.02, zt + 0.05, DT - 0.12, DT - 0.05)
    box(PI, -H2, H2, zt + 0.03, Z2 - 0.3, DT - 0.10, DT)
    for s in (-1, 1):
        n, h = 9, (zt - Z1 - 0.02) / 9
        for k in range(n):                                 # cantonale a conci
            box(PI, *X(s, w + 0.015, H2), Z1 + 0.02 + k * h, Z1 + 0.02 + (k + 1) * h - 0.028, DT - 0.10, DT)
        box(MO, *X(s, 1.29, 1.45), Z1, 13.24, DT - 0.10, DT - 0.005)
        box(MO, *X(s, 1.33, 1.41), Z1 + 0.14, 13.12, DT - 0.10, DT + 0.005)
        box(MO, *X(s, 1.255, 1.475), 13.24, 13.36, DT - 0.10, DT + 0.03)
    # ghiera sopra l'orologio, col bordo a festoncini
    arco(MO, 0.0, 13.36, 1.475, 1.475, 0.055, DT - 0.10, DT + 0.045, n=28)
    arco(MO, 0.0, 13.36, 1.43, 1.43, 0.06, DT - 0.10, DT + 0.015, n=28)
    n = 21
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        x, z, r = 1.375 * math.cos(a), 13.36 + 1.375 * math.sin(a), 0.094
        nastro(MO, [(x + r * math.cos(a + math.pi / 2 + math.pi * j / 6), z + r * math.sin(a + math.pi / 2 + math.pi * j / 6)) for j in range(7)], 0.032, DT - 0.08, DT + 0.03)
    orologio()
    corsa(MO, giro(H2), [(0.0, 15.46), (0.04, 15.50), (0.05, 15.56), (0.11, 15.63), (0.13, 15.66), (0.13, 15.70)], -0.4)
    corsa(SC, giro(H2), [(0.125, 15.695), (0.16, 15.74), (0.17, 15.80), (0.0, Z2)], -0.4)
    box(TT, -H2 + 0.05, H2 - 0.05, Z2 - 0.35, Z2 - 0.01, DR + 0.05, DT - 0.05)


def ringhiera():
    """balaustrata sui quattro lati, col pilastrino pieno agli angoli."""
    p, x1, a, b = 0.40, H2 - 0.02, DR + 0.02, DT - 0.02
    for s in (-1, 1):
        for d0, d1 in ((b - p, b), (a, a + p)):
            box(PI, *X(s, x1 - p, x1), Z2 - 0.05, Z3 - 0.13, d0, d1)
    giro_ = lambda e, z0, z1, m: ([box(m, -x1 - e, x1 + e, z0, z1, d - 0.12 - e, d + 0.12 + e) for d in (a + 0.12, b - 0.12)],
                                  [box(m, *X(s, x1 - 0.24 - e, x1 + e), z0 + 0.002, z1 - 0.002, a, b) for s in (-1, 1)])
    giro_(0.0, Z2 - 0.03, Z2 + 0.08, PI)
    giro_(0.03, Z3 - 0.13, Z3 - 0.05, MO)
    giro_(0.05, Z3 - 0.05, Z3, SC)
    prof = [(0.0, 0.070), (0.05, 0.070), (0.09, 0.042), (0.19, 0.082), (0.30, 0.040), (0.42, 0.066), (0.50, 0.046), (0.57, 0.070)]
    k = (Z3 - 0.13 - Z2 - 0.08) / 0.57
    posti = [(-1.375 + 0.25 * i, d) for i in range(12) for d in (a + 0.12, b - 0.12)] + [(s * (x1 - 0.12), a + p + 0.14 + 0.24 * i) for i in range(3) for s in (-1, 1)]
    for x, d in posti:
        lathe(BL, x, d, Z2 + 0.08, [(z * k, r) for z, r in prof], seg=7)
    for x in [-1.375 + 0.25 * i for i in range(12)]:
        lontana(BL, rett(x - 0.05, x + 0.05, Z2 + 0.08, Z3 - 0.13), b - 0.14, b - 0.10, fianchi=False)


def castello_campana():
    """gabbia di ferro battuto sul lastrico, con due campane, la corona e la banderuola."""
    c, h, e, r = (DR + DT) / 2, 0.55, 0.27, 0.024
    for s in (-1, 1):
        for q in (-1, 1):
            tube(FE, (s * h, Z2 - 0.05, c + q * e), (s * h, 18.62, c + q * e), r, seg=6)
            for v in (-1, 1):                              # riccioli ai piedi dei montanti
                pts = [(0.02, 16.72), (0.05, 17.02), (0.12, 17.26), (0.23, 17.33), (0.30, 17.24), (0.26, 17.13), (0.18, 17.15)]
                pts = curva(pts, 3)
                for (xa, za), (xb, zb) in zip(pts, pts[1:]):
                    tube(FE, (s * h + v * xa, za, c + q * e), (s * h + v * xb, zb, c + q * e), 0.013, seg=4)
    for z in (17.62, 18.40):
        for q in (-1, 1):
            tube(FE, (-h - 0.05, z, c + q * e), (h + 0.05, z, c + q * e), 0.017, seg=5)
            tube(FE, (q * h, z, c - e), (q * h, z, c + e), 0.017, seg=5)
    tube(FE, (0, 18.40, c - e), (0, 18.40, c + e), 0.03, seg=5)
    tube(FE, (0, 17.52, c - e), (0, 17.52, c + e), 0.03, seg=5)
    # corona: due correnti con gli anelli in mezzo, sui quattro lati
    for q in (-1, 1):
        for z in (18.60, 18.76):
            tube(FE, (-0.72, z, c + q * (e + 0.14)), (0.72, z, c + q * (e + 0.14)), 0.018, seg=5)
            tube(FE, (q * 0.72, z, c - e - 0.14), (q * 0.72, z, c + e + 0.14), 0.018, seg=5)
        for k in range(8):
            arco(FE, -0.63 + 0.18 * k, 18.68, 0.075, 0.075, 0.018, c + q * (e + 0.14) - 0.012, c + q * (e + 0.14) + 0.012, n=10, t1=2 * math.pi)
        lontana(FE, rett(-0.72, 0.72, 18.60, 18.76), c + q * (e + 0.12), c + q * (e + 0.16))
    # archi e cuore in cima, incrociati
    for giro_ in (0, 1):
        pt = (lambda x, z: (x, z, c)) if giro_ == 0 else (lambda x, z: (0.0, z, c + x))
        k = 1.0 if giro_ == 0 else 0.72
        for s in (-1, 1):
            for filo in (curva([(0.62, 18.78), (0.60, 18.90), (0.50, 18.94), (0.44, 18.86), (0.50, 18.80)], 3), curva([(0.48, 18.78), (0.40, 18.98), (0.22, 19.12), (0.04, 19.02), (0.0, 18.80)], 4),
                         curva([(0.0, 18.96), (0.10, 19.10), (0.16, 19.25), (0.09, 19.33), (0.0, 19.22)], 4)):
                for (xa, za), (xb, zb) in zip(filo, filo[1:]):
                    tube(FE, pt(s * k * xa, za), pt(s * k * xb, zb), 0.014, seg=4)
    tube(FE, (0, 18.76, c), (0, 20.15, c), 0.016, seg=5)
    nastro(FE, [(0.0, 19.92), (-0.10, 20.02), (-0.20, 19.98), (-0.30, 20.08)], [0.05, 0.12, 0.08, 0.02], c - 0.008, c + 0.008)
    nastro(FE, [(0.0, 19.92), (0.12, 19.93), (0.20, 19.90)], [0.03, 0.04, 0.10], c - 0.008, c + 0.008)
    campana = lambda z, k: lathe(BZ, 0.0, c, z, [(a * k, b * k) for a, b in ((0.0, 0.29), (0.03, 0.30), (0.10, 0.255), (0.22, 0.195), (0.40, 0.165), (0.50, 0.145), (0.56, 0.08), (0.57, 0.0))], seg=16)
    campana(17.70, 0.95)
    campana(16.62, 1.25)
    for z0, z1 in ((18.22, 18.40), (17.30, 17.52)):
        box(FE, -0.05, 0.05, z0, z1, c - 0.05, c + 0.05)
    tube(FE, (0.27, 17.86, c + 0.05), (0.60, 17.78, c + 0.05), 0.012, seg=4)      # martello delle ore
    ball(FE, 0.27, 17.87, c + 0.05, 0.05, 6)
    for x in (-1, 1):
        lontana(FE, rett(x * h - 0.025, x * h + 0.025, Z2, 18.62), c - 0.03, c + 0.03)
    lontano_tornito(BZ, 0.0, c, [(16.62, 0.36), (17.0, 0.20), (17.3, 0.05)], 6)
    lontano_tornito(BZ, 0.0, c, [(17.70, 0.28), (17.95, 0.17), (18.24, 0.05)], 6)


def retro():
    """verso la piazzetta: nessuna foto. Stesse specchiature di pietra e intonaco, senza orologio (le fonti dicono che guarda solo fuori)."""
    prima = dietro(DR)
    for h, z0, z1, s in ((H1, 6.92, 10.52, 0.36), (H2, 11.60, 15.04, 0.30)):
        q = ottagono(-1.55, 1.55, z0, z1, s)
        prisma(GT, q, -0.05, 0.012)
        listello(PI, q, 0.12, -0.05, 0.035)
    kit.frame[:] = prima


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    muro(sol)
    for s in (-1, 1):
        avancorpo(s, sol)
    lapide()
    torre_bassa(sol)
    torre_alta(sol)
    ringhiera()
    castello_campana()
    retro()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.42
    ob["lod1_fermi"] = ",".join((PI, GB, GT, IN, NI, QU, TT, SC, SB, MA))
    ob["lod1_via"] = ",".join((ST, BL, FE, BZ, MI, NU))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("aradeo_psn_", 1789, {
        PI: rumore(0.055, 0.008), MO: rumore(0.05), SC: rumore(0.16, 0.03), SB: rumore(0.10, 0.02), GB: rumore(0.045, 0.0), GT: rumore(0.04, 0.0), IN: rumore(0.045, 0.0), NI: rumore(0.10, 0.0), ST: rumore(0.10, 0.006),
        BL: rumore(0.08, 0.0), QU: rumore(0.03, 0.0), NU: rumore(0.04, 0.0), MA: rumore(0.07, 0.0), MI: rumore(0.07, 0.0), FE: rumore(0.05, 0.0), BZ: rumore(0.10, 0.0), TT: rumore(0.16, 0.02)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
