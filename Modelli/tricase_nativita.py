"""
Chiesa Madre della Natività della Beata Vergine Maria a Tricase, con Porta Terra: facciata curva a due ordini su piazza Don Tonino Bello, fianco coi
contrafforti e campanile mai finito su piazza Pisanelli, e il passaggio ad arco fra le due piazze.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/tricase_nativita.blend --python Modelli/tricase_nativita.py [-- bozza]
    blender -b Modelli/tricase_nativita.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto con la macchina ricostruita, piante di OpenStreetMap, ortofoto di più anni e Carta Tecnica (Tools/sorgenti/tricase_nativita/misure.json).
Fonti e stime: LEGGIMI.md lì accanto. Palazzo Gallone non è qui: ha il suo modello (tricase_palazzo_gallone).
Unità: metri; x dall'asse della porta (a destra di chi guarda la facciata = sud), d verso chi guarda (0 = lesene della facciata), z dal sagrato davanti alla porta.
Verso est il terreno scende di quasi 5 m: il gioco lo lascia com'è (terrenoVero) e i muri vanno giù fino a FONDO.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
import soleto_assunta as soleto  # noqa: E402
from casarano_casaranello import tondo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, solido, specchia  # noqa: E402
from soleto_assunta import arco_vano, faccia, foglia, interpola, nord, patina, striscia, sud  # noqa: E402

ID = "tricase_nativita"
P_, FILE = "tna_", "tricase_na_"
PI, PA, PF, CO, LI, GI, SU, PO, ZO, MD, TR, LG, VT, GR, FE, MA, IT, BU, BZ, PV, VE, IN = (P_ + n for n in (
    "facciata", "alta", "portale", "cornici", "licheni", "licheni_gialli", "fianco", "porta_terra", "zoccolo", "macchie", "terrazze", "legno", "vetro", "grate", "ferro",
    "marmo", "fondo_chiaro", "buio", "bronzo", "gradini", "erba", "infissi"))
kit.COLORS.update({
    PI: (0.835, 0.725, 0.535), PA: (0.775, 0.705, 0.565), PF: (0.845, 0.765, 0.605), CO: (0.795, 0.705, 0.545), LI: (0.475, 0.44, 0.36), GI: (0.545, 0.49, 0.315), SU: (0.86, 0.745, 0.585), PO: (0.64, 0.565, 0.455), ZO: (0.735, 0.645, 0.505),
    MD: (0.665, 0.60, 0.475), TR: (0.665, 0.63, 0.55), LG: (0.115, 0.095, 0.085), VT: (0.20, 0.21, 0.215), GR: (0.30, 0.285, 0.26), FE: (0.13, 0.13, 0.135), MA: (0.845, 0.80, 0.70), IT: (0.855, 0.79, 0.65), BU: (0.055, 0.05, 0.045), BZ: (0.25, 0.32, 0.28),
    PV: (0.66, 0.62, 0.54), VE: (0.335, 0.40, 0.19), IN: (0.10, 0.12, 0.155)})
kit.TILE.update({PI: 4.0, PA: 4.0, PF: 3.0, CO: 2.0, LI: 1.2, GI: 1.2, SU: 4.0, PO: 3.4, ZO: 4.0, MD: 1.2, TR: 3.0, LG: 1.2, VT: 1.0, GR: 1.0, FE: 1.0, MA: 2.0, IT: 2.4, BU: 1.0, BZ: 1.0, PV: 2.4, VE: 1.0, IN: 1.0})
A, B = (-9.15, -8.0), (9.15, -8.0)                         # il punto del luogo sta 8 m dietro la facciata, sull'asse della porta

LAT = (1, -1)
FONDO = -6.0                                               # i muri scendono sotto le vie più basse (a est)
RIALZO = 0.50                                              # nel gioco la piazza è in piano alla quota di Palazzo Gallone: la chiesa sta mezzo metro sopra, coi tre gradini del sagrato
TETTO = 22.3
NX, UX = 9.15, 8.20                                        # muro basso e muro alto della navata
T0, T1 = -23.2, -38.9                                      # transetto
SX, TN = 20.0, -18.3                                       # testate sud e nord
CW, CE, CS = 17.0, 25.17, -30.45                           # campanile: da x a x, faccia sud
ABS = [(8.3, -49.8), (3.65, -53.7), (-3.65, -53.7), (-8.3, -49.8)]
S0, S1, SN = -50.1, -33.0, -20.5                           # sacrestia a terrazza sul lato nord


# ---- strumenti -----------------------------------------------------------------------------------------------------------------------------
def blocco(mat, pl, z0, z1):
    """poligono in pianta alzato da z0 a z1, comunque siano girati i punti."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pl, pl[1:] + pl[:1]))
    lastra(mat, pl if a < 0 else pl[::-1], z0, z1)


@contextmanager
def curvo(pl):
    """piano di lavoro steso lungo una linea di pianta curva: x = metri percorsi lungo la linea, d = distanza dal muro. Rende la lunghezza."""
    n, lung = [], [0.0]
    for (xa, da), (xb, db) in zip(pl, pl[1:]):
        q = math.hypot(xb - xa, db - da)
        n.append((-(db - da) / q, (xb - xa) / q))
        lung.append(lung[-1] + q)
    nv = [n[0]] + [(a[0] + b[0], a[1] + b[1]) for a, b in zip(n, n[1:])] + [n[-1]]
    nv = [(a / math.hypot(a, b), b / math.hypot(a, b)) for a, b in nv]
    prima = kit.P

    def P(u, z, d):
        i = next((k for k in range(len(n) - 1) if u <= lung[k + 1]), len(n) - 1)
        t = (u - lung[i]) / (lung[i + 1] - lung[i])
        s = min(1.0, max(0.0, t))
        nx, nd = nv[i][0] + (nv[i + 1][0] - nv[i][0]) * s, nv[i][1] + (nv[i + 1][1] - nv[i][1]) * s
        return prima(pl[i][0] + (pl[i + 1][0] - pl[i][0]) * t + nx * d, z, pl[i][1] + (pl[i + 1][1] - pl[i][1]) * t + nd * d)
    kit.P = P
    try:
        yield lung[-1]
    finally:
        kit.P = prima


def ovale(x, z, a, b, n=28):
    return [(x + a * math.cos(2 * math.pi * k / n), z + b * math.sin(2 * math.pi * k / n)) for k in range(n)]


def cuscino(mat, x, z, a, b, d, alto, n=28):
    """campo ovale appena bombato."""
    giri = [(1.0, 0.0), (0.7, 0.55), (0.35, 0.9)]
    v = [kit.P(x + a * r * math.cos(2 * math.pi * k / n), z + b * r * math.sin(2 * math.pi * k / n), d + alto * h) for r, h in giri for k in range(n)] + [kit.P(x, z, d + alto)]
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(giri) - 1) for k in range(n)]
    kit.add(mat, v, f + [[(len(giri) - 1) * n + k, (len(giri) - 1) * n + (k + 1) % n, len(giri) * n] for k in range(n)])


def ventaglio(mat, x, z, r, d0, d1, n=9, giu=False):
    """conchiglia a raggiera: spicchi tondi attorno alla cerniera in basso (o in alto, giu)."""
    q = -1 if giu else 1
    for k in range(n):
        t = math.pi * (k + 0.5) / n
        lung = r * (0.90 + 0.10 * math.sin(t))
        c, s, w = math.cos(t), math.sin(t) * q, r * 1.35 / n
        p = [(0.10 * r, -0.25 * w), (0.75 * lung, -w * 0.95), (0.93 * lung, -w * 0.80), (lung, 0.0), (0.93 * lung, w * 0.80), (0.75 * lung, w * 0.95), (0.10 * r, 0.25 * w)]
        prisma(mat, [(x + a * c - b * s, z + a * s + b * c) for a, b in p], d0, d1 - 0.35 * (d1 - d0) * (k % 2))
    prisma(mat, tondo(x, z, r * 0.2, 10), d0, d1 + 0.02)


def capitello(c, w, z0, z1, d, mat=CO):
    """capitello composito di lesena: collarino, due giri di foglie, festone, volute agli angoli, abaco."""
    h, m = z1 - z0, w / 2
    corsa(mat, [(c - m, d - 0.1), (c - m, d), (c + m, d), (c + m, d - 0.1)], [(0.0, z0 - 0.02), (0.05, z0 + 0.02), (0.05, z0 + 0.09), (0.0, z0 + 0.12)], -0.08)
    box(mat, c - m + 0.02, c + m - 0.02, z0, z1, d - 0.2, d + 0.05)
    if w > 0.6:
        scultura.santi()                                   # le sculture della libreria si preparano qui
        posa(mat, scultura.leggera("capitello_lesena", 1900), c, z0 + 0.06, d - 0.02, w / 1.66, kz=(h - 0.06) / 1.50)
        return
    n = max(3, round(w / 0.30))
    for k in range(n):
        x = c - m + w * (k + 0.5) / n
        foglia(mat, x, z0 + 0.36 * h, 0.26 * h, 0.0, d + 0.02, d + 0.13)
    for k in range(n - 1):
        x = c - m + w * (k + 1.0) / n
        foglia(mat, x, z0 + 0.58 * h, 0.22 * h, 0.0, d + 0.02, d + 0.10)
    nastro(mat, curva([(c - 0.55 * m, z0 + 0.84 * h), (c - 0.3 * m, z0 + 0.70 * h), (c, z0 + 0.66 * h), (c + 0.3 * m, z0 + 0.70 * h), (c + 0.55 * m, z0 + 0.84 * h)], 3), 0.09 * h, d + 0.03, d + 0.17)
    for s in LAT:
        chiocciola(mat, c + s * (m - 0.03), z0 + 0.74 * h, 0.17 * h, d - 0.05, d + 0.20, -s, 1.5, 0.34)
        prisma(mat, tondo(c + s * (m - 0.03), z0 + 0.74 * h, 0.05 * h, 8), d, d + 0.22)
    corsa(mat, [(c - m, d - 0.1), (c - m, d), (c + m, d), (c + m, d - 0.1)], [(0.03, z0 + 0.90 * h), (0.10, z0 + 0.92 * h), (0.10, z0 + 0.97 * h), (0.14, z1), (0.0, z1 + 0.01)], -0.1)
    posa(mat, scultura.bestiario()["fiore"], c, z0 + 0.93 * h, d + 0.10, 0.30 * h)


def ciuffo(x, z, d, k, seme):
    """erba cresciuta sul cornicione."""
    rnd = random.Random(seme)
    for _ in range(7):
        t, l = rnd.uniform(-1.2, 1.2), k * rnd.uniform(0.5, 1.0)
        a, e = rnd.uniform(-0.6, 0.6) * k, rnd.uniform(-0.3, 0.3) * k
        p, q = (x + a, z - 0.03, d + e), (x + a + l * math.sin(t), z + l * math.cos(t), d + e + rnd.uniform(-0.3, 0.5) * k)
        w = 0.17 * k
        v = [kit.P(p[0] - w, p[1], p[2]), kit.P(p[0] + w, p[1], p[2]), kit.P(q[0], q[1], q[2]), kit.P((p[0] + q[0]) / 2 - w * 1.2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + w), kit.P((p[0] + q[0]) / 2 + w * 1.2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 - w)]
        kit.add(VE, v, [[0, 1, 4, 2, 3], [3, 2, 4, 1, 0]])


def grata(contorno, c, z0, z1, passo, d, mat=GR, w=0.016):
    """rete a quadretti tagliata sul contorno mezzo (x >= 0, z)."""
    n = int(max(x for x, _ in contorno) / passo)
    for k in range(-n, n + 1):
        zs = [z0 + (z1 - z0) * i / 80 for i in range(81) if interpola(contorno, z0 + (z1 - z0) * i / 80) > abs(k * passo) + 0.01]
        if zs:
            box(mat, c + k * passo - w, c + k * passo + w, min(zs), max(zs), d, d + 0.03)
    for k in range(1, int((z1 - z0) / passo) + 1):
        h = interpola(contorno, z0 + k * passo)
        if h > 0.05:
            box(mat, c - h, c + h, z0 + k * passo - w, z0 + k * passo + w, d, d + 0.026)


# ---- facciata, ordine basso ------------------------------------------------------------------------------------------------------------------
MU = -0.40                                                 # muro centrale, arretrato rispetto alle lesene
CU = curva([(6.15, -0.12), (6.55, 0.02), (6.95, 0.29), (7.32, 0.68), (7.65, 1.15)], 3)      # ala concava, dal centro allo spigolo
SP = [(8.65, 1.60), (9.15, 0.65), (9.15, -0.60)]           # lesena d'angolo di sbieco e risvolto
MEZZA = [(4.45, MU), (4.45, 0.0)] + [(6.15, 0.0)] + CU[1:] + SP
PIANTA = [(-x, d) for x, d in MEZZA[::-1]] + MEZZA
COR = [(0.0, 12.42), (0.06, 12.47), (0.10, 12.58), (0.24, 12.66), (0.31, 12.72), (0.78, 12.78), (0.82, 12.80), (0.82, 13.00), (0.90, 13.06), (1.00, 13.18), (1.04, 13.28), (0.0, 13.44)]


def ala(s):
    return CU if s > 0 else [(-x, d) for x, d in CU[::-1]]


def spigolo(s):
    """la lesena d'angolo, da sinistra a destra di chi guarda."""
    p, q = CU[-1], SP[0]
    return (p, q) if s > 0 else ((-q[0], q[1]), (-p[0], p[1]))


