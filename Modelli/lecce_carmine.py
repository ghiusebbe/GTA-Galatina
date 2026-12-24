"""
Chiesa del Carmine a Lecce, piazzetta Tancredi: facciata a due ordini di lesene scanalate con le nicchie dei santi carmelitani, il portale con la
Madonna nel tondo e i due angeli, il finestrone con la conchiglia, il coronamento con gli obelischi; dietro, la navata ovale, la cupola a scaglie
di maiolica bianche e verdi e il campanile.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_carmine.blend --python Modelli/lecce_carmine.py [-- bozza]
    blender -b Modelli/lecce_carmine.blend --python Tools/blender_landmark.py -- esporta

Misure: sette foto con le macchine ricostruite, pianta del DBT e ortofoto di due anni (Tools/sorgenti/lecce_carmine/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo a destra di chi guarda), d verso chi guarda (0 = filo delle lesene esterne).
Per la facciata z parte dalla terrazza, che sta 64 cm sopra la strada (quota()); per cupola, campanile e corpi dietro z parte dalla strada.
L'origine del modello è sull'asse, 5 m dietro la facciata.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import soleto_assunta as soleto  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from lecce_santirene import conca, foglia_acanto, scanalata  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, anello, arco, chiocciola, corsa, curva, lastra, leggera, nastro, posa, sagoma, scolpisci, scosta, solido, su_faccia, viso, volto  # noqa: E402
from soleto_assunta import arco_vano, faccia  # noqa: E402

TZ = 0.64                                                  # quota della terrazza davanti alla chiesa
_alzo, _fondo = [0.0], [0.0]
kit.P = lambda x, z, d: _P(x, z + _alzo[0], d + _fondo[0])


@contextmanager
def quota(z):
    """i pezzi disegnati qui dentro hanno lo zero a questa quota."""
    prima, _alzo[0] = _alzo[0], z
    yield
    _alzo[0] = prima


@contextmanager
def arretra(d):
    """i pezzi disegnati qui dentro stanno d metri piu' avanti (o indietro, se d e' negativo)."""
    prima, _fondo[0] = _fondo[0], d
    yield
    _fondo[0] = prima


ID = "lecce_carmine"
N, FILE = "lca_", "lecce_ca_"
MU, LE, LI, SO, CO, CF, SC, SF, ZO, SP, NI, OM, PO, VT, FE, GR, LA, LK, TE, CM, CC, CS, MB, MV, OB, FO, MC, MS = (N + n for n in (
    "muro", "lesene", "listelli", "solchi", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "zoccolo", "sporco", "nicchia", "ombra", "porta", "vetro", "ferro", "gradini", "fianchi", "fianchi_scuri", "chianche",
    "campanile", "campanile_cornici", "campanile_scolpito", "maiolica", "maiolica_verde", "obelischi", "foglie", "maiolica_crema", "maiolica_scura"))
PIETRA, CHIARA, MIELE = (0.775, 0.70, 0.565), (0.795, 0.725, 0.595), (0.79, 0.70, 0.535)
kit.COLORS.update({
    MU: PIETRA, LE: CHIARA, LI: CHIARA, SO: (0.665, 0.595, 0.47), CO: (0.755, 0.685, 0.555), CF: (0.755, 0.685, 0.555), SC: (0.745, 0.675, 0.55), SF: (0.765, 0.695, 0.565), ZO: (0.70, 0.615, 0.475), SP: (0.47, 0.44, 0.38),
    NI: (0.66, 0.60, 0.48), OM: (0.43, 0.375, 0.28), PO: (0.072, 0.072, 0.075), VT: (0.155, 0.17, 0.195), FE: (0.13, 0.135, 0.14), GR: (0.74, 0.70, 0.62), LA: (0.76, 0.675, 0.52), LK: (0.63, 0.575, 0.48), TE: (0.66, 0.64, 0.585),
    CM: MIELE, CC: (0.775, 0.69, 0.53), CS: (0.785, 0.70, 0.545), MB: (0.85, 0.80, 0.66), MV: (0.265, 0.375, 0.215), OB: (0.66, 0.625, 0.545), FO: (0.24, 0.33, 0.15), MC: (0.80, 0.70, 0.52), MS: (0.15, 0.235, 0.155)})
kit.TILE.update({MU: 4.0, LE: 4.0, LI: 3.0, SO: 3.0, CO: 2.0, CF: 2.0, SC: 1.6, SF: 1.6, ZO: 3.0, SP: 2.4, NI: 3.0, OM: 1.2, PO: 1.0, VT: 1.0, FE: 1.0, GR: 2.4, LA: 4.0, LK: 5.0, TE: 3.0, CM: 4.0, CC: 2.0, CS: 1.6, MB: 1.2, MV: 1.2, OB: 2.0, FO: 1.0, MC: 1.2, MS: 1.2})
A, B = (-10.0, -5.0), (10.0, -5.0)
LAT = (1, -1)

# mezza pianta dei due ordini: (x, d) dal centro in fuori. Lesena (a, b, d), poi la striscia arretrata accanto
W0, W1, W2 = 0.04, -0.04, -0.14                            # muro: in mezzo, campate interne, campate esterne
BASSE = ((2.50, 3.40, 0.28, 3.72, 0.14), (5.57, 6.46, 0.19, 6.79, 0.04), (8.71, 9.58, 0.0, 9.58, 0.0))
ALTE = ((2.58, 3.34, 0.14, 3.70, 0.02), (5.69, 6.48, 0.0, 6.83, -0.12))
M1 = [(2.50, W0), (2.50, 0.28), (3.40, 0.28), (3.40, 0.14), (3.72, 0.14), (3.72, W1), (5.57, W1), (5.57, 0.19), (6.46, 0.19), (6.46, 0.04), (6.79, 0.04), (6.79, W2), (8.71, W2), (8.71, 0.0), (9.58, 0.0), (9.58, -1.2)]
U0, U1 = -0.02, -0.14
M2 = [(2.58, U0), (2.58, 0.14), (3.34, 0.14), (3.34, 0.02), (3.70, 0.02), (3.70, U1), (5.69, U1), (5.69, 0.0), (6.48, 0.0), (6.48, -0.12), (6.83, -0.12), (6.83, -1.2)]
NB, NA = (7.70, 4.67), 4.67                                # assi delle nicchie, sotto e sopra


def due(m):
    """pianta intera da mezza."""
    return [(-x, d) for x, d in m[::-1]] + list(m)


def spec(s, pts):
    return [(s * x, z) for x, z in pts]


def tra(s, a, b):
    return sorted((s * a, s * b))


def curvo(pts, n=4):
    return curva(pts, n)


def giro(c, z, a, b, n, t0=0.0, t1=2 * math.pi, fine=False):
    m = n if fine else n
    return [(c + a * math.cos(t0 + (t1 - t0) * k / m), z + b * math.sin(t0 + (t1 - t0) * k / m)) for k in range(n + (1 if fine else 0))]


# ---- file di pezzetti lungo una pianta ----------------------------------------------------------------------------------------------------------------------
def fila(pl, o, passo, f, salta=0.16):
    """ripete f(x, largo) lungo la pianta pl spostata di o in fuori; f disegna col piano sulla faccia."""
    q = scosta(pl, o)
    for a, b in zip(q, q[1:]):
        lung = math.dist(a, b)
        if lung < salta:
            continue
        n = max(1, round(lung / passo))
        h, prima = su_faccia(a, b)
        for i in range(n):
            f(-h + 2 * h * (i + 0.5) / n, 2 * h / n)
        kit.frame[:] = prima


def dente(mat, z0, z1, sp, pieno=0.56):
    return lambda x, p: box(mat, x - p * pieno / 2, x + p * pieno / 2, z0, z1, -0.02, sp)


def fogliolina(mat, z0, z1, d0, d1, pieno=1.0, gonfio=0.02):
    """foglia che sale lungo una gola: larga in mezzo, punta che si stacca."""
    def f(x, p):
        w, h = p * pieno / 2, z1 - z0
        v = [(x - w * 0.88, z0, d0), (x + w * 0.88, z0, d0), (x + w, z0 + h * 0.66, d0 + (d1 - d0) * 0.45), (x, z1, d1), (x - w, z0 + h * 0.66, d0 + (d1 - d0) * 0.45), (x, z0 + h * 0.45, d0 + (d1 - d0) * 0.45 + gonfio), (x, z0 + h * 0.75, d0 + (d1 - d0) * 0.3 - 0.02)]
        kit.add(mat, [kit.P(*q) for q in v], [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [2, 1, 0, 4, 6], [2, 6, 3], [6, 4, 3]])
    return f


def perla(mat, z, r):
    def f(x, p):
        kit.add(mat, [kit.P(x - r, z, 0), kit.P(x, z - r, 0), kit.P(x + r, z, 0), kit.P(x, z + r, 0), kit.P(x, z, r)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    return f


def lungo(mat, linea, passo, w, h, d, alto, sfasa=0.5, giu=1, dove=None):
    """scagliette in fila lungo una linea del prospetto: larghe w, lunghe h, con la punta avanti (giu = verso)."""
    lun = [0.0]
    for a, b in zip(linea, linea[1:]):
        lun.append(lun[-1] + math.dist(a, b))
    n = max(1, round(lun[-1] / passo))
    for i in range(n):
        g = (i + sfasa) * lun[-1] / n
        k = min(max(0, next((j for j, q in enumerate(lun) if q >= g), len(lun) - 1) - 1), len(linea) - 2)
        u = (g - lun[k]) / (lun[k + 1] - lun[k])
        (xa, za), (xb, zb) = linea[k], linea[k + 1]
        ln = lun[k + 1] - lun[k]
        x, z, tx, tz = xa + (xb - xa) * u, za + (zb - za) * u, giu * (xb - xa) / ln, giu * (zb - za) / ln
        scaglia(mat, x, z, tx, tz, w, h, d, alto)


def scaglia(mat, x, z, tx, tz, w, h, d, alto):
    """scudetto a punta tonda disteso sul piano, con la cresta in mezzo; (tx, tz) = verso della punta."""
    b = [(-0.40, -0.48), (0.40, -0.48), (0.50, 0.05), (0.0, 0.52), (-0.50, 0.05)]
    q = lambda u, t, e: kit.P(x - tz * u * w + tx * t * h, z + tx * u * w + tz * t * h, d + e)
    kit.add(mat, [q(u, t, alto * 0.45) for u, t in b] + [q(u, t, -0.02) for u, t in b] + [q(0.0, 0.0, alto)],
            [[k, (k + 1) % 5, 10] for k in range(5)] + [[k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5] for k in range(5)])


def balla(mat, c, z, d, r, n=6):
    """pallina a pochi triangoli."""
    lathe(mat, c, d, z, [(-r * 0.92, r * 0.38), (-r * 0.35, r * 0.94), (r * 0.35, r * 0.94), (r * 0.92, r * 0.38)], seg=n)


# ---- sculture ----------------------------------------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    # i quattro carmelitani di sotto e le due sante di sopra, alti 1,72: si leggono le pose delle foto
    cappa = lambda k=1.0: [("t", (0.02, 1.02, 0.02), (0.02, 1.33, 0.01), 0.265 * k, 0.13)] + [("c", (0.02 + 0.265 * k * math.cos(t), 1.02, 0.02 + 0.20 * k * math.sin(t)), (0.02 + 0.265 * k * math.cos(t + 0.35), 1.015, 0.02 + 0.20 * k * math.sin(t + 0.35)), 0.030, 0.030) for t in (0.35 * j - 0.1 for j in range(10))]
    collo = [("c", (0.02 + 0.085 * math.cos(t), 1.375, 0.03 + 0.085 * math.sin(t)), (0.02 + 0.085 * math.cos(t + 0.7), 1.365, 0.03 + 0.085 * math.sin(t + 0.7)), 0.034, 0.034) for t in (0.7 * j for j in range(9))]
    frate, vecchio = viso(0.02, 1.535, 0.05, 0.120), viso(0.03, 1.525, 0.055, 0.122, 0.20)
    scap = [("b", (0.02, 0.62, 0.17), (0.085, 0.42, 0.045)), ("c", (-0.06, 1.02, 0.17), (-0.07, 0.22, 0.225), 0.022, 0.030), ("c", (0.10, 1.02, 0.17), (0.11, 0.22, 0.225), 0.022, 0.030)]
    lembo = lambda s: [("c", (s * 0.27, 1.05 - 0.04 * n, 0.05 - 0.07 * n), (s * (0.31 + 0.03 * n), 0.42 + 0.06 * n, 0.06 - 0.07 * n), 0.045, 0.055) for n in range(3)]
    falda = lambda m: [("c", (-0.22 * m, 0.98 - 0.13 * k, 0.12), (0.02 * m, 0.80 - 0.15 * k, 0.225), 0.030, 0.040) for k in range(5)] + [("c", (0.02 * m, 0.80 - 0.15 * k, 0.225), (0.20 * m, 0.80 - 0.13 * k, 0.12), 0.040, 0.026) for k in range(5)]
    fiori = [("c", (-0.30, 1.05, 0.17), (-0.33, 1.20, 0.16), 0.045, 0.030)] + [("u", (-0.34 + 0.075 * math.cos(a), 1.27 + 0.07 * math.sin(a), 0.16 + 0.03 * math.cos(3 * a)), (0.045, 0.045, 0.045)) for a in (k * 1.05 for k in range(6))]
    libro = [("b", (0.15, 1.06, 0.245), (0.105, 0.075, 0.028), 0.0)]
    for nome, pezzi in (
            ("frate1", _ritto(((-0.36, 1.13, 0.08), (0.32, 0.96, 0.06)), ((-0.37, 1.42, 0.14), (0.14, 0.92, 0.20)), frate, cappa() + collo + lembo(1), manto=1)),
            ("elia", _ritto(((-0.30, 0.98, 0.05), (0.30, 1.06, 0.09)), ((0.10, 0.86, 0.22), (0.02, 1.20, 0.24)), vecchio, lembo(-1) + collo[:5], manto=1)),
            ("eliseo", _ritto(((-0.34, 1.10, 0.06), (0.30, 0.98, 0.08)), ((-0.26, 1.32, 0.17), (0.12, 0.94, 0.22)), vecchio, lembo(-1) + [("u", (-0.26, 1.36, 0.18), (0.065, 0.05, 0.05))], manto=-1)),
            ("frate2", _ritto(((-0.31, 0.97, 0.05), (0.36, 1.03, 0.07)), ((-0.29, 1.02, 0.17), (0.17, 1.00, 0.23)), viso(0.05, 1.535, 0.05, 0.118), cappa(0.98) + collo + scap + fiori + [("b", (0.17, 1.045, 0.245), (0.10, 0.018, 0.07))], manto=-1)),
            ("santa1", _ritto(((-0.34, 1.02, 0.06), (0.30, 1.04, 0.08)), ((-0.33, 0.95, 0.15), (0.17, 1.14, 0.22)), viso(0.03, 1.55, 0.065, 0.112, capelli=0), lembo(-1) + falda(1) + [("b", (0.20, 1.17, 0.22), (0.085, 0.095, 0.035))] + velo(0.04), manto=1)),
            ("santa2", _ritto(((-0.30, 0.99, 0.06), (0.30, 1.00, 0.08)), ((0.02, 1.08, 0.23), (0.20, 1.02, 0.24)), viso(0.0, 1.55, 0.065, 0.112, capelli=0), lembo(1) + falda(-1) + [("u", (0.14, 1.10, 0.25), (0.075, 0.085, 0.05))] + velo(0.0), manto=-1))):
        D[nome] = scolpisci("lca_" + nome, pezzi, 0.0105, 3400, 2)
    # testina con le ali e testina coi capelli, per scudi e capitelli
    q = viso(0, 0.0, 0.05, 0.13)
    for l in (-1, 1):
        for ln, an, r in ((0.34, 0.75, 0.045), (0.37, 0.45, 0.047), (0.34, 0.15, 0.045), (0.27, -0.15, 0.040)):
            q.append(("c", (l * 0.09, -0.03, 0.0), (l * (0.09 + ln * math.cos(an)), 0.02 + ln * math.sin(an), 0.01), r * 0.8, r))
    D["alata"] = scolpisci("lca_alata", q, 0.0125, 760, 1)
    q = viso(0, 0.0, 0.05, 0.13) + [("u", (l * (0.125 + 0.012 * (k % 2)), 0.03 - 0.085 * k, 0.03), (0.050, 0.055, 0.065)) for l in (-1, 1) for k in range(4)] + [("c", (0, -0.24, 0.0), (0, -0.05, 0.03), 0.11, 0.06), ("u", (0, 0.15, 0.03), (0.11, 0.05, 0.09))]
    D["testa"] = scolpisci("lca_testa", q, 0.0115, 700, 1)
    # frutta: festone fra i capitelli con due grappoli appesi, grappolo che pende, mazzo
    rnd = random.Random(5)
    q = []
    for k in range(17):
        t = -1 + k / 8
        for r_ in range(2 if abs(t) < 0.85 else 1):
            z = -0.22 + 0.16 * t * t - 0.095 * r_ * (1 - 0.6 * abs(t))
            g = 0.058 + 0.010 * rnd.random()
            q.append(("u", (0.38 * t, z, 0.07 + 0.035 * (1 - t * t) - 0.015 * r_), (g, g, g)))
    q += [("c", (-0.40, -0.10, 0.03), (0.40, -0.10, 0.03), 0.03, 0.03), ("u", (0, -0.24, 0.0), (0.36, 0.13, 0.06))]
    for l in (-1, 1):
        q += [("u", (l * 0.46 + 0.07 * math.cos(a), -0.25 - 0.075 * j, 0.06 + 0.055 * math.sin(a)), (0.045, 0.048, 0.045)) for j, n in enumerate((3, 5, 4, 3)) for a in (2 * math.pi * i / n + j for i in range(n))]
        q += [("u", (l * 0.46, -0.52, 0.06), (0.04, 0.05, 0.04)), ("c", (l * 0.44, -0.16, 0.05), (l * 0.60, 0.0, 0.03), 0.035, 0.025), ("c", (l * 0.42, -0.14, 0.05), (l * 0.46, 0.06, 0.04), 0.045, 0.020), ("c", (l * 0.50, -0.14, 0.05), (l * 0.62, -0.22, 0.03), 0.030, 0.012)]
    D["festone"] = scolpisci("lca_festone", q, 0.0125, 1900, 1)
    q = [("u", (0, -0.02, 0.05), (0.075, 0.05, 0.05))] + [("u", (0.075 * k_ * math.cos(a), -0.08 - 0.07 * j, 0.05 + 0.06 * k_ * math.sin(a)), (0.046, 0.05, 0.046)) for j, (n, k_) in enumerate(((5, 1.0), (6, 1.1), (5, 0.9), (4, 0.6), (1, 0.0))) for a in (2 * math.pi * i / n + j for i in range(n))]
    D["grappolo"] = scolpisci("lca_grappolo", q, 0.0135, 420, 1)
    q = [("u", (0.34 * math.sqrt((k + 0.5) / 15) * math.cos(2.4 * k), 0.24 * math.sqrt((k + 0.5) / 15) * math.sin(2.4 * k), 0.07 - 0.05 * (k / 15)), (0.075 - 0.02 * (k / 15),) * 3) for k in range(15)] + [("u", (0, 0, 0), (0.33, 0.24, 0.05))]
    D["mazzo"] = scolpisci("lca_mazzo", q, 0.0155, 700, 1)
    q = [("u", (0, 0.12, 0.03), (0.075, 0.13, 0.075)), ("c", (0, 0.20, 0.03), (0.02, 0.32, 0.05), 0.055, 0.038), ("c", (0.02, 0.33, 0.06), (0.05, 0.315, 0.11), 0.026, 0.008), ("c", (-0.06, 0.16, 0.05), (-0.09, -0.06, 0.02), 0.045, 0.025), ("c", (0.06, 0.16, 0.05), (0.08, -0.04, 0.02), 0.045, 0.025)]
    D["uccello"] = scolpisci("lca_uccello", q, 0.0115, 380, 1)
    # testa di leone delle mensole e dei pilastrini
    q = [("u", (0, 0, 0.03), (0.13, 0.14, 0.09)), ("u", (0, -0.05, 0.10), (0.07, 0.055, 0.06)), ("u", (0, 0.045, 0.11), (0.03, 0.05, 0.03))] + [("c", (0.10 * math.cos(a), 0.10 * math.sin(a), 0.04), (0.19 * math.cos(a), 0.20 * math.sin(a), 0.01), 0.045, 0.030) for a in (2 * math.pi * k / 11 for k in range(11))]
    D["leone"] = scolpisci("lca_leone", q, 0.0125, 560, 1)
    # busto di donna alata delle volute (guarda a destra): origine sullo spigolo del muro, all'altezza del petto
    q = [("u", (0.75, 0.44, 0.0), (0.140, 0.165, 0.130)), ("u", (0.70, 0.52, 0.0), (0.165, 0.130, 0.150)), ("u", (0.885, 0.42, 0.0), (0.030, 0.040, 0.026)), ("u", (0.835, 0.325, 0.0), (0.055, 0.050, 0.060))]
    q += [("c", (0.64, 0.38, 0.0), (0.52, 0.20, 0.0), 0.095, 0.120), ("u", (0.50, 0.02, 0.0), (0.200, 0.230, 0.170)), ("u", (0.63, 0.02, 0.085), (0.095, 0.095, 0.085)), ("u", (0.63, 0.02, -0.085), (0.095, 0.095, 0.085)), ("c", (0.50, -0.06, 0.0), (0.54, -0.42, 0.0), 0.165, 0.150), ("c", (0.54, -0.42, 0.0), (0.66, -0.58, 0.0), 0.110, 0.045), ("c", (0.66, -0.58, 0.0), (0.76, -0.50, 0.0), 0.045, 0.028), ("c", (0.50, -0.40, 0.0), (0.30, -0.86, 0.0), 0.120, 0.085)]
    q += [("u", (0.62 - 0.045 * k, 0.50 - 0.050 * k, 0.085 * v), (0.075, 0.070, 0.060)) for k in range(5) for v in (-1, 0, 1)] + [("c", (0.60, 0.44, 0.10 * v), (0.44, 0.22, 0.12 * v), 0.055, 0.040) for v in (-1, 1)]
    q += [("u", (0.80, 0.44, 0.085 * v), (0.035, 0.020, 0.020)) for v in (-1, 1)] + [("c", (0.52, 0.10, 0.13 * v), (0.70, -0.16, 0.15 * v), 0.060, 0.045) for v in (-1, 1)]
    D["arpia"] = scolpisci("lca_arpia", q, 0.0145, 2000, 1)
    q = viso(0.0, 0.62, 0.06, 0.155, 0.22) + [("c", (0, 0.36, 0.0), (0, 0.50, 0.04), 0.09, 0.08), ("u", (0, 0.24, 0.0), (0.33, 0.16, 0.13)), ("u", (0, 0.05, 0.02), (0.30, 0.20, 0.13))] + [("c", (-0.26 + 0.10 * k, 0.30, 0.10), (-0.10 + 0.07 * k, -0.08, 0.14), 0.030, 0.036) for k in range(5)]
    q += [("c", (-0.30, 0.22, 0.03), (-0.34, -0.02, 0.08), 0.075, 0.060), ("c", (-0.34, -0.02, 0.08), (-0.10, 0.10, 0.18), 0.060, 0.042), ("c", (0.30, 0.22, 0.03), (0.32, -0.02, 0.08), 0.075, 0.060)]
    D["busto"] = scolpisci("lca_busto", q, 0.0145, 1500, 1)            # il profeta dei tondi del campanile
    putti(D)
    return D


def velo(c):
    """velo da monaca: calotta dietro il viso, due bande che scendono sulle spalle, soggolo."""
    return [("u", (c, 1.585, -0.045), (0.140, 0.150, 0.110))] + [("c", (c + 0.118 * math.cos(a), 1.565 + 0.135 * math.sin(a), 0.050), (c + 0.118 * math.cos(a + 0.45), 1.565 + 0.135 * math.sin(a + 0.45), 0.050), 0.030, 0.030) for a in (0.45 * k for k in range(7))] + [
        ("c", (c + l * 0.120, 1.56, 0.03), (c + l * 0.185, 1.16, 0.05), 0.036, 0.062) for l in (-1, 1)] + [("c", (c - 0.07, 1.405, 0.075), (c + 0.07, 1.405, 0.075), 0.050, 0.050)]


def putti(D):
    """putto che regge la ghirlanda (guarda a destra), i due angeli seduti sul frontone, la Madonna del tondo."""
    q = [("u", (0, 0.0, 0.0), (0.125, 0.115, 0.105)), ("u", (0.02, 0.12, 0.03), (0.110, 0.140, 0.100)), ("u", (0.03, 0.05, 0.075), (0.085, 0.080, 0.070)), ("c", (0.03, 0.22, 0.02), (0.04, 0.28, 0.03), 0.048, 0.046)] + viso(0.05, 0.365, 0.055, 0.100)
    q += [("c", (0.10, 0.20, 0.03), (0.21, 0.13, 0.07), 0.056, 0.046), ("c", (0.21, 0.13, 0.07), (0.33, 0.17, 0.08), 0.044, 0.032), ("c", (-0.05, 0.20, 0.02), (-0.12, 0.31, 0.04), 0.054, 0.044), ("c", (-0.12, 0.31, 0.04), (-0.05, 0.43, 0.05), 0.042, 0.032),
          ("c", (0.06, -0.03, 0.03), (0.17, -0.15, 0.09), 0.088, 0.068), ("c", (0.17, -0.15, 0.09), (0.13, -0.32, 0.05), 0.064, 0.036), ("u", (0.155, -0.35, 0.075), (0.050, 0.028, 0.032)), ("c", (-0.05, -0.04, 0.02), (-0.12, -0.19, 0.06), 0.088, 0.066), ("c", (-0.12, -0.19, 0.06), (-0.23, -0.29, 0.03), 0.060, 0.036), ("u", (-0.265, -0.30, 0.04), (0.050, 0.028, 0.032))]
    q += [("c", (-0.04 - 0.05 * k, 0.24 + 0.055 * k - 0.012 * k * k, -0.045), (-0.14 - 0.045 * k, 0.02 + 0.055 * k, -0.055), 0.040, 0.026) for k in range(5)]
    q += [("c", (-0.12, 0.0, 0.07), (0.11, -0.06, 0.11), 0.045, 0.038), ("c", (-0.12, 0.0, 0.05), (-0.25, -0.09, 0.01), 0.046, 0.022), ("c", (-0.12, 0.03, 0.05), (-0.27, 0.0, 0.0), 0.034, 0.018)]
    D["putto"] = scolpisci("lca_putto", q, 0.0115, 1300, 1)
    # angelo seduto a destra sull'arco: busto dritto verso lo stemma, gambe che scendono in fuori; alto 1,45 dal sedere alla testa ~1
    corpo = [("u", (0, 0.10, 0.02), (0.23, 0.18, 0.19)), ("c", (0, 0.12, 0.02), (-0.02, 0.46, 0.03), 0.180, 0.150), ("u", (-0.02, 0.54, 0.03), (0.215, 0.10, 0.125)), ("c", (-0.02, 0.58, 0.04), (-0.03, 0.72, 0.06), 0.062, 0.058)] + viso(-0.03, 0.835, 0.080, 0.116)
    corpo += [("u", (-0.03 + 0.118 * math.cos(a), 0.88 + 0.105 * math.sin(a), 0.05), (0.048, 0.048, 0.07)) for a in (0.5 * k - 0.4 for k in range(8))] + [("u", (-0.03 + 0.125 * l, 0.80 - 0.05 * k, 0.03), (0.042, 0.045, 0.05)) for l in (-1, 1) for k in range(3)]
    # gambe sotto la veste: due masse larghe che scendono in fuori, l'orlo, i piedi
    gambe = [("c", (0.05, 0.05, 0.10), (0.36, -0.07, 0.24), 0.165, 0.130), ("c", (0.36, -0.07, 0.24), (0.62, -0.38, 0.18), 0.130, 0.105), ("c", (0.62, -0.38, 0.18), (0.70, -0.49, 0.22), 0.055, 0.042), ("u", (0.745, -0.515, 0.25), (0.075, 0.035, 0.045)),
             ("c", (0.10, 0.02, 0.02), (0.44, -0.20, 0.10), 0.170, 0.140), ("c", (0.44, -0.20, 0.10), (0.80, -0.58, 0.08), 0.135, 0.110), ("c", (0.80, -0.58, 0.08), (0.88, -0.68, 0.14), 0.050, 0.040), ("u", (0.93, -0.70, 0.16), (0.075, 0.035, 0.045)),
             ("c", (0.25, -0.14, 0.12), (0.68, -0.52, 0.12), 0.120, 0.115)]
    gambe += [("c", (0.02 + 0.06 * k, 0.17 - 0.06 * k, 0.21), (0.47 + 0.075 * k, -0.25 - 0.075 * k, 0.315 - 0.035 * k), 0.022, 0.034) for k in range(6)] + [("c", (-0.18, 0.16 - 0.06 * k, 0.14), (0.22, 0.02 - 0.05 * k, 0.27), 0.034, 0.028) for k in range(4)] + [("c", (0.56 + 0.05 * k, -0.42 - 0.05 * k, 0.26 - 0.03 * k), (0.60 + 0.065 * k, -0.52 - 0.05 * k, 0.24 - 0.03 * k), 0.034, 0.042) for k in range(5)]
    # ali vere: il bordo di sopra fa la gobba, le penne scendono una accanto all'altra
    gobba = lambda t: 0.60 + 0.27 * math.sin(math.pi * (0.12 + 0.62 * t))
    ala = [("c", (0.13 + 0.062 * k, gobba(k / 6), -0.05), (0.17 + 0.088 * k, 0.30 + 0.035 * k, -0.075), 0.056, 0.036) for k in range(7)] + [("c", (0.13 + 0.062 * k, gobba(k / 6), -0.03), (0.192 + 0.062 * k, gobba((k + 1) / 6), -0.03), 0.050, 0.050) for k in range(6)]
    ala += [("c", (-0.14 - 0.050 * k, gobba(k / 6) - 0.02, -0.05), (-0.17 - 0.062 * k, 0.36 + 0.030 * k, -0.075), 0.052, 0.034) for k in range(5)]
    pieghe = [("c", (-0.18 + 0.07 * k, 0.56, 0.13), (-0.13 + 0.055 * k, 0.16, 0.20), 0.022, 0.030) for k in range(6)] + [("c", (0.17, 0.52, 0.12), (-0.17, 0.22, 0.20), 0.045, 0.040), ("c", (0.20, 0.46, 0.10), (-0.10, 0.16, 0.22), 0.032, 0.030)]
    tavola = [("c", (-0.19, 0.53, 0.05), (-0.30, 0.28, 0.12), 0.082, 0.070), ("c", (-0.30, 0.28, 0.12), (-0.24, 0.30, 0.27), 0.064, 0.042), ("c", (0.16, 0.53, 0.05), (0.25, 0.25, 0.14), 0.082, 0.070), ("c", (0.25, 0.25, 0.14), (0.00, 0.10, 0.30), 0.064, 0.042),
              ("c", (-0.25, 0.26, 0.24), (-0.25, 0.26, 0.255), 0.02, 0.02), ("b", (-0.17, 0.14, 0.27), (0.135, 0.17, 0.028))]
    petto = [("c", (-0.19, 0.53, 0.05), (-0.31, 0.27, 0.10), 0.082, 0.070), ("c", (-0.31, 0.27, 0.10), (-0.10, 0.38, 0.23), 0.064, 0.042), ("c", (0.16, 0.53, 0.05), (0.27, 0.27, 0.13), 0.082, 0.070), ("c", (0.27, 0.27, 0.13), (0.05, 0.16, 0.29), 0.064, 0.042)]
    D["angelo_libro"] = scolpisci("lca_angelo_libro", corpo + gambe + ala + pieghe + tavola, 0.0125, 3800, 1)
    D["angelo_petto"] = scolpisci("lca_angelo_petto", corpo + gambe + ala + pieghe + petto, 0.0125, 3800, 1)
    # Madonna a mezza figura col Bambino in braccio, nuvole, due angioletti con la corona: dentro un tondo di raggio 0,60
    q = [("u", (-0.02, -0.24, 0.03), (0.30, 0.20, 0.13)), ("u", (0.0, -0.05, 0.04), (0.19, 0.20, 0.12)), ("u", (0.0, 0.08, 0.06), (0.17, 0.09, 0.09)), ("u", (-0.02, 0.21, 0.05), (0.095, 0.115, 0.07))] + viso(-0.005, 0.215, 0.10, 0.068, capelli=0)
    q += [("c", (l * 0.085 - 0.01, 0.22, 0.06), (l * 0.15 - 0.01, 0.02, 0.09), 0.032, 0.040) for l in (-1, 1)] + viso(0.13, 0.115, 0.17, 0.052) + [("c", (0.12, 0.05, 0.15), (0.06, -0.10, 0.20), 0.058, 0.050), ("c", (0.06, -0.10, 0.20), (-0.13, -0.17, 0.19), 0.034, 0.024), ("c", (0.10, 0.03, 0.18), (0.0, 0.06, 0.20), 0.024, 0.018)]
    q += [("c", (0.20, -0.02, 0.10), (0.16, -0.14, 0.18), 0.045, 0.036), ("c", (0.16, -0.14, 0.18), (-0.02, -0.12, 0.23), 0.036, 0.026), ("c", (-0.17, 0.0, 0.10), (-0.20, -0.18, 0.15), 0.045, 0.038), ("c", (-0.20, -0.18, 0.15), (-0.05, -0.22, 0.22), 0.036, 0.026)]
    q += [("c", (-0.25 + 0.066 * k, -0.36, 0.11 + 0.05 * math.sin(0.45 * k)), (-0.14 + 0.040 * k, -0.06, 0.125), 0.021, 0.013) for k in range(8)] + [("u", (x, -0.42 + 0.35 * x * x, 0.08), (0.095, 0.06, 0.08)) for x in (-0.42, -0.30, -0.17, -0.04, 0.09, 0.22, 0.34, 0.44)]
    q += [("c", (0.09 * math.cos(a), 0.35 + 0.02 * math.sin(a), 0.10), (0.10 * math.cos(a), 0.42, 0.10), 0.022, 0.016) for a in (0.0, 0.7, 1.57, 2.4, 3.14)] + [("c", (-0.10, 0.35, 0.10), (0.10, 0.35, 0.10), 0.018, 0.018)]
    for l in (-1, 1):
        q += viso(l * 0.25, 0.27, 0.08, 0.050) + [("c", (l * 0.27, 0.18, 0.06), (l * 0.30, 0.03, 0.07), 0.050, 0.044), ("c", (l * 0.25, 0.18, 0.08), (l * 0.12, 0.36, 0.10), 0.024, 0.018), ("c", (l * 0.29, 0.03, 0.08), (l * 0.25, -0.11, 0.08), 0.036, 0.022), ("c", (l * 0.32, 0.03, 0.07), (l * 0.38, -0.09, 0.06), 0.036, 0.022)] + viso(l * 0.41, -0.22, 0.09, 0.048)
    D["madonna"] = scolpisci("lca_madonna", q, 0.0088, 4200, 1)


# ---- ornati ripetuti -----------------------------------------------------------------------------------------------------------------------------------------------
def lesena(a, b, d, z0, z1, zs, n):
    """fusto scanalato, coi solchi mezzi pieni fino a zs; da lontano è una lastra liscia."""
    scanalata(LI, SO, a, b, d, z0, z1, n, zs)
    box(MU, a + 0.01, b - 0.01, z0 - 0.1, z1 + 0.1, -0.75, d - 0.07)
    lontana(LE, rett(a, b, z0, z1), d - 0.30, d)


def capitello(D, c, w, d, z0, z1, alto=False, stretto=0):
    """composito: foglie in basso, steli, quattro volute, fiore e abaco coi corni. stretto = lato (1, -1) del mezzo capitello della striscia accanto."""
    H = z1 - z0
    zt = z1 - 0.09 * H
    prisma(OM, [(c - w / 2 + 0.03, z0), (c + w / 2 - 0.03, z0), (c + w / 2 + 0.04, zt), (c - w / 2 - 0.04, zt)], d - 0.40, d + 0.012)
    prisma(CO, [(c - w / 2 + 0.01, z0), (c + w / 2 - 0.01, z0), (c + w / 2 + 0.02, zt), (c - w / 2 - 0.02, zt)], d - 0.40, d - 0.02)
    lontana(CO, [(c - w / 2, z0), (c + w / 2, z0), (c + w / 2 + 0.03, z0 + 0.6 * H), (c + w / 2 + 0.11, zt), (c - w / 2 - 0.11, zt), (c - w / 2 - 0.03, z0 + 0.6 * H)], d - 0.2, d + 0.09)
    corsa(CF, [(c - w / 2, -0.3), (c - w / 2, d), (c + w / 2, d), (c + w / 2, -0.3)], [(0.0, z0 - 0.02), (0.03, z0), (0.03, z0 + 0.04), (0.0, z0 + 0.06)], -0.2)
    e = 0.13
    q = [(c - w / 2 - e, -0.3), (c - w / 2 - e, d + 0.13), (c - w / 2 - 0.02, d + 0.20), (c - w * 0.2, d + 0.115), (c + w * 0.2, d + 0.115), (c + w / 2 + 0.02, d + 0.20), (c + w / 2 + e, d + 0.13), (c + w / 2 + e, -0.3)]
    lastra(CO, q, zt, z1 - 0.03 * H)
    lastra(CO, [(c + (x - c) * 1.03, y + 0.02 if y > 0 else y) for x, y in q], z1 - 0.03 * H, z1 + 0.01)
    n = 1 if stretto else 3
    for k in range(n):
        x = c + (k - (n - 1) / 2) * w * 0.34
        posa(SF, D["foglia"], x, z0 + 0.03 * H, d + 0.0, 0.27 if n > 1 else 0.33, 1, kz=(0.40 if k != 1 else 0.46) * H)
    for k in range(1 if stretto else 2):                   # seconda fila, dietro
        posa(SF, D["foglia"], c + (0 if stretto else (k - 0.5) * w * 0.36), z0 + 0.34 * H, d - 0.01, 0.25, 1, kz=0.44 * H)
    r = (0.185 if alto else 0.155) * H
    if stretto:
        s = stretto
        chiocciola(SF, c + s * w * 0.40, zt - r * 1.05, r, d - 0.05, d + 0.13, s, 1.5, 0.30)
        kit.add(CO, *corona_disco(c + s * w * 0.40, zt - r * 1.05, r * 0.9, d - 0.05, d + 0.08))
        nastro(SF, curvo([(c - s * w * 0.1, z0 + 0.40 * H), (c, z0 + 0.60 * H), (c + s * w * 0.25, zt - 0.08 * H)], 2), 0.05, d - 0.02, d + 0.09)
        return
    for s in LAT:
        xv = c + s * (w / 2 - (0.02 if alto else 0.05))
        kit.add(CO, *corona_disco(xv, zt - r * 1.05, r * 0.92, d - 0.05, d + 0.11))
        chiocciola(SF, xv, zt - r * 1.05, r, d - 0.05, d + 0.17, s, 1.5, 0.32)
        balla(SF, xv, zt - r * 1.05, d + 0.13, r * 0.25)
        posa(SF, D["foglia"], xv - s * 0.02, z0 + 0.26 * H, d, 0.20, 1, kz=0.36 * H)
        if alto:                                           # festoncino fra le due volute, ovoli e fogliette
            lungo(SF, [(c + s * (w / 2 - r) * (1 - t), zt - r * 1.25 - 0.10 * math.sin(math.pi / 2 * t)) for t in (0.0, 0.35, 0.7, 1.0)], 0.075, 0.10, 0.10, d + 0.02, 0.075)
            nastro(SF, [(c + s * 0.04, z0 + 0.42 * H), (c + s * 0.10, z0 + 0.52 * H), (c + s * 0.20, z0 + 0.50 * H)], 0.05, d, d + 0.07)
        else:
            chiocciola(SF, c + s * 0.105, zt - 0.17 * H, 0.105 * H, d, d + 0.11, -s, 1.4, 0.34)
            for p in ([(0.24, 0.36), (0.25, 0.55), (0.33, 0.70), (0.42, 0.86)], [(0.22, 0.38), (0.20, 0.58), (0.15, 0.72)]):
                nastro(SF, curvo([(c + s * x * w / 0.89, z0 + z * H) for x, z in p], 2), 0.055, d - 0.02, d + 0.10)
            nastro(SF, [(c + s * 0.03, z0 + 0.46 * H), (c + s * 0.08, z0 + 0.60 * H)], 0.05, d, d + 0.06)
    for k in range(5):                                     # il fiore in mezzo all'abaco
        a = 2 * math.pi * (k + 0.25) / 5
        balla(SF, c + 0.055 * math.cos(a), z1 - 0.09 * H + 0.050 * math.sin(a), d + 0.16, 0.045, 5)
    balla(SF, c, z1 - 0.09 * H, d + 0.19, 0.04, 5)


def corona_disco(x, z, r, d0, d1, n=10):
    p = [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return [kit.P(a, b, d0) for a, b in p] + [kit.P(a, b, d1) for a, b in p], [list(range(n))[::-1], list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]


def cartiglio(c, z, w, h, d, alto=0.10, scuro=True, mat=None):
    """scudo ovale in una cornice di cartocci arricciati: w, h = mezze misure dello scudo, la cornice esce di metà."""
    m = mat or SF
    prisma(CO, giro(c, z, w * 1.12, h * 1.10, 18), d - 0.03, d + alto * 0.35)
    if scuro:
        prisma(OM, giro(c, z, w * 1.05, h * 1.03, 18), d, d + alto * 0.38)
    prisma(CO, giro(c, z, w * 0.80, h * 0.80, 18), d, d + alto * 0.62)
    anello(CO, giro(c, z, w * 0.80, h * 0.80, 18), giro(c, z, w * 0.94, h * 0.94, 18), [(0, d), (0, d + alto * 0.8), (0.5, d + alto), (1, d + alto * 0.7), (1, d)])
    k = lambda pts: [(c + x * w, z + y * h) for x, y in pts]
    g = min(w, h)
    for s in LAT:
        for su in LAT:
            nastro(m, curvo(k([(s * 0.22, su * 1.20), (s * 0.55, su * 1.24), (s * 0.98, su * 0.98), (s * 1.26, su * 0.52), (s * 1.18, su * 0.20)]), 3), [g * q for q in (0.14, 0.20, 0.24, 0.27, 0.29, 0.30, 0.30, 0.29, 0.27, 0.24, 0.20, 0.17, 0.14)], d - 0.02, d + alto)
            chiocciola(m, c + s * 0.26 * w, z + su * 1.10 * h, g * 0.17, d, d + alto * 1.25, -s, 1.3, 0.36)
            chiocciola(m, c + s * 1.33 * w, z + su * 0.66 * h, g * 0.20, d, d + alto * 1.25, s, 1.3, 0.36)
            lungo(m, k([(s * 0.62, su * 1.38), (s * 1.10, su * 1.08), (s * 1.36, su * 0.92)]), g * 0.26, g * 0.26, g * 0.30, d, alto * 0.8)
        balla(m, c + s * 1.20 * w, z, d + alto * 0.6, g * 0.13)
    lontana(CO, k([(1.36 * math.cos(a), 1.30 * math.sin(a)) for a in (math.pi * (i + 0.5) / 5 for i in range(10))]), d - 0.02, d + alto * 0.75)


def vasetto(x, z, d, k=1.0, fiori=True):
    """vasetto baccellato con la fiamma o i fiori: alto 0,72 per k = 1."""
    p = lambda q: [(a * k, r * k) for a, r in q]
    lathe(CO, x, d, z, p([(0.0, 0.17), (0.07, 0.17), (0.08, 0.11), (0.16, 0.075), (0.20, 0.10), (0.27, 0.17), (0.36, 0.20), (0.44, 0.165), (0.47, 0.18), (0.50, 0.18), (0.51, 0.12), (0.60, 0.10), (0.72, 0.02)]), seg=10)
    for i in range(10):
        a = 2 * math.pi * i / 10
        if math.sin(a) < -0.35:
            continue
        tube(SF, (x + 0.09 * k * math.cos(a), z + 0.20 * k, d + 0.09 * k * math.sin(a)), (x + 0.195 * k * math.cos(a), z + 0.38 * k, d + 0.195 * k * math.sin(a)), 0.020 * k, 0.034 * k, seg=4)
    if fiori:
        for j, (h, r, n) in enumerate(((0.53, 0.12, 6), (0.62, 0.08, 5))):
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * j) / n
                if math.sin(a) > -0.5:
                    balla(SF, x + r * k * math.cos(a), z + h * k, d + r * k * math.sin(a), 0.058 * k, 5)


def conchiglia(x, z, r, d, prof, n=11, mat=None):
    """valva a coste sul fondo piatto, coi due riccioli al piede."""
    m = mat or CO
    for i in range(n):
        a = math.pi * (0.04 + 0.92 * (i + 0.5) / n)
        w = math.pi * 0.92 / n * 0.5
        q = lambda t, b, e: kit.P(x + r * t * math.cos(b), z + r * t * math.sin(b), d + e)
        v = [q(0.10, a - w, 0), q(0.10, a + w, 0), q(0.88, a - w, 0), q(1.0, a, 0), q(0.88, a + w, 0), q(0.12, a, prof * 0.5), q(0.90, a, prof)]
        kit.add(m, v, [[0, 2, 6, 5], [5, 6, 4, 1], [2, 3, 6], [3, 4, 6], [0, 5, 1], [0, 1, 4, 3, 2]])
    for s in LAT:
        chiocciola(m, x + s * r * 0.13, z + r * 0.04, r * 0.13, d, d + prof * 1.3, -s, 1.2, 0.4)


def cornice_foglie(mat, pl, o, z0, z1, sp, passo):
    fila(pl, o, passo, fogliolina(mat, z0, z1, 0.0, sp))


# ---- primo ordine -------------------------------------------------------------------------------------------------------------------------------------------------
ZC1, ZT1 = 11.51, 13.55                                    # cima dei capitelli bassi, cima della cornice


def muro_basso():
    solido(MU, rett(-2.52, 2.52, -0.95, 13.2), [(rett(-1.40, 1.40, -0.2, 5.60), None)], -0.75, W0)
    for s in LAT:
        for c, a, b, w in ((NB[0], 6.75, 8.75, W2), (NB[1], 3.68, 5.61, W1)):
            solido(MU, rett(*tra(s, a, b), -0.95, 13.2), [(arco_vano(s * c, 6.08, 8.17, 0.655), None)], -0.75, w)
            corsa(CO, [(tra(s, a, b)[0], w), (tra(s, a, b)[1], w)], [(0.0, 10.55), (0.035, 10.58), (0.045, 10.64), (0.0, 10.67)], -0.1)
        box(MU, *tra(s, 9.50, 9.73), -0.95, 13.2, -1.2, W2)
        box(MU, *tra(s, 9.0, 9.73), 10.6, 13.2, -1.2, W2)
        for a, b, d, f, e in BASSE:
            lesena(*tra(s, a, b), d, 3.94, 10.60, 6.20, 8)
            box(MU, *tra(s, a + 0.005, b - 0.005), -0.9, 13.2, -0.75, d - 0.07)
            if f > b:
                lesena(*tra(s, b, f), e, 3.94, 10.60, 6.20, 3)
                box(MU, *tra(s, b, f - 0.005), -0.9, 13.2, -0.75, e - 0.07)
        # zoccolo e basi
        pl = [(2.50, -0.30)] + M1[1:]
        pl = pl if s > 0 else [(-x, d) for x, d in pl[::-1]]
        corsa(ZO, pl, [(0.26, -0.9), (0.26, 0.74), (0.24, 0.77), (0.18, 0.90), (0.15, 1.05), (0.13, 1.10), (0.12, 1.13), (0.12, 3.14)], -0.4)
        corsa(ZO, pl, [(0.12, 3.10), (0.145, 3.12), (0.145, 3.17), (0.13, 3.19), (0.13, 3.28), (0.17, 3.30), (0.22, 3.38), (0.25, 3.41), (0.25, 3.49)], -0.4)
        corsa(SP, pl, [(0.24, 3.485), (0.255, 3.49), (0.20, 3.525)], -0.4)
        corsa(CO, pl, [(0.085, 3.50), (0.085, 3.69), (0.05, 3.71)], -0.4)
        for a, b, d, f, e in BASSE:
            for x0, x1, q in ((a, b, d), (b, f, e)):
                if x1 > x0:
                    x0, x1 = tra(s, x0, x1)
                    corsa(LE, [(x0, -0.3), (x0, q), (x1, q), (x1, -0.3)], [(0.075, 3.69), (0.09, 3.73), (0.09, 3.79), (0.06, 3.83), (0.035, 3.86), (0.05, 3.89), (0.05, 3.93), (0.0, 3.98)], -0.2)


def capitelli_bassi(D):
    for s in LAT:
        for a, b, d, f, e in BASSE:
            capitello(D, s * (a + b) / 2, b - a, d, 10.65, ZC1)
            if f > b:
                capitello(D, s * (b + f) / 2, f - b, e, 10.65, ZC1, stretto=s)


def trabeazione_bassa():
    pl = due(M1)
    corsa(CO, pl, [(0.0, ZC1), (0.02, 11.53), (0.02, 11.62), (0.0, 11.63), (0.035, 11.87), (0.06, 11.89), (0.03, 11.91), (0.04, 12.07), (0.06, 12.08), (0.06, 12.13), (0.11, 12.18), (0.13, 12.22), (0.13, 12.25), (0.0, 12.31)], -0.6)
    corsa(MU, pl, [(0.0, 12.29), (0.0, 12.95)], -0.6)
    corsa(CO, pl, [(0.0, 12.88), (0.035, 12.90), (0.035, 13.05), (0.14, 13.06), (0.15, 13.08), (0.17, 13.10), (0.32, 13.19), (0.60, 13.195), (0.60, 13.33), (0.635, 13.34), (0.65, 13.38), (0.73, 13.46), (0.76, 13.50)], -0.6)
    corsa(SP, pl, [(0.75, 13.495), (0.775, 13.50), (0.77, 13.545), (0.55, 13.56)], -1.0)
    corsa(OM, pl, [(0.005, 11.635), (0.030, 11.85)], -0.1)
    corsa(OM, pl, [(0.034, 12.905), (0.040, 13.045)], -0.1)
    corsa(OM, pl, [(0.166, 13.095), (0.312, 13.185)], -0.05)
    cornice_foglie(CF, pl, 0.015, 11.635, 11.885, 0.095, 0.125)
    fila(pl, 0.04, 0.175, dente(CF, 12.915, 13.052, 0.095, 0.60))
    fila(pl, 0.06, 0.075, dente(CF, 12.09, 12.125, 0.03, 0.6))
    cornice_foglie(CF, pl, 0.19, 13.085, 13.20, 0.20, 0.13)
    fila(pl, 0.60, 0.19, dente(CF, 13.20, 13.205, 0.0, 0.5))
    # da lontano: fascia di foglie e filo dei dentelli
    for a, b in ((-9.6, 9.6),):
        lontana(CO, rett(a, b, 12.91, 13.05), 0.0, 0.10)


STATUE = {(1, 0): ("frate2", 1), (1, 1): ("eliseo", 1), (-1, 0): ("frate1", 1), (-1, 1): ("elia", 1)}


def nicchia_bassa(D, s, j):
    c, w = s * NB[j], (W2, W1)[j]
    X = lambda q, a: c + q * a
    anello(CO, rett(c - 0.80, c + 0.80, 4.02, 10.38), rett(c - 0.84, c + 0.84, 3.98, 10.42), [(0, w - 0.03), (0, w + 0.022), (1, w + 0.022), (1, w - 0.03)])
    # vano, conchiglia con l'orlo ondulato, listello che gira sul fondo
    conca(NI, CO, c, 0.655, 6.08, 8.17, 0.46, w)
    orlo = [(c + 0.615 * math.cos(math.pi * k / 40), 8.17 + 0.615 * math.sin(math.pi * k / 40)) for k in range(41)]
    nastro(CO, orlo, [0.105 + 0.032 * math.cos(math.pi * k / 2) for k in range(41)], w - 0.10, w + 0.02)
    pg = [(c + r * math.cos(math.pi * k / 10), w - 0.46 * r / 0.655 * math.sin(math.pi * k / 10)) for r, ks in ((0.66, range(11)), (0.57, range(10, -1, -1))) for k in ks]
    lastra(CO, pg, 8.05, 8.15)
    box(ZO, c - 0.66, c + 0.66, 6.02, 6.085, -0.75, w)
    # pilastrini a fogliami e arco
    for q in LAT:
        x = X(q, 0.785)
        box(CO, x - 0.115, x + 0.115, 6.10, 8.0, w - 0.05, w + 0.06)
        box(CO, x - 0.14, x + 0.14, 6.10, 6.23, w - 0.05, w + 0.10)
        box(OM, x - 0.088, x + 0.088, 6.29, 7.90, w, w + 0.066)
        for k in range(8):
            posa(SF, D["foglia"], x, 6.29 + 0.20 * k, w + 0.045, 0.155, 1, kz=0.215)
        corsa(CO, [(x - 0.115, w - 0.05), (x - 0.115, w + 0.06), (x + 0.115, w + 0.06), (x + 0.115, w - 0.05)], [(0.0, 7.93), (0.012, 7.95), (0.0, 7.97), (0.0, 8.05), (0.02, 8.06), (0.035, 8.11), (0.05, 8.13), (0.05, 8.175), (0.0, 8.18)], -0.05)
    arco(CO, c, 8.17, 0.92, 0.92, 0.25, w - 0.05, w + 0.06, 20)
    arco(CO, c, 8.17, 0.715, 0.715, 0.055, w - 0.05, w + 0.095, 20)
    arco(CO, c, 8.17, 0.93, 0.93, 0.035, w - 0.05, w + 0.09, 20)
    arco(OM, c, 8.17, 0.885, 0.885, 0.16, w, w + 0.066, 20)
    for q in LAT:
        for k in range(6):
            a = 0.10 + 0.235 * k
            posa(SF, D["foglia"], c + q * 0.80 * math.cos(a), 8.17 + 0.80 * math.sin(a), w + 0.045, 0.155, 1, kz=0.21, giro=q * a)
        nastro(SF, curvo([(X(q, 0.94), 8.40), (X(q, 1.02), 8.52), (X(q, 0.92), 8.73), (X(q, 0.70), 8.93), (X(q, 0.44), 9.05), (X(q, 0.24), 9.02)], 3), [0.06, 0.07, 0.08, 0.09, 0.10, 0.10, 0.11, 0.11, 0.12, 0.12, 0.12, 0.11, 0.10, 0.09, 0.08, 0.07], w, w + 0.13)
        chiocciola(SF, X(q, 0.96), 8.40, 0.085, w, w + 0.15, -q, 1.3, 0.36)
        chiocciola(SF, X(q, 0.20), 8.97, 0.080, w, w + 0.16, q, 1.3, 0.36)
        lungo(SF, curvo([(X(q, 1.05), 8.60), (X(q, 0.94), 8.80), (X(q, 0.74), 8.99), (X(q, 0.46), 9.11)], 3), 0.085, 0.085, 0.09, w + 0.01, 0.08)
    posa(SF, D["foglia"], c, 8.86, w + 0.04, 0.22, 1, kz=0.28)
    lontana(CO, [(c + 1.0 * math.cos(a), 8.17 + 0.95 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))] + [(c + 0.70 * math.cos(a), 8.17 + 0.70 * math.sin(a)) for a in (math.pi * k / 10 for k in range(10, -1, -1))], w, w + 0.10)
    # santo sul suo piede, mensola a volute in mezzo
    pd = [(c - 0.30, w - 0.3), (c - 0.30, w + 0.10), (c - 0.20, w + 0.21), (c + 0.20, w + 0.21), (c + 0.30, w + 0.10), (c + 0.30, w - 0.3)]
    corsa(CO, pd, [(-0.10, 6.00), (-0.04, 6.04), (0.03, 6.10), (0.05, 6.13), (0.05, 6.17), (0.0, 6.19), (0.0, 6.32)], -0.2)
    fila(pd, -0.03, 0.10, fogliolina(SF, 6.04, 6.17, 0.0, 0.10))
    nome, v = STATUE[(s, j)]
    posa(SC, D[nome], c, 6.30, w - 0.01, 1.10, v)
    kit.wedge(CO, c - 0.17, c + 0.17, [(w - 0.05, 6.02), (w - 0.05, 5.32), (w + 0.08, 5.32), (w + 0.17, 5.44), (w + 0.17, 5.56), (w + 0.13, 5.66), (w + 0.17, 5.82), (w + 0.25, 5.94), (w + 0.25, 6.02)])
    for e in (-0.115, -0.04, 0.04, 0.115):
        nastro(SF, [(c + e * 0.8, 5.36), (c + e, 5.52), (c + e * 1.1, 5.78), (c + e * 1.05, 5.96)], [0.035, 0.05, 0.055, 0.05], w, w + 0.215)
    for q in LAT:
        chiocciola(SF, X(q, 0.205), 5.80, 0.095, w, w + 0.17, q, 1.3, 0.36)
        # mensole laterali: listello, voluta, nastro con la ghirlanda sotto
        a, b = tra(1, X(q, 0.58), X(q, 1.0)) if q > 0 else sorted((X(q, 0.58), X(q, 1.0)))
        corsa(CO, [(a, w - 0.05), (a, w + 0.09), (b, w + 0.09), (b, w - 0.05)], [(0.0, 5.98), (0.015, 6.0), (0.04, 6.05), (0.05, 6.10), (0.0, 6.115)], -0.1)
        prisma(CO, [(X(q, 0.62), 6.0), (X(q, 0.98), 6.0), (X(q, 0.96), 5.86), (X(q, 0.66), 5.86)][::q], w - 0.02, w + 0.075)
        kit.add(CO, *corona_disco(X(q, 0.80), 5.78, 0.185, w - 0.02, w + 0.065, 14))
        chiocciola(SF, X(q, 0.80), 5.78, 0.205, w - 0.02, w + 0.12, q, 1.8, 0.24)
        balla(SF, X(q, 0.80), 5.93, w + 0.09, 0.040)
        nastro(SF, curvo([(X(q, 0.97), 5.70), (X(q, 0.92), 5.56), (X(q, 0.74), 5.50), (X(q, 0.56), 5.58), (X(q, 0.40), 5.76), (X(q, 0.28), 5.72)], 3), 0.075, w - 0.02, w + 0.09)
        chiocciola(SF, X(q, 0.42), 5.66, 0.085, w - 0.02, w + 0.11, -q, 1.2, 0.36)
        for k in range(9):
            t = k / 8
            balla(SF, X(q, 0.96 - 0.68 * t), 5.50 - 0.15 * math.sin(math.pi * (0.15 + 0.75 * t)), w + 0.05, 0.055, 5)
        lontana(CO, [(X(q, 0.62), 5.98), (X(q, 1.0), 5.98), (X(q, 1.0), 5.62), (X(q, 0.80), 5.40), (X(q, 0.40), 5.42), (X(q, 0.28), 5.72), (X(q, 0.55), 5.62)][::q], w, w + 0.10)
    pm = [(c - 0.20, w - 0.05), (c - 0.20, w + 0.10), (c + 0.20, w + 0.10), (c + 0.20, w - 0.05)]
    corsa(CO, pm, [(-0.10, 5.08), (-0.05, 5.16), (0.0, 5.18), (0.03, 5.24), (0.06, 5.27), (0.06, 5.315), (0.0, 5.33)], -0.05)
    fila(pm, -0.07, 0.09, fogliolina(SF, 5.10, 5.22, 0.0, 0.08))
    # scudo di sotto con le due testine, scudo di sopra, vasetto, riccioli negli angoli
    cartiglio(c, 4.60, 0.36, 0.30, w, 0.10)
    for q in LAT:
        posa(SC, D["testa"], X(q, 0.60), 4.88, w + 0.02, 0.78, q, giro=-q * 0.15)
    cartiglio(c, 9.47, 0.33, 0.31, w, 0.10)
    posa(SF, D["foglia"], c, 9.80, w + 0.02, 0.24, 1, kz=0.20)
    box(CO, c - 0.18, c + 0.18, 9.94, 10.00, w - 0.02, w + 0.14)
    vasetto(c, 10.0, w + 0.06, 0.92)
    lontana(CO, [(c - 0.16, 10.0), (c + 0.16, 10.0), (c + 0.17, 10.40), (c, 10.66), (c - 0.17, 10.40)], w, w + 0.2)
    for q in LAT:
        angolino(X(q, 0.80), 10.38, w, q, -1)
    # festone di frutta con gli uccelli
    posa(SF, D["festone"], c, 11.27, w + 0.02, 1.0)
    lontana(CO, [(c - 0.55, 11.15), (c - 0.45, 10.75), (c - 0.36, 11.0), (c, 10.88), (c + 0.36, 11.0), (c + 0.45, 10.75), (c + 0.55, 11.15), (c, 11.10)], w, w + 0.10)
    for q in LAT:
        nastro(SF, curvo([(X(q, 0.56), 11.24), (X(q, 0.74), 11.27), (X(q, 0.92), 11.36)], 2), 0.055, w, w + 0.07)
    if j:
        for x, k, v in ((-0.36, 0.85, -1), (0.0, 1.05, 1), (0.38, 0.80, 1)):
            posa(SF, D["uccello"], c + x, 11.16 if x else 11.12, w + 0.04, k, v)
    else:
        posa(SF, D["uccello"], c, 11.10, w + 0.05, 1.0)
        for k in range(5):
            nastro(SF, [(c + 0.02 * (k - 2), 10.92), (c + 0.065 * (k - 2), 10.64)], [0.04, 0.055], w, w + 0.05)


def angolino(x, z, d, q, su, k=1.0):
    """ricciolo piatto nell'angolo di un riquadro: q = verso in fuori, su = verso in alto."""
    p = lambda pts: [(x - q * a * k, z + su * b * k) for a, b in pts]
    nastro(CO, curvo(p([(0.0, 0.02), (0.02, 0.16), (0.10, 0.24), (0.17, 0.17), (0.11, 0.11)]), 3), 0.045 * k, d - 0.01, d + 0.045)
    nastro(CO, curvo(p([(0.0, 0.02), (0.13, 0.0), (0.24, 0.07), (0.29, 0.20), (0.24, 0.27)]), 3), 0.045 * k, d - 0.01, d + 0.045)


