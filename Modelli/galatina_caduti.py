"""
Monumento ai Caduti di Galatina (1928), nell'aiuola tonda di Piazza Alighieri: scalinata, base di travertino, blocchi di roccia, piedistallo
con le lastre dei nomi, fascia d'alloro, cippo rastremato e la Patria di bronzo con l'insegna romana. Davanti il fante, dietro la quadriga.

    blender -b Modelli/galatina_caduti.blend --python Modelli/galatina_caduti.py [-- bozza]
    blender -b Modelli/galatina_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme (Tools/sorgenti/galatina_caduti/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate come nelle misure: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda dal centro del cippo, in metri veri.
I nomi veri dei caduti non ci sono: sulle lastre solo righe incise che non si leggono.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, disc, lathe, prism, tube, wedge  # noqa: E402
from scultura import nastro, posa  # noqa: E402

ID = "galatina_caduti"
RES = os.path.join(kit.HERE, "..", "Assets", "Salento", "Resources", "Salento")
TR, FU, RO, GR, LA, NO = "cad_travertino", "cad_fusto", "cad_roccia", "cad_gradini", "cad_lastre", "cad_nomi"
BR, BF, OM, FE, CO, GL, LE, TE, FR, FG, FO = "cad_bronzo", "cad_bronzo_fondo", "cad_solchi", "cad_ferro", "cad_cotto", "cad_globo", "cad_lettere", "cad_terriccio", "cad_fiori_rossi", "cad_fiori_gialli", "cad_palmetta"
kit.FLAT_SHEETS += (LE, FO, "cad_lettere_chiare")
kit.COLORS.update({
    TR: (0.850, 0.815, 0.745), FU: (0.880, 0.850, 0.785), RO: (0.750, 0.700, 0.610), GR: (0.760, 0.680, 0.550), LA: (0.700, 0.640, 0.540), NO: (0.830, 0.790, 0.710),
    BR: (0.345, 0.335, 0.280), BF: (0.225, 0.240, 0.200), FE: (0.215, 0.240, 0.205), CO: (0.640, 0.330, 0.215), GL: (0.900, 0.440, 0.270), LE: (0.085, 0.080, 0.080), TE: (0.300, 0.215, 0.150),
    FR: (0.640, 0.110, 0.180), FG: (0.900, 0.720, 0.160), FO: (0.330, 0.430, 0.250)})
kit.TILE.update({TR: 2.4, FU: 3.2, RO: 3.2, GR: 2.4, LA: 2.4, NO: 1.6, BR: 1.2, BF: 1.2})
S = scultura.scolpisci
lerp = lambda a, b, t: tuple(i + (j - i) * t for i, j in zip(a, b))


def catena(punti, r0, r1=None):
    """rotolo che passa per una fila di punti, da r0 a r1."""
    r1, k = r0 if r1 is None else r1, len(punti) - 1
    return [("c", a, b, r0 + (r1 - r0) * i / k, r0 + (r1 - r0) * (i + 1) / k) for i, (a, b) in enumerate(zip(punti, punti[1:]))]


def tronco(mat, livelli):
    """blocco a pianta quadrata fatto di livelli (z, mezza larghezza, mezza profondità): fusto rastremato, gole, cornici."""
    v = [kit.P(sx * a, z, sd * b) for z, a, b in livelli for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(livelli)
    f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)]
    kit.add(mat, v, f + [[0, 1, 2, 3][::-1], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


def fronte(z):
    """sporgenza della faccia del cippo alla quota z."""
    return 0.495 + (0.400 - 0.495) * (z - 4.06) / (6.89 - 4.06)


# ---- pietra --------------------------------------------------------------------------------------------------------------
def masso(x0, x1, z0, z1, d0, d1, seme, forza=0.030, cima=None):
    """blocco di travertino spaccato: cenge orizzontali che rientrano e sporgono a scatti, spigoli mangiati. cima(x) = quota del piano di sopra."""
    rng = random.Random(seme)
    livelli = [0.0]
    while livelli[-1] < 1:                                             # corsi di spessore diverso, ognuno col bordo di sotto e di sopra
        livelli += [min(1.0, livelli[-1] + rng.uniform(0.04, 0.17)), 0]
        livelli[-1] = min(1.0, livelli[-2] + 0.035)
    spor = [q for _ in range(len(livelli)) for q in [rng.uniform(-1.0, 1.0)] * 2]
    onde = [(rng.uniform(3, 14), rng.uniform(4, 16), rng.uniform(3, 14), rng.uniform(0, 6.3)) for _ in range(8)]
    m = [max(3, round((x1 - x0) / 0.070)), len(livelli) - 1, max(3, round((d1 - d0) / 0.070))]
    tx, td = ([q / k + (rng.uniform(-0.25, 0.25) / k if 0 < q < k else 0) for q in range(k + 1)] for k in (m[0], m[2]))
    idx, v, f = {}, [], []

    def punto(i, j, k):
        if (i, j, k) not in idx:
            x, z, d = x0 + (x1 - x0) * tx[i], z0 + (z1 - z0) * livelli[j], d0 + (d1 - d0) * td[k]
            if cima:
                z = z0 + (z - z0) * (cima(x) - z0) / (z1 - z0)
            n = [(-1 if q == 0 else 1 if q == w else 0) for q, w in zip((i, j, k), m)]
            r = spor[j] * 0.42 + sum(math.sin(a * x + b * z + e * d + g) for a, b, e, g in onde) / 4 + rng.uniform(-0.75, 0.75)
            q = forza * r - 0.024 * (sum(1 for q in n if q) - 1)
            idx[(i, j, k)] = len(v)
            v.append(kit.P(x + n[0] * q, z + (q * 0.30 if n[1] > 0 else 0) + (rng.uniform(-0.014, 0.014) if 0 < j < m[1] else 0), d + n[2] * q))
        return idx[(i, j, k)]
    for asse in range(3):
        u, w = [q for q in range(3) if q != asse]
        for lato in (0, m[asse]):
            for a in range(m[u]):
                for b in range(m[w]):
                    q = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        t = [0, 0, 0]
                        t[asse], t[u], t[w] = lato, a + da, b + db
                        q.append(punto(*t))
                    f.append(q)
    kit.add(RO, v, f)


def ingombro(x0, x1, z0, z1, d0, d1):
    """scatola che va solo nella mesh delle collisioni, al posto di pezzi con troppi triangoli (roccia, ciotole, statue)."""
    k, C = len(scultura._COLL["v"]), scultura._COLL
    C["v"].extend(kit.P(x, z, d) for z in (z0, z1) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1)))
    C["f"].extend([[k + i for i in f] for f in ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7])])


def base(sol):
    """gradone, zoccolo a piramide bassa coi quattro costoloni, scalinata, dadi con le ciotole, fascia con la targa."""
    sol(True)
    box(GR, -3.35, 3.35, 0.0, 0.15, -3.35, 3.35)
    box(GR, -1.50, 1.50, 0.0, 0.10, 3.30, 3.70)
    v = [kit.P(sx * a, z, sd * a) for z, a in ((0.10, 2.70), (0.48, 2.70), (0.95, 1.05)) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(LA, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in (0, 1) for k in (0, 1, 3)] + [[8, 9, 10, 11]])
    for s in (-1, 1):                                                  # davanti il pendio si apre per la scalinata
        q = [kit.P(s * x, z, d) for x, z, d in ((0.775, 0.10, 2.70), (2.70, 0.10, 2.70), (2.70, 0.48, 2.70), (0.775, 0.48, 2.70), (1.05, 0.95, 1.05), (0.775, 0.95, 1.05), (0.775, 0.10, 1.05))]
        kit.add(LA, q, [[0, 1, 2, 3], [3, 2, 4, 5], [0, 3, 5, 6]])
    sol(False)
    for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                # costoloni chiari sugli spigoli
        a, b, w = (sx * 1.00, 0.985, sd * 1.00), (sx * 2.74, 0.515, sd * 2.74), 0.085
        v = []
        for (x, z, d) in (a, b):
            for e in (-w, w):
                v += [kit.P(x + e * sd, z, d - e * sx), kit.P(x + e * sd, z - 0.10, d - e * sx)]
        kit.add(TR, v, [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]])
        box(TR, *sorted((sx * 2.58, sx * 2.76)), 0.10, 0.44, *sorted((sd * 2.58, sd * 2.76)))
    sol(True)
    for i in range(6):                                                 # scalini: alzata 15,5 cm, pedata 30
        z = 0.870 - 0.155 * i
        box(GR, -0.775, 0.775, max(0.0, z - 0.60), z, 1.20 if i == 0 else 1.38 + 0.30 * (i - 1), 1.68 + 0.30 * i)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.775, s * 1.325))
        box(TR, x0, x1, 0.0, 0.905, 1.95, 2.55)
        ingombro(s * 1.05 - 0.40, s * 1.05 + 0.40, 0.905, 1.21, 1.85, 2.65)
        sol(False)
        lathe(CO, s * 1.05, 2.25, 0.905, [(0.0, 0.215), (0.02, 0.225), (0.055, 0.235), (0.12, 0.330), (0.20, 0.415), (0.275, 0.462), (0.310, 0.472), (0.318, 0.458), (0.300, 0.440), (0.245, 0.425)], seg=30)
        sol(True)
    box(TR, -1.035, 1.035, 0.30, 1.265, -1.10, 0.95)                   # zoccolo liscio sotto la roccia, più avanti al centro
    box(TR, -0.600, 0.600, 0.30, 1.268, 0.90, 1.375)
    sol(False)
    box(TR, -0.455, 0.455, 1.030, 1.262, 1.36, 1.392)                  # targa
    for sx in (-1, 1):
        for z in (1.075, 1.215):
            x, r = sx * 0.375, 0.022
            v = [kit.P(x + a * r, z + b * r, 1.391) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(x, z, 1.415)]
            kit.add(FE, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    kit.inscription("A RICORDO", -0.150, 0.160, 1.186, 0.056, 1.3945, LE)
    kit.inscription("DI TUTTI I CADUTI", -0.275, 0.285, 1.098, 0.056, 1.3945, LE)
    # la roccia: un masso avanti sotto il fante, quattro attorno
    for q in ((-0.60, 0.585, 1.262, 2.00, 0.55, 1.36), (-1.035, 1.035, 1.262, 1.92, -1.12, 0.95), (-0.42, 0.40, 1.95, 3.85, 0.78, 1.32), (-0.40, 0.40, 6.07, 7.10, -0.40, 0.40), (-0.26, 0.26, 7.10, 9.00, -0.22, 0.22)):
        ingombro(*q)                                                   # massi, fante, cima del cippo, Patria
    masso(-0.60, 0.585, 1.262, 2.03, 0.55, 1.36, 3, cima=lambda x: 2.030 if x < -0.10 else 1.955 if x > 0.06 else 2.030 - 0.075 * (x + 0.10) / 0.16)
    masso(-1.035, -0.62, 1.262, 1.915, -0.45, 0.93, 5)
    masso(0.60, 1.035, 1.262, 1.930, -0.55, 0.95, 8)
    masso(-1.030, 0.10, 1.262, 1.900, -1.12, -0.47, 13)
    masso(0.12, 1.030, 1.262, 1.925, -1.10, -0.57, 21)


def ciotole():
    rng = random.Random(4)
    for s in (-1, 1):
        kit.cyl(TE, s * 1.05, 2.25, 1.135, 1.175, 0.42, seg=24)
        for _ in range(46):
            a, r = rng.uniform(0, 2 * math.pi), 0.37 * math.sqrt(rng.random())
            k = rng.uniform(0.035, 0.058)
            x, d, z = s * 1.05 + r * math.cos(a), 2.25 + r * math.sin(a), 1.215 + 0.075 * (1 - (r / 0.37) ** 2) + rng.uniform(-0.02, 0.02)
            t = [kit.P(x, z + k * 0.8, d)] + [kit.P(x + k * math.cos(b), z, d + k * math.sin(b)) for b in (a + 2 * math.pi * j / 5 for j in range(5))] + [kit.P(x, z - 0.06, d)]
            kit.add("foglie_ciotola" if rng.random() < 0.30 else FG if r < 0.17 else FR, t, [[0, 1 + j, 1 + (j + 1) % 5] for j in range(5)] + [[6, 1 + (j + 1) % 5, 1 + j] for j in range(5)])


def piedistallo(sol):
    sol(True)
    tronco(TR, [(1.86, 0.835, 0.835), (1.965, 0.835, 0.835)])
    box(TR, -0.655, 0.655, 1.96, 2.935, -0.70, 0.810)
    box(TR, -0.690, 0.690, 2.935, 3.350, -0.70, 0.765)
    sol(False)
    tronco(TR, [(3.345, 0.655, 0.690), (3.400, 0.655, 0.690), (3.405, 0.640, 0.672), (3.430, 0.590, 0.625), (3.462, 0.552, 0.588), (3.500, 0.527, 0.563), (3.545, 0.516, 0.552), (3.560, 0.516, 0.552)])
    for s in (-1, 1):                                                  # lastre dei nomi, col pezzo di sopra a capanna
        x0, x1 = sorted((s * 0.655, s * 0.800))
        box(TR, x0, x1, 1.965, 2.935, -0.775, 0.785)
        a, b = s * 0.7985, s * 0.8045
        kit.add(NO, [kit.P(a if k < 4 else b, z, d) for k, (z, d) in enumerate(((1.99, -0.75), (1.99, 0.76), (2.915, 0.76), (2.915, -0.75)) * 2)],
                [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        x0, x1 = sorted((s * 0.712, s * 0.798))
        wedge(TR, x0, x1, [(0.765, 2.935), (0.765, 3.120), (0.0, 3.345), (-0.765, 3.120), (-0.765, 2.935)])
        box(TR, *sorted((s * 0.60, s * 0.715)), 2.935, 3.16, -0.60, 0.60)
    # fascia d'alloro: blocco dagli spigoli tondi, tondi sui fianchi
    R = lambda hx, z0, z1, r: [p for cx, cz, t in ((hx - r, z1 - r, 0), (r - hx, z1 - r, 1), (r - hx, z0 + r, 2), (hx - r, z0 + r, 3)) for p in kit.arc_pts(cx, cz, r, r, t * math.pi / 2, (t + 1) * math.pi / 2, 4)]
    tronco(TR, [(3.555, 0.525, 0.545), (3.605, 0.525, 0.545)])
    prism(TR, R(0.556, 3.600, 3.985, 0.045), -0.540, 0.545)
    tronco(TR, [(3.980, 0.514, 0.514), (4.062, 0.512, 0.512)])
    for s in (-1, 1):
        prima = scultura.volto(0, 0, s * math.pi / 2)
        prism(TR, R(0.40, 3.605, 3.980, 0.06), 0.50, 0.590)
        for r, d in ((0.215, 0.615), (0.190, 0.640), (0.150, 0.655), (0.060, 0.672)):
            disc(TR, 0.0, 3.790, r, 0.55, d, 28)
        kit.frame[:] = prima
    for giro in (0, math.pi):
        prima = scultura.volto(0, 0, giro)
        D = 0.545 if giro == 0 else 0.540
        box(OM, -0.505, 0.505, 3.612, 3.976, D - 0.02, D + 0.0015)          # fondo in ombra fra le foglie
        for r in range(4):
            z = 3.655 + 0.0925 * r
            for s in (-1, 1):
                for k in range(3):
                    foglia_alloro(s * (0.045 + 0.150 * k), z, D, s, 0.186, 0.085)
                    for dz in (-0.034, 0.034):
                        bacca(s * (0.226 + 0.150 * k), z + dz, D + 0.016, 0.0125)
        for s in (-1, 1):                                              # nastri incrociati
            nastro(TR, [(-s * 0.095, 3.975), (s * 0.055, 3.80), (s * 0.10, 3.61)], 0.050, D - 0.01, D + 0.040 - 0.004 * s)
        kit.frame[:] = prima


def foglia_alloro(x, z, d, s, lung, alto):
    """foglia a punta distesa verso l'esterno (s): parte rasa, sale verso la punta e lì fa gradino, col nervo in mezzo."""
    orlo = [(0.0, 0.30), (0.25, 0.47), (0.50, 0.49), (0.72, 0.38), (0.88, 0.20), (1.0, 0.0)]
    h = lambda a: 0.006 + 0.024 * a
    n = len(orlo)
    v = [kit.P(x + s * a * lung, z + q * b * alto, d + (h(a) if su else -0.003)) for q in (1, -1) for su in (1, 0) for a, b in orlo]
    v += [kit.P(x + s * a * lung, z, d + h(a) + 0.008 * (1 - a * a)) for a, b in orlo]
    f = []
    for i in range(n - 1):
        f += [[i, i + 1, n + i + 1, n + i][::-1], [2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i], [i, i + 1, 4 * n + i + 1, 4 * n + i], [4 * n + i, 4 * n + i + 1, 2 * n + i + 1, 2 * n + i]]
    kit.add(TR, v, [q[::-1] for q in f] if s > 0 else f)


