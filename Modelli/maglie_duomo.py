"""
Duomo di Maglie, collegiata di San Nicola: facciata ondulata del Settecento a due ordini, transetto, campanile del 1686-1690 alto 47 m.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/maglie_duomo.blend --python Modelli/maglie_duomo.py [-- bozza]
    blender -b Modelli/maglie_duomo.blend --python Tools/blender_landmark.py -- esporta

Misure: sette foto della facciata e cinque del campanile risolte insieme (Tools/sorgenti/maglie_duomo/misure.json); tetti e retro dalle ortofoto
2019 e 2023, altezze controllate sulla carta tecnica regionale. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z dal sagrato (che sta 0,45 sopra la strada), d sporgenza dal muro del portale.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, dentelli, lato, prisma, quattro  # noqa: E402
from galatone_crocifisso import ricciolo as rotolo  # noqa: E402
from kit import ball, box, disc, half_disc, lathe, tube  # noqa: E402
from scultura import arco, arco_muro, chiocciola, curva, lastra, nastro, posa  # noqa: E402

ID = "maglie_duomo"
SOGLIA = 0.45
_P = kit.P
kit.P = lambda x, z, d: _P(x, z + SOGLIA, d)               # tutte le quote qui sotto partono dal sagrato

M, MA, ME, MB, CO, GO, SC = "mgd_muro", "mgd_muro_alto", "mgd_membri", "mgd_membri_alti", "mgd_cornice", "mgd_gola", "mgd_cornice_scura"
FI, FA, FT, AT, AS = "mgd_ornati", "mgd_ornati_alti", "mgd_ornati_torre", "mgd_attico", "mgd_attico_scuro"
FL, FZ, TT, TO, TC = "mgd_fianco", "mgd_zoccolo", "mgd_terrazza", "mgd_torre", "mgd_torre_cornice"
LE, VE, BU, FE, GL, GR = "mgd_porta", "mgd_vetro", "mgd_buio", "mgd_ferro", "mgd_globo", "mgd_gradino"
VB, VC, VO, BR = "mgd_maiolica_verde", "mgd_maiolica_bianca", "mgd_maiolica_ocra", "mgd_bronzo"
kit.COLORS.update({
    M: (0.90, 0.81, 0.69), MA: (0.90, 0.83, 0.74), ME: (0.90, 0.81, 0.68), MB: (0.89, 0.82, 0.72), CO: (0.82, 0.71, 0.54), GO: (0.62, 0.53, 0.39), SC: (0.40, 0.35, 0.26),
    FI: (0.80, 0.72, 0.59), FA: (0.74, 0.67, 0.55), FT: (0.80, 0.76, 0.69), AT: (0.66, 0.61, 0.53), AS: (0.36, 0.32, 0.27),
    FL: (0.71, 0.64, 0.54), FZ: (0.37, 0.32, 0.26), TT: (0.67, 0.62, 0.54), TO: (0.89, 0.85, 0.78), TC: (0.68, 0.63, 0.55),
    LE: (0.05, 0.22, 0.15), VE: (0.13, 0.20, 0.36), BU: (0.07, 0.06, 0.06), FE: (0.13, 0.14, 0.15), GL: (0.95, 0.94, 0.90), GR: (0.56, 0.51, 0.44),
    VB: (0.14, 0.36, 0.25), VC: (0.86, 0.82, 0.72), VO: (0.66, 0.44, 0.22), BR: (0.30, 0.38, 0.32)})
kit.TILE.update({M: 3.6, MA: 3.6, ME: 2.4, MB: 2.4, CO: 3.0, GO: 3.0, SC: 3.0, FI: 1.5, FA: 1.5, FT: 1.5, AT: 3.0, AS: 3.0, FL: 4.2, FZ: 3.0, TT: 4.0, TO: 3.6, TC: 3.0,
                 LE: 1.5, VE: 1.2, BU: 1.0, FE: 1.0, GL: 1.0, GR: 2.0, VB: 1.0, VC: 1.0, VO: 1.0, BR: 1.0})
A, B = (-10.4, -12.0), (10.4, -12.0)

RIL = 0.12                                                 # sporgenza della lesena sul suo pilastro
FIANCO, FONDO = 10.32, -15.9                               # muro delle navate laterali, attacco del transetto


# ---- la pianta ondulata --------------------------------------------------------------------------------------------------
def scosta(pl, o):
    """linea spezzata (x, d) spostata di o verso chi guarda, con gli angoli a quartabuono."""
    n = []
    for (xa, da), (xb, db) in zip(pl, pl[1:]):
        q = math.hypot(xb - xa, db - da)
        n.append((-(db - da) / q, (xb - xa) / q))
    out = []
    for i, (x, d) in enumerate(pl):
        a, b = n[max(0, i - 1)], n[min(len(n) - 1, i)]
        k = max(0.35, 1 + a[0] * b[0] + a[1] * b[1])
        out.append((x + o * (a[0] + b[0]) / k, d + o * (a[1] + b[1]) / k))
    return out


def lesena(a, b, s0, s1, ril=RIL):
    """punti da mettere sulla linea a -> b per farci sporgere una lesena fra s0 e s1 (metri da a)."""
    q = math.dist(a, b)
    t = ((b[0] - a[0]) / q, (b[1] - a[1]) / q)
    p = lambda s, r: (a[0] + t[0] * s - t[1] * r, a[1] + t[1] * s + t[0] * r)
    return [p(s0, 0), p(s0, ril), p(s1, ril), p(s1, 0)]


def incrocio(a, b, c, e):
    x1, y1, x2, y2, x3, y3, x4, y4 = *a, *b, *c, *e
    k = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / ((x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4))
    return (x1 + k * (x2 - x1), y1 + k * (y2 - y1))


# metà destra, primo ordine: cuneo ai lati del portale (P4 + P3), campata diritta, pilastro P2, campata concava, pilastro d'angolo P1
A4, AP, A3 = (2.20, 0.10), (3.34, 0.74), (4.54, 0.30)
L4, L3 = lesena(A4, AP, 0.32, 0.99), lesena(AP, A3, 0.21, 0.93)
A2, F2, A2B = (6.40, 0.27), (7.40, 0.40), (7.60, 0.30)
L2 = lesena(A2, F2, 0.10, 0.92)
CONCA = [(7.62, 0.22), (7.80, 0.10), (8.02, 0.00), (8.28, -0.06), (8.54, -0.06), (8.82, 0.01), (9.08, 0.13), (9.28, 0.27), (9.38, 0.38)]
A1, A1B = (9.42, 0.46), (10.10, -0.02)
L1 = lesena(A1, A1B, 0.27, 0.83)
ANG, RIT = (10.18, 0.08), (10.45, -0.34)
CUNEO = [(2.20, 0.0), A4, *L4, AP, *L3, A3, (4.54, 0.20)]
CUNEO_LISCIO = [(2.20, 0.0), A4, L4[0], L4[1], incrocio(L4[1], L4[2], L3[1], L3[2]), L3[2], L3[3], A3, (4.54, 0.20)]
ALA = [(6.40, 0.20), A2, *L2, F2, A2B, *CONCA, A1, L1[0], L1[1], ANG, RIT, (FIANCO, -0.41)]
FACCE = [(A4, L4[0], 0), (L4[1], L4[2], 1), (L3[1], L3[2], 1), (L3[3], A3, 0), (A2, L2[0], 0), (L2[1], L2[2], 1), (F2, A2B, 0), (A1, L1[0], 0), (L1[1], ANG, 1), (ANG, RIT, 1)]
# secondo ordine
U4, UP, U3 = (2.33, 0.04), (3.36, 0.48), (4.58, -0.14)
UL4, UL3 = lesena(U4, UP, 0.26, 0.82, 0.10), lesena(UP, U3, 0.30, 1.00, 0.10)
UCUNEO = [(2.33, 0.0), U4, *UL4, UP, *UL3, U3, (4.72, -0.42), (4.55, -0.48)]
UCUNEO_LISCIO = [(2.33, 0.0), U4, UL4[0], UL4[1], UL4[2], UL3[1], UL3[2], UL3[3], U3, (4.72, -0.42), (4.55, -0.48)]
UFACCE = [(U4, UL4[0], 0), (UL4[1], UL4[2], 1), (UL3[1], UL3[2], 1), (UL3[3], U3, 0), (U3, (4.72, -0.42), 0)]


def lati(pl, s):
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def intera(mezza):
    return [(-x, d) for x, d in mezza[::-1]] + list(mezza)


def corsa(mat, pl, prof, dietro=-0.25):
    """modanatura che segue la pianta pl: prof = [(sporgenza, z)] dal basso in alto. Un solido chiuso, senza sovrapposizioni agli angoli."""
    giro = list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]
    n, v, f = len(giro), [], []
    linee = [scosta(pl, o) for o, z in giro]
    for i in range(len(pl)):
        v += [kit.P(linee[j][i][0], giro[j][1], linee[j][i][1]) for j in range(n)]
    for i in range(len(pl) - 1):
        f += [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for j in range(n)]
    kit.add(mat, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]])


def su_faccia(p, q, s=1):
    """porta il piano di lavoro sulla faccia p -> q della pianta (specchiata se s = -1): x = 0 in mezzo. Rende mezza larghezza e piano di prima."""
    if s < 0:
        p, q = (-q[0], q[1]), (-p[0], p[1])
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    ln = math.dist(p, q)
    tx, td, mx, md = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    kit.frame[:] = [cx + mx * ux + md * nx, cy + mx * uy + md * ny, tx * ux + td * nx, tx * uy + td * ny, -td * ux + tx * nx, -td * uy + tx * ny]
    return ln / 2, prima


def anello(mat, dentro, fuori, prof):
    """mostra attorno a un vano: dentro e fuori sono due contorni con gli stessi punti, prof = [(t, d)] con t da 0 (vano) a 1 (bordo)."""
    n, m, v = len(dentro), len(prof), []
    for (xa, za), (xb, zb) in zip(dentro, fuori):
        v += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, d) for t, d in prof]
    kit.add(mat, v, [[i * m + k, ((i + 1) % n) * m + k, ((i + 1) % n) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n) for k in range(m)])


def muro_forato(mat, x0, x1, z0, z1, foro, d0, d1):
    """muro rettangolare con un vano di qualunque forma (a stella rispetto al suo centro), in un solido solo."""
    cx, cz = sum(p[0] for p in foro) / len(foro), sum(p[1] for p in foro) / len(foro)
    ang = lambda p: math.atan2(p[1] - cz, p[0] - cx)
    bordo = sorted(foro, key=ang)
    fuori = []
    for x, z in bordo:
        k = min((q - c) / e for e, c, lim in ((x - cx, cx, (x0, x1)), (z - cz, cz, (z0, z1))) for q in lim if abs(e) > 1e-9 and (q - c) / e > 0)
        fuori.append((cx + (x - cx) * k, cz + (z - cz) * k))
    giro = [(ang(p), p, q) for p, q in zip(bordo, fuori)]
    for c in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
        a = ang(c)
        if min(abs(a - g[0]) for g in giro) < 1e-6:
            continue
        i = next((i for i, g in enumerate(giro) if g[0] > a), 0)
        (a0, p0, _), (a1, p1, _) = giro[i - 1], giro[i]
        ca, sa = math.cos(a), math.sin(a)
        p = incrocio(p0, p1, (cx, cz), (cx + ca, cz + sa))
        giro = sorted(giro + [(a, p, c)])
    n, v = len(giro), []
    for _, p, q in giro:
        v += [kit.P(*p, d0), kit.P(*q, d0), kit.P(*q, d1), kit.P(*p, d1)]
    kit.add(mat, v, [[4 * i + k, 4 * ((i + 1) % n) + k, 4 * ((i + 1) % n) + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n) for k in range(4)])


def specchia(mezzo, c=0.0):
    """contorno intero da mezzo contorno [(x, z)] dall'alto in basso, x >= 0."""
    return [(c + x, z) for x, z in mezzo] + [(c - x, z) for x, z in mezzo[::-1] if x > 1e-6]


