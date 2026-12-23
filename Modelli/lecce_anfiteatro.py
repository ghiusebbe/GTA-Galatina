"""
Anfiteatro romano di Lecce (lecce_anfiteatro), la parte scoperta in Piazza Sant'Oronzo: arena, gradinate, camminamento, stanze, scale, pilastri e
archi dell'anello esterno, muro e balaustra della piazza.

    blender -b Modelli/lecce_anfiteatro.blend --python Modelli/lecce_anfiteatro.py [-- bozza]

Piano di lavoro: x = est, y = nord, z = 0 al piano della piazza. La pianta è scritta in (s, r): s = metri lungo il filo interno del camminamento
(0 = ingresso a ovest, negativo = nord, positivo = sud); r da 0 (bordo dell'arena) a 1 (camminamento), poi 1 + i metri in fuori.
Fonti e misure: Tools/sorgenti/lecce_anfiteatro/.

Si scende dalla piazza al camminamento da due scale (est e sud-ovest); da lì si va sulle gradinate, giù fra i pilastri e, dal corridoio d'ingresso,
nell'arena.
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

ID = "lecce_anfiteatro"
GR, CO, RO, AR, CM, PI, OP, TE, RC, MU, MS, BA, CP, FE, PO, BU, PV, MA, SC, CF, CG, PS = ("anf_" + n for n in (
    "gradoni", "conci", "roccia", "arena", "camminamento", "pilastri", "opera", "terra", "lastre", "muro", "murodritto", "balaustra", "copertine",
    "ferro", "legno", "buio", "chianche", "macerie", "scale", "conci_f", "copertine_f", "cime"))
kit.COLORS.update({
    GR: (0.66, 0.60, 0.51), CO: (0.71, 0.65, 0.54), RO: (0.72, 0.62, 0.43), AR: (0.72, 0.65, 0.54), CM: (0.60, 0.56, 0.50), PI: (0.82, 0.68, 0.52),
    OP: (0.70, 0.60, 0.47), TE: (0.60, 0.52, 0.40), RC: (0.77, 0.71, 0.60), MU: (0.78, 0.65, 0.47), MS: (0.56, 0.50, 0.40), BA: (0.78, 0.71, 0.58),
    CP: (0.75, 0.69, 0.58), FE: (0.17, 0.16, 0.16), PO: (0.33, 0.19, 0.12), BU: (0.07, 0.06, 0.055), PV: (0.74, 0.68, 0.57),
    MA: (0.76, 0.67, 0.54), SC: (0.72, 0.67, 0.57)})
kit.COLORS[PS] = (0.66, 0.55, 0.43)
kit.COLORS[CF], kit.COLORS[CG] = kit.COLORS[CO], kit.COLORS[CP]
kit.TILE.update({GR: 3.2, CO: 3.6, RO: 3.0, AR: 6.0, CM: 5.0, PI: 3.0, OP: 2.2, TE: 5.0, RC: 3.0, MU: 5.0, MS: 5.0, BA: 3.0, CP: 3.0, FE: 1.0, PO: 1.2,
                 BU: 1.0, PV: 4.0, MA: 2.0, SC: 2.6, CF: 3.6, CG: 3.0, PS: 2.4})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (GR, RO, AR, CM, TE, RC, PV, BU, CF, CG)     # fogli: il verso lo decide la ricetta

# ---- pianta e quote ------------------------------------------------------------------------------------------------------
O = (5.0, -33.0)                                           # origine del modello rispetto al Sedile (metri est e nord)
EA = (27.9, -44.83, math.radians(2.75), 26.6, 16.5)        # ellisse dell'arena: centro, giro, semiassi
EW = (28.73, -42.41, math.radians(4.86), 38.46, 27.6)      # filo interno del camminamento
EO = (30.9, -43.8, math.radians(0.6), 43.3, 31.7)          # filo esterno
AX = -44.95                                                # asse dell'ingresso (y)
ZA, ZF, ZW, ZT = -6.7, -3.4, -1.15, 0.45                   # arena, fondo dello scavo esterno, camminamento, muro in cima alla cavea
PAV = 0.035
BORDO = [(8.2, -1.9), (10.2, -0.5), (12.5, 0.5), (15.1, 1.5), (17.9, 2.3), (19.7, 2.6), (23, 3.2), (26.2, 3.5), (31.1, 3.6), (35.3, 3.6), (37.1, -63.2),
         (-9.2, -59.6), (-9.7, -65.4), (-11, -66.5), (-25.6, -65), (-26.7, -63.9), (-25.6, -52.8), (-29.1, -52.4), (-27.3, -36.7), (-26.3, -32.9),
         (-24.8, -29), (-23.5, -26.1), (-22, -23.2), (-20.5, -20.6), (-18.8, -18), (-17, -15.6), (-14.8, -13), (-12.9, -11.2), (-10.9, -9.6), (-9.1, -8.2),
         (-7.1, -6.8), (-5.6, -5.9), (-3.3, -9.4), (-1.8, -8.1)]
BORDO = [(x - O[0], y - O[1]) for x, y in BORDO]
NE, SE, SO = BORDO[9], BORDO[10], BORDO[11]                # muro dritto a est e a sud


def _pt(e, u):
    x, y = e[3] * np.cos(u), e[4] * np.sin(u)
    c, s = math.cos(e[2]), math.sin(e[2])
    return np.stack([e[0] + x * c - y * s, e[1] + x * s + y * c], -1)


def _nor(e, u):
    x, y = e[4] * np.cos(u), e[3] * np.sin(u)
    n = np.hypot(x, y)
    c, s = math.cos(e[2]), math.sin(e[2])
    return np.stack([(x * c - y * s) / n, (x * s + y * c) / n], -1)


_u = np.radians(np.linspace(40, 340, 24001))
_p = _pt(EW, _u)
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(_p, axis=0).T))]
_lat = -(_p[:, 0] - EA[0]) * math.sin(EA[2]) + (_p[:, 1] - EA[1]) * math.cos(EA[2])
_k = np.where(_p[:, 0] < 10)[0]
_s -= _s[_k[np.abs(_lat[_k]).argmin()]]


def _raggio(p, d, e, verso):
    """metri da p lungo d fino all'ellisse e."""
    c, s = math.cos(e[2]), math.sin(e[2])
    x = p - np.array(e[:2])
    a = np.array([(x[0] * c + x[1] * s) / e[3], (-x[0] * s + x[1] * c) / e[4]])
    b = np.array([(d[0] * c + d[1] * s) / e[3], (-d[0] * s + d[1] * c) / e[4]])
    k, m, q = b @ b, a @ b, a @ a - 1
    return (-m + verso * math.sqrt(max(m * m - k * q, 0))) / k


_memo = {}


def _base(s):
    k = round(s, 4)
    if k not in _memo:
        u = float(np.interp(s, _s, _u))
        p, n = _pt(EW, u), _nor(EW, u)
        _memo[k] = (p, n, _raggio(p, -n, EA, -1), _raggio(p, n, EO, 1))
    return _memo[k]


def Q(s, r):
    """punto della pianta."""
    p, n, largo, _ = _base(s)
    d = (r - 1) * largo if r <= 1 else r - 1
    return (float(p[0] + n[0] * d) - O[0], float(p[1] + n[1] * d) - O[1])


def orlo(s):
    """r del filo esterno del camminamento."""
    return 1 + _base(s)[3]


def passo(s, r):
    """metri veri per ogni unità di s, a quella r."""
    return math.dist(Q(s + 0.3, r), Q(s - 0.3, r)) / 0.6


