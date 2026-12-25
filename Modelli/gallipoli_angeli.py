"""
Chiesa di Santa Maria degli Angeli a Gallipoli (Oratorio Confraternale, 1663) sulla Riviera Nazario Sauro: facciata bianca con due porte, il
pannello di maioliche, il fastigio a volute con quel che resta degli angeli e la croce di pietra; il fianco coi finestroni murati su Via Angeli; a sinistra il muro
del cortile. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_angeli.blend --python Modelli/gallipoli_angeli.py [-- bozza]
    blender -b Modelli/gallipoli_angeli.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto con la macchina ricostruita, pianta di OpenStreetMap, Carta Tecnica, ortofoto di più anni (Tools/sorgenti/gallipoli_angeli/misure.json).
Fonti e stime: LEGGIMI.md. Le maioliche sono ridipinte in gallipoli_angeli_maiolica.py.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso la strada (0 = filo del muro fra le lesene), z = 0 alla
quota del terreno nel punto del luogo (5 m dietro la facciata); la strada davanti ai gradini sta 6-10 cm più in basso.
"""
import json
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

import galatina_san_biagio as gsb  # noqa: E402
import gallipoli_angeli_figure as figure  # noqa: E402
import gallipoli_angeli_maiolica as maiolica  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_san_biagio import intonaco, morbida  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla  # noqa: E402
from lecce_grazia import aperto  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, solido, volto  # noqa: E402

ID = "gallipoli_angeli"
N, FILE = "gan_", "gallipoli_an_"
LAT = (-1, 1)

MU, ML, MF, CR, CO, SP, FA, FS, SC, ED, VA, OV, TO, PO, PB, MS, GR, GN, AL, CB, BA, GH, CM, PC, NF, GU, TE, PV, M1, M2, TG, LT, VT, FE, RI, BU, ST, LF = (N + n for n in (
    "muro", "lesene", "fianco", "crema", "cornicione", "colmo", "fastigio", "fastigio_fondo", "scolpito", "edicola", "vasi", "ovali", "tondi", "porta", "bugne", "marmo", "gradini", "naso", "alzate", "cordolo",
    "basole", "ghisa", "cortile", "portone", "finestroni", "guaina", "terrazzo", "pavimento", "maiolica_su", "maiolica_giu", "targhe", "lettere", "vetro", "ferro", "ruggine", "buio", "statua", "lesene_fianco"))
kit.COLORS.update({
    MU: (0.875, 0.868, 0.85), ML: (0.875, 0.868, 0.85), MF: (0.855, 0.843, 0.82), LF: (0.86, 0.815, 0.74), CR: (0.875, 0.775, 0.635), CO: (0.70, 0.595, 0.465), SP: (0.555, 0.525, 0.465), FA: (0.77, 0.72, 0.63), FS: (0.80, 0.765, 0.69), SC: (0.765, 0.71, 0.615),
    ED: (0.725, 0.665, 0.565), VA: (0.655, 0.58, 0.485), OV: (0.885, 0.835, 0.735), TO: (0.875, 0.868, 0.85), PO: (0.15, 0.095, 0.08), PB: (0.25, 0.155, 0.125), MS: (0.90, 0.885, 0.86), GR: (0.735, 0.625, 0.545), GN: (0.80, 0.74, 0.715),
    AL: (0.87, 0.78, 0.655), CB: (0.735, 0.635, 0.51), BA: (0.68, 0.60, 0.50), GH: (0.062, 0.064, 0.07), CM: (0.895, 0.835, 0.735), PC: (0.135, 0.085, 0.066), NF: (0.715, 0.695, 0.655), GU: (0.56, 0.285, 0.235), TE: (0.80, 0.775, 0.725),
    PV: (0.60, 0.55, 0.48), M1: (0.7, 0.8, 0.9), M2: (0.4, 0.5, 0.7), TG: (0.90, 0.895, 0.87), LT: (0.155, 0.15, 0.17), VT: (0.60, 0.62, 0.58), FE: (0.17, 0.17, 0.175), RI: (0.45, 0.285, 0.185), BU: (0.055, 0.05, 0.047), ST: (0.60, 0.505, 0.385)})
kit.TILE.update({MU: 6.0, ML: 6.0, MF: 7.0, CR: 3.0, CO: 1.8, SP: 1.4, FA: 1.8, FS: 2.0, SC: 1.4, ED: 1.4, VA: 1.2, OV: 2.0, TO: 1.0, PO: 1.0, PB: 1.0, MS: 1.0, GR: 1.6, GN: 1.0, AL: 3.0, CB: 1.6, BA: 1.8, GH: 1.0, CM: 5.0, PC: 1.4, NF: 3.0,
                 GU: 4.0, TE: 4.0, PV: 2.4, M1: 1.90, M2: 1.90, TG: 1.0, LT: 1.0, VT: 1.0, FE: 1.0, RI: 1.0, BU: 1.0, ST: 1.2, LF: 5.0})
A, B = (-12.0, -5.0), (12.0, -5.0)
for k_, v_ in dict(CO=CO, CF=SC, SC=SC, SF=SC, FILE=FILE, GIU=0.0).items():
    setattr(gsb, k_, v_)

# ---- quote e piante -----------------------------------------------------------------------------------------------------------------
XF, XI, DL, DR = 4.74, 3.53, 0.13, -1.35                    # facciata, bordo interno delle lesene, loro sporgenza, dove finisce il risvolto di lato
Z1, Z2, Z3 = 9.42, 10.16, 10.45                             # marcapiano, sotto e sopra il cornicione
FP = -0.10                                                  # piano del fastigio
PORTE = (-1.915, 1.89)
FIANCO = ((4.68, DR), (4.10, -20.50))                       # Via Angeli non è a squadra: il muro rientra di quasi due gradi
SINISTRO = ((-4.48, -20.30), (-4.68, DR))
CORT = (-8.93, -XF)                                         # muro del cortile
GRADI = [(3.47, 1.25, 0.86), (3.82, 1.52, 0.67), (4.19, 1.82, 0.49), (4.53, 2.06, 0.30)]     # mezza larghezza, fronte, quota
CASO = random.Random(1663)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


@contextmanager
def parete(p, q):
    """lavora sul muro che va da p a q (pianta), con p a sinistra di chi lo guarda da fuori."""
    prima = volto(p[0], p[1], math.atan2(p[1] - q[1], q[0] - p[0]))
    yield math.dist(p, q)
    kit.frame[:] = prima


