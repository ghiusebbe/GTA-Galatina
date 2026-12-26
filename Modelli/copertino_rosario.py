"""
Chiesa della Beata Vergine del Rosario a Copertino, su Via Magistrato Cosimo Mariano: facciata di mattoni rossi e pietra a due ordini, coi rosoni
traforati, il portale con la statuetta, il finestrone a grata e il timpano; a sinistra il campanile di mattoni con l'orologio, le campane, il parapetto
a croci e, sul fianco, il calvario di marmo; dietro le navate, il transetto e la cupola bassa.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md; pezzi comuni in facciata.py.

    blender -b Modelli/copertino_rosario.blend --python Modelli/copertino_rosario.py [-- bozza]
    blender -b Modelli/copertino_rosario.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto di tre quarti (Tools/sorgenti/copertino_rosario/misure.json), scala da foto aerea e carta tecnica. Stime: LEGGIMI.md.
"""
import contextlib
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
from facciata import LAT, anello, arco, box, conci, cornice, corsa, crosta, dentelli, disco, fascia, giro, intonaco, lastra, prisma, rett, solido, tetto, tra, tube  # noqa: E402
from nardo_carmine_figure import sposta, unisci  # noqa: E402
from statue import curva, filo, testa  # noqa: E402

MT, MC, MR, PI, PG, PA, SC, ZO, OR, IN, MA, PV, BU, GR, FE, BR, QU, TE, GI = F.prepara("copertino_rosario", "copertino_ros_", "cro_", {
    "mattoni": ((0.615, 0.445, 0.375), 1.92), "mattoni_torre": ((0.655, 0.410, 0.320), 1.92), "mattoni_rosa": ((0.680, 0.505, 0.480), 1.92), "pietra": ((0.805, 0.738, 0.635), 2.6), "pietra_alta": ((0.715, 0.680, 0.612), 3.0),
    "cornici": ((0.780, 0.715, 0.610), 2.0), "scura": ((0.330, 0.310, 0.280), 1.8), "zoccolo": ((0.725, 0.655, 0.545), 2.4), "ornati": ((0.785, 0.718, 0.610), 1.4),
    "intonaco": ((0.640, 0.615, 0.590), 6.0), "marmo": ((0.810, 0.803, 0.788), 2.0), "porta": ((0.350, 0.275, 0.262), 1.2), "buio": ((0.060, 0.052, 0.048), 1.0),
    "grata": ((0.775, 0.705, 0.585), 1.4), "ferro": ((0.110, 0.105, 0.105), 0.5), "bronzo": ((0.200, 0.235, 0.205), 1.0), "quadrante": ((0.850, 0.845, 0.820), 1.2),
    "tetti": ((0.775, 0.760, 0.722), 4.0), "giallo": ((0.800, 0.690, 0.330), 0.5)}, ("cornici", "pietra", "ornati", "grata", "ferro", "scura", "pietra_alta", "marmo"))
FONDO = F.FONDO

# ---- misure (metà destra) ---------------------------------------------------------------------------------------------------------------------------
XA, XB, XC, XE, XF, XG, XI = 1.471, 2.389, 4.565, 5.548, 8.378, 9.348, 10.51         # spigoli delle lesene
DP, DS = 0.193, 0.159                                       # sporgenza delle lesene, e di quella accanto allo spigolo
DW, DF = -1.00, -1.35                                       # dietro delle ali e dell'ordine alto
_M = [(XA, 0.0), (XA, DP), (XB, DP), (XB, 0.0), (XC, 0.0), (XC, DP), (XE, DP)]
BASSO = _M + [(XE, 0.0), (XF, 0.0), (XF, DS), (XG, DS), (XG, DP), (XI, DP), (XI, DW)]
ALTO = _M + [(XE, DF)]
tutta = lambda m: [(-x, d) for x, d in m[::-1]] + m         # noqa: E731
lato = lambda m, s: m if s > 0 else [(-x, d) for x, d in m[::-1]]             # noqa: E731
segno = lambda g, s: g if s < 0 else g[::-1]                # noqa: E731  verso dei nastri
LES = ((XA, XB, DP), (XC, XE, DP), (XF, XG + 0.01, DS), (XG, XI, DP))
XR, ZR, RR = 6.954, 4.834, 0.72                             # rosoni: centro, raggio del traforo
WD, ZD = 0.88, 3.99                                         # porta
TX0, TX1, TD0, TD1 = -14.646, -10.418, -4.680, -0.452       # campanile
PW, RI, R3 = 0.529, 0.055, 0.228                            # lesene del campanile, rientro dei mattoni, rientro della cella
CX, CD, MW = (TX0 + TX1) / 2, (TD0 + TD1) / 2, (TX1 - TX0) / 2


def _verso(v, f):
    """facce di pezzi chiusi girate tutte verso fuori (quelle da vicino le gira kit.build, quelle da lontano no)."""
    bm = bmesh.new()
    p = [bm.verts.new(q) for q in v]
    for g in {tuple(sorted(g)): g for g in f}.values():      # una copia leggera può avere due facce sugli stessi punti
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


def rilievo(mat, nome, tris, x, z, d, k=1.0, s=1, gira=0.0, inc=0.0):
    """scultura (nome = funzione che la fa) vista da vicino, e la sua copia da circa tris triangoli per il modello lontano (0 = da lontano sparisce)."""
    scultura.posa(F.fini(mat), nome(), x, z, d, k, s, None, gira, inc)
    if tris:
        scultura.posa("_lontano", scultura.leggera("cro" + nome.__name__, tris), x, z, d, k, s, None, gira, inc)
        scultura._LONTANO.append((mat, *_verso(*F.kit.parts.pop("_lontano"))))


def traforo(x0, x1, z0, z1, col, rig, d0, d1, sfalsate=False):
    """grata di pietra: ovali in fila con le losanghe negli incroci, o maglie sfalsate come una rete. Da lontano: poche sbarre."""
    px, pz, fori = (x1 - x0) / col, (z1 - z0) / rig, []
    if sfalsate:
        maglia = [(0.41, 0.09), (0.25, 0.44), (0.06, 0.84), (-0.06, 0.84), (-0.25, 0.44), (-0.41, 0.09), (-0.41, -0.09), (-0.25, -0.44), (-0.06, -0.84), (0.06, -0.84), (0.25, -0.44), (0.41, -0.09)]
        for j in range(1, rig):
            for i in range(col - j % 2):
                c, z = x0 + (i + 0.5 + 0.5 * (j % 2)) * px, z0 + j * pz
                fori.append(([(c + u * px, z + v * pz) for u, v in maglia], None))
    else:
        for j in range(rig):
            for i in range(col):
                fori.append((giro(x0 + (i + 0.5) * px, z0 + (j + 0.5) * pz, px * 0.41, pz * 0.43, 10), None))
        for j in range(1, rig):
            for i in range(1, col):
                x, z = x0 + i * px, z0 + j * pz
                fori.append(([(x + px * 0.13, z), (x, z + pz * 0.15), (x - px * 0.13, z), (x, z - pz * 0.15)], None))
    solido(F.fini(GR), rett(x0 - 0.02, x1 + 0.02, z0 - 0.02, z1 + 0.02), fori, d0, d1)
    box(BU, x0 - 0.05, x1 + 0.05, z0 - 0.05, z1 + 0.05, d0 - 0.25, d0 - 0.12)

    def pochi(m):
        for i in range(0, col + 1, 2):
            box(m, x0 + i * px - 0.045, x0 + i * px + 0.045, z0, z1, d1 - 0.03, d1)
        for j in range(0, rig + 1, 4 if sfalsate else 2):
            box(m, x0, x1, z0 + j * pz - 0.045, z0 + j * pz + 0.045, d1 - 0.035, d1 - 0.005)
    lontana(GR, pochi)


# ---- muri -------------------------------------------------------------------------------------------------------------------------------------------
def muri():
    for s in LAT:
        solido(MT, rett(*tra(s, XE - 0.05, XF + 0.05), 0.70, 7.30), [(giro(s * XR, ZR, RR + 0.08, RR + 0.08, 28), None)], -0.60, 0.0)
        box(MT, *tra(s, XB - 0.05, XC + 0.05), 0.70, 7.30, -0.60, 0.0)
        for a, b, d in LES:
            box(PI, *tra(s, a, b), 0.95, 7.30, -0.60, d)
        box(PI, *tra(s, XE, XI), FONDO, 8.22, DW, -0.55)
        box(PI, *tra(s, XG, XI), FONDO, 8.22, DW, 0.0)
        # zoccolo: liscio sul muro, coi dadi sotto le lesene
        for a, b in ((XB, XC), (XE, XF)):
            corsa(ZO, [(x, 0.0) for x in tra(s, a - 0.02, b + 0.02)], [(0.040, FONDO), (0.040, 0.875), (0.0, 0.905)], -0.30)
        for m in ([(XA, -0.1), (XA, DP), (XB, DP), (XB, -0.1)], [(XC, -0.1), (XC, DP), (XE, DP), (XE, -0.1)], [(XF, -0.1), (XF, DS), (XG, DS), (XG, DP), (XI, DP), (XI, DW)]):
            corsa(ZO, lato(m, s), [(0.065, FONDO), (0.065, 0.835), (0.085, 0.85), (0.085, 0.93), (0.060, 0.955), (0.060, 0.985), (0.030, 1.03), (0.020, 1.09), (0.0, 1.10)], -0.05)
    solido(PI, rett(-XA - 0.02, XA + 0.02, FONDO, 7.30), [(rett(-WD, WD, FONDO + 0.4, ZD), None)], -0.60, 0.0)
    box(PI, -XE, XE, 7.25, 8.22, DF, -0.02)
    lastra(PI, tutta(BASSO), 7.17, 8.12)
    # ordine alto
    solido(MT, rett(-XE + 0.05, XE - 0.05, 8.10, 13.95), [(rett(-0.80, 0.80, 9.30, 12.50), None)], -0.55, 0.0)
    box(PG, -XE, XE, 8.10, 15.0, DF, -0.75)
    for s in LAT:
        for a, b, d in LES[:2]:
            box(PG, *tra(s, a, b), 8.10, 13.95, -0.60, d)
        box(PG, *tra(s, XC, XE), 8.10, 14.0, DF, DP - 0.01)
    lastra(PA, tutta(ALTO), 13.87, 14.98)


CB = [(0.0, 7.72), (0.025, 7.735), (0.050, 7.775), (0.050, 7.930), (0.110, 7.938), (0.125, 7.960), (0.175, 7.968), (0.175, 8.060), (0.195, 8.075), (0.235, 8.140), (0.245, 8.170), (0.245, 8.190)]
CA = [(0.0, 14.38), (0.030, 14.395), (0.050, 14.440), (0.050, 14.590), (0.120, 14.600), (0.140, 14.630), (0.255, 14.645), (0.255, 14.790), (0.280, 14.810), (0.330, 14.920), (0.360, 14.990), (0.360, 15.015)]


