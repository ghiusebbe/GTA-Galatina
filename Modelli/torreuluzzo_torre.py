"""
Torre Uluzzo, o Crustano (Nardò, 1568): la torre costiera mezza crollata sopra la baia di Uluzzo, dentro il parco di Porto Selvaggio. Restano il blocco pieno
di sotto, col pavimento del piano alto a cinque metri, e i muri attorno: intero il lato di sud-ovest con le caditoie, squarciati gli altri tre.

    blender -b Modelli/torreuluzzo_torre.blend --python Modelli/torreuluzzo_torre.py [-- bozza]
    blender -b Modelli/torreuluzzo_torre.blend --python Tools/blender_landmark.py -- esporta

Pianta e quote dal prospetto misurato di una tesi del Politecnico di Torino; i crolli sono letti faccia per faccia su quattro foto prese dal drone, con le
fotocamere ricostruite (misure.json). La massa è scolpita a cubetti di 14 cm, cantonali e pietre in fuori sono pezzi veri (Modelli/pietrame.py).
Fonti e stime: Tools/sorgenti/torreuluzzo_torre/LEGGIMI.md.
Coordinate della ricetta: x verso sud-est (a destra di chi guarda il lato delle caditoie), y = -d verso nord-est, z dal prato; 0 = centro della torre.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from roccia import distanza, liscio  # noqa: E402

ID = "torreuluzzo_torre"
p_ = "uluzzo_"
MU, IN, CN, CS, RT, ER, PA, RO, BU = (p_ + s for s in ("pietrame", "intonaco", "cantonali", "cantonali_scuri", "rotture", "erba", "terra", "pietraia", "buio"))
S1, S2, S3, VI, VF, SE, RS = (p_ + s for s in ("sasso_chiaro", "sasso", "sasso_scuro", "foglie_scure", "foglie", "secco", "erba_rossa"))
kit.COLORS.update({MU: (0.80, 0.72, 0.625), IN: (0.755, 0.67, 0.58), CN: (0.74, 0.67, 0.575), CS: (0.64, 0.59, 0.515), RT: (0.72, 0.64, 0.55), ER: (0.43, 0.435, 0.265), PA: (0.665, 0.57, 0.455), RO: (0.655, 0.60, 0.505), BU: (0.09, 0.08, 0.07),
                   S1: (0.80, 0.745, 0.665), S2: (0.715, 0.64, 0.55), S3: (0.58, 0.51, 0.435), VI: (0.17, 0.195, 0.125), VF: (0.33, 0.37, 0.215), SE: (0.55, 0.47, 0.32), RS: (0.47, 0.35, 0.305)})
kit.TILE.update({MU: 2.5, IN: 3.0, CN: 2.0, CS: 2.0, RT: 1.9, ER: 4.0, PA: 4.0, RO: 3.0, BU: 1.0, S1: 1.5, S2: 1.5, S3: 1.5, VI: 1.0, VF: 1.0, SE: 1.0, RS: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (MU, IN, RT, ER, PA, RO, BU)
SASSI = (S1, S1, S2, S2, S2, S3)
QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]                    # kit.P(x, z, d): d = verso sud-ovest

PIANO = 4.85                                                # il pavimento del piano alto, sulla volta piena di macerie
H = lambda z: 4.655 - 0.0835 * z                            # mezzo lato: il muro è a scarpa fino in cima
STANZA = (2.03, 2.30)                                       # mezza stanza in x e in y
# la cima di ogni muro, letta sulle foto lungo la faccia di fuori: (posizione, quota)
SW = [(-4.7, 7.15), (-3.72, 7.15), (-3.55, 7.75), (-3.0, 7.85), (-2.85, 8.45), (-2.0, 8.35), (-1.5, 8.05), (-0.4, 8.2), (0.5, 8.05), (1.5, 8.2), (2.9, 8.25), (4.7, 8.35)]
NW = [(-4.7, 7.05), (-3.45, 7.10), (-3.30, 7.85), (-2.1, 7.95), (-1.5, 7.80), (-1.35, 7.4), (-1.2, 6.95), (-1.0, 6.5), (-0.7, 6.2), (-0.5, 5.65), (0.25, 5.45), (0.6, 5.65), (1.1, 5.75), (1.3, 6.0), (1.8, 6.25), (2.1, 6.45), (2.45, 6.85), (2.75, 7.05),
      (2.98, 7.5), (3.06, 8.9), (3.35, 9.5), (3.8, 9.3), (4.1, 8.6), (4.7, 8.4)]     # in y: da sud-ovest a nord-est
SE_ = [(-4.7, 8.35), (-1.0, 8.35), (-0.85, 7.6), (-0.62, 7.0), (-0.5, 5.8), (-0.3, 5.45), (0.4, 5.35), (1.45, 5.5), (1.6, 6.25), (1.8, 6.65), (2.5, 6.6), (3.2, 6.25), (3.42, 5.5), (3.6, 4.6), (4.7, 4.3)]
NE = [(-4.7, 7.6), (-4.0, 7.8), (-3.7, 8.7), (-3.3, 9.6), (-2.8, 10.05), (-2.3, 9.95), (-1.6, 9.35), (-0.95, 8.75), (-0.62, 8.0), (-0.48, 6.4), (-0.25, 5.8), (0.7, 5.5), (1.3, 5.3), (2.5, 5.05), (3.2, 4.8), (3.8, 4.5), (4.7, 4.4)]
MANCA = [(-1, 0), (1.7, 0.0), (2.3, 0.35), (2.9, 0.62), (3.6, 0.85), (4.4, 1.0), (5.4, 1.2), (9, 1.2)]        # lo spigolo di levante: quanto se n'è andato, per quota
BUCO = [(-4.4, 0.0), (-3.7, 0.0), (-2.8, 0.25), (-2.0, 0.45), (-1.5, 0.85), (-0.94, 1.15), (-0.5, 1.65), (0.05, 2.05), (0.95, 1.9), (2.06, 1.48), (2.8, 1.05), (3.2, 0.5), (3.5, 0.0), (4.4, 0.0)]           # la grotta sotto il lato di nord-ovest, in y
CORNICE = 7.05
N1, N2, N3 = roccia.Rumore(51), roccia.Rumore(52), roccia.Rumore(53)
ter = tc.terreno(ID)
interp = lambda x, tab: np.interp(x, [a for a, _ in tab], [b for _, b in tab])
SENTIERI = [[(1.1, 18.5), (3.4, 13.0), (6.6, 8.4), (8.0, 5.1), (8.9, 0.5), (10.6, -3.3), (13.5, -9.0), (15.0, -15.0)], [(8.4, 3.0), (6.9, -3.0), (4.5, -7.2), (-1.0, -8.6), (-8.0, -10.5), (-16.0, -9.0)]]


def cima(X, Y):
    """quota della cima dei muri: il profilo della faccia più vicina; agli spigoli decide quello più rovinato, a nord il dente più alto."""
    a, b = STANZA
    sw, nw, se, ne = interp(X, SW), interp(Y, NW), interp(Y, SE_), interp(X, NE)
    T = np.where(Y < 0, sw, ne)
    lato = np.where(X < 0, nw, se)
    fx, fy = np.abs(X) - a, np.abs(Y) - b                   # quanto si è dentro il muro di fianco / di fronte
    t = np.where((fx > 0) & (fy <= 0), lato, T)
    ang = (fx > 0) & (fy > 0)
    nord, ovest, levante = (X < 0) & (Y > 0), (X < 0) & (Y < 0), (X > 0) & (Y > 0)
    t = np.where(ang & nord, np.minimum(T, lato + 0.45), t)
    t = np.where(ang & ovest, np.where(np.maximum(-X, -Y) > 3.15, np.minimum(T, lato), np.maximum(T, lato)), t)
    t = np.where(ang & levante, np.minimum(T, lato), t)
    return np.where(ang & (X > 0) & (Y < 0), np.maximum(T, lato), t)


def macerie(X, Y):
    """il piano alto pieno di macerie ed erba: più alto sotto il dente di nord e dove i muri sono caduti dentro."""
    d = np.hypot(X + 2.0, Y - 2.2)
    return PIANO + 2.6 * np.clip(1 - d / 2.6, 0, 1) ** 1.3 + 0.35 * liscio(0.6, 2.2, Y) + 0.30 * liscio(0.8, 2.0, X) * liscio(-1.2, 0.4, Y) + 0.16 * N1(X / 0.9, Y / 0.9, 3.0) + 0.10 * N2(X / 0.4, Y / 0.4, 5.0)


def massa():
    """il volume della torre: positivo dentro."""
    h = 0.14
    u, w, z = np.arange(-5.04, 5.05, h), np.arange(-5.04, 5.05, h), np.arange(-0.62, 10.4, h)
    X, Y, Z = np.meshgrid(u, w, z, indexing="ij")
    x2, y2 = X[:, :, 0], Y[:, :, 0]
    corso = np.floor(Z / 0.30 + 0.01)
    denti = lambda a, passo, seme: N1(np.floor(a / passo) * 0.73 + seme, corso * 0.71, seme)
    roso = 0.030 * N3(X / 0.42, Y / 0.42, Z / 0.30) + 0.025 * N1(X / 1.3, Y / 1.3, Z / 1.0)
    fuori = H(Z) - 0.035 - 0.085 * (Z > CORNICE) - np.maximum(np.abs(X), np.abs(Y)) + roso
    fuori = np.minimum(fuori, (H(Z) + Y * -1.0) * 0 + 9)
    c = (H(Z) - X) + (H(Z) - Y)                             # lo spigolo di levante
    fuori = np.minimum(fuori, (c - interp(Z, MANCA) * (1 + 0.45 * denti(X - Y, 0.42, 2.0)) - 0.0) * 0.72 + 9 * (Z < 1.6))
    T = cima(x2, y2) + 0.16 * N1(np.floor(x2 / 0.42) * 0.7, np.floor(y2 / 0.42) * 0.7, 2.2) + 0.10 * N2(x2 / 0.5, y2 / 0.5, 8.0)
    stanza = np.maximum(np.abs(X) - STANZA[0], np.abs(Y) - STANZA[1]) + roso
    pancia = np.where((X < 0.2) & (Y > 0.5), 0.75 * np.clip((9.2 - Z) / 3.5, 0, 1) + 0.25 * N1(X / 0.8, Y / 0.8, Z / 0.7), 0.0)      # il dente di nord è gonfio di sacco
    muri = np.minimum.reduce([fuori, (T[:, :, None] - Z), stanza + pancia])
    piano = np.minimum(fuori, macerie(x2, y2)[:, :, None] - Z)
    f = np.maximum(muri, piano)
    # le due grotte alla base, dove hanno cavato le pietre
    dentro = X + H(Z)
    f = np.minimum(f, Z - interp(Y, BUCO) * np.sqrt(np.clip(1 - (dentro / 2.5) ** 2, 0, 1)) - 0.10 * N1(X / 0.6, Y / 0.6, 6.0) + 9 * (dentro > 2.5) + 9 * (interp(Y, BUCO) <= 0.02))
    dentro = H(Z) - Y
    alto = 2.35 * np.sqrt(np.clip(1 - ((X + 1.65) / 1.45) ** 4, 0, 1))
    f = np.minimum(f, Z - alto * np.sqrt(np.clip(1 - (dentro / 1.35) ** 4, 0, 1)) + 9 * (dentro > 1.35) + 9 * (np.abs(X + 1.65) > 1.42))
    for y, q, r in ((3.0, 1.15, 0.24), (2.2, 3.3, 0.16), (-3.45, 2.55, 0.13)):                                                      # buche nel fianco di sud-est
        f = np.minimum(f, np.sqrt((X - H(q)) ** 2 + (Y - y) ** 2 + (Z - q) ** 2) - r)
    for x, q in ((2.15, 5.55), (-2.75, 4.05), (1.95, 4.15), (-0.6, 4.75)):                                                          # buche pontaie sul lato delle caditoie
        f = np.minimum(f, np.maximum.reduce([np.abs(X - x) - 0.10, np.abs(Z - q) - 0.10, -Y - H(q) - 1, -(-Y - H(q) + 0.42)]))
    return u, w, z, h, f


def intonaco(lungo, z, k):
    """> 0 dove il muro ha ancora la pelle liscia. k: 0 sud-ovest, 1 sud-est, 2 nord-est, 3 nord-ovest; lungo = x o y."""
    m = 0.7 * N1(lungo / 1.1 + 9 * k, z / 0.8, 14.0) + 0.45 * N2(lungo / 0.4, z / 0.35, 15.0 + k)
    if k == 0:
        return 2.35 - z + m
    if k == 1:
        return np.maximum(0.9 - z + m, 1.0 - np.hypot((lungo - 0.7) / 1.3, (z - 4.3) / 0.8) + 0.5 * m)
    if k == 2:
        return 0.9 - np.abs(z - 2.9) + 1.5 * m
    return 1.7 + 0.42 * (lungo + 1.5) - z + m


def torre(bozza):
    u, w, z, h, f = massa()
    v, q = roccia.superficie(f.astype(np.float32), u[0], w[0], z[0], h, h)
    vu, tu = roccia.alleggerisci(v, q, 1100)
    pt.solo_urto(vu, tu)
    rotte = None
    for tris, metti in ((15000, pt.posa), (4600, pt.lontano)):
        vf, tf = roccia.alleggerisci(v, q, tris)
        tf = tf[vf[tf][:, :, 2].max(1) > -0.35]
        pelle = lambda p: H(p[:, 2]) - np.maximum(np.abs(p[:, 0]), np.abs(p[:, 1]))
        faccia = lambda p: np.where(np.abs(p[:, 1]) >= np.abs(p[:, 0]), np.where(p[:, 1] < 0, 0, 2), np.where(p[:, 0] > 0, 1, 3))

        def liscia(p):
            k, s = faccia(p), np.zeros(len(p))
            for i in range(4):
                s = np.where(k == i, intonaco(p[:, 0] if i in (0, 2) else p[:, 1], p[:, 2], i), s)
            return s
        n, c = roccia.normali(vf, tf), vf[tf].mean(1)
        muro = (np.abs(n[:, 2]) < 0.45) & (pelle(c) < 0.22) & (np.maximum(np.abs(n[:, 0]), np.abs(n[:, 1])) > 0.72)
        vf, tf = roccia.taglia_su(vf, tf, liscia(vf), muro)
        n, c = roccia.normali(vf, tf), vf[tf].mean(1)
        x, y, zz = c.T
        muro = (np.abs(n[:, 2]) < 0.45) & (pelle(c) < 0.22) & (np.maximum(np.abs(n[:, 0]), np.abs(n[:, 1])) > 0.72)
        interno = (np.maximum(np.abs(x) - STANZA[0], np.abs(y) - STANZA[1]) < 0.14) & (np.abs(n[:, 2]) < 0.5) & (zz > PIANO - 0.2)
        suolo = (np.abs(x) < 2.5) & (np.abs(y) < 2.6) & (n[:, 2] > 0.55) & (zz < 6.1) | (n[:, 2] > 0.75) & (y > 1.6) & (x > 0) & (x < 3.2) & (zz < 6.0)
        m = np.full(len(tf), RT, object)
        m[muro | interno] = MU
        m[muro & (liscia(c) > 0)] = IN
        m[suolo & (0.9 * N1(x / 1.1, y / 1.1, 30.0) + 0.25 * y + 0.15 * x > -0.15)] = ER
        m[suolo & (m != ER)] = RO
        m[(zz < 2.2) & (pelle(c) > 0.55)] = BU
        metti(vf, tf, m)
        if rotte is None:
            rotte = (vf, tf[m == RT], tf[m == RO], tf[m == ER])
    caso = random.Random(8)
    k = 0.45 if bozza else 1.0
    buono = lambda q, n: q[2] > 0.15 and pelle(np.array([q]))[0] > -0.05 and not (q[2] < 2.3 and n[2] < -0.2)
    a = pt.semina(caso, rotte[0], rotte[1], int(820 * k), 0.12, 0.30, SASSI, 0.16, 0.50, buono)
    b = pt.semina(caso, rotte[0], rotte[2], int(150 * k), 0.09, 0.30, SASSI, 0.35, 0.8)
    b += pt.semina(caso, rotte[0], rotte[3], int(45 * k), 0.08, 0.24, SASSI, 0.35, 1.2)
    print("sassi delle rotture:", a, "del pavimento:", b)
    va, ta = rotte[0], rotte[3]
    for _ in range(int(170 * k)):                           # erba alta fra le macerie
        p = va[ta[caso.randrange(len(ta))]].mean(0)
        pt.ciuffo(caso, caso.choice((SE, VF, VF)), p[0] + caso.uniform(-0.2, 0.2), p[1] + caso.uniform(-0.2, 0.2), p[2] + 0.02, 0.34, 0.25, 6)


FACCE_ = {0: (lambda a, z, s: (a, -(H(z) + s), z), SW), 1: (lambda a, z, s: (H(z) + s, a, z), SE_), 2: (lambda a, z, s: (-a, H(z) + s, z), None), 3: (lambda a, z, s: (-(H(z) + s), -a, z), None)}


def pietre_in_fuori():
    caso, tot = random.Random(21), 0
    for k, (P, _) in FACCE_.items():
        def c_e(a, z, k=k):
            lungo = a if k < 2 else -a
            tab = (SW, SE_, NE, NW)[k]
            if intonaco(np.array([lungo]), np.array([z]), k)[0] > -0.15 or z > np.interp(lungo, *zip(*tab)) - 0.22:
                return False
            if k == 3 and z < np.interp(lungo, *zip(*BUCO)) + 0.35:
                return False
            if k in (1, 2) and (H(z) - lungo) < np.interp(z, *zip(*MANCA)) * 1.5 + 0.1:
                return False
            return z < CORNICE - 0.1
        if k == 1:
            tot += pt.in_fuori(caso, P, c_e, -3.55, 4.2, 0.9, 7.0, SASSI, quota=0.62)
        else:
            tot += pt.in_fuori(caso, P, c_e, -3.45, 3.45, 0.6, 7.0, SASSI, quota=0.50)
    print("pietre in fuori:", tot)


def spigoli():
    """i cantonali di blocchi squadrati e quello che resta delle caditoie."""
    caso = random.Random(5)
    c = (CN, CN, CS)
    pt.cantonale(caso, c, H, -1, -1, -0.25, 6.96)            # ovest, fin sotto la cornice
    pt.cantonale(caso, c, H, 1, -1, -0.25, 6.96)             # sud
    pt.cantonale(caso, (CS, CS, CN), H, -1, 1, -0.25, 8.55, salta=0.02)
    pt.cantonale(caso, c, H, 1, 1, -0.25, 1.55, salta=0.10)
    kit.frame[:] = QUADRO
    h0 = H(CORNICE)
    for k, (a, segno) in enumerate((((0, -1, 1, 0), 1), ((1, 0, 0, 1), 1), ((-1, 0, 0, -1), 1))):     # telai: sud-ovest, sud-est, nord-ovest
        nx, ny, ux, uy = a
        kit.frame[:] = [0.0, 0.0, ux, uy, nx, ny]
        d0 = h0 - 0.30

        def fascia(x0, x1):                                  # la cornice: due listelli
            for z0, z1, s in ((6.93, 7.00, 0.045), (7.07, 7.15, 0.075)):
                kit.box(CN, x0, x1, z0, z1, d0, h0 + s)
            kit.box(CS, x0, x1, 7.00, 7.07, d0, h0 + 0.015)

        def pilastro(b0, b1, t0, t1, alto):                  # più largo in cima, a filo della cornice
            n = 4
            for i in range(n):
                z0, z1 = 7.15 + (alto - 7.15) * i / n, 7.15 + (alto - 7.15) * (i + 1) / n
                f = lambda z, p, q: p + (q - p) * (z - 7.15) / (8.3 - 7.15)
                e = caso.uniform(-0.012, 0.012)
                prisma(caso.choice(c), [(f(z0, b0, t0), z0 + 0.006), (f(z0, b1, t1), z0 + 0.006), (f(z1, b1, t1), z1 - 0.006), (f(z1, b0, t0), z1 - 0.006)], h0 - 0.42, h0 + 0.055 + e)
        if k == 0:
            fascia(-h0 - 0.05, -3.08)
            fascia(3.10, h0 + 0.05)
            pilastro(-1.38, -0.62, -1.52, -0.45, 8.12)
            pilastro(1.18, 1.92, 1.03, 2.08, 8.10)
            pilastro(3.45, h0 + 0.04, 3.28, h0 + 0.05, 8.36)
            pilastro(-3.62, -3.12, -3.70, -2.98, 7.72)
        elif k == 1:                                         # x del telaio = y: verso nord-est
            fascia(-h0 - 0.05, -3.05)
            pilastro(-h0 - 0.05, -3.40, -h0 - 0.05, -3.18, 8.36)
            fascia(-1.42, -0.66)
            pilastro(-1.36, -0.72, -1.50, -0.68, 8.22)
        else:                                                # x del telaio = -y: verso sud-ovest
            pilastro(2.20, 3.20, 2.05, 3.32, 7.98)
            fascia(3.10, h0 + 0.05)
    kit.frame[:] = QUADRO
    # la nicchia murata di blocchi sulla faccia interna del dente di nord
    kit.frame[:] = [-1.62, 1.55, 0.0, -1.0, 1.0, 0.0]
    for i in range(5):
        for j in range(2):
            x0 = -0.62 + 0.60 * j + (0.12 if i % 2 else 0)
            kit.box(CN, x0 + 0.008, x0 + 0.585, 5.15 + 0.29 * i, 5.43 + 0.29 * i, -0.5, 0.30 + caso.uniform(-0.01, 0.01))
    kit.box(IN, -0.95, -0.62, 5.1, 7.6, -0.5, 0.34)
    kit.frame[:] = QUADRO


def quota(X, Y):
    """il terreno attorno: rialzato ai piedi dei muri, col mucchio del crollo a levante."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    d = np.hypot(np.maximum(np.abs(X) - 4.6, 0), np.maximum(np.abs(Y) - 4.6, 0))
    a = np.zeros(np.broadcast(X, Y).shape)
    sw, se, ne = (Y < 0) & (np.abs(Y) >= np.abs(X)), (X > 0) & (np.abs(X) > np.abs(Y)), (Y > 0) & (np.abs(Y) >= np.abs(X))
    a = np.where(sw, 0.72 * np.clip(1 - (X / 4.6) ** 2, 0, 1), a)
    a = np.where(se, np.interp(Y, [-4.6, -3.4, -1.4, 0.0, 1.7, 3.2, 5.0, 6.5], [0, 0.25, 0.9, 1.45, 2.05, 1.75, 1.0, 0.3]), a)
    a = np.where(ne, np.interp(X, [-4.6, -1.0, 1.5, 4.0, 5.5], [0.05, 0.2, 0.5, 1.05, 0.9]), a)
    largo = np.where(se, 3.6, np.where(ne, 2.8, 2.3))
    h = a * np.clip(1 - d / largo, 0, 1) ** 1.25 * (np.maximum(np.abs(X), np.abs(Y)) > 4.35)      # dentro le grotte il fondo è basso
    bordo = np.hypot(X, Y)
    h = h + (0.10 * N1(X / 1.7, Y / 1.7, 2.0) + 0.05 * N2(X / 0.7, Y / 0.7, 3.0) + 0.10) * liscio(12.5, 9.5, bordo)
    return h - 0.35 * liscio(10.8, 13.0, bordo + 1.1 * N1(X / 3.0, Y / 3.0, 7.0))


