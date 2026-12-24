"""
Teatro romano di Lecce (lecce_teatro): orchestra, gradinate, palco di roccia, muri attorno e le facciate del convento di Santa Chiara e della casa
del museo che fanno da fondale.

    blender -b Modelli/lecce_teatro.blend --python Modelli/lecce_teatro.py [-- bozza]
    blender -b Modelli/lecce_teatro.blend --python Tools/blender_landmark.py -- esporta

Piano di lavoro: origine nel centro dell'orchestra, x lungo il palco (verso levante), y verso il palco, z = 0 alla quota della strada: l'orchestra sta
4,95 m più in basso. Fonti e misure: Tools/sorgenti/lecce_teatro/.

Si entra dal cancello nell'angolo a sud-est (dalla strada, allo stesso livello) e si scende dalle scalette fra i gradoni.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import P, box  # noqa: E402
from scultura import solido, taglia  # noqa: E402

ID = "lecce_teatro"
GR, GM, SC, PR, BL, PL, RC, SO, GH, TE, BK, MU, MG, OP, CV, CS, SP, GE, VE, BU, FE, LE, PV, ED, FU = ("tea_" + n for n in (
    "gradoni", "muschio", "scale", "proedria", "balteo", "lastre", "roccia", "solchi", "ghiaia", "terra", "blocchi", "muro", "murogrigio", "opera", "convento",
    "casa", "spigoli", "cemento", "vetri", "buio", "ferro", "legno", "chianche", "edera", "fughe"))
kit.COLORS.update({
    GR: (0.72, 0.645, 0.52), GM: (0.47, 0.485, 0.29), SC: (0.74, 0.675, 0.56), PR: (0.79, 0.745, 0.65), BL: (0.86, 0.80, 0.70), PL: (0.735, 0.69, 0.605), RC: (0.79, 0.74, 0.64),
    SO: (0.47, 0.43, 0.34), GH: (0.67, 0.63, 0.545), TE: (0.46, 0.42, 0.29), BK: (0.78, 0.71, 0.575), MU: (0.86, 0.745, 0.555), MG: (0.80, 0.70, 0.53), OP: (0.83, 0.725, 0.55),
    CV: (0.90, 0.80, 0.63), CS: (0.88, 0.77, 0.585), SP: (0.86, 0.765, 0.595), GE: (0.70, 0.66, 0.58), VE: (0.52, 0.62, 0.61), BU: (0.09, 0.08, 0.07), FE: (0.20, 0.18, 0.17),
    LE: (0.36, 0.25, 0.17), PV: (0.76, 0.70, 0.59), ED: (0.23, 0.33, 0.14), FU: (0.16, 0.14, 0.11)})
kit.TILE.update({GR: 3.6, GM: 3.0, SC: 3.0, PR: 4.0, BL: 2.4, PL: 6.4, RC: 5.0, SO: 2.0, GH: 3.0, TE: 5.0, BK: 2.6, MU: 5.0, MG: 5.0, OP: 3.4, CV: 6.0, CS: 5.0, SP: 3.0,
                 GE: 3.0, VE: 1.6, BU: 1.0, FE: 1.0, LE: 1.2, PV: 4.0, ED: 1.4, FU: 1.0})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (GR, GM, PL, GH, TE, PV, BU, FU)          # fogli: il verso lo decide la ricetta

ZO = -4.95                                                                     # orchestra
Y0 = -1.77                                                                     # filo dei fianchi della cavea
# gradoni: raggio del filo davanti e quota della seduta
R0, RP, ZR, HR = 11.23, 0.743, ZO + 1.155, 0.345
GRADI = [(R0 + RP * i, ZR + HR * i) for i in range(12)]
SCALE = (-45.6, -86.5, -129.2)                                                 # assi delle scalette (gradi)
# muri attorno, in senso orario visti da sopra: l'interno resta a destra di chi cammina
EST = [(15.90, 0.20), (15.30, -1.75), (14.90, -2.80), (14.50, -6.0), (14.30, -12.0), (14.0, -17.5)]
SUD = [(10.40, -18.50), (-4.40, -19.50)]
SO_ = [(-4.40, -19.50), (-5.40, -19.55), (-7.20, -19.10), (-9.40, -17.60), (-13.20, -15.50), (-12.80, -13.0)]
OV = [(-12.80, -13.0), (-15.10, -2.10)]                                        # muro alto a ponente
PO = [(-16.95, -2.10), (-17.50, 9.60)]                                         # muro della terrazza
TERR = -20.55                                                                  # muro in fondo alla terrazza
CONV = [(-1.60, 9.38), (17.50, 10.58)]                                         # filo del convento
CASA = [(-20.55, 9.58), (-10.35, 9.88)]                                        # filo della casa del museo
HOLE = [(14.3, -17.9), (14.65, -12), (14.85, -6), (15.25, -2.8), (16.2, 0.2), (16.25, 10.75), (-1.65, 9.65), (-2.35, 15.95), (-10.95, 15.95), (-10.55, 10.1),
        (-14.7, 9.95), (-14.7, 11.1), (-17.9, 11.1), (-17.9, 9.85), (-17.75, 9.7), (-17.35, -2.4), (-15.5, -2.4), (-13.15, -13), (-13.55, -15.65), (-9.6, -17.95),
        (-7.35, -19.45), (-5.4, -19.9), (-4.3, -19.85), (10.4, -18.85)]       # lo stesso "scavo" di world.json
ZT = 0.55                                                                      # terrazza a ponente


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def pol(r, g):
    g = math.radians(g)
    return r * math.cos(g), r * math.sin(g)


def dentro(p, poli):
    c = False
    for (x0, y0), (x1, y1) in zip(poli, poli[1:] + poli[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def parete(a, b):
    """piano di lavoro lungo a -> b: x da a, d verso chi sta a destra di chi cammina."""
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    kit.frame[:] = [a[0], a[1], ux, uy, uy, -ux]
    return n


def urta(v, f):
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def urta_box(x0, x1, z0, z1, d0, d1):
    urta([P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def urta_faccia(a, b, z0, z1):
    """muro sottile da a a b."""
    urta([(*p, z) for z in (z0, z1) for p in (a, b)], [[0, 1, 3, 2]])


def foglio(mat, bordo, buchi, z, vista=True, urto=True):
    v, f = taglia(bordo, buchi)
    v = [(x, y, z) for x, y in v]
    f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) - (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) > 0 else t[::-1] for t in map(list, f)]
    if vista:
        kit.add(mat, v, f)
    if urto:
        urta(v, f)


def masso(mat, x0, x1, z0, z1, d0, d1, rng, j=0.03, tondo=0.06):
    """blocco consumato: spigoli fuori squadra, bordo di sopra smussato."""
    q = [(rng.uniform(-j, j * 0.4), rng.uniform(-j, j * 0.4)) for _ in range(4)]
    zz = [z1 + rng.uniform(-j, j * 0.5) for _ in range(4)]
    v = []
    for h in range(3):
        t = 0 if h < 2 else tondo
        for k, (sx, sd) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            z = z0 if h == 0 else zz[k] - tondo * 0.8 if h == 1 else zz[k]
            v.append(P((x0 if sx < 0 else x1) + sx * (q[k][0] - t), z, (d0 if sd < 0 else d1) + sd * (q[k][1] - t)))
    f = [[4 * h + k, 4 * h + (k + 1) % 4, 4 * h + 4 + (k + 1) % 4, 4 * h + 4 + k] for h in range(2) for k in range(4)]
    kit.add(mat, v, f + [[8, 9, 10, 11]])


def pietra(mat, x, y, z, a, b, h, rng):
    """pietra sparsa."""
    prima = kit.frame[:]
    g = rng.uniform(0, math.pi)
    kit.frame[:] = [x, y, math.cos(g), math.sin(g), math.sin(g), -math.cos(g)]
    masso(mat, -a / 2, a / 2, z - 0.05, z + h, -b / 2, b / 2, rng, 0.05, 0.05)
    kit.frame[:] = prima


def asta(mat, a, b, r):
    """tondino di ferro a tre facce, senza tappi."""
    import mathutils
    a, b = mathutils.Vector(a), mathutils.Vector(b)
    n = (b - a).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    v = [tuple(p + (u * math.cos(t) + w * math.sin(t)) * r) for p in (a, b) for t in (0, 2.0944, 4.1888)]
    kit.add(mat, v, [[k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k] for k in range(3)])


def ringhiera(a, b, z, h=1.02, passo=0.13, croci=False, urto=True):
    """a e b punti (x, y); croci = campate a sant'Andrea, altrimenti bastoncini."""
    L = math.dist(a, b)
    q = lambda t, zz: (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L, z + zz)
    for zz in (0.10, h):
        asta(FE, q(0, zz), q(L, zz), 0.024)
    n = max(1, round(L / 1.35))
    for i in range(n + 1):
        asta(FE, q(L * i / n, -0.05), q(L * i / n, h), 0.026)
    if croci:
        for i in range(n):
            t0, t1 = L * i / n, L * (i + 1) / n
            asta(FE, q(t0, 0.12), q(t1, h - 0.03), 0.014)
            asta(FE, q(t0, h - 0.03), q(t1, 0.12), 0.014)
    else:
        k = round(L / passo)
        for i in range(1, k):
            asta(FE, q(L * i / k, 0.10), q(L * i / k, h), 0.010)
    if urto:
        urta_faccia(a, b, z - 0.05, z + h)


