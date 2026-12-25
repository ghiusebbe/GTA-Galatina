"""
Oratorio confraternale del Santissimo Crocifisso a Gallipoli (1714) sulla Riviera Nazario Sauro, accanto a San Domenico: facciata crema e arancio con due
porte, il pannello di maioliche, la nicchia scolpita con la croce di tronchi, il fastigio a punta; il fianco coi finestroni su Via Rosario; a sinistra il
corpo basso della confraternita. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_crocifisso.blend --python Modelli/gallipoli_crocifisso.py [-- bozza]
    blender -b Modelli/gallipoli_crocifisso.blend --python Tools/blender_landmark.py -- esporta

Misure: una panoramica e una foto di tre quarti con le macchine ricostruite insieme sulla simmetria della facciata, scala dalle piastrelle da 20 cm del
pannello, controprova sull'ortofoto (Tools/sorgenti/gallipoli_crocifisso/misure.json). Fonti e stime: LEGGIMI.md. Le sculture stanno in
gallipoli_crocifisso_figure.py, le maioliche in gallipoli_crocifisso_maiolica.py.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso la strada (0 = filo del muro fra le lesene), z = 0 al marciapiede
sotto la lesena di destra; GIU porta queste quote al terreno del gioco.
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
import gallipoli_angeli as gan  # noqa: E402
import gallipoli_crocifisso_figure as figure  # noqa: E402
import gallipoli_crocifisso_maiolica as maiolica  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_san_biagio import intonaco, morbida  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla  # noqa: E402
from lecce_grazia import aperto  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, posa, sagoma, solido, volto  # noqa: E402

ID = "gallipoli_crocifisso"
N, FILE = "gcr_", "gallipoli_cr_"
LAT = (-1, 1)

MU, AR, AS, TR, FI, ZR, CO, NI, PO, PB, MS, GR, GN, CB, PV, BA, MC, M1, M2, LE, TR2, PI, DA, FE, GH, VT, RI, VE, ST, BI, LA, CP, TE, CA, TG, LT, BU, MB, AX = (N + n for n in (
    "muro", "arancio", "scolpito", "spalle", "fianco", "zoccolo", "cime", "nicchia", "porta", "formelle", "marmo", "gradini", "naso", "cordolo", "marciapiede", "basole", "cornice", "maiolica_su", "maiolica_giu", "lettere",
    "tronchi", "pietre", "davanzale", "ferro", "ghisa", "vetro", "ruggine", "vetrata", "stucco", "calce", "lamiera", "coppo", "terrazza", "cartello", "targhe", "scritte", "buio", "muro_basso", "incavi"))
kit.COLORS.update({
    MU: (0.965, 0.905, 0.825), AR: (0.965, 0.665, 0.445), AS: (0.925, 0.595, 0.375), TR: (0.935, 0.88, 0.80), FI: (0.765, 0.665, 0.51), ZR: (0.875, 0.50, 0.335), CO: (0.80, 0.60, 0.435), NI: (0.86, 0.795, 0.715), PO: (0.335, 0.195, 0.16), PB: (0.375, 0.225, 0.185),
    MS: (0.90, 0.865, 0.80), GR: (0.79, 0.69, 0.585), GN: (0.85, 0.77, 0.67), CB: (0.79, 0.695, 0.58), PV: (0.72, 0.625, 0.53), BA: (0.60, 0.54, 0.475), MC: (0.825, 0.80, 0.725), M1: (0.8, 0.75, 0.7), M2: (0.6, 0.6, 0.6), LE: (0.36, 0.345, 0.335),
    TR2: (0.155, 0.125, 0.115), PI: (0.93, 0.855, 0.73), DA: (0.90, 0.62, 0.42), FE: (0.62, 0.62, 0.60), GH: (0.075, 0.075, 0.08), VT: (0.60, 0.62, 0.58), RI: (0.47, 0.30, 0.19), VE: (0.15, 0.16, 0.165), ST: (0.875, 0.835, 0.745), BI: (0.945, 0.915, 0.865),
    LA: (0.62, 0.625, 0.62), CP: (0.71, 0.60, 0.47), TE: (0.80, 0.775, 0.72), CA: (0.42, 0.30, 0.215), TG: (0.90, 0.89, 0.86), LT: (0.94, 0.93, 0.90), BU: (0.06, 0.052, 0.048), MB: (0.94, 0.875, 0.79), AX: (0.74, 0.40, 0.235)})
kit.TILE.update({MU: 6.0, AR: 4.0, AS: 1.6, TR: 2.0, FI: 7.0, ZR: 4.0, CO: 2.0, NI: 2.0, PO: 1.0, PB: 1.0, MS: 1.0, GR: 1.6, GN: 1.2, CB: 1.6, PV: 2.4, BA: 1.8, MC: 2.0, M1: 2.04, M2: 2.04, LE: 1.0, TR2: 0.5, PI: 1.0, DA: 1.0, FE: 1.0, GH: 1.0, VT: 1.0, RI: 1.0,
                 VE: 1.0, ST: 1.4, BI: 1.0, LA: 4.0, CP: 2.0, TE: 4.0, CA: 1.0, TG: 1.0, LT: 1.0, BU: 1.0, MB: 6.0, AX: 1.6})
A, B = (-12.0, -5.0), (12.0, -5.0)
MARC = 0.16                                                 # il marciapiede sopra la strada, sull'angolo di destra
for k_, v_ in dict(CO=AR, CF=AS, SC=AS, SF=AS, FILE=FILE, GIU=0.0).items():
    setattr(gsb, k_, v_)
for k_, v_ in dict(GH=GH, VT=VT, RI=RI, FE=FE, TG=TG, LT=BU, FILE=FILE).items():
    setattr(gan, k_, v_)                                    # la lanterna e l'intonaco macchiato si prendono da Santa Maria degli Angeli

CASO = random.Random(1714)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def _suolo(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


GIU = -(_suolo(5.3, 0.0) + MARC)                            # z delle foto -> quota del gioco


def terra(x, d):
    return _suolo(x, d) + GIU


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco (scritta intera: qualche modello importato sposta kit.P per sé)."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto

# ---- piante e quote: metà destra, dal centro verso il fianco; la sinistra è lo specchio ------------------------------------------------
L = 5.16                                                    # filo dei fianchi
BASSO = [(4.31, 0.0), (4.31, 0.13), (5.17, 0.13), (5.17, 0.05), (5.35, 0.05), (5.35, -0.82), (5.02, -0.82)]
ALTO = [(4.40, 0.0), (4.40, 0.13), (5.07, 0.13), (5.07, 0.02), (5.215, 0.02), (5.215, -0.70), (5.02, -0.70)]
FONDO = -17.35                                              # muro di dietro
PORTA = 2.145                                               # asse delle porte
ZF, ZT = 13.64, 14.19                                       # fascia scanalata del coronamento, sotto e sopra
ROTTA, CIMA = 1.97, 14.97                                   # dove il coronamento comincia a salire, e la punta (orlo di sotto)
PEND = (CIMA - ZF) / ROTTA
CUSP = ZT + CIMA - ZF + (ZT - ZF) * (math.hypot(1, PEND) - 1)      # punta dell'orlo di sopra
GRADI = [([(3.95, -0.05), (3.68, 1.63), (-3.25, 2.56), (-3.95, -0.05)], 0.69), ([(4.22, -0.05), (4.03, 2.12), (-1.95, 2.95), (-3.15, 2.80), (-3.95, 2.30), (-4.20, -0.05)], 0.50),
         ([(4.42, -0.05), (4.32, 2.50), (-1.60, 3.28), (-2.30, 3.12), (-2.72, 2.72), (-3.0, 2.0), (-3.0, -0.05)], 0.31)]


def spec(pl):
    return [(-x, d) for x, d in pl[::-1]]


def intera(meta):
    return spec(meta) + list(meta)


@contextmanager
def parete(p, q):
    """lavora sul muro che va da p a q (pianta), con p a sinistra di chi lo guarda da fuori."""
    prima = volto(p[0], p[1], math.atan2(p[1] - q[1], q[0] - p[0]))
    yield math.dist(p, q)
    kit.frame[:] = prima


def arco(c, r, zs, n=14, rz=None, a0=0.0, a1=math.pi):
    return [(c + r * math.cos(a0 + (a1 - a0) * i / n), zs + (rz or r) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def vano(c, r, z0, zs, n=14, rz=None):
    """vano con la cima a mezzo tondo, da destra in basso a sinistra in basso."""
    return [(c + r, z0)] + arco(c, r, zs, n, rz) + [(c - r, z0)]


def disco(mat, x, z, r, d0, d1, n=20):
    prisma(mat, [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], d0, d1)


def macchia(mat, x, z, rx, rz, d, seme, n=12):
    """chiazza dal bordo irregolare, un centimetro fuori dal muro."""
    r = random.Random(seme)
    q = [(x + rx * r.uniform(0.80, 1.10) * math.cos(2 * math.pi * k / n), z + rz * r.uniform(0.84, 1.08) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    prisma(mat, curva(q + q[:1], 3)[:-1], d - 0.02, d + 0.010)


# ---- muri e lesene -------------------------------------------------------------------------------------------------------------------
def nicchia_vano():
    c, r = 0.015, 0.640
    return [(0.735, 10.60), (0.735, 12.33), (c + r, 12.345)] + arco(c, r, 12.36, 16)[1:-1] + [(c - r, 12.345), (-0.710, 12.33), (-0.710, 10.60)]


def linea(z_piano, z_punta, largo):
    """linea del coronamento: piana, poi sale alla punta e scende."""
    return [(-4.42, z_piano), (-largo, z_piano), (0.0, z_punta), (largo, z_piano), (4.42, z_piano)]


SU = linea(ZT, CUSP, (CUSP - ZT) / PEND)


def muri():
    solido(MU, rett(-L, L, -0.7, 8.95), [(rett(s * PORTA - 0.64, s * PORTA + 0.64, 0.86, 3.51), None) for s in LAT], -0.60, 0.0)
    h = 0.30
    punta = CUSP + h * math.hypot(1, PEND)
    e = L - 0.012                                          # un dito dentro il muro del fianco, se no i due piani sfarfallano
    solido(MU, [(-e, 8.9), (e, 8.9), (e, ZT + h), ((punta - ZT - h) / PEND, ZT + h), (0.0, punta), (-(punta - ZT - h) / PEND, ZT + h), (-e, ZT + h)], [(nicchia_vano(), -0.62)], -1.02, 0.0)
    for s in LAT:                                          # fra i due ordini, sul fianco
        for p, z0, z1 in ((BASSO, -0.7, 8.90), (ALTO, 9.30, ZT + 0.05)):
            q = p[1:-1]
            lastra(AR, (q if s > 0 else spec(q)) + ([(4.6, -0.8), (4.31, -0.3)] if s > 0 else [(-4.31, -0.3), (-4.6, -0.8)]), z0, z1)
    # chiazze di stucco accanto alle porte
    prisma(ST, curva([(-3.76, 2.12), (-3.66, 2.17), (-3.60, 2.13), (-3.52, 2.13), (-3.44, 2.02), (-3.42, 1.80), (-3.42, 1.35), (-3.45, 1.20), (-3.58, 1.14), (-3.68, 1.22), (-3.72, 1.42), (-3.70, 1.60), (-3.60, 1.72), (-3.60, 1.84), (-3.72, 1.88), (-3.77, 1.98), (-3.76, 2.12)], 3)[:-1], -0.02, 0.010)
    prisma(ST, curva([(3.93, 1.16), (4.02, 1.19), (4.12, 1.18), (4.13, 1.06), (4.12, 0.91), (4.03, 0.89), (3.97, 0.92), (3.96, 1.04), (3.93, 1.16)], 3)[:-1], -0.02, 0.010)


BASE = [(0.115, -0.7), (0.110, 0.28), (0.100, 0.86), (0.084, 0.90), (0.080, 1.115), (0.102, 1.130), (0.114, 1.165), (0.108, 1.205), (0.085, 1.230), (0.058, 1.238), (0.030, 1.275), (0.010, 1.335), (0.0, 1.40)]
CAPIT = [(0.0, 7.18), (0.020, 7.20), (0.020, 7.25), (0.0, 7.29), (0.0, 7.34), (0.030, 7.36), (0.080, 7.40), (0.130, 7.47), (0.145, 7.50), (0.145, 7.60), (0.0, 7.62)]
MARCA = [(0.0, 8.055), (0.050, 8.06), (0.050, 8.12), (0.014, 8.13), (0.014, 8.73), (0.030, 8.78), (0.090, 8.83), (0.150, 8.87), (0.150, 9.00), (0.200, 9.04), (0.240, 9.07), (0.250, 9.10), (0.450, 9.105), (0.455, 9.23), (0.470, 9.25), (0.510, 9.32), (0.565, 9.36),
         (0.565, 9.41), (0.625, 9.42), (0.625, 9.465)]
CORO = [(0.10, 0.0), (0.10, 0.05), (0.14, 0.11), (0.165, 0.112), (0.20, 0.13), (0.21, 0.23), (0.25, 0.25), (0.29, 0.28), (0.330, 0.30), (0.335, 0.37)]       # (sporgenza, sopra la fascia)


def dentelli(pl, o, z0, z1, passo, pieno, sporge):
    for a, b in zip(scultura.scosta(pl, o), scultura.scosta(pl, o)[1:]):
        if math.dist(a, b) < 0.12:
            continue
        with parete(a, b) as W:
            n = max(1, round(W / passo))
            for i in range(n):
                x, w = (i + 0.5) * W / n, pieno * W / n / 2
                v = [kit.P(x + e * w, z, d) for d in (-0.01, sporge) for z in (z0, z1) for e in LAT]
                kit.add(AR, v, [[4, 5, 7, 6], [0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4]])


def ordini():
    g, h = intera(BASSO), intera(ALTO)
    for s in LAT:
        corsa(AR, BASSO if s > 0 else spec(BASSO), BASE, -0.2)
        corsa(AR, BASSO if s > 0 else spec(BASSO), CAPIT, -0.2)
        corsa(AR, ALTO if s > 0 else spec(ALTO), [(0.060, 9.40), (0.060, 10.36), (0.045, 10.40), (0.0, 10.45)], -0.2)
    corsa(AR, g, MARCA, -0.3)
    corsa(CO, g, [(0.622, 9.462), (0.630, 9.475), (0.05, 9.58)], -0.3)
    dentelli(g, 0.148, 8.88, 8.99, 0.096, 0.60, 0.036)
    for s in LAT:
        for x, d in ((4.31, 0.13), (5.17, 0.13), (5.35, 0.05), (5.35, -0.82)):
            q = 0.165 if x > 5 else -0.165
            balla(AR, s * (x + q), 8.930, d + (0.165 if d > 0 else -0.10), 0.036, 6)
    # gocce e quel che resta dei triglifi di stucco bianco
    for k, (a, b) in enumerate(((-3.93, -3.45), (-2.88, -2.40), (-1.78, -1.32), (-0.72, -0.24), (0.36, 0.83), (1.42, 1.90), (2.48, 2.95), (3.53, 4.00), (4.50, 4.98), (-4.98, -4.50))):
        d = 0.13 if abs(a) > 4.3 else 0.0
        box(AR, a, b, 8.025, 8.062, d - 0.02, d + 0.046)
        for i in range(6):
            x = a + (i + 0.5) * (b - a) / 6
            prisma(AR, [(x - 0.020, 8.03), (x + 0.020, 8.03), (x + 0.030, 7.945), (x - 0.030, 7.945)], d - 0.02, d + 0.040)
        r = random.Random(40 + k)
        for i in range(3):                                 # calce scrostata: più a sinistra, quasi niente a destra
            if d or r.random() < (0.95, 0.95, 0.8, 0.45, 0.8, 0.3, 0.2, 0.0, 0, 0)[k]:
                x, z0 = a + (i + 0.5) * (b - a) / 3 + r.uniform(-0.02, 0.02), r.uniform(8.17, 8.40)
                if d:
                    box(AR, x - 0.045, x + 0.045, 8.17, 8.68, d, d + 0.022)
                else:
                    z1, w = r.uniform(8.50, 8.68), r.uniform(0.022, 0.050)
                    prisma(BI, [(x - w, z0 + 0.05), (x - w * 0.2, z0), (x + w, z0 + 0.08), (x + w * 0.7, (z0 + z1) / 2), (x + w, z1), (x - w * 0.6, z1 - 0.03)], 0.0, 0.0245)
    # coronamento: la fascia a scanalature e la cornice che sale a punta
    sagoma(AR, SU, [(z, o) for o, z in CORO], 0.0, -0.10)
    sagoma(CO, SU, [(0.362, 0.332), (0.374, 0.340), (0.42, 0.05)], 0.0, -0.95)
    for s in LAT:
        p = ALTO if s > 0 else spec(ALTO)
        corsa(AR, p, [(o, ZT + z) for o, z in CORO], -0.2)
        corsa(CO, p, [(0.332, ZT + 0.362), (0.340, ZT + 0.374), (0.05, ZT + 0.42)], -0.2)
        corsa(AR, p, [(0.045, ZF), (0.045, ZT + 0.02)], -0.1)                                      # fondo delle scanalature
        q = ALTO[1:-1] if s > 0 else spec(ALTO[1:-1])
        for a, b in zip(q, q[1:]):
            if math.dist(a, b) > 0.3:
                with parete(a, b) as W:
                    pettine(lambda x: ZF, lambda x: ZT, -0.09, W + 0.09, [W * (i + 0.5) / 3 for i in range(3)])
    orlo = lambda x: ZF + max(0.0, CIMA - ZF - PEND * abs(x))
    cima = lambda x: ZT + max(0.0, CUSP - ZT - PEND * abs(x))
    f = [(-4.42, ZF), (-ROTTA, ZF), (0.0, CIMA), (ROTTA, ZF), (4.42, ZF)]
    solido(AR, f + SU[::-1], [], -0.05, 0.045)
    pettine(orlo, cima, -4.41, 4.41, [0.122 + 0.244 * k for k in range(-18, 18)], (-ROTTA, 0.0, ROTTA), (SU[1][0], 0.0, SU[3][0]))


def pettine(orlo, cima, x0, x1, assi, rotti=(), rotti2=()):
    """fascia a scanalature: un pettine sporgente coi solchi aperti in basso e tondi in cima, a dieci centimetri dal muro."""
    w, giu = 0.052, []
    pti = [(x0, orlo(x0))]
    for c in assi:
        z = cima(c) - 0.115 - 0.02 * bool(rotti)
        pti += [(c - w, orlo(c - w))] + [(c - w * math.cos(math.pi * i / 5), z + w * math.sin(math.pi * i / 5)) for i in range(6)] + [(c + w, orlo(c + w))]
    pti.append((x1, orlo(x1)))
    for r in rotti:                                        # gli spigoli dell'orlo che cadono su un dente
        for i in range(len(pti) - 1):
            if pti[i][0] < r - 1e-6 and pti[i + 1][0] > r + 1e-6 and abs(pti[i][1] - orlo(pti[i][0])) < 1e-6 and abs(pti[i + 1][1] - orlo(pti[i + 1][0])) < 1e-6:
                pti.insert(i + 1, (r, orlo(r)))
                break
    sopra = [(x1, cima(x1) + 0.01)] + [(r, cima(r) + 0.01) for r in sorted(rotti2, reverse=True)] + [(x0, cima(x0) + 0.01)]
    solido(AR, pti + sopra, [], 0.03, 0.10)


# ---- porte ---------------------------------------------------------------------------------------------------------------------------
def porta(s):
    """una porta: strisce, mostra con le orecchie, mensole a volute, fregio e cornice coi risalti; battenti a formelle."""
    c, a, h, t = s * PORTA, 0.60, 3.47, 0.045
    for e in LAT:
        box(AR, *sorted((c + e * 0.74, c + e * 0.90)), 1.10, 3.80, -0.02, 0.010)
        box(AR, *sorted((c + e * 0.885, c + e * 1.150)), 1.10, 4.13, -0.02, t)
        box(AR, *sorted((c + e * 0.80, c + e * 0.90)), 3.15, 3.80, -0.02, 0.036)
        x0, x1 = sorted((c + e * 0.915, c + e * 1.115))
        anello(AR, rett(x0 + 0.045, x1 - 0.045, 1.245, 3.165), rett(x0, x1, 1.20, 3.21), [(0, t - 0.01), (0, t + 0.004), (0.5, t + 0.010), (1, t + 0.004), (1, t - 0.01)])
        # mensola: due rulli a costole, uno sopra l'altro, coi ricci sui capi
        x0, x1 = sorted((c + e * 0.890, c + e * 1.155))
        for z, r, d in ((3.695, 0.105, 0.110), (3.490, 0.076, 0.082)):
            rullo(AR, x0, x1, z, d, r, 4)
            for k in LAT:
                occhio((x0 if k < 0 else x1), z, d, r, k)
        kit.add(AR, [kit.P(x, z, d) for x in (x0 + 0.02, x1 - 0.02) for z, d in ((3.42, 0.0), (3.44, 0.10), (3.60, 0.135), (3.80, 0.185), (3.80, 0.0))], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5] for k in range(5)])
    # zoccolo e soglia
    pl = lambda w, d: [(c - w, -0.02), (c - w, d), (c + w, d), (c + w, -0.02)]
    for e in LAT:
        prisma(AR, [(c + e * 1.205, 0.60), (c + e * 1.180, 1.10), (c + e * 1.160, 1.135), (c + e * 0.64, 1.135), (c + e * a, 1.09), (c + e * a, 0.60)], -0.05, 0.080)
    box(AR, c - a - 0.01, c + a + 0.01, 0.60, 0.885, -0.05, 0.080)
    corsa(MS, pl(0.585, 0.080), [(0.0, 0.875), (0.022, 0.885), (0.026, 0.935), (0.010, 0.968), (0.0, 0.970)], -0.42)
    box(MS, c - a, c + a, 0.90, 0.968, -0.45, 0.05)
    # mostra: un piano solo con le orecchie, e sopra le fascette che ne seguono il giro
    giro = [(c - 0.77, 1.12), (c - 0.77, 3.22), (c - 0.84, 3.22), (c - 0.84, 3.735), (c - 0.56, 3.735), (c - 0.56, 3.665), (c + 0.56, 3.665), (c + 0.56, 3.735), (c + 0.84, 3.735), (c + 0.84, 3.22), (c + 0.77, 3.22), (c + 0.77, 1.12)]
    solido(AR, [(c - a, 0.90)] + [(c - a, h), (c + a, h), (c + a, 0.90), (c + 0.77, 0.90)] + giro[1:-1][::-1] + [(c - 0.77, 0.90)], [], -0.35, 0.020)
    sagoma(AR, giro, [(-0.135, 0.022), (-0.132, 0.031), (-0.098, 0.031), (-0.094, 0.024), (-0.088, 0.024), (-0.084, 0.040), (-0.044, 0.040), (-0.040, 0.030), (-0.034, 0.030), (-0.030, 0.050), (-0.004, 0.050), (0.0, 0.040)], 0.0, -0.02)
    box(AR, c - 0.90, c + 0.90, 3.73, 3.83, -0.02, 0.030)
    box(AR, c - 0.62, c + 0.62, 3.60, 3.80, -0.02, 0.018)
    box(AR, c - 0.485, c + 0.485, 3.675, 3.795, 0.0, 0.060)
    # cornicetta che gira sulle mensole, fregio, cornice
    r = 0.87
    ris = lambda w, d0, d1: [(c - w, -0.03), (c - w, d1), (c - r, d1), (c - r, d0), (c + r, d0), (c + r, d1), (c + w, d1), (c + w, -0.03)]
    corsa(AR, ris(1.160, 0.045, 0.150), [(0.0, 3.795), (0.012, 3.80), (0.030, 3.825), (0.045, 3.845), (0.060, 3.852), (0.072, 3.895), (0.0, 3.905)], -0.04)
    corsa(AR, ris(1.150, 0.035, 0.075), [(0.0, 3.89), (0.0, 4.14)], -0.04)
    corsa(AR, ris(1.150, 0.035, 0.075), [(0.0, 4.115), (0.020, 4.125), (0.045, 4.165), (0.070, 4.20), (0.078, 4.225), (0.150, 4.235), (0.155, 4.285), (0.170, 4.295), (0.205, 4.335), (0.232, 4.35), (0.238, 4.395), (0.0, 4.415)], -0.04)
    # battenti
    P = -0.20
    box(PO, c - a - 0.01, c + a + 0.01, 0.95, h + 0.01, P - 0.06, P)
    box(PB, c + 0.002, c + 0.044, 1.00, h - 0.05, P, P + 0.034)
    box(BU, c - 0.006, c + 0.002, 0.97, h, P, P + 0.004)
    for e in LAT:
        x0, x1 = (c - a, c - 0.012) if e < 0 else (c + 0.050, c + a)
        for z0, z1 in ((1.20, 1.95), (2.08, 2.70), (2.83, 3.38)):
            q0, q1 = rett(x0 + 0.145, x1 - 0.130, z0 + 0.055, z1 - 0.055), rett(x0 + 0.085, x1 - 0.070, z0, z1)
            anello(PB, q0, q1, [(0, P - 0.01), (0, P + 0.010), (0.35, P + 0.012), (0.55, P + 0.028), (0.9, P + 0.028), (1, P + 0.014), (1, P - 0.01)])
            box(PO, q0[0][0] + 0.004, q0[1][0] - 0.004, z0 + 0.060, z1 - 0.060, P - 0.01, P + 0.018)
        box(PO, x0 + 0.02, x1 - 0.02, 0.975, 1.13, P, P + 0.020)


def rullo(mat, x0, x1, z, d, r, costole=4, n=12):
    """cilindro a costole disteso lungo x: il giro delle volute delle mensole."""
    giri = []
    for i in range(costole):
        u, w = x0 + (x1 - x0) * i / costole, (x1 - x0) / costole
        giri += [(u, r * 0.88), (u + w * 0.25, r * 0.99), (u + w * 0.75, r * 0.99)]
    giri.append((x1, r * 0.88))
    v = [kit.P(x, z + q * math.sin(2 * math.pi * k / n), d + q * math.cos(2 * math.pi * k / n)) for x, q in giri for k in range(n)]
    m = len(giri) - 1
    kit.add(mat, v, [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n] for j in range(m) for k in range(n)] + [list(range(n))[::-1], list(range(m * n, (m + 1) * n))])


def occhio(x, z, d, r, k):
    """la spirale sul capo del rullo."""
    p = []
    for i in range(15):
        a, q = 1.2 - 0.62 * i, r * (0.86 - 0.048 * i)
        p.append((x + k * 0.004, z + q * math.sin(a), d + q * math.cos(a)))
    for a, b in zip(p, p[1:]):
        tube(AR, a, b, r * 0.11, r * 0.10, 4)
    tube(AR, (x - k * 0.01, z, d), (x + k * 0.014, z, d), r * 0.26, r * 0.20, 7)


# ---- maiolica ------------------------------------------------------------------------------------------------------------------------
ZM0, ZM1, XM = 5.20, 7.60, 1.0                              # il pannello: 10 x 12 piastrelle da 20 centimetri
TAGLIO = ZM0 + (ZM1 - ZM0) / 2


def pannello():
    anello(MC, rett(-XM, XM, ZM0, ZM1), rett(-1.24, 1.24, 4.965, 7.835), [(0, -0.05), (0, 0.012), (0.10, 0.016), (0.16, 0.032), (0.30, 0.032), (0.36, 0.046), (0.48, 0.050), (0.56, 0.074), (0.88, 0.082), (1, 0.066), (1, -0.05)])
    for m, z0, z1 in ((M2, ZM0, TAGLIO), (M1, TAGLIO, ZM1)):
        kit.add(m, [kit.P(x, z, 0.012) for x, z in rett(-XM - 0.004, XM + 0.004, z0, z1)], [[0, 1, 2, 3]])


# ---- nicchia scolpita ------------------------------------------------------------------------------------------------------------------
def voluta(x, z, r, d, s, alto, giri=1.6):
    disco(AS, x, z, r, -0.02, d + alto * 0.35, 22)
    chiocciola(AS, x, z, r * 0.94, d, d + alto, s, giri, 0.36)
    disco(AS, x, z, r * 0.36, d, d + alto * 1.15, 14)


def mensola(x, w, z0, z1, d):
    """abaco sopra una voluta, che regge il vaso: listello in basso e dado che si stringe."""
    h = z1 - z0
    corsa(AS, [(x - w, -0.03), (x - w, d), (x + w, d), (x + w, -0.03)], [(0.0, z0), (0.020, z0 + 0.05 * h), (0.024, z0 + 0.28 * h), (0.008, z0 + 0.38 * h), (0.010, z0 + 0.52 * h), (0.0, z0 + 0.60 * h), (-0.012, z1)], -0.03)


ALFABETO = {"I": [[(0.5, 0), (0.5, 1)]], "N": [[(0, 0), (0, 1)], [(0, 1), (1, 0)], [(1, 0), (1, 1)]], "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]], "V": [[(0, 1), (0.5, 0)], [(0.5, 0), (1, 1)]],
            "O": [[(0.3, 0), (0, 0.2), (0, 0.8), (0.3, 1), (0.7, 1), (1, 0.8), (1, 0.2), (0.7, 0), (0.3, 0)]], "C": [[(1, 0.24), (0.7, 0), (0.3, 0), (0, 0.2), (0, 0.8), (0.3, 1), (0.7, 1), (1, 0.76)]],
            "G": [[(0.6, 0.46), (1, 0.46), (1, 0.2), (0.7, 0), (0.3, 0), (0, 0.2), (0, 0.8), (0.3, 1), (0.7, 1), (1, 0.76)]], "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.85, 0.5)]],
            "S": [[(0, 0.2), (0.3, 0), (0.7, 0), (1, 0.2), (1, 0.38), (0, 0.64), (0, 0.8), (0.3, 1), (0.7, 1), (1, 0.8)]],
            "A": [[(0, 0), (0.5, 1)], [(0.5, 1), (1, 0)], [(0.22, 0.36), (0.78, 0.36)]], "R": [[(0, 0), (0, 1), (0.75, 1), (1, 0.85), (1, 0.62), (0.75, 0.48), (0, 0.48)], [(0.5, 0.48), (1, 0)]], "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
            "F": [[(0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.85, 0.5)]], "L": [[(0, 1), (0, 0), (1, 0)]], "D": [[(0, 0), (0, 1), (0.65, 1), (1, 0.75), (1, 0.25), (0.65, 0), (0, 0)]], "M": [[(0, 0), (0, 1), (0.5, 0.35), (1, 1), (1, 0)]],
            "1": [[(0.15, 0.75), (0.55, 1), (0.55, 0)]], "7": [[(0, 1), (1, 1), (0.35, 0)]], "4": [[(0.75, 0), (0.75, 1), (0, 0.3), (1, 0.3)]], "(": [[(0.8, 1), (0.4, 0.7), (0.4, 0.3), (0.8, 0)]], ")": [[(0.2, 1), (0.6, 0.7), (0.6, 0.3), (0.2, 0)]], ".": [[(0.4, 0), (0.6, 0)]]}


def scritta(testo, x0, x1, z0, z1, d, sp, mat=LE):
    """lettere dipinte strette e alte, a tratti dritti come quelle vere."""
    passo = [0.42 if c == "I" else 0.62 if c == " " else 1.42 for c in testo]
    k = (x1 - x0) / (sum(passo) - 0.42)
    x = x0
    for c, p in zip(testo, passo):
        w = k * (0.0 if c == "I" else 1.0) - sp
        for tr in ALFABETO.get(c, ()):
            q = [(x + sp / 2 + (0 if c == "I" else u * w), z0 + sp / 2 + v * (z1 - z0 - sp)) for u, v in tr]
            su, giu = scultura.scosta(q, sp / 2), scultura.scosta(q, -sp / 2)
            v = [kit.P(a, b, d) for r in (su, giu) for a, b in r]
            n = len(q)
            kit.add(mat, v, [[n + i, n + i + 1, i + 1, i] for i in range(n - 1)])
        x += p * k


def nicchia(D):
    e, r = 0.045, 0.775
    meta = [(1.20, 9.975), (1.285, 10.02), (1.285, 12.62), (1.215, 12.66), (1.205, 12.835), (1.03, 12.84), (0.945, 12.93), (0.895, 13.08), (0.875, 13.27), (0.900, 13.36), (0.80, 13.45), (0.60, 13.56), (0.30, 13.575)]
    foro = [(0.83, 10.335), (0.83, 12.52), (r, 12.525)] + arco(0.0, r, 12.53, 18)[1:-1] + [(-r, 12.525), (-0.83, 12.52), (-0.83, 10.335)]
    solido(AS, [(-x, z) for x, z in meta] + meta[::-1], [(foro, None)], -0.03, e)
    prof = [(0, -0.02), (0, 0.095), (0.10, 0.112), (0.20, 0.100), (0.25, 0.055), (0.74, 0.055), (0.78, 0.100), (0.90, 0.116), (1, 0.098), (1, -0.02)]
    aperto(AS, [(-0.83, 12.55), (-0.83, 10.335), (0.83, 10.335), (0.83, 12.55)], [(-1.105, 12.55), (-1.105, 9.99), (1.105, 9.99), (1.105, 12.55)], prof)
    aperto(AS, arco(0, r, 12.52, 20)[::-1], arco(0, 1.045, 12.52, 20)[::-1], prof)
    for r0, r1, z in ((0.853, 0.982, 12.52),):
        aperto(AX, arco(0, r0, z, 20)[::-1], arco(0, r1, z, 20)[::-1], [(0, 0.03), (0, 0.0565), (1, 0.0565), (1, 0.03)])
    box(AX, -1.02, 1.02, 10.085, 10.262, 0.03, 0.0565)
    for s in LAT:
        box(AX, *sorted((s * 0.902, s * 1.032)), 10.262, 12.52, 0.03, 0.0565)
        # spalla: riquadro fra l'arco e la striscia, listello
        prisma(AS, [(s * 1.125, 12.45), (s * 1.125, 12.80), (s * 1.02, 12.80), (s * 0.99, 12.62), (s * 0.99, 12.45)], 0.0, 0.085)
        box(AS, *sorted((s * 0.98, s * 1.205)), 12.795, 12.84, 0.0, 0.105)
        box(AS, *sorted((s * 1.268, s * 1.285)), 10.45, 12.55, 0.0, 0.075)
        box(AS, *sorted((s * 1.115, s * 1.130)), 10.40, 12.30, 0.0, 0.080)
        for i in range(10):
            posa(AS, D["foglie"], s * 0.967, 10.46 + 0.205 * i, 0.053, 0.98, s)
        posa(AS, D["rosetta"], s * 0.985, 10.17, 0.053)
        posa(AS, D["frutta"], s * 1.200, 0.0, e - 0.004, 1.0, s)
        posa(AS, D["campanule"], s * 1.200, 0.0, e - 0.004, 1.0, s)
        # volute e vasi
        voluta(s * 1.50, 10.265, 0.215, 0.075, s, 0.085)
        prisma(AS, [(s * 1.25, 9.985), (s * 1.34, 10.015), (s * 1.42, 10.05), (s * 1.42, 10.46), (s * 1.25, 10.46)], -0.02, 0.080)
        mensola(s * 1.535 + 0.02, 0.178, 10.385, 10.515, 0.195)
        posa(AS, D["vaso_basso"], s * 1.53 + 0.02, 0.0, 0.0, 1.0, s)
        voluta(s * 1.375 + 0.03, 12.715, 0.185, 0.060, s, 0.070)
        prisma(AS, [(s * 1.530 + 0.03, 12.785), (s * 1.585 + 0.03, 12.865), (s * 1.505 + 0.03, 12.855)], -0.02, 0.09)
        mensola(s * 1.340 + 0.04, 0.148, 12.905, 13.025, 0.120)
        posa(AS, D["vaso_alto"], s * 1.340 + 0.045, 0.0, 0.0, 1.0, s)
        posa(AS, D["frontone"], 0.045, 0.0, 0.010, 1.0, s)
    n = 13
    for i in range(n):                                     # foglie nella fascia dell'arco e in quella di sotto
        a = math.pi * (i + 0.5) / n
        if abs(a - math.pi / 2) > 0.13:
            posa(AS, D["foglie"], 0.910 * math.cos(a), 12.52 + 0.910 * math.sin(a), 0.053, 1.0, 1 if a > math.pi / 2 else -1, 1.0, a)
    for i in range(8):
        posa(AS, D["foglie"], (i - 3.5) * 0.215, 10.165, 0.053, 1.02, 1 if i < 4 else -1, 1.02, math.pi / 2)
    # chiave: il mascherone e il suo pennacchio
    posa(AS, D["testa"], 0.030, 0.0, 0.0)
    posa(AS, D["pennacchio"], 0.040, 0.0, 0.0)
    # dentro: fondo con la cornice e la lunetta, davanzale coi sassi, la croce di tronchi, la scritta
    c = 0.015
    box(NI, -0.75, 0.77, 10.60, 13.05, -0.64, -0.605)
    corsa(NI, [(-0.715, -0.62), (0.74, -0.62)], [(0.012, 12.14), (0.030, 12.16), (0.075, 12.24), (0.085, 12.29), (0.0, 12.31)], -0.02)
    aperto(NI, arco(c, 0.47, 12.31, 12)[::-1], arco(c, 0.545, 12.31, 12)[::-1], [(0, -0.62), (0, -0.575), (1, -0.560), (1, -0.62)])
    corsa(DA, [(-0.745, -0.30), (-0.745, 0.0), (0.765, 0.0), (0.765, -0.30)], [(0.0, 10.555), (0.030, 10.565), (0.040, 10.60), (0.038, 10.655), (0.020, 10.675), (0.0, 10.68)], -0.10)
    box(DA, -0.71, 0.735, 10.56, 10.665, -0.62, 0.0)
    posa(PI, D["pietre"], c, 10.665, -0.20, 1.0)
    scritta("IN HOC SIGNO VINCES", -0.755, 0.745, 10.392, 10.545, 0.004, 0.021)
    tronco((0.045, 10.70, -0.49), (0.045, 13.10, -0.49), 0.080, 1)
    tronco((-0.575, 12.37, -0.46), (0.660, 12.365, -0.46), 0.076, 2)


def tronco(p, q, r, seme, n=11, passo=0.13):
    """tronco scuro, storto e con la corteccia a solchi."""
    rnd = random.Random(seme)
    p, q = np.array(p), np.array(q)
    u = (q - p) / np.linalg.norm(q - p)
    a = np.array((0.0, 0.0, 1.0))
    b = np.cross(u, a)
    m = max(3, int(np.linalg.norm(q - p) / passo))
    solchi = [0.84 if k % 3 == 0 else 1.0 + rnd.uniform(-0.03, 0.07) for k in range(n)]
    v = []
    for j in range(m + 1):
        t = j / m
        c = p + (q - p) * t + b * 0.016 * math.sin(5 * t + seme) + a * 0.010 * math.cos(4 * t)
        k_ = (0.80 if j in (0, m) else 1.0) * (1.04 - 0.10 * t)
        for k in range(n):
            w = 2 * math.pi * k / n + 0.25 * t
            v.append(kit.P(*(c + r * k_ * solchi[k] * rnd.uniform(0.95, 1.05) * (math.cos(w) * a + math.sin(w) * b))))
    kit.add(TR2, v, [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(m) for k in range(n)] + [list(range(n))[::-1], list(range(m * n, (m + 1) * n))])


# ---- fianchi, retro, tetto, corpo basso ------------------------------------------------------------------------------------------------
MURETTO = [(-8.35, 0.12), (-9.50, FONDO)]                   # il filo sul vicolo
FINESTRE = ((3.62, 1.02), (9.38, 1.02))                     # centro (metri dalla facciata) e mezza larghezza


def finestrone(c, w, z0, zs, z1):
    k = vano(c, w, z0, zs, 12, z1 - zs)
    dentro = [(c + (x - c) * 0.90, z0 + 0.12 + (z - z0) * 0.93) for x, z in k]
    anello(TR, dentro, k, [(0, -0.42), (0, -0.30), (1, -0.004), (1, -0.42)])                       # spallette svasate e davanzale
    prisma(VE, dentro, -0.40, -0.335)
    for i in range(1, 5):
        x = c - w * 0.9 + 1.8 * w * i / 5
        alto = zs + (z1 - zs) * math.sqrt(max(0.0, 1 - ((x - c) / (w * 0.9)) ** 2)) * 0.94
        box(FE, x - 0.014, x + 0.014, z0 + 0.12, alto + 0.02, -0.34, -0.318)
    for i in range(1, 8):
        z = z0 + 0.12 + (z1 - z0) * 0.93 * i / 8
        h = w * 0.9 * (1.0 if z < zs + 0.08 else math.sqrt(max(0.0, 1 - ((z - zs) / (z1 - zs)) ** 2)))
        box(FE, c - h + 0.01, c + h - 0.01, z - 0.014, z + 0.014, -0.34, -0.320)


def fianchi():
    for lato in LAT:
        p, q = ((L, -0.60), (L, FONDO)) if lato > 0 else ((-L, FONDO), (-L, -0.60))
        with parete(p, q) as W:
            cc = [(c - 0.60 if lato > 0 else W - c + 0.60, w) for c, w in FINESTRE]
            solido(FI, rett(0.0, W, -0.9, 13.73), [(vano(c, w, 8.40, 10.85, 12, 0.90), None) for c, w in cc], -0.55, 0.0)
            for c, w in cc:
                finestrone(c, w, 8.40, 10.85, 11.75)
            corsa(CP, [(-0.02, 0.0), (W + 0.02, 0.0)], [(0.0, 13.62), (0.03, 13.64), (0.05, 13.72), (0.0, 13.78)], -0.45)
            if lato > 0:
                corsa(ZR, [(0.22, 0.0), (W, 0.0)], [(0.085, -0.9), (0.075, 1.06), (0.045, 1.12), (0.0, 1.13)], -0.1)
                box(FI, W - 0.80, W + 0.01, -0.9, 13.66, -0.1, 0.19)
                corsa(ZR, [(W - 0.80, 0.0), (W - 0.80, 0.19), (W + 0.01, 0.19)], [(0.07, -0.9), (0.06, 1.06), (0.03, 1.12), (0.0, 1.13)], -0.1)
    with parete((L, FONDO), (-L, FONDO)) as W:             # dietro: muro liscio con la punta bassa (stimato)
        prisma(FI, [(0.0, -0.9), (W, -0.9), (W, 13.78), (W / 2, 14.55), (0.0, 13.78)], -0.5, 0.0)
        corsa(CP, [(-0.02, 0.0), (W + 0.02, 0.0)], [(0.0, 8.90), (0.05, 8.92), (0.06, 9.02), (0.0, 9.06)], -0.1)
    # tetto di lamiera a due falde
    f0, f1, zg, zc = -1.0, FONDO + 0.45, 13.60, 14.42
    v = [kit.P(x, z, d) for d in (f0, f1) for x, z in ((-L + 0.42, zg), (0.0, zc), (L - 0.42, zg), (L - 0.42, 13.0), (-L + 0.42, 13.0))]
    kit.add(LA, v, [[0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9], [0, 4, 3, 2, 1], [5, 6, 7, 8, 9]])
    tube(LA, (0.0, zc + 0.005, f0), (0.0, zc + 0.005, f1), 0.06, 0.06, 6)
    n = 11
    for i in range(1, n):                                  # le giunte dei fogli
        d = f0 + (f1 - f0) * i / n
        for s in LAT:
            tube(LA, (s * 0.05, zc + 0.012, d), (s * (L - 0.42), zg + 0.012, d), 0.018, 0.018, 4)


def corpo_basso():
    x0, x1, a = MURETTO[0][0], -L + 0.02, MURETTO[1]
    zt = 5.86
    with parete(MURETTO[0], (x1, 0.12)) as W:
        fori = [(rett(x - x0 - w / 2, x - x0 + w / 2, 2.90, 3.36), -0.16) for x, w in ((-7.54, 0.42), (-6.11, 0.38))]
        solido(MB, rett(0.0, W, -0.9, zt - 0.15), fori, -0.35, 0.0)
        for x, w in ((-7.54, 0.42), (-6.11, 0.38)):
            c = x - x0
            box(BU, c - w / 2 - 0.01, c + w / 2 + 0.01, 2.89, 3.37, -0.19, -0.13)
            for i in range(4):
                u = c - w / 2 + w * (i + 0.5) / 4
                tube(GH, (u, 2.90, -0.03), (u, 3.36, -0.03), 0.009, 0.009, 4)
            for z in (3.05, 3.21):
                tube(GH, (c - w / 2, z, -0.03), (c + w / 2, z, -0.03), 0.009, 0.009, 4)
        corsa(MB, [(0.0, -0.3), (0.0, 0.0), (W + 0.02, 0.0)], [(0.0, zt - 0.17), (0.03, zt - 0.16), (0.045, zt - 0.10), (0.075, zt - 0.09), (0.078, zt - 0.03), (0.0, zt)], -0.30)
        # telecamera e scatole dei contatori
        tube(TG, (W - 0.24, 5.30, 0.0), (W - 0.24, 5.26, 0.12), 0.012, 0.012, 5)
        tube(TG, (W - 0.24, 5.25, 0.06), (W - 0.17, 5.21, 0.24), 0.036, 0.036, 8)
        for u, w, z0, z1 in ((1.65, 0.13, 0.24, 0.44), (2.10, 0.11, 0.24, 0.42)):
            box(FE, u - w, u + w, z0, z1, -0.02, 0.05)
    with parete(a, MURETTO[0]) as W:                       # il muro sul vicolo (stimato)
        box(MB, 0.0, W, -0.9, zt - 0.15, -0.35, 0.0)
        corsa(MB, [(-0.02, 0.0), (W, 0.0)], [(0.0, zt - 0.17), (0.03, zt - 0.16), (0.045, zt - 0.10), (0.075, zt - 0.09), (0.078, zt - 0.03), (0.0, zt)], -0.30)
        for u in (4.2, 11.0):
            box(MC, u - 0.62, u + 0.62, 1.90, 3.40, -0.02, 0.03)
            box(BU, u - 0.50, u + 0.50, 2.02, 3.28, -0.02, 0.036)
            for i in range(5):
                tube(GH, (u - 0.42 + 0.21 * i, 2.02, 0.05), (u - 0.42 + 0.21 * i, 3.28, 0.05), 0.012, 0.012, 4)
    with parete((x1, FONDO), a) as W:
        box(MB, 0.0, W, -0.9, zt, -0.35, 0.0)
    lastra(TE, [(x0 + 0.25, -0.1), (a[0] + 0.25, FONDO + 0.25), (x1, FONDO + 0.25), (x1, -0.1)], 5.0, zt - 0.32)


# ---- gradini, marciapiede -------------------------------------------------------------------------------------------------------------
def piano(x):
    """quota del marciapiede: quasi piana davanti ai gradini, scende verso il vicolo."""
    return float(np.interp(x, [-8.9, -6.0, -3.5, 0.0, 5.4], [-0.27, -0.17, -0.05, 0.0, 0.0]))


ALZA = 0.10
FRONTE = lambda x: 3.42 + 0.18 * (5.0 - x)


def bordo(x, d):
    """quota del cordolo: segue la strada, 17-21 centimetri più in alto."""
    return terra(x, d) + float(np.interp(x, [-8.0, -1.0, 4.0], [0.20, 0.21, 0.17]))


def zpav(x, d):
    """lastricato: piano contro il muro e davanti ai gradini, poi scende al cordolo."""
    alto, d0, d1 = piano(x) + ALZA, float(np.interp(x, [-1.0, 3.0], [3.1, 2.4])), FRONTE(x) - 0.25
    return alto if d <= d0 else alto + (bordo(x, FRONTE(x)) - alto) * min(1.0, (d - d0) / (d1 - d0))


CURVA = [(5.0, 3.42), (5.10, 3.20), (5.135, 2.70), (5.16, 2.05), (5.21, 1.45), (5.28, 0.80), (5.37, 0.24), (5.46, -0.10)]      # a destra gira e si chiude sulla lesena
SINI = [(-8.72, 0.05), (-8.80, 2.5), (-8.82, 4.9), (-8.66, 5.45), (-8.25, FRONTE(-8.25))]


def gradini():
    for k, (p, z) in enumerate(GRADI):
        q = [(x * (1 - 0.03 / 4), d - 0.03 if d > 0 else d) for x, d in p]
        lastra(GR, q, -0.6, z - 0.045)
        lastra(GR, [(x * (1 - 0.01 / 4), d - 0.012 if d > 0 else d) for x, d in p], z - 0.07, z)
        filo = p[::-1]
        filo = [filo[0]] + [r for a, b in zip(filo, filo[1:]) for r in ([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b] if math.dist(a, b) > 3 else [b])]
        lun = [0.0]
        for a, b in zip(filo, filo[1:]):
            lun.append(lun[-1] + math.dist(a, b))
        t = 0.0
        while t < lun[-1] - 0.05:                          # il toro: blocchi col bordo consumato
            w = min(CASO.uniform(0.75, 1.25), lun[-1] - t)
            if lun[-1] - t - w < 0.4:
                w = lun[-1] - t
            u0, u1 = t + 0.004, t + w - 0.004
            tagli = [u0] + [u for u in lun if u0 + 0.05 < u < u1 - 0.05] + [u1]
            pl = [(float(np.interp(u, lun, [r[0] for r in filo])), float(np.interp(u, lun, [r[1] for r in filo]))) for u in tagli]
            g, o = CASO.uniform(-0.006, 0.006), CASO.uniform(-0.010, 0.008)
            corsa(GN, pl, [(-0.040, z - 0.105), (-0.008 + o, z - 0.092), (0.004 + o, z - 0.055), (0.0 + o, z - 0.022), (-0.020 + o, z + 0.003 + g)], -0.13)
            t += w


def marciapiede():
    filo = curva(SINI, 4) + [(x, FRONTE(x)) for x in (-6.0, -4.0, -2.0, 0.0, 2.0, 3.6)] + curva(CURVA, 4)
    lun = [0.0]
    for a, b in zip(filo, filo[1:]):
        lun.append(lun[-1] + math.dist(a, b))

    def punto(t, e):                                       # t metri lungo il filo, e metri verso la strada
        x, d = (float(np.interp(t, lun, [p[k] for p in filo])) for k in (0, 1))
        i = min(max(int(np.searchsorted(lun, t)), 1), len(filo) - 1)
        (a, b), (c, g) = filo[i - 1], filo[i]
        s = math.dist((a, b), (c, g))
        return x - (g - b) / s * e, d + (c - a) / s * e
    # il lastricato: contro il muro sta dieci centimetri sopra il cordolo
    def tavola(righe):                                     # righe di punti (x, d, z), tutte lunghe uguali
        m, v = len(righe[0]), [kit.P(x, z, d) for r in righe for x, d, z in r]
        kit.add(PV, v, [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(len(righe) - 1) for k in range(m - 1)])
    tavola([[(x, d, zpav(x, d)) for d in (-0.02, float(np.interp(x, [-1.0, 3.0], [3.1, 2.4])), FRONTE(x) - 0.25)] for x in (-8.6, -7.6, -6.4, -5.2, -4.0, -2.8, -1.6, -0.4, 0.8, 2.0, 3.2, 4.2, 4.60)])
    tavola([[(4.60, d, zpav(4.60, d)), (x, d, bordo(x, d))] for d, x in ((3.24, 4.72), (2.9, 4.84), (2.4, 4.89), (1.4, 4.95), (0.6, 5.06), (-0.02, 5.24))][::-1])
    t = 0.0
    while t < lun[-1] - 0.1:
        w = min(CASO.uniform(0.60, 1.05) if punto(t, 0)[0] < 4.6 else CASO.uniform(0.40, 0.60), lun[-1] - t)
        if lun[-1] - t - w < 0.35:
            w = lun[-1] - t
        q, z = CASO.uniform(-0.012, 0.012), bordo(*punto(t + w / 2, 0)) + CASO.uniform(-0.007, 0.007)
        p = [(*punto(u, e), h) for e, h in ((-0.32, z), (-0.035 + q, z), (q, z - 0.035), (0.006 + q, z - 0.60), (-0.32, z - 0.60)) for u in (t + 0.005, t + w - 0.005)]
        kit.add(CB, [kit.P(u, h, d) for u, d, h in p], [[2 * k, 2 * k + 1, (2 * k + 3) % 10, (2 * k + 2) % 10] for k in range(5)] + [[0, 2, 4, 6, 8], [9, 7, 5, 3, 1]])
        t += w
    lathe(RI, 4.62, 0.80, ALZA + 0.001, [(0.0, 0.17), (0.008, 0.17), (0.010, 0.15), (0.010, 0.01)], seg=14)                # tombino
    lathe(CB, 4.43, 2.72, 0.03, [(0.0, 0.215), (0.03, 0.205), (0.035, 0.150), (0.14, 0.144), (0.24, 0.134), (0.305, 0.112), (0.335, 0.070), (0.345, 0.01)], seg=14)     # paracarro


def arredi():
    # cartello marrone dell'oratorio
    x, d = 4.46, 0.55
    lathe(GH, x, d, ALZA, [(0.0, 0.070), (0.04, 0.070), (0.06, 0.045), (0.10, 0.045), (0.12, 0.032)], seg=10)
    tube(GH, (x, 0.05, d), (x, 3.24, d), 0.030, 0.030, 8)
    balla(GH, x, 3.27, d, 0.036, 7)
    c = 4.505
    box(LT, c - 0.200, c + 0.200, 2.575, 3.205, d + 0.030, d + 0.044)
    box(CA, c - 0.188, c + 0.188, 2.587, 3.193, d + 0.036, d + 0.047)
    box(LT, c - 0.085, c + 0.085, 2.955, 3.140, d + 0.04, d + 0.050)
    prisma(CA, [(c - 0.055, 2.975), (c + 0.055, 2.975), (c + 0.055, 3.045), (c, 3.095), (c - 0.055, 3.045)], d + 0.04, d + 0.052)
    box(LT, c - 0.016, c + 0.016, 2.975, 3.025, d + 0.04, d + 0.054)
    for testo, w, z, h in (("ORATORIO", 0.090, 2.885, 0.040), ("CONFRATERNALE", 0.155, 2.815, 0.040), ("DEL SS.MO CROCEFISSO", 0.168, 2.745, 0.036), ("(1714)", 0.050, 2.675, 0.036)):
        scritta(testo, c - w, c + w, z - h / 2, z + h / 2, d + 0.0485, 0.0055, LT)
    # i due faretti posati sul marcapiano
    for x in (-3.22, 2.86):
        v = [kit.P(x + a, 9.53 + b, e) for e, b in ((0.30, -0.02), (0.57, -0.04), (0.57, 0.07), (0.30, 0.17)) for a in (-0.18, 0.18)]
        kit.add(FE, v, [[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6], [6, 7, 1, 0], [0, 2, 4, 6], [7, 5, 3, 1]])
    # sul fianco: targa della via, targa vuota, lanterna, pluviale
    with parete((5.35, 0.05), (5.35, -0.82)):
        box(TG, 0.28, 0.69, 3.22, 3.42, -0.01, 0.018)
        scritta("VIA", 0.42, 0.55, 3.350, 3.398, 0.0195, 0.008, BU)
        scritta("ROSARIO", 0.33, 0.64, 3.255, 3.315, 0.0195, 0.008, BU)
    with parete((L, 0.0), (L, -10.0)):
        box(TG, 1.0, 1.75, 3.22, 3.62, -0.01, 0.022)
        s = 3.23
        macchia(RI, s + 0.02, 4.30, 0.055, 0.40, 0.0, 9, 10)
        box(GH, s - 0.022, s + 0.022, 4.35, 4.95, 0.0, 0.035)
        tube(GH, (s, 4.83, 0.02), (s, 4.86, 0.75), 0.017, 0.015, 6)
        q = curva([(0.03, 4.39), (0.22, 4.44), (0.42, 4.64), (0.62, 4.83)], 4)
        for a, b in zip(q, q[1:]):
            tube(GH, (s, a[1], a[0]), (s, b[1], b[0]), 0.012, 0.012, 5)
        gan.lanterna(s, 4.87, 0.75)
        tube(FE, (1.06, 1.18, 0.07), (1.06, 2.90, 0.07), 0.050, 0.050, 9)
        tube(ZR, (1.06, -0.25, 0.14), (1.06, 1.20, 0.08), 0.056, 0.056, 9)
        for z in (1.5, 2.6):
            box(FE, 1.0, 1.12, z, z + 0.03, -0.01, 0.125)
        for o in (0.0, 0.045):                             # cavi lungo il fianco
            q = [(3.25, 4.35, 0.02), (3.4, 4.02, 0.02), (6.0, 3.90, 0.02), (11.0, 3.93, 0.02), (17.2, 3.88, 0.02)]
            for a, b in zip(q, q[1:]):
                tube(GH, (a[0], a[1] - o, a[2]), (b[0], b[1] - o, b[2]), 0.009, 0.009, 4)


# ---- collisioni ----------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        lastra(MU, [(-L, FONDO), (L, FONDO), (L, -0.85), (5.36, -0.82), (5.36, 0.05), (5.17, 0.13), (4.31, 0.13), (4.31, 0.0), (-4.31, 0.0), (-4.31, 0.13), (-5.17, 0.13), (-5.36, 0.05), (-5.36, -0.82), (-L, -0.85)], -0.9, 14.4)
        prisma(MU, [(-2.2, 14.3), (2.2, 14.3), (0.0, 16.05)], -1.0, 0.30)
        box(AR, -5.9, 5.9, 9.05, 9.50, -1.4, 0.70)
        for s in LAT:
            box(AR, *sorted((s * 4.20, s * 5.46)), -0.9, 1.20, -0.9, 0.24)
            box(AR, s * PORTA - 1.38, s * PORTA + 1.38, 4.12, 4.41, 0.0, 0.30)
        lastra(MB, [MURETTO[0], MURETTO[1], (-L, FONDO), (-L, 0.12)], -0.9, 5.84)
        for p, z in GRADI:
            lastra(GR, p, -0.6, z)
        q = [-8.6, -6.0, -3.5, 0.0, 2.5, 5.0]
        for a, b in zip(q, q[1:]):
            v = [kit.P(x, z, d) for x in (a, b) for d, z in ((0.0, -0.8), (0.0, zpav(x, 0.0)), (float(np.interp(x, [-1.0, 3.0], [3.1, 2.4])), zpav(x, 0.0)), (FRONTE(x), bordo(x, FRONTE(x))), (FRONTE(x), -0.8))]
            kit.add(CB, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5] for k in range(5)])
        lastra(CB, [(5.0, 3.42), (5.14, 2.7), (5.21, 1.45), (5.40, 0.0), (5.0, 0.0)], -0.7, 0.020)
        box(CB, 4.32, 4.60, -0.3, 0.36, 2.66, 2.94)
        box(GH, 4.42, 4.50, -0.3, 3.2, 0.51, 0.59)
    solo_urto(f)


# ---- texture ------------------------------------------------------------------------------------------------------------------------
def maioliche():
    """il pannello ridipinto, su due texture da 256: sei file di piastrelle ciascuna."""
    t = maiolica.pannello()
    n, img = 256, {}
    for m, z0 in ((M2, ZM0), (M1, TAGLIO)):
        lato, out, s = kit.TILE[m], np.zeros((n, n, 3)), 4
        for a in range(s):
            for b in range(s):
                u, v = (np.arange(n) + (a + 0.5) / s) / n * lato, (np.arange(n) + (b + 0.5) / s) / n * lato
                x = (u + XM) % lato - XM
                z = (v - (z0 - GIU) + 0.03) % lato + z0 - 0.03
                px_ = np.clip(((x + XM) / (2 * XM) * maiolica.LARGO).astype(int), 0, maiolica.LARGO - 1)
                py_ = np.clip(((ZM1 - z) / (ZM1 - ZM0) * maiolica.ALTO).astype(int), 0, maiolica.ALTO - 1)
                out += t[np.ix_(py_, px_)] / s ** 2
        img[m] = salva(m, out, FILE)
    return img


def scrostata(nome, seme, forza, tinta, quanto, n=128, grana=16):
    """tinta a calce un po' mangiata: chiazze piccole di un altro colore e puntini."""
    rng = np.random.default_rng(seme)
    t = np.array(kit.COLORS[nome]) * (1 + forza * morbida(rng, n, 4) + forza * 0.7 * nuvole(rng, n, 16) + rng.uniform(-0.025, 0.025, (n, n)))[..., None]
    m = np.clip(1.6 * (0.30 * morbida(rng, n, 8) + 0.60 * nuvole(rng, n, grana) + 0.55 * nuvole(rng, n, n // 4)) - 0.55, 0, 1)[..., None] * quanto
    return salva(nome, np.clip(t * (1 - m) + np.array(tinta) * m, 0, 1), FILE)


def incavi(ob):
    """le facce scolpite chiuse fra le altre prendono la tinta più scura: nella pietra vera lì resta lo sporco."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = ob.data
    v, f = [q.co.copy() for q in me.vertices], [tuple(p.vertices) for p in me.polygons]
    bvh, r = BVHTree.FromPolygons(v, f), random.Random(9)
    raggi = []
    while len(raggi) < 26:
        q = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        raggi.append(q)
    nomi = [m.name for m in me.materials]
    qui, scuro = nomi.index(AS), nomi.index(AX)
    n = 0
    for p in me.polygons:
        if p.material_index == qui and p.area < 0.0022:          # i piani grandi restano chiari
            c, w, tot, chiusi = p.center + p.normal * 0.004, p.normal, 0, 0
            for q in raggi:
                k = q.dot(w)
                if abs(k) > 0.15:
                    tot += 1
                    chiusi += bvh.ray_cast(c, q if k > 0 else -q, 0.16)[0] is not None
            if chiusi > 0.60 * tot:
                p.material_index = scuro
                n += 1
    return n


FERMI = (MU, AR, TR, FI, ZR, CO, NI, PO, M1, M2, MC, MS, LA, CP, TE, MB, GR, PV, CB, VE)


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
    for f, a in ((muri, ()), (ordini, ()), (porta, (-1,)), (porta, (1,)), (pannello, ()), (nicchia, (D,)), (fianchi, ()), (corpo_basso, ()), (gradini, ()), (marciapiede, ()), (arredi, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    box(AX, -0.02, 0.02, 10.05, 10.09, -0.02, 0.01)          # tiene vivo il materiale degli incavi
    ob = kit.build(ID)
    print("incavi:", incavi(ob))
    ob["lod1_min"] = 0.20
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((LT, BU, PB))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 7, 1.8), (-2, 1.2, 2.4), (2, 1.2, 2.4), (-6, 5, 1.8), (6.4, 4, 1.8), (0, 12, 1.8), (6.6, -3, 1.8), (6.6, -10, 1.8), (6.6, -17, 1.8), (-7, 3, 1.8), (-10, 3, 1.8), (-10.5, -8, 1.8), (9, 8, 1.8),
                                                 (0, 9, 9), (6, 8, 14), (-7, 6, 13), (0, 4, 12), (14, 10, 22), (13, -20, 20), (0, 16, 24), (-14, 5, 24), (-14, -24, 24), (0, -32, 20), (-7, -4, 8), (3, 1.8, 11), (-3, 1.8, 11), (0.5, 1.5, 12.2), (0, 1.0, 11.3))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.5))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1714, {
        PO: r(0.10, 0.006), PB: r(0.10, 0.004), MS: r(0.05, 0.006), GN: r(0.10, 0.016), GH: r(0.10, 0.0), FE: r(0.07, 0.004), RI: r(0.20, 0.02), BU: r(0.05, 0.0), TG: r(0.04), LT: r(0.03, 0.0), VT: r(0.10, 0.0), VE: r(0.12, 0.0), LE: r(0.06, 0.0), CA: r(0.05, 0.0),
        BI: r(0.05, 0.01), DA: r(0.08, 0.02), PI: r(0.10, 0.02), TR2: ("rumore", 128, 0.28, 0.03), CB: r(0.12, 0.020), PV: ("conci", 128, 5, 4, 0.09, 0.80, 0.05), GR: ("conci", 128, 3, 2, 0.08, 0.84, 0.06), BA: ("conci", 128, 4, 3, 0.10, 0.80, 0.06)})
    for m, s, v in ((MU, 51, 0.012), (TR, 52, 0.02), (FI, 53, 0.045), (ZR, 54, 0.045), (NI, 55, 0.03), (MC, 56, 0.022), (ST, 57, 0.03), (LA, 58, 0.05), (CP, 59, 0.05), (TE, 60, 0.05), (MB, 61, 0.014)):
        img[m] = intonaco(m, s, v)
    img[AR] = scrostata(AR, 63, 0.020, (0.985, 0.80, 0.64), 0.45, 256, 32)
    img[AS] = scrostata(AS, 64, 0.035, (0.97, 0.85, 0.75), 0.75)
    img[AX] = scrostata(AX, 66, 0.04, (0.90, 0.60, 0.42), 0.40)
    img[CO] = scrostata(CO, 65, 0.05, (0.62, 0.52, 0.41), 0.70)
    img.update(maioliche())
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
