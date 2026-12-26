"""
Castello di Castelforte (taviano_castelforte), sull'orlo della collina fra Taviano e Racale: castello neomedievale del Novecento, abbandonato.
Torre con la stanza ad archi in cima, blocco con la loggia ogivale a picco sulla valle, corpo di mezzo con le nove monofore, ala bassa a terrazza,
scala esterna, muri del cortile e del giardino, padiglioncino, pilastri.

    blender -b Modelli/taviano_castelforte.blend --python Modelli/taviano_castelforte.py [-- bozza]

Le misure sono scritte come sono state lette: s = metri lungo il castello, da sud-est (0) a nord-ovest; t = metri dal giardino (0) verso la valle;
z = quota vera sul mare. Le cornici SO(t), NE(t), NO(s), SE(s), PIANTA() mettono il piano di lavoro su una faccia: x del piano è s o t, d esce dal muro.
Prima di costruire si abbassa tutto di Q0, la quota del terreno del gioco nel punto del luogo. Facciata -Y = lato giardino (sud-ovest).
Fonti, misure e cose stimate: Tools/sorgenti/taviano_castelforte/LEGGIMI.md.
"""
import json
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura
from scultura import anello, solido

ID = "taviano_castelforte"
CO, CV, CS, OM, AL, CH, BU, IN, PV, MU, RO, FE, LE, VP, BP, CE = ("cfo_" + n for n in (
    "conci", "vecchi", "colature", "ombra", "chiari", "cornici", "buio", "interno", "lastre", "muro", "roccia", "ferro", "legno", "verde", "bianco", "cemento"))
kit.COLORS.update({
    CO: (0.72, 0.615, 0.455), CV: (0.60, 0.525, 0.40), CS: (0.575, 0.495, 0.37), OM: (0.50, 0.42, 0.31), AL: (0.80, 0.70, 0.55), CH: (0.71, 0.615, 0.465),
    BU: (0.075, 0.06, 0.05), IN: (0.20, 0.165, 0.125), PV: (0.60, 0.545, 0.45), MU: (0.62, 0.55, 0.42), RO: (0.55, 0.52, 0.45), FE: (0.20, 0.15, 0.12),
    LE: (0.30, 0.22, 0.15), VP: (0.62, 0.65, 0.28), BP: (0.80, 0.84, 0.86), CE: (0.60, 0.58, 0.53)})
kit.TILE.update({CO: 4.0, CV: 4.0, CS: 4.0, OM: 4.0, AL: 4.0, CH: 2.0, BU: 1.0, IN: 4.0, PV: 4.0, MU: 4.0, RO: 3.0, FE: 1.0, LE: 1.3, VP: 1.5, BP: 1.5, CE: 3.0})

Q0 = 84.52                                                          # quota del terreno del gioco nel punto del luogo (rilievo.bytes)
S0, T0 = 16.1, 7.35                                                 # dove sta quel punto nelle misure
CAPOVERSI = random.Random(1936)


# ---- piani di lavoro -------------------------------------------------------------------------------------------------------------
def SO(t):
    kit.frame[:] = [S0, t - T0, -1, 0, 0, -1]


def NE(t):
    kit.frame[:] = [S0, t - T0, -1, 0, 0, 1]


def NO(s):
    kit.frame[:] = [S0 - s, -T0, 0, 1, -1, 0]


def SE(s):
    kit.frame[:] = [S0 - s, -T0, 0, 1, 1, 0]


def PIANTA():
    """x = s, d = t."""
    kit.frame[:] = [S0, -T0, -1, 0, 0, 1]


FACCE = {"SO": SO, "NE": NE, "NO": NO, "SE": SE}

