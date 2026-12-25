"""
Pezzi da matrimonio, nati con il salone della Masseria Li Ragni: tovaglie a pieghe, sedie con la fodera, tavola apparecchiata, fiori e festoni,
torta a piani, buffet, lampadine. Misure in metri, coordinate di kit: (x, z, d) con d verso chi guarda.
Le superfici sottili (foglie, petali, fiocchi) sono solidi schiacciati: in gioco si vede solo il davanti delle facce.
"""
import math
import random

import interni
import kit
from interni import L, T, linea, qui
from kit import ball, box, lathe, prism, tube

GIRO = 2 * math.pi


def pelle(mat, giri, sotto=False, sopra=True):
    """superficie tesa fra anelli di punti (x, z, d), tutti con lo stesso numero di punti."""
    n = len(giri[0])
    v = [kit.P(*p) for g in giri for p in g]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(giri) - 1) for i in range(n)]
    kit.add(mat, v, f + ([list(range(n))[::-1]] if sotto else []) + ([list(range((len(giri) - 1) * n, len(giri) * n))] if sopra else []))


def _base(n):
    """due assi perpendicolari a n."""
    k = math.sqrt(sum(c * c for c in n))
    n = [c / k for c in n]
    r = (0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0)
    u = [n[1] * r[2] - n[2] * r[1], n[2] * r[0] - n[0] * r[2], n[0] * r[1] - n[1] * r[0]]
    k = math.sqrt(sum(c * c for c in u))
    u = [c / k for c in u]
    return n, u, [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]


def pallina(mat, x, z, d, r, seg=5):
    """pallina da pochi triangoli, per quello che si ripete a decine: perline, acini, pomodori."""
    lathe(mat, x, d, z - r, [(r * 0.16, r * 0.55), (r, r), (r * 1.84, r * 0.55)], seg=seg)


# ---- fiori ------------------------------------------------------------------------------------------------------------------------
def rosa(c, n, r, mat, seg=6):
    """rosa aperta, che guarda verso n."""
    n, u, w = _base(n)
    giri = []
    for j, (h, k) in enumerate(((-0.10, 0.35), (0.30, 0.95), (0.62, 1.05), (0.50, 0.70), (0.86, 0.58), (0.70, 0.34), (0.98, 0.16))):
        giri.append([tuple(c[q] + r * (h * n[q] + k * (1 + 0.10 * (i % 2)) * (math.cos(GIRO * (i + j * 0.5) / seg) * u[q] + math.sin(GIRO * (i + j * 0.5) / seg) * w[q])) for q in range(3)) for i in range(seg)])
    pelle(mat, giri)


def foglia(c, verso, l, w, mat, su=(0, 1, 0)):
    """foglia (o petalo): un rombo spesso pochi millimetri."""
    k = math.sqrt(sum(a * a for a in verso))
    a = [q / k for q in verso]
    b = [a[1] * su[2] - a[2] * su[1], a[2] * su[0] - a[0] * su[2], a[0] * su[1] - a[1] * su[0]]
    k = math.sqrt(sum(q * q for q in b)) or 1
    b = [q / k for q in b]
    e = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    p = lambda i, j, k: kit.P(*(c[q] + a[q] * l * i + b[q] * w * j + e[q] * w * k for q in range(3)))
    kit.add(mat, [p(0, 0, 0), p(0.45, 0.5, 0.10), p(1, 0, 0), p(0.45, -0.5, 0.10), p(0.45, 0, 0.16), p(0.45, 0, -0.10)],
            [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]])


