"""
Villa Colosso a Santa Maria di Leuca, lungomare Cristoforo Colombo (1881, ing. Achille Rossi): villa bianca con la loggia a tre archi su mensoloni a voluta,
il balcone lungo di ferro, le cornici mistilinee, l'attico col balaustrino, i due corpi bassi con le terrazze, e davanti la terrazza dagli angoli tondi con la scalinata.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_colosso.blend --python Modelli/leuca_colosso.py [-- bozza]
    blender -b Modelli/leuca_colosso.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite insieme, pianta dalle ortofoto (Tools/sorgenti/leuca_colosso/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dal mare), d verso il mare (0 = muro della facciata), z = 0 alla soglia della
loggia; GIU porta queste quote al terreno del gioco.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from galatina_grazia import striscia, tra  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_san_domenico import disco  # noqa: E402
from kit import box, cyl, lathe, tube  # noqa: E402
from leuca_daniele import lato, pavimento, piana, scatola  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import chiocciola, corsa, lastra, nastro, sagoma, solido  # noqa: E402

ID = "leuca_colosso"
N, FILE = "lco_", "leuca_co_"
LAT = (-1, 1)

BI, BF, RG, MR, CP, CQ, GR, PV, RO, PE, PS, IN, VE, TD, FE, FF, MA, NE, GN, GG, GL, LA, PT, PL, OM, PU = (N + n for n in (
    "bianco", "bianco_fine", "righe", "murata", "carparo_cornici", "carparo", "gradini", "pavimento", "coprimuro", "persiane", "stecche", "infissi", "vetri", "tende",
    "ferro", "ferro_fine", "portone", "nero", "lampione", "grata", "globo", "lastrico", "pietre", "plastica", "ombrellone", "pluviale"))
GEMELLI = {BF: BI, FF: FE}                                  # spariscono da lontano: li sostituiscono pezzi semplici
kit.COLORS.update({
    BI: (0.835, 0.832, 0.815), RG: (0.700, 0.695, 0.678), MR: (0.800, 0.775, 0.750), CP: (0.455, 0.355, 0.235), CQ: (0.545, 0.445, 0.310), GR: (0.545, 0.520, 0.470),
    PV: (0.660, 0.610, 0.530), RO: (0.720, 0.620, 0.560), PE: (0.030, 0.150, 0.120), PS: (0.026, 0.125, 0.100), IN: (0.060, 0.120, 0.105), VE: (0.110, 0.130, 0.145),
    TD: (0.560, 0.600, 0.600), FE: (0.055, 0.060, 0.062), MA: (0.090, 0.075, 0.068), NE: (0.030, 0.030, 0.032), GN: (0.020, 0.215, 0.120), GG: (0.050, 0.070, 0.055),
    GL: (0.800, 0.640, 0.760), LA: (0.800, 0.800, 0.785), PT: (0.400, 0.330, 0.245), PL: (0.860, 0.860, 0.850), OM: (0.850, 0.825, 0.770), PU: (0.700, 0.695, 0.680)})
kit.TILE.update({BI: 5.0, RG: 1.0, MR: 1.6, CP: 1.6, CQ: 2.6, GR: 2.2, PV: 3.2, RO: 1.6, PE: 1.0, PS: 0.80, IN: 1.0, VE: 1.6, TD: 1.0, FE: 1.0, MA: 1.0, NE: 1.0, GN: 1.0, GG: 1.0,
                 GL: 1.0, LA: 4.0, PT: 1.4, PL: 1.0, OM: 1.0, PU: 1.0})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-12.0, -5.0), (12.0, -5.0)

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


GIU = -0.80                                                 # la soglia della loggia sta 0,80 m sopra il terreno nel punto del luogo


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto


def terra(x, d):
    """quota del terreno del gioco, nelle misure delle foto."""
    return _suolo(x, d) + GIU


# ---- misure --------------------------------------------------------------------------------------------------------------------------------
W, DR = 12.33, -16.0                                        # corpo principale: mezza facciata e muro dietro
XS, DS = 3.845, -0.175                                      # campata centrale, un palmo piu' indietro
XL, DL, DP = 4.567, 0.562, 0.26                             # loggia: mezza larghezza, filo di sopra e filo dei pilastri
XA, DA, DZ = 17.45, -0.60, -21.30                           # corpi bassi: fianco, fronte e retro
XC = (-8.6, 9.6)                                            # cortile dietro, fra i due corpi bassi
FONDO = -3.0
ZM, ZK, ZT = 3.70, 7.88, 8.55                               # marcapiano, architrave, piano del tetto
CIMA = 9.45
ZP = -0.32                                                  # pavimento della terrazza
XG = (-4.30, 3.60)                                          # scalinata, un po' spostata a sinistra dell'asse
CH = (-5.00, 4.30)                                          # filo di fuori dei muretti ai suoi lati


def specchio(s, pl):
    """linea pensata per il lato destro (x > 0), portata su quello sinistro."""
    return list(pl) if s > 0 else [(-x, z) for x, z in pl[::-1]]


def riga(x0, x1, z, d=0.0, h=0.018):
    """giunto inciso orizzontale."""
    box(RG, x0, x1, z - h / 2, z + h / 2, d - 0.02, d + 0.004)


def riga_v(x, z0, z1, d=0.0, h=0.015):
    box(RG, x - h / 2, x + h / 2, z0, z1, d - 0.02, d + 0.004)


def riquadro(x0, x1, z0, z1, d=0.0):
    for z in (z0, z1):
        riga(x0, x1, z, d)
    for x in (x0, x1):
        riga_v(x, z0, z1, d)


def persiana(x0, x1, z0, z1, d, meta=True):
    """anta di persiana verde: telaio in rilievo e stecche nella texture."""
    box(PS, x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02, d, d + 0.030)
    m = (z0 + z1) / 2
    for a, b, c, e in ((x0, x0 + 0.065, z0, z1), (x1 - 0.065, x1, z0, z1), (x0, x1, z0, z0 + 0.09), (x0, x1, z1 - 0.07, z1)) + (((x0, x1, m - 0.035, m + 0.035),) if meta else ()):
        box(PE, a, b, c, e, d, d + 0.045)


def chiusa(c, w, z0, z1, d=-0.05):
    """finestra con le due persiane accostate."""
    persiana(c - w + 0.01, c - 0.006, z0 + 0.01, z1 - 0.01, d)
    persiana(c + 0.006, c + w - 0.01, z0 + 0.01, z1 - 0.01, d)


def arco_misto(w, z0, zs, zt, rx):
    """vano con gli angoli alti tondi: mezza luce w, spalla zs, cima zt."""
    m = [(w - rx + rx * math.cos(t), zs + (zt - 0.02 - zs) * math.sin(t)) for t in (math.pi / 2 * k / 5 for k in range(6))]
    return [(-w, z0), (w, z0)] + m + [(0.0, zt)] + [(-x, z) for x, z in m[::-1]]


def sposta(pl, x, z=0.0):
    return [(a + x, b + z) for a, b in pl]


# ---- facciata ------------------------------------------------------------------------------------------------------------------------------
WX, WW, WZ0, WZ1 = 6.798, 0.545, 4.752, 6.82                # finestre grandi di sopra
QX, QW, QZ0, QZ1 = 10.762, 0.477, 3.916, 6.112              # finestre strette di sopra
GX, GW, GZ0, GZ1 = 6.817, 0.585, 0.922, 2.857               # finestre grandi di sotto
FX, FW, FZ0, FZ1 = 10.754, 0.471, 0.847, 2.84               # finestre strette di sotto
LES = ((11.777, 12.33), (9.160, 9.696), (3.845, 4.551))     # lesene di sopra (la terza affaccia sulla campata centrale)
LESC = (2.092, 2.395)
CIM = [(-1.13, 6.855), (-0.72, 6.855), (-0.60, 6.90), (-0.47, 6.985), (-0.30, 7.045), (0.0, 7.075), (0.30, 7.045), (0.47, 6.985), (0.60, 6.90), (0.72, 6.855), (1.13, 6.855)]
MOD = [(-0.050, 0.030), (-0.020, 0.035), (0.0, 0.060), (0.035, 0.085), (0.055, 0.090), (0.060, 0.030)]


def cimasa(x, d, linea=CIM, z=0.0):
    """cornicetta mistilinea sopra una finestra, con la chiave a cartoccio."""
    sagoma(BF, sposta(linea, x, z), MOD, d, -0.05)
    zc = max(p[1] for p in linea) + z
    prisma(BF, [(x - 0.085, zc + 0.09), (x + 0.085, zc + 0.09), (x + 0.055, zc - 0.20), (x - 0.055, zc - 0.20)], d - 0.05, d + 0.105)
    tube(BF, (x - 0.085, zc + 0.045, d + 0.10), (x + 0.085, zc + 0.045, d + 0.10), 0.045, seg=8)
    tube(BF, (x - 0.055, zc - 0.155, d + 0.10), (x + 0.055, zc - 0.155, d + 0.10), 0.028, seg=6)


def sopra_finestra(x, d, x0, x1):
    """le due righe incise sopra la cimasa: quella bassa le gira attorno."""
    riga(x0, x1, 7.62, d)
    for s in LAT:
        riga_v(x0 if s < 0 else x1, 7.13, 7.62, d)
        a, b = sorted((x0 if s < 0 else x1, x + s * 0.98))
        riga(a, b, 7.13, d)
        nastro(RG, [(x + s * e, z) for e, z in ((0.98, 7.13), (0.80, 7.16), (0.62, 7.25), (0.42, 7.32), (0.20, 7.35))], 0.016, d - 0.02, d + 0.004)


def lesena(x0, x1, d, larga=0.0):
    """lesena di sopra: piedistallo, fusto col riquadro inciso, e lo sbalzo nella trabeazione."""
    o = 0.045
    box(BI, x0 - larga, x1 + larga, ZM, 4.61, d - 0.1, d + o)
    box(BI, x0, x1, 4.60, ZK, d - 0.1, d + o)
    m = 0.082 if x1 - x0 > 0.4 else 0.065
    riquadro(x0 + m, x1 - m, 4.93, 7.65, d + o)
    corsa(BF, [(x0, d - 0.05), (x0, d + o), (x1, d + o), (x1, d - 0.05)], [(0.0, ZK - 0.02), (0.030, ZK), (0.030, 8.12), (0.055, 8.14), (0.055, 8.235), (0.0, 8.25)], -0.12)


def campata(s):
    """facciata di lato: s = -1 sinistra (finestra stretta murata), 1 destra."""
    w = lambda c, x0, x1, z0, z1: (sposta(rett(-x0, x1, z0, z1), s * c), -0.12)
    sopra = specchio(s, rett(XS, W, ZM - 0.05, 8.40))
    solido(BI, sopra, [(sposta(arco_misto(WW, WZ0, 6.62, WZ1, 0.20), s * WX), -0.14), w(QX, QW, QW, QZ0, QZ1)], -0.35, 0.0)
    sotto = specchio(s, rett(XL - 0.1, W, FONDO, ZM))
    solido(BI, sotto, [(sposta(arco_misto(GW, GZ0, 2.74, GZ1, 0.13), s * GX), -0.12), w(FX, FW, FW, FZ0, FZ1)], -0.35, 0.0)
    box(BI, *tra(s, XL - 0.05, W + 0.02), FONDO, 0.81, -0.1, 0.022)
    # sopra: lesene, davanzale continuo, righe
    for a, b in LES[:2]:
        lesena(*tra(s, a, b), 0.0)
    box(BI, *tra(s, *LES[2]), ZM, ZK, -0.1, 0.045)
    riquadro(*tra(s, 4.05, 4.46), 4.93, 7.65, 0.045)
    ang = tra(s, LES[2][0], LES[2][1])
    corsa(BF, [(ang[0], -0.05 if s < 0 else DS + 0.05), (ang[0], 0.045), (ang[1], 0.045), (ang[1], -0.05 if s > 0 else DS + 0.05)],
          [(0.0, ZK - 0.02), (0.030, ZK), (0.030, 8.12), (0.055, 8.14), (0.055, 8.235), (0.0, 8.25)], -0.12)
    dav = [(0.045, 4.595), (0.075, 4.62), (0.075, 4.665), (0.100, 4.675), (0.100, 4.700), (0.045, 4.71)]
    corsa(BF, [(p, 0.0) for p in tra(s, 4.551, 9.72)], [(o, z) for o, z in dav], -0.05)
    if s > 0:
        corsa(BF, [(11.75, 0.0), (W, 0.0), (W, -0.62)], dav, -0.05)
    else:
        corsa(BF, [(-W, -0.62), (-W, 0.0), (-11.75, 0.0)], dav, -0.05)
    for a, b in ((4.60, 5.60), (7.99, 9.14)):
        for z in (6.82, 6.63, 6.27, 5.12):
            riga(*tra(s, a, b), z)
        for k, z0, z1 in ((0.32, 6.27, 6.63), (0.74, 6.27, 6.63), (0.52, 5.12, 6.27), (0.30, 4.72, 5.12), (0.72, 4.72, 5.12)):
            riga_v(s * (a + (b - a) * k), z0, z1)
    sopra_finestra(s * WX, 0.0, *tra(s, 4.82, 8.87))
    # finestra grande: vetri con la tenda, mostra, cimasa e persiane spalancate sul muro
    x = s * WX
    box(TD, x - WW, x + WW, WZ0, WZ1, -0.16, -0.125)
    for a, b in ((-WW, -WW + 0.075), (-0.055, 0.055), (WW - 0.075, WW)):
        box(IN, x + a, x + b, WZ0, WZ1 - 0.02, -0.13, -0.075)
    for z0, z1 in ((WZ0, WZ0 + 0.10), (6.60, 6.82)):
        box(IN, x - WW, x + WW, z0, z1, -0.13, -0.08)
    for q in LAT:
        a, b = sorted((x + q * (WW + 0.02), x + q * 1.125))
        box(BF, a, b, 4.71, 6.73, -0.05, 0.035)
        box(BF, min(a, b) - 0.02, max(a, b) + 0.02, 6.73, 6.80, -0.05, 0.055)
        persiana(*sorted((x + q * (WW + 0.03), x + q * (WW + 0.03 + 0.54))), WZ0 + 0.01, 6.74, 0.045)
    cimasa(x, 0.0)
    # finestra stretta di sopra: a sinistra è murata, a destra ha le persiane chiuse; sopra, l'arco inciso
    x = s * QX
    if s < 0:
        box(MR, x - QW, x + QW, QZ0, QZ1, -0.16, -0.115)
    else:
        chiusa(x, QW, QZ0, QZ1, -0.07)
    nastro(RG, [(x - 0.80, 6.10)] + [(x - 0.80 * math.cos(math.pi * k / 18), 6.36 + 0.79 * math.sin(math.pi * k / 18)) for k in range(19)] + [(x + 0.80, 6.10)], 0.020, -0.02, 0.005)
    # sotto: bugnato piano verso lo spigolo, persiane chiuse, mostra con le orecchie, lanterna
    for z in (3.44, 3.18, 2.91, 2.66, 2.42, 2.17, 1.93, 1.67, 1.41, 1.16):
        if FZ0 < z < FZ1:
            for p in ((9.16, FX - FW), (FX + FW, W)):
                riga(*tra(s, *p), z)
        else:
            riga(*tra(s, 9.16, W), z)
    for p in (9.16, 9.70, 11.78):
        riga_v(s * p, 0.82, 3.62)
    chiusa(s * FX, FW, FZ0, FZ1)
    x = s * GX
    chiusa(x, GW, GZ0, GZ1)
    for q in LAT:
        box(BF, *sorted((x + q * GW, x + q * 0.80)), 0.82, 2.74, -0.05, 0.030)
        box(BF, *sorted((x + q * GW, x + q * 0.875)), 2.74, 3.06, -0.05, 0.042)
    box(BF, x - GW - 0.02, x + GW + 0.02, GZ1 + 0.005, 3.06, -0.05, 0.030)
    corsa(BF, [(x - 0.875, -0.03), (x - 0.875, 0.03), (x + 0.875, 0.03), (x + 0.875, -0.03)], [(0.0, 3.05), (0.025, 3.075), (0.045, 3.11), (0.045, 3.14), (0.0, 3.15)], -0.08)
    prisma(BF, [(x - 0.10, 3.10), (x + 0.10, 3.10), (x + 0.06, 2.84), (x - 0.06, 2.84)], -0.05, 0.085)
    tube(BF, (x - 0.095, 3.055, 0.08), (x + 0.095, 3.055, 0.08), 0.040, seg=8)
    lanterna(s * 8.55, 1.95)


def lanterna(x, z):
    """lanterna nera a muro."""
    box(FE, x - 0.05, x + 0.05, z - 0.02, z + 0.22, -0.02, 0.02)
    tube(FE, (x, z + 0.18, 0.0), (x, z + 0.24, 0.15), 0.012, seg=5)
    lathe(FE, x, 0.15, z + 0.13, [(0.0, 0.105), (0.02, 0.105), (0.09, 0.035), (0.13, 0.012)], seg=6)
    lathe(OM, x, 0.15, z - 0.12, [(0.0, 0.055), (0.25, 0.082)], seg=6)
    lathe(FE, x, 0.15, z - 0.17, [(0.0, 0.015), (0.03, 0.05), (0.06, 0.065)], seg=6)


def centro():
    """campata centrale di sopra: due riquadri ciechi, porta-finestra, lesene sottili."""
    d = DS
    porta = [(-0.766, 3.90), (0.766, 3.90), (0.766, 6.607), (0.640, 6.607), (0.635, 6.66), (0.585, 6.735), (0.46, 6.795), (0.0, 6.835),
             (-0.46, 6.795), (-0.585, 6.735), (-0.635, 6.66), (-0.640, 6.607), (-0.766, 6.607)]
    ciechi = [(rett(*tra(s, 1.15, 2.055), 3.90, 6.57), d - 0.09) for s in LAT]
    solido(BI, rett(-XS - 0.02, XS + 0.02, 3.60, 8.40), [(porta, d - 0.13)] + ciechi, d - 0.35, d)
    for s in LAT:
        lesena(*tra(s, *LESC), d - 0.005)
        box(BF, *tra(s, 0.80, 1.14), 3.90, 6.60, d - 0.05, d + 0.045)
        box(BF, *tra(s, 0.80, 2.10), 6.585, 6.73, d - 0.05, d + 0.040)
        corsa(BF, [(a, d) for a in tra(s, 0.78, 2.10)], [(0.04, 6.725), (0.055, 6.74), (0.075, 6.775), (0.075, 6.80), (0.0, 6.815)], -0.05)
        a, b = 2.42, 3.82
        for z in (6.82, 6.63, 6.27, 5.12):
            riga(*tra(s, a, b), z, d)
        for k, z0, z1 in ((0.32, 6.27, 6.63), (0.74, 6.27, 6.63), (0.52, 5.12, 6.27)):
            riga_v(s * (a + (b - a) * k), z0, z1, d)
        riquadro(*tra(s, 2.65, 3.60), 7.13, 7.62, d)
    sopra_finestra(0.0, d, -1.92, 1.92)
    cimasa(0.0, d, [(-0.79, 6.66), (-0.72, 6.70), (-0.66, 6.79), (-0.54, 6.87), (-0.38, 6.925), (0.0, 6.965), (0.38, 6.925), (0.54, 6.87), (0.66, 6.79), (0.72, 6.70), (0.79, 6.66)])
    d0 = d - 0.075
    persiana(-0.756, -0.006, 3.93, 6.60, d0)
    persiana(0.006, 0.756, 3.93, 6.60, d0)
    alto = [(x * 0.985, min(6.825, z)) for x, z in porta[3:-1]]
    prisma(PS, alto, d0, d0 + 0.03)
    nastro(PE, alto, 0.06, d0, d0 + 0.045)


def trabeazione():
    giro = [(0.0, DR), (-W, DR), (-W, 0.0), (-XS, 0.0), (-XS, DS), (XS, DS), (XS, 0.0), (W, 0.0), (W, DR), (0.0, DR)]
    corsa(BI, giro, [(0.0, ZK - 0.06), (0.025, ZK), (0.025, 8.13), (0.050, 8.15), (0.050, 8.24), (0.085, 8.255), (0.100, 8.30), (0.150, 8.345), (0.205, 8.375), (0.215, 8.395),
                     (0.262, 8.40), (0.268, 8.475), (0.285, 8.49), (0.296, 8.52), (0.296, 8.565), (0.0, 8.60)], -0.30)
    # attico: ai lati un parapetto basso, in mezzo sale verso il balaustrino
    corsa(BI, [(XS, 0.0), (W, 0.0), (W, DR), (-W, DR), (-W, 0.0), (-XS, 0.0)], [(0.0, 8.55), (0.0, 9.345), (0.030, 9.36), (0.045, 9.39), (0.045, 9.43), (0.0, CIMA)], -0.24)
    for s in LAT:
        for a, b in ((XS - 0.01, 4.56), (11.77, W + 0.01)):
            box(BI, *tra(s, a, b), 8.58, 9.36, -0.27, 0.035)
            box(BF, *tra(s, a - 0.04, b + 0.04), 9.36, 9.475, -0.31, 0.085)
            riquadro(*tra(s, a + 0.09 if a > 5 else a + 0.18, b - 0.09), 8.88, 9.28, 0.035)
        prisma(BI, specchio(s, [(2.44, 8.55), (XS, 8.55), (XS, 9.33), (2.44, 9.50)]), DS - 0.24, DS)
        nastro(BI, specchio(s, [(2.40, 9.545), (XS, 9.385)]), 0.085, DS - 0.28, DS + 0.05)
        nastro(RG, specchio(s, [(2.58, 9.36), (3.70, 9.22), (3.70, 8.85), (2.58, 8.85), (2.58, 9.36)]), 0.016, DS - 0.02, DS + 0.004)
        box(BI, *tra(s, 2.06, 2.46), 8.55, 9.50, DS - 0.26, DS + 0.025)
    box(BI, -2.08, 2.08, 8.55, 8.92, DS - 0.24, DS)
    box(BI, -2.50, 2.50, 9.50, 9.59, DS - 0.28, DS + 0.055)
    for k in range(11):
        x = -1.89 + 0.378 * k
        lathe(BF, x, DS - 0.12, 8.90, [(0.0, 0.085), (0.05, 0.085), (0.075, 0.060), (0.12, 0.066), (0.21, 0.098), (0.30, 0.080), (0.42, 0.046), (0.475, 0.062), (0.505, 0.050), (0.535, 0.088), (0.61, 0.088)], seg=8)
        piana(BI, [(x - 0.05, 8.92), (x + 0.05, 8.92), (x + 0.075, 9.14), (x + 0.03, 9.36), (x + 0.07, 9.50), (x - 0.07, 9.50), (x - 0.03, 9.36), (x - 0.075, 9.14)], DS - 0.12)


# ---- loggia --------------------------------------------------------------------------------------------------------------------------------
ACH = [(1.500, 2.70), (1.495, 2.80), (1.460, 2.92), (1.395, 3.03), (1.300, 3.125), (1.180, 3.200), (1.050, 3.248), (0.930, 3.268), (0.60, 3.314), (0.30, 3.337)]
CENTRO = ACH + [(0.0, 3.345)] + [(-x, z) for x, z in ACH[::-1]]                       # arco grande, mistilineo, da destra a sinistra
PX, PR = 3.1205, 0.650                                      # archi piccoli
PILASTRI = ((-4.567, -3.840), (-2.401, -1.552), (1.552, 2.401), (3.840, 4.567))
MENS = [(-4.567, -4.265), (-4.130, -3.790), (-2.420, -2.105), (-1.965, -1.545), (1.545, 1.965), (2.105, 2.420), (3.790, 4.130), (4.265, 4.567)]
PROF_M = [(0.25, 2.44), (0.600, 2.44), (0.650, 2.40), (0.672, 2.32), (0.668, 2.22), (0.640, 2.12), (0.585, 2.045), (0.520, 2.01), (0.485, 2.00), (0.478, 1.955), (0.490, 1.935), (0.490, 1.80), (0.455, 1.775),
          (0.420, 1.77), (0.415, 1.735), (0.425, 1.72), (0.425, 1.615), (0.395, 1.575), (0.365, 1.57), (0.345, 1.52), (0.320, 1.47), (0.290, 1.44), (0.275, 1.395), (0.25, 1.385)]


def piccolo(s, r=PR, n=14, z=2.70):
    return [(s * PX + r * math.cos(math.pi * k / n), z + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def loggia():
    sotto = [(XL, 2.70)] + piccolo(1) + CENTRO + piccolo(-1) + [(-XL, 2.70)]
    solido(BI, sotto[::-1] + [(XL, 3.66), (-XL, 3.66)], [], -0.30, DL)
    for a, b in PILASTRI:
        box(BI, a, b, -0.70, 2.71, -0.30, DP)
        box(BI, a - 0.012, b + 0.012, -0.70, 0.42, -0.30, DP + 0.018)
    # archivolti, chiave, riquadri incisi
    for s in LAT:
        nastro(BF, piccolo(s, PR + 0.075), 0.110, DL - 0.05, DL + 0.030)
        riquadro(*tra(s, 4.00, 4.47), 3.18, 3.58, DL)
        riquadro(*tra(s, 1.90, 2.30), 3.20, 3.58, DL)
    fuori = scultura.scosta(CENTRO, -0.10)
    nastro(BF, fuori, 0.150, DL - 0.05, DL + 0.030)
    prisma(BF, [(-0.13, 3.64), (0.13, 3.64), (0.085, 3.30), (-0.085, 3.30)], DL - 0.05, DL + 0.10)
    tube(BF, (-0.12, 3.575, DL + 0.095), (0.12, 3.575, DL + 0.095), 0.055, seg=8)
    tube(BF, (-0.085, 3.345, DL + 0.085), (0.085, 3.345, DL + 0.085), 0.036, seg=6)
    # mensoloni a voluta, a coppie, con l'imposta a dentelli
    for k, (a, b) in enumerate(MENS):
        kit.wedge(BI, a + 0.02, b - 0.02, PROF_M)
        corsa(BF, [(a, 0.10), (a, DL), (b, DL), (b, 0.10)] if 0 < k < 7 else ([(a, 0.0), (a, DL), (b, DL), (b, 0.10)] if k == 0 else [(a, 0.10), (a, DL), (b, DL), (b, 0.0)]),
              [(0.0, 2.43), (0.018, 2.45), (0.018, 2.485), (0.040, 2.50), (0.040, 2.565), (0.070, 2.58), (0.085, 2.625), (0.085, 2.695), (0.0, 2.71)], -0.12)
        n = 6
        for j in range(n):
            x = a + (b - a) * (j + 0.5) / n
            box(BF, x - 0.014, x + 0.014, 2.505, 2.555, DL + 0.03, DL + 0.056)
        for q, x in ((-1, a + 0.02), (1, b - 0.02)):
            with lato((x, DP), (x, DL)) if q < 0 else lato((x, DL), (x, DP)):
                u = 0.105 * (1 if q < 0 else -1)
                disco(BF, u, 2.225, 0.165, -0.02, 0.008, 14)
                chiocciola(BF, u, 2.225, 0.155, 0.0, 0.024, -1 if q < 0 else 1, 1.6, 0.26)
        scatola(BI, a, b, 2.45, 2.70, 0.0, DL + 0.07)
    # fondo della loggia: ai lati muro con la lunetta, in mezzo il portone a vetri
    for s in LAT:
        c = s * PX
        lun = [(c - 0.495, 2.15), (c + 0.495, 2.15)] + [(c + 0.495 * math.cos(math.pi * k / 12), 2.525 + 0.495 * math.sin(math.pi * k / 12)) for k in range(13)]
        solido(BI, rett(c - 0.78, c + 0.78, -0.70, 3.45), [(lun, -0.30)], -0.36, -0.20)
        prisma(VE, lun, -0.32, -0.285)
        nastro(MA, lun + [lun[0]], 0.075, -0.30, -0.245)
        box(MA, c - 0.022, c + 0.022, 2.15, 3.0, -0.30, -0.25)
        box(MA, c - 0.48, c + 0.48, 2.47, 2.51, -0.30, -0.25)
    portone()
    # balcone
    corsa(BI, [(-XL, -0.05), (-XL, DL), (XL, DL), (XL, -0.05)], [(0.0, 3.585), (0.018, 3.60), (0.022, 3.655), (0.045, 3.675), (0.052, 3.735), (0.085, 3.775), (0.105, 3.805), (0.115, 3.815), (0.118, 3.89), (0.105, 3.915)], -0.30)
    box(PV, -XL + 0.1, XL - 0.1, 3.70, 3.912, DS - 0.02, DL - 0.1)
    ringhiera()


def portone():
    """cinque ante a vetri di legno scuro nell'arco grande."""
    d = -0.26
    vano = [(-1.50, -0.05), (1.50, -0.05)] + CENTRO
    prisma(VE, vano, d - 0.12, d - 0.085)
    solido(BI, [(-1.62, -0.4), (1.62, -0.4), (1.62, 3.50), (-1.62, 3.50)], [([(-1.485, -0.3), (1.485, -0.3)] + [(x * 0.99, z - 0.02) for x, z in CENTRO], None)], d - 0.14, d - 0.05)
    cima = lambda x: float(np.interp(abs(x), [0.0, 0.93, 1.05, 1.18, 1.30, 1.395, 1.46, 1.5], [3.33, 3.25, 3.23, 3.18, 3.10, 3.01, 2.90, 2.70]))
    nastro(MA, [(1.455, 0.0)] + [(x * 0.97, z - 0.045) for x, z in CENTRO] + [(-1.455, 0.0)], 0.09, d - 0.09, d - 0.02)
    p = 2.94 / 5
    for k in range(1, 5):
        x = -1.47 + p * k
        box(MA, x - 0.065, x + 0.065, 0.0, cima(x) - 0.03, d - 0.09, d - 0.025)
        box(NE, x - 0.004, x + 0.004, 0.02, 2.22, d - 0.03, d - 0.022)
    box(MA, -1.46, 1.46, 2.22, 2.38, d - 0.09, d - 0.015)
    box(MA, -1.46, 1.46, -0.02, 0.62, d - 0.09, d - 0.040)
    for z in (1.16, 1.70):
        box(MA, -1.46, 1.46, z - 0.022, z + 0.022, d - 0.09, d - 0.045)
    for k in range(5):
        x = -1.47 + p * (k + 0.5)
        box(MA, x - 0.17, x + 0.17, 0.13, 0.50, d - 0.05, d - 0.026)
    for s in LAT:
        tube(FE, (s * 0.30 - 0.0, 1.03, d - 0.01), (s * 0.30, 1.17, d - 0.01), 0.012, seg=5)


