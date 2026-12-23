"""
Cattedrale di Santa Maria Assunta a Ugento: chiesa del 1718-1743 con la facciata e il pronao neoclassici del 1855 (quattro colonne ioniche bianche,
trabeazione con l'iscrizione, timpano a mensole), grande timpano col vescovo Bruni in cima, transetto, coro e campanile del 1843.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/ugento_cattedrale.blend --python Modelli/ugento_cattedrale.py [-- bozza]
    blender -b Modelli/ugento_cattedrale.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme (Tools/sorgenti/ugento_cattedrale/misure.json); pianta da OpenStreetMap, tetti e campanile dalle ortofoto.
Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), z dal lastricato davanti ai gradini, d sporgenza dal muro del primo ordine.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, lato, prisma, quattro  # noqa: E402
from kit import ball, box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import GH, contorno_arco, lanterna, lontana, lontano_tornito, rett  # noqa: E402
from scultura import abaco, arco, chiocciola, corsa, lastra, muro_forato, posa  # noqa: E402

ID = "ugento_cattedrale"
P_ = "ucat_"
CF, CS, CN, FR, ME, MO, SC, CO, BA, ST, OC, IN, BZ, BR, GR, TT, VE, FE, BI, DE, LT, OM, BU = (P_ + n for n in (
    "conci_facciata", "conci_alti", "conci_navata", "fregio", "mensole", "modanature", "cornice_scura", "colonna", "base", "ornati", "ocra", "intonaco", "bronzo", "bronzo_rilievo",
    "gradino", "lastre", "vetro", "ferro", "grata", "dentelli", "lettere", "ombra", "buio"))
kit.COLORS.update({
    CF: (0.76, 0.655, 0.50), CS: (0.72, 0.635, 0.52), CN: (0.68, 0.61, 0.49), FR: (0.55, 0.485, 0.39), ME: (0.86, 0.785, 0.65), MO: (0.80, 0.71, 0.57), SC: (0.41, 0.375, 0.29), CO: (0.90, 0.885, 0.84), BA: (0.74, 0.65, 0.51),
    ST: (0.83, 0.755, 0.61), OC: (0.80, 0.63, 0.34), IN: (0.90, 0.87, 0.78), BZ: (0.215, 0.235, 0.23), BR: (0.125, 0.14, 0.135), GR: (0.71, 0.67, 0.59),
    TT: (0.66, 0.64, 0.57), VE: (0.24, 0.29, 0.31), FE: (0.13, 0.13, 0.14), BI: (0.80, 0.76, 0.66), DE: (0.74, 0.65, 0.49), LT: (0.33, 0.265, 0.18),
    OM: (0.45, 0.375, 0.27), BU: (0.07, 0.065, 0.06)})
kit.TILE.update({CF: 2.0, CS: 2.0, CN: 2.0, FR: 2.0, ME: 1.5, MO: 3.0, SC: 2.0, CO: 3.0, BA: 1.5, ST: 1.5, OC: 3.0, IN: 3.0, BZ: 1.5, BR: 1.0, GR: 2.4, TT: 3.0, VE: 1.0, FE: 1.0, BI: 1.0,
                 DE: 1.5, LT: 1.0, OM: 3.0, BU: 1.0})
A, B = (-8.15, -8.0), (8.15, -8.0)                         # il punto del luogo sta 8 m dietro la facciata

W, W2, D2 = 8.15, 8.03, -0.18                              # mezza facciata sotto e sopra; filo del muro di sopra
FF = -1.95                                                 # spessore del corpo di facciata
Z1, Z2, ZA = 10.62, 17.05, 20.05                           # cima del primo ordine, punta e vertice del timpano grande
XT, DT = 8.84, 0.57                                        # punta del timpano grande
XE, XI, DC = 4.48, 1.83, 3.27                              # assi delle colonne
XA, DA = 4.88, 3.64                                        # spigolo dell'architrave del pronao
XP, DP, ZP, ZV = 5.63, 4.38, 10.79, 12.95                  # punta e vertice del timpano del pronao
H0 = 0.48                                                  # piano del pronao (tre gradini)
NS, ND = 6.70, 7.50                                        # muri della navata a sinistra e a destra dell'asse
T0, T1, C1 = -27.3, -40.9, -49.8                           # transetto e fondo del coro
GRONDA, COLMO, BRACCI, CORO = 18.0, 20.0, 17.6, 17.2
FONDO = -6.5                                               # dietro il terreno scende di circa 5 m
S = {}


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def ruota(x, d, a):
    """gira il piano di lavoro di a attorno al punto (x, d), che diventa l'origine. Rende il piano di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    c, s = math.cos(a), math.sin(a)
    kit.frame[:] = [cx + x * ux + d * nx, cy + x * uy + d * ny, c * ux + s * nx, c * uy + s * ny, c * nx - s * ux, c * ny - s * uy]
    return prima


def rampante(mat, xt, zt, zv, prof, dietro):
    """cornice inclinata di un timpano, tagliata a piombo alle punte: prof = [(altezza rispetto alla linea di cima, d, quanto prima della punta finisce)]."""
    n = len(prof) + 2
    giro = list(prof) + [(prof[-1][0], dietro, prof[-1][2]), (prof[0][0], dietro, prof[0][2])]
    k, v = (zv - zt) / xt, []
    for q in (-1, 0, 1):
        for h, d, e in giro:
            x = q * (xt - e)
            v.append(kit.P(x, zt + (xt - abs(x)) * k + h, d))
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in (0, 1) for j in range(n)]
    kit.add(mat, v, f + [list(range(n)), list(range(2 * n, 3 * n))[::-1]])


def inclinato(mat, xt, zt, zv, x, w, h0, h1, d0, d1):
    """blocchetto sotto la cornice inclinata: mensole e dentelli."""
    k = (zv - zt) / xt
    z = lambda t: zt + (xt - abs(t)) * k
    pts = [(x - w, z(x - w) + h0), (x + w, z(x + w) + h0), (x + w, z(x + w) + h1), (x - w, z(x - w) + h1)]
    prisma(mat, pts, d0, d1)
    if mat == ME:
        lontana(mat, pts, d0, d1)


def mensola(mat, x, w, z0, z1, d0, d1):
    """mensola quadra col gola rovescia sotto."""
    s = d1 - d0
    wedge(mat, x - w, x + w, [(d0, z0), (d0 + 0.35 * s, z0), (d0 + 0.62 * s, z0 + 0.10 * (z1 - z0)), (d0 + 0.80 * s, z0 + 0.42 * (z1 - z0)), (d1, z0 + 0.50 * (z1 - z0)), (d1, z1), (d0, z1)])
    lontana(mat, rett(x - w, x + w, z0 + 0.25 * (z1 - z0), z1), d0, d1)


def griglia(mat, sagoma, x0, x1, z0, z1, passo, t, d0, d1):
    """barre bianche della grata, tagliate sull'arco: sagoma(x) = quota più alta del vano a quella x."""
    n = round((x1 - x0) / passo)
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        box(mat, x - t, x + t, z0, sagoma(x), d0, d1)
    m = int((z1 - z0) / passo)
    for j in range(m + 1):
        z = z0 + passo * j
        xs = [x0 + (x1 - x0) * i / 60 for i in range(61)]
        dentro = [x for x in xs if sagoma(x) >= z + t]
        if len(dentro) > 1:
            box(mat, dentro[0], dentro[-1], z - t, z + t, d0, d1)