# ---- portale ----------------------------------------------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.42
    box(PO, -1.42, 1.42, 0.20, 5.62, d - 0.08, d)
    col = [(-1.385, -1.02), (-0.955, -0.485), (-0.405, -0.045), (0.045, 0.405), (0.485, 0.955), (1.02, 1.385)]
    righe = [(0.88, 1.50), (1.58, 1.99), (2.07, 2.67), (2.75, 3.17), (3.26, 3.87), (3.95, 4.35), (4.43, 5.03), (5.13, 5.57)]
    for z0, z1 in righe:
        for x0, x1 in col:
            anello(PO, rett(x0 + 0.055, x1 - 0.055, z0 + 0.055, z1 - 0.055), rett(x0, x1, z0, z1), [(0, d - 0.01), (0, d + 0.010), (1, d + 0.045), (1, d - 0.01)])
            box(PO, x0 + 0.085, x1 - 0.085, z0 + 0.085, z1 - 0.085, d - 0.02, d + 0.022)
    for x in (-0.99, 0.0, 0.99):
        box(PO, x - 0.022, x + 0.022, 0.20, 5.60, d, d + 0.055)
    box(PO, -1.40, 1.40, 0.24, 0.80, d, d + 0.03)
    lontana(PO, rett(-1.41, 1.41, 0.20, 5.60), 0, d + 0.055, False)