def bacca(x, z, d, r):
    v = [kit.P(x + a * r, z + b * r, d + c * r) for a, b, c in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0.6, 0.6, 0.55), (-0.6, 0.6, 0.55), (-0.6, -0.6, 0.55), (0.6, -0.6, 0.55))]
    kit.add(TR, v, [[0, 1, 5], [1, 2, 6], [2, 3, 7], [3, 0, 8], [5, 1, 6, 4], [6, 2, 7, 4], [7, 3, 8, 4], [8, 0, 5, 4]])


def cippo(sol):
    sol(True)
    tronco(FU, [(4.055, fronte(4.055), fronte(4.055)), (6.070, fronte(6.07), fronte(6.07))])
    sol(False)
    for z0, z1, k in ((6.065, 6.085, 0.014), (6.080, 6.140, 0.0), (6.135, 6.152, 0.014), (6.150, 6.890, 0.0)):
        tronco(FU, [(z0, fronte(z0) - k, fronte(z0) - k), (z1, fronte(z1) - k, fronte(z1) - k)])
    tronco(FU, [(6.885, 0.325, 0.325), (7.045, 0.322, 0.322)])
    for testo, x0, x1, z in (("GALATINA", -0.148, 0.142, 4.640), ("AI SUOI CADUTI", -0.253, 0.242, 4.534), ("NELLA GRANDE GUERRA", -0.413, 0.382, 4.428), ("1915 – 1918", -0.188, 0.177, 4.325)):
        kit.inscription(testo, x0, x1, z, 0.056, fronte(z) + 0.0035, LE)
    # lampada: piatto di bronzo su mensola e globo color arancio
    zg, dg = 5.165, 0.62
    tube(FE, (-0.005, 4.86, fronte(4.86) - 0.02), (-0.005, 4.935, dg), 0.030, 0.045, 10)
    lathe(FE, -0.005, dg, 0.0, [(4.905, 0.040), (4.930, 0.100), (4.945, 0.126), (4.972, 0.130), (4.980, 0.112), (4.990, 0.066), (5.045, 0.060), (5.055, 0.075), (5.068, 0.075)], seg=20)
    lathe(GL, -0.005, dg, zg, [(0.118 * math.sin(t), 0.118 * math.cos(t)) for t in (math.pi * (k / 12 - 0.5) for k in range(2, 13))], seg=20)
    box(FE, -0.462, -0.115, 4.955, 4.965, fronte(4.95) - 0.01, fronte(4.95) + 0.012)                           # tubo del filo


