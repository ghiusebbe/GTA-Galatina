"""
Chiesa Madre di Santa Maria della Neve a Cutrofiano: facciata neoclassica di Pietro Micheli (1894) in pietra chiara, fianchi bianchi coi rosoni a stella,
campanile con la lanterna ottagona e la cupolina di maioliche a zig zag, sagrato con la gradinata e la rampa.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/cutrofiano_chiesa_madre.blend --python Modelli/cutrofiano_chiesa_madre.py [-- bozza]
    blender -b Modelli/cutrofiano_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte sulla carta della Regione (Tools/sorgenti/cutrofiano_chiesa_madre/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), d sporgenza dalla facciata verso chi guarda. Le quote z della ricetta partono dal piede
della Carta Tecnica, come nelle misure: la strada sta QS più in basso e main() alza tutto, così nel modello lo zero è la strada.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, lato, prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import GH, contorno_arco, lontana, rett  # noqa: E402
from scultura import _ritto, anello, chiocciola, corsa, curva, lastra, leggera, nastro, posa, scolpisci, solido, su_faccia, tornito, viso  # noqa: E402

ID = "cutrofiano_chiesa_madre"
P_ = "ctcm_"
PF, PN, PT, SB, MO, SC, ST, IN, TT, LE, LF, VE, FE, BZ, GA, BL, LT, BU = (P_ + n for n in (
    "pietra_facciata", "pietra_fianchi", "pietra_torre", "zoccolo", "modanature", "cornice_scura", "sculture", "intonaco", "lastrico", "portoni", "legno_finestra", "vetro",
    "ferro", "bronzo", "gradini", "balaustri", "lettere", "buio"))
MB, MV = P_ + "maiolica_bianca", P_ + "maiolica_verde"
kit.COLORS.update({
    PF: (0.90, 0.83, 0.66), PN: (0.80, 0.755, 0.63), PT: (0.835, 0.785, 0.655), SB: (0.79, 0.715, 0.545), MO: (0.905, 0.84, 0.68), SC: (0.565, 0.505, 0.395), ST: (0.905, 0.845, 0.69),
    IN: (0.925, 0.92, 0.895), TT: (0.79, 0.745, 0.64), LE: (0.075, 0.26, 0.18), LF: (0.42, 0.27, 0.15), VE: (0.15, 0.18, 0.20), FE: (0.14, 0.14, 0.15), BZ: (0.20, 0.21, 0.18),
    GA: (0.74, 0.69, 0.575), BL: (0.87, 0.81, 0.675), LT: (0.76, 0.70, 0.56), BU: (0.09, 0.085, 0.08), MB: (0.86, 0.84, 0.72), MV: (0.18, 0.37, 0.23)})
kit.TILE.update({PF: 3.0, PN: 3.0, PT: 3.0, SB: 2.0, MO: 3.0, SC: 2.0, ST: 1.5, IN: 4.0, TT: 3.0, LE: 1.5, LF: 1.0, VE: 1.0, FE: 1.0, BZ: 1.0, GA: 2.0, BL: 1.5, LT: 1.0, BU: 1.0, MB: 1.0, MV: 1.0})
A, B_ = (-10.3, -8.0), (10.3, -8.0)                        # il punto del luogo sta 8 m dietro la facciata

QS = 0.75                                                  # la strada è 75 cm sotto lo zero delle misure
FONDO = -QS - 0.05
SG = -0.24                                                 # piano del sagrato
XE = 8.97                                                  # mezza facciata
FF = -0.70                                                 # fronte delle navatelle, fin dove risalta la facciata
FV = -1.10                                                 # retro delle volute
MU, MC, LI = -0.15, 0.10, 0.28                             # filo del muro delle ali, di quello di mezzo e delle lesene interne
ZC = 10.67                                                 # cima delle navatelle
NAV, ZN = 4.20, 15.50                                      # mezza navata e la sua cima
SUD = [(10.58, FF), (10.58, -17.64), (10.09, -22.52), (6.45, -35.96), (4.01, -35.69)]
NORD = [(10.62, FF), (10.73, -19.51), (10.80, -22.74), (4.0, -22.74)]          # x al positivo: si specchia
SAGR = [(8.85, -22.6), (8.96, -28.82), (9.87, -28.78), (10.32, -34.15), (5.00, -35.05), (4.0, -35.05), (4.0, -22.6)]
ABSIDE = [(NAV, -28.9), (NAV, -35.0), (2.16, -38.19), (-2.39, -37.96), (-NAV, -35.8), (-NAV, -28.9)]
STRISCE = (1.27, 6.35, 11.40, 16.30, 20.07)                # assi delle fasce di pietra sui fianchi, metri dietro la facciata
ROSONI = (3.95, 8.90, 13.90, 18.85, 23.60)
TX, TD, TH, TS = 5.45, -30.88, 1.89, 0.425                 # campanile: centro, mezzo lato, smusso


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def piano(d):
    """sposta il piano di lavoro a sporgenza d. Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, ux, uy, nx, ny]
    return prima


