"""
Chiesa di Santa Maria della Misericordia, detta dei Battenti, a Galatina (1579), in Via Zimara: facciata liscia a capanna fra due spalle dritte, il portale
di pietra leccese con le colonne, il fregio a girali e la lunetta con la Madonna della Misericordia, i due parapetti coi draghi ai lati dei gradini.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatina_battenti.blend --python Modelli/galatina_battenti.py [-- bozza]
    blender -b Modelli/galatina_battenti.blend --python Tools/blender_landmark.py -- esporta

Misure: una panoramica con la macchina ricostruita sulle coppie uguali del portale, scala e verso dall'ortofoto e dalla casa di fronte
(Tools/sorgenti/galatina_battenti/misure.json). Fonti e stime: LEGGIMI.md. Rilievi e figure stanno in galatina_battenti_figure.py.
Unità: metri; x lungo la facciata (0 = asse della porta, positivo a destra di chi guarda), d verso la strada (0 = muro), z = 0 al lastricato
sotto i gradini; GIU porta queste quote al terreno del gioco.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti_figure as figure  # noqa: E402
import galatina_san_biagio as gsb  # noqa: E402
import gallipoli_crocifisso as gcr  # noqa: E402
import gallipoli_immacolata as gim  # noqa: E402
import gallipoli_san_domenico as gsd  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_san_biagio import intonaco, morbida  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_immacolata import lastra, parete, soffio  # noqa: E402
from gallipoli_san_domenico import perle, tratti  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, solido, volto  # noqa: E402

ID = "galatina_battenti"
N, FILE = "gbt_", "galatina_bt_"
LAT = (-1, 1)

BA_, AL, FI, ST, CN, PI, PF, CO, SF, FO, PL, IS, GR, PO, PR, VT, TL, FE, NE, CA, SC, LT, TF, BU, PV, BO, OR, TQ, SB = (N + n for n in (
    "muro_basso", "muro_alto", "fianco", "strombo", "cornicione", "pietra", "fusto", "cornici", "rilievi", "fondi", "parapetti", "iscrizione", "gradini", "porta", "riquadri", "vetro", "telaio",
    "cavo", "ghisa", "carta", "scritte", "bianco", "tetto", "buio", "basole", "basolino", "macchia", "tacche", "scultura_scura"))
kit.COLORS.update({
    BA_: (0.805, 0.730, 0.625), AL: (0.815, 0.745, 0.645), FI: (0.780, 0.710, 0.610), ST: (0.770, 0.675, 0.530), CN: (0.400, 0.360, 0.300), PI: (0.715, 0.605, 0.470), PF: (0.690, 0.580, 0.430), CO: (0.700, 0.590, 0.455),
    SF: (0.740, 0.630, 0.500), FO: (0.555, 0.445, 0.330), PL: (0.645, 0.535, 0.410), IS: (0.560, 0.465, 0.360), GR: (0.440, 0.420, 0.395), PO: (0.235, 0.125, 0.070), PR: (0.180, 0.092, 0.050), VT: (0.270, 0.245, 0.210),
    TL: (0.110, 0.110, 0.110), TQ: (0.270, 0.205, 0.150), SB: (0.575, 0.465, 0.345), FE: (0.470, 0.435, 0.395), NE: (0.095, 0.095, 0.100), CA: (0.740, 0.680, 0.560), SC: (0.330, 0.300, 0.260), LT: (0.860, 0.850, 0.820), TF: (0.640, 0.620, 0.580), BU: (0.045, 0.040, 0.040),
    PV: (0.500, 0.485, 0.465), BO: (0.545, 0.515, 0.480), OR: (0.720, 0.560, 0.330)})
LATO = 9.60                                                 # una ripetizione sola su tutta la facciata: le colature stanno dove sono nella foto
kit.TILE.update({BA_: LATO, AL: LATO, FI: 8.0, ST: 2.4, CN: 1.4, PI: 1.6, PF: 1.0, CO: 1.4, SF: 1.0, FO: 1.0, PL: 1.4, IS: 1.0, GR: 1.6, PO: 1.0, PR: 1.0, VT: 1.0, TL: 1.0, FE: 1.0, NE: 1.0, CA: 1.0, SC: 1.0, LT: 1.0, TF: 4.0,
                 BU: 1.0, TQ: 1.0, SB: 1.0, PV: 1.9, BO: 1.35, OR: 0.6})
A, B = (-12.0, -5.0), (12.0, -5.0)
gsb.FILE = gim.FILE = FILE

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


SOPRA = 0.080                                               # il lastricato del modello sta due centimetri sopra quello della strada del gioco
GIU = -(_suolo(0.0, 1.0) + SOPRA)


def zpav(x, d):
    return _suolo(x, d) + GIU + SOPRA


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto

# ---- piante e quote -------------------------------------------------------------------------------------------------------------------
XS, XD = -4.62, 4.55                                        # spigoli della facciata in basso
DIETRO = ((6.25, -14.95), (-2.75, -15.85))                  # spigoli di dietro: i fianchi vanno storti verso destra
SPALLE = (12.62, 12.80)                                     # cima delle due spalle
FALDE = [(-4.58, 11.62), (-4.03, 11.65), (-0.40, 14.50), (0.25, 14.50), (3.90, 11.86), (4.56, 11.86)]      # filo di sotto del cornicione
VANO, ZP = 0.70, 3.715                                      # mezza luce e cima della porta
XC, DC, RC = 1.167, 0.120, 0.158                            # colonne
MEZZA = [(0.0, 0.04), (1.03, 0.04), (1.03, 0.285), (1.364, 0.285), (1.364, 0.04), (1.635, 0.04), (1.635, -0.10)]
MZ, R1 = 4.74, 1.425                                        # lunetta
STRISCIA = 1.75                                             # fin dove arriva il lastricato di basole piccole


def intera(m):
    """pianta intera dalla metà destra."""
    return [(-x, d) for x, d in m[::-1]] + [p for p in m if p[0] > 0]


def mezzo_giro(x, z, r, n, a0=0.0, a1=math.pi):
    return [(x + r * math.cos(a0 + (a1 - a0) * i / n), z + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def scala(pezzo, kx, kz, kd):
    return [(a * kx, b * kz, c * kd) for a, b, c in pezzo[0]], pezzo[1]


def in_fila(mat, pezzo, pl, o, z, passo, largo, alto, prof, inc=0.0):
    """ripete un modulo (foglia, ovolo) lungo una pianta, faccia per faccia; inc = quanto pende in avanti, come la gola che riveste."""
    for a, b in tratti(pl, o):
        with parete(a, b) as L:
            n = max(1, round(L / passo))
            m = scala(pezzo, largo * (L / n) / passo, alto, prof)
            for i in range(n):
                posa(mat, m, (i + 0.5) * L / n, z, 0.0, inc=inc)


_OMBRE = {}


def ombre(pezzo, quota=0.86, piede=0.04):
    """divide un rilievo in facce chiare e facce scure: lo sporco resta negli incavi e contro il fondo."""
    if id(pezzo) not in _OMBRE:
        v, f = np.array(pezzo[0], float), pezzo[1]
        lati = np.array(sorted({(min(a, b), max(a, b)) for q in f for a, b in zip(q, list(q[1:]) + [q[0]])}))
        n = np.maximum(np.bincount(lati.ravel(), minlength=len(v)), 1)

        def liscia(h, volte):
            for _ in range(volte):
                h = (np.bincount(lati[:, 0], h[lati[:, 1]], len(v)) + np.bincount(lati[:, 1], h[lati[:, 0]], len(v))) / n
            return h
        d = v[:, 2]
        cavo = liscia(liscia(d, 9) - d, 1)
        nero = (cavo > np.quantile(cavo, quota)) | (d < d.min() + piede * (d.max() - d.min()))
        scuro = [nero[list(k)].any() for k in f]            # basta un vertice: le pareti dei rilievi diventano scure per intero, senza denti
        _OMBRE[id(pezzo)] = pezzo, [k for k, s in zip(f, scuro) if not s], [k for k, s in zip(f, scuro) if s]
    return _OMBRE[id(pezzo)][1:]


def posa(mat, pezzo, *a, **k):
    """come scultura.posa; i rilievi grandi di pietra scolpita prendono lo scuro negli incavi."""
    if mat != SF or len(pezzo[1]) < 300:
        return scultura.posa(mat, pezzo, *a, **k)
    chiare, scure = ombre(pezzo)
    scultura.posa(SF, (pezzo[0], chiare), *a, **k)
    scultura.posa(SB, (pezzo[0], scure), *a, **k)


def cieco(s, k=0.0):
    """arco cieco: spalle dritte fino all'impostina, poi un mezzo tondo appena più stretto."""
    c, a, r = s * 3.13, 0.520 - k, 0.470 - k
    return [(c - a, 3.25 + k), (c + a, 3.25 + k), (c + a, 4.755)] + mezzo_giro(c, 4.755, r, 10) + [(c - a, 4.755)]