# ---- bronzi --------------------------------------------------------------------------------------------------------------
def testa(file, alto, giro, giu, piega=0.0, tris=1500):
    """viso generico dei passanti (Microsoft Rocketbox, licenza MIT) senza capelli, alto `alto` metri dal mento alla cima, col centro nell'origine.
    giro > 0 = guarda verso la destra di chi osserva, giu > 0 = china."""
    prima = {k: set(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials", "images", "armatures", "actions")}
    bpy.ops.import_scene.fbx(filepath=os.path.join(RES, "Personaggi", file + ".fbx"))
    nuovi = [o for o in bpy.data.objects if o not in prima["objects"]]
    for o in nuovi:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    bpy.context.view_layer.update()
    ob = next(o for o in nuovi if o.type == "MESH" and any(m and "_head" in m.name for m in o.data.materials))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    k = next(i for i, m in enumerate(ob.data.materials) if m.name.split(".")[0].endswith("_head"))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    isole, visti = [], set()
    for v in bm.verts:
        if v in visti:
            continue
        isola, coda = {v}, [v]
        while coda:
            for e in coda.pop().link_edges:
                for w in e.verts:
                    if w not in isola:
                        isola.add(w)
                        coda.append(w)
        visti |= isola
        isole.append(isola)
    grande = max(isole, key=len)
    cima, avanti = max(v.co.z for v in grande), max(v.co.y for v in grande)
    tieni = set(grande)
    for p in isole:                                                    # gli occhi sono isole piccole nella metà davanti
        if len(p) < 200 and min(v.co.y for v in p) > avanti - 0.09 and min(v.co.z for v in p) > cima - 0.18:
            tieni |= p
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in tieni or v.co.z < cima - 0.275], context="VERTS")
    me = bpy.data.meshes.new("testa")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("testa", me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("alleggerisci", "DECIMATE")
    r.ratio = min(1.0, tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons)))
    bpy.context.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    cx, sc = sum(v.co.x for v in m2.vertices) / len(m2.vertices), alto / 0.225
    pezzo = [(-(v.co.x - cx) * sc, (v.co.z - cima + 0.112) * sc, (v.co.y - avanti + 0.105) * sc) for v in m2.vertices], [list(p.vertices) for p in m2.polygons]
    for k in ("objects", "meshes", "materials", "images", "armatures", "actions"):
        for x in [x for x in getattr(bpy.data, k) if x not in prima[k]]:
            getattr(bpy.data, k).remove(x)
    return gira(pezzo, giro, giu, piega)


def gira(pezzo, giro=0.0, giu=0.0, piega=0.0):
    """ruota un pezzo (vertici x, z, d attorno all'origine): prima inclina di lato, poi china, poi volta a destra. Gradi."""
    v, f = pezzo
    out = []
    g, c, p = (math.radians(a) for a in (giro, giu, piega))
    for x, z, d in v:
        x, z = x * math.cos(p) + z * math.sin(p), -x * math.sin(p) + z * math.cos(p)
        z, d = z * math.cos(c) - d * math.sin(c), z * math.sin(c) + d * math.cos(c)
        x, d = x * math.cos(g) + d * math.sin(g), -x * math.sin(g) + d * math.cos(g)
        out.append((x, z, d))
    return out, f


def elmetto():
    """elmetto Adrian: calotta ovale, falda, cresta e bordo. Origine al centro della falda, lungo in d."""
    prof = [(0.150, 0.0), (0.147, 0.030), (0.134, 0.066), (0.108, 0.094), (0.070, 0.112), (0.022, 0.122), (0.000, 0.126), (-0.012, 0.142), (-0.024, 0.158), (-0.031, 0.160), (-0.022, 0.140), (-0.004, 0.118)]
    v, f, n = [], [], 28
    for z, r in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((r * 0.86 * math.cos(a), z - (0.010 * abs(math.cos(a)) if r > 0.13 else 0), r * 1.10 * math.sin(a)))
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)] + [list(range(n))]
    c = [(math.cos(t), math.sin(t)) for t in (math.pi * (0.10 + 0.86 * k / 10) for k in range(11))]            # cresta da davanti a dietro
    o = len(v)
    for a, b in c:
        for x, k in ((-0.020, 0.99), (-0.013, 1.09), (0.013, 1.09), (0.020, 0.99)):
            v.append((x, 0.150 * k * b, 0.133 * k * a))
    f += [[o + 4 * i + k, o + 4 * i + k + 1, o + 4 * i + k + 5, o + 4 * i + k + 4] for i in range(10) for k in range(3)] + [[o, o + 1, o + 2, o + 3], [o + 40, o + 41, o + 42, o + 43]]
    for s in (-1, 1):                                                  # fregio davanti
        pass
    return v, f


