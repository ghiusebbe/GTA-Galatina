"""
Chiesa Madre di Casarano, Maria Santissima Annunziata (1712), in piazza San Giovanni Elemosiniere: la facciata a due ordini con le semicolonne corinzie, il
portale coi candelabri scolpiti e il fastigio di volute, San Giovanni Elemosiniere, San Pietro e San Paolo nelle nicchie, il finestrone con la grata di
pietra, la balaustra coi vasi e la croce di ferro; la scalinata di nove gradini, i fianchi di pietra, il transetto e il campanile a vela.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/casarano_annunziata.blend --python Modelli/casarano_annunziata.py [-- bozza]
    blender -b Modelli/casarano_annunziata.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto con le macchine ricostruite e raddrizzate sul piano della facciata, la pianta di OpenStreetMap, l'ortofoto (Tools/sorgenti/casarano_annunziata/).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = asse del portone, positivo a destra di chi guarda, cioè a sud), d verso la piazza (0 = filo del muro), z dalla piazza.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import melpignano_palazzo_marchesale as mpm  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corigliano_torre_orologio import LAT, lathe_piano, nebbia, prisma_lato, righe_scritte  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from lecce_carmine import balla, dente, fila, fogliolina, giro  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from melpignano_palazzo_marchesale import conci, ovulo  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, abaco, anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido, viso, volto  # noqa: E402
from soleto_assunta import faccia  # noqa: E402

ID = "casarano_annunziata"
N, FILE = "can_", "casarano_an_"
MU, PI, CO, SC, SP, NI, LE, LP, BU, GR, FE, CA, CF, GN, TE, LA, LT, BI, BZ, OC, VS, VD = (N + n for n in (
    "intonaco", "pietra", "cornici", "scultura", "sporco", "nicchie", "legno", "pannelli", "buio", "grata", "ferro", "carparo", "cornici_fianchi", "gradini", "terrazza",
    "lapide", "lettere", "bianco", "bronzo", "ocra", "coccio", "foglie"))
kit.COLORS.update({
    MU: (0.850, 0.685, 0.480), PI: (0.865, 0.785, 0.640), CO: (0.840, 0.758, 0.612), SC: (0.850, 0.768, 0.625), SP: (0.560, 0.515, 0.430), NI: (0.780, 0.690, 0.545), LE: (0.115, 0.265, 0.255), LP: (0.140, 0.320, 0.305), BU: (0.055, 0.050, 0.048),
    GR: (0.840, 0.775, 0.660), FE: (0.110, 0.115, 0.130), CA: (0.790, 0.665, 0.480), CF: (0.770, 0.665, 0.500), GN: (0.600, 0.565, 0.500), TE: (0.700, 0.665, 0.595), LA: (0.870, 0.865, 0.850), LT: (0.430, 0.375, 0.300), BI: (0.900, 0.895, 0.880),
    BZ: (0.230, 0.235, 0.195), OC: (0.780, 0.580, 0.330), VS: (0.640, 0.330, 0.205), VD: (0.205, 0.290, 0.135)})
kit.TILE.update({MU: 5.0, PI: 2.6, CO: 2.0, SC: 1.4, SP: 1.6, NI: 1.8, LE: 1.0, LP: 1.0, BU: 1.0, GR: 1.6, FE: 1.0, CA: 5.2, CF: 2.0, GN: 2.6, TE: 3.4, LA: 1.0, LT: 1.0, BI: 1.0, BZ: 1.0, OC: 1.6, VS: 1.0, VD: 1.0})

YF = -3.0                                                  # filo della facciata: il punto del luogo sta tre metri dentro
W1, W2, SPM = 7.80, 7.56, -1.45                            # mezze larghezze dei due ordini, fondo del muro di facciata
XC, RC, DC = 6.55, 0.505, 0.05                             # semicolonne
ZS = 1.60                                                  # soglia
CN = 4.21                                                  # nicchie laterali
PT, PF = 2.53, 6.53                                        # lesene del secondo ordine: di mezzo e d'angolo


def specchio(pl):
    """pianta intera dalla metà destra [(x, d)] data dal centro verso fuori."""
    return [(-x, d) for x, d in pl[::-1]] + list(pl)


def lato(s, pl):
    """pianta di un pezzo spostata a destra (s = 1) o specchiata a sinistra, sempre da sinistra a destra."""
    return list(pl) if s > 0 else [(-x, d) for x, d in pl[::-1]]


def tra(s, a, b):
    return sorted((s * a, s * b))


def seg(w, z0, zi, zc, n=10, c=0.0):
    """vano con l'arco ribassato: mezza larghezza, piede, imposta, colmo; dal basso a destra in senso antiorario."""
    h = zc - zi
    r = (w * w + h * h) / (2 * h)
    a = math.asin(w / r)
    return [(c - w, z0), (c + w, z0)] + [(c + r * math.sin(a - 2 * a * k / n), zc - r + r * math.cos(a - 2 * a * k / n)) for k in range(n + 1)]


def tutto_sesto(c, w, z0, zi, n=16):
    return [(c - w, z0), (c + w, z0)] + [(c + w * math.cos(math.pi * k / n), zi + w * math.sin(math.pi * k / n)) for k in range(n + 1)]


# ---- sculture --------------------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    B, G = viso(0.02, 1.535, 0.045, 0.124, 0.10), viso(0.02, 1.535, 0.045, 0.120)
    giu = lambda l: (l * 0.29, 0.97, 0.05)
    # San Giovanni Elemosiniere: mitra, piviale aperto che ricade, la destra che offre l'elemosina
    mitra = [("t", (0.02, 1.605, 0.03), (0.02, 1.655, 0.03), 0.124, 0.126)]
    for d in (0.075, -0.025):                              # le due punte della mitra, davanti e dietro
        mitra += [("u", (0.02, 1.725, d), (0.122, 0.135, 0.040)), ("c", (0.02, 1.76, d), (0.02, 1.885, d - 0.02), 0.070, 0.016)]
    mitra += [("c", (0.02, 1.66, 0.118), (0.02, 1.86, 0.070), 0.016, 0.012)]
    piviale = []
    for k in range(-6, 7):                                 # mantello a pieghe tutto attorno, aperto davanti
        an = math.pi + k * 0.345
        piviale.append(("c", (0.02 + 0.165 * math.sin(an), 1.30, -0.01 + 0.10 * math.cos(an)), (0.02 + 0.375 * math.sin(an), 0.06, -0.03 + 0.225 * math.cos(an)), 0.060, 0.066 + 0.012 * (k % 2)))
    for l in LAT:
        piviale += [("c", (0.02 + l * 0.10, 1.36, 0.075), (0.02 + l * 0.235, 0.90, 0.155), 0.030, 0.034), ("c", (0.02 + l * 0.235, 0.90, 0.155), (0.02 + l * 0.29, 0.07, 0.150), 0.034, 0.040), ("c", (l * 0.27, 0.99, 0.05), (l * 0.33, 0.55, 0.08), 0.075, 0.050)]
    piviale += [("u", (0.02, 1.27, 0.135), (0.050, 0.050, 0.025))]
    D["elemosiniere"] = scolpisci("can_elemosiniere", _ritto((giu(-1), giu(1)), ((-0.27, 1.06, 0.22), (0.17, 1.12, 0.21)), viso(0.02, 1.535, 0.045, 0.120, 0.09, 0), mitra + piviale + [("u", (-0.28, 1.02, 0.25), (0.055, 0.065, 0.045))], manto=0), 0.0105, 4200, 1)
    chiavi = [("c", (0.27, 0.92, 0.20), (0.30, 0.66, 0.19), 0.016, 0.016), ("b", (0.33, 0.69, 0.19), (0.040, 0.028, 0.014)), ("u", (0.265, 0.95, 0.20), (0.042, 0.042, 0.018))]
    D["pietro"] = scolpisci("can_pietro", _ritto(((-0.36, 1.18, 0.08), giu(1)), ((-0.42, 1.50, 0.14), (0.25, 0.92, 0.19)), B, chiavi + [("c", (-0.42, 1.52, 0.14), (-0.435, 1.62, 0.15), 0.018, 0.013), ("u", (-0.20, 0.13, 0.14), (0.15, 0.12, 0.14))], manto=-1), 0.0105, 3600, 1)
    D["paolo"] = scolpisci("can_paolo", _ritto((giu(-1), giu(1)), ((-0.10, 0.98, 0.21), (0.27, 1.00, 0.20)), viso(0.02, 1.535, 0.045, 0.124, 0.17), [("b", (0.30, 1.03, 0.22), (0.13, 0.030, 0.090)), ("b", (0.30, 1.07, 0.21), (0.12, 0.020, 0.080))]), 0.0105, 3600, 1)
    # angelo col gonnellino, i calzari e le ali chiuse dietro le spalle
    ali = []
    for l in LAT:                                          # ali larghe: osso in alto, tre ordini di penne che scendono
        ali += [("c", (l * 0.09, 1.27, -0.12), (l * 0.27, 1.60, -0.14), 0.055, 0.050), ("c", (l * 0.27, 1.60, -0.14), (l * 0.37, 1.42, -0.14), 0.050, 0.045)]
        ali += [("c", (l * (0.15 + 0.055 * k), 1.36 + 0.045 * k, -0.14), (l * (0.18 + 0.075 * k), 0.70 + 0.085 * k, -0.15), 0.048, 0.034) for k in range(5)]
    fusciacca = [("c", (-0.20, 1.05, 0.10), (0.20, 0.98, 0.15), 0.045, 0.040), ("c", (0.22, 1.0, 0.10), (0.34, 0.60, 0.06), 0.060, 0.045), ("c", (0.33, 0.62, 0.06), (0.30, 0.36, 0.0), 0.050, 0.035)]
    D["angelo"] = scolpisci("can_angelo", _ritto((giu(-1), (0.32, 1.02, 0.04)), ((-0.02, 1.13, 0.20), (0.27, 0.86, 0.15)), G, ali + fusciacca, gonna=False, manto=0), 0.0115, 3000, 1)
    # testina con le ali, mascherina
    q = viso(0, 0.0, 0.05, 0.13)
    for l in LAT:
        for k in range(6):
            an, ln = 0.85 - 0.26 * k, 0.32 - 0.012 * k
            q.append(("c", (l * 0.07, -0.02, 0.01), (l * (0.08 + ln * math.cos(an)), -0.02 + ln * math.sin(an), 0.005), 0.034, 0.040))
    D["alata"] = scolpisci("can_alata", q, 0.0100, 1300, 1)
    D["testa"] = scolpisci("can_testa", viso(0, 0.0, 0.05, 0.13) + [("u", (l * 0.125, 0.02 - 0.09 * k, 0.03), (0.046, 0.055, 0.060)) for l in LAT for k in range(3)], 0.0100, 1000, 1)
    # pezzi dei candelabri: pelta, campanula, palmetta, rosa
    q = [("u", (0, -0.02, 0.02), (0.075, 0.085, 0.030)), ("u", (0, 0.0, 0.055), (0.030, 0.030, 0.022)), ("c", (0, -0.08, 0.02), (0, -0.19, 0.02), 0.030, 0.010)]
    for l in LAT:
        q += [("c", (l * 0.05, 0.02, 0.02), (l * 0.125, 0.10, 0.02), 0.026, 0.020), ("u", (l * 0.120, 0.12, 0.03), (0.030, 0.030, 0.024)), ("c", (l * 0.05, -0.05, 0.02), (l * 0.135, -0.03, 0.02), 0.026, 0.014)]
    D["pelta"] = scolpisci("can_pelta", q, 0.0085, 520, 1)
    q = [("c", (0, 0.13, 0.015), (0, 0.02, 0.025), 0.012, 0.028), ("u", (0, -0.01, 0.02), (0.050, 0.055, 0.030)), ("c", (0, -0.05, 0.02), (0, -0.16, 0.012), 0.020, 0.008)] + [("c", (l * 0.02, 0.0, 0.02), (l * 0.085, 0.055, 0.02), 0.022, 0.010) for l in LAT] + [("u", (0, 0.13, 0.02), (0.022, 0.026, 0.020))]
    D["campanula"] = scolpisci("can_campanula", q, 0.0085, 380, 1)
    q = [("c", (0, -0.05, 0.015), (0.115 * math.cos(a), -0.05 + 0.17 * math.sin(a), 0.025), 0.018, 0.026) for a in (math.pi * (k + 0.5) / 7 for k in range(7))] + [("u", (l * 0.10, -0.075, 0.02), (0.034, 0.034, 0.026)) for l in LAT] + [("u", (0, -0.05, 0.03), (0.035, 0.030, 0.028))]
    D["palmetta"] = scolpisci("can_palmetta", q, 0.0085, 560, 1)
    q = [("u", (0, 0, 0.045), (0.036, 0.036, 0.034))]
    for k in range(9):
        a = 2 * math.pi * k / 9
        q += [("c", (0.04 * math.cos(a), 0.04 * math.sin(a), 0.03), (0.125 * math.cos(a + 0.35), 0.125 * math.sin(a + 0.35), 0.030), 0.018, 0.030)]
    D["rosa"] = scolpisci("can_rosa", q, 0.0090, 620, 1)
    # mazzo di frutta sotto la testina del fastigio
    q = [("u", (0, 0.0, 0.0), (0.13, 0.09, 0.05))] + [("u", (0.115 * math.cos(2.4 * k) * math.sqrt(k / 13), 0.085 * math.sin(2.4 * k) * math.sqrt(k / 13) - 0.01, 0.045), (0.034, 0.034, 0.034)) for k in range(13)] + [("c", (l * 0.10, 0.03, 0.01), (l * 0.20, 0.06, 0.0), 0.040, 0.020) for l in LAT]
    D["frutta"] = scolpisci("can_frutta", q, 0.0100, 620, 1)
    return D


