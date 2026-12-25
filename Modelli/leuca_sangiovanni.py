"""
Villa Sangiovanni (Casina Fratelli Sangiovanni) a Santa Maria di Leuca, lungomare Cristoforo Colombo 45 (1877, arch. Carlo Luigi Arditi), com'è oggi:
palazzina bianca a due piani con lesene e riquadri, loggia al centro col balconcino tondo e la tenda blu, dietro la scala a farfalla coi gerani.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_sangiovanni.blend --python Modelli/leuca_sangiovanni.py [-- bozza]
    blender -b Modelli/leuca_sangiovanni.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite insieme, pianta dalle ortofoto (Tools/sorgenti/leuca_sangiovanni/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dal mare), d verso il mare (0 = filo delle lesene), z = 0 al piano di terra
davanti; GIU porta queste quote al terreno del gioco.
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
import leuca_colosso as lco  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from galatina_grazia import striscia, tra  # noqa: E402
from gallipoli_san_domenico import disco  # noqa: E402
from kit import box, cyl, lathe, tube  # noqa: E402
from leuca_daniele import lato, piana  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, lastra, nastro, solido  # noqa: E402

ID = "leuca_sangiovanni"
N, FILE = "lsg_", "leuca_sg_"
LAT = (-1, 1)

BI, BF, PE, PS, FE, FF, FW, FX, TE, TB, CT, FO, FG, FI, GR, PV, LA, TG, MT, CG, PO, NE, PB, SI, SF, OT, VE = (N + n for n in (
    "bianco", "bianco_fine", "persiane", "stecche", "ferro", "ferro_fine", "cancello", "cancello_fine", "tenda", "tenda_orlo", "cotto", "foglie", "foglie_fine", "fiori",
    "gradini", "pavimento", "lastrico", "tegole", "mattoni", "cemento", "portone", "nero", "porta_bianca", "siepe", "siepe_fine", "ottone", "vetri"))
GEMELLI = {BF: BI, FF: FE, FX: FW, SF: SI}                  # spariscono da lontano: li sostituiscono pezzi semplici
kit.COLORS.update({
    BI: (0.835, 0.835, 0.822), PE: (0.040, 0.105, 0.205), PS: (0.034, 0.090, 0.180), FE: (0.050, 0.053, 0.058), FW: (0.800, 0.800, 0.785), TE: (0.030, 0.050, 0.330),
    TB: (0.300, 0.500, 0.640), CT: (0.560, 0.255, 0.130), FO: (0.110, 0.185, 0.065), FG: (0.165, 0.265, 0.085), FI: (0.700, 0.140, 0.260), GR: (0.560, 0.540, 0.495), PV: (0.610, 0.590, 0.545),
    LA: (0.780, 0.780, 0.760), TG: (0.450, 0.330, 0.225), MT: (0.500, 0.250, 0.150), CG: (0.560, 0.510, 0.440), PO: (0.050, 0.055, 0.070), NE: (0.030, 0.030, 0.032), PB: (0.740, 0.730, 0.680),
    SI: (0.120, 0.175, 0.060), OT: (0.420, 0.330, 0.160), VE: (0.700, 0.690, 0.640)})
kit.TILE.update({BI: 5.0, PE: 1.0, PS: 0.80, FE: 1.0, FW: 1.0, TE: 1.0, TB: 1.0, CT: 1.0, FO: 0.7, FG: 0.7, FI: 0.5, GR: 1.8, PV: 3.0, LA: 4.0, TG: 1.0, MT: 1.0, CG: 1.2, PO: 1.0, NE: 1.0, PB: 1.0,
                 SI: 1.1, OT: 1.0, VE: 1.0})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-8.0, -5.0), (8.0, -5.0)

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


GIU = 0.03                                                  # differenza fra le quote delle foto e il terreno nel punto del luogo


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


def _prepara():
    """gli altri modelli importati portano le loro quote e i loro materiali: qui valgono questi."""
    kit.P = _punto
    gbt.FILE = ldn.FILE = lco.FILE = FILE
    lco.PS, lco.PE = PS, PE


_prepara()


def terra(x, d):
    """quota del terreno del gioco, nelle misure delle foto."""
    return _suolo(x, d) + GIU


# ---- misure --------------------------------------------------------------------------------------------------------------------------------
W, D = 7.885, 16.25                                         # mezza facciata e profondita', al filo delle lesene
R, MU, INC = 0.04, -0.04, -0.068                            # sporgenza delle lesene, filo del muro, fondo dei riquadri
WT, DT = W + 0.08, 0.08                                     # piano terra, un palmo piu' in fuori
FONDO = -2.2
ZM, ZP = 3.60, 3.86                                         # sotto il marcapiano; pavimento del primo piano
ZL, ZT, CIMA = 7.70, 8.42, 9.41                             # sotto l'architrave, piano del tetto, cima dell'attico
XL, XE = 2.405, 2.863                                       # loggia: mezza luce; bordo esterno della lesena
LG = 2.55                                                   # profondita' della loggia
LES = ((0.0, 0.44), (5.00, 5.44), (8.38, 8.82), (11.10, 11.50), (D - 0.44, D))        # lesene dei fianchi, dalla facciata
MARCA = [(0.08, ZM - 0.04), (0.094, ZM), (0.108, 3.64), (0.135, 3.67), (0.160, 3.70), (0.166, 3.72), (0.166, 3.755), (0.10, 3.79), (0.04, 3.83), (0.03, ZP - 0.004), (0.0, ZP)]
TRAB = [(0.0, ZL - 0.02), (0.020, 7.705), (0.020, 7.800), (0.045, 7.830), (0.070, 7.872), (0.075, 7.910), (0.0, 7.930), (0.0, 8.130), (0.030, 8.150), (0.060, 8.205), (0.140, 8.250), (0.160, 8.300),
        (0.240, 8.330), (0.250, 8.405), (0.275, 8.430), (0.290, 8.475), (0.290, 8.500), (0.0, 8.560), (0.0, 9.235), (0.030, 9.265), (0.090, 9.305), (0.137, 9.355), (0.137, 9.385), (0.0, CIMA)]


# ---- piano nobile: lo stesso disegno sui quattro lati ----------------------------------------------------------------------------------------
def mostra(c, w, z0, z1, d, largo=0.185, alto=0.21):
    """cornice di una finestra: due fasce e la cimasa."""
    for s in LAT:
        box(BF, *sorted((c + s * w, c + s * (w + largo))), z0, z1 + 0.09, d - 0.05, d + 0.040)
        box(BF, *sorted((c + s * w, c + s * (w + 0.055))), z0, z1 + 0.055, d - 0.05, d + 0.022)
    box(BF, c - w, c + w, z1, z1 + 0.09, d - 0.05, d + 0.040)
    e = w + largo
    corsa(BF, [(c - e, d - 0.02), (c - e, d), (c + e, d), (c + e, d - 0.02)], [(0.040, z1 + 0.085), (0.052, z1 + 0.105), (0.085, z1 + 0.145), (0.092, z1 + alto - 0.025), (0.040, z1 + alto)], -0.05)


def chiusa(c, w, z0, z1, d):
    """persiane accostate, con un fondo scuro: fra le due ante non si vede il muro."""
    box(PS, c - w, c + w, z0, z1, d - 0.04, d + 0.002)
    lco.chiusa(c, w, z0, z1, d)


def parete(m, les, campi, porte=(), piccole=(), foro=None, vuoto=()):
    """un lato del primo piano nel piano di lavoro corrente. campi: (centro finestra, mezza luce, [riquadri], (campo sopra))."""
    fori, z0, z1 = [], 4.41, 6.46
    for c, w, riq, campo in campi:
        porta = c in porte
        fori.append((rett(c - w, c + w, ZP if porta else z0, z1), MU - 0.17))
        fori.append((rett(*campo, 6.88, 7.50), INC))
        for a, b in riq:
            fori.append((rett(a, b, 4.42, 7.50), INC))
            kit.wedge(BF, a, b, [(INC - 0.01, 4.42), (MU, 4.42), (INC, 4.53), (INC - 0.01, 4.53)])
    fori += [(rett(c - w, c + w, a, b), MU - 0.10) for c, w, a, b in piccole]
    if foro:
        fori.append((foro, None))
    solido(BI, rett(-m, m, ZM, ZL + 0.6), fori, -0.42, MU)
    for a, b in les:
        box(BI, a, b, ZP - 0.02, ZL + 0.02, -0.1, 0.0)
    for c, w, riq, campo in campi:
        porta = c in porte
        q = (campo[1] - campo[0]) / 2 - 0.135
        g = (campo[0] + campo[1]) / 2
        box(BI, g - q, g + q, 7.00, 7.37, INC - 0.05, MU + 0.004)
        mostra(c, w, ZP if porta else z0, z1, MU)
        if not porta:
            chiusa(c, w, z0, z1, MU - 0.125)
    for c, w, a, b in piccole:                              # finestrelle dei bagni, aggiunte dopo
        box(PB, c - w, c + w, a, b, MU - 0.15, MU - 0.075)
        nastro(BF, rett(c - w - 0.03, c + w + 0.03, a - 0.03, b + 0.03) + [(c - w - 0.03, a - 0.03)], 0.06, MU - 0.05, MU + 0.02)
        box(BF, c - 0.02, c + 0.02, a, b, MU - 0.1, MU - 0.055)


CAMPO = lambda c, h=0.835: (c - h, c + h)


def davanti():
    m = W
    campi = [(s * 4.94, 0.635, [tra(s, 5.94, 7.25), tra(s, 3.00, 3.93)], CAMPO(s * 4.915)) for s in LAT]
    parete(m, [(-W, -W + 0.44), (-XE, -XL), (XL, XE), (W - 0.44, W)], campi, foro=rett(-XL, XL, ZP, 7.26))
    # piano terra: il portone largo nella sua cornice, due finestre dove c'erano le porte
    fori = [(rett(s * 4.93 - 0.622, s * 4.93 + 0.622, 0.75, 2.69), DT - 0.20) for s in LAT] + [(rett(-0.855, 0.855, 0.05, 2.68), DT - 0.24)]
    fori += [(rett(*tra(s, 1.02, 1.80), 0.22, 2.64), DT - 0.026) for s in LAT]
    solido(BI, rett(-WT, WT, FONDO, ZM + 0.05), fori, -0.42, DT)
    for s in LAT:
        c = s * 4.93
        mostra(c, 0.622, 0.75, 2.69, DT, 0.185, 0.18)
        box(BF, c - 0.86, c + 0.86, 0.66, 0.75, DT - 0.05, DT + 0.06)
        chiusa(c, 0.622, 0.75, 2.69, DT - 0.15)
        box(BF, *tra(s, 1.83, 1.99), 0.05, 2.82, DT - 0.05, DT + 0.030)
    box(BF, -1.99, 1.99, 2.69, 2.82, DT - 0.05, DT + 0.030)
    corsa(BF, [(-1.99, DT - 0.02), (-1.99, DT), (1.99, DT), (1.99, DT - 0.02)], [(0.030, 2.80), (0.060, 2.83), (0.060, 2.855), (0.030, 2.87)], -0.05)
    box(NE, -0.85, 0.85, 0.05, 2.68, DT - 0.28, DT - 0.21)
    for s in LAT:                                           # portone a due battenti, tre specchi per parte
        a, b = tra(s, 0.008, 0.85)
        box(PO, a, b, 0.05, 2.68, DT - 0.27, DT - 0.19)
        for z0, z1 in ((0.20, 0.86), (0.98, 1.80), (1.92, 2.56)):
            box(PO, a + 0.12, b - 0.12, z0, z1, DT - 0.2, DT - 0.165)
    tube(OT, (0.09, 1.20, DT - 0.15), (0.09, 1.32, DT - 0.15), 0.014, seg=5)
    for x in (-2.62, 2.62):                                 # faretti a muro
        box(CT, x - 0.05, x + 0.05, 1.72, 1.92, DT - 0.02, DT + 0.09)
    loggia()
    balcone()


def loggia():
    """la stanza aperta dietro il balcone, oggi senza le due colonne."""
    z1 = 7.36
    solido(BI, rett(-XL - 0.3, XL + 0.3, ZM, z1 + 0.2), [(rett(-0.62, 0.62, ZP, 6.06), -LG - 0.12)], -LG - 0.35, -LG)
    for s in LAT:
        box(BI, *tra(s, XL, XL + 0.3), ZM, z1 + 0.2, -LG - 0.1, -0.35)
    box(BI, -XL - 0.3, XL + 0.3, z1, z1 + 0.2, -LG - 0.1, -0.40)
    box(PV, -XL, XL, ZM, ZP, -LG - 0.05, 0.02)
    for s in LAT:
        box(BF, *tra(s, 0.62, 0.82), ZP, 6.30, -LG - 0.05, -LG + 0.03)
        box(PB, *tra(s, 0.006, 0.61), ZP, 6.05, -LG - 0.16, -LG - 0.07)
        for a, b in ((3.98, 4.75), (4.87, 5.94)):
            box(PB, *tra(s, 0.11, 0.51), a, b, -LG - 0.08, -LG - 0.045)
    box(BF, -0.62, 0.62, 6.06, 6.30, -LG - 0.05, -LG + 0.03)
    corsa(BF, [(-0.82, -LG - 0.02), (-0.82, -LG), (0.82, -LG), (0.82, -LG - 0.02)], [(0.03, 6.29), (0.045, 6.33), (0.075, 6.37), (0.11, 6.42), (0.115, 6.47), (0.03, 6.50)], -0.05)
    with lato((-XL, -0.35), (-XL, -LG)):                    # applique tonda sulla spalla di sinistra
        disco(FW, 0.40, 5.86, 0.15, -0.02, 0.05, 14)
        disco(VE, 0.40, 5.86, 0.115, 0.04, 0.085, 14)
    # tenda blu arrotolata in alto, con la frangia a onde
    x0, x1 = -XL + 0.03, XL - 0.03
    tube(FE, (x0, 7.20, -0.20), (x1, 7.20, -0.20), 0.055, seg=8)
    v = [(-0.24, 7.245), (-0.12, 7.245), (0.10, 7.02), (0.10, 6.995), (-0.24, 7.12)]
    kit.wedge(TE, x0, x1, v)
    n = 22
    p = (x1 - x0) / n
    onda = [(x0, 7.02), (x0, 6.82)]
    for k in range(n):
        onda += [(x0 + p * (k + t), 6.82 - 0.035 * math.sin(math.pi * t)) for t in (0.5, 1.0)]
    kit.prism(TE, onda + [(x1, 7.02)], 0.082, 0.102)
    nastro(TB, onda[1:], 0.018, 0.080, 0.108)
    box(TB, x0, x1, 6.905, 6.918, 0.09, 0.106)


BX, BD, BR = 2.65, 1.15, 0.45                               # balcone: mezza larghezza, sporgenza, raggio degli angoli


def orlo(o=0.0, n=7):
    """filo del balcone, da sinistra a destra, con gli angoli tondi; o = quanto fuori."""
    r, x, d = BR + o, BX - BR, BD - BR
    a = [(-x - r * math.cos(t), d + r * math.sin(t)) for t in (math.pi / 2 * k / n for k in range(n + 1))]
    return [(-BX - o, 0.0)] + a + [(-q, e) for q, e in a[::-1]] + [(BX + o, 0.0)]


def cerchio(x, z, r, n=16):
    return [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]


def balcone():
    pl = orlo()
    corsa(BI, pl, [(-0.05, 3.555), (0.0, 3.575), (0.030, 3.600), (0.050, 3.640), (0.075, 3.670), (0.100, 3.700), (0.106, 3.720), (0.106, 3.755), (0.040, 3.790), (0.0, 3.830), (0.0, 4.39)], -0.14)
    lastra(BI, scultura.scosta(pl, -0.05), 3.56, ZP - 0.01)
    lastra(PV, scultura.scosta(pl, -0.12), ZP - 0.1, ZP)
    g = orlo(-0.07)
    corsa(FE, g, [(0.018, 4.725), (0.022, 4.74), (0.018, 4.755)], -0.018)
    pos = [((x, BD - 0.07), None) for x in (-1.90, -0.95, 0.0, 0.95, 1.90)] + [((s * (BX - 0.07), 0.30), s) for s in LAT]
    for (x, d), s in pos:
        if s is None:
            nastro(FF, cerchio(x, 4.555, 0.150), 0.022, d - 0.011, d + 0.011)
            piana(FE, rett(x - 0.03, x + 0.03, 4.39, 4.73), d)
        else:
            with lato(*(((x, 0.0), (x, 0.60)) if s < 0 else ((x, 0.60), (x, 0.0)))):
                nastro(FF, cerchio(0.0, 4.555, 0.150), 0.022, -0.011, 0.011)
    for k, x in enumerate((-2.15, -1.42, -0.48, 0.48, 1.42, 2.15)):
        fioriera(x, 4.39, BD - 0.075 - (0.05 if abs(x) > 2 else 0.0), 0.44 if abs(x) < 2 else 0.30, 40 + k, 0 if abs(x) < 2 else (38 if x < 0 else -38))


def fianco(s):
    """fianchi: quattro campate disuguali; le distanze sono dalla facciata."""
    p, q = ((-W, -D), (-W, 0.0)) if s < 0 else ((W, 0.0), (W, -D))
    with lato(p, q) as m:
        u = lambda t: -m + t if s > 0 else m - t
        c = lambda a, b: tuple(sorted((u(a), u(b))))
        campi = [(u(2.67), 0.525, [c(0.60, 1.79), c(3.52, 4.80)], c(1.98, 3.36)), (u(6.88), 0.525, [c(5.60, 6.03), c(7.73, 8.22)], c(6.19, 7.57)),
                 (u(9.95), 0.50, [], c(9.27, 10.63)), (u(13.65), 0.525, [c(14.50, 15.62)] + ([c(11.70, 12.80)] if s > 0 else []), c(12.96, 14.34))]
        parete(m, [c(*l) for l in LES], campi, piccole=[(u(10.86), 0.17, 4.70, 5.59), (u(12.14), 0.20, 4.70, 5.59)] if s < 0 else ())
    p, q = ((-WT, -D - 0.08), (-WT, DT)) if s < 0 else ((WT, DT), (WT, -D - 0.08))
    with lato(p, q) as m:
        u = lambda t: -m + t + 0.08 if s > 0 else m - t - 0.08
        basse = [(2.70, 0.50, 1.45, 2.60), (9.60, 0.45, 1.55, 2.62), (13.30, 0.52, 1.55, 2.62)] if s < 0 else [(6.98, 0.43, 1.25, 2.21), (2.70, 0.43, 1.25, 2.21)]
        solido(BI, rett(-m, m, FONDO, ZM + 0.05), [(rett(u(t) - w, u(t) + w, a, b), -0.10) for t, w, a, b in basse], -0.42, 0.0)
        for t, w, a, b in basse:
            box(PB, u(t) - w, u(t) + w, a, b, -0.16, -0.085)
            box(BF, u(t) - 0.02, u(t) + 0.02, a, b, -0.1, -0.06)
            for z in np.arange(a + 0.08, b - 0.05, 0.10):   # stecche delle ante basse
                box(BF, u(t) - w + 0.06, u(t) + w - 0.06, z, z + 0.035, -0.09, -0.070)
            box(BF, u(t) - w - 0.07, u(t) + w + 0.07, b, b + 0.075, -0.05, 0.035)
        if s < 0:
            for t in (12.10, 14.80):
                lanterna(u(t), 2.27)


def lanterna(x, z):
    """lanterna di terracotta traforata appesa al muro."""
    lathe(CT, x, 0.10, z, [(0.0, 0.085), (0.03, 0.095), (0.05, 0.080), (0.27, 0.080), (0.29, 0.100), (0.31, 0.098), (0.38, 0.050), (0.42, 0.028), (0.45, 0.035), (0.475, 0.012)], seg=8)
    for a in (-1, 1):
        for h in (0.09, 0.18):
            box(NE, x + a * 0.022 - 0.014, x + a * 0.022 + 0.014, z + h, z + h + 0.06, 0.165, 0.184)
    box(CT, x - 0.03, x + 0.03, z + 0.12, z + 0.34, -0.02, 0.05)


def dietro():
    """retro: porta al centro in cima alla scala, due finestre."""
    with lato((W, -D), (-W, -D)) as m:                      # qui u = -x
        campi = [(s * 4.88, 0.625, [tra(s, 5.92, 7.20), tra(s, 3.00, 3.92)], CAMPO(s * 4.88)) for s in LAT]
        campi.append((0.0, 0.62, [tra(s, 1.06, 2.20) for s in LAT], CAMPO(0.0, 0.82)))
        parete(m, [(-W, -W + 0.44), (-XE, -XL), (XL, XE), (W - 0.44, W)], campi, porte=(0.0,))
        for s in LAT:                                       # porta blu a due ante e, davanti, i cancelletti bianchi aperti
            lco.persiana(*tra(s, 0.006, 0.615), ZP, 6.45, MU - 0.13)
        box(PS, -0.61, 0.61, ZP, 6.45, MU - 0.165, MU - 0.128)
        # campanella di ottone sul suo braccetto, lampada blu
        x = -1.92
        tube(FE, (x, 7.02, MU), (x, 7.10, 0.30), 0.013, seg=5)
        tube(FE, (x, 6.70, MU), (x, 7.06, 0.22), 0.010, seg=5)
        tube(FE, (x, 7.10, 0.29), (x, 6.60, 0.29), 0.007, seg=4)
        lathe(OT, x, 0.29, 6.33, [(0.0, 0.125), (0.02, 0.122), (0.06, 0.092), (0.14, 0.074), (0.21, 0.066), (0.25, 0.040), (0.29, 0.015)], seg=12)
        disco(PE, -1.55, 6.72, 0.16, MU - 0.02, MU + 0.05, 12)
        disco(VE, -1.55, 6.72, 0.10, MU + 0.02, MU + 0.075, 10)
    with lato((WT, -D - 0.08), (-WT, -D - 0.08)) as m:
        box(BI, -m, m, FONDO, ZM + 0.05, -0.42, 0.0)
        box(BI, 5.4, m, FONDO, terra(-7, -D) + 0.24, -0.1, 0.022)
    for s in LAT:
        cancelletto(s)


def cancelletto(s):
    """anta di ferro bianco, spalancata: bacchette e due fasce a girali."""
    a = math.radians(104)
    p, q = (-s * 0.62, -D - 0.02), (-s * (0.62 - 0.60 * math.cos(a)), -D - 0.02 - 0.60 * math.sin(a))
    with lato(*((q, p) if s < 0 else (p, q))) as m:
        z0, z1 = ZP + 0.04, 6.42
        for x in (-m, m):
            box(FW, x - 0.018, x + 0.018, z0, z1, -0.018, 0.018)
        for z in (z0, 4.86, 5.03, z1 - 0.16, z1 - 0.02):
            box(FW, -m, m, z, z + 0.022, -0.014, 0.014)
        for k in range(1, 6):
            x = -m + 2 * m * k / 6
            for h0, h1 in ((z0, 4.86), (5.03, z1 - 0.16)):
                box(FX, x - 0.008, x + 0.008, h0, h1, -0.008, 0.008)
        for k in range(3):
            x = -m + 2 * m * (k + 0.5) / 3
            nastro(FX, cerchio(x, 4.955, 0.062, 10), 0.012, -0.006, 0.006)
            nastro(FX, cerchio(x, z1 - 0.08, 0.055, 10), 0.012, -0.006, 0.006)
        piana(FW, rett(-m, m, z0, 4.86), 0.0), piana(FW, rett(-m, m, 5.03, z1 - 0.16), 0.0)


def giro():
    """filo delle lesene tutto attorno, coi risalti: da meta' retro, girando da sinistra a destra di chi guarda da fuori."""
    lati = ((((W, -D), (-W, -D)), ((0.0, 0.44), (W - XE, W - XL), (W + XL, W + XE), (2 * W - 0.44, 2 * W))), (((-W, -D), (-W, 0.0)), [(D - b, D - a) for a, b in LES[::-1]]),
            (((-W, 0.0), (W, 0.0)), ((0.0, 0.44), (W - XE, W - XL), (W + XL, W + XE), (2 * W - 0.44, 2 * W))), (((W, 0.0), (W, -D)), LES))
    pl = []
    for (p, q), les in lati:
        l = math.dist(p, q)
        t = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
        n = (-t[1], t[0])                                   # verso fuori
        for a, b in les:
            for u, dentro in ((a, a > 0.01), (b, False)) if a > 0.01 else ((b, False),):
                w = [(u, MU), (u, 0.0)] if dentro else [(u, 0.0), (u, MU)]
                if b > l - 0.01 and not dentro:
                    w = [(u, 0.0)]
                pl += [(p[0] + t[0] * k + n[0] * o, p[1] + t[1] * k + n[1] * o) for k, o in w]
    k = next(i for i, (x, d) in enumerate(pl) if x < 0 and abs(d + D - 0.04) < 0.01)          # si apre a meta' della campata di mezzo del retro
    pl = pl[k:] + pl[:k]
    return [(0.0, -D - MU)] + pl + [(0.0, -D - MU)]


