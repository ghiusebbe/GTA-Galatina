"""
Chiesa Madre di Maria Santissima Assunta a Soleto, accanto alla Guglia di Raimondello: facciata del Settecento a due ordini mezza coperta dalla torre,
fianco nord col portale laterale, contrafforti e finestroni, campanile delle campane sullo spigolo del transetto, sacrestie, coro e abside.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/soleto_assunta.blend --python Modelli/soleto_assunta.py [-- bozza]
    blender -b Modelli/soleto_assunta.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto agganciate alla Guglia (che ha le quote note), ortofoto di due anni e Carta Tecnica (Tools/sorgenti/soleto_assunta/misure.json).
Fonti e stime: LEGGIMI.md lì accanto. La Guglia non è qui: ha il suo modello (soleto_guglia).
Unità: metri; x dall'asse della porta (a destra di chi guarda la facciata = sud), d verso chi guarda (0 = facciata delle navatelle), z dal piede della Guglia.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import nuvole, salva, tondo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, punte, sagoma, solido, specchia, su_faccia  # noqa: E402

ID = "soleto_assunta"
P_, FILE = "sas_", "soleto_as_"
PI, PA, CO, LI, NC, NS, ES, MU, MR, ZO, CU, MC, MD, TR, LG, LS, VT, GR, FE, MA, IT, BU, BZ, PV = (P_ + n for n in (
    "facciata", "alta", "cornici", "licheni", "navatella", "nord", "sole", "rustico", "rustico_alto", "zoccolo", "cocci", "macchie", "macchie_scure", "terrazze", "legno", "legno_scuro", "vetro", "grate", "ferro",
    "marmo", "intonaco", "buio", "bronzo", "gradini"))
NL = P_ + "nord_liscio"
kit.COLORS.update({
    PI: (0.875, 0.80, 0.645), PA: (0.79, 0.72, 0.58), CO: (0.80, 0.735, 0.60), LI: (0.47, 0.43, 0.36), NC: (0.745, 0.655, 0.515), NS: (0.505, 0.455, 0.385), NL: (0.525, 0.485, 0.425), ES: (0.635, 0.565, 0.45), MU: (0.775, 0.68, 0.50), MR: (0.665, 0.58, 0.44),
    ZO: (0.80, 0.72, 0.565), CU: (0.50, 0.35, 0.265), MC: (0.70, 0.635, 0.515), MD: (0.465, 0.42, 0.355), TR: (0.72, 0.685, 0.60), LG: (0.36, 0.25, 0.17), LS: (0.335, 0.215, 0.135), VT: (0.30, 0.33, 0.35), GR: (0.80, 0.76, 0.65), FE: (0.15, 0.15, 0.155),
    MA: (0.86, 0.85, 0.81), IT: (0.80, 0.745, 0.63), BU: (0.05, 0.045, 0.04), BZ: (0.235, 0.25, 0.225), PV: (0.68, 0.64, 0.56)})
kit.TILE.update({PI: 4.0, PA: 3.6, CO: 2.0, LI: 1.2, NC: 3.2, NS: 3.2, NL: 3.2, ES: 3.2, MU: 3.0, MR: 3.0, ZO: 4.0, CU: 1.0, MC: 1.2, MD: 1.2, TR: 3.0, LG: 1.2, LS: 1.2, VT: 1.0, GR: 1.0, FE: 1.0, MA: 2.0, IT: 4.0, BU: 1.0, BZ: 1.0, PV: 2.4})
A, B = (-7.6, -8.0), (7.6, -8.0)                           # il punto del luogo sta 8 m dietro la facciata, sull'asse della porta

LAT = (1, -1)
FONDO = -1.2                                               # i muri scendono sotto la piazza
NX = 5.55                                                  # mezza navata
AX = 11.55                                                 # fianco nord della navatella
TX, T0, T1 = 13.25, -20.65, -31.2                          # transetto nord: faccia, inizio, fine
CX0, CX1, C0, C1 = -13.25, -9.40, -34.60, -30.60           # campanile sullo spigolo del transetto
F1 = 0.28                                                  # la navata sporge appena sulle navatelle


@contextmanager
def faccia(p, q):
    """piano di lavoro sulla faccia p -> q della pianta, da sinistra a destra di chi la guarda da fuori; rende la mezza larghezza."""
    w, base = su_faccia(p, q)
    yield w
    kit.frame[:] = base


@contextmanager
def nord(x, d0, d1):
    """faccia che guarda a nord, a x; rende la funzione che porta la d della pianta sull'ascissa della faccia."""
    with faccia((x, min(d0, d1)), (x, max(d0, d1))):
        yield lambda d: d - (d0 + d1) / 2


@contextmanager
def sud(x, d0, d1):
    with faccia((x, max(d0, d1)), (x, min(d0, d1))):
        yield lambda d: (d0 + d1) / 2 - d


def arco_vano(c, z0, zi, r, n=12):
    """vano ad arco tondo: soglia z0, imposta zi, raggio r."""
    return [(c - r, z0), (c + r, z0)] + [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]