def mazzo(x, z, d, r, colori, seme=1, rose=7, foglie=14, olivo=5):
    """cupola di rose e foglie, coi rametti d'olivo che scappano fuori."""
    g = random.Random(seme)
    for i in range(rose):
        a, t = 2.39996 * i, 1.15 * math.sqrt(i / rose)
        n = (math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a))
        rosa((x + r * 0.72 * n[0], z + r * 0.62 * n[1], d + r * 0.72 * n[2]), n, r * g.uniform(0.30, 0.38), T(colori[i % len(colori)]))
    for i in range(foglie):
        a, h = GIRO * i / foglie + g.uniform(-0.2, 0.2), g.uniform(0.05, 0.55)
        foglia((x + r * 0.55 * math.cos(a), z + r * h, d + r * 0.55 * math.sin(a)), (math.cos(a), g.uniform(-0.1, 0.5), math.sin(a)), r * 0.72, r * 0.30, T("verde" if i % 3 == 0 else "foglia"))
    for i in range(olivo):
        a = GIRO * (i + 0.5) / olivo + g.uniform(-0.25, 0.25)
        v = (math.cos(a), g.uniform(0.25, 0.75), math.sin(a))
        p = [(x + r * k * v[0], z + r * (0.2 + k * v[1] * 0.8), d + r * k * v[2]) for k in (0.3, 0.9, 1.45)]
        linea(T("legno"), p, 0.004, 3)
        for k in range(6):
            q, s = 0.55 + 0.16 * k, 1 if k % 2 else -1
            foglia((x + r * q * v[0], z + r * (0.2 + q * v[1] * 0.8), d + r * q * v[2]), (v[0] - s * v[2] * 0.8, v[1] + 0.25, v[2] + s * v[0] * 0.8), r * 0.42, r * 0.11, T("foglia"))