# ---- facciata ------------------------------------------------------------------------------------------------------------
ARCHI = [(0.03, 8.84), (0.03, 9.02), (0.06, 9.03), (0.06, 9.19), (0.09, 9.20), (0.09, 9.29), (0.15, 9.35), (0.15, 9.40), (0.0, 9.42)]


def primo_ordine():
    for s in (-1, 1):
        box(CF, *X(s, 1.36, W), FONDO, Z1 - 0.2, FF, 0.0)
    box(CF, -1.36, 1.36, 5.37, Z1 - 0.2, FF, 0.0)
    box(CF, -1.36, 1.36, FONDO, H0 - 0.02, FF, 0.0)
    pl = [(-W, FF), (-W, 0.0), (W, 0.0), (W, FF)]
    corsa(MO, pl, [(0.0, 8.78)] + ARCHI, -0.3)
    # la cornice sta solo fuori dal pronao e gira sui fianchi
    for s in (-1, 1):
        q = [(XA - 0.1, 0.0), (W, 0.0), (W, FF)]
        q = q if s > 0 else [(-x, d) for x, d in q[::-1]]
        corsa(FR, q, [(0.0, 9.42), (0.012, 9.43), (0.012, 9.93)], -0.3)
        corsa(MO, q, [(0.0, 9.92), (0.05, 9.94), (0.05, 9.99), (0.12, 10.05), (0.17, 10.07), (0.17, 10.12)], -0.3)
        corsa(OM, q, [(0.14, 10.11), (0.14, 10.36)], -0.3)
        corsa(MO, q, [(0.60, 10.34), (0.66, 10.35), (0.66, 10.47)], -0.3)
        corsa(SC, q, [(0.66, 10.46), (0.70, 10.48), (0.75, 10.55), (0.78, 10.58), (0.78, 10.62), (-0.3, 10.68)], -0.3)
        for x in (6.20, 6.72, 7.24, 7.76, 8.29):
            mensola(ME, s * x, 0.10, 10.13, 10.35, 0.0, 0.58)
        base = lato(s, W, 0.0)
        for t in (0.35, 0.87, 1.39):
            mensola(ME, s * t, 0.10, 10.13, 10.35, 0.0, 0.58)
        kit.frame[:] = base


def lunetta():
    """finestra a mezzo tondo, con la mostra liscia e la grata bianca."""
    zc, r, R = 12.98, 1.97, 2.36
    foro = [(r * math.cos(math.pi * k / 24), zc + r * math.sin(math.pi * k / 24)) for k in range(25)]
    muro_forato(CS, -W2, W2, Z1 - 0.3, 16.60, foro, -0.75, D2)
    arco(MO, 0.0, zc, R, R, 0.12, D2 - 0.02, D2 + 0.075, n=28)
    arco(MO, 0.0, zc, R - 0.10, R - 0.10, 0.17, D2 - 0.02, D2 + 0.045, n=28)
    arco(MO, 0.0, zc, R - 0.25, R - 0.25, R - 0.25 - r + 0.01, D2 - 0.55, D2 + 0.02, n=28)
    prisma(VE, foro, -0.80, -0.62)
    griglia(BI, lambda x: zc + math.sqrt(max(0.0, r * r - x * x)), -r, r, zc, zc + r, 0.281, 0.024, -0.64, -0.55)


def secondo_ordine():
    lunetta()
    for s in (-1, 1):                                      # fianchi del corpo di facciata
        box(CS, *X(s, W2 - 0.7, W2), Z1 - 0.3, 16.7, FF, D2 - 0.7)
    box(CS, -W2, W2, 16.55, 18.3, FF, D2 - 0.02)
    pl = [(-W2, FF), (-W2, D2), (W2, D2), (W2, FF)]
    corsa(MO, pl, [(0.0, 15.74), (0.05, 15.80), (0.06, 15.86), (0.06, 15.92), (0.0, 15.94)], -0.25)
    corsa(MO, pl, [(0.0, 16.36), (0.04, 16.38), (0.08, 16.46), (0.08, 16.52)], -0.25)
    corsa(OM, pl, [(0.09, 16.51), (0.09, 16.70)], -0.25)
    corsa(MO, pl, [(0.17, 16.68), (0.24, 16.70), (0.30, 16.74), (0.62, 16.75), (0.62, 16.86)], -0.25)
    corsa(SC, pl, [(0.62, 16.85), (0.67, 16.87), (0.67, 16.93), (-0.25, 16.97)], -0.25)
    for s in (-1, 1):                                      # la gola in cima gira solo sui fianchi
        pf = [(W2, -0.25), (W2, FF)] if s > 0 else [(-W2, FF), (-W2, -0.25)]
        corsa(SC, pf, [(0.67, 16.92), (0.72, 16.97), (0.81, 17.02), (0.81, 17.06), (-0.2, 17.10)], -0.25)
    n = 146
    for i in range(n):
        x = -W2 - 0.12 + (2 * W2 + 0.24) * (i + 0.5) / n
        box(DE, x - 0.032, x + 0.032, 16.53, 16.68, D2 - 0.02, D2 + 0.165)
    for s in (-1, 1):
        base = lato(s, W2, 0.0)
        for i in range(16):
            t = 0.12 + 0.11 * i
            box(DE, *X(s, t - 0.032, t + 0.032), 16.53, 16.68, -0.02, 0.165)
        kit.frame[:] = base


def timpano():
    k = (ZA - Z2) / XT
    prisma(CS, [(-W2, 16.8), (W2, 16.8), (W2, Z2 + (XT - W2) * k - 0.3), (0.0, ZA - 0.3), (-W2, Z2 + (XT - W2) * k - 0.3)], FF, D2)
    rampante(SC, XT, Z2, ZA, [(-0.13, DT - 0.07, 0.07), (-0.10, DT - 0.03, 0.03), (-0.04, DT, 0.0), (0.0, DT, 0.0)], FF)
    rampante(MO, XT, Z2, ZA, [(-0.40, 0.12, 0.45), (-0.36, 0.20, 0.37), (-0.31, DT - 0.10, 0.10), (-0.13, DT - 0.09, 0.09)], FF + 0.05)
    rampante(OM, XT, Z2, ZA, [(-0.56, D2 + 0.09, 1.4), (-0.38, D2 + 0.09, 1.4)], FF + 0.1)
    rampante(MO, XT, Z2, ZA, [(-0.66, D2, 1.75), (-0.64, D2 + 0.05, 1.7), (-0.55, D2 + 0.08, 1.7)], FF + 0.1)
    n = 62
    for i in range(n):
        for s in (-1, 1):
            inclinato(DE, XT, Z2, ZA, s * (0.06 + 0.113 * i), 0.033, -0.55, -0.39, D2 - 0.02, D2 + 0.17)
    # il muro dietro spunta ai due lati, più alto degli spioventi
    box(CS, -8.15, 8.15, 17.0, 18.40, FF, -0.95)
    box(SC, -8.20, 8.20, 18.40, 18.47, FF - 0.05, -0.90)
    stemma_grande()


