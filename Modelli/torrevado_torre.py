"""
Torre Vado (Morciano di Leuca, Cinquecento): la torre tonda sul porticciolo, a scarpa fino al cordone e coronata di beccatelli e merli, restaurata e
intonacata. Attorno il muro merlato con la porticina, il cancello fra due pilastri coi vasi, il muro a scarpa col muso tondo e il comignolo, gli scalini
che salgono dalla banchina sullo zoccolo di roccia.

    blender -b Modelli/torrevado_torre.blend --python Modelli/torrevado_torre.py [-- bozza]
    blender -b Modelli/torrevado_torre.blend --python Tools/blender_landmark.py -- esporta

Misure da sei foto risolte insieme (scarto medio un pixel), con la scala del DBT e le ortofoto: Tools/sorgenti/torrevado_torre/LEGGIMI.md.
Coordinate della ricetta: metri a levante e a tramontana dal centro della torre (x, y di Blender); le quote partono dal piede della torre, H() le porta
su quelle del modello, che ha lo zero sul terreno del gioco. az = gradi da tramontana verso levante.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intonaco  # noqa: E402
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from roccia import liscio  # noqa: E402

ID = "torrevado_torre"
p_ = "vado_"
TL, TP = TELE = p_ + "levante", p_ + "ponente"
IN, IO, DA, MG, MC, SC = (p_ + s for s in ("intonaco", "ombra", "davanzale", "muro", "copertina", "scarpa"))
LE, LP, FE, VE, BU, CO, TT = (p_ + s for s in ("cancello", "portone", "ferro", "vetro", "buio", "cotto", "terrazzo"))
RO, R2, ZO, SM, CE, AS, AR, TE, ER, CB, ST = (p_ + s for s in ("roccia", "roccia_scura", "zoccolo", "muro_a_secco", "cemento", "asfalto", "asfalto_rotto", "terra", "erba", "lastrico", "scalini"))
VI, VF, VO, SE, FI, FC, FG, AG = (p_ + s for s in ("foglie_scure", "foglie", "foglie_vive", "secco", "fico", "fico_chiaro", "fico_giallo", "agave"))
kit.COLORS.update({TL: (0.8, 0.8, 0.8), TP: (0.8, 0.8, 0.8), IN: (0.785, 0.635, 0.480), IO: (0.67, 0.54, 0.405), DA: (0.80, 0.73, 0.62), MG: (0.70, 0.58, 0.44), MC: (0.72, 0.60, 0.46), SC: (0.735, 0.59, 0.445),
                   LE: (0.225, 0.135, 0.095), LP: (0.36, 0.225, 0.15), FE: (0.13, 0.125, 0.12), VE: (0.15, 0.185, 0.215), BU: (0.07, 0.06, 0.055), CO: (0.765, 0.60, 0.45), TT: (0.70, 0.60, 0.49),
                   RO: (0.60, 0.51, 0.395), R2: (0.50, 0.435, 0.345), ZO: (0.675, 0.55, 0.415), SM: (0.62, 0.55, 0.44), CE: (0.70, 0.60, 0.485), AS: (0.44, 0.405, 0.37), AR: (0.52, 0.455, 0.385), TE: (0.605, 0.50, 0.375), ER: (0.46, 0.45, 0.26),
                   CB: (0.62, 0.575, 0.515), ST: (0.665, 0.56, 0.435), VI: (0.135, 0.185, 0.085), VF: (0.27, 0.34, 0.135), VO: (0.42, 0.48, 0.18), SE: (0.66, 0.56, 0.33),
                   FI: (0.215, 0.305, 0.150), FC: (0.300, 0.390, 0.200), FG: (0.50, 0.50, 0.25), AG: (0.30, 0.375, 0.290)})
kit.TILE.update({TL: 1.0, TP: 1.0, IN: 4.0, IO: 2.0, DA: 2.0, MG: 3.0, MC: 2.5, SC: 4.0, LE: 1.0, LP: 1.0, FE: 1.0, VE: 1.0, BU: 1.0, CO: 2.0, TT: 3.0, RO: 3.0, R2: 3.0, ZO: 3.0, SM: 2.0, CE: 4.0, AS: 4.0, AR: 4.0, TE: 4.0, ER: 4.0,
                 CB: 4.0, ST: 2.0, VI: 1.0, VF: 1.0, VO: 1.0, SE: 1.0, FI: 1.0, FC: 1.0, FG: 1.0, AG: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + TELE + (IO, VE, RO, ZO, SM, CE, AS, AR, TE, ER, CB)

HB = 1.10                                                  # quota del piede della torre sul terreno del gioco nel punto del luogo
H = lambda z: z + HB
R0, R1, R2_, RP, ZT, ZP, ZN, ZM = 5.82, 5.05, 5.00, 5.12, 5.585, 9.60, 10.59, 11.07     # raggi a terra, al cordone, sotto il parapetto e del parapetto; quote di cordone, parapetto, vuoti e cime dei merli
PEND = (R0 - R1) / ZT
SOPRA, SOTTO = dict(w=0.413, zs=6.63, zp=7.95, za=8.75), dict(w=0.318, zs=2.93, zp=3.93, za=4.55)      # le finestre: mezza luce, davanzale, imposta, punta
AZ = (236.3, 218.6, 144.0, 124.7, 43.6, 322.1)
CADITOIE = ((231.5, 238.6), (121.3, 128.4), (39.0, 46.4), (316.0, 323.0))
N1, N2, N3 = roccia.Rumore(181), roccia.Rumore(182), roccia.Rumore(183)
ter = tc.terreno(ID)
suolo_gioco = np.vectorize(lambda x, y: ter(x, -y), otypes=[float])
RAG = lambda z: np.where(np.asarray(z, float) < ZT, R1 + (ZT - np.asarray(z, float)) * PEND, R1 + (R2_ - R1) * (np.asarray(z, float) - ZT) / (ZP - ZT))
polo = lambda az, r: (r * math.sin(math.radians(az)), r * math.cos(math.radians(az)))


def C(az, r, z):
    return (*polo(az, r), H(z))



def firma(poli, x, y):
    return roccia.firma(poli, np.asarray(x, float), np.asarray(y, float))


fir = lambda poli, x, y: float(roccia.firma(poli, np.array([x], float), np.array([y], float))[0])
bor = lambda x, y: float(bordo(np.array([x]), np.array([y]))[0])
quo = lambda x, y: float(quota(np.array([x]), np.array([y]))[0])


def rivolto(mat, v, f, verso):
    """facce aperte girate dalla parte giusta: verso = punto da cui si devono vedere."""
    w, o = np.array(v, float), np.array(verso, float)
    out = []
    for q in f:
        n = sum(np.cross(w[q[i]] - w[q[0]], w[q[i + 1]] - w[q[0]]) for i in range(1, len(q) - 1))
        out.append(q if n @ (o - w[q].mean(0)) > 0 else q[::-1])
    kit.add(mat, v, out)


# ---- pezzi curvi -------------------------------------------------------------------------------------------------------------
def anello(mat, prof, az0=0.0, az1=360.0, passo=4.0):
    """profilo chiuso [(raggio, quota)] fatto girare attorno all'asse fra due azimut."""
    giro = abs(az1 - az0) > 359.9
    n, m = max(2, int(round((az1 - az0) / passo))), len(prof)
    v = [C(az0 + (az1 - az0) * i / n, r, z) for i in range(n if giro else n + 1) for r, z in prof]
    k = n if giro else n + 1
    f = [[i * m + j, i * m + (j + 1) % m, (i + 1) % k * m + (j + 1) % m, (i + 1) % k * m + j] for i in range(n) for j in range(m)]
    if not giro:
        f += [list(range(m)), [n * m + j for j in range(m)][::-1]]
    kit.add(mat, v, f)


def davanti(az, r=0.0):
    """piano di lavoro verticale tangente alla torre: x a destra di chi guarda, d dall'asse (o da r) in fuori."""
    n, u = polo(az, 1.0), polo(az - 90, 1.0)
    kit.frame[:] = [n[0] * r, n[1] * r, u[0], u[1], n[0], n[1]]


def fermo():
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]


def punta(w, zs, zp, za, fuori=0.0, n=7, sotto=True):
    """contorno di una finestra a sesto acuto, allargata di `fuori`: (x, z) in senso antiorario dal davanzale sinistro."""
    h, w1 = za - zp, w
    ro = (w1 * w1 + h * h) / (2 * w1)
    a1 = math.asin(h / ro)
    r = ro + fuori
    dx = [(w1 - ro + r * math.cos(t), zp + r * math.sin(t)) for t in [a1 * i / n for i in range(n + 1)]]
    while dx and dx[-1][0] < 0.004:
        dx.pop()
    z = math.sqrt(max(0.0, r * r - (ro - w1) ** 2))
    arco = dx + [(0.0, zp + z)] + [(-x, q) for x, q in dx[::-1]]
    return ([(-w - fuori, zs), (w + fuori, zs)] if sotto else []) + arco


def fuori_di(x, z, o=0.0):
    """distanza dall'asse del muro in (x, z) nel piano di una finestra."""
    return math.sqrt(max(0.0, (float(RAG(z)) + o) ** 2 - x * x))


