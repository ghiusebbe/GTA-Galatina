"""
Oratorio confraternale dell'Immacolata Concezione a Gallipoli (1767-1768) in Via Raymondo Alessandro Pasca, accanto a San Francesco d'Assisi: facciata ocra
con due porte dai timpani azzurri, il finestrone con la stella a sei punte, due lesene dai capitelli fogliati, il cornicione scrostato coi coppi, il
fastigio a volute con la croce di pietra; a destra il muretto del cortile, davanti le tre aiuole di piante grasse.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_immacolata.blend --python Modelli/gallipoli_immacolata.py [-- bozza]
    blender -b Modelli/gallipoli_immacolata.blend --python Tools/blender_landmark.py -- esporta

Misure: una panoramica con la macchina ricostruita sulle coppie uguali della facciata, scala e verso dalla carta del paese, controprova sull'ortofoto
(Tools/sorgenti/gallipoli_immacolata/misure.json). Fonti e stime: LEGGIMI.md. Capitelli, chiave, croce e piante stanno in gallipoli_immacolata_figure.py.
Unità: metri; x lungo la facciata (0 = asse delle due porte, positivo a destra di chi guarda), d verso la strada (0 = muro), z = 0 a dieci centimetri dal
lastricato; GIU porta queste quote al terreno del gioco.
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

import galatina_san_biagio as gsb  # noqa: E402
import gallipoli_crocifisso as gcr  # noqa: E402
import gallipoli_immacolata_figure as figure  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_san_biagio import intonaco, morbida  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, posa, solido, volto  # noqa: E402

ID = "gallipoli_immacolata"
N, FILE = "gim_", "gallipoli_im_"
LAT = (-1, 1)

OC, FI, AZ, AC, AB, GC, GB, IN, PO, TL, V1, V2, CP, TF, CR, PL, MB, CO, WH, FE, GH, CA, LT, BU, PV, CE, BA, GI, PP, ZA, TE, VE, VG, VF, VB, LE, SO = (N + n for n in (
    "ocra", "fianco", "azzurro", "cornicione", "basi", "capitello", "risalto", "intonaco", "porta", "telaio", "vetro", "vetro_blu", "coppo", "tetto", "croce", "pluviale", "muretto", "copertina", "calce", "ferro",
    "nero", "cartello", "scritte", "buio", "lastre", "cemento", "basole", "giallo", "pietra", "zampe", "terra", "foglie", "foglie_grigie", "fiori", "bosso", "fusti", "soglia"))
kit.COLORS.update({
    OC: (0.890, 0.700, 0.465), FI: (0.80, 0.69, 0.53), AZ: (0.500, 0.615, 0.755), AC: (0.495, 0.610, 0.750), AB: (0.455, 0.565, 0.705), GC: (0.675, 0.640, 0.585), GB: (0.610, 0.505, 0.410), IN: (0.815, 0.745, 0.635), PO: (0.155, 0.125, 0.115),
    TL: (0.475, 0.310, 0.220), V1: (0.345, 0.395, 0.430), V2: (0.120, 0.120, 0.330), CP: (0.560, 0.440, 0.335), TF: (0.60, 0.60, 0.585), CR: (0.520, 0.450, 0.365), PL: (0.350, 0.170, 0.130), MB: (0.880, 0.785, 0.615), CO: (0.455, 0.410, 0.345),
    WH: (0.880, 0.870, 0.840), FE: (0.52, 0.49, 0.46), GH: (0.085, 0.082, 0.085), CA: (0.330, 0.205, 0.165), LT: (0.93, 0.92, 0.89), BU: (0.05, 0.045, 0.045), PV: (0.800, 0.710, 0.625), CE: (0.610, 0.600, 0.565), BA: (0.660, 0.600, 0.520),
    GI: (0.930, 0.600, 0.070), PP: (0.520, 0.490, 0.440), ZA: (0.850, 0.820, 0.785), TE: (0.270, 0.200, 0.150), VE: (0.260, 0.400, 0.180), VG: (0.360, 0.460, 0.330), VF: (0.660, 0.620, 0.190), VB: (0.200, 0.340, 0.150), LE: (0.480, 0.390, 0.290), SO: (0.620, 0.600, 0.570)})
kit.TILE.update({OC: 6.0, FI: 7.0, AZ: 2.4, AC: 2.4, AB: 1.4, GC: 1.2, GB: 2.4, IN: 1.4, PO: 1.0, TL: 1.0, V1: 1.0, V2: 1.0, CP: 1.0, TF: 4.0, CR: 0.8, PL: 1.0, MB: 4.0, CO: 1.6, WH: 4.0, FE: 1.0, GH: 1.0, CA: 1.0, LT: 1.0, BU: 1.0, PV: 2.6, CE: 3.0,
                 BA: 2.2, GI: 1.0, PP: 1.0, ZA: 1.0, TE: 1.0, VE: 0.6, VG: 0.6, VF: 0.6, VB: 0.5, LE: 0.6, SO: 1.0})
A, B = (-12.0, -5.0), (12.0, -5.0)
gsb.FILE = FILE
gcr.ALFABETO.update({"Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]], "6": [[(0.9, 1), (0.3, 0.85), (0, 0.5), (0, 0.2), (0.3, 0), (0.7, 0), (1, 0.2), (1, 0.42), (0.7, 0.58), (0.1, 0.5)]], "-": [[(0.2, 0.45), (0.8, 0.45)]], "'": [[(0.5, 1), (0.4, 0.75)]],
                     "8": [[(0.5, 0.54), (0.1, 0.72), (0.25, 1), (0.75, 1), (0.9, 0.72), (0.5, 0.54), (0, 0.28), (0.25, 0), (0.75, 0), (1, 0.28), (0.5, 0.54)]]})

CASO = random.Random(1767)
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


GIU = -(_suolo(0.0, 3.7) + 0.16)                            # z delle foto -> quota del gioco: la strada sta sedici centimetri sotto lo zero


def terra(x, d):
    return _suolo(x, d) + GIU


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto

# ---- piante e quote -------------------------------------------------------------------------------------------------------------------
X0, X1, FONDO = -4.20, 4.34, -17.65                         # corpo della chiesa
LS, LD, SL = (-3.83, -3.11), (3.42, 4.18), 0.13             # cornicione: capi e sporgenza dei risalti (non stanno alla stessa distanza dall'asse delle porte)
PS, PD = (-3.866, -3.230), (3.554, 4.210)                   # lesene in basso; salendo si accostano di otto centimetri
PORTA, FIN = 1.72, 0.057                                    # asse delle porte e del finestrone
PIANO = -0.10                                               # lastricato
CIMA = 9.66                                                 # sopra il cornicione
CORTILE = [(4.40, 0.0), (5.07, 2.04), (8.95, 2.04)]          # filo del muretto: scappa in fuori, poi corre lungo la strada


def orlo(x):
    """dove comincia la carreggiata del gioco."""
    return 3.10 + (x + 10.2) * 0.065


def zpav(x, d):
    """lastricato e battuto: piano fino alle aiuole, poi raccorda la strada."""
    e = orlo(x)
    t = min(1.0, max(0.0, (d - 2.0) / (e - 2.0)))
    return PIANO * (1 - t) + (terra(x, e) + 0.015) * t


@contextmanager
def parete(p, q):
    """lavora sul muro che va da p a q (pianta), con p a sinistra di chi lo guarda da fuori."""
    prima = volto(p[0], p[1], math.atan2(p[1] - q[1], q[0] - p[0]))
    yield math.dist(p, q)
    kit.frame[:] = prima


def lastra(mat, pianta, z0, z1):
    """scultura.lastra col giro dei punti messo sempre nel verso giusto."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pianta, pianta[1:] + pianta[:1]))
    scultura.lastra(mat, pianta if area > 0 else pianta[::-1], z0, z1)