def ordine_basso():
    solido(PI, rett(-4.6, 4.6, FONDO, 13.2), [(rett(-1.41, 1.41, 0.0, 5.40), None)], -1.3, MU)
    for s in LAT:
        X = lambda a, b: sorted((s * a, s * b))
        blocco(PI, [(s * x, d) for x, d in CU + SP + [(9.15, -1.3), (6.15, -1.3)]], FONDO, 13.2)
        box(PI, *X(4.45, 6.16), FONDO, 13.2, -1.3, -0.12)
        box(PI, *X(4.75, 5.97), FONDO, 9.75, -0.5, 0.0)
        box(PI, *X(4.45, 6.16), 10.9, 13.2, -0.5, 0.0)
        box(PI, *X(4.45, 4.75), FONDO, 9.9, -0.5, -0.12)
        capitello(s * 4.62, 0.30, 9.98, 10.90, -0.12)
        capitello(s * 6.09, 0.22, 9.98, 10.90, -0.12)
        capitello(s * 5.36, 1.24, 9.76, 10.92, 0.0)
        with faccia(*spigolo(s)) as w:
            box(PI, -w + 0.02, w - 0.02, FONDO, 9.75, -0.2, 0.10)
            capitello(0.0, 2 * w - 0.02, 9.76, 10.92, 0.08)
        with curvo(ala(s)) as L:
            ornato_ala(lambda v: v if s > 0 else L - v, s, L)
    # specchio del muro centrale: cornicetta che si alza ad arco sopra la nicchia
    for z, h in ((9.40, 0.0), (9.72, 0.05)):
        linea = [(-4.44, z), (-1.75 - h, z), (-1.45, z + 0.06)] + curva([(-1.2, z + 0.18), (-0.70, z + 0.50), (0.0, z + 0.62), (0.70, z + 0.50), (1.2, z + 0.18)], 3) + [(1.45, z + 0.06), (1.75 + h, z), (4.44, z)]
        sagoma(CO, linea, [(0.0, MU + 0.03), (0.02, MU + 0.05), (0.05, MU + 0.05), (0.07, MU + 0.02)], 0.0, MU - 0.06)
    for s in LAT:                                          # buche delle travi
        for x in (3.62, 1.85):
            box(BU, s * x - 0.06, s * x + 0.06, 8.02 if x < 2 else 4.55, 8.20 if x < 2 else 4.75, MU - 0.02, MU + 0.006)
    # zoccolo, architrave, fregio, cornicione
    pz = [(0.24, FONDO), (0.24, 0.98), (0.18, 1.06), (0.13, 1.10), (0.13, 1.20), (0.04, 1.28), (0.0, 1.32)]
    for s in LAT:
        m = [(3.30, MU)] + MEZZA
        corsa(ZO, m if s > 0 else [(-x, d) for x, d in m[::-1]], pz, -0.12)
    corsa(PI, PIANTA, [(0.0, 10.90), (0.03, 10.93), (0.03, 11.14), (0.06, 11.16), (0.06, 11.38), (0.09, 11.40), (0.15, 11.50), (0.15, 11.57), (0.0, 11.60)], -0.3)
    corsa(PI, PIANTA, [(0.0, 11.55), (0.0, 12.50)], -0.3)
    corsa(CO, PIANTA, COR, -0.4)
    corsa(LI, PIANTA, [(1.025, 13.27), (1.03, 13.30), (0.5, 13.38), (0.0, 13.47)], -0.3)
    for k, (x, d, q) in enumerate(((-5.9, 0.9, 0.30), (-5.2, 0.8, 0.22), (-4.1, 0.6, 0.24), (-3.5, 0.45, 0.34), (-6.9, 1.2, 0.22), (6.6, 1.2, 0.26), (5.4, 0.9, 0.2))):
        ciuffo(x, 13.36, d, q, 30 + k)


def ornato_ala(X, s, L):
    """ala concava: conchiglia, pendone, medaglione ovale col suo cartiglio, mensola a riccioli."""
    c, zc = X(1.18), 5.02
    ventaglio(CO, c, 9.95, 0.42, -0.03, 0.16)
    for e in LAT:                                          # pendone
        chiocciola(CO, c + e * 0.42, 9.22, 0.13, -0.03, 0.11, -e, 1.3, 0.36)
        nastro(CO, curva([(c + e * a, z) for a, z in ((0.52, 9.20), (0.36, 9.02), (0.20, 8.98), (0.06, 9.12))], 3), [0.09] * 9 + [0.05], -0.03, 0.10)
        foglia(CO, c + e * 0.22, 8.84, 0.20, math.pi - e * 0.35, -0.03, 0.10)
    foglia(CO, c, 8.72, 0.26, math.pi, -0.03, 0.14)
    foglia(CO, c, 9.18, 0.22, 0.0, -0.03, 0.12)
    a, b = 0.70, 0.94
    anello(CO, ovale(c, zc, a, b), ovale(c, zc, a + 0.15, b + 0.14), [(0, -0.10), (0, 0.06), (0.25, 0.10), (0.6, 0.06), (0.8, 0.09), (1, 0.05), (1, -0.05)])
    cuscino(PF, c, zc, a + 0.02, b + 0.02, 0.0, 0.05)
    for e in LAT:
        # fascia che scende dal cartiglio e abbraccia l'ovale
        nastro(CO, curva([(c + e * p, z) for p, z in ((0.34, 6.62), (0.55, 6.72), (0.72, 6.55), (0.74, 6.25), (0.84, 6.02), (0.98, 5.86))], 3), [0.10] + [0.12] * 14 + [0.10], -0.03, 0.10)
        chiocciola(CO, c + e * 0.93, 5.80, 0.13, -0.03, 0.13, -e, 1.3, 0.36)
        chiocciola(CO, c + e * 0.40, 6.95, 0.14, -0.03, 0.14, e, 1.3, 0.36)
        nastro(CO, curva([(c + e * p, z) for p, z in ((0.88, 4.12), (0.80, 3.86), (0.58, 3.76), (0.42, 3.86), (0.26, 3.98))], 3), 0.10, -0.03, 0.11)
        chiocciola(CO, c + e * 0.84, 4.16, 0.12, -0.03, 0.12, e, 1.3, 0.36)
        chiocciola(CO, c + e * 0.34, 3.74, 0.13, -0.03, 0.12, -e, 1.3, 0.36)
    prisma(CO, specchia([(0, 7.12), (0.20, 7.16), (0.36, 7.05), (0.30, 6.80), (0.34, 6.55), (0.20, 6.38), (0, 6.32)], c), -0.03, 0.09)
    anello(CO, ovale(c, 6.76, 0.13, 0.17, 14), ovale(c, 6.76, 0.20, 0.25, 14), [(0, 0.08), (0, 0.14), (1, 0.14), (1, 0.08)])
    foglia(CO, c, 7.20, 0.16, 0.0, -0.02, 0.12)
    ventaglio(CO, c, 3.86, 0.26, -0.03, 0.15, 7, True)
    foglia(CO, c, 3.48, 0.13, math.pi, -0.02, 0.10)
    corsa(CO, [(0.05, 0.0), (L * 0.5, 0.0), (L - 0.05, 0.0)], [(0.0, 9.68), (0.03, 9.70), (0.03, 9.75), (0.0, 9.77)], -0.05)


# ---- portale --------------------------------------------------------------------------------------------------------------------------------
COL = (1.93, 2.79)                                         # assi delle colonne
DC, DP = 0.52, 0.88                                        # asse delle colonne, fronte dei piedistalli


