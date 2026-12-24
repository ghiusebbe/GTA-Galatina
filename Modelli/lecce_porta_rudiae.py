"""
Porta Rudiae a Lecce (1703): l'arco in cima a Via Libertini che guarda verso l'antica Rudiae. Sant'Oronzo in vetta, Santa Irene e San Domenico ai lati,
quattro colonne coi busti dei fondatori leggendari della città, e dietro, verso il centro, il fronte liscio a bugne col parapetto a gradoni.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_porta_rudiae.blend --python Modelli/lecce_porta_rudiae.py [-- bozza]
    blender -b Modelli/lecce_porta_rudiae.blend --python Tools/blender_landmark.py -- esporta

Misure: rilievo pubblicato (prospetto, sezione e pianta in scala), il lato interno da una foto riportata sulla pianta (Tools/sorgenti/lecce_porta_rudiae).
Unità: metri; x dall'asse dell'arco (a destra di chi guarda da Via Adua), z dalla strada, d sporgenza dal filo dell'arco verso chi guarda.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import lettere  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import gobba, riquadro, solo_urto, tronco  # noqa: E402
from galatone_crocifisso import dentelli, prisma  # noqa: E402
from kit import ball, box, lathe  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, anello, chiocciola, corsa, curva, leggera, nastro, posa, sagoma, scolpisci, solido, viso  # noqa: E402

ID = "lecce_porta_rudiae"
P_ = "lpru_"
PI, MO, ST, CA, SC, IN, IM, IS, TP, TI, LE, LG, VT = (P_ + n for n in ("pietra", "modanature", "statue", "carparo", "scura", "interno", "cornici_interne", "bugne", "tamponature", "intonaco", "lettere", "legno", "vetro"))
kit.COLORS.update({
    PI: (0.785, 0.70, 0.55), MO: (0.795, 0.72, 0.585), ST: (0.625, 0.575, 0.475), CA: (0.66, 0.54, 0.385), SC: (0.47, 0.43, 0.35), IN: (0.76, 0.66, 0.495), IM: (0.77, 0.68, 0.52), IS: (0.665, 0.55, 0.385),
    TP: (0.75, 0.655, 0.495), TI: (0.77, 0.675, 0.51), LE: (0.42, 0.375, 0.29), LG: (0.27, 0.165, 0.10), VT: (0.33, 0.38, 0.41)})
kit.TILE.update({PI: 4.0, MO: 3.0, ST: 1.5, CA: 3.0, SC: 2.0, IN: 4.0, IM: 3.0, IS: 3.0, TP: 3.0, TI: 4.0, LE: 1.0, LG: 1.0, VT: 1.0})
kit.FLAT_SHEETS += (LE,)
A, B_ = (-1.0, -3.0), (1.0, -3.0)                          # il punto del luogo sta sotto l'arco, 3 m dietro il filo

FONDO = -0.45
R, IMP = 2.12, 6.20                                        # luce e imposta dell'arco
COL = (3.05, 4.97)                                         # assi delle colonne
DC = 0.60
DG = 0.25                                                  # muro dietro le colonne
SP = -1.05                                                 # fin dove è spesso l'arco davanti
ZP, ZC, ZT = 2.15, 9.30, 11.20                             # cima dei piedistalli, dei capitelli, della cornice
XL, ZL = 8.30, 9.72                                        # muri di fianco
# fronte verso il centro: due punti in pianta (destra e sinistra di chi guarda da fuori), è storto come nel vero
Q1, Q2 = (6.45, -7.45), (-7.90, -5.77)
CORR = ((-2.34, 2.24, SP, 8.50), (-3.98, 1.60, None, 8.85))        # corridoio: da x a x, d, colmo della volta


def spec(s, pl):
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def arco(xc, r, z0, zs, n=16, r2=None):
    return [(xc - r, z0), (xc + r, z0)] + [(xc + r * math.cos(t), zs + (r2 or r) * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]


def portico(x0, x1, z0, z1, r, n):
    """muro da z0 in su col vano a tutto sesto, aperto in basso."""
    return [(x0, z0)] + [(-r * math.cos(math.pi * k / n), z0 + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(x1, z0), (x1, z1), (x0, z1)]


def dentro():
    """piano di lavoro sul fronte interno: u = 0 sull'asse del corridoio, verso destra di chi guarda dal centro. Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    q = math.dist(Q1, Q2)
    a, b = (Q2[0] - Q1[0]) / q, (Q2[1] - Q1[1]) / q        # verso destra di chi guarda da dentro
    t = (-1.19 - Q1[0]) / (Q2[0] - Q1[0])
    x, d = -1.19, Q1[1] + (Q2[1] - Q1[1]) * t
    kit.frame[:] = [cx + ux * x + nx * d, cy + uy * x + ny * d, ux * a + nx * b, uy * a + ny * b, ux * b - nx * a, uy * b - ny * a]
    if (kit.frame[4] * nx + kit.frame[5] * ny) > 0:
        kit.frame[4:] = [-kit.frame[4], -kit.frame[5]]
    return prima


# ---- sculture --------------------------------------------------------------------------------------------------------------
def vescovo(nome, gomiti, mani, extra=(), tris=1900, barba=0.17):
    """vescovo in piviale con la mitra: 1,72 fino alla fronte, 2,00 con la mitra."""
    testa = viso(0.02, 1.545, 0.050, 0.122, barba, 0)
    mitra = [("t", (0.02, 1.60, 0.02), (0.02, 1.70, 0.015), 0.118, 0.142), ("t", (0.02, 1.69, 0.015), (0.02, 1.84, 0.01), 0.142, 0.098), ("t", (0.02, 1.83, 0.01), (0.02, 1.99, 0.0), 0.098, 0.022)]
    piviale = [("u", (0.02, 1.30, 0.0), (0.265, 0.115, 0.165)), ("c", (-0.13, 1.33, 0.10), (0.0, 1.17, 0.18), 0.034, 0.034), ("c", (0.17, 1.33, 0.10), (0.02, 1.17, 0.18), 0.034, 0.034), ("u", (0.01, 1.16, 0.19), (0.05, 0.04, 0.03))]
    piviale += [("c", (0.30, 1.05, 0.02), (0.345, 0.40, 0.03), 0.075, 0.062), ("c", (0.27, 1.02, -0.08), (0.27, 0.10, -0.08), 0.09, 0.08), ("c", (-0.24, 1.02, -0.08), (-0.26, 0.10, -0.08), 0.09, 0.08), ("c", (0.0, 1.15, -0.12), (0.0, 0.08, -0.13), 0.12, 0.13)]
    return scolpisci(nome, _ritto(gomiti, mani, testa, mitra + piviale + list(extra)), 0.0125, tris, 1)


