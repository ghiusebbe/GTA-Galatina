"""
Torre del Serpe (Otranto): il rudere tondo sulla scogliera a sud del porto, faro antico e poi torre di guardia. Una base bassa e panciuta e sopra una canna
squarciata da cima a fondo: resta in piedi il lato di terra e di levante, con i buchi dei ponteggi e una finestrella quadrata.

    blender -b Modelli/torreserpe_torre.blend --python Modelli/torreserpe_torre.py [-- bozza]
    blender -b Modelli/torreserpe_torre.blend --python Tools/blender_landmark.py -- esporta

Forma, bordi rotti, buchi e giunto fra pietra vecchia e restauro sono letti su cinque foto da terra risolte insieme (misure.json) e su una dal drone.
Fonti e stime: Tools/sorgenti/torreserpe_torre/LEGGIMI.md.
Coordinate della ricetta: giro in gradi (0 = verso chi guarda lo squarcio, 90 = alla sua destra), raggio dal centro, quota dall'orlo della base; l'orlo sta a ORLO metri dal prato.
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
from roccia import distanza, liscio  # noqa: E402

ID = "torreserpe_torre"
p_ = "serpe_"
GR, CR, BA, BG, OR, CI, RT, BU, ER, PA, RO = (p_ + s for s in ("conci_vecchi", "conci_restauro", "base", "base_grigia", "orlo", "cima", "rotture", "buio", "erba", "terra", "pietraia"))
S1, S2, S3, VI, VF, SE, FG = (p_ + s for s in ("sasso_chiaro", "sasso", "sasso_scuro", "foglie_scure", "foglie", "secco", "fiori"))
kit.COLORS.update({GR: (0.755, 0.68, 0.55), CR: (0.80, 0.70, 0.53), BA: (0.775, 0.68, 0.535), BG: (0.735, 0.675, 0.565), OR: (0.765, 0.67, 0.525), CI: (0.70, 0.62, 0.50), RT: (0.755, 0.665, 0.51), BU: (0.10, 0.085, 0.07), ER: (0.445, 0.43, 0.245),
                   PA: (0.74, 0.625, 0.475), RO: (0.69, 0.62, 0.495), S1: (0.80, 0.735, 0.62), S2: (0.755, 0.665, 0.51), S3: (0.61, 0.52, 0.395), VI: (0.255, 0.255, 0.15), VF: (0.36, 0.40, 0.20), SE: (0.56, 0.47, 0.32), FG: (0.80, 0.66, 0.13)})
kit.TILE.update({GR: 2.0, CR: 2.0, BA: 2.0, BG: 2.0, OR: 3.0, CI: 2.0, RT: 1.9, BU: 1.0, ER: 4.0, PA: 4.0, RO: 3.0, S1: 1.5, S2: 1.5, S3: 1.5, VI: 1.0, VF: 1.0, SE: 1.0, FG: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (GR, CR, BA, BG, OR, CI, RT, BU, ER, PA, RO)
SASSI = (S1, S2, S2, S2, S2, S2, S3)
QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

ORLO = 2.45                                                 # l'orlo della base sul prato
FUORI, DENTRO, CIMA = 2.405, 1.605, 9.55                    # la canna: raggio esterno, interno, quota della cima sull'orlo
BASE = [(-2.75, 4.08), (-2.45, 3.98), (-1.8, 3.70), (-1.3, 3.56), (-0.8, 3.385), (-0.4, 3.175), (0.0, 3.01)]        # il profilo panciuto
FOSSA = -1.2                                                # il fondo dentro la base
CORSO = 0.20
# dove comincia e dove finisce il muro, quota per quota: (quota, giro)
EB = [(0, 66), (0.3, 68), (0.8, 72.5), (1.2, 76), (1.8, 80), (2.3, 83.5), (3.0, 87), (3.5, 89), (4.2, 90.5), (5.2, 91.5), (6.0, 94), (6.7, 97), (7.4, 100.5), (8.2, 103), (9.2, 107), (9.6, 113)]
EA = [(0, 297), (0.8, 294), (1.5, 290), (2.0, 285.5), (2.5, 281), (3.0, 276), (3.5, 274), (4.0, 270), (4.5, 267), (5.0, 263), (5.5, 259), (6.0, 254), (6.5, 251.5), (7.0, 248.5), (8.0, 244), (9.0, 239), (9.6, 235)]
# fra queste due linee il muro è quello vecchio, fuori e dentro; oltre è rifatto a conci lisci
VB = [(0, 127), (0.7, 127), (1.1, 123), (1.8, 123), (2.2, 128), (2.9, 126), (3.3, 119), (4.0, 118), (4.5, 111), (5.3, 109), (5.75, 112), (5.95, 126), (6.4, 134), (7.0, 132), (7.4, 124), (7.9, 121), (8.5, 114), (9.6, 108)]
VA = [(0, 260), (0.3, 259), (1.2, 257), (2.0, 249), (2.3, 245), (3.0, 246), (3.8, 244), (4.6, 239), (5.9, 233), (6.4, 229), (7.1, 226), (7.5, 222), (8.7, 211), (9.6, 200)]
WB = [(0, 127), (0.5, 127), (1.4, 133), (1.9, 127), (2.2, 133), (2.5, 141), (3.3, 141), (4.0, 136), (4.7, 128), (5.6, 136), (6.4, 141), (7.0, 136), (7.6, 123), (8.4, 126), (9.6, 120)]
WA = [(0, 246), (0.5, 246), (1.4, 248), (2.1, 244), (2.6, 240), (3.7, 238), (4.4, 231), (5.3, 230), (6.0, 220), (6.5, 223), (7.3, 218), (7.7, 222), (8.4, 219), (9.6, 217)]
# buchi dei ponteggi: (giro, quota del centro, colonne); quelli di fuori sono gli stessi che sbucano
BUCHI_D = [(184, 8.88, 3), (173, 9.05, 2), (150.5, 9.05, 2), (134, 9.05, 2), (201, 7.73, 2), (175.5, 7.72, 2), (187, 5.83, 2), (152, 5.80, 2), (226, 5.34, 2), (220, 5.01, 2), (196, 5.01, 2),
           (175.6, 4.99, 2), (150, 4.95, 3), (230, 4.0, 2), (184, 3.95, 2), (147, 3.91, 2), (224, 0.94, 3), (176, 0.93, 2), (147, 1.14, 3)]
BUCHI_F = [(147.6, 7.79, 1), (175, 7.75, 1), (201, 7.73, 1), (153, 5.80, 1), (187, 5.78, 1), (221, 5.80, 1), (223, 5.28, 1), (184, 3.94, 1), (226.5, 3.96, 1), (147.6, 3.94, 1)]
FIN_D, FIN_F, FIN_Z = (133.0, 149.8), (136.6, 146.3), (2.17, 2.85)             # la finestra quadrata: dentro e fuori
N1, N2, N3 = roccia.Rumore(61), roccia.Rumore(62), roccia.Rumore(63)
ter = tc.terreno(ID)
interp = lambda x, tab: float(np.interp(x, [a for a, _ in tab], [b for _, b in tab]))
SENTIERI = [[(14.4, 15.4), (8.6, 13.9), (3.2, 12.0), (1.4, 10.0), (2.4, 7.6), (4.7, 5.2), (5.9, 1.4), (5.2, -2.6), (3.1, -6.8), (-2.0, -13.6), (-5.3, -21.0)], [(3.2, 12.0), (0.9, 16.6), (-3.4, 19.8), (-9.9, 18.7), (-18.1, 10.1), (-21.1, 2.7), (-20.0, -7.5), (-15.8, -16.4)],
            [(5.0, 4.4), (10.6, 1.4), (20.1, 5.4)], [(1.4, 10.0), (-2.6, 6.6), (-5.4, 2.4), (-8.2, 0.8)]]        # (x, d), dalla foto aerea


def caso_di(*q):
    """un numero fra 0 e 1 sempre uguale per la stessa pietra."""
    return random.Random(hash(q) & 0xFFFFFFF).random()


def T(giro, r, z):
    a = math.radians(giro)
    return (r * math.sin(a), -r * math.cos(a), z + ORLO)


def orlo_muro(z, tab, seme, fine=True):
    """il bordo rotto a questa quota: la linea misurata, spostata pietra per pietra."""
    c = math.floor(z / CORSO + 1e-6)
    g = interp((c + 0.5) * CORSO if fine else z, tab)
    return g + ((caso_di(seme, c) - 0.5) * 2.0 if fine else 0.0)


def cima(giro):
    g = float(N1(giro / 7.0, 1.0, 3.0))
    return CIMA + 0.05 * g - 0.30 * float(liscio(228, 240, giro)) - 0.22 * float(liscio(118, 108, giro))


def vecchio(giro, z, dentro):
    """quanto si è dentro la parte antica, in gradi."""
    c = math.floor(z / CORSO + 1e-6)
    q, j = (c + 0.5) * CORSO, (caso_di(7 + dentro, c) - 0.5) * 7
    return min(giro - interp(q, WB if dentro else VB) - j, interp(q, WA if dentro else VA) - giro + j)


def raggio(giro, z, dentro):
    """le pietre vecchie sono una più in fuori e una più in dentro; il restauro è liscio."""
    r = DENTRO if dentro else FUORI
    if vecchio(giro, z, dentro) > 0:
        c = math.floor(z / CORSO + 1e-6)
        r += (caso_di(3, dentro, c, round(giro / 4.5) // 2) - 0.5) * 0.045 + 0.012 * float(N2(giro / 9, z / 0.5, 2.0))
    return r


def righe(fino, buchi):
    z = []
    for c in range(math.ceil((CIMA - 0.3) / CORSO)):
        a = c * CORSO
        z += [a + 0.01 if a else 0.0, a + CORSO - 0.01] if fino else ([a] if c % 2 == 0 else [])
    if fino:                                                # i giunti sopra e sotto la finestra vanno alla quota vera
        vero = {2.19: FIN_Z[0] - 0.015, 2.21: FIN_Z[0], 2.79: FIN_Z[1], 2.81: FIN_Z[1] + 0.015}
        z = [vero.get(round(q, 3), q) for q in z]
    if not fino:
        z += list(FIN_Z)
    return sorted(z) + [None]                               # None = la cima, che cambia col giro


def colonne(passo, dentro):
    f = FIN_D if dentro else FIN_F
    g = [54 + passo * i for i in range(int(250 / passo) + 1)]
    for w in f:
        g[min(range(len(g)), key=lambda i: abs(g[i] - w))] = w
    return g


def pelle(dentro, fino, metti):
    """una faccia della canna, a corsi, coi buchi: rende le celle tolte per la finestra già chiuse dalle spalle."""
    gg, zz = colonne((3.0 if dentro else 4.2) if fino else 9.0, dentro), righe(fino, True)
    na, nz = len(gg), len(zz)
    v, f, m = [], [], []
    q = {}
    for i, z in enumerate(zz):
        qz = CIMA - 0.05 if z is None else z
        a, b = orlo_muro(qz, EB, 1, fino) - (1.6 if dentro else 0), orlo_muro(qz, EA, 2, fino)
        for k, g in enumerate(gg):
            g2 = min(max(g, a), b)
            q[i, k] = (g2, cima(g2) if z is None else z)
            v.append(T(g2, raggio(g2, qz, dentro) if fino else (DENTRO if dentro else FUORI), q[i, k][1]))
    fin = FIN_D if dentro else FIN_F
    via = {}
    if fino:
        for n, (g, z, larga) in enumerate(BUCHI_D if dentro else BUCHI_F):
            k0 = min(range(na), key=lambda k: abs((gg[k] + gg[min(k + larga, na - 1)]) / 2 - g))
            i0 = min(range(0, nz - 2, 2), key=lambda i: abs(zz[i] - (z - 0.1)))
            i1 = i0 + 1
            for i in range(i0, i1):
                for k in range(k0, k0 + larga):
                    via[i, k] = n
            buco(dentro, gg[k0], gg[k0 + larga], zz[i0], zz[min(i1, nz - 2)], v, lambda i, k: i * na + k, (i0, i1, k0, k0 + larga))
    for i in range(nz - 1):
        zm = (q[i, 0][1] + (CIMA if zz[i + 1] is None else zz[i + 1])) / 2
        for k in range(na - 1):
            g = [q[i, k][0], q[i, k + 1][0], q[i + 1, k + 1][0], q[i + 1, k][0]]
            if g[1] - g[0] < 1e-6 and g[2] - g[3] < 1e-6 or (i, k) in via:
                continue
            if fin[0] - 0.1 < (gg[k] + gg[k + 1]) / 2 < fin[1] + 0.1 and FIN_Z[0] < zm < FIN_Z[1]:
                continue
            o = [i * na + k, i * na + k + 1, (i + 1) * na + k + 1, (i + 1) * na + k]
            if g[1] - g[0] < 1e-6:
                o.pop(1)
            elif g[2] - g[3] < 1e-6:
                o.pop(2)
            f.append(o[::-1] if dentro else o)
            m.append(GR if vecchio(sum(g) / 4, zm, dentro) > 0 else CR)
    metti(v, f, m)
    if not fino:
        for g, z, larga in (BUCHI_D if dentro else BUCHI_F):     # da lontano i buchi sono macchie scure
            r, l = (DENTRO - 0.012, 1.5 * larga) if dentro else (FUORI + 0.012, 2.3 * larga)
            p = [T(g - l, r, z - 0.1), T(g + l, r, z - 0.1), T(g + l, r, z + 0.1), T(g - l, r, z + 0.1)]
            metti(p, [[3, 2, 1, 0] if dentro else [0, 1, 2, 3]], [BU])


def rivolte(v, f, mira):
    """gira le facce perché guardino verso il punto mira."""
    v = np.array(v)
    return [q if np.dot(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]), mira - v[q].mean(0)) > 0 else q[::-1] for q in f]


def buco(dentro, g0, g1, z0, z1, v, n, dove):
    """le spalle e il fondo scuro di un buco: parte dagli stessi punti della pelle."""
    i0, i1, k0, k1 = dove
    r = DENTRO + 0.13 if dentro else FUORI - 0.12
    bocca = [v[n(i0, k0)], v[n(i0, k1)], v[n(i1, k1)], v[n(i1, k0)]]
    mezzo = [T(g, r, z) for g, z in ((g0 + 0.4, z0 + 0.01), (g1 - 0.4, z0 + 0.01), (g1 - 0.4, z1 - 0.01), (g0 + 0.4, z1 - 0.01))]
    p = bocca + mezzo
    kit.add(RT, p, rivolte(p, [[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j] for j in range(4)], np.mean(p, 0)))
    kit.add(BU, mezzo, rivolte(mezzo, [[0, 1, 2, 3]], np.mean(bocca, 0)))


def finestra(metti):
    a = [T(g, DENTRO, z) for g, z in ((FIN_D[0], FIN_Z[0]), (FIN_D[1], FIN_Z[0]), (FIN_D[1], FIN_Z[1]), (FIN_D[0], FIN_Z[1]))]
    b = [T(g, FUORI, z) for g, z in ((FIN_F[0], FIN_Z[0]), (FIN_F[1], FIN_Z[0]), (FIN_F[1], FIN_Z[1]), (FIN_F[0], FIN_Z[1]))]
    metti(a + b, rivolte(a + b, [[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j] for j in range(4)], np.mean(a + b, 0)), [S3] * 4)


def rottura(tab, seme, verso, fino, metti):
    """la faccia rotta fra pelle di fuori e pelle di dentro: gli orli sono gli stessi della pelle, in mezzo il sacco del muro."""
    zz, n = righe(fino, True), 7 if fino else 2
    v, f = [], []
    for i, z in enumerate(zz):
        qz = CIMA - 0.05 if z is None else z
        g = orlo_muro(qz, tab, seme, fino)
        for j in range(n + 1):
            t = j / n
            e = g - (1.6 * t if verso < 0 else 0)
            r = raggio(e, qz, False) * (1 - t) + raggio(e, qz, True) * t if fino else FUORI + (DENTRO - FUORI) * t
            if fino and 0 < j < n:
                s = 0.10 * float(N1(z / 0.33 if z is not None else 30, t * 3.1, seme)) + 0.07 * float(N3(qz / 0.17, t * 5.3, seme + 5)) - 0.05
                e += verso * math.degrees(s / r)
                r += 0.03 * float(N2(qz / 0.2, t * 4, 9.0))
            v.append(T(e, r, cima(e) - (0.10 * abs(float(N2(t * 5, seme, 3))) if fino and 0 < j < n else 0) if z is None else z))
    m = n + 1
    for i in range(len(zz) - 1):
        for j in range(n):
            q = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]
            f.append(q if verso > 0 else q[::-1])
    metti(v, f, [RT] * len(f))
    return np.array(v), np.array([t for q in f for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]])])


def sopra(fino, metti):
    """la cima del muro, consumata."""
    a, b = orlo_muro(CIMA - 0.05, EB, 1, fino), orlo_muro(CIMA - 0.05, EA, 2, fino)
    n = 28 if fino else 14
    v, f = [], []
    for i in range(n + 1):
        for j, t in enumerate((0, 0.3, 0.7, 1)):
            g = a - 1.6 * t + (b - a + 1.6 * t) * i / n
            r = raggio(g, CIMA - 0.05, False) * (1 - t) + raggio(g, CIMA - 0.05, True) * t if fino else FUORI + (DENTRO - FUORI) * t
            v.append(T(g, r, cima(g) + (0.05 * float(N3(g / 4, t * 4, 1.0)) if 0 < j < 3 and 0 < i < n else 0)))
    for i in range(n):
        for j in range(3):
            f.append([i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1])
    metti(v, f, [CI] * len(f))


def liscia_base(giro, z):
    """> 0 dove la base è rifatta: la fascia alta, dalla parte dello squarcio."""
    g = (giro + 180) % 360 - 180
    c = math.floor(z / CORSO + 1e-6)
    return min(100 - 26 * (c <= -4) - abs(g - 2 + (caso_di(21, c) - 0.5) * 16), (c + 4.2 + 1.0 * float(N1(g / 40, 3.0, 8.0))) * 60)


def grigia(giro, z):
    g = giro % 360
    return min(g - 98 - 14 * float(N1(z / 0.6, 1.0, 5.0)), 285 + 14 * float(N1(z / 0.5, 2.0, 6.0)) - g)


def r_base(giro, z, fino=True):
    r = interp(z, BASE)
    if fino and z < -0.01:
        c, g = math.floor(z / CORSO + 1e-6), giro % 360
        if liscia_base(giro, z) <= 0:
            forte = 0.05 if grigia(giro, z) > 0 else 0.03
            r += (caso_di(31, c, round(g / 4) // 2 % 45) - 0.5) * forte + 0.02 * float(N2(math.sin(math.radians(g)) * 9, math.cos(math.radians(g)) * 9, z / 0.4))
    return r


def base(fino, metti):
    n = 90 if fino else 18 if metti is urto else 36
    zz = [-2.75] + [c * CORSO + e for c in range(-13, 0) for e in (0.01, CORSO - 0.01)] if fino else [-2.75, -1.0, 0.0] if metti is urto else [-2.75, -1.75, -1.0, -0.5, 0.0]
    zz[-1] = 0.0
    v, f, m = [], [], []
    for z in zz:
        for k in range(n):
            g = 360 * k / n
            v.append(T(g, r_base(g, z, fino), z + (0.02 * float(N3(g / 6, 1.0, 4.0)) - 0.02 if z == 0 and fino and grigia(g, 0) > 0 else 0)))
    for i in range(len(zz) - 1):
        for k in range(n):
            g, z = 360 * (k + 0.5) / n, (zz[i] + zz[i + 1]) / 2
            f.append([i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k])
            m.append(CR if liscia_base(g, z) > 0 else BG if grigia(g, z) > 0 else BA)
    orlo = (len(zz) - 1) * n
    rr = (3.01, 2.72, 2.38, 2.0, DENTRO) if fino else (3.01, DENTRO)
    for r in rr[1:]:                                        # il piano dell'orlo, poi il pozzo
        for k in range(n):
            g = 360 * k / n
            v.append(T(g, r, 0.018 * float(N1(g / 9, r * 3, 7.0)) if fino and r > DENTRO + 0.01 and abs((g + 180) % 360 - 180) < 62 else 0.0))
    for z in ((-0.4, -0.8, FOSSA) if fino else (FOSSA,)):
        v += [T(360 * k / n, DENTRO + (0.03 * float(N2(k / 2.0, z * 4, 5.0)) if fino else 0), z) for k in range(n)]
    file = (len(v) - orlo) // n
    for i in range(file - 1):
        for k in range(n):
            a = orlo + i * n
            f.append([a + k, a + (k + 1) % n, a + n + (k + 1) % n, a + n + k])
            m.append(OR if i < len(rr) - 1 else GR)
    v.append(T(0, 0, FOSSA + 0.1))
    f += [[len(v) - 1 - n + k, len(v) - 1 - n + (k + 1) % n, len(v) - 1] for k in range(n)]
    m += [PA] * n
    metti(v, f, m)


def mesh(v, f, m):
    for k in sorted(set(m)):
        q = [a for a, b in zip(f, m) if b == k]
        usati = sorted({i for a in q for i in a})
        nuovi = {i: j for j, i in enumerate(usati)}
        kit.add(k, [v[i] for i in usati], [[nuovi[i] for i in a] for a in q])


def conci_fuori(caso, P, tieni, x0, x1, c0, c1, mats, quota, sporge):
    """i blocchi rimasti più in fuori, uno per uno nel loro corso: rettangoli storti con l'orlo consumato. P(x, z, s) = punto della faccia alla sporgenza s."""
    n = 0
    for c in range(c0, c1):
        x = x0 + caso.uniform(0, 0.4)
        while x < x1:
            l = caso.uniform(0.18, 0.42)
            a, b = c * CORSO + caso.uniform(0.012, 0.035), (c + 1) * CORSO - caso.uniform(0.012, 0.035)
            if caso.random() < quota and all(tieni(x + l * i, z) for i in (0.03, 0.5, 0.97) for z in (a, b)):
                e, t = caso.uniform(*sporge), lambda: caso.uniform(-0.012, 0.012)
                giro = [(x + 0.012 + t(), a + t()), (x + l / 2, a + t()), (x + l - 0.012 + t(), a + t()), (x + l - 0.012 + t(), b + t()), (x + l / 2, b + t()), (x + 0.012 + t(), b + t())]
                cx, cz = x + l / 2, (a + b) / 2
                v = [P(p, q, -0.03) for p, q in giro] + [P(cx + (p - cx) * 0.86, cz + (q - cz) * 0.76, e * caso.uniform(0.75, 1.15)) for p, q in giro]
                kit.add(caso.choice(mats), v, [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)] + [[6, 7, 10, 11], [7, 8, 9, 10]])
                n += 1
            x += l
    return n