def trabeazioni():
    p, q = tutta(BASSO), tutta(ALTO)
    cornice(PA, p, [(0.0, 7.15), (0.028, 7.16), (0.028, 7.275), (0.050, 7.285), (0.050, 7.345), (0.085, 7.380), (0.085, 7.410), (0.0, 7.425)], -0.10, 0.03)
    cornice(PA, p, CB, -0.30, 0.04)
    dentelli(F.fini(PA), p, 0.0, 7.805, 7.925, 0.125, 0.62, 0.098)
    corsa(SC, p, [(0.240, 8.185), (0.262, 8.195), (0.262, 8.232), (0.0, 8.290)], -0.40)
    cornice(PA, q, [(0.0, 13.885), (0.020, 13.890), (0.020, 14.000), (0.040, 14.010), (0.040, 14.125), (0.060, 14.135), (0.060, 14.215), (0.100, 14.255), (0.100, 14.300), (0.0, 14.315)], -0.10, 0.03)
    cornice(PA, q, CA, -0.30, 0.05)
    dentelli(F.fini(PA), q, 0.0, 14.455, 14.585, 0.150, 0.60, 0.110)
    corsa(SC, q, [(0.355, 15.010), (0.378, 15.020), (0.378, 15.065), (0.0, 15.130)], -0.40)
    for s in LAT:                                            # capitelli bassi: collarino, ovoli, abaco
        for a, b, d in LES:
            m = lato([(a, 0.0), (a, d), (b, d), (b, 0.0 if b < XI else DW)], s)
            cornice(PA, m, [(0.0, 6.735), (0.030, 6.745), (0.040, 6.775), (0.030, 6.805), (0.0, 6.815)], -0.08, 0.02)
            cornice(PA, m, [(0.0, 6.885), (0.018, 6.890), (0.018, 6.920), (0.050, 6.980), (0.065, 7.030), (0.065, 7.045), (0.095, 7.055), (0.095, 7.135), (0.0, 7.150)], -0.08, 0.025)
            for k in range(7):
                x = a + (b - a) * (k + 0.5) / 7
                if a != XG or x > XG:
                    rilievo(PA, _ovolo, 0, s * x, 6.965, d + 0.035)


def _ovolo():
    return scultura.scolpisci("cro_ovolo", [("u", (0, 0, 0), (0.044, 0.050, 0.030))], 0.014, 54, 1)


def _festone():
    """festoncino di foglie fra le due volute del capitello alto."""
    q = []
    for k in range(9):
        t = -1 + k / 4
        q += [("u", (t * 0.27, -0.085 * (1 - t * t) + 0.01, 0.02), (0.045, 0.036, 0.040)), ("u", (t * 0.27 + 0.02, -0.085 * (1 - t * t) - 0.015, 0.035), (0.024, 0.030, 0.026))]
    return scultura.scolpisci("cro_festone", q, 0.0130, 300, 1)


def capitelli():
    """ordine alto: capitelli ionici con le volute ai capi, il festoncino e l'abaco."""
    for s in LAT:
        for a, b, d in LES[:2]:
            c, w = (a + b) / 2, (b - a) / 2
            m = lato([(a, 0.0), (a, d), (b, d), (b, 0.0 if b < XE else DF)], s)
            cornice(PG, m, [(0.0, 13.36), (0.025, 13.37), (0.035, 13.40), (0.025, 13.43), (0.0, 13.44)], -0.08, 0.02)
            corsa(PG, m, [(0.0, 13.58), (0.040, 13.62), (0.070, 13.68), (0.070, 13.72), (0.030, 13.735)], -0.05)
            corsa(PG, m, [(0.075, 13.725), (0.095, 13.735), (0.095, 13.800), (0.120, 13.825), (0.120, 13.870), (0.0, 13.885)], -0.05)
            for v in LAT:
                x = s * (c + v * (w - 0.02))
                scultura.chiocciola(F.fini(PG), x, 13.635, 0.185, d - 0.02, d + 0.135, s * v, 1.7, 0.28)
                disco(PG, x, 13.635, 0.160, d - 0.02, d + 0.085, 12)
                disco(F.fini(PG), x, 13.635, 0.034, d, d + 0.150, 8)
            rilievo(PG, _festone, 0, s * c, 13.60, d + 0.045, w / 0.49)


# ---- rosoni -----------------------------------------------------------------------------------------------------------------------------------------
def rosoni():
    for s in LAT:
        x, n = s * XR, 32
        c = lambda r, k=n: giro(x, ZR, r, r, k)              # noqa: E731
        anello(F.fini(PA), c(RR), c(1.01), [(0, -0.40), (0, -0.05), (0.10, 0.035), (0.22, 0.060), (0.30, 0.060), (0.34, 0.040), (0.62, 0.040), (0.66, 0.070), (0.82, 0.085), (0.96, 0.060), (1, 0.030), (1, -0.03)])
        lontana(PA, lambda m: anello(m, c(RR, 14), c(1.01, 14), [(0, -0.40), (0, -0.05), (0.2, 0.06), (0.9, 0.07), (1, -0.03)]))
        for k in range(36):                                  # corona di perle sulla mostra
            t = 2 * math.pi * k / 36
            r = RR + 0.29 * 0.48
            prisma(F.fini(PA), giro(x + r * math.cos(t), ZR + r * math.sin(t), 0.040, 0.040, 6), 0.03, 0.068)
        fori = [(giro(x, ZR, 0.055, 0.055, 8), None)]
        for k in range(12):
            t = 2 * math.pi * k / 12
            u, w = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            p = lambda a, b: (x + u[0] * a + w[0] * b, ZR + u[1] * a + w[1] * b)                 # noqa: E731
            fori.append(([p(0.105, 0.0), p(0.24, -0.046), p(0.315, -0.055), p(0.365, 0.0), p(0.315, 0.055), p(0.24, 0.046)], None))
            fori.append((giro(*p(0.470, 0.0), 0.092, 0.092, 8), None))
            t += math.pi / 12
            u, w = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            fori.append(([p(0.375, 0.0), p(0.405, -0.026), p(0.435, 0.0), p(0.405, 0.026)], None))
            fori.append(([p(0.550, 0.0), p(0.640, -0.095), p(0.665, 0.0), p(0.640, 0.095)], None))
        solido(F.fini(GR), giro(x, ZR, RR + 0.02, RR + 0.02, 24), fori, -0.22, -0.15)
        anello(GR, c(RR - 0.030, 16), c(RR + 0.02, 16), [(0, -0.23), (0, -0.135), (1, -0.135), (1, -0.23)])

        def raggi(m):
            for k in range(6):
                t = math.pi * k / 6
                scultura.nastro(m, [(x + q * RR * math.cos(t), ZR + q * RR * math.sin(t)) for q in LAT], 0.085, -0.20, -0.15 + 0.002 * k)
            anello(m, giro(x, ZR, 0.36, 0.36, 12), giro(x, ZR, 0.44, 0.44, 12), [(0, -0.21), (0, -0.14), (1, -0.14), (1, -0.21)])
        lontana(GR, raggi)
        disco(BU, x, ZR, RR + 0.05, -0.55, -0.45, 16)


# ---- portale ----------------------------------------------------------------------------------------------------------------------------------------
def _girale():
    """pezzo di candelabra: due foglie a ricciolo e il bocciolo, alto 0,42."""
    q = [("c", (0, 0.0, 0.0), (0, 0.40, 0.0), 0.022, 0.018), ("u", (0, 0.36, 0.018), (0.050, 0.050, 0.028)), ("u", (0, 0.06, 0.012), (0.042, 0.032, 0.026))]
    for s in LAT:
        q += filo([(0.0, 0.05, 0.01), (s * 0.095, 0.11, 0.022), (s * 0.140, 0.19, 0.026), (s * 0.100, 0.255, 0.030), (s * 0.050, 0.215, 0.032)], 0.025, 0.021)
        q += filo([(0.0, 0.24, 0.01), (s * 0.070, 0.29, 0.024), (s * 0.125, 0.355, 0.018)], 0.026, 0.013)
        q += [("u", (s * 0.135, 0.065, 0.010), (0.030, 0.042, 0.020)), ("u", (s * 0.062, 0.165, 0.014), (0.026, 0.036, 0.024)), ("u", (s * 0.135, 0.305, 0.008), (0.022, 0.030, 0.016))]
    return scultura.scolpisci("cro_girale", q, 0.0110, 560, 1)


def _rosetta():
    """rosetta d'acanto: sette foglie coi nervi, un giro di foglioline e il bottone."""
    q = [("u", (0, 0, 0.034), (0.030, 0.030, 0.026)), ("u", (0, 0, 0.0), (0.070, 0.070, 0.012))]
    for k in range(7):
        a = math.pi / 2 + 2 * math.pi * k / 7
        c, e = math.cos(a), math.sin(a)
        q += filo([(0.030 * c, 0.030 * e, 0.010), (0.086 * c, 0.086 * e, 0.030), (0.134 * c, 0.134 * e, 0.014)], [0.015, 0.025, 0.009])
        b = a + math.pi / 7
        q += filo([(0.020 * math.cos(b), 0.020 * math.sin(b), 0.028), (0.056 * math.cos(b), 0.056 * math.sin(b), 0.040)], 0.014, 0.011)
    return scultura.scolpisci("cro_rosetta", q, 0.0080, 440, 1)


def _capitello():
    """capitello delle lesene del portale: due riccioli agli spigoli e una foglia in mezzo."""
    q = [("u", (0, 0.09, 0.02), (0.060, 0.100, 0.045)), ("b", (0, 0.10, 0.0), (0.20, 0.08, 0.03))]
    for s in LAT:
        q += [("u", (s * 0.205, 0.155, 0.045), (0.062, 0.062, 0.050)), ("u", (s * 0.205, 0.155, 0.090), (0.028, 0.028, 0.030)), ("u", (s * 0.115, 0.075, 0.025), (0.045, 0.085, 0.040))]
        q += filo([(s * 0.03, 0.02, 0.03), (s * 0.10, 0.14, 0.05), (s * 0.17, 0.20, 0.05)], 0.026, 0.022)
    return scultura.scolpisci("cro_capitello", q, 0.0120, 420, 1)


def _rosetta():
    q = [("u", (0, 0, 0.02), (0.045, 0.045, 0.034))] + [("u", (0.075 * math.cos(a), 0.075 * math.sin(a), 0.010), (0.046, 0.046, 0.026)) for a in (math.pi * 0.4 * k + math.pi / 2 for k in range(5))]
    return scultura.scolpisci("cro_rosetta", q, 0.0120, 190, 1)


def _cartoccio():
    """cartiglio bianco in mezzo all'architrave."""
    q = [("u", (0, 0.0, 0.02), (0.17, 0.12, 0.055)), ("u", (0, 0.0, 0.055), (0.10, 0.075, 0.040))]
    for s in LAT:
        q += filo([(s * 0.05, 0.12, 0.03), (s * 0.17, 0.13, 0.05), (s * 0.245, 0.05, 0.045), (s * 0.20, -0.02, 0.050)], 0.034, 0.030) + filo([(s * 0.03, -0.12, 0.03), (s * 0.14, -0.13, 0.045), (s * 0.215, -0.08, 0.035)], 0.030, 0.026)
        q += filo([(s * 0.20, 0.03, 0.02), (s * 0.34, 0.06, 0.035), (s * 0.46, 0.0, 0.020)], 0.032, 0.014)
    return scultura.scolpisci("cro_cartoccio", q, 0.0125, 820, 1)


