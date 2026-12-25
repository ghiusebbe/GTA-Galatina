"""
Pineta di Porto Selvaggio (Nardò): parcheggio e portale di legno, sentiero largo sotto i pini, radura coi tavoli, belvedere, scalinata di tronchi e
caletta di ciottoli con la sorgente fredda. Modello nuovo di dicembre 2026.

    blender -b Modelli/portoselvaggio.blend --python Modelli/portoselvaggio.py [-- arredi]
    blender -b Modelli/portoselvaggio.blend --python Tools/blender_landmark.py -- esporta

Tutto segue il terreno del gioco: Tools/sorgenti/portoselvaggio/terreno.json (`python3 Tools/terreno_modello.py portoselvaggio --largo 6`). Se il
rilievo cambia lì attorno va rilanciato quello e poi questa ricetta. Alberi, cespugli, teli e muretti a secco non stanno nel modello: sono `arredi` e
`muretti` del luogo, e `-- arredi` li riscrive in world.json. I pini sono pini d'Aleppo (Tools/modelli/pini_aleppo.py).

Coordinate: metri dal punto del luogo, x = est, y = nord, z = quota rispetto al terreno nel punto (il mare sta a -23,7).
Il sentiero A resta largo e senza sbarre fino alla radura: in «Le bionde di Mesciu Ninu» ci si arriva col furgone.
"""
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402

ID = "portoselvaggio"
RADICE = os.path.join(kit.HERE, "..")
_T = json.load(open(os.path.join(RADICE, "Tools/sorgenti", ID, "terreno.json"), encoding="utf-8"))

SE, AG, GH, CI = "selv_sentiero", "selv_aghi", "selv_ghiaia", "selv_ciottoli"
PI, PT, MU = "selv_pietra", "selv_ciottolo", "selv_muro"
LE, LG, LC, CO = "selv_tronco", "selv_tavola", "selv_taglio", "selv_corteccia"
TV, VE, BI, RS, NE, AC = "selv_carta", "selv_verde", "selv_bianco", "selv_rosso", "selv_nero", "selv_acqua"
kit.COLORS.update({SE: (0.62, 0.50, 0.375), AG: (0.45, 0.335, 0.235), GH: (0.74, 0.67, 0.56), CI: (0.74, 0.71, 0.65), PI: (0.60, 0.565, 0.49), PT: (0.70, 0.67, 0.60),
                   MU: (0.70, 0.62, 0.50), LE: (0.47, 0.35, 0.24), LG: (0.56, 0.46, 0.35), LC: (0.80, 0.68, 0.48), CO: (0.46, 0.39, 0.33), TV: (0.60, 0.70, 0.45),
                   VE: (0.16, 0.30, 0.20), BI: (0.90, 0.89, 0.84), RS: (0.68, 0.13, 0.10), NE: (0.10, 0.10, 0.10), AC: (0.34, 0.48, 0.45)})