def spec(s, pl):
    """linea in pianta specchiata a sinistra, sempre percorsa da sinistra a destra di chi la guarda da fuori."""
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def cerchio(x, z, r, n=32):
    return [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def scala_foro(foro, t):
    """contorno allargato di t: rettangoli e archi (ogni punto si sposta dal centro del vano)."""
    cx, cz = sum(p[0] for p in foro) / len(foro), (min(p[1] for p in foro) + max(p[1] for p in foro)) / 2
    hx, hz = max(p[0] for p in foro) - cx, max(p[1] for p in foro) - cz
    return [(cx + (x - cx) * (hx + t) / hx, cz + (z - cz) * (hz + t) / hz) for x, z in foro]


def lungo(pl, passo, fai, salta=0.25):
    """chiama fai(x) a passo regolare su ogni lato della pianta, col piano di lavoro girato su quel lato."""
    for p, q in zip(pl, pl[1:]):
        w, base = su_faccia(p, q)
        if 2 * w > salta:
            n = max(1, round(2 * w / passo))
            for i in range(n):
                fai(-w + 2 * w * (i + 0.5) / n)
        kit.frame[:] = base


def dentelli(pl, z0, z1, passo, sporge, pieno=0.55):
    lungo(pl, passo, lambda x: box(BL, x - passo * pieno / 2, x + passo * pieno / 2, z0, z1, -0.02, sporge))
    for p, q in zip(pl, pl[1:]):
        w, base = su_faccia(p, q)
        if w > 0.5:
            lontana(BL, rett(-w, w, z0, z1), 0, sporge * 0.8, False)
        kit.frame[:] = base


def spiovente(mat, c, w, z0, zc, v0, v1, d0, d1):
    """le due fasce inclinate di un frontone: da v0 a v1 (metri in verticale) sotto la linea che va dagli angoli (c ± w, z0) alla punta zc."""
    m = (zc - z0) / w
    xa, xb = w - v0 / m, w - v1 / m
    for s in (-1, 1):
        prisma(mat, [(c + s * xb, z0), (c + s * xa, z0), (c, zc - v0), (c, zc - v1)], d0, d1)


def frontoncino(c, w, z0, zc, d, sporto, dietro):
    """frontone piccolo di porte e finestre: timpano liscio, gola e gocciolatoio inclinati."""
    k = (zc - z0) / 0.8
    prisma(PF, [(c - w * 0.86, z0 - 0.02), (c + w * 0.86, z0 - 0.02), (c, zc - 0.14 * k)], dietro, d + 0.01)
    spiovente(MO, c, w, z0, zc, 0.15 * k, 0.26 * k, dietro, d + sporto * 0.35)
    spiovente(MO, c, w, z0, zc, 0.05 * k, 0.155 * k, dietro, d + sporto * 0.85)
    spiovente(SC, c, w, z0, zc, 0.0, 0.055 * k, dietro, d + sporto)


def capitello_dorico(s, pl, z):
    corsa(MO, spec(s, pl), [(0.02, z), (0.05, z + 0.03), (0.05, z + 0.07), (0.015, z + 0.09), (0.015, z + 0.17), (0.05, z + 0.21), (0.11, z + 0.29), (0.11, z + 0.39), (0.0, z + 0.41)], -0.1)


# ---- sculture --------------------------------------------------------------------------------------------------------------
def sculture():
    D = {}
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.105, 1.54, -0.04), (0.02 + l * 0.17, 1.20, -0.03), 0.045, 0.060) for l in (-1, 1)]
    bimbo = [("u", (0.25, 1.21, 0.14), (0.095, 0.13, 0.085)), ("u", (0.25, 1.08, 0.16), (0.10, 0.08, 0.10)), ("c", (0.22, 1.08, 0.20), (0.19, 0.93, 0.26), 0.045, 0.030), ("c", (0.19, 1.26, 0.16), (0.09, 1.32, 0.17), 0.036, 0.026)]
    corona = [("u", (0.02 + 0.09 * math.cos(t), 1.71, 0.02 + 0.09 * math.sin(t)), (0.026, 0.050, 0.026)) for t in (math.pi * k / 3.5 for k in range(7))]
    D["madonna"] = scolpisci("cutrofiano_madonna", _ritto(((-0.33, 1.02, 0.08), (0.36, 1.05, 0.06)), ((-0.24, 0.90, 0.20), (0.24, 0.98, 0.20)), viso(0.02, 1.535, 0.045, 0.120), velo + bimbo + viso(0.255, 1.42, 0.15, 0.080) + corona), 0.0125, 1800, 2)
    # stemma del vescovo: i cordoni coi fiocchi, fitti come rami, e le foglie sotto (origine al centro dello scudo, che è a parte)
    q = []
    for l in (-1, 1):
        for (x0, z0), a, n, r in (((0.36, 0.34), 0.62, 6, 0.10), ((0.40, 0.14), 0.42, 6, 0.10), ((0.40, -0.06), 0.18, 4, 0.09)):
            x, z = x0, z0
            for k in range(n):                             # il ramo sale curvando, una foglia per parte a ogni nodo
                b = a + 0.10 * k
                x1, z1 = x + 0.125 * math.cos(b), z + 0.125 * math.sin(b)
                q.append(("c", (l * x, z, 0.03), (l * x1, z1, 0.04), 0.034, 0.030))
                for e in (-1, 1):
                    q.append(("u", (l * (x1 + 0.07 * math.cos(b + e * 1.0)), z1 + 0.07 * math.sin(b + e * 1.0), 0.05 + 0.02 * (k % 2)), (r * 0.62, r * 0.62, 0.045)))
                x, z = x1, z1
            q.append(("u", (l * (x + 0.05), z + 0.06, 0.05), (0.055, 0.075, 0.045)))
        for x, z, a, b in ((0.10, -0.66, 0.12, 0.09), (0.25, -0.60, 0.11, 0.08), (0.38, -0.52, 0.09, 0.08), (0.48, -0.62, 0.07, 0.06), (0.16, -0.78, 0.09, 0.08), (0.30, -0.73, 0.08, 0.06)):
            q.append(("u", (l * x, z, 0.06), (a, b, 0.07)))
    q += [("u", (0, -0.66, 0.08), (0.13, 0.13, 0.09)), ("u", (0, -0.86, 0.06), (0.09, 0.13, 0.06)), ("b", (0, -0.60, 0.02), (0.34, 0.07, 0.03))]
    D["fiocchi"] = scolpisci("cutrofiano_fiocchi", q, 0.017, 4200, 1)
    # cresta di foglie sopra i rosoni
    q = [("u", (0, 0.10, 0.03), (0.09, 0.15, 0.06)), ("u", (0, 0.24, 0.04), (0.055, 0.075, 0.05))]
    for l in (-1, 1):
        q += [("c", (l * 0.05, 0.04, 0.03), (l * 0.20, 0.12, 0.03), 0.045, 0.035), ("u", (l * 0.24, 0.10, 0.03), (0.060, 0.060, 0.045)), ("c", (l * 0.10, 0.16, 0.03), (l * 0.17, 0.27, 0.04), 0.035, 0.022), ("c", (l * 0.26, 0.05, 0.02), (l * 0.40, -0.06, 0.02), 0.035, 0.020)]
    D["cresta"] = scolpisci("cutrofiano_cresta", q, 0.013, 700, 1)
    # mensola a esse delle porte laterali, con la goccia di foglie (alta 1, origine in alto sul muro)
    q = [("u", (0, -0.10, 0.17), (0.135, 0.105, 0.15)), ("c", (0, -0.16, 0.20), (0, -0.52, 0.07), 0.120, 0.095), ("u", (0, -0.62, 0.08), (0.125, 0.090, 0.09)), ("u", (0, -0.36, 0.19), (0.045, 0.17, 0.07)), ("b", (0, -0.30, 0.03), (0.085, 0.29, 0.05))]
    q += [("u", (0, -0.78, 0.04), (0.075, 0.09, 0.05)), ("u", (0, -0.90, 0.03), (0.05, 0.08, 0.04)), ("u", (0, -0.98, 0.02), (0.028, 0.05, 0.03))]
    D["mensola"] = scolpisci("cutrofiano_mensola", q, 0.013, 700, 1)
    scultura.santi()
    D["capitello"] = leggera("capitello_lesena", 2200)
    D["capitellino"] = leggera("capitello_lesena", 700)
    return D


# ---- rosoni a stella --------------------------------------------------------------------------------------------------------
def traforo(x, z, r, d):
    """otto petali a losanga attorno a una stellina, di pietra traforata."""
    p = lambda k, q: (x + q * r * math.cos(math.pi * k / 8), z + q * r * math.sin(math.pi * k / 8))
    for k in range(8):
        a, b, c, e = p(2 * k, 0.17), p(2 * k + 1, 0.60), p(2 * k - 1, 0.60), p(2 * k, 1.03)
        for u, v, w in ((a, b, 0.052), (a, c, 0.052), (b, e, 0.060), (c, e, 0.060)):
            nastro(BL, [u, v], w, d - 0.08, d)
            nx, nz = (v[1] - u[1]) / math.dist(u, v) * w / 2, (u[0] - v[0]) / math.dist(u, v) * w / 2
            lontana(BL, [(u[0] - nx, u[1] - nz), (v[0] - nx, v[1] - nz), (v[0] + nx, v[1] + nz), (u[0] + nx, u[1] + nz)], 0, d, False)
        kit.disc(BL, *p(2 * k + 1, 0.60), 0.045, d - 0.08, d + 0.004, 6)
    kit.disc(VE, x, z, r + 0.06, d - 0.16, d - 0.10, 24)


# ---- primo ordine -------------------------------------------------------------------------------------------------------------
def dado(pl):
    """zoccolo che gira attorno a muri e lesene: basamento rustico, dado, cimasa."""
    corsa(SB, pl, [(0.12, FONDO), (0.12, 0.0), (0.06, 0.05)], -0.2)
    corsa(PF, pl, [(0.06, 0.045), (0.06, 0.86), (0.10, 0.89), (0.10, 0.94), (0.0, 0.99)], -0.2)


def base_lesena(pl):
    corsa(PF, pl, [(0.07, 0.90), (0.07, 1.10)], -0.1)
    corsa(MO, pl, [(0.13, 1.095), (0.15, 1.13), (0.15, 1.19), (0.09, 1.22), (0.07, 1.25), (0.07, 1.29), (0.0, 1.36)], -0.1)


def primo_ordine(D):
    solido(PF, rett(-3.02, 3.02, FONDO - 0.02, 7.4), [(rett(-0.91, 0.91, FONDO, 3.72), None)], MC - 0.45, MC)
    for s in (-1, 1):
        c = s * 5.96
        solido(PF, rett(*X(s, 3.98, 8.02), FONDO - 0.02, 7.4), [(rett(c - 0.74, c + 0.74, FONDO, 2.95), None), (cerchio(s * 6.05, 5.90, 0.86), None)], MU - 0.45, MU)
        box(PF, *X(s, 3.0, 4.0), FONDO, 7.0, FF, LI)
        box(PF, *X(s, 8.0, XE), FONDO, 7.0, FF, 0.0)
        for a, b in ((0.9, 3.1), (3.9, 5.2), (6.72, 8.1)):
            box(PF, *X(s, a, b), FONDO, 7.4, FF, MU - 0.40)
        rosone_facciata(D, s * 6.05)
        porta_laterale(D, c)
        inter = [(3.0, MC), (3.0, LI), (4.0, LI), (4.0, MU)]
        ester = [(8.0, MU), (8.0, 0.0), (XE, 0.0), (XE, FF)]
        xe = (SUD if s > 0 else NORD)[0][0]
        dado(spec(s, [(2.02, MC)] + inter + [(4.96, MU)]))
        dado(spec(s, [(6.96, MU)] + ester + [(xe, FF), (xe, FF - 0.3)]))
        for pl in (inter, ester):
            base_lesena(spec(s, pl))
            capitello_dorico(s, pl, 6.94)
    box(PF, -0.95, 0.95, 3.7, 7.4, FF, MC - 0.40)
    portale(D)
    trabeazione(D)


def rosone_facciata(D, x):
    base = piano(MU)
    tornito(MO, x, 5.90, [(0.64, -0.24), (0.64, -0.20), (0.72, -0.05), (0.75, 0.03), (0.79, 0.05), (0.92, 0.05), (0.95, 0.09), (1.03, 0.09), (1.03, -0.05), (0.84, -0.05), (0.80, -0.30), (0.64, -0.30)], 40)
    traforo(x, 5.90, 0.65, -0.21)
    kit.frame[:] = base
    posa(ST, D["cresta"], x, 6.82, MU + 0.05, 1.12)
    lontana(ST, [(x - 0.30, 6.90), (x + 0.30, 6.90), (x + 0.10, 7.18), (x - 0.10, 7.18)], MU, MU + 0.10)