def piano(s, r):
    """piano di lavoro sull'anello: x verso sud (s che cresce), d in fuori."""
    n = _base(s)[1]
    kit.frame[:] = [*Q(s, r), -n[1], n[0], n[0], n[1]]


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def dentro(p, poli):
    c = False
    for (x0, y0), (x1, y1) in zip(poli, poli[1:] + poli[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def taglia(bordo, buchi):
    """triangoli del poligono bordo senza i buchi: (punti, facce)."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    pt, lati = [], []
    for c in [bordo] + buchi:
        o = len(pt)
        pt += [Vector(p) for p in c]
        lati += [(o + i, o + (i + 1) % len(c)) for i in range(len(c))]
    v, _, f, _, _, _ = delaunay_2d_cdt(pt, lati, [], 0, 1e-5)
    v = [tuple(p) for p in v]
    buone = []
    for t in f:
        c = (sum(v[i][0] for i in t) / 3, sum(v[i][1] for i in t) / 3)
        if dentro(c, bordo) and not any(dentro(c, b) for b in buchi):
            buone.append(list(t))
    return v, buone


def urta(v, f):
    """pezzo che sta solo nelle collisioni."""
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def urta_box(x0, x1, z0, z1, d0, d1):
    v = [kit.P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    urta(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def urta_gradino(x0, x1, z, sotto, bordo, dietro):
    """scalino per le collisioni: solo pedata e alzata."""
    urta([kit.P(x, h, d) for h, d in ((sotto, bordo), (z, bordo), (z, dietro)) for x in (x0, x1)], [[0, 1, 3, 2], [2, 3, 5, 4]])


def foglio(mat, bordo, buchi, z, vista=True, urto=True):
    """pavimento piatto visto da sopra."""
    v, f = taglia(bordo, buchi)
    v = [(x, y, z) for x, y in v]
    if vista:
        kit.add(mat, v, f)
    if urto:
        urta(v, f)


def semipiano(p, a, b):
    """parte del poligono convesso p a sinistra della retta a -> b."""
    q, n = [], len(p)
    f = lambda c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for i in range(n):
        c, d = p[i], p[(i + 1) % n]
        u, w = f(c), f(d)
        if u >= 0:
            q.append(c)
        if (u > 0) != (w > 0) and abs(u - w) > 1e-9:
            t = u / (u - w)
            if 1e-6 < t < 1 - 1e-6:
                q.append(tuple(c[k] + (d[k] - c[k]) * t for k in range(len(c))))
    return q


def libero(p, corridoio=True):
    """il poligono convesso senza quello che sta oltre i muri dritti e (corridoio) sopra il passaggio scoperto dell'ingresso."""
    p = semipiano(semipiano(p, SE, NE), SO, SE)
    if len(p) < 3:
        return []
    if not corridoio:
        return [p]
    yn, ys = AX - O[1] + 1.55, AX - O[1] - 1.55
    out = [semipiano(p, (0, yn), (1, yn)), semipiano(p, (1, ys), (0, ys))]
    return [q for q in out if len(q) > 2]


# ---- cavea ---------------------------------------------------------------------------------------------------------------
# anelli dall'arena in su: r0, r1, quota, materiale
RIGHE = 8
PASSO = 0.06
ANELLI = [(0.0, 0.045, -4.75, GR), (0.045, 0.10, -4.75, GR), (0.10, 0.155, -4.53, GR), (0.155, 0.215, -4.30, GR), (0.215, 0.285, -4.06, GR), (0.285, 0.325, -3.20, CG),
          (0.325, 0.385, -3.87, GR)] + [(0.385 + PASSO * k, 0.385 + PASSO * (k + 1), z, GR) for k, z in enumerate((-3.2, -2.72, -2.27, -1.77, -1.27, -0.82, -0.37, 0.08))] + \
         [(0.865, 1.0, ZT, CG)]
BOCCHE = [-49.0, -39.3, -29.2, -18.9, -9.9, 7.2, 15.9]                  # boccaporti
VARCHI = [-49.9, -40.6, -29.9, -20.2, -8.3, 4.2]                        # scale nel muro in alto
INGRESSO = 0.57                                                              # il passaggio scoperto arriva qui, poi comincia la volta
R_BOCCA = (0.385, 0.385 + 3 * PASSO)


def mezza(s, r, m):
    return m / passo(s, r)


def vuoto(s, r):
    """la gradinata qui manca (boccaporto, varco del parapetto, scala nel muro)?"""
    for b in BOCCHE:
        if R_BOCCA[0] < r < R_BOCCA[1] and abs(s - b) < mezza(b, 0.5, 0.72):
            return "bocca"
        if 0.285 < r < 0.325 and abs(s - b) < mezza(b, 0.3, 0.60):
            return "parapetto"
    for b in VARCHI:
        if r > 0.865 and abs(s - b) < mezza(b, 0.95, 0.62):
            return "varco"
    return None


def griglia(s0, s1, lungo):
    """tagli in s, coi bordi delle aperture al posto giusto."""
    fissi = {s0, s1}
    for b in BOCCHE:
        for m in (mezza(b, 0.5, 0.72), mezza(b, 0.3, 0.60)):
            fissi |= {b - m, b + m}
    for b in VARCHI:
        m = mezza(b, 0.95, 0.62)
        fissi |= {b - m, b + m}
    fissi = sorted(f for f in fissi if s0 <= f <= s1)
    out = []
    for a, b in zip(fissi, fissi[1:]):
        n = max(1, round((b - a) / lungo))
        out += [a + (b - a) * i / n for i in range(n)]
    return out + [s1]


def cavea():
    rng = random.Random(68)
    tagli = griglia(-66.0, 64.0, 0.95)
    scarto = {}

    def j(i, k):
        """gradoni consumati: ogni spigolo si sposta un poco."""
        if (i, k) not in scarto:
            q = 1.0 if ANELLI[k][3] == GR and k > 0 else 0.35
            scarto[i, k] = (rng.uniform(-0.006, 0.006) * q, rng.uniform(-0.045, 0.03) * q)
        return scarto[i, k]

    def metti(mat, v):
        kit.add(mat, v, [list(range(len(v)))])

    for i, (a, b) in enumerate(zip(tagli, tagli[1:])):
        m = (a + b) / 2
        nord = m < 0
        prima = ZA
        for k, (r0, r1, z, mat) in enumerate(ANELLI):
            v = vuoto(m, (r0 + r1) / 2)
            zz = -3.87 if v in ("bocca", "parapetto") else z
            corr = r1 <= INGRESSO + 0.02
            if k == 0 and not nord:
                zz = -4.75
            if v is None or v == "parapetto":
                da, db = j(i, k), j(i + 1, k)
                ea, eb = (j(i, k + 1), j(i + 1, k + 1)) if k + 1 < len(ANELLI) else ((0, 0), (0, 0))
                za, zb = zz + (da[1] if v is None else 0), zz + (db[1] if v is None else 0)
                giro = [(*Q(a, r0 + da[0]), za), (*Q(b, r0 + db[0]), zb), (*Q(b, r1 + eb[0]), zb), (*Q(a, r1 + ea[0]), za)]
                giro = giro[::-1] if (giro[1][0] - giro[0][0]) * (giro[2][1] - giro[0][1]) - (giro[1][1] - giro[0][1]) * (giro[2][0] - giro[0][0]) < 0 else giro
                for q in libero(giro, corr):
                    metti(GR if v else mat, q)
                # alzata verso l'arena (o all'indietro, dove si scende)
                if k and abs(zz - prima) > 0.01:
                    p, q = (*Q(a, r0 + da[0]), 0.0), (*Q(b, r0 + db[0]), 0.0)
                    lato = [p, q, (*Q(b, r0 + 0.004), 0.0), (*Q(a, r0 + 0.004), 0.0)]
                    for g in libero(lato, corr):
                        # solo il lato sull'arco
                        su = [c for c in g if min(abs((c[0] - p[0]) * (q[1] - p[1]) - (c[1] - p[1]) * (q[0] - p[0])), 9) < 1e-4 * math.dist(p[:2], q[:2]) + 2e-4]
                        if len(su) < 2:
                            continue
                        su.sort(key=lambda c: (c[0] - p[0]) * (q[0] - p[0]) + (c[1] - p[1]) * (q[1] - p[1]))
                        c, d = su[0], su[-1]
                        lo, hi = min(prima, zz) - 0.05, max(prima, zz)
                        t = lambda c: math.dist(c[:2], p[:2]) / math.dist(q[:2], p[:2])
                        hc, hd = hi + (da[1] + (db[1] - da[1]) * t(c)), hi + (da[1] + (db[1] - da[1]) * t(d))
                        if zz < prima:
                            hc = hd = hi
                        f = [(c[0], c[1], lo), (d[0], d[1], lo), (d[0], d[1], hd), (c[0], c[1], hc)]
                        # l'arena sta a destra andando verso s che cresce sul lato ovest: si controlla col centro
                        nx, ny = _base(m)[1]
                        n = ((f[1][1] - f[0][1]), -(f[1][0] - f[0][0]))
                        verso = -1 if zz > prima else 1
                        if (n[0] * nx + n[1] * ny) * verso < 0:
                            f = f[::-1]
                        metti(CF if mat == CG else GR, f)
            prima = zz
    # filo esterno del muro in cima, verso il camminamento
    for a, b in zip(tagli, tagli[1:]):
        if vuoto((a + b) / 2, 0.93):
            continue
        p, q = Q(a, 1), Q(b, 1)
        g = libero([(*p, 0), (*q, 0), (*Q(b, 0.995), 0), (*Q(a, 0.995), 0)], False)
        if not g or math.dist(p, q) < 0.05:
            continue
        g = [c for c in g[0]]
        c, d = g[0], g[1]
        nx, ny = _base((a + b) / 2)[1]
        if (d[1] - c[1]) * nx - (d[0] - c[0]) * ny < 0:
            c, d = d, c
        metti(CF, [(c[0], c[1], ZW - 0.1), (d[0], d[1], ZW - 0.1), (d[0], d[1], ZT), (c[0], c[1], ZT)])


def cavea_urti():
    """le stesse gradinate per le collisioni: ogni anello si taglia solo dove ha un'apertura."""
    def tagli(k, lungo=5.5):
        r = (ANELLI[k][0] + ANELLI[k][1]) / 2
        f = {-66.0, 64.0, -3.0, 3.0}
        for lista, m, si in ((BOCCHE, 0.72, R_BOCCA[0] < r < R_BOCCA[1]), (BOCCHE, 0.60, 0.285 < r < 0.325), (VARCHI, 0.62, r > 0.865)):
            if si:
                w = {0.72: 0.5, 0.60: 0.3, 0.62: 0.95}[m]
                f |= {b + l * mezza(b, w, m) for b in lista for l in (-1, 1)}
        f, out = sorted(f), []
        for a, b in zip(f, f[1:]):
            n = max(1, round((b - a) / lungo))
            out += [a + (b - a) * i / n for i in range(n)]
        return out + [64.0]

    def alta(m, k):
        v = vuoto(m, (ANELLI[k][0] + ANELLI[k][1]) / 2)
        return None if v in ("bocca", "varco") else -3.87 if v == "parapetto" else ANELLI[k][2]
    for k, (r0, r1, z, mat) in enumerate(ANELLI):
        corr = r1 <= INGRESSO + 0.02
        t = tagli(k)
        for a, b in zip(t, t[1:]):
            h = alta((a + b) / 2, k)
            if h is not None:
                for g in libero([(*Q(a, r0), h), (*Q(b, r0), h), (*Q(b, r1), h), (*Q(a, r1), h)], corr):
                    urta(g, [list(range(len(g)))])
        if k:
            t = sorted(set(t) | set(tagli(k - 1))) if vuoto(BOCCHE[0], (r0 + r1) / 2) != vuoto(BOCCHE[0], r0 - 0.01) or r0 == 0.865 else t
            for a, b in zip(t, t[1:]):
                h, h0 = alta((a + b) / 2, k), alta((a + b) / 2, k - 1)
                if b - a < 1e-3 or h is None or h0 is None or abs(h - h0) < 0.01:
                    continue
                for g in libero([(*Q(a, r0), 0), (*Q(b, r0), 0), (*Q(b, r0 + 0.01), 0), (*Q(a, r0 + 0.01), 0)], corr):
                    if len(g) == 4:
                        urta([(*g[0][:2], h0), (*g[1][:2], h0), (*g[1][:2], h), (*g[0][:2], h)], [[0, 1, 2, 3]])
    t = tagli(len(ANELLI) - 1)
    for a, b in zip(t, t[1:]):
        if not vuoto((a + b) / 2, 0.93):
            for g in libero([(*Q(a, 1), 0), (*Q(b, 1), 0), (*Q(b, 0.99), 0), (*Q(a, 0.99), 0)], False):
                urta([(*g[0][:2], ZW - 0.1), (*g[1][:2], ZW - 0.1), (*g[1][:2], ZT), (*g[0][:2], ZT)], [[0, 1, 2, 3]])


def podio(sol):
    """a sud il podio di lastre col bordo tondo; a nord la roccia nuda, con la fascia di pietra in basso e due porte."""
    rng = random.Random(12)
    # ---- sud
    passo_ = 1.25
    s = -0.2
    while s < 63.0:
        s1 = s + passo_
        p, q = Q(s, 0.0), Q(s1, 0.0)
        g = libero([(*p, 0), (*q, 0), (*Q(s1, 0.05), 0), (*Q(s, 0.05), 0)])
        if g and min(c[1] for c in g[-1]) < AX - O[1] and len(g[-1]) > 3:
            piano((s + s1) / 2, 0.0)
            m = math.dist(p, q) / 2
            if abs(min(c[1] for c in g[-1]) - min(p[1], q[1])) < 0.6:
                sol(True)
                kit.box(CP, -m, m, ZA - 0.1, -4.52, 0.02, 0.55)
                sol(False)
                q = rng.uniform(0.0, 0.025)
                kit.box(CP, -m + 0.012, m - 0.012, ZA - 0.05, -4.55, -0.04 - q, 0.1)
                for _ in range(5):
                    x, z = rng.uniform(-m + 0.1, m - 0.1), rng.choice((ZA + 0.55, ZA + 1.3, ZA + 1.8)) + rng.uniform(-0.12, 0.12)
                    e = rng.uniform(0.018, 0.034)
                    kit.add(BU, [kit.P(x + a * e, z + b * e, -0.045 - q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]])
                kit.wedge(CP, -m, m, [(-0.02, -4.60), (-0.16, -4.54), (-0.19, -4.42), (-0.12, -4.31), (0.05, -4.26), (0.34, -4.27), (0.46, -4.36), (0.50, -4.60)])
        s = s1
    # ---- nord: strati di roccia
    porte = [(-20.4, 0.62), (-53.0, 0.62)]
    tagli = [-1.0]
    fissi = sorted([b + m * k / passo(b, 0) for b, m in porte for k in (-1, 1)] + [-66.0], reverse=True)
    for f in fissi:
        a = tagli[-1]
        n = max(1, round((a - f) / 0.8))
        tagli += [a + (f - a) * i / n for i in range(1, n + 1)]
    livelli = [ZA - 0.05, ZA + 0.55, ZA + 0.72, ZA + 0.95, ZA + 1.12, ZA + 1.32, ZA + 1.50, ZA + 1.72, -4.72]
    fuori = {}

    def pt(s, k):
        key = (round(s, 3), k)
        if key not in fuori:
            r = 0.0 if k == 0 else 0.06 if k == 1 else (0.22 if k % 2 else 0.05) * rng.uniform(0.5, 1.3) + 0.05 * k * 0.5
            fuori[key] = (r / _base(s)[2], livelli[k] + (rng.uniform(-0.05, 0.05) if 1 < k < 8 else 0))
        r, z = fuori[key]
        return (*Q(s, r), z)
    for a, b in zip(tagli, tagli[1:]):
        m = (a + b) / 2
        porta = any(abs(m - c) < w / passo(c, 0) for c, w in porte)
        for k in range(8):
            if porta and k < 6:
                continue
            f = [pt(a, k), pt(b, k), pt(b, k + 1), pt(a, k + 1)]              # s che cala = verso nord-est: l'arena è a sinistra
            nx, ny = _base(m)[1]
            n = (f[1][1] - f[0][1], -(f[1][0] - f[0][0]))
            if n[0] * nx + n[1] * ny > 0:
                f = f[::-1]
            for g in libero(f):
                if g[0][1] > AX - O[1]:
                    kit.add(GR if k == 0 else RO, g, [list(range(len(g)))])
    for a in np.arange(-64, -3.0, 4.0):
        p, q = Q(a, 0.02), Q(a + 4, 0.02)
        for g in libero([(*p, 0), (*q, 0), (*Q(a + 4, 0.05), 0), (*Q(a, 0.05), 0)]):
            if g[0][1] > AX - O[1] and len(g) > 3:
                urta([(c[0], c[1], z) for z in (ZA - 0.2, -4.75) for c in g[:2]], [[1, 0, 2, 3]])
    for c, w in porte:
        piano(c, 0.0)
        for l in (-1, 1):
            kit.box(CO, l * w - 0.02 * l, l * (w + 0.14), ZA, ZA + 1.42, 0.0, 0.7)
        kit.box(CO, -w - 0.14, w + 0.14, ZA + 1.38, ZA + 1.62, 0.02, 0.7)
        legno(-w, w, ZA, ZA + 1.42, 0.40)
        kit.box(CO, -w, w, ZA - 0.1, ZA + 0.02, -0.10, 0.45)                # soglia


def legno(x0, x1, z0, z1, d):
    """porta di tavole verticali."""
    n = max(2, round((x1 - x0) / 0.22))
    kit.box(PO, x0, x1, z0, z1, d, d + 0.08)
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        kit.box(PO, a + 0.012, a + (x1 - x0) / n - 0.012, z0 + 0.03, z1 - 0.03, d - 0.025, d + 0.02)


def boccaporti(sol):
    for b in BOCCHE:
        g = libero([(*Q(b - 1, 0.4), 0), (*Q(b + 1, 0.4), 0), (*Q(b + 1, 0.56), 0), (*Q(b - 1, 0.56), 0)], False)
        if not g or len(g[0]) != 4:
            continue
        L = _base(b)[2]
        piano(b, 1.0)
        d0, d1 = (R_BOCCA[0] - 1) * L, (R_BOCCA[1] - 1) * L
        zf, zt = -3.87, -1.70
        sol(True)                                                            # anche il pavimento: senza, ci si cade attraverso
        kit.add(GR, [kit.P(x, zf, d) for x, d in ((-0.8, d0 - 0.05), (0.8, d0 - 0.05), (0.8, d1), (-0.8, d1))], [[0, 1, 2, 3]])
        for l in (-1, 1):                                                    # fianchi in discesa
            x0, x1 = sorted((l * 0.50, l * 0.80))
            kit.wedge(CO, x0, x1, [(d0 + 0.02, zf - 0.05), (d1 + 0.05, zf - 0.05), (d1 + 0.05, zt + 0.10), (d0 + 0.02, -2.95)])
        kit.box(CO, -0.8, 0.8, zf - 0.05, zt + 0.02, d1 - 0.10, d1 + 0.20)
        sol(False)
        kit.wedge(CP, -0.52, 0.52, [(d1 - 0.42, zt - 0.38), (d1 + 0.02, zt - 0.38), (d1 + 0.02, zt + 0.08), (d1 - 0.42, zt - 0.10)])
        legno(-0.44, 0.44, zf, zt - 0.42, d1 - 0.16)
        # varco nel parapetto: due muretti che scendono verso l'arena
        e0, e1 = (0.215 - 1) * L, (0.325 - 1) * L
        for l in (-1, 1):
            x0, x1 = sorted((l * 0.58, l * 0.84))
            kit.wedge(CO, x0, x1, [(e0, -4.35), (e1 + 0.01, -4.35), (e1 + 0.01, -3.17), ((0.285 - 1) * L, -3.17), (e0 + 0.05, -3.74)])
    for b in VARCHI:
        L = _base(b)[2]
        piano(b, 1.0)
        n = 7
        d0 = -0.135 * L
        for i in range(n):                                                   # dal gradone più alto giù al camminamento
            a = d0 + (-d0 + 0.02) * i / n
            z = 0.08 - (0.08 - ZW) * (i + 1) / (n + 1)
            kit.box(SC, -0.63, 0.63, ZW - 0.1, z, a, a + (-d0 + 0.02) / n + 0.02)
            urta_gradino(-0.63, 0.63, z, z - (0.08 - ZW) / (n + 1), a + (-d0 + 0.02) / n, a - 0.2)
        for l in (-1, 1):
            x0, x1 = sorted((l * 0.62, l * 0.70))
            sol(True)
            kit.box(CO, x0, x1, ZW - 0.1, ZT + 0.01, d0, 0.01)
            sol(False)
        # scaletta: un mezzo gradino su ogni gradone, fino al corridoio
        alt = [-3.87] + [a[2] for a in ANELLI[7:15]]
        for k in range(8):
            r0 = 0.385 + PASSO * k
            z = (alt[k] + alt[k + 1]) / 2
            vicino = min(BOCCHE, key=lambda q: abs(q - b))
            sb, largo = b, mezza(vicino, r0, 1.38)
            if r0 < R_BOCCA[1] + 0.03 and abs(vicino - b) < largo:          # di fianco al boccaporto, non sopra
                sb = vicino + math.copysign(largo, b - vicino)
            L = _base(sb)[2]
            piano(sb, 1.0)
            w = PASSO * L * 0.5
            dd = (r0 - 1) * L
            kit.box(CO, -0.42, 0.42, alt[k] - 0.05, z, dd - w, dd + 0.03)
            urta_gradino(-0.42, 0.42, z, alt[k], dd - w, dd + 0.03)


# ---- ingresso ------------------------------------------------------------------------------------------------------------
X0, X1 = -20.5 - O[0], -4.2 - O[0]                          # la rampa: dallo scavo esterno all'arena
YN, YS = AX - O[1] + 1.55, AX - O[1] - 1.55


def rampa(x):
    return ZF + (ZA - ZF) * min(1.0, max(0.0, (x - X0) / (X1 - X0)))


def corridoio(sol):
    rng = random.Random(3)
    # pavimento
    n = 10
    xs = [X0 + (X1 - X0) * i / n for i in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        f = [(a, YS - 0.05, rampa(a)), (b, YS - 0.05, rampa(b)), (b, YN + 0.05, rampa(b)), (a, YN + 0.05, rampa(a))]
        kit.add(RC, f, [[0, 1, 2, 3]])
    f = [(X0, YS - 0.05, ZF), (X1, YS - 0.05, ZA), (X1, YN + 0.05, ZA), (X0, YN + 0.05, ZF)]
    urta(f, [[0, 1, 2, 3]])
    xa = -14.55 - O[0]                                      # la volta comincia sotto il filo esterno del camminamento
    zc = lambda x: -2.45 + (-3.55 + 2.45) * (x - xa) / (X1 - xa)          # imposta della volta
    fr = lambda x: 1.0 + 0.35 * (x - xa) / (X1 - xa)                      # freccia
    # fianchi sotto la volta, a filari, e volta a botte che scende
    for lato, y in ((1, YN), (-1, YS)):
        kit.slab(OP, [(xa, y), (X1, y), (X1, y + lato * 0.5), (xa, y + lato * 0.5)], ZA - 0.4, -3.2)
        v = [(x, yy, z) for x in (xa, X1) for yy in (y, y + lato * 0.5) for z in (ZA - 0.4, -2.4)]
        urta(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    m = 8
    kit.set_frame((X1, YN), (X1, YS))                       # si guarda dall'arena: x verso sud
    kit.frame[:] = [0.0, AX - O[1], 0.0, 1.0, 1.0, 0.0]     # x = nord, d = est
    for a, b in ((xa, (xa + X1) / 2), ((xa + X1) / 2, X1)):
        for i in range(m):
            t0, t1 = math.pi * i / m, math.pi * (i + 1) / m
            p = [(1.55 * math.cos(t), math.sin(t)) for t in (t0, t1)]
            v = [kit.P(p[k][0], zc(x) + fr(x) * p[k][1], x) for x in (a, b) for k in (0, 1)] + [kit.P(p[k][0] * 1.15, zc(x) + fr(x) * p[k][1] + 0.12, x) for x in (a, b) for k in (0, 1)]
            kit.add(OP, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 2, 6, 4], [1, 5, 7, 3], [0, 4, 5, 1], [2, 3, 7, 6]])
    v = [kit.P(x, zc(d) + fr(d), d) for d in (xa, X1) for x in (-1.55, 1.55)]
    urta(v, [[0, 1, 3, 2]])
    # bocca verso l'arena: arco rustico nel taglio della cavea
    zs = zc(X1)
    alto = -1.80
    arco = [(1.55 * math.cos(math.pi * i / 10), zs + 1.35 * math.sin(math.pi * i / 10)) for i in range(11)]
    for (x0, z0), (x1, z1) in zip(arco, arco[1:]):          # muro sopra l'arco
        kit.prism(OP, [(x0, z0), (x0, alto + rng.uniform(-0.1, 0.12)), (x1, alto + rng.uniform(-0.1, 0.12)), (x1, z1)], X1 - 0.95, X1 + 0.10)
    urta_box(-2.2, 2.2, zs + 1.35, alto, X1 - 0.35, X1 + 0.10)
    for i in range(11):                                     # cunei
        t0, t1 = math.pi * (i + 0.04) / 11, math.pi * (i + 0.96) / 11
        e = rng.uniform(1.18, 1.34)
        pp = [(1.55 * math.cos(t) * k, zs + 1.35 * math.sin(t) * k) for t, k in ((t0, 1), (t0, e), (t1, e), (t1, 1))]
        kit.prism(CO, pp, X1 + 0.02, X1 + 0.16 + rng.uniform(0, 0.05))
    for l in (-1, 1):
        kit.box(CO, *sorted((l * 1.55, l * 2.0)), ZA - 0.1, zs, X1 - 0.3, X1 + 0.14)
    # bocca verso lo scavo
    zs = zc(xa)
    arco = [(1.55 * math.cos(math.pi * i / 10), zs + 1.0 * math.sin(math.pi * i / 10)) for i in range(11)]
    for (x0, z0), (x1, z1) in zip(arco, arco[1:]):
        kit.prism(PI, [(x0, z0), (x0, ZW - 0.12), (x1, ZW - 0.12), (x1, z1)], xa - 0.25, xa + 0.3)
    for l in (-1, 1):
        kit.box(PI, *sorted((l * 1.5, l * 2.3)), rampa(xa) - 0.2, ZW - 0.12, xa - 0.25, xa + 0.3)
    kit.set_origin()
    # fianchi del passaggio scoperto: grandi blocchi, la cima scende verso l'arena
    prof = [(a[0], a[2]) for a in ANELLI] + [(1.0, ZT)]

    def quota(x, y):
        """quota della gradinata in quel punto (la r si trova provando)."""
        lo, hi = 0.0, 1.0
        s0 = -2.5 if y > AX - O[1] else 2.5
        for _ in range(3):
            lo, hi = -0.2, 1.0
            for _ in range(18):
                r = (lo + hi) / 2
                if Q(s0, r)[0] > x:
                    lo = r
                else:
                    hi = r
            q = Q(s0, r)
            s0 += (q[1] - y) / passo(s0, r)
        return max([ZA] + [a[2] for a in ANELLI if a[0] <= r]), r
    for lato, y in ((1, YN), (-1, YS)):
        xf = X1
        while quota(xf, y)[1] > -0.005 and xf < 12:
            xf += 0.1
        cima = lambda x: -1.95 + (x - X1) / (xf - X1) * (-4.12 + 1.95)
        d0, d1 = sorted((-y, -(y + lato * 0.5)))
        kit.prism(CO, [(X1 - 0.1, ZA - 0.2), (xf, ZA - 0.2), (xf, cima(xf)), (X1 - 0.1, cima(X1 - 0.1))], d0, d1)
        sotto = [(X1, cima(X1) - 0.02), (xf + 0.03, cima(xf) - 0.03), (xf + 0.03, cima(xf) + 0.09), (X1, cima(X1) + 0.10)]
        kit.prism(CP, sotto, d0 - 0.04, d1 + 0.04)
        e0, e1 = sorted((-(y - lato * 0.04), -(y + lato * 0.62)))
        kit.box(CP, xf - 0.62, xf + 0.05, ZA - 0.2, cima(xf - 0.62) - 0.12, e0, e1)                # lastra d'angolo
        kit.box(OP, X1 + 0.1, X1 + 1.0, ZA - 0.1, -4.4, *sorted((-(y - lato * 0.06), -(y + lato * 0.2))))
        v = [(x, yy, z) for x in (X1 - 0.1, xf + 0.05) for yy in (y, y + lato * 0.55) for z in (ZA - 0.4, cima(x) + 0.08)]
        urta(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    # rocchio di colonna e pietre nel passaggio
    kit.lathe(MA, 1.4 - O[0], -(YN - 0.75), ZA, [(0, 0.40), (0.55, 0.38), (0.56, 0.30)], seg=12)
    for x, y, r in ((0.2, YN - 0.55, 0.26), (-1.2, YS + 0.5, 0.30), (-0.5, YS + 0.45, 0.22), (2.3, YS + 0.6, 0.28)):
        kit.lathe(MA, x - O[0], -y, ZA - 0.03, [(0, r), (r * 0.9, r * 0.95), (r * 1.2, r * 0.45)], seg=6)


# ---- anello esterno ------------------------------------------------------------------------------------------------------
MURI = [-56.9, -52.8, -49.5, -46.15, -42.85, -39.6, -36.3, -33.0, -29.75, -26.45, -23.25, -20.0, -17.05, -14.5, -12.0, -9.2, -6.5, -3.55]
MURI_S = [0.35, 2.6, 4.9, 7.4, 9.6]
# S = scala, C = stanza chiusa in fondo, R = passaggio che scende, col cancello; dal muro più a est
VANI = "RSCRSCRSCRSCRSCRS"
ALTE = [3.5, 3.45, 3.4, 3.6, 3.55, 3.3, 3.35, 3.5, 3.3, 3.45, 4.0, 4.0, 4.0, 3.5, 3.4, 3.6, 3.3, 3.5]


def masso(mat, x0, x1, z0, z1, d0, d1, rng, j, rotto=False):
    """blocco di pietra consumato: gli spigoli verticali escono e rientrano, quello in cima (rotto) è smussato e sbilenco."""
    q = [[rng.uniform(-j, j * 0.5) for _ in range(2)] for _ in range(4)]
    v = []
    for h in range(3 if rotto else 2):
        for k, (sx, sd) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            e = [q[k][0] + rng.uniform(-j, j) * 0.4, q[k][1] + rng.uniform(-j, j) * 0.4]
            z = z0
            if h:
                z = z1 - (0.02 if not rotto else (z1 - z0) * rng.uniform(0.28, 0.42) if h == 1 else rng.uniform(-0.03, 0.09))
                z = z1 if not rotto else z
            if h == 2:
                e = [e[0] - rng.uniform(0.05, 0.13), e[1] - rng.uniform(0.05, 0.13)]
            v.append(kit.P((x0 if sx < 0 else x1) + sx * e[0], z, (d0 if sd < 0 else d1) + sd * e[1]))
    f = [[3, 2, 1, 0]]
    for h in range(len(v) // 4 - 1):
        f += [[4 * h + k, 4 * h + (k + 1) % 4, 4 * h + 4 + (k + 1) % 4, 4 * h + 4 + k] for k in range(4)]
    n = len(v)
    kit.add(mat, v, f + [[n - 4, n - 3, n - 2, n - 1]])


def filari(x0, x1, z0, z1, d0, d1, rng, mat=PI, alto=0.5, consumo=0.03, mezzo=True, cima=True):
    """muratura a grandi blocchi, un filare alla volta, ognuno un poco diverso; quello in cima è rotto e annerito (cima)."""
    n = max(1, round((z1 - z0) / alto))
    j = 0.02 + consumo * 0.6
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        ultimo = cima and i == n - 1
        if ultimo:
            b += rng.uniform(-0.06, 0.10)
        tagli = [x0, x1]
        if mezzo and x1 - x0 > 0.9:
            tagli.insert(1, x0 + (x1 - x0) * rng.uniform(0.35, 0.65))
        for x, y in zip(tagli, tagli[1:]):
            q = rng.uniform(-0.015, 0.015)
            masso(PS if ultimo and mat == PI else mat, x, y, a, b, d0 + q, d1 + q, rng, j, ultimo)


def pilastro(s, r0, r1, largo, alto, rng, sol, base=True, lesena=True, testa=None, cima=True):
    """pilastro dell'anello: basetta modanata, filari, lesena sulla faccia di fuori, un blocco rotto in cima."""
    piano(s, r0)
    w, p = largo / 2, r1 - r0
    z = ZF
    if base:
        o = 0.13
        kit.box(PI, -w - o, w + o, z - 0.1, z + 0.17, -o * 0.4, p + o * 1.6)
        for oo, h0, h1 in ((0.10, 0.17, 0.24), (0.055, 0.24, 0.31)):
            kit.box(PI, -w - oo, w + oo, z + h0, z + h1, -oo * 0.4, p + oo * 1.5)
        z += 0.31
    filari(-w, w, z, ZF + alto, 0.0, p, rng, cima=cima)
    if lesena:
        filari(-w * 0.55, w * 0.55, z, ZF + alto - (rng.uniform(0.1, 0.5) if cima else 0.02), p - 0.02, p + 0.13, rng, consumo=0.01, mezzo=False, cima=False)
    if testa:
        a, h = testa
        kit.prism(PS, [(-w * 0.72 + a, ZF + alto - 0.05), (w * 0.6 + a, ZF + alto - 0.05), (w * 0.72 + a, ZF + alto + h * 0.8), (w * 0.3 + a, ZF + alto + h), (-w * 0.62 + a, ZF + alto + h * 0.9)],
                  p * 0.12, p * 0.8)
    urta_box(-w, w, ZF - 0.1, ZF + alto, 0.0, p + 0.1)


def ghiera(sa, sb, r0, r1, wa, wb, imposta, freccia, spesso, rng, mat=PI, sopra=None):
    """arco di cunei fra due pilastri (s dei due assi), imposta e freccia in metri dal fondo dello scavo."""
    s = (sa + sb) / 2
    piano(s, r0)
    a, b = Q(sa, (r0 + r1) / 2), Q(sb, (r0 + r1) / 2)
    m = (math.dist(a, b) - wa / 2 - wb / 2) / 2
    p, zi = r1 - r0, ZF + imposta
    n = 9
    for i in range(n):
        gioco = 0.0 if sopra else 0.05
        t0, t1 = math.pi * (i + gioco) / n, math.pi * (i + 1 - gioco) / n
        e = spesso * rng.uniform(0.86, 1.14)
        q = rng.uniform(-0.03, 0.03)
        c = [(m * math.cos(t), zi + freccia * math.sin(t)) for t in (t0, t1)]
        k = [(math.cos(t), math.sin(t)) for t in (t0, t1)]
        kit.prism(mat, [c[0], (c[0][0] + k[0][0] * e, c[0][1] + k[0][1] * e), (c[1][0] + k[1][0] * e, c[1][1] + k[1][1] * e), c[1]], q, p + q)
    if sopra:
        o = spesso * 0.9
        g = [((m + o) * math.cos(math.pi * i / 8), zi + (freccia + o) * math.sin(math.pi * i / 8)) for i in range(9)]
        for (x0, z0), (x1, z1) in zip(g, g[1:]):
            kit.prism(mat, [(x0, z0 - 0.02), (x0, ZF + sopra), (x1, ZF + sopra), (x1, z1 - 0.02)], 0.03, p - 0.03)
        urta_box(-m, m, zi + freccia, ZF + sopra, 0, p)
    else:
        urta_box(-m, m, zi + freccia, zi + freccia + spesso, 0, p)
    return m


def muro_radiale(s, rng, alto, r1=7.6):
    """muro rustico che va dal camminamento al pilastro interno, con la cima rotta."""
    r0 = orlo(s) - 0.15
    piano(s, r0)
    n = 6
    L = r1 - r0
    w = 0.40
    cime = [ZW + rng.uniform(0.05, 0.35)] + [ZW + (ZF + alto - ZW) * i / n + rng.uniform(-0.12, 0.30) for i in range(1, n)] + [ZF + alto + rng.uniform(-0.25, 0.1)]
    v, f = [], []
    for i in range(n + 1):
        d = L * i / n
        e = [rng.uniform(-0.06, 0.06) for _ in range(5)]
        v += [kit.P(-w + e[0], ZF - 0.9, d), kit.P(-w + e[1], cime[i] - 0.25, d), kit.P(-w * 0.55 + e[2], cime[i], d), kit.P(w * 0.5 + e[3], cime[i] + e[4], d),
              kit.P(w + e[2], cime[i] - 0.3, d), kit.P(w + e[3], ZF - 0.9, d)]
    for i in range(n):
        a, b = 6 * i, 6 * (i + 1)
        f += [[a + k, a + k + 1, b + k + 1, b + k] for k in range(5)] + [[a + 5, a, b, b + 5]]
    f += [[5, 4, 3, 2, 1, 0], [6 * n + k for k in range(6)]]
    kit.add(OP, v, f)
    urta_box(-w, w, ZF - 0.9, ZF + alto * 0.94, 0, L)


def scala_radiale(sa, sb, sol, n=11):
    s = (sa + sb) / 2
    r0, r1 = orlo(s), 9.1
    piano(s, r0)
    m = math.dist(Q(sa, 6.5), Q(sb, 6.5)) / 2 - 0.34
    L = r1 - r0
    for i in range(n):
        z = ZW + (ZF - ZW) * (i + 1) / (n + 1)
        a = L * i / n
        kit.box(SC, -m, m, z - 0.36, z, a - 0.03, a + L / n)
        x = [kit.P(x, zz, d) for x, zz, d in ((-m, z, a), (m, z, a), (m, z, a + L / n), (-m, z, a + L / n), (-m, z - (ZW - ZF) / (n + 1), a + L / n), (m, z - (ZW - ZF) / (n + 1), a + L / n))]
        urta(x, [[0, 3, 2, 1], [3, 4, 5, 2]])
    urta([kit.P(-m, ZW, 0), kit.P(m, ZW, 0), kit.P(m, ZW, -0.3), kit.P(-m, ZW, -0.3)], [[0, 1, 2, 3]])
    urta([kit.P(-m, ZW, 0), kit.P(m, ZW, 0), kit.P(m, ZW - 0.19, 0), kit.P(-m, ZW - 0.19, 0)], [[0, 3, 2, 1]])


def fondo_vano(sa, sb, mat=OP, z0=None):
    """parete in fondo a una stanza, sotto il camminamento."""
    s = (sa + sb) / 2
    piano(s, orlo(s))
    m = math.dist(Q(sa, orlo(sa)), Q(sb, orlo(sb))) / 2
    kit.box(mat, -m, m, (ZF if z0 is None else z0) - 0.3, ZW - 0.06, -0.35, 0.06)
    urta_box(-m, m, (ZF if z0 is None else z0) - 0.3, ZW - 0.02, -0.35, 0.06)


BUCHI = []                                                   # vani che scendono sotto il fondo dello scavo


def passaggio(sa, sb, rng, sol, coperto=0.0):
    """passaggio radiale verso il corridoio sotto la cavea: tre gradini giù, la volta rotta e il cancello di ferro."""
    s = (sa + sb) / 2
    r0 = orlo(s)
    piano(s, r0)
    m = math.dist(Q(sa, 6), Q(sb, 6)) / 2 - 0.36
    L = 9.0 - r0
    giu = 0.75
    zf = ZF - giu
    dg = 0.55                                # il cancello sta poco dentro
    BUCHI.append([kit.P(x, 0, d)[:2] for x, d in ((-m, 0.0), (-m, L), (m, L), (m, 0.0))])
    kit.add(RC, [kit.P(x, zf, d) for x, d in ((-m, 0), (m, 0), (m, L - 1.05), (-m, L - 1.05))], [[0, 1, 2, 3]])
    urta([kit.P(x, zf, d) for x, d in ((-m, 0), (m, 0), (m, L), (-m, L))], [[0, 1, 2, 3]])
    for i in range(3):
        z = ZF - giu * (i + 1) / 4
        kit.box(SC, -m, m, zf - 0.1, z, L - 0.35 * (i + 1), L - 0.35 * i + 0.02)
        urta_box(-m, m, zf - 0.1, z, L - 0.35 * (i + 1), L - 0.35 * i + 0.02)
    urta_box(-m, m, zf - 0.1, ZF, L, L + 0.1)
    for l in (-1, 1):
        x0, x1 = sorted((l * m, l * (m + 0.2)))
        kit.box(OP, x0, x1, zf - 0.1, ZF + 0.02, 0.0, L)
    # muro del cancello, con l'arco
    zi, fr = zf + 1.75, min(1.0, m * 0.9)
    wa = m - 0.12
    g = [(wa * math.cos(math.pi * i / 10), zi + fr * math.sin(math.pi * i / 10)) for i in range(11)]
    cima = max(ZW - 0.05, zi + fr + 0.28)
    for (x0, z0), (x1, z1) in zip(g, g[1:]):
        kit.prism(OP, [(x0, z0), (x0, cima + rng.uniform(-0.05, 0.2)), (x1, cima + rng.uniform(-0.05, 0.2)), (x1, z1)], -0.3, dg + 0.35 + coperto * rng.uniform(0.85, 1.1))
    for l in (-1, 1):
        kit.box(OP, *sorted((l * wa, l * (m + 0.05))), zf - 0.1, zi, -0.3, dg + 0.3)
    kit.add(BU, [kit.P(x, z, 0.02) for x, z in [(-wa, zf), (wa, zf)] + g], [list(range(13))])
    # cancello: lamiera in basso, sbarre, raggiera
    kit.box(FE, -wa, wa, zf, zf + 0.62, dg, dg + 0.04)
    kit.box(FE, -wa, wa, zi - 0.04, zi + 0.04, dg - 0.02, dg + 0.05)
    kk = max(6, round(2 * wa / 0.16))
    for i in range(1, kk):
        x = -wa + 2 * wa * i / kk
        kit.box(FE, x - 0.012, x + 0.012, zf + 0.6, zi, dg + 0.005, dg + 0.03)
    for i in range(1, 11):
        t = math.pi * i / 11
        kit.tube(FE, (0.12 * math.cos(t), zi + 0.12 * math.sin(t), dg + 0.02), (wa * math.cos(t), zi + fr * math.sin(t), dg + 0.02), 0.014, seg=3)
    urta_box(-m, m, zf, cima, -0.3, dg + 0.05)


def anello(sol):
    rng = random.Random(1901)
    for i, s in enumerate(MURI):
        muro_radiale(s, rng, ALTE[i] - 0.1 + rng.uniform(-0.1, 0.1))
        pilastro(s, 7.6, 9.2, 1.12 if s < -18 else 1.05, ALTE[i], rng, sol, lesena=False, testa=(rng.uniform(-0.1, 0.1), rng.uniform(0.25, 0.5)) if rng.random() < 0.45 and ALTE[i] < 3.9 else None)
    for i, (a, b) in enumerate(zip(MURI, MURI[1:])):
        t = VANI[i]
        if t == "S":
            fondo_vano(a, b)
            scala_radiale(a, b, sol)
        elif t == "C":
            fondo_vano(a, b)
        else:
            passaggio(a, b, rng, sol, 1.6 if a in (-17.05, -36.3) else 0.5)
    # la prima scala, contro il muro della piazza a est
    fondo_vano(-60.4, MURI[0])
    # muro continuo con tre archi dietro i pilastri interni, da -23 a -17
    for a, b in ((-23.25, -20.0), (-20.0, -17.05)):
        ghiera(a, b, 7.75, 9.05, 1.12, 1.12, 2.55, 0.85, 0.42, rng, sopra=3.98)
    # ---- pilastri di fuori
    PORTANTI = (-23.15, -19.8, -17.15, -14.6, -12.05, -9.4)   # reggono gli archi
    fuori = {-57.0: 3.4, -52.8: 3.5, -49.5: 3.45, -46.15: 3.6, -42.85: 3.35, -39.6: 3.3, -36.25: 3.4, -32.9: 3.3, -29.6: 3.35, -26.35: 3.45, -23.15: 3.6, -19.8: 3.6, -17.15: 3.6, -14.6: 3.6, -12.05: 3.6,
             -9.4: 3.6, -6.7: 2.9, -3.4: 3.7}
    for s, h in fuori.items():
        teste = {-42.85: (0.0, 0.45), -39.6: (-0.1, 0.38), -52.8: (0.1, 0.4), -26.35: (0.0, 0.5), -33.0: (0.1, 0.35), -29.6: (0, 0.3)}
        pilastro(s, 11.2, 12.8, 1.28 if s < -18 else 1.2, h, rng, sol, testa=teste.get(s), cima=s not in PORTANTI)
    for a, b in ((-23.15, -19.8), (-17.15, -14.6), (-14.6, -12.05), (-12.05, -9.4)):
        ghiera(a, b, 11.55, 12.6, 1.25, 1.25, 3.05, 0.78, 0.50, rng)
    for s in PORTANTI:                                       # sopra i pilastri che portano gli archi
        piano(s, 11.55)
        filari(-0.55, 0.55, ZF + 3.55, ZF + 4.25 + rng.uniform(-0.1, 0.1), 0.0, 1.05, rng, alto=0.4)
    # ---- i due muri dell'ingresso
    for y, lato in ((YN + 0.42, 1), (YS - 0.42, -1)):
        kit.set_origin()
        kit.frame[:] = [-14.4 - O[0], y, 0.0, -1.0, -1.0, 0.0]                # d = ovest
        if lato < 0:                                         # a nord c'è già il muro delle scale
            filari(-0.40, 0.40, ZF - 0.1, ZF + 3.3, 0.0, 4.2, rng, alto=0.52, mat=PI)
        kit.box(PI, -0.42, 0.42, ZF - 1.9, ZF - 0.08, -0.1, 4.25)
        urta_box(-0.42, 0.42, ZF - 1.9, ZF + (3.3 if lato < 0 else 0.0), -0.1, 4.25)
    # ---- a sud-ovest: la rovina più alta
    alti = {0.35: 3.5, 2.6: 3.3, 4.9: 3.5, 7.4: 3.1, 9.6: 3.6}
    for s in MURI_S:
        if s > 1:
            muro_radiale(s, rng, 3.3)
            pilastro(s, 7.6, 9.2, 1.05, 3.45, rng, sol, lesena=False)
        pilastro(s, 11.3, 13.0, 1.25, alti[s], rng, sol, cima=s > 5)
    # in fondo a destra un altro spezzone alto, contro il muro della piazza
    kit.set_origin()
    kit.frame[:] = [-16.4 - O[0], -63.2 - O[1], 0.98, -0.2, 0.2, 0.98]
    filari(-1.0, 0.9, ZF - 0.05, ZF + 2.9, -0.8, 0.8, rng, alto=0.5, consumo=0.06)
    filari(-0.55, 0.85, ZF + 2.9, ZF + 4.5, -0.7, 0.6, rng, alto=0.42, consumo=0.09)
    filari(-0.1, 0.8, ZF + 4.45, ZF + 5.4, -0.55, 0.5, rng, alto=0.45, consumo=0.09, mezzo=False)
    urta_box(-1.0, 0.9, ZF - 0.1, ZF + 4.6, -0.8, 0.8)
    fondo_vano(0.2, 2.6)
    passaggio(2.6, 4.9, rng, sol, 1.2)
    fondo_vano(4.9, 7.4)
    scala_radiale(4.9, 7.4, sol)
    fondo_vano(7.4, 9.6)
    fondo_vano(9.6, 12.5)
    # arcata piccola rifatta a conci regolari, arcata grande col muro alto sopra
    ghiera(0.35, 2.6, 11.4, 12.7, 1.25, 1.25, 3.10, 0.95, 0.30, rng, sopra=4.62)
    ghiera(2.6, 4.9, 11.4, 12.9, 1.25, 1.25, 3.20, 1.10, 0.42, rng, sopra=4.95)
    piano(0.35, 11.4)
    filari(-0.62, 0.62, ZF + 3.45, ZF + 4.62, 0.0, 1.3, rng, alto=0.42, cima=False)
    urta_box(-0.62, 0.62, ZF + 3.4, ZF + 4.62, 0, 1.3)
    piano(-0.05, 11.4)
    filari(-0.35, 0.45, ZF + 4.6, ZF + 5.35, 0.1, 1.1, rng, alto=0.3, consumo=0.08)
    piano(2.6, 11.4)
    filari(-0.62, 0.62, ZF + 3.25, ZF + 5.55, 0.0, 1.5, rng, alto=0.46)
    piano(4.9, 11.4)
    filari(-0.62, 0.70, ZF + 3.45, ZF + 5.75, 0.0, 1.55, rng, alto=0.46)
    piano(3.75, 11.4)
    m = math.dist(Q(2.6, 12.1), Q(4.9, 12.1)) / 2
    filari(-m, m, ZF + 4.93, ZF + 5.95, 0.1, 1.45, rng, alto=0.34, consumo=0.06)
    filari(-m * 0.2, m + 0.3, ZF + 5.9, ZF + 6.3, 0.15, 1.35, rng, alto=0.4, consumo=0.09)
    filari(m - 0.75, m + 0.25, ZF + 6.25, ZF + 6.85, 0.15, 1.3, rng, alto=0.6, consumo=0.05, mezzo=False)
    urta_box(-m - 0.6, m + 0.6, ZF + 4.6, ZF + 6.2, 0, 1.5)
    # la volta che resta dietro, fra il muro alto e i pilastri interni
    piano(3.75, 9.0)
    m = math.dist(Q(2.6, 10), Q(4.9, 10)) / 2 - 0.45
    for i in range(8):
        t = [math.pi * k / 8 for k in (i, i + 1)]
        c = [(m * math.cos(a), ZF + 3.2 + 1.05 * math.sin(a)) for a in t]
        kit.prism(OP, [c[0], (c[0][0] * 1.28, ZF + 4.75 + rng.uniform(-0.12, 0.15)), (c[1][0] * 1.28, ZF + 4.75 + rng.uniform(-0.12, 0.15)), c[1]], 0.0, 2.45)
    urta_box(-m, m, ZF + 4.25, ZF + 4.7, 0, 2.45)
    for l in (-1, 1):
        x = sorted((l * m, l * (m + 0.55)))
        kit.box(OP, *x, ZF - 0.1, ZF + 3.25, 0.0, 2.45)
        urta_box(*x, ZF - 0.1, ZF + 3.25, 0.0, 2.45)
    kit.set_origin()


# ---- suoli ---------------------------------------------------------------------------------------------------------------
def suoli(sol):
    # arena: mezza ellisse, tagliata dai muri dritti
    giro = [tuple(_pt(EA, u) - np.array(O)) for u in np.radians(np.arange(0, 360, 4.0))]
    giro = [tuple(map(float, p)) for p in giro]
    a = semipiano(semipiano(giro, SE, NE), SO, SE)
    foglio(AR, a, [], ZA)
    # dal bordo dell'arena all'uscita del corridoio
    foglio(AR, [(X1, YS - 0.1), (8.5 - O[0], YS - 0.1), (8.5 - O[0], YN + 0.1), (X1, YN + 0.1)], [], ZA - 0.012)
    # camminamento
    tagli = list(np.arange(-66.0, 22.1, 1.0))
    for p, q in zip(tagli, tagli[1:]):
        f = [(*Q(p, 0.99), ZW), (*Q(q, 0.99), ZW), (*Q(q, orlo(q)), ZW), (*Q(p, orlo(p)), ZW)]
        for g in libero(f, False):
            area = sum(g[i][0] * g[(i + 1) % len(g)][1] - g[(i + 1) % len(g)][0] * g[i][1] for i in range(len(g)))
            kit.add(CM, g if area > 0 else g[::-1], [list(range(len(g)))])
    tagli = list(np.arange(-66.0, 22.1, 4.0))
    for p, q in zip(tagli, tagli[1:]):
        f = [(*Q(p, 0.99), ZW), (*Q(q, 0.99), ZW), (*Q(q, orlo(q)), ZW), (*Q(p, orlo(p)), ZW)]
        for g in libero(f, False):
            urta(g, [list(range(len(g)))])
    # paracarri tondi lungo il filo esterno
    s = -57.2
    while s < 9:
        r = orlo(s) - 0.62
        piano(s, r)
        kit.lathe(CP, 0, 0, ZW - 0.02, [(0, 0.19), (0.30, 0.19), (0.40, 0.21), (0.52, 0.18), (0.58, 0.08)], seg=8)
        urta_box(-0.15, 0.15, ZW, ZW + 0.55, -0.15, 0.15)
        s += 2.93 / passo(s, r)
    # fondo dello scavo esterno: terra, con le lastre di roccia che affiorano
    kit.set_origin()
    interno = [Q(s, orlo(s) - 0.02) for s in np.arange(-66, 18.1, 1.5)]
    # i due capi arrivano fino ai muri dritti: senza, fra il pavimento e il muro resta una fessura in cui si cade
    sul_muro = [None, None]
    for k, (p, q) in enumerate(((SE, NE), (SO, SE))):
        f = lambda c: (q[0] - p[0]) * (c[1] - p[1]) - (q[1] - p[1]) * (c[0] - p[0])
        for c, d in zip(interno, interno[1:]):
            if f(c) * f(d) < 0:
                t = f(c) / (f(c) - f(d))
                sul_muro[k] = tuple(float(c[j] + (d[j] - c[j]) * t) for j in range(2))
    interno = [p for p in interno if dentro(p, BORDO)]
    interno = [p for p in (sul_muro[0], *interno, sul_muro[1]) if p]
    # contorno: bordo dello scavo da nord-est a sud-ovest, poi indietro lungo il camminamento
    i = BORDO.index(SO)
    fuori = BORDO[i:] + BORDO[:9]
    ne = (NE[0] + (SE[0] - NE[0]) * 0.0, NE[1])
    giro = fuori + [ne] + interno
    corr = [(X0, YS), (-11.0 - O[0], YS), (-11.0 - O[0], YN), (X0, YN)]
    foglio(TE, giro, BUCHI + [corr], ZF)
    rng = random.Random(77)
    macchie = [(-24.5, -47.5, 3.0, 5.5), (-23.5, -58.5, 2.6, 4.5), (-17.8, -61.5, 1.6, 1.5), (-23.0, -40.0, 1.5, 3.2), (-19.5, -29.5, 1.6, 2.6), (-14.6, -20.6, 1.7, 1.4), (27.0, -4.8, 3.6, 1.1), (21.5, -5.2, 1.5, 0.8), (-24, -53, 2.5, 3)]
    for k, (x, y, a, b) in enumerate(macchie):
        n = 11
        p = [(x - O[0] + a * math.cos(2 * math.pi * i / n) * rng.uniform(0.7, 1.15), y - O[1] + b * math.sin(2 * math.pi * i / n) * rng.uniform(0.7, 1.15)) for i in range(n)]
        z = ZF + 0.03 + 0.004 * k
        kit.add(RC, [(x - O[0], y - O[1], z + 0.02)] + [(*q, z - 0.015) for q in p], [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)])
    # bordo sulla piazza: copre lo scalino del terreno tolto
    est = scultura.allarga(BORDO, 3.6)
    if abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(est, est[1:] + est[:1]))) < abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(BORDO, BORDO[1:] + BORDO[:1]))):
        est = scultura.allarga(BORDO, -3.6)
    foglio(PV, est, [BORDO], PAV)