def _frutta():
    """foglie e frutti dentro i mezzi frontoni del portale (parte dal capo alto, x verso fuori)."""
    rng = np.random.default_rng(5)
    q = [("b", (0.42, 0.10, -0.03), (0.36, 0.07, 0.03))]
    q += filo([(0.03, 0.05, 0.03), (0.03, 0.30, 0.05), (0.10, 0.44, 0.06), (0.22, 0.42, 0.07), (0.27, 0.32, 0.07), (0.20, 0.25, 0.07), (0.14, 0.30, 0.07)], 0.036, 0.030)
    q += filo([(0.30, 0.03, 0.03), (0.42, 0.20, 0.06), (0.54, 0.27, 0.06), (0.62, 0.20, 0.06), (0.56, 0.14, 0.06), (0.51, 0.18, 0.06)], 0.032, 0.024)
    for x, z, r in ((0.10, 0.34, 0.085), (0.24, 0.31, 0.080), (0.38, 0.27, 0.075), (0.52, 0.21, 0.070), (0.65, 0.14, 0.060), (0.12, 0.17, 0.080), (0.28, 0.15, 0.080), (0.44, 0.11, 0.070), (0.58, 0.07, 0.055), (0.76, 0.05, 0.045)):
        q += [("u", (x, z, 0.02), (r, r, 0.060)), ("u", (x + rng.uniform(-.015, .015), z + rng.uniform(-.015, .015), 0.072), (r * 0.45, r * 0.45, 0.028))]
        a = rng.uniform(0, 6.28)
        q += filo([(x, z, 0.03), (x + 0.085 * math.cos(a), z + 0.075 * math.sin(a), 0.055), (x + 0.12 * math.cos(a + 0.5), z + 0.10 * math.sin(a + 0.5), 0.03)], 0.030, 0.014)
    return scultura.scolpisci("cro_frutta", q, 0.0135, 1100, 1)


def _statuetta():
    """la Madonna sul portale, in piedi su una nuvola: velo, manto, il Bambino sul braccio e l'altra mano tesa col rosario. Alta 1,18."""
    q = [("t", (0, 0.05, 0), (0, 0.52, 0), 0.175, 0.125), ("t", (0, 0.50, 0), (0.01, 0.84, 0), 0.125, 0.105), ("u", (0.01, 0.86, 0), (0.145, 0.070, 0.085)), ("c", (0.01, 0.88, 0.01), (0.02, 0.98, 0.02), 0.042, 0.038),
         ("u", (0.02, 1.055, 0.035), (0.055, 0.075, 0.058)), ("u", (0.02, 1.075, 0.0), (0.075, 0.092, 0.074)), ("u", (0.0, 0.90, -0.045), (0.140, 0.18, 0.070)), ("u", (-0.10, 0.48, -0.02), (0.110, 0.34, 0.10)),
         ("c", (0.14, 0.86, 0.0), (0.205, 0.70, 0.06), 0.045, 0.036), ("c", (0.205, 0.70, 0.06), (0.300, 0.58, 0.13), 0.034, 0.020), ("c", (-0.13, 0.86, 0.0), (-0.175, 0.69, 0.07), 0.045, 0.036), ("c", (-0.175, 0.69, 0.07), (-0.06, 0.66, 0.14), 0.036, 0.024),
         ("u", (-0.115, 0.79, 0.105), (0.055, 0.095, 0.050)), ("u", (-0.095, 0.915, 0.115), (0.040, 0.047, 0.040)), ("c", (-0.10, 0.71, 0.12), (-0.03, 0.62, 0.155), 0.030, 0.020), ("u", (0, 0.03, 0), (0.24, 0.07, 0.17))]
    for x, a in ((-0.10, 0.03), (-0.045, -0.02), (0.01, 0.02), (0.065, -0.01), (0.115, 0.015)):
        q += filo([(x + a, 0.06, 0.150), (x, 0.32, 0.135), (x * 0.75, 0.58, 0.110)], 0.021, 0.009)
    q += filo([(0.10, 0.84, 0.07), (0.06, 0.62, 0.115), (-0.06, 0.48, 0.125), (-0.16, 0.36, 0.07)], 0.024, 0.016) + filo([(0.30, 0.58, 0.13), (0.305, 0.46, 0.135), (0.28, 0.36, 0.13)], 0.012, 0.010)
    return scultura.scolpisci("cro_statuetta", q, 0.0125, 3000, 1)


def portale():
    pl, dl = 0.292, 0.200                                    # piano delle lesene e della mostra
    # battenti di legno, soglia
    box(PV, -WD - 0.02, WD + 0.02, 0.02, ZD + 0.02, -0.60, -0.46)
    for s in LAT:
        for z0, z1 in ((0.15, 1.00), (1.12, 2.35), (2.47, 3.86)):
            anello(PV, rett(*tra(s, 0.17, WD - 0.12), z0 + 0.07, z1 - 0.07), rett(*tra(s, 0.10, WD - 0.05), z0, z1), [(0, -0.47), (0, -0.445), (0.4, -0.425), (1, -0.435), (1, -0.47)])
            for k in (1, 2, 3):
                x = s * (0.17 + (WD - 0.29) * k / 4)
                box(BU, x - 0.005, x + 0.005, z0 + 0.09, z1 - 0.09, -0.47, -0.456)
    box(BU, -0.008, 0.008, 0.05, ZD, -0.47, -0.452)
    box(ZO, -WD - 0.35, WD + 0.35, FONDO, 0.040, -0.60, 0.36)
    # mostra della porta
    de, fu = [(WD, 0.0), (WD, ZD), (-WD, ZD), (-WD, 0.0)], [(1.24, 0.0), (1.24, 4.24), (-1.24, 4.24), (-1.24, 0.0)]
    fascia(F.fini(PI), de, fu, [(0, -0.02), (0, dl - 0.05), (0.10, dl - 0.02), (0.30, dl - 0.02), (0.34, dl + 0.01), (0.66, dl + 0.01), (0.74, dl + 0.045), (1.0, dl + 0.045), (1.0, 0.0)])
    lontana(PI, lambda m: crosta(m, [[(x, z, d) for x, z in a] for a, d in ((de, -0.02), (de, dl), (fu, dl + 0.04), (fu, 0.0))], [[(x, z, -0.03) for x, z in a] for a in (de, de, fu, fu)]))
    for s in LAT:                                            # lesene coi girali
        x0, x1 = tra(s, 1.227, 1.711)
        c = s * 1.469
        box(PI, x0, x1, 0.0, 4.95, -0.02, pl - 0.045)
        box(OR, x0 + 0.05, x1 - 0.05, 0.42, 4.00, 0.0, pl - 0.033)
        for a, b in ((x0, x0 + 0.055), (x1 - 0.055, x1)):
            box(PI, a, b, 0.42, 4.05, 0.0, pl)
        for z0, z1 in ((FONDO, 0.42), (4.00, 4.08)):
            box(PI, x0 - 0.02, x1 + 0.02, z0, z1, 0.0, pl + 0.015)
        for k in range(8):
            rilievo(OR, _girale, 26, c, 0.50 + 0.435 * k, pl - 0.04, 1.02, 1)
        cornice(PI, [(x0, 0.0), (x0, pl), (x1, pl), (x1, 0.0)], [(0.0, 4.055), (0.030, 4.065), (0.030, 4.130), (0.070, 4.165), (0.070, 4.240), (0.095, 4.255), (0.095, 4.310), (0.0, 4.330)], -0.05, 0.02)
        box(PI, x0, x1, 4.30, 4.98, 0.0, pl)
        rilievo(PA, _rosetta, 0, c, 4.66, pl, 1.75)
        rilievo(PA, _capitello, 60, c, 4.08, pl - 0.01)
    cornice(PI, [(-1.25, dl), (1.25, dl)], [(0.0, 4.20), (0.025, 4.21), (0.025, 4.285), (0.045, 4.295), (0.070, 4.355), (0.070, 4.390), (0.0, 4.405)], -0.05, 0.02)
    box(PI, -1.25, 1.25, 4.20, 4.98, -0.02, dl)
    for x in (-0.86, 0.0, 0.86):
        rilievo(PA, _rosetta, 0, x, 4.68, dl, 1.75)
    rilievo(PA, _cartoccio, 120, 0.0, 4.15, dl + 0.055, 1.05)
    # cornice, risaltata sulle lesene
    p = tutta([(1.05, dl + 0.02), (1.05, pl), (1.725, pl), (1.725, 0.0)])
    cornice(PA, p, [(0.0, 4.93), (0.025, 4.94), (0.045, 4.985), (0.095, 5.000), (0.110, 5.030), (0.190, 5.040), (0.190, 5.110), (0.205, 5.125), (0.235, 5.185), (0.235, 5.210)], -0.05, 0.035)
    corsa(SC, p, [(0.230, 5.205), (0.245, 5.215), (0.245, 5.240), (0.0, 5.275)], -0.10)
    # mezzi frontoni curvi, col fogliame
    for s in LAT:
        g = curva([(0.98, 5.975), (1.16, 5.960), (1.40, 5.880), (1.63, 5.735), (1.80, 5.560), (1.93, 5.345)], 0.09)
        for w, off, d1, m in ((0.085, 0.0, 0.545, PG), (0.075, 0.075, 0.505, PA), (0.055, 0.135, 0.455, PA)):
            q = [(s * (x - off * 0.55), z - off) for x, z in g]
            scultura.nastro(m, segno(q, s), w, 0.0, d1)
        prisma(PA, [(s * x, z) for x, z in [(0.98, 5.24), (1.90, 5.24)] + [(x - 0.09, z - 0.13) for x, z in g[::-1]] + [(0.98, 5.84)]], 0.0, 0.405)
        rilievo(OR, _frutta, 110, s * 0.99, 5.31, 0.40, 1.0, s)
    # la statuetta sul suo dado
    box(PI, -0.30, 0.30, 5.22, 5.60, 0.02, 0.42)
    corsa(PI, [(-0.30, 0.02), (-0.30, 0.42), (0.30, 0.42), (0.30, 0.02)], [(0.0, 5.52), (0.03, 5.53), (0.045, 5.58), (0.045, 5.63), (0.0, 5.65)], -0.30)
    rilievo(PA, _rosetta, 0, 0.0, 5.40, 0.42, 1.15)
    rilievo(PG, _statuetta, 260, 0.05, 5.64, 0.23, 1.0)
    # dadi ai lati della porta, col ricciolo in cima
    for s in LAT:
        x0, x1 = tra(s, 1.204, 1.729)
        box(PI, x0, x1, FONDO, 1.10, 0.0, 0.67)
        box(PI, x0 - 0.02, x1 + 0.02, FONDO, 0.10, 0.0, 0.69)
        corsa(PI, [(x0, 0.0), (x0, 0.67), (x1, 0.67), (x1, 0.0)], [(0.0, 1.055), (0.030, 1.065), (0.045, 1.100), (0.045, 1.150), (0.0, 1.165)], -0.30)
        a, b = tra(s, 1.235, 1.698)
        with ldn.lato((a, 0.0), (a, 0.67)) as m:             # fianco sinistro: x va verso la strada, il ricciolo si vede di profilo
            pr = [(-m, 1.16), (m - 0.16, 1.16)] + giro(m - 0.215, 1.385, 0.225, 0.225, 14, -math.pi / 2 + 0.3, math.pi * 0.72) + [(-0.02, 1.46), (-0.16, 1.36), (-m, 1.32)]
            prisma(PI, pr, a - b, 0.0)
            scultura.chiocciola(F.fini(PI), m - 0.215, 1.385, 0.200, -0.02, 0.022, 1, 1.9, 0.26)
        with ldn.lato((b, 0.67), (b, 0.0)) as m:
            scultura.chiocciola(F.fini(PI), -m + 0.215, 1.385, 0.200, -0.02, 0.022, -1, 1.9, 0.26)