def festone(a, b, calo, colori=("rosso", "bianco", "rosa"), n=11, fuori=(0, 0, 1), r=0.040):
    """ghirlanda di foglie fra a e b, con una rosa a ogni capo e tre nella pancia."""
    p = [tuple(q + (w - q) * i / n - (calo * math.sin(math.pi * i / n) if k == 1 else 0) for k, (q, w) in enumerate(zip(a, b))) for i in range(n + 1)]
    linea(T("foglia"), p, 0.009, 3)
    for i, q in enumerate(p):
        for s in (-1, 1):
            foglia(q, (0.75 * s + 0.2, 0.35 * (-1) ** i - 0.35, 0.35), 0.085, 0.034, T("verde" if (i + s) % 3 == 0 else "foglia"), su=(0, 0, 1))
    for i in (0, n // 2 - 1, n // 2 + 1):
        rosa(tuple(q + 0.022 * f for q, f in zip(p[i], fuori)), fuori, r * (1.15 if i == 0 else 0.85), T(colori[i % len(colori)]))


# ---- stoffe -----------------------------------------------------------------------------------------------------------------------
def tovaglia_tonda(x, d, z0, z1, r, mat, pieghe=13, seme=1):
    """tovaglia fino a terra: liscia sul piano, le pieghe si aprono scendendo."""
    g, n = random.Random(seme), 4 * pieghe
    k = [g.uniform(0.6, 1.25) for _ in range(pieghe)]
    onda = lambda i: k[i // 4] * (1.0, 0.0, -1.0, 0.0)[i % 4]
    giri = [[(x + (r + a + b * onda(i)) * math.cos(GIRO * i / n), z, d + (r + a + b * onda(i)) * math.sin(GIRO * i / n)) for i in range(n)]
            for z, a, b in ((z0, 0.075, 0.040), (z0 + (z1 - z0) * 0.55, 0.035, 0.024), (z1 - 0.05, 0.014, 0.007), (z1 - 0.008, 0.008, 0.0), (z1, 0.0, 0.0))]
    pelle(mat, giri)


def coprimacchia(x, d, z, r, lato, mat, orlo, gira=0.0, n=48):
    """telo quadrato sopra un tavolo tondo: ai quattro angoli scende a punta."""
    lung = [max(0.07, lato / max(abs(math.cos(GIRO * i / n)), abs(math.sin(GIRO * i / n))) - r) for i in range(n)]
    p = lambda i, k, h: (x + k * math.cos(GIRO * i / n + gira), h, d + k * math.sin(GIRO * i / n + gira))
    sporge = lambda i: lung[i] * (0.135 + 0.035 * (i % 2))              # più in fuori delle pieghe della tovaglia che ha sotto
    giri = [[p(i, r + 0.022 + sporge(i), z - lung[i]) for i in range(n)], [p(i, r + 0.018, z - 0.012) for i in range(n)], [p(i, r - 0.004, z + 0.005) for i in range(n)]]
    pelle(mat, giri)
    pelle(orlo, [[p(i, r + 0.026 + sporge(i), z - lung[i] - 0.002) for i in range(n)], [p(i, r + 0.026 + sporge(i) * 0.97, z - lung[i] + 0.022) for i in range(n)]], sopra=False)


def tovaglia_lunga(x0, x1, d0, d1, z0, z1, mat, passo=0.075, apre=0.05):
    """tovaglia di un tavolo rettangolare, a cannoncini su tutti i lati."""
    punti = []
    for (a, b), (c, e), (nx, nd) in (((x0, d1), (x1, d1), (0, 1)), ((x1, d1), (x1, d0), (1, 0)), ((x1, d0), (x0, d0), (0, -1)), ((x0, d0), (x0, d1), (-1, 0))):
        n = 2 * max(2, int(math.hypot(c - a, e - b) / passo / 2))
        punti += [(a + (c - a) * i / n, b + (e - b) * i / n, nx if i else 0, nd if i else 0, i % 2) for i in range(n)]
    cx, cd = (x0 + x1) / 2, (d0 + d1) / 2
    giro = lambda z, k, w: [(p + (k if p > cx else -k) * (nx == 0 and nd == 0) + nx * (k - w * s), z, q + (k if q > cd else -k) * (nx == 0 and nd == 0) + nd * (k - w * s)) for p, q, nx, nd, s in punti]
    pelle(mat, [giro(z0, apre, 0.034), giro(z1 - 0.09, 0.016, 0.016), giro(z1 - 0.008, 0.006, 0.0), giro(z1, 0.0, 0.0)])


def drappo(x0, x1, z, d, calo, mat, righe=5, n=10):
    """festone di stoffa: pieghe orizzontali che scendono a pancia fra due capi."""
    v = []
    for j in range(righe + 1):
        t = j / righe
        for i in range(n + 1):
            s = i / n
            c = math.sin(math.pi * s)
            v.append(kit.P(x0 + (x1 - x0) * s, z - calo * (0.12 * t + (0.25 + 0.75 * t) * c * (1 if j else 0)), d + 0.012 + (0.030 if j % 2 else 0.008) * (0.35 + c)))
    kit.add(mat, v, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::-1] for j in range(righe) for i in range(n)])


def fiocco(z, d, w, mat, coda=0.30):
    """fiocco con le code, che guarda verso d decrescente (dietro la spalliera)."""
    for s in (-1, 1):
        for g in (0.32, -0.12):
            foglia((0.0, z, d - 0.012), (s, g, -0.10), w, w * 0.62, mat, su=(0, 0, 1))
        prism(mat, [(s * 0.004, z), (s * (0.030 + 0.010), z), (s * 0.075, z - coda), (s * 0.050, z - coda + 0.022), (s * 0.022, z - coda)][::s], d - 0.022, d - 0.012)
    pallina(mat, 0.0, z, d - 0.026, 0.024, 6)


