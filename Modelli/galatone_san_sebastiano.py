"""
Chiesa di San Sebastiano (e San Rocco) a Galatone, in Via Convento accanto al municipio: facciata di carparo a due ordini del 1712, ionico sotto e
composito sopra, portale del Cinquecento coi leoni, la lapide e la statuetta del santo, finestrone con la transenna a fori, frontone mosso coi vasi.
A destra il muro bianco con l'arco cieco dell'ex convento, che la unisce al palazzo vicino.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatone_san_sebastiano.blend --python Modelli/galatone_san_sebastiano.py [-- bozza]
    blender -b Modelli/galatone_san_sebastiano.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con le macchine ricostruite insieme (Tools/sorgenti/galatone_san_sebastiano/misure.json). Fonti e stime: LEGGIMI.md. I rilievi stanno in
galatone_san_sebastiano_figure.py.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso lo slargo (0 = muro), z = 0 al selciato davanti alla porta, che nel
gioco sta a ZB dal punto del luogo.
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
import galatina_grazia as gzg  # noqa: E402
import galatone_san_sebastiano_figure as figure  # noqa: E402
import gallipoli_immacolata as gim  # noqa: E402
import gallipoli_san_domenico as gsd  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from galatina_grazia import due, giro, lato, snello, tra  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_immacolata import lastra  # noqa: E402
from gallipoli_san_domenico import dentelli, disco  # noqa: E402
from kit import box, tube  # noqa: E402
from scultura import anello, corsa, curva, onda, solido  # noqa: E402

ID = "galatone_san_sebastiano"
N, FILE = "gse_", "galatone_ss_"
LAT = (-1, 1)
MB, MA, PB, PA, ZO, TI, CO, CN, FR, DE, SF, SB, SN, SX, PO, PR, PI, MR, NI, TR, BU, PV, FE, GR, LE, IN, TE, IB, IG, PL, LG, FO, ZA = (N + n for n in (
    "muro_basso", "muro_alto", "lesene_basse", "lesene_alte", "zoccolo", "timpano", "cornici", "cornici_nere", "fregi", "dentelli", "rilievi", "incavi", "rilievi_scuri", "incavi_scuri", "portale", "rilievi_portale",
    "incavi_portale", "lapide", "nicchie", "transenna", "buio", "porta", "ferro", "gradini", "leoni", "fianchi", "terrazza", "intonaco", "cornice_gialla", "pilastro", "infisso", "fondi", "zoccolo_alto"))
COF, CNF, POF, ZOF = N + "cornici_fini", N + "cornici_nere_fini", N + "portale_fine", N + "zoccolo_fine"
GEMELLI = {COF: CO, CNF: CN, POF: PO, ZOF: ZO}                       # spariscono da lontano, al loro posto lo stesso pezzo con pochi punti
kit.COLORS.update({
    MB: (0.722, 0.628, 0.455), MA: (0.708, 0.612, 0.480), PB: (0.708, 0.640, 0.508), PA: (0.700, 0.622, 0.508), ZO: (0.720, 0.668, 0.560), TI: (0.738, 0.660, 0.560), CO: (0.580, 0.470, 0.330), CN: (0.385, 0.345, 0.262),
    FR: (0.640, 0.525, 0.380), DE: (0.560, 0.455, 0.325), SF: (0.650, 0.560, 0.440), SB: (0.450, 0.370, 0.270), SN: (0.520, 0.455, 0.365), SX: (0.330, 0.280, 0.215), PO: (0.748, 0.655, 0.500), PR: (0.735, 0.640, 0.490),
    PI: (0.500, 0.390, 0.262), MR: (0.820, 0.800, 0.755), NI: (0.610, 0.500, 0.370), TR: (0.700, 0.625, 0.480), BU: (0.075, 0.066, 0.055), PV: (0.075, 0.170, 0.165), FE: (0.090, 0.085, 0.080), GR: (0.545, 0.510, 0.440),
    LE: (0.470, 0.440, 0.375), IN: (0.655, 0.575, 0.450), TE: (0.500, 0.480, 0.430), IB: (0.780, 0.755, 0.700), IG: (0.690, 0.585, 0.390), PL: (0.640, 0.540, 0.350), LG: (0.300, 0.255, 0.205), FO: (0.350, 0.285, 0.195), ZA: (0.570, 0.512, 0.412)})
kit.TILE.update({MB: 3.4, MA: 3.4, PB: 3.4, PA: 3.4, ZO: 3.0, TI: 3.4, CO: 2.0, CN: 1.8, FR: 2.0, DE: 1.6, SF: 1.0, SB: 1.0, SN: 1.0, SX: 1.0, PO: 1.6, PR: 0.9, PI: 0.9, MR: 1.2, NI: 1.6, TR: 1.2, BU: 1.0, PV: 1.0, FE: 0.5,
                 GR: 1.8, LE: 0.9, IN: 3.4, TE: 3.0, IB: 4.0, IG: 1.8, PL: 3.0, LG: 1.0, FO: 1.0, ZA: 3.0})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]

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


ZB = round(terra(0.0, 1.2) + 0.012, 3)


def _punto(x, z, d):
    """come kit.P, con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z + ZB


kit.P = _punto

# ---- misure (metà destra, z dal selciato) ------------------------------------------------------------------------------------------------------
W, WU, DM, FONDO = 6.50, 6.45, -0.90, -1.30                 # mezza facciata sotto e sopra, spessore, piede sotto terra
E1, E2 = 0.06, 0.12                                         # sporgenza delle mezze lesene e delle lesene
Q = ((2.01, 3.74, E1), (2.39, 3.25, E2))                    # lesene basse
R_ = ((2.18, 3.45, E1), (2.50, 3.11, E2))                   # lesene alte
ZP, ZK, ZT = 1.63, 8.08, 8.65                               # ordine basso: zoccolo, collarino, architrave
UK, UT, UC = 16.85, 17.55, 19.05                             # ordine alto: collarino, architrave, cima
NB, NRB, NZB0, NZB1 = 4.37, 0.45, 3.70, 5.39                # nicchie basse: asse, raggio, piede, imposta
NA, NRA, NZA0, NZA1 = 4.53, 0.43, 13.62, 15.03              # nicchie alte
WD, ZSG, ZD, DD = 1.03, 0.99, 4.69, -0.23                   # porta: mezza luce, soglia, architrave, arretramento
WF, FZ0, FZI, FZ1 = 0.91, 12.10, 14.60, 15.10               # finestrone
DR = -34.9
NAVE = [(-6.75, DM), (-6.75, DR), (3.45, -36.4), (5.35, -27.3), (6.15, -9.3), (6.45, DM)]


def pianta(ordine, pieno=True, o=0.0):
    """linea di pianta (metà destra) con le lesene: pieno = anche le mezze lesene dietro."""
    w, a, b, c = (W, Q[0], Q[1], (5.20, 5.62)) if ordine == 1 else (WU, R_[0], R_[1], (5.43, 5.78))
    if pieno:
        m = [(0.0, 0.0), (a[0] - o, 0.0), (a[0] - o, E1), (b[0] - o, E1), (b[0] - o, E2), (b[1] + o, E2), (b[1] + o, E1), (a[1] + o, E1), (a[1] + o, 0.0), (c[0] - o, 0.0), (c[0] - o, E1), (c[1] - o, E1), (c[1] - o, E2), (w, E2), (w, DM)]
    else:
        e = E2 + 0.03
        m = [(0.0, 0.0), (b[0], 0.0), (b[0], e), (b[1], e), (b[1], 0.0), (c[1], 0.0), (c[1], e), (w + 0.03, e), (w + 0.03, DM)]
    return due(m)


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def arco(c, r, z0, zi, n=14):
    return [(c + r, z0)] + giro(c, zi, r, r, n, 0.0, math.pi) + [(c - r, z0)]


def cornice(pl, prof, dietro=-0.25, tol=0.045, mat=COF):
    """corsa ricca da vicino e lo stesso profilo con pochi punti da lontano."""
    corsa(mat, pl, prof, dietro)
    g = snello(prof, tol)
    g, m = g + [(dietro, g[-1][1]), (dietro, g[0][1])], len(g)
    linee, n = [scultura.scosta(pl, o) for o, _ in g], len(g)
    v = [kit.P(linee[j][i][0], g[j][1], linee[j][i][1]) for i in range(len(pl)) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(pl) - 1) for j in range(n) if j != m]
    scultura._LONTANO.append((GEMELLI[mat], v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]]))


def posa(mat, pezzo, *a, **k):
    """come scultura.posa; i rilievi grandi prendono lo scuro negli incavi."""
    scuro = {SF: SB, SN: SX, PR: PI}.get(mat)
    if scuro is None or len(pezzo[1]) < 250:
        return scultura.posa(mat, pezzo, *a, **k)
    chiare, scure = gbt.ombre(pezzo, 0.88, 0.0)
    scultura.posa(mat, (pezzo[0], chiare), *a, **k)
    scultura.posa(scuro, (pezzo[0], scure), *a, **k)