def sculture():
    D = {"capitello": None}
    B = scultura.bestiario()
    assert "capitello_figure" in B
    D["capitello"] = leggera("capitello_figure", 620)
    D["oronzo"] = vescovo("rudiae_oronzo", ((-0.33, 1.12, 0.06), (0.33, 1.02, 0.06)), ((-0.385, 1.39, 0.12), (0.15, 1.13, 0.215)),
                          [("u", (-0.385, 1.43, 0.12), (0.045, 0.055, 0.035)), ("c", (-0.40, 1.46, 0.12), (-0.405, 1.575, 0.115), 0.020, 0.016), ("c", (-0.365, 1.46, 0.12), (-0.35, 1.56, 0.12), 0.018, 0.015), ("c", (-0.33, 1.14, 0.05), (-0.31, 0.92, 0.02), 0.10, 0.07)])
    # Sant'Irene: capelli raccolti, mano sul petto, la palma alta contro la spalla
    q = _ritto((( -0.29, 1.02, 0.05), (0.30, 1.00, 0.04)), ((-0.03, 1.16, 0.215), (0.27, 0.92, 0.18)), viso(0.0, 1.535, 0.05, 0.118),
               [("c", (0.27, 0.90, 0.18), (0.36, 1.18, 0.10), 0.024, 0.030), ("u", (0.37, 1.24, 0.09), (0.075, 0.24, 0.035), 0.16), ("c", (0.42, 1.38, 0.08), (0.45, 1.50, 0.06), 0.035, 0.015), ("u", (0.0, 1.64, -0.04), (0.10, 0.07, 0.10)),
                ("c", (0.24, 0.90, 0.02), (0.29, 0.35, 0.03), 0.055, 0.045), ("u", (-0.02, 1.10, 0.17), (0.13, 0.055, 0.08))])
    D["irene"] = scolpisci("rudiae_irene", q, 0.0125, 1450, 1)
    # San Domenico: chierica, cappa aperta sullo scapolare, il giglio
    ch = [("c", (0.108 * math.cos(t), 1.60, 0.03 + 0.10 * math.sin(t)), (0.108 * math.cos(t + 0.64), 1.60, 0.03 + 0.10 * math.sin(t + 0.64)), 0.030, 0.030) for t in (math.pi * 2 * k / 10 for k in range(10))]
    q = _ritto(((-0.30, 1.03, 0.05), (0.31, 1.03, 0.04)), ((-0.10, 1.13, 0.20), (0.29, 1.12, 0.17)), viso(0.0, 1.54, 0.05, 0.118, 0.03, 0), ch + [
        ("u", (0.0, 1.35, 0.0), (0.17, 0.07, 0.13)), ("c", (-0.27, 1.10, -0.02), (-0.30, 0.12, 0.0), 0.085, 0.075), ("c", (0.27, 1.10, -0.02), (0.30, 0.12, 0.0), 0.085, 0.075), ("c", (0.0, 1.2, -0.10), (0.0, 0.08, -0.12), 0.13, 0.13),
        ("c", (0.29, 1.10, 0.17), (0.335, 1.50, 0.12), 0.018, 0.018)] + [("u", (0.335 + a, 1.52 + b, 0.12), (0.040, 0.055, 0.035)) for a, b in ((0, 0.06), (-0.055, 0.0), (0.05, 0.01), (0.01, -0.08))], manto=0)
    D["domenico"] = scolpisci("rudiae_domenico", q, 0.0125, 1450, 1)
    # busti dei fondatori: due donne (di fuori) e due uomini (di dentro), alti 0,74 dalla mensola
    for nome, l, capelli in (("donna", 1, 1), ("uomo", 0, 0)):
        t = viso(0.0, 0.56, 0.06, 0.125, 0.0 if l else 0.05, capelli)
        q = t + [("u", (0, 0.20, 0.0), (0.20, 0.20, 0.13)), ("c", (0, 0.32, 0.0), (0, 0.46, 0.03), 0.075, 0.065), ("c", (-0.17, 0.28, 0), (0.17, 0.28, 0), 0.085, 0.085), ("t", (0, -0.02, 0.0), (0, 0.10, 0.0), 0.15, 0.17)]
        if l:
            q += [("c", (-0.10, 0.60, 0.0), (-0.19, 0.36, 0.04), 0.050, 0.030), ("c", (0.10, 0.60, 0.0), (0.15, 0.40, 0.05), 0.050, 0.030), ("c", (-0.18, 0.30, 0.08), (0.12, 0.10, 0.13), 0.034, 0.030), ("c", (-0.20, 0.22, 0.06), (0.04, 0.04, 0.13), 0.034, 0.030),
                  ("c", (0.18, 0.30, 0.08), (0.02, 0.12, 0.14), 0.034, 0.030), ("u", (0.0, 0.70, -0.02), (0.10, 0.06, 0.10))]
        else:
            q += [("u", (0.0, 0.665, 0.03), (0.125, 0.075, 0.125)), ("c", (-0.12, 0.62, 0.08), (0.12, 0.62, 0.08), 0.032, 0.032), ("c", (-0.24, 0.26, 0.0), (-0.25, 0.12, 0.02), 0.08, 0.06), ("c", (0.24, 0.26, 0.0), (0.25, 0.12, 0.02), 0.08, 0.06), ("u", (0, 0.24, 0.10), (0.13, 0.12, 0.06))]
        D[nome] = scolpisci("rudiae_busto_" + nome, q, 0.013, 420, 1)
    # trofeo d'armi del pennacchio di destra: x dall'asse, z vero, da appoggiare al muro
    c = lambda x0, z0, x1, z1, r, r1=None, d=0.03: ("c", (x0, z0, d), (x1, z1, d), r, r1 or r)
    u = lambda x, z, a, b, e=0.06, i=0.0: ("u", (x, z, 0.02), (a, b, e), i)
    q = [u(2.27, 8.50, 0.27, 0.34, 0.11), c(2.27, 8.18, 2.27, 8.95, 0.035, 0.03, 0.10), u(2.06, 8.62, 0.10, 0.13, 0.09), u(2.47, 8.62, 0.10, 0.13, 0.09)]                                         # corazza
    q += [c(2.27 + 0.20 * math.cos(t), 8.30 + 0.12 * math.sin(t), 2.27 + 0.38 * math.cos(t), 8.33 + 0.27 * math.sin(t), 0.030, 0.045, 0.04) for t in (math.pi * (1 + (k + 0.5) / 8) for k in range(8))]     # falde
    q += [u(2.48, 7.80, 0.15, 0.16, 0.05), u(2.48, 7.80, 0.075, 0.08, 0.10), c(2.36, 7.98, 2.60, 8.10, 0.022), c(2.45, 7.62, 2.57, 7.44, 0.045), c(2.52, 7.66, 2.63, 7.50, 0.045), c(2.52, 7.40, 2.62, 7.24, 0.040, 0.020)]      # tamburo e nastri
    q += [c(2.20, 9.13, 2.20, 8.92, 0.05, 0.03), c(2.09, 9.16, 2.31, 9.16, 0.035), u(2.58, 9.03, 0.075, 0.075), u(2.49, 8.90, 0.06, 0.06), u(2.60, 8.76, 0.06, 0.06)]
    q += [u(1.74, 9.05, 0.15, 0.11, 0.09), c(1.56, 8.98, 1.93, 8.98, 0.030), u(1.70, 8.88, 0.07, 0.07), c(1.80, 8.85, 2.00, 8.78, 0.055, 0.03), c(1.93, 8.92, 1.86, 8.66, 0.045, 0.03), c(1.83, 8.70, 1.96, 8.60, 0.035)]        # elmo e guanto
    q += [u(1.56, 8.72, 0.11, 0.09, 0.08), c(1.45, 8.78, 1.62, 8.60, 0.045), c(2.05, 8.52, 1.80, 8.22, 0.030), c(1.95, 8.55, 1.76, 8.32, 0.026)]
    q += [u(1.15, 8.97, 0.135, 0.17, 0.07), u(1.15, 8.84, 0.085, 0.09, 0.08), ("c", (1.15, 9.0, 0.09), (1.15, 8.91, 0.11), 0.018, 0.026), ("c", (1.08, 9.02, 0.085), (1.22, 9.02, 0.085), 0.018, 0.018), c(0.98, 9.10, 1.33, 9.10, 0.035), c(1.30, 9.08, 1.36, 8.80, 0.045, 0.03),
          c(1.00, 9.08, 0.93, 8.88, 0.035, 0.02), u(1.15, 9.19, 0.10, 0.035)]                                                                                                              # mascherone
    q += [c(0.42, 9.10, 0.85, 8.94, 0.022), c(0.42, 8.97, 0.86, 9.10, 0.022), u(0.63, 9.03, 0.085, 0.045), u(0.84, 8.93, 0.055, 0.045), u(0.62, 9.13, 0.10, 0.030)]
    D["trofeo"] = scolpisci("rudiae_trofeo", q, 0.016, 1050, 0)
    # cartiglio con la data
    q = [("u", (0, 0, 0.0), (0.78, 0.38, 0.07))]
    n = 26
    ov = lambda t: (0.76 * math.cos(t) * (1 + 0.05 * math.cos(2 * t)), 0.34 * math.sin(t) * (1.0 - 0.16 * max(0.0, math.sin(t)) ** 40))
    q += [("c", (*ov(2 * math.pi * k / n), 0.045), (*ov(2 * math.pi * (k + 1) / n), 0.045), 0.040, 0.040) for k in range(n)]
    for s in (-1, 1):
        w = [("c", (s * x0, z0, 0.04), (s * x1, z1, 0.04), r0, r1) for x0, z0, x1, z1, r0, r1 in (
            (0.92, 0.42, 0.86, 0.26, 0.045, 0.075), (0.86, 0.26, 0.60, 0.38, 0.075, 0.055), (0.60, 0.38, 0.36, 0.56, 0.055, 0.075), (0.36, 0.56, 0.14, 0.44, 0.075, 0.055), (0.14, 0.44, 0.02, 0.50, 0.050, 0.040),
            (0.86, 0.26, 0.97, 0.02, 0.07, 0.085), (0.97, 0.02, 0.86, -0.20, 0.085, 0.07), (0.86, -0.20, 0.72, -0.46, 0.07, 0.085), (0.72, -0.46, 0.45, -0.60, 0.085, 0.060), (0.45, -0.60, 0.20, -0.50, 0.060, 0.045), (0.20, -0.50, 0.14, -0.38, 0.045, 0.045),
            (0.86, -0.36, 1.05, -0.52, 0.06, 0.085), (1.05, -0.52, 1.26, -0.50, 0.085, 0.080), (1.26, -0.50, 1.36, -0.32, 0.080, 0.065), (1.36, -0.32, 1.27, -0.16, 0.065, 0.055), (1.27, -0.16, 1.15, -0.23, 0.055, 0.050))]
        q += w
    D["cartiglio"] = scolpisci("rudiae_cartiglio", q, 0.0165, 950, 0)
    # chiave dell'arco: mensola baccellata con l'acanto
    q = [("m", *_mensola(0.0))] + [("c", (x, 0.90, 0.30 - 0.0 * abs(x)), (x * 0.72, 0.06, 0.12), 0.055, 0.045) for x in (-0.24, -0.12, 0.0, 0.12, 0.24)]
    q += [("u", (0.0, 0.42, 0.26), (0.10, 0.15, 0.05)), ("u", (0.0, 0.28, 0.24), (0.06, 0.09, 0.06))] + [("u", (x, 0.02, 0.10), (0.05, 0.07, 0.09)) for x in (-0.16, -0.055, 0.055, 0.16)]
    D["chiave"] = scolpisci("rudiae_chiave", q, 0.015, 420, 0)
    # manici e foglie del grande vaso (il corpo a spicchi è in baccellato)
    q = [("u", (0.12 * math.cos(t), 1.10, 0.12 * math.sin(t)), (0.12, 0.09, 0.12)) for t in (math.pi * k / 2 for k in range(4))] + [("t", (0, 0.92, 0), (0, 1.06, 0), 0.20, 0.30)]
    q += [("u", (0.36 * math.cos(t), 1.05, 0.36 * math.sin(t)), (0.13, 0.05, 0.13)) for t in (math.pi * k / 4 for k in range(8))] + [("t", (0, 0.22, 0), (0, 0.42, 0), 0.24, 0.22)]
    for s in (-1, 1):
        q += [("c", (s * 0.22, 0.36, 0), (s * 0.52, 0.36, 0), 0.09, 0.085), ("u", (s * 0.55, 0.40, 0), (0.09, 0.09, 0.10)), ("c", (s * 0.52, 0.46, 0), (s * 0.52, 0.80, 0), 0.055, 0.06), ("c", (s * 0.52, 0.80, 0), (s * 0.60, 1.00, 0), 0.06, 0.08), ("u", (s * 0.69, 0.98, 0), (0.12, 0.12, 0.10)), ("c", (s * 0.77, 0.94, 0), (s * 0.80, 0.74, 0), 0.055, 0.02),
              ("c", (s * 0.36, 1.05, 0), (s * 0.62, 1.05, 0), 0.05, 0.06), ("u", (0, 0.36, s * 0.24), (0.14, 0.08, 0.08))]
    D["manici"] = scolpisci("rudiae_manici", q, 0.022, 620, 0)
    # pigna di foglie del vasetto
    q = [("u", (0.12 * math.cos(t), 0.08, 0.12 * math.sin(t)), (0.085, 0.07, 0.085)) for t in (math.pi * k / 3 for k in range(6))] + [("u", (0.075 * math.cos(t), 0.22, 0.075 * math.sin(t)), (0.06, 0.06, 0.06)) for t in (math.pi * k / 2 for k in range(4))]
    q += [("t", (0, 0.0, 0), (0, 0.26, 0), 0.10, 0.06), ("c", (0, 0.20, 0), (0, 0.37, 0), 0.07, 0.045)]
    D["pigna"] = scolpisci("rudiae_pigna", q, 0.016, 240, 0)
    return D


