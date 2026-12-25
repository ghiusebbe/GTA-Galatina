"""
Chiesa di Santa Chiara a Lecce, piazzetta Vittorio Emanuele II: facciata barocca a due ordini che si piega ai lati, due colonne e lesene scanalate,
nicchie vuote fra i cartigli, portale coi putti, finestrone, volute; dietro, l'aula ottagonale col tetto di coppi e il campanile a vela.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_santa_chiara.blend --python Modelli/lecce_santa_chiara.py [-- bozza]
    blender -b Modelli/lecce_santa_chiara.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite, pianta di OpenStreetMap, gronda della Carta Tecnica, ortofoto di quattro anni
(Tools/sorgenti/lecce_santa_chiara/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo a destra di chi guarda), d verso chi guarda (0 = filo della porta), z dalla strada.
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
import lecce_carmine as lca  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
import soleto_assunta as soleto  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, corona_disco, dente, fila, fogliolina, giro, lungo, perla, spec, tra  # noqa: E402
from lecce_santirene import conca, foglia_acanto  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, anello, arco, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, scosta, solido, su_faccia, viso  # noqa: E402
from soleto_assunta import arco_vano  # noqa: E402

kit.P = _P                                                 # le altre ricette alzano il piano di terra: qui no
ID = "lecce_santa_chiara"
N, FILE = "lch_", "lecce_ch_"
MU, MA, LE, LI, SO, CO, CF, SC, SF, ZO, SP, NI, OM, PO, LG, VT, FE, GR, LA, LK, TE, TT, BR, BU, LO, VD, CC, LS, SL = (N + n for n in (
    "muro", "muro_alto", "lesene", "listelli", "solchi", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "zoccolo", "sporco", "nicchia", "ombra", "porta", "infisso", "vetro", "ferro", "gradini",
    "fianchi", "campanile", "coppi", "terrazza", "bronzo", "buio", "bussola", "verde", "cornici_fianchi", "solcato", "fogliame"))
PIETRA = (0.775, 0.70, 0.58)
kit.COLORS.update({
    MU: PIETRA, MA: (0.83, 0.755, 0.635), LE: (0.80, 0.725, 0.61), LI: (0.80, 0.725, 0.61), SO: (0.645, 0.575, 0.465), CO: (0.745, 0.67, 0.56), CF: (0.745, 0.67, 0.56), SC: (0.70, 0.63, 0.525), SF: (0.715, 0.645, 0.54),
    ZO: (0.675, 0.59, 0.465), SP: (0.43, 0.41, 0.355), NI: (0.665, 0.58, 0.45), OM: (0.43, 0.37, 0.275), PO: (0.06, 0.235, 0.29), LG: (0.25, 0.10, 0.075), VT: (0.20, 0.225, 0.255), FE: (0.12, 0.12, 0.125),
    GR: (0.72, 0.67, 0.59), LA: (0.76, 0.66, 0.51), LK: (0.73, 0.655, 0.52), TE: (0.66, 0.50, 0.37), TT: (0.70, 0.67, 0.60), BR: (0.17, 0.225, 0.18), BU: (0.055, 0.05, 0.05), LO: (0.20, 0.085, 0.06), VD: (0.15, 0.22, 0.09),
    CC: (0.62, 0.565, 0.46), LS: (0.80, 0.725, 0.61), SL: (0.735, 0.66, 0.55)})
kit.TILE.update({MU: 4.0, MA: 4.0, LE: 4.0, LI: 3.0, SO: 3.0, CO: 2.0, CF: 2.0, SC: 1.6, SF: 1.6, ZO: 4.0, SP: 2.4, NI: 3.0, OM: 1.2, PO: 1.2, LG: 1.0, VT: 1.0, FE: 1.0, GR: 2.4, LA: 5.0, LK: 4.0, TE: 2.4, TT: 4.0, BR: 1.2,
                 BU: 1.0, LO: 1.0, VD: 1.0, CC: 2.4, LS: 1.04, SL: 0.56})
A, B = (-9.35, -5.0), (9.35, -5.0)
LAT = (1, -1)
for k_, v_ in dict(MU=MU, LE=LS, LI=LI, SO=SO, CO=CO, CF=CF, SC=SC, SF=SF, OM=OM, ZO=ZO, NI=NI).items():
    setattr(lca, k_, v_)                                   # gli attrezzi delle altre due chiese disegnano coi materiali di questa
lsi.FI, lsi.SO, lsi.SA = SF, SO, SO

# ---- pianta (x, d), mezza facciata dal centro in fuori: letta sugli spigoli degli architravi in tre foto --------------------------
W0, W1 = 0.12, -0.02                                       # muro in mezzo e nella prima campata
COL = (2.67, 0.57)                                         # asse della colonna
OB1 = ((6.005, 0.20), (6.44, -0.196))                      # la lesena piegata a libro: la faccia obliqua
OB2 = ((6.396, -0.378), (7.716, -1.128))                   # seconda campata, girata di 29,5 gradi
OB3 = ((7.786, -0.978), (8.17, -1.14))                     # mezza lesena accanto a quella d'angolo
T = [(0.0, W0), (2.27, W0), (2.27, 0.97), (3.07, 0.97), (3.07, 0.21), (3.57, 0.21), (3.57, W1), (5.05, W1), (5.05, 0.20), OB1[0], OB1[1], OB2[0], OB2[1], OB3[0], OB3[1], (9.20, -1.14), (9.20, -2.40)]
FIL = [(x, d) for x, d in T[:1] + T[4:]]                   # la stessa senza il blocco della colonna
FIL[0:1] = [(0.0, W0), (3.07, W0)]
AT = [(0.0, 0.36), (2.29, 0.36), (2.29, 1.02), (3.09, 1.02), (3.09, 0.46), (3.52, 0.46), (3.52, 0.30), (5.13, 0.30), (5.13, 0.48), (6.06, 0.48), (6.48, 0.10), (6.42, -0.06), (7.72, -0.86), (7.79, -0.73), (8.23, -1.02), (9.22, -1.02), (9.22, -2.40)]
U0, U1 = 0.30, 0.24                                        # muro dell'ordine alto: in mezzo e ai lati
UO = ((5.95, 0.36), (6.35, 0.02))
U = [(0.0, U0), (2.37, U0), (2.37, 0.45), (3.0, 0.45), (3.0, 0.36), (3.45, 0.36), (3.45, U1), (5.15, U1), (5.15, 0.36), UO[0], UO[1], (6.35, -0.95)]
Z0, ZF, ZK, ZC = 3.15, 3.66, 10.56, 11.65                  # ordine basso: cima del basamento, piede e cima dei fusti, cima dei capitelli
YB, YF, YK, YC, YT = 16.08, 16.52, 21.60, 22.45, 24.02      # ordine alto
NB, NA = 4.31, 4.30                                        # assi delle nicchie


@contextmanager
def piano(p, q, s=1):
    """piano di lavoro sulla faccia p -> q della pianta (specchiata se s = -1), con lo zero in mezzo; rende la mezza larghezza."""
    h, prima = su_faccia(p, q, s)
    yield h
    kit.frame[:] = prima


def due(m):
    """pianta intera da mezza."""
    return [(-x, d) for x, d in m[::-1] if x > 1e-6] + [p for p in m if p[0] > 1e-6]


def curvo(pts, n=3):
    return curva(pts, n)


def volu(x, z, r, d, alto, s, giri=1.5):
    """voluta piena: il disco e la spirale sopra."""
    kit.add(CO, *corona_disco(x, z, r * 0.93, d - 0.03, d + alto * 0.55, 12 if r > 0.12 else 8))
    chiocciola(SF, x, z, r, d - 0.02, d + alto, s, giri, 0.32)


def tondo_lontano(c, z, a, b, d, alto, n=10):
    lontana(SL, giro(c, z, a, b, n), d - 0.02, d + alto)
    lontana(MU, giro(c, z, a * 0.66, b * 0.66, 8), d, d + alto + 0.01, False)


def frutta(punti, r, d, rnd, foglie=None):
    """mazzetti di frutta e fiori messi uno dopo l'altro su una linea [(x, z)]."""
    for i, (x, z) in enumerate(punti):
        for j in range(3):
            a = rnd.random() * 6.28
            balla(SF, x + r * 0.62 * math.cos(a + 2.1 * j), z + r * 0.62 * math.sin(a + 2.1 * j), d + r * (0.35 + 0.3 * rnd.random()), r * (0.60 + 0.16 * rnd.random()), 5)
        if foglie and i % 2 == 0:
            posa(SF, foglie, x, z - r * 0.9, d, r * 1.9, 1, kz=r * 2.3, giro=rnd.random() * 6.28)


def rosone(D, x, z, d, r):
    posa(SF, D["rosa"], x, z, d, r / 0.47)


# ---- sculture ---------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    D["foglia_su"] = D["foglia"]
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = scolpisci("lch_rosa", q, 0.045, 90, 1)
    # mazzo di fiori e frutta in cima ai capitelli
    q = [("u", (0.13 * math.cos(2.4 * k), 0.10 * math.sin(2.4 * k) - 0.03 * k, 0.05 + 0.02 * (k % 3)), (0.062, 0.062, 0.062)) for k in range(8)] + [("u", (0, 0.0, 0.0), (0.16, 0.15, 0.06))]
    D["mazzo"] = scolpisci("lch_mazzo", q, 0.017, 300, 1)
    # testina alata delle mensole
    q = viso(0, 0.0, 0.07, 0.115)
    for l in (-1, 1):
        q += [("u", (l * (0.115 + 0.012 * (k % 2)), 0.05 - 0.07 * k, 0.045), (0.045, 0.050, 0.060)) for k in range(3)]
        q += [("c", (l * 0.09, -0.05, 0.0), (l * (0.09 + ln * math.cos(an)), -0.02 + ln * math.sin(an), 0.02), 0.035, 0.042) for ln, an in ((0.26, 0.70), (0.30, 0.35), (0.27, 0.0), (0.20, -0.35))]
    D["cherubino"] = scolpisci("lch_cherubino", q, 0.0115, 900, 1)
    # mascherone coi baffi di foglie
    q = [("u", (0, 0, 0.02), (0.12, 0.15, 0.09)), ("u", (0, -0.02, 0.11), (0.03, 0.05, 0.03)), ("u", (0, -0.085, 0.09), (0.05, 0.02, 0.03)), ("c", (-0.09, 0.055, 0.08), (0.09, 0.055, 0.08), 0.025, 0.025)]
    q += [("c", (0.10 * math.cos(a), 0.11 * math.sin(a), 0.03), (0.17 * math.cos(a), 0.21 * math.sin(a), 0.03), 0.045, 0.026) for a in (2 * math.pi * k / 9 for k in range(9))]
    D["maschera"] = scolpisci("lch_maschera", q, 0.0125, 520, 1)
    # putto in piedi che regge la ghirlanda (guarda verso il centro, a destra): alto 0,78 dal piede alla testa, origine sul bacino
    q = [("u", (0, 0, 0), (0.105, 0.10, 0.09)), ("u", (0.0, 0.13, 0.02), (0.095, 0.14, 0.085)), ("u", (0.01, 0.07, 0.065), (0.075, 0.075, 0.06))] + viso(0.0, 0.365, 0.05, 0.092) + [("c", (0, 0.24, 0.02), (0, 0.29, 0.03), 0.045, 0.045)]
    q += [("c", (0.09, 0.21, 0.03), (0.21, 0.13, 0.08), 0.050, 0.040), ("c", (0.21, 0.13, 0.08), (0.32, 0.12, 0.09), 0.040, 0.030), ("c", (-0.08, 0.21, 0.02), (-0.16, 0.10, 0.06), 0.050, 0.040), ("c", (-0.16, 0.10, 0.06), (-0.10, -0.02, 0.10), 0.040, 0.028),
          ("c", (0.05, -0.05, 0.02), (0.08, -0.22, 0.09), 0.078, 0.060), ("c", (0.08, -0.22, 0.09), (0.03, -0.38, 0.03), 0.055, 0.034), ("u", (0.06, -0.41, 0.06), (0.050, 0.026, 0.032)),
          ("c", (-0.05, -0.05, 0.02), (-0.15, -0.18, 0.09), 0.078, 0.060), ("c", (-0.15, -0.18, 0.09), (-0.24, -0.30, 0.04), 0.055, 0.034), ("u", (-0.27, -0.32, 0.06), (0.048, 0.028, 0.030))]
    q += [("c", (-0.05 - 0.05 * k, 0.27 + 0.03 * k, -0.03), (-0.16 - 0.05 * k, 0.12 + 0.05 * k, -0.04), 0.036, 0.026) for k in range(4)]
    q += [("c", (-0.12, 0.02, 0.05), (0.10, -0.07, 0.10), 0.040, 0.036), ("c", (-0.12, 0.02, 0.03), (-0.20, -0.10, 0.0), 0.040, 0.020)]
    D["putto"] = scolpisci("lch_putto", q, 0.0105, 1500, 1)
    # busto d'angelo coi riccioli e le ali chiuse, sopra le colonne: alto 0,62
    q = viso(0, 0.42, 0.07, 0.125) + [("c", (0, 0.22, 0.02), (0, 0.32, 0.04), 0.065, 0.065), ("u", (0, 0.12, 0.02), (0.20, 0.14, 0.12)), ("u", (0, 0.02, 0.02), (0.17, 0.08, 0.11))]
    for l in (-1, 1):
        q += [("u", (l * (0.135 + 0.014 * (k % 2)), 0.50 - 0.075 * k, 0.03), (0.050, 0.055, 0.075)) for k in range(5)] + [("c", (l * 0.20, 0.24, 0.0), (l * (0.10 + 0.045 * k), 0.0, 0.10 - 0.02 * k), 0.050, 0.030) for k in range(4)]
    q += [("c", (-0.14 + 0.07 * k, 0.17, 0.12), (-0.11 + 0.055 * k, 0.0, 0.13), 0.018, 0.024) for k in range(5)]
    D["busto"] = scolpisci("lch_busto", q, 0.0125, 1500, 1)
    # la figura sul finestrone: veste lunga, il braccio alzato, l'altro sul fianco; alta 1,72
    q = _ritto(((-0.30, 1.42, 0.05), (0.33, 1.02, 0.07)), ((-0.27, 1.72, 0.08), (0.18, 1.00, 0.20)), viso(0.02, 1.535, 0.05, 0.120), [("c", (0.24, 1.08, 0.05), (0.34, 0.45, 0.02), 0.06, 0.075), ("c", (0.20, 1.02, 0.12), (0.30, 0.40, 0.10), 0.03, 0.04)], manto=1)
    D["figura"] = scolpisci("lch_figura", q, 0.013, 2600, 2)
    # le due braccia incrociate davanti alla croce, nello stemma
    q = [("c", (-0.20, -0.14, 0.04), (0.04, -0.02, 0.07), 0.055, 0.050), ("c", (0.04, -0.02, 0.07), (0.15, 0.13, 0.07), 0.048, 0.034), ("c", (0.21, -0.17, 0.02), (-0.03, -0.02, 0.03), 0.055, 0.046), ("c", (-0.03, -0.02, 0.03), (-0.14, 0.13, 0.04), 0.046, 0.034)]
    for l in (-1, 1):
        q += [("u", (l * 0.155, 0.175, 0.06), (0.036, 0.045, 0.024))] + [("c", (l * 0.155 + 0.018 * k, 0.20, 0.06), (l * 0.160 + 0.028 * k, 0.265 - 0.012 * abs(k), 0.06), 0.012, 0.009) for k in (-1.5, -0.5, 0.5, 1.5)]
    D["braccia"] = scolpisci("lch_braccia", q, 0.0085, 700, 1)
    return D


