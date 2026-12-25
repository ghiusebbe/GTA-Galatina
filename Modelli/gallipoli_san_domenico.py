"""
Chiesa di San Domenico al Rosario a Gallipoli, sulla Riviera Nazario Sauro: facciata di carparo a tre facce (il centro e due lati girati di
31 gradi), due ordini di lesene scanalate, colonne d'angolo, portale, quattro nicchie a conchiglia, finestrone e finestre con cherubini.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_san_domenico.blend --python Modelli/gallipoli_san_domenico.py [-- bozza]
    blender -b Modelli/gallipoli_san_domenico.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto con la macchina ricostruita, pianta di OpenStreetMap, ortofoto (Tools/sorgenti/gallipoli_san_domenico/misure.json).
Fonti e stime: LEGGIMI.md. Le sculture stanno in gallipoli_san_domenico_figure.py.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso la strada (0 = filo del muro in basso, al centro).
Le quote z sono quelle delle misure sulle foto: il marciapiede contro il muro sta a 0,58. kit.P le porta al terreno del gioco togliendo GIU.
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
import gallipoli_san_domenico_figure as figure  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_san_biagio import intonaco, morbida  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla  # noqa: E402
from lecce_grazia import aperto  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, scosta, solido, volto  # noqa: E402

ID = "gallipoli_san_domenico"
N, FILE = "gsd_", "gallipoli_sd_"
LAT = (-1, 1)
GIU = 0.42

MU, MZ, LE, CO, CS, SC, SO, SF, NI, FI, IN, PO, PB, TE, BU, MA, GR, GN, PV, CB, GI, LG, VE, TT, MC, FE, GH, RI, PF = (N + n for n in (
    "muro", "zoccolo", "lesene", "cornici", "cime", "scolpito", "incavi", "mostre", "nicchie", "fianchi", "intradosso", "porta", "borchie", "tenda", "buio", "marmo", "gradini", "naso", "lastre", "cordolo", "giallo", "grata",
    "vetro", "tetto", "malta", "ferro", "ghisa", "ruggine", "pavimento"))
kit.COLORS.update({
    MU: (0.81, 0.675, 0.53), MZ: (0.845, 0.72, 0.58), LE: (0.745, 0.64, 0.515), CO: (0.72, 0.625, 0.505), CS: (0.43, 0.375, 0.30), SC: (0.80, 0.72, 0.615), SO: (0.555, 0.455, 0.35), SF: (0.785, 0.70, 0.59), NI: (0.81, 0.68, 0.54), FI: (0.79, 0.67, 0.535),
    IN: (0.83, 0.785, 0.72), PO: (0.235, 0.145, 0.135), PB: (0.15, 0.10, 0.095), TE: (0.43, 0.045, 0.06), BU: (0.05, 0.042, 0.040), MA: (0.84, 0.83, 0.82), GR: (0.735, 0.665, 0.585), GN: (0.775, 0.71, 0.63), PV: (0.765, 0.735, 0.695),
    CB: (0.70, 0.665, 0.61), GI: (0.86, 0.64, 0.11), LG: (0.225, 0.14, 0.125), VE: (0.235, 0.275, 0.32), TT: (0.56, 0.54, 0.49), MC: (0.875, 0.84, 0.77), FE: (0.30, 0.30, 0.31), GH: (0.20, 0.25, 0.27), RI: (0.37, 0.215, 0.14), PF: (0.40, 0.30, 0.24)})
kit.TILE.update({MU: 3.6, MZ: 3.6, LE: 3.0, CO: 2.0, CS: 1.6, SC: 1.2, SO: 1.0, SF: 1.4, NI: 3.0, FI: 4.0, IN: 2.0, PO: 1.0, PB: 1.0, TE: 1.0, BU: 1.0, MA: 1.0, GR: 1.6, GN: 1.2, PV: 2.4, CB: 1.6, GI: 1.6, LG: 1.0, VE: 1.0, TT: 3.0, MC: 1.0, FE: 1.0,
                 GH: 1.0, RI: 1.0, PF: 1.0})
A, B = (-12.0, -5.0), (12.0, -5.0)
for k_, v_ in dict(FILE=FILE).items():
    setattr(gsb, k_, v_)


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco (scritta intera: qualche modello importato sposta kit.P per sé)."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto

# ---- piante: metà destra, dal centro verso il fianco; la sinistra è lo specchio ---------------------------------------------------------
Q = 0.092                                                   # quanto rientra il muro dell'ordine alto
PIEGA, FINE = (3.766, 0.0), (6.363, -1.565)                 # dove il muro gira e dove incontra il gruppo d'angolo
L1 = ((3.612, 0.146), (4.402, -0.073))                      # lesena sulla piega: fronte
BASSO = [(3.5715, 0.0), L1[0], L1[1], (4.328, -0.339), FINE, (6.40, -1.39), (7.21, -1.39), (7.21, -1.56), (7.78, -1.56), (7.78, -1.78), (7.93, -1.78), (7.93, -1.95), (8.02, -1.95), (8.02, -2.70), (7.90, -2.70),
         (7.90, -4.35), (8.02, -4.35), (8.02, -5.20), (7.90, -5.20)]
PIEGA2, FINE2 = (3.7404, -Q), (6.43, -1.712)
L2 = ((3.675, 0.1286), (4.320, -0.050))
ALTO = [(3.614, -Q), L2[0], L2[1], (4.227, -0.385), FINE2, (6.47, -1.39), (7.09, -1.39), (7.09, -1.56), (7.64, -1.56), (7.64, -1.80), (7.85, -1.80), (7.85, -2.00), (7.95, -2.00), (7.95, -2.62), (7.82, -2.62),
        (7.82, -4.40), (7.95, -4.40), (7.95, -5.10), (7.82, -5.10)]
# il coronamento sulle lesene sporge poco: la sua pianta sta più indietro dei fusti
CORO = [(3.700, -Q), (3.760, 0.0), (4.160, -0.112), (4.120, -0.330), (6.430, -1.712), (6.560, -1.500), (6.975, -1.500), (6.975, -1.670), (7.525, -1.670), (7.525, -1.910), (7.735, -1.910), (7.735, -2.110), (7.835, -2.110), (7.835, -5.20), (7.82, -5.30)]
RETRO = [(7.82, -28.45), (5.30, -31.80), (-5.50, -32.10), (-7.82, -28.75)]
Z0, ZA, ZF, ZC = 1.40, 7.69, 8.093, 9.20                    # cima dello zoccolo, sotto e sopra l'architrave, cima del cornicione
ZG, ZT = 14.77, 15.03                                       # coronamento
NB, NA = 2.45, 2.405                                        # assi delle nicchie basse e delle finestre cieche, al centro
UB, UA, UF = 1.841, 1.604, 1.665                            # assi sui lati girati: nicchia bassa, finestra, finestrella (dalla piega)
CASO = random.Random(1700)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs), nella scala delle z di qui."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return GIU + (a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v)


def spec(pl):
    return [(-x, d) for x, d in pl[::-1]]


def giro(meta, centro=()):
    """pianta intera da sinistra a destra; centro = punti in mezzo (metà destra)."""
    m = list(centro) + list(meta)
    return spec(m) + m


@contextmanager
def parete(p, q):
    """lavora sul muro che va da p a q (pianta), con p a sinistra di chi lo guarda da fuori."""
    prima = volto(p[0], p[1], math.atan2(p[1] - q[1], q[0] - p[0]))
    yield math.dist(p, q)
    kit.frame[:] = prima


def faccia(p, q, s):
    """la faccia p -> q della metà destra, o la sua gemella a sinistra."""
    return parete(p, q) if s > 0 else parete((-q[0], q[1]), (-p[0], p[1]))


def contorno(c, r, z0, zs, n=12, rz=None):
    """vano con la cima a mezzo tondo, da destra in basso a sinistra in basso."""
    return [(c + r, z0)] + [(c + r * math.cos(math.pi * i / n), zs + (rz or r) * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(c - r, z0)]


def posa(mat, pezzo, *a, **k):
    """mette una scultura: le parti in vista col loro materiale, gli incavi con la pietra annerita."""
    scultura.posa(mat, pezzo[0], *a, **k)
    if pezzo[1][1]:
        scultura.posa(SO, pezzo[1], *a, **k)


def scala(pezzo, kx, kz, ke):
    return tuple(([(x * kx, z * kz, e * ke) for x, z, e in v], f) for v, f in pezzo)


def tratti(pl, o):
    """i lati della pianta portati in fuori di o."""
    q = scosta(pl, o)
    return [(a, b) for a, b in zip(q, q[1:]) if math.dist(a, b) > 0.05]


def in_fila(mat, pezzo, pl, o, z, passo, largo, alto, prof=None, lati=None, inc=0.0):
    """ripete un modulo (foglia, ovolo) lungo una pianta, faccia per faccia; inc = quanto pende in avanti, come la gola che riveste."""
    for k, (a, b) in enumerate(tratti(pl, o)):
        if lati is not None and k not in lati:
            continue
        with parete(a, b) as L:
            n = max(1, round(L / passo))
            m = scala(pezzo, largo * (L / n) / passo, alto, prof or largo)
            for i in range(n):
                posa(mat, m, (i + 0.5) * L / n, z, 0.0, inc=inc)


def dentelli(mat, pl, o, z0, z1, passo, pieno, sporge, lati=None):
    for k, (a, b) in enumerate(tratti(pl, o)):
        if lati is not None and k not in lati:
            continue
        with parete(a, b) as L:
            n = max(1, round(L / passo))
            for i in range(n):
                x = (i + 0.5) * L / n
                w = pieno * L / n / 2
                v = [kit.P(x + e * w, z, d) for d in (-0.01, sporge) for z in (z0, z1) for e in LAT]
                kit.add(mat, v, [[4, 5, 7, 6], [0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4], [0, 2, 3, 1], [2, 6, 7, 3]])


def perle(mat, linea, passo, r, d):
    """file di perline: mezze sfere a sei spicchi."""
    lun = [0.0]
    for a, b in zip(linea, linea[1:]):
        lun.append(lun[-1] + math.dist(a, b))
    n = max(1, round(lun[-1] / passo))
    v, f = [], []
    for i in range(n):
        u = (i + 0.5) * lun[-1] / n
        x, z = (float(np.interp(u, lun, [p[k] for p in linea])) for k in (0, 1))
        o = len(v)
        v += [kit.P(x + r * math.cos(math.pi * k / 3), z + r * math.sin(math.pi * k / 3), d - 0.002) for k in range(6)] + [kit.P(x, z, d + r * 0.9)]
        f += [[o + k, o + (k + 1) % 6, o + 6] for k in range(6)] + [[o + k for k in range(5, -1, -1)]]
    kit.add(mat, v, f)


def disco(mat, x, z, r, d0, d1, n=18, rz=None):
    prisma(mat, [(x + r * math.cos(2 * math.pi * k / n), z + (rz or r) * math.sin(2 * math.pi * k / n)) for k in range(n)], d0, d1)


def voluta(mat, x, z, r, d, s, alto=0.045, giri=1.5):
    disco(mat, x, z, r, d - 0.03, d + alto * 0.45)
    chiocciola(mat, x, z, r * 0.92, d + alto * 0.40, d + alto, s, giri, 0.34)
    balla(mat, x, z, d + alto * 0.6, r * 0.24, 7)


# ---- lesene e colonne ----------------------------------------------------------------------------------------------------------------
def scanalata(mat, x0, x1, z0, z1, n, fondo=0.030, dietro=-0.16):
    """fusto di lesena col fronte a n scanalature (d = 0 è il filo)."""
    w = (x1 - x0) / n
    p = [(x1, dietro), (x0, dietro), (x0, 0.0)]
    for i in range(n):
        a = x0 + i * w
        p += [(a + 0.16 * w, 0.0), (a + 0.28 * w, -fondo * 0.72), (a + 0.5 * w, -fondo), (a + 0.72 * w, -fondo * 0.72), (a + 0.84 * w, 0.0)]
    lastra(mat, p + [(x1, 0.0)], z0, z1)


CAP_B = [(0.0, 7.23), (0.026, 7.24), (0.030, 7.265), (0.022, 7.285), (0.006, 7.295), (0.006, 7.40), (0.028, 7.41), (0.032, 7.43), (0.060, 7.45), (0.095, 7.53), (0.105, 7.545), (0.105, 7.565), (0.130, 7.575), (0.130, 7.625), (0.150, 7.645),
         (0.158, 7.675), (0.0, 7.70)]
CAP_A = [(0.0, 14.30), (0.022, 14.31), (0.022, 14.335), (0.004, 14.345), (0.004, 14.39), (0.045, 14.45), (0.050, 14.47), (0.075, 14.48), (0.080, 14.555), (0.0, 14.58)]


def capitello_basso(D, w, lati=(0, 1, 2)):
    pl = [(0.0, -0.14), (0.0, 0.0), (w, 0.0), (w, -0.14)]
    corsa(LE, pl, CAP_B, -0.1)
    in_fila(SC, D["ovolo"], pl, 0.050, 7.435, 0.098, 0.092, 0.110, 0.13, lati)
    n = 9
    for i in range(n):                                     # gli archetti in cima alle scanalature
        box(SF, (i + 0.18) * w / n, (i + 0.82) * w / n, 7.15, 7.21, -0.05, 0.010)


def capitello_alto(D, w):
    pl = [(0.0, -0.14), (0.0, 0.0), (w, 0.0), (w, -0.14)]
    corsa(CO, pl, CAP_A, -0.1)
    in_fila(SC, D["ovolo"], [(0.10, -0.1), (0.10, 0.0), (w - 0.10, 0.0), (w - 0.10, -0.1)], 0.026, 14.365, 0.075, 0.072, 0.095, 0.09, (1,))
    for s in LAT:
        x = w / 2 + s * (w / 2 - 0.045)
        disco(CO, x, 14.385, 0.098, -0.10, 0.060, 16)
        chiocciola(CO, x, 14.385, 0.090, 0.055, 0.085, s, 1.4, 0.34)
        balla(CO, x, 14.385, 0.070, 0.024, 6)


def lesene(D):
    for s in LAT:
        for (a, b), n in ((L1, 8), (((6.42, -1.39), (7.21, -1.39)), 8), (((8.02, -1.95), (8.02, -2.70)), 7), (((8.02, -4.35), (8.02, -5.20)), 8)):
            with faccia(a, b, s) as L:
                scanalata(LE, 0.0, L, Z0 - 0.02, 7.25, n, 0.024, -0.42)
                capitello_basso(D, L)
        for (a, b), n in ((L2, 7), (((6.47, -1.39), (7.09, -1.39)), 6), (((7.09, -1.56), (7.64, -1.56)), 6), (((7.95, -2.00), (7.95, -2.62)), 6), (((7.95, -4.40), (7.95, -5.10)), 7)):
            with faccia(a, b, s) as L:
                scanalata(LE, 0.0, L, 10.18, 14.32, n, 0.022, -0.42)
                capitello_alto(D, L)
        colonna(D, s)
    with faccia((6.42, -1.39), (7.21, -1.39), -1):         # la lapide liscia sulla lesena d'angolo a sinistra
        box(MC, 0.07, 0.72, 2.88, 3.27, -0.05, 0.026)


def colonna(D, s):
    """colonna d'angolo a tre quarti: scanalata nel terzo basso, liscia sopra."""
    cx, cd, r, n = s * 7.42, -1.90, 0.335, 22
    p = []
    for i in range(n):
        for u, q in ((0.10, 0.0), (0.30, 0.022), (0.55, 0.030), (0.80, 0.022)):
            a = 2 * math.pi * (i + u) / n
            p.append((cx + (r - q) * math.cos(a), cd + (r - q) * math.sin(a)))
    lastra(LE, p, Z0 - 0.02, 4.43)
    lathe(LE, cx, cd, 4.42, [(0.0, r - 0.012), (0.03, r - 0.004), (1.2, r - 0.010), (2.0, r - 0.020), (2.82, r - 0.032)], seg=20)
    for i in range(n):                                     # archetti in cima al fusto
        a = 2 * math.pi * (i + 0.5) / n
        with parete((cx + (r - 0.034) * math.cos(a) - 0.03 * math.sin(a), cd + (r - 0.034) * math.sin(a) + 0.03 * math.cos(a)), (cx + (r - 0.034) * math.cos(a) + 0.03 * math.sin(a), cd + (r - 0.034) * math.sin(a) - 0.03 * math.cos(a))) as L:
            box(SF, L / 2 - 0.025, L / 2 + 0.025, 7.06, 7.14, -0.02, 0.008)
    lathe(LE, cx, cd, 7.20, [(0.0, 0.300), (0.015, 0.335), (0.05, 0.340), (0.075, 0.325), (0.085, 0.302), (0.20, 0.302), (0.21, 0.325), (0.235, 0.330), (0.30, 0.375), (0.36, 0.400)], seg=20)
    m = 20
    for i in range(m):
        a = 2 * math.pi * i / m
        if math.sin(a) < -0.35 or math.cos(a) * s < -0.75:
            continue
        prima = volto(cx + 0.352 * math.cos(a), cd + 0.352 * math.sin(a), math.pi / 2 - a)
        posa(SC, scala(D["ovolo"], 0.108, 0.115, 0.13), 0.0, 7.43, 0.0)
        kit.frame[:] = prima
    corsa(LE, giro_abaco(s), [(0.0, 7.545), (0.0, 7.575), (0.025, 7.585), (0.025, 7.635), (0.045, 7.655), (0.052, 7.685), (0.0, 7.70)], -0.3)