def baccellato(mat, x, d, z, profilo, spicchi, per=4):
    """vaso tornito a spicchi gonfi: profilo = [(altezza, raggio, quanto è profonda la gola fra due spicchi)]."""
    seg = spicchi * per
    v = [kit.P(x + r * (1 - g * (1 - math.sin(math.pi * ((i % per) / per)) ** 0.7)) * math.cos(2 * math.pi * i / seg), z + h, d + r * (1 - g * (1 - math.sin(math.pi * ((i % per) / per)) ** 0.7)) * math.sin(2 * math.pi * i / seg))
         for h, r, g in profilo for i in range(seg)]
    n = len(profilo)
    kit.add(mat, v, [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))] + [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(n - 1) for i in range(seg)])


def _mensola(x):
    """corpo della chiave: cuneo rovesciato che sporge di più in alto."""
    v = [(a, z, e) for z, w, f in ((0.0, 0.20, 0.10), (0.92, 0.31, 0.34)) for a, e in ((-w, -0.05), (w, -0.05), (w, f), (-w, f))]
    return v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]


# ---- fronte verso Via Adua ---------------------------------------------------------------------------------------------------
def pianta(o=0.0):
    """linea della trabeazione, metà destra: sporge sopra ogni colonna."""
    a, b, c, e = COL[0] - 0.33 - o, COL[0] + 0.33 + o, COL[1] - 0.33 - o, COL[1] + 0.33 + o
    return [(0.0, 0.15), (a, 0.15), (a, 0.93), (b, 0.93), (b, DG), (c, DG), (c, 0.93), (e, 0.93), (e, DG), (5.72, DG), (5.72, SP)]