def crosta(mat, dentro, fuori):
    """guscio chiuso fra due griglie uguali di punti (x, z, d)."""
    n, m = len(dentro[0]), len(dentro)
    v = [kit.P(*p) for g in (dentro, fuori) for r in g for p in r]
    q = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]
    bordo = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    k = n * m
    kit.add(mat, v, q + [[a + k for a in p[::-1]] for p in q] + [[a, b, b + k, a + k] for a, b in zip(bordo, bordo[1:] + bordo[:1])])


def conca(c, r, z0, zi, costole, prof=0.40):
    """interno di una nicchia: mezzo cilindro e semicatino, liscio (costole = 0) o a conchiglia."""
    n = 12
    G = [math.pi * i / n for i in range(n + 1)]
    crosta(NI, *([[(c + r * k * math.cos(a), z, -0.02 - prof * k * math.sin(a)) for a in G] for z in (z0 - 0.02, (z0 + zi) / 2, zi)] for k in (1.0, 1.10)))
    m = max(n, 2 * costole)
    dentro = []
    for j in range(6):
        b = math.pi / 2 * 0.96 * j / 5
        k = [1 - (0.11 if costole and i % 2 else 0.0) * math.sin(b * 2) ** 0.7 for i in range(m + 1)]
        dentro.append([(c + r * math.cos(math.pi * i / m) * math.cos(b) * k[i], zi + r * math.sin(math.pi * i / m) * math.cos(b) * k[i], -0.02 - prof * math.sin(b)) for i in range(m + 1)])
    crosta(NI, dentro, [[(c + (x - c) * 1.10, zi + (z - zi) * 1.10, d * 1.10 - 0.01) for x, z, d in q] for q in dentro])
    lastra(NI, [(c + r * math.cos(a), -0.02 - prof * math.sin(a)) for a in G] + [(c - r, 0.0), (c + r, 0.0)], z0 - 0.10, z0)


# ---- muri e lesene ---------------------------------------------------------------------------------------------------------------------------
def muri():
    for s in LAT:                                            # ordine basso: un pannello per nicchia, uno sopra la porta
        x0, x1 = tra(s, 2.0, W)
        solido(MB, rett(x0, x1, ZP - 0.1, 9.70), [(arco(s * NB, NRB, NZB0, NZB1), None)], -0.55, 0.0)
        box(MB, x0, x1, FONDO, ZP - 0.1, -0.55, 0.0)
        box(MB, *tra(s, WD, 2.0), FONDO, ZD, -0.55, 0.0)
        box(MB, *tra(s, W - 0.55, W), FONDO, 9.70, DM, -0.55)
        x0, x1 = tra(s, WF + 0.02, WU)                      # ordine alto
        solido(MA, rett(x0, x1, 9.9, 18.60), [(arco(s * NA, NRA, NZA0, NZA1), None)], -0.55, 0.0)
        box(MA, *tra(s, WU - 0.55, WU), 9.9, 18.60, DM, -0.55)
    box(MB, -2.0, 2.0, ZD, 9.70, -0.55, 0.0)
    box(MB, -WD, WD, FONDO, ZSG - 0.01, -0.55, -0.02)
    box(MA, -WF - 0.02, WF + 0.02, 9.9, FZ0, -0.55, 0.0)
    prisma(MA, [(WF + 0.02, FZI)] + volta(WF, 0.0, 12) + [(-WF - 0.02, FZI), (-WF - 0.02, 18.60), (WF + 0.02, 18.60)], -0.55, 0.0)
    box(MA, -WU, WU, 18.4, UC - 0.05, DM, 0.0)               # la muratura dietro la cornice in alto
    box(MB, -W, W, 9.6, 10.2, DM, 0.0)
    box(IN, -W + 0.5, W - 0.5, 15.0, 18.5, DM, -0.54)        # il retro della facciata, sopra il tetto (stimato)


def volta(r, o, n):
    """arco ribassato del finestrone da destra a sinistra; o = quanto si allarga."""
    h = FZ1 - FZI
    q = (r * r + h * h) / (2 * h)
    a = math.asin(r / q)
    return [((q + o) * math.sin(t), FZ1 - q + (q + o) * math.cos(t)) for t in (a - 2 * a * i / n for i in range(n + 1))]


def lesene():
    for (h, l), mat, z0, z1, (c0, c1), w in ((Q, PB, ZP - 0.05, ZT, (5.20, 5.62), W), (R_, PA, 10.6, UT, (5.43, 5.78), WU)):
        for s in LAT:
            box(mat, *tra(s, h[0], h[1]), z0, z1, -0.05, E1)
            box(mat, *tra(s, l[0], l[1]), z0, z1, 0.0, E2)
            box(mat, *tra(s, c0, w), z0, z1, -0.05, E1)
            box(mat, *tra(s, c1, w), z0, z1, 0.0, E2)
    # zoccolo di sotto: fascia larga consumata e modanatura
    for s in LAT:
        q = lato([p for p in pianta(1) if p[0] > 1.7], s)
        corsa(ZO, q, [(0.0, FONDO), (0.055, FONDO), (0.055, 1.47), (0.0, 1.47)], -0.05)
        cornice(q, [(0.0, 1.455), (0.060, 1.460), (0.085, 1.495), (0.095, 1.530), (0.095, 1.575), (0.060, 1.600), (0.030, 1.640), (0.0, 1.680)], -0.05, 0.03, ZOF)
    # zoccolo di sopra, coi piedistalli sotto le lesene
    for s in LAT:
        q = lato([(1.72, 0.022), (R_[0][0] - 0.06, 0.022), (R_[0][0] - 0.06, 0.13), (R_[1][0] - 0.05, 0.13), (R_[1][0] - 0.05, 0.19), (R_[1][1] + 0.05, 0.19), (R_[1][1] + 0.05, 0.13), (R_[0][1] + 0.06, 0.13), (R_[0][1] + 0.06, 0.05), (5.37, 0.05), (5.37, 0.13),
                  (5.73, 0.13), (5.73, 0.19), (WU + 0.05, 0.19), (WU + 0.05, DM)], s)
        corsa(ZA, q, [(0.0, 10.5), (0.0, 11.42), (-0.02, 11.42)], -0.25)
        cornice(q, [(0.0, 11.390), (0.020, 11.405), (0.030, 11.440), (0.065, 11.470), (0.075, 11.485), (0.075, 11.530), (0.030, 11.560), (-0.02, 11.590)], -0.20, 0.03, CNF)
        for a, b in ((R_[0][0], R_[0][1]), (5.43, WU)):     # basette
            box(PA, *tra(s, a, b + (0.02 if b == WU else 0.0)), 11.55, 11.80, 0.0, E2 + 0.025)
    for s in LAT:                                            # collarini
        for k, (h, l, c0, c1, w, z) in enumerate(((Q[0], Q[1], 5.20, 5.62, W, ZK - 0.10), (R_[0], R_[1], 5.43, 5.78, WU, UK - 0.05))):
            for pl in ([(h[0], 0.0), (h[0], E1), (l[0], E1), (l[0], E2), (l[1], E2), (l[1], E1), (h[1], E1), (h[1], 0.0)], [(c0, 0.0), (c0, E1), (c1, E1), (c1, E2), (w, E2), (w, DM)]):
                corsa(SF, lato(pl, s), [(0.0, z), (0.028, z + 0.012), (0.034, z + 0.035), (0.028, z + 0.058), (0.0, z + 0.070)], -0.03)


def capitelli(D):
    # ionici: due volute per lesena e una per mezza lesena, ovoli e abaco
    for s in LAT:
        for (a, b), e, vol in ((Q[0][:2], E1, (Q[0][0] + 0.02, Q[0][1] - 0.02)), (Q[1][:2], E2, (Q[1][0] + 0.02, Q[1][1] - 0.02)), ((5.20, W), E1, (5.22,)), ((5.62, W), E2, (5.64, W - 0.02))):
            for x in vol:
                posa(SF, D["voluta"], s * x, 8.425, e + 0.035, 1.0, s if x < (a + b) / 2 else -s)
                disco(FR, s * x, 8.425, 0.145, -0.05, e + 0.040, 12)
        for a, b, e in ((*Q[1][:2], E2), (5.62, W, E2)):
            n = max(3, round((b - a - 0.30) / 0.15))
            for i in range(n):
                posa(SF, D["ovolo_c"], s * (a + 0.15 + (b - a - 0.30) * (i + 0.5) / n), 8.33, e, 1.0)
            box(FR, *tra(s, a, b), 8.50, 8.56, 0.0, e + 0.055)
        for x in (Q[0][0], Q[0][1]):
            box(FR, *tra(s, x - 0.02, x + 0.02), 8.33, 8.56, 0.0, E1 + 0.04)
        with ldn.lato(*(((W, 0.0), (W, DM)) if s > 0 else ((-W, DM), (-W, 0.0)))) as m:      # la voluta sul fianco
            posa(SF, D["voluta"], -s * (m - 0.02), 8.425, 0.03, 1.0, s)
            box(FR, -m, m, 8.50, 8.56, -0.05, 0.05)
    for s in LAT:                                            # abaco
        for pl in ([(Q[0][0] - 0.10, 0.0), (Q[0][0] - 0.10, E1 + 0.02), (Q[1][0] - 0.06, E1 + 0.02), (Q[1][0] - 0.06, E2 + 0.02), (Q[1][1] + 0.06, E2 + 0.02), (Q[1][1] + 0.06, E1 + 0.02), (Q[0][1] + 0.10, E1 + 0.02), (Q[0][1] + 0.10, 0.0)],
                   [(5.10, 0.0), (5.10, E1 + 0.02), (5.56, E1 + 0.02), (5.56, E2 + 0.02), (W + 0.02, E2 + 0.02), (W + 0.02, DM)]):
            corsa(FR, lato(pl, s), [(0.0, 8.555), (0.050, 8.565), (0.085, 8.600), (0.085, 8.645), (0.0, 8.655)], -0.05)
    # compositi
    kx, kz = 0.92, 1.0
    for s in LAT:
        posa(SN, D["capitello"], s * (R_[1][0] + R_[1][1]) / 2, UK, E2 - 0.01, kx, 1, kz=kz)
        for x, v in ((R_[1][0], -1), (R_[1][1], 1)):
            posa(SN, D["mezzo_cap"], s * x, UK, E1 - 0.01, 1.04, s * v, kz=kz)
        posa(SN, D["capitello"], s * (5.78 + WU) / 2, UK, E2 - 0.01, 1.00, 1, kz=kz)
        posa(SN, D["mezzo_cap"], s * 5.80, UK, E1 - 0.01, 1.04, -s, kz=kz)
        with ldn.lato(*(((WU, 0.0), (WU, DM)) if s > 0 else ((-WU, DM), (-WU, 0.0)))) as m:
            posa(SN, D["capitello"], -s * (m - 0.34), UK, 0.0, 1.00, 1, kz=kz)