def muro(mat, pl, z0, z1, spesso=0.45, cima=None, sporge=0.05):
    """muro lungo la spezzata pl (l'interno a destra), con copertina facoltativa; z1 un numero o uno per vertice."""
    za = z1 if isinstance(z1, (list, tuple)) else [z1] * len(pl)
    fuori = []
    for i, p in enumerate(pl):
        n = []
        for a, b in ([(pl[i - 1], p)] if i else []) + ([(p, pl[i + 1])] if i + 1 < len(pl) else []):
            l = math.dist(a, b)
            n.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
        n = [n[0], n[-1]]
        k = 1 + n[0][0] * n[1][0] + n[0][1] * n[1][1]
        fuori.append((p[0] + spesso * (n[0][0] + n[1][0]) / k, p[1] + spesso * (n[0][1] + n[1][1]) / k))
    for i in range(len(pl) - 1):
        a, b, c, e = pl[i], pl[i + 1], fuori[i + 1], fuori[i]
        v = [(*a, z0), (*b, z0), (*c, z0), (*e, z0), (*a, za[i]), (*b, za[i + 1]), (*c, za[i + 1]), (*e, za[i])]
        kit.add(mat, v, [[0, 4, 5, 1], [2, 6, 7, 3], [4, 7, 6, 5], [1, 5, 6, 2], [3, 7, 4, 0]])
        urta(v, [[0, 4, 5, 1], [2, 6, 7, 3], [4, 7, 6, 5]])
        if cima:
            n = parete(a, b)
            t = (za[i + 1] - za[i]) / n
            for d0, d1 in ((-spesso - sporge, sporge),):
                w = [P(x, za[i] + t * x + h, d) for h in (-0.02, 0.09) for x in (-0.03, n + 0.03) for d in (d0, d1)]
                kit.add(cima, w, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    kit.set_origin()


# ---- cavea ---------------------------------------------------------------------------------------------------------------
# dove i gradoni si fermano: a levante contro il muro della strada, a ponente contro il muro alto; davanti a sinistra sono crollati
CAVEA = [(15.30, Y0), (14.90, -2.80), (14.50, -6.0), (14.30, -12.0), (14.0, -17.5), (10.40, -18.50), (-4.40, -19.50), (-5.40, -19.55), (-7.20, -19.10), (-9.40, -17.60),
         (-13.20, -15.50), (-12.80, -13.0), (-13.55, -9.0), (-14.45, -5.4), (-10.75, -3.3), (-11.35, Y0)]


def arco_gradone(r0, r1):
    """tratti di angolo (gradi, da ponente a levante) in cui il gradone c'è."""
    m = (r0 + r1) / 2
    si = [g for g in (x * 0.25 for x in range(-720, 1)) if dentro(pol(m, g), CAVEA)]
    out = []
    for g in si:
        if out and g - out[-1][1] < 0.3:
            out[-1][1] = g
        else:
            out.append([g, g])
    return [t for t in out if t[1] - t[0] > 2]


def blocco(mat, r0, r1, z, sotto, g0, g1, rng, j=1.0):
    """un blocco del gradone: alzata, spigolo consumato, seduta, fianchi."""
    a = rng.uniform(-0.03, 0.025) * j
    fuga = math.degrees(0.011 / r0)
    g0, g1 = g0 + fuga, g1 - fuga
    e = [rng.uniform(-0.012, 0.012) * j for _ in range(2)]
    h = [rng.uniform(-0.022, 0.012) * j for _ in range(4)]
    c = rng.uniform(0.02, 0.07) * j
    p = lambda r, g: pol(r, g)
    f0, f1 = r0 + a + e[0], r0 + a + e[1]
    v = [(*p(f0, g0), sotto), (*p(f1, g1), sotto), (*p(f1, g1), z + h[1] - c), (*p(f0, g0), z + h[0] - c), (*p(f1 + c, g1), z + h[1]), (*p(f0 + c, g0), z + h[0]),
         (*p(r1 + 0.06, g1), z + h[2]), (*p(r1 + 0.06, g0), z + h[3]), (*p(r1 + 0.06, g0), sotto), (*p(r1 + 0.06, g1), sotto)]
    kit.add(mat, v, [[1, 0, 3, 2], [2, 3, 5, 4], [0, 8, 7, 5, 3], [9, 1, 2, 4, 6]])
    kit.add(mat, [v[i] for i in (4, 5, 7, 6)], [[0, 1, 2, 3]])


def anello_scuro(r0, r1, z, g0, g1):
    """quello che si vede in fondo alle fughe."""
    n = max(1, round((g1 - g0) / 7))
    v = [(*pol(r, g0 + (g1 - g0) * i / n), z) for i in range(n + 1) for r in (r0, r1)]
    kit.add(FU, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)])


def da_lontano(mat, r0, r1, z, sotto, g0, g1):
    """gradone liscio per la versione da lontano: alzata e seduta."""
    n = max(1, round((g1 - g0) / 9))
    for q in range(n):
        a, b = (g0 + (g1 - g0) * t / n for t in (q, q + 1))
        x, y = pol(1.0, (a + b) / 2)
        kit.frame[:] = [0, 0, y, -x, -x, -y]
        scultura.lontano(mat, [(*pol(r0, a), sotto), (*pol(r0, b), sotto), (*pol(r0, b), z), (*pol(r0, a), z), (*pol(r1 + 0.06, b), z), (*pol(r1 + 0.06, a), z)],
                         [[0, 1, 2, 3], [3, 2, 4, 5]], 1)
    kit.set_origin()


def muschio(rng):
    """chiazze di muschio sulle sedute in ombra, dalla parte dell'alzata; dove il blocco è più alto spariscono da sole."""
    for i in range(1, 11):
        r, z = GRADI[i]
        g = -127.0 + rng.uniform(0, 4)
        while g < -58:
            l = rng.uniform(4, 15)
            if rng.random() < (0.45 if i < 4 else 0.72) and not any(abs(g + l / 2 - k) < l / 2 + 2 for k in SCALE):
                n = max(5, round(l / 1.25))
                v, fa = [], rng.uniform(0, 6)
                for q in range(n + 1):
                    a = g + l * q / n
                    w = 0.55 if q in (0, n) else 0.80 + 0.14 * math.sin(fa + q * 0.9) + rng.uniform(-0.16, 0.12)
                    v += [(*pol(r + RP + 0.02, a), z + 0.013), (*pol(r + RP - 0.60 * w - 0.03, a), z + 0.010)]
                kit.add(GM, v, [[2 * q + 1, 2 * q, 2 * q + 2, 2 * q + 3][::-1] for q in range(n)])
            g += l + rng.uniform(0.5, 6)