def archetto(c, r, z, h, n, giu=False):
    """mezza ellisse, da destra a sinistra (giu: sotto z)."""
    return [(c + r * math.cos(math.pi * i / n), z + (-1 if giu else 1) * h * math.sin(math.pi * i / n)) for i in range(n + 1)]


# ---- muro, lesene, cornicione -----------------------------------------------------------------------------------------------------------
def dentro_finestra(k=0.0, n=14):
    """vano del finestrone: fianchi dritti, sopra e sotto mezzo tondo, con un dentino agli attacchi. k = quanto si stringe."""
    c, a, r = FIN, 0.545 - k, 0.495 - k
    return [(c + a, 6.07), (c + a, 7.60)] + archetto(c, r, 7.60, 0.42 - k, n) + [(c - a, 7.60), (c - a, 6.07)] + [p for p in archetto(c, r, 6.07, 0.43 - k, n, True)[::-1]]


def fuori_finestra(n=14):
    """giro di fuori della mostra, un punto per ogni punto del vano: orecchie in alto e in basso."""
    c, a, r = FIN, 0.815, 0.690
    return [(c + a, 5.870), (c + a, 7.775)] + archetto(c, r, 7.775, 0.485, n) + [(c - a, 7.775), (c - a, 5.870)] + [p for p in archetto(c, r, 5.870, 0.445, n, True)[::-1]]


def muri():
    fori = [(rett(s * PORTA - 0.56, s * PORTA + 0.56, 0.08, 2.36), None) for s in LAT] + [(dentro_finestra(-0.02), None)]
    solido(OC, rett(X0, X1, -0.9, CIMA - 0.05), fori, -0.45, 0.0)
    with parete((X1, 0.0), (X1, FONDO)) as W:                # fianco sul cortile (stimato: liscio)
        box(FI, 0.01, W, -0.9, 9.10, -0.45, -0.004)
        corsa(CP, [(0.45, 0.0), (W + 0.02, 0.0)], [(0.0, 9.00), (0.05, 9.02), (0.07, 9.12), (0.0, 9.16)], -0.4)
    with parete((X0, FONDO), (X0, 0.0)) as W:
        box(FI, 0.0, W - 0.01, -0.9, 9.10, -0.45, -0.004)
        corsa(CP, [(-0.02, 0.0), (W - 0.45, 0.0)], [(0.0, 9.00), (0.05, 9.02), (0.07, 9.12), (0.0, 9.16)], -0.4)
    c = (X0 + X1) / 2
    with parete((X1, FONDO), (X0, FONDO)) as W:             # dietro (stimato)
        prisma(FI, [(0.0, -0.9), (W, -0.9), (W, 9.15), (W / 2, 10.10), (0.0, 9.15)], -0.45, 0.0)
    f0, f1, zg, zc = -0.40, FONDO + 0.40, 9.10, 9.98         # copertura grigia a due falde
    v = [kit.P(x, z, d) for d in (f0, f1) for x, z in ((X0 + 0.38, zg), (c, zc), (X1 - 0.38, zg), (X1 - 0.38, 8.5), (X0 + 0.38, 8.5))]
    kit.add(TF, v, [[0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9], [0, 4, 3, 2, 1], [5, 6, 7, 8, 9]])
    # la striscia di muro fra la chiesa e la casa di sinistra, dietro il pluviale
    box(OC, -4.56, X0 + 0.02, -0.9, 8.30, -0.45, -0.05)