def trabeazioni():
    # ---- in mezzo
    p = pianta(1, True, 0.03)
    cornice(p, [(0.0, 8.640), (0.020, 8.645), (0.020, 8.790), (0.045, 8.800), (0.045, 8.960), (0.070, 8.970), (0.070, 9.080), (0.100, 9.110), (0.115, 9.150), (0.0, 9.170)], -0.10, 0.03)
    corsa(FR, p, [(0.014, 9.15), (0.014, 9.62)], -0.10)     # 14 mm fuori dal muro: a filo sfarfalla
    b = pianta(1, False)
    cornice(b, [(-0.02, 9.560), (0.030, 9.570), (0.060, 9.630), (0.060, 9.660)], -0.15, 0.03)
    dentelli(DE, b, 0.030, 9.660, 9.832, 0.165, 0.58, 0.115)
    corsa(FO, b, [(0.030, 9.650), (0.030, 9.860)], -0.15)
    cornice(b, [(0.060, 9.835), (0.170, 9.860), (0.200, 9.920), (0.300, 9.985), (0.330, 10.010), (0.560, 10.040), (0.560, 10.170), (0.590, 10.190)], -0.20, 0.05)
    cornice(b, [(0.560, 10.185), (0.600, 10.200), (0.625, 10.260), (0.690, 10.360), (0.725, 10.380), (0.725, 10.540), (0.690, 10.580), (0.0, 10.760)], -0.30, 0.05, CNF)
    # ---- in alto
    p = pianta(2, True, 0.03)
    cornice(p, [(0.0, UT - 0.01), (0.020, UT), (0.020, 17.640), (0.040, 17.650), (0.040, 17.750), (0.060, 17.755), (0.075, 17.800), (0.085, 17.850), (0.0, 17.860)], -0.10, 0.03)
    corsa(FR, p, [(0.014, 17.84), (0.014, 18.16)], -0.10)
    b = pianta(2, False)
    cornice(b, [(-0.02, 18.110), (0.025, 18.120), (0.050, 18.175), (0.050, 18.200)], -0.15, 0.03)
    dentelli(DE, b, 0.025, 18.200, 18.372, 0.150, 0.58, 0.110)
    corsa(FO, b, [(0.025, 18.190), (0.025, 18.400)], -0.15)
    cornice(b, [(0.055, 18.375), (0.150, 18.400), (0.175, 18.450), (0.250, 18.505), (0.275, 18.520), (0.440, 18.545), (0.440, 18.690), (0.470, 18.705)], -0.20, 0.05)
    cornice(b, [(0.440, 18.700), (0.475, 18.715), (0.500, 18.770), (0.555, 18.860), (0.585, 18.875), (0.585, 19.010), (0.555, UC), (0.0, 19.200)], -0.30, 0.05, CNF)


# ---- nicchie --------------------------------------------------------------------------------------------------------------------------------
def nicchie_basse(D):
    for s in LAT:
        c = s * NB
        conca(c, NRB, NZB0, NZB1, 0)
        g = lambda r: giro(c, NZB1, r, r, 16, 0.0, math.pi)
        prisma(PO, [(c + 0.60, NZB0)] + [(c + 0.60, 5.98), (c - 0.60, 5.98), (c - 0.60, NZB0), (c - NRB, NZB0)] + g(NRB)[::-1] + [(c + NRB, NZB0)], -0.02, 0.030)
        nx = [(-0.0, 0.02), (0.0, 0.055), (0.05, 0.065), (0.085, 0.060), (0.090, 0.045)]
        for (r0, d0), (r1, d1) in zip(nx, nx[1:]):
            crosta(POF, [[(x, z, d0) for x, z in g(NRB + r0)], [(x, z, d1) for x, z in g(NRB + r1)]], [[(x, z, 0.0) for x, z in g(NRB + r0)], [(x, z, 0.0) for x, z in g(NRB + r1)]])
        for v in LAT:
            box(PO, *sorted((c + v * NRB, c + v * (NRB + 0.085))), NZB0, NZB1, 0.0, 0.055)
            box(PO, *sorted((c + v * 0.56, c + v * 0.71)), NZB0, 5.80, -0.02, 0.085)
            box(PO, *sorted((c + v * 0.545, c + v * 0.725)), NZB0, NZB0 + 0.12, -0.02, 0.105)
            box(PO, *sorted((c + v * 0.545, c + v * 0.725)), 5.78, 5.90, -0.02, 0.110)
        q = [(c - 0.73, -0.02), (c - 0.73, 0.075), (c + 0.73, 0.075), (c + 0.73, -0.02)]
        cornice(q, [(0.0, 5.880), (0.020, 5.890), (0.035, 5.940), (0.085, 5.990), (0.105, 6.000), (0.105, 6.070), (0.140, 6.120), (0.150, 6.170), (0.0, 6.195)], -0.07, 0.04, POF)
        q = [(c - 0.70, -0.02), (c - 0.70, 0.050), (c + 0.70, 0.050), (c + 0.70, -0.02)]     # davanzale
        cornice(q, [(0.0, 3.500), (0.030, 3.510), (0.045, 3.555), (0.105, 3.590), (0.125, 3.600), (0.125, 3.665), (0.090, 3.690), (0.0, 3.705)], -0.05, 0.04, POF)
        t = [(0.52, 3.52), (0.52, 3.06), (0.45, 3.06), (0.45, 2.90), (-0.45, 2.90), (-0.45, 3.06), (-0.52, 3.06), (-0.52, 3.52)]      # pannello sotto
        i = [(0.42, 3.44), (0.42, 3.15), (0.35, 3.15), (0.35, 3.00), (-0.35, 3.00), (-0.35, 3.15), (-0.42, 3.15), (-0.42, 3.44)]
        prisma(PO, [(c + x, z) for x, z in t], -0.02, 0.030)
        anello(PO, [(c + x, z) for x, z in i], [(c + x, z) for x, z in t], [(0, 0.02), (0.15, 0.065), (0.85, 0.075), (1.0, 0.055), (1.0, 0.0), (0, 0.0)])
        for v in LAT:                                        # timpano curvo spezzato, coi capi arricciati
            u = [(c + v * x, z) for x, z in curva([(0.79, 6.20), (0.74, 6.37), (0.62, 6.53), (0.46, 6.64), (0.30, 6.68)], 3)]
            scultura.nastro(PO, u if v < 0 else u[::-1], 0.090, 0.0, 0.19)
            prisma(PO, [(c + v * x, z) for x, z in ((0.74, 6.18), (0.70, 6.34), (0.60, 6.48), (0.46, 6.59), (0.30, 6.63), (0.30, 6.18))], -0.02, 0.075)
        box(PO, c - 0.17, c + 0.17, 6.18, 6.30, 0.0, 0.17)
        box(PO, c - 0.12, c + 0.12, 6.28, 6.70, 0.0, 0.14)
        box(PO, c - 0.18, c + 0.18, 6.68, 6.78, 0.0, 0.18)