# ---- finestrone, frontone, volute ---------------------------------------------------------------------------------------------------------------------
def _arco_di_foglie(frutti):
    rng = np.random.default_rng(9)
    R, q = 2.0, []
    for k in range(29):
        u = 1 - 2 * k / 28
        t, g = math.pi / 2 + math.radians(56) * u, 0.55 + 0.45 * math.cos(u * 1.35)
        for off, r in ((-0.200, 0.075), (-0.085, 0.090), (0.045, 0.080)):
            a, r, o = t + rng.uniform(-0.014, 0.014), r * g * rng.uniform(0.80, 1.20), -0.09 + (off + 0.09) * g
            x, z, b = (R + o) * math.cos(a), (R + o) * math.sin(a), rng.uniform(0, 6.28)
            if frutti:
                if (k + int(off < -0.1)) % 2:
                    q += [("u", (x + rng.uniform(-.02, .02), z + rng.uniform(-.02, .02), 0.105), (r * 0.62, r * 0.62, 0.050))]
                continue
            q += [("u", (x, z, 0.0), (r, r, 0.105))]
            q += filo([(x, z, 0.06), (x + 0.10 * math.cos(b), z + 0.10 * math.sin(b), 0.115), (x + 0.19 * math.cos(b + 0.3), z + 0.19 * math.sin(b + 0.3), 0.060)], 0.042, 0.014)
    if not frutti:
        q += filo([((R - 0.09) * math.cos(t), (R - 0.09) * math.sin(t), -0.08) for t in (math.pi / 2 + math.radians(56) * (1 - 2 * k / 24) for k in range(25))], [0.09 + 0.05 * math.sin(math.pi * k / 24) for k in range(25)])
    return scultura.scolpisci("cro_frutti_arco" if frutti else "cro_ghirlanda", q, 0.0185, 900 if frutti else 5200, 1)


def _ghirlanda():
    """arco di foglie sopra il finestrone: centro dell'arco nell'origine, raggio 2,0."""
    return _arco_di_foglie(False)


def _frutti_arco():
    return _arco_di_foglie(True)


def _mensola():
    """mensola a S col fogliame che scende, ai lati del finestrone."""
    q = filo([(0.02, 0.42, 0.04), (0.10, 0.40, 0.08), (0.12, 0.28, 0.09), (0.05, 0.16, 0.08), (0.06, 0.02, 0.08), (0.15, -0.06, 0.07), (0.18, 0.03, 0.06)], 0.050, 0.045)
    q += filo([(0.05, 0.0, 0.03), (0.05, -0.30, 0.04), (0.03, -0.62, 0.03), (0.04, -0.90, 0.02)], 0.050, 0.016) + [("b", (0.05, 0.16, 0.0), (0.06, 0.28, 0.04))]
    for k in range(6):
        q += [("u", (0.045 + 0.030 * (-1) ** k, -0.12 - 0.13 * k, 0.055), (0.042 - 0.003 * k, 0.050, 0.030))]
    return scultura.scolpisci("cro_mensola", q, 0.0130, 700, 1)


def finestra():
    i, o = rett(-0.77, 0.77, 9.30, 12.48), rett(-1.245, 1.245, 9.20, 12.98)
    traforo(-0.76, 0.76, 9.32, 12.46, 6, 9, -0.20, -0.12)
    pr = [(0, -0.26), (0, 0.090), (0.12, 0.110), (0.24, 0.085), (0.30, 0.085), (0.34, 0.115), (0.62, 0.120), (0.68, 0.150), (0.92, 0.160), (1.0, 0.140), (1.0, -0.02)]
    anello(F.fini(PA), i, o, pr)
    lontana(PA, lambda m: anello(m, i, o, [(0, -0.26), (0, 0.10), (1.0, 0.150), (1.0, -0.02)]))
    for k in range(15):                                      # ovoli scavati sulla mostra
        for s in LAT:
            rilievo(PA, _ovolo, 0, s * 0.998, 9.62 + 0.20 * k, 0.112, 1.60)
        if k < 9:
            rilievo(PA, _ovolo, 0, -0.80 + 0.20 * k, 12.715, 0.112, 1.60)
    box(PA, -1.245, 1.245, 12.95, 13.32, -0.02, 0.135)
    for x in (-0.80, 0.0, 0.80):
        rilievo(PA, _rosetta, 0, x, 13.13, 0.135, 1.35)
    for s in LAT:
        rilievo(OR, _mensola, 60, s * 1.255, 12.62, 0.06, 1.05, s)
    a = [(-1.30, 0.0), (-1.30, 0.14), (1.30, 0.14), (1.30, 0.0)]
    cornice(PA, a, [(0.0, 13.28), (0.03, 13.29), (0.06, 13.34), (0.16, 13.355), (0.16, 13.40), (0.20, 13.44), (0.20, 13.47), (0.0, 13.49)], -0.05, 0.03)
    for r, d, w in ((1.70, 0.20, 0.10), (1.58, 0.13, 0.08)):                 # archetti sotto la ghirlanda
        h = math.asin((13.49 - 12.22) / r)
        g = [(r * math.cos(t), 12.22 + r * math.sin(t)) for t in (h + (math.pi - 2 * h) * k / 14 for k in range(15))]
        scultura.nastro(PA, g, w, -0.02, d)
    prisma(PA, [(1.50 * math.cos(t), 12.22 + 1.70 * math.sin(t)) for t in (0.86 + (math.pi - 1.72) * k / 12 for k in range(13))], -0.02, 0.06)
    rilievo(SC, _ghirlanda, 420, 0.0, 12.22, 0.30)
    rilievo(PG, _frutti_arco, 0, 0.0, 12.22, 0.30)
    rilievo(PA, _cartoccio, 0, 0.0, 13.64, 0.06, 0.95)
    # davanzale coi dentelli
    a = [(-1.50, 0.0), (-1.50, 0.12), (1.50, 0.12), (1.50, 0.0)]
    cornice(PA, a, [(0.0, 8.86), (0.02, 8.87), (0.03, 9.02), (0.10, 9.035), (0.10, 9.10), (0.0, 9.12)], -0.05, 0.03)
    corsa(SC, a, [(0.09, 9.085), (0.125, 9.095), (0.135, 9.18), (0.0, 9.225)], -0.05)
    dentelli(F.fini(PA), a, 0.0, 8.89, 9.01, 0.11, 0.60, 0.075)


AP, PEN = 17.26, 0.505                                      # colmo del frontone e pendenza


def _pigna():
    """pinnacolo: coppa a foglie e pigna, alto 0,95."""
    q = [("t", (0, 0.0, 0), (0, 0.08, 0), 0.17, 0.12), ("u", (0, 0.22, 0), (0.205, 0.19, 0.205)), ("t", (0, 0.36, 0), (0, 0.45, 0), 0.115, 0.150), ("u", (0, 0.64, 0), (0.130, 0.24, 0.130)), ("c", (0, 0.80, 0), (0, 0.98, 0), 0.060, 0.026)]
    for k in range(8):
        a = math.pi * k / 4
        q += filo([(0.12 * math.cos(a), 0.06, 0.12 * math.sin(a)), (0.225 * math.cos(a), 0.22, 0.225 * math.sin(a)), (0.14 * math.cos(a), 0.38, 0.14 * math.sin(a))], 0.048, 0.030)
    for j in range(5):
        q += [("u", ((0.132 - 0.014 * j) * math.cos(a), 0.50 + 0.085 * j, (0.132 - 0.014 * j) * math.sin(a)), (0.036, 0.042, 0.036)) for a in (math.pi * (k + 0.5 * (j % 2)) / 3.5 for k in range(7))]
    return scultura.scolpisci("cro_pigna", q, 0.0165, 1300, 1)


def frontone():
    zt = lambda x: AP - PEN * abs(x)                         # noqa: E731
    prisma(MR, [(-4.30, 15.0), (4.30, 15.0), (0.0, zt(0) - 0.25)], -0.55, 0.0)
    prisma(PG, [(-4.40, 15.0), (4.40, 15.0), (0.0, zt(0) - 0.08)], -0.85, -0.50)
    xs = (4.62, 0.0, -4.62)
    giu, su = [(x, zt(x) - 0.52) for x in xs], [(x, zt(x)) for x in xs]
    pr = [(0, 0.03), (0.08, 0.055), (0.12, 0.060), (0.38, 0.060), (0.40, 0.125), (0.46, 0.150), (0.48, 0.290), (0.72, 0.290), (0.76, 0.315), (0.90, 0.385), (0.93, 0.400)]
    fascia(F.fini(PA), giu, su, pr)
    lontana(PA, lambda m: crosta(m, [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(giu, su)] for t, d in ((0, 0.04), (0.42, 0.09), (0.50, 0.29), (0.93, 0.40))],
                                 [[(xa + (xb - xa) * t, za + (zb - za) * t, -0.03) for (xa, za), (xb, zb) in zip(giu, su)] for t in (0, 0.42, 0.50, 0.93)]))
    v = [F.kit.P(x, zt(x) + e, d) for x in xs for e, d in ((-0.045, 0.40), (0.0, 0.415), (0.02, 0.38), (0.055, -0.86), (-0.12, -0.86))]
    F.kit.add(SC, v, [[5 * i + j, 5 * i + 5 + j, 5 * i + 5 + (j + 1) % 5, 5 * i + (j + 1) % 5] for i in (0, 1) for j in range(5)] + [list(range(5)), list(range(10, 15))[::-1]])
    for s in LAT:                                            # dentelli in pendenza
        for k in range(26):
            x = 0.12 + k * 0.155
            prisma(F.fini(PA), [(s * a, zt(a) + b) for a, b in ((x, -0.455), (x + 0.085, -0.455), (x + 0.085, -0.335), (x, -0.335))], 0.0, 0.118)
        # dadi coi pinnacoli
        x, d, w = s * (XC + XE) / 2, -0.135, 0.315
        box(PG, x - w, x + w, 15.05, 16.12, d - 0.415, d + 0.415)
        for z0, z1, o, m in ((15.05, 15.16, 0.03, PG), (16.02, 16.09, 0.035, PG), (16.08, 16.15, 0.075, PG), (16.14, 16.22, 0.105, SC)):
            box(m, x - w - o, x + w + o, z0, z1, d - 0.415 - o, d + 0.415 + o)
        rilievo(SC, _pigna, 130, x, 16.21, d, 1.0)
    croce()