# ---- muri ------------------------------------------------------------------------------------------------------------------------------
def muri():
    m = 6.60                                                # il giunto sta dietro il cavo
    fori = [(rett(-VANO, VANO, 0.30, ZP), None), ([(0.93, 4.55)] + mezzo_giro(0.0, MZ, 0.93, 24) + [(-0.93, 4.55)], -0.105)] + [(cieco(s), -0.085) for s in LAT]
    solido(BA_, rett(XS, XD, -0.9, m), fori, -0.75, 0.0)
    cima = [(XS, m), (XD, m), (XD, SPALLE[1]), (2.60, SPALLE[1] - 0.02), (0.25, 14.52), (-0.40, 14.52), (-2.72, SPALLE[0] + 0.02), (XS + 0.07, SPALLE[0])]
    fori = [(rett(s * 2.395 - 0.605, s * 2.395 + 0.605, 7.10, 8.70), -0.71) for s in LAT] + [(rett(-0.593, 0.593, 6.69, 9.02), -0.72)]
    solido(AL, cima, fori, -0.75, 0.0)
    for s in LAT:                                           # impostine degli archi ciechi
        for e in LAT:
            x = s * 3.13 + e * 0.545
            box(BA_, x - 0.045, x + 0.045, 4.725, 4.775, -0.02, 0.018)
        box(CN, s * 3.13 - 0.53, s * 3.13 + 0.53, 3.225, 3.253, -0.09, 0.006)
    # fianchi e retro (stimati): lisci, coronati come le spalle, col tetto a terrazza
    (ax, ad), (bx, bd) = DIETRO
    zc = SPALLE[0]
    for p, q in (((XD, 0.0), (ax, ad)), ((ax, ad), (bx, bd)), ((bx, bd), (XS, 0.0))):
        with parete(p, q) as L:
            box(FI, 0.02 if p[1] == 0 else 0.0, L - (0.02 if q[1] == 0 else 0.0), -0.9, zc, -0.45, 0.0)
    lastra(TF, [(XS + 0.4, -0.6), (XD - 0.4, -0.6), (ax - 0.4, ad + 0.4), (bx + 0.4, bd + 0.4)], 11.6, 12.05)
    giro = [(XD, -0.72), (ax, ad), (bx, bd), (XS + 0.05, -0.72)]
    corsa(CN, giro, [(0.0, zc - 0.01), (0.035, zc), (0.035, zc + 0.12), (0.0, zc + 0.145)], -0.48)