# ---- ornati ripetuti ----------------------------------------------------------------------------------------------------------------
def vaso_fiori(D, x, z, d, k=1.0):
    """vaso baccellato colmo di fiori, con la pigna in cima: alto 1 per k = 1."""
    p = lambda q: [(a * k, r * k) for a, r in q]
    lathe(CO, x, d, z, p([(0.0, 0.20), (0.06, 0.20), (0.08, 0.13), (0.18, 0.075), (0.24, 0.12), (0.30, 0.15), (0.34, 0.24), (0.44, 0.285), (0.52, 0.24), (0.56, 0.17), (0.60, 0.21), (0.66, 0.24), (0.72, 0.18), (0.82, 0.10), (0.92, 0.075), (1.0, 0.015)]), seg=12)
    for s in LAT:                                          # i piedini a voluta e i manici a foglia
        volu(x + s * 0.22 * k, z + 0.06 * k, 0.075 * k, d + 0.02, 0.10 * k, s, 1.2)
        nastro(SF, curvo([(x + s * 0.24 * k, z + 0.52 * k), (x + s * 0.33 * k, z + 0.44 * k), (x + s * 0.31 * k, z + 0.32 * k), (x + s * 0.25 * k, z + 0.26 * k)]), 0.06 * k, d - 0.03, d + 0.05)
    for i in range(12):
        a = 2 * math.pi * i / 12
        if math.sin(a) > -0.4:
            tube(SF, (x + 0.13 * k * math.cos(a), z + 0.27 * k, d + 0.13 * k * math.sin(a)), (x + 0.285 * k * math.cos(a), z + 0.45 * k, d + 0.285 * k * math.sin(a)), 0.024 * k, 0.045 * k, seg=4)
    for j, (h, r, n, g) in enumerate(((0.64, 0.215, 8, 0.075), (0.74, 0.145, 6, 0.065), (0.84, 0.085, 5, 0.048))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * j) / n
            if math.sin(a) > -0.5:
                balla(SF, x + r * k * math.cos(a), z + h * k, d + r * k * math.sin(a), g * k, 5)
    lontano_tornito(SL, x, d, [(z + a * k, r * k) for a, r in ((0.0, 0.22), (0.2, 0.10), (0.45, 0.31), (0.68, 0.27), (1.0, 0.02))])


def pinnacolo(x, z, d, k=1.0, sotto=True):
    """vasetto appuntito accanto alle nicchie; sotto = con la goccia che pende."""
    p = lambda q: [(a * k, r * k) for a, r in q]
    lathe(CO, x, d, z, p([(0.0, 0.11), (0.05, 0.11), (0.08, 0.06), (0.16, 0.05), (0.22, 0.12), (0.30, 0.13), (0.36, 0.07), (0.42, 0.09), (0.47, 0.06), (0.60, 0.015)]), seg=8)
    if sotto:
        lathe(CO, x, d, z, p([(-0.30, 0.012), (-0.20, 0.05), (-0.12, 0.05), (-0.05, 0.12), (0.0, 0.13)]), seg=8)


def mensolina(c, w, za, zb, a, sp):
    """collo di mensola a due volute, con la foglia in mezzo: za..zb quote, a = mezza larghezza in alto."""
    h = zb - za
    prisma(CO, [(c - a, zb), (c - a * 0.80, zb - 0.35 * h), (c - a * 0.40, za), (c + a * 0.40, za), (c + a * 0.80, zb - 0.35 * h), (c + a, zb)], w - 0.03, w + sp)
    box(CO, c - a * 1.15, c + a * 1.15, zb - 0.06, zb, w - 0.03, w + sp + 0.05)
    for s in LAT:
        volu(c + s * a * 0.95, zb - 0.36 * h, 0.22 * h, w, sp + 0.03, s, 1.2)


def cornicetta(c, h, z0, z1, sp, d):
    a = z1 - z0
    corsa(CO, [(c - h, d - 0.2), (c - h, d), (c + h, d), (c + h, d - 0.2)], [(0.0, z0), (sp * 0.35, z0 + a * 0.2), (sp * 0.4, z0 + a * 0.45), (sp * 0.9, z0 + a * 0.55), (sp, z0 + a * 0.75), (sp, z1), (0.0, z1 + 0.015)], -0.15)


def linea(mat, pts, w, d, alto, chiusa=True):
    nastro(mat, pts + pts[:1] if chiusa else pts, w, d - 0.02, d + alto)


def girale(x, z, k, d, s, su=1):
    """ramo piatto che si arrotola, con tre foglioline: riempie i fondi dei pannelli."""
    q = curvo([(x, z), (x + s * 0.16 * k, z + su * 0.10 * k), (x + s * 0.22 * k, z + su * 0.28 * k), (x + s * 0.08 * k, z + su * 0.38 * k), (x - s * 0.02 * k, z + su * 0.28 * k), (x + s * 0.07 * k, z + su * 0.21 * k)])
    nastro(SF, q, [0.055 * k * (1.0 - 0.45 * i / len(q)) for i in range(len(q))], d - 0.01, d + 0.035)
    for a, b, u, v in ((0.20, 0.18, 0.9, 0.2), (0.17, 0.36, 0.7, 0.7), (0.0, 0.40, -0.4, 0.9)):
        lca.scaglia(SF, x + s * a * k, z + su * b * k, s * u, su * v, 0.08 * k, 0.13 * k, d, 0.035)


def valva(c, zs, r, d, fondo, giu=0.30, n=11):
    """la conchiglia nella calotta della nicchia: spicchi gonfi che partono dalla cerniera, sotto l'imposta, e arrivano all'orlo."""
    zh, a0, a1 = zs - giu, -0.50, math.pi + 0.50

    def punto(x, z, su):
        """dal piano (misure in raggi) alla superficie curva della nicchia."""
        q = 1 - x * x - (z * z if z > 0 else 0)
        return kit.P(c + r * x, zs + r * z, d - 0.015 - fondo * 0.95 * math.sqrt(max(0.0, q)) + su)
    for i in range(n):
        a, b = (a0 + (a1 - a0) * (i + e) / n for e in (0.05, 0.95))
        v = []
        for q in (0.12, 0.38, 0.68, 0.97):
            for e, su in ((a, 0.0), ((a + b) / 2, 0.012 + 0.075 * q * r / 0.44), (b, 0.0)):
                x, z = math.cos(e) * 0.985, math.sin(e) * 0.985
                v.append(punto(x * q, -giu / r + (z + giu / r) * q, su))
        f = [[j * 3 + e, j * 3 + (e + 1) % 3, j * 3 + 3 + (e + 1) % 3, j * 3 + 3 + e] for j in range(3) for e in range(3)] + [[0, 1, 2], [9, 11, 10]]
        kit.add(CF, v, f)
    balla(CF, c, zh, d - fondo * 0.80, 0.15 * r, 6)


def cherubino(D, c, z, d, k=0.62):
    posa(SC, D["cherubino"], c, z, d, k)


# ---- basamento e ordine basso ---------------------------------------------------------------------------------------------------------
def dado(s):
    """il piedistallo della colonna, quadrato."""
    x, d = s * COL[0], COL[1]
    pl = [(x - 0.65, -0.2), (x - 0.65, d + 0.62), (x + 0.65, d + 0.62), (x + 0.65, -0.2)]
    corsa(ZO, pl, [(0.12, -0.5), (0.12, 0.62), (0.10, 0.70), (0.05, 0.80), (0.05, 0.88), (0.0, 0.95), (0.0, 2.88)], -0.55)
    corsa(CO, pl, [(0.0, 2.86), (0.03, 2.88), (0.05, 2.94), (0.12, 2.99), (0.12, 3.07), (0.0, 3.09)], -0.5)
    box(SP, x - 0.72, x + 0.72, 3.06, 3.12, -0.2, d + 0.69)
    box(CO, x - 0.62, x + 0.62, 3.10, 3.24, -0.1, d + 0.60)
    lathe(CO, x, d, 0.0, [(3.22, 0.60), (3.28, 0.62), (3.34, 0.60), (3.37, 0.535), (3.43, 0.515), (3.47, 0.54), (3.51, 0.56), (3.56, 0.54), (3.58, 0.505), (3.66, 0.485)], seg=28)


def ordine_basso(D):
    for s in LAT:                                          # basamento in due pezzi: in mezzo ci sono la porta e i gradini
        pl = [(s * x, d) for x, d in [(1.36, W0)] + FIL[2:]][::s]
        corsa(ZO, pl, [(0.17, -0.5), (0.17, 0.62), (0.15, 0.70), (0.09, 0.80), (0.09, 0.88), (0.045, 0.95), (0.045, 2.88)], -0.35)
        corsa(CO, pl, [(0.045, 2.86), (0.07, 2.88), (0.09, 2.94), (0.15, 2.99), (0.15, 3.07), (0.03, 3.10)], -0.35)
        corsa(SP, pl, [(0.03, 3.075), (0.13, 3.075), (0.05, 3.115)], -0.3)
    # muri: in mezzo con la porta e il tondo, le due campate con le nicchie
    solido(MU, rett(-3.2, 3.2, -0.4, 13.0), [(rett(-1.27, 1.27, 1.33, 6.55), None), (giro(0, 8.05, 0.42, 0.50, 20), -0.32)], -0.80, W0)
    for s in LAT:
        solido(MU, rett(*tra(s, 3.4, 5.25), -0.4, 13.0), [(arco_vano(s * NB, 6.0, 7.85, 0.42), None)], -0.80, W1)
        with piano(*OB2, s) as h:
            solido(MU, rett(-h - 0.12, h + 0.12, -0.4, 13.0), [(arco_vano(0, 6.05, 7.70, 0.50), None)], -0.70, 0.0)
        lesene(D, s)
        dado(s)
        x, d = s * COL[0], COL[1]
        lsi.fusto(LI, SO, x, d, 3.62, 10.40, 0.47, 0.41, 6.15, 24)
        lontano_tornito(LS, x, d, [(3.62, 0.47), (10.5, 0.41)], 10)
        lontano_tornito(LE, x, d, [(3.1, 0.60), (3.6, 0.55), (3.64, 0.40)], 10)
        lsi.capitello_tondo(D, SF, x, d, 0.40, 10.56, ZC)
        lathe(CO, x, d, 0.0, [(10.5, 0.36), (11.1, 0.40), (11.5, 0.50)], seg=12)
        posa(SF, D["mazzo"], x, 11.56, d + 0.53, 1.0)
        lontano_tornito(SL, x, d, [(10.5, 0.43), (11.2, 0.55), (11.6, 0.68)], 8)
        # riquadri del muro con gli angoli incavati, e il trilobo inciso
        linea(CF, [(s * 3.62, 9.75), (s * 3.62, 10.12), (s * 3.76, 10.30), (s * 4.86, 10.30), (s * 5.0, 10.12), (s * 5.0, 9.75)], 0.05, W1, 0.03, False)
        trilobo(s * NB, 11.2, W1)
        with piano(*OB2, s) as h:
            linea(CF, [(-h + 0.04, 9.9), (-h + 0.04, 10.14), (-h + 0.18, 10.32), (h - 0.18, 10.32), (h - 0.04, 10.14), (h - 0.04, 9.9)], 0.05, 0.0, 0.03, False)
            trilobo(0, 11.2, 0.0)
    linea(CF, [(-1.95, 6.0), (-1.95, 10.05), (-1.78, 10.25), (1.78, 10.25), (1.95, 10.05), (1.95, 6.0)], 0.06, W0, 0.035, False)


def trilobo(c, z, d):
    for x, y in ((-0.09, 0.05), (0.09, 0.05), (0.0, -0.09)):
        lca.kit.add(OM, *corona_disco(c + x, z + y, 0.05, d - 0.01, d + 0.012, 7))


def base_lesena(a, b, d, z, k=1.0):
    corsa(LE, [(a, -0.3), (a, d), (b, d), (b, -0.3)], [(0.085, z), (0.085, z + 0.14 * k), (0.10, z + 0.17 * k), (0.10, z + 0.25 * k), (0.06, z + 0.29 * k), (0.045, z + 0.34 * k), (0.06, z + 0.38 * k), (0.06, z + 0.44 * k), (0.0, z + 0.51 * k)], -0.2)


def capitello(D, a, b, d, z0, z1, largo=True):
    lsi.capitello(D, SF, a, b, d, z0, z1)
    c = (a + b) / 2
    if largo:
        posa(SF, D["mazzo"], c, z1 - 0.10, d + 0.12, 0.95 * (z1 - z0) / 1.1)
    prisma(CO, [(a + 0.01, z0), (b - 0.01, z0), (b + 0.02, z1 - 0.1), (a - 0.02, z1 - 0.1)], d - 0.4, d - 0.02)
    lontana(SL, [(a - 0.01, z0), (b + 0.01, z0), (b + 0.05, z0 + 0.6 * (z1 - z0)), (b + 0.12, z1 - 0.08), (b + 0.12, z1), (a - 0.12, z1), (a - 0.12, z1 - 0.08), (a - 0.05, z0 + 0.6 * (z1 - z0))], d - 0.2, d + 0.11)


def lesena(D, a, b, d, n, basso=True):
    """lesena intera nel piano del momento: base, fusto scanalato, capitello."""
    z0, zf, zk, zc = (Z0, ZF, ZK, ZC) if basso else (YB, YF, YK, YC)
    base_lesena(a, b, d, z0 - 0.04, 1.0 if basso else 0.98)
    lca.lesena(a, b, d, zf - 0.02, zk, 6.15 if basso else zf, n)
    capitello(D, a, b, d, zk, zc, b - a > 0.55)