def balaustra(a, b, porta=None):
    """muro della piazza lungo a -> b (lo scavo sta dalla parte di d > 0) e balaustra traforata; porta = (da, a) metri lasciati aperti."""
    m = kit.set_frame(a, b)
    L = 2 * m
    pezzi = [(-m, m)] if not porta else [(-m, -m + porta[0]), (-m + porta[1], m)]
    for x0, x1 in pezzi:
        if x1 - x0 < 0.3:
            continue
        kit.box(BA, x0, x1, 0.0, 0.20, -0.36, 0.02)
        kit.box(BA, x0, x1, 0.86, 1.02, -0.36, 0.02)
        urta_box(x0, x1, 0.0, 1.02, -0.34, 0.0) if porta else None
        n = max(1, round((x1 - x0) / 1.02))
        w = (x1 - x0) / n
        for i in range(n + 1):
            x = x0 + w * i
            kit.box(BA, x - 0.09, x + 0.09, 0.19, 0.87, -0.30, -0.04)
        for i in range(n):
            c = x0 + w * (i + 0.5)
            h, z = w / 2 - 0.085, 0.53
            for l in (-1, 1):
                kit.prism(BA, [(c - h, z - l * 0.335 - 0.05), (c - h, z - l * 0.335 + 0.05), (c + h, z + l * 0.335 + 0.05), (c + h, z + l * 0.335 - 0.05)][::1], -0.21 + 0.004 * l, -0.13 + 0.004 * l)
            kit.disc(BA, c, z, 0.115, -0.22, -0.12, 8)
        scultura.lontano(BA, [kit.P(x, z, d) for z in (0.0, 1.0) for x, d in ((x0, 0.0), (x1, 0.0), (x1, -0.3), (x0, -0.3))], [[4, 5, 1, 0], [6, 7, 3, 2], [7, 6, 5, 4]], 1)