def coronamento(D):
    """il cornicione nero che scende a capanna e gira in piano sulle spalle, le copertine, il moncone della croce."""
    prof = [(0.0, 0.0), (0.022, 0.012), (0.050, 0.055), (0.080, 0.070), (0.085, 0.082), (0.085, 0.112), (-0.02, 0.150)]
    n, v = len(prof), []
    for i, (x, z) in enumerate(FALDE):                      # ogni filo resta parallelo alla falda, tagliato sulla bisettrice
        a = FALDE[max(0, i - 1)]
        b = FALDE[min(len(FALDE) - 1, i + 1)]
        t0 = math.atan2(z - a[1], x - a[0]) if i else math.atan2(b[1] - z, b[0] - x)
        t1 = math.atan2(b[1] - z, b[0] - x) if i < len(FALDE) - 1 else t0
        m, k = (t0 + t1) / 2, 1 / math.cos((t1 - t0) / 2)
        fuori = -0.06 if i == 0 else 0.055 if i == len(FALDE) - 1 else 0.0
        v += [kit.P(x + fuori - math.sin(m) * k * h, z + math.cos(m) * k * h, o) for o, h in prof]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(FALDE) - 1) for j in range(n)]
    kit.add(CN, v, f + [list(range(n)), [(len(FALDE) - 1) * n + j for j in range(n)][::-1]])
    for x0, x1, za, zb in ((XS + 0.04, -2.76, SPALLE[0], SPALLE[0] + 0.05), (2.64, XD + 0.03, SPALLE[1] + 0.02, SPALLE[1])):         # copertine sgretolate
        c = random.Random(int(x0 * 10))
        k = 9
        xs = [x0 + (x1 - x0) * i / k for i in range(k + 1)]
        v = []
        for i, x in enumerate(xs):
            z = za + (zb - za) * i / k
            h = 0.135 + c.uniform(-0.025, 0.02)
            v += [kit.P(x, z, -0.76), kit.P(x, z, 0.030), kit.P(x, z + h - 0.02, 0.030 - c.uniform(0, 0.012)), kit.P(x, z + h, 0.010), kit.P(x, z + h, -0.76)]
        kit.add(CN, v, [[5 * i + j, 5 * i + 5 + j, 5 * i + 5 + (j + 1) % 5, 5 * i + (j + 1) % 5] for i in range(k) for j in range(5)] + [[0, 1, 2, 3, 4], [5 * k + j for j in range(4, -1, -1)]])
    box(CN, -0.17, 0.20, 14.55, 14.97, -0.36, -0.01)
    v = [kit.P(x, z, d) for x, z, d in ((-0.05, 14.95, -0.24), (0.11, 14.95, -0.24), (0.11, 14.95, -0.10), (-0.05, 14.95, -0.10), (-0.02, 15.60, -0.20), (0.05, 15.45, -0.20), (0.04, 15.48, -0.13), (-0.03, 15.62, -0.13))]
    kit.add(CN, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    posa(PI, D["formella"], -0.012, 12.46, 0.0, 1.0)
    for x, z in ((-4.50, 10.62), (4.44, 10.88)):            # doccioni di pietra
        prisma(CN, [(x - 0.11, z), (x + 0.11, z), (x + 0.11, z + 0.21), (x + 0.065, z + 0.21), (x + 0.065, z + 0.06), (x - 0.065, z + 0.06), (x - 0.065, z + 0.21), (x - 0.11, z + 0.21)], -0.1, 0.17)


# ---- finestre --------------------------------------------------------------------------------------------------------------------------
def vetrata(c, r, za, zi, d, sopra=(0.0,), sotto=(-0.15, 0.15)):
    """finestra ad arco in fondo allo strombo: vetro scuro, telaio nero, due montanti e una traversa."""
    prisma(VT, [(c - r, za), (c + r, za)] + mezzo_giro(c, zi, r, 14), d - 0.02, d + 0.004)
    fuori, dentro = [(c - r, za), (c + r, za)] + mezzo_giro(c, zi, r, 14), [(c - r + 0.04, za + 0.04), (c + r - 0.04, za + 0.04)] + mezzo_giro(c, zi, r - 0.04, 14)
    anello(TL, dentro, fuori, [(0, d), (0, d + 0.030), (1, d + 0.030), (1, d)])
    for x in sopra:
        box(TL, c + x - 0.022, c + x + 0.022, zi, zi + math.sqrt(r * r - x * x) - 0.02, d, d + 0.024)
    for x in sotto:
        box(TL, c + x - 0.022, c + x + 0.022, za, zi, d, d + 0.024)
    box(TL, c - r + 0.02, c + r - 0.02, zi - 0.035, zi + 0.030, d, d + 0.027)


def finestre():
    for s in LAT:
        c = s * 2.395
        prisma(ST, rett(c - 0.603, c + 0.603, 7.102, 8.698), -0.725, -0.700)
        vetrata(s * 2.40, 0.466, 7.16, 8.20, -0.700)
        v = [kit.P(x, z, d) for x in (c - 0.60, c + 0.60) for z, d in ((7.095, -0.70), (7.17, -0.70), (7.10, 0.004), (7.095, 0.004))]
        kit.add(CN, v, [[0, 1, 2, 3], [7, 6, 5, 4], [1, 5, 6, 2], [2, 6, 7, 3]])
    prisma(ST, rett(-0.590, 0.590, 6.70, 9.01), -0.735, -0.705)
    vetrata(0.0, 0.545, 6.80, 8.42, -0.705, (-0.10, 0.10), (-0.30, 0.30))
    # mostra di pietra con le tre tacchette, architrave, fregio e cornice
    a = 0.593
    gir = lambda w, z: [(-w, 6.66), (-w, z), (w, z), (w, 6.66)]
    gcr.aperto(PI, gir(a, 8.79), gir(0.816, 9.02), [(0, -0.26), (0, 0.030), (0.06, 0.040), (0.34, 0.040), (0.37, 0.055), (0.78, 0.055), (0.82, 0.072), (1, 0.076), (1, -0.02)])
    for x, z, dritte in ((0.0, 8.93, True), (-0.735, 7.86, False), (0.735, 7.86, False)):
        for k in (-1, 0, 1):
            if dritte:
                box(TQ, x + 0.030 * k - 0.007, x + 0.030 * k + 0.007, z - 0.035, z + 0.035, 0.03, 0.0575)
            else:
                box(TQ, x - 0.035, x + 0.035, z + 0.030 * k - 0.007, z + 0.030 * k + 0.007, 0.03, 0.0575)
    pl = [(-0.816, -0.05), (-0.816, 0.075), (0.816, 0.075), (0.816, -0.05)]
    corsa(CO, pl, [(0.0, 8.99), (0.030, 9.01), (0.036, 9.03), (0.036, 9.06), (0.055, 9.075), (0.055, 9.10), (0.038, 9.108), (0.045, 9.18), (0.038, 9.265), (0.060, 9.275), (0.062, 9.30), (0.095, 9.335), (0.110, 9.340),
                   (0.112, 9.365), (0.165, 9.370), (0.168, 9.425), (0.180, 9.435), (0.205, 9.455), (0.232, 9.50), (0.242, 9.505), (0.242, 9.535), (0.0, 9.575)], -0.10)
    corsa(CN, pl, [(0.150, 9.536), (0.246, 9.531), (0.240, 9.552), (0.0, 9.590)], -0.10)
    corsa(PI, [(-0.800, -0.05), (-0.800, 0.060), (0.800, 0.060), (0.800, -0.05)], [(0.0, 6.505), (0.030, 6.520), (0.055, 6.555), (0.070, 6.562), (0.075, 6.580), (0.150, 6.585), (0.190, 6.625), (0.205, 6.630), (0.215, 6.660),
                                                                                      (0.0, 6.700)], -0.10)
    corsa(CN, [(-0.800, -0.05), (-0.800, 0.060), (0.800, 0.060), (0.800, -0.05)], [(0.13, 6.668), (0.219, 6.656), (0.215, 6.674), (0.0, 6.712)], -0.75)


# ---- portale ---------------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.22
    box(BU, -0.90, 0.90, 0.2, 3.80, -0.75, d - 0.06)
    for s in LAT:
        x0, x1 = sorted((s * 0.004, s * 0.840))
        box(PO, x0, x1, 0.355, 3.76, d - 0.07, d)
        for a, b in ((0.100, 0.335), (0.450, 0.680)):
            for z0, z1 in ((3.165, 3.620), (2.486, 2.953), (1.892, 2.359), (1.297, 1.764), (0.703, 1.170)):
                xa, xb = sorted((s * a, s * b))
                anello(PO, rett(xa + 0.045, xb - 0.045, z0 + 0.045, z1 - 0.045), rett(xa, xb, z0, z1), [(0, d - 0.01), (0, d + 0.006), (0.45, d + 0.022), (1, d + 0.024), (1, d - 0.01)])
                box(PR, xa + 0.040, xb - 0.040, z0 + 0.040, z1 - 0.040, d - 0.01, d + 0.002)
                prisma(PO, rett(xa + 0.070, xb - 0.070, z0 + 0.070, z1 - 0.070), d, d + 0.012)
    box(PO, -0.84, 0.84, 3.045, 3.075, d - 0.01, d + 0.016)
    box(PO, -0.022, 0.022, 0.36, 3.05, d - 0.01, d + 0.018)
    tube(NE, (0.055, 1.235, d + 0.004), (0.055, 1.235, d + 0.030), 0.020, 0.020, 8)


def tacche(pti, dritte, d):
    """gruppi di tre tacche incise lungo la fascia dello stipite."""
    for x, z in pti:
        for k in (-1, 0, 1):
            a, b = (0.008, 0.026) if dritte else (0.026, 0.008)
            u, w = (0.024 * k, 0.0) if dritte else (0.0, 0.024 * k)
            box(TQ, x + u - a, x + u + a, z + w - b, z + w + b, d - 0.02, d + 0.0025)


def stipiti(D):
    e = 0.040
    foro = rett(-VANO, VANO, 0.30, ZP)
    solido(PI, rett(-1.66, 1.66, 0.30, 4.02), [(foro, None)], -0.05, e)
    for s in LAT:                                           # sguincio della porta
        x0, x1 = sorted((s * VANO, s * (VANO + 0.09)))
        box(PI, x0, x1, 0.30, ZP + 0.02, -0.235, 0.0)
        for a, b in ((0.893, 0.912), (1.012, 1.030)):       # listelli ai lati della fascia a tacche
            xa, xb = sorted((s * a, s * b))
            box(PI, xa, xb, 1.60, 3.95, e - 0.01, e + 0.014)
        xa, xb = sorted((s * 0.705, s * 0.722))
        box(PI, xa, xb, 1.62, 3.72, e - 0.01, e + 0.012)
        box(FO, *sorted((s * 0.724, s * 0.890)), 1.655, 3.690, e - 0.01, e + 0.003)
        posa(SF, D["racemo"], s * 0.806, 1.690, e + 0.002, 0.98, s, kz=1.005)
        tacche([(s * 0.962, 1.72 + 0.1555 * k) for k in range(15)], False, e)
        # base che gira dalla colonna allo stipite
        corsa(PI, [(-1.05, e), (-0.735, e)] if s < 0 else [(0.735, e), (1.05, e)], [(0.0, 1.41), (0.030, 1.415), (0.034, 1.47), (0.020, 1.49), (0.012, 1.53), (0.022, 1.55), (0.022, 1.58), (0.0, 1.60)], -0.05)
    box(PI, -VANO - 0.09, VANO + 0.09, ZP, ZP + 0.10, -0.235, 0.0)
    box(FO, -0.885, 0.885, 3.732, 3.838, e - 0.01, e + 0.003)
    posa(SF, D["racemo_porta"], 0.0, 3.730, e + 0.002, 1.0)
    box(PI, -1.030, 1.030, 3.842, 3.856, e - 0.01, e + 0.014)
    box(PI, -1.030, 1.030, 3.952, 3.972, e - 0.01, e + 0.014)
    tacche([(0.155 * k, 3.904) for k in range(-6, 7)], True, e)


def avvolta(mat, pezzo, x, z, d, r, s=1):
    """posa un rilievo piano attorno a una colonna di raggio r."""
    v = []
    for a, h, e in pezzo[0]:
        t = s * a / r
        v.append(kit.P(x + (r + e) * math.sin(t), z + h, d + (r + e) * math.cos(t)))
    chiare, scure = ombre(pezzo)
    kit.add(mat, v, chiare)
    kit.add(SB, v, scure)


def scanalato(mat, x, d, z0, z1, r0, r1, solchi, cavo, seme=None, giri=1):
    """fusto scanalato; con un seme è consumato: gli spigoli dei solchi si perdono a tratti."""
    c = random.Random(seme)
    n, v = solchi * 4, []
    fase = [c.uniform(0, 6.28) for _ in range(6)]
    for g in range(giri + 1):
        t = g / giri
        r = r0 + (r1 - r0) * t
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            k = (0.0, 1.0, 1.0, 0.0)[i % 4]
            q = r - cavo * k
            if seme is not None:
                m = 0.5 + 0.5 * math.sin(3 * a + 9 * t + fase[0]) * math.sin(2 * a - 14 * t + fase[1])
                q = r - cavo * k * (0.35 + 0.65 * m) - 0.010 * (1 - m) * (1 - k) + c.uniform(-0.0014, 0.0014)
            v.append(kit.P(x + q * math.sin(a), z0 + (z1 - z0) * t, d + q * math.cos(a)))
    f = [[g * n + i, g * n + (i + 1) % n, (g + 1) * n + (i + 1) % n, (g + 1) * n + i] for g in range(giri) for i in range(n)]
    kit.add(mat, v, f)


def capitello(D, x, d, r, z0, z1):
    """composito: due giri di foglie, quattro volute agli spigoli, le testine alate in mezzo alle facce, l'abaco incavato."""
    H = z1 - z0
    lathe(CO, x, d, 0.0, [(z0 - 0.05, r * 0.98), (z0 - 0.045, r * 1.12), (z0 - 0.012, r * 1.12), (z0, r * 0.98), (z0 + 0.55 * H, r * 1.05), (z0 + 0.80 * H, r * 1.32)], seg=14)
    scultura.abaco(CO, x, d, z1 - 0.15 * H, z1 - 0.07 * H, r * 1.42, 0.17)
    scultura.abaco(CO, x, d, z1 - 0.07 * H, z1 + 0.005, r * 1.52, 0.17)
    for z, alto, n, fase in ((0.0, 0.46, 8, 0.0), (0.24, 0.42, 8, math.pi / 8)):
        for i in range(n):
            az = 2 * math.pi * i / n + fase
            if math.cos(az) > -0.45:
                prima = volto(x, d, az)
                posa(SF, D["acanto"], 0.0, z0 + z * H, r * 0.99, 0.90, 1, kz=alto * H / 0.165)
                kit.frame[:] = prima
    for az in (-math.pi / 4, math.pi / 4, -3 * math.pi / 4, 3 * math.pi / 4):
        prima = volto(x, d, az)
        for q in LAT:
            chiocciola(SF, q * 0.012, z1 - 0.30 * H, 0.135 * H, r * 1.10, r * 1.78, q, 1.2, 0.34)
        kit.frame[:] = prima
    for az in (-math.pi / 2, 0.0, math.pi / 2):
        prima = volto(x, d, az)
        posa(SF, D["testina"], 0.0, z1 - 0.21 * H, r * 1.20, 0.95)
        kit.frame[:] = prima


def colonne(D):
    for s in LAT:
        x = s * XC
        box(PI, x - 0.205, x + 0.205, 1.405, 1.452, -0.05, DC + 0.205)
        lathe(PI, x, DC, 0.0, [(1.450, 0.195), (1.458, 0.205), (1.480, 0.211), (1.502, 0.203), (1.508, 0.186), (1.520, 0.176), (1.542, 0.174), (1.550, 0.184), (1.566, 0.190), (1.582, 0.182), (1.586, 0.172), (1.604, 0.166)], seg=20)
        lathe(FO, x, DC, 0.0, [(1.600, 0.160), (2.155, 0.160)], seg=18)
        avvolta(SF, D["fusto"], x, 1.612, DC, 0.159, s)
        lathe(PF, x, DC, 0.0, [(2.150, 0.160), (2.155, 0.172), (2.172, 0.174), (2.180, 0.165), (2.235, 0.165), (2.242, 0.174), (2.262, 0.172), (2.270, 0.158)], seg=20)
        for i in range(9):                                  # collarino a foglioline
            az = -1.9 + 3.8 * i / 8
            prima = volto(x, DC, az)
            posa(SF, D["cespo"], 0.0, 2.208, 0.163, 0.42, 1, kz=0.24, giro=math.pi / 2)
            kit.frame[:] = prima
        if s < 0:
            scanalato(PF, x, DC, 2.265, 3.640, RC, 0.148, 20, 0.0125)
        else:                                               # quella di destra è molto consumata
            scanalato(PF, x, DC, 2.265, 3.640, RC, 0.148, 20, 0.0125, 1579, 24)
            prima = volto(x, DC, -0.35)
            gcr.macchia(OR, 0.0, 1.905, 0.030, 0.050, 0.176, 5)
            kit.frame[:] = prima
        capitello(D, x, DC, 0.150, 3.690, 4.0)
        # lesena di fuori: base, candelabra fra due bordi, capitello col mascherone
        a, b = sorted((s * 1.325, s * 1.600))
        m, e = (a + b) / 2, 0.055
        box(PI, a, b, 1.41, 4.01, -0.05, e)
        box(FO, a + 0.052, b - 0.052, 1.660, 3.600, e - 0.01, e + 0.003)
        pl = [(a, -0.03), (a, e), (b, e), (b, -0.03)]
        corsa(PI, pl, [(0.055, 1.405), (0.055, 1.455), (0.045, 1.460), (0.052, 1.480), (0.045, 1.502), (0.022, 1.510), (0.016, 1.540), (0.030, 1.552), (0.034, 1.566), (0.028, 1.582), (0.010, 1.590), (0.0, 1.606)], -0.03)
        posa(SF, D["candelabra"], m, 1.690, e + 0.002, 1.0, s)
        for q in LAT:                                       # bordi a foglioline
            x_ = m + q * 0.112
            foglia = scala(D["gola"], 0.040, 0.046, 0.030)
            for k in range(39):
                posa(SF, foglia, x_, 1.690 + 0.049 * k, e, 1.0)
        corsa(CO, pl, [(0.0, 3.630), (0.014, 3.640), (0.014, 3.670), (0.0, 3.682)], -0.03)
        corsa(CO, pl, [(0.030, 3.930), (0.050, 3.955), (0.060, 3.960), (0.060, 4.004)], -0.03)
        for k, (u, z, h) in enumerate(((-0.092, 3.690, 0.150), (0.0, 3.690, 0.135), (0.092, 3.690, 0.150), (-0.046, 3.760, 0.130), (0.046, 3.760, 0.130))):
            posa(SF, D["acanto"], m + u, z, e + 0.004 * (k > 2), 0.72, 1, kz=h / 0.165)
        for q in LAT:
            chiocciola(SF, m + q * 0.112, 3.895, 0.040, e, e + 0.075, q, 1.2, 0.34)
        posa(SF, D["testina"], m, 3.915, e + 0.012, 0.95)


ARCHI = [(0.0, 3.995), (0.012, 4.000), (0.016, 4.022), (0.034, 4.045), (0.036, 4.060), (0.028, 4.064), (0.028, 4.146), (0.040, 4.150), (0.052, 4.165), (0.066, 4.200), (0.088, 4.206), (0.090, 4.230), (0.0, 4.242)]
CORN = [(0.0, 4.590), (0.010, 4.600), (0.010, 4.645), (0.022, 4.650), (0.034, 4.665), (0.052, 4.706), (0.066, 4.716), (0.164, 4.720), (0.168, 4.782), (0.178, 4.788), (0.186, 4.800), (0.204, 4.830), (0.226, 4.838), (0.230, 4.862), (0.0, 4.900)]


def incise(pl, o, z0, z1, seme, lati):
    """parole incise che non si leggono: righe di tacche verticali e oblique. Sulla pietra vera c'è una scritta latina consumata."""
    c = random.Random(seme)
    for k, (a, b) in enumerate(tratti(pl, o)):
        if k not in lati:
            continue
        with parete(a, b) as L:
            x = 0.03
            while x < L - 0.05:
                w, h = c.uniform(0.018, 0.032), (z1 - z0) * c.uniform(0.86, 1.0)
                t = 0.0042
                if c.random() < 0.13:
                    x += 0.045
                    continue
                m = c.random()
                for u in ((0.0, w) if m < 0.55 else (0.0,)):
                    box(IS, x + u - t / 2, x + u + t / 2, z0, z0 + h, -0.01, 0.0018)
                if m > 0.30:
                    v = c.choice((0.0, 0.48, 0.92))
                    box(IS, x, x + w, z0 + v * h, z0 + v * h + t, -0.01, 0.0018)
                x += w + c.uniform(0.016, 0.026)


def trabeazione(D):
    pl = intera(MEZZA)
    corsa(CO, pl, ARCHI, -0.05)
    corsa(FO, pl, [(0.0, 4.238), (0.0, 4.596)], -0.05)
    corsa(CO, pl, CORN, -0.05)
    corsa(CN, pl, [(0.12, 4.878), (0.232, 4.858), (0.224, 4.876), (0.0, 4.912)], -0.05)         # la cima annerita dall'acqua
    in_fila(SF, D["gola"], pl, 0.040, 4.143, 0.074, 0.070, 0.066, 0.085, inc=0.30)
    in_fila(SF, D["ovolo"], pl, 0.018, 4.646, 0.066, 0.064, 0.070, 0.070, inc=0.45)
    in_fila(SF, D["gola"], pl, 0.176, 4.780, 0.058, 0.054, 0.062, 0.060, inc=0.55)
    for a, b in tratti(pl, 0.010):
        with parete(a, b) as L:
            perle(SF, [(0.0, 4.622), (L, 4.622)], 0.033, 0.0125, 0.0)
    t = len(tratti(pl, 0.03))
    incise(pl, 0.028, 4.075, 4.128, 3, range(t))
    incise(pl, 0.166, 4.732, 4.772, 4, range(t))
    posa(SF, D["fregio"], 0.0, 4.244, 0.038, 1.0)
    for s in LAT:
        posa(SF, D["dado"], s * 1.197, 4.244, 0.283, 1.0, s)
        posa(SF, D["vaso"], s * 1.500, 4.244, 0.038, 1.0, s)
        for p, q in (((s * 1.364, 0.285), (s * 1.364, 0.04)), ((s * 1.03, 0.04), (s * 1.03, 0.285))):        # i fianchi del dado
            with parete(*((p, q) if s > 0 else (q, p))) as L:
                posa(SF, D["vaso"], L / 2, 4.244, -0.002, 0.94, s, kz=1.0)


# ---- lunetta ---------------------------------------------------------------------------------------------------------------------------
def lunetta(D):
    a0 = math.asin((4.86 - MZ) / R1)
    n = 44
    giro = lambda r: mezzo_giro(0.0, MZ, r, n, a0 * 0.4, math.pi - a0 * 0.4)
    r0, r1 = 0.920, R1
    t = lambda r: (r - r0) / (r1 - r0)
    gcr.aperto(PI, giro(r0), giro(r1), [(0, -0.10), (0, 0.022), (t(0.945), 0.030), (t(0.985), 0.026), (t(0.990), 0.046), (t(1.004), 0.052), (t(1.03), 0.082), (t(1.08), 0.100), (t(1.13), 0.086), (t(1.158), 0.056), (t(1.172), 0.050), (t(1.176), 0.066),
                                          (t(1.196), 0.066), (t(1.200), 0.052), (t(1.290), 0.056), (t(1.294), 0.074), (t(1.312), 0.078), (t(1.330), 0.098), (t(1.375), 0.128), (t(1.392), 0.160), (t(1.400), 0.176), (1, 0.178), (1, -0.03)])
    gcr.aperto(CN, giro(1.402), giro(R1 + 0.004), [(0, 0.15), (0.2, 0.1795), (1, 0.180), (1, -0.02)])
    prisma(PI, [(0.932, 4.60)] + mezzo_giro(0.0, MZ, 0.932, 24) + [(-0.932, 4.60)], -0.15, -0.100)
    orlo = scala(D["gola"], 0.060, 0.108, 0.045)
    libero = lambda a, m: all(abs(a - math.radians(g)) > m for g in (90, 49, 131))
    for k in range(48):                                     # il cordone d'alloro: file di tre foglie che salgono verso la chiave
        a = a0 + (math.pi - 2 * a0) * (k + 0.5) / 48
        s = 1 if a < math.pi / 2 else -1
        posa(SF, D["lauro"], 1.081 * math.cos(a), MZ + 1.081 * math.sin(a), 0.080, 1.0, s, kz=0.98, giro=a + s * math.pi / 2)
    for k in range(37):                                     # la fascia: cane corrente
        a = a0 + (math.pi - 2 * a0) * (k + 0.5) / 37
        if libero(a, 0.10):
            posa(SF, D["corrente"], 1.247 * math.cos(a), MZ + 1.247 * math.sin(a), 0.052, 1.0, 1 if a < math.pi / 2 else -1, giro=a - math.pi / 2)
    for k in range(66):                                     # la gola di fuori
        a = a0 + (math.pi - 2 * a0) * (k + 0.5) / 66
        posa(SF, orlo, 1.314 * math.cos(a), MZ + 1.314 * math.sin(a), 0.076, 1.0, 1, giro=a - math.pi / 2, inc=0.80)
    for k in range(46):                                     # perline sul listello interno
        a = a0 + (math.pi - 2 * a0) * (k + 0.5) / 46
        gsd.disco(SF, 0.962 * math.cos(a), MZ + 0.962 * math.sin(a), 0.014, 0.02, 0.040, 6)
    for g in (49, 90, 131):
        a = math.radians(g)
        posa(SF, D["cherubino"], 1.255 * math.cos(a), MZ + 1.255 * math.sin(a), 0.095, 1.0, 1, giro=a - math.pi / 2)
    ombre(D["madonna"], 0.90, -1.0)
    ombre(D["testa"], 0.94, -1.0)
    posa(SF, D["madonna"], 0.0, 4.84, 0.0, 1.0)
    posa(SF, D["testa"], 0.022, 5.742, 0.088, 1.12, inc=0.10)


# ---- parapetti e gradini ---------------------------------------------------------------------------------------------------------------
def corniciato(x0, x1, z0, z1):
    """specchio incassato sulla faccia di un parapetto."""
    anello(PL, rett(x0 + 0.022, x1 - 0.022, z0 + 0.022, z1 - 0.022), rett(x0, x1, z0, z1), [(0, -0.01), (0, 0.004), (0.5, 0.015), (1, 0.015), (1, -0.01)])
    box(FO, x0 + 0.018, x1 - 0.018, z0 + 0.018, z1 - 0.018, -0.01, 0.0025)


def parapetti(D):
    basso = [(0.100, -0.5), (0.100, 0.420), (0.084, 0.440), (0.080, 0.505), (0.094, 0.515), (0.106, 0.560), (0.094, 0.605), (0.070, 0.612), (0.064, 0.650), (0.036, 0.690), (0.030, 0.745), (0.012, 0.755), (0.0, 0.775)]
    alto = [(0.0, 1.195), (0.016, 1.205), (0.020, 1.240), (0.052, 1.270), (0.060, 1.300), (0.085, 1.304), (0.112, 1.318), (0.118, 1.350), (0.112, 1.392), (0.090, 1.408), (0.0, 1.412)]
    c = random.Random(9)
    for s in LAT:
        xi, xe, f = 0.92, 1.33, 1.05
        pl = [(xi, -0.05), (xi, f), (xe, f), (xe, -0.05)]
        pl = pl if s > 0 else [(-x, d) for x, d in pl[::-1]]
        # la U gira attorno al parapetto: a zoccolo e cappello servono i lati fitti, sono pietre sbocconcellate
        corsa(PL, pl, basso, -0.10)
        a, b = sorted((s * xi, s * xe))
        box(PL, a, b, 0.70, 1.30, -0.05, f)
        if s < 0:                                           # quello di sinistra ha il labbro dello zoccolo nero di muschio
            corsa(CN, pl, [(0.0955, 0.516), (0.1080, 0.560), (0.0960, 0.6065), (0.0720, 0.6135), (0.0660, 0.640)], -0.10)
        corsa(PL, pl, alto, -0.10)
        box(PL, a + 0.05, b - 0.05, 1.30, 1.412, -0.05, f - 0.05)
        for k, (p, q) in enumerate(zip(pl, pl[1:])):        # giunti dei blocchi dello zoccolo e due croste scure sotto il cappello
            with parete(p, q) as L:
                box(FO, -0.095, L + 0.095, 0.243, 0.252, 0.09, 0.1022)
                for u, z0, z1 in ((0.42, -0.1, 0.243), (0.70, 0.252, 0.42)) if L > 0.6 else ((0.36, -0.1, 0.243),):
                    box(FO, u * L - 0.004, u * L + 0.004, z0, z1, 0.09, 0.1022)
                n = max(5, round((L + 0.23) / 0.070))      # la crosta nera cola dall'orlo del cappello
                orlo = curva([(-0.115 + (L + 0.23) * i / n, 1.366 - (0.034 * c.random() if i % 2 else 0.0)) for i in range(n + 1)], 3)
                prisma(CN, [(L + 0.115, 1.382), (-0.115, 1.382)] + [tuple(p) for p in orlo], 0.10, 0.1200)
        corsa(CN, pl, [(0.05, 1.370), (0.1195, 1.370), (0.1150, 1.394), (0.0920, 1.4105), (0.040, 1.4145)], -0.10)
        lastra(CN, [(a - 0.06, 0.02), (b + 0.06, 0.02), (b + 0.06, f + 0.06), (a - 0.06, f + 0.06)], 1.400, 1.4140)
        with parete((a, f), (b, f)) as L:                   # fronte: il mascherone nel cartoccio
            corniciato(L / 2 - 0.165, L / 2 + 0.165, 0.795, 1.135)
            posa(SF, D["mascherone"], L / 2, 0.965, 0.002, 0.97, s)
        dentro, fuori = ((s * xi, -0.05), (s * xi, f)), ((s * xe, f), (s * xe, -0.05))
        for (p, q), d0, d1, s1 in ((dentro, 0.215, 0.985, -1), (fuori, 0.155, 0.915, 1)):
            with parete(*((p, q) if s > 0 else (q, p))) as L:
                u = (lambda d: d + 0.05) if (s1 < 0) == (s > 0) else (lambda d: f - d)
                x0, x1 = sorted((u(d0), u(d1)))
                corniciato(x0, x1, 0.788, 1.152)
                posa(SF, D["drago" if s1 < 0 else "girale"], (x0 + x1) / 2, 0.780, 0.001, 0.95, s1 * s, kz=0.97)
        # piedistallo della lesena di fuori
        a, b = sorted((s * 1.300, s * 1.640))
        pl2 = [(a, -0.03), (a, 0.060), (b, 0.060), (b, -0.03)]
        k = 0.62
        corsa(PL, pl2, [(o * k, z) for o, z in basso], -0.03)
        box(PL, a, b, 0.70, 1.30, -0.05, 0.060)
        corsa(PL, pl2, [(o * k, z) for o, z in alto], -0.03)
        with parete((a, 0.060), (b, 0.060)) as L:
            m = L / 2 + s * 0.02
            corniciato(m - 0.115, m + 0.115, 0.795, 1.140)
            posa(SF, D["cespo"], m, 0.965, 0.002, 0.95)
    # gradini di pietra scura
    for z0, z1, d in ((-0.5, 0.160, 1.146), (0.10, 0.345, 0.738)):
        corsa(GR, [(-0.90, -0.20), (-0.90, d), (0.90, d), (0.90, -0.20)], [(-0.008, z0), (-0.008, z1 - 0.045), (0.0, z1 - 0.036), (0.0, z1 - 0.008), (-0.010, z1)], -0.60)
        box(GR, -0.88, 0.88, z0, z1 - 0.001, -0.22, d - 0.30)
    box(GR, -VANO - 0.02, VANO + 0.02, 0.10, 0.368, -0.30, 0.030)


# ---- intorno ---------------------------------------------------------------------------------------------------------------------------
def suolo():
    """basole piccole lungo la facciata e la strada; il resto della via lo lastrica il gioco."""
    xs = [XS - 0.30, -3.2, -1.44, 0.0, 1.44, 3.2, XD + 0.45]
    for mat, d0, d1 in ((BO, -0.05, 1.42), (PV, 1.42, STRISCIA)):
        ds = (d0, (d0 + d1) / 2, d1) if d1 - d0 > 1 else (d0, d1)
        v = [kit.P(x, zpav(x, d), d) for x in xs for d in ds]
        m = len(ds)
        kit.add(mat, v, [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(len(xs) - 1) for k in range(m - 1)])
    giro = [(xs[0], -0.05), (xs[0], STRISCIA)] + [(x, STRISCIA) for x in xs[1:]] + [(xs[-1], -0.05)]
    v = [kit.P(x, zpav(x, d) - g, d) for x, d in giro for g in (0.0, 0.30)]
    kit.add(PV, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(giro) - 1)])


