"""
Chiesa del Sacro Cuore a Gallipoli, su Piazza Tellini: facciata di pietra bruna con quattro pilastri a coste alti e smussati, i tre portali a
triangolo coi gradoni, il mosaico, il rosone traforato; a sinistra il campanile a riseghe con l'orologio e l'ala del convento col portico;
davanti il cortile con la cancellata, gli ulivi e le panchine. Dietro navata, transetto e cupola bassa.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md; pezzi comuni in facciata.py.

    blender -b Modelli/gallipoli_sacro_cuore.blend --python Modelli/gallipoli_sacro_cuore.py [-- bozza]
    blender -b Modelli/gallipoli_sacro_cuore.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto di fronte (Tools/sorgenti/gallipoli_sacro_cuore/misure.json), scala da foto aerea e carta tecnica. Stime: LEGGIMI.md.
"""
import math
import os
import sys

import bmesh
import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facciata as F  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from facciata import LAT, anello, arco, box, conci, corsa, disco, fascia, giro, intonaco, lastra, prisma, rett, solido, tra, tube  # noqa: E402

TR, TL, TP, PI, PC, IN, ZZ, RO, MO, PV, LE, BU, VE, FE, BR, QU, TE, CU, BI, ZO, PA, FO, TK = F.prepara("gallipoli_sacro_cuore", "gallipoli_scu_", "gsc_", {
    "travertino": ((0.755, 0.715, 0.660), 2.36), "licheni": ((0.700, 0.640, 0.565), 2.36), "filari": ((0.780, 0.725, 0.670), 1.92), "pietra": ((0.530, 0.445, 0.348), 2.1), "chiara": ((0.735, 0.650, 0.535), 1.8),
    "intonaco": ((0.545, 0.450, 0.365), 5.0), "zigzag": ((0.720, 0.640, 0.520), 1.6), "transenna": ((0.690, 0.610, 0.510), 5.0), "mosaico": ((0.760, 0.600, 0.220), 3.5),
    "porta": ((0.075, 0.160, 0.150), 1.6), "legno": ((0.330, 0.150, 0.120), 1.2), "buio": ((0.060, 0.055, 0.052), 1.0), "vetri": ((0.115, 0.145, 0.190), 1.0),
    "ferro": ((0.225, 0.215, 0.190), 0.5), "bronzo": ((0.200, 0.215, 0.200), 1.0), "quadrante": ((0.820, 0.835, 0.830), 1.2), "tetti": ((0.655, 0.620, 0.560), 4.0),
    "cupola": ((0.690, 0.700, 0.710), 2.0), "bianco": ((0.830, 0.830, 0.815), 2.0), "zoccolo": ((0.620, 0.560, 0.450), 2.4), "pavimento": ((0.660, 0.640, 0.600), 3.0),
    "foglie": ((0.325, 0.350, 0.265), 1.0), "tronco": ((0.300, 0.255, 0.215), 0.8)}, ("chiara", "pietra", "ferro", "foglie", "legno", "travertino", "transenna", "porta"))
FONDO = F.FONDO

# ---- misure (metà destra; d = 0 è il filo del muro bruno) ----------------------------------------------------------------------------------------------
XP, XS = 4.26, 9.05                                         # spigolo davanti dei pilastri grandi e piccoli
ZP, ZS = 25.60, 17.24                                       # cime
DR, GR = 0.62, 0.136                                        # sporgenza dello spigolo, gradino di ogni costa
ZV, Q3 = 4.25, math.sqrt(3)                                 # punto in cui nascono i triangoli, pendenza (60 gradi)
ZN = 20.82                                                  # cima del muro del rosone
RX, RZ = 0.14, 16.62                                        # rosone
XF = 9.50                                                   # fianchi della chiesa
TX, TD0, TD1 = -10.985, -11.60, -6.50                       # campanile: asse, dietro e davanti della base
CX0, CX1, CD0, CD1 = -28.20, -15.38, -41.80, -0.69          # convento
ND, PD = -7.27, -4.30                                       # muro in fondo alla rientranza, fronte del portico
ZC, ZT = 17.05, 15.40                                       # cima del parapetto e terrazza del convento
DC = 22.06                                                  # cancellata
GX0, GX1 = -2.19, 1.76                                      # cancello


def _verso(v, f):
    """facce di pezzi chiusi girate tutte verso fuori (quelle da vicino le gira kit.build, quelle da lontano no)."""
    bm = bmesh.new()
    p = [bm.verts.new(q) for q in v]
    for g in {tuple(sorted(g)): g for g in f}.values():
        bm.faces.new([p[i] for i in g])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    g = [[q.index for q in h.verts] for h in bm.faces]
    bm.free()
    return v, g


def lontana(mat, f):
    """f(materiale) costruisce la versione semplice che si vede solo da lontano."""
    f("_lontano")
    scultura._LONTANO.append((mat, *_verso(*F.kit.parts.pop("_lontano"))))


# ---- pilastri ------------------------------------------------------------------------------------------------------------------------------------------
def _coste(xr, fuori, dentro):
    """coste di un pilastro dal suo spigolo: (da, a, sporgenza, quanto scende la cima ai due capi), x misurate dall'asse della chiesa."""
    m = 0.1175
    c = [(xr - m, xr + m, DR, 0.0, 0.0)]
    n, w = 4, (fuori - xr - m) / 4
    c += [(xr + m + w * k, xr + m + w * (k + 1), DR - GR * (k + 1), 0.0, 0.48 if k == n - 1 else 0.0) for k in range(n)]
    n = round((xr - m - dentro) / 0.236)
    w = (xr - m - dentro) / (n + 0.35)
    for k in range(n):
        c.append((xr - m - w * (k + 1), xr - m - w * k, DR - GR * (k + 1), 0.45 if k == n - 1 else 0.0, 0.0))
    return c + [(dentro, dentro + w * 0.35, DR - GR * (n + 1), 1.35, 0.45)]


def _prato(x):
    """sotto quale quota un pilastro è coperto dai triangoli dei portali."""
    h = min(abs(abs(x) - XP), abs(abs(x) - XS))
    return ZV + Q3 * h + 0.19


def pilastri():
    for s in LAT:
        for xr, a, b, zt, dietro in ((XP, 5.40, 2.33, ZP, -2.35), (XS, 10.107, 7.703, ZS, -2.15)):
            for x0, x1, d, g0, g1 in _coste(xr, a, b):
                m = (x0 + x1) / 2
                z = FONDO if abs(m - xr) < 0.01 or m > XS else _prato(m)
                p = [(s * x0, z), (s * x1, z), (s * x1, zt - g1), (s * x0, zt - g0)]
                prisma(TR, p if s > 0 else p[::-1], dietro, d)


# ---- triangoli dei portali ------------------------------------------------------------------------------------------------------------------------------
FASCE = ((0.0, 0.30, 0.62), (0.30, 0.58, 0.465), (0.58, 0.82, 0.31), (0.82, 1.28, 0.155))   # da dentro a fuori: scostamento e sporgenza


def _casa(c, w, p=0.0, h=0.0):
    """contorno a capanna di un portale: mezza larghezza w, spioventi a 60 gradi rientrati di p, stipiti di h."""
    a, x = ZV + Q3 * w - 2 * p, w - h
    return [(c + x, FONDO), (c + x, a - Q3 * x), (c, a), (c - x, a - Q3 * x), (c - x, FONDO)]


def portali():
    for c, w, passi in ((0.0, XP - 0.11, 4), (-6.655, 2.285, 4), (6.655, 2.285, 4)):
        grande = c == 0.0
        k = 1.0 if grande else 0.62                          # i triangoli piccoli hanno i gradoni di dentro più stretti
        den, fu = _casa(c, w, 0.89 * k, 0.95 * k), _casa(c, w)
        pr = [(0, -0.30), (0, 0.124)]
        for i in range(1, passi):
            pr += [(i / passi, 0.124 * i), (i / passi, 0.124 * (i + 1))]
        pr += [(1, 0.496), (1, DR), (1.001, DR), (1.001, -0.1)]
        fascia(TR, den, fu, pr)
        z = ZV + Q3 * w
        for a, b, d in FASCE:                                # gradoni che risalgono verso il muro
            q = [(c + w, z - Q3 * w + 2 * a), (c + w, z - Q3 * w + 2 * b), (c, z + 2 * b), (c - w, z - Q3 * w + 2 * b), (c - w, z - Q3 * w + 2 * a), (c, z + 2 * a)]
            prisma(TL if grande and a == 0.30 else TR, q, -0.10, d)
        # parete a filari e porta
        x, a = den[0][0] - c, den[2][1]
        muro = [(c - x - 0.02, FONDO), (c + x + 0.02, FONDO), (c + x + 0.02, a - Q3 * x), (c, a + 0.02), (c - x - 0.02, a - Q3 * x)]
        if grande:
            pw, z0, z1, sm = 1.655, 0.37, 4.27, 0.36
        else:
            pw, z0, z1, sm = 0.755, 0.39, 3.62, 0.22
        porta = [(c - pw, z0), (c + pw, z0), (c + pw, z1 - sm), (c + pw - sm * 0.62, z1), (c - pw + sm * 0.62, z1), (c - pw, z1 - sm)]
        solido(TP, muro, [(porta, -0.40)], -0.60, 0.0)
        _porta(c, pw, z0, z1, sm, PV)


def _porta(c, w, z0, z1, sm, mat):
    q = [(c - w, z0), (c + w, z0), (c + w, z1 - sm), (c + w - sm * 0.62, z1), (c - w + sm * 0.62, z1), (c - w, z1 - sm)]
    prisma(mat, q, -0.42, -0.33)
    box(BU, c - 0.008, c + 0.008, z0, z1 - 0.02, -0.34, -0.322)
    f, n = F.fini(mat), 4 if w > 1 else 3
    for s in LAT:
        for i in range(n):                                   # quadri con la losanga
            a, b = z0 + 0.16 + (z1 - sm - z0 - 0.16) * i / n, z0 + (z1 - sm - z0 - 0.16) * (i + 1) / n + 0.06
            x0, x1 = tra(s, 0.12, w - 0.14)
            x0, x1, m, t = c + x0, c + x1, c + s * (w - 0.02) / 2, (a + b) / 2
            anello(f, rett(x0 + 0.05, x1 - 0.05, a + 0.05, b - 0.05), rett(x0, x1, a, b), [(0, -0.335), (0, -0.300), (1, -0.300), (1, -0.335)])
            e, g = (x1 - x0) / 2 - 0.10, (b - a) / 2 - 0.10
            v = [F.kit.P(m - e, t, -0.332), F.kit.P(m, t - g, -0.332), F.kit.P(m + e, t, -0.332), F.kit.P(m, t + g, -0.332), F.kit.P(m, t, -0.290)]
            F.kit.add(f, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])


