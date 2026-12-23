"""
Chiesa di San Francesco d'Assisi a Gallipoli: lo schermo di carparo del 1736 (Mauro Manieri) col portico ad arco ribassato, la loggia concava dell'ordine
alto, le balaustre cieche, i bassorilievi e l'attico; dietro la chiesa bassa intonacata e, a sud, la cappella a otto lati.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_san_francesco.blend --python Modelli/gallipoli_san_francesco.py [-- bozza]
    blender -b Modelli/gallipoli_san_francesco.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme (Tools/sorgenti/gallipoli_san_francesco/misure.json); pianta da OpenStreetMap, tetti dalle ortofoto. Fonti e
stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), z da terra, d sporgenza dal muro della facciata (dietro è negativo).
"""
import contextlib
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from nardo_teatro import balaustro, contorno_arco, lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, lastra, muro_forato, nastro, sagoma, scosta, solido  # noqa: E402

ID = "gallipoli_san_francesco"
P_ = "gsf_"
CB, CA, MO, SC, OR, OC, IN, TO, VE, FE, LE, BU, GR, TT, PL, AZ = (P_ + n for n in (
    "carparo", "carparo_alto", "modanature", "cornice", "ornati", "ocra", "intonaco", "toppe", "vetro", "infisso", "legno", "buio", "gradino", "lastre",
    "pluviale", "azzurro"))
kit.COLORS.update({
    CB: (0.71, 0.55, 0.36), CA: (0.72, 0.57, 0.385), MO: (0.70, 0.565, 0.395), SC: (0.60, 0.49, 0.35), OR: (0.80, 0.715, 0.585), OC: (0.76, 0.57, 0.30), IN: (0.87, 0.775, 0.635), TO: (0.53, 0.455, 0.37),
    VE: (0.27, 0.33, 0.40), FE: (0.13, 0.10, 0.09), LE: (0.33, 0.12, 0.095), BU: (0.07, 0.06, 0.06), GR: (0.60, 0.56, 0.49), TT: (0.66, 0.64, 0.58), PL: (0.13, 0.20, 0.17), AZ: (0.20, 0.49, 0.62)})
kit.TILE.update({CB: 3.0, CA: 3.0, MO: 3.0, SC: 2.0, OR: 1.5, OC: 2.0, IN: 3.0, TO: 1.5, VE: 1.0, FE: 1.0, LE: 1.5, BU: 1.0, GR: 2.4, TT: 3.0, PL: 1.0, AZ: 1.0})
A, B = (-9.60, -8.0), (9.60, -8.0)                         # il punto del luogo sta 8 m dietro la facciata

W, W2 = 9.60, 9.40                                         # mezza facciata, sotto e sopra
Z1, Z2 = 9.23, 14.26                                       # cime dei due ordini
LOGGIA = 8.65                                              # pavimento dietro la cornice, sopra il portico
ARCO = (3.84, 4.86, 2.63)                                  # mezza luce, imposta e freccia dell'arcone
DP = -3.20                                                 # fondo del portico
CC = -3.25                                                 # muro centrale dell'ordine alto


# ---- piccoli attrezzi ----------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def piano(x0, d0, x1, d1):
    """porta il piano di lavoro sul muro che va da (x0, d0) a (x1, d1), da sinistra a destra di chi guarda da fuori: x = metri dal primo punto."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    q = math.hypot(x1 - x0, d1 - d0)
    tx, td = (x1 - x0) / q, (d1 - d0) / q
    kit.frame[:] = [cx + x0 * ux + d0 * nx, cy + x0 * uy + d0 * ny, tx * ux + td * nx, tx * uy + td * ny, -td * ux + tx * nx, -td * uy + tx * ny]
    yield q
    kit.frame[:] = prima


@contextlib.contextmanager
def scarpa(k=0.030, fuori=-0.009):
    """la facciata vera pende: arretra di 3 cm ogni metro d'altezza e scivola appena verso sinistra (misurato su quattro foto)."""
    vera = kit.P

    def storta(x, z, d):
        a, b, c = vera(x, z, d)
        return a + fuori * max(0.0, c), b + k * max(0.0, c), c
    kit.P = storta
    yield
    kit.P = vera


def giro(mat, pl, prof, dietro, lim, k):
    """come corsa(), ma sui fianchi della facciata (oltre x = lim) la modanatura sporge solo k volte quanto davanti, come nel vero."""
    tutto = list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]
    n, v, f = len(tutto), [], []
    linee = [[(math.copysign(lim + (abs(x) - lim) * k, x) if abs(x) > lim else x, d) for x, d in scosta(pl, o)] for o, _ in tutto]
    for i in range(len(pl)):
        v += [kit.P(linee[j][i][0], tutto[j][1], linee[j][i][1]) for j in range(n)]
    for i in range(len(pl) - 1):
        f += [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for j in range(n)]
    kit.add(mat, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]])


def ellisse(a, z, b, n=26, t0=0.0, t1=math.pi):
    return [(a * math.cos(t0 + (t1 - t0) * k / n), z + b * math.sin(t0 + (t1 - t0) * k / n)) for k in range(n + 1)]


def lontana_piena(mat, x0, x1, z0, z1, d0, d1):
    """scatola intera da lontano, visibile anche da dietro."""
    v = [kit.P(x, z, d) for d in (d1, d0) for x, z in rett(x0, x1, z0, z1)]
    scultura.lontano(mat, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[(i + 1) % 4, i, 4 + i, 4 + (i + 1) % 4] for i in range(4)], 1)


def riccio(mat, x, z, r, d0, d1, s=1, giri=1.5):
    """voluta di fronte: rocchetto pieno, spirale in rilievo e occhio."""
    kit.disc(mat, x, z, r * 0.97, d0, d1 - 0.035, 12)
    chiocciola(mat, x, z, r, d1 - 0.06, d1, s, giri, 0.28)
    lontana(mat, [(x + r * math.cos(math.pi * k / 3), z + r * math.sin(math.pi * k / 3)) for k in range(6)], d0, d1)


class Curva:
    """il muro concavo dell'ordine alto: t = metri lungo la curva, dallo spigolo dell'avancorpo al centro; e = sporgenza verso chi guarda."""
    P = scultura.curva([(4.27, 0.0), (4.48, -0.75), (4.35, -1.6), (3.85, -2.3), (3.25, -2.68)], 5)
    T = [0.0]
    for _a, _b in zip(P, P[1:]):
        T.append(T[-1] + math.dist(_a, _b))
    L = T[-1]

    @classmethod
    def punto(cls, t, e=0.0):
        i = max(1, min(len(cls.T) - 1, next((k for k, u in enumerate(cls.T) if u >= t), len(cls.T) - 1)))
        (xa, da), (xb, db) = cls.P[i - 1], cls.P[i]
        ln = cls.T[i] - cls.T[i - 1]
        q = (t - cls.T[i - 1]) / ln

        def nor(j):                                        # normale liscia al nodo j
            a, b = cls.P[max(0, j - 1)], cls.P[min(len(cls.P) - 1, j + 1)]
            m = math.dist(a, b)
            return (b[1] - a[1]) / m, -(b[0] - a[0]) / m
        n0, n1 = nor(i - 1), nor(i)
        nx, nd = n0[0] + (n1[0] - n0[0]) * q, n0[1] + (n1[1] - n0[1]) * q
        m = math.hypot(nx, nd)
        return xa + (xb - xa) * q + e * nx / m, da + (db - da) * q + e * nd / m

    @classmethod
    def velo(cls, mat, s, ts, sotto, sopra, e0, e1):
        """striscia di muro curvo fra due profili (quote ai punti ts), spessa da e0 a e1."""
        v, f, n = [], [], len(ts)
        for t, a, b in zip(ts, sotto, sopra):
            for z, e in ((a, e0), (a, e1), (b, e1), (b, e0)):
                x, d = cls.punto(t, e)
                v.append(kit.P(s * x, z, d))
        f += [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)]
        kit.add(mat, v, f + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])

    @classmethod
    def passi(cls, a, b, n):
        return [a + (b - a) * k / n for k in range(n + 1)]