def arco(x, z, r, n=9, k=1.0):
    return [(x + r * math.cos(math.pi * i / n), z + k * r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def due(f, *a):
    for s in LAT:
        f(s, *a)


# ---- facciata -----------------------------------------------------------------------------------------------------------------------
OVALE = [(0.0, 8.375), (-0.13, 8.32), (-0.215, 8.21), (-0.27, 8.03), (-0.315, 8.03), (-0.345, 7.86), (-0.45, 7.62), (-0.555, 7.38), (-0.60, 7.17), (-0.565, 7.02), (-0.46, 6.93), (-0.31, 6.875), (-0.285, 6.82), (-0.13, 6.735), (0.0, 6.70)]
OVALE = OVALE + [(-x, z) for x, z in OVALE[-2:0:-1]]
GIRO = [(-XF, DR), (-XF, DL), (-XI, DL), (-XI, 0.0), (XI, 0.0), (XI, DL), (XF, DL), (XF, DR)]


def facciata():
    fori = [(rett(c - 0.527, c + 0.527, 0.90, 3.17), None) for c in PORTE] + [([(s * 1.965 + x, z) for x, z in OVALE], -0.022) for s in LAT]
    solido(MU, rett(-XF + 0.05, XF - 0.05, -0.8, Z2 + 0.05), fori, -0.45, 0.0)
    for s in LAT:                                          # fondo degli ovali e il tondo bianco
        prisma(OV, [(s * 1.965 + x * 1.01, 7.5 + (z - 7.5) * 1.01) for x, z in OVALE], -0.06, -0.018)
        prisma(TO, [(s * 1.965 + 0.20 * math.cos(a), 7.31 + 0.175 * math.sin(a)) for a in (2 * math.pi * k / 18 for k in range(18))], -0.03, 0.006)
        pl = [(-XF, DR), (-XF, DL), (-XI, DL), (-XI, -0.1)] if s < 0 else [(XI, -0.1), (XI, DL), (XF, DL), (XF, DR)]
        corsa(ML, pl, [(0.0, -0.8), (0.0, Z2 + 0.05)], -0.3)
    corsa(CR, GIRO, [(0.0, Z1 - 0.01), (0.022, Z1), (0.028, Z1 + 0.025), (0.060, Z1 + 0.185), (0.078, Z1 + 0.19), (0.078, Z1 + 0.225), (0.0, Z1 + 0.245)], -0.2)
    corsa(CO, GIRO, [(0.0, Z2 - 0.01), (0.022, Z2), (0.030, Z2 + 0.03), (0.075, Z2 + 0.062), (0.105, Z2 + 0.068), (0.110, Z2 + 0.095), (0.165, Z2 + 0.13), (0.215, Z2 + 0.18), (0.222, Z2 + 0.195), (0.245, Z2 + 0.198), (0.275, Z2 + 0.235),
                     (0.325, Z2 + 0.262), (0.330, Z2 + 0.285)], -0.35)
    corsa(SP, GIRO, [(0.322, Z2 + 0.283), (0.325, Z2 + 0.294), (0.05, Z2 + 0.315)], -0.35)
    # segni sul muro: buchi dei ponteggi e intonaco saltato
    for x, z in ((-4.06, 5.69), (-3.96, 5.69), (4.12, 5.45), (4.22, 5.45), (-2.95, 6.9), (-4.35, 3.6), (0.62, 4.5), (3.1, 6.1), (-2.75, 5.2)):
        prisma(BU, [(x + 0.016 * math.cos(a), z + 0.016 * math.sin(a)) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)], DL * (abs(x) > XI) - 0.02, DL * (abs(x) > XI) + 0.003)


def porta(c):
    a, h, t = 0.527, 3.17, 0.745
    # mostra a fasce
    d_ = [(c - a, 0.885), (c - a, h), (c + a, h), (c + a, 0.885)]
    f_ = [(c - t, 0.885), (c - t, h + 0.215), (c + t, h + 0.215), (c + t, 0.885)]
    aperto(CR, d_, f_, [(0, -0.40), (0, 0.022), (0.30, 0.024), (0.33, 0.036), (0.62, 0.038), (0.66, 0.056), (0.78, 0.066), (0.90, 0.066), (0.94, 0.046), (1, 0.046), (1, -0.05)])
    box(CR, c - t, c + t, h + 0.20, 3.62, -0.05, 0.034)     # fregio liscio
    pl = [(c - t, -0.05), (c - t, 0.034), (c + t, 0.034), (c + t, -0.05)]
    corsa(CR, pl, [(0.0, 3.585), (0.018, 3.592), (0.055, 3.615), (0.085, 3.655), (0.115, 3.665), (0.120, 3.690), (0.170, 3.700), (0.172, 3.742), (0.200, 3.765), (0.232, 3.785), (0.236, 3.812), (0.0, 3.822)], -0.10)
    # timpano
    z0, z1, w = 3.812, 4.252, 1.01
    prisma(CR, [(c - 0.86, z0), (c + 0.86, z0), (c, z1 - 0.06)], -0.05, 0.036)
    aperto(CR, [(c - 0.60, z0), (c, z1 - 0.175), (c + 0.60, z0)], [(c - w, z0 - 0.002), (c, z1), (c + w, z0 - 0.002)],
           [(0, 0.03), (0, 0.075), (0.22, 0.085), (0.24, 0.125), (0.44, 0.135), (0.46, 0.185), (0.70, 0.195), (0.74, 0.225), (0.96, 0.250), (1, 0.262), (1, -0.05)])
    # soglia
    box(MS, c - t - 0.045, c + t + 0.045, 0.862, 0.892, -0.42, 0.075)
    # battenti a formelle
    P = -0.25
    box(PO, c - a - 0.01, c + a + 0.01, 0.885, h + 0.01, P - 0.06, P)
    box(BU, c - 0.004, c + 0.004, 0.90, h, P, P + 0.026)
    for s in LAT:
        x0, x1 = sorted((c + s * 0.006, c + s * a))
        z0, n = 1.035, 8
        pz, px_ = (h - 0.03 - z0) / n, (x1 - x0 - 0.05) / 2
        for i in range(3):                                 # montanti e traverse
            e = x0 + 0.025 + i * px_
            box(PO, e - 0.018, e + 0.018, 0.90, h, P, P + 0.022)
        for j in range(n + 1):
            box(PO, x0, x1, z0 + j * pz - 0.017, z0 + j * pz + 0.017, P, P + 0.024)
        box(PO, x0, x1, 0.90, z0, P, P + 0.020)
        box(PB, x0 + 0.02, x1 - 0.02, 0.94, 0.955, P, P + 0.028)
        for i in range(2):
            for j in range(n):
                x, z = x0 + 0.025 + (i + 0.5) * px_, z0 + (j + 0.5) * pz
                w0, h0, w1, h1 = px_ / 2 - 0.020, pz / 2 - 0.019, px_ / 2 - 0.062, pz / 2 - 0.068
                v = [kit.P(x + p * w0, z + q * h0, P + 0.006) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(x + p * w1, z + q * h1, P + 0.034) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                kit.add(PO, v, [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[4, 5, 6, 7]])
                for p in LAT:                              # le quattro borchie quadrate
                    for q in LAT:
                        box(PB, *sorted((x + p * 0.006, x + p * (w1 - 0.004))), *sorted((z + q * 0.006, z + q * (h1 - 0.004))), P + 0.030, P + 0.046)


ZM0, ZM1, XM = 5.224, 8.063, 0.945                          # il riquadro delle maioliche
TAGLIO = ZM0 + (ZM1 - ZM0) * 7 / 15


def pannello():
    f_, d_ = rett(-1.156, 1.156, 5.027, 8.26), rett(-XM, XM, ZM0, ZM1)
    anello(CR, d_, f_, [(0, -0.05), (0, 0.004), (0.10, 0.010), (0.42, 0.048), (0.94, 0.050), (1, 0.044), (1, -0.05)])
    for m, z0, z1 in ((M2, ZM0, TAGLIO), (M1, TAGLIO, ZM1)):
        kit.add(m, [kit.P(x, z, 0.006) for x, z in rett(-XM - 0.004, XM + 0.004, z0, z1)], [[0, 1, 2, 3]])
    # la targa di maiolica col nome dell'oratorio
    d = DL
    x0, x1, z0, z1 = -4.195, -3.815, 2.225, 2.495
    box(TG, x0, x1, z0, z1, d - 0.02, d + 0.012)
    anello(CR, rett(x0 + 0.012, x1 - 0.012, z0 + 0.012, z1 - 0.012), rett(x0, x1, z0, z1), [(0, d), (0, d + 0.015), (1, d + 0.015), (1, d)])
    anello(CO, rett(x0 + 0.052, x1 - 0.052, z0 + 0.048, z1 - 0.048), rett(x0 + 0.046, x1 - 0.046, z0 + 0.042, z1 - 0.042), [(0, d), (0, d + 0.0135), (1, d + 0.0135), (1, d)])
    c = (x0 + x1) / 2
    for testo, w, z, h in (("Oratorio Confraternale", 0.21, 2.402, 0.030), ("Santa Maria Degli Angeli", 0.245, 2.352, 0.032), ("A. D. 1663", 0.085, 2.306, 0.022)):
        kit.inscription(testo, c - w / 2, c + w / 2, z, h, d + 0.0128, LT, 1)


# ---- fastigio ----------------------------------------------------------------------------------------------------------------------
PROFILO = [(0.60, 12.55), (0.605, 12.66), (0.70, 12.79), (0.83, 12.845), (1.00, 12.85), (1.20, 12.795), (1.40, 12.70), (1.58, 12.55), (1.74, 12.33), (1.87, 12.06), (1.96, 11.77), (2.05, 11.47), (2.18, 11.23), (2.34, 11.08), (2.54, 10.98), (2.78, 10.92),
           (3.02, 10.90), (3.24, 10.94), (3.44, 11.04), (3.58, 11.17), (3.70, 11.34)]
INTERNO = [(1.13, 12.62), (1.24, 12.62), (1.36, 12.52), (1.52, 12.36), (1.61, 12.19), (1.67, 11.98), (1.74, 11.70), (1.80, 11.53), (1.88, 11.38), (2.03, 11.17), (2.14, 11.06), (2.24, 10.95), (2.40, 10.84), (2.62, 10.74), (2.86, 10.66), (3.12, 10.60), (3.40, 10.58), (3.70, 10.58)]
DIETRO = -0.52


def fastigio(D):
    q = curva(PROFILO, 3)
    solido(FS, [(-3.70, Z3 - 0.04)] + [(3.70, Z3 - 0.04)] + q[::-1] + [(0.55, 12.3), (-0.55, 12.3)] + [(-x, z) for x, z in q], [], DIETRO, FP)
    e = 0.055
    for s in LAT:
        # la fascia di pietra che segue il profilo, dalla voluta al dado
        est, dent = curva(PROFILO[3:], 3), curva(INTERNO, 3)
        m = 34
        def passo(p):
            l = [0.0]
            for a, b in zip(p, p[1:]):
                l.append(l[-1] + math.dist(a, b))
            t = np.linspace(0, l[-1], m)
            return [(s * float(np.interp(u, l, [a for a, _ in p])), float(np.interp(u, l, [b for _, b in p]))) for u in t]
        aperto(FA, passo(dent), passo(est), [(0, FP - 0.02), (0, FP + e * 0.75), (0.06, FP + e), (0.5, FP + e * 1.12), (1, FP + e * 0.95), (1, FP - 0.02)])
        # voluta
        cx, cz, r = s * 0.885, 12.575, 0.275
        prisma(FA, [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in (2 * math.pi * k / 22 for k in range(22))], DIETRO + 0.1, FP + 0.050)
        chiocciola(FA, cx, cz, r * 0.93, FP + 0.045, FP + 0.095, -s, 1.9, 0.30)
        balla(FA, cx, cz, FP + 0.070, 0.045, 8)
        prisma(FA, [(cx - s * 0.23, 12.42), (cx - s * 0.21, 12.18), (cx - s * 0.08, 12.12), (cx + s * 0.06, 12.13), (cx + s * 0.12, 12.32), (cx, 12.42)][::1], FP - 0.02, FP + 0.030)     # il lembo sotto la voluta
        # pinnacolo sulla voluta
        x, d = s * 0.965, -0.30
        base = [(x - 0.115, d - 0.10), (x + 0.115, d - 0.10), (x + 0.115, d + 0.10), (x - 0.115, d + 0.10)]
        v = [kit.P(a, 12.80, b) for a, b in base] + [kit.P(x + (a - x) * 0.62, 12.98, d + (b - d) * 0.62) for a, b in base] + [kit.P(x + (a - x) * 0.36, 13.18, d + (b - d) * 0.36) for a, b in base]
        kit.add(VA, v, [[3, 2, 1, 0], [8, 9, 10, 11]] + [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for j in range(2) for k in range(4)])
        lathe(VA, x, d, 13.15, [(0.0, 0.040), (0.02, 0.068), (0.06, 0.092), (0.11, 0.100), (0.16, 0.093), (0.20, 0.070), (0.225, 0.040), (0.235, 0.010)], seg=12)
        # riquadro con le palmette
        est_ = [(-1.905, 11.06), (-1.80, 11.23), (-1.69, 11.46), (-1.58, 11.75), (-1.50, 12.00), (-1.45, 12.17), (-1.36, 12.105), (-1.25, 12.085), (-1.13, 12.105), (-1.13, 11.08)]
        den_ = [(-1.775, 11.125), (-1.72, 11.24), (-1.615, 11.48), (-1.51, 11.76), (-1.435, 11.99), (-1.41, 12.055), (-1.34, 12.03), (-1.26, 12.015), (-1.20, 12.02), (-1.20, 11.145)]
        anello(SC, [(-s * a, b) for a, b in den_], [(-s * a, b) for a, b in est_], [(0, FP - 0.02), (0, FP + 0.006), (0.25, FP + 0.012), (0.35, FP + 0.030), (0.70, FP + 0.036), (0.80, FP + 0.018), (1, FP + 0.012), (1, FP - 0.02)])
        posa(SC, D["palmetta"], s * 1.375, 11.56, FP - 0.004, 1.0, -s, kz=0.96)
        box(FS, *sorted((s * 1.05, s * 1.075)), 10.95, 12.14, FP - 0.02, FP + 0.016)
    posa(SC, D["resto_s"], 0, 0, FP - 0.004)
    posa(SC, D["resto_d"], 0, 0, FP - 0.004)
    posa(SC, D["ali_rotte"], 0, 0, FP - 0.004)
    posa(SC, D["fiore_giu"], 0, 0, FP - 0.004)
    festone(D)
    edicola(D)


def festone(D):
    """il festone di frutta fra le due volute, quasi dritto, coi capi legati."""
    linea = curva([(-0.70, 12.17), (-0.58, 12.04), (-0.32, 11.985), (0.0, 11.965), (0.32, 11.98), (0.56, 12.03), (0.70, 12.15)], 5)
    n = len(linea)
    nastro(SC, linea, [0.10 + 0.07 * math.sin(math.pi * i / (n - 1)) for i in range(n)], FP - 0.02, FP + 0.045)
    for j, (o, r) in enumerate(((-0.052, 0.040), (0.018, 0.046), (0.075, 0.034))):
        k = 0
        x = -0.60 + 0.02 * j
        while x < 0.60:
            i = min(range(n), key=lambda q: abs(linea[q][0] - x))
            g = r * CASO.uniform(0.82, 1.18)
            if CASO.random() > 0.07:
                balla(SC, x, linea[i][1] + o * (0.85 if abs(x) > 0.4 else 1.0) + CASO.uniform(-0.008, 0.008), FP + 0.045 + (0.022 if j == 1 else 0.0), g, 7)
            x += g * CASO.uniform(1.65, 1.95)
            k += 1
    for s in LAT:                                          # il capo: gambo dalla voluta e foglie
        tube(SC, (s * 0.80, 12.42, FP + 0.04), (s * 0.71, 12.18, FP + 0.05), 0.026, 0.040, 7)
        for a, b in (((s * 0.72, 12.20), (s * 0.52, 12.10)), ((s * 0.73, 12.18), (s * 0.55, 12.00)), ((s * 0.72, 12.16), (s * 0.64, 11.97))):
            nastro(SC, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.015), b], [0.05, 0.075, 0.02], FP, FP + 0.085)


