"""
Villa La Meridiana a Santa Maria di Leuca (leuca_meridiana, 1874): villa crema a righe rosso pompeiano, pianta a tanti lati con l'avancorpo tondo verso il
mare (meridiana, lesene ioniche), terrazza tutt'attorno su arcate, loggia a quattro colonne a nord, belvedere a sei lati con la cupoletta a spicchi sul tetto.

    blender -b Modelli/leuca_meridiana.blend --python Modelli/leuca_meridiana.py [-- bozza]

x = est, -y = verso il mare (sud), z = 0 nel giardino davanti all'arco grande. La villa è simmetrica: ogni lato si scrive una volta con s = +1 / -1.
Fonti, misure e cose stimate: Tools/sorgenti/leuca_meridiana/.
"""
import math
import os
import sys

import bpy
import bmesh  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura
from scultura import solido

ID = "leuca_meridiana"
CR, RO, BU, BI, VE, VT, FE, PV, TE, OM, LG, TU, OT = ("mer_" + n for n in (
    "crema", "rosso", "bugne", "cornici", "verde", "vetri", "ferro", "pavimento", "tetto", "ombra", "telai", "pluviali", "lumi"))
kit.COLORS.update({
    CR: (0.90, 0.79, 0.58), RO: (0.72, 0.34, 0.32), BU: (0.87, 0.76, 0.55), BI: (0.92, 0.81, 0.61), VE: (0.07, 0.17, 0.15), VT: (0.20, 0.24, 0.29), FE: (0.10, 0.11, 0.12),
    PV: (0.70, 0.62, 0.50), TE: (0.84, 0.81, 0.74), OM: (0.40, 0.33, 0.23), LG: (0.80, 0.80, 0.78), TU: (0.86, 0.75, 0.56), OT: (0.86, 0.74, 0.42)})
kit.TILE.update({CR: 3.0, RO: 2.4, BU: 0.8, BI: 2.4, VE: 0.6, VT: 1.0, FE: 1.0, PV: 2.0, TE: 4.0, OM: 2.0, LG: 1.0, TU: 1.0, OT: 1.0})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (PV, TE, RO)

# ---- misure: spigoli in pianta (x, distanza verso il mare) e quote, dalle foto risolte insieme; vedi misure.json ---------------------
A, B, C, D, E, F = (7.14, -10.03), (7.14, -5.95), (9.23, -1.90), (9.23, 3.00), (6.99, 6.89), (6.99, 8.96)
RB, CB = 3.40, 8.11                                                  # avancorpo tondo: raggio e centro
TJ = math.asin(3.29 / RB)
ZF, ZA, ZC, ZT = 3.55, 6.82, 7.88, 8.90                              # pavimento, architrave, cornice, attico
RIGHE = [3.63 + 0.49 * k for k in range(7)]                          # cima di ogni riga rossa
HR = 0.245
FUORI = 1.75                                                         # larghezza della terrazza


def lato(nx, ny, cx=0.0, cy=0.0):
    kit.frame[:] = [cx, cy, -ny, nx, nx, ny]


def lungo(s, p, q, e=0.0):
    """mette il piano di lavoro sul lato p -> q (p è lo spigolo più a nord, o quello esterno) e dà la funzione t -> x: t = metri da p."""
    (px, py), (qx, qy) = p, q
    l = math.dist(p, q)
    nx, ny = -(qy - py) / l * -1, (qx - px) / l * -1                 # normale verso fuori, in (x, mare)
    lato(s * nx, -ny, s * ((px + qx) / 2 + nx * e), -((py + qy) / 2 + ny * e))
    return (lambda t: s * (l / 2 - t)), l


def bx(mat, X, t0, t1, z0, z1, d0, d1):
    a, b = sorted((X(t0), X(t1)))
    kit.box(mat, a, b, z0, z1, d0, d1)


def foglio(mat, x0, x1, z0, z1, d):
    """solo la faccia davanti: le righe dipinte."""
    kit.add(mat, [kit.P(x, z, d) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [[0, 1, 2, 3]])


def urta(pianta, z0, z1):
    c, n = scultura._COLL, len(pianta)
    q = lambda z, i: z[i] if isinstance(z, (list, tuple)) else z
    o = len(c["v"])
    c["v"].extend([(*p, q(z0, i)) for i, p in enumerate(pianta)] + [(*p, q(z1, i)) for i, p in enumerate(pianta)])
    c["f"].extend([[o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i] for i in range(n)] + [[o + i for i in range(n)][::-1], [o + n + i for i in range(n)]])


def urta_box(x0, x1, z0, z1, d0, d1):
    urta([kit.P(x, 0, d)[:2] for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))], z0, z1)


# ---- pianta ---------------------------------------------------------------------------------------------------------------------
def tonda(n=16, r=RB):
    return [(r * math.sin(t), -(CB + r * math.cos(t))) for t in (-TJ + 2 * TJ * k / n for k in range(n + 1))]


def giro_pianta():
    """perimetro in senso antiorario visto dall'alto, dal lato sinistro dell'avancorpo."""
    dx = [(x, -y) for x, y in (F, E, D, C, B, A)]
    return tonda() + dx + [(-x, y) for x, y in dx[::-1]]


def allarga(p, e):
    out, n = [], len(p)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        u, v = [(q[0] - r[0], q[1] - r[1]) for q, r in ((b, a), (c, b))]
        lu, lv = math.hypot(*u), math.hypot(*v)
        n1, n2 = (u[1] / lu, -u[0] / lu), (v[1] / lv, -v[0] / lv)
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((b[0] + e * (n1[0] + n2[0]) / k, b[1] + e * (n1[1] + n2[1]) / k))
    return out


