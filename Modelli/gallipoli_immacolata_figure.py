"""
Pezzi scolpiti dell'oratorio dell'Immacolata a Gallipoli: capitelli delle lesene, chiave del finestrone, croce del fastigio, piante delle aiuole.
Letti a mano sulla facciata raddrizzata (metri): nessun pixel entra nel modello. Usato da gallipoli_immacolata.py.
"""
import math
import random

import kit
from gallipoli_crocifisso_figure import catena
from scultura import scolpisci

LAT = (-1, 1)


def lingua(q, x, z0, z1, d0, d1, w):
    """foglia che pende: larga in alto, punta tonda in basso, col nervo in mezzo."""
    m = lambda t: (z0 + (z1 - z0) * t, d0 + (d1 - d0) * t)
    for s in LAT:
        catena(q, [(x + s * w * k, *m(t)) for t, k in ((0.0, 0.34), (0.35, 0.46), (0.68, 0.34), (0.95, 0.05))], w * 0.20, w * 0.13)
    catena(q, [(x, m(t)[0], m(t)[1] + 0.012) for t in (0.02, 0.4, 0.75, 1.0)], w * 0.13, w * 0.09)
    catena(q, [(x + k * w * 0.36, z0 + 0.012 + 0.030 * (1 - k * k), d0 + 0.010) for k in (-1, -0.5, 0, 0.5, 1)], w * 0.10, w * 0.10)


def capitello(D):
    """capitello di fantasia: vaso con le foglie che pendono, gola a coste, volute fogliate agli angoli e due ricci sul fiore. x 0 = asse, z vere, d dal muro."""
    q = [("b", (0.0, 7.55, 0.02), (0.330, 0.19, 0.125)), ("b", (0.0, 7.80, 0.03), (0.365, 0.14, 0.155)), ("b", (0.0, 7.99, 0.04), (0.42, 0.10, 0.185)), ("b", (0.0, 8.12, 0.05), (0.46, 0.09, 0.225))]
    # collarino e lunetta che pende sulla lesena
    catena(q, [(x, 7.405, 0.150) for x in (-0.33, 0.33)], 0.016, 0.016)
    catena(q, [(0.325 * math.sin(math.radians(a)), 7.255 + 0.165 * (1 - math.cos(math.radians(a))), 0.150) for a in (-90, -72, -54, -36, -18, 0, 18, 36, 54, 72, 90)], 0.024, 0.024)
    for s in LAT:
        catena(q, [(s * 0.325, 7.420, 0.150), (s * 0.345, 7.415, 0.10), (s * 0.350, 7.33, -0.03)], 0.024, 0.022)
    # foglie che pendono: tre davanti, due agli angoli, e i fianchi
    for x, z1, w in ((0.0, 7.49, 0.185), (-0.165, 7.60, 0.160), (0.165, 7.60, 0.160), (-0.315, 7.66, 0.150), (0.315, 7.66, 0.150)):
        lingua(q, x, 7.90 - 0.10 * abs(x), z1, 0.205, 0.165, w)
    for x in (-0.24, -0.08, 0.08, 0.24):                   # la seconda fila, che spunta sopra
        catena(q, [(x - 0.055, 8.02, 0.225), (x - 0.045, 7.955, 0.222), (x, 7.925, 0.225), (x + 0.045, 7.955, 0.222), (x + 0.055, 8.02, 0.225)], 0.016, 0.016)
    for s in LAT:
        for d in (0.10, 0.0):
            catena(q, [(s * 0.400, 7.90, d), (s * 0.395, 7.76, d), (s * 0.375, 7.64, d)], 0.050, 0.028)
    # gola a coste che si apre verso l'abaco
    for k in range(-5, 6):
        t = k / 5
        catena(q, [(0.36 * t, 8.00, 0.225), (0.41 * t, 8.07, 0.255 + 0.03 * t * t), (0.45 * t, 8.15, 0.300 + 0.05 * t * t), (0.47 * t, 8.22, 0.325 + 0.06 * t * t)], 0.026, 0.032)
    # volute d'angolo con le foglie
    for s in LAT:
        q += [("u", (s * 0.49, 8.10, 0.315), (0.095, 0.105, 0.085)), ("u", (s * 0.44, 7.985, 0.25), (0.055, 0.08, 0.06))]
        catena(q, [(s * 0.50, 7.985, 0.36), (s * 0.565, 8.03, 0.37), (s * 0.60, 8.12, 0.35), (s * 0.59, 8.22, 0.33)], 0.026, 0.018)
        catena(q, [(s * 0.33, 8.02, 0.29), (s * 0.40, 7.985, 0.32), (s * 0.48, 7.985, 0.35)], 0.030, 0.026)
        catena(q, [(s * 0.545, 8.15, 0.10), (s * 0.56, 8.06, 0.20), (s * 0.55, 8.02, 0.30)], 0.050, 0.040)
        q.append(("u", (s * 0.54, 8.13, 0.02), (0.050, 0.095, 0.10)))
        # i due ricci in mezzo, coi bracci che scendono verso gli angoli
        catena(q, [(s * 0.335, 8.10, 0.345), (s * 0.275, 8.215, 0.365), (s * 0.185, 8.305, 0.385), (s * 0.090, 8.335, 0.395), (s * 0.030, 8.295, 0.400), (s * 0.030, 8.225, 0.405), (s * 0.085, 8.190, 0.410), (s * 0.120, 8.225, 0.410)], 0.026, 0.034)
        q += [("u", (s * 0.17, 8.225, 0.335), (0.13, 0.075, 0.045)), ("u", (s * 0.30, 8.165, 0.320), (0.09, 0.07, 0.045))]
    # fiore sotto i ricci e bocciolo sopra
    q += [("u", (0.0, 8.155, 0.375), (0.045, 0.026, 0.040)), ("u", (0.0, 8.105, 0.365), (0.040, 0.030, 0.038)), ("u", (0.0, 8.045, 0.335), (0.032, 0.040, 0.034)), ("u", (0.0, 8.365, 0.375), (0.040, 0.060, 0.035)), ("c", (0.0, 8.40, 0.37), (0.0, 8.46, 0.35), 0.028, 0.012)]
    for s in LAT:
        catena(q, [(s * 0.045, 8.18, 0.36), (s * 0.075, 8.09, 0.345), (s * 0.055, 7.99, 0.30)], 0.020, 0.026)
    D["capitello"] = scolpisci("gim_capitello", q, 0.0088, 7200, 1)