def croce():
    """croce di ferro traforata: due tondini per braccio con la traliccia in mezzo, anelli ai capi, raggi al centro."""
    d, zc, w = -0.28, 20.0, 0.060
    f = F.fini(FE)
    box(SC, -0.24, 0.24, 16.9, 17.42, d - 0.22, d + 0.22)

    def asta(a, b, n):                                       # da a a b (x, z)
        L = math.dist(a, b)
        u, v = ((b[0] - a[0]) / L, (b[1] - a[1]) / L), (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
        p = lambda t, e: (a[0] + u[0] * t + v[0] * e, a[1] + u[1] * t + v[1] * e, d)             # noqa: E731
        for e in (-w, w):
            tube(FE, p(0, e), p(L, e), 0.017, 0.017, 5)
        for k in range(n):
            tube(f, p(L * k / n, w * (-1) ** k), p(L * (k + 1) / n, -w * (-1) ** k), 0.010, 0.010, 4)
    asta((0.0, 17.38), (0.0, 20.42), 24)
    asta((-0.62, zc), (0.62, zc), 10)
    for x, z in ((-0.76, zc), (0.76, zc), (0.0, 20.58)):     # anelli dei capi
        anello(FE, giro(x, z, 0.115, 0.115, 10), giro(x, z, 0.155, 0.155, 10), [(0, d - 0.018), (0, d + 0.018), (1, d + 0.018), (1, d - 0.018)])
    anello(FE, giro(0, 17.80, 0.085, 0.13, 10), giro(0, 17.80, 0.120, 0.17, 10), [(0, d - 0.018), (0, d + 0.018), (1, d + 0.018), (1, d - 0.018)])
    for k in range(12):
        a = math.pi / 6 * k + math.pi / 12
        tube(f, (0.08 * math.cos(a), zc + 0.08 * math.sin(a), d), (0.36 * math.cos(a), zc + 0.36 * math.sin(a), d), 0.012, 0.004, 4)
    tube(FE, (-0.03, 18.55, d - 0.02), (-1.62, 16.40, d - 0.45), 0.018, 0.018, 5)


VOL = [(5.80, 11.74), (5.785, 11.30), (5.79, 10.90), (5.86, 10.35), (6.17, 9.77), (6.52, 9.43), (6.90, 9.15), (7.36, 8.91), (7.78, 8.88), (8.15, 9.01)]


def volute():
    R, cz = 7.10, 2.94                                       # arco dei mezzi frontoni sulle ali: centro a x = 6,1
    for s in LAT:
        c = curva(VOL, 0.18)
        prisma(PG, [(s * x, z) for x, z in [(5.40, 8.15), (8.15, 8.15)] + c[::-1] + [(5.40, 11.74)]], -0.46, 0.0)
        g = [(s * (x + 0.02), z - 0.02) for x, z in c]
        scultura.nastro(PG, segno(g, s), 0.10, -0.47, 0.035)
        scultura.chiocciola(PG, s * 5.84, 12.11, 0.37, -0.46, 0.045, s, 1.7, 0.27)
        disco(PG, s * 5.84, 12.11, 0.300, -0.45, -0.015, 18)
        disco(PG, s * 5.84, 12.11, 0.075, -0.42, 0.055, 10)
        # mezzo frontone curvo
        t0, t1 = math.acos((7.47 - 6.1) / R), math.acos((10.86 - 6.1) / R)
        a = lambda r, n=12, u0=t0: [(6.1 + r * math.cos(u0 + (t1 - u0) * k / n), cz + r * math.sin(u0 + (t1 - u0) * k / n)) for k in range(n + 1)]    # noqa: E731
        for r, w, d1, m in ((R - 0.035, 0.07, 0.035, SC), (R - 0.115, 0.10, 0.0, PA), (R - 0.205, 0.09, -0.11, PA), (R - 0.275, 0.06, -0.20, PA)):
            scultura.nastro(m, segno([(s * x, z) for x, z in a(r)], s), w, -0.78, d1)
        q = [p for p in a(R - 0.28) if p[0] > 7.70]
        prisma(PA, [(s * x, z) for x, z in [(7.70, 8.15), (10.60, 8.15)] + q[::-1] + [(7.70, cz + (R - 0.28) * math.sin(math.acos(1.6 / (R - 0.28))))]], -0.76, -0.28)


# ---- campanile ----------------------------------------------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def faccia(k, r=0.0):
    """piano di lavoro su un lato del campanile: 0 davanti, 1 destra, 2 dietro, 3 sinistra (il calvario); r = rientro. Rende la mezza larghezza."""
    x0, x1, d0, d1 = TX0 + r, TX1 - r, TD0 + r, TD1 - r
    q = [(x0, d1), (x1, d1), (x1, d0), (x0, d0)]
    with ldn.lato(q[k], q[(k + 1) % 4]) as m:
        yield m


def giro_torre(r, pw, ri):
    """pianta chiusa del campanile, coi mattoni rientrati fra le lesene: comincia e finisce in mezzo al lato dietro."""
    x0, x1, d0, d1 = TX0 + r, TX1 - r, TD0 + r, TD1 - r
    q = [(CX, d0 + ri), (x0 + pw, d0 + ri), (x0 + pw, d0), (x0, d0), (x0, d0 + pw), (x0 + ri, d0 + pw), (x0 + ri, d1 - pw), (x0, d1 - pw), (x0, d1), (x0 + pw, d1), (x0 + pw, d1 - ri), (x1 - pw, d1 - ri), (x1 - pw, d1), (x1, d1),
         (x1, d1 - pw), (x1 - ri, d1 - pw), (x1 - ri, d0 + pw), (x1, d0 + pw), (x1, d0), (x1 - pw, d0), (x1 - pw, d0 + ri), (CX, d0 + ri)]
    return q if ri else [q[0]] + [q[i] for i in (3, 8, 13, 18)] + [q[-1]]


def _medaglia():
    """medaglione coi riccioli in mezzo al frontoncino spezzato."""
    q = [("u", (0, 0, 0.0), (0.185, 0.225, 0.055)), ("u", (0, -0.02, 0.050), (0.085, 0.120, 0.040)), ("u", (0, 0.075, 0.055), (0.060, 0.065, 0.040))]
    q += filo([(0.20 * math.cos(t), 0.245 * math.sin(t), 0.035) for t in (2 * math.pi * k / 18 for k in range(19))], 0.036, 0.036)
    for s in LAT:
        q += [("u", (s * 0.12, 0.27, 0.02), (0.065, 0.045, 0.045)), ("u", (s * 0.21, 0.10, 0.015), (0.045, 0.06, 0.04)), ("u", (s * 0.13, -0.24, 0.015), (0.06, 0.045, 0.04))]
    return scultura.scolpisci("cro_medaglia", q + [("u", (0, 0.29, 0.03), (0.07, 0.05, 0.05))], 0.0140, 900, 1)


def finestra_torre():
    """finestra a grata del secondo ordine, nel piano dei mattoni."""
    i, o = rett(-0.585, 0.585, 9.42, 11.42), rett(-0.80, 0.80, 9.32, 11.66)
    traforo(-0.575, 0.575, 9.43, 11.41, 5, 14, -0.16, -0.10, True)
    anello(F.fini(PA), i, o, [(0, -0.24), (0, 0.050), (0.18, 0.070), (0.30, 0.050), (0.72, 0.050), (0.80, 0.090), (1.0, 0.085), (1.0, -0.02)])
    lontana(PA, lambda m: anello(m, i, o, [(0, -0.24), (0, 0.06), (1.0, 0.085), (1.0, -0.02)]))
    for k in range(11):
        for s in LAT:
            rilievo(PA, _ovolo, 0, s * 0.695, 9.55 + 0.19 * k, 0.050, 1.25)
        if k < 6:
            rilievo(PA, _ovolo, 0, -0.45 + 0.18 * k, 11.54, 0.050, 1.25)
    box(PA, -0.80, 0.80, 11.64, 12.06, -0.02, 0.075)
    for x in (-0.56, 0.0, 0.56):
        rilievo(PA, _rosetta, 0, x, 11.86, 0.075, 1.0)
    a = [(-0.84, 0.0), (-0.84, 0.08), (0.84, 0.08), (0.84, 0.0)]
    cornice(PA, a, [(0.0, 12.02), (0.03, 12.03), (0.06, 12.08), (0.15, 12.10), (0.15, 12.17), (0.21, 12.24), (0.21, 12.27), (0.0, 12.30)], -0.05, 0.03)
    for s in LAT:                                            # frontoncino spezzato: due spezzoni inclinati
        for w, e, d1, m in ((0.075, 0.0, 0.290, SC), (0.085, 0.078, 0.240, PA), (0.05, 0.142, 0.170, PA)):
            g = [(s * (1.045 - e * 0.3), 12.36 - e * 0.6), (s * (0.46 + e * 0.1), 12.80 - e)]
            scultura.nastro(m, segno(g[::-1], s), w, -0.02, d1)
        prisma(PA, [(s * x, z) for x, z in ((0.50, 12.26), (0.92, 12.26), (0.50, 12.60))], -0.02, 0.10)
    rilievo(PA, _medaglia, 70, 0.0, 12.68, 0.03, 1.05)
    a = [(-0.88, 0.0), (-0.88, 0.07), (0.88, 0.07), (0.88, 0.0)]
    cornice(PA, a, [(0.0, 9.06), (0.05, 9.08), (0.07, 9.15), (0.12, 9.17), (0.12, 9.25), (0.0, 9.29)], -0.05, 0.03)


def orologio(z=13.99, r=0.475):
    disco(QU, 0.0, z, r, -0.02, 0.050, 32)
    anello(FE, giro(0, z, r, r, 32), giro(0, z, r + 0.03, r + 0.03, 32), [(0, 0.0), (0, 0.065), (1, 0.065), (1, 0.0)])
    f = F.fini(FE)
    for k in range(12):                                      # numeri romani: gruppetti di aste
        t = math.pi / 2 - math.pi / 6 * k
        n = (3, 1, 2, 3, 3, 2, 3, 3, 4, 3, 2, 3)[k]
        for j in range(n):
            u = t + (j - (n - 1) / 2) * 0.075
            c, e = math.cos(u), math.sin(u)
            prisma(f, [(0.29 * c + a * e, z + 0.29 * e - a * c) if q < 0 else (0.41 * c + a * e, z + 0.41 * e - a * c) for q, a in ((-1, -0.009), (1, -0.009), (1, 0.009), (-1, 0.009))], 0.045, 0.058)
    for t, l, w in ((math.radians(41), 0.34, 0.020), (math.radians(152), 0.24, 0.026)):         # l'ora della foto: le nove e otto
        p = lambda a, o: (a * math.cos(t) - o * math.sin(t), z + a * math.sin(t) + o * math.cos(t))      # noqa: E731
        prisma(FE, [p(-0.09, w), p(-0.09, -w), p(l, -w * 0.5), p(l, w * 0.5)], 0.06, 0.072)
    disco(FE, 0.0, z, 0.035, 0.05, 0.080, 8)


def campana(x, z, d, k):
    F.kit.lathe(BR, x, d, z, [(0.0, 0.50), (0.05, 0.49), (0.14, 0.41), (0.40, 0.31), (0.68, 0.27), (0.80, 0.22), (0.86, 0.08)], k, 16)
    tube(BR, (x, z - 0.08 * k, d), (x, z + 0.4 * k, d), 0.055 * k, 0.02, 6)
    box(FE, x - 0.55 * k, x + 0.55 * k, z + 0.86 * k, z + 1.04 * k, d - 0.09, d + 0.09)


def campanile():
    p = giro_torre(0.0, PW, RI)
    lastra(PI, [(TX0, TD0), (TX1, TD0), (TX1, TD1), (TX0, TD1)], 7.21, 8.14)
    lastra(PI, [(TX0, TD0), (TX1, TD0), (TX1, TD1), (TX0, TD1)], 14.90, 15.50)
    for k in range(4):
        with faccia(k) as m:
            for z0, z1, mt in ((0.95, 7.20, PI), (8.10, 14.95, PI)):
                box(mt, -m, -m + PW, z0, z1, -PW, 0.0)       # una lesena d'angolo per lato
            box(MC, -m + 0.3, m - 0.3, 0.70, 7.20, -0.50, -RI)
            w = m - 0.40
            if k in (0, 3):
                solido(MC, rett(-w, w, 8.10, 14.95), [(rett(-0.59, 0.59, 9.41, 11.43), None)], -0.50, -RI)
            else:
                box(MC, -w, w, 8.10, 14.95, -0.50, -RI)
        if k in (0, 3):
            with faccia(k, RI) as m:
                finestra_torre()
                if k == 3:
                    orologio()
    corsa(ZO, p, [(0.060, FONDO), (0.060, 0.80), (0.080, 0.815), (0.080, 0.905), (0.055, 0.925), (0.030, 1.00), (0.020, 1.055), (0.0, 1.065)], -0.05)
    cornice(PA, p, [(0.0, 7.19), (0.028, 7.20), (0.028, 7.275), (0.050, 7.285), (0.050, 7.345), (0.085, 7.380), (0.085, 7.410), (0.0, 7.425)], -0.10, 0.03)
    cornice(PA, p, [(0.0, 7.72), (0.03, 7.735), (0.06, 7.80), (0.06, 7.86), (0.11, 7.885), (0.13, 7.93), (0.22, 7.945), (0.22, 8.04), (0.24, 8.055), (0.30, 8.13), (0.33, 8.16), (0.33, 8.19)], -0.30, 0.04)
    corsa(SC, p, [(0.325, 8.185), (0.350, 8.195), (0.350, 8.240), (0.0, 8.310)], -0.40)
    cornice(PA, p, [(0.0, 14.90), (0.025, 14.91), (0.025, 14.96), (0.045, 14.99), (0.045, 15.02), (0.0, 15.035)], -0.10, 0.02)
    cornice(PA, p, [(0.0, 15.24), (0.03, 15.25), (0.07, 15.32), (0.16, 15.335), (0.16, 15.43), (0.20, 15.46), (0.24, 15.53), (0.24, 15.56)], -0.30, 0.04)
    corsa(SC, p, [(0.235, 15.55), (0.260, 15.56), (0.260, 15.605), (0.0, 15.68)], -0.50)
    # basamento di marmo bianco senza scritta leggibile
    with faccia(0, RI):
        box(MA, -0.60, 0.565, 3.83, 4.55, -0.02, 0.022)
    # cella: cornice di pietra a due gradini, arco, balaustrini
    lastra(BU, [(TX0 + 0.8, TD0 + 0.8), (TX1 - 0.8, TD0 + 0.8), (TX1 - 0.8, TD1 - 0.8), (TX0 + 0.8, TD1 - 0.8)], 15.45, 15.70)
    lastra(PG, [(TX0 + R3, TD0 + R3), (TX1 - R3, TD0 + R3), (TX1 - R3, TD1 - R3), (TX0 + R3, TD1 - R3)], 20.05, 20.70)
    for k in range(4):
        with faccia(k, R3) as m:
            box(PG, -m, -m + 0.30, 15.50, 20.10, -0.30, 0.0)
            solido(MC, rett(-m + 0.25, m - 0.25, 15.50, 20.10), [(arco(0.0, 0.59, 15.72, 18.62, 14, 0.56), None)], -0.60, -0.095)
            for s in LAT:
                box(PG, *tra(s, m - 0.485, m - 0.28), 15.50, 19.85, -0.20, -0.045)
            box(PG, -m + 0.28, m - 0.28, 19.82, 20.10, -0.20, -0.045)
            box(PG, -0.60, 0.60, 15.60, 15.80, -0.30, -0.02)
            box(PG, -0.60, 0.60, 16.50, 16.63, -0.25, -0.01)
            for i in range(4):
                F.kit.lathe(PG, -0.44 + 0.293 * i, -0.13, 15.79, [(0.0, 0.080), (0.06, 0.080), (0.09, 0.050), (0.26, 0.098), (0.46, 0.055), (0.60, 0.045), (0.66, 0.080), (0.72, 0.080)], 1.0, 8)
            if k in (0, 3):
                campana(0.0, 17.55 if k == 0 else 17.65, -0.32, 0.94 if k == 0 else 0.70)
    q = giro_torre(R3, 0, 0)
    cornice(PG, q, [(0.0, 20.44), (0.02, 20.45), (0.04, 20.52), (0.09, 20.55), (0.10, 20.60), (0.10, 20.72), (0.13, 20.76), (0.13, 20.79), (0.0, 20.83)], -0.30, 0.025)
    lastra(TE, [(TX0 + R3 + 0.1, TD0 + R3 + 0.1), (TX1 - R3 - 0.1, TD0 + R3 + 0.1), (TX1 - R3 - 0.1, TD1 - R3 - 0.1), (TX0 + R3 + 0.1, TD1 - R3 - 0.1)], 20.60, 20.86)
    for k in range(4):                                       # parapetto a croci traforate
        with faccia(k, R3) as m:
            box(PG, -m, -m + 0.27, 20.78, 21.70, -0.27, 0.0)
            passo = (2 * m - 0.27 + 0.13) / 4
            for i in range(4):
                c = -m + 0.205 + passo * (i + 0.5)
                w, zc = passo / 2 - 0.085, 21.23
                g = [(-w, 20.80), (w, 20.80), (w, 21.57), (0.20, 21.57), (0.20, zc + 0.14), (0.14, zc + 0.14), (0.14, 21.55), (-0.14, 21.55), (-0.14, zc + 0.14), (-0.20, zc + 0.14), (-0.20, 21.57), (-w, 21.57)]
                a, b = 0.060, 0.205
                f = [(a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b)]
                buchi = [([(c + s * 0.23 - 0.075, zc - 0.20), (c + s * 0.23 + 0.075, zc - 0.20), (c + s * 0.23 + 0.075, zc - 0.145), (c + s * 0.23 - 0.075, zc - 0.145)], None) for s in LAT]
                solido(PG, [(c + x, z) for x, z in g], [([(c + x, zc + z) for x, z in f], None)] + buchi, -0.155, -0.015)
                box(PG, c - w - 0.03, c + w + 0.03, 20.78, 20.84, -0.17, 0.0)
                if i:
                    box(PG, c - passo / 2 - 0.065, c - passo / 2 + 0.065, 20.80, 21.64, -0.17, 0.0)

# ---- calvario -------------------------------------------------------------------------------------------------------------------------------------------
def _cristo():
    """il Crocifisso di marmo, alto 1,75: testa reclinata alla sua destra, braccia tese, ginocchia piegate. Piedi nell'origine, dorso sul piano d = 0."""
    q = [("u", (-0.025, 1.360, 0.125), (0.165, 0.190, 0.105)), ("u", (-0.020, 1.160, 0.120), (0.122, 0.160, 0.088)), ("u", (-0.010, 0.990, 0.120), (0.145, 0.110, 0.100)), ("c", (-0.05, 1.480, 0.130), (-0.165, 1.555, 0.175), 0.060, 0.054),
         ("u", (-0.225, 1.610, 0.185), (0.070, 0.090, 0.080), -0.45), ("u", (-0.215, 1.625, 0.155), (0.088, 0.104, 0.086), -0.45)]
    q += filo([(-0.13, 1.45, 0.125), (-0.24, 1.545, 0.105), (-0.40, 1.670, 0.090), (-0.54, 1.80, 0.065), (-0.67, 1.93, 0.045)], [0.080, 0.066, 0.054, 0.046, 0.030])
    q += filo([(0.10, 1.45, 0.125), (0.24, 1.560, 0.105), (0.42, 1.690, 0.090), (0.58, 1.81, 0.065), (0.73, 1.93, 0.045)], [0.080, 0.066, 0.054, 0.046, 0.030])
    for s, x in ((-1, -0.70), (1, 0.76)):
        q += [("u", (x, 1.955, 0.035), (0.046, 0.046, 0.028))] + filo([(x + s * 0.01, 1.96, 0.04), (x + s * 0.045, 1.985, 0.065)], 0.016, 0.010)
    for s, k in ((-1, -0.175), (1, -0.015)):
        q += filo([(s * 0.075 - 0.01, 0.97, 0.120), (k * 0.6 + s * 0.035, 0.78, 0.185), (k, 0.60, 0.215), (k * 0.75 + 0.01, 0.46, 0.175), (0.02 + s * 0.030, 0.24, 0.125), (0.035 + s * 0.022, 0.07, 0.110)], [0.094, 0.082, 0.066, 0.062, 0.050, 0.038])
        q += filo([(0.035 + s * 0.024, 0.07, 0.110), (0.040 + s * 0.026, -0.02, 0.165), (0.040 + s * 0.022, -0.075, 0.205)], 0.040, 0.026)
        q += filo([(-0.02 + s * 0.02, 1.365, 0.225), (-0.02 + s * 0.085, 1.330, 0.212), (-0.02 + s * 0.135, 1.375, 0.180)], 0.024, 0.018) + filo([(-0.02 + s * 0.02, 1.255, 0.212), (-0.02 + s * 0.100, 1.170, 0.190)], 0.017, 0.013)
    # panno annodato sul fianco
    q += filo([(-0.165, 1.050, 0.110), (-0.080, 1.000, 0.215), (0.060, 1.005, 0.215), (0.150, 1.060, 0.110)], 0.036, 0.036) + filo([(-0.165, 0.960, 0.110), (-0.075, 0.890, 0.220), (0.050, 0.900, 0.215), (0.150, 0.980, 0.115)], 0.040, 0.036)
    q += filo([(-0.155, 0.900, 0.130), (-0.080, 0.810, 0.215), (0.045, 0.820, 0.205), (0.140, 0.900, 0.120)], 0.034, 0.030) + filo([(0.145, 1.050, 0.145), (0.205, 0.950, 0.150), (0.190, 0.800, 0.130), (0.215, 0.700, 0.110)], 0.046, 0.024)
    # barba, capelli, corona di spine
    q += [("u", (-0.252, 1.530, 0.232), (0.036, 0.046, 0.034), -0.45)] + filo([(-0.150, 1.640, 0.200), (-0.140, 1.560, 0.215), (-0.150, 1.470, 0.225)], 0.026, 0.018) + filo([(-0.300, 1.650, 0.190), (-0.318, 1.570, 0.200), (-0.310, 1.490, 0.215)], 0.024, 0.016)
    q += filo([(-0.305, 1.665, 0.150), (-0.290, 1.685, 0.240), (-0.215, 1.690, 0.272), (-0.140, 1.665, 0.225), (-0.128, 1.650, 0.140)], 0.021, 0.021)
    return unisci(scultura.scolpisci("cro_cristo", q, 0.0118, 5600, 1), sposta(testa("folla_uomo_05", 0.205, -16, 20, -26, 900), -0.232, 1.600, 0.198))


def _dolente():
    """l'Addolorata in piedi accanto alla croce: velo lungo, testa china verso il Figlio, mani giunte. Alta 1,62."""
    raggio = lambda z: float(np.interp(z, (0.0, 0.40, 0.75, 1.18), (0.215, 0.195, 0.180, 0.150)))    # noqa: E731
    su = lambda z, a, e=0.0: ((raggio(z) + e) * math.sin(math.radians(a)), z, (raggio(z) + e) * math.cos(math.radians(a)) * 0.90)                # noqa: E731  punto sulla veste
    q = [("t", (0, 0.0, 0.0), (0, 0.41, 0.0), 0.215, 0.195), ("t", (0, 0.40, 0.0), (0, 0.76, 0.0), 0.195, 0.180), ("t", (0, 0.75, 0.0), (0.0, 1.18, 0.0), 0.180, 0.150), ("u", (0.0, 1.17, 0.0), (0.205, 0.120, 0.135)),
         ("c", (0.0, 1.24, 0.02), (-0.02, 1.36, 0.045), 0.060, 0.052), ("u", (-0.035, 1.430, 0.060), (0.066, 0.090, 0.072), -0.12), ("u", (-0.015, 1.465, 0.000), (0.112, 0.130, 0.105), -0.12), ("u", (0.0, 1.30, -0.020), (0.150, 0.170, 0.105)),
         ("u", (0.075, 0.72, -0.03), (0.150, 0.50, 0.150)), ("b", (0, 0.015, 0.0), (0.235, 0.03, 0.20))]
    for s in LAT:                                            # braccia e mani giunte sul petto
        q += filo([(s * 0.185, 1.17, 0.02), (s * 0.235, 0.98, 0.085), (s * 0.130, 0.955, 0.190), (-0.02 + s * 0.020, 1.03, 0.225)], [0.078, 0.074, 0.058, 0.030])
        q += filo([(-0.015 + s * 0.070, 1.545, 0.035), (-0.02 + s * 0.096, 1.440, 0.045), (s * 0.108, 1.320, 0.055), (s * 0.128, 1.210, 0.070), (s * 0.160, 1.09, 0.105)], [0.026, 0.028, 0.034, 0.038, 0.034])
    q += [("u", (-0.020, 1.050, 0.230), (0.030, 0.060, 0.034)), ("u", (0.0, 1.02, 0.17), (0.09, 0.07, 0.06))]
    rng = np.random.default_rng(3)
    for k, a in enumerate((-72, -52, -35, -20, -5, 9, 24, 40, 58, 78)):        # pieghe della veste, in piedi sulla pelle
        b, z = a + rng.uniform(-5, 5), (0.86, 0.70, 0.80, 0.62, 0.84)[k % 5]
        q += filo(curva([su(0.015, a, 0.010), su(0.28, (a + b) / 2, 0.006), su(z * 0.8, b, 0.004), su(z, b, -0.010)], 0.08), 0.030, 0.012)
    for z0, z1, e in ((1.02, 0.62, 0.022), (0.94, 0.46, 0.024), (0.84, 0.30, 0.024)):        # manto raccolto di traverso
        q += filo(curva([su(z0, 62, e), su(z0 * 0.55 + z1 * 0.45, 25, e), su(z1 + 0.06, -20, e), su(z1 + 0.10, -58, e)], 0.06), 0.032, 0.020)
    q += filo(curva([su(0.93, -34, 0.030), su(0.70, -40, 0.030), su(0.40, -46, 0.026), su(0.12, -44, 0.020)], 0.08), 0.040, 0.030)
    return unisci(scultura.scolpisci("cro_dolente", q, 0.0125, 5600, 1), sposta(testa("folla_donna_03", 0.200, -22, 18, -8, 900), -0.036, 1.425, 0.052))


def _roccia():
    """le rocce ai piedi della croce."""
    rng = np.random.default_rng(21)
    q = [("b", (0, 0.06, 0.0), (0.42, 0.07, 0.15))]
    for x, z, r in ((-0.36, 0.12, 0.14), (-0.20, 0.18, 0.16), (-0.02, 0.20, 0.15), (0.16, 0.13, 0.13), (0.34, 0.08, 0.10), (-0.46, 0.05, 0.09), (-0.10, 0.10, 0.17)):
        q += [("u", (x, z, rng.uniform(-0.02, 0.05)), (r, r * 0.80, r * 0.95), rng.uniform(-0.5, 0.5)), ("b", (x + 0.04, z + 0.01, 0.06), (r * 0.6, r * 0.42, 0.06))]
    return scultura.scolpisci("cro_roccia", q, 0.0190, 760, 0)


def recinto(a, b, centri):
    """ringhiera di ferro: correnti, sbarre fitte e pannelli con la croce e i quadri agli angoli (centri = metri dal primo capo)."""
    with ldn.lato(a, b) as m:
        f, z0, z1 = F.fini(FE), 0.27, 1.05
        for z in (z0, z1, 0.98):
            box(FE, -m, m, z - 0.012, z + 0.012, -0.012, 0.012)
        for x in (-m, m):
            box(FE, x - 0.017, x + 0.017, 0.15, z1 + 0.03, -0.017, 0.017)
        w, cc = 0.33, [c - m for c in centri]
        n = round(2 * m / 0.115)
        for k in range(1, n):
            x = -m + 2 * m * k / n
            if min(abs(x - c) for c in cc) > w:
                box(f, x - 0.007, x + 0.007, z0, z1, -0.007, 0.007)
        for c in cc:
            for s in LAT:
                box(FE, c + s * w - 0.010, c + s * w + 0.010, z0, z1, -0.010, 0.010)
                box(f, c + s * 0.052 - 0.007, c + s * 0.052 + 0.007, z0, z1, -0.007, 0.007)
                for z in (0.43, 0.82):
                    x = c + s * 0.168
                    for r in (0.088, 0.038):
                        anello(f, rett(x - r + 0.012, x + r - 0.012, z - r + 0.012, z + r - 0.012), rett(x - r, x + r, z - r, z + r), [(0, -0.007), (0, 0.007), (1, 0.007), (1, -0.007)])
                    box(f, *sorted((x + s * 0.088, x + s * 0.162)), z - 0.007, z + 0.007, -0.007, 0.007)
                    box(f, x - 0.007, x + 0.007, *((z0, z - 0.088) if z < 0.6 else (z + 0.088, 0.98)), -0.007, 0.007)
            box(FE, c - 0.10, c + 0.10, 0.613, 0.637, -0.013, 0.013), box(FE, c - 0.012, c + 0.012, 0.49, 0.76, -0.013, 0.013)


def calvario():
    y0, y1 = TD0 - 0.02, TD1 - 0.02
    box(MA, -16.80, TX0 + 0.02, FONDO, 0.110, y0, y1 + 0.05)
    box(MA, -16.36, TX0 + 0.02, 0.05, 0.215, -4.28, -0.94)
    with faccia(3) as m:                                     # x verso la strada
        c = 0.06
        box(MA, c - 0.60, c + 0.60, 0.20, 1.22, -RI - 0.02, 0.40)
        q = [(c - 0.60, 0.0), (c - 0.60, 0.40), (c + 0.60, 0.40), (c + 0.60, 0.0)]
        corsa(MA, q, [(0.06, 0.20), (0.06, 0.30), (0.03, 0.33), (0.0, 0.37)], -0.05)
        corsa(MA, q, [(0.0, 1.10), (0.03, 1.115), (0.05, 1.16), (0.09, 1.175), (0.09, 1.25), (0.075, 1.28), (0.0, 1.30)], -0.30)
        box(MA, c - 0.60, c + 0.60, 1.20, 1.295, -RI - 0.02, 0.40)
        xc = c + 0.04
        box(MA, xc - 0.14, xc + 0.14, 1.28, 4.96, 0.04, 0.18)
        box(MA, xc - 0.93, xc + 0.93, 4.16, 4.42, 0.035, 0.185)
        box(GI, xc - 0.19, xc + 0.16, 4.60, 4.76, 0.17, 0.198)
        for x, w in ((-0.12, 0.008), (-0.065, 0.008), (-0.010, 0.008), (0.055, 0.008), (0.10, 0.008)):                 # INRI
            box(F.fini(FE), xc + x - w, xc + x + w, 4.635, 4.725, 0.19, 0.201)
        rilievo(MA, _cristo, 460, xc, 2.37, 0.165)
        rilievo(MA, _dolente, 400, c + 0.44, 1.285, 0.17, 1.04)
        rilievo(MA, _roccia, 90, c - 0.16, 1.27, 0.20, 0.95)
    recinto((-16.22, -4.13), (-16.22, -1.09), (0.42, 2.62))
    recinto((-16.22, -1.09), (TX0, -1.09), (0.42,))
    recinto((TX0, -4.13), (-16.22, -4.13), (-16.22 * -1 + TX0 - 0.42,))


# ---- corpo della chiesa: pianta della carta, altezze dalla carta tecnica, forme semplici --------------------------------------------------------------------
@contextlib.contextmanager
def carta():
    """il corpo della chiesa è girato di 2,75 gradi rispetto alla facciata (foto aerea e carta)."""
    t, prima = math.radians(2.75), F.kit.frame[:]
    F.kit.frame[:] = [0.303, -5 + 0.785, math.cos(t), math.sin(t), math.sin(t), -math.cos(t)]
    yield
    F.kit.frame[:] = prima


def corpo(x0, x1, d0, d1, z, scuro=0.90, sporge=0.10, volta=0.0):
    """blocco intonacato (d0 = dietro) col parapetto annerito e la cornicetta."""
    box(IN, x0, x1, FONDO, z - 0.30, d0, d1)
    g = [((x0 + x1) / 2, d0), (x0, d0), (x0, d1), (x1, d1), (x1, d0), ((x0 + x1) / 2, d0)]
    corsa(IN, g, [(0.0, z - scuro - 0.10), (0.05, z - scuro - 0.08), (sporge, z - scuro), (0.012, z - scuro + 0.06)], -0.25)
    corsa(SC, g, [(0.006, z - scuro), (0.006, z - 0.10), (0.05, z - 0.08), (0.05, z), (-0.28, z), (-0.28, z - 0.5)], -0.29)
    tetto(TE, x0 + 0.2, x1 - 0.2, d0 + 0.2, d1 - 0.2, z - 0.34, 0.0, "d")
    if volta:                                                # l'estradosso della volta, bianco di calce
        c, w, n = (x0 + x1) / 2, (x1 - x0) / 2 - 0.55, 10
        g = [(c - w * math.cos(math.pi * i / n), z - 0.36 + volta * math.sin(math.pi * i / n)) for i in range(n + 1)]
        v = [F.kit.P(x, q, d) for d in (d0 + 0.3, d1 - 0.3) for x, q in g]
        F.kit.add(TE, v, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)] + [list(range(n, -1, -1)), list(range(n + 1, 2 * n + 2))])


