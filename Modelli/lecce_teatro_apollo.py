"""
Teatro Apollo a Lecce: portico con otto colonne corinzie fra due piloni e la scritta sul fregio, fianchi con pluviali e occhi tondi,
torre scenica, palazzetto dietro con cinque finestre a timpano curvo e balcone traforato.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_teatro_apollo.blend --python Modelli/lecce_teatro_apollo.py [-- bozza]
    blender -b Modelli/lecce_teatro_apollo.blend --python Tools/blender_landmark.py -- esporta

Misure: otto foto con la macchina ricostruita insieme, pianta del DBT, ortofoto di quattro anni e Carta Tecnica (Tools/sorgenti/lecce_teatro_apollo/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo verso sud, a destra di chi guarda), d verso chi guarda (0 = filo dei piloni), z dalla strada.
L'origine del modello è sull'asse, 5 m dietro la facciata.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import soleto_assunta as soleto  # noqa: E402
from casarano_casaranello import tondo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube, wedge  # noqa: E402
from lecce_santirene import foglia_acanto, ricciolo  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import abaco, anello, arco, chiocciola, corsa, nastro, posa, solido, volto  # noqa: E402
from soleto_assunta import arco_vano, faccia  # noqa: E402

kit.P = _P                                                 # Sant'Irene, importata per foglie e riccioli, alza di 1,1 m tutto quello che si disegna
ID = "lecce_teatro_apollo"
P_, FILE = "lta_", "lecce_ta_"
FA, CO, SC, FI, FK, PA, CP, SP, ZO, TO, TK, IN, PO, GR, TT, LM, LA, LE, PG, LG, VT, CU, FE, RB, TE, BU, OM, MD, CT, AC = (P_ + n for n in (
    "facciata", "colonne", "scolpito", "fianchi", "fianchi_consumati", "palazzo", "cornici", "sporco", "zoccolo", "torre", "torre_scura", "intonaco", "portico", "gradini", "tegole", "lamiera", "lastrico",
    "lettere", "porte_grigie", "legno", "vetro", "tendine", "ferro", "ringhiera", "tende", "buio", "ombra", "terra", "terracotta", "macchine"))
kit.COLORS.update({
    FA: (0.865, 0.80, 0.655), CO: (0.865, 0.80, 0.655), SC: (0.84, 0.775, 0.64), FI: (0.815, 0.72, 0.545), FK: (0.70, 0.625, 0.485), PA: (0.845, 0.75, 0.575), CP: (0.835, 0.755, 0.605), SP: (0.455, 0.42, 0.355),
    ZO: (0.79, 0.69, 0.515), TO: (0.745, 0.66, 0.505), TK: (0.60, 0.53, 0.415), IN: (0.70, 0.655, 0.56), PO: (0.79, 0.715, 0.57), GR: (0.81, 0.78, 0.71), TT: (0.665, 0.375, 0.25), LM: (0.535, 0.55, 0.555),
    LA: (0.665, 0.635, 0.575), LE: (0.055, 0.05, 0.05), PG: (0.735, 0.73, 0.685), LG: (0.29, 0.15, 0.085), VT: (0.13, 0.15, 0.16), CU: (0.72, 0.71, 0.67), FE: (0.10, 0.095, 0.095), RB: (0.86, 0.86, 0.83),
    TE: (0.735, 0.705, 0.65), BU: (0.05, 0.045, 0.04), OM: (0.50, 0.435, 0.335), MD: (0.30, 0.22, 0.15), CT: (0.60, 0.335, 0.215), AC: (0.83, 0.83, 0.81)})
kit.TILE.update({FA: 4.0, CO: 2.6, SC: 1.6, FI: 4.0, FK: 5.0, PA: 4.0, CP: 2.0, SP: 2.4, ZO: 3.2, TO: 4.0, TK: 4.0, IN: 6.0, PO: 4.0, GR: 2.4, TT: 2.0, LM: 2.0, LA: 3.0, LE: 1.0, PG: 1.0, LG: 1.2, VT: 1.0, CU: 1.0, FE: 1.0, RB: 1.0,
                 TE: 1.6, BU: 1.0, OM: 1.2, MD: 1.2, CT: 1.0, AC: 1.0})
A, B = (-10.0, -5.0), (10.0, -5.0)
LAT = (1, -1)

W, WS, WM = 12.0, 11.92, 11.86                             # mezza larghezza ai piloni e al palazzetto, ai fianchi, nel tratto di mezzo
L = 62.8
PIL, DP = 9.85, 2.15                                       # filo interno dei piloni, profondità del risvolto
FR = -0.22                                                 # filo dell'architrave fra i piloni
AR, FZ, OV, CZ = 9.45, 10.23, 10.88, 11.90                 # sotto l'architrave, fregio, ovoli, cima del cornicione
ZB, ZP = 0.92, 0.71                                        # dado delle colonne, pavimento del portico
AX, COL = -0.66, (9.72, 8.15, 3.72, 2.22)                  # asse delle colonne, distanza dal centro
XP, DF, SF = 7.95, -3.65, 9.98                             # interno del portico: mezza larghezza, parete di fondo, soffitto
D1, D2 = -20.25, -40.40                                    # dove finisce il cornicione davanti, dove ricomincia quello del palazzetto
PAR = 13.35                                                # cima del parapetto
VANI = (-5.70, 0.0, 5.70)
FIN = (-8.46, -4.23, 0.0, 4.23, 8.46)                      # finestre del palazzetto
T0, T1, TX, TZ = -38.85, -53.80, 7.4, 24.8                 # torre scenica
PLUVIALI = {-1: (-6.9, -16.5, -21.8, -37.0, -52.7), 1: (-7.8, -17.3, -22.4, -37.1, -51.6)}   # a nord e a sud non stanno alla stessa altezza della via


# ---- strumenti -------------------------------------------------------------------------------------------------------------------------------------------
@contextmanager
def fianco(s, filo, d0, d1):
    """faccia del fianco s (1 = sud, -1 = nord) fra d0 e d1 (d0 verso la piazza); rende la funzione che porta d sull'ascissa della faccia."""
    p, q = ((filo, d0), (filo, d1)) if s > 0 else ((-filo, d1), (-filo, d0))
    m = (d0 + d1) / 2
    with faccia(p, q):
        yield (lambda d: s * (m - d))


@contextmanager
def dietro():
    """faccia del palazzetto su Piazza Libertini: l'ascissa cresce a destra di chi la guarda (verso nord)."""
    with faccia((W, -L), (-W, -L)):
        yield


