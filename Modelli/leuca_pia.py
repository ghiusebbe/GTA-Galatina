"""
Villa Pia (Villino Ruggieri) a Santa Maria di Leuca, via Quinto Ennio (1891, ing. Giuseppe Ruggieri), com'è oggi: villa a castelletto con la torre a T,
merli a coda di rondine su beccatelli, finestre a quadrifoglio, balcone di pietra su mensoloni, tre porte ad arco, cancello di ferro fra i pilastri a otto lati.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_pia.blend --python Modelli/leuca_pia.py [-- bozza]
    blender -b Modelli/leuca_pia.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite insieme, pianta dalla carta (Tools/sorgenti/leuca_pia/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dalla strada), d verso la strada (0 = filo della facciata), z = 0 alla soglia
delle tre porte; GIU porta queste quote al terreno del gioco.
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
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from galatina_grazia import tra  # noqa: E402
from kit import box, lathe, tube, wedge  # noqa: E402
from leuca_daniele import lato, pavimento, piana, scatola  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, corsa, lastra, nastro, solido  # noqa: E402

ID = "leuca_pia"
N, FILE = "lpi_", "leuca_pi_"
LAT = (-1, 1)

CA, CS, CO, PL, BA, AZ, SC, VT, NE, LA, GR, IN, CM, PG, FE, FF, LM, GH, TA, FO, FG, CI, CF = (N + n for n in (
    "carparo", "carparo_scuro", "cornici", "leccese", "balcone", "azzurro", "scuri", "vetri", "nero", "lastrico", "gradini", "rustico", "cimasa", "pilastri", "ferro", "ferro_fine",
    "lamiera", "ghiaia", "terra", "foglie", "foglie_fine", "cipresso", "cipresso_fine"))
CAF, CSF, COF, BAF = (N + n for n in ("carparo_fine", "carparo_scuro_fine", "cornici_fine", "balcone_fine"))
CIV, CFV = N + "cipresso_vicino", N + "cipresso_vicino_fine"
GEMELLI = {FF: FE, CAF: CA, CSF: CS, COF: CO, BAF: BA, CIV: CI, CFV: CF}      # spariscono da lontano: li sostituiscono forme semplici
kit.COLORS.update({
    CA: (0.690, 0.640, 0.565), CS: (0.545, 0.500, 0.425), CO: (0.580, 0.535, 0.460), PL: (0.820, 0.785, 0.700), BA: (0.740, 0.700, 0.620), AZ: (0.500, 0.550, 0.555), SC: (0.810, 0.780, 0.690),
    VT: (0.140, 0.165, 0.185), NE: (0.030, 0.030, 0.032), LA: (0.700, 0.690, 0.650), GR: (0.620, 0.600, 0.530), IN: (0.600, 0.595, 0.545), CM: (0.520, 0.520, 0.470), PG: (0.700, 0.690, 0.640),
    FE: (0.170, 0.180, 0.180), LM: (0.355, 0.385, 0.385), GH: (0.660, 0.620, 0.540), TA: (0.310, 0.240, 0.160), FO: (0.105, 0.170, 0.065), FG: (0.170, 0.255, 0.090), CI: (0.060, 0.095, 0.045),
    CF: (0.145, 0.205, 0.085)})
kit.TILE.update({CA: 3.6, CS: 2.12, CO: 1.8, PL: 4.4, BA: 1.6, AZ: 1.0, SC: 1.0, VT: 1.0, NE: 1.0, LA: 4.0, GR: 1.8, IN: 1.6, CM: 1.6, PG: 1.6, FE: 1.0, LM: 1.2, GH: 3.0, TA: 2.0, FO: 0.7, FG: 0.7,
                 CI: 1.1, CF: 0.8})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-8.95, -5.0), (8.95, -5.0)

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


GIU = -0.40                                                 # differenza fra le quote delle foto e il terreno nel punto del luogo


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
    lsg.FO, lsg.FG, lsg.FI, lsg.SI, lsg.SF, lsg.BI, lsg.BF, lsg.terra = FO, FG, FG, FO, FG, IN, CM, terra


_prepara()

# ---- misure --------------------------------------------------------------------------------------------------------------------------------
W, D = 8.95, 10.77                                          # mezza facciata, profondita'
T0, T1, XT = -3.68, 3.78, 0.05                              # torre davanti: fianchi e asse
TI = 3.14                                                   # dall'asse al bordo interno delle lesene
DT = -4.90                                                  # dove la torre si stringe
R0, R1, XR, DR = -2.31, 2.21, -0.05, -10.86                 # torre dietro: fianchi, asse, filo (sporge 9 cm)
FONDO = -2.2
ZA, ZTT = 9.83, 13.28                                       # cima delle cornici: ali e torre
SA, ST = 0.20, 0.30                                         # sporgenze delle cornici
PF, WF, ZF, ZFI = 2.257, 0.655, 4.78, 7.23                  # finestre della torre, primo piano: passo, mezza luce, pavimento, imposta
PG_, WG, ZGI, HG = 2.263, 0.755, 2.84, 0.88                 # porte a terra: passo, mezza luce, imposta, alzata dell'arco
WA, ZAI, ZAF = 0.60, 7.30, 5.12                             # finestre delle ali, primo piano
WB, ZBI, ZBF = 0.63, 3.50, 1.90                             # finestre delle ali, piano terra
QZ, QP = 11.14, 2.20                                        # quadrifogli
DB = 0.90                                                   # sporgenza del balcone (stimata)
TORRE = [(0.0, DR), (R0, DR), (R0, DT), (T0, DT), (T0, 0.0), (T1, 0.0), (T1, DT), (R1, DT), (R1, DR), (0.0, DR)]
CASA = [(0.0, DR), (R0, DR), (R0, -D), (-W, -D), (-W, 0.0), (W, 0.0), (W, -D), (R1, -D), (R1, DR), (0.0, DR)]
ALI = [[(R0, -D), (-W, -D), (-W, 0.0), (T0, 0.0)], [(T1, 0.0), (W, 0.0), (W, -D), (R1, -D)]]
XA = 6.10                                                   # finestre delle ali sulla facciata (stimate: le coprono i cipressi)
FD = (-7.66, -3.24)                                         # finestre dei fianchi: distanza dalla facciata
FX = (5.10, -5.28)                                          # finestre del retro


# ---- contorni ------------------------------------------------------------------------------------------------------------------------------
def arco(c, w, z0, zi, h=None, n=14):
    """vano ad arco: mezza luce w, imposta zi, alzata h."""
    h = h or w
    return [(c - w, z0), (c + w, z0)] + [(c + w * math.cos(math.pi * k / n), zi + h * math.sin(math.pi * k / n)) for k in range(n + 1)]


def curva(c, r, h, z, n=14):
    """solo la linea dell'arco, da destra a sinistra."""
    return [(c + r * math.cos(math.pi * k / n), z + h * math.sin(math.pi * k / n)) for k in range(n + 1)]


def lancetta(c, w, z0, z1, k=0.085):
    """feritoia a punta sopra e sotto."""
    return [(c, z0), (c + 0.72 * w, z0 + 0.45 * k), (c + w, z0 + k), (c + w, z1 - k), (c + 0.72 * w, z1 - 0.45 * k), (c, z1), (c - 0.72 * w, z1 - 0.45 * k), (c - w, z1 - k), (c - w, z0 + k), (c - 0.72 * w, z0 + 0.45 * k)]


def quadrifoglio(c, z, a, b, k, e, n=5):
    """quattro foglie a punta: a, b = punte orizzontali e verticali, k = angoli interni, e = quanto gonfia la foglia."""
    def meta(p, q, r):
        return [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * q[0] + t * t * r[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * r[1]) for t in [i / n for i in range(n)]]
    quarto = meta((a, 0), (a - e, k * 0.92), (k, k)) + meta((k, k), (k * 0.92, b - e), (0, b))
    out = []
    p = quarto + [(-x, y) for x, y in (quarto[1:] + [(0, b)])[::-1]]                  # meta' alta, da destra a sinistra
    p += [(-x, -y) for x, y in p]
    for x, y in p:
        if not out or math.dist(out[-1], (c + x, z + y)) > 1e-6:
            out.append((c + x, z + y))
    return out if math.dist(out[0], out[-1]) > 1e-6 else out[:-1]


def tacche(a, b, z0, z1, centri, r, h=None, n=6):
    """fascia da a a b con archetti tondi tagliati nel bordo basso."""
    p = [(a, z0)]
    for c in centri:
        p += [(c - x, z) for x, z in [(q[0], q[1]) for q in curva(0.0, r, h or r, z0, n)]]
    return p + [(b, z0), (b, z1), (a, z1)]


def passo(a, b, m, s):
    """centri a distanza circa s fra a e b, con margine m ai capi."""
    n = max(1, round((b - a - 2 * m) / s) + 1)
    return [(a + b) / 2] if n == 1 else [a + m + (b - a - 2 * m) * i / (n - 1) for i in range(n)]


def tratti(p, q, vuoti):
    """pezzi di una linea in pianta p -> q saltando i vuoti (distanze da p)."""
    l = math.dist(p, q)
    t = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
    a, out = 0.0, []
    for v0, v1 in sorted(vuoti) + [(l, l)]:
        if v0 - a > 0.02:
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