def mosaico():
    c, z0, z1, w = 0.03, 5.00, 7.926, 1.665
    prisma(MO, [(c - w, z0), (c + w, z0), (c, z1)], -0.02, 0.022)
    g = lambda e: [(c - w - e * Q3, z0 - e), (c + w + e * Q3, z0 - e), (c, z1 + 2 * e)]        # noqa: E731
    anello(F.fini(FE), g(0.0), g(0.020), [(0, 0.0), (0, 0.034), (1, 0.034), (1, 0.0)])
    # stemma sotto il mosaico
    q = [(-0.28, 5.14), (-0.31, 4.98), (-0.24, 4.62), (-0.10, 4.42), (0.03, 4.36), (0.16, 4.42), (0.30, 4.62), (0.37, 4.98), (0.34, 5.14), (0.20, 5.19), (0.03, 5.15), (-0.14, 5.19)]
    prisma(PC, q, -0.01, 0.085)
    f = F.fini(PC)
    k = lambda e: [(0.03 + (x - 0.03) * e, 4.79 + (z - 4.79) * e) for x, z in q]               # noqa: E731
    anello(f, k(0.72), k(0.92), [(0, 0.08), (0, 0.120), (1, 0.105), (1, 0.08)])
    for s in LAT:
        scultura.chiocciola(f, 0.03 + s * 0.25, 5.10, 0.10, 0.08, 0.14, s, 1.3, 0.3)
        scultura.chiocciola(f, 0.03 + s * 0.13, 4.48, 0.08, 0.08, 0.13, -s, 1.2, 0.3)


# ---- muri della facciata -----------------------------------------------------------------------------------------------------------------------------------
_cima = lambda x: 15.50 - 0.56 * (abs(x) - 5.36)            # noqa: E731  spiovente delle navatelle


def muri():
    r = 2.32
    buco = [(RX + r * math.cos(2 * math.pi * k / 40), RZ + r * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    solido(PI, [(-4.9, ZN - 0.12), (-4.9, ZV - 0.6), (0.0, ZV + Q3 * XP + 0.15), (4.9, ZV - 0.6), (4.9, ZN - 0.12)], [(buco, None)], -0.95, 0.0)
    box(PC, -4.95, 4.95, ZN - 0.12, ZN, -0.98, 0.035)
    for s in LAT:
        q = [(5.0, _cima(5.0) - 0.24), (5.0, 5.0), (6.655, ZV + Q3 * 2.285 + 0.15), (8.9, ZV - 0.3), (XF, ZV - 0.3), (XF, _cima(XF) - 0.24)]
        prisma(PI, [(s * x, z) for x, z in (q if s < 0 else q[::-1])], -0.80, 0.0)
        # copertina inclinata
        c = [(4.9, _cima(4.9)), (4.9, _cima(4.9) - 0.25), (XF + 0.02, _cima(XF) - 0.25), (XF + 0.02, _cima(XF))]
        prisma(PC, [(s * x, z) for x, z in (c if s < 0 else c[::-1])], -0.86, 0.17)
        # archetti pensili che salgono con lo spiovente
        a, p, giu = 0.155, 0.493, 0.0
        g = []
        x = 8.03
        g += [(8.20, _cima(8.20) - 0.24), (8.20, _cima(x) - 0.90)]
        for k in range(5):
            m = 7.54 - p * k
            z = _cima(m) - 0.54 - a
            u, v = m + a, m - a
            g += [(u, _cima(u + 0.09) - 0.90), (u, z)] + [(m + a * math.cos(math.pi * i / 6), z + a * math.sin(math.pi * i / 6)) for i in range(1, 6)] + [(v, z), (v, _cima(v - 0.09) - 0.90)]
        g += [(5.1, _cima(5.40) - 0.90), (5.1, _cima(5.1) - 0.24)]
        f = lambda mat, g=g, s=s: prisma(mat, [(s * x, z) for x, z in (g if s < 0 else g[::-1])], -0.02, 0.115)     # noqa: E731
        f(F.fini(PI))
        lontana(PI, lambda mat, s=s: prisma(mat, [(s * x, z) for x, z in ((8.2, _cima(8.2) - 0.24), (8.2, _cima(8.2) - 0.75), (5.1, _cima(5.1) - 0.75), (5.1, _cima(5.1) - 0.24))][::-s], -0.02, 0.115))
        for k in range(6):                                   # mensoline chiare
            m = 7.54 + p / 2 - p * k
            z = _cima(m) - 0.90
            box(F.fini(PC), s * m - 0.105, s * m + 0.105, z - 0.10, z + 0.01, -0.01, 0.150), box(F.fini(PC), s * m - 0.075, s * m + 0.075, z - 0.20, z - 0.10, -0.01, 0.100)
    # pedana davanti ai portali
    for z, d in ((0.355, 1.60), (0.235, 1.92), (0.110, 2.24)):
        q = [(-8.55, -0.3), (8.55, -0.3), (8.55, d - 0.5), (8.05, d), (-8.05, d), (-8.55, d - 0.5)]
        lastra(PA, q[::-1], FONDO, z)


def rosone():
    with F.spostato(RX):
        c = lambda r, n=40: giro(0.0, RZ, r, r, n)          # noqa: E731
        disco(RO, 0.0, RZ, 2.20, -0.72, -0.62, 40)
        pr = [(-0.50, -0.70), (-0.50, -0.56), (-0.36, -0.52), (-0.34, -0.36), (-0.20, -0.32), (-0.16, -0.12), (-0.02, -0.08), (0, 0.045), (0.20, 0.060), (0.30, 0.105), (0.52, 0.125), (0.62, 0.090), (0.74, 0.085), (0.84, 0.060), (1, 0.050), (1, -0.05)]
        anello(F.fini(PC), c(2.27), c(2.59), pr)
        lontana(PC, lambda m: anello(m, giro(0.0, RZ, 2.27, 2.27, 18), giro(0.0, RZ, 2.59, 2.59, 18), [(-0.5, -0.66), (0, 0.05), (0.6, 0.11), (1, 0.05), (1, -0.05)]))
        f = F.fini(RO)
        anello(f, c(1.30, 36), c(1.43, 36), [(0, -0.63), (0, -0.50), (0.5, -0.47), (1, -0.50), (1, -0.63)])
        anello(f, c(0.175, 16), c(0.37, 16), [(0, -0.63), (0, -0.49), (0.4, -0.44), (0.8, -0.46), (1, -0.50), (1, -0.63)])
        disco(BU, 0.0, RZ, 0.18, -0.63, -0.615, 16)
        for k in range(12):
            t = math.pi / 6 * k
            u, v = math.cos(t), math.sin(t)
            p = lambda r, w: (r * u - w * v, RZ + r * v + w * u)                                # noqa: E731
            prisma(f, [p(0.34, -0.045), p(1.32, -0.034), p(1.32, 0.034), p(0.34, 0.045)], -0.63, -0.535)
            prisma(f, [p(1.12, -0.060), p(1.34, -0.075), p(1.34, 0.075), p(1.12, 0.060)], -0.63, -0.515)
            # archetti intrecciati: ognuno scavalca un raggio
            g = [(1.420 + 0.670 * math.cos(a), 0.670 * math.sin(a)) for a in (math.radians(-111 + 222 * i / 10) for i in range(11))]
            scultura.nastro(f, [(a * u - b * v, RZ + a * v + b * u) for a, b in g], 0.085, -0.63, -0.535 + 0.012 * (k % 2))


# ---- campanile -----------------------------------------------------------------------------------------------------------------------------------------------
def campanile():
    h = lambda e: (TX - 2.42 + e, TX + 2.42 - e, TD0 + e, TD1 - e)                              # noqa: E731
    for e, z0, z1 in ((0.0, FONDO, 18.25), (0.31, 18.2, 19.50), (0.52, 19.4, 25.26)):
        x0, x1, d0, d1 = h(e)
        box(PI, x0, x1, z0, z1, d0, d1)
        if e < 0.5:
            q = [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)]
            corsa(PC, q, [(0.0, z1 - 0.10), (0.05, z1 - 0.08), (0.05, z1 + 0.03), (0.0, z1 + 0.04)], -0.25)
    x0, x1, d0, d1 = h(0.62)                                 # cella: quattro muri con tre luci, i cantonali di sotto sporgono di 10 cm
    luci = [(-1.133, -0.781), (-0.47, 0.528), (0.828, 1.18)]
    for a, b in (((x0, d1), (x1, d1)), ((x1, d1), (x1, d0)), ((x1, d0), (x0, d0)), ((x0, d0), (x0, d1))):
        with ldn.lato(a, b) as m:
            solido(PI, [(-m, 25.2), (m, 25.2), (m, 28.14), (-m, 28.14)], [(rett(p, q, 25.80, 27.56), None) for p, q in luci], -0.34, 0.0)
            box(PC, -1.22, 1.27, 25.70, 25.80, -0.30, 0.055)
            box(F.fini(PC), -m - 0.03, m + 0.03, 28.08, 28.16, -0.30, 0.035)
            for p, q in luci:                                # sguancio chiaro a sinistra di ogni luce
                box(F.fini(PC), p - 0.055, p + 0.005, 25.80, 27.56, -0.20, 0.012)
            # tetto: spicchio bianco e costoloni di pietra che salgono alla lanterna
            r = 1.62
            v = [F.kit.P(*p) for p in ((-r, 28.14, -0.12), (r, 28.14, -0.12), (0.46, 29.52, -m + 0.46), (-0.46, 29.52, -m + 0.46), (0.0, 28.14, -m))]
            F.kit.add(BI, v, [[0, 1, 2, 3], [1, 0, 4], [0, 3, 4], [2, 1, 4], [3, 2, 4]])
            for s in LAT:
                w = [((s * 1.18, 28.14, -0.05), (s * 0.62, 28.14, -0.05)), ((s * 0.44, 29.50, -m + 0.52), (s * 0.02, 29.16, -m + 0.78))]
                v = [F.kit.P(x, z + e, d) for e in (0.0, 0.07) for g in w for x, z, d in g]
                F.kit.add(PI, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [1, 5, 7, 3], [3, 7, 6, 2], [2, 6, 4, 0]])
            solido(PI, [(-0.46, 29.45), (0.46, 29.45), (0.46, 30.14), (-0.46, 30.14)], [(rett(*tra(s, 0.06, 0.34), 29.58, 30.02), None) for s in LAT], -m + 0.36, -m + 0.47)
            box(BI, 0.46, 0.76, 29.40, 30.10, -m - 0.0, -m + 0.40), box(BI, -0.76, -0.46, 29.40, 30.10, -m - 0.0, -m + 0.40)
    cx, cd = TX, (TD0 + TD1) / 2
    box(PC, cx - 0.62, cx + 0.62, 30.10, 30.21, cd - 0.62, cd + 0.62)
    box(BU, x0 + 0.33, x1 - 0.33, 25.22, 25.60, d0 + 0.33, d1 - 0.33), box(BU, cx - 0.40, cx + 0.40, 29.40, 30.12, cd - 0.34, cd + 0.34)
    F.kit.lathe(BR, cx + 0.02, cd + 0.9, 25.98, [(0.0, 0.53), (0.05, 0.52), (0.14, 0.43), (0.42, 0.33), (0.72, 0.29), (0.86, 0.22), (0.92, 0.08)], 1.0, 16)
    box(FE, x0 + 0.3, x1 - 0.3, 27.02, 27.18, cd + 0.82, cd + 0.98)
    for s in LAT:
        box(F.fini(FE), cx + s * 0.38 - 0.03, cx + s * 0.38 + 0.03, 26.4, 27.05, cd + 0.86, cd + 0.94)
    x0, x1, d0, d1 = h(0.52)
    for a, b in (((x0, d1), (x1, d1)), ((x1, d1), (x1, d0)), ((x1, d0), (x0, d0)), ((x0, d0), (x0, d1))):
        with ldn.lato(a, b) as m:
            for s in LAT:                                    # cantonali appena in rilievo
                box(PI, *tra(s, m - 0.36, m + 0.012), 19.5, 25.27, -0.10, 0.060)
            solido(PI, rett(-0.36, 0.38, 22.85, 24.15), [(rett(-0.235, 0.255, 23.02, 24.00), None)], 0.0, 0.045)
            box(BU, -0.24, 0.26, 23.0, 24.02, 0.0, 0.012), box(FE, -0.24, 0.26, 23.42, 23.45, 0.01, 0.022), box(FE, 0.0, 0.02, 23.0, 24.02, 0.01, 0.022)
            box(PC, -0.33, 0.36, 22.94, 23.02, 0.0, 0.085)
            if a[1] == b[1] and a[0] < b[0]:                 # orologio, solo davanti
                box(BI, -0.70, 0.70, 20.28, 21.64, -0.02, 0.05)
                box(PI, -0.88, 0.80, 21.64, 21.87, -0.02, 0.13)
                orologio(20.96, 0.555)