def pelle():
    """il muro tondo con i fori veri delle finestre."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    K = 0.09                                                # metri per grado: solo per fare triangoli regolari
    buchi = []
    for a in AZ:
        for f in (SOPRA, SOTTO):
            buchi.append([(a - math.degrees(math.asin(x / float(RAG(z)))), z) for x, z in punta(**f)])
    P, L = [], []
    righe = [-1.4, -0.7, 0.0, 0.8, 1.7, 2.5, 3.3, 4.2, 5.0, ZT, 6.2, 7.1, 8.0, 8.9, ZP + 0.05]
    vicino = lambda a, z: any(min(q[0] for q in b) - 1.6 < a < max(q[0] for q in b) + 1.6 and min(q[1] for q in b) - 0.12 < z < max(q[1] for q in b) + 0.12 for b in buchi)
    for z in righe:
        for i in range(91):
            a = i * 4.0
            if not vicino(a, z):
                P.append(Vector((a * K, z)))
    g = [(0.0, righe[0]), (360.0, righe[0]), (360.0, righe[-1]), (0.0, righe[-1])]
    for b in [g] + buchi:
        o = len(P)
        P += [Vector((a * K, z)) for a, z in b]
        L += [(o + i, o + (i + 1) % len(b)) for i in range(len(b))]
    v, _, f, _, _, _ = delaunay_2d_cdt(P, L, [], 0, 1e-5)
    facce = {TL: [], TP: []}
    for t in f:
        x, z = sum(v[i][0] for i in t) / 3 / K, sum(v[i][1] for i in t) / 3
        if any(scultura._dentro((x, z), b) for b in buchi):
            continue
        a, b, c = (v[i] for i in t)
        s = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        facce[TL if x < 180 else TP].append(list(t) if s < 0 else list(t)[::-1])          # az cresce verso sinistra di chi guarda
    w = [C(q[0] / K, float(RAG(q[1])), q[1]) for q in v]
    for m, q in facce.items():
        kit.add(m, w, q)
    print("pelle:", sum(len(q) for q in facce.values()), "triangoli")


def finestra(az, f, sopra):
    davanti(az)
    P = lambda x, z, o: kit.P(x, H(z), fuori_di(x, z, o))
    G = punta(**f)
    n, fondo = len(G), -0.44
    piano = float(RAG(f["za"])) - 0.44
    v = [P(x, z, 0.0) for x, z in G] + [kit.P(x, H(z), piano) for x, z in G]
    centro = kit.P(0.0, H(f["zs"] + 0.9), piano + 0.40)
    rivolto(IO, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], centro)
    rivolto(VE, [kit.P(x, H(z), piano + 0.02) for x, z in G], [list(range(n))], centro)
    # l'archivolto in rilievo, dall'imposta alla punta
    a, b = punta(**f, fuori=0.03, sotto=False), punta(**f, fuori=0.145, sotto=False)
    k, sp = len(a), 0.035
    v = [P(x, z, o) for q, o in ((a, -0.03), (a, sp), (b, sp), (b, -0.03)) for x, z in q]
    kit.add(IN, v, [[j * k + i, j * k + i + 1, ((j + 1) % 4) * k + i + 1, ((j + 1) % 4) * k + i] for j in range(4) for i in range(k - 1)] + [[0, k, 2 * k, 3 * k], [k - 1, 2 * k - 1, 3 * k - 1, 4 * k - 1][::-1]])
    w = f["w"]
    d = fuori_di(w, f["zs"])
    kit.box(DA, -w - 0.07, w + 0.07, H(f["zs"] - 0.075), H(f["zs"] + 0.004), piano, d + 0.075)
    if sopra:                                               # infisso di legno scuro: telaio, montante, traverso
        t = punta(f["w"] - 0.055, f["zs"] + 0.055, f["zp"], f["za"] - 0.075)
        v = [kit.P(x, H(z), q) for c, q in ((G, piano + 0.10), (t, piano + 0.10), (t, piano + 0.03), (G, piano + 0.03)) for x, z in c]
        kit.add(LP, v, [[j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i] for j in range(4) for i in range(n)])
        kit.box(LP, -0.03, 0.03, H(f["zs"] + 0.03), H(f["za"] - 0.05), piano + 0.03, piano + 0.10)
        for z in (f["zp"] - 0.03, f["zs"] + 0.66):
            kit.box(LP, -w + 0.03, w - 0.03, H(z - 0.025), H(z + 0.025), piano + 0.03, piano + 0.09)
    else:                                                   # la grata
        q = d - 0.16
        for x in (-0.19, -0.065, 0.065, 0.19):
            top = f["zp"] + math.sqrt(max(0.0, (f["za"] - f["zp"]) ** 2 * (1 - abs(x) / w)))
            kit.box(FE, x - 0.010, x + 0.010, H(f["zs"]), H(top), q - 0.010, q + 0.010)
        for i in range(6):
            z = f["zs"] + 0.14 + 0.235 * i
            lar = w if z < f["zp"] else w * (1 - (z - f["zp"]) / (f["za"] - f["zp"])) + 0.03
            kit.box(FE, -lar, lar, H(z - 0.008), H(z + 0.008), q - 0.014, q + 0.006)
    fermo()


def corona(sol):
    anello(IN, [(R1 - 0.03, ZT - 0.125), (R1 + 0.07, ZT - 0.115), (R1 + 0.115, ZT - 0.05), (R1 + 0.115, ZT + 0.02), (R1 + 0.07, ZT + 0.085), (R1 - 0.05, ZT + 0.10)])
    chiuso = lambda a, k=0.0: any(p - k < a % 360 < q + k for p, q in CADITOIE)
    # il parapetto coi merli
    ri = RP - 0.32
    anello(IN, [(R2_ - 0.10, ZP), (RP, ZP), (RP, ZN), (ri, ZN), (ri, 9.72)])
    for k in range(36):
        a = 10.0 * k + 0.7
        anello(IN, [(ri, ZN - 0.02), (RP, ZN - 0.02), (RP, ZM), (ri, ZM)], a - 2.55, a + 2.55, 2.55)
    sol(False)
    # i beccatelli: due risalti uno sull'altro, e sopra il vuoto un archetto appena segnato
    for k in range(80):
        a = 4.5 * k + 2.0
        if chiuso(a, 0.7):
            continue
        davanti(a)
        for z0, z1, w, o in ((9.33, 9.47, 0.088, 0.055), (9.46, 9.61, 0.110, 0.112)):
            kit.box(IN, -w, w, H(z0), H(z1), R2_ - 0.08, R2_ + o)
        if chiuso(a + 4.5, 0.7):
            fermo()
            continue
        davanti(a + 2.25)
        g = [(0.128 * math.cos(math.pi * i / 6), ZP + 0.02 + 0.135 * math.sin(math.pi * i / 6)) for i in range(7)]
        q = [(x * 1.24, ZP + 0.02 + (z - ZP - 0.02) * 1.24) for x, z in g]
        d = lambda x, o: math.sqrt((RP + o) ** 2 - x * x)
        v = [kit.P(x, H(z), d(x, o)) for c, o in ((g, 0.001), (g, 0.013), (q, 0.013), (q, 0.001)) for x, z in c]
        kit.add(IN, v, [[j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i] for j in range(3) for i in range(6)] + [[0, 7, 14, 21], [6, 13, 20, 27][::-1]])
    # le caditoie sopra le finestre: la fessura nera e il petto che si appoggia in fuori verso il basso
    for a0, a1 in CADITOIE:
        am, w = (a0 + a1) / 2, math.radians((a1 - a0) / 2) * RP
        davanti(am)
        d = lambda x, o: math.sqrt((RP + o) ** 2 - x * x)
        xs = [w * i / 3 for i in range(-3, 4)]
        v = [kit.P(x, H(z), d(x, o)) for z, o in ((ZP - 0.005, -0.10), (ZP - 0.005, 0.115), (ZN - 0.10, 0.012), (ZN - 0.05, -0.05)) for x in xs]
        kit.add(IN, v, [[j * 7 + i, j * 7 + i + 1, ((j + 1) % 4) * 7 + i + 1, ((j + 1) % 4) * 7 + i] for j in range(4) for i in range(6)] + [[0, 7, 14, 21], [6, 13, 20, 27][::-1]])
        kit.box(BU, -w + 0.05, w - 0.05, H(ZP - 0.02), H(ZP - 0.012), R2_ - 0.02, d(w, 0.07))
        for s in (-1, 1):
            kit.box(IN, s * w - 0.05, s * w + 0.05, H(9.36), H(ZP + 0.01), R2_ - 0.08, d(w, 0.09))
        fermo()
    sol(True)
    n = 60
    kit.add(TT, [C(6.0 * i, ri + 0.03, 9.74) for i in range(n)], [list(range(n))[::-1]])
    # il pluviale di cotto e i due forellini
    sol(False)
    P = lambda a, r, z: (polo(a, r)[0], H(z), -polo(a, r)[1])
    for (a, r, z), (b, s, y) in zip(((345.0, 5.06, 9.45), (344.4, 5.10, ZT + 0.1), (344.4, 5.17, ZT)), ((344.4, 5.10, ZT + 0.1), (344.4, 5.17, ZT), (347.5, float(RAG(2.68)) + 0.06, 2.68))):
        kit.tube(IN, P(a, r, z), P(b, s, y), 0.062, seg=8)
    for a in (62.6, 23.5):
        davanti(a)
        r = float(RAG(3.66))
        kit.box(BU, -0.055, 0.055, H(3.54), H(3.78), r - 0.1, r + 0.012)
        fermo()
    sol(True)


def torretta(sol):
    """la torretta della scala sul terrazzo: rettangolare, merlata, girata di 45 gradi."""
    lungo, corto, c, q = 1.63, 1.08, (-0.28, 2.90), math.sqrt(0.5)
    kit.frame[:] = [c[0], c[1], q, q, q, -q]                 # x verso greco, d verso scirocco
    scatola = lambda m, a, b, z0, z1: kit.box(m, -a, a, H(z0), H(z1), -b, b)
    scatola(IN, lungo, corto, 9.7, 11.80)
    v = [kit.P(s * a, H(z), t * b) for a, b, z in ((lungo, corto, 11.76), (lungo + 0.12, corto + 0.12, 11.90), (lungo + 0.12, corto + 0.12, 11.97), (lungo + 0.05, corto + 0.05, 12.0)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(IN, v, [[j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i] for j in range(3) for i in range(4)] + [[3, 2, 1, 0], [12, 13, 14, 15]])
    a, b, s = lungo + 0.05, corto + 0.05, 0.24
    for x0, x1, d0, d1 in ((-a, a, b - s, b), (-a, a, -b, -b + s), (a - s, a, -b + s, b - s), (-a, -a + s, -b + s, b - s)):
        kit.box(IN, x0, x1, H(11.98), H(12.16), d0, d1)
    m = 0.145
    for n, giro in ((6, 0), (4, 1)):
        for i in range(n):
            for t in (-1, 1):
                L, W = (a, b) if not giro else (b, a)
                x = -L + m + (2 * L - 2 * m) * i / (n - 1)
                if giro and i in (0, n - 1):
                    continue
                y = t * (W - s / 2)
                X, D = (x, y) if not giro else (y, x)
                p, r = (m, s / 2) if not giro else (s / 2, m)
                kit.box(IN, X - p, X + p, H(12.14), H(12.56), D - r, D + r)
    sol(False)
    kit.box(LP, 0.25, 0.95, H(9.74), H(11.45), corto - 0.05, corto + 0.012)
    sol(True)
    fermo()


# ---- muri dritti e spezzate --------------------------------------------------------------------------------------------------
def lati(pts, o, chiusa=False):
    """la spezzata [(x, y)] spostata di o a destra di chi la percorre, con gli angoli a quartabuono."""
    n, out = len(pts), []
    nn = []
    for i in range(n if chiusa else n - 1):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
        q = math.hypot(xb - xa, yb - ya)
        nn.append(((yb - ya) / q, -(xb - xa) / q))
    for i, (x, y) in enumerate(pts):
        a, b = (nn[i - 1], nn[i]) if chiusa else (nn[max(0, i - 1)], nn[min(n - 2, i)])
        k = max(0.4, 1 + a[0] * b[0] + a[1] * b[1])
        out.append((x + o * (a[0] + b[0]) / k, y + o * (a[1] + b[1]) / k))
    return out


def muro(mat, pts, prof):
    """muro lungo la spezzata: prof(i) = profilo chiuso [(quanto a destra, quota)] al punto i, sempre con lo stesso numero di punti."""
    pr = [prof(i) for i in range(len(pts))]
    m = len(pr[0])
    v = []
    for i in range(len(pts)):
        for o, z in pr[i]:
            v.append((*lati(pts, o)[i], H(z)))
    n = len(pts)
    kit.add(mat, v, [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]])


def lungo(a, b, s):
    q = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * s / q, a[1] + (b[1] - a[1]) * s / q)


def merlato(a, b, merli, cima, vuoto, cornice, spesso, piede, scarpa, lato=1, da=0.0, fino=None):
    """muro merlato da a a b: fuori è a destra (lato 1) o a sinistra (-1). merli = [(centro, mezza larghezza, cima)] in metri da a."""
    L = math.dist(a, b)
    fino = fino or L
    p, q = lungo(a, b, da), lungo(a, b, fino)
    s = lato
    muro(MG, [p, q], lambda i: [(-s * spesso, piede), (s * scarpa, piede), (0.0, cornice), (0.0, vuoto), (-s * 0.30, vuoto), (-s * 0.30, cornice - 0.25), (-s * spesso, cornice - 0.25)])
    muro(MC, [p, q], lambda i: [(-s * 0.02, cornice - 0.07), (s * 0.065, cornice - 0.05), (s * 0.065, cornice + 0.04), (-s * 0.02, cornice + 0.07)])
    for c, w, z in merli:
        muro(MG, [lungo(a, b, c - w), lungo(a, b, c + w)], lambda i: [(-s * 0.30, vuoto - 0.03), (0.0, vuoto - 0.03), (0.0, z), (-s * 0.30, z)])


NW0, NW1 = (1.30, 7.58), (7.72, 13.02)                      # il muro merlato di maestro: dal recinto tondo al pilastro del cancello
S0, S1 = (8.70, -3.02), (20.6, 0.90)                        # il muro merlato di mezzogiorno
B0, B1 = (4.95, -2.88), (8.72, -3.34)                       # la porticina ad arco
PD, PS = (8.45, 12.95), (11.62, 11.32)                      # i pilastri del cancello
SCARPA = [(12.30, 10.62), (13.4, 11.9), (14.6, 13.25), (15.5, 14.2), (15.95, 14.6), (16.5, 14.88), (17.15, 14.92), (17.8, 14.7), (19.0, 14.08), (22.0, 12.42), (25.0, 10.76), (27.6, 9.32), (28.7, 8.5), (29.35, 7.6), (29.7, 6.6), (29.72, 5.6), (29.42, 4.6), (28.85, 3.75), (28.0, 3.1), (24.3, 2.0), (20.6, 0.90)]
ZSC = [3.13, 3.17, 3.18, 3.14, 3.08, 3.0, 2.92, 2.84, 2.62, 2.50, 2.44, 2.42, 2.43, 2.45, 2.46, 2.46, 2.43, 2.38, 2.30, 2.34, 2.48]


def piede(pts):
    """la quota (della ricetta) mezzo metro sotto il terreno del gioco, lungo una spezzata."""
    return float(min(suolo_gioco(x, y) for x, y in pts)) - HB - 0.7


def recinti(sol):
    # maestro: sei vuoti fra merli bassi, poi gli ultimi tre più alti verso la torre
    L = math.dist(NW0, NW1)
    merli = [(0.25 + 0.95 * i, 0.235, 2.93) for i in range(3)] + [(3.12 + 0.875 * i, 0.215, 2.47) for i in range(6)]
    merlato(NW0, NW1, merli, 2.47, 2.08, 1.80, 0.52, -0.9, 0.34, -1)
    muro(MG, [NW0, lungo(NW0, NW1, 2.45)], lambda i: [(0.0, 2.05), (0.30, 2.05), (0.30, 2.50), (0.0, 2.50)])
    # mezzogiorno
    a = [(8.70 + 0.62 + 0.955 * i) for i in range(13)]
    cos = (S1[0] - S0[0]) / math.dist(S0, S1)
    merlato(S0, S1, [((x - S0[0]) / cos, 0.225, 2.50) for x in a if x < 20.4], 2.50, 2.06, 1.60, 0.48, -1.2, 0.30)
    # la porticina: un corpo merlato con l'arco
    kit.set_frame(B0, B1)
    h = math.dist(B0, B1) / 2
    x0, w, imp = 2.03 - h, 0.52, 1.84                       # centro, mezza luce e imposta dell'arco
    arco = [(x0 - w, H(0.12)), (x0 + w, H(0.12))] + [(x0 + w * math.cos(math.pi * i / 10), H(imp + w * math.sin(math.pi * i / 10))) for i in range(11)]
    z0 = H(piede([B0, B1]))
    muro_ = [(-h, z0), (x0 - w, z0), (x0 - w, H(0.12))] + arco[2:][::-1][0:0]
    giro = [(-h, z0), (x0 - w, z0)] + [(x0 - w * math.cos(math.pi * i / 10), H(imp + w * 1.06 * math.sin(math.pi * i / 10))) for i in range(11)] + [(x0 + w, z0), (h, z0), (h, H(2.98)), (-h, H(2.98))]
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    scarpa = lambda z: 0.34 * min(1.0, max(0.0, (H(2.62) - z) / 2.3))
    n = len(giro)
    v = [kit.P(x, z, scarpa(z)) for x, z in giro] + [kit.P(x, z, -0.95) for x, z in giro]
    t = [list(q) for q in tessellate_polygon([[Vector((x, z, 0)) for x, z in giro]])]
    kit.add(MG, v, t + [[i + n for i in q[::-1]] for q in t] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    kit.box(MC, -h - 0.02, h + 0.07, H(2.60), H(2.70), -0.98, 0.07)
    for x in (5.37, 6.42, 7.42, 8.41):
        k = (x - B0[0]) / (B1[0] - B0[0]) * 2 * h - h
        for d0, d1 in ((-0.28, 0.0), (-0.95, -0.67)):
            kit.box(MG, k - 0.235, k + 0.235, H(2.95), H(3.45), d0, d1)
    sol(False)                                              # la grata aperta verso il cortile
    kit.box(FE, x0 + w - 0.03, x0 + w - 0.005, H(0.16), H(2.26), -0.98 - 0.86, -0.98)
    for i in range(7):
        kit.box(FE, x0 + w - 0.035, x0 + w, H(0.2), H(2.2), -0.99 - 0.13 * i, -0.975 - 0.13 * i)
    sol(True)
    fermo()
    # il recinto tondo addossato alla torre, con la porticina di legno
    cima = [(1.10, 7.43), (0.34, 8.07), (-0.60, 7.90), (-1.60, 7.42), (-2.70, 6.50), (-3.75, 5.45), (-4.64, 4.55), (-3.95, 3.40)]
    base = lati(cima[::-1], 0.30)[::-1]
    base[0], base[-1] = (1.32, 7.62), (-4.12, 3.28)
    n = len(cima)
    v = [(x, y, H(-1.0)) for x, y in base] + [(x, y, H(2.62)) for x, y in cima] + [(x * 0.985, y * 0.985, H(2.67)) for x, y in cima] + [(0.0, 4.4, H(-1.0)), (0.0, 4.4, H(2.70))]
    kit.add(IN, v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(2) for i in range(n - 1)] + [[2 * n + i, 2 * n + i + 1, 3 * n + 1] for i in range(n - 1)] + [[i + 1, i, 3 * n] for i in range(n - 1)]
            + [[0, n, 2 * n, 3 * n + 1, 3 * n], [n - 1, 3 * n, 3 * n + 1, 3 * n - 1, 2 * n - 1]])
    sol(False)
    a, b = (1.24, 7.56), (0.40, 8.27)
    kit.set_frame(b, a)
    x0, w, z0 = 0.06, 0.33, 0.42
    f = [(x0 - w, z0), (x0 + w, z0)] + [(x0 + w * math.cos(math.pi * i / 8), 1.92 + w * 1.1 * math.sin(math.pi * i / 8)) for i in range(9)]
    d = lambda z: -0.215 * z / 2.62 + 0.03
    k = len(f)
    for m, g, o in ((LP, f, 0.012),):
        v = [kit.P(x, H(z), d(z) + o) for x, z in g] + [kit.P(x, H(z), d(z) - 0.10) for x, z in g]
        kit.add(m, v, [list(range(k)), list(range(k, 2 * k))[::-1]] + [[i, k + i, k + (i + 1) % k, (i + 1) % k] for i in range(k)])
    q = [(x0 + (w + 0.09) * math.cos(math.pi * i / 8), 1.92 + (w * 1.1 + 0.09) * math.sin(math.pi * i / 8)) for i in range(9)]
    g = f[2:]
    v = [kit.P(x, H(z), d(z) + o) for c, o in ((g, 0.0), (g, 0.04), (q, 0.04), (q, 0.0)) for x, z in c]
    kit.add(IN, v, [[j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i] for j in range(3) for i in range(8)] + [[0, 9, 18, 27], [8, 17, 26, 35][::-1]])
    fermo()
    sol(True)


ZSCALA = lambda az: float(np.interp(az, [8, 25, 45, 55, 70, 77, 82, 85], [3.08, 2.90, 2.80, 2.76, 2.78, 2.62, 2.30, 2.05]))
PIANO = lambda az: float(np.interp(az, [32, 74], [1.10, 0.55]))


def scalone(sol):
    """la salita curva attorno alla torre, chiusa verso il cortile da un muro tondo: porta all'ingresso, che da fuori non si vede (stimata)."""
    r, sp, n = 7.42, 0.32, 20
    az = [8.0 + (85.0 - 8.0) * i / n for i in range(n + 1)]
    v = [C(a, q, z) for a in az for q, z in ((r - sp, -0.3), (r + 0.10, -0.3), (r, ZSCALA(a) - 0.04), (r - sp * 0.5, ZSCALA(a) + 0.03), (r - sp, ZSCALA(a) - 0.04))]
    kit.add(IN, v, [[i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j] for i in range(n) for j in range(5)] + [list(range(5)), [n * 5 + j for j in range(5)][::-1]])
    for i in range(6):                                      # gradini bassi, poi il pianerottolo
        a0, a1 = (8.0, 40.0) if i == 5 else (74.0 - 6.8 * i, 74.0 - 6.8 * (i + 1))
        z = 0.55 + 0.55 * (i + 1) / 6
        anello(CO, [(5.45, -0.3), (r - sp + 0.02, -0.3), (r - sp + 0.02, z), (5.45, z)], min(a0, a1), max(a0, a1), 4.0)
    sol(False)
    davanti(17.0)
    k, w, z0, zi = float(RAG(1.1)), 0.52, 1.10, 2.42
    f = [(-w, z0), (w, z0)] + [(w * math.cos(math.pi * i / 10), zi + w * math.sin(math.pi * i / 10)) for i in range(11)]
    n = len(f)
    v = [kit.P(x, H(z), k + 0.03 - PEND * (z - 1.1)) for x, z in f] + [kit.P(x, H(z), k - 0.3) for x, z in f]
    kit.add(LP, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])
    fermo()
    sol(True)