def ricciolo(mat, x, z, r, d0, d1, s, d=0.05):
    """rotolo di pietra; quelli piccoli, che si vedono da lontano, con metà delle facce."""
    if r > 0.125:
        return rotolo(mat, x, z, r, d0, d1, s, d)
    disc(mat, x, z, r, d0, d1, seg=9)
    raggi = [r * (1 - 0.80 * i / 8) for i in range(9)]
    nastro(mat, [(x + s * q * math.cos(2 * math.pi * i / 8), z - q * math.sin(2 * math.pi * i / 8)) for i, q in enumerate(raggi)], [0.28 * r * (1.1 - 0.08 * i) for i in range(9)], d1, d1 + d)


# ---- ornati --------------------------------------------------------------------------------------------------------------
def capitello(B_, mat, h, z0, alto, grande):
    """capitello rococò: collarino, campana, scudo ovale fra foglie, volute agli angoli, abaco."""
    w = 2 * h
    kit.wedge(mat, -h - 0.05, h + 0.05, [(-0.05, z0 - 0.05), (0.04, z0 - 0.05), (0.06, z0), (0.04, z0 + 0.05), (-0.05, z0 + 0.05)])
    zt, r = z0 + alto, 0.17 * alto
    prisma(mat, [(-h, z0 + 0.04), (h, z0 + 0.04), (h + 0.02, zt - 0.32 * alto), (h + 0.09, zt - 0.10), (-h - 0.09, zt - 0.10), (-h - 0.02, zt - 0.32 * alto)], -0.05, 0.05)
    box(mat, -h - 0.12, h + 0.12, zt - 0.11, zt - 0.06, -0.05, 0.13)
    box(mat, -h - 0.16, h + 0.16, zt - 0.06, zt, -0.05, 0.18)
    if not grande:
        ricciolo(mat, 0.0, zt - 0.11 - r, r, 0.0, 0.13, 1, 0.05)
        ricciolo(mat, 0.0, zt - 0.11 - 2.7 * r, 0.6 * r, 0.0, 0.11, -1, 0.04)
        posa(mat, B_["acanto"], 0.0, z0 + 0.27 * alto, 0.05, w * 0.9)
        return
    for s in (-1, 1):
        ricciolo(mat, s * (h - 0.02), zt - 0.11 - r, r, 0.0, 0.17, -s, 0.05)
        ricciolo(mat, s * (h - 0.05), zt - 0.11 - 2.6 * r, 0.55 * r, 0.0, 0.13, s, 0.04)
        posa(mat, B_["alloro"], s * (h - 0.05), z0 + 0.20 * alto, 0.05, 0.50 * alto / 0.68, s, giro=s * 0.5)
        ricciolo(mat, s * 0.10, z0 + 0.13 * alto, 0.05, 0.02, 0.11, s, 0.03)
    zc, a, b = z0 + 0.46 * alto, 0.150 * alto / 0.68, 0.185 * alto / 0.68     # scudo convesso nella sua cornice
    ov = lambda k, n=14: [(k * a * math.cos(2 * math.pi * i / n), zc + k * b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    anello(mat, ov(1.0), ov(1.34), [(0, 0.05), (0, 0.13), (0.5, 0.16), (1, 0.12), (1, 0.05)])
    v = [kit.P(x, z, d) for k, d in ((1.0, 0.09), (0.72, 0.14), (0.36, 0.165)) for x, z in ov(k)]
    kit.add(mat, v + [kit.P(x, z, 0.03) for x, z in ov(1.0)], [[14 * j + i, 14 * j + (i + 1) % 14, 14 * j + 14 + (i + 1) % 14, 14 * j + 14 + i] for j in (0, 1) for i in range(14)]
            + [list(range(28, 42)), list(range(42, 56))[::-1]] + [[42 + i, 42 + (i + 1) % 14, (i + 1) % 14, i] for i in range(14)])
    for k in range(8):
        t = math.pi * (k + 0.5) / 4
        posa(mat, B_["alloro"], a * 1.62 * math.cos(t), zc + b * 1.55 * math.sin(t), 0.05, 0.42 * alto / 0.68, giro=t - math.pi / 2)
    posa(mat, B_["conchiglia"], 0.0, zt - 0.10, 0.10, 0.36 * alto / 0.68)


def calata(B_, mat, z, lungo, k, d=0.0):
    """festoncino che pende sotto il capitello: ricciolini, bocciolo, foglie e campanella."""
    for s in (-1, 1):
        ricciolo(mat, s * 0.075 * k, z - 0.10 * k, 0.065 * k, d, d + 0.09, -s, 0.03)
        posa(mat, B_["alloro"], s * 0.07 * k, z - lungo * 0.62, d, 0.52 * k, s, giro=s * 0.6 + math.pi)
    ball(mat, 0.0, z - lungo * 0.36, d + 0.03, 0.085 * k, seg=6)
    posa(mat, B_["fiore"], 0.0, z - lungo * 0.48, d, 0.50 * k)
    lathe(mat, 0.0, d + 0.03, z - lungo, [(0.0, 0.055 * k), (0.05 * k, 0.075 * k), (0.12 * k, 0.045 * k), (0.20 * k, 0.02)], seg=6)


def base(pl):
    """zoccolo a due corsi e base attica delle lesene."""
    corsa(ME, pl, [(0.10, 0.0), (0.10, 0.62), (0.03, 0.62)])
    corsa(ME, pl, [(0.03, 0.60), (0.10, 0.62), (0.13, 0.67), (0.13, 0.73), (0.09, 0.77), (0.05, 0.80), (0.05, 0.86), (0.08, 0.88), (0.08, 0.93), (0.03, 0.97), (0.0, 0.99)])


ARCHITRAVE = [(0.03, 6.98), (0.03, 7.14), (0.06, 7.15), (0.06, 7.31), (0.10, 7.32), (0.16, 7.42), (0.18, 7.42), (0.18, 7.49), (0.0, 7.52)]
SOTTOCORNICE = [(0.03, 7.86), (0.05, 7.92), (0.11, 7.96), (0.11, 8.01), (0.15, 8.03), (0.22, 8.12), (0.24, 8.12), (0.24, 8.17), (0.30, 8.20), (0.38, 8.28), (0.40, 8.28), (0.40, 8.32), (0.45, 8.34)]
GOCCIOLATOIO = [(0.50, 8.31), (0.52, 8.31), (0.52, 8.43), (0.56, 8.45)]
GOLA = [(0.57, 8.44), (0.59, 8.48), (0.66, 8.56), (0.70, 8.62), (0.70, 8.69), (0.10, 8.80)]


# ---- primo ordine --------------------------------------------------------------------------------------------------------
PORTONE = [(0.0, 4.50), (0.22, 4.48), (0.44, 4.42), (0.62, 4.33), (0.78, 4.20), (0.87, 4.08), (0.90, 4.02), (1.0, 4.00), (1.0, 2.6), (1.0, 0.13)]
PORTONE_F = [(0.0, 4.97), (0.30, 4.95), (0.60, 4.87), (0.85, 4.74), (1.05, 4.58), (1.14, 4.47), (1.20, 4.42), (1.47, 4.42), (1.47, 2.6), (1.47, 0.13)]
PORTINA = [(0.0, 2.43), (0.12, 2.42), (0.24, 2.37), (0.31, 2.29), (0.37, 2.26), (0.37, 1.2), (0.37, 0.12)]
PORTINA_F = [(0.0, 2.70), (0.17, 2.68), (0.33, 2.61), (0.42, 2.50), (0.57, 2.48), (0.57, 1.2), (0.57, 0.12)]
FINESTRA = [(0.0, 6.24), (0.16, 6.21), (0.29, 6.10), (0.33, 5.98), (0.35, 5.90), (0.46, 5.85), (0.50, 5.78), (0.50, 4.93), (0.44, 4.86), (0.34, 4.76), (0.29, 4.60), (0.16, 4.47), (0.0, 4.43)]
FINESTRA_F = [(0.0, 6.55), (0.23, 6.50), (0.42, 6.33), (0.49, 6.18), (0.54, 6.10), (0.70, 6.05), (0.80, 5.93), (0.80, 4.86), (0.74, 4.74), (0.58, 4.60), (0.50, 4.40), (0.28, 4.19), (0.0, 4.12)]
CP = 5.42                                                  # asse delle campate laterali


def primo_ordine(S, B_, sol):
    sol(True)
    muro_forato(M, -2.20, 2.20, 0.0, 8.5, specchia(PORTONE), -0.95, 0.0)
    for s in (-1, 1):
        for pl in (CUNEO, ALA[:-1]):
            q = lati(pl, s)
            lastra(M, q + [(q[-1][0], -1.0), (q[0][0], -1.0)], 0.0, 8.5)
        c = s * CP
        a, b = X(s, 4.54, 6.40)
        muro_forato(M, a, b, 0.0, 3.4, specchia(PORTINA, c), -0.75, 0.20)
        muro_forato(M, a, b, 3.4, 8.5, specchia(FINESTRA, c), -0.75, 0.20)
    sol(False)
    tutta = intera([(0.0, 0.0), *CUNEO, *ALA])[::1]
    tutta = [p for i, p in enumerate(tutta) if i == 0 or math.dist(p, tutta[i - 1]) > 1e-6]
    liscia = intera([(0.0, 0.0), *CUNEO_LISCIO, *ALA])
    liscia = [p for i, p in enumerate(liscia) if i == 0 or math.dist(p, liscia[i - 1]) > 1e-6]
    corsa(ME, tutta, [(0.0, 6.25), (0.03, 6.26), (0.03, 6.34), (0.0, 6.35)])
    corsa(ME, tutta, ARCHITRAVE)
    corsa(CO, tutta, SOTTOCORNICE[:7])
    corsa(CO, liscia, SOTTOCORNICE[6:])
    corsa(ME, liscia, GOCCIOLATOIO)
    corsa(SC, liscia, GOLA, -0.4)
    for s in (-1, 1):
        base(lati([(1.52, 0.0), *CUNEO, (CP - 0.60, 0.20)], s))
        base(lati([(CP + 0.60, 0.20), *ALA], s))
        for p, q, grande in FACCE:
            h, prima = su_faccia(p, q, s)
            capitello(B_, FI, h, 6.30, 0.70, grande and h > 0.24)
            calata(B_, FI, 6.26, 0.66 if grande else 0.60, 1.25 if grande else 0.85, 0.0)
            kit.frame[:] = prima
        campata(B_, s)
        drappo(S, B_, s)
    portale(S, B_)


def campata(B_, s):
    """porticina con la cimasa a specchio e finestra mistilinea."""
    c, d = s * CP, 0.20
    box(LE, c - 0.40, c + 0.40, 0.12, 2.5, d - 0.42, d - 0.36)
    box(BU, c - 0.008, c + 0.008, 0.12, 2.42, d - 0.36, d - 0.355)
    for z0, z1 in ((0.30, 1.05), (1.20, 2.10)):
        for q in (-1, 1):
            box(LE, *sorted((c + q * 0.06, c + q * 0.31)), z0, z1, d - 0.36, d - 0.335)
    box(GR, c - 0.60, c + 0.60, 0.0, 0.12, d - 0.45, d + 0.14)
    anello(ME, specchia(PORTINA, c), specchia(PORTINA_F, c), [(0.0, d - 0.10), (0.0, d + 0.07), (0.35, d + 0.07), (0.38, d + 0.11), (0.75, d + 0.11), (0.80, d + 0.15), (1.0, d + 0.15), (1.0, d - 0.05)])
    # cornice ad arco, volute e specchio ovale fra le foglie
    linea = [(-0.80, 2.56), (-0.55, 2.58), (-0.40, 2.66), (-0.20, 2.76), (0.0, 2.80), (0.20, 2.76), (0.40, 2.66), (0.55, 2.58), (0.80, 2.56)]
    for m, dz, l, e in ((ME, 0.0, 0.09, 0.20), (CO, 0.07, 0.07, 0.28)):
        nastro(m, [(c + x * (1 + dz), z + dz) for x, z in linea], l, d - 0.05, d + e)
    for q in (-1, 1):
        ricciolo(FI, c + q * 0.66, 2.40, 0.10, d - 0.02, d + 0.14, q, 0.04)
        ricciolo(FI, c + q * 0.33, 2.84, 0.12, d - 0.02, d + 0.17, -q, 0.05)
        ricciolo(FI, c + q * 0.35, 3.18, 0.10, d - 0.02, d + 0.14, q, 0.04)
        posa(FI, B_["alloro"], c + q * 0.44, 3.00, d, 0.70, q, giro=-q * 0.5)
        posa(FI, B_["alloro"], c + q * 0.18, 3.36, d + 0.02, 0.55, q, giro=-q * 0.4)
    ov = lambda k, n=16: [(c + k * 0.23 * math.cos(2 * math.pi * i / n), 3.08 + k * 0.20 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    prisma(FI, ov(1.05), d - 0.02, d + 0.07)
    anello(FI, ov(1.0), ov(1.45), [(0, d), (0, d + 0.13), (0.5, d + 0.17), (1, d + 0.11), (1, d)])
    posa(FI, B_["conchiglia"], c, 3.40, d + 0.05, 0.42)
    prisma(FI, [(c - 0.09, 2.30), (c + 0.09, 2.30), (c + 0.14, 2.74), (c - 0.14, 2.74)], d, d + 0.24)
    # finestra: vetro, telaio, mostra a gola con le punte
    box(VE, c - 0.56, c + 0.56, 4.35, 6.32, d - 0.42, d - 0.38)
    for x in (-0.17, 0.17):
        box(FE, c + x - 0.015, c + x + 0.015, 4.40, 6.25, d - 0.38, d - 0.35)
    for z in (4.95, 5.40, 5.85):
        box(FE, c - 0.50, c + 0.50, z - 0.015, z + 0.015, d - 0.38, d - 0.35)
    anello(ME, specchia(FINESTRA, c), specchia(FINESTRA_F, c), [(0.0, d - 0.30), (0.0, d + 0.05), (0.20, d + 0.09), (0.45, d + 0.05), (0.55, d + 0.12), (0.85, d + 0.17), (1.0, d + 0.13), (1.0, d - 0.05)])
    posa(FI, B_["conchiglia"], c, 6.60, d + 0.10, 0.40)
    for q in (-1, 1):
        ricciolo(ME, c + q * 0.74, 4.70, 0.09, d - 0.02, d + 0.16, q, 0.03)
        ricciolo(ME, c + q * 0.74, 6.02, 0.08, d - 0.02, d + 0.16, -q, 0.03)


def portale(S, B_):
    """portone verde, mostra a orecchie, cornice ad arco spezzata dai riccioli, putti, stemma coi tre anelli."""
    box(LE, -1.05, 1.05, 0.13, 4.60, -0.50, -0.44)
    box(GR, -1.05, 1.05, 0.0, 0.13, -0.5, 0.10)
    box(BU, -0.01, 0.01, 0.13, 4.50, -0.44, -0.435)
    for q in (-1, 1):
        for z0, z1 in ((0.20, 0.62), (0.68, 2.20), (2.26, 3.30), (3.36, 4.05)):
            box(LE, *sorted((q * 0.04, q * 0.96)), z0, z1, -0.44, -0.42)
    for x in (-0.52, 0.52):
        box(BU, x - 0.006, x + 0.006, 0.13, 2.23, -0.42, -0.415)
    box(BU, -0.52, 0.52, 2.224, 2.236, -0.42, -0.415)
    prof = [(0.0, -0.40), (0.0, 0.05), (0.22, 0.05), (0.26, 0.09), (0.52, 0.09), (0.57, 0.13), (0.78, 0.13), (0.84, 0.19), (1.0, 0.19), (1.0, -0.05)]
    anello(ME, specchia(PORTONE), specchia(PORTONE_F), prof)
    arco_ = [(1.86, 4.68), (1.42, 4.68), (1.30, 4.73), (1.12, 4.88), (0.88, 5.01), (0.60, 5.10), (0.30, 5.14)]
    linea = [(-x, z) for x, z in arco_] + [(0.0, 5.15)] + arco_[::-1]
    prisma(M, [(x * 0.94, z) for x, z in linea[::-1]] + [(-1.72, 4.45), (-1.45, 4.40), (1.45, 4.40), (1.72, 4.45)], -0.02, 0.10)
    for m, dz, l, e in ((ME, -0.02, 0.09, 0.22), (ME, 0.06, 0.08, 0.32), (CO, 0.14, 0.09, 0.40), (GO, 0.215, 0.06, 0.45)):
        nastro(m, [(x * (1 + 0.12 * dz), z + dz) for x, z in linea], l, -0.05, e)
    # chiave: palma rovesciata fra due volute, poi foglie e riccioli fino alla cimasa
    for q in (-1, 1):
        ricciolo(FI, q * 0.33, 4.42, 0.13, -0.1, 0.44, q, 0.05)
        ricciolo(FI, q * 0.24, 4.72, 0.12, 0.0, 0.48, -q, 0.05)
        ricciolo(FI, q * 0.17, 5.02, 0.13, 0.1, 0.54, q, 0.05)
        ricciolo(FI, q * 0.10, 5.34, 0.08, 0.1, 0.50, -q, 0.04)
        posa(FI, B_["alloro"], q * 0.12, 4.50, 0.30, 0.80, q, giro=math.pi + q * 0.3)
    prisma(FI, [(-0.10, 4.30), (0.10, 4.30), (0.17, 4.60), (0.10, 5.25), (-0.10, 5.25), (-0.17, 4.60)], -0.05, 0.42)
    posa(FI, B_["acanto"], 0.0, 4.62, 0.40, 0.42, 1, giro=math.pi)
    posa(FI, B_["conchiglia"], 0.0, 5.10, 0.44, 0.45)
    # cimasa a gradini sotto lo stemma
    for x0, z0, z1, e in ((0.58, 5.36, 5.47, 0.24), (0.46, 5.47, 5.56, 0.28), (0.40, 5.56, 5.62, 0.33)):
        box(ME, -x0, x0, z0, z1, -0.05, e)
    for q in (-1, 1):
        ricciolo(ME, q * 0.52, 5.52, 0.08, -0.02, 0.26, q, 0.03)
        # rampa spezzata con la voluta e il putto seduto
        rampa = curva([(q * 1.82, 4.94), (q * 1.58, 5.02), (q * 1.42, 5.20), (q * 1.33, 5.44), (q * 1.18, 5.56)], 4)
        prisma(M, [(q * 1.80, 4.90)] + [(x, z - 0.03) for x, z in rampa[4:]] + [(q * 1.05, 5.46), (q * 1.02, 4.98)], -0.02, 0.20)
        nastro(ME, rampa, 0.10, -0.03, 0.32)
        ricciolo(ME, q * 1.17, 5.47, 0.13, -0.02, 0.34, -q, 0.05)
        posa(FI, S["putto"], q * 1.46, 5.28, 0.14, 0.74, -q)
        posa(FI, B_["conchiglia"], q * 0.80, 5.50, 0.26, 0.85, q, giro=-q * 0.25)     # conchiglie a ventaglio
        ricciolo(FI, q * 0.58, 5.40, 0.11, 0.02, 0.40, q, 0.04)
        ricciolo(FI, q * 1.02, 5.36, 0.11, 0.02, 0.38, -q, 0.04)
        # volute lungo gli stipiti: in alto, a metà e la grande spirale sulla base
        ricciolo(FI, q * 1.63, 4.40, 0.16, -0.02, 0.18, q, 0.05)
        nastro(FI, curva([(q * 1.76, 4.30), (q * 1.66, 4.12), (q * 1.56, 4.05), (q * 1.52, 3.85)], 4), 0.09, -0.02, 0.14)
        ricciolo(FI, q * 1.58, 2.62, 0.09, -0.02, 0.14, q, 0.04)
        nastro(FI, curva([(q * 1.66, 2.78), (q * 1.56, 2.74), (q * 1.52, 2.62), (q * 1.52, 2.42)], 3), 0.06, -0.02, 0.12)
        disc(FI, q * 1.80, 1.36, 0.27, -0.02, 0.12, seg=18)
        chiocciola(FI, q * 1.80, 1.36, 0.27, 0.12, 0.21, s=-q, giri=2.1, spesso=0.24)
        posa(FI, B_["alloro"], q * 2.05, 1.38, 0.0, 0.90, q, giro=math.pi * 0.5 * q)
        posa(FI, B_["alloro"], q * 1.60, 1.10, 0.04, 0.80, -q, giro=math.pi * 0.8)
        box(ME, *sorted((q * 1.52, q * 1.98)), 0.97, 1.06, -0.02, 0.10)
        # piedritto della mostra
        box(ME, *sorted((q * 0.99, q * 1.50)), 0.0, 0.62, -0.35, 0.23)
        lampada(q)
    # stemma: corona, scudo coi tre anelli intrecciati, putti ritti ai lati, mensola a cartoccio
    posa(FI, S["stemma"], 0.0, 6.20, 0.05, 0.98)
    ov = [(0.17 * math.cos(2 * math.pi * i / 16), 6.13 + 0.21 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    prisma(FI, ov, 0.05, 0.19)
    for x, z in ((0.0, 6.18), (-0.055, 6.10), (0.055, 6.10)):
        arco(ME, x, z, 0.075, 0.075, 0.022, 0.18, 0.215, n=14, t1=2 * math.pi)
    for q in (-1, 1):
        posa(FI, S["putto"], q * 0.40, 6.02, 0.08, 0.62, -q)
        ricciolo(FI, q * 0.31, 5.86, 0.10, 0.0, 0.20, q, 0.04)
        ricciolo(FI, q * 0.15, 5.70, 0.08, 0.0, 0.24, -q, 0.04)


def lampada(s):
    """braccio di ferro a tre globi sulla lesena vicina al portale; a sinistra, sotto, la croce di bronzo."""
    h, prima = su_faccia(L4[1], L4[2], s)
    prisma(FE, [(-0.14, 2.72), (0.14, 2.72), (0.17, 2.55), (0.0, 2.38), (-0.17, 2.55)], 0.0, 0.08)
    for x, d in ((-0.36, 0.28), (0.0, 0.42), (0.36, 0.28)):
        tube(FE, (0.0, 2.50, 0.05), (x * 0.8, 2.52, d), 0.022, seg=4)
        tube(FE, (x * 0.8, 2.52, d), (x, 2.72, d), 0.018, seg=4)
        lathe(FE, x, d, 2.72, [(0.0, 0.03), (0.04, 0.09), (0.07, 0.07)], seg=8)
        ball(GL, x, 2.89, d, 0.125, seg=12)
    for q in (-1, 1):
        ricciolo(FE, q * 0.20, 2.50, 0.08, 0.10, 0.14, q, 0.02)
    if s < 0:
        box(FE, -0.05, 0.05, 1.40, 2.26, 0.0, 0.05)
        box(FE, -0.25, 0.25, 1.94, 2.04, 0.0, 0.05)
        arco(BR, 0.0, 1.99, 0.19, 0.19, 0.05, 0.0, 0.04, n=16, t1=2 * math.pi)
        for x, z in ((-0.25, 1.99), (0.25, 1.99), (0.0, 2.26)):
            disc(BR, x, z, 0.065, 0.0, 0.06, seg=8)
    kit.frame[:] = prima


def drappo(S, B_, s):
    """campata concava: baldacchino a lambrecchini, telo annodato ai lati, stemma, fiocco, testina alata e cartella ovale."""
    h, prima = su_faccia((7.60, 0.33), (9.40, 0.43), s)
    # baldacchino ad arco: calotta, orlo e pendoni
    n = 12
    zc = lambda x: 6.62 + 0.13 * math.cos(math.pi / 2 * x / 0.80)
    dd = lambda x: 0.10 + 0.13 * math.cos(math.pi / 2 * x / 0.80)
    xs = [-0.80 + 1.60 * i / n for i in range(n + 1)]
    for m, o, z0, z1 in ((FI, 0.05, 0.0, 0.07), (FI, 0.0, 0.07, 0.13)):
        lastra_curva(m, [(x * (1 + o * 0.7), zc(x) + z0, zc(x) + z1, dd(x) + o) for x in xs], -0.60)
    for i in range(11):
        x = -0.72 + 1.44 * i / 10
        z = zc(x)
        prisma(FI, [(x - 0.052, z + 0.02), (x - 0.052, z - 0.13), (x - 0.026, z - 0.17), (x + 0.026, z - 0.17), (x + 0.052, z - 0.13), (x + 0.052, z + 0.02)], dd(x) - 0.07, dd(x) + 0.01)
    for q in (-1, 1):
        nastro(FI, curva([(q * 0.82, 6.72), (q * 0.58, 6.86), (q * 0.36, 6.92), (q * 0.22, 7.02)], 4), 0.09, -0.40, 0.16)
        ricciolo(FI, q * 0.40, 7.00, 0.09, -0.40, 0.16, q, 0.04)
        ricciolo(FI, q * 0.19, 7.12, 0.08, -0.40, 0.17, -q, 0.04)
    ball(FI, 0.0, 6.98, 0.06, 0.14, seg=9)
    posa(FI, B_["conchiglia"], 0.0, 7.10, 0.02, 0.55)
    # telo liscio: bordo in basso a sacco, arrotolato; nodi e code ai lati
    orlo = curva([(-0.66, 5.70), (-0.62, 5.46), (-0.53, 5.25), (-0.38, 5.07), (-0.20, 4.97), (0.0, 4.94), (0.20, 4.97), (0.38, 5.07), (0.53, 5.25), (0.62, 5.46), (0.66, 5.70)], 3)
    prisma(FI, [(-0.66, 6.60)] + orlo + [(0.66, 6.60)], -0.50, -0.02)
    nastro(FI, orlo, 0.09, -0.40, 0.05)
    for q in (-1, 1):
        lathe(FI, q * 0.67, -0.05, 5.42, [(0.0, 0.13), (0.10, 0.125), (0.35, 0.095), (0.70, 0.055), (0.78, 0.045)], seg=12, folds=(5, 0.22, 0.78))
        for a in (-0.9, -0.3, 0.3, 0.9):
            tube(FI, (q * 0.67, 6.20, -0.02), (q * 0.67 + 0.17 * math.sin(a), 6.22 + 0.17 * math.cos(a), 0.05), 0.035, 0.060, seg=6)
        ball(FI, q * 0.67, 6.20, 0.02, 0.065, seg=7)
    posa(FI, S["scudetto"], 0.04, 5.98, 0.0, 0.62)
    # fiocco sotto il telo
    lathe(FI, 0.05, -0.18, 4.70, [(0.0, 0.07), (0.05, 0.075), (0.09, 0.06), (0.30, 0.16)], seg=10, folds=(5, 0.18, 0.30))
    lathe(FI, 0.05, -0.18, 4.50, [(0.0, 0.07), (0.08, 0.055), (0.17, 0.045), (0.20, 0.07)], seg=8)
    posa(FI, S["testina"], 0.05, 4.16, -0.26, 0.92, s)
    # cartella ovale in cornice di volute
    ov = lambda a, b, n=20: [(0.03 + a * math.cos(2 * math.pi * i / n), 3.57 + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    prisma(MA, ov(0.42, 0.30), -0.50, -0.24)
    anello(FI, ov(0.40, 0.29), ov(0.56, 0.40), [(0, -0.40), (0, -0.20), (0.35, -0.14), (0.7, -0.17), (1, -0.24), (1, -0.45)])
    for qx in (-1, 1):
        for qz in (-1, 1):
            ricciolo(FI, 0.03 + qx * 0.50, 3.57 + qz * 0.24, 0.10, -0.45, -0.12, qx * qz, 0.04)
            ricciolo(FI, 0.03 + qx * 0.20, 3.57 + qz * 0.40, 0.08, -0.45, -0.12, -qx * qz, 0.04)
            posa(FI, B_["alloro"], 0.03 + qx * 0.36, 3.57 + qz * 0.36, -0.22, 0.55, qx, giro=qx * (-0.9 if qz > 0 else -2.2))
        posa(FI, B_["fiore"], 0.03 + qx * 0.62, 3.57, -0.24, 0.55)
    for qz in (-1, 1):
        posa(FI, B_["fiore"], 0.03, 3.57 + qz * 0.41, -0.22, 0.60)
    kit.frame[:] = prima


def lastra_curva(mat, punti, dietro):
    """fascia che segue punti = [(x, z0, z1, d)], piena fino a d = dietro."""
    v = []
    for x, z0, z1, d in punti:
        v += [kit.P(x, z0, dietro), kit.P(x, z0, d), kit.P(x, z1, d), kit.P(x, z1, dietro)]
    m = len(punti)
    kit.add(mat, v, [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(m - 1) for k in range(4)] + [[0, 1, 2, 3], [4 * m - 1, 4 * m - 2, 4 * m - 3, 4 * m - 4]])


# ---- attico e secondo ordine ---------------------------------------------------------------------------------------------
QUADRI = [(0.0, 12.04), (0.20, 12.00), (0.36, 11.87), (0.43, 11.68), (0.46, 11.56), (0.60, 11.52), (0.80, 11.42), (1.02, 11.24), (1.17, 11.01), (1.02, 10.80), (0.80, 10.63),
          (0.62, 10.55), (0.47, 10.50), (0.44, 10.38), (0.36, 10.24), (0.20, 10.15), (0.0, 10.11)]
QUADRI_F = [(0.0, 12.46), (0.30, 12.39), (0.55, 12.20), (0.64, 12.06), (0.72, 11.98), (0.94, 11.97), (1.12, 11.82), (1.42, 11.48), (1.56, 11.02), (1.42, 10.60), (1.12, 10.46),
            (0.92, 10.44), (0.76, 10.36), (0.68, 10.20), (0.53, 10.04), (0.28, 9.90), (0.0, 9.84)]
ATTICO = [(6.45, 0.10), (6.62, 0.20), (7.28, 0.32), (7.42, 0.24), *CONCA, (9.44, 0.40), (9.68, 0.24), (9.72, 0.29), (10.12, 0.02), (10.30, -0.40), (10.20, -0.45), (10.20, -1.0)]
RAMPA = [(4.70, 14.04), (4.76, 13.42), (4.92, 12.82), (5.22, 12.27), (5.62, 11.90), (6.05, 11.70), (6.45, 11.66), (6.72, 11.74)]


def secondo_ordine(S, B_, sol):
    sol(True)
    muro_forato(MA, -2.33, 2.33, 8.5, 15.5, specchia(QUADRI), -1.3, 0.0)
    for s in (-1, 1):
        q = lati(UCUNEO, s)
        lastra(MA, q + [(q[-1][0], -1.3), (q[0][0], -1.3)], 8.5, 15.5)
    sol(False)
    tutta = intera([(0.0, 0.0), *UCUNEO])
    liscia = intera([(0.0, 0.0), *UCUNEO_LISCIO])
    pulita = lambda pl: [p for i, p in enumerate(pl) if i == 0 or math.dist(p, pl[i - 1]) > 1e-6]
    tutta, liscia = pulita(tutta), pulita(liscia)
    corsa(AS, tutta, [(0.10, 8.6), (0.10, 9.28), (0.13, 9.30)])                            # piedistallo annerito
    corsa(SC, tutta, [(0.13, 9.28), (0.18, 9.31), (0.18, 9.37), (0.05, 9.41), (0.0, 9.41)])
    corsa(MB, tutta, [(0.0, 13.82), (0.03, 13.83), (0.03, 13.92), (0.0, 13.93)])
    corsa(MB, tutta, [(0.03, 14.48), (0.03, 14.62), (0.06, 14.63), (0.06, 14.74), (0.13, 14.82), (0.15, 14.82), (0.15, 14.88), (0.0, 14.90)])
    corsa(CO, tutta, [(0.02, 15.30), (0.06, 15.36), (0.12, 15.40), (0.12, 15.46), (0.20, 15.55), (0.22, 15.55)])
    corsa(CO, liscia, [(0.22, 15.54), (0.22, 15.62), (0.32, 15.66), (0.41, 15.73), (0.41, 15.77), (0.46, 15.79)], -0.8)
    corsa(MB, liscia, [(0.53, 15.76), (0.55, 15.76), (0.55, 15.91), (0.59, 15.93)], -0.9)
    corsa(SC, liscia, [(0.59, 15.92), (0.61, 15.96), (0.65, 16.04), (0.67, 16.11), (0.67, 16.18), (0.10, 16.34)], -1.0)
    for x0, x1, d0, d1 in ((-0.42, 0.42, -0.9, 0.30), *((*X(s, 2.55, 4.55), -1.0, 0.25) for s in (-1, 1))):
        box(GO, x0, x1, 16.25, 16.56, d0, d1)
        box(SC, x0 - 0.05, x1 + 0.05, 16.56, 16.62, d0 - 0.05, d1 + 0.05)
    # risalto in mezzo alla cornice
    box(MB, -0.36, 0.36, 14.90, 15.32, -0.2, 0.06)
    for z0, z1, e, m in ((14.48, 14.74, 0.10, MB), (14.74, 14.89, 0.20, MB), (15.30, 15.55, 0.27, CO), (15.55, 15.77, 0.43, CO), (15.76, 15.92, 0.66, MB), (15.92, 16.18, 0.82, SC)):
        box(m, -0.36 - e * 0.5, 0.36 + e * 0.5, z0, z1, -0.2, e)
    # quadrifoglio: vetrata blu, ferri, mostra, palmetta
    box(VE, -1.25, 1.25, 10.03, 12.13, -0.46, -0.42)
    for x in (-0.44, 0.44):
        box(FE, x - 0.02, x + 0.02, 10.08, 12.08, -0.42, -0.38)
    for z in (10.50, 11.01, 11.54):
        box(FE, -1.18, 1.18, z - 0.02, z + 0.02, -0.42, -0.38)
    anello(MB, specchia(QUADRI), specchia(QUADRI_F), [(0.0, -0.36), (0.0, 0.06), (0.18, 0.12), (0.42, 0.07), (0.52, 0.16), (0.82, 0.24), (1.0, 0.19), (1.0, -0.05)])
    posa(FA, B_["conchiglia"], 0.0, 12.56, 0.16, 0.62)
    for q in (-1, 1):
        ricciolo(FA, q * 0.13, 12.38, 0.09, 0.0, 0.26, q, 0.04)
        for x, z in ((0.98, 11.96), (1.02, 10.42), (0.66, 12.10), (0.68, 10.26)):
            ricciolo(MB, q * x, z, 0.08, 0.0, 0.20, q, 0.03)
    # cartoccio appeso sotto l'architrave
    prisma(FA, [(-0.36, 14.82), (0.36, 14.82), (0.30, 14.30), (0.24, 13.90), (0.10, 13.50), (0.0, 13.40), (-0.10, 13.50), (-0.24, 13.90), (-0.30, 14.30)], -0.02, 0.09)
    for q in (-1, 1):
        for x, z, r, v in ((0.24, 14.63, 0.13, 1), (0.13, 14.33, 0.09, -1), (0.28, 14.17, 0.08, 1), (0.23, 13.77, 0.12, -1), (0.12, 13.53, 0.07, 1)):
            ricciolo(FA, q * x, z, r, 0.0, 0.20, q * v, 0.05)
        posa(FA, B_["alloro"], q * 0.10, 14.53, 0.08, 0.65, q, giro=q * 0.4)
    ball(FA, 0.0, 13.97, 0.10, 0.13, seg=9)
    for s in (-1, 1):
        for p, q, grande in UFACCE:
            h, prima = su_faccia(p, q, s)
            capitello(B_, FA, h, 13.88, 0.60, grande)
            kit.frame[:] = prima
        attico(B_, s, sol)


def attico(B_, s, sol):
    """parapetto ondulato sulle campate d'angolo, pilastrino con la grande spirale, rampa concava con le foglie d'acanto."""
    pl = lati(ATTICO, s)
    sol(True)
    lastra(AT, pl + [(s * 10.0, -1.0), (s * 9.9, -0.45), (s * 9.2, -0.40), (s * 7.7, -0.40), (s * 6.45, -0.30)][::1 if s > 0 else -1] if s > 0 else
           [(s * 6.45, -0.30), (s * 7.7, -0.40), (s * 9.2, -0.40), (s * 9.9, -0.45), (s * 10.0, -1.0)] + pl, 8.6, 10.67)
    linea = curva([(s * x, z) for x, z in RAMPA], 4)
    for (xa, za), (xb, zb) in zip(linea, linea[1:]):
        prisma(MA, [(xa, 8.5), (xb, 8.5), (xb, zb), (xa, za)], -1.10, -0.12)
    prisma(MA, [(s * 4.5, 8.5), (s * 4.75, 8.5), (s * 4.75, 14.0), (s * 4.5, 14.0)], -1.10, -0.12)
    sol(False)
    corsa(AS, pl, [(0.09, 8.6), (0.09, 9.42), (0.12, 9.44)])
    corsa(SC, pl, [(0.12, 9.42), (0.16, 9.46), (0.16, 9.53), (0.0, 9.58)])
    corsa(AT, pl, [(0.0, 10.50), (0.04, 10.54), (0.09, 10.60), (0.09, 10.64)])
    corsa(AS, pl, [(0.17, 10.63), (0.20, 10.68), (0.20, 10.77), (0.0, 10.84)], -0.45)
    # specchiature
    for a, b, k in (((6.62, 0.20), (7.28, 0.32), 0.14), ((9.72, 0.29), (10.12, 0.02), 0.10), ((10.12, 0.02), (10.30, -0.40), 0.10)):
        h, prima = su_faccia(a, b, s)
        giro = [(h - k, 9.72), (h - k, 10.20), (0.0, 10.30), (-h + k, 10.20), (-h + k, 9.72)]
        nastro(AT, giro + giro[:1], 0.045, -0.02, 0.035)
        kit.frame[:] = prima
    # pilastrino e spirale
    h, prima = su_faccia((6.62, 0.20), (7.28, 0.32), s)
    c, zc, r = 0.12 * s, 11.50, 0.50
    sol(True)
    disc(AT, c, zc, r, -1.2, -0.02, seg=20)
    box(AT, -h, h, 10.7, 12.25, -1.3, -0.30)
    sol(False)
    chiocciola(FA, c, zc, r, -0.02, 0.10, s=s, giri=2.3, spesso=0.24)
    ricciolo(FA, c - s * 0.52, 11.14, 0.12, -0.3, 0.05, s, 0.04)
    posa(FA, B_["acanto"], c - s * 0.40, 11.76, 0.0, 0.42, s, giro=s * 0.9)
    for t in (0.5, 1.2, 1.9):
        posa(FA, B_["alloro"], c + s * r * 1.02 * math.cos(t), zc + r * 1.02 * math.sin(t), -0.05, 0.62, giro=(t if s > 0 else math.pi - t) - math.pi / 2)
    box(AT, -h - 0.02, h + 0.06, 12.00, 12.20, -1.3, -0.05)
    box(SC, -h - 0.18, h + 0.20, 12.20, 12.32, -1.4, 0.12)
    prisma(SC, [(-h - 0.18, 12.32), (h + 0.20, 12.32), (h - 0.05, 12.44), (-h + 0.05, 12.44)], -1.3, 0.05)
    kit.frame[:] = prima
    # orlo della rampa e foglie rampanti
    nastro(MB, linea, 0.13, -0.40, 0.02)
    nastro(FA, [(x + s * 0.06, z + 0.09) for x, z in linea], 0.07, -0.34, -0.06)
    lung = [0.0]
    for p, q in zip(linea, linea[1:]):
        lung.append(lung[-1] + math.dist(p, q))
    n = 8
    for i in range(n):
        t = lung[-1] * (i + 0.6) / n
        j = next(j for j in range(1, len(lung)) if lung[j] >= t)
        (xa, za), (xb, zb) = linea[j - 1], linea[j]
        k = (t - lung[j - 1]) / (lung[j] - lung[j - 1])
        x, z, a = xa + (xb - xa) * k, za + (zb - za) * k, math.atan2(zb - za, xb - xa)
        nx, nz = (-math.sin(a), math.cos(a)) if s > 0 else (math.sin(a), -math.cos(a))
        if nz < 0:
            nx, nz = -nx, -nz
        posa(FA, B_["acanto"], x + nx * 0.22, z + nz * 0.22, -0.16, 0.36, s, giro=math.atan2(nz, nx) - math.pi / 2 + s * 0.35)
        ricciolo(FA, x + nx * 0.36 - s * 0.06, z + nz * 0.36 + 0.04, 0.085, -0.30, -0.04, s, 0.03)
    ricciolo(FA, s * 4.86, 14.04, 0.15, -0.35, 0.04, -s, 0.05)


# ---- fianchi, transetto, coro, sagrato -----------------------------------------------------------------------------------
def lesena_fianco(a, b, z0, d=0.14, mat=FL, alta=8.62):
    """lesena dei fianchi: fusto, capitello a due rotoli, tratto di trabeazione che sporge."""
    a, b = sorted((a, b))
    box(mat, a, b, z0, 7.05, -0.1, d)
    box(ME, a - 0.04, b + 0.04, 7.02, 7.10, -0.1, d + 0.05)
    box(ME, a, b, 7.10, 7.26, -0.1, d + 0.06)
    for x, q in ((a + 0.03, 1), (b - 0.03, -1)):
        ricciolo(ME, x, 7.17, 0.13, 0.0, d + 0.12, q, 0.04)
    box(ME, a - 0.10, b + 0.10, 7.28, 7.37, -0.1, d + 0.12)
    box(mat, a, b, 7.37, alta - 0.42, -0.1, d)
    for z, e in ((alta - 0.42, 0.06), (alta - 0.30, 0.14), (alta - 0.18, 0.22)):
        box(ME, a - e, b + e, z, z + 0.12, -0.1, d + e)
    box(SC, a - 0.30, b + 0.30, alta - 0.06, alta + 0.10, -0.2, d + 0.30)


TR, TX, DR = 13.10, 8.80, -30.0                            # transetto: mezza larghezza, filo interno del corpo pieno, fondo
ALTO = 15.85


def corpo(B_, sol):
    P = kit.P
    sol(True)
    box(FL, -FIANCO, FIANCO, 0.0, 8.55, FONDO, -0.95)                                       # navate laterali
    box(FL, -4.45, 4.45, 8.5, 15.35, FONDO - 1.2, -5.6)                                     # navata maggiore
    box(FL, -4.45, 4.45, 8.5, 12.6, -5.7, -1.0)                                            # corpo basso dietro la facciata
    box(FL, -TX, TX, 0.0, ALTO - 0.1, DR, FONDO - 1.1)                                      # crociera
    for s in (-1, 1):
        box(FL, *X(s, TX, TR), 0.0, ALTO - 0.1, DR, FONDO)                                  # testate del transetto
    box(FL, -12.4, 5.5, 0.0, 15.05, -45.5, DR)                                               # coro e sagrestie
    sol(False)
    for x0, x1, z, d0, d1 in ((-FIANCO + 0.1, FIANCO - 0.1, 8.55, FONDO, -1.0), (-4.4, 4.4, 15.35, FONDO - 1.1, -5.7), (-4.4, 4.4, 12.6, -5.7, -1.3), (-TR + 0.1, TR - 0.1, ALTO - 0.1, DR + 0.1, FONDO - 1.1), (-12.3, 5.4, 15.05, -45.4, DR)):
        box(TT, x0, x1, z, z + 0.03, d0, d1)
    for s in (-1, 1):
        t = lambda d: -s * d
        tr = lambda a, b: sorted((t(a), t(b)))
        # parapetto della navata, contrafforti sul tetto delle navatelle
        box(FL, *X(s, 4.25, 4.55), 15.3, 15.62, FONDO - 1.1, -5.6)
        box(SC, *X(s, 4.18, 4.62), 15.62, 15.74, FONDO - 1.1, -5.55)
        for d in (-4.85, -10.9):
            prisma_d(FL, s, [(4.4, 8.5), (10.1, 8.5), (10.1, 9.05), (4.4, 10.6)], d - 0.45, d + 0.45)
            prisma_d(SC, s, [(4.4, 10.6), (10.16, 9.05), (10.16, 9.15), (4.4, 10.72)], d - 0.50, d + 0.50)
        for d in (-8.0, -12.9):                                                       # finestroni della navata, a lunetta
            prima = lato(s, 4.45, 0.0)
            half_disc(BU, t(d), 13.0, 0.85, 0.0, 0.02, seg=12)
            arco(ME, t(d), 13.0, 0.96, 0.96, 0.14, 0.0, 0.07, n=12)
            box(ME, t(d) - 1.0, t(d) + 1.0, 12.88, 13.0, 0.0, 0.10)
            kit.frame[:] = prima
        # fianco delle navatelle
        prima = lato(s, FIANCO, 0.0)
        box(FZ, *tr(-0.3, FONDO), 0.0, 0.62, -0.2, 0.12)
        box(FZ, *tr(-0.3, FONDO), 0.62, 0.94, -0.2, 0.07)
        box(ME, *tr(-0.3, FONDO), 8.20, 8.32, -0.2, 0.10)
        box(SC, *tr(-0.3, FONDO), 8.32, 8.62, -0.3, 0.18)
        for a, b in ((-4.35, -5.35), (-10.4, -11.4)):
            lesena_fianco(t(a), t(b), 0.0)
            box(FZ, *tr(a + 0.08, b - 0.08), 0.0, 0.94, -0.1, 0.24)
        lesena_fianco(t(-15.1), t(FONDO), 0.0)
        box(BU, t(-7.75) - 0.11, t(-7.75) + 0.11, 0.9, 7.3, 0.0, 0.012)                     # canali di gronda incassati
        box(BU, t(-13.2) - 0.09, t(-13.2) + 0.09, 0.9, 7.3, 0.0, 0.012)
        kit.frame[:] = prima
        testata(B_, s)
        # fianco del transetto
        prima = lato(s, TR, 0.0)
        box(FZ, *tr(FONDO, DR), 0.0, 0.94, -0.2, 0.10)
        for a, b in ((FONDO, -17.3), (-19.6, -20.6), (-24.6, -25.6), (-28.8, DR)):
            lesena_fianco(t(a), t(b), 0.0, 0.16)
            box(FL, *tr(a, b), 8.7, ALTO - 0.5, -0.1, 0.12)
        fine = ((FONDO, DR),)
        for a, b in fine:
            box(ME, *tr(a, b), 8.20, 8.34, -0.2, 0.10)
            box(SC, *tr(a, b), 8.34, 8.62, -0.2, 0.18)
        for d in (-22.6,):
            finestrone(t(d), 10.4, 13.6, 0.75)
        for d in (-18.45, -27.2):
            box(BU, t(d) - 0.10, t(d) + 0.10, 8.9, 15.0, 0.0, 0.012)
        box(SC, *tr(FONDO + 0.12, DR - 0.12), ALTO - 0.22, ALTO, -0.35, 0.12)
        kit.frame[:] = prima
    # fianchi e retro del coro
    for s, xw, d0 in ((-1, 12.4, DR), (1, 5.5, DR)):
        prima = lato(s, xw, 0.0)
        t = lambda d: -s * d
        tr = lambda a, b: sorted((t(a), t(b)))
        box(FZ, *tr(d0, -45.6), 0.0, 0.94, -0.2, 0.10)
        for a, b in ((-33.6, -34.5), (-38.6, -39.5), (-44.7, -45.6)):
            lesena_fianco(t(a), t(b), 0.0)
            box(FL, *tr(a, b), 8.7, 14.4, -0.1, 0.12)
        box(SC, *tr(d0, -45.6), 8.34, 8.62, -0.2, 0.16)
        for d in (-36.5, -42.1):
            finestrone(t(d), 10.0, 12.6, 0.60)
        box(SC, *tr(d0, -45.62), 15.03, 15.25, -0.35, 0.12)
        kit.frame[:] = prima
    box(SC, -12.52, 5.62, 15.03, 15.25, -45.62, -45.2)
    box(FZ, -12.5, 5.6, 0.0, 0.94, -45.60, -45.3)
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx - 45.5 * nx, cy - 45.5 * ny, -ux, -uy, -nx, -ny]
    finestrone(-1.75, 10.07, 13.20, 1.20)                  # retro verso la piazzetta: a sinistra della torre uno sopra l'altro
    finestrone(-1.75, 3.60, 6.60, 1.20)
    finestrone(9.60, 10.07, 13.20, 1.00)
    kit.frame[:] = prima
    box(SC, -TR - 0.12, TR + 0.12, ALTO - 0.22, ALTO, DR - 0.12, DR + 0.3)


def prisma_d(mat, s, pts, d0, d1):
    prisma(mat, [(s * x, z) for x, z in pts], d0, d1)


def finestrone(c, z0, zs, w):
    """finestra ad arco sui muri lisci."""
    box(BU, c - w, c + w, z0, zs, 0.0, 0.015)
    half_disc(BU, c, zs, w, 0.0, 0.015, seg=12)
    arco(ME, c, zs, w + 0.12, w + 0.12, 0.16, 0.0, 0.08, n=14)
    for q in (-1, 1):
        box(ME, *sorted((c + q * (w - 0.04), c + q * (w + 0.12))), z0, zs, 0.0, 0.08)
    box(ME, c - w - 0.2, c + w + 0.2, z0 - 0.14, z0, 0.0, 0.14)
    for x in (-w / 3, w / 3):
        box(FE, c + x - 0.02, c + x + 0.02, z0, zs + math.sqrt(w * w - x * x), 0.015, 0.035)
    for k in range(1, 4):
        z = z0 + (zs - z0) * k / 3
        box(FE, c - w, c + w, z - 0.02, z + 0.02, 0.015, 0.035)


def testata(B_, s):
    """fronte del transetto verso la piazza: corpo pieno, mezzo arco col finestrone, pilastro basso e porticina murata."""
    d = FONDO
    a, b = X(s, 4.45, TX)
    box(FL, a, b, 13.75, ALTO - 0.1, d - 1.1, d - 0.30)
    # mezzo arco: dalla chiave contro il corpo pieno scende fino alla navata
    c, w = s * TX, 3.45
    n = 9
    pts = [(c - s * w * math.sin(math.pi / 2 * i / n), 11.05 + 2.70 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        prisma(FL, [(xa, za), (xb, zb), (xb, 13.8), (xa, 13.8)], d - 1.1, d - 0.30)
    box(FL, *X(s, 4.45, TX - w), 8.5, 13.8, d - 1.1, d - 0.30)
    k = 0.86
    vetro = [(c, 8.6)] + [(c - s * w * k * math.sin(math.pi / 2 * i / n), 11.05 + 2.70 * k * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] + [(c - s * w * k, 8.6)]
    prisma(BU, vetro, d - 1.11, d - 1.08)
    nastro(ME, vetro[1:], 0.14, d - 1.1, d - 0.98)
    for x in (0.95, 1.95):
        box(FE, *sorted((c - s * (x - 0.03), c - s * (x + 0.03))), 8.6, 11.05 + 2.70 * k * math.sqrt(1 - (x / (w * k)) ** 2), d - 1.08, d - 1.04)
    for z in (9.6, 10.7, 11.8, 12.8):
        lim = w * k * (1 if z < 11.05 else math.sqrt(1 - ((z - 11.05) / (2.7 * k)) ** 2))
        box(FE, *sorted((c, c - s * lim)), z - 0.03, z + 0.03, d - 1.08, d - 1.04)
    box(SC, *X(s, 4.3, TX), ALTO - 0.22, ALTO, d - 1.1, d - 0.18)
    box(SC, *X(s, TX - 0.12, TR + 0.12), ALTO - 0.22, ALTO, d - 0.4, d + 0.12)
    # ordine basso della testata
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, ux, uy, nx, ny]
    lesena_fianco(s * (TR - 0.16) - s * 1.10, s * TR + s * 0.12, 0.0, 0.20)
    box(FZ, *X(s, FIANCO, TR + 0.10), 0.0, 0.94, -0.2, 0.26)
    c = s * 11.08                                          # porticina murata col timpano a conchiglia
    box(MB, c - 0.44, c + 0.44, 0.0, 2.05, 0.0, 0.03)
    for q in (-1, 1):
        box(FZ, *sorted((c + q * 0.44, c + q * 0.66)), 0.0, 2.05, 0.0, 0.34)
        ricciolo(FZ, c + q * 0.48, 2.36, 0.15, 0.0, 0.32, q, 0.05)
    box(FZ, c - 0.74, c + 0.74, 2.05, 2.20, 0.0, 0.40)
    posa(FZ, B_["conchiglia"], c, 2.52, 0.16, 0.85)
    arco(FZ, c, 2.20, 0.66, 0.72, 0.12, 0.0, 0.30, n=12)
    kit.frame[:] = prima


BORDO = [(0.0, 2.95), (1.6, 2.90), (3.2, 2.72), (4.8, 2.42), (6.4, 2.05), (8.0, 1.62), (9.4, 1.24), (10.7, 0.90), (11.15, 0.55), (11.35, -0.2), (11.75, -7.0), (12.1, FONDO)]


def sagrato(sol):
    """tre gradini che si gonfiano davanti al portale e girano sui fianchi; ai due angoli i lampioni a globi."""
    sol(True)
    pl = intera(BORDO)
    pl = [p for i, p in enumerate(pl) if i == 0 or math.dist(p, pl[i - 1]) > 1e-6]
    for j in range(3):
        q = scosta(pl, 0.30 * (2 - j))
        z1 = -0.15 * (2 - j)
        lastra(GR, q[::-1], -SOGLIA, z1 - 0.05)
        lastra(GR, scosta(pl, 0.30 * (2 - j) + 0.03)[::-1], z1 - 0.05, z1)
    sol(False)
    for s in (-1, 1):
        x, d, z = s * 11.95, 1.30, -SOGLIA
        lathe(GR, x, d, z, [(0.0, 0.42), (0.20, 0.42), (0.24, 0.36), (0.36, 0.36)], seg=8)
        lathe(FE, x, d, z + 0.36, [(0.0, 0.20), (0.10, 0.20), (0.16, 0.13), (0.55, 0.11), (0.62, 0.15), (0.70, 0.08), (1.60, 0.06), (1.68, 0.10), (1.76, 0.05), (2.55, 0.045), (2.62, 0.09), (2.72, 0.05), (3.30, 0.03)], seg=8)
        ball(GL, x, z + 3.86, d, 0.19, seg=12)
        for k in range(4):
            t = math.pi * (k + 0.5) / 2
            cx, sx = math.cos(t), math.sin(t)
            pt = curva([(0.0, 2.80), (0.28, 2.72), (0.52, 2.86), (0.56, 3.10)], 3)
            for (u, h), (v, g) in zip(pt, pt[1:]):
                tube(FE, (x + u * cx, z + h, d + u * sx), (x + v * cx, z + g, d + v * sx), 0.022, seg=4)
            lathe(FE, x + 0.56 * cx, d + 0.56 * sx, z + 3.08, [(0.0, 0.04), (0.04, 0.10), (0.07, 0.08)], seg=6)
            ball(GL, x + 0.56 * cx, z + 3.30, d + 0.56 * sx, 0.17, seg=10)


# ---- campanile -----------------------------------------------------------------------------------------------------------
TX0, TD0 = -4.10, -46.2


def anello_quadro(mat, h, z0, z1, e):
    """corso che gira attorno alla torre."""
    box(mat, TX0 - h - e, TX0 + h + e, z0, z1, TD0 - h - e, TD0 + h + e)


def balaustra(h, z0, z1, campate, per):
    """balaustra di una torre: pilastrini scolpiti alternati alle colonnine."""
    base_ = kit.frame[:]
    for f, _ in quattro(TX0, TD0, h, h):
        kit.frame[:] = f
        box(TO, -h, h, z0, z0 + 0.13, -0.30, 0.0)
        box(TO, -h - 0.04, h + 0.04, z1 - 0.16, z1 - 0.06, -0.33, 0.04)
        box(TC, -h - 0.07, h + 0.07, z1 - 0.06, z1, -0.36, 0.07)
        w = 0.36
        for i in range(campate + 1):
            x = -h + w / 2 + (2 * h - w) * i / campate
            box(TO, x - w / 2, x + w / 2, z0 + 0.1, z1 - 0.14, -0.28, -0.01)
            prisma(FT, [(x, z0 + 0.26), (x + 0.10, (z0 + z1) / 2), (x, z1 - 0.26), (x - 0.10, (z0 + z1) / 2)], -0.02, 0.03)
            if i < campate:
                a, b = x + w / 2, x + (2 * h - w) / campate - w / 2
                for k in range(per):
                    c, g = a + (b - a) * (k + 0.5) / per, z1 - z0 - 0.29
                    lathe(TO, c, -0.15, z0 + 0.13, [(0.0, 0.07), (0.14 * g, 0.045), (0.38 * g, 0.10), (0.66 * g, 0.045), (1.0 * g, 0.065)], seg=5)
    kit.frame[:] = base_


def trabeazione(h, z0, z1, denti=True):
    """architrave, fregio, dentelli e cornice di un piano della torre: z1 = filo della cornice."""
    a = z1 - z0
    for m, f0, f1, e in ((TO, 0.0, 0.13, 0.05), (TO, 0.13, 0.27, 0.09), (TO, 0.27, 0.33, 0.16), (TO, 0.33, 0.62, 0.03), (TO, 0.62, 0.67, 0.10), (TC, 0.67, 0.80, 0.14),
                         (TO, 0.80, 0.84, 0.36), (TO, 0.84, 0.92, 0.46), (TC, 0.92, 1.0, 0.58)):
        anello_quadro(m, h, z0 + a * f0, z0 + a * f1, e)
    base_ = kit.frame[:]
    for f, _ in quattro(TX0, TD0, h, h):
        kit.frame[:] = f
        for q in (-1, 1):                                  # la trabeazione risalta sulle lesene d'angolo
            for f0, f1, e in ((0.0, 0.27, 0.14), (0.27, 0.33, 0.21), (0.33, 0.62, 0.08), (0.62, 0.67, 0.15)):
                box(TO, *X(q, h - 0.62, h + e), z0 + a * f0, z0 + a * f1, -0.2, e)
        if denti:
            dentelli(TO, -h - 0.14, h + 0.14, z0 + a * 0.675, z0 + a * 0.80, 0.10, 0.27, 0.24)
    kit.frame[:] = base_


def cella(B_, S, h, z0, w, zs, zcap, zarc, piano):
    """piano con le campane: lesene angolari corinzie, vano ad arco con edicola; il coronamento cambia da un piano all'altro."""
    zt = zarc
    base_ = kit.frame[:]
    anello_quadro(BU, h, z0, zt, -0.75)
    for f, _ in quattro(TX0, TD0, h, h):
        kit.frame[:] = f
        for q in (-1, 1):
            box(TO, *X(q, w, h), z0, zs, -0.75, 0.0)
            box(TO, *X(q, h - 0.60, h + 0.06), z0, zcap, -0.3, 0.06)
        arco_muro(TO, 0.0, zs, w, -h, h, zt, -0.75, 0.0, 12)
        for q in (-1, 1):                                  # capitelli d'angolo, uno per faccia
            c = q * (h - 0.27)
            posa(FT, S["capitello"], c, zcap, 0.02, 0.33, 1, 0.42)
            box(TO, c - 0.42, c + 0.42, zcap + 0.62, zcap + 0.70, -0.1, 0.20)
            box(TO, c - 0.36, c + 0.36, zcap - 0.03, zcap + 0.03, -0.1, 0.11)
        # mostra dell'arco, chiave, peducci
        arco(TO, 0.0, zs, w + 0.14, w + 0.14, 0.17, -0.05, 0.08, n=14)
        for q in (-1, 1):
            box(TO, *sorted((q * (w - 0.03), q * (w + 0.14))), z0, zs, -0.05, 0.08)
            box(TO, *sorted((q * (w - 0.05), q * (w + 0.20))), zs - 0.06, zs + 0.05, -0.05, 0.13)
            box(TO, *sorted((q * (w + 0.30), q * (w + 0.55))), z0, zs + 0.60, -0.05, 0.05)
            ricciolo(FT, q * (w + 0.66), zs + 0.14, 0.17, 0.0, 0.14, q, 0.05)
        ricciolo(FT, 0.0, zs + w + 0.12, 0.13, 0.0, 0.22, 1, 0.05)
        zk = zs + w + 0.28
        for z, e, m in ((zk, 0.06, TO), (zk + 0.08, 0.12, TO), (zk + 0.16, 0.18, TC)):
            box(m, -w - 0.62 - e, w + 0.62 + e, z, z + 0.08, -0.05, e + 0.04)
        zp = zk + 0.62                                     # cornice del timpano
        for z, e, m in ((zp, 0.12, TO), (zp + 0.08, 0.20, TO), (zp + 0.16, 0.30, TC)):
            box(m, -w - 0.78 - e * 0.6, w + 0.78 + e * 0.6, z, z + 0.08, -0.05, e + 0.06)
        zp += 0.24
        if piano == 3:                                     # timpano curvo con la conchiglia
            r = [(x * (w + 0.92) / 8, zp + 0.66 * (1 - (x / 8) ** 2)) for x in range(-8, 9)]
            for m, dz, e in ((TO, 0.0, 0.22), (TC, 0.09, 0.32)):
                nastro(m, [(x, z + dz) for x, z in r], 0.10, -0.05, e)
            posa(FT, B_["conchiglia"], 0.0, zp + 0.92, 0.12, 0.62)
        else:                                              # frontone spezzato in due volute con l'urna in mezzo
            for q in (-1, 1):
                nastro(FT, curva([(q * (w + 0.88), zp + 0.10), (q * (w + 0.55), zp + 0.18), (q * (w + 0.28), zp + 0.48), (q * (w - 0.02), zp + 0.62), (q * (w - 0.22), zp + 0.42)], 4), 0.16, 0.0, 0.26)
                ricciolo(FT, q * (w + 0.76), zp + 0.20, 0.18, 0.0, 0.26, q, 0.05)
                ricciolo(FT, q * (w - 0.20), zp + 0.36, 0.17, 0.0, 0.26, -q, 0.05)
                posa(FT, B_["acanto"], q * (w + 0.16), zp + 0.34, 0.12, 0.42, q)
            lathe(FT, 0.0, 0.16, zp, [(0.0, 0.24), (0.16, 0.24), (0.18, 0.17), (0.32, 0.12), (0.38, 0.22), (0.58, 0.29), (0.78, 0.24), (0.92, 0.12), (1.15, 0.05), (1.24, 0.08), (1.30, 0.02)], seg=14, folds=(7, 0.10, 0.8))
        # campana sul bilanciere
        lathe(BR, 0.0, -0.45, zs - 1.05, [(0.0, 0.42), (0.06, 0.40), (0.22, 0.30), (0.55, 0.24), (0.72, 0.20), (0.80, 0.05)], seg=14)
        box(FE, -w, w, zs - 0.25, zs - 0.12, -0.52, -0.38)
        arco(FE, w * 0.55, zs - 0.55, 0.42, 0.62, 0.035, -0.30, -0.26, n=14, t1=2 * math.pi)
    kit.frame[:] = base_


def campanile(S, B_, sol):
    base_ = kit.frame[:]
    muro = lambda h, z0, z1: box(TO, TX0 - h, TX0 + h, z0, z1, TD0 - h, TD0 + h)
    # base, balconata su mensole
    sol(True)
    muro(2.72, -0.45, 9.35)
    muro(2.82, 9.3, 17.1)
    sol(False)
    anello_quadro(TC, 2.72, -0.45, 0.9, 0.14)
    anello_quadro(TO, 2.72, 7.35, 7.60, 0.10)
    anello_quadro(TO, 2.72, 8.00, 8.12, 0.16)
    anello_quadro(TC, 2.72, 8.12, 8.30, 0.24)
    anello_quadro(TO, 3.17, 9.18, 9.42, 0.0)
    anello_quadro(TO, 3.17, 9.42, 9.62, 0.06)
    anello_quadro(TC, 3.17, 9.62, 9.88, 0.13)
    for f, _ in quattro(TX0, TD0, 2.72, 2.72):
        kit.frame[:] = f
        for q in (-1, 1):
            box(TO, *X(q, 1.95, 2.80), 0.9, 7.35, -0.1, 0.08)
            box(TO, *X(q, 1.88, 2.87), 7.12, 7.24, -0.1, 0.15)
        for i in range(5):                                 # mensole a doppia voluta
            x = -2.30 + 1.15 * i
            kit.wedge(TO, x - 0.27, x + 0.27, [(0.0, 8.42), (0.16, 8.45), (0.26, 8.62), (0.20, 8.82), (0.30, 9.00), (0.44, 9.18), (0.0, 9.18)])
            box(TC, x - 0.32, x + 0.32, 9.06, 9.18, 0.0, 0.46)
            disc(FT, x, 8.58, 0.10, 0.12, 0.28, seg=8)
        box(TO, -0.62, 0.62, 2.2, 4.6, 0.0, 0.10)
        box(BU, -0.45, 0.45, 2.4, 4.4, 0.10, 0.11)
    kit.frame[:] = base_
    balaustra(3.17, 9.88, 11.05, 4, 4)
    # piano ionico coi finti arconi
    for f, _ in quattro(TX0, TD0, 2.82, 2.82):
        kit.frame[:] = f
        for q in (-1, 1):
            box(TO, *X(q, 2.20, 2.88), 9.9, 16.4, -0.1, 0.06)
            c = q * 2.54
            for k in (-1, 1):
                ricciolo(FT, c + k * 0.34, 16.58, 0.17, -0.05, 0.16, -k, 0.05)
            box(TO, c - 0.36, c + 0.36, 16.50, 16.74, -0.1, 0.14)
            box(TO, c - 0.48, c + 0.48, 16.76, 16.84, -0.1, 0.20)
        arco(TO, 0.0, 14.15, 0.94, 0.98, 0.22, 0.0, 0.09, n=16)
        arco(TC, 0.0, 14.15, 0.94, 0.98, 0.07, 0.09, 0.14, n=16)
        for q in (-1, 1):
            box(TO, *sorted((q * 0.72, q * 0.94)), 11.95, 14.15, 0.0, 0.09)
            box(TC, *sorted((q * 0.87, q * 0.96)), 11.95, 14.15, 0.09, 0.14)
        box(TO, -1.02, 1.02, 11.83, 12.0, 0.0, 0.16)
        ricciolo(FT, 0.0, 15.22, 0.14, 0.0, 0.24, 1, 0.05)
        posa(FT, B_["acanto"], 0.0, 14.98, 0.10, 0.34)
    kit.frame[:] = base_
    trabeazione(2.82, 16.90, 18.59, False)
    balaustra(3.36, 18.59, 19.83, 4, 4)
    # le due celle campanarie
    sol(True)
    for h, z0, z1 in ((2.73, 18.5, 25.0), (2.62, 26.4, 33.1)):
        muro(h - 0.8, z0, z1)
    sol(False)
    cella(B_, S, 2.73, 18.55, 0.72, 21.95, 24.20, 25.0, 3)
    trabeazione(2.73, 24.95, 26.48)
    balaustra(3.22, 26.48, 27.76, 4, 3)
    cella(B_, S, 2.62, 26.45, 0.69, 29.85, 32.12, 33.0, 4)
    trabeazione(2.62, 32.90, 34.40)
    balaustra(3.08, 34.40, 35.66, 4, 3)
    ottagono_alto(S, B_, sol)


def ottagono(a):
    r = a / math.cos(math.pi / 8)
    return [(TX0 + r * math.cos(math.pi * (k + 0.5) / 4), TD0 + r * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)]


def ottagono_alto(S, B_, sol):
    """ultimo piano ottagonale: quattro archi, i grandi vasi baccellati sugli spigoli, corona di gigli, cupolino di maiolica col bulbo."""
    P = kit.P
    a, m = 2.10, 2.10 * math.tan(math.pi / 8)
    sol(True)
    lastra(BU, ottagono(a - 0.42), 34.3, 39.6)
    sol(False)
    lastra(TO, ottagono(a + 0.10), 34.3, 34.7)
    base_ = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base_
    ox, oy = cx + TX0 * ux + TD0 * nx, cy + TX0 * uy + TD0 * ny
    for k in range(8):
        t = math.pi * k / 4
        c, s = math.cos(t), math.sin(t)
        vx, vy = nx * c + ux * s, ny * c + uy * s
        kit.frame[:] = [ox + a * vx, oy + a * vy, ux * c - nx * s, uy * c - ny * s, vx, vy]
        if k % 2:
            box(TO, -m, m, 34.4, 39.6, -0.45, 0.0)
        else:
            w, zs = 0.47, 37.85
            for q in (-1, 1):
                box(TO, *X(q, w, m), 34.4, zs, -0.45, 0.0)
                box(TO, *sorted((q * (w - 0.02), q * (w + 0.20))), 34.7, zs, -0.05, 0.09)
                for i in range(12):                        # cordoncino di foglioline sullo stipite
                    box(FT, *sorted((q * (w + 0.06), q * (w + 0.13))), 34.95 + 0.24 * i, 35.10 + 0.24 * i, 0.09, 0.125)
                ricciolo(FT, q * 0.62, 38.75, 0.15, 0.0, 0.16, q, 0.05)
                ricciolo(FT, q * 0.16, 39.22, 0.13, 0.0, 0.18, -q, 0.05)
                nastro(FT, curva([(q * 0.64, 38.62), (q * 0.40, 38.72), (q * 0.22, 38.92), (q * 0.10, 39.20)], 4), 0.10, 0.0, 0.13)
            arco_muro(TO, 0.0, zs, w, -m, m, 39.6, -0.45, 0.0, 12)
            arco(TO, 0.0, zs, w + 0.20, w + 0.20, 0.22, -0.05, 0.09, n=14)
            arco(TC, 0.0, zs, w + 0.28, w + 0.28, 0.08, -0.05, 0.14, n=14)
            ricciolo(FT, 0.0, zs + w + 0.12, 0.12, 0.0, 0.22, 1, 0.05)
        box(TO, -m - 0.05, m + 0.05, 38.35, 38.47, -0.1, 0.08) if k % 2 else None
        for i in range(5):                                 # corona di gigli sopra la cornice
            x, z = (i - 2) * 0.36, 40.72
            prisma(FT, [(x - 0.15, z), (x + 0.15, z), (x + 0.05, z + 0.52), (x + 0.13, z + 0.70), (x + 0.10, z + 0.92), (x, z + 1.06), (x - 0.10, z + 0.92), (x - 0.13, z + 0.70), (x - 0.05, z + 0.52)], 0.02, 0.17)
            ball(FT, x, z + 0.80, 0.16, 0.085, seg=5)
    kit.frame[:] = base_
    for ap, z0, z1, mt in ((a + 0.04, 39.45, 39.62, TO), (a + 0.12, 39.62, 39.85, TO), (a + 0.20, 39.85, 40.05, TO), (a + 0.30, 40.05, 40.18, TO), (a + 0.37, 40.18, 40.44, TO), (a + 0.42, 40.44, 40.72, TC)):
        lastra(mt, ottagono(ap), z0, z1)
    # vasi sui quattro angoli della terrazza
    for qx in (-1, 1):
        for qd in (-1, 1):
            x, d = TX0 + qx * 1.98, TD0 + qd * 1.98
            box(TO, x - 0.52, x + 0.52, 34.4, 36.15, d - 0.52, d + 0.52)
            box(TC, x - 0.62, x + 0.62, 36.15, 36.27, d - 0.62, d + 0.62)
            box(FT, x - 0.50, x + 0.50, 36.27, 36.42, d - 0.50, d + 0.50)
            lathe(FT, x, d, 36.42, [(0.0, 0.42), (0.18, 0.36), (0.34, 0.24), (0.46, 0.30), (0.56, 0.22)], seg=12)
            lathe(FT, x, d, 36.95, [(0.0, 0.24), (0.12, 0.44), (0.35, 0.58), (0.65, 0.62), (0.90, 0.52), (1.02, 0.36)], seg=24, folds=(12, 0.11, 1.6))
            lathe(FT, x, d, 37.95, [(0.0, 0.36), (0.30, 0.33), (0.60, 0.40), (0.72, 0.46)], seg=12)
            for i in range(9):                             # mazzo di fiori in cima, quattro ciuffi ai manici
                t = 2 * math.pi * i / 9
                ball(FT, x + 0.36 * math.cos(t), 38.78 + 0.10 * (i % 2), d + 0.36 * math.sin(t), 0.17, seg=6)
            for i in range(5):
                t = 2 * math.pi * i / 5 + 0.3
                ball(FT, x + 0.19 * math.cos(t), 39.08, d + 0.19 * math.sin(t), 0.16, seg=6)
            ball(FT, x, 39.30, d, 0.15, seg=6)
            for i in range(4):
                t = math.pi * (i + 0.5) / 2
                for r, z, b in ((0.56, 38.25, 0.16), (0.66, 38.02, 0.13), (0.58, 37.80, 0.10)):
                    ball(FT, x + r * math.cos(t), z, d + r * math.sin(t), b, seg=6)
    # cupolino a spicchi con le maioliche a zig-zag e il bulbo
    spicchi([(40.72, 1.96), (41.6, 1.96), (42.3, 1.93), (43.0, 1.84), (43.6, 1.68), (44.1, 1.44), (44.5, 1.14), (44.75, 0.86), (44.88, 0.72)], 6, 12)
    spicchi([(44.88, 0.62), (45.05, 0.78), (45.35, 0.86), (45.65, 0.80), (45.92, 0.58), (46.12, 0.30), (46.24, 0.06)], 4, 6)
    for k in range(8):                                     # costoloni di coppi
        t = math.pi * (k + 0.5) / 4
        pr = [(41.6, 1.96), (42.3, 1.93), (43.0, 1.84), (43.6, 1.68), (44.1, 1.44), (44.5, 1.14), (44.88, 0.72)]
        for (za, ra), (zb, rb) in zip(pr, pr[1:]):
            f = 1.02 / math.cos(math.pi / 8)
            tube(VO, (TX0 + ra * f * math.cos(t), za, TD0 + ra * f * math.sin(t)), (TX0 + rb * f * math.cos(t), zb, TD0 + rb * f * math.sin(t)), 0.07, seg=5)
    tube(FE, (TX0, 46.1, TD0), (TX0, 48.0, TD0), 0.035, 0.015, seg=5)
    box(FE, TX0 - 0.30, TX0 + 0.30, 47.30, 47.36, TD0 - 0.03, TD0 + 0.03)
    for qx in (-1, 1):                                     # aste dei parafulmini agli angoli delle balaustre
        for qd in (-1, 1):
            for h, z in ((3.36, 19.83), (3.22, 27.76), (3.08, 35.66)):
                tube(FE, (TX0 + qx * h, z - 0.05, TD0 + qd * h), (TX0 + qx * (h + 0.35), z + 0.75, TD0 + qd * (h + 0.35)), 0.018, seg=4)


def spicchi(profilo, col, righe):
    """cupola a otto spicchi: un guscio verde intero (resta anche da lontano) e sopra, a zig-zag, le tessere bianche e ocra."""
    P = kit.P
    zz = [p[0] for p in profilo]
    lung = [0.0]
    for (za, ra), (zb, rb) in zip(profilo, profilo[1:]):
        lung.append(lung[-1] + math.hypot(zb - za, rb - ra))

    def raggio(j):
        t = lung[-1] * j / righe
        i = max(1, next((i for i in range(1, len(lung)) if lung[i] >= t - 1e-9), len(lung) - 1))
        k = (t - lung[i - 1]) / (lung[i] - lung[i - 1])
        return zz[i - 1] + (zz[i] - zz[i - 1]) * k, profilo[i - 1][1] + (profilo[i][1] - profilo[i - 1][1]) * k

    f = 1 / math.cos(math.pi / 8)
    anelli = [raggio(j) for j in range(righe + 1)]
    v = [P(TX0 + r * f * math.cos(math.pi * (k + 0.5) / 4), z, TD0 + r * f * math.sin(math.pi * (k + 0.5) / 4)) for z, r in anelli for k in range(8)]
    kit.add(VB, v, [[8 * j + k, 8 * j + (k + 1) % 8, 8 * j + 8 + (k + 1) % 8, 8 * j + 8 + k] for j in range(righe) for k in range(8)] + [list(range(8))[::-1], list(range(8 * righe, 8 * righe + 8))])
    for k in range(8):
        a0, a1 = math.pi * (k - 0.5) / 4 + math.pi / 2, math.pi * (k + 0.5) / 4 + math.pi / 2
        p = lambda i, j, q=1.012: P(*(lambda z, r, u: (TX0 + r * q * f * (math.cos(a0) * (1 - u) + math.cos(a1) * u), z, TD0 + r * q * f * (math.sin(a0) * (1 - u) + math.sin(a1) * u)))(*raggio(j), i / col))
        for j in range(righe):
            for i in range(col):
                v = (j + int(abs(i - (col - 1) / 2))) % 6
                if v not in (0, 3):
                    continue
                mat = VC if v == 0 else VO
                kit.add(mat, [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1), p(i, j, 0.98), p(i + 1, j, 0.98), p(i + 1, j + 1, 0.98), p(i, j + 1, 0.98)],
                        [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni della parte alta: scatole semplici e invisibili."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for x0, x1, z0, z1, d0, d1 in ((-10.8, 10.8, 7.9, 8.75, -1.0, 0.9), (-4.7, 4.7, 8.6, 16.1, -1.3, 0.4), (-6.6, -4.6, 8.6, 11.8, -1.1, 0.0), (4.6, 6.6, 8.6, 11.8, -1.1, 0.0),
                                   (-10.3, -6.4, 8.6, 10.7, -0.5, 0.5), (6.4, 10.3, 8.6, 10.7, -0.5, 0.5), (-6.4, -2.0, 34.3, 44.5, TD0 - 2.0, TD0 + 2.0)):
        box(M, x0, x1, z0, z1, d0, d1)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    fi, S, B_ = scultura.figure(), dict(scultura.santi()), dict(scultura.bestiario())
    B_["acanto"] = scultura.leggera("foglia_soffitto", 150)
    S["putto"], S["testina"], S["stemma"], S["scudetto"], S["capitello"] = (scultura.leggera(n, t) for n, t in (
        ("putto_ala", 1700), ("testina", 900), ("stemma_corona", 2000), ("stemma", 700), ("capitello_lesena", 480)))
    muto = lambda v: None
    primo_ordine(S, B_, sol)
    secondo_ordine(S, B_, muto)
    sagrato(sol)
    corpo(B_, sol)
    campanile(S, B_, sol)
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.85, ",".join(m for m in kit.COLORS if m.startswith("mgd_") and m not in (FI, FA, FT, ME, TO, FE, GL, BR))
    if not bozza:
        cupola = lambda c: c.z > 40.9 + SOGLIA and math.hypot(c.x - TX0, c.y + 12 + TD0) < 2.2    # il guscio verde resta intero sotto le tessere
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, tieni=cupola))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("maglie_du_", 1690, {
        M: ("conci", 256, 11, 5, 0.030, 0.93, 0.06), MA: ("conci", 256, 11, 5, 0.035, 0.92, 0.08), FL: ("conci", 256, 13, 6, 0.080, 0.88, 0.16), TO: ("conci", 256, 12, 5, 0.030, 0.93, 0.07),
        AT: rumore(0.22, 0.012), AS: rumore(0.24, 0.012), FZ: ("conci", 128, 4, 2, 0.08, 0.82, 0.16), ME: rumore(0.08, 0.008), MB: rumore(0.10, 0.010), CO: rumore(0.10, 0.008), GO: rumore(0.20, 0.010),
        SC: rumore(0.24, 0.012), TC: rumore(0.20, 0.012), FI: rumore(0.10), FA: rumore(0.14), FT: rumore(0.12), LE: rumore(0.10, 0.006), VE: ("conci", 128, 8, 8, 0.16, 0.45, 0.05),
        BU: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), GL: rumore(0.03, 0.0), TT: rumore(0.12, 0.006), GR: ("conci", 128, 3, 2, 0.06, 0.86, 0.10), VB: rumore(0.12, 0.0), VC: rumore(0.08, 0.0),
        VO: rumore(0.10, 0.0), BR: rumore(0.10, 0.004)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
