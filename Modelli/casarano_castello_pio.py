"""
Castello Pio di Casarano (casarano_castello_pio): villa neogotica in forma di castello, su Corso XX Settembre. Facciata con le bifore, la loggia,
la torre col balcone traforato, le due rampe col piazzaletto della statua, i corpi di fianco col portico carrabile, il cortile di dietro, il muro sulla strada.

    blender -b Modelli/casarano_castello_pio.blend --python Modelli/casarano_castello_pio.py [-- bozza]
    blender -b Modelli/casarano_castello_pio.blend --python Tools/blender_landmark.py -- esporta

Piano di lavoro: x verso destra per chi guarda la facciata, d verso chi guarda (dietro la facciata è negativo), z = 0 al piede del muro.
Le piante sono spezzate (x, d) con l'esterno a sinistra di chi cammina. Il castello è simmetrico: s = 1 il fianco a ponente, s = -1 quello a levante.
Fonti e misure: Tools/sorgenti/casarano_castello_pio/.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copertino_basilica as cb  # noqa: E402
import copertino_san_giuseppe as sg  # noqa: E402
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import P, ball, box, lathe, prism, tube, wedge  # noqa: E402
from lecce_torre_parco import cespuglio  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, corsa, lastra, sagoma, scolpisci, solido, taglia, tornito, viso  # noqa: E402

ID = "casarano_castello_pio"
MU, SC, BZ, PI, RO, BI, OC, PE, VE, LE, FE, TE, TZ, PA, FA, GR, CT, FO, TC, TD, CA, RS, VR, BL, BU, TB, PN, PD, CR, AR = (("cpi_" + n) for n in (
    "carparo", "merli", "bugne", "pietra", "sassi", "bianco", "ocra", "persiane", "vetro", "legno", "ferro", "tegole", "terrazze", "piazzale", "fasce", "gradini", "vasi", "foglie",
    "tronco", "tondi", "telo", "rosso", "verde", "blu", "buio", "traforo", "pini", "pedate", "crema", "archetti"))
kit.COLORS.update({
    MU: (0.690, 0.605, 0.485), SC: (0.470, 0.425, 0.355), BZ: (0.620, 0.540, 0.430), PI: (0.760, 0.690, 0.570), RO: (0.590, 0.535, 0.450), BI: (0.850, 0.825, 0.775), OC: (0.850, 0.700, 0.520),
    PE: (0.085, 0.155, 0.135), VE: (0.120, 0.140, 0.155), LE: (0.290, 0.175, 0.110), FE: (0.085, 0.130, 0.110), TE: (0.660, 0.385, 0.270), TZ: (0.600, 0.570, 0.500), PA: (0.740, 0.680, 0.590),
    FA: (0.590, 0.395, 0.290), GR: (0.660, 0.625, 0.560), CT: (0.690, 0.390, 0.265), FO: (0.285, 0.350, 0.170), TC: (0.360, 0.290, 0.215), TD: (0.690, 0.450, 0.310), CA: (0.090, 0.200, 0.165),
    RS: (0.700, 0.120, 0.120), VR: (0.050, 0.400, 0.200), BL: (0.075, 0.130, 0.430), BU: (0.055, 0.050, 0.045), TB: (0.640, 0.585, 0.485), PN: (0.185, 0.255, 0.125), PD: (0.740, 0.710, 0.645), CR: (0.800, 0.735, 0.620), AR: (0.690, 0.590, 0.455)})
kit.TILE.update({MU: 3.7, SC: 3.0, BZ: 4.2, PI: 2.5, RO: 2.4, BI: 3.0, OC: 3.0, PE: 1.0, VE: 1.0, LE: 1.0, FE: 1.0, TE: 1.6, TZ: 4.0, PA: 4.0, FA: 1.0, GR: 2.0, CT: 1.0, FO: 0.9, TC: 1.0, TD: 1.0,
                 CA: 1.0, RS: 1.0, VR: 1.0, BL: 1.0, BU: 1.0, TB: 2.0, PN: 1.6, PD: 2.0, CR: 3.0, AR: 2.2})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (MU, BZ, BI, OC, VE, PE, TZ, PA, BU, RS, VR, BL)     # fogli semplici: il verso lo decide la ricetta
cb.RI, cb.PL, cb.OM = PI, PI, SC
sg.RI, sg.CN, sg.LI, sg.CA, sg.FO = PI, PI, PI, MU, FO

ZP = 3.45                                                  # piano nobile
ZT, ZS, ZI, ZC = 3.34, 4.40, 6.55, 9.24                    # cordone, davanzale, fascia all'imposta degli archi, piede degli archetti
FX, FD = 12.65, 6.90                                       # corpo davanti: mezza larghezza e profondità
TX, TP = 3.36, 4.30                                        # torre
MX = 9.80                                                  # corpo di mezzo
RX, RI, RA, RB = 12.60, 1.95, 24.20, 24.70                 # ali di dietro: fuori, rientro di mezzo, filo del muro, filo della parte che sporge
RS_, RD = 7.75, 16.50
WX, WA, WB, WC = 18.60, 17.0, 23.0, 29.50                  # corpo di fianco e portico
PZ, FORE = 1.20, 1.92                                      # piazzale davanti alla scala, piazzaletto della statua
MURO_D = 20.0                                              # muro sulla strada
SCARPA = 0.25
caso = random.Random(1902)


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def fronte():
    kit.frame[:] = [0.0, -2.5, 1.0, 0.0, 0.0, -1.0]


def parete(a, b):
    """piano di lavoro sul lato a -> b della pianta (x, d): x da a, d verso l'esterno (a sinistra di chi cammina)."""
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, -(b[1] - a[1]) / n
    kit.frame[:] = [a[0], -2.5 - a[1], ux, uy, uy, -ux]
    return n


def giro(pl, s):
    """la stessa pianta sull'altro fianco."""
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def lato(a, b, s):
    """parete(a, b) sul fianco s; rende la lunghezza e la funzione che porta la distanza da a (del fianco a ponente) nel piano di lavoro."""
    a, b = giro([a, b], s)
    n = parete(a, b)
    return n, ((lambda u: u) if s > 0 else (lambda u: n - u))


def muro(mat, bordo, fori=(), d=0.0, sp=None, scarpa=0.0, ang=(0, 0), alto=ZT):
    """foglio di muro con vani veri: fori = [(contorno antiorario, quanto rientra, materiale del fondo o None)]; scarpa = quanto sporge il piede,
    ang = estremi del muro che sono spigoli (si allargano con la scarpa)."""
    x0, x1 = min(p[0] for p in bordo), max(p[0] for p in bordo)
    e = lambda z: scarpa * max(0.0, 1 - z / alto)

    def q(x, z, r=0.0):
        k = e(z)
        return P(x - k if ang[0] and x - x0 < 1e-6 else x + k if ang[1] and x1 - x < 1e-6 else x, z, d + k - r)
    v, f = taglia(bordo, [c for c, _, _ in fori])
    f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) - (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) > 0 else t[::-1] for t in f]
    kit.add(mat, [q(x, z) for x, z in v], f)
    for c, r, m in fori:
        n = len(c)
        kit.add(PD if sp == PI else sp or mat, [q(x, z) for x, z in c] + [q(x, z, r) for x, z in c], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
        if m:
            kit.add(m, [q(x, z, r) for x, z in c], [list(range(n))])


def quad(mat, x0, x1, z0, z1, d):
    kit.add(mat, [P(x, z, d) for x, z in rett(x0, x1, z0, z1)], [[0, 1, 2, 3]])


def gotico(cx, a, zs, rise, n=8):
    """arco acuto da destra a sinistra."""
    r = (rise * rise + a * a) / (2 * a)
    t1 = math.acos((r - a) / r)
    dx = [(cx + a - r + r * math.cos(t1 * k / n), zs + r * math.sin(t1 * k / n)) for k in range(n + 1)]
    return dx + [(2 * cx - x, z) for x, z in dx[-2::-1]]


def vano(cx, a, z0, zs, rise, n=8):
    """contorno antiorario di un'apertura ad arco acuto."""
    return [(cx - a, z0), (cx + a, z0)] + gotico(cx, a, zs, rise, n)


def tondo(cx, cz, r, n=14):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ghiera(mat, arco, prof, piano=0.0, dietro=-0.05):
    """cornice sopra un arco dato da destra a sinistra."""
    sagoma(mat, arco[::-1], prof, piano, dietro)


def pavimento(mat, pianta, z):
    """piano orizzontale visto da sopra; z può dipendere da (x, d)."""
    v, f = taglia(pianta, [])
    f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) - (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) < 0 else t[::-1] for t in f]
    kit.add(mat, [P(x, z(x, d) if callable(z) else z, d) for x, d in v], f)


# ---- coronamento: archetti, costole, parapetto, merli -----------------------------------------------------------------------------
def archetto(x0, x1, z, alto=0.68, sp=0.28, mat=AR, n=6):
    """archetto pensile sul suo peduccio a due sbalzi."""
    c, r, zt = (x0 + x1) / 2, (x1 - x0) * 0.35, z + alto
    zi = z + min(alto * 0.56, alto - r - 0.05)
    arc = [(c + r * math.cos(math.pi * j / n), zi + r * math.sin(math.pi * j / n)) for j in range(n + 1)]
    v = [P(x, q, sp) for x, q in arc + [(x1, zi), (x1, zt), (x0, zt), (x0, zi)]] + [P(x, q, 0) for x, q in arc]
    m, h = n + 1, n // 2
    kit.add(mat, v, [[m, m + 1] + list(range(h, -1, -1)), [m + 1, m + 2, h], [m + 2, m + 3] + list(range(n, h - 1, -1))] + [[j + 1, j, m + 4 + j, m + 5 + j] for j in range(n)])
    w, k = (x1 - x0) / 2 - r, zi - z
    pr = [(0, zi), (sp, zi), (sp, zi - 0.30 * k), (sp * 0.62, zi - 0.48 * k), (sp * 0.62, zi - 0.68 * k), (0, z)]
    q = len(pr)
    v = [P(x, zz, d) for x in (x0 - w, x0 + w) for d, zz in pr]
    kit.add(mat, v, [[j, j + 1, q + j + 1, q + j][::-1] for j in range(1, q - 1)] + [list(range(q)), list(range(q, 2 * q))[::-1]])


def merlo(x, z, h, w=0.68, d0=-0.10, d1=0.28, fessura=True, coda=0.03):
    """merlo col cappello in due pezzi un poco incavato e la feritoia da parte a parte."""
    zc = z + h - 0.15
    a = w / 2
    if fessura:
        f, za, zb = 0.065, z + 0.10, zc - 0.10
        for p, q, u, t in ((-a, -f, z, zc), (f, a, z, zc), (-f, f, z, za), (-f, f, zb, zc)):
            kit.add(SC, [P(x + i, k, d) for d in (d0, d1) for i, k in rett(p, q, u, t)], [[4, 5, 6, 7], [3, 2, 1, 0]])
        kit.add(SC, [P(x + i, k, d) for d in (d0, d1) for i, k in rett(-f, f, za, zb)], [[(j + 1) % 4, j, 4 + j, 4 + (j + 1) % 4][::-1] for j in range(4)])
    else:
        kit.add(SC, [P(x + i, k, d) for d in (d0, d1) for i, k in rett(-a, a, z, zc)], [[4, 5, 6, 7], [3, 2, 1, 0]])
    kit.add(SC, [P(x + i, k, d) for d in (d0, d1) for i, k in rett(-a, a, z, zc)], [[1, 2, 6, 5], [3, 0, 4, 7]])
    b = a + 0.05
    prism(SC, [(x - b, zc), (x + b, zc), (x + b, zc + 0.15), (x + b * 0.4, zc + 0.15 - coda), (x - b * 0.4, zc + 0.15 - coda), (x - b, zc + 0.15)], d0 - 0.05, d1 + 0.05)
    lontana(SC, rett(x - a, x + a, z - 0.25, z + h), d0, d1)