def lesene(D, s):
    lesena(D, *tra(s, 3.06, 3.55), 0.18, 4)
    lesena(D, *tra(s, 5.07, 5.97), 0.17, 7)
    with piano(*OB1, s) as h:
        lesena(D, -h + 0.02, h - 0.02, -0.03, 4)
    with piano(*OB3, s) as h:
        lesena(D, -h, h, -0.03, 3)
    with piano((8.20, -1.17), (9.18, -1.17), s) as h:      # nel suo piano: gli attrezzi vogliono il muro a zero
        lesena(D, -h, h, 0.0, 8)
    box(MU, *tra(s, 8.20, 9.15), -0.4, 13.0, -2.4, -1.25)
    box(MU, *tra(s, 3.06, 3.55), -0.4, 13.0, -0.6, 0.10)
    box(MU, *tra(s, 5.06, 5.98), -0.4, 13.0, -0.8, 0.09)
    lastra(MU, [(s * x, d) for x, d in ((5.98, -0.6), (5.98, 0.12), (6.40, -0.27), (6.36, -0.45), (6.2, -0.9))][::s], -0.4, 13.0)
    lastra(MU, [(s * x, d) for x, d in ((7.6, -1.9), (7.68, -1.14), (7.77, -1.06), (8.2, -1.24), (8.3, -1.9))][::s], -0.4, 13.0)
    with piano((9.18, -1.27), (9.18, -2.10), s) as h:      # il fianco comincia dietro i solchi della fronte
        lesena(D, -h, h, 0.0, 6)


def cornicione(pl, z, k, sporto, arch=0.10):
    """architrave a tre fasce, fregio liscio, dentelli, gocciolatoio e gola: z = piede dell'architrave, k = (cima dell'architrave, fine del fregio, cima)."""
    za, zf, zt = k
    a, h = za - z, zt - zf
    corsa(CO, pl, [(0.0, z), (0.0, z + 0.28 * a), (0.02, z + 0.30 * a), (0.02, z + 0.60 * a), (0.045, z + 0.62 * a), (0.05, z + 0.70 * a), (arch, z + 0.88 * a), (arch, za), (0.0, za + 0.02)], -0.4)
    corsa(MU if zt < 20 else MA, pl, [(0.0, za), (0.0, zf + 0.02)], -0.4)
    corsa(CO, pl, [(0.0, zf), (0.06, zf + 0.08 * h), (0.08, zf + 0.12 * h)], -0.4)
    corsa(SO, pl, [(0.08, zf + 0.11 * h), (0.08, zf + 0.46 * h)], -0.4)
    fila(pl, 0.08, 0.135, dente(CF, zf + 0.14 * h, zf + 0.42 * h, 0.12, 0.60))
    corsa(CO, pl, [(0.09, zf + 0.44 * h), (0.24, zf + 0.46 * h), (0.29, zf + 0.54 * h), (sporto - 0.12, zf + 0.56 * h), (sporto - 0.10, zf + 0.58 * h), (sporto - 0.10, zf + 0.76 * h), (sporto - 0.07, zf + 0.78 * h), (sporto - 0.02, zf + 0.92 * h), (sporto, zf + 0.95 * h), (sporto, zt)], -0.4)
    corsa(SP, pl, [(sporto - 0.10, zf + 0.68 * h), (sporto - 0.09, zf + 0.76 * h), (sporto - 0.06, zf + 0.79 * h), (sporto - 0.01, zf + 0.93 * h), (sporto + 0.008, zf + 0.95 * h), (sporto + 0.008, zt + 0.01), (0.0, zt + 0.12)], -0.4)


# ---- nicchie dell'ordine basso ---------------------------------------------------------------------------------------------------------
def nicchia1(D, s, rnd):
    """prima campata: cornice di perle, archetto di foglie, frontoncino spezzato col vaso, mensola col cherubino, cartiglio tondo."""
    c, w = s * NB, W1
    X = lambda q, a: c + q * a
    conca(NI, None, c, 0.42, 6.0, 7.85, 0.40, w)
    valva(c, 7.85, 0.415, w, 0.38, 0.26)
    lontana(CO, [(X(1, 0.66), 5.95), (X(1, 0.66), 8.6), (X(-1, 0.66), 8.6), (X(-1, 0.66), 5.95), (X(-1, 0.44), 5.95), (X(-1, 0.44), 7.9), (X(-1, 0.25), 8.2), (c, 8.28), (X(1, 0.25), 8.2), (X(1, 0.44), 7.9), (X(1, 0.44), 5.95)], w, w + 0.05)
    for q in LAT:
        nastro(CO, [(X(q, 0.47), 6.03), (X(q, 0.47), 7.86)], 0.09, w - 0.02, w + 0.045)
        nastro(CO, [(X(q, 0.60), 6.03), (X(q, 0.60), 7.95)], 0.14, w - 0.02, w + 0.03)
        for k in range(21):
            balla(SF, X(q, 0.555), 6.09 + 0.085 * k, w + 0.05, 0.042, 5)
        for pts in ([(0.67, 6.03), (0.72, 6.03), (0.72, 6.35), (0.69, 6.35), (0.69, 7.0), (0.73, 7.0), (0.73, 7.55), (0.67, 7.55)],):
            linea(CF, [(X(q, a), z) for a, z in pts], 0.035, w, 0.04)
        for z in (6.55, 7.22):
            rosone(D, X(q, 0.70), z, w + 0.02, 0.06)
        pinnacolo(X(q, 0.71), 8.0, w + 0.10, 0.85)
        # archetto di foglie grasse
        for k in range(9):
            a = 0.12 + 0.165 * k
            posa(SF, D["foglia"], X(q, 0.575 * math.cos(a)), 7.87 + 0.575 * math.sin(a), w + 0.02, 0.15, 1, kz=0.18, giro=q * (a - 0.05))
        # frontone spezzato: due rami che si arrotolano verso il vaso
        nastro(CO, curvo([(X(q, 0.74), 8.93), (X(q, 0.66), 9.08), (X(q, 0.60), 9.30), (X(q, 0.46), 9.42), (X(q, 0.33), 9.36)]), [0.10, 0.12, 0.14, 0.15, 0.15, 0.15, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10, 0.10], w, w + 0.20)
        volu(X(q, 0.36), 9.28, 0.105, w + 0.02, 0.22, -q, 1.4)
        volu(X(q, 0.66), 8.98, 0.07, w + 0.02, 0.22, q, 1.2)
        posa(SF, D["foglia"], X(q, 0.60), 9.30, w + 0.10, 0.16, 1, kz=0.22, giro=-q * 0.5)
        # mensola: la voluta grande e il nastro che va al cherubino
        volu(X(q, 0.61), 5.68, 0.125, w, 0.16, q, 1.7)
        nastro(CO, curvo([(X(q, 0.58), 5.80), (X(q, 0.42), 5.78), (X(q, 0.28), 5.64), (X(q, 0.12), 5.46)]), [0.10, 0.11, 0.12, 0.13, 0.13, 0.12, 0.12, 0.11, 0.11, 0.10], w - 0.02, w + 0.13)
        lungo(SF, curvo([(X(q, 0.52), 5.74), (X(q, 0.36), 5.66), (X(q, 0.20), 5.48)], 3), 0.075, 0.10, 0.11, w + 0.11, 0.06)
        box(CO, *sorted((X(q, 0.44), X(q, 0.76))), 5.93, 6.02, w - 0.02, w + 0.10)
    box(CO, c - 0.72, c + 0.72, 8.30, 8.62, w - 0.05, w + 0.04)
    for q in LAT:
        nastro(CF, [(X(q, 0.12), 8.52), (X(q, 0.62), 8.52), (X(q, 0.62), 8.36)], 0.04, w, w + 0.065)
    kit.wedge(CO, c - 0.10, c + 0.10, [(w, 8.36), (w + 0.12, 8.36), (w + 0.17, 8.55), (w + 0.24, 8.66), (w, 8.66)])
    cornicetta(c, 0.70, 8.60, 8.90, 0.17, w + 0.05)
    cornicetta(c, 0.17, 8.62, 8.91, 0.10, w + 0.14)
    lontana(CO, [(c - 0.72, 8.9), (c + 0.72, 8.9), (c + 0.62, 9.35), (c + 0.35, 9.40), (c + 0.25, 9.0), (c - 0.25, 9.0), (c - 0.35, 9.40), (c - 0.62, 9.35)], w, w + 0.17)
    mensolina(c, w + 0.03, 8.90, 9.18, 0.17, 0.16)
    vaso_fiori(D, c, 9.17, w + 0.16, 0.80)
    # sotto: lastrina a foglie, cherubino, collo
    box(CO, c - 0.27, c + 0.27, 5.93, 6.02, w - 0.03, w + 0.24)
    fila([(c - 0.23, w), (c - 0.23, w + 0.17), (c + 0.23, w + 0.17), (c + 0.23, w)], 0.0, 0.08, fogliolina(SF, 5.84, 5.99, 0.0, 0.07))
    cherubino(D, c, 5.72, w + 0.04, 0.88)
    mensolina(c, w, 5.10, 5.46, 0.13, 0.12)
    posa(SF, D["foglia"], c, 5.13, w + 0.10, 0.20, 1, kz=0.30)
    # cartiglio tondo con la ghirlanda e la coda
    kit.add(CO, *corona_disco(c, 4.55, 0.47, w - 0.02, w + 0.02, 22))
    anello(CO, giro(c, 4.55, 0.45, 0.45, 22), giro(c, 4.55, 0.55, 0.56, 22), [(0, w), (0, w + 0.06), (0.5, w + 0.10), (1, w + 0.07), (1, w)])
    frutta([(c + 0.62 * math.cos(a), 4.52 + 0.62 * math.sin(a)) for a in (-0.35 + 0.236 * k for k in range(-9, 13)) if math.sin(a) < 0.62], 0.075, w + 0.02, rnd, D["foglia"])
    tondo_lontano(c, 4.52, 0.68, 0.66, w, 0.07)
    for q in LAT:
        nastro(CO, curvo([(X(q, 0.08), 5.12), (X(q, 0.28), 5.12), (X(q, 0.46), 5.02), (X(q, 0.56), 4.88)]), 0.11, w - 0.02, w + 0.10)
        volu(X(q, 0.55), 4.98, 0.085, w, 0.14, q, 1.3)
        volu(X(q, 0.12), 3.93, 0.07, w, 0.12, q, 1.2)
        nastro(SF, curvo([(X(q, 0.05), 3.86), (X(q, 0.16), 3.80), (X(q, 0.24), 3.70)], 2), 0.07, w - 0.01, w + 0.07)
    posa(SF, D["maschera"], c, 3.88, w + 0.03, 0.55)


def cartiglio_cuore(D, c, z, a, b, d):
    """scudo a cuore dentro i cartocci: a, b = mezze misure fuori tutto."""
    cuore = [(0.0, -0.72), (0.34, -0.42), (0.56, -0.02), (0.56, 0.36), (0.36, 0.56), (0.12, 0.52), (0.0, 0.42)]
    cuore = [(c + x * a, z + y * b) for x, y in cuore] + [(c - x * a, z + y * b) for x, y in cuore[-2:0:-1]]
    prisma(CO, giro(c, z, a * 0.76, b * 0.80, 14), d - 0.02, d + 0.05)
    prisma(MU, cuore, d, d + 0.065)
    linea(CO, curvo(cuore + cuore[:1], 2), 0.05, d, 0.12, False)
    for q in LAT:
        nastro(SF, curvo([(c + q * a * x, z + b * y) for x, y in ((0.10, 0.92), (0.50, 0.88), (0.84, 0.52), (0.80, 0.05), (0.56, -0.48), (0.20, -0.90))]), [0.09, 0.10, 0.12, 0.13, 0.14, 0.14, 0.14, 0.13, 0.13, 0.12, 0.12, 0.11, 0.10, 0.10, 0.09, 0.08], d - 0.01, d + 0.12)
        for x, y, r, v in ((0.86, 0.80, 0.12, 1), (0.96, 0.16, 0.10, 1), (0.74, -0.40, 0.11, -1), (0.24, 0.98, 0.10, -1)):
            volu(c + q * a * x, z + b * y, r * a * 1.5, d, 0.16, q * v, 1.2)
        lungo(SF, curvo([(c + q * a * x, z + b * y) for x, y in ((0.60, 0.72), (0.86, 0.34), (0.82, -0.12), (0.52, -0.62))], 3), 0.075, 0.085, 0.10, d + 0.09, 0.06)
    balla(SF, c, z - b * 0.94, d + 0.08, 0.055, 6)
    tondo_lontano(c, z, a * 0.95, b, d, 0.11)