def stemma_grande():
    """stemma del vescovo Bruni: cappello coi cordoni e tre file di nappe, corona, scudo partito (santa in piedi | banda con le stelle) fra i cartocci,
    due testine d'angelo con le ali. Posizioni ricalcate dalla foto: q(px, py) = punto del ritaglio a 382 pixel per metro."""
    d = D2
    q = lambda px, py: ((px - 428) / 382, 17.18 + (850 - py) / 382)
    if "bruni" not in S:
        s = lambda px, py, y: ((px - 428) / 382, (850 - py) / 382, y)
        g = [("u", s(428, 118, 0.10), (0.36, 0.13, 0.17)), ("u", s(428, 150, 0.17), (0.33, 0.075, 0.15)), ("u", s(428, 80, 0.10), (0.21, 0.15, 0.13)),
             ("t", s(428, 335, 0.07), s(428, 285, 0.08), 0.11, 0.15), ("t", s(428, 290, 0.08), s(428, 262, 0.08), 0.17, 0.18)]
        g += [("c", s(428 + e * 66, 285, 0.12 - 0.05 * abs(e)), s(428 + e * 78, 240 - 16 * (e == 0), 0.12 - 0.05 * abs(e)), 0.035, 0.03) for e in (-1, -0.5, 0, 0.5, 1)]
        g += [("b", s(432, 480, 0.02), (0.365, 0.36, 0.06)), ("u", s(432, 615, 0.02), (0.33, 0.13, 0.07))]
        # santa in piedi sulla nuvola; stelle e banda a destra
        g += [("c", s(370, 580, 0.10), s(375, 460, 0.11), 0.085, 0.06), ("u", s(375, 390, 0.12), (0.05, 0.062, 0.05)), ("c", s(345, 470, 0.13), s(400, 450, 0.15), 0.03, 0.03),
              ("c", s(352, 580, 0.12), s(385, 440, 0.13), 0.03, 0.02)]
        g += [("u", s(x, 602, 0.09), (0.05, 0.04, 0.04)) for x in (335, 365, 395)] + [("u", s(x, y, 0.09), (0.045, 0.045, 0.03)) for x, y in ((462, 465), (508, 518), (512, 575))]
        for l in (-1, 1):
            x = lambda v: 428 + l * v
            # testina: guance, fronte, naso, capelli
            c = 78
            g += [("u", s(x(c), 705, 0.13), (0.125, 0.15, 0.13)), ("u", s(x(c), 735, 0.19), (0.085, 0.075, 0.085)), ("u", s(x(c), 712, 0.27), (0.022, 0.04, 0.03))]
            g += [("u", s(x(c) + k * 16, 690, 0.255), (0.024, 0.012, 0.012)) for k in (-1, 1)] + [("u", s(x(c), 738, 0.262), (0.035, 0.012, 0.014))]
            g += [("u", s(x(c) + 46 * math.cos(v), 690 - 46 * math.sin(v), 0.12), (0.05, 0.05, 0.08)) for v in (0.1, 0.6, 1.1, 1.6, 2.1, 2.6, 3.1)]
            g += [("u", s(x(c + 60), 755, 0.07), (0.13, 0.20, 0.08)), ("u", s(x(40), 795, 0.06), (0.15, 0.13, 0.09))]
            for k in range(6):                             # penne
                g.append(("c", s(x(150), 700 + 22 * k, 0.05), s(x(365 - 9 * k * k * 0.75 - 6 * k), 688 + 27 * k, 0.05), 0.040, 0.030))
            g += [("c", s(x(150), 690, 0.08), s(x(362), 676, 0.06), 0.035, 0.028)]
            # nappe: 1, 2, 3
            for y, xs in ((335, (278,)), (490, (258, 304)), (650, (236, 286, 336))):
                for v in xs:
                    g += [("u", s(x(v), y - 36, 0.05), (0.045, 0.035, 0.04)), ("t", s(x(v), y - 30, 0.05), s(x(v), y + 22, 0.05), 0.038, 0.062)]
        S["bruni"] = scultura.scolpisci("stemma_bruni", g, 0.0145, 5200, 1)
    posa(ST, S["bruni"], 0.0, 17.18, d, 1.0)
    na = lambda pts, w, e=0.06, s=0.0: scultura.nastro(ST, [q(*p) for p in pts], w, d + s - 0.01, d + s + e)
    na([(292, 345), (292, 590), (310, 625), (350, 640), (512, 640), (552, 625), (572, 590), (572, 345), (292, 345)], 0.05, 0.075, 0.05)
    na([(428, 350), (428, 640)], 0.03, 0.055, 0.06)
    na([(456, 365), (552, 500)], 0.045, 0.05, 0.06)
    na([(440, 550), (520, 636)], 0.045, 0.05, 0.06)
    for l in (-1, 1):
        x = lambda *pts: [(428 + l * a, b) for a, b in pts]
        na(x((56, 150), (64, 190), (90, 215), (150, 238), (215, 226), (262, 208), (296, 220), (290, 244), (258, 250), (215, 226), (176, 204)), 0.030, 0.05)       # cordone annodato
        na(x((278, 244), (278, 300)), 0.030, 0.05)
        for a, b in ((278, 258), (278, 304), (258, 236), (258, 286), (304, 336)):
            y = 350 if a == 278 else 510
            na(x((a, y), (b, y + (102 if y == 350 else 102))), 0.026, 0.045)
        na(x((140, 350), (140, 318), (120, 290), (96, 296), (98, 318), (116, 322)), 0.050, 0.10)                                                               # cartocci
        na(x((128, 285), (180, 266), (222, 268), (236, 290), (220, 330), (214, 390), (190, 425), (168, 436)), 0.060, 0.085)
        na(x((222, 470), (205, 450), (178, 462), (168, 500), (166, 560), (190, 590), (206, 578)), 0.050, 0.075)
        na(x((206, 575), (180, 610), (140, 625), (120, 650)), 0.060, 0.07)
    for pts, e in (([(-0.45, 17.22), (0.45, 17.22), (0.95, 17.64), (0.30, 17.80), (-0.30, 17.80), (-0.95, 17.64)], 0.12), ([(-0.36, 17.75), (0.36, 17.75), (0.38, 18.52), (-0.38, 18.52)], 0.09),
                   ([(-0.20, 18.52), (0.20, 18.52), (0.23, 18.80), (-0.23, 18.80)], 0.12), ([(-0.36, 18.98), (0.36, 18.98), (0.18, 19.30), (-0.18, 19.30)], 0.20)):
        lontana(ST, pts, d, d + e)
    for l in (-1, 1):
        lontana(ST, [(l * 0.36, 17.78), (l * 0.88, 17.68), (l * 0.68, 18.70), (l * 0.55, 18.70)][::l], d, d + 0.03, False)


