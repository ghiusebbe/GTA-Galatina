"""
Chiesa di San Biagio a Galatina (già Santa Caterina Novella): facciata di carparo coi tre archi delle volte antiche murati, il portale coi
cavalli alati, il finestrone del 1619, il fianco con le sei finestre, il campanile a due piani di campane; davanti il sagrato ribassato.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatina_san_biagio.blend --python Modelli/galatina_san_biagio.py [-- bozza]
    blender -b Modelli/galatina_san_biagio.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto con la macchina ricostruita, pianta di OpenStreetMap, Carta Tecnica, ortofoto di più anni
(Tools/sorgenti/galatina_san_biagio/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = mezzo della navata, positivo a destra di chi guarda), d verso la strada (0 = filo della facciata),
z = 0 sulla soglia della porta, 68 cm sotto il terreno del gioco nel punto del luogo (5 m dietro la facciata): il sagrato sta in un buco del
terreno ("scavo" in world.json) e i pavimenti li fa questo modello.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import galatina_san_biagio_figure as figure  # noqa: E402
import lecce_angelo as lan  # noqa: E402
import lecce_carmine as lca  # noqa: E402
import lecce_grazia as lgr  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, curvo, dente, fila, fogliolina, giro, lungo, scaglia, tra  # noqa: E402
from lecce_grazia import aperto  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, lastra, nastro, posa, solido, volto  # noqa: E402

ID = "galatina_san_biagio"
N, FILE = "gsb_", "galatina_sb_"
GIU = 0.68                                                 # il punto del luogo sta 68 cm sopra la soglia (terreno.json)
kit.P = lambda x, z, d: _P(x, z - GIU, d)
LAT = (-1, 1)

CP, ML, MT, RM, RC, RS, RR, CO, CF, SC, SF, SO, SP, ZO, MN, MG, PO, PI, VT, FE, IN, IG, CC, CB, NI, PL, TG, BU, PR, CE, CR, TE, BI, AR, VE, LA, LT, FA, LE, GR, FO, SN, MC, PE, MU = (N + n for n in (
    "carparo", "muro", "muro_tufo", "malta", "pietre_chiare", "pietre_scure", "pietre_rosse", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "solchi", "muschio", "zoccolo", "macchie", "macchie_chiare", "porta", "porta_bruna",
    "vetro", "ferro", "intonaco", "intonaco_grigio", "campanile", "campane", "nicchia", "pluviali", "terrazzo", "buio", "mattonelle", "cemento", "cordolo", "terra", "ringhiera", "arbusti", "verde", "lapide", "lettere", "faro", "liscio", "prato", "fondo", "muschio_scuro", "macchie_tufo", "peducci", "muffa"))
kit.COLORS.update({
    CP: (0.695, 0.60, 0.51), ML: (0.835, 0.755, 0.655), MT: (0.775, 0.695, 0.585), RM: (0.735, 0.655, 0.55), RC: (0.61, 0.52, 0.425), RS: (0.405, 0.375, 0.33), RR: (0.63, 0.485, 0.39), CO: (0.775, 0.685, 0.575), CF: (0.79, 0.70, 0.59), FO: (0.62, 0.53, 0.425), SN: (0.40, 0.37, 0.31), MC: (0.575, 0.49, 0.40), PE: (0.80, 0.72, 0.61), MU: (0.335, 0.31, 0.275),
    SC: (0.785, 0.695, 0.585), SF: (0.80, 0.71, 0.60), SO: (0.53, 0.445, 0.35), SP: (0.45, 0.41, 0.345), ZO: (0.665, 0.60, 0.505), MN: (0.50, 0.445, 0.38), MG: (0.765, 0.69, 0.585), PO: (0.075, 0.066, 0.066), PI: (0.19, 0.115, 0.095),
    VT: (0.085, 0.185, 0.225), FE: (0.13, 0.17, 0.19), IN: (0.755, 0.665, 0.57), IG: (0.735, 0.695, 0.63), CC: (0.655, 0.545, 0.44), CB: (0.10, 0.11, 0.11), NI: (0.84, 0.735, 0.63), PL: (0.20, 0.15, 0.135), TG: (0.70, 0.67, 0.61),
    BU: (0.05, 0.045, 0.04), PR: (0.66, 0.475, 0.455), CE: (0.60, 0.585, 0.55), CR: (0.575, 0.555, 0.52), TE: (0.37, 0.30, 0.205), BI: (0.90, 0.90, 0.88), AR: (0.42, 0.13, 0.09), VE: (0.23, 0.30, 0.12), LA: (0.86, 0.86, 0.84),
    LT: (0.15, 0.17, 0.22), FA: (0.13, 0.155, 0.185), LE: (0.785, 0.695, 0.58), GR: (0.40, 0.42, 0.21)})
kit.TILE.update({CP: 4.0, ML: 4.8, MT: 4.0, RM: 1.5, RC: 1.0, RS: 1.0, RR: 1.0, CO: 2.0, CF: 2.0, SC: 1.4, SF: 1.4, SO: 1.4, SP: 1.5, ZO: 2.4, MN: 2.0, MG: 2.0, PO: 1.0, PI: 1.0, VT: 0.41, FE: 1.0, IN: 6.0, IG: 5.0, CC: 4.0, CB: 1.0,
                 NI: 3.0, PL: 1.0, TG: 4.0, BU: 1.0, PR: 1.6, CE: 4.0, CR: 2.0, TE: 3.0, BI: 1.0, AR: 0.6, VE: 0.6, LA: 1.0, LT: 1.0, FA: 1.0, LE: 2.4, GR: 2.0, FO: 1.4, SN: 1.5, MC: 2.0, PE: 2.6, MU: 1.0})
MF, MA, MP = N + "muffa_muro", N + "muffa_strada", N + "muffa_pilastro"      # pareti dell'annesso con la muffa nella texture
kit.COLORS.update({MF: (0.76, 0.695, 0.60), MA: (0.745, 0.70, 0.63), MP: (0.735, 0.65, 0.56)})
kit.TILE.update({MF: 6.0, MA: 8.0, MP: 6.0})
A, B = (-16.0, -5.0), (16.0, -5.0)
for m_ in (lca, lgr, lsi, lan):                            # gli attrezzi delle altre chiese disegnano coi materiali di questa
    for k_, v_ in dict(MU=ML, LE=LE, LI=LE, SO=SO, CO=CO, CF=CF, SC=SC, SF=SF, OM=SO, ZO=ZO, NI=NI, SP=SP, PA=LE, FILE=FILE).items():
        setattr(m_, k_, v_)
lsi.FI, lsi.SO, lsi.SA = SF, SO, SO

# ---- quote e piante -----------------------------------------------------------------------------------------------------------------
W, XS, XA = 7.46, 13.67, -12.70                            # mezza navata, fianco destro, muro dell'ufficio parrocchiale
OP, VANO, ZV = -0.10, 1.185, 5.26                          # asse, mezza luce e architrave della porta
OW, VF = -0.09, 1.03                                       # asse e mezza luce del finestrone
FONDO = -46.6
PILE = [(-5.75, -7.20), (-11.35, -12.90), (-17.05, -18.55), (-22.75, -24.25), (-28.45, -29.95), (-34.15, -35.65), (-39.85, -41.35)]
RNG = np.random.default_rng(1619)
CASO = random.Random(1619)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs) nelle z di questo file."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return (a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v) + GIU


def su_linea(pl, x):
    return float(np.interp(x, [p[0] for p in pl], [p[1] for p in pl]))


# ---- muri della facciata ------------------------------------------------------------------------------------------------------------
# archi delle volte antiche: linea di fuori e linea di dentro dei conci
ARCHI = {
    "mezzo": ([(-2.55, 7.45), (-2.50, 8.10), (-2.02, 8.86), (-1.50, 9.36), (-1.00, 9.66), (-0.50, 9.90), (0.0, 9.99), (0.5, 10.02), (1.0, 10.01), (1.6, 9.91), (2.2, 9.71), (2.72, 9.44), (3.22, 9.12), (3.72, 8.68), (4.10, 8.02), (4.24, 7.36)],
              [(-2.15, 7.40), (-2.08, 7.95), (-1.62, 8.62), (-1.14, 9.05), (-0.72, 9.32), (-0.30, 9.50), (0.08, 9.56), (0.5, 9.58), (0.95, 9.57), (1.45, 9.47), (1.98, 9.28), (2.45, 9.02), (2.90, 8.70), (3.34, 8.26), (3.72, 7.72), (3.92, 7.22)]),
    "sinistro": ([(-7.46, 10.03), (-6.95, 10.01), (-6.45, 9.88), (-5.95, 9.66), (-5.45, 9.34), (-4.98, 8.96), (-4.62, 8.52), (-4.32, 8.02), (-4.22, 7.42)],
                 [(-7.46, 9.70), (-7.02, 9.66), (-6.58, 9.54), (-6.12, 9.32), (-5.68, 9.02), (-5.27, 8.66), (-4.93, 8.24), (-4.64, 7.74), (-4.47, 7.26)]),
    "destro": ([(5.86, 7.30), (5.95, 7.95), (6.20, 8.48), (6.52, 8.88), (6.92, 9.18), (7.46, 9.42)],
               [(6.10, 7.30), (6.24, 7.84), (6.52, 8.28), (6.84, 8.62), (7.14, 8.86), (7.46, 9.03)])}


def dentro_a(z, linee, verso):
    """x della linea alla quota z (linee che salgono o scendono)."""
    for (xa, za), (xb, zb) in zip(linee, linee[1:]):
        if min(za, zb) <= z <= max(za, zb) and abs(zb - za) > 1e-6:
            return xa + (xb - xa) * (z - za) / (zb - za)
    return None


def concio(mat, p, d0, d1, smusso=0.018):
    """pietra a quattro lati con gli spigoli mangiati."""
    c = (sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4)
    s = [(x + (c[0] - x) * smusso / max(0.05, math.dist((x, z), c)), z + (c[1] - z) * smusso / max(0.05, math.dist((x, z), c))) for x, z in p]
    v = [kit.P(x, z, d0) for x, z in p] + [kit.P(x, z, d1 - smusso) for x, z in p] + [kit.P(x, z, d1 + CASO.uniform(-0.012, 0.012)) for x, z in s]
    kit.add(mat, v, [[4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i] for k in (0, 1) for i in range(4)] + [[8, 9, 10], [8, 10, 11]])


def conci_arco(nome, scuro):
    fuori, dentro = (curvo(l, 4) for l in ARCHI[nome])
    n = len(fuori)
    lun = [0.0]
    for a, b in zip(fuori, fuori[1:]):
        lun.append(lun[-1] + math.dist(a, b))
    prisma(RM, fuori + dentro[::-1], -0.6, 0.014)
    t, tt = 0.0, []
    while t < lun[-1] - 0.12:
        tt.append(t)
        t += CASO.uniform(0.20, 0.34)
    tt.append(lun[-1])
    at = lambda l, t: tuple(float(np.interp(t, lun, [p[k] for p in l])) for k in (0, 1))
    for a, b in zip(tt, tt[1:]):
        e = 0.012
        p = [at(dentro, a + e), at(dentro, b - e), at(fuori, b - e), at(fuori, a + e)]
        x = (p[0][0] + p[2][0]) / 2
        r = CASO.random()
        concio(RS if r < scuro(x) else RR if r > 0.96 else RC, p, -0.05, 0.050 + CASO.uniform(0, 0.03))


def rustico(x_sin, x_des, z0, z1, ombra):
    """muratura a pietre grosse fra due archi: x_sin e x_des = estremi alla quota z; ombra(x, z) = quanto è nera."""
    z = z0
    while z < z1 - 0.08:
        h = min(CASO.uniform(0.19, 0.28), z1 - z)
        m = z + h / 2
        a, b = x_sin(m), x_des(m)
        x = a + 0.01
        while x < b - 0.10:
            w = CASO.uniform(0.18, 0.46)
            w = b - x if b - x - w < 0.14 else w
            j = lambda: CASO.uniform(-0.018, 0.018)
            r = CASO.random()
            e = 0.018
            concio(RS if r < ombra(x + w / 2, m) else RR if r > 0.96 else RC, [(x + e, z + e + j()), (x + w - e, z + e + j()), (x + w - e + j(), z + h - e + j()), (x + e + j(), z + h - e + j())], -0.05, 0.050 + CASO.uniform(-0.015, 0.03), 0.030)
            x += w
        z += h


def blocchi(mat, x0, x1, z0, z1, n, d):
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        concio(mat, [(a + 0.01, z0), (b - 0.01, z0), (b - 0.01, z1), (a + 0.01, z1)], -0.1, 0.055 + d + CASO.uniform(0, 0.02))


def muri():
    a, b = OP - VANO, OP + VANO
    fin = rett(OW - VF, OW + VF, 11.95, 14.92)
    # ordine alto: carparo rosato a corsi di 28 cm
    solido(CP, rett(-W, W, 9.55, 17.0), [(fin, -0.42)], -0.9, 0.0)
    box(MT, -W, W, 16.98, 17.80, -0.9, 0.0)
    # muro liscio di sotto, col vano della porta
    nic = [(-1.05, 7.45), (0.68, 7.45), (0.68, 9.05), (0.42, 9.24), (0.10, 9.42), (-0.19, 9.53), (-0.48, 9.42), (-0.79, 9.24), (-1.05, 9.05)]
    solido(ML, [(-W, -0.9), (a, -0.9), (a, ZV), (b, ZV), (b, -0.9), (XS, -0.9), (XS, 10.6), (7.40, 10.6), (7.40, 9.60), (-W, 9.60)], [(nic, -0.14)], -0.9, 0.0)
    kit.prism(NI, [(x, z) for x, z in nic], -0.16, -0.132)
    box(CR, a - 0.02, b + 0.02, -0.5, 0.02, -1.0, 0.25)
    # i peducci lisci sotto le mensole, e il muro rustico fra gli archi
    sin_ = lambda z: su_linea([(7.40, -4.22), (8.02, -4.32), (8.52, -4.62), (8.96, -4.98), (9.34, -5.45), (9.70, -6.0)], z)
    s1 = lambda z: su_linea([(7.40, -2.55), (8.10, -2.50), (8.86, -2.02), (9.36, -1.50), (9.70, -0.95)], z)
    d0 = lambda z: su_linea([(7.36, 4.24), (8.02, 4.10), (8.68, 3.72), (9.12, 3.22), (9.44, 2.72), (9.80, 2.2)], z)
    d1 = lambda z: su_linea([(7.30, 5.86), (7.95, 5.95), (8.48, 6.20), (8.88, 6.52), (9.18, 6.92), (9.42, 7.45)], z)
    for f0, f1, z0, z1 in ((sin_, s1, 7.40, 9.62), (d0, d1, 7.32, 9.66)):
        zz = np.linspace(z0, z1, 7)
        prisma(RM, [(f0(z), z) for z in zz] + [(f1(z), z) for z in zz[::-1]], -0.6, 0.012)
    # sotto, i peducci di pietra chiara che arrivano alle mensole
    prisma(PE, [(-4.47, 7.42), (-4.36, 7.0), (-4.26, 6.6), (-4.20, 6.0), (-2.30, 6.0), (-2.30, 7.42)], -0.3, 0.035)
    prisma(PE, [(3.92, 7.33), (4.01, 6.9), (4.08, 6.4), (4.10, 5.9), (5.76, 5.9), (5.80, 6.4), (5.90, 6.85), (6.08, 7.33)], -0.3, 0.035)
    rustico(sin_, s1, 7.82, 9.36, lambda x, z: 0.42 if x > -3.9 else 0.30)
    rustico(d0, d1, 7.74, 9.40, lambda x, z: 0.45)
    blocchi(RS, -4.24, -2.55, 7.42, 7.82, 4, -0.02)
    blocchi(RS, 4.22, 5.88, 7.33, 7.74, 4, -0.02)
    blocchi(RS, -5.72, -1.45, 9.37, 9.61, 13, 0.0)
    blocchi(RS, 2.55, 7.15, 9.41, 9.65, 14, 0.0)
    conci_arco("mezzo", lambda x: 0.12 if x < 0 else 0.35 if x < 2.4 else 0.70)
    conci_arco("sinistro", lambda x: 0.55)
    conci_arco("destro", lambda x: 0.65)
    # toppe chiare rifatte nel carparo (x0, x1, corso, corsi)
    c = 4.0 / 14
    for x0, x1, k, n in ((5.70, 6.05, 52, 1), (5.60, 6.30, 51, 1), (5.70, 6.35, 50, 1), (5.65, 7.15, 49, 1), (4.75, 5.50, 47, 1), (6.80, 7.25, 47, 1), (4.80, 5.30, 46, 1), (5.80, 6.55, 46, 1), (5.75, 6.60, 45, 1), (5.45, 6.45, 44, 1),
                         (6.05, 6.50, 43, 1), (-6.80, -4.80, 51, 1), (-6.95, -4.78, 50, 1), (-6.95, -5.90, 49, 1), (-6.55, -6.10, 47, 1), (3.20, 3.35, 51, 1), (-2.90, -2.70, 50, 1)):
        box(ML, x0, x1, k * c + 0.012, (k + n) * c - 0.012, -0.05, 0.010)


def macchia(mat, x0, x1, z0, su, h0, h1, d, passo=0.10, giri=0.35):
    """velo di colore coi bordi mossi: parte da z0 e scende (su = -1) o sale (1) da h0 a h1 metri."""
    d += 0.007
    n = max(2, round((x1 - x0) / passo))
    xs = np.linspace(x0, x1, n + 1)
    nodi = np.arange(x0 - 1, x1 + 2, giri)
    h = np.interp(xs, nodi, RNG.uniform(h0, h1, len(nodi))) + RNG.uniform(-0.05, 0.05, n + 1) * min(1, h1)
    h *= np.minimum(1, np.minimum(xs - x0, x1 - xs) / 0.12 + 0.25)
    v = [kit.P(x, z0, d) for x in xs] + [kit.P(x, z0 + su * max(q, 0.02), d) for x, q in zip(xs, h)]
    kit.add(mat, v, [[i, i + 1, n + 2 + i, n + 1 + i][::su] for i in range(n)])


def colatura(mat, x, z1, z0, w, d):
    """striscia d'acqua lungo il muro."""
    d += 0.008
    n = max(3, round((z1 - z0) / 0.28))
    v = []
    for k in range(n + 1):
        z, e = z1 + (z0 - z1) * k / n, w * (0.55 + 0.45 * CASO.random()) * (1 if 0 < k < n else 0.35)
        c = x + CASO.uniform(-0.02, 0.02)
        v += [kit.P(c - e / 2, z, d), kit.P(c + e / 2, z, d)]
    kit.add(mat, v, [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(n)])