def trabeazione(D):
    pl = [(-XE, FF), (-XE, 0.0), (-4.0, 0.0), (-4.0, LI), (4.0, LI), (4.0, 0.0), (XE, 0.0), (XE, FF)]
    lastra(PF, pl, 7.34, 8.90)
    corsa(MO, pl, [(0.0, 7.34), (0.02, 7.35), (0.02, 7.47), (0.04, 7.48), (0.04, 7.60), (0.09, 7.63), (0.09, 7.69), (0.0, 7.71)], -0.1)
    # triglifi con le gocce
    for x in [s * q for s in (-1, 1) for q in (1.46, 2.48, 3.50, 4.46, 5.47, 6.48, 7.48, 8.49)]:
        d = LI if abs(x) < 4 else 0.0
        for e in (-0.155, 0.0, 0.155):
            box(MO, x + e - 0.055, x + e + 0.055, 7.70, 8.36, d - 0.02, d + 0.045)
        box(MO, x - 0.225, x + 0.225, 8.34, 8.42, d - 0.02, d + 0.06)
        box(MO, x - 0.225, x + 0.225, 7.53, 7.61, d - 0.02, d + 0.075)
    lungo([(-XE, FF), (-XE, 0.0)], 1.0, lambda x: box(MO, x - 0.18, x + 0.18, 7.70, 8.36, -0.02, 0.04))
    lungo([(XE, 0.0), (XE, FF)], 1.0, lambda x: box(MO, x - 0.18, x + 0.18, 7.70, 8.36, -0.02, 0.04))
    corsa(MO, pl, [(0.0, 8.40), (0.04, 8.43), (0.06, 8.48), (0.06, 8.66)], -0.2)
    dentelli(pl, 8.49, 8.635, 0.135, 0.17)
    corsa(MO, pl, [(0.18, 8.63), (0.22, 8.665), (0.43, 8.68), (0.43, 8.80), (0.46, 8.81), (0.52, 8.83)], -0.4)
    corsa(SC, pl, [(0.515, 8.825), (0.56, 8.87), (0.67, 8.92), (0.68, 8.965), (-0.45, 9.12)], -0.45)
    # stemma del vescovo a cavallo della trabeazione
    base = piano(LI)
    zc = 7.78
    posa(ST, D["fiocchi"], 0.0, zc, 0.02, 1.0)
    mezzo = [(0.0, 0.56), (0.12, 0.60), (0.25, 0.55), (0.36, 0.60), (0.43, 0.50), (0.38, 0.36), (0.33, 0.20), (0.37, 0.02), (0.38, -0.16), (0.32, -0.36), (0.20, -0.52), (0.0, -0.62)]
    scudo = [(x, zc + z) for x, z in mezzo] + [(-x, zc + z) for x, z in mezzo[-2:0:-1]]
    dentro = [(x * 0.70, zc + (z - 0.02) * 0.76) for x, z in ((a, b - zc) for a, b in scudo)]
    prisma(ST, scudo, -0.02, 0.10)
    anello(ST, dentro, scudo, [(0, 0.08), (0.15, 0.16), (0.55, 0.19), (0.9, 0.14), (1, 0.08)])
    prisma(ST, [(x * 0.80, zc + (z - zc) * 0.82) for x, z in dentro], 0.05, 0.135)
    box(MO, -0.20, 0.20, zc - 0.03, zc + 0.03, 0.1, 0.16)
    for x, z in ((-0.10, 0.20), (0.10, 0.20), (0.0, -0.20)):
        ball(MO, x, zc + z, 0.13, 0.055, 7)
    for l in (-1, 1):
        chiocciola(ST, l * 0.36, zc + 0.50, 0.12, 0.06, 0.20, l, 1.3, 0.36)
        chiocciola(ST, l * 0.27, zc - 0.44, 0.11, 0.06, 0.20, -l, 1.3, 0.36)
    lathe(ST, 0.0, 0.16, zc + 0.68, [(0.0, 0.30), (0.02, 0.40), (0.06, 0.42), (0.09, 0.37), (0.10, 0.23), (0.20, 0.21), (0.27, 0.15), (0.30, 0.05)], seg=18, squash=0.8)       # il cappello
    ball(ST, 0.0, zc + 1.0, 0.16, 0.05, 6)
    lontana(ST, scudo, 0, 0.16)
    lontana(ST, [(-0.30, 6.95), (0.30, 6.95), (0.45, 7.25), (-0.45, 7.25)], 0, 0.10)
    lontana(ST, rett(-0.38, 0.38, 8.44, 8.56), 0, 0.42)
    for l in (-1, 1):
        lontana(ST, [(l * 0.36, 7.72), (l * 0.95, 7.95), (l * 1.10, 8.42), (l * 0.42, 8.20)], 0, 0.08)
    kit.frame[:] = base


def portone(c, w, zt, d):
    """due battenti verdi: riquadri piccoli in alto e a metà, doghe lunghe in mezzo."""
    box(BU, c - w - 0.05, c + w + 0.05, FONDO, zt + 0.05, d - 0.35, d - 0.09)
    h = zt - SG
    for s in (-1, 1):
        box(LE, *X(1, c + (0.008 if s > 0 else -w - 0.03), c + (w + 0.03 if s > 0 else -0.008)), SG - 0.05, zt + 0.03, d - 0.10, d)
        for a, b in ((0.05, 0.24), (0.28, 0.50), (0.54, 0.63), (0.67, 0.80), (0.84, 0.96)):
            for q in (0, 1):
                x0, x1 = sorted((c + s * w * (0.09 + 0.46 * q), c + s * w * (0.09 + 0.46 * q + 0.38)))
                z0, z1 = SG + h * a, SG + h * b
                anello(LE, rett(x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05), rett(x0, x1, z0, z1), [(0, d - 0.02), (0, d + 0.012), (0.5, d + 0.030), (1, d + 0.030), (1, d - 0.02)])
    box(LE, c - 0.03, c + 0.03, SG, zt, d - 0.02, d + 0.04)
    ball(BZ, c + 0.09, 1.0, d + 0.05, 0.035, 6)


def porta_laterale(D, c):
    base = piano(MU)
    # stipiti e architrave a due fasce
    for s in (-1, 1):
        a = X(1, *sorted((c + s * 0.735, c + s * 0.99)))
        box(MO, *a, FONDO, 3.20, -0.30, 0.06)
        box(MO, *X(1, *sorted((c + s * 0.93, c + s * 0.99))), FONDO, 3.20, -0.02, 0.10)
        box(PF, *X(1, *sorted((c + s * 0.97, c + s * 1.40))), 2.72, 3.72, -0.05, 0.035)
        posa(ST, D["mensola"], c + s * 1.25, 3.72, 0.03, 1.02)
        lontana(ST, [(c + s * 1.25 + q, z) for q, z in ((-0.08, 2.85), (0.08, 2.85), (0.10, 3.72), (-0.10, 3.72))], 0, 0.20)
    box(MO, c - 0.75, c + 0.75, 2.945, 3.20, -0.30, 0.058)
    box(MO, c - 0.99, c + 0.99, 3.14, 3.20, -0.02, 0.102)
    box(PF, c - 1.02, c + 1.02, 3.19, 3.74, -0.05, 0.05)
    box(MO, c - 0.70, c + 0.70, 3.36, 3.385, 0.0, 0.07)
    pl = [(c - 1.17, -0.02), (c - 1.17, 0.12), (c + 1.17, 0.12), (c + 1.17, -0.02)]
    corsa(MO, pl, [(0.0, 3.66), (0.05, 3.70), (0.07, 3.76), (0.20, 3.79), (0.20, 3.85)], -0.15)
    corsa(SC, pl, [(0.20, 3.845), (0.26, 3.88), (0.26, 3.91), (-0.13, 3.95)], -0.15)
    dentelli([(c - 1.17, 0.12), (c + 1.17, 0.12)], 3.70, 3.755, 0.075, 0.10)
    frontoncino(c, 1.43, 3.90, 4.41, 0.10, 0.28, -0.05)
    portone(c, 0.74, 2.95, -0.24)
    kit.frame[:] = base