def edicola(D):
    """il piedistallo centrale, un po' rastremato: cornice, riquadro col resto d'angelo, cimasa a gradoni e sopra la croce."""
    g, z0, z1 = FP - 0.06, 12.40, 13.09
    box(ED, -0.50, 0.50, 12.1, 13.15, DIETRO - 0.1, g - 0.14)
    prisma(FS, [(-0.50, z0 - 0.05), (0.50, z0 - 0.05), (0.41, z1 + 0.04), (-0.41, z1 + 0.04)], DIETRO, g - 0.10)
    for s in LAT:
        prisma(ED, [(s * 0.462, z0), (s * 0.585, z0), (s * 0.522, z1 + 0.10), (s * 0.374, z1 + 0.10)][::s], DIETRO - 0.1, g)
        prisma(ED, [(s * 0.440, z0), (s * 0.470, z0), (s * 0.384, z1), (s * 0.354, z1)][::s], g - 0.12, g - 0.035)
    box(ED, -0.60, 0.60, z0 - 0.075, z0 + 0.005, DIETRO, g + 0.030)
    box(ED, -0.40, 0.40, z1 - 0.005, z1 + 0.10, g - 0.12, g - 0.004)
    tube(ED, (-0.375, z1 - 0.012, g - 0.050), (0.375, z1 - 0.012, g - 0.050), 0.030, 0.030, 8)
    lastra(ED, [(-0.545, DIETRO - 0.12), (0.545, DIETRO - 0.12), (0.545, g + 0.022), (-0.545, g + 0.022)], z1 + 0.085, z1 + 0.125)
    posa(SC, D["resto_ed"], 0.02, -0.03, g - 0.104)
    mezzo = [(-0.475, 13.20), (-0.470, 13.26), (-0.448, 13.33), (-0.405, 13.39), (-0.340, 13.425), (-0.255, 13.445), (-0.235, 13.47), (-0.228, 13.505)]
    c = mezzo + [(-x, z) for x, z in mezzo[::-1]]
    prisma(ED, c, DIETRO - 0.06, g - 0.05)
    aperto(ED, [(x * 0.86, 13.20 + (z - 13.20) * 0.80) for x, z in c], c, [(0, g - 0.07), (0, g - 0.052), (0.2, g - 0.030), (1, g - 0.030), (1, g - 0.07)])
    prisma(ED, [(-0.195, 13.49), (0.195, 13.49), (0.188, 13.565), (0.165, 13.60), (0.150, 13.635), (-0.150, 13.635), (-0.165, 13.60), (-0.188, 13.565)], DIETRO + 0.04, g - 0.07)
    posa(ST, D["croce"], 0.0, 13.62, (DIETRO + g) / 2, 1.0)