def gocce(mat, x0, x1, z, h0, h1, d, quante, largo=0.07):
    """sgocciolature fitte e sottili sotto una cornice."""
    for _ in range(quante):
        x = CASO.uniform(x0, x1)
        colatura(mat, x, z, z - CASO.uniform(h0, h1), largo * CASO.uniform(0.6, 1.4), d + CASO.uniform(0, 0.002))


def muffa(x0, x1, z1, z0, d, quante, mat=None):
    """chiazze nere di muffa: fitte in alto, sempre piu' rade scendendo, a colonne."""
    nodi = [CASO.uniform(x0, x1) for _ in range(max(2, round(abs(x1 - x0) / 0.22)))]
    for _ in range(quante):
        x, z = CASO.choice(nodi) + CASO.gauss(0, 0.085), z1 - (z1 - z0) * CASO.random() ** 1.9
        w, h = CASO.uniform(0.02, 0.085), CASO.uniform(0.04, 0.26)
        if not x0 + w < x < x1 - w:
            continue
        e = d + CASO.uniform(0.010, 0.016)
        b = [(x + w * q * CASO.uniform(0.6, 1.2), z + h * p * CASO.uniform(0.7, 1.2)) for q, p in ((1.0, 0.1), (0.5, 0.8), (-0.4, 0.9), (-1.0, 0.0), (-0.5, -0.9), (0.4, -0.8))]
        kit.add(mat or MU, [kit.P(u, v, e) for u, v in b], [[0, 1, 2, 3], [0, 3, 4, 5]])


def macchie():
    for x0, x1, h, n in ((-7.40, -5.9, 0.7, 12), (-5.5, -4.3, 0.55, 8), (-3.9, -2.75, 1.0, 12), (2.95, 3.40, 1.0, 5), (3.6, 4.7, 0.9, 9), (5.0, 5.9, 0.6, 6), (6.1, 7.30, 0.7, 9)):
        gocce(MC, x0, x1, 16.61, h * 0.25, h, 0.005, n)
    for x, z1, z0, w, m in ((2.62, 9.0, 7.0, 0.13, MN), (2.66, 7.05, 5.2, 0.09, MG), (2.50, 5.6, 4.3, 0.12, MG), (-6.22, 8.9, 7.6, 0.14, MG), (-5.68, 9.0, 7.9, 0.10, MG), (6.95, 5.6, 4.2, 0.10, MG), (7.02, 3.9, 2.6, 0.12, MG),
                         (9.9, 8.3, 7.6, 0.35, MG), (11.55, 7.2, 5.6, 0.22, MG), (11.7, 9.3, 8.6, 0.30, MG), (13.30, 8.9, 4.9, 0.12, MG)):
        colatura(m, x, z1, z0, w, 0.006)
    gocce(MG, 7.7, 13.6, 9.62, 0.2, 1.1, 0.004, 22, 0.16)
    gocce(MG, -7.4, -4.7, 9.0, 0.3, 1.2, 0.004, 10, 0.14)


CORNICE_ALTA = [(0.0, 17.52), (0.030, 17.55), (0.045, 17.60), (0.045, 17.70), (0.10, 17.76), (0.155, 17.84), (0.165, 17.88), (0.165, 17.93), (0.215, 17.95), (0.235, 18.0), (0.235, 18.05), (0.29, 18.09), (0.32, 18.13), (0.32, 18.16)]
CORNICE_SOTTO = [(0.0, 16.60), (0.025, 16.62), (0.035, 16.72), (0.035, 16.80), (0.085, 16.84), (0.13, 16.90), (0.14, 16.93), (0.215, 16.94), (0.225, 16.98), (0.16, 17.02), (0.0, 17.10)]


def pianta_nave():
    """giro della navata: la facciata, poi i fianchi con le paraste che risaltano di 36 cm."""
    des = [(W, -1.25), (W - 0.36, -1.25)]
    for a, b in PILE:
        des += [(W - 0.36, a), (W, a), (W, b), (W - 0.36, b)]
    des += [(W - 0.36, FONDO + 1.4), (W, FONDO + 1.4), (W, FONDO)]
    return [(-x, d) for x, d in des[::-1]] + [(-W, 0.0), (W, 0.0)] + des


def navata():
    pl = pianta_nave()
    # muri dei fianchi: fondo e paraste
    for s in LAT:
        prima = volto(s * (W - 0.36), 0, s * math.pi / 2)
        fin = []
        for a, b in zip([(0, -1.25)] + PILE, PILE + [(FONDO + 1.4, FONDO)]):
            c = (a[1] + b[0]) / 2
            fin.append(([(s * -c + 1.02, 11.2), (s * -c + 1.02, 13.30)] + [(s * -c + 1.02 * math.cos(t), 13.30 + 1.02 * math.sin(t)) for t in (math.pi * k / 10 for k in range(1, 10))] + [(s * -c - 1.02, 13.30), (s * -c - 1.02, 11.2)], -0.62))
        solido(CP, rett(*tra(s, 0.04, -FONDO), 6.0, 17.75), fin, -0.95, 0.0)
        for a, b in PILE + [(-0.04, -1.25), (FONDO + 1.4, FONDO)]:
            box(CP, *tra(s, -a, -b), 6.0, 17.75, -0.5, 0.36)
        for (f, _), k in zip(fin, range(9)):               # finestra stretta in fondo allo strombo
            c = (f[0][0] + f[-1][0]) / 2
            anello(ML, [(c + (x - c) * 0.52, 11.45 + (z - 11.2) * 0.86) for x, z in f], [(c + (x - c) * 1.0, z) for x, z in f], [(0, -0.60), (1, -0.05), (1, -0.62)])
            prisma(BU, [(c + (x - c) * 0.54, 11.40 + (z - 11.2) * 0.87) for x, z in f], -0.61, -0.58)
        for k, (a, b) in enumerate(PILE):                  # doccione tondo e pluviale scuro accanto a ogni seconda parasta
            if k % 2 == 0:
                x = s * -(b - 0.42)
                tube(CR, (x, 16.12, -0.1), (x, 16.02, 0.62), 0.20, 0.22, 10)
                box(PL, x - 0.06, x + 0.06, 10.2, 15.95, 0.30, 0.42)
        for x, z1, z0, w in ((3.0, 16.5, 14.6, 0.35), (4.4, 16.5, 13.6, 0.5), (5.2, 16.4, 14.4, 0.3), (8.8, 16.5, 14.8, 0.5), (10.4, 16.4, 14.0, 0.4)):
            colatura(MN, s * x, z1, z0, w, 0.006)
        kit.frame[:] = prima
    box(CP, -W, W, 6.0, 17.75, FONDO, FONDO + 0.9)
    corsa(MT, pl, [(0.0, 17.0), (0.0, 17.62)], -0.3)
    corsa(CO, pl, CORNICE_SOTTO, -0.3)
    corsa(SP, pl, [(0.212, 16.955), (0.232, 16.985), (0.16, 17.035), (0.0, 17.12)], -0.3)
    corsa(CO, pl, CORNICE_ALTA, -0.62)
    corsa(SP, pl, [(0.228, 18.035), (0.300, 18.09), (0.330, 18.125), (0.330, 18.175), (0.0, 18.20)], -0.62)
    box(TG, -W + 0.49, W - 0.49, 17.4, 17.98, FONDO + 0.4, -0.3)
    # corpo liscio sotto la navata, dietro la porta
    box(BU, OP - VANO - 0.05, OP + VANO + 0.05, -0.5, ZV + 0.1, -1.05, -0.92)


# ---- corpo destro: testata bassa, fianco, finestre ------------------------------------------------------------------------------------
def cimase(pl):
    corsa(MT, pl, [(0.0, 9.95), (0.0, 10.70)], -0.5)
    corsa(CO, pl, [(0.0, 9.60), (0.02, 9.62), (0.035, 9.70), (0.075, 9.76), (0.13, 9.84), (0.15, 9.90), (0.19, 9.93), (0.19, 9.99), (0.0, 10.04)], -0.5)
    corsa(SP, pl, [(0.186, 9.975), (0.202, 9.99), (0.196, 10.02), (0.0, 10.075)], -0.5)
    corsa(CO, pl, [(0.0, 10.52), (0.025, 10.54), (0.04, 10.62), (0.09, 10.70), (0.165, 10.80), (0.18, 10.86), (0.27, 10.88), (0.27, 11.0), (0.31, 11.04), (0.38, 11.14), (0.40, 11.18), (0.40, 11.24)], -0.5)
    corsa(SP, pl, [(0.265, 10.985), (0.32, 11.03), (0.392, 11.13), (0.412, 11.18), (0.412, 11.255), (0.0, 11.32)], -0.5)


def finestra(D, c):
    """finestra del fianco: mostra a gradini, fregio con rosetta fra due mensole, cornicetta coi dentelli, davanzale svasato."""
    w, z0, z1 = 0.62, 6.30, 8.20
    box(MN, c - w, c + w, z0, z1, -0.62, -0.56)
    aperto(MN, rett(c - w + 0.012, c + w - 0.012, z0 + 0.012, z1 - 0.012), rett(c - w, c + w, z0, z1), [(0, -0.57), (0, -0.02), (1, 0.0)])
    if c < 5:
        box(BU, c - w, c + w, z0, z1, -0.60, -0.52)
        for x0, x1, a, b in ((-w, -w + 0.09, z0, z1), (w - 0.09, w, z0, z1), (-0.04, 0.04, z0, z1), (-w, w, z1 - 0.09, z1), (-w, w, z0, z0 + 0.09), (-w, w, 7.55, 7.62), (-w, w, 6.90, 6.96)):
            box(PI, c + x0, c + x1, a, b, -0.56, -0.47)
    q = lambda e: rett(c - w - e, c + w + e, z0 - 0.02, z1 + e)
    anello(LE, rett(c - w, c + w, z0, z1), rett(c - w - 0.36, c + w + 0.36, z0 - 0.02, z1 + 0.36), [(0, -0.45), (0, 0.02), (0.22, 0.03), (0.25, 0.07), (0.52, 0.08), (0.56, 0.12), (0.86, 0.13), (0.90, 0.165), (1, 0.165), (1, -0.05)])
    pl = [(c - 0.98, -0.1), (c - 0.98, 0.06), (c + 0.98, 0.06), (c + 0.98, -0.1)]
    box(LE, c - 0.98, c + 0.98, 8.55, 9.25, -0.1, 0.06)
    corsa(CO, pl, [(0.0, 8.56), (0.02, 8.58), (0.02, 8.64), (0.035, 8.66), (0.035, 8.70), (0.0, 8.72)], -0.05)
    for s in LAT:                                          # mensoline a voluta ai capi, rosetta e riccioli in mezzo
        x = c + s * 0.84
        kit.wedge(CO, x - 0.10, x + 0.10, [(0.0, 8.70), (0.09, 8.72), (0.11, 8.86), (0.18, 9.02), (0.20, 9.18), (0.0, 9.18)])
        balla(SF, x, 8.80, 0.115, 0.050, 6)
        nervo(SF, curvo([(c + s * 0.16, 8.93), (c + s * 0.36, 9.02), (c + s * 0.58, 8.92), (c + s * 0.68, 8.98)], 3), 0.045, 0.03, 0.10)
        ricciolo(SF, c + s * 0.44, 8.88, 0.075, 0.03, 0.105, s, 1.3, 0.34)
    posa(SF, D["rosa"], c, 8.92, 0.05, 0.30)
    corsa(CO, pl, [(0.0, 9.16), (0.03, 9.18), (0.045, 9.22), (0.045, 9.34), (0.09, 9.37), (0.26, 9.375), (0.26, 9.46), (0.30, 9.48), (0.37, 9.57), (0.37, 9.60)], -0.1)
    fila(pl, 0.045, 0.095, dente(CF, 9.235, 9.325, 0.060, 0.55), 0.10)
    corsa(SP, pl, [(0.295, 9.475), (0.378, 9.57), (0.385, 9.62), (0.0, 9.72)], -0.1)
    pl = [(c - 0.88, -0.1), (c - 0.88, 0.04), (c + 0.88, 0.04), (c + 0.88, -0.1)]
    corsa(CO, pl, [(0.0, 5.92), (0.02, 5.95), (0.05, 6.0), (0.14, 6.08), (0.18, 6.11), (0.18, 6.15), (0.23, 6.17), (0.24, 6.22), (0.24, 6.26)], -0.1)
    corsa(SP, pl, [(0.225, 6.18), (0.25, 6.22), (0.25, 6.275), (0.0, 6.31)], -0.1)


FINESTRE = (3.6, 9.4, 15.2, 21.0, 26.9, 32.3)


def basamento(pl, dietro=-0.4):
    corsa(ZO, pl, [(0.16, -1.6), (0.16, 0.42), (0.13, 0.47), (0.10, 0.50), (0.07, 0.62), (0.05, 0.66), (0.05, 0.72), (0.03, 0.75), (0.03, 1.18), (0.05, 1.20), (0.10, 1.29), (0.12, 1.32), (0.12, 1.38), (0.05, 1.42), (0.0, 1.50)], dietro)


def destra(D):
    pl = [(W - 0.2, 0.0), (XS, 0.0), (XS, -2.35), (XS - 0.5, -2.35)]
    lastra(ML, [(XS - 0.9, -0.05), (XS, -0.05), (XS, -2.3), (XS - 0.9, -2.3)], -1.6, 10.6)
    box(ML, W - 0.2, XS, 10.4, 10.98, -2.3, -0.02)
    cimase(pl)
    box(TG, W - 0.3, XS - 0.05, 10.9, 11.26, -2.3, -0.3)
    prima = volto(XS, 0, math.pi / 2)                      # sul fianco x cresce andando verso il fondo
    fori = [(rett(c - 0.62, c + 0.62, 6.30, 8.20), -0.62) for c in FINESTRE] + [(rett(19.62, 21.48, 1.18, 3.62), -0.55)]
    solido(ML, rett(2.25, 34.86, -2.4, 10.0), fori, -0.9, -0.03)
    kit.frame[:] = prima
    basamento([(8.6, 0.0), (XS, 0.0), (XS, -2.35)])
    prima = volto(XS - 0.03, 0, math.pi / 2)
    for a, b in ((2.35, 19.0), (22.1, 34.86)):
        basamento([(a, 0.0), (b, 0.0)])
    pl = [(2.35, 0.0), (34.86, 0.0)]
    corsa(CO, pl, [(0.0, 9.80), (0.03, 9.82), (0.045, 9.90), (0.10, 9.97), (0.125, 10.0), (0.125, 10.05)], -0.4)
    corsa(SP, pl, [(0.12, 10.04), (0.14, 10.06), (0.13, 10.10), (0.0, 10.14)], -0.4)
    for c in FINESTRE:
        finestra(D, c)
    for x in (5.72, 17.05):                                # pluviali scuri col bauletto di pietra in cima
        box(PL, x - 0.075, x + 0.075, 0.9, 9.0, 0.0, 0.15)
        box(CR, x - 0.20, x + 0.20, 8.98, 9.36, -0.02, 0.24)
        box(PL, x - 0.09, x + 0.09, 0.25, 1.0, 0.10, 0.28)
        for z in (2.6, 4.7, 6.8):
            box(PL, x - 0.10, x + 0.10, z, z + 0.05, 0.0, 0.17)
    gocce(MN, 2.5, 34.7, 9.83, 0.12, 0.75, 0.005, 110, 0.08)     # le gocce nere sotto la gronda
    for x, z1, z0, w in ((2.45, 9.6, 1.6, 0.20), (4.75, 9.0, 4.2, 0.15), (6.1, 6.0, 1.6, 0.16), (11.2, 5.8, 3.2, 0.30), (12.6, 5.2, 2.2, 0.4), (16.7, 9.0, 5.0, 0.16)):
        colatura(MG, x, z1, z0, w, 0.007)
    # porticina: mostra, fregio con la rosetta, frontoncino di cornici, gradini, lampione
    c = 20.55
    box(PI, c - 0.95, c + 0.95, 1.18, 3.66, -0.56, -0.48)
    box(PI, c - 0.02, c + 0.02, 1.2, 3.6, -0.50, -0.45)
    anello(LE, rett(c - 0.93, c + 0.93, 1.18, 3.62), rett(c - 1.35, c + 1.35, 1.16, 4.02), [(0, -0.45), (0, 0.02), (0.25, 0.025), (0.3, 0.06), (0.75, 0.065), (0.8, 0.10), (1, 0.10), (1, -0.05)])
    box(LE, c - 1.62, c + 1.62, 4.0, 5.05, -0.1, 0.07)
    for s in LAT:
        kit.wedge(CO, *tra(1, c + s * 1.38, c + s * 1.60), [(0.0, 3.1), (0.08, 3.14), (0.10, 3.5), (0.22, 3.95), (0.24, 4.2), (0.0, 4.2)])
        chiocciola(SF, c + s * 0.62, 4.52, 0.16, 0.04, 0.13, s, 1.5, 0.30)
    posa(SF, D["rosa"], c, 4.52, 0.06, 0.50)
    pl = [(c - 1.66, -0.1), (c - 1.66, 0.08), (c + 1.66, 0.08), (c + 1.66, -0.1)]
    corsa(CO, pl, [(0.0, 4.98), (0.04, 5.0), (0.06, 5.08), (0.14, 5.14), (0.26, 5.15), (0.26, 5.25), (0.32, 5.34), (0.32, 5.38)], -0.1)
    corsa(SP, pl, [(0.25, 5.245), (0.33, 5.34), (0.33, 5.40), (0.0, 5.50)], -0.1)
    for k in range(5):
        z = 1.16 - 0.24 * k
        box(CR, c - 1.35 - 0.22 * k, c + 1.35 + 0.22 * k, -2.4, z, -0.4, 0.45 + 0.30 * k)
    tube(FE, (18.35, 3.4, 0.0), (18.35, 3.75, 0.85), 0.03, 0.03, 6)
    lathe(FE, 18.35, 0.92, 3.60, [(0.0, 0.17), (0.08, 0.16), (0.16, 0.06), (0.22, 0.03)], seg=10)
    kit.ball(LA, 18.35, 3.60, 0.92, 0.10, 8)
    kit.frame[:] = prima
    # terrazza sopra le cappelle e testata di dietro
    box(TG, W - 0.4, XS - 0.35, 9.5, 9.94, -34.6, -2.2)
    prima = volto((W + XS) / 2, -34.86, math.pi)
    box(ML, -(XS - W) / 2 - 0.4, (XS - W) / 2 - 0.02, -2.6, 10.06, -0.6, 0.0)
    kit.frame[:] = prima


