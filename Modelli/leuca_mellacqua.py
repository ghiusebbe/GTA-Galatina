"""
Villa Mellacqua a Santa Maria di Leuca (leuca_mellacqua, 1876): palazzina neogotica rossa con quattro torri tonde agli angoli, le lanterne a otto
lati con le guglie, il parapetto a quadrifogli, le logge veneziane al primo piano e i portali a sesto acuto.

    blender -b Modelli/leuca_mellacqua.blend --python Modelli/leuca_mellacqua.py [-- bozza]

x = verso destra di chi guarda la facciata su via Fuortes, -y = verso di lui, z = 0 a terra; l'origine è il centro della villa. I quattro prospetti
si fanno col piano di lavoro girato (lato): x lungo il muro, d = distanza dal centro. Fonti, misure e cose stimate: Tools/sorgenti/leuca_mellacqua/.
"""
import math
import os
import sys

import bpy
import bmesh  # noqa: F401  (lo usa scultura)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura
from scultura import anello, nastro, solido

ID = "leuca_mellacqua"
RO, RT, RS, CR, BI, GR, PE, VT, LE, FE, TT, PI, SC = ("mel_" + n for n in (
    "rosso", "torri", "rilievi", "crema", "bianco", "grigio", "persiane", "vetri", "legno", "ferro", "tetto", "pietra", "scuro"))
kit.COLORS.update({
    RO: (0.66, 0.245, 0.180), RT: (0.67, 0.255, 0.185), RS: (0.54, 0.170, 0.130), CR: (0.87, 0.795, 0.635), BI: (0.90, 0.89, 0.86), GR: (0.50, 0.49, 0.47),
    PE: (0.14, 0.27, 0.20), VT: (0.13, 0.15, 0.16), LE: (0.11, 0.20, 0.15), FE: (0.20, 0.38, 0.30), TT: (0.70, 0.66, 0.58), PI: (0.74, 0.68, 0.55),
    SC: (0.17, 0.10, 0.09)})
kit.TILE.update({RO: 2.88, RT: 3.0, RS: 1.6, CR: 1.6, BI: 3.0, GR: 3.0, PE: 0.6, VT: 1.0, LE: 1.3, FE: 1.0, SC: 1.0, TT: 3.0, PI: 2.4})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (BI, GR)                          # stanze viste da dentro: il verso lo decide la ricetta

# ---- misure (metri; da tre foto e dalla Carta Tecnica) ---------------------------------------------------------------------
A, B, R = 7.35, 6.45, 1.38                                          # assi delle torri e raggio
WA, WB = 7.26, 6.42                                                  # filo dei muri: fianchi e facciate
ZB, ZF, ZG, ZC, ZP = 3.97, 4.28, 9.41, 9.92, 11.02                   # marcapiano, punte degli archetti, cornice, cima del parapetto
OT = 1.24                                                            # lanterna: distanza delle facce dall'asse
SOL = None


def lato(nx, ny, cx=0.0, cy=0.0):
    """piano di lavoro che guarda verso (nx, ny): x a destra di chi guarda, d = distanza dal punto (cx, cy)."""
    kit.frame[:] = [cx, cy, -ny, nx, nx, ny]


def verso(v, f, r):
    """gira le facce perché guardino dalla parte di r."""
    out = []
    for q in f:
        n = [0.0, 0.0, 0.0]
        for i in range(len(q)):
            a, b = v[q[i]], v[q[(i + 1) % len(q)]]
            for j, (p, s) in enumerate(((1, 2), (2, 0), (0, 1))):
                n[j] += (a[p] - b[p]) * (a[s] + b[s])
        d = r(tuple(sum(v[i][k] for i in q) / len(q) for k in range(3)))
        out.append(list(q) if sum(x * y for x, y in zip(n, d)) >= 0 else list(q)[::-1])
    return out


def stanza(mat, x0, x1, z0, z1, d0, d1):
    """le cinque facce interne di una stanza aperta davanti (d1)."""
    v = [kit.P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    c = [sum(p[k] for p in v) / 8 for k in range(3)]
    f = [[0, 1, 3, 2], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    kit.add(mat, v, verso(v, f, lambda m: tuple(c[k] - m[k] for k in range(3))))


def urta(pianta, z0, z1, cima=None):
    """prisma (o tronco, con `cima`) solo per le collisioni; pianta nelle coordinate del modello."""
    c, n = scultura._COLL, len(pianta)
    o = len(c["v"])
    c["v"].extend([(*p, z0) for p in pianta] + [(*p, z1) for p in cima or pianta])
    c["f"].extend([[o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i] for i in range(n)] + [[o + i for i in range(n)][::-1], [o + n + i for i in range(n)]])


def urta_box(x0, x1, z0, z1, d0, d1):
    urta([kit.P(x, 0, d)[:2] for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))], z0, z1)


