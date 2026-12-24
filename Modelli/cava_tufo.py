"""
Cava di pietra di Cutrofiano (inventata), quella delle missioni: un piazzale scavato a gradoni nel tufo, con i tagli dritti della sega, tre
gallerie, il banco ancora da finire con la tagliatrice sui binari, cataste di tufi, la baracca, la vecchia gru e i fusti.

    blender -b Modelli/cava_tufo.blend --python Modelli/cava_tufo.py [-- bozza]
    blender -b Modelli/cava_tufo.blend --python Tools/blender_landmark.py -- esporta
    blender -b Modelli/cava_tufo.blend --python Modelli/cava_tufo.py -- bozza arredi     # riscrive cespugli e spazio libero in world.json

Coordinate: x a destra di chi entra, d verso l'ingresso (nel gioco: ponente), z da terra, in metri. Il punto del luogo è in mezzo al piazzale.
La campagna lì è piatta: la cava sta a terra e attorno ha l'argine degli scarti, come le cave vecchie viste dalla strada.
Dove nascono i personaggi delle missioni il piazzale resta libero (LIBERI): se si spostano gli offset nelle missioni si rilancia lo script.
"""
import json
import math
import os
import random
import re
import sys
from contextlib import contextmanager

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corigliano_torre_orologio import nebbia  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import box, lathe, prism, slab, tube, wedge  # noqa: E402
from statue import dipingi  # noqa: E402

ID, FILE = "cava_tufo", "cava_"
TA, TV, TL, PI, PS, PT, TE, ER, BL, FU, FE, FB, FG, LA, LG, BU, SC, LT = (FILE + n for n in (
    "taglio", "taglio_vecchio", "taglio_nero", "piazzale", "polvere", "pista", "scarti", "erba", "tufi", "fughe", "ruggine", "blu", "giallo", "lamiera", "legno", "buio", "cartello", "lettere"))
kit.COLORS.update({TA: (0.845, 0.755, 0.590), TV: (0.790, 0.702, 0.545), TL: (0.640, 0.580, 0.465), PI: (0.815, 0.750, 0.620), PS: (0.765, 0.693, 0.555), PT: (0.700, 0.625, 0.490), TE: (0.715, 0.635, 0.490),
                   ER: (0.600, 0.550, 0.355), BL: (0.830, 0.745, 0.585), FU: (0.400, 0.350, 0.270), FE: (0.360, 0.215, 0.140), FB: (0.200, 0.300, 0.400), FG: (0.640, 0.500, 0.190),
                   LA: (0.520, 0.500, 0.470), LG: (0.400, 0.310, 0.215), BU: (0.060, 0.055, 0.050), SC: (0.860, 0.790, 0.620), LT: (0.540, 0.090, 0.075)})
kit.TILE.update({TA: 2.5, TV: 2.5, TL: 2.5, PI: 6.0, PS: 7.0, PT: 3.0, TE: 5.0, ER: 5.0, BL: 1.0, FU: 1.0, FE: 1.0, FB: 1.0, FG: 1.0, LA: 1.2, LG: 1.0, BU: 1.0, SC: 1.0, LT: 1.0})
C = 2.0                                                                # lato di un quadretto della cava
X0, X1, D0, D1 = -60.0, 62.0, -62.0, 58.0                              # la roccia
LIFT = 2.5                                                             # altezza di un gradone
LIBERI = ((-7, -30, 11), (-15, 32, 11), (0, 0, 11))                    # (x, d, raggio): qui nascono i personaggi e arrivano i veicoli
STRADA = ((79.0, 169.1), (29.3, 68.0), (-5.0, 73.5), (-17.2, 73.0), (-29.3, 69.3), (-39.7, 62.8), (-44.2, 58.6), (-113.8, -26.5))      # la sterrata (strade.json): gira attorno
FUGA = ((-18.0, 33.6), (-40.0, 60.0))                                  # passaggio vecchio verso la strada: di qui scappa chi scappa
RND = random.Random(1481)