_T = json.load(open(os.path.join(kit.HERE, "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8"))


def suolo(s, t):
    """quota (sul mare) del terreno del gioco in quel punto: stessi triangoli di Rilievo.cs."""
    a, x, y = math.radians(_T["verso"]), S0 - s, t - T0
    e, n = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    q = _T["quote"]
    gx, gz = _T["punto"][0] + e / _T["passo"], _T["punto"][1] + n / _T["passo"]
    i, j = max(0, min(len(q[0]) - 2, int(gx))), max(0, min(len(q) - 2, int(gz)))
    u, v = min(1, max(0, gx - i)), min(1, max(0, gz - j))
    a, b, c, e = q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return Q0 + (a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v)


def st(x, y):
    """est e nord dal punto della Carta Tecnica -> (s, t)."""
    x, y = x - 7.4, y + 16.1
    return -0.7576 * x + 0.6527 * y, 0.6527 * x + 0.7576 * y


# ---- vani -------------------------------------------------------------------------------------------------------------------------
def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def tondo(x0, x1, z0, zt, n=10):
    """vano con l'arco a tutto sesto; zt = chiave."""
    c, r = (x0 + x1) / 2, (x1 - x0) / 2
    return [(x0, z0), (x1, z0)] + [(c + r * math.cos(math.pi * i / n), zt - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def acuto(x0, x1, z0, zs, zt, n=4):
    """vano con l'arco a punta: due archi di cerchio dall'imposta zs alla chiave zt."""
    c, a, h = (x0 + x1) / 2, (x1 - x0) / 2, zt - zs
    r = (a * a + h * h) / (2 * a)                                  # raggio del cerchio che tocca l'imposta in verticale
    k = math.atan2(h, r - a)
    m = [(c + a - r + r * math.cos(k * i / n), zs + r * math.sin(k * i / n)) for i in range(n + 1)]
    m[-1] = (c, zt)
    return [(x0, z0), (x1, z0)] + m + [(2 * c - x, z) for x, z in m[-2::-1]]


def arcone(c, pr, z0):
    """arco grande della loggia, coi punti letti sulle foto: pr = [(quota, mezza larghezza)] dal basso."""
    return [(c - pr[0][1], z0), (c + pr[0][1], z0)] + [(c + a, z) for z, a in pr] + [(c - a, z) for z, a in pr[-2::-1]]


def buio(c, fondo, mat=BU):
    """il nero in fondo a un vano cieco."""
    kit.prism(mat, c, fondo - 0.01, fondo + 0.012)


def ghiera(c, largo, sporge=0.025, mat=CH, dietro=-0.05, salta=2, stacco=0.016):
    """conci dell'arco attorno al vano c (i primi `salta` punti sono la soglia): uno per lato, col giunto aperto."""
    arco = c[salta:]
    fuori = scultura.allarga(c, largo)[salta:]
    for i in range(len(arco) - 1):
        a, b, p, q = arco[i], arco[i + 1], fuori[i], fuori[i + 1]
        k = stacco / 2 / max(0.05, math.dist(p, q))
        v = lambda m, n, w: (m[0] + (n[0] - m[0]) * w, m[1] + (n[1] - m[1]) * w)
        kit.prism(mat, [v(a, b, k), v(b, a, k), v(q, p, k), v(p, q, k)], dietro, sporge + 0.008 * (i % 2))


def muro(mat, bordo, ciechi=(), passanti=(), spesso=0.5, fondo=-0.32, nero=True):
    """lastra col piano davanti in d = 0. ciechi = nicchie col nero in fondo, passanti = vani veri."""
    fori = [(c, fondo) for c in ciechi] + [(c, None) for c in passanti]
    solido(mat, bordo, fori, -spesso, 0.0)
    if nero:
        for c in ciechi:
            buio(c, fondo)


def fodera(bordo, fori, spesso, mat=IN):
    """la faccia di dentro di un muro con le finestre passanti: nelle stanze vuote ci sta il buio."""
    solido(mat, bordo, [(c, None) for c in fori], -spesso - 0.05, -spesso + 0.01)


def macchia(mat, q, d=0.02):
    """colatura nera o conci consumati: una pelle sottile sul muro, coi giunti allo stesso posto."""
    kit.prism(mat, q, d - 0.03, d)


def scatola(mat, s0, s1, t0, t1, z0, z1):
    PIANTA()
    kit.box(mat, s0, s1, z0, z1, t0, t1)


def merli(faccia, piano, u0, u1, z0, z1, largo, passo, spesso=0.36, mat=CV, primo=None, rotti=()):
    """merli lungo una faccia; quello d'angolo tocca u0. rotti = numeri di quelli consumati."""
    FACCE[faccia](piano)
    n = int((u1 - u0 - largo) / passo + 0.35)
    p = (u1 - u0 - largo) / max(1, n)
    for i in range(n + 1):
        a = u0 + i * p
        z = z1 - (0.05 * CAPOVERSI.random() if i not in rotti else 0.28)
        if i in rotti:
            kit.prism(mat, [(a, z0), (a + largo, z0), (a + largo, z), (a + largo * 0.45, z + 0.13), (a, z + 0.05)], -spesso, 0.0)
        else:
            kit.box(mat, a, a + largo, z0, z, -spesso, 0.0)


def mensole(x0, x1, n, z0, z1, sporge, largo=0.15, mat=CH, dietro=-0.1):
    """mensoline a due gradini tondi."""
    h = z1 - z0
    for i in range(n):
        x = x0 + (x1 - x0 - largo) * i / max(1, n - 1)
        kit.wedge(mat, x, x + largo, [(dietro, z0), (sporge * 0.30, z0), (sporge * 0.52, z0 + h * 0.18), (sporge * 0.56, z0 + h * 0.42), (sporge * 0.86, z0 + h * 0.55),
                                     (sporge, z0 + h * 0.75), (sporge, z1), (dietro, z1)])


def cornice(faccia, piano, u0, u1, z, alto=0.14, sporge=0.10, mat=CV):
    FACCE[faccia](piano)
    kit.wedge(mat, u0, u1, [(-0.05, z - alto), (sporge * 0.45, z - alto), (sporge, z - alto * 0.45), (sporge, z), (-0.05, z)])


def ferri(x0, x1, z0, z1, d, passo=0.14, grossi=0.011):
    """ringhiera di ferro in un piano di faccia."""
    for z in (z0 + 0.08, z1):
        kit.box(FE, x0, x1, z - 0.014, z + 0.014, d - 0.014, d + 0.014)
    n = max(1, round((x1 - x0) / passo))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        v = [kit.P(x + a * grossi, z, d + b * grossi) for z in (z0, z1) for a, b in ((-1, -1), (1, -1), (0, 1.2))]
        kit.add(FE, v, [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])


def ferri_pianta(p, q, h, passo=0.15):
    """ringhiera fra due punti (s, t, z), anche in pendenza."""
    PIANTA()
    for k in (0.12, h):
        kit.tube(FE, (p[0], p[2] + k, p[1]), (q[0], q[2] + k, q[1]), 0.02, seg=4)
    n = max(1, round(math.dist(p[:2], q[:2]) / passo))
    for i in range(n + 1):
        s, t, z = (a + (b - a) * i / n for a, b in zip(p, q))
        v = [kit.P(s + a * 0.011, z + k, t + b * 0.011) for k in (0.02, h) for a, b in ((-1, -1), (1, -1), (0, 1.2))]
        kit.add(FE, v, [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])


def garitta(s, t, r, z0, zc, z1, cima=None, mat=CO, finestre=(), seg=12):
    """garitta tonda pensile: punta a cono da z0 a zc, fusto fino a z1; cima = quota della punta del tetto."""
    PIANTA()
    kit.lathe(CH, s, t, 0.0, [(z0, 0.05), (z0 + (zc - z0) * 0.35, r * 0.45), (zc - 0.10, r * 0.92), (zc - 0.10, r + 0.07), (zc, r + 0.07), (zc, r)], seg=seg)
    kit.lathe(mat, s, t, 0.0, [(zc - 0.02, r), (z1 - 0.12, r), (z1 - 0.12, r + 0.06), (z1, r + 0.06)], seg=seg)
    if cima:
        kit.lathe(CV, s, t, 0.0, [(z1 - 0.02, r + 0.14), (z1 + 0.05, r + 0.14), (cima, 0.015)], seg=seg)
    for a, z in finestre:                                          # feritoie: a = gradi in pianta (0 = verso s crescente, 90 = verso la valle)
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        for w, h, m, o in ((0.17, 0.40, CH, 0.0), (0.10, 0.32, BU, 0.012)):
            q = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.7), (0, h), (-w / 2, h * 0.7)]
            d = (r * math.cos(w / 2 / r) - 0.03, r + 0.012 + o)
            kit._extrude(m, *[[kit.P(s + c * k - n * x, z + y, t + n * k + c * x) for x, y in q] for k in d])


def conci_rotti(mat, x0, x1, z0, alzi, d0, d1, dente=0.0):
    """cima spezzata di un muro: un masso per ogni voce di alzi, alto quanto dice."""
    n = len(alzi)
    for i, h in enumerate(alzi):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        if h > 0.01:
            kit.prism(mat, [(a, z0 - 0.02), (b, z0 - 0.02), (b, z0 + h * (0.90 + 0.10 * (i % 2))), (a, z0 + h * (1.0 - 0.12 * (i % 3 == 1)))], d0 + dente * (i % 2), d1)


# ---- torre ------------------------------------------------------------------------------------------------------------------------
TS, TT = (23.10, 30.00), (2.50, 9.55)                             # pianta della torre
Z_CORD = 98.60                                                     # cordolo sotto i merli
Z_STANZA = 94.10


def torre():
    (s0, s1), (t0, t1) = TS, TT
    # nord-ovest: la faccia della torre che si vede arrivando
    piccole = [acuto(5.43, 5.69, 92.45, 92.88, 93.17), acuto(6.47, 6.74, 90.45, 90.90, 91.18), acuto(5.98, 6.22, 89.70, 90.15, 90.42), acuto(5.48, 5.75, 88.92, 89.38, 89.66)]
    archi = [tondo(8.28, 8.82, 90.93, 92.0, 8), tondo(3.41, 3.96, 90.93, 92.0, 8), tondo(8.37, 8.92, 87.15, 88.25, 8), tondo(3.45, 4.0, 87.15, 88.25, 8)]
    quadre = [rett(8.11, 8.59, 84.05, 84.53), rett(7.08, 7.55, 84.05, 84.53), rett(6.38, 6.55, 84.15, 84.50), rett(3.99, 4.49, 84.05, 84.53)]
    buche = [(t, 85.95) for t in (8.98, 8.62, 6.91, 5.57, 4.61, 3.86, 3.17)] + [(9.0, 88.8), (7.04, 88.8), (3.12, 88.8), (7.09, 87.55), (6.55, 85.46), (4.32, 89.9), (3.79, 89.9), (3.11, 89.9),
                                                                               (8.95, 94.2), (3.05, 94.2), (3.06, 93.24), (6.46, 93.24), (6.25, 92.0)]
    fori = [rett(t - 0.06, t + 0.06, z - 0.08, z + 0.08) for t, z in buche]
    grande = tondo(4.55, 7.45, Z_STANZA, 97.35, 18)
    NO(s1)
    solido(CO, rett(t0, t1, 78.5, Z_CORD), [(c, -0.13) for c in piccole] + [(c, -0.20) for c in archi + quadre] + [(c, -0.07) for c in fori] + [(grande, None)], -0.55, 0.0)
    for e, d in ((piccole, -0.13), (archi + quadre, -0.20), (fori, -0.07)):
        for c in e:
            buio(c, d)
    fodera(rett(t0 + 0.5, t1 - 0.5, Z_STANZA, 97.8), [grande], 0.55)
    ghiera(grande, 0.26)
    for c in archi:
        ghiera(c, 0.13, 0.012)
    # sud-ovest: porta in cima alla scala, monofora alta col balconcino, arcone
    porta, alta, arco = tondo(23.90, 26.18, 86.80, 89.20, 12), acuto(24.65, 25.55, 90.80, 91.75, 92.70, 5), tondo(25.35, 27.55, Z_STANZA, 97.20, 16)
    SO(t0)
    solido(CO, rett(s0, s1 - 0.55, 82.0, Z_CORD), [(porta, -0.30), (alta, -0.18), (arco, None)], -0.55, 0.0)
    fodera(rett(s0 + 0.5, s1 - 0.5, Z_STANZA, 97.8), [arco], 0.55)
    ghiera(porta, 0.24)
    ghiera(alta, 0.13, 0.015)
    ghiera(arco, 0.26)
    buio(alta, -0.18)
    portone(porta, -0.30)
    # nord-est, sopra il blocco della loggia
    valle = tondo(25.27, 28.16, 94.80, 97.02, 18)
    NE(t1)
    solido(CO, rett(s0 + 0.55, s1 - 0.55, 82.0, Z_CORD), [(valle, None), (rett(23.76, 23.94, 98.32, 98.50), None)], -0.55, 0.0)
    fodera(rett(s0 + 0.5, s1 - 0.5, Z_STANZA, 97.8), [valle], 0.55)
    ghiera(valle, 0.26)
    # sud-est: arco cieco con la lunetta
    cieco, lunetta, finestrella = tondo(4.50, 7.20, 94.4, 97.47, 16), tondo(5.45, 5.95, 96.62, 97.12, 6), tondo(4.59, 4.97, 95.09, 95.70, 6)
    SE(s0)
    solido(CO, rett(t0, t1, 82.0, Z_CORD), [(cieco, -0.18)], -0.55, 0.0)
    ghiera(cieco, 0.24)
    kit.prism(BU, lunetta, -0.19, -0.16)
    kit.prism(BU, finestrella, -0.19, -0.16)
    solido(IN, rett(t0 + 0.5, t1 - 0.5, Z_STANZA, 97.8), [], -0.58, -0.54)
    # la stanza in cima: pavimento, soffitto, terrazza; sotto, la torre è piena
    scatola(IN, s0 + 0.5, s1 - 0.5, t0 + 0.5, t1 - 0.5, Z_STANZA - 0.4, Z_STANZA)
    scatola(IN, s0 + 0.5, s1 - 0.5, t0 + 0.5, t1 - 0.5, 97.75, 98.0)
    scatola(PV, s0 + 0.3, s1 - 0.3, t0 + 0.3, t1 - 0.3, 98.0, 98.30)
    # coronamento
    p = 0.36
    for f, piano, a, b in (("NO", s1, t0, t1), ("SE", s0, t0, t1), ("SO", t0, s0 + p, s1 - p), ("NE", t1, s0 + p, s1 - p)):
        cornice(f, piano, a - (0.06 if f in ("NO", "SE") else p), b + (0.06 if f in ("NO", "SE") else p), Z_CORD + 0.05, 0.13, 0.06)
        FACCE[f](piano)
        kit.box(CV, a, b, Z_CORD, 98.98, -p, 0.0)
    merli("NO", s1, t0, 7.95, 98.96, 99.50, 0.46, 1.0, rotti=(3,))
    merli("SE", s0, t0, 4.95, 98.96, 99.45, 0.46, 1.0)
    merli("SE", s0, 6.95, t1, 98.96, 99.45, 0.46, 1.0, rotti=(1,))
    merli("NE", t1, 24.05, 28.66, 98.96, 99.42, 0.46, 0.99, rotti=(0,))
    merli("SO", t0, 23.95, 25.75, 98.96, 99.45, 0.46, 1.0)
    merli("SO", t0, 27.45, 29.55, 98.96, 99.45, 0.46, 1.0)
    bertesca("SO", t0, 25.92, 26.96, 97.38, 98.05, 99.10, 0.42, 99.60)
    bertesca("SE", s0, 5.33, 6.37, 97.55, 98.15, 99.12, 0.42, 99.62)
    # colature nere sotto il cordolo e le cime annerite
    NO(s1)
    macchia(CS, [(t0 + 0.05, 98.5), (t0 + 0.05, 97.9), (3.4, 98.15), (4.3, 97.95), (5.6, 98.2), (7.2, 97.8), (8.2, 98.1), (t1 - 0.1, 97.2), (t1 - 0.1, 98.5)])
    NE(t1)
    macchia(CS, [(23.3, 98.5), (23.35, 94.0), (24.0, 93.3), (24.4, 94.6), (24.25, 96.4), (24.9, 97.2), (26.4, 97.75), (28.3, 97.55), (29.2, 98.0), (29.8, 98.5)])
    macchia(CS, [(24.2, 93.1), (24.0, 92.2), (26.2, 92.35), (28.7, 92.1), (29.3, 93.2)])
    campaniletto()
    balconi()


def portone(c, fondo):
    """porta murata a metà: tavole dietro l'arco."""
    kit.prism(LE, c, fondo - 0.01, fondo + 0.03)
    x0, x1, z0, z1 = c[0][0], c[1][0], c[0][1], max(p[1] for p in c)
    for x in (x0 + (x1 - x0) * k / 6 for k in range(1, 6)):
        kit.box(BU, x - 0.012, x + 0.012, z0, z1 - 0.5, fondo + 0.02, fondo + 0.036)


def bertesca(f, piano, u0, u1, zp, z0, z1, sporge, zm):
    """torretta pensile fra i merli, su due mensole a gradini: in mezzo il buco da cui si guardava giu'."""
    FACCE[f](piano)
    w = 0.30
    for a in (u0, u1 - w):
        for k, b in enumerate((0.34, 0.68, 1.0)):
            kit.box(CH, a, a + w, zp + (z0 - zp) * k / 3, zp + (z0 - zp) * (k + 1) / 3 + 0.01, -0.1, sporge * b)
    for a, b, d0, d1 in ((u0, u1, sporge - 0.18, sporge), (u0, u0 + 0.18, -0.36, sporge - 0.18), (u1 - 0.18, u1, -0.36, sporge - 0.18)):
        kit.box(CO, a, b, z0, z1, d0, d1)
    kit.box(BU, u0 + 0.18, u1 - 0.18, z0 + 0.25, z0 + 0.28, 0.0, sporge - 0.18)
    m = 0.34
    for a in (u0 - 0.02, u1 - m + 0.02):
        kit.box(CV, a, a + m, z1 - 0.01, zm - 0.05 * (a > u0), sporge - 0.32, sporge + 0.02)
    kit.box(CV, u0 - 0.02, u1 + 0.02, z1 - 0.12, z1, -0.36, sporge + 0.02)


def campaniletto():
    """la torretta campanaria rotta, sull'angolo nord: quattro pilastri e quattro finestre a punta."""
    (s0, s1), (t0, t1) = (28.72, TS[1]), (8.02, TT[1])
    g = 0.27
    zb, zi, zt = 98.70, 99.0, 100.95
    for f, piano, a, b in (("NO", s1, t0, t1), ("SE", s0, t0, t1), ("SO", t0, s0, s1), ("NE", t1, s0, s1)):
        FACCE[f](piano)
        i = 0.0 if f in ("NO", "SE") else g
        c = (a + b) / 2
        cima = {"NO": 101.35, "NE": 101.30, "SO": 101.62, "SE": 101.75}[f]
        solido(CO if f in ("NO", "NE") else CV, rett(a + i, b - i, zb, cima), [(acuto(c - 0.26, c + 0.26, zi, 100.30, zt, 5), None)], -g, 0.0)
    PIANTA()
    for s, t, w, h, z in ((s0, t0, 0.42, 0.50, 102.02), (s0 + 0.42, t0, 0.36, 0.30, 101.85), (s0, t0 + 0.50, 0.28, 0.40, 101.92), (s1 - 0.34, t1 - 0.30, 0.34, 0.30, 101.45), (s1 - 0.27, t0, 0.27, 0.34, 101.72)):
        kit.box(CV, s, s + w, 101.2, z, t, t + h * 0.8)
    scatola(PV, s0 + 0.1, s1 - 0.1, t0 + 0.1, t1 - 0.1, zb - 0.1, zi - 0.02)


def balconi():
    # nord-ovest: balcone pieno, col bordo rotto
    NO(TS[1])
    mensole(3.52, 8.15, 10, 93.52, 93.92, 0.45, 0.16)
    kit.box(CH, 3.47, 8.20, 93.90, 94.10, -0.05, 0.47)
    kit.prism(CO, [(3.47, 94.08), (8.20, 94.08), (8.20, 94.88), (7.62, 94.90), (7.60, 94.99), (7.12, 94.97), (7.08, 94.72), (6.62, 94.78), (6.60, 94.60), (6.12, 94.62), (6.08, 94.84),
                   (5.76, 94.86), (5.74, 95.06), (3.47, 95.06)], 0.25, 0.45)
    for a, b, z in ((3.47, 3.67, 95.06), (8.0, 8.20, 94.88)):
        kit.box(CO, a, b, 94.08, z, -0.05, 0.25)
    kit.box(CV, 3.42, 5.72, 95.04, 95.12, 0.22, 0.49)
    # sud-ovest: uguale, intero
    SO(TT[0])
    mensole(24.45, 28.35, 9, 93.42, 93.80, 0.45, 0.16)
    kit.box(CH, 24.40, 28.40, 93.78, 93.98, -0.05, 0.47)
    kit.box(CO, 24.40, 28.40, 93.96, 94.80, 0.25, 0.45)
    for a in (24.40, 28.20):
        kit.box(CO, a, a + 0.20, 93.96, 94.80, -0.05, 0.25)
    kit.box(CV, 24.35, 28.45, 94.78, 94.86, 0.22, 0.49)
    # balconcino della monofora alta
    mensole(23.90, 25.62, 3, 89.62, 89.92, 0.42, 0.14)
    kit.box(CH, 23.75, 25.75, 89.90, 90.04, -0.05, 0.45)
    kit.box(CO, 23.75, 25.75, 90.02, 90.62, 0.28, 0.43)
    for a in (23.75, 25.60):
        kit.box(CO, a, a + 0.15, 90.02, 90.62, -0.05, 0.28)
    # nord-est: del balcone sono rimaste le mensole e qualche moncone di lastra
    NE(TT[1])
    mensole(24.70, 29.05, 9, 93.05, 93.42, 0.45, 0.17)
    for a, b, d in ((24.62, 25.55, 0.30), (25.55, 26.10, 0.16), (27.4, 28.2, 0.22), (28.2, 29.12, 0.40)):
        kit.box(CV, a, b, 93.40, 93.56, -0.05, d)


# ---- blocco della loggia -----------------------------------------------------------------------------------------------------------
BS, BT = (17.50, 27.20), (9.20, 19.20)
KS, KT = (18.90, 25.80), 17.80                                    # nucleo dietro la loggia
Z_LOG, Z_COR, Z_PAR = 84.65, 90.60, 91.85                          # pavimento della loggia, cornice, parapetto
ARCO = [(87.10, 1.0), (87.75, 0.955), (88.30, 0.81), (88.75, 0.635), (89.05, 0.475), (89.30, 0.30), (89.50, 0.0)]


def blocco():
    (s0, s1), (t0, t1) = BS, BT
    g = 0.30
    arco = lambda c, w, z0=Z_LOG: arcone(c, [(z, a * w / 2) for z, a in ARCO], z0)
    coppia = lambda *q: [tondo(a, b, 88.55, 89.27, 6) for a, b in q]
    # base piena
    quadre = [rett(a, a + 0.50, 82.83, 83.18) for a in (16.09, 15.10, 14.11, 13.10)]
    NO(s1)
    muro(CO, rett(t0, t1, 77.5, 84.34), quadre, spesso=0.6, fondo=-0.2)
    a1 = arco(14.40, 5.30)
    solido(CO, rett(t0, t1, 84.34, Z_COR), [(a1, None)] + [(c, None) for c in coppia((18.06, 18.55), (17.34, 17.77))], -g, 0.0)
    ghiera(a1, 0.22)
    ghiera(coppia((18.06, 18.55))[0], 0.10, 0.012)
    ghiera(coppia((17.34, 17.77))[0], 0.10, 0.012)
    ferri(11.75, 17.05, Z_LOG, 85.32, -0.06)
    kit.box(CV, 11.6, 17.2, Z_LOG - 0.12, Z_LOG + 0.012, -0.6, 0.05)
    # verso la valle
    bifora = [tondo(21.23, 22.06, 82.15, 83.48, 10), tondo(22.56, 23.39, 82.15, 83.48, 10)]
    rotta = [(21.15, 79.6), (22.12, 79.6), (22.10, 81.55), (21.85, 81.72), (21.45, 81.66), (21.2, 81.5)]
    NE(t1)
    solido(CO, rett(s0, s1 - 0.6, 77.5, 84.34), [(c, -0.30) for c in bifora] + [(rotta, -0.25)], -0.6, 0.0)
    for c in bifora + [rotta]:
        buio(c, -0.30 if c is not rotta else -0.25)
    for c in bifora:
        ghiera(c, 0.16, 0.02)
    kit.lathe(CH, 22.31, -0.12, 0.0, [(82.15, 0.15), (82.25, 0.15), (82.28, 0.10), (82.84, 0.095), (82.88, 0.13), (83.0, 0.19), (83.08, 0.19)], seg=10)
    kit.prism(LE, [(21.1, 79.8), (21.7, 79.8), (22.05, 81.2), (21.95, 81.25), (21.2, 81.0)], -0.10, -0.05)       # tavola di sbieco sulla porta rotta
    a2 = arco(22.305, 5.05)
    c2 = coppia((17.95, 18.34), (18.66, 19.06), (25.51, 25.89), (26.24, 26.62))
    solido(CO, rett(s0, s1 - g, 84.34, Z_COR), [(c, None) for c in [a2] + c2[2:]] + [(c, -0.16) for c in c2[:2]], -g, 0.0)
    for c in c2[:2]:
        buio(c, -0.16)
    ghiera(a2, 0.22)
    for c in c2:
        ghiera(c, 0.10, 0.012)
    ferri(19.78, 24.83, Z_LOG, 85.32, -0.06)
    kit.box(CV, 19.6, 25.0, Z_LOG - 0.12, Z_LOG + 0.012, -0.6, 0.05)
    # contrafforte rotto
    kit.wedge(CV, 18.46, 19.45, [(-0.1, 78.0), (0.75, 78.0), (0.72, 80.9), (0.55, 81.4), (0.60, 82.3), (0.34, 82.7), (0.30, 83.3), (-0.1, 83.55)])
    # sud-est, sopra il cortile basso
    SE(s0)
    muro(CO, rett(9.10, t1 - 0.6, 78.5, 84.34), spesso=0.6)
    a3 = arco(14.33, 5.30)
    solido(CO, rett(9.10, t1 - g, 84.34, Z_COR), [(a3, None)] + [(c, -0.16) for c in coppia((17.32, 17.70), (18.15, 18.53))], -g, 0.0)
    for c in coppia((17.32, 17.70), (18.15, 18.53)):
        buio(c, -0.16)
    ghiera(a3, 0.22)
    ferri(11.68, 16.99, Z_LOG, 85.32, -0.06)
    kit.box(CV, 11.5, 17.1, Z_LOG - 0.12, Z_LOG + 0.012, -0.6, 0.05)
    NE(t1)                                                                                               # colature nere ai lati dell'arcone
    macchia(CS, [(24.75, 90.4), (24.85, 88.9), (25.02, 87.2), (24.98, 84.6), (25.35, 84.5), (25.45, 86.6), (25.32, 88.2), (25.75, 89.6), (25.7, 90.4)])
    macchia(CS, [(19.35, 90.4), (19.2, 88.4), (19.35, 86.0), (19.15, 84.5), (19.62, 84.6), (19.62, 87.2), (19.86, 88.3), (20.1, 90.4)])
    macchia(CS, [(20.4, 90.4), (20.7, 90.0), (22.3, 90.15), (23.9, 89.95), (24.3, 90.4)])
    # risega fra base e loggia
    for f, piano, a, b in (("NO", s1, t0, t1 + 0.05), ("NE", t1, s0 - 0.05, s1 + 0.05), ("SE", s0, 9.1, t1 + 0.05)):
        cornice(f, piano, a, b, 84.36, 0.10, 0.05, CH)
        cornice(f, piano, a, b + 0.06, Z_COR + 0.02, 0.16, 0.10)
    # loggia: pavimento, soffitto e nucleo
    scatola(PV, s0 + 0.3, s1 - 0.3, t0 + 0.02, t1 - 0.3, 84.2, Z_LOG)
    scatola(OM, s0 + 0.3, s1 - 0.3, t0 + 0.02, t1 - 0.3, 89.98, 90.55)
    scatola(PV, s0 + 0.3, s1 - 0.3, t0 + 0.02, t1 - 0.3, 90.5, 90.72)
    scatola(IN, s0 + 0.32, KS[0] + 0.02, t0 + 0.02, t0 + 0.06, Z_LOG, 89.98)                             # il fondo dei due corridoi, sempre in ombra
    scatola(IN, KS[1] - 0.02, s1 - 0.32, TT[1] + 0.01, TT[1] + 0.05, Z_LOG, 89.98)
    nucleo()
    parapetti()


def nucleo():
    (a, b), t1 = KS, KT
    # faccia verso la valle: tre monofore (la terza chiusa), balconcino e la sua apertura
    tre = [acuto(20.95, 21.56, 85.23, 86.05, 86.53), acuto(21.87, 22.50, 85.23, 86.05, 86.53)]
    chiusa, su = acuto(22.79, 23.40, 85.23, 86.05, 86.53), acuto(21.80, 22.53, 88.27, 88.80, 89.20)
    NE(t1)
    solido(OM, rett(a, b, Z_LOG - 0.1, 90.0), [(c, -0.18) for c in tre + [su]] + [(chiusa, -0.05)], -0.4, 0.0)
    for c in tre + [su]:
        buio(c, -0.18)
    buio(chiusa, -0.05, CO)
    balconcino(21.70, 22.77, 87.0, 88.22)
    # faccia nord-ovest: tre monofore chiuse coi pannelli
    pan = [acuto(14.81, 15.60, 84.66, 86.10, 86.62), acuto(13.95, 14.74, 84.66, 86.10, 86.62), acuto(13.02, 13.80, 84.66, 86.10, 86.62)]
    su = acuto(13.85, 14.60, 88.30, 88.82, 89.18)
    NO(b)
    solido(OM, rett(9.22, t1 - 0.4, Z_LOG - 0.1, 90.0), [(c, -0.18) for c in pan + [su]], -0.4, 0.0)
    for c in pan + [su]:
        buio(c, -0.18)
    for c, m in zip(pan, (VP, BP, BP)):
        kit.box(m, c[0][0] + 0.01, c[1][0] - 0.01, 84.68, 86.42, -0.06, -0.02)
    balconcino(13.75, 14.95, 87.10, 88.27)
    # sud-est: tutto muro (di qui non ci sono foto da vicino)
    SE(a)
    muro(IN, rett(9.22, t1 - 0.4, Z_LOG - 0.1, 90.0), [acuto(13.7, 14.5, 85.2, 86.05, 86.55)], spesso=0.4, fondo=-0.18)
    # setti sopra gli spigoli del nucleo, su mensola
    for s0, s1 in ((b - 0.02, BS[1] - 0.45), (BS[0] + 0.45, a + 0.02)):
        scatola(OM, s0, s1, t1 - 0.35, t1 - 0.02, 87.45, 90.0)
        scatola(CV, s0, s1, t1 - 0.40, t1 + 0.02, 87.28, 87.46)
    NO(b)
    mensole(t1 - 0.36, t1 - 0.05, 1, 86.95, 87.30, 0.32, 0.3)
    SE(a)
    mensole(t1 - 0.36, t1 - 0.05, 1, 86.95, 87.30, 0.32, 0.3)


def balconcino(x0, x1, z0, z1):
    """balcone chiuso di pietra su due mensole, sotto un'apertura."""
    mensole(x0 + 0.04, x1 - 0.04, 2, z0 - 0.02, z0 + 0.22, 0.30, 0.17)
    kit.box(CH, x0, x1, z0 + 0.20, z0 + 0.30, -0.05, 0.36)
    kit.box(CO, x0 + 0.04, x1 - 0.04, z0 + 0.28, z1, -0.05, 0.32)


def parapetti():
    (s0, s1), (t0, t1) = BS, BT
    g, zb = 0.32, Z_COR + 0.02
    # nord-ovest: merletto di finestrelle quadre fra due pilastrini
    fori = [rett(12.10 + 0.517 * i - 0.09, 12.10 + 0.517 * i + 0.09, 91.07, 91.37) for i in range(11)]
    NO(s1)
    solido(CV, rett(t0, 17.5, zb, 91.74), [(c, None) for c in fori + [rett(a - 0.09, a + 0.09, 91.07, 91.37) for a in (9.66, 10.18, 10.70, 11.22, 11.62)]], -g, 0.0)
    kit.box(CV, 17.48, t1, zb, Z_PAR + 0.03, -g - 0.05, 0.03)
    # verso la valle: parapetto basso, e in mezzo la fila dei cinque archetti con la sua cornice
    NE(t1)
    archetti = [acuto(c - 0.24, c + 0.24, 91.12, 91.42, 91.70, 3) for c in (21.10, 21.87, 22.63, 23.37, 24.13)]
    solido(CV, rett(20.45, 24.95, zb, 91.86), [(c, -0.22) for c in archetti], -g, 0.03)
    for c in archetti:
        buio(c, -0.22)
    cornice("NE", t1 + 0.03, 20.35, 25.10, 92.0, 0.16, 0.16)
    conci_rotti(CV, s0 + 0.32, 20.45, zb, [0.82, 0.80, 0.98, 1.12, 0.90, 0.62, 0.86], -g, 0.0)
    conci_rotti(CV, 24.95, s1 - 0.3, zb, [1.05, 0.70, 0.74, 0.96, 1.02], -g, 0.0)
    # sud-est: parapetto basso sotto la torretta
    SE(s0)
    conci_rotti(CV, 11.4, t1, zb, [0.36, 0.34, 0.40, 0.30, 0.38, 0.62, 0.40, 0.44, 0.70, 0.74], -g, 0.0)


# ---- torretta minore ----------------------------------------------------------------------------------------------------------------
def torretta():
    s0, s1, t0, t1 = 17.50, 19.70, 9.10, 11.40
    g, zc = 0.32, 95.07
    NE(t1)
    solido(CO, rett(s0, s1, 90.5, zc), [(tondo(17.86, 19.06, 90.72, 92.58, 10), None), (rett(18.03, 18.27, 93.66, 94.30), None), (rett(18.58, 18.83, 93.66, 94.30), None)], -g, 0.0)
    ghiera(tondo(17.86, 19.06, 90.72, 92.58, 10), 0.18)
    SE(s0)
    solido(CO, rett(t0, t1 - g, 90.0, zc), [(acuto(9.40, 10.02, 91.55, 92.18, 92.62), None), (rett(9.93, 10.17, 93.66, 94.30), None), (rett(10.44, 10.68, 93.66, 94.30), None)], -g, 0.0)
    ghiera(acuto(9.40, 10.02, 91.55, 92.18, 92.62), 0.12, 0.012)
    SO(t0)
    solido(CO, rett(s0 + g, s1 - g, 90.0, zc), [(rett(18.08, 18.32, 93.66, 94.30), None), (rett(18.72, 18.96, 93.66, 94.30), None), (tondo(18.1, 19.1, 90.72, 92.5, 8), None)], -g, 0.0)
    NO(s1)
    solido(CO, rett(t0, t1 - g, 90.5, zc), [(tondo(9.75, 10.75, 90.72, 92.5, 8), None)], -g, 0.0)
    scatola(IN, s0 + 0.2, s1 - 0.2, t0 + 0.2, t1 - 0.2, 92.95, 93.2)
    scatola(PV, s0 + 0.2, s1 - 0.2, t0 + 0.2, t1 - 0.2, 94.75, 95.0)
    for f, piano, a, b in (("NO", s1, t0, t1), ("SE", s0, t0, t1), ("SO", t0, s0, s1), ("NE", t1, s0, s1)):
        i = 0.0 if f in ("NO", "SE") else 0.24
        cornice(f, piano, a - 0.07, b + 0.07, zc + 0.02, 0.13, 0.08)
        FACCE[f](piano)
        kit.box(CO, a + i, b - i, zc, 95.42, -0.24, 0.0)
        merli(f, piano, a + (0.0 if i == 0 else 0.62), b - (0.0 if i == 0 else 0.62), 95.40, 95.86, 0.26, 0.66 if i == 0 else 0.70, 0.24)


# ---- corpo di mezzo -----------------------------------------------------------------------------------------------------------------
MS, MT = (19.50, 23.10), (0.38, 9.20)
Z_SALA, Z_TER = 90.20, 93.30


def mezzo():
    (s0, s1), (t0, t1) = MS, MT
    g = 0.42
    # verso il giardino
    sopra = [acuto(a - 0.11, a + 0.11, 92.24, 92.62, 92.90, 3) for a in (21.75, 21.25, 20.80)]
    fin = tondo(20.42, 21.74, 90.72, 91.93, 12)
    bassa = tondo(21.55, 22.20, 86.95, 87.95, 8)
    SO(t0)
    solido(CO, rett(s0, s1, 83.5, Z_TER), [(c, None) for c in sopra + [fin]] + [(bassa, -0.18)], -g, 0.0)
    fodera(rett(s0 + 0.35, s1 - 0.35, Z_SALA - 0.05, 93.05), sopra + [fin], g)
    buio(bassa, -0.18)
    ghiera(fin, 0.20)
    ghiera(bassa, 0.12, 0.012)
    kit.box(CH, 20.25, 21.9, 90.58, 90.74, -0.05, 0.10)
    # verso la torre: due archetti da cui si vede il cielo
    due, sotto = [tondo(1.58, 2.11, 90.74, 91.50, 8), tondo(0.85, 1.36, 90.74, 91.50, 8)], tondo(0.55, 1.15, 86.90, 87.94, 8)
    NO(s1)
    solido(CO, rett(t0 + g, TT[0], 83.5, Z_TER), [(c, None) for c in due] + [(sotto, -0.18)], -g, 0.0)
    fodera(rett(t0 + g, TT[0] + 0.02, Z_SALA - 0.05, 93.05), due, g)
    buio(sotto, -0.18)
    for c in due + [sotto]:
        ghiera(c, 0.12, 0.012)
    cornice("NO", s1, t0, TT[0], 90.0, 0.12, 0.06, CH)
    cornice("SO", t0, s0, s1 + 0.06, 90.0, 0.12, 0.06, CH)
    # nove monofore sulla terrazza dell'ala
    nove = [acuto(c - 0.215, c + 0.215, 90.62, 91.62, 92.15, 4) for c in (1.24, 2.02, 2.79, 3.95, 4.74, 5.54, 6.68, 7.46, 8.25)]
    gn = 0.26
    SE(s0)
    solido(CO, rett(t0 + g, 3.36, 89.4, Z_TER), [(c, None) for c in nove[:3]], -gn, 0.0)
    solido(AL, rett(3.36, t1, 89.4, 92.80), [(c, None) for c in nove[3:]], -gn, 0.0)                     # intonaco chiaro, sotto la tettoia
    solido(CO, rett(3.36, t1, 92.80, Z_TER), [], -gn, 0.0)
    for c in nove:
        ghiera(c, 0.09, 0.010)
    fodera(rett(t0 + g, t1 - 0.4, Z_SALA - 0.05, 93.05), nove, gn)
    kit.box(CV, 3.21, 9.0, 92.74, 92.84, -0.05, 0.50)
    mensole(3.28, 8.95, 7, 92.52, 92.75, 0.34, 0.12)
    # sala alta: pavimento, muro cieco verso la torre, soffitto
    scatola(IN, s0 + 0.2, s1 - 0.2, t0 + 0.3, t1 - 0.1, Z_SALA - 0.3, Z_SALA)
    scatola(IN, s0 + 0.2, s1 - 0.2, t0 + 0.3, t1 - 0.1, 93.0, 93.2)
    scatola(PV, s0 + 0.2, s1 - 0.02, t0 + 0.3, t1 - 0.1, 93.15, Z_TER + 0.02)
    NE(t1)
    porta = tondo(20.35, 22.75, Z_SALA + 0.02, 92.45, 12)                                                 # di qui si esce sopra la loggia
    solido(CO, rett(s0, s1, 90.0, Z_TER), [(porta, None)], -gn, -0.01)
    fodera(rett(s0 + 0.35, s1, Z_SALA - 0.05, 93.05), [porta], gn)
    ghiera(porta, 0.18, 0.02)
    NO(s1)
    kit.box(IN, TT[0] + 0.02, t1 - 0.3, Z_SALA - 0.05, 93.05, -0.04, 0.0)
    # parapetto con le finestrelle quadre
    p = 0.28
    q = lambda c: rett(c - 0.1, c + 0.1, 93.70, 93.98)
    NO(s1)
    solido(CO, rett(t0, TT[0], Z_TER - 0.02, 94.27), [(q(c), None) for c in (0.90, 1.40, 1.90)], -p, 0.0)
    SO(t0)
    solido(CO, rett(s0, s1 - p, Z_TER - 0.02, 94.27), [(q(c), None) for c in (20.02, 20.45, 21.98, 22.45)], -p, 0.0)
    kit.prism(CO, [(20.72, 94.2), (21.68, 94.2), (21.68, 94.45), (21.2, 95.2), (20.72, 94.45)], -p, 0.04)
    SE(s0)
    solido(CO, rett(t0 + p, 3.75, Z_TER - 0.02, 94.27), [(q(c), None) for c in (0.98, 1.46, 1.94, 2.42, 2.90, 3.38)], -p, 0.0)
    for f, piano, a, b in (("NO", s1, t0 - 0.05, TT[0]), ("SO", t0, s0 - 0.05, s1 + 0.05), ("SE", s0, t0 - 0.05, 3.8)):
        cornice(f, piano, a, b, 94.33, 0.10, 0.06)
    SE(s0)
    ferri(3.85, 9.0, Z_TER, 94.15, -0.12)
    NE(t1)
    ferri(19.75, 21.6, Z_TER, 94.15, -0.12)
    garitta(s1, t0, 0.32, 92.10, 92.72, 94.62, finestre=((0, 93.4), (-90, 93.4)))
    garitta(s0, t0, 0.32, 92.10, 92.72, 94.62, finestre=((180, 93.4), (-90, 93.4)))
    corpo_scala()


def corpo_scala():
    """la cabina della scala che esce sulla terrazza, contro la torre."""
    s0, s1, t0, t1, z1 = 21.60, 23.12, 5.10, 6.62, 96.0
    g = 0.30
    v = acuto(5.61, 5.98, 93.60, 95.20, 95.72, 5)
    SE(s0)
    solido(CO, rett(t0, t1, Z_TER, z1), [(v, -0.16)], -g, 0.0)
    buio(v, -0.16)
    ghiera(v, 0.11, 0.012)
    for f, piano in (("NE", t1), ("SO", t0)):                       # tre finestrelle una sull'altra, sui due fianchi
        FACCE[f](piano)
        q = [rett(22.10, 22.32, z, z + 0.26) for z in (94.10, 94.60, 95.10)]
        solido(CO, rett(s0 + g, s1, Z_TER, z1), [(c, -0.12) for c in q], -g, 0.0)
        for c in q:
            buio(c, -0.12)
    scatola(CV, s0 + 0.02, s1, t0 + 0.02, t1 - 0.02, z1 - 0.02, z1 + 0.05)
    PIANTA()
    for s, t, h in ((21.60, 5.10, 0.24), (22.65, 5.10, 0.42), (22.70, 6.22, 0.30)):
        kit.box(CV, s, s + 0.42, z1, z1 + h, t + 0.01, t + 0.38)
    # balaustra di pietra verso la valle
    NE(TT[1])
    kit.box(CH, 21.6, 23.7, 93.28, 93.42, -0.22, 0.05)
    kit.box(CH, 21.6, 23.7, 93.86, 93.98, -0.22, 0.05)
    for i in range(8):
        kit.lathe(CH, 21.75 + 0.257 * i, -0.09, 0.0, [(93.42, 0.075), (93.50, 0.05), (93.60, 0.08), (93.74, 0.045), (93.86, 0.075)], seg=6)


# ---- ala ----------------------------------------------------------------------------------------------------------------------------
AS, AT = (0.40, 19.50), (0.55, 9.10)
Z_A, Z_TA = 86.55, 90.15                                           # pavimento del primo piano e terrazza


def ala():
    (s0, s1), (t0, t1) = AS, AT
    g = 0.45
    # verso il giardino: muro chiaro in dentro, sotto la soletta, con la fila di monofore chiuse in basso da pannelli bianchi
    r, sb = 0.45, 3.62
    sud = [acuto(c - 0.50, c + 0.50, 87.0, 88.12, 88.92, 5) for c in (6.0, 8.15, 10.3, 12.45, 14.6, 16.75)]
    SO(t0 + r)
    solido(AL, rett(sb - 0.1, s1, 83.5, Z_TA), [(c, None) for c in sud], -g, 0.0)
    fodera(rett(sb + 0.3, s1 - 0.1, Z_A, 89.6), sud, g)
    for c in sud:
        ghiera(c, 0.15, 0.012)
        kit.box(BP, c[0][0] - 0.02, c[1][0] + 0.02, 87.0, 88.42, -0.18, -0.14)
        kit.box(CH, c[0][0] - 0.10, c[1][0] + 0.10, 86.86, 87.01, -0.05, 0.07)
    kit.box(CV, sb, s1, 85.0, 86.10, -0.05, 0.06)                                                       # zoccolo
    kit.wedge(CV, sb, s1, [(-0.05, 89.20), (0.06, 89.20), (0.12, 89.36), (r + 0.10, 89.42), (r + 0.10, 89.54), (-0.05, 89.54)])   # cornicione del balcone
    SO(t0)
    solido(CO, rett(s0 + g, sb, 83.0, Z_TA), [], -r - 0.1, 0.0)                                               # avancorpo
    kit.box(CV, s0 + 0.03, sb, 85.0, 86.06, -0.05, 0.05)
    # parapetto della terrazza: muretto, pilastrini e ferri
    kit.box(CO, sb, s1, 89.52, 90.12, -0.30, 0.0)
    pil = (4.35, 6.70, 8.90, 10.95, 13.05, 15.10, 16.85, 18.5)
    for a in pil:
        kit.box(CO, a, a + 0.72, 90.10, 90.66, -0.30, 0.02)
        kit.box(CV, a - 0.03, a + 0.75, 90.64, 90.72, -0.33, 0.05)
    for a, b in zip(pil, pil[1:]):
        ferri(a + 0.72, b, 90.10, 90.60, -0.14, 0.13)
    PIANTA()
    kit.box(PV, sb, s1, 89.72, 90.10, 0.28, 0.75)
    # verso la valle
    gemelli = [acuto(7.19, 8.68, 86.80, 88.00, 88.97, 6), acuto(9.04, 10.51, 86.80, 88.00, 88.97, 6)]
    tre = [rett(a, b, 85.07, 85.53) for a, b in ((9.44, 9.83), (10.09, 10.51), (10.77, 11.19))]
    quadra, porta = rett(16.11, 16.70, 88.29, 89.02), tondo(15.62, 17.22, 83.0, 86.28, 12)
    NE(t1)
    solido(CO, rett(s0, 18.0, 80.5, Z_TA), [(c, None) for c in gemelli] + [(c, -0.20) for c in tre + [quadra]] + [(porta, -0.24)], -g, 0.0)
    for c in tre + [quadra]:
        buio(c, -0.20)
    fodera(rett(s0 + 0.3, 18.0, Z_A, 89.6), gemelli, g)
    buio(porta, -0.24, IN)
    ghiera(porta, 0.22)
    for c in gemelli:
        ghiera(c, 0.20, 0.025)
    kit.lathe(CH, 8.86, -0.10, 0.0, [(86.80, 0.16), (86.92, 0.12), (87.72, 0.11), (87.80, 0.15), (87.98, 0.22), (88.06, 0.22)], seg=10)
    cornice("NE", t1, 7.0, 11.4, 86.80, 0.14, 0.12, CH)
    NE(t1)
    mensole(6.40, 10.85, 11, 89.45, 89.72, 0.22, 0.14)
    kit.box(CV, 6.34, 10.90, 89.70, 89.86, -0.05, 0.26)
    cornice("NE", t1, 11.0, 18.0, 85.95, 0.10, 0.06, CH)
    # sud-est
    alte = [rett(a, b, 86.60, 88.20) for a, b in ((4.30, 4.80), (5.45, 5.95), (6.65, 7.15))]
    stretta = tondo(0.74, 1.16, 86.0, 88.07, 6)
    SE(s0)
    solido(CO, rett(t0, t1 - g, 81.5, Z_TA), [(c, -0.20) for c in alte] + [(stretta, -0.16)], -g, 0.0)
    buio(stretta, -0.16)
    ghiera(stretta, 0.10, 0.012)
    for c in alte:                                                  # murate da tempo
        buio(c, -0.20, AL)
        kit.box(CH, c[0][0] - 0.08, c[1][0] + 0.08, 86.46, 86.60, -0.05, 0.07)
        kit.box(CH, c[0][0] - 0.08, c[1][0] + 0.08, 88.20, 88.34, -0.05, 0.05)
    # dentro: pavimento e soffitto, un muro di spina e il rovescio scuro dei muri ciechi; sopra la terrazza di lastre
    scatola(IN, s0 + g + 0.02, sb + 0.32, t0 + r + 0.12, t0 + r + 0.17, Z_A, 89.6)
    scatola(IN, s0 + g + 0.02, s0 + g + 0.07, t0 + r + 0.15, t1 - g, Z_A, 89.6)
    scatola(IN, s0 + 0.3, s1, t0 + r + 0.2, t1 - 0.3, Z_A - 0.3, Z_A)
    scatola(IN, s0 + 0.3, s1, t0 + r + 0.2, t1 - 0.3, 89.55, 89.80)
    scatola(PV, s0 + 0.3, s1, t0 + 0.3, t1 - 0.3, 89.78, Z_TA)
    scatola(IN, 12.9, 13.2, t0 + r + 0.2, t1 - 0.3, Z_A - 0.1, 89.6)
    scatola(IN, s1 - 0.1, s1 + 0.2, t0 + r + 0.2, t1 - 0.3, Z_A - 0.1, 89.6)
    # parapetto verso la valle, a due altezze
    NE(t1)
    for a, b, z in ((2.65, 4.99, 90.34), (4.99, 10.84, 90.74), (10.84, 13.15, 90.36), (13.15, 17.5, 90.74)):
        kit.box(CO, a, b, Z_TA - 0.02, z, -0.32, 0.0)
        kit.box(CV, a - 0.03, b + 0.03, z - 0.02, z + 0.07, -0.35, 0.05)
    SE(s0)
    kit.box(CO, 3.5, 7.7, Z_TA - 0.02, 90.42, -0.32, 0.0)
    kit.box(CV, 3.5, 7.7, 90.40, 90.48, -0.35, 0.04)
    pergola()
    garitta(0.90, 8.62, 0.42, 88.95, 89.7, 93.15, 94.20, finestre=((90, 92.3), (180, 92.3), (90, 91.2), (180, 91.2), (-90, 92.3)), seg=14)
    PIANTA()


def pergola():
    """la loggetta sulla terrazza: verso il giardino un muro con l'arco, gli altri lati aperti fra i pilastri; sopra la cornice di cemento col buco in mezzo."""
    s0, s1, t0, t1 = 0.40, 4.00, 0.55, 3.45
    zp, zt = 90.45, 91.75
    SE(s0)
    kit.box(CO, t0, t1, Z_TA - 0.02, zp, -0.36, 0.0)
    kit.box(CV, t0, t1, zp - 0.02, zp + 0.06, -0.39, 0.04)
    arco = tondo(1.30, 2.70, zp + 0.05, 91.24, 12)
    SO(t0)
    kit.box(CO, s0, s1, Z_TA - 0.02, zp, -0.36, 0.0)
    kit.box(CV, s0 + 0.5, s1 - 0.36, zp - 0.02, zp + 0.05, -0.39, 0.04)
    solido(CO, rett(s0 + 0.5, s1 - 0.36, zp + 0.03, zt), [(arco, None)], -0.34, -0.10)
    ghiera(arco, 0.15, -0.085, dietro=-0.15)
    for s, t, a, b in ((s0, t0, 0.5, 0.5), (s1 - 0.36, t0, 0.36, 0.4), (s0, t1 - 0.5, 0.5, 0.5), (s1 - 0.5, t1 - 0.5, 0.5, 0.5)):
        scatola(CO, s, s + a, t, t + b, Z_TA if t > 2 and s > 2 else zp, zt)
    solido(CE, rett(s0 - 0.25, s1 + 0.25, t0 - 0.25, t1 + 0.25), [(rett(s0 + 0.75, s1 - 0.75, t0 + 0.75, t1 - 0.75), None)], 0.0, 1.0,
           lambda x, y, d: (S0 - x, y - T0, zt + 0.15 * d))


# ---- scala, cortile e muri -------------------------------------------------------------------------------------------------------
SCALA = [(26.35, 86.82), (36.9, 83.0)]                              # lungo la torre: capo alto e capo basso (s, quota)
SCT = (0.62, 2.55)
PIAN = 86.82                                                       # pianerottolo davanti alla porta


def scala():
    (s0, z0), (s1, z1) = SCALA
    t0, t1 = SCT
    n = round((z0 - z1) / 0.182)
    p = (s1 - s0) / n
    PIANTA()
    for i in range(n):                                             # gradini consumati, larghi un passo; scendono sotto il terreno
        z = z0 - (z0 - z1) * (i + 1) / n
        a = s0 + i * p
        k = 0.03 * (CAPOVERSI.random() - 0.5)
        fine = t1 if a + p < TS[1] + 0.05 else t1 - 0.12 * CAPOVERSI.random()
        kit.box(PV, a, a + p + 0.03, z - 0.24, z + k * 0.6, t0 - 0.05 * (i % 3 == 0), fine)
        kit.box(MU, a, a + p + 0.01, min(z - 0.5, suolo(a, t0) - 0.7, suolo(a, t1) - 0.9), z - 0.22, t0 + 0.02, fine - 0.02)
    # pianerottolo e il suo muretto
    scatola(MU, 23.1, s0, t0, t1, 83.4, PIAN - 0.10)
    scatola(PV, 23.1, s0 + 0.03, t0, t1, PIAN - 0.12, PIAN)
    SO(t0)
    kit.box(CO, 23.1, 27.9, 83.0, 88.0, -0.30, 0.0)
    kit.box(CV, 23.1, 27.95, 87.98, 88.08, -0.34, 0.04)


def cortile():
    """spiazzo davanti alla facciata, trattenuto da un muro: a nord-ovest finisce a picco sul sentiero basso."""
    z = 86.0
    PIANTA()
    MURI = [((27.4, 0.62), (27.4, -2.7), 86.60), ((27.4, -2.7), (30.2, -3.1), 86.75)]
    kit.box(PV, 13.0, 27.2, 84.0, z, -2.7, 0.02)
    kit.box(CV, 13.0, 27.2, 84.0, z + 0.03, -2.9, -2.68)
    for (a, b), (c, d), cima in MURI:
        striscia(MU, (a, b), (c, d), 0.38, cima, 1.2, CV)


def striscia(mat, p, q, spesso, cima, sotto=1.0, cap=None, cima2=None, passo=3.0):
    """muro fra due punti (s, t): il piede segue il terreno, la cima è una quota o due (in discesa)."""
    ln = math.dist(p, q)
    n = max(1, math.ceil(ln / passo))
    cima2 = cima if cima2 is None else cima2
    us, ut = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln
    ns, nt = -ut * spesso / 2, us * spesso / 2
    v, f = [], []
    PIANTA()
    for i in range(n + 1):
        s, t = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        z = cima + (cima2 - cima) * i / n
        b = min(suolo(s, t) - sotto, z - 0.4)
        v += [kit.P(s + ns, b, t + nt), kit.P(s - ns, b, t - nt), kit.P(s - ns, z, t - nt), kit.P(s + ns, z, t + nt)]
    f = [[0, 1, 2, 3], [4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n]] + [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n) for k in range(4)]
    kit.add(mat, v, f)
    if cap:
        e = 1.0 + 0.10 / spesso
        w = []
        for s, t, z in ((p[0] - us * 0.04, p[1] - ut * 0.04, cima), (q[0] + us * 0.04, q[1] + ut * 0.04, cima2)):
            w += [kit.P(s + ns * e, z - 0.02, t + nt * e), kit.P(s - ns * e, z - 0.02, t - nt * e), kit.P(s - ns * e, z + 0.09, t - nt * e), kit.P(s + ns * e, z + 0.09, t + nt * e)]
        kit.add(cap, w, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)])


