"""
Fornace delle ceramiche di Cutrofiano (inventata), quella di Lu Scarpone e di Mesciu Pascali. Un recinto di tufo all'ingresso del paese: sulla via la
bottega coi vasi smaltati, dietro il laboratorio coi torni sotto il tetto di coppi e il portico, in fondo al cortile la fornace a legna (il fuoco sotto,
la camera dei vasi sopra) con la ciminiera di mattoni; a destra le vasche dove si lava la creta.

    blender -b Modelli/cutrofiano_fornace.blend --python Modelli/cutrofiano_fornace.py [-- bozza]
    blender -b Modelli/cutrofiano_fornace.blend --python Tools/blender_landmark.py -- esporta

Coordinate: x a destra di chi guarda il cancello dalla via (verso tramontana), d verso la via (levante), z da terra, in metri.
Il punto del luogo e' in mezzo al cancello: est = -0.1839 x + 0.9829 d, nord = 0.9829 x + 0.1839 d.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
from corigliano_torre_orologio import nebbia  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import arc_pts, box, cyl, lathe, prism, tube, wedge  # noqa: E402
from sogliano_frantoio import cumulo, giro, intreccio, punti  # noqa: E402

ID, FILE = "cutrofiano_fornace", "fornace_"
NOMI = ("tufo", "calce", "cornici", "mattoni", "coppi", "cotta", "chiara", "scura", "cruda", "creta", "miele", "ramina", "crema", "legno", "legnoscuro", "ferro", "fuliggine", "brace", "fiamma", "buio",
        "battuto", "cotto", "piatto", "lettere", "infissi", "paglia", "cocci", "canne", "fascine", "acqua", "maiolica", "camera")
TF, IN, CM, MT, CP, T1, T2, T3, AC, AB, SM, SV, SC, LE, LS, FE, FU, BR, FM, BU, PT, CZ, PI, LT, IF, PG, CR, CN, FS, AQ, MJ, CF = (FILE + n for n in NOMI)
kit.COLORS.update({TF: (0.800, 0.690, 0.490), IN: (0.900, 0.865, 0.790), CM: (0.870, 0.785, 0.610), MT: (0.640, 0.370, 0.250), CP: (0.740, 0.490, 0.330), T1: (0.720, 0.435, 0.285), T2: (0.815, 0.590, 0.420),
                   T3: (0.540, 0.315, 0.215), AC: (0.700, 0.635, 0.520), AB: (0.500, 0.430, 0.330), SM: (0.640, 0.370, 0.110), SV: (0.215, 0.430, 0.300), SC: (0.900, 0.855, 0.730), LE: (0.480, 0.345, 0.220),
                   LS: (0.270, 0.185, 0.120), FE: (0.150, 0.145, 0.145), FU: (0.200, 0.160, 0.130), BR: (0.850, 0.300, 0.080), FM: (1.000, 0.600, 0.150), BU: (0.060, 0.050, 0.045), PT: (0.640, 0.530, 0.390),
                   CZ: (0.660, 0.410, 0.290), PI: (0.920, 0.890, 0.800), LT: (0.110, 0.190, 0.400), IF: (0.230, 0.400, 0.440), PG: (0.760, 0.640, 0.340), CR: (0.700, 0.430, 0.290), CN: (0.700, 0.600, 0.390),
                   FS: (0.420, 0.340, 0.230), AQ: (0.330, 0.330, 0.260), MJ: (0.910, 0.880, 0.790), CF: (0.200, 0.160, 0.130)})
kit.TILE.update({TF: 2.4, IN: 3.0, CM: 2.0, MT: 1.2, CP: 1.6, T1: 0.9, T2: 0.9, T3: 0.9, AC: 0.9, AB: 2.0, SM: 0.7, SV: 0.7, SC: 0.7, LE: 0.9, LS: 0.9, FE: 0.6, FU: 2.0, BR: 0.4, FM: 0.3, BU: 1.0,
                 PT: 5.0, CZ: 1.2, PI: 1.3, LT: 1.0, IF: 0.9, PG: 0.6, CR: 0.9, CN: 0.8, FS: 0.7, AQ: 2.0, MJ: 0.8, CF: 2.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (LT, CF)

GY, PV = 0.035, 0.055                                                   # battuto del cortile (solo disegnato), pavimenti
XB0, XB1, DB = -26.0, -13.8, -9.0                                       # bottega sulla via
XL, DL, DM = -17.4, -33.0, -24.0                                        # muro del laboratorio verso il portico, fine del laboratorio, divisorio
XC, ZC = -21.8, 5.85                                                    # colmo del tetto
ZT = 5.25                                                               # terrazza della bottega
CA = 3.20                                                               # mezza luce del cancello
KX, KD = 0.0, -40.4                                                     # fornace
KZ, R0, R1 = 1.50, 3.30, 2.60                                           # piano della camera, raggi del tamburo
CX, CD = 7.4, -43.2                                                     # ciminiera
falda = lambda x: ZC - (0.411 * (XC - x) if x < XC else 0.221 * (x - XC))   # quota sopra i coppi
PX, PZ = 8.7, 1.42                                                      # centro del primo piatto col galletto (gli altri a multipli di 1,3 m, se no il disegno si sposta)
UX, UD = 12.6, -14.0                                                    # l'ulivo del cortile (e' un arredo: vedi world.json)


@contextmanager
def qui(x, d, gradi=0.0):
    """piano di lavoro con lo zero in (x, d), girato; si puo' usare uno dentro l'altro."""
    prima, a = list(kit.frame), math.radians(gradi)
    cx, cy, ux, uy, nx, ny = prima
    o, c, t = kit.P(x, 0, d), math.cos(a), math.sin(a)
    kit.frame[:] = [o[0], o[1], c * ux - t * nx, c * uy - t * ny, t * ux + c * nx, t * uy + c * ny]
    yield
    kit.frame[:] = prima


# ---- i vasi -----------------------------------------------------------------------------------------------------------
FORME = {
    "pignata": ([(0, .085), (.04, .125), (.13, .155), (.21, .135), (.25, .108), (.28, .122), (.28, .098), (.20, .10)], 2, .20, .15),
    "cutrubbu": ([(0, .08), (.05, .12), (.17, .165), (.27, .13), (.33, .06), (.40, .052), (.42, .066), (.42, .042), (.37, .036)], 1, .30, .11),
    "capasa": ([(0, .13), (.08, .19), (.28, .245), (.44, .21), (.53, .145), (.56, .165), (.59, .165), (.59, .125), (.50, .12)], 2, .42, .24),
    "capasone": ([(0, .20), (.22, .33), (.58, .44), (.86, .40), (1.02, .28), (1.09, .245), (1.15, .285), (1.18, .285), (1.18, .21), (1.0, .20)], 2, .92, .37),
    "limba": ([(0, .15), (.03, .17), (.22, .31), (.26, .335), (.27, .32), (.24, .29), (.07, .15)], 0, 0, 0),
    "ciotola": ([(0, .06), (.02, .065), (.09, .135), (.10, .135), (.09, .12), (.03, .05)], 0, 0, 0),
    "vaso": ([(0, .11), (.02, .115), (.24, .165), (.25, .185), (.30, .185), (.30, .155), (.25, .145)], 0, 0, 0),
    "boccale": ([(0, .06), (.02, .075), (.10, .09), (.17, .065), (.21, .07), (.21, .055), (.15, .05)], 1, .12, .085),
    "pumo": ([(0, .075), (.025, .08), (.05, .045), (.085, .042), (.12, .085), (.18, .115), (.25, .10), (.33, .055), (.39, .012)], 0, 0, 0),
}


def vaso(tipo, mat, x, d, z, k=1.0, az=0.0, seg=10, manici=True):
    """un pezzo di terracotta: profilo tornito con la bocca vera, e i manici."""
    prof, n, zm, rm = FORME[tipo]
    if seg < 10:                                                        # negli scaffali basta la sagoma
        prof = [q for i, q in enumerate(prof) if i != 1 or len(prof) < 8]
        prof = prof[:-1] if tipo not in ("pumo", "limba", "ciotola") else prof
    lathe(mat, x, d, z, prof, k=k, seg=seg)
    if not (n and manici):
        return
    r, h = (0.020 if zm < .5 else 0.030) * k, (0.10 if zm < .5 else 0.16) * k
    with qui(x, d, az):
        for s in ((1, -1) if n == 2 else (1,)):
            b = rm * k
            pts = [(s * (b + 0.75 * h * math.sin(t)), z + zm * k + h * math.cos(t), 0.0) for t in (0.15 + 2.75 * i / 3 for i in range(4))]
            for a, c in zip(pts, pts[1:]):
                tube(mat, a, c, r, seg=3)


def fila(x0, x1, d, z, passo, tipi, tinte, seme, k=1.0, seg=7, storto=0.03, manici=False):
    """una fila di pezzi su una tavola."""
    rnd = random.Random(seme)
    n = max(1, int((x1 - x0) / passo))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        vaso(rnd.choice(tipi), rnd.choice(tinte), x + rnd.uniform(-storto, storto), d + rnd.uniform(-storto, storto), z, k * rnd.uniform(0.92, 1.06), rnd.uniform(0, 180), seg, manici)


def piatto(x, z, d, r, mat=PI, seg=20, s=1):
    """piatto appeso, col fondo dipinto: tesa inclinata e bordo; s = 1 guarda la via."""
    n = seg
    giri = [(r, 0.0), (r, 0.018), (r * 0.94, 0.045), (r * 0.66, 0.018)]
    v = [kit.P(x + q * math.cos(2 * math.pi * i / n), z + q * math.sin(2 * math.pi * i / n), d + s * w) for q, w in giri for i in range(n)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)]
    kit.add(mat, v, f + [list(range(n))[::-1], list(range(3 * n, 4 * n))])


def scaffale(x0, x1, d0, z0, piani, fondo=0.42, passo=0.34, mat=LE):
    """scaffale di tavole: montanti davanti e dietro, ripiani alle quote date."""
    n = max(1, round((x1 - x0) / 2.0))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        for d in (d0 + 0.04, d0 + fondo - 0.04):
            box(mat, x - 0.035, x + 0.035, z0, z0 + piani[-1] + 0.42, d - 0.035, d + 0.035)
    for z in piani:
        box(mat, x0 - 0.05, x1 + 0.05, z0 + z - 0.035, z0 + z, d0, d0 + fondo)


# ---- muri: recinto, cancello, bottega ---------------------------------------------------------------------------------
def copertina(x0, x1, z, d0, d1):
    """cresta del muro a due spioventi, coi coppi."""
    m = (d0 + d1) / 2
    wedge(CP, x0, x1, [(d0 - 0.09, z), (d1 + 0.09, z), (d1 + 0.09, z + 0.05), (m, z + 0.20), (d0 - 0.09, z + 0.05)])


def recinto():
    # muro sulla via, coi piatti murati
    for a, b in ((XB1, -CA - 0.75), (CA + 0.75, 26.6)):
        box(TF, a, b, -0.60, 2.35, -0.45, 0.0)
        box(TF, a, b, -0.60, 0.42, -0.50, 0.05)
        copertina(a, b, 2.35, -0.45, 0.0)
    for k in (0, 4, 8, 12):
        x = PX + 1.3 * k
        if x < 26:
            giro_parete(CM, x, PZ, 0.0, 0.68, 0.80, 0.05)
            piatto(x, PZ, 0.0, 0.67)
    # muri di mezzogiorno e di fondo
    box(TF, XB0 + 0.05, XB0 + 0.50, -0.60, 2.35, -45.95, DL)
    box(TF, XB0 + 0.05, 12.6, -0.60, 2.35, -45.95, -45.50)
    copertina(XB0 + 0.05, 12.6, 2.35, -45.95, -45.50)
    prism_d(CP, [(XB0 - 0.04, 2.35), (XB0 + 0.59, 2.35), (XB0 + 0.59, 2.40), (XB0 + 0.275, 2.55), (XB0 - 0.04, 2.40)], -45.9, DL + 0.02)
    # cancello: pilastri coi pumi, la tabella appesa fra i due, le ante aperte dentro
    for s in (-1, 1):
        x = s * (CA + 0.375)
        box(TF, x - 0.40, x + 0.40, -0.60, 3.75, -0.62, 0.18)
        box(CM, x - 0.46, x + 0.46, -0.02, 0.40, -0.68, 0.24)
        for z, p in ((3.75, 0.10), (3.87, 0.05)):
            box(CM, x - 0.40 - p, x + 0.40 + p, z, z + 0.12, -0.62 - p, 0.18 + p)
        pumo(x, -0.22, 3.99, 2.6)
        # le ante di ferro
        with qui(s * CA, -0.62, 90):
            for u in np.linspace(0.05, 3.05, 13):
                tube(FE, (u, 0.12, 0), (u, 2.15 + 0.45 * math.sin(math.pi * (u / 3.1) * 0.5), 0), 0.016, seg=5)
            for z in (0.12, 1.05, 2.05):
                box(FE, 0.0, 3.10, z - 0.025, z + 0.025, -0.02, 0.02)
            for a, b in zip(range(8), range(1, 9)):
                q = lambda t: (3.1 * t / 8, 2.15 + 0.45 * math.sin(math.pi * t / 16), 0)
                tube(FE, q(a), q(b), 0.022, seg=5)
            for u in (0.0, 3.10):
                box(FE, u - 0.03, u + 0.03, 0.06, 2.2 if u == 0 else 2.65, -0.03, 0.03)
    z = 4.55
    for zz in (z - 0.02, z + 0.62):
        tube(FE, (-CA - 0.1, zz if zz > z else z - 0.02, -0.22), (CA + 0.1, zz if zz > z else z - 0.02, -0.22), 0.035, seg=6)
    for s in (-1, 1):
        tube(FE, (s * (CA + 0.12), 3.6, -0.22), (s * (CA + 0.12), z + 0.66, -0.22), 0.04, seg=6)
    box(MJ, -2.30, 2.30, z + 0.02, z + 0.58, -0.26, -0.18)
    box(IF, -2.36, 2.36, z - 0.03, z + 0.02, -0.28, -0.16)
    box(IF, -2.36, 2.36, z + 0.58, z + 0.63, -0.28, -0.16)
    kit.inscription("ANTICA FORNACE", -2.05, 2.05, z + 0.30, 0.32, -0.174, LT, 2)
    # soglia e passo carraio
    box(CM, -CA, CA, -0.40, 0.03, -0.62, 0.50)


def fascia(mat, x, z, a, b, t, d0, d1, n=16):
    """ghiera ad arco tutta d'un pezzo (kit.arch_band la fa a pezzetti, che da lontano spariscono)."""
    fuori, dentro = arc_pts(x, z, a, b, 0, math.pi, n), arc_pts(x, z, a - t, b - t, 0, math.pi, n)
    v = [kit.P(p, q, d) for o, i in zip(fuori, dentro) for (p, q), d in ((o, d0), (o, d1), (i, d1), (i, d0))]
    f = [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for j in range(n) for k in range(4)]
    kit.add(mat, v, f + [[3, 2, 1, 0], [4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3]])