def dadi(D):
    """il dado sullo spigolo: riquadro col cherubino, cornicetta, piede a guscia e vaso a spicchi."""
    for s in LAT:
        c, w, d0, d1 = s * 4.205, 0.545, -0.72, 0.115
        box(FA, c - w + 0.02, c + w - 0.02, Z3 - 0.05, 11.36, d0 + 0.02, d1 - 0.035)
        pl = [(c - w, d0), (c - w, d1), (c + w, d1), (c + w, d0)]
        anello(FA, rett(c - w + 0.095, c + w - 0.095, Z3 + 0.07, 11.255), rett(c - w, c + w, Z3 - 0.02, 11.34), [(0, d1 - 0.05), (0, d1 - 0.030), (0.30, d1 - 0.012), (0.42, d1), (1, d1), (1, d1 - 0.05)])
        for a, b in ((pl[1], pl[0]), (pl[3], pl[2])):      # i due fianchi, col riquadro liscio
            with parete(a, b) if a is pl[3] else parete(b, a) as L:
                anello(FA, rett(0.10, L - 0.10, Z3 + 0.07, 11.255), rett(0.0, L - 0.002, Z3 - 0.02, 11.34), [(0, -0.05), (0, -0.018), (0.42, 0.0), (1, 0.0), (1, -0.05)])
        corsa(FA, pl + [pl[0]], [(0.0, 11.32), (0.020, 11.33), (0.030, 11.355), (0.065, 11.385), (0.080, 11.39), (0.085, 11.42), (0.115, 11.445), (0.125, 11.485), (0.0, 11.50)], -0.12)
        lastra(SP, [(c - w - 0.10, d0 - 0.10), (c + w + 0.10, d0 - 0.10), (c + w + 0.10, d1 + 0.10), (c - w - 0.10, d1 + 0.10)], 11.47, 11.505)
        posa(SC, D["cherubino"], c, 10.885, d1 - 0.042, 0.99, s)
        m = (d0 + d1) / 2                                   # piede incavato
        giri = [(0.33, 11.49), (0.285, 11.545), (0.245, 11.62), (0.215, 11.72), (0.195, 11.83), (0.186, 11.96)]
        v, f = [], []
        for r, z in giri:
            v += [kit.P(c + a * r, z, m + b * min(r, 0.42)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j in range(len(giri) - 1):
            f += [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for k in range(4)]
        n = 4 * len(giri)
        kit.add(FA, v, f + [[3, 2, 1, 0], [n - 4, n - 3, n - 2, n - 1]])
        corsa(FA, [(c - 0.19, m - 0.19), (c - 0.19, m + 0.19), (c + 0.19, m + 0.19), (c + 0.19, m - 0.19), (c - 0.19, m - 0.19)], [(0.0, 11.945), (0.030, 11.955), (0.044, 11.98), (0.030, 12.01), (0.0, 12.015)], -0.18)
        vaso(c, m)


def vaso(c, m):
    """palla a spicchi, un po' schiacciata."""
    seg, prof = 36, [(12.00, 0.10), (12.035, 0.140), (12.10, 0.178), (12.19, 0.200), (12.28, 0.200), (12.37, 0.172), (12.435, 0.115), (12.46, 0.05)]
    v = []
    for z, r in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            q = r * (1.0 - 0.085 * (i % 3 == 0))
            v.append(kit.P(c + q * math.cos(a), z, m + q * math.sin(a)))
    n = len(prof)
    kit.add(VA, v, [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(n - 1) for i in range(seg)] + [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))])