def nicchie_alte(D):
    for s in LAT:
        c = s * NA
        conca(c, NRA, NZA0, NZA1, 9)
        g = lambda r: giro(c, NZA1, r, r, 16, 0.0, math.pi)
        prisma(SF, [(c + 0.62, NZA0), (c + 0.62, 15.70), (c - 0.62, 15.70), (c - 0.62, NZA0), (c - NRA, NZA0)] + g(NRA)[::-1] + [(c + NRA, NZA0)], -0.02, 0.045)
        for r in (0.445, 0.560):                             # due listelli attorno alle perle
            crosta(COF, [[(x, z, 0.075) for x, z in g(r)], [(x, z, 0.075) for x, z in g(r + 0.022)]], [[(x, z, 0.0) for x, z in g(r)], [(x, z, 0.0) for x, z in g(r + 0.022)]])
            for v in LAT:
                box(COF, *sorted((c + v * r, c + v * (r + 0.022))), NZA0, NZA1, 0.0, 0.075)
        for k in range(15):
            a = math.pi * (k + 0.5) / 15
            posa(SF, D["perla"], c + 0.514 * math.cos(a), NZA1 + 0.514 * math.sin(a), 0.045, 1.35)
        for v in LAT:
            for k in range(13):
                posa(SF, D["perla"], c + v * 0.514, NZA0 + 0.055 + 0.109 * k, 0.045, 1.35)
            posa(SN, D["rosa"], c + v * 0.52, 15.57, 0.045, 0.62)
        # architravino, fascia e tettoia
        q = [(c - 0.66, -0.02), (c - 0.66, 0.045), (c + 0.66, 0.045), (c + 0.66, -0.02)]
        cornice(q, [(0.0, 15.655), (0.030, 15.665), (0.045, 15.715), (0.010, 15.725), (0.010, 15.830), (0.030, 15.840)], -0.05, 0.03)
        cornice(q, [(0.0, 15.820), (0.030, 15.830), (0.060, 15.890), (0.150, 15.940), (0.180, 15.950), (0.180, 16.030), (0.215, 16.060), (0.230, 16.130), (0.0, 16.200)], -0.05, 0.04, CNF)
        box(SN, c - 0.11, c + 0.11, 15.50, 15.86, 0.0, 0.115)
        posa(SN, D["cimasa_n"], c, 16.13, 0.10, 1.0)
        # davanzale, mensola, testina
        cornice(q, [(0.0, 13.330), (0.030, 13.340), (0.050, 13.390), (0.130, 13.430), (0.150, 13.440), (0.150, 13.530), (0.110, 13.560), (0.0, 13.625)], -0.05, 0.04, CNF)
        posa(SN, D["mensola_n"], c, 13.36, 0.0, 0.94)
        posa(SN, D["testina"], c, 13.57, 0.12, 0.95)


# ---- finestrone ------------------------------------------------------------------------------------------------------------------------------
def tetto(x):
    """quanto sale la tettoia centinata: piana ai capi, a schiena d'asino al centro."""
    u = min(1.0, max(0.0, (1.38 - abs(x)) / 1.38))
    return 0.56 * math.sin(math.pi / 2 * u) ** 1.35


def finestrone(D):
    # transenna: lastra coi fori veri, smussati e svasati
    d = -0.22
    box(FO, -WF, WF, FZ0 - 0.02, FZ1, -0.50, -0.34)
    col, rig, w = 6, 8, 0.200
    fori = []
    for j in range(rig):
        for i in range(col):
            x, z, h = (i - (col - 1) / 2) * 0.298, FZ0 + 0.225 + 0.358 * j, 0.128
            if z + h > FZ1 - 0.03 - 0.10 * abs(x):
                h -= 0.045
            k = 0.052
            fori.append([(x + w / 2, z - h + k), (x + w / 2, z + h - k), (x + w / 2 - k, z + h), (x - w / 2 + k, z + h), (x - w / 2, z + h - k), (x - w / 2, z - h + k), (x - w / 2 + k, z - h), (x + w / 2 - k, z - h)])
    b = [(-WF - 0.02, FZ0 - 0.02), (WF + 0.02, FZ0 - 0.02), (WF + 0.02, FZI + 0.02)] + volta(WF, 0.03, 12) + [(-WF - 0.02, FZI + 0.02)]
    fori = [f for f in fori if max(q[1] for q in f) < FZ1 - 0.02 - 0.52 * (max(abs(q[0]) for q in f) / WF) ** 2 * 0.95]
    solido(TR, b, [(f, None) for f in fori], d - 0.10, d)
    for f in fori:                                           # il bordo in rilievo attorno a ogni foro
        cx, cz = sum(q[0] for q in f) / 8, sum(q[1] for q in f) / 8
        anello(TR, f, [(cx + (x - cx) * 1.30, cz + (z - cz) * 1.17) for x, z in f], [(0, d - 0.01), (0.25, d + 0.022), (0.75, d + 0.022), (1.0, d - 0.01)])
    # mostra: strombo, perle, listelli, pilastrini
    f = lambda o: [(WF + o, FZ0)] + volta(WF, o, 14) + [(-WF - o, FZ0)]
    for o, e, dd, mat in ((0.0, 0.05, 0.060, COF), (0.145, 0.045, 0.085, COF), (0.24, 0.05, 0.060, COF), (0.33, 0.06, 0.095, COF)):
        crosta(mat, [[(x, z, dd) for x, z in f(o)], [(x, z, dd) for x, z in f(o + e)]], [[(x, z, -0.02) for x, z in f(o)], [(x, z, -0.02) for x, z in f(o + e)]])
    crosta(SF, [[(x, z, 0.035) for x, z in f(0.0)], [(x, z, 0.035) for x, z in f(0.39)]], [[(x, z, -0.05) for x, z in f(0.0)], [(x, z, -0.05) for x, z in f(0.39)]])
    crosta(NI, [[(x, z, 0.03) for x, z in f(-0.005)], [(x, z, d - 0.02) for x, z in f(-0.005)]], [[(x, z, 0.03) for x, z in f(0.05)], [(x, z, d - 0.02) for x, z in f(0.05)]])
    linea = f(0.098)
    lun = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(linea, linea[1:])])]
    n = round(lun[-1] / 0.098)
    for k in range(n):
        t = lun[-1] * (k + 0.5) / n
        i = min(len(linea) - 2, int(np.searchsorted(lun, t)) - 1)
        u = (t - lun[i]) / (lun[i + 1] - lun[i])
        posa(SF, D["perla"], linea[i][0] + (linea[i + 1][0] - linea[i][0]) * u, linea[i][1] + (linea[i + 1][1] - linea[i][1]) * u, 0.035, 1.35)
    for s in LAT:
        box(SF, *tra(s, 1.26, 1.44), 11.86, 15.30, -0.02, 0.045)
        posa(SN, D["fianco_f"], 0.0, 11.90, 0.02, 1.0, s, kz=0.985)
    # davanzale e mensola
    cornice([(-1.04, -0.02), (-1.04, 0.05), (1.04, 0.05), (1.04, -0.02)], [(0.0, 11.870), (0.025, 11.880), (0.050, 11.930), (0.120, 11.955), (0.140, 11.965), (0.140, 12.040), (0.100, 12.070), (0.0, 12.110)], -0.30, 0.04, CNF)
    posa(SN, D["mensola_f"], 0.0, 11.86, 0.0, 0.96)
    # tettoia centinata
    xs = [-1.55] + [-1.38 + 2.76 * i / 20 for i in range(21)] + [1.55]
    pl = [(-1.55, -0.02)] + [(x, 0.06) for x in xs] + [(1.55, -0.02)]
    dz = [tetto(p[0]) for p in pl]
    onda(COF, pl, [(0.0, 15.130), (0.030, 15.140), (0.045, 15.190), (0.015, 15.200), (0.015, 15.290), (0.050, 15.300), (0.080, 15.350), (0.150, 15.390), (0.185, 15.400)], dz, -0.07)
    onda(CNF, pl, [(0.150, 15.390), (0.280, 15.405), (0.280, 15.500), (0.320, 15.520), (0.360, 15.590), (0.385, 15.595), (0.385, 15.655), (0.0, 15.760)], dz, -0.07)
    q = [(-1.55, 0.0), (-0.95, tetto(0.95)), (-0.5, tetto(0.5)), (0.0, tetto(0)), (0.5, tetto(0.5)), (0.95, tetto(0.95)), (1.55, 0.0)]
    for m, (z0, z1, d1) in ((CO, (15.13, 15.42, 0.12)), (CN, (15.42, 15.70, 0.42))):
        o = 0.0 if m == CO else 0.36
        r = [(x * (1.55 + o) / 1.55, z) for x, z in q]
        v = [kit.P(x, z + h, e) for e in (-0.02, d1) for h in (z0, z1) for x, z in r]
        n = len(r)
        fc = []
        for i in range(n - 1):
            fc += [[2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i], [n + i, 3 * n + i, 3 * n + i + 1, n + i + 1], [i, i + 1, 2 * n + i + 1, 2 * n + i]]
        fc += [[0, 2 * n, 3 * n, n], [n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1]]
        scultura._LONTANO.append((m, v, fc))
    posa(SN, D["cimasa_f"], 0.0, 16.24, 0.20, 1.0)
    for s in LAT:
        posa(SN, D["guglia"], s * 1.66, 15.68, 0.15, 0.98, s)


# ---- frontone --------------------------------------------------------------------------------------------------------------------------------
ALA = [(5.55, 19.10), (5.10, 19.45), (4.70, 19.80), (4.32, 20.17), (3.96, 20.62), (3.66, 21.15), (3.40, 21.66)]     # ala destra: dal cornicione in su


def _arco_f(x):
    return 21.95 + 0.80 * math.cos(math.pi / 2 * min(1.0, abs(x) / 2.62)) ** 0.9 if abs(x) < 2.25 else 22.15