# ---- portale -------------------------------------------------------------------------------------------------------------
def portale():
    # mostra a due fasce, fregio con la dedica, cornice su due mensoloni
    for e, w, p in ((0.0, 0.24, 0.06), (0.22, 0.20, 0.11)):
        a, b = 1.36 + e, 1.36 + e + w
        for s in (-1, 1):
            box(MO, *X(s, a, b), H0, 5.37 + e + w, -0.35, p)
        box(MO, -a, a, 5.37 + e, 5.37 + e + w, -0.35, p)
    box(MO, -1.86, 1.86, 5.80, 5.90, -0.1, 0.16)
    box(CF, -1.80, 1.80, 5.90, 6.52, -0.1, 0.07)
    for s in (-1, 1):
        box(CF, *X(s, 1.80, 2.22), 5.0, 6.55, -0.1, 0.03)
        x = s * 2.03
        wedge(MO, x - 0.13, x + 0.13, [(0.0, 5.12), (0.10, 5.16), (0.13, 5.30), (0.12, 5.75), (0.20, 6.05), (0.36, 6.28), (0.42, 6.45), (0.42, 6.55), (0.0, 6.55)])
        for z, r, e in ((6.34, 0.17, 0.24), (5.34, 0.10, 0.07)):   # riccioli sui fianchi del mensolone
            for q in (-1, 1):
                base = ruota(x + q * 0.13, 0.0, q * math.pi / 2)
                chiocciola(ST, -q * e, z, r, -0.02, 0.025, q, 1.5, 0.28)
                kit.frame[:] = base
        for q in (-1, 0, 1):                               # foglia pendente
            ball(ST, x + q * 0.07, 5.10 - 0.05 * (q == 0), 0.07, 0.06, 6)
    pl = [(-2.25, -0.05), (-2.25, 0.08), (2.25, 0.08), (2.25, -0.05)]
    corsa(MO, pl, [(0.0, 6.52), (0.05, 6.58), (0.10, 6.64), (0.10, 6.68), (0.34, 6.70), (0.34, 6.82), (0.37, 6.84), (0.43, 6.94), (0.44, 7.04), (-0.1, 7.10)], -0.1)
    arco(MO, 0.0, 7.10, 1.75, 0.60, 0.05, -0.05, 0.018, n=20)
    for t, z, h, w in (("D. O. M.", 6.40, 0.09, 0.5), ("B. MARIÆ VIRGINI IN COELUM ASSUMPTÆ", 6.26, 0.09, 1.0), ("DIVOQ. VINCENTIO L. ET MARTYRI", 6.13, 0.09, 0.86), ("SACRUM", 6.01, 0.08, 0.3)):
        kit.inscription(t, -w, w, z, h, 0.075, LT, res=2)
    porta()


def porta():
    """porta di bronzo a due battenti: borchie, losanghe col fiore, rosette agli angoli."""
    d = -0.24
    box(BU, -1.40, 1.40, H0 - 0.05, 5.42, d - 0.4, d - 0.08)
    lontana(BZ, rett(-1.36, 1.36, H0, 5.37), 0, d + 0.02, False)
    for s in (-1, 1):
        box(BZ, *X(s, 0.015, 1.36), H0, 5.37, d - 0.12, d)
        box(BR, *X(s, 0.0, 0.035), H0, 5.37, d - 0.02, d + 0.03)
        c, w = s * 0.70, 0.50
        for z0, z1 in ((3.79, 5.20), (2.92, 3.62), (1.35, 2.75)):
            zc, h = (z0 + z1) / 2, (z1 - z0) / 2
            for a, b, e, f in ((-w, w, z0, z0 + 0.03), (-w, w, z1 - 0.03, z1), (-w, -w + 0.03, z0, z1), (w - 0.03, w, z0, z1)):
                box(BR, c + a, c + b, e, f, d - 0.01, d + 0.022)
            n = max(4, round(2 * h / 0.10))
            for i in range(n):
                for q in (-1, 1):
                    box(BR, c + q * (w + 0.055) - 0.022, c + q * (w + 0.055) + 0.022, z0 + 2 * h * (i + 0.5) / n - 0.022, z0 + 2 * h * (i + 0.5) / n + 0.022, d - 0.01, d + 0.03)
            for i in range(10):
                for z in (z0 - 0.055, z1 + 0.055):
                    x = c - w + 2 * w * (i + 0.5) / 10
                    box(BR, x - 0.022, x + 0.022, z - 0.022, z + 0.022, d - 0.01, d + 0.03)
            los = [(c - w * 0.80, zc), (c, zc - h * 0.86), (c + w * 0.80, zc), (c, zc + h * 0.86), (c - w * 0.80, zc)]
            for p, q in zip(los, los[1:]):
                scultura.nastro(BR, [p, q], 0.035, d - 0.01, d + 0.028)
            k = min(1.0, h / 0.62)
            box(BR, c - 0.055, c + 0.055, zc - 0.055, zc + 0.055, d, d + 0.05)
            for j in range(4):
                u = math.pi / 2 * j
                a, b = 0.155 * (1 if j % 2 == 0 else 1.25 * k), 0.075
                arco(BR, c + a * math.cos(u), zc + a * math.sin(u), b, b * (1 if j % 2 == 0 else 1.2 * k), 0.018, d - 0.01, d + 0.026, 12, 2 * math.pi)
            for q in (-1, 1):
                for r in (-1, 1):
                    lathe_piatto(BR, c + q * w * 0.76, zc + r * h * 0.76, d, 0.055)


def lathe_piatto(mat, x, z, d, r):
    """borchia tonda bassa."""
    kit.disc(mat, x, z, r, d - 0.01, d + 0.022, 10)


# ---- pronao --------------------------------------------------------------------------------------------------------------
def voluta(x, z, d, r, s, a):
    """ricciolo ionico, girato di a verso lo spigolo."""
    base = ruota(x, d, a)
    kit.disc(ST, 0.0, z, r * 0.97, -0.16, -0.035, 14)
    chiocciola(ST, 0.0, z, r, -0.06, 0.012, s, 2.0, 0.24)
    kit.disc(ST, 0.0, z, r * 0.20, -0.05, 0.02, 8)
    kit.frame[:] = base


def faccia_capitello(m, zs):
    """un lato del capitello nel piano di lavoro che passa per l'asse della colonna: canale, ovoli, fiore sull'abaco. m = distanza del piano dall'asse."""
    zv = zs - 0.35
    for q in (-1, 1):
        voluta(q * 0.445, zv, m + 0.035, 0.232, -q, q * 0.42)
    box(ST, -0.36, 0.36, zs - 0.27, zs - 0.10, m - 0.25, m - 0.045)
    for k in range(5):
        ball(ST, (k - 2) * 0.115, zs - 0.33, m - 0.05 - 0.02 * abs(k - 2), 0.052, 6)
    ball(ST, 0.0, zs - 0.07, m - 0.02, 0.085, 8)
    for q in (-1, 1):
        ball(ST, q * 0.075, zs - 0.13, m - 0.025, 0.055, 6)
        scultura.nastro(ST, [(q * 0.24, zs - 0.13), (q * 0.34, zs - 0.20), (q * 0.30, zs - 0.30)], 0.035, m - 0.06, m - 0.015)


def capitello(x, d, zs):
    abaco(ST, x, d, zs - 0.11, zs - 0.045, 0.63, 0.24)
    abaco(ST, x, d, zs - 0.05, zs + 0.01, 0.67, 0.22)
    lathe(ST, x, d, zs - 0.58, [(0.0, 0.40), (0.03, 0.43), (0.07, 0.43), (0.10, 0.40), (0.16, 0.41), (0.24, 0.47), (0.31, 0.44), (0.48, 0.42)], seg=20)
    for k in range(4):
        base = ruota(x, d, math.pi / 2 * k)
        faccia_capitello(0.47, zs)
        kit.frame[:] = base
    lontano_tornito(ST, x, d, [(zs - 0.60, 0.42), (zs - 0.40, 0.72), (zs - 0.10, 0.66), (zs, 0.86)], 4)


