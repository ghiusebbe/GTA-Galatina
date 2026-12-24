"""
Basilica di Santa Maria ad Nives (chiesa madre) a Copertino: navata medievale col tetto a capanna e gli archetti in salita sulla facciata, contrafforti e
finestre mistilinee sul fianco, la "porta dei leoni" col rosone, il portale di bronzo e il campanile tardorinascimentale di Giovanni Maria Tarantino.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/copertino_basilica.blend --python Modelli/copertino_basilica.py [-- bozza]
    blender -b Modelli/copertino_basilica.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme sulla pianta vera (Tools/sorgenti/copertino_basilica/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Il "davanti" del modello è il fianco nord, quello sul sagrato: x dall'asse della porta dei leoni (a destra = ponente), d verso la piazza, z = 0 sul sagrato.
La facciata vera guarda a ponente: si lavora con faccia(), dove s corre dallo spigolo nord verso sud.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido  # noqa: E402

ID = "copertino_basilica"
P_ = "coba_"
IN, PL, TO, TS, RI, MU, GU, TE, OC, LE, BR, VE, BU, FE, PV, FO, BA, RA, CO, OM = (P_ + n for n in (
    "intonaco", "leccese", "tufo", "grigio", "rilievi", "muschio", "guaina", "coppi", "ocra", "porta", "bronzo", "vetro", "buio", "ferro", "chianche", "foglie", "vasi", "campana", "contrafforti", "ombra"))
kit.COLORS.update({
    IN: (0.840, 0.755, 0.615), PL: (0.710, 0.625, 0.480), TO: (0.620, 0.520, 0.390), TS: (0.565, 0.512, 0.415), RI: (0.625, 0.555, 0.435), MU: (0.415, 0.375, 0.250), CO: (0.590, 0.545, 0.450), OM: (0.370, 0.305, 0.220), GU: (0.625, 0.600, 0.540),
    TE: (0.660, 0.555, 0.425), OC: (0.745, 0.625, 0.430), LE: (0.085, 0.120, 0.105), BR: (0.185, 0.182, 0.172), VE: (0.215, 0.215, 0.130), BU: (0.060, 0.050, 0.042), FE: (0.170, 0.160, 0.150),
    PV: (0.620, 0.565, 0.460), FO: (0.270, 0.360, 0.160), BA: (0.110, 0.105, 0.100), RA: (0.230, 0.330, 0.290)})
kit.TILE.update({IN: 6.0, PL: 2.5, TO: 2.4, TS: 2.4, RI: 1.5, MU: 2.0, GU: 5.0, TE: 3.0, OC: 3.0, LE: 1.2, BR: 1.0, VE: 1.0, BU: 1.0, FE: 1.0, PV: 3.0, FO: 0.8, BA: 1.0, RA: 1.0, CO: 2.5, OM: 1.5})

A, B_ = (-10.0, -2.5), (10.0, -2.5)                        # il punto del luogo sta 2,5 m dietro il filo del fianco nord
ALTO, SUOLO = 1.03, 0.45                                   # le quote delle foto sono un po' basse rispetto alla carta tecnica; il sagrato è tre gradini sopra la via
XO, XC = 13.50, -9.60                                      # facciata a ponente e cappella accanto al campanile
YN0, YN1, XE = -6.70, -17.10, -18.60                       # navata: muro nord, muro sud, fondo
YM, YS = (YN0 + YN1) / 2, -21.40
ZA, ZG, ZK = 8.42, 14.95, 18.25                            # cornice delle navatelle, gronda, colmo
TX, TD, TH = -21.60, -0.15, 3.95                           # campanile: centro e mezzo lato
caso = random.Random(1588)


def cerchio(x, z, r, n=24, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * math.pi * i / n), z + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def giro(x, z, r, a0, a1, n):
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def tondo(x, w, z0, zs, n=12):
    """vano ad arco: base z0, imposta zs, mezza luce w."""
    return [(x - w, z0), (x + w, z0)] + giro(x, zs, w, 0, 180, n)


class faccia:
    """with faccia(x, d, tx, td): sposta il piano di lavoro nel punto (x, d) della pianta, con le ascisse lungo (tx, td)."""

    def __init__(self, x, d, tx, td):
        self.a = (x, d, tx, td)

    def __enter__(self):
        self.prima = kit.frame[:]
        cx, cy, ux, uy, nx, ny = self.prima
        x, d, tx, td = self.a
        kit.frame[:] = [cx + x * ux + d * nx, cy + x * uy + d * ny, tx * ux + td * nx, tx * uy + td * ny, -td * ux + tx * nx, -td * uy + tx * ny]

    def __exit__(self, *_):
        kit.frame[:] = self.prima


ponente = lambda x=XO: faccia(x, 0.0, 0.0, -1.0)           # s da nord a sud, d verso la via


def _ovolo(v, f, p, d, sporge):
    """uno: guscio a U (due file di punti) e uovo dentro; p(a, b) porta le misure relative (b da 0 = punta a 1 = piatto) sul muro."""
    o = len(v)
    giro_ = [(-0.46, 1.0), (-0.44, 0.45), (-0.24, 0.10), (0.0, 0.0), (0.24, 0.10), (0.44, 0.45), (0.46, 1.0)]
    for a, b in giro_:
        v += [kit.P(*p(a, b), d), kit.P(*p(a * 0.93, b + 0.04 * (1 - b)), d + sporge), kit.P(*p(a * 0.70, b + 0.20 * (1 - b)), d + 0.15 * sporge)]
    for i in range(6):
        k, q = o + 3 * i, o + 3 * i + 3
        f += [[k, q, q + 1, k + 1], [k + 1, q + 1, q + 2, k + 2]]
    o = len(v)
    v += [kit.P(*p(a, b), d + 0.1 * sporge) for a, b in ((-0.27, 1.0), (-0.25, 0.55), (0.0, 0.24), (0.25, 0.55), (0.27, 1.0))] + [kit.P(*p(0, 0.66), d + 1.15 * sporge), kit.P(*p(0, 1.0), d + 0.9 * sporge)]
    f += [[o, o + 1, o + 5, o + 6], [o + 1, o + 2, o + 5], [o + 2, o + 3, o + 5], [o + 3, o + 4, o + 6, o + 5]]


def ovoli(mat, x0, x1, z0, z1, d, passo, sporge):
    """fila di ovoli (ovolo e dardo) su un fondo scuro, con la punta in basso."""
    n = max(1, round((x1 - x0) / passo))
    w, v, f = (x1 - x0) / n, [], []
    for i in range(n):
        _ovolo(v, f, lambda a, b, c=x0 + w * (i + 0.5): (c + a * w, z0 + b * (z1 - z0)), d, sporge)
    kit.add(mat, v, f)
    box(OM, x0, x1, z0 + 0.02, z1, d - 0.05, d + 0.004)


def foglie(mat, punti, w, lungo, d, sporge):
    """foglioline a cinque facce: punti = [(x, z, angolo in cui guarda la punta)], larghe w."""
    v, f = [], []
    for x, z, a in punti:
        o, c, s = len(v), math.cos(a), math.sin(a)
        for u, t, e in ((0, -0.5, 0), (0, 0.5, 0), (0.62, 0.46, 0), (1.0, 0.0, 0.25), (0.62, -0.46, 0), (0.55, 0.0, 1.0)):
            v.append(kit.P(x + u * lungo * c - t * w * s, z + u * lungo * s + t * w * c, d + e * sporge))
        f += [[o + k, o + (k + 1) % 5, o + 5] for k in range(5)]
    kit.add(mat, v, f)


def raggiera(mat, x, z, r, n, lungo, d, sporge, a0=0.0, a1=2 * math.pi):
    """giro di foglie con la punta in fuori."""
    giro_ = abs(a1 - a0 - 2 * math.pi) < 1e-6
    q = [a0 + (a1 - a0) * i / (n if giro_ else n - 1) for i in range(n)]
    foglie(mat, [(x + r * math.cos(a), z + r * math.sin(a), a) for a in q], 0.94 * r * (a1 - a0) / (n if giro_ else n - 1), lungo, d, sporge)


def fila_foglie(mat, x, z0, z1, w, d, sporge, passo=0.15):
    n = round((z1 - z0) / passo)
    foglie(mat, [(x, z0 + (z1 - z0) * i / n, math.pi / 2) for i in range(n)], w, passo * 1.25, d, sporge)


def denti(mat, x0, x1, z0, z1, d0, d1, passo, pieno=0.55):
    n = max(1, round((x1 - x0) / passo))
    w, v, f = (x1 - x0) / n, [], []
    for i in range(n):                                     # quattro facce: davanti, sotto e i due fianchi
        a, b, o = x0 + w * (i + 0.5 - pieno / 2), x0 + w * (i + 0.5 + pieno / 2), len(v)
        v += [kit.P(x, z, d) for d in (d0, d1) for x, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
        f += [[o + 4, o + 5, o + 6, o + 7], [o, o + 1, o + 5, o + 4], [o + 1, o + 2, o + 6, o + 5], [o + 3, o, o + 4, o + 7], [o + 3, o + 2, o + 1, o], [o + 2, o + 3, o + 7, o + 6]]
    kit.add(mat, v, f)


def quadro(mat, x0, x1, z0, z1, d, largo, sporge, passo):
    """cornice quadrata a ovoli, con le punte verso l'interno e il listello fuori."""
    v, f = [], []
    n, m = max(1, round((x1 - x0) / passo)), max(1, round((z1 - z0 - 2 * largo) / passo))
    w, h = (x1 - x0) / n, (z1 - z0 - 2 * largo) / m
    for i in range(n):
        c = x0 + w * (i + 0.5)
        _ovolo(v, f, lambda a, b: (c + a * w, z1 - largo + b * largo), d, sporge)
        _ovolo(v, f, lambda a, b: (c - a * w, z0 + largo - b * largo), d, sporge)
    for i in range(m):
        c = z0 + largo + h * (i + 0.5)
        _ovolo(v, f, lambda a, b: (x0 + largo - b * largo, c + a * h), d, sporge)
        _ovolo(v, f, lambda a, b: (x1 - largo + b * largo, c - a * h), d, sporge)
    kit.add(mat, v, f)
    anello(OM, rett(x0 + largo, x1 - largo, z0 + largo, z1 - largo), rett(x0, x1, z0, z1), [(0.03, d - 0.05), (0.03, d + 0.004), (1, d + 0.004), (1, d - 0.05)])
    anello(mat, rett(x0, x1, z0, z1), rett(x0 - 0.05, x1 + 0.05, z0 - 0.05, z1 + 0.05), [(0, d - 0.05), (0, d + sporge * 0.8), (1, d + sporge * 0.6), (1, d - 0.05)])


def campana(x, w0, w1, z0, z1, punta=False):
    """finestra mistilinea: stretta in alto con l'arco ribassato, larga e tonda in basso."""
    h = z1 - z0
    m = [(0.0, 1.0), (0.42 * w0, 0.985), (0.80 * w0, 0.95), (w0, 0.90), (w0, 0.80), (w0 * 1.04, 0.58), (w0 + 0.45 * (w1 - w0), 0.42), (w0 + 0.88 * (w1 - w0), 0.26), (w1, 0.15), (w1 * 0.97, 0.07), (w1 * 0.82, 0.0)]
    if punta:                                              # sulla navata finiscono a punta, a fiamma
        m[:5] = [(0.0, 1.0), (0.10 * w0, 0.965), (0.45 * w0, 0.915), (0.82 * w0, 0.84), (w0, 0.74), (w0 * 0.98, 0.66)]
    q = [(a, z0 + b * h) for a, b in m]
    return [(x - a, z) for a, z in q[::-1]] + [(x + a, z) for a, z in q[1:]]