def lontana(v, f, m):
    for k in sorted(set(m)):
        scultura._LONTANO.append((k, list(v), [a for a, b in zip(f, m) if b == k]))


def urto(v, f, m):
    if m[0] != BU:
        pt.solo_urto(v, [[a[0], a[i], a[i + 1]] for a in f for i in range(1, len(a) - 1)])


def canna_urto():
    """le collisioni della canna: un guscio chiuso, senza buchi né finestra."""
    zz, n = (0, 1.5, 3, 5, 7, CIMA), 12
    v, f = [], []
    for z in zz:
        for k in range(n + 1):
            for r, giu in ((FUORI, 0), (DENTRO, 1.6)):
                a = interp(z, EB) - giu
                v.append(T(a + (interp(z, EA) - a) * k / n, r, z))
    q, m = lambda i, k, j: (i * (n + 1) + k) * 2 + j, len(zz) - 1
    for i in range(m):
        for k in range(n):
            f += [[q(i, k, 0), q(i, k + 1, 0), q(i + 1, k + 1, 0), q(i + 1, k, 0)], [q(i + 1, k, 1), q(i + 1, k + 1, 1), q(i, k + 1, 1), q(i, k, 1)]]
        f += [[q(i, 0, 1), q(i, 0, 0), q(i + 1, 0, 0), q(i + 1, 0, 1)], [q(i, n, 0), q(i, n, 1), q(i + 1, n, 1), q(i + 1, n, 0)]]
    f += [[q(m, k, 0), q(m, k + 1, 0), q(m, k + 1, 1), q(m, k, 1)] for k in range(n)]
    urto(v, f, [RT])