def fante():
    """il fante in piedi sul masso: gamba destra avanti piegata, mano sinistra alla cinghia, moschetto lungo la gamba."""
    q = [("u", (0.088, 3.265, 1.020), (0.205, 0.185, 0.132)), ("u", (0.090, 3.375, 1.005), (0.215, 0.075, 0.100)), ("c", (0.075, 3.445, 1.005), (-0.090, 3.395, 1.000), 0.060, 0.055), ("c", (0.105, 3.450, 1.005), (0.275, 3.412, 1.000), 0.060, 0.055), ("c", (-0.030, 3.145, 1.025), (0.180, 3.145, 1.025), 0.128, 0.128),
         ("c", (-0.045, 3.030, 1.025), (0.180, 3.030, 1.025), 0.132, 0.132), ("c", (-0.030, 2.920, 1.030), (0.170, 2.920, 1.030), 0.138, 0.138)]
    ce = (0.070, 1.030)
    for k in range(40):                                                # falde della giubba, aperte davanti
        a = 2 * math.pi * k / 40
        c, s = math.cos(a), math.sin(a)
        if s > 0.86 and -0.30 < c < 0.12:
            continue
        q.append(("c", (ce[0] + 0.195 * c, 3.085, ce[1] + 0.128 * s), (ce[0] + 0.248 * c, 2.862 - 0.012 * c, ce[1] + 0.190 * s), 0.020, 0.014))
    q += catena([(-0.005, 3.10, 1.155), (-0.012, 2.98, 1.195), (-0.050, 2.856, 1.214)], 0.013) + catena([(0.050, 3.10, 1.158), (0.066, 2.98, 1.200), (0.115, 2.846, 1.218)], 0.014)
    q += catena([(0.068, 3.47, 1.100), (0.066, 3.33, 1.150), (0.060, 3.20, 1.152)], 0.012)                      # abbottonatura
    q += [("t", (0.086, 3.440, 1.010), (0.092, 3.512, 1.026), 0.086, 0.074), ("c", (0.090, 3.470, 1.020), (0.108, 3.590, 1.045), 0.057, 0.058)]
    spS, goS, poS = (-0.108, 3.370, 1.000), (-0.205, 3.105, 0.975), (-0.250, 2.885, 1.060)
    spD, goD, poD = (0.290, 3.385, 1.000), (0.402, 3.160, 1.060), (0.245, 3.200, 1.195)
    q += [("u", spS, (0.085, 0.082, 0.085)), ("c", spS, goS, 0.078, 0.070), ("c", goS, poS, 0.070, 0.056), ("t", lerp(goS, poS, 0.72), poS, 0.063, 0.066),
          ("u", spD, (0.086, 0.084, 0.086)), ("c", spD, goD, 0.080, 0.073), ("c", goD, poD, 0.074, 0.056), ("t", lerp(goD, poD, 0.62), lerp(goD, poD, 0.96), 0.066, 0.070)]
    for t in (0.35, 0.55, 0.78):                                       # pieghe delle maniche
        q += [("c", tuple(a + b for a, b in zip(lerp(goD, spD, t - 0.15), (0.052, 0.0, 0.030))), tuple(a + b for a, b in zip(lerp(goD, spD, t), (-0.020, 0.02, 0.066))), 0.016, 0.012),
              ("c", tuple(a + b for a, b in zip(lerp(goS, spS, t - 0.15), (-0.050, 0.0, 0.030))), tuple(a + b for a, b in zip(lerp(goS, spS, t), (0.028, 0.02, 0.060))), 0.016, 0.012)]
    q += catena([(-0.075, 3.335, 1.105), (-0.050, 3.24, 1.140), (-0.075, 3.17, 1.140)], 0.012) + catena([(0.235, 3.335, 1.105), (0.215, 3.26, 1.130)], 0.013)
    # calzoni
    anS, giS, caS = (-0.025, 2.850, 1.045), (-0.215, 2.505, 1.195), (-0.345, 2.165, 1.095)
    anD, giD, caD = (0.180, 2.860, 1.020), (0.222, 2.515, 1.065), (0.158, 2.065, 1.005)
    for an, gi in ((anS, giS), (anD, giD)):
        q += [("c", an, gi, 0.112, 0.090), ("c", lerp(an, gi, 0.25), lerp(an, gi, 0.72), 0.124, 0.106), ("u", tuple(a + b for a, b in zip(gi, (0, 0.03, 0.005))), (0.100, 0.085, 0.098))]
        for t, w in ((0.50, 0.030), (0.72, 0.024), (0.90, 0.020)):
            c = lerp(an, gi, t)
            q.append(("c", (c[0] - 0.070, c[1] + w, c[2] + 0.075), (c[0] + 0.080, c[1] - w, c[2] + 0.062), 0.017, 0.012))
    corpo = S("fante_corpo", q, 0.0105, 7000, 2)
    # gambali di fasce e scarponi
    q = []
    for gi, ca, k in ((giS, caS, 1.0), (giD, caD, 1.0)):
        su = tuple(a + b for a, b in zip(gi, (0, -0.035, 0)))
        r = [0.080, 0.086, 0.087, 0.083, 0.076, 0.068, 0.061, 0.056, 0.054, 0.055]
        for i in range(9):
            a, b = lerp(su, ca, i / 9), lerp(su, ca, (i + 1.12) / 9)
            die = -0.012 * math.sin(math.pi * i / 6) if i < 6 else 0
            q.append(("t", (a[0], a[1], a[2] + die), (b[0], b[1], b[2] + die), r[i] * 0.955, r[i] * 1.045))
    q += [("c", (-0.345, 2.17, 1.095), (-0.315, 2.112, 1.070), 0.052, 0.046), ("c", (-0.335, 2.115, 1.080), (-0.500, 2.105, 1.150), 0.050, 0.044), ("u", (-0.520, 2.098, 1.160), (0.072, 0.040, 0.052)), ("c", (-0.350, 2.165, 1.110), (-0.470, 2.125, 1.140), 0.046, 0.034),
          ("b", (-0.290, 2.060, 1.060), (0.045, 0.018, 0.040)), ("c", (-0.300, 2.066, 1.068), (-0.530, 2.066, 1.165), 0.034, 0.040)]
    q += [("c", (0.158, 2.07, 1.000), (0.158, 2.02, 0.985), 0.053, 0.048), ("c", (0.158, 2.015, 0.995), (0.164, 2.005, 1.170), 0.050, 0.046), ("u", (0.165, 1.996, 1.195), (0.054, 0.040, 0.075)), ("c", (0.158, 2.06, 1.020), (0.163, 2.025, 1.140), 0.046, 0.036),
          ("c", (0.158, 1.966, 0.985), (0.166, 1.964, 1.215), 0.036, 0.042)]
    for t in (0.2, 0.5, 0.8):
        q += [("c", (0.128, 2.085 - 0.045 * t, 1.050 + 0.10 * t), (0.190, 2.085 - 0.045 * t, 1.050 + 0.10 * t), 0.012, 0.012)]
    gambe = S("fante_gambe", q, 0.0085, 4200, 1)
    # giberne, cinturone, cinghie
    q = []
    for x, d, w in ((-0.152, 1.100, 0.024), (-0.076, 1.152, 0.034), (0.044, 1.164, 0.036), (0.140, 1.140, 0.034)):
        q += [("b", (x, 3.150, d), (w, 0.050, 0.034)), ("b", (x, 3.176, d + 0.006), (w + 0.004, 0.024, 0.036)), ("c", (x - w * 0.5, 3.152, d + 0.037), (x, 3.138, d + 0.041), 0.007, 0.007), ("c", (x + w * 0.5, 3.152, d + 0.037), (x, 3.138, d + 0.041), 0.007, 0.007),
              ("c", (x, 3.140, d + 0.036), (x, 3.112, d + 0.036), 0.008, 0.008)]
    q += [("c", (0.070 + 0.215 * math.cos(a), 3.122, 1.028 + 0.136 * math.sin(a)), (0.070 + 0.215 * math.cos(b), 3.122, 1.028 + 0.136 * math.sin(b)), 0.015, 0.015) for a, b in ((math.pi * k / 10, math.pi * (k + 1) / 10) for k in range(20))]
    for e in (-0.012, 0.0, 0.012):                                     # cinghie piatte
        q += catena([(-0.010 + e, 3.478, 1.000), (-0.018 + e, 3.462, 1.055), (-0.040 + e, 3.40, 1.104), (-0.066 + e, 3.30, 1.138), (-0.078 + e, 3.19, 1.158)], 0.0085)
        q += catena([(0.176 + e, 3.480, 1.000), (0.172 + e, 3.462, 1.058), (0.164 + e, 3.40, 1.112), (0.152 + e, 3.30, 1.166), (0.142 + e, 3.245, 1.228)], 0.0085)
    cuoi = S("fante_cuoi", q, 0.0072, 3600, 1)
    # mani e moschetto
    alto, basso = (-0.232, 3.222, 1.135), (-0.318, 2.085, 0.985)
    M = lambda z: lerp(alto, basso, (alto[1] - z) / (alto[1] - basso[1]))
    K = lambda z: tuple(a + b for a, b in zip(M(z), (-0.022, 0, 0.050)))
    q = [("u", (-0.243, 2.800, 1.090), (0.036, 0.055, 0.040))]
    for i in range(4):
        z = 2.812 - 0.0245 * i
        m = M(z)
        q += catena([(m[0] - 0.036, z, m[2] - 0.006), (m[0] - 0.026, z - 0.002, m[2] + 0.030), (m[0] + 0.006, z - 0.004, m[2] + 0.036), (m[0] + 0.030, z - 0.004, m[2] + 0.020)], 0.0135, 0.0115)
    q += catena([(-0.232, 2.835, 1.105), (-0.248, 2.835, 1.135), (-0.262, 2.818, 1.140)], 0.014, 0.012)
    q += [("u", (0.190, 3.215, 1.215), (0.052, 0.046, 0.034)), ("c", (0.245, 3.200, 1.195), (0.200, 3.212, 1.212), 0.036, 0.036)]
    for i in range(4):
        z = 3.252 - 0.025 * i
        q += catena([(0.192 - 0.004 * i, z, 1.236), (0.158, z + 0.003, 1.262), (0.130 + 0.004 * i, z + 0.002, 1.248), (0.128, z + 0.002, 1.222)], 0.0145, 0.012)
    q += catena([(0.200, 3.262, 1.215), (0.165, 3.282, 1.232), (0.134, 3.276, 1.236)], 0.0145, 0.012)
    mani = S("fante_mani", q, 0.0062, 2600, 1)
    for a, b, r0, r1 in ((3.222, 3.120, 0.0085, 0.0085), (3.150, 2.870, 0.0150, 0.0160), (2.870, 2.500, 0.0170, 0.0210), (2.500, 2.420, 0.0210, 0.0150), (2.420, 2.080, 0.0170, 0.0340)):
        tube(BR, K(a), K(b) if b > 2.3 else tuple(a + b for a, b in zip(M(b), (0, 0, -0.02))), r0, r1, 8)
    box(BR, -0.262, -0.250, 3.150, 3.232, 1.178, 1.190)
    tube(BR, (0.305, 3.090, 0.975), (0.318, 2.760, 0.930), 0.020, 0.012, 7)                                      # baionetta sul fianco
    tube(BR, (0.303, 3.130, 0.980), (0.305, 3.085, 0.975), 0.012, 0.012, 7)
    def assesta(p):
        """busto e gamba dritta due centimetri più a sinistra e più avanti, il piede sul masso resta fermo (controllo sulle foto)."""
        out = []
        for x, z, d in p[0]:
            w = min(1.0, max(0.0, (x + 0.24) / 0.20, (z - 2.45) / 0.35))
            out.append((x - 0.022 * w, z, d + 0.050 * w))
        return out, p[1]
    for p in (corpo, gambe, cuoi, mani):
        posa(BR, assesta(p), 0, 0, 0)
    posa(BR, testa("folla_uomo_02", 0.222, 68, -3, 0, 1900), 0.088, 3.642, 1.110)
    posa(BR, gira(elmetto(), 68, -22, 0), 0.066, 3.670, 1.100, 0.900)
    q = catena([(0.020, 3.610, 1.170), (0.055, 3.572, 1.178), (0.100, 3.548, 1.162), (0.114, 3.545, 1.130)], 0.0075)                                                       # soggolo
    posa(BR, S("fante_soggolo", q, 0.0045, 260, 1), 0, 0, 0)