# ---- finestre e porte ------------------------------------------------------------------------------------------------------------------------
def infisso(c, w, z0, zi, h, d, traverse, pieno=None, mont=0.075, luna=None):
    """infisso azzurro ad arco: telaio, montante in mezzo, scuri crema dietro i vetri. pieno = cima dei pannelli ciechi in basso; luna = traversa (z0, z1)."""
    kit.prism(SC, arco(c, w, z0, zi, h, 10), d - 0.06, d - 0.03)
    q = 0.07
    nastro(AZ, curva(c, w - q / 2, (h or w) - q / 2, zi, 10), q, d - 0.05, d + 0.02)
    for s in LAT:
        box(AZ, *tra(1, *sorted((c + s * (w - q), c + s * w))), z0, zi, d - 0.05, d + 0.02)
        box(VT, *sorted((c + s * (mont + 0.004), c + s * (mont + 0.035))), z0, zi, d - 0.04, d - 0.022)   # ombra accanto al montante
    box(AZ, c - mont, c + mont, z0, zi + (h or w) - 0.02, d - 0.05, d + 0.03)
    box(VT, c - 0.008, c + 0.008, z0, luna[0] if luna else zi, d, d + 0.033)
    for z in traverse:
        box(AZ, c - w + 0.02, c + w - 0.02, z - 0.022, z + 0.022, d - 0.05, d + 0.012)
    if luna:
        box(AZ, c - w, c + w, *luna, d - 0.05, d + 0.035)
        box(AZ, c - w, c + w, luna[1] - 0.05, luna[1], d, d + 0.06)
    if pieno:
        box(AZ, c - w, c + w, z0, pieno, d - 0.05, d + 0.005)
        box(AZ, c - w, c + w, pieno - 0.05, pieno, d - 0.05, d + 0.03), box(AZ, c - w, c + w, z0, z0 + 0.12, d - 0.05, d + 0.03)
        for s in LAT:
            x0, x1 = sorted((c + s * (mont + 0.06), c + s * (w - q - 0.05)))
            box(AZ, x0, x1, z0 + 0.20, pieno - 0.13, d, d + 0.022)


def denti(c, w, z0, z1, larghi=(0.34, 0.60), h=0.265, d=0.014, lati=LAT):
    """ammorsature di carparo accanto a un vano: conci lunghi e corti alternati."""
    n = max(1, round((z1 - z0) / h))
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        for s in lati:
            e = larghi[(k + (s > 0)) % 2] + 0.05 * math.sin(7.3 * k + 2.1 * s + c)
            x0, x1 = sorted((c + s * (w - 0.008), c + s * (w + e)))
            box(CSF, x0, x1, a, b - 0.006, -0.05, d)
            piana(CS, rett(x0, x1, a, b - 0.006), d)
    for s in lati:                                          # e l'imbotte del vano
        box(CS, *sorted((c + s * (w - 0.006), c + s * (w + 0.02))), z0, z1, -0.29, -0.04)


def finestra_alta(c):
    """primo piano delle ali: arco tondo, parapetto a colonnine, contorno di carparo a denti."""
    w, zi = WA, ZAI
    denti(c, w, 5.94, zi)
    denti(c, w, 5.12, 5.80, (0.42, 0.62), 0.34)
    nastro(CS, curva(c, w + 0.165, w + 0.165, zi), 0.345, -0.29, 0.016)
    for s in LAT:                                           # scalette ai lati dell'arco
        box(CS, *sorted((c + s * (w + 0.18), c + s * (w + 0.56))), zi + 0.02, zi + 0.28, -0.05, 0.012)
        box(CS, *sorted((c + s * (w - 0.02), c + s * (w + 0.36))), zi + 0.50, zi + 0.76, -0.05, 0.012)
    box(CS, c - 0.42, c + 0.42, zi + w + 0.26, zi + w + 0.44, -0.05, 0.012)
    infisso(c, w, ZAF, zi, w, -0.20, (5.95, 6.62, zi))
    for k in range(6):                                      # colonnine
        x = c - w + 2 * w * (k + 0.5) / 6
        box(CO, x - 0.045, x + 0.045, ZAF + 0.02, 5.82, -0.115, -0.035)
    box(CO, c - w, c + w, ZAF - 0.05, ZAF + 0.10, -0.15, 0.0)


def finestra_bassa(c):
    """piano terra delle ali: archivolto di carparo dall'imposta in su, conci a denti e il cuneo sotto il davanzale."""
    w, zi = WB, ZBI
    nastro(CS, curva(c, w + 0.155, w + 0.155, zi), 0.325, -0.29, 0.030)
    for s in LAT:
        box(CS, *sorted((c + s * (w - 0.007), c + s * (w + 0.32))), 3.14, zi, -0.29, 0.030)
    denti(c, w, ZBF, 3.15, (0.36, 0.62))
    infisso(c, w, ZBF, zi, w, -0.20, (2.62, zi - 0.02))
    box(CO, c - w - 0.10, c + w + 0.10, ZBF - 0.11, ZBF, -0.25, 0.05)
    for z0, z1, e in ((1.52, 1.79, 0.34), (1.00, 1.30, 0.22), (0.42, 0.72, 0.08)):
        box(CS, c - w - e, c + w + e, z0, z1, -0.05, 0.013)


# ---- muri ----------------------------------------------------------------------------------------------------------------------------------
def fori_ala(centri):
    return [(arco(c, WA, ZAF, ZAI), -0.30) for c in centri] + [(arco(c, WB, ZBF, ZBI), -0.30) for c in centri]


def muri_ali():
    """muri chiari di pietra leccese con le finestre, uguali su tutti i lati (visti su due nella foto del 1891)."""
    for (p, q), us in (((((-W, 0.0), (T0, 0.0))), (-XA,)), (((T1, 0.0), (W, 0.0)), (XA,))):
        with lato(p, q) as m:
            c = [x - (p[0] + q[0]) / 2 for x in us]
            solido(PL, rett(-m, m, FONDO, 9.80), fori_ala(c), -0.40, 0.0)
            for x in c:
                finestra_alta(x), finestra_bassa(x)
    for p, q, s in (((-W, -D), (-W, 0.0), 1), ((W, 0.0), (W, -D), -1)):
        with lato(p, q) as m:
            c = [s * (d + D / 2) for d in FD]
            solido(PL, rett(-m, m, FONDO, 9.80), fori_ala(c), -0.40, 0.0)
            for x in c:
                finestra_alta(x), finestra_bassa(x)
    for p, q, x in (((W, -D), (R1, -D), FX[0]), ((R0, -D), (-W, -D), FX[1])):
        with lato(p, q) as m:
            c = (p[0] + q[0]) / 2 - x
            solido(PL, rett(-m, m, FONDO, 9.80), fori_ala([c]), -0.40, 0.0)
            finestra_alta(c), finestra_bassa(c)


def cantonali():
    """spigoli di carparo: lisci in alto, a denti sotto il cordone dell'imposta."""
    l = 0.80
    for p, q in (((-W, 0.0), (W, 0.0)), ((W, 0.0), (W, -D)), ((W, -D), (-W, -D)), ((-W, -D), (-W, 0.0))):
        with lato(p, q) as m:
            for s in LAT:
                e = 0.05 - 0.008
                box(CS, *sorted((s * (m - l), s * (m + e))), 3.42, 9.80, -0.05, 0.05)
                n = 18
                for k in range(n):
                    a = 3.15 - 0.27 * (k + 1)
                    if a < FONDO + 0.4:
                        break
                    g = (0.62, 0.96, 0.70, 1.02)[(k + (s > 0)) % 4]
                    x0, x1 = sorted((s * (m - g), s * (m + e)))
                    box(CSF, x0, x1, a, a + 0.262, -0.05, 0.05 if a > 1.6 else 0.07)
                    piana(CS, rett(x0, x1, a, a + 0.27), 0.05)


def fasce_pt():
    """cordone all'imposta degli archi e corsi scuri alternati in basso; si fermano alla torre."""
    v = [(XA - WB - 0.02, XA + WB + 0.02)]
    a, b = W + T0, W - T1
    fianco = [(-d - WB - 0.02, -d + WB + 0.02) for d in FD]                             # distanza dalla facciata
    retro_dx, retro_sx = [(W - FX[0] - WB - 0.02, W - FX[0] + WB + 0.02)], [(R0 - FX[1] - WB - 0.02, R0 - FX[1] + WB + 0.02)]
    davanti_sx, davanti_dx = [(W - q, W - p) for p, q in v], [(p - T1, q - T1) for p, q in v]
    vuoti = ({0: retro_sx, 1: [(D - q, D - p) for p, q in fianco], 2: davanti_sx}, {0: davanti_dx, 1: fianco, 2: retro_dx})
    for pl, vv in zip(ALI, vuoti):
        for t in giro(pl, vv):
            corsa(CS, t, [(0.0, 3.14), (0.065, 3.16), (0.080, 3.20), (0.080, 3.40), (0.0, 3.43)], -0.15)
        for z in (1.30, 0.72, 0.16, -0.40, -0.96, -1.52):
            corsa(CS, pl, [(0.0, z), (0.016, z + 0.004), (0.016, z + 0.262), (0.0, z + 0.266)], -0.10)


