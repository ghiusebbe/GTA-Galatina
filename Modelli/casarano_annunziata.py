"""
Chiesa di Maria Santissima Annunziata (chiesa madre di Casarano, 1699-1712): facciata a due ordini con le mezze colonne, il portale scolpito,
tre nicchie coi santi e la balaustra; dietro, la croce latina col tetto a terrazza e il campanile a vela.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/casarano_annunziata.blend --python Modelli/casarano_annunziata.py [-- bozza]
    blender -b Modelli/casarano_annunziata.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme sulla larghezza vera della facciata (Tools/sorgenti/casarano_annunziata/misure.json), il resto dalla carta
tecnica e dalle foto aeree. Fonti e stime: LEGGIMI.md lì accanto.
Piano di lavoro: x dall'asse della porta (a destra = mezzogiorno), d verso la piazza, z = 0 sul selciato; d = 0 sul filo del muro di facciata.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copertino_basilica as cb  # noqa: E402
import copertino_san_giuseppe as sg  # noqa: E402
import kit  # noqa: E402
import scultura  # noqa: E402
from copertino_basilica import cerchio, denti, faccia, foglie, giro, ovoli  # noqa: E402
from copertino_san_giuseppe import LETTERE, doppia, oriz, ribassato, tra  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import conca, prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido, viso  # noqa: E402

ID = "casarano_annunziata"
PE, PI, RI, OM, TU, FI, TZ, PO, VE, BU, FE, GR, GI, NE, BI, AZ, VA, FO, BR, PD = (("can_" + n) for n in (
    "intonaco", "pietra", "rilievi", "ombra", "tufo", "fianchi", "terrazze", "porta", "vetro", "buio", "ferro", "gradini", "giallo", "nero", "bianco", "azzurra", "vasi", "foglie", "bronzo", "pedate"))
kit.COLORS.update({
    PE: (0.830, 0.655, 0.485), PI: (0.870, 0.785, 0.655), RI: (0.850, 0.760, 0.625), OM: (0.420, 0.345, 0.265), TU: (0.690, 0.535, 0.400), FI: (0.765, 0.685, 0.560), TZ: (0.670, 0.630, 0.535),
    PO: (0.085, 0.165, 0.140), VE: (0.090, 0.105, 0.130), BU: (0.045, 0.040, 0.038), FE: (0.145, 0.145, 0.150), GR: (0.440, 0.420, 0.390), GI: (0.800, 0.590, 0.110), NE: (0.110, 0.108, 0.110),
    BI: (0.870, 0.845, 0.790), AZ: (0.700, 0.680, 0.650), VA: (0.560, 0.270, 0.180), FO: (0.230, 0.320, 0.140), BR: (0.290, 0.260, 0.180), PD: (0.600, 0.570, 0.515)})
kit.TILE.update({PE: 5.0, PI: 2.5, RI: 1.5, OM: 1.5, TU: 3.4, FI: 4.5, TZ: 5.0, PO: 1.2, VE: 1.0, BU: 1.0, FE: 1.0, GR: 2.2, GI: 1.0, NE: 1.0, BI: 1.0, AZ: 1.0, VA: 1.0, FO: 0.8, BR: 1.0, PD: 2.2})
cb.RI, cb.PL, cb.OM = RI, PI, OM                           # i pezzi nati in altre chiese, nei colori di questa
sg.RI, sg.CN, sg.LI, sg.CA, sg.FO = RI, PI, PI, PE, FO

A, B_ = (-7.8, -2.5), (7.8, -2.5)                          # il punto del luogo sta 2,5 m dietro il filo della facciata
LAT = (-1, 1)
caso = random.Random(1712)
XC, DC = 6.58, 0.26                                        # mezze colonne: asse e profondità del centro
ZP = 1.42                                                  # soglia: otto gradini
XN = 4.24                                                  # asse delle nicchie di fianco
XI, XA = 2.55, 6.74                                        # lesene dell'ordine alto

TRAB1 = [(0, 0.05), (6.10, 0.05), (6.10, 0.74), (7.06, 0.74), (7.06, 0.05), (7.82, 0.05), (7.82, -1.4)]
TRAB2 = [(0, 0.03), (2.22, 0.03), (2.22, 0.17), (2.88, 0.17), (2.88, 0.03), (5.98, 0.03), (5.98, 0.11), (6.27, 0.11), (6.27, 0.24), (7.21, 0.24), (7.21, 0.11), (7.68, 0.11), (7.68, -1.4)]
ZOCC2 = [(0.0, 0.10), (2.16, 0.10), (2.16, 0.24), (2.94, 0.24), (2.94, 0.10), (5.92, 0.10), (5.92, 0.18), (6.20, 0.18), (6.20, 0.32), (7.28, 0.32), (7.28, 0.18), (7.76, 0.18), (7.76, -1.4)]


def tutta(mat, mezza, prof, dietro=-0.3):
    corsa(mat, doppia(mezza), prof, dietro)


def scatola(x0, x1, d, dietro=0.0):
    """pianta di un aggetto rettangolare: gira sui due fianchi."""
    return [(x0, dietro), (x0, d), (x1, d), (x1, dietro)]


def raggiera(mat, x, z, r, n, lungo, d, sporge, a0=0.0, a1=2 * math.pi):
    """fiore o foglia d'acanto aperta: petali larghi che si toccano."""
    tondo_ = abs(a1 - a0 - 2 * math.pi) < 1e-6
    q = [a0 + (a1 - a0) * i / (n if tondo_ else n - 1) for i in range(n)]
    foglie(mat, [(x + r * math.cos(a), z + r * math.sin(a), a) for a in q], 0.92 * (r + 0.55 * lungo) * (a1 - a0) / (n if tondo_ else n - 1), lungo, d, sporge)


def scritta(testo, x, z, alto, d, mat, spazio=0.55, spesso=0.10):
    """lettere a tratti centrate in x, base a z."""
    w = alto * 0.62
    passi = [w * (0.35 if c in "I ." else 1.0) + alto * 0.62 * spazio * 0.5 for c in testo]
    x -= (sum(passi) - alto * 0.62 * spazio * 0.5) / 2
    for c, q in zip(testo, passi):
        for tr in LETTERE.get(c, ()):
            nastro(mat, [(x + a * w, z + b * alto) for a, b in tr], alto * spesso * 1.3, d - 0.01, d + 0.008)
        x += q


LETTERE = dict(LETTERE, G=(((1, 0.9), (0.6, 1), (0, 0.7), (0, 0.3), (0.6, 0), (1, 0.1), (1, 0.45), (0.6, 0.45)),), L=(((0, 1), (0, 0), (0.9, 0)),), F=(((0, 0), (0, 1), (1, 1)), ((0, 0.5), (0.7, 0.5))))
LETTERE["."] = (((0.1, 0.0), (0.1, 0.12)),)


