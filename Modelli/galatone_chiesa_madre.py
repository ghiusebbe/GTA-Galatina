"""
Chiesa Madre di Galatone (Collegiata dell'Assunta, 1591-1595, Scipione Fanuli e Giovanni Maria Tarantino): facciata di carparo a tre ordini con la
bifora, il frontone spezzato, le balaustre e l'attico con le nicchie; navata coi finestroni, transetto, coro e campanile a tre piani.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatone_chiesa_madre.blend --python Modelli/galatone_chiesa_madre.py [-- bozza]
    blender -b Modelli/galatone_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme (Tools/sorgenti/galatone_chiesa_madre/misure.json); pianta da OpenStreetMap, altezze di campanile, transetto e
cappelle dalla carta tecnica regionale 1:5.000, tetti dalle ortofoto. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), z da terra, d sporgenza dal filo delle lesene del primo ordine (dietro è negativo).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, conca, lato, prisma, quattro  # noqa: E402
from kit import box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import balaustro, contorno_arco, lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, arco, arco_muro, chiocciola, cordone, corsa, lastra, muro_forato, posa, su_faccia  # noqa: E402

ID = "galatone_chiesa_madre"
P_ = "gcm_"
CB, CA, CN, MO, MA, SC, FI, FR, ZO, IN, VE, FE, LE, BU, GR, TT, CO, OM, PL, ER, ME = (P_ + n for n in (
    "carparo_basso", "carparo_alto", "conci_navata", "modanature", "modanature_alte", "cornice_scura", "ornati", "fregio", "zoccolo", "intonaco",
    "vetro", "infisso", "legno", "buio", "gradino", "lastre", "coppi", "ombra", "pluviale", "erba", "mensole"))
kit.COLORS.update({
    CB: (0.72, 0.605, 0.40), CA: (0.66, 0.585, 0.445), CN: (0.66, 0.60, 0.48), MO: (0.76, 0.65, 0.48), MA: (0.72, 0.62, 0.46), SC: (0.38, 0.35, 0.27), FI: (0.75, 0.66, 0.50), FR: (0.70, 0.59, 0.43),
    ZO: (0.67, 0.63, 0.55), IN: (0.86, 0.82, 0.72), VE: (0.13, 0.14, 0.18), FE: (0.10, 0.10, 0.12), LE: (0.25, 0.17, 0.11), BU: (0.07, 0.06, 0.06), GR: (0.56, 0.53, 0.47), TT: (0.62, 0.61, 0.56), CO: (0.70, 0.46, 0.32),
    OM: (0.44, 0.37, 0.27), PL: (0.16, 0.15, 0.15), ER: (0.27, 0.31, 0.14), ME: (0.72, 0.62, 0.46)})
kit.TILE.update({CB: 2.6, CA: 2.4, CN: 2.4, MO: 3.0, MA: 3.0, SC: 2.0, FI: 1.5, FR: 1.5, ZO: 3.0, IN: 3.0, VE: 0.5, FE: 1.0, LE: 1.5, BU: 1.0, GR: 2.4, TT: 3.0, CO: 2.0, OM: 3.0, PL: 1.0, ER: 1.0, ME: 3.0})
A, B = (-10.93, -8.0), (10.93, -8.0)                       # il punto del luogo sta 8 m dietro la facciata

W = 10.93                                                  # mezza facciata al primo ordine
WN = 7.33                                                  # mezza larghezza del secondo ordine e della navata
XN = 7.25                                                  # muro della navata
T0, T1, C1 = -25.0, -37.0, -46.3                           # inizio e fine del transetto, fondo del coro
Z1, Z2, Z3 = 11.49, 20.88, 25.37                           # cime dei tre ordini
GRONDA, COLMO, TERRAZZA, CAPPELLE = 19.77, 21.9, 16.4, 10.05
PC, ZP = 1.77, 8.01                                        # arco cieco del portale: raggio e imposta
S = {}


# ---- piccoli attrezzi ----------------------------------------------------------------------------------------------------
def fiore(mat, c, n, r, alto=0.4):
    """rosetta: c = centro (x, z, d), n = verso in cui guarda (x, z, d)."""
    from mathutils import Vector
    n = Vector(n).normalized()
    a = n.cross(Vector((0.3, 0.2, 1.0) if abs(n.z) < 0.9 else (1.0, 0.0, 0.0))).normalized()
    b = n.cross(a)
    c = Vector(c)
    v = [kit.P(*(c - n * 0.02 + (a * math.cos(u) + b * math.sin(u)) * r * (1.0 if k % 2 else 0.62))) for k, u in enumerate(math.pi * j / 5 for j in range(10))]
    v += [kit.P(*(c + n * r * alto * (1.0 if k % 2 else 0.55) + (a * math.cos(u) + b * math.sin(u)) * r * 0.55)) for k, u in enumerate(math.pi * j / 5 for j in range(10))]
    v.append(kit.P(*(c + n * r * alto * 0.7)))
    f = [[k, (k + 1) % 10, 10 + (k + 1) % 10, 10 + k] for k in range(10)] + [[10 + k, 10 + (k + 1) % 10, 20] for k in range(10)] + [list(range(10))[::-1]]
    kit.add(mat, v, f)


def segmenti(pl, minimo=0.45):
    return [(p, q) for p, q in zip(pl, pl[1:]) if math.dist(p, q) > minimo]


def voluta(mat, x, z, d, r, s, spesso=0.14):
    """ricciolo ionico visto di fronte: rocchetto pieno e spirale in rilievo."""
    kit.disc(mat, x, z, r * 0.98, d - spesso, d - 0.03, 14)
    chiocciola(mat, x, z, r, d - 0.05, d, s, 1.7, 0.26)
    kit.disc(mat, x, z, r * 0.24, d - 0.05, d + 0.012, 8)
    lontana(mat, [(x + r * math.cos(math.pi * k / 3), z + r * math.sin(math.pi * k / 3)) for k in range(6)], d - spesso, d)


def mensola(x, w, prof):
    """mensola da lontano: tre facce sole."""
    n = len(prof)
    v = [kit.P(a, z, d) for a in (x - w, x + w) for d, z in prof]
    scultura.lontano(ME, v, [[k, n + k, n + k + 1, k + 1] for k in range(n - 1)] + [list(range(n))[::-1], list(range(n, 2 * n))], n - 1)


def girale(mat, x0, x1, z, d, r, passo):
    """tralcio a riccioli alterni in verticale (z = (da, a)) sulla striscia x0..x1."""
    c, n = (x0 + x1) / 2, max(1, round((z[1] - z[0]) / passo))
    for k in range(n):
        h, s = z[0] + (z[1] - z[0]) * (k + 0.5) / n, 1 if k % 2 else -1
        scultura.nastro(mat, [(c + s * r * math.cos(t), h + 0.5 * passo * math.sin(t)) for t in (math.pi * j / 6 - math.pi / 2 for j in range(7))], 0.035, d - 0.01, d + 0.025)
        kit.disc(mat, c - s * r * 0.10, h, r * 0.34, d - 0.01, d + 0.03, 6)


# ---- primo ordine --------------------------------------------------------------------------------------------------------
LESENE = [(-W, -9.78), (-7.60, -6.45), (6.45, 7.60), (9.78, W)]
RM = -0.20                                                 # muro fra una lesena e l'altra
PIANTA1 = [(-W, -1.75), (-W, 0.0), (-9.78, 0.0), (-9.78, RM), (-7.60, RM), (-7.60, 0.0), (-6.45, 0.0), (-6.45, RM), (-3.0, RM), (-3.0, 0.0)]
PIANTA1 += [(-x, d) for x, d in PIANTA1[::-1]]


def baccelli(c, n, d):
    """gruppo di baccelli curvi nel fregio, come triglifi."""
    for k in range(n):
        x = c + (k - (n - 1) / 2) * 0.185
        pts = [(x - 0.055, 10.70), (x + 0.045, 10.70), (x + 0.085, 10.86), (x + 0.05, 11.02), (x - 0.05, 11.02), (x - 0.015, 10.86)]
        prisma(FR, pts, d - 0.03, d + 0.045)
    w = n * 0.0925
    lontana(FR, rett(c - w, c + w, 10.70, 11.02), 0, d + 0.035, False)


def capitello_basso(x0, x1, d, lati=(1, 1), fianco=False):
    """capitello ionico largo e basso: collarino, fascia, echino e due volute."""
    pl = [(x0, d - 0.25), (x0, d), (x1, d), (x1, d - 0.25)]
    corsa(MO, pl, [(0.0, 9.62), (0.05, 9.64), (0.05, 9.71), (0.015, 9.73), (0.015, 9.90), (0.07, 9.93), (0.12, 10.02), (0.12, 10.08)], -0.1)
    corsa(MA, pl, [(0.12, 10.07), (0.15, 10.10), (0.15, 10.18), (0.0, 10.21)], -0.1)
    for q, x, si in ((-1, x0, lati[0]), (1, x1, lati[1])):
        if si:
            voluta(MA, x + q * 0.08, 10.04, d + 0.22, 0.15, -q, 0.30)


def primo_ordine():
    # muro: fondo, lesene, corpo centrale con l'arco cieco
    for s in (-1, 1):
        box(CB, *X(s, 3.0, W - 0.02), -0.5, 10.3, -1.6, RM)
        box(CB, *X(s, 9.78, W), -0.5, 10.3, -1.5, 0.0)
        box(CB, *X(s, 6.45, 7.60), -0.5, 10.3, -0.5, 0.0)
        box(CB, *X(s, PC, 3.0), -0.5, ZP, -1.6, 0.0)
        capitello_basso(*X(s, 9.78, W), 0.0)
        capitello_basso(*X(s, 6.45, 7.60), 0.0)
    arco_muro(CB, 0.0, ZP, PC, -3.0, 3.0, 10.3, -1.6, 0.0, 20)
    box(CB, -PC - 0.1, PC + 0.1, 5.9, 10.0, -1.6, -0.47)
    # da lontano le strisce di muro sopra la chiave sono troppo piccole e sparirebbero
    chiave = [(x, ZP + math.sqrt(PC * PC - x * x)) for x in (-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0)]
    lontana(CB, chiave + [(1.0, 10.3), (-1.0, 10.3)], 0, -0.004, False)
    # conci a raggiera dell'arco
    n = 17
    for k in range(n):
        u0, u1 = math.pi * k / n + 0.002, math.pi * (k + 1) / n - 0.002
        R = PC + (0.42 if k % 2 else 0.34)
        prisma(CB, [(r * math.cos(u), ZP + r * math.sin(u)) for r, u in ((PC - 0.004, u0), (R, u0), (R, u1), (PC - 0.004, u1))], -0.45, 0.016)
    # capitelli del corpo centrale, interrotti dall'arco
    for s in (-1, 1):
        a, b = X(s, 1.62, 3.0)
        pl = [(a, -0.25), (a, 0.0), (b, 0.0), (b, -0.25)]
        corsa(MO, pl, [(0.0, 9.62), (0.05, 9.64), (0.05, 9.71), (0.015, 9.73), (0.015, 9.90), (0.07, 9.93), (0.12, 10.02), (0.12, 10.08)], -0.1)
        corsa(MA, pl, [(0.12, 10.07), (0.15, 10.10), (0.15, 10.18), (0.0, 10.21)], -0.1)
        voluta(MA, s * 3.08, 10.04, 0.22, 0.15, -s, 0.30)
    # trabeazione
    corsa(MO, PIANTA1, [(0.0, 10.20), (0.0, 10.32), (0.03, 10.33), (0.03, 10.46), (0.06, 10.47), (0.06, 10.56), (0.13, 10.62), (0.13, 10.66), (0.0, 10.67)], -0.5)
    corsa(FR, PIANTA1, [(0.0, 10.66), (0.03, 10.78), (0.03, 10.95), (0.0, 11.06)], -0.5)
    corsa(MO, PIANTA1, [(0.0, 11.04), (0.05, 11.05), (0.05, 11.10), (0.13, 11.13), (0.18, 11.18), (0.18, 11.22), (0.36, 11.25)], -0.5)
    corsa(SC, PIANTA1, [(0.36, 11.24), (0.56, 11.26), (0.56, 11.34), (0.62, 11.36), (0.76, 11.43), (0.79, 11.49), (-0.55, 11.56)], -0.55)
    for x0, x1 in LESENE:
        baccelli((x0 + x1) / 2, 5, 0.02)
    for s in (-1, 1):
        for x in (8.15, 8.70, 9.25):
            baccelli(s * x, 3, RM + 0.02)
        for x in (3.55, 4.30, 5.10, 5.90):
            baccelli(s * x, 3, RM + 0.02)
        base = lato(s, W, 0.0)
        baccelli(s * 0.85, 6, 0.02)
        capitello_basso(*X(s, 0.0, 1.5), 0.0, (0, 1) if s > 0 else (1, 0))
        kit.frame[:] = base
    for x in (-2.55, -1.70, -0.85, 0.0, 0.85, 1.70, 2.55):
        baccelli(x, 3 if abs(x) < 2.5 else 4, 0.02)
    # coppi rotti ed erba sulla cornice
    for k in range(70):
        x = -10.9 + 21.8 * (k + 0.5) / 70
        if abs(x) < 11 and (k * 7) % 10 < 7:
            box(SC, x - 0.11, x + 0.11, 11.42, 11.53 + 0.03 * ((k * 5) % 4), 0.10, 0.62 + 0.05 * ((k * 3) % 3))
    # zoccolo intonacato, inclinato in cima
    for s in (-1, 1):
        pl = [(x, d) for x, d in PIANTA1 if x < 0] + [(-PC - 0.02, 0.0), (-PC - 0.02, -0.4)]
        pl = pl if s < 0 else [(-x, d) for x, d in pl[::-1]]
        pl = [(-W, -25.0) if p == (-W, -1.75) else (W, -25.0) if p == (W, -1.75) else p for p in pl]
        corsa(ZO, pl, [(0.17, -0.5), (0.15, 0.70), (0.10, 0.86), (0.0, 1.0)], -0.3)


def portale():
    f = -0.47
    # lunetta e cornice che la divide dal pannello con la lapide consumata
    corsa(MO, [(-PC, f), (PC, f)], [(0.0, 7.55), (0.04, 7.57), (0.04, 7.64), (0.09, 7.68), (0.09, 7.74), (0.16, 7.80), (0.20, 7.84), (0.20, 7.92), (0.0, 7.97)], -0.1)
    for k in range(7):                                     # resti degli archetti scolpiti sopra la porta
        x = -1.35 + 0.45 * k
        arco(MO, x, 6.22, 0.17, 0.17, 0.05, f - 0.05, f + 0.03, n=6)
        for q in (-1, 1):
            box(MO, *sorted((x + q * 0.12, x + q * 0.17)), 5.98, 6.22, f - 0.05, f + 0.03)
    box(MO, -1.15, 1.15, 6.62, 7.28, f - 0.05, f + 0.012)
    # mostra della porta
    for q in (-1, 1):
        box(CB, *sorted((q * 0.82, q * 1.36)), 0.80, 5.55, -1.6, f + 0.10)
        box(CB, *sorted((q * 1.36, q * (PC + 0.05))), 0.80, 5.95, -1.6, f)
    box(CB, -1.36, 1.36, 5.55, 5.87, -1.6, f + 0.10)
    box(MO, -1.46, 1.46, 5.87, 5.96, -0.8, f + 0.16)
    # battenti a riquadri
    d = -0.98
    lontana(LE, rett(-0.83, 0.83, 0.98, 5.57), 0, d + 0.02, False)
    box(BU, -0.85, 0.85, 0.9, 5.6, d - 0.2, d - 0.06)
    for q in (-1, 1):
        box(LE, *sorted((q * 0.012, q * 0.83)), 0.98, 5.57, d - 0.1, d)
        for z0, z1 in ((1.10, 1.72), (1.86, 2.48), (2.62, 3.24), (3.38, 3.98), (4.12, 4.72), (4.86, 5.46)):
            for a, b in ((0.08, 0.40), (0.47, 0.79)):
                box(LE, *sorted((q * a, q * b)), z0, z1, d - 0.02, d + 0.03)
                box(LE, *sorted((q * (a + 0.07), q * (b - 0.07))), z0 + 0.09, z1 - 0.09, d, d + 0.055)
    box(LE, -0.83, 0.83, 3.90, 4.05, d - 0.02, d + 0.06)


GRADINI = dict(H=2.45, b=0.50, f=1.22, c=0.85, passo=0.33)


def pluviale():
    """fra la facciata e il campanile."""
    tube(PL, (11.03, 3.0, 0.10), (11.03, 9.55, 0.10), 0.065, seg=6)
    tube(PL, (11.03, 0.9, 0.12), (11.03, 3.0, 0.10), 0.045, seg=6)
    box(PL, 10.88, 11.16, 9.45, 9.75, -0.1, 0.24)


def pianta_gradino(k):
    H, b, f, c, p = (GRADINI[n] for n in ("H", "b", "f", "c", "passo"))
    h, ff, bb = H + p * k, f + p * k, b + p * k * 0.55
    return [(-h, -0.02), (h, -0.02), (h, bb), (h - c, ff), (-h + c, ff), (-h, bb)]


def rampa():
    """collisione della scalinata: un piano inclinato, perché la via del gioco le passa accanto e sugli scalini le ruote si fermerebbero."""
    sotto, sopra = pianta_gradino(4.6), pianta_gradino(0)
    v = [kit.P(x, z, d) for pl, z in ((sotto, -0.4), (sotto, 0.0), (sopra, 0.95)) for x, d in pl]
    kit.add(GR, v, [list(range(6))[::-1], list(range(12, 18))] + [[j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i] for j in (0, 1) for i in range(6)])


def gradini():
    for k in range(5):
        z, pianta = 0.95 - 0.19 * k, pianta_gradino(k)
        lastra(GR, scultura.allarga(pianta, -0.03), -0.45, z - 0.06)
        lastra(GR, pianta, z - 0.06, z)
    box(GR, -PC, PC, 0.6, 0.95, -1.3, 0.0)


# ---- secondo ordine ------------------------------------------------------------------------------------------------------
D2, DR = -0.30, -0.48                                      # filo delle fasce lisce, fondo dei riquadri
ASSI = (-4.47, 4.62)


def finestra_alta(c, s):
    """monofora strombata col bordo a fune, fra due lesenine scanalate, con la sua trabeazione."""
    r, R, z0, zs = 0.37, 0.80, 12.95, 16.05
    a, b = (-6.53, -2.85) if s < 0 else (2.98, 6.60)
    muro_forato(CA, a, b, 12.3, 19.25, contorno_arco(c, R, z0 - 0.1, zs), -1.2, DR)
    anello(CA, contorno_arco(c, r, z0, zs), contorno_arco(c, R + 0.01, z0 - 0.1, zs), [(0.0, -1.15), (0.0, -1.02), (1.0, DR - 0.03), (1.0, -1.15)])
    prisma(VE, contorno_arco(c, r + 0.03, z0 - 0.02, zs), -1.16, -1.05)
    for x in (-0.17, 0.0, 0.17):
        box(FE, c + x - 0.012, c + x + 0.012, z0, zs + 0.3, -1.06, -1.03)
    for k in range(13):
        box(FE, c - r, c + r, z0 + 0.24 * k - 0.010, z0 + 0.24 * k + 0.010, -1.06, -1.035)
    pts = [(c - R - 0.045, z0, DR)] + [(c + (R + 0.045) * math.cos(math.pi - math.pi * k / 16), zs + (R + 0.045) * math.sin(math.pi * k / 16), DR) for k in range(17)] + [(c + R + 0.045, z0, DR)]
    cordone(FI, pts, 0.062, 0.17, 5, 0.40)
    for q in (-1, 1):
        x0, x1 = sorted((c + q * 0.93, c + q * 1.42))
        box(CA, x0, x1, 12.5, 17.3, DR - 0.1, DR + 0.10)
        for k in range(3):                                 # scanalature
            x = x0 + 0.095 + 0.15 * k
            box(MA, x - 0.045, x + 0.045, 13.35, 16.75, DR, DR + 0.135)
        corsa(MA, [(x0, DR - 0.05), (x0, DR + 0.10), (x1, DR + 0.10), (x1, DR - 0.05)], [(0.09, 12.55), (0.09, 12.95), (0.06, 12.98), (0.07, 13.05), (0.05, 13.12), (0.01, 13.16)], -0.05)
        posa(FI, S["lesena"], (x0 + x1) / 2, 16.86, DR + 0.05, 0.50 / 1.6, 1, 0.46 / 1.5)
        lontana(FI, [(x0, 16.86), (x1, 16.86), (x1 + 0.1, 17.3), (x0 - 0.1, 17.3)], DR, DR + 0.16)
    # davanzale e zoccolo della finestra
    box(MA, c - 0.93, c + 0.93, 12.62, 12.86, DR - 0.1, DR + 0.05)
    pl = [(c - 1.46, DR - 0.05), (c - 1.46, DR + 0.12), (c + 1.46, DR + 0.12), (c + 1.46, DR - 0.05)]
    corsa(MA, pl, [(0.0, 17.28), (0.0, 17.36), (0.025, 17.37), (0.025, 17.45), (0.05, 17.47), (0.0, 17.49), (0.0, 17.62), (0.05, 17.65), (0.10, 17.70)], -0.2)
    corsa(SC, pl, [(0.10, 17.69), (0.22, 17.72), (0.22, 17.79), (0.27, 17.86), (0.27, 17.90), (-0.2, 17.95)], -0.2)
    for k in range(20):                                    # dentelli
        x = c - 1.44 + 2.88 * (k + 0.5) / 20
        box(MA, x - 0.045, x + 0.045, 17.62, 17.69, DR, DR + 0.21)


def centro():
    """la bifora sotto l'oculo, dentro il grande arco a rosette, fra due colonne che reggono il frontone spezzato."""
    m, f, zs, R = -0.42, -1.02, 16.22, 1.16                # filo del muro, fondo, imposta, luce dell'arco
    muro_forato(CA, -2.86, 2.98, 12.3, 19.3, contorno_arco(0.0, R, 12.45, zs, 20), -1.2, m)
    # fondo con le due luci, l'oculo e la colonnina
    r, c, zi = 0.42, 0.54, 16.02
    for q in (-1, 1):
        muro_forato(CA, *sorted((0.0, q * (R + 0.05))), 12.4, 16.50, contorno_arco(q * c, r, 12.72, zi, 12), f - 0.22, f)
        prisma(VE, contorno_arco(q * c, r + 0.03, 12.7, zi, 12), f - 0.25, f - 0.16)
        arco(MA, q * c, zi, r + 0.075, r + 0.075, 0.085, f - 0.02, f + 0.05, n=14)
        for x in (-0.21, 0.0, 0.21):
            box(FE, q * c + x - 0.011, q * c + x + 0.011, 12.7, zi + 0.35, f - 0.17, f - 0.14)
        for k in range(15):
            box(FE, q * c - r, q * c + r, 12.80 + 0.235 * k, 12.82 + 0.235 * k, f - 0.17, f - 0.145)
    scultura.muro_tondo(CA, 0.0, 17.03, 0.33, -R - 0.05, R + 0.05, 16.50, 17.55, f - 0.22, f, 18)
    prisma(VE, contorno_arco(0.0, 0.36, 17.02, 17.03, 12), f - 0.25, f - 0.16)
    prisma(VE, [(x, 34.06 - z) for x, z in contorno_arco(0.0, 0.36, 17.02, 17.03, 12)], f - 0.25, f - 0.16)
    scultura.tornito(MA, 0.0, 17.03, [(0.32, f - 0.1), (0.32, f + 0.03), (0.38, f + 0.05), (0.42, f + 0.02), (0.42, f - 0.1)], 24)
    for x, k in ((0.0, 1.0), (-1.02, 0.8), (1.02, 0.8)):
        lathe(MA, x, f + 0.03, 12.55, [(0.0, 0.14), (0.10, 0.14), (0.14, 0.10), (0.20, 0.12), (0.25, 0.085), (1.2, 0.09), (3.05, 0.078), (3.08, 0.10), (3.12, 0.08)], k=1.0, seg=10)
        posa(FI, S["colonna"], x, 15.66, f + 0.03, 0.80)
        box(MA, x - 0.17, x + 0.17, 16.0, 16.08, f - 0.05, f + 0.20)
    # pilastrini scolpiti che reggono l'arco e sua ghiera
    for q in (-1, 1):
        a, b = sorted((q * R, q * 1.47))
        box(MA, a, b, 12.45, zs - 0.16, m - 0.1, m + 0.06)
        girale(FI, a + 0.04, b - 0.04, (12.95, zs - 0.25), m + 0.06, 0.085, 0.24)
        base = kit.frame[:]
        h, base = su_faccia((q * R, f if q < 0 else m), (q * R, m if q < 0 else f), 1) if q > 0 else su_faccia((q * R, m), (q * R, f), 1)
        box(MA, -h, h, 12.45, zs - 0.16, -0.1, 0.015)
        girale(FI, -h + 0.10, h - 0.10, (12.95, zs - 0.25), 0.015, 0.11, 0.27)
        kit.frame[:] = base
        pl = [(a - 0.0, f), (a - 0.0, m + 0.06), (b, m + 0.06), (b, m - 0.1)] if q > 0 else [(a, m - 0.1), (a, m + 0.06), (b, m + 0.06), (b, f)]
        corsa(MA, pl, [(0.0, zs - 0.18), (0.03, zs - 0.16), (0.03, zs - 0.11), (0.08, zs - 0.06), (0.08, zs), (0.0, zs + 0.01)], -0.1)
        corsa(MA, pl, [(0.06, 12.42), (0.06, 12.80), (0.02, 12.86), (0.0, 12.90)], -0.1)
    arco(MA, 0.0, zs, 1.47, 1.47, 0.32, m - 0.05, m + 0.05, n=26)
    cordone(FI, [(1.40 * math.cos(math.pi * k / 26), zs + 1.40 * math.sin(math.pi * k / 26), m + 0.05) for k in range(27)], 0.06, 0.16, 5, 0.40)
    arco(FI, 0.0, zs, 1.27, 1.27, 0.06, m, m + 0.085, n=24)
    arco(OM, 0.0, zs, R + 0.002, R + 0.002, 0.012, m - 0.57, m - 0.03, n=24)
    for k in range(11):                                    # rosette nello spessore dell'arco, a due file
        u = math.pi * (k + 0.5) / 11
        for e in (0.18, 0.44):
            fiore(FI, (R * math.cos(u), zs + R * math.sin(u), m - e), (-math.cos(u), -math.sin(u), 0.0), 0.135, 0.5)
    # colonne libere
    for q in (-1, 1):
        x, dc = q * 1.74, -0.13
        box(CA, x - 0.27, x + 0.27, 12.3, 12.62, m, dc + 0.27)
        lathe(MA, x, dc, 12.62, [(0.0, 0.26), (0.05, 0.28), (0.11, 0.26), (0.14, 0.225), (0.19, 0.225), (0.23, 0.25), (0.27, 0.24), (0.30, 0.205)], seg=16)
        lathe(CA, x, dc, 12.92, [(0.0, 0.205), (1.8, 0.203), (4.82, 0.175), (4.84, 0.20), (4.88, 0.20), (4.90, 0.175)], seg=16)
        posa(FI, S["colonna"], x, 17.80, dc, 0.52 / 0.44)
        lontano_tornito(FI, x, dc, [(17.8, 0.18), (18.3, 0.32)], 4)
        box(MA, x - 0.29, x + 0.29, 18.27, 18.33, m, dc + 0.29)
    # trabeazione, in fuori sulle colonne
    t = [(-2.10, m - 0.05), (-2.10, 0.10), (-1.38, 0.10), (-1.38, m + 0.10), (1.38, m + 0.10), (1.38, 0.10), (2.10, 0.10), (2.10, m - 0.05)]
    corsa(MA, t, [(0.0, 18.31), (0.0, 18.40), (0.03, 18.41), (0.03, 18.50), (0.06, 18.53), (0.06, 18.57), (0.0, 18.58)], -0.3)
    corsa(FR, t, [(0.0, 18.57), (0.0, 18.92)], -0.3)
    corsa(MA, t, [(0.0, 18.90), (0.05, 18.93), (0.05, 18.97), (0.12, 19.00), (0.12, 19.04)], -0.3)
    corsa(SC, t, [(0.12, 19.03), (0.26, 19.05), (0.26, 19.11), (0.32, 19.18), (0.32, 19.22), (-0.3, 19.25)], -0.3)
    for k in range(9):                                     # vasi e baccelli del fregio
        x = -1.2 + 0.30 * k
        if k % 2:
            fiore(FI, (x, 18.75, m + 0.10), (0, 0, 1), 0.12)
        else:
            lathe(FI, x, m + 0.12, 18.60, [(0.0, 0.04), (0.05, 0.05), (0.12, 0.09), (0.22, 0.10), (0.26, 0.06), (0.30, 0.08)], seg=6)
    for q in (-1, 1):
        for x in (-0.22, 0.0, 0.22):
            lathe(FI, q * 1.74 + x, 0.11, 18.60, [(0.0, 0.05), (0.10, 0.08), (0.24, 0.08), (0.30, 0.05)], seg=6)
        for k in range(8):
            x = q * (1.42 + 0.092 * k)
            box(MA, x - 0.03, x + 0.03, 18.965, 19.04, 0.05, 0.22)
    for k in range(18):
        x = -1.36 + 2.72 * (k + 0.5) / 18
        box(MA, x - 0.045, x + 0.045, 18.965, 19.04, m, m + 0.23)
    frontone(m)