def cornici():
    corsa(BI, giro(), TRAB, -0.30)
    corsa(BI, [(0.0, -D), (-W, -D), (-W, 0.0), (W, 0.0), (W, -D), (0.0, -D)], MARCA, -0.30)


def tetto():
    lastra(LA, [(-W + 0.2, -D + 0.2), (W - 0.2, -D + 0.2), (W - 0.2, -0.2), (-W + 0.2, -0.2)], ZT - 0.25, ZT)
    box(LA, -6.1, -4.9, ZT - 0.1, ZT + 1.25, -11.75, -10.6)     # casotto e comignoli: posti dall'aerea, altezze dalle foto
    box(LA, -6.2, -4.8, ZT + 1.25, ZT + 1.35, -11.85, -10.5)
    for x, d, z, mat in ((-2.2, -14.95, 10.95, CG), (5.4, -13.3, 10.60, MT)):
        box(mat, x - 0.38, x + 0.38, ZT - 0.1, z - 0.55, d - 0.30, d + 0.30)
        box(NE, x - 0.30, x + 0.30, z - 0.56, z - 0.06, d - 0.22, d + 0.22)
        for k in range(3):
            box(mat, x - 0.38, x + 0.38, z - 0.52 + 0.17 * k, z - 0.44 + 0.17 * k, d - 0.30, d + 0.30)
        box(mat, x - 0.43, x + 0.43, z - 0.07, z, d - 0.35, d + 0.35)
    for x, d in ((-2.9, -3.0), (4.9, -7.2)):
        cyl(LA, x, d, ZT - 0.1, ZT + 0.75, 0.09, seg=8)