def colonnina(x, d):
    """colonna scanalata col terzo inferiore liscio e l'anello di foglie, capitello composito."""
    r = 0.195
    box(PF, x - 0.27, x + 0.27, 2.10, 2.18, d - 0.27, d + 0.27)
    lathe(PF, x, d, 2.18, [(0.0, 0.265), (0.05, 0.275), (0.09, 0.255), (0.11, 0.225), (0.14, 0.235), (0.17, 0.215)], seg=16)
    lathe(PF, x, d, 2.34, [(0.0, 0.19), (0.30, 0.195), (0.58, 0.19)], seg=16)
    lathe(PF, x, d, 2.92, [(0.0, 0.19), (0.03, 0.25), (0.08, 0.27), (0.13, 0.22), (0.20, 0.215), (0.24, 0.27), (0.30, 0.285), (0.33, 0.24), (0.35, 0.20)], seg=16)
    for k in range(8):
        t = 2 * math.pi * k / 8
        ball(PF, x + 0.225 * math.cos(t), 3.10, d + 0.225 * math.sin(t), 0.055, 5)
    n, v = 40, []                                          # fusto: venti scanalature
    for z, q in ((3.26, 1.0), (4.2, 0.99), (5.22, 0.89)):
        v += [kit.P(x + (r - (0.020 if k % 2 else 0.0)) * q * math.cos(2 * math.pi * k / n), z, d + (r - (0.020 if k % 2 else 0.0)) * q * math.sin(2 * math.pi * k / n)) for k in range(n)]
    kit.add(PF, v, [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n] for j in range(2) for k in range(n)])
    lathe(PF, x, d, 5.20, [(0.0, 0.175), (0.03, 0.205), (0.07, 0.205), (0.09, 0.175), (0.30, 0.205), (0.36, 0.235)], seg=16)
    for k in range(8):
        t = 2 * math.pi * (k + 0.5) / 8
        a, b = math.cos(t), math.sin(t)
        w = 0.07
        q = [(0.18, 5.28, -w), (0.18, 5.28, w), (0.225, 5.42, w * 0.8), (0.265, 5.47, 0), (0.225, 5.42, -w * 0.8)]
        kit.add(PF, [kit.P(x + h * a - e * b, z, d + h * b + e * a) for h, z, e in q] + [kit.P(x + 0.15 * a, 5.36, d + 0.15 * b)], [[0, 1, 2, 3, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [4, 3, 5], [0, 4, 5]])
    for e in LAT:
        chiocciola(PF, x + e * 0.20, 5.50, 0.085, d - 0.23, d + 0.23, -e, 1.2, 0.40)
    prisma(PF, [(x - 0.27, 5.58), (x + 0.27, 5.58), (x + 0.29, 5.66), (x - 0.29, 5.66)], d - 0.28, d + 0.28)


def portale():
    # mostra della porta
    anello(PF, rett(-1.41, 1.41, -0.02, 5.40), rett(-1.70, 1.70, -0.03, 5.68), [(0, -0.9), (0, MU + 0.02), (0.12, MU + 0.07), (0.50, MU + 0.07), (0.58, MU + 0.12), (0.85, MU + 0.14), (1, MU + 0.10), (1, MU - 0.05)])
    porta()
    for s in LAT:
        X = lambda a, b: sorted((s * a, s * b))
        S = lambda pl: pl if s > 0 else [(-x, d) for x, d in pl[::-1]]
        # basamento comune, due piedistalli, fondo dietro le colonne
        box(ZO, *X(1.46, 3.32), FONDO, 0.62, MU - 0.1, DP + 0.12)
        corsa(ZO, S([(1.46, MU), (1.46, DP + 0.12), (3.32, DP + 0.12), (3.32, MU)]), [(0.06, FONDO), (0.06, 0.42), (0.04, 0.46), (0.04, 0.52), (0.0, 0.60), (0.0, 0.70)], -0.15)
        box(ZO, *X(1.50, 3.28), 0.55, 0.72, MU - 0.1, DP + 0.08)
        box(PF, *X(1.60, 3.20), 0.6, 5.68, MU - 0.1, MU + 0.10)
        for x in COL:
            m, w = s * x, 0.31
            box(PF, m - w, m + w, 0.72, 1.92, MU, DP)
            g = [(m - w, MU), (m - w, DP), (m + w, DP), (m + w, MU)]
            corsa(PF, g, [(0.05, 0.72), (0.05, 0.84), (0.02, 0.90), (0.0, 0.93)], -0.12)
            corsa(PF, g, [(0.0, 1.76), (0.02, 1.80), (0.03, 1.86), (0.09, 1.92), (0.09, 2.02), (0.12, 2.06), (0.12, 2.12), (0.0, 2.14)], -0.15)
            anello(PF, rett(m - w + 0.09, m + w - 0.09, 1.02, 1.68), rett(m - w + 0.04, m + w - 0.04, 0.97, 1.73), [(0, DP - 0.01), (0, DP + 0.03), (1, DP + 0.03), (1, DP - 0.01)])
            foglia(PF, m, 1.30, 0.20, math.pi, DP - 0.01, DP + 0.05)
            for e in LAT:
                chiocciola(PF, m + e * 0.10, 1.55, 0.07, DP - 0.01, DP + 0.06, e, 1.2, 0.4)
            colonnina(m, DC)
            box(PF, m - 0.20, m + 0.20, 2.10, 5.66, MU, MU + 0.18)
        # cartiglio pendente fra le colonne e il muro
        prisma(PF, [(s * x, z) for x, z in ((3.22, 4.62), (3.38, 4.66), (3.46, 4.90), (3.38, 5.12), (3.44, 5.40), (3.22, 5.52))], MU - 0.02, MU + 0.09)
        trabeazione_portale(s, X, S)
    # tratto centrale della trabeazione, col cartiglio della chiave
    box(PF, -1.56, 1.56, 5.62, 6.30, MU - 0.1, MU + 0.12)
    corsa(PF, [(-1.6, MU + 0.12), (1.6, MU + 0.12)], [(0.0, 6.18), (0.04, 6.22), (0.08, 6.28), (0.30, 6.34), (0.34, 6.38), (0.34, 6.46), (0.40, 6.54), (0.42, 6.62), (0.0, 6.70)], -0.2)
    corsa(LI, [(-1.6, MU + 0.12), (1.6, MU + 0.12)], [(0.405, 6.605), (0.41, 6.635), (0.0, 6.72)], -0.15)
    d = MU + 0.12
    for z, k in ((5.98, 1.0), (5.58, 0.62)):                # due cartigli distesi, uno sopra l'altro
        prisma(PF, specchia([(0, z + 0.15 * k), (0.16 * k, z + 0.17 * k), (0.34 * k, z + 0.12 * k), (0.46 * k, z), (0.34 * k, z - 0.12 * k), (0.16 * k, z - 0.17 * k), (0, z - 0.13 * k)]), d - 0.04, d + 0.08)
        for e in LAT:
            chiocciola(PF, e * 0.44 * k, z + 0.08 * k, 0.11 * k, d, d + 0.13, e, 1.3, 0.38)
            chiocciola(PF, e * 0.40 * k, z - 0.12 * k, 0.09 * k, d, d + 0.12, -e, 1.2, 0.38)
        nastro(PF, curva([(-0.22 * k, z), (-0.08 * k, z + 0.05 * k), (0.08 * k, z - 0.05 * k), (0.22 * k, z)], 3), 0.05 * k, d + 0.06, d + 0.12)
    edicola()


def trabeazione_portale(s, X, S):
    """pezzo di trabeazione che viene avanti sopra le due colonne, e sopra il cartoccio con lo scudo."""
    q = DC + 0.24
    g = S([(1.62, MU), (1.62, q), (3.10, q), (3.10, MU)])
    box(PF, *X(1.62, 3.10), 5.66, 6.34, MU - 0.1, q)
    corsa(PF, g, [(0.0, 5.66), (0.03, 5.69), (0.03, 5.80), (0.06, 5.84), (0.06, 5.89), (0.0, 5.92)], -0.15)
    corsa(PF, g, [(0.0, 6.12), (0.05, 6.17), (0.09, 6.24), (0.28, 6.30), (0.33, 6.34), (0.33, 6.45), (0.38, 6.52), (0.42, 6.61), (0.0, 6.70)], -0.3)
    corsa(GI, g, [(0.405, 6.60), (0.41, 6.635), (0.0, 6.725)], -0.25)
    for x in COL:
        box(PF, s * x - 0.17, s * x + 0.17, 5.92, 6.12, q - 0.05, q + 0.05)
    # cartoccio
    c, d0, d1 = s * 2.37, 0.10, 0.62
    prisma(PF, specchia([(0, 6.66), (0.62, 6.66), (0.62, 6.78), (0.50, 6.84), (0.46, 7.10), (0.52, 7.30), (0.40, 7.46), (0.30, 7.62), (0.20, 7.74), (0, 7.78)], c), d0, d1)
    for e in LAT:
        chiocciola(PF, c + e * 0.50, 6.98, 0.19, d0 - 0.02, d1 + 0.05, e, 1.4, 0.34)
        chiocciola(PF, c + e * 0.36, 7.58, 0.17, d0 - 0.02, d1 + 0.05, e, 1.4, 0.34)
        nastro(PF, curva([(c + e * a, z) for a, z in ((0.44, 7.16), (0.36, 7.30), (0.38, 7.44))], 3), 0.10, d0, d1 + 0.03)
    anello(PF, ovale(c, 7.22, 0.18, 0.24, 18), ovale(c, 7.22, 0.26, 0.33, 18), [(0, d1 - 0.01), (0, d1 + 0.05), (0.5, d1 + 0.08), (1, d1 + 0.04), (1, d1 - 0.02)])
    ventaglio(PF, c, 7.72, 0.24, d0 + 0.1, d1 + 0.02, 7)
    corsa(GI, S([(1.80, d0), (1.80, d1 + 0.10), (2.94, d1 + 0.10), (2.94, d0)]), [(0.0, 6.64), (0.0, 6.76), (-0.10, 6.80)], -0.4)
    # voluta larga a fianco della nicchia
    chiocciola(PF, s * 1.55, 7.08, 0.24, MU + 0.02, MU + 0.42, -s, 1.6, 0.34)
    nastro(PF, curva([(s * a, z) for a, z in ((1.76, 7.18), (1.66, 7.42), (1.36, 7.60), (1.14, 7.92), (1.02, 8.30))], 4), [0.16] * 9 + [0.13] * 8, MU + 0.02, MU + 0.34)


def edicola():
    """nicchia con la Madonna, fianchi a volute e timpano mosso con la conchiglia."""
    zi, r, d = 8.42, 0.52, MU + 0.30
    v = arco_vano(0.0, 7.12, zi, r, 14)
    sag = specchia([(0, 9.30), (0.90, 9.30), (0.90, 8.6), (0.96, 8.3), (0.92, 7.9), (0.98, 7.4), (0.98, 6.68), (0, 6.68)])
    solido(PF, sag, [(v, MU - 0.42)], MU - 0.1, d)
    anello(PF, v, arco_vano(0.0, 7.04, zi, r + 0.13, 14), [(0, d - 0.02), (0, d + 0.05), (0.6, d + 0.07), (1, d + 0.03), (1, d - 0.02)])
    ventaglio(PF, 0.0, 8.44, 0.44, MU - 0.42, MU - 0.24, 9)
    box(PF, -0.62, 0.62, 6.96, 7.10, d - 0.1, d + 0.16)
    corsa(PF, [(-0.62, d - 0.1), (-0.62, d + 0.10), (0.62, d + 0.10), (0.62, d - 0.1)], [(0.0, 6.92), (0.04, 6.96), (0.08, 7.02), (0.08, 7.10), (0.0, 7.13)], -0.1)
    lathe(MA, 0.0, MU + 0.02, 7.10, [(0.0, 0.26), (0.05, 0.27), (0.12, 0.23), (0.17, 0.25), (0.22, 0.25)], seg=14)
    posa(MA, scultura.santi()["orante"], 0.0, 7.30, MU + 0.02, 0.90)
    for s in LAT:
        nastro(PF, curva([(s * a, z) for a, z in ((0.80, 7.30), (0.86, 7.8), (0.78, 8.2), (0.80, 8.62), (0.96, 8.86))], 3), 0.13, d - 0.02, d + 0.10)
        chiocciola(PF, s * 1.02, 8.72, 0.17, MU + 0.05, d + 0.12, s, 1.4, 0.34)
        foglia(PF, s * 1.04, 8.36, 0.17, math.pi, MU + 0.1, d + 0.06)
    tim = [(-1.32, 9.22), (-0.98, 9.20)] + curva([(-0.80, 9.24), (-0.55, 9.52), (-0.28, 9.70), (0.0, 9.74), (0.28, 9.70), (0.55, 9.52), (0.80, 9.24)], 3) + [(0.98, 9.20), (1.32, 9.22)]
    prisma(PF, [(-1.12, 9.05), (1.12, 9.05)] + [(x, z + 0.02) for x, z in tim[::-1] if abs(x) < 1.2], MU, d + 0.02)
    sagoma(PF, tim, [(-0.10, d), (-0.06, d + 0.05), (0.0, d + 0.09), (0.05, d + 0.18), (0.13, d + 0.22), (0.15, d + 0.26), (0.18, d + 0.26), (0.21, d)], 0.0, MU - 0.05)
    ventaglio(PF, 0.0, 9.86, 0.30, MU + 0.1, d + 0.16, 9)
    for s in LAT:
        chiocciola(PF, s * 0.36, 9.94, 0.14, MU + 0.1, d + 0.16, s, 1.3, 0.36)
        chiocciola(PF, s * 1.30, 9.32, 0.10, MU + 0.1, d + 0.20, s, 1.2, 0.36)
    ventaglio(PF, 0.0, 9.32, 0.24, d - 0.02, d + 0.10, 7)


def porta():
    """bussola scura a cassettoni con lo stemma, e lo sportello."""
    d = -0.98
    box(LG, -1.45, 1.45, 0.0, 5.42, d - 0.12, d)
    for z in (4.02, 2.86):
        box(LG, -1.41, 1.41, z - 0.05, z + 0.05, d, d + 0.05)
    box(BU, -0.012, 0.012, 0.0, 5.40, d, d + 0.012)
    for s in LAT:
        for c in (0.40, 1.06):
            for z0, z1 in ((0.18, 0.95), (1.05, 1.90), (2.00, 2.75), (2.98, 3.90)):
                anello(LG, rett(s * c - 0.20, s * c + 0.20, z0 + 0.09, z1 - 0.09), rett(s * c - 0.28, s * c + 0.28, z0, z1), [(0, d - 0.01), (0, d + 0.02), (0.5, d + 0.06), (1, d + 0.03), (1, d - 0.01)])
        a, b = sorted((s * 0.62, s * 1.34))
        anello(LG, rett(a + 0.10, b - 0.10, 4.20, 5.20), rett(a, b, 4.10, 5.30), [(0, d - 0.01), (0, d + 0.02), (0.5, d + 0.06), (1, d + 0.03), (1, d - 0.01)])
        ball(BZ, s * 0.14, 1.32, d + 0.04, 0.035, 6)
        chiocciola(LG, s * 0.30, 4.90, 0.17, d, d + 0.07, s, 1.4, 0.34)
        chiocciola(LG, s * 0.22, 4.40, 0.13, d, d + 0.07, s, 1.4, 0.34)
    prisma(LG, specchia([(0, 5.05), (0.24, 5.02), (0.27, 4.70), (0.17, 4.42), (0, 4.30)]), d, d + 0.06)
    box(PV, -1.41, 1.41, -0.3, 0.02, -1.3, MU + 0.05)


# ---- facciata, ordine alto --------------------------------------------------------------------------------------------------------------------
MA2 = -0.62                                                # muro dell'ordine alto
FIN_D = [(0, 19.70), (0.37, 19.65), (0.69, 19.50), (0.94, 19.22), (1.08, 18.86), (1.15, 18.40), (1.26, 17.88), (1.45, 17.36), (1.68, 16.92), (1.84, 16.52), (1.88, 16.22), (1.78, 15.98), (1.54, 15.86), (0, 15.83)]
FIN_F = [(0, 20.02), (0.46, 19.96), (0.88, 19.76), (1.18, 19.40), (1.36, 18.95), (1.44, 18.48), (1.56, 18.05), (1.76, 17.60), (2.02, 17.14), (2.22, 16.66), (2.27, 16.20), (2.10, 15.76), (1.72, 15.50), (0, 15.47)]


def finestrone():
    c = MA2
    den, fuo = specchia(FIN_D), specchia(FIN_F)
    anello(PA, den, fuo, [(0, c - 0.30), (0, c + 0.01), (0.22, c + 0.03), (0.25, c + 0.12), (0.45, c + 0.17), (0.62, c + 0.10), (0.70, c + 0.10), (0.78, c + 0.20), (0.95, c + 0.18), (1, c + 0.10), (1, c - 0.05)])
    # il tondino esterno, giallo di licheni
    orlo = specchia([(x * 1.0, z) for x, z in FIN_F])
    n = len(orlo)
    for i in range(n):
        (xa, za), (xb, zb) = orlo[i], orlo[(i + 1) % n]
        if math.hypot(xb - xa, zb - za) > 0.02 and (za + zb) / 2 < 19.6:
            tube(GI, (xa * 0.965, za, c + 0.185), (xb * 0.965, zb, c + 0.185), 0.075, seg=5)
    solido(VT, den, [], c - 0.30, c - 0.20)
    grata(FIN_D, 0.0, 15.83, 19.68, 0.20, c - 0.20, GR, 0.012)
    for x in (-0.6, 0.6):
        box(GR, x - 0.03, x + 0.03, 15.85, 19.4, c - 0.19, c - 0.14)
    box(GR, -1.42, 1.42, 17.35, 17.42, c - 0.19, c - 0.14)
    D = (c - 0.03, c + 0.19)
    for s in LAT:
        chiocciola(PA, s * 2.62, 17.02, 0.23, *D, s, 1.5, 0.34)
        nastro(PA, curva([(s * a, z) for a, z in ((2.02, 17.20), (2.24, 17.40), (2.52, 17.36), (2.70, 17.22))], 3), [0.16] * 9 + [0.10], *D)
        nastro(PA, curva([(s * a, z) for a, z in ((2.20, 16.50), (2.44, 16.62), (2.56, 16.82))], 3), 0.12, *D)
        chiocciola(PA, s * 1.98, 17.92, 0.17, *D, s, 1.4, 0.34)
        nastro(PA, curva([(s * a, z) for a, z in ((1.50, 18.22), (1.66, 18.40), (1.90, 18.30), (2.04, 18.06))], 3), 0.11, *D)
        chiocciola(PA, s * 1.62, 19.30, 0.19, *D, s, 1.4, 0.34)
        nastro(PA, curva([(s * a, z) for a, z in ((1.24, 19.30), (1.10, 19.72), (0.86, 20.10), (0.62, 20.42), (0.44, 20.72))], 3), [0.13] * 12 + [0.09], *D)
        nastro(PA, curva([(s * a, z) for a, z in ((1.40, 19.10), (1.52, 19.42), (1.74, 19.44))], 3), 0.11, *D)
        chiocciola(PA, s * 0.50, 20.62, 0.20, *D, s, 1.4, 0.34)
        # peduccio di girali sotto il davanzale
        chiocciola(PA, s * 0.52, 15.18, 0.19, c - 0.03, c + 0.15, s, 1.5, 0.34)
        chiocciola(PA, s * 1.02, 15.24, 0.15, c - 0.03, c + 0.13, -s, 1.4, 0.34)
        nastro(PA, curva([(s * a, z) for a, z in ((0.10, 14.92), (0.34, 14.98), (0.66, 15.12), (0.90, 15.34), (1.24, 15.30), (1.50, 15.42))], 3), [0.10] * 15 + [0.05], c - 0.03, c + 0.11)
        # squame del bordo interno
        for t in range(5):
            z = 16.9 + 0.42 * t
            ball(PA, s * (interpola(FIN_D, z) + interpola(FIN_F, z)) / 2, z, c + 0.12, 0.075, 5)
    ventaglio(PA, 0.0, 15.28, 0.24, c - 0.03, c + 0.17, 7, True)
    ventaglio(PA, 0.0, 20.46, 0.34, *D, 9)
    foglia(PA, 0.0, 21.10, 0.26, 0.0, *D)
    prisma(PA, specchia([(0, 20.80), (0.14, 20.72), (0.20, 20.40), (0.42, 20.06), (0, 20.02)]), *D)
    box(GI, -2.20, 2.20, 15.42, 15.49, c - 0.02, c + 0.24)


def ordine_alto():
    c = MA2
    solido(PA, rett(-6.1, 6.1, 13.2, TETTO), [(specchia(FIN_D), None)], -1.7, c)
    finestrone()
    # zoccolo inclinato, giallo di licheni in cima
    corsa(PA, [(-6.6, c + 0.05), (6.6, c + 0.05)], [(0.32, 13.2), (0.32, 13.95), (0.10, 14.50), (0.0, 14.56)], -0.2)
    corsa(GI, [(-6.6, c + 0.05), (6.6, c + 0.05)], [(0.34, 13.80), (0.345, 13.97), (0.11, 14.53), (0.0, 14.60)], -0.02)
    # riquadro del muro e cornicetta dell'attico
    anello(PA, specchia([(0, 20.16), (4.18, 20.16), (4.18, 15.12), (0, 15.12)]), specchia([(0, 20.34), (4.36, 20.34), (4.36, 14.94), (0, 14.94)]), [(0, c - 0.02), (0, c + 0.05), (1, c + 0.05), (1, c - 0.02)])
    corsa(PA, [(-4.7, c), (4.7, c)], [(0.0, 21.34), (0.04, 21.38), (0.04, 21.46), (0.10, 21.52), (0.10, 21.60), (0.0, 21.64)], -0.1)
    for s in LAT:
        X = lambda a, b: sorted((s * a, s * b))
        S = lambda pl: pl if s > 0 else [(-x, d) for x, d in pl[::-1]]
        box(PA, *X(4.62, 6.12), 13.3, 22.36, -1.4, c + 0.14)
        box(PA, *X(4.95, 5.80), 13.3, 20.8, -1.4, c + 0.30)
        box(PA, *X(4.90, 5.85), 21.6, 22.62, -1.4, c + 0.36)
        capitello(s * 5.375, 0.86, 20.78, 21.66, c + 0.29, PA)
        capitello(s * 4.76, 0.26, 20.86, 21.62, c + 0.13, PA)
        capitello(s * 5.98, 0.26, 20.86, 21.62, c + 0.13, PA)
        corsa(PA, S([(4.72, c), (4.72, c + 0.38), (5.98, c + 0.38), (5.98, c)]), [(0.0, 14.50), (0.0, 14.72), (-0.05, 14.80), (-0.07, 14.90)], -0.2)
        corsa(PA, S([(4.90, c), (4.90, c + 0.36), (5.85, c + 0.36), (5.85, c)]), [(0.0, 22.40), (0.04, 22.44), (0.10, 22.54), (0.10, 22.62), (0.0, 22.66)], -0.2)
        # ala di profilo, con tre riccioli sul bordo e la gola in basso
        filo = [(6.05, 13.3), (7.95, 13.3), (7.95, 15.62)] + curva([(7.92, 15.72), (7.45, 15.82), (7.06, 16.12), (6.84, 16.55), (6.76, 17.0)], 4) + [(6.72, 21.0), (6.80, 21.3), (6.80, TETTO), (6.05, TETTO)]
        prisma(PA, [(s * x, z) for x, z in filo], -1.65, c - 0.12)
        for z in (19.30, 17.98, 16.98):
            chiocciola(PA, s * 6.86, z, 0.17, -1.55, c - 0.05, s, 1.3, 0.38)
            nastro(PA, curva([(s * a, y) for a, y in ((6.70, z - 0.34), (6.86, z - 0.24), (7.02, z - 0.08))], 3), 0.10, -1.50, c - 0.08)
        box(PA, *X(6.6, UX + 0.18), 13.2, 22.05, -2.6, -1.75)
        corsa(PA, S([(6.7, -1.75), (UX + 0.18, -1.75), (UX + 0.18, -2.6)]), [(0.0, 21.95), (0.05, 21.99), (0.05, 22.07), (0.0, 22.10)], -0.3)
        corsa(LI, S([(6.7, -1.75), (UX + 0.18, -1.75), (UX + 0.18, -2.6)]), [(0.04, 22.07), (0.04, 22.09), (0.0, 22.14)], -0.35)
        voluta_angolo(s)
        for k, (x, z0, w) in enumerate(((5.25, 16.2, 0.5), (6.4, 17.6, 0.35), (4.1, 18.4, 0.5), (3.0, 20.4, 0.7))):
            striscia(MD, s * x, z0, 20.7 if x > 4.4 else 21.3, w, random.Random(int(50 + k + 9 * s)), c + (0.306 if 4.95 < x < 5.8 else 0.006) if x < 6 else c - 0.114)
    corsa(LI, [(-4.7, c), (4.7, c)], [(0.02, TETTO - 0.12), (0.03, TETTO), (0.0, TETTO + 0.03)], -0.6)
    for k, (x, z, q) in enumerate(((-5.6, 22.62, 0.30), (-5.0, 22.62, 0.24), (-3.9, 22.3, 0.22), (-2.4, 22.3, 0.18), (-1.2, 22.3, 0.2), (0.7, 22.3, 0.16), (3.6, 22.3, 0.22), (5.1, 22.62, 0.26), (5.7, 22.62, 0.22), (4.9, 14.5, 0.22), (-4.6, 14.5, 0.2), (6.9, 14.5, 0.26))):
        ciuffo(x, z, c, q, 60 + k)


def voluta_angolo(s):
    """sull'angolo del cornicione: voluta grande e vaso baccellato con la fiamma."""
    c = (8.42, 1.05)
    t = (0.912, 0.410)
    p, q = (c[0] - t[0], c[1] - t[1]), (c[0] + t[0], c[1] + t[1])
    with faccia(*((p, q) if s > 0 else ((-q[0], q[1]), (-p[0], p[1])))):
        S = lambda pts: [(s * x, z) for x, z in pts]
        d0, d1 = -0.55, 0.38
        box(PA, -1.02, 1.02, 13.3, 13.98, -0.95, 0.62)
        box(PA, -0.92, 0.92, 13.9, 14.32, -0.72, 0.50)
        prisma(PA, S([(-0.80, 14.30), (0.62, 14.30), (0.92, 14.62), (1.10, 15.05), (1.16, 15.50), (1.10, 15.92), (0.92, 16.02), (0.74, 15.86), (0.62, 15.66), (-0.52, 15.80), (-0.78, 15.40), (-0.92, 14.95), (-0.90, 14.55)]), d0, d1)
        chiocciola(PA, s * -0.16, 15.00, 0.68, d1 - 0.05, d1 + 0.11, -s, 2.0, 0.20)
        prisma(PA, tondo(s * -0.16, 15.00, 0.13, 12), d1, d1 + 0.12)
        chiocciola(PA, s * 0.98, 15.92, 0.24, d0 - 0.03, d1 + 0.06, s, 1.5, 0.34)
        nastro(PA, S(curva([(0.40, 14.42), (0.74, 14.72), (0.94, 15.12), (1.00, 15.55)], 3)), 0.12, d1 - 0.04, d1 + 0.08)
        box(PA, *sorted((s * -0.58, s * 0.60)), 15.70, 16.00, -0.58, 0.42)
        lathe(PA, 0.0, -0.08, 15.98, [(0.0, 0.40), (0.08, 0.42), (0.13, 0.24), (0.24, 0.20), (0.34, 0.30), (0.52, 0.48), (0.72, 0.56), (0.88, 0.55), (0.95, 0.40), (1.02, 0.34), (1.06, 0.44), (1.13, 0.46), (1.18, 0.36), (1.24, 0.20), (1.34, 0.18), (1.42, 0.30), (1.56, 0.33), (1.66, 0.22), (1.74, 0.17), (1.80, 0.25), (1.92, 0.24), (2.05, 0.13), (2.30, 0.03)], seg=16)
        for k in range(14):                                # baccelli
            a = 2 * math.pi * k / 14
            tube(PA, (0.47 * math.cos(a), 16.48, -0.08 + 0.47 * math.sin(a)), (0.55 * math.cos(a), 16.80, -0.08 + 0.55 * math.sin(a)), 0.055, seg=5)
        corsa(GI, S([(-0.60, 0.42), (0.62, 0.42)])[::s], [(0.0, 15.96), (0.02, 16.0), (0.0, 16.02)], -0.4)
        ciuffo(s * 0.9, 16.0, 0.0, 0.26, 80 + s)


# ---- navata ------------------------------------------------------------------------------------------------------------------------------------
BAT = ((-8.40, -10.30), (-16.20, -17.95))                  # contrafforti, da d a d
FI_N = [(0, 19.35), (0.42, 19.27), (0.80, 19.00), (1.05, 18.60), (1.18, 18.10), (1.28, 17.50), (1.38, 16.80), (1.42, 15.75), (0, 15.75)]
NIC_P = ((-4.75, 2.15), (-13.20, 2.18), (-20.10, 1.72))    # nicchioni: centro e mezza larghezza


def finestra_navata(c, d, k=1.0):
    """finestra a campana in fondo al nicchione (d = il fondo), vetro a quadretti."""
    den = [(x * k, z) for x, z in FI_N]
    fuo = [((x + (0.16 if x > 0.3 else 0.0)) * k, z + (0.15 if z > 18.5 else (-0.10 if z < 16 else 0.0))) for x, z in FI_N]
    anello(SU, specchia(den, c), specchia(fuo, c), [(0, d - 0.05), (0, d + 0.09), (0.3, d + 0.13), (1, d + 0.12), (1, d - 0.03)])
    solido(VT, specchia(den, c), [], d - 0.05, d + 0.015)
    grata(den, c, 15.75, 19.33, 0.27, d + 0.012, IT, 0.015)


def nicchione(u, c, r, prof):
    """un nicchione cieco: archivolto, piano inclinato, finestra."""
    z = 20.6 - r
    n = 14
    for k in range(n):
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        prisma(SU, [(c + a * math.cos(t), z + a * math.sin(t)) for a, t in ((r, t0), (r + 0.26, t0), (r + 0.26, t1), (r, t1))], -0.05, 0.035)
    v = [kit.P(c + e * r, h, d) for e in LAT for d, h in ((-prof, 15.72), (0.0, 15.40), (0.0, 15.30), (-prof, 15.30))]
    kit.add(SU, v, [[0, 1, 2, 3], [7, 6, 5, 4], [1, 0, 4, 5]])
    finestra_navata(c, -prof, min(1.0, r / 1.9))


def navata():
    for s in LAT:
        f = sud if s > 0 else nord
        with f(s * UX, T0, -1.8) as u:
            a, b = sorted((u(T0 - 0.2), u(-1.8)))
            vani = [(arco_vano(u(c), 15.40, 20.6 - r, r, 14), -1.0) for c, r in NIC_P]
            solido(SU, rett(a, b, 12.8, TETTO), vani, -1.35, 0.0)
            for c, r in NIC_P:
                nicchione(u, u(c), r, 1.0)
            corsa(CO, [(a, 0.0), (b, 0.0)], [(0.0, TETTO - 0.10), (0.05, TETTO - 0.06), (0.05, TETTO + 0.04), (0.0, TETTO + 0.07)], -0.35)
        # muro basso, con archi murati e mensole di pietra lasciate a metà
        with f(s * NX, T0, -0.6) as u:
            a, b = sorted((u(T0 - 0.2), u(-0.6)))
            archi = [(arco_vano(u(c), 0.4, 5.6, r - 0.45, 12), -0.16) for c, r in NIC_P[1:]] if s > 0 else []
            solido(SU, rett(a, b, FONDO, 12.95), archi, -0.8, 0.0)
        g = [(s * NX, -0.6 if s < 0 else -7.0)]
        for q0, q1 in BAT:
            g += [(s * NX, q0), (s * 9.90, q0), (s * 9.90, q1), (s * NX, q1)]
        g += [(s * NX, T0)]
        g = g if s > 0 else g[::-1]
        corsa(CO, g, [(0.0, 12.40), (0.05, 12.45), (0.08, 12.60), (0.24, 12.72), (0.30, 12.80), (0.44, 12.86), (0.44, 13.02), (0.50, 13.08), (0.55, 13.20), (0.0, 13.36)], -0.5)
        corsa(LI, g, [(0.53, 13.19), (0.54, 13.22), (0.0, 13.385)], -0.4)
        blocco(TR, [(s * (NX + 0.05), -0.9), (s * (NX + 0.05), T0), (s * (UX - 0.1), T0), (s * (UX - 0.1), -0.9)], 13.0, 13.40)
        for q0, q1 in BAT:
            contrafforte(s, q0, q1)
        for d in (-8.05, -13.55, -20.05):                  # pluviali
            x = s * (NX + 0.10)
            z0 = -1.2
            tube(FE, (x, z0, d), (x, 12.38, d), 0.075, seg=7)
            lathe(FE, x, d, 12.20, [(0.0, 0.08), (0.10, 0.15), (0.24, 0.15)], seg=8)
        for d in (-8.10, -15.95):
            x = s * (UX + 0.10)
            tube(FE, (x, 13.4, d), (x, 21.2, d), 0.06, seg=6)
            box(FE, x - 0.12, x + 0.12, 21.1, 21.5, d - 0.12, d + 0.12)
    # la piccola statua sul cornicione del secondo contrafforte
    with sud(9.90, *BAT[1][::-1]) as u:
        box(SU, -0.28, 0.28, 13.2, 13.55, -0.05, 0.42)
        posa(CO, scultura.santi()["orante"], 0.0, 13.55, 0.18, 0.88)
    # volta e tetto
    blocco(TR, [(-UX + 0.1, T0), (-UX + 0.1, -1.2), (UX - 0.1, -1.2), (UX - 0.1, T0)], TETTO - 0.5, TETTO - 0.12)
    for d in (-9.3, -17.0):
        box(TR, -6.6, 6.6, TETTO - 0.2, TETTO - 0.02, d - 0.09, d + 0.09)
    box(TR, -0.09, 0.09, TETTO - 0.2, TETTO - 0.03, T0, -1.3)


def contrafforte(s, q0, q1):
    """sperone alto con la testa a scivolo, e sotto la cornice la mensola mai finita."""
    m = (q0 + q1) / 2
    filo = [(UX - 0.1, 13.2), (9.86, 13.2), (9.86, 20.05), (9.92, 20.10), (9.92, 20.28)] + curva([(9.86, 20.34), (9.30, 20.50), (8.92, 20.92), (8.72, 21.55), (8.62, 22.32)], 4) + [(8.62, TETTO + 0.12), (UX - 0.1, TETTO + 0.12)]
    prisma(SU, [(s * x, z) for x, z in filo], q1, q0)
    prisma(LI, [(s * x, z + 0.02) for x, z in ((9.93, 20.24), (9.93, 20.33), (9.32, 20.52), (9.32, 20.46), (9.86, 20.28))], q1 - 0.02, q0 + 0.02)
    prisma(SU, [(s * x, z) for x, z in ((NX - 0.1, 12.95), (9.90, 12.95), (9.90, 10.95), (9.80, 10.90), (9.80, 10.62), (9.98, 10.58), (9.98, 10.40), (9.74, 10.28), (9.70, 9.70), (9.64, 9.66), (9.64, 8.12), (NX - 0.1, 8.12))], q1 + 0.10, q0 - 0.10)
    f = sud if s > 0 else nord
    with f(s * 9.90, q1, q0) as u:
        for k in range(4):                                 # abbozzi del capitello
            box(SU, -0.62 + 0.32 * k, -0.40 + 0.32 * k, 11.15, 11.9, -0.05, 0.05)
        box(SU, -0.78, 0.78, 12.05, 12.25, -0.05, 0.06)


# ---- transetto ---------------------------------------------------------------------------------------------------------------------------------
def testa_ovest(s):
    """parete del transetto verso la facciata: nicchione con finestra; a sud anche la porticina di fianco al campanile."""
    x1 = CW + 0.1 if s > 0 else -TN
    a, b = sorted((s * 7.9, s * x1))
    c, r = s * 11.45, 1.74
    vani = [(arco_vano(c, 15.40, 20.4 - r, r, 14), T0 - 1.0)]
    if s > 0:
        vani += [(rett(15.30, 16.90, 0.30, 3.65), T0 - 0.55), (rett(11.22, 11.90, 13.25, 14.70), T0 - 0.5)]
    solido(SU, rett(a, b, FONDO, TETTO), vani, T0 - 1.35, T0)
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + T0 * nx, cy + T0 * ny, ux, uy, nx, ny]
    v = arco_vano(c, 15.40, 20.4 - r, r, 14)
    n = 14
    for k in range(n):
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        prisma(SU, [(c + q * math.cos(t), 20.4 - r + q * math.sin(t)) for q, t in ((r, t0), (r + 0.24, t0), (r + 0.24, t1), (r, t1))], -0.05, 0.035)
    finestra_navata(c, -1.0, 0.92)
    a, b = sorted((s * 8.0, s * x1))
    corsa(CO, [(a, 0.0), (b, 0.0)], [(0.0, TETTO - 0.10), (0.05, TETTO - 0.06), (0.05, TETTO + 0.04), (0.0, TETTO + 0.07)], -0.35)
    if s > 0:
        box(BU, 11.24, 11.88, 13.27, 14.68, -0.5, -0.36)
        for k in range(3):
            box(FE, 11.38 + 0.17 * k, 11.41 + 0.17 * k, 13.25, 14.7, -0.18, -0.15)
        porta_fianco(16.10)
    kit.frame[:] = prima