# ---- sedie e posti a tavola -------------------------------------------------------------------------------------------------------
def sedia(x, d, az, z, nastro="rosso", alta=0.98):
    """sedia da cerimonia: fodera con le pieghe fino a terra, spalliera stondata, fascia e fiocco dietro. Guarda verso d (gradi az)."""
    b = T("bianco")
    with qui(x, d, az):
        n = 20
        def giro(h, k, onda):
            g = []
            for i in range(n):
                a = GIRO * i / n
                c, s = math.cos(a), math.sin(a)
                m = (abs(c) ** 5 + abs(s) ** 5) ** -0.2                # un quadrato con gli angoli tondi
                g.append(((k + (onda if i % 2 else 0)) * m * c, z + h, (k + (onda if i % 2 else 0)) * m * s))
            return g
        pelle(b, [giro(0.0, 0.232, 0.022), giro(0.43, 0.208, 0.0), giro(0.462, 0.200, 0.0), giro(0.476, 0.165, 0.0)])
        piega = lambda h: -0.150 - (h - 0.46) * 0.14                   # la spalliera pende un po' all'indietro
        w = 0.200
        orlo = [(w * k, h) for h, k in ((0.44, 1.0), (0.66, 0.96), (alta - 0.13, 0.97), (alta - 0.05, 0.86), (alta - 0.008, 0.55), (alta, 0.18))]
        orlo = orlo + [(-a, h) for a, h in orlo[::-1]]
        pelle(b, [[(a, z + h, piega(h) + s) for a, h in orlo] for s in (0.0, -0.018, -0.052, -0.066)], sotto=True)
        f = T(nastro)
        k = lambda h, e: [(-0.205 - e, z + h, piega(h) + 0.008 + e), (0.205 + e, z + h, piega(h) + 0.008 + e), (0.205 + e, z + h, piega(h) - 0.074 - e), (-0.205 - e, z + h, piega(h) - 0.074 - e)]
        pelle(f, [k(0.640, 0.0), k(0.660, 0.006), k(0.705, 0.006), k(0.725, 0.0)], sopra=False)
        fiocco(z + 0.683, piega(0.683) - 0.078, 0.135, f)


def calice(x, d, z, vino=None, h=0.175, r=0.037, seg=6):
    """calice col gambo e la coppa aperta."""
    lathe(L("vetro"), x, d, z, [(0.0, 0.031), (0.012, 0.006), (h * 0.47, 0.005), (h * 0.56, r * 0.62), (h * 0.74, r), (h, r * 0.84), (h, r * 0.76), (h * 0.57, r * 0.40)], seg=seg)
    if vino:
        lathe(L(vino), x, d, z + h * 0.60, [(0.0, r * 0.62), (h * 0.14, r * 0.90)], seg=seg)


def coppa(x, d, z, vino=None):
    """coppa da spumante, larga e bassa: quella delle piramidi."""
    lathe(L("vetro"), x, d, z, [(0.0, 0.028), (0.008, 0.005), (0.080, 0.005), (0.092, 0.026), (0.128, 0.046), (0.128, 0.042), (0.100, 0.020)], seg=6)
    if vino:
        lathe(L(vino), x, d, z + 0.104, [(0.0, 0.026), (0.014, 0.0415)], seg=6)