def grata(x, w0, w1, z0, z1, d, nx, nz):
    """vetro scuro e inferriata dentro una campana."""
    prisma(VE, campana(x, w0, w1, z0, z1), d - 0.04, d)
    largo = lambda z: np.interp((z - z0) / (z1 - z0), (0, 0.07, 0.15, 0.26, 0.42, 0.58, 0.80, 0.90, 1.0), (0.82 * w1, 0.97 * w1, w1, w0 + 0.88 * (w1 - w0), w0 + 0.45 * (w1 - w0), 1.04 * w0, w0, w0, 0.2 * w0))
    for i in range(1, nz):
        z = z0 + (z1 - z0) * i / nz
        box(FE, x - largo(z), x + largo(z), z - 0.02, z + 0.02, d, d + 0.03)
    for i in range(1, nx):
        c = -w1 + 2 * w1 * i / nx
        alto = max((z for z in np.linspace(z0, z1, 40) if largo(z) > abs(c)), default=z0)
        box(FE, x + c - 0.018, x + c + 0.018, z0 + 0.02, alto, d, d + 0.03)


# ---- corpo della chiesa ---------------------------------------------------------------------------------------------------
CORNICE_BASSA = [(0.0, 7.50), (0.05, 7.54), (0.10, 7.60), (0.12, 7.68), (0.0, 7.72)]
CORNICE_ALTA = [(0.0, 8.05), (0.05, 8.08), (0.10, 8.16), (0.20, 8.24), (0.27, 8.30), (0.28, ZA), (0.0, ZA + 0.03)]
CONTRAFFORTI = [-10.92, -6.42, -1.82, 2.96, 7.55, 12.22]
FINESTRE = [(CONTRAFFORTI[i] + CONTRAFFORTI[i + 1]) / 2 for i in range(5)] + [-14.75]


def navatella_nord():
    fori = [(rett(-0.90, 0.90, 0.05, 3.85), None), (cerchio(0, 6.06, 0.58, 24), None)] + [(rett(s * 2.02 - 0.44, s * 2.02 + 0.44, 1.62, 3.60), -0.28) for s in (-1, 1)]
    solido(IN, rett(XC, XO, -0.2, ZA), fori, -0.70, 0.0)
    box(IN, XC, -3.05, -0.2, 0.42, -0.1, 0.05)
    box(IN, 3.05, XO + 0.05, -0.2, 0.42, -0.1, 0.05)
    pl = [(XC, 0.0), (XO, 0.0), (XO, YN0)]
    corsa(PL, pl, CORNICE_BASSA, -0.2)
    corsa(CO, pl, CORNICE_ALTA, -0.3)
    for x0, x1, z0, z1 in ((7.50, 8.32, 2.92, 3.62), (10.35, 11.05, 3.22, 3.38)):
        box(PL, x0, x1, z0, z1, -0.05, 0.03)
    tube(FE, (XO - 0.10, 0.0, 0.075), (XO - 0.10, 7.50, 0.075), 0.05, seg=6)


def volta_tetto(y0, y1, s, z1):
    """la guaina sopra le navatelle: sale verso la navata e fa una gobba leggera a ogni campata."""
    ny, passo = 5, 1.15
    nx = round((XO - 0.08 - XC) / passo)
    v, f = [], []
    for i in range(nx + 1):
        x = XC + (XO - 0.08 - XC) * i / nx
        for k in range(ny + 1):
            t = k / ny
            gobba = 0.22 * math.sin(math.pi * t) * (0.5 + 0.5 * math.cos(2 * math.pi * (x - FINESTRE[0]) / 4.55))
            v.append(kit.P(x, ZA + 0.02 + (z1 - ZA) * t + gobba, y0 + (y1 - y0) * t))
    f = [[i * (ny + 1) + k, (i + 1) * (ny + 1) + k, (i + 1) * (ny + 1) + k + 1, i * (ny + 1) + k + 1] for i in range(nx) for k in range(ny)]
    n = len(v)
    v += [kit.P(XC, ZA - 0.3, y0), kit.P(XO - 0.08, ZA - 0.3, y0), kit.P(XO - 0.08, ZA - 0.3, y1), kit.P(XC, ZA - 0.3, y1)]
    q = lambda i, k: i * (ny + 1) + k
    f += [[n, n + 1, n + 2, n + 3], [q(i, 0) for i in range(nx + 1)] + [n + 1, n], [q(i, ny) for i in range(nx + 1)] + [n + 2, n + 3], [q(0, k) for k in range(ny + 1)] + [n + 3, n], [q(nx, k) for k in range(ny + 1)] + [n + 2, n + 1]]
    kit.add(GU, v, f)