def cavea():
    rng = random.Random(1929)
    righe = [(10.34, 10.76, ZO + 0.50, ZO + 0.3), (10.76, R0, ZO + 0.82, ZO + 0.4)]
    righe += [(r, r + RP, z, z - HR - 0.12) for r, z in GRADI]
    for k, (r0, r1, z, sotto) in enumerate(righe):
        i = k - 2
        for g0, g1 in arco_gradone(r0, r1):
            if i == 11 and g0 > -110:                                          # l'ultima fila resta solo a ponente
                continue
            if i == 11:
                g1 = min(g1, -96.0)
            grado = math.degrees(1 / r0)
            da_lontano(GR, r0, r1, z, sotto, g0, g1)
            g = g0
            anello_scuro(r0 + 0.05, r1 + 0.03, z - 0.09, g0 + 0.3 * grado, g1 - 0.3 * grado)
            while g < g1 - 0.1:
                w = rng.uniform(0.75, 1.25) * grado * (1.2 if g > -40 else 1.0)
                w = w if g + w < g1 - 0.45 * grado else g1 - g
                m = g + w / 2
                rotto = i > 4 and m > -52 and rng.random() < 0.28
                zz = z - (rng.uniform(0.02, 0.045) if rotto else 0)
                blocco(GR, r0, r1, zz, sotto, g, g + w, rng, 1.7 if m > -48 or rotto else 0.7 if k < 2 else 1.0)
                g += w
            # collisioni: seduta, alzata e mezzo gradino davanti (34 cm d'un colpo il giocatore non li sale)
            n = max(1, round((g1 - g0) * math.radians(r0) / 3.4))
            t = [g0 + (g1 - g0) * q / n for q in range(n + 1)]
            for a, b in zip(t, t[1:]):
                urta([(*pol(r, g), h) for r, h in ((r0, z), (r1 + 0.05, z)) for g in (a, b)], [[1, 0, 2, 3]])
                prima = z - HR if i >= 0 else z - 0.32
                if k:
                    m = r0 - 0.27
                    urta([(*pol(r, g), h) for r, h in ((m, prima - 0.02), (m, (z + prima) / 2), (r0, (z + prima) / 2), (r0, z)) for g in (a, b)],
                         [[1, 0, 2, 3], [3, 2, 4, 5], [5, 4, 6, 7]])
    muschio(rng)
    # scalette: due gradini per ogni seduta
    for g in SCALE:
        x, y = pol(1.0, g)
        for i in range(12):
            r, z = GRADI[i]
            if not dentro(pol(r + 0.3, g), CAVEA) or i == 11:
                continue
            for dg, h, d0, d1 in ((0, HR / 2, -0.30, 0.04), (0, -0.01, -0.02, 0.10)):
                kit.frame[:] = [x * r, y * r, -y, x, x, y]
                masso(SC, -0.46, 0.46, z - HR - 0.05, z - h + (0.012 if h < 0 else 0), d0, d1 + (0.18 if h < 0 else 0), rng, 0.02, 0.03)
    # tre gradoni larghi per i seggi e transenna di marmo
    for (r0, z), r1 in zip(((6.69, ZO + 0.17), (7.76, ZO + 0.36), (8.87, ZO + 0.59)), (7.76, 8.87, 10.32)):
        g1 = -math.degrees(math.asin(-Y0 / (r0 + 0.5)))
        g0 = -180 - g1
        da_lontano(PR, r0, r1, z, z - 0.3, g0, g1)
        g = g0
        while g < g1 - 0.1:
            w = rng.uniform(0.6, 1.0) * math.degrees(1 / r0)
            w = w if g + w < g1 - 2.5 else g1 - g
            blocco(PR, r0, r1, z, z - 0.35, g, g + w, rng, 0.35)
            g += w
        n = 10
        for q in range(n):
            a, b = (g0 + (g1 - g0) * t / n for t in (q, q + 1))
            urta([(*pol(r, gg), h) for r, h in ((r0, z - 0.22), (r0, z), (r1 + 0.05, z)) for gg in (a, b)], [[1, 0, 2, 3], [3, 2, 4, 5]])
    for g0, g1 in ((-169.6, -131.0), (-127.4, -88.7), (-84.2, -47.4), (-43.8, -9.9)):
        n = max(3, round((g1 - g0) / 3.2))
        da_lontano(BL, 10.04, 10.28, ZO + 0.92, ZO + 0.35, g0, g1)
        for q in range(n):
            a, b = (g0 + (g1 - g0) * t / n for t in (q, q + 1))
            v = [(*pol(r, g), z) for z in (ZO + 0.35, ZO + 0.92) for r, g in ((10.04, a), (10.04, b), (10.34, b), (10.34, a))]
            f = [[1, 0, 4, 5], [3, 2, 6, 7], [4, 7, 6, 5]] + ([[0, 3, 7, 4]] if q == 0 else []) + ([[2, 1, 5, 6]] if q == n - 1 else [])
            kit.add(BL, v, f)
            if q % 2 == 0:
                b = g0 + (g1 - g0) * min(n, q + 2) / n
                v = [(*pol(r, g), z) for z in (ZO + 0.35, ZO + 0.92) for r, g in ((10.04, a), (10.04, b), (10.34, b), (10.34, a))]
                urta(v, [[1, 0, 4, 5], [3, 2, 6, 7], [4, 7, 6, 5]])
    kit.set_origin()
    # a levante, in cima, lo spiazzo di ghiaia alla quota della strada: di qui si entra
    fila = [pol(GRADI[11][0], g) for g in range(-75, -44, 3)]
    foglio(GH, [p for p in fila if p[0] < 13.9] + [(14.05, -13.5), (14.2, -14.0), (14.2, -17.7), (10.4, -18.7), (5.6, -18.95)], [], 0.10)
    foglio(GH, [pol(GRADI[11][0] - 0.02, g) for g in (-125, -118, -110, -102, -96, -90, -84, -78, -72)] + [(5.6, -19.0), (-4.4, -19.7), (-7.3, -19.3), (-9.5, -17.8)], [], -0.03)
    for x, y, a, b, h in ((5.6, -18.45, 1.6, 0.5, 0.35), (13.6, -16.4, 0.8, 0.6, 0.25), (13.3, -15.7, 0.6, 0.5, 0.2), (13.7, -15.0, 0.7, 0.5, 0.22), (11.2, -17.9, 0.45, 0.3, 0.2),
                          (10.5, -18.0, 0.4, 0.3, 0.18), (11.8, -17.7, 0.35, 0.3, 0.15)):
        pietra(BK, x, y, 0.10, a, b, h, rng)
    for z, gg in ((0.10, range(-75, -41, 3)), (-0.03, range(-126, -71, 6))):   # il fianco dello spiazzo, un filare di pietre
        v = [(*pol(GRADI[11][0] - 0.03, g), h) for g in gg for h in (GRADI[10][1] - 0.15, z + 0.01)]
        kit.add(SC, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(gg) - 1)])
        kit.frame[:] = [0, 0, -1, 0, 0, 1]
        scultura.lontano(SC, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(gg) - 1)])
        kit.set_origin()
    for z, tratti in ((-0.13, range(-72, -42, 6)), (-0.19, range(-126, -72, 6))):
        for g in tratti:
            r = GRADI[11][0] - 0.28
            urta([(*pol(q, a), h) for q, h in ((r, z - 0.3), (r, z), (r + 0.5, z)) for a in (g, g + 6)], [[1, 0, 2, 3], [3, 2, 4, 5]])
    # crollo davanti a ponente: blocchi sparsi sulla terra
    foglio(TE, [(-10.5, Y0), (-10.5, -3.5), (-14.6, -5.6), (-15.3, Y0)], [], ZO + 0.55)
    for x, y, a, b, h in ((-12.0, -2.5, 1.3, 0.9, 0.5), (-13.4, -3.0, 1.1, 0.8, 0.7), (-12.8, -3.9, 0.8, 0.7, 0.55), (-14.2, -3.9, 0.9, 0.7, 0.9), (-11.4, -3.2, 0.7, 0.5, 0.45),
                          (-14.4, -2.6, 0.9, 0.8, 0.6)):
        pietra(BK, x, y, ZO + 0.5, a, b, h, rng)
        kit.set_origin()
        urta_box(x - a * 0.4, x + a * 0.4, ZO + 0.4, ZO + 0.5 + h, -y - b * 0.4, -y + b * 0.4)
    for x in (-15.2, -13.9, -12.6, -11.3):
        kit.frame[:] = [x, Y0 + 0.05, 1, 0, 0, 1]
        masso(BK, -0.64, 0.64, ZO - 0.1, ZO + 0.72, -0.62, 0.0, rng)
    parete((-15.9, Y0 + 0.05), (-10.6, Y0 + 0.05))
    urta_box(0, 5.3, ZO - 0.1, ZO + 0.72, 0.0, -0.6)


# ---- orchestra e palco ---------------------------------------------------------------------------------------------------
PALCO = [(-9.7, 3.12), (14.55, 3.12), (14.55, 7.95), (-12.7, 7.95), (-12.75, 6.85), (-10.2, 6.2), (-8.6, 5.75), (-7.7, 5.15), (-7.85, 4.05)]
SOLCHI = [(10.32, 10.31, 5.8, 0.20), (9.48, 9.50, 6.7, 0.18), (6.53, 6.54, 7.8, 0.22), (5.12, 5.08, 7.8, 0.18), (2.74, 2.72, 7.3, 0.16), (1.12, 0.96, 4.6, 0.15), (-1.55, -1.25, 7.7, 0.20),
          (-2.26, -2.28, 7.7, 0.16), (-3.84, -3.80, 7.8, 0.22), (-5.39, -5.37, 7.6, 0.22), (8.35, 8.32, 6.9, 0.10), (3.55, 3.60, 7.6, 0.10), (-4.62, -4.55, 7.2, 0.08)]