def portale(D):
    w = W0
    box(GR, -1.90, 1.90, -0.10, 0.115, -0.60, 1.00)
    box(GR, -1.50, 1.50, 0.10, 0.21, -0.60, 0.58)
    for s in LAT:                                          # stipiti a risalti, col filo di perle
        for a, b, e in ((1.40, 1.47, 0.10), (1.47, 1.54, 0.135), (1.54, 1.645, 0.18), (1.66, 1.76, 0.12), (1.76, 1.94, 0.15), (1.94, 2.11, 0.09)):
            box(CO, *tra(s, a, b), 0.0, {1.40: 5.67, 1.47: 5.74, 1.54: 5.845}.get(a, 6.05), -0.55 if a < 1.45 else -0.1, w + e)
        for k in range(48):
            box(CF, *tra(s, 1.475, 1.525), 0.35 + 0.1105 * k, 0.42 + 0.1105 * k, w, w + 0.155)
    for a, b, e in ((5.60, 5.67, 0.10), (5.67, 5.74, 0.135), (5.74, 5.845, 0.18)):
        x = {5.60: 1.47, 5.67: 1.54, 5.74: 1.645}[a]
        box(CO, -x, x, a, b, -0.55 if a < 5.65 else -0.1, w + e)
    for k in range(26):
        x = -1.45 + 2.9 * (k + 0.5) / 26
        box(CF, x - 0.035, x + 0.035, 5.68, 5.725, w, w + 0.155)
    corsa(CO, [(-1.70, w), (1.70, w)], [(0.08, 5.84), (0.08, 5.98), (0.11, 6.0), (0.13, 6.05), (0.16, 6.09), (0.0, 6.10)], -0.1)
    # voluta lunga accanto agli stipiti, ricciolo in basso, crocetta sopra
    for s in LAT:
        S = lambda pts: spec(s, pts)
        box(CO, *tra(s, 1.93, 2.42), 4.94, 5.06, w - 0.1, w + 0.17)
        prisma(CO, S([(2.02, 4.94), (2.34, 4.94), (2.28, 4.78), (2.10, 4.70)]), w - 0.1, w + 0.12)
        kit.add(CO, *corona_disco(s * 2.24, 4.46, 0.27, w - 0.05, w + 0.09, 16))
        chiocciola(SF, s * 2.24, 4.46, 0.29, w - 0.02, w + 0.16, s, 1.9, 0.24)
        balla(SF, s * 2.24, 4.79, w + 0.13, 0.045)
        chiocciola(SF, s * 2.00, 4.74, 0.13, w - 0.02, w + 0.15, -s, 1.3, 0.34)
        nastro(SF, curvo(S([(1.93, 4.68), (1.94, 4.40), (2.00, 4.18), (1.98, 4.02)]), 3), 0.06, w - 0.02, w + 0.13)
        nastro(SF, curvo(S([(2.46, 4.36), (2.36, 4.17), (2.22, 4.05), (2.14, 3.75), (2.13, 3.48)]), 4), 0.085, w - 0.02, w + 0.15)
        nastro(CO, S([(2.02, 4.2), (2.06, 3.7), (2.07, 3.45)]), [0.14, 0.10, 0.06], w - 0.02, w + 0.10)
        for k in range(4):
            balla(SF, s * (2.08 - 0.006 * k), 4.10 - 0.085 * k, w + 0.12, 0.055 - 0.006 * k, 5)
        for k in range(5):
            balla(SF, s * (2.10 - 0.012 * k), 3.42 - 0.085 * k, w + 0.09, 0.058 - 0.004 * k, 5)
        nastro(SF, curvo(S([(2.10, 2.98), (2.20, 3.08), (2.30, 2.96), (2.34, 2.76), (2.29, 2.56), (2.14, 2.44), (2.08, 2.30)]), 4), [0.05 + 0.055 * math.sin(math.pi * k / 24) for k in range(25)], w - 0.02, w + 0.13)
        lungo(SF, curvo(S([(2.29, 3.06), (2.40, 2.76), (2.34, 2.52), (2.18, 2.38)]), 4), 0.085, 0.075, 0.085, w + 0.02, 0.07)
        for k in range(4):
            scaglia(SF, s * 2.14, 2.86 - 0.10 * k, 0.0, -1.0, 0.11, 0.11, w + 0.09, 0.05)
        for k in range(3):
            balla(SF, s * 2.10, 2.24 - 0.075 * k, w + 0.08, 0.042 - 0.006 * k, 5)
        lontana(CO, S([(1.95, 4.94), (2.44, 4.94), (2.52, 4.55), (2.40, 4.18), (2.16, 3.95), (2.13, 3.44), (1.95, 3.44)])[::s], w, w + 0.12)
        lontana(CO, S([(2.10, 3.08), (2.32, 3.0), (2.37, 2.74), (2.28, 2.48), (2.10, 2.25)])[::s], w, w + 0.10)
        arco(CO, s * 2.26, 5.53, 0.175, 0.20, 0.055, w - 0.05, w + 0.06, 16, 2 * math.pi)
        balla(SF, s * 2.24, 5.53, w + 0.05, 0.055)
        nastro(CO, S([(2.40, 5.53), (2.47, 5.53), (2.52, 5.53)]), [0.08, 0.10, 0.02], w - 0.02, w + 0.06)
        for q in LAT:
            nastro(CO, S([(2.22, 5.53 + q * 0.18), (2.16, 5.53 + q * 0.27)]), [0.07, 0.02], w - 0.02, w + 0.06)
        # mensola col grappolo, dado con la testa di leone, dado piccolo accanto
        for x0, x1, e, z0 in ((1.55, 2.02, 0.34, 6.05), (2.02, 2.33, 0.20, 6.05)):
            a, b = tra(s, x0, x1)
            pl = [(a, w - 0.05), (a, w + e), (b, w + e), (b, w - 0.05)]
            corsa(CO, pl, [(-0.02, z0), (0.0, z0 + 0.02), (0.0, z0 + 0.10), (0.03, z0 + 0.12), (0.07, z0 + 0.24), (0.07, z0 + 0.27), (0.0, z0 + 0.29), (0.0, 6.86)], -0.3)
            fila(pl, 0.03, 0.085, fogliolina(SF, z0 + 0.10, z0 + 0.25, 0.0, 0.085))
            m, h = (a + b) / 2, (b - a) / 2
            anello(CO, rett(m - h + 0.055, m + h - 0.055, 6.40, 6.80), rett(m - h + 0.02, m + h - 0.02, 6.365, 6.835), [(0, w + e - 0.02), (0, w + e + 0.025), (1, w + e + 0.025), (1, w + e - 0.02)])
            box(OM, m - h + 0.06, m + h - 0.06, 6.405, 6.795, w, w + e + 0.006)
            if x0 < 1.9:
                posa(SF, D["leone"], m, 6.60, w + e, 0.95)
                for q in LAT:
                    for v in LAT:
                        nastro(SF, [(m + q * 0.07, 6.60 + v * 0.09), (m + q * 0.13, 6.60 + v * 0.16), (m + q * 0.09, 6.60 + v * 0.17)], [0.06, 0.06, 0.02], w + e, w + e + 0.05)
            else:
                nastro(SF, curvo([(m, 6.44), (m - 0.055, 6.55), (m + 0.05, 6.64), (m - 0.02, 6.75)], 3), 0.05, w + e, w + e + 0.045)
                for z in (6.50, 6.68):
                    balla(SF, m + 0.03 * (1 if z < 6.6 else -1), z, w + e + 0.02, 0.04, 5)
        kit.wedge(CO, *tra(s, 1.62, 1.95), [(w, 6.06), (w, 5.80), (w + 0.18, 5.90), (w + 0.26, 6.06)])
        posa(SF, D["foglia"], s * 1.785, 5.80, w + 0.16, 0.24, 1, kz=0.26)
        posa(SF, D["grappolo"], s * 1.785, 5.88, w + 0.17, 1.25, 1, kz=1.35)
        # cornicione corto sopra i dadi
        a, b = tra(s, 1.30, 2.33)
        pl = [(a, w + 0.05), (a, w + 0.30), (s * 1.55, w + 0.30), (s * 1.55, w + 0.34), (s * 2.02, w + 0.34), (s * 2.02, w + 0.20), (b, w + 0.20), (b, w - 0.05)] if s > 0 else [(a, w - 0.05), (a, w + 0.20), (-2.02, w + 0.20), (-2.02, w + 0.34), (-1.55, w + 0.34), (-1.55, w + 0.30), (b, w + 0.30), (b, w + 0.05)]
        corsa(CO, pl, [(0.0, 6.84), (0.03, 6.86), (0.04, 6.90), (0.09, 6.95), (0.09, 7.0), (0.18, 7.02), (0.18, 7.08), (0.22, 7.11), (0.25, 7.15), (0.25, 7.18)], -0.2)
        fila(pl, 0.03, 0.08, dente(CF, 6.905, 6.95, 0.06))
        # vasetti ai capi dell'arco
        x = s * 2.34
        box(CO, x - 0.17, x + 0.17, 7.17, 7.24, w - 0.1, w + 0.36)
        box(CO, x - 0.13, x + 0.13, 7.24, 7.40, w - 0.1, w + 0.32)
        vasetto(x, 7.38, w + 0.16, 1.02)
    arco_portale(D)
    tondo(D)
    stemma(D)
    diamanti()
    porta()


