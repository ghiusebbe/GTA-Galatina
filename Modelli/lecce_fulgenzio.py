"""
Chiesa di Sant'Antonio a Fulgenzio a Lecce, in Via Imperatore Adriano: facciata a capanna fra due campanili quadrati, portale a sesto acuto con la ghiera di
foglie e la lunetta di bronzo, tre finestre col cordone, rosone a vetri blu, archetti rampanti; dietro la navata, la cupola e le tre absidi; davanti il
sagrato con la cancellata verde fra quattro pilastri.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_fulgenzio.blend --python Modelli/lecce_fulgenzio.py [-- bozza]
    blender -b Modelli/lecce_fulgenzio.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto alte con le macchine ricostruite insieme, pianta e tetti dalle ortofoto (Tools/sorgenti/lecce_fulgenzio/misure.json). Fonti e stime:
LEGGIMI.md. Rilievi in lecce_fulgenzio_figure.py.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso la strada (0 = muro fra i campanili), z = 0 alla soglia della porta;
GIU porta queste quote al terreno del gioco: il sagrato sta 44 cm sotto la soglia.
"""
import json
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import galatina_grazia as gzg  # noqa: E402
import gallipoli_crocifisso as gcr  # noqa: E402
import lecce_fulgenzio_figure as figure  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra, scala  # noqa: E402
from galatina_grazia import lato, snello, striscia, tra  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_immacolata import soffio  # noqa: E402
from gallipoli_san_domenico import disco  # noqa: E402
from kit import box, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, cordone, corsa, posa, solido, tornito  # noqa: E402

ID = "lecce_fulgenzio"
N, FILE = "lfu_", "lecce_fu_"
LAT = (-1, 1)

MU, MT, MG, MC, MF, PC, PL, SF, SB, SG, SN, CO, CQ, CN, CR, LI, LT, OM, BZ, BS, BM, BL, LE, LD, OT, VB, VV, VF, PM, FE, VE, GR, BA, CE, ME, TE, CU, IN, BU, CM, ZO, PI, PN, CL, CP, LP, LQ, OQ, FF, DE, PQ, MQ, CZ, ZQ, TQ = (N + n for n in (
    "muro", "muro_torri", "muro_giallo", "conci", "conci_scuri", "portale", "piatto", "foglie", "foglie_scure", "foglie_grigie", "foglie_nere", "cornici", "cornici_fini", "cornici_nere", "cordone", "liscio", "timpani", "ombra", "bronzo", "bronzo_scuro", "bronzo_medio", "bronzo_chiaro", "legno", "legno_scuro",
    "ottone", "vetro_blu", "vetro_verde", "vetro_finestre", "piombo", "ferro", "verde", "gradini", "basole", "cemento", "metallo", "tegole", "cupola", "intonaco", "buio", "campane", "zoccolo", "pilastri", "pilastri_scuri",
    "colonnine", "capitelli", "liscio_fine", "timpani_fini", "ombra_fine", "ferro_fine", "dentelli", "pilastri_fini", "conci_fini", "cornici_nere_fini", "zoccolo_fine", "coppi"))
GEMELLI = {CL: LI, CP: CO, CQ: CO, LP: LI, LQ: LT, OQ: OM, FF: FE, DE: PL, PQ: PN, MQ: MC, CZ: CN, ZQ: ZO, TQ: TE}        # spariscono da lontano: li sostituiscono pezzi semplici
kit.COLORS.update({
    MU: (0.600, 0.525, 0.455), MT: (0.600, 0.525, 0.450), MG: (0.700, 0.550, 0.392), MC: (0.735, 0.625, 0.490), MF: (0.560, 0.500, 0.435), PC: (0.775, 0.640, 0.470), PL: (0.755, 0.635, 0.490), SF: (0.700, 0.545, 0.390), SB: (0.400, 0.290, 0.195), SG: (0.570, 0.525, 0.460), SN: (0.315, 0.280, 0.230),
    CO: (0.690, 0.560, 0.405), CQ: (0.690, 0.560, 0.405), CN: (0.520, 0.465, 0.385), CR: (0.610, 0.535, 0.445), LI: (0.770, 0.620, 0.440), LT: (0.575, 0.515, 0.450), OM: (0.330, 0.250, 0.175), BZ: (0.500, 0.385, 0.240), BS: (0.335, 0.250, 0.150), BM: (0.450, 0.345, 0.210), BL: (0.530, 0.415, 0.262), LE: (0.430, 0.245, 0.130), LD: (0.155, 0.075, 0.048),
    OT: (0.560, 0.420, 0.160), VB: (0.120, 0.212, 0.312), VV: (0.150, 0.275, 0.300), VF: (0.215, 0.220, 0.225), PM: (0.490, 0.410, 0.335), FE: (0.070, 0.070, 0.078), VE: (0.060, 0.170, 0.110), GR: (0.690, 0.590, 0.515), BA: (0.335, 0.310, 0.288),
    CE: (0.560, 0.520, 0.460), ME: (0.720, 0.725, 0.720), TE: (0.690, 0.430, 0.320), CU: (0.455, 0.470, 0.425), IN: (0.740, 0.675, 0.575), BU: (0.042, 0.037, 0.034), CM: (0.200, 0.290, 0.240), ZO: (0.660, 0.560, 0.440), PI: (0.640, 0.450, 0.275), PN: (0.365, 0.300, 0.220)})
