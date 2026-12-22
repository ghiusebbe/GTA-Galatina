"""
Castello Carlo V di Lecce (lecce_castello), tutto modellato: cortina e quattro bastioni a punta di Gian Giacomo dell'Acaya (1539-1549), fossato
interno, corpo antico con Torre Magistra e Torre Mozza, cortile con portico, loggia, cappella e scavo archeologico.

    blender -b Modelli/lecce_castello.blend --python Modelli/lecce_castello.py [-- bozza]

Piano di lavoro: x = est, y = nord, z = 0 a terra; l'origine è circa in mezzo al cortile. La pianta viene dal rilievo "Pianta del piano terra"
esposto nel castello, raddrizzato sull'ortofoto; le quote dalle sezioni e da sei foto messe in prospettiva insieme.
Fonti e misure: Tools/sorgenti/lecce_castello/.

Si gira a piedi da Porta Reale (ovest) all'androne, al cortile, al portico della loggia, al fossato e fino a Porta Falsa (est); dal fossato sud
la rampa porta sugli spalti.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura
from scultura import posa

ID = "lecce_castello"
MU, MA, MC, MR, CO, SC, IN, LA, PV, PC, TE, PI, TG, PO, VE, FE, PL, BU, ER, AN, MO, MQ = ("lcv_" + n for n in (
    "mura", "annerito", "corte", "carparo", "cornice", "scultura", "intonaco", "lastrico", "chianche", "basoli", "terra", "ruderi", "tegole",
    "infissi", "vetri", "ferro", "pluviali", "buio", "capperi", "androne", "mostre", "archi"))
kit.COLORS.update({
    MU: (0.82, 0.74, 0.58), MA: (0.68, 0.62, 0.51), MC: (0.86, 0.77, 0.61), MR: (0.76, 0.62, 0.42), CO: (0.83, 0.74, 0.57), SC: (0.84, 0.76, 0.61),
    IN: (0.90, 0.83, 0.67), LA: (0.58, 0.54, 0.46), PV: (0.76, 0.70, 0.59), PC: (0.62, 0.58, 0.50), TE: (0.52, 0.42, 0.29), PI: (0.74, 0.65, 0.50),
    TG: (0.66, 0.36, 0.25), PO: (0.36, 0.20, 0.12), VE: (0.13, 0.17, 0.21), FE: (0.17, 0.17, 0.18), PL: (0.33, 0.20, 0.15), BU: (0.09, 0.08, 0.07),
    ER: (0.30, 0.38, 0.17), AN: (0.72, 0.61, 0.43), MO: (0.83, 0.74, 0.57), MQ: (0.78, 0.65, 0.46)})
kit.TILE.update({MU: 5.0, MA: 4.0, MC: 4.6, MR: 3.4, CO: 3.0, SC: 2.4, IN: 6.0, LA: 4.0, PV: 3.2, PC: 3.0, TE: 4.0, PI: 1.8, TG: 1.4, PO: 1.4,
                 VE: 1.0, FE: 1.0, PL: 1.0, BU: 1.0, ER: 1.0, AN: 4.0, MO: 3.0, MQ: 3.4})

kit.FLAT_SHEETS = kit.FLAT_SHEETS + (TE,)            # il fondo dello scavo e' un foglio: il verso lo decide la ricetta

# ---- pianta --------------------------------------------------------------------------------------------------------------
# filo esterno di cortina e bastioni alla quota del cordone, antiorario; il numero è la profondità del parapetto a scarpa su quel lato
FUORI = [((68.5, -99.8), 5.3), ((60.4, -52.6), 5.3), ((47.0, -49.9), 5.0), ((46.9, 28.6), 5.0), ((60.0, 29.0), 5.3), ((67.9, 77.4), 5.3),
         ((22.8, 65.2), 4.6), ((25.5, 53.8), 4.0), ((-29.2, 51.0), 4.6), ((-29.6, 63.1), 5.0), ((-64.2, 69.4), 5.0), ((-59.6, 31.6), 4.0),
         ((-48.0, 31.4), 3.4), ((-54.7, -23.0), 4.0), ((-65.7, -16.5), 5.0), ((-76.2, -48.1), 5.0), ((-43.2, -52.7), 4.6), ((-41.3, -40.9), 4.8),
         ((32.0, -64.2), 5.0), ((27.9, -78.5), 5.3)]
MURO = [p for p, _ in FUORI]
CORD, SPALTO = 8.75, 8.9                      # quota del cordone e del camminamento
SCARPA = 0.32                                 # quanto il muro è più largo a terra
# filo interno della cortina sul fossato (da sud-ovest, girando per sud, est, nord), poi il corpo interno: è il vuoto dentro gli spalti
FOSSO = [(-46.3, -11.0), (-47.1, -29.8), (-15.9, -39.6), (-2.6, -43.8), (32.1, -54.7), (32.3, -46.1), (33.7, -46.1), (33.8, 35.3), (40.0, 35.4), (40.0, 46.4),
         (25.6, 45.5), (4.2, 44.4), (-41.5, 43.0), (-41.3, 36.4), (-43.8, 6.5)]
CORPO = [(-36.0, 5.7), (-36.0, 0.3), (-25.3, 0.3), (-25.6, -6.6), (-31.5, -17.0), (-33.2, -20.4), (-39.2, -20.4), (-39.2, -11.0)]
PORTA_O, PORTA_E = -5.35, -11.45              # asse di Porta Reale e di Porta Falsa (y)
A, B = (-35.2, -25.1), (16.2, -41.5)          # facciata sud
R, L = (-24.0, -6.47), (4.9, -13.77)          # facciata sud sul cortile
RN = (-23.4, -0.9)
CH, PO_ = (-23.2, -0.9), (-21.4, 15.6)        # facciata della cappella
SCAVO = [(-19.8, -0.4), (-4.2, -0.4), (-4.2, 13.8), (-19.8, 13.8)]
TORRE = (4.4, 18.1, 20.65, 34.7)              # Torre Magistra x0, x1, y0, y1
PAV = 0.06


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def rientra(poli, quanto):
    """poligono (antiorario) coi lati spostati in dentro ognuno della sua misura."""
    n, linee, out = len(poli), [], []
    for i in range(n):
        (x0, y0), (x1, y1) = poli[i], poli[(i + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
        linee.append((x0 - uy * quanto[i], y0 + ux * quanto[i], ux, uy))
    for i in range(n):
        ax, ay, au, av = linee[i - 1]
        bx, by, bu, bv = linee[i]
        t = ((bx - ax) * bv - (by - ay) * bu) / (au * bv - av * bu)
        out.append((ax + au * t, ay + av * t))
    return out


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


SOL = {"on": False}


def solido(mat, bordo, fori, d0, d1, dove=None, vista=True, urto=None):
    """lastra piana con fori veri: bordo e fori sono contorni (x, z), fori = [(contorno, fondo)]; fondo None = da parte a parte, altrimenti la
    quota d a cui la nicchia si ferma. dove(x, z, d) = punto nello spazio (di norma il piano di facciata). urto = True: entra anche nelle
    collisioni, coi soli fori passanti."""
    dove = dove or kit.P

    def fai(fori_):
        va, fa = taglia(bordo, [c for c, _ in fori_])
        vd, fd = taglia(bordo, [c for c, f in fori_ if f is None])
        v = [dove(x, z, d1) for x, z in va] + [dove(x, z, d0) for x, z in vd]
        o = len(va)
        f = [list(t) for t in fa] + [[o + i for i in t[::-1]] for t in fd]
        n = len(bordo)
        a = len(v)
        v += [dove(x, z, d) for d in (d0, d1) for x, z in bordo]
        f += [[a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i] for i in range(n)]
        for c, fondo in fori_:
            a, n = len(v), len(c)
            v += [dove(x, z, d) for d in (d0 if fondo is None else fondo, d1) for x, z in c]
            f += [[a + i, a + n + i, a + n + (i + 1) % n, a + (i + 1) % n] for i in range(n)]
            if fondo is not None:
                f.append([a + i for i in range(n)])
        return _salda(v, f)
    if vista:
        prima, scultura._COLL["on"] = scultura._COLL["on"], False
        kit.add(mat, *fai(fori))
        scultura._COLL["on"] = prima
    if urto if urto is not None else SOL["on"]:
        urta(*fai([(q[0] if len(q[0]) < 9 else q[0][:2] + q[0][2:-1][::7] + q[0][-1:], None) for q in fori if q[1] is None]))


def _salda(v, f):
    """unisce i vertici uguali: il solido è chiuso e le normali non si sbagliano."""
    idx, vv, mappa = {}, [], []
    for p in v:
        k = tuple(round(c, 4) for c in p)
        if k not in idx:
            idx[k] = len(vv)
            vv.append(p)
        mappa.append(idx[k])
    out = []
    for q in f:
        q = [mappa[i] for i in q]
        q = [a for i, a in enumerate(q) if a != q[i - 1]]
        if len(set(q)) > 2:
            out.append(q)
    return vv, out


def urta(v, f):
    """pezzo che sta solo nelle collisioni."""
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def urta_box(x0, x1, z0, z1, d0, d1):
    v = [kit.P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    urta(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def pianale(mat, bordo, buchi, z0, z1, vista=True):
    solido(mat, bordo, [(b, None) for b in buchi], z0, z1, lambda x, y, z: (x, y, z), vista, not vista)


def tetto(mat, bordo, quota, spesso=0.4):
    """copertura con pendenza: quota(x, y) dà l'altezza."""
    solido(mat, bordo, [], 0.0, 1.0, lambda x, y, t: (x, y, quota(x, y) - spesso * (1 - t)))


def rett(xc, w, z0, z1):
    return [(xc - w / 2, z0), (xc + w / 2, z0), (xc + w / 2, z1), (xc - w / 2, z1)]


def centina(xc, w, z0, zs, n=10, k=1.0):
    """vano ad arco: largo w, da z0, imposta zs; k = quanto è alto l'arco rispetto al tondo."""
    return [(xc - w / 2, z0), (xc + w / 2, z0)] + [(xc + w / 2 * math.cos(math.pi * i / n), zs + k * w / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]


def acuto(xc, w, z0, zs, zt, n=5):
    r = w / 2
    m = [(r * (1 - (i / n) ** 1.75), zs + (zt - zs) * math.sin(math.pi / 2 * i / n) ** 0.92) for i in range(n + 1)]
    return [(xc - r, z0), (xc + r, z0)] + [(xc + a, z) for a, z in m] + [(xc - a, z) for a, z in m[-2::-1]]


def intorno(c, o, base=True):
    """contorno allargato di o (base ferma se base = False)."""
    g = scultura.allarga(c, o)
    return g if base else [(x, max(z, c[0][1])) for x, z in g]


def mostra(mat, c, largo, d0, sporge, sotto=False):
    """cornice attorno a un vano, col gradino verso il muro."""
    est = intorno(c, largo, sotto)
    mat = MO if mat == CO else mat
    if mat in (MO, MQ):                                                       # da lontano: una fascia piatta al posto della modanatura (accartocciata coprirebbe i vetri)
        q = c if len(c) < 9 else c[:2] + c[2:-1][::3] + c[-1:]
        e = intorno(q, largo, sotto)
        n = len(q)
        scultura.lontano(mat, [kit.P(*p, d0 + sporge) for p in q] + [kit.P(*p, d0 + sporge) for p in e] + [kit.P(*p, d0 - 0.02) for p in e],
                         [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i] for i in range(n)], n)
    if largo < 0.34 or mat == MQ:
        return scultura.anello(mat, c, est, [(0.0, d0 - 0.10), (0.0, d0 + sporge), (1.0, d0 + sporge), (1.0, d0 - 0.10)])
    scultura.anello(mat, c, est, [(0.0, d0 - 0.10), (0.0, d0 + sporge * 0.6), (0.45, d0 + sporge * 0.6), (0.55, d0 + sporge), (1.0, d0 + sporge), (1.0, d0 - 0.10)])


def infisso(c, d, traversa=None, montante=True, mat=PO, luce=VE, s=0.07):
    """finestra o porta: vetro (o battente) in fondo al vano, telaio e croce."""
    x0, x1, z0, z1 = min(p[0] for p in c), max(p[0] for p in c), min(p[1] for p in c), max(p[1] for p in c)
    kit.prism(luce, c, d - 0.05, d)
    xm = (x0 + x1) / 2
    if len(c) == 4:
        kit.box(mat, x0, x0 + s, z0, z1, d - 0.02, d + 0.05)
        kit.box(mat, x1 - s, x1, z0, z1, d - 0.02, d + 0.05)
        kit.box(mat, x0 + s, x1 - s, z1 - s, z1, d - 0.02, d + 0.05)
        kit.box(mat, x0 + s, x1 - s, z0, z0 + s, d - 0.02, d + 0.05)
    else:
        scultura.anello(mat, intorno(c, -s), c, [(0, d - 0.02), (0, d + 0.05), (1, d + 0.05), (1, d - 0.02)])
    if montante:
        kit.box(mat, xm - s * 0.6, xm + s * 0.6, z0 + s * 0.9, z1 - s * 0.9, d - 0.02, d + 0.06)
    for t in traversa or ():
        kit.box(mat, x0 + s * 0.9, x1 - s * 0.9, z0 + (z1 - z0) * t - s / 2, z0 + (z1 - z0) * t + s / 2, d - 0.02, d + 0.055)


def davanzale(mat, xc, w, z, d, sporge=0.22, alto=0.20):
    mat = MO if mat == CO else mat
    scultura.corsa(mat, [(xc - w / 2, d - 0.05), (xc - w / 2, d), (xc + w / 2, d), (xc + w / 2, d - 0.05)][1:3],
                   [(0.02, z - alto), (sporge * 0.45, z - alto * 0.75), (sporge * 0.6, z - alto * 0.4), (sporge, z - alto * 0.3), (sporge, z)], -0.08)


def fascia(mat, x0, x1, prof, dietro=-0.12, d=0.0):
    """cornice diritta lungo il muro: prof = [(sporgenza, z)]."""
    scultura.corsa(mat, [(x0, d), (x1, d)], prof, dietro)


def giro(mat, pianta, prof, dietro=-0.3):
    """modanatura chiusa attorno a una pianta antioraria."""
    g = list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]
    n, m = len(pianta), len(g)
    linee = [scultura.allarga(pianta, o) for o, _ in g]
    v = [(*linee[j][i], g[j][1]) for i in range(n) for j in range(m)]
    kit.add(mat, v, [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(n) for j in range(m)])


def tratto(mat, pl, prof, dietro=-0.3):
    """la stessa, aperta: pl in pianta, l'esterno a destra di chi cammina."""
    kit.set_origin()
    scultura.corsa(mat, [(x, -y) for x, y in pl], prof, dietro)


def toro(z, r, n=6, o=0.0):
    return [(o + r * math.cos(t), z + r * math.sin(t)) for t in (-math.pi / 2 + math.pi * i / n for i in range(n + 1))]


def beccatelli(mat, x0, x1, z0, zi, zt, sporge, passo, muro=None, arco=True):
    """beccatelli a tre gradini tondi con gli archetti e, sopra, il muro in avanti fino a zt. z0 = piede, zi = imposta degli archetti."""
    n = max(1, round((x1 - x0) / passo))
    p = (x1 - x0) / n
    w = p * 0.40
    h = (zi - z0) / 3
    prof = [(-0.05, z0), (0.0, z0)]
    for k in range(3):
        a, b = sporge * k / 3, sporge * (k + 1) / 3
        prof += [(a + (b - a) * 0.75, z0 + h * (k + 0.25)), (b, z0 + h * (k + 0.62)), (b, z0 + h * (k + 1))]
    prof += [(-0.05, zi)]
    for i in range(n + 1):
        x = x0 + i * p
        a, b = max(x0, x - w / 2), min(x1, x + w / 2)
        kit.wedge(mat, a, b, prof)
    # muro in avanti con gli archetti ritagliati nel bordo di sotto
    basso = [(x0, zi)]
    r = (p - w) / 2
    for i in range(n):
        c = x0 + (i + 0.5) * p
        basso += [(c + r * math.cos(t), zi + r * 0.95 * math.sin(t)) for t in (math.pi * (1 - k / 6) for k in range(7))] if arco else []
    basso += [(x1, zi), (x1, zt), (x0, zt)]
    solido(muro or mat, basso, [], -0.05, sporge, urto=False)


def finestra(c, d=0.0, fondo=-0.32, largo=0.0, sporge=0.07, sotto=True, traversa=(0.62,), montante=True, mat=CO, luce=VE, legno=PO):
    """vano già forato nel muro: infisso, cornice e davanzale."""
    infisso(c, d + fondo + 0.06, traversa, montante, legno, luce)
    if largo:
        mostra(mat, c, largo, d, sporge)
    if sotto:
        x0, x1, z0 = min(p[0] for p in c), max(p[0] for p in c), min(p[1] for p in c)
        davanzale(mat, (x0 + x1) / 2, x1 - x0 + 2 * largo + 0.25, z0 - (largo * 0.9 if largo else 0), d)