def giro_parete(mat, x, z, d, r0, r1, sp, seg=20):
    """cornice tonda sul muro."""
    prof = [(r0, 0.0), (r1, 0.0), (r1, sp), (r0, sp)]
    n = seg
    v = [kit.P(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n), d - 0.01 + w) for i in range(n) for r, w in prof]
    kit.add(mat, v, [[i * 4 + k, ((i + 1) % n) * 4 + k, ((i + 1) % n) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4] for i in range(n) for k in range(4)])


def prism_d(mat, outline, d0, d1):
    prism(mat, outline, d0, d1)


def pumo(x, d, z, k, mat=SV):
    """il bocciolo portafortuna, con le foglie d'acanto attorno."""
    lathe(SC, x, d, z, [(0, .10), (.03, .105), (.05, .06), (.09, .055), (.115, .09)], k=k, seg=14)
    lathe(mat, x, d, z, [(.11, .07), (.16, .108), (.23, .112), (.31, .075), (.39, .012)], k=k, seg=14)
    for i in range(6):
        a = math.pi * i / 3
        with qui(x + 0.075 * k * math.cos(a), d + 0.075 * k * math.sin(a), 90 - math.degrees(a)):
            q = lambda u, z_, w: (u * k, z + z_ * k, w * k)
            pt = [q(-.03, .10, .02), q(.03, .10, .02), q(.045, .17, .05), q(0, .245, .085), q(-.045, .17, .05)]
            dietro = [(a_, b_, c_ - .02 * k) for a_, b_, c_ in pt]
            v = [kit.P(*p) for p in pt + dietro]
            kit.add(SC, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i_, (i_ + 1) % 5 + 0, 5 + (i_ + 1) % 5, 5 + i_] for i_ in range(5)])


def vano(x, w, z0, zi, n=10):
    """apertura ad arco, contorno antiorario."""
    return [(x - w, z0), (x + w, z0), (x + w, zi)] + arc_pts(x, zi, w, w, 0, math.pi, n)[1:-1] + [(x - w, zi)]


XP = (XB0 + XB1) / 2                                                    # asse della facciata: porta al centro
XV = -18.1                                                             # arcone fra la sala grande e la piccola: lontano dalla porta


def bottega():
    x0, x1, t = XB0, XB1, 0.42
    top = ZT + 0.90
    porta, fin = vano(XP, 0.90, 0.02, 2.15), [vano(XP + s * 3.9, 1.05, 0.72, 2.05) for s in (-1, 1)]
    scultura.solido(IN, [(x0, -0.60), (x1, -0.60), (x1, top), (x0, top)], [(porta, None)] + [(f, None) for f in fin], -t, 0.0)
    # dietro: porta del laboratorio, porta sul portico
    pl, pp = vano(-22.4, 0.75, 0.02, 2.05), vano(-15.75, 0.70, 0.02, 2.05)
    scultura.solido(IN, [(x0, -0.60), (x1, -0.60), (x1, top), (x0, top)], [(pl, None), (pp, None)], DB, DB + 0.40)
    for a in (x0, x1 - 0.40):
        box(IN, a, a + 0.40, -0.60, top, DB + 0.40, -t)
    # zoccolo, fasce, cornicione
    for a, b in ((x0 - 0.05, XP - 1.12), (XP + 1.12, x1 + 0.05)):
        box(TF, a, b, -0.60, 0.55, -0.02, 0.06)
    wedge(CM, x0 - 0.14, x1 + 0.14, [(-0.02, ZT - 0.16), (0.05, ZT - 0.16), (0.16, ZT + 0.02), (0.16, ZT + 0.10), (-0.02, ZT + 0.10)])
    for a, b, c, e in ((x0 - 0.06, x1 + 0.06, -t - 0.05, 0.07), (x0 - 0.06, x1 + 0.06, DB - 0.05, DB + 0.45), (x0 - 0.06, x0 + 0.45, DB + 0.45, -t - 0.05), (x1 - 0.45, x1 + 0.06, DB + 0.45, -t - 0.05)):
        box(CM, a, b, top, top + 0.09, c, e)
    for s in (-1, 1):                                                   # paraste d'angolo
        a = sorted((XP + s * 6.10, XP + s * 5.50))
        box(CM, a[0], a[1], 0.55, ZT - 0.16, -0.02, 0.055)
        pumo(XP + s * 5.85, -0.2, top + 0.09, 2.0, SM)
    pumo(XP, -0.2, top + 0.09, 2.4)
    # contorni
    for x, w, z, zi in [(XP, 0.90, 0.02, 2.15)] + [(XP + s * 3.9, 1.05, 0.72, 2.05) for s in (-1, 1)]:
        for s in (-1, 1):
            box(CM, *sorted((x + s * w, x + s * (w + 0.24))), z, zi, -0.02, 0.07)
        fascia(CM, x, zi, w + 0.24, w + 0.24, 0.24, -0.02, 0.07, 12)
        prism(CM, [(x - 0.13, zi + w - 0.03), (x + 0.13, zi + w - 0.03), (x + 0.18, zi + w + 0.36), (x - 0.18, zi + w + 0.36)], -0.02, 0.12)
        if z > 0.5:
            box(CM, x - w - 0.34, x + w + 0.34, z - 0.12, z, -0.02, 0.17)
    # la scritta su piastrelle, e i piatti ai lati
    box(MJ, XP - 2.05, XP + 2.05, 3.92, 4.62, -0.01, 0.045)
    for a, b, c, e in ((-2.13, 2.13, 3.84, 3.92), (-2.13, 2.13, 4.62, 4.70), (-2.13, -2.05, 3.92, 4.62), (2.05, 2.13, 3.92, 4.62)):
        box(SV, XP + a, XP + b, c, e, -0.01, 0.06)
    kit.inscription("CERAMICHE", XP - 1.75, XP + 1.75, 4.27, 0.42, 0.052, LT, 2)
    for k in (-19, -25):
        piatto(PX + 1.3 * k, PZ + 2.6, 0.0, 0.50)
    fianchi()
    # infissi: porta aperta dentro, telai delle vetrine
    for s in (-1, 1):
        with qui(XP + s * 0.90, -t, 90):
            box(IF, 0.02, 0.90, 0.07, 2.15, -0.03, 0.03)
            for a, b in ((0.22, 0.95), (1.12, 1.98)):
                box(IF, 0.14, 0.78, a, b, -0.045, 0.045)
        x = XP + s * 3.9
        box(IF, x - 0.03, x + 0.03, 0.72, 3.08, -0.28, -0.22)
        box(IF, x - 1.05, x + 1.05, 2.02, 2.08, -0.28, -0.22)
        for u in (-1.02, 0.98):
            box(IF, x + u, x + u + 0.04, 0.72, 2.05, -0.28, -0.22)
        box(IF, x - 1.05, x + 1.05, 0.72, 0.77, -0.28, -0.22)
    # volte: la sala grande e quella piccola del portico, con l'arcone in mezzo
    a0, a1 = x0 + 0.40, x1 - 0.40
    for a, b in ((a0, XV - 0.30), (XV + 0.30, a1)):
        scultura.volta_stella(IN, a, b, DB + 0.40, -t, 2.95, ZT, H=1.75, h=1.35)
    dm, r = (DB + 0.40 - t) / 2, (-t - DB - 0.40) / 2 - 0.50
    with qui(XV + 0.30, dm, 90):
        w = r + 0.50
        for s in (-1, 1):
            box(TF, *sorted((s * r, s * w)), 0.0, 1.45, -0.60, 0.0)
        box(CM, -w, -r + 0.06, 1.35, 1.47, -0.64, 0.04)
        box(CM, r - 0.06, w, 1.35, 1.47, -0.64, 0.04)
        arco_basso(TF, 0.0, 1.47, r, 2.55, -w, w, ZT, -0.60, 0.0)
    box(CZ, x0 + 0.3, x1 - 0.3, -0.30, PV, DB + 0.02, -0.02)
    box(IN, x0 + 0.3, x1 - 0.3, ZT - 0.02, ZT + 0.05, DB + 0.3, -0.3)
    dentro_bottega()