def porta_fianco(c):
    """porta laterale: mostra piatta, trabeazione e timpano spezzato con lo stemma della torre fra due volute."""
    v = rett(c - 0.80, c + 0.80, 0.28, 3.65)
    anello(CO, v, rett(c - 1.02, c + 1.02, 0.26, 3.88), [(0, -0.4), (0, 0.04), (0.2, 0.08), (0.6, 0.08), (0.7, 0.11), (1, 0.09), (1, -0.05)])
    box(LG, c - 0.82, c + 0.82, 0.28, 3.68, -0.40, -0.28)
    box(BU, c - 0.01, c + 0.01, 0.3, 3.64, -0.28, -0.27)
    for s in LAT:
        for z0, z1 in ((0.45, 1.35), (1.48, 2.38), (2.51, 3.41)):
            anello(LG, rett(c + s * 0.41 - 0.22, c + s * 0.41 + 0.22, z0 + 0.08, z1 - 0.08), rett(c + s * 0.41 - 0.29, c + s * 0.41 + 0.29, z0, z1), [(0, -0.29), (0, -0.27), (0.5, -0.23), (1, -0.25), (1, -0.29)])
    for z, k in ((0.28, 0), (0.10, 1), (-0.08, 2), (-0.26, 3)):
        box(PV, c - 1.15 - 0.28 * k, c + 0.90, FONDO, z, -0.1, 0.42 + 0.32 * k)
    box(CO, c - 1.0, c + 1.0, 3.86, 4.16, -0.05, 0.10)
    corsa(CO, [(c - 1.04, -0.05), (c - 1.04, 0.10), (c + 0.98, 0.10)], [(0.0, 4.08), (0.05, 4.13), (0.12, 4.18), (0.16, 4.20), (0.16, 4.28), (0.0, 4.33)], -0.1)
    for s in LAT:
        nastro(CO, curva([(c + s * a, z) for a, z in ((0.98, 4.36), (0.86, 4.62), (0.62, 4.72), (0.46, 4.90))], 3), [0.16] * 9 + [0.12], -0.03, 0.20)
        chiocciola(CO, c + s * 0.44, 5.02, 0.17, -0.03, 0.22, -s, 1.5, 0.34)
        chiocciola(CO, c + s * 0.86, 4.46, 0.13, -0.03, 0.18, s, 1.3, 0.34)
    prisma(CO, specchia([(0, 5.36), (0.16, 5.30), (0.24, 5.36), (0.30, 5.10), (0.27, 4.74), (0.14, 4.52), (0, 4.44)], c), -0.03, 0.13)
    for a, b, z0, z1 in ((-0.10, 0.10, 4.66, 4.98), (-0.13, -0.06, 4.98, 5.06), (-0.035, 0.035, 4.98, 5.06), (0.06, 0.13, 4.98, 5.06), (-0.13, 0.13, 4.62, 4.66)):
        box(CO, c + a, c + b, z0, z1, 0.12, 0.17)
    chiocciola(CO, c - 0.12, 5.42, 0.09, 0.0, 0.14, -1, 1.2, 0.4)
    chiocciola(CO, c + 0.12, 5.42, 0.09, 0.0, 0.14, 1, 1.2, 0.4)