def porta(c, d=0.0, fondo=-0.30, largo=0.0, sporge=0.06, mat=CO, traversa=(0.72,), legno=PO, luce=VE):
    infisso(c, d + fondo + 0.06, traversa, True, legno, luce)
    if largo:
        mostra(mat, c, largo, d, sporge)


def pluviale(x, z0, z1, d=0.0):
    kit.tube(PL, (x, z0, d + 0.09), (x, z1, d + 0.09), 0.065, seg=6)
    kit.box(PL, x - 0.13, x + 0.13, z1, z1 + 0.22, d, d + 0.22)


# ---- sculture ------------------------------------------------------------------------------------------------------------
def sculture():
    """arme imperiale con l'aquila a due teste, scudi, testina di leone, ciuffi di capperi."""
    cs, sn, pi = math.cos, math.sin, math.pi
    # aquila imperiale: larga 1,75, alta 2,45, origine al centro in basso (letta sulla foto dello stemma di Porta Falsa)
    q = []
    for l in (-1, 1):
        for k in range(6):                                                    # ali: penne lunghe che scendono dritte ai lati dello scudo
            x = 0.50 + 0.068 * k
            q.append(("c", (l * (x - 0.06), 1.86 - 0.02 * abs(k - 3), 0.03), (l * x, 0.98 + 0.075 * k + 0.02 * (k % 2), 0.05), 0.050, 0.038))
        q += [("c", (l * 0.40, 1.78, 0.04), (l * 0.64, 1.99, 0.06), 0.085, 0.075), ("c", (l * 0.64, 1.99, 0.06), (l * 0.85, 1.80, 0.05), 0.075, 0.050)]
        for r in range(3):
            q += [("u", (l * (0.50 + 0.10 * k), 1.80 - 0.10 * r - 0.03 * k, 0.085), (0.050, 0.060, 0.030)) for k in range(4)]
        q += [("c", (l * 0.12, 1.86, 0.06), (l * 0.20, 2.10, 0.09), 0.075, 0.060), ("u", (l * 0.25, 2.17, 0.10), (0.085, 0.070, 0.060)),
              ("c", (l * 0.30, 2.18, 0.11), (l * 0.41, 2.13, 0.10), 0.034, 0.012), ("c", (l * 0.40, 2.13, 0.10), (l * 0.40, 2.08, 0.10), 0.014, 0.008)]
        q += [("u", (l * (0.17 + 0.012 * k), 1.92 + 0.055 * k, 0.12), (0.028, 0.035, 0.022)) for k in range(4)]
        q += [("c", (l * 0.40, 0.70, 0.05), (l * 0.56, 0.42, 0.07), 0.085, 0.045)]                                       # zampe e artigli
        q += [("c", (l * 0.56, 0.42, 0.07), (l * (0.56 + 0.10 * e), 0.22, 0.11), 0.030, 0.014) for e in (-1, 0, 1)]
    q += [("c", (0.0, 0.62, 0.04), (0.42 * sn(a), 0.62 - 0.52 * cs(a), 0.06), 0.045, 0.055) for a in (-0.75 + 0.25 * k for k in range(7))]   # coda
    q += [("u", (0.0, 2.36, 0.08), (0.17, 0.10, 0.085)), ("c", (-0.17, 2.28, 0.10), (0.17, 2.28, 0.10), 0.036, 0.036), ("u", (0, 2.49, 0.09), (0.04, 0.05, 0.04))]
    q += [("c", (0.15 * sn(a), 2.30, 0.12 + 0.05 * cs(a)), (0.05 * sn(a), 2.46, 0.10 + 0.05 * cs(a)), 0.018, 0.018) for a in (-1.1, 0, 1.1)]
    # collana del Toson d'oro attorno allo scudo
    def scudo(k, n=22):
        """contorno dello scudo: dritto in alto, tondo e a punta in basso."""
        p = [(0.52 * k, 1.66 + 0.02 * k), (0.53 * k, 1.20)] + [(0.53 * k * cs(a), 1.12 - 0.46 * k * sn(a) - 0.05 * k * sn(a) ** 6) for a in (pi / 2 * i / 7 for i in range(1, 8))]
        return p
    m = scudo(1.10)
    g = [(x, z) for x, z in m] + [(-x, z) for x, z in m[-2::-1]]
    lung = [0.0]
    for a, b in zip(g, g[1:]):
        lung.append(lung[-1] + math.dist(a, b))
    for i in range(30):
        s = lung[-1] * i / 29
        j = max(k for k in range(len(g) - 1) if lung[k] <= s + 1e-9)
        t = (s - lung[j]) / (lung[j + 1] - lung[j])
        x, z = g[j][0] + (g[j + 1][0] - g[j][0]) * t, g[j][1] + (g[j + 1][1] - g[j][1]) * t
        q.append(("u", (x, z, 0.12), (0.042, 0.042, 0.040) if i % 2 else (0.030, 0.030, 0.034)))
    q += [("u", (0, 0.50, 0.13), (0.055, 0.075, 0.045)), ("c", (0, 0.44, 0.13), (0.05, 0.36, 0.12), 0.022, 0.016), ("c", (0, 0.44, 0.13), (-0.05, 0.36, 0.12), 0.022, 0.016)]
    scultura.scolpisci("lcv_aquila", q, 0.015, 4200, 2)
    # testa di leone (chiave e mensole) e protome consumata
    f = [("u", (0, 0, 0.08), (0.17, 0.19, 0.15)), ("u", (0, -0.07, 0.20), (0.085, 0.075, 0.08)), ("u", (0, -0.02, 0.26), (0.035, 0.028, 0.03))]
    f += [("u", (l * 0.07, 0.055, 0.20), (0.032, 0.022, 0.02)) for l in (-1, 1)] + [("c", (l * 0.03, 0.09, 0.19), (l * 0.11, 0.08, 0.17), 0.022, 0.018) for l in (-1, 1)]
    f += [("c", (0.17 * cs(a), 0.18 * sn(a), 0.06), (0.25 * cs(a + 0.25), 0.26 * sn(a + 0.25), 0.03), 0.055, 0.030) for a in (2 * pi * k / 13 for k in range(13))]
    scultura.scolpisci("lcv_leone", f, 0.013, 520, 2)
    # stemma con volute e nastri (cortile, sotto le finestre)
    s = [("u", (0, 0.0, 0.05), (0.27, 0.33, 0.09)), ("u", (0, 0.0, 0.10), (0.19, 0.24, 0.07))]
    for l in (-1, 1):
        s += [("c", (l * 0.20, 0.30, 0.06), (l * 0.40, 0.36, 0.05), 0.055, 0.045), ("c", (l * 0.40, 0.36, 0.05), (l * 0.46, 0.22, 0.05), 0.045, 0.050),
              ("c", (l * 0.26, -0.10, 0.06), (l * 0.52, -0.02, 0.05), 0.050, 0.040), ("c", (l * 0.52, -0.02, 0.05), (l * 0.80, -0.16, 0.04), 0.040, 0.050),
              ("c", (l * 0.80, -0.16, 0.04), (l * 1.00, 0.02, 0.04), 0.045, 0.030), ("c", (l * 0.14, -0.28, 0.06), (l * 0.34, -0.36, 0.05), 0.045, 0.035)]
        s += [("u", (l * (0.62 + 0.14 * k), 0.13 + 0.03 * (k % 2), 0.05), (0.07, 0.045, 0.035), l * 0.6) for k in range(3)]
    s += [("c", (0, -0.24, 0.12), (0, 0.22, 0.13), 0.018, 0.018), ("c", (-0.17, 0.02, 0.12), (0.17, 0.02, 0.12), 0.018, 0.018)]
    scultura.scolpisci("lcv_stemma", s, 0.016, 900, 2)
    # rilievo consumato sopra Porta Reale: arco di drappo con un'aquila ormai liscia
    c = [("c", (1.15 * sn(a), -1.35 + 1.75 * cs(a), 0.03), (1.15 * sn(a + 0.12), -1.35 + 1.75 * cs(a + 0.12), 0.03), 0.075, 0.075) for a in (-1.02 + 0.12 * k for k in range(17))]
    c += [("u", (0, -0.12, 0.02), (0.42, 0.34, 0.09))] + [("c", (l * 0.30, 0.02, 0.02), (l * 0.86, -0.22, 0.02), 0.13, 0.06) for l in (-1, 1)]
    scultura.scolpisci("lcv_consumato", c, 0.022, 700, 3)
    rng = random.Random(1539)
    for nome, pende in (("lcv_ciuffo", 0.4), ("lcv_ciuffo2", 1.5)):
        t = [("u", (0, 0, 0.12), (0.34, 0.26, 0.22))]
        for _ in range(17):
            a, r = rng.uniform(0, 2 * pi), rng.uniform(0.25, 0.5)
            t.append(("u", (r * cs(a) * 1.1, r * 0.7 * sn(a) - rng.uniform(0, pende) * 0.55, 0.10 + rng.uniform(0, 0.20)), (rng.uniform(0.10, 0.2), rng.uniform(0.09, 0.17), 0.12), rng.uniform(-1, 1)))
        scultura.scolpisci(nome, t, 0.045, 230, 0)