def pilastro(c, sol):
    u = ((PD[0] - PS[0]), (PD[1] - PS[1]))
    q = math.hypot(*u)
    ux, uy = -u[0] / q, -u[1] / q
    kit.frame[:] = [c[0], c[1], ux, uy, uy, -ux]
    blocco = lambda m, a, z0, b, z1: kit.add(m, [kit.P(s * w, H(z), t * w) for w, z in ((a, z0), (b, z1)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                                             [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    blocco(CO, 0.56, -0.6, 0.53, 1.05)
    sol(False)
    blocco(CO, 0.53, 1.05, 0.47, 1.14)
    sol(True)
    blocco(CO, 0.47, 1.10, 0.455, 2.46)
    blocco(CO, 0.46, 2.44, 0.615, 2.60)
    blocco(CO, 0.615, 2.60, 0.60, 2.70)
    blocco(CO, 0.42, 2.70, 0.41, 2.98)
    fermo()
    sol(False)
    kit.lathe(CO, c[0], -c[1], H(2.98), [(-0.02, 0.0), (-0.02, 0.215), (0.05, 0.225), (0.17, 0.205), (0.27, 0.160), (0.33, 0.150), (0.38, 0.175), (0.42, 0.255), (0.47, 0.262), (0.49, 0.235), (0.47, 0.20), (0.45, 0.0)], seg=18)
    sol(True)


def cancello(sol):
    pilastro(PD, sol)
    pilastro(PS, sol)
    a, b = lungo(PD, PS, 0.46), lungo(PS, PD, 0.46)
    kit.set_frame(b, a)
    h = math.dist(a, b) / 2
    tc.solo_urto(lambda: kit.box(LE, -h, h, H(0.3), H(2.4), -0.05, 0.05))
    sol(False)
    cima = lambda x: 2.30 + 0.17 * abs(2 * (abs(x) / h) - 1) ** 1.8
    n = 11
    for s in (-1, 1):
        for i in range(n):
            x = s * (0.10 + (h - 0.16) * i / (n - 1))
            w = 0.075 if i == 0 else 0.052
            kit.box(LE, x - w, x + w, H(0.62), H(cima(x) + 0.05 * (i == 0)), 0.0, 0.035)
        for z in (0.92, 1.45, 2.12):
            kit.box(LE, min(s * 0.03, s * (h - 0.02)), max(s * 0.03, s * (h - 0.02)), H(z - 0.05), H(z + 0.05), -0.045, 0.002)
        kit.box(FE, min(s * 0.5, s * 0.02), max(s * 0.5, s * 0.02), H(1.43), H(1.47), 0.035, 0.05)
    sol(True)
    fermo()
    muro(SC, [lungo(PS, SCARPA[0], 0.3), SCARPA[0], (12.75, 10.35)], lambda i: [(-0.2, -0.5), (0.2, -0.5), (0.2, 2.62), (-0.2, 2.62)])


def scarpa(sol):
    """il muro a scarpa di levante, col muso tondo, e quello che c'è dentro: la casa bassa col comignolo."""
    pts, sp = SCARPA[::-1], 0.42                            # percorsa così, fuori è a destra
    z = ZSC[::-1]
    fuori = lambda i: float(np.interp(pts[i][1], [0.9, 3.5, 8.0, 14.0], [0.32, 0.50, 0.62, 0.62]))
    muro(SC, pts, lambda i: [(-sp, -0.6), (fuori(i), -0.6), (fuori(i) * 0.82, 0.55), (0.0, z[i] - 0.10), (-0.05, z[i]), (-sp + 0.05, z[i]), (-sp, z[i] - 0.10)])
    # la casa: il corpo alto col comignolo e quello lungo dietro il muro
    corpo = lambda q, z0, z1: kit.add(SC, [(x, y, H(k)) for k in (z0, z1) for x, y in q], [list(range(len(q)))[::-1], list(range(len(q), 2 * len(q)))] + [[i, (i + 1) % len(q), len(q) + (i + 1) % len(q), len(q) + i] for i in range(len(q))])
    alto = [(20.25, 2.25), (27.1, 3.75), (26.75, 8.15), (20.05, 7.55)]
    lungo_ = [(12.75, 10.55), (20.05, 7.55), (26.75, 8.15), (27.6, 9.05), (17.4, 14.6), (16.4, 14.55)]
    corpo(alto, -0.2, 2.86)
    corpo(lungo_, -0.2, 2.42)
    muro(SC, alto + alto[:1], lambda i: [(0.0, 2.84), (0.0, 3.08), (-0.25, 3.08), (-0.25, 2.84)])
    muro(SC, [lungo_[0], lungo_[1]], lambda i: [(0.0, 2.40), (0.0, 2.95), (-0.22, 2.95), (-0.22, 2.40)])
    for q, k in ((alto, 2.87), (lungo_, 2.43)):
        kit.add(TT, [(*p, H(k)) for p in lati(q, -0.24, True)], [list(range(len(q)))])
    # il comignolo
    x, y, w = 21.45, 6.1, 0.38
    muro(SC, [(x - w, y), (x + w, y)], lambda i: [(-w, 2.8), (w, 2.8), (w * 0.97, 4.72), (-w * 0.97, 4.72)])
    sol(False)
    muro(SC, [(x - w - 0.03, y), (x + w + 0.03, y)], lambda i: [(-w - 0.03, 4.70), (w + 0.03, 4.70), (w + 0.03, 4.78), (-w - 0.03, 4.78)])
    for s in (-1, 1):
        for t in (-1, 1):
            muro(SC, [(x + s * 0.29 - 0.075, y + t * 0.29), (x + s * 0.29 + 0.075, y + t * 0.29)], lambda i: [(-0.075, 4.76), (0.075, 4.76), (0.075, 5.06), (-0.075, 5.06)])
    muro(MC, [(x - 0.45, y), (x + 0.45, y)], lambda i: [(-0.45, 5.05), (0.45, 5.05), (0.43, 5.14), (0.0, 5.20), (-0.43, 5.14)])
    muro(BU, [(x - 0.2, y), (x + 0.2, y)], lambda i: [(-0.2, 4.77), (0.2, 4.77), (0.2, 5.05), (-0.2, 5.05)])
    # porte e finestre sul cortile (stimate)
    for (a, b), vani in (((lungo_[0], lungo_[1]), ((1.6, 0.42, 0.5, 2.0), (3.4, 0.33, 1.15, 1.95), (5.6, 0.42, 0.5, 2.0))), ((alto[3], alto[0]), ((2.2, 0.45, 0.5, 2.05), (4.1, 0.36, 1.1, 2.0)))):
        kit.set_frame(a, b)
        h = math.dist(a, b) / 2
        for c, r, z0, z1 in vani:
            kit.box(DA, c - h - r - 0.08, c - h + r + 0.08, H(z0 - 0.02), H(z1 + 0.09), -0.02, 0.018)
            kit.box(LP, c - h - r, c - h + r, H(z0), H(z1), -0.02, 0.03)
        fermo()
    sol(True)


# ---- la terra ----------------------------------------------------------------------------------------------------------------
PODIO = [(-9.0, -1.5), (-8.2, -3.8), (-6.4, -6.0), (-3.4, -8.1), (0.0, -9.45), (4.0, -10.05), (7.0, -9.55), (8.9, -8.0), (9.3, -5.8), (8.7, -3.3)]
ALTO = PODIO + [(12.0, -2.0), (30.0, 3.6), (30.0, 14.0), (14.0, 22.0), (8.0, 19.0), (5.9, 16.7), (-0.4, 12.6), (-5.9, 9.1), (-7.0, 7.7), (-7.3, 6.0), (-6.5, 5.3), (-6.2, 3.9), (-6.5, 2.6), (-8.0, 1.5), (-8.8, 0.2)]
SCALA = ((-6.25, 3.85), (-0.985, -0.17))                    # capo degli scalini e verso in cui scendono
GRADINI, ALZATA, PEDATA = 17, 0.205, 0.375
CORTILE = [(8.6, -2.6), (20.3, 1.5), (20.0, 7.6), (12.6, 10.6), (11.8, 12.2), (8.8, 13.8), (8.0, 12.8), (1.6, 7.3), (6.0, 5.0), (7.6, 0.6), (5.2, -2.4)]
BANCHINA = [(-15.0, -20.0), (2.0, -20.0), (2.6, -13.2), (0.2, -12.0), (-3.6, -11.0), (-8.4, -8.6), (-12.5, -3.0), (-15.5, -2.0), (-18.0, -8.0)]
VIA_S = [(2.0, -19.0), (12.0, -15.6), (21.0, -12.2), (30.5, -8.6), (35.5, -3.6), (36.8, 3.0), (34.6, 9.2), (28.0, 14.6), (20.0, 19.6), (13.6, 22.6), (8.6, 21.4), (7.9, 17.0), (8.6, 13.2), (11.4, 11.6), (12.6, 12.0), (14.4, 14.6), (15.6, 15.9), (17.4, 15.8), (22.0, 14.2), (28.6, 10.6), (31.0, 8.0), (31.5, 5.2), (30.4, 2.6),
         (28.4, 0.4), (20.6, -3.4), (12.0, -8.4), (9.6, -10.6), (4.0, -12.2)]


def scala_qui(x, y):
    """metri lungo gli scalini (in discesa) e di lato."""
    (x0, y0), (ux, uy) = SCALA
    return (x - x0) * ux + (y - y0) * uy, -(x - x0) * uy + (y - y0) * ux


def quota(x, y):
    """la quota del terreno del modello."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    g = suolo_gioco(x, y) + 0.12
    t = np.clip((x * 0.6 + y * 0.8 + 4) / 14, 0, 1)
    su = H(-0.10 + 0.62 * t) + 0.05 * N1(x / 2.2, y / 2.2, 7.0) * liscio(9.0, 6.5, np.abs(x) + 0 * y) * liscio(3.0, 0.0, y)
    s = firma(ALTO, x, y) + 0.22 * N1(x / 2.3, y / 2.3, 11.0) + 0.07 * N2(x / 1.0, y / 1.0, 11.0)
    nudo = liscio(2.4, 0.8, y) * liscio(9.6, 8.6, x)       # qui la parete la fa zoccolo(): il gradino del terreno le resta nascosto dietro
    k = liscio(-0.50 + 0.75 * nudo, 0.12 + 0.75 * nudo, s)
    pie = 0.55 * liscio(-2.4, -0.4, s) * (0.6 + 0.6 * N1(x / 1.1, y / 1.1, 13.0))                  # il piede di roccia e terra
    h = np.maximum(g, g + np.minimum(pie, np.maximum(0, su - g)) + (np.maximum(su, g) - g - np.minimum(pie, np.maximum(0, su - g))) * k)
    l, o = scala_qui(x, y)                                  # la massa sotto gli scalini
    m = H(-0.30) - l * ALZATA / PEDATA
    fianco = liscio(3.6, 1.9, np.abs(o + 0.2)) * liscio(-1.2, 0.0, l)
    h = np.maximum(h, g + (np.maximum(m, g) - g) * fianco)
    dentro = (l > -0.1) & (np.abs(o) < 1.9)
    h = np.where(dentro, np.minimum(h, np.maximum(m, g)), h)
    aspro = liscio(-1.6, -0.1, s) * liscio(0.35, -0.05, s) * (1 - nudo) + 0.6 * fianco * ~dentro
    h = h + aspro * (0.12 * N1(x / 1.5, y / 1.5, 17.0) + 0.05 * N2(x / 0.7, y / 0.7, 17.0))
    return h


def bordo(x, y):
    """positivo dentro il terreno del modello."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    f = firma([(-17.5, -6.0), (-13.0, -17.5), (0.0, -20.5), (14.0, -16.5), (32.0, -10.0), (38.5, -2.5), (38.5, 8.0), (30.0, 16.5), (14.0, 25.0), (2.0, 22.0), (-8.0, 14.5), (-15.5, 8.5), (-17.5, 2.0)], x, y)
    return f + 0.8 * N1(x / 3.2, y / 3.2, 71.0)


def suolo(x, y):
    return quo(x, y) if bor(x, y) > 0.8 else ter(x, -y)


def terra():
    p = 0.30
    X, Y = np.meshgrid(np.arange(-18.6, 39.4, p), np.arange(-21.6, 26.0, p), indexing="ij")
    Z, B = quota(X, Y), bordo(X, Y)
    Z = Z - 0.40 * liscio(1.2, 0.0, B)
    v = np.stack([X, Y, Z], 2).reshape(-1, 3)
    nx, ny = X.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"))
    a, b, c, e = i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1
    t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    q = v[t]
    casa = [(20.6, 2.6), (26.7, 4.0), (27.0, 8.8), (17.3, 14.3), (16.5, 14.2), (13.1, 10.7), (20.4, 7.7)]
    cx, cy = q[:, :, 0].mean(1), q[:, :, 1].mean(1)
    t = t[(B.reshape(-1)[t].min(1) > 0) & (np.hypot(cx, cy) > 5.2) & (firma(casa, cx, cy) < 0.0)]
    finta = v + np.stack([0 * v[:, 0], 0 * v[:, 0], 0.045 * N3(v[:, 0] / 0.8, v[:, 1] / 0.8, 5.0)], 1)      # un'increspatura finta: così i triangoli restano piccoli anche in piano
    vu, tu = roccia.alleggerisci(v, t, 3200)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(finta, t, 14000)
    v[:, 2] = quota(v[:, 0], v[:, 1]) - 0.40 * liscio(1.2, 0.0, bordo(v[:, 0], v[:, 1]))
    via = lambda x, y: firma(VIA_S, x, y) + 0.35 * N1(x / 2.0, y / 2.0, 31.0) + 0.12 * N2(x / 0.7, y / 0.7, 31.0)
    ban = lambda x, y: firma(BANCHINA, x, y) + 0.18 * N1(x / 2.0, y / 2.0, 33.0)
    cor = lambda x, y: firma(CORTILE, x, y)
    pod = lambda x, y: np.where(y < 4.6, firma(ALTO, x, y), -1) - np.maximum(0, x - 8.9) + 0.22 * N1(x / 1.0, y / 1.0, 11.0)
    erba = lambda x, y: N1(x / 2.4, y / 2.4, 61.0) + 0.5 * N2(x / 0.9, y / 0.9, 61.0) - 0.10
    rotto = lambda x, y: N1(x / 2.9, y / 2.9, 45.0) + 0.45 * N2(x / 0.9, y / 0.9, 45.0) - 0.36 + 0.7 * liscio(9.0, 15.0, y)
    crema = lambda x, y: 9.4 + 0.35 * N1(x / 1.6, y / 1.6, 35.0) - np.hypot(x, y)
    for f in (via, ban, cor, pod, erba, rotto, crema):
        v, t = roccia.taglia_su(v, t, f(v[:, 0], v[:, 1]), np.ones(len(t), bool))
    c, n = v[t].mean(1), roccia.normali(v, t)
    x, y = c[:, 0], c[:, 1]
    m = np.where(erba(x, y) > 0, ER, TE).astype(object)
    m[ban(x, y) > 0] = CB
    s = via(x, y) > 0
    m[s] = np.where(rotto(x[s], y[s]) > 0, AR, AS)
    m[pod(x, y) > 0] = CE
    s = cor(x, y) > 0
    m[s] = np.where(crema(x[s], y[s]) > 0, CE, AS)
    a = firma(ALTO, x, y)
    ripido = (n[:, 2] < 0.80) | ((a > -0.55) & (a < 0.02) & (n[:, 2] < 0.93))
    k = ripido & (a < 0.6) & (x < 11)
    nudo = c[:, 2] - suolo_gioco(x, y) + 0.45 * N2(x / 1.1, y / 1.1, 63.0) < 0.55                      # sopra è intonacato, sotto si vede lo scoglio
    m[k] = np.where((scala_qui(x, y)[0] > -0.6) & (x < 0) & (y > -1.5) | nudo, np.where(N1(x / 0.8, y / 0.8, 63.0) > 0.25, R2, RO), ZO)[k]
    pt.posa(v, t, m)


FASCIA = [(-6.25, 2.95), (-7.2, 2.0), (-8.3, 1.1), (-9.0, -0.3)] + PODIO


def zoccolo():
    """la parete dello zoccolo: in alto un intonaco grezzo color terra col bordo consumato, in basso lo scoglio."""
    q = [np.array(p, float) for p in FASCIA]
    for _ in range(2):
        q = [q[0]] + [a * (1 - t) + b * t for a, b in zip(q, q[1:]) for t in (0.25, 0.75)] + [q[-1]]
    q = np.array(q)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n, k = int(s[-1] / 0.42) + 1, 9
    c = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(c, s, q[:, 0]), np.interp(c, s, q[:, 1])], 1)
    t = np.gradient(P, axis=0)
    t /= np.hypot(*t.T)[:, None]
    d = np.stack([t[:, 1], -t[:, 0]], 1)
    x, y = P[:, 0], P[:, 1]
    alto = quota(x - 1.3 * d[:, 0], y - 1.3 * d[:, 1]) + 0.02
    basso = np.minimum(quota(x + 0.9 * d[:, 0], y + 0.9 * d[:, 1]), alto) - 0.30
    v = np.zeros((n, k + 2, 3))
    for j in range(k + 2):
        if j < 2:
            o, z = (-1.25, -0.05)[j] + 0.07 * N1(x / 1.2, y / 1.2, 5.0) * (j == 1), alto + (0.0, 0.015)[j]
        else:
            u = (j - 2) / (k - 1)
            z = alto - 0.09 - (alto - 0.09 - basso) * u
            giu = alto - z
            o = 0.03 + 0.13 * giu + 0.07 * N1(x / 1.2, y / 1.2, 5.0) + (0.05 + 0.20 * liscio(0.15, 0.8, u)) * N1(x / 0.95, y / 0.95, z / 0.6) + 0.085 * N2(x / 0.45, y / 0.45, z / 0.35) * liscio(0.05, 0.5, u)
        v[:, j] = np.stack([x + d[:, 0] * o, y + d[:, 1] * o, z], 1)
    w = v.reshape(-1, 3)
    a, b, e, g = (np.array([i * (k + 2) + j + s_ for i in range(n - 1) for j in range(k + 1)]) for s_ in (0, 1, k + 3, k + 2))
    tri = np.concatenate([np.stack([a, b, e], 1), np.stack([a, e, g], 1)])
    m = w[tri].mean(1)
    fondo = suolo_gioco(m[:, 0], m[:, 1])
    nudo = m[:, 2] - fondo + 0.55 * N2(m[:, 0] / 1.3, m[:, 1] / 1.3, m[:, 2] / 0.9 + 63.0) - 0.55 * N1(m[:, 0] / 2.4, m[:, 1] / 2.4, 64.0) < 0.80
    mat = np.where(nudo, np.where(N1(m[:, 0] / 0.7, m[:, 1] / 0.7, m[:, 2] / 0.6) > 0.22, R2, RO), ZO).astype(object)
    piani = np.tile(np.tile(np.arange(k + 1), n - 1), 2)
    mat[piani == 0] = CE
    pt.posa(w, tri, mat)
    c = np.stack([v[::3, 0], v[::3, 1], v[::3, 5], v[::3, -1]], 1).reshape(-1, 3)
    pt.solo_urto(c, np.array([f for i in range(len(v[::3]) - 1) for j in range(3) for f in ((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5), (i * 4 + j, i * 4 + j + 5, i * 4 + j + 4))]))


def scalini(sol):
    (x0, y0), (ux, uy) = SCALA
    caso = random.Random(5)
    for i in range(GRADINI):
        z1 = -0.02 - ALZATA * i
        if H(z1) < ter(x0 + ux * PEDATA * i, -(y0 + uy * PEDATA * i)) - 0.05:
            break
        l0, l1 = PEDATA * i - 0.12, PEDATA * (i + 1) + 0.02
        w = 1.18 + 0.055 * i
        k = 7
        o = [-w * (1 + caso.uniform(-0.04, 0.06)) + 2 * w * j / (k - 1) for j in range(k)]
        fr = [l1 + caso.uniform(-0.03, 0.03) for _ in o]
        P = lambda l, a, z: (x0 + ux * l - uy * a, y0 + uy * l + ux * a, H(z))
        v = [P(l0, a, z1 + 0.012) for a in o] + [P(f - 0.035, a, z1 + caso.uniform(-0.012, 0.012)) for f, a in zip(fr, o)] + [P(f, a, z1 - 0.045) for f, a in zip(fr, o)] + [P(f + 0.02, a, z1 - ALZATA - 0.16) for f, a in zip(fr, o)] + [P(l0, a, z1 - 0.40) for a in o]
        f = [[r * k + j, r * k + j + 1, (r + 1) * k + j + 1, (r + 1) * k + j] for r in range(4) for j in range(k - 1)] + [[4 * k + j, 4 * k + j + 1, j + 1, j] for j in range(k - 1)]
        f += [[r * k for r in range(5)], [r * k + k - 1 for r in range(5)][::-1]]
        kit.add(ST, v, f)


def moncone(sol):
    """il muraglione del vecchio porto: il capo grosso accanto agli scalini e il parapetto basso che va verso il cancello."""
    a, b = (-8.25, 7.05), (-5.75, 8.75)
    sotto = float(suolo_gioco(*a)) - HB - 0.4
    muro(ZO + "_c", [a, b], lambda i: [(-0.95, sotto), (1.0, sotto), (0.80, -0.55), (0.72, -0.12), (0.72, 0.72), (-0.72, 0.72), (-0.72, -0.12), (-0.85, -0.55)])
    muro(MC, [lungo(a, b, -0.10), lungo(b, a, -0.03)], lambda i: [(-0.84, -0.14), (0.84, -0.14), (0.86, 0.0), (0.72, 0.08), (-0.72, 0.08), (-0.86, 0.0)])
    muro(MC, [lungo(a, b, -0.07), lungo(b, a, -0.03)], lambda i: [(-0.80, 0.68), (0.80, 0.68), (0.80, 0.82), (-0.80, 0.82)])
    pts = [b, (-0.3, 12.35), (5.95, 16.45)]
    z = [0.55, 0.80, 1.10]
    muro(MG, pts, lambda i: [(-0.34, -2.4), (0.26, -2.4), (0.24, z[i]), (-0.24, z[i])])
    muro(MC, pts, lambda i: [(-0.31, z[i] - 0.03), (0.31, z[i] - 0.03), (0.31, z[i] + 0.09), (-0.31, z[i] + 0.09)])


# ---- la sterrata per la litoranea --------------------------------------------------------------------------------------------
SENTIERO = [(12.5, 21.5), (17.5, 25.5), (24.5, 32), (22, 44), (17, 52.5), (6, 60), (-6, 67.5), (-22, 79.5), (-34, 88), (-43, 97), (-50, 108), (-56.5, 118), (-62.5, 126), (-63, 132.5), (-57, 134.5), (-51, 128.5), (-42, 121.5), (-30, 116), (-18, 112), (-6, 108), (2, 104),
            (9.5, 101.5), (18, 107), (26, 114), (38, 112.2), (50, 108.3), (62, 105), (82, 103.4), (94, 100.6), (103.5, 95.9), (107.72, 96.73)]


def via(passo=2.0):
    """l'asse della sterrata a passo regolare: punti, versi verso destra di chi sale, quote ai due bordi (sempre sopra il terreno) e mezze larghezze."""
    q = [np.array(p, float) for p in SENTIERO]
    for _ in range(3):
        q = [q[0]] + [a * (1 - t) + b * t for a, b in zip(q, q[1:]) for t in (0.25, 0.75)] + [q[-1]]
    q = np.array(q)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = int(s[-1] / passo) + 1
    c = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(c, s, q[:, 0]), np.interp(c, s, q[:, 1])], 1)
    t = np.gradient(P, axis=0)
    t /= np.hypot(*t.T)[:, None]
    d = np.stack([t[:, 1], -t[:, 0]], 1)
    w = 1.75 + 1.9 * liscio(7.0, 0.0, c[-1] - c) + 0.6 * liscio(5.0, 0.0, c)
    O = np.linspace(-1, 1, 9)
    T = np.stack([suolo_gioco(P[:, 0] + d[:, 0] * w * o, P[:, 1] + d[:, 1] * w * o) for o in O], 1)
    piega = np.clip(0.30 * (T[:, -1] - T[:, 0]) / (2 * w), -0.10, 0.10)
    k = np.ones(7) / 7
    piega = np.convolve(np.pad(piega, 3, mode="edge"), k, "valid")
    serve = (T - piega[:, None] * w[:, None] * O[None]).max(1) + 0.07
    z = serve.copy()
    for _ in range(3):
        z = np.maximum(serve, np.convolve(np.pad(z, 2, mode="edge"), np.ones(5) / 5, "valid"))
    z = z + (serve - z) * np.maximum(liscio(12.0, 3.0, c), liscio(5.0, 2.0, c[-1] - c)) - 0.02 * (c[-1] - c < 3)
    print("sterrata, triangoli: %.0f m, pendenza fino a %.2f, muretti fino a %.2f m" % (c[-1], np.abs(np.gradient(z, c)).max(), max((z + piega * w * o - T[:, i]).max() for i, o in ((0, -1), (-1, 1)))))
    return P, d, z, piega, w