# ---- sculture ------------------------------------------------------------------------------------------------------------
def sculture():
    D = {}
    # San Giovanni Elemosiniere: mitra, piviale aperto che scende dalle spalle, una mano sul petto e il manipolo all'altro polso
    q = [("t", (0.02, 1.61, 0.02), (0.02, 1.72, 0.015), 0.112, 0.138), ("t", (0.02, 1.71, 0.015), (0.02, 1.86, 0.01), 0.138, 0.096), ("t", (0.02, 1.85, 0.01), (0.02, 2.01, 0.0), 0.096, 0.020), ("u", (0.02, 1.78, 0.13), (0.035, 0.035, 0.02))]
    q += [("u", (0.02, 1.30, 0.0), (0.255, 0.105, 0.155)), ("c", (-0.14, 1.36, 0.09), (0.0, 1.19, 0.165), 0.036, 0.034), ("c", (0.18, 1.36, 0.09), (0.04, 1.19, 0.165), 0.036, 0.034)]
    for l in LAT:
        q += [("c", (l * 0.27, 1.12, -0.04), (l * 0.40, 0.42 + 0.06 * l, -0.02), 0.085, 0.060), ("c", (l * 0.40, 0.45, -0.02), (l * 0.30, 0.16, -0.06), 0.060, 0.050), ("c", (l * 0.31, 1.00, 0.10), (l * 0.415, 0.46 + 0.06 * l, 0.06), 0.045, 0.030)]
    q += [("c", (0.0, 1.15, -0.12), (0.0, 0.08, -0.13), 0.14, 0.17), ("c", (0.02, 0.98, 0.17), (0.02, 0.62, 0.20), 0.015, 0.015), ("u", (0.02, 0.58, 0.20), (0.030, 0.045, 0.030))]
    q += [("c", (-0.255 + e, 0.86, 0.19), (-0.275 + 2.1 * e, 0.62, 0.19), 0.020, 0.024) for e in (-0.03, 0.0, 0.03)]
    q += [("c", (-0.11 + 0.055 * k, 1.02, 0.135 + 0.02 * math.sin(k)), (-0.17 + 0.085 * k, 0.10, 0.225 - 0.012 * abs(k - 2)), 0.018, 0.030) for k in range(5)]
    D["elemosiniere"] = scolpisci("casarano_elemosiniere", _ritto(((-0.33, 1.02, 0.06), (0.34, 1.00, 0.07)), ((-0.25, 0.92, 0.20), (0.03, 1.13, 0.215)), viso(0.02, 1.545, 0.055, 0.122, 0.09, 0), q, manto=0), 0.0115, 3600, 1)
    B, V = viso(0.02, 1.535, 0.045, 0.124, 0.12), viso(0.02, 1.535, 0.045, 0.122)
    libro = [("b", (0.26, 0.98, 0.17), (0.075, 0.115, 0.032))]
    D["pietro"] = scolpisci("casarano_pietro", _ritto(((-0.33, 1.10, 0.08), (0.30, 0.98, 0.05)), ((-0.40, 1.36, 0.14), (0.24, 0.92, 0.18)), B, libro + [
        ("c", (-0.41, 1.33, 0.15), (-0.44, 1.52, 0.13), 0.018, 0.018), ("b", (-0.40, 1.50, 0.13), (0.045, 0.030, 0.014))], manto=1), 0.0120, 1700, 1)
    D["paolo"] = scolpisci("casarano_paolo", _ritto(((-0.29, 0.98, 0.05), (0.30, 0.98, 0.05)), ((-0.12, 1.02, 0.21), (0.22, 0.94, 0.18)), B, libro + [
        ("c", (-0.13, 1.10, 0.23), (-0.17, 0.12, 0.25), 0.022, 0.016), ("c", (-0.21, 0.94, 0.235), (-0.07, 0.95, 0.235), 0.018, 0.018)], manto=-1), 0.0120, 1700, 1)
    ali = []
    for l in (-1, 1):                                      # ali chiuse dietro le spalle, con le penne lunghe che scendono
        for k in range(5):
            ali.append(("c", (l * (0.15 + 0.03 * k), 1.36 + 0.17 * (1 - abs(k - 1.5) / 3.5), -0.13), (l * (0.27 + 0.045 * k), 0.98 + 0.05 * k, -0.15), 0.050, 0.030))
        ali += [("c", (l * 0.10, 1.25, -0.10), (l * 0.25, 1.52, -0.12), 0.055, 0.050), ("c", (l * 0.27, 1.05, -0.06), (l * 0.33, 0.45, -0.02), 0.055, 0.075), ("c", (l * 0.33, 0.50, -0.02), (l * 0.20, 0.12, -0.06), 0.070, 0.045)]
    ricci = [("u", (0.02 + l * (0.125 + 0.012 * (k % 2)), 1.56 - 0.055 * k, 0.0 - 0.01 * k), (0.045, 0.045, 0.050)) for k in range(5) for l in LAT]
    orlo = [("c", (0.23 * math.cos(t), 0.52, 0.215 * math.sin(t)), (0.23 * math.cos(t + 0.35), 0.52 + 0.02 * (k % 2), 0.215 * math.sin(t + 0.35)), 0.026, 0.026) for k, t in enumerate(math.pi * k / 9 for k in range(9))]
    D["angelo_s"] = scolpisci("casarano_angelo_s", _ritto(((-0.31, 1.00, 0.06), (0.32, 1.02, 0.05)), ((-0.05, 1.08, 0.20), (0.31, 1.14, 0.19)), V, ali + ricci + orlo + [("c", (0.29, 0.92, 0.21), (0.34, 1.34, 0.18), 0.024, 0.020)], gonna=False, manto=0), 0.0120, 2100, 1)
    D["angelo_d"] = scolpisci("casarano_angelo_d", _ritto(((-0.31, 0.98, 0.05), (0.32, 1.02, 0.05)), ((-0.27, 0.74, 0.16), (0.20, 1.00, 0.20)), V, ali + ricci + orlo + [
        ("t", (0.02, 0.88, 0.23), (0.20, 0.90, 0.23), 0.075, 0.050), ("t", (0.20, 0.90, 0.23), (0.25, 0.90, 0.23), 0.040, 0.060)] + [("u", (-0.02 - 0.03 * (k % 3), 0.90 - 0.035 * k, 0.23), (0.032, 0.032, 0.032)) for k in range(5)], gonna=False, manto=0), 0.0120, 2100, 1)
    D["capitello"] = scultura.leggera("capitello", 2200)
    D["cherubino"] = scultura.leggera("testina", 760)
    # grappolo del fastigio e delle volute: frutti a pera sotto un nodo di foglie, alto 0,5, origine in alto
    q = [("u", (0.075 * (k % 3 - 1) * (1 - 0.13 * (k // 3)), -0.10 - 0.085 * (k // 3), 0.05), (0.052, 0.052, 0.050)) for k in range(12)] + [("u", (l * 0.10, -0.03, 0.03), (0.11, 0.045, 0.035), l * 0.5) for l in LAT] + [("u", (0, -0.46, 0.04), (0.035, 0.05, 0.03))]
    D["uva"] = scolpisci("casarano_uva", q, 0.0110, 520, 0)
    # cespo d'acanto alto 1 e largo 0,9 (origine in basso): la punta del timpano, le basi delle volute
    q = [("u", (0, 0.42, 0.0), (0.28, 0.44, 0.10))]
    for k in range(5):
        for l in LAT:
            a, z = math.radians(75 - 26 * k), 0.70 - 0.13 * k
            r = 0.30 + 0.035 * k
            q += [("c", (l * 0.05, z - 0.22, 0.09), (l * (0.06 + r * math.cos(a)), z + r * math.sin(a) * 0.8, 0.06), 0.045, 0.060), ("u", (l * (0.08 + r * math.cos(a)), z + r * math.sin(a) * 0.8, 0.09), (0.075, 0.065, 0.075))]
    q += [("c", (0, 0.05, 0.12), (0, 0.80, 0.13), 0.035, 0.060), ("u", (0, 0.60, 0.14), (0.10, 0.13, 0.08))]
    D["cespo"] = scolpisci("casarano_cespo", q, 0.0180, 900, 1)
    return D


# ---- muri di facciata ------------------------------------------------------------------------------------------------------
def nicchia_pianta(c, w, z0, zs, n=12):
    return [(c - w, z0), (c + w, z0)] + giro(c, zs, w, 0, 180, n)


WF, ZF0, ZF1, HF = 0.99, 16.45, 19.07, 0.40                # finestra: mezza luce, davanzale, imposta, freccia


def muri():
    vani = [(nicchia_pianta(0.0, 0.62, 9.50, 11.80), None)] + [(nicchia_pianta(s * XN, 0.50, 8.00, 9.86), None) for s in LAT]
    solido(PE, rett(-7.78, 7.78, 7.0, 14.6), vani, -0.70, 0.0)
    box(PE, -7.78, 7.78, 7.0, 14.6, -1.4, -0.69)
    for s in LAT:
        box(PE, *tra(s, 1.40, 7.78), -0.3, 7.02, -1.4, 0.0)
    box(PE, -1.42, 1.42, 6.45, 7.02, -1.4, 0.0)
    box(PE, -7.80, 7.80, 14.60, 15.4, -1.4, 0.035)
    fin = [(-WF, ZF0), (WF, ZF0)] + ribassato(WF, ZF1, HF)
    solido(PE, rett(-7.65, 7.65, 15.9, 20.40), [(fin, None)], -1.4, 0.0)
    box(PE, -7.66, 7.66, 20.38, 22.1, -1.4, 0.012)


def colonna(D, s):
    x, h = s * XC, 0.97
    pl = [(x - 0.76, 0.0), (x - 0.76, 0.92), (x + 0.76, 0.92), (x + 0.76, 0.0)]
    corsa(PI, pl, [(0.20, -0.3), (0.20, 1.46), (0.18, 1.52), (0.10, 1.58), (0.03, 1.67), (0.0, 1.78)], -0.3)
    corsa(PI, pl, [(0.0, 1.70), (0.0, 4.52)], -0.3)
    corsa(PI, pl, [(0.0, 4.48), (0.05, 4.52), (0.07, 4.58), (0.16, 4.64), (0.23, 4.68), (0.26, 4.69), (0.26, 4.76), (0.0, 4.80)], -0.4)
    box(PI, x - 0.68, x + 0.68, 4.78, 5.02, -0.05, DC + 0.68)
    lathe(PI, x, DC, 5.02, [(0.0, 0.64), (0.05, 0.67), (0.11, 0.67), (0.16, 0.63), (0.18, 0.58), (0.23, 0.57), (0.26, 0.60), (0.31, 0.60), (0.34, 0.55), (0.42, 0.515)], seg=20)
    lathe(PI, x, DC, 5.43, [(0.0, 0.515), (2.6, 0.515), (5.2, 0.495), (7.86, 0.455)], seg=20)
    lathe(PI, x, DC, 13.24, [(0.0, 0.455), (0.03, 0.51), (0.08, 0.51), (0.11, 0.455)], seg=20)
    posa(RI, D["capitello"], x, 13.33, DC, 2.02, kz=h / 0.44)
    lontano_tornito(RI, x, DC, [(13.33, 0.46), (13.9, 0.55), (14.29, 0.74)], 8)


def primo_ordine(D):
    for s in LAT:
        colonna(D, s)
        corsa(PI, [(s * 7.80, -1.4), (s * 7.80, -0.02)][::1 if s < 0 else -1], [(0.06, -0.3), (0.06, 1.46), (0.0, 1.55)], -0.1)
    # trabeazione
    tutta(PI, TRAB1, [(0.0, 14.12), (0.0, 14.30), (0.03, 14.31), (0.03, 14.47), (0.055, 14.48), (0.055, 14.56), (0.09, 14.60), (0.13, 14.66), (0.13, 14.70), (0.0, 14.73)], -0.3)
    tutta(PE, [(x, d - 0.02) for x, d in TRAB1[:2]], [(0.0, 14.70), (0.0, 15.22)], -0.3)
    for s in LAT:
        box(PI, *tra(s, 6.10, 7.06), 14.70, 15.22, -0.1, 0.74)
        box(PE, *tra(s, 7.05, 7.82), 14.70, 15.22, -1.4, 0.045)
    tutta(PI, TRAB1, [(0.0, 15.10), (0.03, 15.13), (0.05, 15.18), (0.05, 15.27), (0.08, 15.31)], -0.35)
    tutta(PI, TRAB1, [(0.08, 15.29), (0.08, 15.48)], -0.35)
    tutta(OM, TRAB1, [(0.083, 15.34), (0.083, 15.47)], -0.3)
    lontana(PI, rett(-6.1, 6.1, 15.33, 15.48), -0.1, 0.16)  # da lontano i dentelli diventano una fascia piena
    for s in LAT:
        lontana(PI, rett(*tra(s, 5.99, 7.17), 15.33, 15.48), -0.1, 0.85)
        lontana(PI, rett(*tra(s, 7.1, 7.93), 15.33, 15.48), -1.4, 0.16)
    for s in LAT:                                          # dentelli su tutte le facce
        q = [(a, b) for a, b in TRAB1 if a > 0 or b]
        for (xa, da), (xb, db) in zip(q, q[1:]):
            n = math.hypot(xb - xa, db - da)
            ux, ud = (xb - xa) / n, (db - da) / n
            fuori = 0.08 if xa else 0.0
            with faccia(s * (xa - ud * 0.08), da + ux * 0.08, s * ux, ud) if s > 0 else faccia(-(xb - ud * 0.08), db + ux * 0.08, ux, -ud):
                a, b = (0.0, n) if ux else (0.0, n)
                if ux and xa >= 6 and xa < 7:
                    a, b = -0.07, n + 0.07
                elif not ux and da > 0:
                    a, b = 0.0, n
                denti(PI, a, b, 15.335, 15.465, -0.02, 0.095, 0.145)
    tutta(PI, TRAB1, [(0.18, 15.475), (0.20, 15.50), (0.25, 15.56), (0.28, 15.60), (0.28, 15.62), (0.49, 15.65), (0.50, 15.66), (0.50, 15.79), (0.53, 15.81), (0.57, 15.85), (0.61, 15.90), (0.61, 15.965), (0.0, 16.05)], -0.45)


def lesena_alta(x, w, d, d0):
    """fusto liscio, collarino e capitello svasato a gola."""
    box(PI, x - w, x + w, 16.7, 20.40, d0 - 0.1, d)
    pl = scatola(x - w, x + w, d, d0 - 0.05)
    corsa(PI, pl, [(0.0, 19.80), (0.035, 19.83), (0.035, 19.90), (0.0, 19.93)], -0.1)
    corsa(PI, pl, [(0.0, 19.96), (0.02, 20.02), (0.06, 20.14), (0.11, 20.24), (0.13, 20.27), (0.13, 20.37), (0.0, 20.41)], -0.15)


def secondo_ordine():
    tutta(PI, ZOCC2, [(0.0, 15.95), (0.0, 16.70), (-0.03, 16.74), (-0.03, 16.79), (-0.10, 16.86)], -0.4)
    for s in LAT:
        lesena_alta(s * XI, 0.33, 0.17, 0.0)
        box(PI, *tra(s, 5.98, 7.66), 16.7, 20.40, -0.1, 0.11)
        corsa(PI, [(a, b) for a, b in (((5.98, 0.0), (5.98, 0.11), (7.66, 0.11), (7.66, -0.5)) if s > 0 else ((-7.66, -0.5), (-7.66, 0.11), (-5.98, 0.11), (-5.98, 0.0)))], [(0.0, 19.80), (0.03, 19.83), (0.03, 19.90), (0.0, 19.93)], -0.1)
        lesena_alta(s * XA, 0.47, 0.24, 0.1)
        for x, q in ((5.90, -1), (7.70, 1)):               # volute della lesena di dietro
            chiocciola(RI, s * x, 20.27, 0.145, 0.02, 0.20, s * q, 1.5, 0.36)
            prisma(RI, cerchio(s * x, 20.27, 0.12, 10), 0.0, 0.14)
        box(PI, *tra(s, 5.90, 7.72), 20.32, 20.41, -0.1, 0.17)
        for z0, z1, o in ((15.95, 16.80, 0.10), (19.85, 20.40, 0.10)):
            box(PI, *tra(s, 7.60, 7.66 + o), z0, z1, -1.38, 0.02)
        box(PI, *tra(s, 7.60, 7.70), 16.7, 20.0, -0.75, 0.02)
    tutta(PI, TRAB2, [(0.0, 20.38), (0.0, 20.55), (0.025, 20.56), (0.025, 20.72), (0.05, 20.73), (0.05, 20.82), (0.08, 20.86), (0.12, 20.92), (0.12, 20.97), (0.0, 21.0)], -0.3)
    tutta(PE, [(0, 0.02), (7.60, 0.02)], [(0.0, 20.96), (0.0, 21.50)], -0.3)
    for s in LAT:
        box(PI, *tra(s, 2.22, 2.88), 20.96, 21.50, -0.1, 0.17)
        box(PI, *tra(s, 5.98, 7.68), 20.96, 21.50, -1.4, 0.11)
        box(PI, *tra(s, 6.27, 7.21), 20.96, 21.50, -0.1, 0.24)
    tutta(PI, TRAB2, [(0.0, 21.38), (0.04, 21.41), (0.06, 21.47), (0.12, 21.54), (0.19, 21.61), (0.22, 21.67), (0.22, 21.72), (0.38, 21.76), (0.40, 21.77), (0.40, 21.93), (0.43, 21.95), (0.47, 22.01), (0.53, 22.09), (0.53, 22.17), (0.0, 22.27)], -0.45)


def finestra():
    fin = [(-WF, ZF0), (WF, ZF0)] + ribassato(WF, ZF1, HF)
    # cornice con le orecchie e il cappello ad arco
    fuori = [(-1.36, ZF0), (1.36, ZF0)] + ribassato(1.36, 19.28, 0.32)
    anello(PI, fin, fuori, [(0, -0.45), (0, 0.10), (0.30, 0.12), (0.36, 0.15), (0.82, 0.16), (1, 0.14), (1, -0.05)])
    linea = [(-1.40, 19.33), (-1.02, 19.35)] + [(x, z) for x, z in ribassato(1.0, 19.35, 0.28)[::-1]][1:-1] + [(1.02, 19.35), (1.40, 19.33)]
    sagoma(PI, linea, [(-0.12, 0.13), (-0.08, 0.17), (0.0, 0.20), (0.05, 0.27), (0.10, 0.28), (0.13, 0.05)], 0.0, -0.05)
    box(PI, -0.10, 0.10, 19.40, 19.73, 0.0, 0.31)
    box(PI, -WF, WF, ZF0 - 0.55, ZF0 + 0.04, -0.5, 0.08)
    # vetro scuro e la grata di pietra a buchi quadrati
    prisma(VE, [(-WF - 0.02, ZF0)] + [(WF + 0.02, ZF0)] + ribassato(WF + 0.02, ZF1, HF), -0.62, -0.56)
    passo, lato = 0.284, 0.186
    zb = [ZF0 + 0.10 + 0.335 * k for k in range(9)]
    for k in range(8):
        x = -3.5 * passo + passo * k
        box(PI, x - (passo - lato) / 2, x + (passo - lato) / 2, ZF0, 19.40, -0.56, -0.42)
    for z in [ZF0] + [z + 0.215 for z in zb]:
        box(PI, -WF, WF, z, z + 0.12, -0.565, -0.415)


# ---- nicchie ------------------------------------------------------------------------------------------------------------------
def nicchia(D, c, w, z0, zs, largo, santo, zp, k, alta):
    """nicchia a conchiglia fra due lesene doppie: largo = mezza cornice; zp = quota dei piedi del santo, k = sua scala."""
    b = 0.13
    zc = zs + w + (0.03 if alta else 0.05)                 # sotto l'architrave
    zt = {True: (12.62, 13.00, 13.30), False: (10.55, 10.92, 11.11)}[alta]
    vano = nicchia_pianta(c, w, z0, zs)
    est = largo - 0.22
    solido(PI, rett(c - est + 0.02, c + est - 0.02, z0 - 0.05, zt[1]), [(vano, None)], -0.05, b)
    with faccia(0.0, b - 0.02, 1.0, 0.0):
        conca(PI, c, w + 0.004, z0, zs, 0.52)
    n = 11
    for i in range(n):                                     # coste della conchiglia
        a = math.pi * (i + 0.5) / n
        q = [(c + w * t * math.cos(a), zs + 0.03 + w * t * math.sin(a), b - 0.01 - 0.43 * math.sqrt(max(0, 1 - 0.98 * t * t))) for t in (0.12, 0.50, 0.82, 0.985)]
        for p0, p1, r0, r1 in zip(q, q[1:], (0.012, 0.026, 0.040), (0.026, 0.040, 0.050)):
            tube(RI, p0, p1, r0 * w / 0.55, r1 * w / 0.55, seg=4)
    ball(RI, c, zs + 0.03, b - 0.46, 0.07, 6)
    box(PI, c - w, c + w, zs - 0.03, zs + 0.03, b - 0.52, b - 0.42)
    m0, m1 = w + 0.12, est                                 # lesene
    for s in LAT:
        x0, x1 = tra(s, m0, m1)
        xa, xb = tra(s, m0 + 0.02, m1 - 0.13)
        zk = zt[0] - 0.38
        for a, e, d in ((x0, x1, b + 0.05), (xa + c * 0, xb + c * 0, b + 0.10)):
            box(PI, c + a, c + e, z0 - 0.02, zt[0], 0.0, d)
            pl = scatola(c + a, c + e, d, 0.02)
            corsa(PI, pl, [(0.05, z0 - 0.04), (0.05, z0 + 0.10), (0.03, z0 + 0.12), (0.03, z0 + 0.17), (0.0, z0 + 0.20)], -0.04)
            corsa(PI, pl, [(0.0, zk), (0.03, zk + 0.02), (0.03, zk + 0.07), (0.0, zk + 0.09)], -0.04)
            corsa(PI, pl, [(0.0, zk + 0.16), (0.04, zk + 0.22), (0.07, zk + 0.27), (0.07, zk + 0.34), (0.0, zk + 0.37)], -0.04)
    # architrave, fregio a triglifi, cornice che risalta sulle lesene
    pl = [(c - est, 0.0), (c - est, b + 0.10), (c - m0 + 0.02, b + 0.10), (c - m0 + 0.02, b + 0.02), (c + m0 - 0.02, b + 0.02), (c + m0 - 0.02, b + 0.10), (c + est, b + 0.10), (c + est, 0.0)]
    corsa(PI, pl, [(0.0, zt[0] - 0.02), (0.0, zt[0] + 0.05), (0.03, zt[0] + 0.07), (0.03, zt[0] + 0.12), (0.0, zt[0] + 0.14)], -0.1)
    corsa(PI, pl, [(0.0, zt[0] + 0.12), (0.0, zt[1])], -0.1)
    nt = 5 if alta else 4
    for i in range(nt):
        x = c + (i - (nt - 1) / 2) * 2 * m0 / nt
        for e in (-0.05, 0.0, 0.05):
            box(PI, x + e - 0.017, x + e + 0.017, zt[0] + 0.14, zt[1] - 0.02, b, b + 0.045)
    for s in LAT:
        for e in (-0.09, -0.03, 0.03, 0.09):
            x = c + s * (m0 + m1) / 2 + e
            box(PI, x - 0.018, x + 0.018, zt[0] + 0.14, zt[1] - 0.02, b, b + 0.125)
    corsa(PI, pl, [(0.0, zt[1] - 0.03), (0.03, zt[1]), (0.07, zt[1] + 0.05), (0.10, zt[1] + 0.07), (0.17, zt[1] + 0.09), (0.18, zt[1] + 0.16), (0.22, zt[2] - 0.05), (0.22, zt[2] - 0.01), (0.0, zt[2] + 0.02)], -0.2)
    # davanzale e la fascia di foglie sotto
    lar = est + 0.02
    pl = scatola(c - lar, c + lar, b + 0.10)
    h = 0.27 if alta else 0.33
    corsa(PI, pl, [(0.0, z0 - h - 0.04), (0.03, z0 - h), (0.05, z0 - h + 0.08), (0.12, z0 - h + 0.16), (0.14, z0 - h + 0.18), (0.14, z0 - 0.05), (0.0, z0 + 0.0)], -0.2)
    box(PI, c - lar + 0.06, c + lar - 0.06, z0 - h - 0.22, z0 - h, 0.0, b)
    m = round(2 * lar / 0.19)
    foglie(RI, [(c + (i - (m - 1) / 2) * (2 * lar - 0.14) / m, z0 - h - 0.01, -math.pi / 2) for i in range(m)], 0.16, 0.22, b, 0.07)
    # il santo sul suo dado
    box(PI, c - 0.36, c + 0.36, z0 - 0.02, zp - 0.05, -0.35, b + 0.05)
    box(PI, c - 0.30, c + 0.30, zp - 0.06, zp + 0.01, -0.32, b + 0.02)
    posa(RI, D[santo], c, zp, -0.10, k)
    H = (1.98 if alta else 1.70) * k
    lontana(RI, [(c - 0.26 * k, zp), (c + 0.30 * k, zp), (c + 0.36 * k, zp + 0.62 * H), (c + 0.12 * k, zp + 0.74 * H), (c + 0.09 * k, zp + H), (c - 0.07 * k, zp + H), (c - 0.12 * k, zp + 0.74 * H), (c - 0.36 * k, zp + 0.62 * H)], -0.2, 0.05)


# ---- portale --------------------------------------------------------------------------------------------------------------------
WP, ZA = 1.32, 6.43


def portone():
    y = -0.38
    box(BU, -1.45, 1.45, 1.2, 6.7, -1.38, -1.30)
    box(PO, -WP - 0.02, WP + 0.02, ZP, ZA + 0.02, y - 0.08, y)

    def specchio(a, b, c, e):
        anello(PO, rett(a + 0.05, b - 0.05, c + 0.05, e - 0.05), rett(a, b, c, e), [(0, y - 0.02), (0, y + 0.010), (0.5, y + 0.050), (1, y + 0.035), (1, y - 0.02)])
        solido(PO, rett(a + 0.09, b - 0.09, c + 0.09, e - 0.09), [], y - 0.02, y + 0.028)
    righe = ((0.05, 0.42), (0.52, 1.20), (1.30, 1.62), (1.72, 2.62), (2.72, 3.04), (3.14, 4.10), (4.20, 4.52), (4.60, 4.96))
    for s in LAT:
        for a, b in ((0.05, 0.48), (0.55, 0.86), (0.93, 1.27)):
            for z0, z1 in righe:
                specchio(*tra(s, a, b), ZP + z0, ZP + z1)
        box(BU, *tra(s, -0.004, 0.012), ZP, ZA, y, y + 0.012)
        ball(FE, s * 0.12, ZP + 1.25, y + 0.07, 0.04, 6)


def candelabra(x, z0, z1, d):
    """rilievo delle lesene del portale: vasi, foglie a cuore, rosette e ovuli lungo uno stelo."""
    box(RI, x - 0.014, x + 0.014, z0, z1, d - 0.02, d + 0.02)
    n = 7
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        h = (z1 - z0) / n
        if i % 2 == 0:                                     # girale doppio con la foglia
            for s in LAT:
                chiocciola(RI, x + s * 0.085, z + 0.03, 0.085, d - 0.02, d + 0.045, -s, 1.0, 0.40)
                foglie(RI, [(x, z - 0.16, math.pi / 2 - s * 0.85), (x + s * 0.03, z + 0.09, math.pi / 2 - s * 0.45)], 0.12, 0.17, d, 0.045)
            ball(RI, x, z + 0.02, d + 0.02, 0.045, 6)
        else:                                              # mandorla e rosetta
            prisma(RI, [(x, z - 0.17), (x + 0.075, z), (x, z + 0.17), (x - 0.075, z)], d - 0.02, d + 0.035)
            raggiera(RI, x, z + 0.0, 0.030, 6, 0.085, d + 0.03, 0.03)
        foglie(RI, [(x - 0.02, z + 0.30 * h, 0.75 * math.pi), (x + 0.02, z + 0.30 * h, 0.25 * math.pi)], 0.10, 0.13, d, 0.035)


def capitello_portale(x, z, d):
    """corinzio stretto: due giri di foglie, volutine agli angoli, abaco."""
    box(PI, x - 0.19, x + 0.19, z, z + 0.40, 0.0, d)
    foglie(RI, [(x + e, z + 0.02, math.pi / 2) for e in (-0.13, 0.0, 0.13)], 0.13, 0.22, d, 0.07)
    foglie(RI, [(x + e, z + 0.13, math.pi / 2) for e in (-0.18, -0.065, 0.065, 0.18)], 0.12, 0.22, d, 0.10)
    for s in LAT:
        chiocciola(RI, x + s * 0.24, z + 0.30, 0.085, d - 0.06, d + 0.12, s, 1.3, 0.42)
        foglie(RI, [(x + s * 0.20, z + 0.05, math.pi / 2 - s * 0.35)], 0.12, 0.24, d - 0.06, 0.08)
    ball(RI, x, z + 0.33, d + 0.07, 0.05, 6)
    box(PI, x - 0.27, x + 0.27, z + 0.36, z + 0.41, 0.0, d + 0.10)


def portale(D):
    portone()
    XP = 1.87
    # mostra della porta
    v = [(-WP, ZP), (-WP, ZA), (WP, ZA), (WP, ZP)]
    prof = [(0, -0.45), (0, 0.10), (0.35, 0.11), (0.42, 0.16), (0.85, 0.18), (1, 0.17), (1, -0.05)]
    est = [(-WP - 0.17, ZP), (-WP - 0.17, ZA + 0.17), (WP + 0.17, ZA + 0.17), (WP + 0.17, ZP)]
    n, m, p = 4, len(prof), []
    for (xa, za), (xb, zb) in zip(v, est):
        p += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, d) for t, d in prof]
    kit.add(PI, p, [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))[::-1]])
    for s in LAT:
        x = s * XP
        box(PI, x - 0.42, x + 0.42, ZP - 0.05, 6.66, -0.05, 0.15)              # fondo della lesena
        for w, d, sp in ((0.44, 0.24, 0.05), (0.34, 0.36, 0.05)):              # piedistallo
            pl = scatola(x - w, x + w, d)
            corsa(PI, pl, [(0.09, ZP - 0.1), (0.09, 1.52), (0.06, 1.58), (0.03, 1.66), (0.0, 1.72)], -0.1)
            corsa(PI, pl, [(0.0, 1.70), (0.0, 2.52)], -0.1)
            corsa(PI, pl, [(0.0, 2.48), (0.03, 2.52), (0.05, 2.56), (0.10, 2.60), (0.11, 2.66), (0.05, 2.70), (0.0, 2.76)], -0.1)
        solido(PI, rett(x - 0.23, x + 0.23, 2.72, 6.28), [(rett(x - 0.165, x + 0.165, 2.95, 6.18), 0.24)], 0.10, 0.29)
        corsa(PI, scatola(x - 0.24, x + 0.24, 0.30), [(0.05, 2.72), (0.05, 2.80), (0.02, 2.83), (0.03, 2.87), (0.0, 2.91)], -0.1)
        candelabra(x, 2.98, 6.14, 0.245)
        capitello_portale(x, 6.24, 0.29)
    pl = doppia([(0, 0.16), (XP - 0.27, 0.16), (XP - 0.27, 0.32), (XP + 0.27, 0.32), (XP + 0.27, 0.18), (XP + 0.42, 0.18), (XP + 0.42, 0.0)])
    corsa(PI, pl, [(0.0, 6.62), (0.0, 6.73), (0.025, 6.74), (0.025, 6.85), (0.05, 6.86), (0.05, 6.93), (0.08, 6.97), (0.10, 7.02), (0.0, 7.05)], -0.15)
    corsa(PI, pl, [(0.0, 7.03), (0.0, 7.46)], -0.15)
    # fregio: girali d'acanto, cartiglio ovale al centro, rosette sulle lesene
    for s in LAT:
        for i, x in enumerate((0.58, 0.86, 1.13, 1.38)):
            q = 1 if i % 2 else -1
            chiocciola(RI, s * x, 7.245 + 0.02 * q, 0.135, 0.13, 0.225, s * q, 1.35, 0.40)
            foglie(RI, [(s * (x + 0.07), 7.245 - 0.10 * q, math.pi / 2 - s * (0.9 if q > 0 else 2.2)), (s * (x - 0.10), 7.245 + 0.05 * q, math.pi / 2 + s * 0.9 * q)], 0.09, 0.19, 0.16, 0.06)
            ball(RI, s * x, 7.245 + 0.02 * q, 0.19, 0.035, 5)
        box(PI, *tra(s, XP - 0.20, XP + 0.20), 7.08, 7.42, 0.3, 0.335)
        raggiera(RI, s * XP, 7.25, 0.05, 8, 0.145, 0.335, 0.05)
        raggiera(RI, s * XP, 7.25, 0.02, 6, 0.08, 0.36, 0.04, 0.4, 0.4 + 2 * math.pi)
        for a in range(4):
            foglie(RI, [(s * XP + 0.06 * math.cos(math.pi / 4 + a * math.pi / 2), 7.25 + 0.06 * math.sin(math.pi / 4 + a * math.pi / 2), math.pi / 4 + a * math.pi / 2)], 0.10, 0.17, 0.335, 0.045)
    ov = [(0.36 * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), 7.245 + 0.165 * math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t))) for t in (2 * math.pi * (k + 0.5) / 20 for k in range(20))]
    prisma(PI, ov, 0.12, 0.25)
    prisma(BI, [(x * 0.90, 7.245 + (z - 7.245) * 0.82) for x, z in ov], 0.2, 0.27)
    nastro(RI, ov + ov[:1], 0.045, 0.15, 0.285)
    for s in LAT:
        for z in (7.13, 7.36):
            chiocciola(RI, s * 0.41, z, 0.055, 0.15, 0.27, s, 1.1, 0.45)
    # dentelli, ovoli e cornice
    corsa(PI, pl, [(0.0, 7.44), (0.03, 7.46), (0.03, 7.72)], -0.15)
    tratti = [(-XP + 0.24, XP - 0.24, 0.19)] + [tra(s, XP - 0.30, XP + 0.30) + (0.35,) for s in LAT] + [tra(s, XP + 0.30, XP + 0.45) + (0.21,) for s in LAT]
    for a, b, d in tratti:
        denti(PI, a, b, 7.475, 7.565, d - 0.01, d + 0.05, 0.095)
        ovoli(RI, a, b, 7.585, 7.725, d + 0.02, 0.135, 0.075)
    corsa(PI, pl, [(0.10, 7.715), (0.28, 7.745), (0.30, 7.75), (0.30, 7.83), (0.33, 7.85), (0.37, 7.90), (0.39, 7.95), (0.0, 8.0)], -0.2)
    coronamento(D)