def fianchi():
    """i due lati della bottega: zoccolo, cornicione, piatti murati e il pluviale di terracotta."""
    for x, g in ((XB1, 90), (XB0, -90)):
        with qui(x, DB / 2, g):
            m = -DB / 2
            fuori = (-m + 0.45, m) if g > 0 else (-m, m)                # verso la via parte il muro del recinto
            box(TF, fuori[0], fuori[1], -0.60, 0.55, -0.02, 0.06)
            wedge(CM, -m - 0.10, m + 0.05, [(-0.02, ZT - 0.16), (0.05, ZT - 0.16), (0.16, ZT + 0.02), (0.16, ZT + 0.10), (-0.02, ZT + 0.10)])
            if g < 0:
                continue
            for k in range(5):
                piatto(-m - PX % 1.3 + 1.3 * (k + 1) + 2 * (PX % 1.3), PZ + 1.3 * (2 - k % 2), 0.0, 0.52)
            for i in range(9):
                lathe(T1, m - 0.45, 0.10, 0.02 + 0.56 * i, [(0, 0.062), (0.50, 0.066), (0.52, 0.082), (0.58, 0.082)], seg=8)


def arco_basso(mat, xc, zs, a, b, x0, x1, zt, d0, d1, n=14):
    """muro con un arco ellittico aperto in mezzo."""
    for p, q in ((x0, xc - a), (xc + a, x1)):
        box(mat, p, q, zs, zt, d0, d1)
    pts = arc_pts(xc, zs, a, b, 0, math.pi, n)
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        prism(mat, [(xa, za), (xb, zb), (xb, zt), (xa, zt)], d0, d1)


def dentro_bottega():
    smalti, d0 = (SM, SV, SC, T1), DB + 0.42
    # le due vetrine: palchetti coi pezzi belli
    for s in (-1, 1):
        x = XP + s * 3.9
        box(LE, x - 1.15, x + 1.15, 0.62, 0.68, -1.05, -0.44)
        for u in (-1.05, 1.05):
            box(LE, x + u - 0.04, x + u + 0.04, 0.0, 0.62, -1.0, -0.92)
        for u, tipo, m, k in ((-0.80, "cutrubbu", SM, 1.0), (-0.38, "capasa", SV, 0.80), (0.10, "pumo", SC, 1.3), (0.48, "boccale", T1, 1.3), (0.82, "cutrubbu", SV, 0.95)):
            vaso(tipo, m, x + u * s, -0.72, 0.68, k, 30, 12)
    # scaffali sul fondo, fra le due porte, e sui fianchi
    scaffale(-21.4, -18.6, d0, PV, (0.40, 0.90, 1.40, 1.90))
    for i, z in enumerate((0.40, 0.90, 1.40, 1.90)):
        fila(-21.35, -18.65, d0 + 0.21, PV + z, 0.42, ("pignata", "boccale", "ciotola") if i % 2 else ("cutrubbu", "pignata"), smalti, 50 + i, 1.0)
    for lato, gr in ((XB0 + 0.40, 90), (XB1 - 0.40, -90)):
        dm = -4.9
        with qui(lato, dm, gr):
            scaffale(-1.9, 1.9, 0.0, PV, (0.45, 1.00, 1.55))
            for i, z in enumerate((0.45, 1.00, 1.55)):
                fila(-1.85, 1.85, 0.21, PV + z, 0.46, ("vaso", "limba", "ciotola") if i == 0 else ("cutrubbu", "pignata", "vaso"), smalti, 70 + i + int(lato), 1.05)
            for k, u in enumerate((-1.5, -0.75, 0.0, 0.75, 1.5)):
                piatto(u, PV + 2.45 + 0.12 * (k % 2), 0.0, 0.27, (SC, SV, SM)[k % 3], 14)
    # banco con la carta da imballo, e i vasi grandi per terra
    box(LE, -24.6, -22.9, PV, 0.92, -4.1, -3.4)
    box(LS, -24.7, -22.8, 0.92, 0.98, -4.2, -3.3)
    vaso("boccale", SM, -24.4, -3.6, 0.98, 1.0, 0)
    box(SC, -23.9, -23.3, 0.98, 1.02, -3.95, -3.5)
    for x, d, m, k in ((-17.3, -1.35, T2, 0.95), (-14.85, -7.0, T1, 0.80), (-24.9, -1.5, T1, 0.95), (-14.8, -8.0, T2, 0.85)):
        vaso("capasone", m, x, d, PV, k, 25, 16)
    lathe(LS, -16.0, -4.4, PV, [(0, 0.26), (0.05, 0.26), (0.08, 0.05), (0.66, 0.05), (0.70, 0.52), (0.75, 0.52)], seg=18)       # tavolino tondo
    for a in range(5):
        vaso(("pumo", "ciotola", "boccale", "pumo", "ciotola")[a], smalti[a % 4], -16.0 + 0.32 * math.cos(1.257 * a), -4.4 + 0.32 * math.sin(1.257 * a), PV + 0.75, 0.8, 40 * a, 10)


# ---- laboratorio, portico, tetto --------------------------------------------------------------------------------------
BAIE = [(-10.0 + 4.0 * k) for k in range(6)]


def laboratorio():
    dm = (DB + DL) / 2
    # muro di mezzogiorno con le finestre alte, muro verso il portico con le porte
    with qui(XB0 + 0.45, dm, 90):                                       # u = dm - d
        zt = falda(XB0 + 0.2) - 0.16
        f = [[(u - 0.55, 1.55), (u + 0.55, 1.55), (u + 0.55, 2.55), (u - 0.55, 2.55)] for u in (-9.0, -4.6, -0.2, 6.0, 9.6)]
        scultura.solido(TF, [(-12.0, -0.60), (12.0, -0.60), (12.0, zt), (-12.0, zt)], [(c, None) for c in f], -0.45, 0.0)
        for c in f:
            for k in range(1, 4):
                u = c[0][0] + 1.1 * k / 4
                tube(FE, (u, 1.53, -0.22), (u, 2.57, -0.22), 0.012, seg=4)
            box(CM, c[0][0] - 0.12, c[1][0] + 0.12, 1.44, 1.55, -0.50, -0.02)
    with qui(XL + 0.40, dm, 90):
        zt = falda(XL + 0.40) - 0.16
        porte = [vano(-7.0, 1.10, 0.02, 1.90), vano(7.6, 1.10, 0.02, 1.90)]
        fin = [vano(u, 0.70, 1.0, 1.95) for u in (-10.4, -3.2, 0.4, 3.0 + 1.0)]
        scultura.solido(IN, [(-12.0, -0.60), (11.59, -0.60), (11.59, zt), (-12.0, zt)], [(c, None) for c in porte + fin], -0.40, 0.0)
        for u, w, z, zi in ((-7.0, 1.10, 0.02, 1.90), (7.6, 1.10, 0.02, 1.90), (-10.4, 0.70, 1.0, 1.95), (-3.2, 0.70, 1.0, 1.95), (0.4, 0.70, 1.0, 1.95), (4.0, 0.70, 1.0, 1.95)):
            fascia(TF, u, zi, w + 0.20, w + 0.20, 0.20, -0.02, 0.05, 10)
            for s in (-1, 1):
                box(TF, *sorted((u + s * w, u + s * (w + 0.20))), z, zi, -0.02, 0.05)
            if z > 0.5:
                box(TF, u - w - 0.26, u + w + 0.26, z - 0.10, z, -0.02, 0.10)
                for k in range(1, 5):
                    a = u - w + 2 * w * k / 5
                    tube(FE, (a, 0.99, -0.20), (a, zi + math.sqrt(max(0, w * w - (a - u) ** 2)) + 0.01, -0.20), 0.012, seg=4)
    # testata in fondo e divisorio, fino sotto il tetto
    prof = [(XB0, falda(XB0) - 0.16), (XC, ZC - 0.16), (XB1 + 0.0, falda(XB1) - 0.16)]
    testa = [(XB0, -0.60), (XB1, -0.60)] + prof[::-1]
    scultura.solido(TF, testa, [(vano(-15.6, 1.05, 0.02, 1.95), None), ([(-22.3, 1.7), (-21.3, 1.7), (-21.3, 2.9), (-22.3, 2.9)], None)], DL, DL + 0.42)
    z = lambda x: falda(x) - 0.17
    scultura.solido(IN, [(XB0 + 0.44, 0.0), (XL + 0.01, 0.0), (XL + 0.01, z(XL)), (XC, z(XC)), (XB0 + 0.44, z(XB0 + 0.44))], [(vano(-21.6, 1.35, 0.03, 1.85, 12), None)], DM - 0.18, DM + 0.18)
    # arcata del portico
    with qui(XB1, dm, 90):
        zi, r, zt = 1.80, 1.60, falda(XB1) - 0.14
        for u in [-12.0 + 4.0 * k for k in range(7)]:
            a, b = max(-12.0, u - 0.40), min(12.0, u + 0.40)
            box(TF, a, b, -0.60, zi, -0.50, 0.0)
            box(CM, a - 0.04, b + 0.04, zi - 0.13, zi + 0.01, -0.54, 0.04)
            box(CM, a - 0.05, b + 0.05, -0.02, 0.32, -0.55, 0.05)
        for u in BAIE:
            scultura.arco_muro(TF, u, zi, r, u - 2.0, u + 2.0, zt, -0.50, 0.0, 12)
            fascia(CM, u, zi, r + 0.20, r + 0.20, 0.20, -0.02, 0.04, 12)
    box(CZ, XB0 + 0.4, XB1 + 0.05, -0.30, PV, DL + 0.05, DB + 0.02)
    tetto()