def portale(D):
    base = piano(MC)
    for s in (-1, 1):
        a, b = X(s, 1.30, 2.06)
        corsa(SB, [(a, -0.05), (a, 0.50), (b, 0.50), (b, -0.05)], [(0.08, FONDO), (0.08, 0.0), (0.0, 0.05)], -0.2)
        box(PF, a, b, 0.0, 0.92, -0.1, 0.50)
        corsa(MO, [(a, -0.05), (a, 0.50), (b, 0.50), (b, -0.05)], [(0.0, 0.88), (0.05, 0.92), (0.05, 1.00), (0.02, 1.05), (0.0, 1.08)], -0.2)
        x = s * 1.68
        box(MO, x - 0.31, x + 0.31, 1.07, 1.16, -0.1, 0.52)
        lathe(MO, x, 0.21, 1.155, [(0.0, 0.29), (0.05, 0.305), (0.10, 0.29), (0.13, 0.26), (0.16, 0.255)], seg=20)
        lathe(PF, x, 0.21, 1.31, [(0.0, 0.25), (1.0, 0.247), (2.42, 0.215)], seg=20)
        lathe(MO, x, 0.21, 3.72, [(0.0, 0.215), (0.02, 0.235), (0.05, 0.235), (0.07, 0.215), (0.17, 0.215), (0.20, 0.235), (0.28, 0.285)], seg=20)
        box(MO, x - 0.31, x + 0.31, 3.995, 4.11, -0.1, 0.52)
        box(MO, *X(s, 0.905, 1.24), FONDO, 4.05, -0.30, 0.06)
        box(MO, *X(s, 1.16, 1.24), FONDO, 4.05, -0.02, 0.11)
    box(MO, -0.92, 0.92, 3.715, 4.05, -0.30, 0.058)
    box(MO, -1.24, 1.24, 3.97, 4.052, -0.02, 0.112)
    pl = [(-1.95, -0.02), (-1.95, 0.45), (1.95, 0.45), (1.95, -0.02)]
    box(PF, -1.95, 1.95, 4.10, 4.80, -0.1, 0.45)
    corsa(MO, pl, [(0.0, 4.10), (0.02, 4.11), (0.02, 4.19), (0.04, 4.20), (0.04, 4.28), (0.08, 4.31), (0.08, 4.35), (0.0, 4.37)], -0.1)
    corsa(MO, pl, [(0.0, 4.62), (0.04, 4.65), (0.05, 4.70), (0.16, 4.76), (0.16, 4.83)], -0.2)
    corsa(SC, pl, [(0.16, 4.825), (0.21, 4.87), (0.21, 4.90), (-0.4, 4.94)], -0.4)
    dentelli([(-1.95, 0.45), (1.95, 0.45)], 4.655, 4.715, 0.085, 0.09)
    frontoncino(0.0, 2.15, 4.88, 5.69, 0.43, 0.25, -0.05)
    # piedistallo a volute con la Madonna della Neve
    box(PF, -0.40, 0.40, 5.30, 5.92, -0.05, 0.40)
    box(MO, -0.45, 0.45, 5.90, 5.98, -0.05, 0.45)
    for s in (-1, 1):
        nastro(ST, curva([(s * 0.40, 5.92), (s * 0.50, 5.80), (s * 0.56, 5.66), (s * 0.72, 5.56), (s * 0.92, 5.42)], 3), 0.12, 0.05, 0.34)
        chiocciola(ST, s * 0.66, 5.58, 0.17, 0.05, 0.40, s, 1.4, 0.3)
    nastro(ST, [(-0.20, 5.80), (0.0, 5.62), (0.20, 5.80)], [0.05, 0.10, 0.05], 0.39, 0.45)
    ball(ST, 0.0, 5.76, 0.41, 0.08, 7)
    box(MO, -0.27, 0.27, 5.97, 6.05, -0.05, 0.40)
    box(MO, -0.21, 0.21, 6.04, 6.12, -0.02, 0.36)
    posa(ST, D["madonna"], 0.0, 6.11, 0.21, 0.56)
    lontana(ST, [(-0.17, 6.04), (0.17, 6.04), (0.20, 6.75), (0.06, 7.08), (-0.06, 7.08), (-0.20, 6.75)], 0.05, 0.30)
    portone(0.0, 0.91, 3.72, -0.28)
    # lapide sulle mensoline e bacheca di ferro
    box(MO, 2.28, 2.92, 2.42, 3.12, -0.02, 0.045)
    box(ST, 2.33, 2.87, 2.47, 3.07, 0.0, 0.055)
    for x in (2.38, 2.82):
        box(MO, x - 0.05, x + 0.05, 2.28, 2.43, -0.02, 0.09)
    kit.frame[:] = base
    box(FE, -4.62, -4.20, 1.55, 2.10, MU, MU + 0.10)
    box(IN, -4.58, -4.24, 1.60, 2.05, MU + 0.02, MU + 0.11)


# ---- attico, volute e vasi ----------------------------------------------------------------------------------------------------
CURVA = [(4.05, 14.70), (4.10, 13.80), (4.40, 12.85), (5.03, 11.85), (5.75, 11.10), (6.50, 10.65), (7.40, 10.42)]


def attico():
    for s in (-1, 1):
        d = -0.25
        box(PF, *X(s, 3.85, 8.2), 8.9, 10.30, FV, d)
        anello(MO, rett(*X(s, 4.55, 7.75), 9.50, 10.00), rett(*X(s, 4.45, 7.85), 9.40, 10.10), [(0, d - 0.02), (0, d + 0.03), (1, d + 0.03), (1, d - 0.02)])
        corsa(SC, spec(s, [(3.9, d), (8.16, d)]), [(0.0, 10.18), (0.05, 10.23), (0.05, 10.28), (0.12, 10.34), (0.12, 10.40), (-0.3, 10.43)], -0.85)
        filo = curva(CURVA, 4)
        solido(PF, [(s * x, z) for x, z in [(3.8, 14.70)] + filo + [(7.40, 10.28), (3.8, 10.28)]][::-s], [], FV, d)
        nastro(SC, [(s * x, z) for x, z in filo], 0.10, FV - 0.05, d + 0.06)
        # piedistallo e vaso
        x, m = s * 8.57, -0.35
        box(PF, x - 0.41, x + 0.41, 8.9, 10.34, m - 0.42, m + 0.40)
        box(PF, *X(s, 8.1, XE), 8.9, 10.30, FV, m - 0.3)
        q = [(x - 0.41, m - 0.42), (x - 0.41, m + 0.40), (x + 0.41, m + 0.40), (x + 0.41, m - 0.42)]
        corsa(PF, q, [(0.05, 8.95), (0.05, 9.20), (0.0, 9.27)], -0.1)
        anello(MO, rett(x - 0.21, x + 0.21, 9.52, 10.0), rett(x - 0.27, x + 0.27, 9.46, 10.06), [(0, m + 0.38), (0, m + 0.43), (1, m + 0.43), (1, m + 0.38)])
        corsa(SC, q, [(0.0, 10.22), (0.05, 10.27), (0.12, 10.37), (0.12, 10.45), (-0.1, 10.52)], -0.3)
        box(SC, x - 0.36, x + 0.36, 10.48, 10.66, m - 0.36, m + 0.34)
        lathe(SC, x, m, 10.65, [(0.0, 0.36), (0.06, 0.34), (0.16, 0.20), (0.24, 0.13), (0.32, 0.10), (0.36, 0.12), (0.50, 0.11), (0.58, 0.18), (0.66, 0.29), (0.71, 0.29), (0.76, 0.15), (0.86, 0.11), (0.98, 0.12), (1.10, 0.20), (1.24, 0.27),
                                 (1.34, 0.28), (1.37, 0.24), (1.48, 0.21), (1.62, 0.15), (1.80, 0.08), (2.00, 0.03)], seg=14)
        for k in range(7):                                 # baccelli sulla coppa
            t = 2 * math.pi * k / 7
            tube(SC, (x + 0.15 * math.cos(t), 11.72, m + 0.15 * math.sin(t)), (x + 0.265 * math.cos(t), 11.95, m + 0.265 * math.sin(t)), 0.03, 0.045, 5)


# ---- secondo ordine -----------------------------------------------------------------------------------------------------------
XS, DS, RS = 3.90, 0.16, -1.42                             # mezza larghezza, filo delle lesene, retro


def secondo_ordine(D):
    fin = contorno_arco(0.0, 0.76, 10.45, 12.54, 14)
    solido(PF, rett(-XS, XS, 8.9, 15.6), [(fin, None)], -0.45, 0.0)
    for s in (-1, 1):
        box(PF, *X(s, 0.76, XS), 8.9, 15.6, RS, -0.40)
        a, b = X(s, 3.05, 3.80)
        box(PF, a, b, 8.9, 15.0, -0.1, DS)
        pl = spec(s, [(3.05, 0.0), (3.05, DS), (3.80, DS), (3.80, -0.02)])
        corsa(PF, pl, [(0.10, 8.95), (0.10, 9.38)], -0.1)
        corsa(MO, pl, [(0.14, 9.375), (0.14, 9.45), (0.10, 9.49), (0.05, 9.53), (0.08, 9.57), (0.08, 9.62), (0.0, 9.70)], -0.1)
        corsa(MO, pl, [(0.0, 14.74), (0.035, 14.76), (0.035, 14.81), (0.0, 14.83)], -0.1)
        posa(ST, D["capitello"], s * 3.425, 14.83, DS - 0.02, 0.475)
        lontana(ST, [(s * 3.425 - 0.40, 14.83), (s * 3.425 + 0.40, 14.83), (s * 3.425 + 0.54, 15.52), (s * 3.425 - 0.54, 15.52)], 0, DS + 0.16)
        base = lato(s, 3.80, 0.0)
        posa(ST, D["capitellino"], s * 0.05, 14.83, 0.0, 0.30, kz=0.475)
        kit.frame[:] = base
    box(PF, -0.8, 0.8, 13.3, 15.6, RS, -0.40)
    box(PF, -0.8, 0.8, 8.9, 10.46, RS, -0.40)
    finestra(D, fin)
    # trabeazione con la data
    pl = [(-XS, RS), (-XS, DS), (XS, DS), (XS, RS)]
    lastra(PF, pl, 15.54, 17.10)
    corsa(MO, pl, [(0.0, 15.54), (0.02, 15.55), (0.02, 15.67), (0.04, 15.68), (0.04, 15.80), (0.06, 15.81), (0.11, 15.88), (0.11, 15.94), (0.0, 15.97)], -0.1)
    kit.inscription("A · D · MDCCCXCIV", -2.05, 2.05, 16.24, 0.27, DS + 0.006, LT, 2)
    corsa(MO, pl, [(0.0, 16.48), (0.05, 16.51), (0.07, 16.56), (0.07, 16.76)], -0.2)
    dentelli(pl, 16.57, 16.69, 0.125, 0.15)
    corsa(MO, pl, [(0.17, 16.71), (0.19, 16.74), (0.19, 16.92)], -0.3)
    lungo(pl, 0.40, lambda x: box(BL, x - 0.085, x + 0.085, 16.76, 16.915, 0.1, 0.46))
    corsa(MO, pl, [(0.50, 16.91), (0.50, 17.02)], -0.4)
    corsa(SC, pl, [(0.50, 17.015), (0.54, 17.04), (0.60, 17.10), (0.60, 17.13), (-0.4, 17.15)], -0.4)
    frontone()
    acroterio()