# ---- verde e cotto -------------------------------------------------------------------------------------------------------------------------
def girata(x, d, gradi):
    a = math.radians(gradi)
    return lato((x - 0.5 * math.cos(a), d - 0.5 * math.sin(a)), (x + 0.5 * math.cos(a), d + 0.5 * math.sin(a)))


def palla(mat, x, z, d, rx, rz, rd, rng, giri=4, seg=7):
    """cuore bitorzoluto di un cespo."""
    v = []
    for j in range(1, giri):
        f = math.pi * j / giri
        for i in range(seg):
            a, k = 2 * math.pi * (i + 0.5 * j) / seg, float(rng.uniform(0.80, 1.05))
            v.append(kit.P(x + rx * k * math.sin(f) * math.cos(a), z + rz * k * math.cos(f), d + rd * k * math.sin(f) * math.sin(a)))
    v += [kit.P(x, z + rz * 0.95, d), kit.P(x, z - rz * 0.8, d)]
    t, g = len(v) - 2, len(v) - 1
    f = [[j * seg + (i + 1) % seg, j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg] for j in range(giri - 2) for i in range(seg)]
    f += [[t, i, (i + 1) % seg] for i in range(seg)] + [[g, (giri - 2) * seg + (i + 1) % seg, (giri - 2) * seg + i] for i in range(seg)]
    kit.add(mat, v, f)