# ---- contorni gotici -------------------------------------------------------------------------------------------------------
def acuto(w, zs, za, n=7, c=0.0, denti=0.0, raggio=0.0):
    """arco a sesto acuto da destra a sinistra: mezza luce w, imposta zs, cima za; `denti` = quanto sporge in dentro la punta del lobo."""
    h = za - zs
    if raggio:                                                       # arco più teso, che parte già inclinato
        l = math.hypot(w, h) / 2
        q = math.sqrt(raggio * raggio - l * l) / (2 * l)
        ox, oz, r = w / 2 - h * q, zs + h / 2 - w * q, raggio
    else:
        r = (w * w + h * h) / (2 * w)
        ox, oz = w - r, zs
    a0, a1 = math.atan2(zs - oz, w - ox), math.atan2(za - oz, -ox)
    m = [(ox + r * math.cos(a0 + (a1 - a0) * i / n), oz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n)]
    if denti:
        k = round(n * 0.45)
        x, z = m[k]
        m[k] = (x - denti, z - denti * 0.25)
    return [(c + x, z) for x, z in m] + [(c, za)] + [(c - x, z) for x, z in m[::-1]]


def vano(w, z0, zs, za, n=7, c=0.0, denti=0.0, raggio=0.0):
    return [(c + w, z0)] + acuto(w, zs, za, n, c, denti, raggio) + [(c - w, z0)]


def quadrifoglio(x, z, r, n=5):
    """quattro lobi tondi: r = dal centro alla punta di un lobo."""
    q, p = r * 0.42, []
    for k in range(4):
        a = k * math.pi / 2
        cx, cz = x + (r - q) * math.cos(a), z + (r - q) * math.sin(a)
        for i in range(n):
            t = a + math.radians(-125 + 250 * i / (n - 1))
            p.append((cx + q * math.cos(t), cz + q * math.sin(t)))
    return p


def trifoglio(x, z, r):
    p = []
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        cx, cz = x + r * 0.55 * math.cos(a), z + r * 0.55 * math.sin(a)
        p += [(cx + r * 0.46 * math.cos(a + math.radians(t)), cz + r * 0.46 * math.sin(a + math.radians(t))) for t in (-110, -50, 0, 50, 110)]
    return p


def foglia(mat, pts, d0, d1):
    kit.prism(mat, pts, d0, d1)


# ---- pezzi dei prospetti ---------------------------------------------------------------------------------------------------
def cappello(c, w, zt, zb, d, t=0.20):
    """la cornice a squadra sopra le finestre: gira ai lati e finisce con due pendenti."""
    for q, dd in ((0.0, 0.13), (t * 0.45, 0.085)):
        e = w - q
        kit.prism(CR, [(c - e, zb + q * 0.3), (c - e, zt - q), (c + e, zt - q), (c + e, zb + q * 0.3), (c + w - t, zb + q * 0.3), (c + w - t, zt - t), (c - w + t, zt - t), (c - w + t, zb + q * 0.3)], d - 0.05, d + dd)
    for s in (-1, 1):
        x = c + s * (w - t * 0.5)
        kit.box(CR, x - t * 0.62, x + t * 0.62, zb - 0.02, zb + 0.05, d - 0.05, d + 0.16)
        kit.lathe(CR, x, d + 0.055, zb - 0.17, [(0.0, 0.015), (0.05, 0.055), (0.10, 0.045), (0.16, 0.085)], seg=8)


def timpano(mat, c, w, zt, zb, arco, d0, d1):
    """lastra fra la cornice e l'arco: rettangolo con l'arco (da destra a sinistra) tolto dal basso."""
    a = [p for p in arco if p[1] > zb + 0.01]
    solido(mat, [(c - w, zb), (a[-1][0], zb)] + a[::-1] + [(a[0][0], zb), (c + w, zb), (c + w, zt), (c - w, zt)], [], d0, d1)


def finestra_alta(c, d, cieca=False):
    """finestra del primo piano: arco acuto a lobi, persiane verdi, cornice a squadra."""
    n = 8
    dentro, fuori = vano(0.47, 5.40, 7.50, 8.31, n, c, 0.05), vano(0.665, 5.40, 7.46, 8.66, n, c)
    anello(CR, dentro, fuori, [(0.0, d - 0.10), (0.0, d + 0.02), (0.30, d + 0.05), (0.42, d + 0.09), (0.80, d + 0.09), (1.0, d + 0.05), (1.0, d - 0.03)])
    kit.box(CR, c - 0.74, c + 0.74, 5.33, 5.41, d - 0.12, d + 0.17)
    kit.box(CR, c - 0.70, c + 0.70, 5.21, 5.33, d - 0.05, d + 0.12)
    timpano(CR, c, 0.76, 8.80, 7.50, acuto(0.63, 7.46, 8.62, n, c), d - 0.04, d + 0.025)
    for s in (-1, 1):                                                # gli occhi a foglia ai lati della punta
        p = [(c + s * x, z) for x, z in ((0.22, 8.70), (0.42, 8.66), (0.68, 8.72), (0.60, 8.55), (0.66, 8.30), (0.49, 8.44), (0.38, 8.52))]
        foglia(RS, p, d - 0.01, d + 0.032)
    cappello(c, 0.94, 8.98, 7.50, d)
    if cieca:
        return
    e = d - 0.20
    for s in (-1, 1):
        kit.box(PE, c + min(s * 0.015, s * 0.46), c + max(s * 0.015, s * 0.46), 5.42, 7.52, e, e + 0.05)
        for x0, x1, z0, z1 in ((0.015, 0.07, 5.42, 7.52), (0.40, 0.47, 5.42, 7.52), (0.07, 0.40, 5.42, 5.50), (0.07, 0.40, 6.42, 6.50), (0.07, 0.40, 7.44, 7.52)):
            kit.box(LE, c + min(s * x0, s * x1), c + max(s * x0, s * x1), z0, z1, e + 0.04, e + 0.065)
    kit.box(VT, c - 0.46, c + 0.46, 7.52, 8.33, e - 0.02, e + 0.01)
    kit.box(BI + "2", c - 0.46, c + 0.46, 7.51, 7.57, e, e + 0.05)
    kit.box(BI + "2", c - 0.02, c + 0.02, 7.55, 8.33, e, e + 0.04)