def frontone(m):
    """timpano spezzato: due falde che salgono e si fermano, in mezzo il cartoccio fra due riccioli."""
    for q in (-1, 1):
        x0, z0, x1, z1 = 2.42, 19.20, 0.60, 20.02
        for (a, b, d1, mt) in ((0.0, 0.10, 0.12, MA), (0.10, 0.17, 0.24, MA), (0.17, 0.25, 0.36, SC), (0.25, 0.31, 0.42, SC)):
            prisma(mt, [(q * x0, z0 + a), (q * x1, z1 + a), (q * x1, z1 + b), (q * x0, z0 + b)], m - 0.2, d1)
        prisma(CA, [(q * 2.2, 19.2), (q * 0.66, 19.2), (q * 0.66, 19.98), (q * 2.2, 19.32)], m - 0.2, 0.0)
        for k in range(12):                                # dentelli
            t = (k + 0.5) / 12
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            box(MA, q * x - 0.04, q * x + 0.04, z + 0.08, z + 0.17, 0.05, 0.21)
        voluta(FI, q * 0.36, 19.52, 0.06, 0.23, q, 0.30)
        scultura.nastro(FI, [(q * 0.40, 19.72), (q * 0.26, 19.92), (q * 0.12, 20.10)], 0.14, -0.35, 0.02)
    posa(FI, S["stemma"], 0.0, 19.80, m + 0.25, 1.0)
    box(CA, -0.62, 0.62, 19.2, 19.30, m - 0.1, 0.05)
    lontana(FI, [(-0.4, 19.3), (0.4, 19.3), (0.45, 19.8), (0.0, 20.35), (-0.45, 19.8)], m, m + 0.4)