def lesene():
    for (a, b), s in ((PS, 1), (PD, -1)):
        v = [kit.P(x + s * q, z, d) for z, q in ((0.80, 0.0), (7.42, 0.088)) for x, d in ((a, -0.05), (b, -0.05), (b, SL), (a, SL))]
        kit.add(AZ, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        o = 0.13 if s > 0 else 0.155
        pl = [(a - 0.13, -0.05), (a - 0.13, 0.250), (b + o, 0.250), (b + o, -0.05)]
        corsa(AB, pl, [(0.0, -0.45), (0.0, 0.570), (-0.012, 0.588), (-0.042, 0.592), (-0.044, 0.690), (-0.058, 0.696), (-0.050, 0.725), (-0.052, 0.770), (-0.070, 0.798), (-0.100, 0.820), (-0.122, 0.836)], -0.20)


def giro_trab():
    return [(LS[0], -0.70), (LS[0], SL), (LS[1], SL), (LS[1], 0.0), (LD[0], 0.0), (LD[0], SL), (LD[1], SL), (LD[1], -0.70)]


ARCHI = [(0.040, 8.115), (0.040, 8.245), (0.058, 8.255), (0.058, 8.348), (0.072, 8.368), (0.110, 8.420), (0.116, 8.425), (0.116, 8.478), (0.0, 8.500)]
CORN = [(0.0, 8.930), (0.040, 8.935), (0.040, 9.045), (0.092, 9.050), (0.100, 9.062), (0.100, 9.158), (0.135, 9.162), (0.150, 9.190), (0.190, 9.212), (0.200, 9.222), (0.300, 9.224), (0.300, 9.312), (0.322, 9.316), (0.330, 9.345), (0.358, 9.350), (0.358, 9.380),
        (0.375, 9.400), (0.400, 9.455), (0.435, 9.515), (0.445, 9.560), (0.458, 9.565), (0.458, 9.640), (0.0, 9.700)]


SCROSTO = ((-3.62, -2.10), (2.50, 3.98))                   # dove il cornicione ha perso la tinta, in media


def trabeazione():
    corsa(AZ, [(LS[1] - 0.05, 0.0), (LD[0] + 0.05, 0.0)], ARCHI, -0.1)
    for a, b in ((-3.865, -3.150), (3.540, 4.205)):         # dado sopra il capitello
        box(IN, a, b, 8.12, 8.95, -0.70, SL)
    # il cornicione, a tratti corti dove la tinta è caduta: lì ritocchi() mette la pietra, fascia per fascia
    g = giro_trab()
    pl = []
    for p, q in zip(g, g[1:]):
        k = round((q[0] - p[0]) / 0.12) if q[0] - p[0] > 0.2 else 1
        pl += [(p[0] + (q[0] - p[0]) * i / k, p[1]) for i in range(k)
               if i == 0 or k < 9 or not SCROSTO[0][1] + 0.6 < p[0] + (q[0] - p[0]) * i / k < SCROSTO[1][0] - 0.6]
        if k == 1:
            pl[-1] = p
    corsa(AC, pl + [g[-1]], CORN, -0.12)
    lastra(TF, [(LS[0], -0.70), (LS[0], SL), (LS[1], SL), (LS[1], 0.0), (LD[0], 0.0), (LD[0], SL), (LD[1], SL), (LD[1], -0.70)], 9.50, 9.69)
    for a, b in zip(g[:-1], g[1:]):
        if a[0] == b[0]:                                    # i lati corti dei risalti: solo in fondo ai capi
            continue
        with parete((a[0], a[1]), (b[0], b[1])) as W:
            est = a[1] > 0.05
            x0, x1 = (-0.46, W + 0.46) if est else (0.47, W - 0.47)
            tegole(x0, x1, 0.500, 0.36 if est else 0.42, 9.655)
    for x, s in ((LS[0], -1), (LD[1], 1)):                  # coppi sui due capi, di fianco
        p, q = ((x, -0.70), (x, SL)) if s < 0 else ((x, SL), (x, -0.70))
        with parete(p, q) as W:
            tegole(0.0 if s < 0 else -0.40, W + (0.40 if s < 0 else 0.0), 0.500, 0.36, 9.655)


def tegole(x0, x1, d, lungo, z, passo=0.195):
    """fila di coppi: onda grossa due centimetri che sale verso il muro, ogni tegola un po' storta."""
    n = max(1, round((x1 - x0) / passo))
    w, v = (x1 - x0) / n, []
    for i in range(n):
        dz, dd, k = CASO.uniform(-0.012, 0.014), CASO.uniform(-0.035, 0.025), CASO.uniform(0.92, 1.08)
        for t, h in ((0.0, 0.0), (0.045, 0.036), (0.14, 0.060), (0.31, 0.073), (0.48, 0.060), (0.575, 0.036), (0.62, 0.0), (0.81, -0.020)):
            h *= k
            v.append((x0 + (i + t) * w, z + 0.045 + h + dz, d + dd * (1 if t < 0.62 else 0.4)))
    v.append((x1, z + 0.045, d))
    p = [kit.P(*q) for a, b, c in v for q in ((a, b, c), (a, b - 0.024, c), (a, b + 0.42 * lungo, c - lungo), (a, b - 0.024 + 0.42 * lungo, c - lungo))]
    f = []
    for i in range(len(v) - 1):
        a, b = 4 * i, 4 * i + 4
        f += [[a, b, b + 2, a + 2], [b + 1, a + 1, a + 3, b + 3], [a + 1, b + 1, b, a]]
    kit.add(CP, p, f)
    prisma(GB, rett(x0, x1, z - 0.02, z + 0.030), d - lungo, d - 0.07)         # la malta sotto


def capitelli(D):
    posa(AZ, D["capitello"], sum(LS) / 2, 0.0, 0.0, 1.0)
    posa(GC, D["capitello"], sum(LD) / 2, 0.0, 0.0, 1.0)
    for (a, b), m in ((LS, AZ), (LD, GC)):                  # abaco dai lati incavati, a due gradini
        c, w = (a + b) / 2, (b - a) / 2
        for s in LAT:                                       # la chiocciola delle volute, sopra il fogliame
            chiocciola(AZ if s < 0 or m == AZ else GC, c + s * 0.475, 8.115, 0.088, 0.33, 0.425, s, 1.7, 0.30)
        for k, (z0, z1) in enumerate(((8.170, 8.240), (8.240, 8.300))):
            e = 0.026 * k
            fronte = [(c + (w + 0.10 + e) * t, 0.285 + e + 0.09 * t * t) for t in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
            lastra(m, [(c - w - 0.05 - e, -0.1)] + [(c - w - 0.14 - e, 0.28 + e)] + fronte + [(c + w + 0.14 + e, 0.28 + e), (c + w + 0.05 + e, -0.1)], z0, z1)


# ---- fastigio ------------------------------------------------------------------------------------------------------------------------------
def fastigio(D):
    c, d0, d1 = 0.185, -0.42, -0.05
    fuori = [(1.86, 9.60), (1.84, 10.20), (1.78, 10.62), (1.575, 11.00), (1.36, 11.24), (1.10, 11.47), (0.86, 11.58), (0.66, 11.607), (0.52, 11.57), (0.42, 11.49)]
    fuori = [(x * 0.985, 1.62 + (z - 1.62) * 0.985) for x, z in fuori]       # letti sul piano del muro, ma la fascia sporge
    m = curva(fuori, 3)
    pieno = m + [(0.30, 11.22), (0.225, 11.36), (0.190, 11.55), (0.110, 11.70)]
    prisma(OC, [(c + x, z) for x, z in pieno] + [(c - x, z) for x, z in pieno[::-1]], d0, d1)
    for s in LAT:
        # la fascia azzurra: un nastro sporgente che finisce arricciato
        x, z, r = 0.440, 11.180, 0.168
        giro = [(x + (r - 0.055) * math.cos(a) * k, z + (r - 0.055) * math.sin(a) * k) for a, k in ((math.radians(95 + 24 * i), 1 - 0.043 * i) for i in range(17))]
        asse = scultura.scosta(fuori, 0.058)
        nastro(AZ, [(c + s * a, b) for a, b in curva(asse[:-1], 3)] + [(c + s * a, b) for a, b in giro[1:]], 0.058, d1 - 0.05, d1 + 0.075, 0.030)
        gcr.disco(AZ, c + s * x, z, r - 0.022, d1 - 0.05, d1 + 0.045, 20)
        gcr.disco(AZ, c + s * x, z, 0.040, d1, d1 + 0.095, 10)
    box(CR, c - 0.13, c + 0.13, 11.68, 11.76, -0.33, -0.05)
    posa(CR, D["croce"], c, 11.74, -0.17, 1.0)
    # i due pinnacoli, tozzi, con la tavoletta e la palla
    for x, d in ((-3.47, 0.13), (3.79, -0.05)):
        e = d - 0.30
        for (w0, q0, z0), (w1, q1, z1), mat in (((0.36, 0.32, 9.66), (0.325, 0.29, 10.72), OC), ((0.325, 0.29, 10.72), (0.235, 0.21, 11.00), OC), ((0.235, 0.21, 11.00), (0.185, 0.165, 11.24), OC), ((0.215, 0.195, 11.24), (0.215, 0.195, 11.30), CR)):
            v = [kit.P(x + a * w, z, e + b * q) for w, q, z in ((w0, q0, z0), (w1, q1, z1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        lathe(CR, x, e, 11.28, [(0.0, 0.075), (0.03, 0.080), (0.07, 0.110), (0.12, 0.112), (0.17, 0.085), (0.20, 0.03), (0.205, 0.0)], seg=10)


def nastro(mat, linea, mezzo, d0, d1, fine=None):
    """fascia larga due volte mezzo lungo una linea del prospetto; si assottiglia fino a 'fine' in fondo."""
    n = len(linea)
    larg = [mezzo if fine is None or i < 0.62 * n else mezzo + (fine - mezzo) * (i / (n - 1) - 0.62) / 0.38 for i in range(n)]
    v = []
    for i, (x, z) in enumerate(linea):
        a, b = linea[max(0, i - 1)], linea[min(n - 1, i + 1)]
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, nz = -math.sin(t) * larg[i], math.cos(t) * larg[i]
        v += [kit.P(x + nx, z + nz, d0), kit.P(x + nx, z + nz, d1), kit.P(x - nx, z - nz, d1), kit.P(x - nx, z - nz, d0)]
    f = [[4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4] for i in range(n - 1) for j in range(4)]
    kit.add(mat, v, f + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])


# ---- finestrone ----------------------------------------------------------------------------------------------------------------------------
def finestrone(D):
    prof = [(0, -0.45), (0, 0.040), (0.10, 0.062), (0.30, 0.066), (0.34, 0.052), (0.62, 0.052), (0.68, 0.078), (0.86, 0.086), (0.92, 0.066), (1.0, 0.060), (1.0, -0.03)]
    anello(AZ, dentro_finestra(), fuori_finestra(), prof)
    for s in LAT:                                           # le tavolette alle orecchie
        for z in (5.862, 7.782):
            x0, x1 = sorted((FIN + s * 0.675, FIN + s * 0.826))
            box(AZ, x0, x1, z - 0.017, z + 0.017, -0.02, 0.094)
    posa(GC, D["chiave"], FIN + 0.015, 0.0, 0.03, 1.0)
    # telaio di ferro e vetri: cerchio con la stella, raggi sopra e sotto
    c, zc, r, d = FIN, 6.77, 0.530, -0.155
    k = dentro_finestra(-0.01)
    prisma(V1, [(x, z) for x, z in k], d - 0.05, d - 0.02)
    anello(TL, dentro_finestra(0.045), dentro_finestra(-0.004), [(0, d - 0.03), (0, d + 0.022), (1, d + 0.022), (1, d - 0.03)])
    giro = [(c + r * math.cos(2 * math.pi * i / 28), zc + r * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    dentro = [(c + (x - c) * 0.915, zc + (z - zc) * 0.915) for x, z in giro]
    anello(TL, dentro, giro, [(0, d - 0.02), (0, d + 0.026), (1, d + 0.026), (1, d - 0.02)])
    punte = [(c + x, zc + z) for x, z in ((0.0, 0.485), (-0.462, 0.215), (-0.462, -0.215), (0.0, -0.485), (0.462, -0.215), (0.462, 0.215))]
    gole = [(c + x, zc + z) for x, z in ((0.125, 0.205), (-0.125, 0.205), (-0.250, 0.0), (-0.125, -0.205), (0.125, -0.205), (0.250, 0.0))]
    for i in range(6):
        p, a, b = punte[i], gole[i], gole[(i + 1) % 6]
        prisma(V2, [(c, zc), a, p, b], d - 0.03, d - 0.008)
        for u, w in (((c, zc), a), (a, p), (p, b)):
            stecca(u, w, 0.013, d + 0.016)
    for s, z0 in ((1, 7.60), (-1, 6.07)):                   # i raggi, dal cerchio all'orlo del vano
        for g, e in ((-36, -43), (-18, -19), (0, 0), (18, 19), (36, 43)):
            g, e = math.radians(s * 90 + g), math.radians(s * 90 + e)
            a = (c + (r - 0.01) * math.cos(g), zc + (r - 0.01) * math.sin(g))
            t = next(k / 50 for k in range(200) if ((k / 50 * math.cos(e) / 0.495) ** 2 + (max(0.0, s * (zc + k / 50 * math.sin(e) - z0)) / 0.425) ** 2) > 1)
            stecca(a, (c + (t - 0.01) * math.cos(e), zc + (t - 0.01) * math.sin(e)), 0.012, d + 0.014)


def stecca(a, b, w, d):
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, nz = -math.sin(t) * w, math.cos(t) * w
    prisma(TL, [(a[0] + nx, a[1] + nz), (a[0] - nx, a[1] - nz), (b[0] - nx, b[1] - nz), (b[0] + nx, b[1] + nz)], d - 0.05, d)


# ---- porte -----------------------------------------------------------------------------------------------------------------------------------
def porta(s):
    c, a, h = s * PORTA, 0.535, 2.340
    gir = lambda w, z: [(c - w, 0.18), (c - w, z), (c + w, z), (c + w, 0.18)]
    prof = [(0, -0.30), (0, 0.020), (0.16, 0.026), (0.18, 0.044), (0.50, 0.044), (0.53, 0.058), (0.80, 0.058), (0.83, 0.078), (0.97, 0.082), (1, 0.070), (1, -0.03)]
    gcr.aperto(AZ, gir(a, h), gir(0.808, 2.585), prof)
    for e in LAT:                                           # zoccoletti e soglia
        x0, x1 = sorted((c + e * a, c + e * 0.835))
        box(AB, x0 - 0.004, x1 + 0.004, -0.40, 0.205, -0.30, 0.105)
    box(SO, c - a - 0.01, c + a + 0.01, -0.40, 0.095, -0.35, 0.050)
    box(AB, c - 0.60, c + 0.60, -0.40, 0.005, -0.10, 0.125)
    prisma(OC, rett(c - 0.80, c + 0.80, 2.56, 2.90), -0.02, 0.030)
    # cornicetta di sotto e i due spioventi
    corsa(AZ, [(c - 0.80, -0.02), (c - 0.80, 0.03), (c + 0.80, 0.03), (c + 0.80, -0.02)], [(0.0, 2.862), (0.020, 2.868), (0.050, 2.895), (0.085, 2.925), (0.105, 2.930), (0.110, 2.985), (0.130, 2.995), (0.155, 3.030), (0.170, 3.036), (0.170, 3.060), (0.0, 3.066)], -0.045)
    spioventi(c)
    # battenti lisci, quasi neri
    P = -0.17
    for e in LAT:
        x0, x1 = sorted((c + e * 0.004, c + e * (a + 0.01)))
        box(PO, x0, x1, 0.09, h + 0.01, P - 0.05, P + (0.004 if e > 0 else 0.0))
        for z0, z1, o in ((0.095, 0.150, 0.022), (0.150, 0.315, 0.012), (0.335, 0.440, 0.010)):
            box(PO, x0 + 0.004, x1 - 0.006, z0, z1, P - 0.01, P + o)
    box(BU, c - 0.006, c + 0.006, 0.09, h, P - 0.02, P + 0.0015)


SPIO = [(0.0, -0.02), (0.010, 0.165), (0.050, 0.172), (0.060, 0.200), (0.105, 0.208), (0.120, 0.235), (0.170, 0.275), (0.185, 0.300), (0.235, 0.325), (0.245, 0.345), (0.305, 0.345), (0.318, 0.0), (0.318, -0.02)]


def spioventi(c):
    """le due falde del timpano: ogni filo della modanatura è tagliato in piano sopra la cornicetta. SPIO = (sopra il campo in verticale, sporgenza)."""
    zb, zt, p = 3.062, 3.480, 0.655
    n = len(SPIO)
    for s in LAT:
        v = []
        for h, d in SPIO:
            v += [kit.P(c + s * (zt + h - zb) / p, zb, d), kit.P(c, zt + h, d)]
        f = [[2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)] for i in range(n)] + [[2 * i for i in range(n)]]
        kit.add(AZ, v, f)


# ---- intorno ---------------------------------------------------------------------------------------------------------------------------------
def pluviale():
    x, d = -4.035, 0.085
    lathe(PL, x + 0.02, d + 0.05, 7.52, [(0.0, 0.062), (0.03, 0.068), (0.19, 0.155), (0.23, 0.166), (0.27, 0.168), (0.285, 0.168), (0.285, 0.148), (0.22, 0.140)], seg=14)
    tube(PL, (x, 0.36, d), (x, 7.56, d), 0.058, 0.058, 10)
    q = [(x, 0.40, d), (x - 0.02, 0.25, d + 0.03), (x - 0.12, 0.13, d + 0.15), (x - 0.24, 0.08, d + 0.45), (-4.36, 0.02, 2.0), (-4.40, -0.01, 3.0)]
    for a, b in zip(q, q[1:]):
        tube(PL, a, b, 0.058, 0.058, 10)
    for z in (1.9, 3.7, 5.5, 7.1):
        lathe(PL, x, d, z, [(0.0, 0.058), (0.0, 0.066), (0.05, 0.066), (0.05, 0.058)], seg=10)
    # telecamera sulla lesena, gancio e filo a destra
    box(LT, -3.415, -3.335, 2.69, 2.76, SL - 0.01, SL + 0.030)
    tube(GH, (-3.375, 2.725, SL + 0.02), (-3.375, 2.700, SL + 0.075), 0.024, 0.024, 8)
    tube(GH, (4.27, 2.05, -0.01), (4.27, 2.05, 0.09), 0.022, 0.012, 6)
    q = [(4.26, 2.38, 0.012), (4.32, 2.25, 0.014), (4.315, 2.10, 0.02), (4.27, 2.05, 0.07)]
    for a, b in zip(q, q[1:]):
        tube(LT, a, b, 0.007, 0.007, 4)


def cortile():
    a, b, e = CORTILE
    with parete(a, b) as W:
        # visto dalla strada: x va dalla facciata (0) allo spigolo (W)
        zt = lambda x: 2.75 + 0.075 * x
        p0 = 1.56                                           # da qui il muro si ingrossa a pilastro
        porta_ = rett(0.90, 1.54, 0.16, 1.90)
        solido(MB, [(0.0, -0.6), (W, -0.6), (W, zt(W) - 0.02), (0.0, zt(0.0))], [(porta_, -0.14)], -0.24, 0.0)
        box(GH, 0.91, 1.53, 0.16, 1.89, -0.16, -0.085)
        tube(GH, (1.00, 1.07, -0.09), (1.00, 1.07, -0.035), 0.022, 0.030, 8)
        box(MB, p0, W + 0.005, -0.6, 2.99, -0.30, 0.030)
        v = [kit.P(x, z, d) for x in (-0.05, p0 - 0.02) for z, d in ((zt(x) - 0.01, -0.28), (zt(x) - 0.01, 0.050), (zt(x) + 0.055, 0.050), (zt(x) + 0.075, -0.28))]
        kit.add(CO, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)])
        box(CO, p0 - 0.03, W + 0.05, 2.99, 3.065, -0.34, 0.075)
        # citofono, cassetta della posta, telecamera, fori
        box(FE, 0.585, 0.705, 1.12, 1.24, 0.0, 0.028)
        for i in range(3):
            box(GH, 0.600 + 0.030 * i, 0.620 + 0.030 * i, 1.150, 1.170, 0.02, 0.031)
        box(GH, 1.60, 1.84, 1.18, 1.52, 0.03, 0.115)
        box(FE, 1.62, 1.82, 1.445, 1.465, 0.10, 0.118)
        box(FE, 1.22, 1.32, 2.35, 2.45, 0.0, 0.045)
        tube(LT, (1.28, 2.405, 0.035), (1.09, 2.375, 0.10), 0.028, 0.028, 8)
        gcr.disco(BU, 0.085, 0.42, 0.045, -0.02, 0.003, 10)
    with parete(b, e) as W:
        xg0, xg1 = 1.18, 3.42                               # la grata: muretto basso coi ferri sopra
        solido(WH, [(0.0, -0.6), (W, -0.6), (W, 1.48), (xg0, 1.48), (xg0, 2.90), (0.0, 2.98)], [], -0.26, 0.0)
        box(CO, -0.03, xg0 + 0.02, 2.90, 2.96, -0.28, 0.04)
        for i in range(17):
            x = xg0 + 0.07 + (xg1 - xg0 - 0.10) * i / 16
            tube(FE, (x, 1.47, -0.12), (x, 2.74 + 0.02 * (i % 2), -0.12), 0.009, 0.009, 5)
            tube(FE, (x, 2.74 + 0.02 * (i % 2), -0.12), (x, 2.85 + 0.02 * (i % 2), -0.12), 0.014, 0.002, 4)
        for z in (1.62, 2.62):
            box(FE, xg0 + 0.02, xg1 + 0.02, z - 0.012, z + 0.012, -0.135, -0.105)
        box(WH, xg1, W + 0.02, 1.40, 2.90, -0.26, 0.0)
        box(CA, 0.42, 0.98, 0.42, 0.95, -0.02, 0.020)       # sportello marrone
        tube(LT, (xg1 + 0.11, -0.3, 0.05), (xg1 + 0.11, 2.95, 0.05), 0.042, 0.042, 9)
    # pavimento del cortile, dietro il muro
    lastra(CE, [(X1, -2.85), (9.0, -2.85), (8.95, 1.80), (5.0, 1.80), (4.42, 0.0), (X1, 0.0)], -0.30, 0.02)


def suolo():
    """lastre chiare davanti alla facciata, poi il battuto di cemento e un pezzo di basole vecchie fino alla strada del gioco."""
    fine = lambda d: 4.38 + 0.328 * max(0.0, min(d, 2.04))

    def tavola(mat, xs, ds, dz=0.0):
        v = [kit.P(x if x < 90 else fine(e), zpav(min(x, fine(e)), e) + dz, e) for x in xs for e in (ds(min(x, 4.9)) if callable(ds) else ds)]
        m = len(v) // len(xs)
        kit.add(mat, v, [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(len(xs) - 1) for k in range(m - 1)])
    tavola(PV, (-4.56, -3.0, -1.0, 1.0, 3.0, 99), (-0.06, 1.0, 2.07))
    riga = lambda x: 2.07
    tavola(CE, (0.95, 2.0, 3.0, 4.0, 99), lambda x: (riga(x), 2.6, orlo(x)))
    tavola(CE, (-4.60, -3.0, -1.5, 0.0, 0.95), lambda x: (riga(x), 2.55 + 0.10 * math.sin(3 * x)))
    tavola(BA, (-4.60, -3.0, -1.5, 0.0, 0.95), lambda x: (2.55 + 0.10 * math.sin(3 * x), 3.0, orlo(x)))
    lastra(CE, [(-4.56, -0.06), (fine(0.0), -0.06), (fine(2.04), 2.04), (4.95, orlo(4.95) - 0.02), (-4.60, orlo(-4.6) - 0.02)], -0.75, -0.30)


AIUOLE = ([(-4.50, 2.02), (-2.90, 2.02), (-2.90, 2.66), (-4.60, 2.86)], [(-0.95, 1.72), (0.97, 1.72), (0.99, 2.34), (-0.94, 2.40)], [(2.98, 1.62), (4.86, 1.55), (5.02, 1.98), (2.88, 2.24)])


def aiuole():
    for k, p in enumerate(AIUOLE):
        cx, cd = sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4
        g = p[::-1]
        dentro = [tuple(np.array(q) + (np.sign(cx - q[0]) * 0.115, np.sign(cd - q[1]) * 0.105)) for q in g]
        v = [kit.P(x, z, d) for giro, zz in ((g, (-0.45, 0.232)), (dentro, (0.232, 0.10))) for z in zz for x, d in giro]
        f = []
        for i in range(4):
            j = (i + 1) % 4
            f += [[i, j, 4 + j, 4 + i], [4 + i, 4 + j, 8 + j, 8 + i], [8 + i, 8 + j, 12 + j, 12 + i]]
        kit.add(MB, v, f)
        lastra(TE, dentro[::-1], 0.05, 0.165)
    # le zampe bianche agli angoli verso la strada
    for x0, x1, d0, d1, z in ((-3.45, -2.87, 2.05, 2.72, 0.080), (-1.00, -0.58, 1.95, 2.44, 0.062), (0.62, 1.03, 1.95, 2.385, 0.062), (2.83, 3.45, 1.75, 2.275, 0.070)):
        v = [kit.P(x, h, d) for h, o in ((-0.45, 0.0), (z - 0.03, 0.0), (z, 0.022)) for x, d in ((x0 + o, d0 + o), (x1 - o, d0 + o), (x1 - o, d1 - o), (x0 + o, d1 - o))]
        kit.add(ZA, v, [[3, 2, 1, 0], [8, 9, 10, 11]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(2) for i in range(4)])
    f, z = figure, 0.165
    # in mezzo: due aloe ai capi e la pianta grassa a foglie larghe
    f.aloe(VE, -0.62, z, 2.03, 0.31, 1)
    f.aloe(VE, 0.72, z, 1.99, 0.29, 2)
    f.crassula(VE, LE, 0.14, z, 2.02, 0.44, 0.40, 3, 8, 9, 0.130)
    f.crassula(VF, LE, -0.24, z, 1.95, 0.12, 0.22, 4, 5, 8, 0.055)
    f.crassula(VG, LE, -0.05, z - 0.03, 2.18, 0.32, 0.08, 5, 7, 7, 0.095)
    # a sinistra: cespo grigio contro la casa, pale di fico d'India, aloe grande sul capo
    f.crassula(VG, LE, -4.16, z, 2.42, 0.36, 0.50, 6, 13, 11, 0.115)
    f.crassula(VG, LE, -3.72, z, 2.36, 0.30, 0.26, 7, 9, 9, 0.100)
    c = random.Random(3)
    for i in range(7):
        a = c.uniform(0, 6.28)
        f.foglia(VE, (-3.55 + 0.12 * math.cos(a), z + 0.05 * (i % 3), 2.40 + 0.08 * math.sin(a)), (0.5 * math.cos(a), 1.0, 0.5 * math.sin(a)), 0.18, 0.13, 0.04)
    f.aloe(VE, -3.17, z, 2.35, 0.42, 8, 18)
    # a destra: il bosso tondo davanti alla porta, l'alberello grasso, il cespo del capo e i tappezzanti
    f.cespuglio(VB, 4.46, z + 0.17, 1.80, 0.27, 0.23, 0.17, 9)
    f.crassula(VE, LE, 4.78, z, 1.84, 0.17, 0.78, 10, 6, 12, 0.110)
    f.crassula(VE, LE, 3.32, z, 1.92, 0.27, 0.42, 11, 9, 10, 0.095)
    f.crassula(VG, LE, 3.80, z - 0.03, 1.90, 0.42, 0.12, 12, 10, 8, 0.080)
    f.crassula(VG, LE, 3.16, z - 0.03, 2.04, 0.16, 0.11, 13, 6, 7, 0.080)


def arredi():
    # i dissuasori: due cupole gialle col foro in cima e uno di pietra, portati sul bordo della strada del gioco
    for x, d, m, r, h in ((-3.71, 3.18, GI, 0.27, 0.70), (3.23, 3.62, GI, 0.27, 0.70), (4.28, 3.72, PP, 0.24, 0.56)):
        z = zpav(x, d) - 0.03
        lathe(m, x, d, z, [(0.0, r)] + [(h * (0.45 + 0.55 * math.sin(a)), r * (1.0 - 0.02 * (a < 0.01)) * math.cos(a) + 0.001) for a in (0.0, 0.35, 0.70, 1.0, 1.25, 1.42)] + [(h, 0.022)], seg=16)
        lathe(BU, x, d, z + h - 0.012, [(0.0, 0.026), (0.013, 0.024), (0.014, 0.0)], seg=8)
    # cartello marrone dell'oratorio
    x, d = 4.78, 2.44
    b = zpav(4.7, d)
    tube(FE, (x, b - 0.2, d), (x, 3.22, d), 0.030, 0.030, 8)
    w, z0, z1 = 0.265, 2.44, 3.12
    box(LT, x - w, x + w, z0, z1, d + 0.030, d + 0.044)
    box(CA, x - w + 0.012, x + w - 0.012, z0 + 0.012, z1 - 0.012, d + 0.036, d + 0.047)
    box(LT, x - 0.105, x + 0.105, 2.83, 3.06, d + 0.04, d + 0.050)
    prisma(CA, [(x - 0.010, 2.85), (x + 0.075, 2.85), (x + 0.075, 2.935), (x + 0.033, 2.985), (x - 0.010, 2.935)], d + 0.04, d + 0.052)
    prisma(CA, [(x - 0.075, 2.85), (x - 0.010, 2.85), (x - 0.010, 3.02), (x - 0.042, 3.045), (x - 0.075, 3.02)], d + 0.04, d + 0.052)
    box(LT, x + 0.026, x + 0.040, 2.87, 2.94, d + 0.04, d + 0.054)
    box(LT, x + 0.014, x + 0.052, 2.91, 2.922, d + 0.04, d + 0.054)
    for testo, m, z, h in (("ORATORIO", 0.120, 2.775, 0.046), ("CONFRATERNALE", 0.205, 2.705, 0.046), ("DELL'IMMACOLATA CONCEZIONE", 0.232, 2.635, 0.034), ("(1767-1768)", 0.100, 2.565, 0.036)):
        gcr.scritta(testo, x - m, x + m, z - h / 2, z + h / 2, d + 0.0485, 0.0065 if h > 0.04 else 0.0045, LT)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        lastra(OC, [(X0, FONDO), (X1, FONDO), (X1, 0.0), (X0, 0.0)], -0.9, 9.6)
        prisma(OC, [(-1.7, 9.5), (2.05, 9.5), (1.7, 10.9), (0.9, 11.6), (-0.5, 11.6), (-1.35, 10.9)], -0.42, -0.05)
        for a, b in (LS, LD):
            box(AZ, a - 0.10, b + 0.13, -0.9, 0.84, -0.1, 0.23)
            box(AZ, a, b, 0.8, 8.9, -0.1, SL)
        box(AC, LS[0] - 0.45, LD[1] + 0.45, 9.0, 9.7, -0.7, 0.50)
        for s in LAT:
            box(AZ, s * PORTA - 1.05, s * PORTA + 1.05, 2.90, 3.30, -0.05, 0.25)
        box(OC, -4.56, X0, -0.9, 8.3, -0.45, 0.14)
        a, b, e = CORTILE
        lastra(MB, [a, b, (b[0] - 0.05, b[1] - 0.28), (a[0] + 0.24, a[1] - 0.1)][::-1], -0.6, 2.95)
        lastra(WH, [(b[0] - 0.05, b[1]), e, (e[0], e[1] - 0.26), (b[0] - 0.05, b[1] - 0.26)][::-1], -0.6, 2.85)
        lastra(CE, [(X1, -2.85), (9.0, -2.85), (8.95, 1.80), (5.0, 1.80), (4.42, 0.0), (X1, 0.0)], -0.30, 0.02)
        for p in AIUOLE:
            lastra(MB, p[::-1], -0.45, 0.232)
        for x, d, r, h in ((-3.71, 3.18, 0.25, 0.60), (3.23, 3.62, 0.25, 0.60), (4.28, 3.72, 0.22, 0.48)):
            lathe(GI, x, d, zpav(x, d) - 0.1, [(0.0, r), (h * 0.6 + 0.1, r), (h + 0.1, r * 0.55)], seg=8)
        box(FE, 4.74, 4.82, -0.3, 3.1, 2.40, 2.48)
        xs = [-4.60, -2.5, 0.0, 2.5, 4.38]
        for i, (p, q) in enumerate(zip(xs, xs[1:])):
            v = [kit.P(x + (0.65 if x > 4 and d > 1 else 0.0), z, d) for x in (p, q) for d, z in ((-0.05, -0.8), (-0.05, PIANO), (2.0, PIANO), (orlo(x), zpav(x, orlo(x))), (orlo(x), -0.8))]
            kit.add(CE, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5] for k in range(5)])
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------------
def soffio(rng, n, sx, sy):
    """rumore sfumato che si ripete senza giunte, largo sx per sy quadretti; scarto uno."""
    f = np.fft.fftfreq(n)
    g = np.exp(-2 * (np.pi * sx * f[None, :]) ** 2 - 2 * (np.pi * sy * f[:, None]) ** 2)
    m = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * g))
    return (m - m.mean()) / m.std()