def modanatura(mat, prof, p=None):
    """profilo chiuso [(sporgenza, z)] portato lungo tutto il perimetro."""
    p = p or giro_pianta()
    n, m = len(p), len(prof)
    linee = [allarga(p, e) for e, _ in prof]
    v = [(*linee[j][i], prof[j][1]) for i in range(n) for j in range(m)]
    f = []
    for i in range(n):
        k = (i + 1) % n
        f += [[i * m + j, k * m + j, k * m + (j + 1) % m, i * m + (j + 1) % m] for j in range(m)]
    kit.add(mat, v, f)


# ---- pezzi ----------------------------------------------------------------------------------------------------------------------
def righe(X, t0, t1, buchi=(), d=0.012, quali=RIGHE):
    """righe rosse da t0 a t1, interrotte dove c'è un'apertura (a, b, z0, z1)."""
    for z in quali:
        tagli = sorted((a, b) for a, b, z0, z1 in buchi if z0 < z and z1 > z - HR)
        t = t0
        for a, b in tagli + [(t1, t1)]:
            if a - t > 0.03:
                x0, x1 = sorted((X(t), X(min(a, t1))))
                foglio(RO, x0, x1, z - HR, z, d)
            t = max(t, b)


def bugne(X, t, verso, z0=ZF, lunga=0.60, corta=0.38):
    """catena di bugne rustiche dallo spigolo t verso l'interno."""
    k, z = 0, ZA - 0.02
    while z - 0.225 > z0:
        l = lunga if k % 2 else corta
        a, b = sorted((X(t), X(t + verso * l)))
        kit.wedge(BU, a, b, [(0, z - 0.225), (0.02, z - 0.225), (0.038, z - 0.205), (0.038, z - 0.02), (0.02, z), (0, z)])
        k, z = k + 1, z - 0.245


def ionico(x, z0, w=0.50, d=0.10, basso=True):
    """lesena scanalata col capitello a volute; x = asse."""
    h = w / 2
    kit.box(BI, x - h, x + h, z0, ZA - 0.20, -0.03, d)
    n = 6
    for k in range(n):
        a = x - h + 0.03 + (w - 0.06) * k / n
        kit.box(BI, a + 0.012, a + (w - 0.06) / n - 0.012, z0 + 0.32, ZA - 0.27, d - 0.01, d + 0.022)
    if basso:
        kit.box(BI, x - h - 0.05, x + h + 0.05, z0, z0 + 0.13, -0.02, d + 0.06)
        kit.box(BI, x - h - 0.025, x + h + 0.025, z0 + 0.13, z0 + 0.22, -0.02, d + 0.035)
    capitello(x, w, d)


def capitello(x, w, d):
    h = w / 2
    kit.box(BI, x - h - 0.02, x + h + 0.02, ZA - 0.21, ZA - 0.05, -0.03, d + 0.03)
    kit.box(BI, x - h - 0.09, x + h + 0.09, ZA - 0.05, ZA, -0.03, d + 0.07)
    for s in (-1, 1):
        c = x + s * (h + 0.02)
        kit.disc(BI, c, ZA - 0.145, 0.105, -0.03, d + 0.045, 12)
        kit.spiral(BI, c, ZA - 0.145, 0.10, d + 0.045, d + 0.068, -s, 1.3, 0.030)


def persiana(x0, x1, z0, z1, d, stecche=True):
    kit.box(VE, x0, x1, z0, z1, d, d + 0.045)
    for a, b, c, e in ((x0, x0 + 0.05, z0, z1), (x1 - 0.05, x1, z0, z1), (x0, x1, z0, z0 + 0.07), (x0, x1, z1 - 0.06, z1), (x0, x1, (z0 + z1) / 2 - 0.03, (z0 + z1) / 2 + 0.03)):
        kit.box(VE, a, b, c, e, d + 0.01, d + 0.062)


def finestra(x, z0, z1, w, aperte=True, porta=False, anta=0.46):
    """vetrata bianca (o porta verde) con mostra, cimasa e persiane aperte sul muro; w = mezza luce."""
    kit.box(VT, x - w, x + w, z0, z1, 0, 0.018)
    t = VE if porta else LG
    for a, b in ((x - w, x - w + 0.06), (x - 0.045, x + 0.045), (x + w - 0.06, x + w)):
        kit.box(t, a, b, z0, z1, 0, 0.045)
    n = 4 if z1 - z0 > 1.5 else 2
    for k in range(n + 1):
        z = z0 + (z1 - z0 - 0.05) * k / n
        kit.box(t, x - w, x + w, z, z + 0.05, 0, 0.038)
    for s in (-1, 1):
        a, b = sorted((x + s * w, x + s * (w + 0.13)))
        kit.box(BI, a, b, z0, z1 + 0.13, 0, 0.05)
        if aperte:
            a, b = sorted((x + s * (w + 0.03), x + s * (w + 0.03 + anta)))
            persiana(a, b, z0 + 0.01, z1 + 0.02, 0.055)
    kit.box(BI, x - w - 0.13, x + w + 0.13, z1, z1 + 0.13, 0, 0.055)
    kit.wedge(BI, x - w - 0.22, x + w + 0.22, [(0, z1 + 0.13), (0.06, z1 + 0.13), (0.12, z1 + 0.20), (0.12, z1 + 0.25), (0, z1 + 0.27)])
    if not porta:
        kit.box(BI, x - w - 0.18, x + w + 0.18, z0 - 0.13, z0, 0, 0.11)


def ovale(x, z, a=0.60, b=0.42):
    scultura.arco(BI, x, z, a, b, 0.12, 0, 0.06, 24, 2 * math.pi)
    scultura.arco(BI, x, z, a - 0.02, b - 0.02, 0.05, 0.03, 0.085, 24, 2 * math.pi)
    kit.prism(VT, kit.arc_pts(x, z, a - 0.10, b - 0.10, 0, 2 * math.pi * 23 / 24, 23), 0, 0.02)
    kit.box(LG, x - 0.03, x + 0.03, z - b + 0.1, z + b - 0.1, 0, 0.04)
    for s in (-1, 1):                                                # sportelli aperti
        i = x + s * (a - 0.02)
        p = [(i, z - 0.26), (i + s * 0.12, z - 0.36), (i + s * 0.40, z - 0.38), (i + s * 0.40, z + 0.38), (i + s * 0.12, z + 0.36), (i, z + 0.26)]
        kit.prism(VE, p[::s], 0.05, 0.105)
        for k in range(5):
            c, e = sorted((i + s * 0.09, i + s * 0.34))
            kit.box(VE, c, e, z - 0.26 + 0.11 * k, z - 0.20 + 0.11 * k, 0.09, 0.122)