def tetto():
    x0, x1, d0, d1 = XB0 - 0.32, XB1 + 0.52, DL - 0.30, DB
    for a, b in ((x0, XC), (XC, x1)):
        q = lambda x, g: (x, falda(x) + g)
        prism(CN, [q(a, -0.15), q(b, -0.15), q(b, -0.11), q(a, -0.11)], d0 + 0.05, d1)                              # canne sotto
        prism(CP, [q(a, -0.11), q(b, -0.11), q(b, -0.03), q(a, -0.03)], d0, d1)
        n = int((d1 - d0) / 0.30)
        for i in range(n):                                                                                         # i coppi, uno accanto all'altro lungo la falda
            d = d0 + (i + 0.5) * (d1 - d0) / n
            r = 0.095
            sez = [(-r, -0.04), (-r * 0.62, 0.045), (r * 0.62, 0.045), (r, -0.04)]
            v = [kit.P(x, falda(x) + z, d + w) for x in (a - (0.05 if a == x0 else 0), b + (0.05 if b == x1 else 0)) for w, z in sez]
            kit.add(CP, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4] for k in range(4)])
    wedge(CP, XC - 0.16, XC + 0.16, [(d0 - 0.03, ZC - 0.04), (d1, ZC - 0.04), (d1, ZC + 0.10), (d0 - 0.03, ZC + 0.10)])
    # capriate e travi
    for d in (-12.0, -15.0, -18.0, -21.0, -26.8, -29.8):
        for s, xe in ((-1, XB0 + 0.45), (1, XL)):
            tube(LS, (XC, ZC - 0.27, d), (xe, falda(xe) - 0.27, d), 0.09, seg=6)
        z = falda(XB0 + 0.45) - 0.42
        box(LS, XB0 + 0.30, XL + 0.05, z - 0.20, z, d - 0.09, d + 0.09)
        box(LS, XC - 0.08, XC + 0.08, z, ZC - 0.25, d - 0.08, d + 0.08)
        for s in (-1, 1):
            tube(LS, (XC + s * 0.05, z + 0.12, d), (XC + s * 1.5, falda(XC + s * 1.5) - 0.32, d), 0.055, seg=5)
    for u in range(12):                                                                                            # travetti del portico
        d = DB - 1.0 - 2.0 * u
        a, b = XL + 0.38, XB1 - 0.02
        tube(LS, (a, falda(a) - 0.22, d), (b, falda(b) - 0.22, d), 0.06, seg=5)


def tornio(x, d, az, pezzo, h=1.0):
    """tornio a pedale: ruota grande in basso da spingere col piede, piattello in alto, panca e bacinella."""
    with qui(x, d, az):
        lathe(LS, 0, 0, PV, [(0.10, 0.50), (0.17, 0.50)], seg=18)
        cyl(LS, 0, 0, PV + 0.02, 0.80, 0.045, seg=8)
        lathe(LE, 0, 0, 0.80, [(0, 0.17), (0.04, 0.17)], seg=14)
        for a, b in ((-0.68, -0.60), (0.60, 0.68)):
            for c in (-0.55, 0.42):
                box(LS, a, b, PV, 0.80, c, c + 0.08)
            box(LS, a, b, 0.62, 0.70, -0.55, 0.50)
        for u0, u1, w0, w1 in ((-0.74, -0.24, -0.30, 0.54), (0.24, 0.74, -0.30, 0.54), (-0.24, 0.24, 0.24, 0.54)):
            box(LE, u0, u1, 0.70, 0.745, w0, w1)
        box(LE, -0.72, 0.72, 0.62, 0.665, -0.66, -0.36)
        vaso(pezzo, AB, 0, 0, 0.84, h, 0, 14, False)
        lathe(T1, 0.52, 0.10, 0.745, [(0, 0.09), (0.09, 0.14), (0.09, 0.12), (0.07, 0.11)], seg=10)
        lathe(AB, -0.50, 0.22, 0.745, [(0, 0.13), (0.10, 0.12), (0.20, 0.06), (0.23, 0.02)], seg=9)


def dentro_laboratorio():
    x0 = XB0 + 0.45
    # i torni in fila sotto le finestre
    for k, (d, p, h) in enumerate(((-11.4, "cutrubbu", 1.0), (-14.0, "capasa", 0.8), (-16.6, "limba", 0.9), (-19.2, "pignata", 1.15))):
        tornio(x0 + 1.05, d, 90, p, h)
    # tavole coi pezzi freschi, su cavalletti, in mezzo
    for d in (-12.6, -17.0):
        for z in (0.55, 1.15, 1.75):
            for u in (0.0, 0.34):
                box(LE, -20.6, -18.4, z - 0.035, z, d - 0.33 + u, d - 0.05 + u)
            fila(-20.55, -18.45, d - 0.19, z, 0.36, ("pignata", "cutrubbu", "boccale"), (AC, AC, T2), int(-d * 10 + z * 7), 0.86)
            fila(-20.55, -18.45, d + 0.15, z, 0.40, ("ciotola", "pignata", "vaso"), (AC, AB, AC), int(-d * 11 + z * 9), 0.86)
        for x in (-20.55, -19.5, -18.45):
            for w in (-0.36, 0.32):
                box(LS, x - 0.035, x + 0.035, PV, 2.25, d + w - 0.035, d + w + 0.035)
            for z in (0.55, 1.15, 1.75):
                box(LS, x - 0.03, x + 0.03, z - 0.10, z - 0.035, d - 0.36, d + 0.32)
    # banco per battere la creta, coi pani
    box(LS, -20.6, -18.4, 0.72, 0.84, -21.9, -20.9)
    for x in (-20.45, -18.55):
        for d in (-21.8, -21.0):
            box(LS, x - 0.07, x + 0.07, PV, 0.72, d - 0.07, d + 0.07)
    for x, d, z in ((-20.2, -21.6, 0.84), (-19.8, -21.6, 0.84), (-20.0, -21.6, 1.06), (-20.2, -21.2, 0.84)):
        box(AB, x - 0.18, x + 0.18, z, z + 0.21, d - 0.15, d + 0.15)
    lathe(AB, -19.0, -21.4, 0.84, [(0, 0.24), (0.09, 0.22), (0.17, 0.13), (0.20, 0.04)], seg=11)
    tube(LE, (-18.75, 0.88, -21.15), (-18.45, 0.90, -21.55), 0.035, seg=6)
    cumulo(AB, x0 + 0.95, -22.7, 0.85, 0.70, PV, 0.75, 5, 9, 7, 0.55)                                              # la creta pronta, sotto i sacchi umidi
    # attrezzi appesi al muro del portico
    with qui(XL, -20.4, -90):
        box(LE, -0.9, 0.9, 1.62, 1.70, 0.0, 0.05)
        for k, u in enumerate((-0.75, -0.45, -0.15, 0.2, 0.55)):
            tube(LE, (u, 1.60, 0.05), (u, 1.60 - 0.22 - 0.05 * (k % 3), 0.05), 0.014, seg=5)
            box(FE if k % 2 else LE, u - 0.035, u + 0.035, 1.18 - 0.05 * (k % 3), 1.38 - 0.05 * (k % 3), 0.035, 0.055)
    # essiccatoio: scaffali su due lati e i capasoni crudi in mezzo
    with qui(x0, -28.3, 90):
        scaffale(-3.6, 3.6, 0.02, PV, (0.35, 0.95, 1.55), 0.55)
        for i, z in enumerate((0.35, 0.95, 1.55)):
            fila(-3.55, 3.55, 0.28, PV + z, 0.52, ("capasa", "limba", "vaso") if i < 2 else ("pignata", "cutrubbu"), (AC, T2, AC), 90 + i, 0.84)
    for d in (-26.4, -29.2):                                            # tavole basse in mezzo, coi pezzi da girare ogni giorno
        for w in (-0.42, 0.02):
            box(LE, -22.9, -19.7, 0.50, 0.54, d + w, d + w + 0.38)
        for x in (-22.6, -20.0):
            box(LS, x - 0.05, x + 0.05, 0.40, 0.50, d - 0.42, d + 0.40)
            for w in (-0.36, 0.34):
                box(LS, x - 0.04, x + 0.04, PV, 0.40, d + w - 0.04, d + w + 0.04)
        fila(-22.8, -19.8, d - 0.22, 0.54, 0.64, ("limba",) if d < -28 else ("capasa",), (AC, AC, AB), int(-d), 0.92)
        fila(-22.8, -19.8, d + 0.21, 0.54, 0.46, ("pignata", "cutrubbu"), (AC, T2), int(-d) + 1, 0.95)
    for x, d, k in ((-22.6, -31.6, 0.98), (-21.5, -31.8, 1.04), (-20.4, -31.6, 0.95), (-19.3, -31.8, 1.0), (-24.6, -31.9, 0.9), (-18.4, -31.5, 0.85)):
        vaso("capasone", AC if k > 0.92 else T2, x, d, PV, k, 90 * k * 7, 14)