def intera(o=0.0):
    m = pianta(o)
    return spec(-1, m)[:-1] + m[1:]


def fronte(D, sol):
    sol(True)
    # muro dell'arco: conci lisci di pietra in alto, carparo nei piedritti
    n = 20
    solido(PI, portico(-2.70, 2.70, IMP, ZC + 0.05, R, n), [], SP, 0.0)
    for s in (-1, 1):
        a, b = sorted((s * R, s * 2.70))
        box(CA, a, b, FONDO, IMP + 0.005, SP, 0.0)
        a, b = sorted((s * 2.65, s * 6.05))
        box(PI, a, b, ZP, ZC + 0.05, SP, -0.05)
        box(PI, *sorted((s * 2.65, s * 5.72)), ZP - 0.1, ZC + 0.05, -0.2, DG)
        box(PI, *sorted((s * 5.60, s * 6.05)), FONDO, ZC + 0.02, SP, 0.02)
        # muri di fianco con la porticina murata
        x0, x1 = (6.22, 7.88) if s > 0 else (-7.88, -6.20)
        a, b = sorted((s * 6.05, s * XL))
        solido(TP, rett(a, b, 0.02, 5.90), [(rett(x0, x1, 0.06, 3.12), -0.50)], SP, -0.33)
        box(TP, a, b, FONDO, 0.02, SP, -0.33)
        box(PI, a, b, 5.90, ZL - 0.2, SP, -0.33)
        for k in range(6):                                 # piattabanda di conci a ventaglio
            q = lambda t, z: (x0 + (x1 - x0) * t + (t - 0.5) * (0.5 if z > 3.2 else 0.0), z)
            prisma(TP, [q(k / 6 + 0.006, 3.12), q((k + 1) / 6 - 0.006, 3.12), q((k + 1) / 6 - 0.006, 3.62), q(k / 6 + 0.006, 3.62)], -0.36, -0.318)
    sol(False)
    for s in (-1, 1):
        a, b = sorted((s * 6.02, s * (XL + 0.02)))
        corsa(SC, spec(s, [(6.02, -0.33), (XL, -0.33), (XL, SP)]), [(0.0, ZL - 0.42), (0.03, ZL - 0.40), (0.03, ZL - 0.28), (0.12, ZL - 0.18), (0.12, ZL - 0.10), (0.15, ZL - 0.06), (0.15, ZL)], -0.5)
        # imposta dell'arco, che gira dentro il vano
        corsa(MO, spec(s, [(R, SP), (R, 0.0), (2.66, 0.0)]),
              [(0.0, 5.78), (0.02, 5.80), (0.02, 5.90), (0.035, 5.92), (0.05, 6.00), (0.11, 6.10), (0.13, 6.13), (0.13, 6.19), (0.0, 6.20)], -0.3)
        # paracarro
        lathe(CA, s * (R - 0.02), -0.20, FONDO, [(0.0, 0.30), (0.62, 0.27), (0.80, 0.19), (0.88, 0.07)], seg=10)
        # piedistallo doppio: due dadi, lo specchio in mezzo, il risvolto verso il muro
        pl = spec(s, [(2.56, -0.05), (2.56, 1.10), (3.50, 1.10), (3.50, 1.00), (4.47, 1.00), (4.47, 1.10), (5.42, 1.10), (5.42, 0.45), (5.86, 0.45), (5.86, -0.05)])
        sol(True)
        for a, b, d in ((2.56, 3.50, 1.10), (3.48, 4.49, 1.00), (4.47, 5.42, 1.10), (5.40, 5.86, 0.45)):
            box(PI, *sorted((s * a, s * b)), FONDO, ZP - 0.02, -0.1, d)
        sol(False)
        corsa(MO, pl, [(0.17, FONDO), (0.17, 0.05), (0.15, 0.12), (0.10, 0.18), (0.05, 0.22), (0.05, 0.26), (0.0, 0.28)], -0.1)
        corsa(MO, pl, [(0.0, 1.73), (0.025, 1.75), (0.025, 1.80), (0.06, 1.84), (0.06, 1.90), (0.085, 1.95), (0.12, 1.99), (0.17, 2.02), (0.17, ZP)], -0.3)
        lontana(PI, [(s * a, z) for a, z in ((2.45, FONDO), (5.90, FONDO), (5.90, ZP), (2.45, ZP))][::s], 0.0, 1.12)
        # zoccolo delle basi, che corre anche sul muro
        q = spec(s, [(2.66, 0.0), (2.66, DG), (5.72, DG), (5.72, -0.02)])
        corsa(MO, q, [(0.14, ZP), (0.14, 2.31), (0.10, 2.33), (0.10, 2.42), (0.05, 2.48), (0.06, 2.55), (0.03, 2.60)], -0.1)
        for x in COL:
            x *= s
            box(MO, x - 0.51, x + 0.51, ZP - 0.01, 2.30, DC - 0.51, DC + 0.51)
            lathe(MO, x, DC, 2.30, [(0.0, 0.47), (0.05, 0.50), (0.10, 0.47), (0.13, 0.42), (0.18, 0.40), (0.21, 0.43), (0.25, 0.43), (0.28, 0.375), (0.31, 0.36)], seg=16)
            zm = 5.35 if abs(x) < 4 else 6.42              # a mezza altezza i rocchi sono di pietra più bruna
            lathe(MO, x, DC, 2.60, [(0.0, 0.36), (1.46, 0.36)], seg=16)
            lathe(TP, x, DC, 4.06, [(0.0, 0.362), (zm - 4.06, 0.352)], seg=16)
            lathe(MO, x, DC, zm, [(0.0, 0.350), (8.40 - zm, 0.325)], seg=16)
            lathe(MO, x, DC, 8.38, [(0.0, 0.33), (0.03, 0.365), (0.07, 0.365), (0.10, 0.33)], seg=16)
            posa(MO, D["capitello"], x, 8.47, DC, 0.67)
            box(MO, x - 0.40, x + 0.40, 9.12, 9.20, DC - 0.40, DC + 0.36)
            corsa(MO, [(x - 0.40, 0.10), (x - 0.40, 0.98), (x + 0.40, 0.98), (x + 0.40, 0.10)], [(0.0, 9.17), (0.04, 9.21), (0.07, 9.24), (0.10, 9.25), (0.10, ZC)], -0.35)
            lontano_tornito(MO, x, DC, [(ZP, 0.55), (2.35, 0.50), (2.6, 0.38), (8.4, 0.33), (8.5, 0.36), (9.15, 0.56), (ZC, 0.56)], 6)
            sol(True)
            solo_urto(lambda: box(PI, x - 0.33, x + 0.33, ZP, ZC, DC - 0.33, DC + 0.33))
            sol(False)
        # specchio alto fra le due colonne, col fregetto
        x0, x1 = sorted((s * 3.50, s * 4.55))
        riquadro(MO, x0, x1, 2.70, 8.36, DG, 0.15, 0.055)
        xm = (x0 + x1) / 2
        ball(MO, xm, 8.24, DG + 0.06, 0.075, 7)
        for a in (-1, 1):
            tronco(MO, xm + a * 0.11, DG + 0.04, 8.16, 8.31, 0.045, 0.03, 0.06, 0.03)
        tronco(MO, xm, DG + 0.04, 8.02, 8.18, 0.025, 0.02, 0.05, 0.03)
        # pilastro d'angolo e occhiello di pietra in alto
        box(PI, *sorted((s * 5.40, s * 5.72)), 2.6, ZC, 0.0, DG + 0.05)
        corsa(MO, spec(s, [(5.42, DG + 0.05), (5.72, DG + 0.05), (5.72, -0.2)]), [(0.0, 9.10), (0.06, 9.17), (0.06, 9.24), (0.09, 9.26), (0.09, ZC)], -0.1)
        prisma(PI, [(s * a, z) for a, z in ((5.72, 8.64), (5.80, 8.68), (5.95, 8.80), (6.10, 8.80), (6.10, 8.88), (5.95, 8.90), (5.82, 9.02), (5.72, 9.05))][::s], 0.0, 0.12)
        posa(MO, D["trofeo"], 0.0, 0.0, 0.03, 1.0, s)
        for x in (2.30, 1.15):
            gobba(MO, [(s * (x + a), z) for a, z in ((-0.28, 8.75 - 0.4 * (x > 2)), (0.25, 8.75 - 0.5 * (x > 2)), (0.28, 9.1), (-0.25, 9.15))][::s], 0.0, 0.10)
    # ghiera dell'arco
    n = 24
    giro = lambda r: [(r * math.cos(t), IMP + r * math.sin(t)) for t in (math.pi - math.pi * k / n for k in range(n + 1))]
    sagoma(MO, giro(R), [(0.0, 0.03), (0.13, 0.03), (0.135, 0.05), (0.27, 0.05), (0.275, 0.075), (0.38, 0.075), (0.42, 0.12), (0.47, 0.14), (0.50, 0.14), (0.50, 0.0)], 0.0, -0.1)
    lontana(MO, giro(R + 0.5) + giro(R)[::-1], -0.1, 0.10)
    posa(MO, D["chiave"], 0.0, 8.28, 0.10)