def pluviale(x, y):
    kit.set_origin()
    lato(0, -1)
    kit.tube(TU, (x, 0.1, -y), (x, 6.62, -y), 0.055, seg=8)
    kit.lathe(TU, x, -y, 6.55, [(0.0, 0.06), (0.10, 0.12), (0.28, 0.17), (0.34, 0.17), (0.34, 0.02)], seg=10)
    for z in (1.4, 3.9, 5.2):
        kit.lathe(TU, x, -y, z, [(0.0, 0.055), (0.0, 0.075), (0.05, 0.075), (0.05, 0.055)], seg=8)


# ---- corpo della villa -------------------------------------------------------------------------------------------------------------
def corpo():
    g = giro_pianta()
    i, j = g.index((A[0], -A[1])), g.index((-A[0], -A[1]))
    yn, yf = -A[1], -A[1] - 2.30                                     # loggia: filo e fondo
    kit.slab(CR, g, -1.5, ZF - 0.02)
    corpo_ = g[:i + 1] + [(2.51, yn), (2.51, yf), (-2.51, yf), (-2.51, yn)] + g[j:]
    kit.slab(CR, corpo_, ZF - 0.05, ZA + 0.02)
    kit.slab(CR, g, ZA, ZT - 0.65)
    urta(g, -1.5, ZF)
    urta(corpo_, ZF, ZA)
    urta(g, ZA, ZT - 0.65)
    # architrave a tre fasce, fregio, cornice, attico
    modanatura(BI, [(0.0, 6.82), (0.10, 6.82), (0.10, 6.92), (0.125, 6.92), (0.125, 7.02), (0.17, 7.05), (0.19, 7.12), (0.0, 7.14)])
    modanatura(BI, [(0.0, 7.46), (0.06, 7.48), (0.08, 7.56), (0.20, 7.62), (0.36, 7.66), (0.38, 7.78), (0.46, 7.86), (0.46, 7.91), (0.0, 7.97)])
    modanatura(CR, [(0.0, 7.95), (0.0, 8.76), (-0.28, 8.76), (-0.28, 8.2)])
    modanatura(BI, [(0.0, 8.74), (0.03, 8.76), (0.05, 8.86), (0.03, ZT), (-0.31, ZT), (-0.31, 8.74)])
    modanatura(RO, [(0.0, 8.205), (0.012, 8.205), (0.012, 8.45), (0.0, 8.45)])
    kit.slab(TE, allarga(g, -0.2), ZT - 0.68, ZT - 0.62)
    o, q = allarga(g, 0.03), allarga(g, -0.31)
    for k in range(len(g)):
        n = (k + 1) % len(g)
        urta([o[k], o[n], q[n], q[k]], ZC, ZT)


def fianchi(s):
    X, l = lungo(s, A, B)                                            # lato dritto a nord: finestrella, lampada
    bugne(X, 0.0, 1)
    bugne(X, l, -1)
    righe(X, 0.62, l - 0.60, [(2.62, 3.52, 3.9, 5.05)])
    x = X(3.07)
    kit.box(VE, x - 0.38, x + 0.38, 4.06, 4.98, 0, 0.05)
    kit.box(VT, x - 0.28, x + 0.28, 4.14, 4.88, 0.03, 0.056)
    lanterna(X(1.21), 5.35)
    X, l = lungo(s, B, C)                                            # lato obliquo a nord: portafinestra
    bugne(X, 0.0, 1)
    bugne(X, l, -1)
    righe(X, 0.60, l - 0.60, [(1.55, 3.03, 3.4, 6.24)])
    finestra(X(2.29), ZF + 0.02, 5.97, 0.50, porta=True, anta=0.48)
    for t in (3.42, 3.68):
        tondino(X(t), 5.95)
    X, l = lungo(s, C, D)                                            # lato largo: finestra ovale
    bugne(X, 0.0, 1)
    bugne(X, l, -1)
    righe(X, 0.60, l - 0.60, [(1.86, 3.04, 5.13, 5.92)])
    ovale(X(l / 2), 5.52)
    X, l = lungo(s, D, E)                                            # lato obliquo a sud: finestra
    bugne(X, 0.0, 1)
    bugne(X, l, -1)
    righe(X, 0.60, l - 0.60, [(1.45, 2.85, 4.0, 6.22)])
    finestra(X(2.15), 4.15, 5.95, 0.46)
    for t in (3.30, 3.56):
        tondino(X(t), 5.95)
    X, l = lungo(s, E, F)
    bugne(X, 0.0, 1)
    bugne(X, l, -1)
    righe(X, 0.60, l - 0.60)
    X, l = lungo(s, F, (3.29, 8.96))                                 # ala verso il mare: finestra ovale
    bugne(X, 0.0, 1)
    bugne(X, l, -1, corta=0.24, lunga=0.38)
    righe(X, 0.60, l - 0.38, [(1.38, 2.58, 5.20, 6.0)])
    ovale(X(1.98), 5.60)
    for (x, y), (nx, ny) in ((C, (0.97, -0.24)), (D, (0.97, 0.24))):
        pluviale(s * (x + 0.13 * nx), -(y + 0.13 * ny))


def tondino(x, z):
    scultura.arco(RO, x, z, 0.12, 0.12, 0.03, 0, 0.045, 12, 2 * math.pi)
    kit.disc(FE, x, z, 0.10, 0, 0.022, 12)