def arredi():
    # pannello turistico su palo di ghisa, attaccato al muro
    x, d = 2.64, 0.200
    z = zpav(x, d)
    lathe(NE, x, d, z - 0.02, [(0.0, 0.095), (0.05, 0.095), (0.07, 0.070), (0.13, 0.062), (0.15, 0.042), (0.50, 0.036), (0.52, 0.048), (0.55, 0.048), (0.57, 0.034), (1.08, 0.032)], seg=12)
    x0, x1, z0, z1 = 2.375, 2.930, 1.060, 2.200
    box(NE, x0, x1, z0, z1, 0.165, 0.225)
    box(NE, x0 - 0.012, x1 + 0.012, z1 - 0.030, z1 + 0.012, 0.155, 0.235)
    box(NE, x0 - 0.012, x1 + 0.012, z0 - 0.012, z0 + 0.020, 0.155, 0.235)
    box(CA, x0 + 0.040, x1 - 0.040, z0 + 0.275, z1 - 0.055, 0.22, 0.2285)
    c = random.Random(4)
    for k in range(22):                                     # righe di testo che non si leggono, uno stemmino e un disegno
        zz = z1 - 0.215 - 0.026 * k
        if 6 <= k <= 11:
            continue
        w = 0.185 * c.uniform(0.55, 1.0)
        box(SC, (x0 + x1) / 2 - w, (x0 + x1) / 2 + w, zz, zz + 0.008, 0.226, 0.2297)
    gsd.disco(SC, (x0 + x1) / 2, z1 - 0.110, 0.022, 0.226, 0.2297, 10)
    for q in LAT:
        box(SC, (x0 + x1) / 2 + q * 0.075 - 0.045, (x0 + x1) / 2 + q * 0.075 + 0.045, z1 - 0.470, z1 - 0.375, 0.226, 0.2293)
        box(CA, (x0 + x1) / 2 + q * 0.075 - 0.038, (x0 + x1) / 2 + q * 0.075 + 0.038, z1 - 0.463, z1 - 0.382, 0.226, 0.2297)
    # cavi lungo la facciata, con le fascette
    pti = [(-4.66, 6.70), (-4.16, 6.545), (-3.0, 6.560), (-1.6, 6.555), (-0.95, 6.500), (0.0, 6.485), (0.95, 6.500), (2.0, 6.530), (3.2, 6.545), (4.10, 6.600), (4.42, 6.590), (4.55, 6.480)]
    for o, r, e in ((0.0, 0.015, 0.016), (0.027, 0.010, 0.012)):
        for (xa, za), (xb, zb) in zip(pti, pti[1:]):
            tube(FE, (xa, za + o, e), (xb, zb + o, e), r, r, 5)
    for x in (-3.9, -3.0, -2.1, -1.3, -0.5, 0.5, 1.4, 2.0, 2.5, 2.9, 3.4, 4.0):
        z = float(np.interp(x, [p[0] for p in pti], [p[1] for p in pti]))
        box(LT, x - 0.005, x + 0.005, z - 0.018, z + 0.040, 0.0, 0.034)
    for x, z, a, b, k in ((1.84, 0.475, 0.070, 0.060, 12), (1.90, 0.440, 0.060, 0.045, 13), (1.80, 0.520, 0.040, 0.030, 14)):
        gcr.macchia(IS, x, z, a, b, 0.0005 * (k - 12), k)
    # (sopra: intonaco caduto accanto al parapetto)
    # telecamera a sinistra
    box(LT, -4.355, -4.245, 2.69, 2.79, 0.0, 0.035)
    tube(LT, (-4.30, 2.745, 0.03), (-4.27, 2.735, 0.10), 0.016, 0.016, 6)
    tube(LT, (-4.31, 2.755, 0.055), (-4.19, 2.715, 0.230), 0.034, 0.034, 8)
    tube(NE, (-4.19, 2.715, 0.230), (-4.187, 2.714, 0.234), 0.027, 0.027, 8)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        (ax, ad), (bx, bd) = DIETRO
        lastra(FI, [(XS, 0.0), (bx, bd), (ax, ad), (XD, 0.0)], -0.9, 12.7)
        prisma(AL, [(-2.7, 12.6), (2.6, 12.6), (0.25, 14.6), (-0.40, 14.6)], -0.75, 0.05)
        for s in LAT:
            a, b = sorted((s * 0.82, s * 1.43))
            box(PL, a, b, -0.5, 0.76, -0.05, 1.15)
            a, b = sorted((s * 0.92, s * 1.33))
            box(PL, a, b, 0.7, 1.32, -0.05, 1.05)
            a, b = sorted((s * 0.805, s * 1.445))
            box(PL, a, b, 1.30, 1.412, -0.05, 1.165)
            lathe(PF, s * XC, DC, 1.40, [(0.0, 0.19), (0.2, 0.16), (2.3, 0.15), (2.62, 0.21)], seg=8)
            a, b = sorted((s * 1.30, s * 1.66))
            box(PI, a, b, -0.5, 4.0, -0.05, 0.08)
        corsa(CO, intera(MEZZA), [(0.03, 4.0), (0.08, 4.6), (0.23, 4.80), (0.23, 4.88)], -0.05)
        prisma(PI, mezzo_giro(0.0, MZ, R1, 10), -0.05, 0.15)
        box(CO, -1.05, 1.05, 9.25, 9.56, -0.05, 0.30)
        box(PI, -1.0, 1.0, 6.52, 6.70, -0.05, 0.27)
        box(GR, -0.90, 0.90, -0.5, 0.160, -0.05, 1.146)
        box(GR, -0.90, 0.90, 0.10, 0.345, -0.05, 0.738)
        box(NE, 2.375, 2.930, 1.05, 2.21, 0.0, 0.235)
        box(NE, 2.58, 2.70, -0.3, 1.1, 0.14, 0.26)
        xs = [XS - 0.30, 0.0, XD + 0.45]
        for p, q in zip(xs, xs[1:]):
            v = [kit.P(x, z, d) for x in (p, q) for d, z in ((-0.05, -0.8), (-0.05, zpav(x, -0.05)), (STRISCIA, zpav(x, STRISCIA)), (STRISCIA, -0.8))]
            kit.add(BO, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)])
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------
def colato(nome, seme, da, fasce, n=256, scuro=(0.330, 0.305, 0.270)):
    """intonaco beige con le colature grigie nei punti della foto. da = quota da cui parte la ripetizione; fasce = [(x0, x1, cima, fondo, forza)]."""
    rng, lato = np.random.default_rng(seme), kit.TILE[nome]
    z = (np.arange(n) + 0.5) / n * lato + GIU               # riga 0 in basso
    z = z + np.ceil((da - z) / lato) * lato
    x = (np.arange(n) + 0.5) / n * lato
    x = np.where(x > lato / 2, x - lato, x)
    fili = soffio(rng, n, 2.0, 24)
    fini = soffio(rng, n, 0.9, 10)
    quanto = np.zeros((n, n))
    for a, b, alto, basso, forza in fasce:
        orlo = np.clip(np.minimum(x - a, b - x) / max(0.08, 0.35 * (b - a)), 0, 1)
        orlo = orlo * orlo * (3 - 2 * orlo)
        giu = np.clip((z - basso) / (alto - basso), 0, 1) ** 0.55 * np.clip((alto + 0.08 - z) / 0.22, 0, 1)
        quanto = np.maximum(quanto, forza * orlo[None, :] * giu[:, None])
    if da < 0:                                              # al piede lo sporco umido, verdastro
        quanto = np.maximum(quanto, np.clip((0.34 + 0.09 * soffio(rng, n, 9, 4) - z[:, None]) / 0.30, 0, 1) * 0.62)
    nero = np.clip(quanto * (0.72 + 0.34 * fili + 0.16 * fini), 0, 0.9)
    t = 1 + 0.030 * soffio(rng, n, 22, 30) + 0.022 * soffio(rng, n, 7, 14) + 0.012 * fili + rng.uniform(-0.016, 0.016, (n, n))
    base = np.array(kit.COLORS[nome]) * t[..., None]
    base = base * (1 + 0.020 * soffio(rng, n, 16, 24)[..., None] * np.array((1.0, 0.0, -1.5)))
    return salva(nome, np.clip(base * (1 - nero[..., None]) + np.array(scuro) * nero[..., None], 0, 1), FILE)