RP, ZP = 2.80, 5.13                                        # raggio e centro dell'arco del portale (filo interno della cornice)


def arco_portale(D):
    w = W0
    a0 = math.asin((7.17 - ZP) / RP)
    P = lambda a, k=0.0: ((RP + k) * math.cos(a), ZP + (RP + k) * math.sin(a))
    linea = [P(math.pi - a0 - (math.pi - 2 * a0) * i / 22) for i in range(23)]
    solido(MU, [(-2.2, 7.16), (2.2, 7.16)] + [P(a0 + (math.pi - 2 * a0) * i / 14, 0.15) for i in range(15)], [], -0.1, w + 0.09)
    prof = [(0.0, 0.16), (0.03, 0.18), (0.04, 0.22), (0.10, 0.24), (0.11, 0.30), (0.16, 0.36), (0.17, 0.44), (0.26, 0.46), (0.29, 0.52), (0.31, 0.52)]
    sagoma(CO, linea, prof, w, -0.2)
    mezzo = [p for p in linea if abs(p[0]) < 0.95]
    sagoma(CO, mezzo, [(h - 0.004, e + 0.07) for h, e in prof], w, -0.2)
    sagoma(SP, mezzo, [(0.30, 0.585), (0.318, 0.595), (0.318, 0.40)], w, -0.2)
    for i in range(46):                                    # dentelli e ovoli sotto la cornice
        a = a0 + 0.03 + (math.pi - 2 * a0 - 0.06) * (i + 0.5) / 46
        (x, z), (xb, zb) = P(a, 0.045), P(a, 0.10)
        nastro(CF, [(x, z), (xb, zb)], 0.062, w, w + 0.27 + (0.07 if abs(x) < 0.95 else 0))
        x, z = P(a, 0.135)
        balla(CF, x, z, w + 0.315 + (0.07 if abs(x) < 0.95 else 0), 0.036, 5)
    # specchi triangolari ai lati, col bottone
    for s in LAT:
        t = spec(s, [(1.42, 7.24), (1.95, 7.24), (1.42, 7.62)])[::s]
        g = spec(s, [(1.47, 7.27), (1.84, 7.27), (1.47, 7.54)])[::s]
        anello(CO, g, t, [(0, w + 0.05), (0, w + 0.12), (1, w + 0.12), (1, w + 0.05)])
        balla(SF, s * 1.59, 7.36, w + 0.11, 0.055)


def tondo(D):
    """ghirlanda di rose col rilievo della Madonna, sei putti che la reggono."""
    w, z0 = W0, 6.87
    bordo = [(-1.36, 6.12), (1.36, 6.12), (1.36, 7.60), (1.0, 7.78), (0.5, 7.92), (0.0, 7.96), (-0.5, 7.92), (-1.0, 7.78), (-1.36, 7.60)]
    solido(CO, bordo, [], -0.1, w + 0.10)
    prisma(OM, [(x * 0.96, 6.86 + (z - 6.86) * 0.96) for x, z in bordo], w, w + 0.106)
    prisma(NI, giro(0, z0, 0.68, 0.68, 28), w, w + 0.17)
    scultura.tornito(CO, 0, z0, [(0.655, w + 0.05), (0.655, w + 0.27), (0.70, w + 0.33), (0.76, w + 0.36), (0.83, w + 0.33), (0.88, w + 0.24), (0.88, w + 0.05)], 32)
    posa(SC, D["madonna"], 0, z0 + 0.02, w + 0.17, 1.22, kz=1.26)
    for j, (r, n, e) in enumerate(((0.69, 22, 0.30), (0.77, 24, 0.35), (0.85, 26, 0.29))):
        for k in range(n):
            t = 2 * math.pi * (k + 0.5 * (j % 2)) / n
            x, z = r * math.cos(t), z0 + r * math.sin(t)
            if j == 1 and k % 3 == 0:                      # rosa: corolla e bottone
                for i in range(5):
                    u = 2 * math.pi * i / 5 + t
                    balla(SF, x + 0.052 * math.cos(u), z + 0.052 * math.sin(u), w + e + 0.01, 0.040, 5)
                balla(SF, x, z, w + e + 0.05, 0.034, 5)
            else:
                v = 1 if math.cos(t) > 0 else -1
                scaglia(SF, x, z, -math.sin(t) * v, math.cos(t) * v, 0.11, 0.17, w + e - 0.03, 0.075)
    for t, k in ((math.pi / 2, 1.0), (-math.pi / 2, 1.0), (0.0, 0.8), (math.pi, 0.8)):      # cartocci in croce
        ct, st = math.cos(t), math.sin(t)
        q = lambda a, b: (0.77 * ct + k * (a * ct - b * st), z0 + 0.77 * st + k * (a * st + b * ct))
        for s in LAT:
            nastro(CO, curvo([q(0.20, s * 0.03), q(0.10, s * 0.06), q(0.02, s * 0.12), q(-0.10, s * 0.16)], 3), 0.075 * k, w + 0.2, w + 0.44)
            balla(CO, *q(0.10, s * 0.15), w + 0.40, 0.055 * k)
        balla(CO, *q(-0.02, 0.0), w + 0.42, 0.06 * k)
    for s in LAT:
        posa(SC, D["putto"], s * 1.02, 7.30, w + 0.20, 1.0, -s, giro=s * 0.1)
        posa(SC, D["putto"], s * 1.14, 6.78, w + 0.20, 1.0, -s)
        posa(SC, D["putto"], s * 0.98, 6.27, w + 0.18, 0.92, -s, giro=s * 0.85)
        for x, z, k in ((1.24, 7.50, 0.45), (1.24, 6.22, 0.55), (0.55, 7.78, 0.5)):
            posa(SF, D["mazzo"], s * x, z, w + 0.12, k)
        for pts in ([(0.30, 7.86), (0.55, 7.90), (0.75, 7.72), (0.66, 7.62)], [(1.30, 7.02), (1.22, 7.10), (1.28, 7.24), (1.18, 7.34)], [(1.28, 6.56), (1.20, 6.48), (1.26, 6.38)], [(0.55, 6.18), (0.42, 6.24), (0.52, 6.30)]):
            nastro(SF, curvo(spec(s, pts), 3), 0.05, w + 0.08, w + 0.15)


def stemma(D):
    """scudo coronato fra i due angeli, sopra l'arco; sotto, la testa alata che fa da chiave."""
    w, d = W0, W0 + 0.20
    prisma(CO, [(-0.52, 8.04), (0.52, 8.04), (0.60, 8.74), (0.50, 9.39), (0.30, 9.56), (-0.30, 9.56), (-0.50, 9.39), (-0.60, 8.74)], -0.05, d + 0.06)
    prisma(SO, giro(0, 8.84, 0.47, 0.60, 20), d, d + 0.066)
    prisma(CO, giro(0, 8.84, 0.36, 0.48, 20), d, d + 0.10)
    anello(CO, giro(0, 8.84, 0.345, 0.465, 20), giro(0, 8.84, 0.42, 0.54, 20), [(0, d), (0, d + 0.14), (0.5, d + 0.17), (1, d + 0.14), (1, d)])
    prisma(SC, [(-0.10, 8.70), (0.10, 8.70), (0.115, 8.84), (0.0, 9.04), (-0.115, 8.84)], d, d + 0.16)      # la mitra fra le palme, tre stelle, la coroncina
    for k in range(5):
        nastro(SC, [(-0.10 + 0.05 * k, 8.58), (-0.13 + 0.065 * k, 8.68)], [0.045, 0.03], d, d + 0.17)
    box(SC, -0.12, 0.12, 8.55, 8.59, d, d + 0.17)
    for x, z in ((0.0, 9.16), (-0.18, 9.08), (0.18, 9.08)):
        for i in range(3):
            nastro(SC, [(x - 0.045 * math.cos(i * 1.047), z - 0.045 * math.sin(i * 1.047)), (x + 0.045 * math.cos(i * 1.047), z + 0.045 * math.sin(i * 1.047))], 0.024, d, d + 0.13)
    for s in LAT:
        S = lambda pts: spec(s, pts)
        nastro(SC, curvo(S([(0.15, 8.70), (0.22, 8.84), (0.20, 8.96)]), 2), [0.03, 0.05, 0.05, 0.05, 0.02], d, d + 0.13)
        for p, a, b in (([(0.12, 9.26), (0.28, 9.40), (0.46, 9.36), (0.54, 9.20), (0.50, 9.04)], 0.12, 0.22), ([(0.55, 8.98), (0.62, 8.82), (0.58, 8.64), (0.48, 8.54)], 0.11, 0.20), ([(0.56, 8.56), (0.52, 8.34), (0.36, 8.20), (0.16, 8.18)], 0.14, 0.22)):
            nastro(CO, curvo(S(p), 3), a, d - 0.1, d + b)
        for x, z, r, v in ((0.16, 9.20, 0.085, -1), (0.52, 9.00, 0.085, 1), (0.60, 8.60, 0.09, 1), (0.28, 8.64, 0.07, -1), (0.58, 8.26, 0.10, 1)):
            chiocciola(SF, s * x, z, r, d, d + 0.25, s * v, 1.3, 0.38)
        for k in range(5):
            balla(SF, s * (0.31 + 0.035 * k), 8.39 + 0.05 * k, d + 0.21, 0.035, 5)
        for k in range(6):                                 # fiori e foglie sul bordo di fuori
            a = 0.95 - 0.22 * k
            posa(SF, D["mazzo"], s * (0.60 + 0.03 * math.cos(3 * k)), 9.34 - 0.115 * k, d + 0.08, 0.26)
        # ali della chiave
        for k in range(7):
            t = k / 6
            nastro(SC, S([(0.10, 8.36 - 0.02 * k), (0.42 - 0.02 * k, 8.24 - 0.055 * k * 0.6), (0.78 - 0.055 * k, 8.10 - 0.035 * k)]), [0.06, 0.075, 0.03], d + 0.2, d + 0.36 - 0.012 * k)
    posa(SC, D["alata"], 0, 9.42, d + 0.10, 0.92)
    posa(SC, D["testa"], 0, 8.42, d + 0.40, 1.30)
    posa(SF, D["foglia"], 0, 8.20, d + 0.40, 0.34, 1, kz=-0.46)
    for z, r in ((9.64, 0.42), (9.72, 0.43)):
        lathe(SC, 0, d - 0.02, z, [(0.0, r - 0.03), (0.03, r), (0.06, r), (0.08, r - 0.03)], seg=18)
    lathe(OM, 0, d - 0.02, 9.72, [(0.0, 0.37), (0.10, 0.37)], seg=14)
    for k in range(12):
        a = 2 * math.pi * k / 12
        prima = volto(0.0, d - 0.02, a)
        if math.cos(a) > -0.4:
            posa(SF, D["foglia"], 0.0, 9.77, 0.37, 0.17, 1, kz=0.23)
        kit.frame[:] = prima
    lathe(ZO, 0, d - 0.06, 9.78, [(0.0, 0.22), (0.20, 0.17), (0.24, 0.30), (0.27, 0.38), (0.30, 0.34)], seg=9)      # la tegola messa sopra la corona
    for s in LAT:
        box(CO, *tra(s, 0.72, 1.45), 7.95, 8.08, -0.05, w + 0.34)
    posa(SC, D["angelo_libro"], 1.02, 8.11, w + 0.30, 1.0, 1)
    posa(SC, D["angelo_petto"], -1.02, 8.11, w + 0.30, 1.0, -1)


def diamanti():
    """pannello a punte di diamante dietro lo stemma."""
    w, x1, z0, z1 = W0, 2.29, 8.02, 11.45
    for s in LAT:
        for a, b, c, e in ((x1, x1 + 0.03, z0, 10.98), (2.05, x1 + 0.03, 10.98, 11.01)):
            box(CO, *tra(s, a, b), c, e, w - 0.05, w + 0.05)
        prisma(CO, spec(s, [(2.05, 10.98), (2.05, 11.45), (1.66, 11.45)] + [(2.05 - 0.40 * math.cos(a), 11.01 + 0.44 * math.sin(a)) for a in (1.35, 1.0, 0.65, 0.3, 0.0)][0:0] + [(1.70, 11.38), (1.82, 11.27), (1.93, 11.13), (1.99, 10.98)])[::s], w - 0.05, w + 0.06)
    box(CO, -2.05, 2.05, 11.45, 11.51, w - 0.05, w + 0.05)
    righe, colonne = 14, 14
    a, b = 2 * x1 / colonne, (z1 - z0) / righe
    v, f = [], []
    for j in range(righe):
        for i in range(-1, colonne):
            c, h = -x1 + (i + 0.5 + 0.5 * (j % 2)) * a, z0 + (j + 0.5) * b
            if abs(c) + a / 2 > x1 + 0.01 or (abs(c) < 0.45 and h < 10.0) or (h + b / 2 > 10.98 and abs(c) + a / 2 > 2.0 - 0.6 * max(0.0, h + b / 2 - 11.0)):
                continue
            o = len(v)
            v += [kit.P(c + p * a * 0.49, h + q * b * 0.48, w + 0.001) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(c, h, w + 0.085)]
            f += [[o, o + 1, o + 4], [o + 1, o + 2, o + 4], [o + 2, o + 3, o + 4], [o + 3, o, o + 4]]
    kit.add(CF, v, f)


# ---- secondo ordine ----------------------------------------------------------------------------------------------------------------------------------------------------
ZC2, ZT2 = 21.50, 23.45


def muro_alto():
    solido(MU, rett(-2.60, 2.60, 13.4, 23.2), [(arco_vano(0, 15.99, 18.80, 1.07, 18), None)], -0.75, U0)
    for s in LAT:
        solido(MU, rett(*tra(s, 3.66, 5.73), 13.4, 23.2), [(arco_vano(s * NA, 16.06, 18.37, 0.62), None)], -0.75, U1)
        box(MU, *tra(s, 6.70, 6.96), 13.4, 23.2, -1.2, -0.16)
        for a, b, d, f, e in ALTE:
            lesena(*tra(s, a, b), d, 15.0, 20.62, 16.87, 7)
            lesena(*tra(s, b, f), e, 15.0, 20.62, 16.87, 3)
            box(MU, *tra(s, a + 0.005, b), 13.4, 23.2, -0.75, d - 0.07)
            box(MU, *tra(s, b, f - 0.005), 13.4, 23.2, -0.75, e - 0.07)
            for x0, x1, q in ((a, b, d), (b, f, e)):
                x0, x1 = tra(s, x0, x1)
                corsa(LE, [(x0, -0.3), (x0, q), (x1, q), (x1, -0.3)], [(0.065, 14.78), (0.065, 14.90), (0.05, 14.92), (0.035, 14.94), (0.045, 14.96), (0.045, 14.99), (0.0, 15.03)], -0.2)
    pl = due(M2)
    corsa(OB, pl, [(0.09, ZT1 - 0.1), (0.09, 14.70), (0.05, 14.74), (0.05, 14.78), (0.0, 14.80)], -0.5)
    for s in LAT:
        x0, x1 = tra(s, 3.70, 5.69)
        corsa(CO, [(x0, U1), (x1, U1)], [(0.0, 20.50), (0.035, 20.53), (0.045, 20.59), (0.0, 20.62)], -0.1)


def capitelli_alti(D):
    for s in LAT:
        for a, b, d, f, e in ALTE:
            capitello(D, s * (a + b) / 2, b - a, d, 20.65, ZC2, True)
            capitello(D, s * (b + f) / 2, f - b, e, 20.65, ZC2, True, s)


def trabeazione_alta():
    pl = due(M2)
    corsa(CO, pl, [(0.0, ZC2), (0.02, 21.52), (0.02, 21.62), (0.0, 21.63), (0.04, 21.86), (0.07, 21.88), (0.03, 21.90), (0.04, 22.04), (0.06, 22.05), (0.06, 22.10), (0.11, 22.16), (0.12, 22.20), (0.12, 22.23), (0.0, 22.28)], -0.6)
    corsa(MU, pl, [(0.0, 22.26), (0.0, 22.86)], -0.6)
    corsa(CO, pl, [(0.0, 22.78), (0.03, 22.80), (0.03, 22.99), (0.14, 23.0), (0.15, 23.02), (0.27, 23.10), (0.46, 23.105), (0.46, 23.23), (0.49, 23.24), (0.51, 23.28), (0.59, 23.36), (0.62, 23.40)], -0.6)
    corsa(SP, pl, [(0.61, 23.395), (0.635, 23.40), (0.63, 23.44), (0.45, ZT2)], -1.0)
    corsa(OM, pl, [(0.005, 21.635), (0.034, 21.85)], -0.1)
    corsa(OM, pl, [(0.028, 22.805), (0.036, 22.985)], -0.1)
    corsa(OM, pl, [(0.156, 23.025), (0.262, 23.095)], -0.05)
    cornice_foglie(CF, pl, 0.015, 21.635, 21.875, 0.115, 0.125)
    fila(pl, 0.03, 0.205, dente(CF, 22.815, 22.985, 0.10, 0.60))
    fila(pl, 0.06, 0.075, dente(CF, 22.06, 22.095, 0.03, 0.6))
    cornice_foglie(CF, pl, 0.17, 23.02, 23.108, 0.16, 0.115)
    lontana(CO, rett(-6.9, 6.9, 22.81, 22.99), 0.0, 0.09)