def transetto():
    testa_ovest(1)
    testa_ovest(-1)
    # testata sud, dietro il campanile, e retro coi due contrafforti
    blocco(SU, [(SX, CS + 0.2), (SX, T1), (18.2, T1), (15.9, T1), (8.0, T1), (8.0, T1 + 1.0), (SX - 1.2, T1 + 1.0), (SX - 1.2, CS + 0.2)], FONDO, TETTO)
    for a, b in ((14.8, 16.0), (18.2, SX)):
        blocco(SU, [(a, T1 + 0.1), (b, T1 + 0.1), (b, T1 - 1.40), (a, T1 - 1.40)], FONDO, TETTO + 0.04)
    blocco(SU, [(TN, T0), (TN, T1), (-8.0, T1), (-8.0, T1 + 1.0), (TN + 1.0, T1 + 1.0), (TN + 1.0, T0)], FONDO, TETTO)
    for s, x, d0 in ((1, SX, CS), (-1, TN, T0)):
        g = [(s * abs(x), d0), (s * abs(x), T1), (s * 8.3, T1)]
        corsa(CO, g if s > 0 else g[::-1], [(0.0, TETTO - 0.10), (0.05, TETTO - 0.06), (0.05, TETTO + 0.04), (0.0, TETTO + 0.07)], -0.35)
    blocco(TR, [(TN + 0.3, T0 - 0.3), (CE - 5.4, T0 - 0.3), (CE - 5.4, T1 + 0.3), (TN + 0.3, T1 + 0.3)], TETTO - 0.5, TETTO - 0.12)
    # finestra alta nella testata nord (specchio di quelle a sud) e nel retro dei bracci
    with nord(TN, T1, T0) as u:
        c = u(-28.0)
        finestra_navata(c, 0.02, 0.9)
    # tamburo della crociera, smussato agli angoli
    q, t = 6.6, 1.1
    g = [(-q, -25.1), (-q + t, -24.0), (q - t, -24.0), (q, -25.1), (q, -36.9), (q - t, -38.0), (-q + t, -38.0), (-q, -36.9)]
    blocco(SU, g, TETTO - 0.3, 24.75)
    corsa(SU, g + g[:2], [(0.0, 24.55), (0.04, 24.60), (0.04, 24.78), (0.0, 24.95)], -0.4)
    corsa(LI, g + g[:2], [(0.035, 24.77), (0.035, 24.80), (0.0, 24.97)], -0.38)
    blocco(TR, [(x * 0.95, -31 + (d + 31) * 0.95) for x, d in g], 24.5, 24.80)
    for x in (-5.4, 5.4):                                  # i due denti rimasti in cima
        box(SU, x - 0.5, x + 0.5, 24.7, 25.12, -24.6, -24.02)


# ---- campanile -----------------------------------------------------------------------------------------------------------------------------------
def lesena_torre(a, b):
    """lesena dorica del campanile: base, fusto, capitello e i triglifi del fregio."""
    box(SU, a, b, FONDO, 9.95, -0.3, 0.14)
    g = [(a, -0.1), (a, 0.14), (b, 0.14), (b, -0.1)]
    corsa(CO, g, [(0.0, 9.42), (0.04, 9.46), (0.04, 9.54), (0.0, 9.58)], -0.1)
    corsa(CO, g, [(0.0, 9.78), (0.05, 9.84), (0.10, 9.92), (0.10, 10.04), (0.0, 10.06)], -0.1)
    n = max(1, round((b - a) / 0.62))
    for k in range(n):
        c = a + (b - a) * (k + 0.5) / n
        for e in (-0.16, 0.0, 0.16):
            prisma(CO, [(c + e - 0.055, 10.95), (c + e + 0.055, 10.95), (c + e + 0.055, 11.95), (c + e, 12.02), (c + e - 0.055, 11.95)], 0.1, 0.23)
        for k2 in range(5):
            box(CO, c - 0.20 + 0.09 * k2, c - 0.15 + 0.09 * k2, 10.70, 10.78, 0.1, 0.24)


def cornice_viva(c, z0, z1, l, prof, quadro):
    """nicchia o quadro del campanile: mostra mistilinea, conchiglia sopra, pendone sotto."""
    zi = z1 - l / 2
    v = arco_vano(c, z0, zi, l / 2, 12)
    f = arco_vano(c, z0 - 0.16, zi, l / 2 + 0.17, 12)
    anello(CO, v, f, [(0, -prof), (0, 0.05), (0.3, 0.10), (0.6, 0.06), (1, 0.09), (1, -0.05)])
    solido(quadro, v, [], -prof - 0.02, -prof + 0.02)
    w = l / 2 + 0.17
    for s in LAT:
        chiocciola(CO, c + s * (w + 0.13), z1 - 0.55, 0.15, -0.03, 0.12, s, 1.4, 0.34)
        nastro(CO, curva([(c + s * (w + a), z) for a, z in ((0.05, z1 - 0.72), (0.10, z1 - 1.3), (0.05, z0 + 0.8), (0.14, z0 + 0.3))], 3), 0.11, -0.03, 0.08)
        chiocciola(CO, c + s * (w + 0.12), z0 + 0.14, 0.15, -0.03, 0.12, s, 1.4, 0.34)
        nastro(CO, curva([(c + s * a, z) for a, z in ((w + 0.05, z0 - 0.10), (w - 0.10, z0 - 0.38), (w - 0.36, z0 - 0.46), (w - 0.44, z0 - 0.70), (0.10, z0 - 0.92))], 3), 0.11, -0.03, 0.09)
        nastro(CO, curva([(c + s * a, z) for a, z in ((w + 0.05, z1 + 0.02), (w - 0.08, z1 + 0.34), (w - 0.34, z1 + 0.44), (0.22, z1 + 0.66))], 3), 0.12, -0.03, 0.12)
        chiocciola(CO, c + s * 0.24, z1 + 0.62, 0.13, -0.03, 0.15, s, 1.3, 0.36)
    ventaglio(CO, c, z1 + 0.36, 0.30, -0.03, 0.15, 7)
    foglia(CO, c, z1 + 0.88, 0.17, 0.0, -0.02, 0.10)
    foglia(CO, c, z0 - 0.72, 0.26, math.pi, -0.03, 0.12)
    box(CO, c - w - 0.12, c + w + 0.12, z0 - 0.16, z0 - 0.04, -0.03, 0.17)