def patria(sol):
    """la Patria con l'elmo crestato: insegna romana nella destra alzata, scudo al braccio sinistro, veste aderente."""
    lathe(BR, 0, 0, 0, [(0, 0)] * 2, seg=3) if False else None
    box(BR, -0.318, 0.312, 7.040, 7.120, -0.30, 0.30)
    # corpo
    q = [("u", (0.000, 8.270, 0.030), (0.243, 0.200, 0.172)), ("c", (-0.060, 8.440, 0.030), (0.065, 8.450, 0.030), 0.138, 0.138), ("c", (-0.050, 8.540, 0.030), (0.060, 8.545, 0.030), 0.136, 0.136),
         ("u", (0.010, 8.680, 0.025), (0.192, 0.180, 0.142)), ("c", (-0.120, 8.810, 0.015), (0.190, 8.780, 0.010), 0.080, 0.078), ("t", (0.015, 8.810, 0.020), (0.012, 8.900, 0.030), 0.110, 0.066),
         ("c", (0.015, 8.860, 0.025), (0.005, 9.010, 0.045), 0.062, 0.060), ("u", (0.000, 8.360, 0.140), (0.105, 0.120, 0.060)), ("u", (-0.088, 8.712, 0.122), (0.080, 0.080, 0.062)), ("u", (0.100, 8.706, 0.122), (0.080, 0.080, 0.062)), ("u", (0.004, 8.712, 0.035), (0.204, 0.128, 0.152))]
    q += [("c", (-0.115, 8.230, 0.040), (-0.125, 7.720, 0.105), 0.138, 0.098), ("u", (-0.125, 7.725, 0.125), (0.085, 0.100, 0.080)), ("c", (-0.125, 7.700, 0.095), (-0.115, 7.230, 0.030), 0.098, 0.082),
          ("c", (0.118, 8.230, 0.035), (0.130, 7.700, 0.085), 0.134, 0.096), ("u", (0.135, 7.670, 0.100), (0.082, 0.105, 0.080)), ("c", (0.130, 7.650, 0.070), (0.095, 7.220, -0.010), 0.098, 0.082),
          ("c", (0.000, 8.200, -0.030), (-0.020, 7.200, -0.050), 0.170, 0.150), ("c", (0.000, 8.200, -0.060), (-0.060, 7.180, -0.110), 0.160, 0.150), ("c", (0.000, 7.90, 0.030), (0.000, 7.20, 0.050), 0.110, 0.100)]
    spS, goS, poS = (-0.150, 8.840, 0.015), (-0.214, 9.205, 0.085), (-0.170, 9.560, 0.195)
    spD, goD, poD = (0.215, 8.780, 0.010), (0.290, 8.530, -0.050), (0.292, 8.575, 0.120)
    q += [("u", spS, (0.082, 0.090, 0.078)), ("c", spS, goS, 0.074, 0.056), ("c", lerp(spS, goS, 0.30), lerp(spS, goS, 0.70), 0.074, 0.066), ("c", goS, poS, 0.058, 0.036), ("c", lerp(goS, poS, 0.12), lerp(goS, poS, 0.45), 0.062, 0.054),
          ("u", spD, (0.084, 0.082, 0.080)), ("c", spD, goD, 0.072, 0.056), ("c", goD, poD, 0.056, 0.038), ("c", lerp(goD, poD, 0.1), lerp(goD, poD, 0.45), 0.058, 0.050)]
    corpo = S("patria_corpo", q, 0.0125, 6500, 4)
    # panneggio
    q = []
    for x0, d0, x1, d1, r0, r1 in ((0.012, 0.150, 0.016, 0.205, 0.008, 0.024), (0.034, 0.150, 0.050, 0.222, 0.008, 0.026), (0.052, 0.145, 0.086, 0.205, 0.008, 0.024)):         # fascio di pieghe in mezzo
        q += catena([(x0, 8.26, d0 - 0.020), (x0 + (x1 - x0) * 0.25, 7.98, d0 + 0.018), (x0 + (x1 - x0) * 0.6, 7.66, d1 - 0.022), (x1, 7.30, d1)], r0, r1)
    q += catena([(0.020, 7.32, 0.222), (0.052, 7.29, 0.236), (0.088, 7.33, 0.222)], 0.020)
    for z in (7.66, 7.58, 7.50, 7.42):                                 # il lembo a zig zag
        q.append(("c", (0.030, z, 0.226), (0.080, z - 0.045, 0.232), 0.013, 0.011))
    for x0, x1, d0, d1, z0, r in ((-0.225, -0.262, 0.030, 0.070, 8.10, 0.026), (-0.205, -0.222, 0.090, 0.140, 8.00, 0.024), (-0.165, -0.178, 0.140, 0.180, 7.80, 0.022), (-0.100, -0.120, 0.150, 0.190, 7.72, 0.019), (-0.050, -0.066, 0.125, 0.186, 7.86, 0.021),
                                  (-0.014, -0.022, 0.120, 0.190, 7.92, 0.021), (0.100, 0.118, 0.120, 0.165, 7.74, 0.021), (0.150, 0.132, 0.145, 0.120, 7.66, 0.019), (0.196, 0.146, 0.110, 0.080, 7.80, 0.023), (0.216, 0.154, 0.050, 0.030, 8.00, 0.025), (0.222, 0.156, -0.020, -0.030, 8.10, 0.026)):
        q += catena([(x0 * 0.97, z0, d0 * 0.93), (x0 + (x1 - x0) * 0.4, z0 + (7.155 - z0) * 0.35, d0 + (d1 - d0) * 0.45), (x0 + (x1 - x0) * 0.8, z0 + (7.155 - z0) * 0.7, d0 + (d1 - d0) * 0.8), (x1, 7.155, d1)], 0.006, r)
    for k in range(9):                                                 # dietro
        a = math.pi * (1.08 + 0.84 * k / 8)
        q += catena([(0.19 * math.cos(a), 8.20, -0.02 + 0.17 * math.sin(a)), (0.235 * math.cos(a) - 0.02, 7.65, -0.03 + 0.215 * math.sin(a)), (0.255 * math.cos(a) - 0.045, 7.155, -0.03 + 0.250 * math.sin(a))], 0.022, 0.032)
    q += catena([(-0.232, 8.05, -0.020), (-0.262, 7.86, -0.020), (-0.292, 7.700, -0.015)], 0.026, 0.026) + catena([(-0.225, 8.00, 0.020), (-0.245, 7.84, 0.025), (-0.262, 7.675, 0.030)], 0.026, 0.022)             # lembo sul fianco
    q += catena([(-0.235, 7.55, -0.060), (-0.272, 7.32, -0.060), (-0.300, 7.160, -0.050)], 0.036, 0.040) + catena([(-0.225, 7.45, 0.000), (-0.262, 7.25, 0.010), (-0.282, 7.155, 0.020)], 0.032, 0.036)
    # tunica a sbuffo e pieghe del seno
    q += catena([(-0.165, 8.625, 0.040), (-0.142, 8.592, 0.118), (-0.085, 8.612, 0.168), (0.000, 8.606, 0.162), (0.085, 8.580, 0.166), (0.150, 8.552, 0.128), (0.172, 8.560, 0.040)], 0.0125)
    for a, b, c in (((0.185, 8.835, 0.070), (0.080, 8.770, 0.150), (-0.060, 8.640, 0.172)), ((0.150, 8.850, 0.075), (0.020, 8.790, 0.150), (-0.150, 8.735, 0.150)), ((0.110, 8.862, 0.075), (0.000, 8.822, 0.125), (-0.130, 8.800, 0.105)),
                    ((0.205, 8.800, 0.060), (0.150, 8.700, 0.168), (0.040, 8.620, 0.168)), ((-0.170, 8.770, 0.080), (-0.130, 8.680, 0.178), (-0.120, 8.610, 0.160))):
        q += catena([a, b, c], 0.0125, 0.010)
    q += catena([(0.215, 8.845, 0.050), (0.262, 8.760, 0.075), (0.300, 8.690, 0.060)], 0.020, 0.016) + catena([(0.235, 8.835, 0.020), (0.285, 8.745, 0.030), (0.315, 8.690, 0.020)], 0.022, 0.018)               # manica corta
    q += [("c", (-0.120, 7.165, 0.110), (-0.130, 7.150, 0.215), 0.044, 0.034), ("u", (-0.132, 7.142, 0.235), (0.044, 0.022, 0.036)), ("c", (-0.015, 7.165, 0.120), (-0.010, 7.150, 0.235), 0.044, 0.034), ("u", (-0.008, 7.142, 0.255), (0.044, 0.022, 0.036))]
    vesti = S("patria_vesti", q, 0.0098, 7500, 1)
    # mani, insegna, capelli
    A = lambda z: (-0.114 + (-0.235 + 0.114) * (10.34 - z) / (10.34 - 8.437), z, 0.165 + 0.062 * (z - 8.437))
    q = [("u", (-0.170, 9.630, 0.218), (0.040, 0.060, 0.040))]
    for i in range(4):
        z = 9.705 - 0.030 * i
        m = A(z)
        q += catena([(m[0] + 0.036, z, m[2] - 0.014), (m[0] + 0.030, z, m[2] + 0.026), (m[0] - 0.004, z - 0.003, m[2] + 0.038), (m[0] - 0.034, z - 0.004, m[2] + 0.018)], 0.0165, 0.014)
    q += catena([(-0.192, 9.67, 0.215), (-0.194, 9.705, 0.240), (-0.172, 9.730, 0.262)], 0.018, 0.014)
    q += [("u", (0.292, 8.575, 0.140), (0.040, 0.050, 0.036))] + [r for i in range(4) for r in catena([(0.322, 8.612 - 0.027 * i, 0.128), (0.312, 8.610 - 0.027 * i, 0.172), (0.276, 8.606 - 0.027 * i, 0.180), (0.262, 8.606 - 0.027 * i, 0.150)], 0.0155, 0.013)]
    for a, b, r in (((0.085, 9.03, -0.02), (0.130, 8.965, 0.000), 0.040), ((0.110, 9.00, 0.010), (0.172, 8.925, 0.020), 0.036), ((0.080, 8.97, 0.000), (0.150, 8.885, 0.010), 0.036), ((0.060, 9.00, -0.05), (0.080, 8.86, -0.06), 0.050),
                    ((0.000, 9.00, -0.07), (0.000, 8.85, -0.075), 0.055), ((-0.070, 9.01, -0.03), (-0.075, 8.90, -0.030), 0.034)):
        q += [("c", a, b, r, r * 0.72)]
    q += [("u", (0.13 + 0.05 * math.cos(2.4 * k), 8.935 + 0.036 * math.sin(2.4 * k), 0.015 + 0.02 * math.cos(1.7 * k)), (0.022, 0.018, 0.022)) for k in range(7)]
    mani = S("patria_mani", q, 0.0078, 3400, 1)
    for p in (corpo, vesti, mani):
        posa(BR, p, 0, 0, 0)
    tube(BR, A(8.437), A(10.36), 0.0185, 0.0165, 8)
    tube(BR, A(8.425), A(8.470), 0.026, 0.024, 8)
    # elmo con la cresta, viso
    posa(BR, testa("folla_donna_03", 0.262, -6, 7, 0, 1900), 0.006, 9.062, 0.052)
    q = [("u", (0, 0.070, -0.008), (0.117, 0.112, 0.138)), ("u", (0, 0.010, -0.052), (0.112, 0.090, 0.096))]
    q += [("c", (0.112 * math.cos(a), 0.052 + 0.022 * math.sin(a), 0.010 + 0.128 * math.sin(a)), (0.112 * math.cos(b), 0.052 + 0.022 * math.sin(b), 0.010 + 0.128 * math.sin(b)), 0.0135, 0.0135) for a, b in ((math.pi * (0.03 + 0.94 * k / 9), math.pi * (0.03 + 0.94 * (k + 1) / 9)) for k in range(9))]
    q += [("u", (s * 0.112, 0.075, 0.020), (0.022, 0.040, 0.040)) for s in (-1, 1)] + [("c", (0, 0.150, 0.075), (0, 0.170, -0.060), 0.026, 0.026)]
    posa(BR, gira(S("patria_elmo", q, 0.0085, 1500, 2), -6, 5), 0.006, 9.062, 0.052, 0.96)
    arco = [(-0.020 + r * math.cos(t), 9.150 + 0.98 * r * math.sin(t)) for r, tt in ((0.222, [math.radians(g) for g in range(14, 217, 13)]), (0.150, [math.radians(g) for g in range(216, 13, -13)])) for t in tt]
    n = len(arco) // 2
    prima = scultura.volto(0.008, 0.045, math.radians(-6))
    v = [kit.P(x, z, d) for i in range(n) for x, (d, z) in ((-0.040, arco[i]), (0.040, arco[i]), (0.040, arco[2 * n - 1 - i]), (-0.040, arco[2 * n - 1 - i]))]
    kit.add(BR, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)] + [[0, 1, 2, 3], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])
    for x in (-0.022, 0.0, 0.022):                                     # crini
        tubi = [(x, arco[i][1] + 0.004 * math.sin(math.radians(14 + 13 * i)), arco[i][0] + 0.004 * math.cos(math.radians(14 + 13 * i))) for i in range(n)]
        for a, b in zip(tubi, tubi[1:]):
            tube(BR, a, b, 0.006, 0.006, 4)
    kit.frame[:] = prima
    # scudo tondo visto di taglio
    prof, seg, v, f = [(0.004, 0.0), (0.004, 0.300), (-0.004, 0.318), (-0.012, 0.338), (0.006, 0.342), (0.022, 0.328), (0.045, 0.270), (0.062, 0.180), (0.072, 0.080), (0.074, 0.0)], 36, [], []
    ce, gz = (0.288, 8.466, 0.010), math.radians(13)
    for h, r in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            x, z, d = h - (0.03 if h == 0.004 else 0), r * math.sin(a), r * math.cos(a)
            v.append((ce[0] + x * math.cos(gz) + d * math.sin(gz) + 0.030 * z, ce[1] + z, ce[2] + d * math.cos(gz) - x * math.sin(gz)))
    f = [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(1, len(prof) - 2) for i in range(seg)]
    kit.add(BR, [kit.P(*p) for p in v[seg:]] , [[k - seg for k in q] for q in f] + [list(range(seg)), [(len(prof) - 3) * seg + k for k in range(seg)]])
    tube(BR, (0.290, 8.70, 0.155), (0.286, 8.44, 0.155), 0.014, 0.014, 6)
    # in cima: pomo, corona d'alloro, tavoletta, aquila
    x0, d0 = -0.113, 0.288
    lathe(BR, x0, d0, 0, [(10.325, 0.018), (10.335, 0.034), (10.352, 0.038), (10.366, 0.026), (10.375, 0.018)], seg=10)
    q = [("c", (x0 + 0.050 * math.cos(a), 10.423 + 0.050 * math.sin(a), d0), (x0 + 0.050 * math.cos(b), 10.423 + 0.050 * math.sin(b), d0), 0.0125, 0.0125) for a, b in ((2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16) for k in range(16))]
    for k in range(18):
        a = 2 * math.pi * k / 18
        q.append(("u", (x0 + 0.060 * math.cos(a), 10.423 + 0.060 * math.sin(a), d0 + 0.010 * (-1) ** k), (0.014, 0.010, 0.012), a))
    posa(BR, S("patria_corona", q, 0.0062, 900, 1), 0, 0, 0)
    box(BR, x0 - 0.107, x0 + 0.107, 10.502, 10.612, d0 - 0.016, d0 + 0.016)
    for x, w, z, h in ((0, 0.107, 10.507, 0.005), (0, 0.107, 10.607, 0.005)):
        box(BR, x0 - w, x0 + w, z - h, z + h, d0 + 0.014, d0 + 0.021)
    for s in (-1, 1):
        box(BR, x0 + s * 0.102 - 0.005, x0 + s * 0.102 + 0.005, 10.505, 10.609, d0 + 0.014, d0 + 0.021)
    kit.inscription("SPQR", x0 - 0.082, x0 + 0.082, 10.557, 0.055, d0 + 0.0178, "cad_lettere_chiare")
    q = [("c", (x0, 10.615, d0), (x0, 10.675, d0), 0.018, 0.030), ("c", (x0, 10.675, d0 + 0.005), (x0 + 0.004, 10.750, d0 + 0.012), 0.034, 0.026), ("c", (x0 + 0.004, 10.750, d0 + 0.012), (x0 - 0.002, 10.792, d0 + 0.018), 0.019, 0.019),
         ("c", (x0 - 0.004, 10.792, d0 + 0.022), (x0 - 0.026, 10.784, d0 + 0.036), 0.012, 0.005)]
    for s in (-1, 1):
        q += catena([(x0 + s * 0.022, 10.735, d0), (x0 + s * 0.085, 10.768, d0 - 0.012), (x0 + s * 0.165, 10.802, d0 - 0.020)], 0.017, 0.010)
        q += [("u", (x0 + s * 0.085, 10.750, d0 - 0.008), (0.070, 0.022, 0.010), s * -0.35)]
        q += [("c", (x0 + s * (0.040 + 0.026 * k), 10.746 + 0.011 * k, d0 - 0.008), (x0 + s * (0.052 + 0.027 * k), 10.700 + 0.017 * k, d0 - 0.004), 0.013, 0.007) for k in range(5)]
    posa(BR, S("patria_aquila", q, 0.0062, 1300, 1), 0, 0, 0)