kit.TILE.update({MU: 5.0, MT: 5.0, MG: 5.0, MC: 1.0, MF: 1.0, PC: 2.4, PL: 2.4, SF: 1.0, SB: 1.0, SG: 1.0, SN: 1.0, CO: 2.4, CQ: 2.4, CN: 1.8, CR: 1.2, LI: 2.4, LT: 5.0, OM: 1.0, BZ: 1.4, BS: 1.4, BM: 1.4, BL: 1.4, LE: 1.2, LD: 1.2, OT: 1.0, VB: 1.6, VV: 1.0, VF: 1.0, PM: 1.0, FE: 1.0, VE: 1.0,
                 GR: 2.4, BA: 2.0, CE: 2.0, ME: 3.0, TE: 3.0, CU: 3.0, IN: 5.0, BU: 1.0, CM: 1.0, ZO: 2.4, PI: 2.4, PN: 1.8})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-12.0, -5.0), (12.0, -5.0)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def _suolo(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


GIU = -(_suolo(0.0, 5.0) + 0.47)                            # il sagrato sta 44 cm sotto la soglia, e 3 sopra il terreno


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto


def terra(x, d):
    """quota del sagrato, nelle misure delle foto."""
    return _suolo(x, d) + GIU + 0.03


# ---- misure --------------------------------------------------------------------------------------------------------------------------------
LX = 5.11                                                   # mezza campata centrale
COLMO, PEND = 23.10, 0.815                                  # dove il tetto a capanna tocca il muro sull'asse, e quanto scende per metro
SP = 0.62                                                   # spessore dei muri
ZP, OLTRE = 3.47, 0.975                                     # portale: imposta degli archi e centro oltre l'asse
FX, FI, FA = 3.466, 9.20, 10.14                             # finestre: asse, imposta e cima dello strombo
RZ = 14.885                                                 # centro del rosone
TX, TD, TL = 7.135, -1.485, 2.025                           # campanili: centro e mezzo lato (faccia a d 0,54)
M1, M2, M3, M4, M5 = 7.02, 12.82, 19.20, 25.50, 26.11       # marcapiani e cima


def ogiva(c, zi, w, za, n=6):
    """arco acuto da destra a sinistra: imposta zi, mezza luce w, cima za."""
    h = za - zi
    R = (w * w + h * h) / (2 * w)
    a1 = math.atan2(h, R - w)
    dx = [(c + w - R + R * math.cos(a1 * i / n), zi + R * math.sin(a1 * i / n)) for i in range(n + 1)]
    return dx + [(2 * c - x, z) for x, z in dx[-2::-1]]


def ghiera(w, n=14, piede=None):
    """gli archi del portale, tutti con gli stessi centri; piede = quota da cui partono i fianchi dritti."""
    R = OLTRE + w
    p = ogiva(0.0, ZP, w, ZP + math.sqrt(R * R - OLTRE * OLTRE), n)
    return p if piede is None else [(w, piede)] + p + [(-w, piede)]


def finestra(x, w, za, piede, n=7):
    return [(x + w, piede)] + ogiva(x, FI, w, za, n) + [(x - w, piede)]


@contextmanager
def faccia(cx, cd, nx, nd, fuori):
    """lavora su un muro col centro in (cx, cd) portato in fuori di `fuori` lungo la normale (nx, nd): x a destra di chi lo guarda."""
    prima = list(kit.frame)
    c0, c1, ux, uy, mx, my = prima
    x, d = cx + nx * fuori, cd + nd * fuori
    kit.frame[:] = [c0 + ux * x + mx * d, c1 + uy * x + my * d, ux * nd - mx * nx, uy * nd - my * nx, ux * nx + mx * nd, uy * nx + my * nd]
    yield
    kit.frame[:] = prima


def lontana(mat, pl, prof, tol, dietro, chiusa=False):
    g = snello(prof, tol)
    g, m = g + [(dietro, g[-1][1]), (dietro, g[0][1])], len(g)
    linee, n, k = [scultura.scosta(pl, o) for o, _ in g], len(g), len(pl)
    v = [kit.P(linee[j][i][0], g[j][1], linee[j][i][1]) for i in range(k) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(k - 1) for j in range(n) if j != m]
    scultura._LONTANO.append((mat, v, f + [list(range(n)), list(range((k - 1) * n, k * n))[::-1]]))


def piana(mat, pl, d, fori=()):
    """solo per lontano: una figura piatta rivolta verso chi guarda."""
    v, f = scultura.taglia(pl, list(fori))
    f = [q if (v[q[1]][0] - v[q[0]][0]) * (v[q[2]][1] - v[q[0]][1]) - (v[q[2]][0] - v[q[0]][0]) * (v[q[1]][1] - v[q[0]][1]) > 0 else q[::-1] for q in f]
    scultura._LONTANO.append((mat, [kit.P(x, z, d) for x, z in v], f))


def scatola(mat, x0, x1, z0, z1, d0, d1):
    """solo per lontano: davanti, sotto e fianchi di un blocco."""
    v = [kit.P(x, z, d) for d in (d0, d1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    scultura._LONTANO.append((mat, v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7], [2, 3, 7, 6]]))


def cornice(pl, prof, dietro=-0.15, tol=0.045, mat=CQ, lontano=CO):
    """corsa ricca da vicino e lo stesso profilo con pochi punti da lontano."""
    corsa({CN: CZ, ZO: ZQ}.get(mat, mat), pl, prof, dietro)
    lontana(lontano, pl, prof, tol, dietro)


def attorno(prof, dietro=-0.15, tol=0.045, mat=CQ, lontano=CO):
    """cornice sui quattro lati di un campanile, nel piano (x, d) col centro in 0: due giri a U che si toccano a meta' dei lati di fianco."""
    a = TL
    for pl in ([(-a, 0.0), (-a, a), (a, a), (a, 0.0)], [(a, 0.0), (a, -a), (-a, -a), (-a, 0.0)]):
        cornice(pl, prof, dietro, tol, mat, lontano)


def scure(mat, buio, pezzo, *a, **k):
    """rilievo con lo sporco negli incavi."""
    c, s = gbt.ombre(pezzo, 0.80, 0.03)
    posa(mat, (pezzo[0], c), *a, **k)
    posa(buio, (pezzo[0], s), *a, **k)


def patina(pezzo, volte=7):
    """il bronzo in quattro toni: solchi scuri, fondo, parti in luce lucidate dal tempo, polvere chiara su cio' che guarda in alto."""
    v, f = np.array(pezzo[0], float), pezzo[1]
    lati = np.array(sorted({(min(a, b), max(a, b)) for q in f for a, b in zip(q, list(q[1:]) + [q[0]])}))
    n = np.maximum(np.bincount(lati.ravel(), minlength=len(v)), 1)
    media = lambda h: (np.bincount(lati[:, 0], h[lati[:, 1]], len(v)) + np.bincount(lati[:, 1], h[lati[:, 0]], len(v))) / n
    h = v[:, 2]
    for _ in range(volte):
        h = media(h)
    cavo = media(h - v[:, 2])                                # positivo nei solchi
    su = np.zeros(len(f))
    for i, q in enumerate(f):
        a, b, c = (v[k] for k in q[:3])
        m = np.cross(b - a, c - a)
        m = m * (1 if m[2] >= 0 else -1) / max(1e-12, np.linalg.norm(m))
        su[i] = m[1]
    c = np.array([cavo[list(q)].mean() for q in f]) / 0.0040 - su * 1.1
    out = [[], [], [], []]
    for q, k in zip(f, c):
        out[0 if k > 1.05 else 1 if k > 0.32 else 2 if k > -0.45 else 3].append(q)
    return [(pezzo[0], q) for q in out]


def lungo_arco(punti, passo):
    """punti a passo uguale lungo una spezzata (x, z): (x, z, direzione, passo vero)."""
    lun = [0.0]
    for a, b in zip(punti, punti[1:]):
        lun.append(lun[-1] + math.dist(a, b))
    n = max(1, round(lun[-1] / passo))
    out = []
    for k in range(n):
        s = lun[-1] * (k + 0.5) / n
        i = min(len(punti) - 2, max(j for j in range(len(lun)) if lun[j] <= s))
        t = (s - lun[i]) / (lun[i + 1] - lun[i])
        (xa, za), (xb, zb) = punti[i], punti[i + 1]
        out.append((xa + (xb - xa) * t, za + (zb - za) * t, math.atan2(zb - za, xb - xa), lun[-1] / n))
    return out


# ---- campata centrale ----------------------------------------------------------------------------------------------------------------------
def tetto(x):
    return COLMO - PEND * abs(x)


def muro():
    """il muro fra i campanili, coi vani veri di portale, finestre e rosone."""
    tondo = [(1.98 * math.cos(2 * math.pi * k / 40), RZ + 1.98 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    box(MG, -LX, -1.42, -1.2, 2.55, -SP, 0.0), box(MG, 1.42, LX, -1.2, 2.55, -SP, 0.0)
    porta = [(1.42, 2.56)] + ghiera(1.42) + [(-1.42, 2.56)]
    solido(MU, [(-LX, 2.55), (-1.42, 2.55)] + porta[::-1] + [(1.42, 2.55), (LX, 2.55), (LX, 6.90), (-LX, 6.90)], [], -SP, 0.0)
    solido(MU, [(-LX, 6.90), (LX, 6.90), (LX, 12.2), (-LX, 12.2)], [(finestra(s * FX, 0.61, FA, 7.12), None) for s in (-1, 0, 1)], -SP, 0.0)
    solido(MU, [(-LX, 12.2), (LX, 12.2), (LX, tetto(LX)), (0.0, COLMO), (-LX, tetto(LX))], [(tondo, None)], -SP, 0.0)


ARCHI = [(0.92 * k, 22.50 - 0.762 * abs(k)) for k in range(-5, 6)]


def archetti():
    """undici archetti rampanti sotto la cornice: muro in fuori di dieci centimetri, coi peducci."""
    giu, w = [], 0.345
    for i, (c, za) in enumerate(ARCHI):                      # da sinistra a destra
        arco = ogiva(c, za - 0.40, w, za, 5)[::-1]
        zs = ARCHI[i - 1][1] - 0.40 if i else 99
        zd = ARCHI[i + 1][1] - 0.40 if i < len(ARCHI) - 1 else 99
        a, b = min(za - 0.40, zs), min(za - 0.40, zd)       # il fianco scende fino al peduccio piu' basso
        giu += ([(c - w, a - 0.12)] if a < za - 0.41 or i == 0 else [(c - w, a)]) + arco[0 if a < za - 0.41 else 1:-1] + [arco[-1]] + ([(c + w, b - 0.12)] if b < za - 0.41 or i == len(ARCHI) - 1 else [])
    puliti = [giu[0]]
    for p in giu[1:]:
        if math.dist(p, puliti[-1]) > 0.004:
            puliti.append(p)
    bordo = [(-LX, puliti[0][1])] + puliti + [(LX, puliti[-1][1]), (LX, tetto(LX)), (0.0, COLMO), (-LX, tetto(LX))]
    solido(PL, bordo, [], -0.02, 0.10)
    for i, (c, za) in enumerate(ARCHI):                      # cordoncino attorno all'arco
        gcr.aperto(CQ, ogiva(c, za - 0.40, w, za, 5), ogiva(c, za - 0.40, w + 0.085, za + 0.125, 5), [(0.0, 0.05), (0.0, 0.125), (0.45, 0.140), (0.75, 0.122), (1.0, 0.100), (1.0, 0.06)])
    for k in range(-5, 6):                                   # peducci: due tondini e il blocchetto
        if k == 0:
            x, z = 0.0, None
            continue
        x, za = (abs(k) - 0.5) * 0.922 * (1 if k > 0 else -1), 22.50 - 0.762 * abs(k) - 0.40
        z = za + 0.02
        box(PL, x - 0.075, x + 0.075, z - 0.32, z - 0.05, -0.02, 0.085)
        for h, o in ((-0.335, 0.030), (-0.235, 0.024), (-0.05, 0.030)):
            box(CQ, x - 0.075 - o, x + 0.075 + o, z + h, z + h + 0.050, -0.02, 0.088 + o)
    for s in LAT:
        x, z = s * 5.04, 22.50 - 0.762 * 5 - 0.40 - 0.72
        box(PL, *tra(s, 4.97, LX), z - 0.02, z + 0.62, -0.02, 0.085)
        for h, o in ((-0.05, 0.030), (0.06, 0.024), (0.24, 0.030)):
            box(CQ, *tra(s, 4.97 - o, LX), z + h, z + h + 0.050, -0.02, 0.088 + o)


def salita():
    """la cornice della capanna, coi ritorni piani contro i campanili."""
    linea = [(-LX, tetto(LX) + 0.02), (0.0, COLMO + 0.02), (LX, tetto(LX) + 0.02)]
    p = [(-0.20, 0.10), (-0.185, 0.125), (-0.150, 0.135), (-0.115, 0.170), (-0.055, 0.265), (-0.030, 0.290), (-0.020, 0.340), (0.055, 0.350), (0.075, 0.335)]
    scultura.sagoma(CQ, linea, p, 0.0, -0.30)
    scultura.sagoma(CN, [(x, z + 0.075) for x, z in linea], [(0.0, 0.350), (0.045, 0.345), (0.080, 0.300)], 0.0, -0.66)
    lin = [scultura.scosta(linea, h) for h, _ in ((-0.20, 0), (0.075, 0))]
    v = [kit.P(x, z, d) for l, d in ((lin[0], 0.10), (lin[1], 0.34)) for x, z in l]
    scultura._LONTANO.append((CO, v, [[0, 1, 4, 3], [1, 2, 5, 4]]))
    # muretto dietro la cornice: il muro e' piu' alto del tetto
    prisma(IN, [(-LX, tetto(LX) - 0.3), (LX, tetto(LX) - 0.3), (LX, tetto(LX) + 0.02), (0.0, COLMO + 0.02), (-LX, tetto(LX) + 0.02)], -SP - 0.02, -SP + 0.05)
    # croce di ferro a traliccio
    z0 = COLMO + 0.12
    for q in LAT:
        tube(FE, (q * 0.045, z0, -0.12), (q * 0.045, z0 + 1.18, -0.12), 0.013, 0.013, 5)
        tube(FE, (-0.62, z0 + 0.66 + q * 0.045, -0.12), (0.62, z0 + 0.66 + q * 0.045, -0.12), 0.013, 0.013, 5)
        tube(FE, (q * 0.62, z0 + 0.58, -0.12), (q * 0.62, z0 + 0.74, -0.12), 0.016, 0.016, 5)
    tube(FE, (-0.08, z0 + 1.18, -0.12), (0.08, z0 + 1.18, -0.12), 0.016, 0.016, 5)
    for k in range(9):
        tube(FE, (-0.045 if k % 2 else 0.045, z0 + 0.13 * k, -0.12), (0.045 if k % 2 else -0.045, z0 + 0.13 * (k + 1), -0.12), 0.007, 0.007, 4)
    for k in range(10):
        tube(FE, (-0.62 + 0.124 * k, z0 + 0.66 + (0.045 if k % 2 else -0.045), -0.12), (-0.62 + 0.124 * (k + 1), z0 + 0.66 - (0.045 if k % 2 else -0.045), -0.12), 0.007, 0.007, 4)
    disco(CO, 0.0, COLMO + 0.07, 0.14, -0.30, 0.06, 10)


def rosone(D):
    # mostra: modanatura di fuori, gola delle foglie, tondino, gola delle fogliette, fascia delle palmette, sguancio liscio
    tornito(CQ, 0.0, RZ, [(2.13, -0.05), (2.13, 0.035), (2.115, 0.060), (2.085, 0.060), (2.075, 0.075), (2.035, 0.080), (2.02, 0.060), (1.98, -0.05), (1.98, -0.10)], 56)
    tornito(SB, 0.0, RZ, [(2.03, 0.03), (1.92, -0.09), (1.80, -0.17), (1.80, -0.30), (2.03, -0.30)], 48)
    tornito(PC, 0.0, RZ, [(1.825, -0.30), (1.825, -0.150), (1.810, -0.130), (1.785, -0.130), (1.772, -0.150), (1.772, -0.30)], 56)
    tornito(SB, 0.0, RZ, [(1.785, -0.30), (1.785, -0.185), (1.690, -0.245), (1.690, -0.30)], 48)
    tornito(PC, 0.0, RZ, [(1.700, -0.40), (1.700, -0.235), (1.685, -0.225), (1.672, -0.245), (1.672, -0.30), (1.530, -0.30), (1.522, -0.245), (1.500, -0.245), (1.490, -0.280), (1.490, -0.60), (1.700, -0.60)], 56)
    tornito(SB, 0.0, RZ, [(1.680, -0.32), (1.680, -0.256), (1.525, -0.274), (1.525, -0.32)], 48)
    for k in range(40):
        a = 2 * math.pi * (k + 0.5) / 40
        r = 1.812
        basso = math.sin(a) < -0.42
        scure(SG if basso else SF, SN if basso else SB, scala(D["foglia"], 0.355, 0.325, 0.20), r * math.cos(a), RZ + r * math.sin(a), -0.165, giro=a - math.pi / 2, inc=0.72)
    for k in range(76):
        a = 2 * math.pi * k / 76
        r = 1.690
        posa(SG if math.sin(a) < -0.42 else SF, scala(D["fogliolina"], 0.150, 0.125, 0.105), r * math.cos(a), RZ + r * math.sin(a), -0.250, giro=a - math.pi / 2, inc=0.45, s=1 if a < math.pi / 2 or a > 1.5 * math.pi else -1)
    for k in range(42):
        a = 2 * math.pi * (k + 0.5) / 42
        r = 1.528
        posa(SG if math.sin(a) < -0.55 else SF, scala(D["palmetta"], 0.226, 0.150, 0.150), r * math.cos(a), RZ + r * math.sin(a), -0.270, giro=a - math.pi / 2, inc=0.10)
    # vetro e telaio
    d = -0.54
    cerchio = lambda r, n=48: [(r * math.cos(2 * math.pi * i / n), RZ + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    prisma(VB, cerchio(1.51, 40), d - 0.05, d)
    disco(VV, 0.0, RZ, 0.20, d - 0.02, d + 0.006, 20)
    meta = lambda r: float(np.interp(r, [0.20, 0.59, 1.0], [0.090, 0.130, 0.250]))
    for k in range(4):                                       # croce patente di vetri verdi
        a = math.pi / 2 * k
        c, s = math.cos(a), math.sin(a)
        q = lambda r, t: (r * c - t * s, RZ + r * s + t * c)
        rr = [0.17, 0.35, 0.59, 0.80, 0.985]
        prisma(VV, [q(r, -meta(r)) for r in rr] + [q(r, meta(r)) for r in rr[::-1]], d - 0.02, d + 0.006)
        for t in LAT:
            p = [q(r, t * meta(r)) for r in rr]
            for (xa, za), (xb, zb) in zip(p, p[1:]):
                tube(PM, (xa, za, d + 0.012), (xb, zb, d + 0.012), 0.020, 0.020, 4)
        e = a + math.pi / 4
        tube(PM, (0.20 * math.cos(e), RZ + 0.20 * math.sin(e), d + 0.012), (1.0 * math.cos(e), RZ + 1.0 * math.sin(e), d + 0.012), 0.020, 0.020, 4)
    for r, g, n in ((0.20, 0.026, 24), (0.59, 0.019, 36), (1.0, 0.024, 48)):
        anello(PM, cerchio(r - g, n), cerchio(r + g, n), [(0, d - 0.01), (0, d + 0.022), (0.5, d + 0.032), (1, d + 0.022), (1, d - 0.01)])
    for k in range(12):                                      # dodici archi intrecciati, dal nodo k al nodo k + 2
        a = 2 * math.pi * (k + 1) / 12
        c, s = math.cos(a), math.sin(a)
        p = []
        for i in range(9):
            t = math.pi * i / 8
            u, v = 0.50 * math.cos(t), 0.866 + 0.605 * math.sin(t) ** 0.9
            p.append((v * c - u * s, RZ + v * s + u * c))
        for (xa, za), (xb, zb) in zip(p, p[1:]):
            tube(PM, (xa, za, d + 0.010), (xb, zb, d + 0.010), 0.018, 0.018, 4)


def finestre():
    for k in (-1, 0, 1):
        x = k * FX
        fuori, dentro = finestra(x, 0.612, FA, 7.12), finestra(x, 0.402, 9.93, 7.12)
        gcr.aperto(LI, dentro, fuori, [(0.0, -0.46), (0.0, -0.300), (0.06, -0.290), (0.93, -0.030), (1.0, 0.004), (1.0, -0.46)])
        box(LI, x - 0.62, x + 0.62, 7.00, 7.20, -0.46, -0.01)
        vetro = [(x + 0.42, 7.15)] + ogiva(x, FI, 0.42, 9.96, 6) + [(x - 0.42, 7.15)]
        prisma(VF, vetro, -0.47, -0.42)
        for z in (7.24, 7.76, 8.28, 8.80, 9.32):
            box(FE, x - 0.40, x + 0.40, z - 0.012, z + 0.012, -0.425, -0.400)
        for a, b in (((0.0, 7.2), (0.0, 9.32)), ((0.0, 9.32), (0.13, 9.72)), ((0.0, 9.32), (-0.13, 9.72)), ((0.13, 9.72), (0.17, 9.77)), ((-0.13, 9.72), (-0.17, 9.77))):
            tube(FE, (x + a[0], a[1], -0.412), (x + b[0], b[1], -0.412), 0.012, 0.012, 4)
    # il cordone gira attorno alle finestre e corre in piano fino ai campanili
    w, za, zb = 0.700, 10.255, 7.085
    p = [(-LX, zb)]
    for k in (-1, 0, 1):
        x = k * FX
        p += [(x - w, zb)] + ogiva(x, FI, w, za, 7)[::-1] + [(x + w, zb)]
    p += [(LX, zb)]
    cordone(CR, [(x, z, 0.030) for x, z in p], 0.064, 0.170, 6, 0.42, 2)
    for k in (-1, 0, 1):                                     # listello liscio di fuori, sfondo del cordone
        x = k * FX
        gcr.aperto(CO, [(x + 0.612, 7.0)] + ogiva(x, FI, 0.612, FA, 7) + [(x - 0.612, 7.0)], [(x + 0.795, 7.0)] + ogiva(x, FI, 0.795, 10.43, 7) + [(x - 0.795, 7.0)], [(0.0, -0.02), (0.0, 0.012), (0.80, 0.012), (0.84, 0.050), (1.0, 0.040), (1.0, -0.02)])
    b = [-LX] + [v for k in (-1, 0, 1) for v in (k * FX - 0.612, k * FX + 0.612)] + [LX]
    for a, c in ((-LX, -FX - 0.612), (-FX + 0.612, -0.612), (0.612, FX - 0.612), (FX + 0.612, LX)):
        box(CN, a, c, 6.925, 7.020, -0.05, 0.055)
        box(CO, a, c, 7.015, 7.150, -0.05, 0.016)


# ---- portale -------------------------------------------------------------------------------------------------------------------------------
def portale(D):
    # cappuccio, fascia delle foglie, tondino, fascia stretta
    gcr.aperto(CN, ghiera(1.775), ghiera(1.840), [(0.0, -0.02), (0.0, 0.170), (0.25, 0.200), (0.70, 0.200), (1.0, 0.170), (1.0, -0.02)])
    gcr.aperto(SB, ghiera(1.50), ghiera(1.785), [(0.0, -0.02), (0.0, 0.045), (1.0, 0.075), (1.0, -0.02)])
    gcr.aperto(PC, ghiera(1.480), ghiera(1.512), [(0.0, -0.02), (0.0, 0.080), (0.5, 0.098), (1.0, 0.080), (1.0, -0.02)])
    gcr.aperto(SB, ghiera(1.400), ghiera(1.490), [(0.0, -0.10), (0.0, 0.012), (1.0, 0.030), (1.0, -0.10)])
    meta = [(x, z) for x, z in ghiera(1.505, 24) if x > -1e-6]
    for x, z, a, p in lungo_arco(meta, 0.262):
        for s in LAT:                                        # le foglie salgono dai due lati verso la chiave
            scure(SF, SB, scala(D["foglia"], p * 1.18, 0.270, 0.215), s * x, z, 0.046, giro=s * (a - math.pi), s=s)
    for x, z, a, p in lungo_arco([(x, z) for x, z in ghiera(1.446, 20) if x > -1e-6], 0.150):
        for s in LAT:
            posa(SF, scala(D["tralcio"], p, 0.125, 0.30), s * x, z, 0.016, giro=s * a, s=s)
    # archivolto e piedritti: gola, piatto obliquo, modanature che rientrano
    prof = [(0.0, -0.46), (0.0, -0.395), (0.045, -0.370), (0.085, -0.375), (0.110, -0.330), (0.150, -0.305), (0.200, -0.310), (0.225, -0.270), (0.270, -0.255), (0.300, -0.240), (0.740, -0.075), (0.770, -0.085), (0.800, -0.050), (0.850, -0.035), (0.880, -0.045),
            (0.910, 0.000), (0.955, 0.020), (1.0, 0.012), (1.0, -0.46)]
    gcr.aperto(PC, ghiera(1.0, 14, 0.62), ghiera(1.425, 14, 0.62), prof)
    base = [(0.0, -0.46)] + [(t, d + 0.035) for t, d in prof[1:-1]] + [(1.06, 0.045), (1.06, -0.46)]
    for s in LAT:                                            # basi dei piedritti
        for z0, z1, k in ((-0.05, 0.42, 0.055), (0.42, 0.50, 0.075), (0.50, 0.56, 0.050), (0.56, 0.63, 0.022)):
            pl = [(s * (1.0 - k * 0.6 + 0.425 * t * 1.02), d + k) for t, d in snello([(t, d) for t, d in prof[1:-1]], 0.02)]
            pl = [(s * 1.44, -0.46), (s * 1.44, 0.03 + k)] + pl[::-1] + [(s * (1.0 - k * 0.6), -0.46)]
            scultura.lastra(ZO, pl if s < 0 else pl[::-1], z0, z1)
        # peducci
        c = s * 1.630
        box(CN, c - 0.252, c + 0.252, 3.405, 3.470, -0.05, 0.215)
        corsa(CQ, [(c - 0.215, 0.0), (c - 0.215, 0.165), (c + 0.215, 0.165), (c + 0.215, 0.0)], [(0.0, 3.290), (0.012, 3.300), (0.012, 3.360), (0.022, 3.366), (0.037, 3.400), (0.037, 3.410)], -0.20)
        for k in range(14):                                  # denti di sega nel listello
            x = c - 0.215 + 0.430 * (k + 0.5) / 14
            prisma(SB, [(x - 0.013, 3.352), (x + 0.013, 3.352), (x, 3.322)], 0.17, 0.182)
        for q in LAT:                                        # foglie che ricadono agli spigoli
            for z, w in ((3.285, 0.060), (3.245, 0.050)):
                scultura.lastra(SF, [(c + q * 0.205 - w / 2 * 1.2, 0.03), (c + q * 0.205 + w / 2 * 1.2, 0.03), (c + q * 0.205 + w / 2, 0.205), (c + q * 0.205 - w / 2, 0.205)], z - 0.045, z + 0.005)
        v = [kit.P(x, z, d) for z, h, e in ((3.04, 0.125, 0.105), (3.30, 0.158, 0.165)) for x, d in ((c - h, -0.05), (c + h, -0.05), (c + h, e), (c - h, e))]
        kit.add(SF, v, [[0, 1, 2, 3][::-1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        scure(SF, SB, D["peduccio"], c, 2.995, 0.100, inc=0.215)
        corsa(CQ, [(c - 0.125, 0.0), (c - 0.125, 0.105), (c + 0.125, 0.105), (c + 0.125, 0.0)], [(0.0, 3.020), (0.012, 3.026), (0.012, 3.040), (0.0, 3.046)], -0.10)
        v = [kit.P(x, z, d) for x, z, d in ((c - 0.115, 3.02, -0.05), (c + 0.115, 3.02, -0.05), (c + 0.115, 3.02, 0.095), (c - 0.115, 3.02, 0.095), (c - 0.095, 2.965, -0.05), (c + 0.095, 2.965, -0.05), (c + 0.095, 2.965, 0.075), (c - 0.095, 2.965, 0.075), (c, 2.880, -0.02))]
        kit.add(CO, v, [[0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [4, 8, 5], [5, 8, 6], [6, 8, 7], [7, 8, 4]])


def porta(D):
    for m, p in zip((BS, BM, BZ, BL), patina(D["lunetta"])):
        posa(m, p, 0.0, 0.0, -0.425)
    gcr.aperto(LE, ghiera(0.960, 14, 3.38), ghiera(1.02, 14, 3.38), [(0.0, -0.46), (0.0, -0.385), (1.0, -0.375), (1.0, -0.46)])
    # architrave di legno
    box(LE, -1.02, 1.02, 3.17, 3.385, -0.52, -0.400)
    for z, e in ((3.355, 0.030), (3.300, 0.018), (3.185, 0.022)):
        box(LE, -1.0, 1.0, z - 0.018, z + 0.018, -0.45, -0.400 + e)
    # battenti aperti contro i fianchi, rigati, con lo zoccolo d'ottone
    for q in LAT:
        box(LE, *tra(q, 0.655, 0.985), 0.0, 3.18, -0.50, -0.430)
        for k in range(4):
            x = 0.690 + 0.082 * k
            box(LE, *tra(q, x, x + 0.050), 0.46, 3.17, -0.44, -0.408)
        box(OT, *tra(q, 0.665, 0.980), 0.02, 0.45, -0.44, -0.400)
        for z in (0.07, 0.20, 0.33, 0.41):
            for x in (0.70, 0.82, 0.94):
                box(BS, *tra(q, x - 0.012, x + 0.012), z - 0.012, z + 0.012, -0.41, -0.392)
        box(LD, *tra(q, 0.62, 0.665), 0.0, 3.18, -1.05, -0.450)
    # bussola scura coi pannelli
    box(LD, -0.66, 0.66, 0.0, 3.20, -1.06, -0.98)
    for q in LAT:
        for z0, z1 in ((0.10, 0.62), (0.74, 1.02), (1.14, 2.02), (2.14, 2.42), (2.54, 3.06)):
            x0, x1 = tra(q, 0.075, 0.535)
            anello(LE, rett(x0 + 0.03, x1 - 0.03, z0 + 0.03, z1 - 0.03), rett(x0, x1, z0, z1), [(0, -0.985), (0, -0.965), (1, -0.955), (1, -0.985)])
        disco(OT, q * 0.045, 1.35, 0.022, -0.99, -0.925, 8)
        tube(OT, (q * 0.045, 1.22, -0.935), (q * 0.045, 1.44, -0.935), 0.010, 0.010, 5)
    box(LD, -0.012, 0.012, 0.02, 3.16, -0.99, -0.950)
    box(BU, -1.42, 1.42, 3.10, 5.30, -0.62, -0.50)
    box(GR, -1.44, 1.44, -1.2, 0.0, -1.1, 0.02)
    for m in (OM, LT, MC):                                   # sepolti: servono solo a far esistere i materiali della versione lontana
        box(m, -0.05, 0.05, -1.0, -0.9, -0.6, -0.5)


# ---- campanili -----------------------------------------------------------------------------------------------------------------------------
def croce_patente(c, z, r, stretta=0.050):
    """la croce traforata nel tondo: quattro bracci che si allargano fino al cerchio."""
    p = []
    for k in range(4):
        a = math.pi / 2 * k
        q = lambda u, v: (c + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a))
        p += [q(stretta * 1.3, -stretta), q(r * 0.60, -stretta * 1.5), q(r * 0.80, -r * 0.34)] + [q(r * math.cos(t), r * math.sin(t)) for t in (-0.52, -0.18, 0.18, 0.52)] + [q(r * 0.80, r * 0.34), q(r * 0.60, stretta * 1.5)]
    return p


def croce_potenziata(c, z):
    """croce di Gerusalemme: la grande coi bracci a T e quattro crocette, tutte traforate."""
    m, t, w, b = 0.335, 0.095, 0.036, 0.055
    q = []
    for k in range(4):
        a = math.pi / 2 * k
        f = lambda u, v: (c + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a))
        q += [f(w, -w), f(m - b, -w), f(m - b, -t), f(m, -t), f(m, t), f(m - b, t), f(m - b, w)]
    out = [q]
    for s in LAT:
        for e in LAT:
            x, y, u, v = c + s * 0.240, z + e * 0.240, 0.095, 0.022
            out.append([(x + v, y - v), (x + u, y - v), (x + u, y + v), (x + v, y + v), (x + v, y + u), (x - v, y + u), (x - v, y + v), (x - u, y + v), (x - u, y - v), (x - v, y - v), (x - v, y - u), (x + v, y - u)])
    return out


def colonnina(u, z0, z1, e):
    """fusto con la base e il collarino; da lontano un prisma a sei lati, e solo quello davanti."""
    r = 0.100
    kit.lathe(CL, u, e, z0, [(0.0, 0.138), (0.050, 0.140), (0.055, 0.122), (0.085, 0.116), (0.110, 0.126), (0.130, 0.104)], seg=10)
    tube(CL, (u, z0 + 0.12, e), (u, z1, e), r, r * 0.97, 10)
    kit.lathe(CP, u, e, z1 - 0.03, [(0.0, 0.112), (0.020, 0.126), (0.045, 0.112)], seg=10)
    p = [(u + 1.08 * r * math.cos(math.pi / 3 * k), e + 1.08 * r * math.sin(math.pi / 3 * k)) for k in range(6)]
    scultura._LONTANO.append((LI, [kit.P(x, z, d) for z in (z0, z1 + 0.02) for x, d in p], [[k, k + 6, (k + 1) % 6 + 6, (k + 1) % 6] for k in range(6)]))


def abaco(u, z, e0, e1, w, h):
    """lastra che corre sopra la coppia di capitelli, dal davanti al dietro."""
    for a, b, o in ((0.0, 0.34, 0.0), (0.30, 0.62, 0.018), (0.60, 1.0, 0.032)):
        box(CP, u - w - o, u + w + o, z + h * a, z + h * b, e0, e1 + o)
    scatola(CO, u - w - 0.02, u + w + 0.02, z, z + h, e0, e1 + 0.02)


def fodera(w, zi, za, z0, z1):
    """l'interno in ombra: una parete scura dietro il muro, aperta solo dove c'e' il vano."""
    solido(BU, rett(-1.38, 1.38, z0 - 0.1, z1), [([(w, z0)] + ogiva(0.0, zi, w, za, 4) + [(-w, z0)], None)], -SP - 0.10, -SP - 0.03)


def bifora(D, ricca):
    """terzo livello: specchiatura, arco cieco con la croce traforata e due archetti su colonnine doppie."""
    z0 = M2 + 0.13
    solido(MT, [(-TL, z0 - 0.2), (TL, z0 - 0.2), (TL, 19.02), (-TL, 19.02)], [([(-1.395, z0), (1.395, z0), (1.395, 18.37), (-1.395, 18.37)], None)], -0.08, 0.0)
    arco = [(0.90, z0)] + ogiva(0.0, 15.60, 0.90, 17.20, 9) + [(-0.90, z0)]
    solido(MT, [(-1.60, z0 - 0.2), (1.60, z0 - 0.2), (1.60, 18.5), (-1.60, 18.5)], [(arco, None)], -0.24, -0.08)
    gcr.aperto(LI, [(0.86, z0)] + ogiva(0.0, 15.60, 0.86, 17.13, 9) + [(-0.86, z0)], arco, [(0.0, -0.25), (0.0, -0.20), (1.0, -0.076), (1.0, -0.25)])
    vano = [(0.90, z0), (0.90, 15.60), (0.78, 15.60)] + ogiva(0.45, 15.60, 0.33, 16.17, 6)[1:-1] + [(0.12, 15.60), (-0.12, 15.60)] + ogiva(-0.45, 15.60, 0.33, 16.17, 6)[1:-1] + [(-0.78, 15.60), (-0.90, 15.60), (-0.90, z0)]
    croce = croce_patente(0.0, 16.51, 0.295)
    q = [(-1.40, z0 - 0.2), (1.40, z0 - 0.2), (1.40, 18.4), (-1.40, 18.4)]
    piana(LI, q, -0.22, [vano])
    solido(LP, q, [(vano, None), (croce, None)], -0.26, -0.22)                       # la pelle chiara, e dietro la grossezza del muro in ombra
    solido(LP, [(-1.40, z0 - 0.2), (1.40, z0 - 0.2), (1.40, 16.195), (-1.40, 16.195)], [(vano, None)], -SP - 0.02, -0.255)
    solido(OQ, rett(-1.38, 1.38, 16.190, 18.4), [(croce, None)], -SP - 0.02, -0.255)
    piana(OM, croce, -0.210)
    anello(CQ, [(0.297 * math.cos(2 * math.pi * k / 20), 16.51 + 0.297 * math.sin(2 * math.pi * k / 20)) for k in range(20)], [(0.330 * math.cos(2 * math.pi * k / 20), 16.51 + 0.330 * math.sin(2 * math.pi * k / 20)) for k in range(20)], [(0, -0.23), (0, -0.205), (1, -0.205), (1, -0.23)])
    fodera(0.88, 15.60, 16.19, z0, 18.7)
    for u in (-0.82, 0.0, 0.82):
        abaco(u, 15.490, -SP - 0.02, -0.180, 0.135, 0.11)
        for e in (-0.32, -SP + 0.05):
            colonnina(u, z0, 15.13, e)
            kit.lathe(CP, u, e, 15.13, [(0.0, 0.106), (0.05, 0.118), (0.115, 0.165)], seg=8)
            box(CP, u - 0.135, u + 0.135, 15.235, 15.262, e - 0.135, e + 0.135)
            scatola(LI, u - 0.122, u + 0.122, 15.14, 15.50, e - 0.122, e + 0.122)
            box(CL, u - 0.122, u + 0.122, 15.255, 15.495, e - 0.122, e + 0.122)
            if e > -0.4:
                t = scala(D["tondo"], 0.245, 0.300, 0.22)
                posa(SF, t, u, 15.262, e + 0.120, kz=1.0)
                if ricca:
                    for s in LAT:
                        if abs(u) < 0.1 or s * u < 0:
                            with faccia(u, e, s, 0.0, 0.120):
                                posa(SF, t, 0.0, 15.262, 0.0, kz=1.0)


def trifora(D, ricca):
    """quarto livello: specchiatura con cinque archetti, arco cieco con la croce di Gerusalemme, tre archetti su colonnine doppie."""
    z0 = 19.42
    su = []
    for k in (2, 1, 0, -1, -2):
        a = ogiva(0.578 * k, 24.40, 0.225, 24.77, 4)
        su += [(a[0][0], 24.33)] + a + [(a[-1][0], 24.33)]
    su[0], su[-1] = (su[0][0], 24.2), (su[-1][0], 24.2)
    buco = [(-1.381, z0), (1.381, z0)] + su
    solido(MT, [(-TL, z0 - 0.2), (TL, z0 - 0.2), (TL, 25.40), (-TL, 25.40)], [(buco, None)], -0.08, 0.0)
    for k in range(5):
        a = ogiva(0.578 * (k - 2), 24.40, 0.225, 24.77, 4)
        piana(CO, ogiva(0.578 * (k - 2), 24.40, 0.262, 24.83, 2) + ogiva(0.578 * (k - 2), 24.40, 0.225, 24.77, 2)[::-1], 0.014)
        gcr.aperto(CQ, a, ogiva(0.578 * (k - 2), 24.40, 0.262, 24.83, 4), [(0.0, -0.05), (0.0, 0.016), (1.0, 0.016), (1.0, -0.02)])
    for k in range(4):
        x = 0.578 * (k - 1.5)
        box(LI, x - 0.050, x + 0.050, 24.13, 24.34, -0.09, -0.010)
        for z in (24.12, 24.29):
            box(CQ, x - 0.066, x + 0.066, z, z + 0.045, -0.09, 0.012)
    arco = [(1.12, z0)] + ogiva(0.0, 21.75, 1.12, 23.72, 9) + [(-1.12, z0)]
    solido(MT, [(-1.60, z0 - 0.2), (1.60, z0 - 0.2), (1.60, 25.0), (-1.60, 25.0)], [(arco, None)], -0.24, -0.08)
    gcr.aperto(LI, [(1.08, z0)] + ogiva(0.0, 21.75, 1.08, 23.65, 9) + [(-1.08, z0)], arco, [(0.0, -0.25), (0.0, -0.20), (1.0, -0.076), (1.0, -0.25)])
    vano = [(1.12, z0), (1.12, 21.72), (1.015, 21.72)]
    for k in (1, 0, -1):
        vano += ogiva(0.755 * k, 21.72, 0.26, 22.13, 5)[1 if k < 2 else 0:-1] + ([(0.755 * k - 0.26, 21.72), (0.755 * k - 0.495, 21.72)] if k > -1 else [])
    vano += [(-1.015, 21.72), (-1.12, 21.72), (-1.12, z0)]
    croci = [(c, None) for c in croce_potenziata(0.0, 22.82)]
    q = [(-1.40, z0 - 0.2), (1.40, z0 - 0.2), (1.40, 24.9), (-1.40, 24.9)]
    solido(LQ, q, [(vano, None)] + croci, -0.26, -0.22)
    piana(LT, q, -0.22, [vano])
    for c, _ in croci:
        piana(OM, c, -0.210)
    solido(LP, [(-1.40, z0 - 0.2), (1.40, z0 - 0.2), (1.40, 22.20), (-1.40, 22.20)], [(vano, None)], -SP - 0.02, -0.255)
    solido(OQ, rett(-1.38, 1.38, 22.195, 24.9), croci, -SP - 0.02, -0.255)
    for z in (19.55, 20.30):                                 # ringhiera di ferro dentro la cella
        box(FF, -1.12, 1.12, z - 0.014, z + 0.014, -0.80, -0.775)
    for k in range(17):
        x = -1.04 + 0.13 * k
        box(FF, x - 0.007, x + 0.007, 19.44, 20.30, -0.795, -0.780)
    fodera(1.10, 21.72, 22.15, z0, 25.2)
    for u in (-1.06, -0.3775, 0.3775, 1.06):
        abaco(u, 21.610, -SP - 0.02, -0.170, 0.140, 0.11)
        for e in (-0.32, -SP + 0.05):
            colonnina(u, z0, 21.32, e)
            scatola(CO, u - 0.135, u + 0.135, 21.33, 21.62, e - 0.135, e + 0.135)
            posa(SF, D["cap_foglie"] if e > -0.4 and ricca else D["cap_foglie_m"], u, 21.320, e, 0.94, kz=1.0)


def monofora():
    """secondo livello: finestra strombata ad arco acuto."""
    f = lambda w, za: [(w, 7.14)] + ogiva(0.0, 9.05, w, za, 7) + [(-w, 7.14)]
    solido(MT, [(-TL, 6.95), (TL, 6.95), (TL, 12.72), (-TL, 12.72)], [(f(0.595, 10.13), None)], -SP, 0.0)
    gcr.aperto(LI, f(0.400, 9.73), f(0.597, 10.13), [(0.0, -0.62), (0.0, -0.330), (0.08, -0.310), (0.94, -0.030), (1.0, 0.004), (1.0, -0.62)])
    box(LI, -0.60, 0.60, 7.05, 7.20, -0.62, -0.01)
    box(BU, -0.75, 0.75, 7.0, 10.3, -0.75, -0.55)
    for s in LAT:                                            # altoparlanti
        x = s * 0.17
        kit.lathe(CE, x, -0.12, 7.27, [(0.0, 0.03), (0.02, 0.07), (0.10, 0.07), (0.12, 0.03)], seg=8)
        v = [kit.P(x + (i * w), z, d) for w, h, d in ((0.055, 0.045, -0.12), (0.150, 0.085, 0.09)) for i, z in ((-1, 7.345 - h), (1, 7.345 - h), (1, 7.345 + h), (-1, 7.345 + h))]
        kit.add(CE, v, [[0, 1, 2, 3][::-1], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        kit.add(BU, [kit.P(x + i * 0.143, 7.345 + j * 0.078, 0.082) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]])


def feritoia():
    solido(MT, [(-TL, 2.75), (TL, 2.75), (TL, 6.96), (-TL, 6.96)], [(rett(-0.295, 0.295, 3.45, 5.32), None)], -SP, 0.0)
    a, b = rett(-0.14, 0.14, 3.62, 5.08), rett(-0.297, 0.297, 3.448, 5.322)
    anello(LI, a, b, [(0, -0.60), (0, -0.300), (1, 0.003), (1, -0.60)])
    box(BU, -0.20, 0.20, 3.5, 5.2, -0.45, -0.34)


def torri(D):
    for s in LAT:
        c = s * TX
        for nx, nd in ((0, 1), (s, 0), (-s, 0), (0, -1)):
            davanti, dentro = nd > 0, nx == -s
            with faccia(c, TD, nx, nd, TL):
                w = TL if nd else TL - SP * 0.98             # i fianchi stanno fra davanti e dietro
                if davanti:
                    box(MG, -TL, TL, -1.2, 2.80, -SP, 0.0)
                    feritoia()
                    monofora()
                else:                                        # fianchi e retro lisci fin sotto le bifore (stimati)
                    box(MG, -TL, TL, -1.2, 2.80, -SP, 0.0)
                    box(MT, -TL, TL, 2.75, 12.72, -SP, 0.0)
                bifora(D, davanti)
                trifora(D, davanti)
                box(MT, -TL, TL, 25.36, 25.95, -0.45, 0.0)
        with faccia(c, TD, 0, 1, 0.0):
            attorno([(0.0, 6.940), (0.030, 6.950), (0.042, 6.985), (0.060, 7.010), (0.062, 7.060), (0.040, 7.095), (0.0, 7.150)], mat=CN, lontano=CN)
            attorno([(0.0, 12.670), (0.022, 12.680), (0.030, 12.715), (0.012, 12.722)])
            attorno([(0.010, 12.715), (0.045, 12.735), (0.070, 12.770), (0.080, 12.800), (0.080, 12.860), (0.062, 12.885), (0.062, 12.925), (0.0, 12.955)], mat=CN, lontano=CN)
            attorno([(0.0, 18.925), (0.026, 18.935), (0.034, 18.965), (0.022, 18.990), (0.040, 19.005), (0.055, 19.030), (0.080, 19.055), (0.120, 19.160), (0.170, 19.270), (0.178, 19.300)])
            attorno([(0.170, 19.290), (0.200, 19.305), (0.208, 19.390), (0.185, 19.420), (0.0, 19.445)], mat=CN, lontano=CN)
            attorno([(0.0, 25.345), (0.022, 25.360), (0.040, 25.395), (0.042, 25.440), (0.020, 25.470), (0.0, 25.485)], mat=CQ)
            n = round(2 * TL / 0.1005)
            for nx, nd in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                with faccia(0.0, 0.0, nx, nd, TL):           # dentelli a punta
                    if nd < 0:
                        continue
                    scatola(PL, -TL - 0.02, TL + 0.02, 25.47, 25.69, -0.05, 0.020)
                    for k in range(n):
                        x, w = -TL + 2 * TL * (k + 0.5) / n, 0.040
                        v = [kit.P(a, z, d) for a, z, d in ((x - w, 25.47, 0.0), (x + w, 25.47, 0.0), (x + w, 25.655, 0.0), (x, 25.735, 0.0), (x - w, 25.655, 0.0), (x - w, 25.47, 0.034), (x + w, 25.47, 0.034), (x + w, 25.640, 0.034), (x, 25.715, 0.026), (x - w, 25.640, 0.034))]
                        kit.add(DE, v, [[5, 6, 7, 8, 9], [0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9]])
            attorno([(0.0, 25.735), (0.040, 25.745), (0.048, 25.800), (0.030, 25.825), (0.045, 25.860), (0.050, 25.880), (0.0, 25.885)])
            # cornicione a guscio: a sinistra davanti ne manca un pezzo
            a, prof, nero = TL, [(0.020, 25.875), (0.055, 25.885), (0.058, 25.915), (0.075, 25.935), (0.110, 26.010), (0.150, 26.060), (0.168, 26.075)], [(0.160, 26.060), (0.176, 26.070), (0.180, 26.150), (0.150, 26.175), (0.0, 26.185)]
            pezzi = [[(-a, 0.0), (-a, a), (a, a), (a, 0.0)], [(a, 0.0), (a, -a), (-a, -a), (-a, 0.0)]]
            if s < 0:
                pezzi = [[(-a, 0.0), (-a, a), (-1.565, a)], [(-1.015, a), (a, a), (a, 0.0)], pezzi[1]]
            for pl in pezzi:
                cornice(pl, prof, -0.40)
                cornice(pl, nero, -0.44, mat=CN, lontano=CN)
            box(MT, -TL + 0.1, TL - 0.1, 25.6, 25.80, -TL + 0.1, TL - 0.1)       # terrazza infossata
            for z in (12.60, 19.15):                         # solai
                box(BU, -TL + 0.3, TL - 0.3, z, z + 0.33, -TL + 0.3, TL - 0.3)
            box(BU, -TL + 0.3, TL - 0.3, 25.2, 25.62, -TL + 0.3, TL - 0.3)
            if s > 0:                                        # due campane nella bifora di destra
                for x, z, k in ((-0.42, 14.25, 1.0), (0.45, 14.10, 0.85)):
                    kit.lathe(CM, x, 0.95, z, [(0.0, 0.30 * k), (0.04, 0.29 * k), (0.12, 0.225 * k), (0.28, 0.175 * k), (0.40, 0.15 * k), (0.47, 0.09 * k), (0.50, 0.02)], seg=14)
                    tube(FE, (x, z + 0.48, 0.95), (x, z + 0.70, 0.95), 0.022, 0.022, 5)
                box(LD, -1.45, 1.45, 14.86, 14.98, 0.88, 1.02)


# ---- zoccolo e pietre schiarite ---------------------------------------------------------------------------------------------------------------
def zoccolo():
    prof = [(0.055, -1.2), (0.055, 0.440), (0.070, 0.460), (0.070, 0.500), (0.045, 0.530), (0.030, 0.560), (0.0, 0.590)]
    for s in LAT:
        cornice([(s * 1.44, 0.0), (s * LX, 0.0)][::s], prof, -0.10, 0.03, ZO, ZO)
        with faccia(s * TX, TD, 0, 1, 0.0):
            attorno(prof, -0.10, 0.03, ZO, ZO)


def macchie():
    """i conci da cui e' caduta la patina nera: fitti in basso e sotto i marcapiani, sparsi altrove."""
    c = random.Random(37)
    vani = [(-1.95, 1.95, 2.5, 6.2), (-2.25, 2.25, 12.6, 17.2)] + [(k * FX - 0.85, k * FX + 0.85, 6.9, 10.6) for k in (-1, 0, 1)]

    def fila(z0, z1, a, b, quanto, d, passo=0.262, vani=()):
        z = z0
        while z < z1 - 0.05:
            x = a + c.uniform(-0.5, 0.0)
            while x < b:
                w = c.choice((0.42, 0.50, 0.55, 0.62))
                u, v = max(a, x), min(b, x + w)
                t = c.random()
                if v - u > 0.14 and t < quanto((u + v) / 2, z) and not any(v > e[0] and u < e[1] and z + passo > e[2] and z < e[3] for e in vani):
                    box(MQ, u, v, z + 0.004, z + passo - 0.004, d - 0.02, d + 0.007)
                    piana(MC, rett(u, v, z + 0.004, z + passo - 0.004), d + 0.012)
                x += w
            z += passo
    onda = lambda x: 0.35 * math.sin(1.7 * x + 0.6) + 0.22 * math.sin(4.1 * x)
    fila(2.55, 3.60, -LX, LX, lambda x, z: 0.95 if z < 2.75 + onda(x) else 0.10, 0.0, 0.262, vani)
    fila(5.85, 6.90, -LX, LX, lambda x, z: 0.75 if z > 6.55 + 0.5 * onda(x) else 0.10, 0.0, 0.262, vani)
    fila(3.60, 5.85, -LX, LX, lambda x, z: 0.05, 0.0, 0.262, vani)
    fila(7.30, 10.4, -LX, LX, lambda x, z: 0.10, 0.0, 0.262, vani)
    fila(10.50, 12.90, -LX, LX, lambda x, z: 0.34 if x > -1.5 and z < 12.0 else 0.10, 0.0, 0.262, vani)
    fila(17.3, 18.6, -LX, LX, lambda x, z: 0.05, 0.0, 0.262, vani)
    # sotto il rosone: la colata chiara
    for k in range(9):
        a = math.radians(208 + 13 * k)
        x, z = 2.24 * math.cos(a), RZ + 2.24 * math.sin(a)
        prisma(MC, [(x - 0.27, z - 0.13 - 0.10 * c.random()), (x + 0.27, z - 0.13 - 0.10 * c.random()), (x + 0.27, z + 0.13), (x - 0.27, z + 0.13)], -0.02, 0.006)
    for s in LAT:
        with faccia(s * TX, TD, 0, 1, TL):
            v = [(-0.62, 0.62, 6.9, 10.3), (-0.33, 0.33, 3.4, 5.4)]
            fila(2.80, 3.45, -TL, TL, lambda x, z: 0.80 if z < 2.95 + onda(x + s) else 0.12, 0.0, 0.262, v)
            fila(6.10, 6.92, -TL, TL, lambda x, z: 0.80 if z > 6.45 + 0.6 * onda(x - s) else 0.15, 0.0, 0.262, v)
            fila(7.30, 12.6, -TL, TL, lambda x, z: 0.10, 0.0, 0.262, v)
            fila(18.42, 18.92, -TL, TL, lambda x, z: 0.85, 0.0, 0.250)
            fila(24.88, 25.34, -TL, TL, lambda x, z: 0.60, 0.0, 0.230)


# ---- navata, crociera, cupola, absidi --------------------------------------------------------------------------------------------------------------
NX, NG, NC = 5.55, 17.00, 19.20                             # navata: mezza larghezza, gronda, colmo
CD, CZ = -26.2, 19.7                                        # crociera: centro, gronda del tamburo


def navata():
    box(IN, -NX, NX, -1.2, NG, -20.0, -1.12)
    box(IN, -NX, NX, 5.4, NG, -1.2, -SP)
    p = [(-NX - 0.25, NG - 0.05), (0.0, NC), (NX + 0.25, NG - 0.05)]
    v = [kit.P(x, z + h, d) for d in (-20.0, -SP) for h in (0.0, 0.14) for x, z in p]
    kit.add(ME, v, [[0, 3, 4, 1], [1, 4, 5, 2], [6, 7, 10, 9], [7, 8, 11, 10], [3, 9, 10, 4], [4, 10, 11, 5], [0, 1, 7, 6], [1, 2, 8, 7], [0, 6, 9, 3], [2, 5, 11, 8]])
    for d in (-3.4, -6.1, -8.7, -11.3, -13.9, -16.5, -19.0):       # costoloni e lucernari
        v = [kit.P(x, z + h, d + e) for e in (-0.09, 0.09) for h in (0.10, 0.21) for x, z in p]
        kit.add(CE, v, [[0, 3, 4, 1], [1, 4, 5, 2], [6, 7, 10, 9], [7, 8, 11, 10], [3, 9, 10, 4], [4, 10, 11, 5]])
    for s in LAT:
        for d in (-4.7, -10.0, -15.2):
            q = [(s * 0.85, 0.85), (s * 2.6, 0.85), (s * 2.6, -0.85), (s * 0.85, -0.85)]
            v = [kit.P(x, NC - (NC - NG + 0.05) * abs(x) / (NX + 0.25) + h, d + e) for h in (0.10, 0.24) for x, e in q]
            f = [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
            kit.add(PM, v, f if s < 0 else [k[::-1] for k in f])
        # navatella bassa e archi rampanti
        box(IN, *tra(s, NX - 0.1, 8.20), -1.2, 6.90, -19.9, -3.30)
        box(CE, *tra(s, NX - 0.1, 8.30), 6.88, 7.05, -19.9, -3.30)
        for d in (-3.75, -8.7, -13.8):
            prisma(IN, [(s * (NX - 0.05), 9.6), (s * 8.05, 6.9), (s * 8.05, 7.9), (s * (NX - 0.05), 13.4)], d - 0.28, d + 0.28)
            box(IN, *tra(s, 7.45, 8.22), 6.9, 8.2, d - 0.32, d + 0.32)
        for d in (-6.2, -11.2, -16.3):                       # finestre della navata, stimate
            with faccia(s * NX, d, s, 0, 0.0):
                f = lambda w, za: [(w, 11.2)] + ogiva(0.0, 13.6, w, za, 5) + [(-w, 11.2)]
                anello(LI, f(0.45, 14.4), f(0.62, 14.68), [(0, -0.02), (0, 0.03), (1, 0.03), (1, -0.02)])
                prisma(VF, f(0.46, 14.41), -0.02, 0.008)
        cornice([(s * NX, -20.0), (s * NX, -SP)][::-s], [(0.0, 16.55), (0.05, 16.57), (0.10, 16.75), (0.16, 16.85), (0.16, 16.95)], -0.10, 0.04)


def cerchio(cx, cd, r, n, a0=0.0, a1=2 * math.pi):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cd + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if abs(a1 - a0 - 2 * math.pi) < 1e-6 else 1))]


def tamburo(mat, pl, z0, z1):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pl, pl[1:] + pl[:1]))
    scultura.lastra(mat, pl if area > 0 else pl[::-1], z0, z1)


def cupola():
    box(IN, -6.85, 6.85, -1.2, 17.4, -33.0, -19.6)
    box(CE, -6.95, 6.95, 17.38, 17.55, -33.1, -19.5)
    tamburo(IN, cerchio(0.0, CD, 6.05, 40), 17.3, CZ - 0.2)
    tamburo(CO, cerchio(0.0, CD, 6.22, 40), CZ - 0.35, CZ - 0.12)
    tamburo(IN, cerchio(0.0, CD, 6.10, 40), CZ - 0.2, CZ + 0.15)
    # ottagono a falde
    r = [(5.65, CZ + 0.10), (4.10, CZ + 1.95), (2.10, CZ + 4.30), (0.0, 26.0)]
    v = [kit.P(x, z, d) for q, z in r[:-1] for x, d in cerchio(0.0, CD, q, 8, math.pi / 8, 2 * math.pi + math.pi / 8)[:8]] + [kit.P(0.0, r[-1][1], CD)]
    f = [[j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i] for j in range(2) for i in range(8)] + [[16 + i, 16 + (i + 1) % 8, 24] for i in range(8)] + [list(range(8))[::-1]]
    kit.add(CU, v, f)
    for i in range(8):                                       # nervature sugli spigoli
        p = [(q * math.cos(math.pi / 8 + math.pi / 4 * i), z + 0.03, CD + q * math.sin(math.pi / 8 + math.pi / 4 * i)) for q, z in r]
        for a, b in zip(p, p[1:]):
            tube(CE, a, b, 0.07, 0.07, 5)
    kit.lathe(CE, 0.0, CD, 25.9, [(0.0, 0.30), (0.15, 0.26), (0.25, 0.12), (0.45, 0.16), (0.60, 0.03)], seg=10)
    tube(FE, (0.0, 26.4, CD), (0.0, 27.5, CD), 0.03, 0.02, 6), tube(FE, (-0.32, 27.1, CD), (0.32, 27.1, CD), 0.022, 0.022, 6)
    # tre absidi con mezzi coni di coppi a raggiera
    for cx, cd, r, a0 in ((-6.75, CD - 0.1, 6.35, math.pi / 2), (6.75, CD - 0.1, 5.95, -math.pi / 2), (-0.3, -33.0, 5.60, math.pi)):
        pl = cerchio(cx, cd, r, 20, a0, a0 + math.pi)
        tamburo(IN, pl, -1.2, 14.0)
        tamburo(CO, cerchio(cx, cd, r + 0.14, 20, a0, a0 + math.pi), 13.80, 14.0)
        su = cerchio(cx, cd, r + 0.30, 20, a0, a0 + math.pi)
        n, cima = len(su), (cx, 17.3, cd)
        v = [kit.P(x, 13.98, d) for x, d in su] + [kit.P(*cima)] + [kit.P(x, 13.90, d) for x, d in su]
        kit.add(TE, v, [[i, i + 1, n] for i in range(n - 1)] + [[n + 1 + i, n + 2 + i, i + 1, i] for i in range(n - 1)] + [[n + 1 + i for i in range(n)][::-1], [n - 1, 0, n], [0, n - 1, 2 * n, n + 1]])
        for i in range(0, n):                                # file di coppi rialzate
            x, d = su[i]
            tube(TQ, (x, 14.02, d), (cx + (x - cx) * 0.08, 17.08, cd + (d - cd) * 0.08), 0.085, 0.030, 5)
        for t in (0.25, 0.5, 0.75):                          # finestre strette, stimate
            a = a0 + math.pi * t
            with faccia(cx, cd, math.cos(a), math.sin(a), r * math.cos(math.pi / 40)):
                f = lambda w, za: [(w, 9.2)] + ogiva(0.0, 11.4, w, za, 5) + [(-w, 9.2)]
                anello(LI, f(0.38, 12.1), f(0.52, 12.34), [(0, -0.04), (0, 0.05), (1, 0.05), (1, -0.04)])
                prisma(VF, f(0.39, 12.11), -0.04, 0.020)


# ---- sagrato -------------------------------------------------------------------------------------------------------------------------------
def gradini():
    xa, xb = -2.40, 2.40
    box(GR, -2.62, 2.60, -1.2, 0.0, -0.05, 2.75)
    for s in LAT:                                            # il pianerottolo entra fra i campanili
        box(GR, *tra(s, 2.55, LX + 0.2), -1.2, -0.004, -0.05, 0.62)
    for k in range(3):
        z, d = -0.146 * (k + 1), 2.75 + 0.33 * (k + 1)
        if k < 2:
            box(GR, xa - 0.02, xb, -1.2, z, 2.60, d)
        z = -0.146 * k
        box(GR, xa - 0.02, xb + 0.02, z - 0.050, z + (0.0 if k else 0.001), 2.70 + 0.33 * k, 2.775 + 0.33 * k)
    # dado e rampa a sinistra, col cordolo e la ringhiera
    box(CE, -2.70, -2.38, -1.2, 0.15, 2.45, 3.45)
    box(CE, -2.74, -2.34, 0.13, 0.19, 2.41, 3.49)
    x0, x1, z1 = -2.62, -6.85, terra(-6.85, 1.7) + 0.02
    q = lambda x: (x - x0) / (x1 - x0) * z1
    xs = [x0, -4.0, -5.4, x1]
    striscia(CE, [[(x, q(x), d) for x in xs[::-1]] for d in (0.50, 2.62)], 0.8)
    striscia(CE, [[(x, q(x) + 0.14, d) for x in xs[::-1]] for d in (2.60, 2.80)], 1.0)
    prima = None
    for k in range(5):
        x = -2.72 - 1.0 * k
        a = (x, q(x) + 0.12, 2.70)
        tube(FE, a, (x, q(x) + 1.00, 2.70), 0.020, 0.020, 6)
        box(FE, x - 0.05, x + 0.05, q(x) - 0.10, q(x) + 0.05, 2.79, 2.815)
        if prima:
            for h in (0.62, 1.00):
                tube(FE, (prima, q(prima) + h, 2.70), (x, q(x) + h, 2.70), 0.020, 0.020, 6)
        prima = x
    x = -2.72
    tube(FE, (x, 1.00, 2.70), (x + 0.12, 0.86, 2.70), 0.018, 0.018, 6), tube(FE, (x + 0.12, 0.86, 2.70), (x + 0.10, 0.40, 2.70), 0.018, 0.018, 6), tube(FE, (x + 0.10, 0.40, 2.70), (x, 0.36, 2.70), 0.018, 0.018, 6)


def suolo():
    xs = [-9.10, -6.0, -3.0, 0.0, 3.0, 6.0, 9.10]
    striscia(BA, [[(x, terra(x, d), d) for x in xs] for d in (0.40, 3.0, 6.0, 9.0, 11.45)], 0.9)


PX = ((1.905, 2.955), (8.075, 9.125))                       # i quattro pilastri
PD0, PD1 = 10.80, 11.75


def pilastro(c):
    """pilastro della cancellata: capanna in cima, tre archetti incisi su due facce, zoccolo piu' largo."""
    a, d0, d1 = 0.525, PD0, PD1
    z0 = terra(c, 11.2) - 0.8
    prisma(PI, [(c - a, z0), (c + a, z0), (c + a, 2.62), (c, 3.22), (c - a, 2.62)], d0 + 0.02, d1 - 0.02)
    box(PI, c - a - 0.03, c + a + 0.03, z0, 0.98, d0 - 0.01, d1 + 0.01)
    corsa(PN, [(c - a - 0.03, d0 - 0.01), (c - a - 0.03, d1 + 0.01), (c + a + 0.03, d1 + 0.01), (c + a + 0.03, d0 - 0.01), (c - a - 0.03, d0 - 0.01)], [(0.0, 0.975), (0.012, 0.985), (0.012, 1.020), (-0.03, 1.060)], -0.10)
    linea = [(c - a - 0.12, 2.62 - 0.137), (c, 3.22), (c + a + 0.12, 2.62 - 0.137)]
    for d, e in ((d1 - 0.02, 1), (d0 + 0.02, -1)):
        with faccia(0.0, d, 0, e, 0.0):
            l = [(e * x, z) for x, z in linea][::e]
            scultura.sagoma(PI, l, [(-0.115, 0.0), (-0.105, 0.022), (-0.080, 0.024), (-0.070, 0.045), (-0.025, 0.055), (-0.005, 0.085), (0.045, 0.092), (0.050, 0.0)], 0.0, -0.02)
            m = e * c
            for u, za, w, zi in ((0.0, 2.90, 0.130, 2.66), (-0.325, 2.655, 0.115, 2.46), (0.325, 2.655, 0.115, 2.46)):
                piana(PN, [(m + u + w, 2.46)] + ogiva(m + u, zi, w, za, 2) + [(m + u - w, 2.46), (m + u - w - 0.045, 2.46)] + ogiva(m + u, zi, w + 0.045, za + 0.060, 2)[::-1] + [(m + u + w + 0.045, 2.46)], 0.018)
                gcr.aperto(PQ, [(m + u + w, 2.46)] + ogiva(m + u, zi, w, za, 5) + [(m + u - w, 2.46)], [(m + u + w + 0.045, 2.46)] + ogiva(m + u, zi, w + 0.045, za + 0.060, 5) + [(m + u - w - 0.045, 2.46)], [(0.0, -0.01), (0.0, 0.012), (0.3, 0.030), (0.6, 0.014), (0.8, 0.024), (1.0, 0.0)])
            for u in (-0.170, 0.170):
                box(PQ, m + u - 0.065, m + u + 0.065, 2.415, 2.440, -0.01, 0.034)
                box(PQ, m + u - 0.050, m + u + 0.050, 2.435, 2.470, -0.01, 0.022)
            for u in LAT:                                    # listello che scende dagli archetti di lato fino allo zoccolo
                box(PN, m + u * 0.462 - 0.022, m + u * 0.462 + 0.022, 1.02, 2.47, -0.01, 0.022)
    # copertina di pietra annerita
    q = scultura.scosta(linea, 0.050)
    v = [kit.P(x, z + h, d) for d in (d0 - 0.11, d1 + 0.11) for h in (0.0, 0.065) for x, z in q]
    kit.add(PN, v, [[0, 3, 4, 1], [1, 4, 5, 2], [6, 7, 10, 9], [7, 8, 11, 10], [3, 9, 10, 4], [4, 10, 11, 5], [0, 1, 7, 6], [1, 2, 8, 7], [0, 6, 9, 3], [2, 5, 11, 8]])


def lance(p, q, z0, z1, passo=0.135, spesse=0.013):
    """tratto di ringhiera fra p e q (pianta x, d): aste a punta fra due correnti."""
    lun = math.dist(p, q)
    n = max(2, round(lun / passo))
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    t = lambda s, f=0.0: (p[0] + (q[0] - p[0]) * s - f * math.sin(a), p[1] + (q[1] - p[1]) * s + f * math.cos(a))
    for i in range(1, n):
        x, d = t(i / n)
        w = spesse
        v = [kit.P(x + u * w, z, d + e * w) for z in (z0, z1 - 0.09) for u, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(x, z1, d)]
        kit.add(VE, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 8], [5, 6, 8], [6, 7, 8], [7, 4, 8]])
    for z in (z0 + 0.06, z1 - 0.40, z1 - 0.20):
        v = [kit.P(*[(t(s, f)[0]), z + h, t(s, f)[1]]) for s in (0.0, 1.0) for f, h in ((-0.018, -0.022), (0.018, -0.022), (0.018, 0.022), (-0.018, 0.022))]
        kit.add(VE, v, [[0, 1, 2, 3], [4, 5, 6, 7][::-1]] + [[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j][::-1] for j in range(4)])


def cancellata():
    for s in LAT:
        for x0, x1 in PX:
            pilastro(s * (x0 + x1) / 2)
        a, b = tra(s, PX[0][1], PX[1][0])
        z = terra(s * 5.5, 11.3)
        box(PI, a - 0.02, b + 0.02, z - 0.8, z + 1.10, 11.12, 11.44)
        box(PN, a - 0.02, b + 0.02, z + 1.09, z + 1.17, 11.08, 11.48)
        lance((a, 11.28), (b, 11.28), z + 1.16, z + 2.62)
        # anta aperta verso dentro
        z = terra(s * 1.9, 10.0) + 0.06
        p, q = (s * 1.86, 10.86), (s * 2.12, 9.02)
        lance(p, q, z, z + 2.62, 0.125)
        for m in (p, q):
            box(VE, m[0] - 0.03, m[0] + 0.03, z - 0.03, z + 2.50, m[1] - 0.03, m[1] + 0.03)
        a = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in (0.0, 1.0)]
        v = [kit.P(x + e, h, d) for h in (z + 0.02, z + 0.62) for x, d in a for e in (-0.008, 0.008)]   # lamiera in basso
        kit.add(VE, v, [[0, 2, 6, 4], [1, 5, 7, 3], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 1, 3, 2]])


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        for s in LAT:
            box(MU, *tra(s, 1.0, LX), -1.2, 3.4, -0.7, 0.0)
            box(MT, *tra(s, TX - TL, TX + TL), -1.2, 26.1, TD - TL, TD + TL)
            box(CO, *tra(s, TX - TL - 0.2, TX + TL + 0.2), 19.05, 19.42, TD - TL - 0.2, TD + TL + 0.2)
            box(IN, *tra(s, NX - 0.2, 8.25), -1.2, 7.0, -19.9, -3.3)
            box(ZO, *tra(s, 1.44, LX), -1.2, 0.55, -0.1, 0.06)
            for x0, x1 in PX:
                c = s * (x0 + x1) / 2
                z0 = terra(c, 11.2) - 0.8
                prisma(PI, [(c - 0.56, z0), (c + 0.56, z0), (c + 0.62, 2.55), (c, 3.30), (c - 0.62, 2.55)], PD0, PD1)
            a, b = tra(s, PX[0][1], PX[1][0])
            z = terra(s * 5.5, 11.3)
            box(PI, a, b, z - 0.8, z + 1.17, 11.10, 11.46)
            box(VE, a, b, z + 1.1, z + 2.6, 11.25, 11.31)
            z = terra(s * 1.9, 10.0)
            prisma_pianta(VE, [(s * 1.83, 10.88), (s * 1.92, 10.88), (s * 2.16, 9.0), (s * 2.07, 9.0)], z, z + 2.6)
        box(LE, -1.0, 1.0, 0.0, 3.4, -1.1, -0.95)
        box(LE, -1.0, -0.64, 0.0, 3.4, -1.1, -0.42), box(LE, 0.64, 1.0, 0.0, 3.4, -1.1, -0.42)
        prisma(MU, [(-LX, 3.38), (LX, 3.38), (LX, tetto(LX) + 0.1), (0.0, COLMO + 0.1), (-LX, tetto(LX) + 0.1)], -0.7, 0.0)
        box(IN, -NX, NX, -1.2, NG, -20.0, -0.7)
        prisma(ME, [(-NX - 0.2, NG), (NX + 0.2, NG), (0.0, NC + 0.15)], -20.0, -0.7)
        box(IN, -6.85, 6.85, -1.2, 17.5, -33.0, -19.6)
        tamburo(IN, cerchio(0.0, CD, 6.15, 16), 17.3, CZ + 0.1)
        kit.lathe(CU, 0.0, CD, CZ, [(0.0, 5.7), (2.0, 4.1), (4.3, 2.1), (6.3, 0.05)], seg=8)
        for cx, cd, r, a0 in ((-6.75, CD - 0.1, 6.35, math.pi / 2), (6.75, CD - 0.1, 5.95, -math.pi / 2), (-0.3, -33.0, 5.60, math.pi)):
            tamburo(IN, cerchio(cx, cd, r, 10, a0, a0 + math.pi), -1.2, 14.0)
            su = cerchio(cx, cd, r + 0.3, 10, a0, a0 + math.pi)
            n = len(su)
            kit.add(TE, [kit.P(x, 13.95, d) for x, d in su] + [kit.P(cx, 17.3, cd)], [[i, i + 1, n] for i in range(n - 1)] + [[n - 1, 0, n], list(range(n))[::-1]])
        box(GR, -2.62, 2.60, -1.2, 0.0, -0.9, 2.75)
        for k in range(2):
            box(GR, -2.42, 2.42, -1.2, -0.146 * (k + 1), 2.6, 2.75 + 0.33 * (k + 1))
        for s in LAT:
            box(GR, *tra(s, 2.55, LX + 0.2), -1.2, -0.004, -0.05, 0.62)
        box(CE, -2.74, -2.34, -1.2, 0.19, 2.41, 3.49)
        x0, x1, z1 = -2.62, -6.85, terra(-6.85, 1.7) + 0.02
        q = lambda x: (x - x0) / (x1 - x0) * z1
        striscia(CE, [[(x, q(x), d) for x in (x1, x0)] for d in (0.50, 2.80)], 0.8)
        striscia(FE, [[(x, q(x) + 1.0, d) for x in (x1, x0)] for d in (2.66, 2.78)], 1.0)
        striscia(BA, [[(x, terra(x, d), d) for x in (-9.10, 0.0, 9.10)] for d in (0.40, 6.0, 11.45)], 0.9)
    solo_urto(f)