def torre(bozza):
    base(False, urto)
    canna_urto()
    for fino, metti in ((True, mesh), (False, lontana)):
        base(fino, metti)
        for dentro in (False, True):
            pelle(dentro, fino, metti)
        finestra(metti)
        sopra(fino, metti)
        facce = [rottura(EB, 1, -1, fino, metti), rottura(EA, 2, 1, fino, metti)]
        if fino:
            rotte = facce
    caso = random.Random(4)
    k = 0.5 if bozza else 1.0

    def dentro_muro(q, n):
        r = math.hypot(q[0], q[1])
        return DENTRO + 0.07 < r < FUORI - 0.07 and q[2] < ORLO + CIMA - 0.25
    print("sassi delle rotture:", [pt.semina(caso, v, t, int(620 * k), 0.07, 0.19, SASSI, -0.22, 0.52, dentro_muro) for v, t in rotte])
    # pietre vecchie che sporgono, fuori, dentro e sulla base
    P = lambda R: lambda x, z, s: T(math.degrees(x / R), R + (s if R > DENTRO else -s), z)
    fuori = lambda x, z: vecchio(math.degrees(x / FUORI), z, False) > 2.5 and z < CIMA - 0.2 and all(math.hypot((math.degrees(x / FUORI) - g) / 6.5, (z - q) / 0.26) > 1 for g, q, _ in BUCHI_F) and not (130 < math.degrees(x / FUORI) < 152 and 2.0 < z < 3.0)
    dentro = lambda x, z: vecchio(math.degrees(x / DENTRO), z, True) > 3 and z < CIMA - 0.2 and all(math.hypot((math.degrees(x / DENTRO) - g) / 9.5, (z - q) / 0.28) > 1 for g, q, _ in BUCHI_D) and not (125 < math.degrees(x / DENTRO) < 157 and 2.0 < z < 3.0)
    n = conci_fuori(caso, P(FUORI), lambda x, z: fuori(x, z) and vecchio(math.degrees(x / FUORI), z, False) < 20, FUORI * 1.85, FUORI * 4.6, 0, 47, (GR + "_s",), 0.75, (0.02, 0.05))
    n += conci_fuori(caso, P(FUORI), fuori, FUORI * 1.85, FUORI * 4.6, 0, 47, (GR + "_s",), 0.22, (0.012, 0.03))
    n += conci_fuori(caso, P(DENTRO), dentro, DENTRO * 2.1, DENTRO * 4.4, 0, 47, (GR + "_s",), 0.30, (0.010, 0.026))
    giro_base = lambda x: math.degrees(x / 3.5)
    B = lambda x, z, s: T(giro_base(x), interp(z, BASE) + s, z)
    n += conci_fuori(caso, B, lambda x, z: grigia(giro_base(x), z) > 3 and liscia_base(giro_base(x), z) < -4, 0, 3.5 * 2 * math.pi, -12, 0, (BG + "_s",), 0.55, (0.025, 0.06))
    n += conci_fuori(caso, B, lambda x, z: grigia(giro_base(x), z) < -4 and liscia_base(giro_base(x), z) < -4, 0, 3.5 * 2 * math.pi, -12, 0, (BA + "_s",), 0.30, (0.008, 0.022))
    print("pietre in fuori:", n)