def sentiero(bozza):
    """la sterrata che sale a tornante dalla torre alla litoranea, sostenuta a valle da un muretto a secco (nel gioco: nel vero la torre è in mezzo alle case)."""
    P, d, z, piega, w = via()
    caso, n = random.Random(77), len(P)
    Q = lambda i, o, h: (P[i, 0] + d[i, 0] * o, P[i, 1] + d[i, 1] * o, h)
    T = lambda i, o: ter(P[i, 0] + d[i, 0] * o, -(P[i, 1] + d[i, 1] * o))
    colonne = ((-1.0, 0.0), (-0.72, 0.01), (-0.24, -0.02), (0.24, -0.02), (0.72, 0.01), (1.0, 0.0))
    righe, vuoto = [], []
    for i in range(n):
        storto = [1 + 0.05 * float(N1(i * 0.4, j * 7.0, 3.0)) for j in range(6)]
        riga = [Q(i, o * w[i] * k, z[i] + piega[i] * o * w[i] + h) for (o, h), k in zip(colonne, storto)]
        g = [z[i] + piega[i] * o * w[i] - T(i, o * w[i]) for o in (-1, 1)]
        fuori = [0.16 if q > 0.34 else 0.55 for q in g]
        a, b = -w[i] * storto[0] - fuori[0], w[i] * storto[5] + fuori[1]
        righe.append([Q(i, a, T(i, a) - 0.28)] + riga + [Q(i, b, T(i, b) - 0.28)])
        vuoto.append(g)
    v = [p for r in righe for p in r]
    facce, prato = {ER: [], TE: [], SM: []}, []
    for i in range(n - 1):
        for j in range(7):
            f = [i * 8 + j, i * 8 + j + 1, (i + 1) * 8 + j + 1, (i + 1) * 8 + j]
            lato = 0 if j == 0 else 1 if j == 6 else None
            m = TE if j in (2, 4) else ER if lato is None else SM if max(vuoto[i][lato], vuoto[i + 1][lato]) > 0.34 else ER
            (prato if m == ER and lato is None else facce[m]).append(f)
    for m, f in facce.items():
        kit.add(m, v, f)
    a, t = np.array(v), np.array([q for f in prato for q in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])      # l'erba in mezzo e ai lati delle carraie, a chiazze
    c = lambda q: N2(q[:, 0] / 2.1, q[:, 1] / 2.1, 9.0) + 0.5 * N1(q[:, 0] / 0.8, q[:, 1] / 0.8, 9.0) + 0.16
    a, t = roccia.taglia_su(a, t, c(a), np.ones(len(t), bool))
    pt.posa(a, t, np.where(c(a[t].mean(1)) > 0, ER, TE).astype(object))
    pochi = [r for i, r in enumerate(righe) if i % 2 == 0 or i == n - 1]
    pt.solo_urto(np.array([p for r in pochi for p in (r[0], r[1], r[6], r[7])]), np.array([q for i in range(len(pochi) - 1) for j in range(3) for a, b, c, e in [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4)] for q in ((a, b, c), (a, c, e))]))
    k = 0.5 if bozza else 1.0
    for i in range(1, n - 3):                               # le pietre grosse in cima al muretto, e i cespugli
        for lato, o in ((0, -1), (1, 1)):
            if vuoto[i][lato] > 0.34:
                for _ in range(2):
                    f = caso.uniform(0, 1)
                    x, y = P[i] * (1 - f) + P[i + 1] * f + d[i] * o * (w[i] + caso.uniform(-0.10, 0.10))
                    tc.masso(SM + "_c" if caso.random() < 0.8 else RO + "_c", x, -y, z[i] * (1 - f) + z[i + 1] * f + piega[i] * o * w[i] - 0.05, caso.uniform(0.14, 0.25), 7000 + i, caso.uniform(0.55, 0.9), m=5)
            if caso.random() < 0.10 * k and i > 6:
                x, y = P[i] + d[i] * o * (w[i] + caso.uniform(0.7, 1.8))
                r = caso.uniform(0.35, 0.8)
                cesto(x, y, r, r * caso.uniform(0.7, 1.0), 800 + i, int(110 * r), ter(x, -y) - 0.08, caso.choice((VI, VF)), caso.choice((VF, VO)))
        if caso.random() < 0.8 * k:
            o = caso.choice((-1.0, -0.9, 0.0, 0.05, 0.9, 1.0)) * w[i]
            x, y = P[i] + d[i] * o
            pt.ciuffo(caso, caso.choice((VO, VF, SE)), x, y, z[i] + piega[i] * o, caso.uniform(0.10, 0.24), 0.45, 5)