def frontone(D):
    a = curva(ALA, 3)
    m = [(5.60, 18.95)] + a + [(3.40, 22.10), (2.25, 22.10)] + [(x, _arco_f(x) - 0.06) for x in (2.05, 1.6, 1.1, 0.55, 0.0)]
    prisma(TI, m + [(-x, z) for x, z in m[::-1]][1:], -0.50, 0.0)
    for s in LAT:                                            # bordo delle ali: cordone di pietra scura
        q = [(s * x, z) for x, z in a]
        scultura.nastro(CN, q if s < 0 else q[::-1], 0.11, -0.54, 0.070)
        for x, z, g, k in ((5.36, 19.30, 0.55, 0.62), (5.02, 19.55, 0.60, 0.72), (4.62, 19.92, 0.70, 0.78), (4.24, 20.32, 0.80, 0.80), (3.93, 20.74, 0.95, 0.80), (3.68, 21.18, 1.05, 0.76), (3.48, 21.60, 1.15, 0.66)):
            posa(CN, D["ricciolo"], s * x, z, -0.12, k, s, giro=-s * g * 0.6)
        # pilastrini e cornice piana
        box(TI, *tra(s, 2.06, 2.64), 19.1, 21.70, -0.02, 0.035)
        q = lato([(2.12, -0.02), (2.12, 0.02), (3.27, 0.02), (3.27, -0.50)], s)
        cornice(q, [(0.0, 21.640), (0.030, 21.650), (0.045, 21.710), (0.105, 21.780), (0.125, 21.790)], -0.10, 0.03)
        cornice(q, [(0.090, 21.780), (0.215, 21.800), (0.215, 21.900), (0.250, 21.920), (0.285, 22.000), (0.305, 22.010), (0.305, 22.090), (0.0, 22.170)], -0.10, 0.04, CNF)
        posa(SF, D["cartoccio"], s * 2.36, 20.56, 0.030, 0.80, s, kz=1.02)
        disco(BU, s * 2.80, 21.20, 0.060, -0.02, 0.006, 8)
        # vaso sul suo dado
        box(CN, *tra(s, 2.43, 3.07), 22.05, 22.42, -0.40, 0.22)
        box(CN, *tra(s, 2.38, 3.12), 22.40, 22.52, -0.45, 0.27)
        posa(SN, D["vaso_f"], s * 2.75, 22.50, -0.09, 0.98, s)
        for x, z, k in ((3.32, 22.14, 0.66), (1.66, 22.53, 0.78), (0.86, 22.72, 0.84)):
            posa(CN, D["ricciolo"], s * x, z, 0.02, k, s)
        # pinnacolo d'angolo
        box(CN, *tra(s, 5.70, 6.42), 19.05, 19.36, -0.55, 0.18)
        posa(SN, D["pinnacolo"], s * 6.06, 19.33, -0.18, 1.0, s)
    # arco ribassato
    xs = [-2.24 + 4.48 * i / 22 for i in range(23)]
    pl = [(x, 0.0) for x in xs]
    dz = [_arco_f(x) - 22.75 for x in xs]
    onda(COF, pl, [(0.0, 22.290), (0.030, 22.300), (0.045, 22.360), (0.100, 22.420), (0.120, 22.430)], dz, -0.10)
    onda(CNF, pl, [(0.090, 22.420), (0.200, 22.440), (0.200, 22.530), (0.240, 22.560), (0.275, 22.640), (0.290, 22.645), (0.290, 22.710), (0.0, 22.790)], dz, -0.50)
    r = [-2.24, -1.5, -0.75, 0.0, 0.75, 1.5, 2.24]
    for m_, z0, z1, d1 in ((CO, 22.29, 22.44, 0.08), (CN, 22.44, 22.74, 0.26)):
        n = len(r)
        v = [kit.P(x, _arco_f(x) - 22.75 + h, e) for e in (-0.50, d1) for h in (z0, z1) for x in r]
        fc = []
        for i in range(n - 1):
            fc += [[2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i], [n + i, 3 * n + i, 3 * n + i + 1, n + i + 1], [i, i + 1, 2 * n + i + 1, 2 * n + i]]
        scultura._LONTANO.append((m_, v, fc))
    posa(SF, D["pendone"], 0.0, 21.50, 0.020, 1.05, kz=0.98)
    posa(SN, D["fastigio"], 0.0, 22.70, -0.02, 0.95)
    # ovale mistilineo
    o = lambda k, h: [(x * k, 20.97 + z * h) for x, z in curva([(1.0, 0.0), (0.97, 0.17), (0.86, 0.29), (0.78, 0.36), (0.72, 0.52), (0.52, 0.68), (0.25, 0.78), (0.0, 0.81), (-0.25, 0.78), (-0.52, 0.68), (-0.72, 0.52), (-0.78, 0.36), (-0.86, 0.29), (-0.97, 0.17), (-1.0, 0.0),
                                                               (-0.97, -0.17), (-0.86, -0.29), (-0.78, -0.36), (-0.72, -0.52), (-0.52, -0.68), (-0.25, -0.78), (0.0, -0.81), (0.25, -0.78), (0.52, -0.68), (0.72, -0.52), (0.78, -0.36), (0.86, -0.29), (0.97, -0.17), (1.0, 0.0)], 1)[:-1]]
    anello(CN, o(0.85, 0.82), o(1.0, 1.0), [(0, 0.0), (0, 0.035), (0.25, 0.080), (0.60, 0.090), (0.85, 0.060), (1.0, 0.045), (1.0, 0.0)])


# ---- portale ---------------------------------------------------------------------------------------------------------------------------------
P0, P1, DP = 1.42, 1.84, 0.25                               # lesenine del portale


def portale(D):
    for s in LAT:
        box(PO, *tra(s, WD, P0 + 0.02), ZSG - 0.05, 5.32, -0.30, 0.10)       # stipite
        for a, b, e in ((WD, WD + 0.05, 0.125), (WD + 0.13, WD + 0.16, 0.115)):
            box(POF, *tra(s, a, b), ZSG, ZD + (0.05 if a == WD else 0.16), 0.08, e)
        posa(PR, D["targhetta"], s * 1.225, 3.60, 0.095, 0.98)
        box(PO, *tra(s, P0, P1), ZSG - 0.20, 5.02, -0.05, DP)                # lesenina
        for x in (P0 + 0.005, P1 - 0.045):
            box(POF, *tra(s, x, x + 0.04), 2.62, 4.96, DP - 0.02, DP + 0.022)
        for k in range(4):
            posa(PR, D["candelabra"], s * (P0 + P1) / 2, 2.66 + 0.567 * k, DP - 0.002, 1.0, s)
        posa(PR, D["capitellino"], s * (P0 + P1) / 2, 5.03, DP - 0.02, 1.0)
        box(PO, *tra(s, P0 - 0.02, P1 + 0.02), 5.00, 5.30, -0.05, DP - 0.02)
    box(PO, -P0, P0, ZD, 5.32, -0.30, 0.10)
    box(POF, -WD - 0.05, WD + 0.05, ZD, ZD + 0.05, 0.08, 0.125)
    box(POF, -WD - 0.16, WD + 0.16, ZD + 0.13, ZD + 0.16, 0.08, 0.115)
    for s in LAT:
        posa(PR, D["scudo"], s * 0.42, 5.02, 0.095, 0.98, s)
    posa(PR, D["scudetto"], 0.0, 4.95, 0.10, 1.0)
    # trabeazione: fascia, fregio, cornice coi risalti sulle lesenine
    q = due([(0.0, 0.14), (P0 - 0.03, 0.14), (P0 - 0.03, DP), (P1 + 0.02, DP), (P1 + 0.02, -0.02)])
    cornice(q, [(0.0, 5.270), (0.010, 5.280), (0.010, 5.350), (0.030, 5.360), (0.030, 5.440), (0.060, 5.470), (0.085, 5.520), (0.0, 5.545)], -0.10, 0.03, POF)
    corsa(PO, q, [(0.0, 5.53), (0.0, 6.02)], -0.10)
    posa(PR, D["rosa"], 0.0, 5.43, 0.19, 1.0)
    for k in range(4):                                      # grottesche: quattro moduli, specchiati a turno
        posa(PR, D["grottesca"], (k - 1.5) * 0.685, 5.560, 0.135, 0.755, 1 if k % 2 else -1, kz=0.99)
    for s in LAT:
        posa(PR, D["candelabra"], s * (P0 + P1) / 2, 5.565, DP - 0.005, 0.95, s, kz=0.78)
    cornice(q, [(0.0, 5.995), (0.020, 6.005), (0.035, 6.045), (0.075, 6.095), (0.090, 6.100), (0.150, 6.115), (0.150, 6.190), (0.175, 6.205), (0.195, 6.270), (0.200, 6.310), (0.0, 6.345)], -0.15, 0.04, POF)
    # lapide con la cornice, le volute e il rilievo sotto
    box(PO, -0.76, 0.76, 6.30, 6.62, -0.02, 0.13)
    posa(PR, D["girali_l"], 0.0, 6.360, 0.125, 1.0)
    box(MR, -0.63, 0.63, 6.66, 7.58, -0.02, 0.050)
    anello(PO, rett(-0.615, 0.615, 6.685, 7.555), rett(-0.77, 0.77, 6.60, 7.76), [(0, 0.03), (0, 0.075), (0.25, 0.110), (0.70, 0.120), (0.85, 0.150), (1.0, 0.150), (1.0, -0.02)])
    corsa(POF, [(-0.77, -0.02), (-0.77, 0.10), (0.77, 0.10), (0.77, -0.02)], [(0.0, 7.690), (0.035, 7.710), (0.070, 7.760), (0.070, 7.800), (0.0, 7.830)], -0.05)
    for s in LAT:
        posa(PR, D["lapide_f"], 0.0, 6.335, 0.02, 1.0, s)
        posa(PR, D["guglia_p"], s * 1.56, 6.315, 0.10, 1.0, s)
    posa(PR, D["lapide_c"], 0.0, 7.80, 0.06, 1.0)
    box(PO, -0.20, 0.20, 7.98, 8.11, -0.02, 0.20)
    posa(PO, D["santo"], 0.0, 8.10, 0.10, 1.0)