def porta_bassa(c, d, z0, cieca=False):
    """porta o finestra del pianterreno: cornice ad arco acuto, lunetta a trifoglio."""
    n = 7
    dentro, fuori = vano(0.42, z0, 2.42, 3.30, n, c), vano(0.565, z0, 2.40, 3.57, n, c)
    anello(CR, dentro, fuori, [(0.0, d - 0.20), (0.0, d + 0.03), (0.35, d + 0.08), (0.75, d + 0.08), (1.0, d + 0.04), (1.0, d - 0.03)])
    if z0 > 0.4:
        kit.box(CR, c - 0.64, c + 0.64, z0 - 0.16, z0 + 0.01, d - 0.20, d + 0.13)
    kit.box(CR, c - 0.44, c + 0.44, 2.36, 2.50, d - 0.22, d + 0.02)
    for s in (-1, 1):
        kit.box(CR, c + s * 0.49 - 0.10, c + s * 0.49 + 0.10, 2.36, 2.47, d - 0.05, d + 0.11)
    e = d - 0.22
    solido(CR, [(c + 0.42, 2.48)] + acuto(0.42, 2.49, 3.30, n, c) + [(c - 0.42, 2.48)], [(trifoglio(c, 2.80, 0.27), e + 0.06)], e, e + 0.14)
    foglia(SC, trifoglio(c, 2.80, 0.268), e + 0.05, e + 0.066)
    if cieca:
        return
    kit.box(VT, c - 0.42, c + 0.42, z0, 2.38, e - 0.03, e)
    for x0, x1 in ((-0.42, -0.35), (-0.045, 0.045), (0.35, 0.42)):
        kit.box(LE, c + x0, c + x1, z0, 2.38, e - 0.02, e + 0.05)
    for z in ((z0, z0 + 0.5) if z0 < 0.4 else (z0, z0 + 0.09), (1.42, 1.48), (1.92, 1.98), (2.30, 2.38)):
        kit.box(LE, c - 0.40, c + 0.40, z[0], z[1], e - 0.02, e + 0.035)