def quadriga():
    """rilievo di bronzo sul retro: la Vittoria alata guida il cocchio, i cavalli s'impennano verso sinistra."""
    prima = scultura.volto(0, 0, math.pi)
    prism(TR, [(-0.655, 2.930), (-0.655, 3.140), (0.0, 3.385), (0.655, 3.140), (0.655, 2.930)], 0.60, 0.800)
    box(TR, -0.655, 0.655, 1.96, 2.935, 0.55, 0.770)
    prism(BF, [(-0.465, 2.900), (-0.465, 3.070), (0.0, 3.275), (0.465, 3.070), (0.465, 2.900)], 0.78, 0.815)
    box(BF, -0.625, 0.625, 1.985, 2.925, 0.75, 0.792)
    wedge(BF, -0.625, 0.625, [(0.790, 1.985), (0.838, 1.985), (0.812, 2.010), (0.798, 2.045), (0.790, 2.08)])
    Q = lambda px, py, h=0.02: ((px - 582) / 609, 1.99 + 0.93 * ((965 - 50 * (px - 170) / 795) - py) / ((965 - 50 * (px - 170) / 795) - (355 - 75 * (px - 205) / 755)), h)
    F = lambda punti, r0, r1=None: catena([Q(*p) for p in punti], r0, r1)
    q = []
    # cavallo più lontano (testa bassa), secondo, primo
    q += F([(400, 520, -0.004), (345, 492, 0.002), (300, 492, 0.006), (276, 535, 0.008)], 0.052, 0.030) + F([(276, 540, 0.010), (270, 575, 0.012), (288, 612, 0.010)], 0.029, 0.017) + F([(272, 545, 0.012), (262, 532, 0.012)], 0.009, 0.005)
    q += F([(340, 540, 0.0), (300, 625, 0.004), (290, 690, 0.002), (300, 745, 0.0)], 0.024, 0.010)
    q += F([(415, 590, 0.010), (398, 500, 0.014), (384, 410, 0.018)], 0.066, 0.036) + F([(388, 394, 0.022), (366, 440, 0.024), (366, 498, 0.018)], 0.035, 0.022) + F([(392, 380, 0.02), (386, 362, 0.02)], 0.009, 0.005) + F([(420, 385, 0.014), (430, 440, 0.014), (432, 520, 0.010)], 0.014, 0.012)
    q += F([(400, 590, 0.014), (335, 560, 0.020), (312, 590, 0.022), (290, 640, 0.018), (262, 690, 0.014)], 0.029, 0.011)
    posa(BR, S("caduti_cavalli", q, 0.0068, 3400, 1), 0, 0, 0.788)
    q = []
    q += F([(445, 615, 0.034), (520, 640, 0.036), (585, 660, 0.034)], 0.092, 0.084) + F([(450, 580, 0.036), (474, 490, 0.038), (492, 415, 0.040)], 0.068, 0.036) + F([(490, 404, 0.050), (452, 424, 0.054), (412, 462, 0.046)], 0.038, 0.023) + F([(478, 436, 0.050), (462, 446, 0.050)], 0.030)
    q += F([(494, 388, 0.04), (502, 368, 0.04)], 0.010, 0.005) + F([(468, 402, 0.052), (474, 398, 0.05)], 0.008) + F([(512, 405, 0.036), (519, 470, 0.034), (508, 545, 0.030), (490, 590, 0.03)], 0.017, 0.012)
    q += F([(405, 640, 0.048), (356, 662, 0.056), (342, 705, 0.056), (350, 745, 0.050), (368, 778, 0.044)], 0.032, 0.014) + F([(405, 612, 0.036), (350, 590, 0.044), (318, 612, 0.046), (280, 650, 0.040), (224, 694, 0.032)], 0.030, 0.012)
    q += F([(590, 690, 0.038), (556, 775, 0.044)], 0.066, 0.036) + F([(556, 780, 0.044), (590, 836, 0.044), (548, 880, 0.038), (506, 916, 0.034)], 0.030, 0.013)
    q += F([(560, 715, 0.018), (528, 800, 0.024)], 0.056, 0.030) + F([(528, 812, 0.026), (470, 796, 0.028), (440, 832, 0.024), (380, 868, 0.020)], 0.026, 0.012) + F([(470, 850, 0.008), (436, 872, 0.010), (408, 912, 0.010)], 0.018, 0.010)
    q += F([(618, 690, 0.026), (648, 712, 0.028), (646, 765, 0.022), (632, 812, 0.016)], 0.017, 0.016)
    posa(BR, S("caduti_cavallo", q, 0.0068, 4200, 1), 0, 0, 0.806)
    q = []
    # cocchio
    for a, b in ((2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20) for k in range(20)):
        q += F([(700 + 56 * math.cos(a), 817 + 84 * math.sin(a), 0.036), (700 + 56 * math.cos(b), 817 + 84 * math.sin(b), 0.036)], 0.0125)
    q += [r for t in (0.45, 0.45 + math.pi / 2) for r in F([(700 + 50 * math.cos(t), 817 + 76 * math.sin(t), 0.034), (700 - 50 * math.cos(t), 817 - 76 * math.sin(t), 0.034)], 0.011)] + [("u", Q(700, 817, 0.040), (0.026, 0.026, 0.020))]
    q += F([(665, 660, 0.026), (668, 620, 0.030), (735, 605, 0.030), (740, 650, 0.030), (700, 662, 0.028), (668, 660, 0.026)], 0.014) + F([(690, 690, 0.012), (705, 740, 0.014), (760, 790, 0.014)], 0.050, 0.030)
    # Vittoria
    q += [("u", Q(706, 366, 0.036), (0.040, 0.048, 0.036)), ("u", Q(720, 350, 0.030), (0.044, 0.032, 0.032))] + F([(712, 395, 0.028), (722, 430, 0.030), (735, 500, 0.026)], 0.036, 0.056) + F([(700, 420, 0.034), (640, 445, 0.040), (585, 448, 0.040), (575, 415, 0.040)], 0.026, 0.012)
    q += F([(752, 430, 0.034), (775, 470, 0.044), (748, 490, 0.046)], 0.026, 0.018) + F([(715, 510, 0.022), (705, 600, 0.022), (690, 660, 0.018)], 0.062, 0.066)
    for k in range(5):
        q += F([(770, 415 + 14 * k, 0.018), (830, 385 + 24 * k, 0.026), (900, 325 + 42 * k, 0.022)], 0.020, 0.026)
        q += F([(745, 560 + 8 * k, 0.016), (790, 580 + 18 * k, 0.026), (825 - 10 * k, 580 + 28 * k, 0.020)], 0.018, 0.018)
    q += F([(745, 400, 0.014), (755, 340, 0.018), (765, 300, 0.014)], 0.030, 0.018)
    posa(BR, S("caduti_quadriga", q, 0.0068, 5200, 1), 0, 0, 0.790)
    kit.frame[:] = prima