def voluta_angelo(D, x):
    """piedistallo a doppio giro di volute, col cherubino in alto e il grappolo in basso."""
    d0, d = 0.02, 0.36
    box(PI, x - 0.42, x + 0.42, 7.96, 8.05, d0, d + 0.03)
    prisma(PI, [(x - 0.27, 8.04), (x + 0.27, 8.04), (x + 0.20, 8.26), (x + 0.22, 8.46), (x + 0.16, 8.70), (x + 0.24, 8.94), (x - 0.24, 8.94), (x - 0.16, 8.70), (x - 0.22, 8.46), (x - 0.20, 8.26)], d0, d - 0.10)
    for s in LAT:
        giu = curva([(0.24, 8.36), (0.27, 8.43), (0.36, 8.44), (0.41, 8.34), (0.38, 8.24), (0.29, 8.16), (0.28, 8.07)], 4)
        nastro(RI, [(x + s * a, z) for a, z in giu], 0.075, d0, d)
        chiocciola(RI, x + s * 0.27, 8.35, 0.085, d0, d + 0.01, s, 1.3, 0.40)
        su = curva([(0.36, 8.86), (0.30, 8.76), (0.20, 8.70), (0.18, 8.60), (0.26, 8.52), (0.34, 8.55)], 4)
        nastro(RI, [(x + s * a, z) for a, z in su], [0.10 - 0.035 * i / len(su) for i in range(len(su))], d0, d - 0.01)
        ball(RI, x + s * 0.34, 8.58, d - 0.13, 0.055, 6)
        chiocciola(RI, x + s * 0.30, 8.90, 0.125, d0, d + 0.03, s, 1.6, 0.34)
        prisma(RI, cerchio(x + s * 0.30, 8.90, 0.105, 10), d0, d - 0.02)
    raggiera(RI, x, 8.36, 0.05, 9, 0.15, d - 0.08, 0.08, -0.5, math.pi + 0.5)
    posa(RI, D["uva"], x, 8.36, d - 0.09, 0.62)
    posa(RI, D["cherubino"], x, 8.93, d + 0.01, 1.0)
    lastra(PI, oriz([(x - 0.38, d0), (x + 0.38, d0), (x + 0.38, d + 0.06), (x + 0.20, d), (x - 0.20, d), (x - 0.38, d + 0.06)]), 9.06, 9.12)
    box(PI, x - 0.27, x + 0.27, 9.10, 9.20, d0, d - 0.02)
    lontana(RI, [(x - 0.38, 8.0), (x + 0.38, 8.0), (x + 0.38, 8.4), (x + 0.18, 8.62), (x + 0.38, 8.85), (x + 0.38, 9.12), (x - 0.38, 9.12), (x - 0.38, 8.85), (x - 0.18, 8.62), (x - 0.38, 8.4)], 0.0, d)