def colonna(x, d):
    z0, zs = H0, 9.05
    r0, r1 = 0.485, 0.405
    box(BA, x - 0.715, x + 0.715, z0 - 0.02, z0 + 0.20, d - 0.715, d + 0.715)
    lathe(BA, x, d, z0 + 0.20, [(0.0, 0.64), (0.03, 0.68), (0.09, 0.70), (0.15, 0.68), (0.18, 0.63), (0.21, 0.61), (0.25, 0.585), (0.28, 0.60), (0.33, 0.62), (0.37, 0.60), (0.40, 0.55), (0.42, 0.52), (0.45, r0 + 0.01)], seg=24)
    za, zb = z0 + 0.64, zs - 0.57
    lathe(CO, x, d, za, [((zb - za) * t, r0 - (r0 - r1) * max(0.0, (t - 0.25) / 0.75) ** 1.6) for t in (0.0, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0)], seg=24)
    capitello(x, d, zs)


def lesena(s):
    """dietro le colonne d'angolo, sul muro."""
    x, p, zs = s * 4.48, 0.24, 9.05
    box(CF, x - 0.45, x + 0.45, H0, 8.9, -0.05, p)
    corsa(BA, [(x - 0.45, 0.0), (x - 0.45, p), (x + 0.45, p), (x + 0.45, 0.0)],
          [(0.13, H0 - 0.02), (0.13, H0 + 0.20), (0.11, H0 + 0.21), (0.13, H0 + 0.29), (0.10, H0 + 0.37), (0.05, H0 + 0.44), (0.08, H0 + 0.50), (0.05, H0 + 0.58), (0.0, H0 + 0.63)], -0.05)
    box(ST, x - 0.62, x + 0.62, zs - 0.11, zs + 0.01, -0.05, p + 0.16)
    box(ST, x - 0.45, x + 0.45, zs - 0.58, zs - 0.50, -0.05, p + 0.03)
    base = ruota(x, 0.0, 0.0)
    faccia_capitello(p + 0.10, zs)
    kit.frame[:] = base
    lontana(ST, [(x - 0.66, zs), (x - 0.66, zs - 0.5), (x + 0.66, zs - 0.5), (x + 0.66, zs)], 0.0, p + 0.14)


def gradini():
    for k, (x, d) in enumerate(((5.56, 5.03), (5.80, 5.38), (6.02, 5.73))):
        z = H0 - 0.16 * k
        for m, e, z0, z1 in ((GR, 0.03, FONDO if k == 2 else -0.4, z - 0.05), (GR, 0.0, z - 0.05, z)):
            box(m, -x + e, x - e, z0 if z0 != FONDO else -0.6, z1, -0.02, d - e)
    # rampa per le carrozzine sul fianco sinistro, con la ringhiera
    box(GR, -8.05, -5.50, -0.6, H0 - 0.005, 0.0, 1.55)
    wedge(GR, -8.05, -6.75, [(1.5, -0.6), (1.5, H0 - 0.005), (6.2, 0.0), (6.2, -0.6)])
    z = lambda d: H0 * min(1.0, max(0.0, (6.2 - d) / 4.7))
    for x, dd in ((-8.0, (0.15, 1.5, 2.7, 3.9, 5.0, 6.05)), (-6.80, (1.5, 2.7, 3.9, 5.0, 6.05))):
        for d in dd:
            tube(FE, (x, z(d) - 0.05, d), (x, z(d) + 0.95, d), 0.02, seg=6)
        for h in (0.50, 0.95):
            for p, q in zip(dd, dd[1:]):
                tube(FE, (x, z(p) + h, p), (x, z(q) + h, q), 0.02, seg=6)
    for h in (0.50, 0.95):
        tube(FE, (-6.80, H0 + h, 1.5), (-5.75, H0 + h, 1.5), 0.02, seg=6)
    tube(FE, (-5.75, H0 - 0.05, 1.5), (-5.75, H0 + 0.95, 1.5), 0.02, seg=6)


def pronao():
    gradini()
    for x in (-XE, -XI, XI, XE):
        colonna(x, DC)
    for s in (-1, 1):
        lesena(s)
    # trabeazione: anima su tre lati, architrave a fasce, fregio, cornice a mensole
    di = 2 * DC - DA
    xi = 2 * XE - XA
    box(CF, -XA, XA, 9.05, 10.55, di, DA)
    for s in (-1, 1):
        box(CF, *X(s, xi, XA), 9.05, 10.55, -0.05, di + 0.1)
    pl = [(-XA, -0.05), (-XA, DA), (XA, DA), (XA, -0.05)]
    corsa(MO, pl, [(0.0, 9.055), (0.0, 9.20), (0.025, 9.21), (0.025, 9.36), (0.05, 9.37), (0.05, 9.46), (0.10, 9.52), (0.12, 9.55), (0.12, 9.60), (0.0, 9.62)], -0.2)
    corsa(MO, pl, [(0.0, 10.03), (0.04, 10.05), (0.05, 10.10), (0.12, 10.15), (0.16, 10.18), (0.16, 10.22)], -0.2)
    corsa(OM, pl, [(0.13, 10.21), (0.13, 10.46)], -0.2)
    corsa(MO, pl, [(0.60, 10.44), (0.64, 10.45), (0.64, 10.58)], -0.2)
    corsa(SC, pl, [(0.64, 10.57), (0.67, 10.59), (0.67, 10.64), (-0.2, 10.68)], -0.2)
    for s in (-1, 1):
        pf = [(XA, 3.8), (XA, -0.05)] if s > 0 else [(-XA, -0.05), (-XA, 3.8)]
        corsa(SC, pf, [(0.67, 10.63), (0.70, 10.68), (0.75, 10.75), (0.75, 10.79), (-0.2, 10.84)], -0.2)
    for i in range(19):
        mensola(ME, -4.93 + 9.86 * i / 18, 0.105, 10.23, 10.45, DA, DA + 0.56)
    for s in (-1, 1):
        base = lato(s, XA, 0.0)
        for i in range(7):
            mensola(ME, s * (-DA + 0.12 + 0.54 * i), 0.105, 10.23, 10.45, 0.0, 0.56)
        kit.frame[:] = base
    kit.inscription("TEMPLI HVIVS TVRRIS A.D. MDCCCXLIII FRONS PRONAVMQ. A.D. MDCCCLV CONSTRVEBANTVR", -4.62, 1.95, 9.82, 0.24, DA + 0.006, LT, res=3)
    kit.inscription("FRANCISCO BRVNI EPO", 2.40, 4.60, 9.82, 0.24, DA + 0.006, LT, res=3)
    # timpano
    k = (ZV - ZP) / XP
    prisma(CF, [(-XA, 10.6), (XA, 10.6), (XA, ZP + (XP - XA) * k - 0.3), (0.0, ZV - 0.3), (-XA, ZP + (XP - XA) * k - 0.3)], DA - 0.5, DA)
    rampante(SC, XP, ZP, ZV, [(-0.15, DP - 0.08, 0.08), (-0.11, DP - 0.03, 0.03), (-0.04, DP, 0.0), (0.0, DP, 0.0)], D2 - 0.05)
    rampante(MO, XP, ZP, ZV, [(-0.32, DA + 0.55, 0.2), (-0.30, DP - 0.11, 0.11), (-0.15, DP - 0.10, 0.10)], D2 - 0.05)
    rampante(OM, XP, ZP, ZV, [(-0.56, DA + 0.13, 1.3), (-0.31, DA + 0.13, 1.3)], DA - 0.4)
    rampante(MO, XP, ZP, ZV, [(-0.78, DA, 1.95), (-0.75, DA + 0.05, 1.9), (-0.68, DA + 0.06, 1.7), (-0.60, DA + 0.15, 1.5), (-0.55, DA + 0.16, 1.4)], DA - 0.3)
    for i in range(9):
        for s in (-1, 1):
            inclinato(ME, XP, ZP, ZV, s * (0.58 + 0.545 * i), 0.105, -0.54 if i < 8 else -0.46, -0.31, DA, DA + 0.55)
    for q in (-1, 0, 1):                                   # foglia nel vertice
        ball(ST, q * 0.09, ZV - 0.47 - 0.05 * abs(q), DA + 0.46, 0.085, 7)
    ball(ST, 0.0, ZV - 0.60, DA + 0.46, 0.07, 7)
    stemma_piccolo()
    # soffitto
    box(IN, -XA + 0.1, XA - 0.1, 9.62, 9.72, -0.05, di + 0.1)
    inte = [(-xi, 0.10), (-xi, di), (xi, di), (xi, 0.10), (-xi, 0.10)]
    for (xa, da), (xb, db) in zip(inte, inte[1:]):         # cornicetta ocra tutt'intorno
        x0, x1 = sorted((xa, xb))
        d0, d1 = sorted((da, db))
        if x0 == x1:
            box(OC, *sorted((x0, x0 - math.copysign(0.12, x0))), 9.47, 9.63, d0, d1)
        else:
            box(OC, x0, x1, 9.47, 9.63, *((d0 - 0.12, d0) if d0 > 1 else (d0 - 0.1, d0 + 0.10)))