def frontone():
    w, z0, zc = 4.50, 17.12, 18.99
    m = (zc - z0) / w
    prisma(PF, [(-w + 0.5 / m, z0 - 0.05), (w - 0.5 / m, z0 - 0.05), (0.0, zc - 0.45)], RS, DS)
    spiovente(MO, 0.0, w, z0, zc, 0.50, 0.66, -0.1, DS + 0.07)
    spiovente(MO, 0.0, w, z0, zc, 0.31, 0.505, -0.3, DS + 0.17)
    spiovente(MO, 0.0, w, z0, zc, 0.10, 0.315, RS - 0.05, DS + 0.50)
    spiovente(SC, 0.0, w, z0, zc, 0.0, 0.105, RS - 0.08, DS + 0.60)
    for s in (-1, 1):
        for k in range(8):                                 # mensoline inclinate
            x = 0.24 + 0.42 * k
            if zc - m * (x + 0.085) - 0.47 > z0 + 0.02:
                prisma(BL, [(s * (x + e), zc - m * (x + e) - v) for e, v in ((-0.085, 0.47), (0.085, 0.47), (0.085, 0.31), (-0.085, 0.31))], 0.1, DS + 0.42)
        for k in range(24):                                # dentellini inclinati
            x = 0.07 + 0.125 * k
            if zc - m * (x + 0.035) - 0.60 > z0 + 0.02:
                prisma(BL, [(s * (x + e), zc - m * (x + e) - v) for e, v in ((-0.035, 0.60), (0.035, 0.60), (0.035, 0.51), (-0.035, 0.51))], 0.1, DS + 0.12)
    box(BU, -0.23, 0.23, 17.32, 17.52, DS - 0.1, DS + 0.012)


def acroterio():
    """piedistallo a rotoli in cima al frontone: oggi non regge niente."""
    d0, d1 = -0.75, 0.32
    box(PF, -0.66, 0.66, 18.55, 19.02, d0 + 0.05, d1)
    box(MO, -0.72, 0.72, 19.0, 19.08, d0, d1 + 0.05)
    prisma(PF, [(-0.44, 19.05), (0.44, 19.05), (0.33, 20.02), (-0.33, 20.02)], d0 + 0.12, d1 - 0.06)
    for s in (-1, 1):
        kit.disc(PF, s * 0.45, 19.33, 0.25, d0 + 0.03, d1 - 0.01, 14)
        chiocciola(ST, s * 0.45, 19.33, 0.26, d1 - 0.03, d1 + 0.05, -s, 1.6, 0.28)
        nastro(ST, curva([(s * 0.66, 19.30), (s * 0.55, 19.62), (s * 0.44, 19.82), (s * 0.46, 20.02)], 3), [0.10] * 5 + [0.09] * 3 + [0.06, 0.05], d0 + 0.10, d1)
    for z, r in ((19.30, 0.15), (19.55, 0.12), (19.76, 0.09)):      # foglia in mezzo
        ball(ST, 0.0, z, d1 - 0.08, r, 8)
        for s in (-1, 1):
            nastro(ST, [(0.0, z - 0.08), (s * 0.13, z + 0.02), (s * 0.20, z + 0.15)], [0.05, 0.08, 0.03], d1 - 0.1, d1 + 0.0)
    q = [(-0.33, d0 + 0.12), (-0.33, d1 - 0.06), (0.33, d1 - 0.06), (0.33, d0 + 0.12)]
    corsa(SC, q, [(0.0, 19.96), (0.05, 20.0), (0.05, 20.06), (0.13, 20.16), (0.15, 20.24), (0.15, 20.32), (-0.2, 20.38)], -0.3)
    box(SC, -0.34, 0.34, 20.0, 20.36, d0 + 0.11, d1 - 0.05)


def finestra(D, fin):
    """edicola del finestrone: lesenine corinzie, fregio, frontoncino; sotto, la balaustra."""
    anello(MO, scala_foro(fin, -0.008), scala_foro(fin, 0.17), [(0, -0.40), (0, 0.03), (0.35, 0.03), (0.4, 0.07), (0.85, 0.07), (0.9, 0.10), (1, 0.10), (1, -0.03)])
    prisma(VE, scala_foro(fin, 0.04), -0.42, -0.34)
    prisma(BU, scala_foro(fin, 0.06), -0.9, -0.42)
    for x in (-0.72, -0.25, 0.25, 0.72):
        h = 12.54 + math.sqrt(max(0.0, 0.76 ** 2 - x * x))
        box(LF, x - 0.03, x + 0.03, 10.45, h, -0.36, -0.29)
    for z in (10.50, 11.0, 11.52, 12.04, 12.54):
        box(LF, -0.76, 0.76, z - 0.028, z + 0.028, -0.36, -0.295)
    scultura.arco(LF, 0.0, 12.54, 0.76, 0.76, 0.07, -0.36, -0.29, 14)
    for s in (-1, 1):
        a, b = X(s, 1.00, 1.36)
        box(PF, a, b, 10.42, 13.55, -0.05, 0.12)
        box(MO, a - 0.03, b + 0.03, 10.42, 10.62, -0.05, 0.16)
        posa(ST, D["capitellino"], s * 1.18, 13.50, 0.10, 0.235)
        lontana(ST, [(s * 1.18 - 0.19, 13.5), (s * 1.18 + 0.19, 13.5), (s * 1.18 + 0.27, 13.85), (s * 1.18 - 0.27, 13.85)], 0, 0.19)
    pl = [(-1.40, -0.02), (-1.40, 0.13), (1.40, 0.13), (1.40, -0.02)]
    box(PF, -1.40, 1.40, 13.84, 14.35, -0.05, 0.13)
    corsa(MO, pl, [(0.0, 13.84), (0.02, 13.85), (0.02, 13.92), (0.06, 13.95), (0.06, 13.99), (0.0, 14.01)], -0.1)
    for s in (-1, 1):                                      # girali del fregio
        for k, (x, q) in enumerate(((0.20, 1), (0.45, -1), (0.70, 1), (0.93, -1))):
            chiocciola(ST, s * x, 14.13, 0.095 - 0.008 * k, 0.11, 0.165, s * q, 1.2, 0.36)
    ball(ST, 0.0, 14.13, 0.14, 0.055, 7)
    corsa(MO, pl, [(0.0, 14.23), (0.04, 14.26), (0.06, 14.31), (0.24, 14.35), (0.24, 14.40)], -0.2)
    corsa(SC, pl, [(0.24, 14.395), (0.30, 14.43), (0.30, 14.46), (-0.12, 14.50)], -0.15)
    dentelli([(-1.40, 0.13), (1.40, 0.13)], 14.265, 14.33, 0.08, 0.10)
    frontoncino(0.0, 1.70, 14.45, 15.16, 0.12, 0.30, -0.05)
    # balaustra
    for s in (-1, 1):
        box(PF, *X(s, 0.94, 1.56), 8.95, 10.24, -0.05, 0.30)
        box(MO, *X(s, 0.90, 1.60), 8.95, 9.72, -0.05, 0.34)
    box(PF, -0.96, 0.96, 8.95, 9.70, -0.05, 0.30)
    box(BU, -0.96, 0.96, 9.70, 10.25, -0.02, 0.012)
    corsa(MO, [(-1.56, -0.02), (-1.56, 0.30), (1.56, 0.30), (1.56, -0.02)], [(0.0, 10.20), (0.04, 10.24), (0.04, 10.29), (0.10, 10.35), (0.10, 10.42), (-0.25, 10.45)], -0.3)
    for k in range(6):
        balaustro(-0.76 + 0.304 * k, 0.17, 9.70, 10.22, 0.075)