def lanterna(x, z, d=0.0):
    kit.box(OT, x - 0.05, x + 0.05, z + 0.12, z + 0.20, d, d + 0.16)
    kit.lathe(OT, x, d + 0.14, z - 0.18, [(0.0, 0.03), (0.05, 0.09), (0.26, 0.11), (0.32, 0.03)], seg=6)


def tondo():
    """l'avancorpo sul mare: righe curve, quattro lesene ioniche, tre aperture e la meridiana."""
    def a(t):
        lato(math.sin(t), -math.cos(t), RB * math.sin(t), -(CB + RB * math.cos(t)))
    aperture = [(-0.215, 0.215, 3.4, 6.22), (-0.90, -0.525, 3.9, 6.02), (0.525, 0.90, 3.9, 6.02)]
    rr = RB + 0.012
    n = 48
    for z in RIGHE:
        for k in range(n):
            t0, t1 = -TJ + 2 * TJ * k / n, -TJ + 2 * TJ * (k + 1) / n
            m = (t0 + t1) / 2
            if any(p < m < q and z0 < z and z1 > z - HR for p, q, z0, z1 in aperture) or (abs(m) < 0.10 and z > 6.1):
                continue
            v = [(rr * math.sin(t), -(CB + rr * math.cos(t)), y) for t, y in ((t0, z - HR), (t1, z - HR), (t1, z), (t0, z))]
            kit.add(RO, v, [[0, 1, 2, 3]])
    for t in (-1.17, -0.372, 0.372, 1.17):
        a(t)
        ionico(0, ZF, 0.46, 0.09)
    a(0)
    finestra(0, ZF + 0.02, 5.84, 0.56, aperte=False, porta=True)
    for s in (-1, 1):
        persiana(*sorted((s * 0.03, s * 0.52)), ZF + 0.06, 5.80, 0.02)
    kit.disc(BI, 0, 6.42, 0.40, -0.05, 0.05, 28)
    scultura.arco(BI, 0, 6.42, 0.42, 0.42, 0.06, 0, 0.085, 28, 2 * math.pi)
    for k in range(13):                                              # linee delle ore e gnomone
        t = math.pi + math.pi * k / 12
        scultura.nastro(FE, [(0.05 * math.cos(t), 6.54 + 0.05 * math.sin(t)), (0.27 * math.cos(t), 6.54 + 0.40 * math.sin(t))], 0.012, 0.045, 0.056)
    kit.tube(FE, (0, 6.55, 0.04), (0, 6.42, 0.26), 0.010, seg=5)
    for t in (-0.715, 0.715):
        a(t)
        finestra(0, 4.15, 5.72, 0.40, anta=0.24)


def fusto(x, d, z0, z1, r0, r1, n=20):
    """fusto scanalato e rastremato."""
    v = [kit.P(x + r * (1 if k % 2 else 0.90) * math.cos(math.pi * k / n), z, d + r * (1 if k % 2 else 0.90) * math.sin(math.pi * k / n)) for r, z in ((r0, z0), (r1, z1)) for k in range(2 * n)]
    kit.add(BI, v, [[k, (k + 1) % (2 * n), 2 * n + (k + 1) % (2 * n), 2 * n + k] for k in range(2 * n)])


def nord():
    """fronte di terra: due finestre, loggia con due colonne e due pilastri, scala a due rampe."""
    lato(0, 1, 0, -A[1])
    for s in (-1, 1):
        ionico(s * 6.83, 3.05, 0.54)
        ionico(s * 2.32, ZF, 0.48)
        X = lambda t, s=s: s * t
        righe(X, 2.60, 6.54, [(3.97, 5.15, 4.0, 6.22)])
        finestra(s * 4.56, 4.13, 5.94, 0.43)
        for t in (5.55, 5.82):
            tondino(s * t, 5.95)
        kit.lathe(BI, s * 0.76, -0.10, ZF, [(0.0, 0.29), (0.09, 0.29), (0.10, 0.25), (0.16, 0.265), (0.20, 0.22)], seg=16)
        fusto(s * 0.76, -0.10, ZF + 0.18, ZA - 0.20, 0.215, 0.185)
        capitello(s * 0.76, 0.40, 0.10)
        kit.box(BI, s * 0.76 - 0.2, s * 0.76 + 0.2, ZA - 0.2, ZA, -0.34, 0.0)
        urta_box(s * 0.76 - 0.2, s * 0.76 + 0.2, ZF, ZA, -0.3, 0.1)
        kit.box(RO, s * 1.93 - 0.05, s * 1.93 + 0.05, 5.42, 5.62, -2.3, -2.12)
    kit.box(BI, -7.17, 7.17, 2.93, 3.05, -0.02, 0.06)
    lato(0, 1, 0, -A[1] - 2.30)
    kit.box(VE, -0.75, 0.75, ZF, 5.75, -0.02, 0.06)
    kit.box(VT, -0.60, 0.60, ZF + 0.03, 5.60, 0, 0.068)
    for s in (-1, 1):
        persiana(*sorted((0, s * 0.60)), ZF + 0.03, 5.60, 0.03)
    scala_nord()


def ringhiera(p, q, z, h=0.86, passo=0.15):
    """ferro battuto da p a q (x, d) nel piano di lavoro: z può scendere: (z0, z1)."""
    z0, z1 = z if isinstance(z, tuple) else (z, z)
    l = math.dist(p, q)
    n = max(2, round(l / passo))
    at = lambda u, k: (p[0] + (q[0] - p[0]) * u, z0 + (z1 - z0) * u + k, p[1] + (q[1] - p[1]) * u)
    for k, r in ((h, 0.022), (h - 0.14, 0.010), (0.10, 0.014)):
        kit.tube(FE, at(0, k), at(1, k), r, seg=5)
    for i in range(n + 1):
        kit.tube(FE, at(i / n, 0.02 if i % 4 == 0 else 0.10), at(i / n, h if i % 4 == 0 else h - 0.14), 0.013 if i % 4 == 0 else 0.008, seg=4)
        if i < n and i % 2 == 0:                                     # riccioli
            for k in (0.30, 0.56):
                c = [at((i + 0.5 + 0.42 * math.cos(t)) / n, k + 0.085 * math.sin(t)) for t in (2 * math.pi * j / 7 for j in range(8))]
                scultura.cordone(FE, c, 0.007, 0, seg=3)