def nicchia_alta(D, s):
    c, w = s * NA, U1
    X = lambda q, a: c + q * a
    anello(CO, rett(c - 0.87, c + 0.87, 14.98, 20.38), rett(c - 0.91, c + 0.91, 14.94, 20.42), [(0, w - 0.03), (0, w + 0.020), (1, w + 0.020), (1, w - 0.03)])
    conca(NI, CO, c, 0.62, 16.06, 18.37, 0.44, w)
    orlo = [(c + 0.585 * math.cos(math.pi * k / 40), 18.37 + 0.585 * math.sin(math.pi * k / 40)) for k in range(41)]
    nastro(CO, orlo, [0.095 + 0.030 * math.cos(math.pi * k / 2) for k in range(41)], w - 0.10, w + 0.02)
    # cornice: fondo scuro, catena di foglie e fiori ai lati, ghirlanda attorno all'arco
    for q in LAT:
        box(CO, *sorted((X(q, 0.64), X(q, 0.99))), 15.80, 18.55, w - 0.05, w + 0.05)
        box(OM, *sorted((X(q, 0.73), X(q, 0.955))), 15.96, 18.50, w, w + 0.056)
        for k in range(20):
            box(CF, *sorted((X(q, 0.645), X(q, 0.685))), 16.10 + 0.12 * k, 16.17 + 0.12 * k, w, w + 0.075)
        for z0, z1 in ((15.99, 17.12), (17.30, 18.42)):
            for k in range(8):
                z, t = z0 + (z1 - z0) * (k + 0.5) / 8, k / 7
                for u in LAT:
                    scaglia(SF, X(q, 0.845 + u * 0.052), z, u * 0.45, 0.9 if z0 > 17 else -0.9, 0.095, 0.17, w + 0.05, 0.07)
                balla(SF, X(q, 0.845), z - 0.03, w + 0.10, 0.035, 5)
        chiocciola(SF, X(q, 0.87), 17.21, 0.075, w, w + 0.15, q, 1.2, 0.40)
        nastro(SF, curvo([(X(q, 0.62), 19.10), (X(q, 0.74), 19.02), (X(q, 0.80), 18.80), (X(q, 0.90), 18.62), (X(q, 1.0), 18.66)], 3), 0.09, w - 0.02, w + 0.09)
        chiocciola(SF, X(q, 0.93), 18.72, 0.075, w, w + 0.12, q, 1.2, 0.38)
        lungo(SF, [(c + q * 0.775 * math.cos(a), 18.37 + 0.775 * math.sin(a)) for a in (0.10 + 0.245 * k for k in range(7))], 0.125, 0.19, 0.17, w + 0.05, 0.09)
    arco(CO, c, 18.37, 0.89, 0.89, 0.26, w - 0.05, w + 0.05, 20)
    arco(OM, c, 18.37, 0.87, 0.87, 0.19, w, w + 0.056, 20)
    for k in range(17):
        a = math.pi * (k + 0.5) / 17
        nastro(CF, [(c + r * math.cos(a), 18.37 + r * math.sin(a)) for r in (0.635, 0.675)], 0.055, w, w + 0.075)
    lontana(CO, rett(c - 1.0, c - 0.64, 15.7, 18.5), w, w + 0.10)
    lontana(CO, rett(c + 0.64, c + 1.0, 15.7, 18.5), w, w + 0.10)
    lontana(CO, [(c + 0.90 * math.cos(a), 18.37 + 0.90 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))] + [(c + 0.66 * math.cos(a), 18.37 + 0.66 * math.sin(a)) for a in (math.pi * k / 10 for k in range(10, -1, -1))], w, w + 0.12)
    # davanzale: ghirlanda che va verso il mezzo, due riccioli, listello
    box(CO, c - 0.99, c + 0.99, 15.79, 16.07, w - 0.6, w + 0.06)
    box(OM, c - 0.94, c + 0.94, 15.84, 16.0, w, w + 0.066)
    for q in LAT:
        lungo(SF, [(X(q, 0.96), 15.92), (X(q, 0.18), 15.92)], 0.115, 0.17, 0.15, w + 0.06, 0.09)
        chiocciola(SF, X(q, 0.085), 15.95, 0.095, w, w + 0.20, q, 1.3, 0.4)
    corsa(CO, [(c - 1.0, w - 0.05), (c - 1.0, w + 0.05), (c + 1.0, w + 0.05), (c + 1.0, w - 0.05)], [(0.0, 15.70), (0.02, 15.715), (0.05, 15.76), (0.05, 15.79), (0.0, 15.80)], -0.1)
    # testina e santa
    posa(SC, D["alata"], c, 16.24, w + 0.08, 0.92)
    lastra(CO, [(c - 0.29, w - 0.35), (c - 0.29, w + 0.02), (c - 0.18, w + 0.14), (c + 0.18, w + 0.14), (c + 0.29, w + 0.02), (c + 0.29, w - 0.35)], 16.07, 16.54)
    posa(SC, D["santa1" if s < 0 else "santa2"], c, 16.52, w - 0.05, 1.10)
    arco(CO, c + 0.03, 18.27, 0.215, 0.215, 0.05, w - 0.12, w - 0.08, 18, 2 * math.pi)
    # sotto: volute, mazzi di frutta, vasetto e mensolina
    for q in LAT:
        kit.add(CO, *corona_disco(X(q, 0.74), 15.54, 0.15, w - 0.02, w + 0.06, 12))
        chiocciola(SF, X(q, 0.74), 15.54, 0.165, w - 0.02, w + 0.12, q, 1.6, 0.27)
        nastro(SF, curvo([(X(q, 0.62), 15.44), (X(q, 0.50), 15.36), (X(q, 0.32), 15.42), (X(q, 0.26), 15.60), (X(q, 0.38), 15.68)], 3), 0.07, w - 0.02, w + 0.09)
        nastro(CO, curvo([(X(q, 0.27), 15.66), (X(q, 0.22), 15.36), (X(q, 0.13), 15.16)], 3), 0.075, w - 0.02, w + 0.10)
        posa(SF, D["mazzo"], X(q, 0.50), 15.30, w + 0.02, 0.50)
        posa(SF, D["grappolo"], X(q, 0.50), 15.22, w + 0.02, 0.85)
        posa(SF, D["grappolo"], X(q, 0.80), 15.38, w + 0.01, 0.50)
        lontana(CO, [(X(q, 0.96), 15.70), (X(q, 0.92), 15.42), (X(q, 0.55), 15.0), (X(q, 0.25), 15.20), (X(q, 0.0), 15.10), (X(q, 0.0), 15.70)][::-q], w, w + 0.09)
    vasetto(c, 15.20, w + 0.07, 0.72)
    pm = [(c - 0.21, w - 0.05), (c - 0.21, w + 0.13), (c + 0.21, w + 0.13), (c + 0.21, w - 0.05)]
    corsa(CO, pm, [(-0.13, 14.86), (-0.08, 14.93), (0.0, 15.0), (0.04, 15.05), (0.05, 15.09), (0.05, 15.12), (0.0, 15.13)], -0.05)
    fila(pm, -0.08, 0.09, fogliolina(SF, 14.88, 15.02, 0.0, 0.09))
    # cimasa mistilinea coi due putti attorno al tondo
    linea = [(c - 0.99, 19.19), (c - 0.56, 19.19), (c - 0.40, 19.31), (c - 0.24, 19.42), (c + 0.24, 19.42), (c + 0.40, 19.31), (c + 0.56, 19.19), (c + 0.99, 19.19)]
    solido(CO, [(c - 0.95, 19.0), (c + 0.95, 19.0)] + [(x, z + 0.03) for x, z in linea[::-1]][0:8], [], w - 0.05, w + 0.04)
    sagoma(CO, linea, [(0.0, 0.05), (0.03, 0.07), (0.03, 0.11), (0.09, 0.13), (0.10, 0.19), (0.13, 0.23), (0.16, 0.25), (0.18, 0.25)], w, -0.1)
    sagoma(SP, linea, [(0.175, 0.245), (0.19, 0.25), (0.19, 0.1)], w, -0.1)
    lungo(CF, [(x, z + 0.06) for x, z in linea], 0.075, 0.05, 0.09, w + 0.10, 0.045)
    for q in LAT:
        lungo(SF, [(X(q, 0.42), 19.18), (X(q, 0.24), 19.29), (X(q, 0.04), 19.31)], 0.085, 0.085, 0.10, w + 0.03, 0.06)
        vasetto(X(q, 0.80), 19.40, w + 0.08, 0.60)
        posa(SC, D["putto"], X(q, 0.44), 19.93, w + 0.10, 0.86, -q)
        nastro(SF, curvo([(X(q, 0.10), 20.36), (X(q, 0.24), 20.36), (X(q, 0.36), 20.24), (X(q, 0.35), 20.10)], 3), 0.09, w - 0.02, w + 0.12)
        nastro(SF, curvo([(X(q, 0.35), 19.98), (X(q, 0.38), 19.80), (X(q, 0.26), 19.68), (X(q, 0.14), 19.68)], 3), 0.08, w - 0.02, w + 0.12)
        chiocciola(SF, X(q, 0.10), 20.42, 0.075, w, w + 0.14, q, 1.2, 0.4)
        lontana(SC, [(X(q, 0.30), 19.60), (X(q, 0.66), 19.62), (X(q, 0.60), 20.30), (X(q, 0.36), 20.30)][::q], w, w + 0.12)
        posa(SF, D["mazzo"], X(q, 0.60), 20.98, w + 0.02, 0.62, 1, kz=0.75)
        posa(SF, D["grappolo"], X(q, 0.60), 20.86, w + 0.03, 0.95)
        nastro(SF, curvo([(X(q, 0.18), 21.14), (X(q, 0.40), 21.10), (X(q, 0.62), 21.20), (X(q, 0.86), 21.34)], 3), 0.05, w - 0.01, w + 0.05)
        lontana(CO, [(X(q, 0.36), 21.10), (X(q, 0.60), 20.62), (X(q, 0.84), 21.10), (X(q, 0.60), 21.20)][::q], w, w + 0.10)
    prisma(CO, giro(c, 20.02, 0.30, 0.30, 20), w - 0.03, w + 0.07)
    arco(CO, c, 20.02, 0.335, 0.335, 0.055, w - 0.03, w + 0.12, 20, 2 * math.pi)
    for k in range(3):
        posa(SF, D["foglia"], c, 20.34 + 0.13 * k, w + 0.03, 0.26, 1, kz=0.24)
    posa(SF, D["leone"], c, 21.18, w + 0.05, 1.05)
    lontana(CO, [(c - 0.10, 20.36), (c + 0.10, 20.36), (c + 0.12, 20.85), (c + 0.24, 21.15), (c, 21.42), (c - 0.24, 21.15), (c - 0.12, 20.85)], w, w + 0.12)


def finestrone(D):
    w = U0
    # vetro e griglia di ferro col cerchio
    solido(VT, arco_vano(0, 15.95, 18.80, 1.10, 18), [], -0.36, -0.32)
    for x in (-0.76, -0.38, 0.0, 0.38, 0.76):
        z1 = 18.80 + math.sqrt(1.07 ** 2 - x * x)
        for a, b in (((15.99, 17.93), (18.71, z1)) if x == 0 else ((15.99, z1),)):
            box(FE, x - 0.018, x + 0.018, a, b, -0.33, -0.28)
    for z in (16.15, 16.58, 17.01, 17.44, 17.88, 18.31, 18.76, 19.30):
        h = 1.07 if z < 18.8 else math.sqrt(1.07 ** 2 - (z - 18.8) ** 2)
        for a, b in (((-h, -0.36), (0.36, h)) if abs(z - 18.31) < 0.1 else ((-h, h),)):
            box(FE, a, b, z - 0.018, z + 0.018, -0.33, -0.28)
    arco(FE, 0, 18.32, 0.375, 0.415, 0.04, -0.33, -0.27, 24, 2 * math.pi)
    # mostra di foglie
    for s in LAT:
        box(CO, *tra(s, 1.07, 1.33), 15.85, 18.80, -0.40, w + 0.05)
        box(OM, *tra(s, 1.10, 1.30), 15.99, 18.80, w, w + 0.056)
        for k in range(21):
            z = 16.07 + 0.133 * k
            for u in LAT:
                scaglia(SF, s * (1.20 + u * 0.05), z, s * u * 0.55, 0.83, 0.095, 0.155, w + 0.05, 0.065)
        for k in range(12):
            a = math.pi / 2 * (k + 0.5) / 12
            for u in LAT:
                r = 1.20 + u * 0.05
                t = a + s * 0 + math.pi / 2
                x, z, tx, tz = s * r * math.cos(a), 18.80 + r * math.sin(a), -s * math.sin(a), math.cos(a)
                ox, oz = s * math.cos(a) * u * 0.55, math.sin(a) * u * 0.55
                scaglia(SF, x, z, tx * 0.83 + ox, tz * 0.83 + oz, 0.095, 0.155, w + 0.05, 0.065)
    arco(CO, 0, 18.80, 1.33, 1.33, 0.26, -0.40, w + 0.05, 24)
    arco(OM, 0, 18.80, 1.30, 1.30, 0.20, w, w + 0.056, 24)
    arco(CO, 0, 18.80, 1.40, 1.40, 0.09, w - 0.05, w + 0.11, 24)
    lontana(CO, [(1.33 * math.cos(a), 18.80 + 1.33 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))] + [(-1.33, 15.85), (-1.07, 15.85)] + [(1.07 * math.cos(a), 18.80 + 1.07 * math.sin(a)) for a in (math.pi * k / 14 for k in range(14, -1, -1))] + [(1.07, 15.85), (1.33, 15.85)], w, w + 0.09)
    corsa(CO, [(-1.40, w), (1.40, w)], [(0.05, 15.76), (0.06, 15.80), (0.10, 15.84), (0.10, 15.94), (0.05, 15.97), (0.05, 16.0)], -0.5)
    lungo(CF, [(-1.28, 15.89), (1.28, 15.89)], 0.085, 0.09, 0.10, w + 0.09, 0.04)
    pl = [(-2.03, w - 0.05), (-2.03, w + 0.20), (-1.32, w + 0.20), (-1.32, w + 0.09), (1.32, w + 0.09), (1.32, w + 0.20), (2.03, w + 0.20), (2.03, w - 0.05)]
    corsa(CO, pl, [(-0.02, 15.66), (0.0, 15.68), (0.03, 15.72), (0.03, 15.77), (0.0, 15.79)], -0.1)
    for s in LAT:
        S = lambda pts: spec(s, pts)
        # pilastrino: plinto, fusto scanalato coi rosoni, capitello con la maschera, dado
        box(CO, *tra(s, 1.42, 1.88), 15.79, 16.24, w - 0.05, w + 0.20)
        box(CO, *tra(s, 1.40, 1.90), 16.20, 16.27, w - 0.05, w + 0.22)
        box(CO, *tra(s, 1.48, 1.82), 16.27, 19.36, w - 0.05, w + 0.11)
        box(CO, *tra(s, 1.86, 1.94), 16.27, 19.95, w - 0.05, w + 0.05)
        for k in range(5):
            box(LI, *tra(s, 1.495 + 0.068 * k, 1.53 + 0.068 * k), 16.30, 19.33, w, w + 0.135)
        for z, k in ((17.92, 1.0), (19.16, 0.7), (16.48, 0.6)):
            for i in range(6):
                balla(SF, s * 1.65 + 0.06 * k * math.cos(i * 1.047), z + 0.06 * k * math.sin(i * 1.047), w + 0.15, 0.040 * k + 0.008, 5)
            balla(SF, s * 1.65, z, w + 0.18, 0.04 * k, 5)
            for v in LAT:
                for q in LAT:
                    nastro(SF, [(s * 1.65 + q * 0.03, z + v * 0.09 * k), (s * 1.65 + q * 0.10, z + v * 0.22 * k), (s * 1.65 + q * 0.03, z + v * 0.36 * k)], [0.05, 0.06, 0.02], w + 0.1, w + 0.17)
        prisma(OM, S([(1.48, 19.38), (1.82, 19.38), (1.90, 19.90), (1.40, 19.90)])[::s], w, w + 0.125)
        posa(SC, D["testa"], s * 1.65, 19.74, w + 0.12, 0.78)
        for q in LAT:
            chiocciola(SF, s * 1.65 + q * 0.17, 19.52, 0.085, w, w + 0.20, q, 1.3, 0.38)
            posa(SF, D["foglia"], s * 1.65 + q * 0.20, 19.62, w + 0.06, 0.18, 1, kz=0.30)
            nastro(SF, [(s * 1.65 + q * 0.02, 19.40), (s * 1.65 + q * 0.09, 19.46), (s * 1.65 + q * 0.08, 19.56)], 0.05, w + 0.1, w + 0.18)
        corsa(CO, [(tra(s, 1.40, 1.90)[0], w - 0.05), (tra(s, 1.40, 1.90)[0], w + 0.13), (tra(s, 1.40, 1.90)[1], w + 0.13), (tra(s, 1.40, 1.90)[1], w - 0.05)], [(0.0, 19.89), (0.03, 19.91), (0.05, 19.94), (0.0, 19.96)], -0.1)
        box(CO, *tra(s, 1.46, 1.84), 19.95, 20.26, w - 0.05, w + 0.12)
        lontana(CO, rett(*tra(s, 1.42, 1.88), 19.38, 19.95), w, w + 0.16)
        # spicchio di fogliame fra arco e pilastrino
        prisma(OM, S([(1.36, 19.42), (1.36, 20.10), (0.74, 20.10)])[::s], w - 0.02, w + 0.03)
        posa(SF, D["leone"], s * 1.20, 19.92, w + 0.03, 0.72)
        posa(SF, D["mazzo"], s * 1.29, 19.62, w + 0.02, 0.26)
        posa(SF, D["mazzo"], s * 0.92, 20.03, w + 0.02, 0.24)
        # trabeazione corta, col risvolto verso l'arco
        a, b = tra(s, 0.80, 1.86)
        q = [(a, w + 0.02), (a, w + 0.10), (1.44, w + 0.10), (1.44, w + 0.18), (b, w + 0.18), (b, w - 0.05)] if s > 0 else [(a, w - 0.05), (a, w + 0.18), (-1.44, w + 0.18), (-1.44, w + 0.10), (b, w + 0.10), (b, w + 0.02)]
        corsa(CO, q, [(0.0, 20.24), (0.02, 20.26), (0.02, 20.36), (0.09, 20.37), (0.10, 20.42), (0.17, 20.48), (0.19, 20.50), (0.19, 20.59), (0.23, 20.63), (0.24, 20.68)], -0.15)
        fila(q, 0.02, 0.085, dente(CF, 20.27, 20.36, 0.06))
        fila(q, 0.09, 0.11, fogliolina(CF, 20.385, 20.49, 0.0, 0.09))
        vasetto(s * 1.60, 20.68, w + 0.16, 1.45)
        # riccioli fra i vasi e l'arco
        nastro(SF, curvo(S([(1.16, 20.70), (1.22, 20.95), (1.14, 21.16), (0.98, 21.22), (0.86, 21.38), (0.80, 21.62)]), 4), [0.10, 0.13, 0.16, 0.19, 0.20, 0.21, 0.21, 0.20, 0.19, 0.18, 0.18, 0.18, 0.17, 0.16, 0.15, 0.14, 0.12, 0.10, 0.08, 0.06, 0.05], w - 0.02, w + 0.20)
        chiocciola(SF, s * 1.08, 20.92, 0.13, w, w + 0.24, -s, 1.4, 0.34)
        chiocciola(SF, s * 1.22, 21.50, 0.11, w, w + 0.20, s, 1.3, 0.36)
        nastro(SF, curvo(S([(1.20, 21.06), (1.32, 21.24), (1.30, 21.46), (1.18, 21.60)]), 3), 0.09, w - 0.02, w + 0.17)
        nastro(SF, S([(0.86, 21.40), (0.94, 21.56), (0.90, 21.70)]), [0.07, 0.10, 0.03], w - 0.02, w + 0.16)
        # cartoccio a fianco del pilastrino
        nastro(SF, curvo(S([(1.92, 18.30), (2.02, 18.20), (2.06, 18.02), (2.22, 17.90), (2.06, 17.78), (2.02, 17.60), (1.92, 17.50)]), 3), 0.075, w - 0.02, w + 0.08)
        chiocciola(SF, s * 2.00, 17.90, 0.085, w - 0.02, w + 0.10, s, 1.2, 0.36)
        nastro(SF, curvo(S([(1.92, 19.52), (2.05, 19.50), (2.12, 19.58)]), 2), 0.06, w - 0.02, w + 0.07)
        angolino(s * 2.36, 20.98, w, s, -1, 1.1)
        angolino(s * 2.36, 15.02, w, s, 1, 1.1)
        # mensola a conchiglia sotto il pilastrino
        prisma(CO, S([(1.36, 15.67), (1.96, 15.67), (1.90, 15.40), (1.62, 15.12), (1.40, 15.30)])[::s], w - 0.05, w + 0.06)
        for k in range(6):
            t = k / 5
            nastro(SF, curvo(S([(1.95 - 0.36 * t, 15.66), (1.90 - 0.33 * t, 15.40 - 0.02 * k), (1.72 - 0.20 * t, 15.18), (1.54 - 0.06 * t, 15.10)]), 2), [0.09, 0.085, 0.08, 0.07, 0.06, 0.05, 0.04], w, w + 0.20 - 0.018 * k)
        chiocciola(SF, s * 1.33, 15.46, 0.155, w - 0.02, w + 0.17, -s, 1.6, 0.28)
        for k in range(3):
            balla(SF, s * (1.68 - 0.09 * k), 15.04 - 0.02 * k, w + 0.08, 0.06, 5)
        lontana(CO, S([(1.22, 15.67), (1.98, 15.67), (1.90, 15.35), (1.62, 15.02), (1.40, 15.10), (1.20, 15.40)])[::s], w, w + 0.15)
        # nastri che scendono al pendaglio
        nastro(SF, curvo(S([(1.50, 15.12), (1.30, 15.30), (1.02, 15.42), (0.74, 15.44), (0.58, 15.30)]), 4), 0.085, w - 0.02, w + 0.10)
        chiocciola(SF, s * 0.66, 15.24, 0.13, w - 0.02, w + 0.14, -s, 1.5, 0.30)
        nastro(SF, curvo(S([(0.60, 15.50), (0.42, 15.44), (0.24, 15.24), (0.14, 14.98)]), 4), 0.10, w - 0.02, w + 0.11)
        lungo(CF, curvo(S([(1.12, 15.40), (0.92, 15.45), (0.76, 15.44)]), 3), 0.06, 0.05, 0.055, w + 0.09, 0.045)
        lungo(CF, curvo(S([(0.44, 15.44), (0.28, 15.28), (0.20, 15.12)]), 3), 0.06, 0.05, 0.055, w + 0.10, 0.045)
        nastro(SF, curvo(S([(0.05, 15.36), (0.14, 15.46), (0.08, 15.58)]), 3), 0.06, w - 0.02, w + 0.13)
        lontana(CO, S([(0.0, 15.60), (0.0, 14.95), (0.18, 14.95), (0.45, 15.34), (0.70, 15.14), (0.85, 15.38), (1.28, 15.22), (1.28, 15.44), (0.70, 15.52)])[::s], w, w + 0.10)
    vasetto(0, 14.98, w + 0.06, 0.62)
    corsa(CO, [(-0.18, w - 0.05), (-0.18, w + 0.12), (0.18, w + 0.12), (0.18, w - 0.05)], [(-0.02, 14.88), (0.02, 14.92), (0.03, 14.96), (0.0, 14.98)], -0.05)
    posa(SF, D["leone"], 0, 14.72, w + 0.03, 0.80, 1, kz=0.95)
    # conchiglia sotto un arco a mattoncini, vaso in cima
    zc = 20.36
    prisma(CO, [(0.86 * math.cos(a), zc + 0.80 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))], w - 0.05, w + 0.04)
    conchiglia(0, zc - 0.05, 0.64, w + 0.04, 0.11, 13)
    linea = [(0.86 * math.cos(a), zc + 0.80 * math.sin(a)) for a in (math.pi * (1 - k / 20) for k in range(21))]
    sagoma(CO, linea, [(-0.12, 0.05), (-0.11, 0.09), (0.0, 0.10), (0.02, 0.13), (0.10, 0.15), (0.11, 0.21), (0.17, 0.22), (0.25, 0.24), (0.31, 0.32), (0.34, 0.33)], w, -0.1)
    sagoma(SP, linea[3:-3], [(0.335, 0.325), (0.35, 0.33), (0.35, 0.2)], w, -0.1)
    for k in range(26):
        a = math.pi * (k + 0.5) / 26
        nastro(CF, [((0.86 + r) * math.cos(a), zc + (0.80 + r) * math.sin(a)) for r in (-0.10, -0.02)], 0.06, w, w + 0.125)
        balla(CF, (0.86 + 0.065) * math.cos(a), zc + (0.80 + 0.065) * math.sin(a), w + 0.16, 0.038, 5)
    box(CO, -0.24, 0.24, 21.42, 21.64, w - 0.05, w + 0.28)
    box(CO, -0.29, 0.29, 21.62, 21.68, w - 0.05, w + 0.32)
    vasetto(0, 21.68, w + 0.15, 1.45)


# ---- volute e vasi ai lati --------------------------------------------------------------------------------------------------------------------------------------------
def V(px, py):
    """punto letto sul ritaglio della foto di fronte (3 pixel del ritaglio = 1 della foto)."""
    return 6.83 + (px - 55) / 250, 13.55 + (1690 - py) / 232