# ---- le piante ---------------------------------------------------------------------------------------------------------------
def pala(mat, base, az, su, l, w, sp=0.030):
    """una pala di fico d'India: ovale grosso, dal punto base nella direzione (az, su); rende la punta."""
    c, s, ca, sa = math.cos(su), math.sin(su), math.cos(az), math.sin(az)
    e = (ca * c, sa * c, s)
    q = (-sa, ca, 0.0)
    n = (-ca * s, -sa * s, c)
    P = lambda a, b, h: tuple(base[i] + e[i] * a * l + q[i] * b * w + n[i] * h for i in range(3))
    v = [P(a, b, 0.0) for a, b in ((0.0, 0.0), (0.24, 0.74), (0.58, 1.0), (0.88, 0.62), (1.0, 0.0), (0.88, -0.62), (0.58, -1.0), (0.24, -0.74))] + [P(0.55, 0, sp), P(0.55, 0, -sp)]
    f = [[i, (i + 1) % 8, 9] for i in range(8)] + [[(i + 1) % 8, i, 8] for i in range(8)]
    kit.add(mat, v, f)
    return P(0.97, 0, 0)


def fico(caso, x, y, z, alto):
    """un cespo di fico d'India che cresce a pale, una sull'altra."""
    vivi = [((x + caso.uniform(-0.25, 0.25), y + caso.uniform(-0.25, 0.25), z - 0.08), caso.uniform(0, 6.3), caso.uniform(0.7, 1.5), 0) for _ in range(caso.randint(3, 5))]
    quante = 0
    while vivi and quante < 44:
        base, az, su, g = vivi.pop(0)
        quante += 1
        l = caso.uniform(0.40, 0.56) * (1.0 if g else 1.15)
        m = caso.choice((FI, FI, FC) if g < 2 else (FI, FC, FC, FC, FG))
        cima = pala(m, base, az, su, l, l * caso.uniform(0.30, 0.38))
        if cima[2] - z < alto and g < 6:
            for _ in range(caso.choice((1, 2, 2, 3) if g < 4 else (0, 1, 1, 2))):
                vivi.append((cima, az + caso.uniform(-1.5, 1.5) + (math.pi if caso.random() < 0.3 else 0), min(1.65, max(0.35, su + caso.uniform(-0.75, 0.45))), g + 1))