def scrostata(nome, seme, forza, tinte, n=128, lungo=1.0):
    """tinta a calce mangiata a scaglie: tinte = [(colore, parte coperta, quanto copre)]. lungo > 1 = scaglie allungate in orizzontale, come lungo una cornice."""
    rng = np.random.default_rng(seme)
    k = n / 256
    t = np.array(kit.COLORS[nome]) * (1 + forza * soffio(rng, n, 20 * k, 20 * k) + forza * 0.6 * soffio(rng, n, 5 * k, 5 * k) + rng.uniform(-0.025, 0.025, (n, n)))[..., None]
    for tinta, parte, q in tinte:
        m = 0.62 * soffio(rng, n, 8 * k * lungo, 4.5 * k) + 0.62 * soffio(rng, n, 3.2 * k * lungo, 2.0 * k) + 0.35 * soffio(rng, n, 1.5 * k * lungo, 1.1 * k)
        m = np.clip(0.5 + 2.2 * (m - np.quantile(m, 1 - parte)), 0, 1)[..., None] * q
        t = t * (1 - m) + np.array(tinta) * (1 + rng.uniform(-0.05, 0.05, (n, n)))[..., None] * m
    return salva(nome, np.clip(t, 0, 1), FILE)


def velata(nome, seme, forza, tinte, quanto, n=256):
    """tinta a calce consumata a puntini: zone larghe e sfumate, dove affiora un colore più chiaro o più scuro a granelli."""
    rng = np.random.default_rng(seme)
    t = np.array(kit.COLORS[nome]) * (1 + forza * morbida(rng, n, 4) + forza * 0.6 * nuvole(rng, n, 16) + rng.uniform(-0.020, 0.020, (n, n)))[..., None]
    for tinta, q in zip(tinte, quanto):
        zona = np.clip(0.42 + 0.34 * soffio(rng, n, 26, 26) + 0.20 * soffio(rng, n, 9, 9), 0.04, 1)
        grani = np.clip(0.30 + 0.34 * soffio(rng, n, 3.0, 2.2) + 0.30 * soffio(rng, n, 1.2, 1.0) + rng.uniform(-0.15, 0.15, (n, n)), 0, 1)
        m = (zona * grani)[..., None] * q
        t = t * (1 - m) + np.array(tinta) * m
    return salva(nome, np.clip(t, 0, 1), FILE)