def posto(z, vino=None, bordo="ottone", nastro="rosso"):
    """un coperto, nel piano di lavoro di chi siede: davanti a sé, col centro del piatto nello zero. Chi siede guarda verso d."""
    lathe(L(bordo), 0.0, 0.0, z, [(0.0, 0.150), (0.008, 0.162)], seg=14)
    lathe(L("bianco"), 0.0, 0.0, z + 0.007, [(0.0, 0.085), (0.017, 0.137), (0.009, 0.092)], seg=14)
    lathe(L("bianco"), 0.0, 0.0, z + 0.016, [(0.0, 0.070), (0.013, 0.100), (0.007, 0.068)], seg=10)
    a = [(0.078 * (1.0 if i % 2 else 0.88) * math.cos(math.pi * i / 10), z + 0.038 + 0.092 * (1.0 if i % 2 else 0.88) * math.sin(math.pi * i / 10)) for i in range(11)]
    prism(T("panna"), [(0.016, z + 0.022)] + a + [(-0.016, z + 0.022)], -0.010, 0.010)      # il tovagliolo a ventaglio
    box(T(nastro), -0.024, 0.024, z + 0.022, z + 0.040, -0.014, 0.014)
    for x, m in ((0.185, "forchetta"), (0.215, "forchetta"), (-0.185, "coltello"), (-0.215, "cucchiaio")):
        box(L("acciaio"), x - 0.005, x + 0.005, z + 0.002, z + 0.006, -0.100, 0.030)
        if m == "coltello":
            box(L("acciaio"), x - 0.008, x + 0.006, z + 0.002, z + 0.005, 0.030, 0.105)
        else:
            lathe(L("acciaio"), x, 0.062, z + 0.002, [(0.0, 0.013), (0.006, 0.010)], seg=5, squash=2.2)
    calice(-0.110, 0.185, z, None, 0.185, 0.040)
    calice(-0.200, 0.110, z, vino, 0.165, 0.034)
    with qui(0.130, 0.155, 20):                                        # la bomboniera: un sacchetto di confetti
        lathe(T("bianco"), 0.0, 0.0, z, [(0.0, 0.022), (0.018, 0.031), (0.040, 0.010), (0.062, 0.026)], seg=6)
        lathe(T(nastro), 0.0, 0.0, z + 0.036, [(0.0, 0.0135), (0.008, 0.0135)], seg=5)


def candela(x, d, z, h=0.10):
    """candela nel bicchiere."""
    lathe(L("vetro"), x, d, z, [(0.0, 0.034), (0.006, 0.040), (0.055, 0.040), (0.055, 0.036), (0.030, 0.034)], seg=8)
    lathe(T("bianco"), x, d, z + 0.012, [(0.0, 0.026), (h, 0.025), (h + 0.004, 0.006)], seg=8)
    lathe(T("lampada"), x, d, z + h + 0.012, [(0.0, 0.004), (0.012, 0.010), (0.036, 0.002)], seg=5)


def segnatavolo(foglio, nome, x, d, z, gradi):
    """cartellino piegato a tenda, scritto da tutte e due le parti."""
    with qui(x, d, gradi):
        for g in (0, 180):
            with qui(0.0, 0.0, g):
                interni.sagoma(foglio, nome, interni.rett(-0.095, 0.095, z, z + 0.074), -0.095, 0.095, z, z + 0.074, lambda q: 0.034 - (q - z) * 0.40)
        kit.wedge(T("carta"), -0.095, 0.095, [(-0.032, z), (0.032, z), (0.0025, z + 0.0735), (-0.0025, z + 0.0735)])


# ---- lampadine --------------------------------------------------------------------------------------------------------------------
def lampadina(x, z, d, r, mat):
    """appesa in (x, z, d): portalampada e bulbo a pera."""
    lathe(T("nero"), x, d, z - r * 1.0, [(0.0, r * 0.46), (r * 1.1, r * 0.36)], seg=4)
    lathe(mat, x, d, z - r * 3.2, [(0.0, r * 0.35), (r * 0.40, r * 0.84), (r * 1.0, r), (r * 2.3, r * 0.42)], seg=6)


def cupolina(mat, x, z, d, r, seg=6):
    """lampadina di una luminaria, avvitata sul legno."""
    v = [kit.P(x + r * k * math.cos(GIRO * i / seg), z + r * k * math.sin(GIRO * i / seg), d + r * h) for h, k in ((0.0, 0.85), (0.60, 1.0), (1.25, 0.45)) for i in range(seg)]
    kit.add(mat, v, [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(2) for i in range(seg)] + [list(range(2 * seg, 3 * seg))])