def trabeazione(D, sol):
    pl = intera()
    corsa(MO, pl, [(0.0, ZC - 0.02), (0.0, 9.44), (0.02, 9.45), (0.02, 9.62), (0.05, 9.67), (0.08, 9.70), (0.10, 9.72), (0.10, 9.79), (0.0, 9.80)], -0.35)
    corsa(PI, pl, [(0.0, 9.78), (0.0, 10.56)], -0.35)
    corsa(MO, pl, [(0.0, 10.52), (0.03, 10.55), (0.05, 10.62), (0.05, 10.76), (0.17, 10.77), (0.20, 10.88), (0.34, 10.90), (0.36, 11.02), (0.42, 11.06), (0.50, 11.12), (0.55, 11.17), (0.55, ZT)], -0.35)
    m = [q for q in pl if q[1] > 0]
    for (xa, da), (xb, db) in zip(m, m[1:]):               # dentelli
        if abs(da - db) < 1e-6 and xb - xa > 0.3:
            est = 0.05 if da > 0.5 else -0.17
            dentelli(MO, xa - est, xb + est, 10.625, 10.755, da + 0.03, da + 0.13, 0.155)
    sol(True)
    box(PI, -5.72, 5.72, ZC, ZT - 0.03, SP, 0.14)
    for s in (-1, 1):
        box(PI, *sorted((s * 2.62, s * 5.72)), ZC, ZT - 0.03, 0.0, DG - 0.01)
        solo_urto(lambda: box(PI, *sorted((s * 2.6, s * 5.8)), ZC, ZT, 0.0, 1.2))
    sol(False)
    # copertina scura, dove la pioggia ha annerito la pietra
    corsa(SC, pl, [(0.50, ZT - 0.02), (0.52, ZT + 0.02), (0.30, ZT + 0.05)], -0.45)
    box(SC, -5.72, 5.72, ZT - 0.05, ZT + 0.03, SP, 0.2)
    lontana(MO, [(-5.9, 10.75), (5.9, 10.75), (6.2, ZT), (-6.2, ZT)], -0.4, 0.70)
    for s in (-1, 1):
        for x, chi in zip(COL, ("uomo", "donna")):
            lontana(MO, rett(s * x - 0.36, s * x + 0.36, ZC, 10.75), 0.1, 0.95)
            lontana(MO, [(s * x - 0.62, 10.75), (s * x + 0.62, 10.75), (s * x + 0.9, ZT), (s * x - 0.9, ZT)], 0.1, 1.45)
            # mensola con la targhetta, e il busto
            corsa(MO, [(s * x - 0.33, 0.93), (s * x - 0.33, 0.96), (s * x + 0.33, 0.96), (s * x + 0.33, 0.93)], [(-0.02, 9.52), (0.06, 9.56), (0.08, 9.62), (0.08, 9.72), (0.13, 9.76), (0.15, 9.79), (0.15, 9.83)], -0.1)
            posa(MO, D[chi], s * x, 9.84, 0.98, 1.0, s)
            lettere.riga(LE, "DAVNVS" if (s < 0 and chi == "uomo") else "REX", s * x - 0.2, s * x + 0.2, 9.635, 0.065, 1.045, 0.14)
    posa(MO, D["cartiglio"], 0.0, 9.84, 0.24)
    gobba(MO, [(-0.95, 9.45), (0.95, 9.45), (1.0, 10.1), (0.5, 10.4), (-0.5, 10.4), (-1.0, 10.1)], 0.15, 0.33)
    lettere.riga(LE, "CIƆIƆCCIII", -0.46, 0.46, 9.75, 0.17, 0.315, 0.13)


TESTO = ((0.115, 14.44, "D·O·M·"), (0.13, 14.24, "D·ORONTIO"), (0.105, 14.05, "CIVITATIS ET PROVINCIÆ PATRONO"), (0.105, 13.88, "VT QVI VRBI PATROCINABATVR ET PORTÆ"), (0.105, 13.71, "NOMEN DARET"), (0.105, 13.53, "NOVVM HVNC ARCVM ANTIQVAS RVDIAS RESPICIENTEM"),
         (0.14, 13.31, "PROSPER LVBELLVS P·L·"), (0.095, 13.14, "REPONENDVM CVRAVIT"), (0.105, 12.97, "CVMQ: VT, PRO ALIA PENE COLLAPSA, MOLES HÆC"), (0.105, 12.81, "AVGVSTIOR ASSVRGERET PROPRIO ÆRI NON PEPERCISSET:"), (0.115, 12.63, "CÆSAR BELLI PATER PAT: EIVSDEMQ: SOCER, ET HÆRES"),
         (0.105, 12.45, "ANNVENTE PRINCIPE, PVBLICOQ: SEN: P. Q: LYCIEN: CONSILIO"), (0.10, 12.29, "VOLVIT"), (0.10, 12.12, "(QVAMQVAM ILLE SECVS TESTAMENTO CAVISSET)"), (0.095, 11.96, "NE PARCERETVR ET NOMINI"))


def arcata(x, z, freccia, n=12):
    """arco ribassato da (-x, z) a (x, z), da sinistra a destra."""
    r = (x * x + freccia * freccia) / (2 * freccia)
    a = math.asin(x / r)
    return [(r * math.sin(-a + 2 * a * k / n), z + freccia - r + r * math.cos(-a + 2 * a * k / n)) for k in range(n + 1)]


