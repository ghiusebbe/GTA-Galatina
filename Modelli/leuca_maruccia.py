"""
Villa Sorelle Maruccia (sulla carta: Villa Scipione Sangiovanni) a Santa Maria di Leuca, via Tommaso Fuortes (1878, ing. Giuseppe Ruggieri), com'è oggi:
torretta rossa a riquadri crema al centro, due portici ad arco col bugnato a fasce, terrazze con le tende, davanti l'aiuola alta con la gradinata.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_maruccia.blend --python Modelli/leuca_maruccia.py [-- bozza]
    blender -b Modelli/leuca_maruccia.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite insieme, pianta dalla carta e dalle ortofoto (Tools/sorgenti/leuca_maruccia/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dal mare), d verso il mare (0 = muro della torretta), z = 0 dove comincia
l'intonaco rosso, sopra lo zoccolo; GIU porta queste quote al terreno del gioco.
"""
import json
import math
import os
import sys

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import leuca_colosso as lco  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import leuca_sangiovanni as lsg  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from galatina_grazia import tra  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from leuca_daniele import lato, pavimento, piana  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, lastra, nastro, solido  # noqa: E402

ID = "leuca_maruccia"
N, FILE = "lmr_", "leuca_mr_"
LAT = (-1, 1)

RO, CR, AZ, ZO, IN, OC, PE, PS, BW, VT, NE, PO, GR, CP, CC, FE, FF, GN, VE, TE, TU, TR, CT, FO, FG, PV, GH, TA, LA = (N + n for n in (
    "rosso", "crema", "azzurro", "zoccolo", "interno", "ocra", "persiane", "stecche", "infissi", "vetri", "nero", "porte", "gradini", "carparo", "cimasa", "ferro", "ferro_fine",
    "ghisa", "lampada", "tenda", "tubi", "tenda_righe", "cotto", "foglie", "foglie_fine", "pavimento", "ghiaia", "terra", "lastrico"))
GEMELLI = {FF: FE}                                          # sparisce da lontano: lo sostituiscono figure piatte
kit.COLORS.update({
    RO: (0.720, 0.420, 0.360), CR: (0.870, 0.835, 0.735), AZ: (0.560, 0.670, 0.820), ZO: (0.590, 0.575, 0.525), IN: (0.830, 0.810, 0.740), OC: (0.820, 0.725, 0.540),
    PE: (0.045, 0.125, 0.100), PS: (0.036, 0.105, 0.085), BW: (0.800, 0.850, 0.890), VT: (0.130, 0.165, 0.190), NE: (0.030, 0.030, 0.032), PO: (0.075, 0.085, 0.080),
    GR: (0.500, 0.500, 0.455), CP: (0.560, 0.530, 0.445), CC: (0.640, 0.600, 0.510), FE: (0.060, 0.070, 0.075), GN: (0.055, 0.150, 0.120), VE: (0.760, 0.760, 0.690),
    TE: (0.800, 0.560, 0.330), TU: (0.500, 0.560, 0.600), TR: (0.560, 0.330, 0.300), CT: (0.560, 0.300, 0.200), FO: (0.105, 0.175, 0.065), FG: (0.165, 0.260, 0.090),
    PV: (0.600, 0.570, 0.500), GH: (0.640, 0.605, 0.530), TA: (0.290, 0.225, 0.150), LA: (0.800, 0.800, 0.785)})
kit.TILE.update({RO: 4.5, CR: 3.0, AZ: 1.0, ZO: 2.6, IN: 3.0, OC: 2.0, PE: 1.0, PS: 0.80, BW: 1.0, VT: 1.0, NE: 1.0, PO: 1.0, GR: 1.8, CP: 2.4, CC: 1.6, FE: 1.0, GN: 1.0, VE: 1.0, TE: 1.6, TU: 1.0,
                 TR: 0.5, CT: 1.0, FO: 0.7, FG: 0.7, PV: 2.6, GH: 3.0, TA: 2.0, LA: 4.0})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-6.8, -5.0), (6.8, -5.0)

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


GIU = -0.11                                                 # differenza fra le quote delle foto e il terreno nel punto del luogo


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


def terra(x, d):
    """quota del terreno del gioco, nelle misure delle foto."""
    return _suolo(x, d) + GIU


def _prepara():
    """gli altri modelli importati portano le loro quote e i loro materiali: qui valgono questi."""
    kit.P = _punto
    gbt.FILE = ldn.FILE = lco.FILE = lsg.FILE = FILE
    lco.PS, lco.PE = PS, PE
    lsg.CT, lsg.FO, lsg.FG, lsg.FI, lsg.BI, lsg.BF, lsg.terra = CT, FO, FG, FG, CP, CC, terra


_prepara()

# ---- misure --------------------------------------------------------------------------------------------------------------------------------
W, H, DB = 6.74, 2.66, -12.60                               # mezza larghezza, mezza torretta, retro
F, P = -0.25, -2.77                                         # filo dei portici, filo delle ali al primo piano
FONDO = -1.6
FASCE = [3.63 - 0.523 * k for k in range(7)]                # cima delle fasce crema del piano terra
HB, SB = 0.115, 0.058                                       # altezza e sporgenza delle fasce
XC, RA, ZI = 4.66, 1.165, 2.39                              # arco dei portici: centro, raggio, imposta
XI, XO = XC - RA, XC + RA
ZT = 4.42                                                   # pavimento delle terrazze
ZQ = 0.05                                                   # pavimento dei portici
MO, HW = 0.882, 0.340                                       # passo delle campate della torretta, mezza larghezza dei riquadri
DT = -3.30                                                  # retro della torretta
PIANTA = [(0.0, DB), (-W, DB), (-W, F), (-H, F), (-H, 0.0), (H, 0.0), (H, F), (W, F), (W, DB), (0.0, DB)]
TORRE = [(0.0, DT), (-H, DT), (-H, 0.0), (H, 0.0), (H, DT), (0.0, DT)]
ALI = [[(0.0, DB), (-W, DB), (-W, P), (-H, P)], [(H, P), (W, P), (W, DB), (0.0, DB)]]
FIN_B, WB, B0, B1 = (-4.70, -7.70, -10.70), 0.46, 1.15, 2.62    # finestre basse dei fianchi (stimate)
FIN_A, WA, A0, A1 = (-4.60, -7.65, -10.70), 0.52, 5.45, 7.07    # finestre alte dei fianchi (stimate)
FIN_R = (-4.50, 0.0, 4.50)                                  # finestre del retro (stimate)


def riquadro(x0, x1, z0, z1, b=0.078, fondo=-0.032):
    """bordo crema incavato attorno a uno specchio rosso: rende il foro da togliere al muro."""
    box(CR, x0 - 0.01, x1 + 0.01, z0 - 0.01, z1 + 0.01, fondo - 0.05, fondo)
    if x1 - x0 > 2.5 * b:
        box(RO, x0 + b, x1 - b, z0 + b, z1 - b, fondo - 0.02, 0.0)
    return rett(x0, x1, z0, z1), fondo - 0.02


# ---- torretta ------------------------------------------------------------------------------------------------------------------------------
CORNICE = [(0.0, 9.88), (0.10, 9.895), (0.165, 9.93), (0.200, 9.935), (0.235, 9.965), (0.265, 10.02), (0.270, 10.08), (0.0, 10.085)]


def capitello(x, w=0.105, giro=False):
    """capitello di lesena: collarino e due lastre che crescono."""
    for z0, z1, o, s in ((8.29, 8.32, 0.018, 0.018), (8.37, 8.42, 0.018, 0.022), (8.42, 8.47, 0.040, 0.045), (8.47, 8.545, 0.060, 0.065)):
        box(RO, x - w - o, x + w + o, z0, z1, -0.03, s)