def cornici_ali():
    """marcapiano e cordone all'altezza dei parapetti, attorno alla casa; davanti si fermano alla torre, dove c'e' il balcone."""
    pl = CASA
    j = 4                                                   # lato della facciata
    v = {j: [(W + T0 + 0.60, W + T1 - 0.60)]}
    for t in giro(pl, v):
        corsa(CO, t, [(0.0, 4.65), (0.045, 4.665), (0.045, 4.82), (0.085, 4.85), (0.110, 4.90), (0.165, 4.94), (0.180, 4.97), (0.180, 5.05), (0.0, 5.10)], -0.20)
        corsa(CO, t, [(-0.03, 5.80), (0.050, 5.815), (0.085, 5.84), (0.085, 5.91), (-0.03, 5.94)], -0.17)


# ---- torre ---------------------------------------------------------------------------------------------------------------------------------
QF = (0.90, 0.875, 0.365, 0.17)                             # quadrifoglio: contorno di fuori
QD = (0.645, 0.635, 0.215, 0.12)                            # e di dentro
QM = (0.75, 0.735, 0.28, 0.14)


def quadri(c, z, vetro):
    anello(BA, quadrifoglio(c, z, *QD), quadrifoglio(c, z, *QF), [(0.0, -0.16), (0.0, 0.020), (0.30, 0.055), (0.80, 0.075), (1.0, 0.060), (1.0, -0.04)])
    kit.prism(vetro, quadrifoglio(c, z, 0.70, 0.69, 0.26, 0.13), -0.22, -0.17)
    for s in LAT:
        nastro(AZ, [(c - 0.27, z - 0.27 * s), (c + 0.27, z + 0.27 * s)], 0.045, -0.175, -0.13 - 0.004 * s)


def torre_davanti():
    fori = [(quadrifoglio(XT + i * QP, QZ, *QM), -0.30) for i in (-1, 0, 1)]
    fori += [(arco(XT + i * PF, WF, ZF + 0.01, ZFI), -0.35) for i in (-1, 0, 1)] + [(arco(XT + i * PG_, WG, 0.0, ZGI, HG), -0.40) for i in (-1, 0, 1)]
    solido(CA, rett(T0, T1, FONDO, 13.10), fori, -0.50, 0.0)
    for i in (-1, 0, 1):
        quadri(XT + i * QP, QZ, (VT, SC, VT)[i + 1])
        c = XT + i * PF
        nastro(CS, curva(c, WF + 0.140, WF + 0.140, ZFI), 0.29, -0.10, 0.022)
        infisso(c, WF, ZF, ZFI, WF, -0.22, (5.62, 6.38, 7.14), None, 0.085)
        c = XT + i * PG_
        nastro(CS, curva(c, WG + 0.195, HG + 0.175, ZGI), 0.40, -0.10, 0.026)
        infisso(c, WG, 0.0, ZGI, HG, -0.24, (1.35, 1.89), 0.82, 0.09, (2.55, 2.98))
    for z0, z1, w, pi, imp in ((ZF, 6.98, PF - 2 * WF, PF, (6.98, 7.03, 7.10, 7.22)), (0.0, 2.56, PG_ - 2 * WG, PG_, (2.56, 2.61, 2.70, 2.84))):
        for k in range(-2, 2):                              # piedritti fra una luce e l'altra
            c = XT + (k + 0.5) * pi
            x0, x1 = c - w / 2 - 0.002, c + w / 2 + 0.002
            if k == -2:
                x0 = XT - TI
            if k == 1:
                x1 = XT + TI
            m0, m1 = (x0, x0 + 0.27), (x1 - 0.27, x1)
            if x1 - x0 > 0.6:
                box(CA, *m0, z0, z1, -0.05, 0.035), box(CA, *m1, z0, z1, -0.05, 0.035)
            else:
                box(CA, x0, x1, z0, z1, -0.05, 0.030)
            corsa(CO, [(x0, -0.22), (x0, 0.0), (x1, 0.0), (x1, -0.22)] if k in (-1, 0) else ([(x0, 0.0), (x1, 0.0), (x1, -0.22)] if k == -2 else [(x0, -0.22), (x0, 0.0), (x1, 0.0)]),
                  [(0.0, imp[0]), (0.040, imp[0] + 0.01), (0.045, imp[1]), (0.070, imp[2]), (0.090, imp[2] + 0.03), (0.090, imp[3] - 0.02), (0.0, imp[3])], -0.10)
            if z0 == 0.0:
                corsa(CO, [(x0, -0.20), (x0, 0.0), (x1, 0.0), (x1, -0.20)] if k in (-1, 0) else [(x0, 0.0), (x1, 0.0)], [(0.0, 0.0), (0.060, 0.0), (0.060, 0.49), (0.035, 0.54), (0.0, 0.545)], -0.10)
    # lesene d'angolo, capitelli, listello sotto i beccatelli
    for s in LAT:
        x0, x1 = tra(1, *sorted((XT + s * TI, XT + s * (TI + 0.59))))
        for z0, z1 in ((-2.0, 4.64), (5.10, 9.44), (10.0, 12.36)):
            box(CA, x0, x1, z0, z1, -0.05, 0.05)
        corsa(CO, [(x0, 0.0), (x1, 0.0)], [(0.05, 12.35), (0.075, 12.37), (0.110, 12.41), (0.110, 12.50), (0.05, 12.53)], -0.10)
    corsa(CO, [(XT - TI, 0.0), (XT + TI, 0.0)], [(0.0, 12.33), (0.050, 12.345), (0.070, 12.37), (0.070, 12.43), (0.0, 12.45)], -0.10)
    traforo(), archetti_ciechi()


def traforo():
    """fascia di archetti intrecciati sotto i quadrifogli."""
    z0, z1 = 9.55, 9.86
    for a, b, o in ((XT - TI, XT + TI, 0.0), (T0, XT - TI, 0.05), (XT + TI, T1, 0.05)):
        corsa(CO, [(a, 0.0), (b, 0.0)], [(o, 9.44), (o + 0.055, 9.455), (o + 0.065, 9.48), (o + 0.065, 9.545), (o, 9.555)], -0.10)
        corsa(CO, [(a, 0.0), (b, 0.0)], [(o, 9.855), (o + 0.055, 9.865), (o + 0.080, 9.90), (o + 0.080, 9.965), (o, 10.00)], -0.10)
        box(CS, a, b, z0 - 0.01, z1 + 0.01, -0.05, o + 0.006)
        n = 21 if b - a > 2 else 2
        s = (b - a) / n
        for k in range(n):
            c = a + s * (k + 0.5)
            nastro(BAF, curva(c, s * 0.52, 0.235, z0, 6), 0.036, o - 0.01, o + 0.050)
            for x0, x1 in ((c - s / 2, c), (c + s / 2, c)):
                piana(BA, [(x0 - 0.018, z0), (x0 + 0.018, z0), (x1 + 0.018, z1 - 0.05), (x1 - 0.018, z1 - 0.05)], o + 0.03)
        for k in range(n + 1):                              # e quelli capovolti, a meta' passo
            c = a + s * k
            q = [(x, 2 * z1 - z) for x, z in curva(c, s * 0.52, 0.235, z1, 6) if a - 1e-6 <= x <= b + 1e-6]
            if len(q) > 1:
                nastro(BAF, q[::-1], 0.034, o - 0.01, o + 0.046)


def archetti_ciechi():
    c = [XT + 0.4815 * k for k in range(-6, 7)]
    solido(CAF, tacche(XT - TI, XT + TI, 9.25, 9.445, c, 0.178, None, 8), [], -0.05, 0.055)
    piana(CA, tacche(XT - TI, XT + TI, 9.25, 9.445, c, 0.178, None, 2), 0.055)
    for x in [XT + 0.4815 * (k + 0.5) for k in range(-6, 6)] + [XT - 3.085, XT + 3.085]:
        w = 0.055 if abs(x - XT) < 3 else 0.045
        box(COF, x - w, x + w, 9.175, 9.25, -0.05, 0.080), box(COF, x - w * 0.8, x + w * 0.8, 9.105, 9.175, -0.05, 0.050)
        piana(CO, rett(x - w, x + w, 9.12, 9.25), 0.06)
    for s in LAT:
        x0, x1 = sorted((XT + s * TI, XT + s * (TI + 0.59)))
        solido(CA, tacche(x0, x1, 9.23, 9.445, [(x0 + x1) / 2], 0.215, 0.205, 8), [], 0.0, 0.105)
        for x in (x0 + 0.04, x1 - 0.04):
            box(CO, x - 0.04, x + 0.04, 9.10, 9.23, 0.0, 0.115)


def mensola(x, w, z0, z1, d):
    h = z1 - z0
    x0, x1 = x - w / 2, x + w / 2
    scultura.lontano(CO, [kit.P(*q) for q in ((x0, z1, d), (x1, z1, d), (x1, z0, 0.02), (x0, z0, 0.02), (x0, z1, 0.0), (x1, z1, 0.0))], [[3, 2, 1, 0], [0, 4, 3], [1, 2, 5]], 1)
    wedge(COF, x0, x1, [(-0.03, z1), (d, z1), (d, z1 - 0.24 * h), (d * 0.88, z1 - 0.40 * h), (d * 0.62, z1 - 0.48 * h), (d * 0.62, z1 - 0.72 * h), (d * 0.46, z1 - 0.88 * h), (d * 0.22, z0), (-0.03, z0)])