def loggia(d):
    """bifora veneziana del primo piano: archi intrecciati col quadrifoglio, colonnine, balaustra, stanza bianca dietro."""
    XC, H, ZI, ZT = 1.53, 0.115, 7.47, 9.0
    stanza(BI, -1.70, 1.70, 4.30, 9.02, d - 2.5, d - 0.44)
    kit.box(LE, -0.10, 1.00, 4.30, 6.80, d - 2.5, d - 2.44)
    for x0, x1 in ((-0.02, 0.40), (0.50, 0.92)):
        for z0, z1 in ((4.45, 5.25), (5.32, 5.98), (6.04, 6.70)):
            kit.box(VT, x0, x1, z0, z1, d - 2.45, d - 2.42)
    # lastra rossa con i due archi e il quadrifoglio passante
    n = 9
    cx = XC / 2
    ar = acuto(0.625, ZI, 8.60, n, cx, 0.07, 1.55)
    al = [(-x, z) for x, z in ar[::-1]]
    bordo = [(-1.68, ZI), (al[-1][0], ZI)] + al[::-1] + [(0.0, ZI)] + ar[::-1] + [(1.68, ZI), (1.68, ZT), (-1.68, ZT)]
    bordo = [p for i, p in enumerate(bordo) if math.dist(p, bordo[i - 1]) > 1e-4]
    solido(RS, bordo, [(quadrifoglio(0, 8.57, 0.215), None)], d - 0.27, d - 0.07)
    # costole crema: due archi larghi che si incrociano sulle punte
    f0, f1 = d - 0.29, d - 0.005
    for s in (-1, 1):
        lungo = [(s * XC * math.cos(t), ZI + 1.42 * math.sin(t)) for t in (math.pi / 2 * i / 14 for i in range(15))]
        nastro(CR, lungo, [0.15] * 5 + [0.11] * 10, f0, f1)
        nastro(CR, [(s * XC - x, z) for x, z in lungo], [0.15] * 5 + [0.11] * 10, f0 + 0.004, f1 - 0.004)
        kit.disc(CR, s * 1.56, 8.56, 0.31, f0, f1 - 0.015, 20)       # mezzi quadrifogli contro la cornice
        foglia(RS, quadrifoglio(s * 1.56, 8.56, 0.235), f0 + 0.05, f1 - 0.008)
        for u in (0.18, 1.17, 1.35):                                 # foglioline nei triangoli alti
            foglia(CR, [(s * (u - 0.07), 8.92), (s * u, 8.80), (s * (u + 0.07), 8.92)], f0 + 0.05, f1 - 0.03)
        lin = [(s * x, z) for x, z in acuto(0.625, ZI, 8.60, n, cx, 0.0, 1.55)]
        nastro(CR, lin, 0.055, f0 + 0.03, f1 - 0.025)
    scultura.tornito(CR, 0.0, 8.57, [(0.245, f0), (0.245, f1 - 0.03), (0.27, f1 + 0.02), (0.31, f1 + 0.02), (0.335, f1 - 0.02), (0.335, f0)], seg=22)
    cappello(0.0, 1.90, 9.26, 7.50, d, 0.26)
    kit.box(CR, -1.68, 1.68, 8.90, 9.02, d - 0.25, d + 0.03)
    # colonnine, capitelli, basi
    for x in (-XC, 0.0, XC):
        kit.lathe(CR, x, d - 0.15, 4.29, [(0.0, 0.18), (0.10, 0.18), (0.13, 0.15), (0.17, 0.165), (0.21, 0.125), (2.94, H), (2.96, 0.15), (3.0, 0.15), (3.02, 0.115), (3.10, 0.17)], seg=12)
        kit.box(CR, x - 0.19, x + 0.19, 7.38, 7.48, d - 0.34, d + 0.04)
        kit.box(CR, x - 0.175, x + 0.175, 7.33, 7.39, d - 0.325, d + 0.025)
        kit.box(CR, x - 0.20, x + 0.20, 4.28, 4.34, d - 0.35, d + 0.05)
        if x:
            s = 1 if x > 0 else -1
            kit.box(CR, min(x, x + s * 0.17), max(x, x + s * 0.17), 4.28, 7.47, d - 0.46, d - 0.17)
    # balaustra ad archetti acuti
    for s in (-1, 1):
        a, b = min(s * 0.12, s * 1.41), max(s * 0.12, s * 1.41)
        kit.box(CR, a, b, 5.10, 5.24, d - 0.21, d - 0.09)
        kit.box(CR, a, b, 5.24, 5.32, d - 0.25, d - 0.05)
        p = (b - a) / 5
        solido(CR, [(a, 4.29), (b, 4.29), (b, 5.11), (a, 5.11)], [(vano(p * 0.32, 4.32, 4.86, 5.05, 3, a + p * (i + 0.5)), None) for i in range(5)], d - 0.19, d - 0.11)


def portale(d):
    """portone a sesto acuto con due archetti, il tondo a quadrifoglio e il pendente in mezzo."""
    n = 10
    stanza(GR, -1.12, 1.12, 0.02, 3.72, d - 2.4, d - 0.44)
    kit.box(LE, -0.72, 0.72, 0.02, 2.65, d - 2.4, d - 2.33)
    for s in (-1, 1):
        for z0, z1 in ((0.20, 0.95), (1.08, 2.45)):
            kit.box(PE, min(s * 0.10, s * 0.60), max(s * 0.10, s * 0.60), z0, z1, d - 2.34, d - 2.31)
    fuori, dentro = acuto(1.33, 2.60, 3.80, n, raggio=1.72), acuto(1.06, 2.60, 3.50, n, raggio=1.46)
    v = [kit.P(x + (u - x) * t, z + (w - z) * t, dd) for (x, z), (u, w) in zip(dentro, fuori) for t, dd in ((0, d - 0.30), (0, d + 0.02), (0.3, d + 0.09), (0.7, d + 0.12), (1, d + 0.07), (1, d - 0.05))]
    m = len(dentro)
    kit.add(CR, v, [[6 * i + k, 6 * i + 6 + k, 6 * i + 6 + (k + 1) % 6, 6 * i + (k + 1) % 6] for i in range(m - 1) for k in range(6)] + [list(range(6)), list(range(6 * m - 6, 6 * m))[::-1]])
    ar = acuto(0.50, 2.62, 3.20, 7, 0.55, 0.05, 0.75)
    al = [(-x, z) for x, z in ar[::-1]]
    solido(RS, [(-1.10, 2.60), (al[-1][0], 2.60)] + al[::-1] + [(0.0, 2.55)] + ar[::-1] + [(1.10, 2.60)] + acuto(1.10, 2.61, 3.54, n, raggio=1.5), [(quadrifoglio(0, 3.20, 0.13), None)], d - 0.24, d - 0.03)
    for s in (-1, 1):
        lin = [(s * x, z) for x, z in acuto(0.50, 2.62, 3.20, 7, 0.55, 0.0, 0.75)]
        nastro(CR, lin[7:] + [(s * 0.02, 2.56)], 0.10, d - 0.26, d + 0.035)
        nastro(CR, lin[:8], 0.06, d - 0.26, d + 0.0)
        # pilastri a fascio con capitello
        for x, r, dd in ((1.00, 0.085, -0.10), (1.13, 0.10, 0.0), (1.26, 0.085, 0.0)):
            kit.cyl(CR, s * x, d + dd, 0.0, 2.38, r, seg=9)
        kit.box(CR, min(s * 0.95, s * 1.36), max(s * 0.95, s * 1.36), 0.0, 0.16, d - 0.35, d + 0.14)
        for z0, z1, q in ((2.36, 2.43, 0.0), (2.43, 2.53, 0.035), (2.53, 2.62, 0.075)):
            kit.box(CR, min(s * (0.93 - q * 0.6), s * (1.35 + q)), max(s * (0.93 - q * 0.6), s * (1.35 + q)), z0, z1, d - 0.33, d + 0.10 + q)
        kit.box(CR, min(s * 0.95, s * 1.16), max(s * 0.95, s * 1.16), 0.0, 2.40, d - 0.44, d - 0.10)
    scultura.tornito(CR, 0.0, 3.20, [(0.155, d - 0.26), (0.155, d + 0.01), (0.175, d + 0.05), (0.215, d + 0.05), (0.235, d + 0.0), (0.235, d - 0.26)], seg=18)
    kit.lathe(CR, 0.0, d - 0.11, 2.20, [(0.0, 0.02), (0.05, 0.075), (0.10, 0.085), (0.16, 0.06), (0.20, 0.11), (0.26, 0.14), (0.30, 0.15), (0.36, 0.15)], seg=10)