def lunetta(x, z, r):
    """finestra a mezzaluna delle navate."""
    g = arco(x, r, z - 0.02, z, 10)
    prisma(BU, g, -0.05, 0.012)
    fascia(IN, g, arco(x, r + 0.13, z - 0.02, z, 10), [(0.0, 0.0), (0.0, 0.055), (1.0, 0.055), (1.0, -0.02)])
    for k in (-0.33, 0.33):
        box(FE, x + k * r - 0.02, x + k * r + 0.02, z, z + r * 0.93, 0.0, 0.03)


def dietro():
    for s in LAT:                                            # navate basse, dritte come la facciata
        g = [(4.6, -0.9), (4.4, -15.6), (10.38, -15.6), (10.40, -0.9)] if s > 0 else [(-4.6, -0.9), (-10.40, -0.9), (-10.30, -15.4), (-5.4, -15.4)]
        lastra(IN, g[::-1], FONDO, 7.80)
        lastra(TE, g[::-1], 7.78, 7.86)
        a, b = ((10.40, -0.95), (10.38, -15.6)) if s > 0 else ((-10.30, -15.4), (-10.40, -4.65))
        corsa(SC, [a, b], [(0.0, 7.55), (0.06, 7.58), (0.06, 8.08), (-0.24, 8.10), (-0.24, 7.7)], -0.26)
    box(IN, TX0 + 0.06, -10.2, FONDO, 8.30, -6.25, TD0 + 0.10)                     # muro stretto dietro il campanile
    corsa(SC, [(TX0 + 0.06, -6.25), (TX0 + 0.06, TD0 + 0.05)], [(0.0, 8.16), (0.05, 8.18), (0.05, 8.44), (0.0, 8.47)], -0.60)
    lastra(TE, [(TX0 + 0.1, -6.25), (-10.2, -6.25), (-10.2, TD0 + 0.1), (TX0 + 0.1, TD0 + 0.1)], 8.25, 8.34)
    with ldn.lato((TX0 + 0.06, -6.25), (TX0 + 0.06, TD0)) as m:
        for z in (2.67, 6.62):
            box(BU, -0.16, 0.24, z - 0.34, z + 0.34, -0.02, 0.008)
            anello(IN, rett(-0.16, 0.24, z - 0.34, z + 0.34), rett(-0.21, 0.29, z - 0.39, z + 0.39), [(0, 0.0), (0, 0.022), (1, 0.022), (1, 0.0)])
        tube(IN, (-m + 0.10, -0.5, 0.06), (-m + 0.10, 8.2, 0.06), 0.055, 0.055, 8)
    with carta():
        corpo(-5.15, 5.25, -14.9, -0.45, 13.75, 0.95, 0.10, 0.95)
        for s in LAT:
            x = 5.25 if s > 0 else -5.15
            a, b = ((x, -0.6), (x, -14.6)) if s > 0 else ((x, -14.6), (x, -0.6))
            with ldn.lato(a, b) as m:
                for d in (3.25, 8.35):
                    lunetta(s * (d - 0.6 - m), 11.0, 0.76)
                for d in (5.80, 10.90):                      # barbacani inclinati fra una finestra e l'altra
                    c = s * (d - 0.6 - m)
                    v = [F.kit.P(c + e, z, q) for e in (-0.24, 0.24) for z, q in ((7.6, -0.05), (7.6, 2.3), (8.3, 2.3), (12.0, 0.25), (12.0, -0.05))]
                    F.kit.add(IN, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5] for k in range(5)])
        # transetto con le testate a capanna, crociera ottagona, cupola, coro
        x0, x1, d0, d1 = -10.40, 10.75, -24.35, -14.65
        box(IN, x0, x1, FONDO, 12.9, d0, d1)
        cd = (d0 + d1) / 2
        v = [F.kit.P(x, z, d) for x in (x0 + 0.20, x1 - 0.20) for d, z in ((d0 - 0.15, 12.80), (d1 + 0.15, 12.80), (cd, 15.15))]
        F.kit.add(TE, v, [[0, 2, 1], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])
        for s in LAT:
            x = x1 if s > 0 else x0
            a, b = ((x, d1), (x, d0)) if s > 0 else ((x, d0), (x, d1))
            with ldn.lato(a, b) as m:
                prisma(IN, [(-m, 12.0), (m, 12.0), (m, 12.95), (0.0, 15.31), (-m, 12.95)], -0.45, 0.02)
                for q in LAT:
                    scultura.nastro(SC, [(q * (m + 0.1), 12.93), (0.0, 15.37)][::q], 0.16, -0.50, 0.12)
                g = arco(0.0, 0.85, 9.4, 11.6, 12)
                prisma(BU, g, 0.0, 0.032)
                fascia(IN, g, arco(0.0, 1.05, 9.4, 11.6, 12), [(0.0, 0.02), (0.0, 0.09), (1.0, 0.09), (1.0, 0.0)])
        e, k = 4.95, 1.55
        ott = [(-e, -k), (-e, k), (-k, e), (k, e), (e, k), (e, -k), (k, -e), (-k, -e)]
        o = [(0.05 + a, cd - 0.05 + b) for a, b in ott]
        lastra(IN, o[::-1], 13.0, 17.30)
        g = [((o[0][0] + o[-1][0]) / 2, (o[0][1] + o[-1][1]) / 2)] + o
        g.append(g[0])
        corsa(SC, g, [(0.0, 17.02), (0.05, 17.05), (0.14, 17.16), (0.14, 17.52), (0.0, 17.58)], -0.40)
        lastra(TE, scultura.scosta(g, -0.2)[1:-1][::-1], 17.2, 17.54)
        F.kit.lathe(TE, 0.05, cd - 0.05, 17.50, [(0.0, 3.35), (0.22, 3.35), (0.25, 3.15), (0.75, 2.92), (1.22, 2.42), (1.60, 1.65), (1.82, 0.85), (1.90, 0.12)], 1.0, 24)
        corpo(-4.70, 5.95, -35.0, -24.2, 14.95, 0.80, 0.10, 0.80)