def ringhiera():
    """balcone lungo: bacchette tonde con due nodi, corrimano piatto."""
    x1, d1, z0, z1 = XL + 0.030, DL + 0.075, 3.905, 4.857
    pl = [(-x1, 0.0), (-x1, d1), (x1, d1), (x1, 0.0)]
    for z, h, w in ((z1 - 0.012, 0.022, 0.024), (3.985, 0.016, 0.014)):
        corsa(FE, pl, [(w, z - h / 2), (w, z + h / 2)], -w)
    pos = [(-x1 + 2 * x1 * k / 60, d1) for k in range(61)] + [(s * x1, d1 * (k + 0.5) / 4) for s in LAT for k in range(4)]
    for x, d in pos:
        lathe(FF, x, d, z0, [(0.0, 0.011), (0.34, 0.011), (0.355, 0.022), (0.375, 0.012), (0.425, 0.012), (0.440, 0.025), (0.460, 0.012), (0.510, 0.012), (0.525, 0.022), (0.540, 0.011), (0.93, 0.011)], seg=5)
    for k in range(0, 60, 2):                               # da lontano: una bacchetta piatta ogni due
        x = -x1 + 2 * x1 * (k + 0.5) / 60
        piana(FE, rett(x - 0.018, x + 0.018, z0 + 0.03, z1 - 0.02), d1)
    for x in (2.19, 3.96):                                  # ritti piu' grossi, solo a destra come nella foto
        box(FE, x - 0.020, x + 0.020, z0 - 0.02, z1, d1 - 0.014, d1 + 0.014)