def orologio(z, r):
    disco(QU, 0.0, z, r, 0.0, 0.070, 32)
    anello(FE, giro(0, z, r, r, 32), giro(0, z, r + 0.022, r + 0.022, 32), [(0, 0.0), (0, 0.080), (1, 0.080), (1, 0.0)])
    f = F.fini(FE)
    for k in range(12):
        t = math.pi / 2 - math.pi / 6 * k
        for j in range((3, 1, 2, 3, 3, 2, 3, 3, 4, 3, 2, 3)[k]):
            u = t + (j - ((3, 1, 2, 3, 3, 2, 3, 3, 4, 3, 2, 3)[k] - 1) / 2) * 0.072
            c, e = math.cos(u), math.sin(u)
            prisma(f, [(q * r * c + a * e, z + q * r * e - a * c) for q, a in ((0.66, -0.010), (0.90, -0.010), (0.90, 0.010), (0.66, 0.010))], 0.065, 0.078)
    for t, l, w in ((math.radians(64), 0.36, 0.020), (math.radians(-10), 0.25, 0.026)):
        p = lambda a, o: (a * math.cos(t) - o * math.sin(t), z + a * math.sin(t) + o * math.cos(t))      # noqa: E731
        prisma(FE, [p(-0.08, w), p(-0.08, -w), p(l, -w * 0.5), p(l, w * 0.5)], 0.08, 0.092)


# ---- convento ----------------------------------------------------------------------------------------------------------------------------------------------------
def archetti(mat, x0, x1, z0, z1, passo, r, sp, piede=0.10):
    """fila di archetti pensili: un pezzo solo, coi piedini che scendono fino a z0; da lontano una fascia liscia."""
    n = max(1, round((x1 - x0) / passo))
    p = (x1 - x0) / n
    zi, g = z0 + (z1 - z0) * 0.52, [(x1, z1), (x0, z1)]
    for k in range(n):
        c = x0 + p * (k + 0.5)
        g += [(c - p / 2, z0) if k == 0 else (c - p / 2, z0 - 0.0), (c - r, z0 + 0.02), (c - r, zi)]
        g += [(c - r * math.cos(math.pi * i / 5), zi + r * math.sin(math.pi * i / 5)) for i in range(1, 5)] + [(c + r, zi), (c + r, z0 + 0.02)]
    g += [(x1, z0)]
    prisma(F.fini(mat), g, -0.02, sp)
    lontana(mat, lambda m: box(m, x0, x1, (z0 + z1) / 2, z1, -0.02, sp))


def _colonna(x, z0, z1, d, r):
    lontana(PC, lambda m: box(m, x - r, x + r, z0, z1, d - r, d + r))
    F.kit.lathe(F.fini(PC), x, d, z0, [(0.0, r * 1.7), (0.06, r * 1.7), (0.09, r * 1.1), (0.12, r), (z1 - z0 - 0.17, r * 0.92), (z1 - z0 - 0.13, r * 1.2), (z1 - z0 - 0.02, r * 1.9), (z1 - z0, r * 1.9)], 1.0, 8)


def trifora_alta(c):
    """trifora del piano di sopra dentro un grande arco chiaro."""
    fascia(PC, arco(c, 1.52, 11.56, 11.56, 16), arco(c, 1.92, 11.56, 11.56, 16), [(0, -0.30), (0, 0.050), (0.35, 0.062), (0.45, 0.040), (0.85, 0.050), (0.92, 0.085), (1, 0.085), (1, 0.0)])
    for s in LAT:
        box(PC, min(c + s * 1.36, c + s * 1.92), max(c + s * 1.36, c + s * 1.92), 11.44, 11.57, -0.25, 0.07)
        for x in (1.42, 1.62):
            _colonna(c + s * x, 10.24, 11.45, -0.06, 0.058)
        _colonna(c + s * 0.45, 10.24, 11.45, -0.12, 0.080)
    for k in (-1, 0, 1):
        x = c + k * 0.90
        fascia(PC, arco(x, 0.245, 11.56, 11.56, 8), arco(x, 0.445, 11.56, 11.56, 8), [(0, -0.30), (0, -0.09), (0.4, -0.06), (0.6, -0.09), (1, -0.04), (1, -0.30)])
        prisma(VE, arco(x, 0.27, 10.20, 11.56, 8), -0.29, -0.255)
        box(FE, x - 0.27, x + 0.27, 11.10, 11.125, -0.26, -0.24), box(FE, x - 0.012, x + 0.012, 10.2, 11.8, -0.26, -0.24)
    box(PC, c - 1.98, c + 1.98, 10.10, 10.23, -0.28, 0.115)


def trifora_bassa(c):
    """trifora del piano di mezzo: tre luci coi loro archi bianchi, colonnine e scuri di legno."""
    for k in (-1, 0, 1):
        x = c + k * 0.77
        fascia(PC, arco(x, 0.235, 7.60, 7.60, 8), arco(x, 0.385 if k else 0.45, 7.60, 7.60, 8), [(0, -0.22), (0, 0.075), (0.4, 0.100), (0.6, 0.080), (1, 0.105), (1, 0.0)])
        prisma(LE, arco(x, 0.26, 6.02, 7.60, 8), -0.21, -0.165)
        prisma(VE, arco(x, 0.20, 7.40, 7.60, 8), -0.18, -0.150)
        box(BU, x - 0.24, x + 0.24, 6.64, 6.67, -0.17, -0.158)
    for x in (-1.155, -0.385, 0.385, 1.155):
        _colonna(c + x, 6.02, 7.60, -0.02, 0.085)


def finestra_tonda(c, r, z0, zi, sp=0.05, f=PC):
    """finestra semplice ad arco, appoggiata al muro (lati che nessuna foto mostra)."""
    prisma(VE, arco(c, r, z0, zi, 8), 0.0, 0.015)
    g = lambda m, n: fascia(m, arco(c, r, z0, zi, n), arco(c, r + 0.17, z0, zi, n), [(0, 0.0), (0, sp), (1, sp), (1, 0.0)])     # noqa: E731
    g(F.fini(f), 8)
    lontana(f, lambda m: g(m, 4))
    box(f, c - r - 0.24, c + r + 0.24, z0 - 0.12, z0, 0.0, sp + 0.05)