def masse():
    """pochi blocchi al posto dei pezzi fini."""
    for s in LAT:
        box(PI, *tra(s, WD, XI), FONDO, 8.15, DW, 0.04)
        for a, b, d in LES[:2] + ((XF, XI, DP),):
            box(PI, *tra(s, a, b), FONDO, 8.15, -0.1, d)
        box(PI, *tra(s, 1.204, 1.729), FONDO, 1.40, -0.1, 0.67)
        box(PI, *tra(s, 1.204, 1.729), 1.3, 5.0, -0.1, 0.29)
        prisma(PG, [(s * x, z) for x, z in ((5.4, 8.2), (10.6, 8.2), (9.4, 9.2), (7.6, 9.9), (7.6, 9.0), (6.4, 9.8), (5.8, 11.0), (6.1, 12.2), (5.4, 12.2))], -0.75, 0.0)
        box(SC, *tra(s, 4.57, 5.55), 15.0, 16.26, -0.6, 0.34)
    box(PI, -WD, WD, ZD, 8.15, DW, 0.04), box(PV, -WD, WD, FONDO, ZD, DW, -0.45), box(ZO, -WD - 0.35, WD + 0.35, FONDO, 0.04, -0.5, 0.36)
    box(SC, -XI - 0.2, XI + 0.2, 7.95, 8.25, DW, 0.42)
    box(MT, -XE, XE, 8.1, 15.1, DF, 0.05), box(SC, -XE - 0.35, XE + 0.35, 14.65, 15.08, DF, 0.50)
    prisma(PA, [(-4.5, 15.0), (4.5, 15.0), (0.0, AP)], -0.85, 0.38)
    box(PA, -1.95, 1.95, 4.95, 5.25, 0.0, 0.50), box(PA, -1.75, 1.75, 5.2, 5.9, 0.0, 0.42)
    box(PI, TX0, TX1, FONDO, 8.2, TD0, TD1), box(PI, TX0 - 0.3, TX1 + 0.3, 7.95, 8.25, TD0 - 0.3, TD1 + 0.3), box(PI, TX0, TX1, 8.2, 15.65, TD0, TD1)
    box(PG, TX0 + R3, TX1 - R3, 15.6, 21.55, TD0 + R3, TD1 - R3)
    box(MA, -16.80, TX0 + 0.02, FONDO, 0.110, TD0 - 0.02, TD1 + 0.03), box(MA, -16.24, TX0, 0.1, 1.06, -4.15, -1.07)
    box(MA, TX0 - 0.40, TX0, 1.0, 4.4, -3.1, -1.9)
    lastra(IN, [(4.4, -15.6), (10.38, -15.6), (10.40, -0.9), (4.6, -0.9)], FONDO, 8.08), lastra(IN, [(-10.30, -15.4), (-5.4, -15.4), (-4.6, -0.9), (-10.40, -0.9)], FONDO, 8.08)
    box(IN, TX0 + 0.06, -10.2, FONDO, 8.45, -6.25, TD0 + 0.1)
    with carta():
        for x0, x1, d0, d1, z in ((-5.15, 5.25, -14.9, -0.45, 13.75), (-10.40, 10.75, -24.35, -14.65, 13.9), (-4.70, 5.95, -35.0, -24.2, 14.95), (-4.9, 5.0, -24.4, -14.7, 17.55)):
            box(IN, x0, x1, FONDO, z, d0, d1)