SCALA = dict(d=2.0, x0=2.75, x1=7.75, n=22)


def scala_nord():
    """pianerottolo davanti alla loggia con la porticina sotto e due rampe lungo la facciata (a destra e a sinistra)."""
    lato(0, 1, 0, -A[1])
    d, x0, x1, n = (SCALA[k] for k in ("d", "x0", "x1", "n"))
    kit.box(CR, -x0, x0, -1.0, ZF - 0.16, -0.05, d)
    kit.box(BI, -x0 - 0.04, x0 + 0.04, ZF - 0.16, ZF - 0.02, -0.05, d + 0.07)
    kit.box(RO, -x0, x0, ZF - 0.34, ZF - 0.16, 0, d + 0.014)
    kit.box(PV, -x0, x0, ZF - 0.03, ZF, -2.3, d + 0.02)
    urta_box(-x0, x0, -1.0, ZF, -0.05, d)
    ringhiera((-x0, d - 0.05), (x0, d - 0.05), ZF)
    urta_box(-x0, x0, ZF, ZF + 0.95, d - 0.09, d)
    kit.box(BI, -0.86, 0.86, 0.0, 2.32, d - 0.05, d + 0.05)
    kit.box(VE, -0.68, 0.68, 0.02, 2.16, d, d + 0.075)
    kit.box(FE, -0.012, 0.012, 0.02, 2.16, d, d + 0.082)
    for s in (-1, 1):
        kit.disc(RO, s * 0.34, 1.62, 0.12, d, d + 0.09, 8)
        for k in range(n):
            a, b = sorted((s * (x0 + (x1 - x0) * k / n), s * (x0 + (x1 - x0) * (k + 1) / n)))
            z = ZF - ZF * (k + 1) / (n + 1)
            kit.box(PV, a, b, max(-0.3, z - 0.34), z, 0.0, d - 0.12)
        f = [(s * x0, -0.4), (s * (x1 + 0.1), -0.4), (s * (x1 + 0.1), 0.12), (s * x0, ZF + 0.02)]
        kit.prism(CR, f[::s], d - 0.16, d)
        g = [(s * x0, ZF - 0.12), (s * (x1 + 0.1), 0.0), (s * (x1 + 0.1), 0.14), (s * x0, ZF + 0.04)]
        kit.prism(RO, g[::s], d - 0.18, d + 0.03)
        ringhiera((s * (x0 + 0.05), d - 0.08), (s * x1, d - 0.08), (ZF + 0.02, 0.16))
        kit.box(BI, *sorted((s * (x1 + 0.05), s * (x1 + 0.35))), -0.3, 1.15, d - 0.24, d + 0.06)
        p = [kit.P(s * x, 0, e)[:2] for x, e in ((x0, d), (x1, d), (x1, 0), (x0, 0))]
        zz = [ZF, 0.05, 0.05, ZF]
        urta(p if s < 0 else p[::-1], -0.6, zz if s < 0 else zz[::-1])
        p = [kit.P(s * x, 0, e)[:2] for x, e in ((x0, d), (x1, d), (x1, d - 0.12), (x0, d - 0.12))]
        zz = [ZF + 0.95, 1.05, 1.05, ZF + 0.95]
        urta(p if s < 0 else p[::-1], -0.6, zz if s < 0 else zz[::-1])


# ---- terrazza ----------------------------------------------------------------------------------------------------------------------
def bordo():
    """spigoli esterni della terrazza, dal lato nord al mare: (x, distanza verso il mare)."""
    q = allarga(giro_pianta(), FUORI)
    g = giro_pianta()
    p = [q[g.index((x, -y))] for x, y in (B, C, D, E, F)]
    return [(p[0][0], A[1] + 0.40)] + [(x, -y) for x, y in p] + [(3.75, F[1] + FUORI), (2.78, 12.48)]