def pilastro(s, t, lato, z0, z1, mat=MU, cap=True):
    """pilastro di conci uno sull'altro, ognuno un filo spostato."""
    n = max(2, round((z1 - z0) / 0.42))
    PIANTA()
    for i in range(n):
        a = (CAPOVERSI.random() - 0.5) * 0.035
        b = (CAPOVERSI.random() - 0.5) * 0.035
        m = lato / 2 * (1 + 0.02 * (i % 2))
        kit.box(mat, s - m + a, s + m + a, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n - 0.012, t - m + b, t + m + b)
    if cap:
        kit.box(CV, s - lato * 0.56, s + lato * 0.56, z1 - 0.02, z1 + 0.10, t - lato * 0.56, t + lato * 0.56)


def recinto():
    # muro di sostegno a nord-ovest, lungo la strada, e pilastro d'ingresso
    linea = [st(*p) for p in ((-13.4, 0.6), (-16.2, -0.4), (-20.4, 0.0), (-24.4, 1.6), (-27.3, 3.2))]
    for p, q in zip(linea, linea[1:]):
        striscia(MU, p, q, 0.45, max(suolo(*p), 84.4) + 0.75, 1.2, CV, max(suolo(*q), 84.4) + 0.75)
    linea = [st(*p) for p in ((-31.6, 5.7), (-31.3, 8.6), (-35.8, 15.7))]
    for p, q in zip(linea, linea[1:]):
        striscia(MU, p, q, 0.45, suolo(*p) + 0.9, 1.2, CV, suolo(*q) + 0.8)
    s, t = st(-31.9, 4.1)
    pilastro(s, t, 1.9, suolo(s, t) - 0.8, suolo(s, t) + 2.35)
    pilastro(32.0, 4.2, 0.66, min(suolo(32, 4.2) - 0.6, 81.8), 84.95, CO)
    # giardino basso verso la valle
    a, b, c, d = st(6.6, 9.9), st(10.4, 12.9), st(16.9, 11.2), st(24.4, 3.6)
    for p, q in ((a, b), (b, c), (c, d)):
        striscia(MU, p, q, 0.40, min(82.4, suolo(*p) + 0.9), 1.4, CV, min(82.4, suolo(*q) + 0.9))
    e, f = st(24.3, 0.4), (0.35, 9.3)
    striscia(MU, e, f, 0.40, 82.9, 1.2, CV, 85.6)
    pilastro(12.9, 19.0, 0.55, suolo(12.9, 19) - 0.6, 84.55, CO)
    r = [st(*p) for p in ((14.9, 8.5), (19.2, 4.8), (15.0, -0.4), (10.5, 3.5))]
    alti = (0.55, 0.40, 0.30, 0.50)
    for i in range(4):
        p, q = r[i], r[(i + 1) % 4]
        striscia(MU, p, q, 0.36, suolo(*p) + alti[i], 0.8, None, suolo(*q) + alti[(i + 1) % 4])
    padiglione(*st(25.6, 1.6))