def arme(x, z, d, k=1.0, cornice=True):
    """stemma imperiale nella sua cornice intagliata: x, z = centro in basso del campo; k = 1 è quello di Porta Falsa (2,2 x 3,0)."""
    w, h = 0.93 * k, 2.72 * k
    kit.box(CO, x - w, x + w, z, z + h, d - 0.25, d + 0.04)
    posa(SC, scultura.scolpisci("lcv_aquila", []), x, z + 0.10 * k, d + 0.03, k)
    # scudo a quarti: castelli, leoni, pali d'Aragona e fasce ridotti a rilievi geometrici
    def s(u, v):
        return (x + u * k, z + (0.10 + v) * k)
    lato = [(0.50, 1.68), (0.51, 1.20)] + [(0.51 * math.cos(a), 1.12 - 0.44 * math.sin(a) - 0.05 * math.sin(a) ** 6) for a in (math.pi / 2 * i / 7 for i in range(1, 8))]
    kit.prism(SC, [s(*p) for p in lato] + [s(-a, b) for a, b in lato[-2::-1]], d + 0.02, d + 0.15 * k)
    fd, fr = d + 0.14 * k, d + 0.175 * k
    for i in range(4):
        for j in range(4):
            u, v = -0.36 + 0.24 * i, 1.55 - 0.24 * j
            if v < 0.95 and abs(u) > 0.3:
                continue
            tipo = (i // 2 + j // 2) % 2 * 2 + (i + j) % 2
            if tipo == 0:                                                     # castello a tre torri
                kit.prism(SC, [s(u + a, v + b) for a, b in ((-.085, -.08), (.085, -.08), (.085, .05), (.045, .05), (.045, .0), (.025, .0), (.025, .09), (-.025, .09), (-.025, .0), (-.045, .0), (-.045, .05), (-.085, .05))], fd, fr)
            elif tipo == 1:                                                   # leone rampante, appena accennato
                for p, q, r0 in (((-.03, -.07), (.03, .04), .032), ((.03, .04), (.05, .085), .028), ((-.03, -.07), (-.075, -.095), .016), ((.02, .01), (.085, .02), .015), ((-.03, -.06), (-.085, .05), .012)):
                    kit.tube(SC, (*s(u + p[0], v + p[1]), fd), (*s(u + q[0], v + q[1]), fd), r0 * k, seg=5)
            elif tipo == 2:                                                   # pali
                for e in (-.075, -.025, .025, .075):
                    kit.box(SC, *(c for c in (s(u + e - .013, 0)[0], s(u + e + .013, 0)[0], s(0, v - .09)[1], s(0, v + .09)[1])), fd, fr)
            else:                                                             # fasce
                for e in (-.065, .0, .065):
                    kit.box(SC, s(u - .09, 0)[0], s(u + .09, 0)[0], s(0, v + e - .018)[1], s(0, v + e + .018)[1], fd, fr)
    kit.box(SC, s(-.012, 0)[0], s(.012, 0)[0], s(0, 0.66)[1], s(0, 1.67)[1], fd, fr + 0.01)
    for v in (1.43, 1.19):
        kit.box(SC, s(-.50, 0)[0], s(.50, 0)[0], s(0, v - .010)[1], s(0, v + .010)[1], fd, fr)
    if not cornice:
        return
    # cornice: listello, ovoli e foglie, base sporgente
    c = [(x - w, z), (x + w, z), (x + w, z + h), (x - w, z + h)]
    g = scultura.allarga(c, 0.19 * k)
    scultura.anello(CO, c, g, [(0.0, d - 0.1), (0.0, d + 0.08), (0.25, d + 0.10), (0.40, d + 0.16), (0.85, d + 0.22), (1.0, d + 0.20), (1.0, d - 0.1)])
    for i in range(17):
        zz = z + 0.02 + (h - 0.04) * i / 16
        for l in (-1, 1):
            kit.lathe(SC, x + l * (w + 0.085 * k), d + 0.15, zz - 0.055 * k, [(0, 0.012 * k), (0.03 * k, 0.045 * k), (0.08 * k, 0.045 * k), (0.11 * k, 0.012 * k)], seg=5)
    for i in range(12):
        xx = x - w + 0.06 + (2 * w - 0.12) * i / 11
        kit.lathe(SC, xx, d + 0.15, z + h + 0.03 * k, [(0, 0.012 * k), (0.03 * k, 0.045 * k), (0.08 * k, 0.045 * k), (0.11 * k, 0.012 * k)], seg=5)
    scultura.corsa(CO, [(x - w - 0.19 * k, d), (x + w + 0.19 * k, d)], [(0.10, z - 0.52 * k), (0.24 * k, z - 0.50 * k), (0.28 * k, z - 0.42 * k), (0.24 * k, z - 0.30 * k), (0.28 * k, z - 0.17 * k)], -0.1)


# ---- cortina, bastioni, spalti -------------------------------------------------------------------------------------------
# troniere: (lato, distanza dal primo vertice del lato, larga fuori, larga dentro)
TRONIERE = [(0, 26.0, 2.4, 1.1), (2, 10.4, 2.4, 1.1), (2, 28.9, 2.4, 1.1), (2, 48.4, 2.4, 1.1), (2, 67.4, 2.6, 1.1), (4, 25.0, 2.4, 1.1), (5, 24.0, 2.2, 1.1), (7, 27.0, 2.2, 1.1),
            (9, 17.0, 2.2, 1.1), (10, 19.0, 2.4, 1.1), (12, 44.0, 2.3, 1.1), (14, 17.0, 2.3, 1.1), (15, 16.0, 2.2, 1.1), (17, 35.4, 2.4, 1.1), (19, 22.0, 2.4, 1.1)]


def cima(i):
    """quote del parapetto a scarpa sul lato i: orlo esterno, orlo interno."""
    return (10.45, 11.15) if i == 17 else (11.05, 11.55)


def mura(sol):
    base = scultura.allarga(MURO, SCARPA)
    interno = rientra(MURO, [p for _, p in FUORI])
    n = len(MURO)
    fori = {12: PORTA_O, 2: PORTA_E}
    sol(False)
    for i in range(n):
        p0, p1, b0, b1 = MURO[i], MURO[(i + 1) % n], base[i], base[(i + 1) % n]
        ln = math.dist(p0, p1)
        nx, ny = (p1[1] - p0[1]) / ln, (p0[0] - p1[0]) / ln

        def dove(s, z, d, p0=p0, p1=p1, b0=b0, b1=b1, ln=ln, nx=nx, ny=ny):
            k, t = min(1.0, z / CORD), s / ln
            x = (b0[0] + (b1[0] - b0[0]) * t) * (1 - k) + (p0[0] + (p1[0] - p0[0]) * t) * k
            y = (b0[1] + (b1[1] - b0[1]) * t) * (1 - k) + (p0[1] + (p1[1] - p0[1]) * t) * k
            return (x + nx * d, y + ny * d, z)
        buchi = []
        if i in fori:
            s = (fori[i] - p0[1]) / (p1[1] - p0[1]) * ln
            buchi = [(centina(s, 2.9, 0.0, 2.85), None)] if i == 12 else [(centina(s, 1.55, 0.0, 3.25), None)]
        solido(MU, [(0, 0), (ln, 0), (ln, SPALTO), (0, SPALTO)], buchi, -1.1, 0.0, dove, urto=True)
        parapetto(i, p0, p1, interno[i], interno[(i + 1) % n])
    # cordone: gira tutto attorno, si ferma solo contro lo stemma di Porta Falsa
    e0, e1 = PORTA_E + 1.14, PORTA_E - 1.14
    prof = [(-0.02, CORD - 0.24)] + toro(CORD, 0.21, 6, 0.02) + [(-0.02, CORD + 0.24)]
    lungo = [(46.94, e0)] + MURO[3:] + MURO[:3] + [(46.96, e1)]
    tratto(CO, lungo, prof, -0.2)
    # toro di base sullo zoccolo: due tratti, fra le due porte
    zoc = [(0.0, 0.0), (0.20, 0.0), (0.18, 0.36)] + toro(0.55, 0.17, 5, 0.08) + [(0.0, 0.74)]
    ya, yb = PORTA_O - 3.45, PORTA_O + 3.45

    def su_ovest(y):
        (x0, y0), (x1, y1) = base[12], base[13]
        return (x0 + (x1 - x0) * (y - y0) / (y1 - y0), y)
    tratto(MU, [(46.95 + SCARPA, PORTA_E + 1.9)] + base[3:13] + [su_ovest(yb)], zoc, -0.15)
    tratto(MU, [su_ovest(ya)] + base[13:] + base[:3] + [(46.97 + SCARPA, PORTA_E - 1.9)], zoc, -0.15)
    # camminamento
    pianale(LA, interno, [scultura.allarga(FOSSO + CORPO, 0.04)], SPALTO - 0.5, SPALTO)
    urta_spalti(interno)
    # muretto verso il fossato, con il varco in cima alla rampa
    giri = FOSSO[1:]
    kit.set_origin()
    for (a, b) in zip(giri, giri[1:]):
        kit.set_frame(b, a)
        m = math.dist(a, b) / 2
        alto = 1.0
        kit.box(MA, -m, m, SPALTO - 0.02, SPALTO + alto - 0.12, -0.42, 0.0)
        kit.box(CO, -m, m, SPALTO + alto - 0.12, SPALTO + alto, -0.47, 0.05)
        urta_box(-m, m, SPALTO, SPALTO + alto, -0.42, 0.0)
    kit.set_frame(FOSSO[0], FOSSO[1])                                         # lato ovest, a sud dell'androne: la rampa arriva nell'ultimo pezzo
    m = math.dist(FOSSO[0], FOSSO[1]) / 2
    kit.set_frame(FOSSO[1], FOSSO[0])
    kit.box(MA, -m + 2.75, m, SPALTO - 0.02, SPALTO + 0.88, -0.42, 0.0)
    kit.box(CO, -m + 2.75, m, SPALTO + 0.88, SPALTO + 1.0, -0.47, 0.05)
    urta_box(-m + 2.75, m, SPALTO, SPALTO + 1.0, -0.42, 0.0)
    for a, b in ((CORPO[7], FOSSO[0]), (FOSSO[-1], CORPO[0]), (CORPO[6], CORPO[7]), (CORPO[5], CORPO[6])):   # blocco dell'androne
        kit.set_frame(b, a)
        m = math.dist(a, b) / 2
        kit.box(MA, -m, m, SPALTO - 0.02, SPALTO + 0.85, -0.40 if a != FOSSO[-1] else 0.0, 0.0 if a != FOSSO[-1] else 0.40)
        urta_box(-m, m, SPALTO, SPALTO + 0.85, -0.40, 0.0)


def urta_spalti(interno):
    pianale(LA, interno, [FOSSO + CORPO], SPALTO - 0.5, SPALTO, vista=False)


def parapetto(i, p0, p1, q0, q1):
    """parapetto a scarpa del lato i, interrotto dalle troniere."""
    ze, zi = cima(i)
    lf, ld = math.dist(p0, p1), math.dist(q0, q1)
    ux, uy = (p1[0] - p0[0]) / lf, (p1[1] - p0[1]) / lf
    fuori = lambda s: (p0[0] + ux * s, p0[1] + uy * s)
    inizio = (q0[0] - p0[0]) * ux + (q0[1] - p0[1]) * uy
    dentro_ = lambda s: (q0[0] + ux * (s - inizio), q0[1] + uy * (s - inizio))
    tagli = [(0.0, inizio)]
    for l, s, wf, wd in TRONIERE:
        if l == i:
            tagli += [(s - wf / 2, s - wd / 2), (s + wf / 2, s + wd / 2)]
    tagli.append((lf, inizio + ld))
    for k in range(len(tagli) - 1):
        (a, a1), (b, b1) = tagli[k], tagli[k + 1]
        vuoto = k % 2 == 1
        e, d = (9.35, 9.75) if vuoto else (ze, zi)
        pf = [fuori(a), fuori(b)]
        pd = [dentro_(b1), dentro_(a1)]
        z0 = SPALTO - 0.05
        v = [(*p, z0) for p in pf + pd] + [(*pf[0], e), (*pf[1], e), (*pd[0], d), (*pd[1], d)]
        f = [[3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]
        kit.add(MA, v, f)
        urta(v, f)
        if not vuoto:                                                          # orlo di pietra verso il camminamento
            sx, sy = -uy * 0.05, ux * 0.05
            g = [pd[1], pd[0], (pd[0][0] + sx, pd[0][1] + sy), (pd[1][0] + sx, pd[1][1] + sy)]
            kit.add(CO, [(*p, d - 0.16) for p in g] + [(*p, d + 0.015) for p in g], [[3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])


def su_lato(i, y=None, s=None):
    """piano di lavoro sul lato i della cortina (al filo del cordone); rende la x del punto di quota y in pianta, o a s metri dall'inizio."""
    p0, p1 = MURO[i], MURO[(i + 1) % len(MURO)]
    m = kit.set_frame(p0, p1)
    return (y - p0[1]) / (p1[1] - p0[1]) * 2 * m - m if y is not None else s - m


def porte_mura():
    # ---- Porta Reale: vano ad arco nel riquadro, cornice grande col toro, feritoie del ponte levatoio, stemma consumato
    x = su_lato(12, PORTA_O)
    f = lambda z: SCARPA * (1 - z / CORD)
    c = centina(x, 2.9, 0.0, 2.85)
    g = [(x - 1.87, 0.0), (x + 1.87, 0.0), (x + 1.87, 4.58), (x - 1.87, 4.58)]
    solido(CO, g, [(c, None)], -0.4, 0.34, urto=False)
    fascia(CO, x - 1.98, x + 1.98, [(0.34, 4.55), (0.42, 4.60), (0.44, 4.70), (0.30, 4.74)], -0.2)
    for l in (-1, 1):
        kit.box(MU, x + l * 3.18 - 0.22, x + l * 3.18 + 0.22, 0.0, 5.72, -0.2, 0.40)
        kit.box(MU, x + l * 2.78 - 0.18, x + l * 2.78 + 0.18, 0.0, 5.72, -0.2, 0.33)
        kit.box(CO, x + l * 3.0 - 0.52, x + l * 3.0 + 0.52, 0.0, 0.42, -0.2, 0.50)
        for z0, z1 in ((5.98, 8.52),):                                         # feritoie dei bolzoni
            kit.box(BU, x + l * 2.24 - 0.18, x + l * 2.24 + 0.18, z0, z1, -0.1, 0.105)
            for e in (-1, 1):
                kit.box(CO, x + l * 2.24 + e * 0.24 - 0.06, x + l * 2.24 + e * 0.24 + 0.06, z0, z1, -0.1, 0.17)
    tratti = [(0.30, 5.68)] + [(0.34 + 0.13 * math.cos(t), 5.86 + 0.14 * math.sin(t)) for t in (-1.4 + 0.56 * k for k in range(6))] + [(0.28, 6.02)]
    scultura.corsa(CO, [(x - 3.45, 0.0), (x + 3.45, 0.0)], tratti, -0.2)
    kit.box(CO, x - 1.55, x + 1.55, 4.86, 5.62, -0.1, 0.24)                    # lastra liscia sopra l'arco
    posa(SC, scultura.scolpisci("lcv_consumato", []), x, 6.90, 0.06, 1.38, kz=1.15)
    for l in (-1, 1):
        kit.box(CO, x + l * 1.28 - 0.32, x + l * 1.28 + 0.32, 7.62, 8.50, -0.1, 0.13)
    kit.box(MA, x - 0.94, x + 0.94, 7.62, 8.50, -0.1, 0.045)
    for l in (-1, 1):                                                          # battenti aperti contro lo stipite
        kit.box(PO, x + l * 1.36 - 0.05, x + l * 1.36 + 0.05, PAV, 3.1, -1.55, -0.35)
    # ---- Porta Falsa
    x = su_lato(2, PORTA_E)
    c = centina(x, 1.55, 0.0, 3.25)
    solido(CO, [(x - 1.12, 0.0), (x + 1.12, 0.0), (x + 1.12, 4.42), (x - 1.12, 4.42)], [(c, None)], -0.4, 0.36, urto=False)
    mostra(CO, c, 0.20, 0.36, 0.05, False)
    fascia(CO, x - 1.30, x + 1.30, [(0.33, 4.40), (0.40, 4.44), (0.42, 4.56), (0.33, 4.60)], -0.2)
    fascia(CO, x - 1.75, x + 1.75, [(0.20, 5.74), (0.30, 5.80), (0.34, 5.92), (0.50, 5.98), (0.52, 6.12), (0.15, 6.18)], -0.2)
    for l in (-1, 1):
        posa(SC, scultura.scolpisci("lcv_leone", []), x + l * 1.40, 5.52, 0.16, 0.8)
        kit.box(BU, x + l * 2.06 - 0.19, x + l * 2.06 + 0.19, 6.3, 7.95, -0.1, 0.085)
        for e in (-1, 1):
            kit.box(CO, x + l * 2.06 + e * 0.245 - 0.055, x + l * 2.06 + e * 0.245 + 0.055, 6.3, 7.95, -0.1, 0.15)
    kit.box(MU, x - 1.3, x + 1.3, 7.0, 10.6, -0.3, 0.05)
    arme(x, 7.62, 0.07, 1.0)
    for l in (-1,):
        kit.box(PO, x + l * 0.80 - 0.04, x + l * 0.80 + 0.04, PAV, 3.25, -1.9, -0.45)
    # mensole con le caditoie della cortina sud, il finestrone basso
    m = kit.set_frame(MURO[17], MURO[18])
    for k in range(13):
        x = -m + 4.25 + 5.33 * k
        d = SCARPA * 0.2
        for z0, z1, s in ((6.35, 6.65, 0.16), (6.65, 6.98, 0.30), (6.98, 7.26, 0.44)):
            for l in (-1, 1):
                kit.box(CO, x + l * 0.24 - 0.11, x + l * 0.24 + 0.11, z0, z1, -0.05, d + s)
        kit.box(CO, x - 0.42, x + 0.42, 7.26, 7.40, -0.05, d + 0.52)
        kit.box(BU, x - 0.24, x + 0.24, 7.42, 8.10, -0.05, d + 0.03)
        for l in (-1, 1):
            kit.box(CO, x + l * 0.32 - 0.08, x + l * 0.32 + 0.08, 7.40, 8.12, -0.05, d + 0.10)
        kit.box(CO, x - 0.42, x + 0.42, 8.10, 8.24, -0.05, d + 0.14)
    x = -m + 37.8
    c = centina(x, 2.1, 0.0, 0.55, 8, 0.55)
    kit.prism(BU, c, -0.1, SCARPA + 0.012)
    scultura.anello(CO, c, intorno(c, 0.18, False), [(0, 0.1), (0, SCARPA + 0.06), (1, SCARPA + 0.06), (1, 0.1)])
    for k in range(9):
        kit.tube(FE, (x - 0.92 + 0.23 * k, 0.02, SCARPA + 0.05), (x - 0.92 + 0.23 * k, 0.88 if 0 < k < 8 else 0.6, SCARPA + 0.05), 0.02, seg=4)
    # finestra bassa con inferriata del bastione di Santa Trinita'
    x = su_lato(15, s=19.0)
    c = rett(x, 1.3, 1.6, 3.5)
    d = SCARPA * 0.75
    kit.prism(BU, c, -0.1, d + 0.02)
    mostra(CO, c, 0.2, d - 0.05, 0.12)
    for k in range(5):
        kit.tube(FE, (x - 0.52 + 0.26 * k, 1.6, d + 0.06), (x - 0.52 + 0.26 * k, 3.5, d + 0.06), 0.022, seg=4)
    for z in (2.1, 2.6, 3.1):
        kit.tube(FE, (x - 0.65, z, d + 0.06), (x + 0.65, z, d + 0.06), 0.018, seg=4)
    # capperi sul cordone e nelle fughe, come nelle foto (cortina sud e bastioni)
    rng = random.Random(77)
    for i, quanti in ((17, 15), (15, 9), (14, 4), (12, 3), (18, 2), (19, 4), (2, 2)):
        m = kit.set_frame(MURO[i], MURO[(i + 1) % len(MURO)])
        for k in range(quanti):
            x = -m + 2 * m * (k + rng.uniform(0.2, 0.8)) / quanti
            if i in (12, 2) and abs(x - su_lato(i, PORTA_O if i == 12 else PORTA_E)) < 3.2:
                continue
            z = rng.choice((8.95, 9.0, 8.3, 9.9))
            posa(ER, scultura.scolpisci(rng.choice(("lcv_ciuffo", "lcv_ciuffo2")), []), x, z, 0.05, rng.uniform(0.7, 1.25), rng.choice((-1, 1)))


# ---- fossato -------------------------------------------------------------------------------------------------------------
def lato_fosso(a, b, z1, fori, mat, spesso=1.2, urto=True):
    """muro della cortina visto dal fossato fra a e b, nell'ordine di FOSSO (il fossato sta a sinistra di chi va da a verso b)."""
    m = kit.set_frame(b, a)
    z1 -= 0.03 if z1 == SPALTO else 0                                         # appena sotto il lastrico, se no le due facce lampeggiano
    solido(mat, [(-m, 0), (m, 0), (m, z1), (-m, z1)], fori(m) if callable(fori) else fori, -spesso, 0.0, urto=urto)
    return m


def fossato(sol):
    F = FOSSO
    # ---- nord e ovest: muri lisci con poche porte
    q = {}

    def nord(m):
        q["n"] = [centina(-m + 5.0, 1.5, 0.0, 2.1), centina(m - 6.0, 1.4, 0.0, 2.0), rett(0.0, 0.9, 3.0, 4.0), rett(-m + 14, 0.8, 3.2, 4.1)]
        return [(c, -0.45) for c in q["n"]]
    lato_fosso(F[11], F[12], SPALTO, nord, MR)
    for c in q["n"][:2]:
        porta(c, 0, -0.45, 0.18, 0.05)
    for c in q["n"][2:]:
        finestra(c, 0, -0.45, 0.14)
    for i in (9, 10):
        lato_fosso(F[i], F[i + 1], SPALTO, [], MR)
    lato_fosso(F[12], F[13], SPALTO, [], MR)

    def ovest(m):                                                             # a nord dell'androne: tre arcate cieche con le porte
        q["o"] = [centina(-m + 5 + 6.4 * k, 3.4, 0.0, 2.3) for k in range(4)]
        return [(c, -0.7) for c in q["o"]]
    m = lato_fosso(F[13], F[14], SPALTO, ovest, MR)
    for k, c in enumerate(q["o"]):
        xc = -m + 5 + 6.4 * k
        mostra(CO, c, 0.28, 0, 0.04, False)
        porta(centina(xc, 1.2, PAV, 1.75, 8), -0.66, 0.02, 0.12, 0.03)
    # ---- ovest, a sud dell'androne
    m = lato_fosso(F[0], F[1], SPALTO, lambda m: [(centina(4.5, 1.5, 0.0, 2.0), -0.4), (rett(0.0, 0.9, 3.6, 4.6), -0.4)], MR)
    porta(centina(4.5, 1.5, 0.0, 2.0), 0, -0.4, 0.18)
    finestra(rett(0.0, 0.9, 3.6, 4.6), 0, -0.4, 0.14)
    # ---- sud: beccatelli, arcone, nicchie
    pezzi = [(F[1], F[2], 6.6), (F[2], F[3], 0.0), (F[3], F[4], 0.0)]
    for a, b, salta in pezzi:
        L_ = math.dist(a, b)
        fori, extra = [], None
        if b == F[4]:
            extra = L_ / 2 - 9.0
            fori = [(centina(extra, 5.2, 0.0, 2.4, 14), -1.6), (rett(extra - 5.6, 1.5, 0.7, 2.0), -0.6), (rett(extra - 9.5, 1.1, 0.5, 1.5), -0.5)]
        m = kit.set_frame(b, a)
        solido(MU, [(-m, 0), (m, 0), (m, SPALTO - 0.03), (-m, SPALTO - 0.03)], fori, -1.8, 0.0, urto=True)
        if extra is not None:
            mostra(CO, centina(extra, 5.2, 0.0, 2.4, 14), 0.35, 0.0, 0.05, False)
            for dx, z, w, h in ((-1.5, 0.0, 0.9, 0.5), (-0.5, 0.0, 0.7, 0.85), (0.6, 0.0, 1.0, 0.45), (1.6, 0.0, 0.6, 0.7), (0.1, 0.5, 0.6, 0.35)):       # pezzi di pietra lavorata
                kit.box(PI, extra + dx - w / 2, extra + dx + w / 2, z, z + h, -1.5, -0.75)
        beccatelli(CO, -m, m - salta, 7.35, 8.25, SPALTO + 1.0, 0.55, 0.84, MU)
        kit.box(CO, -m, m - salta, SPALTO + 0.96, SPALTO + 1.10, -0.44, 0.62)
    lato_fosso(F[4], F[5], SPALTO, [(centina(-0.9, 2.6, 0.0, 2.6), -0.9)], MR)
    porta(centina(-0.9, 2.6, 0.0, 2.6), 0, -0.9, 0.2)
    lato_fosso(F[5], F[6], SPALTO, [], MR)
    casermette()
    lato_fosso(F[7], F[8], SPALTO, [], MR)
    m = lato_fosso(F[8], F[9], SPALTO, [(centina(0.0, 1.5, 0.0, 2.1), -0.4)], MR)
    porta(centina(0.0, 1.5, 0.0, 2.1), 0, -0.4, 0.18)
    rampa(sol)
    # tettoia rossa contro il muro nord
    a, b = (25.6, 45.5), (4.2, 44.4)
    m = kit.set_frame(b, a)                                                   # guarda a sud
    fin = [rett(-m + 2.6 + 4.05 * k, 1.1, 1.3, 2.7) for k in range(5)]
    fin[2] = rett(-m + 2.6 + 8.1, 1.4, 0.0, 2.6)
    solido(IN, [(-m, 0), (m, 0), (m, 3.3), (-m, 3.3)], [(c, 4.75) for c in fin], 4.6, 5.0, urto=True)
    for k, c in enumerate(fin):
        infisso(c, 4.82, (0.6,))
    for l in (-1, 1):
        kit.wedge(IN, l * m - (0.35 if l > 0 else 0), l * m + (0.35 if l < 0 else 0), [(0.0, 0.0), (4.7, 0.0), (4.7, 3.3), (0.0, 5.0)])
        urta_box(min(l * m, l * (m - 0.35)), max(l * m, l * (m - 0.35)), 0, 3.3, 0, 4.7)
    kit.wedge(TG, -m - 0.25, m + 0.25, [(-0.02, 4.98), (5.35, 3.18), (5.35, 3.34), (-0.02, 5.16)])
    # vasche di pietra (lucernari dei sotterranei) nel fossato sud ed est
    for x, y, gg in ((-22, -33.4, -16), (-8, -38.0, -17), (6, -42.6, -17), (18, -46.4, -17), (28.2, -28, 90), (28.2, 4, 90)):
        t = math.radians(gg)
        kit.set_frame((x - math.cos(t), y - math.sin(t)), (x + math.cos(t), y + math.sin(t)))
        c = rett(0, 2.6, -0.9, 0.9)
        solido(MU, c, [(rett(0, 1.9, -0.55, 0.55), 0.45)], 0.0, 0.85, lambda u, w, h: kit.P(u, h, w), urto=False)
        kit.box(FE, -0.95, 0.95, 0.60, 0.63, -0.55, 0.55)
        urta_box(-1.3, 1.3, 0, 0.85, -0.9, 0.9)


def casermette():
    """lato est del fossato: due file di arcate tamponate, le finestrelle sopra e il voltone di Porta Falsa."""
    a, b = FOSSO[6], FOSSO[7]
    m = kit.set_frame(b, a)                                                   # guarda a ovest: x cresce verso sud
    yx = lambda y: (b[1] - y) - m
    xp = yx(PORTA_E)
    archi, alte = [], []
    for k in range(7):
        archi.append(yx(29.4 - 5.32 * k))
    for k in range(5):
        archi.append(yx(-17.6 - 5.75 * k))
    fori = [(centina(x, 3.7, 0.0, 2.35, 12), -0.75) for x in archi]
    alte = [rett(x + 0.3, 0.75, 6.2, 7.3) for x in archi]
    fori += [(c, -0.4) for c in alte] + [(centina(xp, 3.7, 0.0, 2.75, 12), None)]
    solido(MR, [(-m, 0), (m, 0), (m, SPALTO), (-m, SPALTO)], fori, -1.2, 0.0, urto=True)
    for k, x in enumerate(archi):
        c = centina(x, 3.7, 0.0, 2.35, 12)
        mostra(MQ, c, 0.30, 0.0, 0.05, False)
        kit.prism(IN, c, -0.80, -0.55)
        if k % 3 == 1:
            finestra(rett(x, 1.3, 1.2, 2.5), -0.55, 0.04, 0.10)
        else:
            porta(rett(x - 0.5, 1.05, PAV, 2.3), -0.55, 0.04, 0.10)
            finestra(rett(x + 0.85, 0.6, 1.3, 2.1), -0.55, 0.04, 0.0, sotto=False, traversa=())
    for c in alte:
        finestra(c, 0.0, -0.4, 0.0, traversa=(0.5,))
    mostra(CO, centina(xp, 3.7, 0.0, 2.75, 12), 0.42, 0.0, 0.07, False)
    for x in (yx(31.9), yx(-7.3), yx(-15.2), yx(-44.0)):
        pluviale(x, 0.1, 8.6)


def rampa(sol):
    """dalla corte del fossato sud agli spalti, lungo la cortina: gradoni bassi e muretto."""
    a, b = FOSSO[1], FOSSO[2]
    m = kit.set_frame(b, a)                                                   # guarda a nord; x cresce verso ovest
    x0, x1, w = m - 27.6, m, 2.65
    n = 44
    prof = [(x0, 0.0)]
    for k in range(n):
        x, z = x0 + (x1 - x0) * k / n, (SPALTO - PAV) * (k + 1) / n + PAV
        prof += [(x, z - 0.0), (x + (x1 - x0) / n, z)]
    prof += [(x1, 0.0)]
    solido(PV, prof, [], 0.0, w, urto=False)
    solido(MU, [(x0, 0.0), (x1, 0.0), (x1, SPALTO), (x1 - 0.01, SPALTO), (x0, PAV)], [], 0.0, w, vista=False, urto=True)
    xf = x1 + 0.86                                                             # fino al muro ovest, che non è a squadra con la rampa
    muretto = [(x0 - 0.5, 0.0), (xf, 0.0), (xf, SPALTO + 1.0), (x1 - 1.2, SPALTO + 1.0), (x0, 1.0), (x0 - 0.5, 1.0)]
    solido(MA, muretto, [], w - 0.02, w + 0.35, urto=True)
    cop = [(x0 - 0.55, 1.0), (x0, 1.0), (x1 - 1.2, SPALTO + 1.0), (xf, SPALTO + 1.0), (xf, SPALTO + 1.13), (x1 - 1.22, SPALTO + 1.13), (x0 - 0.02, 1.13), (x0 - 0.55, 1.13)]
    solido(CO, cop, [], w - 0.07, w + 0.40, urto=False)
    q = kit.P(x1 - 0.02, 0.0, w + 0.02)                                       # pianerottolo: chiude lo spicchio fra l'ultimo gradone e il muro ovest
    (ax, ay), (bx, by) = FOSSO[1], FOSSO[0]
    k = (w + 0.36) / math.dist((ax, ay), (bx, by))
    spicchio = [(ax - 0.1, ay - 0.1), (q[0], q[1]), (ax + (bx - ax) * k - 0.1, ay + (by - ay) * k)]
    pianale(MU, spicchio, [], 0.0, SPALTO - 0.25)
    pianale(PV, spicchio, [], SPALTO - 0.25, SPALTO)
    urta_prisma(spicchio, 0.0, SPALTO)


# ---- androne e passaggi --------------------------------------------------------------------------------------------------
def volta(mat, w, zs, alza, zt, y0, y1, n=12, xc=0.0):
    """volta a botte come solido pieno: luce w, imposta zs, freccia alza, estradosso piano a zt; da d = y0 a y1."""
    c = [(xc - w / 2 - 0.3, zs), (xc - w / 2, zs)] + [(xc + w / 2 * math.cos(t), zs + alza * math.sin(t)) for t in (math.pi * (1 - i / n) for i in range(1, n))] + [(xc + w / 2, zs), (xc + w / 2 + 0.3, zs), (xc + w / 2 + 0.3, zt), (xc - w / 2 - 0.3, zt)]
    solido(mat, c, [], y0, y1, urto=False)


def muro_int(mat, a, b, zt, fori, spesso=0.5, dietro=True):
    """parete interna fra a e b, la stanza a destra di chi va da a verso b; fori = [(contorno, fondo)] con x dal centro."""
    m = kit.set_frame(a, b)
    solido(mat, [(-m, 0), (m, 0), (m, zt), (-m, zt)], fori, -spesso, 0.0, urto=True)
    return m


def sale(sol):
    """androne, sala, stanza verso il cortile e i due varchi sul fossato."""
    y, zt = PORTA_O, 6.7
    for a, b in (((-46.4, y + 1.95), (-50.6, y + 1.95)), ((-50.6, y - 1.95), (-46.4, y - 1.95))):
        muro_int(AN, b, a, zt, [])
    kit.set_frame((-48.5, y + 1), (-48.5, y - 1))
    volta(AN, 3.9, 2.80, 1.75, zt, -2.1, 2.15)
    # sala
    X0, X1, Y0, Y1 = -46.4, -33.0, -10.5, -3.4
    m = muro_int(AN, (X0, Y1), (X1, Y1), zt, [(centina(-39.6 - (X0 + X1) / 2, 3.0, 0.0, 2.6), None)])          # nord, col varco
    mostra(CO, centina(-39.6 - (X0 + X1) / 2, 3.0, 0.0, 2.6), 0.28, 0, 0.06, False)
    m = muro_int(AN, (X1, Y0), (X0, Y0), zt, [(centina((X0 + X1) / 2 + 40.9, 2.6, 0.0, 2.5), None)])           # sud, col varco
    mostra(CO, centina((X0 + X1) / 2 + 40.9, 2.6, 0.0, 2.5), 0.28, 0, 0.06, False)
    xc = (Y0 + Y1) / 2
    muro_int(AN, (X0, Y0), (X0, Y1), zt, [(centina(y - xc, 3.9, 0.0, 2.80, 12, 0.9), None)], 0.4)
    kit.set_frame(((X0 + X1) / 2, xc + 1), ((X0 + X1) / 2, xc - 1))
    volta(AN, Y1 - Y0, 4.15, 2.15, zt, -6.7, 6.7, 16)
    for l in (-1, 1):
        fascia(CO, -6.7, 6.7, [(0.02, 4.12), (0.10, 4.16), (0.12, 4.26), (0.02, 4.30)]) if kit.set_frame(*(((X0, Y1), (X1, Y1)) if l > 0 else ((X1, Y0), (X0, Y0)))) else None
    kit.set_frame((X0, 0), (X0, 1))
    # arco verso la stanza
    muro_int(AN, (X1, Y1), (X1, Y0), zt, [(centina(-(-6.1 - xc), 4.0, 0.0, 2.5, 12), None)], 0.75)
    mostra(CO, centina(-(-6.1 - xc), 4.0, 0.0, 2.5, 12), 0.32, 0, 0.07, False)
    # stanza verso il cortile: x -32,2..-25,5, y -8,2..-0,2
    X2, X3, Y2, Y3 = -32.25, -25.5, -8.2, -0.2
    muro_int(AN, (X2, Y3), (X3, Y3), zt, [(centina(-1.6, 1.3, PAV, 2.0), -0.3), (rett(1.6, 1.0, 1.4, 2.6), -0.3)], 0.45)
    porta(centina(-1.6, 1.3, PAV, 2.0), 0, -0.3, 0.16)
    finestra(rett(1.6, 1.0, 1.4, 2.6), 0, -0.3, 0.14)
    muro_int(AN, (X3, Y2), (X2, Y2), zt, [(centina(0.6, 1.4, PAV, 2.0), -0.3)], 0.45)
    porta(centina(0.6, 1.4, PAV, 2.0), 0, -0.3, 0.16)
    muro_int(AN, (X2, Y2), (X2, -8.1), zt, [], 0.4)
    kit.set_frame((X2, (Y2 + Y3) / 2), (X3, (Y2 + Y3) / 2))
    volta(AN, X3 - X2, 4.55, 1.8, zt, -4.0, 4.0, 14)
    # varco nord: galleria fino al fossato (x -41,2..-38)
    for a, b in (((-41.1, Y1 + 0.5), (-41.1, 5.0)), ((-38.1, 5.0), (-38.1, Y1 + 0.5))):
        muro_int(AN, a, b, 5.6, [], 0.4)
    kit.set_frame((-41.1, 1), (-38.1, 1))
    volta(AN, 3.0, 2.6, 1.5, 5.6, -4.3, 4.0)
    # testate del blocco dell'androne sul fossato
    m = kit.set_frame(CORPO[0], FOSSO[-1])
    xv = lambda x: (CORPO[0][0] - x) * 1.005 - m
    c = centina(xv(-39.6), 3.0, 0.0, 2.6)
    solido(MR, [(-m, 0), (m, 0), (m, SPALTO), (-m, SPALTO)], [(c, None), (rett(-m + 1.2, 0.9, 5.4, 6.5), -0.3)], -0.8, 0.0, urto=True)
    mostra(CO, c, 0.3, 0, 0.06, False)
    finestra(rett(-m + 1.2, 0.9, 5.4, 6.5), 0, -0.3, 0.12)
    m = kit.set_frame(FOSSO[0], CORPO[7])
    c = centina(-40.9 - (FOSSO[0][0] + CORPO[7][0]) / 2, 2.6, 0.0, 2.5)
    solido(MR, [(-m, 0), (m, 0), (m, SPALTO), (-m, SPALTO)], [(c, None)], -0.55, 0.0, urto=True)
    mostra(CO, c, 0.3, 0, 0.06, False)
    for a, b, f in ((CORPO[7], CORPO[6], 1), (CORPO[6], CORPO[5], 0)):         # blocco basso accanto
        m = kit.set_frame(a, b)
        c = [rett(-1.6, 1.0, 2.0, 3.4), centina(1.9, 1.1, 0.0, 1.9)] if f else [rett(0.0, 0.9, 4.6, 5.8)]
        solido(MR, [(-m, 0), (m, 0), (m, SPALTO), (-m, SPALTO)], [(k, -0.35) for k in c], -0.8, 0.0, urto=True)
        finestra(c[0], 0, -0.35, 0.14)
        if f:
            porta(c[1], 0, -0.35, 0.16)
    # ---- galleria di Porta Falsa: x 34,8..46, y -13,2..-9,6 (poi stretta fino alla porta)
    y = PORTA_E
    for a, b in (((34.6, y + 1.85), (43.0, y + 1.85)), ((43.0, y - 1.85), (34.6, y - 1.85))):
        muro_int(MR, a, b, 5.6, [], 0.5)
    muro_int(MR, (43.0, y + 1.85), (43.0, y - 1.85), 5.6, [(centina(0.0, 1.55, 0.0, 3.25), None)], 3.0)
    kit.set_frame((38.8, y + 1), (38.8, y - 1))
    volta(MR, 3.7, 2.75, 1.85, 5.6, -4.25, 4.25)


# ---- corpo interno: facciate sul fossato ---------------------------------------------------------------------------------
def finestra_rinascimento(x, d=0.0, z0=11.35, w=0.95, h=1.62, mat=CO):
    """finestrella ad arco col suo riquadro, la cornice e la mensola (piano alto della facciata sud)."""
    c = centina(x, w, z0, z0 + h - w / 2, 8)
    infisso(c, d - 0.36, (0.6,), True)
    kit.box(mat, x - 0.93, x - w / 2 - 0.09, z0 - 0.02, z0 + 2.0, d - 0.05, d + 0.09)
    kit.box(mat, x + w / 2 + 0.09, x + 0.93, z0 - 0.02, z0 + 2.0, d - 0.05, d + 0.09)
    e = [(x - w / 2 - 0.09, z0 + h - w / 2)] + [(x + (w / 2 + 0.09) * math.cos(t), z0 + h - w / 2 + (w / 2 + 0.09) * math.sin(t)) for t in (math.pi * (1 - i / 8) for i in range(1, 8))] + [(x + w / 2 + 0.09, z0 + h - w / 2), (x + w / 2 + 0.09, z0 + 2.0), (x - w / 2 - 0.09, z0 + 2.0)]
    kit.prism(mat, e, d - 0.05, d + 0.06)
    mostra(mat, c, 0.10, d + 0.0, 0.10)
    fascia(mat, x - 1.0, x + 1.0, [(0.08, z0 + 1.98), (0.14, z0 + 2.04), (0.20, z0 + 2.20), (0.30, z0 + 2.26), (0.31, z0 + 2.38), (0.05, z0 + 2.44)], d=d)
    fascia(mat, x - 0.98, x + 0.98, [(0.04, z0 - 0.42), (0.13, z0 - 0.34), (0.15, z0 - 0.20), (0.26, z0 - 0.14), (0.27, z0 - 0.02), (0.02, z0 + 0.02)], d=d)
    for l in (-1, 1):
        kit.box(mat, x + l * 0.74 - 0.10, x + l * 0.74 + 0.10, z0 - 0.72, z0 - 0.40, d - 0.05, d + 0.12)
    return c


def merli(mat, x0, x1, tagli, z0, ze, zi, prof, wf=1.1):
    """parapetto a scarpa con le troniere, al filo della facciata."""
    q = [(x0, x0)] + [(x + l * wf / 2, x + l * wf * 0.32) for x in tagli for l in (-1, 1)] + [(x1, x1)]
    for k in range(len(q) - 1):
        (a, a1), (b, b1) = q[k], q[k + 1]
        e, i = (ze - 1.62, ze - 1.62) if k % 2 else (ze, zi)
        v = [kit.P(x, z0, d) for x, d in ((a, 0), (b, 0), (b1, -prof), (a1, -prof))] + [kit.P(a, e, 0), kit.P(b, e, 0), kit.P(b1, i, -prof), kit.P(a1, i, -prof)]
        f = [[3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]
        kit.add(mat, v, f)
        urta(v, f)


def corpo_fuori(sol):
    rng = random.Random(5)
    # ---- sud: da A a B, 54 m; gli ultimi 12,5 sono la Torre Mozza
    m = kit.set_frame(A, B)
    s = lambda v: v - m
    fin = [s(5.6 + 7.37 * k) for k in range(7)]
    basse = [(centina(s(v), 1.5, 0.0, 2.1), 1) if t else (rett(s(v), 1.2, 1.6, 3.0), 0) for v, t in ((4, 0), (11, 0), (17.5, 1), (25, 0), (32, 0), (38, 1), (45, 0), (50.5, 0))]
    medie = [rett(s(v), 1.15, 6.0, 7.9) for v in (9.3, 16.7, 24.0, 31.4, 38.8, 46.2)]
    fori = [(centina(x, 0.95, 11.35, 12.495, 8), -0.42) for x in fin] + [(c, -0.35) for c, _ in basse] + [(c, -0.35) for c in medie]
    solido(MC, [(-m, 0), (m, 0), (m, 15.6), (-m, 15.6)], fori, -0.9, 0.0, urto=False)
    for x in fin:
        finestra_rinascimento(x)
    for c, t in basse:
        porta(c, 0, -0.35, 0.18) if t else finestra(c, 0, -0.35, 0.16)
    for c in medie:
        finestra(c, 0, -0.35, 0.15)
    marca = [(0.0, 15.38), (0.14, 15.46), (0.17, 15.60), (0.12, 15.72), (0.0, 15.76)]
    fascia(CO, -m, m, marca)
    xt = s(41.55)
    merli(MA, -m, xt - 0.75, [s(8.7), s(20.3), s(31.4)], 15.55, 17.95, 18.35, 2.6)
    kit.box(MA, xt - 0.75, xt, 15.55, 16.3, -2.6, 0.0)
    for x in (s(14.5), s(39.5)):
        pluviale(x, 0.1, 15.1)
    # ---- Torre Mozza
    u = ((B[0] - A[0]) / (2 * m), (B[1] - A[1]) / (2 * m))
    lt = 12.45
    T = [(B[0] - u[0] * lt, B[1] - u[1] * lt), B, (B[0] + 3.85, B[1] + 12.45), (B[0] - u[0] * lt + 3.75, B[1] - u[1] * lt + 12.2)]
    kit.set_origin()
    pianale(MA, T, [scultura.allarga(T, -1.7)], 15.6, 22.55)
    pianale(LA, scultura.allarga(T, -1.6), [], 20.3, 20.6)
    urta_prisma(T, 15.0, 22.55)
    giro(CO, T, [(0.0, 15.38), (0.14, 15.46), (0.17, 15.60), (0.12, 15.72), (0.0, 15.76)], -0.1)
    # arcone verso il tetto (nicchia) e finestrella
    k = kit.set_frame(T[2], T[3])
    c = centina(0.4, 3.4, 15.9, 18.3, 12)
    kit.prism(BU, c, -0.1, 0.02)
    mostra(CO, c, 0.35, 0.0, 0.10, False)
    # ---- ovest: tre lati storti
    for a, b, f in ((( -31.5, -17.0), (-35.2, -25.1), 1), ((-25.6, -6.6), (-31.5, -17.0), 0)):
        k = kit.set_frame(a, b)
        z0 = 0.0 if f else SPALTO - 0.3
        cc = [centina(1.6, 0.95, 11.35, 12.495, 8)] if f else [rett(0.0, 1.1, 10.6, 12.4)]
        solido(MC, [(-k, z0), (k, z0), (k, 15.6), (-k, 15.6)], [(c, -0.42) for c in cc], -0.9, 0.0, urto=False)
        if f:
            finestra_rinascimento(1.6)
        else:
            finestra(cc[0], 0, -0.42, 0.16)
        fascia(CO, -k, k, marca)
        merli(MA, -k, k, [], 15.55, 17.95, 18.35, 2.2)
        if not f:                                                             # porta sugli spalti
            c = rett(-3.2, 1.2, SPALTO, SPALTO + 2.3)
            kit.box(PO, -3.8, -2.6, SPALTO, SPALTO + 2.3, -0.1, 0.03)
            mostra(CO, c, 0.16, 0.0, 0.08, False)
    # ---- est: quattro lati
    E = [B, (23.1, -19.2), (21.9, -18.7), (22.4, -10.2), (24.5, 23.3)]
    k = kit.set_frame(E[0], E[1])
    tor = -k + 6.2
    f1 = [centina(tor, 1.55, 5.6, 7.6, 10), centina(tor, 0.95, 11.35, 12.495, 8), rett(k - 6.4, 1.25, 8.3, 10.9), rett(k - 2.0, 1.05, 8.4, 10.6), centina(-2.6, 1.4, 0.0, 2.1), rett(1.6, 0.35, 11.8, 12.5),
          rett(k - 4.0, 1.0, 3.0, 4.6)]
    solido(MC, [(-k, 0), (k, 0), (k, 15.6), (-k, 15.6)], [(c, -0.42) for c in f1], -0.9, 0.0, urto=False)
    finestra_rinascimento(tor)
    finestra(f1[0], 0, -0.42, 0.24, 0.10)
    fascia(CO, tor - 1.35, tor + 1.35, [(0.05, 9.0), (0.14, 9.06), (0.18, 9.24), (0.30, 9.30), (0.31, 9.42), (0.03, 9.48)])
    kit.box(CO, tor - 1.15, tor + 1.15, 8.72, 9.02, -0.05, 0.08)
    for c in f1[2:4]:
        finestra(c, 0, -0.42, 0.0, traversa=(0.33, 0.66))
    porta(f1[4], 0, -0.42, 0.2)
    infisso(f1[5], -0.36, (), False)
    finestra(f1[6], 0, -0.42, 0.14)
    fascia(CO, -k, k, marca)
    merli(MA, -k + 12.95, k, [k - 4.6], 15.55, 17.6, 17.95, 2.0)
    pluviale(k - 0.4, 0.1, 15.1)
    k = kit.set_frame(E[1], E[2])
    solido(MC, [(-k, 0), (k, 0), (k, 17.5), (-k, 17.5)], [], -0.6, 0.0, urto=False)
    k = kit.set_frame(E[2], E[3])
    c = [centina(0.4, 2.4, 0.0, 2.6), rett(-2.2, 1.1, 8.4, 10.6), rett(2.0, 1.1, 8.4, 10.6), rett(2.0, 0.9, 12.4, 13.8)]
    solido(MC, [(-k, 0), (k, 0), (k, 17.2), (-k, 17.2)], [(q, -0.42) for q in c], -0.9, 0.0, urto=False)
    porta(c[0], 0, -0.42, 0.22)
    for q in c[1:]:
        finestra(q, 0, -0.42, 0.0, traversa=(0.33, 0.66))
    k = kit.set_frame(E[3], E[4])
    yx = lambda y: y - (E[3][1] + E[4][1]) / 2
    v = centina(yx(-3.6), 3.0, 0.0, 2.7)
    file = [yx(q) for q in (3.4, 8.6, 13.8, 19.0)]
    c = [centina(x, 1.15, 5.0, 6.6, 8) for x in file] + [rett(x, 1.15, 9.0, 11.2) for x in file + [yx(-3.6), yx(-7.8)]] + [rett(x, 0.95, 12.6, 14.0) for x in (file[0], file[2], yx(-3.6))]
    b = [rett(yx(q), 1.1, 1.3, 2.7) for q in (0.8, 5.8, 11.2)] + [centina(yx(16.4), 1.5, 0.0, 2.1), centina(yx(21.2), 1.3, 0.0, 2.0)]
    solido(MC, [(-k, 0), (k, 0), (k, 17.2), (-k, 17.2)], [(q, -0.42) for q in c + b] + [(v, None)], -0.9, 0.0, urto=False)
    mostra(CO, v, 0.32, 0, 0.07, False)
    for q in c + b[:3]:
        finestra(q, 0, -0.42, 0.0, traversa=(0.33, 0.66))
    for q in b[3:]:
        porta(q, 0, -0.42, 0.18)
    for x in (yx(-9.6), yx(1.9), yx(22.6)):
        pluviale(x, 0.1, 16.3)
    kit.set_origin()
    tratto(CO, E[2:5] + [(18.1, 23.0)], [(0.0, 16.86), (0.10, 16.92), (0.14, 17.08), (0.22, 17.12), (0.22, 17.26), (0.0, 17.32)], -0.3)
    k = kit.set_frame(E[4], (18.1, 23.0))
    solido(MC, [(-k, 0), (k, 0), (k, 17.2), (-k, 17.2)], [(rett(0, 1.1, 9.0, 11.2), -0.42)], -0.9, 0.0, urto=False)
    finestra(rett(0, 1.1, 9.0, 11.2), 0, -0.42)
    # ---- ala nord e corpo ovest
    k = kit.set_frame((4.4, 29.7), (-32.2, 28.5))
    c = [rett(-k + 5 + 6.5 * j, 1.1, 5.6, 7.2) for j in range(5)] + [centina(-k + 8.2 + 11 * j, 1.4, 0.0, 2.1) for j in range(3)] + [rett(-k + 3.4 + 11 * j, 0.9, 1.6, 2.7) for j in range(3)]
    solido(MC, [(-k, 0), (k, 0), (k, 10.6), (-k, 10.6)], [(q, -0.4) for q in c], -0.8, 0.0, urto=False)
    for q in c[:5] + c[8:]:
        finestra(q, 0, -0.4, 0.0)
    for q in c[5:8]:
        porta(q, 0, -0.4, 0.18)
    O = [(-32.2, 28.5), (-33.2, 15.0), (-31.7, 14.9), (-32.2, 10.7), (-35.4, 11.0), (-36.0, 5.7)]
    for i, (a, b) in enumerate(zip(O, O[1:])):
        k = kit.set_frame(a, b)
        c = [rett(-2.8, 1.1, 5.6, 7.2), rett(2.4, 1.1, 5.6, 7.2), centina(0, 1.3, 0.0, 2.0)] if i == 0 else [rett(0, 1.0, 5.4, 6.9)] if i == 4 else []
        solido(MR if i else MC, [(-k, 0), (k, 0), (k, 10.6), (-k, 10.6)], [(q, -0.4) for q in c], -0.8, 0.0, urto=False)
        for q in c:
            (porta if len(q) > 4 else finestra)(q, 0, -0.4, 0.16)
    kit.set_frame((-36.0, 5.7), (-36.0, 0.3))
    solido(MC, [(-2.7, SPALTO - 0.4), (2.7, SPALTO - 0.4), (2.7, 10.6), (-2.7, 10.6)], [], -0.6, 0.0, urto=False)
    k = kit.set_frame((-36.0, 0.3), (-25.3, 0.3))
    solido(MC, [(-k, SPALTO - 0.4), (k, SPALTO - 0.4), (k, 10.6), (-k, 10.6)], [], -0.6, 0.0, urto=False)
    tratto(CO, [(4.3, 29.7)] + O + [(-36.0, 0.3), (-25.3, 0.3)], [(0.0, 10.42), (0.12, 10.50), (0.13, 10.66), (0.0, 10.72)], -0.4)
    # cosa si tocca del corpo interno, senza dettagli
    for poli, z in ((([A, B, E[1], E[2], (21.9, -10.2), (12.0, -10.4), (11.0, -13.9), (4.9, -13.9), (-24.4, -6.6), (-31.5, -17.0)]), 15.6),
                    ([E[4], (18.1, 23.0), (18.1, 20.65), (11.7, 20.65), (11.1, -2.05), (22.9, -2.05)], 17.2),
                    ([(22.3, -10.6), (22.4, -5.15), (10.9, -5.15), (10.7, -13.9), (12.0, -10.6)], 17.2),
                    ([(4.4, 29.7), (-32.2, 28.5), (-33.2, 15.0), (-21.4, 15.0), (-21.4, 20.2), (4.4, 20.2)], 10.6),
                    ([(-33.2, 15.0), (-36.0, 11.0), (-36.0, 0.3), (-23.4, 0.3), (-21.6, 15.0)], 10.6)):
        urta_prisma(poli, 0.0, z)
    urta_prisma([(10.9, -5.3), (22.8, -5.3), (22.8, -1.9), (10.9, -1.9)], 5.5, 17.2)


def urta_prisma(poli, z0, z1):
    v, f = taglia(poli, [])
    n = len(poli)
    a, b = [(x, y, z0) for x, y in v], [(x, y, z1) for x, y in v]
    o = len(v)
    lati = [(*p, z) for z in (z0, z1) for p in poli]
    urta(*_salda(a + b + lati, [t[::-1] for t in f] + [[i + o for i in t] for t in f] + [[2 * o + i, 2 * o + (i + 1) % n, 2 * o + n + (i + 1) % n, 2 * o + n + i] for i in range(n)]))


def tetti():
    # lastrici: ala sud (con la pendenza verso il cortile), est, nord, cappella
    pianale(LA, [(-35.0, -24.9), (4.4, -37.6), (7.6, -28.0), (16.9, -30.6), (22.9, -19.3), (21.9, -18.8), (22.1, -13.9), (4.8, -13.9), (-24.2, -6.7), (-31.2, -17.0)], [], 14.6, 15.05)
    pianale(LA, [(22.2, -13.9), (22.4, -10.2), (24.4, 23.2), (18.1, 22.9), (18.1, 20.65), (11.8, 20.65), (10.8, -13.9)], [], 16.6, 17.02)
    pianale(LA, [(-3.6, 29.35), (-32.1, 28.4), (-33.0, 15.0), (-21.5, 15.0), (-21.3, 20.3), (-3.8, 20.3)], [], 9.7, 10.1)
    pianale(LA, [(4.4, 29.6), (-3.6, 29.35), (-3.8, 20.3), (4.4, 20.3)], [], 8.1, 8.5)                       # verso la torre il tetto e' piu' basso
    k = kit.set_frame((-3.8, 20.25), (-3.6, 29.3))
    kit.box(MC, -k, k, 8.2, 10.55, -0.5, 0.0)
    kit.box(CO, -k, k, 10.55, 10.70, -0.55, 0.06)
    pianale(LA, [(-33.0, 15.1), (-31.6, 14.9), (-32.1, 10.8), (-35.3, 11.0), (-35.9, 5.7), (-35.9, 0.4), (-23.3, 0.4), (-21.6, 15.1)], [], 9.5, 9.9)
    # gradino fra tetto sud e tetto est
    k = kit.set_frame((10.7, -13.9), (22.2, -13.9))
    kit.box(MC, -k, k, 14.9, 17.4, -0.5, 0.0)
    kit.box(CO, -k, k, 17.4, 17.52, -0.55, 0.06)
    kit.set_origin()
    # comignoli, sfiati e lucernari sul tetto sud ed est, come nell'ortofoto
    for x, y, w, h, z in ((-22.0, -14.5, 0.9, 1.3, 15.05), (-14.5, -17.5, 0.7, 0.8, 15.05), (-9.0, -21.5, 1.0, 0.7, 15.05), (-5.5, -22.6, 1.0, 0.7, 15.05), (-19.5, -22.0, 0.8, 0.9, 15.05),
                          (4.0, -19.0, 0.9, 1.1, 15.05), (16.5, 12.5, 0.7, 0.9, 17.02), (18.2, 11.5, 0.7, 0.9, 17.02), (16.0, 5.5, 0.8, 0.7, 17.02), (18.8, 2.0, 0.7, 0.9, 17.02), (17.2, -6.0, 0.9, 1.0, 17.02)):
        kit.box(MU, x - w / 2, x + w / 2, z, z + h, -y - w / 2, -y + w / 2)
        kit.box(CO, x - w / 2 - 0.07, x + w / 2 + 0.07, z + h, z + h + 0.1, -y - w / 2 - 0.07, -y + w / 2 + 0.07)
    # lucernari quadrati e botole negli spalti est e nei bastioni
    for x, y in ((38.6, 18.0), (38.8, 6.0), (38.4, -20.0), (38.8, -31.0), (41.0, -44.0), (49, -63), (52, -70), (46, -76), (53, 56), (57, 47), (45, 52), (-50, 45), (-52, 54), (-60, -38)):
        kit.box(MU, x - 0.55, x + 0.55, SPALTO - 0.02, SPALTO + 0.45, -y - 0.55, -y + 0.55)
        kit.box(FE, x - 0.42, x + 0.42, SPALTO + 0.45, SPALTO + 0.50, -y - 0.42, -y + 0.42)
        urta_box(x - 0.55, x + 0.55, SPALTO, SPALTO + 0.5, -y - 0.55, -y + 0.55)


    # i due camini alti sull'angolo del tetto sud: sono quelli che spuntano sopra Porta Reale
    for x, yy, w, zc, punta in ((-20.0, -8.7, 1.15, 17.7, 0), (-25.6, -10.6, 1.35, 20.6, 1)):
        kit.set_origin()
        kit.box(MU, x - w / 2, x + w / 2, 15.0, zc, -yy - w / 2, -yy + w / 2)
        kit.box(CO, x - w / 2 - 0.09, x + w / 2 + 0.09, zc, zc + 0.16, -yy - w / 2 - 0.09, -yy + w / 2 + 0.09)
        if punta:
            r = w / 2 + 0.05
            v = [(x + a * r * k, yy + b * r * k, zc + h) for k, h in ((1, 0.14), (0.52, 0.42), (0.18, 0.86)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            kit.add(CO, v, [[3, 2, 1, 0], [8, 9, 10, 11]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(2) for i in range(4)])


def torre_magistra(sol):
    x0, x1, y0, y1 = TORRE
    T = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ZB, ZI, ZC, ZT = 18.05, 18.95, 19.45, 25.6
    base = scultura.allarga(T, 0.25)

    def lato(i, fori):
        p0, p1, b0, b1 = T[i], T[(i + 1) % 4], base[i], base[(i + 1) % 4]
        ln = math.dist(p0, p1)
        m = kit.set_frame(p0, p1)

        def dove(x, z, d):
            k = min(1.0, z / ZB)
            o = 0.25 * (1 - k)
            t = (x + m) / ln
            x_ = x + (2 * t - 1) * o
            return kit.P(x_, z, d + o)
        solido(MC, [(-m, 0), (m, 0), (m, ZI + 0.3), (-m, ZI + 0.3)], fori, -0.9, 0.0, dove, urto=False)
        return m
    qf = lambda z: 0.25 * (1 - z / ZB)
    # sud (cortile): finestra ad arco, porta, finestrella
    m = (x1 - x0) / 2
    X = lambda x: x - (x0 + x1) / 2
    c = [centina(X(10.7), 1.35, 5.9, 7.95, 8), centina(X(10.2), 1.2, PAV, 1.8, 8), rett(X(5.6), 0.8, 3.0, 4.2)]
    lato(0, [(q, -0.4) for q in c])
    finestra(c[0], qf(7), -0.4, 0.26, 0.09, traversa=(0.35, 0.68))
    porta(c[1], qf(1), -0.4, 0.2)
    finestra(c[2], qf(3), -0.4, 0.16)
    # est, nord (oculi alla base e finestrone), ovest
    c = [centina(1.2, 1.7, 8.0, 10.6, 10)]
    lato(1, [(q, -0.45) for q in c])
    finestra(c[0], qf(9), -0.45, 0.34, 0.12, traversa=(0.33, 0.66))
    ocu = [[(x + 0.72 * math.cos(2 * math.pi * k / 14), 1.75 + 0.72 * math.sin(2 * math.pi * k / 14)) for k in range(14)] for x in (-3.4, 3.4)]
    c = [centina(0.0, 1.3, 8.4, 10.5, 10)] + ocu
    lato(2, [(q, -0.5) for q in c])
    finestra(c[0], qf(9), -0.5, 0.2, 0.08, traversa=(0.33, 0.66))
    for q in ocu:
        kit.prism(BU, q, -0.52, -0.42 + qf(1.7))
        scultura.anello(CO, q, intorno(q, 0.30), [(0, qf(1.7) - 0.1), (0, qf(1.7) + 0.06), (0.5, qf(1.7) + 0.12), (1, qf(1.7) + 0.06), (1, qf(1.7) - 0.1)])
    c = [rett(-2.6, 0.9, 13.0, 14.4)]
    lato(3, [(q, -0.4) for q in c])
    finestra(c[0], qf(13), -0.4, 0.14)
    urta_prisma(T, 0, ZT)
    # beccatelli e cima
    for i in range(4):
        m = kit.set_frame(T[i], T[(i + 1) % 4])
        beccatelli(CO, -m, m, ZB, ZI, ZC, 0.42, 0.72, MC)
    F = scultura.allarga(T, 0.42)
    pianale(MA, F, [scultura.allarga(F, -1.9)], ZC - 0.06, ZT)
    kit.set_origin()
    for i in range(4):
        m = kit.set_frame(F[i], F[(i + 1) % 4])
        for x in ((0.0,) if i in (1, 2) else (-2.2, 4.4)):
            c = rett(x, 0.75, 21.6, 22.6)
            kit.prism(BU, c, -0.1, 0.015)
            mostra(CO, c, 0.13, 0.0, 0.05)
    # spigoli chiari e doccioni
    cop = scultura.allarga(F, -1.8)
    pianale(LA, cop, [], 23.9, 24.35)
    g = scultura.allarga(cop, -0.55)
    ax, ay = (x0 + x1) / 2, (y0 + y1) / 2
    ott = []                                                                  # cupola bassa: otto spicchi su base quadrata
    for i in range(4):
        a, b = g[i], g[(i + 1) % 4]
        ott += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (0.0, 0.25, 0.5, 0.75)]
    anelli = [(1.0, 24.3), (1.0, 24.9), (0.84, 25.75), (0.62, 26.55), (0.36, 27.25), (0.08, 27.75)]
    v = []
    for j, (k, z) in enumerate(anelli):
        for i, (px, py) in enumerate(ott):
            dx, dy = px - ax, py - ay
            r = math.hypot(dx, dy)
            tondo = min(1.0, j / 4)
            rr = r * (1 - tondo) + 4.5 * tondo
            v.append((ax + dx / r * rr * k, ay + dy / r * rr * k, z))
    n = len(ott)
    kit.add(CO, v, [list(range(n))[::-1], [len(v) - n + i for i in range(n)]] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(anelli) - 1) for i in range(n)])
    # torretta della scala sullo spigolo del cortile, con le feritoie
    m = kit.set_frame(T[0], T[1])
    kit.box(MC, X(7.3), X(9.7), 0.0, 22.2, -0.3, 0.75)
    kit.box(CO, X(7.25), X(9.75), 22.2, 22.36, -0.3, 0.82)
    kit.set_frame(T[0], T[1])
    for z in (4.6, 7.4, 10.2, 13.0, 15.8, 20.4):
        kit.box(BU, X(8.5) - 0.10, X(8.5) + 0.10, z, z + 0.62, 0.70, 0.765)
    for x in (X(5.7),):                                                       # stemma del vicere' in alto
        kit.box(CO, x - 0.55, x + 0.55, 21.4, 23.1, 0.40, 0.50)
        posa(SC, scultura.scolpisci("lcv_stemma", []), x, 22.3, 0.50, 0.95, kz=1.6)
    # scala rampante sul fianco sud: dal tetto dell'ala est sale verso ovest fino al ballatoio sotto la cima
    m = kit.set_frame((13.2, y0), (21.4, y0))
    xb, n, w = -m + 4.0, 22, 1.45                                             # fine del ballatoio
    zz = lambda x: 24.4 if x < xb else 24.4 - (24.4 - 17.1) * (x - xb) / (m - xb)
    p2 = [(-m, 24.4)]
    for j in range(n):
        a, b = xb + (m - xb) * j / n, xb + (m - xb) * (j + 1) / n
        p2 += [(a, zz(a)), (a, zz(b)) if j else (a, zz(b)), (b, zz(b))]
    solido(MA, [(-m, 23.0), (xb, 23.0), (m, 17.0)] + p2[::-1], [], 0.0, w, urto=False)
    solido(MC, [(-m, 23.2), (xb, 23.2), (m, 17.0), (m, 18.1), (xb, 25.45), (-m, 25.45)], [], w - 0.02, w + 0.26, urto=False)
    kit.box(MC, -m, -m + 0.26, 23.2, 25.45, 0.0, w)
    kit.box(MC, -m, xb - 0.2, 19.2, 23.1, 0.0, 0.8)
    for j in range(9):
        x = -m + 0.3 + (2 * m - 1.2) * j / 8
        kit.wedge(CO, x - 0.15, x + 0.15, [(0.0, zz(x) - 2.35), (w * 0.6, zz(x) - 1.75), (w + 0.24, zz(x) - 1.35), (w + 0.24, zz(x) - 1.05), (0.0, zz(x) - 1.05)])


# ---- cortile -------------------------------------------------------------------------------------------------------------
def finestra_corte(x, z0, zt, w, d=0.0, largo=0.36):
    """finestrone ad arco con la fascia liscia attorno e il davanzale."""
    c = centina(x, w, z0, zt - w / 2, 10)
    infisso(c, d - 0.46, (0.36, 0.68), True)
    mostra(CO, c, largo, d, 0.09, False)
    davanzale(CO, x, w + 2 * largo + 0.5, z0, d, 0.30, 0.26)
    return c


def corte_sud():
    m = kit.set_frame(L, R)
    s = lambda v: m - v
    arc = [(3.98, 6.15, 8.60, 1.25), (14.25, 5.90, 8.24, 1.22), (21.95, 5.72, 8.10, 1.42), (27.6, 5.9, 8.3, 1.3)]
    qu = [rett(s(4.35), 0.75, 10.85, 11.6), rett(s(16.5), 1.35, 2.75, 3.5), rett(s(24.55), 1.6, 2.72, 3.58)]
    po = [rett(s(3.7), 1.2, PAV, 2.28), centina(s(8.95), 0.95, PAV, 1.55, 8), rett(s(14.15), 1.3, PAV, 2.4), rett(s(21.9), 1.45, PAV, 2.42), rett(s(16.55), 1.15, 0.25, 0.95)]
    fori = [(centina(s(x), w, a, b - w / 2, 10), -0.52) for x, a, b, w in arc] + [(q, -0.4) for q in qu + po]
    solido(MC, [(-m, 0), (m, 0), (m, 15.9), (-m, 15.35)], fori, -0.9, 0.0, urto=False)
    for x, a, b, w in arc:
        finestra_corte(s(x), a, b, w)
    kit.box(CO, s(21.95) - 1.05, s(21.95) + 1.05, 4.36, 5.30, -0.05, 0.06)     # rilievo sotto il finestrone
    posa(SC, scultura.scolpisci("lcv_stemma", []), s(21.95), 4.84, 0.05, 0.95)
    for q in qu[:2]:
        infisso(q, -0.34, (0.5,) if q is qu[0] else ())
        mostra(CO, q, 0.17, 0, 0.05)
    infisso(qu[2], -0.34, ())
    mostra(CO, qu[2], 0.30, 0, 0.09)
    fascia(CO, s(24.55) - 1.25, s(24.55) + 1.25, [(0.05, 3.86), (0.13, 3.92), (0.22, 4.00), (0.22, 4.09), (0.03, 4.13)])
    for q in po[:4]:
        porta(q, 0, -0.4, 0.0)
    kit.prism(BU, po[4], -0.42, -0.2)
    for k in range(5):
        kit.tube(FE, (s(16.55) - 0.46 + 0.23 * k, 0.25, -0.05), (s(16.55) - 0.46 + 0.23 * k, 0.95, -0.05), 0.016, seg=4)
    # cornice di gronda, storta come il muro
    v0, v1 = 15.35, 15.9
    prof = [(-0.1, -0.02), (0.05, -0.02), (0.10, 0.06), (0.20, 0.10), (0.21, 0.22), (-0.1, 0.26)]
    n = len(prof)
    v = [kit.P(x, z + h, d) for x, z in ((-m, v0), (m, v1)) for d, h in prof]
    kit.add(CO, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])
    pluviale(s(20.2), 0.1, 14.9)
    pluviale(s(28.6), 0.1, 14.8)
    # tratto dietro la loggia: solo la parte che si vede sopra il terrazzo
    k = kit.set_frame((11.0, -14.0), L)
    solido(MC, [(-k, 0), (k, 0), (k, 15.35), (-k, 15.35)], [], -0.9, 0.0, urto=False)


def rovinato():
    """moncone del corpo caduto fra cortile e androne: arco d'ingresso, finestrella, finestra del Rinascimento aperta sul cielo."""
    m = kit.set_frame(R, RN)
    s = lambda v: v - m
    xc = s(3.42)
    a = centina(xc, 2.42, 0.0, 2.95, 12)
    big = centina(xc, 3.35, 0.0, 3.35, 14, 0.94)
    fb = centina(s(2.72), 0.85, 6.15, 7.15, 8)
    w = centina(s(2.68), 1.42, 10.15, 12.20, 12)
    rng = random.Random(9)
    cima_ = [(s(5.6), 0.0), (s(5.62), 8.0), (s(5.45), 9.4), (s(5.60), 10.8), (s(5.38), 12.0), (s(5.52), 13.4), (s(5.34), 14.6), (s(5.48), 15.6), (s(5.30), 16.7), (s(4.6), 17.0), (s(3.9), 16.75), (s(2.6), 16.9), (s(1.4), 16.55), (s(0.5), 16.6), (s(0.0), 16.3), (s(0.0), 0.0)]
    solido(MC, cima_, [(a, None), (w, None), (fb, -0.45), ], -1.6, 0.0, urto=True)
    # sotto l'arcone il muro rientra: arco grande in aggetto
    dentro_, fuori_ = big, intorno(big, 0.42, False)
    scultura.anello(CO, dentro_, fuori_, [(0, -0.05), (0, 0.16), (1, 0.16), (1, -0.05)])
    mostra(CO, a, 0.30, 0.0, 0.06, False)
    infisso(fb, -0.36, (), True)
    mostra(CO, fb, 0.34, 0.0, 0.08, False)
    davanzale(CO, s(2.72), 1.9, 6.15, 0.0, 0.2, 0.2)
    # finestra: pilastrini, archivolto, trabeazione, davanzale con lo stemma
    x = s(2.68)
    for l in (-1, 1):
        kit.box(CO, x + l * 0.98 - 0.17, x + l * 0.98 + 0.17, 9.95, 12.35, -0.05, 0.12)
        kit.box(SC, x + l * 0.98 - 0.09, x + l * 0.98 + 0.09, 10.15, 12.15, 0.10, 0.155)
        for j in range(6):
            kit.ball(SC, x + l * 0.98, 10.32 + 0.33 * j, 0.15, 0.055, 6)
        kit.box(CO, x + l * 0.98 - 0.22, x + l * 0.98 + 0.22, 9.88, 10.02, -0.05, 0.17)
        for z0, z1, o in ((12.35, 12.48, 0.02), (12.48, 12.74, 0.05), (12.74, 12.86, 0.10)):
            kit.box(CO, x + l * 0.98 - 0.17 - o, x + l * 0.98 + 0.17 + o, z0, z1, -0.05, 0.13 + o)
        posa(SC, scultura.leggera("lcv_leone", 240), x + l * 0.98, 12.60, 0.14, 0.55)
        kit.box(CO, x + l * 0.98 - 0.15, x + l * 0.98 + 0.15, 12.86, 13.10, -0.05, 0.10)
    mostra(CO, w, 0.12, 0.0, 0.09, False)
    fascia(CO, x - 1.22, x + 1.22, [(0.10, 13.08), (0.12, 13.24), (0.15, 13.26), (0.15, 13.56), (0.22, 13.62), (0.26, 13.74), (0.40, 13.80), (0.42, 13.96), (0.05, 14.04)])
    for j in range(9):
        posa(SC, scultura.leggera("lcv_leone", 150), x - 1.04 + 0.26 * j, 13.41, 0.13, 0.34)
    fascia(CO, x - 1.32, x + 1.32, [(0.08, 9.52), (0.18, 9.58), (0.22, 9.72), (0.36, 9.78), (0.37, 9.90), (0.02, 9.95)])
    kit.box(CO, x - 1.05, x + 1.05, 8.72, 9.54, -0.05, 0.06)
    posa(SC, scultura.scolpisci("lcv_stemma", []), x, 9.13, 0.05, 0.9)
    for j in range(8):                                                        # ringhierina
        kit.tube(FE, (x - 0.63 + 0.18 * j, 10.15, -0.2), (x - 0.63 + 0.18 * j, 11.05, -0.2), 0.014, seg=4)
    kit.tube(FE, (x - 0.71, 11.05, -0.2), (x + 0.71, 11.05, -0.2), 0.02, seg=4)
    kit.set_frame(R, RN)
    # spalla che torna indietro verso l'ala sud e arco cieco in fondo al muro rotto
    kit.box(MC, s(0.0), s(0.9), 6.6, 15.9, -4.2, -1.5)
    solido(MC, [(s(4.5), 6.5), (s(5.5), 6.5), (s(5.45), 9.2), (s(5.2), 11.0), (s(4.6), 11.6)], [], -3.4, -1.55, urto=False)
    posa(ER, scultura.scolpisci("lcv_ciuffo", []), s(5.0), 17.0, -0.8, 1.3)
    posa(ER, scultura.scolpisci("lcv_ciuffo2", []), s(5.5), 9.9, -0.4, 0.8)


def cappella():
    """facciata di Santa Barbara, a intonaco: timpano, porta con frontone, finestra."""
    m = kit.set_frame(CH, PO_)
    s = lambda v: v - m
    x = s(4.74)
    por = rett(x, 2.35, PAV, 4.86)
    fin = rett(s(4.80), 1.46, 7.70, 10.05)
    f2 = rett(s(13.36), 1.08, 5.18, 7.28)
    ar = centina(s(13.32), 1.5, PAV, 2.45, 10)
    bordo = [(-m, 0), (m, 0), (m, 9.75), (s(9.5), 9.75), (x, 11.72), (s(0.3), 9.72), (-m, 9.72)]
    solido(IN, bordo, [(por, -0.4), (fin, -0.35), (f2, -0.35), (ar, -0.4)], -0.9, 0.0, urto=False)
    # cornice: orizzontale a sinistra, spioventi, piano a destra
    def lista(a, b):
        ln = math.dist(a, b)
        ux, uz = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        for d1, h0, h1 in ((0.12, -0.16, 0.02), (0.24, 0.02, 0.14)):
            kit.prism(CO, [(a[0] - uz * h0, a[1] + ux * h0), (b[0] - uz * h0, b[1] + ux * h0), (b[0] - uz * h1, b[1] + ux * h1), (a[0] - uz * h1, a[1] + ux * h1)], -0.6, d1)
    for a, b in zip(bordo[3:7], bordo[4:7]):
        lista(b, a)
    lista((s(9.5), 9.75), (m, 9.75))
    # tetto a due falde dietro il timpano
    for a, b in (((x, 11.80), (s(9.6), 9.80)), ((s(0.2), 9.78), (x, 11.80))):
        kit.prism(LA, [(a[0], a[1] - 0.25), (b[0], b[1] - 0.25), b, a], -11.0, -0.5)
    porta(por, 0, -0.4, 0.0, traversa=(0.55, 0.78))
    for l in (-1, 1):                                                         # stipiti, mensole a voluta, frontone
        kit.box(CO, x + l * 1.36 - 0.19, x + l * 1.36 + 0.19, 0.0, 5.05, -0.05, 0.12)
        kit.box(CO, x + l * 1.70 - 0.15, x + l * 1.70 + 0.15, 0.0, 4.5, -0.05, 0.07)
        kit.box(CO, x + l * 1.36 - 0.26, x + l * 1.36 + 0.26, 0.0, 0.40, -0.05, 0.17)
        kit.wedge(CO, x + l * 1.72 - 0.14, x + l * 1.72 + 0.14, [(0.0, 4.35), (0.10, 4.40), (0.14, 4.7), (0.30, 5.1), (0.34, 5.42), (0.0, 5.42)])
        kit.lathe(SC, x + l * 1.72, 0.26, 5.0, [(0, 0.05), (0.06, 0.10), (0.18, 0.10), (0.24, 0.05)], seg=8)
    kit.box(CO, x - 1.17, x + 1.17, 4.86, 5.05, -0.05, 0.12)
    kit.box(CO, x - 1.55, x + 1.55, 5.05, 5.45, -0.05, 0.09)
    fascia(CO, x - 2.02, x + 2.02, [(0.08, 5.42), (0.16, 5.48), (0.24, 5.56), (0.42, 5.62), (0.43, 5.76), (0.05, 5.80)])
    kit.prism(CO, [(x - 1.95, 5.76), (x + 1.95, 5.76), (x, 6.72)], -0.05, 0.08)
    for l in (-1, 1):
        a, b = (x + l * 2.08, 5.78), (x, 6.84)
        kit.prism(CO, [a, (a[0], a[1] + 0.17), (b[0], b[1] + 0.17), b][::l], -0.05, 0.42)
    posa(SC, scultura.scolpisci("lcv_stemma", []), x, 6.12, 0.07, 0.55)
    finestra(fin, 0, -0.35, 0.26, 0.10, traversa=(0.64,))
    fascia(CO, s(4.80) - 1.05, s(4.80) + 1.05, [(0.05, 10.30), (0.16, 10.38), (0.18, 10.50), (0.03, 10.54)])
    finestra(f2, 0, -0.35, 0.14, 0.05, traversa=(0.64,))
    porta(ar, 0, -0.4, 0.18, 0.06)
    kit.box(CO, -m, x - 1.9, 0, 0.55, -0.05, 0.06)
    kit.box(CO, x + 1.9, s(12.35), 0, 0.55, -0.05, 0.06)
    kit.box(CO, s(14.3), m, 0, 0.55, -0.05, 0.06)
    pluviale(s(11.2), 0.55, 9.3)
    urta_box(-m, m, 0, 9.7, -0.9, 0.0)


def portico(sol):
    E1, E2 = (-21.4, 15.7), (-0.5, 15.7)
    m = kit.set_frame(E1, E2)
    s = lambda v: v - m
    archi = [centina(s(1.72), 2.62, 0.0, 2.50, 12), centina(s(5.52), 2.62, 0.0, 2.50, 12), centina(s(9.45), 2.64, 0.0, 2.50, 12), centina(s(13.35), 2.62, 0.0, 2.52, 12)]
    ap = acuto(s(16.95), 2.75, 0.0, 1.15, 2.78)
    ZP, ZT = 4.45, 5.22
    solido(MC, [(-m, 0), (m, 0), (m, ZT - 0.14), (-m, ZT - 0.14)], [(c, None) for c in archi + [ap]], -0.85, 0.0, urto=True)
    fascia(CO, -m, m, [(0.0, ZT - 0.20), (0.08, ZT - 0.15), (0.09, ZT), (0.0, ZT + 0.02)], -0.55)
    scultura.anello(CO, ap, intorno(ap, 0.26, False), [(0, -0.05), (0, 0.035), (1, 0.035), (1, -0.05)])
    for x in (s(3.62), s(7.48), s(11.4)):                                     # pilastri: capitello appena segnato
        kit.box(CO, x - 0.62, x + 0.62, 2.42, 2.56, -0.80, 0.05)
    # beccatelli e muro in avanti all'estremita' est
    n = 9
    for k in range(n):
        x = s(15.25) + (m - 0.12 - s(15.25)) * k / (n - 1)
        for z0, z1, o in ((3.42, 3.58, 0.10), (3.58, 3.74, 0.18), (3.74, 3.92, 0.26)):
            kit.box(CO, x - 0.12, x + 0.12, z0, z1, -0.05, o)
    kit.box(MC, s(15.05), m, 3.92, ZT - 0.14, -0.1, 0.27)
    fascia(CO, s(15.0), m + 0.04, [(0.27, ZT - 0.20), (0.34, ZT - 0.15), (0.35, ZT), (0.27, ZT + 0.02)], -0.3)
    pluviale(s(7.48), 0.1, 4.6)
    # testata est, aperta ad arco
    k = kit.set_frame(E2, (-0.5, 20.2))
    c = centina(-0.05, 2.5, 0.0, 2.35, 12)
    solido(MC, [(-k, 0), (k, 0), (k, ZT - 0.14), (-k, ZT - 0.14)], [(c, None)], -0.8, 0.0, urto=True)
    fascia(CO, -k, k, [(0.0, ZT - 0.20), (0.08, ZT - 0.15), (0.09, ZT), (0.0, ZT + 0.02)], -0.5)
    mostra(CO, c, 0.24, 0, 0.04, False)
    pluviale(1.75, 0.1, 4.7)
    # volta: botte ribassata, con gli arconi fra una campata e l'altra
    kit.set_frame((-10.95, 18.6), (-10.95, 16.6))                              # guarda a ovest
    volta(AN, 3.75, 3.84, 0.42, ZP - 0.1, -9.7, 10.35, 10, -0.0 + (17.6 - 18.35))
    for xx in (-17.75, -13.9, -9.98, -6.1, -2.35):
        kit.set_frame((xx, 18.6), (xx, 16.6))
        c0 = -0.75
        arc = [(c0 + 1.90 * math.cos(t), 2.75 + 1.52 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]
        arc2 = [(c0 + 1.62 * math.cos(t), 2.62 + 1.32 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]
        kit.prism(CO, arc + arc2[::-1], -0.28, 0.28)
    # parete di fondo con porte e finestre, terrazzo
    k = kit.set_frame((-21.4, 20.2), (-0.5, 20.2))
    c = [centina(s(5.5), 1.35, PAV, 2.0, 8), centina(s(13.3), 1.35, PAV, 2.0, 8), rett(s(1.8), 1.0, 1.1, 2.3), rett(s(9.4), 1.0, 1.1, 2.3), rett(s(17.4), 1.0, 1.1, 2.3)]
    solido(AN, [(-k, 0), (k, 0), (k, ZP), (-k, ZP)], [(q, -0.3) for q in c], -0.6, 0.0, urto=False)
    for q in c[:2]:
        porta(q, 0, -0.3, 0.16)
    for q in c[2:]:
        finestra(q, 0, -0.3, 0.0)
    k = kit.set_frame((-21.35, 15.8), (-21.35, 20.2))
    kit.box(AN, -k, k, 0, ZP, -0.4, 0.05)
    kit.set_origin()
    kit.box(LA, -21.4, -0.9, ZP - 0.12, ZP + 0.02, -20.25, -16.2)
    # ala nord sopra il terrazzo: finestre piccole e cornice alta; verso la torre il muro scende
    k = kit.set_frame((-21.4, 20.2), (4.5, 20.2))
    t = lambda v: v - k
    f3 = [rett(t(v), 1.1, 5.12, 6.6) for v in (5.25, 9.1, 13.55)]
    solido(MC, [(-k, ZP - 0.1), (t(20.9), ZP - 0.1), (t(20.9), 0), (k, 0), (k, 8.85), (t(17.6), 8.85), (t(17.6), 10.62), (-k, 10.62)], [(q, -0.3) for q in f3] + [(rett(t(23.2), 1.2, PAV, 2.4), -0.3), (rett(t(24.9), 0.8, 1.0, 2.1), -0.3), (rett(t(22.0), 0.8, 5.0, 6.0), -0.3)], -0.62, 0.0, urto=False)
    for q in f3:
        finestra(q, 0, -0.3, 0.08, 0.04, traversa=())
    porta(rett(t(23.2), 1.2, PAV, 2.4), 0, -0.3)
    for q in (rett(t(24.9), 0.8, 1.0, 2.1), rett(t(22.0), 0.8, 5.0, 6.0)):
        finestra(q, 0, -0.3, 0.0)
    fascia(CO, -k, t(17.75), [(0.0, 9.66), (0.10, 9.74), (0.20, 9.86), (0.21, 9.98), (0.02, 10.02)])
    fascia(CO, -k, t(17.7), [(0.0, 10.50), (0.09, 10.55), (0.09, 10.70), (0.0, 10.74)], -0.65)
    fascia(CO, t(17.6), k, [(0.0, 8.70), (0.12, 8.78), (0.13, 8.90), (0.0, 8.94)], -0.65)
    for v in (3.2, 15.2):
        pluviale(t(v), 5.3, 9.4)


def corte_est(sol):
    """facciata est del cortile e loggia: quattro arconi con le finestre sopra, stemma imperiale sul muro alto."""
    G2, G1 = (11.7, 20.65), (11.0, 3.3)
    m = kit.set_frame(G2, G1)
    s = lambda v: v - m
    alto = [rett(s(v), 0.95, 11.80, 13.68) for v in (2.3, 10.15, 16.2)]
    medio = [rett(s(v), 1.12, 6.22, 9.12) for v in (2.4, 10.1, 16.35)]
    por = [rett(s(6.05), 1.18, PAV, 2.6), rett(s(11.6), 1.2, PAV, 2.6), rett(s(16.1), 1.2, PAV, 2.7)]
    pic = [rett(s(9.7), 0.75, 0.80, 2.0), rett(s(13.45), 0.75, 0.85, 2.0)]
    arco_ = centina(s(1.92), 2.4, 0.0, 3.30, 12)
    fori = [(q, -0.38) for q in alto + medio + por + pic] + [(arco_, -1.1)]
    solido(MC, [(-m, 0), (m, 0), (m, 17.12), (-m, 17.12)], fori, -1.3, 0.0, urto=False)
    for q in alto:
        finestra(q, 0, -0.38, 0.0, traversa=(0.5,))
    for q in medio:
        finestra(q, 0, -0.38, 0.0, traversa=(0.34, 0.67))
    for q in por:
        porta(q, 0, -0.38, 0.0)
    for q in pic:
        finestra(q, 0, -0.38, 0.0, traversa=())
    mostra(CO, arco_, 0.25, 0, 0.05, False)
    porta(centina(s(1.92), 1.4, PAV, 2.1, 8), -1.1, 0.06, 0.14)
    for v in (9.0, 13.75):                                                    # mensoloni rimasti da un balcone
        for z0, z1, o in ((3.05, 3.35, 0.22), (3.35, 3.70, 0.42), (3.70, 4.05, 0.60)):
            kit.box(CO, s(v) - 0.52, s(v) + 0.52, z0, z1, -0.05, o)
    pluviale(s(7.4), 0.1, 16.3)
    pluviale(s(0.35), 0.1, 16.3)
    # muro alto sopra il terrazzo della loggia, fino all'ala sud
    G3 = (10.7, -13.9)
    k = kit.set_frame(G1, G3)
    conche = [centina(3.6, 2.9, 11.0, 12.7, 12), centina(-0.2, 2.9, 11.0, 12.7, 12)]
    pas = centina(3.3 + 3.65 - k, 3.0, 0.0, 2.7, 12)
    por = [rett(-6.6, 1.2, PAV, 2.4), rett(2.2, 1.2, PAV, 2.4), rett(6.0, 1.0, 1.1, 2.3)]
    solido(MC, [(-k, 5.0), (k, 5.0), (k, 17.12), (-k, 17.12)], [(q, -0.75) for q in conche], -0.9, 0.0, urto=False)
    solido(AN, [(-k, 0), (k, 0), (k, 5.0), (-k, 5.0)], [(pas, None)] + [(q, -0.3) for q in por], -0.9, 0.0, urto=False)
    for q in conche:
        mostra(CO, q, 0.22, 0, 0.05, False)
        kit.prism(IN, q, -0.8, -0.72)
    for q in por[:2]:
        porta(q, 0, -0.3, 0.14)
    finestra(por[2], 0, -0.3, 0.0)
    mostra(CO, pas, 0.28, 0, 0.06, False)
    arme(-k + 1.85, 13.95, 0.03, 0.66)                                        # la stessa arme, piu' piccola
    kit.set_origin()
    tratto(CO, [G2, G1, G3], [(0.0, 16.86), (0.10, 16.92), (0.12, 17.06), (0.20, 17.10), (0.20, 17.22), (0.0, 17.28)], -0.5)
    # ---- loggia
    L1, L2 = (5.7, 3.3), L
    m = kit.set_frame(L1, L2)
    s = lambda v: v - m
    ass = [2.80, 6.92, 11.04, 15.12]
    ar = [centina(s(v), 3.02, 0.0, 3.02, 14) for v in ass]
    fi = [centina(s(v), 1.45, 6.33, 8.37, 10) for v in ass]
    solido(MC, [(-m, 0), (m, 0), (m, 11.0), (-m, 11.0)], [(q, None) for q in ar] + [(q, -0.52) for q in fi], -0.95, 0.0, urto=True)
    for v in ass:
        finestra_corte(s(v), 6.33, 9.10, 1.45, largo=0.38)
    for v in [0.62, 4.86, 8.98, 13.08, 16.9]:                                  # imposte
        a, b = max(-m, s(v) - 0.56), min(m, s(v) + 0.56)
        fascia(CO, a, b, [(0.0, 2.90), (0.06, 2.94), (0.07, 3.04), (0.0, 3.08)], -0.6)
    fascia(CO, -m, m, [(0.0, 4.86), (0.06, 4.90), (0.07, 5.02), (0.0, 5.06)])
    kit.set_origin()
    LO = [(11.0, 3.3), L1, L2]
    corn = [(0.0, 10.46), (0.08, 10.52), (0.11, 10.66), (0.24, 10.78), (0.27, 10.98), (0.36, 11.02), (0.37, 11.12), (0.02, 11.16)]
    tratto(CO, LO, corn, -0.4)
    for a, b in zip(LO, LO[1:]):                                               # parapetto del terrazzo
        k = kit.set_frame(a, b)
        kit.box(MC, -k, k - (0.0 if b == L2 else 0.0), 10.98, 11.74, -0.45, 0.0)
        kit.box(CO, -k, k, 11.74, 11.86, -0.50, 0.05)
    k = kit.set_frame(LO[0], LO[1])                                            # fianco nord
    q = rett(0.0, 1.1, 6.4, 8.9)
    solido(MC, [(-k, 0), (k, 0), (k, 11.0), (-k, 11.0)], [(q, -0.4)], -0.95, 0.0, urto=True)
    finestra(q, 0, -0.4, 0.0, traversa=(0.35, 0.68))
    pianale(LA, [L1, L2, (10.8, -13.9), (11.1, 3.3)], [], 10.5, 10.98)
    # sotto la loggia: volte ribassate fra gli arconi, parete sud
    kit.set_frame((5.6, -5.2), (10.95, -5.2))
    xm = 0.32
    w = 4.35
    volta(AN, w, 4.55, 0.38, 5.0, -7.6, 8.0, 10, xm)
    for y in (-1.55, -5.66, -9.76, -13.45):
        kit.set_frame((5.6, y), (10.95, y))
        a1 = [(xm + 2.20 * math.cos(t), 3.26 + 1.68 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]
        a2 = [(xm + 1.92 * math.cos(t), 3.12 + 1.50 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]
        kit.prism(CO, a1 + a2[::-1], -0.25, 0.25)
    k = kit.set_frame((10.9, -13.55), (5.4, -13.55))
    kit.box(AN, -k, k, 0, 5.0, -0.4, 0.0)
    urta_box(-k, k, 0, 5.0, -0.4, 0.0)
    urta_prisma([(5.8, 3.2), (5.0, -13.7), (10.8, -13.9), (11.05, 3.2)], 5.0, 11.0)
    # ringhiera nel primo arcone (la scala che scende)
    kit.set_frame(L1, L2)
    ringhiera([(s(1.35), 0.0), (s(4.28), 0.0)])
    # ---- passaggio verso il fossato est: y -5,1..-2,1, x 11,9..22,6
    for a, b in (((11.7, -2.1), (22.0, -2.1)), ((22.0, -5.1), (11.7, -5.1))):
        muro_int(AN, a, b, 5.4, [], 0.4)
    kit.set_frame((16.9, -2.6), (16.9, -4.6))
    volta(AN, 3.0, 2.7, 1.5, 5.4, -5.4, 5.2)
    kit.set_origin()


def ringhiera(punti, h=1.05, passo=0.13, mat=FE):
    """ringhiera di ferro nel piano di lavoro: punti (x, d)."""
    for (x0, d0), (x1, d1) in zip(punti, punti[1:]):
        ln = math.hypot(x1 - x0, d1 - d0)
        for z in (0.12, h):
            kit.tube(mat, (x0, z, d0), (x1, z, d1), 0.022, seg=4)
        n = max(1, round(ln / passo))
        g = max(1, round(ln / 2.0))
        for i in range(n + 1):
            t = i / n
            x, d = x0 + (x1 - x0) * t, d0 + (d1 - d0) * t
            r = 0.011
            v = [kit.P(x + a * r, z, d + b * r) for z in (0.12, h) for a, b in ((-1, -1), (1, -1), (0, 1.2))]
            kit.add(mat, v, [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])
        for i in range(g + 1):
            t = i / g
            x, d = x0 + (x1 - x0) * t, d0 + (d1 - d0) * t
            kit.box(mat, x - 0.03, x + 0.03, 0.0, h + 0.04, d - 0.03, d + 0.03)
        nx, nd = -(d1 - d0) / ln * 0.05, (x1 - x0) / ln * 0.05
        a = [(x0 - nx, d0 - nd), (x1 - nx, d1 - nd), (x1 + nx, d1 + nd), (x0 + nx, d0 + nd)]
        v = [kit.P(x, z, d) for z in (0, h) for x, d in a]
        urta(v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def suolo(sol):
    """pavimenti: chianche nel fossato e negli androni, basoli in cortile, lo scavo coi muretti antichi."""
    xo, xe = -53.15, 47.35
    fuori = [(-46.3, PORTA_O - 2.0), (-51.0, PORTA_O - 2.0), (-51.0, PORTA_O - 1.45), (xo - 0.15, PORTA_O - 1.45), (xo, PORTA_O + 1.45), (-51.0, PORTA_O + 1.45), (-51.0, PORTA_O + 2.0), (-46.3, PORTA_O + 2.0)]
    giro_ = [FOSSO[14]] + fuori[::-1] + [FOSSO[0]] + FOSSO[1:7] + [(33.75, PORTA_E - 1.9), (43.0, PORTA_E - 1.9), (43.0, PORTA_E - 0.77), (xe, PORTA_E - 0.77), (xe, PORTA_E + 0.77), (43.0, PORTA_E + 0.77), (43.0, PORTA_E + 1.9), (33.75, PORTA_E + 1.9)] + FOSSO[7:14]
    corte = [R, L, (11.0, -13.9), (11.1, 3.3), (11.7, 20.6), (-21.4, 20.2), (-21.4, 15.6), (-23.2, -0.9)]
    pianale(PV, giro_, [corte], 0.0, PAV)
    pianale(PV, giro_, [SCAVO], 0.0, PAV, vista=False)
    sc = [(x, y) for x, y in SCAVO]
    pianale(PC, corte, [sc], 0.0, PAV + 0.004)
    # ---- scavo: fondo di terra, pareti, muretti di blocchi, un pozzo
    x0, y0, x1, y1 = SCAVO[0][0], SCAVO[0][1], SCAVO[2][0], SCAVO[2][1]
    fondo = -1.45
    kit.set_origin()
    rng = random.Random(1200)
    N, M = 14, 13
    h = {}
    for i in range(N + 1):
        for j in range(M + 1):
            h[i, j] = fondo + rng.uniform(-0.12, 0.22)
    kit.add(TE, [(x0 + (x1 - x0) * i / N, y0 + (y1 - y0) * j / M, h[i, j]) for i in range(N + 1) for j in range(M + 1)],
            [[i * (M + 1) + j, (i + 1) * (M + 1) + j, (i + 1) * (M + 1) + j + 1, i * (M + 1) + j + 1] for i in range(N) for j in range(M)])
    est = scultura.allarga(SCAVO, 0.35)
    pianale(PI, est, [SCAVO], fondo - 0.4, PAV - 0.01)
    pianale(CO, scultura.allarga(SCAVO, 0.42), [scultura.allarga(SCAVO, -0.04)], PAV - 0.04, PAV + 0.16)
    urta_prisma(scultura.allarga(SCAVO, 0.3), fondo - 0.3, fondo)
    for i in range(4):
        a, b = SCAVO[i], SCAVO[(i + 1) % 4]
        kit.set_frame(b, a)
        k = math.dist(a, b) / 2
        urta_box(-k, k, fondo, PAV, -0.3, 0.0)
    kit.set_origin()

    def muretto(ax, ay, bx, by, w, z):
        """filare di blocchi squadrati a mano, uno diverso dall'altro."""
        ln = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        for f in range(2):
            t = 0.0
            zz0, zz1 = (fondo - 0.1, fondo + (z - fondo) * 0.52) if f == 0 else (fondo + (z - fondo) * 0.52, z)
            while t < ln - 0.15:
                l_ = min(ln - t, rng.uniform(0.55, 1.05) * (1.7 if f == 0 else 1))
                if f == 1 and rng.random() < 0.12:
                    t += l_
                    continue
                q = w / 2 * rng.uniform(0.86, 1.08) * (1.12 if f == 0 else 1)
                g = 0.035
                e = [rng.uniform(-0.03, 0.03) for _ in range(4)]
                top = zz1 + rng.uniform(-0.16, 0.07)
                pt = [(t + g, -q + e[0]), (t + l_ - g, -q + e[1]), (t + l_ - g, q + e[2]), (t + g, q + e[3])]
                v = [(ax + ux * s_ - uy * c_, ay + uy * s_ + ux * c_, zq) for zq in (zz0, top) for s_, c_ in pt]
                kit.add(PI, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])
                t += l_
    for q in ((-19.6, 12.3, -4.4, 12.6, 0.8, -0.25), (-19.6, 10.4, -4.4, 10.8, 0.6, -0.55), (-13.4, 10.4, -13.2, 5.2, 0.75, -0.45), (-11.6, 10.4, -11.4, 5.2, 0.7, -0.4), (-19.6, 7.6, -13.4, 7.7, 0.7, -0.6),
              (-6.0, 10.6, -5.8, 5.6, 0.7, -0.5), (-19.6, 5.2, -5.0, 5.7, 0.95, -0.3), (-16.4, 7.7, -16.4, 10.4, 0.55, -0.7), (-15.6, 5.2, -15.5, 1.7, 0.7, -0.6), (-19.6, 1.7, -9.6, 1.4, 0.9, -0.35),
              (-9.8, 5.4, -9.7, 1.4, 0.8, -0.45), (-19.6, 3.5, -15.6, 3.5, 0.6, -0.8), (-9.6, 3.6, -5.0, 3.9, 0.6, -0.7)):
        muretto(*q)
    kit.lathe(PI, -7.3, -1.9, fondo - 0.1, [(0, 0.95), (0.9, 0.92), (0.92, 0.60), (0.2, 0.55)], seg=14)
    for _ in range(26):                                                       # pietre cadute
        x, y, r = rng.uniform(x0 + 0.5, x1 - 0.5), rng.uniform(y0 + 0.5, y1 - 0.5), rng.uniform(0.12, 0.30)
        kit.lathe(PI, x, -y, fondo - 0.05, [(0, r), (r * 0.9, r * 0.9), (r * 1.3, r * 0.4)], seg=5, squash=rng.uniform(0.6, 1))
    g = scultura.allarga(SCAVO, 0.22)
    ringhiera([(g[3][0], -g[3][1]), (g[0][0], -g[0][1]), (g[1][0], -g[1][1]), (g[2][0], -g[2][1]), (g[3][0], -g[3][1])], 1.12, 0.14)
    # ---- arredi del cortile: panche di pietra su due piedi, vasche e mortai
    for x, y, gg in ((-15.0, -3.4, -14), (-7.5, -4.8, -14), (-2.4, 3.0, 90), (-2.4, 10.0, 90)):
        t = math.radians(gg)
        kit.set_frame((x - math.cos(t), y - math.sin(t)), (x + math.cos(t), y + math.sin(t)))
        kit.box(MO, -0.95, 0.95, 0.46, 0.60, -0.26, 0.26)
        scultura.lontano(MO, [kit.P(x, z, d) for z in (0.06, 0.60) for x, d in ((-0.95, -0.26), (0.95, -0.26), (0.95, 0.26), (-0.95, 0.26))],
                         [[7, 6, 2, 3], [4, 7, 3, 0], [6, 5, 1, 2], [5, 4, 0, 1], [7, 4, 5, 6]], 1)
        for l in (-1, 1):
            kit.wedge(MO, l * 0.62 - 0.13, l * 0.62 + 0.13, [(-0.24, 0.06), (0.24, 0.06), (0.15, 0.26), (0.22, 0.47), (-0.22, 0.47), (-0.15, 0.26)])
        urta_box(-0.95, 0.95, 0, 0.6, -0.26, 0.26)
    m = kit.set_frame(L, R)
    for v, r in ((24.4, 0.50), (18.9, 0.34), (16.2, 0.42), (6.0, 0.30)):
        kit.lathe(PI, m - v, 0.95, PAV - 0.02, [(0, r * 0.62), (0.18, r * 0.92), (0.44, r), (0.50, r * 0.96), (0.50, r * 0.74), (0.22, r * 0.55)], seg=14)
    kit.set_origin()


# dove si cammina: cortile, fossato e spalti (x, y); da qui si vede anche quello che il cielo non lo vede (sotto le cornici, gli architravi)
PASSI = {1.7: ((-20, -4), (-21.5, 1), (-10, -6), (0, -9), (-2, 3), (-2, 12), (5, 10), (9, 17), (3, 18), (-43, -20), (-37, -26), (-25, -31), (-12, -36), (0, -40), (12, -44), (26, -48), (28, -30),
               (29, -15), (28, -3), (29, 15), (28, 30), (22, 40), (0, 37), (-15, 36), (-30, 36), (-38, 30), (-38, 20), (-39, 11)),
         10.6: ((38, -40), (38, -12), (38, 25), (45, 50), (10, 47), (-20, 46.5), (-45, 45), (-46, 20), (-48.5, -20), (-30, -40.5), (0, -49), (25, -56.5), (50, -70), (-55, -35), (-35, -8), (-42, -2))}


# ---- montaggio -----------------------------------------------------------------------------------------------------------
def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    sculture()
    mura(sol)
    porte_mura()
    fossato(sol)
    sale(sol)
    corpo_fuori(sol)
    tetti()
    torre_magistra(sol)
    corte_sud()
    rovinato()
    cappella()
    portico(sol)
    corte_est(sol)
    suolo(sol)
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.45, ",".join((MU, MC, MA, LA, IN, PV, PC, TG, MR, AN, VE))
    ob["lod1_via"] = ",".join((PO, MO, MQ))
    if not bozza:
        def interni(c):
            """dentro androni e portici: il cielo da li' non si vede, ma ci si cammina."""
            if c.z < 0.3 and SCAVO[0][0] - 0.5 < c.x < SCAVO[2][0] + 0.5 and SCAVO[0][1] - 0.5 < c.y < SCAVO[2][1] + 0.5:
                return True                                                    # lo scavo sta sotto terra ma si vede
            return c.z < 6.6 and (-52 < c.x < -25.4 and -10.6 < c.y < 5.2 or 33 < c.x < 47 and -13.4 < c.y < -9.5 or -21.5 < c.x < -0.4 and 15.6 < c.y < 20.65 and c.z < 4.4 or 4.8 < c.x < 22.8 and -13.8 < c.y < 3.4 and c.z < 5)
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.2, tieni=interni, occhi=[(x, y, z) for z, q in PASSI.items() for x, y in q]))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_da_lontano")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    conci = lambda n, k, v, f, m, l=256: ("conci", l, n, k, v, f, m)
    img = scultura.pietre_texture("lecce_cas_", 1539, {
        MU: conci(16, 6, 0.060, 0.89, 0.06), MA: conci(12, 5, 0.09, 0.84, 0.13), MC: conci(15, 5, 0.045, 0.91, 0.045), MR: conci(11, 5, 0.075, 0.86, 0.09), AN: conci(12, 5, 0.045, 0.90, 0.06), CO: rumore(0.10, 0.004), SC: rumore(0.10, 0.004),
        IN: rumore(0.05, 0.001), LA: conci(8, 7, 0.10, 0.84, 0.09), PV: conci(7, 4, 0.10, 0.84, 0.08), PC: conci(7, 5, 0.09, 0.80, 0.10), TE: rumore(0.24, 0.05), PI: conci(4, 3, 0.13, 0.66, 0.08, 128),
        TG: ("conci", 128, 5, 8, 0.12, 0.66, 0.12), PO: rumore(0.12, 0.004), VE: rumore(0.10, 0.0), PL: rumore(0.10, 0.004), ER: rumore(0.30, 0.12)})
    img[MO], img[MQ] = img[CO], img[MR]                                                         # stessa pietra, stessa immagine
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