def porta():
    box(PV, -WD - 0.02, WD + 0.02, ZSG, ZD + 0.02, DD - 0.10, DD)
    for x in (-0.78, -0.52, -0.26, 0.26, 0.52, 0.78):        # le tavole
        box(PV, x - 0.115, x + 0.115, ZSG + 0.06, 4.66, DD - 0.01, DD + 0.012)
    for s in LAT:
        box(PV, *tra(s, 0.012, 0.145), ZSG + 0.06, 4.66, DD - 0.01, DD + 0.012)
        box(PV, *tra(s, 0.900, WD), ZSG + 0.06, 4.66, DD - 0.01, DD + 0.012)
    box(BU, -0.66, 0.66, 3.352, 3.368, DD, DD + 0.0135)      # il battente piccolo tagliato nel grande
    for s in LAT:
        box(BU, s * 0.655 - 0.007, s * 0.655 + 0.007, ZSG + 0.05, 3.36, DD, DD + 0.0135)
    box(BU, -0.007, 0.007, ZSG + 0.05, 4.66, DD, DD + 0.0135)
    box(FE, 0.05, 0.11, 1.98, 2.20, DD, DD + 0.024)
    tube(FE, (0.08, 2.05, DD + 0.05), (0.08, 2.16, DD + 0.05), 0.012, 0.012, 6)


GRAD = ((2.30, 1.95, 0.0), (1.98, 1.60, 0.198), (1.40, 1.25, 0.396), (1.40, 0.90, 0.594), (1.40, 0.55, 0.792))       # mezza larghezza, sporgenza, piede


def gradini(D):
    for i, (w, e, z) in enumerate(GRAD):
        corsa(GR, [(-w, -0.02), (-w, e), (w, e), (w, -0.02)], [(-0.025, FONDO if i == 0 else z - 0.02), (-0.025, z + 0.150), (0.0, z + 0.160), (0.0, z + 0.192), (-0.012, z + 0.198)], -0.40)
        box(GR, -w + 0.05, w - 0.05, FONDO if i == 0 else z - 0.02, z + 0.196, -0.02, e - 0.05)
    box(GR, -WD, WD, ZSG - 0.05, ZSG, -0.30, 0.02)
    for s in LAT:                                            # piedistalli dei leoni, incassati nella scalinata
        x0, x1 = tra(s, 1.40, 2.02)
        box(PO, x0, x1, FONDO, 1.44, -0.02, 0.92)
        q = lato([(1.40, 0.0), (1.40, 0.92), (2.02, 0.92), (2.02, -0.02)], s)
        cornice(q, [(0.0, 0.840), (0.035, 0.850), (0.045, 0.920), (0.020, 0.960), (0.0, 0.975)], -0.05, 0.03, POF)
        cornice(q, [(0.0, 1.380), (0.030, 1.400), (0.060, 1.445), (0.065, 1.520), (0.0, 1.550)], -0.30, 0.03, POF)
        box(PO, x0 + 0.02, x1 - 0.02, 1.40, 1.545, -0.02, 0.90)
        posa(LE, D["leone"], s * 1.71, 1.54, 0.47, 0.88, -s)


# ---- navata (nessuna foto: muri lisci) -------------------------------------------------------------------------------------------------------
GN = 16.15                                                  # cima dei muri della navata


def navata():
    lastra(IN, [(x, d) for x, d in NAVE], FONDO, 15.70)
    lastra(TE, [(x * 0.97, d if d < -1 else DM + 0.02) for x, d in NAVE], 15.60, 15.74)
    muro = NAVE[:0:-1] + NAVE[:1]                            # da destra a sinistra visto da fuori: il muro guarda all'esterno
    corsa(IN, muro, [(0.0, 15.5), (0.0, 16.05), (-0.28, 16.05), (-0.28, 15.5)], -0.10)
    corsa(CO, muro, [(0.0, 15.62), (0.05, 15.64), (0.10, 15.74), (0.17, 15.78), (0.17, 15.86), (0.0, 15.93)], -0.10)
    corsa(CN, muro, [(0.0, 16.02), (0.05, 16.03), (0.05, GN - 0.02), (-0.15, GN), (-0.33, GN - 0.02), (-0.33, 16.02)], -0.10)
    for d0, d1, x1 in ((-1.9, -9.6, 5.0), (-13.5, -22.0, 4.55)):       # le due volte piu' alte che si vedono sulla foto aerea
        lastra(TE, [(-4.6, d1), (x1 - 0.25, d1), (x1, d0), (-4.6, d0)], 15.6, 16.85)
        corsa(CN, [(x1, d0), (x1 - 0.25, d1), (-4.6, d1), (-4.6, d0), (x1, d0)], [(0.0, 16.80), (0.05, 16.82), (0.05, 16.90), (-0.10, 16.93), (-0.22, 16.92), (-0.22, 16.80)], -0.05)
    box(TE, -4.6, 4.7, 15.6, 16.20, -13.5, -9.6)
    box(TE, -4.6, 4.2, 15.6, 16.20, -28.5, -22.0)
    box(IN, 1.6, 3.7, 15.6, 17.6, -32.6, -29.2)              # il corpetto in fondo a destra
    box(CN, 1.5, 3.8, 17.6, 17.72, -32.7, -29.1)
    with ldn.lato((-6.75, DR), (-6.75, DM)) as m:            # fianco su Via Convento: lesene e fasce (passo stimato)
        for k in range(7):
            x = m - 0.42 - k * (2 * m - 0.84) / 6
            box(PB, x - 0.42, x + 0.42, FONDO, 8.66, -0.05, 0.10)
            box(PA, x - 0.42, x + 0.42, 9.10, 15.66, -0.05, 0.10)
            box(FR, x - 0.50, x + 0.50, 8.28, 8.66, -0.05, 0.16)
        corsa(ZO, [(-m, 0.0), (m, 0.0)], [(0.0, FONDO), (0.06, FONDO), (0.06, 1.50), (0.0, 1.58)], -0.05)
        corsa(CO, [(-m, 0.0), (m, 0.0)], [(0.10, 8.64), (0.12, 8.66), (0.12, 8.86), (0.16, 8.88), (0.16, 9.02), (0.30, 9.10), (0.30, 9.20), (0.0, 9.34)], -0.05)


# ---- muro bianco dell'ex convento ------------------------------------------------------------------------------------------------------------
MU = (5.84, 0.0), (6.43, 4.72)                             # filo del muro: dalla facciata allo spigolo del palazzo (nel vero 5,7 m: vedi LEGGIMI)