# ---- terreno e piante --------------------------------------------------------------------------------------------------------
def quota(X, D):
    """il prato attorno: mosso, un poco rialzato dove si ammucchiano i sassi (a destra)."""
    X, D = np.asarray(X, float), np.asarray(D, float)
    r = np.hypot(X, D)
    h = 0.42 * np.exp(-((X - 5.6) ** 2 + (D - 5.0) ** 2) / 3.2) + 0.30 * np.exp(-((X - 9.0) ** 2 + (D - 6.0) ** 2) / 7.0) + 0.22 * np.exp(-((X + 6.8) ** 2 + (D + 3.0) ** 2) / 8.0)
    h = h + (0.09 * N1(X / 1.9, D / 1.9, 2.0) + 0.05 * N2(X / 0.8, D / 0.8, 3.0) + 0.10) * liscio(12.5, 9.5, r)
    return h - 0.38 * liscio(10.6, 13.0, r + 1.2 * N1(X / 3.0, D / 3.0, 7.0))


def suolo(x, d):
    return max(ter(x, d), ter(x, d) * 0 + float(quota(np.array([x]), np.array([d]))[0])) if math.hypot(x, d) < 13 else ter(x, d)


def fuori_via(x, d, m=0.0):
    if d > 12.5 and 9.5 < x < 20:                           # la sterrata vera del gioco
        return False
    return math.hypot(x, d) > 4.15 + m and float(distanza(SENTIERI, np.array([[x]]), np.array([[d]]), False)[0, 0]) > 0.62 + m