def coronamento(D):
    for s, m in ((-1, "angelo_s"), (1, "angelo_d")):
        voluta_angelo(D, s * 1.88)
        posa(RI, D[m], s * 1.88, 9.18, 0.20, 0.75)
        lontana(RI, [(s * 1.88 + a, z) for a, z in ((-0.17, 9.18), (0.17, 9.18), (0.27, 9.55), (0.27, 10.1), (0.10, 10.45), (-0.10, 10.45), (-0.27, 10.1), (-0.27, 9.55))], 0.05, 0.28)
    d0, d = 0.0, 0.34
    # vasca a gola con la fascia di foglie e il fiore
    corsa(PI, scatola(-1.22, 1.22, d + 0.02), [(0.0, 7.96), (0.0, 8.03), (-0.05, 8.06), (-0.12, 8.12), (-0.13, 8.18), (-0.08, 8.25), (0.0, 8.28), (0.0, 8.33), (-0.03, 8.35), (-0.03, 8.44), (-0.08, 8.46)], -0.25)
    for s in LAT:
        for k in range(5):
            foglie(RI, [(s * (0.27 + 0.17 * k), 8.155 + e, math.pi / 2 - s * (math.pi / 2 - a)) for e, a in ((0.035, 0.42), (-0.035, -0.42), (0.0, 0.0))], 0.060, 0.17, d - 0.10, 0.055)
    raggiera(RI, 0.0, 8.15, 0.06, 10, 0.17, d - 0.07, 0.09)
    raggiera(RI, 0.0, 8.15, 0.03, 7, 0.09, d - 0.0, 0.05, 0.2, 0.2 + 2 * math.pi)
    # il timpano mosso: pannello, due nastri a esse e le C di fianco
    prisma(PI, [(-0.52, 8.42), (0.52, 8.42), (0.34, 8.75), (0.30, 9.05), (0.44, 9.26), (-0.44, 9.26), (-0.30, 9.05), (-0.34, 8.75)], d0, d - 0.16)
    for s in LAT:
        S = lambda q: [(s * a, b) for a, b in curva(q, 5)]
        q = S([(0.36, 9.27), (0.25, 9.16), (0.19, 8.98), (0.21, 8.78), (0.32, 8.60), (0.42, 8.46)])                       # nastro di dentro
        nastro(RI, q, [0.085 + 0.05 * math.sin(math.pi * i / len(q)) for i in range(len(q))], d0, d + 0.02)
        ball(RI, s * 0.38, 9.26, d - 0.08, 0.075, 7)
        q = S([(0.66, 9.22), (0.52, 9.24), (0.42, 9.10), (0.38, 8.88), (0.44, 8.66), (0.60, 8.50), (0.78, 8.47), (0.86, 8.58)])      # nastro di fuori
        nastro(RI, q, [0.10 + 0.04 * math.sin(math.pi * i / len(q)) for i in range(len(q))], d0, d - 0.01)
        chiocciola(RI, s * 0.61, 9.08, 0.145, d0, d + 0.04, s, 1.6, 0.36)
        prisma(RI, cerchio(s * 0.61, 9.08, 0.12, 10), d0, d - 0.03)
        chiocciola(RI, s * 0.76, 8.62, 0.10, d0, d + 0.01, s, 1.2, 0.42)
        foglie(RI, [(s * (0.335 + 0.012 * k), 9.12 - 0.085 * k, -math.pi / 2 - s * 0.45) for k in range(6)], 0.085, 0.15, d - 0.05, 0.05)
        foglie(RI, [(s * 0.62, 9.20, math.pi / 2 - s * a) for a in (-0.4, 0.3, 1.0)], 0.09, 0.16, d - 0.02, 0.06)
        q = S([(0.84, 8.85), (0.90, 8.93), (1.02, 8.90), (1.08, 8.76), (1.04, 8.58), (1.06, 8.45), (1.16, 8.44)])           # la C di lato
        nastro(RI, q, [0.13 - 0.05 * i / len(q) for i in range(len(q))], d0, d - 0.02)
        ball(RI, s * 0.84, 8.86, d - 0.11, 0.07, 7)
        chiocciola(RI, s * 1.09, 8.47, 0.085, d0, d + 0.01, s, 1.2, 0.42)
        q = S([(1.16, 8.98), (1.22, 8.80), (1.22, 8.60), (1.18, 8.45)])
        nastro(RI, q, 0.075, d0, d - 0.05)
        foglie(RI, [(s * 1.12, 8.88, math.pi / 2 - s * a) for a in (-0.9, -0.2, 0.5, 1.2)], 0.09, 0.18, d - 0.09, 0.06)
        foglie(RI, [(s * 0.56, 8.72, math.pi / 2 - s * a) for a in (0.9, 1.5, 2.1)], 0.08, 0.15, d - 0.12, 0.05)
        chiocciola(RI, s * 1.36, 8.56, 0.085, 0.0, 0.20, -s, 1.3, 0.40)
        nastro(RI, S([(1.42, 8.50), (1.36, 8.44), (1.28, 8.40), (1.22, 8.36)]), 0.09, 0.0, 0.20)
    raggiera(RI, 0.0, 9.20, 0.05, 9, 0.16, d - 0.06, 0.09)
    raggiera(RI, 0.0, 8.98, 0.04, 7, 0.10, d - 0.10, 0.07)
    posa(RI, D["uva"], 0.0, 8.92, d - 0.13, 0.85)
    lontana(RI, [(-1.20, 8.0), (1.20, 8.0), (1.20, 8.9), (0.90, 8.95), (0.72, 8.62), (0.70, 9.2), (0.45, 9.3), (-0.45, 9.3), (-0.70, 9.2), (-0.72, 8.62), (-0.90, 8.95), (-1.20, 8.9)], 0.0, d - 0.06)