def arco_murato(m):
    """la porta chiusa nel muro a sud: cornice appena incavata e tamponatura."""
    x = m - math.dist(SO, (7.4 - O[0], -60.9 - O[1]))
    g = [(x + 0.66 * math.cos(math.pi * i / 8), -1.05 + 0.60 * math.sin(math.pi * i / 8)) for i in range(9)]
    kit.add(BU, [kit.P(a, z, 0.012) for a, z in [(x - 0.70, -3.6), (x + 0.70, -3.6)] + [(x + (a - x) * 1.06, z + 0.03) for a, z in g]], [list(range(11))])
    kit.prism(PS, [(x - 0.60, -3.6), (x + 0.60, -3.6)] + [(x + (a - x) * 0.91, z - 0.05) for a, z in g], 0.0, 0.03)


def recinto(sol):
    n = len(BORDO)
    iN = 9
    for i in range(n):
        a, b = BORDO[i], BORDO[(i + 1) % n]
        dritto = i in (iN, iN + 1)
        # BORDO gira in senso orario visto da sopra: lo scavo resta a destra andando da a verso b
        m = kit.set_frame(a, b)
        giu = ZA - 0.3 if dritto else ZF - 0.3
        mat = MS if i == iN else MU
        kit.box(mat, -m - 0.05, m + 0.05, giu, -0.16, -0.55, 0.0)
        kit.box(CP, -m - 0.05, m + 0.05, -0.17, 0.03, -0.55, 0.07)
        urta_box(-m, m, giu, 0.03 if dritto or i == n - 1 else 1.02, -0.36, 0.0)
        kit.box(CP, -m - 0.05, m + 0.05, -0.62, -0.50, -0.1, 0.06)
        if i in (n - 1,):                                    # qui comincia lo zoccolo del Sedile
            continue
        if i == n - 2 or i == n - 3:
            kit.box(MU, -m, m, 0.0, 0.92, -0.36, 0.0)
            kit.box(CP, -m - 0.03, m + 0.03, 0.90, 1.02, -0.40, 0.05)
            continue
        porta = None
        if i == iN:
            porta = PORTA_E
        if i == iN + 1:
            porta = PORTA_S
            arco_murato(m)
        balaustra(a, b, porta)
    for a, b, c in zip(BORDO, BORDO[1:] + BORDO[:1], BORDO[2:] + BORDO[:2]):
        an = abs(math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])))
        if an > 0.5 and b not in (BORDO[0], BORDO[-1]):
            kit.set_origin()
            kit.box(BA, b[0] - 0.24, b[0] + 0.24, 0.0, 1.08, -b[1] - 0.24, -b[1] + 0.24)