def incavo(mat, giro, z, fondo, mat2):
    """fossa: fianchi e fondo (il foglio sopra ha già il buco)."""
    n = len(giro)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(giro, giro[1:] + giro[:1]))
    g = giro if area > 0 else giro[::-1]
    v = [(*p, h) for h in (z, fondo) for p in g]
    kit.add(mat, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    kit.add(mat2, [(*p, fondo) for p in g], [list(range(n))])


def erba(x, y, z, r, rng):
    """ciuffo basso: una chiazza e qualche filo."""
    n = 5
    q = [(x + r * rng.uniform(0.6, 1.2) * math.cos(2 * math.pi * i / n), y + r * rng.uniform(0.5, 1.0) * math.sin(2 * math.pi * i / n), z + 0.008) for i in range(n)]
    kit.add(GM, q, [list(range(n))])
    for _ in range(3):
        t, h = rng.uniform(0, 6.3), rng.uniform(0.8, 1.5) * r
        a, b = (x + 0.35 * r * math.cos(t), y + 0.35 * r * math.sin(t)), (x - 0.35 * r * math.cos(t), y - 0.35 * r * math.sin(t))
        v = [(*a, z), (*b, z), (x + rng.uniform(-r, r) * 0.6, y + rng.uniform(-r, r) * 0.6, z + h)]
        kit.add(GM, v + v, [[0, 1, 2], [5, 4, 3]])


def palco():
    rng = random.Random(40)
    mezzo = [pol(6.80, g) for g in range(-160, -19, 5)]
    foglio(PL, mezzo + [(11.6, -2.35), (11.6, Y0), (13.35, Y0), (13.35, 0.85), (11.95, 0.85), (11.95, 1.84), (-8.9, 1.84), (-8.4, Y0), (-11.6, Y0), (-11.6, -2.35)], [], ZO)
    foglio(TE, [(-8.3, Y0), (-8.8, 1.86), (-8.8, 3.2), (-17.6, 3.2), (-17.4, Y0)], [], ZO - 0.03)
    foglio(TE, [(-17.4, -3.3), (-6.2, -3.3), (-6.2, Y0 + 0.3), (-17.4, Y0 + 0.3)], [], ZO - 0.06)
    foglio(TE, [(6.2, -3.3), (9.0, -5.5), (17.2, -5.5), (17.2, Y0 + 0.1), (6.2, Y0 + 0.1)], [], ZO - 0.36, urto=False)
    # lapidi incastrate nel pavimento e tacche del sipario
    for x0, x1, y0, y1 in ((-2.45, -2.05, 0.55, 1.15), (0.25, 1.0, 0.15, 0.62), (-0.85, -0.55, 0.55, 1.2)):
        kit.add(PR, [(x0, y0, ZO + 0.006), (x1, y0, ZO + 0.006), (x1, y1, ZO + 0.006), (x0, y1, ZO + 0.006)], [[0, 1, 2, 3]])
    x = -7.4
    while x < 12:
        kit.add(BU, [(x, 1.68, ZO + 0.007), (x + 0.14, 1.68, ZO + 0.007), (x + 0.14, 1.85, ZO + 0.007), (x, 1.85, ZO + 0.007)], [[0, 1, 2, 3]])
        x += 2.07
    # canale del sipario
    kit.set_origin()
    foglio(GH, [(-9.6, 1.80), (11.9, 1.80), (11.9, 0.80), (15.9, 0.80), (15.9, 2.95), (-9.6, 2.95)], [], ZO - 0.22)
    kit.add(PL, [(11.95, 0.85, ZO), (11.95, 1.84, ZO), (11.95, 1.84, ZO - 0.25), (11.95, 0.85, ZO - 0.25)], [[3, 2, 1, 0]])
    kit.add(PL, [(11.95, 0.85, ZO), (13.35, 0.85, ZO), (13.35, 0.85, ZO - 0.25), (11.95, 0.85, ZO - 0.25)], [[0, 1, 2, 3]])
    kit.add(PL, [(-8.9, 1.84, ZO), (11.95, 1.84, ZO), (11.95, 1.84, ZO - 0.25), (-8.9, 1.84, ZO - 0.25)], [[0, 1, 2, 3]])
    for x, y in ((-5.6, 2.2), (-2.7, 2.15), (-1.0, 2.25), (3.3, 2.15), (6.1, 2.2), (9.8, 2.2), (0.9, 2.3)):
        pietra(BK, x, y, ZO - 0.22, rng.uniform(0.35, 0.6), 0.28, rng.uniform(0.12, 0.2), rng)
    # fronte del palco: grandi blocchi tagliati nella roccia
    z = ZO + 0.70
    tagli = [-9.6, -8.6, -5.39, -1.55, 1.9, 5.12, 7.9, 10.32, 12.6, 14.5]
    for a, b in zip(tagli, tagli[1:]):
        kit.frame[:] = [0, 2.52, 1, 0, 0, -1]
        masso(RC, a + 0.03, b - 0.03, ZO - 0.3, z + rng.uniform(-0.04, 0.03), -0.64, 0.02 + rng.uniform(-0.07, 0.07), rng, 0.05, 0.10)
    kit.set_origin()
    urta_box(-9.6, 14.5, ZO - 0.3, z, -3.14, -2.52)
    # tavolato di roccia coi solchi, la fossa e la toppa di cemento
    buchi = []
    for x0, x1, y1, w in SOLCHI:
        buchi.append([(x0 - w / 2, 3.2), (x0 + w / 2, 3.2), (x1 + w * 0.42, y1), (x1 - w * 0.42, y1)])
    fossa = [(0.05, 4.76), (1.90, 4.76), (1.90, 7.08), (0.05, 7.08)]
    liberi = [b for b in buchi if not any(-0.15 < p[0] < 2.1 and 4.7 < p[1] < 7.2 for p in b)]
    foglio(RC, PALCO, liberi + [fossa], z, urto=False)
    foglio(RC, PALCO, [fossa], z, vista=False)
    for b in liberi:
        incavo(RC, b, z, z - 0.13, SO)
    incavo(RC, fossa, z, z - 0.62, TE)
    urta([(*p, h) for h in (z, z - 0.62) for p in fossa], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]])
    for x, y in ((0.5, 5.3), (1.3, 5.1), (0.9, 6.2), (1.5, 6.6), (0.4, 6.7)):
        pietra(BK, x, y, z - 0.62, 0.45, 0.32, 0.22, rng)
    n = len(PALCO)
    kit.add(RC, [(*p, h) for h in (z, z - 0.25) for p in PALCO], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    kit.add(GE, [(-1.12, 3.38, z + 0.008), (0.14, 3.38, z + 0.008), (0.12, 4.34, z + 0.008), (-1.13, 4.32, z + 0.008)], [[0, 1, 2, 3]])
    # crepe con l'erba
    for a, b in (((13.6, 3.6), (10.6, 3.2)), ((13.2, 5.3), (10.7, 6.6)), ((8.2, 6.4), (3.2, 4.3))):
        L = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        lin = [(a[0] + (b[0] - a[0]) * t / 6 + nx * o, a[1] + (b[1] - a[1]) * t / 6 + ny * o) for t, o in ((q, rng.uniform(-0.12, 0.12)) for q in range(7))]
        w = [0.0] + [rng.uniform(0.02, 0.08) for _ in range(5)] + [0.0]
        v = [(x + nx * s * ww, max(y + ny * s * ww, 3.14), z + 0.006) for (x, y), ww in zip(lin, w) for s in (-1, 1)]
        kit.add(GM, v, [f if (v[f[1]][0] - v[f[0]][0]) * (v[f[2]][1] - v[f[0]][1]) - (v[f[1]][1] - v[f[0]][1]) * (v[f[2]][0] - v[f[0]][0]) > 0 else f[::-1]
                        for f in ([2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2] for q in range(6))])
    for _ in range(26):
        erba(rng.uniform(-9, 13.5), rng.uniform(1.95, 2.45), ZO - 0.22, rng.uniform(0.12, 0.26), rng)
    for _ in range(16):
        g, r = rng.uniform(-170, -10), rng.choice((7.70, 8.82, 6.63, 10.0))
        erba(*pol(r, g), ZO + {7.70: 0.17, 8.82: 0.36, 6.63: 0.0, 10.0: 0.59}[r], rng.uniform(0.07, 0.13), rng)
    for _ in range(14):
        erba(rng.uniform(-13, 15), rng.uniform(7.6, 7.85), z, rng.uniform(0.10, 0.22), rng)
    for _ in range(22):
        erba(rng.uniform(-14, 15.5), rng.uniform(8.45, 9.3), ZO + 1.13, rng.uniform(0.10, 0.24), rng)
    for _ in range(12):
        erba(rng.uniform(-16.5, -9.5), rng.uniform(-1.5, 0.0), ZO - 0.03, rng.uniform(0.15, 0.32), rng)
    # ghiaia a ponente, roccia che affiora e lastroni lungo il muro
    foglio(GH, [(-17.6, 2.7), (-9.4, 2.7), (-7.5, 3.9), (-7.3, 5.3), (-12.4, 7.0), (-12.4, 8.3), (-14.85, 8.3), (-14.85, 9.8), (-17.7, 9.8)], [], z - 0.08)
    kit.add(BK, [(-17.6, 2.72, z - 0.08), (-9.4, 2.72, z - 0.08), (-9.4, 2.72, ZO - 0.1), (-17.6, 2.72, ZO - 0.1)], [[3, 2, 1, 0]])
    kit.add(BK, [(-9.45, 2.70, z - 0.08), (-9.45, 3.2, z - 0.08), (-9.45, 3.2, ZO - 0.1), (-9.45, 2.70, ZO - 0.1)], [[3, 2, 1, 0]])
    for x, y, a, b in ((-14.0, 5.0, 1.6, 1.0), (-14.1, 6.9, 0.9, 0.8), (-12.4, 7.6, 0.9, 0.5)):
        pietra(RC, x, y, z - 0.10, a, b, 0.20, rng)
    kit.set_origin()
    for y0, y1 in ((2.85, 4.5), (4.5, 6.0), (6.0, 7.3), (7.3, 9.1)):
        masso(BK, -17.35, -15.45, ZO, z + 0.27, -y1 + 0.02, -y0 - 0.02, rng, 0.05, 0.08)
    urta_box(-17.4, -15.45, ZO, z + 0.19, -9.1, -2.85)
    # a ponente i blocchi grandi, e le travi di pietra che fanno da scala
    for x0, x1, y0, y1, h in ((-17.2, -15.3, 0.22, 1.7, 1.02), (-15.3, -13.25, 0.2, 1.75, 0.98), (-17.2, -15.6, 1.7, 2.85, 1.05), (-15.6, -14.4, 1.75, 2.85, 1.08), (-14.4, -13.25, 1.75, 2.9, 0.92),
                              (-13.2, -10.8, 0.5, 0.95, 0.34), (-13.2, -10.9, 0.95, 1.42, 0.55), (-13.2, -11.9, 1.45, 2.8, 0.80), (-11.85, -9.7, 1.45, 2.05, 0.48), (-11.8, -10.5, 2.1, 2.8, 0.66)):
        masso(BK, x0 + 0.015, x1 - 0.015, ZO - 0.15, ZO + h, -y1 + 0.01, -y0 - 0.01, rng, 0.04, 0.07)
    for x0, x1, y0, y1, h in ((-17.3, -13.25, 0.2, 2.9, 1.0), (-13.2, -10.8, 0.5, 0.95, 0.34), (-13.2, -10.9, 0.95, 1.45, 0.55), (-13.2, -10.5, 1.45, 2.9, 0.70)):
        urta_box(x0, x1, ZO - 0.15, ZO + h, -y1, -y0)
    urta_box(-13.2, -10.45, ZO - 0.15, ZO + 0.17, -0.5, -0.12)
    urta_box(-10.8, -10.45, ZO - 0.15, ZO + 0.17, -1.45, -0.12)
    urta_box(-17.3, -13.2, ZO - 0.15, ZO + 0.2, -0.2, 0.15)
    # a levante: blocchi, filare e camminamento di terra
    foglio(TE, [(14.4, 2.7), (16.1, 2.7), (16.1, 10.6), (14.4, 10.4)], [], ZO + 0.52)
    for x0, x1, y0, y1, h in ((13.4, 14.5, 0.3, 1.2, 0.95), (14.5, 15.9, 0.25, 1.3, 1.0), (13.45, 14.4, 1.2, 2.0, 0.85), (14.4, 15.9, 1.3, 2.75, 0.92), (12.7, 13.4, 1.0, 1.75, 0.60), (13.2, 14.4, 2.0, 2.8, 0.75)):
        masso(OP, x0 + 0.015, x1 - 0.015, ZO - 0.35, ZO + h, -y1 + 0.01, -y0 - 0.01, rng, 0.05, 0.08)
    urta_box(13.4, 16.0, ZO - 0.35, ZO + 0.92, -2.8, -0.28)
    y = 2.9
    while y < 7.8:
        l = rng.uniform(0.35, 0.75)
        masso(BK, 14.42, 14.72, ZO + 0.4, ZO + 0.92 + rng.uniform(-0.08, 0.05), -y - l + 0.02, -y, rng, 0.02, 0.04)
        y += l
    urta_box(14.42, 14.72, ZO + 0.4, ZO + 0.9, -7.9, -2.9)
    # corridoio a levante, che si infila sotto la strada
    foglio(TE, [(13.35, Y0 - 0.1), (17.3, Y0 - 0.1), (17.3, 0.35), (13.35, 0.35)], [], ZO - 0.34, urto=False)
    foglio(TE, [(13.35, Y0 - 0.1), (17.3, Y0 - 0.1), (17.3, 0.35), (13.35, 0.35)], [], ZO - 0.27, vista=False)
    kit.add(PL, [(13.35, Y0, ZO), (13.35, 0.85, ZO), (13.35, 0.85, ZO - 0.4), (13.35, Y0, ZO - 0.4)], [[3, 2, 1, 0]])
    for x, y, a, b, h in ((14.4, -0.4, 0.9, 0.5, 0.3), (14.9, -1.2, 0.8, 0.45, 0.35), (15.4, -0.5, 0.7, 0.6, 0.55)):
        pietra(BK, x, y, ZO - 0.34, a, b, h, rng)
    kit.set_origin()
    # muretto in fondo al palco e viottolo di pietre piccole dietro
    x = -13.35
    while x < 15.3:
        l = min(rng.uniform(0.55, 1.15), 15.5 - x)
        masso(BK, x + 0.01, x + l - 0.01, ZO + 0.5, ZO + 1.20 + rng.uniform(-0.05, 0.04), -8.31, -7.91 + rng.uniform(-0.02, 0.03), rng, 0.02, 0.05)
        x += l
    urta_box(-13.35, 15.5, ZO + 0.5, ZO + 1.18, -8.35, -7.93)
    foglio(OP, [(-14.9, 8.25), (15.95, 8.25), (15.95, 10.6), (-1.6, 9.5), (-10.0, 9.6), (-14.9, 9.6)], [], ZO + 1.13)


# ---- muri attorno --------------------------------------------------------------------------------------------------------
def ogiva(x0, x1, z0, zi, za, n=7):
    """finestrone a sesto acuto, dal basso a sinistra in senso antiorario."""
    c, w, h = (x0 + x1) / 2, (x1 - x0) / 2, za - zi
    r = (w * w + h * h) / (2 * w)
    an = math.asin(min(1.0, h / r))
    dx = [(x1 - r + r * math.cos(an * i / n), zi + r * math.sin(an * i / n)) for i in range(n + 1)]
    return [(x0, z0), (x1, z0)] + dx + [(2 * c - x, z) for x, z in dx[::-1][1:]]


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def grata(giro, d, passo=0.17):
    """sbarre dentro un'apertura."""
    xs = [p[0] for p in giro]
    x0, x1, zb = min(xs), max(xs), min(p[1] for p in giro)
    n = round((x1 - x0) / passo)

    def cima(x):
        alto = zb
        for (xa, za), (xb, z_) in zip(giro, giro[1:] + giro[:1]):
            if min(xa, xb) <= x <= max(xa, xb) and abs(xa - xb) > 1e-6:
                alto = max(alto, za + (z_ - za) * (x - xa) / (xb - xa))
        return alto
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        asta(FE, P(x, zb, d), P(x, cima(x), d), 0.013)
    for h in (0.33, 0.62):
        z = zb + (max(p[1] for p in giro) - zb) * h
        asta(FE, P(x0, z, d), P(x1, z, d), 0.016)


def vetrata(x0, x1, z0, z1, d, croce=False, balaustra=False):
    """infisso bianco e vetro, arretrati di d."""
    kit.add(VE, [P(x, z, d) for x, z in rett(x0, x1, z0, z1)], [[0, 1, 2, 3]])
    t = 0.07
    for a, b, c, e in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1)):
        box(BL, a, b, c, e, d, d + 0.05)
    if croce:
        box(BL, x0, x1, z0 + (z1 - z0) * croce - 0.03, z0 + (z1 - z0) * croce + 0.03, d, d + 0.045)
    if balaustra:
        for i in range(8):
            x = x0 + (x1 - x0) * (i + 0.5) / 8
            asta(FE, P(x, z0, 0.02), P(x, z0 + balaustra, 0.02), 0.010)
        asta(FE, P(x0, z0 + balaustra, 0.02), P(x1, z0 + balaustra, 0.02), 0.016)