# ---- pezzi ripetuti --------------------------------------------------------------------------------------------------------------------------
def nicchia(c, r, z0, zs, fondo, lobi=11):
    """interno curvo della nicchia e, sopra l'imposta, la conchiglia a ventaglio con l'orlo smerlato: due gusci chiusi."""
    n = 12
    arco = lambda e: [(c + (r + e) * math.cos(math.pi * k / n), -(fondo + e) * math.sin(math.pi * k / n)) for k in range(n + 1)]
    lastra(NI, arco(0.0) + arco(0.04)[::-1], z0, zs)
    lastra(NI, [(c - r, 0.0), (c + r, 0.0)] + arco(0.0)[1:-1], z0 - 0.05, z0 + 0.005)
    v, f, m, q = [], [], lobi * 4, 7
    for e in (0.0, 0.05):
        for j in range(q + 1):
            fi = math.pi / 2 * (0.10 + 0.90 * j / q)
            for k in range(m + 1):
                t = math.pi * k / m
                onda = abs(math.sin(lobi * t))             # costole tonde, solchi stretti fra una e l'altra
                rr = r * (1 - 0.13 * (1 - onda) * math.sin(fi) ** 0.6) if not e else r + e
                v.append(kit.P(c + rr * math.sin(fi) * math.cos(t), zs + rr * math.sin(fi) * math.sin(t), -(fondo + e) * math.cos(fi) + (0.02 * onda if j == q and not e else 0.0)))
    o = (q + 1) * (m + 1)
    I = lambda e, j, k: e * o + j * (m + 1) + k
    for j in range(q):
        for k in range(m):
            f += [[I(0, j, k), I(0, j, k + 1), I(0, j + 1, k + 1), I(0, j + 1, k)], [I(1, j, k), I(1, j + 1, k), I(1, j + 1, k + 1), I(1, j, k + 1)]]
    for k in range(m):
        f += [[I(0, q, k), I(0, q, k + 1), I(1, q, k + 1), I(1, q, k)], [I(0, 0, k + 1), I(0, 0, k), I(1, 0, k), I(1, 0, k + 1)]]
    for j in range(q):
        f += [[I(0, j, 0), I(0, j + 1, 0), I(1, j + 1, 0), I(1, j, 0)], [I(0, j + 1, m), I(0, j, m), I(1, j, m), I(1, j + 1, m)]]
    kit.add(CO, v, f)
    lathe_piano(CO, c, zs + 0.03, r * 0.13, -fondo - 0.02, -fondo + 0.05, 10)
    lastra(CO, arco(-0.022) + arco(0.02)[::-1], zs - 0.035, zs + 0.012)


def triglifo(x, w, z0, z1, d):
    for k in (-1, 0, 1):
        box(PI, x + (k - 0.30) * w / 3, x + (k + 0.30) * w / 3, z0, z1, d - 0.02, d + 0.022)


def edicola(c, we, wi, wf, z0, zb, zc0, zc1, za, zf, zt, r, zs, sc, n3):
    """nicchia fra due lesene doppie con capitelli, fregio a triglifi e cornice risaltata. we/wi = filo esterno e interno, wf = lesena davanti."""
    solido(PI, rett(c - we, c + we, z0 - 0.02, zt - 0.10), [(tutto_sesto(c, r, z0, zs, 20), -0.45)], -0.55, 0.09)
    prima = kit.frame[:]
    kit.frame[0] += 0.0
    nicchia(c, r, z0, zs, 0.40)
    kit.frame[:] = prima
    a, b = wf
    pl = lambda s: lato(s, [(c * s + wi, 0.09), (c * s + wi, 0.14), (c * s + a, 0.14), (c * s + a, 0.20), (c * s + b, 0.20), (c * s + b, 0.14), (c * s + we, 0.14), (c * s + we, 0.0)])
    for s in LAT:
        g = pl(s)
        for q0, q1, d in ((wi, we, 0.14), (a, b, 0.20)):
            x0, x1 = tra(s, q0, q1)
            box(PI, c + x0, c + x1, z0, zf, 0.0, d)
        corsa(PI, g, [(0.035, z0 - 0.01), (0.035, zb - 0.05), (0.020, zb - 0.02), (0.0, zb)], -0.05)
        h = zc1 - zc0
        corsa(CO, g, [(0.0, zc0 - 0.01), (0.020, zc0), (0.020, zc0 + 0.03), (0.006, zc0 + 0.045), (0.006, zc0 + 0.45 * h), (0.030, zc0 + 0.55 * h), (0.045, zc0 + 0.72 * h), (0.060, zc0 + 0.75 * h), (0.060, zc1 - 0.01), (0.0, zc1)], -0.05)
    gi = specchio([(0.0, 0.09), (wi, 0.09), (wi, 0.14), (a, 0.14), (a, 0.20), (b, 0.20), (b, 0.14), (we, 0.14), (we, 0.0)])
    gi = [(c + x, d) for x, d in gi if abs(x) > 1e-6]
    corsa(PI, gi, [(0.0, za - 0.02), (0.012, za), (0.012, za + 0.06), (0.028, za + 0.07), (0.028, zf - 0.03), (0.045, zf - 0.02), (0.045, zf), (0.0, zf + 0.008)], -0.05)
    zz = zt - 0.26
    corsa(PI, gi, [(0.0, zf - 0.01), (0.0, zz + 0.01)], -0.05)
    for k in range(n3):
        triglifo(c + (k - (n3 - 1) / 2) * 2 * (wi - 0.06) / n3, 0.17 * sc, zf + 0.03, zz - 0.02, 0.09)
    for s in LAT:
        triglifo(c + s * (a + b) / 2, 0.17 * sc, zf + 0.03, zz - 0.02, 0.20)
    corsa(CO, gi, [(0.0, zz - 0.02), (0.025, zz), (0.030, zz + 0.03), (0.055, zz + 0.05), (0.125, zz + 0.055), (0.125, zz + 0.125), (0.140, zz + 0.135), (0.185, zz + 0.205), (0.190, zz + 0.23), (0.0, zz + 0.25)], -0.06)
    corsa(SP, gi, [(0.175, zz + 0.225), (0.186, zz + 0.245), (0.0, zz + 0.30)], -0.05)


def frangia(x0, x1, z1, h, d, passo=0.115):
    """merletto di pietra appeso sotto una mensola."""
    n = max(1, round((x1 - x0) / passo))
    p = (x1 - x0) / n
    f = ovulo(SC, z1 - h, z1, d - 0.06, d + 0.05, 0.92)
    for k in range(n):
        f(x0 + p * (k + 0.5), p)
        box(SC, x0 + p * k - 0.012, x0 + p * k + 0.012, z1 - h * 0.45, z1, d - 0.06, d + 0.02)
    box(SC, x0, x1, z1 - 0.03, z1 + 0.01, d - 0.10, d + 0.03)


# ---- muro, primo ordine ----------------------------------------------------------------------------------------------------------------------
def primo_ordine(D):
    vani = [(rett(-1.32, 1.32, ZS - 0.1, 6.62), -0.42), (tutto_sesto(0.0, 0.64, 9.6, 12.0), -0.60)]
    vani += [(tutto_sesto(s * CN, 0.56, 8.12, 10.0), -0.60) for s in LAT]
    solido(MU, rett(-W1, W1, -0.3, 15.70), vani, SPM, 0.0)
    for s in LAT:
        x = s * XC
        # dado: zoccolo, tronco e cimasa
        base = lambda a, b, d: lato(s, [(a, -0.02), (a, d), (b, d), (b, -0.02)])
        lastra(PI, [(x - 0.95, -0.05), (x + 0.95, -0.05), (x + 0.95, 0.70), (x - 0.95, 0.70)], -0.3, 1.86)
        corsa(PI, base(XC - 0.72, XC + 0.72, 0.56), [(0.23, 1.84), (0.23, 1.86), (0.0, 2.10)], -0.3)
        lastra(PI, [(x - 0.72, -0.05), (x + 0.72, -0.05), (x + 0.72, 0.56), (x - 0.72, 0.56)], 1.8, 4.80)
        corsa(CO, base(XC - 0.72, XC + 0.72, 0.56), [(0.0, 4.70), (0.03, 4.71), (0.05, 4.76), (0.12, 4.81), (0.17, 4.83), (0.17, 4.90), (0.19, 4.92), (0.19, 4.96), (0.0, 4.985)], -0.3)
        # base attica, fusto, collarino
        box(PI, x - 0.64, x + 0.64, 4.95, 5.17, -0.05, DC + 0.64)
        lathe(PI, x, DC, 5.16, [(0.0, 0.60), (0.03, 0.635), (0.075, 0.645), (0.12, 0.63), (0.145, 0.60), (0.155, 0.575), (0.19, 0.555), (0.225, 0.565), (0.24, 0.585), (0.27, 0.60), (0.305, 0.59), (0.325, 0.56), (0.335, 0.545), (0.36, 0.545), (0.39, RC + 0.015), (0.44, RC)], seg=32)
        lathe(PI, x, DC, 5.58, [(0.0, RC), (2.6, RC), (5.2, 0.485), (7.78, 0.448), (7.80, 0.450)], seg=32)
        lathe(CO, x, DC, 13.36, [(0.0, 0.450), (0.015, 0.475), (0.045, 0.488), (0.075, 0.475), (0.09, 0.450), (0.10, 0.445)], seg=32)
        capitello_corinzio(D, x, DC, 13.45, 14.36, 0.445)
        lontano_tornito(PI, x, DC, [(5.16, 0.62), (5.5, 0.55), (5.6, 0.50), (10.5, 0.49), (13.40, 0.45)], 12)
        lontano_tornito(SC, x, DC, [(13.40, 0.45), (13.9, 0.52), (14.36, 0.72)], 8)
        # spigolo del muro e ritorno sul fianco
    # architrave, fregio, cornice coi dentelli
    G = specchio([(5.98, 0.02), (5.98, 0.56), (7.12, 0.56), (7.12, 0.02), (W1, 0.02), (W1, SPM)])
    corsa(PI, G, [(0.0, 14.33), (0.03, 14.34), (0.03, 14.50), (0.055, 14.51), (0.055, 14.69), (0.085, 14.70), (0.085, 14.78), (0.11, 14.80), (0.155, 14.865), (0.16, 14.92), (0.0, 14.95)], -0.12)
    for s in LAT:
        box(PI, *tra(s, 5.98, 7.12), 14.30, 15.62, -0.05, 0.56)
    corsa(PI, G, [(0.0, 15.385), (0.03, 15.395), (0.05, 15.43), (0.075, 15.44), (0.075, 15.60), (0.0, 15.61)], -0.12)
    fila(G, 0.075, 0.135, dente(CO, 15.455, 15.585, 0.095, 0.58), 0.12)
    corsa(CO, G, [(0.0, 15.58), (0.19, 15.59), (0.20, 15.615), (0.245, 15.665), (0.255, 15.69), (0.455, 15.70), (0.455, 15.815), (0.475, 15.825), (0.515, 15.865), (0.575, 15.93), (0.585, 15.965), (0.0, 16.00)], -0.12)
    corsa(SP, G, [(0.565, 15.955), (0.580, 15.985), (0.0, 16.13)], -0.08)
    # lapidi e targhette
    box(LA, -4.55, -3.85, 4.60, 5.09, -0.02, 0.025)
    righe_scritte(-4.48, -3.92, 4.66, 5.04, 6, 0.027, 5, LT)
    box(LA, 3.18, 3.76, 5.53, 5.90, -0.02, 0.025)
    righe_scritte(3.23, 3.71, 5.57, 5.86, 5, 0.027, 9, LT)
    box(OC, 3.28, 3.62, 3.88, 4.12, -0.02, 0.018)