def palmette():
    """palme nane (Chamaerops) attorno alla base, come nelle foto: ventagli tagliati."""
    rng = random.Random(28)
    for x, d, k in ((3.85, 1.30, 1.55), (3.90, -1.25, 1.75), (-3.90, 0.35, 1.35), (-2.40, -3.90, 1.60), (1.50, -3.95, 1.45)):
        z0 = -0.02
        for n in range(17):
            a, su = 2 * math.pi * n / 17 * 2.4 + rng.uniform(-0.3, 0.3), rng.uniform(0.35, 1.35)
            ln, r = k * rng.uniform(0.45, 0.85), k * rng.uniform(0.34, 0.50)
            u = (math.cos(a) * math.cos(su), math.sin(su), math.sin(a) * math.cos(su))
            c = (x + u[0] * ln, z0 + u[1] * ln, d + u[2] * ln)
            tube("cad_gambo", (x + u[0] * 0.05, z0, d + u[2] * 0.05), c, 0.011, 0.007, 4)
            t, giu = (-math.sin(a), 0.0, math.cos(a)), su - 0.75
            w = (math.cos(a) * math.cos(giu), math.sin(giu), math.sin(a) * math.cos(giu))
            m, v = 11, [kit.P(*c)]
            for j in range(m):
                b = math.radians(-105 + 210 * j / (m - 1))
                for e, l in ((-0.060, 0.62), (0.0, 1.0), (0.060, 0.62)):
                    p = [c[q] + r * l * (math.cos(b + e * 1.4) * w[q] + math.sin(b + e * 1.4) * t[q]) - (0.16 * r * l * l if q == 1 else 0) for q in range(3)]
                    v.append(kit.P(*p))
            f = [[0, 1 + 3 * j, 2 + 3 * j, 3 + 3 * j] for j in range(m)] + [[0, 3 + 3 * j, 4 + 3 * j] for j in range(m - 1)]
            kit.add(FO, v, f)
            kit.add(FO, v, [q[::-1] for q in f])