def giro_abaco(s):
    p = [(7.16, -1.6), (7.16, -1.505), (7.835, -1.505), (7.835, -2.0)]
    return p if s > 0 else spec(p)


# ---- muri e trabeazioni ---------------------------------------------------------------------------------------------------------------
def nicchia_vano(c):
    return contorno(c, 0.405, 2.86, 4.07, 14)


def finestra_vano(c):
    return rett(c - 0.44, c + 0.44, 11.985, 13.72)


ARCO_A = contorno(0.0, 0.705, 11.487, 13.62, 18)
PORTA = (0.979, 1.10, 5.088)


def muri():
    w, z0, z1 = PORTA
    solido(MU, rett(-PIEGA[0], PIEGA[0], -0.4, 7.75), [(rett(-w - 0.006, w + 0.006, z0, z1 + 0.006), None)] + [(nicchia_vano(s * NB), None) for s in LAT], -0.45, 0.0)
    for s in LAT:
        with faccia(PIEGA, (6.42, -1.600), s) as L:
            solido(MU, rett(0.0, L, -0.4, 7.75), [(nicchia_vano(UB if s > 0 else L - UB), None)], -0.45, 0.0)
        # il nocciolo del gruppo d'angolo e l'attacco del fianco
        a = [(6.363, -1.565), (6.45, -1.50), (7.18, -1.50), (7.18, -1.93), (7.93, -1.93), (7.90, -2.72), (7.90, -5.4)]
        b = [(6.43, -1.712), (6.50, -1.50), (7.07, -1.50), (7.07, -1.68), (7.62, -1.68), (7.62, -1.80), (7.85, -1.80), (7.82, -2.64), (7.82, -5.4)]
        for p, q0, q1 in ((a, -0.4, 7.75), (b, 9.10, 14.80)):
            corsa(MU, p if s > 0 else spec(p), [(0.0, q0), (0.0, q1)], -0.32)
    corsa(MU, giro(BASSO), [(0.0, 7.72), (0.0, 8.75)], -0.32)
    # ordine alto
    prima = volto(0.0, -Q, 0.0)
    fori = [(ARCO_A, None)] + [(finestra_vano(s * NA), None) for s in LAT] + [(rett(s * 2.39 - 0.275, s * 2.39 + 0.275, 9.24, 10.36), -0.20) for s in LAT]
    solido(MU, rett(-PIEGA2[0], PIEGA2[0], 9.10, 14.82), fori, -0.70, 0.0)
    kit.frame[:] = prima
    for s in LAT:
        with faccia(PIEGA2, (6.50, -1.7542), s) as L:
            u, f = (UA, UF) if s > 0 else (L - UA, L - UF)
            solido(MU, rett(0.0, L, 9.10, 14.82), [(finestra_vano(u), None), (rett(f - 0.275, f + 0.275, 9.24, 10.36), -0.20)], -0.55, 0.0)