def merlo_coda(x, z, h, w=0.62, d0=-0.12, d1=0.20):
    """merlo a coda di rondine."""
    a, f = w / 2, 0.06
    bordo = [(x - a, z), (x - f, z), (x - f, z + h * 0.45), (x + f, z + h * 0.45), (x + f, z), (x + a, z), (x + a, z + h * 0.62), (x + a + 0.05, z + h * 0.62), (x + a + 0.05, z + h),
             (x, z + h * 0.74), (x - a - 0.05, z + h), (x - a - 0.05, z + h * 0.62), (x - a, z + h * 0.62)]
    solido(SC, bordo, [], d0, d1)
    lontana(SC, [(x - a, z - 0.25), (x + a, z - 0.25), (x + a, z + h), (x, z + h * 0.74), (x - a, z + h)], d0, d1)


def coronamento(pl, ang, z=ZC, merli=True, costole=True, passo=0.62, mp=1.27, mw=0.68, mh=0.83, scala=1.0, mat=AR):
    """archetti, fascia a costole, parapetto e merli lungo una pianta. ang: per ogni vertice 1 = spigolo in fuori, 0 = finisce contro un altro muro, -1 = angolo in dentro."""
    sp, za, zr, zt = 0.28, z + 0.68 * scala, z + 1.16 * scala, z + 1.48 * scala
    for i, (a, b) in enumerate(zip(pl, pl[1:])):
        n = parete(a, b)
        x0, x1 = -sp * ang[i], n + sp * ang[i + 1]
        k = max(1, round((x1 - x0) / passo))
        for j in range(k):
            archetto(x0 + (x1 - x0) * j / k, x0 + (x1 - x0) * (j + 1) / k, z, 0.68 * scala, sp, mat)
        if costole:
            k = round((x1 - x0) / 0.155)
            for j in range(k):
                c = x0 + (x1 - x0) * (j + 0.5) / k
                kit.add(SC, [P(c + e, q, sp + (0.05 if e == 0 else 0)) for q in (za + 0.05, zr - 0.06) for e in (-0.045, 0, 0.045)], [[0, 1, 4, 3], [1, 2, 5, 4]])
        if merli:
            t0, t1 = x0 + (0.80 if ang[i] > 0 else 0), x1 - (0.80 if ang[i + 1] > 0 else 0)
            k = max(0, round((t1 - t0 - 0.59) / mp))
            g = (t1 - t0 - k * mw) / (k + 1)
            for j in range(k):
                merlo(t0 + g + mw / 2 + j * (g + mw), zt, mh, mw)
    fronte()
    corsa(SC, pl, [(0.06, za - 0.02), (sp, za), (sp, zr), (sp + 0.05, zr + 0.03), (sp + 0.05, zr + 0.10), (sp, zr + 0.12), (sp, zt - 0.08), (sp + 0.05, zt - 0.06), (sp + 0.05, zt)], -0.12)
    if merli:
        for i in range(1, len(pl) - 1):
            if ang[i] <= 0:
                continue
            (xa, da), (x, d), (xb, db) = pl[i - 1:i + 2]
            ox, od = (x - xa) + (x - xb), (d - da) + (d - db)
            sx, sd = math.copysign(1, ox), math.copysign(1, od)
            q = sorted((x + sx * sp, x + sx * (sp - 0.80))), sorted((d + sd * sp, d + sd * (sp - 0.80)))
            box(SC, *q[0], zt, zt + mh - 0.15, *q[1])
            box(SC, q[0][0] - 0.05, q[0][1] + 0.05, zt + mh - 0.15, zt + mh, q[1][0] - 0.05, q[1][1] + 0.05)
            lontana(SC, rett(*q[0], zt - 0.25, zt + mh), *q[1])


def fascia(pl, z, alto=0.16, sp=0.10, mat=PI):
    corsa(mat, pl, [(0.0, z - alto * 0.6), (sp * 0.7, z - alto * 0.45), (sp, z), (sp, z + alto * 0.25), (0.02, z + alto * 0.5)], -0.12)


def cordone(pl, z=ZT, r=0.11):
    corsa(MU, pl, [(0.0, z - r)] + [(0.03 + r * math.cos(t), z + r * math.sin(t)) for t in (-1.2, -0.6, 0.0, 0.6, 1.2)] + [(0.0, z + r)], -0.12)


# ---- finestre -------------------------------------------------------------------------------------------------------------------------
def capitellino(x, d, z0, z1, r):
    lathe(PI, x, d, z0, [(0, r * 1.02), (0.03, r * 1.3), (0.05, r * 1.0), ((z1 - z0) * 0.72, r * 1.75), (z1 - z0 - 0.05, r * 1.9)], seg=8)
    box(PI, x - r * 2.1, x + r * 2.1, z1 - 0.06, z1, d - r * 2.1, d + r * 2.1)


def colonnina(x, d, z0, z1, r, cap=0.24, seg=8):
    lathe(PI, x, d, z0, [(0, r * 1.7), (0.05, r * 1.7), (0.08, r * 1.25), (0.12, r * 1.45), (0.16, r)], seg=seg)
    lathe(PI, x, d, z0 + 0.16, [(0, r), (z1 - z0 - cap - 0.16, r * 0.92)], seg=seg)
    capitellino(x, d, z1 - cap, z1, r)
    lontano_tornito(PI, x, d, [(z0, r * 1.3), (z1, r * 1.2)], 4)


def bifora(cx, coda=False):
    """bifora sotto un arco acuto: persiane verdi, colonnina, tondo di terracotta, ghiera. Rende il vano da tagliare nel muro."""
    z0, zs, a, b = ZS + 0.09, ZI, 0.72, 0.92
    buco = [(cx - a, z0), (cx + a, z0), (cx + a, zs)] + gotico(cx, b, zs, 1.42) + [(cx - a, zs)]
    luce = lambda c: [(c - 0.285, zs)] + [(c - 0.285 * math.cos(math.pi * k / 8), 6.77 + 0.30 * math.sin(math.pi * k / 8)) for k in range(9)] + [(c + 0.285, zs)]
    basso = [(cx - b + 0.001, zs)] + luce(cx - 0.385) + luce(cx + 0.385) + [(cx + b - 0.001, zs)]
    lastra_ = basso + gotico(cx, b, zs, 1.42)[1:-1]
    muro(PI, lastra_, [(tondo(cx, 7.62, 0.17), 0.05, TD)], -0.12)
    kit.add(PI, [P(x, z, d) for d in (-0.12, -0.36) for x, z in basso], [[k, k + 1, len(basso) + k + 1, len(basso) + k] for k in range(len(basso) - 1)])
    quad(PE, cx - a, cx + a, z0, 7.12, -0.34)
    for x in (cx - 0.67, cx - 0.385, cx - 0.10, cx + 0.10, cx + 0.385, cx + 0.67):
        kit.add(PE, [P(x + e, z, -0.30) for e, z in ((-0.025, z0), (0.025, z0), (0.025, 6.95), (-0.025, 6.95))], [[0, 1, 2, 3]])
    tornito(PI, cx, 7.62, [(0.17, -0.16), (0.17, -0.07), (0.20, -0.05), (0.25, -0.07), (0.27, -0.13)], 14)
    colonnina(cx, -0.20, z0, zs + 0.02, 0.062)
    for q in (-1, 1):
        box(PI, *sorted((cx + q * 0.66, cx + q * 0.93)), zs - 0.10, zs + 0.01, -0.34, 0.02)
    ghiera(PI, gotico(cx, 0.93, zs, 1.44, 9), [(0.0, 0.02), (0.02, 0.09), (0.09, 0.09), (0.12, 0.04), (0.17, 0.05), (0.20, 0.13), (0.27, 0.14), (0.30, 0.04)])
    if coda:
        for q in (-1, 1):
            box(PI, *sorted((cx + q * 0.92, cx + q * 1.36)), zs - 0.13, zs + 0.05, -0.05, 0.12)
    return buco, 0.36, None


def finestrina(cx, z0, zs, a=0.21, rise=0.36, r=0.30):
    return vano(cx, a, z0, zs, rise, 4), r, VE


def portafinestra(cx, z0=ZP, z1=5.90, a=0.52, arco=True):
    """finestra con le persiane aperte sotto un arco cieco."""
    for q in (-1, 1):
        x0, x1 = sorted((cx + q * (a + 0.02), cx + q * (a + 0.54)))
        box(PE, x0, x1, z0 + 0.04, z1 - 0.02, 0.02, 0.07)
        quad(LE, *sorted((cx + q * 0.03, cx + q * 0.09)), z0, z1, -0.17)
    quad(LE, cx - a, cx + a, z1 - 0.42, z1 - 0.34, -0.17)
    if arco:
        ghiera(PI, gotico(cx, 0.60, z1 + 0.10, 1.02, 6), [(0.0, 0.0), (0.02, 0.07), (0.10, 0.10), (0.17, 0.10), (0.19, 0.0)])
        for q in (-1, 1):
            box(PI, *sorted((cx + q * 0.58, cx + q * 0.96)), z1 + 0.02, z1 + 0.14, -0.05, 0.10)
    return rett(cx - a, cx + a, z0, z1), 0.20, VE