def stemma_piccolo():
    if "ovale" not in S:
        q = [("u", (0, 0.44, 0.0), (0.30, 0.43, 0.06)), ("b", (0, 0.42, 0.05), (0.155, 0.17, 0.03)), ("u", (0, 0.27, 0.05), (0.15, 0.15, 0.035)), ("c", (0, 0.45, 0.09), (0, 0.80, 0.09), 0.018, 0.018),
             ("c", (-0.07, 0.72, 0.09), (0.07, 0.72, 0.09), 0.018, 0.018), ("t", (0, 0.80, 0.05), (0, 0.85, 0.05), 0.17, 0.15), ("c", (-0.24, 0.13, 0.03), (0.24, 0.13, 0.03), 0.045, 0.045)]
        for l in (-1, 1):
            q += [("c", (l * 0.17, 0.78, 0.05), (l * 0.23, 0.62, 0.05), 0.03, 0.025), ("c", (l * 0.23, 0.62, 0.05), (l * 0.21, 0.34, 0.05), 0.022, 0.035), ("u", (l * 0.26, 0.74, 0.03), (0.05, 0.05, 0.05))]
        S["ovale"] = scultura.scolpisci("stemma_ovale_ugento", q, 0.011, 1000, 1)
    posa(ST, S["ovale"], 0.02, 10.98, DA + 0.01, 1.0)
    lontana(ST, [(0.02 + 0.29 * math.cos(u), 11.42 + 0.43 * math.sin(u)) for u in (math.pi * i / 4 for i in range(8))], DA, DA + 0.06)


def lampione(x, d):
    """lampione di ghisa della piazza: tre lanterne attorno e una in cima, alto 5,5 m."""
    lontano_tornito(GH, x, d, [(-0.1, 0.33), (0.15, 0.30), (0.95, 0.22), (1.35, 0.10), (3.8, 0.055), (4.7, 0.04)], 6)
    lathe(GH, x, d, -0.15, [(0.0, 0.34), (0.27, 0.34), (0.32, 0.27), (0.42, 0.24), (0.85, 0.235), (0.90, 0.28), (0.97, 0.28), (1.02, 0.20), (1.15, 0.16), (1.22, 0.19), (1.30, 0.19), (1.38, 0.11), (1.50, 0.10),
                            (1.56, 0.13), (1.62, 0.085), (3.60, 0.065), (3.66, 0.12), (3.74, 0.13), (3.82, 0.075), (4.05, 0.06), (4.12, 0.09), (4.20, 0.05), (4.88, 0.035)], seg=10)
    lanterna(x, 4.70, d, 0.80)
    for k in range(3):
        u = math.pi / 2 + 2 * math.pi * k / 3
        c, s = math.cos(u), math.sin(u)
        pts = [(0.05, 4.02), (0.20, 3.90), (0.36, 3.90), (0.50, 4.00), (0.58, 4.12), (0.60, 4.24)]
        for (ra, za), (rb, zb) in zip(pts, pts[1:]):
            tube(GH, (x + ra * c, za, d + ra * s), (x + rb * c, zb, d + rb * s), 0.022, seg=5)
        lanterna(x + 0.60 * c, 4.22, d + 0.60 * s, 0.80)


# ---- navata, transetto, coro ---------------------------------------------------------------------------------------------
def finestra_arco(mat, c, a, b, z0, z1, r, zi, zs, sp=0.7):
    """campata di muro da a a b con una finestra ad arco (mezza luce r, davanzale zi, imposta zs) e la grata."""
    foro = contorno_arco(c, r, zi, zs, 14)
    muro_forato(mat, a, b, z0, z1, foro, -sp, 0.0)
    prisma(VE, foro, -sp - 0.05, -0.38)
    griglia(BI, lambda x: zs + math.sqrt(max(0.0, r * r - (x - c) ** 2)), c - r, c + r, zi, zs + r, 0.24, 0.02, -0.40, -0.33)
    arco(MO, c, zs, r + 0.16, r + 0.16, 0.17, -0.1, 0.05, n=16)
    for q in (-1, 1):
        box(MO, *sorted((c + q * r, c + q * (r + 0.16))), zi, zs, -0.1, 0.05)
    box(MO, c - r - 0.24, c + r + 0.24, zi - 0.14, zi, -0.3, 0.10)


PILASTRI = (9.45, 16.05, 22.55)                            # profondità delle lesene sui fianchi (dalle ortofoto)


def coronamento(pl, z, sporto=0.28):
    """cornice di gronda e parapetto basso."""
    corsa(MO, pl, [(0.0, z - 0.62), (0.05, z - 0.58), (0.05, z - 0.50), (0.14, z - 0.40), (sporto - 0.04, z - 0.36), (sporto - 0.04, z - 0.26)], -0.3)
    corsa(SC, pl, [(sporto - 0.04, z - 0.27), (sporto, z - 0.22), (sporto, z - 0.14), (0.05, z - 0.06), (0.05, z + 0.02), (-0.35, z + 0.06)], -0.35)


def navata():
    box(CN, -NS + 0.65, ND - 0.65, FONDO, GRONDA - 0.1, T0, FF)
    for s, xn in ((-1, NS), (1, ND)):
        base = lato(s, xn, 0.0)
        tagli = (-FF,) + PILASTRI + (-T0,)
        for a, b in zip(tagli, tagli[1:]):
            c = (a + b) / 2
            t = X(s, a, b)
            box(CN, *t, FONDO, 10.4, -0.7, 0.0)
            finestra_arco(CN, s * c, *t, 10.4, GRONDA - 0.05, 0.72, 11.6, 13.98)
        for p in PILASTRI:
            box(CN, *X(s, p - 0.42, p + 0.42), FONDO, GRONDA - 0.6, -0.1, 0.22)
        kit.frame[:] = base
    coronamento([(ND, FF), (ND, T0)], GRONDA)
    coronamento([(-NS, T0), (-NS, FF)], GRONDA)
    c = (ND - NS) / 2
    prisma(TT, [(-NS + 0.3, GRONDA - 0.2), (ND - 0.3, GRONDA - 0.2), (ND - 0.35, GRONDA - 0.02), (c, COLMO), (-NS + 0.35, GRONDA - 0.02)], T1 - 0.05, FF + 0.1)