def medaglione(c):
    """il tondo pronto per l'orologio, mai messo: ghiera a gole, riccioli attorno, frontone spezzato e incorniciatura a U."""
    z = 17.1
    anello(CO, tondo(c, z, 0.74, 28), tondo(c, z, 1.06, 28), [(0, -0.05), (0, 0.06), (0.2, 0.14), (0.55, 0.16), (0.7, 0.10), (1, 0.15), (1, -0.03)])
    solido(IT, tondo(c, z, 0.76, 28), [], -0.05, 0.03)
    for k in range(12):
        t = 2 * math.pi * (k + 0.5) / 12
        foglia(CO, c + 1.20 * math.cos(t), z + 1.22 * math.sin(t), 0.19, t - math.pi / 2, -0.03, 0.12)
        chiocciola(CO, c + 1.20 * math.cos(t + 0.26), z + 1.22 * math.sin(t + 0.26), 0.11, -0.03, 0.12, 1 if k % 2 else -1, 1.2, 0.38)
    for s in LAT:
        nastro(CO, curva([(c + s * a, h) for a, h in ((1.42, 17.0), (1.46, 17.7), (1.34, 18.3), (1.46, 18.9), (1.30, 19.3))], 3), 0.15, -0.03, 0.12)
        nastro(CO, curva([(c + s * a, h) for a, h in ((1.42, 17.0), (1.34, 16.3), (1.02, 15.72), (0.62, 15.50), (0.44, 15.18))], 3), 0.13, -0.03, 0.12)
        chiocciola(CO, c + s * 0.50, 15.34, 0.16, -0.03, 0.14, -s, 1.4, 0.34)
        linea = curva([(1.46, 19.32), (1.06, 19.36), (0.74, 19.62), (0.52, 19.94)], 3)
        linea = [(c + x, h) for x, h in linea[::-1]] if s > 0 else [(c - x, h) for x, h in linea]
        sagoma(CO, linea, [(-0.14, 0.02), (-0.08, 0.08), (0.0, 0.12), (0.05, 0.24), (0.14, 0.28), (0.17, 0.05)], 0.0, -0.05)
        chiocciola(CO, c + s * 0.46, 19.86, 0.19, -0.03, 0.26, -s, 1.4, 0.34)
        a, b = sorted((c + s * 0.86, c + s * 1.10))
        box(CO, a, b, 20.0, 21.75 if s < 0 else 21.35, -0.05, 0.12)
    ventaglio(CO, c, 18.62, 0.46, -0.03, 0.17, 9)
    box(CO, c - 1.10, c + 1.10, 19.98, 20.16, -0.05, 0.10)
    foglia(CO, c, 20.72, 0.40, 0.0, -0.03, 0.12)
    foglia(CO, c, 15.10, 0.22, math.pi, -0.03, 0.12)