# ---- parapetti --------------------------------------------------------------------------------------------------------------------------
def balaustrini(a, b, z0a, z0b, h=0.95, passo=0.25, pil=(1, 1), mat=PI):
    """balaustrata fra due punti (x, d) del piano di facciata, anche in salita; pil = pilastrini in testa."""
    n = math.dist(a, b)
    ux, ud = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    q = lambda t, o, z: P(a[0] + ux * t - ud * o, z0a + (z0b - z0a) * t / n + z, a[1] + ud * t + ux * o)
    for z, w, k in ((0.0, 0.13, 0.12), (h - 0.14, 0.13, 0.14)):
        v = [q(t, o, z + e) for t in (0, n) for o, e in ((-w, 0), (w, 0), (w, k), (-w, k))]
        kit.add(mat, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        scultura.lontano(mat, v, [[2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]])
    m = max(1, round((n - 0.2) / passo))
    pr = [(0.0, 0.075), (0.05, 0.075), (0.07, 0.045), (0.16, 0.06), (0.26, 0.082), (0.40, 0.052), (h - 0.42, 0.042), (h - 0.34, 0.062), (h - 0.30, 0.075), (h - 0.26, 0.075)]
    for k in range(m):
        t = 0.1 + (n - 0.2) * (k + 0.5) / m
        z = z0a + (z0b - z0a) * t / n
        lathe(mat, a[0] + ux * t, a[1] + ud * t, z + 0.12, pr, seg=6)
    for t, si in zip((0, n), pil):
        if si:
            x, d, z = a[0] + ux * t, a[1] + ud * t, z0a + (z0b - z0a) * t / n
            box(mat, x - 0.16, x + 0.16, z, z + h, d - 0.16, d + 0.16)
            box(mat, x - 0.20, x + 0.20, z + h, z + h + 0.08, d - 0.20, d + 0.20)
    v = [q(t, 0.0, z) for t in (0, n) for z in (0.1, h - 0.1)]
    scultura.lontano(TB, v, [[0, 2, 3, 1], [1, 3, 2, 0]])


def mensolone(x, z1, sporge, alto, w=0.16, mat=PI):
    """mensola lunga a tre sbalzi."""
    pr = [(0, z1), (sporge, z1), (sporge, z1 - 0.20 * alto), (sporge * 0.80, z1 - 0.30 * alto), (sporge * 0.70, z1 - 0.44 * alto), (sporge * 0.52, z1 - 0.54 * alto), (sporge * 0.42, z1 - 0.70 * alto),
          (sporge * 0.24, z1 - 0.80 * alto), (sporge * 0.16, z1 - 0.93 * alto), (0, z1 - alto)]
    wedge(mat, x - w / 2, x + w / 2, pr)


def mensola_tonda(x, z1, sporge, alto, w=0.24, n=4, mat=None):
    """mensola a sbalzi tondi che rientrano verso il muro."""
    pr = [(0, z1), (sporge, z1)]
    for k in range(n):
        q, h, z = sporge * (1 - k / n), alto / n, z1 - alto * k / n
        e = sporge / n
        pr += [(q, z - 0.42 * h), (q - 0.10 * e, z - 0.68 * h), (q - 0.38 * e, z - 0.86 * h), (q - 0.62 * e, z - 0.90 * h), (q - e, z - h)]
    wedge(mat or CR, x - w / 2, x + w / 2, pr + [(0, z1 - alto - 0.02)])


def balcone_dietro(x0, x1, mens, sporge, z=ZP):
    """balcone di dietro: balaustri, soletta, mensole a sbalzi tondi con gli archi fra l'una e l'altra. x nel piano di lavoro."""
    box(CR, x0, x1, z - 0.20, z, -0.05, sporge)
    wedge(PI, x0 - 0.04, x1 + 0.04, [(sporge, z - 0.10), (sporge + 0.07, z - 0.07), (sporge + 0.07, z), (sporge, z)])
    zi = z - 0.78
    for m in mens:
        mensola_tonda(m, zi, sporge - 0.10, 0.98)
        box(CR, m - 0.12, m + 0.12, zi, z - 0.18, 0.0, sporge - 0.02)
    for a, b in zip(mens, mens[1:]):                       # arco largo di sopra, profondo quanto il balcone
        c, r, n = (a + b) / 2, (b - a) / 2 - 0.12, 8
        arc = [(c - r * math.cos(math.pi * k / n), zi + 0.52 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        solido(CR, arc + [(b - 0.12, z - 0.18), (a + 0.12, z - 0.18)], [], 0.0, sporge - 0.02)
    balaustrini((x0 + 0.16, sporge - 0.14), (x1 - 0.16, sporge - 0.14), z, z)
    for x in (x0 + 0.16, x1 - 0.16):
        balaustrini((x, 0.05), (x, sporge - 0.14), z, z, pil=(0, 0))


def quadrifoglio(cx, cz, r, n=5):
    out = []
    for k in range(4):
        a = math.pi / 2 * k
        for j in range(n):
            t = a + math.radians(-118 + 236 * j / (n - 1))
            out.append((cx + 0.55 * r * math.cos(a) + 0.50 * r * math.cos(t), cz + 0.55 * r * math.sin(a) + 0.50 * r * math.sin(t)))
    return out


def traforata(x0, x1, z0, z1, n, d0, d1):
    """lastra traforata coi quadrifogli, fra due cordoli."""
    zm, p = (z0 + z1) / 2, (x1 - x0) / n
    fori = [(quadrifoglio(x0 + p * (k + 0.5), zm, min(0.24, p * 0.42)), None) for k in range(n)]
    for k in range(1, n):
        for q in (-1, 1):
            c = x0 + p * k, zm + q * 0.16
            fori.append(([(c[0] - 0.035, c[1]), (c[0], c[1] - 0.05), (c[0] + 0.035, c[1]), (c[0], c[1] + 0.05)], None))
    solido(TB, rett(x0, x1, z0 + 0.10, z1 - 0.12), fori, d0, d1)
    box(PI, x0, x1, z0, z0 + 0.10, d0 - 0.03, d1 + 0.04)
    box(PI, x0 - 0.03, x1 + 0.03, z1 - 0.12, z1, d0 - 0.05, d1 + 0.06)
    lontana(TB, rett(x0, x1, z0, z1), d0, d1)


# ---- facciata ---------------------------------------------------------------------------------------------------------------------------------
BIF = (-9.85, -5.33, 5.33, 9.85)


def arco_loggia(w, zi, crown, n=14):
    """arco molto ribassato, appena a punta, con le reni strette; da destra a sinistra."""
    out = []
    for k in range(n + 1):
        t = math.pi * k / n
        c = math.cos(t)
        out.append((w * math.copysign(abs(c) ** 0.86, c) if abs(c) > 1e-9 else 0.0, zi + (crown - zi) * math.sin(t) ** 0.72 * (1 - 0.05 * (1 - abs(1 - 2 * k / n)) * 0)))
    return out


def facciata():
    fronte()
    fori = [bifora(c) for c in BIF]
    muro(MU, rett(-FX, FX, ZT, ZC + 0.6), fori + [(rett(-2.29, 2.29, ZP, 8.73), 0.05, None)], sp=PI)
    # basamento a scarpa: specchiature cieche con la piattabanda e porta ad arco a destra delle scale
    bassi = [(rett(s * 9.6 - 0.62, s * 9.6 + 0.62, 0.95, 2.25), 0.07, MU) for s in (-1, 1)] + [(vano(6.35, 0.52, -0.05, 1.75, 0.70), 0.22, LE)]
    muro(BZ, rett(-FX, FX, -0.4, ZT), bassi, scarpa=SCARPA, ang=(1, 1))
    for s in (-1, 1):
        n = 7
        for k in range(n):                                 # conci della piattabanda a ventaglio
            g = lambda j, w: s * 9.6 - w + 2 * w * j / n
            prism(PI, [(g(k, 0.74) + 0.01, 2.27), (g(k + 1, 0.74) - 0.01, 2.27), (g(k + 1, 1.02) - 0.01, 2.72), (g(k, 1.02) + 0.01, 2.72)], 0.0, 0.10 + 0.02 * (k == 3))
    ghiera(PI, gotico(6.35, 0.52, 1.75, 0.70, 6), [(0.0, 0.0), (0.0, 0.14), (0.16, 0.14), (0.18, 0.0)])
    tratti = sorted([-FX] + [c + q * 1.20 for c in BIF for q in (-1, 1)] + [-2.42, 2.42, FX])
    for a, b in zip(tratti[::2], tratti[1::2]):
        wedge(PI, a, b, [(-0.05, ZI - 0.12), (0.07, ZI - 0.09), (0.12, ZI - 0.01), (0.12, ZI + 0.03), (0.0, ZI + 0.08)])
    # loggia: riquadro bianco con l'arco, colonne, stanza d'ocra con la porta in fondo
    arco = arco_loggia(2.06, 7.22, 8.52)
    muro(BI, [(-2.29, 6.62), (-2.06, 6.62)] + arco[::-1] + [(2.06, 6.62), (2.29, 6.62), (2.29, 8.73), (-2.29, 8.73)], (), -0.05)
    dentro = [(-2.06, 6.62)] + arco[::-1] + [(2.06, 6.62)]
    kit.add(PI, [P(x, z, d) for d in (-0.05, -0.42) for x, z in dentro], [[k, k + 1, len(dentro) + k + 1, len(dentro) + k] for k in range(len(dentro) - 1)])
    kit.add(OC, [P(x, z, -0.42) for x, z in [(-2.6, 6.62)] + dentro + [(2.6, 6.62), (2.6, 8.66), (-2.6, 8.66)]], [list(range(len(dentro) + 4))[::-1]])
    ghiera(PI, arco, [(0.0, -0.02), (0.0, 0.07), (0.09, 0.10), (0.18, 0.10), (0.21, 0.03)], dietro=-0.10)
    for s in (-1, 1):
        x = s * 2.20
        colonnina(x, -0.20, ZP, ZI - 0.02, 0.105, 0.30, 10)
        box(PI, x - 0.25, x + 0.25, ZI - 0.04, ZI + 0.10, -0.45, 0.14)
        box(PI, x - 0.14, x + 0.09 if s < 0 else x + 0.14, ZI + 0.10, 7.25, -0.42, 0.09)
        box(PI, *sorted((s * 2.29, s * 2.42)), ZP, 8.86, -0.05, 0.06)
    box(PI, -2.42, 2.42, 8.73, 8.86, -0.05, 0.06)
    D, w = 2.92, 2.60
    porta = vano(0, 0.79, ZP, 6.50, 1.06)
    muro(OC, rett(-w, w, ZP - 0.01, 8.66), [(porta, 0.22, None)], -D, sp=PI)
    for s in (-1, 1):
        kit.add(OC, [P(s * w, z, d) for z, d in ((ZP, -D), (ZP, -0.40), (8.66, -0.40), (8.66, -D))], [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]])
        kit.add(OC, [P(s * x, z, -0.41) for x, z in ((2.0, ZP), (w, ZP), (w, 6.7), (2.0, 6.7))], [[0, 1, 2, 3][::-1 if s > 0 else 1]])
        colonnina(s * 0.98, -D + 0.10, ZP, 6.42, 0.075, 0.26)
        box(PI, *sorted((s * 0.80, s * 1.18)), 6.40, 6.52, -D, -D + 0.24)
        lathe(FE, s * 1.95, -D + 0.16, 5.25, [(0, 0.02), (0.06, 0.09), (0.34, 0.12), (0.40, 0.03)], seg=6)
    kit.add(OC, [P(x, 8.66, d) for x, d in ((-w, -D), (w, -D), (w, -0.40), (-w, -0.40))], [[0, 1, 2, 3]])
    for r, p in ((0.80, 0.10), (1.06, 0.16)):
        ghiera(PI, gotico(0, r, 6.50, r * 1.34, 8), [(0.0, 0.0), (0.0, p * 0.7), (0.10, p), (0.19, p), (0.22, 0.0)], -D)
    quad(PI, -0.79, 0.79, 6.34, 6.50, -D - 0.12)
    kit.add(LE, [P(x, z, -D - 0.18) for x, z in gotico(0, 0.79, 6.50, 1.06)], [list(range(17))])
    for k in range(-4, 5):                                 # graticcio della lunetta
        for q in (-1, 1):
            a, b = (k * 0.22 - 0.60 * q, 6.52), (k * 0.22 + 0.60 * q, 7.72)
            pt = [(a[0] + (b[0] - a[0]) * t / 12, a[1] + (b[1] - a[1]) * t / 12) for t in range(13)]
            r_ = (1.06 ** 2 + 0.79 ** 2) / 1.58
            pt = [p for p in pt if math.hypot(abs(p[0]) + r_ - 0.79, p[1] - 6.50) < r_ - 0.02]
            if len(pt) > 1:
                tube(PI, (*pt[0], -D - 0.15), (*pt[-1], -D - 0.15), 0.014, seg=3)
    quad(LE, -0.79, 0.79, ZP, 6.36, -D - 0.20)
    for x0, x1 in ((-0.68, -0.08), (0.08, 0.68)):
        quad(BI, x0, x1, ZP + 0.45, 6.18, -D - 0.185)
        box(LE, (x0 + x1) / 2 - 0.02, (x0 + x1) / 2 + 0.02, ZP + 0.45, 6.18, -D - 0.19, -D - 0.165)
    pavimento(TZ, [(-w, -D - 0.2), (w, -D - 0.2), (w, 0.3), (-w, 0.3)], ZP)
    # bandiere
    for x, tre in ((-3.05, (BL, BL, BL)), (3.15, (VR, BI, RS))):
        a, b = (x, 5.9, 0.0), (x + 0.10, 6.85, 0.75)
        tube(FE, a, b, 0.018, seg=4)
        t = [[a[i] + (b[i] - a[i]) * k for i in range(3)] for k in (0.30, 0.64, 0.98)]      # il bordo sull'asta
        cade = [(0.0, 0.0, 0.0), (0.17, -0.22, -0.02), (0.33, -0.48, 0.05), (0.42, -0.80, 0.0)]      # il telo scende di sbieco, a pieghe
        for k, m in enumerate(tre):
            v = [P(*(q[i] + e[i] * (1.0 if i != 1 else 0.86 + 0.07 * j) + (0.05 * (-1) ** (j + k) * (e[0] > 0) if i == 2 else 0) for i in range(3))) for e in cade[k:k + 2] for j, q in enumerate(t)]
            f = [[j, j + 1, j + 4, j + 3] for j in range(2)]
            kit.add(m, v + v, f + [[i + 6 for i in q[::-1]] for q in f])


# ---- torre e balcone traforato ---------------------------------------------------------------------------------------------------------------------
def loggetta(cx, n, z0=10.66, zs=13.20, p=1.085, r=0.46):
    """vano unico con n archi acuti trilobati; rende il contorno."""
    out = [(cx - p * n / 2 + p / 2 - r, z0), (cx + p * n / 2 - p / 2 + r, z0)]
    for k in range(n)[::-1]:
        c = cx - p * n / 2 + p * (k + 0.5)
        g = gotico(c, r, zs, 0.66, 6)
        q = []
        for x, z in g:                                     # una cuspide per lato, a metà dell'arco
            t = (z - zs) / 0.66
            q.append((x - math.copysign(0.05, x - c) * (1 if 0.30 < t < 0.62 else 0) if abs(x - c) > 1e-6 else x, z))
        out += q
    return out


def torre():
    a = [(-TX, -TP), (-TX, 0), (TX, 0), (TX, -TP)]
    fronte()
    zs, p, r = 13.20, 1.085, 0.46
    solido(MU, rett(-TX, TX, 9.60, 14.80), [(loggetta(0, 4), None)], -0.34, 0.0)
    for k in range(4):
        ghiera(PI, gotico(-1.5 * p + p * k, r + 0.02, zs, 0.70, 6), [(0.0, 0.0), (0.0, 0.05), (0.10, 0.09), (0.15, 0.09), (0.16, 0.0)])
    for k in range(3):
        colonnina(-p + p * k, -0.17, 10.66, zs, 0.085, 0.26, 9)
    for s in (-1, 1):
        box(PI, *sorted((s * (2 * p - p / 2 + r - 0.03), s * 2.42)), zs - 0.10, zs + 0.06, -0.34, 0.10)
        wedge(PI, *sorted((s * 2.42, s * (TX + 0.10))), [(-0.05, zs - 0.12), (0.06, zs - 0.09), (0.10, zs), (0.10, zs + 0.04), (0.0, zs + 0.08)])
        n, u = lato((TX, 0), (TX, -TP), s)
        solido(MU, rett(0, n, 10.30, 14.80), [(loggetta(u(n / 2 + 0.05), 2), None)], -0.34, 0.0)
        c = u(n / 2 + 0.05)
        for k in (-1, 1):
            ghiera(PI, gotico(c + k * p / 2, r + 0.02, zs, 0.70, 6), [(0.0, 0.0), (0.0, 0.05), (0.10, 0.09), (0.15, 0.09), (0.16, 0.0)])
        colonnina(c, -0.17, 10.66, zs, 0.085, 0.26, 9)
        for q0, q1 in ((0, c - 1.15), (c + 1.15, n)):
            wedge(PI, q0, q1, [(-0.05, zs - 0.12), (0.06, zs - 0.09), (0.10, zs), (0.10, zs + 0.04), (0.0, zs + 0.08)])
        box(PI, c - 1.1, c + 1.1, 10.56, 10.68, -0.34, 0.08)
        fronte()
    n = parete((TX, -TP), (-TX, -TP))
    solido(MU, rett(0, n, 10.30, 14.80), [(vano(n / 2 + 1.35, 0.42, 10.66, 12.0, 0.6, 6), None)], -0.34, 0.0)
    fronte()
    x, z0, z1, d0, d1 = TX - 0.35, 10.66, 14.45, -TP + 0.35, -0.35             # dentro: ocra
    for pp, nr in (([(-x, d0), (-x, d1)], (1, 0)), ([(x, d1), (x, d0)], (-1, 0)), ([(-x, d1), (x, d1)], (0, -1)), ([(x, d0), (-x, d0)], (0, 1))):
        ln = parete(pp[0], pp[1])
        f = {(0, -1): [loggetta(ln / 2, 4)], (0, 1): [vano(ln / 2 + 1.35, 0.42, 10.68, 12.0, 0.6, 6)]}.get(nr) or [loggetta(ln / 2 - (0.05 if nr[0] < 0 else -0.05) + (0.0), 2)]
        f = [[(q, max(z, z0 + 0.02)) for q, z in g] for g in f]
        v, t = taglia(rett(0, ln, z0, z1), f)
        c = [P(q, z, 0.0) for q, z in v]
        # guarda verso l'interno
        t = [k if (v[k[1]][0] - v[k[0]][0]) * (v[k[2]][1] - v[k[0]][1]) - (v[k[1]][1] - v[k[0]][1]) * (v[k[2]][0] - v[k[0]][0]) > 0 else k[::-1] for k in t]
        w = P(ln / 2, 0, 0.1)
        verso_dentro = math.hypot(w[0], w[1] + 2.5 - TP / 2) < math.hypot(P(ln / 2, 0, 0)[0], P(ln / 2, 0, 0)[1] + 2.5 - TP / 2)
        kit.add(OC, c, t if verso_dentro else [k[::-1] for k in t])
    fronte()
    kit.add(OC, [P(a_, z1, b_) for a_, b_ in ((-x, d0), (x, d0), (x, d1), (-x, d1))], [[0, 1, 2, 3]])
    pavimento(TZ, [(-x - 0.2, d0 - 0.2), (x + 0.2, d0 - 0.2), (x + 0.2, 0), (-x - 0.2, 0)], z0)
    pl = [(0.0, -TP)] + [(TX, -TP), (TX, 0), (-TX, 0), (-TX, -TP), (-0.01, -TP)][::-1]
    pl = [(0.3, -TP), (-TX, -TP), (-TX, 0), (TX, 0), (TX, -TP), (0.3, -TP)]
    coronamento(pl, [0, 1, 1, 1, 1, 0], 14.19, passo=0.66, mp=1.06, mw=0.62, mh=0.80, scala=0.98)
    pavimento(TZ, [(-TX, -TP), (TX, -TP), (TX, 0), (-TX, 0)], 15.25)
    # balcone: sette mensoloni, sei archi, lastra coi quadrifogli
    fronte()
    b, sp, z = 2.70, 0.78, 10.66
    for k in range(7):
        mensola_tonda(-2.55 + 0.85 * k, 10.12, sp - 0.06, 1.06, 0.22, 3, AR)
    for k in range(6):
        archetto(-2.55 + 0.85 * k, -2.55 + 0.85 * (k + 1), 10.0, 0.50, sp - 0.05, AR, 8)
    box(PI, -b, b, 10.46, 10.60, -0.1, sp)
    box(PI, -b - 0.05, b + 0.05, 10.58, z, -0.1, sp + 0.06)
    traforata(-2.64, 2.64, z, 11.54, 9, sp - 0.13, sp - 0.02)
    for s in (-1, 1):
        n, u = lato((2.64, sp - 0.02), (2.64, 0.0), s)
        traforata(0.0, n, z, 11.54, 1, -0.11, 0.0)
        fronte()


# ---- corpo davanti e corpo di mezzo ------------------------------------------------------------------------------------------------------------------------
def corpi():
    for s in (-1, 1):
        n, u = lato((FX, 0), (FX, -FD), s)
        muro(MU, rett(0, n, ZT, ZC + 0.6), [bifora(n / 2)], sp=PI)
        for q0, q1 in ((0, n / 2 - 1.2), (n / 2 + 1.2, n)):
            wedge(PI, q0, q1, [(-0.05, ZI - 0.12), (0.07, ZI - 0.09), (0.12, ZI - 0.01), (0.12, ZI + 0.03), (0.0, ZI + 0.08)])
        lato((FX, 0), (FX, -WA), s)                        # basamento fino al corpo di fianco
        muro(BZ, rett(0, WA, -0.4, ZT), [(rett(q - 0.5, q + 0.5, 1.2, 2.2), 0.25, VE) for q in (3.45, 9.0, 13.6)], scarpa=SCARPA, ang=(1, 0) if s > 0 else (0, 1))
        n, u = lato((FX, -FD), (MX, -FD), s)
        muro(MU, rett(0, n, ZP, ZC + 0.6))
        n, u = lato((MX, -FD), (MX, -RD), s)
        muro(BI, rett(0, n, ZP, 8.0), [portafinestra(q, arco=False) for q in (1.7, 4.8, 7.9)], sp=PI)
        muro(MU, rett(0, n, 8.0, ZC + 0.6))
        n, u = lato((MX, -RD), (RX, -RD), s)
        muro(MU, rett(0, n, ZP, ZC + 0.6))
        fronte()
        # terrazza col tetto di tegole sulle colonne bianche
        pavimento(TZ, giro([(MX, -FD), (FX, -FD), (FX, -RD), (MX, -RD)], -s)[::1], ZP)
        balaustrini((s * (FX - 0.10), -FD - 0.05), (s * (FX - 0.10), -RD + 0.05), ZP, ZP, pil=(0, 0))
        for k in range(4):
            d = -FD - 0.35 - (RD - FD - 0.7) * k / 3
            x = s * (FX - 0.10)
            box(BI, x - 0.17, x + 0.17, ZP, ZP + 1.08, d - 0.17, d + 0.17)
            lathe(BI, x, d, ZP + 1.08, [(0, 0.15), (0.05, 0.15), (0.08, 0.115), (2.05, 0.10), (2.08, 0.15), (2.16, 0.17), (2.16, 0.0)], seg=9)
        box(BI, *sorted((s * (FX - 0.22), s * (FX + 0.02))), 6.68, 6.90, -RD + 0.02, -FD - 0.02)
        q = [(MX, 7.95), (FX + 0.40, 6.95), (FX + 0.40, 6.87), (MX, 7.85)]
        kit.add(TE, [P(s * x, z, d) for d in (-RD + 0.01, -FD - 0.01) for x, z in q], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]])
        cordone(giro([(FX, 0), (FX, -WA)], s))
        coronamento(giro([(MX, -FD - 0.28), (MX, -RD)], s), [0, 0], ZC, merli=False)
    fronte()
    n = parete((FX, -FD), (-FX, -FD))
    muro(MU, rett(0, n, 9.6, ZC + 0.62))
    fronte()
    coronamento([(TX, 0), (FX, 0), (FX, -FD), (-FX, -FD), (-FX, 0), (-TX, 0)], [0, 1, 1, 1, 1, 0])
    for s in (-1, 1):
        coronamento(sorted([(s * 2.72, 0), (s * TX, 0)]), [0, 0], merli=False)
    cordone([(-FX, 0), (FX, 0)])
    dav = [(FX, -FD), (FX, 0), (2.42, 0)]
    fascia(giro(dav[::-1], 1), ZS)
    fascia(giro(dav[::-1], -1), ZS)
    pavimento(TZ, [(-FX, -FD), (FX, -FD), (FX, 0), (-FX, 0)], 10.25)
    pavimento(TZ, [(-MX, -RD), (MX, -RD), (MX, -FD), (-MX, -FD)], 10.15)
    # torretta del camino sull'angolo di dietro
    x, d = 8.55, -FD + 0.35
    q = [(x - 0.42, d - 0.42), (x + 0.42, d - 0.42), (x + 0.42, d + 0.42), (x - 0.42, d + 0.42)]
    box(MU, x - 0.42, x + 0.42, 10.2, 12.25, d - 0.42, d + 0.42)
    box(SC, x - 0.50, x + 0.50, 12.10, 12.32, d - 0.50, d + 0.50)
    for a in (-1, 1):
        box(BU, x - 0.12, x + 0.12, 11.25, 11.75, *sorted((d + a * 0.40, d + a * 0.43)))
        for b in (-1, 1):
            box(SC, *sorted((x + a * 0.50, x + a * 0.18)), 12.32, 12.78, *sorted((d + b * 0.50, d + b * 0.18)))