def marcapiano(x0, x1, d, intreccio):
    """fascia fra i due piani: sulle facciate due nastri intrecciati a rombi, sui fianchi solo i due tondini."""
    for z0, z1 in ((ZB, ZB + 0.055), (ZF - 0.055, ZF)):
        kit.box(CR, x0, x1, z0, z1, d - 0.05, d + 0.085)
    if not intreccio:
        return
    kit.box(RS, x0, x1, ZB, ZF, d - 0.05, d + 0.012)
    zm, h, p = (ZB + ZF) / 2, 0.095, 1.0
    n = round((x1 - x0) / p * 4)
    for s in (-1, 1):
        nastro(CR, [(x0 + (x1 - x0) * i / n, zm + s * h * (0, 1, 0, -1)[i % 4]) for i in range(n + 1)], 0.050, d, d + (0.052 if s > 0 else 0.046))
        nastro(CR, [(x0 + (x1 - x0) * (i + 0.5) / n, zm + s * h * (1, 1, -1, -1)[i % 4]) for i in range(n)], 0.040, d, d + (0.042 if s > 0 else 0.037))


def archetti(x0, x1, passo, d, dove=None):
    """fregio di archetti appesi sotto la cornice: lastra crema col bordo di sotto smerlato."""
    dove = dove or (lambda x, z, q: kit.P(x, z, d + q))
    n = round((x1 - x0) / passo)
    forma = [(0.0, 0.0), (0.09, 0.005), (0.15, 0.07), (0.30, 0.16), (0.50, 0.225), (0.70, 0.16), (0.85, 0.07), (0.91, 0.005)]
    lin = [(x0 + (x1 - x0) * (i + t) / n, ZG + z) for i in range(n) for t, z in forma] + [(x1, ZG)]
    v = []
    for x, z in lin:
        v += [dove(x, ZC - 0.02, 0.10), dove(x, z, 0.10), dove(x, z, -0.02)]
    kit.add(CR, v, [[3 * i + a, 3 * i + 3 + a, 3 * i + 4 + a, 3 * i + 1 + a] for i in range(len(lin) - 1) for a in (0, 1)] + [[3 * i, 3 * i + 2, 3 * i + 5, 3 * i + 3] for i in range(len(lin) - 1)])


def parapetto(w, d, n):
    """parapetto di riquadri rossi con un quadrifoglio passante ciascuno, fra lesene crema."""
    x0 = w - 1.24
    kit.wedge(CR, -x0 - 0.1, x0 + 0.1, [(d - 0.36, ZC - 0.10), (d + 0.10, ZC - 0.10), (d + 0.14, ZC - 0.03), (d + 0.20, ZC + 0.02), (d + 0.21, ZC + 0.10), (d + 0.08, ZC + 0.17), (d - 0.36, ZC + 0.17)])
    z0, z1, p = ZC + 0.15, ZP - 0.10, 2 * x0 / n
    solido(RS, [(-x0, z0), (x0, z0), (x0, z1), (-x0, z1)], [(quadrifoglio(-x0 + p * (i + 0.5), (z0 + z1) / 2, 0.255, 5), None) for i in range(n)], d - 0.18, d - 0.02)
    for i in range(n + 1):
        x = -x0 + p * i
        kit.box(CR, x - 0.065, x + 0.065, z0, z1, d - 0.21, d + 0.025)
    kit.box(CR, -x0, x0, z0, z0 + 0.05, d - 0.205, d + 0.012)
    kit.box(CR, -x0, x0, z1 - 0.05, z1, d - 0.205, d + 0.012)
    kit.box(CR, -x0 - 0.05, x0 + 0.05, z1, ZP, d - 0.25, d + 0.07)