def terrazza():
    b = bordo()
    # arcate: lato -> (centro in metri dal primo spigolo, mezza luce, imposta, chiave)
    fatti = {1: (3.55, 0.95, 1.95, 2.90), 3: (2.4, 0.80, 1.75, 2.55)}
    basso = []
    for s in (1, -1):
        r = [(s * A[0] * 0.98, -b[0][1])]
        for i, (p, q) in enumerate(zip(b, b[1:])):
            r.append((s * p[0], -p[1]))
            if i in fatti:
                c, w = fatti[i][:2]
                l = math.dist(p, q)
                u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
                n = (u[1], -u[0])
                for t, e in ((c - w - 0.1, 0), (c - w - 0.1, -1.45), (c + w + 0.1, -1.45), (c + w + 0.1, 0)):
                    r.append((s * (p[0] + u[0] * t + n[0] * e), -(p[1] + u[1] * t + n[1] * e)))
        r += [(s * 2.78, -12.48), (s * 1.95, -12.48), (s * 1.95, -11.45)]
        basso.append(r)
    alto = [(s_ * p[0], -p[1]) for s_, pp in ((1, [(A[0] * 0.98, b[0][1])] + b), ) for p in pp]
    alto = alto + [(-x, y) for x, y in alto[::-1]]
    dentro = basso[0] + basso[1][::-1]
    kit.slab(CR, dentro[::-1], -1.5, 3.2)
    kit.slab(CR, alto[::-1], 3.2, ZF - 0.02)
    from mathutils.geometry import tessellate_polygon
    kit.add(PV, [(*p, ZF) for p in alto], [list(t) for t in tessellate_polygon([[(x, y, 0) for x, y in alto]])])
    urta(dentro[::-1], -1.5, 3.2)
    urta(alto[::-1], 3.2, ZF)
    M, P_, G = "muro", "pilastro", "ferro"
    schema = {0: [(0, 0.62, P_), (0.62, 9, M)], 1: [(0, 2.05, M), (2.05, 2.60, P_), (2.60, 4.5, G), (4.5, 9, P_)], 2: [(0, 0.5, P_), (0.5, -0.5, M), (-0.5, 9, P_)],
              3: [(0, 1.1, M), (1.1, 1.6, P_), (1.6, 3.2, G), (3.2, 3.7, P_), (3.7, 9, M)], 4: [(0, 9, M)], 5: [(0, 0.62, P_), (0.62, 3.0, G), (3.0, 3.62, P_), (3.62, 9, G)], 6: [(0, 9, M)]}
    for s in (1, -1):
        for i, (p, q) in enumerate(zip(b, b[1:])):
            X, l = lungo(s, p, q)
            kit.box(BI, -l / 2, l / 2, ZF - 0.17, ZF + 0.02, -0.05, 0.075)
            if i in fatti:
                c, w, zi, zk = fatti[i]
                arcata(X(c), w, zi, zk)
            for t0, t1, tipo in schema[i]:
                t0, t1 = (l + t if t < 0 else min(t, l) for t in (t0, t1))
                parapetto(tipo, *sorted((X(t0), X(t1))))
        lato(0, 1, 0, -b[0][1])                                      # testata verso la facciata nord
        x0, x1 = sorted((s * 7.10, s * b[0][0]))
        kit.box(BI, x0, x1, ZF - 0.17, ZF + 0.02, -0.05, 0.075)
        parapetto(M, x0, x1)
        X, l = lungo(s, b[5], b[6])
        porticina(X(2.6), 1.98, 0.40)
        X, l = lungo(s, b[0], b[1])
        porticina(X(2.2), 1.95, 0.36)
    lato(0, -1, 0, -12.48)                                           # l'arco grande sotto il balcone
    solido(CR, [(-2.78, -0.4), (2.78, -0.4), (2.78, 3.3), (-2.78, 3.3)], [([(1.62, -0.3), (1.62, 2.77)] + kit.arc_pts(0, 2.77, 1.62, 0.44, 0.08, math.pi - 0.08, 14) + [(-1.62, 2.77), (-1.62, -0.3)], None)], -0.45, 0.02)
    scultura.arco(BI, 0, 2.77, 1.80, 0.60, 0.17, 0, 0.055, 16)
    kit.box(OM, -1.95, 1.95, -0.3, 3.2, -1.02, -0.955)
    kit.box(BI, -0.78, 0.78, -0.2, 2.36, -0.97, -0.91)
    persiana(-0.62, 0.0, 0.0, 2.2, -0.92)
    persiana(0.0, 0.62, 0.0, 2.2, -0.92)
    for s in (-1, 1):
        kit.box(CR, *sorted((s * 1.66, s * 2.78)), -0.4, 3.38, 0, 0.10)
        kit.box(RO, *sorted((s * 1.95, s * 2.48)), 2.72, 3.24, 0.09, 0.112)
        kit.box(RO, *sorted((s * 1.62, s * 2.84)), 2.27, 2.50, 0, 0.16)
        parapetto(P_, *sorted((s * 1.66, s * 2.78)))
        urta_box(*sorted((s * 1.64, s * 2.78)), -0.5, 3.3, -0.45, 0.05)
    kit.box(BI, -2.78, 2.78, ZF - 0.17, ZF + 0.02, -0.05, 0.115)
    parapetto(G, -1.66, 1.66)


def arcata(x, w, zi, zk):
    a = kit.arc_pts(x, zi, w, zk - zi, 0.0, math.pi, 12)
    solido(CR, [(x - w - 0.12, -0.4), (x + w + 0.12, -0.4), (x + w + 0.12, 3.25), (x - w - 0.12, 3.25)], [([(x + w, -0.3)] + a + [(x - w, -0.3)], None)], -0.35, 0.004)
    scultura.arco(BI, x, zi, w + 0.13, zk - zi + 0.13, 0.13, 0, 0.045, 14)
    for s in (-1, 1):
        p, q = sorted((x + s * (w - 0.02), x + s * (w + 0.26)))
        kit.box(RO, p, q, zi - 0.13, zi + 0.02, -0.3, 0.075)
    kit.box(OM, x - w - 0.1, x + w + 0.1, -0.3, 3.2, -1.44, -1.40)
    kit.box(VE, x - 0.45, x + 0.45, -0.1, 2.05, -1.42, -1.34)


def porticina(x, z, w):
    kit.box(BI, x - w - 0.09, x + w + 0.09, -0.3, z + 0.09, 0, 0.035)
    kit.box(VE, x - w, x + w, -0.2, z, 0, 0.05)


def parapetto(tipo, x0, x1, z=ZF):
    if tipo == "ferro":
        ringhiera((x0, -0.10), (x1, -0.10), z)
        urta_box(x0, x1, z, z + 0.90, -0.16, -0.06)
        return
    e = 0.03 if tipo == "pilastro" else 0.0
    kit.box(CR, x0, x1, z, z + 0.86, -0.22 - e, e)
    kit.wedge(BI, x0 - 0.03, x1 + 0.03, [(-0.27 - e, z + 0.85), (0.05 + e, z + 0.85), (0.07 + e, z + 0.92), (0.02 + e, z + 0.97), (-0.24 - e, z + 0.97)])
    urta_box(x0, x1, z, z + 0.97, -0.24, 0.03)
    c, l = (x0 + x1) / 2, x1 - x0
    if tipo == "pilastro":                                           # tassello rosso a ottagono allungato
        w = min(0.13, l * 0.28)
        kit.prism(RO, [(c - w, z + 0.20), (c - w * 0.4, z + 0.11), (c + w * 0.4, z + 0.11), (c + w, z + 0.20), (c + w, z + 0.64), (c + w * 0.4, z + 0.73), (c - w * 0.4, z + 0.73), (c - w, z + 0.64)], 0, e + 0.014)
    elif l > 1.0:                                                    # filetto rosso con la greca negli angoli
        a, b, p, q, t = x0 + 0.14, x1 - 0.14, z + 0.14, z + 0.72, 0.022
        for r in ((a + 0.17, b - 0.17, p, p + t), (a + 0.17, b - 0.17, q - t, q), (a, a + t, p + 0.17, q - 0.17), (b - t, b, p + 0.17, q - 0.17)):
            kit.box(RO, *r, 0, 0.012)
        for sx, x in ((1, a), (-1, b)):
            for sz, y in ((1, p), (-1, q)):
                for u0, u1, v0, v1 in ((0, 0.10, 0.15, 0.17), (0.08, 0.10, 0.07, 0.17), (0.08, 0.17, 0.07, 0.09), (0.15, 0.17, 0.0, 0.09)):
                    kit.box(RO, *sorted((x + sx * u0, x + sx * u1)), *sorted((y + sz * v0, y + sz * v1)), 0, 0.012)