# ---- ali di dietro -------------------------------------------------------------------------------------------------------------------------------------------
def dietro():
    n = parete((RS_, -RA), (-RS_, -RA))
    m = n / 2
    k = 10
    garage = [(m - 1.55, -0.05), (m + 1.55, -0.05), (m + 1.55, 2.15)] + [(m + 1.55 * math.cos(math.pi * j / k), 2.15 + 0.72 * math.sin(math.pi * j / k)) for j in range(1, k)] + [(m - 1.55, 2.15)]
    muro(BZ, rett(0, n, -0.4, ZT), [(garage, 0.30, PE)] + [(vano(m + q * 6.55, 0.62, -0.05, 2.0, 0.85), 0.32, BI) for q in (-1, 1)], sp=BI)
    for j in range(-3, 4):
        box(PE, m + 0.44 * j - 0.03, m + 0.44 * j + 0.03, 0.0, 2.6, -0.29, -0.25)
    for q in (-1, 1):
        quad(VE, m + q * 6.55 - 0.30, m + q * 6.55 + 0.42, 0.0, 2.15, -0.30)
        for a in (-0.32, 0.03, 0.42):
            box(FE, m + q * 6.55 + a - 0.03, m + q * 6.55 + a + 0.03, 0.0, 2.2, -0.31, -0.24)
        ghiera(MU, gotico(m + q * 6.55, 0.62, 2.0, 0.85, 6), [(0.0, -0.02), (0.0, 0.03), (0.30, 0.03), (0.30, -0.02)])
        box(PI, m + q * 4.1 - 0.9, m + q * 4.1 + 0.9, 0.36, 0.46, 0.02, 0.50)          # panche di pietra
        for a in (-0.65, 0.65):
            box(BZ, m + q * 4.1 + a - 0.14, m + q * 4.1 + a + 0.14, -0.05, 0.36, 0.05, 0.42)
        lathe(FE, m + q * 1.88, 0.26, 2.45, [(0, 0.03), (0.05, 0.08), (0.36, 0.13), (0.46, 0.04)], seg=6)
        tube(FE, (m + q * 1.88, 2.95, 0.0), (m + q * 1.88, 2.90, 0.26), 0.02, seg=4)
    for s in (-1, 1):
        n, u = lato((RX, -RB), (RS_, -RB), s)              # parte che sporge
        c = u(n / 2)
        muro(BZ, rett(0, n, -0.4, ZT), [(rett(c - 0.66, c + 0.66, -0.05, 2.55), 0.30, BI)], sp=BI)
        quad(BU, c - 0.05, c + 0.58, 0.0, 2.05, -0.285)
        muro(MU, rett(0, n, ZT, ZC + 0.6), [portafinestra(c), finestrina(u(0.75), 6.55, 7.35, 0.20, 0.34), finestrina(c, 7.95, 8.45, 0.16, 0.28)], sp=PI)
        balcone_dietro(0.05, n - 0.05, [0.17, n / 2 - 1.12, n / 2 + 1.12, n - 0.17], 1.10)
        n, u = lato((RS_, -RB), (RS_, -RA), s)
        muro(BZ, rett(0, n, -0.4, ZT))
        muro(MU, rett(0, n, ZT, ZC + 0.6))
        n, u = lato((RS_, -RA), (RI, -RA), s)
        muro(MU, rett(0, n, ZT, ZC + 0.6), [bifora(u(RS_ - 6.15), True), finestrina(u(RS_ - 2.80), 8.15, 8.72), finestrina(u(RS_ - 6.15), 8.42, 8.86, 0.18, 0.30), (rett(u(RS_ - 3.15) - 0.26, u(RS_ - 3.15) + 0.26, 4.95, 5.85), 0.10, VE)], sp=PI)
        for a, b, z0, z1 in ((-0.32, -0.26, 4.89, 5.91), (0.26, 0.32, 4.89, 5.91), (-0.26, 0.26, 5.85, 5.91), (-0.26, 0.26, 4.89, 4.95)):
            box(PE, u(RS_ - 3.15) + a, u(RS_ - 3.15) + b, z0, z1, -0.02, 0.03)
        n, u = lato((RX, -RD), (RX, -RB), s)
        muro(MU, rett(0, n, ZP, ZC + 0.6))
        n, u = lato((RI, -RA), (RI, -20.3), s)             # rientro bianco
        muro(BI, rett(0, n, ZP, 8.4))
        muro(MU, rett(0, n, 8.4, ZC + 0.6))
        fronte()
        coronamento(giro([(MX, -RD), (RX, -RD), (RX, -RB), (RS_, -RB), (RS_, -RA), (RI, -RA), (RI, -20.9)], s), [0, 1, 1, 1, -1, 1, 0] if s > 0 else [0, 1, -1, 1, 1, 1, 0], mp=1.12, mw=0.66)
        fascia(giro([(RX, -WB), (RX, -RB), (RS_, -RB), (RS_, -RA), (RI, -RA)], s), ZS)
        cordone(giro([(RX, -WB - 0.4), (RX, -RB), (RS_, -RB), (RS_, -RA), (0.0, -RA)], s))
        pavimento(TZ, giro([(RI, -RA), (RX, -RA), (RX, -RD), (RI, -RD)], s), 10.2)
        pavimento(TZ, giro([(RS_, -RB), (RX, -RB), (RX, -RA), (RS_, -RA)], s), 10.2)
    # fondo del rientro, muro pensile sugli archetti
    n = parete((RI, -20.3), (-RI, -20.3))
    muro(BI, rett(0, n, ZP, 8.4), [(vano(n / 2, 0.78, ZP, 5.35, 0.85), 0.15, VE)], sp=PE)
    ghiera(PE, gotico(n / 2, 0.78, 5.35, 0.85), [(0.0, -0.15), (0.0, 0.05), (0.12, 0.05), (0.12, -0.05)])
    for q in (-1, 1):
        box(PE, *sorted((n / 2 + q * 0.78, n / 2 + q * 0.90)), ZP, 5.36, -0.15, 0.05)
    for a in (-0.04, -0.62, 0.54):
        box(PE, n / 2 + a, n / 2 + a + 0.08, ZP, 5.4, -0.15, -0.08)
    box(PE, n / 2 - 0.78, n / 2 + 0.78, 5.30, 5.40, -0.15, -0.08)
    fronte()
    pavimento(TZ, [(-RI, -RA), (RI, -RA), (RI, -20.2), (-RI, -20.2)], ZP)
    n = parete((RI, -20.9), (-RI, -20.9))
    for k in range(6):
        archetto(n * k / 6, n * (k + 1) / 6, 7.55, 0.62, 0.24)
    kit.add(SC, [P(x, 8.15, d) for x, d in ((0, -0.6), (n, -0.6), (n, 0.24), (0, 0.24))], [[0, 1, 2, 3][::-1]])
    muro(MU, rett(0, n, 8.15, 11.6), [finestrina(n / 2, 8.95, 9.75, 0.27, 0.40)], 0.24, sp=PI)
    for j in range(22):
        c = n * (j + 0.5) / 22
        kit.add(SC, [P(c + e, q, 0.24 + (0.05 if e == 0 else 0)) for q in (8.22, 8.52) for e in (-0.045, 0, 0.045)], [[0, 1, 4, 3], [1, 2, 5, 4]])
    balcone_dietro_mezzo()
    # torretta di mezzo, dietro i tetti, coi merli a coda di rondine
    q = [(3.25, -16.2), (3.25, -20.9), (-3.25, -20.9), (-3.25, -16.2), (3.25, -16.2)]
    fronte()
    for a, b in zip(q, q[1:]):
        n = parete(a, b)
        muro(MU, rett(0, n, 10.0, 12.05), (), 0.24 if a[1] == b[1] and a[1] < -20 else 0.0)
        k = round(n / 0.72)
        for j in range(k):
            box(PI, n * (j + 0.5) / k - 0.09, n * (j + 0.5) / k + 0.09, 11.45, 11.80, 0.0, 0.34)
        k = 5 if n > 5 else 4
        for j in range(k):
            merlo_coda(n * (j + 0.5) / k, 12.40, 0.80, 0.62, -0.02, 0.34)
    fronte()
    corsa(SC, [(3.25, -18.0)] + q[1:4] + [(3.25, -16.2), (3.25, -17.99)], [(0.0, 11.78), (0.34, 11.80), (0.34, 12.30), (0.38, 12.32), (0.38, 12.40)], -0.10)
    pavimento(TZ, [(-3.2, -20.8), (3.2, -20.8), (3.2, -16.3), (-3.2, -16.3)], 12.0)