def zoccolo():
    m = [(1.40, 0.0)] + BASSO
    for pl in (m, spec(m)):
        corsa(MZ, pl, [(0.085, -0.4), (0.080, 1.145)], -0.2)
        corsa(LE, pl, [(0.080, 1.13), (0.098, 1.155), (0.106, 1.195), (0.098, 1.240), (0.070, 1.280), (0.042, 1.320), (0.022, 1.370), (0.0, 1.41)], -0.2)


CORNICE = [(0.0, 8.66), (0.020, 8.665), (0.024, 8.705), (0.045, 8.72), (0.095, 8.80), (0.125, 8.86), (0.128, 8.89), (0.165, 8.90), (0.195, 8.935), (0.345, 8.955), (0.350, 9.045), (0.372, 9.055), (0.380, 9.085), (0.425, 9.135), (0.445, 9.145),
           (0.450, 9.185)]
ARCHI = [(0.0, 7.68), (0.004, 7.80), (0.020, 7.805), (0.020, 7.895), (0.040, 7.90), (0.044, 7.925), (0.095, 7.940), (0.132, 7.975), (0.145, 8.025), (0.132, 8.070), (0.105, 8.093), (0.0, 8.10)]
CORONA = [(0.0, 14.765), (0.020, 14.77), (0.022, 14.825), (0.045, 14.83), (0.052, 14.862), (0.075, 14.872), (0.110, 14.895), (0.118, 14.925), (0.165, 14.935), (0.170, 14.975), (0.200, 14.99), (0.212, 15.005)]


def cornici(D):
    g = giro(BASSO)
    corsa(CO, g, ARCHI, -0.3)
    corsa(CO, g, CORNICE, -0.4)
    corsa(CS, g, [(0.446, 9.180), (0.455, 9.195), (0.450, 9.212), (0.02, 9.30)], -0.4)
    # sul fianco la cornice si riduce a un marcapiano
    for s in LAT:
        p = [(7.90, -5.1), (7.90, -28.5)] if s > 0 else [(-7.90, -28.7), (-7.90, -5.1)]
        corsa(CO, p, [(0.0, 8.95), (0.05, 8.99), (0.06, 9.05), (0.10, 9.08), (0.11, 9.15), (0.0, 9.20)], -0.2)
    # coronamento, che gira attorno a tutta la chiesa: sopra le paraste del finestrone sporge di più
    h = giro(CORO, [(0.865, -Q), (0.865, -Q + 0.10), (1.05, -Q + 0.10), (1.05, -Q)]) + RETRO
    h.append((h[0][0], h[0][1] - 0.02))
    corsa(CO, h, CORONA, -0.4)
    corsa(CS, h, [(0.210, 15.0), (0.222, 15.012), (0.217, 15.032), (-0.05, 15.10)], -0.5)
    # piedistalli delle lesene alte e fascia che li unisce
    for s in LAT:
        for a, b in ((L2, None), ((6.47, -1.39), (7.09, -1.39)), ((7.09, -1.56), (7.64, -1.56)), ((7.95, -2.00), (7.95, -2.62)), ((7.95, -4.40), (7.95, -5.10))):
            if b is None:
                a, b = a
            with faccia(a, b, s) as L:
                pl = [(-0.025, -0.42), (-0.025, 0.025), (L + 0.025, 0.025), (L + 0.025, -0.42)]
                corsa(LE, pl, [(0.0, 9.15), (0.0, 10.03), (0.018, 10.045), (0.030, 10.08), (0.030, 10.135), (0.010, 10.155), (0.0, 10.20)], -0.2)
        for a, b in ((0.0, 2.39 - 0.42), (2.39 + 0.42, 3.62)):
            prima = volto(0.0, -Q, 0.0)
            fascia(*sorted((s * a, s * b)))
            kit.frame[:] = prima
        with faccia(PIEGA2, FINE2, s) as L:
            for a, b in ((0.30, UF - 0.42), (UF + 0.42, L - 0.02)):
                fascia(*sorted((a, b) if s > 0 else (L - a, L - b)))


def fascia(x0, x1):
    corsa(CO, [(x0, 0.0), (x1, 0.0)], [(0.0, 10.03), (0.014, 10.035), (0.014, 10.14), (0.0, 10.15)], -0.05)


# ---- nicchie basse --------------------------------------------------------------------------------------------------------------------
def nicchia(D, c):
    r, p = 0.405, 0.36
    m = 14
    pi = [(c - 0.44, -0.006), (c - r - 0.004, -0.006)] + [(c - r * math.cos(math.pi * i / m), -0.006 - p * math.sin(math.pi * i / m)) for i in range(1, m)] + [(c + r + 0.004, -0.006), (c + 0.44, -0.006), (c + 0.44, -0.47), (c - 0.44, -0.47)]
    lastra(NI, pi, 2.80, 4.10)
    box(NI, c - 0.43, c + 0.43, 2.80, 2.866, -0.45, -0.002)
    conca(c, r, p, 4.07)
    # mostra: perline, fiori, listello
    dentro, fuori = contorno(c, r, 2.865, 4.07, 14), contorno(c, 0.600, 2.865, 4.07, 14)
    aperto(SF, dentro, fuori, [(0, -0.05), (0, 0.030), (0.08, 0.034), (0.20, 0.026), (0.24, 0.012), (0.88, 0.012), (0.90, 0.036), (1, 0.034), (1, -0.02)])
    aperto(SO, contorno(c, 0.455, 2.87, 4.07, 14), contorno(c, 0.574, 2.87, 4.07, 14), [(0, 0.0), (0, 0.0135), (1, 0.0135), (1, 0.0)])
    perle(SC, contorno(c, 0.426, 2.88, 4.07, 14), 0.036, 0.0135, 0.028)
    for s in LAT:
        for k in range(10):
            posa(SC, D["fiore"], c + s * 0.513, 2.935 + 0.1175 * k, 0.010, 1.0, s, 1.0)
    for k in range(14):
        a = math.pi * (k + 0.5) / 14
        posa(SC, D["fiore"], c + 0.513 * math.cos(a), 4.07 + 0.513 * math.sin(a), 0.010, 1.0, 1, 1.0, a)
    # fianchi: listello, mascherone, capitellino
    for s in LAT:
        box(SF, *sorted((c + s * 0.605, c + s * 0.70)), 2.865, 3.60, -0.02, 0.028)
        posa(SC, D["mascherone"], c + s * 0.715, 3.735, 0.0, 1.0, s)
        for a, b, z0, z1, d in ((0.60, 0.67, 3.89, 3.955, 0.030), (0.60, 0.705, 3.95, 4.005, 0.045), (0.60, 0.735, 4.00, 4.035, 0.058), (0.60, 0.755, 4.03, 4.072, 0.066)):
            box(SF, *sorted((c + s * a, c + s * b)), z0, z1, -0.02, d)
        # archivolto a schiena d'asino, dalla voluta al collo
        est = curva([(0.818, 4.20), (0.805, 4.34), (0.750, 4.485), (0.655, 4.615), (0.530, 4.725), (0.400, 4.805), (0.290, 4.860), (0.170, 4.905), (0.085, 4.975)], 3)
        inn = curva([(0.625, 4.10), (0.615, 4.24), (0.570, 4.375), (0.490, 4.495), (0.385, 4.590), (0.270, 4.655), (0.165, 4.705), (0.080, 4.785), (0.035, 4.930)], 3)
        aperto(SF, [(c + s * x, z) for x, z in inn], [(c + s * x, z) for x, z in est], [(0, -0.02), (0, 0.044), (0.12, 0.058), (0.24, 0.044), (0.30, 0.026), (0.78, 0.026), (0.84, 0.050), (0.93, 0.060), (1, 0.048), (1, -0.02)])
        voluta(SF, c + s * 0.735, 4.215, 0.090, 0.020, s, 0.060)
        for x, z, g, k in ((0.668, 4.410, 2.05, 1.0), (0.395, 4.690, 2.62, 1.0)):
            posa(SC, D["cartoccio"], c + s * x, z, 0.024, k, -s, k, s * (g - math.pi))
    posa(SC, D["palmetta"], c, 4.905, 0.010)
    # davanzale e mensola
    corsa(SF, [(c - 0.60, -0.05), (c - 0.60, 0.0), (c + 0.60, 0.0), (c + 0.60, -0.05)], [(0.085, 2.635), (0.105, 2.64), (0.120, 2.660), (0.115, 2.690), (0.095, 2.705), (0.105, 2.710), (0.105, 2.735), (0.115, 2.738), (0.115, 2.760), (0.125, 2.763), (0.128, 2.785),
                                                                                                  (0.142, 2.795), (0.150, 2.815), (0.150, 2.845), (0.130, 2.862), (0.0, 2.868)], -0.02)
    posa(SC, D["mensola"], c, 2.655, 0.0, 1.0, 1, 1.02)