def balaustro(x, d, z0, z1, r):
    h = z1 - z0
    lathe(BL, x, d, z0, [(0.0, r), (0.08 * h, r), (0.12 * h, r * 0.62), (0.30 * h, r * 1.02), (0.45 * h, r * 0.78), (0.72 * h, r * 0.46), (0.80 * h, r * 0.75), (0.86 * h, r * 0.62), (0.92 * h, r), (h, r)], seg=8)
    lontana(BL, rett(x - r * 0.6, x + r * 0.6, z0, z1), d - 0.04, d + 0.04)


# ---- sagrato, gradinata, rampa -------------------------------------------------------------------------------------------------
def pianta_gradino(k):
    """sagrato (k = 0) e gradini sotto: a sinistra un arco largo, a destra uno stretto che muore contro la rampa."""
    e = 0.33 * k
    r1, r2 = 5.0 + e, 2.4 + e
    sx = [(-4.6 - r1 * math.cos(t), 0.2 + r1 * math.sin(t)) for t in (math.pi / 2 * i / 12 for i in range(13))]
    dx = [(7.7 + r2 * math.sin(t), 2.8 + r2 * math.cos(t)) for t in (math.pi / 2 * i / 8 for i in range(9))]
    return [(-4.6 - r1, FF - 0.02)] + sx + dx + [(7.7 + r2, FF - 0.02)]


def sagrato(sol):
    h = (SG + QS) / 4
    for k in range(4):
        z = SG - h * k
        pl = pianta_gradino(k)
        sol(True)
        lastra(GA, pl, FONDO, z - 0.05)
        sol(False)
        lastra(GA if k else TT, [pl[0]] + scultura.scosta(pl[1:-1], 0.025) + [pl[-1]], z - 0.055, z)
    # rampa lungo il fianco: piana fin dove comincia il muro bianco, poi scende
    x0, x1, f, g, zf = 10.2, 11.95, -1.75, -7.60, -QS + 0.02
    sol(True)
    base = lato(1, x1, 0.0)
    fianco_ = [(-1.70, FONDO), (-g, FONDO), (-g, zf), (-f, SG), (-1.70, SG)]
    prisma(GA, fianco_, x0 - x1, -0.20)
    sol(False)
    prisma(SB, [(a, b + (0.05 if b > FONDO else 0.0)) for a, b in fianco_], -0.205, 0.0)
    sol(True)
    box(SB, -1.75, -1.55, FONDO, SG + 0.045, -1.95, 0.0)
    sol(False)
    kit.frame[:] = base
    # ringhiera
    giro = [(9.32, 1.65, SG), (11.85, 1.65, SG), (11.85, f, SG), (11.85, g + 0.15, zf)]
    for (xa, da, za), (xb, db, zb) in zip(giro, giro[1:]):
        for e, r in ((0.98, 0.022), (0.86, 0.010), (0.10, 0.012)):
            tube(FE, (xa, za + e, da), (xb, zb + e, db), r, seg=5)
        ln = math.hypot(xb - xa, db - da)
        n = round(ln / 0.125)
        for i in range(n + 1):
            t = i / n
            x, d, z = xa + (xb - xa) * t, da + (db - da) * t, za + (zb - za) * t
            grosso = i % 11 == 0 or i == n
            r = 0.018 if grosso else 0.007
            box(FE, x - r, x + r, z + (-0.25 if grosso else 0.10), z + (0.98 if grosso else 0.86), d - r, d + r)
    lontana(FE, rett(9.32, 11.85, SG + 0.95, SG + 1.0), 1.63, 1.67)
    base = lato(1, 11.85, 0.0)
    lontana(FE, [(-1.65, SG + 0.95), (-f, SG + 0.95), (-g, zf + 0.95), (-g, zf + 1.0), (-f, SG + 1.0), (-1.65, SG + 1.0)], -0.02, 0.02)
    kit.frame[:] = base
    chiocciola(FE, 9.24, SG + 0.28, 0.08, 1.63, 1.67, 1, 1.3, 0.3)
    nastro(FE, curva([(9.32, SG + 0.98), (9.20, SG + 0.92), (9.18, SG + 0.75), (9.30, SG + 0.48), (9.32, SG + 0.28)], 3), 0.03, 1.63, 1.67)


# ---- fianchi, navata, abside ---------------------------------------------------------------------------------------------------
def fianco(D, s, pianta):
    """muro bianco con le fasce di pietra e i rosoni; segue la pianta vera, che in fondo piega."""
    for p, q in zip(pianta, pianta[1:]):
        w, base = su_faccia(p, q, s)
        lungo_d = abs(p[1] - q[1])
        t = lambda r: s * ((r + p[1]) / lungo_d * 2 * w - w)                                    # r = metri dietro la facciata
        ros = [t(r) for r in ROSONI if lungo_d > 0.5 and -p[1] + 1.05 < r < -q[1] - 0.9]
        solido(IN, rett(-w, w, FONDO, 10.15), [(cerchio(x, 7.84, 0.93), None) for x in ros], -0.62, 0.0)
        for x in ros:
            tornito(MO, x, 7.84, [(0.64, -0.25), (0.66, -0.21), (0.80, -0.10), (0.84, -0.02), (0.90, 0.045), (0.98, 0.045), (1.01, 0.09), (1.10, 0.09), (1.10, -0.04), (0.92, -0.04), (0.90, -0.30), (0.64, -0.30)], 36)
            traforo(x, 7.84, 0.66, -0.19)
        for r in STRISCE if lungo_d > 0.5 else ():
            if -p[1] < r < -q[1]:
                a = 0.58 if r == STRISCE[0] else 0.40
                x0, x1 = sorted((max(-w, min(w, t(r - a))), max(-w, min(w, t(r + 0.40)))))
                box(PN, x0, x1, FONDO, 10.12, -0.05, 0.025)
        if s > 0:
            for r in (7.20, 16.95):                         # pluviali
                if -p[1] < r < -q[1]:
                    tube(SC, (t(r), FONDO, 0.09), (t(r), 9.35, 0.09), 0.055, seg=8)
                    tube(SC, (t(r), 9.33, 0.09), (t(r), 9.5, -0.02), 0.055, seg=8)
        kit.frame[:] = base
    giro = spec(s, [(XE - 0.02, FF)] + pianta)
    corsa(SB, spec(s, pianta), [(0.05, FONDO), (0.05, 0.0), (0.0, 0.03)], -0.1)
    corsa(PN, giro, [(0.0, 10.05), (0.05, 10.09), (0.05, 10.21), (0.08, 10.23), (0.08, 10.33)], -0.3)
    corsa(MO, giro, [(0.08, 10.325), (0.14, 10.39), (0.22, 10.45), (0.22, 10.54)], -0.3)
    corsa(SC, giro, [(0.22, 10.535), (0.26, 10.57), (0.26, 10.64), (-0.40, ZC)], -0.4)
    xe = pianta[0][0]
    box(PF, *X(s, XE - 0.1, xe + 0.03), FONDO, 10.15, FF - 0.62, FF + 0.02)
    # tetto e archi rampanti
    q = [(NAV - 0.1, FF - 0.1)] + [(x - 0.3, d) for x, d in pianta[:-1]] + [(NAV - 0.1, pianta[-1][1] + 0.1)]
    lastra(TT, [(s * x, d) for x, d in q], 9.95, 10.29)
    arco_ = curva([(10.0, 10.72), (8.7, 10.92), (7.2, 11.45), (5.8, 12.35), (4.7, 13.35), (NAV - 0.05, 14.1)], 3)
    for r in STRISCE[1:]:
        if s < 0 or r < 20:
            prisma(IN, [(s * x, z) for x, z in [(NAV - 0.05, 10.2), (10.0, 10.2)] + arco_], -r - 0.22, -r + 0.22)