def striscia(mat, x, z0, z1, w, rnd, d):
    """colatura d'acqua disegnata sul muro: qualche filo sottile accostato, lunghezze diverse, bordi appena mossi."""
    fili = max(2, round(w / 0.16))
    for f in range(fili):
        c = x + w * ((f + 0.5) / fili - 0.5) + rnd.uniform(-0.04, 0.04)
        lungo = (z1 - z0) * (rnd.uniform(0.35, 0.75) if f != fili // 2 else 1.0)
        spesso = rnd.uniform(0.035, 0.075)
        n = max(3, round(lungo / 0.45))
        v = []
        for k in range(n + 1):
            t = k / n                                      # 0 = in cima
            q = spesso * (1.0 if t < 0.5 else 1 - (t - 0.5) * 1.8)
            c += rnd.uniform(-0.012, 0.012)
            v += [kit.P(c - q * rnd.uniform(0.75, 1.2), z1 - lungo * t, d), kit.P(c + q * rnd.uniform(0.75, 1.2), z1 - lungo * t, d)]
        kit.add(mat, v, [[2 * k + 2, 2 * k + 3, 2 * k + 1, 2 * k] for k in range(n)])


def patina(mat, a, b, z0, z1, d, seme, onda=0.18):
    """fascia scura sotto un cornicione, con l'orlo basso mosso ma morbido."""
    rnd = random.Random(seme)
    n = max(6, round((b - a) / 0.28))
    f = [rnd.uniform(0, 6.28) for _ in range(3)]
    orlo = [(a + (b - a) * k / n, z0 + onda * (0.5 * math.sin(k * 0.55 + f[0]) + 0.3 * math.sin(k * 1.3 + f[1]) + 0.2 * math.sin(k * 2.4 + f[2]))) for k in range(n + 1)]
    v = [kit.P(x, z, d) for x, z in orlo] + [kit.P(x, z1, d) for x, _ in orlo]
    m = n + 1
    kit.add(mat, v, [[k, k + 1, m + k + 1, m + k] for k in range(n)])


# ---- finestre ------------------------------------------------------------------------------------------------------------------------------
def finestrone(muro, v, c, z0, zi, r, prof, nx, nz, stretto=0.80, alza=0.10, vetro=VT):
    """finestrone ad arco: strombo liscio, telaio chiaro a quadretti, vetro. v = vano tagliato nel muro (arco_vano)."""
    den = [(c + (x - c) * stretto, z0 + alza + (z - z0) * (stretto * 0.5 + 0.5 - alza / (zi + r - z0))) for x, z in v]
    anello(IT, den, v, [(0, -prof), (0, -prof + 0.10), (1, -0.02), (1, -prof)])
    solido(vetro, den, [], -prof - 0.02, -prof + 0.03)
    a, b, top = min(x for x, _ in den), max(x for x, _ in den), max(z for _, z in den)
    zc, rr = zi + (top - (zi + r)), (b - a) / 2
    base = z0 + alza
    cima = lambda x: top - rr * 1.0 + math.sqrt(max(0.0, rr * rr - (x - c) ** 2))
    for k in range(nx + 1):
        x = a + (b - a) * k / nx
        x = min(max(x, a + 0.03), b - 0.03)
        box(GR, x - 0.028, x + 0.028, base, max(base + 0.1, cima(x)), -prof + 0.03, -prof + 0.07)
    for k in range(nz + 1):
        z = base + 0.03 + (top - base - 0.10) * k / nz
        h = math.sqrt(max(0.0, rr * rr - max(0.0, z - (top - rr)) ** 2))
        if h > 0.1:
            box(GR, c - h, c + h, z - 0.028, z + 0.028, -prof + 0.03, -prof + 0.066)


MIST_F = [(0, 7.36), (0.25, 7.32), (0.45, 7.18), (0.56, 6.95), (0.56, 6.72), (0.62, 6.52), (0.78, 6.28), (0.87, 6.02), (0.86, 5.78), (0.74, 5.52), (0.57, 5.36), (0.57, 5.30), (0, 5.30)]
MIST_D = [(0, 7.20), (0.19, 7.17), (0.34, 7.06), (0.42, 6.90), (0.41, 6.70), (0.47, 6.45), (0.63, 6.20), (0.71, 6.00), (0.70, 5.80), (0.60, 5.61), (0.44, 5.47), (0.44, 5.44), (0, 5.44)]
MC_X = -7.86                                               # asse della finestra mistilinea


def interpola(mezzo, z):
    out = [xa + (xb - xa) * (z - za) / (zb - za) for (xa, za), (xb, zb) in zip(mezzo, mezzo[1:]) if za != zb and min(za, zb) <= z <= max(za, zb)]
    return max(out) if out else 0.0


def mistilinea(d):
    den, fuo = specchia(MIST_D, MC_X), specchia(MIST_F, MC_X)
    anello(CO, den, fuo, [(0, -0.60), (0, d - 0.03), (0.10, d + 0.02), (0.45, d + 0.05), (0.60, d + 0.02), (0.78, d + 0.08), (1, d + 0.05), (1, d - 0.05)])
    solido(VT, den, [], -0.58, -0.50)
    for k in range(-2, 3):
        x = 0.255 * k
        zs = [z for z in (5.44 + 0.02 * i for i in range(90)) if interpola(MIST_D, z) > abs(x) + 0.02]
        if zs:
            box(GR, MC_X + x - 0.035, MC_X + x + 0.035, min(zs), max(zs), -0.50, -0.42)
    for z in (5.68, 5.94, 6.20, 6.46, 6.72, 6.98):
        h = interpola(MIST_D, z)
        box(GR, MC_X - h, MC_X + h, z - 0.032, z + 0.032, -0.50, -0.425)
    box(CO, MC_X - 0.62, MC_X + 0.62, 5.22, 5.31, d - 0.05, d + 0.11)
    foglia(CO, MC_X, 7.50, 0.15, 0.0, d - 0.02, d + 0.07)
    for s in LAT:
        chiocciola(CO, MC_X + s * 0.13, 7.43, 0.07, d - 0.02, d + 0.08, s, 1.2, 0.4)
        nastro(CO, curva([(MC_X + s * a, z) for a, z in ((0.20, 7.42), (0.36, 7.45), (0.50, 7.36), (0.58, 7.42))], 3), 0.035, d - 0.01, d + 0.035)


FOGLIA = [(0, 1), (0.20, 0.80), (0.14, 0.58), (0.42, 0.62), (0.56, 0.38), (0.34, 0.24), (0.60, 0.10), (0.52, -0.20), (0.26, -0.22), (0.30, -0.60), (0, -0.60)]


def foglia(mat, x, z, k, ang, d0, d1):
    """ciuffo d'acanto piatto col dorso rialzato, girato di ang (radianti, 0 = in su)."""
    c, s = math.cos(ang), math.sin(ang)
    p = [(x + k * (a * c - b * s), z + k * (a * s + b * c)) for a, b in specchia(FOGLIA)]
    prisma(mat, p, d0, d1)
    nastro(mat, [(x + k * (-b * s), z + k * (b * c)) for b in (-0.55, 0.0, 0.55, 0.92)], [0.20 * k, 0.22 * k, 0.16 * k, 0.05 * k], d1 - 0.01, d1 + 0.07 * k ** 0.5)


# ---- facciata -------------------------------------------------------------------------------------------------------------------------------
W0, W1 = -11.75, 7.25                                      # dallo spigolo nord a dietro la Guglia
SO = 0.66                                                  # soglia della porta
TRIG = (-10.25, -9.30, -8.35, -7.48, -6.62, -5.80)
TRIG_C = (-4.74, -4.10, -3.05, -2.10, -1.15, 1.15, 2.10)


def pianta_cornice(e=0.0):
    """linea di pianta della trabeazione: gira sullo spigolo nord, risalta sulla lesena d'angolo e su quella della navata."""
    return [(W0 + 0.3, -1.15), (W0 - 0.06, -1.15), (W0 - 0.06, 0.06), (-10.66, 0.06), (-10.66, 0.0), (-5.42, 0.0), (-5.42, F1 - 0.06), (-5.10, F1 - 0.06), (-5.10, F1 + 0.12), (-3.90, F1 + 0.12), (-3.90, F1), (W1, F1)]


def capitello(x0, x1, d, ang=False):
    """capitello dorico della lesena: collarino, fascia coi glifi, abaco."""
    pl = [(x0, d - 0.06), (x0, d), (x1, d), (x1, d - 0.06)]
    corsa(CO, pl, [(0.0, 7.26), (0.03, 7.28), (0.03, 7.34), (0.0, 7.36)], -0.08)
    corsa(CO, pl, [(0.0, 7.56), (0.03, 7.60), (0.05, 7.66), (0.09, 7.72), (0.09, 7.82), (0.13, 7.86), (0.13, 7.93), (0.0, 7.96)], -0.08)
    n = max(3, round((x1 - x0) / 0.15))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        prisma(CO, [(x - 0.022, 7.37), (x + 0.022, 7.37), (x + 0.03, 7.56), (x - 0.03, 7.56)], d - 0.02, d + 0.022)


def triglifo(x, d):
    for k in range(4):
        e = x - 0.135 + 0.09 * k
        box(CO, e - 0.026, e + 0.026, 8.42, 8.83, d - 0.03, d + 0.045)
    box(CO, x - 0.165, x + 0.165, 8.28, 8.33, d - 0.03, d + 0.05)
    for k in range(5):
        e = x - 0.13 + 0.065 * k
        prisma(CO, [(e - 0.020, 8.21), (e + 0.020, 8.21), (e + 0.012, 8.28), (e - 0.012, 8.28)], d - 0.02, d + 0.04)


def facciata():
    # muri: navatella nord e navata, più sporgente
    solido(PI, rett(W0, -5.30, FONDO, 9.0), [(specchia(MIST_D, MC_X), None)], -0.70, 0.0)
    solido(PI, rett(-5.42, W1, FONDO, 9.0), [(rett(-1.02, 1.02, SO, 5.85), None)], -0.70, F1)
    mistilinea(0.0)
    # lesena d'angolo (con quella di risvolto sul fianco) e binata della navata
    for x0, x1, d in ((W0, -10.72, 0.06), (W0 + 0.03, -11.02, 0.13)):
        box(PI, x0, x1, FONDO, 8.0, -0.3, d)
    for x0, x1, d in ((-5.42, -3.90, F1 - 0.06), (-5.10, -3.90, F1 + 0.12), (-4.92, -4.20, F1 + 0.19)):
        box(PI, x0, x1, FONDO, 8.0, -0.3, d)
    capitello(W0, -10.72, 0.06)
    capitello(W0 + 0.03, -11.02, 0.13)
    capitello(-5.42, -5.10, F1 - 0.06)
    capitello(-5.10, -3.90, F1 + 0.12)
    capitello(-4.92, -4.20, F1 + 0.19)
    # zoccolo a due risalti
    pz = [(W0, -0.6), (W0, 0.13), (-10.72, 0.13), (-10.72, 0.0), (-5.42, 0.0), (-5.42, F1), (-5.10, F1), (-5.10, F1 + 0.19), (-3.90, F1 + 0.19), (-3.90, F1), (-1.36, F1)]
    corsa(ZO, pz, [(0.10, FONDO), (0.10, 1.16), (0.07, 1.22), (0.05, 1.30), (0.05, 1.40), (0.0, 1.44)], -0.12)
    corsa(ZO, [(1.36, F1), (W1, F1)], [(0.10, FONDO), (0.10, 1.16), (0.07, 1.22), (0.05, 1.30), (0.05, 1.40), (0.0, 1.44)], -0.12)
    # trabeazione: architrave a due fasce, fregio coi triglifi, dentelli, cornice
    pl = pianta_cornice()
    corsa(PI, pl, [(0.0, 7.95), (0.02, 7.97), (0.02, 8.20), (0.05, 8.22), (0.05, 8.33), (0.08, 8.36), (0.08, 8.40), (0.0, 8.42)], -0.25)
    corsa(PI, pl, [(0.0, 8.40), (0.0, 8.84), (0.05, 8.86), (0.07, 8.94), (0.0, 8.96)], -0.25)
    corsa(CO, pl, [(0.07, 8.93), (0.09, 8.96), (0.09, 9.13), (0.20, 9.15), (0.27, 9.17), (0.27, 9.30), (0.30, 9.34), (0.33, 9.42), (0.37, 9.45), (0.37, 9.52), (0.0, 9.60)], -0.25)
    corsa(LI, pl, [(0.355, 9.515), (0.355, 9.535), (0.0, 9.625)], -0.2)
    for x0, x1, d in ((W0 - 0.04, -10.66, 0.06), (-10.62, -5.45, 0.0), (-5.08, -3.92, F1 + 0.12), (-3.86, 2.3, F1)):
        n = round((x1 - x0) / 0.155)
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            box(CO, x - 0.045, x + 0.045, 8.98, 9.12, d, d + 0.17)
    for x in TRIG:
        triglifo(x, 0.0)
    triglifo(-11.50, 0.06)
    for x in TRIG_C:
        triglifo(x, F1 + (0.12 if x < -4.0 else 0.0))
    # sigillo tondo al centro del fregio
    anello(CO, tondo(0.02, 8.70, 0.12, 14), tondo(0.02, 8.70, 0.21, 14), [(0, F1), (0, F1 + 0.05), (0.5, F1 + 0.08), (1, F1 + 0.04), (1, F1)])
    ball(CO, 0.02, 8.70, F1 + 0.01, 0.07, 8)
    portale()


def portale():
    d = F1
    f = [(0, -0.45), (0, d + 0.01), (0.35, d + 0.03), (0.75, d + 0.03), (1, d + 0.012), (1, d - 0.05)]
    anello(PI, rett(-1.02, 1.02, SO - 0.02, 5.85), rett(-1.14, 1.14, SO - 0.03, 5.99), f)
    # portone a due battenti con lo sportello a vetri
    e = -0.28
    box(LS, -1.02, 1.02, SO, 5.85, e - 0.10, e)
    for i in range(4):                                     # cassettoni quadrati; dove c'è lo sportello niente
        for j in range(9):
            x0, z0 = -0.97 + 0.49 * i, SO + 0.10 + 0.565 * j
            if j < 5 and i > 0:
                continue
            anello(LS, rett(x0 + 0.10, x0 + 0.37, z0 + 0.12, z0 + 0.41), rett(x0 + 0.02, x0 + 0.45, z0 + 0.03, z0 + 0.50), [(0, e - 0.01), (0, e + 0.012), (0.55, e + 0.045), (1, e + 0.045), (1, e - 0.01)])
    box(BU, -0.010, 0.010, 3.40, 5.84, e, e + 0.047)
    # sportello a due ante coi vetri, incorniciato
    x0, x1, zs = -0.42, 0.95, 3.28
    box(BU, x0, x1, SO, zs, e - 0.01, e + 0.008)
    box(LS, x0 - 0.06, x0, SO, zs + 0.06, e, e + 0.05)
    box(LS, x1, 1.02, SO, zs + 0.06, e, e + 0.05)
    box(LS, x0, x1, zs, zs + 0.08, e, e + 0.05)
    m = (x0 + x1) / 2
    for a, b in ((x0, m), (m, x1)):
        for x in (a + 0.045, b - 0.045):
            box(LG, x - 0.045, x + 0.045, SO, zs, e, e + 0.035)
        for z in (SO + 0.14, 1.50, 2.36, zs - 0.05):
            box(LG, a, b, z - 0.05, z + 0.05, e, e + 0.035)
        for z0, z1 in ((1.55, 2.31), (2.41, zs - 0.10)):
            box(VT, a + 0.09, b - 0.09, z0, z1, e, e + 0.016)
        box(LG, a + 0.09, b - 0.09, SO + 0.19, 1.45, e, e + 0.012)
    tromba(-1.41, 5.62, d, -0.25)
    # tre gradini davanti alla porta, stretti dalla Guglia sulla destra
    for k in range(3):
        o = 0.32 * (2 - k)
        lastra(PV, [(-1.45 - o, d - 0.2), (1.62, d - 0.2), (1.62, d + 0.30 + o), (-1.45 - o, d + 0.30 + o)][::-1], FONDO + 0.4, 0.22 + 0.20 * k + (0.04 if k == 2 else 0.0))


def tromba(x, z, d, verso):
    """altoparlante a tromba sul suo braccetto."""
    tube(FE, (x, z, d - 0.02), (x, z, d + 0.16), 0.022, seg=5)
    tube(MA, (x, z, d + 0.14), (x + verso * 0.5, z - 0.05, d + 0.46), 0.045, 0.15, 10)


def ordine_alto():
    d = 0.14
    v = arco_vano(0.0, 11.02, 13.33, 0.87, 14)
    solido(PA, rett(-5.30, W1 - 1.7, 9.0, 16.0), [(v, None)], -0.72, d)
    finestra_alta(v, d)
    # stilobate con la cornicetta
    pl = [(-6.75, -0.55), (-6.75, d + 0.02), (-5.28, d + 0.02), (-5.28, d + 0.10), (-5.05, d + 0.10), (-5.05, d + 0.20), (-3.95, d + 0.20), (-3.95, d + 0.10), (-3.62, d + 0.10), (-3.62, d), (W1 - 1.7, d)]
    corsa(PA, pl, [(0.0, 9.5), (0.0, 10.36), (0.04, 10.39), (0.05, 10.46), (0.03, 10.50), (0.0, 10.52)], -0.2)
    # lesena ionica fra due controlesene
    for x0, x1, e in ((-5.28, -3.62, 0.06), (-5.05, -3.95, 0.16)):
        box(PA, x0, x1, 10.4, 15.3, -0.3, d + e)
    corsa(PA, [(-5.05, d), (-5.05, d + 0.16), (-3.95, d + 0.16), (-3.95, d)], [(0.05, 10.50), (0.05, 10.60), (0.02, 10.64), (0.04, 10.70), (0.0, 10.75)], -0.1)
    e = d + 0.16
    corsa(CO, [(-5.05, d), (-5.05, e), (-3.95, e), (-3.95, d)], [(0.0, 15.02), (0.03, 15.05), (0.03, 15.10), (0.0, 15.12)], -0.1)
    box(CO, -5.05, -3.95, 15.10, 15.48, -0.2, e + 0.03)
    for k in range(7):                                     # ovoli
        ball(CO, -4.5 + 0.105 * (k - 3), 15.33, e + 0.05, 0.055, 6)
    for s in LAT:
        chiocciola(CO, -4.5 + s * 0.50, 15.32, 0.175, e - 0.05, e + 0.11, s, 1.8, 0.28)
        nastro(CO, curva([(-4.5 + s * a, z) for a, z in ((0.36, 15.44), (0.18, 15.40), (0.0, 15.38))], 3), 0.05, e, e + 0.09)
    box(CO, -5.20, -3.80, 15.48, 15.58, -0.2, e + 0.12)
    # trabeazione e muretto finale
    pl = [(-5.30, -0.70), (-5.30, d + 0.10), (-5.12, d + 0.10), (-5.12, d + 0.20), (-3.60, d + 0.20), (-3.60, d), (W1 - 1.7, d)]
    corsa(CO, pl, [(0.0, 15.56), (0.03, 15.58), (0.03, 15.70), (0.06, 15.72), (0.10, 15.78), (0.14, 15.80), (0.14, 15.88), (0.0, 15.92)], -0.25)
    corsa(PA, pl, [(0.0, 15.88), (0.0, 16.34), (0.03, 16.36), (0.03, 16.42), (0.0, 16.44)], -0.28)
    corsa(LI, pl, [(0.12, 15.875), (0.12, 15.892), (0.0, 15.93)], -0.15)
    box(PA, -5.25, W1 - 1.75, 15.8, 16.40, -0.72, d - 0.1)
    # ala nord: la muratura del contrafforte lasciata a denti
    rnd = random.Random(3)
    ala = [(-6.29, 15.03), (-6.28, 14.4), (-6.25, 13.3), (-6.27, 12.9), (-6.44, 12.6), (-6.51, 12.2), (-6.52, 11.6), (-6.57, 11.0), (-6.74, 10.65), (-6.78, 9.5)]
    f = lambda z: next((xa + (xb - xa) * (za - z) / (za - zb) for (xa, za), (xb, zb) in zip(ala, ala[1:]) if zb <= z <= za), -6.75)
    z, p = 15.03, []
    while z > 9.6:
        x = f(z - 0.14) + rnd.uniform(-0.05, 0.05)
        p += [(x, z), (x, z - 0.29)]
        z -= 0.29
    prisma(PA, p + [(-5.2, 9.5), (-5.2, 15.03)], -0.55, d + 0.02)
    prisma(NS, p + [(-5.2, 9.5), (-5.2, 15.0)], -1.95, -0.53)
    # il muro alto è annerito in cima e al piede
    patina(MC, -3.58, W1 - 1.8, 14.95, 15.57, d + 0.006, 1)
    patina(MD, -3.58, W1 - 1.8, 16.02, 16.33, d + 0.036, 2, 0.10)
    patina(MC, -3.58, W1 - 1.8, 9.80, 10.36, d + 0.006, 3)
    patina(MC, -5.28, -3.62, 16.08, 16.34, d + 0.206, 4, 0.10)
    for x, a, b, w, s in ((-3.30, 12.4, 15.55, 0.42, 1), (-2.55, 13.2, 15.55, 0.30, 2), (-1.75, 11.2, 15.55, 0.52, 3), (-1.42, 12.8, 15.55, 0.22, 4), (1.62, 11.0, 15.55, 0.50, 5), (2.3, 12.6, 15.55, 0.34, 6), (0.5, 14.7, 15.55, 0.4, 7)):
        striscia(MC, x, a, b, w, random.Random(s), d + 0.010)


def finestra_alta(v, d):
    """finestra ad arco dell'ordine alto: mostra con gli orecchioni, cappello curvo, mascherina in chiave, davanzale."""
    finestrone(PA, v, 0.0, 11.02, 13.33, 0.87, 0.62, 7, 12, 0.94, 0.02)
    fuo = [(x * 1.24, 10.94 if z < 11.1 else (z if z <= 13.33 else 13.33 + (z - 13.33) * 1.20)) for x, z in v]
    anello(PA, v, fuo, [(0, -0.40), (0, d + 0.02), (0.15, d + 0.05), (0.55, d + 0.05), (0.65, d + 0.09), (1, d + 0.07), (1, d - 0.05)])
    linea = [(-1.34, 13.72), (-1.16, 13.76)] + [(1.13 * math.sin(t) / math.sin(1.05), 13.80 + 0.66 * (math.cos(t) - math.cos(1.05)) / (1 - math.cos(1.05))) for t in (1.05 * k / 7 for k in range(-7, 8))] + [(1.16, 13.76), (1.34, 13.72)]
    sagoma(CO, linea, [(-0.06, 0.03), (0.0, 0.06), (0.04, 0.10), (0.06, 0.17), (0.12, 0.20), (0.15, 0.20), (0.18, 0.02)], d, d - 0.2)
    for s in LAT:
        box(PA, *sorted((s * 1.08, s * 1.26)), 12.75, 13.72, d - 0.05, d + 0.075)
        chiocciola(PA, s * 1.20, 12.66, 0.12, d - 0.02, d + 0.09, -s, 1.4, 0.34)
        box(PA, *sorted((s * 1.02, s * 1.24)), 10.64, 10.82, d - 0.05, d + 0.08)
    posa(CO, scultura.bestiario()["testina_piccola"], 0.0, 14.62, d + 0.10, 0.95)
    foglia(CO, 0.0, 14.92, 0.14, 0.0, d - 0.02, d + 0.09)
    corsa(CO, [(-1.24, d), (1.24, d)], [(0.03, 10.80), (0.06, 10.83), (0.12, 10.88), (0.12, 10.95), (0.0, 10.98)], -0.1)


def attico_nord():
    """muretto sopra la navatella e pilastrino svasato sullo spigolo."""
    box(PA, -11.2, -6.6, 9.4, 10.36, -0.62, -0.06)
    corsa(CO, [(-11.2, -0.62), (-11.2, -0.06), (-6.7, -0.06)], [(0.0, 10.30), (0.04, 10.33), (0.04, 10.42), (0.0, 10.45)], -0.35)
    patina(MC, -10.9, -6.75, 9.86, 10.31, -0.053, 7, 0.22)
    box(NS, -11.2, -6.6, 9.4, 10.28, -0.66, -0.60)
    x0, x1, d0, d1 = -11.92, -10.98, -1.22, 0.02
    lastra(PA, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)][::-1], 9.4, 10.40)
    corsa(CO, [(x1, d0), (x0, d0), (x0, d1), (x1, d1), (x1, d0)][::-1], [(0.0, 10.32), (0.04, 10.36), (0.04, 10.46), (0.0, 10.48)], -0.1)
    prof = [(10.46, 0.0), (10.62, 0.05), (10.80, 0.13), (11.02, 0.165), (11.26, 0.17)]
    v = []
    for z, e in prof:
        v += [kit.P(a, z, b) for a, b in ((x0 + e, d1 - e * 0.4), (x1 - e, d1 - e * 0.4), (x1 - e, d0 + e * 0.8), (x0 + e, d0 + e * 0.8))]
    n = len(prof)
    kit.add(PA, v, [[0, 3, 2, 1], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]] + [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)])
    box(CO, x0 + 0.12, x1 - 0.12, 11.25, 11.37, d0 + 0.09, d1 - 0.02)