def convento():
    """copre lo spigolo destro della chiesa: in basso sporge di 12 cm in piu', col marcapiano che fa da balcone."""
    for ala, z in ((ALI[0], 10.6), (ALI[1], 9.2)):          # corpo sulla piazza e ala di destra: dietro resta aperto il cortile dell'ex convento, come nella foto aerea
        n = len(ala)
        c = [sum(q[k] for q in ala) / n for k in (0, 1)]
        lastra(IB, ala, FONDO, z - 0.30)
        lastra(TE, [(x + (x - c[0]) * 0.008, d + (d - c[1]) * 0.012) for x, d in ala], z - 0.40, z)
    with ldn.lato(*MU) as m:                                # u = d - m (il muro e' quasi perpendicolare alla facciata)
        u = lambda d: d - m
        a = [(u(3.33), 0.02), (u(3.33), 4.94)] + giro(u(2.20), 4.94, 1.13, 1.13, 14, 0.0, math.pi)[1:-1] + [(u(1.07), 4.94), (u(1.07), 0.02)]
        solido(IB, [(-m, 0.0), (m, 0.0), (m, 7.0), (-m, 7.0)], [(a, 0.05)], -0.50, 0.12)
        box(IB, -m, m, FONDO, 0.02, -0.50, 0.12)
        w = rett(u(1.60), u(2.46), 7.55, 9.80)
        solido(IB, [(-m, 6.95), (m, 6.95), (m, 13.25), (-m, 13.25)], [(w, -0.30)], -0.50, 0.0)
        box(IB, -m, m, 9.5, 13.25, -2.4, -0.48)
        # finestra col balconcino
        anello(IG, w, rett(u(1.42), u(2.64), 7.45, 10.02), [(0, -0.16), (0, 0.035), (0.8, 0.045), (1.0, 0.030), (1.0, -0.02)])
        c, o = u(2.03), 0.43
        box(LG, c - o, c + o, 7.50, 9.80, -0.24, -0.18)
        for s in LAT:                                        # ante di legno coi vetri scuri
            box(BU, *sorted((c + s * 0.06, c + s * (o - 0.07))), 7.75, 9.70, -0.19, -0.172)
            for z in (8.35, 9.05):
                box(LG, *sorted((c + s * 0.03, c + s * (o - 0.03))), z - 0.025, z + 0.025, -0.19, -0.16)
        x0, x1, zb, e = u(1.16), u(3.16), 7.30, 0.40
        for z in (zb + 0.05, zb + 0.92):
            tube(FE, (x0, z, e), (x1, z, e), 0.013, 0.013, 5)
            for x in (x0, x1):
                tube(FE, (x, z, 0.0), (x, z, e), 0.013, 0.013, 5)
        for i in range(17):
            x = x0 + (x1 - x0) * i / 16
            tube(FE, (x, zb, e), (x, zb + 0.92, e), 0.008, 0.008, 4)
        for x in (x0, x1):
            for k in range(1, 3):
                tube(FE, (x, zb, e * k / 3), (x, zb + 0.92, e * k / 3), 0.008, 0.008, 4)
        # marcapiano (fa da piano al balcone) e cornicione
        q = [(-m, 0.12), (m, 0.12)]
        corsa(IG, q, [(0.0, 6.84), (0.03, 6.85), (0.05, 6.95), (0.14, 7.03), (0.18, 7.04)], -0.20)
        corsa(CN, q, [(0.14, 7.03), (0.30, 7.05), (0.33, 7.14), (0.33, 7.24), (-0.12, 7.32)], -0.20)
        q = [(-m, 0.0), (m, 0.0), (m, -2.4)]
        corsa(IG, q, [(0.0, 12.98), (0.04, 12.99), (0.04, 13.18), (0.08, 13.21), (0.12, 13.36), (0.20, 13.42)], -0.05)
        corsa(CN, q, [(0.14, 13.40), (0.34, 13.44), (0.34, 13.58), (0.38, 13.62), (0.44, 13.78), (0.46, 13.90), (0.46, 14.04), (0.0, 14.22)], -0.30)
        lastra(TE, [(-m + 0.05, -0.2), (m - 0.05, -0.2), (m - 0.05, -2.35), (-m + 0.05, -2.35)], 13.2, 14.10)
        # pilastro di carparo allo spigolo del palazzo, con la pietra scolpita in cima
        box(PL, u(4.12), m + 0.02, FONDO, 6.86, 0.05, 0.185)
        box(SF, u(4.06), m + 0.02, 7.26, 7.42, -0.05, 0.16)
        box(SF, u(4.12), m + 0.02, 7.40, 7.92, -0.05, 0.12)
        posa(SF, D_PIETRA["rosa"], u(4.42), 7.66, 0.115, 1.15)


D_PIETRA = {}
ALI = ([(6.45, -0.55), (7.10, 3.95), (9.0, 3.30), (19.55, -0.68), (18.75, -3.65), (6.30, -3.35)], [(13.85, -3.50), (18.75, -3.65), (16.72, -11.05), (13.75, -10.50)])


# ---- collisioni -------------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        lastra(IN, NAVE, FONDO, GN)
        box(MB, -W, W, FONDO, 9.7, DM, 0.06), box(CN, -W - 0.7, W + 0.7, 9.95, 10.6, -0.9, 0.72), box(MA, -WU, WU, 10.6, 18.4, DM, 0.08), box(CN, -WU - 0.6, WU + 0.6, 18.5, UC, DM, 0.6)
        prisma(TI, [(5.6, 19.0), (4.35, 20.17), (3.42, 22.1), (2.25, 22.1), (0.0, 22.75), (-2.25, 22.1), (-3.42, 22.1), (-4.35, 20.17), (-5.6, 19.0)], -0.5, 0.1)
        box(PO, -2.0, 2.0, 5.3, 6.3, 0.0, 0.40), box(PO, -0.95, 0.95, 6.3, 8.1, 0.0, 0.15), box(CN, -1.9, 1.9, 15.4, 16.1, 0.0, 0.42)
        for w, e, z in GRAD:
            box(GR, -w, w, FONDO if z < 0.1 else z - 0.05, z + 0.198, -0.1, e)
        for s in LAT:
            for (a, b, e), z0, z1 in ((Q[1], 1.6, 9.7), (R_[1], 10.6, 18.4)):
                box(PB, *tra(s, a, b), z0, z1, 0.0, E2)
            box(ZO, *tra(s, 1.95, W + 0.06), FONDO, 1.62, -0.1, 0.12)
            box(PO, *tra(s, WD, P1), 0.9, 5.3, -0.1, 0.24), box(PO, *tra(s, 1.40, 2.05), FONDO, 1.55, -0.1, 0.95), box(LE, *tra(s, 1.50, 1.92), 1.5, 2.5, 0.08, 0.85)
            box(PO, s * NB - 0.85, s * NB + 0.85, 3.5, 3.7, 0.0, 0.17), box(PO, s * NB - 0.85, s * NB + 0.85, 5.95, 6.2, 0.0, 0.22)
            box(CN, s * NA - 0.85, s * NA + 0.85, 15.9, 16.2, 0.0, 0.27), box(CN, s * NA - 0.8, s * NA + 0.8, 13.0, 13.6, 0.0, 0.2)
            box(SN, s * 2.75 - 0.3, s * 2.75 + 0.3, 22.1, 23.6, -0.4, 0.2), box(SN, s * 6.06 - 0.2, s * 6.06 + 0.2, 19.0, 21.2, -0.4, 0.05)
        lastra(IB, [(6.4, -0.5), MU[0], MU[1], (6.62, 4.25)] + ALI[0][2:], FONDO, 10.6), lastra(IB, ALI[1], FONDO, 9.2)
        with ldn.lato(*MU) as m:
            box(IB, -m, m, 10.5, 14.1, -2.4, 0.05), box(IB, -m, m, FONDO, 7.0, -0.1, 0.12), box(CN, -m, m, 6.95, 7.30, 0.0, 0.45), box(PL, m - 0.6, m, FONDO, 6.9, 0.0, 0.185)
            box(FE, 1.16 - m, 3.16 - m, 7.25, 8.22, 0.36, 0.42)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------------
def carparo(nome, seme, corsi, vario, macchie, buchi=0.0, fuga=0.84, n=256, lunghi=(24, 48)):
    """conci di carparo: tinte vicine, giunti sottili, macchie sfumate [(colore, quota)] e buchi del mare a gruppi."""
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
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    f = lambda a, b: ldn.soffio(rng, n, a, b)
    for colore, quota in macchie:
        s = f(1.0, 1.0) + 0.8 * f(4, 4) + 0.7 * f(16, 12)
        s = (s - s.mean()) / s.std()
        q = np.clip((s - np.quantile(s, 1 - quota)) / 1.4 + 0.35, 0, 1)[..., None]
        t = t * (1 - q) + np.array(colore) * q
    t *= (tono * (1 + 0.03 * f(3, 3) + rng.uniform(-0.03, 0.03, (n, n))))[..., None]
    t[giunto] *= fuga
    if buchi:
        a = f(1.1, 0.8)
        b = f(12, 9)
        a, b = (a - a.mean()) / a.std(), (b - b.mean()) / b.std()
        k = np.clip((a + 0.55 * b - np.quantile(a + 0.55 * b, 1 - buchi)) * 3.0, 0, 1)[..., None]
        t = t * (1 - 0.52 * k)
    return salva(nome, np.clip(t, 0, 1), FILE)


FERMI = (MB, MA, PB, PA, ZO, TI, CO, CN, FR, PO, MR, NI, TR, BU, PV, FE, GR, IN, TE, IB, IG, PL, LG, FO, ZA)
VIA = (*GEMELLI, SB, SX, PI, DE)


def _occhi():
    p = [(x, d, 1.6) for x in (-10, -7.5, -4.4, -2, 0, 2, 4.4, 6) for d in (1.3, 3, 6, 11, 18)] + [(x, d, h) for x in (-7, -4.5, -1.7, 0, 1.7, 4.5) for d in (1.2, 3, 7) for h in (4.5, 7, 12, 14.5, 17, 21)]
    p += [(s * c + o, 0.9, h) for s in LAT for c, hh in ((NB, (3.2, 4.4, 5.4, 6.6)), (NA, (12.8, 14.2, 15.2, 16.8))) for h in hh for o in (-0.35, 0.0, 0.35)] + [(x, 0.7, h) for x in (-1.2, -0.6, 0, 0.6, 1.2) for h in (11.5, 12.5, 13.5, 14.5, 15.0, 16.9, 5.1, 5.8, 6.9, 7.6, 8.4)]
    p += [(x, d, h) for x in (-14, -8, 0, 5) for d in (-40, -30, -18, -6) for h in (2, 9, 19, 24)] + [(x, d, h) for x in (-9, 0, 8) for d in (-4, 5, 12) for h in (20, 27)] + [(5.2, d, h) for d in (1.1, 1.7, 3, 4) for h in (1.6, 4, 6.6, 8.8, 12.6)]
    p += [(x, d, h) for x in (13, 24) for d in (-42, -33, -24, -15, -6) for h in (8, 13, 20)] + [(x, -48, h) for x in (-8, 0, 7) for h in (3, 9, 18)] + [(x, d, h) for x in (9, 12) for d in (2, 6) for h in (13, 17)] + [(x, d, h) for x in (7.5, 10, 12.8) for d in (-4.5, -8.5) for h in (1.6, 6, 12)]
    p += [(4.4, d, h) for d in (1, 2, 3.5) for h in (1.6, 6, 9, 13)] + [(s * 1.7, 1.6, h) for s in LAT for h in (1.6, 2.2, 3.5)]
    return [(x, -5 - d, z + ZB) for x, d, z in p]