def balcone_dietro_mezzo():
    n = parete((3.55, -RA), (-3.55, -RA))
    balcone_dietro(0.0, n, [0.14, 1.12, n - 1.12, n - 0.14], 1.20)


# ---- corpi di fianco col passaggio carrabile e portico --------------------------------------------------------------------------------------------------------------
def crociera(x0, x1, d0, d1, zs, alto, n=8):
    """volta a crociera vista da sotto."""
    f = lambda t: math.sqrt(max(0.0, 1 - abs(2 * t - 1) ** 1.7))
    v = [P(x0 + (x1 - x0) * i / n, zs + alto * max(f(i / n), f(j / n)), d0 + (d1 - d0) * j / n) for j in range(n + 1) for i in range(n + 1)]
    kit.add(MU, v, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)])


def fianchi():
    for s in (-1, 1):
        z1 = 7.56                                          # piede degli archetti, più basso del corpo grande
        sp = 0.50
        arco = lambda c, a=1.62, zs=1.00, r=2.02: [(vano(c, a, -0.10, zs, r, 8), None)]
        n, u = lato((RX, -WA), (WX, -WA), s)               # muro a tramontana: arco del passaggio, sopra balconcino coi quadrifogli
        c = u(3.05)
        solido(BZ, rett(0, n, -0.4, ZT), arco(c), -sp, 0.0)
        ghiera(AR, gotico(c, 1.62, 1.00, 2.02, 8), [(0.0, -0.02), (0.0, 0.03), (0.20, 0.03), (0.20, -0.02)])
        muro(MU, rett(0, n, ZT, z1 + 0.6), [portafinestra(c)], sp=PI)
        fronte()
        n, u = lato((WX, -WA), (WX, -WB), s)
        c = n / 2
        solido(BZ, rett(0, n, -0.4, ZT), arco(c, 1.40, 1.05, 1.85), -sp, 0.0)
        muro(MU, rett(0, n, ZT, z1 + 0.6), [finestrina(u(2.2), 4.5, 5.55, 0.30, 0.40), finestrina(u(4.4), 4.5, 5.55, 0.30, 0.40)], sp=PI)
        n, u = lato((WX, -WB), (RX, -WB), s)
        muro(MU, rett(0, n, ZP, z1 + 0.6), [portafinestra(u(2.6))], sp=PI)
        # portico
        n, u = lato((WX, -WB), (WX, -WC), s)
        solido(BZ, rett(0, n, -0.4, ZT), arco(u(3.55), 1.50), -sp, 0.0)
        n, u = lato((WX, -WC), (12.9, -WC), s)
        solido(BZ, rett(0, n, -0.4, ZT), arco(n / 2, 1.50), -sp, 0.0)
        n, u = lato((12.9, -WC), (12.9, -RB + 0.3), s)
        c = u(2.75)
        solido(BZ, rett(0, n, -0.4, ZT), arco(c, 1.50), -sp, 0.0)
        ghiera(AR, gotico(c, 1.50, 1.00, 2.02, 8), [(0.0, -0.02), (0.0, 0.03), (0.20, 0.03), (0.20, -0.02)])
        n, u = lato((RX, -WB - 0.4), (WX - 0.4, -WB - 0.4), s)     # arco fra passaggio e portico
        solido(BZ, rett(0, n, -0.4, ZT), [(vano(u(3.05), 1.80, -0.10, 1.00, 2.02, 8), None)], -0.6, 0.0)
        fronte()
        x0, x1 = sorted((s * 13.10, s * (WX - 0.45)))
        crociera(x0, x1, -WB + 0.2, -WA - 0.45, 1.45, 1.70)
        crociera(x0, x1, -WC + 0.45, -WB - 0.95, 1.45, 1.70)
        box(BZ, *sorted((s * (RX - 0.1), s * 13.15)), -0.4, ZT - 0.02, -RB - 0.4, -WA - 0.05)
        pavimento(TZ, giro([(12.9, -WC), (WX, -WC), (WX, -WB), (12.9, -WB)], s), ZP)
        cordone(giro([(RX, -WA), (WX, -WA), (WX, -WC), (12.9, -WC), (12.9, -RB)], s))
        fascia(giro([(RX, -WA), (WX, -WA), (WX, -WB), (13.0, -WB)], s), ZS)
        coronamento(giro([(RX, -WA), (WX, -WA), (WX, -WB), (RX, -WB)], s), [0, 1, 1, 0], z1, scala=0.94, mp=1.12, mw=0.64)
        pavimento(TZ, giro([(RX, -WB), (WX, -WB), (WX, -WA), (RX, -WA)], s), z1 + 0.95)
        n, u = lato((RX, -WA), (WX, -WA), s)
        c = u(3.05)
        box(PI, c - 1.25, c + 1.25, ZP - 0.18, ZP, 0.0, 0.62)
        for q in (-1.05, -0.35, 0.35, 1.05):
            mensolone(c + q, ZP - 0.18, 0.55, 0.55, 0.16)
        traforata(c - 1.22, c + 1.22, ZP, ZP + 0.92, 5, 0.48, 0.58)
        for q in (-1.17, 1.17):
            box(TB, c + q - 0.05, c + q + 0.05, ZP, ZP + 0.92, 0.0, 0.50)
        fronte()
        g = giro([(WX - 0.16, -WB), (WX - 0.16, -WC + 0.16), (13.06, -WC + 0.16), (13.06, -RB - 1.1)], s)
        for a, b in zip(g, g[1:]):
            n = math.dist(a, b)                            # parapetto pieno con le fessure fra i balaustri piatti
            parete(a, b)
            k = round(n / 0.34)
            box(MU, 0, n, ZP, ZP + 0.16, -0.12, 0.14)
            box(PI, -0.1, n + 0.1, ZP + 0.80, ZP + 0.96, -0.16, 0.19)
            for j in range(k):
                x = n * (j + 0.5) / k
                prism(MU, [(x - 0.12, ZP + 0.16), (x + 0.12, ZP + 0.16), (x + 0.08, ZP + 0.48), (x + 0.12, ZP + 0.80), (x - 0.12, ZP + 0.80), (x - 0.08, ZP + 0.48)], -0.06, 0.08)
            lontana(MU, rett(0, n, ZP, ZP + 0.96), -0.12, 0.14)
            fronte()
    # telo verde sul portico a ponente
    x0, x1, d0, d1 = 13.25, 18.35, -WC + 0.35, -WB - 0.05
    pr = [(x0, 5.95), (x0 + 0.35, 6.25), (x0 + 0.9, 6.42), (x1 - 0.9, 6.42), (x1 - 0.35, 6.25), (x1, 5.95)]
    m = len(pr)
    for dz, inv in ((0.0, 0), (-0.03, 1)):
        kit.add(CA, [P(x, z + dz, d) for d in (d0, d1) for x, z in pr], [[k, k + 1, m + k + 1, m + k][::-1 if inv else 1] for k in range(m - 1)])
    for d in (d0, (d0 + d1) / 2, d1):
        for x in (x0, x1):
            tube(FE, (x, ZP, d), (x, 5.95, d), 0.035, seg=5)
        for a, b in zip(pr, pr[1:]):
            tube(FE, (a[0], a[1] - 0.05, d), (b[0], b[1] - 0.05, d), 0.028, seg=4)
    # gabbia di ferro per i rampicanti davanti al corpo a ponente
    c, r = (WX + 1.9, -WA + 2.2), 2.6
    n = 8
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        p = [(c[0] + r * q * math.cos(a), z, c[1] + r * q * math.sin(a)) for q, z in ((1.0, 0.0), (1.0, 3.6), (0.90, 4.9), (0.62, 6.1), (0.28, 6.85), (0.0, 7.1))]
        for a_, b_ in zip(p, p[1:]):
            tube(FE, a_, b_, 0.035, seg=4)
        e = 2 * math.pi * (k + 1.5) / n
        q = [(c[0] + r * math.cos(t), z, c[1] + r * math.sin(t)) for t, z in ((a, 3.6), ((3 * a + e) / 4, 4.35), ((a + e) / 2, 4.75), ((a + 3 * e) / 4, 4.35), (e, 3.6))]
        for a_, b_ in zip(q, q[1:]):
            tube(FE, a_, b_, 0.025, seg=3)