def secondo_ordine():
    box(CA, -WN + 0.02, WN - 0.02, 11.3, 24.5, -1.85, -1.35)
    for s in (-1, 1):
        box(CA, *X(s, 6.56, WN), 11.3, 20.0, -1.85, D2)
    box(CA, -6.60, 6.66, 11.3, 12.46, -1.3, D2)
    box(CA, -6.60, 6.66, 19.2, 20.0, -1.3, D2)
    for a, b in ((-2.86, -2.12), (2.12, 2.98)):
        box(CA, a, b, 12.3, 19.3, -1.3, D2)
    pl = [(-WN, -1.85), (-WN, D2), (WN, D2), (WN, -1.85)]
    corsa(MA, pl, [(0.10, 11.3), (0.10, 12.30), (0.06, 12.34), (0.07, 12.39), (0.0, 12.46)], -0.1)
    for c, s in zip(ASSI, (-1, 1)):
        finestra_alta(c, s)
    centro()
    # marcapiano, parapetto coi balaustrini sotto le nicchie, cimasa: si fermano ai lati del centro
    for s in (-1, 1):
        g = [(-WN, -1.85), (-WN, D2), (-1.07, D2), (-1.07, D2 - 0.4)]
        g = g if s < 0 else [(-x, d) for x, d in g[::-1]]
        corsa(MA, g, [(0.0, 19.62), (0.04, 19.64), (0.04, 19.70), (0.10, 19.74), (0.15, 19.78)], -0.2)
        corsa(SC, g, [(0.15, 19.77), (0.19, 19.80), (0.19, 19.85), (0.0, 19.90)], -0.2)
        a, b = (-5.62, -3.72) if s < 0 else (3.68, 5.55)
        for x0, x1 in (X(s, -a if s < 0 else b, WN), X(s, 1.07, -b if s < 0 else a)):
            box(CA, x0, x1, 19.88, 20.62, -1.3, D2 - 0.03)
        box(BU, a - 0.05, b + 0.05, 19.88, 20.62, -1.3, D2 - 0.24)
        for k in range(7):
            balaustro(MA, a + (b - a) * (k + 0.5) / 7, D2 - 0.12, 19.88, 0.73, 0.105, 7)
            x = a + (b - a) * (k + 0.5) / 7
            lontana(MA, rett(x - 0.07, x + 0.07, 19.88, 20.62), D2 - 0.2, D2 - 0.05)
        corsa(MA, g, [(0.0, 20.56), (0.05, 20.58), (0.05, 20.64), (0.14, 20.69)], -0.75)
        corsa(SC, g, [(0.14, 20.68), (0.26, 20.71), (0.26, 20.78), (0.31, 20.84), (0.31, 20.88), (-0.3, 20.93)], -0.75)