def prato():
    p = 0.48
    x = np.arange(-13.0, 13.1, p)
    X, D = np.meshgrid(x, x, indexing="ij")
    Z, n = quota(X, D), len(x)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    t = t[(v[t][:, :, 2].max(1) > -0.02) & (np.hypot(v[t][:, :, 0], v[t][:, :, 1]).max(1) > 3.6)]
    vu, tu = roccia.alleggerisci(v, t, 600)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 4000)
    roccia_ = lambda x, d: 1.0 * N1(x / 2.4, d / 1.5, 41.0) + 0.7 * N2(x / 0.8, d / 0.8, 42.0) - 0.62 + 0.9 * liscio(2.6, 0.5, np.hypot(x - 6.0, d - 4.6))
    via = lambda x, d: 0.46 - distanza(SENTIERI, x, d, False) + 0.42 * N1(x / 1.2, d / 1.2, 21.0) + 1.5 * liscio(2.3, 0.6, np.hypot(x - 1.6, (d - 6.6) * 0.9)) + 1.0 * liscio(6.0, 4.2, np.hypot(x, d))
    for s in (roccia_, via):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], -v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    m = np.full(len(t), ER, object)
    m[roccia_(c[:, 0], -c[:, 1]) > 0] = RO
    m[via(c[:, 0], -c[:, 1]) > 0] = PA
    pt.posa(v, t, m)
    caso = random.Random(3)
    for g in SENTIERI:                                      # i sentieri continuano fuori dal pezzo di prato
        for (xa, da), (xb, db) in zip(g, g[1:]):
            L = math.hypot(xb - xa, db - da)
            k = max(1, int(L / 1.6))
            for i in range(k):
                q = [(xa + (xb - xa) * s / k, da + (db - da) * s / k) for s in (i - 0.08, i + 1.08)]
                if min(math.hypot(*w) for w in q) < 9.4:
                    continue
                ux, ud = (db - da) / L, -(xb - xa) / L
                r = [caso.uniform(0.25, 0.55) for _ in range(4)]
                pts = [(q[0][0] - ux * r[0], q[0][1] - ud * r[0]), (q[1][0] - ux * r[1], q[1][1] - ud * r[1]), (q[1][0] + ux * r[2], q[1][1] + ud * r[2]), (q[0][0] + ux * r[3], q[0][1] + ud * r[3])]
                kit.add(PA, [(a, -b, ter(a, b) + 0.035) for a, b in pts], [[0, 1, 2, 3]])