def padiglione(s, t):
    """padiglioncino a quattro archi a punta sullo spigolo del giardino."""
    m, g = 1.30, 0.28
    z0, zt = min(suolo(s + a, t + b) for a in (-m, m) for b in (-m, m)) - 0.8, 85.22
    piede = 82.0
    for f, piano, c in (("NO", s + m, t), ("SE", s - m, t), ("SO", t - m, s), ("NE", t + m, s)):
        FACCE[f](piano)
        i = 0.0 if f in ("NO", "SE") else g
        arco = acuto(c - 0.72, c + 0.72, 82.72 if f != "SO" else piede + 0.02, 83.65, 84.50, 6)
        solido(CO, rett(c - m + i, c + m - i, z0, zt), [(arco, None)], -g, 0.0)
        ghiera(arco, 0.16, 0.015)
    scatola(PV, s - m + 0.1, s + m - 0.1, t - m + 0.1, t + m - 0.1, piede - 0.4, piede)
    scatola(IN, s - m + 0.1, s + m - 0.1, t - m + 0.1, t + m - 0.1, zt - 0.2, zt)
    scatola(CE, s - m - 0.16, s + m + 0.16, t - m - 0.16, t + m + 0.16, zt - 0.02, zt + 0.16)


def rocce():
    """massi affioranti ai piedi del blocco, dalla parte della valle."""
    r = random.Random(7)
    for s, t, m in ((28.6, 20.6, 1.0), (26.2, 21.6, 1.3), (23.0, 21.9, 0.9), (20.1, 21.5, 1.2), (17.6, 22.3, 1.0), (30.9, 17.6, 1.1), (31.6, 14.2, 0.8), (24.6, 24.0, 1.4), (19.0, 24.8, 1.2), (15.2, 23.2, 0.8),
                    (30.5, 22.8, 1.5), (33.8, 8.0, 0.8), (35.5, 11.5, 1.1), (13.0, 25.2, 1.1), (22.0, 27.2, 1.5), (28.2, 27.6, 1.3)):
        masso(s, t, suolo(s, t) - 0.35, m, r)