# ---- fianchi, retro, tetto ------------------------------------------------------------------------------------------------------------------
def finestra_dietro(u, z0, z1, w):
    """vano semplice con mostra e persiane chiuse (lati che nessuna foto mostra)."""
    chiusa(u, w, z0, z1, 0.004)
    for q in LAT:
        box(BF, *sorted((u + q * w, u + q * (w + 0.13))), z0 - 0.02, z1 + 0.13, -0.05, 0.028)
    box(BF, u - w, u + w, z1, z1 + 0.13, -0.05, 0.028)
    box(BF, u - w - 0.17, u + w + 0.17, z1 + 0.13, z1 + 0.20, -0.05, 0.065)


def corpo():
    """fianchi e retro del corpo principale."""
    for s in LAT:
        p, q = ((-W, DR), (-W, 0.0)) if s < 0 else ((W, 0.0), (W, DR))
        with lato(p, q) as m:
            box(BI, -m, m, FONDO, 8.40, -0.35, 0.0)
            a, b = (m - 0.555, m) if s < 0 else (-m, -m + 0.555)
            box(BI, a, b, ZM, ZK, -0.1, 0.045)
            riquadro(a + 0.082, b - 0.082, 4.93, 7.65, 0.045)
            a, b = (-m, -m + 0.555) if s < 0 else (m - 0.555, m)
            box(BI, a, b, ZM, ZK, -0.1, 0.045)
            for u, porta in ((3.2, 1), (7.0, 0), (11.4, 1)):  # porte sulla terrazza e una finestra: stimate
                finestra_dietro(m - u if s < 0 else -m + u, 3.80 if porta else 4.75, 6.25, 0.52)
            if s < 0:
                tube(PU, (m - 0.75, FONDO + 1.0, 0.05), (m - 0.75, 3.60, 0.05), 0.04, seg=6)
    with lato((W, DR), (-W, DR)) as m:
        solido(BI, rett(-m, m, FONDO, 8.40), [], -0.35, 0.0)
        for u in (-m + 0.28, m - 0.28, -4.2, 4.2):
            box(BI, u - 0.27, u + 0.27, FONDO, ZK, -0.1, 0.045)
        corsa(BF, [(-8.7, 0.0), (8.7, 0.0)], [(0.0, 3.63), (0.03, 3.65), (0.05, 3.70), (0.085, 3.73), (0.085, 3.77), (0.0, 3.79)], -0.05)
        for u in (-6.3, -2.5, 0.0, 2.5, 6.3):
            finestra_dietro(u, 4.75, 6.60, 0.50)
        for u in (-6.3, -2.5, 2.5, 6.3):
            finestra_dietro(u, 1.05, 2.85, 0.50)
        finestra_dietro(0.0, 0.05, 2.75, 0.62)
    tetto()