# ---- fianchi, retro, tetto ----------------------------------------------------------------------------------------------------------
def fianchi():
    CIMA = [(0.0, 9.19), (0.020, 9.20), (0.028, 9.235), (0.050, 9.38), (0.085, 9.40), (0.090, 9.47), (0.0, 9.52)]
    for lato in (0, 1):
        p, q = (SINISTRO, FIANCO)[lato]
        with parete(p, q) as L:
            giu = -1.0
            centri = [1.95, 8.00, 14.25] if lato else [L - 1.95, L - 8.00, L - 14.25]
            fori = []
            for c in centri:
                fori.append(([(c - 0.92, 5.72), (c + 0.92, 5.72), (c + 0.92, 7.85), (c + 0.84, 8.22), (c + 0.62, 8.52), (c + 0.32, 8.70), (c, 8.76), (c - 0.32, 8.70), (c - 0.62, 8.52), (c - 0.84, 8.22), (c - 0.92, 7.85)], -0.62))
            solido(MF, rett(0.0, L, giu, 9.3), fori, -0.8, 0.0)
            for c in centri:                               # fondo murato e davanzale in pendenza
                box(NF, c - 0.93, c + 0.93, 5.70, 8.78, -0.70, -0.52)
                kit.add(MF, [kit.P(x, z, d) for x in (c - 0.925, c + 0.925) for z, d in ((5.70, -0.002), (6.30, -0.525), (5.70, -0.525))], [[0, 1, 2], [3, 5, 4], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])
            les = [(4.72, 5.50), (11.55, 12.50), (L - 0.90, L + 0.05)] if lato else [(L - 5.50, L - 4.72), (L - 12.50, L - 11.55), (-0.05, 0.90)]
            pl = [(-0.01 if lato else L + 0.01, 0.0)]
            for a, b in les:
                a_, b_ = max(a, 0.0), min(b, L)
                corsa(LF, [(a, -0.1), (a, 0.075), (b, 0.075), (b, -0.1)], [(0.0, giu), (0.0, 9.3)], -0.2)
            punti = [(0.0, 0.0)] if lato else []
            for a, b in sorted(les):
                punti += [(a, 0.0), (a, 0.075), (b, 0.075), (b, 0.0)] if 0 < a and b < L else ([(a, 0.0), (a, 0.075), (b, 0.075)] if b >= L else [(a, 0.075), (b, 0.075), (b, 0.0)])
            if not lato:
                punti.append((L, 0.0))
            corsa(CR, punti, CIMA, -0.35)
    # retro
    a, b = FIANCO[1], SINISTRO[0]
    with parete(a, b) as L:
        box(MF, 0.0, L, -1.0, 9.3, -0.5, 0.0)
        corsa(CR, [(-0.07, 0.0), (L + 0.07, 0.0)], CIMA, -0.35)
    # tetto: guaina rossa quasi piana, col colmo appena segnato
    p = [(SINISTRO[1][0] + 0.12, -0.42), (FIANCO[0][0] - 0.12, -0.42), (FIANCO[1][0] - 0.12, FIANCO[1][1] + 0.12), (SINISTRO[0][0] + 0.12, SINISTRO[0][1] + 0.12)]
    m0, m1 = ((p[0][0] + p[1][0]) / 2, -0.42), ((p[2][0] + p[3][0]) / 2, p[2][1])
    v = [kit.P(x, 9.42, d) for x, d in p] + [kit.P(*[m0[0], 9.80, m0[1]]), kit.P(m1[0], 9.80, m1[1])] + [kit.P(x, 9.2, d) for x, d in p]
    kit.add(GU, v, [[0, 4, 5, 3], [4, 1, 2, 5], [2, 3, 5], [0, 1, 4], [6, 9, 8, 7], [0, 6, 7, 1], [1, 7, 8, 2], [2, 8, 9, 3], [3, 9, 6, 0]])
    # retro della facciata sopra il tetto
    box(MF, -XF + 0.06, XF - 0.06, 9.1, Z3 - 0.03, -0.62, -0.30)
    for s in LAT:
        box(MF, *sorted((s * (XF - 0.55), s * (XF - 0.02))), 9.1, Z3 - 0.03, DR + 0.01, -0.3)
    lastra(SP, [(-XF + 0.02, DR + 0.02), (-3.6, DR + 0.02), (-3.6, -0.5), (3.6, -0.5), (3.6, DR + 0.02), (XF - 0.02, DR + 0.02), (XF - 0.02, 0.1), (-XF + 0.02, 0.1)], Z3 - 0.06, Z3 - 0.005)