def prisma_pianta(mat, pl, z0, z1):
    tamburo(mat, pl, z0, z1)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------
def lichene(nome, seme, sotto, quota, n=256, corsi=20, scuro=(0.86, 0.86, 0.88)):
    """conci di carparo chiaro coperti da una patina grigia a macchioline: quota = quanta pietra resta coperta (0-1)."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    corso = (y / h).astype(int) % corsi
    base = np.ones((n, n, 3)) * np.array(sotto)
    tono = np.ones((n, n))
    coperto = np.zeros((n, n))
    for c in range(corsi):                                  # ogni concio ha un po' piu' o un po' meno patina
        m, a = corso == c, rng.integers(0, n)
        while a < n * 2:
            w = int(rng.integers(22, 34))
            g = m & (((x - a) % n) < w) & (a < n * 2 - w)
            tono[g] = 1 + rng.uniform(-0.05, 0.05)
            coperto[g] = rng.normal(0, 0.30)
            a += w
    s = 0.95 * soffio(rng, n, 0.7, 0.9) + 0.40 * soffio(rng, n, 2.0, 3.0) + 0.45 * soffio(rng, n, 14, 20) + 0.40 * soffio(rng, n, 1.0, 12) + coperto
    s = (s - s.mean()) / s.std()
    taglio = np.quantile(s, 1 - quota)
    m = np.clip((s - taglio) / 1.15 + 0.5, 0, 1)[..., None]
    t = (base * (1 - m) + np.array(kit.COLORS[nome]) * m) * (tono * (1 + 0.030 * soffio(rng, n, 9, 9) + rng.uniform(-0.03, 0.03, (n, n))))[..., None]
    fuga = (np.abs(y - (corso + 0.5) * h) > h / 2 - 0.8)
    t[fuga] *= 0.95
    return salva(nome, np.clip(t, 0, 1), FILE)


def assi(nome, seme, n=128, quante=8):
    """legno a vena verticale."""
    rng = np.random.default_rng(seme)
    t = 1 + 0.10 * soffio(rng, n, 0.8, 26) + 0.08 * soffio(rng, n, 2.4, 40) + 0.05 * soffio(rng, n, 10, 10)
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


FERMI = (MU, MT, LT, OM, MG, MC, PC, PL, CO, CN, LI, ZO, VB, VV, VF, GR, BA, CE, ME, TE, CU, IN, BU, PI, PN, LE, LD, FE)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gzg.FILE = gbt.FILE = FILE
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = figure.catalogo({})
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 1500})
            prec[0] = tot
    for f, a in ((muro, ()), (archetti, ()), (salita, ()), (rosone, (D,)), (finestre, ()), (portale, (D,)), (porta, (D,)), (torri, (D,)), (zoccolo, ()), (macchie, ()), (navata, ()), (cupola, ()), (gradini, ()), (suolo, ()), (cancellata, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((*GEMELLI, OT))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 9, 1.2), (0, 4, 1.6), (0, 1.5, 1.7), (0.4, 0.4, 1.7), (-0.4, 0.4, 1.7), (-5, 5, 1.2), (5, 5, 1.2), (-8, 8, 1.2), (8, 8, 1.2), (0, 14, 1.3), (-6, 14, 1.3), (6, 14, 1.3), (-14, 16, 1.3), (14, 16, 1.3), (0, 24, 1.3), (-25, 22, 1.3), (25, 22, 1.3), (-4.5, 2, 1.4),
                                                 (0, 1.5, 5), (0, 2, 9), (3.4, 2, 9), (-3.4, 2, 9), (0, 2, 15), (1, 1, 15), (-1, 1, 14), (0, 3, 21), (4, 3, 20), (-4, 3, 20), (7.1, 4, 9), (-7.1, 4, 9), (7.1, 4, 15), (-7.1, 4, 15), (7.1, 4, 22), (-7.1, 4, 22), (7.1, 3, 26), (-7.1, 3, 26), (12, -1.5, 15), (-12, -1.5, 15), (12, -1.5, 22),
                                                 (-12, -1.5, 22), (3, -1.5, 22), (-3, -1.5, 22), (3, -1.5, 25), (-3, -1.5, 25), (0, -6, 24), (7, -8, 22), (-7, -8, 22), (7, -8, 15), (-7, -8, 15), (12, -10, 10), (-12, -10, 10), (0, -12, 30), (0, -45, 20), (20, -26, 20), (-20, -26, 20), (0, -26, 40), (20, 10, 20), (-20, 10, 20))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.4))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1910, {
        VB: ("rumore", 128, 0.16, 0.0), VV: r(0.10, 0.0), VF: r(0.10, 0.0), PM: r(0.12, 0.02), FE: r(0.12, 0.01), VE: r(0.12, 0.02), OT: r(0.14, 0.03), CM: ("colature", 128, 0.30, (0.330, 0.440, 0.360)), BU: r(0.06, 0.0),
        BA: ("conci", 256, 7, 3, 0.15, 0.62, 0.10), CE: r(0.09, 0.03), ME: ("conci", 128, 4, 3, 0.05, 0.86, 0.06), TE: ("conci", 128, 14, 8, 0.16, 0.72, 0.05), CU: ("conci", 128, 10, 6, 0.08, 0.82, 0.10)})
    chiaro, bruno, nero = (0.820, 0.690, 0.510), (0.600, 0.440, 0.290), (0.330, 0.295, 0.245)
    oro = (0.725, 0.612, 0.490)
    img[MU] = lichene(MU, 71, oro, 0.76)
    img[MT] = lichene(MT, 72, (0.715, 0.600, 0.465), 0.62)
    img[MG] = gzg.conci_tenui(MG, 73, 20, 0.040, giunto=0.10, chiari=0.05)
    img[MC] = pietra(MC, 74, 0.040, (((0.820, 0.715, 0.575), 0.35), (MUSCO, 0.18)), 0.03)
    img[MF] = pietra(MF, 75, 0.045, ((nero, 0.20),), 0.03)
    img[PC] = pietra(PC, 76, 0.028, ((chiaro, 0.25), ((0.660, 0.500, 0.330), 0.30)), 0.004)
    img[PL] = pietra(PL, 77, 0.034, ((chiaro, 0.25), ((0.520, 0.460, 0.390), 0.38)), 0.02)
    img[LI] = pietra(LI, 78, 0.030, ((chiaro, 0.20), ((0.560, 0.470, 0.375), 0.35)), 0.01)
    img[LT] = lichene(LT, 97, (0.775, 0.640, 0.475), 0.45)
    img[OM] = pietra(OM, 98, 0.040, (((0.400, 0.310, 0.220), 0.30),), 0.0)
    img[ZO] = pietra(ZO, 79, 0.040, ((chiaro, 0.25), ((0.440, 0.395, 0.330), 0.40)), 0.03)
    img[SF] = pietra(SF, 80, 0.030, (((0.780, 0.660, 0.520), 0.28), (bruno, 0.24)), 0.0)
    img[SB] = pietra(SB, 81, 0.036, (((0.540, 0.415, 0.300), 0.30), ((0.300, 0.220, 0.155), 0.35)), 0.0)
    img[SG] = pietra(SG, 93, 0.040, (((0.660, 0.610, 0.535), 0.30), ((0.420, 0.385, 0.320), 0.35)), 0.0)
    img[SN] = pietra(SN, 94, 0.040, (((0.400, 0.360, 0.300), 0.30),), 0.0)
    img[CO] = pietra(CO, 82, 0.034, ((chiaro, 0.25), (bruno, 0.28), (nero, 0.20)), 0.004, lungo=2.0)
    img[CN] = pietra(CN, 83, 0.085, (((0.640, 0.570, 0.470), 0.45), ((0.330, 0.295, 0.235), 0.42), ((0.450, 0.405, 0.285), 0.22)), 0.05)
    img[CR] = pietra(CR, 84, 0.045, (((0.740, 0.640, 0.500), 0.35), ((0.360, 0.325, 0.270), 0.40)), 0.02)
    img[BZ] = pietra(BZ, 85, 0.055, (((0.570, 0.440, 0.260), 0.35), ((0.420, 0.335, 0.215), 0.35)), 0.0)
    img[BS] = pietra(BS, 86, 0.050, (((0.265, 0.205, 0.130), 0.35),), 0.0)
    img[BM] = pietra(BM, 95, 0.050, (((0.480, 0.370, 0.225), 0.35), ((0.350, 0.275, 0.175), 0.35)), 0.0)
    img[BL] = pietra(BL, 96, 0.045, (((0.580, 0.460, 0.300), 0.35), ((0.480, 0.375, 0.235), 0.35)), 0.0)
    img[GR] = pietra(GR, 87, 0.035, (((0.770, 0.690, 0.620), 0.30), ((0.480, 0.420, 0.370), 0.35)), 0.02)
    img[IN] = pietra(IN, 88, 0.024, (((0.820, 0.765, 0.670), 0.40), ((0.600, 0.520, 0.420), 0.32)), 0.004, n=256)
    img[PI] = pietra(PI, 89, 0.045, (((0.740, 0.580, 0.390), 0.35), ((0.440, 0.300, 0.180), 0.42)), 0.02)
    img[PN] = pietra(PN, 90, 0.070, (((0.520, 0.440, 0.330), 0.40), ((0.200, 0.180, 0.135), 0.50)), 0.04)
    img[LE] = assi(LE, 91)
    img[LD] = assi(LD, 92)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


MUSCO = (0.520, 0.465, 0.395)

if __name__ == "__main__":
    main()