def volta(x0, x1, d0, d1, h):
    """volta a padiglione che sporge dal lastrico."""
    v, n = [], 4
    for e, z in ((0.0, 0.0), (0.30, 0.45), (0.75, 0.80), (1.35, 1.0)):
        e = min(e, (x1 - x0) / 2 - 0.05, (d1 - d0) / 2 - 0.05)
        v += [kit.P(x, ZT + 0.10 + h * z, d) for x, d in ((x0 + e, d0 + e), (x1 - e, d0 + e), (x1 - e, d1 - e), (x0 + e, d1 - e))]
    kit.add(LA, v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)] + [[12, 13, 14, 15], [3, 2, 1, 0]])


def tetto():
    lastra(LA, [(-W + 0.2, DR + 0.2), (W - 0.2, DR + 0.2), (W - 0.2, -0.2), (-W + 0.2, -0.2)], ZT - 0.2, ZT + 0.12)
    for q in ((-10.3, -5.4, -6.0, -1.6, 0.55), (-3.0, 3.0, -6.0, -1.6, 0.55), (-9.4, -4.6, -10.4, -7.6, 0.45), (-3.4, 3.4, -10.6, -8.9, 0.40), (4.8, 9.8, -10.4, -7.6, 0.45),
              (-9.6, -4.8, -15.0, -11.2, 0.55), (-3.4, 3.4, -14.6, -11.6, 0.50), (4.8, 9.6, -15.0, -11.2, 0.55)):
        volta(*q)
    box(LA, -5.45, 0.55, ZT + 0.05, ZT + 0.42, -8.55, -6.75)   # chiostrina
    box(NE, -5.25, 0.35, ZT + 0.05, ZT + 0.425, -8.35, -6.95)
    for x, d, h in ((-9.8, -5.6, 1.0), (9.9, -5.6, 1.0), (-4.9, -8.9, 0.9), (-9.7, -12.6, 0.9), (9.9, -12.6, 0.9)):
        box(LA, x - 0.28, x + 0.28, ZT + 0.05, ZT + h, d - 0.28, d + 0.28)
        box(BF, x - 0.34, x + 0.34, ZT + h, ZT + h + 0.08, d - 0.34, d + 0.34)
    for s, z in ((-1, 9.98), (1, 10.16)):                   # comignoli a fessure sopra gli spigoli
        x, d = s * (W - 0.24), -0.85
        box(LA, x - 0.19, x + 0.19, 9.40, z - 0.42, d - 0.19, d + 0.19)
        for k in range(3):
            box(LA, x - 0.19, x + 0.19, z - 0.38 + 0.125 * k, z - 0.31 + 0.125 * k, d - 0.19, d + 0.19)
        box(NE, x - 0.14, x + 0.14, z - 0.45, z - 0.05, d - 0.14, d + 0.14)
        box(LA, x - 0.23, x + 0.23, z - 0.02, z + 0.05, d - 0.23, d + 0.23)