def piatto(caso, giro, r, z, l, e, mat):
    """un sasso piatto della pila contro la base."""
    x, y, _ = T(giro, r, 0)
    pt.sasso(caso, x, y, z, l, mat, e / l * 1.3)


def attorno(bozza):
    caso = random.Random(12)
    for i, (g, r, l) in enumerate(((27, 4.05, .34), (31, 4.15, .30), (25, 4.35, .30), (29, 3.98, .33), (28, 3.90, .32), (30, 3.84, .30), (27, 3.78, .30), (28.5, 3.70, .28))):
        piatto(caso, g, r, 0.06 + 0.155 * max(0, i - 1), l, 0.17, caso.choice((S1, S1, S2)))
    grossi = [(33, 4.35, .30), (38, 4.7, .34), (35, 5.1, .26), (42, 4.5, .25), (22, 4.6, .24), (12, 4.6, .22), (-3, 4.55, .33), (-9, 4.75, .24), (-14, 4.9, .20), (-24, 5.0, .20), (-31, 5.3, .16), (-47, 4.9, .27), (-72, 5.0, .36), (-60, 6.4, .2), (3, 5.6, .18), (17, 5.4, .2),
              (64, 6.4, .33), (56, 7.6, .30), (70, 7.9, .36), (50, 8.6, .26), (185, 5.6, .3), (205, 6.6, .4), (236, 6.2, .3), (150, 6.8, .3)]
    for g, r, l in grossi:
        x, y, _ = T(g, r, 0)
        pt.sasso(caso, x, y, suolo(x, -y) + l * 0.22, l, caso.choice((S1, S1, S2)), 1.15)
    for _ in range(110 if bozza else 330):                  # sassi piccoli: fitti attorno alla torre e a destra
        x, d = (caso.gauss(6.0, 1.7), caso.gauss(4.6, 1.7)) if caso.random() < 0.3 else (caso.uniform(-20, 20), caso.uniform(-20, 20))
        if fuori_via(x, d, -0.1):
            pt.sasso(caso, x, -d, suolo(x, d) + 0.03, 0.07 + 0.22 * caso.random() ** 2.4, caso.choice((S1, S1, S2, S3)))
    for _ in range(160 if bozza else 520):                  # erba, secca e verde, e i fiori gialli
        a, r = caso.uniform(0, 6.3), caso.uniform(4.2, 21)
        x, d = r * math.cos(a), r * math.sin(a)
        if not fuori_via(x, d, 0.12):
            continue
        z, giallo = suolo(x, d), float(N1(x / 3.0, d / 3.0, 60.0)) > 0.02
        h = caso.uniform(0.18, 0.42)
        pt.ciuffo(caso, caso.choice((VF, VF, SE) if giallo else (SE, VF, SE)), x, -d, z, h, 0.5, 8)
        if giallo:
            for _ in range(9):
                p, q, s = x + caso.uniform(-0.3, 0.3), d + caso.uniform(-0.3, 0.3), caso.uniform(0.03, 0.05)
                e = z + h * caso.uniform(0.6, 0.95)
                kit.add(FG, [(p - s, -q, e), (p + s, -q, e), (p, -q - s, e), (p, -q + s, e), (p, -q, e + s * 0.8), (p, -q, e - s * 0.5)], [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    for i in range(26 if bozza else 60):                    # erba al piede della base
        g = caso.uniform(0, 360)
        x, y, _ = T(g, caso.uniform(4.0, 4.35), 0)
        pt.ciuffo(caso, caso.choice((VF, VF, SE)), x, y, suolo(x, -y) - 0.02, caso.uniform(0.2, 0.5), 0.45, 9)

    class M:
        pass
    m = M()
    m.VI, m.VF = VI, VF
    kit.frame[:] = QUADRO
    f = 0.45 if bozza else 1.0
    # il rovo a destra, i lentischi della gariga
    for i, (x, d, r, h) in enumerate(((3.35, 3.5, 0.7, 0.95), (4.15, 2.75, 0.9, 1.35), (4.75, 1.95, 0.8, 1.1), (4.5, 3.7, 0.6, 0.65), (-10.8, 6.4, 1.0, 0.7), (11.8, -3.6, 0.9, 0.55), (-8.6, -8.4, 1.1, 0.8), (12.2, 9.0, 0.9, 0.6), (-13.8, -2.6, 1.0, 0.7), (16.0, -2.5, 1.2, 0.8), (-6.4, 14.4, 0.9, 0.6), (8.4, 15.8, 1.1, 0.7))):
        tc.cespo(m, x, d, r, h, 70 + i, int(330 * r * f), z0=suolo(x, d) - 0.05)
    # dentro la base: cespugli fino quasi all'orlo
    for i, (x, d, r, h) in enumerate(((-0.55, 0.25, 0.85, 1.05), (0.6, 0.45, 0.80, 0.90), (0.15, -0.65, 0.80, 1.0))):
        tc.cespo(m, x, d, r, h, 90 + i, int(110 * f), z0=ORLO + FOSSA)
    # le piante sul muro: (giro, raggio, quota, raggio della pianta, alta)
    piante = [(155, DENTRO - 0.12, 7.15, 0.24, 0.62), (210, DENTRO - 0.08, 9.05, 0.16, 0.28), (167, DENTRO - 0.05, 8.15, 0.07, 0.12), (147.6, FUORI + 0.08, 3.78, 0.17, 0.50), (184, FUORI + 0.03, 3.2, 0.06, 0.1),
              (150, 2.62, 0, 0.24, 0.34), (143, 2.7, 0, 0.18, 0.2), (112, 2.86, -0.08, 0.17, 0.2), (170, 2.75, 0, 0.14, 0.14), (190, 2.72, 0, 0.17, 0.16), (214, 2.7, 0, 0.24, 0.24), (222, 2.78, 0, 0.2, 0.2), (232, 2.7, 0, 0.2, 0.2), (246, 2.72, 0, 0.26, 0.34),
              (262, 2.82, -0.05, 0.2, 0.26), (95, 2.86, 0, 0.13, 0.45), (201, 3.22, -0.45, 0.10, 0.16), (163, 3.18, -0.45, 0.12, 0.2), (138, 3.60, -1.35, 0.11, 0.16), (122, 3.68, -1.72, 0.09, 0.14)]
    for i, (g, r, z, w, h) in enumerate(piante):
        x, y, q = T(g, r, z)
        tc.cespo(m, x, -y, w, h, 120 + i, int((40 + 260 * w) * f), z0=q)
    for g in range(118, 268, 5 if bozza else 3):            # erba secca sull'orlo, dal lato vecchio
        x, y, q = T(g + caso.uniform(-2, 2), caso.uniform(2.5, 2.92), 0)
        if caso.random() < 0.65:
            pt.ciuffo(caso, caso.choice((SE, SE, VF)), x, y, q - 0.02, caso.uniform(0.12, 0.34), 0.25, 7)


def avvolgi(ob):
    """le pietre girano attorno alla torre: UV a cilindro per canna e base, senza giunte."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    tondi = {i for i, n in enumerate(nomi) if n in (GR, CR, BA, BG)}
    for p in me.polygons:
        if p.material_index not in tondi:
            continue
        q = [me.vertices[me.loops[l].vertex_index].co for l in p.loop_indices]
        r = sum(math.hypot(c.x, c.y) for c in q) / len(q)
        giri = 11 if r > 2.7 else 7.5 if r > 2.0 else 5
        g0 = None
        for l, c in zip(p.loop_indices, q):
            g = math.atan2(c.x, -c.y) / (2 * math.pi)
            g0 = g if g0 is None else g0
            g -= round(g - g0)
            uv[l].uv = (g * giri, (c.z - ORLO) / 2.0)


def main():
    import bpy
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    prato()
    attorno(bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.62, ",".join((GR, CR, BA, BG, OR, CI, RT, BU, VF, SE, FG))
    ob["lod1_fermi"] = ",".join((ER, PA, RO))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def corsi(nome, seme, fuga, var, roso, n=256, righe_=10):
    """blocchetti in fila, larghi a caso, con gli spigoli mangiati dal sale; si ripete senza giunte."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = (x + 0.004 * roccia.nuvole(rng, n, 500)) % 1, (y + 0.0035 * roccia.nuvole(rng, n, 700)) % 1
    c = np.minimum((y * righe_).astype(int), righe_ - 1)
    dy = np.minimum(y * righe_ - c, 1 - (y * righe_ - c)) / righe_
    dx, tono, tinta = np.ones((n, n)), np.ones((n, n)), np.zeros((n, n))
    for k in range(righe_):
        l = rng.uniform(0.6, 1.4, 7)
        g = (np.cumsum(l) / l.sum() + rng.uniform(0, 1)) % 1
        g.sort()
        qui = c == k
        i = np.searchsorted(g, x[qui]) % 7
        d = np.abs(x[qui][:, None] - g[None])
        dx[qui] = np.minimum(d, 1 - d).min(1)
        tono[qui], tinta[qui] = (1 + rng.uniform(-var, var, 7))[i], rng.uniform(-0.02, 0.02, 7)[i]
    e = 0.012 * roso * (1 + 0.45 * np.clip(roccia.nuvole(rng, n, 350), -1.5, 2))
    d = -np.log(np.exp(-dx / 0.006) + np.exp(-dy / 0.006)) * 0.006
    orlo = np.clip(d / np.maximum(e, 0.003), 0, 1)
    luce = (fuga + (1.02 - fuga) * orlo ** 0.7) * (1 + 0.035 * roccia.nuvole(rng, n, 12) + 0.025 * roccia.nuvole(rng, n, 1200))
    luce *= np.where(roccia.nuvole(rng, n, 90) > 2.75 - 0.6 * roso, 0.74, 1)          # i fori del salmastro
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (luce * (1 + (tono - 1) * orlo))[..., None]
    t[..., 0] *= 1 + tinta
    t[..., 2] *= 1 - 1.5 * tinta
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def texture():
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    img = scultura.pietre_texture(p_, 1567, {CR: ("conci", 256, 10, 5, 0.035, 0.90, 0.04), OR: rumore(0.10, 0.02, 256), CI: rumore(0.14, 0.05), ER: rumore(0.20, 0.08, 256), PA: rumore(0.09, 0.02, 256), RO: rumore(0.22, 0.10, 256), BU: rumore(0.2, 0.0),
                                             S1: rumore(0.12, 0.05), S2: rumore(0.13, 0.05), S3: rumore(0.14, 0.05), VI: rumore(0.20, 0.05), VF: rumore(0.18, 0.0), SE: rumore(0.08, 0.0), FG: rumore(0.10, 0.0)})
    img[GR] = corsi(GR, 5, 0.70, 0.065, 0.95)
    img[BA] = corsi(BA, 6, 0.84, 0.045, 0.75)
    img[BG] = corsi(BG, 7, 0.66, 0.08, 1.05)
    img[RT] = pt.texture(RT, 256, 9, 7, 8, 0.56, 0.13, 1.2)
    for a in (GR, BA, BG):
        img[a + "_s"] = img[a]
    return img


for _a in (GR, BA, BG):                                     # le pietre in fuori: stessa pietra, ma col verso delle facce ricalcolato
    kit.COLORS[_a + "_s"], kit.TILE[_a + "_s"] = kit.COLORS[_a], 2.0

if __name__ == "__main__":
    main()