def massa(caso, mat, x, y, z, r, h):
    """la pianta vista da lontano (solo LOD1): una cupola bitorzoluta."""
    n, v = 7, []
    for f, g in ((0.80, -0.05), (1.0, 0.35), (0.72, 0.78)):
        v += [(x + r * f * k * math.cos(2 * math.pi * i / n), y + r * f * k * math.sin(2 * math.pi * i / n), z + h * g * caso.uniform(0.85, 1.12)) for i in range(n) for k in [caso.uniform(0.8, 1.2)]]
    v.append((x, y, z + h))
    scultura._LONTANO.append((mat, v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]))


def agave(caso, x, y, z, r):
    for i in range(caso.randint(16, 22)):
        a, su, l = 2.399 * i + caso.uniform(-0.2, 0.2), 0.35 + 1.05 * i / 21, r * caso.uniform(0.85, 1.1)
        c, s, w = math.cos(a), math.sin(a), r * 0.085
        p = lambda t, k, h: (x + c * l * t * math.cos(su * (1 - 0.15 * t)) - s * w * k, y + s * l * t * math.cos(su * (1 - 0.15 * t)) + c * w * k, z + l * t * math.sin(su) * (1 - 0.10 * t) + h)
        v = [p(0.03, -0.7, 0), p(0.03, 0.7, 0), p(0.4, -1, 0.03), p(0.4, 1, 0.03), p(1.0, 0, 0), p(0.4, 0, -w * 0.5)]
        kit.add(AG, v, [[0, 1, 3, 2], [2, 3, 4], [1, 0, 5], [0, 2, 5], [3, 1, 5], [2, 4, 5], [4, 3, 5]])