def mensola(D, x0, x1, z0, z1, d=0.0, giu=True):
    """mensola delle volte antiche: tavola con l'acanto, ovoli, il fiore in mezzo e due riccioli fogliati ai capi."""
    c, h = (x0 + x1) / 2, z1 - z0
    pl = [(x0 + 0.13, d - 0.05), (x0 + 0.13, d + 0.10), (x1 - 0.13, d + 0.10), (x1 - 0.13, d - 0.05)]
    corsa(CO, pl, [(-0.05, z0), (-0.03, z0 + 0.03), (-0.03, z0 + 0.055), (0.0, z0 + 0.065), (0.0, z0 + 0.145), (0.02, z0 + 0.155), (0.02, z1 - 0.13), (0.10, z1 - 0.05), (0.13, z1 - 0.045), (0.13, z1 - 0.01)], -0.1)
    corsa(SP, pl, [(0.128, z1 - 0.025), (0.140, z1 - 0.01), (0.134, z1 + 0.012), (0.0, z1 + 0.03)], -0.1)
    lgr.ovoli(pl, 0.0, z0 + 0.065, z0 + 0.150, 0.115, 0.045)
    fila(pl, 0.02, 0.115, fogliolina(SF, z1 - 0.135, z1 - 0.048, 0.0, 0.10, 0.92, 0.014), 0.10)
    for s in LAT:
        for k in range(3):                                 # le tre tacche
            box(SO, c + s * (0.27 + 0.045 * k) - 0.012, c + s * (0.27 + 0.045 * k) + 0.012, z0 + 0.175, z0 + 0.225, d + 0.05, d + 0.1225)
        x = (x0 if s < 0 else x1) - s * 0.10
        chiocciola(SF, x, z1 - 0.13, 0.070, d + 0.02, d + 0.215, s, 1.4, 0.34)
        nastro(SF, curvo([(x - s * 0.03, z1 - 0.06), (x + s * 0.05, z1 - 0.16), (x - s * 0.02, z0 + 0.08), (x - s * 0.05, z0 - 0.01)], 3), 0.13, d - 0.02, d + 0.165)
        for k in range(3):
            scaglia(SF, x + s * 0.03, z0 + 0.20 - 0.075 * k, s * 0.7, -0.8, 0.075, 0.115, d + 0.13, 0.070)
    for k in range(9):                                     # il fiore grande
        a = 2 * math.pi * k / 9 + 0.2
        scaglia(SF, c + 0.105 * math.cos(a), z0 + 0.17 + 0.105 * math.sin(a), math.cos(a), math.sin(a), 0.085, 0.165, d + 0.115, 0.055)
    balla(SC, c, z0 + 0.15, d + 0.165, 0.055, 8)
    lontana(CO, rett(x0, x1, z0, z1 - 0.05), d - 0.02, d + 0.14)
    if giu:                                                # lo specchio liscio sotto
        a, b = x0 + 0.22, x1 - 0.27
        box(LE, a, b, z0 - 0.40, z0 + 0.01, d - 0.05, d + 0.030)
        corsa(CO, [(a - 0.02, d), (a - 0.02, d + 0.03), (b + 0.02, d + 0.03), (b + 0.02, d)], [(0.0, z0 - 0.43), (0.022, z0 - 0.415), (0.022, z0 - 0.38), (0.0, z0 - 0.365)], -0.03)


# ---- portale ------------------------------------------------------------------------------------------------------------------------
CX, LX = 1.76, 2.13                                        # mezze distanze dall'asse di colonna e lesena di fuori
PM = [(1.40, 0.24), (1.40, 0.50), (2.00, 0.50), (2.00, 0.36), (2.33, 0.36), (2.33, -0.1)]


def nervo(mat, punti, largo, d0, d1):
    """stelo a schiena d'asino appoggiato al muro, senza il dietro: largo = uno o uno per punto."""
    n = len(punti)
    w = largo if isinstance(largo, (list, tuple)) else [largo] * n
    v = []
    for i, (x, z) in enumerate(punti):
        (xa, za), (xb, zb) = punti[max(0, i - 1)], punti[min(n - 1, i + 1)]
        q = math.hypot(xb - xa, zb - za) or 1e-9
        a, b = -(zb - za) / q * w[min(i, len(w) - 1)] / 2, (xb - xa) / q * w[min(i, len(w) - 1)] / 2
        v += [kit.P(x + a, z + b, d0), kit.P(x, z, d1), kit.P(x - a, z - b, d0)]
    kit.add(mat, v, [[3 * i + k + 1, 3 * i + k, 3 * i + k + 3, 3 * i + k + 4] for i in range(n - 1) for k in (0, 1)])


def ricciolo(mat, x, z, r, d0, d1, s=1, giri=1.3, spesso=0.3):
    """come scultura.chiocciola ma a schiena d'asino: un quinto dei triangoli."""
    n = max(6, round(giri * 9))
    nervo(mat, [(x + s * r * (1 - 0.86 * i / n) * math.cos(2 * math.pi * giri * i / n), z - r * (1 - 0.86 * i / n) * math.sin(2 * math.pi * giri * i / n)) for i in range(n + 1)], [spesso * r * (1.25 - 0.7 * i / n) for i in range(n + 1)], d0, d1)


def bacca(mat, x, z, d, r, n=5):
    """mezza pallina."""
    v = [kit.P(x + r * q * math.cos(2 * math.pi * k / n), z + r * q * math.sin(2 * math.pi * k / n), d + e * r) for q, e in ((1.0, 0.0), (0.72, 0.68)) for k in range(n)] + [kit.P(x, z, d + r)]
    kit.add(mat, v, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [[n + k, n + (k + 1) % n, 2 * n] for k in range(n)])


def due(m, asse_):
    """pianta intera dalla metà destra, attorno a un asse."""
    return [(asse_ - x, d) for x, d in m[::-1]] + [(asse_ + x, d) for x, d in m]


def girale(x, z, r, s, d, D, k=0):
    """tralcio che si arrotola attorno a un fiore, con le foglie in fuori."""
    ricciolo(SF, x, z, r, d - 0.015, d + 0.032, s, 1.35, 0.27)
    if k % 3 == 0:
        posa(SF, D["rosetta"], x, z, d, r * 1.15)
    elif k % 3 == 1:
        posa(SF, D["acantino"], x, z - r * 0.62, d + 0.004, r * 1.05, 1, giro=0.3 * s)
    else:
        for e in range(3):
            bacca(SF, x + r * 0.26 * math.cos(2.1 * e), z + r * 0.26 * math.sin(2.1 * e), d, r * 0.26)
    for a in (0.7, 2.2, 3.9, 5.2):
        scaglia(SF, x + s * 1.06 * r * math.cos(a), z - 1.06 * r * math.sin(a), s * (math.cos(a) - 0.7 * math.sin(a)), -math.sin(a) - 0.7 * math.cos(a), r * 0.42, r * 0.72, d, 0.026)


def tralcio(D, x, z0, z1, r, d, s=1):
    """girali che si alternano salendo lungo una lesena, legati da uno stelo che ondeggia."""
    n = round((z1 - z0) / (2.35 * r))
    p = (z1 - z0) / n
    for k in range(n):
        girale(x + (0.10 if k % 2 else -0.10) * r * s, z0 + p * (k + 0.5), r, s if k % 2 else -s, d, D, k)
    nervo(SF, curvo([(x + (0.95 if k % 2 else -0.95) * r * s, z0 + p * k) for k in range(n + 1)], 4), 0.020, d - 0.015, d + 0.026)


def orlo(x, z0, z1, d, passo=0.07, w=0.034):
    """fogliette in fila lungo un bordo verticale."""
    lungo(SF, [(x, z0), (x, z1)], passo, w, passo * 0.92, d, 0.022)


def capitello(D, x, d, r, z0, z1, fig=False):
    """capitello corinzio di colonna: due giri di foglie, volute agli spigoli, abaco incavato; fig = coi puttini in mezzo."""
    H = z1 - z0
    lathe(CO, x, d, 0.0, [(z0 - 0.045, r * 1.02), (z0 - 0.035, r * 1.16), (z0 - 0.010, r * 1.16), (z0, r * 1.02), (z0 + 0.6 * H, r * 1.08), (z1 - 0.13 * H, r * 1.30)], seg=14)
    scultura.abaco(CO, x, d, z1 - 0.13 * H, z1, r * 1.50, 0.17)
    for z, alto, n, fase in ((0.02, 0.46, 7, 0.0), (0.26, 0.42, 7, 0.45)):
        for i in range(n):
            az = 2 * math.pi * i / n + fase
            if math.cos(az) < -0.40:
                continue
            prima = volto(x, d, az)
            posa(SF, D["acantino"], 0.0, z0 + z * H, r * 1.0, 0.40 * H, 1, kz=alto * H)
            kit.frame[:] = prima
    for az in (-math.pi / 4, math.pi / 4):
        prima = volto(x, d, az)
        for q in LAT:
            ricciolo(SF, q * 0.10 * H, z1 - 0.27 * H, 0.125 * H, r * 1.05, r * 1.75, q, 1.2, 0.34)
        kit.frame[:] = prima
    if fig:
        for q in LAT:                                      # due puttini abbracciati sotto la testina
            balla(SC, x + q * 0.055, z1 - 0.12 * H, d + r * 1.42, 0.034, 6)
            tube(SC, (x + q * 0.060, z1 - 0.20 * H, d + r * 1.36), (x + q * 0.050, z1 - 0.52 * H, d + r * 1.20), 0.030, 0.026, 6)
            tube(SC, (x + q * 0.060, z1 - 0.28 * H, d + r * 1.45), (x - q * 0.020, z1 - 0.36 * H, d + r * 1.52), 0.014, 0.012, 5)
    posa(SF, D["rosetta"], x, z1 - 0.05 * H, d + r * 1.38, 0.24 * H)


def capitello_piano(D, x0, x1, d, z0, z1, s):
    """capitello della lesena di fuori: tre foglie, una voluta verso l'esterno, l'abaco."""
    H, w = z1 - z0, x1 - x0
    box(CO, x0, x1, z0, z1 - 0.12 * H, d - 0.3, d + 0.01)
    corsa(CO, [(x0, d - 0.2), (x0, d), (x1, d), (x1, d - 0.2)], [(0.0, z0 - 0.045), (0.03, z0 - 0.035), (0.03, z0 - 0.010), (0.0, z0)], -0.1)
    corsa(CO, [(x0, d - 0.2), (x0, d), (x1, d), (x1, d - 0.2)], [(0.05, z1 - 0.13 * H), (0.07, z1 - 0.06 * H), (0.08, z1)], -0.1)
    for k in range(3):
        posa(SF, D["acantino"], x0 + w * (k + 0.5) / 3, z0 + 0.02 * H, d + 0.005, w * 0.40, 1, kz=0.46 * H)
    for k in range(2):
        posa(SF, D["acantino"], x0 + w * (k + 1) / 3, z0 + 0.28 * H, d + 0.02, w * 0.36, 1, kz=0.42 * H)
    for q in LAT:
        ricciolo(SF, (x1 if q > 0 else x0) + q * 0.005, z1 - 0.27 * H, 0.14 * H, d, d + 0.10, q, 1.3, 0.34)
    posa(SF, D["rosetta"], (x0 + x1) / 2, z1 - 0.10 * H, d + 0.06, 0.24 * H)


def fusto(D, x, d, r, z0, z1, passo, anello_=None, figure_=False):
    """fusto coperto di candelabre a bassorilievo: coppie di riccioli, palmette e legature; anello di foglie a un terzo."""
    lathe(FO, x, d, 0.0, [(z0, r), (z0 + (z1 - z0) * 0.35, r * 1.01), (z1, r * 0.93)], seg=18)
    tratti = [(z0 + 0.02, z1 - 0.03)] if anello_ is None else [(z0 + 0.02, anello_ - 0.13), (anello_ + 0.13, z1 - 0.03)]
    for a, b in tratti:
        n = max(1, round((b - a) / passo))
        p = (b - a) / n
        for k in range(n):
            z = a + p * k
            for az, lati in ((0.0, LAT), (-1.15, (1,)), (1.15, (-1,))):
                prima = volto(x, d, az)
                e = r - 0.012
                if az == 0.0:
                    posa(SF, D["acantino"], 0.0, z + 0.33 * p, e, 0.36 * p, 1, kz=0.40 * p)
                    posa(SF, D["rosetta"], 0.0, z + 0.86 * p, e, 0.20 * p)
                    box(SF, -0.13 * p, 0.13 * p, z + 0.03 * p, z + 0.09 * p, e, e + 0.026)
                for q in lati:
                    if figure_ and z < (anello_ or 0) and k % 2 == 0 and az == 0.0:
                        posa(SC, D["angioletto"], q * 0.070, z + 0.02, e - 0.018, 0.62 * p / 0.46, q)
                        continue
                    m = q * 0.22 * p if az == 0.0 else 0.0
                    ricciolo(SF, m, z + 0.24 * p, 0.185 * p, e - 0.018, e + 0.020, q, 1.25, 0.30)
                    ricciolo(SF, m, z + 0.70 * p, 0.165 * p, e - 0.018, e + 0.018, -q, 1.2, 0.31)
                    bacca(SF, m, z + 0.24 * p, e - 0.004, 0.045 * p)
                    bacca(SF, m, z + 0.70 * p, e - 0.004, 0.040 * p)
                    for a_, z_ in ((0.9, 0.48), (-0.5, 0.94), (2.4, 0.06)):
                        scaglia(SF, m + q * 0.03 * p, z + z_ * p, q * math.cos(a_), math.sin(a_), 0.10 * p, 0.20 * p, e - 0.012, 0.024)
                kit.frame[:] = prima


def anello_foglie(D, x, d, r, z):
    lathe(CO, x, d, 0.0, [(z - 0.14, r), (z - 0.12, r * 1.10), (z - 0.09, r * 1.06), (z + 0.03, r * 1.10), (z + 0.07, r * 1.28), (z + 0.115, r * 1.28), (z + 0.13, r * 1.0)], seg=16)
    for i in range(9):
        az = 2 * math.pi * i / 9
        if math.cos(az) > -0.4:
            prima = volto(x, d, az)
            posa(SF, D["acantino"], 0.0, z + 0.06, r * 1.06, 0.13, 1, kz=0.19, giro=math.pi)
            kit.frame[:] = prima


def rosette(D, x0, z0, x1, z1, d, passo, k):
    """striscia di rosette quadre fra due listelli."""
    L = math.dist((x0, z0), (x1, z1))
    n = round(L / passo)
    for i in range(n):
        t = (i + 0.5) / n
        x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        posa(SF, D["rosetta"], x, z, d, k)
        if i:
            t = i / n
            bacca(SF, x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, d - 0.002, 0.018, 4)


def porta():
    d = -0.20
    a, b = OP - VANO, OP + VANO
    box(BU, a - 0.05, b + 0.05, -0.1, ZV + 0.05, d - 0.4, d - 0.10)
    box(PO, a - 0.02, b + 0.02, 0.02, ZV + 0.02, d - 0.12, d)
    w = (b - a) / 4
    for i in range(4):
        x0, x1 = a + w * i + 0.05, a + w * (i + 1) - 0.05
        m = (x0 + x1) / 2
        righe = [(1.24 + 0.417 * j, 1.24 + 0.417 * (j + 1) - 0.055) for j in range(6)]
        for z0, z1 in righe:
            for u, v in ((x0, m - 0.018), (m + 0.018, x1)):
                anello(PO, rett(u + 0.050, v - 0.050, z0 + 0.050, z1 - 0.050), rett(u, v, z0, z1), [(0, d - 0.02), (0, d + 0.035), (0.35, d + 0.035), (1, d + 0.006), (1, d - 0.02)])
                box(PO, u + 0.05, v - 0.05, z0 + 0.05, z1 - 0.05, d - 0.02, d + 0.034)
        for z0, z1 in ((0.50, 1.14),):
            for u, v in ((x0, m - 0.018), (m + 0.018, x1)):
                anello(PO, rett(u + 0.045, v - 0.045, z0 + 0.045, z1 - 0.045), rett(u, v, z0, z1), [(0, d - 0.02), (0, d + 0.030), (0.35, d + 0.030), (1, d + 0.006), (1, d - 0.02)])
        # sopraluce chiuso: tre riquadri alti di legno scuro (nelle foto è coperto da un pannello di Natale)
        anello(PO, rett(x0 + 0.07, x1 - 0.07, 3.98, 5.06), rett(x0, x1, 3.91, 5.13), [(0, d - 0.02), (0, d + 0.012), (0.5, d + 0.040), (1, d + 0.040), (1, d - 0.02)])
        if i:
            box(PO, a + w * i - 0.028, a + w * i + 0.028, 0.05, 3.78, d - 0.02, d + (0.045 if i == 2 else 0.028))
        box(PO, x0 - 0.03, x1 + 0.03, 0.06, 0.44, d - 0.02, d + 0.024)
    box(PO, a, b, 3.76, 3.86, d - 0.02, d + 0.055)
    box(FE, OP + 0.05, OP + 0.09, 1.16, 1.24, d, d + 0.075)
    # altoparlante sopra la porta
    lathe_ = volto(OP + 0.02, 0.0, 0.0)
    for k, (r, e) in enumerate(((0.045, 0.02), (0.06, 0.10), (0.135, 0.19))):
        anello(LA, giro(0.0, 5.10, r * 0.72, r * 0.72, 14), giro(0.0, 5.10, r, r, 14), [(0, d + e), (0, d + e + 0.09), (1, d + e + 0.09), (1, d + e)])
    kit.frame[:] = lathe_
    kit.ball(FE, OP + 0.02, 5.10, d + 0.20, 0.04, 8)