# ---- torta ------------------------------------------------------------------------------------------------------------------------
def sposini(x, d, z, s=1.0):
    """gli sposini in cima: lui in nero, lei col velo e il mazzetto."""
    lathe(T("nero"), x + 0.024 * s, d, z, [(0.0, 0.015 * s), (0.050 * s, 0.014 * s), (0.078 * s, 0.018 * s), (0.090 * s, 0.007 * s)], seg=8)
    lathe(T("bianco"), x - 0.022 * s, d, z, [(0.0, 0.034 * s), (0.030 * s, 0.022 * s), (0.052 * s, 0.011 * s), (0.074 * s, 0.015 * s), (0.086 * s, 0.006 * s)], seg=10)
    lathe(T("bianco"), x - 0.022 * s, d - 0.010 * s, z + 0.020 * s, [(0.0, 0.020 * s), (0.070 * s, 0.014 * s), (0.094 * s, 0.006 * s)], seg=7)
    for k in (-1, 1):
        ball(T("pelle"), x + 0.023 * k * s, z + 0.100 * s, d, 0.0115 * s, 7)
        lathe(T("legno_scuro"), x + 0.023 * k * s, d - 0.002 * s, z + 0.101 * s, [(0.0, 0.0125 * s), (0.008 * s, 0.011 * s), (0.013 * s, 0.004 * s)], seg=7)
    rosa((x - 0.020 * s, z + 0.055 * s, d + 0.016 * s), (0, 0.3, 1), 0.009 * s, T("rosso"), 5)


def torta_nozze(x, d, z, piani=((0.36, 0.15), (0.285, 0.14), (0.215, 0.135), (0.15, 0.125), (0.09, 0.11)), nastro="granata"):
    """torta a piani: perline di glassa, festoncini, nastro e una cascata di rose che gira."""
    lathe(L("acciaio"), x, d, z, [(0.0, 0.40), (0.012, 0.43), (0.022, 0.42)], seg=24)
    q = z + 0.022
    totale = sum(h for _, h in piani)
    for i, (r, h) in enumerate(piani):
        lathe(T("bianco"), x, d, q, [(0.0, r), (h - 0.018, r), (h - 0.005, r - 0.006), (h, r - 0.018)], seg=24)
        lathe(T(nastro), x, d, q + 0.018, [(0.0, r + 0.003), (0.016, r + 0.003)], seg=24)
        n = int(GIRO * r / 0.043)
        for k in range(n):                                             # le perline al piede
            a = GIRO * k / n
            pallina(T("bianco"), x + (r + 0.004) * math.cos(a), q + 0.010, d + (r + 0.004) * math.sin(a), 0.016, 4)
        n = max(5, int(GIRO * r / 0.20))
        for k in range(n):                                             # i festoncini
            p = []
            for j in range(6):
                a = GIRO * (k + j / 5) / n
                p.append((x + (r + 0.004) * math.cos(a), q + h - 0.030 - 0.034 * math.sin(math.pi * j / 5), d + (r + 0.004) * math.sin(a)))
            linea(T("panna"), p, 0.0060, 3)
            pallina(T("ottone"), p[0][0], p[0][1], p[0][2], 0.010)
        q += h
    r_a = lambda h: next((r for r, k in zip([r for r, _ in piani], [sum(p[1] for p in piani[:j + 1]) for j in range(len(piani))]) if h < k), piani[-1][0])
    for k in range(17):                                                # la cascata, dal davanti in alto al fianco in basso
        t = k / 16
        h, a = totale * (0.97 - 0.93 * t), math.pi * (0.62 - 0.95 * t)
        r = r_a(h) + 0.016
        c = (x + r * math.cos(a), z + 0.022 + h, d + r * math.sin(a))
        rosa(c, (math.cos(a), 0.45, math.sin(a)), 0.034 + 0.012 * t, T(("rosso", "rosa", "bianco", "granata")[k % 4]))
        foglia(c, (math.cos(a + 1.3), -0.4, math.sin(a + 1.3)), 0.075, 0.030, T("foglia"))
    sposini(x, d, q, 1.35)