def nicchia2(D, s, rnd):
    """seconda campata, obliqua: nicchia fra due pilastrini coi rosoni, arco di frutta, pannello a girali col mascherone, cuore in alto e cartiglio in basso."""
    conca(NI, None, 0, 0.50, 6.05, 7.70, 0.44, 0.0)
    valva(0, 7.70, 0.49, 0.0, 0.42, 0.26)
    fila([(-0.50 * math.cos(math.pi * k / 8), -0.42 * math.sin(math.pi * k / 8)) for k in range(9)][::-1], 0.0, 0.07, perla(CF, 7.68, 0.03), 0.05)
    lontana(CO, [(0.76, 6.05), (0.76, 7.75), (0.60, 8.15), (0.0, 8.42), (-0.60, 8.15), (-0.76, 7.75), (-0.76, 6.05), (-0.54, 6.05), (-0.54, 7.70), (-0.35, 8.05), (0.0, 8.20), (0.35, 8.05), (0.54, 7.70), (0.54, 6.05)], 0.0, 0.07)
    for q in LAT:
        x = q * 0.645
        box(CO, x - 0.115, x + 0.115, 6.05, 7.62, -0.05, 0.05)
        linea(CF, rett(x - 0.09, x + 0.09, 6.16, 7.56), 0.022, 0.05, 0.02)
        for z in (6.22, 6.88, 7.46):
            rosone(D, x, z, 0.05, 0.07)
            for u in LAT:
                nastro(SF, [(x, z + u * 0.09), (x + 0.025, z + u * 0.17), (x, z + u * 0.24)], [0.035, 0.05, 0.01], 0.04, 0.075)
        cornicetta(x, 0.125, 7.62, 7.78, 0.06, 0.05)
        # orecchia di fuori: due volute e il filo di scaglie
        volu(q * 0.80, 7.42, 0.065, 0.0, 0.10, q, 1.2)
        volu(q * 0.80, 6.94, 0.055, 0.0, 0.10, -q, 1.2)
        nastro(CO, curvo([(q * 0.78, 7.38), (q * 0.82, 7.2), (q * 0.78, 6.98)], 2), 0.055, -0.01, 0.07)
        lungo(SF, [(q * 0.79, 7.32), (q * 0.79, 7.02)], 0.07, 0.09, 0.09, 0.05, 0.05)
        # arco: ciocche di frutta e di foglie, col vaso all'imposta
        nastro(CO, [(q * 0.56 * math.cos(a), 7.72 + 0.56 * math.sin(a)) for a in (math.pi / 2 * k / 8 for k in range(9))], 0.09, -0.02, 0.05)
        frutta([(q * 0.655 * math.cos(a), 7.86 + 0.60 * math.sin(a)) for a in (0.05 + 0.20 * k for k in range(7))], 0.082, 0.02, rnd, D["foglia"])
        pinnacolo(q * 0.67, 7.79, 0.07, 0.42, False)
        volu(q * 0.16, 8.38, 0.085, 0.02, 0.17, -q, 1.3)
        # pannello coi girali
        for x_, z_, k_, su in ((0.14, 8.55, 0.75, 1), (0.40, 8.50, 0.62, 1), (0.16, 9.20, 0.62, -1)):
            girale(q * x_, z_, k_, 0.03, q, su)
        volu(q * 0.60, 9.18, 0.075, 0.0, 0.10, q, 1.3)
        volu(q * 0.64, 8.62, 0.085, 0.0, 0.10, q, 1.3)
        nastro(CO, curvo([(q * 0.58, 9.14), (q * 0.54, 8.95), (q * 0.60, 8.72)], 2), 0.06, -0.01, 0.07)
        rosone(D, q * 0.62, 8.90, 0.02, 0.07)
        # davanzale spezzato e mensola con la ghirlanda
        cornicetta(q * 0.645, 0.135, 5.87, 6.06, 0.09, 0.04)
        volu(q * 0.60, 5.80, 0.085, 0.0, 0.14, q, 1.3)
        nastro(CO, curvo([(q * 0.62, 5.88), (q * 0.42, 5.82), (q * 0.24, 5.70), (q * 0.12, 5.52)]), 0.12, -0.02, 0.10)
        frutta([(q * (0.24 + 0.40 * t), 5.62 - 0.13 * math.sin(math.pi * t)) for t in (0.05, 0.27, 0.5, 0.73, 0.95)], 0.088, 0.03, rnd)
    prisma(CO, [(-0.58, 8.30), (0.58, 8.30), (0.58, 9.36), (-0.58, 9.36)], -0.02, 0.03)
    posa(SF, D["maschera"], 0, 8.97, 0.04, 0.72)
    posa(SF, D["foglia"], 0, 8.42, 0.05, 0.26, 1, kz=0.36)
    cartiglio_cuore(D, 0, 9.74, 0.54, 0.44, 0.0)
    box(CO, -0.27, 0.27, 5.96, 6.06, -0.03, 0.24)
    fila([(-0.23, 0.0), (-0.23, 0.17), (0.23, 0.17), (0.23, 0.0)], 0.0, 0.08, fogliolina(SF, 5.87, 6.03, 0.0, 0.07))
    cherubino(D, 0, 5.72, 0.05, 0.86)
    mensolina(0, 0.0, 5.02, 5.46, 0.15, 0.13)
    posa(SF, D["foglia"], 0, 5.05, 0.11, 0.22, 1, kz=0.34)
    # cartiglio basso: fondo mistilineo, cartocci e frutta
    prisma(CO, giro(0, 4.28, 0.62, 0.52, 18), -0.02, 0.05)
    prisma(MU, giro(0, 4.28, 0.50, 0.40, 18), 0.0, 0.065)
    linea(CO, giro(0, 4.28, 0.52, 0.42, 18), 0.05, 0.0, 0.11)
    for q in LAT:
        nastro(SF, curvo([(q * 0.08, 4.98), (q * 0.26, 4.86), (q * 0.46, 4.80), (q * 0.64, 4.56), (q * 0.66, 4.30)]), 0.115, -0.01, 0.12)
        volu(q * 0.20, 4.80, 0.08, 0.0, 0.16, -q, 1.3)
        volu(q * 0.64, 4.74, 0.075, 0.0, 0.15, q, 1.3)
        volu(q * 0.62, 4.20, 0.07, 0.0, 0.14, -q, 1.3)
        frutta([(q * x, z) for x, z in ((0.62, 4.05), (0.55, 3.92), (0.42, 3.80), (0.27, 3.73), (0.13, 3.71))], 0.085, 0.02, rnd, D["foglia"])
    balla(SF, 0, 3.66, 0.06, 0.06, 6)
    tondo_lontano(0, 4.30, 0.72, 0.62, 0.0, 0.10)


# ---- portale --------------------------------------------------------------------------------------------------------------------------------
def porta():
    """battenti verde petrolio a riquadri; aperto solo lo sportello in mezzo, dietro si intravede la bussola di legno."""
    d = -0.38
    box(BU, -1.30, 1.30, 1.20, 6.60, -1.9, -1.8)
    for q in LAT:
        box(BU, *tra(q, 1.27, 1.35), 1.20, 6.60, -1.85, -0.5)
    box(BU, -1.30, 1.30, 6.5, 6.6, -1.85, -0.5)
    box(GR, -1.30, 1.30, 1.15, 1.33, -1.85, 0.0)
    box(LO, -0.88, 0.40, 1.33, 3.75, -1.80, -1.55)
    for x0, x1 in ((-0.82, -0.28), (-0.20, 0.34)):
        for z0, z1 in ((1.5, 2.2), (2.35, 3.60)):
            box(LO, x0, x1, z0, z1, -1.56, -1.52)
    col = [(-1.255 + 0.418 * k, -1.255 + 0.418 * (k + 1)) for k in range(6)]
    box(PO, -1.27, 1.27, 4.07, 6.55, d - 0.08, d)
    for q in LAT:
        box(PO, *tra(q, 0.84, 1.27), 1.33, 4.10, d - 0.08, d)
        box(PO, *tra(q, 0.80, 0.86), 1.33, 4.10, d - 0.55, d + 0.01)             # i due sportelli aperti, di taglio
    righe = [(1.42, 1.98), (2.04, 2.82), (2.88, 3.30), (3.36, 4.00), (4.14, 4.60), (4.66, 5.22), (5.28, 5.74), (5.80, 6.46)]
    for z0, z1 in righe:
        for i, (x0, x1) in enumerate(col):
            if z1 < 4.1 and 0 < i < 5:
                continue
            x0, x1 = x0 + 0.045, x1 - 0.045
            anello(PO, rett(x0 + 0.045, x1 - 0.045, z0 + 0.045, z1 - 0.045), rett(x0, x1, z0, z1), [(0, d - 0.01), (0, d + 0.010), (1, d + 0.035), (1, d - 0.01)])
            box(PO, x0 + 0.075, x1 - 0.075, z0 + 0.075, z1 - 0.075, d - 0.02, d + 0.022)
    box(PO, -1.27, 1.27, 4.02, 4.12, d - 0.02, d + 0.05)
    box(PO, -0.022, 0.022, 4.1, 6.55, d, d + 0.045)


def candelabra(D, x, z0, z1, d, k=1.0):
    """ornato che sale lungo uno stipite: cespo, rosoni, mazzetti e bocci."""
    posa(SF, D["foglia"], x, z0, d - 0.01, 0.30 * k, 1, kz=0.34 * k)
    for q in LAT:
        nastro(SF, curvo([(x, z0 + 0.02), (x + q * 0.12 * k, z0 + 0.06), (x + q * 0.15 * k, z0 + 0.20 * k), (x + q * 0.07 * k, z0 + 0.24 * k)], 2), 0.045 * k, d - 0.01, d + 0.04)
    h = z1 - z0 - 0.35 * k
    n = max(2, round(h / (0.62 * k)))
    p = h / n
    for i in range(n):
        z = z0 + 0.35 * k + p * (i + 0.5)
        nastro(SF, [(x, z - p * 0.5), (x, z + p * 0.5)], 0.028 * k, d - 0.01, d + 0.03)
        if i % 2 == 0:
            rosone(D, x, z, d, 0.125 * k)
            for a in range(4):
                t = math.pi / 4 + math.pi / 2 * a
                lca.scaglia(SF, x + 0.13 * k * math.cos(t), z + 0.13 * k * math.sin(t), math.cos(t), math.sin(t), 0.06 * k, 0.10 * k, d, 0.03)
        else:
            posa(SF, D["mazzo"], x, z, d, 0.95 * k)
            posa(SF, D["foglia"], x, z + 0.08 * k, d, 0.24 * k, 1, kz=0.24 * k)
            posa(SF, D["foglia"], x, z - 0.08 * k, d, 0.24 * k, 1, kz=0.24 * k, giro=math.pi)


def portale(D, rnd):
    w = W0
    for s in LAT:
        X = lambda a, b: tra(s, a, b)
        box(MU, *X(1.27, 1.34), 1.33, 6.62, -0.5, w + 0.06)
        # stipite: zoccolo, fascia di perle, fusto a candelabra
        corsa(CO, [(X(1.38, 2.02)[0], w), (X(1.38, 2.02)[0], w + 0.20), (X(1.38, 2.02)[1], w + 0.20), (X(1.38, 2.02)[1], w)], [(0.03, 1.08), (0.03, 1.28), (0.0, 1.34), (0.0, 1.78), (0.03, 1.82), (0.05, 1.90), (0.0, 1.98)], -0.18)
        box(CO, *X(1.31, 1.42), 1.95, 6.60, -0.05, w + 0.08)
        for k in range(42):
            balla(SF, s * 1.365, 2.04 + 0.108 * k, w + 0.08, 0.044, 5)
        box(CO, *X(1.43, 1.93), 1.95, 6.22, -0.05, w + 0.14)
        linea(CF, rett(*X(1.47, 1.89), 2.03, 6.16), 0.03, w + 0.14, 0.03)
        box(CO, *X(1.93, 2.03), 1.95, 6.60, -0.05, w + 0.06)
        candelabra(D, s * 1.68, 2.10, 6.12, w + 0.14, 1.18)
        lontana(SL, rett(*X(1.52, 1.84), 2.10, 6.60), w + 0.1, w + 0.15, False)
        # capitello coi frutti agli angoli e l'aquila di foglie in mezzo
        box(CO, *X(1.44, 1.92), 6.18, 6.66, -0.05, w + 0.14)
        for q in LAT:
            frutta([(s * 1.68 + q * 0.21, z) for z in (6.32, 6.44, 6.55)], 0.085, w + 0.13, rnd)
            posa(SF, D["foglia"], s * 1.68 + q * 0.13, 6.20, w + 0.13, 0.20, 1, kz=0.26)
            nastro(SF, curvo([(s * 1.68, 6.42), (s * 1.68 + q * 0.10, 6.58), (s * 1.68 + q * 0.22, 6.64)], 2), 0.07, w + 0.1, w + 0.22)
        posa(SF, D["maschera"], s * 1.68, 6.50, w + 0.14, 0.62)
        cornicetta(s * 1.68, 0.27, 6.62, 6.74, 0.05, w + 0.14)
        # risalto dell'architrave, dado con la palmetta, cornice forte col vaso
        box(CO, *X(1.42, 1.98), 6.72, 7.02, -0.05, w + 0.20)
        cornicetta(s * 1.70, 0.30, 6.98, 7.14, 0.05, w + 0.20)
        box(CO, *X(1.46, 1.94), 7.10, 7.44, -0.05, w + 0.20)
        box(OM, *X(1.52, 1.88), 7.12, 7.42, w + 0.18, w + 0.205)
        for k in range(-2, 3):
            lca.scaglia(SF, s * 1.70 + 0.065 * k, 7.28 - 0.02 * abs(k), 0.35 * k / 2, 0.93, 0.09, 0.25, w + 0.21, 0.05)
        for q in LAT:
            volu(s * 1.70 + q * 0.09, 7.20, 0.055, w + 0.20, 0.06, q, 1.1)
        pl = [(X(1.50, 1.96)[0], w), (X(1.50, 1.96)[0], w + 0.22), (X(1.50, 1.96)[1], w + 0.22), (X(1.50, 1.96)[1], w)]
        corsa(CO, pl, [(0.0, 7.42), (0.04, 7.45), (0.06, 7.50), (0.06, 7.62), (0.18, 7.69), (0.26, 7.70), (0.27, 7.78), (0.33, 7.83), (0.33, 7.87), (0.0, 7.90)], -0.22)
        fila(pl, 0.06, 0.085, dente(CF, 7.51, 7.61, 0.07))
        lungo(CF, [(pl[1][0] - 0.12, 7.655), (pl[2][0] + 0.12, 7.655)], 0.07, 0.07, 0.07, w + 0.36, 0.04)
        vaso_fiori(D, s * 1.72, 7.88, w + 0.22, 0.94)
    # architrave: fogliame, due fasce col filo di dentelli, mensola a volute in mezzo
    box(CO, -1.45, 1.45, 6.55, 7.0, -0.5, w + 0.10)
    lungo(SF, [(-1.38, 6.62), (0.0, 6.62)], 0.10, 0.13, 0.13, w + 0.09, 0.06)
    lungo(SF, [(1.38, 6.62), (0.0, 6.62)], 0.10, 0.13, 0.13, w + 0.09, 0.06)
    pl = [(-1.44, w + 0.10), (1.44, w + 0.10)]
    corsa(CO, pl, [(0.0, 6.70), (0.025, 6.71), (0.025, 6.80), (0.05, 6.82), (0.05, 6.93), (0.09, 6.98), (0.14, 7.02), (0.14, 7.08), (0.0, 7.10)], -0.2)
    fila(pl, 0.05, 0.07, dente(CF, 6.94, 7.0, 0.05))
    fila(pl, 0.02, 0.07, perla(CF, 6.80, 0.022))
    for q in LAT:
        volu(q * 0.16, 6.72, 0.115, w + 0.12, 0.17, q, 1.5)
        nastro(CO, curvo([(q * 0.20, 6.66), (q * 0.03, 6.85), (q * 0.10, 7.02), (q * 0.24, 7.10)]), 0.10, w + 0.05, w + 0.26)
        nastro(SF, curvo([(q * 0.18, 7.11), (q * 0.42, 7.06), (q * 0.58, 7.11)], 2), 0.05, w + 0.1, w + 0.24)
    posa(SF, D["foglia"], 0, 6.60, w + 0.22, 0.22, 1, kz=0.44)
    # tondo ovale con la ghirlanda di fiori
    conca_ovale(0, 8.05, 0.42, 0.50, w)
    anello(CO, giro(0, 8.05, 0.42, 0.50, 24), giro(0, 8.05, 0.51, 0.59, 24), [(0, w - 0.05), (0, w + 0.07), (0.5, w + 0.11), (1, w + 0.08), (1, w)])
    lontana(SL, giro(0, 8.05, 0.70, 0.78, 14), w, w + 0.12)
    lontana(NI, giro(0, 8.05, 0.42, 0.50, 12), w, w + 0.13, False)
    g = [(0.60 * math.cos(a), 8.05 + 0.68 * math.sin(a)) for a in (math.pi * 2 * k / 26 for k in range(26)) if not (abs(math.cos(a)) < 0.25)]
    frutta(g, 0.105, w + 0.03, rnd, D["foglia"])
    for k in range(0, len(g), 3):
        rosone(D, g[k][0], g[k][1], w + 0.13, 0.105)
    for q in LAT:                                          # chiave di sopra e coppa di sotto
        volu(q * 0.10, 8.68, 0.085, w + 0.04, 0.22, q, 1.3)
        nastro(CO, curvo([(q * 0.17, 7.48), (q * 0.20, 7.34), (q * 0.10, 7.18), (q * 0.02, 7.14)], 2), 0.09, w, w + 0.24)
    prisma(CO, [(-0.15, 7.50), (0.15, 7.50), (0.18, 7.36), (0.09, 7.16), (-0.09, 7.16), (-0.18, 7.36)], w, w + 0.18)
    posa(SF, D["foglia"], 0, 7.14, w + 0.16, 0.24, 1, kz=0.36)
    # putti, volute grandi ai lati, nastro che pende
    for s in LAT:
        S = lambda pts: spec(s, pts)
        posa(SC, D["putto"], s * -0.80, 7.72, w + 0.10, 0.98, s)
        nastro(CO, curvo(S([(1.16, 7.98), (1.24, 7.70), (1.22, 7.42), (1.06, 7.22), (0.84, 7.18)])), [0.06, 0.07, 0.08, 0.10, 0.11, 0.12, 0.13, 0.13, 0.13, 0.12, 0.11, 0.10, 0.09], w, w + 0.17)
        volu(s * 1.17, 7.44, 0.09, w + 0.03, 0.18, s, 1.3)
        volu(s * 1.33, 7.26, 0.07, w + 0.03, 0.14, s, 1.2)
        volu(s * 0.66, 7.20, 0.08, w + 0.03, 0.17, -s, 1.2)
        lungo(SF, curvo(S([(1.10, 7.38), (0.94, 7.26), (0.74, 7.22)]), 3), 0.08, 0.11, 0.12, w + 0.14, 0.05)
        for k, (za, zb) in enumerate(((7.62, 7.20), (7.52, 7.15))):
            nastro(SF, curvo(S([(0.86 - 0.02 * k, za), (0.74 - 0.03 * k, 7.34 - 0.04 * k), (0.50 - 0.03 * k, zb + 0.02), (0.20, zb + 0.04)])), 0.05, w + 0.08, w + 0.23 - 0.03 * k)
        for z, x in ((8.36, 1.02), (8.18, 0.98), (8.40, 0.82)):
            girale(s * x, z, 0.42, w + 0.02, s)
        rosone(D, s * 1.08, 8.42, w + 0.02, 0.08)
    frontone_portale(D, rnd)
    lontana(CO, [(-1.25, 7.1), (1.25, 7.1), (1.15, 8.5), (0.70, 8.6), (0.0, 8.9), (-0.70, 8.6), (-1.15, 8.5)], w, w + 0.10)