def chioma(x, z, d, rx, rz, rd, seme, fiori=5, n=34, r=0.075):
    """cespo di gerani: un cuore scuro, foglie tonde rivolte in fuori, qualche fiore."""
    rng = np.random.default_rng(seme)
    palla(FO, x, z, d, rx * 0.86, rz * 0.86, rd * 0.86, rng)
    for k in range(n + fiori):
        u = rng.normal(size=3)
        u[1] = u[1] * 0.8 + 0.15 if k < n else abs(u[1]) + 0.3
        u /= np.linalg.norm(u)
        c = np.array([x + rx * 0.92 * u[0], z + rz * 0.92 * u[1], d + rd * 0.92 * u[2]])
        if k >= n:
            kit.ball(FI, float(c[0] + u[0] * 0.03), float(c[1] + u[1] * 0.03), float(c[2] + u[2] * 0.03), 0.030, seg=5)
            continue
        w = u + rng.normal(size=3) * 0.45                   # la foglia guarda in fuori, un po' storta
        w /= np.linalg.norm(w)
        q = np.cross(w, rng.normal(size=3))
        q /= np.linalg.norm(q)
        t, h = np.cross(w, q), r * float(rng.uniform(0.75, 1.25))
        p = [kit.P(*(c + w * 0.012 + (q * math.cos(a) + t * math.sin(a)) * h * (1.0 if i else 0.75))) for i, a in enumerate(2 * math.pi * i / 5 for i in range(5))]
        kit.add(FG, p + [kit.P(*(c - w * 0.004))], [[0, 1, 2, 3, 4], [4, 3, 2, 1, 0]])


def fioriera(x, z, d, l, seme, gradi=0, alto=0.17):
    """cassetta di terracotta coi gerani."""
    with girata(x, d, gradi):
        w = l / 2
        for a, b, h in ((0.92, 0.075, 0.0), (1.0, 0.085, alto - 0.035)):
            kit.prism(CT, [(-w * a, z + h), (w * a, z + h), (w * (a + 0.04), z + (alto - 0.03 if h == 0 else alto)), (-w * (a + 0.04), z + (alto - 0.03 if h == 0 else alto))], -b, b)
        chioma(0.0, z + alto + 0.07, 0.0, w * 1.10, 0.15, 0.15, seme, 5, round(56 * l))


def vaso(x, z, d, r, seme, fiori=6):
    """ciotola di terracotta coi gerani."""
    lathe(CT, x, d, z, [(0.0, r * 0.62), (0.02, r * 0.66), (r * 0.70, r * 0.94), (r * 0.76, r * 1.04), (r * 0.92, r * 1.04), (r * 0.92, r * 0.80)], seg=10)
    chioma(x, z + r * 1.20, d, r * 1.55, r * 0.95, r * 1.55, seme, fiori, round(190 * r))


def siepe(p, q, largo, alto, seme, passo=0.42):
    """siepe tosata un po' mossa, che segue il terreno; alto = sopra il terreno."""
    rng = np.random.default_rng(seme)
    l = math.dist(p, q)
    n = max(2, int(l / passo))
    t = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
    u = (-t[1], t[0])
    j = lambda e=0.06: float(rng.uniform(-e, e))
    prof = [(-0.42, 0.0), (-0.50, 0.32), (-0.49, 0.68), (-0.40, 0.92), (0.0, 1.0), (0.40, 0.92), (0.49, 0.68), (0.50, 0.32), (0.42, 0.0)]
    v, f, m = [], [], len(prof)
    for k in range(n + 1):
        c = (p[0] + t[0] * l * k / n, p[1] + t[1] * l * k / n)
        z = terra(*c)
        for a, h in prof:
            o = a * largo * (1 + j(0.20))
            v.append(kit.P(c[0] + u[0] * o + t[0] * j(0.10) * (0 < k < n), z - 0.15 if h == 0 else z + alto * h + j(0.07), c[1] + u[1] * o + t[1] * j(0.10) * (0 < k < n)))
    f = [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in range(n) for i in range(m - 1)] + [list(range(m))[::-1], [n * m + i for i in range(m)]]
    kit.add(SI, v, f)
    for k in range(int(l * 26)):                             # ciuffi che escono dal taglio
        s, h = float(rng.uniform(0, l)), float(rng.uniform(0.15, 1.0)) if k % 3 else 1.0
        lat = float(rng.choice([-1, 1])) if h < 0.9 else float(rng.uniform(-0.8, 0.8))
        c = (p[0] + t[0] * s + u[0] * lat * 0.47 * largo, p[1] + t[1] * s + u[1] * lat * 0.47 * largo)
        z, r = terra(*c) + alto * h * 0.97, float(rng.uniform(0.07, 0.12))
        n = np.array([u[0] * lat + j(0.5), 0.9 if h > 0.85 else 0.35, u[1] * lat + j(0.5)])
        n /= np.linalg.norm(n)
        a = np.cross(n, rng.normal(size=3))
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        k0 = np.array([c[0], z, c[1]]) + n * 0.035
        w = [k0 + a * r, k0 + b * r * 0.8, k0 - a * r, k0 - b * r * 0.8]
        kit.add(SF, [kit.P(*e) for e in w], [[0, 1, 2, 3], [3, 2, 1, 0]])