# ---- corpi bassi ---------------------------------------------------------------------------------------------------------------------------
AX, AR, AZ = 14.63, 1.40, 1.60                              # arco dei corpi bassi: centro, raggio, imposta
MARCA = [(0.0, 3.60), (0.022, 3.63), (0.035, 3.665), (0.060, 3.685), (0.085, 3.715), (0.088, 3.765), (0.0, 3.775)]


def ali():
    for s in LAT:
        xc = XC[0] if s < 0 else XC[1]
        arco = [(s * AX - AR, FONDO + 0.2), (s * AX + AR, FONDO + 0.2)] + [(s * AX + AR * math.cos(math.pi * k / 20), AZ + AR * math.sin(math.pi * k / 20)) for k in range(21)]
        if s > 0:                                           # a destra una finestra ad arco murata
            arco = sposta(piccolo(0, 0.55, 14, 2.05) + [(-0.55, 1.30), (0.55, 1.30)], 15.10)
        solido(BI, rett(*tra(s, W, XA), FONDO, 3.70), [(arco, DA - 0.34 if s < 0 else DA - 0.16)], DA - 0.40, DA)
        if s < 0:                                           # portone nero del passo carraio
            nastro(BF, [(-AX + (AR + 0.075) * math.cos(math.pi * k / 20), AZ + (AR + 0.075) * math.sin(math.pi * k / 20)) for k in range(21)], 0.15, DA - 0.05, DA + 0.012)
            riga(-AX + AR, -W, AZ, DA)
            riga(-XA, -AX - AR, AZ, DA)
            for k in range(9):                              # giunti dei conci attorno all'arco
                a = math.pi * (k + 0.5) / 9
                c, q = math.cos(a), math.sin(a)
                nastro(RG, [(-AX + (AR + 0.15) * c, AZ + (AR + 0.15) * q), (-AX + (AR + 0.42) * c, AZ + (AR + 0.42) * q)], 0.018, DA - 0.02, DA + 0.004)
            prisma(NE, arco, DA - 0.36, DA - 0.31)
            for k in range(-4, 5):
                x = -AX + 0.30 * k
                box(MA, x - 0.010, x + 0.010, FONDO + 0.3, AZ + math.sqrt(max(0.0, AR * AR - (0.30 * k) ** 2)) - 0.03, DA - 0.32, DA - 0.300)
            box(MA, -AX - AR, -AX + AR, AZ - 0.05, AZ + 0.05, DA - 0.32, DA - 0.285)
        # fianco sulla strada, retro, lato del cortile
        for p, q in (((s * XA, DZ), (s * XA, DA)), ((xc, DZ), (s * XA, DZ)), ((xc, DR), (xc, DZ))) if s < 0 else (((XA, DA), (XA, DZ)), ((XA, DZ), (xc, DZ)), ((xc, DZ), (xc, DR))):
            with lato(p, q) as m:
                box(BI, -m, m, FONDO, 3.70, -0.35, 0.0)
                box(BI, -m, m, FONDO, 0.60, -0.1, 0.020)
                if abs(p[1] - q[1]) < 0.01:                 # retro sulla via: porte stimate
                    zt = max(terra(p[0], DZ), terra(q[0], DZ)) + 0.12
                    finestra_dietro(-m * 0.45, zt, zt + 2.35, 0.95)
                    finestra_dietro(m * 0.45, zt + 1.0, zt + 2.35, 0.48)
        giro = [(-8.6, DR), (-8.6, DZ), (-XA, DZ), (-XA, DA), (-W, DA), (-W, 0.0), (-XL, 0.0)] if s < 0 else [(XL, 0.0), (W, 0.0), (W, DA), (XA, DA), (XA, DZ), (9.6, DZ), (9.6, DR)]
        corsa(BI, giro, MARCA, -0.10)
        # terrazze sopra: lastrico e parapetti
        lastra(PV, [(s * (XA - 0.2), DZ + 0.2), (s * (XA - 0.2), DA - 0.2), (s * W, DA - 0.2), (s * W, DR - 0.2), (xc, DR - 0.2), (xc, DZ + 0.2)][::s], 3.45, 3.78)
        muretto = [(0.0, 3.72), (0.0, 4.52), (0.035, 4.535), (0.050, 4.56), (0.050, 4.61), (0.0, 4.63)]
        pl = [(-8.6, DR), (-8.6, DZ), (-XA, DZ), (-XA, DA - 0.25)] if s < 0 else [(W, DA), (XA, DA), (XA, DZ), (9.6, DZ), (9.6, DR)]
        corsa(BI, pl, muretto, -0.22)
    # a sinistra, sul portone: balaustrino con la grata verde e i vasi sopra
    x0, x1, d = -XA, -W - 0.05, DA - 0.11
    box(BI, x0, x1, 3.74, 3.84, d - 0.11, d + 0.11)
    box(BI, x0, x1, 4.58, 4.72, d - 0.13, d + 0.13)
    for x in (x0 + 0.15, (x0 + x1) / 2, x1 - 0.12):
        box(BI, x - 0.13, x + 0.13, 3.80, 4.60, d - 0.12, d + 0.12)
    for h in range(2):
        a = (x0 + 0.15, (x0 + x1) / 2)[h]
        for k in range(8):
            x = a + (x1 - x0 - 0.27) / 2 * (k + 0.9) / 8.8
            lathe(BF, x, d, 3.83, [(0.0, 0.080), (0.05, 0.080), (0.075, 0.055), (0.12, 0.062), (0.23, 0.095), (0.33, 0.076), (0.50, 0.044), (0.58, 0.060), (0.63, 0.048), (0.68, 0.080), (0.76, 0.080)], seg=8)
            piana(BI, rett(x - 0.06, x + 0.06, 3.83, 4.6), d)
    grata(x0 + 0.02, x1 + 0.02, 3.79, 5.95, DA + 0.045)
    tettoia()