def navata():
    for s in (-1, 1):
        base = lato(s, NAV, 0.0)
        fori = []
        for r in (4.2, 9.4, 14.6, 19.0):
            f = contorno_arco(s * r, 0.95, 11.9, 12.75, 12)
            fori.append((f, None))
            prisma(VE, scala_foro(f, 0.05), -0.55, -0.42)
            for q in (-0.32, 0.32):
                box(LF, s * r + q - 0.03, s * r + q + 0.03, 11.9, 13.6, -0.43, -0.37)
            box(LF, s * r - 0.95, s * r + 0.95, 12.72, 12.78, -0.43, -0.375)
        solido(IN, rett(*X(s, 1.40, 29.0), 10.2, ZN - 0.1), fori, -0.45, 0.0)
        kit.frame[:] = base
        box(BU, *X(s, NAV - 1.2, NAV - 0.6), 11.5, 14.2, -21.0, -1.6)
    lastra(IN, ABSIDE, FONDO, ZN - 0.1)
    box(IN, -NAV, -NAV + 0.4, 7.5, 10.3, -28.95, -22.5)     # il muro della navata fra la navatella nord e la sagrestia
    lastra(TT, [(-NAV + 0.1, RS + 0.1), (NAV - 0.1, RS + 0.1)] + [(x * 0.97, d + (0.15 if d < -36 else 0.0)) for x, d in ABSIDE], ZN - 0.5, ZN - 0.06)
    giro = [(NAV, RS)] + ABSIDE + [(-NAV, RS)]
    corsa(SC, giro, [(0.0, ZN - 0.32), (0.05, ZN - 0.28), (0.05, ZN - 0.18), (0.12, ZN - 0.12), (0.12, ZN - 0.03), (-0.35, ZN)], -0.35)
    corsa(SB, ABSIDE[1:-1], [(0.05, FONDO), (0.05, 0.0), (0.0, 0.03)], -0.1)
    for p, q in zip(ABSIDE[1:4], ABSIDE[2:5]):              # le tre finestre dell'abside
        w, base = su_faccia(p, q)
        f = rett(-0.55, 0.55, 10.6, 11.8)
        anello(MO, f, scala_foro(f, 0.14), [(0, -0.05), (0, 0.05), (1, 0.05), (1, -0.05)])
        box(VE, -0.6, 0.6, 10.55, 11.85, -0.1, 0.02)
        box(FE, -0.015, 0.015, 10.6, 11.8, 0.0, 0.04)
        box(FE, -0.55, 0.55, 11.185, 11.215, 0.0, 0.039)
        kit.frame[:] = base
    # sagrestia a nord
    zs = 8.2
    pl = [(-x, d) for x, d in SAGR]
    lastra(IN, pl, FONDO, zs - 0.1)
    giro = spec(-1, SAGR[:5])
    corsa(SC, giro, [(0.0, zs - 0.22), (0.07, zs - 0.16), (0.12, zs - 0.10), (0.12, zs - 0.02), (-0.35, zs)], -0.35)
    corsa(SB, giro, [(0.04, FONDO), (0.04, 0.0), (0.0, 0.03)], -0.1)
    lastra(TT, [(x * 0.96 if x < -5 else x, d) for x, d in pl], zs - 0.4, zs - 0.09)
    w, base = su_faccia(*[(-x, d) for x, d in (SAGR[4], SAGR[3])])
    for c in (-0.95, 1.05):
        f = rett(c - 0.38, c + 0.38, 4.3, 5.4)
        anello(MO, f, scala_foro(f, 0.10), [(0, -0.05), (0, 0.04), (1, 0.04), (1, -0.05)])
        box(VE, c - 0.42, c + 0.42, 4.26, 5.44, -0.1, 0.015)
    kit.frame[:] = base


# ---- campanile -------------------------------------------------------------------------------------------------------------------
def smussato(h, c=TS):
    """pianta quadrata con gli angoli tagliati, chiusa: comincia e finisce a metà del lato dietro."""
    q = [(-h + c, -h), (-h, -h + c), (-h, h - c), (-h + c, h), (h - c, h), (h, h - c), (h, -h + c), (h - c, -h)]
    return [(TX, TD - h)] + [(TX + x, TD + d) for x, d in q] + [(TX, TD - h)]


def ottagono(a):
    r = a / math.cos(math.pi / 8)
    o = [(TX + r * math.sin(t), TD + r * math.cos(t)) for t in (-7 * math.pi / 8 + math.pi / 4 * k for k in range(8))]
    return [(TX, TD - a)] + o + [(TX, TD - a)]


def facce(pianta, fai):
    """chiama fai(i, mezza larghezza) su ogni faccia di una pianta chiusa che comincia a metà del lato dietro."""
    p = pianta[1:-1]
    for i in range(len(p)):
        w, base = su_faccia(p[i], p[(i + 1) % len(p)])
        fai(i, w)
        kit.frame[:] = base


def campanile():
    z1, z2, zm = 15.60, 16.72, 20.60
    # base: cantonali di pietra e specchi bianchi, con l'oculo a sud
    lastra(IN, smussato(TH - 0.04)[1:-1], 10.2, z1)

    def sotto(i, w):
        for s in (-1, 1) if w > 1 else ():
            box(PT, *X(s, w - 0.42, w + 0.005), 10.3, z1, -0.1, 0.0)
        if w < 1:
            box(PT, -w - 0.005, w + 0.005, 10.3, z1, -0.1, 0.0)
        else:
            box(PT, -w + 0.4, w - 0.4, z1 - 0.55, z1, -0.1, 0.0)
        if i == 5:
            tornito(MO, 0.0, 12.55, [(0.42, -0.02), (0.60, 0.02), (0.66, 0.06), (0.78, 0.06), (0.78, -0.08), (0.42, -0.08)], 28)
            kit.disc(VE, 0.0, 12.55, 0.45, -0.08, -0.03, 20)
    facce(smussato(TH), sotto)
    corsa(MO, smussato(TH), [(0.0, z1 - 0.10), (0.06, z1 - 0.06), (0.12, z1 + 0.02), (0.12, z1 + 0.09), (0.0, z1 + 0.16)], -0.3)
    h = TH - 0.03

    def cella(i, w):
        if w < 1:
            box(PT, -w - 0.01, w + 0.01, z1, zm - 0.5, -0.45, 0.0)
            return
        foro, basso = contorno_arco(0.0, 0.49, z2 + 0.02, 18.16, 14), rett(-0.52, 0.52, z1 + 0.28, z2 - 0.20)
        solido(PT, rett(-w, w, z1, zm - 0.5), [(foro, None), (basso, None)], -0.42, 0.0)
        for k in range(5):
            balaustro(-0.40 + 0.20 * k, -0.14, z1 + 0.28, z2 - 0.20, 0.062)
        anello(MO, scala_foro(foro, -0.006), scala_foro(foro, 0.20), [(0, -0.2), (0, 0.025), (0.85, 0.025), (0.88, 0.06), (1, 0.06), (1, -0.03)])
        for s in (-1, 1):
            box(MO, *X(s, 0.68, w + 0.01), 18.02, 18.12, -0.05, 0.045)
        box(MO, -0.09, 0.09, 18.64, 18.96, -0.05, 0.085)
    facce(smussato(h), cella)
    corsa(MO, smussato(h), [(0.0, z2 - 0.16), (0.04, z2 - 0.12), (0.09, z2 - 0.05), (0.09, z2 + 0.01), (0.0, z2 + 0.02)], -0.12)
    lastra(PT, smussato(h)[1:-1], z1 - 0.1, z1 + 0.25)
    corsa(PT, smussato(h), [(0.0, 19.42), (0.03, 19.45), (0.03, 19.52), (0.0, 19.54)], -0.1)
    corsa(MO, smussato(h), [(0.0, 19.98), (0.06, 20.03), (0.08, 20.10), (0.08, 20.22), (0.14, 20.25), (0.30, 20.33), (0.34, 20.36), (0.34, 20.44)], -0.4)
    dentelli(smussato(h), 20.12, 20.21, 0.12, 0.13)
    corsa(SC, smussato(h), [(0.34, 20.435), (0.40, 20.48), (0.46, 20.55), (0.46, 20.59), (-0.4, zm + 0.07)], -0.4)
    lastra(PT, smussato(h - 0.05)[1:-1], 20.0, zm + 0.05)
    campana(TX, TD + 0.95, 17.15, 0.46)
    box(LF, TX - 1.5, TX + 1.5, 18.20, 18.36, TD + 0.88, TD + 1.02)
    lanterna(zm + 0.03)


def campana(x, d, z, r):
    lathe(BZ, x, d, z, [(0.0, r), (0.06, r * 1.02), (0.18, r * 0.86), (0.42, r * 0.68), (0.78, r * 0.60), (0.98, r * 0.50), (1.06, r * 0.28), (1.12, r * 0.10)], seg=16)


def lanterna(z0):
    a, zb, zt = 1.78, 21.84, 24.85

    def faccia(i, w):
        foro, basso = contorno_arco(0.0, 0.37, zb + 0.02, 23.37, 12), rett(-0.40, 0.40, z0 + 0.28, zb - 0.20)
        solido(PT, rett(-w, w, z0 - 0.1, zt), [(foro, None), (basso, None)], -0.30, 0.0)
        for k in range(4):
            balaustro(-0.285 + 0.19 * k, -0.12, z0 + 0.28, zb - 0.20, 0.058)
        anello(MO, scala_foro(foro, -0.006), scala_foro(foro, 0.10), [(0, -0.12), (0, 0.02), (1, 0.02), (1, -0.03)])
    o = ottagono(a)
    facce(o, faccia)
    corsa(MO, o, [(0.0, z0 - 0.05), (0.06, z0), (0.06, z0 + 0.12), (0.0, z0 + 0.16)], -0.1)
    corsa(MO, o, [(0.0, zb - 0.17), (0.05, zb - 0.12), (0.12, zb - 0.06), (0.12, zb + 0.0), (0.0, zb + 0.02)], -0.12)
    corsa(MO, o, [(0.0, 24.08), (0.035, 24.11), (0.035, 24.18), (0.0, 24.20)], -0.1)
    corsa(MO, o, [(0.0, 24.70), (0.06, 24.76), (0.08, 24.82), (0.08, 24.95), (0.16, 25.0), (0.36, 25.12), (0.42, 25.18), (0.42, 25.27)], -0.35)
    dentelli(o, 24.84, 24.94, 0.11, 0.13)
    corsa(SC, o, [(0.42, 25.265), (0.48, 25.32), (0.53, 25.40), (0.53, 25.45), (-0.3, 25.62)], -0.35)
    lastra(PT, ottagono(a - 0.25)[1:-1], 24.6, 25.0)
    corsa(PT, ottagono(1.74), [(0.0, 25.50), (0.0, 26.12), (0.05, 26.15), (0.05, 26.22)], -0.3)
    campana(TX, TD, 22.0, 0.34)
    box(LF, TX - 1.6, TX + 1.6, 23.02, 23.14, TD - 0.05, TD + 0.05)
    cupola(26.20)