def infisso(c, w, z0, z1, d, mezzo=True):
    """finestra chiara col vetro scuro."""
    box(VT, c - w, c + w, z0, z1, d - 0.05, d - 0.02)
    for a, b, e, f in ((c - w, c - w + 0.075, z0, z1), (c + w - 0.075, c + w, z0, z1), (c - w, c + w, z0, z0 + 0.075), (c - w, c + w, z1 - 0.075, z1)):
        box(BW, a, b, e, f, d - 0.05, d + 0.015)


def torretta():
    fori = []
    for i in range(-2, 3):
        c = i * MO
        fori.append(riquadro(c - HW, c + HW, 4.65, 5.07))
        fori.append(riquadro(c - HW, c + HW, 7.50, 8.37))
        fori.append(riquadro(c - HW, c + HW, 8.925, 9.34))
        if i % 2:
            fori.append(riquadro(c - HW, c + HW, 5.42, 7.30))
        else:
            fori.append((rett(c - HW, c + HW, 5.46, 6.92), -0.17))
            infisso(c, HW, 5.46, 6.80, -0.12)
            box(CR, c - HW - 0.04, c + HW + 0.04, 5.405, 5.46, -0.05, 0.055)
    for s in LAT:
        for z0, z1 in ((4.57, 5.07), (5.43, 7.30), (7.49, 8.28), (8.925, 9.36)):
            fori.append(riquadro(*tra(s, 2.32, 2.43), z0, z1))
    solido(RO, rett(-H, H, 4.30, 9.95), fori, -0.42, 0.0)
    for x in [i * MO + MO / 2 for i in range(-2, 2)] + [s * v for s in LAT for v in (2.215, 2.545)]:
        capitello(x)
    for s in LAT:                                           # fianchi sopra le terrazze: nessuna foto li mostra
        with lato(*(((-H, DT), (-H, 0.0)) if s < 0 else ((H, 0.0), (H, DT)))) as m:
            u = lambda t: t - m if s > 0 else m - t         # distanza dalla facciata
            c = lambda a, b: tuple(sorted((u(a), u(b))))
            fo = [riquadro(*c(0.23, 0.34), z0, z1) for z0, z1 in ((5.43, 7.30), (7.49, 8.28), (8.925, 9.36))]
            for a, b in ((0.58, 1.46), (1.78, 2.66)):
                fo += [riquadro(*c(a, b), z0, z1) for z0, z1 in ((5.42, 7.30), (7.50, 8.37), (8.925, 9.34))]
            solido(RO, rett(-m, m, 4.30, 9.95), fo, -0.42, 0.0)
            for t in (0.115, 0.455, 1.62, 2.82):
                capitello(u(t))
    with lato((H, DT), (-H, DT)) as m:                      # spunta dal tetto delle ali
        box(RO, -m, m, 8.50, 9.95, -0.3, 0.0)
    corsa(RO, TORRE, [(0.0, 5.145), (0.045, 5.16), (0.045, 5.31), (0.020, 5.325), (0.020, 5.395), (0.0, 5.41)], -0.2)
    corsa(CR, TORRE, [(0.0, 8.425), (0.012, 8.43), (0.012, 8.70), (0.0, 8.715)], -0.2)
    corsa(CR, TORRE, [(0.0, 9.515), (0.030, 9.525), (0.040, 9.745), (0.0, 9.76)], -0.2)
    corsa(RO, TORRE, CORNICE, -0.35)
    for x in [i * MO + MO / 2 for i in range(-3, 3)]:       # mensoline sotto il cornicione
        box(RO, x - 0.105, x + 0.105, 9.80, 9.90, -0.05, 0.19)
        box(RO, x - 0.090, x + 0.090, 9.765, 9.80, -0.05, 0.10)
    for s in LAT:
        for d in (-0.44, -1.32, -2.20, -3.08):
            box(RO, *tra(s, H - 0.05, H + 0.19), 9.80, 9.90, d - 0.105, d + 0.105)
    attico(0.0, 0.53, 1.64, H - 0.03, H - 0.03, 10.08, 10.59, 11.21, (10.30, 10.385), 0.12, True)
    corsa(CR, [(H - 0.12, 0.0), (H - 0.12, DT + 0.12), (-H + 0.12, DT + 0.12), (-H + 0.12, 0.0)], [(0.0, 10.05), (0.0, 10.40), (0.03, 10.41), (0.03, 10.46), (0.0, 10.47)], -0.18)
    lastra(LA, [(-H + 0.1, DT + 0.1), (H - 0.1, DT + 0.1), (H - 0.1, 0.0), (-H + 0.1, 0.0)], 9.90, 10.12)