def davanzale(x0, x1, z, mat=SP):
    box(mat, x0 - 0.10, x1 + 0.10, z - 0.10, z, -0.06, 0.09)


def balcone(x0, x1, z, sporge, passo):
    """lastra su mensole e ringhiera di ferro."""
    box(SP, x0, x1, z - 0.13, z, -0.05, sporge)
    n = round((x1 - x0 - 0.5) / passo)
    for i in range(n + 1):
        x = x0 + 0.25 + (x1 - x0 - 0.5) * i / n
        kit.wedge(SP, x - 0.10, x + 0.10, [(-0.05, z - 0.62), (0.12, z - 0.58), (sporge * 0.55, z - 0.36), (sporge * 0.9, z - 0.30), (sporge * 0.9, z - 0.12), (-0.05, z - 0.12)])
    a, b, c, e = (P(x, 0, d)[:2] for x, d in ((x0 + 0.05, 0.0), (x0 + 0.05, sporge - 0.06), (x1 - 0.05, sporge - 0.06), (x1 - 0.05, 0.0)))
    for p, q in ((a, b), (b, c), (c, e)):
        ringhiera(p, q, z, 1.0, 0.13, urto=False)


def filaretti(x0, x1, z0, z1, d, rng, mat=OP, alto=0.30, scarto=0.10):
    """muro guasto: corsi di pietra che sporgono e rientrano."""
    n = round((z1 - z0) / alto)
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        x = x0
        while x < x1 - 0.05:
            w = min(rng.uniform(0.45, 1.1), x1 - x)
            if rng.random() < 0.55:
                box(mat, x + 0.01, x + w - 0.01, a + 0.01, b - 0.01, d - 0.05, d + rng.uniform(0.02, scarto))
            x += w


def morse(x, z0, z1, d, rng, verso=1):
    """ammorsature: le pietre d'angolo rimaste di un muro che non c'è più."""
    z = z0
    while z < z1 - 0.2:
        h = rng.uniform(0.26, 0.34)
        if rng.random() < 0.72:
            w = rng.uniform(0.25, 0.62)
            box(SP, *sorted((x, x + verso * w)), z, z + h - 0.03, d - 0.06, d + rng.uniform(0.10, 0.30))
        z += h