kit.TILE.update({SE: 3.2, AG: 2.6, GH: 2.6, CI: 2.2, PI: 2.4, PT: 1.0, MU: 1.8, LE: 1.0, LG: 1.0, LC: 0.8, CO: 1.0, TV: 1.6, VE: 1.0, BI: 1.0, RS: 1.0, NE: 1.0, AC: 2.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (SE, AG, GH, CI, AC)
LETTERE = kit.FLAT_SHEETS[0]

# sentieri: A = la carrareccia fino alla radura, B = il giro a sud, C = il belvedere, D = la scalinata, E = nella caletta
A = [(56.5, 28.6), (52, 27.2), (44, 24), (35, 20), (22, 12), (10, 6.5), (0, 0.5), (-10, 2), (-19, 12), (-30, 25)]
B = [(3, 0.5), (8, -14), (19, -30), (18, -40), (6, -47), (-12, -44), (-27, -31), (-40, -20)]
C = [(-34, 24), (-46, 21.5), (-58, 23), (-69.6, 25)]
D0 = [(-46, 21.5), (-50.5, 10), (-49, -3), (-45, -14)]
D0B = [(-40, -20), (-45, -14)]
D = [(-45, -14), (-49, -23), (-53, -33), (-56.5, -44), (-60, -47.5), (-63.5, -43.5), (-67, -36), (-72, -31.5), (-80, -31)]
RADURA, SBARCO = (-30, 25), (-27, -10)
CALA = [(-79.5, -15.5), (-88, -16), (-95, -19.5), (-93, -28), (-89.5, -38), (-85.5, -48), (-81, -56), (-76.5, -55), (-76, -44), (-75.5, -33), (-75.5, -22)]
PARCO = [(64.2, 39.2), (55, 38), (50.5, 31.5), (53, 23), (61, 18.5), (73, 20.5), (74.5, 28), (66.8, 31.0)]
SORGENTE = (-80.5, -18.5)
PONTE = (-73.6, 25.2)                                               # il belvedere: mezzo e quota del piano
QUOTA_B = -7.45


def terra(x, y):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs), in metri dal punto del luogo."""
    q, p = _T["quote"], _T["passo"]
    gx, gy = _T["punto"][0] + x / p, _T["punto"][1] + y / p
    i, j = max(0, min(len(q) - 2, int(gx))), max(0, min(len(q) - 2, int(gy)))
    u, v = gx - i, gy - j
    a, b, c, d = q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (d - b) * v if u >= v else a + (d - c) * u + (c - a) * v


def linea(punti, passo=1.2):
    """curva morbida per i punti, a passi uguali: [(x, y)], normali verso sinistra, metri percorsi."""
    P = [np.array(p, float) for p in punti]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    c = []
    for k in range(1, len(P) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False):
            a, b, d, e = P[k - 1:k + 3]
            c.append(0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    c = np.array(c + [P[-2]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    n = max(2, round(s[-1] / passo))
    u = np.linspace(0, s[-1], n + 1)
    c = np.stack([np.interp(u, s, c[:, k]) for k in (0, 1)], 1)
    g = np.gradient(c, axis=0)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    return c, np.stack([-g[:, 1], g[:, 0]], 1), u


def onda(x, y, s=0.0):
    return (math.sin(1.7 * x + 2.3 * y + s) + math.sin(1.1 * y - 2.9 * x + 2.1 * s) + 0.6 * math.sin(3.7 * x + 3.1 * y + 3.3 * s)) / 2.6


# ---------------------------------------------------------------------------------------------- mattoncini

def tondo(mat, p, q, r0, r1=None, seg=7):
    kit.tube(mat, (p[0], p[2], -p[1]), (q[0], q[2], -q[1]), r0, r1, seg=seg)


class Qui:
    """piccolo piano di lavoro posato sul terreno: a = verso destra, b = in avanti, z dal suolo; giro in gradi (0 = avanti verso nord)."""
    def __init__(self, x, y, giro=0.0, z=None):
        g = math.radians(giro)
        self.o, self.u, self.v, self.z = (x, y), (math.cos(g), -math.sin(g)), (math.sin(g), math.cos(g)), terra(x, y) if z is None else z

    def __call__(self, a, b, z):
        return (self.o[0] + a * self.u[0] + b * self.v[0], self.o[1] + a * self.u[1] + b * self.v[1], self.z + z)

    def box(self, mat, a0, a1, b0, b1, z0, z1):
        v = [self(a, b, z) for z in (z0, z1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
        kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])

    def tondo(self, mat, p, q, r0, r1=None, seg=7):
        tondo(mat, self(*p), self(*q), r0, r1, seg)

    def scrivi(self, testo, a0, a1, z, h, b, mat, res=1):
        """scritta che si legge guardando in avanti (b = quanto sporge verso chi legge)."""
        kit.set_frame(self(-1, 0, 0)[:2], self(1, 0, 0)[:2])
        kit.inscription(testo, a0, a1, self.z + z, h, b, mat, res)
        kit.set_origin()


T5 = (1 + 5 ** 0.5) / 2
ICO = np.array([(-1, T5, 0), (1, T5, 0), (-1, -T5, 0), (1, -T5, 0), (0, -1, T5), (0, 1, T5), (0, -1, -T5), (0, 1, -T5), (T5, 0, -1), (T5, 0, 1), (-T5, 0, -1), (-T5, 0, 1)]) / math.hypot(1, T5)
ICO_F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]


def fitta():
    v, f, m = [tuple(p) for p in ICO], [], {}
    for a, b, c in ICO_F:
        def meta(i, j):
            k = (min(i, j), max(i, j))
            if k not in m:
                p = np.array(v[i]) + np.array(v[j])
                m[k] = len(v)
                v.append(tuple(p / np.linalg.norm(p)))
            return m[k]
        ab, bc, ca = meta(a, b), meta(b, c), meta(c, a)
        f += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
    return np.array(v), f


ICO2, ICO2_F = fitta()


def sasso(rng, mat, x, y, z, r, piatto=0.7, fine=False, mosso=0.10):
    base, facce = (ICO2, ICO2_F) if fine else (ICO, ICO_F)
    m = np.linalg.qr(rng.normal(size=(3, 3)))[0] * rng.uniform((0.90, 0.70, 0.62), (1.25, 1.05, 0.95))
    if fine:                                                       # masso: due o tre facce spianate, non una patata
        base = base.copy()
        for _ in range(3):
            d = rng.normal(size=3)
            d /= np.linalg.norm(d)
            q = base @ d
            base -= np.outer(np.maximum(q - rng.uniform(0.45, 0.7), 0), d)
    v = (base * rng.uniform(1 - mosso, 1 + mosso, (len(base), 1))) @ m.T * r
    kit.add(mat, [(x + a, y + b, z + c * piatto) for a, b, c in v], facce)


def lastrone(rng, x, y, r, alto, giro):
    """scoglio piatto: orlo rotto, spigolo mangiato, cima un poco mossa."""
    n, g = 11, math.radians(giro)
    R = r * rng.uniform(0.82, 1.15, n)
    z = terra(x, y)
    v = []
    for k, (q, h) in enumerate(((1.06, -0.4), (1.0, alto * 0.7), (0.86, alto), (0.45, alto * 1.04))):
        for i in range(n):
            t = 2 * math.pi * i / n
            a, b = math.cos(t) * R[i] * q * 1.35, math.sin(t) * R[i] * q * 0.85
            v.append((x + a * math.cos(g) - b * math.sin(g), y + a * math.sin(g) + b * math.cos(g), z + h + (0.05 * onda(a, b, r) if k > 1 else 0)))
    f = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(3) for i in range(n)]
    kit.add(PI, v, f + [list(range(3 * n, 4 * n)), list(range(n))[::-1]])


# ---------------------------------------------------------------------------------------------- terra

def sentiero(punti, largo, capi=(1, 1)):
    """terra battuta con gli aghi sui bordi; largo = mezza larghezza. L'orlo entra nel terreno, così non si vede lo spessore."""
    c, n, u = linea(punti)
    v = []
    for (x, y), (a, b), s in zip(c, n, u):
        k = min(1, (s + 0.35) / 1.2 if capi[0] else 1, (u[-1] - s + 0.35) / 1.2 if capi[1] else 1)
        l1, l2 = (largo * k * (1 + 0.10 * onda(x * .5, y * .5, w)) for w in (0.0, 4.0))
        for d, su in ((-l2 - 0.75, -0.10), (-l2 - 0.25, 0.035), (-l2 * 0.75, 0.05), (0, 0.055), (l1 * 0.75, 0.05), (l1 + 0.25, 0.035), (l1 + 0.75, -0.10)):
            q = x + a * d, y + b * d
            v.append((*q, terra(*q) + su))
    for mat, fasce in ((AG, (0, 1, 4, 5)), (SE, (2, 3))):
        kit.add(mat, v, [[i * 7 + k, i * 7 + 7 + k, i * 7 + 8 + k, i * 7 + 1 + k] for i in range(len(c) - 1) for k in fasce])


def chiazza(mat, giro, su=0.05, passo=1.4, orlo=0.9, gobba=None):
    """distesa di ghiaia, ciottoli o aghi dentro un contorno: segue il terreno e all'orlo, liscio, ci si infila sotto."""
    P = [np.array(p, float) for p in giro]
    P = linea(P[-1:] + P + P[:2], 0.8)[0]                            # contorno morbido: si toglie il pezzo doppio
    a, b = (int(np.argmin(np.hypot(*(P - np.array(giro[k], float)).T)[s])) + o for k, s, o in ((0, slice(0, len(P) // 2), 0), (0, slice(len(P) // 2, None), len(P) // 2)))
    P = P[a:b]
    P = P + np.stack([[0.22 * onda(x * .8, y * .8, w) for x, y in P] for w in (0.0, 5.0)], 1)
    fuori = [tuple(p) for p in P]
    X, Y = np.meshgrid(np.arange(P[:, 0].min(), P[:, 0].max(), passo), np.arange(P[:, 1].min(), P[:, 1].max(), passo), indexing="ij")
    X = X + (np.arange(X.shape[1]) % 2) * passo / 2
    s = roccia.firma(fuori, X, Y)
    dentro = [(x, y) for x, y in zip(X[s > orlo * 1.5], Y[s > orlo * 1.5])]
    n = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    n = np.stack([-n[:, 1], n[:, 0]], 1) / np.linalg.norm(n, axis=1, keepdims=True)
    n *= 1 if roccia.firma(fuori, *(P[:1] + n[:1] * 0.1).T)[0] > 0 else -1
    medio = [tuple(p) for p in (P + n * orlo * 0.75)[::1]]
    k = len(fuori)
    v, _, f, _, _, _ = delaunay_2d_cdt([Vector(p) for p in fuori + medio + dentro], [(i, (i + 1) % k) for i in range(k)], [], 1, 1e-5)
    q = roccia.firma(fuori, np.array([p.x for p in v]), np.array([p.y for p in v]))
    z = [terra(p.x, p.y) - 0.10 + (su + 0.10) * float(roccia.liscio(0, orlo * 0.7, w)) + (float(gobba(p.x, p.y)) * float(roccia.liscio(0.3, 1.5, w)) if gobba else 0) for p, w in zip(v, q)]
    su_ = lambda g: (v[g[1]] - v[g[0]]).cross(v[g[2]] - v[g[0]]) > 0
    kit.add(mat, [(p.x, p.y, h) for p, h in zip(v, z)], [list(g) if su_(g) else list(g)[::-1] for g in f])


def tondeggia(x, y, r, n=18, k=1.0):
    return [(x + r * math.cos(t) * (1 + 0.08 * onda(3 * math.cos(t), 3 * math.sin(t), x)), y + k * r * math.sin(t) * (1 + 0.08 * onda(3 * math.cos(t), 3 * math.sin(t), y))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


# ---------------------------------------------------------------------------------------------- scalinata

def scalinata(sol):
    """gradini di terra tenuti da un tronco: il piano sta alla quota del lato a monte, a valle lo regge un muretto; corrimano dal lato del vuoto."""
    M = 0.85
    c, n, u = linea(D, 0.10)
    zt = np.array([max(terra(x + a * k, y + b * k) for k in (-M, 0, M)) + 0.05 for (x, y), (a, b) in zip(c, n)])
    zt = np.minimum.accumulate(zt)
    alzata, tagli, z = 0.16, [0], [zt[0]]
    for i in range(1, len(c)):
        if z[-1] - zt[i] >= alzata and u[i] - u[tagli[-1]] >= 0.32:
            tagli.append(i)
            z.append(max(zt[i], z[-1] - 0.21))
    tagli.append(len(c) - 1)
    bordo = lambda i, k: (c[i][0] + n[i][0] * k, c[i][1] + n[i][1] * k)
    for k, (i, j) in enumerate(zip(tagli, tagli[1:])):
        q = [bordo(i, M), bordo(i, -M), bordo(j, -M), bordo(j, M)]               # avanti = in discesa
        giu = min(terra(*p) for p in q) - 0.25
        v = [(*p, h) for h in (giu, z[k] - 0.03) for p in q]
        sol(True)
        kit.add(MU, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        sol(False)
        kit.add(SE, [(*p, z[k]) for p in q], [[0, 1, 2, 3]])
        a, b = bordo(j, M + 0.10), bordo(j, -M - 0.10)
        tondo(LE, (*a, z[k] - 0.055), (*b, z[k] - 0.055), 0.075, 0.068, 6)
        if k % 2 == 0:
            for t in (0.14, 0.86):
                p = [a[w] + (b[w] - a[w]) * t + (c[j][w] - c[max(0, j - 3)][w]) * 0.30 for w in (0, 1)]
                tondo(LE, (*p, z[k] - 0.42), (*p, z[k] + 0.01), 0.03, None, 5)
    print("gradini:", len(z), "da", round(z[0], 1), "a", round(z[-1], 1), "larghezza media %.2f" % (u[-1] / len(z)))
    # corrimano: un palo ogni due metri dal lato più basso; dove il lato cambia si interrompe
    zdi = lambda i: z[max(k for k in range(len(z)) if tagli[k] <= i)]
    prima = None
    for i in range(6, len(c) - 12, 19):
        lato = 1 if terra(*bordo(i, M)) < terra(*bordo(i, -M)) else -1
        p = bordo(i, lato * (M + 0.12))
        h = zdi(i)
        tondo(LE, (*p, min(terra(*p), h) - 0.3), (*p, h + 1.02), 0.055, 0.05, 6)
        if prima and prima[2] == lato:
            for alto, r in ((0.94, 0.045), (0.50, 0.036)):
                tondo(LE, (*prima[0], prima[1] + alto), (*p, h + alto), r, None, 6)
            sol(True)
            muro_urto((*prima[0], prima[1]), (*p, h))
            sol(False)
        prima = (p, h, lato)


def muro_urto(p, q, alto=1.0, giu=0.6):
    """parete sottile solo per le collisioni (non si vede)."""
    d = np.array((q[1] - p[1], p[0] - q[0], 0.0))
    d = d / np.linalg.norm(d) * 0.05
    v = [tuple(np.array(a) + s * d + (0, 0, h)) for h in (-giu, alto) for a, s in ((p, -1), (q, -1), (q, 1), (p, 1))]
    o = len(scultura._COLL["v"])
    scultura._COLL["v"].extend(v)
    scultura._COLL["f"].extend([[i + o for i in f] for f in ([0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7])])


# ---------------------------------------------------------------------------------------------- legno

def portale():
    """due tronchi per parte, la trave e la tavola col nome; sotto passa un furgone."""
    q = Qui(49.2, 26.1, -70)                                       # si guarda verso ponente, lungo il sentiero
    for s in (-1, 1):
        a = s * 2.75
        su = terra(*q(a, 0, 0)[:2]) - q.z
        q.tondo(LE, (a, 0, su - 0.5), (a, 0, 3.75), 0.15, 0.13, 9)
        q.tondo(LE, (a + s * 0.85, 0, su - 0.5), (a + s * 0.10, 0, 2.35), 0.085, 0.075, 7)
        for k in range(7):                                         # sassi al piede
            t = k * 0.9 + s
            sasso(np.random.default_rng(k + 5 * s + 9), PI, *q(a + 0.34 * math.cos(t), 0.34 * math.sin(t), 0)[:2], q.z + su + 0.05, 0.17)
    q.tondo(LE, (-3.25, 0, 3.62), (3.25, 0, 3.62), 0.13, 0.12, 9)
    for b in (-0.06,):
        q.box(LG, -2.05, 2.05, b, b + 0.05, 2.78, 3.36)
        for a in (-1.6, 1.6):
            q.tondo(NE, (a, b + 0.025, 3.34), (a, b + 0.025, 3.55), 0.014, None, 5)
    q.scrivi("PORTO SELVAGGIO", -1.85, 1.85, 3.14, 0.23, 0.066, LC, 2)
    q.scrivi("PINETA  ·  BELVEDERE  ·  CALETTA", -1.7, 1.7, 2.90, 0.095, 0.066, LC)
    sol_palo(q, 2.75)
    sol_palo(q, -2.75)


def sol_palo(q, a, b=0.0, r=0.16, alto=2.2):
    p, s = q(a, b, 0), q(a + r, b, 0)
    muro_urto(p, s, alto, 0.8)
    muro_urto(p, q(a, b + r, 0), alto, 0.8)


def bacheca():
    """la carta del parco sotto un tettuccio: guarda a levante, verso chi arriva."""
    x, y = 53.6, 33.4
    q = Qui(x, y, -90)                                             # avanti = ponente; a = nord
    for a in (-0.86, 0.86):
        q.tondo(LE, (a, 0, -0.5), (a, 0, 2.25), 0.065, 0.06, 7)
    q.box(LG, -0.80, 0.80, -0.03, 0.03, 0.88, 2.02)
    q.box(TV, -0.70, 0.70, -0.045, -0.03, 0.98, 1.82)
    q.scrivi("SENTIERI DELLA PINETA", -0.66, 0.66, 1.92, 0.085, 0.036, LC)
    for s in (-1, 1):
        v = [q(a, b, z) for z in (0.0, 0.05) for a, b in ((-1.1, 0), (1.1, 0), (1.1, s * 0.48), (-1.1, s * 0.48))]
        v = [(p[0], p[1], p[2] + (2.36 if i % 4 < 2 else 2.16)) for i, p in enumerate(v)]
        kit.add(LG, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    muro_urto(q(-0.9, 0, 0), q(0.9, 0, 0), 2.1)
    q = Qui(52.7, 30.8, -90)                                       # vietato accendere fuochi
    q.tondo(LE, (0, 0, -0.4), (0, 0, 1.95), 0.05, 0.045, 7)
    q.box(BI, -0.27, 0.27, -0.07, -0.05, 1.28, 1.90)
    kit.set_frame(q(-1, 0, 0)[:2], q(1, 0, 0)[:2])
    kit.arch_band(RS, 0, q.z + 1.64, 0.20, 0.20, 0.035, 0.07, 0.085, n=18, t0=0, t1=2 * math.pi)
    kit.prism(NE, [(-0.075, q.z + 1.53), (0.075, q.z + 1.53), (0.10, q.z + 1.62), (0.045, q.z + 1.68), (0.03, q.z + 1.77), (-0.035, q.z + 1.70), (-0.05, q.z + 1.66), (-0.095, q.z + 1.62)], 0.071, 0.078)
    kit.prism(RS, [(-0.150, q.z + 1.765), (-0.125, q.z + 1.79), (0.150, q.z + 1.515), (0.125, q.z + 1.49)], 0.079, 0.086)
    kit.set_origin()
    q.scrivi("VIETATO ACCENDERE FUOCHI", -0.24, 0.24, 1.36, 0.05, 0.072, NE)


def frecce(x, y, voci):
    """palo coi cartelli a freccia: voci = (testo, giro della freccia in gradi, 0 = nord, 90 = est)."""
    z = terra(x, y)
    tondo(LE, (x, y, z - 0.4), (x, y, z + 2.25), 0.06, 0.05, 7)
    for k, (testo, giro) in enumerate(voci):
        # la tavola si legge da tutte e due le parti
        q = Qui(x, y, giro - 90)
        h = 1.98 - 0.25 * k
        for s in (1, -1):
            b = 0.075 * s
            v = [q(a, b + t, zz) for t in (-0.014, 0.014) for a, zz in ((0.02, h - 0.09), (0.86, h - 0.09), (1.0, h), (0.86, h + 0.09), (0.02, h + 0.09))]
            kit.add(LG, v, [[4, 3, 2, 1, 0], [5, 6, 7, 8, 9]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
        q.scrivi(testo, 0.10, 0.84, h, 0.085, 0.092, LC)
        w = Qui(x, y, giro + 90)
        w.scrivi(testo, -0.84, -0.10, h, 0.085, 0.092, LC)


def tavolo(x, y, giro, sol):
    """tavolo da scampagnata con le panche attaccate."""
    q = Qui(x, y, giro)
    q.z = max(terra(*q(a, b, 0)[:2]) for a in (-0.9, 0.9) for b in (-0.7, 0.7))
    for k in range(5):
        q.box(LG, -0.95, 0.95, -0.37 + 0.15 * k, -0.235 + 0.15 * k, 0.70, 0.745)
    for s in (-1, 1):
        for k in (0, 1):
            q.box(LG, -0.95, 0.95, s * 0.74 - 0.14 + 0.15 * k, s * 0.74 - 0.01 + 0.15 * k, 0.42, 0.46)
        a = s * 0.68
        q.box(LE, a - 0.035, a + 0.035, -0.86, 0.86, 0.34, 0.42)
        q.box(LE, a - 0.035, a + 0.035, -0.37, 0.37, 0.62, 0.70)
        for t in (-1, 1):
            q.tondo(LE, (a, t * 0.62, -0.35), (a, t * 0.20, 0.68), 0.05, None, 6)
    o = kit.add
    kit.add = lambda m, v, f: (scultura._COLL["v"].extend(v), scultura._COLL["f"].extend([[i + len(scultura._COLL["v"]) - len(v) for i in g] for g in f]))
    q.box(LG, -0.95, 0.95, -0.4, 0.4, 0.0, 0.745)
    q.box(LG, -0.95, 0.95, -0.88, 0.88, 0.0, 0.46)
    kit.add = o


def panca(x, y, giro, z=None):
    q = Qui(x, y, giro, z)
    for a in (-0.62, 0.62):
        q.tondo(LE, (a, 0, -0.35), (a, 0, 0.40), 0.10, None, 8)
        q.tondo(LE, (a, -0.21, 0.36), (a, -0.27, 0.86), 0.04, None, 6)
    for k in range(3):
        q.box(LG, -0.92, 0.92, -0.19 + 0.13 * k, -0.075 + 0.13 * k, 0.40, 0.445)
    for k in range(2):
        q.box(LG, -0.92, 0.92, -0.265 + 0.012 * k, -0.225 + 0.012 * k, 0.60 + 0.14 * k, 0.72 + 0.14 * k)
    muro_urto(q(-0.92, 0, 0), q(0.92, 0, 0), 0.45, 0.3)


def tronchi(sol):
    rng = np.random.default_rng(1950)
    # il pino caduto: fusto lungo il pendio, zolla in aria, rami spezzati
    x0, y0, x1, y1 = -13.5, -14.5, -7.0, -21.5
    p = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in (0, 0.33, 0.66, 1)]
    r = [0.30, 0.25, 0.20, 0.11]
    q = [(a, b, terra(a, b) + h) for (a, b), h in zip(p, (0.46, 0.24, 0.17, 0.12))]
    for i in range(3):
        tondo(CO, q[i], q[i + 1], r[i], r[i + 1], 9)
    sasso(rng, AG, x0 - 0.25, y0 + 0.28, q[0][2] + 0.12, 0.78, 0.95, True, 0.13)
    for k in range(9):
        t = k * 0.7
        d = np.array((math.cos(t) * 0.75, math.cos(t) * 0.70, math.sin(t))) * rng.uniform(0.9, 1.35)
        c = np.array((x0 - 0.2, y0 + 0.2, q[0][2] + 0.1))
        if c[2] + d[2] > terra(c[0] + d[0], c[1] + d[1]) - 0.1:
            tondo(CO, tuple(c + d * 0.5), tuple(c + d), 0.055, 0.02, 5)
    for i, a, l in ((1, 40, 0.8), (1, 200, 0.5), (2, 60, 1.1), (2, 230, 0.7), (3, 20, 0.9), (3, 250, 0.8)):
        d = np.array((math.cos(math.radians(a)) * 0.7, math.sin(math.radians(a)) * 0.7, 0.55)) * l
        tondo(CO, q[i], tuple(np.array(q[i]) + d), 0.05, 0.02, 5)
    muro_urto(q[0], q[2], 0.2, 0.6)
    for x, y, r in ((24, 3, 0.24), (-4, 14, 0.21), (-21, -28, 0.26), (30, -24, 0.22), (-40, 8, 0.20), (12, 27, 0.23)):      # ceppi
        z = terra(x, y)
        tondo(CO, (x, y, z - 0.25), (x, y, z + 0.34), r * 1.25, r, 10)
        tondo(LC, (x, y, z + 0.335), (x, y, z + 0.35), r * 0.93, None, 10)
    for x, y, giro, n in ((-39.5, 33.5, 25, 5), (41, 13.5, 60, 4)):                                       # cataste di tronchi tagliati
        w = Qui(x, y, giro)
        for riga in range(3):
            for k in range(n - riga):
                a = (k - (n - 1 - riga) / 2) * 0.33
                w.tondo(CO, (a, -1.0, 0.13 + 0.275 * riga), (a, 1.0, 0.13 + 0.275 * riga), 0.158, None, 8)
                for s in (-1, 1):
                    w.tondo(LC, (a, s * 1.0, 0.13 + 0.275 * riga), (a, s * 1.012, 0.13 + 0.275 * riga), 0.135, None, 8)
        muro_urto(w(-0.33 * n / 2, 0, 0), w(0.33 * n / 2, 0, 0), 0.7, 0.3)
        muro_urto(w(0, -1.0, 0), w(0, 1.0, 0), 0.8, 0.3)


def parcheggio():
    chiazza(GH, PARCO, 0.085, 1.5)
    rng = np.random.default_rng(3)
    for (a, b), (c, d) in (((56.5, 38.0), (59.7, 38.5)), ((60.3, 38.6), (63.5, 39.0)), ((55.2, 21.8), (58.0, 20.0)), ((62.5, 18.9), (65.7, 19.4)), ((66.3, 19.5), (69.5, 20.0)), ((70.1, 20.1), (73.0, 20.6))):
        tondo(LE, (a, b, terra(a, b) + 0.16), (c, d, terra(c, d) + 0.16), 0.15, 0.14, 8)                    # tronchi ferma-auto
        muro_urto((a, b, terra(a, b)), (c, d, terra(c, d)), 0.3, 0.3)
    q = Qui(56.6, 34.2, -100)                                                                               # rastrelliera delle bici
    for k in range(6):
        q.tondo(LE, (k * 0.42 - 1.05, -0.35, -0.2), (k * 0.42 - 1.05, 0.30, 0.62), 0.035, None, 6)
    q.tondo(LE, (-1.35, 0.20, 0.50), (1.35, 0.20, 0.50), 0.045, None, 6)
    for k in range(16):                                                                                     # sassi sull'orlo
        t = k / 16
        i = int(t * len(PARCO))
        a, b = PARCO[i], PARCO[(i + 1) % len(PARCO)]
        f = t * len(PARCO) - i
        if i in (2, 7):
            continue
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        sasso(rng, PI, x, y, terra(x, y) + 0.08, rng.uniform(0.22, 0.4), 0.7, True)


def pilastrini():
    """segnavia: palo basso con la testa bianca e rossa, ogni venti metri a lato dei sentieri."""
    for punti, largo, da in ((A, 2.6, 9), (B, 1.75, 6), (C, 1.7, 8), (D0, 1.7, 7)):
        c, n, u = linea(punti)
        for k, s in enumerate(np.arange(da, u[-1] - 4, 21)):
            i = int(np.argmin(np.abs(u - s)))
            x, y = c[i] + n[i] * largo * (1 if k % 2 else -1)
            z = terra(x, y)
            tondo(LE, (x, y, z - 0.3), (x, y, z + 0.80), 0.055, 0.05, 6)
            tondo(BI, (x, y, z + 0.80), (x, y, z + 0.88), 0.052, None, 6)
            tondo(RS, (x, y, z + 0.88), (x, y, z + 0.97), 0.052, 0.048, 6)


# ---------------------------------------------------------------------------------------------- belvedere e caletta

def belvedere(sol):
    """terrazzino di pietra a picco sul bosco, col parapetto di tronchi e la panca verso il mare."""
    giro = [(-70.9, 22.2), (-70.9, 28.2), (-73.6, 29.0), (-76.6, 27.6), (-77.0, 23.6), (-74.4, 21.4)]
    n = len(giro)
    giu = [min(terra(*p) for p in giro) - 0.5] * n
    sol(True)
    m = np.mean(giro, axis=0)
    basso = [tuple(m + (np.array(p) - m) * 1.06) for p in giro]
    kit.add(MU, [(*p, z) for p, z in zip(basso, giu)] + [(*p, QUOTA_B - 0.12) for p in giro], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    largo = [tuple(m + (np.array(p) - m) * 1.03) for p in giro]
    kit.add(PI, [(*p, QUOTA_B - 0.12) for p in largo] + [(*p, QUOTA_B) for p in largo], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    sol(False)
    pali = []
    for i in range(1, n):
        a, b = np.array(giro[i]), np.array(giro[(i + 1) % n])
        for t in ((0, 0.5) if i < n - 1 else (0, 0.5, 0.93)):
            pali.append(tuple(m + (a + (b - a) * t - m) * 0.95))
    pali.insert(0, tuple(m + (np.array(giro[0]) * 0.12 + np.array(giro[1]) * 0.88 - m) * 0.95))
    for p in pali:
        tondo(LE, (*p, QUOTA_B - 0.02), (*p, QUOTA_B + 1.08), 0.06, 0.055, 7)
    for p, q in zip(pali, pali[1:]):
        for h, r in ((1.0, 0.05), (0.55, 0.04)):
            tondo(LE, (*p, QUOTA_B + h), (*q, QUOTA_B + h), r, None, 6)
        muro_urto((*p, QUOTA_B), (*q, QUOTA_B), 1.05, 0.0)
    panca(-73.0, 25.1, -88, QUOTA_B)
    rampa = [(-71.4, 24.2), (-71.4, 26.0), (-68.2, 26.0), (-68.2, 24.2)]                 # dal sentiero al piano
    sol(True)
    z = [QUOTA_B - 0.01, QUOTA_B - 0.01, terra(*rampa[2]) - 0.02, terra(*rampa[3]) - 0.02]
    kit.add(MU, [(*p, min(terra(*p), h) - 0.4) for p, h in zip(rampa, z)] + [(*p, h) for p, h in zip(rampa, z)], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)])
    sol(False)
    k = (71.4 - 70.95) / (71.4 - 68.2)                                  # la terra si ferma al bordo della lastra
    alto = [z[0] + (z[3] - z[0]) * k, z[1] + (z[2] - z[1]) * k, z[2], z[3]]
    kit.add(SE, [(x if i > 1 else -70.95, y, h + 0.03) for i, ((x, y), h) in enumerate(zip(rampa, alto))], [[3, 2, 1, 0]])


def caletta():
    cresta = lambda X, Y: 0.20 * np.exp(-((X + 0.40 * Y + 104.0 - 1.6 * np.sin(Y * 0.35)) / 1.5) ** 2 / 1.0)      # il cordone delle mareggiate, a metri dalla riva
    chiazza(CI, CALA, 0.12, 0.9, 1.0, cresta)
    rng = np.random.default_rng(77)
    P = np.array(CALA)
    fatti = 0
    while fatti < 210:
        x, y = rng.uniform(P[:, 0].min(), P[:, 0].max()), rng.uniform(P[:, 1].min(), P[:, 1].max())
        s = float(roccia.firma(CALA, np.array([x]), np.array([y]))[0])
        if s < 0.3 or onda(x * .35, y * .35, 2.0) < rng.uniform(-0.2, 0.5) or math.dist((x, y), SORGENTE) < 2.0 or math.dist((x, y), (-79, -31)) < 1.4:
            continue
        r = rng.uniform(0.07, 0.15) if fatti % 4 else rng.uniform(0.15, 0.25)
        sasso(rng, (PT, PT, PI)[fatti % 3], x, y, terra(x, y) + 0.12 + float(cresta(x, y)) + r * 0.25, r, 0.62)
        fatti += 1
    for x, y, r, h, g in ((-82.5, -50.0, 1.7, 0.42, 65), (-80.2, -45.2, 1.3, 0.55, 20), (-92.0, -21.0, 1.9, 0.40, 110), (-87.6, -17.6, 1.5, 0.60, 170), (-78.6, -39.4, 1.1, 0.48, 80)):
        lastrone(rng, x, y, r, h, g)
        z = terra(x, y)
        d = r * 0.9
        muro_urto((x - d, y, z), (x + d, y, z), h, 0.2)
        muro_urto((x, y - d * 0.8, z), (x, y + d * 0.8, z), h, 0.2)
    # la sorgente: acqua dolce e fredda che esce fra i sassi e scappa verso il mare
    x, y = SORGENTE
    z = terra(x, y) + 0.175
    giro = tondeggia(x, y, 1.05, 14, 0.7)
    kit.add(AC, [(*p, z) for p in giro], [list(range(14))])
    c, n, u = linea([(x - 0.7, y - 0.1), (x - 3.2, y - 1.8), (x - 6.0, y - 1.2), (x - 9.0, y - 3.4)], 0.8)
    v = []
    for (a, b), (e, f), s in zip(c, n, u):
        l = 0.20 + 0.08 * onda(a, b)
        v += [(a + e * k, b + f * k, max(terra(a, b), terra(a + e * k, b + f * k)) + 0.165 + float(cresta(a, b))) for k in (l, -l)]
    kit.add(AC, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(c) - 1)])
    for k, p in enumerate(giro):
        for w in range(2):
            r = rng.uniform(0.16, 0.34)
            sasso(rng, (PI, PT)[w], x + (p[0] - x) * (1.12 + 0.18 * w) + rng.uniform(-.1, .1), y + (p[1] - y) * (1.12 + 0.18 * w) + rng.uniform(-.1, .1), z - 0.02, r, 0.75, k % 3 == 0 and w == 0)
    for dx, dy, r in ((0.95, 0.75, 0.75), (1.55, 0.1, 0.62), (0.3, 1.25, 0.55)):                              # i massi da cui esce
        sasso(rng, PI, x + dx, y + dy, z + 0.12, r, 0.8, True)
    for a, b in zip(D[:-1], D[1:]):                                                                          # massi lungo la scalinata, a monte
        for t in (0.25, 0.7):
            p = np.array(a) + (np.array(b) - a) * t
            w = np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b)
            w = w if terra(*(p + w)) > terra(*(p - w)) else -w
            p = p + w * rng.uniform(1.35, 1.9)
            sasso(rng, PI, *p, terra(*p) + 0.12, rng.uniform(0.3, 0.6), 0.75, True)


# ---------------------------------------------------------------------------------------------- alberi e muretti (world.json)

MURETTI = [[(43, 29.4), (34, 26.4), (22, 19.2), (11, 14)], [(29, 8), (18, 2.5), (12.5, -4)], [(27, -33), (27.5, -44), (20, -52)], [(-7, -33), (-18, -30), (-23, -23)], [(-56, 6), (-57, -5), (-54, -14)]]


def distanza(p, punti):
    return min(math.hypot(*(p - a - (b - a) * np.clip(np.dot(p - a, b - a) / max(1e-9, np.dot(b - a, b - a)), 0, 1))) for a, b in zip(np.array(punti[:-1], float), np.array(punti[1:], float)))


def bosco():
    """pini ogni sei-sette metri, mai sui sentieri; sotto, lentischi, erba secca e qualche masso."""
    rng = np.random.default_rng(1956)
    vie = [(linea(A)[0], 4.3), (linea(B)[0], 2.6), (linea(C)[0], 2.6), (linea(D0)[0], 2.6), (linea(D0B)[0], 2.6), (linea(D)[0], 2.9)] + [(np.array(m), 1.6) for m in MURETTI]
    vuoti = [(*RADURA, 9.5), (*SBARCO, 6.0), (35, 20, 6), (20, -35, 4.5), (-40, -20, 4.5), (*PONTE, 6.5), (0, 0, 5), (-10, -18, 4.0)]
    vuoti += [(-39.5, 33.5, 3), (41, 13.5, 3), (24, 3, 1.5), (-4, 14, 1.5), (-21, -28, 1.5), (30, -24, 1.5), (-40, 8, 1.5), (12, 27, 1.5)]

    def libero(p, largo=1.0):
        return (all(distanza(p, v) > m * largo for v, m in vie) and all(math.dist(p, v[:2]) > v[2] * largo for v in vuoti)
                and float(roccia.firma(PARCO, p[:1], p[1:])[0]) < -2.2 * largo and float(roccia.firma(CALA, p[:1], p[1:])[0]) < -2 * largo)
    out, pini, sotto = [], [], []

    def metti(nome, p, s, su=0.0):
        out.append(f"{nome}:{p[0]:.1f},{p[1]:.1f},{s:.2f},{int(rng.integers(0, 360))}" + (f",{su:.2f}" if su else ""))
    for _ in range(9000):
        p = np.array((rng.uniform(-76, 66), rng.uniform(-66, 66)))
        if math.hypot(*p) > 66 and not (p[0] < -40 and abs(p[1]) < 60 and p[0] > -77):
            continue
        passo = 6.5 if p[0] > -58 else 6.2                          # verso il mare più bassi, e quindi più stretti
        if (len(pini) and np.min(np.hypot(*(np.array(pini) - p).T)) < passo) or not libero(p):
            continue
        pini.append(p)
        basso = 1.0 if p[0] > -50 else 0.72
        k = rng.random()
        metti("pino_3" if k < 0.46 else "pino_4" if k < 0.92 else "pino_1", p, basso * rng.uniform(0.82, 1.22), -0.12)
    for _ in range(9000):
        if len(sotto) >= 165:
            break
        p = np.array((rng.uniform(-76, 66), rng.uniform(-64, 64)))
        if math.hypot(*p) > 70 or not libero(p, 0.72) or (len(sotto) and np.min(np.hypot(*(np.array(sotto) - p).T)) < 3.2) or np.min(np.hypot(*(np.array(pini) - p).T)) < 1.3:
            continue
        sotto.append(p)
        k = len(sotto) % 10
        metti("arbusto_lentisco_%d" % rng.integers(1, 3) if k < 5 else "erba_secca" if k < 9 else "masso_%d" % rng.integers(1, 6), p, rng.uniform(0.9, 1.7) if k < 9 else rng.uniform(0.6, 1.0), -0.05)
    for voce in ("spiaggia_cestino:54.8,35.6,1,20", "spiaggia_cestino:-23.0,30.6,1,200", "spiaggia_telo_2:-86.0,-33.5,1,40,0.15", "spiaggia_telo_5:-84.3,-34.6,1,55,0.15",
                 "spiaggia_telo_3:-84.0,-42.0,1,300,0.15", "spiaggia_borsa_frigo:-85.0,-32.4,1,30,0.15"):
        out.append(voce)
    print("arredi:", len(out), "di cui pini", len(pini))
    return ";".join(out)


def scrivi():
    f = os.path.join(RADICE, "Assets/Salento/Resources/Salento/world.json")
    righe = open(f, encoding="utf-8").read().split("\n")
    i = next(k for k, r in enumerate(righe) if '"id": "%s"' % ID in r)
    r = re.sub(r', "(arredi|muretti|clearArea|terrenoVero)": ("[^"]*"|true)', "", righe[i])
    coda = "," if r.rstrip().endswith(",") else ""
    giro = [(62 * math.cos(t), 62 * math.sin(t)) for t in np.linspace(-1.9, 1.9, 14)] + [(-50, 58), (-80, 40), (-86, 20), (-84, -8), (-98, -14), (-80, -60), (-50, -60)]
    muri = "|".join(";".join(f"{x:g},{y:g}" for x, y in m) for m in MURETTI)
    r = r.rstrip().rstrip(",").rstrip()[:-1].rstrip() + ', "terrenoVero": true, "clearArea": "%s", "muretti": "%s", "arredi": "%s" }%s' % (";".join(f"{x:.1f},{y:.1f}" for x, y in giro), muri, bosco(), coda)
    righe[i] = r
    json.loads("\n".join(righe))
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(righe))


# ---------------------------------------------------------------------------------------------- texture

def carta(n=256):
    """la carta dei sentieri sulla bacheca: est a destra, nord in alto; il mare a sinistra."""
    q = Qui(53.6, 33.4, -90)
    tile = kit.TILE[TV]
    u = (np.arange(n) + 0.5) / n * tile
    f = lambda c: (u - c + tile / 2) % tile - tile / 2
    U, V = np.meshgrid(f(33.4), f(q.z + 1.40))
    k = 125.0
    X, Y = U * k - 18, V * k - 6
    t = np.ones((n, n, 3)) * np.array((0.56, 0.67, 0.41))
    rng = np.random.default_rng(4)
    for x, y in zip(rng.uniform(-75, 72, 210), rng.uniform(-60, 55, 210)):
        t[np.hypot(X - x, Y - y) < rng.uniform(1.3, 2.4)] = np.array((0.30, 0.46, 0.27)) * rng.uniform(0.85, 1.15)
    riva = -100 + 0 * Y - 0.40 * np.minimum(Y + 20, 0) - 0.12 * np.maximum(Y + 20, 0) + 1.5 * np.sin(Y * 0.3)
    t[X < riva + 5] = (0.90, 0.85, 0.70)
    t[X < riva] = (0.35, 0.62, 0.74)
    for punti, col, l in ((A, (0.96, 0.92, 0.80), 2.0), (B, (0.95, 0.80, 0.30), 1.3), (C, (0.95, 0.80, 0.30), 1.3), (D0, (0.95, 0.80, 0.30), 1.3), (D, (0.80, 0.20, 0.14), 1.3)):
        c = linea(punti, 3)[0]
        t[roccia.distanza([tuple(p) for p in c], X, Y, False) < l] = col
    for x, y, col in ((55, 30, (0.15, 0.30, 0.62)), (-30, 25, (0.45, 0.28, 0.14)), (-74, 25, (0.80, 0.45, 0.10)), (-84, -31, (0.10, 0.45, 0.60))):
        d = np.hypot(X - x, Y - y)
        t[d < 4.6] = (0.97, 0.96, 0.92)
        t[d < 3.4] = col
    t[(np.abs(U) > 0.665) | (np.abs(V) > 0.395)] = (0.95, 0.93, 0.86)
    return t


def texture():
    N, rng, img = roccia.nuvole, np.random.default_rng(1950), {}
    cart = os.path.join(kit.HERE, "textures")

    def base(m, a, b, c, n=256):
        return np.ones((n, n, 3)) * np.array(kit.COLORS[m]) * (1 + a * N(rng, n, 900) + b * N(rng, n, 40) + rng.uniform(-c, c, (n, n)))[..., None]
    salva = lambda m, t: img.__setitem__(m, roccia.immagine(m, t, cart))

    def aghi(t, quanti, scuri=0.5):
        """aghi di pino secchi: trattini di 5-7 pixel in ogni verso."""
        n = t.shape[0]
        for _ in range(quanti):
            x, y, a, l = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, math.pi), rng.uniform(4, 8)
            col = np.array((0.62, 0.42, 0.24) if rng.random() > scuri else (0.36, 0.24, 0.15)) * rng.uniform(0.85, 1.2)
            for s in np.arange(-l / 2, l / 2, 0.7):
                t[int(y + math.sin(a) * s) % n, int(x + math.cos(a) * s) % n] = col
        return t
    t = base(SE, 0.05, 0.06, 0.05)                                                   # terra battuta: sassolini chiari e qualche ago
    t[N(rng, 256, 5) > 1.9] *= 1.22
    t[N(rng, 256, 6) > 2.0] *= 0.80
    salva(SE, aghi(t, 260))
    salva(AG, aghi(base(AG, 0.07, 0.10, 0.08), 3300))
    t = base(GH, 0.04, 0.05, 0.10)
    s = N(rng, 256, 7)
    t[s > 1.1] *= 1.15
    t[s < -1.3] *= 0.78
    salva(GH, t)
    # ciottoli: cerchi schiacciati che si coprono, con l'ombra sotto
    n = 256
    t = np.ones((n, n, 3)) * np.array((0.42, 0.40, 0.36))
    y, x = np.mgrid[0:n, 0:n] + 0.5
    for k in range(950):
        r = rng.uniform(4.0, 10.5) * (1 - 0.45 * k / 950)
        cx, cy, a, e = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, math.pi), rng.uniform(0.62, 0.95)
        dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2
        d = np.hypot(dx * math.cos(a) + dy * math.sin(a), (-dx * math.sin(a) + dy * math.cos(a)) / e) / r
        col = np.array(((0.76, 0.72, 0.64), (0.69, 0.66, 0.60), (0.82, 0.78, 0.69), (0.64, 0.57, 0.49), (0.58, 0.57, 0.54))[int(rng.integers(5))]) * rng.uniform(0.9, 1.08)
        t[(d >= 1) & (d < 1.16)] *= 0.72
        m = d < 1
        t[m] = (col * (1.08 - 0.30 * d[m] ** 3)[:, None])
    salva(CI, t)
    t = base(PI, 0.06, 0.07, 0.05)                                                   # calcare grigio coi licheni
    t[N(rng, 256, 14) > 1.5] *= np.array((1.10, 1.02, 0.78))
    t[N(rng, 256, 5) < -2.0] *= 0.62
    salva(PI, t)
    salva(PT, base(PT, 0.03, 0.05, 0.03, 64))
    # muro a secco: pietre a corsi storti
    t = np.ones((n, n, 3)) * np.array((0.30, 0.25, 0.19))
    y0 = 0
    for h in (30, 38, 26, 34, 40, 28, 32, 28):
        x0 = int(rng.integers(0, 40))
        fine = x0 + n
        while x0 < fine - 14:
            l = min(int(rng.integers(26, 62)), fine - x0)
            col = np.array(kit.COLORS[MU]) * rng.uniform(0.82, 1.18) * np.array((1, rng.uniform(0.97, 1.02), rng.uniform(0.92, 1.03)))
            yy, xx = np.mgrid[y0 + 2:y0 + h - 1, x0 + 2:x0 + l - 1]
            tondi = np.minimum(np.minimum(xx - x0, x0 + l - xx), np.minimum(yy - y0, y0 + h - yy))
            m = (np.hypot(np.clip(9 - (xx - x0), 0, 9), np.clip(9 - (yy - y0), 0, 9)) < 8.5) & (np.hypot(np.clip(9 - (x0 + l - xx), 0, 9), np.clip(9 - (y0 + h - yy), 0, 9)) < 8.5)
            t[yy[m] % n, xx[m] % n] = (col * (0.80 + 0.035 * np.clip(tondi[m], 0, 7))[:, None]) * rng.uniform(0.95, 1.05, (m.sum(), 1))
            x0 += l
        y0 += h
    salva(MU, t)

    def legno(m, vene, n=128):
        t = base(m, 0.03, 0.04, 0.04, n)
        v = np.tile(N(rng, n, 30)[:, :1], (1, n)) * vene
        return t * (1 + v)[..., None]
    salva(LE, legno(LE, 0.10))
    salva(LG, legno(LG, 0.12))
    salva(LC, base(LC, 0.03, 0.05, 0.04, 64))
    t = base(CO, 0.06, 0.05, 0.07, 128)
    t[N(rng, 128, 8) < -1.0] *= 0.66
    t[N(rng, 128, 10) > 1.4] *= np.array((1.20, 1.02, 0.88))
    salva(CO, t)
    salva(TV, carta())
    salva(AC, base(AC, 0.10, 0.10, 0.02, 128))
    for m in (VE, BI, RS, NE):
        salva(m, base(m, 0.02, 0.02, 0.02, 32))
    return img


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    parcheggio()
    sentiero(A, 1.7, (0, 1))
    for v in (B, C, D0, D0B):
        sentiero(v, 0.95)
    chiazza(AG, tondeggia(*RADURA, 8.0), 0.045, 1.6)
    chiazza(AG, tondeggia(*SBARCO, 5.0), 0.045, 1.6)
    chiazza(SE, tondeggia(-30, 24.5, 4.6), 0.075, 1.3, 0.6)
    portale()
    bacheca()
    frecce(4.6, 4.6, [("CALETTA", 280), ("BELVEDERE", 290), ("GIRO DEI PINI", 165)])
    frecce(-43.6, 18.6, [("BELVEDERE", 275), ("CALETTA", 200)])
    frecce(-42.6, -13.0, [("CALETTA", 205), ("PARCHEGGIO", 60)])
    for x, y, g in ((-37.2, 29.4, 60), (-26.4, 31.8, 150), (-22.3, 24.0, 20), (13.6, 15.6, 60)):
        tavolo(x, y, g, sol)
    panca(20.6, -31.4, 250)
    tronchi(sol)
    pilastrini()
    scalinata(sol)
    belvedere(sol)
    caletta()
    for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.22
    ob["lod1_fermi"] = ",".join((SE, AG, GH, CI, MU, TV, AC, RS))
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    if "arredi" in sys.argv:
        scrivi()
    kit.save()


if __name__ == "__main__":
    main()