def masso(s, t, z, m, r):
    PIANTA()
    seg, v, f = 8, [], []
    giri = ((0.0, 1.0), (0.32, 1.08), (0.62, 0.80), (0.80, 0.38))
    fase = r.random() * 6
    for h, k in giri:
        for i in range(seg):
            a = 2 * math.pi * i / seg + fase
            q = m * k * (0.78 + 0.44 * r.random())
            v.append(kit.P(s + q * math.cos(a) * 1.15, z + m * h * (0.85 + 0.3 * r.random()), t + q * math.sin(a) * 0.9))
    n = len(giri)
    f = [list(range(seg)), list(range((n - 1) * seg, n * seg))]
    f += [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(n - 1) for i in range(seg)]
    kit.add(RO, v, f)
    giro, cima = v[seg:2 * seg], v[3 * seg:]                       # per camminarci: un tronco di cono solo
    urta([(x, y, z - m * 0.4) for x, y, z in giro] + cima, [list(range(seg, 2 * seg))] + [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)])


# ---- collisioni: poche scatole --------------------------------------------------------------------------------------------------
def urta(v, f):
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def urti():
    def cassa(s0, s1, t0, t1, z0, z1, z2=None):
        """scatola in pianta; z2 = quota dalla parte di s1 (rampa)."""
        PIANTA()
        z2 = z1 if z2 is None else z2
        v = [kit.P(s, z, t) for t in (t0, t1) for s, z in ((s0, z0), (s1, z0), (s1, z2), (s0, z1))]
        urta(v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    cassa(*TS, *TT, 78.0, 99.0)
    cassa(*BS, *BT, 77.0, 84.4)
    cassa(KS[0], KS[1], BT[0], KT, 84.0, 91.0)
    cassa(*BS, *BT, 89.6, 91.0)
    cassa(17.5, 19.7, 9.1, 11.4, 90.0, 95.4)
    cassa(*MS, *MT, 83.0, 93.6)
    cassa(*AS, *AT, 80.0, 90.2)
    for s0, s1, t0, t1 in ((26.7, 27.2, 9.2, 11.75), (26.7, 27.2, 17.05, 19.2), (17.5, 19.78, 18.7, 19.2), (24.83, 27.2, 18.7, 19.2), (17.5, 18.0, 9.2, 11.7), (17.5, 18.0, 16.99, 19.2)):
        cassa(s0, s1, t0, t1, 84.0, 90.0)
    (a, za), (b, zb) = SCALA
    cassa(a, b, *SCT, 80.0, za, zb)
    cassa(b, b + 0.4, *SCT, 80.0, zb)
    cassa(23.1, a, *SCT, 82.0, PIAN)
    cassa(23.1, 27.9, SCT[0], SCT[0] + 0.3, 82.0, 88.05)
    cassa(13.0, 27.2, -2.9, 0.62, 83.0, 86.0)
    cassa(27.2, 27.6, -2.9, 0.62, 82.0, 86.65)
    s, t = st(25.6, 1.6)
    cassa(s - 1.3, s + 1.3, t - 1.3, t + 1.3, 80.0, 82.0)
    for a, b in ((-1.3, -1.3), (0.75, -1.3), (-1.3, 0.75), (0.75, 0.75)):
        cassa(s + a, s + a + 0.55, t + b, t + b + 0.55, 81.5, 85.2)
    for f in ((s + 1.02, s + 1.3, t - 1.3, t + 1.3), (s - 1.3, s - 1.02, t - 1.3, t + 1.3), (s - 1.3, s + 1.3, t + 1.02, t + 1.3)):
        cassa(*f, 81.5, 82.72)
    cassa(s - 1.4, s + 1.4, t - 1.4, t + 1.4, 85.2, 85.4)


# ---- montaggio ---------------------------------------------------------------------------------------------------------------------
def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    blocco()
    torretta()
    mezzo()
    ala()
    scala()
    cortile()
    sol(True)
    recinto()
    sol(False)
    rocce()
    urti()
    giu = lambda v: [(x, y, z - Q0) for x, y, z in v]
    for m, (v, f) in kit.parts.items():
        v[:] = giu(v)
    scultura._COLL["v"] = giu(scultura._COLL["v"])
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.40, ",".join((CO, OM, AL, CS, IN, PV, MU, BU))
    ob["lod1_sotto"] = -8.5
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.25, raggi=48, suolo=-9.0))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    conci = lambda n, k, v, f, m, l=256: ("conci", l, n, k, v, f, m)
    img = scultura.pietre_texture("taviano_cf_", 1936, {
        CO: conci(16, 8, 0.11, 1.14, 0.08), CV: conci(16, 8, 0.12, 1.12, 0.16), CS: conci(16, 8, 0.12, 1.16, 0.20), OM: conci(16, 8, 0.10, 1.12, 0.10), AL: conci(16, 8, 0.045, 1.05, 0.06),
        IN: rumore(0.10, 0.0), MU: conci(12, 6, 0.13, 0.86, 0.16),
        PV: conci(8, 4, 0.09, 0.80, 0.14), CH: rumore(0.12, 0.01), RO: rumore(0.20, 0.04), LE: rumore(0.14, 0.004), VP: rumore(0.07, 0.0),
        BP: rumore(0.07, 0.0), CE: rumore(0.14, 0.008), FE: rumore(0.25, 0.05), BU: rumore(0.10, 0.0)})
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