# ---- terzo ordine --------------------------------------------------------------------------------------------------------
WA, D3 = 7.08, -0.43                                       # mezza larghezza e filo delle lesene dell'attico
DM = -0.56                                                 # muro
NICCHIE = ((-4.72, 0.80), (4.45, 0.76))


def attico():
    z0, zi = 20.7, 22.74
    for (c, r), (a, b) in zip(NICCHIE, ((-6.35, -2.52), (2.14, 6.35))):
        muro_forato(CA, a, b, z0, 24.3, contorno_arco(c, r, z0 + 0.04, zi, 16), -1.15, DM)
        base = kit.frame[:]
        cx, cy, ux, uy, nx, ny = base
        kit.frame[:] = [cx + DM * nx, cy + DM * ny, ux, uy, nx, ny]
        conca(MO, c, r, z0, zi, 0.62)
        kit.frame[:] = base
        for q in (-1, 1):                                  # imposte
            x0, x1 = sorted((c + q * (r - 0.01), c + q * (r + 0.42)))
            corsa(MA, [(x0, DM - 0.3), (x0, DM), (x1, DM), (x1, DM - 0.05)], [(0.0, 22.55), (0.03, 22.57), (0.03, 22.63), (0.09, 22.69), (0.09, 22.75), (0.0, 22.77)], -0.05)
    # centro: due archetti a ogiva con la stella e la conchiglia
    archi = (-0.72, 0.80)
    for i, c in enumerate(archi):
        w = 0.50
        ogiva = [(c - w, 22.15), (c + w, 22.15)] + [(c + w - 2 * w * (1 - math.cos(u)) * 0.98, 22.95 + 1.18 * math.sin(u)) for u in (math.radians(60) * k / 6 for k in range(7))]
        ogiva += [(2 * c - x, z) for x, z in ogiva[2:-1][::-1]]
        a, b = (-2.52, 0.04) if i == 0 else (0.04, 2.14)
        muro_forato(CA, a, b, z0, 24.3, ogiva, -1.15, DM)
        prisma(IN, ogiva, -1.15, DM - 0.17)
        if i == 0:
            for k in range(12):
                u = math.pi * k / 6
                prisma(OM, [(c + 0.05 * math.cos(u - 0.8), 23.15 + 0.05 * math.sin(u - 0.8)), (c + 0.27 * math.cos(u), 23.15 + 0.27 * math.sin(u)), (c + 0.05 * math.cos(u + 0.8), 23.15 + 0.05 * math.sin(u + 0.8))], DM - 0.2, DM - 0.13)
        else:
            for k in range(7):
                u = math.pi * (k + 0.5) / 7
                prisma(OM, [(c + 0.07 * math.cos(u), 22.95 + 0.07 * math.sin(u)), (c + 0.34 * math.cos(u - 0.15), 22.95 + 0.34 * math.sin(u - 0.15)), (c + 0.37 * math.cos(u), 22.95 + 0.37 * math.sin(u)), (c + 0.34 * math.cos(u + 0.15), 22.95 + 0.34 * math.sin(u + 0.15))], DM - 0.2, DM - 0.13)
    for a, b in ((-1.55, -1.21), (-0.23, 0.31), (1.29, 1.70)):
        corsa(MA, [(a, DM - 0.17), (a, DM), (b, DM), (b, DM - 0.17)], [(0.0, 22.78), (0.03, 22.80), (0.03, 22.85), (0.09, 22.90), (0.09, 22.96), (0.0, 22.98)], -0.05)
    # lesene coi capitellini
    for a, b in ((-WA, -6.32), (-2.88, -2.24), (1.83, 2.45), (6.32, WA)):
        box(CA, a, b, z0, 24.3, DM - 0.3, D3)
        corsa(MA, [(a, DM), (a, D3), (b, D3), (b, DM)], [(0.0, 23.72), (0.03, 23.73), (0.03, 23.77), (0.0, 23.78)], -0.05)
        posa(FI, S["lesena"], (a + b) / 2, 23.76, D3 - 0.06, (b - a) / 1.6, 1, 0.48 / 1.5)
        lontana(FI, [(a, 23.78), (b, 23.78), (b + 0.12, 24.24), (a - 0.12, 24.24)], DM, D3 + 0.12)
    for s in (-1, 1):
        box(CA, *X(s, 6.3, WA), z0, 24.9, -2.35, D3)
        box(CA, *X(s, 5.5, WA - 0.02), z0, 24.9, -2.35, -1.2)
    box(CA, -WA + 0.02, WA - 0.02, z0, 25.0, -2.35, -1.75)
    # trabeazione: fascia a incassi, mensole fitte con le rosette, gocciolatoio
    pl = [(-WA, -2.35), (-WA, D3), (WA, D3), (WA, -2.35)]
    corsa(MA, pl, [(0.0, 24.20), (0.03, 24.22), (0.03, 24.28), (0.0, 24.29)], -0.3)
    corsa(OM, pl, [(-0.05, 24.26), (-0.05, 24.56)], -0.3)
    corsa(MA, pl, [(0.0, 24.50), (0.0, 24.56), (0.05, 24.59), (0.05, 24.63), (0.0, 24.64), (0.0, 24.98)], -0.3)
    corsa(MA, pl, [(0.0, 24.96), (0.46, 24.97), (0.46, 25.05), (0.52, 25.08)], -0.3)
    corsa(SC, pl, [(0.52, 25.07), (0.56, 25.09), (0.56, 25.16), (0.66, 25.30), (0.66, 25.37), (-1.9, 25.44)], -1.9)
    for p, q in segmenti(pl):
        h, base = su_faccia(p, q)
        n = round(2 * h / 0.99)
        for k in range(n + 1):                             # listelli fra gli incassi
            x = -h + 2 * h * k / n
            box(MA, max(-h, x - 0.13), min(h, x + 0.13), 24.28, 24.51, -0.1, 0.0)
        n = round(2 * h / 0.47)
        for k in range(n):
            x = -h + 2 * h * (k + 0.5) / n
            mensola(x, 0.085, [(-0.02, 24.62), (0.38, 24.80), (0.40, 24.97)])
            wedge(ME, x - 0.085, x + 0.085, [(-0.02, 24.62), (0.12, 24.62), (0.16, 24.70), (0.30, 24.72), (0.38, 24.80), (0.40, 24.97), (-0.02, 24.97)])
            if k:
                fiore(FI, (x - h / n, 24.80, 0.02), (0, 0, 1), 0.105, 0.6)
        kit.frame[:] = base