def recinto():
    rng = random.Random(7)
    # ---- a levante: muro della cavea, con la ringhiera della strada in cima
    muro(MU, EST, ZO - 0.4, 0.12, 0.40)
    kit.set_origin()
    muro(MU, [EST[-1], SUD[0]], -0.4, 0.12, 0.40)
    for a, b in zip(EST, EST[1:]):
        L = parete(a, b)
        ringhiera(P(0.02, 0, -0.2)[:2], P(L, 0, -0.2)[:2], 0.12)
    L = parete(EST[-1], SUD[0])                                                # cancello aperto: qui si entra
    g0, g1 = 1.15, 2.45
    ringhiera(P(0, 0, -0.2)[:2], P(g0, 0, -0.2)[:2], 0.12)
    ringhiera(P(g1, 0, -0.2)[:2], P(L, 0, -0.2)[:2], 0.12)
    for x in (g0, g1):
        box(FE, x - 0.04, x + 0.04, 0.0, 1.45, -0.24, -0.16)
    a, b = P(g0, 0, -0.2)[:2], P(g0 + 0.12, 0, 1.05)[:2]
    ringhiera(a, b, 0.14, 1.12, urto=False)
    kit.set_origin()
    # ---- a levante del palco: muro sotto la casa accanto, l'arco del corridoio e una loggetta
    L = parete((15.95, 10.45), (15.95, 0.2))
    box(OP, 0, L, ZO - 0.4, -1.4, -0.40, 0.0)
    box(MU, 0, L + 0.2, -1.4, 0.10, -0.40, -0.04)
    urta_box(0, L, ZO - 0.4, 5.6, -0.40, 0.0)
    filaretti(0.2, L - 0.1, ZO + 1.3, -1.5, 0.0, rng, alto=0.32, scarto=0.08)
    loggia = [(3.3, 1.0), (5.5, 1.0), (5.5, 3.0)] + [(4.4 + 1.1 * math.cos(math.pi * i / 8), 3.0 + 1.1 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(3.3, 3.0)]
    solido(CS, rett(0.0, L + 0.2, 0.10, 5.75), [(loggia, -0.75)], -0.80, 0.0 - 0.06)
    box(SP, 3.1, 5.7, 0.86, 1.0, -0.06, 0.22)
    ringhiera(P(3.3, 0, 0.12)[:2], P(5.5, 0, 0.12)[:2], 1.0, 0.95, urto=False)
    kit.add(BU, [P(x, z, -0.72) for x, z in rett(3.75, 5.05, 1.0, 3.2)], [[0, 1, 2, 3]])
    box(SP, 0, L, 5.68, 5.85, -0.2, 0.06)
    # sotto la strada: volta buia del corridoio
    L = parete((16.55, 0.25), (16.55, -1.85))
    kit.add(BU, [P(x, z, 0.0) for x, z in rett(-0.2, L + 0.2, ZO - 0.4, ZO + 2.3)], [[0, 1, 2, 3]])
    urta_box(-0.2, L + 0.2, ZO - 0.4, 0.0, -0.1, 0.0)
    # ---- a sud: muro del giardino, coi rampicanti
    muro(MU, SUD, -0.5, 2.85, 0.45, SP)
    muro(MG, SO_[:5], -0.7, [0.62, 0.62, 0.55, 0.50, 0.50], 0.42, SP)
    parete(*SUD)
    for i in range(30):
        x, z, r = 0.7 + 0.48 * i + rng.uniform(-0.2, 0.2), 2.95 + rng.uniform(-0.25, 0.12), rng.uniform(0.42, 0.68)
        for k, (zz, d) in enumerate(((z, -0.12), (z - rng.uniform(0.35, 0.8), 0.06))):
            if k and rng.random() < 0.45:
                continue
            q = rng.uniform(0, 1)
            v = [P(x + r * c * math.cos(t + q) * rng.uniform(0.75, 1.2), zz + r * h + rng.uniform(-0.08, 0.08), d + r * 0.62 * c * math.sin(t + q) * rng.uniform(0.8, 1.2))
                 for c, h in ((0.75, -0.55), (1.0, 0.0), (0.6, 0.45)) for t in (math.pi * 2 * j / 6 for j in range(6))]
            kit.add(ED, v, [[6 * c + j, 6 * c + (j + 1) % 6, 6 * c + 6 + (j + 1) % 6, 6 * c + 6 + j] for c in range(2) for j in range(6)] + [[12 + j for j in range(6)], [5 - j for j in range(6)]])
    kit.set_origin()
    # ---- a ponente: il muro alto coi conci guasti e il finestrone a sesto acuto
    zt = 5.55
    muro(MU, [SO_[4], SO_[5]], ZO + 2.2, [4.9, 5.4], 0.5, SP)
    L = parete(*OV)
    fin = ogiva(5.95, 7.85, 0.58, 1.78, 3.40)
    solido(MU, rett(0, L, 0.5, zt), [(fin, -0.42)], -0.55, 0.0)
    box(MG, 0, L, ZO + 0.2, 0.52, -0.55, 0.0)
    box(MG, 4.3, L + 0.02, ZO + 0.2, 0.42, 0.0, 0.34)                          # il muro di sotto, con la risega
    box(SP, 4.25, L + 0.04, 0.40, 0.52, -0.02, 0.40)
    box(SP, -0.1, L + 0.05, zt - 0.02, zt + 0.10, -0.62, 0.08)
    urta_box(0, L, ZO + 0.2, zt, -0.55, 0.0)
    urta_box(4.3, L, ZO + 0.2, 0.5, 0.0, 0.34)
    kit.add(BU, [P(x, z, -0.40) for x, z in fin], [list(range(len(fin)))])
    grata(fin, -0.12)
    filaretti(0.1, 4.2, 0.6, 5.3, 0.0, rng, MU, 0.33, 0.07)
    filaretti(4.35, L - 0.1, ZO + 2.6, 0.3, 0.34, rng, MG, 0.36, 0.06)
    morse(4.35, 0.6, 5.2, 0.0, rng, 1)
    # risvolto verso il palco e verso la terrazza
    L = parete((-15.10 + 0.34, -2.10), (TERR, -2.10))
    box(MG, 0, 2.6, ZO - 0.1, 0.52, -0.5, 0.0)
    box(MU, 0.34, L, 0.5, zt, -0.5, 0.0)
    box(SP, 0.26, L, zt - 0.02, zt + 0.10, -0.56, 0.08)
    urta_box(0, L, ZO - 0.1, zt, -0.5, 0.0)
    # ---- muro della terrazza: arco murato, bugne annerite, ringhiera
    L = parete(*PO)
    arco = [(0.68, ZO + 0.4), (2.20, ZO + 0.4)] + [(1.44 + 0.76 * math.cos(math.pi * i / 10), -0.92 + 0.76 * math.sin(math.pi * i / 10)) for i in range(11)]
    solido(MG, rett(0, L, ZO - 0.1, ZT), [(arco, -0.16)], -0.45, 0.0)
    kit.add(CS, [P(x, z, -0.155) for x, z in arco], [list(range(len(arco)))])
    scultura.arco(SP, 1.44, -0.92, 0.76, 0.76, 0.26, -0.05, 0.03, 10)
    urta_box(0, L, ZO - 0.1, ZT, -0.45, 0.0)
    box(SP, 0, L, ZT - 0.10, ZT + 0.03, -0.45, 0.05)
    ringhiera(P(0.05, 0, -0.15)[:2], P(L - 0.1, 0, -0.15)[:2], ZT, 1.0, croci=True)
    foglio(PV, [(-17.05, -2.1), (-17.55, 9.75), (-20.8, 9.7), (-20.8, -2.1)], [], ZT + 0.02)
    # fondo della terrazza: secondo finestrone sotto la pensilina di cemento, pilastro, porta murata
    L = parete((TERR, -2.12), (TERR, 9.6))
    fin2 = ogiva(0.65, 2.45, ZT + 0.05, 1.75, 3.2)
    porta = rett(8.9, 9.85, ZT + 0.03, 3.35)
    solido(CS, rett(0, L, ZT - 0.2, 5.2), [(fin2, -0.30), (porta, -0.12)], -0.35, 0.0)
    box(CS, 5.4, L, 5.15, 6.45, -0.35, 0.0)
    box(SP, 5.35, L, 6.40, 6.55, -0.42, 0.08)
    urta_box(0, L, ZT - 0.2, 6.4, -0.35, 0.0)
    kit.add(BU, [P(x, z, -0.28) for x, z in fin2], [list(range(len(fin2)))])
    grata(fin2, -0.08)
    filaretti(5.6, 8.7, 0.8, 6.2, 0.0, rng, CS, 0.33, 0.05)
    box(GE, 3.55, 3.95, ZT, 4.75, -0.1, 0.32)
    kit.wedge(GE, 0.05, 5.4, [(-0.1, 4.55), (1.55, 4.75), (1.55, 5.22), (-0.35, 5.22)])
    ringhiera(P(0.1, 0, 1.45)[:2], P(5.4, 0, 1.45)[:2], 5.22, 0.95, urto=False)
    for x, h in ((5.9, 0.5), (6.6, 0.75), (7.4, 0.45)):                       # vasi
        box(BK, x - 0.22, x + 0.22, ZT, ZT + 0.35, 2.55, 2.95)
        kit.set_origin()
        c = (TERR + 2.75, -2.12 + x)
        for i in range(7):
            t = 2 * math.pi * i / 7
            v = [(c[0] + 0.05 * math.cos(t + o), c[1] + 0.05 * math.sin(t + o), ZT + 0.33) for o in (-1.2, 1.2)] + [(c[0] + 0.42 * math.cos(t), c[1] + 0.42 * math.sin(t), ZT + 0.35 + h)]
            kit.add(ED, v + v, [[0, 1, 2], [5, 4, 3]])
        parete((TERR, -2.12), (TERR, 9.6))
    kit.set_origin()


def casa():
    """la casa del museo, a nord-ovest: arco, due porte, balcone; sotto la terrazza la scala che entra."""
    rng = random.Random(11)
    L = parete(*CASA)
    xs = -17.35 + 20.55, -14.85 + 20.55                                        # il vano della scala
    arco = [(6.62, 0.95), (8.48, 0.95)] + [(7.55 + 0.93 * math.cos(math.pi * i / 10), 3.38 + 0.93 * math.sin(math.pi * i / 10)) for i in range(11)]
    p1, pb, fi = rett(2.65, 3.80, ZT + 0.05, 3.62), rett(3.12, 4.30, 6.32, 8.72), rett(7.45, 8.28, 7.25, 8.75)
    solido(CS, rett(0, L, ZT - 0.15, 11.55), [(arco, -0.10), (p1, -0.10), (pb, -0.10), (fi, -0.10)], -0.12, 0.0)
    urta_box(0, L, ZT - 0.15, 6.0, -0.12, 0.0)
    vetrata(2.65, 3.80, ZT + 0.05, 3.62, -0.08, 0.5)
    vetrata(3.12, 4.30, 6.32, 8.72, -0.08, 0.55)
    vetrata(7.45, 8.28, 7.25, 8.75, -0.08, 0.5)
    kit.add(BU, [P(x, z, -0.085) for x, z in arco], [list(range(len(arco)))])
    scultura.arco(SP, 7.55, 3.38, 0.93, 0.93, 0.24, -0.02, 0.10, 10)
    for l in (6.38, 8.48):
        box(SP, l, l + 0.24, 0.6, 3.38, -0.02, 0.09)
    ringhiera(P(6.35, 0, 0.16)[:2], P(8.8, 0, 0.16)[:2], 0.62, 0.95, urto=False)
    balcone(0.4, 5.85, 6.2, 0.95, 0.62)
    box(SP, 0, L, 11.45, 11.68, -0.12, 0.14)
    asta(LE, P(6.05, 0.7, 0.08), P(6.05, 11.4, 0.08), 0.05)
    # arco rotto sopra l'arco: pietre rimaste
    for i in range(9):
        t = math.pi * (0.02 + 0.09 * i)
        x, z = 7.75 + 1.75 * math.cos(t), 3.55 + 1.55 * math.sin(t)
        box(SP, x - 0.2, x + 0.2, z - 0.14, z + 0.14, -0.02, rng.uniform(0.14, 0.34))
    morse(L, 0.7, 7.5, 0.0, rng, -1)
    filaretti(8.95, L - 0.6, 0.7, 5.5, 0.0, rng, CS, 0.33, 0.06)
    # sotto: corpo rustico che sporge, in pendenza, fino al palco
    a = xs[1]
    kit.wedge(OP, a, a + 1.1, [(-0.2, ZO + 0.45), (1.75, ZO + 0.45), (1.35, -2.6), (0.75, -0.9), (0.10, 0.62), (-0.2, 0.62)])
    kit.wedge(OP, a + 1.1, a + 2.9, [(-0.2, ZO + 0.45), (1.85, ZO + 0.45), (1.55, -3.0), (0.85, -1.6), (0.10, 0.58), (-0.2, 0.58)])
    kit.wedge(OP, a + 2.9, L + 0.15, [(-0.2, ZO + 0.45), (1.0, ZO + 0.45), (0.85, -3.2), (0.40, -2.0), (0.06, 0.55), (-0.2, 0.55)])
    urta_box(a, a + 2.9, ZO + 0.8, 0.5, -0.2, 1.3)
    urta_box(a + 2.9, L + 0.15, ZO + 0.8, 0.5, -0.2, 0.7)
    for i in range(34):
        x, h = rng.uniform(a + 0.1, L - 0.1), rng.uniform(0, 1)
        z = ZO + 1.2 + h * 3.6
        d = 1.72 * (1 - h) ** 0.8 if x < a + 2.9 else 0.95 * (1 - h)
        w = rng.uniform(0.18, 0.42)
        box(OP, x - w, x + w, z, z + rng.uniform(0.2, 0.32), d - 0.35, d + rng.uniform(0.02, 0.14))
    # scala verso le due porte, sotto la terrazza
    for d0, d1, z in ((0.80, 1.35, ZO + 0.88), (0.28, 0.82, ZO + 1.16)):
        box(BK, xs[0] - 0.05, xs[1], ZO + 0.4, z, d0, d1)
        urta_box(xs[0], xs[1], ZO + 0.4, z, d0, d1)
    for i in range(6):
        z = ZO + 1.16 + 1.46 * (i + 1) / 6
        box(SC, xs[0] - 0.05, xs[1], ZO + 0.6, z, 0.05 - 0.25 * i, 0.33 - 0.25 * i)
        urta_box(xs[0], xs[1], z - 0.4, z, 0.05 - 0.25 * i, 0.33 - 0.25 * i)
    zp = ZO + 2.62
    kit.add(SC, [P(x, zp, d) for x, d in ((xs[0], -1.1), (xs[1], -1.1), (xs[1], -1.45), (xs[0], -1.45))], [[0, 1, 2, 3]])
    box(OP, xs[0] - 0.2, xs[1] + 0.2, ZO + 0.6, ZT - 0.1, -1.6, -1.40)
    for x in xs:
        box(OP, *sorted((x, x + (0.25 if x == xs[1] else -0.25))), ZO + 0.6, ZT - 0.1, -1.5, 0.0)
        urta_box(*sorted((x, x + (0.25 if x == xs[1] else -0.25))), ZO + 0.6, ZT - 0.1, -1.5, 0.0)
    urta_box(xs[0], xs[1], ZO + 0.6, ZT, -1.5, -1.40)
    for x0, x1 in ((xs[0] + 0.25, xs[0] + 1.05), (xs[0] + 1.6, xs[0] + 2.25)):
        kit.add(LE, [P(x, z, -1.39) for x, z in rett(x0, x1, zp, zp + 2.05)], [[0, 1, 2, 3]])
        box(SP, x0 - 0.1, x1 + 0.1, zp + 2.05, zp + 2.2, -1.42, -1.34)
    box(GE, xs[0], xs[1] + 0.05, ZT - 0.22, ZT - 0.02, -1.5, 0.95)            # passerella
    a, b = P(xs[0], 0, 0.9)[:2], P(xs[1] + 0.02, 0, 0.9)[:2]
    ringhiera(a, b, ZT, 1.0, croci=True)
    ringhiera(b, P(xs[1] + 0.02, 0, 0.12)[:2], ZT, 1.0, croci=True)
    urta([P(x, ZT, d) for x, d in ((xs[0], 0.95), (xs[1], 0.95), (xs[1], 0), (xs[0], 0))], [[0, 1, 2, 3]])
    kit.set_origin()


def convento():
    """Santa Chiara: la parete che fa da fondale, col pilastro a scarpa, il balcone lungo e le finestre in fila."""
    rng = random.Random(1430)
    L = parete(*CONV)
    zt = 14.1
    b = rett(0.92, 1.90, 0.78, 4.45)
    fin = [b] + [rett(x, x + 1.02, 1.95, 3.92) for x in (4.33, 7.58, 10.83, 14.08)]
    por = [rett(0.75, 1.75, 5.95, 8.3)] + [rett(x, x + 1.0, 5.95, 8.3) for x in (4.45, 7.70, 10.95)] + [rett(14.2, 15.15, 6.6, 8.4)]
    alt = [rett(x, x + 0.98, 9.95, 12.25) for x in (0.72, 4.32, 7.62, 10.92, 14.2)]
    solido(CV, rett(-0.02, L, 0.5, zt), [(c, -0.13) for c in fin + por + alt], -0.14, 0.0)
    box(OP, -0.02, L, ZO + 0.5, 0.52, -0.4, 0.0)
    urta_box(-0.1, L, ZO + 0.5, 6.0, -0.2, 0.0)
    vetrata(0.92, 1.90, 0.78, 4.45, -0.11, 0.62, balaustra=1.0)
    for c in fin[1:]:
        vetrata(c[0][0], c[1][0], c[0][1], c[2][1], -0.11)
        davanzale(c[0][0], c[1][0], c[0][1])
    for c in por:
        vetrata(c[0][0], c[1][0], c[0][1], c[2][1], -0.11, 0.55)
    for c in alt:
        vetrata(c[0][0], c[1][0], c[0][1], c[2][1], -0.11, 0.5)
        davanzale(c[0][0], c[1][0], c[0][1])
    balcone(0.25, 13.3, 5.85, 0.95, 0.68)
    box(SP, -0.05, L, zt - 0.05, zt + 0.12, -0.14, 0.22)
    box(SP, -0.05, L, zt - 0.20, zt - 0.05, -0.14, 0.12)
    # fascia bassa: ricorso, muratura guasta, scarpa al piede
    box(SP, 1.0, L, 0.42, 0.56, -0.02, 0.07)
    filaretti(1.4, L - 0.2, -3.6, 0.35, 0.0, rng, OP, 0.31, 0.10)
    kit.wedge(OP, 1.2, L, [(-0.1, ZO + 0.6), (0.42, ZO + 0.6), (0.36, -3.55), (0.0, -3.30), (-0.1, -3.30)])
    # pilastro a scarpa col capitello, e le morse sopra
    n = 9
    zb, zc = ZO + 0.7, 0.32
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        l0, l1 = -0.42 + 0.16 * t0, 1.24 - 0.50 * t0
        s = 1.0 - 0.22 * t0
        masso(SP, l0, l1, zb + (zc - zb) * t0, zb + (zc - zb) * t1 + 0.012, -0.1, s, rng, 0.02, 0.02)
    box(SP, -0.36, 0.86, 0.30, 0.42, -0.1, 0.90)
    box(SP, -0.42, 0.92, 0.42, 0.62, -0.1, 0.98)
    urta_box(-0.42, 1.1, ZO + 0.6, 0.6, 0.0, 0.92)
    morse(-0.02, 0.65, 13.6, 0.0, rng, 1)
    box(CV, -0.02, 0.42, 0.6, zt - 0.2, -0.05, 0.12)
    # fianco verso il vicolo, sotto il piano della strada
    kit.set_origin()
    c = parete((-2.42, 15.95), (-1.72, 9.36))
    box(OP, 0, c, ZO + 0.5, 0.05, -0.35, 0.0)
    urta_box(0, c, ZO + 0.5, 0.05, -0.35, 0.0)
    filaretti(0.2, c - 0.5, ZO + 1.8, -0.1, 0.0, rng, OP, 0.33, 0.09)
    # l'angolo scoperto fra il convento e la casa: tavolato di roccia, muri rustici, vicolo in alto
    c = parete((-10.22, 9.7), (-10.88, 15.95))
    box(OP, 0, c, ZO + 0.5, 0.05, -0.35, 0.0)
    urta_box(0, c, ZO + 0.5, 0.05, -0.35, 0.0)
    filaretti(0.4, c - 0.2, ZO + 1.8, -0.1, 0.0, rng, OP, 0.33, 0.09)
    c = parete((-11.0, 15.75), (-2.3, 15.75))
    box(OP, 0, c, ZO + 0.5, 0.06, -0.35, 0.0)
    box(SP, 0, c, 0.02, 0.16, -0.40, 0.05)
    urta_box(0, c, ZO + 0.5, 0.06, -0.35, 0.0)
    filaretti(0.2, c - 0.2, ZO + 1.8, -0.1, 0.0, rng, OP, 0.33, 0.09)
    ringhiera(P(0.05, 0, -0.18)[:2], P(c - 0.05, 0, -0.18)[:2], 0.16)
    kit.set_origin()
    foglio(TE, [(-10.4, 9.55), (-1.6, 9.4), (-2.3, 15.9), (-11.0, 15.9)], [], ZO + 1.12)
    pr = [(-9.6, 10.5), (-7.2, 10.15), (-4.4, 10.35), (-2.3, 10.1), (-2.5, 14.3), (-4.5, 14.9), (-8.3, 14.7), (-10.4, 13.6)]
    k = len(pr)
    z = ZO + 1.46
    kit.add(RC, [(*p, z) for p in pr] + [(x * 1.01, y - 0.05, z - 0.4) for x, y in pr], [list(range(k))] + [[i, k + i, k + (i + 1) % k, (i + 1) % k] for i in range(k)])
    urta([(*p, z - 0.05) for p in pr] + [(*p, z - 0.4) for p in pr], [list(range(k))] + [[i, k + i, k + (i + 1) % k, (i + 1) % k] for i in range(k)])
    for x, y in ((-9.3, 15.2), (-8.2, 15.3), (-3.6, 15.3), (-5.2, 15.35), (-9.8, 14.6), (-2.9, 9.75), (-6.2, 9.6), (-8.4, 9.75)):
        pietra(BK, x, y, ZO + 1.12, rng.uniform(0.4, 0.8), 0.4, rng.uniform(0.2, 0.4), rng)
    kit.set_origin()


def bordo_strada():
    """fascia attorno allo scavo: copre lo scalino irregolare del terreno tolto."""
    # strada a levante e a sud-est, vicolo a nord; giardino a ponente e a sud
    fuori = [(18.3, -22.0), (18.4, -12), (18.6, -6), (19.4, -3.0), (19.9, 0.0), (19.9, 14.0), (2.0, 19.6), (-14.6, 19.6), (-14.6, 14.7), (-21.6, 14.7), (-21.4, 9.8), (-20.6, 9.6)]
    i0, i1 = HOLE.index((-17.35, -2.4)), HOLE.index((10.4, -18.85))
    area = [HOLE[i1], (10.45, -22.4)] + fuori + [(-20.6, 9.72)] + [HOLE[i] for i in range(i0 - 1, -1, -1)]
    foglio(PV, area, [], 0.035)
    giard = [(10.4, -22.4)] + [HOLE[i] for i in range(i1, i0 - 1, -1)] + [(-20.5, -2.45), (-21.2, -5.4), (-18.0, -13.5), (-17.4, -17.6), (-11.5, -21.4), (-8.6, -23.0), (-4.3, -23.4)]
    foglio(TE, giard, [], 0.03)


OCCHI = []


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    prima = 0
    for parte in (cavea, palco, recinto, casa, convento, bordo_strada):
        kit.set_origin()
        parte()
        u = sum(len(f) - 2 for f in scultura._COLL["f"])
        print("   urti %-13s %5d" % (parte.__name__, u - prima))
        prima = u
    for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        OCCHI.extend((x, y, z + 1.6) for x, y, z in ([(*pol(r, g), ZO + 0.6) for r in (3, 8.5) for g in range(-165, -10, 25)] + [(*pol(r, g), ZO + (r - 7.8) * 0.46) for r in (13, 17)
                     for g in range(-150, -30, 20)] + [(x, y, ZO + 0.8) for x in range(-16, 15, 4) for y in (0.5, 5.0, 8.9)] + [(12.5, -16.5, 0.1), (-6, 12, ZO + 1.4), (-19, 3, ZT), (-19, 8, ZT),
                     (16.0, -9, 0), (17.5, -3, 0), (12.5, -20.5, 0), (-16.0, 10.2, ZO + 2.4), (15.2, 5, ZO + 0.5)]))
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.25, tieni=lambda c: False, occhi=OCCHI, suolo=-9.0))
    ob["lod1_min"], ob["lod1_fermi"] = 0.8, ",".join((TE, PL, PV, GH, MU, MG, CV, CS))
    ob["lod1_via"] = ",".join((FE, GR, GM, SC, PR, BL, FU))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_da_lontano")
    rumore = lambda v, r=0.004, l=128: ("rumore", l, v, r)
    conci = lambda n, k, v, f, m, l=256: ("conci", l, n, k, v, f, m)
    img = scultura.pietre_texture("lecce_tea_", 1929, {
        GR: rumore(0.11, 0.020, 256), GM: rumore(0.16, 0.10, 256), SC: rumore(0.08, 0.03), PR: rumore(0.09, 0.035, 256), BL: rumore(0.07, 0.012), PL: conci(10, 7, 0.09, 0.74, 0.08), RC: rumore(0.09, 0.022, 256),
        SO: rumore(0.12, 0.03), GH: rumore(0.05, 0.06), TE: rumore(0.12, 0.08, 256), BK: rumore(0.09, 0.03), MU: conci(16, 8, 0.07, 0.86, 0.05), MG: conci(14, 8, 0.12, 0.82, 0.14), OP: conci(12, 8, 0.11, 0.80, 0.06),
        CV: conci(20, 10, 0.045, 0.92, 0.04), CS: conci(16, 8, 0.06, 0.89, 0.05), SP: rumore(0.07, 0.014), GE: rumore(0.07, 0.006), VE: rumore(0.04, 0.0), LE: rumore(0.10, 0.004), PV: conci(8, 5, 0.09, 0.84, 0.06),
        ED: rumore(0.22, 0.14)})
    img[BU] = scultura.pietre_texture("lecce_tea_", 3, {BU: ("rumore", 64, 0.05, 0.0)})[BU]
    img[FU] = img[BU]
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