def conca(c, r, p, z0, coste=11):
    """la conchiglia: quarto di sfera a spicchi che si aprono dal basso, col labbro sporgente."""
    nu, nv = coste * 4, 6
    v = [kit.P(c, z0, -p - 0.004)]
    for j in range(1, nv + 1):
        t = math.pi / 2 * j / nv
        for i in range(nu + 1):
            u = math.pi * i / nu
            e = 0.150 * (j / nv) ** 0.7 * abs(math.sin(coste * u)) + 0.012            # le coste vengono avanti, i solchi restano sul fondo
            v.append(kit.P(c + r * math.sin(t) * math.cos(u) * (1 - e), z0 + r * math.sin(t) * math.sin(u) * (1 - e), (0.022 * e / 0.15 if j == nv else -0.006 - p * math.cos(t) * (1 - e))))
    idx = lambda j, i: 1 + (j - 1) * (nu + 1) + i
    f = [[0, idx(1, i), idx(1, i + 1)] for i in range(nu)]
    f += [[idx(j, i), idx(j + 1, i), idx(j + 1, i + 1), idx(j, i + 1)] for j in range(1, nv) for i in range(nu)]
    o = len(v)
    v += [kit.P(c + r * math.cos(math.pi * i / nu) * 0.985, z0 + r * math.sin(math.pi * i / nu) * 0.985, -0.44) for i in range(nu + 1)]
    f += [[idx(nv, i), o + i, o + i + 1, idx(nv, i + 1)] for i in range(nu)] + [[o + i for i in range(nu, -1, -1)]]
    f.append([o, *[idx(j, 0) for j in range(nv, 0, -1)], 0, *[idx(j, nu) for j in range(1, nv + 1)], o + nu])
    solco = lambda q: len(q) == 4 and max(q) < o and (q[0] - 1) % (nu + 1) % 4 in (0, 3) and (q[0] - 1) // (nu + 1) >= 1
    kit.add(SC, v, [q for q in f if not solco(q)])
    kit.add(CO, v, [q for q in f if solco(q)])
    q = [(c - 0.955 * r * math.cos(math.pi * i / 14), -0.02 - (p - 0.012) * math.sin(math.pi * i / 14)) for i in range(15)]
    for (xa, da), (xb, db) in zip(q, q[1:]):
        tube(SC, (xa, z0 - 0.012, da), (xb, z0 - 0.012, db), 0.024, 0.024, 6)
    for s in LAT:
        balla(SC, c + s * 0.045, z0 + 0.025, -p + 0.055, 0.036, 7)


# ---- portale --------------------------------------------------------------------------------------------------------------------------
def cornicetta(D, c, w, p, z, k, foglia):
    """cornice sporgente su mensola: due file di foglie e una di dentelli; w = mezza larghezza alla base, p = sporgenza da cui parte."""
    pl = [(c - w, -0.05), (c - w, p), (c + w, p), (c + w, -0.05)]
    corsa(CO, pl, [(0.0, z), (0.018 * k, z + 0.006), (0.018 * k, z + 0.040), (0.034 * k, z + 0.045), (0.034 * k, z + 0.072), (0.046 * k, z + 0.078), (0.066 * k, z + 0.135), (0.082 * k, z + 0.140), (0.082 * k, z + 0.190), (0.120 * k, z + 0.195), (0.122 * k, z + 0.228),
                   (0.140 * k, z + 0.232), (0.190 * k, z + 0.292), (0.275 * k, z + 0.298), (0.278 * k, z + 0.335), (0.300 * k, z + 0.342), (0.335 * k, z + 0.375), (0.342 * k, z + 0.380)], -0.02)
    corsa(CS, pl, [(0.340 * k, z + 0.377), (0.350 * k, z + 0.384), (0.348 * k, z + 0.398), (0.0, z + 0.42)], -0.02)
    in_fila(SC, D["gola"], pl, 0.044 * k, z + 0.076, foglia, foglia * 0.96, 0.062, 0.055, inc=0.34)
    in_fila(SC, D["gola"], pl, 0.132 * k, z + 0.226, foglia * 1.35, foglia * 1.30, 0.088, 0.085, inc=0.78)
    dentelli(CO, pl, 0.082 * k, z + 0.144, z + 0.186, 0.047, 0.62, 0.030 * k)


def portale(D):
    w, z0, z1 = PORTA
    e = 0.43
    d_, f_ = [(-w, z0), (-w, z1), (w, z1), (w, z0)], [(-w - e, z0), (-w - e, z1 + e), (w + e, z1 + e), (w + e, z0)]
    aperto(SF, d_, f_, [(0, -0.30), (0, -0.095), (0.04, -0.085), (0.36, -0.010), (0.38, 0.022), (0.47, 0.022), (0.49, 0.012), (0.65, 0.012), (0.67, 0.044), (0.70, 0.030), (0.93, 0.030), (0.95, 0.046), (1, 0.040), (1, -0.02)])
    for s in LAT:
        box(SO, *sorted((s * (w + 0.292), s * (w + 0.398))), z0 + 0.02, z1 + 0.27, -0.02, 0.0315)
    o = 0.183
    perle(SC, [(-w - o, z0 + 0.03), (-w - o, z1 + o), (w + o, z1 + o), (w + o, z0 + 0.03)], 0.046, 0.0165, 0.018)
    for s in LAT:
        for k in range(39):
            posa(SC, D["spina"], s * (w + 0.348), z0 + 0.075 + 0.1055 * k, 0.026)
        n = 11
        for k in range(n):                                 # il pezzo d'architrave ai lati del riquadro
            posa(SC, scala(D["gola"], 0.070, 0.095, 0.085), s * (0.70 + (k + 0.5) * 0.69 / n), z1 + 0.300, 0.028)
        # voluta fra riquadro e pilastrino, col braccio che sale
        voluta(SC, s * 0.915, 5.635, 0.128, 0.030, -s, 0.075, 1.6)
        q = curva([(0.930, 5.760), (0.83, 5.745), (0.755, 5.790), (0.705, 5.880), (0.675, 5.955)], 4)
        nastro(SC, [(s * a, b) for a, b in q], [0.075, *[0.070 - 0.0015 * i for i in range(len(q) - 1)]], -0.01, 0.075)
        balla(SC, s * 0.690, 5.945, 0.040, 0.050, 8)
        # pilastrino e sua cornicetta
        box(SF, *sorted((s * 1.055, s * 1.365)), 5.505, 5.75, -0.02, 0.060)
        anello(SF, rett(s * 1.21 - 0.095, s * 1.21 + 0.095, 5.545, 5.71), rett(s * 1.21 - 0.150, s * 1.21 + 0.150, 5.51, 5.745), [(0, 0.055), (0, 0.066), (0.4, 0.078), (1, 0.078), (1, 0.055)])
        cornicetta(D, s * 1.21, 0.160, 0.09, 5.735, 0.86, 0.056)
    # riquadro centrale
    box(SF, -0.665, 0.665, 5.355, 6.06, -0.02, 0.040)
    posa(SC, D["portale"], 0.0, 5.375, 0.034, 0.985, 1, 0.92)
    for s in LAT:
        posa(SC, D["montante"], s * 0.613, 5.355, 0.036, 1.0, s, 0.925)
        box(SF, *sorted((s * 0.550, s * 0.562)), 5.36, 6.02, 0.03, 0.054)
    pl = [(-0.63, -0.05), (-0.63, 0.035), (0.63, 0.035), (0.63, -0.05)]
    corsa(SF, pl, [(0.0, 5.99), (0.025, 5.995), (0.035, 6.015), (0.060, 6.055), (0.085, 6.06), (0.088, 6.095), (0.102, 6.10), (0.104, 6.132), (0.0, 6.145)], -0.02)
    in_fila(SC, D["gola"], pl, 0.032, 5.998, 0.060, 0.057, 0.066, 0.060, inc=0.55)
    box(SF, -0.60, 0.60, 6.13, 6.40, -0.02, 0.036)
    for k in range(-2, 3):
        posa(SC, D["rosetta"], 0.241 * k, 6.252, 0.034, 0.845, 1, 0.98)
    cornicetta(D, 0.0, 0.565, 0.065, 6.355, 1.0, 0.060)
    # l'arco di scarico, conci a filo del muro
    n, R0, R1, zc = 19, 0.965, 1.205, 6.32
    ar = lambda r, a: (r * math.cos(a), zc + r * math.sin(a))
    aperto(MC, [ar(R0 - 0.018, math.pi * i / 24) for i in range(25)], [ar(R1 + 0.018, math.pi * i / 24) for i in range(25)], [(0, -0.02), (0, 0.006), (1, 0.006), (1, -0.02)])
    for i in range(n):
        a0, a1 = math.pi * (i + 0.055) / n, math.pi * (i + 0.945) / n
        prisma(MZ if i % 3 else MU, [ar(R0, a0), ar(R1, a0), ar(R1, a1), ar(R0, a1)], -0.01, 0.013)