def cortile():
    """il muro crema a sinistra, con la porta ad arco che dà sul cortile."""
    x0, x1, zt = CORT[0], CORT[1] + 0.05, 6.60
    c, r, zs = -6.60, 0.74, 2.72
    foro = [(c + r, terra(c, 0) - 0.02)] + arco(c, zs, r, 10, 1.04) + [(c - r, terra(c, 0) - 0.02)]
    solido(CM, [(x0, -0.8), (x1, -0.8), (x1, zt), (x0, zt - 0.12)], [(foro, None), (rett(-8.62, -8.42, 4.30, 5.02), -0.30)], -0.42, -0.02)
    box(BU, -8.625, -8.415, 4.29, 5.03, -0.33, -0.26)
    lastra_ = [(x0 - 0.01, zt - 0.14), (x1, zt - 0.02), (x1, zt + 0.045), (x0 - 0.01, zt - 0.075)]
    prisma(SP, lastra_, -0.46, 0.015)
    prisma(CM, [(-8.03, 6.4)] + [(-7.72 + 0.31 * math.cos(a), 6.62 + 0.15 * math.sin(a)) for a in (math.pi * (1 - k / 8) for k in range(9))] + [(-7.41, 6.4)], -0.44, 0.0)       # la gobba in cima
    prisma(CM, [(x0, 3.55), (-8.05, 3.55), (-7.98, 3.62), (-7.98, 3.88), (-8.06, 3.94), (x0, 3.80)][::-1], -0.05, 0.012)
    # portone a doghe
    z0, P = terra(c, 0) - 0.05, -0.20
    prisma(PC, [(c + r + 0.02, z0)] + arco(c, zs, r + 0.02, 10, 1.04) + [(c - r - 0.02, z0)], P - 0.05, P)
    n = 15
    for k in range(n):
        x = c - r + (k + 0.5) * 2 * r / n
        w = r / n - 0.008
        t = lambda u: zs + 1.04 * math.sqrt(max(0.0, r * r - (u - c) ** 2))
        prisma(PC, [(x - w, z0 + 0.10), (x + w, z0 + 0.10), (x + w, t(x + w)), (x - w, t(x - w))], P - 0.01, P + 0.016)
    box(PC, c - r, c + r, z0, z0 + 0.13, P, P + 0.026)
    box(BU, c + 0.245, c + 0.252, z0 + 0.13, z0 + 2.05, P, P + 0.019)
    box(BU, c + 0.245, c + r, z0 + 2.045, z0 + 2.052, P, P + 0.019)
    balla(CO, c + 0.33, z0 + 1.02, P + 0.045, 0.030, 8)
    # cassetta della posta, faretto, scatola
    box(GH, -7.98, -7.76, 1.22, 1.62, -0.03, 0.10)
    prisma(GH, [(-8.0, 1.62), (-7.74, 1.62), (-7.79, 1.69), (-7.95, 1.69)], -0.03, 0.115)
    box(FE, -7.02, -6.72, 4.02, 4.17, 0.10, 0.17)
    tube(FE, (-6.87, 4.20, -0.02), (-6.87, 4.12, 0.12), 0.015, 0.015, 5)
    box(TG, -8.02, -7.90, 3.86, 4.06, -0.02, 0.05)
    # il cortile: pavimento e muretto in fondo
    p = [(x0 + 0.05, -6.3), (CORT[1] - 0.05, -6.3), (CORT[1] - 0.05, -0.3), (x0 + 0.05, -0.3)]
    kit.add(PV, [kit.P(x, terra(x, d) + 0.02, d) for x, d in p] + [kit.P(x, -0.5, d) for x, d in p], [[0, 1, 2, 3][::-1], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


# ---- gradini, strada -----------------------------------------------------------------------------------------------------------------
def gradini():
    """quattro scalini che girano sui due lati, pedate rosate col toro consumato; davanti il cordolo di blocchi e un filo di basole."""
    fondo = -0.6
    for k, (w, d, z) in enumerate(GRADI):
        lastra(AL, [(-w + 0.03, -0.05), (w - 0.03, -0.05), (w - 0.03, d - 0.03), (-w + 0.03, d - 0.03)][::-1], fondo, z - 0.045)
        dentro = GRADI[k - 1] if k else (0.0, 0.0, 0)
        lastra(GR, [(-w + 0.01, -0.05), (w - 0.01, -0.05), (w - 0.01, d - 0.01), (-w + 0.01, d - 0.01)][::-1], z - 0.05, z)
        pl = [(-w, 0.0), (-w, d), (w, d), (w, 0.0)]
        corsa(GN, pl, [(-0.012, z - 0.052), (0.0, z - 0.045), (0.002, z - 0.012), (-0.010, z + 0.001)], -0.055)
    # cordolo
    x = -7.2
    while x < 5.1:
        w = min(CASO.uniform(0.72, 1.30), 5.25 - x)
        g, q = CASO.uniform(-0.012, 0.012), CASO.uniform(-0.02, 0.02)
        z = terra(x + w / 2, 2.3)
        t = z + 0.215 + g
        d1 = 2.38 + q
        v = [(x + 0.006, t, 2.08), (x + w - 0.006, t, 2.08), (x + w - 0.012, t - 0.006, d1 - 0.05), (x + 0.012, t - 0.006, d1 - 0.05), (x + w - 0.010, t - 0.05, d1), (x + 0.010, t - 0.05, d1), (x + w - 0.006, z - 0.4, d1 + 0.01), (x + 0.006, z - 0.4, d1 + 0.01), (x + 0.006, z - 0.4, 2.08), (x + w - 0.006, z - 0.4, 2.08)]
        kit.add(CB, [kit.P(*p) for p in v], [[0, 3, 2, 1], [3, 5, 4, 2], [5, 7, 6, 4], [0, 8, 7, 5, 3], [1, 2, 4, 6, 9], [0, 1, 9, 8], [7, 8, 9, 6]])
        x += w
    x0, x1 = -7.2, 5.2                                     # striscia fra gli scalini e il cordolo, e le basole davanti
    n = 10
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        for d0, d1, e, m in ((-0.05, 2.10, 0.195, PV), (2.36, 2.84, 0.014, BA)):
            p = [(a, d0), (b, d0), (b, d1), (a, d1)]
            kit.add(m, [kit.P(u, terra(u, 2.3 if m is PV else v) + e, v) for u, v in p] + [kit.P(u, -0.6, v) for u, v in p], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]])
    for x in (-3.46, 0.28, 4.02):                          # paletti di ghisa
        paletto(x, 2.74)