# ---- scala a farfalla ----------------------------------------------------------------------------------------------------------------------
I0, I1, I2 = (1.60, -17.60), (3.45, -18.85), (1.80, -20.10)  # muretto di dentro: in cima, al pianerottolo, in fondo
LAR = 1.75                                                  # larghezza della rampa col muretto di fuori
ZC, ZB = 2.31, 1.00                                         # pianerottolo d'angolo e piazzetta in fondo
CX, CD0, CD1 = 5.90, -18.00, -19.95                         # muro d'angolo


def verso(p, q):
    l = math.dist(p, q)
    return ((q[0] - p[0]) / l, (q[1] - p[1]) / l), l


T1, L1 = verso(I0, I1)                                      # rampa alta, scendendo verso l'angolo
T2, L2 = verso(I1, I2)                                      # rampa bassa, scendendo verso il centro
F1, F2 = (-T1[1], T1[0]), (-T2[1], T2[0])                   # da dentro verso fuori
if F1[1] < 0:
    F1 = (-F1[0], -F1[1])
if F2[1] > 0:
    F2 = (-F2[0], -F2[1])


def sul(p, t, f, a, b):
    return (p[0] + t[0] * a + f[0] * b, p[1] + t[1] * a + f[1] * b)


def pezzo(mat, s, pianta, z0, z1):
    """lastra pensata per il lato destro e portata anche a sinistra; gira la pianta se serve."""
    pl = [(s * x, d) for x, d in pianta]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pl, pl[1:] + pl[:1])) < 0:
        pl = pl[::-1]
    lastra(mat, pl, z0, z1)


def muretto(s, p, q, spesso, zb, z0, z1, mat=None):
    """muro fra due punti in pianta con la cima inclinata da z0 a z1."""
    t, _ = verso(p, q)
    n = (-t[1] * spesso / 2, t[0] * spesso / 2)
    v = [kit.P(s * (c[0] + k * n[0]), z, c[1] + k * n[1]) for z_ in (0, 1) for c, h in ((p, z0), (q, z1)) for k in (-1, 1) for z in ((zb, h)[z_],)]
    f = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    kit.add(mat or BI, v, f)


def cappello(x0, x1, d0, d1, z):
    """pilastrino con la cimasa sagomata: qui solo la cimasa."""
    corsa(BF, [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)], [(0.0, z - 0.17), (0.020, z - 0.155), (0.030, z - 0.115), (0.070, z - 0.070), (0.075, z - 0.020), (0.0, z)], -0.08)


N1, N2 = 9, 8
A1, A2 = (ZP - ZC) / N1, (ZC - ZB) / N2                     # alzate
P1, P2 = 0.27, 0.29                                         # pedate
SC1 = L1 - P1 * (N1 - 1)                                    # dove comincia la rampa alta


def gradini(s, mat=None):
    mat = mat or GR
    for k in range(N1 - 1):
        a, z = SC1 + P1 * k, ZP - A1 * (k + 1)
        pezzo(mat, s, [sul(I0, T1, F1, a, 0.0), sul(I0, T1, F1, a + P1 + 0.02, 0.0), sul(I0, T1, F1, a + P1 + 0.02, LAR), sul(I0, T1, F1, a, LAR)], z - 0.40, z)
    for k in range(N2 - 1):
        a, z = P2 * k, ZC - A2 * (k + 1)
        pezzo(mat, s, [sul(I1, T2, F2, a, 0.0), sul(I1, T2, F2, a + P2 + 0.02, 0.0), sul(I1, T2, F2, a + P2 + 0.02, LAR), sul(I1, T2, F2, a, LAR)], z - 0.40, z)


OA, OB = (3.15, -16.45), (5.20, -18.05)                     # muretto di fuori della rampa alta
OC, OE = (4.95, -19.95), sul(I1, T2, F2, 2.10, LAR)         # e della rampa bassa


def scala():
    sotto = FONDO + 1.0
    # pianerottolo in cima e il suo muro davanti
    lastra(PV, [(-I0[0], I0[1]), (I0[0], I0[1]), (2.75, -D), (-2.75, -D)], ZP - 0.35, ZP)
    box(BI, -I0[0] - 0.1, I0[0] + 0.1, sotto, ZP - 0.02, I0[1] - 0.12, I0[1] + 0.12)
    for s in LAT:
        pezzo(PV, s, [I0, (I0[0], -D), OA, sul(I0, T1, F1, SC1, LAR), sul(I0, T1, F1, SC1, 0.0)], ZP - 0.35, ZP)
        gradini(s)
        pezzo(PV, s, [I1, sul(I0, T1, F1, L1, LAR), OB, (CX - 0.1, CD0), (CX - 0.1, CD1 + 0.1), OC, sul(I1, T2, F2, 0.0, LAR)], ZC - 0.35, ZC)
        # muretti di dentro: seguono i gradini
        muretto(s, I0, I1, 0.24, sotto, ZP + 0.78, ZC + 0.80)
        muretto(s, I1, I2, 0.24, sotto, ZC + 0.80, ZB + 0.72)
        # muretti di fuori
        muretto(s, OA, OB, 0.24, sotto, ZP + 0.78, 3.17)
        muretto(s, OB, (CX - 0.02, CD0 + 0.06), 0.24, sotto, 3.17, 3.17)
        muretto(s, (CX - 0.12, CD0), (CX - 0.12, CD1), 0.24, sotto, 3.17, 3.17)
        muretto(s, (CX, CD1 + 0.12), (OC[0] - 0.05, CD1 + 0.12), 0.24, sotto, 3.17, 3.17)
        muretto(s, (OC[0], CD1 + 0.10), OE, 0.24, sotto, 3.17, ZB + 0.72)
        # pilastrini: in cima dentro, in cima fuori, all'angolo, in fondo
        for (x, d), l, z in ((I0, 0.36, 4.78), ((OA[0] - 0.02, OA[1] + 0.02), 0.44, 4.76), ((CX - 0.29, CD1 + 0.29), 0.58, 3.26), (I2, 0.32, ZB + 0.98), (OE, 0.32, ZB + 0.98), (I1, 0.32, ZC + 0.98)):
            box(BI, s * x - l / 2, s * x + l / 2, sotto, z + 0.012, d - l / 2, d + l / 2)
            cappello(s * x - l / 2, s * x + l / 2, d - l / 2, d + l / 2, z)
        # gerani: le ciotole sui pilastrini, le cassette sul muro d'angolo
        r = 100 if s > 0 else 0
        vaso(s * I0[0], 4.78, I0[1], 0.17, 11 + r), vaso(s * (CX - 0.29), 3.26, CD1 + 0.29, 0.21, 12 + r, 7), vaso(s * I1[0], ZC + 0.98, I1[1], 0.17, 13 + r)
        fioriera(s * OA[0], 4.76, OA[1], 0.42, 14 + r, 90)
        for d in (-18.40, -19.05):
            fioriera(s * (CX - 0.12), 3.17, d, 0.46, 15 + r + int(-10 * d), 90)
    # ringhiera nera fra i due pilastrini in cima
    x0, d = I0[0] - 0.18, I0[1]
    for z in (ZP + 0.07, ZP + 0.62, ZP + 0.78):
        box(FE, -x0, x0, z, z + 0.022, d - 0.012, d + 0.012)
    n = 26
    for k in range(1, n):
        x = -x0 + 2 * x0 * k / n
        box(FF, x - 0.008, x + 0.008, ZP + 0.07, ZP + 0.62, d - 0.008, d + 0.008)
    for k in range(9):
        nastro(FF, cerchio(-x0 + 2 * x0 * (k + 0.5) / 9, ZP + 0.71, 0.062, 10), 0.012, d - 0.006, d + 0.006)
    piana(FE, rett(-x0, x0, ZP + 0.08, ZP + 0.78), d)
    stanzino()
    piazzetta()