def facciata(ny):
    """prospetto con portale e loggia: a nord sulla strada e, uguale, a sud verso il mare."""
    lato(0, ny)
    d, w = WB, A - 1.0
    fori = [(vano(1.10, 0.0, 2.62, 3.56, 10, raggio=1.5), None), ([(1.68, 4.29), (1.68, 9.0), (-1.68, 9.0), (-1.68, 4.29)], None)]
    for c in (-3.66, 3.66):
        fori += [(vano(0.44, 0.10, 2.42, 3.33, 7, c), d - 0.25), (vano(0.50, 5.38, 7.50, 8.36, 7, c), d - 0.22)]
    solido(RO, [(-w, -0.4), (w, -0.4), (w, ZC), (-w, ZC)], fori, d - 0.45, d)
    portale(d)
    loggia(d)
    for c in (-3.66, 3.66):
        porta_bassa(c, d, 0.12)
        finestra_alta(c, d)
    marcapiano(-w, w, d, True)
    archetti(-w, w, 0.365, d)
    parapetto(A, d, 13)
    kit.box(CR, -w, -1.36, -0.4, 0.12, d - 0.1, d + 0.05)
    kit.box(CR, 1.36, w, -0.4, 0.12, d - 0.1, d + 0.05)
    kit.box(PI, -1.12, 1.12, -0.4, 0.035, d - 0.47, d + 0.12)          # soglia
    # collisioni: muro col vano del portale
    urta_box(-A, -1.0, -0.3, ZP, 0.0, d)
    urta_box(1.0, A, -0.3, ZP, 0.0, d)
    urta_box(-1.0, 1.0, 2.7, ZP, 0.0, d)
    urta_box(-1.0, 1.0, -0.3, 2.7, 0.0, d - 2.4)


def fianco(nx):
    """prospetto stretto: tre finestre per piano, al primo quelle di lato sono finte (murate)."""
    lato(nx, 0)
    d, w = WA, B - 1.0
    fori = []
    for c in (-2.80, 0.0, 2.80):
        fori += [(vano(0.44, 0.95, 2.42, 3.33, 7, c), d - (0.25 if not c else 0.10)), (vano(0.50, 5.38, 7.50, 8.36, 7, c), d - (0.22 if not c else 0.10))]
    solido(RO, [(-w, -0.4), (w, -0.4), (w, ZC), (-w, ZC)], fori, d - 0.45, d)
    for c in (-2.80, 0.0, 2.80):
        porta_bassa(c, d, 0.95, cieca=c != 0)
        finestra_alta(c, d, cieca=c != 0)
    marcapiano(-w, w, d, False)
    archetti(-w, w, 0.365, d)
    parapetto(B, d, 11)
    kit.box(CR, -w, w, -0.4, 0.12, d - 0.1, d + 0.05)
    if nx < 0:                                                       # il pluviale rosso del fianco est
        x = -0.82
        kit.tube(RT, (x, 8.95, d + 0.06), (x, 0.1, d + 0.06), 0.055, seg=8)
        kit.box(RT, x - 0.10, x + 0.10, 8.9, 9.12, d, d + 0.16)


# ---- torri -----------------------------------------------------------------------------------------------------------------
def torre(sx, sy):
    cx, cy = sx * A, sy * B
    k = 1 / math.sqrt(2)
    lato(sx * k, sy * k, cx, cy)
    kit.lathe(RT, 0, 0, 0, [(-0.4, R), (ZC, R)], seg=32)
    kit.lathe(CR, 0, 0, 0, [(-0.4, R + 0.05), (0.09, R + 0.05), (0.12, R)], seg=32)
    for z in (ZB, ZF - 0.055):
        kit.lathe(CR, 0, 0, z - 0.01, [(0.0, R), (0.012, R + 0.07), (0.055, R + 0.085), (0.075, R + 0.05), (0.08, R)], seg=32)
    giro = 2 * math.pi * R
    archetti(0, giro, giro / 24, 0, lambda x, z, q: kit.P((R + q) * math.sin(x / R), z, (R + q) * math.cos(x / R)))
    kit.lathe(CR, 0, 0, 0, [(ZC - 0.06, R + 0.05), (ZC, R + 0.12), (ZC + 0.12, R + 0.13), (ZC + 0.20, R + 0.19), (ZC + 0.36, R + 0.21), (ZC + 0.42, R + 0.17), (ZC + 0.60, 1.16)], seg=32)
    # finestre in diagonale
    for z0, zs, za in ((5.36, 6.75, 7.30), (0.95, 2.45, 3.05)):
        dentro, fuori = vano(0.30, z0, zs, za - 0.13, 6), vano(0.42, z0, zs, za + 0.04, 6)
        anello(CR, dentro, fuori, [(0.0, R - 0.05), (0.0, R + 0.05), (0.35, R + 0.09), (0.75, R + 0.09), (1.0, R + 0.04), (1.0, R - 0.12)])
        kit.prism(PE if z0 > 3 else VT, dentro, R - 0.03, R + 0.018)
        kit.box(LE, -0.02, 0.02, z0, za - 0.15, R, R + 0.03)
        kit.box(CR, -0.47, 0.47, z0 - 0.12, z0 + 0.01, R - 0.15, R + 0.14)
    lanterna(cx, cy, math.atan2(sy, sx))
    pianta = [(cx + (R + 0.02) * math.cos(math.pi * i / 6), cy + (R + 0.02) * math.sin(math.pi * i / 6)) for i in range(12)]
    urta(pianta, -0.3, ZC + 0.6)
    otto = lambda r: [(cx + r * math.cos(math.pi * (i + 0.5) / 4), cy + r * math.sin(math.pi * (i + 0.5) / 4)) for i in range(8)]
    urta(otto(1.3), ZC, 13.05)
    urta(otto(1.2), 13.05, 15.0, otto(0.1))