def grata(x0, x1, z0, z1, d):
    """graticcio di legno verde scuro, a rombi."""
    for a, b, c, e in ((x0, x1, z1 - 0.06, z1), (x0, x1, z0, z0 + 0.05), (x0, x1, 4.70, 4.78), (x0, x0 + 0.05, z0, z1), (x1 - 0.05, x1, z0, z1)):
        box(GG, a, b, c, e, d - 0.022, d + 0.026)
    p, w, h = 0.30, x1 - x0, z1 - z0
    k = -h
    while k < w:
        for s, dd in ((1, 0.0), (-1, 0.012)):
            a, b = max(0.0, k), min(w, k + h)
            if b - a > 0.08:
                q = [(a, a - k), (b, b - k)]
                nastro(GG, [(x0 + (x if s > 0 else w - x), z0 + z) for x, z in q], 0.022, d - 0.012 + dd, d + dd)
        k += p


def tettoia():
    """copertura leggera in fondo alla terrazza di sinistra e muretti che si vedono dall'alto (altezze stimate)."""
    lastra(LA, [(-XA + 0.1, -8.3), (-W, -8.3), (-W, -5.2), (-XA + 0.1, -5.2)], 6.25, 6.37)
    for x in (-XA + 0.2, -15.0, -W - 0.12):
        box(BI, x - 0.11, x + 0.11, 3.74, 6.27, -5.45, -5.23)
    box(BI, -XA, -W, 3.74, 6.27, -8.45, -8.25)
    with lato((-XA, -8.25), (-W, -8.25)):
        chiusa(0.6, 0.5, 3.85, 5.95, 0.0)


# ---- terrazza davanti ----------------------------------------------------------------------------------------------------------------------
TX, TD_, TR = (-12.24, 12.90), 4.14, 1.24                   # fianchi, filo davanti, raggio degli angoli
SD, TP, AL = 1.84, 0.36, 0.128                              # prima alzata della scala, pedata e alzata


def bordo(s):
    """orlo della terrazza, da sinistra a destra di chi guarda da fuori: fianco, angolo tondo, fronte, risvolto sulla scala."""
    x = abs(TX[0 if s < 0 else 1])
    ang = [(x - TR + TR * math.cos(t), TD_ - TR + TR * math.sin(t)) for t in (math.pi / 2 * k / 9 for k in range(10))]
    c = abs(CH[0 if s < 0 else 1])
    pl = [(x, -0.20 if s < 0 else DA)] + ang + [(c, TD_), (c, 1.95)]                   # da fuori verso la scala
    return [(-a, d) for a, d in pl] if s < 0 else pl[::-1]


def terrazza():
    for s in LAT:
        pl = bordo(s)
        x = abs(TX[0 if s < 0 else 1])
        zc = [(0.0, -0.47), (0.022, -0.455), (0.030, -0.42), (0.060, -0.385), (0.085, -0.355), (0.090, -0.300), (0.0, -0.290)]
        corsa(BI, pl, [(0.0, FONDO), (0.0, -0.46), (0.0, 0.055)], -0.24)
        corsa(RO, pl, [(0.022, 0.053), (0.026, 0.066), (0.022, 0.080)], -0.27)
        # cornice di carparo, interrotta dalla porticina sul fianco sinistro e ferma alla scala
        fuori = pl[:-1] if s < 0 else pl[1:]
        if s < 0:
            corsa(CP, [(-x, -0.22), (-x, 0.30)], zc, -0.10)
            fuori = [(-x, 1.25)] + fuori[1:]
        corsa(CP, fuori, zc, -0.10)
        dentro = [(a, d) for a, d in pl if d > 0.0]
        base = [(-x + 0.05, -0.05)] if s < 0 else [(x - 0.05, DA - 0.05)]
        casa = [(CH[0], SD), (CH[0], -0.05)] if s < 0 else [(CH[1], -0.05), (CH[1], SD)]
        lastra(PV, (base + scultura.scosta(dentro, -0.1) + casa) if s < 0 else (casa + scultura.scosta(dentro, -0.1) + base), ZP - 0.32, ZP)
    box(PV, CH[0] - 0.02, CH[1] + 0.02, ZP - 0.32, ZP, -0.42, SD)
    for k in range(2):                                      # due gradini davanti al portone: stimati
        box(CQ, -1.60, 1.60, ZP - 0.05, -0.155 + 0.155 * k, -0.45, DP + 0.62 - 0.32 * k)
    # porticina a lamelle nel fianco e sfiatatoio davanti
    with lato((-12.24, 0.33), (-12.24, 1.23)):
        z0 = terra(-12.3, 0.8) - 0.1
        box(NE, -0.44, 0.44, z0, -0.50, -0.05, 0.020)
        for z in np.arange(z0 + 0.14, -0.55, 0.075):
            box(NE, -0.40, 0.40, z, z + 0.035, 0.0, 0.036)
        box(GR, -0.62, 0.62, z0 - 0.2, z0 + 0.14, -0.05, 0.42)
    box(NE, -5.74, -5.18, -1.12, -0.88, TD_ - 0.05, TD_ + 0.010)
    for z in np.arange(-1.09, -0.90, 0.055):
        box(NE, -5.72, -5.20, z, z + 0.026, TD_, TD_ + 0.022)
    scala()
    mucchio()