def fastigio(D, sol):
    d1, d0 = -0.08, -0.92
    linea = [(-2.38, 14.62), (-1.75, 14.62)] + arcata(1.75, 14.62, 0.76)[1:-1] + [(1.75, 14.62), (2.38, 14.62)]
    sol(True)
    box(PI, -2.42, 2.42, ZT, 11.52, d0, 0.02)
    prisma(PI, [(-2.38, 11.50), (2.38, 11.50)] + [(x, z + 0.06) for x, z in linea[::-1]], d0, d1)
    sol(False)
    for s in (-1, 1):                                      # lesene ai bordi
        box(PI, *sorted((s * 2.38, s * 2.20)), 11.5, 14.62, d0, d1 + 0.10)
    # cornice mistilinea della lapide
    inn = [(-1.70, 11.87), (1.70, 11.87), (1.88, 12.18), (1.88, 13.88)] + arcata(1.36, 13.88, 0.77)[::-1] + [(-1.88, 13.88), (-1.88, 12.18)]
    est = [(-1.86, 11.55), (1.86, 11.55), (2.20, 12.14), (2.20, 14.20)] + arcata(1.54, 14.20, 0.78)[::-1] + [(-2.20, 14.20), (-2.20, 12.14)]
    anello(MO, inn, est, [(0, d1 - 0.02), (0, d1 + 0.02), (0.25, d1 + 0.05), (0.30, d1 + 0.08), (0.62, d1 + 0.08), (0.72, d1 + 0.12), (1.0, d1 + 0.13), (1.0, d1 - 0.02)])
    for h, z, t in TESTO:
        w = 1.80 if z < 13.9 else (1.30 if z < 14.2 else 0.95)
        lettere.riga(LE, t, -w, w, z, h, d1 + 0.006, 0.12, 0.86)
    # cornice ad arco: gira sui fianchi
    prof = [(0.0, 0.06), (0.05, 0.08), (0.09, 0.08), (0.11, 0.14), (0.17, 0.17), (0.19, 0.26), (0.24, 0.30), (0.24, 0.34), (0.29, 0.34)]
    l2 = [(-2.52, 14.62)] + linea[1:-1] + [(2.52, 14.62)]
    sagoma(MO, l2, prof, d1, d0 - d1 - 0.05)
    sagoma(SC, l2, [(0.28, 0.35), (0.32, 0.33)], d1, d0 - d1 - 0.06)
    cima = lambda x: 14.94 + (0.76 if abs(x) < 1.75 else 0.0) * max(0.0, 1 - (x / 1.95) ** 2)
    for s in (-1, 1):
        chiocciola(MO, s * 2.56, 14.93, 0.19, -0.62, 0.22, s, 1.2, 0.36)
        box(PI, *sorted((s * 1.77, s * 2.33)), 14.90, 15.27, -0.62, 0.10)
        riquadro(MO, *sorted((s * 1.83, s * 2.27)), 14.92, 15.24, 0.10, 0.05, 0.03)
        corsa(MO, spec(s, [(1.77, -0.62), (1.77, 0.10), (2.33, 0.10), (2.33, -0.62)]), [(0.0, 15.23), (0.06, 15.27), (0.06, 15.31), (0.0, 15.32)], -0.27)
        x = s * 2.05
        tronco(ST, x, -0.26, 15.31, 15.47, 0.225, 0.225, 0.205, 0.205)
        tronco(ST, x, -0.26, 15.46, 15.80, 0.19, 0.19, 0.105, 0.105)
        lathe(ST, x, -0.26, 15.78, [(0.0, 0.13), (0.05, 0.17), (0.11, 0.17), (0.16, 0.12)], seg=10)
        baccellato(ST, x, -0.26, 15.90, [(0.0, 0.16, 0.05), (0.07, 0.30, 0.14), (0.20, 0.385, 0.20), (0.31, 0.375, 0.20), (0.42, 0.28, 0.16), (0.49, 0.17, 0.05)], 8)
        posa(ST, D["pigna"], x, 16.39, -0.26, 1.15)
        lontano_tornito(ST, s * 2.05, -0.26, [(15.3, 0.2), (15.8, 0.13), (16.0, 0.33), (16.3, 0.33), (16.5, 0.16), (16.8, 0.05)], 6)
        # ricciolo grande sull'arco, fra il vasetto e la base del santo
        q = curva([(s * 0.72, 15.86), (s * 0.70, 15.94), (s * 0.95, 15.99), (s * 1.25, 15.86), (s * 1.50, 15.62), (s * 1.62, 15.40), (s * 1.50, 15.33)], 3)
        nastro(MO, q, [0.095] * len(q), -0.50, 0.12)
        prisma(PI, [(s * a, b) for a, b in ((0.80, 15.62), (1.52, 15.28), (1.56, 15.42), (1.42, 15.64), (1.20, 15.84), (0.95, 15.94), (0.80, 15.88))][::s], -0.45, 0.03)
        for x, z in ((1.0, 15.80), (1.16, 15.69), (1.34, 15.54)):
            ball(MO, s * x, z, 0.03, 0.055, 6)
        q = curva([(s * 0.42, 16.02), (s * 0.44, 15.80), (s * 0.56, 15.66), (s * 0.74, 15.64)], 3)
        nastro(MO, q, [0.05] * len(q), -0.50, 0.08)
        q = curva([(s * 1.62, 15.34), (s * 1.66, 15.12), (s * 1.78, 15.06)], 3)
        nastro(MO, q, [0.05] * len(q), -0.50, 0.08)
    prisma(PI, [(-0.52, 15.60), (0.52, 15.60), (0.44, 15.80), (0.42, 16.03), (-0.42, 16.03), (-0.44, 15.80)], -0.80, 0.06)
    riquadro(MO, -0.36, 0.36, 15.74, 15.99, 0.06, 0.05, 0.03)
    ball(MO, 0.0, 15.87, 0.07, 0.07, 7)
    corsa(MO, [(-0.42, -0.80), (-0.42, 0.06), (0.42, 0.06), (0.42, -0.80)], [(0.0, 16.0), (0.05, 16.03), (0.07, 16.10), (0.05, 16.15), (0.03, 16.16), (0.03, 16.20)], -0.38)
    posa(ST, D["oronzo"], 0.0, 16.19, -0.36, 1.55)
    lontano_tornito(ST, 0.02, -0.36, [(16.2, 0.45), (17.2, 0.42), (18.2, 0.50), (18.4, 0.22), (18.8, 0.20), (19.27, 0.03)], 6)
    sol(True)
    solo_urto(lambda: box(ST, -0.45, 0.5, 16.0, 19.2, -0.75, 0.05))
    sol(False)