# ---- piazzale, scale, statua --------------------------------------------------------------------------------------------------------------------------------
def quota(x, d):
    """il piazzale sale dalla strada alla scala e ricade verso il piede del muro e verso i fianchi."""
    m = lambda t: max(0.0, min(1.0, t))
    t = m((abs(x) - 5.0) / 9.0)
    return PZ * min(m((d - 0.2) / 6.5), m((19.5 - d) / 8.8)) * (1 - t * t * (3 - 2 * t))


N1, N2 = 4, 10                                             # gradini bassi e gradini di ogni rampa
XI, XE = 1.50, 4.00                                        # blocchi di fianco alla scala
DP, DR, DB = 3.45, 6.65, 9.0                               # orlo del ripiano, piede delle rampe, fronte dei blocchi


def ciuffo(x, d, z, r, h, seme, foglie_=30):
    """pianta in vaso o cespuglio: un cuore scuro e foglie larghe che escono da tutte le parti."""
    rnd = random.Random(seme)
    cespuglio(FO, x, d, z, r * 0.74, h * 0.82, seme)
    for k in range(foglie_):
        a, e = 2.4 * k + rnd.uniform(-0.3, 0.3), math.asin(0.05 + 0.93 * (k + 0.5) / foglie_)
        c, s, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
        l, w = rnd.uniform(0.38, 0.62) * r, rnd.uniform(0.13, 0.20) * r
        o = (x + 0.62 * r * ce * c, z + h * 0.40 + 0.38 * h * se, d + 0.62 * r * ce * s)
        g = (o[0] + l * c * (ce + 0.25), o[1] + l * (0.75 * se + 0.10) * h / r * 0.8, o[2] + l * s * (ce + 0.25))
        m = [(o[i] + g[i]) / 2 for i in range(3)]
        v = [P(*o), P(m[0] - s * w, m[1] + 0.03, m[2] + c * w), P(*g), P(m[0] + s * w, m[1] + 0.03, m[2] - c * w)]
        kit.add(FO, v + v, [[0, 1, 2, 3], [7, 6, 5, 4]])


def vaso(x, d, z, k=1.0, mat=CT, verde=True):
    lathe(mat, x, d, z, [(0.0, 0.17), (0.05, 0.19), (0.20, 0.30), (0.36, 0.33), (0.46, 0.27), (0.50, 0.33), (0.55, 0.34), (0.55, 0.26)], k, seg=10)
    if verde:
        ciuffo(x, d, z + 0.40 * k, 0.44 * k, 0.72 * k, int(x * 31 + d * 7 + z * 13), 26)


def palmetta(x, d, z, alto, n, lung=1.5):
    lathe(TC, x, d, z, [(0.0, 0.19), (alto * 0.8, 0.15), (alto, 0.12), (alto + 0.08, 0.03)], seg=7)
    for i in range(n):
        a = 2 * math.pi * (i + caso.uniform(-0.2, 0.2)) / n
        l, su, v, m = lung * caso.uniform(0.85, 1.15), caso.uniform(0.35, 1.2), [], 5
        c, s = math.cos(a), math.sin(a)
        for k in range(m + 1):
            t = k / m
            r, q = l * t, z + alto + (su * 1.5 * t - (su + 0.75) * 1.25 * t * t) * l / 2
            w = l * (0.10 * math.sin(math.pi * min(1.0, 0.12 + t * 0.95)) + 0.008)
            v += [P(x + c * r - s * w, q - w * 0.55, d + s * r + c * w), P(x + c * r, q, d + s * r), P(x + c * r + s * w, q - w * 0.55, d + s * r - c * w), P(x + c * r, q - 0.03, d + s * r)]
        kit.add(FO, v, [[4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j] for k in range(m) for j in range(4)] + [[3, 2, 1, 0], [4 * m + j for j in range(4)]])