def ritocchi(ob):
    """la voluta di sinistra del capitello di destra è rimasta azzurra; il cornicione è scrostato sopra le lesene, ogni fascia fino a un punto suo."""
    me = ob.data
    nomi = [m.name for m in me.materials]
    gc, az, ac, gb = (nomi.index(m) if m in nomi else -1 for m in (GC, AZ, AC, GB))
    if gb < 0:
        me.materials.append(bpy.data.materials.get(GB) or bpy.data.materials.new(GB))
        gb = len(me.materials) - 1
    n = [0, 0]
    for p in me.polygons:
        if p.material_index == gc and 3.0 < p.center.x < 3.56 and p.center.z + GIU > 8.03:
            p.material_index = az
            n[0] += 1
        elif p.material_index == ac:
            v = [me.vertices[i].co for i in p.vertices]
            x = (min(q.x for q in v) + max(q.x for q in v)) / 2
            z = sorted(q.z for q in v)
            c = random.Random(f"{z[0]:.2f} {z[-1]:.2f}")
            for a, b in SCROSTO:
                if a + c.uniform(-0.22, 0.30) < x < b + c.uniform(-0.55, 0.45):
                    p.material_index = gb
                    n[1] += 1
                    break
    return n


FERMI = (OC, FI, AZ, AC, AB, GB, IN, CP, TF, MB, CO, WH, PV, CE, BA, PO, V1, V2, TL, PL, ZA, GI, VB, VE, VG, CA)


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
    for f, a in ((muri, ()), (lesene, ()), (trabeazione, ()), (capitelli, (D,)), (fastigio, (D,)), (finestrone, (D,)), (porta, (-1,)), (porta, (1,)), (pluviale, ()), (cortile, ()), (suolo, ()), (aiuole, ()), (arredi, ()), (masse, ())):
        f(*a)
        conta(f.__name__)
    ob = kit.build(ID)
    print("ritocchi:", ritocchi(ob))
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join((LT, BU, LE))
    if not bozza:
        punti = [(x, -5 - d, z) for x, d, z in ((0, 7, 1.8), (-2, 1.0, 1.8), (2, 1.0, 1.8), (0, 1.3, 1.8), (-6, 5, 1.8), (6.4, 4, 1.8), (0, 12, 1.8), (8, 3.5, 1.8), (-7, 4, 1.8), (9, 8, 1.8), (-3.6, 1.2, 1.6), (3.7, 1.2, 1.6), (6.5, 0, 1.8), (6.5, -2, 1.8),
                                                 (0, 9, 9), (6, 8, 14), (-7, 6, 13), (0, 4, 12), (14, 10, 22), (13, -20, 20), (0, 16, 24), (-14, 5, 24), (-14, -24, 24), (0, -32, 20), (3, 2.5, 11), (-3, 2.5, 11), (0, -6, 14), (6, -8, 12), (0, 4, 0.6), (-4, 4.5, 0.6), (4.5, 4.5, 0.6))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=punti, suolo=-0.5))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1767, {
        PO: r(0.12, 0.004), TL: r(0.12, 0.01), GH: r(0.10, 0.0), FE: r(0.12, 0.01), BU: r(0.05, 0.0), LT: r(0.03, 0.0), V1: r(0.10, 0.0), V2: r(0.10, 0.0), CA: r(0.05, 0.0), PL: r(0.09, 0.006), GI: r(0.05, 0.012), PP: r(0.16, 0.05), ZA: r(0.05, 0.004), TE: r(0.25, 0.04),
        VE: r(0.20, 0.01), VG: r(0.16, 0.01), VF: r(0.20, 0.02), VB: r(0.40, 0.03), LE: r(0.15, 0.01), SO: r(0.10, 0.02), CR: r(0.14, 0.04), PV: ("conci", 128, 5, 3, 0.05, 0.86, 0.03), BA: ("conci", 128, 5, 4, 0.11, 0.78, 0.07)})
    for m, s, v in ((FI, 71, 0.045), (TF, 72, 0.05), (MB, 73, 0.022), (WH, 74, 0.035), (IN, 75, 0.05), (CE, 76, 0.07)):
        img[m] = intonaco(m, s, v)
    chiaro, crema, bruno, ruggine = (0.705, 0.775, 0.860), (0.960, 0.850, 0.690), (0.545, 0.440, 0.345), (0.430, 0.225, 0.190)
    img[OC] = velata(OC, 81, 0.022, (crema, (0.840, 0.610, 0.360)), (0.80, 0.45))
    img[AZ] = velata(AZ, 82, 0.022, (chiaro, (0.400, 0.510, 0.680)), (0.85, 0.45))
    img[AC] = scrostata(AC, 83, 0.030, ((chiaro, 0.30, 0.55), ((0.710, 0.665, 0.610), 0.26, 0.85), (bruno, 0.17, 0.90)), 256, 2.0)
    img[AB] = scrostata(AB, 84, 0.030, ((chiaro, 0.25, 0.35), (ruggine, 0.13, 0.75)), 256)
    img[GB] = scrostata(GB, 85, 0.050, (((0.745, 0.690, 0.620), 0.40, 0.85), ((0.700, 0.500, 0.310), 0.18, 0.60), ((0.420, 0.315, 0.240), 0.22, 0.75), (kit.COLORS[AZ], 0.12, 0.70)), 256, 2.0)
    img[GC] = scrostata(GC, 86, 0.050, (((0.800, 0.775, 0.735), 0.35, 0.55), ((0.480, 0.390, 0.300), 0.14, 0.75)))
    img[CP] = scrostata(CP, 87, 0.080, (((0.700, 0.600, 0.480), 0.28, 0.70), ((0.350, 0.275, 0.215), 0.24, 0.70)))
    img[CO] = scrostata(CO, 88, 0.080, (((0.600, 0.560, 0.490), 0.28, 0.60), ((0.250, 0.220, 0.190), 0.26, 0.70)))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