def laterali(D, sol):
    """i santi sui piedistalli e i vasi sulle volute."""
    for s, chi in ((-1, "irene"), (1, "domenico")):
        x = s * 3.05
        sol(True)
        box(PI, x - 0.40, x + 0.40, ZT, 12.22, -0.05, 0.83)
        sol(False)
        riquadro(MO, x - 0.27, x + 0.27, 11.38, 12.18, 0.83, 0.045, 0.03)
        posa(ST, scultura.leggera("fiore", 120), x, 11.72, 0.83, 0.42)
        corsa(MO, [(x - 0.40, -0.05), (x - 0.40, 0.83), (x + 0.40, 0.83), (x + 0.40, -0.05)], [(0.0, 12.17), (0.05, 12.21), (0.05, 12.28), (0.02, 12.29), (0.02, 12.40), (0.0, 12.41)], -0.42)
        posa(ST, D[chi], x, 12.38, 0.40, 1.24)
        lontano_tornito(ST, x, 0.40, [(12.4, 0.36), (13.2, 0.31), (13.9, 0.36), (14.05, 0.17), (14.4, 0.15), (14.52, 0.05)], 6)
        # ricciolo basso fra il piedistallo e il vaso
        q = curva([(s * 3.46, 12.02), (s * 3.52, 11.76), (s * 3.70, 11.66), (s * 3.86, 11.72), (s * 3.85, 11.86), (s * 3.98, 11.92), (s * 4.12, 11.80), (s * 4.14, 11.62), (s * 4.28, 11.57)], 3)
        prisma(PI, ([(s * 3.44, ZT), (s * 4.42, ZT)] + [(a, b) for a, b in q[::-1]])[::s], 0.0, 0.30)
        nastro(MO, q, [0.05] * len(q), 0.0, 0.36)
        # voluta sotto il vaso
        x = s * 4.93
        corpo = [(4.36, ZT), (5.62, ZT), (5.52, 11.62), (5.36, 11.95), (5.05, 12.24), (4.55, 12.28), (4.34, 12.12), (4.46, 11.92), (4.62, 11.66), (4.46, 11.44)]
        prisma(PI, [(s * a, b) for a, b in corpo][::s], 0.02, 0.78)
        su = curva([(4.30, 12.14), (4.36, 12.28), (4.62, 12.33), (4.95, 12.29), (5.20, 12.14), (5.38, 11.96), (5.50, 11.76)], 3)
        nastro(MO, [(s * a, b) for a, b in su], [0.10] * len(su), 0.0, 0.88)
        q = curva([(4.30, 12.10), (4.45, 11.98), (4.62, 11.76), (4.60, 11.52), (4.44, 11.42), (4.30, 11.50)], 3)
        nastro(MO, [(s * a, b) for a, b in q], [0.09] * len(q), 0.05, 0.85)
        q = curva([(5.46, 11.84), (5.62, 11.72), (5.76, 11.70), (6.02, 11.68)], 3)
        nastro(MO, [(s * a, b) for a, b in q], [0.10] * len(q), 0.05, 0.80)
        chiocciola(MO, s * 5.96, 11.45, 0.25, 0.05, 0.80, -s, 1.4, 0.38)
        prisma(PI, [(s * a, b) for a, b in ((5.5, ZT), (6.0, ZT), (6.05, 11.4), (5.9, 11.62), (5.5, 11.72))][::s], 0.10, 0.70)
        for z, r in ((11.98, 0.085), (11.40, 0.10)):
            ball(MO, s * 4.92, z, 0.78, r, 7)
        chiocciola(MO, s * 5.18, 11.60, 0.17, 0.72, 0.82, s, 1.2, 0.34)
        lontana(PI, [(s * a, b) for a, b in ((4.35, ZT), (6.15, ZT), (6.1, 11.65), (5.5, 11.85), (5.0, 12.33), (4.35, 12.25))][::s], 0.05, 0.80)
        tronco(MO, x, 0.40, 12.30, 12.42, 0.40, 0.36, 0.40, 0.36)
        tronco(MO, x, 0.40, 12.42, 12.57, 0.35, 0.32, 0.33, 0.30)
        lathe(ST, x, 0.40, 12.55, [(0.0, 0.27), (0.05, 0.27), (0.08, 0.20), (0.26, 0.17), (0.32, 0.24)], seg=12)
        baccellato(ST, x, 0.40, 12.86, [(0.0, 0.24, 0.05), (0.08, 0.37, 0.13), (0.24, 0.475, 0.19), (0.40, 0.475, 0.19), (0.56, 0.36, 0.14), (0.66, 0.27, 0.05)], 9)
        posa(ST, D["manici"], x, 12.55, 0.40, 1.0)
        lontano_tornito(ST, x, 0.40, [(12.3, 0.4), (12.6, 0.22), (12.95, 0.40), (13.35, 0.52), (13.7, 0.45)], 6)


# ---- passaggio e fronte verso il centro ----------------------------------------------------------------------------------------
def in_pianta(t):
    """d del fronte interno alla x data (piano di fuori)."""
    return Q1[1] + (Q2[1] - Q1[1]) * (t - Q1[0]) / (Q2[0] - Q1[0])