def attico(c, a, b, e0, e1, z0, zs, zt, rosso, d, occhio=False, dietro=-0.24):
    """frontone a schiena d'asino: fasce rosse e crema parallele al profilo. e0, e1 = quanto arriva a sinistra e a destra del centro."""
    def profilo(o=0.0):
        """linea alta, da sinistra a destra, abbassata di o."""
        m = [(a, 1.0), (a + 0.10 * (b - a), 0.93), (a + 0.84 * (b - a), 0.10), (b - 0.02, 0.012), (b + 0.10, 0.0)]
        dx = [(q, zs + (zt - zs) * k - o) for q, k in m if q < e1] + [(e1, zs - o)]
        sx = [(q, zs + (zt - zs) * k - o) for q, k in m if q < e0] + [(e0, zs - o)]
        return [(c - q, z) for q, z in sx[::-1]] + [(c + q, z) for q, z in dx]
    fori = []
    if occhio:                                              # apertura a lente, si vede il cielo
        r = lambda n, w, h, g: [(c - w + 2 * w * k / n, g + h * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]
        fori = [(r(10, 0.70, 0.30, 10.45), None)]
    p = profilo(0.02)
    solido(CR, [(c - e0, z0), (c + e1, z0)] + p[::-1], fori, d + dietro, d)
    kit.prism(RO, profilo(0.135)[::-1] + profilo(), d + dietro - 0.03, d + 0.055)
    alto = profilo(0.24)                                    # seconda fascia: solo sulla gobba, poi si perde in quella diritta
    basso = profilo(0.34)
    n = [k for k, (x, z) in enumerate(alto) if abs(x - c) < b - 0.12]
    kit.prism(RO, [basso[k] for k in n[::-1]] + [alto[k] for k in n], d - 0.05, d + 0.014)
    for s in LAT:                                           # raccordo dei due capi con la fascia diritta
        k = n[-1] if s > 0 else n[0]
        q = c + s * (b - 0.02)
        v = [basso[k], (q, rosso[0]), (q, rosso[1]), alto[k]]
        kit.prism(RO, v if s > 0 else v[::-1], d - 0.05, d + 0.013)
    box(RO, c - e0, c + e1, *rosso, d - 0.05, d + 0.012)


# ---- piano terra ----------------------------------------------------------------------------------------------------------------------------
def fascia(pl, k, mat=None):
    z = FASCE[k]
    corsa(mat or CR, pl, [(0.0, z - HB), (SB, z - HB + 0.008), (SB, z - 0.008), (0.0, z)], -0.12)


def tratti(p, q, vuoti):
    """pezzi di una linea in pianta p -> q saltando i vuoti (distanze da p)."""
    l = math.dist(p, q)
    t = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
    a, out = 0.0, []
    for v0, v1 in sorted(vuoti) + [(l, l)]:
        if v0 - a > 0.05:
            out.append([(p[0] + t[0] * u, p[1] + t[1] * u) for u in (a, v0)])
        a = v1
    return out


def giro(pl, vuoti):
    """linea spezzata interrotta dai vuoti: vuoti = {indice del lato: [(da, a)]}. Tiene uniti i pezzi agli angoli."""
    out, corrente = [], []
    for i, (p, q) in enumerate(zip(pl, pl[1:])):
        for pezzo in tratti(p, q, vuoti.get(i, [])):
            if corrente and math.dist(corrente[-1], pezzo[0]) < 1e-6:
                corrente.append(pezzo[1])
            else:
                if corrente:
                    out.append(corrente)
                corrente = list(pezzo)
    return out + [corrente]


def arco(r, z0, n=16, c=0.0):
    """vano ad arco tondo: mezza luce r, imposta ZI."""
    return [(c - r, z0), (c + r, z0)] + [(c + r * math.cos(math.pi * k / n), ZI + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def ribassato(w, z0, zi, zt, n=8):
    return [(-w, z0), (w, z0)] + [(w * math.cos(math.pi * k / n), zi + (zt - zi) * math.sin(math.pi * k / n)) for k in range(n + 1)]


def bugne():
    """fasce crema del bugnato, interrotte da porta, archi e finestre; attorno agli archi si piegano a raggiera."""
    b = F - 0.41
    for k, z in enumerate(FASCE):
        if k < 2:                                           # passano davanti fino all'arco
            a = XC - (1.10 if k == 0 else 1.29)
            fascia([(-a, F), (-H, F), (-H, 0.0), (H, 0.0), (H, F), (a, F)], k)
            est = XC + (1.10 if k == 0 else 1.29)
        else:
            i = 1.01 if z < 2.56 else 1.09
            fascia([(i, 0.0), (H, 0.0), (H, F), (XI, F), (XI, b)], k)
            fascia([(-XI, b), (-XI, F), (-H, F), (-H, 0.0), (-i, 0.0)], k)
            est = None
        # pilastro esterno, fianchi e retro
        m = WB + 0.16
        v = [(F - q - m, F - q + m) for q in FIN_B] if B0 - 0.2 < z and z - HB < B1 + 0.2 else []      # distanza dallo spigolo davanti
        lungo = F - DB
        destro = [(est, F)] if est else [(XO, b), (XO, F)]
        sinistro = [(-est, F)] if est else [(-XO, F), (-XO, b)]
        porta = [(W - 0.72, W + 0.72)] if z - HB < 2.95 else []
        retro = porta + ([(W + s * 4.5 - m, W + s * 4.5 + m) for s in LAT] if v else [])
        # un giro solo: dal pilastro destro, attorno alla casa, al pilastro sinistro
        pl = destro + [(W, F), (W, DB), (-W, DB), (-W, F)] + sinistro
        j = len(destro)
        vuoti = {j: v, j + 1: retro, j + 2: [(lungo - q, lungo - p) for p, q in v]}
        for t in giro(pl, vuoti):
            fascia(t, k)
    # raggiera
    z = lambda x: ZI + math.sqrt(max(0.0, RA * RA - x * x))
    e0, e1 = FASCE[0], FASCE[1]
    for c in (-XC, XC):
        for s in LAT:
            pezzi = ([(0.61, 4.03), (0.41, z(0.41) - 0.01), (0.53, z(0.53) - 0.01), (0.735, 4.03)], [(1.04, e0), (0.775, z(0.775) - 0.01), (0.89, z(0.89) - 0.01), (1.11, e0 - HB), (1.11, e0)],
                     [(1.24, e1), (1.035, z(1.035) - 0.01), (1.10, z(1.10) - 0.03), (1.30, e1 - HB), (1.30, e1)])
            for p in pezzi:
                q = [(c + s * x, w) for x, w in p]
                kit.prism(CR, q if s > 0 else q[::-1], F - 0.10, F + SB)
            q = [(c + s * 0.095, 4.03), (c + s * 0.085, 3.50), (c + s * 0.175, 3.50), (c + s * 0.205, 4.03)]
            kit.prism(CR, q if s > 0 else q[::-1], F - 0.25, F + SB + 0.01)
        kit.prism(AZ, [(c - 0.085, 3.46), (c + 0.085, 3.46), (c + 0.100, 4.03), (c - 0.100, 4.03)], F - 0.25, F + 0.115)


MARCA = [(0.0, 3.995), (0.022, 4.00), (0.022, 4.125), (0.050, 4.165), (0.078, 4.195), (0.078, 4.262), (0.0, 4.28)]
LISTA = [(0.0, 4.345), (0.055, 4.380), (0.065, 4.390), (0.065, 4.440), (0.0, 4.455)]


def terreno_centro():
    """porta-finestra al centro con la grata, chiave a due conci sopra."""
    w = 0.66
    solido(RO, rett(-H, H, FONDO, 4.40), [(rett(-w, w, 0.0, 2.75), -0.28)], -0.60, 0.0)
    # mostra con le orecchie in alto
    for s in LAT:
        box(CR, *tra(s, w, 0.79), 0.0, 2.82, -0.05, 0.030)
        box(RO, *tra(s, 0.79, 0.85), 0.46, 2.88, -0.05, 0.022)
        box(CR, *tra(s, 0.85, 0.955), 0.46, 2.97, -0.05, 0.035)
        box(AZ, *tra(s, 0.955, 1.01), 0.46, 2.60, -0.05, 0.045)
        box(CR, *tra(s, 0.955, 1.045), 2.60, 3.05, -0.05, 0.035)
        box(AZ, *tra(s, 1.045, 1.10), 2.60, 3.06, -0.05, 0.048)
        box(CR, *tra(s, 0.79, 1.02), -0.02, 0.46, -0.05, 0.045)
        v = [(s * 0.05, 3.12), (s * 0.45, 3.12), (s * 0.53, 3.52), (s * 0.05, 3.52)]
        kit.prism(CR, v if s > 0 else v[::-1], -0.05, 0.050)
    box(CR, -0.79, 0.79, 2.75, 2.82, -0.05, 0.030), box(RO, -0.85, 0.85, 2.82, 2.88, -0.05, 0.022), box(CR, -1.045, 1.045, 2.88, 3.01, -0.05, 0.034), box(AZ, -1.10, 1.10, 3.01, 3.065, -0.05, 0.048)
    # infisso chiaro
    d = -0.17
    box(VT, -w, w, 0.0, 2.75, d - 0.08, d - 0.04)
    box(BW, -w, w, 2.58, 2.75, d - 0.05, d + 0.03)
    for a, b in ((-w, -w + 0.085), (-0.085, 0.085), (w - 0.085, w)):
        box(BW, a, b, 0.0, 2.60, d - 0.05, d + 0.02)
    for z in (0.0, 0.52, 1.36, 1.98):
        box(BW, -w, w, z, z + (0.09 if z < 0.6 else 0.03), d - 0.05, d + 0.012)
    box(BW, -w, w, 0.05, 0.55, d - 0.05, d - 0.01)
    # grata a rombi sopra, ringhierina di ghisa sotto
    d = -0.045
    for z in (0.985, 2.70):
        box(FE, -w, w, z, z + 0.03, d - 0.015, d + 0.015)
    for x in (-w + 0.01, w - 0.01):
        box(FE, x - 0.012, x + 0.012, 0.99, 2.72, d - 0.012, d + 0.012)
    p, h = 0.33, 1.70
    k = -h
    while k < 2 * w - 0.01:
        for s, e in ((1, 0.0), (-1, 0.012)):
            t0, t1 = max(0.0, k), min(2 * w, k + h * 0.60)
            if t1 - t0 > 0.05:
                nastro(FF, [(s * (t - w), 1.00 + (t - k) / 0.60) for t in (t0, t1)], 0.017, d - 0.008 + e, d + 0.004 + e)
        k += p * 0.60
    piana(FE, rett(-w, w, 1.0, 1.03), d), piana(FE, rett(-0.02, 0.02, 1.0, 2.7), d)
    d = 0.015
    for z, a in ((0.05, 0.03), (0.17, 0.018), (0.80, 0.018), (0.92, 0.035)):
        box(FE, -w + 0.01, w - 0.01, z, z + a, d - 0.015, d + 0.015)
    n = 13
    for k in range(n + 1):
        x = -w + 0.03 + (2 * w - 0.06) * k / n
        box(FF, x - 0.008, x + 0.008, 0.05, 0.94, d - 0.008, d + 0.008)
        if k < n:
            y = x + (w - 0.03) / n
            for z, r in ((0.12, 0.038), (0.50, 0.046), (0.865, 0.038)):
                nastro(FF, lsg.cerchio(y, z, r, 7), 0.012, d - 0.006, d + 0.006)
    piana(FE, rett(-w, w, 0.10, 0.20), d), piana(FE, rett(-w, w, 0.44, 0.52), d), piana(FE, rett(-w, w, 0.82, 0.92), d)


def portico(s):
    """portico ad arco: muro davanti, vano imbiancato, porta ad arco ribassato in fondo."""
    c = s * XC
    x0, x1 = tra(s, H, W)
    solido(RO, rett(x0, x1, FONDO, 4.40), [(arco(RA, ZQ - 0.02, c=c), None)], F - 0.41, F)
    a, b = tra(s, H + 0.05, W - 0.42)
    solido(IN, rett(a, b, FONDO + 0.8, ZT - 0.13), [(arco(1.32, ZQ - 0.01, 14, c), None)], P - 0.05, F - 0.40)
    box(PV, *tra(s, H + 0.1, W - 0.4), FONDO + 0.8, ZQ, P - 0.1, F - 0.41)
    box(PV, *tra(s, XI, XO), FONDO + 0.8, ZQ, F - 0.45, F + 0.02)
    g = s * 4.62
    with lato((g - 1.0, P), (g + 1.0, P)):
        solido(OC, rett(-1.7, 1.7, -0.3, 4.2), [(ribassato(0.92, ZQ - 0.01, 2.10, 2.46), -0.26)], -0.40, 0.03)
        w = 0.60
        kit.prism(CR, ribassato(w + 0.09, ZQ, 1.92, 2.12), -0.27, -0.235)
        kit.prism(NE, ribassato(w, ZQ, 1.90, 2.03), -0.27, -0.228)
        for q in LAT:                                       # battenti scuri
            box(PO, *tra(q, 0.012, w - 0.02), ZQ + 0.02, 1.88, -0.24, -0.205)
            for z0, z1 in ((0.20, 0.78), (0.92, 1.74)):
                box(PO, *tra(q, 0.10, w - 0.11), z0, z1, -0.21, -0.185)
    for k in range(4):                                      # gradini davanti all'arco (foto del 1891)
        z = ZQ - 0.16 * k
        box(GR, c - 0.72 - 0.10 * k, c + 0.72 + 0.10 * k, -1.4, z, F - 0.02, F + 0.34 + 0.29 * k)


def muri_bassi():
    """fianchi e retro del piano terra: stimati, col bugnato che continua."""
    m = WB
    for s in LAT:
        p, q = ((-W, DB), (-W, F)) if s < 0 else ((W, F), (W, DB))
        with lato(p, q) as h:
            u = lambda d: (h - (F - d)) if s < 0 else (-h + (F - d))
            solido(RO, rett(-h, h, FONDO, 4.40), [(rett(u(d) - m, u(d) + m, B0, B1), -0.16) for d in FIN_B], -0.42, 0.0)
            for d in FIN_B:
                mostra(u(d), m, B0, B1)
                box(PS, u(d) - m, u(d) + m, B0, B1, -0.17, -0.125)
                lco.chiusa(u(d), m, B0, B1, -0.125)
    with lato((W, DB), (-W, DB)) as h:
        fori = [(rett(x - m, x + m, B0, B1), -0.16) for x in (-4.5, 4.5)] + [(rett(-0.56, 0.56, 0.62, 2.80), -0.20)]
        solido(RO, rett(-h, h, FONDO, 4.40), fori, -0.42, 0.0)
        for x in (-4.5, 4.5):
            mostra(x, m, B0, B1)
            box(PS, x - m, x + m, B0, B1, -0.17, -0.125)
            lco.chiusa(x, m, B0, B1, -0.125)
        box(NE, -0.56, 0.56, 0.62, 2.80, -0.21, -0.17)
        for q in LAT:
            box(CR, *tra(q, 0.56, 0.72), 0.62, 2.96, -0.05, 0.070)
            box(PO, *tra(q, 0.01, 0.55), 0.64, 2.78, -0.18, -0.13)
            for z0, z1 in ((0.80, 1.45), (1.60, 2.62)):
                box(PO, *tra(q, 0.09, 0.47), z0, z1, -0.14, -0.110)
        box(CR, -0.56, 0.56, 2.80, 2.96, -0.05, 0.070)


def mostra(c, w, z0, z1, l=0.16, d=0.070):
    """cornice liscia di una finestra."""
    for s in LAT:
        box(CR, *sorted((c + s * w, c + s * (w + l))), z0 - 0.11, z1 + l, -0.05, d)
    box(CR, c - w, c + w, z1, z1 + l, -0.05, d)
    box(CR, c - w - l - 0.03, c + w + l + 0.03, z0 - 0.11, z0, -0.05, d + 0.03)
    spallette(c, w, z0, z1)


def spallette(c, w, z0, z1, d=-0.13):
    """fodera chiara dentro il vano."""
    for s in LAT:
        box(CR, *sorted((c + s * (w - 0.012), c + s * (w + 0.02))), z0, z1, d, -0.01)
    box(CR, c - w, c + w, z1 - 0.012, z1 + 0.02, d, -0.01)


def zoccolo():
    """zoccolo grigio, staccato davanti alle porte."""
    z = -0.02
    for a, b in ((-H - 0.02, H + 0.02),):
        box(ZO, a, b, FONDO, z, -0.3, 0.035)
    box(ZO, -0.80, 0.80, FONDO, 0.0, 0.0, 0.085)
    for s in LAT:
        box(ZO, *tra(s, H - 0.05, XI), FONDO, z, F - 0.35, F + 0.040)
        box(ZO, *tra(s, XO, W + 0.17), FONDO, z, F - 0.60, F + 0.045)
        box(ZO, *tra(s, W - 0.2, W + 0.045), FONDO, z, DB, F - 0.55)
    box(ZO, -W - 0.045, W + 0.045, FONDO, z, DB - 0.045, DB + 0.2)


# ---- terrazze e ali -------------------------------------------------------------------------------------------------------------------------
CORSI = [(4.40, 4.905), (4.990, 5.435), (5.518, 5.965), (6.048, 6.495), (6.578, 7.025), (7.108, 7.575), (7.658, 8.010)]   # corsi crema fra le righe rosse
XF, WF = 4.54, 0.52                                         # porta della terrazza


def terrazza(s):
    x0, x1 = tra(s, H, W)
    box(PV, *tra(s, H - 0.1, W - 0.1), ZT - 0.14, ZT, P - 0.05, F - 0.10)
    muro = [(rett(*tra(s, 2.76, 6.22), 4.565, 4.985), -0.052), (rett(*tra(s, 6.44, 6.575), 4.60, 5.02), -0.052)]
    solido(RO, rett(x0, x1, 4.30, 5.20), [(c, e + F) for c, e in muro], F - 0.22, F)
    pl = [(H, F), (W, F), (W, P)] if s > 0 else [(-W, P), (-W, F), (-H, F)]
    corsa(CR, pl, [(-0.02, 5.175), (0.035, 5.185), (0.045, 5.20), (0.045, 5.300), (-0.02, 5.310)], -0.26)
    with lato(*(((-W, P), (-W, F)) if s < 0 else ((W, F), (W, P)))) as m:
        box(RO, -m, m, 4.30, 5.20, -0.22, 0.0)


def riquadri_terrazza():
    """riquadri del parapetto, nel piano dei portici."""
    with lato((-W, F), (W, F)):
        for s in LAT:
            for a, b, z0, z1 in ((2.76, 6.22, 4.565, 4.985), (6.44, 6.575, 4.60, 5.02)):
                riquadro(*tra(s, a, b), z0, z1)


def ali():
    """primo piano delle ali: corsi crema separati da righe rosse, che girano attorno alla casa."""
    e = -0.030                                              # fondo delle righe rosse
    for s in LAT:
        x0, x1 = tra(s, H - 0.1, W + e)
        c = s * XF
        with lato((c - 1.0, P), (c + 1.0, P)):
            solido(RO, rett(x0 - c, x1 - c, 4.30, 8.75), [(rett(-WF, WF, ZT - 0.02, 7.14), -0.20)], -0.42, e)
            box(CR, -WF, WF, 7.14, 7.18, -0.2, 0.0)
            porta_terrazza(s)
        p, q = ((-W, DB), (-W, P)) if s < 0 else ((W, P), (W, DB))
        with lato(p, q) as m:
            u = lambda d: (m - (P - d)) if s < 0 else (-m + (P - d))
            solido(RO, rett(-m - e, m + e, 4.30, 8.75), [(rett(u(d) - WA, u(d) + WA, A0, A1), -0.20) for d in FIN_A], -0.42, e)
            for d in FIN_A:
                mostra(u(d), WA, A0, A1, 0.16, 0.035)
                box(PS, u(d) - WA, u(d) + WA, A0, A1, -0.18, -0.13)
                lco.chiusa(u(d), WA, A0, A1, -0.13)
    with lato((W, DB), (-W, DB)) as m:
        solido(RO, rett(-m - e, m + e, 4.30, 8.75), [(rett(x - WA, x + WA, A0, A1), -0.20) for x in FIN_R], -0.42, e)
        for x in FIN_R:
            mostra(x, WA, A0, A1, 0.16, 0.035)
            box(PS, x - WA, x + WA, A0, A1, -0.18, -0.13)
            lco.chiusa(x, WA, A0, A1, -0.13)
    lungo, g = P - DB, WA + 0.15
    for k, (z0, z1) in enumerate(CORSI):
        aperta = z0 < 7.15
        fin = z1 > A0 and z0 < A1
        v = [(P - d - g, P - d + g) for d in FIN_A] if fin else []
        r = [(W + x - g, W + x + g) for x in FIN_R] if fin else []
        o = 0.20 if z1 < 6.80 or not aperta else 0.27       # la mostra della porta ha le orecchie in alto
        vd = [(XF - H - WF - o, XF - H + WF + o)] if aperta or z0 < 7.4 else []
        pl = [(H, P), (W, P), (W, DB), (-W, DB), (-W, P), (-H, P)]
        ln = W - H
        for t in giro(pl, {0: vd, 1: v, 2: r, 3: [(lungo - b, lungo - a) for a, b in v], 4: [(ln - b, ln - a) for a, b in vd]}):
            corsa(CR, t, [(e - 0.005, z0), (0.0, z0 + 0.010), (0.0, z1 - 0.010), (e - 0.005, z1)], -0.15)
    for pl in ALI:
        corsa(CR, pl, [(e, 8.095), (0.030, 8.105), (0.050, 8.125), (0.050, 8.350), (0.0, 8.375)], -0.15)
        corsa(RO, pl, [(e, 8.535), (0.060, 8.545), (0.170, 8.550), (0.185, 8.590), (0.215, 8.640), (0.220, 8.700), (0.0, 8.705)], -0.30)
        corsa(CR, [(x - math.copysign(0.10, x) if abs(x) > H + 0.1 else x, d + (0.10 if d < P - 1 else 0.0)) for x, d in pl], [(0.0, 8.68), (0.0, 8.98), (0.03, 8.99), (0.03, 9.05), (0.0, 9.06)], -0.2)
    for s in LAT:
        for k in range(6):
            x = s * (3.49 + 0.626 * k)
            box(RO, x - 0.105, x + 0.105, 8.44, 8.55, P - 0.05, P + 0.155)
        for k in range(15):
            d = P - 0.32 - 0.655 * k
            box(RO, *tra(s, W - 0.05, W + 0.155), 8.44, 8.55, d - 0.105, d + 0.105)
        with lato((s * 4.6 - 1.0, P), (s * 4.6 + 1.0, P)):
            e0, e1 = 4.6 - H + 0.02, W - 0.03 - 4.6         # verso la torretta, verso fuori
            attico(0.0, 0.50, 1.54, *((e0, e1) if s > 0 else (e1, e0)), 8.70, 9.25, 9.63, (8.93, 9.01), 0.08)
    for k in range(20):
        x = -W + 0.40 + (2 * W - 0.80) * k / 19
        box(RO, x - 0.105, x + 0.105, 8.44, 8.55, DB - 0.155, DB + 0.05)
    lastra(LA, [(-W + 0.1, DB + 0.1), (W - 0.1, DB + 0.1), (W - 0.1, P - 0.05), (-W + 0.1, P - 0.05)], 8.45, 8.72)
    box(LA, -W + 0.3, W - 0.3, 8.7, 8.82, -7.12, -6.98)     # cordolo di mezzo del lastrico (dall'aerea)


def porta_terrazza(s):
    """porta sulla terrazza: mostra liscia con le orecchie, persiane quasi nere; a sinistra un'anta e' aperta, come nella foto."""
    z0, z1, w = ZT, 7.14, WF
    for q in LAT:
        box(CR, *tra(q, w, w + 0.19), z0, z1 + 0.16, -0.06, 0.035)
        box(CR, *tra(q, w + 0.19, w + 0.27), 6.82, z1 + 0.16, -0.06, 0.035)
    box(CR, -w, w, z1, z1 + 0.16, -0.06, 0.035)
    spallette(0.0, w, z0, z1)
    box(CR, -w - 0.30, w + 0.30, z1 + 0.24, 7.565, -0.15, -0.001)
    corsa(CR, [(-w - 0.27, 0.0), (w + 0.27, 0.0)], [(0.0, z1 + 0.16), (0.05, z1 + 0.20), (0.085, z1 + 0.25), (0.0, z1 + 0.28)], -0.05)
    if s > 0:
        box(PS, -w, w, z0, z1, -0.18, -0.12)
        lco.chiusa(0.0, w, z0, z1, -0.12)
        return
    lco.persiana(0.006, w - 0.01, z0 + 0.01, z1 - 0.01, -0.12)
    lco.persiana(-2 * w - 0.02, -w - 0.03, z0 + 0.03, z1 - 0.01, 0.040)
    box(NE, -w, 0.02, z0, z1, -0.20, -0.17)
    for a, b, c, e in ((-w, -w + 0.06, z0, z1), (-0.055, 0.0, z0, z1), (-w, 0.0, z1 - 0.07, z1)):
        box(OC, a, b, c, e, -0.18, -0.12)
    box(BW, -w + 0.06, -0.055, z0, 6.28, -0.175, -0.15)
    box(OC, -w + 0.06, -0.055, 6.28, z1 - 0.07, -0.175, -0.155)


def tende():
    """tende tese su tubi grigi, braccio curvo di ferro ai lati."""
    for s in LAT:
        x0, x1 = tra(s, 2.72, 6.55)
        a, b = (P + 0.05, 7.20), (F - 0.10, 6.97)
        v = [kit.P(x, z + h, d) for h in (0.0, 0.018) for x, d, z in ((x0, *a), (x1, *a), (x1, *b), (x0, *b))]
        kit.add(TE, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        for p, q in (((x0, b[1], b[0]), (x1, b[1], b[0])), ((x0, a[1], a[0]), (x1, a[1], a[0])), ((x0 + 0.02, a[1], a[0]), (x0 + 0.02, b[1], b[0])), ((x1 - 0.02, a[1], a[0]), (x1 - 0.02, b[1], b[0]))):
            tube(TU, p, q, 0.022, seg=5)
        for x in (3.10, 6.28):
            tube(TU, (s * x, ZT, F - 0.32), (s * x, 6.98, F - 0.32), 0.022, seg=6)
            c = [(P + 0.02, 6.20), (P + 0.30, 6.42), (P + 0.85, 6.74), (P + 1.50, 7.03)]
            for (d0, z0), (d1, z1) in zip(c, c[1:]):
                tube(FE, (s * x, z0, d0), (s * x, z1, d1), 0.016, seg=4)
    x = 6.60                                                # telo a righe raccolto in fondo alla terrazza di destra
    for k in range(6):
        box(TR if k % 2 else CR, x - 0.02, x + 0.02 - 0.006 * (k % 2), ZT + 0.35, 7.10, P + 0.06 + 0.11 * k, P + 0.17 + 0.11 * k)
    for s in LAT:
        lanterna(s * 5.70, 7.74, P + 0.24)                  # lanterna sopra la tenda


def lanterna(x, z, d, r=0.15):
    """fanale a tronco di piramide col cappello."""
    lathe(VE, x, d, z, [(0.0, r * 0.50), (r * 1.65, r * 0.93)], seg=4)
    lathe(GN, x, d, z - 0.05, [(0.0, r * 0.30), (0.05, r * 0.58), (0.06, r * 0.45)], seg=4)
    lathe(GN, x, d, z + r * 1.62, [(0.0, r * 1.18), (0.025, r * 1.22), (r * 0.45, r * 0.80), (r * 0.72, r * 0.42), (r * 0.80, r * 0.12), (r * 1.10, r * 0.05)], seg=8)
    for k in range(4):
        a = math.pi / 2 * k
        u, v = math.cos(a), math.sin(a)
        tube(GN, (x + u * r * 0.52, z - 0.01, d + v * r * 0.52), (x + u * r * 0.95, z + r * 1.66, d + v * r * 0.95), 0.009, seg=4)


# ---- terrazza davanti: aiuole, gradinata, vasi -------------------------------------------------------------------------------------------------
DS, PD, AL = 6.30, 0.305, 0.17                              # spigolo alto della gradinata, pedata, alzata
ZS = -0.64
XS = 1.08                                                   # mezza larghezza della gradinata
MURO = [(1.40, 7.62), (3.70, 7.45), (5.30, 6.55), (6.55, 4.90), (7.35, 2.80), (7.60, 0.90)]   # filo di fuori del muretto, a destra
AIUOLA = [(1.40, 7.32), (3.60, 7.15), (5.10, 6.30), (6.25, 4.75), (6.75, 3.55), (1.40, 3.55)]


def piano(x, d):
    """piazzale di pietra davanti alla casa."""
    return -0.600 - 0.0063 * d


def piazzale():
    b = [(-x, d) for x, d in MURO] + [(-7.60, 0.35), (-6.70, 0.35), (-6.70, -0.60), (6.70, -0.60), (6.70, 0.35), (7.60, 0.35)] + MURO[::-1]
    b = [(x * (1 - 0.12 / abs(x)), d - (0.12 if d > 1.5 else 0.0)) for x, d in b]
    bordo = [q for q in b if q[1] < 7.7]
    # dietro la gradinata il piano finisce sullo spigolo alto
    k = [i for i, q in enumerate(bordo) if abs(q[0]) < 1.4]
    bordo[k[0]:k[0] + 1] = [(-1.28, DS), (-1.28, bordo[k[0]][1])]
    k = [i for i, q in enumerate(bordo) if 0 < q[0] < 1.4][-1]
    bordo[k:k + 1] = [(1.28, bordo[k][1]), (1.28, DS)]
    pavimento(bordo, piano, 1.3, PV, 2.4)
    for s in LAT:
        m = [(s * x, d) for x, d in MURO]
        for (p, q), n in zip(zip(m, m[1:]), range(9)):      # muretto di carparo, con la cima in piano
            l = math.dist(p, q)
            t = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
            f = (-t[1] * s, t[0] * s)                       # verso dentro
            if f[0] * (0 - p[0]) + f[1] * (2 - p[1]) < 0:
                f = (-f[0], -f[1])
            c = [(p[0] + f[0] * 0.13 - t[0] * 0.05, p[1] + f[1] * 0.13 - t[1] * 0.05), (q[0] + f[0] * 0.13 + t[0] * 0.05, q[1] + f[1] * 0.13 + t[1] * 0.05)]
            lsg.muretto(1, *c, 0.27, -2.0, -0.565, -0.565, CP)
            lsg.muretto(1, *c, 0.31, -0.60, -0.545, -0.545, CC)
        a = [(s * x, d) for x, d in AIUOLA]
        lastra(TA, a if s < 0 else a[::-1], -1.0, -0.585)
        for p, q in zip([a[-2], a[-1], a[0]][:2], [a[-1], a[0]]):   # cordolo verso il piazzale e verso il vialetto
            lsg.muretto(1, p, q, 0.12, -1.0, -0.535, -0.535, CC)
        # guancia della gradinata con la lastra in cima e i vasi
        box(CP, *tra(s, XS, 1.40), -2.0, -0.575, DS - 0.05, 7.62)
        box(CC, *tra(s, XS - 0.02, 1.44), -0.60, -0.545, DS + 0.55, 7.66)
        ciotola(s * 1.25, -0.545, 7.20, 0.23, 60 + s)
        vaso_grande(s * 1.22 + 0.02, piano(1, 4.4), 4.4, 64 + s)
        lampioncino(s * 1.45, 6.35)
        lathe(GN, s * (XS + 0.0), 6.70, -0.84, [(0.0, 0.055), (0.02, 0.06), (0.16, 0.06), (0.18, 0.055)], seg=7)     # faretti ai lati dei gradini
    ciotola(-0.13, ZS, DS - 0.02, 0.24, 66)
    for k in range(5):
        z = ZS - AL * k
        d1 = DS + PD * k
        box(GR, -XS - 0.02, XS + 0.02, -2.2, z - 0.045, DS - 0.6, d1 - 0.025)
        box(CC, -XS, XS, z - 0.05, z, d1 - PD - 0.03, d1)


def ciotola(x, z, d, r, seme):
    lathe(CT, x, d, z, [(0.0, r * 0.55), (0.02, r * 0.60), (r * 0.55, r * 0.93), (r * 0.62, r * 1.04), (r * 0.75, r * 1.04), (r * 0.75, r * 0.85)], seg=12)
    lsg.chioma(x, z + r * 0.80, d, r * 0.85, r * 0.42, r * 0.85, seme, 0, 26, 0.06)


def vaso_grande(x, z, d, seme):
    lathe(CT, x, d, z, [(0.0, 0.165), (0.02, 0.17), (0.10, 0.19), (0.22, 0.215), (0.235, 0.228), (0.255, 0.218), (0.42, 0.245), (0.435, 0.272), (0.475, 0.275), (0.485, 0.262), (0.535, 0.268), (0.545, 0.22)], seg=14)
    lsg.chioma(x, z + 0.80, d, 0.42, 0.36, 0.42, seme, 0, 60, 0.10)


def lampioncino(x, d):
    z = -0.58
    lathe(GN, x, d, z, [(0.0, 0.085), (0.04, 0.085), (0.06, 0.065), (0.22, 0.055), (0.26, 0.068), (0.30, 0.045), (0.60, 0.036), (0.63, 0.052), (0.66, 0.036), (1.40, 0.028), (1.44, 0.045), (1.48, 0.030), (1.62, 0.030),
                        (1.68, 0.075), (1.72, 0.06)], seg=8)
    lanterna(x, z + 1.76, d, 0.16)


# ---- giardino e cinta ----------------------------------------------------------------------------------------------------------------------
G0, G1, DG = -2.15, 1.40, 26.45                             # pilastri del cancello
CINTA = ([(-22.2, 24.85), (-3.6, 27.75), (-2.75, 27.35), (G0, DG)], [(G1, DG), (1.75, 27.85), (2.8, 28.7), (16.2, 31.0)])


def vialetti():
    """ghiaia del vialetto e degli slarghi (dalle foto aeree), appoggiata al terreno."""
    zf = lambda h: (lambda x, d: terra(x, d) + h)
    sotto = 0.35
    slargo = [(-5.3, 8.6), (-1.42, 7.75), (1.42, 7.75), (4.6, 7.2), (5.9, 8.4), (4.2, 10.0), (2.6, 11.0), (1.7, 13.4), (0.9, 16.0), (0.95, 20.0), (1.15, 23.5), (1.12, DG + 0.2), (-1.87, DG + 0.2), (-1.55, 23.5),
              (-1.45, 20.0), (-1.65, 16.0), (-1.7, 13.6), (-3.0, 11.6), (-5.0, 10.2)]
    pavimento(slargo[::-1], zf(0.035), sotto, GH, 1.8)
    sinistra = [(-7.75, -7.0), (-9.6, -6.6), (-10.2, -1.0), (-9.9, 4.0), (-8.6, 7.8), (-5.0, 10.2), (-5.3, 8.6), (-6.7, 6.2), (-7.75, 2.8)]
    pavimento(sinistra, zf(0.035), sotto, GH, 1.8)
    destra = [(7.75, 0.2), (8.5, 0.2), (8.4, 3.4), (7.4, 6.4), (5.9, 8.4), (4.6, 7.2), (6.7, 5.2), (7.5, 3.0)]
    pavimento(destra, zf(0.035), sotto, GH, 1.8)
    # coppa di pietra con le piante grasse in mezzo all'aiuola tonda davanti
    x, d = -4.6, 13.0
    z = terra(x, d)
    lathe(CC, x, d, z - 0.1, [(0.0, 0.36), (0.16, 0.36), (0.18, 0.28), (0.30, 0.16), (0.62, 0.13), (0.70, 0.20), (0.78, 0.36), (0.92, 0.50), (0.98, 0.52), (1.02, 0.50), (1.02, 0.40)], seg=14)
    lsg.chioma(x, z + 1.02, d, 0.42, 0.22, 0.42, 70, 0, 40, 0.09)


def pilastro(x, d, l=0.86, alto=1.62, giro_=0.0):
    """pilastro bugnato della cinta, come nella foto del 1891."""
    z = min(terra(x + a, d + b) for a in (-0.4, 0.4) for b in (-0.4, 0.4)) - 0.05
    h = l / 2
    with lsg.girata(x, d, giro_):
        box(CP, -h + 0.03, h - 0.03, z - 0.5, z + alto, -h + 0.03, h - 0.03)
        n = 5
        for k in range(n):
            a = z + 0.02 + (alto - 0.10) * k / n
            box(CC, -h, h, a, a + (alto - 0.10) / n - 0.055, -h, h)
        pl = [(0.0, -h), (-h, -h), (-h, h), (h, h), (h, -h), (0.0, -h)]
        corsa(CC, pl, [(0.0, z + alto - 0.05), (0.05, z + alto - 0.01), (0.07, z + alto + 0.02), (0.07, z + alto + 0.08), (0.0, z + alto + 0.10)], -0.2)
        v = [kit.P(a, z + alto + 0.09, b) for a, b in ((-h, h), (h, h), (h, -h), (-h, -h))] + [kit.P(0, z + alto + 0.26, 0)]
        kit.add(CC, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])


def cinta():
    """muretto con la ringhiera e i pilastri bugnati lungo la via (disegno dalla foto del 1891: quello di oggi e' rifatto e nessuna foto lo mostra)."""
    for ramo in CINTA:
        for p, q in zip(ramo, ramo[1:]):
            l = math.dist(p, q)
            t = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
            lsg.muro_terra(p, q, 0.34, 0.62, 3.0, CP)
            n = max(1, round(l / 4.6))
            for k in range(n):
                a = [p[i] + t[i] * (l * k / n) for i in (0, 1)]
                b = [p[i] + t[i] * (l * (k + 1) / n) for i in (0, 1)]
                if l > 4:
                    ringhiera(a, b)
                    if k:
                        pilastro(*a, 0.78, 1.42, math.degrees(math.atan2(t[1], t[0])))
        for x, d in (ramo[1:2] if ramo[0][0] < -5 else ramo[-2:-1]):
            pilastro(x, d, 0.78, 1.42, 10)
    for x in (G0, G1):
        pilastro(x, DG, 0.86, 1.95)
    cancello()


def ringhiera(p, q):
    """ringhiera bassa sul muretto: bacchette e archetti."""
    with lato(p, q) as m:
        za, zb = terra(*p) + 0.68, terra(*q) + 0.68
        z = lambda u: za + (zb - za) * (u + m) / (2 * m)
        for h in (0.06, 0.50):
            tube(FE, (-m, z(-m) + h, 0.0), (m, z(m) + h, 0.0), 0.014, seg=4)
        n = round(2 * m / 0.15)
        for k in range(n):
            u = -m + 2 * m * (k + 0.5) / n
            box(FF, u - 0.008, u + 0.008, z(u), z(u) + 0.62, -0.008, 0.008)
        for k in range(0, n, 3):
            u = -m + 2 * m * (k + 0.5) / n
            piana(FE, [(u - 0.02, z(u)), (u + 0.02, z(u)), (u + 0.02, z(u) + 0.6), (u - 0.02, z(u) + 0.6)], 0.0)


def ante():
    w, a = (G1 - G0) / 2 - 0.45, math.radians(80)
    x0, x1 = G0 + 0.44, G1 - 0.44
    return [((x0, DG), (x0 + w * math.cos(a), DG - w * math.sin(a))), ((x1 - w * math.cos(a), DG - w * math.sin(a)), (x1, DG))]


def cancello():
    """due ante di ferro, spalancate verso il giardino."""
    z = max(terra(*e) for l in ante() for e in l) + 0.10
    for p, q in ante():
        with lato(p, q) as m:
            for x in (-m + 0.02, m - 0.02):
                box(FE, x - 0.02, x + 0.02, z, z + 1.75, -0.02, 0.02)
            for k in (0.0, 0.50, 1.25, 1.68):
                box(FE, -m, m, z + k, z + k + 0.03, -0.015, 0.015)
            n = 10
            for k in range(1, n):
                x = -m + 2 * m * k / n
                box(FF, x - 0.009, x + 0.009, z, z + 1.70, -0.009, 0.009)
                if k % 2:
                    nastro(FF, lsg.cerchio(x, z + 1.48, 0.075, 8), 0.012, -0.006, 0.006)
            piana(FE, rett(-m, m, z, z + 0.5), 0.0)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini; nei portici si entra."""
    def f():
        box(RO, -W, W, FONDO, 9.0, DB, P - 0.1)
        box(RO, -H, H, FONDO, 10.6, P - 0.6, 0.03)
        for s in LAT:
            box(RO, *tra(s, H - 0.1, H + 0.68), FONDO, ZT, P - 0.2, F - 0.4)
            box(RO, *tra(s, W - 0.75, W), FONDO, ZT, P - 0.2, F - 0.4)
            box(RO, *tra(s, H - 0.1, XI), FONDO, ZT, F - 0.41, F), box(RO, *tra(s, XO, W + 0.1), FONDO, ZT, F - 0.41, F)
            box(RO, *tra(s, H, W), 3.5, ZT, P - 0.2, F)
            box(RO, *tra(s, H, W), ZT - 0.1, 5.30, F - 0.24, F), box(RO, *tra(s, W - 0.24, W), ZT - 0.1, 5.30, P, F)
            box(PV, *tra(s, H, W), FONDO, ZQ, P - 0.2, F)
            c = s * XC                                      # rampa al posto dei gradini del portico
            zb = piano(c, 0.85)
            for a, b, e, g in ((F, 0.90, ZQ, zb),):
                v = [(-1.4, a), (ZQ, a), (g, b + 0.02), (-1.4, b + 0.02)]
                kit.wedge(GR, c - 0.95, c + 0.95, [(q[1], q[0]) for q in v])
            m = [(s * x, d) for x, d in MURO]
            for p, q in zip(m, m[1:]):
                lsg.muretto(1, p, q, 0.30, -2.0, -0.545, -0.545)
            a = [(s * x, d) for x, d in AIUOLA]
            lastra(TA, a if s < 0 else a[::-1], -1.2, -0.52)
            box(CP, *tra(s, XS, 1.44), -2.0, -0.545, DS - 0.05, 7.64)
            box(CT, *tra(s, 1.0, 1.48), -1.0, 0.10, 4.15, 4.65)
            box(GN, *tra(s, 1.38, 1.52), -1.0, 1.6, 6.28, 6.42)
        pl = [(-7.55, -0.5), (7.55, -0.5), (7.45, 2.8), (6.6, 4.9), (5.3, 6.5), (3.7, 7.3), (1.2, 7.4), (1.2, DS), (-1.2, DS), (-1.2, 7.4), (-3.7, 7.3), (-5.3, 6.5), (-6.6, 4.9), (-7.45, 2.8)]
        lastra(PV, pl, -2.0, -0.62)
        zg = terra(0, DS + 5 * PD)
        kit.wedge(GR, -XS, XS, [(DS - 0.05, -2.2), (DS - 0.05, ZS), (DS + 4.6 * PD, zg), (DS + 4.6 * PD, -2.2)])
        box(CC, -5.0, -4.2, -2.4, terra(-4.6, 13.0) + 0.95, 12.6, 13.4)
        for ramo in CINTA:
            for p, q in zip(ramo, ramo[1:]):
                lsg.muretto(1, p, q, 0.36, -3.8, terra(*p) + 1.30, terra(*q) + 1.30)
        for x in (G0, G1):
            z = terra(x, DG)
            box(CP, x - 0.43, x + 0.43, z - 0.8, z + 2.0, DG - 0.43, DG + 0.43)
        for p, q in ante():
            lsg.muretto(1, p, q, 0.08, -3.4, terra(*p) + 1.8, terra(*q) + 1.8)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
FERMI = (RO, CR, AZ, ZO, IN, OC, PE, PS, BW, VT, NE, PO, GR, CP, CC, FE, GN, VE, TE, TU, TR, PV, GH, TA, LA)
VIA = (*GEMELLI, FG)


def main():
    bozza = "bozza" in sys.argv
    _prepara()
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 800})
            prec[0] = tot

    def cornici_basse():
        corsa(CR, PIANTA, MARCA, -0.25)
        corsa(CR, PIANTA, LISTA, -0.25)
    for f in (torretta, terreno_centro, lambda: [portico(s) for s in LAT], bugne, muri_bassi, zoccolo, cornici_basse, lambda: [terrazza(s) for s in LAT], riquadri_terrazza, ali, tende, piazzale, vialetti, cinta, masse):
        f()
        conta(getattr(f, "__name__", "?"))
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-4.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1878, {
        PE: r(0.08, 0.0), FE: r(0.12, 0.01), BW: r(0.03, 0.0), VT: r(0.10, 0.0), NE: r(0.10, 0.0), PO: r(0.10, 0.0), AZ: r(0.05, 0.0), GN: r(0.12, 0.01), VE: r(0.05, 0.0), TU: r(0.06, 0.0), TR: r(0.05, 0.0),
        CT: r(0.14, 0.01), FG: r(0.30, 0.02), LA: r(0.030, 0.0), TE: ("colature", 128, 0.10, (0.700, 0.450, 0.240)), PV: ("conci", 256, 5, 4, 0.060, 0.86, 0.05)})
    img[RO] = pietra(RO, 51, 0.022, (((0.765, 0.475, 0.415), 0.34), ((0.645, 0.355, 0.300), 0.24)), 0.0010, n=256)
    img[CR] = pietra(CR, 52, 0.016, (((0.905, 0.875, 0.785), 0.30), ((0.790, 0.750, 0.640), 0.24)), 0.0010, n=256)
    img[IN] = pietra(IN, 53, 0.018, (((0.865, 0.850, 0.790), 0.30), ((0.750, 0.720, 0.640), 0.22)), 0.001)
    img[OC] = pietra(OC, 54, 0.030, (((0.850, 0.765, 0.590), 0.30), ((0.760, 0.655, 0.465), 0.24)), 0.002)
    img[ZO] = pietra(ZO, 55, 0.055, (((0.660, 0.640, 0.585), 0.34), ((0.440, 0.430, 0.390), 0.36)), 0.012, n=256)
    img[GR] = pietra(GR, 56, 0.060, (((0.590, 0.580, 0.530), 0.34), ((0.370, 0.375, 0.330), 0.36)), 0.03)
    img[CP] = ldn.carparo(CP, 57, (0.560, 0.530, 0.445), 0.30, corsi=8, scuro=(0.52, 0.51, 0.49))
    img[CC] = pietra(CC, 58, 0.055, (((0.720, 0.680, 0.590), 0.34), ((0.500, 0.465, 0.385), 0.34)), 0.03)
    img[GH] = pietra(GH, 59, 0.060, (((0.710, 0.680, 0.610), 0.36), ((0.540, 0.500, 0.420), 0.32)), 0.16)
    img[TA] = pietra(TA, 60, 0.120, (((0.370, 0.300, 0.205), 0.36), ((0.190, 0.150, 0.095), 0.40)), 0.12)
    img[FO] = pietra(FO, 47, 0.140, (((0.180, 0.270, 0.100), 0.40), ((0.050, 0.085, 0.032), 0.40)), 0.08)
    img[PS] = lco.stecche(PS)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-20, -12, -6, -1, 4, 9, 14) for d in (9, 14, 20)] + [(x, d, terra(x, d) + 1.6) for x in (-26, -14, -5, 0, 6, 16) for d in (30, 35)]
    p += [(x, d, piano(x, d) + 1.65) for x in (-6.5, -4, -1.8, 0, 1.8, 4, 6.5) for d in (1.4, 3.0, 5.5)]
    p += [(x, d, terra(x, d) + 1.6) for x in (-13, -9, 9, 13) for d in (4, 0, -4, -8, -12, -16)] + [(x, d, terra(x, d) + 1.7) for x in (-6, -2, 2, 6) for d in (-15.5, -20)]
    for s in LAT:                                           # nei portici, sulle terrazze
        p += [(s * XC, F - 0.8, 1.65), (s * (XC - 0.6), -1.9, 1.65), (s * (XC + 0.6), -1.9, 1.65), (s * 3.4, -1.2, ZT + 1.6), (s * 5.9, -1.2, ZT + 1.6), (s * 4.6, -0.7, ZT + 1.6), (s * 4.6, 3, 8.3), (s * 11, 3, 6.0), (s * 11, 3, 10.0)]
        p += [(s * 20, 16, 13), (s * 22, -8, 13), (s * 14, -26, 13), (s * 4.5, -6, 10.6), (s * 5, -11, 10.6)]
    p += [(0, 8, 4), (0, 12, 8), (0, 22, 14), (0, -1.6, 12.5), (0, -8, 30), (0, -24, 11), (0, DG - 2, -0.6), (-0.4, DG + 2, -0.8), (-2.2, 24.5, -0.9), (1.6, 24.5, -0.9)]
    return [(x, -5 - d, z - GIU) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