def suolo(x, y):
    return max(ter(x, -y), float(quota(np.array([x]), np.array([y]))[0])) if math.hypot(x, y) < 13 else ter(x, -y)


def prato():
    p = 0.48
    x = y = np.arange(-13.0, 13.1, p)
    X, Y = np.meshgrid(x, y, indexing="ij")
    Z, n = quota(X, Y), len(x)
    v = np.stack([X, Y, Z], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    t = t[(v[t][:, :, 2].max(1) > -0.02) & ~((np.abs(v[t][:, :, 0]).max(1) < 1.9) & (np.abs(v[t][:, :, 1]).max(1) < 2.8))]
    vu, tu = roccia.alleggerisci(v, t, 700)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 4200)
    sasso_ = lambda x, y: 1.0 * N1(x / 2.2, y / 2.2, 41.0) + 0.7 * N2(x / 0.9, y / 0.9, 42.0) - 0.05 + 1.3 * liscio(2.4, 0.4, np.hypot(x - 5.6, y - 2.6) - 1.8)
    via = lambda x, y: 0.42 - distanza(SENTIERI, x, y, False) + 0.45 * N1(x / 1.3, y / 1.3, 21.0)
    for s in (sasso_, via):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    m = np.full(len(t), ER, object)
    m[sasso_(c[:, 0], c[:, 1]) > 0] = RO
    m[via(c[:, 0], c[:, 1]) > 0] = PA
    pt.posa(v, t, m)
    caso = random.Random(3)
    for g in SENTIERI:                                      # i sentieri continuano fuori dal pezzo di prato
        for (xa, ya), (xb, yb) in zip(g, g[1:]):
            L = math.hypot(xb - xa, yb - ya)
            k = max(1, int(L / 1.6))
            for i in range(k):
                q = [(xa + (xb - xa) * s / k, ya + (yb - ya) * s / k) for s in (i - 0.08, i + 1.08)]
                if min(math.hypot(*w) for w in q) < 11.0:
                    continue
                ux, uy = (yb - ya) / L, -(xb - xa) / L
                r = [caso.uniform(0.25, 0.55) for _ in range(4)]
                pts = [(q[0][0] - ux * r[0], q[0][1] - uy * r[0]), (q[1][0] - ux * r[1], q[1][1] - uy * r[1]), (q[1][0] + ux * r[2], q[1][1] + uy * r[2]), (q[0][0] + ux * r[3], q[0][1] + uy * r[3])]
                kit.add(PA, [(a, b, ter(a, -b) + 0.035) for a, b in pts], [[3, 2, 1, 0]])