class _M:
    VI, VF = VI, VF


cesto = lambda x, y, r, h, seme, foglie, z0, scuro, chiaro: tc.cespo(_M, x, -y, r, h, seme, foglie, z0=z0, scuro=scuro, chiaro=chiaro)


def verde(bozza):
    caso, k = random.Random(33), 0.45 if bozza else 1.0
    S = lambda x, y: suolo(x, y)
    # fichi d'India contro il muro di mezzogiorno, fitti a levante, e le agavi vicino alla porticina
    n = int(58 * k) + 4
    for i in range(n):
        t = i / (n - 1)
        x = 12.6 + 15.6 * t + caso.uniform(-0.3, 0.3)
        y = float(np.interp(x, [8.7, 20.6, 28.0], [-3.0, 0.9, 3.1])) - caso.uniform(0.75, 2.5)
        alto = float(np.interp(x, [12.6, 15.5, 18, 24, 28.5], [0.8, 1.4, 2.2, 2.35, 1.2])) * caso.uniform(0.7, 1.05)
        fico(caso, x, y, S(x, y), alto)
        massa(caso, FI if i % 3 else FC, x, y, S(x, y), 0.55 + 0.22 * alto, alto * 1.05)
    tc.solo_urto(lambda: muro(FI, [(15.6, -2.4), (20.8, -0.7), (27.6, 1.4)], lambda i: [(-0.7, 0.0), (0.7, 0.0), (0.7, 1.7), (-0.7, 1.7)]))      # la macchia di fichi non si attraversa
    for x, y, r in ((9.7, -3.75, 0.85), (10.6, -3.5, 0.95), (11.5, -3.4, 0.75), (9.1, -4.3, 0.55), (12.2, -3.9, 0.6), (28.9, 1.7, 0.7), (30.6, 3.4, 0.55)):
        agave(caso, x, y, S(x, y) - 0.03, r)
    # il finocchio di mare e i cespugli bassi sulla roccia, ai lati degli scalini e al piede dello zoccolo
    for i in range(int(96 * k)):
        if i % 3:
            l, o = caso.uniform(0.3, 6.6), caso.choice((-1, 1, 1)) * caso.uniform(1.8, 3.9)
            (x0, y0), (ux, uy) = SCALA
            x, y = x0 + ux * l - uy * o, y0 + uy * l + ux * o
        else:
            j = caso.uniform(0, 7.99)
            (xa, ya), (xb, yb) = PODIO[int(j)], PODIO[int(j) + 1]
            f = j - int(j)
            x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
            q = math.hypot(x, y)
            x, y = x * (1 + caso.uniform(0.06, 0.20)), y * (1 + caso.uniform(0.06, 0.20))
        if math.hypot(x, y) < 6.3:
            continue
        r = caso.uniform(0.28, 0.62)
        tc.cespo(_M, x, -y, r, r * caso.uniform(0.6, 1.0), 300 + i, int(80 * r), z0=S(x, y) - 0.05, scuro=caso.choice((VI, VF)), chiaro=caso.choice((VF, VO, VO)))
    for i in range(int(80 * k)):                            # la fascia bassa al piede dello zoccolo
        j = caso.uniform(0, 8.99)
        (xa, ya), (xb, yb) = PODIO[int(j)], PODIO[int(j) + 1]
        f = j - int(j)
        x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
        q = 1 + caso.uniform(0.55, 1.35) / math.hypot(x, y)
        r = caso.uniform(0.20, 0.46)
        tc.cespo(_M, x * q, -y * q, r, r * caso.uniform(0.5, 0.85), 500 + i, int(76 * r), z0=S(x * q, y * q) - 0.06, scuro=caso.choice((VI, VF)), chiaro=caso.choice((VF, VF, VO)))
    for i in range(int(13 * k)):                            # contro il muro di maestro
        t = caso.uniform(1.0, 7.6)
        x, y = lungo(NW0, NW1, t)
        o = caso.uniform(0.5, 0.95)
        x, y = x - 0.646 * o, y + 0.763 * o
        r = caso.uniform(0.25, 0.5)
        tc.cespo(_M, x, -y, r, r * 0.9, 400 + i, int(150 * r), z0=S(x, y) - 0.04, scuro=VF, chiaro=caso.choice((VO, SE)))
    # erba a ciuffi
    for _ in range(int(2300 * k)):
        x, y = caso.uniform(-16, 37), caso.uniform(-19, 24)
        if bor(x, y) < 0.7 or math.hypot(x, y) < 6.0 or fir(CORTILE, x, y) > -0.2 or fir(ALTO, x, y) > -0.5 and (y < 4 or fir(SCARPA, x, y) > -0.5):
            continue
        v = fir(VIA_S, x, y)
        if v > -0.25 and caso.random() < 0.985 or fir(BANCHINA, x, y) > -0.2 or abs(scala_qui(x, y)[1]) < 1.9 and scala_qui(x, y)[0] > -0.3:
            continue
        pt.ciuffo(caso, caso.choice((VO, VF, VF, SE, VO)), x, y, S(x, y), caso.uniform(0.10, 0.27), 0.45, 6)