# ---- buffet -----------------------------------------------------------------------------------------------------------------------
def anello(x, z, d, r, k, mat, seg=9, lati=5, piatto=0.8):
    """tarallo, ciambella: un anello sdraiato."""
    v = [kit.P(x + (r + k * math.cos(GIRO * j / lati)) * math.cos(GIRO * i / seg), z + k * piatto * (1 + math.sin(GIRO * j / lati)), d + (r + k * math.cos(GIRO * j / lati)) * math.sin(GIRO * i / seg)) for i in range(seg) for j in range(lati)]
    kit.add(mat, v, [[i * lati + j, i * lati + (j + 1) % lati, ((i + 1) % seg) * lati + (j + 1) % lati, ((i + 1) % seg) * lati + j] for i in range(seg) for j in range(lati)])


def vassoio(x, d, z, r=0.21, mat=None):
    lathe(mat or L("acciaio"), x, d, z, [(0.0, r * 0.82), (0.006, r * 0.88), (0.018, r), (0.021, r * 0.97), (0.010, r * 0.84)], seg=18)
    return z + 0.010


def alzata(x, d, z, piani=((0.19, 0.0), (0.14, 0.17), (0.095, 0.32))):
    """alzata a tre piatti; rende le quote dei piani."""
    tube(L("ottone"), (x, z, d), (x, z + piani[-1][1] + 0.16, d), 0.007, seg=6)
    lathe(L("ottone"), x, d, z, [(0.0, 0.075), (0.010, 0.060), (0.030, 0.010)], seg=10)
    anello(x, z + piani[-1][1] + 0.155, d, 0.018, 0.004, L("ottone"), 8, 4)
    for r, h in piani:
        lathe(L("bianco"), x, d, z + 0.03 + h, [(0.0, r * 0.80), (0.014, r), (0.017, r * 0.97), (0.006, r * 0.80)], seg=16)
    return [z + 0.038 + h for _, h in piani]


def spirale(n, r):
    """n posti sparsi in un cerchio di raggio r, fitti uguale."""
    return [(r * math.sqrt((i + 0.5) / n) * math.cos(2.39996 * i), r * math.sqrt((i + 0.5) / n) * math.sin(2.39996 * i)) for i in range(n)]