def capitello_corinzio(D, x, d, z0, z1, r):
    """capitello tondo: due giri di foglie d'acanto, volute agli spigoli, elici in mezzo, abaco incavato col fiore."""
    H = z1 - z0
    lathe(PI, x, d, z0, [(0.0, r - 0.01), (0.45 * H, r + 0.005), (0.72 * H, r + 0.05), (0.86 * H, r + 0.11), (0.87 * H, r)], seg=24)
    for giro_, alto, base, k in ((range(-3, 4), 0.46, 0.0, 0.31), (range(-3, 3), 0.44, 0.24, 0.32)):
        for i in giro_:
            az = (i + (0.5 if base else 0.0)) * math.pi / 5.2
            prima = volto(x, d, az)
            posa(SC, D["foglia"], 0.0, z0 + base * H + 0.01, r + 0.022 + 0.06 * base, k, 1, kz=alto * H)
            kit.frame[:] = prima
    for az in (-math.pi / 4, math.pi / 4):
        prima = volto(x, d, az)
        for e in LAT:                                      # la voluta si vede dalle due facce dello spigolo
            q = kit.frame[:]
            volto(0.0, 0.0, e * math.pi / 4)
            kit.frame[:] = [prima[0] + x * prima[2] + d * prima[4], prima[1] + x * prima[3] + d * prima[5]] + kit.frame[2:]
            chiocciola(SC, -e * (r + 0.105), z0 + 0.72 * H, 0.105, r + 0.02, r + 0.225, -e, 1.6, 0.36)
            nastro(SC, curva([(-e * 0.13, z0 + 0.48 * H), (-e * 0.20, z0 + 0.66 * H), (-e * (r + 0.05), z0 + 0.84 * H)], 4), [0.035 + 0.0035 * k for k in range(9)], r + 0.03, r + 0.185)
            kit.frame[:] = q
        kit.frame[:] = prima
    for i in range(-1, 2):
        prima = volto(x, d, i * math.pi / 2)
        for e in LAT:
            chiocciola(SC, e * 0.075, z0 + 0.735 * H, 0.062, r + 0.02, r + 0.12, -e, 1.3, 0.36)
        posa(SC, D["rosa"], 0.0, z0 + 0.93 * H, r + 0.115, 0.85)
        kit.frame[:] = prima
    abaco(CO, x, d, z0 + 0.865 * H, z0 + 0.94 * H, r + 0.225, 0.17)
    abaco(CO, x, d, z0 + 0.935 * H, z1, r + 0.255, 0.17)


# ---- portale ---------------------------------------------------------------------------------------------------------------------------------
GP = specchio([(1.62, 0.14), (1.62, 0.26), (2.09, 0.26), (2.09, 0.14), (2.26, 0.14), (2.26, 0.0)])