def scale(D):
    fronte()
    h = (FORE - PZ) / N1
    for k in range(N1):                                    # gradini larghi, il primo con le testate per i vasi
        w = 2.55 if k == 0 else 2.05 - 0.10 * (k - 1)
        lastra(GR, [(-w, 8.2), (w, 8.2), (w, DB + 1.05 - 0.34 * k), (-w, DB + 1.05 - 0.34 * k)], PZ - 0.35, PZ + h * (k + 1))
        pavimento(PD, [(-w, 8.2), (w, 8.2), (w, DB + 1.05 - 0.34 * k), (-w, DB + 1.05 - 0.34 * k)], PZ + h * (k + 1) + 0.003)
    pavimento(PD, [(-XI, DP + 0.55), (XI, DP + 0.55), (XI, DB + 0.05), (-XI, DB + 0.05)], FORE + 0.004)
    # ripiano alto davanti alla loggia, muro di sassi con la grotta
    lastra(RO, [(-XE, 0.05), (XE, 0.05), (XE, DP), (XI, DP), (XI, DP + 0.55), (-XI, DP + 0.55), (-XI, DP), (-XE, DP)], -0.2, ZP - 0.10)
    lastra(GR, [(-XE - 0.05, 0.05), (XE + 0.05, 0.05), (XE + 0.05, DP), (XI + 0.02, DP), (XI + 0.02, DP + 0.62), (-XI - 0.02, DP + 0.62), (-XI - 0.02, DP), (-XE - 0.05, DP)], ZP - 0.10, ZP)
    g = vano(0, 0.40, FORE, FORE + 0.55, 0.62, 6)
    kit.add(BU, [P(x, z, DP + 0.565) for x, z in g], [list(range(len(g)))])
    for k, (x, z) in enumerate(g[1:] + [g[0]]):            # sassi attorno alla grotta
        ball(RO, x * 1.18, z + 0.05, DP + 0.56, 0.11 + 0.03 * (k % 3), 6)
    balaustrini((-XI + 0.02, DP + 0.45), (XI - 0.02, DP + 0.45), ZP, ZP, 0.98, 0.22)
    hr = (ZP - FORE) / N2
    for s in (-1, 1):
        xa, xb = sorted((s * XI, s * XE))
        for k in range(N2):
            p = (DR - DP) / N2
            lastra(GR, [(xa + 0.10, DP - 0.02), (xb - 0.10, DP - 0.02), (xb - 0.10, DR - p * k), (xa + 0.10, DR - p * k)], FORE - 0.2, FORE + hr * (k + 1))
            pavimento(PD, [(xa + 0.14, DR - p * (k + 1) - 0.01), (xb - 0.14, DR - p * (k + 1) - 0.01), (xb - 0.14, DR - p * k), (xa + 0.14, DR - p * k)], FORE + hr * (k + 1) + 0.003)
        lastra(RO, [(xa, DR - 0.05), (xb, DR - 0.05), (xb, DB), (xa, DB)], -0.2, FORE)
        lastra(TZ, [(xa, DR), (xb, DR), (xb, DB + 0.03), (xa, DB + 0.03)], FORE, FORE + 0.004)
        for x in (s * XI, s * XE):                         # guance delle rampe: base di sassi, balaustri che salgono, copertina di sassi bianchi
            x0, x1 = (x - 0.14, x + 0.14)
            pr = [(DR + 0.05, -0.2), (DR + 0.05, FORE + 0.02), (DP, ZP + 0.02), (DP, -0.2)]
            wedge(RO, x0, x1, pr)
            balaustrini((x, DP), (x, DR + 0.05), ZP, FORE, 1.00, 0.24, (1, 0))
            n = 13
            for k in range(n):
                t0, t1 = k / n, (k + 0.94) / n
                z = lambda t: ZP + (FORE - ZP) * t + 1.0
                e = caso.uniform(0.0, 0.05)
                q = [(DP + (DR + 0.05 - DP) * t, z(t)) for t in (t0, t1)]
                wedge(PD, x - 0.19 - e, x + 0.19 + caso.uniform(0, 0.05), [(q[0][0], q[0][1]), (q[1][0], q[1][1]), (q[1][0], q[1][1] + 0.09 + e), (q[0][0], q[0][1] + 0.09 + caso.uniform(0, 0.05))])
        # balaustrata del blocco: sul davanti e di fuori, con la porticina verso il piazzaletto
        balaustrini((s * (XI + 0.18), DB - 0.18), (s * (XE - 0.18), DB - 0.18), FORE, FORE, 1.02, 0.23, (0, 0))
        balaustrini((s * (XE - 0.02), DR + 0.2), (s * (XE - 0.02), DB - 0.3), FORE, FORE, 1.02, 0.24, (0, 0))
        for x, d in ((XI + 0.02, DB - 0.18), (XE - 0.02, DB - 0.18), (XI + 0.02, DR + 0.16), (XE - 0.02, DR + 0.16)):
            box(PI, s * x - 0.24, s * x + 0.24, FORE - 0.05, FORE + 1.14, d - 0.24, d + 0.24)
            box(PI, s * x - 0.30, s * x + 0.30, FORE + 1.14, FORE + 1.27, d - 0.30, d + 0.30)
        vaso(s * (XI + 0.02), DB - 0.18, FORE + 1.27, 1.05)
        vaso(s * (XE - 0.02), DB - 0.18, FORE + 1.27, 1.05, BI)
        vaso(s * (XE - 0.02), DR + 0.16, FORE + 1.27, 1.0)
        vaso(s * 2.30, DB + 0.78, PZ + h, 1.05, BI)
        vaso(s * 3.6, 0.55, ZP, 1.15)
        vaso(s * 4.55, DB + 0.15, quota(4.55, DB), 1.3)
        for d in (0.10, DP):
            box(PI, s * (XE - 0.02) - 0.16, s * (XE - 0.02) + 0.16, ZP, ZP + 1.05, d, d + 0.3)
        if s > 0:
            balaustrini((s * (XE - 0.02), 0.2), (s * (XE - 0.02), DP), ZP, ZP, 1.0, 0.25, (0, 0))
    # statua
    d = 7.0
    for a, z0, z1 in ((0.72, FORE, FORE + 0.13), (0.44, FORE + 0.13, FORE + 0.30), (0.34, FORE + 0.30, FORE + 0.42), (0.27, FORE + 0.42, FORE + 0.80), (0.32, FORE + 0.80, FORE + 0.88)):
        box(GR if z1 < FORE + 0.2 else PI, -a, a, z0, z1, d - a * 0.9, d + a * 0.9)
    scultura.posa(BI, D["statua"], 0, FORE + 0.88, d, 0.88)
    for s in (-1, 1):
        lathe(CT, s * 0.95, 5.0, FORE, [(0, 0.16), (0.30, 0.22), (0.36, 0.25), (0.40, 0.25)], seg=8)
        ciuffo(s * 0.95, 5.0, FORE + 0.33, 0.30, 0.55, 90 + s, 20)
        palmetta(s * 1.85, -1.0, ZP + 0.35, 0.35, 11, 0.9)
        lathe(CT, s * 1.85, -1.0, ZP, [(0, 0.18), (0.32, 0.25), (0.40, 0.28), (0.40, 0.20)], seg=9)
    # rampa con la ringhiera verde a levante
    p = [(-8.7, 8.2), (-11.6, 3.1), (-XE - 0.05, 1.55)]
    z = [quota(*p[0]) + 0.02, 2.05, ZP]
    w = 0.65
    for (a, za), (b, zb) in zip(zip(p, z), zip(p[1:], z[1:])):
        n = math.dist(a, b)
        u, o = ((b[0] - a[0]) / n, (b[1] - a[1]) / n), None
        o = (-u[1], u[0])
        q = lambda t, k, zz: P(a[0] + u[0] * t + o[0] * k, za + (zb - za) * t / n + zz, a[1] + u[1] * t + o[1] * k)
        v = [q(t, k, zz) for t in (0, n) for k, zz in ((-w, 0), (w, 0))] + [P(a[0] + u[0] * t + o[0] * k, -0.1, a[1] + u[1] * t + o[1] * k) for t in (0, n) for k in (-w, w)]
        kit.add(CA, v[:4], [[0, 1, 3, 2]])
        kit.add(RO, v, [[0, 2, 6, 4], [1, 3, 7, 5], [0, 1, 5, 4], [2, 3, 7, 6]])
        scultura.lontano(RO, v, [[0, 2, 6, 4], [5, 7, 3, 1]])
        r = lambda t, k, zz: (a[0] + u[0] * t + o[0] * k, za + (zb - za) * t / n + zz, a[1] + u[1] * t + o[1] * k)
        for k in (-w + 0.04, w - 0.04):
            for zz in (0.12, 0.95):
                tube(FE, r(0, k, zz), r(n, k, zz), 0.022, seg=4)
            m = round(n / 0.16)
            for j in range(m + 1):
                g_ = j % 8 == 0
                tube(FE, r(n * j / m, k, 0.0 if g_ else 0.12), r(n * j / m, k, 1.0 if g_ else 0.95), 0.022 if g_ else 0.010, seg=3)
    lastra(CA, [(p[1][0] + 0.75 * math.cos(t), p[1][1] + 0.75 * math.sin(t)) for t in (2 * math.pi * k / 10 for k in range(10))], 1.95, z[1] + 0.005)
    lastra(RO, [(p[1][0] + 0.70 * math.cos(t), p[1][1] + 0.70 * math.sin(t)) for t in (2 * math.pi * k / 10 for k in range(10))], -0.2, 1.96)


def suolo():
    """piazzale di pietra con le fasce di mattoni, viale a ponente, cortile dietro."""
    fronte()
    xs, ds = [-16 + 32 * k / 24 for k in range(25)], [0.2 + 19.4 * k / 15 for k in range(16)]
    v = [P(x, quota(x, d) + 0.03, d) for d in ds for x in xs]
    n = len(xs)
    kit.add(PA, v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i][::-1] for j in range(len(ds) - 1) for i in range(n - 1)])
    pavimento(PA, [(-12.8, -36.0), (18.6, -36.0), (18.6, -WC), (12.9, -WC), (12.9, -RB), (RS_, -RB), (RS_, -RA), (-RS_, -RA), (-RS_, -RB), (-12.8, -RB)], 0.03)
    pavimento(PA, [(13.2, -WC), (18.2, -WC), (18.2, 0.2), (13.2, 0.2)], 0.04)
    pavimento(PA, [(-18.2, -WC), (-13.2, -WC), (-13.2, -WA + 0.2), (-18.2, -WA + 0.2)], 0.04)

    def fascia_(a, b, w=0.16):
        n_ = math.dist(a, b)
        u = ((b[0] - a[0]) / n_, (b[1] - a[1]) / n_)
        m = max(1, round(n_ / 1.3))
        for k in range(m):
            q = [(a[0] + u[0] * n_ * t / m - u[1] * o, a[1] + u[1] * n_ * t / m + u[0] * o) for t, o in ((k, -w), (k + 1, -w), (k + 1, w), (k, w))]
            pavimento(FA, q, lambda x, d: (quota(x, d) if d > 0 else 0.0) + 0.045)
    for a, b in (((-2.2, 19.5), (-5.6, 9.6)), ((2.2, 19.5), (5.6, 9.6)), ((-5.6, 9.6), (-15.5, 6.0)), ((5.6, 9.6), (15.5, 6.0)), ((-8.0, 14.0), (8.0, 14.0)),
                 ((-12.5, -30.0), (12.6, -30.0)), ((0, -25.5), (0, -36.0)), ((-8.0, -25.0), (-8.0, -36.0)), ((8.0, -25.0), (8.0, -36.0))):
        fascia_(a, b)