def stanzino():
    """vano basso sotto la scala, a sinistra della casa, con la porticina a lamelle e il tettuccio di coppi."""
    x, z1, zt = -CX, 2.46, 2.92
    with lato((x, CD0 + 0.05), (x, -D)) as m:
        box(BI, -m, m, FONDO + 1.0, z1, -0.24, -0.02)
        c, w = m - 0.50, 0.41
        z0 = terra(x, -16.6) + 0.05
        zp = z0 + 1.74
        box(PB, c - w - 0.06, c + w + 0.06, z0 - 0.05, zp + 0.06, -0.05, 0.012)
        box(PB, c - w, c + w, z0, zp, -0.05, 0.030)
        box(NE, c - w + 0.05, c + w - 0.05, zp - 0.38, zp - 0.07, 0.0, 0.034)
        for k in range(8):
            z = zp - 0.375 + 0.038 * k
            box(PB, c - w + 0.05, c + w - 0.05, z, z + 0.022, 0.02, 0.048)
        box(PB, c - w + 0.02, c + w - 0.02, z0 + 0.62, z0 + 0.66, 0.02, 0.042)
        kit.ball(NE, c - w + 0.07, z0 + 0.72, 0.055, 0.025, seg=6)
        box(BI, -m, m, z1 - 0.10, z1 - 0.02, -0.2, 0.04)
    v = [(x - 0.07, z1 + 0.04, -D), (x - 0.07, z1 + 0.04, CD0 + 0.02), (-OB[0], zt - 0.10, OB[1]), (-OA[0], zt + 0.15, -D)]
    p = [kit.P(*q) for q in v] + [kit.P(a, b - 0.10, c) for a, b, c in v]
    kit.add(TG, p, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])


CEMENTO = ((-6.42, -18.60, 0.52, 0.70), (-4.35, -21.25, 0.85, 0.55), (4.55, -21.25, 0.85, 0.55))


def piazzetta():
    """pietra ai piedi delle rampe, coi gradini bassi e larghi verso sinistra."""
    for k in range(3):
        z = ZB - 0.13 * k
        x = -6.15 - 0.42 * k
        lastra(GR, [(x, -22.4), (4.4 if k == 0 else -5.2, -22.4), (4.4 if k == 0 else -5.2, -19.4 if k == 0 else -20.0), (x, -20.05 if k == 0 else -20.0 + 0.30 * k)], z - 0.45, z)
        box(GR, x - 0.03, x + 0.30, z - 0.055, z + 0.004, -22.42, -20.03 + 0.30 * k)
    for x, d, lx, ld in CEMENTO:                            # vasche di cemento: gli arbusti li mette il gioco (arredi)
        z = min(terra(x - lx / 2, d), terra(x + lx / 2, d)) - 0.05
        box(CG, x - lx / 2, x + lx / 2, z, z + 0.60, d - ld / 2, d + ld / 2)
        box(TG, x - lx / 2 + 0.05, x + lx / 2 - 0.05, z + 0.5, z + 0.602, d - ld / 2 + 0.05, d + ld / 2 - 0.05)


# ---- corpi bassi e muri --------------------------------------------------------------------------------------------------------------------
def muro_terra(p, q, spesso, alto, passo=4.0, mat=None, coppo=True):
    """muro di cinta che segue il terreno, a tratti."""
    t, l = verso(p, q)
    n = max(1, round(l / passo))
    for k in range(n):
        a, b = sul(p, t, (0, 0), l * k / n, 0), sul(p, t, (0, 0), l * (k + 1) / n, 0)
        za, zb = terra(*a), terra(*b)
        muretto(1, a, b, spesso, min(za, zb) - 0.6, za + alto, zb + alto, mat)
        if coppo:
            t2 = [(c[0], c[1]) for c in (a, b)]
            _cimasa(t2[0], t2[1], spesso + 0.08, za + alto, zb + alto)


def _cimasa(p, q, largo, z0, z1):
    t, _ = verso(p, q)
    n = (-t[1] * largo / 2, t[0] * largo / 2)
    v = [kit.P(c[0] + k * n[0], z + h, c[1] + k * n[1]) for c, z in ((p, z0), (q, z1)) for k, h in ((-1, 0.0), (1, 0.0), (1, 0.05), (0, 0.075), (-1, 0.05))]
    kit.add(BF, v, [[0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9], [0, 4, 3, 2, 1], [5, 6, 7, 8, 9]])


AX0, AX1, AD0, AD1 = 7.90, 18.55, -8.45, -16.20             # corpo basso a destra


def annesso():
    """corpo basso di destra con la terrazza e la tettoia davanti (dall'aerea; l'altezza del muro davanti da una foto)."""
    za = 4.50
    box(BI, AX0, AX1, FONDO, za, AD1, AD0 - 0.02)
    box(PV, AX0 + 0.1, AX1 - 0.1, za - 0.1, za + 0.02, AD1 + 0.1, AD0 - 0.1)
    box(BI, 15.85, AX1, FONDO, 3.60, -22.0, AD1 + 0.05)
    lastra(LA, [(15.9, -21.95), (AX1 - 0.05, -21.95), (AX1 - 0.05, AD1), (15.9, AD1)], 3.55, 3.66)
    box(BI, AX0, AX1, FONDO, 6.34, AD0 - 0.24, AD0)
    box(BF, AX0, AX1 + 0.05, 6.34, 6.42, AD0 - 0.30, AD0 + 0.06)
    corsa(BI, [(AX1, AD0 - 0.1), (AX1, AD1), (W, AD1)], [(0.0, 4.20), (0.0, 5.42), (0.035, 5.44), (0.05, 5.48), (0.05, 5.53), (0.0, 5.55)], -0.22)
    corsa(BI, [(AX0 + 0.05, AD0), (AX1, AD0), (AX1, AD1), (W, AD1)], [(0.0, 4.28), (0.03, 4.31), (0.07, 4.36), (0.07, 4.42), (0.0, 4.45)], -0.1)
    with lato((AX0, AD0), (AX1, AD0)):                      # porte sotto la tettoia: stimate
        for u in (-3.6, 0.0, 3.6):
            z = terra((AX0 + AX1) / 2 + u, AD0) + 0.05
            chiusa(u, 0.50, z, z + 2.15, 0.0)
            mostra(u, 0.50, z, z + 2.15, 0.0, 0.13, 0.16)
    with lato((15.85, AD1), (AX0, AD1)):                    # retro: stimato
        for u in (-2.2, 1.6):
            z = terra(11.9 - u, AD1) + 0.05
            chiusa(u, 0.48, z, z + 2.10, 0.0)
            mostra(u, 0.48, z, z + 2.10, 0.0, 0.13, 0.16)
    # tettoia bianca su pilastrini
    zt = 3.02
    lastra(LA, [(8.15, AD0), (18.25, AD0), (18.25, -4.80), (8.15, -4.80)], zt, zt + 0.10)
    for k in range(6):
        x = 8.30 + 9.8 * k / 5
        box(FW, x - 0.04, x + 0.04, zt - 0.13, zt, AD0, -4.85)
        box(FW, x - 0.05, x + 0.05, terra(x, -4.95) - 0.2, zt - 0.02, -5.02, -4.92)
    box(FW, 8.15, 18.25, zt - 0.15, zt, -4.98, -4.88)


def cortile():
    """cortiletto a sinistra, chiuso dai muri coi gerani."""
    z = 2.02
    box(BI, -14.20, -9.55, FONDO + 1.0, z, -16.45, -16.23)
    box(BF, -14.24, -9.51, z - 0.03, z + 0.03, -16.48, -16.20)
    muretto(1, (-14.09, -16.3), (-14.09, -6.0), 0.22, FONDO + 1, z, 1.62)
    _cimasa((-14.09, -16.4), (-14.09, -6.0), 0.30, z, 1.62)
    box(BI, -8.66, -7.90, FONDO + 1.0, 2.05, -16.45, -16.23)   # spalletta attaccata allo spigolo
    q = terra(-8.4, -16.5) + 0.33                           # sedile basso attorno alla spalletta, col piano di cotto e un vaso
    box(BI, -8.86, -7.92, q - 1.0, q, -16.55, -15.64), box(CT, -8.89, -7.92, q, q + 0.035, -16.58, -15.61)
    lathe(CT, -8.76, -16.04, q + 0.03, [(0.0, 0.09), (0.02, 0.095), (0.24, 0.115), (0.28, 0.125), (0.30, 0.12), (0.30, 0.09)], seg=9)
    chioma(-8.76, q + 0.42, -16.04, 0.17, 0.13, 0.17, 71, 3, 22)
    for k, x in enumerate((-10.15, -11.45, -12.95)):
        fioriera(x, z + 0.03, -16.34, 0.62, 72 + k)
    for x in (-13.2, -10.6):                                # vasi lunghi che dividono il cortile
        q = terra(x, -9.6)
        box(CT, x - 0.75, x + 0.75, q - 0.1, q + 0.38, -9.78, -9.42)
        chioma(x, q + 0.62, -9.6, 0.80, 0.34, 0.26, 80 + int(-x), 0, 60, 0.11)


