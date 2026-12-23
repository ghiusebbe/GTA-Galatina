"""
Quattro Colonne di Santa Maria al Bagno (santamaria_quattro_colonne): la Torre del Fiume di Galatena, di cui restano i quattro bastioni d'angolo,
il basamento, il monticello di macerie in mezzo, la terrazza con la rotonda ad archi, la scala e il cancello.

    blender -b Modelli/santamaria_quattro_colonne.blend --python Modelli/santamaria_quattro_colonne.py [-- bozza]

x = est, y = nord, z = 0 a terra; l'origine è il centro delle quattro torri. Ogni torre si scrive nel suo sistema (u = in fuori dal centro,
v = di lato, in senso antiorario): N, O, S, E sono la stessa pianta girata di 90 gradi.
Fonti, misure e cose stimate: Tools/sorgenti/santamaria_quattro_colonne/.

Dalla scala a sud-ovest si sale sulla terrazza (3,45 m) e si gira fra le torri attorno al monticello.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura

ID = "santamaria_quattro_colonne"
FU, SC, PA, RI, RU, MA, TE, CO, BU, PV, IN, BI, MT, SG, LE, FE, VE, SE, PM = ("col_" + n for n in (
    "fusto", "scarpa", "parapetto", "rilievi", "rottura", "macerie", "terra", "conci", "buio", "lastre", "intonaco", "bianco", "mattoni", "scalini",
    "legno", "ferro", "foglie", "secco", "nicchia"))
kit.COLORS.update({
    FU: (0.75, 0.62, 0.45), SC: (0.62, 0.53, 0.42), PA: (0.57, 0.48, 0.37), RI: (0.71, 0.58, 0.41), RU: (0.66, 0.49, 0.35), MA: (0.71, 0.58, 0.44),
    TE: (0.50, 0.42, 0.29), CO: (0.69, 0.57, 0.40), BU: (0.12, 0.085, 0.06), PV: (0.77, 0.70, 0.58), IN: (0.86, 0.79, 0.66), BI: (0.91, 0.90, 0.87),
    MT: (0.77, 0.67, 0.54), SG: (0.79, 0.73, 0.62), LE: (0.55, 0.56, 0.57), FE: (0.15, 0.15, 0.15), VE: (0.42, 0.48, 0.28), SE: (0.60, 0.53, 0.33),
    PM: (0.72, 0.60, 0.45)})
kit.TILE.update({FU: 4.32, SC: 4.32, PA: 4.32, RI: 2.0, RU: 3.0, MA: 2.4, TE: 5.0, CO: 4.0, BU: 1.0, PV: 5.0, IN: 5.0, BI: 5.0, MT: 1.6, SG: 3.0, LE: 1.3,
                 FE: 1.0, VE: 1.2, SE: 1.2, PM: 2.4})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (FU, SC, PA, RU, MA, TE, CO, BU, PV, VE, SE, PM)          # fogli: il verso lo decide la ricetta
LUNGO_FACCIA = (FU, SC, PA, RU, CO, PM)                                     # texture distesa lungo la faccia, che è di sbieco rispetto agli assi

# ---- misure (metri) ------------------------------------------------------------------------------------------------------
H1, H2, HB, HM, HT = 3.45, 8.45, 14.45, 15.25, 16.33              # cordone basso, secondo cordone, base e cima dei beccatelli, cima
UA, VA, UB, VB = 13.72, 1.11, 10.04, 3.53                           # spigoli del fronte stretto e della faccia larga, al secondo cordone
FIANCO = 2.05                                                       # fianco intero, prima della rottura
KF = 1.069                                                          # la scarpa sul fianco, rispetto alle facce
R2 = math.sqrt(0.5)
UR, VR = UB - FIANCO * R2, VB - FIANCO * R2                         # orlo della rottura
FO = -1.2                                                           # quanto scendono i muri sotto terra
ZP = H1                                                             # piano della terrazza
N, O, S, E = 0, 1, 2, 3
TONDA = (-13.9, -14.2, 3.8)                                         # rotonda: centro e raggio


def scarpa(z):
    """quanto il muro esce rispetto alla quota del secondo cordone."""
    if z >= H2:
        return -0.02 * (z - H2) / (HB - H2)
    if z >= H1:
        return 0.05 + 0.60 * (H2 - z) / (H2 - H1)
    return 0.68 + 0.27 * (H1 - z) / H1


def pianta(o):
    """contorno della torre spostato in fuori di o: B' B b a A A' (A' e B' = orlo della rottura)."""
    n = (VB - VA, UA - UB)
    k = math.hypot(*n)
    n = (n[0] / k, n[1] / k)
    c = n[0] * UA + n[1] * VA + o
    a = (UA + o, (c - n[0] * (UA + o)) / n[1])
    f = (-R2, R2)
    cf = f[0] * UB + f[1] * VB + KF * o
    det = n[0] * f[1] - n[1] * f[0]
    A = ((c * f[1] - n[1] * cf) / det, (n[0] * cf - c * f[0]) / det)
    F = (UR + f[0] * KF * o, VR + f[1] * KF * o)
    m = lambda p: (p[0], -p[1])
    return [m(F), m(A), m(a), a, A, F]


def mondo(k, u, v, z=0.0):
    """dalle coordinate della torre k a quelle del modello."""
    c, s = ((0, 1), (-1, 0), (0, -1), (1, 0))[k]
    return (u * c - v * s, u * s + v * c, z)


def verso(v, f, r):
    """gira le facce perché guardino dalla parte di r (vettore, oppure funzione del centro della faccia)."""
    out = []
    for q in f:
        nx = ny = nz = 0.0
        for i in range(len(q)):
            a, b = v[q[i]], v[q[(i + 1) % len(q)]]
            nx += (a[1] - b[1]) * (a[2] + b[2])
            ny += (a[2] - b[2]) * (a[0] + b[0])
            nz += (a[0] - b[0]) * (a[1] + b[1])
        d = r(tuple(sum(v[i][k] for i in q) / len(q) for k in range(3))) if callable(r) else r
        out.append(list(q) if nx * d[0] + ny * d[1] + nz * d[2] >= 0 else list(q)[::-1])
    return out


def metti(mat, v, f, r):
    kit.add(mat, v, verso(v, f, r))


def urta(v, f):
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def tronco(poli0, z0, poli1, z1):
    """prisma o tronco di piramide solo per le collisioni."""
    n = len(poli0)
    v = [(*p, z0) for p in poli0] + [(*p, z1) for p in poli1]
    urta(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))])


def rete(mat, righe, r, salta=None):
    """superficie da righe di punti (tutte lunghe uguale)."""
    m = len(righe[0])
    v = [p for q in righe for p in q]
    f = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(righe) - 1) for j in range(m - 1) if not (salta and salta(i, j))]
    metti(mat, v, f, r)


def piano(p, q):
    """piano di lavoro sulla faccia che va da p a q (in pianta); fuori = a destra andando da p a q. Rende la lunghezza."""
    ln = math.dist(p, q)
    tx, ty = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln
    kit.frame[:] = [p[0], p[1], tx, ty, ty, -tx]
    return ln


def lato(k, i, o=0.0):
    """piano di lavoro sul lato i (0 = fianco B, 1 = faccia B, 2 = fronte, 3 = faccia A, 4 = fianco A) della torre k."""
    p = pianta(o)
    return piano(mondo(k, *p[i])[:2], mondo(k, *p[i + 1])[:2])


# ---- torri ---------------------------------------------------------------------------------------------------------------
# v0, v1, z0, z1 della nicchia grande e di quella murata sopra, sporgenza della rottura, altezza della cima rotta, resti del parapetto
TORRI = {N: dict(grande=(-1.45, 0.45), sopra=(-1.2, 0.3), esce=0.45, cima=14.5, finestra=True, fessura=0, seme=11),
         O: dict(grande=(-0.75, 1.15), sopra=(-0.5, 1.0), esce=0.80, cima=14.0, finestra=False, fessura=0, seme=23),
         S: dict(grande=(-0.35, 1.65), sopra=(-0.05, 1.45), esce=0.25, cima=15.35, finestra=False, fessura=-1, seme=37),
         E: dict(grande=(-1.2, 0.7), sopra=(-0.9, 0.6), esce=0.42, cima=14.2, finestra=False, fessura=1, seme=5)}
MENSOLA = [(0, 0), (0.09, 0.03), (0.19, 0.12), (0.235, 0.25), (0.21, 0.36), (0.26, 0.41), (0.38, 0.45), (0.475, 0.56), (0.50, 0.70), (0.47, 0.80), (0, 0.80)]


def mensola(x, largo=0.23, k=1.0):
    kit.wedge(RI, x - largo / 2, x + largo / 2, [(d * k, HB + z) for d, z in MENSOLA])


def foro(mat, x, z0, w, h, d=0.0, fondo=0.45, ark=False):
    """finestrella: vano scuro incassato, da mettere in un buco del muro."""
    x0, x1, z1 = x - w / 2, x + w / 2, z0 + h
    P = kit.P
    q = [P(x0, z0, d), P(x1, z0, d), P(x1, z1, d), P(x0, z1, d)]
    r = [P(x0, z0, d - fondo), P(x1, z0, d - fondo), P(x1, z1, d - fondo), P(x0, z1, d - fondo)]
    n = kit.frame[4:6]
    metti(BU, r, [[0, 1, 2, 3]], (n[0], n[1], 0))
    c = P((x0 + x1) / 2, (z0 + z1) / 2, d - fondo / 2)
    metti(mat, q + r, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], lambda m: tuple(c[i] - m[i] for i in range(3)))


def faccia_bucata(mat, ln, z0, z1, buchi, obliquo):
    """faccia piana larga ln con buchi rettangolari (x0, x1, z0, z1); obliquo(z) = (rientro a sinistra, rientro a destra, sporgenza)."""
    xs = sorted({0.0, 1.0} | {b[i] / ln for b in buchi for i in (0, 1)})
    zs = sorted({z0, z1} | {b[i] for b in buchi for i in (2, 3)})
    v, f = [], []
    for z in zs:
        a, b, d = obliquo(z)
        v += [kit.P(a + (ln - a - b) * t if t in (0.0, 1.0) else t * ln, z, d) for t in xs]
    m = len(xs)
    for i in range(len(zs) - 1):
        for j in range(m - 1):
            cx, cz = (xs[j] + xs[j + 1]) / 2 * ln, (zs[i] + zs[i + 1]) / 2
            if not any(b[0] < cx < b[1] and b[2] < cz < b[3] for b in buchi):
                f.append([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j])
    n = kit.frame[4:6]
    metti(mat, v, f, (n[0], n[1], 0))


def torre(k):
    t = TORRI[k]
    rng = random.Random(t["seme"])
    cu, cv = mondo(k, 11.0, 0)[:2]
    fuori = lambda c: (c[0] - cu, c[1] - cv, 0)
    dentro_ = tuple(-a for a in mondo(k, 1, 0)[:2]) + (0,)

    # facce intere: scarpa in due tempi, fusto dritto coi buchi delle finestre
    for z0, z1, mat in ((FO, H1, SC), (H1, H2, SC)):
        p0, p1 = pianta(scarpa(z0) if z0 < H1 else scarpa(H1 + 1e-6)), pianta(scarpa(z1 - 1e-6) if z1 == H1 else scarpa(z1 - 1e-6))
        if z0 < H1:
            p1 = pianta(0.68)
        for i in (1, 2, 3):
            metti(mat, [mondo(k, *p0[i], z0), mondo(k, *p0[i + 1], z0), mondo(k, *p1[i + 1], z1), mondo(k, *p1[i], z1)], [[0, 1, 2, 3]], fuori)
    for i in (1, 2, 3):
        ln = lato(k, i, 0.03)
        buchi = []
        if i == 2 and t["finestra"]:
            buchi = [(ln / 2 - 0.55, ln / 2 - 0.11, 12.9, 13.52)]
        if t["fessura"] and i == 2 + t["fessura"]:
            x = 3.05 if t["fessura"] > 0 else ln - 3.05
            buchi = [(x - 0.17, x + 0.17, 8.66, 9.58)]
        faccia_bucata(FU, ln, H2 - 0.02, HM, buchi, lambda z: (0, 0, 0))
        for b in buchi:
            foro(FU, (b[0] + b[1]) / 2, b[2], b[1] - b[0], b[3] - b[2], fondo=0.45 if i == 2 else 0.28)
            if b[1] - b[0] < 0.35:                             # sfiatatoio a punta sopra la feritoia
                x = (b[0] + b[1]) / 2 - 0.02
                kit.prism(BU, [(x - 0.12, 9.80), (x + 0.12, 9.80), (x + 0.02, 9.93)], -0.1, 0.012)
            else:                                              # architrave consumato sopra la finestra
                kit.box(BU, b[0] - 0.12, b[1] + 0.16, b[3] + 0.13, b[3] + 0.165, -0.1, 0.008)

    # fianchi con l'orlo rotto e testa del paramento, un filare alla volta; dietro, il nucleo di pietrame
    righe = [FO, 0.0] + [0.43 * i for i in range(1, 38)]
    while righe[-1] > HM - 0.1:
        righe.pop()
    righe.append(HM)
    orli = {}
    for s in (-1, 1):
        sotto = 0.0
        orlo = []
        for i, z in enumerate(righe):
            sotto = max(-0.32, min(0.42, sotto + rng.uniform(-0.22, 0.22)))
            taglio = sotto if z > ZP - 0.2 else -0.25                                  # in basso prosegue nel basamento
            if z > t["cima"] - 0.3:
                taglio += 0.30 * (z - t["cima"] + 0.3)
            F = pianta(scarpa(z) if z < H2 else 0.03)[5]
            orlo.append((F[0] + taglio * R2, s * (F[1] + taglio * R2)))
        orli[s] = orlo
        for i in range(len(righe) - 1):
            z0, z1 = righe[i], righe[i + 1]
            mat = SC if z1 <= H2 + 0.1 else FU
            if z0 > HB + 0.05:
                mat = FU
            A0 = pianta(scarpa(z0) if z0 < H2 else 0.03)[4]
            A1 = pianta(scarpa(z1) if z1 < H2 else 0.03)[4]
            q0 = orlo[i]                                      # il concio ha l'orlo dritto: il passo si vede fra un filare e l'altro
            o0, o1 = scarpa(z0) if z0 < H2 else 0.03, scarpa(z1) if z1 < H2 else 0.03
            dq = KF * (o1 - o0)
            q1 = (q0[0] - R2 * dq, q0[1] + s * R2 * dq)
            v = [mondo(k, A0[0], s * A0[1], z0), mondo(k, *q0, z0), mondo(k, *q1, z1), mondo(k, A1[0], s * A1[1], z1)]
            nf = mondo(k, -R2, s * R2)
            metti(mat, v, [[0, 1, 2, 3]], nf)
            # spessore del paramento (testa dei conci), poi sotto e sopra dove il filare vicino rientra
            sp = 0.20
            i0, i1 = (q0[0] + sp * R2, q0[1] - s * sp * R2), (q1[0] + sp * R2, q1[1] - s * sp * R2)
            metti(CO, [mondo(k, *q0, z0), mondo(k, *i0, z0), mondo(k, *i1, z1), mondo(k, *q1, z1)], [[0, 1, 2, 3]], mondo(k, -R2, -s * R2))
            c = [mondo(k, *q0, z0), mondo(k, *i0, z0), mondo(k, i0[0] + 0.75 * R2, i0[1] + s * 0.75 * R2, z0), mondo(k, q0[0] + 0.75 * R2, q0[1] + s * 0.75 * R2, z0)]
            metti(CO, c, [[0, 1, 2, 3]], (0, 0, -1))
            c = [mondo(k, *q1, z1), mondo(k, *i1, z1), mondo(k, i1[0] + 0.75 * R2, i1[1] + s * 0.75 * R2, z1), mondo(k, q1[0] + 0.75 * R2, q1[1] + s * 0.75 * R2, z1)]
            metti(CO, c, [[0, 1, 2, 3]], (0, 0, 1))

    # rottura: pietrame a vista, con la nicchia grande (resto di una stanza) e quella murata sopra
    g0, g1 = t["grande"]
    m0, m1 = t["sopra"]
    gz0, gz1, mz0, mz1 = 7.5, 11.1, 12.1, min(14.35, t["cima"] - 0.15)
    con_sopra = mz1 - mz0 > 1.9
    vs = sorted({g0, g1} | ({m0, m1} if con_sopra else set()) | {-1.9, 1.9})
    largo = []
    for a, b in zip(vs, vs[1:]):
        n = max(1, round((b - a) / 0.42))
        largo += [a + (b - a) * i / n for i in range(n)]
    largo.append(vs[-1])
    zs = sorted({ZP - 0.5, gz0, gz1} | ({mz0, mz1} if con_sopra else set()) | {HM + 0.02})
    alti = []
    for a, b in zip(zs, zs[1:]):
        n = max(1, round((b - a) / 0.42))
        alti += [a + (b - a) * i / n for i in range(n)]
    alti.append(zs[-1])

    def filo(z):
        """u della faccia rotta, media."""
        F = pianta(scarpa(z) if z < H2 else 0.03)[5]
        return F[0] + 0.10

    cimev = {}
    def cima(v):
        """quota della cima rotta sopra la posizione v."""
        q = round(v, 3)
        if q not in cimev:
            alto = 0.55 * (abs(v) / 1.9) ** 2 * (HM - t["cima"])
            cimev[q] = min(HM + 0.02, t["cima"] + alto + rng.uniform(-0.28, 0.22))
        return cimev[q]

    pu = {}
    for j, v in enumerate(largo):
        for i, z in enumerate(alti):
            pancia = t["esce"] * (1 - (abs(v) / 2.4) ** 3)
            u = filo(z) - pancia + rng.uniform(-0.26, 0.20)
            du, dv, dz = u, v + rng.uniform(-0.09, 0.09), z + rng.uniform(-0.11, 0.11)
            for on, a, b, c, d in ((True, g0, g1, gz0, gz1), (con_sopra, m0, m1, mz0, mz1)):
                if on and a - 1e-6 <= v <= b + 1e-6 and c - 1e-6 <= z <= d + 1e-6:
                    du, dv, dz = filo(9.0) - t["esce"] * 0.75, v, z
            if j in (0, len(largo) - 1):                          # si infila dietro la testa dei conci
                s = -1 if j == 0 else 1
                du, dv = filo(z) + 0.30, s * (2.02 + 0.6 * max(0.0, scarpa(z)))
            pu[i, j] = [du, dv, min(dz, cima(v)) if i < len(alti) - 1 else cima(v)]
    # pietre che escono dalla rottura e sotto la cima
    vuoto = lambda i, j: (g0 - 1e-6 < (largo[j] + largo[j + 1]) / 2 < g1 and gz0 < (alti[i] + alti[i + 1]) / 2 < gz1) or \
        (con_sopra and m0 < (largo[j] + largo[j + 1]) / 2 < m1 and mz0 < (alti[i] + alti[i + 1]) / 2 < mz1)
    for g, w in ((dentro_, 0), (tuple(-a for a in dentro_), 0.012)):              # anche il rovescio: le pietre più storte si vedono da dietro e in Unity sarebbero buchi
        rete(RU, [[mondo(k, pu[i, j][0] + w, *pu[i, j][1:]) for j in range(len(largo))] for i in range(len(alti))], g, vuoto)   # staccato, se no nel LOD1 i due strati si saldano e spariscono
    for s in (-1, 1):                                             # il nucleo prosegue dietro i fianchi: fra i conci si vede pietra, non il cielo
        righe_ = []
        for i, z in enumerate(alti):
            F = pianta(scarpa(z) if z < H2 else 0.03)[5]
            e = pu[i, 0 if s < 0 else len(largo) - 1]
            righe_.append([mondo(k, *e), mondo(k, F[0] + 1.05 * R2 + 0.16 * R2, s * (F[1] + 1.05 * R2 - 0.16 * R2), e[2])])
        rete(RU, righe_, mondo(k, -R2, s * R2))
    uc = filo(9.0) - t["esce"] * 0.75
    o = mondo(k, uc, 0)
    ux = mondo(k, 0, -1)                                         # guardando la rottura dal centro, x va verso -v
    kit.frame[:] = [o[0], o[1], ux[0], ux[1], dentro_[0], dentro_[1]]
    for a, b, c, d, fondo, mat in ((g0, g1, gz0, gz1, 1.7, BU),) + (((m0, m1, mz0, mz1, 0.22, PM),) if con_sopra else ()):
        x0, x1 = -b, -a
        xc, r = (x0 + x1) / 2, (x1 - x0) / 2 - 0.08
        zi = d - r - 0.08
        arco = [(xc - r, c)] + [(x, z) for x, z in kit.arc_pts(xc, zi, r, r, math.pi, 0, 12)] + [(xc + r, c)]
        bordo = [(x0, c)] + [(xc - (xc - x0) * min(1, abs(math.cos(w)) * 1.42) * (1 if math.cos(w) < 0 else -1), zi + (d - zi) * min(1, math.sin(w) * 1.42))
                             for w in [math.pi * (1 - i / 12) for i in range(13)]] + [(x1, c)]
        m = len(arco)
        v = [kit.P(x, z, 0) for x, z in bordo] + [kit.P(x, z, 0) for x, z in arco] + [kit.P(x, z, -fondo) for x, z in arco]
        metti(RU if mat == BU else PM, v, [[i, i + 1, m + i + 1, m + i] for i in range(m - 1)], dentro_)
        ce = kit.P(xc, (c + d) / 2, -fondo / 2)
        ombra = CO if mat == BU else PM
        metti(ombra, v, [[m + i, m + i + 1, 2 * m + i + 1, 2 * m + i] for i in range(m - 1)] + [[m, 2 * m - 1, 3 * m - 1, 2 * m]], lambda q: tuple(ce[i] - q[i] for i in range(3)))
        metti(mat, v, [list(range(2 * m, 3 * m))], dentro_)
        if mat == BU:                                            # ghiera di conci attorno alla nicchia
            for i in range(9):
                w0, w1 = math.pi * i / 9 + 0.02, math.pi * (i + 1) / 9 - 0.02
                if rng.random() < 0.8:
                    kit.prism(RI, [(xc + math.cos(w) * q, zi + math.sin(w) * q) for w, q in ((w0, r), (w0, r + 0.24), (w1, r + 0.24), (w1, r))], -0.2, 0.05 + rng.uniform(0, 0.08))
    sassi(k, rng, uc, t, (g0, g1, gz0, gz1), (m0, m1, mz0, mz1) if con_sopra else None)

    # cordoni
    for z, off in ((H1, 0.66), (H2, 0.03)):
        p = pianta(off)
        pl = [mondo(k, *q)[:2] for q in p]
        kit.frame[:] = [0, 0, 1, 0, 0, -1]
        r = 0.135
        scultura.corsa(RI, [(x, -y) for x, y in pl], [(math.cos(a) * r * 1.15 + 0.03, z + math.sin(a) * r) for a in [math.radians(-90 + 30 * i) for i in range(7)]], dietro=-0.12)

    # coronamento: beccatelli, caditoie, modanatura, parapetto e tetto
    p0, p1 = pianta(0.0), pianta(0.46)
    for i in range(5):
        ln = lato(k, i)
        if i == 2:
            xs = [ln / 2 + q * 0.55 for q in (-1, 0, 1)]
        elif i in (1, 3):
            n = 7
            xs = [ln * (q + 0.62) / (n + 0.24) for q in range(n)]
        else:
            xs = [ln - 1.0] if i == 0 else [1.0]
        for x in xs:
            mensola(x)
    for i, (a, b) in ((1, (0, 1)), (2, (1, 2)), (3, (2, 3)), (4, (3, 4))):   # mensole in diagonale agli spigoli
        q = p0[i]
        w = p1[i]
        d = (w[0] - q[0], w[1] - q[1])
        l = math.hypot(*d)
        t0 = (-d[1] / l, d[0] / l)
        P0, P1 = mondo(k, q[0] - d[0] / l * 0.06 - t0[0], q[1] - d[1] / l * 0.06 - t0[1])[:2], mondo(k, q[0] - d[0] / l * 0.06 + t0[0], q[1] - d[1] / l * 0.06 + t0[1])[:2]
        piano(P0, P1)
        mensola(1.0, 0.26, (l + 0.09) / 0.50)
    corto = 1.12                                                 # quanto resta del coronamento sui fianchi
    def taglio(p, c=corto):
        """contorno del coronamento: sui fianchi si ferma dopo c metri."""
        a, f = p[4], p[5]
        l = math.dist(a, f)
        e = (a[0] + (f[0] - a[0]) * c / l, a[1] + (f[1] - a[1]) * c / l)
        return [(e[0], -e[1])] + p[1:5] + [e]
    giri = [([mondo(k, *q)[:2] for q in taglio(pianta(o_), corto + d_)]) for o_, d_ in ((0.0, 0), (0.44, 0), (0.60, 0.02), (0.60, 0.02), (0.47, 0), (0.46, -0.05), (0.02, -0.05), (0.02, -0.05))]
    alt = [HM, HM, HM, HM + 0.15, HM + 0.21, HT, HT, 15.72]
    irr = [rng.uniform(-0.05, 0.05) for _ in range(6)]
    irr[0], irr[5] = -0.35 * rng.random(), -0.35 * rng.random()
    v = [(*q, z + (irr[j] if i in (5, 6) else 0)) for i, (g, z) in enumerate(zip(giri, alt)) for j, q in enumerate(g)]
    metti(BU, v, [[j, j + 1, 7 + j, 6 + j] for j in range(5)], (0, 0, -1))
    metti(RI2, v, [[6 + j, 7 + j, 13 + j, 12 + j] for j in range(5)], (0, 0, -1))
    for g, m, d in ((12, RI2, fuori), (18, RI2, (0, 0, 1)), (24, PA, fuori), (30, PA, (0, 0, 1)), (36, PA, lambda c: (cu - c[0], cv - c[1], 0))):
        metti(m, v, [[g + j, g + 1 + j, g + 7 + j, g + 6 + j] for j in range(5)], d)
    for j, s in ((0, -1), (5, 1)):                                # testate rotte del parapetto
        metti(RU, v, [[6 * q + j for q in range(8)]], mondo(k, -R2, -s * R2))
        for q, h in ((0.16, 0.62), (0.42, 0.34), (0.60, 0.16)):       # conci rimasti, sempre più bassi
            e = taglio(pianta(0.24), corto)[j]
            c = mondo(k, e[0] - q * R2, e[1] - s * q * R2)
            masso(PA, c[0], c[1], HM - 0.03, 0.19, h + rng.uniform(-0.08, 0.10), rng, 0.17)
    if t["finestra"]:                                             # buco di trave nel parapetto
        ln = lato(k, 2, 0.46)
        kit.box(BU, ln / 2 - 0.86, ln / 2 - 0.62, 15.52, 15.63, -0.2, 0.01)
    # tetto: dal parapetto scende verso l'orlo rotto
    alto = [mondo(k, *q, 15.72) for q in taglio(pianta(0.02), corto - 0.05)]
    n = len(largo)
    riga = []
    lung = [0]
    for a, b in zip(alto, alto[1:]):
        lung.append(lung[-1] + math.dist(a, b))
    for j in range(n):
        d = lung[-1] * j / (n - 1)
        i = max(i for i in range(6) if lung[i] <= d + 1e-9)
        i = min(i, 4)
        w = (d - lung[i]) / (lung[i + 1] - lung[i])
        riga.append(tuple(alto[i][q] + (alto[i + 1][q] - alto[i][q]) * w for q in range(3)))
    orlo_ = [mondo(k, *pu[len(alti) - 1, j]) for j in range(n)]
    mezzo = []
    for j, (a, b) in enumerate(zip(riga, orlo_)):
        c = [a[q] * 0.45 + b[q] * 0.55 for q in range(3)]
        c[2] = min(15.72, b[2] + 0.75) + rng.uniform(-0.12, 0.10)
        mezzo.append(tuple(c))
    rete(PA, [riga, mezzo], (0, 0, 1))
    rete(RU, [mezzo, orlo_], (0, 0, 1))
    for s, j in ((-1, 0), (1, n - 1)):                            # chiude fra cima dei fianchi e tetto
        F = orli[s][-1]
        a = mondo(k, *pianta(0.03)[1 if s < 0 else 4], HM)
        metti(RU, [a, mondo(k, *F, HM), orlo_[j], mezzo[j], riga[j]], [[0, 1, 2], [0, 2, 3], [0, 3, 4]], (0, 0, 1))
    if k == S:                                                    # nella torre sud resta in piedi anche un pezzo di muro sopra la rottura
        for x, w, h in ((-1.6, 0.42, 0.62), (-1.05, 0.5, 0.40), (-0.35, 0.55, 0.30), (0.35, 0.6, 0.55), (1.0, 0.4, 0.35), (1.6, 0.5, 0.75)):
            c = mondo(k, uc + 0.35, x)
            masso(PA, c[0], c[1], 15.1, w / 2, h + 0.3, rng, 0.25)

    # collisioni: fusto a tre tronconi
    f = lambda p: [mondo(k, *q)[:2] for q in p]
    tronco(f(pianta(0.95)), -0.5, f(pianta(0.68)), H1)
    tronco(f(pianta(0.65)), H1, f(pianta(0.05)), H2)
    tronco(f(pianta(0.03)), H2, f(pianta(0.03)), HM)


def masso(mat, x, y, z, r, h, rng, r2=None):
    """pietra squadrata male, appoggiata a z."""
    r2 = r2 or r * rng.uniform(0.6, 1.0)
    a = rng.uniform(0, math.pi)
    c, s = math.cos(a), math.sin(a)
    v = []
    for q, k in ((z, 1.0), (z + h, 0.82)):
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, py = dx * r * k * rng.uniform(0.8, 1.1), dy * r2 * k * rng.uniform(0.8, 1.1)
            v.append((x + px * c - py * s, y + px * s + py * c, q + rng.uniform(-0.15, 0.15) * h * (q > z)))
    metti(mat, v, [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[3, 2, 1, 0]], lambda m: (m[0] - x, m[1] - y, m[2] - z - h / 2))


def sassi(k, rng, uc, t, g, m):
    """pietre che sporgono dal pietrame della rottura."""
    for _ in range(64):
        v, z = rng.uniform(-1.6, 1.6), rng.uniform(ZP + 0.6, t["cima"] - 0.3)
        if any(q and q[0] - 0.25 < v < q[1] + 0.25 and q[2] - 0.25 < z < q[3] + 0.3 for q in (g, m)):
            continue
        F = pianta(scarpa(z) if z < H2 else 0.03)[5]
        u = F[0] + 0.10 - t["esce"] * (1 - (abs(v) / 2.4) ** 3)
        c = mondo(k, u + 0.05, v)
        masso(rng.choice((RU, RU, MA)), c[0], c[1], z, rng.uniform(0.13, 0.27), rng.uniform(0.13, 0.24), rng)


# ---- basamento, monticello, terrazza ---------------------------------------------------------------------------------------
CORT = 7.54                                                        # filo del basamento fra una torre e l'altra (dal centro)
SPIGOLI = {k: [mondo(k, *q)[:2] for q in pianta(0.68)] for k in range(4)}
SUDEST = [(10.6, -3.2), (14.3, -6.5), (16.8, -8.7), (17.7, -7.6), (18.2, -8.1), (21.8, -4.2), (23.2, -5.6), (15.9, -12.8), (16.6, -13.4), (14.6, -15.6), (8.6, -22.0),
          (3.4, -17.6), (2.2, -14.9)]
SCALA_SU = ((-9.3, -13.7), (-6.3, -12.9))
SCALA_GIU = ((-10.2, -20.5), (-1.2, -19.6))


A0, A1 = math.radians(150), math.radians(375)                      # arco libero della rotonda (il resto è attaccato alla terrazza)


def rotonda():
    """la rotonda è un poligono: pilastro, arco, pilastro... Punti in senso antiorario."""
    pesi = [0.7] + [1.4, 0.7] * 7
    x, y, r = TONDA
    out, a = [], A0
    for w in [0] + pesi:
        a += (A1 - A0) * w / sum(pesi)
        out.append((x + r * math.cos(a), y + r * math.sin(a)))
    return out


def bordo_terrazza():
    """contorno del piano a 3,45 m (antiorario), torri comprese."""
    n, o, s, e = (SPIGOLI[k] for k in (N, O, S, E))
    est = [e[5], n[0]]                                             # cortina nord-est (E lato A, N lato B)
    ovest = [n[5], o[0]]
    return est + [(0, 9.9)] + ovest + [(-9.9, 0), o[4], (-13.4, -4.4), (-16.9, -7.6)] + rotonda() + list(SCALA_SU) + [s[1], (0, -9.9)] + \
        [SUDEST[-1]] + SUDEST[:-1][::-1] + [e[1], (9.9, 0)]


def altezza(x, y):
    """monticello in mezzo e macerie ai piedi delle torri: metri sopra la terrazza."""
    d = max(abs(x + 0.1) / 5.6, abs(y - 1.9) / 4.6, (abs(x + 0.1) + abs(y - 1.9)) / 7.4)
    h = 1.05 * max(0.0, min(1.0, (1 - d) * 3.2)) + 0.35 * max(0.0, 1 - d)
    for k, a, largo in ((N, 1.7, 2.6), (O, 1.7, 2.6), (S, 2.0, 2.9), (E, 1.7, 2.6)):
        c, s = ((0, 1), (-1, 0), (0, -1), (1, 0))[k]
        u, v = x * c + y * s, -x * s + y * c
        if 0 < u < 9.3:
            h = max(h, a * max(0.0, 1 - max(0.0, 8.7 - u) / largo) - 0.45 * max(0.0, abs(v) - 1.5))
    return h


def dentro(p, poli):
    c = False
    for (x0, y0), (x1, y1) in zip(poli, poli[1:] + poli[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def taglia(bordo, punti=()):
    """triangoli del poligono bordo; punti = altri vertici interni."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    n = len(bordo)
    v, _, f, _, _, _ = delaunay_2d_cdt([Vector(p) for p in list(bordo) + list(punti)], [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-5)
    v = [tuple(p) for p in v]
    return v, [list(t) for t in f if dentro((sum(v[i][0] for i in t) / 3, sum(v[i][1] for i in t) / 3), bordo)]


def parete(p, q, z1, mat, spesso=0.4, z0=None, sotto=0.0):
    """muro pieno sotto un bordo della terrazza."""
    ln = piano(p, q)
    kit.box(mat, -sotto, ln + sotto, FO if z0 is None else z0, z1, -spesso, 0)
    return ln


def parapetto(p, q, alto=0.92, spesso=0.24, urto=True, cima=True):
    ln = piano(p, q)
    kit.box(IN, 0, ln, ZP - 0.02, ZP + alto - 0.08, -spesso, 0)
    kit.box(SG, -0.03, ln + 0.03, ZP + alto - 0.08, ZP + alto, -spesso - 0.05, 0.05)
    if urto:
        a, b = kit.P(0, 0, -spesso), kit.P(ln, 0, -spesso)
        c, d = kit.P(ln, 0, 0), kit.P(0, 0, 0)
        r = [e[:2] for e in (a, b, c, d)]
        tronco(r, ZP - 0.1, r, ZP + alto)


def cortina(p, q, rng):
    """basamento antico fra due torri: conci, un poco a scarpa, con la cima rotta."""
    ln = piano(p, q)
    n = 9
    xs = [ln * i / n for i in range(n + 1)]
    cime = [ZP + rng.uniform(-0.10, 0.22) for _ in xs]
    cime[0] = cime[-1] = ZP + 0.1
    nn = (*kit.frame[4:6], 0)
    rete(SC, [[kit.P(x, z, d) for x in xs] for z, d in ((-0.6, 0.30), (H1 - 0.25, 0.02))] + [[kit.P(x, z, 0.0) for x, z in zip(xs, cime)]], nn)
    rete(CO, [[kit.P(x, z, 0.0) for x, z in zip(xs, cime)], [kit.P(x, z - 0.03, -0.55) for x, z in zip(xs, cime)]], (0, 0, 1))
    rete(CO, [[kit.P(x, z - 0.03, -0.55) for x, z in zip(xs, cime)], [kit.P(x, ZP - 0.1, -0.6) for x in xs]], tuple(-a for a in nn))
    for _ in range(9):
        x = rng.uniform(0.3, ln - 0.3)
        c = kit.P(x, 0, rng.uniform(-0.5, -0.15))
        masso(CO, c[0], c[1], ZP, rng.uniform(0.16, 0.30), rng.uniform(0.18, 0.42), rng)


def arcata(ln, r, zs, fondo, mat=IN, cima=ZP - 0.02):
    """tratto di muro largo ln con un arco aperto in mezzo; dietro il buio (portico) o un portone."""
    x = ln / 2
    kit.box(mat, 0, x - r, FO, zs, -0.4, 0)
    kit.box(mat, x + r, ln, FO, zs, -0.4, 0)
    scultura.arco_muro(mat, x, zs, r, 0, ln, cima, -0.4, 0, 12)
    kit.arch_band(SG, x, zs, r, r, 0.13, -0.05, 0.035, 12)
    n = kit.frame[4:6]
    if fondo == "portico":
        metti(BU, [kit.P(0, FO, -1.3), kit.P(ln, FO, -1.3), kit.P(ln, cima, -1.3), kit.P(0, cima, -1.3)], [[0, 1, 2, 3]], (n[0], n[1], 0))
    else:
        kit.box(LE, x - r - 0.05, x + r + 0.05, -0.1, zs + r + 0.05, -0.36, -0.28)
        for i in range(-2, 3):
            kit.box(MT if i == 0 else LE, x + i * r * 0.42 - 0.025, x + i * r * 0.42 + 0.025, 0, zs + r * math.sqrt(1 - (i * 0.42) ** 2) - 0.02, -0.3, -0.255)
        kit.box(LE, x - r, x + r, zs - 0.06, zs + 0.06, -0.3, -0.24)
        kit.box(SG, x - r - 0.1, x + r + 0.1, FO, 0.05, -0.4, 0.12)


def occhio(x, z, r=0.17):
    scultura.tornito(SG, x, z, [(r, -0.03), (r, 0.05), (r + 0.09, 0.05), (r + 0.11, -0.03)], 14)
    kit.disc(FE, x, z, r + 0.01, -0.02, 0.012, 14)
    for a in (0.0, math.pi / 3, 2 * math.pi / 3):
        c, s = math.cos(a) * 0.014, math.sin(a) * 0.014
        kit.prism(SG, [(x - r * math.cos(a) - s, z - r * math.sin(a) + c), (x + r * math.cos(a) - s, z + r * math.sin(a) + c),
                       (x + r * math.cos(a) + s, z + r * math.sin(a) - c), (x - r * math.cos(a) + s, z - r * math.sin(a) - c)], 0.0, 0.03)


def scala(t, l):
    """bordo sinistro (l = 0) o destro (l = 1) della scala alla frazione t della discesa: a destra si apre a ventaglio."""
    a, b = SCALA_SU[l], SCALA_GIU[l]
    k = t if l == 0 else t ** 1.35
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * t)