# ---- balaustra e fastigio ----------------------------------------------------------------------------------------------------------
DB0, DB1 = -0.30, 0.06                                     # spessore della balaustra


def balaustro(x):
    """balaustrino piatto: dado col riquadro, pancia traforata, collo e capitello."""
    a, b = DB0 + 0.05, DB1 - 0.03
    box(RI, x - 0.155, x + 0.155, 22.60, 22.84, a, b)
    solido(RI, rett(x - 0.09, x + 0.09, 22.66, 22.78), [], b, b + 0.025)
    mezzo = [(0.060, 23.32), (0.055, 23.20), (0.085, 23.10), (0.135, 22.98), (0.155, 22.90), (0.140, 22.83)]
    prisma(RI, [(x + q, z) for q, z in mezzo] + [(x - q, z) for q, z in mezzo[::-1]], a, b)
    box(RI, x - 0.125, x + 0.125, 23.27, 23.38, a - 0.01, b + 0.01)
    foglie(RI, [(x, 23.02, -math.pi / 2)], 0.13, 0.16, b, 0.03)


def pinnacolo_fiamma(x, d, z):
    """finale degli angoli: dado, bocciolo di foglie e fiamma."""
    box(PI, x - 0.22, x + 0.22, z, z + 0.30, d - 0.22, d + 0.22)
    z += 0.18
    lathe(RI, x, d, z + 0.12, [(0, 0.12), (0.05, 0.13), (0.14, 0.20), (0.26, 0.21), (0.38, 0.15), (0.50, 0.09), (0.56, 0.11), (0.66, 0.14), (0.76, 0.11), (0.88, 0.04), (0.95, 0.01)], 1.0, 8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        with faccia(x, d, math.cos(a), math.sin(a)):
            foglie(RI, [(0.0, z + 0.22, math.pi / 2)], 0.15, 0.30, 0.17, 0.08)
            if k % 2:
                foglie(RI, [(0.0, z + 0.68, math.pi / 2)], 0.10, 0.20, 0.11, 0.06)
    lontano_tornito(RI, x, d, [(z - 0.18, 0.24), (z + 0.36, 0.23), (z + 0.62, 0.09), (z + 0.78, 0.14), (z + 1.07, 0.02)], 5)


def urna(x, d, z):
    """finale dei pilastrini di mezzo: collo di foglie, vaso a spicchi, corona di riccioli e pigna."""
    lathe(PI, x, d, z, [(0, 0.27), (0.18, 0.27)], 1.0, 4)
    z += 0.17
    q, n = [(0.0, 0.27, 0), (0.08, 0.27, 0), (0.14, 0.17, 0), (0.22, 0.20, 0.10), (0.30, 0.33, 0.13), (0.40, 0.395, 0.13), (0.50, 0.395, 0.13), (0.62, 0.34, 0.13), (0.74, 0.25, 0.10), (0.82, 0.21, 0)], 40
    v = [kit.P(x + r_ * (1 - o + o * abs(math.cos(5 * a))) * math.cos(a), z + h, d + r_ * (1 - o + o * abs(math.cos(5 * a))) * math.sin(a)) for h, r_, o in q for a in (2 * math.pi * k / n for k in range(n))]
    kit.add(RI, v, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(q) - 1) for k in range(n)] + [list(range(n))[::-1], [(len(q) - 1) * n + k for k in range(n)]])
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        with faccia(x, d, math.cos(a), math.sin(a)):
            chiocciola(RI, 0.0, z + 0.88, 0.085, 0.13, 0.27, 1 if k % 2 else -1, 1.1, 0.5)
            prisma(RI, cerchio(0.0, z + 0.88, 0.065, 8), 0.05, 0.24)
    lathe(RI, x, d, z + 0.80, [(0, 0.20), (0.12, 0.17), (0.22, 0.09), (0.36, 0.07), (0.42, 0.11), (0.50, 0.135), (0.58, 0.11), (0.66, 0.05), (0.72, 0.01)], 1.0, 8)
    lontano_tornito(RI, x, d, [(z - 0.17, 0.27), (z + 0.2, 0.18), (z + 0.46, 0.41), (z + 0.92, 0.24), (z + 1.12, 0.08), (z + 1.30, 0.14), (z + 1.52, 0.02)], 6)