def fianco_navata():
    """parete alta della navata, vista dal lato: contrafforti, archi ribassati e finestre a campana. x come sul fianco nord."""
    fori = []
    for i, c in enumerate(FINESTRE):
        w, z0, zi, zc = (1.18, 10.35, 13.75, 14.32) if i < 5 else (1.15, 10.55, 13.05, 13.70)
        fori.append(([(c - w, z0), (c + w, z0)] + [(c + w * math.cos(a), zi + (zc - zi) * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], None))
    solido(IN, rett(XE, XO, 8.0, ZG - 0.2), fori, -0.85, 0.0)
    for i, c in enumerate(FINESTRE):
        z1 = 13.42 if i < 5 else 13.25
        camp = campana(c, 0.76, 1.12, 10.62, z1 + 0.18, True)
        bordo = rett(c - 1.22, c + 1.22, 10.3, 14.4)
        solido(IN, bordo, [(camp, None)], -0.85, -0.55)
        grata(c, 0.76, 1.12, 10.62, z1 + 0.18, -0.72, 6, 7)
        wedge(PL, c - 1.18, c + 1.18, [(-0.56, 10.30), (0.06, 10.30), (0.06, 10.38), (-0.56, 10.60)][::-1])
    for c in CONTRAFFORTI:
        wedge(IN, c - 0.56, c + 0.56, [(-0.1, 8.4), (1.62, 8.4), (1.62, 13.55), (-0.1, 14.50)][::-1])
        wedge(CO, c - 0.565, c + 0.565, [(-0.05, 14.50), (1.70, 13.54), (1.70, 13.60), (-0.05, 14.56)][::-1])
        box(CO, c - 0.55, c + 0.55, 8.6, 13.52, 1.5, 1.632)
        lontana(CO, rett(c - 0.55, c + 0.55, 8.7, 13.45), 1.5, 1.66, False)
        tube(CO, (c - 0.62, 13.55, 1.64), (c + 0.62, 13.55, 1.64), 0.11, seg=7)
    wedge(PL, XE, XO + 0.05, [(-0.1, ZG - 0.42), (0.05, ZG - 0.40), (0.08, ZG - 0.28), (0.20, ZG - 0.18), (0.22, ZG - 0.05), (-0.1, ZG)][::-1])


def tetto():
    for y, s in ((YN0, 1), (YN1, -1)):
        e = 0.38
        prof = [(y + s * e, ZG - 0.08), (YM, ZK), (YM, ZK - 0.16), (y + s * e, ZG - 0.22)]
        wedge(TE, XE, XO + 0.02, prof)
        n = 46                                             # le punte dei coppi in gronda
        for i in range(n):
            x = XE + (XO - XE) * (i + 0.5) / n
            tube(TE, (x, ZG - 0.09, y + s * (e + 0.06)), (x, ZG + 0.09, y + s * (e - 0.45)), 0.115, 0.10, seg=5)
    tube(TE, (XE, ZK + 0.02, YM), (XO, ZK + 0.02, YM), 0.13, seg=6)
    prisma_x(IN, [(YN0, 8.0), (YN0, ZG - 0.2), (YM, ZK - 0.15), (YN1, ZG - 0.2), (YN1, 8.0)], XE, XE + 0.4)


def prisma_x(mat, pts, x0, x1):
    """poligono (d, z) tirato lungo x."""
    wedge(mat, x0, x1, pts)


def facciata():
    """ponente: corpo centrale a capanna, le due testate basse delle navatelle, due portali."""
    c, a, b = -YM, -YN0, -YN1
    with ponente():                                        # testate basse
        solido(IN, rett(0.0, a + 0.1, -0.2, ZA), [(cerchio(3.55, 6.05, 0.92, 28), -0.42)], -0.70, 0.0)
        solido(IN, rett(b - 0.1, -YS, -0.2, ZA), [(cerchio(19.55, 6.75, 0.72, 24), -0.42), (rett(18.80, 20.30, 0.05, 3.55), None)], -0.70, 0.0)
        for x, z, r in ((3.55, 6.05, 0.92), (19.55, 6.75, 0.72)):
            rosa_cieca(x, z, r)
        corsa(PL, [(b, 0.0), (-YS, 0.0)], CORNICE_BASSA, -0.2)
        corsa(CO, [(b, 0.0), (-YS, 0.0)], CORNICE_ALTA, -0.3)
        box(IN, -0.05, a, -0.2, 0.42, -0.1, 0.05)
        box(IN, b, 18.4, -0.2, 0.42, -0.1, 0.05)
        for s, p in ((1, a), (-1, b)):                     # ala che scende e pilastrino coi resti di cornice
            q = lambda u, v: (p - s * u, v)
            pts = [q(-0.1, ZA - 0.1), q(2.75, ZA - 0.1), q(2.55, 8.75), q(1.15, 9.95), q(0.95, 10.15), q(-0.1, 10.2)]
            solido(IN, pts, [], -0.55, -0.02)
            prisma(CO, [q(2.85, ZA + 0.05), q(2.95, ZA + 0.18), q(1.20, 10.10), q(1.02, 9.88)], -0.64, 0.03)      # lastrone inclinato, col rotolo in cima
            tube(CO, (p - s * 1.10, 10.02, -0.66), (p - s * 1.10, 10.02, 0.05), 0.17, seg=8)
            box(IN, min(p, p - s * 1.05), max(p, p - s * 1.05), 9.6, 10.55, -1.0, 0.10)
            corsa(CO, [(min(p, p - s * 1.05), -1.0), (min(p, p - s * 1.05), 0.12), (max(p, p - s * 1.05), 0.12), (max(p, p - s * 1.05), -1.0)],
                  [(0.0, 10.50), (0.06, 10.55), (0.08, 10.65), (0.20, 10.78), (0.28, 10.84), (0.28, 10.95), (0.05, 11.02)], -0.4)
        portale_sud(19.55)
    with ponente(XO + 0.16):                               # corpo centrale, 16 cm più in fuori
        bordo = [(a, -0.2), (b, -0.2), (b, ZG - 0.1), (c, ZK - 0.12), (a, ZG - 0.1)]
        solido(IN, bordo, [(rett(c - 1.12, c + 1.12, 0.05, 4.25), None), (tondo(c, 0.92, 9.95, 13.45), -0.55), (cerchio(c, 16.35, 0.42, 18), -0.35)], -0.70, 0.0)
        prisma(BU, cerchio(c, 16.35, 0.43, 16), -0.38, -0.30)
        for x0, x1 in ((a - 0.02, c - 1.95), (c + 1.95, b + 0.02)):    # zoccolo alto con la modanatura
            box(IN, x0, x1, -0.2, 2.20, -0.1, 0.12)
            wedge(PL, x0, x1, [(-0.05, 2.12), (0.14, 2.12), (0.23, 2.17), (0.26, 2.26), (0.23, 2.35), (0.14, 2.40), (-0.05, 2.40)][::-1])
        pr = [(0.0, ZG - 0.40), (0.05, ZG - 0.38), (0.09, ZG - 0.28), (0.20, ZG - 0.18), (0.22, ZG - 0.08), (0.0, ZG - 0.02)]
        corsa(PL, [(a, -0.4), (a, 0.0), (b, 0.0), (b, -0.4)], pr, -0.2)      # chiude il timpano in basso
        rake = [(0.0, 0.0), (0.05, 0.03), (0.09, 0.14), (0.20, 0.22), (0.24, 0.24), (0.36, 0.24), (0.38, 0.10)]
        sagoma(PL, [(a - 0.25, ZG - 0.24), (c, ZK - 0.30), (b + 0.25, ZG - 0.24)], [(h, e) for h, e in rake], 0.0, -0.5)
        archetti(c)
        finestrone(c)
        portale_bronzo(c)
        D = scultura.figure()
        posa(RI, scultura.leggera("stemma", 420) if "stemma" in scultura._SCULTURE else D["stemma"], c, 7.75, 0.02, 0.95)
        for x, z, k in ((a + 0.15, ZG, 1.0),):             # pinnacolo sullo spigolo
            box(CO, x - 0.26, x + 0.26, z - 0.1, z + 0.22, -0.62, -0.10)
            lathe(CO, x, -0.36, z + 0.2, [(0, 0.30), (0.08, 0.30), (0.10, 0.20), (1.05, 0.10), (1.08, 0.15), (1.14, 0.15), (1.17, 0.08), (1.30, 0.13), (1.42, 0.12), (1.52, 0.03)], k, 8)
        tube(FE, (c, ZK, -0.3), (c, ZK + 1.35, -0.3), 0.028, seg=5)
        tube(FE, (c - 0.28, ZK + 0.95, -0.3), (c + 0.28, ZK + 0.95, -0.3), 0.024, seg=5)
        kit.ball(FE, c, ZK + 0.35, -0.3, 0.07, 6)


def rosa_cieca(x, z, r):
    """oculo murato, con la strombatura a cerchi."""
    n = 28
    anello(PL, cerchio(x, z, r * 0.55, n), cerchio(x, z, r + 0.09, n), [(0, -0.45), (0, -0.34), (0.16, -0.32), (0.18, -0.26), (0.40, -0.22), (0.42, -0.15), (0.64, -0.10), (0.66, -0.03), (0.86, 0.0), (0.88, 0.035), (1, 0.03), (1, -0.05)])
    prisma(IN, cerchio(x, z, r * 0.57, n), -0.44, -0.38)


def archetti(c):
    """due lesene larghe ai lati, chiuse in alto dagli archetti medievali che salgono verso la finestra: il resto della prima capanna."""
    for s in (-1, 1):
        q = lambda u, z: (c + s * u, z)
        prisma(IN, [q(5.18, 2.3), q(2.62, 2.3), q(2.62, 10.86), q(5.18, 9.02)], -0.05, 0.06)
        n, pa, pb = 9, (c + s * 5.05, 9.16), (c + s * 2.72, 10.84)
        for i in range(n):
            t = i / (n - 1)
            x, z = pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t
            wedge(PL, x - 0.055, x + 0.055, [(-0.05, z + 0.26), (0.115, z + 0.26), (0.115, z + 0.16), (0.07, z), (-0.05, z)][::-1])
            prisma(BU, [(x + 0.055, z + 0.03), (x + 0.085, z + 0.03), (x + 0.085, z + 0.24), (x + 0.055, z + 0.24)], -0.05, 0.064)
            if i < n - 1:
                xm, zm = x + (pb[0] - pa[0]) / (n - 1) / 2, z + 0.26 + (pb[1] - pa[1]) / (n - 1) / 2
                scultura.arco(PL, xm, zm, 0.17, 0.15, 0.05, -0.03, 0.09, 8)


def finestrone(c):
    w, z0, zs = 0.82, 10.0, 13.45
    vano = tondo(c, w, z0, zs, 14)
    fuori = [(c - w - 0.30, z0), (c + w + 0.30, z0)] + giro(c, zs, w + 0.30, 0, 180, 14)
    anello(PL, vano, fuori, [(0, -0.35), (0, 0.03), (0.15, 0.06), (0.5, 0.03), (0.8, 0.09), (1, 0.09), (1, -0.05)])
    for s in (-1, 1):                                      # fregio a fogliette sugli stipiti e mensole
        fila_foglie(RI, c + s * (w + 0.15), z0 + 0.05, zs, 0.16, 0.04, 0.05, 0.19)
        box(PL, min(c + s * (w + 0.30), c + s * (w + 0.55)), max(c + s * (w + 0.30), c + s * (w + 0.55)), z0 + 0.1, 13.6, -0.05, 0.045)
        wedge(PL, c + s * (w + 0.22) - 0.17, c + s * (w + 0.22) + 0.17, [(-0.05, 9.82), (0.22, 9.82), (0.20, 9.62), (0.10, 9.45), (0.12, 9.32), (0.05, 9.22), (-0.05, 9.22)][::-1])
        kit.ball(RI, c + s * (w + 0.42), 13.72, 0.10, 0.13, 6)
    corsa(PL, [(c - w - 0.5, 0.0), (c + w + 0.5, 0.0)], [(0.02, 9.80), (0.10, 9.84), (0.18, 9.92), (0.18, 10.0), (0.02, 10.03)], -0.4)
    linea = [(c - w - 0.85, 14.02), (c - w - 0.18, 14.02)] + giro(c, 14.0, 0.95, 172, 8, 12)[1:-1] + [(c + w + 0.18, 14.02), (c + w + 0.85, 14.02)]
    linea = [(x, 13.98 + 0.55 * max(0.0, 1 - ((x - c) / 0.95) ** 2) ** 0.6 if abs(x - c) < 0.95 else 13.98) for x, _ in linea]
    sagoma(PL, linea, [(0.0, 0.05), (0.06, 0.10), (0.10, 0.20), (0.18, 0.30), (0.24, 0.38), (0.31, 0.38), (0.34, 0.05)], 0.0, -0.1)
    prisma(IN, tondo(c, w + 0.02, z0 - 0.02, zs, 14), -0.60, -0.42)      # murata


def portale_bronzo(c):
    """portale maggiore del 1707-1710 col portone di bronzo del 1985."""
    w, z0, zt = 1.05, 0.10, 4.15
    box(BU, c - w - 0.1, c + w + 0.1, 0.0, zt + 0.1, -0.60, -0.50)
    for s in (-1, 1):
        x0, x1 = sorted((c + s * 0.008, c + s * w))
        box(BR, x0, x1, z0, zt, -0.50, -0.44)
        q = lambda a, h: (c + s * a, h)
        ped = [("u", (0, 0.80, 0.02), (0.11, 0.13, 0.07)), ("u", (0, 0.50, 0.0), (0.17, 0.26, 0.06)), ("c", (-0.04, 0.30, 0.0), (-0.07, 0.0, 0.0), 0.08, 0.06), ("c", (0.05, 0.30, 0.0), (0.09, 0.0, 0.01), 0.08, 0.06), ("c", (0.13, 0.62, 0.02), (0.27, 0.45, 0.05), 0.05, 0.04)]
        figura = scolpisci("coba_figura", ped, 0.022, 150, 1)
        for a, h, k, v in ((0.18, 0.42, 1.0, 1), (0.50, 0.40, 1.08, -1), (0.80, 0.45, 1.0, 1), (0.34, 1.02, 0.95, 1), (0.68, 1.05, 0.98, -1), (0.92, 1.30, 0.8, 1), (0.22, 1.60, 0.85, -1), (0.58, 1.72, 0.9, 1), (0.40, 2.55, 0.95, 1), (0.72, 2.50, 0.85, -1), (0.62, 3.25, 0.75, 1), (0.30, 3.20, 0.7, -1), (0.20, 2.45, 0.8, -1), (0.85, 3.10, 0.75, -1), (0.50, 1.95, 0.8, -1), (0.12, 3.30, 0.6, 1)):
            posa(BR, figura, *q(a, h), -0.44, k, v * s, giro=caso.uniform(-0.25, 0.25))
        for k in range(14):                                # panneggi e nuvole
            a = 0.12 + 0.80 * caso.random()
            h = 1.9 + 1.9 * caso.random()
            tube(BR, (*q(a, h), -0.43), (*q(min(0.98, a + 0.30), h + 0.35 * caso.uniform(-1, 1)), -0.42), 0.075, 0.03, seg=5)
        anello(BR, rett(x0 + 0.06, x1 - 0.06, 0.38, zt - 0.06), rett(x0 + 0.01, x1 - 0.01, 0.33, zt - 0.01), [(0, -0.45), (0, -0.40), (1, -0.40), (1, -0.45)])
        xa, xb = c + s * w, c + s * (w + 0.20)
        box(PL, min(xa, xb), max(xa, xb), 0.0, zt + 0.20, -0.55, 0.06)
        fila_foglie(RI, c + s * (w + 0.10), 0.55, 4.1, 0.15, 0.06, 0.05, 0.15)
        xa, xb = sorted((c + s * (w + 0.20), c + s * (w + 0.75)))
        box(PL, xa, xb, 0.0, 0.42, -0.05, 0.26)
        wedge(PL, xa, xb, [(-0.05, 0.42), (0.26, 0.42), (0.20, 0.52), (0.22, 0.58), (0.16, 0.66), (-0.05, 0.66)][::-1])
        box(PL, xa + 0.03, xb - 0.03, 0.66, 3.75, -0.05, 0.14)
        tralci(xa + 0.10, xb - 0.10, 0.80, 3.65, 0.14)
        capitello((xa + xb) / 2, 3.75, 0.02, 0.27, 0.52, 0.20)
    box(PL, c - w - 0.02, c + w + 0.02, zt, zt + 0.22, -0.55, 0.06)
    ovoli(RI, c - w - 0.1, c + w + 0.1, zt + 0.05, zt + 0.19, 0.06, 0.13, 0.05)
    box(PL, c - w - 0.80, c + w + 0.80, 4.27, 4.62, -0.05, 0.20)
    denti(PL, c - w - 0.80, c + w + 0.80, 4.62, 4.72, 0.1, 0.27, 0.12)
    r = 0.88
    fronte = [(c - w - 0.78, 4.70), (c + w + 0.78, 4.70), (c + w + 0.78, 5.32), (c + r + 0.12, 5.32)] + giro(c, 5.30, r + 0.1, 12, 168, 12) + [(c - r - 0.12, 5.32), (c - w - 0.78, 5.32)]
    solido(PL, fronte, [], -0.05, 0.16)
    linea = [(c - w - 0.78, 5.30), (c - r - 0.10, 5.30)] + giro(c, 5.30, r + 0.10, 165, 15, 14) + [(c + r + 0.10, 5.30), (c + w + 0.78, 5.30)]
    sagoma(PL, linea, [(0.0, 0.16), (0.04, 0.22), (0.12, 0.22), (0.14, 0.34), (0.22, 0.40), (0.24, 0.50), (0.32, 0.54), (0.34, 0.20)], 0.0, -0.05)
    for i in range(18):                                    # dentelli sotto la cornice curva
        a = math.radians(12 + 156 * i / 17)
        x, z = c + (r + 0.155) * math.cos(a), 5.30 + (r + 0.155) * math.sin(a)
        prisma(PL, [(x + 0.035 * u, z + 0.035 * v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.1, 0.30)
    for s in (-1, 1):
        a, b = sorted((c + s * (r + 0.15), c + s * (w + 0.80)))
        denti(PL, a, b, 5.33, 5.42, 0.1, 0.30, 0.12)
        e = c + s * (w + 0.78)
        box(PL, min(e, e + s * 0.34), max(e, e + s * 0.34), 5.52, 5.63, -0.05, 0.54)
        box(PL, min(e, e + s * 0.18), max(e, e + s * 0.18), 5.42, 5.52, -0.05, 0.38)
    ov = lambda q, n=22: [(c + 0.62 * q * math.cos(2 * math.pi * i / n), 5.42 + 0.40 * q * math.sin(2 * math.pi * i / n)) for i in range(n)]
    anello(RI, ov(0.88), ov(1.08), [(0, 0.12), (0, 0.18), (0.5, 0.235), (1, 0.18), (1, 0.12)])
    prisma(PL, ov(0.90), 0.1, 0.175)
    for k in range(6):                                     # le righe dell'iscrizione
        z = 5.42 + 0.24 - 0.095 * k
        l = 0.50 * math.sqrt(max(0.05, 1 - ((z - 5.42) / 0.36) ** 2))
        box(RI, c - l, c + l, z - 0.013, z + 0.013, 0.17, 0.177)
    box(PL, c - w - 0.75, c + w + 0.75, -0.2, 0.10, -0.6, 0.30)


def tralci(x0, x1, z0, z1, d):
    """candelabra di girali su una lesena: ricciolini a coppie lungo uno stelo."""
    c, w = (x0 + x1) / 2, (x1 - x0) / 2
    box(RI, c - 0.012, c + 0.012, z0, z1, d - 0.02, d + 0.02)
    n = max(2, round((z1 - z0) / max(0.34, 2.2 * w)))
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        for s in (-1, 1):
            scultura.chiocciola(RI, c + s * w * 0.52, z, w * 0.46, d - 0.02, d + 0.025, -s, 0.95, 0.34)
            foglie(RI, [(c, z - 0.16, math.pi / 2 - s * 0.75), (c + s * w * 0.55, z + w * 0.4, math.pi / 2 + s * 0.5)], 0.055, 0.13, d + 0.002, 0.025)
        prisma(RI, cerchio(c, z + 0.13, 0.045, 6), d - 0.02, d + 0.03)


def capitello(x, z, d, r, alto, spesso):
    """capitello corinzio schiacciato contro il muro: campana, due giri di foglie, volute e abaco."""
    v = []
    lathe(PL, x, d, z, [(0, r * 0.95), (0.06 * alto, r * 1.05), (0.10 * alto, r * 0.92), (0.85 * alto, r * 1.12)], 1.0, 10, squash=spesso / r)
    for giro_, (h0, h1, q) in enumerate(((0.08, 0.48, 1.12), (0.36, 0.76, 1.22))):
        for i in range(5 - giro_):
            a = math.pi * (i + 0.5 * giro_ + 0.02) / 4.05
            cx, cd = math.cos(a), math.sin(a)
            p = lambda e, h, t=0.0: (x + r * e * cx - t * cd, z + alto * h, d + spesso * e * cd + t * cx * spesso / r)
            w = r * 0.30
            v = [kit.P(*p(0.95, h0, -w)), kit.P(*p(0.95, h0, w)), kit.P(*p(q, (h0 + h1) / 2, w)), kit.P(*p(q + 0.20, h1, 0)), kit.P(*p(q, (h0 + h1) / 2, -w)), kit.P(*p(q + 0.10, (h0 + h1) / 2, 0)), kit.P(*p(q + 0.26, h1 - 0.10, 0))]
            kit.add(RI, v, [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [2, 6, 3], [3, 6, 4]])
    for s in (-1, 1):
        scultura.chiocciola(RI, x + s * r * 1.12, z + 0.80 * alto, 0.17 * alto, d + spesso * 0.55, d + spesso * 1.22, s, 1.2, 0.34)
    e = 1.36 * r
    lastra(PL, [(x - e, d - 0.05), (x + e, d - 0.05), (x + e, d + spesso * 1.35), (x + 0.35 * r, d + spesso * 1.15), (x - 0.35 * r, d + spesso * 1.15), (x - e, d + spesso * 1.35)], z + 0.88 * alto, z + alto)


def portale_sud(c):
    """la porta minore: due colonnine, architrave e lunetta sotto l'arco."""
    box(LE, c - 0.65, c + 0.65, 0.05, 3.45, -0.55, -0.48)
    box(PL, c - 0.004, c + 0.004, 0.05, 3.45, -0.48, -0.47)
    anello(PL, rett(c - 0.65, c + 0.65, 0.02, 3.45), rett(c - 0.88, c + 0.88, 0.0, 3.68), [(0, -0.5), (0, 0.04), (0.4, 0.07), (0.6, 0.04), (1, 0.08), (1, -0.05)])
    for s in (-1, 1):
        x = c + s * 1.10
        box(PL, x - 0.24, x + 0.24, -0.1, 1.05, -0.05, 0.42)
        box(PL, x - 0.28, x + 0.28, 1.05, 1.17, -0.05, 0.46)
        lathe(PL, x, 0.20, 1.17, [(0, 0.19), (0.08, 0.19), (0.13, 0.145), (1.1, 0.145), (2.15, 0.125)], 1.0, 12)
        capitello(x, 3.32, 0.20, 0.15, 0.36, 0.15)
    box(PL, c - 1.34, c + 1.34, 3.68, 4.05, -0.05, 0.36)
    corsa(PL, [(c - 1.34, -0.05), (c - 1.34, 0.36), (c + 1.34, 0.36), (c + 1.34, -0.05)], [(0.0, 4.02), (0.05, 4.08), (0.10, 4.16), (0.20, 4.24), (0.22, 4.34), (0.0, 4.38)], -0.3)
    scultura.arco(PL, c, 4.36, 1.02, 1.12, 0.22, -0.05, 0.20, 16)
    prisma(IN, kit.arc_pts(c, 4.36, 0.86, 0.94, 0, math.pi, 14), -0.05, 0.015)


# ---- porta dei leoni ------------------------------------------------------------------------------------------------------
def leone():
    q = [("u", (0, 0.42, -0.30), (0.20, 0.24, 0.24)), ("c", (0, 0.46, -0.28), (0, 0.62, 0.10), 0.19, 0.19), ("u", (0, 0.66, 0.16), (0.20, 0.26, 0.19)), ("u", (0, 0.90, 0.20), (0.185, 0.21, 0.18)), ("u", (0, 0.90, 0.35), (0.10, 0.10, 0.10)), ("u", (0, 0.85, 0.42), (0.065, 0.055, 0.06)),
         ("b", (0, 0.035, 0.0), (0.24, 0.035, 0.52))]
    for l in (-1, 1):
        q += [("c", (l * 0.13, 0.55, 0.20), (l * 0.14, 0.10, 0.27), 0.085, 0.065), ("u", (l * 0.14, 0.08, 0.32), (0.07, 0.05, 0.10)), ("u", (l * 0.18, 0.28, -0.24), (0.09, 0.20, 0.20)), ("u", (l * 0.19, 0.08, -0.06), (0.07, 0.05, 0.13)),
              ("u", (l * 0.12, 1.05, 0.18), (0.045, 0.05, 0.03))]
    q += scultura._squame(0, 0.80, 0.16, 0.205, 0.28, 0.19, 5, 8, 0.040)
    q += [("u", (0.0, 0.30, 0.40), (0.09, 0.19, 0.085)), ("u", (0.0, 0.53, 0.42), (0.075, 0.075, 0.08)), ("c", (0.02, 0.25, -0.50), (0.18, 0.12, -0.46), 0.035, 0.030)]    # il piccolo fra le zampe e la coda
    return scolpisci("coba_leone", q, 0.016, 900, 1)


def madonna():
    q = [("t", (0, 0.0, 0), (0, 0.72, 0), 0.24, 0.15), ("u", (0, 0.86, 0.02), (0.18, 0.22, 0.13)), ("u", (0, 1.20, 0.04), (0.095, 0.12, 0.10)), ("u", (0, 1.24, -0.02), (0.13, 0.14, 0.11)), ("c", (-0.15, 0.95, 0.05), (-0.34, 1.12, 0.14), 0.06, 0.04), ("c", (0.14, 0.95, 0.05), (0.18, 0.74, 0.20), 0.06, 0.05),
         ("u", (0.14, 0.92, 0.20), (0.075, 0.15, 0.075)), ("u", (0.13, 1.10, 0.21), (0.06, 0.065, 0.06)), ("c", (-0.12, 1.18, -0.08), (-0.26, 0.55, -0.08), 0.07, 0.10), ("c", (0.12, 1.18, -0.08), (0.27, 0.40, -0.06), 0.07, 0.11)]
    q += [("c", (0.20 * math.cos(a), 0.03, 0.20 * math.sin(a)), (0.10 * math.cos(a), 0.75, 0.10 * math.sin(a)), 0.045, 0.02) for a in (math.pi * k / 6 for k in range(7))]
    return scolpisci("coba_madonna", q, 0.018, 900, 1)


def porta_leoni():
    # vano, portone e mostra
    box(LE, -0.80, 0.80, 0.05, 3.75, -0.55, -0.48)
    for z in np.arange(0.35, 3.7, 0.30):
        box(BU, -0.77, 0.77, z - 0.012, z + 0.012, -0.5, -0.472)
    box(BU, -0.015, 0.015, 0.1, 3.7, -0.5, -0.470)
    anello(PL, rett(-0.77, 0.77, 0.02, 3.70), rett(-1.12, 1.12, 0.0, 4.05), [(0, -0.5), (0, 0.10), (0.25, 0.13), (0.30, 0.09), (0.55, 0.12), (0.60, 0.17), (0.85, 0.20), (1, 0.20), (1, -0.05)])
    box(PL, -1.1, 1.1, -0.2, 0.08, -0.6, 0.30)
    for s in (-1, 1):
        X = lambda a, b: tuple(sorted((s * a, s * b)))
        # fondo con la nicchia a conchiglia
        n = tondo(s * 2.02, 0.37, 1.72, 3.12, 10)
        x0, x1 = X(1.10, 2.78)
        solido(PL, rett(x0, x1, 1.55, 4.10), [(n, -0.24)], -0.25, 0.10)
        prisma(OC, tondo(s * 2.02, 0.36, 1.74, 3.05, 10), -0.24, -0.225)
        anello(PL, tondo(s * 2.02, 0.37, 1.72, 3.12, 10), tondo(s * 2.02, 0.45, 1.64, 3.12, 10), [(0, 0.08), (0, 0.14), (1, 0.14), (1, 0.08)])
        for k in range(9):                                 # conchiglia
            a = math.pi * (k + 0.5) / 9
            tube(PL, (s * 2.02 + 0.05 * math.cos(a), 3.10, -0.17), (s * 2.02 + 0.35 * math.cos(a), 3.10 + 0.35 * math.sin(a), -0.02), 0.018, 0.050, seg=4)
        box(PL, *X(1.64, 2.42), 3.05, 3.10, -0.22, 0.06)
        # cartiglio ovale sopra la nicchia
        ov = lambda q, m=14: [(s * 2.02 + 0.30 * q * math.cos(2 * math.pi * i / m), 3.80 + 0.15 * q * math.sin(2 * math.pi * i / m)) for i in range(m)]
        anello(RI, ov(0.85), ov(1.15), [(0, 0.08), (0, 0.12), (0.5, 0.155), (1, 0.12), (1, 0.08)])
        for e in (-1, 1):
            scultura.chiocciola(RI, s * 2.02 + e * 0.38, 3.80, 0.075, 0.08, 0.145, e, 1.1, 0.4)
        # piedistalli
        for a, b, d in ((1.08, 1.86, 0.62), (1.80, 2.95, 0.30)):
            x0, x1 = X(a, b)
            box(PL, x0, x1, -0.2, 0.18, -0.1, d + 0.06)
            wedge(PL, x0, x1, [(-0.1, 0.18), (d + 0.06, 0.18), (d + 0.01, 0.28), (-0.1, 0.28)][::-1])
            box(PL, x0 + 0.05, x1 - 0.05, 0.2, 1.36, -0.1, d - 0.02)
            corsa(PL, [(x0 + 0.05, -0.1), (x0 + 0.05, d - 0.02), (x1 - 0.05, d - 0.02), (x1 - 0.05, -0.1)], [(0.0, 1.30), (0.03, 1.34), (0.05, 1.40), (0.12, 1.46), (0.13, 1.53), (0.04, 1.58)], -0.2)
        posa(RI, scultura.leggera("coba_figura", 150) if "coba_figura" in scultura._SCULTURE else scolpisci("coba_rilievo", [("u", (0, 0.80, 0.02), (0.10, 0.12, 0.07)), ("u", (0, 0.48, 0.0), (0.16, 0.26, 0.06)), ("c", (0, 0.3, 0), (0, 0.0, 0), 0.10, 0.09), ("c", (0.12, 0.6, 0), (0.22, 0.35, 0.02), 0.05, 0.04)], 0.02, 200, 1), s * 1.47, 0.42, 0.60, 0.85, s)
        # colonna scanalata
        x, d, r = s * 1.47, 0.36, 0.20
        lathe(PL, x, d, 1.56, [(0, 0.27), (0.09, 0.27), (0.10, 0.255), (0.17, 0.255), (0.19, 0.215), (0.25, 0.23), (0.30, r)], 1.0, 14)
        lathe(PL, x, d, 1.86, [(0, r), (0.55, r), (1.86, r * 0.87)], 1.0, 32, folds=(16, 0.075, 1e3))
        capitello(x, 3.70, d, r, 0.42, 0.21)
        # lesena d'angolo con la candelabra
        x0, x1 = X(2.48, 2.80)
        box(PL, x0, x1, 1.55, 3.72, -0.1, 0.20)
        tralci(x0 + 0.05, x1 - 0.05, 1.72, 3.62, 0.20)
        capitello((x0 + x1) / 2, 3.70, 0.06, 0.19, 0.42, 0.17)
        # leone e basamento
        L = leone()
        xl = s * 3.62
        box(CO, xl - 0.44, xl + 0.44, -0.2, 0.60, 0.02, 1.30)
        wedge(CO, xl - 0.40, xl + 0.40, [(0.0, 0.60), (1.27, 0.60), (1.20, 0.74), (0.0, 0.74)][::-1])
        posa(CO, L, xl, 0.72, 0.62, 1.12, s)
    # trabeazione che gira sopra le colonne
    pl = [(-2.80, 0.0), (-2.80, 0.22), (-1.74, 0.22), (-1.74, 0.58), (-1.20, 0.58), (-1.20, 0.22), (1.20, 0.22), (1.20, 0.58), (1.74, 0.58), (1.74, 0.22), (2.80, 0.22), (2.80, 0.0)]
    corsa(PL, pl, [(-0.03, 4.10), (0.0, 4.12), (0.0, 4.20), (0.02, 4.21), (0.02, 4.30), (0.05, 4.34), (0.05, 4.38), (-0.02, 4.40), (-0.02, 4.68), (0.03, 4.70), (0.05, 4.76), (0.16, 4.82), (0.24, 4.86), (0.34, 4.90), (0.36, 4.98), (0.05, 5.04)], -0.12)
    box(PL, -2.75, 2.75, 4.05, 5.02, -0.1, 0.12)
    for a, b, d in ((-2.8, -1.74, 0.22), (-1.74, -1.20, 0.58), (-1.20, 1.20, 0.22), (1.20, 1.74, 0.58), (1.74, 2.8, 0.22)):
        denti(PL, a, b, 4.72, 4.80, d, d + 0.13, 0.11)
        m = (a + b) / 2                                    # fregio di girali e teste
        if b - a > 0.6:
            for i in range(round((b - a) / 0.28)):
                x = a + 0.14 + (b - a - 0.28) * i / max(1, round((b - a) / 0.28) - 1)
                scultura.chiocciola(RI, x, 4.54, 0.105, d - 0.04, d + 0.03, 1 if i % 2 else -1, 1.2, 0.36)
        else:
            posa(RI, scultura.leggera("testina", 160) if "testina" in scultura._SCULTURE else scultura.santi()["testina"], m, 4.54, d - 0.01, 0.42)
    attico()


def attico():
    """il secondo ordine: rosone fra due lesene, volute, frontone spezzato e la Madonna."""
    z = 6.06
    box(PL, -1.72, 1.72, 5.0, 5.36, -0.05, 0.26)
    wedge(PL, -1.75, 1.75, [(-0.05, 5.30), (0.30, 5.30), (0.33, 5.38), (0.24, 5.44), (-0.05, 5.44)][::-1])
    for i in range(9):
        scultura.chiocciola(RI, -1.0 + 0.25 * i, 5.18, 0.085, 0.24, 0.29, 1 if i % 2 else -1, 1.1, 0.4)
    solido(PL, rett(-1.55, 1.55, 5.40, 6.98), [(cerchio(0, z, 0.60, 32), None)], -0.1, 0.10)
    # ghiera: giro di foglie, tondino, giro di perle e il merletto che fa il bordo del vetro
    n = 48
    anello(PL, cerchio(0, z, 0.55, n), cerchio(0, z, 0.86, n), [(0, -0.30), (0, -0.02), (0.12, 0.02), (0.20, 0.015), (0.62, 0.115), (0.68, 0.155), (0.92, 0.155), (1, 0.12), (1, 0.05)])
    raggiera(RI, 0, z, 0.565, 24, 0.13, 0.02, 0.06)
    raggiera(RI, 0, z, 0.675, 20, 0.17, 0.075, 0.09)
    merlo = []
    for i in range(20):
        a = 2 * math.pi * i / 20
        merlo += [(0.475 * math.cos(a), z + 0.475 * math.sin(a)), (0.545 * math.cos(a + 0.10), z + 0.545 * math.sin(a + 0.10)), (0.545 * math.cos(a + 0.21), z + 0.545 * math.sin(a + 0.21))]
    solido(PL, cerchio(0, z, 0.60, 40), [(merlo, None)], -0.16, -0.06)
    prisma(VE, cerchio(0, z, 0.60, 24), -0.45, -0.40)
    for q in (-0.18, 0.18):
        box(FE, q - 0.015, q + 0.015, z - 0.5, z + 0.5, -0.40, -0.37)
        box(FE, -0.5, 0.5, z + q - 0.015, z + q + 0.015, -0.40, -0.37)
    for sx in (-1, 1):                                     # foglie negli angoli
        for sz in (-1, 1):
            for k in range(4):
                a = math.radians(24 + 14 * k)
                tube(RI, (sx * 1.05, z + sz * 0.78, 0.10), (sx * (1.05 - 0.27 * math.cos(a) + 0.10), z + sz * (0.78 - 0.32 * math.sin(a) + 0.08), 0.12), 0.018, 0.045, seg=4)
        a, b = sorted((sx * 1.18, sx * 1.52))
        box(PL, a, b, 5.44, 6.62, 0.0, 0.20)
        tralci(a + 0.05, b - 0.05, 5.55, 6.55, 0.20)
        capitello((a + b) / 2, 6.60, 0.04, 0.19, 0.36, 0.17)
        # vasetto a candelabro davanti alla lesena
        lathe(PL, sx * 1.60, 0.36, 5.04, [(0, 0.17), (0.08, 0.17), (0.12, 0.10), (0.18, 0.14), (0.28, 0.17), (0.36, 0.10), (0.42, 0.15), (0.50, 0.12), (0.55, 0.06), (0.66, 0.08), (0.74, 0.02)], 1.0, 9)
        # voluta di fianco
        q = curva([(1.62, 6.30), (1.72, 6.02), (1.95, 5.72), (2.22, 5.52), (2.40, 5.30), (2.50, 5.12)], 4)
        nastro(PL, [(sx * x, h) for x, h in q], [0.10 + 0.06 * i / len(q) for i in range(len(q))], -0.05, 0.24)
        prisma(PL, [(sx * x, h) for x, h in q] + [(sx * 1.52, 5.02), (sx * 1.52, 6.30)], -0.05, 0.10)
        scultura.chiocciola(PL, sx * 1.80, 6.30, 0.19, -0.05, 0.27, -sx, 1.4, 0.34)
        scultura.chiocciola(PL, sx * 2.64, 5.24, 0.20, -0.05, 0.27, sx, 1.4, 0.34)
        scultura.chiocciola(RI, sx * 1.98, 5.42, 0.14, 0.08, 0.16, sx, 1.2, 0.36)
        scultura.chiocciola(RI, sx * 1.76, 5.62, 0.10, 0.08, 0.16, -sx, 1.2, 0.36)
    pl = [(-1.55, 0.0), (-1.55, 0.20), (-1.16, 0.20), (-1.16, 0.12), (1.16, 0.12), (1.16, 0.20), (1.55, 0.20), (1.55, 0.0)]
    corsa(PL, pl, [(0.0, 6.94), (0.03, 7.0), (0.03, 7.06), (0.0, 7.08), (0.0, 7.18), (0.10, 7.24), (0.14, 7.28), (0.26, 7.32), (0.38, 7.36), (0.40, 7.44), (0.05, 7.48)], -0.15)
    denti(PL, -1.12, 1.12, 7.18, 7.26, 0.1, 0.22, 0.11)
    pr = [(0.0, 0.10), (0.05, 0.20), (0.09, 0.30), (0.14, 0.40), (0.21, 0.44), (0.23, 0.10)]
    sagoma(PL, [(-1.95, 7.42), (-0.52, 8.10)], pr, 0.0, -0.05)
    sagoma(PL, [(0.52, 8.10), (1.95, 7.42)], pr, 0.0, -0.05)
    prisma(PL, [(-1.75, 7.44), (1.75, 7.44), (0.52, 8.08), (-0.52, 8.08)], -0.05, 0.08)
    for s in (-1, 1):
        box(PL, min(s * 0.40, s * 0.54), max(s * 0.40, s * 0.54), 8.0, 8.34, -0.05, 0.40)
        scultura.chiocciola(RI, s * 0.72, 7.68, 0.13, 0.05, 0.14, s, 1.2, 0.36)
    lathe(PL, 0.0, 0.18, 7.46, [(0, 0.34), (0.12, 0.34), (0.16, 0.24), (0.34, 0.30), (0.44, 0.22), (0.52, 0.27), (0.56, 0.27)], 1.0, 10)
    posa(PL, madonna(), 0.0, 8.0, 0.18, 1.05)


# ---- cappella e campanile -------------------------------------------------------------------------------------------------
YCH, ZCH = 3.55, 10.25
LARGA = 1.035


def cappella():
    x0 = TX + TH - 0.2
    with faccia(XC, 0.0, 0.0, -1.0):                       # lato di ponente: s = -d
        solido(IN, rett(-YCH, 1.1, -0.2, ZCH), [(campana(-1.62, 0.78, 1.22, 4.95, 8.68), None)], -0.62, 0.0)
        box(BU, -3.0, -0.3, 4.8, 8.9, -0.70, -0.60)
        grata(-1.62, 0.78, 1.22, 4.95, 8.68, -0.52, 5, 6)
        box(IN, -YCH - 0.04, -0.05, -0.2, 0.42, -0.1, 0.05)
        solido(IN, rett(1.0, 6.75, ZA - 0.3, 9.75), [], -0.4, -0.02)
    with faccia(0.0, YCH, 1.0, 0.0):
        solido(IN, rett(x0, XC, -0.2, ZCH), [(tondo(-13.8, 0.30, 5.75, 8.55, 8), -0.18)], -0.62, 0.0)
        box(IN, x0, XC + 0.05, -0.2, 0.42, -0.1, 0.05)
        tube(FE, (XC - 0.10, 0.0, 0.07), (XC - 0.10, 9.5, 0.07), 0.05, seg=6)
    corsa(MU, [(x0, YCH), (XC, YCH), (XC, -1.05)], [(0.0, ZCH - 0.10), (0.05, ZCH - 0.05), (0.10, ZCH + 0.02), (0.10, ZCH + 0.08), (0.0, ZCH + 0.10)], -0.3)
    lastra(GU, [(XC - 0.1, YCH - 0.7), (x0, YCH - 0.7), (x0, -6.8), (XC - 0.1, -6.8)][::-1], 9.6, 9.72)
    lastra(GU, [(XC - 0.15, YCH - 0.15), (x0, YCH - 0.15), (x0, -1.05), (XC - 0.15, -1.05)][::-1], ZCH - 0.25, ZCH + 0.03)
    box(IN, x0, XC, 9.7, ZCH, -1.4, -1.0)


def facce_torre():
    """le quattro facce del campanile: nord, ponente, sud, levante. Dentro, x = 0 è l'asse della faccia e d = 0 il centro della torre."""
    for k, (tx, td) in enumerate(((1, 0), (0, -1), (-1, 0), (0, 1))):
        yield k, faccia(TX, TD, tx, td)


def anello_torre(mat, h, prof, dietro=-0.3, risalti=None):
    """modanatura attorno alla torre di mezzo lato h; risalti = [(x, sporto)] di metà faccia, dal mezzo allo spigolo."""
    pl = []
    for tx, td in ((1, 0), (0, -1), (-1, 0), (0, 1)):
        q = [(0.0, 0.0)] if risalti is None else [(0.0, risalti[0][1])]
        r = risalti or [(h, 0.0)]
        for i, (x, o) in enumerate(r):
            q.append((x, o))
            if i + 1 < len(r):
                q.append((x, r[i + 1][1]))
        ultimo = r[-1][1]
        dx = [(x, h + o) for x, o in q[:-1]] + [(h + ultimo, h + ultimo)]
        sx = [(-x, d) for x, d in dx[::-1]]
        # si parte dal mezzo: la metà destra di questa faccia e la sinistra della prossima
        pl += [(TX + x * tx - d * td * 1.0, TD + x * td + d * tx) for x, d in dx]
        tx2, td2 = td, -tx
        pl += [(TX + x * tx2 - d * td2, TD + x * td2 + d * tx2) for x, d in sx[1:-1]]
    pl.append(pl[0])
    out = [pl[0]]
    for p in pl[1:]:
        if math.dist(p, out[-1]) > 1e-4:
            out.append(p)
    corsa(mat, out, prof, dietro)


ZF = dict(b=21.35, cap=27.85, arc=28.62)


def campanile():
    D = scultura.bestiario()
    H, H3 = TH, 3.36
    sotto = lambda h: [(TX - h, TD - h), (TX + h, TD - h), (TX + h, TD + h), (TX - h, TD + h)]
    lastra(TO, sotto(H), -0.2, 13.2)
    lastra(TO, sotto(H - 0.06), 13.1, 17.0)
    lastra(TO, sotto(H - 0.12), 16.9, 18.3)
    lastra(TO, sotto(H - 1.15), 18.2, 21.2)
    anello_torre(TS, H, [(0.0, -0.2), (0.22, -0.2), (0.22, 0.40), (0.10, 0.52), (0.0, 0.62)], -0.2)
    anello_torre(TS, H, [(0.0, 0.6), (0.05, 0.62), (0.05, 0.70), (0.0, 0.74)], -0.2)
    # fascia di beccatelli
    anello_torre(TO, H, [(0.30, 13.74), (0.42, 13.76), (0.56, 13.80), (0.62, 13.84), (0.62, 13.92)], -0.3)
    anello_torre(MU, H, [(0.62, 13.92), (0.64, 13.99), (0.20, 14.12), (0.0, 14.14)], -0.3)
    # secondo tronco e trabeazione grande
    anello_torre(RI, H, [(-0.05, 16.30), (0.06, 16.34), (0.10, 16.40), (0.04, 16.48), (0.04, 16.52)], -0.3)
    anello_torre(TO, H, [(0.0, 16.52), (0.10, 16.58), (0.14, 16.80), (0.22, 16.88), (0.24, 17.10), (0.34, 17.18), (0.36, 17.34)], -0.3)
    anello_torre(TO, H, [(0.36, 17.34), (0.56, 17.46), (0.58, 17.60)], -0.3)
    anello_torre(MU, H, [(0.58, 17.60), (0.58, 17.66), (0.10, 17.90), (0.06, 18.10), (0.12, 18.14), (0.12, 18.24), (0.0, 18.40)], -0.35)
    # dado: due riquadri e l'oculo in mezzo, un po' rientrato
    ris = [(1.02, -0.16), (H - 0.10, 0.0)]
    anello_torre(TO, H - 0.10, [(0.02, 20.60), (0.02, 20.68), (0.08, 20.74), (0.08, 20.80), (0.12, 20.98), (0.20, 21.04), (0.30, 21.10), (0.30, 21.22)], -0.35, ris)
    anello_torre(MU, H - 0.10, [(0.30, 21.22), (0.31, 21.28), (0.0, 21.40)], -0.7, ris)
    lastra(MU, sotto(H - 0.4), 21.1, 21.38)
    for k, f in facce_torre():
        with f:
            # nord e ponente e sud e levante sono uguali; solo a nord c'è il riquadro grande in basso
            if k == 0:
                quadro(RI, -2.25, 2.25, 2.90, 7.40, H, 0.24, 0.085, 0.235)
                quadro(RI, -0.90, 0.90, 4.30, 6.10, H, 0.20, 0.085, 0.20)
                anello(RI, cerchio(0, 5.20, 0.34, 20), cerchio(0, 5.20, 0.50, 20), [(0, H - 0.02), (0, H + 0.03), (0.4, H + 0.07), (1, H + 0.04), (1, H - 0.02)])
                prisma(TO, cerchio(0, 5.20, 0.35, 16), H - 0.05, H + 0.02)
            toppa = [(-H + 0.45, 0.7), (H - 0.5, 0.7), (H - 0.35, 2.4), (H - 0.7, 3.6), (H - 0.42, 5.8), (H - 0.8, 7.4), (H - 0.5, 9.0), (H - 1.1, 10.3), (1.4, 10.8), (0.3, 11.5), (-1.2, 11.0), (-2.4, 11.4), (-H + 0.7, 10.2), (-H + 0.38, 8.4), (-H + 0.7, 6.6), (-H + 0.35, 4.2), (-H + 0.75, 2.6)]
            prisma(TS, toppa, H - 0.05, H + 0.008)           # il vecchio intonaco grigio
            lontana(TS, toppa, H, H + 0.03, False)
            n = 8
            w = (2 * H + 0.30) / n
            for i in range(n + 1):                         # beccatelli
                x = -H - 0.15 + w * i
                a, b = max(-H - 0.30, x - 0.17), min(H + 0.30, x + 0.17)
                wedge(RI, a, b, [(H - 0.05, 12.06), (H + 0.05, 12.06), (H + 0.10, 12.14), (H + 0.09, 12.22), (H + 0.17, 12.30), (H + 0.16, 12.40), (H + 0.25, 12.46), (H + 0.25, 12.60), (H - 0.05, 12.60)][::-1])
            p = [(-H - 0.30, 12.58)]                       # archetti acuti ritagliati in una fascia sporgente
            for i in range(n):
                x0, x1 = -H - 0.15 + w * i + 0.07, -H - 0.15 + w * (i + 1) - 0.07
                m, r = (x0 + x1) / 2, (x1 - x0) / 2
                p += [(x0, 12.58)] + [(m + r * a, 12.58 + 1.08 * b) for a, b in ((-0.98, 0.25), (-0.82, 0.52), (-0.55, 0.76), (0, 1.0), (0.55, 0.76), (0.82, 0.52), (0.98, 0.25))] + [(x1, 12.58)]
            solido(TO, p + [(H + 0.30, 12.58), (H + 0.30, 13.80), (-H - 0.30, 13.80)], [], H - 0.03, H + 0.25)
            denti(TO, -H - 0.5, H + 0.5, 17.44, 17.58, H + 0.36, H + 0.55, 0.27)
            h = H - 0.10
            for s in (-1, 1):
                a, b = sorted((s * 1.02, s * (h + 0.0)))
                box(TO, a, b, 18.2, 20.65, h - 0.5, h)
                quadro(RI, a + 0.22, b - 0.22, 18.62, 20.38, h, 0.17, 0.06, 0.19)
                ovoli(RI, a, b, 20.80, 21.0, h + 0.08, 0.24, 0.07)
            ovoli(RI, -0.98, 0.98, 20.80, 21.0, h - 0.08, 0.24, 0.07)
            solido(TO, rett(-1.05, 1.05, 18.2, 20.65), [(cerchio(0, 19.42, 0.50, 20), -0.9 + h)], h - 1.0, h - 0.16)
            prisma(BU, cerchio(0, 19.42, 0.49, 16), h - 0.55, h - 0.42)
            anello(TO, cerchio(0, 19.42, 0.50, 24), cerchio(0, 19.42, 0.78, 24), [(0, h - 0.4), (0, h - 0.10), (0.35, h - 0.05), (1, h - 0.08), (1, h - 0.2)])
            raggiera(RI, 0, 19.42, 0.57, 22, 0.20, h - 0.09, 0.09)
            ovoli(RI, -0.9, 0.9, 20.36, 20.52, h - 0.16, 0.2, 0.05)
            cella(H3, D)
    lastra(BU, sotto(H3 - 0.85), 28.0, 28.3)
    lastra(BU, sotto(H3 - 0.85), 23.3, 23.6)
    for z in (24.0,):                                      # la campana
        lathe(RA, TX, TD, z, [(0, 0.55), (0.05, 0.55), (0.25, 0.42), (0.75, 0.32), (0.95, 0.24), (1.05, 0.10)], 1.0, 14)
        tube(FE, (TX - 2.6, z + 1.25, TD), (TX + 2.6, z + 1.25, TD), 0.09, seg=6)
        tube(FE, (TX, z + 1.0, TD - 2.6), (TX, z + 1.0, TD + 2.6), 0.07, seg=6)
    # trabeazione della cella
    ris = [(0.80, 0.0), (1.60, 0.40), (2.50, 0.0), (H3, 0.40)]
    anello_torre(RI, H3, [(0.0, 28.62), (0.06, 28.66), (0.06, 28.76), (0.02, 28.80), (0.04, 28.88), (0.12, 28.94), (0.13, 29.06), (0.0, 29.10)], -0.3, ris)
    lastra(TO, sotto(H3), 29.0, 31.0)
    r2 = [(0.80, 0.12), (1.60, 0.42), (2.50, 0.12), (H3, 0.42)]
    anello_torre(TO, H3, [(-0.14, 29.62), (-0.05, 29.64), (-0.05, 29.86), (0.06, 29.90), (0.10, 30.10), (0.16, 30.14), (0.16, 30.37)], -0.6, r2)
    corona = [(0.80, 0.62), (H3, 0.92)]
    anello_torre(TO, H3, [(-0.62, 30.36), (-0.02, 30.38), (0.0, 30.46), (0.10, 30.54), (0.14, 30.66)], -1.2, corona)
    anello_torre(MU, H3, [(0.14, 30.66), (0.14, 30.74), (-0.45, 30.95), (-0.62, 30.98)], -1.2, corona)
    # parapetto smangiato con i monconi di colonna
    r3 = [(0.80, 0.0), (1.60, 0.18), (2.50, 0.0), (H3, 0.18)]
    anello_torre(TO, H3, [(0.0, 30.9), (0.0, 31.84)], -0.5, r3)
    anello_torre(MU, H3, [(0.0, 31.84), (0.03, 31.90), (0.0, 32.02), (-0.30, 32.05)], -0.5, r3)
    lastra(GU, sotto(H3 - 0.3), 30.9, 31.1)
    for k, f in facce_torre():
        with f:
            for x in (-2.93, -1.20, 1.20, 2.93):
                lathe(TO, x, H3 + 0.10, 31.0, [(0, 0.36), (0.90, 0.34), (1.05, 0.33), (1.16, 0.26), (1.24, 0.12)], 1.0, 9)
    # croce a traliccio
    q, zb, zt, br = 0.10, 33.55, 34.35, 0.78
    for u, w in ((-q, -q), (q, -q), (q, q), (-q, q)):
        tube(FE, (TX + u, 31.1, TD + w), (TX + u, zt, TD + w), 0.026, seg=4)
        tube(FE, (TX - br, zb + u, TD + w), (TX + br, zb + u, TD + w), 0.026, seg=4)
    for i in range(12):
        z, e = 31.4 + 0.24 * i, 1 if i % 2 else -1
        for w in (-q, q):
            tube(FE, (TX - e * q, z, TD + w), (TX + e * q, z + 0.24, TD + w), 0.016, seg=3)
    for i in range(7):
        x, h, e = TX - br + 2 * br * i / 7, 2 * br / 7, 1 if i % 2 else -1
        for w in (-q, q):
            tube(FE, (x, zb - e * q, TD + w), (x + h, zb + e * q, TD + w), 0.016, seg=3)


def profilo_testa():
    """testa di profilo per i tondi."""
    return scolpisci("coba_testa", [("u", (0, 0.05, 0), (0.17, 0.19, 0.075)), ("u", (0.10, -0.03, 0), (0.09, 0.13, 0.07)), ("u", (0.20, 0.01, 0), (0.045, 0.035, 0.05)), ("c", (-0.04, -0.12, 0), (-0.06, -0.28, 0), 0.085, 0.11), ("u", (-0.05, 0.11, 0.02), (0.17, 0.14, 0.075)),
                                     ("u", (0.0, -0.28, 0), (0.22, 0.07, 0.055))], 0.016, 200, 1)


def cella(H3, D):
    """una faccia della cella campanaria: quattro colonne, arco, tondi con le teste, conchiglie e cartigli."""
    w, z0, zs, b = 0.62, 23.90, 27.10, 21.35
    fori = [(tondo(0, w, z0, zs, 12), None)]
    for s in (-1, 1):
        fori.append((tondo(s * 2.06, 0.42, 23.05, 24.35, 10), H3 - 0.24))
    solido(TO, rett(-H3, H3, b, 28.75), fori, H3 - 0.85, H3)
    anello(TO, tondo(0, w, z0, zs, 14), tondo(0, w + 0.16, z0, zs, 14), [(0, H3 - 0.3), (0, H3 + 0.02), (0.3, H3 + 0.04), (1, H3 + 0.03), (1, H3 - 0.05)])
    raggiera(RI, 0, zs, w + 0.15, 17, 0.20, H3 + 0.0, 0.09, 0, math.pi)          # foglie sull'arco e sugli stipiti
    box(TO, -0.80, 0.80, 23.05, 23.90, H3 - 0.1, H3 - 0.04)
    box(RI, -0.72, 0.72, 22.92, 23.04, H3 - 0.1, H3 + 0.08)
    for s in (-1, 1):
        X = lambda p, q: tuple(sorted((s * p, s * q)))
        fila_foglie(RI, s * (w + 0.25), 25.75, zs, 0.19, H3 + 0.0, 0.08, 0.17)
        box(TO, *X(w - 0.06, 0.98), 25.52, 25.72, H3 - 0.3, H3 + 0.10)
        box(TO, *X(1.45, 2.70), 25.54, 25.68, H3 - 0.1, H3 + 0.08)
        box(TO, *X(1.45, 2.70), 22.80, 22.92, H3 - 0.1, H3 + 0.08)
        box(TO, *X(3.15, H3 + 0.08), 25.54, 25.70, H3 - 0.1, H3 + 0.08)
        box(TO, *X(3.15, H3 + 0.08), 22.80, 22.92, H3 - 0.1, H3 + 0.08)
        c = s * 2.06
        # tondo con la testa
        anello(TO, cerchio(c, 26.28, 0.33, 20), cerchio(c, 26.28, 0.40, 20), [(0, H3 - 0.02), (0, H3 + 0.05), (1, H3 + 0.05), (1, H3 - 0.02)])
        prisma(RI, cerchio(c, 26.28, 0.34, 16), H3 - 0.05, H3 + 0.012)
        raggiera(RI, c, 26.28, 0.38, 20, 0.16, H3 + 0.0, 0.08)
        posa(PL, profilo_testa(), c, 26.28, H3 + 0.02, 0.95, -s)
        # mensolina a foglia
        kit.add(RI, [kit.P(c + x, z, d) for x, z, d in ((-0.36, 25.54, H3), (0.36, 25.54, H3), (0.22, 25.22, H3), (0, 25.05, H3), (-0.22, 25.22, H3), (-0.34, 25.54, H3 + 0.18), (0.34, 25.54, H3 + 0.18), (0.13, 25.26, H3 + 0.10), (-0.13, 25.26, H3 + 0.10))],
                [[5, 6, 7, 8], [8, 7, 3], [0, 5, 8, 4], [4, 8, 3], [6, 1, 2, 7], [7, 2, 3], [0, 1, 6, 5]])
        # conchiglia della nicchia
        for k in range(9):
            a = math.pi * (k + 0.5) / 9
            tube(PL, (c + 0.04 * math.cos(a), 24.33, H3 - 0.14), (c + 0.38 * math.cos(a), 24.35 + 0.38 * math.sin(a), H3 + 0.01), 0.02, 0.062, seg=4)
        raggiera(RI, c, 24.36, 0.42, 11, 0.16, H3 + 0.0, 0.08, 0, math.pi)
        # cartiglio
        box(RI, c - 0.36, c + 0.36, 22.02, 22.56, H3 - 0.05, H3 + 0.05)
        box(TO, c - 0.26, c + 0.26, 22.20, 22.38, H3, H3 + 0.075)
        for e in (-1, 1):
            scultura.chiocciola(RI, c + e * 0.44, 22.29, 0.13, H3 - 0.04, H3 + 0.07, e, 1.1, 0.4)
    capitello_ = scultura.leggera("capitello_figure", 330)
    for x in (-2.93, -1.20, 1.20, 2.93):
        d, r = H3 + 0.12, 0.315
        lathe(MU, x, d, b, [(0, 0.44), (0.10, 0.46), (0.20, 0.43), (0.26, 0.37)], 1.0, 12)
        lathe(TS, x, d, b + 0.26, [(0, r + 0.02), (2.05, r + 0.01)], 1.0, 14)
        lathe(TO, x, d, 23.62, [(0, r), (0.05, r + 0.07), (0.12, r + 0.08), (0.16, r + 0.03), (0.34, r + 0.05), (0.42, r + 0.09), (0.50, r + 0.02)], 1.0, 14)
        v, f = [], []                                      # giro di ovoli a un quarto del fusto
        for i in range(9):
            a, da, q = math.pi * (i + 0.5) / 9, math.pi / 20, r + 0.03
            o = len(v)
            v += [kit.P(x + e * math.cos(a + t * da), z, d + e * math.sin(a + t * da)) for e, t, z in ((q, 0, 23.72), (q, 1, 23.86), (q, 0.9, 24.0), (q, -0.9, 24.0), (q, -1, 23.86), (q + 0.10, 0, 23.90))]
            f += [[o + k, o + (k + 1) % 5, o + 5] for k in range(5)]
        kit.add(RI, v, f)
        lathe(TS, x, d, 24.10, [(0, r), (1.6, r * 0.97), (3.66, r * 0.88), (3.70, r * 1.02), (3.76, r * 0.98)], 1.0, 14)
        posa(RI, capitello_, x, ZF["cap"], d, 0.88, kz=0.82)
        # dado del fregio con il rilievo
        box(TO, x - 0.29, x + 0.29, 29.06, 29.70, H3 - 0.1, H3 + 0.30)
        for e in (-1, 1):
            scultura.chiocciola(PL, x + e * 0.12, 29.50, 0.11, H3 + 0.28, H3 + 0.35, e, 1.1, 0.42)
            scultura.chiocciola(PL, x + e * 0.12, 29.24, 0.10, H3 + 0.28, H3 + 0.35, -e, 1.1, 0.42)
        ovoli(RI, x - 0.40, x + 0.40, 28.90, 29.04, H3 + 0.51, 0.16, 0.05)
        ovoli(RI, x - 0.42, x + 0.42, 29.92, 30.10, H3 + 0.50, 0.21, 0.09)
        denti(TO, x - 0.40, x + 0.40, 29.68, 29.84, H3 + 0.3, H3 + 0.45, 0.18)
        denti(TO, x - 0.50, x + 0.50, 30.14, 30.37, H3 + 0.4, H3 + 0.84, 0.25)
    for a, b_ in ((-2.5, -1.62), (-0.78, 0.78), (1.62, 2.5)):
        ovoli(RI, a, b_, 28.90, 29.04, H3 + 0.12, 0.16, 0.05)
        ovoli(RI, a, b_, 29.92, 30.10, H3 + 0.20, 0.21, 0.09)
        denti(TO, a, b_, 29.68, 29.84, H3 + 0.0, H3 + 0.15, 0.18)
        denti(TO, a, b_, 30.14, 30.37, H3 + 0.1, H3 + (0.55 if abs(a) < 1 else 0.75), 0.24)
    scudo = [(0.26, 29.62), (0.33, 29.72), (0.20, 29.76), (0.0, 29.70)]
    prisma(PL, [(-0.26, 29.06), (0.26, 29.06), (0.33, 29.20), (0.27, 29.40), (0.34, 29.62), (0.22, 29.74), (0, 29.68), (-0.22, 29.74), (-0.34, 29.62), (-0.27, 29.40), (-0.33, 29.20)], H3 - 0.05, H3 + 0.10)
    tube(RI, (0, 29.14, H3 + 0.10), (0, 29.44, H3 + 0.12), 0.03, 0.022, seg=5)      # l'albero dello stemma di Copertino
    for x, z in ((0, 29.56), (-0.10, 29.52), (0.10, 29.52)):
        kit.ball(RI, x, z, H3 + 0.11, 0.06, 6)


# ---- resto ----------------------------------------------------------------------------------------------------------------
ABSIDE = [(-17.0, YN0 + 0.0), (-25.2, -5.4), (-30.4, -11.8), (-25.5, -18.2), (-17.0, -17.1)]


def abside():
    lastra(IN, ABSIDE, -0.2, 14.0)
    pl = ABSIDE[::1]
    corsa(PL, pl[::-1], [(0.0, 13.75), (0.06, 13.80), (0.10, 13.95), (0.24, 14.05), (0.26, 14.20), (0.0, 14.24)], -0.3)
    c = (-23.4, -11.8)
    v = [kit.P(x, 14.2, d) for x, d in ABSIDE] + [kit.P(c[0], 14.75, c[1]), kit.P(c[0], 14.0, c[1])]
    n = len(ABSIDE)
    kit.add(GU, v, [[i, (i + 1) % n, n] for i in range(n)] + [[(i + 1) % n, i, n + 1] for i in range(n)])
    # parete della navata che resta sopra il presbiterio e spigolo fra torre e navata
    lastra(IN, [(XE - 0.2, YN0), (TX + TH - 0.4, YN0), (TX + TH - 0.4, TD - TH + 0.3), (XE - 0.2, TD - TH + 0.3)], -0.2, 12.0)


def lato_sud():
    """navatella sud e cappelle: in gran parte coperte dalle case."""
    lastra(IN, [(XC - 1.0, YS), (XO - 0.65, YS), (XO - 0.65, YS + 0.6), (XC - 1.0, YS + 0.6)], -0.2, ZA)
    box(IN, XC - 1.0, XC - 0.4, -0.2, ZA, YS, YN1)
    box(IN, XE, XC - 0.6, -0.2, 8.2, YN1, YN1 + 0.5)         # il muro della navata in fondo, dove la navatella finisce
    corsa(PL, [(XC - 1.0, YS), (XO, YS)][::-1], CORNICE_ALTA, -0.3)
    with faccia(0.0, 0.0, 1.0, 0.0):
        volta_tetto(YS + 0.0, YN1, -1, 8.98)


X0, X1, Y0, Y1 = -25.9, 15.55, YS - 0.1, 11.9
VASI = [(-12.0, 10.0, 1), (-2.3, 10.8, 1), (4.9, 10.8, 1), (10.8, 9.9, 0), (12.6, 2.0, 0)]


def orlo(e, n=8):
    """bordo del sagrato, allargato di e: a nord-ovest gira con un quarto d'ellisse."""
    a, b = 4.7, 5.2
    giro_ = [(X1 - a + (a + e) * math.sin(t), Y1 - b + (b + e) * math.cos(t)) for t in (math.pi / 2 * i / n for i in range(n + 1))]
    return ([(X0, Y1 - 1.4 + e)] + giro_ + [(X1 + e, Y0), (XO - 1.0, Y0), (XO - 1.0, -1.0), (X0, -1.0)])[::-1]


def sagrato():
    """chianche, tre gradini verso le vie, fioriere e leggio."""
    for e, z in ((0.0, 0.0), (0.34, -0.146), (0.68, -0.291)):
        lastra(PV, orlo(e), -0.60, z)
    for i, (x, d, yucca) in enumerate(VASI):
        lathe(BA, x, d, 0.0, [(0, 0.26), (0.06, 0.30), (0.16, 0.44), (0.32, 0.56), (0.50, 0.62), (0.56, 0.66), (0.60, 0.64), (0.58, 0.56)], 1.0, 14)
        for j in range(60 if yucca else 190):                # foglie a lama: ciuffo di yucca, o cespuglio fitto
            a, u = 2 * math.pi * caso.random(), caso.random()
            if yucca:
                h, ln, b0 = caso.uniform(-0.1, 1.35), caso.uniform(0.60, 0.95), 0.75 + 0.35 * u
                p, q = (x, b0, d), (x + ln * math.cos(h) * math.cos(a), b0 + ln * math.sin(h), d + ln * math.cos(h) * math.sin(a))
                w = 0.035
            else:
                h = math.asin(caso.uniform(-0.35, 1.0))
                p = (x + 0.42 * math.cos(h) * math.cos(a), 1.02 + 0.36 * math.sin(h), d + 0.42 * math.cos(h) * math.sin(a))
                g = a + caso.uniform(-0.5, 0.5)
                q = (x + 0.60 * math.cos(h) * math.cos(g), 1.06 + 0.50 * math.sin(h) + caso.uniform(-0.05, 0.12), d + 0.60 * math.cos(h) * math.sin(g))
                w = 0.07
            m = [(g + k) / 2 for g, k in zip(p, q)]
            b = (w * math.sin(a), 0, -w * math.cos(a))
            kit.add(FO, [kit.P(*p), kit.P(m[0] + b[0], m[1], m[2] + b[2]), kit.P(*q), kit.P(m[0] - b[0], m[1], m[2] - b[2]), kit.P(m[0], m[1] - 0.03, m[2])], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]])
        lontano_tornito(FO, x, d, [(0.55, 0.30), (0.85, 0.52), (1.25, 0.60), (1.55, 0.40), (1.68, 0.05)], 7)
        if not yucca:
            lathe(FO, x, d, 0.62, [(0, 0.30), (0.12, 0.46), (0.40, 0.50), (0.62, 0.38), (0.76, 0.10)], 1.0, 9)
    tube(FE, (10.8, 0.0, 0.75), (10.8, 0.95, 0.75), 0.03, seg=6)
    box(FE, 10.42, 11.18, 0.92, 1.98, 0.71, 0.79)
    box(IN, 10.48, 11.12, 0.98, 1.92, 0.70, 0.80)


def masse():
    def f():
        lastra(IN, [(XC, 0.0), (XO, 0.0), (XO, YN0), (XC, YN0)][::-1], -0.2, 8.7)
        lastra(IN, [(XC - 1.0, YN1), (XO, YN1), (XO, YS), (XC - 1.0, YS)][::-1], -0.2, 8.7)
        lastra(IN, [(XE, YN0), (XO + 0.16, YN0), (XO + 0.16, YN1), (XE, YN1)][::-1], -0.2, 14.8)
        wedge(IN, XE, XO, [(YN0, 14.7), (YM, ZK), (YN1, 14.7)])
        lastra(IN, ABSIDE, -0.2, 14.4)
        lastra(IN, [(TX + 3, YCH), (XC, YCH), (XC, YN0), (TX + 3, YN0)][::-1], -0.2, 10.2)
        q = lambda h: [(TX - h, TD - h), (TX + h, TD - h), (TX + h, TD + h), (TX - h, TD + h)]
        lastra(TO, q(TH * LARGA), -0.2, 21.3)
        lastra(TO, q(TH + 0.22), -0.2, 0.5)
        lastra(TO, q(3.6), 21.2, 32.0)
        for s in (-1, 1):
            for a, b, z0, z1, d in ((1.08, 1.86, -0.2, 1.55, 0.62), (1.80, 2.95, -0.2, 1.55, 0.32), (3.18, 4.06, -0.2, 1.75, 1.28), (1.27, 1.67, 1.5, 4.9, 0.55)):
                box(PL, min(s * a, s * b), max(s * a, s * b), z0, z1, -0.1, d)
        box(FE, 10.42, 11.18, 0.0, 1.98, 0.71, 0.79)
        for x, d, _ in VASI:
            lathe(BA, x, d, 0.0, [(0, 0.35), (0.6, 0.62), (1.3, 0.45)], 1.0, 8)
        with ponente():
            c = -YM
            for s in (-1, 1):
                a, b = sorted((c + s * 1.25, c + s * 1.80))
                box(PL, a, b, -0.2, 4.5, 0.0, 0.38)
                box(PL, 19.55 + s * 1.10 - 0.26, 19.55 + s * 1.10 + 0.26, -0.2, 3.8, -0.1, 0.44)
        for e, z in ((0.0, 0.0), (0.34, -0.146), (0.68, -0.291)):
            lastra(PV, orlo(e, 3), -0.6, z)
    solo_urto(f)


# ---- texture --------------------------------------------------------------------------------------------------------------
def macchia(rng, n, celle):
    a = rng.uniform(-1, 1, (celle, celle))
    i = np.arange(n) * celle / n
    i0, t = i.astype(int) % celle, i % 1
    t = t * t * (3 - 2 * t)
    r = lambda m: m[i0] * (1 - t)[:, None] + m[(i0 + 1) % celle] * t[:, None]
    return r(r(a).T).T


def miste(rng, n, *q):
    return sum(k * macchia(rng, n, c) for k, c in q)


def intonaco(seme):
    """calce color crema con aloni ocra e colature grigie, appena accennati."""
    n, rng = 256, np.random.default_rng(seme)
    t = np.array(kit.COLORS[IN]) * (1 + miste(rng, n, (0.03, 4), (0.03, 16), (0.02, 64)) + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    for colore, soglia, forza in (((0.800, 0.660, 0.470), 0.22, 0.50), ((0.610, 0.575, 0.500), 0.22, 0.45)):
        q = forza * np.clip((miste(rng, n, (0.5, 4), (0.35, 8), (0.25, 32)) - soglia) * 2.0, 0, 1)
        q = (q + np.roll(q, 6, 0) + np.roll(q, 12, 0) + np.roll(q, 18, 0)) / 4
        t = t * (1 - q[..., None]) + np.array(colore) * q[..., None]
    return t


def conci(nome, seme, corsi, per_riga, malta, licheni, var=0.07):
    """filari di tufo con la malta chiara, licheni grigi e ocra."""
    n, rng = 256, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    corso = y * corsi // n
    xo = (x + corso * 97) % n
    tono = 1 + rng.uniform(-var, var, (corsi, per_riga))[corso, xo * per_riga // n]
    t = np.array(kit.COLORS[nome]) * (tono + miste(rng, n, (0.05, 8), (0.05, 64)) + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    for colore, soglia, forza in licheni:
        q = forza * np.clip((miste(rng, n, (0.5, 4), (0.4, 16), (0.3, 64)) - soglia) * 2.2, 0, 1)[..., None]
        t = t * (1 - q) + np.array(colore) * q
    giunto = ((y * corsi % n) < corsi * 1.6) | ((xo * per_riga % n) < per_riga * 1.6)
    q = (0.55 * giunto * np.clip(0.8 + macchia(rng, n, 16), 0, 1))[..., None]
    return t * (1 - q) + np.array(malta) * q


def pietra(nome, seme, scuro, quanto, punti):
    n, rng = 256, np.random.default_rng(seme)
    t = np.array(kit.COLORS[nome]) * (1 + miste(rng, n, (0.05, 4), (0.05, 16), (0.05, 64)) + rng.uniform(-0.04, 0.04, (n, n)))[..., None]
    q = 0.65 * np.clip((miste(rng, n, (0.6, 8), (0.4, 32), (0.3, 64)) - quanto) * 2.0, 0, 1)[..., None]
    t = t * (1 - q) + np.array(scuro) * q
    b = rng.random((n, n)) < punti
    return np.where(b[..., None], t * 0.75, t)


def coppi(seme):
    n, rng = 256, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    file, righe = 15, 9
    onda = 0.62 + 0.46 * np.abs(np.sin(math.pi * file * x / n))
    c = np.clip(0.5 + 0.62 * (rng.random((righe, file))[y * righe // n, x * file // n] - 0.5) + 0.42 * miste(rng, n, (0.6, 4), (0.5, 8)), 0, 1)[..., None]
    base = np.where(c < 0.26, (0.310, 0.265, 0.220), np.where(c < 0.38, (0.540, 0.405, 0.310), np.where(c < 0.60, (0.560, 0.480, 0.380), np.array(kit.COLORS[TE]) * 1.12)))
    luce = onda * np.where(y * righe % n < righe * 7, 0.62, 1.0) + rng.uniform(-0.05, 0.05, (n, n))
    return base * luce[..., None]


def chianche(seme):
    n, rng = 256, np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    corsi, pezzi = 8, 5
    c = y * corsi // n
    xo = (x + c * 71) % n
    tono = 1 + rng.uniform(-0.20, 0.14, (corsi, pezzi))[c, xo * pezzi // n]
    t = np.array(kit.COLORS[PV]) * (tono + miste(rng, n, (0.05, 8), (0.04, 64)) + rng.uniform(-0.035, 0.035, (n, n)))[..., None]
    return np.where((((y * corsi % n) < corsi * 1.5) | ((xo * pezzi % n) < pezzi * 1.5))[..., None], t * 0.72, t)


def guaina(seme):
    n, rng = 256, np.random.default_rng(seme)
    t = np.array(kit.COLORS[GU]) * (1 + miste(rng, n, (0.08, 4), (0.05, 16)) + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    x = np.arange(n)[None, :].repeat(n, 0)
    return np.where((x % 64 < 2)[..., None], t * 0.80, t)


def immagine(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "copertino_bas_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def nave():
    with faccia(0.0, YN0, 1.0, 0.0):
        fianco_navata()
    # la parete sud è la stessa, girata: x cambia segno, quindi le ascisse si specchiano
    global FINESTRE, CONTRAFFORTI, XE, XO
    prima = FINESTRE, CONTRAFFORTI, XE, XO
    FINESTRE, CONTRAFFORTI, XE, XO = [-c for c in FINESTRE], [-c for c in CONTRAFFORTI], -prima[3], -prima[2]
    with faccia(0.0, YN1, -1.0, 0.0):
        fianco_navata()
    FINESTRE, CONTRAFFORTI, XE, XO = prima


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    scultura.figure(), scultura.bestiario()
    for f in (navatella_nord, porta_leoni, nave, tetto, facciata, cappella, campanile, abside, lato_sud, sagrato, masse):
        prima, lonti = {m: len(v) for m, (v, _) in kit.parts.items()}, len(scultura._LONTANO)
        f()
        if f is campanile:                                 # le foto prese da sotto lo vogliono un po' più largo di come l'ho disegnato
            cx, cy, _ = kit.P(TX, 0, TD)
            piu = lambda v: [(cx + (x - cx) * LARGA, cy + (y - cy) * LARGA, z) for x, y, z in v]
            for m, (v, _) in kit.parts.items():
                k = prima.get(m, 0)
                v[k:] = piu(v[k:])
            scultura._LONTANO[lonti:] = [(m, piu(v), f_) for m, v, f_ in scultura._LONTANO[lonti:]]
    with faccia(0.0, 0.0, 1.0, 0.0):
        volta_tetto(0.0, YN0, 1, 8.98)
    in_scala = lambda vs: [(x, y, z * ALTO + SUOLO) for x, y, z in vs]
    for m, (vs, _) in kit.parts.items():
        vs[:] = in_scala(vs)
    scultura._COLL["v"][:] = in_scala(scultura._COLL["v"])
    scultura._LONTANO[:] = [(m, in_scala(v), f) for m, v, f in scultura._LONTANO]
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((IN, GU, VE, TE, PV))
    ob["lod1_via"] = FO
    scultura.lontano_fine(ob, ID + "_lontano")
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.6, raggi=16))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.0: ("rumore", 128, v, r)
    img = scultura.pietre_texture("copertino_bas_", 1588, {k: rumore(v) for k, v in {LE: 0.12, VE: 0.12, BU: 0.05, FE: 0.10, BR: 0.12, BA: 0.08, OM: 0.12, RA: 0.15, FO: 0.30}.items()})
    img[IN], img[TE], img[PV], img[GU] = immagine(IN, intonaco(3)), immagine(TE, coppi(5)), immagine(PV, chianche(6)), immagine(GU, guaina(4))
    img[TO] = immagine(TO, conci(TO, 7, 9, 5, (0.740, 0.655, 0.520), (((0.470, 0.420, 0.345), 0.22, 0.55), ((0.600, 0.430, 0.240), 0.40, 0.45))))
    img[TS] = immagine(TS, conci(TS, 8, 9, 5, (0.650, 0.600, 0.520), (((0.430, 0.415, 0.385), 0.20, 0.50), ((0.590, 0.440, 0.260), 0.50, 0.50))))
    img[PL] = immagine(PL, pietra(PL, 9, (0.560, 0.500, 0.400), 0.38, 0.004))
    img[RI] = immagine(RI, pietra(RI, 10, (0.430, 0.380, 0.295), 0.20, 0.010))
    img[MU] = immagine(MU, pietra(MU, 11, (0.300, 0.320, 0.155), 0.10, 0.012))
    img[CO] = immagine(CO, pietra(CO, 13, (0.400, 0.375, 0.310), 0.12, 0.008))
    img[OC] = immagine(OC, pietra(OC, 12, (0.720, 0.640, 0.510), 0.10, 0.003))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