# ---- tetto e belvedere ----------------------------------------------------------------------------------------------------------------
ESA = [(3.3, -4.0), (5.0, 1.1), (2.95, 5.1)]                         # piattaforma alta, mezzo giro (x, mare)
ZP = 10.05


def spicchi(profilo, cx, cy, n=36, giro=0.0):
    """cupola a spicchi crema e rossi: profilo = [(raggio, z)]."""
    for k in range(n):
        t0, t1 = giro + 2 * math.pi * k / n, giro + 2 * math.pi * (k + 1) / n
        v = [(cx + r * math.cos(t), cy + r * math.sin(t), z) for r, z in profilo for t in (t0, t1)]
        kit.add(RO if k % 2 else CR, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(profilo) - 1)])


def comignolo(x, y, z=ZP, fine=11.70, w=0.36):
    lato(0, -1, x, y)
    kit.box(CR, -w, w, z - 1.9, fine - 0.55, -w, w)
    kit.box(BI, -w - 0.05, w + 0.05, fine - 0.57, fine - 0.50, -w - 0.05, w + 0.05)
    v, h = [], w + 0.08
    kit.box(FE, -w + 0.05, w - 0.05, fine - 0.5, fine - 0.1, -w + 0.05, w - 0.05)
    for nx, ny in ((0, -1), (0, 1), (1, 0), (-1, 0)):                # mensoline svasate con le fessure nere
        lato(nx, ny, x, y)
        for k in range(4):
            c = -w + 0.10 + (2 * w - 0.20) * k / 3
            kit.wedge(BI, c - 0.075, c + 0.075, [(w - 0.08, fine - 0.51), (w + 0.0, fine - 0.51), (w + 0.03, fine - 0.30), (h, fine - 0.10), (w - 0.08, fine - 0.10)])
    lato(0, -1, x, y)
    kit.box(BI, -h - 0.03, h + 0.03, fine - 0.10, fine, -h - 0.03, h + 0.03)
    kit.cyl(FE, 0, 0, fine, fine + 0.12, 0.12, seg=8)
    _ = v
    urta_box(-w, w, z - 1.9, fine, -w, w)


def pilastrino(x, y, z, h, w=0.24):
    lato(0, -1, x, y)
    kit.box(CR, -w, w, z - 0.3, z + h, -w, w)
    kit.box(BI, -w - 0.05, w + 0.05, z + h, z + h + 0.09, -w - 0.05, w + 0.05)
    urta_box(-w, w, z - 0.3, z + h, -w, w)


def tubi(p, q, z0, z1, quote=(0.42, 0.68, 0.96)):
    lato(0, -1)
    for k in quote:
        kit.tube(FE, (p[0], z0 + k, p[1]), (q[0], z1 + k, q[1]), 0.019, seg=5)


def tetto():
    lato(0, -1)
    esa = [(x, -y) for x, y in ESA]
    esa = [esa[2], esa[1], esa[0]] + [(-x, y) for x, y in (esa[0], esa[1], esa[2])]
    kit.slab(CR, esa, ZT - 0.7, ZP)
    kit.slab(TE, allarga(esa, -0.15), ZP - 0.02, ZP + 0.005)
    urta(esa, ZT - 0.7, ZP)
    modanatura(RO, [(0.0, 9.55), (0.012, 9.55), (0.012, 9.82), (0.0, 9.82)], esa)
    modanatura(BI, [(0.0, ZP - 0.10), (0.05, ZP - 0.06), (0.05, ZP + 0.04), (-0.2, ZP + 0.04), (-0.2, ZP - 0.1)], esa)
    for s in (-1, 1):
        a, b, c = ((s * x, y) for x, y in ESA)
        comignolo(a[0], -a[1])
        comignolo(b[0], -b[1])
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        pilastrino(m[0], -m[1], ZP, 1.02)
        pilastrino(c[0], -c[1], ZP, 1.02)
        for p, q in ((a, m), (m, b), (b, c)):
            tubi(p, q, ZP, ZP)
        # scaletta dal tetto alla piattaforma
        x0, x1 = 1.55, 2.60
        for k in range(8):
            y = 4.0 + 0.36 * k
            z = ZP - 0.21 * (k + 1)
            kit.slab(PV, [(min(s * x0, s * x1), y), (max(s * x0, s * x1), y), (max(s * x0, s * x1), y + 0.36), (min(s * x0, s * x1), y + 0.36)], ZT - 0.65, z)
        for x in (x0, x1):
            q = [(4.0, ZT - 0.65), (7.0, ZT - 0.65), (7.0, ZT - 0.45), (4.0, ZP + 0.12)]
            lato(0, -1)
            kit.wedge(CR, s * x - 0.07, s * x + 0.07, [(-y, z) for y, z in q])
            tubi((s * x, -4.0), (s * x, -7.0), ZP + 0.05, ZT - 0.5, (0.35, 0.62, 0.9))
            for y, z in ((4.05, ZP), (5.5, ZP - 0.85), (6.95, ZT - 0.6)):
                kit.tube(FE, (s * x, z, -y), (s * x, z + 0.95, -y), 0.024, seg=5)
            pilastrino(s * x, 7.25, ZT - 0.45, 0.75, 0.20)
        lato(0, -1)
        p = [(s * x0, 4.0), (s * x0, 7.0), (s * x1, 7.0), (s * x1, 4.0)]
        urta(p if s < 0 else p[::-1], ZT - 0.7, [ZP, ZT - 0.6, ZT - 0.6, ZP] if s < 0 else [ZP, ZT - 0.6, ZT - 0.6, ZP])
    for x in (-0.62, 0.62):
        pilastrino(x, 3.9, ZP, 0.95, 0.20)
    tubi((-1.5, -3.95), (1.5, -3.95), ZP, ZP)
    belvedere()