TR = (-12.75, 14.40)


def transetto():
    x0, x1 = TR
    xa, xb = -NS + 1.4, ND + 0.1                           # corpo della crociera, più alto dei bracci
    box(CN, x0 + 0.65, x1 - 0.65, FONDO, BRACCI - 0.1, T1 + 0.65, T0 - 0.65)
    box(CN, -NS, ND, BRACCI - 0.3, GRONDA - 0.05, T1, T0)
    coronamento([(ND, T0), (ND, T1)], GRONDA)
    coronamento([(-NS, T1), (-NS, T0)], GRONDA)
    # fronte dei bracci: la finestra è vicina alla navata, come si vede a destra nella foto di sera
    for s, a, b, c in ((1, ND - 0.1, x1, 8.90), (-1, x0, -NS + 0.1, -8.10)):
        base = kit.frame[:]
        kit.frame[:] = [*kit.P(0, 0, T0)[:2], *base[2:]]
        box(CN, a, b, FONDO, 10.4, -0.7, 0.0)
        finestra_arco(CN, c, a, b, 10.4, BRACCI - 0.05, 0.68, 11.75, 14.02)
        kit.frame[:] = base
        box(CN, a, b, FONDO, BRACCI - 0.05, T1, T1 + 0.7)
    for s, x in ((-1, -x0), (1, x1)):
        base = lato(s, x, 0.0)
        t = X(s, -T0, -T1)
        box(CN, *t, FONDO, 10.4, -0.7, 0.0)
        finestra_arco(CN, s * 34.1, *t, 10.4, BRACCI - 0.05, 0.72, 11.6, 13.98)
        for p in (-T0 + 0.45, -T1 - 0.45):
            box(CN, *X(s, p - 0.45, p + 0.45), FONDO, BRACCI - 0.6, -0.1, 0.18)
        kit.frame[:] = base
    coronamento([(ND + 0.3, T0), (x1, T0), (x1, T1), (ND + 0.3, T1)], BRACCI)
    coronamento([(-NS - 0.3, T1), (x0, T1), (x0, T0), (-NS - 0.3, T0)], BRACCI)
    for a, b in ((x0 + 0.3, -NS + 0.1), (ND - 0.1, x1 - 0.3)):
        box(TT, a, b, BRACCI - 0.3, BRACCI - 0.02, T1 + 0.3, T0 - 0.3)


def coro():
    x0, x1 = -5.5, 7.80
    xm, zt = -1.70, 15.2                                   # dove finisce il tetto grande; quota della terrazzina accanto alla torre
    box(CN, xm, x1, FONDO, CORO - 0.05, C1 + 0.7, T1 + 0.2)
    box(CN, x0, xm, FONDO, zt - 0.05, C1 + 0.7, T1 + 0.2)
    # muro in fondo: finestra grande in alto e file di finestrelle, come si vede dall'alto nel 2016
    base = kit.frame[:]
    ox, oy, _ = kit.P(0, 0, C1)
    kit.frame[:] = [ox, oy, -base[2], -base[3], -base[4], -base[5]]
    box(CN, -x1, -x0, FONDO, 10.4, -0.75, 0.0)
    box(CN, -xm, -x0, 10.4, zt + 0.95, -0.35, 0.0)
    box(SC, -xm, -x0 + 0.05, zt + 0.95, zt + 1.05, -0.40, 0.06)
    finestra_arco(CN, -3.0, -x1, -xm, 10.4, CORO - 0.05, 0.95, 11.7, 13.4)
    for x, z in ((0.7, 5.6), (-3.7, 5.6), (1.5, -2.2), (-3.9, -2.2)):
        box(MO, x - 0.62, x + 0.62, z - 0.14, z + 1.52, -0.1, 0.05)
        box(BU, x - 0.45, x + 0.45, z, z + 1.35, -0.1, 0.07)
        box(FE, x - 0.02, x + 0.02, z, z + 1.35, 0.0, 0.085)
        box(FE, x - 0.45, x + 0.45, z + 0.66, z + 0.70, 0.0, 0.085)
    kit.frame[:] = base
    coronamento([(x1, T1), (x1, C1), (xm, C1), (xm, T1)], CORO)
    c = (xm + x1) / 2
    prisma(TT, [(xm + 0.3, CORO - 0.2), (x1 - 0.3, CORO - 0.2), (x1 - 0.35, CORO - 0.02), (c, CORO + 0.8), (xm + 0.35, CORO - 0.02)], C1 + 0.3, T1 + 0.1)
    # terrazzina: parapetto sul fianco, casotto della scala e gradini verso il tetto
    box(TT, x0 + 0.3, xm + 0.05, zt - 0.2, zt, C1 + 0.3, T1 + 0.1)
    box(CN, x0, x0 + 0.35, zt - 0.1, zt + 0.95, C1, T1)
    box(SC, x0 - 0.06, x0 + 0.40, zt + 0.95, zt + 1.05, C1 - 0.06, T1)
    box(CN, x0 + 0.3, xm, zt - 0.1, zt + 1.9, C1 + 0.3, C1 + 2.0)
    box(TT, x0 + 0.25, xm, zt + 1.9, zt + 2.0, C1 + 0.25, C1 + 2.1)
    for i in range(6):
        box(TT, xm - 1.0, xm + 0.1, zt - 0.1, zt + 0.32 * (i + 1), -47.0 + 0.45 * i, -46.55 + 0.45 * i)
    # corpo basso ai piedi del campanile
    box(CN, -12.0, x0 + 0.1, FONDO, 8.0, -46.8, T1 + 0.1)
    corsa(SC, [(-NS, -46.8), (-12.0, -46.8), (-12.0, T1)], [(0.0, 7.8), (0.10, 7.86), (0.10, 7.98), (-0.3, 8.04)], -0.3)
    box(TT, -11.9, x0 + 0.1, 7.9, 8.02, -46.7, T1 + 0.1)


# ---- campanile -----------------------------------------------------------------------------------------------------------
XC, YC = -7.10, -43.15


def ottagono(h, s):
    """quadrato di mezzo lato h con gli spigoli smussati di s."""
    return [(XC + a, YC + b) for a, b in ((-h, h - s), (-h + s, h), (h - s, h), (h, h - s), (h, -h + s), (h - s, -h), (-h + s, -h), (-h, -h + s))]


def giro_torre(mat, h, s, prof, dietro=-0.35):
    """cornice tutt'intorno alla torre."""
    v, n = [], len(prof) + 2
    for o, z in list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]:
        v += [kit.P(x, z, d) for x, d in ottagono(h + o, s + 0.586 * o)]
    kit.add(mat, v, [[8 * j + i, 8 * j + (i + 1) % 8, 8 * ((j + 1) % n) + (i + 1) % 8, 8 * ((j + 1) % n) + i] for j in range(n) for i in range(8)])