# ---- ordine basso --------------------------------------------------------------------------------------------------------
DL = 0.08                                                  # sporgenza delle lesene
LESENE = [(-9.43, -8.62), (-4.88, -4.04), (4.04, 4.88), (8.62, 9.43)]
PIANTA1 = [(-W, -0.75), (-W, -0.06), (-9.43, -0.06), (-9.43, DL), (-8.62, DL), (-8.62, 0.0), (-4.88, 0.0), (-4.88, DL), (-4.04, DL), (-4.04, 0.0)]
PIANTA1 += [(-x, d) for x, d in PIANTA1[::-1]]


def ordine_basso():
    a, zi, h = ARCO
    for s in (-1, 1):
        box(CB, *X(s, 4.04, 9.43), -0.5, 8.6, -0.75, 0.0)
        box(CB, *X(s, 9.40, W), -0.5, 9.0, -0.75, -0.06)
    foro = [(-a, 0.0), (a, 0.0)] + ellisse(a, zi, h)
    muro_forato(CB, -4.06, 4.06, -0.5, 8.0, foro, -0.75, 0.0)
    q = random.Random(17)
    n = 31
    for k in range(n):                                     # ghiera di conci, lunghi e corti
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        r = 0.55 + q.uniform(-0.10, 0.09)
        v = []
        for t, e in ((t0, 0.0), (t1, 0.0), (t1, r), (t0, r)):
            nx, nz = h * math.cos(t), a * math.sin(t)
            m = math.hypot(nx, nz)
            g = 0.004 if t == t0 else -0.004
            v.append((a * math.cos(t + g) + e * nx / m, zi + h * math.sin(t + g) + e * nz / m))
        prisma(CA if k % 3 else CB, v, -0.05, 0.012 + 0.006 * (k % 2))
    for s in (-1, 1):                                      # piccola imposta
        x0, x1 = X(s, a - 0.05, 4.06)
        corsa(MO, [(x0, -0.72), (x0, 0.0), (x1, 0.0)] if s > 0 else [(x0, 0.0), (x1, 0.0), (x1, -0.72)], [(0.0, zi - 0.14), (0.03, zi - 0.11), (0.05, zi - 0.05), (0.05, zi)], -0.1)
    for x0, x1 in LESENE:
        box(CB, x0, x1, -0.5, 7.62, -0.1, DL)
        pl = [(x0, -0.05), (x0, DL), (x1, DL), (x1, -0.05)]
        corsa(CB, pl, [(0.06, -0.5), (0.06, 0.45), (0.0, 0.50)], -0.05)
        corsa(MO, pl, [(0.0, 7.44), (0.025, 7.46), (0.025, 7.51), (0.0, 7.53), (0.0, 7.62), (0.04, 7.64), (0.10, 7.72), (0.10, 7.75), (0.14, 7.76), (0.14, 7.86), (0.0, 7.88)], -0.08)
    # trabeazione: tre fasce, fregio liscio, cornice
    giro(MO, PIANTA1, [(0.0, 7.85), (0.0, 7.97), (0.025, 7.98), (0.025, 8.09), (0.05, 8.10), (0.05, 8.20), (0.09, 8.24), (0.11, 8.30), (0.0, 8.32)], -0.3, W, 0.7)
    giro(CB, PIANTA1, [(0.0, 8.31), (0.0, 8.80)], -0.3, W, 0.7)
    giro(MO, PIANTA1, [(0.0, 8.78), (0.04, 8.80), (0.05, 8.86), (0.13, 8.93), (0.13, 8.97), (0.34, 8.99), (0.34, 9.08)], -0.6, W, 0.45)
    giro(SC, PIANTA1, [(0.34, 9.07), (0.37, 9.09), (0.37, 9.12), (0.45, 9.20), (0.45, Z1), (-0.70, Z1 + 0.05)], -0.70, W, 0.45)
    # lampione a braccio sullo spigolo
    tube(FE, (-9.55, 4.25, -0.02), (-10.15, 4.30, 0.10), 0.022, seg=5)
    tube(FE, (-9.60, 3.92, -0.02), (-9.9, 4.27, 0.05), 0.016, seg=5)
    lathe(FE, -10.15, 0.10, 4.33, [(0.0, 0.03), (0.05, 0.10), (0.07, 0.11), (0.09, 0.10)], seg=6)
    lathe(VE, -10.15, 0.10, 4.42, [(0.0, 0.10), (0.34, 0.17)], seg=6)
    lathe(FE, -10.15, 0.10, 4.76, [(0.0, 0.20), (0.03, 0.20), (0.14, 0.08), (0.22, 0.04), (0.30, 0.02)], seg=6)


def volta(x, d):
    """soffitto del portico: botte lungo la via e, ai fianchi, le due lunette che la tagliano."""
    a, b, zi = 4.06, (DP + 0.75) / 2, 4.95
    z = zi + 2.80 * math.sqrt(max(0.0, 1 - (x / a) ** 2))
    y = zi + 1.95 * math.sqrt(max(0.0, 1 - ((d + 0.75 - b) / b) ** 2))
    return max(z, y)


def portico():
    for s in (-1, 1):
        box(CB, *X(s, 4.05, 9.20), -0.5, LOGGIA - 0.05, DP - 0.35, -0.70)
        # peduccio nell'angolo di fondo
        lathe(MO, s * 4.02, DP + 0.03, 4.62, [(0.0, 0.03), (0.12, 0.10), (0.20, 0.13), (0.24, 0.20), (0.32, 0.20)], seg=8)
    box(CB, -4.1, 4.1, -0.5, 8.0, DP - 0.35, DP)
    n, m = 28, 14                                          # volta: il sotto è la superficie, il sopra è piatto
    xs = [-4.06 * math.cos(math.pi * i / n) for i in range(n + 1)]
    ds = [DP + (-0.72 - DP) * (1 - math.cos(math.pi * j / m)) / 2 for j in range(m + 1)]
    v = [kit.P(x, volta(x, d), d) for d in ds for x in xs] + [kit.P(x, 8.3, d) for d in ds for x in xs]
    o, r = (n + 1) * (m + 1), n + 1
    f = [[j * r + i, j * r + i + 1, (j + 1) * r + i + 1, (j + 1) * r + i] for j in range(m) for i in range(n)]
    f += [[o + k for k in q[::-1]] for q in f]
    for j in range(m):
        for i in (0, n):
            f.append([j * r + i, (j + 1) * r + i, o + (j + 1) * r + i, o + j * r + i])
    for i in range(n):
        for j in (0, m):
            f.append([j * r + i, j * r + i + 1, o + j * r + i + 1, o + j * r + i])
    kit.add(CB, v, f)
    # pavimento e due gradini
    box(GR, -4.06, 4.06, -0.4, 0.29, DP - 0.05, -0.12)
    box(GR, -3.95, 3.95, -0.4, 0.29, -0.3, 0.02)
    box(GR, -4.03, 4.03, -0.4, 0.145, -0.3, 0.36)
    portale()