# ---- texture ---------------------------------------------------------------------------------------------------------------
def dipingi(nome, n, f):
    """texture propria: f(u, v) rende i colori; u, v = metri / kit.TILE, quindi macchie e colature cadono al posto giusto."""
    v, u = (np.mgrid[0:n, 0:n] + 0.5) / n
    t = np.clip(f(u, v), 0, 1)
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    im = bpy.data.images.new(nome, n, n)
    im.pixels[:] = np.concatenate([t, np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    im.filepath_raw = os.path.join(kit.HERE, "textures", "galatina_cad_" + nome.split("_", 1)[1] + ".png")
    im.file_format = "PNG"
    im.save()
    return im


def texture():
    rng = np.random.default_rng(1928)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        A = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (A(0, 0) * (1 - fx) + A(1, 0) * fx) * (1 - fy) + (A(0, 1) * (1 - fx) + A(1, 1) * fx) * fy

    def travertino(nome, n, strati, fori, forza=0.045):
        """vene orizzontali e forellini scuri allungati."""
        t = 1 + morbido(n, 6, 40) * forza * strati + morbido(n, 5, 5) * forza + morbido(n, 30, 90) * 0.02 + rng.uniform(-0.025, 0.025, (n, n))
        t = t * (1 - 0.075 * (rng.random((n, n)) < fori * 3) * (morbido(n, 9, 26) > -0.3))
        return np.array(kit.COLORS[nome]) * t[..., None]

    def macchia(t, quanto, colore):
        q = np.clip(quanto, 0, 1)[..., None]
        return t * (1 - q) + t * np.array(colore) * q * 1.25

    VERDE, RUGGINE = (0.640, 0.775, 0.705), (0.730, 0.660, 0.530)
    intorno = lambda u, x, tile, l: np.exp(-(((u - x / tile + 0.5) % 1.0 - 0.5) * tile / l) ** 2)

    def fusto(u, v):
        t = travertino(FU, 256, 0.7, 0.020, 0.035)
        alto = np.clip(((v * 3.2 - (4.05 % 3.2)) % 3.2) / 3.0, 0, 1)          # 0 in basso, 1 in cima al cippo
        r = np.repeat(morbido(256, 40, 4)[:1], 256, 0) * 0.5 + morbido(256, 24, 5) * 0.4 + 0.35
        t = macchia(t, (intorno(u, -0.24, 3.2, 0.16) * 0.9 + intorno(u, 0.05, 3.2, 0.10) * 0.35) * (0.25 + 0.75 * alto) * r, VERDE)
        return macchia(t, intorno(u, -0.01, 3.2, 0.035) * (alto < 0.30) * (0.55 + r * 0.4), RUGGINE)

    def roccia(u, v):
        t = travertino(RO, 256, 1.3, 0.060, 0.065)
        t *= (1 + np.repeat(rng.uniform(-0.025, 0.025, (256, 1)), 256, 1))[..., None]
        return macchia(t, intorno(u, -0.44, 3.2, 0.10) * (0.75 + 0.5 * morbido(256, 12, 20)), VERDE)

    def nomi(u, v):
        t = travertino(NO, 256, 0.4, 0.014, 0.05)
        z, y = (v * 1.6 - 1.99 % 1.6) % 1.6, (u * 1.6 + 0.76) % 1.6           # metri dal bordo basso e da quello sinistro della lastra
        riga = ((z - 0.075) / 0.0435)
        k, fr = np.floor(riga).astype(int), riga % 1.0
        scritto = np.zeros((256, 256), bool)
        lung = rng.uniform(0.09, 0.165, (24, 6))
        for c, x0 in enumerate((0.09, 0.32, 0.58, 0.79, 1.06, 1.27)):
            ok = (k >= 0) & (k < 19)
            scritto |= ok & (fr > 0.22) & (fr < 0.80) & (y > x0) & (y < x0 + lung[np.clip(k, 0, 23), c])
        lettere = rng.random((256, 256)) < 0.72                                # trattini rotti: righe incise, niente nomi veri
        return np.where((scritto & lettere)[..., None], t * 0.42, t)

    def bronzo(nome):
        def f(u, v):
            t = np.ones((256, 256, 3)) * np.array(kit.COLORS[nome])
            r = morbido(256, 64, 12) * 0.40 + morbido(256, 28, 14) * 0.40 + morbido(256, 7, 7) * 0.45 + rng.uniform(-0.25, 0.25, (256, 256))
            q = np.clip(0.32 + r * 0.60, 0, 1)[..., None]
            t = t * (1 - q) + t * np.array((1.10, 1.30, 1.28)) * q
            c = np.clip(morbido(256, 52, 13) * 1.2 - 0.50, 0, 0.5)[..., None]                       # verderame chiaro a colature corte
            return (t * (1 - c) + t * np.array((1.50, 1.72, 1.62)) * c) * (1 + rng.uniform(-0.04, 0.04, (256, 256)))[..., None]
        return f

    return {FU: dipingi(FU, 256, fusto), RO: dipingi(RO, 256, roccia), NO: dipingi(NO, 256, nomi), BR: dipingi(BR, 256, bronzo(BR)), BF: dipingi(BF, 128, lambda u, v: bronzo(BF)(u, v)[::2, ::2]),
            TR: dipingi(TR, 256, lambda u, v: travertino(TR, 256, 1.0, 0.026)), GR: dipingi(GR, 256, lambda u, v: travertino(GR, 256, 1.8, 0.030, 0.065)),
            LA: dipingi(LA, 128, lambda u, v: travertino(LA, 128, 1.2, 0.030, 0.07))}


def patina(ob):
    """bronzo senza giunte: una proiezione sola per tutta la figura, niente spigoli finti fra i triangoli piccoli."""
    me, k = ob.data, ob.data.materials.find(BR)
    uv, minuti = me.uv_layers[0].data, set()
    for p in me.polygons:
        if p.material_index != k:
            continue
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((c.x + 0.7 * c.y) / kit.TILE[BR], c.z / kit.TILE[BR])
        if p.area < 0.003:
            minuti.update(p.edge_keys)
    for e in me.edges:
        if e.key in minuti:
            e.use_edge_sharp = False


def volta(ob):
    """cippo e roccia: le colature verdi e di ruggine stanno solo davanti, sulle altre facce la texture scorre di lato."""
    me = ob.data
    uv, quali = me.uv_layers[0].data, {me.materials.find(FU): 0.5, me.materials.find(RO): 0.35}
    for p in me.polygons:
        if p.material_index not in quali:
            continue
        n, t = p.normal, kit.TILE[me.materials[p.material_index].name]
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.80:
                uv[li].uv = (c.x / t, c.y / t)
            elif n.y < 0 and abs(n.y) >= abs(n.x):
                uv[li].uv = (c.x / t, c.z / t)
            else:
                uv[li].uv = ((c.x if abs(n.y) >= abs(n.x) else -c.y) / t + quali[p.material_index], c.z / t)


def main():
    bozza = "bozza" in sys.argv
    kit.COLORS.update({"foglie_ciotola": (0.250, 0.350, 0.170), "cad_lettere_chiare": (0.430, 0.465, 0.390), OM: (0.560, 0.510, 0.430), "cad_gambo": (0.400, 0.440, 0.250)})
    for f in ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            kit._font = bpy.data.fonts.load(f)
            break
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    base(sol)
    ciotole()
    piedistallo(sol)
    cippo(sol)
    fante()
    patria(sol)
    quadriga()
    palmette()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    patina(ob)
    volta(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.14                                  # anche da lontano le statue tengono testa, mani e gambe
    ob["lod1_fermi"] = ",".join((NO, OM, "cad_lettere_chiare"))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