def paletto(x, d):
    z = terra(x, d)
    lathe(GH, x, d, z - 0.03, [(0.0, 0.135), (0.035, 0.135), (0.07, 0.110), (0.10, 0.088), (0.115, 0.098), (0.14, 0.098), (0.155, 0.082), (0.36, 0.078), (0.375, 0.094), (0.40, 0.094), (0.415, 0.072), (0.88, 0.064), (0.89, 0.076), (0.925, 0.080), (0.94, 0.088),
                               (0.955, 0.070), (0.985, 0.046), (1.00, 0.056), (1.015, 0.044)], seg=12)
    lathe(GH, x, d, z + 0.965, [(0.0, 0.035), (0.03, 0.066), (0.07, 0.078), (0.11, 0.070), (0.14, 0.044), (0.153, 0.012)], seg=12)


def via_angeli():
    """lanterna su mensola, cavi e targa della via sul risvolto di destra."""
    with parete((XF, DL), (XF, DR)) as L:
        s = 0.21
        box(GH, s - 0.022, s + 0.022, 4.02, 4.62, 0.0, 0.035)
        tube(GH, (s, 4.50, 0.02), (s, 4.53, 0.98), 0.017, 0.015, 6)
        q = curva([(0.03, 4.06), (0.26, 4.10), (0.52, 4.31), (0.80, 4.50)], 4)
        for a, b in zip(q, q[1:]):
            tube(GH, (s, a[1], a[0]), (s, b[1], b[0]), 0.012, 0.012, 5)
        for cx, cz, r in ((0.15, 4.33, 0.10), (0.42, 4.42, 0.070), (0.80, 4.44, 0.05)):       # riccioli
            g = [(cx + r * (1 - 0.7 * k / 12) * math.cos(4.4 * math.pi * k / 24), cz + r * (1 - 0.7 * k / 12) * math.sin(4.4 * math.pi * k / 24)) for k in range(13)]
            for a, b in zip(g, g[1:]):
                tube(GH, (s, a[1], a[0]), (s, b[1], b[0]), 0.009, 0.009, 4)
        lanterna(s, 4.53, 0.97)
        box(FE, s - 0.06, s + 0.10, 4.12, 4.32, 0.0, 0.07)
        for a, b in (((s + 0.04, 4.3), (s + 0.04, 5.62)), ((s + 0.07, 4.3), (s + 0.07, 5.62))):
            tube(FE, (a[0], a[1], 0.015), (b[0], b[1], 0.015), 0.009, 0.009, 4)
        box(TG, 0.28, 0.72, 2.78, 3.02, -0.01, 0.018)
        kit.inscription("VIA", 0.40, 0.60, 2.945, 0.055, 0.0195, LT, 1)
        kit.inscription("ANGELI", 0.33, 0.67, 2.86, 0.055, 0.0195, LT, 1)
    q = [(0.28, 4.10, 0.02), (1.2, 3.62, 0.03), (2.4, 3.25, 0.03), (3.6, 3.02, 0.03), (4.7, 2.85, 0.11), (5.5, 2.80, 0.11), (8.0, 2.62, 0.03), (11.5, 2.50, 0.11), (12.6, 2.50, 0.11), (18.0, 2.55, 0.03)]
    with parete(FIANCO[0], FIANCO[1]):                     # i cavi che corrono lungo il fianco
        for o in (0.0, 0.05):
            for a, b in zip(q, q[1:]):
                tube(FE, (a[0] - 1.35 if a[0] < 1 else a[0], a[1] - o, a[2] + (0.06 if a[0] < 1 else 0)), (b[0], b[1] - o * (1 + CASO.random()), b[2]), 0.010, 0.010, 4)