def belvedere():
    cx, cy = 0.0, -0.75
    spicchi([(3.05, ZP - 0.02), (2.92, ZP + 0.55), (2.50, ZP + 1.15), (1.95, ZP + 1.62), (1.25, ZP + 1.98), (0.9, ZP + 2.05)], cx, cy, 40)
    urta([(cx + 2.6 * math.cos(math.pi * k / 4), cy + 2.6 * math.sin(math.pi * k / 4)) for k in range(8)], ZP - 0.1, ZP + 1.6)
    esa = lambda r: [(cx + r * math.cos(math.pi * k / 3), cy + r * math.sin(math.pi * k / 3)) for k in range(6)]
    r, ap = 1.20, 1.20 * math.cos(math.pi / 6)
    kit.slab(CR, esa(1.27), 11.7, 12.62)
    kit.slab(CR, esa(r), 12.5, 15.05)
    urta(esa(1.27), 11.7, 16.0)
    for z0, z1, e in ((14.88, 14.96, 1.26), (14.96, 15.06, 1.32), (15.06, 15.18, 1.42), (15.18, 15.24, 1.45), (15.24, 15.62, 1.30)):
        kit.slab(BI, esa(e), z0, z1)
    spicchi([(1.02 * math.cos(t), 15.60 + 0.74 * math.sin(t)) for t in (math.pi / 2 * k / 7 for k in range(8))], cx, cy, 24)
    lato(0, -1, cx, cy)
    kit.ball(BU, 0, 16.47, 0, 0.15, 10)
    kit.cyl(RO, 0, 0, 16.30, 16.36, 0.12, seg=10)
    for k in range(6):
        a = math.pi / 6 + math.pi * k / 3
        c, s = math.cos(a), math.sin(a)
        lato(c, s, cx + ap * c, cy + ap * s)
        porta = k == 1                                               # verso nord c'è la porta
        z0 = 12.55 if porta else 13.62
        for z in (13.17, 13.66, 14.15, 14.64):
            for x0, x1 in (((-0.46, -0.36), (0.36, 0.46)) if z > z0 + 0.1 else ((-0.46, 0.46),)):
                foglio(RO, x0, x1, z - 0.23, z, 0.012)
        kit.box(VT, -0.34, 0.34, z0, 14.76, 0, 0.02)
        for x in (-0.36, -0.03, 0.30):
            kit.box(VE, x, x + 0.06, z0, 14.78, 0, 0.055)
        for z in ((z0, 14.0, 14.36, 14.72) if not porta else (12.55, 13.5, 14.1, 14.72)):
            kit.box(VE, -0.36, 0.36, z, z + 0.06, 0, 0.05)
        if porta:
            kit.box(VE, -0.34, 0.34, 12.55, 13.5, 0, 0.04)
        kit.box(BI, -0.44, 0.44, 14.79, 14.86, 0, 0.05)
        b = a + math.pi / 6                                          # colonnina sullo spigolo
        lato(0, -1)
        kit.lathe(BI, cx + 1.19 * math.cos(b), -(cy + 1.19 * math.sin(b)), 12.62, [(0, 0.12), (0.08, 0.12), (0.10, 0.09), (1.98, 0.08), (2.02, 0.11), (2.10, 0.10), (2.16, 0.14), (2.28, 0.15)], seg=8)
    for k in range(9):                                               # gradini fino alla porta
        z = 12.52 - 0.27 * k
        y = cy + ap + 0.06 + 0.24 * k
        kit.slab(PV, [(-0.42, y), (0.42, y), (0.42, y + 0.24), (-0.42, y + 0.24)], ZP - 0.05, z)
    lato(0, -1)
    for x in (-0.45, 0.45):
        kit.tube(FE, (x, 13.45, -(cy + ap)), (x, 11.15, -(cy + ap + 2.2)), 0.018, seg=5)
        for k in (0.05, 1.1, 2.15):
            kit.tube(FE, (x, 12.5 - 1.05 * k, -(cy + ap + k)), (x, 13.42 - 1.04 * k, -(cy + ap + k)), 0.018, seg=5)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    scultura.collisioni_inizio()(False)
    corpo()
    for s in (-1, 1):
        fianchi(s)
    tondo()
    nord()
    terrazza()
    tetto()
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        occhi = [(x, y, ZF + 1.6) for x, y in ((0, 9.3), (-8, -8.5), (8, -8.5), (10, 0), (-10, 0), (0, -12))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((CR, RO, PV, TE))
    ob["lod1_via"] = ",".join((LG, OT))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.002, l=128: ("rumore", l, v, p)
    img = scultura.pietre_texture("leuca_mer_", 1874, {
        CR: r(0.035, 0.001, 256), RO: r(0.05), BU: r(0.10, 0.05), BI: r(0.03, 0.001), VE: ("conci", 128, 10, 1, 0.02, 0.62, 0.02, 0.04, False), VT: r(0.10, 0.0), FE: r(0.08, 0.0),
        PV: ("conci", 256, 6, 6, 0.08, 0.80, 0.10), TE: r(0.08, 0.004, 256), OM: r(0.10), LG: r(0.05, 0.0), TU: r(0.05, 0.0), OT: r(0.05, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