def _lato_convento(a, b, assi, pieno=True):
    """muro del convento con cornicione a zigzag, archetti e file di finestre stimate."""
    with ldn.lato(a, b) as m:
        parapetto(-m, m)
        if pieno:
            archetti(PC, -m, m, 7.21, 8.09, 0.53, 0.185, 0.10)
            box(PC, -m, m, 5.72, 6.00, -0.05, 0.085)
        for x in assi:
            finestra_tonda(x, 0.42, 1.10, 2.75), finestra_tonda(x, 0.36, 10.25, 11.70)
            box(LE, x - 0.33, x + 0.33, 6.05, 7.05, 0.0, 0.02)


def parapetto(x0, x1):
    """fascia alta del convento: archetti, corsi a zigzag, cimasa."""
    box(ZZ, x0, x1, 15.58, 16.75, -0.30, 0.075)
    box(PC, x0, x1, 16.74, 17.05, -0.34, 0.110)
    archetti(PC, x0, x1, 15.20, 15.60, 0.44, 0.135, 0.105)


def convento():
    ax = (-18.19, -25.39)
    fori = []
    for c in ax:
        fori += [(arco(c, 1.52, 10.23, 11.56, 16), -0.30), ([(c - 1.05, 6.0)] + [(c - 1.05, 7.6)] + [(c + 1.05, 7.6), (c + 1.05, 6.0)], -0.22), (arco(c, 1.02, 1.05, 2.52, 12), -0.25)]
    muro = [(CX0, FONDO), (CX1, FONDO), (CX1, ZT + 0.2), (CX0, ZT + 0.2)]

    def fronte():
        with ldn.lato((CX0, CD1), (CX1, CD1)) as m:
            o = (CX0 + CX1) / 2
            sp = lambda g: [(x - o, z) for x, z in g]       # noqa: E731
            solido(IN, sp(muro), [(sp(g), e) for g, e in fori], -0.60, 0.0)
            parapetto(-m, m)
            for u, v in ((-m, ax[1] - o - 1.62), (ax[1] - o + 1.62, ax[0] - o - 1.62), (ax[0] - o + 1.62, m)):
                archetti(PC, u, v, 7.21, 8.09, 0.53, 0.185, 0.10)
            box(PC, -m, m + 0.085, 5.72, 6.00, -0.05, 0.085)
            for c in ax:
                trifora_alta(c - o), trifora_bassa(c - o)
                x = c - o
                prisma(VE, arco(x, 1.05, 1.02, 2.52, 12), -0.245, -0.215)
                fascia(PC, arco(x, 1.02, 1.05, 2.52, 12), arco(x, 1.22, 1.05, 2.52, 12), [(0, -0.24), (0, 0.03), (0.6, 0.05), (1, 0.035), (1, 0.0)])
                for k in range(1, 6):                        # raggi della lunetta e montanti
                    t = math.pi * k / 6
                    tube(PC, (x, 2.52, -0.20), (x + 1.02 * math.cos(t), 2.52 + 1.02 * math.sin(t), -0.20), 0.035, 0.035, 4)
                box(PC, x - 1.02, x + 1.02, 2.47, 2.57, -0.23, -0.16)
                for q in (-0.34, 0.34):
                    box(PC, x + q - 0.04, x + q + 0.04, 1.05, 2.5, -0.23, -0.17)
                box(PC, x - 1.25, x + 1.25, 0.93, 1.05, -0.1, 0.10)

    fronte()
    # corpi, coi tetti a terrazza
    for x0, x1, d0, d1 in ((CX0, CX1, -35.3, CD1 - 0.6), (CX0, -20.8, CD0, -35.2), (CX1 - 0.1, -9.55, -35.3, ND)):
        box(IN, x0, x1, FONDO, ZT + 0.2, d0, d1)
        box(TE, x0 + 0.25, x1 - 0.25, ZT + 0.1, ZT + 0.28, d0 + 0.25, d1 - 0.05)
    # fianco della rientranza e muro in fondo
    with ldn.lato((CX1, CD1), (CX1, ND)) as m:
        parapetto(-m, m), archetti(PC, -m, m, 7.21, 8.09, 0.53, 0.185, 0.10)
        box(PC, -m, m - (PD - ND), 5.72, 6.00, -0.05, 0.085)
        for z0, z1 in ((12.90, 14.55), (8.72, 10.32)):       # feritoie
            prisma(BU, arco(m - 0.80, 0.10, z0, z1 - 0.10, 5), 0.0, 0.012)
    a, b = CX1, TX - 2.42
    with ldn.lato((a, ND), (b, ND)) as m:
        parapetto(-m, m)
        archetti(PC, -m, m, 7.21, 8.09, 0.53, 0.185, 0.10)
        o = (a + b) / 2
        x = -14.46 - o
        prisma(VE, arco(x, 0.255, 10.13, 11.95, 8), 0.0, 0.02)       # monofora con le colonnine
        fascia(PC, arco(x, 0.255, 11.42, 11.95, 10), arco(x, 0.80, 11.42, 11.95, 10), [(0, 0.0), (0, 0.10), (0.45, 0.11), (0.5, 0.085), (0.9, 0.10), (1, 0.12), (1, 0.0)])
        for s in LAT:
            _colonna(x + s * 0.36, 10.13, 11.42, 0.07, 0.055), _colonna(x + s * 0.62, 10.13, 11.42, 0.05, 0.060)
        box(PC, x - 0.80, x + 0.80, 10.00, 10.13, 0.0, 0.16)
    portico()
    # lati e retro: finestre a senso
    p = [(-19.0 + 4.75 * k) for k in range(9)]
    _lato_convento((CX0, CD0), (CX0, CD1), p)
    _lato_convento((-20.8, CD0), (CX0, CD0), (-1.8, 1.8))
    for x0, x1, d0, d1, h in ((-19.8, -16.2, -31.0, -26.6, 2.6), (-24.6, -20.6, -16.8, -12.8, 2.4), (-18.7, -15.6, -8.8, -5.0, 2.4)):     # torrini delle scale
        box(IN, x0, x1, ZT, ZT + h, d0, d1), box(TE, x0 + 0.2, x1 - 0.2, ZT + h - 0.02, ZT + h + 0.05, d0 + 0.2, d1 - 0.2)
        box(PC, x0 - 0.06, x1 + 0.06, ZT + h - 0.02, ZT + h + 0.14, d1 - 0.18, d1 + 0.06)


def portico():
    """portico a tre archi nella rientranza, con la terrazza e la balaustra a losanghe."""
    x0, x1 = CX1, -9.55
    cc = [-14.19 + 1.82 * k for k in range(3)]
    with ldn.lato((x0, PD), (x1, PD)) as m:
        o = (x0 + x1) / 2
        solido(IN, rett(-m, m, FONDO, 5.74), [(arco(c - o, 0.76, FONDO + 0.02, 3.59, 10), None) for c in cc], -0.45, 0.0)
        for c in cc:
            c -= o
            fascia(IN, arco(c, 0.76, 3.59, 3.59, 12), arco(c, 0.89, 3.59, 3.59, 12), [(0, -0.05), (0, 0.135), (0.6, 0.155), (1, 0.135), (1, 0.0)])
            g = [(c - 0.905 * math.cos(math.pi * i / 12), 4.30 + 0.98 * math.sin(math.pi * i / 12) ** 0.8) for i in range(13)]
            prisma(IN, [(c - 0.905, 3.60), (c - 0.78, 3.60)] + [(c - 0.78 * math.cos(math.pi * i / 12), 3.60 + 0.78 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(c + 0.78, 3.60), (c + 0.905, 3.60)] + g[::-1], -0.02, 0.095)
            scultura.nastro(IN, g, 0.095, -0.02, 0.185)      # ghiera sporgente a festoni, che fa ombra
            for s in LAT:                                    # imposte
                box(IN, c + s * 0.835 - 0.10, c + s * 0.835 + 0.075, 3.48, 3.605, -0.46, 0.165)
        box(PC, -m, m, 5.70, 6.00, -0.55, 0.110)
        n = 22
        p = 2 * m / n
        for z in (6.03, 6.66):
            box(PC, -m, m, z - 0.035, z + 0.035, -0.13, 0.02)
        for k in range(n):                                   # losanghe, due file
            a = -m + p * k
            for z in (6.055, 6.345):
                for u, v in ((0, 1), (1, 0)):
                    scultura.nastro(F.fini(PC), [(a, z + 0.29 * u), (a + p, z + 0.29 * v)], 0.040, -0.09 + 0.012 * u, -0.03 + 0.012 * u)
        lontana(PC, lambda mm: box(mm, -m, m, 6.05, 6.64, -0.08, -0.04))
    box(PA, x0, x1, 5.55, 5.90, ND, PD - 0.40)
    box(PA, x0, x1, FONDO, 0.16, ND, PD - 0.05)
    with ldn.lato((x0, ND), (TX - 2.42, ND)) as m:           # porta in fondo al portico, accanto al campanile (stimata)
        prisma(LE, arco(0.0, 0.58, 0.16, 2.35, 8), 0.0, 0.05)
        fascia(PC, arco(0.0, 0.58, 0.16, 2.35, 8), arco(0.0, 0.74, 0.16, 2.35, 8), [(0, 0.0), (0, 0.09), (1, 0.09), (1, 0.0)])


# ---- corpo della chiesa (pianta e altezze da foto aerea e carta tecnica) ---------------------------------------------------------------------------------------------
def _stella(x, d, z, r, h):
    """colmo della volta che spunta dal terrazzo: stella bassa a quattro punte."""
    p = [(x + (r if k % 2 == 0 else r * 0.30) * math.cos(math.pi * k / 4), d + (r if k % 2 == 0 else r * 0.30) * math.sin(math.pi * k / 4)) for k in range(8)]
    F.kit.add(TE, [F.kit.P(a, z, b) for a, b in p] + [F.kit.P(x, z + h, d)], [[(k + 1) % 8, k, 8] for k in range(8)] + [list(range(8))])


def _corpo(mat, x0, x1, d0, d1, z, lati="dsr", bordo=0.45):
    """volume col terrazzo e il muretto attorno."""
    box(mat, x0, x1, FONDO, z - bordo, d0, d1)
    box(TE, x0 + 0.3, x1 - 0.3, z - bordo - 0.05, z - bordo + 0.04, d0 + 0.3, d1 - 0.3)
    q = [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)]
    corsa(PC, q, [(0.0, z - bordo - 0.10), (0.10, z - bordo - 0.06), (0.10, z - 0.02), (0.06, z), (0.0, z)], -0.32)