def porta():
    """la parte alta fissa, il battente sinistro chiuso, a destra aperto con la tenda rossa."""
    w, z0, z1 = PORTA
    P, zt = -0.27, 3.85
    # la bussola: scatola scura dietro la porta
    for x0, x1, a, b, d0, d1 in ((-1.25, -0.96, 0.95, 5.2, -1.75, P - 0.07), (0.985, 1.25, 0.95, 5.2, -1.75, P - 0.01), (-1.25, 1.25, 0.95, 5.2, -1.90, -1.70), (-1.25, 1.25, zt + 0.02, 5.2, -1.75, P - 0.07)):
        box(BU, x0, x1, a, b, d0, d1)
    box(PF, -1.25, 1.25, 0.90, 1.118, -1.75, -0.30)
    # parte fissa: tavole in alto, quattro formelle in basso, montante in mezzo
    box(PO, -w - 0.01, w + 0.01, zt, z1 + 0.01, P - 0.07, P)
    for x in (-w + 0.03, -0.49, 0.0, 0.49, w - 0.03):
        box(PO, x - (0.045 if x == 0 else 0.032), x + (0.045 if x == 0 else 0.032), zt, z1, P, P + 0.026)
    for z in (zt + 0.045, 4.52, z1 - 0.03):
        box(PO, -w, w, z - 0.045, z + 0.045, P, P + 0.030)
    for i in range(4):
        x = -0.735 + 0.49 * i
        formella(x, 4.21, 0.185, 0.235, P)
        for z in (4.63, 4.80, 4.97):
            for q in (-0.12, 0.0, 0.12):
                borchia(x + q, z, P + 0.004)
    for x in (-w + 0.03, -0.49, 0.0, 0.49, w - 0.03):
        for k in range(5):
            borchia(x, zt + 0.08 + 0.27 * k, P + 0.026)
    # battente chiuso
    x0, x1 = -w - 0.005, -0.435
    box(PO, x0, x1, z0 + 0.02, zt, P - 0.06, P)
    for x in (x0 + 0.035, x1 - 0.035):
        box(PO, x - 0.035, x + 0.035, z0 + 0.03, zt - 0.02, P, P + 0.024)
        for k in range(18):
            borchia(x, z0 + 0.12 + 0.148 * k, P + 0.022)
    zz = [z0 + 0.03, 1.40, 2.03, 2.66, 3.29, zt - 0.02]
    for z in zz:
        box(PO, x0, x1, z - 0.040, z + 0.040, P, P + 0.028)
    for a, b in zip(zz, zz[1:]):
        formella((x0 + x1) / 2, (a + b) / 2, (x1 - x0) / 2 - 0.085, (b - a) / 2 - 0.055, P)
    # l'altra metà ripiegata dentro
    box(PO, -0.435, -0.385, z0 + 0.03, zt - 0.02, -0.60, P)
    for z in (1.40, 2.03, 2.66, 3.29):
        box(PB, -0.386, -0.374, z - 0.04, z + 0.04, -0.59, P - 0.01)
    box(PO, 0.925, 0.985, z0 + 0.03, zt - 0.02, -0.60, P)
    tenda()
    # faretto sopra la porta
    box(FE, -0.20, 0.20, 4.955, 5.000, -0.02, 0.17)
    box(MA, -0.185, 0.185, 4.948, 4.956, -0.005, 0.155)
    for s in LAT:
        tube(FE, (s * 0.13, 4.99, 0.05), (s * 0.11, 5.13, -0.05), 0.010, 0.010, 4)