def dal_filo(filo, x, d):
    """distanza da una spezzata."""
    out = 1e9
    for (a, b), (c, e) in zip(filo, filo[1:]):
        t = min(1, max(0, ((x - a) * (c - a) + (d - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2)))
        out = min(out, math.hypot(x - a - t * (c - a), d - b - t * (e - b)))
    return out


@contextmanager
def qui(x, d, gradi=0.0):
    """piano di lavoro con lo zero in (x, d), girato."""
    prima, a = list(kit.frame), math.radians(gradi)
    kit.frame[:] = [x, -d, math.cos(a), math.sin(a), math.sin(a), -math.cos(a)]
    yield
    kit.frame[:] = prima


# ---- la roccia: quadretti di 2 m, ognuno con la sua quota -------------------------
def pianta():
    """H = quota della cima (nan = fuori), S = quota del soffitto delle gallerie (nan = niente galleria)."""
    nx, nd = round((X1 - X0) / C), round((D1 - D0) / C)
    H, S = np.full((nx, nd), np.nan), np.full((nx, nd), np.nan)

    def zona(x0, x1, d0, d1, z, G=None):
        G = H if G is None else G
        G[round((x0 - X0) / C):round((x1 - X0) / C), round((d0 - D0) / C):round((d1 - D0) / C)] = z
    zona(-60, 62, -62, 50, 8.0)
    for x0, x1, d0, d1, z in ((-60, -52, -62, -40, 8.5), (-60, -50, 6, 24, 7.5), (0, 16, -62, -58, 8.5), (30, 62, -62, -50, 9.0), (52, 62, -20, 10, 9.0), (50, 62, 26, 44, 7.5), (56, 62, 10, 26, 8.5)):
        zona(x0, x1, d0, d1, z)
    zona(-60, 62, 44, 50, 6.0)                                         # verso la strada la parete è più bassa
    zona(-60, -44, 38, 50, 5.0)
    zona(20, 36, 44, 50, 5.5)
    zona(-52, -44, -44, 36, 5.0)                                       # gradoni di levante e di tramontana
    zona(-54, 34, -56, -50, 5.0)
    zona(-54, -44, -56, -44, 5.0)
    zona(-44, -38, -50, 38, 2.5)
    zona(-44, 34, -50, -44, 2.5)
    zona(-38, 42, -44, 44, 0.0)                                        # il piazzale
    zona(-46, -38, 16, 30, 0.0)                                        # rientri: dove si è tagliato di più
    zona(42, 48, 14, 36, 0.0)
    zona(34, 42, -50, -44, 0.0)
    zona(10, 22, -50, -44, 0.0)
    zona(-44, -40, -10, 6, 0.0)                                        # tagli delle due rampe, con lo spiazzo da cui si imboccano
    zona(-44, -38, 6, 12, 0.0)
    zona(-50, -46, -36, -20, 2.5)
    zona(-50, -44, -20, -14, 2.5)
    zona(18, 34, -34, -20, 1.0)                                        # il banco ancora in lavorazione
    zona(18, 22, -26, -20, 0.5)
    for x0, x1, d0, d1, z in ((-38, -28, -44, -34, 1.0), (-38, -34, -34, -30, 0.5), (-38, -32, 34, 44, 0.5), (34, 42, -44, -20, 0.5), (22, 42, 40, 44, 0.5), (34, 42, 4, 8, 0.5), (10, 34, -44, -42, 0.5)):
        zona(x0, x1, d0, d1, z)                                        # lingue basse lasciate dai tagli
    zona(30, 34, -14, -10, 4.0)                                        # testimone: un pilastro lasciato in piedi
    for d in (-26, -14, -2):                                           # tre gallerie a mezzogiorno, unite in fondo
        zona(42, 54, d, d + 6, 0.0, H)
        zona(42, 54, d, d + 6, 4.5, S)
    zona(50, 56, -26, 4, 0.0, H)
    zona(50, 56, -26, 4, 3.8, S)
    zona(-4, 8, 44, 50, 0.0)                                           # ingresso
    for x0, x1 in ((-8, -4), (8, 12)):                             # le spallette dell'ingresso scendono con l'argine
        for d, z in ((50, 4.5), (52, 3.0), (54, 2.0), (56, 1.0)):
            zona(x0, x1, d, d + 2, z)
    for i in range(nx):                                                # dove passa la sterrata la cava si ferma prima, a scalini
        for j in range(nd):
            x, d = X0 + (i + 0.5) * C, D0 + (j + 0.5) * C
            s = dal_filo(STRADA, x, d)
            if d > 50 or np.isnan(H[i, j]):
                continue
            if s < 23 and x < -8:
                H[i, j] = np.nan if s < 12.5 else 5.0 if s < 15.5 else max(H[i, j], 6.0)
            if d > 30 and dal_filo(FUGA, x, d) < 5.0:
                H[i, j] = np.nan if s < 12.5 else 0.0
    tetto = np.where(np.isnan(S), np.nan, 9.0)
    return H, S, tetto


_H = pianta()[0]


def pieni(h, s, t):
    """tratti di roccia di un quadretto: [(giù, su)]."""
    if np.isnan(h):
        return []
    return [(-0.6, h)] + ([] if np.isnan(s) else [(s, t)])


def meno(a, b):
    """dove c'è roccia in a e non in b: le pareti che si vedono."""
    out = []
    for lo, hi in a:
        pezzi = [(lo, hi)]
        for p, q in b:
            pezzi = [r for u, v in pezzi for r in ((u, min(v, p)), (max(u, q), v)) if r[1] - r[0] > 0.02]
        out += pezzi
    return tuple(out)


VERSI = {}                                                             # centro di ogni faccia aperta -> da che parte guarda


def segna(v, n):
    VERSI[tuple(np.round(np.mean(v, axis=0), 2))] = n


def rimetti_versi(ob):
    """kit.build() ricalcola il verso delle facce: sui solidi chiusi va bene, sulle superfici aperte lo sbaglia."""
    giri = 0
    for q in ob.data.polygons:
        n = VERSI.get(tuple(np.round(np.array(q.center), 2)))
        if n is not None and np.dot(n, q.normal) < 0:
            q.flip()
            giri += 1
    ob.data.update()
    print(ob.name, "facce rigirate:", giri, "su", len(VERSI))


def faccia(mat, pts, verso):
    """quadrilatero [(x, z, d)] girato verso `verso`."""
    v = [np.array(kit.P(*p)) for p in pts]
    n = np.cross(v[1] - v[0], v[2] - v[0])
    w = np.array(kit.P(*verso)) - np.array(kit.P(0, 0, 0))
    segna(v, w)
    kit.add(mat, [tuple(p) for p in v], [[0, 1, 2, 3] if n @ w > 0 else [3, 2, 1, 0]])


def rettangoli(M):
    """copre i quadretti uguali di una griglia (0 = niente) con pochi rettangoli: (valore, i0, i1, j0, j1)."""
    M, out = M.copy(), []
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            if not v:
                continue
            b = j
            while b < M.shape[1] and M[i, b] == v:
                b += 1
            a = i
            while a < M.shape[0] and (M[a, j:b] == v).all():
                a += 1
            M[i:a, j:b] = 0
            out.append((int(v), i, a, j, b))
    return out


def roccia(H, S, tetto, urto=False):
    nx, nd = H.shape
    X, D = lambda i: X0 + i * C, lambda j: D0 + j * C
    rng = np.random.default_rng(12)
    vecchio = nebbia(rng, 128, 2.2)
    # piani: piazzale, gradoni, cima, soffitti
    orlo = np.zeros(H.shape, bool)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k = np.roll(np.where(np.isnan(H), 99, H), (a, b), (0, 1))
        orlo |= k < np.where(np.isnan(H), 0, H) - 1.5
    cima = np.where(np.isnan(tetto), H, tetto)
    su = np.where(np.isnan(H), 0, np.round(np.nan_to_num(H) * 10) * 10 + 1)
    for v, i, a, j, b in rettangoli(np.where(np.isnan(S), su * 0, 45 * 10 + 1 + 10 * (S < 4))):           # soffitti
        z = 3.8 if v > 455 else 4.5
        faccia(TV, [(X(i), z, D(j)), (X(a), z, D(j)), (X(a), z, D(b)), (X(i), z, D(b))], (0, -1, 0))
    piano = np.where(np.isnan(H), 0, np.round(np.nan_to_num(H) * 10) * 10 + np.where((np.nan_to_num(H) > 5.4) & ~orlo, 2, 1))
    for v, i, a, j, b in rettangoli(piano):
        z = (v // 10) / 10
        faccia(ER if v % 10 == 2 else PI, [(X(i), z + 0.05 * (z == 0), D(j)), (X(a), z + 0.05 * (z == 0), D(j)), (X(a), z + 0.05 * (z == 0), D(b)), (X(i), z + 0.05 * (z == 0), D(b))], (0, 1, 0))
    for v, i, a, j, b in rettangoli(np.where(np.isnan(tetto), 0, 1)):
        faccia(ER, [(X(i), 9.0, D(j)), (X(a), 9.0, D(j)), (X(a), 9.0, D(b)), (X(i), 9.0, D(b))], (0, 1, 0))
    del cima
    # pareti
    T = lambda i, j: pieni(H[i, j], S[i, j], tetto[i, j]) if 0 <= i < nx and 0 <= j < nd else []

    def parete(asse, fisso, a, b, tratti, verso):
        """una parete lunga da a a b: asse = 0 corre lungo x, 1 lungo d."""
        p = (lambda u, z, o: (u, z, fisso + o * verso)) if asse == 0 else (lambda u, z, o: (fisso + o * verso, z, u))
        nn = (0, 0, verso) if asse == 0 else (verso, 0, 0)
        for lo, hi in tratti:
            if urto:
                faccia(TA, [p(a, lo, 0), p(b, lo, 0), p(b, hi, 0), p(a, hi, 0)], nn)
                continue
            u = a
            while u < b - 0.01:
                w = b if b - u < 7 else u + RND.choice((4, 6))
                quote = [lo] + [q for q in (0, 1.25, 2.5, 3.75, 5.0, 6.5, 8.0) if lo + 0.7 < q < hi - 0.7 and (q in (0, 2.5, 5.0) or RND.random() < 0.30)] + [hi]
                for k, (z0, z1) in enumerate(zip(quote, quote[1:])):
                    t = vecchio[int((u + 70) * 0.9) % 128, int((fisso + 70) * 0.9 + z0 * 5) % 128] + (0.20 if z1 == hi and hi > 4 else 0) + RND.uniform(-0.12, 0.12)
                    m = TL if t > 0.93 else TV if t > 0.50 else TA
                    o = 0.05 * (len(quote) - 2 - k) + RND.choice((0.0, 0.0, 0.03, 0.07))
                    faccia(m, [p(u, z0, o), p(w, z0, o), p(w, z1, o), p(u, z1, o)], nn)
                    if o > 0.001:                                      # il labbro sopra e i fianchi della fetta che sporge
                        faccia(PI, [p(u, z1, 0), p(w, z1, 0), p(w, z1, o), p(u, z1, o)], (0, 1, 0))
                        for e, s in ((u, -1), (w, 1)):
                            faccia(m, [p(e, z0, 0), p(e, z0, o), p(e, z1, o), p(e, z1, 0)], (s, 0, 0) if asse == 0 else (0, 0, s))
                    if z1 - z0 > 1.1 and RND.random() < 0.30:           # un taglio di sega rimasto a metà
                        c, g = RND.uniform(u + 0.5, w - 0.5), RND.uniform(0.5, 0.95) * (z1 - z0)
                        faccia(FU, [p(c, z1 - g, o + 0.006), p(c + 0.035, z1 - g, o + 0.006), p(c + 0.035, z1 - 0.02, o + 0.006), p(c, z1 - 0.02, o + 0.006)], nn)
                u = w
    for asse, (n, m) in ((0, (nd, nx)), (1, (nx, nd))):
        for k in range(n + 1):
            for verso in (1, -1):
                fila = []
                for q in range(m):
                    if asse == 0:
                        a, b = (T(q, k - 1), T(q, k)) if verso == 1 else (T(q, k), T(q, k - 1))
                    else:
                        a, b = (T(k - 1, q), T(k, q)) if verso == 1 else (T(k, q), T(k - 1, q))
                    fila.append(meno(a, b))
                q = 0
                while q < m:
                    e = q
                    while e < m and fila[e] == fila[q]:
                        e += 1
                    if fila[q]:
                        o = X0 if asse == 0 else D0
                        parete(asse, (D0 if asse == 0 else X0) + k * C, o + q * C, o + e * C, fila[q], verso)
                    q = e


# ---- l'argine degli scarti attorno ---------------------------------------------------
def argine(H, passo=3.0, urto=False):
    """dalla cima della roccia scende alla campagna; ai due passaggi si apre."""
    onda = nebbia(np.random.default_rng(5), 128, 2.0)
    xs, ds = np.arange(X0 - 18, X1 + 18.1, passo), np.arange(D0 - 18, 60.1, passo)

    def q(x, d):
        ex, ed = max(X0 + 0.5 - x, 0, x - X1 + 0.5), max(D0 + 0.5 - d, 0, (d - 49.5) * 1.75)
        n = onda[int(x * 0.8 + 200) % 128, int(d * 0.8 + 200) % 128] - 0.5
        lungo = 14.5 + 4 * n
        t = math.hypot(ex, ed) / lungo
        cresta = (5.4 if d > 40 else 7.2) if ed == 0 or d < 0 else 5.4
        if d > 34 and ed == 0:
            cresta = 5.4 if d > 42 else 7.2 - (d - 34) * 0.22
        if x < -40 and d > 34:
            cresta = min(cresta, 4.4)
        z = cresta * (1 - t) * (1 + 0.25 * math.sin(min(t, 1) * math.pi)) + (1.5 * n if 0 < t < 1.05 else 0)
        if d > 43:
            z = min(z, max(0.0, abs(x - 2.0) - 7.5) * 1.35 - 0.3)
        if d > 34:
            z = min(z, max(0.0, dal_filo(FUGA, x, d) - 5.4) * 1.35 - 0.3)
        oltre = x < -30 and -0.774 * x + 0.633 * d > 71.3              # di là dalla sterrata
        z = -0.5 if oltre else min(z, (dal_filo(STRADA, x, d) - 6.0) * 0.85)
        return max(z, -0.5)

    def sotto(x, d):
        """mai più alto della roccia che c'è lì."""
        i, j = int((x - X0) // C), int((d - D0) // C)
        h = H[i, j] if 0 <= i < H.shape[0] and 0 <= j < H.shape[1] else np.nan
        return q(x, d) if np.isnan(h) else min(q(x, d), h - 0.15)
    Q = np.array([[sotto(x, d) for d in ds] for x in xs])

    def dentro(x, d):
        """sotto c'è la roccia tutt'attorno: qui l'argine non serve."""
        i, j = (np.array([x - 1, x + 1]) - X0) // C, (np.array([d - 1, d + 1]) - D0) // C
        return i[0] >= 0 and j[0] >= 0 and i[1] < H.shape[0] and j[1] < H.shape[1] and not np.isnan(H[int(i[0]):int(i[1]) + 1, int(j[0]):int(j[1]) + 1]).any()
    pezzi = {}
    for i in range(len(xs) - 1):
        for j in range(len(ds) - 1):
            g = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if max(Q[a] for a in g) <= -0.1 or all(dentro(xs[a], ds[b]) for a, b in g):
                continue
            v = [(xs[a], Q[a, b], ds[b]) for a, b in g]
            alto = sum(p[1] for p in v) / 4
            m = ER if onda[int(xs[i] * 0.45 + 300) % 128, int(ds[j] * 0.45 + 90) % 128] + (0.12 if alto < 2.0 else 0) > 0.50 else TE
            k = (((0, 1, 2), (0, 2, 3)) if abs(v[0][1] - v[2][1]) < abs(v[1][1] - v[3][1]) else ((0, 1, 3), (1, 2, 3)))
            vs, fs = pezzi.setdefault(TE if urto else m, ({}, []))
            for t in k:
                segna([kit.P(*v[e]) for e in t], (0, 0, 1))
                fs.append([vs.setdefault(kit.P(*v[e]), len(vs)) for e in t][::-1])
    for m, (vs, fs) in pezzi.items():
        kit.add(m, list(vs), fs)


def quota(x, d):
    """quota del piano dove si posa un pezzo."""
    h = _H[min(max(int((x - X0) / C), 0), _H.shape[0] - 1), min(max(int((d - D0) / C), 0), _H.shape[1] - 1)]
    return 0.0 if np.isnan(h) else float(h)


# ---- quello che c'è dentro -------------------------------------------------------------
def rampe():
    wedge(PS, -44, -40, [(6.0, 0.0), (6.0, 0.06), (-10.0, 2.5), (-10.0, 0.0)])
    wedge(PS, -50, -46, [(-20.0, 2.4), (-20.0, 2.52), (-36.0, 5.0), (-36.0, 2.4)])


def scala():
    """dal gradone alto alla cima, scavata a gradini di tufo contro la parete."""
    n = 12
    for k in range(n):
        box(BL, -26 + k * 0.36, -26 + n * 0.36 + 0.9, 5.0 + k * 0.25, 5.25 + k * 0.25, -56.0, -54.7)


def occupato(x, d, r):
    if any(math.hypot(x - a, d - b) < q + r for a, b, q in LIBERI):
        return True
    return abs(x - 2) < 5.5 + r and d > 0 or (d > 26 and dal_filo(FUGA, x, d) < 5 + r)          # corsia dell'ingresso e via di fuga


def catasta(sol, x, d, gradi, lx, ld, lz, seme):
    """tufi (50 x 25 x 25 cm) accatastati, con l'ultima fila a metà e qualcuno caduto."""
    rnd, q = random.Random(seme), quota(x, d)
    with qui(x, d, gradi):
        sol(True)
        box(BL, -lx / 2, lx / 2, q, q + lz, -ld / 2, ld / 2)
        sol(False)
        for i in range(int(lx / 0.5)):
            for j in range(int(ld / 0.25)):
                if i < lx - rnd.uniform(0.2, 1.4) * lx * 0.7 and rnd.random() < 0.8:
                    a, b = -lx / 2 + i * 0.5, -ld / 2 + j * 0.25
                    box(TA, a + 0.01, a + 0.49, q + lz, q + lz + 0.245, b + 0.01, b + 0.24)
    for _ in range(rnd.randint(2, 5)):
        a = rnd.uniform(0, 6.28)
        a, b = x + math.cos(a) * (lx / 2 + 0.6), d + math.sin(a) * (ld / 2 + 0.6)
        with qui(a, b, rnd.uniform(0, 180)):
            box(TA, -0.25, 0.25, quota(a, b) + 0.04, quota(a, b) + 0.29, -0.125, 0.125)


def blocconi(sol):
    """i blocchi grossi, uno sull'altro come li lascia la pala: fanno anche da riparo."""
    for x, d, g, pezzi in ((-30, -38, 4, 2), (-26, -37.5, -7, 1), (14, -40, 2, 3), (18, -40.4, -4, 2), (22, -39.6, 6, 1), (36, 6, 86, 2), (36.4, 10, 93, 1), (-33, 6, 90, 2), (-33.4, 1.5, 84, 1),
                           (16, 12, 20, 1), (20, 16, -12, 2), (-22, 4, 70, 1), (14, -10, 8, 1), (-18, -16, 35, 1), (-24, -14, 10, 2), (28, 38, 3, 2), (24, 38.5, -5, 1)):
        if occupato(x, d, 1.0) and d < 44:
            print("blocco nella zona libera:", x, d)
        rnd, z = random.Random(int(x * 31 + d)), quota(x, d)
        for k in range(pezzi):
            lx, ld, lz = rnd.uniform(2.2, 2.7), rnd.uniform(1.1, 1.35), rnd.uniform(0.9, 1.1)
            with qui(x + rnd.uniform(-0.15, 0.15), d + rnd.uniform(-0.1, 0.1), g + rnd.uniform(-5, 5)):
                s = 0.05
                sol(True)
                box(RND.choice((TA, TV)), -lx / 2, lx / 2, z, z + lz - s, -ld / 2, ld / 2)
                sol(False)
                v = [kit.P(a, z + lz - s, b) for a, b in ((-lx / 2, -ld / 2), (lx / 2, -ld / 2), (lx / 2, ld / 2), (-lx / 2, ld / 2))] + [
                    kit.P(a, z + lz, b) for a, b in ((-lx / 2 + s, -ld / 2 + s), (lx / 2 - s, -ld / 2 + s), (lx / 2 - s, ld / 2 - s), (-lx / 2 + s, ld / 2 - s))]
                kit.add(TA, v, [[3, 2, 1, 0], [4, 5, 6, 7][::-1]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i][::-1] for i in range(4)])
            z += lz


def mucchio(sol, x, d, r, h, seme, mat=TE):
    """cono di scarti."""
    rng = np.random.default_rng(seme)
    giri, seg = 4, 12
    q0 = quota(x, d)
    v = [kit.P(x, q0 + h, d)]
    for k in range(1, giri + 1):
        for s in range(seg):
            a, q = 2 * math.pi * (s + 0.5 * (k % 2)) / seg, r * k / giri * rng.uniform(0.86, 1.12)
            z = h * (1 - k / giri) ** 1.15 * rng.uniform(0.85, 1.15) if k < giri else -0.1
            v.append(kit.P(x + q * math.cos(a), z + min(q0, quota(x + q * math.cos(a), d + q * math.sin(a))), d + q * math.sin(a)))
    f = [[0, 1 + (s + 1) % seg, 1 + s] for s in range(seg)]
    for k in range(giri - 1):
        a, b = 1 + k * seg, 1 + (k + 1) * seg
        f += [[a + s, a + (s + 1) % seg, b + (s + 1) % seg, b + s] for s in range(seg)]
    n = np.cross(np.array(v[2]) - v[0], np.array(v[1]) - v[0])
    f = [q if (n[2] > 0) else q[::-1] for q in f[:seg]] + f[seg:]
    sol(True)
    kit.add(mat, v, f)
    sol(False)


def sassi():
    """frammenti ai piedi delle pareti, sui gradoni e attorno ai mucchi."""
    rng = np.random.default_rng(77)
    posti = [(rng.uniform(-37, 41), -43.6 + rng.exponential(0.9), 0) for _ in range(34)] + [(-37.6 + rng.exponential(0.8), rng.uniform(-42, 42), 0) for _ in range(30)]
    posti += [(41.6 - rng.exponential(0.8), rng.uniform(5, 42), 0) for _ in range(18)] + [(rng.uniform(-36, 40), 43.6 - rng.exponential(0.8), 0) for _ in range(20)]
    posti += [(rng.uniform(-42, 9), rng.uniform(-49.6, -45), 2.5) for _ in range(16)] + [(rng.uniform(-51, -45), rng.uniform(-14, 34), 5) for _ in range(14)]
    posti += [(rng.uniform(-43.6, -39), rng.uniform(12.5, 15.5), 2.5) for _ in range(5)] + [(rng.uniform(43, 55), rng.choice((-25.5, -20.6, -13.6, -8.5, -1.6, 3.5)), 0) for _ in range(12)]
    for x, d, z in posti:
        z = quota(x, d)
        if z == 0 and occupato(x, d, 0.4):
            continue
        r = min(0.10 + rng.exponential(0.13), 0.55)
        m = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float) * rng.uniform(0.55, 1.0, (8, 3)) * r * np.array((1, 0.75, 0.85))
        a = rng.uniform(0, 3)
        v = [kit.P(x + p[0] * math.cos(a) - p[2] * math.sin(a), z + r * 0.45 + p[1], d + p[0] * math.sin(a) + p[2] * math.cos(a)) for p in m]
        kit.add(TA if rng.random() < 0.6 else TV, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def polvere():
    """chiazze larghe, più scure o più chiare: il piazzale non si ripete e davanti all'ingresso arriva fino alla sterrata."""
    rng = np.random.default_rng(31)
    for x0, x1, d0, d1 in ((-4, 8, 50, 66),):
        slab(PS, [(x0, -d1), (x1, -d1), (x1, -d0), (x0, -d0)], -0.5, 0.05)
    slab(PS, [(-5.5, -70.6), (10.0, -69.6), (8, -66), (-4, -66)], -0.5, 0.05)
    with qui(-29.0, 46.8, -50.2):
        box(PS, -3.5, 12.6, -0.5, 0.06, -4.0, 4.0)
    for x, d, r in ((2, 20, 9), (-8, -10, 12), (22, -2, 9), (-26, 24, 9), (-20, -30, 8), (28, 30, 8), (4, -30, 7), (30, 14, 6), (-30, -6, 6), (2, 40, 6), (12, 6, 7)):
        n, f = 30, rng.uniform(0.45, 1.25, 30)
        f = (f + np.roll(f, 1)) / 2
        v = [(x + r * f[k] * math.cos(2 * math.pi * k / n), 0.062, d + 0.8 * r * f[k] * math.sin(2 * math.pi * k / n)) for k in range(n)]
        v = [(max(-37.9, min(41.9, a)), z, max(-41.9, min(43.9, b))) for a, z, b in v]
        for k in range(n):
            segna([kit.P(x, 0.062, d), kit.P(*v[k]), kit.P(*v[(k + 1) % n])], (0, 0, 1))
        kit.add(PS, [kit.P(x, 0.062, d)] + [kit.P(*q) for q in v], [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)])


def piste():
    """le ruote hanno battuto il piazzale: strisce più scure dall'ingresso alla rampa e al banco."""
    def striscia(ps, largo):
        for (a, b), (c, e) in zip(ps, ps[1:]):
            n = math.hypot(c - a, e - b)
            ux, ud = -(e - b) / n * largo / 2, (c - a) / n * largo / 2
            faccia(PT, [(a + ux, 0.075, b + ud), (a - ux, 0.075, b - ud), (c - ux, 0.075, e - ud), (c + ux, 0.075, e + ud)], (0, 1, 0))
    for o in (-1.0, 1.0):
        striscia([(2 + o, 70.2), (2 + o, 30), (1 + o, 10), (-6 + o * 0.8, -8), (-14, -14 + o)], 0.55)
        striscia([(1 + o, 10), (8, 2 + o), (22, -4 + o), (36, -4 + o)], 0.5)
        striscia([(-14, -14 + o), (-30, 0 + o), (-37, 6 + o)], 0.5)


def banco(sol):
    """la pietra in lavorazione: tagli già fatti, tufi pronti da staccare, tagliatrice sui binari."""
    for k in range(27):
        d = -33.5 + k * 0.5
        if d < -26.2:
            box(FU, 18.3, 33.7, 1.0, 1.006, d, d + 0.03)
        else:
            box(FU, 22.2, 33.7, 1.0, 1.006, d, d + 0.03)
    for k in range(14):
        box(FU, 18.4 + k * 0.25, 18.43 + k * 0.25, 1.0, 1.007, -33.6, -30.4)
    for i in range(6):                                                 # una fila già alzata
        if i != 3:
            box(TA, 18.4 + i * 0.55, 18.88 + i * 0.55, 1.0, 1.25, -30.0, -29.75)
    for x in (24.6, 25.7):                                             # binari
        box(FE, x - 0.03, x + 0.03, 1.05, 1.12, -33.6, -20.5)
        box(FE, x - 0.06, x + 0.06, 1.03, 1.05, -33.6, -20.5)
    for k in range(14):
        box(LG, 24.3, 26.0, 1.0, 1.04, -33.3 + k * 0.95, -33.13 + k * 0.95)
    with qui(25.15, -26.8):
        for x in (-0.55, 0.55):
            box(FB, x - 0.05, x + 0.05, 0.26 + 1, 0.40 + 1, -0.95, 0.95)
            for d in (-0.75, 0.75):
                tube(FE, (x - 0.04, 1.23, d), (x + 0.04, 1.23, d), 0.11, seg=10)
        for d in (-0.9, 0.0, 0.9):
            box(FB, -0.6, 0.6, 1.28, 1.38, d - 0.05, d + 0.05)
        sol(True)
        box(FB, -0.42, 0.28, 1.38, 1.92, -0.72, 0.12)                  # motore col cofano e la marmitta
        sol(False)
        for k in range(5):
            box(BU, -0.43, 0.29, 1.50 + k * 0.07, 1.525 + k * 0.07, -0.60, -0.02)
        tube(FE, (-0.25, 1.92, -0.5), (-0.25, 2.42, -0.5), 0.035, seg=7)
        tube(FE, (-0.25, 2.42, -0.5), (-0.36, 2.52, -0.5), 0.035, seg=7)
        lathe(FG, 0.02, -0.38, 1.92, [(0, 0.0), (0.0, 0.16), (0.24, 0.16), (0.27, 0.0)], seg=10)
        tube(LA, (0.86, 1.18, 0.38), (0.90, 1.18, 0.38), 0.62, seg=22)  # disco della sega, mezzo dentro il taglio, col carter
        tube(FE, (0.30, 1.18, 0.38), (0.92, 1.18, 0.38), 0.05, seg=8)
        prism_l = [(0.38 + 0.70 * math.cos(a), 1.18 + 0.70 * math.sin(a)) for a in np.linspace(0.25, math.pi - 0.25, 9)]
        for x0, x1 in ((0.80, 0.83), (0.93, 0.96)):
            v = [kit.P(x, z, d) for x in (x0, x1) for d, z in prism_l]
            n = len(prism_l)
            kit.add(FB, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)])
        for x in (-0.35, 0.35):                                        # stegole
            tube(FE, (x, 1.36, 0.9), (x, 1.95, 1.45), 0.022, seg=6)
        tube(FE, (-0.42, 1.95, 1.45), (0.42, 1.95, 1.45), 0.022, seg=6)
        box(FE, 0.42, 0.55, 1.45, 1.70, 0.2, 0.5)