def _dove(s, r, a, b):
    """metri da a, lungo a -> b, del punto (s, r)."""
    p, L = Q(s, r), math.dist(a, b)
    return ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L


def _incontro(r, a, b, s0, s1):
    """dove l'anello r incontra la retta a -> b (s fra s0 e s1)."""
    f = lambda s: (b[0] - a[0]) * (Q(s, r)[1] - a[1]) - (b[1] - a[1]) * (Q(s, r)[0] - a[0])
    for _ in range(40):
        m = (s0 + s1) / 2
        if (f(m) > 0) == (f(s0) > 0):
            s0 = m
        else:
            s1 = m
    return s0


SM_E = _incontro(2.4, NE, SE, -50.0, -65.9)
SM_S = _incontro(3.0, SE, SO, 3.0, 25.0)
_e = _dove(SM_E, 2.4, NE, SE)
_f = _dove(SM_S, 3.0, SE, SO)
PORTA_E = (_e - 0.75, _e + 0.75)
PORTA_S = (_f - 0.75, _f + 0.75)


def scale_piazza(sol):
    """le due scale dalla piazza al camminamento, coi corrimano."""
    for (a, b), q in (((NE, SE), PORTA_E), ((SE, SO), PORTA_S)):
        m = kit.set_frame(a, b)
        c = -m + (q[0] + q[1]) / 2
        n = 7
        t = 0.30
        for i in range(n):
            z = 0.03 - (0.03 - ZW) * (i + 1) / (n + 1)
            sol(True)
            kit.box(SC, c - 0.75, c + 0.75, ZW - 0.1, z, t * i - 0.01, t * (i + 1))
            sol(False)
        for l in (-1, 1):
            x = c + l * 0.72
            for d, z in ((0.05, -0.1), (t * n - 0.1, ZW + 0.1), (t * n / 2, (ZW - 0.1) / 2)):
                kit.box(FE, x - 0.02, x + 0.02, z - 0.1, z + 1.0, d - 0.02, d + 0.02)
            for h in (0.5, 1.0):
                kit.tube(FE, (x, -0.1 + h, 0.05), (x, ZW + 0.1 + h, t * n - 0.1), 0.022, seg=5)