def dietro():
    _corpo(PI, -4.95, 4.95, -19.3, -0.90, ZN - 0.02)
    _corpo(PI, -XF, XF, -29.0, -19.2, ZN)
    box(PI, -XF, XF, FONDO, 18.0, -31.4, -28.9), box(TE, -XF + 0.2, XF - 0.2, 17.95, 18.06, -31.3, -28.9)
    box(PI, -4.85, 4.85, FONDO, 18.0, -33.7, -31.3), box(TE, -4.7, 4.7, 17.95, 18.06, -33.6, -31.3)
    _corpo(PI, -XF, XF, CD0, -31.3, 15.35)
    for x, d, r, h in ((0, -4.6, 1.55, 0.35), (0, -9.9, 1.55, 0.35), (0, -15.1, 1.55, 0.35), (0, -24.1, 2.7, 0.60), (-6.9, -24.1, 1.5, 0.35), (6.9, -24.1, 1.5, 0.35)):
        _stella(x, d, ZN - 0.44, r, h)
    n = 14                                                   # mezza cupola dell'abside
    m = n + 1
    g = [(4.05 * math.cos(a), 0.62 + 3.35 * math.sin(a)) for a in (math.pi / 2 * k / 6 for k in range(6))]
    v = [F.kit.P(-r * math.cos(math.pi * i / n), 14.9 + h, -33.6 - r * math.sin(math.pi * i / n)) for r, h in [(4.05, 0.0)] + g for i in range(m)] + [F.kit.P(0, 14.9 + 3.97, -33.6)]
    f = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(6) for i in range(n)] + [[6 * m + i, 6 * m + i + 1, 7 * m] for i in range(n)]
    F.kit.add(CU, *_verso(v, f + [[j * m for j in range(7)] + [7 * m] + [j * m + n for j in range(6, -1, -1)], list(range(m))]))
    lastra(PC, [(-4.35 * math.cos(math.pi * i / n), -33.6 - 4.35 * math.sin(math.pi * i / n)) for i in range(n + 1)], 14.8, 15.55)
    for s in LAT:                                            # navatelle
        x0, x1 = tra(s, 4.9, XF)
        box(PI, x0, x1, FONDO, 13.0, -19.3, -0.7), box(TE, x0 + 0.25, x1 - 0.25, 12.95, 13.06, -19.2, -0.8)
        a, b = ((XF, -0.7), (XF, -19.2)) if s > 0 else ((-XF, -19.2), (-XF, TD0))
        with ldn.lato(a, b) as m:
            box(PC, -m, m, 13.0, 13.45, -0.32, 0.09)
            archetti(PC, -m, m, 12.35, 13.02, 0.49, 0.155, 0.10)
            if s > 0:
                for k in range(5):
                    box(PI, -m + (2 * m - 0.7) * k / 4, -m + (2 * m - 0.7) * k / 4 + 0.7, FONDO, 11.6, -0.1, 0.22)
                    box(PC, -m + (2 * m - 0.7) * k / 4 - 0.04, -m + (2 * m - 0.7) * k / 4 + 0.74, 11.55, 11.75, -0.1, 0.27)
                for k in range(4):
                    finestra_tonda(-m + 0.35 + (2 * m - 0.7) * (k + 0.5) / 4, 0.45, 6.4, 9.6)
        a, b = ((4.95, -0.9), (4.95, -19.2)) if s > 0 else ((-4.95, -19.2), (-4.95, -0.9))
        with ldn.lato(a, b) as m:                            # muri alti della navata: lesene e finestre fra una volta e l'altra
            for k in range(5):
                x = -m + 0.3 + (2 * m - 0.6) * k / 4
                box(PI, x - 0.30, x + 0.30, 13.0, 19.6, -0.1, 0.24)
            for k in range(4):
                finestra_tonda(-m + 0.3 + (2 * m - 0.6) * (k + 0.5) / 4, 0.50, 15.0, 17.6)
        a, b = ((XF, -19.2), (XF, -29.0)) if s > 0 else ((-XF, -29.0), (-XF, -19.2))
        with ldn.lato(a, b) as m:
            if s > 0:
                for x, h in ((-1.6, 12.0), (0.0, 13.6), (1.6, 12.0)):
                    finestra_tonda(x, 0.45, 6.0, h)
            archetti(PC, -m, m, 19.55, 20.28, 0.52, 0.165, 0.10)
            for x in (-m + 0.35, m - 0.35):
                box(PI, x - 0.35, x + 0.35, FONDO, 18.6, -0.1, 0.20)
    with ldn.lato((XF, CD0), (-XF, CD0)) as m:               # retro
        for x in (-6.6, -3.3, 3.3, 6.6):
            finestra_tonda(x, 0.42, 6.2, 8.6)
        archetti(PC, -m, m, 14.1, 14.82, 0.50, 0.155, 0.10)
    with ldn.lato((XF, -31.4), (XF, CD0)) as m:
        for x in (-2.6, 0.6):
            finestra_tonda(x, 0.42, 6.2, 8.6)
        prisma(LE, arco(3.6, 0.55, 0.0, 2.3, 8), 0.0, 0.03), fascia(PC, arco(3.6, 0.55, 0.0, 2.3, 8), arco(3.6, 0.75, 0.0, 2.3, 8), [(0, 0.0), (0, 0.07), (1, 0.07), (1, 0.0)])


# ---- cortile ------------------------------------------------------------------------------------------------------------------------------------------------------------
def _quadrifoglio(x, z, d, r):
    for k in range(4):
        t = math.pi / 2 * k
        c = (x + r * 0.62 * math.cos(t), z + r * 0.62 * math.sin(t))
        g = [(c[0] + r * 0.46 * math.cos(t + a), c[1] + r * 0.46 * math.sin(t + a)) for a in (math.radians(-125 + 250 * i / 6) for i in range(7))]
        scultura.nastro(F.fini(FE), g, 0.022, d - 0.008, d + 0.008)


def cancellata(a, b, z0, alto=2.33, passo=0.152, fiori=True, dz=0.0, bassi=(0.60, 0.77)):
    """tratto di cancellata fra due punti della pianta: correnti, sbarre con la lancia, quadrifogli; da lontano una sbarra ogni quattro."""
    with ldn.lato(a, b) as m:
        z0, alto = z0 + dz, alto + dz
        for z in (alto - 0.37, alto - 0.20, *[q + dz for q in bassi]):
            box(FE, -m, m, z - 0.016, z + 0.016, -0.015, 0.015)
        n = max(2, round(2 * m / passo))
        f = F.fini(FE)
        for k in range(n):
            x = -m + 2 * m * (k + 0.5) / n
            v = [F.kit.P(x + p * 0.009, z, q * 0.009) for z in (z0, alto - 0.11) for p, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
            v += [F.kit.P(x - 0.024, alto - 0.075, 0), F.kit.P(x + 0.024, alto - 0.075, 0), F.kit.P(x, alto, 0)]
            F.kit.add(f, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 9, 8], [6, 7, 8, 9], [8, 9, 10], [10, 9, 8]])
            if k % 4 == 1:
                lontana(FE, lambda mm, x=x: box(mm, x - 0.013, x + 0.013, z0, alto - 0.04, -0.011, 0.011))
            if fiori and k % 3 == 1:
                _quadrifoglio(x, z0 + 0.52 * (alto - z0) - 0.09, 0.0, 0.135)


def _montante(x, d, z0, z1=2.24):
    box(FE, x - 0.045, x + 0.045, z0, z1, d - 0.045, d + 0.045)
    F.kit.add(FE, [F.kit.P(x - 0.045, z1, d - 0.045), F.kit.P(x + 0.045, z1, d - 0.045), F.kit.P(x + 0.045, z1, d + 0.045), F.kit.P(x - 0.045, z1, d + 0.045), F.kit.P(x, z1 + 0.13, d)],
              [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])