def recinto():
    """muro sulla strada coi merli a orecchie, i pilastri del cancello col tettuccio e gli archetti."""
    fronte()
    for a, b in (((-26.3, 17.8), (-3.55, MURO_D)), ((4.45, MURO_D), (31.8, 19.5))):
        n = parete(a, b)
        box(MU, 0, n, -0.2, 1.25, -0.17, 0.17)
        box(PI, 0, n, 1.25, 1.33, -0.22, 0.22)
        k = round(n / 1.30)
        for j in range(k):
            x = n * (j + 0.5) / k
            q = [(x - 0.38, 1.33), (x + 0.38, 1.33), (x + 0.38, 1.72)] + [(x + 0.19 + 0.19 * math.cos(t), 1.72 + 0.17 * math.sin(t)) for t in (0.6, 1.2, 1.9, 2.6)] + [(x, 1.74)] + [
                (x - 0.19 + 0.19 * math.cos(t), 1.72 + 0.17 * math.sin(t)) for t in (0.55, 1.25, 1.95, 2.55)] + [(x - 0.38, 1.72)]
            prism(MU, q, -0.15, 0.15)
            lontana(MU, rett(x - 0.38, x + 0.38, 1.33, 1.86), -0.15, 0.15)
    fronte()
    for s, x in ((-1, -2.70), (1, 3.60)):
        w, d = 0.70, MURO_D
        box(MU, x - w, x + w, -0.2, 1.78, d - w, d + w)
        box(PI, x - w - 0.06, x + w + 0.06, -0.2, 0.30, d - w - 0.06, d + w + 0.06)
        for a, b in (((x - w, d + w), (x + w, d + w)), ((x + w, d + w), (x + w, d - w)), ((x + w, d - w), (x - w, d - w)), ((x - w, d - w), (x - w, d + w))):
            parete(a, b)
            for k in range(5):
                archetto(-0.09 + 1.58 * k / 5, -0.09 + 1.58 * (k + 1) / 5, 1.50, 0.30, 0.09)
        fronte()
        box(PI, x - w - 0.12, x + w + 0.12, 1.80, 1.96, d - w - 0.12, d + w + 0.12)
        c = w + 0.12
        kit.add(PI, [P(x - c, 1.96, d - c), P(x + c, 1.96, d - c), P(x + c, 1.96, d + c), P(x - c, 1.96, d + c), P(x, 2.32, d)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
        # anta di ferro aperta verso l'interno
        q = x - s * (w + 0.06)
        for z in (0.12, 0.95, 1.75):
            tube(FE, (q, z, d - 0.4), (q, z, d - 2.75), 0.022, seg=4)
        for k in range(17):
            tube(FE, (q, 0.10, d - 0.4 - 2.35 * k / 16), (q, 1.95 if k % 16 else 2.0, d - 0.4 - 2.35 * k / 16), 0.012 if k % 16 else 0.035, seg=3)


def verde():
    fronte()
    rnd = random.Random(7)
    for x0, x1, d, n in ((-15.0, -7.0, 11.8, 6), (6.6, 15.4, 11.9, 6), (-24.0, -17.0, 14.0, 5), (20.0, 29.0, 15.0, 6), (5.2, 8.0, 7.0, 3), (20.5, 23.5, -9.0, 4)):
        for k in range(n):
            x, e = x0 + (x1 - x0) * (k + rnd.uniform(0.2, 0.8)) / n, d + rnd.uniform(-0.9, 0.9)
            ciuffo(x, e, max(0.0, quota(x, e)) - 0.05 if e > 0 else -0.05, rnd.uniform(0.65, 1.05), rnd.uniform(0.8, 1.6), 300 + k + int(x * 3), 34)
    for x, d, h, r in ((-19.5, 7.0, 6.8, 3.0), (22.5, 6.0, 7.4, 3.2), (-22.5, -8.0, 7.0, 3.1), (23.8, -26.5, 8.2, 3.4), (-23.0, -27.0, 7.6, 3.2)):      # pini del parco
        tube(TC, (x, -0.2, d), (x + 0.25, h * 0.55, d + 0.15), 0.26, 0.20, 7)
        tube(TC, (x + 0.25, h * 0.55, d + 0.15), (x + 0.9, h * 0.85, d - 0.3), 0.16, 0.08, 5)
        tube(TC, (x + 0.25, h * 0.55, d + 0.15), (x - 0.7, h * 0.86, d + 0.6), 0.15, 0.08, 5)
        for a, b, z, k in ((0.0, 0.0, 0.90, 0.66), (0.95, -0.4, 0.80, 0.50), (-0.85, 0.6, 0.82, 0.54), (0.15, 1.15, 0.76, 0.46), (-0.1, -1.1, 0.78, 0.48), (0.75, 0.75, 0.70, 0.40), (-0.95, -0.55, 0.70, 0.42)):
            cespuglio(PN, x + a * r * 0.66, d + b * r * 0.66, h * z, r * k, r * k * 0.72, int(x * 5 + z * 100))
    palmetta(20.8, 1.5, -0.1, 5.4, 18, 2.9)
    palmetta(9.4, 10.6, quota(9.4, 10.6), 0.55, 14, 1.9)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        fronte()
        zt = 11.4
        for s in (-1, 1):
            q = lambda a, b: sorted((s * a, s * b))
            box(MU, *q(2.05, FX + 0.1), -0.3, zt, -FD, 0.0)
            box(MU, *q(0, MX), -0.3, 10.6, -RD, -FD + 0.02)
            box(MU, *q(MX - 0.05, FX + 0.05), -0.3, ZP, -RD, -FD)
            box(MU, *q(RI, RX), -0.3, zt, -RA, -RD)
            box(MU, *q(RS_, RX), -0.3, zt, -RB, -RA)
            box(MU, *q(0, 3.55), 2.9, ZP + 0.95, -RA - 1.2, -RA)
            box(MU, *q(RS_, RX), 2.9, ZP + 0.95, -RB - 1.1, -RB)
            box(MU, *q(RX, WX), 2.9, 10.0, -WB, -WA)         # corpo di fianco: sotto si passa
            box(MU, *q(12.9, WX), 2.9, ZP + 0.95, -WC, -WB)
            for a, b, c, d in ((RX, 13.95, -WB - 1.0, -WA), (17.35, WX, -17.5, -WA), (18.1, WX, -18.55, -WA), (18.1, WX, -25.0, -21.45), (18.1, WX, -WC, -28.15), (17.35, WX, -WC, -WC + 0.5),
                               (12.9, 14.15, -WC, -WC + 0.5), (12.9, 13.4, -WC, -28.35), (12.9, 13.4, -25.15, -24.0)):
                box(BZ, *q(a, b), -0.3, 3.0, c, d)
            box(RO, *q(XI, XE), -0.3, FORE, DR, DB)
            for x in (XI, XE):
                wedge(RO, s * x - 0.15, s * x + 0.15, [(DR + 0.4, -0.3), (DR + 0.4, FORE + 1.1), (DR, FORE + 1.1), (DP, ZP + 1.05), (DP, -0.3)])
            box(PI, *q(XI, XE), FORE, FORE + 1.1, DB - 0.35, DB)
            box(PI, *q(XE - 0.2, XE), FORE, FORE + 1.1, DR, DB)
            box(BI, *q(2.05, 2.55), PZ, PZ + 0.9, DB + 0.55, DB + 1.0)
            for k in range(N2):
                p = (DR - DP) / N2
                box(GR, *q(XI, XE), FORE - 0.2, FORE + (ZP - FORE) / N2 * (k + 1), DP - 0.02, DR - p * k)
        box(MU, -2.1, 2.1, -0.3, ZP, -FD, 0.0)
        box(MU, -2.6, 2.6, ZP, zt, -FD, -2.95)
        box(MU, -2.1, 2.1, 8.4, zt, -2.95, 0.0)
        box(MU, -TX, TX, zt - 0.2, 16.5, -TP, 0.0)
        box(MU, -2.7, 2.7, 10.4, 11.5, 0.0, 0.8)
        box(MU, -RI, RI, 2.9, 12.0, -20.9, -RD)
        box(MU, -RI, RI, -0.3, ZP, -RA, -RD)
        box(MU, -3.4, 3.4, 10.4, 13.0, -21.1, -16.1)
        box(RO, -XE - 0.35, XE, -0.3, ZP, -0.01, DP)
        box(RO, -XI, XI, -0.3, ZP, DP, DP + 0.55)
        box(PI, -XI, XI, ZP, ZP + 1.0, DP + 0.35, DP + 0.55)
        box(PI, XE - 0.15, XE, ZP, ZP + 1.0, 0.0, DP)
        h = (FORE - PZ) / N1
        for k in range(N1):
            w = 2.55 if k == 0 else 2.05 - 0.10 * (k - 1)
            box(GR, -w, w, PZ - 0.35, PZ + h * (k + 1), 5.0 if k == N1 - 1 else 8.2, DB + 1.05 - 0.34 * k)
        box(GR, -XI, XI, 1.0, FORE, DP + 0.5, 8.3)
        box(PI, -0.45, 0.45, FORE, FORE + 2.3, 6.6, 7.4)
        xs, ds = [-16 + 32 * k / 12 for k in range(13)], [0.2 + 19.4 * k / 8 for k in range(9)]     # piazzale
        kit.add(PA, [P(x, quota(x, d) + 0.03, d) for d in ds for x in xs], [[j * 13 + i, (j + 1) * 13 + i, (j + 1) * 13 + i + 1, j * 13 + i + 1] for j in range(8) for i in range(12)])
        # rampa a levante
        p = [(-8.7, 8.2), (-11.6, 3.1), (-XE - 0.05, 1.55)]
        z = [quota(*p[0]) + 0.02, 2.05, ZP]
        for (a, za), (b, zb) in zip(zip(p, z), zip(p[1:], z[1:])):
            n = math.dist(a, b)
            u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
            o = (-u[1], u[0])
            v = [P(c[0] + o[0] * k, zz, c[1] + o[1] * k) for c, zz in ((a, za), (b, zb)) for k in (-0.65, 0.65)]
            v += [P(c[0] + o[0] * k, -0.2, c[1] + o[1] * k) for c in (a, b) for k in (-0.65, 0.65)]
            kit.add(CA, v, [[0, 1, 3, 2], [0, 2, 6, 4], [1, 3, 7, 5]])
        box(CA, -12.2, -11.0, -0.2, 2.05, 2.5, 3.7)
        for a, b in (((-26.3, 17.8), (-3.4, MURO_D)), ((4.3, MURO_D), (31.8, 19.5))):
            n = parete(a, b)
            box(MU, 0, n, -0.3, 1.85, -0.2, 0.2)
        fronte()
        for x in (-2.70, 3.60):
            box(MU, x - 0.72, x + 0.72, -0.3, 2.1, MURO_D - 0.72, MURO_D + 0.72)
        for x, d in ((-19.5, 7.0), (22.5, 6.0), (-22.5, -8.0), (23.8, -26.5), (-23.0, -27.0), (20.8, 1.5)):
            tube(TC, (x, -0.3, d), (x + 0.1, 3.4, d), 0.27, seg=5)
    solo_urto(f)


# ---- texture ------------------------------------------------------------------------------------------------------------------------------------------
def conci(seme, colore, corsi, malta, fuga, patina, scuro):
    """filari di carparo consumato: conci di tono diverso, giunti, macchie grigie di licheni e colature."""
    n, rng = 256, np.random.default_rng(seme)
    t = sg.carparo(colore, seme, corsi, malta, 0.0, 0.0)
    t = t * 0.62 + t.mean(2, keepdims=True) * np.array(kit.COLORS[colore]) / np.mean(kit.COLORS[colore]) * 0.38          # toni meno distanti fra loro
    y = np.mgrid[0:n, 0:n][0]
    q = (y * corsi % n) < corsi * fuga
    t = np.where(q[..., None], t * 0.82, t)
    m = np.clip((cb.miste(rng, n, (0.5, 4), (0.4, 16), (0.35, 64)) - 0.10) * 1.8, 0, 1)
    m = (m + np.roll(m, 5, 0) + np.roll(m, 10, 0) + np.roll(m, 16, 0)) / 4 * patina
    return t * (1 - m[..., None]) + np.array(scuro) * m[..., None]


def sassi(seme):
    """muro di pietre irregolari."""
    n, rng = 256, np.random.default_rng(seme)
    k = 90
    c = rng.uniform(0, n, (k, 2))
    y, x = np.mgrid[0:n, 0:n]
    dd = np.stack([np.hypot(np.minimum(abs(x - a), n - abs(x - a)), 1.35 * np.minimum(abs(y - b), n - abs(y - b))) for a, b in c])
    o = np.sort(dd, 0)
    chi = dd.argmin(0)
    t = np.array(kit.COLORS[RO]) * (rng.uniform(0.78, 1.16, k)[chi] + cb.miste(rng, n, (0.05, 16), (0.06, 64)))[..., None]
    return np.where((o[1] - o[0] < 2.6)[..., None], t * 0.62, t)


def lastricato(seme):
    """cemento stampato a lastre rosate."""
    n, rng = 256, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    r = y // 32
    xo = (x + (r % 2) * 32) % n
    c = xo // 64
    t = np.array(kit.COLORS[PA]) * (1 + rng.uniform(-0.06, 0.05, (8, 4))[r, c] + cb.miste(rng, n, (0.05, 4), (0.05, 16), (0.03, 64)))[..., None]
    return np.where(((y % 32 < 1) | (xo % 64 < 1))[..., None], t * 0.80, t)


def righe(colore, passo, scuro, vert=False):
    n = 128
    y, x = np.mgrid[0:n, 0:n]
    k = ((x if vert else y) % passo) / passo
    return np.array(kit.COLORS[colore]) * (scuro + (1.25 - scuro) * k)[..., None]


def salva(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "casarano_pio_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    fronte()
    scultura.collisioni_inizio()(False)
    D = {"statua": scolpisci("casarano_pio_statua", _ritto(((-0.255, 0.98, 0.02), (0.29, 0.98, 0.02)), ((-0.20, 0.80, 0.15), (0.235, 0.80, 0.15)), viso(0.02, 1.535, 0.045, 0.124, 0.10), [
        ("c", (0.02, 1.34, 0.10), (0.02, 0.12, 0.225), 0.030, 0.035)], manto=0), 0.0120, 1500, 1)}
    tot = 0
    for f in (facciata, torre, corpi, dietro, fianchi, suolo, recinto, verde, masse):
        f()
        t = sum(len(q) - 2 for _, fs in kit.parts.values() for q in fs)
        print("   %-10s %6d" % (f.__name__, t - tot))
        tot = t
    fronte()
    scale(D)
    print("   scale      %6d" % (sum(len(q) - 2 for _, fs in kit.parts.values() for q in fs) - tot))
    if bozza:
        print("per pezzo:", {m[4:]: sum(len(q) - 2 for q in f) for m, (v, f) in kit.parts.items()})
    ob = kit.build(ID)
    ob["lod1_min"] = 0.35
    ob["lod1_fermi"] = ",".join((MU, BZ, BI, OC, TZ, PA, PE, VE, BU, TE, CA, TD, GR, PD, FA))
    ob["lod1_via"] = ",".join((FE, LE, TB))
    scultura.lontano_fine(ob, ID + "_lontano")
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.6, raggi=16))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("casarano_pio_", 1902, {k: rumore(v) for k, v in {BI: 0.05, OC: 0.06, VE: 0.12, LE: 0.16, FE: 0.10, FA: 0.12, CT: 0.10, FO: 0.30, PN: 0.34, PD: 0.08, CR: 0.06, TC: 0.16, TD: 0.08, CA: 0.08, RS: 0.05, VR: 0.05,
                                                                                    BL: 0.05, BU: 0.05}.items()})
    img[MU] = salva(MU, conci(1, MU, 13, (0.780, 0.700, 0.570), 1.4, 0.34, (0.430, 0.400, 0.345)))
    img[BZ] = salva(BZ, conci(2, BZ, 10, (0.420, 0.360, 0.280), 3.2, 0.36, (0.375, 0.345, 0.295)))
    img[SC] = salva(SC, cb.pietra(SC, 3, (0.265, 0.250, 0.220), 0.02, 0.02))
    img[PI] = salva(PI, cb.pietra(PI, 4, (0.560, 0.500, 0.400), 0.30, 0.004))
    img[AR] = salva(AR, cb.pietra(AR, 14, (0.470, 0.415, 0.330), 0.16, 0.006))
    img[TB] = salva(TB, cb.pietra(TB, 5, (0.400, 0.370, 0.310), 0.20, 0.004))
    img[GR] = salva(GR, cb.pietra(GR, 6, (0.440, 0.415, 0.365), 0.20, 0.008))
    img[RO] = salva(RO, sassi(7))
    img[PA] = salva(PA, lastricato(8))
    img[PE] = salva(PE, righe(PE, 8, 0.45))
    img[TE] = salva(TE, righe(TE, 16, 0.60, True))
    cb.PV, cb.GU = TZ, TZ
    img[TZ] = salva(TZ, cb.guaina(9))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