# ---- fornace e ciminiera ----------------------------------------------------------------------------------------------
def tamburo():
    """la camera dei vasi: muro tondo rastremato con la porta ad arco verso il cortile."""
    P0_, step = math.pi / 2, math.radians(12)                           # la porta guarda la via (+d)
    m, zi, ha = math.radians(12), KZ + 1.62, 0.62                       # mezza larghezza della porta, imposta, freccia dell'arco
    ang = [P0_ + m + step * i for i in range(29)]                       # muro pieno: da un lato all'altro della porta
    ang[-1] = P0_ - m + 2 * math.pi
    zt = 5.25
    porta = [P0_ - m + 2 * m * i / 8 for i in range(9)]
    alto = lambda a: zi + ha * math.sqrt(max(0.0, 1 - ((a - P0_) / m) ** 2))
    re = lambda z: R0 - 0.20 * (z - KZ) / (zt - KZ)
    q = lambda a, r, z: kit.P(KX + r * math.cos(a), z, KD + r * math.sin(a))
    for fuori, mat in ((True, TF), (False, CF)):                        # due gusci coi vertici in comune: il foglio di dentro (CF) lo giro io verso la camera
        v, f, posto = [], [], {}
        r = re if fuori else (lambda z: R1)

        def n(a, z):
            c = tuple(round(k, 4) for k in q(a, r(z), z))
            if c not in posto:
                posto[c] = len(v)
                v.append(q(a, r(z), z))
            return posto[c]
        for a, b in zip(ang, ang[1:]):
            f += [[n(a, z0), n(b, z0), n(b, z1), n(a, z1)] for z0, z1 in ((KZ - 0.05, zi), (zi, zt))]           # una riga in piu' all'imposta, perche' i pezzi combacino
        f += [[n(a, alto(a)), n(b, alto(b)), n(b, zt), n(a, zt)] for a, b in zip(porta, porta[1:])]
        kit.add(mat, v, f if not fuori else [h[::-1] for h in f])
    # mazzetta e intradosso della porta: una fascia chiusa, incassata nel muro
    v, giro_ = [], [(P0_ + m, KZ - 0.05)] + [(a, alto(a)) for a in porta[::-1]] + [(P0_ - m, KZ - 0.05)]
    for a, z in giro_:
        t = (a - P0_) / m
        a1, z1 = a + 0.02 * t, z + (0.0 if z < KZ else 0.05 * (1 - t * t))
        v += [q(a, re(z) - 0.002, z), q(a, R1 + 0.002, z), q(a1, R1 + 0.002, z1), q(a1, re(z1) - 0.002, z1)]
    k_ = len(giro_)
    f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(k_ - 1) for k in range(4)]
    kit.add(MT, v, f + [[3, 2, 1, 0], [4 * k_ - 4, 4 * k_ - 3, 4 * k_ - 2, 4 * k_ - 1]])
    giro(CM, KX, KD, [(R1 - 0.02, zt - 0.04), (re(zt) + 0.05, zt - 0.10), (re(zt) + 0.20, zt + 0.02), (re(zt) + 0.20, zt + 0.12), (R1 - 0.02, zt + 0.12)], 32)
    # cupola con gli sfiati
    est = [(3.12 * math.cos(t), zt + 0.10 + 1.62 * math.sin(t)) for t in (math.radians(g) for g in (0, 14, 28, 42, 56, 70, 80))]
    inn = [(2.62 * math.cos(t), zt + 0.10 + 1.30 * math.sin(t)) for t in (math.radians(g) for g in (78, 56, 30, 0))]
    giro(MT, KX, KD, est + inn, 30)
    giro(TF, KX, KD, [(0.46, zt + 1.55), (0.66, zt + 1.55), (0.62, zt + 2.05), (0.46, zt + 2.05)], 16)
    giro(CM, KX, KD, [(0.42, zt + 2.05), (0.72, zt + 2.05), (0.72, zt + 2.14), (0.42, zt + 2.14)], 16)
    lathe(FU, KX, KD, zt + 1.98, [(0, 0.47), (0.03, 0.47)], seg=16)
    for g in (30, 90, 150, 210, 270, 330):
        a = math.radians(g)
        r, z = 3.12 * math.cos(math.radians(35)), zt + 0.10 + 1.62 * math.sin(math.radians(35))
        lathe(T3, KX + r * math.cos(a), KD + r * math.sin(a), z - 0.10, [(0, 0.17), (0.36, 0.14), (0.38, 0.17), (0.42, 0.17), (0.42, 0.10), (0.30, 0.10)], seg=10)
    # cerchi di ferro coi tenditori
    for z in (4.05, 4.85):
        r = re(z)
        giro(BU, KX, KD, [(r - 0.03, z), (r + 0.025, z), (r + 0.025, z + 0.09), (r - 0.03, z + 0.09)], 32)
        for g in (60, 200, 320):
            with qui(KX + r * math.cos(math.radians(g)), KD + r * math.sin(math.radians(g)), 90 - g):
                box(FE, -0.13, 0.13, z - 0.03, z + 0.12, -0.02, 0.09)
    # ghiera di mattoni attorno alla porta
    r = re(3.0)
    pts = [(P0_ - m, KZ), (P0_ - m, zi)] + [(a, alto(a)) for a in porta] + [(P0_ + m, zi), (P0_ + m, KZ)]
    largo = lambda i: math.radians(4.2)
    v, f = [], []
    n = len(pts)
    for i, (a, z) in enumerate(pts):
        if z <= zi + 1e-6 and (i < 2 or i > n - 3):
            e = (a + (largo(i) if a > P0_ else -largo(i)), z)
        else:
            t = (a - P0_) / m
            e = (P0_ + (m + largo(i)) * t, zi + (ha + 0.24) * math.sqrt(max(0.0, 1 - t * t)))
        for (aa, zz), w in (((a, z), -0.02), ((a, z), 0.05), (e, 0.05), (e, -0.02)):
            v.append(q(aa, re(zz) + w, zz))
    for i in range(n - 1):
        if pts[i] == pts[i + 1]:
            continue
        f += [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for k in range(4)]
    f += [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]
    kit.add(MT, v, f)


BX0, BX1, BD0, BD1 = KX - 4.1, KX + 4.1, KD - 3.9, KD + 4.9             # il basamento
FX = KX - 1.25                                                          # bocca del fuoco
SX0, SX1 = KX + 1.15, KX + 2.75                                         # scala che sale alla camera


def fornace():
    d1 = BD1
    bw, bz = 0.68, 0.46                                                 # mezza luce e imposta della bocca
    bocca = vano(FX, bw, 0.02, bz, 12)
    scultura.solido(TF, [(BX0, -0.60), (BX1, -0.60), (BX1, KZ - 0.10), (BX0, KZ - 0.10)], [(bocca, d1 - 1.55)], d1 - 1.70, d1)
    box(TF, BX0, BX1, -0.60, KZ - 0.10, BD0, d1 - 1.70)
    box(CM, BX0 - 0.10, BX1 + 0.10, KZ - 0.10, KZ, BD0 - 0.10, d1 + 0.10)
    for a, b in ((BX0 - 0.05, FX - bw - 0.22), (FX + bw + 0.22, SX0)):
        box(TF, a, b, -0.60, 0.36, d1 - 0.02, d1 + 0.05)
    fascia(MT, FX, bz, bw + 0.22, bw + 0.22, 0.22, d1 - 0.02, d1 + 0.06, 13)
    for s in (-1, 1):
        box(MT, *sorted((FX + s * bw, FX + s * (bw + 0.22))), 0.0, bz, d1 - 0.02, d1 + 0.06)
    # dentro la bocca: nero, brace, ceppi, fiamme
    d = d1 - 1.55
    prism(FU, vano(FX, bw - 0.004, 0.03, bz, 12), d - 0.02, d + 0.02)
    fascia(FU, FX, bz, bw + 0.005, bw + 0.005, 0.025, d, d1 - 0.22, 12)
    for s in (-1, 1):
        box(FU, *sorted((FX + s * (bw - 0.02), FX + s * (bw + 0.005))), 0.02, bz, d, d1 - 0.22)
    cumulo(BR, FX, d + 0.75, 0.58, 0.55, 0.02, 0.20, 3, 9, 7)
    for a, b, r in (((-0.45, 0.16, 0.35), (0.35, 0.30, 0.95), 0.075), ((0.42, 0.15, 0.40), (-0.20, 0.34, 1.05), 0.065), ((-0.1, 0.30, 0.25), (0.05, 0.26, 1.30), 0.07)):
        tube(LS, (FX + a[0], a[1], d + a[2]), (FX + b[0], b[1], d + b[2]), r, seg=7)
    for u, w, h in ((-0.22, 0.60, 0.52), (0.06, 0.72, 0.62), (0.30, 0.55, 0.44), (-0.40, 0.80, 0.30), (0.40, 0.86, 0.32), (-0.02, 0.98, 0.34)):
        q = [(0, 0.05), (0.16, 0.125), (0.34, 0.120), (0.58, 0.066), (0.80, 0.030), (1, 0.004)]
        with qui(FX + u, d + w, 40 * u * 9):                            # lingue di fuoco: larghe sotto, la punta piegata
            n = 7
            v = [kit.P(0.09 * h * math.sin(3.4 * t) + 1.25 * h * e * math.cos(2 * math.pi * i / n), 0.12 + h * t, 0.9 * h * e * math.sin(2 * math.pi * i / n)) for t, e in q for i in range(n)]
            kit.add(FM, v, [list(range(n))[::-1], list(range(5 * n, 6 * n))] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(5) for i in range(n)])
    # la scala, larga e senza parapetto
    n = 9
    for k in range(1, n):
        box(CM, SX0, SX1, -0.30, KZ - k * KZ / n, d1 + 0.27 * k, d1 + 0.27 * (k + 1))
    # pavimento forato della camera e pezzi infornati lungo il muro
    lathe(T3, KX, KD, KZ - 0.03, [(0, R1 + 0.05), (0.05, R1 + 0.05)], seg=30)
    for r, nn in ((0.0, 1), (0.7, 6), (1.35, 11)):
        for i in range(nn):
            a = 2 * math.pi * i / nn
            lathe(BU, KX + r * math.cos(a), KD + r * math.sin(a), KZ + 0.015, [(0, 0.075), (0.008, 0.075)], seg=8)
    rnd = random.Random(8)
    for g in range(-215, 36, 15):                                       # da un fianco all'altro della porta, girando dietro
        a = math.radians(g)
        x, dd = KX + 2.18 * math.cos(a), KD + 2.18 * math.sin(a)
        alto = 2 if g % 30 else 1
        vaso("capasone" if alto == 1 else "capasa", rnd.choice((T1, T2, T1)), x, dd, KZ + 0.02, 0.86 if alto == 1 else 0.95, g, 9, False)
        z = KZ + 0.02 + (1.18 * 0.86 if alto == 1 else 0.59 * 0.95)
        vaso("limba", T1, x, dd, z, 0.9, 0, 8)
        z += 0.07
        for t in range(2 if alto == 1 else 3):                          # uno sull'altro, come si inforna
            tipo = rnd.choice(("pignata", "ciotola", "vaso"))
            vaso(tipo, rnd.choice((T1, T2, T3)), x, dd, z, 0.9, g + 40 * t, 7, False)
            z += 0.9 * {"pignata": 0.27, "ciotola": 0.095, "vaso": 0.29}[tipo] - 0.01
    # la porta si mura a ogni cotta: una parte di mattoni resta accatastata accanto
    for i in range(3):
        for j in range(4 - (i > 1)):
            for w in range(2):
                box(MT, KX - 3.35 + 0.30 * j + 0.05 * (i % 2), KX - 3.08 + 0.30 * j + 0.05 * (i % 2), KZ + 0.13 * i, KZ + 0.13 * i + 0.125, d1 - 0.85 + 0.17 * w, d1 - 0.70 + 0.17 * w)
    tamburo()


def ciminiera():
    x, d = CX, CD
    box(TF, x - 1.0, x + 1.0, -0.60, 2.30, d - 1.0, d + 1.0)
    box(CM, x - 1.06, x + 1.06, -0.05, 0.40, d - 1.06, d + 1.06)
    box(CM, x - 1.10, x + 1.10, 2.30, 2.46, d - 1.10, d + 1.10)
    prism(BU, vano(x, 0.32, 0.45, 0.95, 8), d + 0.98, d + 1.005)
    fascia(MT, x, 0.95, 0.46, 0.46, 0.14, d + 0.98, d + 1.05, 9)
    for s in (-1, 1):
        box(MT, *sorted((x + s * 0.32, x + s * 0.46)), 0.45, 0.95, d + 0.98, d + 1.05)
    H = 14.6
    r = lambda z: 0.80 - 0.32 * (z - 2.4) / (H - 2.4)
    lathe(MT, x, d, 0.0, [(2.44, 0.92), (2.75, 0.92), (2.85, r(2.85)), (6.5, r(6.5)), (10.5, r(10.5)), (H, r(H))], seg=18)
    giro(MT, x, d, [(0.30, H - 0.05), (r(H) + 0.01, H - 0.05), (r(H) + 0.14, H + 0.18), (r(H) + 0.14, H + 0.36), (r(H) + 0.04, H + 0.42), (r(H) + 0.04, H + 0.85), (0.32, H + 0.85)], 18)
    giro(MT, x, d, [(r(H) - 0.02, H - 0.62), (r(H) + 0.06, H - 0.58), (r(H) + 0.06, H - 0.48), (r(H) - 0.02, H - 0.44)], 18)
    lathe(FU, x, d, H + 0.60, [(0, 0.34), (0.03, 0.34)], seg=14)
    for z in (3.6, 5.8, 8.0, 10.2, 12.4):
        giro(BU, x, d, [(r(z) - 0.03, z), (r(z) + 0.022, z), (r(z) + 0.022, z + 0.08), (r(z) - 0.03, z + 0.08)], 18)
    for k in range(27):                                                 # i pioli
        z = 2.75 + 0.45 * k
        w = r(z) + 0.09
        tube(FE, (x - 0.17, z, d + w), (x + 0.17, z, d + w), 0.013, seg=4)
        for s in (-1, 1):
            tube(FE, (x + s * 0.17, z, d + w), (x + s * 0.17, z, d + r(z) * 0.95), 0.013, seg=4)
    tube(FE, (x + 0.3, H + 0.8, d), (x + 0.3, H + 2.0, d), 0.014, seg=4)
    # il condotto che porta il fumo dalla fornace
    prism(MT, [(BX1 - 0.05, -0.30), (x - 0.95, -0.30), (x - 0.95, 1.25), (BX1 - 0.05, 1.25)], d - 0.45, d + 0.45)
    with qui(0, d, 0):
        wedge(CP, BX1 - 0.02, x - 0.98, [(-0.56, 1.24), (0.56, 1.24), (0.56, 1.30), (0.0, 1.52), (-0.56, 1.30)])