def terrazza():
    rng = random.Random(44)
    bordo = bordo_terrazza()
    # piano: lastricato attorno, terra e pietrame dove il monticello è alto
    passo = 0.55
    punti = [(-9.5 + passo * i + rng.uniform(-0.1, 0.1), -9.5 + passo * j + rng.uniform(-0.1, 0.1)) for i in range(36) for j in range(36)]
    vicino_ = [(a * passo, b * passo) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    punti = [p for p in punti if any(altezza(p[0] + a, p[1] + b) > 0.0 for a, b in vicino_)]          # con un giro in piano attorno ai rialzi
    punti = [p for p in punti if dentro(p, bordo) and min(math.dist(p, q) for q in bordo) > 0.2 and abs(p[0]) + abs(p[1]) < 10.3]
    v2, f = taglia(bordo, punti)
    alt = {}
    for i, (x, y) in enumerate(v2):
        h = altezza(x, y) if i >= len(bordo) else 0
        alt[i] = ZP + (h + rng.uniform(-0.09, 0.09) * min(1, h * 2) if h > 0 else 0)
    v = [(x, y, alt[i]) for i, (x, y) in enumerate(v2)]
    dove = {PV: [], TE: [], MA: []}
    for t in f:
        x, y = sum(v2[i][0] for i in t) / 3, sum(v2[i][1] for i in t) / 3
        if max(alt[i] for i in t) < ZP + 0.02:
            dove[PV].append(t)
        else:
            vicino = max(abs(x), abs(y)) - 0.35 * min(abs(x), abs(y))
            dove[MA if vicino > 5.4 + rng.uniform(-0.5, 0.5) else TE].append(t)
    for m, g in dove.items():
        if g:
            metti(m, v, g, (0, 0, 1))
    # collisioni: lo stesso piano, coi rialzi a maglia larga
    larghi = [(-7.5 + 1.5 * i, -7.5 + 1.5 * j) for i in range(11) for j in range(11)]
    larghi = [p for p in larghi if dentro(p, bordo) and abs(p[0]) + abs(p[1]) < 10 and min(math.dist(p, q) for q in bordo) > 0.4]
    w2, g = taglia(bordo, larghi)
    urta([(x, y, ZP + altezza(x, y)) for x, y in w2], verso([(x, y, 0) for x, y in w2], g, (0, 0, 1)))
    n = len(bordo)
    urta([(*p, z) for z in (FO, ZP) for p in bordo], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    # cordolo di pietre attorno al monticello
    giro = [(-2.9, 6.55), (-5.75, 3.75), (-5.75, 0.05), (-2.95, -2.78), (2.75, -2.78), (5.55, 0.05), (5.55, 3.75), (2.7, 6.55)]
    for a, b in zip(giro, giro[1:]):
        if a and b:
            ln = piano(a, b)
            m = max(1, round(ln / 0.5))
            for i in range(m):
                kit.box(CO2, ln * i / m + 0.01, ln * (i + 1) / m - 0.01, ZP - 0.05, ZP + 0.2 + rng.uniform(-0.03, 0.05), -0.12, 0.12)
    # pietre sparse ai piedi delle torri
    for _ in range(150):
        k = rng.choice((N, O, S, S, E))
        u, w = rng.uniform(5.6, 8.6), rng.gauss(0, 1.1)
        x, y, _z = mondo(k, u, w)
        h = altezza(x, y)
        if h > 0.05 and abs(w) < 2.3:
            r = rng.uniform(0.10, 0.27)
            masso(rng.choice((MA, MA, RU)), x, y, ZP + h - 0.06, r, r * rng.uniform(0.7, 1.3), rng)
    # bordi antichi e bordi della terrazza
    cortina(SPIGOLI[E][5], SPIGOLI[N][0], rng)
    a, b = SPIGOLI[N][5], SPIGOLI[O][0]
    cortina(a, b, rng)
    ln = piano(a, b)
    ringhiera([kit.P(x, ZP, -0.75) for x in (0.0, ln)])
    giro = [(-12.6, -3.6), (-13.4, -4.4), (-16.9, -7.6)]
    tonda = rotonda()
    for p, q in zip(giro, giro[1:] + [tonda[0]]):
        parete(p, q, ZP - 0.01, IN)
        parapetto(p, q)
    for i, (p, q) in enumerate(zip(tonda, tonda[1:])):
        ln = piano(p, q)
        if i % 2:
            arcata(ln, ln / 2 - 0.02, 1.35, "portico", cima=ZP + 0.02)
        else:
            kit.box(IN, 0, ln, FO, ZP + 0.02, -0.4, 0)
            kit.box(SG, -0.05, ln + 0.05, 1.29, 1.38, -0.42, 0.05)
            kit.box(SG, -0.04, ln + 0.04, FO, 0.18, -0.42, 0.05)
            occhio(ln / 2, 2.72)
        m = 2 if i % 2 == 0 else 4
        for j in range(m):                                       # archetti pensili sotto il parapetto
            x = ln * (j + 0.5) / m
            kit.wedge(IN, x - 0.055, x + 0.055, [(0, 3.28), (0.10, 3.40), (0.12, 3.62), (0, 3.62)])
        kit.box(IN, -0.03, ln + 0.03, 3.60, 3.78, -0.3, 0.13)
        parapetto(p, q, 1.02, 0.22)
    a, b = tonda[-1], SCALA_SU[0]
    parete(a, b, ZP - 0.01, IN)
    parapetto(a, b)
    a, b = SCALA_SU[1], SPIGOLI[S][1]
    parete(a, b, ZP - 0.01, CO2)
    parapetto(a, (a[0] + (b[0] - a[0]) * 0.99, a[1] + (b[1] - a[1]) * 0.99))
    # lato di sud-est: muri intonacati coi portoni ad arco
    giro = [SUDEST[-1]] + SUDEST[:-1][::-1]
    for p, q in zip(giro, giro[1:]):
        ln = piano(p, q)
        if ln > 6 and p[1] < -12:
            m = 3 if ln > 8 else 2
            for i in range(m):
                a = tuple(p[k] + (q[k] - p[k]) * i / m for k in (0, 1))
                b = tuple(p[k] + (q[k] - p[k]) * (i + 1) / m for k in (0, 1))
                arcata(piano(a, b), 0.85, 1.55, "portone")
        else:
            parete(p, q, ZP - 0.01, IN)
        piano(p, q)
        kit.box(SG, -0.05, ln + 0.05, ZP - 0.16, ZP - 0.02, -0.3, 0.07)
        parapetto(p, q)


def ringhiera(punti, h=1.0, passo=0.14):
    for (xa, ya, z), (xb, yb, _) in zip(punti, punti[1:]):
        ln = math.dist((xa, ya), (xb, yb))
        piano((xa, ya), (xb, yb))
        kit.box(FE, 0, ln, z + h - 0.04, z + h, -0.02, 0.02)
        kit.box(FE, 0, ln, z + 0.08, z + 0.11, -0.012, 0.012)
        n = round(ln / passo)
        for i in range(n + 1):
            r = 0.02 if i % 10 == 0 else 0.008
            kit.box(FE, ln * i / n - r, ln * i / n + r, z - 0.05, z + h - 0.03, -r, r)
        r = [kit.P(x, 0, d)[:2] for x, d in ((0, -0.04), (ln, -0.04), (ln, 0.04), (0, 0.04))]
        tronco(r, z - 0.1, r, z + h)


GRADINI = 21


def scalinata(rng):
    alz = ZP / GRADINI
    for i in range(1, GRADINI + 5):                             # gli ultimi scendono sotto zero: in gioco il terreno cala verso il mare
        z = ZP - alz * i
        a0, a1, b0, b1 = scala((i - 1) / (GRADINI - 1), 0), scala((i - 1) / (GRADINI - 1), 1), scala(i / (GRADINI - 1), 0), scala(i / (GRADINI - 1), 1)
        metti(SG2, [(*a0, z), (*a1, z), (*b1, z), (*b0, z)], [[0, 1, 2, 3]], (0, 0, 1))
        metti(SG2, [(*b0, z - alz), (*b1, z - alz), (*b1, z), (*b0, z)], [[0, 1, 2, 3]], (0, -1, 0))
    metti(SG2, [(*SCALA_SU[0], ZP - alz), (*SCALA_SU[1], ZP - alz), (*SCALA_SU[1], ZP), (*SCALA_SU[0], ZP)], [[0, 1, 2, 3]], (0, -1, 0))
    t = [i / 4 for i in range(5)] + [1.25]
    v = [(*scala(q, l), ZP * (1 - q) + 0.02) for q in t for l in (0, 1)]
    urta(v, verso(v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(5)], (0, 0, 1)))
    # a sinistra balaustra piena che scende, a destra muretto di pietra a vista
    for l, mat, sp, su in ((0, IN, 0.26, 0.92), (1, CO2, 0.42, 0.55)):
        s = -1 if l == 0 else 1
        m = 8 if l else 1
        for i in range(m):
            t0, t1 = i / m, (i + 1) / m
            p, q = scala(t0, l), scala(t1, l)
            ln = piano(p, q)
            fuori = s * (1 if (kit.frame[4] > 0) == True else -1)
            d0, d1 = (0, sp) if fuori > 0 else (-sp, 0)
            z0, z1 = ZP * (1 - t0) + su, ZP * (1 - t1) + su
            if l:
                z0 = z1 = (z0 + z1) / 2 + rng.uniform(-0.06, 0.06)
            kit.prism(mat, [(-0.01, FO), (ln + 0.01, FO), (ln + 0.01, z1), (-0.01, z0)], d0, d1)
            if l == 0:
                kit.prism(SG, [(-0.02, z0), (ln, z1), (ln, z1 + 0.09), (-0.02, z0 + 0.09)], d0 - 0.05, d1 + 0.05)
            r = [kit.P(x, 0, d)[:2] for x, d in ((0, d0), (ln, d0), (ln, d1), (0, d1))]
            v = [(*r[0], FO), (*r[1], FO), (*r[2], FO), (*r[3], FO), (*r[0], z0), (*r[1], z1), (*r[2], z1), (*r[3], z0)]
            urta(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])
        x, y = scala(1, l)
        kit.set_origin(x + s * (0.12 if l == 0 else 0.2), y - 0.12)
        kit.box(mat, -0.3, 0.3, FO, 1.15 if l == 0 else 0.95, -0.3, 0.3)
        kit.box(SG, -0.35, 0.35, 1.15 if l == 0 else 0.95, 1.24 if l == 0 else 1.03, -0.35, 0.35)
        c = [(kit.frame[0] + a, kit.frame[1] + b) for a, b in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3))]
        tronco(c, FO, c, 1.2 if l == 0 else 1.0)
        kit.set_origin()