def lati(D):
    d0, d1 = -0.62, -0.16
    piume = [V(*p) for p in ((55, 60), (120, 60), (140, 110), (165, 170), (185, 215), (190, 265), (185, 340), (180, 400), (160, 470), (130, 490), (125, 520), (55, 520))]
    banda = [V(*p) for p in ((150, 1045), (118, 1062), (112, 1130), (125, 1200), (160, 1270), (225, 1325), (320, 1350), (430, 1400), (560, 1370))]
    esterno = [V(*p) for p in ((55, 890), (55, 1330), (100, 1390), (180, 1450), (290, 1500), (420, 1500), (560, 1470))]
    for s in LAT:
        S = lambda pts: spec(s, pts)
        Q = lambda *pp: S([V(*p) for p in pp])
        # muretto di base e pilastro del vaso
        box(OB, *tra(s, 6.90, 9.72), ZT1 - 0.05, 14.36, -1.15, -0.10)
        prisma(CO, S(banda + esterno[::-1])[::s], d0, d1 - 0.05)
        nastro(SF, curvo(Q((205, 930), (110, 940), (82, 1050), (85, 1180), (115, 1300), (190, 1400), (300, 1465), (430, 1470), (570, 1425)), 3), 0.10, d0, d1 + 0.05)
        nastro(SF, curvo(Q((120, 1062), (110, 1150), (140, 1250), (210, 1330), (290, 1350)), 3), 0.055, d0, d1 + 0.03)
        lungo(SF, curvo(Q((92, 960), (92, 1080), (98, 1200), (130, 1300), (180, 1370)), 3), 0.10, 0.10, 0.12, d1 - 0.05, 0.075)
        lungo(SF, curvo(Q((390, 1450), (470, 1435), (580, 1395)), 3), 0.10, 0.10, 0.11, d1 - 0.05, 0.08)
        for p, r, v, e in (((160, 975), 0.235, 1, 0.08), ((330, 1400), 0.20, -1, 0.06), ((680, 1420), 0.30, 1, 0.10), ((755, 1322), 0.17, -1, 0.06)):
            (x, z), = Q(p)
            kit.add(CO, *corona_disco(x, z, r * 0.95, d0, d1, 14))
            chiocciola(SF, x, z, r, d0, d1 + e, s * v, 1.7, 0.27)
        kit.wedge(CO, *sorted((Q((165, 1400))[0][0], Q((280, 1400))[0][0])), [(d0, 14.40), (d0, 15.05), (d1 + 0.02, 15.05), (d1 + 0.12, 14.85), (d1 + 0.12, 14.60), (d1 + 0.02, 14.40)])
        for a, b in ((225, 1400), (225, 1365), (225, 1445)):
            balla(SF, Q((a, b))[0][0], V(a, b)[1], d1 + 0.12, 0.075 if b == 1400 else 0.05)
        for k in range(6):                                 # cresta di foglie e frutti lungo la gola
            (x, z), = Q((132 + 13 * k, 1172 + 25 * k))
            balla(SF, x, z, (d0 + d1) / 2 + 0.05, 0.075)
        # piede con i riccioli, dado, basetta
        X = lambda a, b: sorted((s * a, s * b))
        box(CO, *X(8.92, 9.55), 14.30, 15.40, d0 - 0.10, d1 - 0.02)
        corsa(CO, [(X(8.92, 9.55)[0], d0 - 0.1), (X(8.92, 9.55)[0], d1 - 0.02), (X(8.92, 9.55)[1], d1 - 0.02), (X(8.92, 9.55)[1], d0 - 0.1)], [(0.0, 15.32), (0.04, 15.34), (0.06, 15.40), (0.10, 15.44), (0.10, 15.50), (0.0, 15.52)], -0.3)
        nastro(SF, curvo(Q((640, 1290), (665, 1310), (700, 1290)), 3), 0.07, d1 - 0.05, d1 + 0.06)
        nastro(SF, Q((668, 1300), (668, 1360)), 0.10, d1 - 0.05, d1 + 0.07)
        vaso_grande(D, s * 9.20, 15.50, (d0 + d1) / 2 - 0.02, s)
        # arpia: ala, busto che si sporge, ghirlanda di frutta, foglie lungo lo spigolo
        prisma(CO, S(piume)[::s], d0 + 0.04, d1 - 0.12)
        prisma(CO, Q((55, 640), (150, 640), (165, 700), (135, 760), (130, 890), (55, 890))[::-s], d0, d1 - 0.08)
        posa(SC, D["arpia"], s * V(55, 300)[0], V(55, 300)[1], (d0 + d1) / 2, 1.0, s)
        for r_ in range(4):
            for k in range(4):
                (x, z), (xb, zb) = Q((78 + 26 * k + 6 * r_, 215 + 34 * r_ - 6 * k), (70 + 20 * k + 6 * r_, 290 + 34 * r_ - 6 * k))
                nastro(SF, [(x, z), ((x + xb) / 2 + s * 0.02, (z + zb) / 2), (xb, zb)], [0.075, 0.09, 0.035], d0, d1 + 0.045 - 0.018 * r_)
        for x, z, k in ((80, 560, 1.5), (135, 590, 1.7), (195, 555, 1.35), (215, 600, 1.2), (165, 650, 1.3), (90, 660, 1.3), (110, 520, 1.2)):
            (a, b), = Q((x, z))
            posa(SF, D["mazzo"], a, b, d1 - 0.10 - 0.03 * (k < 1.3), 0.42 * k)
            posa(SF, D["mazzo"], a, b, d0 + 0.10, 0.42 * k)
        for z in (85, 118):
            for x in (80, 112):
                balla(SF, Q((x, z))[0][0], V(x, z)[1], d1 - 0.12, 0.085)
        for k in range(6):
            (a, b), = Q((108, 700 + 32 * k))
            for u in LAT:
                scaglia(SF, a + u * 0.07, b, u * 0.5, 0.85, 0.12, 0.17, d1 - 0.09, 0.075)
        lontana(CO, S(piume)[::s], d0, d1)


def vaso_grande(D, x, z, d, s):
    """vaso con la testa alata e il gran mazzo a pigna; alto 3,5."""
    kit.wedge(CO, x - 0.26, x + 0.26, [(d - 0.26, z), (d + 0.26, z), (d + 0.20, z + 0.22), (d - 0.20, z + 0.22)])
    box(CO, x - 0.17, x + 0.17, z + 0.20, z + 0.42, d - 0.17, d + 0.17)
    lathe(CO, x, d, z + 0.40, [(0.0, 0.18), (0.06, 0.28), (0.20, 0.33), (0.34, 0.28), (0.40, 0.22), (0.46, 0.30), (0.56, 0.48), (0.70, 0.58), (0.84, 0.60), (0.96, 0.52), (1.04, 0.42), (1.10, 0.40), (1.35, 0.43), (1.48, 0.46), (1.52, 0.50), (1.58, 0.50), (1.60, 0.42), (1.62, 0.36)], seg=16)
    for i in range(12):
        a = 2 * math.pi * i / 12
        prima = volto(x, d, a)
        posa(SF, D["foglia"], 0.0, z + 0.44, 0.24, 0.17, 1, kz=0.32)
        for k in LAT:
            tube(SF, (k * 0.055, z + 0.90, 0.36), (k * 0.075, z + 1.14, 0.575), 0.040, 0.055, seg=4)
        kit.frame[:] = prima
    posa(SC, D["testa"], x, z + 1.52, d + 0.40, 1.0)
    for q in LAT:
        for k in range(6):
            nastro(SF, curvo([(x + q * 0.12, z + 1.40 - 0.045 * k), (x + q * (0.34 - 0.01 * k), z + 1.46 - 0.06 * k), (x + q * (0.56 - 0.035 * k), z + 1.36 - 0.075 * k)], 2), [0.05, 0.07, 0.075, 0.06, 0.03], d + 0.18 + 0.02 * k, d + 0.42 + 0.02 * k)
    scultura.mazzo(SC, ([tuple(0.24 * a for a in p) for p in D["foglia"][0]], D["foglia"][1]), x, d, z + 1.95, z + 3.62, 0.58, 3 + s, -0.6, 0.100)
    lathe(SC, x, d, z + 1.90, [(0.0, 0.40), (0.20, 0.50)], seg=10)
    lontano_tornito(SC, x, d, [(z + 1.95, 0.42), (z + 2.5, 0.62), (z + 3.1, 0.48), (z + 3.68, 0.10)], 8)
    lontano_tornito(CO, x, d, [(z + 0.40, 0.2), (z + 0.95, 0.40), (z + 1.25, 0.60), (z + 1.45, 0.42), (z + 1.98, 0.48)], 8)


# ---- coronamento -----------------------------------------------------------------------------------------------------------------------------------------------------------
def K(px, py):
    """punto letto sul ritaglio della cima (orecchie e obelischi)."""
    return (1320 - px) / 184, 25.45 + (1230 - py) / 177


DT = -0.80                                                 # filo del corpo alto


def timpano_curvo():
    R, zc = 6.66, 17.50
    P = lambda a, k=0.0: ((R + k) * math.cos(a), zc + (R + k) * math.sin(a))
    a0 = math.asin((23.44 - zc) / (R + 0.42))
    linea = [P(math.pi - a0 - (math.pi - 2 * a0) * i / 26) for i in range(27)]
    prof = [(0.0, 0.06), (0.03, 0.08), (0.04, 0.12), (0.13, 0.13), (0.14, 0.20), (0.20, 0.30), (0.21, 0.44), (0.32, 0.46), (0.36, 0.50), (0.44, 0.60), (0.48, 0.62)]
    sagoma(CO, linea, prof, U0, -0.5)
    sagoma(SP, linea, [(0.475, 0.615), (0.50, 0.625), (0.50, 0.2)], U0, -0.5)
    sagoma(OM, linea[1:-1], [(0.046, 0.128), (0.128, 0.135)], U0, 0.0)
    mezzo = [p for p in linea if abs(p[0]) < 1.0]
    sagoma(OM, mezzo, [(0.042, 0.228), (0.124, 0.235)], U0, 0.0)
    sagoma(CO, mezzo, [(h - 0.004, e + 0.10) for h, e in prof], U0, -0.5)
    sagoma(SP, mezzo, [(0.471, 0.715), (0.50, 0.725), (0.51, 0.3)], U0, -0.5)
    n = 40
    for i in range(n):
        a = a0 + (math.pi - 2 * a0) * (i + 0.5) / n
        x = P(a)[0]
        e = 0.10 if abs(x) < 1.0 else 0.0
        if P(a, 0.05)[1] < 23.50:
            continue
        nastro(CF, [P(a, 0.045), P(a, 0.135)], 0.105, U0, U0 + 0.20 + e)
        balla(CF, *P(a, 0.175), U0 + 0.27 + e, 0.042, 5)
    solido(MU, [(-3.6, 23.40)] + [(3.6, 23.40)] + [P(a0 + 0.05 + (math.pi - 2 * a0 - 0.1) * i / 16, 0.10) for i in range(17)], [], -0.6, U0 + 0.05)
    # mensola in mezzo e girali ai lati
    kit.wedge(CO, -0.16, 0.16, [(U0, 24.12), (U0, 23.50), (U0 + 0.12, 23.50), (U0 + 0.14, 23.75), (U0 + 0.24, 24.0), (U0 + 0.24, 24.12)])
    for x in (-0.11, -0.037, 0.037, 0.11):
        box(CF, x - 0.022, x + 0.022, 23.52, 24.05, U0, U0 + 0.27)
    for s in LAT:
        for c, r, v in ((0.42, 0.17, 1), (0.85, 0.15, -1), (1.25, 0.13, 1), (1.62, 0.10, -1)):
            chiocciola(CF, s * c, 23.50 + r + 0.02, r, U0, U0 + 0.13, s * v, 1.4, 0.32)
        nastro(CF, curvo(spec(s, [(0.22, 23.55), (0.62, 23.90), (1.05, 23.56), (1.45, 23.74), (1.95, 23.52)]), 4), 0.06, U0, U0 + 0.11)
        lontana(CO, spec(s, [(0.22, 23.48), (1.9, 23.48), (1.0, 23.78), (0.22, 23.88)])[::s], U0, U0 + 0.08)


def attico(D):
    for s in LAT:
        box(MU, *tra(s, 2.4, 6.40), 23.40, 25.22, -1.2, -0.36)
        box(OB, *tra(s, 2.4, 6.45), 23.40, 23.86, -1.2, -0.31)
        box(MU, *tra(s, 5.84, 6.38), 23.40, 25.20, -1.2, -0.28)
        a, b = tra(s, 2.4, 6.38)
        q = [(a, -0.36), (5.84, -0.36), (5.84, -0.28), (6.38, -0.28), (6.38, -1.2)] if s > 0 else [(-6.38, -1.2), (-6.38, -0.28), (-5.84, -0.28), (-5.84, -0.36), (b, -0.36)]
        corsa(CO, q, [(0.0, 25.10), (0.02, 25.12), (0.03, 25.18), (0.08, 25.23), (0.09, 25.27)], -0.5)
        corsa(SP, q, [(0.085, 25.265), (0.10, 25.27), (0.10, 25.32), (0.0, 25.34)], -0.75)
        # obelisco con la palla
        x, d = s * 6.11, -0.62
        v = []
        for z, r in ((25.33, 0.26), (25.45, 0.26), (27.42, 0.115)):
            v += [kit.P(x + a_ * r, z, d + b_ * r) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        kit.add(OB, v, [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for j in (0, 1) for k in range(4)] + [[8, 9, 10, 11], [3, 2, 1, 0]])
        lathe(OB, x, d, 27.40, [(0.0, 0.10), (0.05, 0.06), (0.11, 0.05)] + [(0.27 + 0.165 * math.sin(a), 0.165 * math.cos(a)) for a in (-1.1, -0.65, -0.2, 0.25, 0.7, 1.15)] + [(0.435, 0.01)], seg=12)
        # ricciolo in piedi accanto al plinto
        S = lambda pts: spec(s, pts)
        nastro(SF, curvo(S([(6.45, 24.50), (6.60, 24.72), (6.56, 24.40), (6.62, 24.10), (6.86, 24.05), (6.98, 24.22), (6.86, 24.34)]), 4), 0.13, -0.95, -0.42)
        prisma(CO, S([(6.40, 23.44), (7.0, 23.44), (6.98, 23.92), (6.72, 23.96), (6.52, 24.30), (6.40, 24.30)])[::s], -0.95, -0.50)
        orecchia(D, s)


def orecchia(D, s):
    """grande cartoccio a conchiglia fra obelisco e corpo alto."""
    Q = lambda pp: [(s * K(*p)[0], K(*p)[1]) for p in pp]
    d0, d1 = -1.08, -0.72
    sag = [(395, 1240), (362, 1180), (343, 1110), (337, 1010), (355, 950), (400, 918), (450, 912), (495, 935), (502, 1035), (545, 1045), (590, 1025), (625, 990), (655, 988), (655, 1240)]
    prisma(CO, Q(sag)[::-s], d0, d1)
    lungo(SF, curvo(Q([(385, 1215), (352, 1100), (350, 1000), (380, 935), (440, 920), (492, 950)]), 4), 0.13, 0.17, 0.20, d1 - 0.02, 0.10)
    nastro(CO, curvo(Q([(495, 1035), (440, 960), (400, 985), (385, 1060), (410, 1160), (450, 1200)]), 4), 0.07, d1 - 0.05, d1 + 0.06)
    nastro(SF, curvo(Q([(425, 1000), (450, 1040), (520, 1060), (590, 1050), (650, 1000)]), 4), 0.11, d1 - 0.05, d1 + 0.10)
    prisma(SO, Q([(425, 1040), (520, 1080), (620, 1070), (600, 1130), (580, 1190), (500, 1190), (440, 1110)])[::-s], d1 - 0.03, d1 + 0.008)
    for j in range(5):
        for k in range(8):
            (x, z), = Q([(440 + 24 * k + 12 * (j % 2), 1082 + 22 * j)])
            if abs(440 + 24 * k - 538) > 30 and 440 + 24 * k > 420 + 14 * j and 440 + 24 * k < 625 - 10 * j:
                balla(CF, x, z, d1 + 0.012, 0.045, 5)
    (x, z), = Q([(538, 1120)])
    posa(SC, D["testa"], x, z, d1 + 0.02, 1.25)
    posa(SF, D["foglia"], x, z - 0.42, d1 + 0.0, 0.30, 1, kz=0.26)


def corpo_alto(D):
    d = DT
    box(MU, -3.62, 3.62, 25.0, 29.9, -1.9, d - 0.05)
    for s in LAT:
        S = lambda pts: spec(s, pts)
        with arretra(d):
            lesena(*tra(s, 2.74, 3.30), 0.06, 25.35, 28.42, 26.9, 5)
        box(MU, *tra(s, 3.28, 3.62), 25.0, 29.4, -1.9, d - 0.02)
        corsa(CO, [(tra(s, 2.74, 3.30)[0], d), (tra(s, 2.74, 3.30)[0], d + 0.06), (tra(s, 2.74, 3.30)[1], d + 0.06), (tra(s, 2.74, 3.30)[1], d)], [(0.0, 28.34), (0.03, 28.36), (0.03, 28.42), (0.0, 28.44), (0.0, 28.70)], -0.1)
        fila([(tra(s, 2.74, 3.30)[0], d + 0.06), (tra(s, 2.74, 3.30)[1], d + 0.06)], 0.0, 0.112, fogliolina(SF, 28.44, 28.72, 0.0, 0.10))
        # riquadro coi rilievi a scaglie
        for x0, x1, z0, z1 in ((1.08, 1.16, 27.55, 28.25), (2.36, 2.44, 25.3, 28.25), (1.08, 2.44, 28.17, 28.25)):
            box(CO, *tra(s, x0, x1), z0, z1, d - 0.06, d + 0.03)
        box(SO, *tra(s, 1.46, 1.98), 26.25, 27.67, d - 0.06, d - 0.044)
        for j in range(12):
            for k in range(5):
                balla(CF, s * (1.53 + 0.095 * k + 0.045 * (j % 2)), 26.31 + 0.115 * j, d - 0.035, 0.050, 6)
        lontana(CO, rett(*tra(s, 1.46, 1.98), 26.25, 27.67), d - 0.06, d - 0.02)
        # cartoccio tondo attorno al vaso
        nastro(CO, curvo(S([(0.95, 27.50), (1.14, 27.66), (1.26, 27.50), (1.06, 27.30), (0.98, 27.22), (1.24, 27.02), (1.36, 26.70), (1.26, 26.36), (0.98, 26.14), (0.76, 26.06)]), 4), 0.085, d - 0.06, d + 0.05)
        prisma(CO, S([(0.0, 25.4), (1.75, 25.4), (1.35, 25.95), (1.0, 26.06), (0.0, 26.1)])[::s], d - 0.06, d + 0.03)
        # vasetto su mensolina davanti alla lesena, cartoccio sul fianco
        box(CO, *tra(s, 2.80, 3.24), 25.68, 25.80, d, d + 0.34)
        kit.wedge(CO, *tra(s, 2.86, 3.18), [(d, 25.69), (d, 25.45), (d + 0.10, 25.45), (d + 0.28, 25.69)])
        vasetto(s * 3.02, 25.80, d + 0.18, 1.35)
        lontano_tornito(CO, s * 3.02, d + 0.18, [(25.8, 0.2), (26.2, 0.27), (26.75, 0.04)], 6)
        posa(SC, D["testa"], s * 3.02, 26.22, d + 0.34, 0.62)
        kit.add(CO, *corona_disco(s * 3.86, 27.95, 0.27, d - 0.75, d - 0.15, 14))
        chiocciola(SF, s * 3.86, 27.95, 0.29, d - 0.75, d - 0.08, s, 1.7, 0.27)
        nastro(SF, curvo(S([(3.62, 28.18), (3.90, 28.24), (3.98, 28.44), (3.84, 28.52)]), 3), 0.10, d - 0.70, d - 0.12)
        prisma(CO, S([(3.60, 27.65), (3.86, 27.68), (3.86, 28.2), (3.60, 28.2)])[::s], d - 0.75, d - 0.16)
    # trabeazione con le foglie, cornicione coi risalti sopra le lesene
    pl = due([(2.70, d), (2.70, d + 0.06), (3.34, d + 0.06), (3.34, d), (3.62, d), (3.62, -1.9)])
    corsa(CO, pl, [(0.0, 28.70), (0.02, 28.71), (0.05, 28.90), (0.08, 28.92), (0.03, 28.94), (0.04, 29.02), (0.0, 29.04), (0.0, 29.45)], -0.4)
    fila(pl, 0.02, 0.15, fogliolina(CF, 28.71, 28.92, 0.0, 0.10))
    corsa(CO, pl, [(0.0, 29.400), (0.03, 29.413), (0.03, 29.562), (0.12, 29.576), (0.20, 29.670), (0.34, 29.683), (0.34, 29.819), (0.37, 29.846), (0.44, 29.953), (0.46, 30.008)], -0.5)
    corsa(SP, pl, [(0.455, 30.001), (0.475, 30.008), (0.47, 30.062), (0.3, 30.075)], -1.0)
    corsa(OM, pl, [(0.028, 29.420), (0.034, 29.555)], -0.1)
    fila(pl, 0.03, 0.155, dente(CF, 29.427, 29.555, 0.085))
    fila(pl, 0.12, 0.17, fogliolina(CF, 29.582, 29.683, 0.0, 0.13))
    # gran vaso baccellato coi busti
    x, e = 0.0, d + 0.42
    kit.wedge(CO, -0.48, 0.48, [(d, 24.9), (d + 0.70, 24.9), (d + 0.72, 25.70), (d + 0.66, 25.75), (d + 0.80, 25.92), (d + 0.80, 26.0), (d, 26.06)])
    lathe(CO, x, e, 26.05, [(0.0, 0.36), (0.08, 0.36), (0.12, 0.30), (0.26, 0.20), (0.36, 0.18), (0.40, 0.23), (0.44, 0.24), (0.47, 0.30), (0.55, 0.42), (0.68, 0.50), (0.82, 0.52), (0.92, 0.50), (0.99, 0.48), (1.02, 0.50), (1.10, 0.50), (1.12, 0.40), (1.5, 0.30)], seg=20)
    for i in range(16):
        a = 2 * math.pi * i / 16
        if math.cos(a) < -0.5:
            continue
        prima = volto(x, e, a)
        for (z0, r0, a0), (z1, r1, a1) in zip(((26.50, 0.26, 0.040), (26.61, 0.42, 0.075), (26.78, 0.505, 0.098), (26.94, 0.47, 0.070)), ((26.61, 0.42, 0.075), (26.78, 0.505, 0.098), (26.94, 0.47, 0.070), (27.02, 0.44, 0.03))):
            tube(SF, (0, z0, r0), (0, z1, r1), a0, a1, seg=6)
        kit.frame[:] = prima
    for i, (a, h, k) in enumerate(((0.0, 27.78, 1.45), (-1.25, 27.50, 1.35), (1.25, 27.50, 1.35))):
        prima = volto(x, e, a)
        r = 0.34 if i == 0 else 0.50
        posa(SC, D["testa"], 0.0, h, r, k)
        for q in LAT:
            nastro(SF, curvo([(q * 0.12, h - 0.16), (q * 0.24, h - 0.30), (q * 0.12, h - 0.44)], 2), 0.10, r - 0.10, r + 0.06)
        posa(SF, D["foglia"], 0.0, h - 0.52, r - 0.02, 0.34, 1, kz=0.32)
        kit.frame[:] = prima
    for z, r, n in ((27.95, 0.17, 7), (28.08, 0.12, 6), (28.20, 0.05, 4)):
        for k in range(n):
            t = 2 * math.pi * (k + 0.3 * n) / n
            balla(SF, r * math.cos(t), z, e + 0.12 + r * math.sin(t), 0.085, 5)
    lathe(SC, 0, e + 0.05, 27.2, [(0.0, 0.42), (0.35, 0.30), (0.85, 0.20)], seg=8)
    lontano_tornito(CO, 0, e, [(26.05, 0.34), (26.4, 0.2), (26.75, 0.62), (27.2, 0.55), (27.7, 0.60), (28.25, 0.12)], 8)
    with quota(TZ + 0.04), arretra(0.34):              # il cartiglio passa davanti al cornicione
        cimasa(D)
    with quota(TZ + 0.24):
        for s in LAT:
            sfera(s * 3.02)


def sfera(x):
    """dado sul cornicione con la sfera di pietra."""
    d = DT
    box(CO, x - 0.33, x + 0.33, 29.80, 29.88, d - 0.40, d + 0.26)
    box(CO, x - 0.25, x + 0.25, 29.86, 30.22, d - 0.32, d + 0.18)
    corsa(CO, [(x - 0.25, d - 0.3), (x - 0.25, d + 0.18), (x + 0.25, d + 0.18), (x + 0.25, d - 0.3)], [(0.0, 30.18), (0.03, 30.20), (0.06, 30.25), (0.0, 30.30)], -0.2)
    lathe(OB, x, d - 0.07, 30.28, [(0.0, 0.25), (0.06, 0.26), (0.13, 0.19), (0.20, 0.15), (0.26, 0.19)] + [(0.52 + 0.29 * math.sin(a), 0.29 * math.cos(a)) for a in (-0.80, -0.45, -0.1, 0.25, 0.6, 0.95, 1.3)] + [(0.83, 0.03), (0.90, 0.02)], seg=14)
    tube(FE, (x + 0.26, 30.80, d - 0.07), (x + 0.40, 30.84, d - 0.07), 0.03, 0.045, seg=5)
    lungo(SF, [(x - 0.18, 30.04), (x + 0.18, 30.04)], 0.12, 0.12, 0.13, d + 0.17, 0.05)


def cimasa(D):
    """gran cartiglio in cima, con la testina alata, le volute a conchiglia e il dado col mazzo; ai capi due dadi con le sfere."""
    d = DT
    f = d + 0.30
    prisma(CO, [(-1.22, 29.2), (1.22, 29.2), (1.22, 30.55), (0.80, 30.66), (0.70, 31.06), (-0.70, 31.06), (-0.80, 30.66), (-1.22, 30.55)], d - 0.75, d + 0.10)
    prisma(CO, giro(0, 29.86, 0.90, 0.92, 26), d - 0.4, f)
    prisma(SO, giro(0, 29.90, 0.74, 0.76, 26), d, f + 0.006)
    prisma(CO, giro(0, 29.92, 0.66, 0.68, 26), d, f + 0.03)
    anello(CO, giro(0, 29.92, 0.64, 0.66, 26), giro(0, 29.90, 0.76, 0.78, 26), [(0, f), (0, f + 0.07), (0.5, f + 0.10), (1, f + 0.07), (1, f)])
    corsa(CO, [(-0.60, d - 0.35), (-0.60, d + 0.10), (0.60, d + 0.10), (0.60, d - 0.35)], [(0.02, 31.0), (0.0, 31.04), (0.0, 31.44), (0.03, 31.46), (0.03, 31.54), (0.08, 31.58), (0.12, 31.64), (0.12, 31.70), (0.0, 31.72)], -0.25)
    box(CO, -0.58, 0.58, 31.0, 31.71, d - 0.33, d)
    lathe(SC, 0, d - 0.12, 31.67, [(0.0, 0.30), (0.12, 0.40), (0.24, 0.28)], seg=9)
    for z, r, n in ((31.80, 0.36, 10), (31.96, 0.27, 8), (32.10, 0.13, 5)):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (n % 4)) / n
            balla(SF, r * math.cos(a), z, d - 0.12 + r * math.sin(a), 0.115, 6)
    for s in LAT:
        S = lambda pts: spec(s, pts)
        for p, a in (([(0.10, 30.62), (0.34, 30.76), (0.66, 30.66), (0.86, 30.40), (0.95, 30.10)], 0.15), ([(0.92, 30.06), (0.88, 29.62), (0.66, 29.26), (0.40, 29.10)], 0.15)):
            nastro(CO, curvo(S(p), 4), a, d, f + 0.10)
        chiocciola(SF, s * 0.14, 30.56, 0.115, f - 0.1, f + 0.13, -s, 1.4, 0.36)
        chiocciola(SF, s * 0.66, 29.10, 0.17, f - 0.2, f + 0.12, s, 1.5, 0.34)
        chiocciola(SF, s * 1.0, 30.62, 0.17, d - 0.1, f + 0.10, s, 1.5, 0.34)
        lungo(SF, curvo(S([(0.90, 30.48), (1.04, 30.10), (0.98, 29.70), (0.82, 29.40)]), 4), 0.115, 0.13, 0.15, f, 0.085)
        for t in range(3):
            balla(SF, s * (1.02 + 0.015 * t), 30.38 - 0.14 * t, f + 0.02, 0.07)
        # voluta a conchiglia che si appoggia al cornicione
        nastro(CO, curvo(S([(1.06, 29.62), (1.40, 29.52), (1.72, 29.66), (1.90, 29.94), (1.86, 30.18), (1.66, 30.32), (1.44, 30.22)]), 4), [0.10 + 0.012 * min(k, 24 - k) for k in range(25)], d - 0.25, f + 0.02)
        for k in range(6):
            a = 0.3 + 0.42 * k
            nastro(SF, S([(1.52 + 0.10 * math.cos(a), 29.98 + 0.10 * math.sin(a)), (1.52 + 0.33 * math.cos(a), 29.98 + 0.33 * math.sin(a))]), [0.06, 0.13], d - 0.2, f - 0.02 - 0.02 * k)
        prisma(CO, S([(1.1, 29.55), (1.6, 29.55), (1.78, 29.9), (1.6, 30.22), (1.35, 30.05), (1.1, 29.75)])[::s], d - 0.25, f - 0.12)
        chiocciola(SF, s * 1.36, 30.12, 0.13, d - 0.1, f + 0.04, -s, 1.4, 0.36)
        for k in range(6):                                 # ali della testina
            nastro(SF, curvo(S([(0.10, 29.24 - 0.03 * k), (0.34 - 0.01 * k, 29.30 - 0.055 * k), (0.62 - 0.045 * k, 29.24 - 0.075 * k)]), 2), [0.06, 0.08, 0.085, 0.06, 0.03], f, f + 0.17 - 0.012 * k)
    posa(SC, D["testa"], 0, 29.30, f + 0.08, 1.30)