def gru():
    """derrick: albero, braccio che gira, tiranti, argano. Si vede dalla strada."""
    x, d, z = 24.0, -53.0, 5.0
    tube(FE, (x, z, d), (x, z + 9.5, d), 0.17, 0.12, seg=8)
    box(FE, x - 0.5, x + 0.5, z, z + 0.12, d - 0.5, d + 0.5)
    p, c = (x - 0.05, z + 0.9, d + 0.2), (x - 4.5, z + 6.6, d + 10.0)
    # braccio a traliccio: quattro correnti e le diagonali
    ax = np.array(c) - np.array(p)
    ax /= np.linalg.norm(ax)
    u = np.cross(ax, (0, 1, 0))
    u /= np.linalg.norm(u)
    w = np.cross(u, ax)
    n, L = 9, np.linalg.norm(np.array(c) - np.array(p))
    punti = [[tuple(np.array(p) + ax * L * k / n + (u * a + w * b) * (0.24 if 0 < k < n else 0.07)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in range(n + 1)]
    for k in range(n):
        for i in range(4):
            tube(FE, punti[k][i], punti[k + 1][i], 0.025, seg=4)
            if 0 < k < n:
                tube(FE, punti[k][i], punti[k + 1][(i + 1) % 4], 0.014, seg=3)
    cima = (x, z + 9.4, d)
    tube(FE, cima, c, 0.016, seg=4)
    for e in ((x - 17, 8.5 if False else 8.0, d - 6.5), (x + 13, 9.0, d - 5.5), (x + 11, 9.0, d + 1.0)):
        tube(FE, cima, e, 0.016, seg=4)
        box(FE, e[0] - 0.12, e[0] + 0.12, e[1] - 0.05, e[1] + 0.25, e[2] - 0.12, e[2] + 0.12)
    g = (c[0], 4.4, c[2])
    tube(FE, c, g, 0.014, seg=4)
    box(FG, g[0] - 0.13, g[0] + 0.13, g[1] - 0.45, g[1], g[2] - 0.09, g[2] + 0.09)
    tube(FE, (g[0], g[1] - 0.45, g[2]), (g[0], g[1] - 0.70, g[2]), 0.03, seg=5)
    tube(FE, (g[0], g[1] - 0.70, g[2]), (g[0] + 0.16, g[1] - 0.82, g[2]), 0.03, seg=5)
    tube(FE, (g[0] + 0.16, g[1] - 0.82, g[2]), (g[0] + 0.24, g[1] - 0.64, g[2]), 0.025, 0.01, seg=5)
    with qui(x + 1.6, d + 0.2):                                        # argano
        box(FB, -0.6, 0.6, z, z + 0.18, -0.45, 0.45)
        tube(FE, (-0.45, z + 0.5, 0), (0.45, z + 0.5, 0), 0.20, seg=10)
        for e in (-0.5, 0.45):
            box(FB, e, e + 0.06, z + 0.1, z + 0.8, -0.35, 0.35)
        box(FB, 0.55, 1.05, z + 0.1, z + 0.65, -0.3, 0.3)


def fusto(mat, x, z, d, steso=None, dentro=0.0):
    """bidone da 200 litri; steso = gradi se è coricato, dentro = quanto è interrato."""
    prof = [(0, 0.0), (0.0, 0.285), (0.02, 0.292), (0.28, 0.285), (0.295, 0.297), (0.31, 0.285), (0.57, 0.285), (0.585, 0.297), (0.60, 0.285), (0.86, 0.292), (0.88, 0.285), (0.865, 0.27), (0.865, 0.0)]
    if steso is None:
        lathe(mat, x, d, z - dentro, prof, seg=12)
        return
    a = math.radians(steso)
    c = lambda t: (x + math.cos(a) * t, z + 0.29 - dentro, d + math.sin(a) * t)
    for (t0, r0), (t1, r1) in zip(prof[1:-2], prof[2:-1]):
        if t1 > t0:
            tube(mat, c(t0 - 0.44), c(t1 - 0.44), r0, r1, seg=12)


def fusti(sol):
    """quelli della storia: in fila nella prima galleria, qualcuno a mezzo interrato negli scarti."""
    for k, (x, d) in enumerate(((52.6, -24.6), (53.3, -24.9), (52.9, -23.9), (53.6, -24.2), (54.3, -24.7), (54.4, -23.9), (53.2, -23.2), (54.9, -23.3))):
        fusto((FE, FB, FE, FG, FB, FE, FE, FB)[k], x, 0.05, d)
    solo_urto(lambda: box(FE, 52.2, 55.2, 0, 0.93, -25.2, -22.9))
    fusto(FB, 50.8, 0.05, -21.0, 25)
    fusto(FE, 35.2, 0.75, -37.2, 60, 0.10)
    fusto(FG, 37.4, 0.45, -35.8, -20, 0.16)
    fusto(FE, 36.6, 1.05, -39.0, None, 0.45)
    for k, (x, d) in enumerate(((42.7, 31.2), (43.4, 31.4))):
        fusto((FE, FB)[k], x, 0.05, d)


def baracca(sol):
    """tufi a vista, tetto di lamiera, porta azzurra, serbatoio."""
    x0, x1, d0, d1 = 43.4, 47.9, 20.0, 27.0
    sol(True)
    box(BL, x0, x1, 0, 2.5, d0, d1)
    sol(False)
    wedge(LA, x0 - 0.45, x1 + 0.05, [(d0 - 0.4, 2.52), (d1 + 0.4, 2.52), (d1 + 0.4, 2.58), (d0 - 0.4, 2.58)])
    for k in range(17):                                                # onde della lamiera
        d = d0 - 0.3 + k * 0.46
        box(LA, x0 - 0.47, x1, 2.58, 2.615, d, d + 0.13)
    for a, b in ((21.0, 0.4), (23.5, -0.2), (26.0, 0.5)):
        box(TV, x0 + 0.5 + b, x0 + 1.0 + b, 2.6, 2.84, a, a + 0.25)
    box(FU, x0 - 0.03, x0, 0, 2.08, 22.4, 23.46)                       # porta sul piazzale (guarda x negativa)
    box(FB, x0 - 0.07, x0 - 0.02, 0.06, 2.02, 22.47, 23.39)
    for k in range(4):
        box(FU, x0 - 0.075, x0 - 0.07, 0.06, 2.02, 22.67 + k * 0.18, 22.685 + k * 0.18)
    box(FE, x0 - 0.10, x0 - 0.07, 0.98, 1.10, 23.24, 23.34)
    box(FU, x0 - 0.03, x0, 0.95, 1.85, 24.6, 25.7)                     # finestra con la grata
    box(BU, x0 - 0.035, x0 - 0.028, 1.0, 1.8, 24.66, 25.64)
    for k in range(6):
        tube(FE, (x0 - 0.06, 0.96, 24.75 + k * 0.16), (x0 - 0.06, 1.84, 24.75 + k * 0.16), 0.012, seg=5)
    box(BL, x0 - 0.12, x0 + 0.02, 0.86, 0.95, 24.5, 25.8)
    lathe(LA, 46.4, 21.4, 2.62, [(0, 0.0), (0.0, 0.50), (1.05, 0.50), (1.15, 0.30), (1.17, 0.0)], seg=12)
    box(LG, x0 - 0.75, x0 - 0.45, 0.42, 0.47, 25.0, 26.6)              # panca
    for d in (25.15, 26.35):
        box(BL, x0 - 0.72, x0 - 0.48, 0.04, 0.42, d, d + 0.2)
    tube(LG, (42.4, 0, 18.4), (42.4, 7.2, 18.4), 0.12, 0.09, seg=7)    # palo della luce
    box(LG, 41.7, 43.1, 6.6, 6.7, 18.35, 18.45)
    tube(LA, (42.4, 5.6, 18.3), (41.5, 5.9, 18.2), 0.025, seg=5)
    lathe(LA, 41.4, 18.2, 5.72, [(0, 0.16), (0.14, 0.06), (0.16, 0.0)], seg=8)
    tube(BU, (42.4, 6.6, 18.5), (43.9, 2.7, 20.2), 0.012, seg=4)


def cancello(sol):
    """due pilastri di tufi, le ante aperte, il cartello."""
    for x in (-3.4, 7.4):
        sol(True)
        box(BL, x - 0.3, x + 0.3, 0, 2.3, 55.7, 56.3)
        sol(False)
        box(TV, x - 0.38, x + 0.38, 2.3, 2.42, 55.62, 56.38)
    for x, g, l in ((-3.05, 97, 4.6), (7.05, 74, 4.6)):
        with qui(x, 55.6, g):
            for z in (0.18, 1.0, 1.85):
                box(FE, 0, l, z, z + 0.05, -0.025, 0.025)
            for k in range(20):
                a = l * k / 19
                tube(FE, (a, 0.2, 0), (a, 1.88 if k % 19 else 1.98, 0), 0.012 if k % 19 else 0.03, seg=4)
            solo_urto(lambda: box(FE, 0, l, 0, 1.9, -0.05, 0.05))
    for x in (9.0, 11.2):
        tube(FE, (x, 0, 58.6), (x, 2.25, 58.6), 0.03, seg=6)
    box(SC, 8.8, 11.4, 1.05, 2.25, 58.63, 58.66)
    for t, z, h in (("CAVA", 1.98, 0.24), ("PERICOLO", 1.67, 0.17), ("VIETATO L'INGRESSO", 1.42, 0.12), ("AI NON ADDETTI", 1.21, 0.12)):
        kit.inscription(t, 8.95, 11.25, z, h, 58.665, LT, 2)


def gallerie():
    """puntelli di legno alle bocche."""
    for d in (-26, -14, -2):
        for e in (0.35, 5.65):
            box(LG, 42.9, 43.12, 0, 4.25, d + e - 0.11, d + e + 0.11)
        box(LG, 42.87, 43.15, 4.25, 4.48, d + 0.1, d + 5.9)


def urti(H, S, tetto):
    solo_urto(lambda: (roccia(H, S, tetto, urto=True), argine(H, 4.8, urto=True), rampe(), scala()))


# ---- texture -----------------------------------------------------------------------------
def texture():
    rng = np.random.default_rng(1481)

    def taglio(nome, patina, righe=1.0):
        """tufo segato: fili orizzontali della sega, una fuga ogni 25 cm, buchi e conchigliette, colature scure se è vecchio."""
        def f(u, v):
            n = 256
            k = 1 + 0.10 * (nebbia(rng, n, 1.6) - 0.5) + rng.normal(0, 0.022, (n, n))
            k = k + righe * (rng.normal(0, 0.030, (n, 1)) + 0.02 * np.sin(np.arange(n)[:, None] * 2 * math.pi / n * 40 + 3 * nebbia(rng, n, 2.0)))
            corso = (np.arange(n) * 10 // n)
            k = k * (1 + rng.uniform(-0.055, 0.055, 10)[corso])[:, None]
            for c in range(10):
                y = int(c * n / 10)
                k[y:y + 1] *= 0.80
                k[(y + 1) % n] *= 1.05
            buchi = nebbia(rng, n, 0.7)
            k = k * (1 - 0.22 * np.clip((buchi - 0.955) / 0.03, 0, 1))
            t = np.array(kit.COLORS[nome]) * k[..., None]
            fr = np.fft.fftfreq(n)
            col = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-2 * math.pi ** 2 * ((fr[:, None] * 34) ** 2 + (fr[None] * 5.0) ** 2))))
            col = np.argsort(np.argsort(col.ravel())).reshape(n, n) / n ** 2
            m = np.clip((col * 0.7 + nebbia(rng, n, 1.8) * 0.3 - 1 + patina) / 0.45, 0, 1)[..., None] * 0.42
            return t * (1 - m) + np.array((0.46, 0.415, 0.33)) * m
        return f

    def terra(nome, sassi, chiaro, verde=0.0):
        def f(u, v):
            n = 256
            t = np.array(kit.COLORS[nome]) * (1 + 0.13 * (nebbia(rng, n, 1.25) - 0.5) + 0.10 * (nebbia(rng, n, 0.9) - 0.5) + rng.normal(0, 0.03, (n, n)))[..., None]
            s = nebbia(rng, n, 0.9)
            m = np.clip((s - 1 + sassi) / 0.03, 0, 1)[..., None] * 0.8
            t = t * (1 - m) + np.array(chiaro) * m
            m = np.clip((nebbia(rng, n, 1.5) - 1 + verde) / 0.2, 0, 1)[..., None] * 0.6
            return t * (1 - m) + np.array((0.43, 0.43, 0.24)) * (0.8 + 0.4 * nebbia(rng, n, 0.8))[..., None] * m
        return f

    def piazzale(u, v):
        """polvere chiara sulla roccia segata: si intravedono i tagli a griglia."""
        n = 256
        k = 1 + 0.07 * (nebbia(rng, n, 1.0) - 0.5) + rng.normal(0, 0.018, (n, n))
        velo = np.clip(nebbia(rng, n, 1.3) * 1.6 - 0.5, 0, 1)
        g = np.zeros((n, n))
        g[(np.arange(n) * 12 % n) < 12] = 1
        g[:, (np.arange(n) * 6 % n) < 6] = 1
        k = k * (1 - 0.13 * g * velo) * (1 - 0.16 * np.clip((nebbia(rng, n, 0.8) - 0.96) / 0.02, 0, 1))
        return np.array(kit.COLORS[PI]) * k[..., None]
    img = {TA: dipingi(TA, 256, taglio(TA, 0.10), TA), TV: dipingi(TV, 256, taglio(TV, 0.42), TV), TL: dipingi(TL, 256, taglio(TL, 0.70, 0.6), TL),
           PI: dipingi(PI, 256, piazzale, PI), PS: dipingi(PS, 256, terra(PS, 0.05, (0.84, 0.78, 0.66)), PS), PT: dipingi(PT, 256, terra(PT, 0.10, (0.80, 0.73, 0.60)), PT),
           TE: dipingi(TE, 256, terra(TE, 0.16, (0.85, 0.79, 0.66), 0.10), TE), ER: dipingi(ER, 256, terra(ER, 0.05, (0.74, 0.70, 0.56), 0.36), ER)}
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img.update(scultura.pietre_texture(FILE, 7, {BL: ("conci", 128, 4, 2, 0.09, 0.62, 0.05), FU: r(.10), FE: r(.34, .04), FB: r(.22, .05), FG: r(.24, .05), LA: ("colature", 128, .20, (0.40, 0.25, 0.15)), LG: r(.20, .02),
                                               BU: r(.05, 0.0), SC: r(.10, .02), LT: r(.08, 0.0)}))
    return img