def pietra(nome, seme, forza, vene, pori=0.02, n=128, lungo=1.0):
    """pietra leccese vecchia: tinta morbida, vene larghe appena più chiare o più scure, pori minuti. vene = [(colore, quanto copre)]."""
    rng = np.random.default_rng(seme)
    k = n / 128
    t = np.array(kit.COLORS[nome]) * (1 + forza * soffio(rng, n, 16 * k * lungo, 12 * k) + 0.7 * forza * soffio(rng, n, 4 * k * lungo, 3 * k) + 0.6 * forza * soffio(rng, n, 1.2 * k * lungo, k) + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    for tinta, q in vene:
        m = np.clip(0.30 + 0.30 * soffio(rng, n, 11 * k * lungo, 7 * k) + 0.22 * soffio(rng, n, 3 * k * lungo, 2 * k), 0, 1)[..., None] * q
        t = t * (1 - m) + np.array(tinta) * m
    t[rng.random((n, n)) < pori] *= 0.86
    return salva(nome, np.clip(t, 0, 1), FILE)


ALTO = [(-4.35, -3.92, 11.65, 6.4, 0.62), (3.80, 4.12, 11.9, 6.2, 0.78), (4.10, 4.60, 11.9, 9.5, 0.22), (-4.7, -4.35, 11.6, 8.0, 0.30), (2.30, 2.75, 12.9, 8.75, 0.42), (2.75, 3.60, 12.2, 9.0, 0.28), (1.55, 1.85, 13.5, 9.8, 0.22),
        (-0.55, 0.10, 14.5, 10.6, 0.34), (0.35, 0.80, 14.4, 11.0, 0.20), (-2.20, -1.70, 13.2, 9.4, 0.24), (-3.40, -2.95, 12.2, 9.0, 0.20), (-1.30, -0.95, 13.8, 11.2, 0.20), (-4.6, 4.6, 14.5, 11.0, 0.10),
        (-3.02, -1.78, 7.12, 6.3, 0.46), (1.78, 3.02, 7.12, 6.2, 0.40), (0.95, 1.10, 9.5, 7.0, 0.35), (-1.12, -0.98, 9.5, 7.4, 0.25), (-0.10, 0.08, 12.5, 11.4, 0.35)]
BASSO = [(-4.35, -3.92, 9.0, 1.2, 0.42), (3.80, 4.12, 9.0, 2.6, 0.55), (-3.02, -1.78, 7.2, 5.3, 0.30), (1.78, 3.02, 7.2, 5.5, 0.26), (1.72, 2.02, 5.05, 4.0, 0.52), (-2.02, -1.80, 5.0, 4.3, 0.35), (-3.70, -2.56, 3.25, 2.7, 0.28), (2.56, 3.70, 3.25, 2.7, 0.28)]


FERMI = (BA_, AL, FI, ST, CN, PI, PF, CO, PL, GR, PO, VT, TL, TF, PV, BO, CA, NE)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.P = _punto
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
    for f, a in ((muri, ()), (coronamento, (D,)), (finestre, ()), (porta, ()), (stipiti, (D,)), (colonne, (D,)), (trabeazione, (D,)), (lunetta, (D,)), (parapetti, (D,)), (suolo, ()), (arredi, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((LT, IS, SC, OR))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 7, 1.8), (-2.2, 1.0, 1.7), (2.0, 1.2, 1.7), (0, 1.6, 1.7), (0, 0.5, 2.0), (-6, 4, 1.8), (6.4, 3, 1.8), (0, 4.5, 1.8), (3.4, 3.6, 1.5), (-3.4, 3.6, 1.5), (0, 3, 0.5), (2.0, 0.7, 0.8), (-2.0, 0.7, 0.8),
                                                 (0, 0.9, 1.0), (0, 9, 9), (6, 8, 14), (-7, 6, 13), (0, 3, 6), (0, 4, 12), (2, 2, 5), (-2, 2, 5), (14, 10, 22), (13, -20, 20), (0, 16, 24), (-14, 5, 24), (-14, -24, 24), (0, -32, 20), (3, 2.5, 11),
                                                 (-3, 2.5, 11), (0, -6, 15), (4, -9, 13.5), (9, -6, 1.8), (-7, -6, 6), (2.4, 0.5, 7.9), (-2.4, 0.5, 7.9), (0, 0.6, 7.7))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.5))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1579, {
        PO: r(0.14, 0.004), PR: r(0.12, 0.004), VT: r(0.10, 0.0), TL: r(0.08, 0.0), FE: r(0.12, 0.01), NE: r(0.06, 0.0), CA: r(0.05, 0.0), SC: r(0.05, 0.0), LT: r(0.03, 0.0), BU: r(0.05, 0.0), TQ: r(0.08, 0.0), IS: r(0.10, 0.0), OR: r(0.12, 0.02),
        PV: ("conci", 128, 5, 4, 0.13, 0.74, 0.10), BO: ("conci", 128, 9, 7, 0.15, 0.74, 0.10)})
    for m, s, v in ((FI, 71, 0.045), (TF, 72, 0.05), (ST, 73, 0.04)):
        img[m] = intonaco(m, s, v)
    img[BA_] = colato(BA_, 81, -1.0, BASSO)
    img[AL] = colato(AL, 82, 6.0, ALTO)
    chiaro, bruno, nero = (0.815, 0.715, 0.590), (0.560, 0.445, 0.320), (0.300, 0.270, 0.230)
    img[PI] = pietra(PI, 83, 0.030, ((chiaro, 0.45), (bruno, 0.30)))
    img[PF] = pietra(PF, 84, 0.035, ((chiaro, 0.35), ((0.620, 0.500, 0.330), 0.45)), 0.05)
    img[CO] = pietra(CO, 85, 0.032, ((chiaro, 0.35), (bruno, 0.40)), 0.02, lungo=2.0)
    img[SF] = pietra(SF, 86, 0.022, ((chiaro, 0.30), (bruno, 0.16)), 0.0)
    img[SB] = pietra(SB, 91, 0.030, (((0.640, 0.530, 0.405), 0.30), ((0.480, 0.380, 0.275), 0.25)), 0.0)
    img[FO] = pietra(FO, 87, 0.040, (((0.640, 0.530, 0.405), 0.40), ((0.430, 0.335, 0.240), 0.45)), 0.03)
    img[PL] = pietra(PL, 88, 0.045, (((0.770, 0.680, 0.560), 0.45), (bruno, 0.45), (nero, 0.22)), 0.06)
    img[CN] = pietra(CN, 89, 0.070, (((0.580, 0.535, 0.460), 0.60), ((0.220, 0.200, 0.170), 0.55)), 0.05)
    img[GR] = pietra(GR, 90, 0.045, (((0.560, 0.530, 0.490), 0.45), ((0.300, 0.285, 0.260), 0.45)), 0.03)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