# ---- navata, cappelle, transetto, coro -----------------------------------------------------------------------------------
LES_N = (6.35, 12.15, 17.95, 24.0)
FIN_N = (3.95, 9.35, 15.10, 20.90)


def finestrone(c):
    """finestrone strombato con la larga fascia d'intonaco chiaro."""
    r, R, z0, zs = 0.55, 0.92, 12.6, 15.55
    anello(IN, contorno_arco(c, r, z0 + 0.45, zs), contorno_arco(c, R, z0, zs), [(0.0, -0.80), (0.0, -0.62), (1.0, 0.0), (1.0, -0.80)])
    anello(IN, contorno_arco(c, R - 0.02, z0 + 0.01, zs), contorno_arco(c, R + 0.20, z0 - 0.12, zs), [(0.0, -0.05), (0.0, 0.03), (1.0, 0.025), (1.0, -0.05)])
    prisma(VE, contorno_arco(c, r + 0.03, z0 + 0.42, zs), -0.80, -0.66)
    for x in (-0.28, 0.0, 0.28):
        box(FE, c + x - 0.013, c + x + 0.013, z0 + 0.45, zs + 0.45, -0.67, -0.63)
    for k in range(8):
        box(FE, c - r, c + r, z0 + 0.62 + 0.42 * k, z0 + 0.65 + 0.42 * k, -0.67, -0.635)


def navata():
    box(CN, -XN + 0.95, XN - 0.95, 9.5, GRONDA - 0.3, T0 + 0.1, -1.8)
    for s in (-1, 1):
        base = lato(s, XN, 0.0)
        tagli = [1.7, 6.60, 12.30, 18.05, -T0 + 0.3]
        for c, a, b in zip(FIN_N, tagli, tagli[1:]):
            muro_forato(CN, *X(s, a, b), 9.6, GRONDA - 0.25, contorno_arco(s * c, 0.92, 12.6, 15.55, 16), -1.0, 0.0)
            finestrone(s * c)
        for y in LES_N:
            box(IN, *X(s, y - 0.42, y + 0.42), 10.0, GRONDA - 0.18, -0.05, 0.16)
            if s < 0:
                tube(PL, (s * y, 10.2, 0.24), (s * y, GRONDA - 0.45, 0.24), 0.065, seg=6)
                box(PL, s * y - 0.14, s * y + 0.14, GRONDA - 0.50, GRONDA - 0.16, 0.12, 0.38)
        a, b = X(s, 1.7, -T0 + 0.2)
        corsa(MA, [(a, 0.0), (b, 0.0)], [(0.0, 19.30), (0.05, 19.33), (0.05, 19.40), (0.12, 19.46), (0.18, 19.48)], -0.3)
        corsa(TT, [(a, 0.0), (b, 0.0)], [(0.18, 19.47), (0.24, 19.49), (0.24, GRONDA - 0.03), (-0.3, GRONDA)], -0.3)
        kit.frame[:] = base
    falde(CO, XN - 0.02, GRONDA, COLMO, T0 + 0.15, -2.2)
    box(CN, -XN, XN, 16.0, GRONDA, T0 - 0.02, T0 + 0.5)
    prisma(CN, [(-XN, GRONDA - 0.1), (XN, GRONDA - 0.1), (0.0, COLMO - 0.16)], T0 - 0.02, T0 + 0.4)
    box(CO, -0.14, 0.14, COLMO - 0.05, COLMO + 0.07, T0, -2.3)


def falde(mat, h, z0, z1, d0, d1):
    prisma(mat, [(-h, z0 - 0.1), (h, z0 - 0.1), (h, z0 + 0.06), (0.0, z1), (-h, z0 + 0.06)], d0, d1)