def macerie():
    """i blocchi crollati, messi in fila contro il muro della piazza."""
    rng = random.Random(1938)
    zone = [(-57.0, -53.2, 14.6, 15.8, 2), (-53.0, -48.6, 14.8, 18.0, 3), (-46.4, -41.6, 15.6, 17.8, 2), (-40.2, -29.6, 14.6, 16.0, 3), (-28.6, -25.2, 15.0, 17.0, 2), (-23.4, -12.2, 16.0, 19.2, 3), (-8.8, -6.6, 16.0, 18.0, 2)]
    for s0, s1, r0, r1, strati in zone:
        for k in range(strati):
            r = r0 + 0.12 * k
            while r < r1 - 0.2:
                s = s0 + rng.uniform(0, 0.3)
                alto = rng.uniform(0.30, 0.40)
                while s < s1:
                    w = rng.uniform(0.32, 0.62)
                    ds = w / passo(s, r)
                    p = Q(s + ds / 2, r)
                    ok = all(dentro((p[0] + a, p[1] + b), BORDO) for a, b in ((0.55, 0), (-0.55, 0), (0, 0.55), (0, -0.55)))
                    if ok and rng.random() < 0.93 - 0.22 * k:
                        piano(s + ds / 2, r)
                        prima = scultura.volto(0, 0, rng.uniform(-0.18, 0.18))
                        h = alto * rng.uniform(0.8, 1.1)
                        d = rng.uniform(0.22, 0.34)
                        e = [rng.uniform(-0.05, 0.05) for _ in range(8)]
                        z = ZF - 0.05 + 0.34 * k
                        v = [kit.P(sx * w / 2 * 0.95 + e[i], zz + e[(i + 3) % 8] * (1 if zz > z else 0), sd * d + e[7 - i])
                             for i, (sx, sd, zz) in enumerate([(a, b, c) for c in (z, z + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])]
                        kit.add(MA, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]])
                    s += ds * 1.04
                r += rng.uniform(0.62, 0.78)
        if s1 - s0 < 8:
            c = [Q(s, r) for s, r in ((s0, r0), (s1, r0), (s1, r1), (s0, r1))]
            pezzi = [(s0, s1)]
        else:
            n = math.ceil((s1 - s0) / 5)
            pezzi = [(s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n) for i in range(n)]
        for a, b in pezzi:
            c = [Q(a, r0 - 0.2), Q(b, r0 - 0.2), Q(b, r1), Q(a, r1)]
            h = ZF + 0.34 * strati - 0.12
            urta([(*p, z) for z in (ZF - 0.1, h) for p in c], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


OCCHI = []


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    conta = lambda n: print('   urti %-14s %d' % (n, sum(len(f) - 2 for f in scultura._COLL['f']))) if bozza else None
    cavea()
    cavea_urti()
    conta('cavea')
    podio(sol)
    conta('podio')
    boccaporti(sol)
    conta('boccaporti')
    corridoio(sol)
    conta('corridoio')
    anello(sol)
    conta('anello')
    suoli(sol)
    conta('suoli')
    recinto(sol)
    conta('recinto')
    scale_piazza(sol)
    macerie()
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        for s in np.arange(-58, 13, 3.0):
            OCCHI.extend((*Q(s, r), z + 1.6) for r, z in ((2.2, ZW), (6.5, ZF), (10.2, ZF), (14.2, ZF), (0.35, -3.87)))
        OCCHI.extend((x - O[0], AX - O[1], rampa(x - O[0]) + 1.6) for x in range(-18, 30, 4))
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.25, tieni=lambda c: False, occhi=OCCHI, suolo=-9.0))
    ob["lod1_min"], ob["lod1_fermi"] = 0.45, ",".join((TE, AR, PV, MU, MS, CM))
    ob["lod1_via"] = BA
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_da_lontano")
    rumore = lambda v, r=0.004, l=128: ("rumore", l, v, r)
    conci = lambda n, k, v, f, m, l=256: ("conci", l, n, k, v, f, m)
    img = scultura.pietre_texture("lecce_anf_", 1901, {
        GR: conci(6, 4, 0.09, 0.80, 0.16), CO: conci(7, 4, 0.09, 0.80, 0.13), RO: conci(14, 1, 0.10, 0.80, 0.14), AR: rumore(0.10, 0.01, 256), CM: conci(8, 5, 0.06, 0.88, 0.10), PI: conci(6, 4, 0.05, 0.90, 0.12),
        OP: conci(12, 11, 0.13, 0.78, 0.12), TE: rumore(0.22, 0.03, 256), RC: rumore(0.16, 0.02), MU: conci(16, 8, 0.06, 0.88, 0.08), MS: conci(16, 8, 0.09, 0.85, 0.14), BA: rumore(0.07, 0.003), CP: rumore(0.11, 0.005),
        PO: rumore(0.12, 0.004), PV: conci(8, 5, 0.09, 0.84, 0.08), MA: rumore(0.18, 0.03), SC: conci(6, 3, 0.07, 0.88, 0.12), PS: rumore(0.12, 0.010)})
    img[CF], img[CG] = img[CO], img[CP]
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