def nel_vivo(c):
    """nicchie e fondo della transenna: si vedono solo di sbieco, non si toccano."""
    x, d, z = abs(c[0]), -5 - c[1], c[2] - ZB
    return -0.56 < d < 0.02 and (abs(x - NB) < 0.52 and 3.6 < z < 5.95 or abs(x - NA) < 0.5 and 13.5 < z < 15.55 or x < 0.95 and 12.0 < z < 15.15)


def main():
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gzg.FILE = gbt.FILE = gim.FILE = gsd.FILE = ldn.FILE = FILE
    kit.start()
    kit.set_frame((-12.0, -5.0), (12.0, -5.0))
    sol = scultura.collisioni_inizio()
    sol(False)
    D = figure.catalogo({})
    D_PIETRA.update(D)
    prima = 0
    for f, a in ((muri, ()), (lesene, ()), (capitelli, (D,)), (trabeazioni, ()), (nicchie_basse, (D,)), (nicchie_alte, (D,)), (finestrone, (D,)), (frontone, (D,)), (portale, (D,)), (porta, ()), (gradini, (D,)), (navata, ()), (convento, ()), (masse, ())):
        f(*a)
        n = sum(len(q) - 2 for p in kit.parts.values() for q in p[1])
        if bozza:
            print("pezzo", f.__name__, n - prima)
        prima = n
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"], ob["lod1_via"] = 0.10, ",".join(FERMI), ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=_occhi(), suolo=-0.3, tieni=nel_vivo))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    img = scultura.pietre_texture(FILE, 1712, {FE: r(0.12, 0.01), BU: r(0.08, 0.0), MR: r(0.045, 0.006), LG: r(0.10, 0.0)})
    chiaro, bruno, grigio, nero = (0.780, 0.700, 0.560), (0.600, 0.470, 0.300), (0.560, 0.520, 0.445), (0.300, 0.265, 0.205)
    img[MB] = carparo(MB, 501, 12, 0.052, (((0.735, 0.655, 0.500), 0.30), ((0.672, 0.560, 0.385), 0.18), ((0.640, 0.590, 0.480), 0.08)), 0.012)
    img[MA] = carparo(MA, 502, 12, 0.045, (((0.742, 0.655, 0.535), 0.32), ((0.668, 0.555, 0.410), 0.18), ((0.640, 0.580, 0.480), 0.08)), 0.004)
    img[PB] = carparo(PB, 503, 12, 0.050, (((0.725, 0.665, 0.545), 0.32), ((0.655, 0.570, 0.430), 0.18), ((0.630, 0.590, 0.500), 0.12)), 0.018)
    img[PA] = carparo(PA, 504, 12, 0.045, (((0.735, 0.665, 0.560), 0.32), ((0.655, 0.560, 0.430), 0.16), ((0.630, 0.585, 0.500), 0.12)), 0.004)
    img[ZO] = carparo(ZO, 505, 8, 0.060, (((0.770, 0.735, 0.650), 0.35), ((0.600, 0.520, 0.395), 0.25), (grigio, 0.16)), 0.060)
    img[TI] = carparo(TI, 506, 12, 0.040, (((0.775, 0.705, 0.615), 0.35), ((0.665, 0.565, 0.440), 0.18), ((0.690, 0.640, 0.550), 0.08)), 0.003)
    img[IN] = carparo(IN, 507, 12, 0.055, (((0.600, 0.530, 0.420), 0.32), ((0.700, 0.625, 0.500), 0.24), (grigio, 0.20)), 0.012)
    img[ZA] = carparo(ZA, 510, 8, 0.060, (((0.660, 0.605, 0.500), 0.28), ((0.420, 0.375, 0.290), 0.30), (nero, 0.12)), 0.020)
    img[FO] = pietra(FO, 529, 0.060, (((0.430, 0.350, 0.240), 0.30), ((0.250, 0.200, 0.140), 0.32)), 0.0)
    img[PL] = carparo(PL, 508, 10, 0.065, (((0.690, 0.590, 0.400), 0.30), ((0.560, 0.460, 0.290), 0.25)), 0.010)
    img[GR] = carparo(GR, 509, 9, 0.060, (((0.610, 0.575, 0.505), 0.30), ((0.440, 0.405, 0.340), 0.28)), 0.004, 0.80, 128, (28, 60))
    img[CO] = pietra(CO, 511, 0.055, ((chiaro, 0.22), (bruno, 0.30), (nero, 0.18)), 0.010, lungo=2.0)
    img[CN] = pietra(CN, 512, 0.090, (((0.560, 0.500, 0.385), 0.42), ((0.235, 0.215, 0.160), 0.42), ((0.330, 0.320, 0.190), 0.20)), 0.040)
    img[FR] = pietra(FR, 513, 0.050, ((chiaro, 0.25), (bruno, 0.30), (nero, 0.08)), 0.010, lungo=2.0)
    img[DE] = pietra(DE, 514, 0.050, ((chiaro, 0.20), (bruno, 0.32)), 0.006)
    img[SF] = pietra(SF, 515, 0.050, ((chiaro, 0.25), (bruno, 0.28)), 0.010)
    img[SB] = pietra(SB, 516, 0.050, (((0.540, 0.440, 0.320), 0.30), ((0.330, 0.265, 0.190), 0.30)), 0.0)
    img[SN] = pietra(SN, 517, 0.065, (((0.640, 0.565, 0.450), 0.32), ((0.340, 0.300, 0.230), 0.42)), 0.025)
    img[SX] = pietra(SX, 518, 0.050, (((0.420, 0.360, 0.275), 0.30), ((0.220, 0.190, 0.145), 0.35)), 0.0)
    img[PO] = pietra(PO, 519, 0.045, (((0.800, 0.720, 0.580), 0.32), ((0.640, 0.525, 0.365), 0.24), (grigio, 0.12)), 0.012)
    img[PR] = pietra(PR, 520, 0.045, (((0.790, 0.705, 0.565), 0.30), ((0.630, 0.510, 0.350), 0.24)), 0.008)
    img[PI] = pietra(PI, 521, 0.050, (((0.620, 0.510, 0.370), 0.30), ((0.420, 0.330, 0.225), 0.32)), 0.0)
    img[NI] = pietra(NI, 522, 0.055, (((0.690, 0.590, 0.450), 0.32), ((0.460, 0.365, 0.260), 0.34)), 0.010)
    img[TR] = pietra(TR, 523, 0.040, (((0.760, 0.695, 0.560), 0.32), ((0.600, 0.520, 0.380), 0.25)), 0.006)
    img[LE] = pietra(LE, 524, 0.070, (((0.600, 0.560, 0.470), 0.35), ((0.290, 0.270, 0.220), 0.38)), 0.030)
    img[PV] = gzg_legno(PV, 525)
    img[TE] = pietra(TE, 526, 0.050, (((0.580, 0.560, 0.510), 0.32), ((0.380, 0.365, 0.320), 0.34)), 0.010)
    img[IB] = intonaco(IB, 527)
    img[IG] = pietra(IG, 528, 0.050, (((0.760, 0.680, 0.500), 0.30), ((0.500, 0.420, 0.280), 0.30)), 0.008)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def intonaco(nome, seme, n=256):
    """calce bianca vecchia: chiazze grigie larghe e colature verticali."""
    rng = np.random.default_rng(seme)
    f = lambda a, b: ldn.soffio(rng, n, a, b)               # noqa: E731
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    for s, soglia, colore, forza in ((f(14, 18) + 0.5 * f(4, 8), 0.55, (0.835, 0.820, 0.780), 0.8), (f(12, 22) + 0.35 * f(3.0, 30), 0.35, (0.655, 0.632, 0.585), 0.45), (0.40 * f(2.4, 26) + f(18, 24), 1.05, (0.520, 0.498, 0.455), 0.40)):
        s = (s - s.mean()) / s.std()
        q = np.clip((s - soglia) / 1.6, 0, 1)[..., None] * forza
        t = t * (1 - q) + np.array(colore) * q
    return salva(nome, np.clip(t * (1 + 0.012 * f(1.2, 1.2))[..., None], 0, 1), FILE)


def gzg_legno(nome, seme, n=128):
    """legno verniciato di verde, con la vena verticale e la vernice scolorita dal sole."""
    rng = np.random.default_rng(seme)
    t = 1 + 0.10 * ldn.soffio(rng, n, 0.8, 22) + 0.07 * ldn.soffio(rng, n, 10, 14) + rng.uniform(-0.03, 0.03, (n, n))
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


if __name__ == "__main__":
    main()