def conca_ovale(c, z, a, b, w):
    """fondo a scodella del tondo."""
    v = [kit.P(c + a * r * math.cos(t), z + b * r * math.sin(t), w - 0.02 - 0.26 * math.sqrt(max(0.0, 1 - r * r))) for r in (1.0, 0.85, 0.55) for t in (2 * math.pi * k / 20 for k in range(20))] + [kit.P(c, z, w - 0.28)]
    f = [[j * 20 + i, j * 20 + (i + 1) % 20, j * 20 + 20 + (i + 1) % 20, j * 20 + 20 + i] for j in range(2) for i in range(20)] + [[40 + i, 40 + (i + 1) % 20, 60] for i in range(20)]
    o = len(v)
    v += [kit.P(c + a * math.cos(2 * math.pi * k / 20), z + b * math.sin(2 * math.pi * k / 20), w - 0.34) for k in range(20)]
    f += [[i, o + i, o + (i + 1) % 20, (i + 1) % 20] for i in range(20)] + [[o + i for i in range(20)]]
    kit.add(NI, v, f)


def frontone_portale(D, rnd):
    w = W0
    # arco ribassato con le spalle dritte
    arc = [(-1.30, 8.47), (-0.86, 8.47)] + [(0.98 * math.sin(e), 8.0 + 0.98 * math.cos(e)) for e in (-1.06 + 2.12 * k / 16 for k in range(17))] + [(0.86, 8.47), (1.30, 8.47)]
    arc = [p for i, p in enumerate(arc) if i == 0 or math.dist(p, arc[i - 1]) > 0.02]
    prisma(MU, [(-1.12, 7.9), (1.12, 7.9), (1.12, 8.30), (0.80, 8.30), (0.55, 8.64), (0.0, 8.86), (-0.55, 8.64), (-0.80, 8.30), (-1.12, 8.30)], w - 0.05, w + 0.02)
    sagoma(CO, arc, [(-0.24, 0.05), (-0.17, 0.07), (-0.16, 0.13), (-0.10, 0.18), (-0.09, 0.26), (-0.03, 0.31), (0.0, 0.31), (0.012, 0.05)], w, -0.10)
    lungo(CF, [(x * 0.90, 8.0 + (z - 8.0) * 0.90) for x, z in arc[2:-2]], 0.062, 0.075, 0.085, w + 0.05, 0.05)
    lontana(CO, arc + [(x * 0.80, z - 0.2) for x, z in arc[::-1]], w, w + 0.24)
    for s in LAT:
        S = lambda pts: spec(s, pts)
        vasetto(s * 1.10, 8.47, w + 0.16, 0.92)
        # girali appoggiati sull'arco
        for x, z, r, v in ((0.84, 8.80, 0.095, 1), (0.50, 9.20, 0.115, -1)):
            volu(s * x, z, r, w + 0.05, 0.18, s * v, 1.5)
        nastro(CO, curvo(S([(0.96, 8.70), (0.74, 8.84), (0.58, 8.92), (0.42, 9.04), (0.40, 9.26)])), 0.10, w + 0.02, w + 0.17)
        posa(SF, D["foglia"], s * 0.68, 8.90, w + 0.08, 0.22, 1, kz=0.28, giro=-s * 0.35)
        posa(SF, D["foglia"], s * 0.36, 9.02, w + 0.08, 0.22, 1, kz=0.30, giro=-s * 0.2)
    # chiave col cherubino
    prisma(CO, [(-0.14, 8.66), (0.14, 8.66), (0.20, 9.12), (-0.20, 9.12)], w, w + 0.33)
    cherubino(D, 0, 8.96, w + 0.30, 0.80)
    # stemma francescano: scudo accartocciato, corona di roselline, la croce con le due braccia, la corona
    scudo = [(-0.27, 9.98), (0.27, 9.98), (0.30, 9.75), (0.22, 9.45), (0.0, 9.28), (-0.22, 9.45), (-0.30, 9.75)]
    prisma(CO, [(x * 1.18, 9.64 + (z - 9.64) * 1.10) for x, z in scudo], w - 0.02, w + 0.12)
    prisma(NI, scudo, w, w + 0.125)
    box(SF, -0.022, 0.022, 9.36, 9.93, w + 0.10, w + 0.18)
    box(SF, -0.12, 0.12, 9.80, 9.845, w + 0.10, w + 0.18)
    posa(SC, D["braccia"], 0, 9.62, w + 0.12, 0.98)
    for q in LAT:
        for x, z in curvo([(q * 0.29, 9.92), (q * 0.29, 9.70), (q * 0.20, 9.46), (q * 0.06, 9.32)], 4):
            balla(SF, x, z, w + 0.14, 0.032, 5)
        nastro(CO, curvo([(q * 0.24, 10.08), (q * 0.36, 9.98), (q * 0.33, 9.80), (q * 0.38, 9.62), (q * 0.28, 9.40), (q * 0.12, 9.24)]), 0.085, w, w + 0.18)
        volu(q * 0.36, 9.66, 0.07, w + 0.04, 0.17, q, 1.3)
        volu(q * 0.20, 10.06, 0.075, w + 0.04, 0.20, -q, 1.3)
    prisma(CO, [(-0.30, 10.10), (0.30, 10.10), (0.36, 10.34), (0.18, 10.26), (0.0, 10.36), (-0.18, 10.26), (-0.36, 10.34)], w, w + 0.24)
    fila([(-0.31, w), (-0.31, w + 0.24), (0.31, w + 0.24), (0.31, w)], 0.0, 0.10, fogliolina(SF, 10.10, 10.32, 0.0, 0.06))
    lontana(SL, [(-0.36, 9.25), (0.36, 9.25), (0.36, 10.34), (-0.36, 10.34)], w, w + 0.18)


def vasetto(x, z, d, k=1.0):
    lca.vasetto(x, z, d, k)
    lontano_tornito(CO, x, d, [(z, 0.17 * k), (z + 0.18 * k, 0.09 * k), (z + 0.42 * k, 0.21 * k), (z + 0.75 * k, 0.03 * k)])


# ---- attico -------------------------------------------------------------------------------------------------------------------------------------
def attico(D):
    pl = due(AT)
    dietro = [(9.22, -2.40), (8.45, -2.40), (8.45, -1.9), (6.2, -0.95), (0.0, -0.95)]
    lastra(MA, (pl[:-1] + dietro + [(-x, d) for x, d in dietro[::-1]][1:-1])[::-1], 13.4, 15.9)
    corsa(CO, pl, [(0.12, 13.4), (0.12, 14.18), (0.10, 14.22), (0.04, 14.30), (0.0, 14.36)], -0.25)
    corsa(SP, pl, [(0.125, 13.98), (0.125, 14.185), (0.10, 14.23), (0.02, 14.35)], -0.2)
    corsa(CO, pl, [(0.0, 15.80), (0.03, 15.83), (0.05, 15.90), (0.11, 15.96), (0.12, 16.0), (0.12, 16.07), (0.0, 16.11)], -0.25)
    corsa(SP, pl, [(0.10, 15.98), (0.126, 16.0), (0.126, 16.075), (0.0, 16.13)], -0.25)
    for s in LAT:
        with piano((3.52, 0.30), (5.13, 0.30), s):
            pannello(0.62, 14.62, 15.40)
        with piano((6.42, -0.06), (7.72, -0.86), s):
            pannello(0.52, 14.62, 15.40)
        # busto d'angelo col suo cappello, sopra la colonna
        x, d = s * 2.69, 0.68
        corsa(CO, [(x - 0.33, d - 0.30), (x - 0.33, d + 0.27), (x + 0.33, d + 0.27), (x + 0.33, d - 0.30)], [(0.0, 16.08), (0.0, 16.24), (-0.04, 16.30), (-0.04, 16.34)], -0.27)
        box(MA, x - 0.24, x + 0.24, 16.3, 17.34, d - 0.28, d - 0.02)
        posa(SC, D["busto"], x, 16.40, d + 0.02, 1.34, s)
        for q in LAT:
            volu(x + q * 0.27, 16.45, 0.10, d + 0.02, 0.18, q, 1.4)
        corsa(SP, [(x - 0.24, d - 0.28), (x - 0.24, d + 0.12), (x + 0.24, d + 0.12), (x + 0.24, d - 0.28)], [(0.03, 17.28), (0.09, 17.33), (0.09, 17.41), (-0.04, 17.50), (-0.12, 17.60), (-0.14, 17.82)], -0.2)
        lontana(CO, [(x - 0.30, 16.1), (x + 0.30, 16.1), (x + 0.27, 17.4), (x - 0.27, 17.4)], d - 0.2, d + 0.16)
        # pezzo a volute sopra la lesena d'angolo
        c, d = s * 8.72, -1.12
        box(MA, c - 0.40, c + 0.40, 16.05, 17.10, d - 0.55, d - 0.05)
        prisma(CO, [(c - 0.60, 16.08), (c + 0.60, 16.08), (c + 0.55, 16.24), (c + 0.62, 16.62), (c + 0.44, 16.82), (c - 0.44, 16.82), (c - 0.62, 16.62), (c - 0.55, 16.24)], d - 0.2, d + 0.06)
        for q in LAT:
            volu(c + q * 0.36, 16.55, 0.21, d + 0.05, 0.12, q, 1.8)
            nastro(SF, curvo([(c + q * 0.12, 16.14), (c + q * 0.10, 16.36), (c + q * 0.20, 16.44)], 2), 0.09, d, d + 0.15)
            posa(SF, D["foglia"], c + q * 0.60, 16.30, d + 0.03, 0.22, 1, kz=0.34, giro=-q * 0.5)
        for k, n in enumerate((2, 3, 2, 1)):
            for i in range(n):
                balla(SF, c + 0.09 * (i - (n - 1) / 2), 16.70 - 0.09 * k, d + 0.12, 0.055, 5)
        posa(SF, D["foglia"], c, 16.66, d + 0.08, 0.26, 1, kz=0.26)
        corsa(SP, [(c - 0.42, d - 0.55), (c - 0.42, d), (c + 0.42, d), (c + 0.42, d - 0.55)], [(0.0, 17.05), (0.04, 17.10), (0.12, 17.24), (0.12, 17.34), (-0.05, 17.42), (-0.20, 17.50)], -0.25)
    # cartiglio in mezzo: ovale sdraiato con gli ovoli e i cartocci
    w = 0.36
    ovale = [(0.94 * math.copysign(abs(math.cos(t)) ** 0.62, math.cos(t)), 15.20 + 0.36 * math.copysign(abs(math.sin(t)) ** 0.75, math.sin(t))) for t in (2 * math.pi * k / 28 for k in range(28))]
    prisma(CO, ovale, w - 0.02, w + 0.03)
    linea(CO, ovale, 0.07, w, 0.09)
    lungo(SF, [(x * 0.90, 15.20 + (z - 15.20) * 0.80) for x, z in ovale + ovale[:1]], 0.11, 0.085, 0.08, w + 0.02, 0.05)
    for q in LAT:
        for v in LAT:
            volu(q * 0.95, 15.20 + v * 0.25, 0.095, w, 0.13, q * v, 1.4)
            volu(q * 0.82, 15.20 + v * 0.37, 0.065, w, 0.11, -q * v, 1.2)
        nastro(SF, curvo([(q * 1.0, 15.40), (q * 1.12, 15.28), (q * 1.04, 15.20), (q * 1.12, 15.10), (q * 1.0, 15.0)], 2), 0.06, w - 0.01, w + 0.08)
    lontana(CO, giro(0, 15.20, 1.12, 0.42, 12), w, w + 0.06)