# ---- cortile ----------------------------------------------------------------------------------------------------------
LOTTO = [(XB1 - 0.02, -0.30), (26.4, -0.30), (25.2, -18.8), (12.75, -45.6), (XB0 + 0.4, -45.6), (XB0 + 0.4, DL + 0.02), (XB1 - 0.02, DL + 0.02)]


def cortile():
    scultura.solido(PT, LOTTO, [], -0.30, GY, lambda x, d, h: (x, -d, h))
    box(PT, XB0, 26.6, -0.30, 0.02, -0.02, 0.50)


def tettoia():
    """la legnaia: pilastri di tufo, falda di coppi, fascine d'ulivo e ceppi."""
    x0, x1, d0, d1 = -14.6, -6.2, -45.5, -40.2
    q = lambda d: 2.75 + (d1 - d) * 0.20
    for x in (x0 + 0.25, (x0 + x1) / 2, x1 - 0.25):
        box(TF, x - 0.25, x + 0.25, -0.60, q(d1 - 0.3) - 0.22, d1 - 0.55, d1 - 0.05)
        box(CM, x - 0.30, x + 0.30, q(d1 - 0.3) - 0.34, q(d1 - 0.3) - 0.22, d1 - 0.60, d1)
        box(TF, x - 0.25, x + 0.25, 2.0, q(d0) - 0.10, d0, d0 + 0.45)
        tube(LS, (x, q(d0) - 0.13, d0 + 0.1), (x, q(d1) - 0.13, d1 + 0.15), 0.08, seg=6)
    box(LS, x0, x1, q(d1 - 0.3) - 0.24, q(d1 - 0.3) - 0.08, d1 - 0.40, d1 - 0.22)
    wedge(CP, x0 - 0.2, x1 + 0.2, [(d0 - 0.1, q(d0) - 0.06), (d1 + 0.35, q(d1 + 0.35) - 0.06), (d1 + 0.35, q(d1 + 0.35) + 0.02), (d0 - 0.1, q(d0) + 0.02)])
    n = 28
    for i in range(n):
        x = x0 - 0.2 + (i + 0.5) * (x1 - x0 + 0.4) / n
        v = [kit.P(x + w, q(d) + z, d) for d in (d0 - 0.12, d1 + 0.40) for w, z in ((-0.095, 0.01), (-0.06, 0.085), (0.06, 0.085), (0.095, 0.01))]
        kit.add(CP, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4] for k in range(4)])
    rnd = random.Random(4)
    for riga in range(4):                                               # fascine coricate
        for i in range(7 - riga % 2):
            x, z = x0 + 0.95 + 0.58 * i + 0.29 * (riga % 2), 0.24 + 0.40 * riga
            dd = rnd.uniform(-0.12, 0.12)
            tube(FS, (x, z, -44.7 + dd), (x, z, -43.4 + dd), 0.24, 0.27, seg=8)
            for w in (-44.4, -43.8):
                tube(PG, (x, z, w + dd), (x, z, w + dd + 0.05), 0.272, seg=8)
    for riga in range(5):                                               # ceppi
        for i in range(8 - riga):
            x, z, r = -9.75 + 0.36 * i + 0.18 * riga, 0.17 + 0.30 * riga, rnd.uniform(0.145, 0.18)
            tube(LS, (x, z, -44.6), (x, z, -43.6 + rnd.uniform(-0.1, 0.1)), r, seg=7)
            tube(LE, (x, z, -43.65), (x, z, -43.45), r * 0.86, seg=7)


def vasche():
    """dove si scioglie, si cola e si asciuga la creta: tre vasche in fila, sempre piu' asciutte."""
    x0, x1 = 18.2, 23.6
    for k, (mat, z) in enumerate(((AQ, 0.42), (AB, 0.36), (AC, 0.28))):
        d1 = -3.6 - 5.0 * k
        d0 = d1 - 4.4
        for a in ((x0, x1, d0, d0 + 0.28), (x0, x1, d1 - 0.28, d1), (x0, x0 + 0.28, d0 + 0.28, d1 - 0.28), (x1 - 0.28, x1, d0 + 0.28, d1 - 0.28)):
            box(TF, a[0], a[1], -0.40, 0.62, a[2], a[3])
        for a in ((x0 - 0.04, x1 + 0.04, d0 - 0.04, d0 + 0.32), (x0 - 0.04, x1 + 0.04, d1 - 0.32, d1 + 0.04), (x0 - 0.04, x0 + 0.32, d0 + 0.32, d1 - 0.32), (x1 - 0.32, x1 + 0.04, d0 + 0.32, d1 - 0.32)):
            box(CM, a[0], a[1], 0.62, 0.70, a[2], a[3])
        if k < 2:
            box(mat, x0 + 0.28, x1 - 0.28, 0.0, z, d0 + 0.28, d1 - 0.28)
            box(CM, x0 + 1.9, x0 + 2.3, 0.44, 0.52, d0 - 0.62, d0 + 0.10)                                          # canaletta
        else:                                                           # spaccata dal sole, a zolle
            rnd = random.Random(2)
            nx, nd = 9, 7
            wx, wd = (x1 - x0 - 0.56) / nx, (4.4 - 0.56) / nd
            box(AB, x0 + 0.28, x1 - 0.28, 0.0, z - 0.06, d0 + 0.28, d1 - 0.28)
            for i in range(nx):
                for j in range(nd):
                    if rnd.random() < 0.90:
                        a, b = x0 + 0.28 + i * wx, d0 + 0.28 + j * wd
                        box(AC, a + rnd.uniform(.02, .07), a + wx - rnd.uniform(.02, .07), z - 0.08, z + rnd.uniform(0, 0.035), b + rnd.uniform(.02, .06), b + wd - rnd.uniform(.02, .06))
    # setaccio, mestolone
    with qui(20.2, -7.9, 12):
        for a in (-0.42, 0.40):
            box(LE, a, a + 0.03, 0.70, 0.82, -0.5, 0.5)
        for c in (-0.5, 0.47):
            box(LE, -0.42, 0.43, 0.70, 0.82, c, c + 0.03)
        box(FE, -0.40, 0.41, 0.715, 0.725, -0.48, 0.48)
    tube(LE, (18.9, 0.35, -5.4), (17.7, 1.55, -5.1), 0.02, seg=5)
    # la creta di cava, scaricata a mucchio, con la carriola e la pala
    cumulo(AB, 19.6, -23.0, 2.7, 2.2, 0.0, 1.45, 12, 13, 11, 0.75)
    cumulo(AC, 15.7, -21.2, 1.3, 1.1, 0.0, 0.60, 13, 9, 9, 0.75)
    tube(LE, (18.1, 0.75, -21.5), (17.45, 1.95, -20.9), 0.02, seg=5)
    carriola(15.6, -18.4, 205)