def pittule(x, d, z, r=0.17, n=15):
    """le palline di pasta fritta, a mucchio."""
    g = random.Random(5)
    for k, (m, h, q) in enumerate(((n, 0.0, r), (n // 2, 0.042, r * 0.62), (2, 0.080, r * 0.22))):
        for a, b in spirale(m, q):
            e = g.uniform(0.027, 0.034)
            m = T("crosta" if g.random() < 0.65 else "legno_chiaro")
            pallina(m, x + a, z + h + e * 0.9, d + b, e, 7)
            f = g.uniform(0, GIRO)                                     # il codino di pasta che resta quando si fa cadere dal cucchiaio
            pallina(m, x + a + e * 0.75 * math.cos(f), z + h + e * g.uniform(0.7, 1.5), d + b + e * 0.75 * math.sin(f), e * 0.45)


def rustico(x, d, z):
    """sfoglia tonda col cappelletto e il ripieno che si affaccia."""
    lathe(T("crosta"), x, d, z, [(0.0, 0.042), (0.007, 0.046), (0.013, 0.041), (0.020, 0.045), (0.026, 0.030)], seg=10)
    lathe(T("crosta"), x, d, z + 0.024, [(0.0, 0.029), (0.010, 0.027), (0.016, 0.010)], seg=9)


def frisa(x, d, z, gira=0.0):
    """mezza ciambella di pane col pomodoro e l'origano."""
    anello(x, z, d, 0.040, 0.021, T("legno_chiaro"), 10, 5, 0.6)
    for i in range(5):
        a = gira + GIRO * i / 5
        pallina(T("rosso"), x + 0.038 * math.cos(a), z + 0.029, d + 0.038 * math.sin(a), 0.012)
        foglia((x + 0.040 * math.cos(a + 0.6), z + 0.028, d + 0.040 * math.sin(a + 0.6)), (math.cos(a), 0.2, math.sin(a)), 0.020, 0.010, T("foglia"))


def formaggio(x, d, z, r=0.14, h=0.095, gradi=0):
    """forma di pecorino con uno spicchio tagliato e poggiato davanti."""
    with qui(x, d, gradi):
        giro = [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(65 + 310 * i / 20) for i in range(21))]
        orlo = [(0.0, 0.0)] + giro
        pelle(T("legno_chiaro"), [[(a, z, b) for a, b in orlo], [(a, z + h, b) for a, b in orlo]])
        pelle(T("crema"), [[(a * 0.985, z + h, b * 0.985) for a, b in orlo], [(a * 0.93, z + h + 0.004, b * 0.93) for a, b in orlo]])
        sp = [(0.0, 0.0), (r * 0.9, -0.035), (r * 0.93, 0.0), (r * 0.9, 0.035)]
        pelle(T("crema"), [[(a + 0.02, z, b + r * 1.15) for a, b in sp], [(a + 0.02, z + h * 0.8, b + r * 1.15) for a, b in sp]])


def uva(x, d, z, mat="vino"):
    for k, (n, h, r) in enumerate(((11, 0.0, 0.066), (6, 0.026, 0.040), (2, 0.048, 0.014))):
        for a, b in spirale(n, r):
            pallina(L(mat), x + a * 1.35, z + h + 0.017, d + b, 0.019, 6)
    tube(T("legno"), (x + 0.07, z + 0.03, d), (x + 0.12, z + 0.055, d + 0.01), 0.004, seg=4)


def pila_piatti(x, d, z, n=12, r=0.115):
    for i in range(n):
        lathe(L("bianco"), x + 0.002 * (i % 3 - 1), d, z + 0.009 * i, [(0.0, r * 0.70), (0.012, r), (0.014, r * 0.97), (0.010, r * 0.72)] if i == n - 1 else [(0.0, r * 0.70), (0.012, r)], seg=16)


def secchiello(x, d, z, bottiglie=((-0.045, 0.0), (0.040, 0.030), (0.020, -0.045))):
    """il secchiello del ghiaccio, con le bottiglie dentro."""
    lathe(L("acciaio"), x, d, z, [(0.0, 0.082), (0.012, 0.088), (0.17, 0.118), (0.185, 0.126), (0.190, 0.122), (0.150, 0.108)], seg=16)
    for s in (-1, 1):
        anello(x + s * 0.120, z + 0.135, d, 0.020, 0.006, L("ottone"), 8, 4)
    g = random.Random(int(x * 100))
    for a, b in spirale(18, 0.098):
        box(L("vetro"), x + a - 0.014, x + a + 0.014, z + 0.140, z + 0.166 + g.uniform(0, 0.012), d + b - 0.014, d + b + 0.014)
    for a, b in bottiglie:
        lathe(L("rosa"), x + a, d + b, z + 0.10, [(0.0, 0.037), (0.12, 0.038), (0.17, 0.016), (0.235, 0.014)], seg=8)
        lathe(T("granata"), x + a, d + b, z + 0.305, [(0.0, 0.016), (0.040, 0.0155)], seg=6)


def cartellino(foglio, nome, x, d, z, w=0.13):
    """il nome di quello che c'è nel vassoio."""
    h = w * 12 / 34
    interni.sagoma(foglio, nome, interni.rett(x - w / 2, x + w / 2, z, z + h), x - w / 2, x + w / 2, z, z + h, lambda q: d - (q - z) * 0.45)
    kit.wedge(T("carta"), x - w / 2, x + w / 2, [(d - 0.040, z), (d - 0.003, z), (d - h * 0.45 - 0.002, z + h), (d - h * 0.45 - 0.006, z + h)])