def pannello(h, z0, z1):
    """specchiatura mistilinea: angoli incavati e un seno in basso."""
    e = 0.13
    pts = [(-h, z0 + e), (-h, z1 - e)] + [(-h + e, z1 - e), (-h + e, z1), (h - e, z1), (h - e, z1 - e), (h, z1 - e), (h, z0 + e), (h - e, z0 + e), (h - e * 1.6, z0), (0.16, z0), (0.0, z0 - 0.07), (-0.16, z0), (-h + e * 1.6, z0), (-h + e, z0 + e)]
    linea(CF, pts, 0.055, 0.0, 0.035)


# ---- ordine alto ---------------------------------------------------------------------------------------------------------------------------------
def ordine_alto(D):
    ar = arco_vano(0, 16.22, 19.66, 1.13, 16)
    solido(MA, rett(-2.5, 2.5, 15.95, 23.6), [(ar, None)], -0.55, U0)
    for s in LAT:
        solido(MA, rett(*tra(s, 3.35, 5.25), 15.95, 23.6), [(arco_vano(s * NA, 17.72, 19.62, 0.44), None)], -0.55, U1)
        lesena(D, *tra(s, 2.38, 2.99), 0.42, 6, False)
        lesena(D, *tra(s, 3.0, 3.43), 0.33, 4, False)
        lesena(D, *tra(s, 5.17, 5.93), 0.33, 7, False)
        box(MA, *tra(s, 2.40, 3.42), 15.95, 23.6, -0.55, 0.28)
        box(MA, *tra(s, 5.17, 5.95), 15.95, 23.6, -0.55, 0.25)
        lastra(MA, [(s * x, d) for x, d in ((5.95, -0.95), (5.95, 0.29), (6.29, 0.0), (6.29, -0.95))][::s], 15.95, 23.6)
        with piano(*UO, s) as h:
            lesena(D, -h + 0.02, h - 0.03, -0.03, 4, False)
        nicchia3(D, s)
        voluta(D, s)
    # dietro il muro: liscio
    for s in LAT:
        box(LA, *tra(s, 1.35, 6.30), 13.8, 23.6, -0.95, -0.50)
    box(LA, -1.4, 1.4, 20.9, 23.6, -0.95, -0.50)
    box(LA, -1.4, 1.4, 13.8, 16.2, -0.95, -0.50)
    cornicione(due(U), YC, (22.80, 23.28, YT), 0.48, 0.08)
    pl = due(U)
    lastra(SP, [(x, d) for x, d in scosta(pl, 0.40)][::-1], YT - 0.10, YT + 0.05)


def nicchia3(D, s):
    """nicchie di sopra: conchiglia, cappello con le orecchie, frontone a volute col vaso, sedile su una mensola intagliata."""
    c, w = s * NA, U1
    X = lambda q, a: c + q * a
    conca(MA, None, c, 0.44, 17.72, 19.62, 0.32, w)
    valva(c, 19.62, 0.435, w, 0.30)
    for q in LAT:
        linea(CO, curvo([(X(q, 0.72), 17.95), (X(q, 0.72), 19.55)], 2), 0.05, w, 0.03, False)
        rosone(D, X(q, 0.74), 18.75, w, 0.055)
        # cappello: sale a orecchie dall'arco fino alla cornice
        nastro(CO, curvo([(X(q, 0.72), 19.60), (X(q, 0.70), 19.86), (X(q, 0.52), 20.02), (X(q, 0.38), 20.14), (X(q, 0.36), 20.38)]), 0.09, w - 0.02, w + 0.07)
        volu(X(q, 0.66), 20.06, 0.075, w, 0.09, q, 1.2)
        # frontone a volute con le foglie
        nastro(CO, curvo([(X(q, 0.70), 21.10), (X(q, 0.64), 21.30), (X(q, 0.50), 21.46), (X(q, 0.32), 21.44), (X(q, 0.24), 21.32)]), 0.12, w, w + 0.18)
        volu(X(q, 0.31), 21.28, 0.115, w + 0.02, 0.21, -q, 1.5)
        lungo(SF, curvo([(X(q, 0.70), 21.26), (X(q, 0.54), 21.50), (X(q, 0.32), 21.54)], 3), 0.085, 0.11, 0.12, w + 0.10, 0.07)
        volu(X(q, 0.67), 21.17, 0.07, w + 0.02, 0.19, q, 1.2)
        # mensola: due volute contrapposte e il rosone in mezzo
        volu(X(q, 0.26), 17.12, 0.12, w, 0.15, q, 1.6)
        volu(X(q, 0.50), 17.18, 0.09, w, 0.13, -q, 1.4)
        nastro(CO, curvo([(X(q, 0.14), 17.44), (X(q, 0.36), 17.34), (X(q, 0.56), 17.32), (X(q, 0.70), 17.46)]), 0.085, w - 0.02, w + 0.10)
        nastro(SF, curvo([(X(q, 0.40), 17.02), (X(q, 0.26), 16.86), (X(q, 0.10), 16.74)], 2), 0.10, w - 0.02, w + 0.10)
        rosone(D, X(q, 0.64), 17.20, w + 0.02, 0.06)
    kit.wedge(CO, c - 0.11, c + 0.11, [(w, 20.02), (w + 0.12, 20.02), (w + 0.17, 20.20), (w + 0.12, 20.36), (w + 0.16, 20.55), (w, 20.55)])
    box(CO, c - 0.46, c + 0.46, 20.40, 20.88, w - 0.05, w + 0.06)
    cornicetta(c, 0.40, 20.38, 20.50, 0.09, w + 0.04)
    box(CO, c - 0.17, c + 0.17, 20.50, 20.86, w, w + 0.14)
    for q in LAT:
        girale(X(q, 0.22), 20.56, 0.55, w + 0.06, q)
        for k in (-1, 0, 1):
            box(OM, c + 0.09 * k - 0.02, c + 0.09 * k + 0.02, 20.55, 20.80, w + 0.13, w + 0.145)
    cornicetta(c, 0.60, 20.84, 21.10, 0.17, w + 0.05)
    lontana(CO, [(c - 0.72, 21.10), (c + 0.72, 21.10), (c + 0.50, 21.46), (c + 0.15, 21.40), (c - 0.15, 21.40), (c - 0.50, 21.46)], w, w + 0.17)
    vaso_fiori(D, c, 21.10, w + 0.17, 0.84)
    # sedile
    corsa(CO, [(c - 0.26, w - 0.1), (c - 0.26, w + 0.16), (c + 0.26, w + 0.16), (c + 0.26, w - 0.1)], [(-0.03, 17.46), (-0.03, 17.62), (0.0, 17.66), (0.05, 17.72), (0.05, 17.80), (0.0, 17.82)], -0.18)
    box(OM, c - 0.16, c + 0.16, 17.50, 17.60, w + 0.12, w + 0.135)
    rosone(D, c, 17.18, w + 0.04, 0.15)
    posa(SF, D["foglia"], c, 16.62, w + 0.03, 0.26, 1, kz=0.36)
    balla(SF, c, 16.60, w + 0.06, 0.06, 6)
    lontana(CO, [(c - 0.70, 17.45), (c + 0.70, 17.45), (c + 0.60, 17.10), (c + 0.20, 16.80), (c, 16.58), (c - 0.20, 16.80), (c - 0.60, 17.10)], w, w + 0.10)


VOL = ((6.33, 0.0), (7.98, -1.02))                         # il piano della voluta: dalla lesena alta al pilastrino d'angolo


def voluta(D, s):
    """il fianco dell'ordine alto: muro incavato che scende al pilastrino, con l'orlo rilevato e la fascia di pigne."""
    with piano(*VOL, s) as h:
        # la coordinata va da -h (lesena, a destra) a +h (pilastrino); a sinistra e' rovesciata
        x = lambda t: s * (-h + 2 * h * t)
        cur = curvo([(0.10, 21.6), (0.10, 20.4), (0.13, 19.4), (0.23, 18.3), (0.42, 17.35), (0.68, 16.65), (1.0, 16.22)], 4)
        pts = [(x(t), z) for t, z in cur]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):       # a strisce: il profilo e' concavo
            if abs(xb - xa) > 1e-3:
                prisma(MA, [(xa, 15.98), (xb, 15.98), (xb, zb), (xa, za)], -0.55, 0.0)
        box(MA, *sorted((x(0.0) - s * 0.05, x(0.10))), 15.98, 21.6, -0.55, 0.0)
        nastro(CO, pts, 0.14, -0.60, 0.07)
        nastro(SP, [(a + s * 0.05, z + 0.055) for a, z in pts[8:]], 0.05, -0.61, 0.075)
        for k in range(22):                                # pigne e foglie una sull'altra
            z = 18.35 + 0.115 * k
            balla(SF, x(0.045), z, 0.03, 0.062 if k % 2 else 0.05, 5)
            for q in LAT:
                lca.scaglia(SF, x(0.045) + q * 0.075, z, q * 0.6, 0.8, 0.07, 0.11, 0.0, 0.05)


def finestrone(D):
    w = U0
    d = -0.10
    solido(VT, arco_vano(0, 16.22, 19.66, 1.13, 16), [], d - 0.06, d - 0.03)
    # telaio: due montanti forti in croce, squadrette sottili
    top = lambda x: 19.66 + math.sqrt(max(0.0, 1.10 ** 2 - x * x))
    box(LG, -0.055, 0.055, 16.22, 20.77, d - 0.08, d + 0.05)
    for z in (17.94, 19.60):
        box(LG, -1.12, 1.12, z - 0.055, z + 0.055, d - 0.08, d + 0.05)
    for q in LAT:
        box(LG, *tra(q, 1.05, 1.13), 16.22, 19.66, d - 0.08, d + 0.03)
        for x in (0.39, 0.72):
            box(LG, *tra(q, x - 0.014, x + 0.014), 16.22, top(x), d - 0.04, d + 0.0)
    arco(LG, 0, 19.66, 1.13, 1.13, 0.08, d - 0.08, d + 0.03, 18)
    box(LG, -1.13, 1.13, 16.22, 16.32, d - 0.08, d + 0.03)
    for z in (16.80, 17.37, 18.35, 18.77, 19.18, 20.02, 20.40):
        h = 1.10 if z < 19.66 else math.sqrt(1.10 ** 2 - (z - 19.66) ** 2)
        box(LG, -h, h, z - 0.014, z + 0.014, d - 0.04, d + 0.0)
    # mostra: archivolto liscio, stipiti con la candelabra, perle, orecchie a voluta
    arco(CO, 0, 19.66, 1.14, 1.14, 0.10, -0.5, w + 0.05, 24)
    arco(CF, 0, 19.66, 1.23, 1.23, 0.05, w - 0.02, w + 0.09, 24)
    for q in LAT:
        X = lambda a, b: tra(q, a, b)
        box(CO, *X(1.13, 1.27), 16.12, 19.54, -0.5, w + 0.05)
        cornicetta(q * 1.20, 0.09, 19.52, 19.68, 0.05, w + 0.04)
        box(CO, *X(1.30, 1.72), 16.12, 21.0, w - 0.05, w + 0.06)
        box(CF, *X(1.62, 1.72), 16.12, 20.98, w, w + 0.10)
        candelabra(D, q * 1.45, 16.24, 19.50, w + 0.06, 0.80)
        lontana(SL, rett(*X(1.34, 1.58), 16.24, 20.9), w + 0.05, w + 0.08, False)
        for k in range(15):
            balla(SF, q * 1.45 + 0.05 * (k % 2 * 2 - 1), 19.66 + 0.085 * k, w + 0.08, 0.048, 5)
        rosone(D, q * 1.62, 20.72, w + 0.10, 0.09)
        balla(SF, q * 1.62, 20.50, w + 0.10, 0.06, 6)
        # pennacchio coi girali
        for a, z, k in ((1.0, 20.36, 0.55), (0.72, 20.66, 0.40), (1.06, 20.66, 0.38), (0.40, 20.78, 0.24)):
            girale(q * a, z, k, w + 0.03, q)
        volu(q * 1.86, 19.20, 0.10, w, 0.13, q, 1.5)
        nastro(CO, curvo([(q * 1.78, 19.40), (q * 1.96, 19.24), (q * 1.90, 18.85), (q * 1.80, 18.50), (q * 1.93, 18.15), (q * 1.84, 17.85), (q * 1.75, 17.80)]), 0.075, w - 0.02, w + 0.08)
        volu(q * 1.84, 18.02, 0.09, w, 0.13, -q, 1.5)
        lungo(SF, [(q * 1.79, 19.0), (q * 1.79, 18.25)], 0.075, 0.09, 0.10, w + 0.02, 0.06)
        # trabeazione: capitellino, fregio a foglie, cornice
        posa(SF, D["foglia"], q * 1.52, 20.88, w + 0.10, 0.22, 1, kz=0.26)
        box(CO, *X(1.32, 1.72), 20.96, 21.20, w - 0.05, w + 0.12)
        lungo(SF, [(q * 1.28, 21.11), (q * 0.22, 21.11)], 0.115, 0.17, 0.16, w + 0.05, 0.06)
        # le due mezze volute del frontone e la rampa di foglie
        nastro(CO, curvo([(q * 1.66, 21.50), (q * 1.56, 21.78), (q * 1.36, 22.10), (q * 1.06, 22.32), (q * 0.74, 22.28), (q * 0.57, 22.02)]), [0.10, 0.12, 0.13, 0.14, 0.15, 0.16, 0.16, 0.16, 0.16, 0.15, 0.15, 0.14, 0.14, 0.13, 0.12, 0.11], w, w + 0.22)
        volu(q * 0.82, 21.96, 0.25, w + 0.02, 0.24, -q, 1.9)
        volu(q * 1.52, 21.62, 0.09, w + 0.02, 0.22, q, 1.3)
        lungo(SF, curvo([(q * 1.70, 21.68), (q * 1.52, 22.04), (q * 1.24, 22.34), (q * 0.90, 22.44)], 4), 0.13, 0.17, 0.18, w + 0.12, 0.08)
        nastro(CO, curvo([(q * 1.42, 21.49), (q * 1.24, 21.66), (q * 1.04, 21.68)], 2), 0.09, w, w + 0.16)
        lontana(CO, spec(q, [(1.72, 21.46), (0.56, 21.46), (0.56, 22.10), (0.92, 22.38), (1.36, 22.18)]), w, w + 0.17)
        # risalto della cornice sopra i pilastrini
        corsa(CO, spec(q, [(1.28, w), (1.28, w + 0.14), (1.70, w + 0.14), (1.70, w)])[::q], CORN, -0.12)
        corsa(SP, spec(q, [(1.28, w), (1.28, w + 0.14), (1.70, w + 0.14), (1.70, w)])[::q], [(0.10, 21.40), (0.145, 21.42), (0.145, 21.47), (0.0, 21.50)], -0.12)
    CORNICE = [(-1.66, w), (-1.66, w + 0.05), (1.66, w + 0.05), (1.66, w)]
    box(CO, -1.72, 1.72, 20.96, 21.02, w - 0.05, w + 0.08)
    box(CO, -1.34, 1.34, 21.0, 21.22, w - 0.05, w + 0.05)
    corsa(CO, CORNICE, CORN, -0.12)
    corsa(SP, CORNICE, [(0.10, 21.40), (0.145, 21.42), (0.145, 21.47), (0.0, 21.50)], -0.12)
    fila(CORNICE[1:3], 0.03, 0.095, dente(CF, 21.23, 21.29, 0.045))
    lontana(CO, [(1.27, 16.1), (1.72, 16.1), (1.72, 21.2), (-1.72, 21.2), (-1.72, 16.1), (-1.27, 16.1), (-1.27, 19.66)] + [(-1.27 * math.cos(a), 19.66 + 1.27 * math.sin(a)) for a in (math.pi * k / 10 for k in range(1, 10))] + [(1.27, 19.66)], w, w + 0.07)
    kit.wedge(CO, -0.12, 0.12, [(w, 20.62), (w + 0.12, 20.62), (w + 0.17, 20.78), (w + 0.12, 20.94), (w + 0.18, 21.18), (w, 21.18)])
    posa(SF, D["foglia"], 0, 20.76, w + 0.13, 0.22, 1, kz=0.40)
    corsa(CO, [(-0.22, w), (-0.22, w + 0.30), (0.22, w + 0.30), (0.22, w)], [(0.04, 21.46), (0.04, 21.56), (0.0, 21.61), (0.0, 21.84), (0.04, 21.88), (0.05, 21.95), (0.0, 21.97)], -0.2)
    rosone(D, 0, 21.72, w + 0.30, 0.08)
    posa(SC, D["figura"], 0, 21.95, w + 0.15, 0.74)