def carriola(x, d, az):
    with qui(x, d, az):
        q = [(-0.28, 0.30, -0.38), (0.28, 0.30, -0.38), (0.24, 0.30, 0.34), (-0.24, 0.30, 0.34), (-0.40, 0.62, -0.52), (0.40, 0.62, -0.52), (0.34, 0.60, 0.56), (-0.34, 0.60, 0.56)]
        kit.add(LE, [kit.P(*p) for p in q], [[0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [7, 6, 5, 4]])
        for s in (-1, 1):
            tube(LS, (s * 0.15, 0.24, 0.80), (s * 0.30, 0.52, -1.10), 0.025, seg=5)
            tube(LS, (s * 0.27, 0.36, -0.40), (s * 0.30, 0.02, -0.46), 0.022, seg=5)
        tube(FE, (-0.045, 0.21, 0.78), (0.045, 0.21, 0.78), 0.21, seg=14)
        lathe(AB, 0, 0, 0.56, [(0, 0.30), (0.10, 0.22), (0.15, 0.08)], seg=9)


def merce():
    """i pezzi ad asciugare e quelli cotti, pronti per il mercato."""
    rnd = random.Random(21)
    # tavole al sole davanti alla ciminiera
    for r in range(5):
        d = -27.0 - 1.9 * r
        for w in (0.0, 0.32):
            box(LE, 8.9, 13.1, 0.30, 0.335, d - 0.30 + w, d - 0.04 + w)
        for x in (9.3, 11.0, 12.7):
            box(TF, x - 0.10, x + 0.10, 0.0, 0.30, d - 0.32, d + 0.30)
        tipi = (("pignata",), ("cutrubbu",), ("limba",), ("capasa",), ("pignata", "boccale", "vaso"))[r]
        for w in (-0.17, 0.15):
            fila(8.95, 13.05, d + w, 0.335, 0.70 if r == 2 else 0.50, tipi, (AC, AC, T2) if r % 2 else (T2, T1), 200 + r * 3 + int(w * 10), 0.95, 8, 0.02)
    # capasoni in riga lungo il muro della via, limbe impilate
    for i in range(9):
        x = 5.0 + 1.02 * i
        vaso("capasone", (T1, T2, T1, T3)[i % 4], x, -1.10, GY - 0.02, rnd.uniform(0.88, 1.06), rnd.uniform(0, 180), 14)
    for x, n in ((14.9, 5), (15.7, 4), (16.5, 6)):
        for j in range(n):
            vaso("limba", (T2, T1)[j % 2], x, -1.05, GY + 0.085 * j, 1.0, 0, 12)
    # il sedile di pietra attorno all'ulivo
    giro(TF, UX, UD, [(1.10, -0.30), (1.50, -0.30), (1.50, 0.40), (1.10, 0.40)], 18)
    giro(CM, UX, UD, [(1.04, 0.40), (1.58, 0.40), (1.58, 0.48), (1.04, 0.48)], 18)
    lathe(AB, UX, UD, 0.0, [(0.0, 1.12), (0.30, 1.12)], seg=18)
    # contro i pilastri del portico
    for u, tipo, m, k in ((-12.0, "capasone", T2, .9), (-8.0, "capasa", T1, 1.2), (-4.0, "capasone", T1, .85), (0.0, "vaso", T1, 1.7), (4.0, "capasa", T2, 1.25), (8.0, "capasone", T3, .9)):
        vaso(tipo, m, XB1 + 0.62, -21.0 - u, GY - 0.02, k, 90, 14)
    # casse con la paglia, da caricare sul furgone
    for x, d, z, g in ((-11.6, -10.2, 0.0, 8), (-11.5, -11.5, 0.0, -5), (-11.55, -10.8, 0.56, 3)):
        with qui(x, d, g):
            for a, b, c, e in ((-0.50, 0.50, -0.40, -0.37), (-0.50, 0.50, 0.37, 0.40), (-0.50, -0.47, -0.37, 0.37), (0.47, 0.50, -0.37, 0.37)):
                for h in (0.03, 0.21, 0.39):
                    box(LE, a, b, z + h, z + h + 0.14, c, e)
            box(PG, -0.47, 0.47, z + 0.02, z + 0.42, -0.37, 0.37)
            if z or g < 0:
                for i in range(6):
                    vaso(("pignata", "boccale")[i % 2], (T1, SM, SV)[i % 3], -0.30 + 0.30 * (i % 3), -0.17 + 0.34 * (i // 3), z + 0.33, 0.95, 50 * i, 9)
    # il mucchio dei cocci
    cumulo(CR, -8.4, -37.0, 1.7, 1.25, 0.0, 0.85, 31, 12, 10, 0.8)
    for i in range(16):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0.3, 1.0)
        x, d = -8.4 + 1.6 * r * math.cos(a), -37.0 + 1.15 * r * math.sin(a)
        with qui(x, d, rnd.uniform(0, 360)):
            z, t = 0.80 * max(0.0, 1 - r * r) ** 0.8 + 0.02, rnd.uniform(0.10, 0.22)
            prism((T1, T2, T3, SM)[i % 4], [(-t, z), (t, z + 0.02), (t * 0.5, z + t), (-t * 0.6, z + t * 0.8)], -0.015, 0.015)
    # panca di pietra e vasi sulla facciata
    for s in (-1, 1):
        x = XP + s * 1.85
        vaso("vaso", T1, x - 0.1 * s, 0.30, 0.0, 1.8, 0, 14)


# ---- collisioni -------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *a: box(TF, *a)
    for a, c in ((XB1, -CA), (CA, 26.6)):
        b(a, c, -0.6, 2.5, -0.45, 0.0)
    for s in (-1, 1):
        x = s * (CA + 0.375)
        b(x - 0.45, x + 0.45, -0.6, 4.6, -0.66, 0.22)
        b(*sorted((s * CA - 0.06, s * CA + 0.06)), 0.0, 2.4, -3.75, -0.6)
    b(-CA - 0.4, CA + 0.4, 4.5, 5.2, -0.3, -0.14)
    b(XB0, XB0 + 0.5, -0.6, 2.5, -45.95, DL)
    b(XB0, 12.6, -0.6, 2.5, -45.95, -45.5)
    # bottega
    top, t = ZT + 0.95, 0.42
    for d0, d1, vani in ((-t, 0.0, ((XP - 0.90, XP + 0.90),)), (DB, DB + 0.40, ((-23.15, -21.65), (-16.45, -15.05)))):
        x = XB0
        for a, c in vani + ((XB1, None),):
            b(x, a, -0.6, 2.95, d0, d1)
            x = c
        b(XB0, XB1, 2.95, top, d0, d1)
    for a in (XB0, XB1 - 0.40):
        b(a, a + 0.40, -0.6, top, DB, 0.0)
    b(XB0, XB1, 4.70, ZT + 0.05, DB, 0.0)
    b(XB0, XB1, -0.3, PV, DL, 0.0)
    for s0, s1 in ((-t - 0.5, -t), (DB + 0.4, DB + 0.9)):
        b(XV - 0.30, XV + 0.30, 0.0, 3.0, s0, s1)
    b(XV - 0.30, XV + 0.30, 3.9, 4.8, DB, 0.0)
    b(-21.4, -18.6, 0.0, 2.3, DB + 0.4, DB + 0.84)
    b(XB0 + 0.4, XB0 + 0.84, 0.0, 2.0, -6.8, -3.0)
    b(XB1 - 0.84, XB1 - 0.4, 0.0, 2.0, -6.8, -3.0)
    b(-24.7, -22.8, 0.0, 0.98, -4.2, -3.3)
    for s in (-1, 1):
        b(XP + s * 3.9 - 1.15, XP + s * 3.9 + 1.15, 0.0, 1.0, -1.05, -0.4)
    for x, d, r in ((-17.3, -1.35, .4), (-14.85, -7.0, .35), (-24.9, -1.5, .4), (-14.8, -8.0, .35), (-16.0, -4.4, .5)):
        cyl(TF, x, d, 0.0, 1.0, r, seg=6)
    # laboratorio e portico
    dm = (DB + DL) / 2
    b(XB0, XB0 + 0.45, -0.6, falda(XB0) - 0.1, DL, DB)
    with qui(XL + 0.40, dm, 90):
        u = -12.0
        for a, c in ((-8.10, -5.90), (6.50, 8.70), (12.0, None)):
            b(u, a, -0.6, 2.9, -0.40, 0.0)
            u = c
        b(-12.0, 12.0, 2.9, falda(XL + 0.4) - 0.1, -0.40, 0.0)
    for x0, x1 in ((XB0, -16.65), (-14.55, XB1)):
        b(x0, x1, -0.6, 3.0, DL, DL + 0.42)
    b(XB0, XB1, 3.0, 3.95, DL, DL + 0.42)
    for x0, x1 in ((XB0, -22.95), (-20.25, XL)):
        b(x0, x1, 0.0, 3.0, DM - 0.18, DM + 0.18)
    with qui(XB1, dm, 90):
        for u in [-12.0 + 4.0 * k for k in range(7)]:
            b(max(-12.0, u - 0.40), min(12.0, u + 0.40), -0.6, 2.6, -0.50, 0.0)
        b(-12.0, 12.0, 3.35, 4.0, -0.50, 0.0)
    for a, c in ((XB0 - 0.32, XC), (XC, XB1 + 0.52)):
        prism(TF, [(a, falda(a) - 0.12), (c, falda(c) - 0.12), (c, falda(c) + 0.02), (a, falda(a) + 0.02)], DL - 0.3, DB)
    x0 = XB0 + 0.45
    for d in (-11.4, -14.0, -16.6, -19.2):
        b(x0 + 0.40, x0 + 1.72, 0.0, 0.95, d - 0.74, d + 0.74)
    for d in (-12.6, -17.0):
        b(-20.65, -18.35, 0.0, 2.2, d - 0.38, d + 0.36)
    b(-20.6, -18.4, 0.0, 0.95, -21.9, -20.9)
    b(x0, x0 + 1.8, 0.0, 0.7, -23.4, -22.0)
    b(x0, x0 + 0.6, 0.0, 2.1, -31.95, -24.65)
    b(-23.0, -18.0, 0.0, 1.1, -32.3, -31.2)
    cyl(TF, -24.6, -31.9, 0.0, 1.0, 0.4, seg=6)
    # fornace
    b(BX0, BX1, -0.6, KZ, BD0, BD1)
    n = 9
    for k in range(1, n):
        b(SX0, SX1, -0.3, KZ - k * KZ / n, BD1 + 0.27 * k - 0.02, BD1 + 0.27 * (k + 1))
    b(SX0, SX1, -0.3, KZ - 0.02, BD1 - 0.05, BD1 + 0.27)
    m = 20
    for i in range(m):
        a0, a1 = math.pi / 2 + math.radians(12) + (2 * math.pi - math.radians(24)) * i / m, math.pi / 2 + math.radians(12) + (2 * math.pi - math.radians(24)) * (i + 1) / m
        q = [(r * math.cos(a), r * math.sin(a)) for r, a in ((1.95, a0), (R0, a0), (R0, a1), (1.95, a1))]
        kit._extrude(TF, [kit.P(KX + x, KZ, KD + d) for x, d in q], [kit.P(KX + x, 5.3, KD + d) for x, d in q])
    cyl(TF, KX, KD, 5.25, 6.8, 3.2, 1.0, seg=12)
    b(KX - 0.7, KX + 0.7, 3.75, 5.3, KD + 2.6, KD + R0)
    b(KX - 3.4, KX - 2.1, KZ, KZ + 0.4, BD1 - 0.85, BD1 - 0.5)
    b(CX - 1.05, CX + 1.05, -0.6, 2.46, CD - 1.05, CD + 1.05)
    cyl(TF, CX, CD, 2.4, 15.4, 0.80, 0.5, seg=8)
    b(BX1, CX - 1.0, -0.3, 1.4, CD - 0.5, CD + 0.5)
    # legnaia, vasche, mucchi, merce
    for x in (-14.35, -10.4, -6.45):
        b(x - 0.27, x + 0.27, -0.6, 2.7, -40.75, -40.25)
    b(-14.2, -6.7, 0.0, 1.75, -45.3, -43.2)
    wedge(TF, -14.8, -6.0, [(-45.6, 3.70), (-39.85, 2.60), (-39.85, 2.75), (-45.6, 3.90)])
    for k in range(3):
        b(18.2, 23.6, -0.4, 0.70, -8.0 - 5.0 * k, -3.6 - 5.0 * k)
    cyl(TF, 19.6, -23.0, -0.1, 1.35, 2.3, 0.7, seg=9)
    cyl(TF, 15.7, -21.2, -0.1, 0.55, 1.1, 0.5, seg=7)
    b(15.1, 16.1, 0.0, 0.65, -19.2, -17.7)
    for r in range(5):
        b(8.9, 13.1, 0.0, 0.62, -27.35 - 1.9 * r, -26.65 - 1.9 * r)
    b(4.5, 13.7, 0.0, 1.2, -1.55, -0.4)
    b(14.5, 16.9, 0.0, 0.65, -1.45, -0.4)
    b(-12.15, -11.0, 0.0, 0.95, -12.0, -9.7)
    cyl(TF, -8.4, -37.0, -0.1, 0.80, 1.4, 0.4, seg=8)
    cyl(TF, UX, UD, -0.3, 0.48, 1.58, seg=10)
    for d in (-26.4, -29.2):
        b(-22.9, -19.7, 0.0, 0.85, d - 0.42, d + 0.40)
    for u in (-12.0, -8.0, -4.0, 0.0, 4.0, 8.0):
        cyl(TF, XB1 + 0.62, -21.0 - u, 0.0, 0.9, 0.36, seg=6)


# ---- texture ----------------------------------------------------------------------------------------------------------
def galletto(n=256):
    """il piatto col gallo: orlo a pennellate, il gallo in mezzo, foglie attorno. Dipinto a macchie, come si fa a mano."""
    T = kit.TILE[PI]
    p = (np.arange(n) + 0.5) / n * T
    f = lambda c: (p - c + T / 2) % T - T / 2
    X, Z = np.meshgrid(f(PX), f(PZ))
    X, Z = X / 0.66, Z / 0.66
    rng = np.random.default_rng(12)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[PI]) * (1 + 0.05 * (nebbia(rng, n, 1.5) - 0.5))[..., None]
    R, A = np.hypot(X, Z), np.arctan2(Z, X)

    def dip(m, c, s=0.9):
        t[m] = t[m] * (1 - s) + np.array(c) * s

    ell = lambda x, z, a, b, g=0.0: (((X - x) * math.cos(g) + (Z - z) * math.sin(g)) / a) ** 2 + ((-(X - x) * math.sin(g) + (Z - z) * math.cos(g)) / b) ** 2 < 1
    blu, verde, rosso, giallo = (0.13, 0.22, 0.46), (0.22, 0.42, 0.24), (0.70, 0.20, 0.12), (0.86, 0.58, 0.16)
    dip((R > 0.955), blu)
    dip((np.abs(R - 0.70) < 0.012), blu)
    k = 22
    u = ((A / (2 * math.pi) * k) % 1) - 0.5
    dip((np.abs(u) < 0.34 * np.clip(1 - ((R - 0.83) / 0.09) ** 2, 0, 1) ** 0.5) & (np.abs(R - 0.83) < 0.09), verde)
    dip((np.hypot((np.abs(u) - 0.5) * 0.24, R - 0.83) < 0.026), rosso)
    # il gallo
    for i, (g, c) in enumerate(((2.05, blu), (2.35, verde), (2.62, blu), (2.90, verde), (3.15, blu))):       # la coda, a falci
        dip(ell(-0.20 + 0.23 * math.cos(g), 0.02 + 0.23 * math.sin(g), 0.27, 0.052, g + 0.25), c)
    dip(ell(-0.02, -0.06, 0.25, 0.17, 0.25), rosso)
    dip(ell(0.15, 0.11, 0.095, 0.19, -0.35), giallo)
    dip(ell(-0.05, -0.05, 0.16, 0.085, 0.15), blu)
    dip(ell(-0.02, -0.03, 0.10, 0.045, 0.15), giallo)
    dip(ell(0.215, 0.29, 0.075, 0.068), giallo)
    for x, z in ((0.165, 0.375), (0.215, 0.395), (0.265, 0.375)):
        dip(ell(x, z, 0.030, 0.045), rosso)
    dip(ell(0.255, 0.205, 0.028, 0.048), rosso)
    dip((X > 0.27) & (X < 0.36) & (np.abs(Z - 0.29) < (0.36 - X) * 0.32), (0.80, 0.42, 0.10))
    dip(ell(0.232, 0.302, 0.015, 0.015), (0.07, 0.07, 0.09))
    for x in (-0.04, 0.07):
        dip((np.abs(X - x - 0.05 * (Z + 0.35)) < 0.014) & (Z < -0.19) & (Z > -0.42), (0.75, 0.42, 0.10))
        dip((np.abs(Z + 0.42) < 0.014) & (X > x - 0.05) & (X < x + 0.07), (0.75, 0.42, 0.10))
    for x, z, g in ((-0.42, -0.36, 0.9), (0.42, -0.30, 2.2), (0.46, 0.02, 1.8), (-0.10, -0.50, 0.1), (0.20, -0.50, 3.0)):
        dip(ell(x, z, 0.085, 0.028, g), verde)
    return t


def smaltata(nome, seme, n=64):
    """smalto colato: piu' scuro in basso, con le gocce."""
    rng = np.random.default_rng(seme)
    k = 1 + 0.22 * (nebbia(rng, n, 1.9) - 0.5) + 0.10 * (nebbia(rng, n, 1.0) - 0.5)
    return np.array(kit.COLORS[nome]) * k[..., None]


def coppi(n=128):
    rng = np.random.default_rng(6)
    y, x = np.mgrid[0:n, 0:n]
    a, b = 5, 5
    tono = 1 + rng.uniform(-0.20, 0.14, (a, b))[y * a // n, x * b // n]
    k = tono * np.where((x * b % n < b * 3) | (y * a % n < a * 2), 0.80, 1.0) + 0.16 * (nebbia(rng, n, 1.5) - 0.5) + rng.normal(0, 0.02, (n, n))
    t = np.array(kit.COLORS[CP]) * k[..., None]
    m = np.clip((nebbia(rng, n, 1.7) - 0.80) / 0.2, 0, 1)[..., None] * 0.55
    return t * (1 - m) + np.array((0.62, 0.60, 0.48)) * m


def mattonelle(n=128):
    """maiolica bianca a quadri, con le fughe."""
    rng = np.random.default_rng(16)
    y, x = np.mgrid[0:n, 0:n]
    q = 4
    k = 1 + rng.uniform(-0.035, 0.03, (q, q))[y * q // n, x * q // n] + 0.04 * (nebbia(rng, n, 1.5) - 0.5)
    k = np.where((x * q % n < q * 1.6) | (y * q % n < q * 1.6), 0.74, k)
    return np.array(kit.COLORS[MJ]) * k[..., None]


def cotto(n=128):
    rng = np.random.default_rng(26)
    y, x = np.mgrid[0:n, 0:n]
    q = 4
    k = 1 + rng.uniform(-0.13, 0.11, (q, q))[y * q // n, x * q // n] + 0.14 * (nebbia(rng, n, 1.5) - 0.5) + rng.normal(0, 0.015, (n, n))
    k = np.where((x * q % n < q * 1.6) | (y * q % n < q * 1.6), 0.72, k)
    return np.array(kit.COLORS[CZ]) * k[..., None]


def battuto(n=256):
    """terra battuta piena di polvere di creta e di cocci."""
    rng = np.random.default_rng(36)
    t = np.array(kit.COLORS[PT]) * (1 + 0.12 * (nebbia(rng, n, 1.4) - 0.5) + 0.12 * (nebbia(rng, n, 0.9) - 0.5) + rng.normal(0, 0.018, (n, n)))[..., None]
    m = np.clip((nebbia(rng, n, 1.3) - 0.45) / 0.5, 0, 1)[..., None] * 0.20
    t = t * (1 - m) + np.array((0.70, 0.46, 0.32)) * m
    y, x = np.mgrid[0:n, 0:n]
    for _ in range(150):
        cx, cy, a, l = rng.integers(0, n), rng.integers(0, n), rng.uniform(0, 3.14), rng.uniform(1.0, 2.4)
        dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2
        u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        t[(np.abs(u) < l) & (np.abs(w) < l * 0.55)] = np.array(((0.74, 0.45, 0.30), (0.82, 0.60, 0.44), (0.60, 0.36, 0.25))[int(rng.integers(3))]) * rng.uniform(0.85, 1.05)
    return t


def texture():
    r = lambda v, p=0.006, n=64: ("rumore", n, v, p)
    leg = lambda f, c: ("colature", 64, f, c)
    im = scultura.pietre_texture(FILE, 15, {
        TF: ("conci", 256, 8, 4, 0.085, 0.72, 0.10, 0.02), IN: ("rumore", 128, 0.030, 0.0006), CM: ("rumore", 128, 0.055, 0.003), MT: ("conci", 128, 16, 5, 0.17, 0.80, 0.10, 0.04),
        T1: r(.09, .004), T2: r(.09, .004), T3: r(.12, .01), AC: r(.06, .003), AB: ("rumore", 128, 0.10, 0.004), LE: leg(0.32, (0.32, 0.22, 0.135)), LS: leg(0.32, (0.16, 0.11, 0.07)), FE: r(.12),
        FU: ("rumore", 128, 0.16, 0.004), CF: ("rumore", 128, 0.16, 0.004), BR: r(.35, .12), FM: r(.02, 0), BU: r(.05, 0), LT: r(.05, 0), IF: leg(0.26, (0.33, 0.49, 0.52)), PG: leg(.40, (0.54, 0.43, 0.19)), AQ: ("rumore", 128, 0.10, 0)})
    dip = lambda m, t: roccia.immagine(m, t, os.path.join(kit.HERE, "textures"))
    im[PI], im[CP], im[MJ], im[CZ], im[PT] = dip(PI, galletto()), dip(CP, coppi()), dip(MJ, mattonelle()), dip(CZ, cotto()), dip(PT, battuto())
    for m, s in ((SM, 1), (SV, 2), (SC, 3)):
        im[m] = dip(m, smaltata(m, s))
    im[CR] = dip(CR, punti(CR, 9, ((0.76, 0.46, 0.31), (0.84, 0.62, 0.45), (0.58, 0.34, 0.23), (0.70, 0.42, 0.28)), quanti=300, r=(3.5, 6.0)))
    im[FS] = dip(FS, np.array(kit.COLORS[FS]) * (0.55 + 0.75 * np.random.default_rng(5).random((64, 1, 1)) * np.ones((64, 64, 1)) * (0.8 + 0.4 * np.random.default_rng(6).random((64, 64, 1)))))
    im[CN] = dip(CN, np.array(kit.COLORS[CN]) * (0.62 + 0.42 * np.abs(np.sin(np.arange(64) * math.pi / 5.333)))[:, None, None] * (0.92 + 0.16 * np.random.default_rng(7).random((64, 64, 1))))
    return im


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    for f in (recinto, bottega, laboratorio, dentro_laboratorio, fornace, ciminiera, cortile, tettoia, vasche, merce):
        f()
    solo_urto(urti)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.29
    ob["lod1_dentro"] = f"{XB0 + 0.46},{XL - 0.01},{DL + 0.43},{DB - 0.01},1.7|{XB0 + 0.41},{XB1 - 0.41},{DB + 0.41},-1.2,0.36"
    ob["lod1_fermi"] = ",".join((TF, IN, CM, MT, PI, MJ, LT, PT, IF, BU, CF))
    ob["lod1_spigoli"] = True
    if not bozza:
        occhi = [(x, -d, z) for x, d in ((-23.0, -5.0), (-16.8, -2.6), (-16.5, -7.0), (-19.9, -2.5), (-23.8, -7.6), (-22.0, -10.0), (-21.6, -14.8), (-22.6, -20.5), (-19.5, -23.0), (-22.0, -26.0), (-19.0, -28.0),
                                         (-21.0, -30.0), (-15.6, -11.0), (-15.6, -16.0), (-15.6, -21.0), (-15.6, -26.0), (-15.6, -31.5)) for z in (0.7, 1.7, 2.5)]
        occhi += [(KX, -KD, z) for z in (2.0, 3.0, 4.2)] + [(KX, -KD - 2.6, 3.0), (KX + 0.7, -KD + 0.6, 3.0), (-0.0, 12.0, 1.7), (8.0, 20.0, 1.7), (FX, -BD1 - 1.5, 0.6)]
        occhi += [(x, 42.0, 1.5) for x in (-13.0, -10.0, -7.0)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi, gira=False))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