# ---- cancello ------------------------------------------------------------------------------------------------------------
CANC = ((-1.95, 14.55), (-7.0, 20.65))
GRADONI = [(0.0, 2.25), (0.55, 2.80), (1.45, 3.45), (2.70, 3.95), (4.85, 3.45), (6.10, 2.80), (6.75, 2.30), (7.75, None)]


def cancello():
    ln = piano(*CANC)
    sp = 0.42
    xa, r, zs = 3.45, 1.27, 1.45
    for (a, z), (b, _) in zip(GRADONI, GRADONI[1:]):
        b = min(b, ln)
        for x0, x1 in ((a, min(b, xa - r)), (max(a, xa + r), b)):
            if x1 - x0 > 0.01:
                kit.box(BI, x0, x1, -0.4, z, -sp, 0)
        x0, x1 = max(a, xa - r), min(b, xa + r)
        if x1 - x0 > 0.01:
            m = 12
            xs = sorted({x0, x1} | {xa - r * math.cos(math.pi * i / m) for i in range(m + 1) if x0 < xa - r * math.cos(math.pi * i / m) < x1})
            g = lambda x: zs + math.sqrt(max(0, r * r - (x - xa) ** 2))
            for p, q in zip(xs, xs[1:]):
                kit.prism(BI, [(p, g(p)), (q, g(q)), (q, z), (p, z)], -sp, 0)
        kit.box(MT, a - 0.04, b + 0.04, z, z + 0.09, -sp - 0.03, 0.03)
    for (a, z), (b, w) in zip(GRADONI, GRADONI[1:]):
        if w:
            lo, hi = min(z, w), max(z, w)
            kit.box(MT, b - (0.02 if w > z else 0.08), b + (0.08 if w > z else 0.02), lo + 0.09, hi, -sp - 0.02, 0.02)
    kit.box(MT, ln - 0.09, ln + 0.02, -0.4, 2.3, -sp - 0.02, 0.02)
    kit.box(MT, 0, xa - r - 0.12, -0.4, 0.16, -sp, 0.025)
    kit.box(MT, xa + r + 0.12, ln, -0.4, 0.16, -sp, 0.025)
    kit.arch_band(MT, xa, zs, r, r, 0.13, -sp - 0.015, 0.03, 16)
    for s in (-1, 1):
        kit.box(MT, *sorted((xa + s * r, xa + s * (r + 0.13))), -0.4, zs, -sp - 0.015, 0.03)
    for x in (0.95, 6.15):                                        # finestrelle con la grata
        w = 0.27
        kit.arch_band(MT, x, 1.62, w, 0.16, 0.09, -0.02, 0.03, 8)
        kit.box(MT, x - w - 0.09, x - w, 1.02, 1.62, -0.02, 0.03)
        kit.box(MT, x + w, x + w + 0.09, 1.02, 1.62, -0.02, 0.03)
        kit.box(MT, x - w - 0.13, x + w + 0.13, 0.93, 1.02, -0.02, 0.06)
        kit.prism(BU2, [(x - w, 1.02), (x + w, 1.02), (x + w, 1.62)] + [(x + w * math.cos(a), 1.62 + 0.16 * math.sin(a)) for a in (0.6, 1.2, 1.57, 1.94, 2.54)] + [(x - w, 1.62)], -0.02, 0.008)
        for i in (-1, 0, 1):
            kit.box(FE, x + i * 0.135 - 0.01, x + i * 0.135 + 0.01, 1.02, 1.74 - abs(i) * 0.05, 0.005, 0.03)
    # due battenti grigi aperti verso il giardino
    f = kit.frame[:]
    for s in (-1, 1):
        o = kit.P(xa + s * (r - 0.03), 0, -sp)
        a = math.radians(98) * -s
        c, q = math.cos(a), math.sin(a)
        ux, uy = f[2] * -s, f[3] * -s
        tx, ty = ux * c - uy * q * 1, ux * q + uy * c
        if tx * f[4] + ty * f[5] > 0:
            a = -a
            c, q = math.cos(a), math.sin(a)
            tx, ty = ux * c - uy * q, ux * q + uy * c
        kit.frame[:] = [o[0], o[1], tx, ty, ty, -tx]
        g = lambda x: zs + math.sqrt(max(0, r * r - (r - x) ** 2)) - 0.05
        xs = [0.0, 0.12, 0.3, 0.55, 0.85, 1.2]
        kit.prism(LE, [(0, 0.05), (1.2, 0.05)] + [(x, g(x)) for x in xs[::-1]], -0.025, 0.025)
        for d in (-0.045, 0.03):
            for x in (0.05, 0.62, 1.12):
                kit.box(LE, x, x + 0.05, 0.08, g(x) - 0.03, d, d + 0.015)
            for z in (0.08, 0.95, 1.05, 1.9):
                kit.box(LE, 0.05, 1.17, z, z + 0.05, d, d + 0.015)
        kit.frame[:] = f
    # collisioni: due pilastri e l'architrave
    for x0, x1, z0, z1 in ((0, xa - r, -0.4, 2.9), (xa + r, ln, -0.4, 2.9), (xa - r, xa + r, 2.72, 3.9)):
        q = [kit.P(x, 0, d)[:2] for x, d in ((x0, -sp), (x1, -sp), (x1, 0), (x0, 0))]
        tronco(q, z0, q, z1)