def pilastrino_angolo(s):
    x, d = s * 6.66, 0.10
    for w, e in ((0.63, 0.0), (0.31, 0.09)):               # corpo largo e la parte di mezzo che sporge
        a, b = x - w, x + w
        box(PI, a, b, 22.15, 23.56, d - 0.62, d + e)
        pl = [(a, d - 0.60), (a, d + e), (b, d + e), (b, d - 0.60)]
        corsa(PI, pl, [(0.0, 23.44), (0.03, 23.47), (0.04, 23.52), (0.10, 23.58), (0.12, 23.62), (0.12, 23.72), (0.0, 23.76)], -0.3)
    box(PI, x - 0.5, x + 0.5, 23.55, 23.76, d - 0.6, d)
    anello(PI, rett(x - 0.205, x + 0.205, 22.84, 23.36), rett(x - 0.27, x + 0.27, 22.78, 23.42), [(0, d + 0.08), (0, d + 0.10), (0.4, d + 0.125), (1, d + 0.11), (1, d + 0.08)])
    for q in LAT:                                          # riquadri stretti coi bottoni quadrati
        c = x + q * 0.47
        anello(PI, rett(c - 0.055, c + 0.055, 22.83, 23.34), rett(c - 0.10, c + 0.10, 22.78, 23.39), [(0, d - 0.01), (0, d + 0.010), (0.5, d + 0.03), (1, d + 0.02), (1, d - 0.01)])
        for k in range(5):
            box(RI, c - 0.035, c + 0.035, 22.85 + 0.095 * k, 22.92 + 0.095 * k, d - 0.01, d + 0.025)
        sg = q                                             # mensola a esse di fianco
        e = [(x + sg * a, z) for a, z in curva([(0.76, 23.26), (0.70, 23.10), (0.75, 22.96), (0.84, 22.80), (0.78, 22.62)], 4)]
        nastro(RI, e, [0.10, 0.10, 0.10, 0.11, 0.11, 0.12, 0.12, 0.13, 0.14, 0.15, 0.15, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10][:len(e)], d - 0.35, d - 0.02)
        chiocciola(RI, x + sg * 0.74, 23.28, 0.105, d - 0.35, d + 0.01, sg, 1.5, 0.38)
        prisma(RI, cerchio(x + sg * 0.74, 23.28, 0.085, 8), d - 0.33, d - 0.03)
        chiocciola(RI, x + sg * 0.76, 22.72, 0.145, d - 0.35, d + 0.01, sg, 1.6, 0.36)
        prisma(RI, cerchio(x + sg * 0.76, 22.72, 0.12, 10), d - 0.33, d - 0.03)
    if s > 0:                                              # la firma dell'architetto
        for testo, z, h in (("M. ANG.", 23.22, 0.080), ("DE GIOVE", 23.08, 0.080), ("F.", 22.92, 0.085)):
            scritta(testo, x, z, h, d + 0.09, OM, 0.42)
    pinnacolo_fiamma(x, d - 0.30, 23.74)


def pilastrino_mezzo(s):
    x, d = s * XI, 0.10
    box(PI, x - 0.30, x + 0.30, 22.15, 23.45, d - 0.55, d)
    pl = [(x - 0.30, d - 0.5), (x - 0.30, d), (x + 0.30, d), (x + 0.30, d - 0.5)]
    corsa(PI, pl, [(0.0, 23.24), (0.02, 23.27), (0.05, 23.30), (0.05, 23.40), (0.09, 23.45), (0.10, 23.54), (0.0, 23.58)], -0.3)
    raggiera(RI, x, 23.10, 0.04, 6, 0.09, d, 0.03)
    c = x + s * 0.24                                       # il grande ricciolo verso la balaustra
    chiocciola(RI, c, 22.90, 0.235, d - 0.42, d + 0.09, s, 1.8, 0.32)
    prisma(RI, cerchio(c, 22.90, 0.20, 14), d - 0.40, d + 0.04)
    chiocciola(RI, x + s * 0.30, 23.42, 0.10, d - 0.40, d + 0.05, s, 1.2, 0.42)
    for q in LAT:
        foglie(RI, [(x + q * 0.10, 23.44, math.pi / 2 - q * 0.5)], 0.14, 0.26, d + 0.02, 0.06)
    # mezza lesena contro la balaustra
    y0, y1 = tra(s, 2.98, 3.24)
    box(PI, y0, y1, 22.15, 23.38, DB0, DB1 + 0.02)
    anello(PI, rett(y0 + 0.07, y1 - 0.07, 22.80, 23.26), rett(y0 + 0.02, y1 - 0.02, 22.74, 23.32), [(0, DB1), (0, DB1 + 0.03), (1, DB1 + 0.045), (1, DB1)])
    urna(x, d - 0.27, 23.56)


CURVA = [(2.26, 23.12), (2.05, 23.03), (1.82, 23.02), (1.60, 23.05), (1.40, 23.14), (1.20, 23.32), (1.02, 23.57), (0.86, 23.84), (0.72, 24.08), (0.60, 24.30), (0.53, 24.52)]


def fastigio(D):
    # muretto color intonaco sotto la balaustra
    for s in LAT:
        x0, x1 = tra(s, 2.80, 6.05)
        box(PE, x0, x1, 22.15, 22.60, DB0 - 0.02, DB1)
        box(PI, x0, x1, 23.36, 23.62, DB0 - 0.03, DB1 + 0.02)
        corsa(PI, [(x0, DB1), (x1, DB1)], [(0.02, 23.38), (0.05, 23.42), (0.05, 23.48), (0.09, 23.53), (0.09, 23.60), (0.0, 23.63)], -0.2)
        for k in range(6):
            balaustro(s * (3.63 + 0.405 * k))
        for a, q in ((3.36, 1), (5.92, -1)):               # riccioletti ai due capi
            for z, r in ((22.74, 0.09), (23.22, 0.07)):
                chiocciola(RI, s * a, z, r, DB0 + 0.06, DB1 - 0.02, s * q, 1.2, 0.42)
        pilastrino_angolo(s)
        pilastrino_mezzo(s)
    # timpano mosso
    d0, d = -0.34, 0.03
    linea = curva(CURVA, 3)
    prisma(PE, [(-2.35, 22.15), (2.35, 22.15)] + linea + [(0.42, 24.9), (-0.42, 24.9)] + [(-x, z) for x, z in linea[::-1]], d0, d)
    for s in LAT:
        q = [(s * x, z) for x, z in linea]
        nastro(PI, [(x, z - 0.02) for x, z in q], 0.13, d0 - 0.03, d + 0.10)
        nastro(PI, [(x - s * 0.045, z - 0.10) for x, z in q], 0.06, d, d + 0.05)
        for x, z, r in ((0.76, 24.15, 0.145), (1.21, 23.53, 0.125), (1.69, 23.21, 0.105)):       # gattoni
            chiocciola(RI, s * x, z, r, d0 + 0.05, d + 0.06, s, 1.3, 0.42)
            prisma(RI, cerchio(s * x, z, r * 0.8, 10), d0 + 0.07, d + 0.02)
            prisma(RI, [(s * (x - r * 1.0), z - r * 1.7), (s * (x + r * 0.5), z - r * 1.5), (s * (x + r * 0.6), z - r * 0.3), (s * (x - r * 0.7), z - r * 0.2)], d0 + 0.07, d + 0.01)
    posa(RI, D["cespo"], 0.0, 24.38, d - 0.02, 0.95, kz=0.98)
    prisma(PI, [(-0.40, 24.4), (0.40, 24.4), (0.33, 25.24), (-0.33, 25.24)], d0, d + 0.02)
    dm = (d0 + d) / 2
    lathe(PI, 0, dm, 25.18, [(0, 0.29), (0.05, 0.31), (0.18, 0.30), (0.32, 0.245), (0.44, 0.15), (0.52, 0.05), (0.54, 0.02)], 1.0, 12)
    lontana(RI, [(-0.5, 24.35), (0.5, 24.35), (0.40, 25.22), (-0.40, 25.22)], d0, d + 0.10)
    # lapide col D.O.M.
    prisma(AZ, rett(-0.38, 0.38, 23.34, 23.70), d - 0.02, d + 0.05)
    q = [(0.62, 23.08), (0.60, 23.24), (0.46, 23.30), (0.40, 23.38), (0, 23.38)]
    q = [(0, 22.74), (0.30, 22.76), (0.42, 22.86), (0.58, 22.92)] + q
    prisma(AZ, q[:-1] + [(-x, z) for x, z in q[::-1] if x], d - 0.02, d + 0.045)
    scritta("D.O.M.", 0.0, 23.46, 0.14, d + 0.045, OM, 0.6)
    for k in range(4):
        box(OM, -0.44 + 0.03 * (k % 2), 0.44 - 0.04 * (k % 3), 23.22 - 0.095 * k, 23.235 - 0.095 * k, d + 0.03, d + 0.05)
    # croce di ferro a doppio filo
    zc = 26.80
    for e in (-0.045, 0.045):
        tube(FE, (e, 25.86, dm), (e, 27.40, dm), 0.016, seg=4)
        tube(FE, (-0.66, zc + e, dm), (0.66, zc + e, dm), 0.016, seg=4)
    tube(FE, (0, 25.66, dm), (0, 25.92, dm), 0.045, seg=6)
    for x, z in ((0, 27.55), (0.82, zc), (-0.82, zc)):
        r = [(x + 0.155 * a, z + 0.155 * b) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        for p, q in zip(r, r[1:] + r[:1]):
            tube(FE, (p[0], p[1], dm), (q[0], q[1], dm), 0.016, seg=4)
    lontana(FE, rett(-0.05, 0.05, 25.6, 27.7), dm - 0.04, dm + 0.04, False)
    lontana(FE, rett(-0.95, 0.95, zc - 0.05, zc + 0.05), dm - 0.04, dm + 0.04, False)


# ---- il corpo della chiesa ------------------------------------------------------------------------------------------------------------
NAVE = [(-7.70, -1.2), (7.70, -1.2), (7.70, -22.2), (-7.70, -22.2)]
CROCE = [(-15.10, -22.0), (14.25, -22.0), (14.25, -35.9), (-15.10, -35.9)]
ZT = 19.0


def bordo(mat, pl, z, alto=0.22, spesso=0.30, cor=PI):
    """parapetto basso con la cornicetta, tutto attorno a una pianta."""
    q = oriz(pl)
    dentro, n = scultura.allarga(q, -spesso), len(q)
    v = [kit.P(x, h, d) for g, h in ((q, z - 0.3), (q, z + alto), (dentro, z + alto), (dentro, z - 0.3)) for x, d in g]
    kit.add(mat, v, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(3) for i in range(n)])
    if cor:
        sg.anello_pianta(cor, q, [(0.0, z - 0.32), (0.05, z - 0.28), (0.12, z - 0.18), (0.16, z - 0.10), (0.16, z), (0.0, z + 0.06)], -0.25)


def volta(x0, x1, d0, d1, z, alto):
    """terrazza di chianche: il dorso basso della volta a stella che affiora nel tetto."""
    cx, cd = (x0 + x1) / 2, (d0 + d1) / 2
    ax, ad = (x1 - x0) / 2, (d1 - d0) / 2
    bordo_ = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    v = [kit.P(cx + ax * a, z, cd + ad * b) for a, b in bordo_] + [kit.P(cx + 0.62 * ax * a, z + alto * (0.75 if a * b == 0 else 0.45), cd + 0.62 * ad * b) for a, b in bordo_] + [kit.P(cx, z + alto, cd)]
    kit.add(TZ, v, [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] + [[8 + i, 8 + (i + 1) % 8, 16] for i in range(8)])