def lanterna(cx, cy, a0):
    """otto facce: quattro aperte ad arco acuto (in diagonale), quattro cieche; ghimberghe traforate attorno alla guglia."""
    z0, z1 = ZC + 0.55, 12.88
    t = math.tan(math.pi / 8)
    for i in range(8):
        a = a0 + i * math.pi / 4
        lato(math.cos(a), math.sin(a), cx, cy)
        w = OT * t
        fori = [(vano(0.26, z0 + 0.08, 11.80, 12.42, 6), None)] if i % 2 == 0 else [([(w - 0.13, z0 + 0.06), (w - 0.13, z1 - 0.1), (0.13 - w, z1 - 0.1), (0.13 - w, z0 + 0.06)], OT - 0.05)]
        T0 = lambda x, z, d: kit.P(x * d / OT, z, d)                 # le facce si toccano a quartabuono
        solido(RT, [(-w, z0), (w, z0), (w, z1), (-w, z1)], fori, OT - 0.22, OT, T0)
        # cornice
        pr = [(OT - 0.25, z1 - 0.06), (OT + 0.02, z1 - 0.06), (OT + 0.05, z1 + 0.02), (OT + 0.15, z1 + 0.08), (OT + 0.16, z1 + 0.17), (OT - 0.25, z1 + 0.20)]
        v = [kit.P(s * d * t, z, d) for s in (-1, 1) for d, z in pr]
        m = len(pr)
        kit.add(CR, v, [[j, (j + 1) % m, m + (j + 1) % m, m + j] for j in range(m)] + [list(range(m))[::-1], list(range(m, 2 * m))])
        # ghimberga: triangolo col trifoglio passante, orlo crema
        g0, g1, gw, gd = z1 + 0.15, z1 + 1.12, 0.43, OT - 0.06
        solido(RS, [(-gw, g0), (gw, g0), (0.05, g1), (-0.05, g1)], [(trifoglio(0, g0 + 0.36, 0.22), None)], gd - 0.12, gd)
        for s in (-1, 1):
            nastro(CR, [(s * (gw + 0.02), g0), (0.0, g1 + 0.06)], 0.09, gd - 0.14, gd + 0.035)
        nastro(CR, [(-gw, g0 + 0.10), (-0.18, g0 + 0.05), (0.0, g0 + 0.13), (0.18, g0 + 0.05), (gw, g0 + 0.10)], 0.07, gd - 0.10, gd + 0.02)
        # colonnina sullo spigolo
        a += math.pi / 8
        lato(math.cos(a), math.sin(a), cx, cy)
        rs = OT / math.cos(math.pi / 8)
        kit.cyl(CR, 0.0, rs - 0.035, z0, z1 - 0.02, 0.075, seg=8)
        kit.lathe(CR, 0.0, rs + 0.0, z1 - 0.06, [(0.0, 0.08), (0.10, 0.15), (0.20, 0.16), (0.24, 0.10)], seg=8)
    # soffitto, guglia a otto spicchi, banderuola
    lato(math.cos(a0 + math.pi / 8), math.sin(a0 + math.pi / 8), cx, cy)
    kit.lathe(RT, 0, 0, 0, [(12.60, 1.12), (z1 + 0.12, 1.18)], seg=8)
    kit.lathe(RT, 0, 0, 0, [(z1 + 0.12, 1.10), (z1 + 0.30, 1.04), (15.02, 0.055), (15.10, 0.02)], seg=8)
    kit.cyl(TT, 0, 0, z0 - 0.1, z0 + 0.02, 1.2, seg=8)
    kit.cyl(FE, 0, 0, 15.0, 15.85, 0.018, seg=5)
    kit.ball(FE, 0, 15.88, 0, 0.045, 6)
    lato(-0.43, 0.90, cx, cy)
    kit.prism(FE, [(0.02, 15.55), (0.42, 15.50), (0.32, 15.63), (0.42, 15.78), (0.02, 15.76)], -0.012, 0.012)