def scala():
    """alzate basse e larghe di pietra fra due muretti di carparo a due livelli."""
    n = 10
    v = [(SD - 0.4, ZP - 0.02), (SD, ZP - 0.002)]
    for k in range(n):
        z, d = ZP - AL * (k + 1), SD + TP * k
        v += [(d, z), (d + TP, z)] if k < n - 1 else [(d, z - 0.5)]
    kit.wedge(GR, XG[0] - 0.05, XG[1] + 0.05, v + [(SD - 0.4, FONDO + 0.6)])
    for k in range(n - 1):                                  # ciglio tondo dei gradini
        z, d = ZP - AL * k, SD + TP * k
        kit.wedge(GR, *XG, [(d - 0.05, z - 0.045), (d + 0.024, z - 0.045), (d + 0.034, z - 0.022), (d + 0.024, z - 0.002), (d - 0.05, z + 0.001)])
    for x0, x1 in ((CH[0] - 0.02, XG[0]), (XG[1], CH[1] + 0.02)):
        box(CQ, x0, x1, FONDO + 0.5, -0.275, 1.90, 4.00)
        box(CQ, x0 - 0.01, x1 + 0.01, FONDO + 0.5, -0.785, 4.00, 4.76)
        box(CQ, x0 - 0.012, x1 + 0.012, -0.565, -0.270, 3.45, 4.015)
        box(CQ, x0 - 0.018, x1 + 0.018, -0.835, -0.775, 4.00, 4.775)
    lampione(XG[1] + 0.36, 4.33, -0.780)


def lampione(x, d, z):
    """lampioncino di ghisa verde col globo rosa."""
    lathe(GN, x, d, z, [(0.0, 0.125), (0.05, 0.125), (0.07, 0.10), (0.16, 0.075), (0.24, 0.085), (0.32, 0.105), (0.40, 0.075), (0.46, 0.055), (0.50, 0.066), (0.54, 0.048), (0.58, 0.040), (0.95, 0.034), (0.98, 0.044), (1.01, 0.034),
                        (1.96, 0.026), (2.00, 0.050), (2.04, 0.036), (2.09, 0.080), (2.13, 0.085)], seg=10)
    kit.ball(GL, x, z + 2.27, d, 0.155, seg=12)


def mucchio():
    """sedile di pietre a secco accanto al portone."""
    rng = np.random.default_rng(11)
    z = min(terra(-13.2, -0.4), terra(-12.4, -0.4)) - 0.10
    while z < -0.98:
        h, x = float(rng.uniform(0.10, 0.17)), -13.28 + float(rng.uniform(0, 0.08))
        while x < -12.40:
            w = min(float(rng.uniform(0.22, 0.46)), -12.30 - x)
            j = lambda: float(rng.uniform(-0.025, 0.025))
            d1 = -0.05 + j() * 1.6
            p = [(x + 0.02 + j(), d1 - 0.05), (x + w * 0.3, d1 + j()), (x + w * 0.75, d1 + 0.01 + j()), (x + w - 0.015, d1 - 0.06 + j())]
            v = [kit.P(a, z + b, c + e) for b, e in ((0.012, -0.02), (h * 0.5, 0.015), (h - 0.008, -0.03)) for a, c in p + [(x + w, DA - 0.02), (x, DA - 0.02)]]
            kit.add(PT, v, [[5, 4, 3, 2, 1, 0], [12, 13, 14, 15, 16, 17]] + [[r * 6 + i, r * 6 + (i + 1) % 6, r * 6 + 6 + (i + 1) % 6, r * 6 + 6 + i] for r in range(2) for i in range(6)])
            x += w
        z += h


# ---- sedie e tavolo ------------------------------------------------------------------------------------------------------------------------
def girata(x, d, gradi):
    a = math.radians(gradi)
    return lato((x - 0.5 * math.cos(a), d - 0.5 * math.sin(a)), (x + 0.5 * math.cos(a), d + 0.5 * math.sin(a)))


def sedia(x, d, gradi):
    """poltroncina bianca da giardino, a stecche."""
    with girata(x, d, gradi):
        z = ZP
        for a in (-0.24, 0.24):
            tube(PL, (a, z, 0.24), (a, z + 0.60, 0.20), 0.020, seg=4), tube(PL, (a, z, -0.26), (a * 0.92, z + 0.86, -0.32), 0.020, seg=4)
            box(PL, a - 0.03, a + 0.03, z + 0.60, z + 0.63, -0.30, 0.25)
        for k in range(4):
            box(PL, -0.23, 0.23, z + 0.40, z + 0.42, -0.20 + 0.11 * k, -0.115 + 0.11 * k)
            h = z + 0.48 + 0.10 * k
            box(PL, -0.21, 0.21, h, h + 0.075, -0.30 - 0.013 * k, -0.28 - 0.013 * k)


def tavolo(x, d):
    z = ZP
    box(PL, x - 0.80, x + 0.80, z + 0.70, z + 0.735, d - 0.45, d + 0.45)
    for a in (-0.68, 0.68):
        for b in (-0.34, 0.34):
            box(PL, x + a - 0.03, x + a + 0.03, z, z + 0.70, d + b - 0.03, d + b + 0.03)


def ombrellone(x, d):
    """ombrellone chiuso, stretto da un laccio."""
    cyl(PT, x, d, ZP, ZP + 0.70, 0.026, seg=6)
    n, prof = 15, [(0.55, 0.10), (0.58, 0.19), (0.85, 0.235), (1.10, 0.20), (1.22, 0.115), (1.30, 0.135), (1.62, 0.185), (1.95, 0.190), (2.30, 0.150), (2.46, 0.125), (2.50, 0.165), (2.62, 0.120), (2.72, 0.045), (2.80, 0.015)]
    v = []
    for h, r in prof:                                       # tela a pieghe, un po' girata
        for i in range(n):
            a = 2 * math.pi * i / n + 0.5 * h
            q = r * (1 + (0.24 if h < 2.4 else 0.10) * math.cos(5 * (a - 0.5 * h) + 1.1 * h) + 0.08 * math.cos(3 * a + 2.0))
            v.append(kit.P(x + q * math.cos(a), ZP + h + (0.05 * math.cos(2 * a) if h < 0.8 else 0.0), d + q * math.sin(a)))
    m = len(prof)
    kit.add(OM, v, [list(range(n))[::-1], list(range((m - 1) * n, m * n))] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m - 1) for i in range(n)])
    cyl(PL, x, d, ZP, ZP + 0.10, 0.24, 0.20, seg=10)


TAVOLI = ((-9.50, 1.75), (9.0, 2.0))