def strada(x):
    """filo del muro sul lungomare, parallelo alla via."""
    return 19.05 + 0.033 * x


def pilastro(x, d, lx, alto):
    z = terra(x, d)
    box(BI, x - lx / 2, x + lx / 2, z - 0.6, z + alto + 0.075, d - lx / 2, d + lx / 2)
    cappello(x - lx / 2, x + lx / 2, d - lx / 2, d + lx / 2, z + alto + 0.06)


def ante(x0, x1, d, aperto):
    """le due ante in pianta: chiuse, o girate verso il giardino di tanti gradi."""
    w, a = (x1 - x0) / 2 - 0.01, math.radians(aperto)
    return [((x0, d), (x0 + w * math.cos(a), d - w * math.sin(a))), ((x1 - w * math.cos(a), d - w * math.sin(a)), (x1, d))]


def cancello(x0, x1, d, h, aperto=0):
    """due ante di ferro scuro a bacchette: disegno stimato, dall'aerea si vede solo la linea."""
    z = max(terra(x, e) for l in ante(x0, x1, d, aperto) for x, e in l) + 0.06
    for p, q in ante(x0, x1, d, aperto):
        with lato(p, q) as m:
            for x in (-m + 0.02, m - 0.02):
                box(FE, x - 0.02, x + 0.02, z, z + h, -0.02, 0.02)
            for k in (0.0, 0.45, h - 0.18, h - 0.03):
                box(FE, -m, m, z + k, z + k + 0.03, -0.015, 0.015)
            n = round(2 * m / 0.13)
            for k in range(1, n):
                x = -m + 2 * m * k / n
                box(FF, x - 0.009, x + 0.009, z, z + h - 0.03, -0.009, 0.009)
            piana(FE, rett(-m, m, z, z + h), 0.0)


G0, G1, P0, P1_ = -2.95, 0.85, 7.20, 10.90                  # cancello della villa e passo carraio accanto
BM = 7.45                                                   # muro fra i due giardini


def gazebo():
    """copertura bianca dietro il corpo basso (dall'aerea; l'altezza e' stimata)."""
    x0, x1, d0, d1 = 11.60, 15.55, -21.0, -16.55
    z = max(terra(x, d) for x in (x0, x1) for d in (d0, d1)) + 2.35
    lastra(LA, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], z, z + 0.09)
    for x in (x0 + 0.08, x1 - 0.08):
        box(FW, x - 0.03, x + 0.03, z - 0.10, z, d0, d1)
        for d in (d0 + 0.08, d1 - 0.08):
            box(FW, x - 0.045, x + 0.045, terra(x, d) - 0.2, z, d - 0.045, d + 0.045)
    for d in (d0 + 0.08, d1 - 0.08):
        box(FW, x0, x1, z - 0.10, z, d - 0.03, d + 0.03)
    return z