CORN = [(0.0, 21.18), (0.02, 21.22), (0.03, 21.29), (0.09, 21.34), (0.10, 21.39), (0.14, 21.42), (0.14, 21.47), (0.0, 21.50)]        # cornice del finestrone


# ---- gradinata -----------------------------------------------------------------------------------------------------------------------------------
GRAD = [(1.60, 1.95, 2.45), (1.93, 2.12, 2.85), (2.26, 2.30, 3.25), (2.59, 2.48, 3.65), (2.92, 2.66, 4.05)]        # fronte, mezza fronte, mezza larghezza al muro
ALZ = 0.222


def gradinata():
    box(GR, -1.42, 1.42, 1.0, 1.33, -0.6, 0.62)
    for i, (f, a, b) in enumerate(GRAD):
        z = ALZ * (5 - i)
        pl = lambda o: [(-b - o, -0.1), (-b - o, f - (b - a) * 0.95 + 0.0), (-a - o * 0.4, f + o), (a + o * 0.4, f + o), (b + o, f - (b - a) * 0.95), (b + o, -0.1)]
        lastra(GR, pl(0.0)[::-1], z - ALZ - (0.4 if i == 4 else 0.02), z - 0.05)
        lastra(GR, pl(0.03)[::-1], z - 0.055, z)
    for s in LAT:                                          # i due corrimano di ferro
        p = [(s * 1.98, 2.16, 1.10), (s * 2.12, 2.20, 1.12), (s * 2.35, 2.12, 1.15), (s * 3.78, 1.24, 1.32), (s * 3.95, 1.18, 1.34), (s * 3.93, 1.08, 1.34)]
        for a, b in zip(p, p[1:]):
            tube(FE, a, b, 0.017, seg=5)
        tube(FE, (s * 2.35, 1.0, 1.15), (s * 2.35, 2.12, 1.15), 0.016, seg=5)
        tube(FE, (s * 3.72, 0.1, 1.31), (s * 3.72, 1.27, 1.31), 0.016, seg=5)


# ---- aula, presbiterio, cappelle, annesso ------------------------------------------------------------------------------------------------------------
AS = (-0.45, -0.40)                                        # mezzo del lato davanti dell'aula, alla gronda
AD = (-0.055, -0.9985)                                     # verso il fondo
GRONDA, COLMO = 21.70, 24.0
OTT = [(-4.3, 0.0), (4.3, 0.0), (7.75, 4.9), (7.75, 17.4), (4.5, 23.6), (-4.6, 23.6), (-8.4, 17.4), (-8.1, 5.1)]
SUD = [(-9.12, -2.2), (-13.37, -27.72)]                    # il fianco sul vicolo


def aula_p(x, t):
    """dal piano dell'aula (x di traverso, t verso il fondo) alla pianta della facciata."""
    return AS[0] - AD[1] * x + AD[0] * t, AS[1] + AD[0] * x * 1.0 + AD[1] * t


def aula():
    v = [aula_p(x, t) for x, t in OTT]                     # da sinistra a destra di chi guarda ogni lato
    muro = scosta_chiusa(v, -0.42)
    lastra(LA, muro, 13.0, GRONDA - 0.2)
    n = len(v)
    for i in range(1, n):                                  # davanti (lato 0) c'e' la facciata
        with piano(muro[i], muro[(i + 1) % n]) as h:
            for a, b, z0, z1 in ((-h, -h + 0.75, 13.6, 21.2), (h - 0.75, h, 13.6, 21.2), (-h + 0.7, h - 0.7, 19.85, 21.2), (-h + 0.7, h - 0.7, 13.6, 14.6)):
                box(LA, a, b, z0, z1, -0.1, 0.07)
            if h > 5:
                for x in (-3.0, 3.0):
                    finestra(x, 15.6, 18.4, 0.75, 0.0)
    pl = muro[1:] + muro[:1]
    corsa(CC, pl, [(0.0, 21.0), (0.05, 21.06), (0.08, 21.16), (0.08, 21.36), (0.26, 21.44), (0.30, 21.52), (0.40, 21.60), (0.42, 21.70), (0.0, 21.74)], -0.3)
    fila(pl, 0.08, 0.30, dente(CC, 21.18, 21.34, 0.12, 0.55))
    # tetto di coppi: otto falde
    col = [aula_p(0, 6.2), aula_p(0, 17.2)]
    fuori = scosta_chiusa(v, 0.04)
    vv = [kit.P(x, GRONDA + 0.02, d) for x, d in fuori] + [kit.P(x, COLMO, d) for x, d in col]
    A_, B_ = n, n + 1
    f = [[0, 1, A_], [1, 2, A_], [2, 3, B_, A_], [3, 4, B_], [4, 5, B_], [5, 6, B_], [6, 7, A_, B_], [7, 0, A_], list(range(n))[::-1]]
    kit.add(TE, vv, f)
    for i in range(n):
        k = col[0] if i in (0, 1, 2, 7) else col[1]
        tube(TE, (fuori[i][0], GRONDA + 0.05, fuori[i][1]), (k[0], COLMO + 0.03, k[1]), 0.09, seg=5)
    tube(TE, (col[0][0], COLMO + 0.03, col[0][1]), (col[1][0], COLMO + 0.03, col[1][1]), 0.11, seg=5)


def scosta_chiusa(v, o):
    """poligono chiuso spostato di o in fuori (v in senso antiorario visto dall'alto con d verso chi guarda)."""
    n, out = len(v), []
    cx, cd = sum(p[0] for p in v) / n, sum(p[1] for p in v) / n
    for i in range(n):
        a, b, c = v[i - 1], v[i], v[(i + 1) % n]
        na, nb = [], []
        for p, q, r in ((a, b, na), (b, c, nb)):
            l = math.dist(p, q)
            m = ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)
            if m[0] * ((p[0] + q[0]) / 2 - cx) + m[1] * ((p[1] + q[1]) / 2 - cd) < 0:
                m = (-m[0], -m[1])
            r.extend(m)
        k = 1 + na[0] * nb[0] + na[1] * nb[1]
        out.append((b[0] + o * (na[0] + nb[0]) / k, b[1] + o * (na[1] + nb[1]) / k))
    return out


def finestra(c, z0, z1, w, d=0.0, sbarre=True, legno=False):
    box(VT if legno else BU, c - w, c + w, z0, z1, d, d + 0.02)
    for a, b, p, q in ((c - w - 0.16, c - w, z0 - 0.1, z1 + 0.16), (c + w, c + w + 0.16, z0 - 0.1, z1 + 0.16), (c - w, c + w, z1, z1 + 0.16)):
        box(CC, a, b, p, q, d - 0.03, d + 0.08)
    box(CC, c - w - 0.22, c + w + 0.22, z0 - 0.20, z0, d - 0.03, d + 0.14)
    if sbarre:
        for k in range(1, 4):
            x = c - w + 2 * w * k / 4
            box(FE, x - 0.015, x + 0.015, z0, z1, d + 0.02, d + 0.045)
        for k in range(1, 4):
            z = z0 + (z1 - z0) * k / 4
            box(FE, c - w, c + w, z - 0.015, z + 0.015, d + 0.02, d + 0.045)
    if legno:
        for a, b, p, q in ((c - 0.03, c + 0.03, z0, z1), (c - w, c - w + 0.05, z0, z1), (c + w - 0.05, c + w, z0, z1), (c - w, c + w, z0, z0 + 0.06), (c - w, c + w, z1 - 0.06, z1), (c - w, c + w, (z0 + z1) / 2 - 0.025, (z0 + z1) / 2 + 0.025)):
            box(LG, a, b, p, q, d + 0.01, d + 0.05)


BASSO, ANN = 13.90, 17.45
CORPO = [(9.1, -2.2), (9.1, -4.7), (9.1, -22.1), (6.46, -22.14), (3.09, -27.1), (3.09, -35.87), (-8.86, -35.87), (-8.96, -28.47), (-13.37, -27.72), (-9.12, -2.2)]


def corpi():
    lastra(LA, CORPO, -0.5, BASSO - 0.05)
    lastra(TT, CORPO, BASSO - 0.06, BASSO)
    # fianco sul vicolo: muro liscio, cornice bassa, tre finestrelle alte
    with piano(SUD[1], SUD[0]) as h:
        corsa(CC, [(-h, 0.0), (h, 0.0)], [(0.0, 13.30), (0.05, 13.36), (0.12, 13.46), (0.12, 13.58), (0.0, 13.62)], -0.3)
        box(LA, -h, h, 13.55, 14.25, -0.35, 0.0)
        box(SP, -h, h, 14.22, 14.29, -0.37, 0.02)
        box(ZO, -h, h, -0.5, 1.1, -0.1, 0.07)
        for x in (-8.6, -2.0, 4.6):
            finestra(x, 9.2, 11.0, 0.55)
        finestra(-10.5, 2.4, 3.5, 0.45)
        finestra(-10.5, 5.9, 7.3, 0.40, sbarre=False, legno=True)
        finestra(-7.6, 5.9, 7.3, 0.40, sbarre=False, legno=True)
    # presbiterio: poco piu' alto delle cappelle, tetto piano col parapetto
    pr = [(-8.86, -35.87), (3.09, -35.87), (3.09, -25.0), (-8.86, -25.0)]
    lastra(LA, pr, BASSO - 0.2, 15.4)
    corsa(CC, [(3.09, -25.0), (3.09, -35.87), (-8.86, -35.87), (-8.86, -25.0)], [(0.0, 14.9), (0.04, 14.95), (0.12, 15.04), (0.12, 15.16), (0.0, 15.2)], -0.3)
    corsa(LA, [(3.09, -25.0), (3.09, -35.87), (-8.86, -35.87), (-8.86, -25.0)], [(0.0, 15.15), (0.0, 15.85)], -0.30)
    corsa(SP, [(3.09, -25.0), (3.09, -35.87), (-8.86, -35.87), (-8.86, -25.0)], [(0.02, 15.83), (0.02, 15.90)], -0.32)
    lastra(TT, [(-8.7, -35.7), (2.9, -35.7), (2.9, -25.0), (-8.7, -25.0)], 15.35, 15.42)
    # annesso a destra: tre piani di muro liscio, cornice a meta', finestre, edicola
    sag = [(9.05, -4.68), (13.55, -4.68), (13.62, -22.1), (9.05, -22.1)]
    lastra(LA, sag, -0.5, ANN - 0.55)
    lastra(TT, sag, ANN - 0.56, ANN - 0.50)
    corsa(LA, sag[-1:] + sag, [(0.0, ANN - 0.7), (0.0, ANN)], -0.35)
    giro_ = [(9.05, -4.68), (13.55, -4.68), (13.62, -22.1)]
    corsa(CC, giro_, [(0.0, 13.30), (0.04, 13.34), (0.07, 13.42), (0.20, 13.52), (0.22, 13.66), (0.0, 13.72)], -0.3)
    corsa(SP, giro_, [(0.15, 13.60), (0.225, 13.62), (0.225, 13.67), (0.0, 13.75)], -0.3)
    corsa(SP, sag[-1:] + sag, [(0.0, ANN - 0.10), (0.06, ANN - 0.07), (0.06, ANN + 0.02), (0.0, ANN + 0.05)], -0.35)
    with piano((9.2, -4.68), (13.55, -4.68)):
        o = -11.375
        for a, b, z0, z1 in ((9.25, 9.50, -0.4, 17.2), (12.45, 13.5, -0.4, 17.2), (9.25, 13.2, 16.80, 17.25), (9.25, 13.2, 13.05, 13.4), (9.25, 13.2, 8.50, 9.15)):
            box(LA, a + o, b + o, z0, z1, -0.05, 0.05)       # le fasce che lasciano tre riquadri un po' rientrati
        box(SP, 9.50 + o, 12.45 + o, 9.10, 9.17, 0.0, 0.055)
        x0, x1, z0, z1 = 10.32 + o, 11.34 + o, 13.85, 14.74    # finestrella con la grata
        box(BU, x0, x1, z0, z1, 0.0, 0.02)
        for k in range(1, 5):
            x = x0 + (x1 - x0) * k / 5
            box(FE, x - 0.014, x + 0.014, z0, z1, 0.02, 0.05)
        for k in range(1, 4):
            z = z0 + (z1 - z0) * k / 4
            box(FE, x0, x1, z - 0.014, z + 0.014, 0.02, 0.05)
        box(CC, x0 - 0.22, x1 + 0.22, z1, z1 + 0.22, -0.05, 0.07)
        finestra(10.95 + o, 4.36, 6.08, 0.45, sbarre=False, legno=True)
        cornicetta(10.95 + o, 0.66, 6.24, 6.42, 0.12, 0.05)
        edicola(10.98 + o)
    with piano((13.55, -4.68), (13.62, -22.1)) as h:
        for x in (-5.6, 0.0, 5.6):
            for z0, z1 in ((3.0, 4.8), (8.2, 10.4)):
                finestra(x, z0, z1, 0.50)
            finestra(x, 14.4, 15.7, 0.45)
    cancellata()