# ---- texture ----------------------------------------------------------------------------------------------------------------------------------------------
def mattoni(nome, seme, giunto, luce, corsi=24, n=256):
    """mattoncini lunghi e bassi a corsi sfalsati, coi giunti chiari e scuri consumati."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    c = (y / h).astype(int) % corsi
    t = np.ones((n, n))
    for j in range(corsi):
        m, a, w = c == j, int(rng.integers(0, 30)), n / 7
        for i in range(7):
            q = m & (((x - a - i * w) % n) < w)
            t[q] = 1 + rng.uniform(-0.050, 0.050)
            t[m & (((x - a - i * w) % n) < 1.1)] *= 0.90
        t[m] *= 1 + rng.uniform(-0.045, 0.045)
    u = (y % h) / h
    t *= np.where(u < 0.17, giunto, np.where(u > 0.84, luce, 1.0))
    s = F.soffio(rng, n, 40, 6) + 0.6 * F.soffio(rng, n, 9, 3)
    t *= 1 + 0.022 * (s - s.mean()) / s.std() + rng.uniform(-0.03, 0.03, (n, n))
    col = np.ones((n, n, 3)) * np.array(F.kit.COLORS[nome])
    r = np.clip((F.soffio(rng, n, 3, 1.5) - 1.1) / 1.2, 0, 1)[..., None] * 0.30          # sbiancature
    return salva(nome, np.clip(col * t[..., None] * (1 - r) + np.array((0.80, 0.68, 0.58)) * r, 0, 1), F.FILE)


def texture():
    return {MT: mattoni(MT, 41, 0.62, 1.10), MC: mattoni(MC, 40, 0.83, 1.05), MR: mattoni(MR, 42, 0.80, 1.05),
            PI: conci(PI, 43, 6, 0.030, (((0.780, 0.708, 0.598), 0.05), ((0.825, 0.768, 0.672), 0.06)), 0.0, 0.92, 256, (90, 140)),
            PG: intonaco(PG, 44, (((0.600, 0.570, 0.515), 0.26, 0.55), ((0.790, 0.760, 0.700), 0.36, 0.65), ((0.520, 0.495, 0.450), 0.14, 0.55)), (((0.360, 0.345, 0.315), 1.35, 0.45),), 256, 0.030),
            PA: intonaco(PA, 45, (((0.680, 0.615, 0.515), 0.28, 0.50), ((0.835, 0.780, 0.685), 0.32, 0.60)), (((0.430, 0.395, 0.340), 1.30, 0.40),), 256, 0.022),
            SC: intonaco(SC, 46, (((0.215, 0.205, 0.190), 0.36, 0.70), ((0.500, 0.470, 0.420), 0.30, 0.70)), (), 128, 0.040),
            ZO: conci(ZO, 47, 4, 0.050, (((0.650, 0.585, 0.485), 0.18), ((0.775, 0.715, 0.610), 0.18)), 0.001, 0.86, 128, (30, 52)),
            OR: intonaco(OR, 48, (((0.690, 0.615, 0.500), 0.26, 0.50), ((0.835, 0.780, 0.680), 0.26, 0.60)), (), 128, 0.026),
            IN: intonaco(IN, 49, (((0.540, 0.520, 0.505), 0.36, 0.65), ((0.720, 0.690, 0.650), 0.30, 0.60)), (((0.420, 0.405, 0.390), 1.00, 0.40),), 256, 0.020),
            MA: intonaco(MA, 50, (((0.715, 0.712, 0.705), 0.36, 0.55), ((0.865, 0.855, 0.838), 0.30, 0.50)), (((0.600, 0.600, 0.605), 1.40, 0.35),), 128, 0.014),
            PV: F.legno(PV, 51), GR: intonaco(GR, 52, (((0.660, 0.580, 0.460), 0.34, 0.55), ((0.835, 0.775, 0.665), 0.30, 0.50)), (), 128, 0.026),
            BR: intonaco(BR, 53, (((0.150, 0.165, 0.150), 0.36, 0.60), ((0.270, 0.340, 0.295), 0.26, 0.60)), (), 128, 0.030),
            TE: intonaco(TE, 54, (((0.660, 0.645, 0.608), 0.34, 0.55), ((0.850, 0.838, 0.805), 0.30, 0.55)), (), 128)}


def _tieni(x, d, z):
    """vani di porta, rosoni e finestre, cella campanaria e calvario: si vedono solo di sbieco."""
    return -0.62 < d < 0.05 and (abs(x) < 0.95 and (-0.1 < z < 4.1 or 9.2 < z < 12.6) or abs(abs(x) - XR) < 0.85 and 4.0 < z < 5.7) or x < -10.3 and (9.3 < z < 11.5 or 15.4 < z < 20.1) or x < TX0 + 0.1 and z < 5.2


if __name__ == "__main__":
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    F.costruisci([muri, trabeazioni, capitelli, rosoni, portale, finestra, frontone, volute, campanile, calvario, dietro], masse, (MT, MC, MR, PI, PG, PA, SC, ZO, OR, IN, MA, PV, BU, GR, FE, BR, TE, GI), (), texture,
                 F.occhi(15.5, 21.5, -35.0, 20.0, altri=[(x, d, z) for x in (-22.0, -19.0, -17.5, -14.0) for d in (-8.0, -4.0, -1.0, 3.0, 7.0) for z in (1.6, 6.0, 13.0, 19.0, 25.0)] + [(x, d, 1.6) for x in (-2.5, 0.0, 2.5) for d in (1.2, 2.2)]), _tieni,
                 {BU: r(0.08, 0.0), FE: r(0.12, 0.01), QU: r(0.05), GI: r(0.08)})