class muro_di:
    """piano di lavoro sul muro lungo di fianco: s = 1 mezzogiorno, ascisse dalla facciata verso il fondo (s = 1) o al contrario."""

    def __new__(cls, x, s):
        return faccia(x, 0.0, 0.0, -s)


def lunetta(c, w=1.15, z0=14.7, zs=15.9):
    return [(c - w * 0.98, z0 + 0.55), (c - w * 0.35, z0), (c + w * 0.35, z0), (c + w * 0.98, z0 + 0.55)] + giro(c, zs, w, 0, 180, 12)


def finestrina(c, z0, z1, w, d=0.0, arco=False):
    """finestra semplice a filo di muro: telaio scuro, vetro e un davanzale."""
    box(BU, c - w, c + w, z0, z1, d - 0.05, d + 0.012)
    box(VE, c - w + 0.06, c + w - 0.06, z0 + 0.06, z1 - 0.06, d - 0.05, d + 0.022)
    for x in (c - w / 3, c + w / 3):
        box(FE, x - 0.015, x + 0.015, z0, z1, d, d + 0.05)
    for z in np.linspace(z0, z1, 5)[1:-1]:
        box(FE, c - w, c + w, z - 0.015, z + 0.015, d, d + 0.045)
    box(PI, c - w - 0.12, c + w + 0.12, z0 - 0.12, z0, d - 0.05, d + 0.08)


def corpo():
    # navata: muri lisci con due finestre a lunetta, fonde, per lato
    for s in LAT:
        with muro_di(s * 7.70, s):
            c = [s * 6.6, s * 14.6]
            a, b = tra(s, 1.0, 22.2)
            solido(FI if s > 0 else TU, rett(a, b, -0.3, ZT), [(lunetta(q), None) for q in sorted(c)], -0.95, 0.0)
            for q in c:
                prisma(VE, lunetta(q), -0.95, -0.86)
                for x in (-0.38, 0.38):
                    box(PI, q + x - 0.05, q + x + 0.05, 14.7, 17.0, -0.87, -0.78)
                box(PI, q - 1.1, q + 1.1, 15.84, 15.94, -0.87, -0.78)
            for x in (s * 1.9, s * 10.6):                  # pluviali
                tube(FE, (x, 0.0, 0.08), (x, 18.7, 0.08), 0.055, seg=6)
                box(FE, x - 0.13, x + 0.13, 18.55, 18.85, 0.0, 0.20)
            box(FI if s > 0 else TU, *tra(s, 0.9, 1.7), -0.3, ZT, -0.1, 0.10)
            box(PI, *tra(s, 1.0, 22.0), 12.95, 13.05, -0.05, 0.05)
    lastra(FI, oriz([(-6.80, -1.2), (6.80, -1.2), (6.80, -22.3), (-6.80, -22.3)]), 0.0, ZT)
    lastra(TZ, oriz(scultura.allarga(oriz(NAVE), -0.05)), ZT - 0.05, ZT + 0.03)
    bordo(FI, NAVE, ZT)
    for d0, d1 in ((-1.4, -11.8), (-11.8, -22.0)):
        volta(-7.2, 7.2, d1, d0, ZT + 0.02, 0.42)
    # croce
    lastra(TU, oriz(CROCE), -0.3, ZT + 0.02)
    lastra(TZ, oriz(scultura.allarga(oriz(CROCE), -0.05)), ZT - 0.05, ZT + 0.05)
    bordo(TU, CROCE, ZT, 0.30)
    for x0, x1 in ((-14.7, -7.5), (-7.5, 7.0), (7.0, 13.9)):
        volta(x0, x1, -35.4, -22.4, ZT + 0.04, 0.42)
    q = [(13.4, -22.0), (14.27, -22.0), (14.27, -35.9), (13.4, -35.9)]           # la testata di mezzogiorno è intonacata
    lastra(FI, oriz([(14.2, -21.98), (14.29, -21.98), (14.29, -35.92), (14.2, -35.92)]), -0.3, ZT - 0.3)
    with faccia(0.0, -22.0, 1.0, 0.0):
        for x, z0, z1, w in ((11.2, 13.4, 15.6, 0.75), (11.2, 7.6, 8.9, 0.42), (-11.4, 13.4, 15.6, 0.75)):
            finestrina(x, z0, z1, w)
        for x in (7.95, -7.95):
            tube(FE, (x, 0.0, 0.08), (x, 18.7, 0.08), 0.055, seg=6)
    with muro_di(14.29, 1):
        finestrina(29.6, 14.2, 16.4, 0.80)
        finestrina(27.2, 11.6, 12.4, 0.40)
    # coro e sagrestie dietro
    for pl, z, m in (([(-15.50, -35.8), (1.20, -35.8), (1.20, -45.9), (-15.50, -45.9)], 17.0, TU), ([(1.20, -35.8), (13.35, -35.8), (13.35, -45.9), (1.20, -45.9)], 16.3, TU)):
        lastra(m, oriz(pl), -0.3, z)
        lastra(TZ, oriz(scultura.allarga(oriz(pl), -0.05)), z - 0.05, z + 0.03)
        bordo(m, pl, z)
    volta(-15.0, -4.5, -45.5, -36.2, 17.02, 0.35)
    volta(-4.5, 0.8, -45.5, -36.2, 17.02, 0.30)
    # case basse della sagrestia sulla via, bianche
    for pl, z in (([(13.3, -31.6), (20.25, -31.6), (20.25, -39.7), (13.3, -39.7)], 9.8), ([(13.3, -39.7), (20.25, -39.7), (20.25, -45.0), (13.3, -45.0)], 9.5)):
        lastra(BI, oriz(pl), -0.3, z)
        lastra(TZ, oriz(scultura.allarga(oriz(pl), -0.05)), z - 0.05, z + 0.03)
        bordo(BI, pl, z, 0.45, 0.28, PI)
    with muro_di(20.25, 1):
        for x, z0, z1, w in ((33.6, 5.6, 7.1, 0.50), (36.8, 5.6, 7.1, 0.50), (41.4, 5.6, 7.1, 0.50), (43.6, 5.6, 7.1, 0.45), (33.6, 1.9, 2.9, 0.45), (38.6, 1.9, 2.9, 0.45), (43.4, 1.9, 2.9, 0.45)):
            finestrina(x, z0, z1, w)
        box(PI, 35.45, 36.95, -0.2, 2.95, -0.05, 0.07)
        box(PO, 35.62, 36.78, 0.0, 2.75, -0.05, 0.09)
        box(BU, 36.19, 36.21, 0.0, 2.75, 0.0, 0.10)
        box(PI, 31.6, 45.0, -0.3, 0.75, -0.05, 0.05)
    # scala alta e stretta contro la testata
    pl = [(14.2, -22.7), (19.75, -22.7), (19.75, -24.3), (14.2, -24.3)]
    lastra(TU, oriz(pl), -0.3, 9.8)
    bordo(TU, pl, 9.8, 0.3, 0.25)
    with muro_di(19.75, 1):
        finestrina(23.5, 6.2, 7.0, 0.28)


def campanile():
    """vela sul muro di levante del braccio di mezzogiorno: due archi con le campane e la torretta della scala accanto."""
    d, x0, x1 = -35.5, 8.6, 13.4
    c, z0 = (x0 + x1) / 2, ZT
    with faccia(0.0, d, 1.0, 0.0):
        archi = [cb.tondo(c + s * 1.02, 0.62, z0 + 0.95, z0 + 2.35, 10) for s in LAT]
        solido(FI, [(x0, z0 - 0.2), (x1, z0 - 0.2), (x1, z0 + 3.35), (x0, z0 + 3.35)], [(a, None) for a in archi], -0.85, 0.0)
        prisma(FI, [(x0 + 0.1, z0 + 3.5), (x1 - 0.1, z0 + 3.5), (c + 0.9, z0 + 4.0), (c, z0 + 4.75), (c - 0.9, z0 + 4.0)], -0.75, -0.10)
        with faccia(c, -0.425, 1.0, 0.0):
            for dd in (1,):
                pl = [(-2.4, -0.42), (-2.4, 0.42), (2.4, 0.42), (2.4, -0.42), (-2.4, -0.42)]
                m = [(0.0, -0.42)] + pl[:4] + [(0.0, -0.42)]
                corsa(PI, m, [(0.0, z0 + 3.28), (0.06, z0 + 3.32), (0.16, z0 + 3.42), (0.18, z0 + 3.52), (0.0, z0 + 3.58)], -0.3)
                corsa(PI, m, [(0.0, z0 + 0.72), (0.06, z0 + 0.76), (0.08, z0 + 0.86), (0.0, z0 + 0.92)], -0.3)
        for s in LAT:
            for x, z, r in ((c + s * 2.05, z0 + 3.55, 0.17),):
                lathe(PI, x, -0.42, z, [(0, r), (0.12, r), (0.16, r * 0.6), (0.34, r * 1.1), (0.50, r * 0.7), (0.62, 0.02)], 1.0, 8)
        lathe(PI, c, -0.42, z0 + 4.66, [(0, 0.16), (0.10, 0.17), (0.20, 0.10), (0.34, 0.16), (0.48, 0.02)], 1.0, 8)
        tube(FE, (c, z0 + 5.05, -0.42), (c, z0 + 5.95, -0.42), 0.022, seg=4)
        tube(FE, (c - 0.26, z0 + 5.62, -0.42), (c + 0.26, z0 + 5.62, -0.42), 0.022, seg=4)
        camp = [(0.0, 0.50), (0.05, 0.50), (0.12, 0.43), (0.30, 0.33), (0.55, 0.28), (0.70, 0.24), (0.78, 0.13), (0.80, 0.02)]
        for x, z, k in ((c - 1.02, z0 + 1.45, 1.05), (c + 1.02, z0 + 1.15, 0.80), (c + 1.02, z0 + 2.12, 0.55)):
            lathe(BR, x, -0.42, z, [(h * k, r * k) for h, r in camp], 1.0, 12)
            tube(FE, (x - 0.63, z + 0.86 * k, -0.42), (x + 0.63, z + 0.86 * k, -0.42), 0.055 * k + 0.02, seg=6)
            tube(FE, (x, z - 0.10 * k, -0.42), (x, z + 0.4 * k, -0.42), 0.035, seg=5)
    lastra(FI, oriz([(3.0, -34.2), (6.4, -34.2), (6.4, -36.2), (3.0, -36.2)]), ZT - 0.2, ZT + 2.3)
    bordo(FI, [(3.0, -34.2), (6.4, -34.2), (6.4, -36.2), (3.0, -36.2)], ZT + 2.3, 0.12, 0.2)
    with faccia(0.0, -34.2, 1.0, 0.0):
        box(PO, 4.3, 5.1, ZT + 0.3, ZT + 2.0, -0.05, 0.03)


# ---- scalinata e arredi ----------------------------------------------------------------------------------------------------------------
N_GR = 8