def giardino():
    d = strada
    dg = 18.35                                              # i cancelli stanno un po' dentro
    for a, b in ((-21.6, G0 - 0.25), (G1 + 0.25, P0 - 0.2), (P1_ + 0.2, 18.55)):
        muro_terra((a, d(a)), (b, d(b)), 0.24, 0.95)
        siepe((a + 0.3, d(a) - 0.62), (b - 0.3, d(b) - 0.62), 0.80, 1.72, 300 + int(a))
    for x in (G0, G1, P0, P1_):
        s = -1 if x in (G0, P0) else 1
        pilastro(x, dg, 0.55, 2.05)
        muro_terra((x + s * 0.12, dg + 0.2), (x + s * 0.12, d(x) + 0.12), 0.24, 0.95, coppo=True)
    cancello(G0 + 0.28, G1 - 0.28, dg, 1.75, 82)
    cancello(P0 + 0.28, P1_ - 0.28, dg, 1.75)
    muro_terra((BM, dg - 0.2), (BM, 0.35), 0.22, 1.35)
    siepe((G0 - 1.35, 18.0), (G0 - 1.35, 11.6), 0.80, 1.45, 310)
    siepe((G1 + 1.95, 18.0), (G1 + 1.95, 11.9), 0.80, 1.45, 311)
    siepe((8.3, -1.0), (9.6, -1.0), 0.55, 1.35, 312)
    siepe((-10.0, -5.6), (-10.0, 0.7), 0.60, 0.62, 314)       # aiuola lungo il fianco sinistro
    muro_terra((-10.42, 0.95), (-10.42, -5.9), 0.14, 0.24)
    muro_terra((11.15, dg - 0.1), (11.15, 11.0), 0.16, 0.30)    # cordoli delle aiuole
    muro_terra((G0 - 1.85, 18.2), (G0 - 1.85, 11.4), 0.14, 0.22), muro_terra((G1 + 2.45, 18.2), (G1 + 2.45, 11.7), 0.14, 0.22)
    gazebo()
    siepe((11.8, -1.0), (17.9, -1.0), 0.60, 1.45, 313)
    # tre gradini davanti al portone: nel gioco il terreno scende un po' di piu' che nella foto
    for k in range(3):
        box(GR, -1.55 - 0.32 * k, 1.55 + 0.32 * k, -1.0, 0.035 - 0.15 * k, 0.0, 0.62 + 0.32 * k)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        box(BI, -WT, WT, FONDO, CIMA, -D - 0.05, 0.02)
        pl = orlo(n=2)
        lastra(BI, pl, 3.56, 4.72)
        for k in range(3):
            box(GR, -1.55 - 0.32 * k, 1.55 + 0.32 * k, -1.0, 0.035 - 0.15 * k, 0.0, 0.62 + 0.32 * k)
        # scala: piani inclinati al posto dei gradini
        sotto = 0.0
        lastra(PV, [(-I0[0], I0[1]), (I0[0], I0[1]), (2.75, -D), (-2.75, -D)], ZP - 0.35, ZP)
        box(BI, -I0[0], I0[0], sotto, ZP + 0.85, I0[1] - 0.12, I0[1] + 0.12)
        for s in LAT:
            pezzo(PV, s, [I0, (I0[0], -D), OA, sul(I0, T1, F1, SC1, LAR), sul(I0, T1, F1, SC1, 0.0)], ZP - 0.35, ZP)
            pezzo(PV, s, [I1, sul(I0, T1, F1, L1, LAR), OB, (CX - 0.1, CD0), (CX - 0.1, CD1 + 0.1), OC, sul(I1, T2, F2, 0.0, LAR)], ZC - 0.35, ZC)
            for p, t, g, a, b, z0, z1 in ((I0, T1, F1, SC1 - 0.02, L1 + 0.02, ZP, ZC), (I1, T2, F2, -0.02, P2 * N2, ZC, ZB)):
                r = [(sul(p, t, g, a, 0.0), z0), (sul(p, t, g, a, LAR), z0), (sul(p, t, g, b, LAR), z1), (sul(p, t, g, b, 0.0), z1)]
                r = [((s * q[0], q[1]), z) for q, z in r]
                v = [kit.P(q[0], z, q[1]) for q, z in r] + [kit.P(q[0], z - 0.4, q[1]) for q, z in r]
                kit.add(GR, v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
            for p, q, z0, z1 in ((I0, I1, ZP + 0.95, ZC + 0.95), (I1, I2, ZC + 0.95, ZB + 0.85), (OA, OB, ZP + 0.95, 3.3), (OB, (CX - 0.12, CD0 + 0.06), 3.3, 3.3), ((CX - 0.12, CD0), (CX - 0.12, CD1), 3.3, 3.3),
                                 ((CX, CD1 + 0.12), (OC[0], CD1 + 0.12), 3.3, 3.3), ((OC[0], CD1 + 0.10), OE, 3.3, ZB + 0.85)):
                muretto(s, p, q, 0.26, sotto, z0, z1)
        lastra(BI, [(-CX, -D), (-CX, CD0), (-OB[0], OB[1]), (-OA[0], -D)], sotto, 2.7)
        lastra(GR, [(-6.15, -22.4), (4.4, -22.4), (4.4, -19.4), (-6.15, -20.05)], ZB - 0.45, ZB)
        lastra(GR, [(-6.57, -22.4), (-6.1, -22.4), (-6.1, -19.8), (-6.57, -19.7)], ZB - 0.6, ZB - 0.13)
        for x, d, a, b in CEMENTO:
            box(CG, x - a / 2, x + a / 2, 0.2, terra(x, d) + 0.60, d - b / 2, d + b / 2)
        # annesso, tettoia, cortile
        box(BI, AX0, AX1, FONDO, 4.52, AD1, AD0)
        box(BI, AX0, AX1, 4.4, 6.42, AD0 - 0.24, AD0), box(BI, AX1 - 0.22, AX1, 4.4, 5.55, AD1, AD0), box(BI, AX0, AX1, 4.4, 5.55, AD1, AD1 + 0.22)
        box(BI, 15.85, AX1, FONDO, 3.66, -22.0, AD1)
        box(LA, 8.15, 18.25, 2.88, 3.12, AD0, -4.80)
        for k in range(6):
            x = 8.30 + 9.8 * k / 5
            box(FW, x - 0.06, x + 0.06, terra(x, -4.95) - 0.2, 2.9, -5.03, -4.91)
        box(BI, -14.20, -9.55, FONDO + 1, 2.05, -16.45, -16.23), box(BI, -8.66, -7.90, FONDO + 1, 2.05, -16.45, -16.23)
        box(BI, -8.89, -7.92, FONDO + 1, terra(-8.4, -16.5) + 0.36, -16.58, -15.61)
        muretto(1, (-14.09, -16.3), (-14.09, -6.0), 0.22, FONDO + 1, 2.05, 1.68)
        for x in (-13.2, -10.6):
            box(CT, x - 0.75, x + 0.75, 0.0, terra(x, -9.6) + 0.8, -9.8, -9.4)
        # muri, siepi e cancelli del giardino
        d, dg = strada, 18.35
        for a, b in ((-21.6, G0 - 0.25), (G1 + 0.25, P0 - 0.2), (P1_ + 0.2, 18.55)):
            muretto(1, (a, d(a) - 0.42), (b, d(b) - 0.42), 1.08, -2.6, terra(a, d(a)) + 1.65, terra(b, d(b)) + 1.65)
        box(FE, P0 - 0.28, P1_ + 0.28, -2.4, terra(P0, dg) + 1.85, dg - 0.12, dg + 0.12)
        for x in (G0, G1):
            box(BI, x - 0.28, x + 0.28, -2.4, terra(x, dg) + 2.1, dg - 0.28, dg + 0.28)
            muretto(1, (x, dg), (x, strada(x)), 0.26, -2.4, terra(x, dg) + 0.95, terra(x, dg) + 0.95)
        for p, q in ante(G0 + 0.28, G1 - 0.28, dg, 82):
            muretto(1, p, q, 0.08, -2.4, terra(*p) + 1.7, terra(*q) + 1.7)
        muretto(1, (BM, dg - 0.2), (BM, 0.35), 0.24, -2.4, terra(BM, dg) + 1.42, terra(BM, 0.4) + 1.42)
        for x in (11.68, 15.47):
            for e in (-20.92, -16.63):
                box(FW, x - 0.06, x + 0.06, 0.2, 4.0, e - 0.06, e + 0.06)
        muretto(1, (-10.05, 0.95), (-10.05, -5.9), 0.75, -1.0, terra(-10, 0.9) + 0.60, terra(-10, -5.9) + 0.60)
        for x, a, b in ((11.15, dg - 0.1, 11.0), (G0 - 1.85, 18.2, 11.4), (G1 + 2.45, 18.2, 11.7)):
            muretto(1, (x, a), (x, b), 0.18, -2.4, terra(x, a) + 0.30, terra(x, b) + 0.30)
        for p, q, w in (((G0 - 1.35, 18.0), (G0 - 1.35, 11.6), 0.75), ((G1 + 1.95, 18.0), (G1 + 1.95, 11.9), 0.75), ((8.3, -1.0), (9.6, -1.0), 0.5), ((11.8, -1.0), (17.9, -1.0), 0.55)):
            muretto(1, p, q, w, -2.4, terra(*p) + 1.35, terra(*q) + 1.35)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
FERMI = (BI, PE, PV, GR, LA, PS, PO, NE, PB, TE, CT, FO, SI, FE, FW, TG, MT, CG)
VIA = (*GEMELLI, FG, FI, OT, TB)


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
    for f in (davanti, lambda: [fianco(s) for s in LAT], dietro, cornici, tetto, scala, annesso, cortile, giardino, masse):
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
    img = scultura.pietre_texture(FILE, 1877, {
        PE: r(0.08, 0.0), FE: r(0.12, 0.01), FW: r(0.05, 0.0), TE: ("colature", 128, 0.16, (0.020, 0.035, 0.250)), TB: r(0.05, 0.0), CT: r(0.14, 0.01), FG: r(0.30, 0.02), FI: r(0.22, 0.0), LA: r(0.030, 0.0),
        MT: ("conci", 128, 12, 5, 0.12, 0.75, 0.10), PO: r(0.12, 0.0), NE: r(0.10, 0.0), PB: r(0.03, 0.0), OT: r(0.16, 0.0), VE: r(0.05, 0.0), PV: ("conci", 256, 7, 5, 0.060, 0.86, 0.05)})
    img[BI] = pietra(BI, 41, 0.012, (((0.875, 0.875, 0.865), 0.30), ((0.770, 0.768, 0.748), 0.20)), 0.0006, n=256)
    img[GR] = pietra(GR, 43, 0.050, (((0.640, 0.620, 0.570), 0.35), ((0.410, 0.390, 0.345), 0.34)), 0.04)
    img[CG] = pietra(CG, 44, 0.060, (((0.640, 0.590, 0.520), 0.32), ((0.420, 0.375, 0.315), 0.34)), 0.06)
    img[TG] = pietra(TG, 45, 0.090, (((0.560, 0.430, 0.300), 0.36), ((0.300, 0.220, 0.155), 0.38)), 0.05)
    img[SI] = pietra(SI, 46, 0.140, (((0.200, 0.270, 0.095), 0.40), ((0.055, 0.085, 0.030), 0.42)), 0.10)
    img[FO] = pietra(FO, 47, 0.140, (((0.190, 0.285, 0.100), 0.40), ((0.050, 0.085, 0.032), 0.40)), 0.08)
    img[PS] = lco.stecche(PS)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-20, -12, -6, -1, 4, 9, 14, 18) for d in (4, 9, 14)] + [(x, d, terra(x, d) + 1.6) for x in (-30, -18, -8, 0, 8, 16, 26) for d in (22, 30)]
    p += [(x, d, terra(x, d) + 1.6) for x, d in ((-9.2, 1), (-9.2, -4), (-10, -8), (-11.5, -12), (-9, -15), (-17, -10), (-10, -19), (-8.0, -18.3), (-13, -20), (8.6, -3), (13, -3), (17.5, -3), (9, -7), (13, -7), (17.5, -7), (12, 6), (9, 14))]
    p += [(x, d, terra(x, d) + 1.7) for x in (-16, -9, -5, 0, 5, 9, 14) for d in (-24, -30)] + [(0, -19.2, 2.6), (-2, -18.6, 2.4), (2, -18.6, 2.4), (0, -20.8, 2.6), (6.9, -17.2, 2.4), (9, -18, 2.4), (13, -19, 2.5)]
    for s in LAT:                                           # sulla scala
        p += [(s * 1.3, -16.9, ZP + 1.6), (s * 3.2, -17.5, 4.9), (s * 4.7, -19.0, ZC + 1.6), (s * 3.3, -20.3, 3.0), (s * 2.6, -21.6, 2.6), (s * 4.4, -17.0, 5.5), (s * 5.4, -18.8, 3.9)]
    p += [(0, 0.55, ZP + 1.6), (-1.6, -1.2, ZP + 1.6), (1.6, -1.2, ZP + 1.6), (0, 6, 3.0), (0, 2.6, 2.2), (0, 20, 14), (-22, 8, 12), (22, 8, 12), (-22, -26, 12), (22, -26, 12), (0, -8, 28), (0, -24, 9), (13, -12.5, 6.2), (9, -14, 6.2), (17, -11, 6.2)]
    return [(x, -5 - d, z - GIU) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