CUPOLA = curva([(1.80, 0.0), (1.82, 0.30), (1.76, 0.80), (1.60, 1.36), (1.34, 1.95), (1.00, 2.50), (0.62, 2.95), (0.34, 3.22)], 3)


def cupola(z0):
    """otto spicchi: strisce a V di maiolica verde e bianca, costoloni di pietra, una fila di smerli in basso."""
    k8, m, lung = math.cos(math.pi / 8), len(CUPOLA), [0.0]
    for p, q in zip(CUPOLA, CUPOLA[1:]):
        lung.append(lung[-1] + math.dist(p, q))

    def punto(k, u, v, e):
        """spicchio k, u da -1 a 1 lungo la faccia, v da 0 a 1 salendo, e = spessore."""
        s = v * lung[-1]
        i = max(0, min(m - 2, next((i for i in range(m - 1) if lung[i + 1] >= s - 1e-9), m - 2)))
        t = (s - lung[i]) / (lung[i + 1] - lung[i])
        (ra, za), (rb, zb) = CUPOLA[i], CUPOLA[i + 1]
        n = math.hypot(zb - za, ra - rb)
        r, z = ra + (rb - ra) * t + e * (zb - za) / n, za + (zb - za) * t + e * (ra - rb) / n
        c = math.pi / 4 * k
        x = r * math.tan(math.pi / 8) * u
        return kit.P(TX + r * math.sin(c) + x * math.cos(c), z0 + z, TD + r * math.cos(c) - x * math.sin(c))

    v = []
    for r, z in CUPOLA:
        v += [kit.P(TX + r / k8 * math.sin(t), z0 + z, TD + r / k8 * math.cos(t)) for t in (math.pi / 8 + math.pi / 4 * j for j in range(8))]
    f = [[i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j] for i in range(m - 1) for j in range(8)]
    kit.add(MB, v, f + [list(range(8))[::-1], list(range((m - 1) * 8, m * 8))])
    file_ = 10
    for k in range(8):
        for s in (-1, 1):
            for j in range(-2, file_):
                b, n, giro = 0.045 + j / file_, 4, []
                for i in range(n + 1):
                    u = i / n * 0.94
                    v0, v1 = (max(0.045, min(0.99, b + 0.19 * u + q)) for q in (0.0, 0.052))
                    giro.append([punto(k, s * u, v0, -0.02), punto(k, s * u, v1, -0.02), punto(k, s * u, v1, 0.016), punto(k, s * u, v0, 0.016)])
                vv = [p for g in giro for p in g]
                ff = [[4 * i + q, 4 * i + 4 + q, 4 * i + 4 + (q + 1) % 4, 4 * i + (q + 1) % 4] for i in range(n) for q in range(4)] + [[0, 1, 2, 3], [4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n]]
                vv, ff = scultura._salda(vv, ff)
                if len(vv) > 5:
                    kit.add(MV, vv, ff)
        w, base = su_faccia(*[(TX + 1.86 / k8 * math.sin(t), TD + 1.86 / k8 * math.cos(t)) for t in (math.pi / 4 * k - math.pi / 8, math.pi / 4 * k + math.pi / 8)])
        for i in range(5):                                 # smerli
            c = -w + 2 * w * (i + 0.5) / 5
            prisma(MB, [(c - 0.13, z0 + 0.20), (c - 0.13, z0 + 0.09), (c, z0 - 0.02), (c + 0.13, z0 + 0.09), (c + 0.13, z0 + 0.20)], -0.12, 0.0)
        kit.frame[:] = base
        c = math.pi / 4 * k + math.pi / 8                  # costoloni
        q = [(TX + r / k8 * math.sin(c), z0 + z, TD + r / k8 * math.cos(c)) for r, z in CUPOLA[::3]]
        for p, e in zip(q, q[1:]):
            tube(PT, p, e, 0.055, seg=5)
    lathe(PT, TX, TD, z0 + 3.12, [(0.0, 0.46), (0.08, 0.40), (0.14, 0.30), (0.62, 0.27), (0.68, 0.32), (0.74, 0.44), (0.82, 0.46), (0.86, 0.40), (1.02, 0.26), (1.14, 0.20), (1.20, 0.10), (1.30, 0.03)], seg=8)
    tube(FE, (TX, z0 + 4.35, TD), (TX, 32.5, TD), 0.020, 0.012, seg=5)
    lontana(FE, rett(TX - 0.02, TX + 0.02, z0 + 4.35, 32.4), TD - 0.02, TD + 0.02)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def masse():
    def f():
        box(PF, -XE, XE, FONDO, 9.0, FF, MU)
        box(PF, -4.0, 4.0, FONDO, 9.0, FF, MC)
        box(PF, -XE, XE, 9.0, 10.4, FV, -0.25)
        box(PF, -XS, XS, 9.0, 17.1, RS, DS)
        prisma(PF, [(-4.5, 17.1), (4.5, 17.1), (0.0, 18.99)], RS, DS + 0.5)
        for s in (-1, 1):
            box(PF, *X(s, 3.0, 4.0), FONDO, 9.0, MC, LI)
            box(PF, *X(s, 8.0, XE), FONDO, 9.0, MU, 0.0)
            box(PF, *X(s, 1.30, 2.06), FONDO, 4.8, MC, MC + 0.5)
            box(PF, *X(s, XE - 0.1, (SUD if s > 0 else NORD)[0][0]), FONDO, ZC, FF - 0.6, FF)
        lastra(IN, [(4.0, FF)] + SUD, FONDO, ZC)
        lastra(IN, [(-4.0, FF)] + [(-x, d) for x, d in NORD], FONDO, ZC)
        lastra(IN, [(-x, d) for x, d in SAGR], FONDO, 8.2)
        box(IN, -NAV, NAV, FONDO, ZN, -28.9, FF)
        lastra(IN, ABSIDE, FONDO, ZN)
        lastra(PT, smussato(TH)[1:-1], 10.2, 20.6)
        lastra(PT, ottagono(1.8)[1:-1], 20.5, 26.2)
        lathe(PT, TX, TD, 26.2, [(0.0, 1.85), (1.4, 1.6), (3.2, 0.3)], seg=8)
        # ringhiera: si ferma il giocatore, non lo si lascia cadere dalla rampa
        box(FE, 9.32, 11.9, SG, SG + 0.98, 1.62, 1.68)
        base = lato(1, 11.85, 0.0)
        prisma(FE, [(-1.65, SG), (1.75, SG), (7.45, -QS), (7.45, -QS + 1.0), (1.75, SG + 0.98), (-1.65, SG + 0.98)], -0.03, 0.03)
        kit.frame[:] = base
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    P0 = kit.P
    kit.P = lambda x, z, d: P0(x, z + QS, d)               # dalle quote delle misure allo zero sulla strada
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    primo_ordine(D)
    attico()
    secondo_ordine(D)
    sagrato(sol)
    fianco(D, 1, SUD)
    fianco(D, -1, NORD)
    navata()
    campanile()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join((PF, PN, PT, SB, TT, VE, BU, IN, SC, GA, LE, MV, MB))
    ob["lod1_via"] = ",".join((ST, FE, BL, GH, BZ, LT))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("cutrofiano_cm_", 1894, {
        PF: ("conci", 256, 8, 4, 0.020, 0.955, 0.012), PN: ("conci", 256, 8, 4, 0.04, 0.94, 0.05), PT: ("conci", 256, 8, 4, 0.03, 0.96, 0.05), SB: ("conci", 256, 5, 3, 0.05, 0.93, 0.07),
        MO: rumore(0.045, 0.002), SC: rumore(0.16, 0.03), ST: rumore(0.05, 0.003), IN: rumore(0.025, 0.0), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), LE: rumore(0.06, 0.0), LF: rumore(0.10, 0.0),
        VE: rumore(0.10, 0.0), FE: rumore(0.05, 0.0), BZ: rumore(0.10, 0.0), GA: rumore(0.07, 0.01), BL: rumore(0.05, 0.0), LT: rumore(0.04, 0.0), BU: rumore(0.05, 0.0), MB: rumore(0.06, 0.0), MV: rumore(0.14, 0.01)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