def portale():
    f = DP
    z0, z1, w = 0.26, 3.63, 0.86
    # battenti a riquadri
    lontana(LE, rett(-w, w, z0, z1), 0, f + 0.05, False)
    box(BU, -w, w, z0, z1, f - 0.02, f + 0.01)
    for q in (-1, 1):
        box(LE, *sorted((q * 0.008, q * w)), z0, z1, f - 0.02, f + 0.04)
        for a0, a1 in ((0.42, 1.32), (1.45, 2.42), (2.55, 3.10), (3.22, 3.55)):
            box(LE, *sorted((q * 0.12, q * 0.74)), a0, a1, f, f + 0.065)
            box(LE, *sorted((q * 0.20, q * 0.66)), a0 + 0.08, a1 - 0.08, f, f + 0.09)
    box(LE, -0.045, 0.045, z0, z1, f, f + 0.07)
    # mostra a due fasce, coi fianchi
    for q in (-1, 1):
        box(MO, *sorted((q * w, q * 1.08)), z0, z1, f - 0.02, f + 0.17)
        box(MO, *sorted((q * 1.08, q * 1.18)), z0, z1 + 0.32, f - 0.02, f + 0.21)
        box(CB, *sorted((q * 1.18, q * 1.55)), z0, 4.02, f - 0.02, f + 0.12)
        box(MO, *sorted((q * 1.14, q * 1.60)), 0.20, 0.62, f - 0.02, f + 0.25)
        # mensola con le volute
        box(MO, *sorted((q * 1.22, q * 1.52)), 3.36, 4.02, f, f + 0.22)
        box(MO, *sorted((q * 1.18, q * 1.56)), 3.30, 3.38, f, f + 0.28)
        for x in (1.27, 1.47):
            riccio(MO, q * x, 3.28, 0.075, f, f + 0.24, q)
    box(MO, -1.08, 1.08, z1, z1 + 0.22, f - 0.02, f + 0.17)
    box(MO, -1.18, 1.18, z1 + 0.22, z1 + 0.32, f - 0.02, f + 0.21)
    # trabeazione con i risalti sulle mensole
    t = [(-1.56, f - 0.02), (-1.56, f + 0.24), (-1.18, f + 0.24), (-1.18, f + 0.16), (1.18, f + 0.16), (1.18, f + 0.24), (1.56, f + 0.24), (1.56, f - 0.02)]
    corsa(MO, t, [(0.0, 3.99), (0.03, 4.02), (0.03, 4.08), (0.0, 4.09), (0.0, 4.34), (0.05, 4.37), (0.08, 4.42)], -0.1)
    corsa(MO, t, [(0.08, 4.41), (0.20, 4.44), (0.20, 4.52), (0.27, 4.59), (0.27, 4.63), (-0.1, 4.67)], -0.1)
    # timpano spezzato: due spezzoni d'arco
    for q in (-1, 1):
        linea = [(q * (1.82 - 0.77 * k / 6), 4.66 + 0.74 * math.sin(math.pi / 2 * (k / 6) ** 0.8)) for k in range(7)]
        linea = linea if q < 0 else linea[::-1]
        sagoma(MO, linea, [(-0.16, 0.18), (-0.10, 0.22), (-0.10, 0.28), (0.0, 0.40), (0.03, 0.40)], f, -0.02)
        giu = [(x, 4.64) for x, _ in linea[::-1]]
        prisma(CB, [(x, z - 0.1) for x, z in linea] + giu, f - 0.02, f + 0.12)
    # traccia dell'arco cieco sopra la porta
    arco(CA, 0.0, 4.64, 1.02, 1.12, 0.22, f - 0.02, f + 0.018, n=16)


# ---- ordine alto ---------------------------------------------------------------------------------------------------------
_mezza = [(W2, -0.75), (W2, 0.0), (9.38, 0.0), (9.38, DL), (8.70, DL), (8.70, 0.0), (5.0, 0.0), (5.0, DL), (4.25, DL)] + [p for p in Curva.P[:-1]]
_mezza += [(3.25, -2.68), (3.21, -2.60), (2.50, -3.08), (2.50, CC)]
PIANTA2 = [(-x, d) for x, d in _mezza] + _mezza[::-1]
APERTURA = (2.05, 0.60, 10.25)                             # arco nel muro curvo: mezzo, raggio, imposta


def capitello_ionico(c, w, z, d):
    """fascia bassa fra due volute, sul filo della lesena larga 2w."""
    pl = [(c - w, d - 0.1), (c - w, d), (c + w, d), (c + w, d - 0.1)]
    corsa(MO, pl, [(0.0, z), (0.03, z + 0.02), (0.03, z + 0.06), (0.0, z + 0.08), (0.02, z + 0.12), (0.07, z + 0.18), (0.07, z + 0.24)], -0.05)
    corsa(MO, pl, [(0.09, z + 0.23), (0.11, z + 0.25), (0.11, z + 0.31), (0.0, z + 0.33)], -0.05)
    for q in (-1, 1):
        riccio(MO, c + q * (w + 0.02), z + 0.13, 0.115, d - 0.10, d + 0.10, -q)


def vaso(x, d, z, h, k=1.0):
    """vaso di coronamento: dado, piede, pancia a pera, collo e palla in cima."""
    r = 0.235 * k * h / 1.35
    box(MO, x - r * 0.95, x + r * 0.95, z, z + 0.10 * h, d - r * 0.95, d + r * 0.95)
    p = [(0.10, 0.62), (0.15, 0.78), (0.19, 0.55), (0.23, 0.50), (0.29, 0.80), (0.38, 1.06), (0.46, 1.05), (0.54, 0.80), (0.61, 0.58), (0.66, 0.54), (0.68, 0.74), (0.72, 0.74), (0.75, 0.50), (0.80, 0.72), (0.86, 0.78), (0.93, 0.58), (0.98, 0.25), (1.0, 0.02)]
    lathe(MO, x, d, z, [(a * h, b * r) for a, b in p], seg=12)
    lontano_tornito(MO, x, d, [(z, 0.6 * r), (z + 0.42 * h, 1.05 * r), (z + 0.66 * h, 0.55 * r), (z + 0.84 * h, 0.8 * r), (z + h, 0.1 * r)], 5)


def parapetto(s):
    """balaustra cieca fra due piedistalli con la specchiatura."""
    a, b = X(s, 5.05, 8.55)
    box(CA, *X(s, 4.20, W2), Z1 - 0.3, 10.5, -0.75, -0.20)
    box(SC, a - 0.05, b + 0.05, 9.30, 10.12, -0.22, -0.185)
    box(MO, a - 0.1, b + 0.1, Z1 - 0.1, 9.36, -0.3, 0.05)
    n = 11
    for k in range(n):
        x = a + (b - a) * (k + 0.5) / n
        rotto = k == (2 if s < 0 else 7)
        if rotto:
            box(CA, x - 0.13, x + 0.13, 9.34, 10.12, -0.22, -0.02)
            continue
        for z0, z1 in ((9.34, 9.46), (9.99, 10.12)):
            box(MO, x - 0.125, x + 0.125, z0, z1, -0.22, 0.02)
        lathe(MO, x, -0.10, 9.46, [(0.0, 0.115), (0.05, 0.12), (0.07, 0.085), (0.12, 0.12), (0.19, 0.152), (0.27, 0.152), (0.34, 0.12), (0.39, 0.085), (0.41, 0.085), (0.43, 0.12), (0.53, 0.135)], seg=8)
        lontana(MO, [(x - 0.12, 9.36), (x + 0.12, 9.36), (x + 0.15, 9.66), (x + 0.10, 9.86), (x + 0.13, 10.1), (x - 0.13, 10.1), (x - 0.10, 9.86), (x - 0.15, 9.66)], -0.14, 0.0)
    corsa(MO, [(a - 0.05, -0.02), (b + 0.05, -0.02)], [(0.0, 10.11), (0.04, 10.13), (0.04, 10.24), (0.08, 10.27), (0.12, 10.34), (0.12, 10.39), (-0.18, 10.42)], -0.2)
    for x0, x1 in (X(s, 4.10, 5.0), X(s, 8.60, 9.45)):
        est = (x0 > 9 or x1 > 9 or x0 < -9)
        solido(MO, rett(x0, x1, Z1 - 0.1, 10.14), [(rett(x0 + 0.15, x1 - 0.15, 9.50, 10.02), 0.09)], -0.75 if est else -0.5, 0.13)
        solido(MO, rett(x0 + 0.20, x1 - 0.20, 9.55, 9.97), [], 0.05, 0.115)
        pl = [(x0, -0.5), (x0, 0.13), (x1, 0.13), (x1, -0.5)]
        corsa(MO, pl, [(0.05, Z1 - 0.1), (0.05, 9.34), (0.0, 9.38)], -0.1)
        corsa(MO, pl, [(0.0, 10.10), (0.03, 10.12), (0.03, 10.17), (0.10, 10.28), (0.12, 10.36), (0.12, 10.43), (-0.12, 10.47)], -0.2)