def chiave(D):
    """la foglia sopra il finestrone. x 0 = asse, z vere, d dal muro."""
    q = [("c", (0.0, 8.10, 0.10), (0.0, 8.40, 0.13), 0.070, 0.050), ("c", (0.0, 8.40, 0.13), (0.0, 8.52, 0.15), 0.045, 0.012)]
    for s in LAT:
        catena(q, [(s * 0.02, 8.36, 0.16), (s * 0.055, 8.28, 0.17), (s * 0.050, 8.18, 0.16), (s * 0.015, 8.09, 0.14)], 0.022, 0.018)
        catena(q, [(s * 0.08, 8.32, 0.11), (s * 0.115, 8.23, 0.115), (s * 0.095, 8.14, 0.11), (s * 0.145, 8.09, 0.10)], 0.030, 0.020)
        q.append(("u", (s * 0.10, 8.12, 0.10), (0.050, 0.035, 0.035)))
    q += [("u", (0.0, 8.22, 0.175), (0.022, 0.09, 0.016)), ("u", (0.0, 8.44, 0.15), (0.032, 0.055, 0.028))]
    D["chiave"] = scolpisci("gim_chiave", q, 0.0068, 1500, 1)


def croce(D):
    """croce di pietra con le testate a tavoletta e i raggi scolpiti fra i bracci: alta 0,68. z 0 = piede."""
    c, q = 0.30, []
    q += [("b", (0.0, 0.32, 0.0), (0.040, 0.32, 0.042)), ("b", (0.0, c, 0.0), (0.245, 0.040, 0.042)), ("b", (0.0, 0.625, 0.0), (0.075, 0.040, 0.060))]
    for s in LAT:
        q.append(("b", (s * 0.245, c, 0.0), (0.036, 0.120, 0.060)))
        for a, b in ((0.055, 0.17), (0.10, 0.11), (0.17, 0.055)):       # raggi in alto e in basso
            q += [("c", (0.0, c, 0.0), (s * a, c + b, 0.0), 0.026, 0.020), ("c", (0.0, c, 0.0), (s * a, c - b, 0.0), 0.026, 0.020)]
        catena(q, [(s * 0.02, 0.02, 0.03), (s * 0.085, 0.07, 0.035), (s * 0.095, 0.15, 0.03), (s * 0.05, 0.19, 0.03)], 0.026, 0.018)
    q.append(("u", (0.0, c, 0.045), (0.050, 0.050, 0.022)))
    D["croce"] = scolpisci("gim_croce", q, 0.0090, 1500, 1)