def rocce(bozza):
    """gli scogli al piede dello zoccolo e fra gli scalini."""
    caso, k = random.Random(12), 0.5 if bozza else 1.0
    for i in range(int(110 * k)):
        if i % 2:
            l, o = caso.uniform(0.0, 7.2), caso.choice((-1, 1)) * caso.uniform(1.55, 3.4)
            (x0, y0), (ux, uy) = SCALA
            x, y = x0 + ux * l - uy * o, y0 + uy * l + ux * o
        else:
            j = caso.uniform(0, 8.6)
            (xa, ya), (xb, yb) = PODIO[int(j)], PODIO[int(j) + 1]
            f = j - int(j)
            q = 1 + caso.uniform(0.005, 0.15)
            x, y = (xa + (xb - xa) * f) * q, (ya + (yb - ya) * f) * q
        if math.hypot(x, y) < 6.6:
            continue
        r = 0.16 + 0.50 * caso.random() ** 1.7
        tc.masso(RO + "_c" if caso.random() < 0.7 else R2 + "_c", x, -y, suolo(x, y) - 0.22 * r, r, 600 + i, caso.uniform(0.35, 0.8), m=8)
    for i in range(int(150 * k)):
        x, y = caso.uniform(-15, 36), caso.uniform(-18, 22)
        if bor(x, y) > 1 and fir(ALTO, x, y) < -0.4:
            pt.sasso(caso, x, y, suolo(x, y) + 0.01, 0.04 + 0.10 * caso.random() ** 2, caso.choice((RO + "_c", ST)), 0.8)


def cartello():
    """il divieto davanti alla porticina: un palo di ferro col disco."""
    x, y = 3.3, -9.85
    z = suolo(x, y)
    kit.tube(FE, (x, z - 0.2, -y), (x, z + 2.25, -y), 0.026, seg=8)
    n = 18
    for r, o, m in ((0.23, 0.0, p_ + "rosso"), (0.175, 0.012, p_ + "blu")):
        v = [(x + 0.035 + o, y + r * math.cos(2 * math.pi * i / n), z + 2.0 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        v += [(q[0] - 0.012 - o, q[1], q[2]) for q in v]
        kit.add(m, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])
    s, r = math.sqrt(0.5), 0.175
    v = [(x + 0.053, y + a, z + 2.0 + b) for a, b in ((-r * s - 0.02, -r * s + 0.02), (-r * s + 0.02, -r * s - 0.02), (r * s + 0.02, r * s - 0.02), (r * s - 0.02, r * s + 0.02))]
    kit.add(p_ + "rosso", v, [[0, 1, 2, 3], [3, 2, 1, 0]])


for _n in (RO, R2, ZO, SM):                                         # gemelli per i pezzi chiusi: il verso lo ricalcola kit.build
    kit.COLORS[_n + "_c"], kit.TILE[_n + "_c"] = kit.COLORS[_n], 2.0
kit.COLORS.update({p_ + "rosso": (0.62, 0.10, 0.08), p_ + "blu": (0.10, 0.20, 0.45)})
kit.TILE.update({p_ + "rosso": 1.0, p_ + "blu": 1.0})


# ---- la pittura --------------------------------------------------------------------------------------------------------------
Z0, Z1 = -1.4, 9.7


def dipingi(nome, w=1024, h=1024):
    """mezza torre stesa: intonaco steso a fasce, aloni, colature sotto davanzali e cordone, umido al piede."""
    base = 0.0 if nome == TL else 180.0
    A, Z = np.meshgrid(base + 180.0 * (np.arange(w) + 0.5) / w, Z0 + (Z1 - Z0) * (np.arange(h) + 0.5) / h)
    U = np.radians(A) * 5.3
    f = lambda N, l, lz=None, o=0.0: N(U / l + o, 5.0 + o, Z / (lz or l) + o)
    t = np.ones(U.shape + (3,)) * np.array((0.790, 0.640, 0.480))
    rosa = liscio(-0.15, 0.6, f(N1, 2.2, 1.3, 3.0) + 0.4 * f(N2, 0.7, 0.5, 3.0))[..., None] * 0.42
    t = t * (1 - rosa) + np.array((0.765, 0.605, 0.465)) * rosa
    chiaro = liscio(0.0, 0.65, f(N2, 1.4, 0.5, 9.0) + 0.45 * f(N3, 0.4, 0.22, 9.0))[..., None] * 0.34
    t = t * (1 - chiaro) + np.array((0.835, 0.70, 0.545)) * chiaro
    luce = 1 + 0.016 * f(N1, 3.0, 0.16, 13.0) + 0.026 * f(N2, 0.35, 0.20, 14.0) + 0.030 * f(N3, 0.06, 0.05, 15.0) + 0.020 * f(N1, 0.03, 0.03, 16.0)      # le passate del frattazzo, a fasce
    for z in (1.55, 3.30, 7.15):                            # le riprese dell'intonaco fra un ponteggio e l'altro
        luce -= 0.022 * liscio(0.05, 0.0, np.abs(Z - z - 0.05 * f(N1, 1.7, 9.0, 21.0 + z))) * liscio(-0.35, 0.25, f(N2, 1.6, 9.0, 23.0 + z))
    colate = liscio(-0.05, 0.6, f(N1, 0.16, 3.2, 31.0) + 0.5 * f(N2, 0.07, 1.6, 31.0))
    ombra = 0.055 * colate * (liscio(1.5, 0.1, ZT - 0.12 - Z) * (Z < ZT) + 0.8 * liscio(1.7, 0.1, 9.35 - Z))
    for a in AZ:
        for fin in (SOPRA, SOTTO):
            du = (((A - a + 180) % 360) - 180) * math.pi / 180 * RAG(Z)
            sotto = fin["zs"] - 0.08 - Z
            ombra = ombra + 0.10 * liscio(-0.05, 0.05, sotto) * liscio(1.9, 0.0, sotto) * liscio(fin["w"] + 0.16, fin["w"] - 0.02, np.abs(du)) * (0.30 + 0.70 * colate)
            contorno = np.maximum(np.abs(du) - fin["w"], np.maximum(fin["zs"] - Z, Z - fin["za"]))
            ombra = ombra + 0.05 * liscio(0.35, 0.0, contorno)
    piede_ = liscio(1.5, 0.0, Z + 0.7 * f(N1, 1.0, 0.8, 41.0) + 0.3 * f(N2, 0.3, 0.3, 41.0))
    t = t * (luce - ombra)[..., None]
    t = t * (1 - 0.30 * piede_[..., None]) + np.array((0.60, 0.485, 0.385)) * 0.30 * piede_[..., None]
    grigio = liscio(0.25, 0.7, f(N1, 0.9, 0.45, 51.0) + 0.5 * f(N3, 0.25, 0.18, 51.0))[..., None] * 0.13
    t = t * (1 - grigio) + np.array((0.63, 0.56, 0.485)) * grigio
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 1569, {IO: r(0.07, 0.0), DA: r(0.06, 0.004), CO: r(0.07, 0.004), TT: r(0.10, 0.02), LE: r(0.16, 0.02), LP: r(0.16, 0.02), FE: r(0.12, 0.01, 64), VE: r(0.10, 0.0, 64), BU: r(0.05, 0.0, 32),
                                             RO: r(0.17, 0.11, 256), R2: r(0.18, 0.11, 256), RO + "_c": r(0.17, 0.11), R2 + "_c": r(0.18, 0.11), ZO: r(0.11, 0.05, 256), ZO + "_c": r(0.12, 0.05), CE: r(0.07, 0.03, 256), AS: r(0.055, 0.06, 256), AR: r(0.12, 0.13, 256), TE: r(0.13, 0.05, 256),
                                             ER: r(0.20, 0.07, 256), CB: r(0.05, 0.03, 256), ST: r(0.13, 0.09), VI: r(0.20, 0.04), VF: r(0.18, 0.0), VO: r(0.15, 0.0), SE: r(0.10, 0.0), FI: r(0.10, 0.035), FC: r(0.09, 0.03), FG: r(0.10, 0.03),
                                             AG: r(0.10, 0.0), p_ + "rosso": r(0.04, 0.0, 32), p_ + "blu": r(0.04, 0.0, 32)})
    img[IN] = intonaco.texture(IN, (0.70, 0.565, 0.445), 0.0, 61, macchie=0.022)
    img[SC] = intonaco.texture(SC, (0.65, 0.525, 0.40), 0.0, 62, macchie=0.05)
    img[MG] = intonaco.texture(MG, (0.62, 0.52, 0.405), 0.02, 63, macchie=0.055, chiazze=120)
    img[MC] = intonaco.texture(MC, (0.62, 0.53, 0.42), 0.04, 64, macchie=0.045, chiazze=90)
    img[SM] = pt.texture(SM, corsi=9, per_riga=6, seme=66, fuga=0.40)
    img[SM + "_c"] = img[SM]
    if "bozza" in sys.argv and "dipingi" not in sys.argv and all(os.path.exists(os.path.join(kit.HERE, "textures", n + ".png")) for n in TELE):
        import bpy
        return {**img, **{n: bpy.data.images.load(os.path.join(kit.HERE, "textures", n + ".png"), check_existing=True) for n in TELE}}
    for n in TELE:
        img[n] = dipingi(n)
    return img


def avvolgi(ob):
    """le due tele tornano attorno alla torre: u = azimut, v = quota."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    for p in me.polygons:
        k = nomi[p.material_index]
        if k in TELE:
            base = 0.0 if k == TL else 180.0
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                a = math.degrees(math.atan2(q.x, q.y)) % 360
                c = math.degrees(math.atan2(p.center.x, p.center.y)) % 360
                a = a + 360 if a - c < -180 else a - 360 if a - c > 180 else a
                uv[l].uv = (min(max((a - base) / 180.0, 0.0005), 0.9995), min(max((q.z - HB - Z0) / (Z1 - Z0), 0.001), 0.999))


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    fermo()
    sol = scultura.collisioni_inizio()
    sol(False)
    pelle()
    for a in AZ:
        finestra(a, SOPRA, True)
        finestra(a, SOTTO, False)
    sol(True)
    tc.solo_urto(lambda: anello(IN, [(R1 - 1.2, -1.0), (float(RAG(-1.0)), -1.0), (R1, ZT), (R2_, ZP), (R1 - 1.2, ZP)], passo=12.0))
    corona(sol)
    torretta(sol)
    recinti(sol)
    scalone(sol)
    cancello(sol)
    scarpa(sol)
    scalini(sol)
    moncone(sol)
    sol(False)
    terra()
    zoccolo()
    sentiero(bozza)
    rocce(bozza)
    verde(bozza)
    cartello()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.30, ",".join((SE, VO, FE, FI, FC, FG, p_ + "rosso", p_ + "blu"))
    ob["lod1_fermi"] = ",".join(TELE + (IO, MG, SC, CO, DA))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