def palma(x, z, d, s):
    """ramo di palma del bassorilievo: gambo curvo e foglioline."""
    gambo = [(x + s * (0.10 + 0.40 * u ** 1.3), z + 1.02 * u) for u in (k / 8 for k in range(9))]
    nastro(OR, gambo, 0.05, d - 0.02, d + 0.07)
    for k in range(1, 9):
        gx, gz = gambo[k]
        for q, inc in ((1, 0.55), (-1, 2.0)):
            u = inc if s > 0 else math.pi - inc
            ln = 0.21 - 0.010 * k
            cx, cz, nx, nz = math.cos(u), math.sin(u), -math.sin(u), math.cos(u)
            prisma(OR, [(gx, gz), (gx + 0.5 * ln * cx + 0.035 * nx, gz + 0.5 * ln * cz + 0.035 * nz), (gx + ln * cx, gz + ln * cz), (gx + 0.5 * ln * cx - 0.035 * nx, gz + 0.5 * ln * cz - 0.035 * nz)], d - 0.02, d + 0.045 + 0.02 * (k % 2))


def riquadro(s):
    """cornice con la testa ad arco e, dentro, la fiaccola fra due palme sull'archetto a volute."""
    c = s * 6.82
    r = lambda w, z0, z1, f: [(c - w, z0), (c + w, z0), (c + w, z1)] + [(c + (w - 0.13) * math.cos(math.pi * k / 10), z1 + f * math.sin(math.pi * k / 10)) for k in range(11)] + [(c - w, z1)]
    dentro, fuori = r(0.62, 11.06, 12.80, 0.24), r(0.83, 10.88, 12.98, 0.30)
    muro_forato(CA, *X(s, 5.6, 8.05), 10.4, 13.6, dentro, -0.45, 0.0)
    box(CA, c - 0.7, c + 0.7, 10.95, 13.15, -0.5, -0.14)
    anello(MO, dentro, fuori, [(0.0, -0.10), (0.0, 0.03), (0.25, 0.06), (0.30, 0.03), (0.62, 0.05), (0.70, 0.10), (1.0, 0.10), (1.0, -0.05)])
    d = -0.14
    for t in ([(-0.55, 11.08), (-0.30, 11.08), (0.0, 11.36), (0.30, 11.08), (0.55, 11.08), (0.42, 11.62), (0.15, 11.52), (-0.15, 11.52), (-0.42, 11.62)],
              [(-0.12, 11.5), (0.12, 11.5), (0.24, 12.4), (0.0, 12.97), (-0.24, 12.4)], [(-0.14, 11.55), (-0.33, 12.40), (-0.58, 12.40), (-0.45, 11.95)], [(0.14, 11.55), (0.45, 11.95), (0.58, 12.40), (0.33, 12.40)]):
        lontana(OR, [(c + x, z) for x, z in t], d, d + 0.12)
    arco(OR, c, 11.08, 0.46, 0.42, 0.17, d - 0.02, d + 0.13, n=14)
    arco(OR, c, 11.08, 0.40, 0.36, 0.05, d, d + 0.165, n=14)
    for q in (-1, 1):
        riccio(OR, c + q * 0.50, 11.20, 0.12, d - 0.02, d + 0.13, q)
        nastro(OR, [(c + q * 0.30, 11.42), (c + q * 0.42, 11.50), (c + q * 0.56, 11.44)], [0.06, 0.13, 0.05], d - 0.02, d + 0.12)
        kit.ball(OR, c + q * 0.36, 11.61, d + 0.05, 0.085, 7)
        palma(c, 11.50, d, q)
    lathe(OR, c, d + 0.02, 11.46, [(0.0, 0.17), (0.06, 0.19), (0.12, 0.12), (0.30, 0.13), (0.62, 0.17), (0.86, 0.20), (0.92, 0.25), (0.99, 0.25), (1.03, 0.16), (1.12, 0.13), (1.20, 0.16), (1.34, 0.13), (1.46, 0.07), (1.52, 0.015)], seg=12, squash=0.62)
    for k in range(5):                                     # scanalature della fiaccola
        x = c + (k - 2) * 0.062
        tube(OR, (x, 11.80, d + 0.125 - 0.02 * abs(k - 2)), (x + (k - 2) * 0.016, 12.34, d + 0.145 - 0.02 * abs(k - 2)), 0.017, seg=4)


def fastigio(s):
    """timpanetto mosso sopra l'avancorpo, fra due riccioli, con la palmetta in cima."""
    c = s * 6.80
    m = [(0.0, 15.62), (0.30, 15.58), (0.55, 15.46), (0.73, 15.25), (0.84, 15.00), (0.98, 14.80), (1.22, 14.66), (1.52, 14.60)]
    linea = [(c - x, z) for x, z in m[::-1]] + [(c + x, z) for x, z in m[1:]]
    prisma(CA, linea + [(c + 1.52, Z2 - 0.1), (c - 1.52, Z2 - 0.1)], -0.52, -0.08)
    sagoma(MO, linea, [(-0.09, 0.02), (-0.05, 0.05), (-0.05, 0.09), (0.03, 0.12), (0.05, 0.12)], -0.08, -0.48)
    for q in (-1, 1):
        riccio(MO, c + q * 1.64, 14.68, 0.20, -0.50, 0.03, q)
        box(MO, *sorted((c + q * 1.45, c + q * 1.80)), Z2 - 0.05, 14.50, -0.50, 0.0)
    kit.disc(MO, c, 15.62, 0.10, -0.32, 0.05, 8)
    for k in range(5):
        u = math.pi * (0.5 + 0.21 * (k - 2))
        l = 0.27 if k == 2 else 0.23
        tube(MO, (c, 15.62, -0.10), (c + l * math.cos(u), 15.62 + l * math.sin(u), -0.05), 0.045, 0.06, seg=6)
    for q in (-1, 1):
        riccio(MO, c + q * 0.17, 15.56, 0.10, -0.25, 0.08, q)
    vaso(s * 9.12, -0.33, Z2, 1.34)
    vaso(s * 4.58, -0.30, Z2, 1.34)


def orecchie(s):
    """i riccioli che sporgono dallo spigolo esterno."""
    x = W2 - 0.03
    for z, r in ((10.52, 0.20), (11.22, 0.13), (11.95, 0.13), (12.62, 0.13)):
        riccio(MO, s * (x + r * 0.80), z, r, -0.62, -0.10, s, 1.3)
        nastro(MO, [(s * x, z + r * 1.9), (s * (x + 0.10), z + r * 1.5), (s * (x + r * 0.9), z + r * 0.8)], [0.06, 0.10, 0.12], -0.60, -0.12)
        prisma(MO, [(s * x, z - r * 2.0), (s * (x + r * 1.2), z - r * 0.4), (s * x, z)], -0.58, -0.14)


def avancorpo(s):
    parapetto(s)
    for x0, x1 in (X(s, 4.27, 5.62), X(s, 8.03, W2)):
        box(CA, x0, x1, 10.3, 14.0, -0.75, 0.0)
    box(CA, *X(s, 5.6, 8.05), 13.55, 14.0, -0.75, 0.0)
    box(IN, *X(s, 4.60, W2 - 0.02), LOGGIA - 0.1, 14.0, -0.80, -0.44)
    for x0, x1 in (X(s, 4.25, 5.0), X(s, 8.70, 9.38)):
        box(CA, x0, x1, 10.4, 13.2, -0.1, DL)
        capitello_ionico((x0 + x1) / 2, (x1 - x0) / 2, 13.10, DL)
    riquadro(s)
    orecchie(s)
    fastigio(s)