def fianchi():
    """muro basso delle cappelle, che continua sotto il transetto: lesene, copertina, risvolto della trabeazione."""
    for s in (-1, 1):
        box(CB, *X(s, XN - 0.6, W - 0.12), -0.5, CAPPELLE - 0.12, T0 + 0.05, -1.0)
        box(TT, *X(s, XN - 0.05, W - 0.05), CAPPELLE - 0.14, CAPPELLE, T0 + 0.05, -0.5)
        base = lato(s, W - 0.12, 0.0)
        a, b = X(s, 1.4, -T1 if s > 0 else -T1)
        box(CB, a, b, -0.5, CAPPELLE - 0.1, -0.4, 0.0)
        a, b = X(s, 1.6, -T1)
        box(SC, a, b, CAPPELLE - 0.12, CAPPELLE + 0.03, -0.45, 0.13)
        for y in (6.30, 12.1, 17.9, 24.3, 30.9, 36.4):
            x0, x1 = X(s, y - 0.6, y + 0.6)
            box(CB, x0, x1, -0.5, 9.7, -0.1, 0.14)
            corsa(MO, [(x0, -0.1), (x0, 0.14), (x1, 0.14), (x1, -0.1)], [(0.0, 9.28), (0.04, 9.30), (0.04, 9.36), (0.0, 9.38), (0.0, 9.62), (0.06, 9.68), (0.06, 9.76), (0.14, 9.84)], -0.1)
            corsa(SC, [(x0, -0.1), (x0, 0.14), (x1, 0.14), (x1, -0.1)], [(0.14, 9.83), (0.20, 9.86), (0.20, 9.97), (-0.1, 10.10)], -0.1)
            if y > 6:
                corsa(ZO, [(x0, -0.1), (x0, 0.14), (x1, 0.14), (x1, -0.1)], [(0.16, -0.5), (0.14, 0.70), (0.09, 0.86), (0.0, 1.0)], -0.1)
        a, b = X(s, 24.9, -T1)
        corsa(ZO, [(a, 0.0), (b, 0.0)], [(0.17, -0.5), (0.15, 0.70), (0.10, 0.86), (0.0, 1.0)], -0.1)
        if s < 0:
            tube(PL, (-2.45, 1.2, 0.10), (-2.45, 9.95, 0.10), 0.065, seg=6)
            box(PL, -2.58, -2.32, 9.75, 10.0, 0.0, 0.24)
            box(ZO, -1.62, -0.72, 2.45, 3.05, 0.0, 0.16)    # targa della via, liscia
        kit.frame[:] = base


def transetto():
    zt = TERRAZZA
    xt = W - 0.25
    # volume chiuso, muri di testa a tre specchi con la finestra in mezzo
    box(CN, -xt + 0.5, xt - 0.5, 9.0, zt - 0.1, T1 + 0.5, T0 - 0.5)
    box(CB, -xt + 0.5, xt - 0.5, -0.5, 9.5, T1 + 0.02, T0)
    for d0, d1 in ((T0 - 0.55, T0), (T1, T1 + 0.55)):
        box(CN, -xt, xt, 9.0, zt - 0.1, d0, d1)
    for s in (-1, 1):
        base = lato(s, xt, 0.0)
        a, b = X(s, -T0, -T1)
        c = (a + b) / 2
        muro_forato(CN, a, b, 9.5, zt - 0.1, contorno_arco(c, 0.92, 11.2, 13.2, 16), -1.0, 0.0)
        r, R, z0, zs = 0.55, 0.92, 11.2, 13.2
        anello(IN, contorno_arco(c, r, z0 + 0.35, zs), contorno_arco(c, R, z0, zs), [(0.0, -0.80), (0.0, -0.62), (1.0, 0.0), (1.0, -0.80)])
        anello(IN, contorno_arco(c, R - 0.02, z0 + 0.01, zs), contorno_arco(c, R + 0.20, z0 - 0.12, zs), [(0.0, -0.05), (0.0, 0.03), (1.0, 0.025), (1.0, -0.05)])
        prisma(VE, contorno_arco(c, r + 0.03, z0 + 0.32, zs), -0.80, -0.66)
        for x in (-0.28, 0.0, 0.28):
            box(FE, c + x - 0.013, c + x + 0.013, z0 + 0.35, zs + 0.45, -0.67, -0.63)
        for k in range(5):
            box(FE, c - r, c + r, z0 + 0.6 + 0.42 * k, z0 + 0.63 + 0.42 * k, -0.67, -0.635)
        for y in (-T0 + 0.45, -T0 + 4.2, -T1 - 4.2, -T1 - 0.45):
            box(IN, *X(s, y - 0.4, y + 0.4), 9.95, zt - 0.2, -0.05, 0.14)
        kit.frame[:] = base
    # coro
    x0, x1 = -6.1, 4.2
    box(CB, x0, x1, -0.5, zt - 0.1, C1, T1 + 0.1)
    for y in (0.3, 0.7):
        for s, x in ((-1, -x0), (1, x1)):
            base = lato(s, x, 0.0)
            yy = -T1 + 9.3 * y
            box(IN, s * yy - 0.55, s * yy + 0.55, 11.4, 14.0, -0.05, 0.03)
            box(VE, s * yy - 0.42, s * yy + 0.42, 11.53, 13.87, -0.05, 0.045)
            kit.frame[:] = base
    # copertina che gira attorno al transetto e al coro, terrazza di lastre
    pl = [(x0, C1), (x0, T1), (-xt, T1), (-xt, T0), (-XN - 0.2, T0)]
    pr = [(XN + 0.2, T0), (xt, T0), (xt, T1), (x1, T1), (x1, C1), (x0, C1)]
    for g in (pl, pr):
        corsa(MA, g, [(0.0, zt - 0.32), (0.05, zt - 0.29), (0.05, zt - 0.22), (0.12, zt - 0.16)], -0.3)
        corsa(TT, g, [(0.12, zt - 0.17), (0.18, zt - 0.15), (0.18, zt + 0.16), (-0.35, zt + 0.20)], -0.35)
    box(TT, -xt + 0.1, xt - 0.1, zt - 0.12, zt, T1 + 0.1, T0 - 0.02)
    box(TT, x0 + 0.1, x1 - 0.1, zt - 0.12, zt, C1 + 0.1, T1 + 0.2)
    # corpo basso nell'angolo del coro
    box(CB, -10.8, x0 + 0.1, -0.5, CAPPELLE - 0.05, -41.9, T1 + 0.1)
    box(TT, -10.85, x0 + 0.1, CAPPELLE - 0.07, CAPPELLE + 0.08, -41.95, T1 + 0.1)


# ---- campanile -----------------------------------------------------------------------------------------------------------
XC = 13.88


def quadro(h, dc, hd):
    return [(XC - h, dc - hd), (XC - h, dc + hd), (XC + h, dc + hd), (XC + h, dc - hd), (XC - h, dc - hd)]