def portone():
    """due ante verdi a cassettoni, chiuse: file di riquadri alti e bassi come nella foto a colori."""
    f = -0.30
    box(LE, -1.32, 1.32, ZS - 0.1, 6.62, -0.44, f)
    box(BU, -0.008, 0.008, ZS, 6.60, f - 0.01, f + 0.003)
    righe = [(1.70, 1.92)] + [(z0 + 1.075 * k, z1 + 1.075 * k) for k in range(4) for z0, z1 in ((2.02, 2.68), (2.78, 2.99))] + [(6.30, 6.52)]
    righe = [r for r in righe if r[1] < 6.56]
    for s in LAT:
        for a, b in ((0.06, 0.36), (0.44, 0.86), (0.94, 1.25)):
            for z0, z1 in righe:
                x0, x1 = tra(s, a, b)
                anello(LP, rett(x0 + 0.035, x1 - 0.035, z0 + 0.035, z1 - 0.035), rett(x0, x1, z0, z1), [(0, f - 0.01), (0, f + 0.022), (0.5, f + 0.030), (1, f + 0.012), (1, f - 0.01)])
                e = 0.075 if z1 - z0 > 0.3 else 0.055
                q, w = rett(x0 + e, x1 - e, z0 + e, z1 - e), 0.028
                p = rett(x0 + e + w, x1 - e - w, z0 + e + w, z1 - e - w)
                kit.add(LP, [kit.P(*t, f - 0.005) for t in q] + [kit.P(*t, f + 0.030) for t in p], [[4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[3, 2, 1, 0]])
        x0, x1 = tra(s, 0.012, 0.045)
        box(LP, x0, x1, ZS, 6.60, f - 0.01, f + 0.035)
    for s in LAT:
        lathe_piano(BZ, s * 0.21, 3.08, 0.035, f, f + 0.045, 8)
    lontana(LP, rett(-1.30, 1.30, ZS, 6.60), f - 0.05, f + 0.01, False)


def candelabro(D, c, d):
    """l'ornato delle lesene, dall'alto: testina col festone, pelta, campanula, palmetta, rosa, pelta, campanula, girale, conchiglia."""
    posa(SC, D["testa"], c, 6.215, d - 0.015, 0.70)
    nastro(SC, curva([(c - 0.13, 6.26), (c - 0.08, 6.15), (c, 6.115), (c + 0.08, 6.15), (c + 0.13, 6.26)], 3), 0.034, d - 0.01, d + 0.045)
    for z, nome, k, g in ((5.92, "pelta", 1.12, 0), (5.45, "campanula", 1.05, 0), (5.075, "palmetta", 1.0, 0), (4.70, "rosa", 1.05, 0), (4.31, "pelta", 1.12, 0), (3.87, "campanula", 1.05, 0), (3.22, "palmetta", 1.02, 0)):
        posa(SC, D[nome], c, z, d - 0.012, k, giro=g)
    for s in LAT:
        chiocciola(SC, c + s * 0.075, 3.49, 0.050, d - 0.01, d + 0.040, s, 1.2, 0.42)
        nastro(SC, curva([(c + s * 0.035, 3.47), (c - s * 0.03, 3.40), (c - s * 0.10, 3.36)], 3), 0.028, d - 0.01, d + 0.034)
        nastro(SC, curva([(c + s * 0.02, 4.98), (c + s * 0.07, 4.94), (c + s * 0.12, 4.955)], 3), 0.026, d - 0.01, d + 0.032)
    for z in (5.68, 5.26, 4.90, 4.52, 4.08, 3.64):
        balla(SC, c, z, d + 0.012, 0.020, 6)


def capitello_portale(D, s):
    """composito: campana liscia, foglia che pende in mezzo, volute anche sulla lesena di dietro, abaco."""
    c = s * 1.855
    z0, z1 = 6.35, 6.88
    q = lato(s, [(1.62, 0.12), (1.62, 0.26), (2.09, 0.26), (2.09, 0.14), (2.26, 0.14), (2.26, 0.0)])
    corsa(PI, q, [(0.0, z0), (0.018, z0 + 0.012), (0.018, z0 + 0.04), (0.0, z0 + 0.052), (0.012, z0 + 0.16), (0.035, z0 + 0.32), (0.05, z1 - 0.09), (0.0, z1 - 0.08)], -0.06)
    corsa(CO, q, [(0.0, z1 - 0.10), (0.065, z1 - 0.085), (0.065, z1 - 0.045), (0.085, z1 - 0.03), (0.085, z1), (0.0, z1 + 0.004)], -0.06)
    for e in LAT:
        chiocciola(SC, c + e * 0.225, z1 - 0.185, 0.085, 0.20, 0.385, e, 1.5, 0.38)
        nastro(SC, curva([(c + e * 0.05, z1 - 0.13), (c + e * 0.12, z1 - 0.075), (c + e * 0.24, z1 - 0.10)], 3), 0.040, 0.24, 0.355)
        posa(SC, D["foglia"], c + e * 0.15, z0 + 0.07, 0.262, 0.115, 1, kz=0.23)
    posa(SC, D["foglia"], c, z1 - 0.06, 0.275, 0.17, 1, kz=0.30, giro=math.pi)
    posa(SC, D["testa"], c, z1 - 0.135, 0.285, 0.36)
    chiocciola(SC, s * 2.32, z1 - 0.18, 0.080, 0.02, 0.265, s, 1.4, 0.40)
    posa(SC, D["foglia"], s * 2.185, z0 + 0.07, 0.142, 0.11, 1, kz=0.24)


def girale_fregio(D, s, a, b, z, h, d, n=4, g=1.0):
    """racemo che parte dal cartiglio: chiocciole alternate, foglie nei vuoti, un fiore dentro ogni giro."""
    p = (b - a) / n
    for k in range(n):
        x, su = s * (a + p * (k + 0.5)), 1 if k % 2 == 0 else -1
        r = min(p * 0.56, h * 0.46)
        nastro(SC, curva([(x - s * p * 0.62, z - su * h * 0.30), (x - s * p * 0.10, z - su * h * 0.40), (x + s * r * 0.95, z - su * 0.02), (x + s * 0.02, z + su * r * 0.92), (x - s * r * 0.72, z + su * r * 0.12), (x - s * 0.01, z - su * r * 0.36), (x + s * r * 0.34, z + su * 0.02)], 3),
               [g * (0.030 + 0.012 * math.sin(math.pi * i / 18) - 0.0006 * i) for i in range(19)], d - 0.01, d + 0.045 * g)
        posa(SC, D["rosa"], x, z + su * 0.01, d - 0.005, 0.42 * g)
        for e in LAT:
            posa(SC, D["foglia"], x + s * e * p * 0.32, z - su * h * 0.16, d - 0.01, 0.085 * g, 1, kz=0.15 * g, giro=(math.pi if su > 0 else 0.0) + s * e * 0.75)


def portale(D):
    # mostra della porta
    pr = [(0.0, 0.10), (0.02, 0.13), (0.055, 0.13), (0.065, 0.105), (0.115, 0.11), (0.125, 0.15), (0.165, 0.155), (0.175, 0.02)]
    for s in LAT:
        x0, x1 = tra(s, 1.30, 1.64)
        box(PI, x0, x1, ZS - 0.05, 6.90, -0.42, 0.06)
    box(PI, -1.64, 1.64, 6.60, 7.60, -0.42, 0.08)
    for a, b, d in ((0.0, 0.05, 0.095), (0.05, 0.12, 0.125), (0.12, 0.17, 0.160)):
        w = 1.30
        for s in LAT:
            box(PI if d < 0.15 else CO, *tra(s, w + a, w + b), ZS, 6.60 + b, 0.0, d)
        box(PI if d < 0.15 else CO, -w - a, w + a, 6.60 + a, 6.60 + b, 0.0, d)
    portone()
    for s in LAT:
        # piedistallo
        c0, c1 = tra(s, 1.50, 2.36)
        box(PI, c0, c1, ZS - 0.1, 2.84, 0.0, 0.24)
        box(PI, *tra(s, 1.59, 2.18), ZS - 0.1, 2.84, 0.0, 0.36)
        gp = lato(s, [(1.50, 0.0), (1.50, 0.24), (1.59, 0.24), (1.59, 0.36), (2.18, 0.36), (2.18, 0.24), (2.36, 0.24), (2.36, 0.0)])
        corsa(PI, gp, [(0.11, ZS - 0.1), (0.11, ZS + 0.16), (0.09, ZS + 0.175), (0.06, ZS + 0.21), (0.035, ZS + 0.225), (0.035, ZS + 0.25), (0.0, ZS + 0.275)], -0.06)
        corsa(CO, gp, [(0.0, 2.70), (0.02, 2.71), (0.035, 2.75), (0.075, 2.78), (0.095, 2.79), (0.095, 2.84), (0.0, 2.865)], -0.06)
        gl = lato(s, [(1.50, 0.0), (1.50, 0.14), (1.62, 0.14), (1.62, 0.26), (2.09, 0.26), (2.09, 0.14), (2.26, 0.14), (2.26, 0.0)])
        corsa(PI, gl, [(0.085, 2.85), (0.085, 2.88), (0.03, 2.99), (0.03, 3.03), (0.0, 3.05)], -0.06)
        # lesena di dietro con le strie e lesena davanti col campo incassato
        box(PI, *tra(s, 1.50, 2.26), 2.9, 6.90, 0.0, 0.14)
        for x in (1.565, 2.145, 2.195):
            box(CO, *tra(s, x - 0.012, x + 0.012), 3.06, 6.34, 0.13, 0.155)
        solido(PI, rett(*tra(s, 1.62, 2.09), 3.02, 6.40), [(rett(*tra(s, 1.695, 2.015), 3.10, 6.31), 0.215)], 0.10, 0.26)
        candelabro(D, s * 1.855, 0.215)
        lontana(SC, rett(*tra(s, 1.78, 1.93), 3.15, 6.28), 0.20, 0.275, False)
        capitello_portale(D, s)
    corsa(PI, GP, [(0.0, 6.88), (0.0, 6.97), (0.018, 6.98), (0.018, 7.06), (0.036, 7.07), (0.036, 7.12), (0.065, 7.165), (0.085, 7.19), (0.085, 7.225), (0.0, 7.235)], -0.10)
    corsa(PI, GP, [(0.0, 7.22), (0.0, 7.60)], -0.10)
    # fregio: cartiglio liscio, girali, un mazzo di foglie sulle lesene
    prisma(PI, [(x, z) for x, z in curva([(-0.27, 7.29), (0.27, 7.29), (0.315, 7.41), (0.27, 7.53), (-0.27, 7.53), (-0.315, 7.41), (-0.27, 7.29)], 3)[:-1]], 0.12, 0.185)
    for s in LAT:
        nastro(SC, curva([(s * 0.29, 7.27), (s * 0.345, 7.41), (s * 0.29, 7.55)], 4), 0.028, 0.12, 0.20)
        girale_fregio(D, s, 0.40, 1.56, 7.41, 0.32, 0.14)
        for k, g in ((-0.10, 0.9), (0.10, -0.9), (-0.05, 0.35), (0.05, -0.35)):
            posa(SC, D["foglia"], s * 1.855 + k * 0.55, 7.33, 0.262, 0.105, 1, kz=0.21, giro=g)
        posa(SC, D["rosa"], s * 1.855, 7.345, 0.262, 0.60)
    # due file di dentelli e cornice
    corsa(PI, GP, [(0.0, 7.575), (0.025, 7.58), (0.025, 7.745), (0.05, 7.76), (0.09, 7.79), (0.105, 7.83), (0.0, 7.84)], -0.10)
    fila(GP, 0.025, 0.066, dente(CO, 7.595, 7.655, 0.040, 0.58), 0.08)
    fila(GP, 0.025, 0.066, dente(CO, 7.675, 7.740, 0.062, 0.58), 0.08)
    corsa(CO, GP, [(0.0, 7.82), (0.24, 7.83), (0.24, 7.915), (0.255, 7.925), (0.29, 7.95), (0.335, 8.01), (0.345, 8.045), (0.0, 8.065)], -0.10)
    corsa(SP, GP, [(0.330, 8.03), (0.342, 8.055), (0.0, 8.105)], -0.08)


def fastigio(D):
    """sopra la cornice: basamento a gola col fregio e il fiore, le due grandi volute con la testina, le volute minori, la mensola della nicchia."""
    b = [(-1.06, 0.0), (-1.06, 0.30), (1.06, 0.30), (1.06, 0.0)]
    corsa(PI, b, [(0.17, 8.06), (0.17, 8.135), (0.11, 8.165), (0.045, 8.21), (0.0, 8.265), (0.0, 8.355), (0.045, 8.405), (0.10, 8.43), (0.145, 8.44), (0.145, 8.485), (0.10, 8.50), (0.0, 8.515)], -0.25)
    box(PI, -1.0, 1.0, 8.06, 8.50, 0.0, 0.29)
    for s in LAT:
        girale_fregio(D, s, 0.15, 1.03, 8.312, 0.115, 0.30, 7, 0.40)
    posa(SC, D["rosa"], 0.0, 8.29, 0.31, 1.0)
    for a in (-0.95, -0.45, 0.0, 0.45, 0.95, math.pi - 0.5, math.pi, math.pi + 0.5):
        posa(SC, D["foglia"], 0.09 * math.sin(-a), 8.29 + 0.09 * math.cos(a), 0.31, 0.10, 1, kz=0.12, giro=a)
    # campo di pietra dietro le volute
    prisma(PI, [(-0.62, 8.49), (0.62, 8.49), (0.46, 8.62), (0.34, 8.80), (0.30, 9.05), (0.30, 9.45), (-0.30, 9.45), (-0.30, 9.05), (-0.34, 8.80), (-0.46, 8.62)], 0.0, 0.16)
    box(PI, -1.15, 1.15, 8.49, 8.60, 0.0, 0.14)
    for s in LAT:
        S = lambda *p: [(s * x, z) for x, z in p]
        # voluta grande: esce dal basamento, sale, si piega in fuori e si arriccia
        nastro(SC, curva(S((0.66, 8.55), (0.46, 8.70), (0.385, 8.92), (0.385, 9.12), (0.44, 9.30), (0.56, 9.375), (0.665, 9.33)), 4), [0.10 + 0.02 * math.sin(math.pi * k / 24) for k in range(25)], 0.08, 0.42)
        chiocciola(SC, s * 0.575, 9.225, 0.130, 0.10, 0.45, s, 1.7, 0.36)
        lathe_piano(SC, s * 0.575, 9.225, 0.075, 0.10, 0.40)
        nastro(SC, curva(S((0.36, 8.60), (0.245, 8.80), (0.185, 9.02), (0.175, 9.20), (0.225, 9.38), (0.33, 9.47), (0.43, 9.42)), 4), 0.055, 0.08, 0.40)
        nastro(PI, curva(S((0.48, 8.58), (0.33, 8.80), (0.285, 9.02), (0.285, 9.20), (0.335, 9.36), (0.42, 9.41)), 4), 0.12, 0.05, 0.30)
        for k in range(9):                                 # file di gocce fra i due nastri
            t = k / 8
            balla(SC, s * (0.325 - 0.045 * math.sin(math.pi * t * 0.9) + 0.05 * t), 8.90 + 0.45 * t, 0.305, 0.024, 6)
        posa(SC, D["foglia"], s * 0.68, 9.31, 0.34, 0.16, 1, kz=0.20, giro=-s * 2.2)
        # volute minori a forma di C con le foglie
        nastro(SC, curva(S((0.62, 8.74), (0.70, 8.63), (0.83, 8.60), (0.95, 8.68), (1.00, 8.84), (0.96, 9.00), (0.86, 9.07), (0.78, 9.03)), 4), [0.045 + 0.035 * math.sin(math.pi * k / 28) for k in range(29)], 0.06, 0.32)
        chiocciola(SC, s * 0.705, 8.755, 0.075, 0.08, 0.34, -s, 1.4, 0.40)
        nastro(SC, curva(S((0.99, 8.53), (1.10, 8.60), (1.155, 8.78), (1.17, 8.96), (1.12, 9.10)), 4), [0.10 - 0.002 * k for k in range(17)], 0.04, 0.28)
        nastro(SC, curva(S((1.00, 8.90), (0.93, 9.06), (0.82, 9.12)), 3), 0.06, 0.05, 0.30)
        for x, z, g, k in ((1.17, 9.02, -0.25, 0.14), (1.09, 9.04, 0.45, 0.13), (0.84, 9.07, 1.1, 0.12), (0.44, 8.80, -1.0, 0.10)):
            posa(SC, D["foglia"], s * x, z, 0.18, k, 1, kz=k * 1.05, giro=s * g)
        chiocciola(SC, s * 1.315, 8.675, 0.080, 0.05, 0.27, s, 1.3, 0.42)
        nastro(SC, curva(S((1.20, 8.60), (1.29, 8.575), (1.385, 8.62)), 3), 0.05, 0.05, 0.27)
    # in mezzo: conchiglia, testina, foglie e frutta
    for a in (-1.0, -0.5, 0.0, 0.5, 1.0):
        posa(SC, D["foglia"], 0.05 * math.sin(-a), 9.33 + 0.03 * math.cos(a), 0.17, 0.14, 1, kz=0.17, giro=a)
    posa(SC, D["testa"], 0.0, 9.225, 0.255, 0.98)
    for a in (2.4, math.pi, -2.4):
        posa(SC, D["foglia"], 0.02 * math.sin(-a), 9.17, 0.23, 0.12, 1, kz=0.16, giro=a)
    posa(SC, D["frutta"], 0.0, 8.945, 0.18, 1.15)
    posa(SC, D["foglia"], 0.0, 8.93, 0.18, 0.13, 1, kz=0.15, giro=math.pi)
    # mensola della nicchia, col risalto sotto il santo
    g = specchio([(0.50, 0.30), (0.62, 0.21), (1.22, 0.21), (1.22, 0.0)])
    corsa(CO, g, [(0.0, 9.32), (0.025, 9.33), (0.035, 9.37), (0.075, 9.42), (0.12, 9.445), (0.125, 9.48), (0.155, 9.49), (0.165, 9.53), (0.165, 9.565), (0.0, 9.585)], -0.18)
    corsa(SP, g, [(0.15, 9.555), (0.162, 9.575), (0.0, 9.615)], -0.10)
    for s in LAT:
        x0, x1 = tra(s, 0.70, 1.21)
        frangia(x0, x1, 9.33, 0.10, 0.17, 0.125)
        box(PI, x0, x1, 9.12, 9.34, 0.0, 0.10)
        frangia(x0, x1, 9.16, 0.07, 0.09, 0.10)
    lontana(SC, [(-0.62, 8.50), (0.62, 8.50), (0.42, 8.85), (0.70, 9.25), (0.45, 9.48), (-0.45, 9.48), (-0.70, 9.25), (-0.42, 8.85)], 0.1, 0.40)
    for s in LAT:
        lontana(SC, [(s * 0.68, 8.62), (s * 1.16, 8.52), (s * 1.18, 9.05), (s * 0.90, 9.10), (s * 0.98, 8.80)], 0.06, 0.30)


def piedistallo_angelo(D, s):
    c, d0, d1 = s * 1.845, 0.06, 0.40
    box(PI, c - 0.40, c + 0.40, 8.06, 8.165, 0.0, 0.46)
    box(PI, c - 0.13, c + 0.13, 8.15, 9.25, 0.0, 0.24)
    for e in LAT:
        S = lambda *p: [(c + e * x, z) for x, z in p]
        chiocciola(SC, c + e * 0.285, 8.495, 0.105, d0, d1 + 0.02, e, 1.6, 0.36)
        lathe_piano(SC, c + e * 0.285, 8.495, 0.060, d0, d1 - 0.03)
        nastro(SC, curva(S((0.30, 8.61), (0.385, 8.53), (0.385, 8.40), (0.27, 8.30), (0.215, 8.17)), 4), [0.055 + 0.001 * k for k in range(17)], d0, d1)
        nastro(SC, curva(S((0.14, 9.04), (0.13, 8.90), (0.17, 8.77), (0.26, 8.69), (0.31, 8.72)), 4), 0.060, d0, d1 - 0.04)
        balla(SC, c + e * 0.315, 8.745, d1 - 0.16, 0.040, 7)
        nastro(SC, curva(S((0.30, 8.72), (0.22, 8.62), (0.20, 8.55)), 3), 0.045, d0, d1 - 0.05)
        chiocciola(SC, c + e * 0.265, 9.075, 0.100, d0, d1 + 0.03, e, 1.6, 0.36)
        lathe_piano(SC, c + e * 0.265, 9.075, 0.058, d0, d1 - 0.02)
        nastro(SC, curva(S((0.05, 9.17), (0.16, 9.185), (0.28, 9.165)), 3), 0.045, d0, d1)
        posa(SC, D["foglia"], c + e * 0.06, 8.52, 0.24, 0.10, 1, kz=0.16, giro=-e * 0.7)
        posa(SC, D["foglia"], c + e * 0.05, 8.42, 0.24, 0.10, 1, kz=0.16, giro=-e * 2.3)
        posa(SC, D["foglia"], c + e * 0.03, 8.90, 0.24, 0.10, 1, kz=0.14, giro=-e * 2.7)
    posa(SC, D["palmetta"], c, 8.53, 0.24, 1.0)
    posa(SC, D["campanula"], c, 8.33, 0.24, 1.0)
    posa(SC, D["testa"], c, 9.105, 0.27, 0.70)
    corsa(CO, [(c - 0.29, 0.0), (c - 0.29, 0.36), (c + 0.29, 0.36), (c + 0.29, 0.0)], [(0.0, 9.17), (0.03, 9.18), (0.07, 9.215), (0.075, 9.255), (0.0, 9.27)], -0.25)
    box(PI, c - 0.27, c + 0.27, 9.25, 9.395, 0.0, 0.38)
    posa(SC, D["angelo"], c, 9.375, 0.19, 0.715, s)
    lontana(SC, [(c - 0.38, 8.16), (c + 0.38, 8.16), (c + 0.36, 8.55), (c + 0.13, 8.85), (c + 0.35, 9.10), (c - 0.35, 9.10), (c - 0.13, 8.85), (c - 0.36, 8.55)], 0.06, 0.38)
    lontano_tornito(SC, c, 0.19, [(9.38, 0.13), (9.9, 0.20), (10.3, 0.17), (10.42, 0.07), (10.6, 0.07)], 5)


def nicchie(D):
    edicola(0.0, 1.22, 0.66, (0.75, 1.03), 9.60, 9.76, 12.50, 12.73, 12.755, 12.90, 13.50, 0.60, 12.0, 1.0, 3)
    posa(SC, D["elemosiniere"], 0.0, 9.63, -0.11, 1.015)
    box(PI, -0.42, 0.42, 9.56, 9.66, -0.36, 0.28)
    lontano_tornito(SC, 0.0, -0.10, [(9.64, 0.30), (10.7, 0.30), (11.0, 0.10), (11.3, 0.12), (11.55, 0.03)], 6)
    for s in LAT:
        c = s * CN
        edicola(c, 0.97, 0.545, (0.61, 0.86), 8.14, 8.27, 10.38, 10.60, 10.625, 10.76, 11.37, 0.52, 10.0, 0.85, 3)
        # mensola col merletto
        g = [(c - 0.99, 0.0), (c - 0.99, 0.12), (c + 0.99, 0.12), (c + 0.99, 0.0)]
        corsa(CO, g, [(-0.08, 7.84), (-0.06, 7.85), (-0.045, 7.91), (-0.01, 7.95), (0.02, 7.96), (0.02, 8.02), (0.05, 8.06), (0.07, 8.07), (0.07, 8.125), (0.0, 8.15)], -0.16)
        frangia(c - 0.90, c + 0.90, 7.845, 0.075, 0.05, 0.115)
        frangia(c - 0.90, c + 0.90, 7.765, 0.085, 0.02, 0.150)
        box(PI, c - 0.41, c + 0.41, 8.22, 8.265, -0.34, 0.10)
        box(PI, c - 0.30, c + 0.30, 8.13, 8.345, -0.32, 0.06)
        posa(SC, D["pietro" if s < 0 else "paolo"], c, 8.33, -0.12, 0.83)
        a = [(c + 0.02 + 0.130 * math.cos(2 * math.pi * k / 16), 9.83 + 0.10 * math.sin(2 * math.pi * k / 16), -0.13) for k in range(17)]
        for p, q in zip(a, a[1:]):
            tube(FE, p, q, 0.006, seg=4)                   # aureola di ferro
        lontano_tornito(SC, c, -0.12, [(8.34, 0.23), (9.3, 0.22), (9.55, 0.08), (9.75, 0.08)], 5)


# ---- secondo ordine --------------------------------------------------------------------------------------------------------------------------
G2 = specchio([(PT - 0.33, 0.0), (PT - 0.33, 0.17), (PT + 0.33, 0.17), (PT + 0.33, 0.0), (5.90, 0.0), (5.90, 0.15), (6.20, 0.15), (6.20, 0.30), (6.90, 0.30), (6.90, 0.15), (7.17, 0.15), (7.17, 0.0), (W2, 0.0), (W2, SPM)])


def lesene_alte(s):
    """le piante delle due lesene di un lato."""
    return (lato(s, [(PT - 0.33, -0.02), (PT - 0.33, 0.17), (PT + 0.33, 0.17), (PT + 0.33, -0.02)]),
            lato(s, [(5.90, -0.02), (5.90, 0.15), (6.20, 0.15), (6.20, 0.30), (6.90, 0.30), (6.90, 0.15), (7.17, 0.15), (7.17, -0.02)]))


def secondo_ordine(D):
    vano = seg(1.02, 16.20, 19.08, 19.37, 12)
    solido(MU, rett(-W2, W2, 15.65, 22.12), [(vano, -0.50)], SPM, 0.0)
    box(CA, -W2, W2, 19.0, 22.12, SPM - 0.03, SPM + 0.02)  # dietro la facciata non è intonacata
    # fascia di base con la cimasa, dadi sotto le lesene
    for s in LAT:
        g = [(x, d) for x, d in G2 if s * x > 0]
        g = [(1.33, 0.0)] + g if s > 0 else g + [(-1.33, 0.0)]
        corsa(PI, g, [(0.10, 15.95), (0.10, 16.70), (0.12, 16.71), (0.135, 16.75), (0.135, 16.79), (0.06, 16.83), (0.0, 16.85)], -0.10)
        box(PI, *tra(s, PT - 0.33, PT + 0.33), 16.7, 20.4, -0.05, 0.17)
        box(PI, *tra(s, 5.90, 7.17), 16.7, 20.4, -0.05, 0.15)
        box(PI, *tra(s, 6.20, 6.90), 16.7, 20.4, -0.05, 0.30)
        for g in lesene_alte(s):
            corsa(CO, g, [(0.06, 16.82), (0.065, 16.86), (0.055, 16.90), (0.025, 16.92), (0.025, 16.95), (0.0, 16.975)], -0.08)
            corsa(CO, g, [(0.0, 19.70), (0.022, 19.71), (0.022, 19.755), (0.0, 19.77)], -0.05)
            corsa(CO, g, [(0.0, 19.90), (0.030, 19.915), (0.030, 19.97), (0.008, 19.99), (0.015, 20.10), (0.045, 20.22), (0.095, 20.32), (0.105, 20.36), (0.105, 20.42), (0.0, 20.43)], -0.05)
        for x, d, q in ((5.87, 0.10, -1), (7.20, 0.10, 1)):
            chiocciola(CO, s * (x + q * 0.055), 20.31, 0.085, -0.02, d + 0.13, s * q, 1.3, 0.42)
            lathe_piano(CO, s * (x + q * 0.055), 20.31, 0.055, -0.02, d + 0.10)
    # architrave, fregio risaltato sulle lesene, cornicione
    corsa(PI, G2, [(0.0, 20.31), (0.02, 20.32), (0.02, 20.47), (0.045, 20.48), (0.045, 20.66), (0.07, 20.67), (0.07, 20.76), (0.095, 20.79), (0.125, 20.85), (0.13, 20.90), (0.0, 20.93)], -0.10)
    for s in LAT:
        box(PI, *tra(s, PT - 0.33, PT + 0.33), 20.3, 21.7, -0.05, 0.17)
        box(PI, *tra(s, 5.90, 7.17), 20.3, 21.7, -0.05, 0.15)
        box(PI, *tra(s, 6.20, 6.90), 20.3, 21.7, -0.05, 0.30)
    corsa(CO, G2, [(0.0, 21.350), (0.03, 21.360), (0.03, 21.410), (0.06, 21.450), (0.12, 21.520), (0.13, 21.570), (0.16, 21.580), (0.165, 21.620), (0.225, 21.680), (0.235, 21.735), (0.40, 21.745), (0.40, 21.850), (0.42, 21.860), (0.445, 21.900), (0.505, 21.980), (0.515, 22.030), (0.0, 22.070)], -0.10)
    corsa(SP, G2, [(0.495, 22.020), (0.51, 22.050), (0.0, 22.190)], -0.08)
    box(SP, -W2 + 0.05, W2 - 0.05, 22.08, 22.20, SPM, 0.0)
    finestrone(D)


def finestrone(D):
    n = 12
    dentro = seg(1.02, 16.05, 19.08, 19.37, n)
    fuori = [(-1.36, 16.05), (1.36, 16.05), (1.36, 19.42)] + [(1.10 - 2.20 * k / (n - 2), 19.42 + 0.285 * math.sin(math.pi * k / (n - 2)) ** 1.15) for k in range(n - 1)] + [(-1.36, 19.42)]
    dentro = dentro[:2] + [dentro[2]] + dentro[2:-1] + [dentro[-1]]
    dentro = dentro[:2] + [dentro[2]] + [dentro[2 + min(n, max(0, round((k + 0.5) * n / (n - 1))))] for k in range(n - 1)] + [dentro[-1]]
    anello(PI, dentro, fuori, [(0, -0.50), (0, 0.09), (0.10, 0.115), (0.30, 0.115), (0.34, 0.095), (0.66, 0.10), (0.70, 0.150), (0.96, 0.170), (1, 0.160), (1, -0.02)])
    box(PI, -1.36, 1.36, 15.95, 16.08, -0.5, 0.17)
    sagoma(CO, [(-1.36, 19.42), (-1.10, 19.42)] + [(-1.10 + 2.20 * k / 16, 19.42 + 0.285 * math.sin(math.pi * k / 16) ** 1.15) for k in range(1, 16)] + [(1.10, 19.42), (1.36, 19.42)], [(-0.10, 0.14), (-0.06, 0.19), (0.0, 0.215), (0.045, 0.225), (0.055, 0.0)], 0.0, -0.02)
    for k, z in ((0.10, 19.52), (0.075, 19.66), (0.06, 19.44)):
        balla(SC, 0.0, z, 0.20, k, 8)
    for s in LAT:
        chiocciola(SC, s * 0.085, 19.56, 0.060, 0.10, 0.255, s, 1.3, 0.42)
    # grata di pietra a quadretti
    fori, p, q = [], 0.286, 0.336
    for i in range(7):
        for j in range(9):
            x, z = (i - 3) * p, 18.905 - j * q
            if z - 0.118 > 16.06:
                fori.append((rett(x - 0.098, x + 0.098, z - 0.118, z + 0.118), None))
    solido(GR, seg(1.03, 16.02, 19.09, 19.38, 12), fori, -0.34, -0.22)
    box(BU, -1.03, 1.03, 16.02, 19.40, -0.50, -0.46)
    lontana(BU, rett(-0.96, 0.96, 16.2, 19.05), -0.3, -0.20, False)


# ---- coronamento -----------------------------------------------------------------------------------------------------------------------------
def baccellato(mat, x, d, prof, lobi, seg_=4):
    """solido tornito a spicchi: prof = [(z, raggio, quanto rientra il solco)]."""
    m = lobi * seg_
    v = [kit.P(x + r * (1 - a * (1 - abs(math.sin(math.pi * k / seg_)) ** 0.7)) * math.sin(2 * math.pi * k / m), z, d + r * (1 - a * (1 - abs(math.sin(math.pi * k / seg_)) ** 0.7)) * math.cos(2 * math.pi * k / m)) for z, r, a in prof for k in range(m)]
    n = len(prof)
    kit.add(mat, v, [[j * m + k, j * m + (k + 1) % m, (j + 1) * m + (k + 1) % m, (j + 1) * m + k] for j in range(n - 1) for k in range(m)] + [list(range(m))[::-1], list(range((n - 1) * m, n * m))])


def foglie_attorno(D, x, d, z, r, n, k, kz, giu=False, fase=0.0):
    for i in range(n):
        prima = volto(x, d, 2 * math.pi * (i + fase) / n)
        posa(SC, D["foglia"], 0.0, z, r, k, 1, kz=kz, giro=math.pi if giu else 0.0)
        kit.frame[:] = prima


def bocciolo(D, x, d, z, r):
    """la palla di foglie in cima ai vasi, con la punta."""
    ball(SC, x, z, d, r * 0.80, 10)
    foglie_attorno(D, x, d, z - r * 0.85, r * 0.40, 6, r * 1.0, r * 1.35)
    foglie_attorno(D, x, d, z - r * 0.1, r * 0.30, 5, r * 0.8, r * 1.15, fase=0.5)
    lathe(SC, x, d, z + r * 0.70, [(0.0, 0.05), (0.05, 0.045), (0.13, 0.012)], seg=6)


def vaso_grande(D, x, d):
    box(PI, x - 0.23, x + 0.23, 23.40, 23.50, d - 0.23, d + 0.23)
    lathe(SC, x, d, 23.48, [(0.0, 0.20), (0.10, 0.17), (0.22, 0.17), (0.30, 0.22), (0.34, 0.23)], seg=16)
    foglie_attorno(D, x, d, 23.49, 0.15, 8, 0.18, 0.30)
    baccellato(SC, x, d, [(23.78, 0.20, 0.0), (23.82, 0.27, 0.05), (23.90, 0.345, 0.10), (24.00, 0.385, 0.12), (24.10, 0.390, 0.12), (24.19, 0.355, 0.11), (24.26, 0.29, 0.08), (24.30, 0.20, 0.0)], 14)
    for i in range(6):
        prima = volto(x, d, 2 * math.pi * i / 6)
        for e in LAT:
            chiocciola(SC, e * 0.055, 24.375, 0.060, 0.12, 0.215, e, 1.3, 0.40)
        kit.frame[:] = prima
    lathe(SC, x, d, 24.28, [(0.0, 0.19), (0.10, 0.16), (0.18, 0.12), (0.34, 0.085), (0.52, 0.085), (0.54, 0.05)], seg=12)
    bocciolo(D, x, d, 24.87, 0.155)
    lontano_tornito(SC, x, d, [(23.45, 0.2), (23.78, 0.22), (24.05, 0.39), (24.27, 0.25), (24.45, 0.14), (24.75, 0.09), (24.88, 0.16), (25.08, 0.02)], 7)


def vaso_piccolo(D, x, d):
    box(PI, x - 0.22, x + 0.22, 23.70, 23.82, d - 0.22, d + 0.22)
    lathe(SC, x, d, 23.80, [(0.0, 0.17), (0.06, 0.13), (0.14, 0.15), (0.20, 0.19), (0.22, 0.10)], seg=14)
    foglie_attorno(D, x, d, 23.82, 0.10, 7, 0.14, 0.26)
    baccellato(SC, x, d, [(24.00, 0.12, 0.0), (24.05, 0.18, 0.07), (24.13, 0.215, 0.12), (24.22, 0.215, 0.12), (24.30, 0.17, 0.09), (24.35, 0.11, 0.0)], 11)
    lathe(SC, x, d, 24.33, [(0.0, 0.11), (0.03, 0.125), (0.06, 0.12), (0.09, 0.07), (0.13, 0.065), (0.15, 0.03)], seg=12)
    bocciolo(D, x, d, 24.535, 0.150)
    lontano_tornito(SC, x, d, [(23.80, 0.17), (24.0, 0.15), (24.18, 0.22), (24.38, 0.09), (24.53, 0.15), (24.72, 0.02)], 6)


def fianco_dado(x, s, z0, z1, d0, d1):
    """mensola a due riccioli appoggiata al lato di un dado: grande in basso, piccola in alto; s = verso in cui sporge."""
    chiocciola(SC, x + s * 0.045, z0 + 0.155, 0.125, d0, d1, s, 1.6, 0.38)
    lathe_piano(SC, x + s * 0.045, z0 + 0.155, 0.070, d0, d1 - 0.03)
    chiocciola(SC, x + s * 0.075, z1 - 0.105, 0.085, d0, d1, s, 1.4, 0.40)
    lathe_piano(SC, x + s * 0.075, z1 - 0.105, 0.045, d0, d1 - 0.03)
    nastro(SC, curva([(x + s * 0.155, z0 + 0.19), (x + s * 0.12, z0 + 0.33), (x + s * 0.03, z0 + 0.47), (x + s * 0.02, z1 - 0.10)], 4), 0.060, d0, d1 - 0.01)


def balaustra(D):
    d0, d1 = -0.16, 0.20
    for s in LAT:
        # muretto sotto i balaustri e corrimano
        x0, x1 = tra(s, 2.1, 7.2)
        box(MU, x0, x1, 22.0, 22.55, d0 - 0.06, d1 - 0.04)
        x0, x1 = tra(s, 2.95, 5.92)
        g = [(x0, d1 - 0.10), (x1, d1 - 0.10)]
        box(CO, x0, x1, 23.32, 23.44, d0 + 0.03, d1 - 0.03)
        box(CO, x0, x1, 23.43, 23.55, d0 - 0.04, d1 + 0.05)
        box(SP, x0, x1, 23.55, 23.575, d0 - 0.03, d1 + 0.04)
        for k in range(6):
            x = s * (3.655 + 0.392 * k)
            m = [(0.155, 22.53), (0.155, 22.745), (0.105, 22.765), (0.115, 22.80), (0.158, 22.87), (0.160, 22.95), (0.125, 23.04), (0.085, 23.13), (0.080, 23.19), (0.110, 23.225), (0.150, 23.25), (0.155, 23.33)]
            prisma(PI, [(x + a, z) for a, z in m] + [(x - a, z) for a, z in m[::-1]], d0 + 0.06, d1 - 0.05)
            box(CO, x - 0.095, x + 0.095, 22.59, 22.695, 0.0, d1 - 0.030)
            for e in LAT:
                chiocciola(SC, x + e * 0.060, 22.90, 0.045, 0.05, d1 - 0.02, e, 1.2, 0.42)
            balla(SC, x, 23.06, d1 - 0.05, 0.030, 6)
            lontana(PI, [(x - 0.15, 22.53), (x + 0.15, 22.53), (x + 0.15, 22.95), (x + 0.09, 23.15), (x + 0.15, 23.33), (x - 0.15, 23.33), (x - 0.09, 23.15), (x - 0.15, 22.95)], d0 + 0.08, d1 - 0.06, False)
        # mezzi pilastrini contro il dado di mezzo
        x0, x1 = tra(s, 2.93, 3.26)
        box(PI, x0, x1, 22.5, 23.44, d0, d1)
        box(CO, *tra(s, 3.00, 3.18), 22.62, 23.24, 0.0, d1 + 0.012)
        fianco_dado(s * 3.26, s, 22.55, 23.36, 0.0, d1 - 0.02)
        # dado d'angolo: tre campi, quello di mezzo più in fuori con la data o la firma
        c = s * 6.575
        g = [(c - 0.62, d0), (c - 0.62, 0.30), (c - 0.30, 0.30), (c - 0.30, 0.40), (c + 0.30, 0.40), (c + 0.30, 0.30), (c + 0.62, 0.30), (c + 0.62, d0)]
        lastra(PI, g, 22.0, 23.55)
        corsa(CO, g, [(0.0, 22.46), (0.02, 22.47), (0.02, 22.65), (0.0, 22.67)], -0.05)
        corsa(CO, g, [(0.0, 23.44), (0.02, 23.45), (0.03, 23.50), (0.07, 23.535), (0.08, 23.575), (0.08, 23.64), (0.0, 23.66)], -0.10)
        lastra(SP, [(c - 0.68, d0 - 0.04), (c + 0.68, d0 - 0.04), (c + 0.68, 0.36), (c - 0.68, 0.36)], 23.62, 23.70)
        anello(CO, rett(c - 0.21, c + 0.21, 22.79, 23.36), rett(c - 0.255, c + 0.255, 22.745, 23.405), [(0, 0.39), (0, 0.42), (1, 0.42), (1, 0.39)])
        if s < 0:
            kit.inscription("A D M", c - 0.16, c + 0.16, 23.20, 0.16, 0.405, LT, 2)
            kit.inscription("1712", c - 0.15, c + 0.15, 22.965, 0.20, 0.405, LT, 2)
        else:
            kit.inscription("M·ANG°", c - 0.185, c + 0.185, 23.275, 0.115, 0.405, LT, 2)
            kit.inscription("DE GIOV°", c - 0.185, c + 0.185, 23.135, 0.115, 0.405, LT, 2)
            kit.inscription("F.", c - 0.06, c + 0.06, 22.96, 0.13, 0.405, LT, 2)
        for e in LAT:
            for k in range(6):
                box(CO, c + e * 0.46 - 0.045, c + e * 0.46 + 0.045, 22.76 + 0.105 * k, 22.835 + 0.105 * k, 0.28, 0.325)
            fianco_dado(c + e * 0.62, e, 22.56, 23.42, 0.0, 0.24)
        vaso_piccolo(D, c, 0.12)
        # dado del vaso grande, con la voluta in basso
        c = s * PT
        lastra(PI, [(c - 0.36, d0), (c + 0.36, d0), (c + 0.36, 0.30), (c - 0.36, 0.30)], 22.0, 23.34)
        corsa(CO, [(c - 0.36, d0), (c - 0.36, 0.30), (c + 0.36, 0.30), (c + 0.36, d0)], [(0.0, 23.10), (0.02, 23.11), (0.02, 23.15), (0.0, 23.16)], -0.05)
        corsa(CO, [(c - 0.36, d0), (c - 0.36, 0.30), (c + 0.36, 0.30), (c + 0.36, d0)], [(0.0, 23.26), (0.03, 23.27), (0.05, 23.33), (0.055, 23.41), (0.0, 23.43)], -0.10)
        chiocciola(SC, c + s * 0.19, 22.90, 0.215, 0.20, 0.42, s, 2.0, 0.26)
        lathe_piano(SC, c + s * 0.19, 22.90, 0.12, 0.20, 0.36)
        posa(SC, D["pelta"], c - s * 0.12, 23.21, 0.30, 0.8)
        for k in range(3):
            balla(SC, c - s * 0.20, 22.98 - 0.10 * k, 0.31, 0.030, 6)
        vaso_grande(D, c, 0.08)


CIMA = [(2.24, 23.02), (2.02, 23.00), (1.80, 22.965), (1.58, 22.985), (1.36, 23.07), (1.16, 23.235), (0.98, 23.45), (0.81, 23.71), (0.68, 23.97), (0.585, 24.22), (0.515, 24.50), (0.44, 24.76), (0.36, 24.98)]


def fastigio_alto(D):
    d0, d1 = -0.16, 0.12
    destra = curva(CIMA, 2)
    bordo = [(-x, z) for x, z in destra] + destra[::-1]
    solido(MU, [(-2.24, 22.0), (2.24, 22.0)] + [(x, z) for x, z in destra] + [(-x, z) for x, z in destra[::-1]], [], d0, d1)
    for s in LAT:
        l = [(s * x, z) for x, z in destra]
        nastro(CO, [(x - s * 0.0, z - 0.03) for x, z in l], 0.085, d0 - 0.05, d1 + 0.12)
        nastro(PI, [(x - s * 0.055, z - 0.10) for x, z in l], 0.045, d1 - 0.02, d1 + 0.05)
        for x, z, r, g in ((1.61, 23.155, 0.115, 1), (1.17, 23.40, 0.125, 1), (0.73, 24.07, 0.155, 1)):
            chiocciola(SC, s * x, z, r, d0 + 0.02, d1 + 0.10, s * g, 1.7, 0.34)
            lathe_piano(SC, s * x, z, r * 0.62, d0 + 0.03, d1 + 0.07)
            posa(SC, D["foglia"], s * (x - 0.02), z + r * 0.55, d1 - 0.02, r * 0.85, 1, kz=r * 1.0, giro=-s * 0.5)
        for k in range(5):
            balla(SC, s * (0.80 - 0.05 * k), 23.86 - 0.085 * k + 0.10 * (k == 0), d1 + 0.02, 0.026, 6)
        for x, z, r in ((0.27, 25.02, 0.110), (0.42, 24.52, 0.125)):
            chiocciola(SC, s * x, z, r, d0 + 0.02, d1 + 0.14, s, 1.5, 0.38)
            lathe_piano(SC, s * x, z, r * 0.6, d0, d1 + 0.10)
        posa(SC, D["foglia"], s * 0.22, 24.66, d1 + 0.02, 0.20, 1, kz=0.30, giro=-s * 0.35)
        posa(SC, D["foglia"], s * 0.30, 24.45, d1 + 0.02, 0.16, 1, kz=0.22, giro=s * 2.6)
        posa(SC, D["alata"], s * 0.175, 24.575, d1 + 0.02, 0.60)
    posa(SC, D["foglia"], 0.0, 24.70, d1 + 0.02, 0.24, 1, kz=0.36)
    posa(SC, D["frutta"], 0.0, 24.43, d1, 0.95)
    prisma(PI, [(-0.44, 24.36), (-0.22, 24.27), (0.0, 24.22), (0.22, 24.27), (0.44, 24.36), (0.42, 24.75), (0.33, 25.0), (-0.33, 25.0), (-0.42, 24.75)], d1 - 0.02, d1 + 0.035)
    # testata con la mezza cupola
    lathe(PI, 0.0, -0.02, 24.95, [(0.0, 0.30), (0.10, 0.31), (0.14, 0.275), (0.18, 0.265), (0.30, 0.250), (0.42, 0.195), (0.50, 0.115), (0.54, 0.03)], seg=18)
    # D.O.M. e la lapide sagomata
    box(PI, -0.37, 0.37, 23.38, 23.60, d1 - 0.02, d1 + 0.018)
    kit.inscription("D · O · M", -0.27, 0.27, 23.485, 0.115, d1 + 0.021, LT, 2)
    q = curva([(0.0, 23.345), (0.33, 23.345), (0.50, 23.25), (0.585, 23.03), (0.50, 22.82), (0.33, 22.72), (0.0, 22.71), (-0.33, 22.72), (-0.50, 22.82), (-0.585, 23.03), (-0.50, 23.25), (-0.33, 23.345), (0.0, 23.345)], 3)[:-1]
    prisma(PI, q, d1 - 0.02, d1 + 0.030)
    righe_scritte(-0.44, 0.44, 22.765, 23.31, 6, d1 + 0.033, 12, LT)
    croce()


def croce():
    """croce di ferro a doppio listello, coi capi a punta di diamante e i lobi."""
    d = -0.02
    t = lambda a, b, r=0.014: tube(FE, (a[0], a[1], d), (b[0], b[1], d), r, seg=5)
    zc, h = 26.66, 0.055
    for e in LAT:
        t((e * h, 25.45), (e * h, 27.24))
        t((-0.61, zc + e * h), (0.61, zc + e * h))
    for z in (25.60, 26.42, 26.88, 27.22):
        t((-h, z), (h, z), 0.012)
    for x in (0.22, 0.58):
        for e in LAT:
            t((e * x, zc - h), (e * x, zc + h), 0.012)
    box(FE, -0.05, 0.05, 25.42, 25.66, d - 0.02, d + 0.02)
    for cx, cz, ux, uz in ((0, 27.24, 0, 1), (0.61, zc, 1, 0), (-0.61, zc, -1, 0)):
        pt = [(-0.045, 0.0), (-0.18, 0.115), (-0.105, 0.165), (-0.05, 0.235), (0.0, 0.25), (0.05, 0.235), (0.105, 0.165), (0.18, 0.115), (0.045, 0.0)]
        w = [(cx + a * uz + b * ux, cz + b * uz + a * ux) for a, b in pt]
        for a, b in zip(w, w[1:]):
            t(a, b, 0.012)
    lontana(FE, rett(-0.06, 0.06, 25.45, 27.45), d - 0.02, d + 0.02)
    lontana(FE, rett(-0.82, 0.82, zc - 0.06, zc + 0.06), d - 0.02, d + 0.02)


# ---- scalinata -------------------------------------------------------------------------------------------------------------------------------
def gradino(k):
    """pianta del gradino k (0 = pianerottolo, 8 = il primo dalla piazza): fronte dritto e due lati di sbieco, come nelle foto."""
    t = k / 8
    f, d, x, e = 2.95 + 2.45 * t, 1.25 + 2.55 * t, 4.95 + 2.25 * t, 0.30 + 0.62 * t
    return [(-x, -0.1), (-x, e), (-f, d), (f, d), (x, e), (x, -0.1)]


def scalinata():
    alza = ZS / 9
    for k in range(9):
        z = ZS - alza * k
        p = gradino(k)
        lastra(GN, p, z - alza - 0.04 if k < 8 else -0.35, z - 0.035)
        lastra(GN, [(x * (1 + 0.025 / abs(x)), d + (0.025 if d > 0 else 0)) for x, d in p], z - 0.040, z)
    # paracarri bianchi e corrimano di ferro
    for s in LAT:
        alti = []
        for x, d, z in ((3.62, 0.62, ZS), (6.12, 1.12, ZS - alza * 7 + 0.0)):
            lathe(BI, s * x, d, z - 0.02, [(0.0, 0.17), (0.22, 0.165), (0.25, 0.135), (1.02, 0.118), (1.05, 0.130), (1.10, 0.130), (1.13, 0.115), (1.18, 0.085), (1.21, 0.02)], seg=14)
            lontano_tornito(BI, s * x, d, [(z, 0.16), (z + 1.0, 0.13), (z + 1.18, 0.05)], 5)
            alti.append((s * x, z + 0.98, d))
        tube(FE, alti[0], alti[1], 0.022, seg=7)
        # vasi di coccio con le piante
        x, d = s * 4.30, 0.36
        lathe(VS, x, d, ZS - alza * 0 - 0.01 if abs(x) < 4.6 else 1.2, [(0.0, 0.14), (0.30, 0.20), (0.31, 0.225), (0.38, 0.23), (0.385, 0.19), (0.34, 0.185)], seg=14)
        pianta(x, d, ZS + 0.33, 4 + s)
    # leggio nero degli avvisi
    x, d = 3.03, 0.40
    box(FE, x - 0.02, x + 0.02, ZS, 2.55, d - 0.02, d + 0.02)
    box(FE, x - 0.15, x + 0.15, ZS - 0.01, ZS + 0.02, d - 0.12, d + 0.12)
    prisma_lato(FE, x - 0.25, x + 0.25, [(d - 0.12, 2.66), (d + 0.14, 2.50), (d + 0.15, 2.53), (d - 0.11, 2.69)])
    prisma_lato(LA, x - 0.20, x + 0.20, [(d - 0.09, 2.675), (d + 0.12, 2.545), (d + 0.12, 2.552), (d - 0.09, 2.682)])


def pianta(x, d, z, seme):
    """yucca: ciuffi di foglie dure e strette attorno a due fusti."""
    rnd = random.Random(seme)
    for fx, fz, n in ((0.0, 0.95, 30), (0.08, 0.35, 22)):
        tube(OC, (x, z - 0.05, d), (x + fx, z + fz, d), 0.035, 0.028, seg=6)
        for k in range(n):
            a, e, l = 2.4 * k + rnd.uniform(-0.2, 0.2), rnd.uniform(-0.35, 1.25), rnd.uniform(0.34, 0.50)
            b = (x + fx, z + fz, d)
            dx, dd = math.cos(a), math.sin(a)
            m = (b[0] + dx * l * 0.55 * math.cos(e), b[1] + l * 0.60 * math.sin(e), b[2] + dd * l * 0.55 * math.cos(e))
            p = (b[0] + dx * l * math.cos(e), b[1] + l * (math.sin(e) - 0.10), max(0.03, b[2] + dd * l * math.cos(e)))
            nx, nd = -dd * 0.020, dx * 0.020
            v = [(b[0] - nx, b[1], b[2] - nd), (b[0] + nx, b[1], b[2] + nd), (m[0] + nx, m[1], m[2] + nd), (m[0] - nx, m[1], m[2] - nd), p, (m[0], m[1] - 0.012, m[2])]
            kit.add(VD, [kit.P(*q) for q in v], [[0, 1, 2, 3], [3, 2, 4], [0, 3, 5], [3, 4, 5], [4, 2, 5], [2, 1, 5], [1, 0, 5]])
    lontano_tornito(VD, x, d, [(z, 0.10), (z + 0.45, 0.30), (z + 0.95, 0.32), (z + 1.40, 0.05)], 5)


# ---- fianchi, transetto, corpi dietro --------------------------------------------------------------------------------------------------------
D1, D2, D3 = -22.35, -37.3, -46.3                          # testa del transetto, muro dietro, fondo del presbiterio
TN, TS = -15.2, 14.7                                       # testate del transetto a nord e a sud
ZT = 19.90                                                 # cima dei muri


def muro_lato(p, q, centri, z0=-0.3, z1=ZT, sp=0.8, zz=(13.95, 17.05, 17.42), w=0.90):
    """muro di pietra dalla pianta p a q (da sinistra a destra di chi guarda) con le finestre ad arco ribassato e la grata di pietra."""
    with faccia(p, q) as h:
        vani = [(seg(w, *zz, 8, c), -0.42) for c in centri]
        solido(CA, rett(-h, h, z0, z1), vani, -sp, 0.0)
        for c in centri:
            fori = [(rett(c + (i - 2.5) * 0.29 - 0.095, c + (i - 2.5) * 0.29 + 0.095, zz[0] + 0.12 + 0.335 * j, zz[0] + 0.35 + 0.335 * j), None) for i in range(6) for j in range(9)]
            solido(GR, seg(w + 0.01, zz[0] - 0.01, zz[1] + 0.01, zz[2] + 0.01, 8, c), fori, -0.30, -0.20)
            box(BU, c - w, c + w, zz[0], zz[2], -0.42, -0.40)
            box(CF, c - w - 0.06, c + w + 0.06, zz[0] - 0.09, zz[0], -0.10, 0.04)
            lontana(BU, rett(c - w + 0.05, c + w - 0.05, zz[0] + 0.05, zz[1] + 0.1), -0.3, -0.19, False)


def gronda(pl, z=ZT, sp=0.14):
    corsa(CF, pl, [(0.0, z - 0.34), (0.03, z - 0.33), (0.05, z - 0.27), (sp * 0.75, z - 0.20), (sp, z - 0.17), (sp, z - 0.05), (sp - 0.02, z - 0.02), (0.0, z)], -0.45)
    corsa(SP, pl, [(sp - 0.03, z - 0.03), (sp - 0.02, z - 0.005), (0.0, z + 0.03)], -0.44)


def corpi():
    # navata
    muro_lato((7.65, SPM + 0.05), (7.65, D1), (-6.4, 0.0, 6.4))
    muro_lato((-7.65, D1), (-7.65, SPM + 0.05), (-6.4, 0.0, 6.4))
    # transetto
    muro_lato((7.65, D1), (TS, D1), (10.05 - (7.65 + TS) / 2,))
    muro_lato((TN, D1), (-7.65, D1), (-10.3 - (TN - 7.65) / 2,))
    muro_lato((TS, D1), (TS, D2), (0.0,))
    muro_lato((TN, D2), (TN, D1), (0.0,))
    muro_lato((TS, D2), (TN, D2), ())
    for z0, z1, o in ((-0.3, 0.55, 0.10), (0.5, 0.62, 0.06)):
        for g in ([(7.65, SPM), (7.65, D1), (TS, D1), (TS, D2)], [(TN, D2), (TN, D1), (-7.65, D1), (-7.65, SPM)]):
            corsa(CF, g[::-1] if False else [(x, d) for x, d in g], [(o, z0), (o, z1 - 0.04), (0.0, z1)], -0.2)
    for g in ([(7.65, SPM), (7.65, D1), (TS, D1), (TS, D2), (4.2, D2)], [(-6.8, D2), (TN, D2), (TN, D1), (-7.65, D1), (-7.65, SPM)]):
        gronda(g)
        corsa(CF, g, [(0.0, 3.95), (0.035, 3.96), (0.035, 4.05), (0.0, 4.08)], -0.1)
    # tetti a due falde basse, di chianche
    prisma(TE, [(-7.5, 18.9), (7.5, 18.9), (7.5, 19.25), (0.0, 20.02), (-7.5, 19.25)], D1 - 0.6, SPM + 0.3)
    prisma_lato(TE, TN + 0.3, TS - 0.3, [(D2 + 0.3, 18.9), (D1 - 0.3, 18.9), (D1 - 0.3, 19.25), ((D1 + D2) / 2, 20.02), (D2 + 0.3, 19.25)])
    # finestrella cieca con la mostra sul braccio sud, come nella foto a colori
    with faccia((7.65, D1), (TS, D1)):
        c = 10.35 - (7.65 + TS) / 2
        solido(PI, rett(c - 1.0, c + 1.0, 6.35, 9.33), [(tutto_sesto(c, 0.47, 6.77, 8.68, 12), 0.005)], -0.02, 0.07)
        solido(OC, tutto_sesto(c, 0.47, 6.77, 8.68, 12), [], -0.01, 0.015)
        box(CO, c - 0.62, c + 0.62, 6.69, 6.77, 0.0, 0.14)
        tube(CF, (c + 3.35, 0.0, 0.08), (c + 3.35, 19.0, 0.08), 0.055, seg=6)
    # presbiterio e sacrestie, più bassi
    for x0, x1, d0, d1, z in ((-6.8, 4.2, D3, D2, 16.6), (-15.7, -6.9, D3 + 0.7, D2, 13.6), (4.2, 12.2, D3 - 0.2, D2, 12.2), (12.2, 19.1, -45.3, -31.8, 7.4)):
        box(CA, x0, x1, -0.3, z - 0.02, d0, d1)
        gronda([(x1, d1), (x1, d0), (x0, d0), (x0, d1)], z, 0.10)
        if x0 > 12:
            gronda([(x0, d1), (x1, d1), (x1, d1 - 0.5)], z, 0.10)
        lastra(TE, [(x0 + 0.35, d0 + 0.35), (x1 - 0.35, d0 + 0.35), (x1 - 0.35, d1 - 0.02), (x0 + 0.35, d1 - 0.02)], z - 0.3, z + 0.02)
    finestrella = [(19.1, -45.3, 19.1, -31.8, (-3.6, 0.4), 4.6), (19.1, -31.8, 12.2, -31.8, (), 0)]
    with faccia((19.1, -31.8), (19.1, -45.3)):
        for c in (-4.2, 0.0, 4.2):
            for z in (1.35, 4.55):
                anello(PI, rett(c - 0.48, c + 0.48, z, z + 1.45), rett(c - 0.60, c + 0.60, z - 0.12, z + 1.57), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
                box(BU, c - 0.48, c + 0.48, z, z + 1.45, -0.05, 0.012)
                for k in range(4):
                    tube(FE, (c - 0.30 + 0.20 * k, z, 0.035), (c - 0.30 + 0.20 * k, z + 1.45, 0.035), 0.012, seg=4)
                for k in range(3):
                    tube(FE, (c - 0.48, z + 0.35 + 0.38 * k, 0.035), (c + 0.48, z + 0.35 + 0.38 * k, 0.035), 0.010, seg=4)
    # avancorpo e muro del cortiletto su via Bonifacio IX
    box(CA, TS - 0.1, 19.1, -0.3, 4.9, D1 - 1.7, D1 - 0.15)
    gronda([(TS, D1 - 0.15), (19.1, D1 - 0.15), (19.1, D1 - 1.7), (TS, D1 - 1.7)], 4.95, 0.09)
    box(CA, 18.65, 19.05, -0.3, 3.3, -31.85, D1 - 1.6)
    box(CF, 18.60, 19.10, 3.28, 3.38, -31.8, D1 - 1.7)


def campana(x, m, z, k, h):
    p = [(0.0, 1.0), (0.045, 1.0), (0.10, 0.90), (0.24, 0.72), (0.50, 0.60), (0.74, 0.56), (0.86, 0.50), (0.94, 0.34), (1.0, 0.10)]
    lathe(BZ, x, m, z, [(a * h, r * k) for a, r in p], seg=16)
    lathe(FE, x, m, z - 0.08, [(0.0, 0.02), (0.04, 0.04), (0.09, 0.012), (0.2, 0.012)], seg=6)
    tube(FE, (x, z + h - 0.03, m), (x, z + h + 0.10, m), 0.022, seg=5)
    lontano_tornito(BZ, x, m, [(z, k), (z + 0.24 * h, 0.72 * k), (z + 0.86 * h, 0.5 * k), (z + h, 0.1 * k)], 5)


def vela():
    """campanile a vela sul muro dietro del transetto: la vela grande con due campane, la piccola accanto con la terza (dalle ombre delle foto aeree)."""
    m0, m1 = D2 + 0.05, D2 + 0.90
    m = (m0 + m1) / 2
    c = 8.4
    solido(CA, [(c - 2.5, 19.10), (c + 2.5, 19.10), (c + 2.5, 23.20), (c + 1.75, 23.55), (c + 1.55, 24.25), (c, 25.25), (c - 1.55, 24.25), (c - 1.75, 23.55), (c - 2.5, 23.20)], [(tutto_sesto(c - 1.05, 0.66, 20.60, 22.25, 12), None), (tutto_sesto(c + 1.05, 0.66, 20.60, 22.25, 12), None)], m0, m1)
    solido(CA, [(1.75, 19.10), (4.25, 19.10), (4.25, 21.85), (3.0, 22.65), (1.75, 21.85)], [(tutto_sesto(3.0, 0.55, 20.25, 21.25, 12), None)], m0, m1)
    for x0, x1, z, o in ((c - 2.5, c + 2.5, 20.48, 0.07), (c - 2.5, c + 2.5, 23.10, 0.12), (1.75, 4.25, 21.77, 0.10), (1.75, 4.25, 20.16, 0.06)):
        for a, b in (((x0, x1), (m1 - 0.05, m1 + o)), ((x0, x1), (m0 - o, m0 + 0.05))):
            box(CF, a[0] - o, a[1] + o, z, z + 0.12, *b)
    for t in ([(c - 1.70, 23.52), (c - 1.55, 24.25), (c, 25.25), (c + 1.55, 24.25), (c + 1.70, 23.52)], [(1.75, 21.88), (3.0, 22.68), (4.25, 21.88)]):
        nastro(CF, t, 0.14, m0 - 0.08, m1 + 0.08)
    for s in LAT:
        lathe(CF, c + s * 2.2, m, 23.18, [(0.0, 0.17), (0.10, 0.17), (0.14, 0.09), (0.22, 0.17), (0.36, 0.20), (0.50, 0.13), (0.60, 0.03)], seg=10)
    for x, z, k, h in ((c - 1.05, 21.22, 0.40, 0.86), (c + 1.05, 21.30, 0.36, 0.78), (3.0, 20.62, 0.30, 0.64)):
        campana(x, m, z, k, h)
        tube(FE, (x - 0.66, z + h + 0.10, m), (x + 0.66, z + h + 0.10, m), 0.035, seg=6)
    tube(FE, (c, 25.20, m), (c, 26.25, m), 0.022, seg=6)
    tube(FE, (c - 0.28, 25.92, m), (c + 0.28, 25.92, m), 0.018, seg=6)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(MU, -W1, W1, -0.3, 16.0, SPM, 0.0)
        box(MU, -W2, W2, 15.9, 22.1, SPM, 0.0)
        box(PI, -7.2, 7.2, 22.0, 23.6, -0.2, 0.25)
        prisma(MU, [(-0.8, 23.5), (0.8, 23.5), (0.3, 25.5), (-0.3, 25.5)], -0.16, 0.2)
        for s in LAT:
            c = s * XC
            box(PI, c - 0.95, c + 0.95, -0.3, 1.95, -0.1, 0.70)
            box(PI, c - 0.80, c + 0.80, 1.9, 5.2, -0.1, 0.64)
            box(PI, c - 0.50, c + 0.50, 5.2, 15.6, -0.1, 0.55)
            box(PI, *tra(s, 1.45, 2.45), ZS - 0.2, 8.0, 0.0, 0.40)
            for x, d, z in ((3.62, 0.62, ZS), (6.12, 1.12, 0.36)):
                box(BI, s * x - 0.14, s * x + 0.14, z - 0.1, z + 1.18, d - 0.14, d + 0.14)
            box(VS, s * 4.30 - 0.2, s * 4.30 + 0.2, ZS - 0.1, ZS + 0.4, 0.16, 0.56)
        box(CO, -2.6, 2.6, 7.75, 8.1, 0.0, 0.5)
        box(CO, -8.3, 8.3, 15.6, 16.1, SPM, 0.6)
        box(CO, -8.0, 8.0, 21.6, 22.1, SPM, 0.5)
        for k in range(9):
            lastra(GN, gradino(k), -0.35, ZS - ZS / 9 * k)
        box(CA, -7.65, 7.65, -0.3, 19.3, D1, SPM)
        box(CA, TN, TS, -0.3, 19.3, D2, D1)
        for x0, x1, d0, d1, z in ((-6.8, 4.2, D3, D2, 16.6), (-15.7, -6.9, D3 + 0.7, D2, 13.6), (4.2, 12.2, D3 - 0.2, D2, 12.2), (12.2, 19.1, -45.3, -31.8, 7.4), (TS - 0.1, 19.1, D1 - 1.7, D1 - 0.15, 4.9), (18.65, 19.05, -31.85, D1 - 1.6, 3.35)):
            box(CA, x0, x1, -0.3, z, d0, d1)
        box(CA, 5.9, 10.9, 19.2, 23.2, D2 + 0.05, D2 + 0.9)
        box(CA, 6.8, 10.0, 23.1, 24.5, D2 + 0.05, D2 + 0.9)
        box(CA, 1.75, 4.25, 19.2, 22.0, D2 + 0.05, D2 + 0.9)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------------
def intonaco(nome, seme, n=256):
    """intonaco dato a mano: macchie larghe, ritocchi più chiari, qualche colatura leggera."""
    rng = np.random.default_rng(seme)
    a, b, c = nebbia(rng, n, 1.8), nebbia(rng, n, 1.2), np.repeat(nebbia(rng, n, 1.0)[:1], n, 0)
    t = 0.955 + 0.075 * a + 0.035 * b
    t = t * (1 - 0.05 * np.clip((c * 0.6 + a * 0.4 - 0.58) * 4, 0, 1))
    k = np.stack((t ** 0.75, t, t ** 1.45), -1) * (1 + rng.uniform(-0.018, 0.018, (n, n)))[..., None]
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * k, 0, 1), FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, YF), (1.0, YF))
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    primo_ordine(D)
    portale(D)
    fastigio(D)
    for s in LAT:
        piedistallo_angelo(D, s)
    nicchie(D)
    secondo_ordine(D)
    balaustra(D)
    fastigio_alto(D)
    scalinata()
    corpi()
    vela()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((MU, CA, TE, BU, GN, LE, LA, OC))
    ob["lod1_via"] = ",".join((SC, LP, LT, FE, BI, BZ, VD, VS, GR))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1712, {
        PI: r(0.035, 0.0), CO: r(0.045, 0.001), SC: r(0.030, 0.0), SP: r(0.14, 0.03), NI: r(0.08, 0.0), LE: r(0.10, 0.0), LP: r(0.10, 0.0), BU: r(0.05, 0.0), GR: r(0.07, 0.002), FE: r(0.08, 0.0), CF: r(0.09, 0.01), LA: r(0.05, 0.0), LT: r(0.05, 0.0),
        BI: r(0.05, 0.0), BZ: r(0.12, 0.0), OC: r(0.10, 0.0), VS: r(0.10, 0.0), VD: r(0.16, 0.0)})
    mpm.FILE = FILE                                        # conci() scrive col prefisso del suo modulo
    img[MU] = intonaco(MU, 3)
    img[CA] = conci(CA, 19, ((1.0, 1.0, 1.0), (1.01, 1.0, 0.985), (0.98, 0.972, 0.955), (1.02, 1.02, 1.025), (0.965, 0.95, 0.925)), 7, giunto=0.40, colature=0.08, macchie=0.12, largo=(20, 40))
    img[TE] = conci(TE, 8, ((1.0, 1.0, 1.0), (0.96, 0.96, 0.96), (1.04, 1.03, 1.01)), 11, giunto=0.35, largo=(28, 34), malta=0.80, sporco=0.42)
    img[GN] = conci(GN, 7, ((1.0, 1.0, 1.0), (0.97, 0.97, 0.975), (1.025, 1.02, 1.01), (0.95, 0.945, 0.94)), 5, giunto=0.5, malta=0.72, largo=(50, 90), macchie=0.20)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