# ---- terrazza davanti -----------------------------------------------------------------------------------------------------------------------------------------------
def ringhiera(a, b, n):
    """ringhiera di ferro coi rombi fra due punti (x, d, z del pavimento), n campate."""
    p = lambda t, h: (a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t + h, a[1] + (b[1] - a[1]) * t)
    for k in range(n + 1):
        tube(FE, p(k / n, -0.02), p(k / n, 1.0), 0.026, 0.026, seg=5)
    for h, r in ((1.0, 0.030), (0.86, 0.018), (0.14, 0.018)):
        tube(FE, p(0, h), p(1, h), r, r, seg=5)
    for k in range(n):                                     # esagono in mezzo e otto raggi
        g = lambda u, h: p((k + 0.5 + u) / n, h)
        e = [g(0.17, 0.62), g(0.0, 0.72), g(-0.17, 0.62), g(-0.17, 0.38), g(0.0, 0.28), g(0.17, 0.38)]
        for i in range(6):
            tube(FE, e[i], e[(i + 1) % 6], 0.012, 0.012, seg=4)
        for i, q in ((0, g(0.5, 0.86)), (2, g(-0.5, 0.86)), (3, g(-0.5, 0.14)), (5, g(0.5, 0.14))):
            tube(FE, e[i], q, 0.012, 0.012, seg=4)


XR, DR = 8.45, 14.4                                        # la rampa per le carrozzine lungo il convento


def terrazza():
    box(TE, -10.10, 9.90, -0.4, TZ, -0.9, 7.10)
    for k in range(4):
        z, d = TZ - 0.16 * k, 7.10 + 0.70 * k
        if k:
            box(GR, -10.10, XR, -0.4, z, 5.0, d)
        corsa(GR, [(-10.10, d), (XR, d)], [(0.0, z - 0.06), (0.03, z - 0.05), (0.035, z - 0.02), (0.02, z + 0.004)], -0.35)
    kit.wedge(TE, XR, 9.90, [(7.05, -0.4), (DR, -0.4), (DR, 0.02), (7.05, TZ)])
    kit.wedge(ZO, XR - 0.10, XR + 0.03, [(7.05, -0.4), (DR, -0.4), (DR, 0.07), (7.05, TZ + 0.05)])
    ringhiera((XR + 0.02, 5.0, TZ), (XR + 0.02, 7.05, TZ), 2)
    ringhiera((XR + 0.02, 7.05, TZ), (XR + 0.02, DR - 0.1, 0.03), 6)
    # rampetta della porta con la sua ringhiera
    kit.wedge(TE, 1.88, 4.95, [(0.45, TZ - 0.05), (1.45, TZ - 0.05), (1.45, TZ + 0.012), (0.45, TZ + 0.012)])
    v = [kit.P(x, z, d) for x, z in ((1.50, TZ + 0.205), (4.95, TZ + 0.01)) for d in (0.58, 1.55)] + [kit.P(x, TZ - 0.02, d) for x in (1.50, 4.95) for d in (0.58, 1.55)]
    kit.add(TE, v, [[0, 1, 3, 2], [1, 5, 7, 3], [0, 2, 6, 4], [0, 4, 5, 1]])
    ringhiera((1.55, 1.50, TZ + 0.20), (4.95, 1.50, TZ + 0.01), 2)
    for x in (-3.20, 3.20):                                # corrimano sui gradini
        tube(FE, (x, TZ - 0.02, 6.9), (x, TZ + 0.92, 6.9), 0.024, 0.024, seg=5)
        tube(FE, (x, -0.02, 9.32), (x, 0.92, 9.32), 0.024, 0.024, seg=5)
        tube(FE, (x, TZ + 0.92, 6.9), (x, 0.92, 9.32), 0.026, 0.026, seg=5)
    for x, k in ((-5.0, 1), (4.75, 2)):                    # i due vasi bianchi con le palmette
        lathe(OB, x, 5.7, TZ, [(0.0, 0.0), (0.0, 0.26), (0.50, 0.38), (0.52, 0.44), (0.66, 0.45), (0.66, 0.38), (0.58, 0.36), (0.58, 0.0)], seg=14)
        for i in range(17):
            a, h = 2.4 * i + k, 0.42 + 0.30 * (i % 3) / 2
            r = 0.30 + 0.28 * ((i * 7) % 5) / 4
            prima = volto(x, 5.7, a)
            z = TZ + 0.55
            kit.add(FO, [kit.P(q * w, z + h * u - 0.10 * u ** 4, r * u ** 1.4 + 0.03) for u, w in ((0.0, 0.012), (0.45, 0.055), (0.8, 0.045)) for q in LAT] + [kit.P(0, z + h * 0.92, r + 0.10)],
                    [[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 6], [2, 3, 1, 0], [4, 5, 3, 2], [6, 5, 4]])
            kit.frame[:] = prima


# ---- corpi dietro ---------------------------------------------------------------------------------------------------------------------------------------------------
def blocco(mat, x0, x1, d0, d1, z, orlo=0.42):
    """corpo di fabbrica con la terrazza di chianche e il muretto; d0 = dietro."""
    box(mat, x0, x1, -0.4, z - 0.02, d0, d1)
    box(TE, x0 + 0.05, x1 - 0.05, z - 0.3, z, d0 + 0.05, d1 - 0.05)
    if orlo:
        pl = [(x1, d1), (x1, d0), (x0, d0), (x0, d1), (x1, d1)]
        corsa(mat, pl, [(0.0, z - 0.05), (0.0, z + orlo - 0.10)], -0.30)
        corsa(SP, pl, [(0.03, z + orlo - 0.11), (0.05, z + orlo - 0.08), (0.03, z + orlo)], -0.34)


def corpi():
    # schiena della facciata
    box(LK, -9.70, 9.70, -0.4, 14.05, -1.30, -0.74)
    box(LK, -6.93, 6.93, 13.9, 24.0, -1.35, -0.74)
    box(LK, -3.60, 3.60, 23.9, 25.75, -1.88, -0.62)
    # navata: ai lati terrazze, in mezzo il tetto sopra la volta ovale
    blocco(LA, -9.77, 9.73, -23.5, -1.2, 14.0)
    pi = [(-6.0, -1.3), (-7.3, -5.5), (-7.9, -10.5), (-7.6, -15.0), (-6.6, -19.0), (-5.4, -22.6), (5.4, -22.6), (6.6, -19.0), (7.6, -15.0), (7.9, -10.5), (7.3, -5.5), (6.0, -1.3)]
    n, zg, zc = len(pi), 17.2, 19.0
    v = [kit.P(x, 13.8, d) for x, d in pi] + [kit.P(x, zg, d) for x, d in pi]
    kit.add(LK, v, [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)])
    colmo = lambda d: min(-6.5, max(-18.8, d))
    v = [kit.P(x * 1.04, zg, d) for x, d in pi] + [kit.P(0.0, zc, colmo(d)) for _, d in pi]
    kit.add(TE, v, [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n) if i != n - 1 and i != 5] + [[6, 5, n + 5], [0, 11, n]])
    corsa(SP, pi[::-1], [(0.0, zg - 0.20), (0.10, zg - 0.12), (0.12, zg), (0.0, zg + 0.04)], -0.2)
    # torretta tonda della scala
    lathe(LA, -11.45, -21.4, 0.0, [(-0.4, 1.60), (17.0, 1.60)], seg=16)
    lathe(CC, -11.45, -21.4, 0.0, [(16.85, 1.60), (17.0, 1.70), (17.15, 1.72)], seg=16)
    lathe(TE, -11.45, -21.4, 0.0, [(17.14, 1.72), (17.2, 1.68), (17.6, 0.0)], seg=16)
    # transetto, coro, sagrestia
    blocco(LA, -11.65, 12.0, -37.7, -23.4, 16.7)
    blocco(LA, -7.85, 7.6, -48.45, -37.6, 16.5)
    blocco(LK, 8.9, 13.5, -45.2, -36.7, 7.4)
    with faccia((7.0, -48.95), (-7.85, -48.95)) as w:      # muro di fondo: sale a capanna bassa, con la lunetta
        solido(LA, [(-w, -0.4), (w, -0.4), (w, 17.0), (1.5, 18.1), (-1.5, 18.1), (-w, 17.0)], [([(-1.35, 15.5), (1.35, 15.5)] + [(1.35 * math.cos(a), 15.7 + 1.15 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], None)], -0.5, 0.04)
        box(OM, -1.5, 1.5, 15.3, 17.0, -0.44, -0.38)
        scultura.lontano(OM, [kit.P(x, z, -0.3) for x, z in rett(-1.45, 1.45, 15.4, 16.95)], [[0, 1, 2, 3]], 1)
        sagoma(SP, [(-w, 17.0), (-1.5, 18.1), (1.5, 18.1), (w, 17.0)], [(-0.02, 0.05), (0.05, 0.09), (0.10, 0.08)], 0.04, -0.55)
        for x in (-4.6, 0.0, 4.6):
            finestra(x, 0.70, 8.2, 11.4, w)
    for x, z0 in ((-7.85, 9.0), (-11.65, 9.0)):            # finestre alte sul fianco sinistro (stimate)
        d0, d1 = ((-48.9, -37.7) if x > -8 else (-37.7, -23.4))
        with faccia((x, d0), (x, d1)) as w:
            for u in (-w * 0.45, w * 0.45):
                finestra(u, 0.75, z0, z0 + 3.0, w)


def finestra(c, w, z0, z1, _=0):
    """finestra dipinta a filo muro: vetro, ferri, mostra liscia."""
    box(VT, c - w, c + w, z0, z1, -0.05, 0.055)
    for k in (-0.34, 0.34):
        box(FE, c + k * w - 0.015, c + k * w + 0.015, z0, z1, 0.04, 0.075)
    for k in range(1, 5):
        z = z0 + (z1 - z0) * k / 5
        box(FE, c - w, c + w, z - 0.015, z + 0.015, 0.04, 0.07)
    anello(CC, rett(c - w, c + w, z0, z1), rett(c - w - 0.16, c + w + 0.16, z0 - 0.16, z1 + 0.16), [(0, 0.03), (0, 0.11), (1, 0.09), (1, -0.02)])


# ---- cupola ---------------------------------------------------------------------------------------------------------------------------------------------------------
CD, RC, ZK = -31.0, 5.55, 24.60                            # centro sull'asse, raggio, quota d'imposta della calotta


def cupola():
    lathe(LK, 0.0, CD, 0.0, [(16.3, 6.75), (17.25, 6.75), (17.45, 6.5), (17.45, 5.0)], seg=8)
    al = math.radians(10.4)
    R = 5.40
    for k in range(8):
        a0 = math.pi / 4 * k
        # spicchio di muro tondo fra due finestre
        t = [a0 + al + (math.pi / 4 - 2 * al) * i / 5 for i in range(6)]
        v = [kit.P(R * math.sin(a), z, CD + R * math.cos(a)) for z in (17.3, 23.1) for a in t]
        kit.add(LA, v, [[i, i + 1, i + 7, i + 6] for i in range(5)])
        prima = volto(0.0, CD, a0)
        w, d = R * math.sin(al), R * math.cos(al)
        arc = lambda r, z0, zi, h: [(-r, z0), (r, z0)] + [(r * math.cos(u), zi + h * math.sin(u)) for u in (math.pi * i / 10 for i in range(11))]
        solido(LA, rett(-w, w, 17.3, 23.1), [(arc(0.86, 18.35, 20.95, 0.50), None)], d - 0.55, d)
        box(LA, -0.95, 0.95, 18.2, 21.6, d - 0.60, d - 0.42)
        box(VT, -0.66, 0.66, 18.49, 20.77, d - 0.45, d - 0.40)
        for x in (-0.33, 0.0, 0.33):
            box(FE, x - 0.015, x + 0.015, 18.49, 20.77, d - 0.41, d - 0.37)
        for i in range(1, 6):
            box(FE, -0.66, 0.66, 18.49 + 0.38 * i - 0.015, 18.49 + 0.38 * i + 0.015, d - 0.41, d - 0.37)
        anello(CC, rett(-0.66, 0.66, 18.49, 20.77), rett(-0.78, 0.78, 18.37, 20.89), [(0, d - 0.45), (0, d - 0.34), (1, d - 0.34), (1, d - 0.45)])
        nastro(CC, [(0.92 * math.cos(u), 20.95 + 0.57 * math.sin(u)) for u in (math.pi * i / 10 for i in range(11))], 0.14, d - 0.1, d + 0.05)
        kit.frame[:] = prima
        prima = volto(0.0, CD, a0 + math.pi / 8)           # contrafforte a voluta e mensola
        kit.wedge(LK, -0.42, 0.42, [(5.2, 17.3), (6.95, 17.3), (6.95, 17.7), (6.75, 17.95), (6.30, 18.25), (6.02, 18.75), (5.86, 19.4), (5.72, 19.95), (5.46, 20.25), (5.2, 20.25)])
        kit.wedge(SP, -0.46, 0.46, [(6.98, 17.68), (6.99, 17.74), (6.78, 18.0), (6.70, 17.95)])
        box(CC, -0.20, 0.20, 22.50, 22.62, 5.2, 5.72)
        box(CC, -0.24, 0.24, 22.62, 22.88, 5.2, 5.86)
        kit.frame[:] = prima
    lathe(CC, 0.0, CD, 0.0, [(23.0, 5.38), (23.05, 5.47), (23.30, 5.49), (23.35, 5.42), (23.86, 5.42), (23.90, 5.50), (24.02, 5.58), (24.12, 5.76), (24.20, 5.80), (24.22, 5.93), (24.36, 5.98)], seg=40)
    lathe(SP, 0.0, CD, 0.0, [(24.35, 5.97), (24.42, 6.02), (24.47, 5.98), (24.62, 5.50)], seg=40)
    # calotta: sotto liscia, sopra le scaglie smaltate a rombi verdi e bianchi, sempre piu' piccole verso la lanterna
    lathe(OM, 0.0, CD, ZK, [(RC * math.sin(q), RC * math.cos(q)) for q in (math.radians(g) for g in (0, 12, 24, 36, 48, 60, 73))], seg=36)
    n, m = 132, 6                                          # scaglie in giro; 22 rombi larghi 6 scaglie e alti 12 file, sfalsati
    q, j, qs, caso = 0.0, 0, [], random.Random(7)
    P = lambda a, q, e: kit.P((RC + e) * math.cos(q) * math.sin(a), ZK + (RC + e) * math.sin(q), CD + (RC + e) * math.cos(q) * math.cos(a))
    per = {k: ([], []) for k in (MB, MC, MV, MS, OM)}
    w = math.pi / n
    while q < math.radians(73):
        qs.append(q)
        p = 0.0354 * math.cos(q) + 0.0033
        for i in range(n):
            t = i + 0.5 * (j % 2)
            a, c = 2 * math.pi * t / n, (j + 3) % 12
            r, x = min(c, 12 - c), (t + 3) % 6 - 3         # distanza dal centro del rombo in file e in scaglie
            r2, x2 = abs(c - 6), t % 6 - 3
            verde = r + 2 * abs(x) <= 3.01 or r2 + 2 * abs(x2) <= 3.01
            u = caso.random()
            mat = (MS if u < 0.30 else MV) if verde else (MC if u < 0.16 else MB)
            for k, g, e in ((OM, 0.16, -0.010), (mat, 0.0, 0.0)):       # sotto ogni scaglia il filo scuro della malta
                V, F = per[k]
                o, h = len(V), w * (1.02 if g else 0.95)
                V += [P(a - h, q + 1.1 * p, 0.018 + e), P(a + h, q + 1.1 * p, 0.018 + e), P(a + h, q + (0.24 - g) * p, 0.046 + e), P(a + h * 0.55, q - (0.04 + g) * p, 0.052 + e), P(a - h * 0.55, q - (0.04 + g) * p, 0.052 + e), P(a - h, q + (0.24 - g) * p, 0.046 + e)]
                F.append([o, o + 1, o + 2, o + 3, o + 4, o + 5])
        q, j = q + p, j + 1
    for mat, (V, F) in per.items():
        kit.add(mat, V, F)
    # da lontano: calotta bianca e rombi verdi in piano
    lontano_tornito(MB, 0.0, CD, [(ZK + RC * math.sin(q), RC * math.cos(q)) for q in (math.radians(g) for g in (0, 15, 30, 45, 60, 73))], 22)
    g = lambda t: qs[max(0, min(len(qs) - 1, t))]
    for k in range(j // 6 + 1):
        c = 6 * k + 3                                      # fila al centro del rombo
        for i in range(22):
            a, h = 2 * math.pi * (i + 0.5 * (k % 2 == 0)) / 22, 2 * math.pi / 22 * 0.33
            if g(c + 4) > g(c - 3):
                prima = volto(0.0, CD, a)
                L = lambda t, q, e: kit.P((RC + e) * math.cos(q) * math.sin(t), ZK + (RC + e) * math.sin(q), (RC + e) * math.cos(q) * math.cos(t))
                scultura.lontano(MV, [L(0, g(c + 4), 0.03), L(h, g(c), 0.06), L(0, g(c - 3), 0.03), L(-h, g(c), 0.06)], [[0, 1, 2, 3]], 1)
                kit.frame[:] = prima
    lanterna()


def lanterna():
    lathe(CC, 0.0, CD, 0.0, [(29.75, 1.80), (30.05, 1.74), (30.16, 1.70), (30.20, 1.62), (30.32, 1.60), (30.36, 1.20)], seg=24)
    lathe(CC, 0.0, CD, 0.0, [(30.2, 1.16), (32.55, 1.16)], seg=16)
    for k in range(8):
        a0 = math.pi / 4 * k
        prima = volto(0.0, CD, a0)
        anello(CS, rett(-0.24, 0.24, 30.55, 32.20), rett(-0.33, 0.33, 30.46, 32.30), [(0, 1.05), (0, 1.17), (1, 1.19), (1, 1.05)])
        box(CC, -0.26, 0.26, 30.5, 32.25, 1.0, 1.135)
        for i in range(2):
            for j in range(7):
                x, z = -0.11 + 0.22 * i, 30.67 + 0.235 * j
                kit.add(OM, [kit.P(x + 0.075 * math.cos(t), z + 0.085 * math.sin(t), 1.142) for t in (math.pi / 3 * u for u in range(6))], [[0, 1, 2, 3, 4, 5]])
        kit.frame[:] = prima
        prima = volto(0.0, CD, a0 + math.pi / 8)
        kit.wedge(CS, -0.11, 0.11, [(1.0, 30.3), (1.66, 30.3), (1.68, 30.62), (1.55, 30.80), (1.36, 30.95), (1.30, 31.35), (1.32, 31.60), (1.48, 31.75), (1.50, 31.98), (1.36, 32.10), (1.34, 32.55), (1.0, 32.55)])
        for z, d, r in ((30.55, 1.62, 0.15), (31.86, 1.46, 0.13)):
            tube(CS, (-0.15, z, d - 0.05), (0.15, z, d - 0.05), r, r, seg=8)
        kit.frame[:] = prima
    lathe(CC, 0.0, CD, 0.0, [(32.50, 1.30), (32.56, 1.36), (32.72, 1.37), (32.76, 1.28), (32.98, 1.28), (33.02, 1.36), (33.12, 1.46), (33.16, 1.54), (33.28, 1.56)], seg=24)
    lathe(OB, 0.0, CD, 0.0, [(33.27, 1.55), (33.34, 1.55), (33.38, 1.36), (33.62, 1.32), (33.95, 1.18), (34.25, 0.92), (34.50, 0.60), (34.70, 0.34), (34.88, 0.20), (35.08, 0.13), (35.20, 0.17), (35.24, 0.11)] + [(35.48 + 0.25 * math.sin(t), 0.25 * math.cos(t)) for t in (-1.0, -0.5, 0.0, 0.5, 1.0)] + [(35.74, 0.07), (35.80, 0.02)], seg=18)


# ---- campanile ------------------------------------------------------------------------------------------------------------------------------------------------------
TX, TD = 10.63, -48.32                                     # centro


def quadro(mat, h, z0, z1):
    box(mat, TX - h, TX + h, z0, z1, TD - h, TD + h)


def lontano_quadro(mat, h, z0, z1):
    """le quattro facce di un anello del campanile, solo per la versione da lontano."""
    p = [(TX - h, TD + h), (TX + h, TD + h), (TX + h, TD - h), (TX - h, TD - h)]
    scultura.lontano(mat, [kit.P(x, z, d) for z in (z0, z1) for x, d in p], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7], [3, 2, 1, 0]], 1)