def arredi(H, tetto):
    """cespugli, erba secca e fichi d'India ai piedi dell'argine e sulla cima: "nome:x,z,scala,giro,su" (z = -d)."""
    rng = np.random.default_rng(9)
    posti, out = [], []

    def metti(nomi, x, d, s, su, lontani):
        if all(math.dist((x, d), p) > lontani for p in posti):
            posti.append((x, d))
            out.append(f"{nomi[rng.integers(0, len(nomi))]}:{x:.1f},{-d:.1f},{s:.2f},{int(rng.integers(0, 360))},{su:.2f}")
    while len(out) < 44:                                               # fuori, dove l'argine è finito
        x, d = rng.uniform(-88, 90), rng.uniform(-88, 62)
        fuori = math.hypot(max(X0 - x, 0, x - X1), max(D0 - d, 0, (d - 50) * 1.6))
        if 17 < fuori < 26 and dal_filo(STRADA, x, d) > 7 and not (d > 44 and abs(x - 2) < 13) and dal_filo(FUGA, x, d) > 9 and not (x < -30 and -0.774 * x + 0.633 * d > 60):
            metti(("arbusto_lentisco_1", "arbusto_lentisco_2", "erba_secca", "fico_india_1", "fico_india_2", "erba_secca"), x, d, rng.uniform(0.9, 1.5), 0.0, 4)
    alto = np.where(np.isnan(tetto), H, tetto)
    while len(out) < 76:                                               # sulla cima, lontano dall'orlo
        x, d = rng.uniform(X0 + 2, X1 - 2), rng.uniform(D0 + 2, 48)
        i, j = int((x - X0) // C), int((d - D0) // C)
        w = alto[i - 1:i + 2, j - 1:j + 2]
        if w.shape == (3, 3) and not np.isnan(w).any() and w.min() == w.max() and w.min() > 5.5:
            metti(("erba_secca", "arbusto_lentisco_1", "fico_india_3", "erba_secca"), x, d, rng.uniform(0.8, 1.3), w.min() - 0.04, 3)
    for x, d in ((-37.2, -20), (-36.8, 27), (40.8, 41.5), (-43, 33), (-49.5, 12), (30, -43.4), (-20, -49.4), (31.5, -55), (8, -49.3), (-53, -48), (41, 12)):
        metti(("erba_secca",) if quota(x, d) else ("arbusto_lentisco_1", "erba_secca"), x, d, rng.uniform(0.7, 1.1), quota(x, d), 1)
    return ";".join(out)


def scrivi(testo):
    """arredi e spazio libero nella riga del luogo di world.json."""
    f = os.path.join(kit.HERE, "..", "Assets/Salento/Resources/Salento/world.json")
    righe = open(f, encoding="utf-8").read().split("\n")
    i = next(k for k, l in enumerate(righe) if '"id": "%s"' % ID in l)
    l = re.sub(r', "(arredi|clearArea)": "[^"]*"', "", righe[i]).rstrip()
    coda = "," if l.endswith(",") else ""
    libero = ((79, 60), (79, -79), (-79, -79), (-79, 5), (-62, 28), (-46, 50), (-38, 61))                   # (x, d), attorno all'argine
    righe[i] = l.rstrip(",").rstrip()[:-1].rstrip() + ', "clearArea": "%s", "arredi": "%s" }%s' % (";".join(f"{-d:.1f},{-x:.1f}" for x, d in libero), testo, coda)
    json.loads("\n".join(righe))
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(righe))


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, 0.0), (1.0, 0.0))
    sol = scultura.collisioni_inizio()
    sol(False)
    H, S, tetto = pianta()
    roccia(H, S, tetto)
    argine(H)
    rampe()
    scala()
    polvere()
    piste()
    banco(sol)
    gru()
    fusti(sol)
    baracca(sol)
    cancello(sol)
    gallerie()
    blocconi(sol)
    for k, (x, d, g, lx, ld, lz) in enumerate(((12, 24, 4, 3.0, 1.0, 1.25), (12.6, 28, -3, 2.5, 1.0, 1.0), (17, 26, 88, 3.0, 1.0, 1.5), (-26, 12, 2, 3.0, 1.0, 1.25), (-26.4, 16, -4, 2.0, 1.0, 0.75), (30, 22, 90, 3.5, 1.0, 1.5),
                                               (31, 27, 90, 2.5, 1.0, 1.0), (4, -39.5, 0, 3.5, 1.0, 1.25), (-19, -41, 3, 2.5, 1.0, 1.0), (24, 6, 10, 3.0, 1.0, 1.0), (-43, 24, 90, 3.5, 1.0, 1.5), (13, -46.5, 0, 3.0, 1.0, 1.25))):
        if occupato(x, d, lx / 2):
            print("catasta nella zona libera:", x, d)
        catasta(sol, x, d, g, lx, ld, lz, k)
    for k, (x, d, r, h) in enumerate(((36.0, -38.5, 5.0, 1.9), (38.5, -46.5, 3.4, 1.7), (-34, -40.5, 3.2, 1.2), (37.5, 39, 4.2, 1.7), (-42, 27.5, 3.0, 1.3), (38, -9.5, 2.0, 0.8))):
        mucchio(sol, x, d, r, h, k)
    sassi()
    urti(H, S, tetto)
    ob = kit.build(ID)
    rimetti_versi(ob)
    ob["lod1_min"] = 0.45
    ob["lod1_spigoli"] = True                                          # muri fatti di facce staccate: da lontano gli angoli restano vivi
    ob["lod1_fermi"] = ",".join((TA, TV, TL, PI, PS, PT, TE, ER, BL, SC, LT))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=[(45, -(d + 3), 1.7) for d in (-26, -14, -2)] + [(53, 11, 1.7), (53, 20, 1.7), (53, 2, 1.7)]))
    scultura.collisioni_fine(ID + "_collisioni")
    urto = bpy.data.objects[ID + "_collisioni"]                        # anche i muri e il pavimento delle collisioni sono superfici aperte
    bm = bmesh.new()
    bm.from_mesh(urto.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(urto.data)
    bm.free()
    rimetti_versi(urto)
    urto["versi_giusti"] = True
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    if "arredi" in sys.argv:
        scrivi(arredi(H, tetto))
    kit.save()


if __name__ == "__main__":
    main()