def campanile():
    """il campanile rimasto a metà: dado coi due medaglioni, muri a denti e sopra la cella provvisoria delle campane."""
    m = [(CW, T0), (CE, T0), (CE, CS), (SX - 1.0, CS), (SX - 1.0, T0 - 0.9), (CW, T0 - 0.9)]
    blocco(SU, [(CW, T0 + 0.02), (CE, T0 + 0.02), (CE, CS), (SX - 1.0, CS), (SX - 1.0, T0 - 1.0), (CW, T0 - 1.0)], FONDO, 21.7)
    blocco(TR, [(SX - 1.0, T0 - 0.4), (CE - 0.4, T0 - 0.4), (CE - 0.4, CS + 0.4), (SX - 1.0, CS + 0.4)], 21.3, 21.72)
    with faccia((CW, T0 + 0.02), (CE, T0 + 0.02)) as w:
        X = lambda x: x - (CW + CE) / 2
        lesena_torre(X(CW), X(18.70))
        lesena_torre(X(23.70), X(CE) + 0.14)
        cornice_viva(X(21.35), 4.75, 7.72, 1.36, 0.22, IT)
        madonna_dipinta(X(21.35))
        medaglione(X(21.35))
        denti(-w, w, 31)
        for k, x in enumerate((20.55, 20.95, 21.35)):       # la scaletta di conci accanto alla cella
            box(SU, X(x), X(21.9), 21.8, 22.45 + 0.42 * k, -0.62, -0.03)
        for a, b in ((X(CW), X(17.62)), (X(24.55), X(CE) + 0.06)):
            box(SU, a, b, 14.7, 21.8, -0.1, 0.06)
    with sud(CE, CS, T0 + 0.02) as u:
        lesena_torre(u(T0 + 0.02) - 0.14, u(-23.95))
        lesena_torre(u(-29.00), u(CS))
        cornice_viva(u(-26.85), 4.65, 7.62, 1.24, 0.60, SU)
        medaglione(u(-26.80))
        a, b = sorted((u(-25.9), u(-27.7)))
        anello(SU, rett(a + 0.1, b - 0.1, -1.0, 2.2), rett(a, b, -1.0, 2.35), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
        denti(u(T0), u(CS), 32)
        for a, b in ((u(T0 + 0.02) - 0.06, u(-23.80)), (u(-29.85), u(CS))):
            box(SU, *sorted((a, b)), 14.7, 21.8, -0.1, 0.06)
    # trabeazione e cornici, che girano sull'angolo
    g = [(CW - 0.02, T0 - 0.2), (CW - 0.02, T0 + 0.16), (18.74, T0 + 0.16), (18.74, T0 + 0.02), (23.66, T0 + 0.02), (23.66, T0 + 0.16), (CE + 0.14, T0 + 0.16), (CE + 0.14, -23.97), (CE, -23.97), (CE, -28.98), (CE + 0.14, -28.98), (CE + 0.14, CS - 0.02), (SX, CS - 0.02)]
    corsa(ZO, g, [(0.12, FONDO), (0.12, 0.70), (0.07, 0.80), (0.07, 0.88), (0.0, 0.96)], -0.3)
    corsa(SU, g, [(0.0, 10.02), (0.03, 10.06), (0.03, 10.40), (0.06, 10.44), (0.06, 10.72), (0.12, 10.80), (0.12, 10.88), (0.0, 10.90)], -0.3)
    corsa(SU, g, [(0.0, 10.88), (0.0, 12.12)], -0.3)
    corsa(CO, g, [(0.0, 12.02), (0.06, 12.10), (0.10, 12.22), (0.30, 12.32), (0.36, 12.38), (0.72, 12.44), (0.76, 12.46), (0.76, 12.64), (0.84, 12.70), (0.94, 12.84), (0.98, 12.96), (0.0, 13.16)], -0.4)
    corsa(LI, g, [(0.965, 12.95), (0.97, 12.98), (0.0, 13.19)], -0.35)
    corsa(CO, g, [(0.0, 14.42), (0.04, 14.46), (0.06, 14.54), (0.16, 14.60), (0.16, 14.70), (0.0, 14.76)], -0.3)
    corsa(LI, g, [(0.15, 14.695), (0.15, 14.715), (0.0, 14.78)], -0.28)
    for p, q in (((18.95, T0 + 0.02), (23.5, T0 + 0.02)), ((CE, -24.15), (CE, -28.8))):
        with faccia(p, q) as w:                            # fregio fra le lesene: triglifi e, nelle metope, un fiore o uno scudetto
            for k in range(5):
                x = -w + 2 * w * (k + 0.5) / 5
                for e in (-0.13, 0.0, 0.13):
                    prisma(CO, [(x + e - 0.045, 10.95), (x + e + 0.045, 10.95), (x + e + 0.045, 11.90), (x + e, 11.96), (x + e - 0.045, 11.90)], -0.02, 0.09)
                box(CO, x - 0.20, x + 0.20, 11.98, 12.06, -0.02, 0.10)
                if k < 4:
                    m = x + w / 5
                    if k % 2:
                        anello(CO, ovale(m, 11.45, 0.12, 0.17, 12), ovale(m, 11.45, 0.21, 0.29, 12), [(0, -0.01), (0, 0.06), (1, 0.08), (1, -0.02)])
                        foglia(CO, m, 11.84, 0.12, 0.0, -0.02, 0.06)
                    else:
                        posa(CO, scultura.bestiario()["fiore"], m, 11.45, 0.0, 0.62)
    cella()


def denti(a, b, seme):
    """muro interrotto: conci lasciati a denti in attesa del piano di sopra."""
    rnd = random.Random(seme)
    a, b = sorted((a, b))
    x = a
    while x < b - 0.05:
        l = min(b - x, rnd.uniform(0.45, 0.95))
        box(SU, x, x + l, 21.5, 21.88 + 0.28 * rnd.choice((0, 0, 0, 0, 1, 1)), -0.62, -0.002 - rnd.uniform(0, 0.02))
        x += l


def madonna_dipinta(c):
    """quadro nella finestrella: poche campiture, come si vede dalla piazza."""
    v = arco_vano(c, 4.80, 7.04, 0.66, 12)
    solido(IN, v, [], -0.21, -0.19)
    prisma(PV, specchia([(0, 6.72), (0.16, 6.64), (0.24, 6.30), (0.40, 5.2), (0.44, 4.95), (0, 4.95)], c), -0.2, -0.182)
    prisma(IT, tondo(c, 6.60, 0.13, 10), -0.2, -0.178)


def cella():
    """la cella campanaria provvisoria: tre muri sbrecciati, due archi, campana e banderuola."""
    x0, x1, d1, d0 = 21.8, 24.92, -23.30, -27.10
    blocco(SU, [(x0, d1), (x1, d1), (x1, d0), (x0, d0)], 20.8, 21.95)
    with faccia((x0, d1), (x1, d1)) as w:
        v = arco_vano(-0.30, 22.35, 24.20, 0.42, 10)
        solido(SU, [(-w, 21.8), (w, 21.8), (w, 24.9), (w - 0.35, 25.12), (0.55, 25.30), (0.10, 25.52), (-0.60, 25.40), (-w + 0.30, 25.22), (-w, 24.95)], [(v, None)], -0.62, 0.0)
        denti_verticali(-w, 22.0, 24.6, 5)
    with sud(x1, d0, d1) as u:
        w = (d1 - d0) / 2
        v = arco_vano(u(-25.42), 22.40, 24.28, 0.47, 10)
        solido(SU, [(-w, 21.8), (w, 21.8), (w, 23.1), (w - 0.35, 23.4), (w - 0.30, 24.1), (w - 0.62, 24.75), (0.55, 24.95), (0.0, 25.15), (-0.75, 25.45), (-w + 0.35, 25.18), (-w, 24.9)], [(v, None)], -0.62, 0.0)
        denti_verticali(w, 22.0, 23.0, 6, -1)
    box(SU, x0, x0 + 0.6, 21.8, 24.6, d0, d1 - 0.5)
    c = ((x0 + x1) / 2 + 0.55, -25.42)
    campana(*c, 23.0, 0.68)
    campana(c[0] - 1.1, c[1] + 0.9, 22.95, 0.55)
    box(FE, x0 + 0.3, x1 - 0.3, 24.22, 24.30, c[1] - 0.04, c[1] + 0.04)
    tube(FE, (x1 - 1.2, 25.2, -24.4), (x1 - 1.2, 26.55, -24.4), 0.03, seg=6)
    box(FE, x1 - 1.75, x1 - 0.85, 26.10, 26.40, -24.42, -24.38)
    for a in (-0.35, 0.35):
        tube(FE, (x1 - 1.2 + a, 25.85, -24.4), (x1 - 1.2 - a, 25.85, -24.4), 0.015, seg=4)


def campana(x, d, z, k):
    lathe(BZ, x, d, z, [(0.0, 0.52 * k), (0.06, 0.53 * k), (0.16, 0.44 * k), (0.50, 0.34 * k), (0.78, 0.31 * k), (0.90, 0.22 * k), (0.97, 0.05)], seg=16)
    lathe(FE, x, d, z - 0.18, [(0.0, 0.04), (0.08, 0.075), (0.16, 0.03)], seg=6)
    box(FE, x - 0.06, x + 0.06, z + 0.92 * k, 24.26, d - 0.05, d + 0.05)


def denti_verticali(x, z0, z1, seme, s=1):
    rnd = random.Random(seme)
    z = z0
    while z < z1:
        h = 0.28
        if rnd.random() < 0.6:
            a, b = sorted((x, x - s * rnd.uniform(0.18, 0.5)))
            box(SU, a, b, z, z + h, -0.55, -0.02)
        z += h


# ---- coro, sacrestia -----------------------------------------------------------------------------------------------------------------------------
def coro():
    pl = [(-8.3, T1 + 0.2), (8.3, T1 + 0.2)] + ABS
    blocco(SU, pl, FONDO, TETTO - 0.3)
    g = [(8.3, T1)] + ABS + [(-8.3, T1)]
    corsa(CO, g, [(0.0, TETTO - 0.10), (0.05, TETTO - 0.06), (0.05, TETTO + 0.04), (0.0, TETTO + 0.07)], -0.35)
    corsa(CO, g, [(0.0, 12.70), (0.05, 12.75), (0.10, 12.90), (0.30, 13.0), (0.30, 13.14), (0.0, 13.26)], -0.2)
    corsa(LI, g, [(0.29, 13.13), (0.29, 13.15), (0.0, 13.28)], -0.18)
    corsa(ZO, g, [(0.14, FONDO), (0.14, 0.2), (0.0, 0.36)], -0.15)
    blocco(TR, [(x * 0.96, d + 0.3) for x, d in ABS] + [(-8.0, T1), (8.0, T1)], TETTO - 0.5, TETTO - 0.12)
    for s in LAT:
        with (sud if s > 0 else nord)(s * 8.3, ABS[0][1], T1) as u:
            finestra_navata(u(-44.3), 0.02, 0.95)
    # sacrestia bassa a terrazza che gira attorno al transetto nord
    q = [(SN, S1), (SN, S0), (-8.1, S0), (-8.1, T1 + 0.3), (TN + 0.3, T1 + 0.3), (TN + 0.3, S1)]
    blocco(SU, q, FONDO, 9.6)
    g = [(-8.3, S0), (SN, S0), (SN, S1), (TN, S1)]
    corsa(CO, g, [(0.0, 9.45), (0.06, 9.50), (0.16, 9.60), (0.16, 9.72), (0.0, 9.80)], -0.4)
    corsa(SU, g, [(0.0, 9.70), (0.0, 10.55), (0.05, 10.58), (0.05, 10.68), (0.0, 10.72)], -0.35)
    blocco(TR, [(SN + 0.3, S1 - 0.3), (SN + 0.3, S0 + 0.3), (-8.1, S0 + 0.3), (-8.1, T1 + 0.3), (TN + 0.3, T1 + 0.3), (TN + 0.3, S1 - 0.3)], 9.5, 9.75)
    with nord(SN, S0, S1) as u:
        for d in (-37.0, -41.5, -46.0):
            finestra_casa(u(d), 5.6, 1.1, 1.9)
            finestra_casa(u(d), 0.4, 1.0, 1.3)
    with faccia((-8.3, S0), (SN, S0)):
        for x in (-3.0, 1.2):
            finestra_casa(x, 5.6, 1.1, 1.9)
        v = rett(3.4, 4.7, -3.6, -1.0)
        anello(CO, v, rett(3.2, 4.9, -3.6, -0.8), [(0, -0.02), (0, 0.06), (1, 0.06), (1, -0.02)])
        box(LG, 3.4, 4.7, -3.6, -1.0, -0.03, 0.015)


def finestra_casa(c, z, l, h):
    """finestra con mostra liscia, davanzale e persiane."""
    v = rett(c - l / 2, c + l / 2, z, z + h)
    anello(CO, v, rett(c - l / 2 - 0.14, c + l / 2 + 0.14, z - 0.10, z + h + 0.16), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
    box(CO, c - l / 2 - 0.2, c + l / 2 + 0.2, z - 0.14, z - 0.04, -0.03, 0.14)
    box(IN, c - l / 2, c + l / 2, z, z + h, -0.03, 0.012)
    for x in (c - l / 2 + 0.04, c, c + l / 2 - 0.04):
        box(GR, x - 0.035, x + 0.035, z, z + h, 0.0, 0.035)
    for k in (0.33, 0.67):
        box(GR, c - l / 2, c + l / 2, z + h * k - 0.02, z + h * k + 0.02, 0.0, 0.03)


# ---- Porta Terra --------------------------------------------------------------------------------------------------------------------------------------
PW, PE = ((9.15, -0.57), (17.19, 5.95)), ((21.18, 1.05), (9.60, -7.98))      # muro verso piazza Don Tonino Bello e verso piazza Pisanelli
AW, RA, IMP = -2.305, 1.92, 2.75                           # asse dell'arco sul muro ovest, mezza luce, imposta
PT = 13.1
VOLTA = 4.55


def arcone(c, r, z0, zi, h, n=16):
    """vano con arco ribassato: mezza ellisse alta h sopra l'imposta."""
    return [(c - r, z0), (c + r, z0)] + [(c + r * math.cos(t), zi + h * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]


def porta_terra():
    H = VOLTA - IMP
    pr = 5.45
    with faccia(*PW) as w:
        fin = [(-2.175, 1.30), (2.35, 1.25)]
        muro = arcone(AW, RA, FONDO, IMP, H)
        vf = [(rett(c - l / 2, c + l / 2, 5.82, 8.05), -0.32) for c, l in fin]
        solido(PO, rett(-w - 0.35, w + 0.3, FONDO, PT - 0.12), [(muro, None)] + vf, -0.95, 0.0)
        for c, l in fin:
            finestra_porta(c, l)
        corsa(PO, [(-w + 0.3, 0.0), (w + 0.3, 0.0)], [(0.0, PT - 0.22), (0.05, PT - 0.18), (0.05, PT - 0.04), (0.0, PT)], -0.95)
        n = 13                                             # ghiera di conci dell'arco
        for k in range(n):
            t0, t1 = math.pi * (k + 0.04) / n, math.pi * (k + 0.96) / n
            q = 0.42 if k % 2 else 0.36
            prisma(PO, [(AW + a * math.cos(t), IMP + b * math.sin(t)) for a, b, t in ((RA, H, t0), (RA + q, H + q, t0), (RA + q, H + q, t1), (RA, H, t1))], -0.1, 0.018)
        # targa, bacheca, cavi, nome della piazza
        box(MA, 0.02, 0.62, 2.20, 2.52, 0.0, 0.03)
        box(FE, -0.14, 0.52, 0.30, 1.55, 0.0, 0.05)
        box(MA, -0.07, 0.45, 0.40, 1.45, 0.045, 0.056)
        tube(FE, (-0.10, 1.9, 0.05), (-0.10, 5.0, 0.05), 0.03, seg=5)
        tube(FE, (-0.10, 4.96, 0.05), (4.9, 5.10, 0.05), 0.022, seg=5)
        # corpo pieno attorno al passaggio
        a, b = AW - RA, AW + RA
        for x0, x1 in ((-w - 0.3, a), (b, w)):
            box(PO, x0, x1, FONDO, VOLTA + 0.3, -pr, -0.5)
        box(PO, -w, w, VOLTA + 0.25, PT - 0.5, -pr + 0.2, -0.6)
        volta(a, b, H, pr)
        panche(a, b, pr)
    with faccia(*PE) as w:
        fronte_pisanelli(w, H)
    pl = [PW[0], PW[1], PE[0], PE[1]]
    blocco(TR, pl, PT - 0.6, PT - 0.25)


def finestra_porta(c, l):
    z0, z1 = 5.82, 8.05
    box(IN, c - l / 2, c + l / 2, z0, z1, -0.33, -0.27)
    for x in (c - l / 2 + 0.05, c, c + l / 2 - 0.05):
        box(FE, x - 0.04, x + 0.04, z0, z1, -0.28, -0.22)
    for k in (0.0, 0.33, 0.66, 1.0):
        z = z0 + 0.03 + (z1 - z0 - 0.06) * k
        box(FE, c - l / 2, c + l / 2, z - 0.025, z + 0.025, -0.28, -0.23)
    box(PO, c - l / 2 - 0.30, c + l / 2 + 0.30, z0 - 0.22, z0 - 0.02, -0.1, 0.16)
    box(LI, c - l / 2 - 0.30, c + l / 2 + 0.30, z0 - 0.03, z0 - 0.005, -0.1, 0.165)
    box(PO, c - l / 2 - 0.12, c + l / 2 + 0.12, z1 + 0.28, z1 + 0.36, -0.05, 0.05)


def volta(a, b, H, pr):
    """volta a botte ribassata del passaggio, con le lunette sul lato della chiesa e gli archi di testa."""
    n, c, r = 16, (a + b) / 2, (b - a) / 2
    arco = [(c + r * math.cos(math.pi * k / n), IMP + H * math.sin(math.pi * k / n)) for k in range(n + 1)]
    v = [kit.P(x, z, d) for d in (-pr, -0.5) for x, z in arco] + [kit.P(x, VOLTA + 0.3, d) for d in (-pr, -0.5) for x, _ in arco]
    m = n + 1
    kit.add(IT, v, [[k + 1, k, m + k, m + k + 1] for k in range(n)] + [[2 * m + k, 2 * m + k + 1, 3 * m + k + 1, 3 * m + k] for k in range(n)] + [[k, k + 1, 2 * m + k + 1, 2 * m + k] for k in range(n)] + [[m + k + 1, m + k, 3 * m + k, 3 * m + k + 1] for k in range(n)])
    for d in (-0.95, -pr + 0.05):                          # costole di testa
        for k in range(n):
            q = lambda i, e: (c + (r - e) * math.cos(math.pi * i / n), IMP + (H - e) * math.sin(math.pi * i / n))
            prisma(PO, [q(k, 0.0), q(k + 1, 0.0), q(k + 1, 0.12), q(k, 0.12)], d - 0.28, d + 0.28)
    for d in (-1.9, -3.4, -4.9):                           # lunette e peducci dal lato della chiesa
        t = arco_vano(0.0, 0.0, 0.0, 0.62, 8)[2:]
        vv = [kit.P(a + 0.012, IMP + 0.10 + z, d + x) for x, z in t] + [kit.P(a + 0.42, IMP + 0.78, d)]
        kit.add(IT, vv, [[i, i + 1, len(t)] for i in range(len(t) - 1)] + [[i + 1, i, len(t)] for i in range(len(t) - 1)])
    for d in (-1.15, -2.65, -4.15, -5.65):
        prisma(IT, [(a, IMP - 0.42), (a + 0.06, IMP - 0.36), (a + 0.16, IMP - 0.12), (a + 0.20, IMP - 0.04), (a + 0.20, IMP + 0.06), (a, IMP + 0.06)], d - 0.15, d + 0.15)
    corsa(IT, [(b, -0.9), (b, -pr + 0.4)][::-1], [(0.0, IMP - 0.10), (0.05, IMP - 0.06), (0.09, IMP), (0.09, IMP + 0.05), (0.0, IMP + 0.08)], -0.05)


def panche(a, b, pr):
    box(ZO, a, a + 0.42, FONDO, 0.02, -pr + 0.6, -1.2)
    box(ZO, a, a + 0.46, -0.08, 0.05, -pr + 0.58, -1.18)
    tube(FE, (b - 0.05, 2.30, -0.9), (b - 0.05, 2.30, -pr + 0.5), 0.03, seg=5)


def fronte_pisanelli(w, H):
    """faccia di Porta Terra verso piazza Pisanelli. Dalla foto se ne vede solo l'ultimo pezzo, contro la chiesa (lesena con l'ovale, cornice, edicola col
    frontone spezzato e il pinnacolo): qui è ripetuto uguale dall'altra parte dell'arco, che sta proprio in mezzo."""
    c = 0.0
    solido(SU, rett(-w, w, FONDO, PT), [(arcone(c, RA, FONDO, IMP, H), None)], -0.9, 0.0)
    anello(CO, arcone(c, RA, FONDO, IMP, H), arcone(c, RA + 0.36, FONDO, IMP, H + 0.36), [(0, -0.1), (0, 0.05), (0.3, 0.10), (0.7, 0.07), (1, 0.12), (1, -0.05)])
    for s in LAT:
        m = s * (w - 1.35)
        for x0, x1, d in ((m - 1.15, m + 1.15, 0.12), (m - 1.0, m - 0.72, 0.20), (m + 0.72, m + 1.0, 0.20)):
            box(SU, x0, x1, FONDO, 10.1, -0.1, d)
        corsa(ZO, [(m - 1.15, 0.0), (m - 1.15, 0.12), (m + 1.15, 0.12), (m + 1.15, 0.0)], [(0.12, FONDO), (0.12, 0.70), (0.05, 0.85), (0.0, 0.92)], -0.1)
        anello(CO, ovale(m, 6.6, 0.44, 1.45), ovale(m, 6.6, 0.58, 1.62), [(0, 0.10), (0, 0.20), (0.5, 0.25), (1, 0.20), (1, 0.08)])
        cuscino(IT, m, 6.6, 0.45, 1.46, 0.12, 0.06)
        for e in LAT:
            chiocciola(CO, m + e * 0.44, 8.55, 0.16, 0.10, 0.25, e, 1.4, 0.34)
            chiocciola(CO, m + e * 0.36, 4.72, 0.15, 0.10, 0.24, -e, 1.4, 0.34)
            nastro(CO, curva([(m + e * a, z) for a, z in ((0.10, 9.28), (0.30, 9.20), (0.50, 9.32), (0.60, 9.50))], 3), 0.10, 0.10, 0.24)
        ventaglio(CO, m, 8.55, 0.32, 0.10, 0.26, 7)
        foglia(CO, m, 4.45, 0.26, math.pi, 0.10, 0.22)
        foglia(CO, m, 9.44, 0.24, 0.0, 0.10, 0.22)
        # piano di sopra: nicchia fra due lesenine
        box(SU, m - 0.95, m + 0.95, 10.9, 14.45, -0.75, 0.10)
        v = arco_vano(m, 11.55, 13.40, 0.48, 10)
        solido(SU, rett(m - 0.95, m + 0.95, 10.95, 14.4), [(v, 0.02)], 0.05, 0.30)
        anello(CO, v, arco_vano(m, 11.47, 13.40, 0.60, 10), [(0, 0.27), (0, 0.35), (1, 0.35), (1, 0.27)])
        ventaglio(CO, m, 13.42, 0.40, 0.02, 0.18, 7)
        for e in LAT:
            box(CO, m + e * 0.78 - 0.13, m + e * 0.78 + 0.13, 10.95, 14.0, 0.2, 0.38)
            capitello(m + e * 0.78, 0.28, 13.96, 14.42, 0.37)
            linea = curva([(0.98, 14.86), (0.72, 14.92), (0.52, 15.14), (0.34, 15.42)], 3)
            linea = [(m + x, h) for x, h in linea[::-1]] if e > 0 else [(m - x, h) for x, h in linea]
            sagoma(CO, linea, [(-0.18, 0.28), (-0.08, 0.34), (0.0, 0.40), (0.06, 0.50), (0.13, 0.52), (0.16, 0.2)], 0.0, -0.45)
            chiocciola(CO, m + e * 0.34, 15.46, 0.18, -0.3, 0.50, -e, 1.4, 0.34)
        corsa(CO, [(m - 0.95, -0.6), (m - 0.95, 0.34), (m + 0.95, 0.34), (m + 0.95, -0.6)], [(0.0, 14.42), (0.04, 14.48), (0.14, 14.58), (0.20, 14.70), (0.20, 14.80), (0.0, 14.88)], -0.4)
        box(CO, m - 0.26, m + 0.26, 14.8, 15.9, -0.25, 0.27)
        corsa(CO, [(m - 0.26, -0.25), (m - 0.26, 0.27), (m + 0.26, 0.27), (m + 0.26, -0.25)], [(0.0, 15.80), (0.08, 15.90), (0.08, 15.98), (0.0, 16.02)], -0.2)
        lathe(CO, m, 0.0, 15.98, [(0.0, 0.20), (0.08, 0.14), (0.24, 0.24), (0.42, 0.33), (0.58, 0.30), (0.70, 0.18), (0.78, 0.24), (0.86, 0.22), (0.98, 0.12), (1.16, 0.18), (1.32, 0.16), (1.52, 0.08), (1.80, 0.02)], seg=12)
        patina(MD, m - 0.9, m + 0.9, 9.7, 10.06, 0.126, 40 + s)
    corsa(CO, [(-w, 0.0), (-w + 0.2, 0.0), (-w + 0.2, 0.12), (-w + 2.5, 0.12), (-w + 2.5, 0.0), (w - 2.5, 0.0), (w - 2.5, 0.12), (w - 0.2, 0.12), (w - 0.2, 0.0), (w, 0.0)],
          [(0.0, 10.06), (0.05, 10.12), (0.05, 10.40), (0.12, 10.48), (0.18, 10.58), (0.42, 10.66), (0.46, 10.70), (0.46, 10.82), (0.54, 10.94), (0.0, 11.08)], -0.3)
    corsa(LI, [(-w, 0.0), (-w + 0.2, 0.0), (-w + 0.2, 0.12), (-w + 2.5, 0.12), (-w + 2.5, 0.0), (w - 2.5, 0.0), (w - 2.5, 0.12), (w - 0.2, 0.12), (w - 0.2, 0.0), (w, 0.0)], [(0.53, 10.935), (0.53, 10.96), (0.0, 11.10)], -0.28)
    corsa(SU, [(-w + 2.4, 0.0), (w - 2.4, 0.0)], [(0.0, PT - 0.24), (0.06, PT - 0.18), (0.06, PT - 0.04), (0.0, PT + 0.02)], -0.5)
    for x in (-3.05, 3.05):
        finestra_casa(x, 6.2, 1.15, 2.05)
    posa(CO, scultura.santi()["stemma_corona"], 0.0, 6.35, 0.0, 1.15)


# ---- sagrato --------------------------------------------------------------------------------------------------------------------------------------------
def sagrato():
    for k, z in enumerate((0.0, -0.17, -0.34)):
        q = 0.36 * k
        blocco(PV, [(-8.3 - q, -0.3), (-8.3 - q, 4.4 + q), (6.9 + q, 4.4 + q), (6.9 + q, -0.3)], -1.6, z)
    box(PV, -1.41, 1.41, -0.3, 0.02, MU - 0.1, DP - 0.3)
    for x, d in ((-4.65, 3.0), (4.35, 3.2)):
        lathe(FE, x, d, 0.0, [(0.0, 0.20), (0.10, 0.21), (0.16, 0.15), (0.55, 0.12), (0.62, 0.15), (0.70, 0.09), (1.15, 0.075), (1.20, 0.11), (1.28, 0.065), (2.55, 0.05), (2.60, 0.085), (2.68, 0.05), (2.95, 0.045), (3.02, 0.13), (3.08, 0.14)], seg=10)
        a, b = 0.15, 0.25
        v = [kit.P(x + e * r, z, d + f * r) for r, z in ((a, 3.08), (b, 3.56)) for e, f in ((1.35, 0), (0, 1.35), (-1.35, 0), (0, -1.35))]
        kit.add(VT, v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[3, 2, 1, 0], [4, 5, 6, 7]])
        for e, f in ((1.35, 0), (0, 1.35), (-1.35, 0), (0, -1.35)):
            tube(FE, (x + e * a, 3.06, d + f * a), (x + e * b, 3.58, d + f * b), 0.018, seg=4)
        lathe(FE, x, d, 3.55, [(0.0, 0.36), (0.04, 0.34), (0.20, 0.12), (0.26, 0.09), (0.30, 0.05), (0.40, 0.02)], seg=4)


# ---- lontananza, collisioni -------------------------------------------------------------------------------------------------------------------------------
def da_lontano():
    """sagome semplici che si vedono solo nella versione da lontano, dove i pezzi piccoli sono stati tolti."""
    def griglia(con, c, z0, z1, passo, d, mat):
        n = int(max(x for x, _ in con) / passo)
        for k in range(-n, n + 1):
            zs = [z0 + (z1 - z0) * i / 40 for i in range(41) if interpola(con, z0 + (z1 - z0) * i / 40) > abs(k * passo)]
            if zs:
                lontana(mat, rett(c + k * passo - 0.05, c + k * passo + 0.05, min(zs), max(zs)), d, d + 0.03, False)
        for k in range(1, int((z1 - z0) / passo) + 1):
            h = interpola(con, z0 + k * passo)
            if h > 0.1:
                lontana(mat, rett(c - h, c + h, z0 + k * passo - 0.05, z0 + k * passo + 0.05), d, d + 0.035, False)
    griglia(FIN_D, 0.0, 15.83, 19.7, 0.6, MA2 - 0.19, GR)
    for s in LAT:
        with (sud if s > 0 else nord)(s * UX, T0, -1.8) as u:
            for c, r in NIC_P:
                griglia([(x * min(1.0, r / 1.9), z) for x, z in FI_N], u(c), 15.75, 19.33, 0.72, -0.96, IT)
    for s in LAT:
        with curvo(ala(s)) as L:
            c = 1.18 if s > 0 else L - 1.18
            lontana(CO, ovale(c, 5.02, 0.82, 1.06, 14), 0.0, 0.06)
            lontana(PF, ovale(c, 5.02, 0.66, 0.90, 14), 0.0, 0.075, False)
    with faccia((CW, T0 + 0.02), (CE, T0 + 0.02)):
        c = 21.35 - (CW + CE) / 2
        lontana(CO, tondo(c, 17.1, 1.35, 14), 0.0, 0.10)
        lontana(IT, tondo(c, 17.1, 0.74, 12), 0.0, 0.115, False)
    with sud(CE, CS, T0 + 0.02) as u:
        lontana(CO, tondo(u(-26.8), 17.1, 1.35, 14), 0.0, 0.10)
        lontana(IT, tondo(u(-26.8), 17.1, 0.74, 12), 0.0, 0.115, False)


def masse():
    H = VOLTA - IMP

    def f():
        for a, b in ((-4.6, -1.41), (1.41, 4.6)):
            box(PI, a, b, FONDO, 13.4, -1.3, MU + 0.05)
        box(PI, -1.41, 1.41, FONDO, 13.4, -1.3, -0.98)
        box(PI, -1.41, 1.41, 5.4, 13.4, -1.3, MU)
        for s in LAT:
            blocco(PI, [(s * x, d) for x, d in ((4.45, -1.3), (4.45, 0.02), (6.2, 0.02), (6.95, 0.32), (7.65, 1.2), (8.65, 1.68), (9.25, 0.65), (9.25, -1.3))], FONDO, 13.4)
            box(PF, *sorted((s * 1.46, s * 3.32)), FONDO, 2.1, MU, DP + 0.14)
            for x in COL:
                box(PF, s * x - 0.2, s * x + 0.2, 2.1, 5.7, DC - 0.2, DC + 0.2)
            box(PF, *sorted((s * 1.4, s * 3.3)), 5.66, 6.7, MU, 1.1)
            for q0, q1 in BAT:
                box(SU, *sorted((s * UX, s * 9.92)), 13.0, 21.0, q1, q0)
                box(SU, *sorted((s * NX, s * 9.9)), 8.1, 13.3, q1, q0)
        box(PA, -6.8, 6.8, 13.4, TETTO, -1.7, MA2 + 0.2)
        box(SU, -NX, NX, FONDO, 13.3, T0, -1.2)
        box(SU, -UX, UX, 13.3, TETTO, T0, -1.6)
        box(SU, TN, SX, FONDO, TETTO, T1, T0)
        box(SU, CW, CE + 0.1, FONDO, 21.6, CS, T0 + 0.1)
        box(SU, 21.8, 24.92, 21.6, 25.2, -27.1, -23.3)
        box(SU, -6.6, 6.6, TETTO, 24.9, -38.0, -24.0)
        for a, b in ((14.8, 16.0), (18.2, SX)):
            box(SU, a, b, FONDO, 20.4, T1 - 1.4, T1)
        blocco(SU, [(-8.3, T1), (8.3, T1)] + ABS, FONDO, TETTO)
        box(SU, SN, -8.0, FONDO, 10.6, S0, T1)
        box(SU, SN, TN, FONDO, 10.6, T1, S1)
        with faccia(*PW) as w:
            a, b, pr = AW - RA, AW + RA, 6.25
            box(PO, -w - 0.3, a, FONDO, PT, -pr, 0.0)
            box(PO, b, w, FONDO, PT, -pr, 0.0)
            n = 8                                          # volta: spicchi, così anche un camion alto tocca solo dove deve
            for k in range(n):
                x0, x1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                e = max(abs(x0 - AW), abs(x1 - AW)) / RA
                box(PO, x0, x1, IMP + H * math.sqrt(max(0.0, 1 - min(e, 0.995) ** 2)), PT, -pr, 0.0)
        with faccia(*PE) as w:
            for x0, x1 in ((-w, -RA), (RA, w)):
                box(SU, x0, x1, FONDO, PT, -1.0, 0.2)
            box(SU, -RA, RA, VOLTA, PT, -0.9, 0.0)
        # gradini del sagrato e della porta di fianco: piani inclinati, così si sale lisci
        g = [(-8.3, 0.0), (-8.3, 4.4), (6.9, 4.4), (6.9, 0.0)]
        blocco(PV, g, -1.6, 0.0)
        for (xa, da), (xb, db), (ex, ed) in (((-8.3, 4.4), (6.9, 4.4), (0, 1.1)), ((6.9, 4.4), (6.9, 0.0), (1.1, 0)), ((-8.3, 0.0), (-8.3, 4.4), (-1.1, 0))):
            v = [kit.P(xa, 0.0, da), kit.P(xb, 0.0, db), kit.P(xb + ex, -0.5, db + ed), kit.P(xa + ex, -0.5, da + ed), kit.P(xa, -0.6, da), kit.P(xb, -0.6, db)]
            kit.add(PV, v, [[0, 3, 2, 1], [4, 5, 2, 3], [0, 1, 5, 4], [0, 4, 3], [1, 2, 5]])
        d = T0
        v = [kit.P(x, z, e) for x in (14.6, 17.0) for e, z in ((d - 0.1, -1.2), (d - 0.1, 0.28), (d + 0.42, 0.28), (d + 1.45, -0.45), (d + 1.45, -1.2))]
        kit.add(PV, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
        for x, d in ((-4.65, 3.0), (4.35, 3.2)):
            box(FE, x - 0.15, x + 0.15, 0.0, 3.6, d - 0.15, d + 0.15)
    solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    ordine_basso()
    portale()
    ordine_alto()
    navata()
    transetto()
    campanile()
    coro()
    porta_terra()
    sagrato()
    da_lontano()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.55
    ob["lod1_fermi"] = ",".join((PI, PA, SU, PO, IT, TR, ZO))
    ob["lod1_via"] = ",".join((GR, VE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1763, {
        CO: rumore(0.10, 0.02), LI: rumore(0.16, 0.02), GI: rumore(0.18, 0.02), MD: rumore(0.10, 0.03), TR: rumore(0.05, 0.01), VT: rumore(0.05, 0.0), GR: rumore(0.05, 0.0), FE: rumore(0.06, 0.0), MA: rumore(0.035, 0.0),
        BU: rumore(0.02, 0.0), BZ: rumore(0.12, 0.0), PV: rumore(0.10, 0.03), VE: rumore(0.20, 0.0), IN: rumore(0.05, 0.0)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, lungo, var, macchie, buchi, giunto, seme in ((PI, 15, 40, 0.028, 0.050, 160, 0.90, 5), (PA, 15, 40, 0.036, 0.075, 260, 0.89, 6), (PF, 9, 48, 0.014, 0.040, 60, 0.95, 7), (SU, 16, 40, 0.024, 0.045, 150, 0.91, 8),
                                                                (PO, 15, 36, 0.040, 0.085, 420, 0.86, 9), (ZO, 12, 36, 0.045, 0.080, 320, 0.88, 11)):
        img[nome] = soleto.conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme)
    img[IT] = soleto.calce(IT, 0.045, 0.02)
    img[LG] = soleto.tavole(LG)
    scultura.vesti(ob, img)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(ID):     # modello, collisioni e versione da lontano; non le case vicine
            o.data.transform(Matrix.Translation((0, 0, RIALZO)))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