def curva(s):
    """muro concavo con l'arco passante sulla loggia, timpanetto a cuspide e vaso."""
    c, r, zi = APERTURA
    C, spess = Curva, -0.55
    alto = lambda ts: [14.0] * len(ts)
    for a, b, n in ((0.0, c - r, 7), (c + r, C.L, 4)):
        ts = C.passi(a, b, n)
        C.velo(CA, s, ts, [LOGGIA - 0.1] * len(ts), alto(ts), spess, 0.0)
        ts = [t for t in ts if t > 0.35]
        C.velo(IN, s, ts, [LOGGIA - 0.1] * len(ts), alto(ts), spess - 0.04, spess + 0.02)
    ts = [c - r * math.cos(math.pi * k / 12) for k in range(13)]
    zs = [zi + r * math.sin(math.pi * k / 12) for k in range(13)]
    C.velo(CA, s, ts, zs, alto(ts), spess, 0.0)
    C.velo(IN, s, ts, zs, alto(ts), spess - 0.04, spess + 0.02)
    # timpanetto a cuspide coi fianchi incavati
    prof = [(0.0, 16.25), (0.12, 16.02), (0.28, 15.62), (0.50, 15.20), (0.77, 14.85), (1.02, 14.64)]
    pt = [(2.10 - x, z) for x, z in prof[::-1]] + [(2.10 + x, z) for x, z in prof[1:]]
    ts, zt = [p[0] for p in pt], [p[1] for p in pt]
    C.velo(CA, s, ts, [Z2 - 0.1] * len(ts), zt, -0.48, -0.10)
    C.velo(MO, s, ts, [z - 0.05 for z in zt], [z + 0.05 for z in zt], -0.50, 0.0)
    C.velo(MO, s, ts, [z - 0.10 for z in zt], [z - 0.04 for z in zt], -0.30, -0.05)

    def su(t, z, e=-0.2):
        x, d = C.punto(t, e)
        return s * x, z, d
    for q in (-1, 1):
        for x, z, g in ((0.94, 14.84, 0.16), (0.72, 15.06, 0.09), (0.56, 15.26, 0.11), (0.41, 15.54, 0.09), (0.30, 15.80, 0.10)):      # riccioli e foglie rampanti
            (xa, za, da), (xb, _, db) = su(2.10 + q * x, z, -0.42), su(2.10 + q * x, z, 0.02)
            tube(MO, (xa, za, da), (xb, za, db), g, seg=9)
            tube(MO, su(2.10 + q * x, z, -0.2), su(2.10 + q * (x + g * 1.1), z + g * 1.25, -0.2), g * 0.55, g * 0.35, seg=6)
    for q in (-1, 0, 1):                                   # trifoglio in cima
        x, z, d = su(2.10 + 0.17 * q, 16.27 if q else 16.41)
        kit.ball(MO, x, z, d, 0.13, 8)
    x, z, d = su(2.10, 16.2)
    lathe(MO, x, d, 16.02, [(0.0, 0.10), (0.12, 0.13), (0.25, 0.10)], seg=8)
    vaso(s * 3.24, -2.98, Z2, 1.85, 0.86)


def lesena_obliqua(s):
    p, q = ((2.54, -3.14), (3.25, -2.66)) if s > 0 else ((-3.25, -2.66), (-2.54, -3.14))      # da sinistra a destra di chi guarda
    with piano(*p, *q) as l:
        box(CA, -0.05, l + 0.05, LOGGIA - 0.1, 14.0, -0.6, -0.02)
        box(IN, -0.10, l + 0.10, LOGGIA - 0.1, 14.0, -0.68, -0.5)
        box(CA, 0.0, l, LOGGIA, 13.2, -0.3, DL - 0.01)
        box(MO, -0.02, l + 0.02, LOGGIA, 9.1, -0.3, DL + 0.04)
        capitello_ionico(l / 2, l / 2, 13.10, DL - 0.01)


def centro():
    z0, zi = 10.15, 11.36
    luce = [(-1.16, z0), (1.16, z0), (1.16, zi - 0.10), (0.90, zi - 0.10)] + ellisse(0.86, zi, 0.52, 14) + [(-0.90, zi - 0.10), (-1.16, zi - 0.10)]
    bordo = [(-1.36, z0 - 0.02), (1.36, z0 - 0.02), (1.36, zi + 0.14), (1.14, zi + 0.14)] + ellisse(1.08, zi + 0.02, 0.74, 14, 0.16, math.pi - 0.16) + [(-1.14, zi + 0.14), (-1.36, zi + 0.14)]
    muro = rett(-2.62, 2.62, LOGGIA - 0.1, 14.0)
    solido(CA, muro, [(luce, None)], CC - 0.69, CC)
    solido(IN, muro, [(luce, None)], CC - 0.74, CC - 0.68)
    anello(MO, luce, bordo, [(0.0, CC - 0.30), (0.0, CC + 0.05), (0.3, CC + 0.09), (0.5, CC + 0.05), (1.0, CC + 0.08), (1.0, CC - 0.1)])
    prisma(VE, [(x * 1.02, z) for x, z in luce], CC - 0.42, CC - 0.36)
    for x in (-0.80, -0.40, 0.0, 0.40, 0.80):
        box(FE, x - 0.02, x + 0.02, z0, zi - 0.12 + 0.62 * math.sqrt(1 - (x / 0.87) ** 2), CC - 0.38, CC - 0.33)
    for z in (10.62, 11.10):
        w = 1.16
        box(FE, -w, w, z - 0.02, z + 0.02, CC - 0.38, CC - 0.33)
    # trabeazione, una sola linea da un capo all'altro
    giro(MO, PIANTA2, [(0.0, 13.43), (0.0, 13.53), (0.025, 13.54), (0.025, 13.64), (0.07, 13.70), (0.08, 13.75), (0.0, 13.77)], -0.3, W2, 0.7)
    giro(CA, PIANTA2, [(0.0, 13.76), (0.0, 14.0)], -0.3, W2, 0.7)
    giro(MO, PIANTA2, [(0.0, 13.98), (0.04, 14.0), (0.05, 14.04), (0.10, 14.08), (0.22, 14.10), (0.22, 14.16)], -0.5, W2, 0.65)
    giro(SC, PIANTA2, [(0.22, 14.15), (0.24, 14.16), (0.30, 14.22), (0.30, Z2), (-0.55, Z2 + 0.04)], -0.55, W2, 0.65)