def lanterna(x, z, d):
    """lanterna quadrata svasata: gabbia, vetri, cappello arrugginito e pomolo."""
    prima = kit.P                                          # disegnata a grandezza 1, poi all'86%
    kit.P = lambda a, b, c: prima(x + (a - x) * 0.86, z + (b - z) * 0.86, d + (c - d) * 0.86)
    k4 = lambda r, h: [kit.P(x + a * r, h, d + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def tronco(m, strati):
        v = [p for r, h in strati for p in k4(r, h)]
        n = len(strati)
        kit.add(m, v, [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(n - 1) for i in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])
    tube(GH, (x, z - 0.22, d), (x, z + 0.10, d), 0.018, 0.018, 6)
    balla(GH, x, z - 0.23, d, 0.035, 7)
    tronco(VT, [(0.115, z + 0.20), (0.182, z + 0.60)])
    tronco(GH, [(0.03, z + 0.08), (0.10, z + 0.155), (0.125, z + 0.17), (0.125, z + 0.20), (0.11, z + 0.205)])
    for a in LAT:
        for b in LAT:
            tube(GH, (x + a * 0.117, z + 0.19, d + b * 0.117), (x + a * 0.186, z + 0.61, d + b * 0.186), 0.011, 0.011, 4)
    tronco(GH, [(0.19, z + 0.595), (0.235, z + 0.605), (0.235, z + 0.625), (0.185, z + 0.645)])
    tronco(RI, [(0.180, z + 0.64), (0.125, z + 0.75), (0.105, z + 0.76)])
    lathe(GH, x, d, z + 0.755, [(0.0, 0.09), (0.02, 0.105), (0.05, 0.10), (0.075, 0.055), (0.10, 0.03), (0.13, 0.028), (0.15, 0.012), (0.18, 0.006)], seg=8)
    kit.P = prima


# ---- collisioni ----------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        lastra(MU, [(-XF, DR), SINISTRO[0], FIANCO[1], (XF, DR), (XF, DL), (XI, DL), (XI, 0.0), (-XI, 0.0), (-XI, DL), (-XF, DL)][::1], -1.0, 10.4)
        box(FA, -2.0, 2.0, 10.4, 12.6, DIETRO, FP)
        box(ED, -0.55, 0.55, 12.6, 13.5, DIETRO, FP)
        for s in LAT:
            box(FA, s * 4.205 - 0.56, s * 4.205 + 0.56, 10.4, 12.3, -0.7, 0.12)
        for c in PORTE:
            box(CR, c - 0.98, c + 0.98, 3.6, 4.0, 0.0, 0.24)
        box(CM, CORT[0], CORT[1] + 0.1, -0.8, 6.55, -0.42, -0.02)
        for w, d, z in GRADI:
            box(GR, -w, w, -0.6, z, -0.05, d)
        for i in range(3):
            a, b = -7.2 + 12.45 * i / 3, -7.2 + 12.45 * (i + 1) / 3
            box(CB, a, b, -0.6, terra((a + b) / 2, 2.3) + 0.205, -0.05, 2.38)
        for x in (-3.46, 0.28, 4.02):
            box(GH, x - 0.08, x + 0.08, -0.3, terra(x, 2.74) + 1.08, 2.66, 2.82)
    solo_urto(f)


# ---- texture ------------------------------------------------------------------------------------------------------------------------
def maioliche():
    """il pannello ridipinto, su due texture da 256: la parte alta (otto file di piastrelle) e quella bassa (sette)."""
    t = maiolica.pannello()
    n, img = 256, {}
    for m, z0 in ((M2, ZM0), (M1, TAGLIO)):
        lato, out, s = kit.TILE[m], np.zeros((n, n, 3)), 4
        for a in range(s):
            for b in range(s):
                u, v = (np.arange(n) + (a + 0.5) / s) / n * lato, (np.arange(n) + (b + 0.5) / s) / n * lato
                x = (u + 0.95) % lato - 0.95
                z = (v - z0 + 0.03) % lato + z0 - 0.03
                px_ = np.clip(((x + XM) / (2 * XM) * maiolica.LARGO).astype(int), 0, maiolica.LARGO - 1)
                py_ = np.clip(((ZM1 - z) / (ZM1 - ZM0) * maiolica.ALTO).astype(int), 0, maiolica.ALTO - 1)
                out += t[np.ix_(py_, px_)] / s ** 2
        img[m] = salva(m, out, FILE)
    return img


def consumata(nome, seme, forza, scuro=(0.45, 0.42, 0.36), quanto=0.35, n=128):
    """pietra battuta dal mare: chiazze grigie sfumate e puntini."""
    rng = np.random.default_rng(seme)
    t = 1 + forza * morbida(rng, n, 4) + forza * 0.7 * nuvole(rng, n, 16) + rng.uniform(-0.035, 0.035, (n, n))
    m = np.clip(morbida(rng, n, 8) * 0.9 + 0.35 * nuvole(rng, n, 32) - 0.15, 0, 1)[..., None] * quanto
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None] * (1 - m) + np.array(scuro) * m, 0, 1), FILE)


FERMI = (MU, ML, MF, LF, CR, CO, SP, FS, OV, TO, PO, NF, GU, CM, PC, M1, M2, GR, AL, PV)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = figure.catalogo({})
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 1500})
            prec[0] = tot
    for f, a in ((facciata, ()), (porta, (PORTE[0],)), (porta, (PORTE[1],)), (pannello, ()), (fastigio, (D,)), (dadi, (D,)), (fianchi, ()), (cortile, ()), (gradini, ()), (via_angeli, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.20
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((LT, BU, PB))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 6, 1.7), (-2, 1.0, 2.5), (2, 1.0, 2.5), (-5, 4, 1.7), (5, 4, 1.7), (0, 12, 1.7), (6.5, -3, 1.7), (6.3, -10, 1.7), (6, -18, 1.7), (-7, 2, 1.7), (-9, 5, 1.8), (9, 8, 1.8),
                                                 (0, 9, 9), (6, 8, 14), (-7, 6, 13), (0, 4, 12), (14, 10, 22), (12, -20, 18), (0, 16, 24), (-14, 5, 24), (-12, -24, 26), (0, -34, 20), (-6.8, -3, 9), (3, 1.5, 11), (-3, 1.5, 11))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.6))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1663, {
        SC: r(0.07, 0.003), TO: r(0.05, 0.01), PO: r(0.16, 0.006), PB: r(0.18, 0.0), MS: r(0.05, 0.006), GN: r(0.09, 0.012), GH: r(0.10, 0.0), FE: r(0.06, 0.0), RI: r(0.20, 0.02), BU: r(0.05, 0.0), TG: r(0.03), LT: r(0.04, 0.0),
        VT: r(0.10, 0.0), NF: r(0.05, 0.004), BA: ("conci", 128, 4, 3, 0.10, 0.80, 0.06), PV: ("conci", 128, 5, 4, 0.09, 0.82, 0.05), CB: r(0.11, 0.016)})
    img[MU], img[ML], img[MF], img[CR], img[CM] = intonaco(MU, 31, 0.012), intonaco(ML, 32, 0.012), intonaco(MF, 33, 0.028), intonaco(CR, 34, 0.026), intonaco(CM, 35, 0.022)
    img[OV], img[LF] = intonaco(OV, 39, 0.02), intonaco(LF, 40, 0.025)
    img[AL], img[GU], img[GR] = intonaco(AL, 36, 0.03), intonaco(GU, 37, 0.07), intonaco(GR, 38, 0.05)
    for m, s, v, q in ((CO, 41, 0.055, 0.22), (SP, 42, 0.10, 0.5), (FA, 43, 0.045, 0.22), (FS, 44, 0.035, 0.12), (ED, 45, 0.07, 0.40), (VA, 46, 0.07, 0.35), (ST, 47, 0.08, 0.40)):
        img[m] = consumata(m, s, v, quanto=q)
    img[PC] = doghe(PC)
    img.update(maioliche())
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def doghe(nome, n=128):
    rng = np.random.default_rng(9)
    t = 1 + 0.18 * np.repeat(rng.uniform(-1, 1, (1, n)), n, 0) + 0.10 * nuvole(rng, n, 16) + rng.uniform(-0.05, 0.05, (n, n))
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


if __name__ == "__main__":
    main()