def portale(D):
    X = lambda s, a: OP + s * a
    for s in LAT:
        t = lambda a, b: tra(1, X(s, a), X(s, b))
        box(LE, *t(VANO, 1.40), -0.1, 5.40, -0.90, 0.235)
        box(LE, *t(1.385, 2.31), 1.8, 5.62, -0.2, 0.225)
        for a, b in ((1.365, 1.395), (1.525, 1.555)):      # fascia di rosette fra due listelli
            box(LE, *t(a, b), 1.95, 5.56, 0.1, 0.262)
        rosette(D, X(s, 1.46), 1.98, X(s, 1.46), 5.50, 0.236, 0.115, 0.108)
        # lesena di fuori coi girali
        box(FO, *t(1.96, 2.31), 1.9, 5.20, -0.1, 0.325)
        for a, b in ((1.965, 1.985), (2.275, 2.31)):
            box(LE, *t(a, b), 1.96, 5.16, 0.2, 0.352)
        orlo(X(s, 2.015), 2.0, 5.12, 0.326)
        orlo(X(s, 2.250), 2.0, 5.12, 0.326)
        tralcio(D, X(s, 2.133), 2.02, 5.12, 0.083, 0.326, s)
        capitello_piano(D, *t(1.97, 2.30), 0.335, 5.20, 5.62, s)
        fusto(D, X(s, CX), 0.355, 0.190, 2.02, 5.16, 0.40, 3.16)
        anello_foglie(D, X(s, CX), 0.355, 0.190, 3.18)
        lathe(LE, X(s, CX), 0.355, 1.90, [(0.0, 0.235), (0.05, 0.235), (0.08, 0.205), (0.10, 0.205), (0.12, 0.19)], seg=16)
        capitello(D, X(s, CX), 0.355, 0.182, 5.20, 5.62)
        # piedistalli consunti: cimasa, dado con la maschera, base
        m0 = X(s, 1.87)
        pl = [(t(1.38, 2.36)[0], -0.1), (t(1.38, 2.36)[0], 0.46), (t(1.38, 2.36)[1], 0.46), (t(1.38, 2.36)[1], -0.1)]
        box(ZO, *t(1.38, 2.36), -0.1, 1.86, -0.1, 0.46)
        posa(ZO, D["sasso"], m0, 1.55, 0.0, 1.0, s)
        corsa(ZO, pl, [(0.13, -0.2), (0.13, 0.32), (0.10, 0.38), (0.11, 0.46), (0.07, 0.56), (0.03, 0.62), (0.0, 0.74)], -0.2)
        m = X(s, 1.74)
        for q in LAT:                                       # cespo d'acanto coi due riccioli in basso
            posa(ZO, D["acantino"], m + q * 0.170, 0.86, 0.452, 0.24, q, kz=0.34, giro=q * 0.95)
            posa(ZO, D["acantino"], m + q * 0.115, 1.03, 0.456, 0.22, q, kz=0.36, giro=q * 0.45)
            posa(ZO, D["acantino"], m + q * 0.200, 1.10, 0.452, 0.16, q, kz=0.24, giro=q * 0.9)
            ricciolo(ZO, m + q * 0.165, 0.800, 0.095, 0.44, 0.495, q)
        posa(ZO, D["acantino"], m, 1.12, 0.462, 0.22, 1, kz=0.36)
        posa(ZO, D["acantino"], m, 0.80, 0.462, 0.20, 1, kz=0.26, giro=math.pi)
        bacca(ZO, m, 0.98, 0.470, 0.060, 6)
        lontana(SC, rett(*t(2.02, 2.25), 2.0, 5.1), 0.31, 0.342, False)
    # mostra liscia del vano, col listello di perle
    a, b = OP - VANO, OP + VANO
    box(LE, a - 0.21, b + 0.21, ZV - 0.02, 5.42, -0.90, 0.235)
    for x0, x1, z0, z1 in ((a - 0.165, a - 0.125, 1.9, 5.345), (b + 0.125, b + 0.165, 1.9, 5.345), (a - 0.165, b + 0.165, 5.305, 5.345)):
        box(LE, x0, x1, z0, z1, 0.2, 0.258)
    for x0, z0, x1, z1 in ((a - 0.105, 1.95, a - 0.105, 5.285), (b + 0.105, 1.95, b + 0.105, 5.285), (a - 0.105, 5.285, b + 0.105, 5.285)):
        n = round(math.dist((x0, z0), (x1, z1)) / 0.075)
        for k in range(n):
            t = (k + 0.5) / n
            bacca(SF, x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, 0.233, 0.024, 4)
    # architrave: rosette fra le colonne, poi le file di intagli che girano sui risalti
    c0, c1 = OP - 1.42, OP + 1.42
    box(LE, c0, c1, 5.40, 5.62, -0.3, 0.232)
    for z in (5.395, 5.545):
        corsa(CO, [(c0, 0.232), (c1, 0.232)], [(0.0, z - 0.012), (0.022, z - 0.008), (0.022, z + 0.010), (0.0, z + 0.014)], -0.03)
    rosette(D, c0 + 0.02, 5.47, c1 - 0.02, 5.47, 0.234, 0.128, 0.112)
    pl = due(PM, OP)
    box(LE, OP - 2.32, OP + 2.32, 5.58, 7.0, -0.3, 0.232)
    corsa(CO, pl, [(0.0, 5.585), (0.012, 5.60), (0.012, 5.705), (0.03, 5.712), (0.03, 5.722), (0.02, 5.73), (0.045, 5.79), (0.045, 5.80), (0.02, 5.805), (0.055, 5.885), (0.060, 5.895), (0.075, 5.90), (0.075, 5.932), (0.0, 5.94)], -0.3)
    fila(pl, 0.010, 0.050, lambda x, p: box(SO, x - 0.010, x + 0.010, 5.625, 5.690, -0.01, 0.0045), 0.10)
    fila(pl, 0.022, 0.062, fogliolina(SF, 5.735, 5.792, 0.0, 0.030, 0.9, 0.012), 0.08)
    lgr.ovoli(pl, 0.028, 5.808, 5.890, 0.086, 0.038)
    corsa(FO, pl, [(0.0, 5.93), (0.0, 6.43)], -0.3)
    corsa(CO, pl, [(0.0, 6.40), (0.012, 6.41), (0.035, 6.465), (0.035, 6.472), (0.030, 6.476), (0.030, 6.555), (0.075, 6.560), (0.080, 6.575), (0.070, 6.58), (0.11, 6.655), (0.12, 6.665), (0.12, 6.70), (0.235, 6.715), (0.235, 6.865), (0.25, 6.875)], -0.3)
    fila(pl, 0.012, 0.062, fogliolina(SF, 6.408, 6.466, 0.0, 0.028, 0.9, 0.012), 0.08)
    corsa(SO, pl, [(0.033, 6.478), (0.033, 6.552)], -0.02)
    fila(pl, 0.030, 0.068, dente(CF, 6.482, 6.548, 0.046, 0.56), 0.08)
    fila(pl, 0.072, 0.090, fogliolina(SF, 6.585, 6.665, 0.0, 0.050, 0.9, 0.018), 0.08)
    corsa(CO, pl, [(0.245, 6.87), (0.262, 6.885), (0.275, 6.925), (0.30, 6.93)], -0.3)
    fila(pl, 0.250, 0.085, lambda x, p: bacca(CF, x, 6.903, -0.004, 0.029), 0.08)
    corsa(SN, pl, [(0.262, 6.925), (0.272, 6.94), (0.310, 6.985), (0.315, 7.015), (0.0, 7.07)], -0.3)
    fila(pl, 0.272, 0.080, fogliolina(SN, 6.930, 7.012, 0.0, 0.050, 0.92, 0.018), 0.08)
    lontana(CO, rett(OP - 2.35, OP + 2.35, 6.48, 6.55), 0.2, 0.30)
    # fregio: quattro coppie di cavalli alati attorno ai vasi
    for c in (-1.065, -0.355, 0.355, 1.065):
        c += OP
        d = 0.236
        v = [(0.0, 0.032), (0.03, 0.048), (0.10, 0.070), (0.165, 0.082), (0.17, 0.094), (0.19, 0.094), (0.20, 0.080)]
        lathe(SC, c, d + 0.008, 6.205, v, seg=12, squash=0.62)
        for k in range(5):
            a_ = math.pi * (k + 0.5) / 5
            tube(SF, (c + 0.045 * math.cos(a_), 6.225, d + 0.008 + 0.030 * math.sin(a_)), (c + 0.078 * math.cos(a_), 6.365, d + 0.008 + 0.052 * math.sin(a_)), 0.008, 0.013, 4)
        for e, z in ((-0.055, 6.415), (0.0, 6.425), (0.055, 6.415), (-0.028, 6.435), (0.028, 6.435)):
            balla(SF, c + e, z - 0.012, d + 0.040, 0.027, 6)
        nervo(SF, curvo([(c + 0.045, 6.045), (c + 0.040, 6.130), (c + 0.005, 6.185), (c - 0.028, 6.160), (c - 0.018, 6.090), (c - 0.060, 6.030)], 3), 0.034, d - 0.01, d + 0.045)
        for q in LAT:
            posa(SC, D["bestia"], c, 5.935, d - 0.005, 1.0, q)
            nervo(SF, curvo([(c + q * 0.02, 6.025), (c + q * 0.09, 5.985), (c + q * 0.155, 6.015), (c + q * 0.175, 6.075)], 3), [0.030, 0.034, 0.038, 0.042, 0.042, 0.038, 0.034, 0.030, 0.026, 0.022], d - 0.01, d + 0.040)
            balla(SF, c + q * 0.128, 6.060, d + 0.022, 0.026, 6)
            scaglia(SF, c + q * 0.065, 6.035, q * 0.8, 0.5, 0.050, 0.085, d, 0.036)
        lontana(SC, [(c - 0.33, 5.96), (c + 0.33, 5.96), (c + 0.30, 6.15), (c + 0.33, 6.35), (c + 0.14, 6.42), (c - 0.14, 6.42), (c - 0.33, 6.35), (c - 0.30, 6.15)], d - 0.02, d + 0.035, False)
    # sui risalti: due putti con le cornucopie ai lati del giglio
    for s in LAT:
        c, d = X(s, 1.70), 0.502
        for q in LAT:
            posa(SC, D["putto_corno"], c, 5.945, d - 0.012, 1.0, -q)
            ricciolo(SF, c + q * 0.100, 6.125, 0.048, d - 0.01, d + 0.048, q, 1.2, 0.36)
            nervo(SF, curvo([(c + q * 0.055, 6.09), (c + q * 0.03, 6.13), (c + q * 0.02, 6.20), (c + q * 0.05, 6.27)], 3), 0.024, d - 0.01, d + 0.045)
            for k in range(2):
                scaglia(SF, c + q * (0.05 + 0.055 * k), 6.045 + 0.008 * k, q, -0.25, 0.050, 0.085, d, 0.034)
        box(SF, c - 0.055, c + 0.055, 6.140, 6.180, d - 0.01, d + 0.062)
        posa(SF, D["acantino"], c, 6.255, d, 0.120, 1, kz=0.150)
        balla(SF, c, 6.055, d + 0.030, 0.026, 6)
        posa(SC, D["putto_seduto"], X(s, 2.16), 5.940, 0.350, 1.0, -s)
        ricciolo(SF, X(s, 2.10), 6.010, 0.050, 0.35, 0.405, s, 1.2, 0.36)
        lontana(SC, rett(c - 0.26, c + 0.26, 5.98, 6.38), d - 0.02, d + 0.035, False)
    timpano(D)