def tronco(mat, x, d, z0, z1, a, b):
    """piramide tronca a base quadrata: mezzo lato a sotto, b sopra."""
    v = [kit.P(x + i * r, z, d + j * r) for z, r in ((z0, a), (z1, b)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(mat, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def braccio(s, zc, d):
    """mezzo stemma dei francescani: l'avambraccio sale dal basso, incrocia l'altro e apre la mano."""
    pts = scultura.curva([(-s * 0.36, zc - 0.27), (-s * 0.17, zc - 0.27), (0.0, zc - 0.10), (s * 0.12, zc + 0.08), (s * 0.24, zc + 0.12), (s * 0.31, zc + 0.02)], 3)
    n = len(pts)
    nastro(OR, pts, [0.17 - 0.09 * k / (n - 1) for k in range(n)], d - 0.05, d + (0.055 if s > 0 else 0.035))


def attico():
    zt, w, f = 17.40, 2.50, CC - 0.05
    box(CA, -w, w, Z2 - 0.1, zt, CC - 0.70, f)
    box(IN, -w + 0.02, w - 0.02, Z2, zt - 0.05, CC - 0.74, CC - 0.68)
    # medaglione a otto lati
    zc = 15.47
    ott = lambda a, b, t: [(-a + t, zc - b), (a - t, zc - b), (a, zc - b + t), (a, zc + b - t), (a - t, zc + b), (-a + t, zc + b), (-a, zc + b - t), (-a, zc - b + t)]
    anello(MO, ott(0.68, 0.80, 0.36), ott(0.86, 0.98, 0.41), [(0.0, f - 0.1), (0.0, f + 0.06), (0.35, f + 0.10), (0.5, f + 0.05), (1.0, f + 0.09), (1.0, f - 0.05)])
    d = f
    lontana(OR, [(0.6 * math.cos(math.pi * k / 5), zc + 0.7 * math.sin(math.pi * k / 5)) for k in range(10)], d, d + 0.09)
    e = lambda a, b, n=24: [(a * math.cos(2 * math.pi * k / n), zc + b * math.sin(2 * math.pi * k / n)) for k in range(n)]
    prisma(CA, e(0.46, 0.50), d - 0.02, d + 0.03)
    anello(OR, e(0.42, 0.46), e(0.56, 0.66), [(0.0, d), (0.0, d + 0.07), (0.4, d + 0.12), (1.0, d + 0.07), (1.0, d)])
    for u, r, s in ((0.45, 0.12, 1), (1.05, 0.13, -1), (-0.55, 0.12, -1), (-1.10, 0.12, 1)):
        for q in (-1, 1):
            riccio(OR, q * 0.55 * math.cos(u), zc + 0.66 * math.sin(u), r, d, d + 0.12, q * s, 1.2)
    nastro(CA, [(0.0, zc - 0.42), (0.0, zc + 0.44)], 0.055, d, d + 0.065)
    nastro(CA, [(-0.17, zc + 0.27), (0.17, zc + 0.27)], 0.055, d, d + 0.06)
    braccio(1, zc - 0.03, d + 0.05)
    braccio(-1, zc - 0.03, d + 0.05)
    # trabeazione dell'attico
    pl = [(-w, CC - 0.70), (-w, f), (w, f), (w, CC - 0.70)]
    corsa(MO, pl, [(0.0, 16.50), (0.03, 16.52), (0.03, 16.62), (0.06, 16.63), (0.06, 16.74), (0.12, 16.80), (0.12, 16.86), (0.0, 16.88)], -0.2)
    corsa(MO, pl, [(0.0, 16.98), (0.06, 17.02), (0.10, 17.10), (0.30, 17.14), (0.30, 17.22)], -0.2)
    corsa(SC, pl, [(0.30, 17.21), (0.36, 17.26), (0.42, 17.34), (0.42, zt), (-0.6, zt + 0.04)], -0.6)
    # frontone curvo
    a, h = 2.0, 1.35
    R = (a * a + h * h) / (2 * h)
    t0 = math.asin(a / R)
    linea = [(R * math.sin(-t0 + 2 * t0 * k / 16), zt + h - R + R * math.cos(-t0 + 2 * t0 * k / 16)) for k in range(17)]
    prisma(CA, [(x, z - 0.04) for x, z in linea] + [(a, zt - 0.05), (-a, zt - 0.05)], CC - 0.68, f - 0.02)
    sagoma(MO, linea, [(-0.42, 0.02), (-0.40, 0.06), (-0.30, 0.06), (-0.27, 0.11), (-0.20, 0.11), (-0.17, 0.27), (-0.10, 0.27)], f, -0.2)
    sagoma(SC, linea, [(-0.11, 0.27), (-0.03, 0.36), (0.0, 0.36), (0.03, -0.60)], f, -0.62)
    for q in (-1, 1):
        # obelisco
        x, dd = q * 2.45, CC - 0.28
        box(MO, x - 0.27, x + 0.27, zt, zt + 0.12, dd - 0.27, dd + 0.27)
        tronco(MO, x, dd, zt + 0.10, zt + 0.17, 0.33, 0.33)
        tronco(MO, x, dd, zt + 0.17, zt + 1.05, 0.27, 0.065)
        lathe(MO, x, dd, zt + 1.03, [(0.0, 0.07), (0.05, 0.10), (0.12, 0.10), (0.18, 0.06), (0.24, 0.01)], seg=8)
        # ali: ricciolo alto, ricciolo basso e spezzone di timpano
        riccio(MO, q * 2.66, 16.22, 0.17, CC - 0.55, f - 0.02, q)
        riccio(MO, q * 2.78, 15.12, 0.26, CC - 0.55, f - 0.02, -q)
        nastro(MO, [(q * 2.52, 16.48), (q * 2.74, 16.36), (q * 2.60, 15.95), (q * 2.56, 15.60), (q * 2.66, 15.38), (q * 2.92, 15.30)], [0.08, 0.10, 0.16, 0.18, 0.18, 0.12], CC - 0.52, f - 0.03)
        for z in (15.85, 15.65, 15.48):
            kit.ball(MO, q * 2.68, z, CC - 0.25, 0.085, 6)
        linea2 = [(q * (3.18 - 1.05 * k / 6), 14.48 + 0.72 * math.sin(math.pi / 2 * k / 6)) for k in range(7)]
        linea2 = linea2 if q < 0 else linea2[::-1]
        sagoma(MO, linea2, [(-0.20, 0.10), (-0.12, 0.16), (-0.12, 0.24), (0.0, 0.34), (0.03, 0.34)], CC, -0.30)
        prisma(CA, [(x_, z - 0.1) for x_, z in linea2] + [(x_, Z2) for x_, _ in linea2[::-1]], CC - 0.3, CC + 0.05)
    # croce su un piedino di foglie
    dd = CC - 0.25
    lathe(OR, 0.0, dd, 18.60, [(0.0, 0.34), (0.10, 0.36), (0.18, 0.26), (0.28, 0.20), (0.40, 0.22), (0.50, 0.12)], seg=8)
    box(MO, -0.10, 0.10, 19.05, 19.86, dd - 0.08, dd + 0.08)
    box(MO, -0.28, 0.28, 19.44, 19.64, dd - 0.08, dd + 0.08)
    for x, z, ax, az in ((0.0, 19.86, 0, 1), (-0.28, 19.54, -1, 0), (0.28, 19.54, 1, 0)):       # bracci a trifoglio
        for q in (-1, 0, 1):
            kit.disc(MO, x + 0.09 * q * az + 0.075 * ax * (q == 0), z + 0.09 * q * ax * ax + 0.075 * az * (q == 0), 0.085, dd - 0.075, dd + 0.075, 8)
    lontana_piena(MO, -0.10, 0.10, 18.9, 20.0, dd - 0.08, dd + 0.08)
    lontana_piena(MO, -0.42, 0.42, 19.44, 19.64, dd - 0.08, dd + 0.08)
    lontano_tornito(OR, 0.0, dd, [(18.6, 0.34), (19.1, 0.15)], 5)


# ---- la chiesa dietro lo schermo ----------------------------------------------------------------------------------------
NAVATA, BASSA, ZC = 10.6, 7.0, 9.96                       # terrazza della navata, delle navatelle, cappella
CAP = [(10.40, -1.70), (14.05, -1.95), (17.10, -4.06), (17.10, -8.90), (14.00, -10.80)]


def chiesa():
    f = DP - 0.40
    # loggia sopra il portico e ali dietro gli avancorpi
    box(TT, -9.25, 9.25, LOGGIA - 0.35, LOGGIA, f - 0.1, -0.5)
    box(IN, -9.50, -4.3, -0.5, LOGGIA + 0.05, f, -0.74)
    box(IN, 4.3, 9.34, -0.5, LOGGIA - 0.02, f, -0.74)
    box(IN, -9.50, -9.20, LOGGIA, LOGGIA + 0.95, f, -0.74)
    box(IN, -9.50, -5.0, LOGGIA, LOGGIA + 0.95, f, f + 0.3)
    box(IN, 4.0, 9.35, LOGGIA - 0.1, 9.75, f, f + 0.3)
    # navata: smussata dietro come nella pianta, col muretto di traverso
    box(IN, -5.2, 3.9, -0.5, LOGGIA - 0.02, f - 1.2, f)
    f = -4.75                                              # la navata comincia dietro lo schermo
    nav = [(-5.2, f), (3.9, f), (3.9, -44.4), (-4.1, -44.4), (-5.2, -43.8)]
    lastra(IN, nav, -0.5, NAVATA - 0.02)
    lastra(TT, scultura.allarga([(x, d) for x, d in nav[::-1]], -0.02), NAVATA - 0.06, NAVATA)
    for p, q in (((-5.2, -43.8), (-5.2, f)), ((3.9, f), (3.9, -44.4)), ((3.9, -44.4), (-4.1, -44.4)), ((-4.1, -44.4), (-5.2, -43.8))):
        with piano(*p, *q) as l:
            box(IN, 0.0, l, NAVATA - 0.1, NAVATA + 0.35, -0.30, 0.0)
            box(TT, -0.03, l + 0.03, NAVATA + 0.35, NAVATA + 0.43, -0.33, 0.05)
    box(IN, -5.0, 3.7, NAVATA, NAVATA + 0.45, -31.8, -31.4)
    # finestre alte della navata, quasi quadrate, sopra le navatelle
    for y in (9.0, 15.0, 21.0, 27.0):
        for p, q, c in (((3.9, 0.0), (3.9, -40.0), y), ((-5.2, -40.0), (-5.2, 0.0), 40.0 - y)):
            with piano(*p, *q):
                box(VE, c - 0.55, c + 0.55, 8.35, 9.65, -0.05, 0.012)
                for x in (c - 0.60, c + 0.55):
                    box(MO, x, x + 0.05, 8.28, 9.72, -0.05, 0.03)
                box(MO, c - 0.65, c + 0.65, 8.26, 8.35, -0.05, 0.06)
    # testata: due finestrelle una sull'altra
    with piano(3.9, -44.4, -4.1, -44.4):
        for z in (4.6, 7.6):
            box(BU, 3.70, 4.40, z, z + 1.0, -0.05, 0.012)
            box(MO, 3.60, 4.50, z - 0.10, z, -0.05, 0.07)
    # navatella nord
    f = DP - 0.40
    nord = [(-9.50, f), (-5.1, f), (-5.1, -43.8), (-8.3, -41.4), (-9.30, -37.9)]
    lastra(IN, nord, -0.5, BASSA - 0.02)
    lastra(TT, nord, BASSA - 0.06, BASSA)
    for p, q in (((-9.30, -37.9), (-9.50, f)), ((-8.3, -41.4), (-9.30, -37.9)), ((-5.1, -43.8), (-8.3, -41.4))):
        with piano(*p, *q) as l:
            box(IN, 0.0, l, BASSA - 0.1, BASSA + 0.35, -0.30, 0.0)
            box(TT, -0.03, l + 0.03, BASSA + 0.35, BASSA + 0.43, -0.33, 0.05)
    with piano(-9.30, -37.9, -9.50, f):
        for c in (6.0, 12.5, 19.0, 25.5):
            box(BU, c - 0.40, c + 0.40, 4.6, 5.7, -0.05, 0.012)
            box(MO, c - 0.50, c + 0.50, 4.48, 4.60, -0.05, 0.08)
        box(LE, 29.6, 30.7, 0.0, 2.35, -0.05, 0.03)
        lontana(LE, rett(29.6, 30.7, 0.0, 2.35), 0, 0.03, False)
        for a, b, z0, z1 in ((29.45, 29.6, 0.0, 2.5), (30.7, 30.85, 0.0, 2.5), (29.45, 30.85, 2.35, 2.5)):
            box(MO, a, b, z0, z1, -0.05, 0.06)
    for y in (7.0, 13.0, 19.0, 25.0):                      # dorsi delle volte che affiorano sul tetto
        prisma_y(TT, -7.35, 1.55, 0.42, BASSA - 0.02, y - 2.3, y + 2.3)
    box(IN, -9.2, -5.1, BASSA, BASSA + 0.6, -31.2, -30.9)
    # cappelle a sud
    lastra(IN, [(3.8, f), (9.35, f), (9.35, -3.7), (7.9, -10.8), (7.7, -26.8), (7.7, -41.3), (6.9, -41.4), (6.9, -44.0), (3.8, -44.0)], -0.5, BASSA)
    box(TT, 3.8, 7.72, BASSA - 0.02, BASSA + 0.06, -41.3, -10.0)
    box(IN, 7.6, 11.7, -0.5, BASSA - 0.8, -37.4, -27.0)
    box(TT, 7.6, 11.76, BASSA - 0.82, BASSA - 0.72, -37.46, -26.94)
    box(IN, 4.6, 7.0, BASSA, BASSA + 2.1, -14.6, -11.6)    # gabbiotto della scala
    box(TT, 4.54, 7.06, BASSA + 2.1, BASSA + 2.2, -14.66, -11.54)


def prisma_y(mat, x, w, h, z, y0, y1):
    """dorso di volta: gobba bassa lungo la chiesa."""
    prisma(mat, [(x + w * math.cos(math.pi * k / 8), z + h * math.sin(math.pi * k / 8)) for k in range(9)], -y1, -y0)


def rientro():
    """fra la facciata e la cappella: muro a scalini con l'arco aperto, la nicchia e il pluviale."""
    with piano(9.35, 0.0, 9.35, -4.0):
        bordo = [(0.70, -0.5), (3.30, -0.5), (3.30, 11.06), (2.72, 11.06), (2.72, 11.30), (1.90, 11.30), (1.90, 11.60), (0.70, 11.60)]
        solido(IN, bordo, [(contorno_arco(2.12, 0.52, 8.72, 9.98, 12), None), (rett(1.80, 2.95, 5.53, 7.10), -0.30)], -0.38, 0.0)
        box(OC, 1.84, 2.91, 5.57, 7.06, -0.31, -0.29)
        arco(OC, 2.12, 9.98, 0.515, 0.515, 0.02, -0.36, -0.02, n=12)
        for x in (1.602, 2.618):
            box(OC, x, x + 0.02, 8.74, 9.98, -0.36, -0.02)
        tube(PL, (1.40, 2.4, 0.09), (1.40, 7.6, 0.09), 0.055, seg=6)
        lathe(PL, 1.40, 0.10, 7.55, [(0.0, 0.06), (0.10, 0.12), (0.25, 0.13)], seg=6)
    box(IN, 9.30, 10.6, -0.5, ZC, -3.7, -3.15)


M1 = [(2.78, 6.43), (3.09, 6.51), (3.14, 6.97), (3.41, 6.97), (3.54, 6.71), (3.51, 6.26), (3.62, 5.97), (3.48, 5.51), (3.51, 5.1), (3.27, 5.1), (3.05, 5.24), (3.05, 4.94), (2.91, 4.65), (2.8, 4.97), (2.78, 5.52), (3.02, 5.57), (3.0, 5.98), (2.78, 5.93)]
M2 = [(1.43, .43), (1.64, 1.18), (1.68, 1.67), (2.03, 1.74), (2.41, 1.93), (3.1, 1.9), (3.46, 1.64), (3.61, 1.15), (3.58, .6)]
M3 = [(.37, 5.65), (.66, 5.74), (1.09, 5.69), (1.27, 5.47), (1.24, 5.1), (1.19, 4.25), (.78, 4.24), (.52, 4.65), (.45, 4.98), (.58, 5.13), (.37, 5.33)]
M4 = [(1.29, 4.35), (2.8, 4.42), (2.83, 5.47), (3.18, 5.64), (3.43, 5.44), (3.3, 5.0), (3.38, 4.73), (3.70, 4.38), (3.70, 2.0), (3.3, 2.14), (3.05, 1.61), (3.3, 1.21), (3.48, .8), (3.3, .27), (2.55, .15), (2.04, .56), (1.4, .9), (1.66, 1.25), (1.53, 1.87),
      (1.1, 2.07), (1.28, 2.34), (1.66, 2.4), (1.28, 2.69), (.98, 2.96), (.69, 3.11), (.77, 3.38), (1.16, 3.42), (1.03, 3.69), (1.29, 3.89), (1.54, 3.88)]
M5 = [(0.20, 5.45), (0.85, 5.40), (1.25, 5.75), (1.20, 6.30), (0.80, 6.55), (0.35, 6.35), (0.15, 5.90)]
M6 = [(0.08, 3.70), (0.40, 3.62), (0.62, 4.05), (0.95, 4.45), (1.00, 5.05), (0.60, 5.22), (0.25, 5.00), (0.12, 4.40)]


def sfrangia(m, seme):
    """bordo di una toppa d'intonaco, mosso come dove si è staccato."""
    q, out = random.Random(seme), []
    for (xa, za), (xb, zb) in zip(m, m[1:] + m[:1]):
        n = max(1, round(math.dist((xa, za), (xb, zb)) / 0.22))
        for k in range(n):
            g = 0.0 if k == 0 else q.uniform(-0.055, 0.055)
            ln = math.dist((xa, za), (xb, zb))
            out.append((xa + (xb - xa) * k / n - g * (zb - za) / ln, za + (zb - za) * k / n + g * (xb - xa) / ln))
    return out


def finestra_cappella(c, z0, zs, r):
    """nella nicchia ad arco, profonda: finestra con la grata."""
    f = -0.60
    lontana(BU, rett(c - 0.50, c + 0.50, 4.88, 6.92), 0, f + 0.03, False)
    box(BU, c - 0.50, c + 0.50, 4.88, 6.92, f - 0.02, f + 0.015)
    for k in range(5):
        x = c - 0.50 + 0.25 * k
        box(FE, x - 0.018, x + 0.018, 4.88, 6.92, f, f + 0.07)
    for k in range(7):
        z = 4.88 + 2.04 * k / 6
        box(FE, c - 0.51, c + 0.51, z - 0.016, z + 0.016, f, f + 0.055)
    box(IN, c - r - 0.02, c + r + 0.02, z0 - 0.06, z0 + 0.02, f, 0.03)


def cappella():
    interno = [(10.9, -2.3), (13.85, -2.6), (16.5, -4.4), (16.5, -8.6), (13.8, -10.4), (8.0, -10.4), (8.0, -3.5), (10.9, -3.5)]
    lastra(IN, interno, -0.5, ZC - 0.02)
    a, b, c, e, g = CAP
    nic = {0: (1.995, 0.725, 4.70, 6.98), 1: (2.05, 0.78, 4.72, 6.94)}
    for i, (p, q) in enumerate(((a, b), (b, c), (c, e), (e, g), (g, (8.0, -10.9)))):
        with piano(*p, *q) as l:
            fori = []
            if i in nic:
                cc, r, z0, zs = nic[i]
                fori = [(contorno_arco(cc, r, z0, zs, 14), -0.60)]
            if i == 2:                                     # nicchia larga e bassa sulla via, col davanzale a mensole
                fori = [(rett(1.05, 4.35, 1.87, 3.62), -0.55)]
            solido(IN, rett(0.0, l, -0.5, ZC), fori, -0.72, 0.0)
            box(IN, 0.0, l, ZC - 0.02, ZC + 0.10, -0.32, 0.0)
            box(TT, -0.02, l + 0.02, ZC + 0.10, ZC + 0.14, -0.34, 0.025)
            if i in nic:
                finestra_cappella(cc, z0, zs, r)
            for m in {0: (M1, M2), 1: (M3, M4), 2: (M5, M6)}.get(i, ()):
                solido(TO, [(min(max(x, 0.02), l - 0.02), z) for x, z in sfrangia(m, len(m) + 7 * i)], [], -0.03, 0.010)
                lontana(TO, m, 0, 0.012, False)
            if i == 0:
                tube(PL, (0.42, 2.24, 0.08), (0.42, 9.75, 0.08), 0.055, seg=6)
                lathe(PL, 0.42, 0.10, 9.72, [(0.0, 0.06), (0.12, 0.13), (0.28, 0.14)], seg=6)
                tube(PL, (-0.12, 0.1, 0.05), (-0.12, 7.55, 0.05), 0.04, seg=6)
            if i == 2:
                box(OC, 1.04, 4.36, 1.86, 3.63, -0.56, -0.53)
                box(IN, 1.00, 4.40, 1.75, 1.87, -0.05, 0.16)
                for k in range(6):
                    box(IN, 1.10 + 0.61 * k, 1.24 + 0.61 * k, 1.55, 1.76, -0.05, 0.14)
    lastra(IN, [a, (10.40, -3.6), (11.2, -3.6), (11.2, -2.2)], -0.5, ZC)
    lastra(TT, [(10.45, -1.75), (14.0, -2.0), (17.0, -4.1), (17.0, -8.85), (13.95, -10.75), (8.0, -10.75), (8.0, -3.4), (10.45, -3.4)], ZC - 0.05, ZC + 0.03)
    # casetta bassa dietro la cappella, verso est
    lastra(IN, [(7.8, -10.7), (16.75, -9.1), (15.70, -17.4), (7.8, -16.9)], -0.5, 4.30)
    lastra(TT, [(7.8, -10.7), (16.80, -9.1), (15.75, -17.45), (7.8, -16.95)], 4.30, 4.40)
    with piano(16.75, -9.1, 15.70, -17.4):
        box(AZ, 3.2, 3.75, 1.0, 2.7, -0.05, 0.03)
        box(MO, 3.05, 3.90, 2.75, 2.85, -0.05, 0.18)
        box(LE, 5.9, 6.8, 0.0, 2.2, -0.05, 0.03)
        lontana(LE, rett(5.9, 6.8, 0.0, 2.2), 0, 0.03, False)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni: scatole semplici e invisibili; nel portico si entra fino alla porta."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    f = DP - 0.4
    for s in (-1, 1):
        box(CB, *X(s, 4.04, W), -0.5, 9.2, f, 0.08)
        box(CB, *X(s, ARCO[0], 4.06), -0.5, 8.0, -0.75, 0.0)
        box(CA, *X(s, 4.27, W2), 9.2, 14.3, -0.8, 0.10)
        box(CA, *X(s, 2.55, 4.4), LOGGIA, 14.3, -3.9, -2.3)
    box(CB, -4.1, 4.1, -0.5, 8.6, f, DP + 0.04)
    foro = ellisse(ARCO[0], ARCO[1], ARCO[2], 8)
    for (xa, za), (xb, zb) in zip(foro, foro[1:]):
        prisma(CB, [(xa, za), (xb, zb), (xb, 9.2), (xa, 9.2)], -0.75, 0.10)
    box(TT, -4.1, 4.1, 8.0, LOGGIA, DP, -0.7)
    box(GR, -4.06, 4.06, -0.4, 0.29, DP, 0.02)
    box(GR, -4.03, 4.03, -0.4, 0.145, 0.0, 0.36)
    box(CA, -2.6, 2.6, LOGGIA, 17.4, -4.0, CC)
    box(CA, -1.6, 1.6, 17.4, 18.7, -4.0, CC)
    lastra(IN, [(-5.2, f), (3.9, f), (3.9, -44.4), (-4.1, -44.4), (-5.2, -43.8)], -0.5, NAVATA + 0.4)
    lastra(IN, [(-9.50, f), (-5.1, f), (-5.1, -43.8), (-8.3, -41.4), (-9.30, -37.9)], -0.5, BASSA + 0.4)
    lastra(IN, [(3.8, f), (9.35, f), (7.9, -10.8), (7.7, -26.8), (7.7, -41.3), (6.9, -41.4), (6.9, -44.0), (3.8, -44.0)], -0.5, BASSA)
    box(IN, 7.6, 11.7, -0.5, BASSA - 0.7, -37.4, -27.0)
    lastra(IN, CAP + [(8.0, -10.9), (8.0, -3.4), (10.40, -3.4)], -0.5, ZC + 0.1)
    box(IN, 8.95, 9.35, -0.5, 11.3, -3.7, -0.75)
    lastra(IN, [(7.8, -10.7), (16.75, -9.1), (15.70, -17.4), (7.8, -16.9)], -0.5, 4.40)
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
    with scarpa():
        ordine_basso()
        portico()
        for s in (-1, 1):
            avancorpo(s)
            curva(s)
            lesena_obliqua(s)
        centro()
        attico()
    chiesa()
    rientro()
    cappella()
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.70
    ob["lod1_fermi"] = ",".join((CB, CA, IN, VE, BU, TT, GR, SC))
    ob["lod1_via"] = ",".join((OR, FE, LE, TO))
    if not bozza:
        occhi = [(x, y, 2.0) for x, y in ((0.0, -6.5), (-2.8, -6.0), (2.8, -6.0), (0.0, -9.0), (0.0, -14.0))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("gallipoli_sf_", 1736, {
        CB: ("conci", 256, 10, 5, 0.070, 0.88, 0.09), CA: ("conci", 256, 10, 5, 0.068, 0.89, 0.09), MO: rumore(0.08, 0.008), SC: rumore(0.16, 0.03), OR: rumore(0.06, 0.004), OC: rumore(0.06, 0.004), IN: rumore(0.022, 0.0),
        TO: rumore(0.12, 0.02), VE: ("conci", 128, 4, 4, 0.08, 0.7, 0.08), FE: rumore(0.05, 0.0), LE: rumore(0.10, 0.01), BU: rumore(0.05, 0.0), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.12), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05),
        PL: rumore(0.05, 0.0), AZ: rumore(0.06, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