def campanile():
    h, s = 2.80, 0.95
    o = ottagono(h, s)
    for a, b in zip(o, o[1:] + o[:1]):                     # a spicchi: gli spigoli restano vivi
        lastra(CN, [a, b, (XC, YC)][::-1], FONDO, 18.6)
    giro_torre(MO, h, s, [(0.0, 18.0), (0.06, 18.05), (0.06, 18.16), (0.18, 18.28), (0.24, 18.32), (0.24, 18.42)])
    giro_torre(SC, h, s, [(0.24, 18.41), (0.30, 18.46), (0.30, 18.56), (-0.1, 18.66)])
    # cella: quattro archi aperti, lesene ai lati, spigoli smussati pieni
    h, z0, z1 = 2.60, 18.5, 24.9
    lastra(BU, ottagono(h - 0.75, 0.6)[::-1], z0, z1)
    for fr, l in quattro(XC, YC, h, h):
        base, kit.frame[:] = kit.frame[:], fr
        b = h - 0.90
        muro_forato(CN, -b, b, z0, z1, contorno_arco(0.0, 0.80, 19.6, 22.55, 14), -0.6, 0.0)
        arco(MO, 0.0, 22.55, 0.98, 0.98, 0.18, -0.1, 0.06, n=16)
        for q in (-1, 1):
            box(MO, *sorted((q * 0.80, q * 0.98)), 19.6, 22.55, -0.1, 0.06)
            box(CN, *sorted((q * 1.22, q * b)), z0, z1 - 0.3, -0.1, 0.12)
            box(MO, *sorted((q * 1.18, q * (b + 0.02))), 24.25, 24.45, -0.1, 0.18)
        box(MO, -1.0, 1.0, 19.45, 19.6, -0.4, 0.12)
        for k in range(6):
            box(FE, -0.80 + 0.32 * k - 0.012, -0.80 + 0.32 * k + 0.012, 19.6, 20.5, -0.30, -0.27)
        box(FE, -0.8, 0.8, 20.48, 20.52, -0.31, -0.26)
        kit.frame[:] = base
    o = ottagono(h, 0.90)
    for i in (0, 2, 4, 6):                                 # i quattro spigoli
        (xa, da), (xb, db) = o[i], o[i + 1]
        lastra(CN, [(xa, da), (xb, db), (XC + (xb - XC) * 0.72, YC + (db - YC) * 0.72), (XC + (xa - XC) * 0.72, YC + (da - YC) * 0.72)][::-1], z0, z1)
    giro_torre(MO, h, 0.90, [(0.0, 24.6), (0.08, 24.66), (0.08, 24.95), (0.18, 25.05), (0.34, 25.10), (0.34, 25.24)])
    giro_torre(SC, h, 0.90, [(0.34, 25.23), (0.42, 25.30), (0.42, 25.40), (0.0, 25.50)])
    giro_torre(CN, h - 0.10, 0.90, [(0.0, 25.4), (0.0, 26.1)])
    giro_torre(SC, h - 0.10, 0.90, [(0.0, 26.08), (0.05, 26.12), (0.05, 26.2), (-0.3, 26.22)], -0.3)
    lastra(TT, ottagono(h - 0.3, 0.8)[::-1], 25.2, 25.55)
    b = ottagono(2.25, 0.75)                               # tettuccio a otto spicchi
    v = [kit.P(x, 25.5, d) for x, d in b] + [kit.P(x, 26.0, d) for x, d in b] + [kit.P(XC, 27.1, YC)]
    kit.add(TT, v, [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] + [[8 + i, 8 + (i + 1) % 8, 16] for i in range(8)] + [list(range(8))[::-1]])
    tube(FE, (XC, 27.0, YC), (XC, 28.3, YC), 0.03, seg=6)
    tube(FE, (XC - 0.3, 27.95, YC), (XC + 0.3, 27.95, YC), 0.025, seg=6)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni: scatole semplici e invisibili."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for s in (-1, 1):
        box(CF, *X(s, 1.36, W), FONDO, 17.0, FF, 0.0)
        box(CF, *X(s, XA - 0.8, XA), 9.05, 10.8, 0.0, DA)
    box(CF, -1.36, 1.36, 5.37, 17.0, FF, 0.0)
    box(CF, -1.36, 1.36, FONDO, 5.4, FF, -0.24)
    prisma(CF, [(-XT, 17.0), (XT, 17.0), (0.0, ZA)], FF, DT)
    for k, (x, d) in enumerate(((5.56, 5.03), (5.80, 5.38), (6.02, 5.73))):
        box(GR, -x, x, -0.6, H0 - 0.16 * k, -0.02, d)
    box(GR, -8.05, -5.50, -0.6, H0, 0.0, 1.55)
    wedge(GR, -8.05, -6.75, [(1.5, -0.6), (1.5, H0), (6.2, 0.0), (6.2, -0.6)])
    for x in (-XE, -XI, XI, XE):
        box(BA, x - 0.6, x + 0.6, H0, 1.1, DC - 0.6, DC + 0.6)
        lathe(CO, x, DC, 1.0, [(0.0, 0.485), (8.1, 0.42)], seg=8)
    box(CF, -XA, XA, 9.05, 10.8, 2.9, DA)
    prisma(CF, [(-XP, 10.6), (XP, 10.6), (XP, ZP), (0.0, ZV), (-XP, ZP)], 0.0, DP)
    for q in (-6.10, 6.10):
        lathe(GH, q, 6.0, -0.1, [(0.0, 0.33), (1.0, 0.25), (4.2, 0.08)], seg=6)
    box(CN, -NS, ND, FONDO, GRONDA, T1, FF)
    prisma(TT, [(-NS, GRONDA), (ND, GRONDA), ((ND - NS) / 2, COLMO)], T1, FF)
    box(CN, *TR, FONDO, BRACCI, T1, T0)
    box(CN, -1.7, 7.8, FONDO, CORO + 0.3, C1, T1)
    box(CN, -5.5, -1.7, FONDO, 16.2, C1, T1)
    box(CN, -12.0, -5.5, FONDO, 8.0, -46.8, T1)
    lastra(CN, ottagono(2.8, 0.95)[::-1], FONDO, 26.2)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    primo_ordine()
    secondo_ordine()
    timpano()
    portale()
    pronao()
    for x in (-6.10, 6.10):
        lampione(x, 6.0)
    navata()
    transetto()
    coro()
    campanile()
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.80
    ob["lod1_fermi"] = ",".join((CF, CS, CN, FR, OM, CO, BA, GR, TT, VE, BU, SC, IN, OC, BZ))
    ob["lod1_via"] = ",".join((ST, ME, DE, LT, BR, FE, GH))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("ugento_cat_", 1743, {
        CF: ("conci", 256, 9, 4, 0.035, 1.06, 0.04), CS: ("conci", 256, 9, 4, 0.05, 1.16, 0.03), CN: ("conci", 256, 9, 4, 0.05, 1.12, 0.035),
        FR: rumore(0.10, 0.01), ME: rumore(0.08), MO: rumore(0.08), SC: rumore(0.20, 0.03), BA: rumore(0.12, 0.012), ST: rumore(0.07, 0.004),
        OC: rumore(0.04, 0.0), BZ: rumore(0.12, 0.0), BR: rumore(0.08, 0.0), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.08), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), VE: rumore(0.10, 0.0),
        FE: rumore(0.05, 0.0), BI: rumore(0.05, 0.0), DE: rumore(0.06, 0.0), LT: rumore(0.05, 0.0), OM: rumore(0.06, 0.0), BU: rumore(0.05, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