# ---- verde ---------------------------------------------------------------------------------------------------------------
def agave(x, y, z, r, rng):
    n = rng.randint(9, 12)
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        su = rng.uniform(0.45, 1.15)
        l = r * rng.uniform(0.8, 1.1)
        c, s = math.cos(a), math.sin(a)
        w = r * 0.13
        p = lambda t, k, h: (x + c * l * t * math.cos(su * (1 - 0.3 * t)) - s * w * k, y + s * l * t * math.cos(su * (1 - 0.3 * t)) + c * w * k, z + l * t * math.sin(su) * (1 - 0.18 * t) + h)
        v = [p(0.05, -0.8, 0), p(0.05, 0.8, 0), p(0.5, -1, 0.02), p(0.5, 1, 0.02), p(1.0, 0, 0), p(0.5, 0, -w * 0.7)]
        kit.add(VE, v, [[2, 3, 1, 0], [4, 3, 2]])
        kit.add(VE, v, [[5, 0, 1], [2, 0, 5], [3, 5, 1], [4, 2, 5], [4, 5, 3]])


def cespuglio(mat, x, y, z, r, h, rng):
    """ciuffo tondo: un cuore piccolo e scuro coperto di foglie larghe, se no sembra un sasso verde."""
    r0, h0 = r, h
    r, h = r * 0.62, min(h, r * 1.1) * 0.68
    m, n = 8, 5
    righe = []
    for i in range(n):
        t = i / (n - 1)
        a = -0.25 + t * (math.pi / 2 + 0.2)
        righe.append([(x + r * math.cos(a) * math.cos(b) * q, y + r * math.cos(a) * math.sin(b) * q, z + h * math.sin(a) * q)
                      for j in range(m) for b, q in [(2 * math.pi * (j + 0.5 * (i % 2)) / m, rng.uniform(0.78, 1.16) if i < n - 1 else 0.98)]])
        righe[-1].append(righe[-1][0])
    rete(mat, righe, lambda c: (c[0] - x, c[1] - y, c[2] - z + 0.1))
    r, h = r0, min(h0, r0 * 1.1)
    for _ in range(int(26 + 46 * r)):
        a, su = rng.uniform(0, 2 * math.pi), math.asin(rng.uniform(0.0, 1.0)) * 0.95
        c, s, e, f = math.cos(a), math.sin(a), math.cos(su), math.sin(su)
        l, w = rng.uniform(0.34, 0.62) * (0.35 + r), 0.07 + 0.09 * r
        o = (x + r * 0.55 * c * e, y + r * 0.55 * s * e, z + h * 0.55 * f)
        g = (o[0] + c * l * (e + 0.15), o[1] + s * l * (e + 0.15), o[2] + l * (f * 0.9 + 0.12))
        m = (o[0] * 0.45 + g[0] * 0.55, o[1] * 0.45 + g[1] * 0.55, o[2] * 0.45 + g[2] * 0.55 + 0.05)
        v = [o, (m[0] - s * w, m[1] + c * w, m[2]), g, (m[0] + s * w, m[1] - c * w, m[2])]
        kit.add(mat, v + [(a_, b_, c_ - 0.012) for a_, b_, c_ in v], [[3, 2, 1, 0], [4, 5, 6, 7]])