def timpano(D):
    """frontone spezzato: due spioventi con gli stessi intagli della cornice; in mezzo restano le pietre della vecchia nicchia."""
    for s in LAT:
        X = lambda a: OP + s * a
        muro = [(X(0.86), 7.02), (X(0.86), 8.10), (X(2.10), 7.06), (X(2.10), 7.02)]
        prisma(ML, muro, -0.1, 0.235)
        su, giu = [(X(0.835), 8.45), (X(2.60), 6.975)], [(X(0.835), 8.02), (X(2.085), 6.975)]
        if s < 0:
            su, giu = su[::-1], giu[::-1]
        aperto(CO, giu, su, [(0.0, -0.05), (0.0, 0.26), (0.05, 0.275), (0.15, 0.29), (0.17, 0.31), (0.335, 0.31), (0.345, 0.355), (0.52, 0.375), (0.535, 0.505), (0.77, 0.51), (0.79, 0.53), (0.86, 0.545), (0.87, 0.56), (1.0, 0.61), (1.0, -0.05)])
        dx, dz = 0.7672, 0.6414                            # verso della discesa
        L = lambda t: [(X(0.835), 8.02 + 0.43 * t), (X(2.085 + 0.515 * t), 6.975)]
        nz = 0.43 * dx
        for t, m, f in ((0.10, SF, 0.062), (0.445, SF, 0.088)):
            lungo(m, L(t), f, f * 0.80, 0.13 * nz / 0.33 if t < 0.2 else 0.066, 0.28 if t < 0.2 else 0.355, 0.032, giu=1)
        P0, P1 = L(0.25)
        n = round(math.dist(P0, P1) / 0.085)
        for k in range(n):                                 # dentelli
            u = (k + 0.5) / n
            x, z = P0[0] + (P1[0] - P0[0]) * u, P0[1] + (P1[1] - P0[1]) * u
            tx, tz, h, e = s * dx, -dz, 0.028, 0.026
            prisma(CF, [(x + tx * a * e - s * tz * b * h, z + tz * a * e + s * tx * b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.25, 0.360)
        P0, P1 = L(0.825)
        n = round(math.dist(P0, P1) / 0.085)
        for k in range(n):
            u = (k + 0.5) / n
            bacca(CF, P0[0] + (P1[0] - P0[0]) * u, P0[1] + (P1[1] - P0[1]) * u, 0.538, 0.028)
        aperto(SN, *([(a + (c - a) * 0.90, b + (e - b) * 0.90) for (a, b), (c, e) in zip(giu, su)], [(a + (c - a) * 1.045, b + (e - b) * 1.045) for (a, b), (c, e) in zip(giu, su)]), [(0.0, 0.40), (0.0, 0.575), (0.7, 0.625), (1.0, 0.62), (1.0, -0.05), (0.7, -0.05)])
        lungo(SN, L(0.955), 0.080, 0.070, 0.070, 0.60, 0.030, giu=1)
        # la cornice che gira sul taglio
        for t0, t1, e in ((0.18, 0.34, 0.32), (0.54, 0.77, 0.50)):
            box(CO, *tra(1, X(0.835), X(0.805)), 8.02 + 0.43 * t0, 8.02 + 0.43 * t1, -0.05, e)
        # verde scuro sul piano della cornice
    box(ML, OP - 0.90, OP + 0.88, 7.0, 7.46, -0.1, 0.10)
    macchia(SN, OP - 0.95, OP + 0.95, 7.02, 1, 0.04, 0.24, 0.106, 0.08, 0.25)
    for x0, x1, z0, z1 in ((-0.62, -0.17, 7.44, 7.72), (-0.15, 0.32, 7.44, 7.76)):
        concio(MT, [(x0, z0), (x1, z0), (x1 - 0.02, z1), (x0 + 0.05, z1)], -0.2, 0.02, 0.03)
    ciuffi = random.Random(5)                              # l'erba cresciuta nello spiovente destro
    for k in range(26):
        x, z = OP + 1.80 + 0.35 * ciuffi.random(), 7.05 + 0.10 * ciuffi.random()
        scaglia(VE, x, z + 0.09, ciuffi.uniform(-0.8, 0.8), 1, 0.05, 0.16, 0.30 + 0.12 * ciuffi.random(), 0.05)


# ---- finestrone del 1619 --------------------------------------------------------------------------------------------------------------
FC = 1.60                                                  # colonne del finestrone
FM = [(1.36, 0.20), (1.36, 0.44), (1.86, 0.44), (1.86, 0.30), (2.13, 0.30), (2.13, -0.1)]


CELLA = 0.41                                               # lato dei quadri della grata


def grata():
    """cinque quadri per sei e mezzo: i montanti sono veri, ottagoni e riccioli di ferro stanno disegnati nel vetro."""
    d = -0.30
    a, b, z1 = OW - 2.5 * CELLA, OW + 2.5 * CELLA, 14.88
    box(FE, a - 0.03, b + 0.03, 11.90, 14.98, d - 0.10, d - 0.04)
    box(VT, a, b, 11.93, z1, d - 0.06, d - 0.02)
    for i in range(6):
        box(FE, a + CELLA * i - 0.016, a + CELLA * i + 0.016, 11.95, z1 + 0.02, d - 0.02, d + 0.018)
    for j in range(8):
        box(FE, a, b, z1 - CELLA * j - 0.014, z1 - CELLA * j + 0.014, d - 0.02, d + 0.014)


def ferri(nome, n=128):
    """un quadro della grata: ottagono in mezzo, coppie di riccioli a cuore sui quattro lati, raggi agli angoli."""
    y, x = (np.mgrid[0:2 * n, 0:2 * n] + 0.5) / (2 * n) - 0.5
    f = np.zeros((2 * n, 2 * n))

    def linea(punti, largo):
        for (xa, ya), (xb, yb) in zip(punti, punti[1:]):
            dx, dy = xb - xa, yb - ya
            t = np.clip(((x - xa) * dx + (y - ya) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
            np.maximum(f, np.hypot(x - xa - t * dx, y - ya - t * dy) < largo / 2, out=f)
    for r0 in (0.20, 0.15):
        linea([(r0 * math.cos(math.pi / 8 + math.pi / 4 * i), r0 * math.sin(math.pi / 8 + math.pi / 4 * i)) for i in range(9)], 0.018)
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        g = lambda u, v: (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))
        for q in LAT:
            linea([g(q * (0.145 - e * math.cos(t)), 0.335 + e * math.sin(t)) for t, e in ((2 * math.pi * 1.35 * i / 26, 0.125 * (1 - 0.80 * i / 26)) for i in range(27))], 0.030)
            linea([g(q * 0.02, 0.335), g(q * 0.06, 0.24), g(q * 0.16, 0.17)], 0.022)
        linea([g(0.14, 0.14), g(0.45, 0.45)], 0.020)
    piccola = lambda m: (m[::2, ::2] + m[1::2, ::2] + m[::2, 1::2] + m[1::2, 1::2]) / 4
    f, x, y = piccola(f), piccola(x), piccola(y)
    ombra = np.roll(f, (-3, 2), (0, 1))
    t = np.array(kit.COLORS[nome]) * (1.18 - 0.35 * np.maximum(np.abs(x), np.abs(y)))[..., None] * (1 - 0.55 * ombra[..., None])
    t = t * (1 - f[..., None]) + np.array((0.040, 0.060, 0.075)) * f[..., None]
    # il quadro comincia dal montante di sinistra e dal ferro in alto: UV in metri del modello
    return salva(nome, np.clip(np.roll(t, (round((14.88 - GIU) / CELLA % 1 * n), round((OW - 2.5 * CELLA) / CELLA % 1 * n)), (0, 1)), 0, 1), FILE)


def finestrone(D):
    X = lambda s, a: OW + s * a
    grata()
    z0, z1 = 12.08, 15.10
    for s in LAT:
        t = lambda a, b: tra(1, X(s, a), X(s, b))
        box(LE, *t(VF, 1.42), z0 - 0.1, 15.80, -0.42, 0.20)
        # stipite: fune, girali fra due listelli, fascia di bacche
        for k in range(48):
            bacca(SF, X(s, 1.065), 12.12 + 0.0585 * k, 0.198, 0.023, 4)
        box(LE, *t(1.09, 1.105), z0, 14.90, 0.1, 0.225)
        box(LE, *t(1.275, 1.30), z0, 14.90, 0.1, 0.225)
        tralcio(D, X(s, 1.19), 12.16, 14.86, 0.068, 0.202, s)
        for k in range(44):
            bacca(SF, X(s, 1.36 + (0.022 if k % 2 else -0.022)), 12.14 + 0.063 * k, 0.205, 0.032)
        # lesena di fuori, colonna, capitelli
        box(LE, *t(1.40, 2.10), z0 - 0.05, 15.5, -0.1, 0.18)
        box(FO, *t(1.76, 2.10), z0, 15.02, -0.1, 0.285)
        for a, b in ((1.765, 1.79), (2.06, 2.10)):
            box(LE, *t(a, b), z0 + 0.02, 14.98, 0.1, 0.312)
        tralcio(D, X(s, 1.925), 12.20, 14.92, 0.092, 0.287, -s)
        capitello_piano(D, *t(1.78, 2.09), 0.30, 15.02, 15.50, s)
        lathe(LE, X(s, FC), 0.30, 12.10, [(0.0, 0.225), (0.05, 0.225), (0.09, 0.19), (0.12, 0.19), (0.16, 0.165)], seg=16)
        fusto(D, X(s, FC), 0.30, 0.165, 12.22, 15.08, 0.42, 13.32, True)
        lathe(CO, X(s, FC), 0.30, 0.0, [(13.20, 0.168), (13.215, 0.182), (13.24, 0.182), (13.25, 0.175), (13.31, 0.180), (13.335, 0.205), (13.375, 0.205), (13.40, 0.165)], seg=16)
        for k in range(7):                                 # scanalature sopra l'anello
            az = -1.5 + 0.5 * k
            prima = volto(X(s, FC), 0.30, az)
            box(LE, -0.018, 0.018, 13.42, 15.0, 0.15, 0.176)
            kit.frame[:] = prima
        capitello(D, X(s, FC), 0.30, 0.160, 15.10, 15.62, True)
        lontana(SC, rett(*t(1.82, 2.05), 12.2, 14.9), 0.27, 0.305, False)
    # architrave: girali con la testina alata, rosette, scanalature, ovoli
    a, b = OW - 1.42, OW + 1.42
    box(LE, a, b, 14.90, 15.80, -0.42, 0.20)
    for k in range(5):
        for s in LAT:
            girale(X(s, 0.27 + 0.205 * k), 15.02, 0.066, s if k % 2 else -s, 0.202, D, k)
    posa(SC, D["testa"], OW, 15.02, 0.205, 0.62)
    for s in LAT:
        for k in range(4):
            scaglia(SF, X(s, 0.10 + 0.026 * k), 14.98 + 0.030 * k, s, 0.25 * k - 0.3, 0.045, 0.135, 0.20, 0.034)
    corsa(CO, [(a, 0.20), (b, 0.20)], [(0.0, 14.895), (0.022, 14.905), (0.022, 14.925), (0.0, 14.94)], -0.03)
    corsa(CO, [(a, 0.20), (b, 0.20)], [(0.0, 15.105), (0.022, 15.112), (0.022, 15.128), (0.0, 15.14)], -0.03)
    rosette(D, a + 0.03, 15.195, b - 0.03, 15.195, 0.202, 0.112, 0.100)
    pl = due(FM, OW)
    corsa(CO, [(a, 0.20), (b, 0.20)], [(0.0, 15.26), (0.025, 15.27), (0.025, 15.30), (0.012, 15.305), (0.012, 15.455), (0.04, 15.46), (0.04, 15.48)], -0.1)
    fila([(a, 0.212), (b, 0.212)], 0.0, 0.055, lambda x, p: box(SO, x - 0.011, x + 0.011, 15.335, 15.44, -0.01, 0.004), 0.1)
    box(LE, OW - 2.12, OW + 2.12, 15.45, 16.9, -0.3, 0.19)
    corsa(CO, pl, [(0.0, 15.60), (0.02, 15.61), (0.045, 15.655), (0.045, 15.665), (0.015, 15.67), (0.055, 15.765), (0.085, 15.775), (0.085, 15.815), (0.0, 15.83)], -0.3)
    fila(pl, 0.020, 0.058, fogliolina(SF, 15.605, 15.660, 0.0, 0.028, 0.9, 0.012), 0.08)
    lgr.ovoli(pl, 0.024, 15.672, 15.768, 0.105, 0.042)
    corsa(FO, pl, [(0.0, 15.80), (0.0, 16.30)], -0.3)
    corsa(CO, pl, [(0.0, 16.255), (0.012, 16.262), (0.035, 16.325), (0.035, 16.332), (0.030, 16.336), (0.030, 16.415), (0.075, 16.42), (0.080, 16.44), (0.060, 16.445), (0.12, 16.55), (0.135, 16.56), (0.135, 16.60), (0.225, 16.61), (0.225, 16.74), (0.245, 16.755)], -0.3)
    fila(pl, 0.012, 0.058, fogliolina(SF, 16.262, 16.328, 0.0, 0.028, 0.9, 0.012), 0.08)
    corsa(SO, pl, [(0.033, 16.338), (0.033, 16.412)], -0.02)
    fila(pl, 0.030, 0.062, dente(CF, 16.342, 16.408, 0.046, 0.56), 0.08)
    lgr.ovoli(pl, 0.070, 16.450, 16.555, 0.112, 0.046)
    for s in LAT:                                          # tacche a gruppi di tre e una, ai lati della data e sui risalti
        for c, e in [(0.47 + 0.10 * k, 0.425) for k in range(9)] + [(1.24 + 0.10 * k, 0.665) for k in range(8)]:
            for q in ((-0.024, 0.0, 0.024) if round(c * 10) % 2 else (0.0,)):
                box(SO, X(s, c + q) - 0.008, X(s, c + q) + 0.008, 16.665, 16.720, e - 0.02, e + 0.006)
    corsa(SN, pl, [(0.238, 16.745), (0.255, 16.765), (0.290, 16.845), (0.312, 16.90), (0.312, 16.94), (0.0, 17.02)], -0.3)
    fila(pl, 0.252, 0.085, fogliolina(SN, 16.775, 16.900, 0.0, 0.058, 0.92, 0.018), 0.08)
    kit.inscription("1 6 1 9", OW - 0.36, OW + 0.36, 16.690, 0.080, 0.432, SO)
    lontana(CO, rett(OW - 2.13, OW + 2.13, 16.34, 16.41), 0.15, 0.27)
    # fregio: leoni ai lati del vaso, angioletti, frutta
    d = 0.202
    for s in LAT:
        c = X(s, 0.985)
        lathe(SC, c, d + 0.008, 15.92, [(0.0, 0.022), (0.03, 0.040), (0.05, 0.030), (0.09, 0.064), (0.15, 0.084), (0.20, 0.092), (0.205, 0.102), (0.222, 0.102)], seg=12, squash=0.62)
        for k in range(6):
            a_ = math.pi * (k + 0.5) / 6
            tube(SF, (c + 0.040 * math.cos(a_), 15.985, d + 0.008 + 0.025 * math.sin(a_)), (c + 0.085 * math.cos(a_), 16.115, d + 0.008 + 0.054 * math.sin(a_)), 0.007, 0.012, 4)
        for e, z in ((-0.13, 16.20), (-0.065, 16.235), (0.0, 16.215), (0.065, 16.24), (0.13, 16.20), (-0.02, 16.165), (0.05, 16.17)):
            balla(SF, c + e, z - 0.008, d + 0.038, 0.030, 6)
        for q in LAT:
            posa(SC, D["leone_ramp"], c, 15.815, d - 0.005, 0.90, q)
            ricciolo(SF, c + q * 0.115, 15.855, 0.046, d - 0.01, d + 0.045, q, 1.15, 0.34)
            nervo(SF, curvo([(c, 15.955), (c + q * 0.045, 15.925), (c + q * 0.050, 15.86), (c + q * 0.080, 15.822)], 3), 0.024, d - 0.01, d + 0.045)
        posa(SC, D["angioletto"], X(s, 0.43), 15.815, d - 0.004, 0.98, -s)
        # festone annodato e grappolo di frutti
        c = X(s, 0.170)
        nervo(SF, curvo([(c + s * 0.13, 16.235), (c + s * 0.03, 16.165), (c - s * 0.055, 16.205), (c - s * 0.075, 16.10), (c - s * 0.06, 16.05)], 3), [0.035, 0.05, 0.06, 0.07, 0.07, 0.065, 0.06, 0.055, 0.05, 0.045, 0.04, 0.035, 0.03], d - 0.01, d + 0.040)
        for z, n, w_ in ((16.110, 3, 0.080), (16.055, 4, 0.105), (16.000, 4, 0.112), (15.945, 4, 0.100), (15.890, 3, 0.070), (15.845, 2, 0.032)):
            for k in range(n):
                bacca(SF, c + s * (0.012 + w_ * (2 * k / (n - 1) - 1)) + CASO.uniform(-0.010, 0.010), z + CASO.uniform(-0.012, 0.012), d + 0.028 - 0.018 * abs(2 * k / (n - 1) - 1), 0.036, 6)
        # sui risalti il mascherone con la corona di riccioli; fuori un ricciolo grande
        c, d2 = X(s, 1.61), 0.442
        posa(SC, D["mascherone"], c, 15.825, d2 - 0.010, 0.98, s)
        for q in LAT:
            ricciolo(SF, c + q * 0.175, 15.945, 0.050, d2 - 0.01, d2 + 0.055, q, 1.2, 0.36)
            ricciolo(SF, c + q * 0.145, 16.185, 0.060, d2 - 0.01, d2 + 0.065, -q, 1.3, 0.34)
            nervo(SF, curvo([(c + q * 0.045, 16.07), (c + q * 0.055, 16.15), (c + q * 0.105, 16.245), (c + q * 0.185, 16.25)], 3), 0.034, d2 - 0.01, d2 + 0.055)
            balla(SF, c + q * 0.185, 16.075, d2 + 0.020, 0.038, 6)
        posa(SF, D["acantino"], c, 16.115, d2, 0.120, 1, kz=0.150)
        x, d2 = X(s, 1.995), 0.302
        ricciolo(SF, x, 16.135, 0.075, d2 - 0.01, d2 + 0.055, s, 1.4, 0.32)
        nervo(SF, curvo([(x + s * 0.075, 16.13), (x + s * 0.060, 16.02), (x - s * 0.045, 15.95), (x - s * 0.040, 15.85)], 3), 0.036, d2 - 0.01, d2 + 0.050)
        posa(SF, D["acantino"], x + s * 0.03, 15.83, d2, 0.12, s, kz=0.15)
        lontana(SC, rett(*tra(1, X(s, 0.62), X(s, 1.34)), 15.84, 16.22), d - 0.02, d + 0.035, False)
        lontana(SC, rett(*tra(1, X(s, 0.05), X(s, 0.55)), 15.84, 16.20), d - 0.02, d + 0.030, False)
        lontana(SC, rett(X(s, 1.61) - 0.22, X(s, 1.61) + 0.22, 15.86, 16.24), 0.42, 0.49, False)
    davanzale(D)


def davanzale(D):
    X = lambda s, a: OW + s * a
    m = [(1.20, 0.14), (1.20, 0.38), (1.96, 0.38), (1.96, 0.20), (2.16, 0.20), (2.16, -0.1)]
    pl = due(m, OW)
    box(LE, OW - 2.15, OW + 2.15, 11.50, 12.0, -0.42, 0.13)
    corsa(CO, pl, [(0.0, 11.46), (0.02, 11.47), (0.02, 11.51), (0.0, 11.52), (0.0, 11.655), (0.025, 11.66), (0.025, 11.70), (0.045, 11.71), (0.045, 11.80), (0.075, 11.805), (0.085, 11.83), (0.125, 11.885), (0.13, 11.90), (0.17, 11.905), (0.17, 11.945), (0.185, 11.955)], -0.35)
    fila(pl, 0.0, 0.058, lambda x, p: box(SO, x - 0.010, x + 0.010, 11.555, 11.64, -0.01, 0.005), 0.1)
    corsa(SO, pl, [(0.047, 11.715), (0.047, 11.795)], -0.02)
    fila(pl, 0.045, 0.066, dente(CF, 11.720, 11.792, 0.040, 0.55), 0.08)
    fila(pl, 0.082, 0.080, fogliolina(SF, 11.815, 11.892, 0.0, 0.046, 0.9, 0.016), 0.08)
    corsa(SN, pl, [(0.180, 11.945), (0.20, 11.965), (0.235, 12.03), (0.245, 12.065), (0.245, 12.09), (0.0, 12.12)], -0.35)
    fila(pl, 0.195, 0.090, fogliolina(SN, 11.965, 12.060, 0.0, 0.050, 0.92, 0.016), 0.08)
    for s in LAT:                                          # mensole col cherubino alato
        c, d = X(s, 1.58), 0.0
        box(LE, c - 0.345, c + 0.345, 10.72, 11.36, -0.1, 0.10)
        box(LE, c - 0.38, c + 0.38, 11.33, 11.50, -0.1, 0.30)
        corsa(CO, [(c - 0.36, -0.1), (c - 0.36, 0.26), (c + 0.36, 0.26), (c + 0.36, -0.1)], [(0.0, 11.24), (0.02, 11.26), (0.02, 11.31), (0.05, 11.34), (0.07, 11.37), (0.07, 11.41), (0.0, 11.43)], -0.2)
        kit.wedge(LE, c - 0.17, c + 0.17, [(0.0, 10.70), (0.12, 10.74), (0.15, 10.95), (0.22, 11.10), (0.26, 11.28), (0.0, 11.28)])
        posa(SC, D["testa"], c, 11.13, 0.235, 0.98)
        for q in LAT:
            for k in range(5):                             # penne su due file
                a_ = 0.62 - 0.30 * k
                scaglia(SF, c + q * (0.215 + 0.055 * math.cos(a_)), 11.105 + 0.12 * math.sin(a_) - 0.010 * k, q * math.cos(a_ * 0.7), math.sin(a_ * 0.7), 0.066, 0.215, 0.10, 0.050)
            for k in range(4):
                scaglia(SF, c + q * (0.140 + 0.012 * k), 11.19 - 0.062 * k, q * 0.9, 0.35 - 0.2 * k, 0.066, 0.110, 0.15, 0.055)
            nervo(SF, curvo([(c + q * 0.115, 10.99), (c + q * 0.125, 11.12), (c + q * 0.20, 11.23), (c + q * 0.30, 11.245)], 3), 0.036, 0.10, 0.185)
            for k in range(4):                             # collarino a pieghe
                nervo(SF, curvo([(c + q * 0.018 * k, 11.00), (c + q * (0.035 + 0.030 * k), 10.95), (c + q * (0.055 + 0.032 * k), 10.90 + 0.008 * k)], 3), 0.026, 0.13, 0.235 - 0.010 * k)
            ricciolo(SF, c + q * 0.205, 10.825, 0.085, 0.09, 0.205, q, 1.5, 0.32)
            scaglia(SF, c + q * 0.115, 10.755, q * 0.4, -1, 0.090, 0.120, 0.12, 0.060)
        posa(SF, D["acanto"], c, 10.92, 0.155, 0.26, 1, kz=0.26, giro=math.pi)
        lontana(SC, [(c - 0.16, 10.72), (c + 0.16, 10.72), (c + 0.29, 10.90), (c + 0.33, 11.20), (c - 0.33, 11.20), (c - 0.29, 10.90)], 0.0, 0.19)


# ---- campanile ----------------------------------------------------------------------------------------------------------------------
KX, KD, KW, KL = 7.66, -38.35, 3.27, 3.85                  # centro e mezzi lati


def attorno(e=0.0):
    return [(KX - KW - e, KD - KL - e), (KX - KW - e, KD + KL + e), (KX + KW + e, KD + KL + e), (KX + KW + e, KD - KL - e), (KX - KW - e, KD - KL - e)]


def archetto(c, z0, zi, r, n=10):
    return [(c + r, z0)] + [(c + r * math.cos(math.pi * k / n), zi + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(c - r, z0)]


def balaustra(z, e):
    """tre campate di sei colonnine per lato, coi pilastrini scolpiti e il corrimano."""
    pl = [(x, d) for x, d in attorno(e)]
    corsa(CO, scultura.scosta(pl, 0.0), [(0.0, z), (0.02, z + 0.02), (0.02, z + 0.10), (0.0, z + 0.12)], -0.24)
    corsa(CO, pl, [(0.0, z + 0.86), (0.03, z + 0.90), (0.04, z + 0.98), (0.04, z + 1.03), (0.0, z + 1.05)], -0.26)
    corsa(SP, pl, [(0.035, z + 1.015), (0.050, z + 1.03), (0.045, z + 1.055), (0.0, z + 1.065)], -0.27)
    for (a, b), (c, d) in zip(pl, pl[1:]):
        L = math.dist((a, b), (c, d))
        prima = volto((a + c) / 2, (b + d) / 2, math.atan2(-(d - b), c - a))
        for i in range(4):
            x = -L / 2 + 0.15 + (L - 0.30) * i / 3
            if i < 3:
                box(CO, x - 0.15, x + 0.15, z + 0.1, z + 0.88, -0.22, 0.012)
                anello(CO, rett(x - 0.095, x + 0.095, z + 0.20, z + 0.78), rett(x - 0.13, x + 0.13, z + 0.165, z + 0.815), [(0, 0.0), (0, 0.030), (1, 0.030), (1, 0.0)])
                for k in range(3):
                    scaglia(SF, x, z + 0.32 + 0.18 * k, 0, 1, 0.13, 0.19, 0.0, 0.035)
                p = (L - 0.30) / 3 - 0.34
                for k in range(6):
                    lathe(CF, x + 0.17 + p * (k + 0.5) / 6, -0.11, z + 0.12, [(0.0, 0.066), (0.08, 0.066), (0.13, 0.042), (0.26, 0.088), (0.42, 0.052), (0.62, 0.040), (0.69, 0.066), (0.76, 0.066)], seg=5)
                lontana(CO, rett(x + 0.15, x + (L - 0.30) / 3 - 0.15, z + 0.30, z + 0.62), -0.14, -0.08)
        kit.frame[:] = prima


def campana(z, x, d, k=1.0):
    lathe(CB, x, d, z, [(0.0, 0.34), (0.05, 0.33), (0.12, 0.27), (0.35, 0.20), (0.55, 0.18), (0.64, 0.14), (0.68, 0.05)], k, 14)
    box(CB, x - 0.42 * k, x + 0.42 * k, z + 0.68 * k, z + 0.82 * k, d - 0.09, d + 0.09)
    tube(CB, (x, z - 0.06 * k, d), (x, z + 0.3 * k, d), 0.045 * k, 0.02, 6)


def campanile(D):
    box(BU, KX - KW + 0.98, KX + KW - 0.98, 18.4, 32.5, KD - KL + 0.98, KD + KL - 0.98)      # il buio della cella
    lastra(ML, [(x, d) for x, d in attorno(0.36)[:4]], -1.9, 11.2)
    lastra(CC, [(x, d) for x, d in attorno(0.12)[:4]], 11.0, 18.2)
    corsa(CO, attorno(0.36)[:], [(0.0, 10.9), (0.06, 11.0), (0.06, 11.08), (0.0, 11.12), (-0.24, 11.4)], -0.5)
    corsa(CO, attorno(0.12), [(0.0, 17.02), (0.03, 17.05), (0.06, 17.12), (0.11, 17.18), (0.11, 17.24), (0.0, 17.30)], -0.3)
    corsa(CO, attorno(0.12), [(0.0, 17.85), (0.03, 17.90), (0.05, 18.02), (0.13, 18.12), (0.18, 18.20), (0.18, 18.28), (0.27, 18.30), (0.27, 18.40), (0.31, 18.50), (0.31, 18.55)], -0.5)
    corsa(SP, attorno(0.12), [(0.262, 18.39), (0.32, 18.49), (0.325, 18.56), (0.0, 18.60)], -0.5)
    balaustra(18.55, 0.34)
    lastra(TG, attorno(0.3)[:4], 18.2, 18.58)
    for az, m in ((0.0, KW), (math.pi / 2, KL), (math.pi, KW), (-math.pi / 2, KL)):
        prima = volto(KX, KD, az)
        w = KL if m == KW else KW                          # distanza della faccia dal centro
        k = m / KW
        for piano, (z0, z1) in enumerate(((18.5, 25.9), (26.0, 32.5))):
            p = [rett(s * 2.08 * k - 0.40, s * 2.08 * k + 0.40, *q) for s in LAT for q in (((19.9, 22.70), (23.20, 24.20)) if piano == 0 else ((27.0, 29.90), (30.40, 30.95)))]
            p.append(rett(-0.92, 0.92, 23.20, 24.20) if piano == 0 else rett(-0.92, 0.92, 30.40, 30.95))
            fori = [(q, w - 0.10) for q in p]
            if piano == 0:
                fori.append((rett(-0.92, 0.92, 19.7, 22.78), None))
            else:
                fori.append((rett(-0.92, 0.92, 26.9, 29.92), None))
            solido(CC, rett(-m, m, z0, z1), fori, w - 1.0, w)
            # il fondo della specchiatura di mezzo, col vano delle campane
            if piano == 0:
                box(CC, -0.93, 0.93, 19.65, 20.02, w - 0.9, w - 0.098)
                solido(CC, rett(-0.93, 0.93, 20.0, 22.80), [(archetto(q * 0.40, 20.05, 21.32, 0.275), None) for q in LAT], w - 0.55, w - 0.098)
                arco(CO, 0.0, 21.40, 0.86, 0.86, 0.13, w - 0.12, w - 0.075, 18)
                lathe(CO, 0.0, w - 0.20, 20.02, [(0.0, 0.11), (0.08, 0.11), (0.12, 0.075), (1.10, 0.068), (1.16, 0.09), (1.26, 0.13), (1.32, 0.13)], seg=10)
                for q in LAT:
                    campana(20.40, q * 0.40, w - 0.45, 0.72)
                prisma(CO, giro(0.0, 23.72, 0.24, 0.30, 12), w - 0.11, w - 0.055)
                box(SO, -0.018, 0.018, 23.55, 23.90, w - 0.06, w - 0.045)
                box(SO, -0.09, 0.09, 23.80, 23.835, w - 0.06, w - 0.045)
                arco(SO, 0.0, 23.66, 0.11, -0.11, 0.03, w - 0.06, w - 0.045, 8)
            else:
                solido(CC, rett(-0.93, 0.93, 26.95, 29.95), [(archetto(0.0, 27.10, 29.02, 0.675, 12), None)], w - 0.55, w - 0.098)
                arco(ML, 0.0, 29.02, 0.85, 0.85, 0.175, w - 0.12, w - 0.085, 16)
                campana(27.55, 0.0, w - 0.60, 1.25)
                box(CB, -0.68, 0.68, 28.42, 28.60, w - 0.70, w - 0.52)
                for e in range(6):
                    a = math.pi * e / 3
                    scaglia(SF, 0.14 * math.cos(a), 30.67 + 0.14 * math.sin(a), math.cos(a), math.sin(a), 0.11, 0.20, w - 0.10, 0.045)
                balla(SF, 0.0, 30.67, w - 0.07, 0.05, 6)
        kit.frame[:] = prima
    corsa(CO, attorno(), [(0.0, 24.90), (0.03, 24.93), (0.05, 24.99), (0.09, 25.04), (0.09, 25.09), (0.0, 25.14)], -0.3)
    corsa(CC, attorno(), [(0.0, 25.40), (0.03, 25.45), (0.05, 25.56), (0.13, 25.66), (0.18, 25.74), (0.18, 25.80), (0.26, 25.82), (0.26, 25.92), (0.30, 26.0), (0.30, 26.04)], -0.5)
    corsa(SP, attorno(), [(0.252, 25.91), (0.31, 25.99), (0.315, 26.05), (0.0, 26.08)], -0.5)
    balaustra(26.05, 0.30)
    lastra(TG, attorno(0.2)[:4], 25.8, 26.09)
    corsa(CO, attorno(), [(0.0, 31.58), (0.03, 31.61), (0.05, 31.67), (0.10, 31.73), (0.10, 31.79), (0.0, 31.84)], -0.3)
    corsa(CC, attorno(), [(0.0, 32.10), (0.03, 32.15), (0.05, 32.28), (0.10, 32.36), (0.13, 32.42), (0.13, 32.47), (0.22, 32.50), (0.24, 32.58)], -0.5)
    corsa(SP, attorno(), [(0.225, 32.52), (0.26, 32.60), (0.34, 32.72), (0.37, 32.80), (0.37, 32.86), (0.0, 32.95)], -0.6)
    lastra(TG, attorno(-0.3)[:4], 32.4, 32.92)
    tube(FE, (KX + 0.4, 32.9, KD), (KX + 0.4, 34.2, KD), 0.025, 0.02, 5)      # la colomba che fa da banderuola
    corpo = [(-0.34, 0.02), (-0.10, -0.06), (0.16, -0.02), (0.30, 0.06), (0.42, 0.10), (0.32, 0.16), (0.20, 0.12), (0.12, 0.30), (0.10, 0.52), (0.02, 0.34), (-0.04, 0.12), (-0.20, 0.12)]
    prisma(LA, [(KX + 0.4 + x * 1.1, 34.0 + z * 1.1) for x, z in corpo], KD - 0.03, KD + 0.03)


# ---- a sinistra: muro grigio, ufficio parrocchiale, corpi bassi ------------------------------------------------------------------------
def sinistra(D):
    # muro grigio macchiato con la porta scura, e sopra il muro intonacato piu' indietro
    solido(MF, rett(-12.75, -W + 0.02, -0.9, 6.70), [(rett(-9.30, -7.72, 0.90, 3.36), -0.50)], -0.9, -0.12)
    box(IN, -12.35, -W + 0.02, 6.5, 9.72, -8.0, -0.42)
    corsa(SP, [(-12.35, -8.0), (-12.35, -0.42), (-W, -0.42)], [(0.0, 9.68), (0.05, 9.70), (0.06, 9.76), (0.0, 9.80)], -0.4)
    box(TG, -12.3, -W, 9.5, 9.74, -8.0, -0.5)
    corsa(CO, [(-12.7, -0.12), (-W, -0.12)], [(0.0, 6.42), (0.05, 6.46), (0.10, 6.54), (0.12, 6.58)], -0.5)
    corsa(SP, [(-12.7, -0.12), (-W, -0.12)], [(0.11, 6.565), (0.135, 6.58), (0.13, 6.63), (0.0, 6.72)], -0.5)
    box(PI, -9.32, -7.70, 0.86, 3.40, -0.52, -0.42)
    box(BU, -8.52, -8.50, 0.9, 3.3, -0.43, -0.414)
    box(PI, -9.3, -7.72, 2.92, 3.0, -0.43, -0.39)
    box(LA, -9.18, -8.86, 2.02, 2.26, -0.43, -0.40)
    anello(LE, rett(-9.32, -7.72, 0.84, 3.36), rett(-9.62, -7.47, 0.84, 3.62), [(0, -0.42), (0, -0.05), (0.3, -0.045), (0.35, -0.02), (1, -0.02), (1, -0.2)])
    corsa(CO, [(-9.68, -0.14), (-9.68, -0.02), (-7.47, -0.02), (-7.47, -0.14)], [(0.0, 3.60), (0.03, 3.62), (0.05, 3.70), (0.12, 3.73), (0.13, 3.78)], -0.05)
    corsa(SP, [(-9.68, -0.14), (-9.68, -0.02), (-7.47, -0.02), (-7.47, -0.14)], [(0.12, 3.765), (0.145, 3.785), (0.14, 3.83), (0.0, 3.87)], -0.06)
    # ufficio parrocchiale: la parete rosata sotto la gronda piana, il pilastro d'angolo con la mezza colonna
    lastra(IN, [(-18.9, -8.2), (-18.9, 8.2), (-13.1, 8.2), (-13.1, -8.2)], -0.6, 6.95)
    prima = volto(XA, 0, math.pi / 2)                      # sulla parete x cresce verso il fondo: x = -d
    vano, targa = rett(-3.67, -2.54, 0.86, 3.30), rett(-3.93, -2.0, 3.70, 4.64)
    solido(IN, rett(-8.3, 1.15, -0.5, 7.0), [(vano, -0.28)], -0.45, 0.0)
    box(LE, 0.42, 1.0, -0.5, 6.9, -0.2, 0.03)
    box(PI, -3.68, -2.53, 0.80, 3.31, -0.32, -0.20)
    for x0, x1 in ((-3.62, -3.14), (-3.07, -2.59)):
        for z0, z1 in ((0.95, 1.55), (1.68, 2.45), (2.58, 3.22)):
            anello(PI, rett(x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05), rett(x0, x1, z0, z1), [(0, -0.22), (0, -0.175), (1, -0.17), (1, -0.22)])
    box(BU, -3.115, -3.095, 0.9, 3.3, -0.2, -0.193)
    anello(LE, vano, rett(-3.93, -2.27, 0.84, 3.54), [(0, -0.20), (0, 0.015), (0.35, 0.02), (0.4, 0.05), (1, 0.055), (1, -0.05)])
    corsa(CO, [(-3.93, 0.0), (-3.93, 0.055), (-2.27, 0.055), (-2.27, 0.0)], [(0.0, 3.50), (0.02, 3.52), (0.035, 3.58), (0.0, 3.61)], -0.03)
    box(CR, -3.75, -2.45, 0.6, 0.88, -0.2, 0.12)
    # targa a rilievo consunta: due scudi fra i nastri
    box(ML, -3.93, -2.0, 3.70, 4.64, -0.02, 0.035)
    anello(CO, rett(-3.85, -2.08, 3.80, 4.50), rett(-3.93, -2.0, 3.72, 4.62), [(0, 0.0), (0, 0.06), (1, 0.07), (1, 0.0)])
    for c in (-3.42, -2.50):
        prisma(SC, [(c - 0.20, 4.40), (c + 0.20, 4.40), (c + 0.22, 4.12), (c, 3.86), (c - 0.22, 4.12)], 0.0, 0.075)
        for q in LAT:
            nastro(SC, curvo([(c + q * 0.22, 4.40), (c + q * 0.34, 4.28), (c + q * 0.26, 4.10), (c + q * 0.36, 3.94)], 3), 0.05, 0.0, 0.065)
    box(LA, -1.93, -1.50, 2.63, 2.95, 0.0, 0.02)
    for k in range(3):
        box(LT, -1.87 + 0.04 * (k % 2), -1.56 - 0.04 * (k % 2), 2.70 + 0.075 * k, 2.725 + 0.075 * k, 0.02, 0.0215)
    box(CR, -1.98, -1.83, 1.75, 1.93, 0.0, 0.035)
    # zoccolo basso di pietra
    for a, b in ((-6.4, -3.95), (-2.25, 0.42)):
        box(ZO, a, b, -0.5, 1.24, -0.1, 0.045)
        corsa(CO, [(a, 0.045), (b, 0.045)], [(0.0, 1.22), (0.025, 1.24), (0.025, 1.29), (0.0, 1.31)], -0.05)
        macchia(MN, a + 0.05, b - 0.05, 0.88, 1, 0.05, 0.24, 0.048, 0.12, 0.4)
    kit.frame[:] = prima
    lastra(CR, [(-12.95, 0.95), (-12.95, 0.2), (-12.62, 0.2), (-12.62, 0.95)][::-1], 0.5, 1.02)
    # base della parasta nell'angolo in fondo
    corsa(ZO, [(-12.68, -0.98), (-12.68, -0.40), (-11.9, -0.40)], [(0.22, 0.5), (0.22, 0.98), (0.12, 1.02), (0.16, 1.10), (0.06, 1.16), (0.10, 1.24), (0.0, 1.30)], -0.2)
    # gronda piana e muretto sopra
    lastra(IN, [(-13.6, -0.1), (-13.6, 8.62), (-12.22, 8.62), (-12.22, -0.1)], 6.66, 6.78)
    pl = [(-18.9, 8.62), (-12.22, 8.62), (-12.22, -0.1)]
    corsa(CO, pl, [(0.0, 6.62), (0.04, 6.66), (0.10, 6.76), (0.14, 6.80), (0.14, 6.86)], -0.5)
    corsa(SP, pl, [(0.13, 6.83), (0.165, 6.86), (0.165, 6.96), (0.0, 7.02)], -0.6)
    box(MA, -18.9, -13.15, 6.9, 8.0, 7.75, 7.95)
    box(IN, -13.15, -12.95, 6.9, 8.0, -0.42, 7.95)
    corsa(SP, [(-18.9, 7.95), (-12.95, 7.95), (-12.95, -0.42)], [(0.0, 7.95), (0.05, 7.97), (0.05, 8.03), (0.0, 8.06)], -0.25)
    prima = volto(-12.95, 0, math.pi / 2)
    gocce(MN, -7.9, 0.3, 7.94, 0.15, 0.7, 0.0, 34, 0.10)
    kit.frame[:] = prima
    # pilastro
    lastra(MA, [(-18.9, 7.9), (-18.9, 8.42), (-13.35, 8.42), (-13.35, 7.9)], -0.6, 6.7)
    lastra(MP, [(-13.5, 6.45), (-13.5, 8.55), (-12.22, 8.55), (-12.22, 6.45)], -0.6, 6.7)
    prima = volto(-12.22, 7.5, math.pi / 2)                # x = 7,5 - d
    macchia(MN, -0.35, 1.03, 0.95, 1, 0.05, 0.35, 0.007)
    kit.frame[:] = prima
    prima = volto(-12.22, 8.08, math.pi / 2)
    box(LE, -0.46, 0.46, -0.6, 6.0, -0.2, 0.05)
    lathe(LE, 0.0, 0.02, 0.0, [(-0.6, 0.36), (1.75, 0.36), (1.80, 0.315), (5.05, 0.295), (5.08, 0.335), (5.16, 0.335), (5.18, 0.30)], seg=18)
    lathe(ZO, 0.0, 0.02, 0.0, [(5.18, 0.31), (5.24, 0.345), (5.30, 0.345), (5.32, 0.31), (5.60, 0.335), (5.85, 0.42), (6.02, 0.50)], seg=16)
    corsa(ZO, [(-0.60, -0.2), (-0.60, 0.46), (0.60, 0.46), (0.60, -0.2)], [(-0.10, 5.98), (-0.06, 6.02), (-0.06, 6.10), (0.0, 6.16), (0.03, 6.24)], -0.4)
    corsa(MU, [(-0.60, -0.2), (-0.60, 0.46), (0.60, 0.46), (0.60, -0.2)], [(0.02, 6.20), (0.05, 6.24), (0.05, 6.33), (0.0, 6.37)], -0.4)
    for q in LAT:
        chiocciola(ZO, q * 0.43, 5.80, 0.165, 0.10, 0.50, q, 1.6, 0.30)
        nastro(ZO, curvo([(q * 0.40, 5.95), (q * 0.26, 5.90), (q * 0.12, 5.74), (0.0, 5.62)], 4), 0.085, 0.10, 0.455)
        posa(ZO, D["acanto"], q * 0.20, 5.33, 0.27, 0.26, q, kz=0.36)
    balla(ZO, 0.0, 5.64, 0.44, 0.085, 8)
    kit.frame[:] = prima
    prima = volto(-13.6, 8.42, 0.0)
    box(LA, -0.55, -0.12, 2.75, 3.12, 0.0, 0.025)
    kit.frame[:] = prima
    kit.inscription("VIA V. VALLONE", -14.13, -13.74, 2.935, 0.06, 8.446, LT, 3)
    macchia(MN, -18.8, -13.4, 0.9, 1, 0.1, 0.6, 8.426, 0.14, 0.5)
    # mensola murata sotto la gronda, faro sul tetto
    prima = volto(XA, 6.15, math.pi / 2)
    kit.wedge(LE, -0.30, 0.30, [(0.0, 5.35), (0.10, 5.45), (0.16, 5.75), (0.34, 6.05), (0.36, 6.20), (0.0, 6.20)])
    kit.frame[:] = prima
    prima = volto(-12.35, 6.30, 1.1)
    box(FA, -0.50, 0.50, 7.10, 7.60, -0.18, 0.14)
    kit.wedge(FA, -0.56, 0.56, [(0.10, 7.08), (0.30, 7.02), (0.30, 7.10), (0.14, 7.62), (0.10, 7.62)])
    box(FA, -0.60, -0.50, 6.95, 7.45, -0.10, 0.05)
    box(FA, 0.50, 0.60, 6.95, 7.45, -0.10, 0.05)
    kit.frame[:] = prima


def dietro():
    """quello che dalla strada non si vede: lato nord e retro, lisci (stimati), con le altezze della Carta Tecnica e la pianta di OpenStreetMap."""
    lastra(IG, [(-15.05, -45.4), (-15.05, -8.1), (-W + 0.5, -8.1), (-W + 0.5, -45.4)], -2.4, 6.4)
    corsa(CO, [(-W + 0.5, -45.4), (-15.05, -45.4), (-15.05, -8.1)][::-1][::-1], [(0.0, 6.2), (0.06, 6.26), (0.10, 6.34), (0.10, 6.42), (0.0, 6.48)], -0.4)
    box(TG, -14.8, -W + 0.4, 6.2, 6.42, -45.2, -8.2)
    prima = volto(-15.05, 0, -math.pi / 2)
    for c in (-14.0, -20.0, -26.0, -32.0, -38.0):
        anello(LE, rett(c - 0.45, c + 0.45, 3.2, 4.6), rett(c - 0.65, c + 0.65, 3.0, 4.8), [(0, -0.02), (0, 0.03), (1, 0.05), (1, -0.02)])
        box(BU, c - 0.46, c + 0.46, 3.19, 4.61, -0.05, 0.012)
    kit.frame[:] = prima
    for q, z in (([(-13.95, -55.6), (-13.95, -46.4), (-5.25, -46.4), (-5.25, -55.6)], 3.3), ([(-23.3, -50.5), (-23.3, -45.5), (-13.9, -45.5), (-13.9, -50.5)], 3.0)):
        lastra(IG, q, -3.4, z)
        corsa(CO, q + q[:1], [(0.0, z - 0.2), (0.07, z - 0.12), (0.07, z - 0.02), (0.0, z + 0.03)], -0.3)
    lastra(ML, [(6.0, -45.9), (6.0, -42.0), (11.55, -42.0), (11.55, -44.95), (6.8, -46.4)], -2.4, 4.7)
    corsa(CO, [(6.8, -46.4), (11.55, -44.95), (11.55, -42.0)][::-1], [(0.0, 4.5), (0.07, 4.58), (0.07, 4.68), (0.0, 4.73)], -0.3)
    box(ML, -W + 0.03, W - 0.03, -2.4, 6.3, FONDO + 0.03, FONDO + 1.2)
    prima = volto(0, FONDO, math.pi)
    anello(LE, giro(0.0, 12.6, 0.75, 0.75, 20), giro(0.0, 12.6, 1.0, 1.0, 20), [(0, -0.05), (0, 0.04), (0.5, 0.07), (1, 0.04), (1, -0.05)])
    prisma(BU, giro(0.0, 12.6, 0.77, 0.77, 20), -0.05, 0.012)
    kit.frame[:] = prima


# ---- sagrato ribassato, marciapiede, aiuole ----------------------------------------------------------------------------------------------
def scende(d):
    """quota del vialetto che scende dal marciapiede alla porta: un po' piu' ripido in alto."""
    return 0.04 + max(0.0, d - 0.35) * 0.129 if d < 3.3 else 0.42 + (d - 3.3) * 0.166


def via(x, d):
    """marciapiede e piani davanti ai muri: seguono il terreno e verso la strada salgono sopra il marciapiede che genera il gioco (+15 cm)."""
    return terra(x, d) + 0.030 + 0.146 * min(1.0, max(0.0, (d - 6.9) / 2.1))


def piano(mat, xs, ds, f, giu=0.9, dove=lambda x, d: x):
    """pavimento che segue la quota f(x, d), chiuso ai lati e sotto. dove(x, d) = x vera, per i bordi storti."""
    n, m = len(xs), len(ds)
    v = [kit.P(dove(x, d), f(x, d), d) for d in ds for x in xs] + [kit.P(dove(x, d), f(x, d) - giu, d) for d in ds for x in xs]
    k = n * m
    q = [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(m - 1) for i in range(n - 1)]
    f_ = q + [[a + k for a in p[::-1]] for p in q]
    bordo = [i for i in range(n)] + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    f_ += [[a, b, b + k, a + k] for a, b in zip(bordo, bordo[1:] + bordo[:1])]
    kit.add(mat, v, f_)


def passi(a, b, p):
    n = max(1, round(abs(b - a) / p))
    return [a + (b - a) * k / n for k in range(n + 1)]


BUCHE = (-7.0, -2.45, 2.9, 8.3)                            # le palme, dalle foto; d = 8,25
LUNGO = 6.92                                               # dove finisce lo scavo, verso il marciapiede
# gradoni verso l'aiuola (x del bordo, quota) e scaletta stretta lungo il muro (x, quota, sporgenza)
GRADONI = ((-5.00, 0.79), (-4.57, 0.66), (-4.20, 0.53))
SCALETTA = ((-5.05, 0.79, 0.50), (-4.61, 0.66, 0.59), (-4.11, 0.53, 0.70), (-2.50, 0.40, 0.58))


def lastrone(x0, x1, z, d0, d1, fondo=0.0, orlo=0.03, davanti=0.0):
    """gradone: corpo consunto e lastra sopra che sporge a destra (e davanti)."""
    box(ZO, x0, x1, fondo, z - 0.065, d0, d1)
    box(CR, x0, x1 + orlo, z - 0.070, z, d0 - (0 if davanti else 0.02), d1 + davanti)


def pavimenti(p=1.6):
    # marciapiede rosso, cordolo di pietra, fascia grigia e parte chiara a destra. Il cordolo vero sta un metro e mezzo piu' indietro:
    # qui arriva al bordo dell'asfalto del gioco, che ha la via piu' stretta
    piano(PR, passi(-12.18, 8.9, p), [7.25, 8.2, 9.0, 9.96], via)
    piano(CE, passi(8.9, 14.2, p), [7.25, 8.2, 9.0, 9.96], via)
    piano(CR, passi(-12.18, 14.2, p), [9.94, 10.44], lambda x, d: via(x, d) + 0.006)
    piano(CR, passi(-6.0, 10.6, p), [LUNGO, 7.27], lambda x, d: via(x, d) + 0.004)
    # piano grigio davanti all'ufficio: il bordo verso i gradoni e' storto
    storto = lambda x, d: x if x < -7 else -6.77 + max(0.0, d - 0.5) * 0.172
    piano(CE, passi(-12.75, -8.0, p) + [-6.7], [-0.4, 0.5, 1.8, 3.4, 5.0, LUNGO, 7.27], via, dove=storto)
    x0 = -6.95
    for x1, z in GRADONI:
        lastrone(x0, x1, z, 1.82, LUNGO + 0.02)
        x0 = x1 - 0.02
    x0 = -6.95
    for x1, z, d in SCALETTA:
        lastrone(x0, x1, z, -0.1, d, 0.0, 0.03, 0.03)
        x0 = x1 - 0.02
    # il fondo: trincea lungo il muro, passaggio attorno all'aiuola, pedana di pietra a sinistra della porta, vialetto
    piano(CE, [-6.95, -4.6, -2.4, -1.22], [-0.2, 0.9, 1.86], lambda x, d: 0.20 + min(1.0, max(0.0, (x + 2.4) / 1.18)) * (scende(d) - 0.20))
    piano(CE, [-4.24, -3.0, -1.90], [1.80, 2.40], lambda x, d: 0.40)
    piano(CE, [-4.24, -3.80], [2.38, LUNGO + 0.02], lambda x, d: 0.40)
    box(ZO, -1.94, -1.25, -0.2, 0.36, 1.78, 3.34)
    box(CR, -1.94, -1.20, 0.35, 0.42, 1.74, 3.34)
    piano(CE, [-1.92, -1.20], [3.32, 5.0, LUNGO + 0.02], lambda x, d: scende(d))
    piano(CE, passi(-1.24, 2.62, 0.97), [-0.3, 0.35, 1.7, 3.3, 5.0, LUNGO + 0.02], lambda x, d: scende(d))
    # a destra: spiazzo di terra incassato, poi il piano fino all'angolo
    piano(TE, passi(2.60, 10.60, p), [-0.1, 1.4, 2.8, 4.2, 5.6, LUNGO + 0.02], lambda x, d: 0.45 + 0.05 * math.sin(x * 1.7 + d) * (0.3 < d < 6.5))
    piano(CE, passi(10.55, 14.2, p), [-0.4, 1.2, 2.8, 4.4, 5.8, 7.27], via)
    piano(CE, [13.55, 14.2], [-6.5, -4.2, -2.0, -0.38], via)


def sagrato(D):
    pavimenti()
    lungo_ = [0.4, 1.7, 3.3, 5.0, LUNGO]
    cordone = lambda x, d: max(0.52, scende(d) + 0.06)
    # aiuola: cordoli e terra
    box(CR, -3.90, -3.78, 0.1, 0.50, 2.20, LUNGO)
    box(CR, -3.90, -1.88, 0.1, 0.515, 2.20, 2.32)
    piano(CR, [-2.00, -1.88], [2.30, 3.3, 3.9, 5.0, LUNGO], cordone)
    box(TE, -3.80, -1.98, 0.0, 0.44, 2.30, LUNGO)
    # sponda destra del vialetto, pietra bassa accanto al piedistallo, orlo dello spiazzo incassato
    piano(CR, [2.55, 2.70], lungo_, lambda x, d: scende(d) + 0.13)
    box(CR, 1.32, 1.64, 0.0, 0.21, 0.52, 1.60)
    # pedane coi paletti in cima al vialetto
    for x0, x1, d0, d1 in ((-1.47, -1.00, 6.56, 7.52), (1.38, 1.85, 6.62, 7.60)):
        z = via(x0, 7.0) + 0.16
        box(ZO, x0 + 0.04, x1 - 0.04, 0.4, z - 0.08, d0 + 0.04, d1 - 0.04)
        corsa(CR, [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)], [(0.0, z - 0.13), (0.02, z - 0.11), (0.02, z - 0.02), (0.0, z)], -0.2)
        box(CR, x0, x1, z - 0.12, z - 0.002, d0 + 0.02, d1 - 0.02)
    box(CR, -1.92, -1.30, 0.5, via(-1.6, 6.9) + 0.03, 6.10, 6.86)
    # muretto grezzo a destra dello spiazzo, dal pilastrino vicino alla chiesa verso la strada
    prima = volto(XS, 0, math.pi / 2)
    a, b = 10.45 - XS, 10.75 - XS
    prisma(RC, [(-6.35, 0.2), (-1.35, 0.2), (-1.35, 1.70), (-2.6, 1.66), (-4.2, 1.60), (-6.35, 1.53)], a, b)
    concio(RC, [(-1.42, 0.2), (-0.92, 0.2), (-0.92, 1.77), (-1.42, 1.74)], a - 0.04, b + 0.08)
    kit.frame[:] = prima
    box(CR, 10.46, 10.62, 0.2, 0.93, -0.05, 0.95)
    # buche delle palme nel marciapiede
    for x in BUCHE:
        z = via(x, 8.25)
        anello_ = [(x - 0.55, 7.70), (x - 0.55, 8.80), (x + 0.55, 8.80), (x + 0.55, 7.70)]
        lastra(CR, anello_, z - 0.2, z + 0.012)
        lastra(TE, [(x - 0.43, 7.82), (x - 0.43, 8.68), (x + 0.43, 8.68), (x + 0.43, 7.82)], z - 0.2, z + 0.020)
    # arbusti dalle foglie rosse
    r = random.Random(11)
    for k in range(32):
        x, d = -3.55 + 0.42 * (k % 4) + r.uniform(-0.1, 0.1), 2.62 + 0.50 * (k // 4) + r.uniform(-0.15, 0.15)
        h = r.uniform(0.17, 0.26)
        lathe(VE, x, d, 0.43, [(0.0, h * 0.6), (h * 0.6, h * 0.95), (h * 1.1, h * 0.7), (h * 1.45, h * 0.15)], seg=6)
        for _ in range(40):
            a, b = r.uniform(0, 6.28), r.uniform(0.0, 1.35)
            c = [h * 1.12 * math.cos(a) * math.cos(b), h * 0.60 + h * 1.12 * math.sin(b), h * 1.12 * math.sin(a) * math.cos(b)]
            g, l = r.uniform(0, 6.28), r.uniform(0.028, 0.050)
            p = [(x + c[0] + l * math.cos(g + e) * q, 0.43 + c[1] + r.uniform(-0.3, 1.0) * l * q, d + c[2] + l * math.sin(g + e) * q) for e, q in ((0, 1.7), (2.2, 0.8), (4.1, 0.8))]
            kit.add(AR if r.random() < 0.62 else VE, [kit.P(*u) for u in p] + [kit.P(x + c[0] * 0.86, 0.43 + c[1] * 0.92, d + c[2] * 0.86)], [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]])
    # erba rada nell'aiuola grande
    for k in range(60):
        x, d = r.uniform(3.0, 10.2), r.uniform(0.4, 6.4)
        z = 0.45 + 0.03 * math.sin(x * 1.7 + d)
        for e in range(3):
            a = r.uniform(0, 6.28)
            tube(GR, (x, z - 0.02, d), (x + 0.10 * math.cos(a), z + r.uniform(0.10, 0.22), d + 0.10 * math.sin(a)), 0.022, 0.002, 3)
    ringhiere()
    # bacheca turistica e lapidi
    prima = volto(13.05, 0.80, 0.30)
    z = via(13.05, 0.80)
    tube(FE, (0.0, z - 0.2, 0.0), (0.0, z + 1.05, 0.0), 0.045, 0.035, 8)
    box(FE, -0.28, 0.28, z + 1.0, z + 2.14, -0.045, 0.045)
    box(LA, -0.235, 0.235, z + 1.05, z + 2.09, 0.03, 0.051)
    for k in range(7):
        box(LT, -0.18, 0.18 - 0.06 * (k % 3), z + 1.20 + 0.11 * k, z + 1.23 + 0.11 * k, 0.051, 0.0525)
    kit.frame[:] = prima
    box(LA, 2.43, 2.83, 2.20, 2.50, 0.0, 0.025)
    kit.inscription("SANTE MESSE", 2.47, 2.79, 2.42, 0.035, 0.0265, LT, 3)
    for k in range(3):
        box(LT, 2.50, 2.76 - 0.05 * (k % 2), 2.25 + 0.045 * k, 2.262 + 0.045 * k, 0.025, 0.0262)
    box(LA, 4.25, 5.30, 2.90, 3.34, 0.0, 0.025)
    for t, z, h in (("CHIESA PARROCCHIALE", 3.255, 0.055), ("SAN BIAGIO V.M.", 3.13, 0.085), ("ABBAZIA DI S. CATERINA NOVELLA", 3.0, 0.045)):
        kit.inscription(t, 4.32, 5.23, z, h, 0.0265, LT, 3)


def corrimano(p):
    """tubo bianco su paletti: p = [(x, z del piede, d, z della cima)]."""
    r = 0.024
    for (xa, _, da, za), (xb, _, db, zb) in zip(p, p[1:]):
        tube(BI, (xa, za, da), (xb, zb, db), r, r, 7)
    for x, z, d, c in p:
        tube(BI, (x, z - 0.1, d), (x, c, d), r, r, 7)
        kit.ball(BI, x, c, d, r * 1.02, 7)


def ringhiere():
    corrimano([(-1.20, 1.10, 6.90, 1.93), (-1.26, scende(5.0), 5.0, 1.38), (-1.33, 0.42, 3.27, 0.93)])
    corrimano([(1.60, 1.10, 7.02, 1.93), (1.50, scende(4.75), 4.75, 1.27), (1.40, scende(3.25), 3.25, 0.88)])
    corrimano([(-5.40, 0.79, 3.82, 1.66), (-5.28, 0.79, 1.87, 1.38), (-3.65, 0.40, 1.86, 1.15), (-1.77, 0.42, 1.90, 0.94)])


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        a, b = OP - VANO, OP + VANO
        for x0, x1 in ((-W, a), (b, XS)):
            box(ML, x0, x1, -1.5, 9.9, -1.2, 0.0)
        box(ML, a, b, ZV, 9.9, -1.2, 0.05)
        box(PO, a, b, -0.5, ZV, -1.0, -0.20)
        for s in LAT:
            box(LE, *tra(1, OP + s * VANO, OP + s * 2.42), -0.5, 7.0, -0.1, 0.52)
        box(CO, OP - 2.6, OP + 2.6, 6.6, 7.05, -0.1, 0.70)
        prisma(CO, [(OP - 2.6, 7.0), (OP + 2.6, 7.0), (OP, 8.45)], -0.1, 0.40)
        box(CP, -W, W, 9.0, 18.2, FONDO, 0.0)
        box(CO, -W - 0.3, W + 0.3, 17.6, 18.2, FONDO - 0.3, 0.32)
        box(CO, OW - 2.4, OW + 2.4, 11.4, 12.1, -0.1, 0.45)
        box(CO, OW - 2.4, OW + 2.4, 15.6, 17.0, -0.1, 0.50)
        box(ML, W, XS, 9.0, 11.3, -2.3, 0.2)
        box(ML, -W, XS, -2.4, 10.1, -34.86, -0.9)
        box(ML, 8.6, XS + 0.13, -1.5, 1.45, -2.4, 0.13)
        box(ML, 8.6, XS + 0.10, -2.4, 1.45, -34.86, -2.3)
        lastra(CC, attorno(0.36)[:4], -2.0, 18.5)
        lastra(CC, attorno(0.30)[:4], 18.0, 19.6)
        lastra(CC, attorno()[:4], 19.0, 32.9)
        lastra(IG, [(-15.05, -45.4), (-15.05, -8.1), (W, -8.1), (W, -45.4)], -2.4, 6.45)
        box(ML, -W, W, -2.4, 10.0, FONDO, -34.0)
        for q, z in (([(-13.95, -55.6), (-13.95, -46.4), (-5.25, -46.4), (-5.25, -55.6)], 3.3), ([(-23.3, -50.5), (-23.3, -45.5), (-13.9, -45.5), (-13.9, -50.5)], 3.0), ([(6.0, -45.9), (6.0, -42.0), (11.55, -42.0), (11.55, -44.95), (6.8, -46.4)], 4.7)):
            lastra(IG, q, -3.4, z)
        box(IN, -12.4, -W, -0.9, 9.75, -8.2, -0.42)
        box(IG, -12.75, -W, -0.9, 6.65, -8.2, -0.12)
        lastra(IN, [(-18.9, -8.2), (-18.9, 8.42), (XA, 8.42), (XA, -8.2)], -0.6, 7.0)
        lastra(IN, [(-13.5, 6.45), (-13.5, 8.55), (-11.95, 8.55), (-11.95, 6.45)], -0.6, 7.0)
        box(IN, -13.3, -12.1, 6.65, 7.0, -0.1, 8.7)
        pavimenti(3.2)
        for x0, x1, d0, d1, z in ((-3.90, -1.88, 2.20, 6.95, 0.56), (-1.47, -1.00, 6.56, 7.52, 1.18), (1.38, 1.85, 6.62, 7.60, 1.18), (10.44, 10.80, 0.92, 6.35, 1.65), (10.46, 10.62, -0.05, 0.95, 0.93)):
            box(CR, x0, x1, 0.0, z, d0, d1)
        for p in ([(-1.20, 6.90), (-1.33, 3.27)], [(1.60, 7.02), (1.40, 3.25)], [(-5.40, 3.82), (-5.28, 1.87)], [(-5.28, 1.87), (-1.77, 1.90)]):
            (xa, da), (xb, db) = p
            L = math.dist(*p)
            nx, nd = (db - da) / L * 0.03, -(xb - xa) / L * 0.03
            lastra(BI, [(xa + nx, da + nd), (xb + nx, db + nd), (xb - nx, db - nd), (xa - nx, da - nd)], 0.0, 1.75)
        box(FE, 12.9, 13.2, 0.5, 3.0, 0.65, 0.95)
        prima = volto(XS, 0, math.pi / 2)
        for k in range(5):
            z = 1.16 - 0.24 * k
            box(CR, 20.55 - 1.35 - 0.22 * k, 20.55 + 1.35 + 0.22 * k, -2.4, z, -0.2, 0.42 + 0.30 * k)
        kit.frame[:] = prima
    solo_urto(f)


# ---- texture -----------------------------------------------------------------------------------------------------------------------
def carparo(nome, seme, corsi, tinte, malta, forte=0.10, n=256):
    """muro di blocchi irregolari di carparo coi giunti chiari: ogni blocco ha la sua tinta, dal bruno al rosa."""
    rng = np.random.default_rng(seme)
    base = np.array(kit.COLORS[nome])
    t = np.zeros((n, n, 3))
    bordi = np.round(np.linspace(0, n, corsi + 1)).astype(int)
    fuga = np.zeros((n, n), bool)
    for a, b in zip(bordi, bordi[1:]):
        x = int(rng.integers(0, 20))
        inizio = x
        while x < n + inizio - 6:
            w = int(rng.integers(17, 34))
            w = n + inizio - x if n + inizio - x - w < 14 else w
            c = base * (1 + rng.uniform(-forte, forte * 0.8)) * (1 + rng.uniform(-0.5, 1.0) * np.array(tinte))
            ii = np.arange(x, x + w) % n
            t[np.ix_(np.arange(a, b), ii)] = c
            fuga[a:b, ii[0]] = True
            x += w
        fuga[a, :] = True
    buchi = np.clip(nuvole(rng, n, 64) - 0.42, 0, 1)
    t *= (1 + 0.045 * nuvole(rng, n, 32) + 0.05 * nuvole(rng, n, 8) - 0.55 * buchi + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    t[fuga] = np.array(malta) * (1 + rng.uniform(-0.08, 0.05, (int(fuga.sum()), 1)))
    return salva(nome, np.clip(t, 0, 1), FILE)


def morbida(rng, n, c):
    """nuvole larghe senza quadretti."""
    m = nuvole(rng, n, c)
    for asse_ in (0, 1):
        for _ in range(3):
            m = sum(np.roll(m, k, asse_) for k in range(-(n // c // 3), n // c // 3 + 1)) / (2 * (n // c // 3) + 1)
    return m / max(1e-6, np.abs(m).max())


def liscio(nome, seme, corsi, forte, giunto, n=256):
    """conci grandi e lisci, di tinte vicine, coi giunti appena segnati e chiazze sfumate."""
    rng = np.random.default_rng(seme)
    t = np.ones((n, n))
    fuga = np.zeros((n, n))
    bordi = np.round(np.linspace(0, n, corsi + 1)).astype(int)
    for a, b in zip(bordi, bordi[1:]):
        x = x0 = int(rng.integers(0, 40))
        while x < n + x0 - 6:
            w = int(rng.integers(36, 74))
            w = n + x0 - x if n + x0 - x - w < 28 else w
            t[np.ix_(np.arange(a, b), np.arange(x, x + w) % n)] *= 1 + rng.uniform(-forte, forte * 0.6)
            fuga[a:b, x % n] = 1
            x += w
        fuga[a, :] = 1
    t *= 1 + 0.045 * morbida(rng, n, 4) + 0.035 * morbida(rng, n, 16) + rng.uniform(-0.018, 0.018, (n, n))
    punti = rng.random((n, n)) > 0.994
    t = t * (1 - giunto * fuga * rng.uniform(0.3, 1.0, (n, n))) * np.where(punti, 0.88, 1.0)
    calda = 0.020 * morbida(rng, n, 8)
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None] * (1 + calda[..., None] * np.array((1.0, -0.2, -1.6))), 0, 1), FILE)


def intonaco(nome, seme, forza, n=256):
    """intonaco con chiazze larghe, sfumate."""
    rng = np.random.default_rng(seme)
    t = 1 + forza * morbida(rng, n, 4) + forza * 0.8 * morbida(rng, n, 8) + forza * 0.5 * nuvole(rng, n, 32) + rng.uniform(-0.02, 0.02, (n, n))
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


def ammuffito(nome, seme, fasce, corsi=0.0, n=256, scuro=(0.20, 0.185, 0.165)):
    """intonaco con la muffa nera colata dall'alto. fasce = [(da, a, cima, fondo, forza)] in metri del modello (x, o -5-d sui fianchi; z)."""
    rng, lato = np.random.default_rng(seme), kit.TILE[nome]
    def sfuma(t, k, asse):
        for _ in range(3):
            t = sum(np.roll(t, i, asse) for i in range(-k, k + 1)) / (2 * k + 1)
        return t
    def livella(t):                                       # da rumore a valori uniformi fra 0 e 1
        q = np.empty(n * n)
        q[np.argsort(t.ravel())] = np.linspace(0, 1, n * n)
        return q.reshape(n, n)
    colate = livella(0.75 * livella(sfuma(sfuma(rng.normal(size=(n, n)), 9, 0), 1, 1)) + 0.55 * livella(sfuma(sfuma(rng.normal(size=(n, n)), 3, 0), 1, 1)) + 0.5 * livella(sfuma(sfuma(rng.normal(size=(n, n)), 30, 0), 2, 1)))
    z = (np.arange(n) + 0.5) / n * lato + GIU            # riga 0 in basso
    u = (np.arange(n) + 0.5) / n * lato
    quanto = np.zeros((n, n))
    for a, b, alto, basso, forza in fasce:
        for giro in range(-5, 6):
            x = u + giro * lato
            orlo = np.clip(np.minimum(x - a, b - x) / max(0.06, 0.18 * (b - a)), 0, 1)
            giu = np.clip((z - basso) / (alto - basso), 0, 1) ** 0.65 * (z < alto + 0.3)
            quanto = np.maximum(quanto, forza * orlo[None, :] * giu[:, None])
    grana = livella(sfuma(rng.normal(size=(n, n)), 1, 0))
    nero = np.clip((quanto - (1 - colate)) / 0.50 + 0.42 + 0.30 * (grana - 0.5), 0, 1) ** 1.3 * np.clip(quanto * 9, 0, 1) * (0.62 + 0.30 * grana)
    t = 1 + 0.07 * morbida(rng, n, 4) + 0.06 * morbida(rng, n, 8) + 0.04 * nuvole(rng, n, 32) + rng.uniform(-0.02, 0.02, (n, n))
    if corsi:
        t *= np.where((z % corsi)[:, None] < lato / n * 1.2, 0.93, 1.0)
    base = np.array(kit.COLORS[nome]) * (t * (1 - 0.13 * np.clip(quanto * 1.5, 0, 1)))[..., None]
    base = base * (1 + 0.05 * morbida(rng, n, 8)[..., None] * np.array((1.0, 0.0, -1.4)))
    return salva(nome, np.clip(base * (1 - nero[..., None]) + np.array(scuro) * nero[..., None], 0, 1), FILE)


def mattonelle(nome, n=128):
    """mattonelle rosse a esagono (larghe 32 cm), col bordo piu' rosso dove la vernice resiste: sei file sfalsate su 1,6 m."""
    rng = np.random.default_rng(4)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    best = np.full((n, n), 9.0)
    chi = np.zeros((n, n), int)
    for c in range(6):
        for r in range(5):
            dx = np.abs((x - (c + 0.5) / 6 + 0.5) % 1 - 0.5) * 9          # in raggi dell'esagono
            dy = np.abs((y - (r + 0.5 * (c % 2)) / 5 + 0.5) % 1 - 0.5) * 10
            q = np.maximum(dy, dx + dy * 0.5)
            chi = np.where(q < best, r * 6 + c, chi)
            best = np.minimum(best, q)
    toni = 1 + rng.uniform(-0.08, 0.08, 40)[chi]
    base = np.array(kit.COLORS[nome])
    rosso = np.clip((best - 0.60) * 3.0, 0, 1) * np.clip(0.5 + 1.2 * morbida(rng, n, 8), 0, 1)
    t = base * (toni * (1 + 0.05 * morbida(rng, n, 16) + rng.uniform(-0.03, 0.03, (n, n))))[..., None]
    t = t * (1 - 0.6 * rosso[..., None]) + np.array((0.60, 0.33, 0.31)) * 0.6 * rosso[..., None]
    t = np.where((best > 0.95)[..., None], t * 0.78, t)
    return salva(nome, np.clip(t, 0, 1), FILE)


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
            print("pezzo", n[:12], sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 2500})
            prec[0] = tot
    muri(); conta("muri()")
    macchie(); conta("macchie()")
    navata(); conta("navata()")
    destra(D); conta("destra(D)")
    mensola(D, -4.20, -2.58, 5.85, 6.20); conta("mensola(D, -4.20, -2.58, 5.85, 6.20)")
    mensola(D, 4.05, 5.80, 5.72, 6.06); conta("mensola(D, 4.05, 5.80, 5.72, 6.06)")
    mensola(D, 12.10, 13.72, 5.78, 6.12); conta("mensola(D, 12.10, 13.72, 5.78, 6.12)")
    basamento([(-7.0, 0.0), (OP - 2.4, 0.0)]); conta("basamento([(-7.0, 0.0), (OP - 2.4, 0.0)])")
    basamento([(OP + 2.4, 0.0), (8.75, 0.0)]); conta("basamento([(OP + 2.4, 0.0), (8.75, 0.0)])")
    porta(); conta("porta()")
    portale(D); conta("portale(D)")
    finestrone(D); conta("finestrone(D)")
    campanile(D); conta("campanile(D)")
    sinistra(D); conta("sinistra(D)")
    dietro(); conta("dietro()")
    sagrato(D); conta("sagrato(D)")
    masse(); conta("masse()")
    fermi = (MF, MA, MP, CP, ML, MT, CC, CO, LE, IN, IG, TG, PR, CE, CR, TE, VT, ZO, SP, RC, RS, RM, NI, PO, PI, BU, PL)
    leggeri = (ZO, PO, RC, RS)                             # questi da lontano si possono semplificare
    for i, m in enumerate(fermi):                          # un sassolino murato fa esistere anche i materiali usati solo da lontano
        box(m, -0.02 + 0.1 * i, 0.02 + 0.1 * i, 12.0, 12.04, -0.80, -0.76)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join(m for m in fermi if m not in leggeri)
    ob["lod1_via"] = ",".join((SF, SC, CF, SO, LT, FE, MU, MG, MC))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 9, 2.0), (-6, 9, 2.0), (5, 12, 2.0), (0, 20, 1.6), (-20, 14, 2.0), (14, 18, 1.8), (18, 0, 1.6), (18, -20, 1.0), (18, -36, 0.6), (0, 3, 1.6), (2.4, 2, 1.8), (-3, 2, 1.8), (-9, 4, 2.2), (0, 16, 14), (-8, 14, 12), (24, 8, 14), (28, -30, 12), (-26, -20, 5), (-20, -62, 4), (12, -62, 5), (0, 30, 34), (30, -38, 34), (-30, -38, 34), (8, -70, 34))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-3.6))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1619, {
        RM: r(0.10, 0.02), RC: r(0.16, 0.05), RS: r(0.24, 0.06), RR: r(0.14, 0.04), CO: r(0.07, 0.006), CF: r(0.05), SC: r(0.06), SF: r(0.05), SO: r(0.08), SP: r(0.22, 0.03),
        FO: r(0.07, 0.006), SN: r(0.24, 0.04), MC: r(0.12, 0.02), MU: r(0.30, 0.05), PE: ("conci", 128, 9, 4, 0.05, 0.90, 0.05), ZO: r(0.14, 0.02), MN: r(0.20, 0.03), MG: r(0.08, 0.01), PO: r(0.10, 0.008), PI: r(0.14, 0.01), FE: r(0.10, 0.004), CB: r(0.10, 0.0), NI: r(0.09, 0.012), PL: r(0.10, 0.006), TG: r(0.08, 0.01), BU: r(0.05, 0.0),
        CR: r(0.14, 0.015), TE: r(0.18, 0.04), BI: r(0.03, 0.0), AR: r(0.24, 0.06), VE: r(0.20, 0.04), LA: r(0.03, 0.0), LT: r(0.02, 0.0), FA: r(0.08, 0.0), LE: r(0.06, 0.004), GR: r(0.18, 0.03), CE: r(0.07, 0.012)})
    img[ML] = liscio(ML, 15, 9, 0.035, 0.10)
    img[CP] = carparo(CP, 16, 14, (0.02, -0.018, -0.045), (0.775, 0.695, 0.59))
    img[MT] = carparo(MT, 17, 13, (0.0, -0.01, -0.02), (0.72, 0.64, 0.53), 0.06)
    img[CC] = carparo(CC, 18, 16, (0.02, -0.02, -0.05), (0.75, 0.66, 0.55), 0.07)
    img[VT] = ferri(VT)
    img[IN], img[IG], img[PR] = intonaco(IN, 7, 0.05), intonaco(IG, 8, 0.09), mattonelle(PR)
    img[MF] = ammuffito(MF, 31, [(-12.75, -11.75, 6.5, 1.1, 0.80), (-7.95, -7.40, 6.5, 3.6, 0.95), (-11.9, -7.9, 6.5, 4.6, 0.42), (-9.7, -7.4, 4.35, 3.7, 0.75)], 0.46)
    img[MA] = ammuffito(MA, 32, [(-18.95, -13.6, 6.7, 2.8, 0.30), (-14.4, -13.3, 6.7, 1.6, 0.55), (-18.95, -12.2, 1.5, 0.6, 0.22), (-19.2, -12.8, 8.0, 6.95, 0.62)])
    img[MP] = ammuffito(MP, 33, [(-11.80, -11.40, 6.7, 0.6, 0.80), (-12.75, -11.85, 6.7, 1.3, 0.55), (-13.6, -13.1, 6.7, 1.0, 0.35)])
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