def formella(x, z, w, h, P):
    v = [kit.P(x + p * a, z + q * b, P + e) for a, b, e in ((w, h, 0.002), (w - 0.03, h - 0.03, 0.022), (w - 0.055, h - 0.055, 0.010)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(PO, v, [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for j in range(2) for k in range(4)] + [[8, 9, 10, 11], [3, 2, 1, 0]])


def borchia(x, z, d):
    a = 0.013
    kit.add(PB, [kit.P(x + p * a, z + q * a, d) for p, q in ((-1, 0), (0, -1), (1, 0), (0, 1))] + [kit.P(x, z, d + 0.013)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])


def tenda():
    """tenda rossa raccolta di lato da un laccio."""
    righe = [(3.90, -0.38, 0.93), (3.40, -0.30, 0.93), (2.90, -0.14, 0.92), (2.45, 0.08, 0.88), (2.18, 0.24, 0.72), (2.06, 0.29, 0.62), (1.92, 0.25, 0.66), (1.65, 0.17, 0.72), (1.26, 0.10, 0.76)]
    m, v = 30, []
    for lato in (0, 1):
        for k, (z, a, b) in enumerate(righe):
            for i in range(m + 1):
                t = i / m
                o = (0.050 - 0.022 * (2.0 < z < 2.3)) * math.sin(2 * math.pi * 7 * t + 0.35 * k)
                v.append(kit.P(a + (b - a) * t, z + (0.10 * (1 - t) if z < 1.3 else 0.0), -0.70 + o - (0.03 if lato else 0.0)))
    n, h = m + 1, len(righe)
    f = [[k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i] for k in range(h - 1) for i in range(m)]
    o = h * n
    f += [[o + (k + 1) * n + i, o + (k + 1) * n + i + 1, o + k * n + i + 1, o + k * n + i] for k in range(h - 1) for i in range(m)]
    bordo = [i for i in range(n)] + [k * n + m for k in range(1, h)] + [(h - 1) * n + i for i in range(m - 1, -1, -1)] + [k * n for k in range(h - 2, 0, -1)]
    f += [[a, o + a, o + b, b] for a, b in zip(bordo, bordo[1:] + bordo[:1])]
    kit.add(TE, v, f)
    box(GI, 0.27, 0.64, 2.045, 2.085, -0.78, -0.625)


# ---- ordine alto ----------------------------------------------------------------------------------------------------------------------
def fodera(c, mat=IN):
    """imbotte di un vano (intonacata, o di pietra)."""
    x, z = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
    dentro = [(a - 0.005 * (1 if a > x else -1), b - 0.005 * (1 if b > z else -1)) for a, b in c]
    fuori = [(a + 0.04 * (1 if a > x else -1), b + 0.04 * (1 if b > z else -1)) for a, b in c]
    anello(mat, dentro, fuori, [(0, -0.62), (0, -0.004), (1, -0.004), (1, -0.62)])


def inferriata(c, w, z0, z1, d, colonne, righe, arco=None):
    """telaio di legno a riquadri coi vetri scuri; arco = quota d'imposta del mezzo tondo."""
    cima = lambda x: z1 if arco is None else arco + math.sqrt(max(0.0, w * w - (x - c) ** 2))
    t = 0.036
    con = rett(c - w, c + w, z0, z1) if arco is None else contorno(c, w, z0, arco, 14)
    prisma(VE, con, d - 0.05, d - 0.018)
    k = [(c + (x - c) * (1 - 0.055 / w), z0 + 0.05 + (z - z0) * (1 - (0.05 if arco is None else 0.10) / (z1 - z0) * (2 if arco is None else 1))) for x, z in con]
    anello(LG, k, con, [(0, d - 0.03), (0, d + 0.030), (1, d + 0.030), (1, d - 0.03)])
    for i in range(1, colonne):
        x = c - w + 2 * w * i / colonne
        box(LG, x - t / 2, x + t / 2, z0 + 0.02, cima(x) - 0.02, d - 0.03, d + 0.024)
    for i in range(1, righe):
        z = z0 + (z1 - z0) * i / righe
        h = w if arco is None or z < arco else math.sqrt(max(0.0, w * w - (z - arco) ** 2))
        box(LG, c - h + 0.02, c + h - 0.02, z - t / 2, z + t / 2, d - 0.03, d + 0.030)


def alta(D, c, cf, vera):
    """finestra (vera o cieca) con mostra, cimasa, davanzale, cherubino e finestrella murata. Il muro sta a d = 0."""
    z0, z1, w = 11.985, 13.72, 0.44
    fodera(finestra_vano(c), CO if vera else IN)
    if vera:
        inferriata(c, w, z0, z1, -0.27, 3, 5)
    else:
        box(IN, c - w - 0.03, c + w + 0.03, z0 - 0.03, z1 + 0.03, -0.66, -0.60)
    W = 0.72
    d_, f_ = [(c - w, z0 - 0.01), (c - w, z1), (c + w, z1), (c + w, z0 - 0.01)], [(c - W, z0 - 0.01), (c - W, z1 + 0.06), (c + W, z1 + 0.06), (c + W, z0 - 0.01)]
    aperto(SF, d_, f_, [(0, -0.06), (0, 0.030), (0.09, 0.034), (0.15, 0.018), (0.58, 0.018), (0.61, 0.044), (0.96, 0.044), (1, 0.034), (1, -0.02)])
    for s in LAT:
        box(SO, *sorted((c + s * 0.488, c + s * 0.596)), z0, z1 - 0.01, -0.02, 0.0195)
        perle(SC, [(c + s * 0.462, z0), (c + s * 0.462, z1 - 0.01)], 0.046, 0.015, 0.028)
        for k in range(16):
            posa(SC, D["spina"], c + s * 0.541, 12.045 + 0.1055 * k, 0.016)
        posa(SC, D["pendaglio"], c + s * 0.662, 13.53, 0.040, 1.0, s)
        box(SF, *sorted((c + s * 0.590, c + s * 0.735)), 13.55, 13.72, -0.02, 0.062)
        voluta(SF, c + s * 0.605, 14.125, 0.146, 0.022, -s, 0.080, 1.7)
    corsa(SF, [(c - 0.72, -0.02), (c - 0.72, 0.03), (c + 0.72, 0.03), (c + 0.72, -0.02)], [(0.0, 13.70), (0.020, 13.71), (0.030, 13.735), (0.044, 13.745), (0.046, 13.775), (0.0, 13.785)], -0.02)
    perle(SC, [(c - 0.44, 13.727), (c + 0.44, 13.727)], 0.040, 0.013, 0.052)
    posa(SC, D["fastigio"], c, 13.775, 0.010, 0.985)
    corsa(SF, [(c - 0.625, -0.05), (c - 0.625, 0.0), (c + 0.625, 0.0), (c + 0.625, -0.05)], [(0.0, 11.655), (0.040, 11.665), (0.062, 11.695), (0.060, 11.735), (0.040, 11.755), (0.046, 11.765), (0.046, 11.795), (0.062, 11.80), (0.070, 11.83), (0.092, 11.87),
                                                                                                    (0.102, 11.915), (0.112, 11.92), (0.112, 11.965), (0.095, 11.98), (0.0, 11.99)], -0.02)
    posa(SC, D["cherubino"], c + (0.03 if vera else 0.0) * (1 if c > 0 else -1), 11.055, 0.0, 1.0, 1, 0.99)
    # finestrella murata
    x, h, w2 = cf, 10.36, 0.275
    aperto(SF, [(x - w2, 9.24), (x - w2, h), (x + w2, h), (x + w2, 9.24)], [(x - 0.425, 9.24), (x - 0.425, h + 0.15), (x + 0.425, h + 0.15), (x + 0.425, 9.24)], [(0, -0.05), (0, 0.022), (0.20, 0.026), (0.24, 0.014), (0.62, 0.014), (0.66, 0.036), (1, 0.036), (1, -0.02)])
    box(SF, x - 0.485, x + 0.485, h + 0.015, h + 0.085, -0.02, 0.040)
    corsa(SF, [(x - 0.40, -0.02), (x - 0.40, 0.03), (x + 0.40, 0.03), (x + 0.40, -0.02)], [(0.0, h + 0.10), (0.020, h + 0.115), (0.030, h + 0.14), (0.055, h + 0.15), (0.058, h + 0.180), (0.0, h + 0.19)], -0.02)
    posa(SC, D["lunetta"], x, h + 0.050, 0.028, 1.0, 1, 0.985)
    for z, a, b, q in ((9.62, -0.27, 0.10, 0.05), (9.66, 0.08, 0.27, 0.07), (9.86, -0.25, 0.02, 0.06), (9.90, 0.05, 0.27, 0.05)):   # i conci messi alla rinfusa che la chiudono
        box(NI, x + a, x + b, z - 0.12, z + 0.10, -0.22, -0.20 + q)


def finestre(D):
    prima = volto(0.0, -Q, 0.0)
    for s in LAT:
        alta(D, s * NA, s * 2.39, False)
    finestrone(D)
    kit.frame[:] = prima
    for s in LAT:
        with faccia(PIEGA2, FINE2, s) as L:
            alta(D, UA if s > 0 else L - UA, UF if s > 0 else L - UF, True)


def finestrone(D):
    fodera(ARCO_A)
    inferriata(0.0, 0.70, 11.487, 13.62 + 0.70, -0.45, 4, 9, 13.62)
    # giro di foglie attorte
    aperto(SF, contorno(0, 0.705, 11.487, 13.62, 18), contorno(0, 0.840, 11.487, 13.62, 18), [(0, -0.05), (0, 0.045), (0.14, 0.050), (0.20, 0.036), (0.80, 0.036), (0.86, 0.056), (1, 0.052), (1, -0.02)])
    for s in LAT:
        for k in range(32):
            posa(SC, D["torta"], s * 0.773, 11.54 + 0.0655 * k, 0.032, 1.0, s)
        # parasta con la candelabra, capitello, fascia di fianco
        x = s * 1.005
        box(SF, x - 0.165, x + 0.165, 11.487, 14.22, -0.02, 0.050)
        for a in LAT:
            box(SF, x + a * 0.152 - 0.013, x + a * 0.152 + 0.013, 11.80, 14.16, 0.03, 0.074)
        box(SF, x - 0.175, x + 0.175, 11.487, 11.79, -0.02, 0.078)
        box(SF, *sorted((s * 1.17, s * 1.275)), 11.487, 14.25, -0.02, 0.028)
        posa(SC, D["candelabra"], x, 11.80, 0.046, 1.0, s)
        corsa(SF, [(x - 0.17, -0.02), (x - 0.17, 0.05), (x + 0.17, 0.05), (x + 0.17, -0.02)], [(0.0, 14.13), (0.020, 14.14), (0.034, 14.165), (0.022, 14.195), (0.0, 14.21)], -0.02)
        for w, q in ((0.165, [(0.035, 14.40), (0.035, 14.46), (0.075, 14.465), (0.085, 14.485), (0.060, 14.495), (0.060, 14.505), (0.012, 14.515), (0.012, 14.640), (0.040, 14.645), (0.045, 14.665), (0.0, 14.67)]),):
            corsa(SF, [(x - w, -0.02), (x - w, 0.05), (x + w, 0.05), (x + w, -0.02)], q, -0.02)
        posa(SC, D["capitello"], x, 14.20, 0.048)
        posa(SC, D["foglione"], s * 0.93, 11.145, 0.03)
        urna(D, s)
    for k in range(38):
        a = math.pi * (k + 0.5) / 38
        posa(SC, D["torta"], 0.773 * math.cos(a), 13.62 + 0.773 * math.sin(a), 0.032, 1.0, 1, 1.0, a)
    # fregio, chiave e le due file di foglie sotto il coronamento
    box(SF, -0.80, 0.80, 14.47, 14.67, -0.02, 0.034)
    posa(SC, D["fregio"], 0.0, 14.475, 0.030, 1.02, 1, 0.78)
    posa(SC, D["chiave"], 0.0, 14.365, 0.045)
    pl = [(-1.22, -0.02), (-1.22, 0.075), (-0.80, 0.075), (-0.80, 0.03), (0.80, 0.03), (0.80, 0.075), (1.22, 0.075), (1.22, -0.02)]
    corsa(CO, pl, [(0.0, 14.655), (0.018, 14.66), (0.052, 14.725), (0.066, 14.73), (0.068, 14.745), (0.100, 14.80), (0.120, 14.805), (0.122, 14.83), (0.0, 14.90)], -0.02)
    in_fila(SC, D["gola"], pl, 0.015, 14.658, 0.070, 0.067, 0.074, 0.070, inc=0.50)
    in_fila(SC, D["gola"], pl, 0.062, 14.742, 0.070, 0.067, 0.070, 0.070, inc=0.55)
    # davanzale coi due mensoloni e il pannocchione
    pl = [(-1.06, -0.05), (-1.06, 0.12), (-0.80, 0.12), (-0.80, 0.0), (0.80, 0.0), (0.80, 0.12), (1.06, 0.12), (1.06, -0.05)]
    corsa(SF, pl, [(0.0, 11.13), (0.024, 11.14), (0.050, 11.17), (0.056, 11.215), (0.044, 11.25), (0.030, 11.265), (0.060, 11.28), (0.062, 11.325), (0.080, 11.335), (0.128, 11.44), (0.152, 11.447), (0.156, 11.482), (0.0, 11.495)], -0.02)
    in_fila(SC, D["gola"], pl, 0.074, 11.330, 0.088, 0.084, 0.118, 0.085, inc=0.43)
    posa(SC, D["pannocchia"], 0.0, 10.60, 0.0, 1.0, 1, 0.94)


def urna(D, s):
    x = s * 1.425
    disco(SF, x, 11.785, 0.205, -0.05, 0.050, 20, 0.232)
    posa(SC, D["ovale"], x, 11.785, 0.046, 1.04, s, 1.16)
    box(SF, x - 0.13, x + 0.13, 11.98, 12.06, -0.02, 0.125)
    lathe(SF, x, 0.035, 12.04, [(0.0, 0.130), (0.035, 0.140), (0.07, 0.115), (0.10, 0.070), (0.13, 0.078), (0.17, 0.110), (0.24, 0.155), (0.33, 0.178), (0.42, 0.172), (0.49, 0.140), (0.52, 0.128), (0.545, 0.150), (0.58, 0.152), (0.60, 0.12)], seg=16)
    posa(SC, D["ventre"], x, 12.17, 0.165, 0.80, 1, 0.95)
    posa(SC, D["mazzo"], x, 12.635, 0.035, 0.92, 1, 0.82)


# ---- fianchi, retro, tetto ------------------------------------------------------------------------------------------------------------
def fianchi():
    lati = [((7.90, -5.0), (7.82, -28.45)), ((-7.82, -28.75), (-7.90, -5.0))]
    for k, (a, b) in enumerate(lati):
        with parete(a, b) as L:
            cc = [c if k == 0 else L - c for c in (4.6, 11.4, 18.2)]
            solido(FI, rett(0.0, L, -0.4, 14.80), [(rett(c - 0.85, c + 0.85, 11.6, 13.9), None) for c in cc], -0.5, 0.0)
            for c in cc:
                box(FI, c - 0.95, c + 0.95, 11.50, 11.60, -0.4, 0.05)
                inferriata(c, 0.85, 11.6, 13.9, -0.30, 5, 7)
    corsa(FI, [lati[0][1]] + RETRO[1:], [(0.0, -0.4), (0.0, 14.80)], -0.4)
    # tetto di lastre a due falde basse, che davanti segue la facciata e dietro si chiude a padiglione
    g = [(-3.55, -0.45), (3.55, -0.45), (6.35, -2.05), (7.45, -2.1), (7.55, -28.3), (5.15, -31.5), (-5.35, -31.8), (-7.55, -28.6), (-7.45, -2.1), (-6.35, -2.05)]
    a, b, n = 10, 11, 10
    v = [kit.P(x, 15.07, d) for x, d in g] + [kit.P(0.0, 16.15, -8.2), kit.P(0.0, 16.15, -25.0)] + [kit.P(x, 14.8, d) for x, d in g]
    f = [[0, 1, a], [1, 2, a], [2, 3, a], [3, 4, b, a], [4, 5, b], [5, 6, b], [6, 7, b], [7, 8, a, b], [8, 9, a], [9, 0, a]]
    kit.add(TT, v, f + [[12 + (i + 1) % n, 12 + i, i, (i + 1) % n][::1] for i in range(n)] + [[12 + i for i in range(n)][::-1]])


# ---- gradini e marciapiede ------------------------------------------------------------------------------------------------------------
GRADI = [(1.54, 0.324, 0.995), (2.06, 0.565, 0.817)]        # mezza larghezza, fronte, quota
MARC = 0.155                                                # quanto sta alto il marciapiede sopra la strada


CURVA = [(-8.10, -2.20), (-8.02, -1.10), (-7.88, 0.15), (-7.66, 1.35), (-7.34, 2.30), (-6.90, 2.92), (-6.35, 3.28), (-5.60, 3.428)]     # a sinistra il marciapiede gira e si chiude sull'angolo


def orlo(x):
    """filo del cordolo: segue la strada, che non è parallela alla facciata."""
    return 2.56 - 0.155 * x if x > CURVA[-1][0] else float(np.interp(x, [p[0] for p in CURVA], [p[1] for p in CURVA]))


def gradini():
    lastra(MA, [(-1.12, -0.36), (1.12, -0.36), (1.12, 0.11), (-1.12, 0.11)][::-1], 1.05, 1.126)
    lastra(GR, [(-1.06, -0.36), (1.06, -0.36), (1.06, 0.07), (-1.06, 0.07)][::-1], 0.3, 1.055)
    for w, d, z in GRADI:
        lastra(GR, [(-w + 0.045, -0.05), (w - 0.045, -0.05), (w - 0.045, d - 0.045), (-w + 0.045, d - 0.045)][::-1], 0.3, z - 0.04)
        lastra(GN, [(-w + 0.01, -0.05), (w - 0.01, -0.05), (w - 0.01, d - 0.01), (-w + 0.01, d - 0.01)][::-1], z - 0.075, z)
        corsa(GN, [(-w, -0.02), (-w, d), (w, d), (w, -0.02)], [(-0.030, z - 0.080), (-0.006, z - 0.070), (0.004, z - 0.045), (0.0, z - 0.018), (-0.014, z + 0.001)], -0.06)


def pianta_muro(x):
    """d del piede del muro sotto x, per il marciapiede."""
    pl = [(0.0, 0.05), (4.3, 0.0), (6.40, -1.45), (8.0, -1.60), (8.6, -1.60)]
    return float(np.interp(abs(x), [p[0] for p in pl], [p[1] for p in pl])) - 0.10


def marciapiede():
    x1 = 8.55
    xs = [-8.02, -7.95, -7.85, -7.72, -7.55, -7.34, -7.10, -6.80, -6.35] + [-5.60 + (x1 + 5.60) * i / 15 for i in range(16)]
    m = len(xs) - 1
    v, f = [], []
    for x in xs:
        a, b = min(pianta_muro(x), orlo(x) - 0.22), orlo(x) - 0.20
        for t in (0.0, 0.5, 1.0):
            d = a + (b - a) * t
            v.append(kit.P(x, terra(x, d) + MARC + 0.012 * (1 - t), d))
        v += [kit.P(x, 0.0, b), kit.P(x, 0.0, a)]
    n = 5
    f = [[i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n] for i in range(m) for k in range(n)]
    kit.add(PV, v, f + [list(range(n)), [m * n + k for k in range(n)][::-1]])
    filo = curva(CURVA, 4) + [(x1, orlo(x1))]
    lun = [0.0]
    for a, b in zip(filo, filo[1:]):
        lun.append(lun[-1] + math.dist(a, b))

    def punto(t, e):                                       # t metri lungo il filo, e metri verso la strada
        x, d = (float(np.interp(t, lun, [p[k] for p in filo])) for k in (0, 1))
        i = min(max(int(np.searchsorted(lun, t)), 1), len(filo) - 1)
        (a, b), (c, g) = filo[i - 1], filo[i]
        s = math.dist((a, b), (c, g))
        return x - (g - b) / s * e, d + (c - a) / s * e

    t = 0.0
    while t < lun[-1] - 0.1:                               # cordolo a blocchi: giallo dalla curva alla porta, di pietra a destra
        x = punto(t, 0)[0]
        w = min(CASO.uniform(0.38, 0.55) if x < CURVA[-1][0] else CASO.uniform(0.55, 1.05), lun[-1] - t)
        if lun[-1] - t - w < 0.35:
            w = lun[-1] - t
        q = CASO.uniform(-0.010, 0.012) if x > CURVA[-1][0] else 0.0
        z = terra(*punto(t + w / 2, 0)) + MARC + 0.006 + CASO.uniform(-0.006, 0.006)
        p = [(*punto(u, e), h) for e, h in ((-0.22, z), (-0.03 + q, z), (q, z - 0.03), (0.004 + q, z - 0.55), (-0.22, z - 0.55)) for u in (t + 0.005, t + w - 0.005)]
        kit.add(GI if -7.6 < x < 4.6 else CB, [kit.P(u, h, d) for u, d, h in p], [[2 * k, 2 * k + 1, (2 * k + 3) % 10, (2 * k + 2) % 10] for k in range(5)] + [[0, 2, 4, 6, 8], [9, 7, 5, 3, 1]])
        t += w
    for u, d in ((-5.3, 0.55), (-3.1, 1.25), (1.95, 1.15), (6.0, 0.30)):       # faretti nel pavimento
        lathe(FE, u, d, terra(u, d) + MARC + 0.004, [(0.0, 0.165), (0.010, 0.165), (0.014, 0.150), (0.014, 0.01)], seg=14)
        lathe(VE, u, d, terra(u, d) + MARC + 0.010, [(0.0, 0.135), (0.007, 0.130), (0.009, 0.01)], seg=14)
    # il faro su colonnina davanti al gruppo di destra
    u, d, k = 6.93, -0.90, 0.80
    z = terra(u, d) + MARC
    lathe(GH, u, d, z, [(k * a, k * b) for a, b in ((0.0, 0.135), (0.03, 0.135), (0.05, 0.115), (0.13, 0.075), (0.19, 0.055), (0.21, 0.066), (0.24, 0.066), (0.25, 0.045))], seg=12)
    lathe(RI, u, d, z + 0.23 * k, [(k * a, k * b) for a, b in ((0.0, 0.048), (0.60, 0.048), (0.62, 0.04))], seg=10)
    lathe(GH, u, d, z + 0.82 * k, [(k * a, k * b) for a, b in ((0.0, 0.050), (0.03, 0.085), (0.07, 0.10), (0.085, 0.06), (0.11, 0.09), (0.15, 0.16), (0.165, 0.20), (0.175, 0.20), (0.18, 0.02))], seg=14)
    # grata dell'aria nello zoccolo a destra della lesena
    with faccia(PIEGA, FINE, 1):
        disco(GH, 0.80, 0.725, 0.066, 0.06, 0.100, 14)


# ---- collisioni ----------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        m = [(3.766, 0.02), (3.612, 0.17), (4.40, -0.05), (4.33, -0.33), (6.38, -1.55), (6.42, -1.37), (7.21, -1.37), (7.80, -1.62), (8.02, -1.95), (7.92, -28.45)]
        lastra(MU, (spec(m) + m + [(5.30, -31.8), (-5.5, -32.1)])[::1], 0.0, 15.3)
        z = [(1.42, 0.12), (3.60, 0.12), (3.53, 0.27), (4.50, 0.0), (4.38, -0.26), (6.31, -1.44), (6.36, -1.27), (7.30, -1.27), (7.88, -1.46), (8.10, -1.90), (8.10, -2.8), (7.5, -2.8), (7.0, -2.0), (4.0, -0.5), (1.42, -0.3)]
        lastra(MZ, z, 0.0, 1.38)
        lastra(MZ, spec(z), 0.0, 1.38)
        for s in LAT:                                      # cornicioni
            for a, b in (((0.0, 0.0), PIEGA), (PIEGA, FINE), ((6.4, -1.39), (7.9, -1.6))):
                with faccia(a, b, s) as L:
                    box(CO, -0.1, L + 0.1, 8.7, 9.25, -0.3, 0.44)
            box(SF, *sorted((s * 0.75, s * 1.66)), 5.8, 6.13, 0.0, 0.36)
            box(SF, *sorted((s * 0.70, s * 1.2)), 11.15, 11.48, -0.1, 0.20)
        box(SF, -0.93, 0.93, 6.45, 6.76, 0.0, 0.40)
        for w, d, q in GRADI:
            box(GR, -w, w, 0.0, q, -0.05, d)
        box(GR, -1.12, 1.12, 0.0, 1.126, -0.05, 0.11)
        q = [-8.02, -7.72, -7.34, -6.80, -5.60, -2.80, 0.0, 2.85, 5.70, 8.55]
        for a, b in zip(q, q[1:]):
            lastra(CB, [(a, orlo(a)), (b, orlo(b)), (b, min(pianta_muro(b) - 0.2, orlo(b) - 0.3)), (a, min(pianta_muro(a) - 0.2, orlo(a) - 0.3))], 0.0, terra((a + b) / 2, 1.0) + MARC + 0.003)
        box(GH, 6.82, 7.04, 0.0, 1.42, -1.01, -0.79)
    solo_urto(f)


# ---- texture ------------------------------------------------------------------------------------------------------------------------
def carparo(nome, seme, corsi, malta, quanta=0.5, forte=0.09, n=256, largo=(15, 34)):
    """conci di carparo di altezze diverse, ognuno con la sua tinta dal miele al bruno, coi giunti di malta chiara che ogni tanto debordano."""
    rng = np.random.default_rng(seme)
    base, mc = np.array(kit.COLORS[nome]), np.array(malta)
    alt = rng.uniform(0.80, 1.22, corsi)
    bordi = np.round(np.concatenate([[0], np.cumsum(alt) / alt.sum()]) * n).astype(int)
    t, fuga = np.zeros((n, n, 3)), np.zeros((n, n))
    for a, b in zip(bordi, bordi[1:]):
        x = x0 = int(rng.integers(0, 24))
        while x < n + x0 - 5:
            w = int(rng.integers(*largo))
            w = n + x0 - x if n + x0 - x - w < largo[0] - 2 else w
            c = base * (1 + rng.uniform(-forte, forte * 0.62)) * (1 + rng.uniform(-0.6, 1.0) * np.array((0.030, 0.0, -0.075)))
            ii = np.arange(x, x + w) % n
            t[np.ix_(np.arange(a, b), ii)] = c
            fuga[a:b, ii[0]] = rng.uniform(0.75, 1.0)
            if rng.random() < quanta * 0.5:
                fuga[a:b, ii[1]] = np.maximum(fuga[a:b, ii[1]], rng.uniform(0.3, 0.8))
            if rng.random() < 0.12:                        # un concio cavato dal sale, più scuro
                t[np.ix_(np.arange(a + 1, b), ii[1:])] *= 0.92
            x += w
        fuga[a, :] = np.maximum(fuga[a, :], rng.uniform(0.70, 1.0, n))
        if rng.random() < quanta:
            fuga[(a + 1) % n, :] = np.maximum(fuga[(a + 1) % n, :], rng.uniform(0.1, 0.75, n))
    buchi = np.clip(nuvole(rng, n, 64) - 0.45, 0, 1)
    t *= (1 + 0.05 * nuvole(rng, n, 32) + 0.055 * morbida(rng, n, 8) - 0.50 * buchi + rng.uniform(-0.055, 0.055, (n, n)))[..., None]
    calce = np.clip(morbida(rng, n, 16) * 1.6 - 0.85, 0, 0.75) * quanta        # sbavature di calce
    k = np.maximum(fuga * (0.72 + 0.28 * rng.random((n, n))), calce)[..., None]
    t = t * (1 - k) + mc * (1 + rng.uniform(-0.06, 0.04, (n, n)))[..., None] * k
    return salva(nome, np.clip(t, 0, 1), FILE)


def macchiata(nome, seme, forza, tinta, quanto, n=128, corsi=0, grana=16):
    """pietra con chiazze sfumate di un'altra tinta (calce sulle lesene, muffa sulle cime) e, se serve, i giunti dei rocchi."""
    rng = np.random.default_rng(seme)
    t = np.array(kit.COLORS[nome]) * (1 + forza * morbida(rng, n, 4) + forza * 0.8 * nuvole(rng, n, 16) + rng.uniform(-0.045, 0.045, (n, n)))[..., None]
    m = np.clip(1.5 * (0.45 * morbida(rng, n, 8) + 0.65 * nuvole(rng, n, grana) + 0.60 * nuvole(rng, n, n // 4) + 0.40 * nuvole(rng, n, n // 2)) - 0.10, 0, 1) * quanto
    if corsi:                                              # rocchi: ognuno col suo tono e la sua dose di calce
        b = np.round(np.linspace(0, n, corsi + 1)).astype(int)
        for z0, z1 in zip(b, b[1:]):
            t[z0:z1] *= 1 + rng.uniform(-0.09, 0.07)
            m[z0:z1] = np.clip(m[z0:z1] * rng.uniform(0.45, 1.35) + rng.uniform(-0.05, 0.28), 0, 1)
        for z0 in b[:-1]:
            m[z0] = np.maximum(m[z0], rng.uniform(0.45, 0.95, n))
            m[(z0 + 1) % n] = np.maximum(m[(z0 + 1) % n], rng.uniform(0.0, 0.5, n))
    m = m[..., None]
    return salva(nome, np.clip(t * (1 - m) + np.array(tinta) * m, 0, 1), FILE)


FERMI = (MU, MZ, FI, CO, CS, LE, TT, PV, CB, GI, GR, GN, IN, VE, PO, MA, BU, PF, RI, GH)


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

    def nicchie(D):
        for s in LAT:
            nicchia(D, s * NB)
            with faccia(PIEGA, FINE, s) as L:
                nicchia(D, UB if s > 0 else L - UB)
    for f, a in ((muri, ()), (zoccolo, ()), (lesene, (D,)), (cornici, (D,)), (nicchie, (D,)), (portale, (D,)), (porta, ()), (finestre, (D,)), (fianchi, ()), (gradini, ()), (marciapiede, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.24
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = PB
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 6, 1.6), (-2, 2.0, 1.7), (2, 2.0, 1.7), (-6, 4, 1.7), (6, 4, 1.7), (0, 12, 1.7), (9, 1, 1.7), (9.3, -3, 1.7), (-9.5, 0, 1.7), (-9.6, -4, 1.7), (-9.7, -14, 1.7), (-9.7, -25, 1.7), (-9.5, 6, 1.8), (10, 8.4, 1.6),
                                                 (0, 9, 9), (6, 8, 14), (-7, 6, 13), (0, 4, 12), (14, 10, 22), (14, -20, 20), (0, 16, 24), (-14, 5, 24), (-14, -24, 24), (0, -38, 20), (3, 2.5, 12), (-3, 2.5, 12), (2.4, 2.0, 4), (-2.4, 2.0, 4), (0.4, 0.9, 1.9), (6.8, 1.6, 4.0),
                                                 (-6.8, 1.6, 4.0), (0, 2.2, 13.5), (11, -1, 9), (-11, -1, 9))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.5))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1700, {
        SC: r(0.09, 0.006), SO: r(0.12, 0.004), SF: r(0.09, 0.008), PO: r(0.16, 0.010), PB: r(0.15, 0.0), TE: r(0.14, 0.0), BU: r(0.05, 0.0), MA: r(0.05, 0.006), GN: r(0.08, 0.010), GR: r(0.09, 0.010), LG: r(0.18, 0.02), VE: r(0.10, 0.0), MC: r(0.05, 0.004),
        FE: r(0.08, 0.0), GH: r(0.10, 0.0), RI: r(0.22, 0.03), PF: r(0.10, 0.004), CB: r(0.14, 0.03), GI: r(0.09, 0.015), PV: ("conci", 128, 6, 4, 0.07, 0.86, 0.05), TT: ("conci", 128, 5, 4, 0.12, 0.80, 0.08)})
    m = kit.COLORS[MC]
    img[MU], img[MZ], img[NI], img[FI] = carparo(MU, 11, 15, m), carparo(MZ, 12, 14, m, 0.55, 0.11), carparo(NI, 13, 12, m, 0.45), carparo(FI, 14, 15, (0.84, 0.79, 0.70), 0.35)
    img[LE] = macchiata(LE, 21, 0.06, (0.88, 0.85, 0.805), 0.80, 256, 12)
    img[CO] = macchiata(CO, 22, 0.06, (0.83, 0.79, 0.72), 0.55)
    img[CS] = macchiata(CS, 23, 0.10, (0.27, 0.24, 0.195), 0.50)
    img[IN] = macchiata(IN, 24, 0.03, (0.72, 0.62, 0.50), 0.42, grana=32)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