def verde():
    rng = random.Random(9)
    for _ in range(400):
        x, y = rng.uniform(-5, 5), rng.uniform(-2.4, 6)
        h = altezza(x, y)
        if h < 0.5 or len(FATTI) > 46 or any(math.dist((x, y), q) < 0.95 for q in FATTI):
            continue
        FATTI.append((x, y))
        z = ZP + h - 0.08
        k = rng.random()
        if k < 0.34:
            agave(x, y, z, rng.uniform(0.6, 1.05), rng)
        else:
            cespuglio(VE if k < 0.78 else SE, x, y, z, rng.uniform(0.35, 0.8), rng.uniform(0.35, 0.95), rng)
    for x, y, r in ((3.2, 5.9, 0.7), (5.0, 4.6, 0.6), (-4.2, 5.0, 0.6), (-13.6, -5.3, 0.5), (8.4, -6.0, 0.5)):       # ciuffi sull'orlo
        if altezza(x, y) >= 0:
            cespuglio(VE, x, y, ZP + altezza(x, y) - 0.05, r, r * 0.8, rng)
    # erba secca e sterpi in cima alle torri, come nelle foto
    for k in range(4):
        for _ in range(4):
            u, v = rng.choice((rng.uniform(11.8, 12.9), 13.9)), rng.uniform(-1.2, 1.2)
            c = mondo(k, u, v)
            cespuglio(SE, c[0], c[1], 15.6 if u < 13 else HT - 0.04, rng.uniform(0.12, 0.24), rng.uniform(0.2, 0.42), rng)