# ---- piante grasse: foglie piene, da poche facce ------------------------------------------------------------------------------------
def foglia(mat, p, v, lung, largo, spesso, piega=0.0):
    """foglia carnosa da p lungo v (vettore x, z, d): lente a otto facce, con la punta che si piega in su o in giù."""
    n = math.sqrt(sum(k * k for k in v))
    v = [k / n for k in v]
    l = (v[2], 0.0, -v[0]) if abs(v[0]) + abs(v[2]) > 0.05 else (1.0, 0.0, 0.0)
    m = math.hypot(l[0], l[2])
    l = (l[0] / m, 0.0, l[2] / m)
    s = (v[1] * l[2] - v[2] * l[1], v[2] * l[0] - v[0] * l[2], v[0] * l[1] - v[1] * l[0])
    if s[1] < 0:
        s = tuple(-k for k in s)
    at = lambda a, b, c: kit.P(*(p[i] + v[i] * lung * a + l[i] * largo * b / 2 + s[i] * spesso * c / 2 + (piega * lung * a * a if i == 1 else 0) for i in range(3)))
    kit.add(mat, [at(0, 0, 0), at(0.55, 1, 0), at(0.55, 0, 1), at(0.55, -1, 0), at(0.55, 0, -1), at(1, 0, 0)],
            [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]])


def aloe(mat, x, z, d, r, seme, n=15):
    c = random.Random(seme)
    for i in range(n):
        t, a = i / n, i * 2.39996 + c.uniform(-0.2, 0.2)
        su = 0.35 + 1.9 * t * t + c.uniform(-0.1, 0.1)
        foglia(mat, (x, z + 0.02 * t, d), (math.cos(a), su, math.sin(a)), r * (1.05 - 0.35 * t) * c.uniform(0.9, 1.1), r * 0.24, r * 0.09, -0.10 * (1 - t))


def crassula(mat, legno, x, z, d, largo, alto, seme, rami=6, foglie=9, misura=0.085):
    """cespo di pianta grassa a foglie tonde: fusti grossi con le foglie in cima e lungo gli ultimi due terzi."""
    c = random.Random(seme)
    for i in range(rami):
        a, k = 2.39996 * i + c.uniform(-0.3, 0.3), math.sqrt((i + 0.5) / rami)
        s = min(largo, 0.20) / largo
        p = (x + largo * k * math.cos(a), z + alto * (1.05 - 0.55 * k * k) * c.uniform(0.85, 1.1), d + largo * s * k * math.sin(a))
        r = (x + largo * k * math.cos(a) * 0.45, z - 0.03, d + largo * s * k * math.sin(a) * 0.45)
        kit.tube(legno, r, p, 0.016, 0.009, 5)
        for j in range(foglie):
            t, b = 1.0 - 0.75 * (j / foglie) ** 1.3, j * 2.4 + c.uniform(-0.3, 0.3)
            q = tuple(u + (w - u) * t for u, w in zip(r, p))
            foglia(mat, q, (math.cos(b), (1.3 if j < 3 else 0.35) + c.uniform(-0.2, 0.3), math.sin(b)), misura * c.uniform(0.85, 1.25), misura * 0.66, misura * 0.20, -0.1)


def cespuglio(mat, x, z, d, rx, rz, rd, seme, n=9, m=6, foglie=90):
    """cespo potato a palla: massa mossa con le foglie che ne escono."""
    c = random.Random(seme)
    v = []
    for j in range(m + 1):
        b = -math.pi / 2 + math.pi * j / m
        for i in range(n):
            a, k = 2 * math.pi * (i + 0.5 * (j % 2)) / n, c.uniform(0.82, 1.0)
            v.append(kit.P(x + rx * k * math.cos(b) * math.cos(a), z + rz * k * math.sin(b), d + rd * k * math.cos(b) * math.sin(a)))
    kit.add(mat, v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m) for i in range(n)])
    for _ in range(foglie):
        a, b = c.uniform(0, 2 * math.pi), math.asin(c.uniform(-0.5, 1.0))
        u = (math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a))
        foglia(mat, (x + rx * 0.88 * u[0], z + rz * 0.88 * u[1], d + rd * 0.88 * u[2]), (u[0] + c.uniform(-0.5, 0.5), u[1] + 0.5, u[2] + c.uniform(-0.5, 0.5)), 0.075, 0.045, 0.012)


def catalogo(D):
    for f in (capitello, chiave, croce):
        f(D)
    return D