def tetto():
    kit.set_origin()
    kit.slab(TT, [(-WA + 0.3, -WB + 0.3), (WA - 0.3, -WB + 0.3), (WA - 0.3, WB - 0.3), (-WA + 0.3, WB - 0.3)], ZC - 0.1, ZC + 0.12)
    # torrino della scala, col parapetto a riquadri
    lato(0, -1)
    x0, x1, d0, d1, z = -1.6, 2.6, -0.9, 0.55, 14.22
    kit.box(RO, x0, x1, ZC, z - 1.08, d0, d1)
    kit.wedge(CR, x0 - 0.10, x1 + 0.10, [(d0 - 0.10, z - 1.18), (d1 + 0.10, z - 1.18), (d1 + 0.10, z - 1.04), (d0 - 0.10, z - 1.04)])
    p = (x1 - x0) / 4
    for d in (d0, d1 - 0.12):
        solido(RS, [(x0, z - 1.05), (x1, z - 1.05), (x1, z - 0.08), (x0, z - 0.08)], [(quadrifoglio(x0 + p * (i + 0.5), z - 0.56, 0.22, 4), None) for i in range(4)], d, d + 0.12)
        for i in range(5):
            kit.box(CR, x0 + p * i - 0.06, x0 + p * i + 0.06, z - 1.05, z - 0.08, d - 0.03, d + 0.15)
    for x in (x0, x1 - 0.12):
        kit.box(RS, x, x + 0.12, z - 1.05, z - 0.08, d0 + 0.1, d1 - 0.1)
    for d in (d0, d1 - 0.12):
        kit.box(CR, x0 - 0.07, x1 + 0.07, z - 0.09, z, d - 0.07, d + 0.19)
    for x in (x0, x1 - 0.12):
        kit.box(CR, x - 0.07, x + 0.19, z - 0.09, z, d0 + 0.1, d1 - 0.1)
    kit.box(RO, x1 - 1.9, x1 + 0.2, ZC, ZC + 2.2, d0 - 1.3, d0 + 0.05)              # corpo basso della scala
    kit.box(CR, x1 - 2.0, x1 + 0.3, ZC + 2.2, ZC + 2.32, d0 - 1.4, d0 + 0.05)
    lato(0, 1)
    kit.box(LE, 0.9, 1.75, ZC, ZC + 1.95, 2.20, 2.23)


def terrazzino():
    """a sud, davanti al portale verso il mare: ripiano basso di pietra con un gradone per parte."""
    lato(0, 1)
    d = WB
    x, l, h = 4.6, 2.3, 0.42
    kit.box(PI, -x, x, -0.4, h - 0.10, d - 0.3, d + l)
    kit.box(PI, -x - 0.05, x + 0.05, h - 0.10, h, d - 0.3, d + l + 0.05)
    for i in range(2):
        for s in (-1, 1):
            a, b = s * (x + 0.36 * i), s * (x + 0.36 * (i + 1))
            kit.box(PI, min(a, b), max(a, b), -0.4, h - 0.14 * (i + 1), d + 0.5, d + l)
        kit.box(PI, -1.3, 1.3, -0.4, h - 0.14 * (i + 1), d + l + 0.36 * i, d + l + 0.36 * (i + 1))
    urta_box(-x, x, -0.3, h, d - 0.3, d + l)
    for s in (-1, 1):
        p = [kit.P(s * u, 0, q)[:2] for u, q in ((x, d + 0.5), (x, d + l), (x + 1.0, d + l), (x + 1.0, d + 0.5))]
        cima = [kit.P(s * u, 0, q)[:2] for u, q in ((x, d + 0.5), (x, d + l), (x + 0.02, d + l), (x + 0.02, d + 0.5))]
        urta(p, -0.02, h, cima)
    p = [kit.P(u, 0, q)[:2] for u, q in ((-1.3, d + l), (1.3, d + l), (1.3, d + l + 1.0), (-1.3, d + l + 1.0))]
    urta(p, -0.02, h, [kit.P(u, 0, q)[:2] for u, q in ((-1.3, d + l), (1.3, d + l), (1.3, d + l + 0.02), (-1.3, d + l + 0.02))])


kit.COLORS[BI + "2"], kit.TILE[BI + "2"] = (0.80, 0.79, 0.75), 1.0


def main():
    global SOL
    bozza = "bozza" in sys.argv
    kit.start()
    SOL = scultura.collisioni_inizio()
    SOL(False)
    facciata(-1)
    facciata(1)
    fianco(1)
    fianco(-1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            torre(sx, sy)
    tetto()
    terrazzino()
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        occhi = [(x, s * (WB + 6), z) for s in (-1, 1) for x in (-2, 2) for z in (1.7, 6.0)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi, gira=False))
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((RO, BI, GR))
    ob["lod1_via"] = ",".join((LE, BI + "2"))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.002, l=128: ("rumore", l, v, p)
    img = scultura.pietre_texture("leuca_mel_", 1876, {
        RO: ("conci", 256, 8, 1, 0.012, 0.52, 0.05, 0.012, False), RT: r(0.06, 0.002, 256), RS: r(0.05), CR: r(0.06, 0.004), BI: r(0.03), GR: r(0.05), TT: r(0.10, 0.01), PI: r(0.10, 0.02), PE: ("conci", 128, 8, 1, 0.02, 0.55, 0.02, 0.05, False),
        VT: r(0.10, 0.0), LE: r(0.06, 0.0), FE: r(0.10, 0.0), SC: r(0.05, 0.0), BI + "2": r(0.03, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