def rullo(mat, x0, x1, z, d, r, n=10):
    """cilindro steso lungo il muro: volute delle mensole."""
    wedge(mat, x0, x1, [(d + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


def mensola(x, z0, z1, w, k, mat=SC, fine=True, piede=0.0, sotto=0.40, basso=0.80):
    """mensola a doppia voluta con la conchiglia e i boccioli pendenti; k = quanto sporge in cima, piede = quanto sta staccata dal muro in basso
    (dove passa sopra una fascia), sotto = altezza della voluta bassa, basso = quanto sporge rispetto a quella alta."""
    h = z1 - z0
    r1, r2 = min(0.42 * k, 0.125 * h), min(0.33 * k, 0.095 * h)
    c1, c2 = z1 - r1 * 1.02, z0 + h * sotto
    e1, e2 = k - r1, k * basso - r2 + piede
    a, b = x - w / 2, x + w / 2
    rullo(mat, a, b, c1, e1, r1, 12)
    rullo(mat, a + 0.06 * w, b - 0.06 * w, c2, e2, r2, 12)
    m = (c1 + c2) / 2
    dorso = scultura.curva([(e2 - r2 * 0.1, c2 + r2 * 0.6), (min(e1, e2) * 0.80 + piede * 0.3, m - 0.06 * h), (e1 * 0.72, m + 0.12 * h), (e1 - r1 * 0.2, c1 - r1 * 0.7)], 3)
    wedge(mat, a + 0.10 * w, b - 0.10 * w, [(-0.02, z1), (-0.02, c2 - r2), (e2, c2 - r2 * 0.6)] + dorso + [(e1, z1)])
    if fine:
        for e in (-0.26, 0.0, 0.26):                       # baccelli fra le due volute
            wedge(mat, x + e * w - 0.055 * w, x + e * w + 0.055 * w, [(q + 0.030 * h ** 0.5, z) for q, z in dorso] + [(q - 0.02, z) for q, z in dorso[::-1]])
    for s in LAT:                                          # riccioli sui fianchi delle volute
        for z, d, r, q in ((c1, e1, r1, 0.5), (c2, e2, r2, 0.44)):
            for p0, p1, g in ((0.72, 0.03, 10), (0.36, 0.06, 6)):
                wedge(mat, *sorted((x + s * w * q, x + s * w * (q + p1))), [(d + r * p0 * math.cos(2 * math.pi * j / g), z + r * p0 * math.sin(2 * math.pi * j / g)) for j in range(g)])
    zf, hf = c2 - r2 * 0.55, c2 - r2 - z0                  # conchiglia a cinque spicchi e due boccioli
    for j in range(5):
        t = (j - 2) / 2
        p = [(x + 0.30 * w * t, zf, piede + k * 0.30), (x + 0.33 * w * t, zf - hf * 0.32, piede + k * 0.36), (x + 0.12 * w * t, zf - hf * (0.80 - 0.12 * abs(t)), piede + k * 0.14)]
        v = [kit.P(q + e * w * g, z, d - abs(e) * k * 0.9) for (q, z, d), g in zip(p, (0.9, 1.15, 0.5)) for e in (-0.085, 0.0, 0.085)]
        kit.add(mat, v, [[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 7, 6], [4, 5, 8, 7]])
    for z, g in ((zf - hf * 0.86, 0.13), (z0 + 0.03 * h, 0.085)) if fine else ():
        lathe(mat, x, piede + k * 0.10, z - g * w, [(0.0, 0.0), (0.4 * g * w, 0.8 * g * w), (1.0 * g * w, g * w), (1.7 * g * w, 0.5 * g * w)], seg=6)


def uovo(mat, x, z, d, rx, rz, sp):
    n = 8
    v = [kit.P(x + rx * q * math.cos(2 * math.pi * k / n), z + rz * q * math.sin(2 * math.pi * k / n), d + e) for q, e in ((1.0, 0.0), (0.62, sp)) for k in range(n)]
    kit.add(mat, v, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(range(n, 2 * n))])


def dentelli(x0, x1, d):
    """dentelli e ovoli su un tratto dritto del cornicione; d = filo del muro."""
    box(OM, x0, x1, 11.05, 11.25, d, d + 0.104)
    box(OM, x0, x1, 10.90, 11.03, d, d + 0.054)
    n = max(2, round((x1 - x0) / 0.195))
    p = (x1 - x0) / n
    for k in range(n):
        c = x0 + (k + 0.5) * p
        box(CP, c - 0.066, c + 0.066, 11.055, 11.245, d + 0.05, d + 0.27)
    n = max(2, round((x1 - x0) / 0.255))
    p = (x1 - x0) / n
    for k in range(n):
        uovo(SC, x0 + (k + 0.5) * p, 10.955, d + 0.05, 0.088, 0.075, 0.075)
        if k:
            c = x0 + k * p
            kit.add(SC, [kit.P(c - 0.028, 11.02, d + 0.05), kit.P(c + 0.028, 11.02, d + 0.05), kit.P(c, 10.885, d + 0.05), kit.P(c, 11.0, d + 0.115)], [[0, 2, 3], [2, 1, 3], [1, 0, 3]])


def profilo_cornicione(pieno=0.0):
    return [(0.0, 10.86), (0.035, 10.875), (0.035, 10.895), (0.05, 10.90), (0.05, 11.025), (0.13, 11.03), (0.13, 11.05), (0.10 + pieno, 11.055), (0.10 + pieno, 11.245), (0.28, 11.25), (0.30, 11.28), (0.36, 11.33), (0.44, 11.37),
            (0.60, 11.385), (0.62, 11.40), (0.62, 11.555), (0.655, 11.56), (0.655, 11.61), (0.69, 11.625), (0.71, 11.69), (0.775, 11.76), (0.805, 11.82), (0.805, 11.86)]


def architrave(pl, dietro=-0.2):
    """architrave a due fasce con la gola in cima: gira tutto il teatro alla stessa quota."""
    corsa(CP, pl, [(0.0, AR), (0.012, AR), (0.012, 9.70), (0.03, 9.715), (0.03, 9.75), (0.022, 9.76), (0.022, 10.03), (0.05, 10.04), (0.05, 10.075), (0.075, 10.09), (0.11, 10.13), (0.115, 10.17), (0.14, 10.18), (0.14, 10.21), (0.0, FZ)], dietro)


def lettera(c, x, z, w, h, t, d):
    a, b, z0, z1 = x - w / 2, x + w / 2, z - h / 2, z + h / 2
    e = d + 0.035
    if c in "TERPL":
        s0 = x - t / 2 if c == "T" else a
        box(LE, s0, s0 + t, z0, z1, d, e)
    if c in "TERP":
        box(LE, a, b - (0.06 if c in "RP" else 0), z1 - t * 0.85, z1, d, e)
    if c in "EL":
        box(LE, a, b, z0, z0 + t * 0.85, d, e)
    if c == "E":
        box(LE, a, b - 0.03, z - t * 0.42, z + t * 0.42, d, e)
    if c in "RP":
        zm = z - 0.02 if c == "R" else z - 0.05
        box(LE, a, b - 0.06, zm - t * 0.42, zm + t * 0.42, d, e)
        nastro(LE, [(b - 0.075, z1 - t * 0.42), (b - t / 2, z1 - t * 0.42 - 0.05), (b - t / 2, zm + 0.05), (b - 0.075, zm)], t, d, e)
        if c == "R":
            nastro(LE, [(b - 0.16, zm), (b - t / 2 - 0.02, zm - 0.03), (b - t / 2, zm - 0.07), (b - t / 2, z0)], t, d, e)
    if c == "A":
        for s in LAT:
            prisma(LE, [(x + s * t * 0.55, z1), (x - s * t * 0.45, z1), (x + s * (w / 2 - t * 1.05), z0), (x + s * w / 2, z0)], d, e)
        box(LE, x - w * 0.26, x + w * 0.26, z0 + h * 0.24, z0 + h * 0.24 + t * 0.8, d, e)
    if c == "O":
        arco(LE, x, z, w / 2, h / 2, t * 0.95, d, e, 20, 2 * math.pi)
    # la stessa lettera a strisce piatte, per la versione da lontano
    g = []
    if c in "TERPL":
        g.append(rett(x - t / 2 if c == "T" else a, (x if c == "T" else a) + (t / 2 if c == "T" else t), z0, z1))
    if c in "TERP":
        g.append(rett(a, b, z1 - t, z1))
    if c in "EL":
        g.append(rett(a, b, z0, z0 + t))
    if c in "ERP":
        g.append(rett(a, b, z - 0.04 - t / 2, z - 0.04 + t / 2))
    if c in "RP":
        g.append(rett(b - t, b, z0 if c == "R" else z - 0.04, z1 - 0.03))
    if c == "A":
        g += [[(x + s * w / 2, z0), (x + s * t * 0.5, z1), (x - s * t * 0.5, z1), (x + s * (w / 2 - t), z0)] for s in LAT] + [rett(x - w * 0.26, x + w * 0.26, z0 + h * 0.24, z0 + h * 0.24 + t)]
    if c == "O":
        p = lambda k, q: (x + (w / 2 - q) * math.cos(math.pi * k / 5), z + (h / 2 - q) * math.sin(math.pi * k / 5))
        g += [[p(k, t), p(k, 0), p(k + 1, 0), p(k + 1, t)] for k in range(10)]
    for q in g:
        lontana(LE, q, d, d + 0.03, False)


# ---- facciata a ovest ------------------------------------------------------------------------------------------------------------------------------------
PIANTA = [(PIL, FR), (PIL, 0.0), (W, 0.0), (W, -DP), (WS, -DP), (WS, -17.4), (WS + 0.09, -17.4), (WS + 0.09, D1)]


def piloni():
    for s in LAT:
        x = lambda a, b: sorted((s * a, s * b))
        # nucleo, fasce agli spigoli e specchiature incassate
        box(FA, *x(PIL, W - 0.06), ZB, OV, -DP, -0.06)
        box(FA, *x(PIL, 10.56), ZB, OV, -0.10, 0.0)
        box(FA, *x(11.29, W), ZB, OV, -0.71, 0.0)
        box(FA, *x(W - 0.10, W), ZB, OV, -DP, -1.44)
        box(FA, *x(10.52, 11.33), 10.66, OV, -0.10, -0.003)
        box(FA, *x(W - 0.10, W - 0.003), 10.66, OV, -1.48, -0.67)
        # zoccolo di pietra consumata e base delle fasce
        box(ZO, *x(PIL - 0.10, W + 0.09), -0.5, ZB, -DP - 0.09, 0.09)
        base = [(0.075, ZB - 0.02), (0.075, 1.07), (0.055, 1.10), (0.05, 1.15), (0.02, 1.20), (0.0, 1.23)]
        for pl in ([(PIL, -0.55), (PIL, 0.0), (10.56, 0.0), (10.56, -0.06)], [(11.29, -0.06), (11.29, 0.0), (W, 0.0), (W, -0.71), (W - 0.06, -0.71)], [(W - 0.06, -1.44), (W, -1.44), (W, -DP), (W - 0.06, -DP)]):
            corsa(CP, pl if s > 0 else [(-a, b) for a, b in pl[::-1]], base, -0.10)
        for c in (10.205, 11.645):
            mensola(s * c, 9.52, 10.99, 0.44, 0.40)
        with fianco(s, W, 0.0, -DP) as u:
            for d in (-0.355, -1.795):
                mensola(u(d), 9.52, 10.99, 0.44, 0.40)
        # attico sopra il pilone e parapetto dei fianchi
        box(FA, *x(PIL, W - 0.02), 11.85, 13.00, -DP, 0.0)
        corsa(SP, [(-W + 0.02, -DP), (-W + 0.02, 0.0), (-PIL, 0.0), (-PIL, -DP)] if s < 0 else [(PIL, -DP), (PIL, 0.0), (W - 0.02, 0.0), (W - 0.02, -DP)], [(0.0, 12.98), (0.05, 13.0), (0.05, 13.14), (0.02, 13.18)], -1.2)


def cornicione():
    pl = [(-a, b) for a, b in PIANTA[::-1]] + PIANTA
    corsa(CP, pl, profilo_cornicione(), -0.35)
    corsa(SP, pl, [(0.79, 11.855), (0.82, 11.86), (0.82, 11.895), (0.80, 11.91)], -0.35)
    dentelli(-PIL + 0.06, PIL - 0.06, FR)
    for s in LAT:
        dentelli(*sorted((s * (PIL - 0.24), s * (W + 0.24))), 0.0)
        with faccia(*(((s * PIL, 0.0), (s * PIL, FR)) if s < 0 else ((s * PIL, FR), (s * PIL, 0.0)))) as w:
            box(CP, -w, w, 11.055, 11.245, 0.05, 0.27)
        with fianco(s, W, 0.24, -DP - 0.24) as u:
            dentelli(*sorted((u(0.0), u(-DP - 0.2))), 0.0)
        with fianco(s, WS, -DP, D1) as u:                  # sui fianchi la fascia dei dentelli è liscia
            a, b = sorted((u(-DP - 0.35), u(-17.1)))
            box(CP, a, b, 11.055, 11.245, 0.0, 0.24)


def trabeazione():
    box(FA, -PIL, PIL, AR, OV + 0.05, -1.10, FR)
    architrave([(-PIL, FR), (PIL, FR)])
    x = [-5.90 + 0.99 * k for k in range(6)] + [1.03 + 0.985 * k for k in range(6)]
    for c, xc in zip("TEATROAPOLLO", x):
        lettera(c, xc, 10.555, 0.45, 0.30, 0.058, FR)
    box(PO, -XP - 0.3, XP + 0.3, SF, SF + 0.15, DF - 0.3, -1.0)
    corsa(CP, [(-XP, -1.0), (-XP, DF), (XP, DF), (XP, -1.0)][::-1], [(0.0, 9.52), (0.03, 9.54), (0.03, 9.72), (0.06, 9.74), (0.10, 9.86), (0.16, 9.93), (0.16, SF + 0.02)], -0.1)
    # tettoia piana dietro la scritta
    box(SP, -PIL, PIL, 11.6, 11.93, -1.2, FR + 0.45)


def capitello(S, x, d, r, z0, z1):
    """capitello corinzio visto da ogni parte: campana, otto foglie d'acanto e altre otto sfalsate, volute doppie agli spigoli, abaco incavato col fiore."""
    H = z1 - z0
    zt = z1 - 0.105 * H
    lathe(OM, x, d, 0.0, [(z0, r), (z0 + 0.55 * H, r * 1.03), (zt - 0.03 * H, r * 1.28), (zt, r * 1.34)], seg=16)
    lati = 1.60 * r
    abaco(SC, x, d, zt, zt + 0.055 * H, lati * 0.95, 0.20)
    abaco(SC, x, d, zt + 0.05 * H, z1, lati, 0.19)
    for z, alto, fase, w in ((0.02, 0.40, math.pi / 8, 0.40), (0.20, 0.47, 0.0, 0.42)):
        for i in range(8):
            prima = volto(x, d, 2 * math.pi * i / 8 + fase)
            posa(SC, S, 0.0, z0 + z * H, r * 0.98, w * H, 1, kz=alto * H)
            kit.frame[:] = prima
    rv = 0.125 * H
    for k in range(4):
        prima = volto(x, d, math.pi / 4 + k * math.pi / 2)
        e = lati * 1.22                                    # voluta di spigolo: rotolo sottile lungo la diagonale, col ricciolo sulle due facce
        for q in LAT:
            with faccia((q * 0.035 * H, r * 0.90), (q * 0.035 * H, e)) if q < 0 else faccia((q * 0.035 * H, e), (q * 0.035 * H, r * 0.90)) as w:
                c = w - rv if q < 0 else rv - w
                ricciolo(SC, c, zt - rv, rv, -0.03 * H, 0.02 * H, 1 if q < 0 else -1, 0.02)
        nastro(SC, [(0.0, z0 + 0.50 * H), (0.0, zt - 0.02 * H)], [0.08 * H, 0.13 * H], r * 0.9, r * 1.36)
        kit.frame[:] = prima
        prima = volto(x, d, k * math.pi / 2)
        g = lati * 0.81
        for q in LAT:                                      # elici che si toccano sotto il fiore, caulicoli che vanno alle volute
            ricciolo(SC, q * 0.085 * H, zt - 0.085 * H, 0.08 * H, r * 1.10, r * 1.32, q, 0.015)
            nastro(SC, scultura.curva([(q * 0.17 * H, z0 + 0.52 * H), (q * 0.22 * H, z0 + 0.70 * H), (q * 0.36 * H, zt - 0.03 * H)], 2), 0.05 * H, r * 0.98, r * 1.24)
        kit.disc(SC, 0.0, z1 - 0.055 * H, 0.085 * H, g - 0.02, g + 0.05 * H, 8)
        kit.disc(SC, 0.0, z1 - 0.055 * H, 0.040 * H, g + 0.04 * H, g + 0.075 * H, 6)
        kit.frame[:] = prima


def colonna(S, x, d, r0, r1, z0, zc, z1, dado=True, seg=20, mat=CO):
    """colonna corinzia: base attica da z0, collarino a zc, abaco a z1."""
    lathe(SC, x, d, z0, [(0.0, 1.27 * r0), (0.035, 1.33 * r0), (0.10, 1.33 * r0), (0.135, 1.27 * r0), (0.145, 1.17 * r0), (0.19, 1.10 * r0), (0.22, 1.12 * r0), (0.235, 1.19 * r0), (0.27, 1.20 * r0), (0.295, 1.16 * r0), (0.305, 1.06 * r0), (0.34, r0)]
          if dado else [(0.0, 1.35 * r0), (0.05, 1.40 * r0), (0.09, 1.15 * r0), (0.14, 1.25 * r0), (0.18, r0)], seg=seg)
    zb = z0 + (0.33 if dado else 0.17)
    h = zc - zb
    lathe(mat, x, d, zb, [(0.0, r0), (h * 0.33, r0 * 0.995), (h * 0.66, (r0 * 0.6 + r1 * 0.4)), (h, r1)], seg=seg)
    k = r0 / 0.4
    lathe(SC, x, d, zc - 0.07 * k, [(0.0, r1), (0.02 * k, r1 + 0.045 * k), (0.05 * k, r1 + 0.05 * k), (0.07 * k, r1)], seg=seg)
    capitello(S, x, d, r1, zc, z1)


def portico():
    S = foglia_acanto()
    box(FA, -XP, XP, 0.2, ZP, DF - 0.6, -0.30)
    for x1, z, d1 in ((7.55, ZP, -0.02), (7.90, 0.54, 0.31), (8.23, 0.36, 0.64), (8.60, 0.18, 0.97)):   # gradini
        box(GR, -x1, x1, -0.4, z, DF if z == ZP else -0.2, d1)
    for s in LAT:
        x = lambda a, b: sorted((s * a, s * b))
        box(ZO, *x(7.56, PIL), -0.5, ZP, -1.5, -0.05)
        box(GR, *x(7.62, PIL - 0.02), ZP - 0.02, ZB, -1.3, -0.11)
        for k, c in enumerate(COL):
            if k > 1:
                box(GR, s * c - 0.54, s * c + 0.54, ZP - 0.02, ZB, AX - 0.54, AX + 0.54)
            colonna(S, s * c, AX, 0.405, 0.355, ZB, 8.46, AR + 0.01)
        # anta fra le due colonne esterne e parete laterale con la porticina
        box(FA, *x(XP, PIL + 0.02), ZP - 0.1, SF, -1.2, -0.93)
        with faccia(*(((-XP, -0.95), (-XP, DF)) if s < 0 else ((XP, DF), (XP, -0.95)))) as w:
            c = s * ((-3.20 - 2.18) / 2 - (DF - 0.95) / 2)
            solido(PO, rett(-w, w, ZP - 0.1, SF), [(rett(c - 0.52, c + 0.52, ZP, 3.08), -0.16)], -1.0, 0.0)
            anta_grigia(c, 0.52, ZP, 3.08, -0.14)
    # parete di fondo: tre vani con le colonnine
    fondo_portico(S)


def fondo_portico(S):
    solido(PO, rett(-XP, XP, ZP - 0.1, SF), [(rett(c - 1.50, c + 1.50, ZP - 0.05, 5.42), DF - 0.75) for c in VANI], DF - 1.0, DF)
    pl = [(-XP, DF), (XP, DF)]
    corsa(PO, pl, [(0.0, 5.43), (0.02, 5.44), (0.02, 5.75), (0.045, 5.76), (0.045, 6.06), (0.075, 6.08), (0.085, 6.17), (0.10, 6.19), (0.10, 6.22), (0.0, 6.24)], -0.1)
    for c in VANI:
        for s in LAT:
            x = c + s * 1.22
            box(ZO, *sorted((c + s * 0.86, c + s * 1.56)), ZP - 0.02, 0.96, DF - 0.5, DF + 0.08)
            colonna(S, x, DF - 0.20, 0.20, 0.172, 0.96, 4.80, 5.43, dado=False, seg=14)
        d = DF - 0.55                                      # telaio di metallo chiaro, vetri scuri, porta a due ante
        box(VT, c - 1.5, c + 1.5, ZP, 5.42, d - 0.1, d - 0.03)
        for a, b, z0, z1 in ((-0.86, -0.75, ZP, 5.42), (0.75, 0.86, ZP, 5.42), (-0.80, 0.80, 5.28, 5.42), (-0.80, 0.80, 3.08, 3.24), (-1.5, -0.8, 3.10, 3.17), (0.8, 1.5, 3.10, 3.17)):
            box(PG, c + a, c + b, z0, z1, d - 0.06, d + 0.05)
        anta_grigia(c, 0.76, ZP, 3.10, d, vetri=True)


def anta_grigia(c, w, z0, z1, d, vetri=False, mat=PG):
    """porta a due ante di legno verniciato, a specchi; vetri = oblò quadrato, fessura verticale (ingresso)."""
    box(mat, c - w, c + w, z0, z1, d - 0.05, d)
    box(BU, c - 0.008, c + 0.008, z0, z1, d, d + 0.004)
    h = z1 - z0
    for s in LAT:
        a, b = sorted((c + s * 0.10 * w, c + s * 0.90 * w))
        for q0, q1 in ((0.05, 0.40), (0.45, 0.95)) if vetri else ((0.05, 0.32), (0.37, 0.64), (0.69, 0.95)):
            anello(mat, rett(a + 0.05, b - 0.05, z0 + q0 * h + 0.05, z0 + q1 * h - 0.05), rett(a, b, z0 + q0 * h, z0 + q1 * h), [(0, d - 0.01), (0, d + 0.012), (1, d + 0.022), (1, d - 0.01)])
        if vetri:
            box(BU, *sorted((c + s * 0.16 * w, c + s * 0.27 * w)), z0 + 0.50 * h, z0 + 0.90 * h, d, d + 0.016)
            box(BU, *sorted((c + s * 0.40 * w, c + s * 0.78 * w)), z0 + 0.66 * h, z0 + 0.80 * h, d, d + 0.016)


# ---- fianchi ---------------------------------------------------------------------------------------------------------------------------------------------
def mostra(c, w, z1, t, mat=CP, cima=True):
    """cornice liscia a due risalti attorno a una porta sul filo del muro."""
    den, fuo = [(c + w, 0.0), (c + w, z1), (c - w, z1), (c - w, 0.0)], [(c + w + t, 0.0), (c + w + t, z1 + t), (c - w - t, z1 + t), (c - w - t, 0.0)]
    n = len(den)
    for t0, t1, e in ((0.0, 0.45, 0.03), (0.42, 1.0, 0.05)):
        for i in range(n - 1):
            m = lambda k, q: (den[k][0] + (fuo[k][0] - den[k][0]) * q, den[k][1] + (fuo[k][1] - den[k][1]) * q)
            prisma(mat, [m(i, t0), m(i + 1, t0), m(i + 1, t1), m(i, t1)], -0.05, e)
    if cima:
        box(mat, c - w - t - 0.04, c + w + t + 0.04, z1 + t, z1 + t + 0.10, -0.05, 0.10)


def porta_fianco(c, w, z1, sopraluce=0.0):
    mostra(c, w, z1, 0.20)
    zp = z1 - sopraluce
    anta_grigia(c, w, 0.02, zp - (0.06 if sopraluce else 0), -0.22)
    if sopraluce:
        box(PG, c - w, c + w, zp - 0.07, zp + 0.03, -0.26, -0.18)
        box(VT, c - w, c + w, zp, z1, -0.28, -0.235)


def occhio(c, z, r):
    """oculo ovale con lo sguincio e il vetro."""
    kit.disc(VT, c, z, r + 0.01, -0.335, -0.315, 20)


def pluviale(s, d, filo, z1, z0=0.0):
    x = s * (filo + 0.10)
    lathe(FE, x, d, 0.0, [(z0, 0.075), (1.1, 0.075), (1.1, 0.065), (z1, 0.06), (z1 + 0.05, 0.09), (z1 + 0.28, 0.16), (z1 + 0.30, 0.16)], seg=8)
    for z in (1.12, 4.2, 7.4):
        lathe(FE, x, d, z, [(0.0, 0.085), (0.06, 0.085)], seg=8)


def fianco_davanti(s):
    """dal pilone alla lesena dove finisce il cornicione."""
    with fianco(s, WS, -DP, D1) as u:
        a, b = sorted((u(-DP), u(D1)))
        fori = [(tondo(u(-9.65), 4.88, 0.56, 24), -0.34), (arco_vano(u(-9.55), 10.42, 10.43, 0.66, 10), -0.30)]
        if s < 0:
            fori.append((rett(u(-9.15) - 0.62, u(-9.15) + 0.62, 0.02, 3.70), -0.27))
        solido(FI, rett(a, b, -0.4, 11.0), fori, -0.6, 0.0)
        architrave_tratti = [(-DP, -8.62), (-10.48, -17.4)]
        for d0, d1 in architrave_tratti:
            p, q = sorted((u(d0), u(d1)))
            architrave([(p, 0.0), (q, 0.0)])
        occhio(u(-9.65), 4.88, 0.56)
        box(VT, u(-9.55) - 0.68, u(-9.55) + 0.68, 10.40, 11.10, -0.31, -0.28)
        if s < 0:
            porta_fianco(u(-9.15), 0.62, 3.70, 0.90)
        # lesena finale col suo risalto
        p, q = sorted((u(-17.4), u(D1)))
        box(FI, p, q, -0.4, 11.0, -0.5, 0.09)
        architrave([(p, -0.2), (p, 0.09), (q, 0.09), (q, -0.6)])
        box(FI, (p + q) / 2 - 0.62, (p + q) / 2 + 0.62, 0.9, 9.20, 0.05, 0.12)
        toppe(random.Random(5 + s), u, -2.6, -17.2, [(-9.15, 0.62)] if s < 0 else [])
    box(FI, *sorted((s * (WS - 0.40), s * (WS - 0.04))), 11.85, 13.05, D1, -DP)
    box(SP, *sorted((s * (WS - 0.44), s * WS)), 13.05, 13.16, D1, -DP - 0.05)


def toppe(rnd, u, d0, d1, porte=(), z1=1.7):
    """conci del piede sbriciolati dal sale, sui corsi della muratura; porte = [(d, mezza larghezza)] da lasciare libere."""
    for _ in range(round(abs(d1 - d0) * 2.4)):
        c, k = u(rnd.uniform(d0, d1)), rnd.randrange(0, 7)
        if k * 0.25 > z1 * rnd.uniform(0.2, 1.0):
            continue
        w = rnd.uniform(0.22, 0.42)
        if any(abs(c - u(d)) < w + m + 0.25 for d, m in porte):
            continue
        box(ZO, c - w, c + w, k * 0.25 + 0.01, k * 0.25 + 0.24, -0.02, rnd.uniform(0.008, 0.02))


def fianco_mezzo(s):
    """tratto senza cornicione: occhi, parapetto alto consumato con le finestrelle, ringhiera di ferro."""
    with fianco(s, WM, D1, D2) as u:
        a, b = sorted((u(D1), u(D2)))
        porte = [(-24.35, 0.52, 3.30, 0.55), (-35.45, 0.52, 3.35, 0.55)] if s < 0 else [(-24.45, 0.50, 3.05, 0.0), (-38.50, 0.66, 3.05, 0.45)]
        occhi = [(-24.62, 6.80, 0.56), (-24.55, 4.80, 0.53), (-30.10, 6.80, 0.56), (-35.60, 6.75, 0.56), (-35.52, 4.80, 0.53)]
        solido(FI, rett(a, b, -0.4, FZ), [(rett(u(d) - w, u(d) + w, 0.02, z), -0.27) for d, w, z, _ in porte] + [(tondo(u(d), z, r, 24), -0.34) for d, z, r in occhi], -0.6, 0.0)
        for d, w, z, so in porte:
            porta_fianco(u(d), w, z, so)
        for d, z, r in occhi:
            occhio(u(d), z, r)
        fin = [(-23.75, 11.68, 0.27, 0.40), (-29.45, 11.72, 0.27, 0.42), (-34.90, 11.78, 0.30, 0.42), (-37.05, 11.35, 0.22, 0.28)]
        solido(FK, rett(a, b, FZ - 0.05, PAR - 0.12), [(rett(u(d) - w, u(d) + w, z - h, z + h), -0.25) for d, z, w, h in fin], -0.45, -0.03)
        for d, z, w, h in fin:
            box(BU, u(d) - w, u(d) + w, z - h, z + h, -0.27, -0.24)
        architrave([(a, 0.0), (b, 0.0)])
        box(SP, a, b, PAR - 0.12, PAR, -0.48, 0.03)
        toppe(random.Random(9 + s), u, D1 - 0.3, D2 + 0.3, [p[:2] for p in porte])
        # ringhiera di servizio
        p, q = sorted((u(-25.3), u(-39.1)))
        for z in (13.85, 14.35):
            tube(FE, (p, z, -0.2), (q, z, -0.2), 0.022, seg=4)
        for k in range(11):
            x = p + (q - p) * k / 10
            tube(FE, (x, PAR, -0.2), (x, 14.36, -0.2), 0.022, seg=4)
        x0, x1 = u(-25.3), u(-26.6)
        tube(FE, (x0, 14.35, -0.2), (x1, PAR, -0.2), 0.018, seg=4)


# ---- palazzetto ------------------------------------------------------------------------------------------------------------------------------------------
NOBILI = (-60.60, -57.00)                                  # finestre a timpano sui fianchi
ATTICO = (-60.35, -56.30, -52.35, -48.30, -44.25)          # finestrelle d'attico sui fianchi
BUGNE = -55.05                                             # da qui il pianterreno è a corsi
FW, FZ0, FZ1 = 0.57, 5.50, 7.72
GIRO = [(W, D2), (W, -L), (-W, -L), (-W, D2)]


def finestra_nobile(c):
    """mostra, mensoline, ghirlanda col mascherone, timpano curvo con la conchiglia."""
    w, t = FW, 0.30
    for a, b, e in ((0.0, 0.40, 0.035), (0.37, 0.75, 0.06), (0.72, 1.0, 0.085)):
        for s in LAT:
            box(CP, *sorted((c + s * (w + a * t), c + s * (w + b * t))), FZ0, FZ1 + b * t, -0.05, e)
        box(CP, c - w - a * t, c + w + a * t, FZ1 + a * t, FZ1 + b * t, -0.05, e)
    # telaio, vetri e tendine
    box(CU, c - w, c + w, FZ0, FZ1, -0.36, -0.31)
    for a, b in ((-w, -w + 0.08), (-0.075, 0.075), (w - 0.08, w)):
        box(LG, c + a, c + b, FZ0, FZ1, -0.33, -0.25)
    box(LG, c - w, c + w, FZ1 - 0.12, FZ1, -0.33, -0.25)
    for s in LAT:
        box(CT, *sorted((c + s * 0.10, c + s * 0.50)), FZ0, FZ0 + 0.15, -0.14, 0.05)
    z = FZ1 + t                                            # 8.02
    box(CP, c - 0.86, c + 0.86, z, z + 0.33, -0.05, 0.03)
    for s in LAT:
        mensola(c + s * 0.735, z - 0.04, z + 0.33, 0.30, 0.15, fine=False)
        chiocciola(SC, c + s * 0.93, z + 0.23, 0.075, 0.0, 0.09, s, 1.2, 0.4)
        chiocciola(SC, c + s * 0.93, z + 0.08, 0.055, 0.0, 0.08, s, 1.2, 0.4)
        x0, x1 = sorted((c + s * 0.44, c + s * 0.97))
        corsa(CP, [(x0, -0.02), (x0, 0.14), (x1, 0.14), (x1, -0.02)], [(0.0, z + 0.31), (0.03, z + 0.33), (0.03, z + 0.38), (0.06, z + 0.40), (0.06, z + 0.46), (0.10, z + 0.50), (0.10, z + 0.54)], -0.05)
    box(CP, c - 0.46, c + 0.46, z + 0.31, z + 0.52, -0.05, 0.07)
    # timpano: arco ribassato dalle punte (±1,01) al colmo
    zi, h, a = z + 0.55, 0.47, 1.02
    r = (a * a + h * h) / (2 * h)
    f0 = math.asin(a / r)
    n = 12
    for q0, q1, e in ((0.0, 0.07, 0.24), (0.065, 0.12, 0.18), (0.115, 0.17, 0.12)):
        o = [(c + (r - q0) * math.sin(-f0 + 2 * f0 * k / n), zi + h - r + (r - q0) * math.cos(-f0 + 2 * f0 * k / n)) for k in range(n + 1)]
        i_ = [(c + (r - q1) * math.sin(-f0 + 2 * f0 * k / n), zi + h - r + (r - q1) * math.cos(-f0 + 2 * f0 * k / n)) for k in range(n + 1)]
        for k in range(n):
            prisma(CP, [i_[k], i_[k + 1], o[k + 1], o[k]], -0.05, e)
    prisma(CP, [(c - 0.94, zi - 0.01)] + [(c + (r - 0.15) * math.sin(-f0 * 0.92 + 1.84 * f0 * k / n), zi + h - r + (r - 0.15) * math.cos(-f0 * 0.92 + 1.84 * f0 * k / n)) for k in range(n + 1)][::1] + [(c + 0.94, zi - 0.01)], -0.05, 0.05)
    # da lontano: mostra, trabeazione e timpano a sagome semplici
    p = [(c + r * math.sin(-f0 + f0 * k / 3), zi + h - r + r * math.cos(-f0 + f0 * k / 3)) for k in range(7)]
    lontana(CP, [(c - 1.01, zi - 0.22), (c + 1.01, zi - 0.22)] + p[::-1], 0.0, 0.17)
    lontana(SC, [(c + 0.36 * math.cos(math.pi * k / 4), z + 0.24 + 0.46 * math.sin(math.pi * k / 4)) for k in range(8)], 0.1, 0.24)
    lontana(CP, rett(c - w - t, c + w + t, FZ1, z + 0.34), 0.0, 0.07)
    for s in LAT:
        lontana(CP, rett(*sorted((c + s * w, c + s * (w + t))), FZ0, FZ1), 0.0, 0.07)
    # conchiglia in cima con le due volute
    zc = zi + h
    for k in range(5):
        an = math.radians(-60 + 30 * k)
        nastro(SC, [(c, zc - 0.10), (c + 0.13 * math.sin(an), zc - 0.06 + 0.17 * math.cos(an))], [0.05, 0.085], 0.10, 0.29)
    for s in LAT:
        kit.disc(SC, c + s * 0.095, zc - 0.10, 0.082, 0.10, 0.33, 12)
        kit.disc(SC, c + s * 0.095, zc - 0.10, 0.045, 0.30, 0.355, 8)
    prisma(SC, [(c - 0.09, zc - 0.42), (c + 0.09, zc - 0.42), (c + 0.13, zc - 0.16), (c - 0.13, zc - 0.16)], 0.04, 0.24)
    # medaglione, ghirlanda, mascherone
    zm = z + 0.30
    kit.disc(SC, c, zm, 0.30, 0.0, 0.13, 20)
    arco(SC, c, zm, 0.30, 0.30, 0.05, 0.10, 0.17, 20, 2 * math.pi)
    lathe_fronte(SC, c, zm, 0.13, [(0.215, 0.0), (0.17, 0.05), (0.09, 0.08), (0.0, 0.088)], 14)
    for s in LAT:
        for k in range(6):
            an = math.radians(-62 + 27 * k)
            x, y = c + s * 0.375 * math.cos(an), zm + 0.375 * math.sin(an)
            tx, ty = -s * math.sin(an), math.cos(an)
            nx, ny = s * math.cos(an), math.sin(an)
            for g in (-0.55, 0.25):
                nastro(SC, [(x, y), (x + 0.075 * (tx + g * nx), y + 0.075 * (ty + g * ny)), (x + 0.16 * (tx + g * 0.8 * nx), y + 0.16 * (ty + g * 0.8 * ny))], [0.05, 0.095, 0.02], 0.02, 0.12)
    for t in (-1, -0.5, 0, 0.5, 1):                        # panneggio che si apre sotto il medaglione
        nastro(SC, scultura.curva([(c + 0.07 * t, zm - 0.02), (c + 0.08 * t, zm - 0.20), (c + 0.12 * t, zm - 0.34), (c + 0.19 * t, zm - 0.47 + 0.04 * abs(t))], 2), [0.05, 0.05, 0.055, 0.06, 0.07, 0.08, 0.06], 0.05, 0.24 - 0.05 * abs(t))
    for s in LAT:
        kit.disc(SC, c + s * 0.19, zm - 0.45, 0.045, 0.02, 0.17, 8)
    kit.disc(SC, c, zm - 0.27, 0.05, 0.10, 0.27, 8)


def lathe_fronte(mat, x, z, d, prof, seg):
    """calotta tornita che guarda chi osserva: prof = [(raggio, sporgenza)]."""
    v = [kit.P(x + r * math.cos(2 * math.pi * k / seg), z + r * math.sin(2 * math.pi * k / seg), d + e) for r, e in prof[:-1] for k in range(seg)] + [kit.P(x, z, d + prof[-1][1])]
    m = len(prof) - 1
    f = [[j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k] for j in range(m - 1) for k in range(seg)]
    kit.add(mat, v, f + [[(m - 1) * seg + k, (m - 1) * seg + (k + 1) % seg, m * seg] for k in range(seg)])


def finestrella(c, w, z0=10.42, z1=11.28):
    box(VT, c - w, c + w, z0, z1, -0.28, -0.24)
    for s in LAT:
        box(AC, *sorted((c + s * w, c + s * (w - 0.05))), z0, z1, -0.26, -0.20)
    box(AC, c - w, c + w, z1 - 0.06, z1, -0.26, -0.20)


def ventaglio(c, w, z0, z1, n=5):
    """piattabanda a conci sopra le aperture del pianterreno."""
    for k in range(n):
        a, b = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
        g = 0.018
        prisma(PA, [(c + a * w + g, z0), (c + b * w - g, z0), (c + b * w * 1.32 - g, z1), (c + a * w * 1.32 + g, z1)], -0.05, 0.05 if k == n // 2 else 0.04)


def bugnato(a, b, vani, cap=(0.0, 0.0)):
    """corsi lisci separati da fughe larghe; vani = [(centro, mezza larghezza con la mostra, cima, ventaglio)]."""
    z, p = 0.86, 0.316
    while z < 3.90:
        z0, z1 = z + 0.02, min(z + p - 0.02, 3.93)
        tagli = []
        for c, w, h, ve in vani:
            if z0 < h - 0.02:
                tagli.append((c - w, c + w))
            elif ve:
                k = (min(z1, 3.93) - h) / (3.93 - h) * 0.32 + 1
                tagli.append((c - ve * k, c + ve * k))
        x = a
        for t0, t1 in sorted(tagli) + [(b, b)]:
            if t0 - x > 0.05:
                box(PA, x, t0, z0, z1, -0.05, 0.035)
            x = max(x, t1)
        z += p


def vetrina(c, w, z1, grata=0.0):
    """bottega: telaio, vetro scuro, eventuale grata sopra."""
    box(VT, c - w, c + w, 0.02, z1, -0.32, -0.26)
    for a, b in ((-w, -w + 0.06), (-0.03, 0.03), (w - 0.06, w)):
        box(PG, c + a, c + b, 0.02, z1 - grata, -0.28, -0.20)
    box(PG, c - w, c + w, z1 - grata - 0.07, z1 - grata, -0.28, -0.20)
    if grata:
        for k in range(7):
            z = z1 - grata + (k + 0.5) * grata / 7
            box(PG, c - w, c + w, z - 0.022, z + 0.022, -0.26, -0.20)


def tenda(c, w):
    """tenda da sole delle botteghe, senza insegne."""
    box(PG, c - w - 0.04, c + w + 0.04, 3.52, 3.66, 0.02, 0.20)
    wedge(TE, c - w, c + w, [(0.12, 3.60), (0.12, 3.57), (1.52, 2.66), (1.52, 2.50), (1.55, 2.50), (1.55, 2.69)])


def cornice_attico(pl):
    """cornicione del palazzetto, più semplice, con la cima annerita."""
    corsa(CP, pl, [(0.0, 11.44), (0.05, 11.46), (0.05, 11.50), (0.14, 11.52), (0.17, 11.58), (0.27, 11.62), (0.29, 11.66), (0.29, 11.74), (0.34, 11.76), (0.39, 11.80), (0.42, 11.84)], -0.3)
    corsa(SP, pl, [(0.40, 11.835), (0.45, 11.84), (0.46, 11.89), (0.42, 11.92), (0.02, 12.02)], -0.3)


def palazzetto():
    # fianchi
    for s in LAT:
        with fianco(s, W, D2, -L) as u:
            a, b = sorted((u(D2), u(-L)))
            fori = [(rett(u(d) - 0.52, u(d) + 0.52, 10.42, 11.28), -0.30) for d in ATTICO] + [(rett(u(d) - FW, u(d) + FW, FZ0, FZ1), -0.34) for d in NOBILI]
            po, wo, zo = (-48.90, 1.03, 3.70)
            fori += [(rett(u(po) - wo, u(po) + wo, 0.02, zo), -0.27), (tondo(u(-49.55), 5.05, 0.72 if s > 0 else 0.55, 24), -0.34)]
            fori += [(rett(u(-56.52) - 0.77, u(-56.52) + 0.77, 0.02, 3.35), -0.34), (rett(u(-60.22) - 0.92, u(-60.22) + 0.92, 0.02, 3.25), -0.34)]
            solido(PA, rett(a, b, -0.4, 11.95), fori, -0.6, 0.0)
            for d in ATTICO:
                finestrella(u(d), 0.52)
                for e in LAT:
                    mensola(u(d) + e * 0.74, 9.80, 11.47, 0.27, 0.25, piede=0.13, sotto=0.30, basso=0.62)
            for d in NOBILI:
                finestra_nobile(u(d))
            porta_fianco(u(po), wo, zo, 0.75)
            occhio(u(-49.55), 5.05, 0.72 if s > 0 else 0.55)
            mostra(u(-56.52), 0.77, 3.35, 0.14, PA, False)
            vetrina(u(-60.22), 0.92, 3.25, 0.75)
            anta_grigia(u(-56.52), 0.77, 0.02, 2.72, -0.26)
            grata(u(-56.52), 0.77, 2.76, 3.35)
            p, q = sorted((u(BUGNE), u(-L)))
            vani = [(u(-56.52), 0.93, 3.50, 0.80), (u(-60.22), 0.94, 3.27, 0.95)]
            bugnato(p, q, vani)
            ventaglio(u(-60.22), 0.95, 3.27, 3.93)
            ventaglio(u(-56.52), 0.80, 3.50, 3.93)
            for x0, x1 in liberi(p, q, [(u(-56.52), 0.91), (u(-60.22), 0.92)]):
                box(ZO, x0, x1, -0.4, 0.86, -0.05, 0.06)
            p, q = sorted((u(D2 - 0.02), u(-41.85)))       # lesena dove ricomincia il cornicione
            box(PA, p, q, -0.4, AR + 0.02, -0.05, 0.07)
            toppe(random.Random(40 + s), u, -42.0, -54.8, [(po, wo)])
    # facciata su Piazza Libertini
    with dietro():
        fori = [(rett(c - FW, c + FW, FZ0, FZ1), -0.34) for c in FIN]
        coppie = [c + e for c in FIN if c for e in (-0.545, 0.545)] + [0.0]
        mezza = lambda c: 0.545 if c == 0 else 0.36
        fori += [(rett(c - mezza(c), c + mezza(c), 10.42, 11.28), -0.30) for c in coppie]
        fori += [(rett(-1.02, 1.02, 0.02, 3.35), -0.30)] + [(rett(c - 0.90, c + 0.90, 0.02, 3.10), -0.34) for c in FIN if c]
        solido(PA, rett(-W, W, -0.4, 11.95), fori, -0.6, 0.0)
        for c in coppie:
            finestrella(c, mezza(c))
        for c in FIN:
            finestra_nobile(c)
            for e in ((-0.74, 0.74) if c == 0 else (-1.09, 0.0, 1.09)):
                mensola(c + e, 9.80, 11.47, 0.27, 0.25, piede=0.13, sotto=0.30, basso=0.62)
            if c:
                vetrina(c, 0.90, 3.10)
                tenda(c, 1.42)
                ventaglio(c, 0.95, 3.12, 3.93)
        portone()
        balcone()
        bugnato(-W, W, [(0.0, 1.28, 3.62, 1.05)] + [(c, 0.92, 3.12, 0.95) for c in FIN if c])
        ventaglio(0.0, 1.05, 3.62, 3.93)
        for x0, x1 in liberi(-W - 0.05, W + 0.05, [(0.0, 1.28)] + [(c, 0.90) for c in FIN if c]):
            box(ZO, x0, x1, -0.4, 0.86, -0.05, 0.06)
        for x in (-2.75, 2.75):                            # applique e targhe senza scritte
            box(FE, x - 0.06, x + 0.06, 2.55, 3.05, 0.02, 0.14)
    # fasce che girano attorno: architrave, davanzale, marcapiano
    architrave(GIRO)
    basso = [(W, BUGNE), (W, -L), (-W, -L), (-W, BUGNE)]
    corsa(CP, basso, [(0.0, 5.17), (0.03, 5.19), (0.03, 5.27), (0.07, 5.30), (0.14, 5.36), (0.16, 5.38), (0.16, 5.45), (0.13, 5.49), (0.0, 5.50)], -0.2)
    corsa(CP, basso, [(0.0, 3.93), (0.04, 3.94), (0.04, 4.02), (0.06, 4.04), (0.06, 4.14), (0.12, 4.18), (0.12, 4.23), (0.02, 4.28), (0.0, 4.29)], -0.2)
    cornice_attico(GIRO)
    corsa(SP, [(a * (W - 0.09) / W, max(b, -L + 0.09)) for a, b in GIRO], [(0.0, 13.18), (0.04, 13.20), (0.04, 13.33), (0.0, PAR)], -0.42)
    corsa(TK, [(a * (W - 0.09) / W, max(b, -L + 0.09)) for a, b in GIRO], [(0.0, 11.9), (0.0, 13.20)], -0.40)
    ringhiera([(W - 0.32, D2 - 0.1), (W - 0.32, -L + 0.32), (-W + 0.32, -L + 0.32), (-W + 0.32, D2 - 0.1)])


def grata(c, w, z0, z1):
    box(VT, c - w, c + w, z0 - 0.05, z1, -0.32, -0.28)
    box(PG, c - w, c + w, z0 - 0.06, z0 + 0.02, -0.30, -0.20)
    for k in range(6):
        z = z0 + (k + 0.7) * (z1 - z0) / 6
        box(PG, c - w, c + w, z - 0.02, z + 0.02, -0.28, -0.21)


def liberi(a, b, vani):
    out, x = [], a
    for c, w in sorted(vani):
        out.append((x, c - w))
        x = c + w
    return out + [(x, b)]


def portone():
    """portone di legno a due ante con i vetri smerigliati."""
    mostra(0.0, 1.02, 3.35, 0.22, CP, False)
    d = -0.24
    box(LG, -1.02, 1.02, 0.02, 3.35, d - 0.06, d)
    box(LG, -0.05, 0.05, 0.02, 3.35, d, d + 0.05)
    for s in LAT:
        c = s * 0.535
        q = lambda x0, x1, z0, z1, m: anello(LG, rett(c + x0 + 0.03, c + x1 - 0.03, z0 + 0.03, z1 - 0.03), rett(c + x0, c + x1, z0, z1), [(0, d - 0.01), (0, d + 0.02), (1, d + 0.035), (1, d - 0.01)]) or (
            box(CU, c + x0 + 0.03, c + x1 - 0.03, z0 + 0.03, z1 - 0.03, d - 0.01, d + 0.006) if m else None)
        for z0, z1 in ((3.02, 3.24), (2.70, 2.98)):
            for x0, x1 in ((-0.40, -0.24), (-0.20, 0.20), (0.24, 0.40)):
                q(x0, x1, z0, z1, True)
        q(-0.18, 0.18, 1.20, 2.62, True)
        for x0, x1 in ((-0.42, -0.22), (0.22, 0.42)):
            q(x0, x1, 1.20, 2.62, False)
        for x0, x1 in ((-0.42, -0.28), (-0.22, 0.22), (0.28, 0.42)):
            q(x0, x1, 0.92, 1.10, False)
        for k in range(5):
            x = c - 0.40 + 0.20 * k
            box(LG, x - 0.012, x + 0.012, 0.08, 0.84, d, d + 0.02)


def balcone():
    """balcone in pietra: lastra, parapetto traforato a girali, due mensole a voluta."""
    w, sp = 2.55, 0.98
    pl = [(-w, 0.0), (-w, sp - 0.04), (w, sp - 0.04), (w, 0.0)]
    corsa(CP, pl, [(-0.10, 4.22), (-0.04, 4.25), (0.0, 4.30), (0.04, 4.33), (0.04, 4.44), (0.0, 4.46)], -0.9)
    box(CP, -w + 0.12, w - 0.12, 4.205, 4.23, 0.0, sp - 0.16)
    box(LA, -w + 0.05, w - 0.05, 4.40, 4.47, 0.0, sp - 0.1)
    for s in LAT:
        mensola(s * 2.16, 2.95, 4.24, 0.34, 0.66, basso=0.50, sotto=0.36)
        box(CP, *sorted((s * (w - 0.30), s * (w - 0.02))), 4.45, 5.22, sp - 0.32, sp - 0.05)
        kit.disc(CP, s * (w - 0.16), 4.56, 0.085, sp - 0.06, sp - 0.01, 10)
    cima = [(-w, 0.0), (-w, sp - 0.05), (w, sp - 0.05), (w, 0.0)]
    corsa(CP, cima, [(-0.02, 5.20), (0.0, 5.22), (0.03, 5.26), (0.03, 5.36), (0.0, 5.38)], -0.30)
    corsa(CP, cima, [(-0.04, 4.45), (-0.02, 4.62), (-0.05, 4.64)], -0.24)

    def traforo(x0, x1, n, d0, d1):
        p = (x1 - x0) / n
        for k in range(n):
            c = x0 + (k + 0.5) * p
            for s in LAT:                                  # due riccioli e la foglia in mezzo
                chiocciola(CP, c + s * p * 0.245, 5.06, 0.115, d0, d1, s, 1.0, 0.34)
                nastro(CP, scultura.curva([(c + s * p * 0.47, 5.06), (c + s * p * 0.40, 4.90), (c + s * p * 0.22, 4.76), (c + s * p * 0.03, 4.63)], 3), 0.05, d0, d1)
                nastro(CP, [(c, 4.80), (c + s * 0.07, 4.90), (c + s * 0.10, 4.98)], [0.05, 0.05, 0.02], d0, d1)
            nastro(CP, [(c, 4.63), (c, 4.80), (c, 5.0)], [0.10, 0.09, 0.05], d0, d1)
            box(CP, c - 0.09, c + 0.09, 5.12, 5.21, d0, d1)
        for k in range(n + 1):
            x = x0 + k * p
            box(CP, x - 0.028, x + 0.028, 4.62, 5.21, d0, d1)
    traforo(-w + 0.30, w - 0.30, 7, sp - 0.24, sp - 0.13)
    lontana(CP, rett(-w, w, 4.22, 5.38), 0.0, sp)
    for s in LAT:
        lontana(SC, rett(s * 2.16 - 0.17, s * 2.16 + 0.17, 3.20, 4.22), 0.0, 0.45)
    for s in LAT:
        with faccia(*(((s * (w - 0.13), 0.0), (s * (w - 0.13), sp - 0.32)) if s < 0 else ((s * (w - 0.13), sp - 0.32), (s * (w - 0.13), 0.0)))) as m:
            traforo(-m, m, 1, -0.05, 0.05)


def ringhiera(pl):
    """ringhiera bianca della terrazza: correnti e bacchette."""
    z0, z1 = PAR + 0.08, PAR + 0.92
    for p, q in zip(pl, pl[1:]):
        with faccia(p, q) as w:
            for z, r in ((z0, 0.018), (z1, 0.026)):
                box(RB, -w, w, z - r, z + r, -r, r)
                lontana(RB, rett(-w, w, z - 0.03, z + 0.03), -0.03, 0.03)
            n = round(2 * w / 0.145)
            for k in range(n + 1):
                x, grosso = -w + 2 * w * k / n, k % 14 == 0 or k == n
                r = 0.026 if grosso else 0.010
                zb = PAR - 0.02 if grosso else z0
                v = [kit.P(x + r * a, z, r * b) for z in (zb, z1) for a, b in ((0, 1.2), (1.0, -0.6), (-1.0, -0.6))]
                kit.add(RB, v, [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])
                if grosso:
                    lontana(RB, rett(x - 0.03, x + 0.03, zb, z1), -0.03, 0.03)


# ---- sopra i tetti ---------------------------------------------------------------------------------------------------------------------------------------
def torre():
    """torre scenica in pietra a vista e corpo intonacato dietro."""
    zm = 20.15
    for s in LAT:
        with fianco(s, TX, T0, T1) as u:
            a, b = sorted((u(T0), u(T1)))
            fin = [-41.40, -46.05, -50.85]
            solido(TO, rett(a, b, 12.0, zm), [(rett(u(d) - 0.33, u(d) + 0.33, 18.45, 19.55), -0.42) for d in fin], -0.8, 0.0)
            for d in fin:
                box(BU, u(d) - 0.33, u(d) + 0.33, 18.45, 19.55, -0.44, -0.40)
                for e in (-0.11, 0.11):
                    box(FE, u(d) + e - 0.015, u(d) + e + 0.015, 18.45, 19.55, -0.36, -0.33)
            for d in (T0 - 0.35, T1 + 0.75):
                tube(FE, (u(d), 12.3, 0.11), (u(d), 24.2, 0.11), 0.075, seg=8)
                lathe(FE, u(d), 0.13, 24.2, [(0.0, 0.08), (0.22, 0.15), (0.26, 0.15)], seg=8)
        with fianco(s, TX - 0.1, T1, -58.6) as u:
            a, b = sorted((u(T1), u(-58.6)))
            solido(IN, rett(a, b, 12.0, 20.55), [(rett(u(-55.50) - 0.38, u(-55.50) + 0.38, 18.65, 19.85), -0.30)], -0.6, 0.0)
            box(BU, u(-55.50) - 0.38, u(-55.50) + 0.38, 18.65, 19.85, -0.32, -0.28)
            for k in range(6):
                box(FE, u(-55.50) - 0.38, u(-55.50) + 0.38, 18.74 + 0.2 * k, 18.78 + 0.2 * k, -0.2, -0.16)
            tube(FE, (u(T1 - 0.35), 12.3, 0.10), (u(T1 - 0.35), 19.4, 0.10), 0.07, seg=8)
            tube(FE, (u(T1 - 0.35), 19.4, 0.10), (u(T1 - 0.02), 20.0, 0.10), 0.07, seg=8)
    for d0, d1 in ((T0 - 0.6, T0), (T1, T1 + 0.6)):        # testate
        box(TO, -TX, TX, 12.0, zm, d0, d1)
    box(TK, -TX - 0.001, TX + 0.001, zm - 0.02, TZ - 0.14, T1 - 0.001, T0 + 0.001)
    giro(TK, TX, T0, T1, [(0.0, zm - 0.10), (0.07, zm - 0.07), (0.07, zm + 0.10), (0.0, zm + 0.16)])
    giro(SP, TX, T0, T1, [(0.0, TZ - 0.20), (0.05, TZ - 0.18), (0.05, TZ - 0.02), (0.0, TZ)], coperchio=TZ)
    box(IN, -TX + 0.1, TX - 0.1, 12.0, 20.55, -58.6, T1 - 0.02)
    giro(SP, TX - 0.1, T1, -58.6, [(0.0, 20.53), (0.04, 20.55), (0.04, 20.67), (0.0, 20.70)], coperchio=20.70)
    box(SP, -6.0, 6.0, 20.69, 20.84, -58.6, T1)
    with faccia((TX - 0.1, -58.6), (-TX + 0.1, -58.6)):
        for k, x in enumerate((-0.15, 0.55)):              # antenna
            tube(FE, (x, 20.8, -0.6), (x, 21.9 + 0.4 * k, -0.6), 0.02, seg=4)
            for j in range(4):
                tube(FE, (x - 0.32 + 0.05 * j, 21.5 + 0.12 * j, -0.6), (x + 0.32 - 0.05 * j, 21.5 + 0.12 * j, -0.6), 0.008, seg=3)


def giro(mat, x, d0, d1, prof, coperchio=None):
    """cornice chiusa attorno a un volume rettangolare (d0 verso la piazza)."""
    corsa(mat, [(-x, d1), (-x, d0), (x, d0), (x, d1)], prof, -0.3)
    corsa(mat, [(x, d0), (x, d1), (-x, d1), (-x, d0)], prof, -0.3)
    if coperchio:
        box(mat, -x, x, coperchio - 0.12, coperchio, d1, d0)


def tetti():
    box(LA, -WS + 0.3, WS - 0.3, 11.7, 12.10, -L + 0.4, -0.6)
    # tetto di tegole a padiglione sul foyer
    x0, a, b, r = 11.35, -3.9, -14.0, 6.6
    m = (a + b) / 2
    box(FK, -x0 + 0.15, x0 - 0.15, 12.0, 12.75, b + 0.15, a - 0.15)
    v = [kit.P(-x0, 12.72, a), kit.P(x0, 12.72, a), kit.P(x0, 12.72, b), kit.P(-x0, 12.72, b), kit.P(-r, 14.55, m), kit.P(r, 14.55, m)]
    kit.add(TT, v, [[0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4], [3, 2, 1, 0]])
    # sala: tamburo a sedici lati e tetto conico di lamiera, tagliati dalla torre scenica
    dc, n = -26.8, 24
    for mat, prof in ((FK, [(10.35, 12.0), (10.35, 13.55), (10.05, 13.60), (10.05, 12.0)]), (IN, [(9.75, 12.0), (9.75, 14.35), (9.5, 14.35), (9.5, 12.0)])):
        v = [kit.P(q * math.cos(2 * math.pi * k / n), z, dc + q * math.sin(2 * math.pi * k / n)) for k in range(n) for q, z in prof]
        kit.add(mat, v, [[4 * k + j, 4 * ((k + 1) % n) + j, 4 * ((k + 1) % n) + (j + 1) % 4, 4 * k + (j + 1) % 4] for k in range(n) for j in range(4)])
    n = 40
    q = [(9.95, 14.30), (9.95, 14.38), (2.8, 16.55), (2.8, 16.75), (0.0, 17.45)]
    v = [kit.P(r_ * math.cos(2 * math.pi * k / n), z, dc + r_ * math.sin(2 * math.pi * k / n)) for r_, z in q[:-1] for k in range(n)] + [kit.P(0, q[-1][1], dc)]
    kit.add(LM, v, [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(3) for k in range(n)] + [[3 * n + k, 3 * n + (k + 1) % n, 4 * n] for k in range(n)] + [list(range(n))[::-1]])
    for k in range(n):                                     # aggraffature della lamiera
        t = 2 * math.pi * k / n
        tube(LM, (9.9 * math.cos(t), 14.40, dc + 9.9 * math.sin(t)), (2.85 * math.cos(t), 16.57, dc + 2.85 * math.sin(t)), 0.035, seg=3)
    # condizionatori sulla terrazza a sud
    for d in (-44.2, -47.3, -50.4):
        box(AC, 9.1, 10.2, 12.25, 13.75, d - 1.15, d + 1.15)
        for e in (-0.55, 0.55):
            lathe(FE, 9.65, d + e, 13.74, [(0.0, 0.42), (0.03, 0.42)], seg=12)


def fuori():
    """pluviali e vasi di terracotta lungo Via Trinchese."""
    for s in LAT:
        for d in PLUVIALI[s]:
            filo = WS if d > D1 else WM if d > D2 else W
            pluviale(s, d, filo, 10.85 if d > D1 or d < D2 else 12.35)
    for d in VASI:
        lathe(CT, -WS - 0.55, d, 0.0, [(0.0, 0.24), (0.38, 0.34), (0.40, 0.38), (0.47, 0.38), (0.47, 0.31), (0.40, 0.30)], seg=10)
        lathe(MD, -WS - 0.55, d, 0.38, [(0.0, 0.31), (0.03, 0.30)], seg=8)


VASI = (-11.4, -12.6, -20.9, -33.6)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(FA, -W, W, -0.4, 11.9, -L, DF)
        for s in LAT:
            x = lambda a, b: sorted((s * a, s * b))
            box(FA, *x(PIL, W), -0.4, 11.9, -DP - 1.6, 0.05)
            box(FA, *x(XP, PIL + 0.1), 0.0, 9.5, DF, -0.95)
            box(FA, *x(WS - 0.4, WS), 11.9, PAR, -L, -DP)
            box(ZO, *x(7.56, PIL), -0.4, ZB, -1.5, -0.05)
            for k, c in enumerate(COL):
                kit.cyl(CO, s * c, AX, ZP, AR, 0.42, 0.38, seg=8)
        box(FA, -PIL, PIL, AR, 11.9, DF, FR)
        box(FA, -PIL, PIL, 11.8, 12.1, DF, FR)
        for x1, z, d1 in ((7.55, ZP, -0.02), (7.90, 0.54, 0.31), (8.23, 0.36, 0.64), (8.60, 0.18, 0.97)):
            box(GR, -x1, x1, -0.4, z, DF, d1)
        box(TO, -TX, TX, 11.9, TZ, T1, T0)
        box(IN, -TX + 0.1, TX - 0.1, 11.9, 20.7, -58.6, T1)
        box(PA, -W, W, 11.9, PAR, -L, -L + 0.4)
        kit.cyl(LM, 0.0, -26.8, 11.9, 14.4, 10.3, seg=12)
        kit.lathe(LM, 0.0, -26.8, 14.4, [(0.0, 9.9), (3.05, 0.3)], seg=12)
        box(CP, -2.55, 2.55, 4.22, 5.38, -L - 0.98, -L)
    solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    piloni()
    cornicione()
    trabeazione()
    portico()
    for s in LAT:
        fianco_davanti(s)
        fianco_mezzo(s)
    palazzetto()
    torre()
    tetti()
    fuori()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.5
    ob["lod1_fermi"] = ",".join((FA, FI, FK, PA, TO, TK, IN, PO, GR, ZO, LM, TT, LA, VT))
    ob["lod1_via"] = ",".join((RB, MD, LE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1912, {
        SC: rumore(0.07, 0.003), CP: rumore(0.07, 0.003), OM: rumore(0.05, 0.0), SP: rumore(0.20, 0.05), GR: ("conci", 128, 3, 2, 0.03, 0.86, 0.05), TT: ("conci", 128, 10, 10, 0.10, 0.70, 0.08), LM: rumore(0.05, 0.0), LA: rumore(0.08, 0.02),
        LE: rumore(0.03, 0.0), PG: rumore(0.03, 0.0), VT: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), RB: rumore(0.02, 0.0), TE: rumore(0.03, 0.0), BU: rumore(0.02, 0.0), MD: rumore(0.12, 0.03), CT: rumore(0.07, 0.01), AC: rumore(0.03, 0.0), IN: ("colature", 256, 0.42, (0.40, 0.37, 0.31)), FK: ("colature", 256, 0.36, (0.36, 0.32, 0.26))})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, lungo, var, macchie, buchi, giunto, seme in ((CO, 4, 250, 0.020, 0.055, 60, 0.90, 4), (FA, 16, 34, 0.022, 0.045, 160, 0.93, 5), (FI, 16, 34, 0.030, 0.075, 260, 0.91, 7), (PA, 16, 34, 0.024, 0.065, 160, 0.93, 9),
                                                                (ZO, 12, 36, 0.055, 0.10, 900, 0.84, 10), (TO, 15, 30, 0.035, 0.085, 260, 1.20, 11), (TK, 15, 30, 0.05, 0.16, 420, 1.12, 12), (PO, 16, 34, 0.020, 0.055, 160, 0.94, 13)):
        img[nome] = soleto.conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme)
    img[LG] = soleto.tavole(LG)
    img[CU] = soleto.tavole(CU)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