def balaustri(a, b, n, z0, z1, e=1.0):
    """fila di n colonnine fra due punti (x, d)."""
    H = z1 - z0
    for k in range(n):
        t = (k + 0.5) / n
        x, d = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        lathe(CS, x, d, z0, [(0.0, 0.060 * e), (0.10 * H, 0.060 * e), (0.16 * H, 0.036 * e), (0.34 * H, 0.078 * e), (0.52 * H, 0.050 * e), (0.80 * H, 0.034 * e), (0.90 * H, 0.058 * e), (H, 0.058 * e)], seg=6)


def campanile(D):
    # base liscia e lastre: anelli quadrati
    for h, z0, z1, m in ((3.67, -0.4, 5.64, CM), (3.74, 5.60, 5.72, CC), (3.80, 5.72, 5.88, CC), (3.72, 5.88, 6.00, CC), (3.60, 6.00, 6.09, CC)):
        quadro(m, h, z0, z1)
    for h, z0, z1 in ((3.62, 14.36, 14.50), (3.66, 14.50, 14.64), (3.72, 14.64, 14.72), (3.52, 14.70, 16.30), (4.05, 16.26, 16.38), (4.30, 16.38, 16.50), (4.48, 16.50, 16.62), (4.54, 16.62, 16.75)):
        quadro(CM if h == 3.52 else CC, h, z0, z1)
    for h, z0, z1 in ((3.36, 24.44, 24.62), (3.40, 24.62, 24.84), (3.46, 24.84, 24.96), (3.52, 24.96, 25.12), (3.36, 25.10, 25.56), (3.46, 25.54, 25.64), (3.60, 25.64, 25.74), (3.80, 25.74, 25.90), (3.86, 25.90, 25.98)):
        quadro(CM if z0 == 25.10 else CC, h, z0, z1)
    quadro(SP, 3.91, 25.98, 26.07)
    for m, h, z0, z1 in ((CC, 3.74, 5.55, 6.10), (CC, 3.68, 14.30, 14.76), (CC, 4.30, 16.20, 16.80), (CC, 3.44, 24.38, 25.14), (CC, 3.70, 25.50, 26.02)):
        lontano_quadro(m, h, z0, z1)
    quadro(LK, 3.22, 26.05, 28.49)                         # il blocco grezzo rimasto senza il cupolino
    quadro(SP, 3.24, 28.44, 28.52)
    quadro(TE, 2.6, 19.3, 19.62)
    for k in range(4):
        prima = volto(TX, TD, math.pi / 2 * k)
        torre_bassa(D)
        torre_alta(D, k)
        scultura.lontano(OM, [kit.P(x, z, 2.7) for x, z in rett(-0.98, 0.98, 19.5, 24.2)], [[0, 1, 2, 3]], 1)
        kit.frame[:] = prima


def torre_bassa(D):
    ot = lambda w, z0, z1, c: [(-w + c, z0), (w - c, z0), (w, z0 + c), (w, z1 - c), (w - c, z1), (-w + c, z1), (-w, z1 - c), (-w, z0 + c)]
    w = 3.45
    solido(CM, rett(-w, w, 6.0, 14.45), [(ot(0.75, 7.73, 11.21, 0.36), None)], 2.5, w)
    box(VT, -0.85, 0.85, 7.6, 11.3, 2.7, 3.06)
    for x in (-0.36, 0.0, 0.36):
        box(FE, x - 0.02, x + 0.02, 7.7, 11.25, 3.05, 3.10)
    for z in (8.6, 9.47, 10.34):
        box(FE, -0.75, 0.75, z - 0.02, z + 0.02, 3.05, 3.10)
    anello(CC, ot(0.75, 7.73, 11.21, 0.36), ot(1.05, 7.42, 11.50, 0.50), [(0, w - 0.05), (0, w + 0.09), (0.45, w + 0.10), (0.5, w + 0.15), (1, w + 0.16), (1, w - 0.05)])
    anello(CC, ot(1.0, 7.46, 11.46, 0.48), ot(1.26, 7.17, 11.69, 0.36), [(0, w - 0.05), (0, w + 0.07), (1, w + 0.05), (1, w - 0.05)])
    # lapide con le sue orecchie
    prisma(CC, [(-1.55, 12.10), (-1.35, 12.33), (1.35, 12.33), (1.55, 12.10), (1.85, 12.10), (1.96, 12.33), (1.96, 14.21), (-1.96, 14.21), (-1.96, 12.33), (-1.85, 12.10)], w - 0.05, w + 0.07)
    anello(CC, rett(-1.52, 1.52, 12.70, 13.84), rett(-1.72, 1.72, 12.50, 14.04), [(0, w), (0, w + 0.09), (0.5, w + 0.14), (1, w + 0.13), (1, w)])
    for z in (13.55, 13.27, 12.99):                        # righe dell'iscrizione, solo accennate
        for i in range(11):
            box(SO, -1.32 + 0.24 * i, -1.32 + 0.24 * i + 0.15 + 0.05 * ((i * 3 + int(z * 100)) % 2), z - 0.07, z + 0.07, w, w + 0.074)
    for x in (-1.70, 0.0, 1.70):
        for i in range(3):
            balla(CS, x, 12.14 - 0.10 * i, w + 0.05, 0.075 - 0.018 * i, 5)
    for s in LAT:
        for i in range(12):                                # bugne
            z = 6.12 + 0.641 * i
            a, b = tra(s, 2.18 if i % 2 else 2.12, 3.56)
            box(CC, a, b, z + 0.03, z + 0.61, w - 0.1, 3.56)
            if i % 2 == 0:
                a, b = tra(s, 2.12, 3.62)
                p = lambda e, q: [(a + e, z + 0.06 + e), (b - e, z + 0.06 + e), (b - e, z + 0.58 - e), (a + e, z + 0.58 - e)]
                kit.add(CC, [kit.P(x, y, 3.55) for x, y in p(0.0, 0)] + [kit.P(x, y, 3.66) for x, y in p(0.10, 0)], [[4, 5, 6, 7]] + [[i_, (i_ + 1) % 4, 4 + (i_ + 1) % 4, 4 + i_] for i_ in range(4)])
        for a, d, z0, z1 in ((2.08, 3.66, 13.82, 13.94), (2.14, 3.60, 13.94, 14.14), (2.06, 3.68, 14.14, 14.22), (2.00, 3.74, 14.22, 14.36)):
            box(CC, *tra(s, a, d), z0, z1, w - 0.1, d)
        lontana(CM, rett(*tra(s, 2.12, 3.56), 6.1, 14.3), w, 3.58)
        # metope del fregio
        x = s * 1.45
        anello(CC, rett(x - 0.62, x + 0.62, 14.95, 16.05), rett(x - 0.74, x + 0.74, 14.83, 16.17), [(0, 3.50), (0, 3.58), (1, 3.60), (1, 3.50)])
        for i in range(4):
            box(CC, x - 0.42 + 0.24 * i, x - 0.42 + 0.24 * i + 0.13, 15.05, 15.95, 3.5, 3.57)
    for x in (-2.95, 0.0, 2.95):                           # mensoloni
        kit.wedge(CC, x - 0.34, x + 0.34, [(3.5, 14.80), (3.66, 14.80), (3.72, 15.05), (3.86, 15.45), (4.12, 15.80), (4.22, 16.05), (3.5, 16.05)])
        for q in (-0.2, 0.0, 0.2):
            kit.wedge(CS, x + q - 0.055, x + q + 0.055, [(3.5, 14.90), (3.70, 14.90), (3.76, 15.05), (3.90, 15.42), (4.16, 15.78), (4.25, 16.02), (3.5, 16.02)])
        box(CC, x - 0.44, x + 0.44, 16.03, 16.28, 3.5, 4.30)
        box(CC, x - 0.38, x + 0.38, 14.70, 14.82, 3.5, 3.80)
    # balaustra del primo ripiano
    z0, z1, e = 16.75, 17.58, 4.42
    box(CC, -4.50, 4.50, z0, z0 + 0.10, e - 0.20, e + 0.09)
    box(CC, -4.54, 4.54, z1 - 0.12, z1, e - 0.22, e + 0.12)
    pil = (-4.31, -1.47, 1.47, 4.31)
    for x in pil:
        box(CC, x - 0.19, x + 0.19, z0, z1 - 0.02, e - 0.19, e + 0.08)
    for a, b in zip(pil, pil[1:]):
        balaustri((a + 0.22, e - 0.05), (b - 0.22, e - 0.05), 11, z0 + 0.10, z1 - 0.12)
    lontana(CC, rett(-4.4, 4.4, z0, z1), e - 0.1, e + 0.02)


def torre_alta(D, k):
    w = 3.20
    solido(CM, rett(-w, w, 16.7, 24.5), [(arco_vano(0, 19.62, 23.15, 0.87, 16), None)], 2.55, w)
    box(OM, -0.95, 0.95, 19.6, 24.15, 2.50, 2.56)         # la rete contro i piccioni
    for s in LAT:
        box(CM, *tra(s, 2.28, 3.32), 16.7, 24.46, 2.6, 3.32)
        box(CC, *tra(s, 2.18, 3.42), 16.7, 18.40, 2.6, 3.42)
        box(CC, *tra(s, 2.14, 3.46), 18.36, 18.54, 2.6, 3.46)
        # capitello a due volute col festone
        box(CC, *tra(s, 2.18, 3.42), 24.34, 24.46, 2.6, 3.46)
        for x, v in ((2.36, -1), (3.24, 1)):
            kit.add(CC, *corona_disco(s * x, 24.17, 0.17, 3.25, 3.42, 12))
            chiocciola(CS, s * x, 24.17, 0.185, 3.25, 3.48, s * v, 1.6, 0.30)
        lungo(CS, [(s * (2.55 + 0.17 * i), 24.12 - 0.05 * math.sin(math.pi * i / 3)) for i in range(4)], 0.13, 0.13, 0.13, 3.33, 0.07)
        # ornati ai lati dell'arco: due volute e il listello a scaglie che scende
        lungo(CS, [(s * x, z) for x, z in ((0.55, 24.30), (0.95, 24.10), (1.22, 23.84))], 0.13, 0.15, 0.16, w, 0.07)
        chiocciola(CS, s * 1.48, 23.38, 0.22, w - 0.02, w + 0.13, s, 1.6, 0.30)
        nastro(CS, curvo([(s * 1.26, 23.40), (s * 1.30, 23.72), (s * 1.50, 23.92), (s * 1.42, 24.12)], 3), 0.09, w - 0.02, w + 0.08)
        balla(CS, s * 1.42, 24.24, w + 0.06, 0.10, 6)
        lungo(CS, [(s * 1.50, 23.12), (s * 1.42, 22.60), (s * 1.42, 21.55)], 0.11, 0.13, 0.13, w, 0.06)
        chiocciola(CS, s * 1.42, 21.40, 0.13, w - 0.02, w + 0.10, -s, 1.4, 0.34)
        nastro(CS, curvo([(s * 1.42, 21.28), (s * 1.34, 21.05), (s * 1.44, 20.85), (s * 1.38, 20.68)], 3), 0.06, w - 0.02, w + 0.06)
        # mezzo frontone spezzato: sale verso il tondo e finisce a voluta
        S = lambda pts: spec(s, pts)
        cor = curvo(S([(3.95, 26.10), (3.45, 26.24), (2.95, 26.50), (2.45, 26.82), (2.02, 27.08), (1.62, 27.22)]), 3)
        prisma(CC, S([(1.42, 26.05), (3.90, 26.05), (3.42, 26.20), (2.92, 26.45), (2.42, 26.77), (2.0, 27.02), (1.62, 27.14), (1.42, 27.0)])[::s], 3.15, 3.46)
        nastro(CC, cor, 0.17, 3.10, 3.74)
        nastro(SP, [(x, z + 0.10) for x, z in cor], 0.05, 3.10, 3.80)
        kit.add(CC, *corona_disco(s * 1.28, 26.62, 0.32, 3.15, 3.50, 14))
        chiocciola(CS, s * 1.28, 26.62, 0.34, 3.15, 3.62, s, 1.7, 0.28)
        lontana(CC, S([(1.0, 26.05), (3.95, 26.05), (2.9, 26.55), (1.62, 27.30), (1.0, 26.95)])[::s], 3.2, 3.62)
    arco(CC, 0, 23.15, 1.08, 1.08, 0.21, w - 0.05, w + 0.09, 18)
    arco(CC, 0, 23.15, 1.15, 1.15, 0.08, w - 0.05, w + 0.14, 18)
    for s in LAT:
        box(CC, *tra(s, 0.87, 1.08), 19.62, 23.15, w - 0.05, w + 0.09)
        box(CC, *tra(s, 1.07, 1.15), 19.62, 23.15, w - 0.05, w + 0.14)
        box(CC, *tra(s, 0.85, 1.20), 23.02, 23.18, w - 0.05, w + 0.17)
    conchiglia(0, 24.18, 0.34, w + 0.05, 0.14, 7, CS)
    kit.wedge(CS, -0.16, 0.16, [(w, 23.85), (w + 0.16, 23.85), (w + 0.26, 24.10), (w + 0.26, 24.22), (w, 24.22)])
    # balconcino su quattro mensole
    box(CC, -1.78, 1.78, 19.56, 19.66, w, 4.10)
    box(CC, -1.84, 1.84, 19.66, 19.76, w, 4.16)
    for x in (-1.45, -0.48, 0.48, 1.45):
        kit.wedge(CC, x - 0.14, x + 0.14, [(w, 19.58), (3.98, 19.58), (3.98, 19.42), (3.84, 19.28), (3.62, 19.22), (3.48, 19.06), (3.32, 18.98), (w, 18.98)])
    for x in (-1.68, 1.68):
        box(CC, x - 0.12, x + 0.12, 19.76, 20.62, 3.86, 4.10)
        balaustri((x, 3.36), (x, 3.84), 2, 19.76, 20.50, 0.9)
        box(CC, x - 0.12, x + 0.12, 20.50, 20.62, w, 4.10)
    box(CC, -1.78, 1.78, 20.50, 20.62, 3.86, 4.12)
    box(CC, -0.10, 0.10, 19.76, 20.52, 3.88, 4.08)
    balaustri((-1.54, 3.98), (-0.10, 3.98), 6, 19.76, 20.50, 0.9)
    balaustri((0.10, 3.98), (1.54, 3.98), 6, 19.76, 20.50, 0.9)
    lontana(CC, rett(-1.7, 1.7, 19.76, 20.6), 3.3, 4.0)
    # ornato sotto il balcone
    for s in LAT:
        chiocciola(CS, s * 0.78, 18.45, 0.17, w - 0.02, w + 0.10, s, 1.5, 0.32)
        nastro(CS, curvo([(s * 0.62, 18.45), (s * 0.55, 18.10), (s * 0.72, 17.86), (s * 0.60, 17.70)], 3), 0.09, w - 0.02, w + 0.08)
        posa(CS, D["foglia"], s * 0.32, 18.02, w, 0.24, 1, kz=0.52)
    posa(CS, D["mazzo"], 0.0, 18.35, w + 0.02, 0.72)
    # tondo col busto in rilievo
    prisma(CM, giro(0, 26.86, 0.80, 0.86, 24), 3.1, 3.36)
    anello(CC, giro(0, 26.86, 0.66, 0.72, 24), giro(0, 26.86, 0.86, 0.92, 24), [(0, 3.30), (0, 3.46), (0.35, 3.50), (0.4, 3.56), (1, 3.52), (1, 3.1)])
    if k % 2:
        posa(CS, D["madonna"], 0, 26.88, 3.36, 1.25, kz=1.36)
    else:
        posa(CS, D["busto"], 0, 26.36, 3.36, 0.92)
    # ringhierina del terrazzo in cima
    for i in range(16):
        x = -3.1 + 6.2 * i / 15
        tube(FE, (x, 28.45, 3.08), (x, 29.50, 3.08), 0.011, 0.011, seg=3)
    tube(FE, (-3.1, 29.50, 3.08), (3.1, 29.50, 3.08), 0.018, 0.018, seg=4)


# ---- collisioni -----------------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(TE, -10.10, 9.90, -0.4, TZ, -0.9, 7.10)
        for k in range(1, 4):
            box(GR, -10.10, XR, -0.4, TZ - 0.16 * k, 6.0, 7.10 + 0.70 * k)
        kit.wedge(TE, XR, 9.90, [(7.05, -0.4), (DR, -0.4), (DR, 0.02), (7.05, TZ)])
        box(FE, XR - 0.02, XR + 0.06, 0.0, TZ + 1.0, 5.0, 7.1)
        kit.wedge(FE, XR - 0.02, XR + 0.06, [(7.05, -0.2), (DR - 0.1, -0.2), (DR - 0.1, 1.0), (7.05, TZ + 1.0)])
        box(FE, 1.55, 4.95, TZ, TZ + 1.1, 1.46, 1.54)
        box(GR, -1.90, 1.90, TZ, TZ + 0.115, -0.60, 1.00)
        box(GR, -1.50, 1.50, TZ, TZ + 0.21, -0.60, 0.58)
        for x in (-5.0, 4.75):
            box(OB, x - 0.36, x + 0.36, TZ, TZ + 0.66, 5.34, 6.06)
        with quota(TZ):
            for s in LAT:
                box(ZO, *tra(s, 2.1, 9.86), -1.0, 3.5, -1.2, 0.30)
                box(MU, *tra(s, 1.4, 9.73), 3.4, ZT1, -1.2, 0.10)
                box(CO, *tra(s, 1.4, 1.94), 0.0, 6.1, -0.6, 0.16)
                box(OB, *tra(s, 6.9, 9.6), ZT1, 15.4, -1.1, -0.1)
            box(MU, -1.45, 1.45, 5.6, ZT1, -1.2, 0.05)
            box(PO, -1.45, 1.45, 0.0, 5.65, -1.0, -0.40)
            box(CO, -10.3, 10.3, 13.0, ZT1, -1.0, 0.8)
            box(MU, -6.96, 6.96, ZT1 - 0.1, ZT2, -1.3, 0.05)
            box(CO, -7.45, 7.45, 23.1, ZT2, -1.2, 0.55)
            box(MU, -6.4, 6.4, ZT2 - 0.1, 25.3, -1.2, -0.3)
            box(MU, -3.6, 3.6, 25.2, 30.0, -1.9, DT)
        box(LA, -9.77, 9.73, -0.4, 14.0, -23.5, -1.2)
        box(LK, -7.0, 7.0, 14.0, 17.9, -22.6, -1.3)
        lathe(LA, -11.45, -21.4, 0.0, [(-0.4, 1.60), (17.4, 1.60)], seg=8)
        box(LA, -11.65, 12.0, -0.4, 17.1, -37.7, -23.4)
        box(LA, -7.85, 7.6, -0.4, 16.9, -48.9, -37.6)
        box(LK, 8.9, 13.5, -0.4, 7.8, -45.2, -36.7)
        lathe(LK, 0.0, CD, 0.0, [(17.0, 6.0), (24.4, 6.0), (27.6, 4.6), (30.0, 1.7), (33.3, 1.5), (35.0, 0.3)], seg=8)
        for h, z0, z1 in ((3.67, -0.4, 16.4), (4.54, 16.3, 17.58), (3.32, 17.5, 25.7), (3.91, 25.6, 26.07), (3.22, 26.0, 28.5)):
            quadro(CM, h, z0, z1)
    solo_urto(f)




def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    with quota(TZ):
        muro_basso()
        capitelli_bassi(D)
        trabeazione_bassa()
        for s in LAT:
            for j in (0, 1):
                nicchia_bassa(D, s, j)
        portale(D)
        muro_alto()
        capitelli_alti(D)
        trabeazione_alta()
        for s in LAT:
            nicchia_alta(D, s)
        finestrone(D)
        lati(D)
        timpano_curvo()
        attico(D)
        corpo_alto(D)
    terrazza()
    corpi()
    cupola()
    campanile(D)
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.5
    ob["lod1_fermi"] = ",".join((MU, LE, ZO, NI, LA, LK, TE, GR, VT, CM))
    ob["lod1_via"] = ",".join((LI, SO, CF, SF, OM, PO, MB, MV, MC, MS, CS))    # al loro posto le sagome semplici messe con lontana()
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1711, {
        SC: rumore(0.07, 0.003), SF: rumore(0.07, 0.003), CO: rumore(0.09, 0.004), CF: rumore(0.07, 0.003), LI: rumore(0.10, 0.004), SO: rumore(0.09, 0.004), OM: rumore(0.05, 0.0), SP: rumore(0.22, 0.05), NI: rumore(0.09, 0.004), OB: rumore(0.10, 0.012),
        TE: ("conci", 128, 6, 6, 0.06, 0.88, 0.08), GR: ("conci", 128, 3, 2, 0.03, 0.86, 0.05), PO: rumore(0.10, 0.01), VT: rumore(0.12, 0.0), FE: rumore(0.05, 0.0), CC: rumore(0.10, 0.004), CS: rumore(0.09, 0.004), MB: rumore(0.10, 0.004), MV: rumore(0.16, 0.006), FO: rumore(0.16, 0.0), MC: rumore(0.14, 0.02), MS: rumore(0.16, 0.01)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, larghi, var, macchie, buchi, giunto, seme in ((MU, 14, 34, 0.026, 0.07, 140, 0.92, 4), (LE, 14, 40, 0.024, 0.085, 120, 0.93, 6), (ZO, 7, 40, 0.040, 0.10, 500, 0.90, 7), (LA, 14, 34, 0.035, 0.10, 300, 0.90, 9), (LK, 15, 32, 0.05, 0.17, 420, 0.92, 11), (CM, 14, 34, 0.032, 0.08, 220, 0.91, 13)):
        img[nome] = soleto.conci(nome, corsi, larghi, var, macchie, buchi, giunto, seme)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