def gradino(k):
    """pianta del gradino k (0 = il più basso): largo in basso, con gli angoli tagliati a sbieco."""
    w, d = 7.30 - 0.345 * k, 2.92 - 0.28 * k
    c = 1.55 - 0.16 * k
    q = curva([(w, -0.1), (w - 0.02, max(0.35, d - c * 1.15)), (w - c * 0.45, d - c * 0.45), (w - c, d - 0.03), (w - c * 1.35, d)], 2)
    return oriz([(x, a) for x, a in q] + [(-x, a) for x, a in q[::-1]])


def scalinata():
    h = ZP / N_GR
    for k in range(N_GR):
        q = gradino(k)
        lastra(GR, q, -0.30 if k == 0 else h * k - 0.02, h * (k + 1) - 0.04)
        lastra(PD, scultura.allarga(q, 0.018), h * (k + 1) - 0.04, h * (k + 1))
    box(PD, -1.45, 1.45, 1.0, ZP, -1.35, 0.1)
    n = 22                                                 # bordo del primo gradino a strisce
    for i in range(n):
        x0 = -5.05 + 10.1 * i / n
        box(GI if i % 2 else NE, x0, x0 + 10.1 / n, 0.005, h - 0.045, 2.90, 2.928)
    for s in LAT:
        for x, z, d in ((3.52, ZP, 0.78), (6.10, 2 * h, 2.02)):                # paracarri bianchi e corrimano
            lathe(BI, s * x, d, z - 0.02, [(0, 0.155), (0.16, 0.155), (0.19, 0.135), (0.98, 0.125), (1.0, 0.14), (1.05, 0.14), (1.07, 0.125), (1.15, 0.11), (1.20, 0.06), (1.21, 0.0)], 1.0, 12)
        tube(FE, (s * 3.60, ZP + 0.98, 0.84), (s * 6.02, 2 * h + 0.98, 1.97), 0.026, seg=6)
        x, d, z = s * 5.36, 0.52, 6 * h                    # vaso con la yucca
        lathe(VA, x, d, z, [(0, 0.20), (0.05, 0.22), (0.30, 0.27), (0.32, 0.30), (0.38, 0.30), (0.38, 0.25), (0.33, 0.24)], 1.0, 12)
        ceppi = ((0.0, 0.0, 0.62, 0.62), (0.03, 0.02, 1.45, 0.60))
        for ex, ed, alto, r in ceppi:
            tube(VA, (x + ex, z + 0.30, d + ed), (x + ex * 2, z + alto, d + ed), 0.045, 0.035, seg=6)
            for j in range(56):
                a, e = 2 * math.pi * caso.random(), caso.uniform(-0.35, 1.45)
                l = r * caso.uniform(0.75, 1.1)
                p = (x + ex * 2, z + alto, d + ed)
                m = (p[0] + 0.6 * l * math.cos(a) * math.cos(e), p[1] + 0.65 * l * math.sin(e), p[2] + 0.6 * l * math.sin(a) * math.cos(e))
                q = (p[0] + l * math.cos(a) * math.cos(e), p[1] + l * math.sin(e) - 0.05, p[2] + l * math.sin(a) * math.cos(e))
                sg.foglia(p, m, 0.034)
                sg.foglia(m, q, 0.032)
        lontano_tornito(FO, x, d, [(z + 0.35, 0.08), (z + 0.55, 0.36), (z + 0.80, 0.34), (z + 1.02, 0.07), (z + 1.12, 0.07), (z + 1.36, 0.33), (z + 1.62, 0.31), (z + 1.90, 0.05)], 6)
    # leggio, lapidi
    x, d = 3.05, 0.62
    tube(FE, (x, ZP - 0.02, d), (x, ZP + 0.92, d), 0.032, seg=6)
    lathe(FE, x, d, ZP, [(0, 0.17), (0.03, 0.16), (0.05, 0.05)], 1.0, 8)
    v = [kit.P(x + a, ZP + 0.86 + 0.17 * b, d + 0.10 - 0.18 * b) for a, b in ((-0.26, 0), (0.26, 0), (0.26, 1), (-0.26, 1))]
    for mat, e in ((FE, 0.0), (BI, 0.012)):
        v = [kit.P(x + a * (1 - 6 * e), ZP + 0.86 + 0.17 * b + e, d + 0.10 - 0.18 * b + e) for a, b in ((-0.26, 0), (0.26, 0), (0.26, 1), (-0.26, 1))]
        w = [(p[0], p[1], p[2] - 0.03) for p in v]
        kit.add(mat, v + w, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)])
    box(AZ, -4.60, -3.86, 4.86, 5.33, 0.0, 0.035)
    box(BI, 3.20, 3.77, 5.36, 5.67, 0.0, 0.035)
    for x0, x1, z0, n in ((-4.52, -3.94, 4.94, 4), (3.26, 3.71, 5.42, 3)):
        for k in range(n):
            box(OM, x0 + 0.04 * (k % 2), x1 - 0.05 * (k % 3), z0 + 0.09 * k, z0 + 0.012 + 0.09 * k, 0.02, 0.040)


def masse():
    def f():
        h = ZP / N_GR
        for k in range(N_GR):
            lastra(GR, gradino(k), -0.30, h * (k + 1))
        for s in LAT:
            box(PE, *tra(s, 1.36, 7.80), -0.3, 14.2, -1.4, 0.0)
            box(PI, *tra(s, XC - 0.95, XC + 0.95), -0.3, 1.6, 0.0, 1.10)
            box(PI, *tra(s, XC - 0.78, XC + 0.78), 1.6, 4.8, 0.0, 0.94)
            box(PI, *tra(s, XC - 0.5, XC + 0.5), 4.8, 14.2, 0.0, 0.76)
            box(PI, *tra(s, 1.45, 2.36), 1.3, 2.7, 0.0, 0.40)
            box(PI, *tra(s, 1.50, 2.25), 2.7, 7.2, 0.0, 0.30)
            for x, z, d in ((3.52, ZP, 0.78), (6.10, 2 * h, 2.02)):
                lathe(BI, s * x, d, z - 0.02, [(0, 0.155), (1.21, 0.12)], 1.0, 6)
            lathe(VA, s * 5.36, 0.52, 6 * h, [(0, 0.22), (0.38, 0.30), (0.9, 0.25)], 1.0, 6)
        box(PO, -1.36, 1.36, 1.2, 6.45, -1.4, -0.34)
        box(PE, -1.36, 1.36, 6.43, 14.2, -1.4, 0.0)
        box(PI, -2.6, 2.6, 7.2, 8.0, 0.0, 0.55)
        box(PE, -7.8, 7.8, 14.2, 16.2, -1.4, 0.45)
        box(PE, -7.7, 7.7, 16.2, 23.6, -1.4, 0.15)
        lastra(FI, oriz(NAVE), -0.3, ZT)
        lastra(TU, oriz(CROCE), -0.3, ZT)
        lastra(TU, oriz([(-15.50, -35.8), (13.35, -35.8), (13.35, -45.9), (-15.50, -45.9)]), -0.3, 16.6)
        lastra(BI, oriz([(13.3, -31.6), (20.25, -31.6), (20.25, -45.0), (13.3, -45.0)]), -0.3, 9.9)
        lastra(FI, oriz([(14.2, -22.7), (19.75, -22.7), (19.75, -24.3), (14.2, -24.3)]), -0.3, 9.9)
        box(FI, 8.6, 13.4, ZT, ZT + 4.0, -36.35, -35.5)
        box(FI, 3.0, 6.4, ZT, ZT + 2.3, -36.2, -34.2)
        tube(FE, (3.05, ZP, 0.62), (3.05, ZP + 1.0, 0.62), 0.12, seg=4)
    solo_urto(f)


# ---- texture ------------------------------------------------------------------------------------------------------------------------------
def intonaco(seme, colore, chiaro, scuro):
    """intonaco a calce steso a mano: nuvole larghe, zone sbiadite, colature appena accennate."""
    n, rng = 256, np.random.default_rng(seme)
    t = np.array(kit.COLORS[colore]) * (1 + cb.miste(rng, n, (0.035, 4), (0.03, 16), (0.025, 64)) + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    for tono, soglia, forza in ((chiaro, 0.18, 0.40), (scuro, 0.25, 0.35)):
        q = forza * np.clip((cb.miste(rng, n, (0.5, 4), (0.35, 8), (0.25, 32)) - soglia) * 2.0, 0, 1)
        q = (q + np.roll(q, 6, 0) + np.roll(q, 12, 0) + np.roll(q, 18, 0)) / 4
        t = t * (1 - q[..., None]) + np.array(tono) * q[..., None]
    return t


def salva(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "casarano_ann_" + nome.split("_", 1)[1] + ".png")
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
    scultura.collisioni_inizio()(False)
    scultura.figure()
    scultura.santi()
    D = sculture()
    for f in (muri, secondo_ordine, finestra, corpo, campanile, scalinata, masse):
        f()
    for f in (primo_ordine, portale, fastigio):
        f(D)
    nicchia(D, 0.0, 0.62, 9.50, 11.80, 1.44, "elemosiniere", 9.56, 0.89, True)
    nicchia(D, -XN, 0.50, 8.00, 9.86, 1.20, "pietro", 8.13, 0.84, False)
    nicchia(D, XN, 0.50, 8.00, 9.86, 1.20, "paolo", 8.13, 0.84, False)
    if bozza:
        print("per pezzo:", {m[4:]: sum(len(q) - 2 for q in f) for m, (v, f) in kit.parts.items()})
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((PE, FI, TU, TZ, GR, PD, GI, NE))
    ob["lod1_via"] = FO
    scultura.lontano_fine(ob, ID + "_lontano")
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.6, raggi=16))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("casarano_ann_", 1712, {k: rumore(v) for k, v in {PO: 0.16, VE: 0.10, BU: 0.05, FE: 0.10, VA: 0.10, OM: 0.12, FO: 0.30, AZ: 0.08, GI: 0.12, NE: 0.12, BI: 0.05, BR: 0.16}.items()})
    img[PE] = salva(PE, intonaco(1, PE, (0.850, 0.715, 0.575), (0.640, 0.500, 0.390)))
    img[FI] = salva(FI, sg.carparo(FI, 2, 10, (0.800, 0.725, 0.610), 0.72, 0.04))
    img[TU] = salva(TU, sg.carparo(TU, 3, 12, (0.780, 0.660, 0.530), 0.10, 0.16))
    img[PI] = salva(PI, cb.pietra(PI, 4, (0.760, 0.670, 0.545), 0.42, 0.001))
    img[RI] = salva(RI, cb.pietra(RI, 5, (0.700, 0.605, 0.480), 0.38, 0.003))
    cb.PV, cb.GU = GR, TZ
    img[PD] = salva(PD, cb.pietra(PD, 8, (0.420, 0.400, 0.360), 0.14, 0.020))
    img[GR], img[TZ] = salva(GR, cb.pietra(GR, 6, (0.300, 0.290, 0.270), 0.10, 0.020)), salva(TZ, cb.guaina(7))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