def giro(mat, h, dc, hd, prof, dietro=-0.3):
    """modanatura tutt'intorno a un piano del campanile."""
    v, f, n = [], [], len(prof) + 2
    for o, z in list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]:
        v += [kit.P(XC + a * (h + o), z, dc + b * (hd + o)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    for j in range(n):
        for i in range(4):
            f.append([4 * j + i, 4 * j + (i + 1) % 4, 4 * ((j + 1) % n) + (i + 1) % 4, 4 * ((j + 1) % n) + i])
    kit.add(mat, v, f)


def facce(h, dc, hd):
    return quattro(XC, dc, h, hd)


def colonnina(mat, x, d, z0, z1, r, cap=0.36):
    """colonnina liscia con base e capitello a foglie."""
    lathe(mat, x, d, z0, [(0.0, 1.35 * r), (0.35 * r, 1.45 * r), (0.8 * r, 1.3 * r), (1.0 * r, 1.05 * r), (z1 - z0 - cap, 0.90 * r), (z1 - z0 - cap + 0.03, 1.1 * r), (z1 - z0 - cap + 0.06, 0.9 * r)], seg=10)
    posa(FI, S["colonna"], x, z1 - cap, d, cap / 0.44)
    lontano_tornito(FI, x, d, [(z1 - cap, r), (z1, 1.7 * r)], 4)


def campanile():
    # ---- piano terra: muro liscio, finestra a edicola, grandi mensole incavate
    h, dc, hd = 2.72, -1.85, 2.87
    box(CB, XC - h, XC + h, -0.5, 9.6, dc - hd, dc + hd)
    giro(ZO, h, dc, hd, [(0.26, -0.5), (0.26, 0.62), (0.16, 0.72)])
    giro(ZO, h, dc, hd, [(0.16, 0.70), (0.24, 0.76), (0.27, 0.86), (0.24, 0.98), (0.12, 1.06), (0.0, 1.12)])
    giro(MO, h, dc, hd, [(0.0, 7.62), (0.05, 7.65), (0.05, 7.74), (0.0, 7.78)])
    giro(MO, h, dc, hd, [(0.0, 8.28), (0.07, 8.32), (0.07, 8.42), (0.12, 8.46), (0.12, 8.52)])
    giro(OM, h, dc, hd, [(0.0, 8.50), (0.0, 9.30)])
    giro(MO, h, dc, hd, [(0.40, 9.22), (0.44, 9.24), (0.44, 9.38), (0.50, 9.42), (0.50, 9.50)])
    giro(SC, h, dc, hd, [(0.50, 9.49), (0.60, 9.52), (0.60, 9.62), (0.68, 9.74), (0.68, 9.84), (-0.4, 9.95)], -0.4)
    for i, (fr, l) in enumerate(facce(h, dc, hd)):
        base, kit.frame[:] = kit.frame[:], fr
        n = 7
        for k in range(n):                                 # mensole a quarto di cerchio, scavate
            x = -l + 2 * l * k / (n - 1)
            w = 0.13
            curva = [(0.42 - 0.40 * math.cos(u), 8.60 + 0.62 * math.sin(u)) for u in (math.pi / 2 * j / 6 for j in range(7))]
            wedge(MO, x - w, x + w, [(-0.05, 8.52), (0.06, 8.52)] + curva[1:] + [(0.44, 9.26), (-0.05, 9.26)])
            lathe(MO, x, 0.03, 8.50, [(0.0, 0.05), (0.06, 0.13), (0.13, 0.13), (0.16, 0.08)], seg=8)
        if i != 3:
            finestra_terra() if i == 0 else None
        kit.frame[:] = base
    for x, d, r in ((11.25, 1.35, 0.32), (11.55, 1.50, 0.22), (11.0, 1.15, 0.25), (12.3, 1.50, 0.16), (16.6, 1.45, 0.20)):   # ciuffi d'erba
        cespuglio(x, d, 9.75, r)
    cespuglio(11.15, 1.25, 9.15, 0.30)
    # ---- secondo piano: dado, toro, cantonali ionici, finestre, mensole
    h, dc, hd = 2.72, -1.95, 2.68
    box(CA, XC - h - 0.03, XC + h + 0.03, 9.7, 11.60, dc - hd - 0.03, dc + hd + 0.03)
    toro = [(0.03, 11.55), (0.12, 11.60), (0.19, 11.70), (0.21, 11.80), (0.19, 11.90), (0.12, 12.00), (0.03, 12.05), (0.0, 12.10)]
    y0, y1 = dc - hd, dc + hd                              # il toro si ferma ai lati della finestra di fronte, che scende fino al cornicione
    corsa(CA, [(XC, y0), (XC - h, y0), (XC - h, y1), (XC - 1.22, y1), (XC - 1.22, y1 - 0.25)], toro)
    corsa(CA, [(XC + 1.22, y1 - 0.25), (XC + 1.22, y1), (XC + h, y1), (XC + h, y0), (XC, y0)], toro)
    box(CA, XC - h + 0.6, XC + h - 0.6, 11.5, 18.2, dc - hd + 0.6, dc + hd - 0.6)
    for i, (fr, l) in enumerate(facce(h, dc, hd)):
        base, kit.frame[:] = kit.frame[:], fr
        if i == 3:
            box(CA, -l + 0.02, l - 0.02, 11.5, 18.2, -0.7, -0.08)
        else:
            (edicola if i == 0 else bifora)(l)
        for q in (-1, 1):                                  # cantonali
            a, b = sorted((q * (l - 1.30), q * l))
            box(CA, a, b, 11.5, 17.2, -0.3, 0.0)
            box(CA, a - (0.0 if q < 0 else 0.03), b + (0.03 if q < 0 else 0.0), 15.84, 15.92, -0.2, 0.045)
            box(MA, a, b, 16.86, 17.06, -0.2, 0.07)
            for x, s in ((a + 0.06, 1), (b - 0.06, -1)):
                voluta(MA, x, 16.72, 0.13, 0.27, s, 0.18)
        n = 11
        for k in range(n):                                 # mensole a S
            x = -l + 0.02 + (2 * l - 0.04) * k / (n - 1)
            mensola(x, 0.105, [(-0.02, 17.52), (0.36, 17.78), (0.40, 18.05)])
            wedge(ME, x - 0.105, x + 0.105, [(-0.02, 17.52), (0.10, 17.52), (0.16, 17.60), (0.15, 17.72), (0.24, 17.78), (0.36, 17.80), (0.40, 17.88), (0.40, 18.05), (-0.02, 18.05)])
        kit.frame[:] = base
    giro(MA, h, dc, hd, [(0.0, 17.05), (0.02, 17.07), (0.02, 17.18), (0.05, 17.19), (0.05, 17.30), (0.10, 17.34), (0.10, 17.40), (0.0, 17.42)])
    giro(OM, h, dc, hd, [(-0.01, 17.40), (-0.01, 18.05)])
    giro(SC, h, dc, hd, [(0.42, 18.03), (0.47, 18.06), (0.47, 18.16), (0.52, 18.20), (0.60, 18.36), (0.60, 18.44), (-0.5, 18.56)], -0.6)
    box(TT, XC - h, XC + h, 18.2, 18.50, dc - hd, dc + hd)
    # ---- terzo piano: coppie di colonne inanellate agli angoli, monofore col bastone tondo
    h, dc, hd = 2.45, -2.02, 2.25
    box(CA, XC - h + 0.55, XC + h - 0.55, 18.3, 25.2, dc - hd + 0.55, dc + hd - 0.55)
    giro(CA, h, dc, hd, [(0.10, 18.4), (0.10, 18.72), (0.0, 18.76)])
    for i, (fr, l) in enumerate(facce(h, dc, hd)):
        base, kit.frame[:] = kit.frame[:], fr
        zs, z0 = 22.55, 18.95
        muro_forato(CA, -l, l, 18.4, 24.7, contorno_arco(0.0, 0.62, z0, zs, 14), -0.56, 0.0)
        monofora(z0, zs, i == 3)
        for q in (-1, 1):
            x = q * (l - 0.38)
            r = 0.215
            box(CA, *sorted((q * (l - 0.78), q * l)), 18.4, 24.15, -0.2, 0.05)
            lathe(CA, x, 0.13, 18.60, [(0.0, 0.30), (0.12, 0.30), (0.14, 0.27), (0.22, 0.28), (0.28, r), (1.95, r), (1.97, 0.27), (2.02, 0.30), (2.10, 0.30), (2.15, 0.27), (2.17, r), (5.38, 0.185), (5.40, 0.22), (5.44, 0.22), (5.46, 0.185)], seg=12)
            posa(FI, S["colonna"], x, 24.04, 0.13, 0.50 / 0.44)
            lontano_tornito(FI, x, 0.13, [(24.04, 0.2), (24.5, 0.36)], 4)
            a, b = sorted((q * (l - 0.76), q * (l + 0.10)))
            corsa(MA, [(a, -0.1), (a, 0.40), (b, 0.40), (b, -0.1)], [(0.0, 24.50), (0.0, 24.60), (0.03, 24.61), (0.03, 24.72), (0.0, 24.74), (0.0, 25.0)], -0.3)
        kit.frame[:] = base
    giro(MA, h, dc, hd, [(0.0, 24.10), (0.0, 24.15), (0.04, 24.17), (0.04, 24.24), (0.0, 24.26), (0.0, 24.50), (0.05, 24.52), (0.05, 24.62), (0.09, 24.64), (0.09, 24.74), (0.04, 24.76), (0.04, 25.02)])
    # cornice con le risalite agli angoli
    u, w, e = h + 0.10, hd + 0.10, 0.86
    pl = []
    for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
        k = {(-1, -1): [(-u + e, -w), (-u + e, -w - 0.30), (-u - 0.30, -w - 0.30), (-u - 0.30, -w + e), (-u, -w + e)],
             (-1, 1): [(-u, w - e), (-u - 0.30, w - e), (-u - 0.30, w + 0.30), (-u + e, w + 0.30), (-u + e, w)],
             (1, 1): [(u - e, w), (u - e, w + 0.30), (u + 0.30, w + 0.30), (u + 0.30, w - e), (u, w - e)],
             (1, -1): [(u, -w + e), (u + 0.30, -w + e), (u + 0.30, -w - 0.30), (u - e, -w - 0.30), (u - e, -w)]}[(a, b)]
        pl += k
    pl = [(XC + x, dc + y) for x, y in pl]
    pl.append(pl[0])
    corsa(MA, pl, [(0.0, 24.98), (0.04, 25.0), (0.10, 25.08), (0.10, 25.14)], -0.35)
    corsa(SC, pl, [(0.10, 25.13), (0.19, 25.16), (0.19, 25.27), (0.27, 25.42), (0.27, 25.52), (-0.4, 25.62)], -0.4)
    box(TT, XC - u, XC + u, 25.0, 25.60, dc - w, dc + w)


def cespuglio(x, d, z, r):
    for k in range(7):
        u = 2.4 * k
        kit.ball(ER, x + 0.55 * r * math.cos(u), z + r * (0.15 + 0.22 * (k % 3)), d + 0.4 * r * math.sin(u), r * (0.42 + 0.06 * (k % 3)), 6)


def finestra_terra():
    """piccola edicola sul fronte: due colonnine, architrave e cornicetta, davanzale."""
    box(OM, -0.62, 0.62, 4.75, 7.0, -0.05, 0.012)
    box(BU, -0.42, 0.42, 4.85, 6.25, -0.05, 0.022)
    prisma(BU, contorno_arco(0.0, 0.42, 6.2, 6.25, 10), -0.05, 0.022)
    arco(MO, 0.0, 6.25, 0.56, 0.56, 0.14, -0.02, 0.07, n=12)
    for q in (-1, 1):
        box(MO, *sorted((q * 0.42, q * 0.56)), 4.75, 6.25, -0.02, 0.07)
        colonnina(MO, q * 0.78, 0.13, 4.72, 7.0, 0.10, 0.30)
    corsa(MO, [(-0.95, -0.05), (-0.95, 0.22), (0.95, 0.22), (0.95, -0.05)], [(0.0, 7.0), (0.0, 7.10), (0.03, 7.12), (0.03, 7.24), (0.0, 7.26), (0.0, 7.42), (0.06, 7.48), (0.14, 7.52), (0.14, 7.60), (0.20, 7.66), (0.20, 7.70), (0.0, 7.76)], -0.3)
    corsa(MO, [(-0.95, -0.05), (-0.95, 0.22), (0.95, 0.22), (0.95, -0.05)], [(-0.08, 4.38), (0.0, 4.48), (0.06, 4.54), (0.10, 4.60), (0.10, 4.70), (0.0, 4.73)], -0.3)


def edicola(l):
    """secondo piano, fronte: finestra architravata fra due colonne, nella specchiatura fra i cantonali."""
    b = l - 1.30
    muro_forato(CA, -b, b, 11.5, 17.2, contorno_arco(0.0, 0.46, 11.62, 13.9, 12), -0.6, -0.10)
    prisma(BU, contorno_arco(0.0, 0.50, 11.6, 13.9, 12), -0.68, -0.55)
    arco(MA, 0.0, 13.9, 0.60, 0.60, 0.14, -0.12, -0.03, n=14)
    for q in (-1, 1):
        box(MA, *sorted((q * 0.45, q * 0.62)), 13.78, 13.90, -0.55, 0.0)
        colonnina(CA, q * 0.98, 0.12, 9.93, 14.75, 0.165, 0.42)
    pl = [(-1.18, -0.12), (-1.18, 0.24), (1.18, 0.24), (1.18, -0.12)]
    corsa(MA, pl, [(0.0, 14.74), (0.0, 14.86), (0.03, 14.87), (0.03, 14.98), (0.0, 15.0), (0.0, 15.16), (0.06, 15.20), (0.12, 15.24)], -0.2)
    corsa(SC, pl, [(0.12, 15.23), (0.22, 15.26), (0.22, 15.34), (0.27, 15.42), (0.27, 15.46), (-0.2, 15.50)], -0.2)


def bifora(l):
    """secondo piano, fianchi: due luci ad arco con la colonnina in mezzo, sotto la stessa cornice."""
    b = l - 1.30
    for q in (-1, 1):
        muro_forato(CA, *sorted((0.0, q * b)), 11.5, 14.76, contorno_arco(q * 0.55, 0.36, 11.62, 13.85, 12), -0.6, -0.16)
        prisma(BU, contorno_arco(q * 0.55, 0.40, 11.6, 13.85, 12), -0.68, -0.55)
        box(MA, *sorted((q * 0.88, q * 1.12)), 13.74, 13.86, -0.4, -0.10)
    box(CA, -b, b, 14.74, 17.2, -0.6, -0.10)
    colonnina(CA, 0.0, -0.05, 11.95, 14.75, 0.13, 0.40)
    pl = [(-1.14, -0.12), (-1.14, 0.08), (1.14, 0.08), (1.14, -0.12)]
    corsa(MA, pl, [(0.0, 14.74), (0.0, 14.86), (0.03, 14.87), (0.03, 14.98), (0.0, 15.0), (0.0, 15.16), (0.06, 15.20), (0.12, 15.24)], -0.2)
    corsa(SC, pl, [(0.12, 15.23), (0.22, 15.26), (0.22, 15.34), (0.27, 15.42), (0.27, 15.46), (-0.2, 15.50)], -0.2)


def monofora(z0, zs, murata):
    prisma(CA if murata else BU, contorno_arco(0.0, 0.65, z0 - 0.02, zs, 14), -0.70, -0.30 if murata else -0.52)
    for r, t, d in ((0.72, 0.10, 0.03), (0.60, 0.06, -0.12)):
        arco(MA, 0.0, zs, r, r, t, d - 0.25, d, n=14)
        for q in (-1, 1):
            box(MA, *sorted((q * (r - t), q * r)), z0 - 0.02, zs, d - 0.25, d)
    R = 0.90                                               # bastone tondo che gira attorno
    pts = [(-R, 18.95, 0.05)] + [(R * math.cos(math.pi - math.pi * k / 14), zs + R * math.sin(math.pi * k / 14), 0.05) for k in range(15)] + [(R, 18.95, 0.05)]
    cordone(CA, pts, 0.125, 0, 8)
    for q in (-1, 1):
        lathe(CA, q * R, 0.05, 18.74, [(0.0, 0.20), (0.12, 0.20), (0.15, 0.16), (0.22, 0.16), (0.25, 0.125)], seg=8)
    # conchiglia sulla mensola in chiave
    lathe(FI, 0.0, 0.06, 23.30, [(0.0, 0.05), (0.18, 0.13), (0.36, 0.19), (0.44, 0.15), (0.50, 0.21), (0.56, 0.17)], seg=9)
    for k in range(7):
        u = math.pi * (0.12 + 0.76 * k / 6)
        prisma(FI, [(0.05 * math.cos(u), 23.85 + 0.03 * math.sin(u)), (0.30 * math.cos(u - 0.17), 23.85 + 0.42 * math.sin(u - 0.17)), (0.34 * math.cos(u), 23.85 + 0.48 * math.sin(u)), (0.30 * math.cos(u + 0.17), 23.85 + 0.42 * math.sin(u + 0.17))], -0.05, 0.16)
    lontana(FI, [(-0.12, 23.35), (0.12, 23.35), (0.30, 24.05), (0.0, 24.35), (-0.30, 24.05)], 0.0, 0.18)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni: scatole semplici e invisibili."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for s in (-1, 1):
        box(CB, *X(s, PC, W), -0.5, 11.5, -1.6, 0.10)
        box(CB, *X(s, 6.5, W), -0.5, CAPPELLE, T0, -1.6)
    box(CB, -PC, PC, 0.9, 11.5, -1.6, -0.47)
    box(GR, -PC, PC, -0.4, 0.95, -0.6, 0.0)
    rampa()
    box(CA, -WN, WN, 11.5, 20.9, -1.85, D2)
    box(CA, -WA, WA, 20.9, Z3, -2.35, D3)
    box(CN, -XN, XN, -0.5, GRONDA, T0, -1.8)
    prisma(CO, [(-XN, GRONDA), (XN, GRONDA), (0.0, COLMO)], T0, -2.2)
    box(CN, -W + 0.1, W - 0.1, -0.5, TERRAZZA, T1, T0)
    box(CN, -6.1, 4.2, -0.5, TERRAZZA, C1, T1)
    box(CB, -10.8, -6.1, -0.5, CAPPELLE, -41.9, T1)
    box(CB, XC - 2.8, XC + 2.8, -0.5, 9.8, -4.75, 1.05)
    box(CA, XC - 2.8, XC + 2.8, 9.8, 18.5, -4.7, 0.78)
    box(CA, XC - 2.6, XC + 2.6, 18.5, 25.6, -4.4, 0.4)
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
    scultura.figure(), scultura.santi()
    S.update(colonna=scultura.leggera("capitello", 700), lesena=scultura.leggera("capitello_lesena", 600), stemma=scultura.leggera("stemma", 900))
    primo_ordine()
    portale()
    pluviale()
    secondo_ordine()
    attico()
    navata()
    fianchi()
    transetto()
    campanile()
    gradini()
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.80
    ob["lod1_fermi"] = ",".join((CB, CA, CN, ZO, IN, VE, BU, TT, CO, GR, OM))
    ob["lod1_via"] = ",".join((FI, FE, ER, LE, ME))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("galatone_cm_", 1591, {
        CB: ("conci", 256, 9, 5, 0.04, 1.16, 0.05), CA: ("conci", 256, 9, 5, 0.045, 1.14, 0.07), CN: ("conci", 256, 9, 5, 0.04, 1.09, 0.05),
        MO: rumore(0.08, 0.006), MA: rumore(0.10, 0.010), SC: rumore(0.18, 0.03), FI: rumore(0.08, 0.004), FR: rumore(0.08, 0.004), ZO: rumore(0.08, 0.006), IN: rumore(0.05, 0.004), VE: ("conci", 128, 4, 4, 0.10, 0.45, 0.10),
        FE: rumore(0.05, 0.0), LE: rumore(0.10, 0.01), BU: rumore(0.05, 0.0), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.12), TT: ("conci", 128, 5, 4, 0.05, 0.88, 0.04), CO: ("conci", 128, 8, 10, 0.12, 0.78, 0.10),
        OM: rumore(0.06, 0.0), PL: rumore(0.05, 0.0), ME: rumore(0.10, 0.010), ER: rumore(0.25, 0.05)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