# ---- fianco nord: navatella ---------------------------------------------------------------------------------------------------------------------
PD = -8.40                                                 # asse del portale laterale
SP = 0.84                                                  # sua soglia


def navatella_nord():
    with nord(-AX, T0, 0.0) as u:
        porta = rett(u(PD) - 0.90, u(PD) + 0.90, SP, 4.25)
        solido(NC, rett(u(T0) - 0.3, u(-0.4), FONDO, 9.20), [(porta, None)], -0.75, 0.0)
        # lesene basse, zoccolo, coronamento
        for a, b in ((-17.60, -16.55), (-12.40, -11.35), (-6.45, -5.40)):
            box(NC, u(a), u(b), FONDO, 9.0, -0.1, 0.12)
        corsa(NC, [(u(T0), 0.0), (u(PD) - 1.36, 0.0)], [(0.10, FONDO), (0.10, 1.50), (0.07, 1.56), (0.07, 1.62), (0.0, 1.66)], -0.1)
        corsa(NC, [(u(PD) + 1.36, 0.0), (u(-1.1), 0.0)], [(0.10, FONDO), (0.10, 1.50), (0.07, 1.56), (0.07, 1.62), (0.0, 1.66)], -0.1)
        corsa(CO, [(u(T0), 0.0), (u(-1.1), 0.0)], [(0.0, 9.10), (0.05, 9.14), (0.09, 9.18), (0.09, 9.26), (0.0, 9.30)], -0.4)
        for d in (-16.2, -3.3):                             # doccioni
            box(CO, u(d) - 0.09, u(d) + 0.09, 8.56, 8.72, -0.1, 0.80)
        # riquadro intonacato, dove c'era un'apertura
        box(IT, u(-14.85), u(-12.45), 1.98, 4.38, -0.1, 0.035)
        anello(IT, rett(u(-14.45), u(-12.60), 2.10, 4.05), rett(u(-14.50), u(-12.55), 2.05, 4.10), [(0, 0.03), (0, 0.045), (1, 0.045), (1, 0.03)])
        # cantonale verso la facciata
        box(PI, u(-1.15), u(0.0), FONDO, 8.0, -0.3, 0.17)
        box(PI, u(-0.98), u(-0.16), FONDO, 8.0, -0.3, 0.235)
        capitello(u(-1.15), u(0.02), 0.17)
        capitello(u(-0.98), u(-0.16), 0.235)
        corsa(ZO, [(u(-1.15), 0.0), (u(-1.15), 0.235), (u(0.10), 0.235)], [(0.09, FONDO), (0.09, 1.16), (0.07, 1.22), (0.05, 1.30), (0.05, 1.40), (0.0, 1.44)], -0.12)
        portale_laterale(u(PD))
        tromba(u(PD) - 1.75, 5.25, 0.0, 0.35)
        for d, z0, w, s in ((-18.9, 5.6, 0.5, 1), (-14.4, 6.3, 0.4, 2), (-10.4, 6.4, 0.42, 3), (-4.4, 6.2, 0.45, 4)):
            striscia(MC, u(d), z0, 9.1, w, random.Random(20 + s), 0.010)
    box(TR, -AX + 0.5, -NX + 0.2, 8.5, 8.82, T0 - 0.1, -0.5)
    # scalini e rampa davanti al portale
    x = -AX
    for k in range(3):
        o = 0.32 * (2 - k)
        lastra(PV, [(x + 0.2, PD - 1.35), (x + 0.2, PD + 1.30 + o), (x - 1.10 - o, PD + 1.30 + o), (x - 1.10 - o, PD - 1.35)][::-1], FONDO + 0.5, 0.42 + 0.20 * k)
    v = [kit.P(a, z, d) for a in (x + 0.1, x - 1.10) for d, z in ((PD - 1.33, FONDO + 0.5), (PD - 1.33, 0.815), (-14.4, 0.30), (-14.4, FONDO + 0.5))]
    kit.add(PV, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def portale_laterale(c):
    v = rett(c - 0.90, c + 0.90, SP - 0.02, 4.25)
    anello(CO, v, rett(c - 1.22, c + 1.22, SP - 0.03, 4.58), [(0, -0.40), (0, 0.04), (0.15, 0.09), (0.50, 0.09), (0.58, 0.13), (0.85, 0.15), (1, 0.10), (1, -0.05)])
    e = -0.26
    box(LG, c - 0.90, c + 0.90, SP, 4.25, e - 0.08, e)
    box(BU, c - 0.01, c + 0.01, SP, 4.24, e, e + 0.006)
    for s in LAT:
        for z0, z1 in ((SP + 0.10, 1.75), (1.85, 2.95), (3.05, 4.15)):
            anello(LG, rett(*sorted((c + s * 0.16, c + s * 0.76)), z0 + 0.06, z1 - 0.06), rett(*sorted((c + s * 0.09, c + s * 0.83)), z0, z1), [(0, e - 0.01), (0, e + 0.015), (0.5, e + 0.045), (1, e + 0.02), (1, e - 0.01)])
    box(CO, c - 1.26, c + 1.26, 4.58, 5.14, -0.05, 0.10)
    anello(CO, rett(c - 1.06, c + 1.06, 4.72, 5.02), rett(c - 1.12, c + 1.12, 4.66, 5.08), [(0, 0.09), (0, 0.125), (1, 0.125), (1, 0.09)])
    for s in LAT:                                           # mensole a voluta ai lati
        a = c + s * 1.42
        prisma(CO, [(a - 0.13, 3.55), (a + 0.13, 3.55), (a + 0.13, 5.14), (a - 0.13, 5.14)], -0.05, 0.06)
        chiocciola(CO, a, 4.98, 0.13, 0.02, 0.24, s, 1.4, 0.36)
        nastro(CO, curva([(a + s * p, z) for p, z in ((0.09, 4.92), (0.07, 4.62), (0.0, 4.30), (-0.03, 3.98))], 3), 0.09, 0.02, 0.17)
        chiocciola(CO, a - s * 0.02, 3.86, 0.085, 0.02, 0.14, -s, 1.3, 0.36)
        foglia(CO, a, 3.66, 0.14, math.pi, 0.02, 0.09)
    pl = [(c - 1.60, 0.0), (c - 1.60, 0.14), (c + 1.60, 0.14), (c + 1.60, 0.0)]
    box(CO, c - 1.60, c + 1.60, 5.12, 5.62, -0.05, 0.14)
    corsa(CO, pl, [(0.0, 5.12), (0.04, 5.15), (0.04, 5.21), (0.06, 5.23), (0.06, 5.34), (0.20, 5.37), (0.26, 5.40), (0.26, 5.50), (0.32, 5.58), (0.35, 5.60), (0.35, 5.66), (0.0, 5.71)], -0.12)
    corsa(LI, pl, [(0.335, 5.655), (0.335, 5.675), (0.0, 5.735)], -0.1)
    for k in range(26):
        x = c - 1.56 + 3.12 * (k + 0.5) / 26
        box(CO, x - 0.035, x + 0.035, 5.235, 5.335, 0.10, 0.28)


# ---- navata: finestroni e contrafforti ----------------------------------------------------------------------------------------------------------------
BA = (-1.55, -6.50, -11.50, -16.50)                        # assi dei contrafforti
FI = (-4.02, -9.00, -14.00)                                # e delle finestre


def navata():
    for s in LAT:
        with (nord if s < 0 else sud)(s * NX, T0, -0.5) as u:
            vani = [(arco_vano(u(d), 11.35, 13.28, 0.86), u(d)) for d in FI]
            a, b = sorted((u(T0 - 0.2), u(-0.5)))
            solido(NS if s < 0 else MR, rett(a, b, 8.6, 15.32), [(v, None) for v, _ in vani], -0.80, 0.0)
            for v, c in vani:
                finestrone(NS, v, c, 11.35, 13.28, 0.86, 0.66, 6, 9, 0.80, 0.12)
            corsa(CO if s > 0 else LI, [(a, 0.0), (b, 0.0)], [(0.0, 15.24), (0.04, 15.28), (0.04, 15.38), (0.0, 15.41)], -0.35)
            if s < 0:                                       # muro nord nero di licheni, coi segni dell'acqua
                for k, (d, z0, w) in enumerate(((-3.0, 11.2, 0.5), (-5.6, 10.4, 0.7), (-7.6, 11.0, 0.5), (-10.4, 10.2, 0.6), (-12.7, 11.4, 0.5), (-15.3, 10.6, 0.6))):
                    striscia(MD, u(d), z0, 15.2, w, random.Random(40 + k), 0.010)
        for d in BA[1:] if s < 0 else BA:
            x0, x1 = sorted((s * (NX - 0.2), s * (NX + 0.95)))
            contrafforte(s, d, 0.50)
    prisma(TR, [(-NX + 0.35, 15.05), (NX - 0.35, 15.05), (NX - 0.35, 15.16), (0, 15.34), (-NX + 0.35, 15.16)], T0 - 0.2, -0.6)
    box(CO, -NX + 0.35, NX - 0.35, 15.1, 15.40, -10.37, -10.23)


def contrafforte(s, d, w):
    """sperone pieno alto quanto il muro: testa scura a nord, fianchi più chiari."""
    x0, x1 = s * (NX - 0.1), s * (NX + 0.93)
    a, b = sorted((x0, x1))
    lastra(ES, [(a, d - w), (b, d - w), (b, d + w), (a, d + w)][::-1], 8.6, 15.36)
    with (nord if s < 0 else sud)(x1, d - w, d + w) as u:
        q0, q1 = sorted((u(d - w), u(d + w)))
        box(NS if s < 0 else MR, q0, q1, 8.6, 15.30, -0.04, 0.012)
    lastra(LI, [(a, d - w - 0.03), (b + 0.03 * (s > 0), d - w - 0.03), (b + 0.03 * (s > 0), d + w + 0.03), (a - 0.03 * (s < 0), d + w + 0.03)][::-1], 15.34, 15.43)


# ---- transetto nord e campanile -------------------------------------------------------------------------------------------------------------------------
def transetto_nord():
    with nord(-TX, C0, T0) as u:
        fc = -26.90
        v = arco_vano(u(fc), 10.62, 13.22, 1.08, 14)
        solido(NS, rett(u(C1), u(T0), FONDO, 15.30), [(v, None)], -0.90, 0.0)
        box(NS, u(C0), u(C1) + 0.1, FONDO, 15.30, -0.6, 0.0)
        finestrone(NS, v, u(fc), 10.62, 13.22, 1.08, 0.72, 6, 11, 0.80, 0.10)
        # lesene: spigolo est, campanile, spigolo ovest
        lz = ((C0, -33.67), (-31.62, -30.78), (-21.52, T0))
        for a, b in lz:
            box(NS, u(a), u(b), FONDO, 15.1, -0.2, 0.14)
        # sotto la fascia dei cocci il muro è appena più grosso
        for a, b in ((-33.67, -31.62), (-30.78, -21.52)):
            box(NL, u(a), u(b), FONDO, 8.80, -0.2, 0.085)
            corsa(CU, [(u(a), 0.0), (u(b), 0.0)], [(0.085, 8.78), (0.115, 8.80), (0.115, 8.84), (0.0, 8.97)], -0.1)
        pz = [(u(C0), -0.5), (u(C0), 0.14), (u(T0), 0.14), (u(T0), -0.9)]
        corsa(NS, pz, [(0.28, FONDO), (0.28, 1.18), (0.24, 1.30), (0.12, 1.42), (0.12, 1.74), (0.17, 1.80), (0.17, 1.90), (0.0, 1.98)], -0.2)
        corsa(LI, pz, [(0.16, 1.895), (0.16, 1.915), (0.0, 2.0)], -0.1)
        # coronamento, doccioni
        corsa(CO, [(u(-30.5), 0.14), (u(T0), 0.14), (u(T0), -0.9)], [(-0.14, 15.05), (0.02, 15.10), (0.04, 15.16), (0.10, 15.22), (0.10, 15.32), (0.0, 15.36)], -0.5)
        for d in (-28.35, -23.9, -20.95):
            box(LI, u(d) - 0.10, u(d) + 0.10, 14.52, 14.68, -0.1, 0.85)
        # stemma tondo a raggi
        rosone(u(-32.65), 13.0, 0.75)
        edicola(u(-26.85))
        for k, (d, z0, z1, w) in enumerate(((-29.6, 9.4, 14.9, 0.9), (-24.8, 10.2, 14.9, 0.8), (-22.6, 9.8, 14.9, 0.7), (-32.0, 9.6, 12.1, 0.5), (-28.9, 5.6, 8.7, 0.7), (-25.2, 4.8, 8.7, 0.9), (-22.9, 5.4, 8.7, 0.8), (-33.2, 5.0, 8.7, 0.6))):
            striscia(MD, u(d), z0, z1, w, random.Random(60 + k), 0.012 if z1 > 9 else 0.097)
    # corpo del transetto e fianchi
    lastra(ES, [(-TX + 0.88, T0 - 0.02), (-NX + 0.3, T0 - 0.02), (-NX + 0.3, T1), (CX1 - 0.1, T1), (CX1 - 0.1, C1 - 0.2), (-TX + 0.88, C1 - 0.2)], FONDO, 14.98)
    for a, b in ((T0 - 0.62, T0 - 0.02), (T1, T1 + 0.6)):
        box(ES, -TX + 0.8, -NX + 0.3, 14.9, 15.28, a, b)
    box(TR, -TX + 0.8, -NX + 0.2, 15.0, 15.12, T1 + 0.4, T0 - 0.5)
    corsa(CO, [(-TX + 0.9, T0), (-NX - 0.02, T0)], [(0.0, 15.20), (0.04, 15.24), (0.04, 15.34), (0.0, 15.37)], -0.4)
    corsa(CO, [(CX1 + 0.05, T1), (-NX + 0.1, T1)][::-1], [(0.0, 15.20), (0.04, 15.24), (0.04, 15.34), (0.0, 15.37)], -0.4)
    # pilastro in piedi sul terrazzo
    lastra(ES, [(-10.6, -21.55), (-9.5, -21.55), (-9.5, -20.75), (-10.6, -20.75)][::-1], 15.0, 17.9)
    lastra(LI, [(-10.65, -21.6), (-9.45, -21.6), (-9.45, -20.7), (-10.65, -20.7)][::-1], 17.88, 18.0)


def rosone(c, z, r):
    """medaglione a raggiera scolpito."""
    anello(NS, tondo(c, z, r * 0.80, 28), tondo(c, z, r, 28), [(0, 0.0), (0, 0.05), (0.3, 0.11), (0.7, 0.11), (1, 0.05), (1, 0.0)])
    n = 22
    for k in range(n):
        t = 2 * math.pi * k / n
        a, b = r * 0.24, r * (0.74 if k % 2 == 0 else 0.62)
        nastro(NS, [(c + a * math.cos(t), z + a * math.sin(t)), (c + (a + b) / 2 * math.cos(t + 0.06), z + (a + b) / 2 * math.sin(t + 0.06)), (c + b * math.cos(t), z + b * math.sin(t))], [0.07 * r, 0.12 * r, 0.05 * r], 0.0, 0.055)
    ball(NS, c, z, 0.02, r * 0.20, 10)


def edicola(c):
    """lapide sul muro del transetto: targa con cornicetta e sopra un'erma nella nicchia."""
    box(CO, c - 0.44, c + 0.44, 4.26, 4.78, 0.05, 0.14)
    anello(CO, rett(c - 0.35, c + 0.35, 4.33, 4.71), rett(c - 0.44, c + 0.44, 4.26, 4.78), [(0, 0.12), (0, 0.17), (1, 0.18), (1, 0.12)])
    corsa(CO, [(c - 0.46, 0.08), (c - 0.46, 0.16), (c + 0.46, 0.16), (c + 0.46, 0.08)], [(0.0, 4.77), (0.04, 4.80), (0.04, 4.86), (0.0, 4.88)], -0.1)
    corsa(CO, [(c - 0.42, 0.08), (c - 0.42, 0.14), (c + 0.42, 0.14), (c + 0.42, 0.08)], [(0.0, 4.14), (0.04, 4.18), (0.04, 4.25), (0.0, 4.27)], -0.1)
    v = arco_vano(c, 4.87, 5.45, 0.17, 8)
    anello(CO, v, arco_vano(c, 4.86, 5.45, 0.25, 8), [(0, 0.07), (0, 0.16), (1, 0.16), (1, 0.07)])
    posa(CO, scultura.santi()["orante"], c, 4.88, 0.10, 0.70 / 1.72)
    ball(LI, c, 5.72, 0.12, 0.07, 6)


def campanile():
    x0, x1, d0, d1 = CX0, CX1, C0, C1
    m = lambda e: [(x1 - e, d1 - e), (x0 + e, d1 - e), (x0 + e, d0 + e), (x1 - e, d0 + e)]          # giro completo, da ovest a nord a est a sud
    chiuso = lambda e: m(e) + [m(e)[0], (m(e)[1][0] + 1.0, m(e)[1][1])]
    lastra(ES, m(0.02), FONDO, 15.44)
    lastra(PA, m(0.12), 15.3, 16.62)
    lastra(PA, m(0.60), 21.55, 21.70)
    # prima cornice, dado coi medaglioni, seconda cornice
    corsa(CO, chiuso(0.0)[::-1], [(0.0, 15.02), (0.05, 15.06), (0.08, 15.14), (0.20, 15.20), (0.26, 15.24), (0.26, 15.34), (0.0, 15.42)], -0.3)
    corsa(LI, chiuso(0.0)[::-1], [(0.245, 15.335), (0.245, 15.355), (0.0, 15.44)], -0.2)
    corsa(CO, chiuso(0.06)[::-1], [(0.0, 16.22), (0.05, 16.26), (0.09, 16.34), (0.20, 16.40), (0.27, 16.45), (0.27, 16.56), (0.0, 16.66)], -0.3)
    corsa(LI, chiuso(0.06)[::-1], [(0.255, 16.555), (0.255, 16.575), (0.0, 16.68)], -0.2)
    # cella
    q = m(0.10)
    for i in range(4):
        with faccia(q[(i + 1) % 4], q[i]) as w:
            muro = ES
            z = 0.0
            for a in (-w + 0.02, w - 0.62):
                box(PA, a, a + 0.60, 15.40, 16.30, -0.2, 0.05)
                anello(PA, rett(a + 0.68 if a < 0 else a - 0.50, a + 1.10 if a < 0 else a - 0.08, 15.62, 16.08), rett(a + 0.64 if a < 0 else a - 0.54, a + 1.14 if a < 0 else a - 0.04, 15.58, 16.12), [(0, 0.0), (0, 0.03), (1, 0.03), (1, 0.0)])
            anello(CO, tondo(z, 15.84, 0.33, 24), tondo(z, 15.84, 0.48, 24), [(0, 0.0), (0, 0.07), (0.5, 0.11), (1, 0.07), (1, 0.0)])
            solido(CO, tondo(z, 15.84, 0.34, 20), [], -0.05, 0.03)
            box(CO, z - 0.025, z + 0.025, 15.62, 16.08, 0.0, 0.07)
            box(CO, z - 0.13, z + 0.13, 15.90, 15.95, 0.0, 0.07)
            cella(w, muro)
    # trabeazione e cornicione
    corsa(CO, chiuso(0.02)[::-1], [(0.0, 21.72), (0.04, 21.75), (0.04, 21.92), (0.07, 21.95), (0.07, 22.05), (0.0, 22.08)], -0.35)
    corsa(CO, chiuso(0.02)[::-1], [(0.0, 22.0), (0.0, 22.34), (0.06, 22.40), (0.10, 22.52), (0.18, 22.56), (0.22, 22.60), (0.22, 22.74), (0.26, 22.78), (0.31, 22.88), (0.31, 22.95), (0.0, 23.0)], -0.35)
    corsa(LI, chiuso(0.02)[::-1], [(0.295, 22.945), (0.295, 22.965), (0.0, 23.04)], -0.3)
    c = [(p + q_) / 2 for p, q_ in ((x0, x1), (d0, d1))]
    v = [kit.P(a, 22.97, b) for a, b in m(-0.18)] + [kit.P(c[0], 23.45, c[1])]
    kit.add(TR, v, [[(i + 1) % 4, i, 4] for i in range(4)])
    # castello delle campane: due nel vano, coi ceppi di ferro
    for dx, dd, k in ((-0.95, 0.0, 1.0), (0.55, -0.95, 0.80), (0.55, 0.95, 0.72)):
        campana(c[0] + dx, c[1] + dd, 18.72, k)


def cella(w, muro):
    """un lato della cella campanaria: pilastri a due risalti, arco, parapetto rotto."""
    r, zi = 0.66, 20.78
    v = arco_vano(0.0, 16.6, zi, r, 14)
    solido(PA, rett(-w, w, 16.6, 22.1), [(v, None)], -0.62, -0.06)
    for s in LAT:
        box(muro, *sorted((s * w, s * (w - 0.58))), 16.6, 21.75, -0.3, 0.03)
        box(muro, *sorted((s * (w - 0.10), s * (w - 0.48))), 16.6, 21.6, -0.3, 0.10)
        a, b = sorted((s * w, s * (w - 0.58)))
        corsa(CO, [(a, -0.1), (a, 0.10), (b, 0.10), (b, -0.1)], [(0.0, 21.30), (0.03, 21.33), (0.03, 21.38), (0.0, 21.40), (0.0, 21.52), (0.06, 21.60), (0.09, 21.64), (0.09, 21.73), (0.0, 21.75)], -0.12)
        a, b = sorted((s * r, s * (r + 0.20)))
        corsa(CO, [(a, -0.12), (a, -0.02), (b, -0.02), (b, -0.06)], [(0.0, 20.60), (0.03, 20.64), (0.03, 20.72), (0.05, 20.75), (0.0, 20.78)], -0.06)
    n = 14
    for k in range(n):                                     # ghiera dell'arco
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        prisma(CO, [(a * math.cos(t), zi + a * math.sin(t)) for a, t in ((r, t0), (r + 0.20, t0), (r + 0.20, t1), (r, t1))], -0.12, 0.0)
    solido(IT, [(-r - 0.02, 16.6), (-0.10, 16.6), (-0.10, 17.62), (-r - 0.02, 17.80)], [], -0.42, -0.12)
    solido(IT, [(-0.10, 16.6), (r + 0.02, 16.6), (r + 0.02, 17.34), (0.22, 17.40), (-0.10, 17.30)], [], -0.42, -0.12)


def campana(x, d, z, k):
    lathe(BZ, x, d, z, [(0.0, 0.52 * k), (0.06, 0.53 * k), (0.16, 0.44 * k), (0.50, 0.34 * k), (0.78, 0.31 * k), (0.90, 0.22 * k), (0.97, 0.05)], seg=16)
    lathe(FE, x, d, z - 0.18, [(0.0, 0.04), (0.08, 0.075), (0.16, 0.03)], seg=6)
    box(FE, x - 0.09, x + 0.09, z + 0.92, z + 1.30, d - 0.40 * k, d + 0.40 * k)
    for e in LAT:                                          # ruota e bracci del motore
        tube(FE, (x + e * 0.36 * k, z + 1.18, d), (x + e * 0.62 * k, z + 0.55, d), 0.022, seg=5)
        tube(FE, (x + e * 0.62 * k, z + 0.55, d), (x + e * 0.56 * k, z - 0.05, d), 0.022, seg=5)
    tube(FE, (x - 0.8, z + 1.22, d), (x + 0.8, z + 1.22, d), 0.035, seg=5)


# ---- sacrestia nord, coro, abside --------------------------------------------------------------------------------------------------------------------------
ABS = [(-5.30, -38.30), (-4.55, -40.95), (-1.60, -43.10), (2.40, -43.20), (5.15, -41.00), (6.00, -38.30)]
S0, S1, SX = -38.75, C0, -10.30


def retro():
    # sacrestia nord
    with nord(SX, S0, S1 + 0.3) as u:
        c = u(-35.72)
        v = arco_vano(c, 5.62, 7.05, 0.82, 12)
        solido(NS, rett(u(S0), u(S1 + 0.3), FONDO, 8.75), [(v, None)], -0.70, 0.0)
        box(NS, u(S0), u(-36.95), FONDO, 8.75, -0.2, 0.12)
        # finestra col telaio d'intonaco a gradoni
        anello(IT, [(c + (x - c) * 0.86, 5.72 + (z - 5.62) * 0.90) for x, z in v], v, [(0, -0.36), (0, -0.28), (1, -0.02), (1, -0.36)])
        solido(IT, arco_vano(c, 5.66, 6.98, 0.72, 12), [], -0.36, -0.29)
        for k, zt in enumerate((6.62, 6.90, 7.42, 7.62, 7.42, 6.90, 6.62)):
            x = c + 0.195 * (k - 3)
            n = round((zt - 5.76) / 0.215)
            for j in range(n):
                box(BU, x - 0.075, x + 0.075, 5.80 + 0.215 * j, 5.955 + 0.215 * j, -0.30, -0.280)
        corsa(NS, [(u(S0), -0.6), (u(S0), 0.12), (u(-36.95), 0.12), (u(-36.95), 0.0), (u(S1), 0.0)], [(0.10, FONDO), (0.10, 1.70), (0.06, 1.78), (0.0, 1.84)], -0.1)
        corsa(LI, [(u(S0) - 0.0, -0.6), (u(S0), 0.12), (u(S1), 0.12)], [(-0.12, 8.66), (0.03, 8.70), (0.03, 8.82), (-0.10, 8.86)], -0.3)
        striscia(MD, u(-37.8), 4.6, 8.7, 0.8, random.Random(81), 0.13)
    lastra(ES, [(SX + 0.68, S0), (SX + 0.68, S1), (-5.0, S1), (-5.0, S0)], FONDO, 8.72)
    corsa(CO, [(-5.2, S0), (SX, S0)], [(0.0, 8.62), (0.03, 8.66), (0.03, 8.80), (0.0, 8.84)], -0.3)
    corsa(ES, [(-5.2, S0), (SX, S0)], [(0.10, FONDO), (0.10, 1.70), (0.06, 1.78), (0.0, 1.84)], -0.1)
    box(TR, SX + 0.3, -5.2, 8.55, 8.70, S0 + 0.3, S1)
    # coro: finestra a nord e a sud, speroni agli spigoli dell'abside
    for s, x in ((-1, -5.30), (1, 6.00)):
        with (nord if s < 0 else sud)(x, -38.3, T1) as u:
            c = u(-35.20)
            v = arco_vano(c, 10.25, 12.90, 0.82, 12)
            a, b = sorted((u(-38.3), u(T1 + 0.2)))
            solido(NS if s < 0 else MR, rett(a, b, 8.4, 14.55), [(v, None)], -0.80, 0.0)
            finestrone(NS, v, c, 10.25, 12.90, 0.82, 0.62, 6, 11, 0.82, 0.10)
            corsa(LI, [(a, 0.0), (b, 0.0)], [(0.0, 14.46), (0.04, 14.50), (0.04, 14.62), (0.0, 14.65)], -0.35)
        a, b = sorted((x - s * 0.2, x + s * 1.05))
        lastra(ES, [(a, -38.10), (b, -38.10), (b, -36.75), (a, -36.75)][::-1], FONDO, 14.66)
        with (nord if s < 0 else sud)(x + s * 1.05, -38.10, -36.75) as u:
            box(NS if s < 0 else MR, *sorted((u(-38.10), u(-36.75))), 8.6, 14.64, -0.04, 0.012)
        lastra(LI, [(a - 0.03, -38.13), (b + 0.03, -38.13), (b + 0.03, -36.72), (a - 0.03, -36.72)][::-1], 14.64, 14.75)
    abside()
    # scaletta di ferro col guardacorpo, fra coro e campanile
    x, d = -5.42, -33.35
    for e in LAT:
        tube(FE, (x, 8.9, d + e * 0.22), (x, 15.75, d + e * 0.22), 0.022, seg=5)
    for k in range(22):
        tube(FE, (x, 9.1 + 0.30 * k, d - 0.22), (x, 9.1 + 0.30 * k, d + 0.22), 0.013, seg=4)
    for k in range(7):
        z = 11.2 + 0.75 * k
        p = [(x - 0.70 * math.sin(t), z, d + 0.36 * math.cos(t)) for t in (math.pi * j / 6 for j in range(7))]
        for a, b in zip(p, p[1:]):
            tube(FE, a, b, 0.014, seg=4)
    for j in (1, 2, 3, 4, 5):
        t = math.pi * j / 6
        tube(FE, (x - 0.70 * math.sin(t), 11.2, d + 0.36 * math.cos(t)), (x - 0.70 * math.sin(t), 15.7, d + 0.36 * math.cos(t)), 0.012, seg=4)


def abside():
    n = len(ABS)
    for i in range(n - 1):                                 # da nord a sud, girando dietro
        p, q = ABS[i + 1], ABS[i]
        with faccia(p, q) as w:
            muro = (NS, NS, ES, ES, MR)[i]
            fori = []
            if i in (0, 4):
                c = -0.10 if i == 0 else 0.10
                v = arco_vano(c, 5.55, 7.55, 0.92, 12)
                fori = [(v, None)]
            solido(muro, rett(-w - 0.02, w + 0.02, FONDO, 14.50), fori, -0.70, 0.0)
            if fori:                                       # nicchia intonacata con la finestra quadra in fondo
                anello(IT, v, [(x, z) for x, z in arco_vano(c, 5.50, 7.55, 0.97, 12)], [(0, -0.62), (0, 0.0), (1, 0.012), (1, -0.62)])
                solido(IT, v, [(rett(c - 0.68, c + 0.68, 5.72, 7.22), None)], -0.62, -0.50)
                box(VT, c - 0.70, c + 0.70, 5.70, 7.24, -0.62, -0.58)
                for k in range(6):
                    x = c - 0.68 + 1.36 * k / 5
                    box(GR, x - 0.025, x + 0.025, 5.72, 7.22, -0.58, -0.53)
                for k in range(6):
                    z = 5.72 + 1.5 * k / 5
                    box(GR, c - 0.68, c + 0.68, z - 0.025, z + 0.025, -0.58, -0.535)
                corsa(CO, [(c - 1.02, 0.0), (c + 1.02, 0.0)], [(0.0, 5.38), (0.04, 5.42), (0.05, 5.52), (0.0, 5.55)], -0.2)
                if i == 0:
                    striscia(MD, c + 0.3, 1.6, 5.38, 1.5, random.Random(90 + i), 0.010)
            corsa(LI, [(-w, 0.0), (w, 0.0)], [(0.0, 14.40), (0.04, 14.44), (0.04, 14.56), (0.0, 14.60)], -0.35)
            corsa(muro, [(-w - 0.03, 0.0), (w + 0.03, 0.0)], [(0.10, FONDO), (0.10, 1.60), (0.06, 1.68), (0.0, 1.74)], -0.1)
    tetto = [(-5.0, T1 + 0.2)] + [(x * 0.94, d + 0.3) for x, d in ABS] + [(5.7, T1 + 0.2)]
    lastra(TR, tetto[::-1], 14.18, 14.32)


# ---- lato sud e incrocio (stimati) ------------------------------------------------------------------------------------------------------------------------------
def lato_sud():
    # muro rustico a destra della Guglia, col corpo più alto un passo indietro
    rnd = random.Random(12)
    solido(MU, rett(7.10, 12.38, FONDO, 7.12), [], -0.75, -0.02)
    solido(MR, rett(7.10, 12.30, 7.10, 9.16), [], -0.75, 0.0)
    for k in range(9):                                     # morse: le pietre lasciate fuori sullo spigolo
        z = 1.7 + 0.62 * k + rnd.uniform(-0.05, 0.05)
        box(MU, 12.2, 12.38 + rnd.uniform(0.08, 0.20), z, z + 0.30, -0.45, -0.05)
    corsa(LI, [(7.10, 0.0), (12.30, 0.0)], [(0.0, 9.10), (0.03, 9.12), (0.03, 9.20), (0.0, 9.23)], -0.4)
    box(MR, 8.0, 10.55, 9.0, 9.82, -2.9, -1.9)
    box(LI, 7.97, 10.58, 9.80, 9.87, -2.92, -1.87)
    box(MC, 10.62, 11.78, 5.14, 5.64, -0.03, 0.03)          # lapide antica murata
    for k in range(6):
        box(MD, 10.70, 11.70 - rnd.uniform(0, 0.25), 5.55 - 0.07 * k, 5.575 - 0.07 * k, 0.02, 0.034)
    prisma(MD, [(7.35, 4.98), (9.0, 4.95), (10.55, 5.04), (10.55, 5.10), (9.0, 5.03), (7.35, 5.05)], -0.04, 0.03)
    for x, z0, z1, w, s in ((8.0, 5.3, 7.0, 0.5, 1), (9.5, 3.0, 4.9, 0.6, 2), (11.5, 2.4, 5.1, 0.7, 3)):
        striscia(MC, x, z0, z1, w, random.Random(100 + s), -0.008)
    # navatella e transetto sud
    box(MR, NX, 12.36, FONDO, 9.05, T0, -0.6)
    box(TR, NX + 0.2, 12.0, 8.95, 9.10, T0, -0.7)
    corsa(CO, [(12.36, -0.7), (12.36, T0)], [(0.0, 9.0), (0.04, 9.03), (0.04, 9.14), (0.0, 9.17)], -0.35)
    with sud(14.75, T1, -21.2) as u:
        v = arco_vano(u(-26.2), 10.62, 13.22, 1.08, 14)
        solido(MR, rett(u(-21.2), u(T1), FONDO, 15.30), [(v, None)], -0.90, 0.0)
        finestrone(MR, v, u(-26.2), 10.62, 13.22, 1.08, 0.72, 6, 11, 0.80, 0.10)
        for a, b in ((-22.1, -21.2), (T1, -30.3)):
            box(MR, *sorted((u(a), u(b))), FONDO, 15.1, -0.2, 0.14)
        corsa(CO, [(u(-21.2), -0.9), (u(-21.2), 0.14), (u(T1), 0.14), (u(T1), -0.9)], [(-0.14, 15.05), (0.02, 15.10), (0.04, 15.16), (0.10, 15.22), (0.10, 15.32), (0.0, 15.36)], -0.5)
    lastra(MR, [(NX - 0.3, -21.2), (13.87, -21.2), (13.87, T1), (NX - 0.3, T1)], FONDO, 14.98)
    for a, b in ((-22.0, -21.2), (T1, T1 + 0.6)):
        box(MR, NX, 14.0, 14.9, 15.28, a, b)
    box(TR, NX, 14.0, 15.0, 15.12, T1 + 0.4, -21.6)
    corsa(CO, [(NX, -21.2), (14.0, -21.2)], [(0.0, 15.20), (0.04, 15.24), (0.04, 15.34), (0.0, 15.37)], -0.4)
    corsa(CO, [(NX, T1), (14.0, T1)][::-1], [(0.0, 15.20), (0.04, 15.24), (0.04, 15.34), (0.0, 15.37)], -0.4)
    # incrocio: solaio appena bombato, con le pezze di calce
    box(ES, -NX, NX, 8.6, 15.24, T1, T0 + 0.1)
    v = [kit.P(a, 15.22, b) for a, b in ((-NX + 0.2, T0 - 0.2), (NX - 0.2, T0 - 0.2), (NX - 0.2, T1 + 0.2), (-NX + 0.2, T1 + 0.2))] + [kit.P(0, 15.75, (T0 + T1) / 2)]
    kit.add(TR, v, [[i, (i + 1) % 4, 4] for i in range(4)])
    for a in (-NX, NX):
        for b in (T0, T1):
            lastra(ES, [(a - 0.55, b - 0.55), (a + 0.55, b - 0.55), (a + 0.55, b + 0.55), (a - 0.55, b + 0.55)][::-1], 14.6, 15.95)
            lastra(LI, [(a - 0.6, b - 0.6), (a + 0.6, b - 0.6), (a + 0.6, b + 0.6), (a - 0.6, b + 0.6)][::-1], 15.93, 16.03)
    # sacrestia sud, cappellone, locali verso la strada
    corpo(MR, [(6.0, T1 + 0.2), (12.2, T1 + 0.2), (12.2, -38.45), (6.0, -38.45)], 8.80)
    corpo(MR, [(12.3, -3.90), (18.60, -3.90), (18.60, -11.95), (12.3, -11.95)], 9.30)
    corpo(MR, [(18.5, -7.20), (21.0, -7.20), (21.0, -11.70), (18.5, -11.70)], 6.0)
    corpo(MR, [(12.3, -11.90), (20.0, -11.90), (20.0, -20.0), (19.35, -20.0), (19.35, -29.2), (14.6, -29.2), (14.6, -21.0), (12.3, -21.0)], 7.5)
    with sud(18.60, -7.20, -3.90) as u:
        finestra_piccola(u(-5.5), 5.2, 0.9, 1.5)
    with sud(20.0, -20.0, -11.9) as u:
        for d in (-13.9, -17.6):
            finestra_piccola(u(d), 3.6, 0.9, 1.4)
    with sud(19.35, -29.2, -20.0) as u:
        for d in (-22.6, -26.4):
            finestra_piccola(u(d), 3.6, 0.9, 1.4)
        porta_piccola(u(-28.2), 1.0, 2.35)
    with faccia((12.2, -38.45), (6.0, -38.45)):
        finestra_piccola(0.0, 5.2, 0.9, 1.4)


def corpo(mat, pianta, h):
    """volume col tetto piano e il cordolo; pianta in senso orario vista dall'alto (d verso chi guarda in basso)."""
    lastra(mat, pianta, FONDO, h - 0.08)
    cx, cd = sum(p[0] for p in pianta) / len(pianta), sum(p[1] for p in pianta) / len(pianta)
    corsa(CO, pianta + pianta[:2], [(0.0, h - 0.16), (0.04, h - 0.13), (0.04, h - 0.02), (0.0, h + 0.01)], -0.35)
    lastra(TR, [(x + (0.3 if x < cx else -0.3), d + (0.3 if d < cd else -0.3)) for x, d in pianta], h - 0.2, h - 0.055)


def finestra_piccola(c, z, l, h):
    v = rett(c - l / 2, c + l / 2, z, z + h)
    anello(IT, v, rett(c - l / 2 - 0.14, c + l / 2 + 0.14, z - 0.14, z + h + 0.14), [(0, -0.02), (0, 0.045), (1, 0.045), (1, -0.02)])
    box(VT, c - l / 2, c + l / 2, z, z + h, -0.03, 0.012)
    for k in range(1, 4):
        box(FE, c - l / 2 + l * k / 4 - 0.012, c - l / 2 + l * k / 4 + 0.012, z, z + h, 0.0, 0.035)
    for k in range(1, 5):
        box(FE, c - l / 2, c + l / 2, z + h * k / 5 - 0.012, z + h * k / 5 + 0.012, 0.0, 0.035)


def porta_piccola(c, l, h):
    v = rett(c - l / 2, c + l / 2, 0.3, 0.3 + h)
    anello(IT, v, rett(c - l / 2 - 0.16, c + l / 2 + 0.16, 0.28, 0.3 + h + 0.18), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
    box(LG, c - l / 2, c + l / 2, 0.3, 0.3 + h, -0.03, 0.015)
    box(BU, c - 0.008, c + 0.008, 0.3, 0.3 + h, 0.0, 0.022)


# ---- lontananza, collisioni ------------------------------------------------------------------------------------------------------------------------
def da_lontano():
    """sagome semplici che si vedono solo nella versione da lontano, dove i pezzi piccoli sono stati tolti."""
    def griglia(c, z0, zi, r, prof, nx, nz):
        for k in range(1, nx):
            x = c - r + 2 * r * k / nx
            lontana(GR, rett(x - 0.045, x + 0.045, z0, zi + math.sqrt(max(0.0, r * r - (x - c) ** 2)) * 0.95), -prof, -prof + 0.08, False)
        for k in range(1, nz):
            z = z0 + (zi + r * 0.8 - z0) * k / nz
            h = r if z < zi else math.sqrt(max(0.0, r * r - (z - zi) ** 2))
            lontana(GR, rett(c - h, c + h, z - 0.045, z + 0.045), -prof, -prof + 0.085, False)
    griglia(0.0, 11.05, 13.33, 0.80, 0.60, 4, 5)
    with nord(-NX, T0, -0.5) as u:
        for d in FI:
            griglia(u(d), 11.5, 13.2, 0.68, 0.63, 4, 5)
    with nord(-TX, C0, T0) as u:
        griglia(u(-26.90), 10.75, 13.2, 0.86, 0.70, 4, 5)
    with nord(SX, S0, S1 + 0.3) as u:
        c = u(-35.72)
        for k in range(-1, 2):
            lontana(BU, rett(c + 0.38 * k - 0.15, c + 0.38 * k + 0.15, 5.80, 7.35 if k == 0 else 6.85), -0.30, -0.27, False)
    for s, x in ((-1, -5.30), (1, 6.00)):
        with (nord if s < 0 else sud)(x, -38.3, T1) as u:
            griglia(u(-35.20), 10.40, 12.9, 0.67, 0.58, 4, 5)
    with sud(NX, T0, -0.5) as u:
        for d in FI:
            griglia(u(d), 11.5, 13.2, 0.68, 0.63, 4, 5)
    with sud(14.75, T1, -21.2) as u:
        griglia(u(-26.2), 10.75, 13.2, 0.86, 0.70, 4, 5)
    for x in (-0.36, 0.0, 0.36):
        zs = [z for z in (5.44 + 0.04 * i for i in range(45)) if interpola(MIST_D, z) > abs(x)]
        lontana(GR, rett(MC_X + x - 0.045, MC_X + x + 0.045, min(zs), max(zs)), -0.5, -0.44, False)
    for z in (5.80, 6.20, 6.60, 6.95):
        h = interpola(MIST_D, z)
        lontana(GR, rett(MC_X - h, MC_X + h, z - 0.045, z + 0.045), -0.5, -0.435, False)
    for x in TRIG + (-11.50,):
        lontana(MC, rett(x - 0.14, x + 0.14, 8.42, 8.83), 0.0, 0.07, False)


def masse():
    def f():
        box(PI, W0, -5.42, FONDO, 9.6, -0.7, 0.05)
        for a, b in ((-5.42, -1.02), (1.02, W1)):
            box(PI, a, b, FONDO, 9.6, -0.7, F1 + 0.05)
        box(PI, -1.02, 1.02, FONDO, 9.6, -0.7, -0.28)
        box(PA, -6.5, W1 - 1.7, 9.6, 16.4, -0.7, 0.15)
        for a, b in ((T0, PD - 0.90), (PD + 0.90, -0.6)):
            box(NC, -AX, -NX, FONDO, 9.2, a, b)
        box(NC, -AX + 0.28, -NX, FONDO, 9.2, PD - 0.92, PD + 0.92)
        box(NS, -NX - 0.1, NX + 0.1, 8.6, 15.4, T1, -0.6)
        for s in LAT:
            for d in BA:
                box(ES, *sorted((s * NX, s * (NX + 0.93))), 9.0, 15.4, d - 0.5, d + 0.5)
        box(NS, -TX, -NX, FONDO, 15.35, C1, T0)
        box(NS, CX0, CX1, FONDO, 23.0, C0, C1)
        box(ES, CX1, -NX, FONDO, 15.3, T1, C1)
        box(NS, SX, -5.0, FONDO, 8.85, S0, S1)
        lastra(ES, [(-5.3, T1), (6.0, T1), (6.0, -38.3)] + ABS[::-1][1:], FONDO, 14.6)
        for x in (-5.85, 6.55):
            box(ES, x - 0.5, x + 0.5, FONDO, 14.7, -38.10, -36.75)
        box(MR, NX, 12.36, FONDO, 9.2, T0, 0.0)
        box(MR, NX, 14.75, FONDO, 15.35, T1, -21.2)
        box(MR, 6.0, 12.2, FONDO, 8.8, -38.45, T1)
        box(MR, 12.3, 18.6, FONDO, 9.3, -11.95, -3.9)
        box(MR, 18.5, 21.0, FONDO, 6.0, -11.7, -7.2)
        box(MR, 12.3, 20.0, FONDO, 7.5, -20.0, -11.9)
        box(MR, 14.6, 19.35, FONDO, 7.5, -29.2, -20.0)
        # scalini e rampe: piani inclinati, così si sale lisci
        d = F1
        v = [kit.P(x, z, e) for x in (-1.75, 1.62) for e, z in ((d - 0.6, FONDO + 0.4), (d - 0.6, 0.66), (d + 0.30, 0.66), (d + 1.35, 0.02), (d + 1.35, FONDO + 0.4))]
        kit.add(PV, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
        x = -AX
        v = [kit.P(a, z, e) for e in (PD - 1.35, PD + 1.4) for a, z in ((x + 0.3, FONDO + 0.5), (x + 0.3, 0.82), (x - 1.10, 0.82), (x - 1.95, 0.25), (x - 1.95, FONDO + 0.5))]
        kit.add(PV, v, [[4, 3, 2, 1, 0], [5, 6, 7, 8, 9]] + [[5 + i, 5 + (i + 1) % 5, (i + 1) % 5, i] for i in range(5)])
        v = [kit.P(a, z, e) for a in (x + 0.1, x - 1.10) for e, z in ((PD - 1.33, FONDO + 0.5), (PD - 1.33, 0.815), (-14.4, 0.28), (-14.4, FONDO + 0.5))]
        kit.add(PV, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    solo_urto(f)


# ---- texture --------------------------------------------------------------------------------------------------------------------------------------------------
def conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme, n=256):
    """muro di conci: corsi quasi uguali; giunto sotto 1 = fughe scure e sottili, sopra 1 = malta chiara. lungo = in quadretti, buchi = quanti."""
    rng = np.random.default_rng(seme)
    tagli = np.round(np.arange(corsi + 1) * n / corsi + np.r_[0, rng.uniform(-0.12, 0.12, corsi - 1), 0] * n / corsi).astype(int)
    t, caldo = np.ones((n, n)), np.zeros((n, n))
    malta = np.zeros((n, n))
    for z0, z1 in zip(tagli, tagli[1:]):
        k = max(2, round(n / lungo + rng.uniform(-0.6, 0.6)))
        xs = np.sort((np.arange(k) + rng.uniform(-0.30, 0.30, k) + rng.random()) * n / k % n).astype(int)
        for a, b in zip(xs, np.r_[xs[1:], xs[0] + n]):
            q = np.arange(a, b) % n
            t[z0:z1, q], caldo[z0:z1, q] = 1 + rng.normal(0, var), rng.normal(0, 0.007)
            malta[z0:z1, a % n] = 1
        malta[z0, :] = 1
    t = t * (1 + nuvole(rng, n, 4) * macchie * 0.6 + nuvole(rng, n, 32) * macchie + rng.uniform(-0.03, 0.03, (n, n)))
    for _ in range(buchi):
        a, b, w = rng.integers(n), rng.integers(n), rng.integers(1, 4)
        t[b, np.arange(a, a + w) % n] *= rng.uniform(0.72, 0.88)
    if giunto < 1:
        t *= np.where(malta > 0, giunto, 1.0)
    else:                                                  # la malta chiara è rimasta a tratti
        c_ = nuvole(rng, n, 16) + 0.5 * nuvole(rng, n, 64)
        t *= np.where((malta > 0) & (c_ > np.quantile(c_, 0.28)), giunto, 1.0)
    c = np.array(kit.COLORS[nome]) * t[..., None]
    c[..., 0] += caldo
    c[..., 2] -= caldo
    return salva(nome, np.clip(c, 0, 1), FILE)


def calce(nome, macchie, grana, n=128):
    rng = np.random.default_rng(1770 + len(nome))
    t = 1 + nuvole(rng, n, 4) * macchie + nuvole(rng, n, 16) * macchie * 0.8 + rng.uniform(-grana, grana, (n, n))
    return salva(nome, np.array(kit.COLORS[nome]) * t[..., None], FILE)


def tavole(nome, n=128):
    rng = np.random.default_rng(len(nome))
    return salva(nome, np.array(kit.COLORS[nome]) * (1 + nuvole(rng, n, 8) * 0.10 + np.repeat(rng.uniform(-0.07, 0.07, (1, n)), n, 0) + rng.uniform(-0.03, 0.03, (n, n)))[..., None], FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    facciata()
    ordine_alto()
    attico_nord()
    navatella_nord()
    navata()
    transetto_nord()
    campanile()
    retro()
    lato_sud()
    da_lontano()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.55
    ob["lod1_fermi"] = ",".join((PI, PA, NC, NS, NL, ES, MU, MR, IT, TR))
    ob["lod1_via"] = ",".join((GR,))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1783, {
        CO: rumore(0.09, 0.02), LI: rumore(0.16, 0.02), CU: rumore(0.16, 0.02), MC: rumore(0.08, 0.02), MD: rumore(0.10, 0.03), TR: rumore(0.09, 0.01), VT: rumore(0.05, 0.0), GR: rumore(0.05, 0.0), FE: rumore(0.06, 0.0), MA: rumore(0.035, 0.0),
        BU: rumore(0.02, 0.0), BZ: rumore(0.12, 0.0), PV: rumore(0.10, 0.03)})
    for nome, corsi, lungo, var, macchie, buchi, giunto, seme in ((PI, 13, 32, 0.014, 0.035, 110, 0.91, 5), (PA, 12, 32, 0.028, 0.065, 220, 0.90, 6), (NC, 11, 36, 0.034, 0.055, 240, 1.09, 7), (NS, 11, 36, 0.060, 0.11, 520, 1.40, 8), (NL, 11, 38, 0.035, 0.07, 160, 1.10, 12),
                                                                (ES, 11, 36, 0.050, 0.08, 340, 1.17, 9), (MR, 10, 38, 0.055, 0.08, 340, 1.22, 10), (ZO, 12, 32, 0.035, 0.07, 260, 0.90, 11)):
        img[nome] = conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme)
    img[IT] = calce(IT, 0.055, 0.025)
    img[MU] = calce(MU, 0.10, 0.06)
    img[LG], img[LS] = tavole(LG), tavole(LS)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
