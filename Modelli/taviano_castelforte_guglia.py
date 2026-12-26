"""
Guglia gotica di Castelforte (taviano_castelforte_guglia), nel cortile a sud-est del castello, fra Taviano e Racale: torre sottile di carparo alta
28,5 metri, del Novecento. Basamento, fusto con le monofore, balcone con la loggetta ad archi acuti, tettoia di coppi, garitte pensili a tre piani,
ultimo piano di maioliche e punta a quattro losanghe bianche. Dietro, il muro ad archi del cortile.

    blender -b Modelli/taviano_castelforte_guglia.blend --python Modelli/taviano_castelforte_guglia.py [-- bozza]

Le quattro facce si scrivono una volta sola: giro() porta il piano di lavoro su sud-ovest (0), sud-est (1), nord-est (2), nord-ovest (3); x va verso
destra di chi guarda, d = metri dall'asse della torre, z = metri dal piede. Le feritoie delle facce 2 e 3 sono a specchio.
Fonti, misure e cose stimate: Tools/sorgenti/taviano_castelforte_guglia/LEGGIMI.md.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura
from scultura import solido

ID = "taviano_castelforte_guglia"
CO, CV, CS, CH, BU, RS, CE, FE, LE, MA, BL, AR, VI, CR, CP, VE, GI, LI, IT, ER, PV, OM, MU = ("cfg_" + n for n in (
    "conci", "vecchi", "scuri", "cornici", "buio", "rosata", "cemento", "ferro", "legno", "maiolica", "azzurro", "arancio", "viola", "crema", "coppi", "verde",
    "giallo", "lichene", "intonaco", "erba", "lastre", "ombra", "muschio"))
kit.COLORS.update({
    CO: (0.72, 0.60, 0.44), CV: (0.59, 0.49, 0.37), CS: (0.445, 0.375, 0.29), OM: (0.20, 0.16, 0.125), MU: (0.42, 0.37, 0.22), CH: (0.72, 0.62, 0.47), BU: (0.075, 0.06, 0.05), RS: (0.78, 0.62, 0.50), CE: (0.52, 0.505, 0.475),
    FE: (0.13, 0.11, 0.10), LE: (0.30, 0.22, 0.15), MA: (0.93, 0.88, 0.79), BL: (0.17, 0.44, 0.62), AR: (0.86, 0.56, 0.24), VI: (0.42, 0.14, 0.25), CR: (0.82, 0.74, 0.61),
    CP: (0.61, 0.37, 0.20), VE: (0.15, 0.36, 0.20), GI: (0.84, 0.60, 0.17), LI: (0.60, 0.37, 0.15), IT: (0.80, 0.73, 0.62), ER: (0.52, 0.48, 0.25), PV: (0.63, 0.56, 0.45)})
kit.TILE.update({CO: 4.0, CV: 4.0, CS: 4.0, CH: 2.0, BU: 1.0, RS: 1.5, CE: 3.0, FE: 1.0, LE: 1.3, MA: 2.0, BL: 1.0, AR: 1.0, VI: 1.0, CR: 1.0, CP: 1.0, VE: 1.0, GI: 1.0, LI: 1.0,
                 IT: 1.5, ER: 1.0, PV: 4.0, OM: 1.0, MU: 1.0})
CASO = random.Random(28)

# ---- misure: mezze larghezze e quote dal piede --------------------------------------------------------------------------------------
BASE, BASE_Z = 2.25, 2.80                                           # basamento
F1 = 0.933                                                          # fusto basso, sotto il balcone
BALC, BZ0, BZ1 = 1.28, 6.33, 7.38                                   # parapetto del balcone (cima dei dentini)
COL, CZ, CAPZ = 1.14, 8.40, 8.70                                    # colonnine: asse, sotto e sopra il capitello
LOG, LOGZ = 1.25, 9.72                                              # muro sopra gli archi, sotto la tettoia
TET, TETZ = 1.617, 9.84                                             # orlo della tettoia
F2, RIS = 1.00, 14.70                                               # fusto di mezzo, risega
F3, P2 = 0.96, 18.97                                                # piano delle monofore, pavimento del piano aperto
F4, P3 = 0.717, 22.69                                               # piano aperto, pavimento dell'ultimo piano
F5 = 0.542                                                          # ultimo piano
CUSP, APICE = 26.28, 28.37                                          # cuspidi di pietra, punta
MURO = (1.60, 2.17)                                                 # muro del cortile: dentro e fuori, dalla parte di nord-est


# ---- piani di lavoro ------------------------------------------------------------------------------------------------------------------
def faccia(k):
    kit.frame[:] = ([0, 0, 1, 0, 0, -1], [0, 0, 0, 1, 1, 0], [0, 0, -1, 0, 0, 1], [0, 0, 0, -1, -1, 0])[k]


def PIANTA():
    kit.frame[:] = [0, 0, 1, 0, 0, 1]                               # x, y del modello


def giro(f):
    for k in range(4):
        faccia(k)
        f(k)


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def acuto(x0, x1, z0, zs, zt, n=4):
    """vano con l'arco a punta: due archi di cerchio dall'imposta zs alla chiave zt."""
    c, a, h = (x0 + x1) / 2, (x1 - x0) / 2, zt - zs
    r = (a * a + h * h) / (2 * a)
    k = math.atan2(h, r - a)
    m = [(c + a - r + r * math.cos(k * i / n), zs + r * math.sin(k * i / n)) for i in range(n + 1)]
    m[-1] = (c, zt)
    return [(x0, z0), (x1, z0)] + m + [(2 * c - x, z) for x, z in m[-2::-1]]


def lato(mat, h, bordo, fori=(), spesso=0.3):
    """una faccia della torre, larga da -h a h, coi fianchi tagliati a quartabuono: le quattro si chiudono da sole."""
    def dove(x, z, d):
        return kit.P(math.copysign(d, x) if abs(x) > h - 1e-6 else x, z, d)
    solido(mat, bordo, list(fori), h - spesso, h, dove=dove)


def quadro(mat, prof, tappo=(True, True)):
    """come un tornito, ma quadrato: prof = [(mezza larghezza, z)] dal basso in alto."""
    v = [(a * h, b * h, z) for h, z in prof for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(prof)
    f = [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(n - 1) for j in range(4)]
    f += [[3, 2, 1, 0]] * tappo[0] + [[4 * n - 4 + j for j in range(4)]] * tappo[1]
    kit.add(mat, v, f)


def buio(c, d):
    kit.prism(BU, c, d - 0.01, d + 0.012)


def ciuffo(x, y, z, alto=0.16, n=6):
    """erba secca cresciuta fra le pietre."""
    PIANTA()
    for i in range(n):
        a, k = CASO.random() * 6.3, 0.5 + CASO.random() * 0.6
        kit.tube(ER, (x + 0.02 * math.cos(a), z - 0.02, y + 0.02 * math.sin(a)), (x + 0.09 * math.cos(a) * k, z + alto * k, y + 0.09 * math.sin(a) * k), 0.007, 0.002, seg=3)


# ---- pezzi ----------------------------------------------------------------------------------------------------------------------------
def basamento():
    porta = acuto(-0.45, 0.45, 0.16, 1.55, 2.12)

    def f(k):
        lato(CO, BASE, rett(-BASE, BASE, -0.9, 2.62), [(porta, BASE - 0.32)] if k == 0 else (), 0.5)
        if k == 0:                                                  # porticina di tavole con le bandelle
            for i in range(6):
                a = -0.45 + i * 0.15
                kit.prism(LE, [p for p in ((a + 0.005, 0.16), (a + 0.145, 0.16), (a + 0.145, 1.55 + 0.5 * (1 - abs(a + 0.145) / 0.47)), (a + 0.005, 1.55 + 0.5 * (1 - abs(a + 0.005) / 0.47)))],
                          BASE - 0.33, BASE - 0.285 + 0.006 * (i % 2))
            for z in (0.55, 1.35):
                kit.box(FE, -0.43, 0.30, z, z + 0.05, BASE - 0.30, BASE - 0.272)
            scultura.anello(CH, porta, [(-0.62, 0.16), (0.62, 0.16)] + scultura.allarga(porta, 0.17)[2:], [(0, BASE - 0.05), (0, BASE + 0.03), (1, BASE + 0.03), (1, BASE - 0.05)])
            kit.box(PV, -0.62, 0.62, 0.0, 0.17, BASE - 0.33, BASE + 0.10)
    giro(f)
    quadro(CV, [(BASE - 0.05, 2.58), (BASE + 0.02, 2.62), (BASE + 0.07, 2.66), (BASE + 0.07, 2.79), (BASE + 0.05, 2.81), (F1 - 0.05, 2.90)], (True, False))
    for x, y in ((-1.6, -1.7), (0.4, -2.0), (1.8, -1.2), (2.05, 0.6), (1.5, 1.8), (-0.9, 2.0), (-2.0, 1.0), (-2.05, -0.6), (1.25, -1.35)):
        ciuffo(x, y, 2.83, 0.20, 7)
    PIANTA()
    for x, y, r in ((-1.2, -2.12, 0.16), (0.1, -2.18, 0.22), (1.3, -2.15, 0.13), (2.16, -0.7, 0.19), (2.14, 1.0, 0.14), (-2.15, 0.3, 0.17)):     # lichene arancio sull'orlo
        kit.slab(LI, [(x + r * (1 + 0.25 * math.sin(2.1 * i)) * math.cos(i * 0.9) * (1.6 if abs(y) > abs(x) else 0.6), y + r * math.sin(i * 0.9) * (0.4 if abs(y) > abs(x) else 1.5)) for i in range(7)], 2.77, 2.822)
    kit.slab(PV, [(-3.75, -3.75), (3.75, -3.75), (3.75, MURO[0] + 0.1), (-3.75, MURO[0] + 0.1)], -0.9, 0.16)                                    # gradino attorno, dalla parte del cortile


def fusto_basso():
    def f(k):
        c = (-0.09, 0.0, 0.0, 0.09)[k]
        w = acuto(c - 0.13, c + 0.13, 3.95, 4.62, 4.89, 3)
        lato(CO, F1, rett(-F1, F1, 2.75, BZ0 - 0.1), [(w, F1 - 0.12)], 0.4)
        buio(w, F1 - 0.12)
        for x in (c - 0.04, c + 0.045):                             # inferriata
            kit.tube(FE, (x, 3.95, F1 - 0.09), (x, 4.78, F1 - 0.09), 0.008, seg=3)
        for z in (4.15, 4.38, 4.60):
            kit.box(FE, c - 0.13, c + 0.13, z, z + 0.012, F1 - 0.098, F1 - 0.082)
        kit.prism(RS, [(c - 0.17, 3.63), (c - 0.05, 3.61), (c + 0.16, 3.64), (c + 0.17, 3.93), (c + 0.02, 3.955), (c - 0.16, 3.94)], F1 - 0.05, F1 + 0.085)      # masso sporgente sotto la finestra
        for a, w in ((-0.57, 0.33), (0.23, 0.32)) if k in (0, 3) else ((-0.31, 0.26), (0.47, 0.28)):     # mensoloni a doppia voluta
            a = a if k < 2 else -a
            m = [(F1 - 0.05, 6.20), (1.27, 6.20), (1.275, 6.04), (1.25, 5.94), (1.19, 5.87), (1.12, 5.84), (1.125, 5.70), (1.10, 5.58), (1.04, 5.49), (0.96, 5.43), (F1 - 0.05, 5.42)]
            kit.wedge(CV, a - w / 2, a + w / 2, m)
    giro(f)


def balcone():
    # soletta di cemento, scheggiata sull'orlo
    r = random.Random(5)
    for z0, z1, h, rotto in ((6.17, 6.265, 1.315, 0.075), (6.26, 6.345, 1.305, 0.045)):
        p = []
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for i in range(9):
                t = i / 9
                e = h - rotto * r.random() ** 2 * (2.2 if i in (0, 8) else 1)
                p.append(((a[0] + (b[0] - a[0]) * t) * (e if a[0] == b[0] else h), (a[1] + (b[1] - a[1]) * t) * (e if a[1] == b[1] else h)))
        kit.slab(CE, p, z0, z1)

    def f(k):
        lato(CO, BALC, rett(-BALC, BALC, BZ0, 7.13), (), 0.20)
        lato(CS, BALC - 0.075, rett(-BALC + 0.075, BALC - 0.075, 7.08, 7.29), (), 0.16)     # incavi fra i dentini
        for c in (-0.385, 0.385):                                   # dentini sotto le colonnine di mezzo
            kit.prism(MU, [(c - 0.115, 7.12), (c + 0.115, 7.12), (c + 0.085, 7.33), (c + 0.085, BZ1), (c - 0.085, BZ1), (c - 0.085, 7.33)], 1.0, BALC)
        for a, b in ((-1.03, -0.50), (-0.27, 0.27), (0.50, 1.03)):  # lastre chiare in cima
            kit.box(CH, a, b, 7.285, 7.335, 1.0, BALC + 0.012)
        if k == 0:                                                  # rappezzo d'intonaco caduto a meta'
            kit.prism(IT, [(-0.50, 6.36), (-0.12, 6.35), (0.30, 6.42), (0.33, 6.60), (0.24, 6.80), (0.02, 6.77), (-0.10, 6.90), (-0.30, 6.80), (-0.58, 6.86), (-0.54, 6.60)], BALC - 0.02, BALC + 0.014)
            kit.prism(BU, [(-0.52, 6.36), (-0.44, 6.44), (-0.47, 6.55), (-0.56, 6.47)], BALC, BALC + 0.018)
        for x, z, q in (((0.22, 6.90, 0.05), (0.36, 6.84, 0.035), (0.95, 6.45, 0.05)), ((-0.12, 6.86, 0.05), (0.10, 6.83, 0.065), (0.62, 6.42, 0.06)),
                        ((-0.7, 6.72, 0.05), (0.42, 6.95, 0.04)), ((0.55, 6.58, 0.06), (-0.3, 6.9, 0.04)))[k]:        # schegge saltate, pietra viva
            kit.prism(IT, [(x + q * (1.3 + 0.5 * math.sin(3.1 * i + x * 40)) * math.cos(i * 1.047), z + q * 0.6 * math.sin(i * 1.047)) for i in range(6)], BALC - 0.02, BALC + 0.004)
        # muro sopra gli archi: tre archi acuti per lato
        b, m = [(-LOG, CAPZ - 0.01)], 0.290
        for c in (-0.765, 0.0, 0.765):
            b += [(c - (x - c), z) for x, z in acuto(c - m, c + m, CAPZ - 0.01, CAPZ + 0.06, 9.17, 5)[2:]]
        lato(CV, LOG, b + [(LOG, CAPZ - 0.01), (LOG, LOGZ + 0.02), (-LOG, LOGZ + 0.02)], (), 0.18)
        porta = acuto(-0.19, 0.31, 7.35, 8.80, 9.10, 3)             # nucleo con la porticina stretta
        lato(CS, F2, rett(-F2, F2, 6.3, LOGZ + 0.02), [(porta, 0.71)], 0.32)
        buio(porta, 0.71)
    giro(f)
    PIANTA()
    for a in (-1, 1):                                               # blocchi d'angolo e colonnine
        for b in (-1, 1):
            kit.box(MU, *sorted((a * 1.03, a * (BALC + 0.001))), 7.10, BZ1, *sorted((b * 1.03, b * (BALC + 0.001))))
            kit.box(CV, *sorted((a * 1.062, a * (LOG - 0.006))), CAPZ - 0.008, LOGZ, *sorted((b * 1.062, b * (LOG - 0.006))))
            colonnina(a * COL, b * COL)
    for k in range(4):
        for c in (-0.385, 0.385):
            faccia(k)
            x, y, _ = kit.P(c, 0, COL)
            colonnina(x, y)


def colonnina(x, y):
    """fusto di pietra rosata, capitello a cubo svasato con le volute sulle quattro facce."""
    PIANTA()
    kit.lathe(RS, x, y, 0.0, [(BZ1 - 0.01, 0.125), (BZ1 + 0.045, 0.125), (BZ1 + 0.06, 0.104), (CZ - 0.05, 0.091), (CZ - 0.045, 0.112), (CZ + 0.005, 0.112)], seg=10)
    a, b, z0, z1 = 0.106, 0.150, CZ, CAPZ - 0.05
    v = [(x + s * h, y + t * h, z) for h, z in ((a, z0), (b, z1)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(CV, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    kit.box(CV, x - 0.157, x + 0.157, z1 - 0.005, CAPZ, y - 0.157, y + 0.157)
    for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):               # rilievi: due volute, un gambo e la foglia in mezzo
        def dove(u, t, e):                                          # u da -1 a 1 lungo la faccia, t da 0 a 1 in altezza, e = quanto esce
            h = a + (b - a) * t
            return (x + nx * (h + e) - ny * u * h, y + ny * (h + e) + nx * u * h, z0 + (z1 - z0) * t - e * 0.3)
        def rilievo(pt, e=0.013):
            n = len(pt)
            kit.add(RS, [dove(u, t, q) for q in (-0.004, e) for u, t in pt], [list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
        for s in (-1, 1):
            rilievo([(s * 0.52 + 0.36 * math.cos(q), 0.70 + 0.24 * math.sin(q)) for q in (math.pi * i / 4 for i in range(8))], 0.010)
            rilievo([(s * 0.52 + 0.15 * math.cos(q), 0.70 + 0.10 * math.sin(q)) for q in (math.pi * i / 3 for i in range(6))], 0.019)
        rilievo([(-0.75, 0.05), (0.75, 0.05), (0.75, 0.17), (-0.75, 0.17)])
        rilievo([(-0.13, 0.17), (0.13, 0.17), (0.20, 0.45), (0.0, 0.92), (-0.20, 0.45)], 0.016)


def tettoia():
    """soletta di cemento scrostata, una fila di coppi (qualcuno smaltato), erba."""
    r = random.Random(11)
    p = []
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for i in range(12):
            t = i / 12
            e = TET - 0.05 * r.random() ** 2
            p.append(((a[0] + (b[0] - a[0]) * t) * (e if a[0] == b[0] else TET), (a[1] + (b[1] - a[1]) * t) * (e if a[1] == b[1] else TET)))
    kit.slab(CE, p, 9.71, TETZ)
    quadro(CS, [(TET - 0.05, TETZ - 0.02), (TET - 0.05, TETZ + 0.02), (F2 - 0.03, 9.99)], (False, False))
    su = lambda d: TETZ + 0.02 + (TET - 0.05 - d) / (TET - 0.02 - F2) * 0.14

    def f(k):
        n, passo = 21, 0.152
        for i in range(n):
            x = (i - (n - 1) / 2) * passo + r.uniform(-0.01, 0.01)
            verdi = (10, 15) if k == 1 else (13, 17) if k == 2 else (4, 7) if k == 0 else (10, 12)
            m = CP
            if verdi[0] <= i < verdi[1] and r.random() < 0.95 or r.random() < 0.06:
                m = VE
            elif r.random() < 0.16:
                m = GI
            d0, d1 = TET + 0.035 + r.uniform(-0.015, 0.02), max(F2 - 0.02, abs(x) - 0.02)
            if d0 - d1 < 0.10:
                continue
            v = []
            for d, w, h in ((d0, 0.074, 0.062), (d1, 0.062, 0.052)):
                z = su(d) - 0.012
                v += [kit.P(x + w * math.cos(t), z + h * math.sin(t), d) for t in (math.pi * j / 5 for j in range(6))]
                v += [kit.P(x + (w - 0.016) * math.cos(t), z - 0.004 + (h - 0.016) * math.sin(t), d) for t in (math.pi * j / 5 for j in range(5, -1, -1))]
            kit.add(m, v, [list(range(12))[::-1], list(range(12, 24))] + [[j, (j + 1) % 12, 12 + (j + 1) % 12, 12 + j] for j in range(12)])
    giro(f)
    for x, y, h in ((-1.08, -0.5, 0.30), (-1.1, 0.3, 0.22), (0.35, -1.09, 0.34), (0.55, -1.1, 0.26), (1.08, -0.3, 0.26), (1.1, 0.5, 0.20), (-0.4, 1.1, 0.28), (-1.12, -0.95, 0.24), (1.1, -0.95, 0.3)):
        ciuffo(x, y, 9.96, h, 8)


def fusto():
    def f(k):
        s = 1 if k < 2 else -1
        lato(CO, F2, rett(-F2, F2, 9.8, RIS), [(rett(-0.775, 0.775, 10.80, 13.97), None)], 0.07)     # lesene d'angolo attorno al riquadro
        fer = []
        for c, quote in ((-0.53, (13.72, 13.19, 12.67)), (0.57, (12.16, 11.64, 11.13))):
            for z in quote:
                fer.append([(c * s - 0.03, z - 0.235), (c * s + 0.03, z - 0.235), (c * s + 0.06, z), (c * s - 0.06, z)])
                kit.box(CR, c * s - 0.09, c * s + 0.09, z - 0.285, z - 0.237, 0.88, 0.968)
        lato(CO, F2 - 0.069, rett(-F2 + 0.069, F2 - 0.069, 9.8, RIS - 0.01), [(q, 0.885) for q in fer], 0.24)
        for q in fer:
            buio(q, 0.885)
    giro(f)


def garitta(x, y, r, testa, z0, z1, z2, z3, zc, seg=14, feritoia=None, pomo=0.03):
    """garitta tonda pensile: punta z0, anello z1, attacco della testa z2, cima della testa z3, punta del cappello zc; r = raggio del fusto, testa = dell'anello."""
    PIANTA()
    g, t = z1 - z0, testa
    giu = [(0.0, 0.10), (0.05, 0.16), (0.21, 0.27), (0.22, 0.38), (0.30, 0.40), (0.31, 0.47), (0.60, 0.56), (0.615, 0.66), (0.72, 0.80), (0.86, 0.93), (0.95, 0.955)]
    kit.lathe(CS, x, y, 0.0, [(z0 + g * a, t * b) for a, b in giu] + [(z1, t * 0.955), (z1 + 0.005, r)], seg=seg)
    kit.lathe(CR, x, y, 0.0, [(z1 - 0.032, t * 0.91), (z1 - 0.028, t * 1.04), (z1 + 0.002, t * 1.04), (z1 + 0.008, t * 1.0), (z1 + 0.012, r * 0.95)], seg=seg)
    kit.lathe(CO, x, y, 0.0, [(z1 - 0.02, r), (z2 + 0.02, r)], seg=seg)
    h = z3 - z2
    if zc is None:                                                  # colonnina dell'ultimo piano: capitello a coppa, vuoto e nero in cima
        t = r * 1.9
        kit.lathe(CS, x, y, 0.0, [(z2, r), (z2 + h * 0.12, r * 1.08), (z2 + h * 0.34, t * 0.80), (z2 + h * 0.56, t * 0.97), (z2 + h * 0.80, t), (z3 - 0.01, t * 0.98)], seg=seg)
        kit.lathe(CR, x, y, 0.0, [(z3 - 0.018, t * 0.99), (z3, t * 0.97)], seg=seg)
        kit.lathe(BU, x, y, 0.0, [(z3 - 0.01, t * 0.84), (z3 + 0.008, t * 0.80)], seg=seg)
        return
    kit.lathe(CS, x, y, 0.0, [(z2, r), (z2 + h * 0.30, r + (t - r) * 0.55), (z2 + h * 0.50, t * 0.93), (z2 + h * 0.52, t), (z3, t), (z3 + 0.004, t * 0.9)], seg=seg)
    n = 10 if r > 0.15 else 8
    for i in range(n):                                              # archetti scuri sotto l'orlo
        a = 2 * math.pi * (i + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        w, zz, d = t * 0.12, z2 + h * 0.62, t * 0.965
        q = [(-w, 0), (w, 0), (w, h * 0.16), (0, h * 0.28), (-w, h * 0.16)]
        kit._extrude(OM, *[[kit.P(x + c * e - s * u, zz + v, y + s * e + c * u) for u, v in q] for e in (d - 0.03, t * 1.006)])
    kit.lathe(CR, x, y, 0.0, [(z3 - 0.012, t * 1.03), (z3 + 0.012, t * 1.03), (z3 + 0.02, t * 0.86), (z3 + (zc - z3) * 0.94, 0.030), (zc, 0.022)], seg=seg)
    kit.ball(FE, x, zc + pomo * 0.7, y, pomo, seg=6)
    if feritoia:
        a = math.atan2(y, x)
        c, s = math.cos(a), math.sin(a)
        w, alto = feritoia
        for m, k, g, zz in ((BU, 1.0, 0.012, 0.0), (CR, 1.35, 0.030, -0.035)):
            q = [(-w * k, 0), (w * k, 0), (w * k, alto * 0.7), (0, alto), (-w * k, alto * 0.7)] if m == BU else [(-w * k, 0), (w * k, 0), (w * k, 0.033), (-w * k, 0.033)]
            kit._extrude(m, *[[kit.P(x + c * e - s * u, z2 - alto * 1.02 + zz + v, y + s * e + c * u) for u, v in q] for e in (r - 0.05, r + g)])


def dentelli(n, u0, u1, z0, z1, d, sporge, largo):
    for i in range(n):
        x = u0 + (u1 - u0) * i / (n - 1)
        kit.box(CV, x - largo / 2, x + largo / 2, z0, z1, d - 0.03, d + sporge)


def piano_monofore():
    mono = acuto(-0.245, 0.245, 15.50, 17.36, 17.73, 5)

    def f(k):
        lato(CO, F3, rett(-F3, F3, RIS - 0.05, 18.62), [(mono, F3 - 0.13)], 0.42)
        buio(mono, F3 - 0.13)
        kit.box(OM, -0.76, 0.76, 18.365, 18.58, F3 - 0.02, F3 + 0.006)
        dentelli(8, -0.625, 0.625, 18.40, 18.58, F3, 0.066, 0.092)
        # bertesca sotto la finestra: davanzale, parapetto, due mensole a quarto di cerchio, buco nero in mezzo
        kit.box(CO, -0.45, 0.45, 14.95, 15.45, F3 - 0.05, 1.28)
        kit.box(CR, -0.50, 0.50, 15.44, 15.50, F3 - 0.05, 1.335)
        kit.box(BU, -0.245, 0.245, 14.935, 14.955, F3, 1.22)
        kit.box(BU, -0.245, 0.245, 14.80, 14.945, F3 - 0.01, F3 + 0.006)
        for c in (-0.36, 0.36):
            kit.wedge(CO, c - 0.115, c + 0.115, [(F3 - 0.05, 14.96), (1.275, 14.96), (1.268, 14.86), (1.235, 14.76), (1.17, 14.68), (1.08, 14.63), (F3 - 0.05, 14.61)])
    giro(f)
    quadro(CS, [(F3 - 0.02, 18.565), (F3 + 0.075, 18.57), (F3 + 0.075, 18.62), (F3 + 0.055, 18.64), (F3 + 0.055, 18.90), (F3 + 0.06, 18.92)], (True, False))
    quadro(CH, [(F3 + 0.055, 18.915), (F3 + 0.085, 18.92), (F3 + 0.085, 18.955), (F3 + 0.06, P2), (0.3, P2 + 0.01)], (False, True))
    for a in (-1, 1):
        for b in (-1, 1):
            garitta(a * 0.98, b * 0.98, 0.19, 0.325, 16.56, 17.46, 19.10, 19.47, 19.87, feritoia=(0.05, 0.25))
    for k, u, z, r in ((0, 0.84, 14.80, 0.10), (1, -0.83, 14.80, 0.11), (2, 0.82, 14.77, 0.09), (3, -0.6, 14.40, 0.05)):     # lichene arancio sulla risega
        faccia(k)
        h = F3 if z > RIS else F2
        kit.prism(LI, [(u + r * (1.0 + 0.35 * math.sin(2.3 * i + u * 9)) * math.cos(i * 0.698), z + r * 0.55 * (1 + 0.35 * math.cos(1.9 * i + u * 5)) * math.sin(i * 0.698)) for i in range(9)], h - 0.02, h + 0.006)


def piano_aperto():
    def f(k):
        lato(CO, F4, rett(-F4, F4, P2 - 0.02, 22.32), [(acuto(-0.34, 0.34, 19.28, 21.13, 21.69, 5), None)], 0.14)       # ghiera di fuori e, piu' in dentro, quella piccola
        lato(CV, F4 - 0.139, rett(-F4 + 0.139, F4 - 0.139, P2 - 0.02, 22.32), [(acuto(-0.325, 0.325, 19.28, 20.95, 21.53, 5), None)], 0.12)
        kit.box(CH, -0.36, 0.36, 19.21, 19.285, 0.45, F4 + 0.035)
        kit.box(OM, -0.60, 0.60, 22.03, 22.27, F4 - 0.02, F4 + 0.005)
        dentelli(8, -0.49, 0.49, 22.06, 22.27, F4, 0.056, 0.072)
    giro(f)
    quadro(CS, [(0.3, 22.20), (F4 - 0.02, 22.25), (F4 + 0.04, 22.26), (F4 + 0.045, 22.32), (F4 + 0.032, 22.34), (F4 + 0.038, 22.62)], (True, False))
    quadro(CH, [(F4 + 0.035, 22.615), (F4 + 0.066, 22.62), (F4 + 0.066, 22.655), (F4 + 0.04, P3), (0.2, P3 + 0.01)], (False, True))
    for a in (-1, 1):
        for b in (-1, 1):
            garitta(a * 0.72, b * 0.72, 0.125, 0.225, 20.50, 21.12, 22.74, 23.05, 23.40, seg=12, pomo=0.022)
    faccia(1)                                                       # ringhiera caduta sul davanzale
    for a, b in (((-0.05, 19.30, 0.76), (0.55, 19.24, 0.98)), ((0.02, 19.42, 0.74), (0.60, 19.36, 0.96)), ((0.05, 19.30, 0.77), (0.10, 19.46, 0.75)), ((0.25, 19.27, 0.84), (0.31, 19.44, 0.82)), ((0.45, 19.24, 0.93), (0.52, 19.42, 0.92))):
        kit.tube(FE, a, b, 0.010, seg=3)


def ultimo_piano():
    fin = acuto(-0.215, 0.215, 23.03, 24.22, 24.81, 6)
    arco = fin[2:]                                                  # dall'imposta destra alla sinistra
    fuori = [(0.405, 24.32), (0.405, 24.74), (0.0, 25.16), (-0.405, 24.74), (-0.405, 24.32)]

    def raggio(p):
        """dal bordo della finestra all'orlo del timpano: in orizzontale sui fianchi, a raggiera sopra l'imposta."""
        x, z = p
        s = 1 if x >= 0 else -1
        if z <= 24.32:
            return (s * 0.405, z)
        c = (0.0, 24.20)
        dx, dz = x - c[0], z - c[1]
        k = min([0.405 / abs(dx)] if abs(dx) > 1e-6 else [9e9])
        q = (0.42 * abs(dx) + 0.405 * dz)
        k = min(k, 0.405 * (25.16 - c[1]) / q if q > 0 else 9e9)
        return (c[0] + dx * k, c[1] + dz * k)

    def f(k):
        kit_cusp = [(-F5, P3 - 0.02), (F5, P3 - 0.02), (F5, 24.10), (0.0, CUSP), (-F5, 24.10)]
        lato(CO, F5, kit_cusp, [(fin, F5 - 0.045)], 0.33)
        buio(fin, F5 - 0.045)
        kit.box(CH, -0.26, 0.26, 22.96, 23.035, 0.42, F5 + 0.05)
        basso = [(0.215, 24.32), (-0.215, 24.32)]                   # timpanetto di maioliche: fondo crema, spicchi azzurri e arancio
        su = [p for p in arco if p[1] > 24.33]
        solido(CR, fuori + [basso[1]] + su[::-1] + [basso[0]], [], F5 - 0.02, F5 + 0.016)
        pt = [(0.215, 24.32 + 0.0)] + su + [(-0.215, 24.32)]
        lung = [0.0]
        for a, b in zip(pt, pt[1:]):
            lung.append(lung[-1] + math.dist(a, b))
        def lungo(s):
            i = max(0, min(len(pt) - 2, next((j for j in range(len(lung) - 1) if lung[j + 1] >= s), len(pt) - 2)))
            t = (s - lung[i]) / (lung[i + 1] - lung[i])
            return tuple(a + (b - a) * t for a, b in zip(pt[i], pt[i + 1]))
        n = 11
        for i in range(n):
            a, b = lungo(lung[-1] * (i + 0.13) / n), lungo(lung[-1] * (i + 0.87) / n)
            p, q = raggio(b), raggio(a)
            m = lambda u, v, t: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
            kit.prism(BL if i % 2 == 0 else AR, [m(a, q, 0.05), m(a, q, min(0.90, 0.24 / math.dist(a, q))), m(b, p, min(0.90, 0.24 / math.dist(b, p))), m(b, p, 0.05)], F5, F5 + 0.028)
        for s in (-1, 1):                                           # orlo viola, a tettuccio
            q = [(0.0, 25.165), (s * 0.438, 24.705), (s * 0.438, 24.775), (0.0, 25.235)]
            kit.prism(VI, q if s < 0 else q[::-1], F5 - 0.02, F5 + 0.075)
            kit.prism(CR, [(x, z - 0.036) for x, z in (q if s < 0 else q[::-1])], F5 - 0.02, F5 + 0.045)
        for z, h in ((23.40, 0.05),):                               # cerchiatura di ferro coi ganci agli spigoli
            for a, b in ((-F5, -0.225), (0.225, F5)):
                kit.box(FE, a, b, z, z + h, F5 - 0.01, F5 + 0.014)
            for s in (-1, 1):
                giro_ = [(s * (F5 - 0.02), 23.42), (s * (F5 + 0.17), 23.42), (s * (F5 + 0.17), 23.52), (s * (F5 + 0.07), 23.52)]
                for a, b in zip(giro_, giro_[1:]):
                    kit.tube(FE, (*a, F5 - 0.05), (*b, F5 - 0.05), 0.013, seg=4)
    giro(f)
    for a in (-1, 1):
        for b in (-1, 1):
            kit.box(CS, *sorted((a * 0.33, a * (F5 - 0.008))), 24.0, 25.42, *sorted((b * 0.33, b * (F5 - 0.008))))
            garitta(a * F5, b * F5, 0.097, 0.14, 23.72, 24.29, 25.66, 25.97, None, seg=10)


def guglietta():
    """tetto a quattro losanghe: i colmi scendono sulle cuspidi di pietra, le losanghe guardano gli spigoli."""
    h, dz = F5 + 0.012, 0.0
    zc = 2 * CUSP - APICE + 0.0
    cima, colmi, angoli = (0, 0, APICE), [(0, -h, CUSP), (h, 0, CUSP), (0, h, CUSP), (-h, 0, CUSP)], [(h, -h, zc), (h, h, zc), (-h, h, zc), (-h, -h, zc)]
    v = [cima] + colmi + angoli
    v += [(x * 0.90, y * 0.90, z - 0.16) for x, y, z in v]
    f = [[0, 1 + i, 5 + i, 1 + (i + 1) % 4] for i in range(4)]
    f += [[9 + j for j in q[::-1]] for q in f]
    for i in range(4):
        a, b, c = 1 + i, 5 + i, 1 + (i + 1) % 4
        f += [[a, a + 9, b + 9, b], [b, b + 9, c + 9, c]]
    kit.add(MA, v, f)
    PIANTA()
    t = lambda p: (p[0], p[2], p[1])                                # kit.tube vuole (x, z, d)
    for i in range(4):
        for a, r, m in ((colmi[i], 0.022, CR), (colmi[(i + 1) % 4], 0.022, CR)):
            kit.tube(m, t(a), t(angoli[i]), r, seg=4)
        kit.tube(CR, t(cima), t(colmi[i]), 0.016, 0.024, seg=4)
    kit.lathe(CR, 0, 0, 0.0, [(APICE - 0.20, 0.050), (APICE + 0.0, 0.030), (APICE + 0.03, 0.022)], seg=6)
    kit.tube(FE, (0, APICE - 0.05, 0), (0.01, APICE + 0.20, 0), 0.016, 0.010, seg=5)                    # puntale e cavo del parafulmine con la palla nera, sullo spigolo sud
    kit.tube(FE, (0.035, APICE + 0.04, -0.035), (0.235, 27.12, -0.235), 0.015, seg=4)
    kit.ball(FE, 0.235, 27.05, -0.235, 0.075, seg=8)
    kit.tube(FE, (0.235, 27.05, -0.235), (0.16, 27.02, -0.16), 0.010, seg=3)


# ---- muro del cortile (stimato: vedi LEGGIMI.md) --------------------------------------------------------------------------------------
def muro():
    d0, d1 = MURO
    faccia(2)                                                       # da nord-est: x cresce verso nord-ovest
    piano = lambda x: x
    cima = 3.12

    def ribassato(x0, x1, zs, zt, n=9):
        c, a, s = (x0 + x1) / 2, (x1 - x0) / 2, zt - zs
        r = (a * a + s * s) / (2 * s)
        k = math.asin(a / r)
        return [(c + r * math.sin(k * (1 - 2 * i / n)), zt - r + r * math.cos(k * (1 - 2 * i / n))) for i in range(n + 1)]

    for s, fine, a0, a1, v0, v1 in ((1, 14.15, 2.75, 6.55, 7.25, 12.85), (-1, 18.25, 2.75, 6.65, 7.35, 14.35)):
        q = lambda l: [(s * x, z) for x, z in (l if s > 0 else l[::-1])]
        arco = ribassato(a0, a1, 1.75, 2.72)
        solido(CO, q([(2.0, -0.9), (a0, -0.9)] + arco[::-1] + [(a1, -0.9), (v0, -0.9), (v0, cima), (2.0, cima)]), [], d0, d1)
        solido(CO, q([(v1, -0.9), (fine, -0.9), (fine, cima), (v1, cima)]), [], d0, d1)
        f = ribassato(a0 - 0.22, a1 + 0.22, 1.75, 2.94)             # ghiera dell'arco, sulle due facce
        for e0, e1 in ((d1 - 0.05, d1 + 0.035), (d0 - 0.035, d0 + 0.05)):
            for i in range(len(arco) - 1):
                kit.prism(CH, q([arco[i + 1], arco[i], f[i], f[i + 1]]), e0, e1 - 0.006 * (i % 2))
        for x in (a0, a1, v0, v1):                                  # imposte
            p = 0.10 if x in (a0, v0) else -0.10
            x0, x1 = sorted((x - p * 0.9, x + p * (0.9 if x in (v0, v1) else 0.9)))
            z = 1.75 if x in (a0, a1) else 2.52
            kit.box(CH, *sorted((s * x0, s * x1)), z - 0.16, z, d0 - 0.05, d1 + 0.05)
        kit.box(CH, *sorted((s * (v0 - 0.12), s * (v1 + 0.12))), 2.52, cima - 0.02, d0 + 0.05, d1 - 0.05)       # architrave piano, chiaro
        xs = sorted((s * 2.0, s * (fine + 0.05)))
        kit.box(CV, *xs, cima - 0.02, cima + 0.13, d0 - 0.06, d1 + 0.06)
        kit.box(CS, *xs, cima - 0.12, cima - 0.02, d0 - 0.025, d1 + 0.025)
        for i in range(7):
            x = s * (2.6 + (fine - 3.0) * (i + 0.5 * CASO.random()) / 7)
            X, Y, _ = kit.P(x, 0, (d0 + d1) / 2)
            ciuffo(X, Y, cima + 0.12, 0.17, 6)
            faccia(2)
    PIANTA()
    for x, fin in ((-14.15, -2.6), (17.68, -2.0)):                  # il muro gira e chiude il cortile: qui solo il primo pezzo, con un pilastro in fondo
        kit.box(CO, x, x + 0.57, -0.9, cima, fin, MURO[0])
        kit.box(CS, x - 0.025, x + 0.595, cima - 0.12, cima - 0.02, fin, MURO[0])
        kit.box(CV, x - 0.06, x + 0.63, cima - 0.02, cima + 0.13, fin, MURO[0])
        kit.box(CO, x - 0.12, x + 0.69, -0.9, cima + 0.18, fin - 0.75, fin + 0.04)
        kit.box(CV, x - 0.19, x + 0.76, cima + 0.16, cima + 0.30, fin - 0.82, fin + 0.11)
        kit.lathe(CV, x + 0.285, fin - 0.355, 0.0, [(cima + 0.29, 0.46), (cima + 0.62, 0.03)], seg=4)


# ---- collisioni: poche scatole --------------------------------------------------------------------------------------------------------
def urti():
    def cassa(x0, x1, y0, y1, z0, z1, k=1.0):
        c = scultura._COLL
        o = len(c["v"])
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        c["v"].extend([(cx + (x - cx) * t, cy + (y - cy) * t, z) for z, t in ((z0, 1.0), (z1, k)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        c["f"].extend([[i + o for i in q] for q in ([3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7])])
    q = lambda h, z0, z1, k=1.0: cassa(-h, h, -h, h, z0, z1, k)
    q(BASE, -0.9, 2.82)
    cassa(-3.75, 3.75, -3.75, MURO[0], -0.9, 0.16)
    q(F1, 2.8, 6.2)
    q(BALC, 6.17, 7.3)
    q(LOG, 7.3, 9.75)
    q(TET, 9.72, 10.25, 0.63)
    q(F2, 10.2, 18.95)
    q(F4, 18.9, 22.7)
    q(F5, 22.6, 26.2)
    q(0.40, 26.2, 28.5, 0.1)
    y0, y1 = MURO
    for s, fine, a0, a1, v0, v1 in ((-1, 14.15, 2.75, 6.55, 7.25, 12.85), (1, 18.25, 2.75, 6.65, 7.35, 14.35)):
        for a, b, z in ((2.0, a0, -0.9), (a1, v0, -0.9), (v1, fine, -0.9), (a0, a0 + 0.55, 2.05), (a1 - 0.55, a1, 2.05), (a0 + 0.55, a1 - 0.55, 2.50), (v0, v1, 2.52)):
            cassa(*sorted((s * a, s * b)), y0, y1, z, 3.25)
    for x, fin in ((-14.15, -2.6), (17.68, -2.0)):
        cassa(x, x + 0.57, fin, y0, -0.9, 3.25)
        cassa(x - 0.12, x + 0.69, fin - 0.75, fin, -0.9, 3.4)


# ---- texture ----------------------------------------------------------------------------------------------------------------------------
def scrosta(img, colore, quanto, semi):
    """maioliche saltate: macchiette irregolari del colore del fondo, soprattutto lungo i giunti."""
    n = img.size[0]
    t = np.array(img.pixels[:], np.float32).reshape(n, n, 4)
    r = np.random.default_rng(semi)
    y, x = np.mgrid[0:n, 0:n]
    for _ in range(quanto):
        cx, cy, w, h = r.uniform(0, n), r.integers(0, 16) * n / 16, r.uniform(2.0, 8.0), r.uniform(1.0, 3.2)
        dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2
        q = r.uniform(-0.6, 0.6)
        dx, dy = dx * math.cos(q) + dy * math.sin(q), dy * math.cos(q) - dx * math.sin(q)
        dentro = np.abs(dx / w) ** 3 + np.abs((dy + 0.8 * np.sin(dx * 0.9 + cx)) / h) ** 2 < 1
        t[dentro, :3] = np.array(colore) * r.uniform(0.8, 1.15)
    img.pixels[:] = np.clip(t, 0, 1).ravel()
    img.save()


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    basamento()
    fusto_basso()
    balcone()
    tettoia()
    fusto()
    piano_monofore()
    piano_aperto()
    ultimo_piano()
    guglietta()
    muro()
    urti()
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"], ob["lod1_sotto"] = 0.12, ",".join((CO, BU, MA, BL, AR, CR)), -0.8
    if not bozza:
        # si guarda anche da qui: dalle fessure fra archi e capitelli si vedono scaglie che i raggi sparsi non trovano
        occhi = [(d * math.cos(a * math.pi / 8), d * math.sin(a * math.pi / 8), h) for a in range(16) for d, h in ((6, 1.7), (9, 6.0), (7, 23.0), (24, 1.7))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.15, raggi=48, suolo=-0.6, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    conci = lambda n, k, v, f, m, l=256: ("conci", l, n, k, v, f, m)
    img = scultura.pietre_texture("taviano_gu_", 1938, {
        CO: conci(16, 8, 0.11, 1.13, 0.10), CV: conci(16, 8, 0.12, 1.10, 0.18), CS: conci(16, 8, 0.12, 1.10, 0.20), OM: rumore(0.12, 0.0), MU: rumore(0.22, 0.04), PV: conci(8, 4, 0.09, 0.80, 0.14), MA: conci(16, 16, 0.045, 0.93, 0.04),
        CH: rumore(0.12, 0.01), BU: rumore(0.10, 0.0), RS: rumore(0.12, 0.01), CE: rumore(0.17, 0.03), FE: rumore(0.25, 0.05), LE: rumore(0.14, 0.004), BL: rumore(0.10, 0.01), AR: rumore(0.10, 0.01),
        VI: rumore(0.10, 0.0), CR: rumore(0.09, 0.015), CP: rumore(0.18, 0.03), VE: rumore(0.18, 0.02), GI: rumore(0.12, 0.02), LI: rumore(0.25, 0.05), IT: rumore(0.12, 0.03), ER: rumore(0.10, 0.0)})
    scrosta(img[MA], (0.63, 0.33, 0.22), 95, 7)
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