def facce(pl):
    """lati di una pianta chiusa che comincia a meta' di un lato: (p, q, spigolo vivo a sinistra, a destra)."""
    g = pl[1:-1]
    out = []
    for i in range(len(g)):
        p, q = g[i], g[(i + 1) % len(g)]
        o, r = g[i - 1], g[(i + 2) % len(g)]
        v = lambda a, b, c: (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < 0
        out.append((p, q, v(o, p, q), v(p, q, r)))
    return out


def corona_torre():
    """beccatelli, cornice e merli a coda di rondine, attorno alla torre a T."""
    zp, r = 12.82, 0.147                                    # imposta degli archetti
    for p, q, sx, dx in facce(TORRE):
        with lato(p, q) as m:
            u0, u1 = -m + (0.845 if sx else 0.28), m - (0.845 if dx else 0.28)
            if u1 - u0 > 0.5:
                a, b = u0 + (0.152 if sx else 0.273), u1 - (0.152 if dx else 0.273)           # primo e ultimo archetto
                n = round((b - a) / 0.546)
                s = (b - a) / n
                c = [a + s * k for k in range(n + 1)]
                solido(CAF, tacche(u0, u1, zp, 13.08, c, r), [], -0.05, ST - 0.02)
                piana(CA, tacche(u0, u1, zp, 13.08, c, r, None, 2), ST - 0.02)
                for k in range(-1 if not sx else 0, n + (1 if not dx else 0)):
                    fine = k in (-1, n)
                    mensola(a + s * (k + 0.5) + (0.06 if k == -1 else -0.06 if k == n else 0), 0.13 if fine else 0.245, 12.45, zp, ST - 0.05)
            else:
                box(CA, u0 - 0.01, u1 + 0.01, 12.62, 13.08, -0.05, ST - 0.02)
            for s, vivo in ((-1, sx), (1, dx)):             # conci d'angolo con la nicchia a conchiglia
                if not vivo:
                    continue
                e = m + ST - 0.012
                a, b = sorted((s * (m - 0.845), s * e))
                c = s * (m - 0.31)
                solido(CA, tacche(a, b, 12.76, 13.08, [c], 0.235, 0.26, 8), [], -0.05, ST)
                wedge(CO, *sorted((s * (m - 0.845), s * (m - 0.56))), [(-0.03, 12.77), (ST - 0.01, 12.77), (ST - 0.04, 12.69), (0.10, 12.50), (-0.03, 12.50)])
                x0, x1 = sorted((s * (m - 0.08), s * (m + 0.05)))
                y0, y1 = sorted((s * (m - 0.08), s * e))
                kit.add(CO, [kit.P(x, z, d) for z, xa, xb, d in ((12.50, x0, x1, 0.10), (12.77, y0, y1, ST - 0.008)) for x, d in ((xa, -0.05), (xb, -0.05), (xb, d), (xa, d))],
                        [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
                for k in range(5):                          # costole della conchiglia
                    g = math.pi * (0.12 + 0.76 * k / 4)
                    tube(CSF, (c, 12.60, 0.015), (c + 0.20 * math.cos(g), 12.76 + 0.20 * math.sin(g), 0.05), 0.012, 0.030, seg=4)
        merli_torre(p, q, sx, dx)
    corsa(CO, TORRE, [(ST - 0.02, 13.055), (ST, 13.07), (ST + 0.015, 13.12), (ST + 0.055, 13.15), (ST + 0.055, 13.18), (ST + 0.095, 13.22), (ST + 0.095, 13.27), (0.0, 13.29)], -0.30)
    lastra(LA, [(R0 + 0.1, DR + 0.1), (R1 - 0.1, DR + 0.1), (R1 - 0.1, DT + 0.1), (T1 - 0.1, DT + 0.1), (T1 - 0.1, -0.1), (T0 + 0.1, -0.1), (T0 + 0.1, DT + 0.1), (R0 + 0.1, DT + 0.1)], 12.9, 13.12)
    corsa(CA, TORRE, [(0.0, 13.25), (0.0, 14.07)], -0.24)   # parapetto dietro i merli


def sagoma(mat, pl, d0, d1):
    """solo per lontano: una figura piatta con lo spessore. pl antiorario."""
    v, f = scultura.taglia(pl, [])
    k = len(v)
    f = [q if (v[q[1]][0] - v[q[0]][0]) * (v[q[2]][1] - v[q[0]][1]) - (v[q[2]][0] - v[q[0]][0]) * (v[q[1]][1] - v[q[0]][1]) > 0 else q[::-1] for q in f]
    p, o = [kit.P(x, z, d) for d in (d1, d0) for x, z in v], [kit.P(x, z, d) for d in (d1, d0) for x, z in pl]
    n = len(pl)
    scultura._LONTANO.append((mat, p, f + [[i + k for i in q[::-1]] for q in f]))
    scultura._LONTANO.append((mat, o, [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(1, n)]))


def merlo(c, w, zb, z1, h, lobi, d0, d1):
    """merlo a coda di rondine: lobi = 1 (due corna) o 2 (d'angolo, con la gobba in mezzo)."""
    a, n = w / (2 * lobi), 5
    p = []
    for g in range(lobi):
        v = c - w / 2 + a * (2 * g + 1)                     # valle
        p += [(v - a * (1 - k / n), z1 + h * math.sqrt(max(0.0, 1 - (k / n) ** 2))) for k in range(n)] + [(v, z1 + 0.012)]
        p += [(v + a * k / n, z1 + h * math.sqrt(max(0.0, 1 - (1 - k / n) ** 2))) for k in range(1, n + 1)]
    q = []
    for x in p:
        if not q or math.dist(q[-1], x) > 1e-4:
            q.append(x)
    fes = [c] if lobi == 1 else [c - w * 0.25, c + w * 0.25]
    s = [(c - w / 2, zb), (c + w / 2, zb)]
    for g in range(lobi)[::-1]:
        v = c - w / 2 + a * (2 * g + 1)
        s += [(v + a, z1 + h), (v + a * 0.45, z1 + h * 0.84), (v, z1 + 0.01), (v - a * 0.45, z1 + h * 0.84)]
    sagoma(CA, s + [(c - w / 2, z1 + h)], d0, d1)
    solido(CAF, [(c - w / 2, zb), (c + w / 2, zb)] + q[::-1], [(rett(x - 0.024, x + 0.024, zb + 0.28, zb + 0.64), d1 - 0.07) for x in fes], d0, d1)
    for x in fes:
        box(NE, x - 0.024, x + 0.024, zb + 0.28, zb + 0.64, d1 - 0.075, d1 - 0.045)
    nastro(COF, [(x, z - 0.016) for x, z in q], 0.034, d1 - 0.03, d1 + 0.020)
    corsa(COF, [(c - w / 2, d1), (c + w / 2, d1)], [(0.0, z1 - 0.035), (0.018, z1 - 0.02), (0.018, z1), (0.0, z1 + 0.01)], -0.05)


def merli_torre(p, q, sx, dx):
    d0, d1 = -0.02, ST - 0.06
    with lato(p, q) as m:
        a = -m - (d1 - 0.012) if sx else -m + 0.0
        b = m + (d1 - 0.012) if dx else m
        l = 1.02
        if sx:
            merlo(a + l / 2, l, 13.26, 14.11, 0.26, 2, d0, d1)
        if dx and b - a > 2 * l + 0.2:
            merlo(b - l / 2, l, 13.26, 14.11, 0.26, 2, d0, d1)
        elif dx and not sx:
            merlo(b - l / 2, l, 13.26, 14.11, 0.26, 2, d0, d1)
        u0, u1 = a + (l if sx else 0.0), b - (l if dx else 0.0)
        n = max(0, round((u1 - u0 - 0.31) / 1.09))
        g = (u1 - u0 - 0.78 * n) / (n + 1)                  # vuoti tutti uguali
        for k in range(n):
            merlo(u0 + g + 0.39 + (0.78 + g) * k, 0.78, 13.26, 14.10, 0.26, 1, d0, d1)


def torre_dietro():
    """la torre sul retro: tutta di carparo a corsi, porta ad arco, finestra col parapetto, quadrifoglio."""
    with lato((R1, DR), (R0, DR)) as m:
        c = 0.0
        fori = [(quadrifoglio(c, 11.05, *QM), -0.30), (arco(c, 0.62, 5.14, 7.30), -0.35), (arco(c, 0.70, 0.02, 3.52), -0.40)]
        solido(CA, rett(-m, m, FONDO, 13.10), fori, -0.50, 0.0)
        quadri(c, 11.05, VT)
        nastro(CS, curva(c, 0.62 + 0.165, 0.62 + 0.165, 7.30), 0.34, -0.05, 0.016), nastro(CS, curva(c, 0.70 + 0.165, 0.70 + 0.165, 3.52), 0.34, -0.05, 0.026)
        infisso(c, 0.62, 5.14, 7.30, 0.62, -0.20, (5.95, 6.62, 7.28))
        infisso(c, 0.70, 0.02, 3.52, 0.70, -0.24, (1.55, 2.20, 2.85), 0.95, 0.085, (3.28, 3.50))
        for k in range(6):
            x = c - 0.62 + 1.24 * (k + 0.5) / 6
            box(CO, x - 0.045, x + 0.045, 5.16, 5.82, -0.115, -0.035)
        for t in (((-m, 0.0), (-0.72, 0.0)), ((0.72, 0.0), (m, 0.0))):
            corsa(CS, list(t), [(0.0, 3.14), (0.065, 3.16), (0.080, 3.20), (0.080, 3.40), (0.0, 3.43)], -0.15)
        corsa(CO, [(-m, 0.0), (m, 0.0)], [(0.0, 9.28), (0.050, 9.295), (0.060, 9.40), (0.0, 9.42)], -0.1)
        corsa(CO, [(-m, 0.0), (m, 0.0)], [(0.0, 9.70), (0.060, 9.715), (0.090, 9.76), (0.090, 9.84), (0.0, 9.87)], -0.1)
        for z in (12.35,):
            corsa(CO, [(-m, 0.0), (m, 0.0)], [(0.0, z - 0.02), (0.050, z), (0.070, z + 0.03), (0.070, z + 0.09), (0.0, z + 0.11)], -0.1)
    for p, q, sx, dx in facce(TORRE):                       # fianchi che spuntano dal tetto delle ali
        if p[1] == q[1] and p[1] in (0.0, DR):
            continue
        with lato(p, q) as m:
            a, b = -m + (0.5 if p[1] in (0.0, DR) else 0.0), m - (0.5 if q[1] in (0.0, DR) else 0.0)     # negli angoli resta la testa del muro di carparo
            solido(PL, rett(a, b, 9.0, 13.10), [], -0.40, 0.0)
            corsa(CO, [(-m, 0.0), (m, 0.0)], [(0.0, 12.33), (0.050, 12.345), (0.070, 12.37), (0.070, 12.43), (0.0, 12.45)], -0.10)
            for s, vivo in ((-1, sx), (1, dx)):
                if vivo and m > 1:
                    for k in range(10):
                        z = 9.7 + 0.265 * k
                        box(CA, *sorted((s * (m - (0.30, 0.55)[k % 2]), s * (m - 0.002))), z, z + 0.262, -0.05, 0.012)


# ---- cornice e merli delle ali -----------------------------------------------------------------------------------------------------------------
def corona_ali():
    zp, r = 9.50, 0.118
    for n_, pl in enumerate(ALI):
        corsa(CO, pl, [(SA - 0.02, 9.735), (SA, 9.75), (SA + 0.01, 9.77), (SA + 0.035, 9.785), (SA + 0.045, 9.825), (0.0, 9.84)], -0.25)
        corsa(CO, pl, [(0.0, 8.99), (0.040, 9.00), (0.055, 9.02), (0.055, 9.07), (0.0, 9.085)], -0.12)
        for i, (p, q) in enumerate(zip(pl, pl[1:])):
            sx, dx = i > 0, i < 2                           # spigoli vivi; l'altro capo e' contro la torre
            with lato(p, q) as m:
                a, b = -m - ((SA - 0.032) if sx else 0.0), m + ((SA - 0.032) if dx else 0.0)
                c = passo(a, b, 0.25, 0.4385)
                s = c[1] - c[0]
                solido(CAF, tacche(a, b, zp, 9.76, c, r), [], -0.05, SA - 0.02)
                piana(CA, tacche(a, b, zp, 9.76, c, r, None, 2), SA - 0.02)
                for k in range(len(c) + 1):
                    x = c[0] - s / 2 + s * k
                    if k in (0, len(c)):
                        w = 0.10
                        x = a + 0.05 if k == 0 else b - 0.05
                        if (k == 0 and sx) or (k and dx):
                            continue
                    else:
                        w = 0.19
                    mensola(x, w, 9.11, zp, SA - 0.045)
                for g, vivo in ((-1, sx), (1, dx)):         # mensola d'angolo, svasata
                    if vivo:
                        x0, x1 = sorted((g * (m - 0.04), g * (m + 0.05)))
                        y0, y1 = sorted((g * (m - 0.04), g * (m + SA - 0.05)))
                        kit.add(CO, [kit.P(x, z, d) for z, xa, xb, d in ((9.11, x0, x1, 0.07), (zp + 0.01, y0, y1, SA - 0.045)) for x, d in ((xa, -0.05), (xb, -0.05), (xb, d), (xa, d))],
                                [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i_, (i_ + 1) % 4, 4 + (i_ + 1) % 4, 4 + i_] for i_ in range(4)])
                # parapetto coi merli a gradini, le feritoie e i fori tondi
                a, b = -m - ((SA - 0.012) if sx else 0.0), m + ((SA - 0.012) if dx else 0.0)
                f = passo(a, b, 0.96, 0.887)
                z0, z1, z2, z3 = 9.82, 10.33, 10.53, 10.755
                alto = [(a, z3), (a + 0.26, z3), (a + 0.26, z2), (a + 0.42, z2), (a + 0.42, z1)] if sx else [(a, z1)]
                for x in f:
                    alto += [(x - 0.285, z1), (x - 0.285, z2), (x - 0.105, z2), (x - 0.105, z3), (x + 0.105, z3), (x + 0.105, z2), (x + 0.285, z2), (x + 0.285, z1)]
                alto += [(b - 0.42, z1), (b - 0.42, z2), (b - 0.26, z2), (b - 0.26, z3), (b, z3)] if dx else [(b, z1)]
                g = (f[1] - f[0]) / 2 if len(f) > 1 else 0.44
                buchi = [(rett(x - 0.019, x + 0.019, 10.07, 10.46), None) for x in f]
                buchi += [([(x + 0.055 * math.cos(t * math.pi / 4), 10.13 + 0.055 * math.sin(t * math.pi / 4)) for t in range(8)], None) for x in [f[0] - g] + [y + g for y in f]]
                solido(CAF, [(a, z0), (b, z0)] + alto[::-1], buchi, -0.04, SA)
                sagoma(CA, [(a, z0), (b, z0)] + alto[::-1], -0.04, SA)
    for s in LAT:
        x0, x1 = tra(1, -W + 0.05, T0 + 1.5) if s < 0 else (T1 - 1.5, W - 0.05)
        box(LA, x0, x1, 9.3, 9.62, -D + 0.05, -0.05)


# ---- balcone -------------------------------------------------------------------------------------------------------------------------------
PIL = [XT + PF * (k + 0.5) * 0.975 for k in range(-2, 2)]   # assi dei pilastrini


def balcone():
    x0, x1 = PIL[0] - 0.42, PIL[-1] + 0.42
    pl = [(x0, 0.0), (x0, DB), (x1, DB), (x1, 0.0)]
    lastra(GR, [(x0 + 0.05, -0.1), (x1 - 0.05, -0.1), (x1 - 0.05, DB - 0.05), (x0 + 0.05, DB - 0.05)], 4.62, 4.80)
    corsa(BA, pl, [(0.0, 4.59), (0.035, 4.60), (0.060, 4.64), (0.085, 4.67), (0.085, 4.75), (0.030, 4.78), (0.020, 4.90), (0.0, 4.93)], -0.16)
    corsa(CO, pl, [(0.0, 5.535), (0.035, 5.555), (0.060, 5.59), (0.075, 5.60), (0.075, 5.665), (0.0, 5.69)], -0.20)
    with lato((x0, DB), (x1, DB)) as m:
        o = (x0 + x1) / 2
        p = [x - o for x in PIL]
        fori = []
        for a, b in zip(p, p[1:]):
            for k in range(5):
                fori.append((lancetta((a + b) / 2 + 0.268 * (k - 2), 0.060, 4.97, 5.44), None))
        solido(BAF, rett(-m, m, 4.90, 5.56), fori, -0.13, 0.0)
        scatola(BA, -m, m, 4.90, 5.56, -0.13, 0.0, True)
        for q, _ in fori:
            piana(VT, rett(q[0][0] - 0.05, q[0][0] + 0.05, 5.0, 5.41), 0.006)
        for x in p:
            box(BA, x - 0.41, x + 0.41, 4.91, 5.55, -0.02, 0.028)
            for s in LAT:                                   # due lancette cieche e la patera
                l = lancetta(x + s * 0.265, 0.070, 4.97, 5.45)
                nastro(BAF, l + l[:1], 0.026, 0.02, 0.050)
                nastro(BAF, [(x + s * 0.265, 5.05), (x + s * 0.265, 5.36)], [0.02, 0.035], 0.02, 0.040)
            nastro(BAF, lsg.cerchio(x, 5.21, 0.130, 12), 0.030, 0.02, 0.055), nastro(BAF, lsg.cerchio(x, 5.21, 0.066, 10), 0.028, 0.02, 0.048)
            kit.ball(BAF, x, 5.21, 0.035, 0.028, seg=6)
            for z in (5.21,):
                box(CS, x - 0.115, x + 0.115, z - 0.115, z + 0.115, 0.02, 0.0295)
    for p, q in (((x0, 0.0), (x0, DB)), ((x1, DB), (x1, 0.0))):
        with lato(p, q) as m:
            solido(BA, rett(-m + 0.02, m - 0.13, 4.90, 5.56) if p[0] < 0 else rett(-m + 0.13, m - 0.02, 4.90, 5.56), [(lancetta((-0.05 if p[0] < 0 else 0.05) + 0.24 * (k - 1), 0.055, 4.97, 5.44), None) for k in range(3)], -0.13, 0.0)
    for x in PIL:                                           # mensoloni: due modiglioni che si uniscono in basso
        for s in LAT:
            a, b = sorted((x + s * 0.11, x + s * 0.45))
            wedge(CO, a, b, [(-0.05, 4.60), (0.80, 4.60), (0.80, 4.51), (0.74, 4.49), (0.74, 4.34), (0.66, 4.27), (-0.05, 4.27)])
            wedge(CO, a + 0.02, b - 0.02, [(-0.05, 4.28), (0.55, 4.28), (0.55, 4.23), (0.48, 4.17), (0.30, 4.12), (-0.05, 4.10)])
        v = [(x - 0.40, 4.12), (x + 0.40, 4.12)] + [(x + 0.40 * math.cos(math.pi * k / 8), 4.12 - 0.30 * math.sin(math.pi * k / 8)) for k in range(1, 8)]
        kit.prism(CO, [v[0]] + v[2:][::-1] + [v[1]], -0.05, 0.27)
        kit.prism(CO, [(x + (a - x) * 0.80, 4.12 - (4.12 - z) * 0.70) for a, z in [v[0]] + v[2:][::-1] + [v[1]]], 0.2, 0.36)
    box(IN, XT - 0.13, XT + 0.14, 4.02, 4.38, 0.0, 0.10)    # cassetta chiara sopra la porta di mezzo


# ---- gradinata, giardino ---------------------------------------------------------------------------------------------------------------------
def gradini():
    for k, (z, d, e) in enumerate(((0.0, 0.60, 0.0), (-0.13, 1.15, 0.42), (-0.26, 1.68, 0.84), (-0.39, 2.12, 1.26))):
        x0, x1 = T0 - e, T1 + e
        box(GR, x0 + 0.03, x1 - 0.03, FONDO, z - 0.045, -0.02, d - 0.03)
        box(CM, x0, x1, z - 0.05, z, -0.02, d)
    for i, z in enumerate((0.0, -0.13, -0.26, -0.39)):      # gradini della porta dietro (stimati)
        box(GR, XR - 0.95 - 0.30 * i, XR + 0.95 + 0.30 * i, FONDO, z, DR - 0.75 - 0.32 * i, DR + 0.02)


DG, G0, G1 = 9.20, -1.27, 1.67                              # cancello: filo e assi dei pilastri
FRONTE = ([(-17.8, 8.45), (-8.0, 8.85), (G0 - 0.24, DG)], [(G1 + 0.24, DG), (5.4, 9.38), (13.4, 7.50), (15.55, 5.0)])
FIANCHI = ([(15.55, 5.0), (6.25, -34.3)], [(-27.9, -30.6), (-24.6, -15.0), (-20.3, 2.0), (-17.8, 8.45)])
CIPRESSI = [(-4.50, 6.1, 9.4, 0.55, 31), (-3.70, 6.6, 9.6, 0.60, 32), (-2.75, 5.7, 9.5, 1.10, 33), (-5.70, 5.4, 7.6, 0.75, 34), (2.95, 5.9, 8.9, 1.10, 35), (5.05, 5.7, 8.3, 1.12, 36), (6.95, 6.0, 9.5, 1.00, 37)]
AIU = [(5.15, 0.45), (8.85, 0.45), (8.85, 2.25), (5.15, 2.25)]


def giardino():
    zf = lambda h: (lambda x, d: terra(x, d) + h)
    b = [(-12.6, 6.4), (-9.0, 7.0), (-2.8, 6.6), (-1.05, 7.4), (-0.98, DG + 0.25), (1.38, DG + 0.25), (1.45, 7.4), (3.2, 6.6), (8.5, 6.4), (11.3, 4.6), (11.6, 0.0), (11.2, -7.0), (10.4, -13.2), (4.0, -14.6), (-6.0, -15.2),
         (-13.2, -15.0), (-14.6, -10.0), (-14.4, 0.0), (-14.0, 5.0)]
    pavimento(b[::-1], zf(0.035), 0.35, GH, 2.4, buchi=[[(-W + 0.1, -D + 0.1), (W - 0.1, -D + 0.1), (W - 0.1, -0.1), (-W + 0.1, -0.1)]])
    for s in LAT:                                           # aiuole coi bordi di pietra e la siepe tosata
        a = [(s * x, d) for x, d in AIU]
        a = a if s > 0 else a[::-1]
        z = lambda x, d: terra(x, d) + 0.10
        pavimento(a, z, 0.4, TA, 2.0)
        for p, q in zip(a, a[1:] + a[:1]):
            lsg.muretto(1, p, q, 0.14, -2.2, terra(*p) + 0.17, terra(*q) + 0.17, CM)
        lsg.siepe((s * 5.55, 1.35), (s * 8.5, 1.35), 1.05, 0.62, 21 + s)
    lsg.siepe((-11.2, -8.2), (-11.2, -2.2), 1.6, 0.85, 25)
    for x, d, h, r, seme in CIPRESSI:
        cipresso(x, d, h, r, seme)
    box(CI, -0.1, 0.1, -2.1, -2.0, -5.1, -5.0), box(CF, -0.1, 0.1, -2.1, -2.0, -5.3, -5.2)          # sepolti: servono solo a dare i materiali alla versione da lontano


def cipresso(x, d, h, r, seme):
    """cipresso: cuore scuro a fuso, ciuffi stretti a fiamma, piu' chiari."""
    rng = np.random.default_rng(seme)
    z = terra(x, d)
    lathe(CS, x, d, z - 0.3, [(0.0, 0.15), (1.5, 0.11)], seg=6)
    prof = [(0.05, 0.30), (0.12, 0.76), (0.24, 1.0), (0.40, 0.93), (0.58, 0.74), (0.75, 0.50), (0.88, 0.28), (0.96, 0.12), (1.0, 0.02)]
    seg, v = 9, []
    for t, q in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg + 0.35 * t * 9
            k = r * q * 0.90 * float(rng.uniform(0.80, 1.10))
            v.append(kit.P(x + k * math.cos(a), z + 0.45 + (h - 0.45) * t + float(rng.uniform(-0.15, 0.15)) * (0 < t < 1), d + k * math.sin(a)))
    f = [[j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg] for j in range(len(prof) - 1) for i in range(seg)]
    kit.add(CIV, v, f + [list(range(seg)), list(range((len(prof) - 1) * seg, len(prof) * seg))[::-1]])
    n, w = 6, []                                            # da lontano: un fuso solo, con pochi ciuffi grandi
    for t, q in prof:
        for i in range(n):
            a, k = 2 * math.pi * (i + 0.5 * (t * 9 % 2 > 1)) / n, r * q * float(rng.uniform(0.98, 1.16))
            w.append(kit.P(x + k * math.cos(a), z + 0.35 + (h - 0.35) * t + float(rng.uniform(-0.25, 0.25)) * (0 < t < 0.95), d + k * math.sin(a)))
    scultura._LONTANO.append((CF, w, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(len(prof) - 1) for i in range(n)] + [list(range(n))]))
    for k in range(34):
        t, a = 0.08 + 0.86 * (k + float(rng.uniform(0, 1))) / 34, float(rng.uniform(0, 2 * math.pi))
        q, za, c, s = r * float(np.interp(t, [p[0] for p in prof], [p[1] for p in prof])), z + 0.45 + (h - 0.45) * t, math.cos(a), math.sin(a)
        e = 0.10 + 0.16 * r
        p = [kit.P(x + 0.8 * q * c - e * s, za - 0.2, d + 0.8 * q * s + e * c), kit.P(x + 0.8 * q * c + e * s, za - 0.2, d + 0.8 * q * s - e * c), kit.P(x + 1.24 * q * c, za + 0.1, d + 1.24 * q * s), kit.P(x + 1.08 * q * c, za + 0.75, d + 1.08 * q * s)]
        scultura._LONTANO.append((CI if k % 3 else CF, p, [[1, 2, 0], [2, 3, 0], [3, 2, 1]]))
    n = round(62 * h * (0.35 + r))
    for k in range(n):
        t = 1 - (1 - 0.06) * math.sqrt((k + float(rng.uniform(0, 1))) / n)               # piu' fitti in basso, dove e' largo
        a = float(rng.uniform(0, 2 * math.pi))
        q = r * float(np.interp(t, [p[0] for p in prof], [p[1] for p in prof]))
        l = float(rng.uniform(0.26, 0.50)) * (1.0 if t < 0.8 else 0.8)
        za = z + 0.45 + (h - 0.45) * t
        b = q * float(rng.uniform(0.96, 1.16)) + 0.03
        c, s = math.cos(a), math.sin(a)
        w = 0.035 + 0.045 * float(rng.uniform(0.5, 1.4)) * (0.5 + r)
        o = 0.70 * q
        p = [kit.P(x + o * c - w * s, za - 0.10, d + o * s + w * c), kit.P(x + o * c + w * s, za - 0.10, d + o * s - w * c), kit.P(x + b * c, za + 0.20 * l, d + b * s), kit.P(x + 0.90 * b * c, za + l, d + 0.90 * b * s)]
        kit.add(CFV, p, [[0, 2, 1], [0, 3, 2], [1, 2, 3]])


# ---- cinta e cancello --------------------------------------------------------------------------------------------------------------------------
HM = 0.86                                                   # muretto col rustico, cimasa compresa


def cinta():
    for ramo in FRONTE:
        for p, q in zip(ramo, ramo[1:]):
            lsg.muro_terra(p, q, 0.34, HM - 0.12, 3.2, IN, False)
            cimasa(p, q)
            ringhiera(p, q, 0.126, True)
    for ramo in FIANCHI:                                    # verso via Virgilio e via Vercelli: stimati uguali, piu' semplici
        for p, q in zip(ramo, ramo[1:]):
            lsg.muro_terra(p, q, 0.34, HM - 0.12, 4.0, IN, False)
            cimasa(p, q)
            ringhiera(p, q, 0.165, False)
    for x, d in (FRONTE[0][0], FRONTE[1][2], FRONTE[1][3], FIANCHI[0][1], FIANCHI[1][0], FIANCHI[1][1], FIANCHI[1][2]):
        z = terra(x, d)
        box(PG, x - 0.24, x + 0.24, z - 0.8, z + 1.45, d - 0.24, d + 0.24)
        corsa(CM, [(x, d - 0.24), (x - 0.24, d - 0.24), (x - 0.24, d + 0.24), (x + 0.24, d + 0.24), (x + 0.24, d - 0.24), (x, d - 0.24)], [(0.0, z + 1.42), (0.05, z + 1.46), (0.06, z + 1.55), (0.0, z + 1.60)], -0.15)
    pilastro(G0, "VILLA"), pilastro(G1, "PIA")
    cancello()


def cimasa(p, q):
    l = math.dist(p, q)
    n = max(1, round(l / 3.2))
    for k in range(n):
        a, b = [tuple(p[i] + (q[i] - p[i]) * t for i in (0, 1)) for t in (k / n, (k + 1) / n)]
        za, zb = terra(*a) + HM, terra(*b) + HM
        t = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
        v = [kit.P(c[0] - t[1] * o, z + h, c[1] + t[0] * o) for c, z in ((a, za), (b, zb)) for o, h in ((-0.21, -0.13), (0.21, -0.13), (0.23, -0.05), (0.18, 0.0), (-0.18, 0.0), (-0.23, -0.05))]
        kit.add(CM, v, [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [list(range(6))[::-1], list(range(6, 12))])


def lancia(x, z, d=0.0, r=0.028):
    """punta di lancia col nodo."""
    lathe(FF, x, d, z, [(0.0, 0.008), (0.015, 0.018), (0.035, 0.010), (0.06, 0.012), (0.085, r), (0.19, 0.003)], seg=4)


def ringhiera(p, q, passo_, ricca):
    """ringhiera di aste con la punta a lancia sopra il muretto."""
    with lato(p, q) as m:
        za, zb = terra(*p) + HM, terra(*q) + HM
        z = lambda u: za + (zb - za) * (u + m) / (2 * m)
        for h in (0.07, 0.89):
            k = max(1, round(m / 4))
            for i in range(k):
                a, b = -m + 2 * m * i / k, -m + 2 * m * (i + 1) / k
                tube(FE, (a, z(a) + h, 0.0), (b, z(b) + h, 0.0), 0.017, seg=4)
        n = round(2 * m / passo_)
        for k in range(n):
            u = -m + 2 * m * (k + 0.5) / n
            box(FF, u - 0.0075, u + 0.0075, z(u), z(u) + 1.0, -0.0075, 0.0075)
            if ricca:
                lancia(u, z(u) + 0.98)
            else:
                wedge(FF, u - 0.012, u + 0.012, [(-0.012, z(u) + 0.99), (0.012, z(u) + 0.99), (0.0, z(u) + 1.13)])
            if k % 3 == 1:
                piana(FE, [(u - 0.02, z(u)), (u + 0.02, z(u)), (u + 0.02, z(u) + 1.05), (u - 0.02, z(u) + 1.05)], 0.0)


LETTERE = {"V": (((0, 1), (0.5, 0), (1, 1)),), "I": (((0.5, 0), (0.5, 1)),), "L": (((0, 1), (0, 0), (0.85, 0)),), "A": (((0, 0), (0.5, 1), (1, 0)), ((0.2, 0.38), (0.8, 0.38))),
           "P": (((0, 0), (0, 1), (0.7, 1), (0.95, 0.76), (0.7, 0.5), (0, 0.5)),)}


def pilastro(x, nome):
    """pilastro del cancello: base quadrata, fusto a otto lati, corona merlata, scudo col nome."""
    zg = min(terra(x + a, DG + b) for a in (-0.3, 0.3) for b in (-0.3, 0.3))
    z = terra(x, DG)
    box(IN, x - 0.25, x + 0.25, zg - 0.8, z + 0.60, DG - 0.25, DG + 0.25)
    corsa(PG, [(x, DG - 0.25), (x - 0.25, DG - 0.25), (x - 0.25, DG + 0.25), (x + 0.25, DG + 0.25), (x + 0.25, DG - 0.25), (x, DG - 0.25)], [(0.0, z + 0.58), (0.030, z + 0.60), (0.035, z + 0.66), (0.0, z + 0.72)], -0.2)
    a8 = math.pi / 8
    otto = lambda r: [(x + r / math.cos(a8) * math.cos(a8 + math.pi / 4 * k), DG + r / math.cos(a8) * math.sin(a8 + math.pi / 4 * k)) for k in range(8)]
    lastra(PG, otto(0.205), z + 0.66, z + 2.16)
    for z0, z1, r in ((0.70, 0.75, 0.232), (2.14, 2.19, 0.225), (2.19, 2.24, 0.245), (2.24, 2.29, 0.265), (2.29, 2.36, 0.285)):
        lastra(PG, otto(r), z + z0, z + z1)
    lastra(PG, otto(0.20), z + 2.35, z + 2.40)
    for k in range(8):                                      # merletti
        a = math.pi / 4 * (k + 0.5) + a8
        with lsg.girata(x + 0.255 * math.cos(a), DG + 0.255 * math.sin(a), math.degrees(a) - 90):
            box(PG, -0.066, 0.066, z + 2.35, z + 2.51, -0.040, 0.026)
    y = DG + 0.205
    s = [(-0.13, 1.99), (0.0, 2.01), (0.13, 1.99), (0.135, 1.80), (0.09, 1.70), (0.0, 1.64), (-0.09, 1.70), (-0.135, 1.80)]
    kit.prism(PG, [(x + a, z + b) for a, b in s][::-1], y - 0.02, y + 0.030)
    g, h, w = math.radians(-48), 0.062, 0.040               # il nome scende di traverso
    pa = [w * (0.45 if c == "I" else 1.0) + 0.016 for c in nome]
    u = -sum(pa) / 2
    for c, q in zip(nome, pa):
        for tr in LETTERE[c]:
            pt = [(u + a * w * (0.45 if c == "I" else 1.0), (b - 0.5) * h) for a, b in tr]
            nastro(NE, [(x + a * math.cos(g) - b * math.sin(g), z + 1.835 + a * math.sin(g) + b * math.cos(g)) for a, b in pt], 0.011, y + 0.02, y + 0.034)
        u += q
    # paracarro consumato
    s = -1 if x < 0 else 1
    lathe(PG, x + s * 0.42, DG + 0.18, zg - 0.3, [(0.0, 0.27), (0.35, 0.25), (0.70, 0.17), (0.98, 0.09), (1.04, 0.03)], seg=9)


def ante():
    """battente sinistro aperto verso il giardino, destro chiuso."""
    a, l = math.radians(82), 1.19
    x0, x1 = G0 + 0.24, G1 - 0.24
    return [((x0 + 0.02, DG), (x0 + 0.02 + l * math.cos(a), DG - l * math.sin(a)), 1), ((x1 - l, DG), (x1, DG), -1)]


def cancello():
    z = max(terra(x, d) for x in (-1.0, 1.4) for d in (DG, DG - 1.2)) + 0.05
    alto = lambda t: 1.76 + 0.66 * (3 * t * t - 2 * t ** 3) - 0.10 * math.sin(math.pi * t) * (1 - t)      # t = 0 al pilastro, 1 al centro
    for p, q, s in ante():
        with lato(p, q) as m:
            t = lambda u: (u + m) / (2 * m) if s > 0 else (m - u) / (2 * m)
            for u in (-m + 0.02, m - 0.02):
                box(FE, u - 0.02, u + 0.02, z, z + alto(t(u)), -0.02, 0.02)
            box(LM, -m + 0.02, m - 0.02, z + 0.02, z + 0.74, -0.008, 0.008)
            for h in (0.02, 0.38, 0.76):
                box(FE, -m, m, z + h, z + h + (0.03 if h < 0.7 else 0.055), -0.018, 0.018)
            box(FE, -0.012, 0.012, z, z + 0.76, -0.016, 0.016)
            for g in LAT:
                nastro(FE, [(-m + 0.03, z + 0.39 - 0.35 * g), (m - 0.03, z + 0.39 + 0.35 * g)], 0.026, -0.016 - 0.002 * g, 0.016 + 0.002 * g)
            u = [-m + 2 * m * k / 12 for k in range(13)]
            nastro(FE, [(a, z + alto(t(a)) - 0.015) for a in u], 0.030, -0.014, 0.014)
            for k in range(1, 9):
                a = -m + 2 * m * k / 9
                box(FF, a - 0.008, a + 0.008, z + 0.78, z + alto(t(a)) + 0.02, -0.008, 0.008)
                lancia(a, z + alto(t(a)) + 0.01)
                if k % 2:
                    piana(FE, [(a - 0.02, z + 0.8), (a + 0.02, z + 0.8), (a + 0.02, z + alto(t(a))), (a - 0.02, z + alto(t(a)))], 0.0)
            a = m if s > 0 else -m
            box(FF, a - 0.010, a + 0.010, z + alto(1.0), z + alto(1.0) + 0.08, -0.01, 0.01), lancia(a, z + alto(1.0) + 0.06, 0.0, 0.034)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        box(CA, -W, W, FONDO, 9.7, -D, 0.03)
        for s in LAT:
            a, b = sorted((s * W, (T0 if s < 0 else T1)))
            box(CA, a, b, 9.7, 10.55, -0.05, 0.20), box(CA, *sorted((s * (W - 0.05), s * (W + 0.2))), 9.7, 10.55, -D, 0.2)
        box(CA, -W, W, 9.7, 10.55, -D - 0.2, -D + 0.05)
        box(CA, T0, T1, 9.0, 13.1, DT, 0.03), box(CA, R0, R1, FONDO, 13.1, DR, DT)
        for p, q, sx, dx in facce(TORRE):
            with lato(p, q) as m:
                box(CA, -m - 0.2 * sx, m + 0.2 * dx, 13.0, 14.15, -0.2, 0.22)
        x0, x1 = PIL[0] - 0.42, PIL[-1] + 0.42
        box(BA, x0, x1, 4.6, 4.80, 0.0, DB + 0.05), box(BA, x0, x1, 4.6, 5.68, DB - 0.14, DB + 0.05)
        for x in (x0, x1 - 0.14):
            box(BA, x, x + 0.14, 4.6, 5.68, 0.0, DB)
        for z, d, e in ((0.0, 0.60, 0.0), (-0.13, 1.15, 0.42), (-0.26, 1.68, 0.84), (-0.39, 2.12, 1.26)):
            box(GR, T0 - e, T1 + e, FONDO, z, -0.02, d)
        for i, z in enumerate((0.0, -0.13, -0.26, -0.39)):
            box(GR, XR - 0.95 - 0.30 * i, XR + 0.95 + 0.30 * i, FONDO, z, DR - 0.75 - 0.32 * i, DR + 0.02)
        for s in LAT:
            a = [(s * x, d) for x, d in AIU]
            lastra(TA, a if s > 0 else a[::-1], FONDO, max(terra(*q) for q in a) + 0.45)
        box(FO, -11.9, -10.5, -2.5, terra(-11.2, -5) + 0.75, -8.3, -2.1)
        for x, d, *_ in CIPRESSI:
            box(TA, x - 0.16, x + 0.16, terra(x, d) - 0.5, terra(x, d) + 2.5, d - 0.16, d + 0.16)
        for ramo in FRONTE + FIANCHI:
            for p, q in zip(ramo, ramo[1:]):
                n = max(1, round(math.dist(p, q) / 14))
                pt = [tuple(p[i] + (q[i] - p[i]) * k / n for i in (0, 1)) for k in range(n + 1)]
                for a, b in zip(pt, pt[1:]):
                    lsg.muretto(1, a, b, 0.36, min(terra(*a), terra(*b)) - 0.9, terra(*a) + 1.95, terra(*b) + 1.95)
        for x in (G0, G1):
            box(PG, x - 0.26, x + 0.26, terra(x, DG) - 0.8, terra(x, DG) + 2.5, DG - 0.26, DG + 0.26)
        for p, q, s in ante():
            lsg.muretto(1, p, q, 0.08, terra(*p) - 0.5, terra(*p) + 2.2, terra(*q) + 2.2)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
def conci(nome, seme, corsi, base, fuga, vario, macchie, n=256, lunghi=(26, 46)):
    """blocchi squadrati a corsi: tinte vicine, giunti appena piu' scuri, macchie sfumate = [(colore, quota)]."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    c_ = (y / h).astype(int) % corsi
    tono, giunto = np.ones((n, n)), np.abs(y - (c_ + 0.5) * h) > h / 2 - 0.6
    for c in range(corsi):
        m, a = c_ == c, int(rng.integers(0, 30))
        o = a
        while a < n + o - 14:
            w = int(rng.integers(*lunghi))
            tono[m & (((x - a) % n) < w)] = 1 + rng.uniform(-vario, vario)
            giunto |= m & (((x - a) % n) < 1.2)
            a += w
    t = np.ones((n, n, 3)) * np.array(base)
    for k, (colore, quota) in enumerate(macchie):
        s = ldn.soffio(rng, n, 1.0, 1.0) + 0.8 * ldn.soffio(rng, n, 4, 4) + 0.7 * ldn.soffio(rng, n, 16, 12)
        s = (s - s.mean()) / s.std()
        q = np.clip((s - np.quantile(s, 1 - quota)) / 1.4 + 0.35, 0, 1)[..., None]
        t = t * (1 - q) + np.array(colore) * q
    t *= (tono * (1 + 0.03 * ldn.soffio(rng, n, 3, 3) + rng.uniform(-0.03, 0.03, (n, n))))[..., None]
    t[giunto] *= fuga
    return salva(nome, np.clip(t, 0, 1), FILE)


FERMI = (CA, CS, CO, PL, BA, AZ, SC, VT, NE, LA, GR, IN, CM, PG, FE, LM, GH, TA)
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
    for f in (muri_ali, cantonali, fasce_pt, cornici_ali, torre_davanti, torre_dietro, corona_torre, corona_ali, balcone, gradini, giardino, cinta, masse):
        f()
        conta(f.__name__)
    if bozza:
        print("pezzo totale", {m[4:]: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()})
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-4.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1891, {
        AZ: r(0.05, 0.0), SC: r(0.04, 0.0), VT: r(0.10, 0.0), NE: r(0.10, 0.0), FE: r(0.10, 0.01), LM: r(0.08, 0.0), FG: r(0.30, 0.02), CF: r(0.30, 0.02), LA: r(0.05, 0.0), IN: r(0.17, 0.05)})
    img[CA] = conci(CA, 61, 14, (0.715, 0.665, 0.595), 0.86, 0.045, (((0.760, 0.715, 0.645), 0.30), ((0.610, 0.565, 0.495), 0.24), ((0.690, 0.605, 0.480), 0.06)))
    img[CS] = conci(CS, 62, 8, (0.560, 0.510, 0.435), 0.84, 0.060, (((0.610, 0.560, 0.480), 0.26), ((0.475, 0.435, 0.370), 0.28)))
    img[CO] = pietra(CO, 63, 0.060, (((0.690, 0.640, 0.555), 0.32), ((0.420, 0.390, 0.330), 0.34)), 0.03, n=256)
    img[PL] = conci(PL, 64, 17, (0.795, 0.755, 0.670), 0.90, 0.030, (((0.830, 0.795, 0.715), 0.30), ((0.700, 0.660, 0.575), 0.16)))
    img[BA] = pietra(BA, 65, 0.040, (((0.820, 0.785, 0.705), 0.34), ((0.560, 0.530, 0.460), 0.26)), 0.02)
    img[GR] = pietra(GR, 66, 0.050, (((0.700, 0.680, 0.610), 0.34), ((0.450, 0.440, 0.385), 0.34)), 0.03)
    img[CM] = pietra(CM, 68, 0.050, (((0.610, 0.610, 0.555), 0.34), ((0.380, 0.385, 0.345), 0.36)), 0.03)
    img[PG] = pietra(PG, 69, 0.040, (((0.790, 0.780, 0.730), 0.34), ((0.520, 0.515, 0.475), 0.30)), 0.02)
    img[GH] = pietra(GH, 70, 0.060, (((0.730, 0.690, 0.615), 0.36), ((0.560, 0.515, 0.430), 0.32)), 0.16)
    img[TA] = pietra(TA, 71, 0.120, (((0.390, 0.315, 0.215), 0.36), ((0.200, 0.155, 0.100), 0.40)), 0.12)
    img[FO] = pietra(FO, 47, 0.140, (((0.180, 0.270, 0.100), 0.40), ((0.050, 0.085, 0.032), 0.40)), 0.08)
    img[CI] = pietra(CI, 48, 0.160, (((0.120, 0.185, 0.075), 0.36), ((0.025, 0.045, 0.022), 0.42)), 0.08)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-16, -9, -4, -1, 0.3, 3, 8, 13) for d in (11, 14, 19)] + [(x, d, terra(x, d) + 1.6) for x in (-12, -7.5, -4, -1, 1, 4, 7.5, 11) for d in (3.2, 5.2, 7.8)]
    p += [(x, d, terra(x, d) + 1.6) for x in (-15, -12.6, -10, 10, 11.5) for d in (1.5, -1, -3.5, -6, -9, -12)] + [(x, d, terra(x, d) + 1.6) for x in (-14, -8, -5.3, -2.5, 0, 2.5, 5, 8) for d in (-13, -16, -22)]
    p += [(16, -8, 1.6), (12, -25, 1.8), (-26, -8, 1.0), (-29, -20, 1.0), (19, 3, 1.4), (18, 9, 1.2), (-21, 8, 0.6)]
    p += [(x, 0.45, 6.4) for x in (-3, -1, 1, 3)] + [(x, d, 11.4) for x in (-7.5, -5, 5, 7.5) for d in (-1.2, -5.5, -9.5)] + [(x, d, 14.8) for x in (-1.2, 1.2) for d in (-1.5, -7, -10)]
    for s in LAT:
        p += [(s * 22, 16, 13), (s * 24, -5, 13), (s * 16, -28, 13), (s * 13, 6, 7), (s * 13, -6, 7), (s * 11, 3, 11), (s * 30, 8, 18), (s * 6, 4, 9.2), (s * 10.5, -3, 9.2)]
    p += [(0, 5, 3), (0, 8, 9), (0, 12, 13), (0, 24, 16), (0, -5, 32), (0, -20, 12), (0, -16, 6), (4, -14, 9.2), (-6, -14, 9.2), (0, 4, 13.4), (6, 3, 13.4), (-6, 3, 13.4), (-0.4, 3, 4.0), (-2.2, 2.0, 1.6), (2.4, 2.0, 1.6)]
    return [(x, -5 - d, z - GIU) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