def giardino():
    for x, d in TAVOLI:
        tavolo(x, d)
    for x, d, g in ((-10.6, 1.7, -84), (-9.8, 2.75, 172), (-8.75, 0.85, 8), (-7.75, 1.95, 78), (-7.1, 2.75, 128), (8.5, 2.95, 190), (9.4, 1.0, -6), (10.3, 2.1, 98), (7.7, 1.9, -80)):
        sedia(x, d, g)
    with lato((-11.45, 0.10), (-10.05, 0.10)):              # panca sotto la finestra
        for k in range(3):
            box(PL, -0.68, 0.68, ZP + 0.42, ZP + 0.445, 0.04 + 0.13 * k, 0.14 + 0.13 * k), box(PL, -0.68, 0.68, ZP + 0.55 + 0.11 * k, ZP + 0.635 + 0.11 * k, 0.0, 0.025)
        for a in (-0.6, 0.6):
            box(PL, a - 0.03, a + 0.03, ZP, ZP + 0.82, 0.0, 0.05), box(PL, a - 0.03, a + 0.03, ZP, ZP + 0.42, 0.33, 0.38)
    ombrellone(-6.15, 2.70), ombrellone(11.35, 2.45)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        lastra(BI, [(-W, DR), (W, DR), (W, 0.0), (-W, 0.0)], FONDO, CIMA)
        for s in LAT:
            xc = XC[0] if s < 0 else XC[1]
            lastra(BI, [(s * XA, DZ), (s * XA, DA), (s * (W - 0.1), DA), (s * (W - 0.1), DR + 0.1), (xc, DR + 0.1), (xc, DZ)][::s], FONDO, 3.78)
            for a, b, c, e in (((XA - 0.22, XA, DZ, DA),) + (((abs(xc), XA, DZ, DZ + 0.22), (abs(xc), abs(xc) + 0.22, DZ, DR)))):
                box(BI, *tra(s, a, b), 3.7, 4.63, c, e)
            box(BI, *tra(s, W, XA), 3.7, 5.95 if s < 0 else 4.63, DA - 0.22, DA + 0.05)
            pl = bordo(s)
            corsa(BI, pl if len(pl) < 6 else [pl[i] for i in (0, 1, 4, 7, 10, 11, 12)] if s < 0 else [pl[i] for i in (0, 1, 2, 5, 8, 11, 12)], [(0.0, FONDO), (0.0, 0.08)], -0.24)
            x = abs(TX[0 if s < 0 else 1])
            c = abs(CH[0 if s < 0 else 1])
            lastra(PV, [(s * a, d) for a, d in ((x - 0.1, -0.7), (x - 0.1, TD_ - TR), (x - 0.5, TD_ - 0.5), (x - TR, TD_ - 0.1), (c, TD_ - 0.1), (c, -0.7))][::-s], ZP - 0.4, ZP)
        for x0, x1 in ((CH[0], XG[0]), (XG[1], CH[1])):
            box(CQ, x0, x1, FONDO + 0.5, -0.270, 1.90, 4.00)
            box(CQ, x0, x1, FONDO + 0.5, -0.775, 4.00, 4.76)
        box(PV, *CH, ZP - 0.4, ZP, -0.42, SD)
        for k in range(2):
            box(CQ, -1.60, 1.60, ZP - 0.05, -0.155 + 0.155 * k, -0.45, DP + 0.62 - 0.32 * k)
        for a, b in PILASTRI:
            box(BI, a, b, ZP - 0.1, 2.6, -0.1, DP)
        box(BI, -XL, XL, 2.72, 3.91, -0.1, DL + 0.1)
        striscia(GR, [[(x, ZP - AL * k, SD + TP * k) for x in XG] for k in (0, 10.5)], 0.7)
        for x, d in TAVOLI:
            box(PL, x - 0.8, x + 0.8, ZP, ZP + 0.72, d - 0.45, d + 0.45)
        cyl(GN, XG[1] + 0.36, 4.33, -0.785, 1.2, 0.10, seg=6)
        box(PT, -13.28, -12.24, FONDO + 0.5, -0.93, DA, -0.05)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
def stecche(nome, n=128, righe=16):
    """lamelle di persiana: luce sul filo, ombra sotto."""
    rng = np.random.default_rng(5)
    y = np.arange(n) * righe / n % 1.0
    luce = np.where(y < 0.30, 0.42, np.where(y < 0.42, 0.75, np.where(y < 0.86, 1.12, 1.45)))
    t = np.array(kit.COLORS[nome]) * (luce[:, None] * (1 + rng.uniform(-0.05, 0.05, (n, n))))[..., None]
    return salva(nome, np.clip(t, 0, 1), FILE)


FERMI = (BI, CP, CQ, PV, PS, TD, VE, MA, NE, FE, GN, GG, GR, PL, OM, LA, MR, RO)
VIA = (*GEMELLI, RG, IN)


def main():
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gbt.FILE = ldn.FILE = FILE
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
    for f in (lambda: [campata(s) for s in LAT], centro, trabeazione, loggia, corpo, ali, terrazza, giardino, masse):
        f()
        conta(getattr(f, "__name__", "campate"))
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-4.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1881, {
        RG: r(0.06, 0.0), PE: r(0.08, 0.0), IN: r(0.08, 0.0), VE: r(0.14, 0.0), FE: r(0.12, 0.01), MA: r(0.10, 0.0), NE: r(0.10, 0.0), GN: r(0.08, 0.0), GG: r(0.12, 0.0), GL: r(0.05, 0.0), PL: r(0.03, 0.0), PU: r(0.05, 0.0),
        TD: ("colature", 128, 0.20, (0.440, 0.490, 0.500)), OM: ("colature", 128, 0.22, (0.740, 0.705, 0.640)), PV: ("conci", 256, 7, 5, 0.070, 0.84, 0.06), LA: r(0.030, 0.0)})
    img[BI] = pietra(BI, 41, 0.013, (((0.875, 0.872, 0.858), 0.30), ((0.765, 0.755, 0.730), 0.22)), 0.006, n=256)
    img[CP] = pietra(CP, 42, 0.055, (((0.560, 0.450, 0.310), 0.35), ((0.330, 0.250, 0.160), 0.36)), 0.03)
    img[GR] = pietra(GR, 43, 0.050, (((0.630, 0.605, 0.550), 0.35), ((0.400, 0.375, 0.330), 0.34)), 0.04)
    img[RO] = pietra(RO, 44, 0.030, (((0.780, 0.690, 0.635), 0.30), ((0.600, 0.500, 0.440), 0.28)), 0.0)
    img[PT] = pietra(PT, 45, 0.080, (((0.520, 0.460, 0.365), 0.35), ((0.255, 0.205, 0.150), 0.38)), 0.05)
    img[MR] = pietra(MR, 46, 0.020, (((0.740, 0.600, 0.560), 0.30), ((0.850, 0.845, 0.830), 0.36)), 0.0)
    img[CQ] = ldn.carparo(CQ, 47, (0.630, 0.515, 0.370), 0.30, corsi=8, scuro=(0.56, 0.53, 0.49))
    img[PS] = stecche(PS)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-30, -20, -10, 0, 10, 20, 30) for d in (6.5, 14, 28)]
    p += [(x, d, ZP + 1.6) for x in (-11, -8, -5.2, -2, 0, 2, 5, 8, 11.5) for d in (1.0, 2.5)] + [(x, d, 5.4) for x in (-3.5, 0, 3.5) for d in (0.3,)]
    p += [(x, -26, terra(x, -24) + 1.7) for x in (-20, -12, -4, 4, 12, 20)] + [(x, d, terra(x, d) + 1.6) for x, d in ((-20, -5), (-20, -14), (21, -5), (21, -14), (-14.6, 1.0), (-19, 1), (19, 1), (0, -18.5), (-6, -18.5), (6, -18.5))]
    p += [(0, 6, 3), (-3, 1.4, 1.5), (3, 1.4, 1.5), (0, 20, 14), (-22, 8, 12), (22, 8, 12), (-22, -26, 12), (22, -26, 12), (0, -8, 28), (-15, -3, 5.6), (-15, -12, 5.6), (15, -3, 5.6), (15, -14, 5.6), (0, -19, 7), (-13, 5, 0), (0, 2.6, 0.6), (4.1, 6, 0.4), (-4.1, 6, 0.4), (-14, 2.0, -0.6)]
    return [(x, -5 - d, z - GIU) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