def edicola(c):
    """nicchia devozionale con lo sportello a vetri ad arco: dentro, un rilievo chiaro (una figura generica)."""
    solido(CC, arco_vano(c, 1.72, 3.22, 0.78, 14), [(arco_vano(c, 1.86, 3.20, 0.54, 14), -0.12)], -0.12, 0.09)
    arco(CC, c, 3.22, 0.70, 0.70, 0.09, 0.05, 0.14, 14)
    prisma(OM, arco_vano(c, 1.86, 3.20, 0.53, 12), -0.13, -0.04)
    linea(LG, arco_vano(c, 1.90, 3.20, 0.50, 12), 0.075, 0.0, 0.05)
    posa(SC, D_["figura"], c, 1.98, 0.0, 0.88)
    box(CC, c - 0.86, c + 0.86, 1.58, 1.74, -0.05, 0.16)


def cancellata():
    """ringhiera su un cordolo, a filo del fianco della facciata, con l'oleandro dietro."""
    y = -2.35
    box(GR, 9.3, 13.75, -0.4, 0.22, y - 0.16, y + 0.16)
    box(GR, 13.43, 13.75, -0.4, 0.22, -4.7, y)
    for z in (0.40, 1.55):
        box(FE, 9.3, 13.62, z - 0.02, z + 0.02, y - 0.02, y + 0.02)
        box(FE, 13.57, 13.61, z - 0.02, z + 0.02, -4.7, y)
    for k in range(31):
        x = 9.42 + 0.14 * k
        box(FE, x - 0.011, x + 0.011, 0.2, 1.68, y - 0.011, y + 0.011)
    for k in range(1, 16):
        box(FE, 13.58, 13.602, 0.2, 1.68, y - 0.15 * k - 0.011, y - 0.15 * k + 0.011)
    rnd = random.Random(7)
    lathe(BU, 10.9, -3.5, 0.0, [(0.0, 0.10), (0.7, 0.07)], seg=6)
    for k in range(70):
        a, r, z = rnd.random() * 6.28, 0.62 * math.sqrt(rnd.random()), 0.45 + 1.35 * rnd.random()
        r *= math.sqrt(max(0.1, 1 - ((z - 1.1) / 0.8) ** 2))
        balla(VD, 10.9 + r * math.cos(a), z, -3.5 + r * math.sin(a), 0.17 + 0.08 * rnd.random(), 5)
    lontano_tornito(VD, 10.9, -3.5, [(0.4, 0.3), (0.9, 0.72), (1.4, 0.7), (1.9, 0.2)], 7)


# ---- campanile a vela -------------------------------------------------------------------------------------------------------------------------------------
CX, CF_, CR = 7.42, -2.55, -4.05                           # mezzo, faccia davanti e dietro


def campanile():
    """due archi con le campane, dietro la facciata a destra."""
    cime = [(-1.92, 24.02), (-1.24, 23.98), (0.0, 24.84), (1.24, 23.98), (1.92, 24.02)]
    x = lambda a: CX + a
    box(LK, x(-1.95), x(1.95), 13.6, 19.70, CR, CF_)
    pl = [(x(-1.95), CR), (x(-1.95), CF_), (x(1.95), CF_), (x(1.95), CR), (x(-1.95), CR)]
    corsa(CC, pl, [(0.0, 19.25), (0.05, 19.32), (0.08, 19.45), (0.20, 19.56), (0.22, 19.70), (0.0, 19.78)], -0.3)
    corsa(SP, pl, [(0.16, 19.62), (0.225, 19.64), (0.225, 19.71), (0.0, 19.80)], -0.3)
    box(LK, x(-1.88), x(1.88), 19.70, 20.48, CR + 0.05, CF_ - 0.05)
    box(SP, x(-1.90), x(1.90), 20.42, 20.52, CR + 0.02, CF_ - 0.02)
    a0, a1 = -0.72, 0.76
    bordo = [(x(-1.86), 20.40), (x(1.86), 20.40)] + [(x(a), z - 0.05) for a, z in cime[::-1]]
    solido(LK, bordo, [(arco_vano(x(a), 20.52, 22.80, 0.44, 12), None) for a in (a0, a1)], CR + 0.10, CF_ - 0.08)
    for a in (a0, a1):                                     # imposte
        for q in LAT:
            box(CC, *sorted((x(a) + q * 0.42, x(a) + q * 0.62)), 22.72, 22.84, CR + 0.06, CF_ - 0.03)
        # ceppo di legno, campana e battaglio
        z, d = 22.55, (CF_ + CR) / 2
        box(LO, x(a) - 0.46, x(a) + 0.46, z - 0.05, z + 0.10, d - 0.09, d + 0.09)
        box(LO, x(a) - 0.18, x(a) + 0.18, z + 0.08, z + 0.26, d - 0.08, d + 0.08)
        lathe(BR, x(a), d, z - 0.98, [(0.0, 0.36), (0.05, 0.37), (0.12, 0.32), (0.30, 0.255), (0.60, 0.215), (0.78, 0.19), (0.88, 0.11), (0.93, 0.02)], seg=14)
        lathe(BU, x(a), d, z - 0.99, [(0.0, 0.34), (0.02, 0.33)], seg=10)
        lathe(FE, x(a), d, z - 1.12, [(0.0, 0.03), (0.06, 0.06), (0.14, 0.03), (0.4, 0.02)], seg=6)
    tube(FE, (x(-1.2), 21.05, CF_ - 0.3), (x(1.24), 21.05, CF_ - 0.3), 0.018, seg=4)
    sagoma_doppia(cime, x)


def sagoma_doppia(cime, x):
    """la cornice a M del campanile, che sporge davanti, dietro e sui fianchi."""
    sp = [(x(a * (1.055 if abs(a) > 1.5 else 1.0)), z) for a, z in cime]
    for z0, z1, o in ((-0.16, -0.06, 0.05), (-0.08, 0.04, 0.12)):
        v = [kit.P(a + (o if i == 4 else -o if i == 0 else 0), z + dz, d) for d in (CR + 0.10 - o, CF_ - 0.08 + o) for dz in (z0, z1) for i, (a, z) in enumerate(sp)]
        f = []
        for i in range(4):
            f += [[i, i + 1, 5 + i + 1, 5 + i], [10 + i + 1, 10 + i, 15 + i, 15 + i + 1], [5 + i, 5 + i + 1, 15 + i + 1, 15 + i], [i + 1, i, 10 + i, 10 + i + 1]]
        f += [[0, 5, 15, 10], [4, 14, 19, 9]]
        kit.add(CC if o < 0.1 else SP, v, f)


# ---- collisioni ----------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in LAT:                                      # muro in due meta': in mezzo c'e' il vano della porta
            for m, o, z0, z1, a in ((ZO, 0.14, -0.5, 3.1, 1.27), (MU, 0.0, 3.0, 13.0, 1.29)):
                pl = scosta([(a, W0)] + FIL[2:], o)
                pl = [(s * x, d) for x, d in [(a, -2.6)] + pl + [(pl[-1][0], -2.6)]]
                lastra(m, pl[::-s], z0, z1)
        box(MU, -1.3, 1.3, 6.55, 13.0, -1.0, W0)
        pl = scosta(due(T), 0.62)
        lastra(CO, ([(pl[0][0], -2.6)] + pl + [(pl[-1][0], -2.6)])[::-1], 12.95, 13.75)
        for s in LAT:
            box(ZO, *tra(s, 2.0, 3.35), -0.4, 3.1, 0.0, 1.2)
            box(LE, *tra(s, 2.24, 3.1), 3.0, 13.0, 0.0, 1.0)
            box(CO, *tra(s, 2.29, 3.09), 13.6, 17.3, 0.0, 1.0)
            box(MA, *tra(s, 8.2, 9.22), 13.6, 17.4, -2.3, -1.05)
            lastra(MA, [(s * x, d) for x, d in ((6.4, -0.9), (6.4, -0.1), (7.9, -1.0), (8.3, -1.7))][::s], 13.6, 16.6)
        lastra(MA, [(-6.3, -0.95), (6.3, -0.95), (6.0, 0.4), (-6.0, 0.4)], 13.6, YT)
        # gradini: rampa liscia al posto degli scalini
        (f0, a0, b0), (f1, a1, b1) = GRAD[0], GRAD[-1]
        alto = [(-b0, 0.0), (-b0, f0 - (b0 - a0)), (-a0, f0), (a0, f0), (b0, f0 - (b0 - a0)), (b0, 0.0)]
        e = 0.30
        basso = [(-b1 - e, 0.0), (-b1 - e, f1 - (b1 - a1) + 0.05), (-a1, f1 + e), (a1, f1 + e), (b1 + e, f1 - (b1 - a1) + 0.05), (b1 + e, 0.0)]
        v = [kit.P(x, 1.11, d) for x, d in alto] + [kit.P(x, -0.03, d) for x, d in basso]
        kit.add(GR, v, [[0, 1, 2, 3, 4, 5]] + [[i, 6 + i, 7 + i, 1 + i] for i in range(5)] + [[5, 11, 6, 0], [11, 10, 9, 8, 7, 6]])
        kit.wedge(GR, -1.42, 1.42, [(-0.6, 1.0), (0.95, 1.0), (0.95, 1.11), (0.62, 1.33), (-0.6, 1.33)])
        box(PO, -1.30, 1.30, 1.0, 6.6, -1.0, -0.38)
        lastra(LA, CORPO, -0.5, BASSO)
        lastra(LA, [(-8.86, -35.87), (3.09, -35.87), (3.09, -25.0), (-8.86, -25.0)], BASSO - 0.2, 15.8)
        lastra(LA, [(9.05, -4.68), (13.55, -4.68), (13.62, -22.1), (9.05, -22.1)], -0.5, ANN)
        v = [aula_p(x, t) for x, t in OTT]
        lastra(LA, scosta_chiusa(v, -0.42), 13.0, GRONDA)
        c = [aula_p(0, 6.2), aula_p(0, 17.2)]
        vv = [kit.P(x, GRONDA - 0.1, d) for x, d in v] + [kit.P(x, COLMO, d) for x, d in c]
        kit.add(TE, vv, [[0, 1, 8], [1, 2, 8], [2, 3, 9, 8], [3, 4, 9], [4, 5, 9], [5, 6, 9], [6, 7, 8, 9], [7, 0, 8], list(range(8))[::-1]])
        box(LK, CX - 1.95, CX + 1.95, 13.6, 20.5, CR, CF_)
        for a, b in ((-1.86, -1.16), (-0.28, 0.32), (1.20, 1.86)):
            box(LK, CX + a, CX + b, 20.4, 23.0, CR + 0.1, CF_ - 0.1)
        box(LK, CX - 1.95, CX + 1.95, 22.9, 24.3, CR + 0.1, CF_ - 0.1)
        box(FE, 9.2, 13.7, -0.4, 1.7, -2.5, -2.2)
        box(FE, 13.45, 13.7, -0.4, 1.7, -4.7, -2.4)
    solo_urto(f)


D_ = {}


def tinte_lontane():
    """due texture per la versione da lontano: le scanalature e il fogliame disegnati al posto di quelli modellati."""
    rng, n = np.random.default_rng(1687), 128
    x, z = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    u = np.abs((x * 8) % 1 - 0.5) * 2                      # 0 in mezzo al solco, 1 sul listello
    solchi = np.where(u > 0.66, 1.03, 0.72 + 0.16 * u)
    riga = np.floor(z * 4)
    a, b = (x * 5 + 0.5 * (riga % 2)) % 1 - 0.5, (z * 4) % 1
    largo = 0.49 * np.sqrt(np.clip(1.02 - b ** 2.4, 0, 1))
    foglie = np.where(np.abs(a) < largo, 1.12 - 0.42 * (np.abs(a) / largo) ** 2 - 0.10 * (np.abs(a) < 0.05), 0.60)
    return {m: salva(m, np.clip(np.array(kit.COLORS[m]) * (k * (1 + 0.10 * nuvole(rng, n, 8)))[..., None], 0, 1), FILE) for m, k in ((LS, solchi), (SL, foglie))}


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
    D_.update(D)
    rnd = random.Random(1691)
    ordine_basso(D)
    cornicione(due(T), ZC, (12.20, 12.88, 13.68), 0.69)
    pl = due(T)
    lastra(SP, ([(-9.2, -2.4)] + scosta(pl, 0.55) + [(9.2, -2.4)])[::-1], 13.55, 13.72)
    for s in LAT:
        nicchia1(D, s, rnd)
        with piano(*OB2, s):
            nicchia2(D, s, rnd)
    porta()
    portale(D, rnd)
    attico(D)
    ordine_alto(D)
    finestrone(D)
    gradinata()
    aula()
    corpi()
    campanile()
    masse()
    for m in (LS, SL):                                     # materiali usati solo da lontano: un sassolino murato li fa esistere
        box(m, -0.02, 0.02, 12.0, 12.04, -0.5, -0.46)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.5
    ob["lod1_fermi"] = ",".join((MU, MA, LE, ZO, NI, LA, LK, TE, TT, GR, VT))
    ob["lod1_via"] = ",".join((LI, SO, CF, SF, OM, VD))    # al loro posto le sagome semplici messe con lontana()
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1691, {
        SC: r(0.07), SF: r(0.07), CO: r(0.10), CF: r(0.08), LI: r(0.11), SO: r(0.09), OM: r(0.05, 0.0), SP: r(0.24, 0.05), NI: ("conci", 128, 5, 3, 0.05, 0.88, 0.08), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.08), PO: r(0.12, 0.012),
        LG: r(0.10, 0.004), VT: r(0.12, 0.0), FE: r(0.05, 0.0), CC: r(0.14, 0.01), TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.08), TT: ("conci", 128, 6, 6, 0.06, 0.88, 0.10), BR: r(0.20, 0.02), BU: r(0.05, 0.0), LO: r(0.10, 0.0), VD: r(0.22, 0.0)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, larghi, var, macchie, buchi, giunto, seme in ((MU, 13, 34, 0.030, 0.09, 160, 0.90, 4), (MA, 13, 34, 0.026, 0.06, 60, 0.92, 5), (LE, 13, 40, 0.028, 0.10, 100, 0.92, 6), (ZO, 9, 40, 0.050, 0.14, 900, 0.86, 7), (LA, 17, 34, 0.045, 0.16, 260, 0.90, 9), (LK, 13, 32, 0.05, 0.18, 420, 0.88, 11)):
        img[nome] = soleto.conci(nome, corsi, larghi, var, macchie, buchi, giunto, seme)
    img.update(tinte_lontane())
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