def fuori_dai_piedi(x, y, m=0.0):
    return max(abs(x), abs(y)) > 4.9 + m and float(distanza(SENTIERI, np.array([[x]]), np.array([[y]]), False)[0, 0]) > 0.7 + m


def attorno(bozza):
    """pietre, erba secca, lentischi e il muretto a secco crollato di nord-est."""
    caso = random.Random(12)
    n = 0
    while n < (120 if bozza else 300):                       # il pietrame del crollo ai piedi dei muri, fitto a levante
        x, y = (caso.gauss(6.3, 1.4), caso.gauss(2.6, 2.0)) if caso.random() < 0.55 else (caso.uniform(-8, 8), caso.uniform(-8, 8))
        if not fuori_dai_piedi(x, y, -0.1):
            continue
        r = 0.10 + 0.26 * caso.random() ** 2.2
        pt.sasso(caso, x, y, suolo(x, y) + r * 0.15, r, caso.choice(SASSI))
        n += 1
    for _ in range(90 if bozza else 320):                   # sassi sparsi nel prato
        a, r = caso.uniform(0, 6.3), caso.uniform(7, 24)
        x, y = r * math.cos(a), r * math.sin(a)
        if fuori_dai_piedi(x, y, 0.0):
            pt.sasso(caso, x, y, suolo(x, y) + 0.03, 0.10 + 0.30 * caso.random() ** 2, caso.choice((S1, S1, S2)))
    for x, y, r in ((7.4, 5.2, 0.62), (6.4, 6.0, 0.5), (-10.5, -6.0, 0.55), (11.5, 6.5, 0.5), (3.0, -11.5, 0.45)):
        z = suolo(x, y)
        pt.sasso(caso, x, y, z + r * 0.3, r, S2)
        pt.solo_urto([(x + r * 0.8 * a, y + r * 0.8 * b, z + c) for c in (-0.3, r * 0.8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                     [[3, 2, 1], [3, 1, 0], [4, 5, 6], [4, 6, 7]] + [q for i in range(4) for q in ([i, (i + 1) % 4, 4 + (i + 1) % 4], [i, 4 + (i + 1) % 4, 4 + i])])
    for _ in range(110 if bozza else 330):                  # erbe rossicce e secche, a macchie
        a, r = caso.uniform(0, 6.3), caso.uniform(5.5, 22)
        x, y = r * math.cos(a), r * math.sin(a)
        if fuori_dai_piedi(x, y, 0.2) and N1(np.array([x / 4.5]), np.array([y / 4.5]), 60.0)[0] > -0.25:
            pt.ciuffo(caso, caso.choice((RS, RS, SE, VF)), x, y, suolo(x, y), caso.uniform(0.28, 0.6), 0.5, 9)

    class M:
        pass
    m = M()
    m.VI, m.VF = VI, VF
    kit.frame[:] = QUADRO
    # i lentischi veri, dalla foto aerea: uno davanti alla grotta, due a nord-est; poi quelli del prato
    for i, (x, y, r, h) in enumerate(((-7.7, 0.4, 1.75, 1.9), (-7.2, 2.3, 1.45, 1.65), (-8.8, 1.6, 1.3, 1.4), (-1.3, 7.7, 1.9, 2.1), (0.6, 7.0, 1.5, 1.8), (-2.9, 8.3, 1.4, 1.5), (1.9, 5.9, 0.95, 1.4), (-5.5, -12.7, 1.25, 1.1),
                                      (19.2, -1.0, 1.7, 1.5), (18.2, -2.6, 1.2, 1.1), (-13.5, 5.5, 1.2, 1.0), (13.5, 9.8, 1.3, 1.1), (-10.5, 11.5, 1.5, 1.3), (5.2, 12.4, 1.1, 0.9), (4.4, -15.5, 1.2, 1.0))):
        tc.cespo(m, x, -y, r, h, 70 + i, int((60 if bozza else 150) * r), z0=suolo(x, y) - 0.05)
    # il muretto a secco: 14 metri, gonfio e mezzo crollato
    g = [(-2.4, 26.0), (2.2, 26.9), (6.8, 27.4), (11.4, 27.8), (13.6, 24.6)]
    for (xa, ya), (xb, yb) in zip(g, g[1:]):
        L, s = math.hypot(xb - xa, yb - ya), 0.0
        ux, uy = (yb - ya) / L, -(xb - xa) / L
        v = []
        for a, b in ((xa, ya), (xb, yb)):
            z = ter(a, -b)
            v += [(a - ux * 0.5, b - uy * 0.5, z - 0.4), (a + ux * 0.5, b + uy * 0.5, z - 0.4), (a + ux * 0.22, b + uy * 0.22, z + 0.52), (a - ux * 0.22, b - uy * 0.22, z + 0.52)]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        kit.add(MU, v, f)
        pt.lontano(np.array(v), np.array([t for a, b, c, d in f for t in ([a, b, c], [a, c, d])]), np.full(12, MU, object))
        pt.solo_urto(v, [t for a, b, c, d in f for t in ([a, b, c], [a, c, d])])
        while s < L:
            x, y = xa + (xb - xa) * s / L, ya + (yb - ya) * s / L
            z = ter(x, -y)
            for _ in range(4 if bozza else 8):
                o, a = caso.uniform(-0.66, 0.66), caso.random()
                r = caso.uniform(0.15, 0.30)
                pt.sasso(caso, x + ux * o + caso.uniform(-0.2, 0.2), y + uy * o, z + max(0.05, (0.70 - 0.95 * abs(o)) * (0.45 + 0.75 * a)), r, caso.choice((S1, S1, S2)))
            s += 0.30


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    pietre_in_fuori()
    spigoli()
    prato()
    attorno(bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.62, ",".join((MU, IN, RT, BU, VF, SE, RS))
    ob["lod1_fermi"] = ",".join((ER, PA, RO, CN, CS))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture():
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    img = scultura.pietre_texture(p_, 1568, {IN: rumore(0.11, 0.015, 256), CN: rumore(0.10, 0.02), CS: rumore(0.13, 0.03), ER: rumore(0.20, 0.08, 256), PA: rumore(0.09, 0.02, 256), RO: rumore(0.22, 0.10, 256), BU: rumore(0.2, 0.0), S1: rumore(0.12, 0.05),
                                             S2: rumore(0.13, 0.05), S3: rumore(0.14, 0.05), VI: rumore(0.20, 0.05), VF: rumore(0.18, 0.0), SE: rumore(0.08, 0.0), RS: rumore(0.10, 0.0)})
    img[MU] = pt.texture(MU, 256, 13, 8, 11, 0.70, 0.10)
    img[RT] = pt.texture(RT, 256, 8, 6, 12, 0.56, 0.13, 1.2)
    return img


if __name__ == "__main__":
    main()