def muretto(a, b, h, sp=0.36, mat=None):
    """muretto che segue il terreno, con la copertina."""
    n = max(1, round(math.dist(a, b) / 6))
    for k in range(n):
        p, q = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (k, k + 1)]
        with ldn.lato(p, q) as m:
            z = F.terra((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) - F.ZB
            box(mat or ZO, -m, m, FONDO, z + h - 0.07, -sp / 2, sp / 2), box(PC, -m, m, z + h - 0.07, z + h, -sp / 2 - 0.02, sp / 2 + 0.02)


def cortile():
    # fra cortile e giardino resta un passaggio vicino alla chiesa, per arrivare al portico (nella foto non si vede: stimato)
    # verso la piazza: pilastrini, muretti e cancellata; a sinistra continua davanti al giardino
    piloni = [(-6.27, -5.58), (-2.85, GX0 - 0.02), (GX1 + 0.02, 2.55), (5.17, 5.85), (9.10, 9.75), (-9.35, -8.72), (-28.45, -27.85), (-18.9, -18.3)]
    for x0, x1 in piloni:
        z = F.terra((x0 + x1) / 2, DC) - F.ZB
        box(ZO, x0, x1, FONDO, z + 0.52, DC - 0.24, DC + 0.24)
        for x in (x0 + 0.07, x1 - 0.07):
            _montante(x, DC, z + 0.50)
        for q in (1.95, 2.12):
            box(FE, x0 + 0.07, x1 - 0.07, z + q - 0.015, z + q + 0.015, DC - 0.012, DC + 0.012)
        for k in range(1, 4):
            x = x0 + 0.07 + (x1 - x0 - 0.14) * k / 4
            box(F.fini(FE), x - 0.008, x + 0.008, z + 0.52, z + 2.28, DC - 0.008, DC + 0.008)
    for x0, x1 in ((-5.58, -2.85), (2.55, 5.17), (5.85, 9.10), (-18.3, -9.35), (-27.85, -18.9)):
        muretto((x0, DC), (x1, DC), 0.50, 0.38)
        cancellata((x0, DC), (x1, DC), 0.52, dz=F.terra((x0 + x1) / 2, DC) - F.ZB, fiori=x0 > -9)
    z = F.terra(0, DC) - F.ZB
    lastra(PA, [(GX0, DC + 0.22), (GX1, DC + 0.22), (GX1, DC - 0.35), (GX0, DC - 0.35)][::-1], FONDO, z + 0.035)
    # cancello: l'anta destra chiusa, la sinistra aperta verso il cortile come nella foto (qui un po' di più, per passare)
    m, t = (GX0 + GX1) / 2, math.radians(72)
    for a, b in (((m + 0.02, DC), (GX1, DC)), ((GX0, DC), (GX0 + 1.93 * math.cos(t), DC - 1.93 * math.sin(t)))):
        cancellata(a, b, 0.10, bassi=(0.11, 0.62, 0.79), dz=z)
        for p in (a, b):
            box(FE, p[0] - 0.03, p[0] + 0.03, z + 0.08, z + 2.25, p[1] - 0.03, p[1] + 0.03)
    cancellata((-8.72, DC), (-6.27, DC), 0.10, bassi=(0.11, 0.62, 0.79), dz=z + 0.03)          # cancelletto a sinistra, chiuso
    # lato di Via Calò e muretto del giardino
    muretto((9.55, DC - 0.2), (9.55, 0.9), 0.55, 0.30, TP), cancellata((9.55, DC - 0.3), (9.55, 0.9), 0.55, 1.75, 0.20, False, -0.06, (0.70,))
    muretto((-9.0, 3.4), (-9.0, DC - 0.2), 0.45, 0.30, ZO), cancellata((-9.0, 3.4), (-9.0, DC - 0.3), 0.45, 1.70, 0.20, False, 0.06, (0.60,))
    siepe(-9.62, 3.6, DC - 0.6, 0.80, 1.55, 5)
    ulivo(-4.45, 19.6, ((-0.10, 0.9, 0.05), (0.42, 1.9, 0.10), (0.62, 2.7, 0.0)), (0.28, 3.55, 0.0), (1.30, 1.62, 1.25), 11, 0.15)
    ulivo(3.95, 19.7, ((-0.75, 1.3, 0.05), (-1.55, 2.6, 0.0), (-1.95, 3.2, 0.1)), (-1.75, 4.05, 0.0), (1.35, 1.40, 1.25), 12, 0.15)
    ulivo(4.35, 19.4, ((0.02, 1.1, 0.0), (0.45, 2.1, 0.1), (1.0, 2.8, 0.0)), (0.95, 3.55, 0.0), (1.75, 1.45, 1.40), 13, 0.17)
    for x in (-22.5, -14.6, -9.1, -3.9, 5.2, 7.9):
        panchina(x, DC + 1.05)
    for x, d, k in ((-3.05, 0.95, 1.0), (-1.95, 0.70, 0.8), (2.05, 0.80, 1.0), (2.95, 1.05, 1.1), (4.35, 1.10, 0.8)):
        vaso(x, d, k)


def _foglie(rng, c, r, n, lung=0.105, snello=0.30, dentro=0.62):
    """foglioline a punta rivolte in fuori, sparse su un ellissoide: una faccia per parte."""
    f, v = F.fini(FO), []
    for _ in range(n):
        u = rng.normal(size=3)
        u /= np.linalg.norm(u)
        q = np.array(c) + np.array(r) * u * float(rng.uniform(dentro, 1.14))
        a = np.cross(u, rng.normal(size=3))
        a = a / np.linalg.norm(a) + 0.6 * u * float(rng.uniform(0, 1)) + 0.25 * rng.normal(size=3)
        b = np.cross(a, u) + 0.35 * rng.normal(size=3)
        a, b = a / np.linalg.norm(a) * lung * float(rng.uniform(0.8, 1.5)), b / np.linalg.norm(b) * lung * snello
        v += [F.kit.P(*(q + e)) for e in (-a - b, -a + b, a)]
    F.kit.add(f, v, [g for k in range(n) for g in ([3 * k, 3 * k + 1, 3 * k + 2], [3 * k + 2, 3 * k + 1, 3 * k])])


def _massa(rng, mat, c, r, seg=8, giri=5):
    v = [F.kit.P(c[0], c[1] + r[1], c[2])]
    for j in range(1, giri):
        t = math.pi * j / giri
        for i in range(seg):
            a, k = 2 * math.pi * (i + 0.5 * j) / seg, float(rng.uniform(0.80, 1.10))
            v.append(F.kit.P(c[0] + r[0] * k * math.sin(t) * math.cos(a), c[1] + r[1] * k * math.cos(t), c[2] + r[2] * k * math.sin(t) * math.sin(a)))
    v.append(F.kit.P(c[0], c[1] - r[1] * 0.8, c[2]))
    n = len(v) - 1
    f = [[0, 1 + (i + 1) % seg, 1 + i] for i in range(seg)] + [[n, n - seg + i, n - seg + (i + 1) % seg] for i in range(seg)]
    f += [[1 + j * seg + i, 1 + j * seg + (i + 1) % seg, 1 + (j + 1) * seg + (i + 1) % seg, 1 + (j + 1) * seg + i] for j in range(giri - 2) for i in range(seg)]
    F.kit.add(mat, v, f)


def ulivo(x, d, rami, c, r, seme, grosso):
    """ulivo storto: tronco a segmenti, tre masse di fronde e foglie sparse."""
    rng = np.random.default_rng(seme)
    z = F.terra(x, d) - F.ZB - 0.1
    p = [(0.0, 0.0, 0.0), *rami]
    for k, (a, b) in enumerate(zip(p, p[1:])):
        tube(TK, (x + a[0], z + a[1], d + a[2]), (x + b[0] * 1.02, z + b[1] * 1.02, d + b[2]), grosso * (1.25 - 0.28 * k), grosso * (0.97 - 0.28 * k), 7)
    for _ in range(16):                                      # ciuffi sparsi, più folti in alto, qualcuno che pende
        u = rng.normal(size=3)
        u = u / np.linalg.norm(u) * float(rng.uniform(0.40, 0.85))
        k = float(rng.uniform(0.32, 0.48))
        q = (x + c[0] + u[0] * r[0], z + c[1] + u[1] * r[1], d + c[2] + u[2] * r[2])
        s = (r[0] * k, r[1] * k * float(rng.uniform(0.85, 1.25)), r[2] * k)
        _massa(rng, FO, q, tuple(e * 0.66 for e in s), 7, 4)
        _foglie(rng, q, s, int(1500 * k * k * r[0]), 0.115, 0.26)


def siepe(x, d0, d1, sp, h, seme):
    """siepe tosata un po' mossa: un corpo solo con le foglie che escono dal taglio."""
    rng = np.random.default_rng(seme)
    n, prof = round((d1 - d0) / 0.8), [(-0.40, 0.0), (-0.50, 0.35), (-0.48, 0.72), (-0.36, 0.94), (0.0, 1.0), (0.36, 0.94), (0.48, 0.72), (0.50, 0.35), (0.40, 0.0)]
    j, m, v = lambda e: float(rng.uniform(-e, e)), len(prof), []                               # noqa: E731
    for k in range(n + 1):
        d = d0 + (d1 - d0) * k / n
        z = F.terra(x, d) - F.ZB
        v += [F.kit.P(x + a * sp + j(0.06), z + (h * b + j(0.06) if b else -0.1), d + j(0.12) * (0 < k < n)) for a, b in prof]
    F.kit.add(FO, v, [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in range(n) for i in range(m - 1)] + [list(range(m))[::-1], [n * m + i for i in range(m)]])
    for k in range(round((d1 - d0) / 0.55)):
        d = d0 + 0.55 * (k + 0.5)
        _foglie(rng, (x, F.terra(x, d) - F.ZB + h * 0.60, d), (sp * 0.60, h * 0.50, 0.46), 60, 0.080, 0.42, 0.88)


def panchina(x, d):
    """panchina della piazza: gambe di ghisa e assi di legno rosso, spalliera verso il cortile."""
    z = F.terra(x, d) - F.ZB
    f = F.fini(FE)
    for s in LAT:
        q = x + s * 0.72
        for a, b in (((q, z, d + 0.20), (q, z + 0.40, d + 0.13)), ((q, z, d - 0.22), (q, z + 0.42, d - 0.14)), ((q, z + 0.42, d - 0.14), (q, z + 0.82, d - 0.26)), ((q, z + 0.40, d + 0.17), (q, z + 0.40, d - 0.16)), ((q, z + 0.12, d + 0.17), (q, z + 0.17, d - 0.18))):
            tube(f, a, b, 0.022, 0.020, 5)
    for k in range(4):
        box(LE, x - 0.92, x + 0.92, z + 0.415, z + 0.445, d - 0.15 + 0.085 * k, d - 0.075 + 0.085 * k)
    for k, (h, e) in enumerate(((0.56, -0.165), (0.72, -0.210))):
        box(LE, x - 0.92, x + 0.92, z + h - 0.055, z + h + 0.055, d + e - 0.012, d + e + 0.018)
    lontana(FE, lambda m: (box(m, x - 0.74, x - 0.70, z, z + 0.8, d - 0.20, d + 0.12), box(m, x + 0.70, x + 0.74, z, z + 0.8, d - 0.20, d + 0.12)))


def vaso(x, d, k):
    F.kit.lathe(PC, x, d, 0.355 if d < 1.8 else 0.0, [(0.0, 0.10), (0.04, 0.11), (0.20, 0.17), (0.26, 0.19), (0.30, 0.19), (0.30, 0.14)], k, 8)
    rng = np.random.default_rng(int(abs(x) * 100))
    c = (x, 0.355 + 0.47 * k, d)
    _massa(rng, FO, c, (0.20 * k, 0.20 * k, 0.20 * k), 6, 4), _foglie(rng, c, (0.24 * k, 0.24 * k, 0.24 * k), 26, 0.07)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    for s in LAT:
        for xr, a, b, zt, di in ((XP, 5.40, 2.33, ZP, -2.35), (XS, 10.107, 7.703, ZS, -2.15)):
            q = [(b, di), (b, -0.45), (xr, DR), (a, 0.05), (a, di)]
            lastra(TR, [(s * x, d) for x, d in (q if s > 0 else q[::-1])], ZV + 1.0, zt)
            lastra(TR, [(s * x, d) for x, d in ([(xr - 0.95, -0.3), (xr, DR), (min(xr + 0.95, a), 0.05), (min(xr + 0.95, a), -0.3)][::s])], FONDO, ZV + 1.2)
        x0, x1 = tra(s, 4.9, XF)
        box(PI, x0, x1, FONDO, 13.4, -19.3, -0.45), prisma(PI, [(s * x, z) for x, z in ((4.9, 13.0), (XF, 13.0), (XF, _cima(XF)), (4.9, _cima(4.9)))][::s], -0.86, 0.10)
    box(PI, -4.95, 4.95, FONDO, ZN, -19.3, -0.40), box(PI, -4.9, 4.9, 12.0, ZN, -0.95, 0.03)
    for c, w in ((0.0, XP - 0.11), (-6.655, 2.285), (6.655, 2.285)):
        z = ZV + Q3 * w
        prisma(TR, [(c + w, ZV), (c + w, ZV + 2.2), (c, z + 2.2), (c - w, ZV + 2.2), (c - w, ZV), (c, z)], -0.3, 0.45)
    for z, d in ((0.355, 1.60), (0.235, 1.92), (0.110, 2.24)):
        lastra(PA, [(-8.55, -0.3), (8.55, -0.3), (8.55, d - 0.5), (8.05, d), (-8.05, d), (-8.55, d - 0.5)][::-1], FONDO, z)
    for x0, x1, d0, d1, z in ((-XF, XF, -31.4, -19.2, ZN), (-XF, XF, CD0, -31.3, 15.35), (-4.85, 4.85, -33.7, -31.3, 18.0)):
        box(PI, x0, x1, FONDO, z, d0, d1)
    for e, z0, z1 in ((0.0, FONDO, 18.25), (0.31, 18.2, 19.5), (0.52, 19.4, 28.2), (1.4, 28.1, 30.1)):
        box(PI, TX - 2.42 + e, TX + 2.42 - e, z0, z1, TD0 + e, TD1 - e)
    for x0, x1, d0, d1 in ((CX0, CX1, -35.3, CD1), (CX0, -20.8, CD0, -35.2), (CX1 - 0.1, -9.55, -35.3, ND)):
        box(IN, x0, x1, FONDO, ZC, d0, d1)
    box(IN, CX1, -9.55, 4.4, 6.0, ND, PD + 0.05), box(PA, CX1, -9.55, FONDO, 0.16, ND, PD - 0.05), box(IN, CX1, -9.55, 5.9, 6.7, PD - 0.13, PD + 0.02)
    for a, b in ((CX1, -14.95), (-13.43, -13.13), (-11.61, -11.31), (-9.79, -9.55)):
        box(IN, a, b, FONDO, 4.5, PD - 0.45, PD)
    h = 2.3
    for x0, x1 in ((-28.45, GX0), ((GX0 + GX1) / 2, 9.75)):
        box(ZO, x0, x1, FONDO, h, DC - 0.19, DC + 0.19)
    for x, d in ((9.55, 0.9), (-9.0, 3.4)):
        box(ZO, x - 0.15, x + 0.15, FONDO, 1.72, d, DC)
    box(FO, -10.02, -9.2, FONDO, 1.5, 3.6, DC - 0.6)
    t = math.radians(72)
    with ldn.lato((GX0, DC), (GX0 + 1.93 * math.cos(t), DC - 1.93 * math.sin(t))) as m:
        box(FE, -m, m, 0.0, h, -0.03, 0.03)
    for x, d in ((-4.45, 19.6), (3.95, 19.7), (4.35, 19.4)):
        box(TK, x - 0.20, x + 0.20, FONDO, 1.9, d - 0.20, d + 0.20)
    for x in (-22.5, -14.6, -9.1, -3.9, 5.2, 7.9):
        box(LE, x - 0.92, x + 0.92, FONDO, 0.45, DC + 0.88, DC + 1.25)


# ---- texture -----------------------------------------------------------------------------------------------------------------------------------------------------------------
def filari(nome, seme, corsi=26, n=256):
    """filari sottili di pietra chiara, a corsi sfalsati: giunti quasi invisibili."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    c, t = (y / h).astype(int) % corsi, np.ones((n, n))
    for j in range(corsi):
        m, a, w = c == j, int(rng.integers(0, 60)), n / 4
        for i in range(4):
            t[m & (((x - a - i * w) % n) < w)] = 1 + rng.uniform(-0.030, 0.030)
    t *= np.where((y % h) / h < 0.14, 0.93, 1.0)
    s = F.soffio(rng, n, 30, 12)
    t *= 1 + 0.020 * (s - s.mean()) / s.std() + rng.uniform(-0.015, 0.015, (n, n))
    return salva(nome, np.clip(np.array(F.kit.COLORS[nome]) * t[..., None], 0, 1), F.FILE)


def blocchi(nome, seme, corsi=9, n=256):
    """conci bruni a corsi regolari di 23 cm, coi giunti di malta chiara e le macchie scure che colano."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    c = (y / h).astype(int) % corsi
    t, giunto = np.ones((n, n, 3)) * np.array(F.kit.COLORS[nome]), (y % h) < 1.7
    for j in range(corsi):
        m, a = c == j, int(rng.integers(0, 60))
        fine = a + n
        while a < fine - 1:
            w = int(rng.integers(44, 72))
            w = fine - a if fine - a - w < 40 else w
            q = m & (((x - a) % n) < w)
            t[q] *= (1 + rng.uniform(-0.065, 0.065)) * (1 + np.array((0.012, 0.0, -0.03)) * rng.uniform(-1, 1))
            giunto |= m & (((x - a) % n) < 1.5)
            a += w
    s, g = F.soffio(rng, n, 5, 14), F.soffio(rng, n, 5, 5)
    s = (s - s.mean()) / s.std() + 0.8 * (g - g.mean()) / g.std()
    k = np.clip((s - 0.60) / 1.8, 0, 1)[..., None] * 0.38
    t = t * (1 - k) + np.array((0.345, 0.290, 0.235)) * k
    t = np.where(giunto[..., None], t * 0.35 + 0.65 * np.array((0.700, 0.620, 0.510)), t)
    return salva(nome, np.clip(t * (1 + rng.uniform(-0.035, 0.035, (n, n)))[..., None], 0, 1), F.FILE)


def travertino(nome, seme, n=256):
    """lastre alte di travertino: ogni colonna di 23 cm ha i suoi blocchi, grigi, avorio e qualcuno rosato, con le venature in piedi."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    col, w = np.ones((n, n, 3)) * np.array(F.kit.COLORS[nome]), n / 10
    for i in range(10):
        a = int(rng.integers(0, 40))
        fine = a + n
        while a < fine - 1:
            h = int(rng.integers(30, 74))
            h = fine - a if fine - a - h < 24 else h
            m = ((x / w).astype(int) == i) & (((y - a) % n) < h)
            k = np.ones(3) * (1 + rng.uniform(-0.050, 0.040))
            if rng.random() < 0.10:
                k = k * np.array((1.02, 0.975, 0.93))
            col[m] = np.array(F.kit.COLORS[nome]) * k
            col[m & (((y - a) % n) < 1.2)] *= 0.86
            a += h
    v, g, s = F.soffio(rng, n, 1.0, 16), F.soffio(rng, n, 3, 26), F.soffio(rng, n, 1.2, 4)
    t = 1 + 0.028 * (v - v.mean()) / v.std() + 0.035 * (g - g.mean()) / g.std() + rng.uniform(-0.02, 0.02, (n, n))
    col *= t[..., None]
    k = np.clip(((s - s.mean()) / s.std() - 1.7) / 1.0, 0, 1)[..., None] * 0.5     # crepe e fori scuri del travertino
    return salva(nome, np.clip(col * (1 - k) + np.array((0.36, 0.33, 0.30)) * k, 0, 1), F.FILE)


def licheni(nome, seme, n=256):
    """il gradone più esposto del portale grande: pietra scura con le chiazze color ruggine."""
    rng = np.random.default_rng(seme)
    t = np.ones((n, n, 3)) * np.array(F.kit.COLORS[nome])
    for k, (c, q) in enumerate((((0.430, 0.385, 0.330), 0.35), ((0.545, 0.330, 0.165), 0.30), ((0.350, 0.270, 0.200), 0.14))):
        s = F.soffio(rng, n, 5, 5) + 0.8 * F.soffio(rng, n, 2, 2)
        m = np.clip((s - np.quantile(s, 1 - q)) * 1.4, 0, 1)[..., None] * 0.8
        t = t * (1 - m) + np.array(c) * m
    return salva(nome, np.clip(t * (1 + rng.uniform(-0.04, 0.04, (n, n)))[..., None], 0, 1), F.FILE)


def zigzag(nome, seme, n=256):
    """corsi stretti di pietra a zigzag, chiari e bruni, coi giunti scuri."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    p, h = n / 6, n / 16
    k = (y + np.abs(((x % p) / p) - 0.5) * 2 * h * 1.15) / h
    j, r = np.floor(k).astype(int) % 16, k % 1
    tinte = np.array([np.array(F.kit.COLORS[nome]) * a for a in ((1.05, 1.05, 1.04), (0.80, 0.74, 0.66), (1.06, 1.08, 1.10), (0.90, 0.82, 0.72))])
    t = tinte[j % 4] * (1 + rng.uniform(-0.08, 0.08, (16, 12))[j, (x / p * 2).astype(int) % 12])[..., None]
    t[r < 0.22] *= 0.62
    s = F.soffio(rng, n, 10, 6)
    return salva(nome, np.clip(t * (1 + 0.05 * (s - s.mean()) / s.std() + rng.uniform(-0.04, 0.04, (n, n)))[..., None], 0, 1), F.FILE)


def _pannello(nome, cx, cz, n):
    """coordinate in metri dal centro del pannello per ogni punto della texture."""
    T = F.kit.TILE[nome]
    y, x = np.mgrid[0:n, 0:n]
    return ((x + 0.5) / n * T - cx + T / 2) % T - T / 2, ((y + 0.5) / n * T - (cz + F.ZB) + T / 2) % T - T / 2


def transenna(nome, seme, n=256):
    """fondo del rosone: transenne traforate, ogni spicchio col suo disegno; raggi e archi chiari anche qui, per quando si guarda da lontano."""
    rng = np.random.default_rng(seme)
    x, z = _pannello(nome, RX, RZ, n)
    r, a = np.hypot(x, z), np.degrees(np.arctan2(z, x)) % 360
    base, buio = np.array(F.kit.COLORS[nome]), np.array((0.20, 0.165, 0.135))
    t = np.ones((n, n, 3)) * base * 0.92
    k = (a // 30).astype(int)
    q = lambda p: np.abs((p / 0.115) % 1 - 0.5) < 0.24      # noqa: E731
    fori = np.where(k % 3 == 0, q(x) & q(z), np.where(k % 3 == 1, q((x + z) * 0.75) & q((x - z) * 0.75), q(r * 1.05) & (np.abs((a / 6.0) % 1 - 0.5) < 0.27)))
    fuori = r > 1.42
    c = (np.round((a - 15) / 30) * 30 + 15)
    u, v = r * np.cos(np.radians(a - c)) - 1.62, r * np.sin(np.radians(a - c))
    fori = np.where(fuori, (np.abs((np.hypot(u, v) / 0.13) % 1 - 0.5) < 0.24) & (np.abs((np.degrees(np.arctan2(v, u)) / 40) % 1 - 0.5) < 0.36), fori)
    t[fori & (r < 2.09)] = buio
    chiaro = np.array((1.10, 1.09, 1.06)) * base
    raggi = (np.abs((a + 15) % 30 - 15) * np.pi / 180 * r < 0.045) & (r > 0.3) & (r < 1.32)
    arc = np.zeros((n, n), bool)
    for i in range(12):
        w = math.radians(30 * i)
        p = np.hypot(x - 1.42 * math.cos(w), z - 1.42 * math.sin(w))
        arc |= (np.abs(p - 0.67) < 0.045) & (r > 1.4)
    t[raggi | arc | (np.abs(r - 1.365) < 0.065) | (r < 0.36) | (r > 2.06)] = chiaro
    t[r < 0.17] = (0.06, 0.05, 0.045)
    s = F.soffio(rng, n, 12, 12)
    return salva(nome, np.clip(t * (1 + 0.05 * (s - s.mean()) / s.std() + rng.uniform(-0.03, 0.03, (n, n)))[..., None], 0, 1), F.FILE)


def disegno_mosaico(nome, seme, n=256):
    """il Sacro Cuore a mosaico: figura in piedi col manto verde azzurro, raggi e fasce d'oro, tessere irregolari."""
    rng = np.random.default_rng(seme)
    x, z = _pannello(nome, 0.03, 6.463, n)
    x, z = x + rng.normal(0, 0.010, (n, n)), z + rng.normal(0, 0.010, (n, n))
    z = z + 1.463                                            # quota dalla base del triangolo
    t = np.ones((n, n, 3)) * np.array((0.74, 0.56, 0.16))
    ell = lambda cx, cz, a, b: ((x - cx) / a) ** 2 + ((z - cz) / b) ** 2 < 1                     # noqa: E731
    def metti(m, c):
        t[m] = c
    for z0, z1, c in ((1.62, 1.72, (0.80, 0.80, 0.74)), (1.32, 1.62, (0.70, 0.72, 0.36)), (1.22, 1.32, (0.80, 0.78, 0.66)), (0.98, 1.22, (0.74, 0.47, 0.14)), (0.62, 0.98, (0.72, 0.52, 0.44)), (0.0, 0.62, (0.66, 0.56, 0.16))):
        metti((z >= z0 + 0.05 * np.sin(x * 4)) & (z < z1 + 0.05 * np.sin(x * 4)), c)
    metti(ell(0.75, 0.62, 0.42, 0.24), (0.60, 0.68, 0.22)), metti(ell(1.05, 0.20, 0.45, 0.30), (0.78, 0.48, 0.20)), metti(ell(-0.80, 0.42, 0.55, 0.22), (0.62, 0.52, 0.20))
    metti((np.abs(x - 0.05) < 1.0 - z * 0.9) & (z < 0.75), (0.56, 0.47, 0.47)), metti(ell(0.0, 0.05, 0.75, 0.20), (0.46, 0.38, 0.38))
    metti(ell(0.0, 2.22, 0.34, 0.34), (0.80, 0.66, 0.58)), metti(ell(0.0, 2.22, 0.27, 0.27), (0.82, 0.78, 0.74)), metti(ell(0.0, 2.52, 0.10, 0.07), (0.78, 0.45, 0.30))
    metti((np.abs(x) < 0.27 + 0.17 * np.clip((1.95 - z) / 0.7, 0, 1) - 0.10 * np.clip((1.0 - z) / 0.9, 0, 1)) & (z < 1.92) & (z > 0.25), (0.68, 0.60, 0.58))   # tunica
    metti((x > 0.10 - 0.55 * np.clip((1.30 - z), 0, 1)) & (x < 0.46 - 0.10 * np.clip((1.0 - z), 0, 1)) & (z < 1.80) & (z > 0.45), (0.30, 0.40, 0.40))        # manto
    metti(ell(-0.30, 1.42, 0.11, 0.36), (0.66, 0.52, 0.50)), metti(ell(0.0, 1.60, 0.22, 0.24), (0.76, 0.50, 0.30)), metti(ell(0.06, 1.55, 0.09, 0.10), (0.70, 0.24, 0.14))
    metti(ell(0.0, 2.10, 0.155, 0.30), (0.26, 0.17, 0.13)), metti(ell(0.0, 2.17, 0.092, 0.135), (0.76, 0.60, 0.50)), metti(ell(0.0, 2.05, 0.065, 0.06), (0.34, 0.22, 0.17))
    metti((np.abs(z - 2.19) < 0.012) & (np.abs(np.abs(x) - 0.042) < 0.020), (0.18, 0.12, 0.10))
    for a, b, c, d in ((-0.95, 0.80, 0.55, 0.85), (-0.35, 0.10, 0.55, 0.85), (-0.75, 0.05, 0.10, 0.35), (0.25, 0.50, 0.95, 0.05)):           # rami e raggi
        u = np.clip(((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
        metti(np.hypot(x - a - u * (c - a), z - b - u * (d - b)) < 0.018, (0.34, 0.27, 0.25))
    t = t.mean(axis=2, keepdims=True) * 0.32 + t * 0.68      # tinte di mosaico, non di vernice
    y_, x_ = np.mgrid[0:n, 0:n]
    g = rng.uniform(-0.10, 0.10, (n // 3 + 1, n // 3 + 1))[y_ // 3, x_ // 3]
    t = t * (1 + g + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
    return salva(nome, np.clip(t, 0, 1), F.FILE)


def texture():
    return {TR: travertino(TR, 61), TL: licheni(TL, 61), TP: filari(TP, 62),
            PI: blocchi(PI, 63),
            PC: intonaco(PC, 64, (((0.660, 0.580, 0.465), 0.28, 0.50), ((0.840, 0.775, 0.660), 0.30, 0.55)), (), 128, 0.026),
            IN: intonaco(IN, 65, (((0.485, 0.405, 0.335), 0.34, 0.55), ((0.605, 0.505, 0.400), 0.30, 0.55)), (((0.400, 0.335, 0.285), 0.90, 0.35),), 256, 0.018),
            ZZ: zigzag(ZZ, 66), RO: transenna(RO, 67), MO: disegno_mosaico(MO, 68), PV: F.legno(PV, 69, 128, 0.06), LE: F.legno(LE, 70),
            FE: intonaco(FE, 71, (((0.300, 0.190, 0.130), 0.32, 0.60), ((0.245, 0.290, 0.250), 0.28, 0.55)), (), 128, 0.040),
            TE: intonaco(TE, 72, (((0.560, 0.525, 0.470), 0.34, 0.55), ((0.735, 0.705, 0.645), 0.30, 0.55)), (), 128),
            ZO: conci(ZO, 73, 5, 0.070, (((0.500, 0.445, 0.350), 0.24), ((0.720, 0.665, 0.550), 0.20)), 0.002, 0.84, 128, (26, 48)),
            FO: intonaco(FO, 74, (((0.225, 0.270, 0.175), 0.36, 0.70), ((0.480, 0.520, 0.400), 0.28, 0.65)), (), 128, 0.070),
            TK: intonaco(TK, 75, (((0.160, 0.130, 0.110), 0.36, 0.70), ((0.350, 0.300, 0.255), 0.28, 0.60)), (), 128, 0.060)}


def _tieni(x, d, z):
    """vani, porte, rosone, cella, portico e fronde: si vedono solo di sbieco o dalle due parti."""
    return d > 1.0 or -0.75 < d < 0.05 and abs(x) < 9 or x < -8.5 and (d > -8.0 and z < 14.5 or 25.0 < z < 30.3)


if __name__ == "__main__":
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    F.costruisci([pilastri, portali, mosaico, muri, rosone, campanile, convento, dietro, cortile], masse, (TR, TL, TP, PI, PC, IN, ZZ, RO, MO, PV, LE, BU, VE, FE, BR, TE, CU, BI, ZO, PA, FO, TK), (), texture,
                 F.occhi(15.0, 24.0, -41.0, 28.0, altri=[(x, d, z) for x in (-22.0, -14.0, -9.8, -6.0) for d in (3.0, 9.0, 16.0) for z in (1.6, 8.0, 16.0, 28.0)] + [(x, d, 1.6) for x in (-14.2, -12.4, -10.6) for d in (-3.0, -5.2)]),
                 _tieni,
                 {BU: r(0.08, 0.0), VE: r(0.16, 0.0), BR: r(0.14, 0.01), QU: r(0.05), CU: r(0.06), BI: r(0.05), PA: r(0.08)})