FATTI = []
CO2, SG2, BU2, RI2 = "col_conci2", "col_scalini2", "col_buio2", "col_rilievi2"              # gli stessi colori, ma per pezzi chiusi (il verso lo trova Blender) o aperti
for a, b in ((CO2, CO), (SG2, SG), (BU2, BU), (RI2, RI)):
    kit.COLORS[a], kit.TILE[a] = kit.COLORS[b], kit.TILE[b]
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (SG2, RI2)


def pietrame(nome, celle, seme, n=256):
    """texture di pietrame irregolare: pietre di forma e colore diversi con la malta scura in mezzo (si ripete senza giunte)."""
    import numpy as np
    rng = np.random.default_rng(seme)
    p = rng.uniform(0, n, (celle * celle, 2))
    y, x = np.mgrid[0:n, 0:n]
    d1, d2, chi = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), int)
    for i, (a, b) in enumerate(p):
        dx, dy = np.abs(x - a), np.abs(y - b)
        d = np.hypot(np.minimum(dx, n - dx), np.minimum(dy, n - dy) * 1.35)
        meno = d < d1
        d2 = np.where(meno, d1, np.minimum(d2, d))
        chi, d1 = np.where(meno, i, chi), np.where(meno, d, d1)
    tono = rng.uniform(0.78, 1.18, celle * celle)[chi]
    rosso = rng.uniform(-0.035, 0.035, celle * celle)[chi]
    t = np.array(kit.COLORS[nome]) * (tono * (1.06 - 0.35 * d1 / d1.max()) + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    t[..., 0] += rosso
    t[..., 2] -= rosso * 0.8
    t[d2 - d1 < 1.5] *= 0.70
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "santamaria_col_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def distendi(ob):
    """texture dei muri di sbieco: distesa lungo la faccia, non proiettata sugli assi."""
    me = ob.data
    uv = me.uv_layers.active.data
    nomi = [m.name for m in me.materials]
    for p in me.polygons:
        m = nomi[p.material_index]
        n = p.normal
        if m not in LUNGO_FACCIA or abs(n.z) > 0.6:
            continue
        h = math.hypot(n.x, n.y)
        tx, ty = -n.y / h, n.x / h
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((c.x * tx + c.y * ty) / kit.TILE[m], c.z / kit.TILE[m])


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    for k in range(4):
        torre(k)
    terrazza()
    scalinata(random.Random(3))
    cancello()
    verde()
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        occhi = [(x, y, ZP + 1.6) for x, y in ((0, -5), (6.5, -4), (-6.5, -4), (12, -11), (-13.9, -14.2), (0, 1.9), (4.8, 5), (-4.8, 5), (-7.5, -10))]
        occhi += [(12 * math.cos(a) * 2, 12 * math.sin(a) * 2, 1.6) for a in [math.pi * i / 6 for i in range(12)]]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.3, occhi=occhi, gira=False,
                                                                   tieni=lambda c: c[2] > ZP - 0.3 and 7.3 < max(abs(c[0]), abs(c[1])) < 10.4 and min(abs(c[0]), abs(c[1])) < 3.2))
    distendi(ob)
    ob["lod1_min"], ob["lod1_fermi"] = 0.45, ",".join((FU, SC, PA, PV, IN, BI, RU))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004, l=128: ("rumore", l, v, r)
    conci = lambda n, k, v, f, m, *a: ("conci", 256, n, k, v, f, m, *a)
    img = scultura.pietre_texture("santamaria_col_", 1606, {
        FU: conci(16, 8, 0.07, 0.88, 0.09, 0.03), SC: conci(16, 8, 0.07, 0.92, 0.13, 0.02), PA: conci(16, 9, 0.09, 0.84, 0.15), RI: rumore(0.16, 0.01),  TE: rumore(0.24, 0.04, 256), CO: conci(13, 7, 0.13, 0.80, 0.24), PV: conci(9, 6, 0.06, 0.88, 0.10), IN: rumore(0.09, 0.002), BI: rumore(0.04, 0.001),
        MT: conci(10, 6, 0.08, 0.76, 0.05), SG: rumore(0.08, 0.004), LE: rumore(0.06, 0.002), VE: rumore(0.22, 0.04), SE: rumore(0.20, 0.05), PM: conci(9, 5, 0.12, 0.76, 0.18), BU: rumore(0.2, 0.0)})
    img[RU], img[MA] = pietrame(RU, 15, 61), pietrame(MA, 11, 62)
    img[CO2], img[SG2], img[BU2], img[RI2] = img[CO], img[SG], img[BU], img[RI]
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