def passaggio(D, sol):
    """volta storta: un solido solo fra il profilo dietro l'arco e quello del fronte interno."""
    sol(True)
    n = 16
    sez = []
    for (xa, xb, d, zc), larghi, tetto in ((CORR[0], (-XL, XL), 9.10), (CORR[1], (Q2[0], Q1[0]), 9.10)):
        xm, r = (xa + xb) / 2, (xb - xa) / 2
        v = [(xa, FONDO), (xa, 5.7)] + [(xm - r * math.cos(math.pi * k / n), 6.05 + (zc - 6.05) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(xb, 5.7), (xb, FONDO)]
        e = [(larghi[0], FONDO), (larghi[0], 5.7), (larghi[0], tetto)] + [(larghi[0] + (larghi[1] - larghi[0]) * k / n, tetto) for k in range(1, n)] + [(larghi[1], tetto), (larghi[1], 5.7), (larghi[1], FONDO)]
        fd = (lambda x, d=d: d) if d is not None else (lambda x: in_pianta(x) + 0.50)
        sez.append([kit.P(x, z, fd(x)) for x, z in v] + [kit.P(x, z, fd(x)) for x, z in e])
    m = n + 5
    vv = sez[0] + sez[1]
    f = []
    for i in range(m - 1):
        f += [[i, i + 1, 2 * m + i + 1, 2 * m + i], [m + i, 2 * m + m + i, 2 * m + m + i + 1, m + i + 1], [i, m + i, m + i + 1, i + 1], [2 * m + i, 2 * m + i + 1, 3 * m + i + 1, 3 * m + i]]
    f += [[0, 2 * m, 3 * m, m], [m - 1, 2 * m - 1, 4 * m - 1, 3 * m - 1]]
    kit.add(IN, vv, f)
    sol(False)
    # fascia all'imposta sulle due pareti
    a, b = CORR
    for p, q in (((a[1], SP), (b[1], in_pianta(b[1]))), ((b[0], in_pianta(b[0])), (a[0], SP))):
        w, prima = scultura.su_faccia(p, q)
        box(IN, -w, w, 5.70, 6.05, -0.05, 0.05)
        if p[0] > 0:                                       # quadro in cornice sulla parete destra
            c = -w + 2.30
            box(LG, c - 0.86, c + 0.86, 1.95, 3.88, -0.02, 0.10)
            box(VT, c - 0.75, c + 0.75, 2.08, 3.76, 0.05, 0.112)
        kit.frame[:] = prima


def interno(sol):
    prima = dentro()
    ul, ur = -math.dist((-1.19, in_pianta(-1.19)), Q1), math.dist((-1.19, in_pianta(-1.19)), Q2)
    ub = ul + 0.72                                         # a sinistra una striscia di muro arretrata
    r, zs = 2.81, 6.05
    fin = [rett(-6.22, -3.60, 6.12, 8.62), rett(3.46, 6.14, 6.12, 8.62)]
    porte = [rett(-5.72, -4.10, 0.03, 3.00), rett(4.08, 5.68, 0.03, 3.00)]
    sol(True)
    # alto: conci chiari con l'arco e due specchi incassati
    n = 18
    solido(IN, portico(ub, ur, zs, 10.72, r, n), [(q, -0.045) for q in fin], -0.55, 0.0)
    for a, b, p in ((ub, -r, porte[0]), (r, ur, porte[1])):
        solido(IS, rett(a, b, FONDO + 0.46, zs), [(p, -0.10)], -0.55, 0.0)
        box(IS, a, b, FONDO, FONDO + 0.47, -0.55, 0.0)
    box(IN, ul, ub, FONDO, 9.72, -0.55, -0.22)
    sol(False)
    corsa(IM, [(ul, -0.22), (ub, -0.22)], [(0.0, 9.3), (0.05, 9.36), (0.05, 9.45), (0.12, 9.6), (0.12, 9.72)], -0.3)
    for p in porte:
        box(TI, p[0][0] + 0.005, p[1][0] - 0.005, 0.0, 2.99, -0.3, -0.085)
    # bugne: corsi alti 0,43, a giunti sfalsati; sopra le porte il ventaglio di conci
    h = 0.4275
    for (a, b, p) in ((ub, -r, porte[0]), (r, ur, porte[1])):
        x0, x1 = p[0][0], p[1][0]
        xm = (x0 + x1) / 2
        for k in range(13):
            z0, z1 = 0.05 + h * k, 0.05 + h * (k + 1)
            if z0 < 2.98:
                tratti = [(a, x0), (x1, b)]
            elif z0 < 4.25:
                w = 0.80 + (z0 - 3.0) * 0.72               # il ventaglio si allarga salendo
                tratti = [(a, xm - w - 0.16), (xm + w + 0.16, b)]
            else:
                tratti = [(a, b)]
            for u0, u1 in tratti:
                q = max(1, round((u1 - u0) / 1.45))
                sp = (u1 - u0) / q
                giunti = [u0 + sp * j for j in range(q + 1)]
                if k % 2 and q > 1:
                    giunti = [u0] + [u0 + sp * (j + 0.5) for j in range(q)] + [u1]
                elif q == 1 and u1 - u0 > 0.9:
                    giunti = [u0, u0 + (u1 - u0) * (0.42 if k % 2 else 0.58), u1]
                for g0, g1 in zip(giunti, giunti[1:]):
                    bugna(IS, g0 + 0.012, g1 - 0.012, z0 + 0.012, z1 - 0.012)
        for j in range(5):                                 # conci della piattabanda
            t0, t1 = (j - 2.5) / 5, (j - 1.5) / 5
            bot, top = 1.60, 3.2
            zt = 4.30 if j != 2 else 4.30
            prisma(IS, [(xm + t0 * bot + 0.012, 3.03), (xm + t1 * bot - 0.012, 3.03), (xm + t1 * top - 0.012, zt), (xm + t0 * top + 0.012, zt)], -0.02, 0.035)
    # da lontano le bugne spariscono: muro liscio attorno alle porte, e la cornice in un pezzo
    for a, b, p in ((ub, -r, porte[0]), (r, ur, porte[1])):
        x0, x1 = p[0][0], p[1][0]
        for q in (rett(a, x0, FONDO, zs), rett(x1, b, FONDO, zs), rett(x0, x1, 3.0, zs)):
            lontana(IS, q, -0.3, 0.02)
    lontana(IM, rett(ub, ur, 10.36, 10.74), -0.2, 0.42)
    # fascia all'imposta, ghiera dell'arco
    for a, b in ((ub, -r), (r, ur)):
        box(IN, a - (0.04 if a == ub else 0), b, 5.62, zs, -0.1, 0.045)
    m = 22
    giro = lambda q: [(q * math.cos(t), zs + q * math.sin(t)) for t in (math.pi - math.pi * k / m for k in range(m + 1))]
    sagoma(IM, giro(r), [(0.0, 0.02), (0.24, 0.02), (0.25, 0.05), (0.32, 0.06), (0.36, 0.09), (0.41, 0.09), (0.41, 0.0)], 0.0, -0.1)
    pl = [(ub, -0.5), (ub, 0.0), (ur, 0.0)]
    corsa(IM, pl, [(0.0, 9.02), (0.03, 9.04), (0.03, 9.14), (0.06, 9.17), (0.06, 9.27), (0.10, 9.31), (0.10, 9.37), (0.0, 9.42)], -0.1)
    corsa(IM, pl, [(0.0, 9.96), (0.04, 9.99), (0.04, 10.07), (0.10, 10.13), (0.12, 10.24), (0.30, 10.34), (0.33, 10.50), (0.42, 10.58), (0.46, 10.63), (0.46, 10.72), (0.0, 10.80)], -0.3)
    # parapetto a gradoni con la copertina
    g = [(ub, 11.72), (-4.86, 11.72), (-4.86, 12.62), (-3.52, 12.62), (-3.52, 13.52), (3.32, 13.52), (3.32, 12.62), (4.68, 12.62), (4.68, 11.72), (ur, 11.72)]
    sol(True)
    solido(IN, [(ub, 10.70), (ur, 10.70)] + g[::-1], [(rett(-2.72, 2.66, 10.95, 12.50), -0.045)], -0.45, -0.03)
    sol(False)
    for (xa, za), (xb, zb) in zip(g[::2], g[1::2]):
        box(IM, xa - 0.05, xb + 0.05, za, za + 0.05, -0.50, 0.02)
        box(IM, xa - 0.09, xb + 0.09, za + 0.05, za + 0.13, -0.54, 0.07)
    kit.frame[:] = prima


def bugna(mat, x0, x1, z0, z1, alto=0.035, sm=0.022):
    v = [kit.P(x, z, d) for x, z, d in ((x0, z0, 0.0), (x1, z0, 0.0), (x1, z1, 0.0), (x0, z1, 0.0), (x0 + sm, z0 + sm, alto), (x1 - sm, z0 + sm, alto), (x1 - sm, z1 - sm, alto), (x0 + sm, z1 - sm, alto))]
    kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def tetti():
    box(SC, -XL + 0.05, XL - 0.05, 9.05, ZL - 0.25, -2.2, SP + 0.05)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    fronte(D, sol)
    trabeazione(D, sol)
    fastigio(D, sol)
    laterali(D, sol)
    passaggio(D, sol)
    interno(sol)
    tetti()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join((PI, CA, IN, TP, TI, SC))
    ob["lod1_via"] = ",".join((ST, MO, LE, LG, VT, IS, IM))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("lecce_pr_", 1703, {
        PI: ("conci", 256, 9, 4, 0.050, 0.88, 0.09), MO: rumore(0.08), ST: rumore(0.12, 0.004), CA: ("conci", 256, 8, 4, 0.085, 0.80, 0.10), SC: rumore(0.16, 0.006), IN: ("conci", 256, 10, 5, 0.060, 0.87, 0.08), IM: rumore(0.07), IS: rumore(0.07), TI: rumore(0.05),
        TP: ("conci", 256, 7, 4, 0.045, 0.90, 0.10), LE: rumore(0.05), LG: rumore(0.10), VT: rumore(0.08)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
