"""
Chiesa della Confraternita di San Giuseppe e della Buona Morte a Gallipoli (già dei Santi Pietro e Paolo, XVI secolo): un muro d'intonaco
ocra lungo Via Antonietta De Pace, quasi cieco, col contrafforte in fondo, e un portale scolpito nella pietra consumata dal mare.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_buona_morte.blend --python Modelli/gallipoli_buona_morte.py [-- bozza]
    blender -b Modelli/gallipoli_buona_morte.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto dalla via con la macchina ricostruita (obiettivo decentrabile, in bolla), pianta di OpenStreetMap, piedi e gronde
della Carta Tecnica, ortofoto di più anni (Tools/sorgenti/gallipoli_buona_morte/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse del portale, positivo a destra di chi guarda), d verso chi guarda (0 = filo del muro),
z come nelle foto: la via davanti al portale sta a 0,20. L'origine del modello è sull'asse, 5 m dietro la facciata, alla quota del terreno lì.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import lecce_angelo as lan  # noqa: E402
import lecce_carmine as lca  # noqa: E402
import lecce_grazia as lgr  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
import statue  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, fila, scaglia, tra  # noqa: E402
from lecce_grazia import aperto, dentelli_su, in_fila, uovo  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, lastra, posa, scolpisci, solido, volto  # noqa: E402

ID = "gallipoli_buona_morte"
N, FILE = "gbm_", "gallipoli_bm_"
GIU = 0.38                                                 # dalla quota delle foto a quella del modello (terreno.json)
kit.P = lambda x, z, d: _P(x, z - GIU, d)
LAT = (-1, 1)

MA, MC, MB, UM, MI, SB, ST, SC, SF, SO, CS, PO, PL, LG, VT, FE, GR, GB, LA, TT, BU, VR, TC, FO, TR, CA, LC, FA, MM, FD = (N + n for n in (
    "muro_alto", "muro_mezzo", "muro_basso", "umido", "incavo", "scrostato", "pietra", "scolpito", "scolpito_fine", "solchi", "cimasa", "porta", "porta_chiara", "infisso", "vetro", "ferro", "gradini", "soglia", "calce", "terrazza",
    "buio", "vaso_rosso", "vaso_cotto", "foglie", "tronco", "targa", "scritte", "faretto", "marmo", "fondo"))
kit.COLORS.update({
    MA: (0.90, 0.692, 0.427), MC: (0.90, 0.692, 0.427), MB: (0.90, 0.692, 0.427), UM: (0.80, 0.635, 0.42), MI: (0.83, 0.60, 0.345), SB: (0.885, 0.735, 0.515), ST: (0.725, 0.525, 0.305), SC: (0.70, 0.51, 0.30), SF: (0.765, 0.57, 0.345), SO: (0.44, 0.29, 0.155),
    CS: (0.555, 0.445, 0.315), PO: (0.165, 0.17, 0.095), PL: (0.215, 0.215, 0.125), LG: (0.37, 0.225, 0.155), VT: (0.50, 0.50, 0.455), FE: (0.13, 0.125, 0.13), GR: (0.66, 0.585, 0.48), GB: (0.76, 0.715, 0.63),
    LA: (0.87, 0.84, 0.77), TT: (0.70, 0.655, 0.555), BU: (0.05, 0.045, 0.04), VR: (0.40, 0.155, 0.135), TC: (0.66, 0.33, 0.19), FO: (0.25, 0.36, 0.15), TR: (0.40, 0.34, 0.26), CA: (0.27, 0.13, 0.08),
    LC: (0.90, 0.84, 0.72), FA: (0.60, 0.62, 0.62), MM: (0.88, 0.87, 0.83), FD: (0.60, 0.42, 0.235)})
kit.TILE.update({MA: 7.0, MC: 7.0, MB: 7.0, UM: 2.0, MI: 3.0, SB: 1.5, ST: 1.6, SC: 1.2, SF: 1.0, SO: 1.0, CS: 1.2, PO: 1.0, PL: 1.0, LG: 1.0, VT: 1.0, FE: 1.0, GR: 1.6, GB: 1.6, LA: 4.0, TT: 4.0, BU: 1.0, VR: 1.0, TC: 1.0, FO: 0.6, TR: 0.6,
                 CA: 1.0, LC: 1.0, FA: 1.0, MM: 1.0, FD: 1.2})
A, B = (-14.0, -5.0), (14.0, -5.0)
for m_ in (lca, lgr, lsi, lan):                            # gli attrezzi delle altre chiese disegnano coi materiali di questa
    for k_, v_ in dict(MU=MB, LE=ST, LI=ST, SO=SO, CO=ST, CF=SF, SC=SC, SF=SF, OM=SO, ZO=ST, NI=MI, SP=CS, PA=ST, FILE=FILE).items():
        setattr(m_, k_, v_)
lsi.FI, lsi.SO, lsi.SA = SF, FD, FD

# ---- quote e piante -----------------------------------------------------------------------------------------------------------------
XS, XD = -14.4, 13.3                                       # spigoli della facciata
ZM = 7.0 + GIU                                             # dove il muro cambia texture (un giro intero: la giunta non si vede)
CIMA = [(-14.4, 12.95), (-7.3, 12.80), (-7.3, 13.15), (-6.5, 13.15), (-6.5, 14.10), (6.55, 14.10), (6.55, 13.00), (13.3, 13.00)]
VANO, ZV = 0.80, 3.68                                      # porta: mezza luce e architrave
SOGLIA = 0.64
FIN = (-0.39, 0.65, 4.60, 6.76)                            # luce della finestra
PIANTA = [(0.0, 0.10), (0.90, 0.10), (0.90, 0.17), (1.28, 0.17), (1.28, 0.11), (1.52, 0.11), (1.52, -0.20)]
RNG = np.random.default_rng(1649)


def due(m):
    return [(-x, d) for x, d in m[::-1] if x > 1e-6] + [p for p in m if p[0] > 1e-6]


def lato(m, s):
    return m if s > 0 else [(-x, d) for x, d in m[::-1]]


def piega(x):
    """il muro vero non è dritto: a sinistra del portale rientra piano piano, 16 cm in 12 metri."""
    return 0.0132 * (x + 2.2) if x < -2.2 else 0.0


def sul_muro(x, z, d):
    return kit.P(x, z, d + piega(x))


# ---- muri ---------------------------------------------------------------------------------------------------------------------------
def muri():
    solido(MA, [(XS, ZM), (-6.5, ZM), (-6.5, 13.15), (-7.3, 13.15), (-7.3, 12.80), (XS, 12.95)], [(rett(-10.80, -10.27, 11.52, 12.20), -0.42)], -0.85, 0.0, sul_muro)
    solido(MC, rett(-6.5, -2.2, ZM, 14.10), [(rett(-5.00, -4.49, 11.17, 11.85), -0.42)], -0.85, 0.0, sul_muro)
    solido(MC, rett(-2.2, 6.55, ZM, 14.10), [], -0.85, 0.0)
    solido(MA, rett(6.55, XD, ZM, 13.0), [], -0.85, 0.0)
    nicchie = [(rett(-11.33, -9.92, 4.62, 7.24), -0.34), (rett(-5.13, -4.00, 5.10, 7.33), -0.24)]
    solido(MB, rett(XS, -2.2, -1.2, ZM), nicchie, -0.85, 0.0, sul_muro)
    solido(MB, rett(-2.2, XD, -1.2, ZM), [(rett(-0.95, 0.95, 0.10, 3.95), -0.45), (rett(-0.48, 0.74, 4.45, 6.86), -0.30)], -0.85, 0.0)
    for (a, b, z0, z1), fondo in zip(((-11.33, -9.92, 4.62, 7.24), (-5.13, -4.00, 5.10, 7.33)), (-0.34, -0.24)):
        m = piega((a + b) / 2)
        box(MI, a + 0.01, b - 0.01, z0 + 0.01, z1 - 0.01, fondo + m - 0.03, fondo + m + 0.006)
        box(SB, a - 0.015, b + 0.03, z0 - 0.055, z0 + 0.012, fondo, 0.018 + m)      # il davanzalino imbiancato
    for a, b, z0, z1 in ((-10.80, -10.27, 11.52, 12.20), (-5.00, -4.49, 11.17, 11.85)):
        m = piega((a + b) / 2) - 0.42
        box(BU, a + 0.13, b - 0.13, z0 + 0.10, z1 - 0.16, m - 0.02, m + 0.012)
    # la cimasa: lastre di tufo posate una sull'altra, coi bordi che si alzano
    def cimasa(x0, x1, z0, z1, n):
        w = (x1 - x0) / n
        for i in range(n):
            a, zz = x0 + w * i, z0 + (z1 - z0) * i / n
            h = 0.075 + 0.05 * RNG.random()
            prisma(CS if i % 4 else ST, [(a - 0.02, zz - 0.02), (a + w + 0.02, zz - 0.02 + (z1 - z0) / n), (a + w + 0.02, zz + 0.015), (a - 0.02, zz + h)], -0.60 + piega(a), 0.022 + piega(a))
    cimasa(XS, -7.3, 12.95, 12.80, 12)
    cimasa(-7.3, -6.5, 13.15, 13.15, 1)
    cimasa(-6.5, 6.55, 14.10, 14.10, 17)
    cimasa(6.55, XD, 13.0, 13.0, 9)
    # contrafforte lungo il vicolo: più largo sotto, con la cima a spiovente
    m = piega(XS)
    def scarpa(mat, piu, z0, z1, z2):
        """fetta del contrafforte: la pianta si stringe verso il fondo del vicolo; z1 = cima verso il vicolo, z2 = cima contro il muro."""
        p = [(-16.3 - piu, m + 0.004 + piu), (-14.95 - piu, -10.75), (-13.85, -10.75), (XS + 0.05, m + 0.004 + piu)]
        v = [kit.P(x, z0, d) for x, d in p] + [kit.P(x, z, d) for (x, d), z in zip(p, (z1, z1, z2, z2))]
        kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    scarpa(MB, 0.0, -1.2, ZM, ZM)
    scarpa(MA, 0.0, ZM, 8.36, 8.70)
    scarpa(CS, 0.03, 8.32, 8.41, 8.75)
    # la targa della via, sul contrafforte
    box(MM, -15.92, -15.32, 3.28, 3.54, m - 0.02, m + 0.022)
    kit.inscription("VIA ANTONIETTA", -15.87, -15.37, 3.46, 0.075, m + 0.026, FE)
    kit.inscription("DE PACE", -15.78, -15.46, 3.35, 0.075, m + 0.026, FE)


def scrostature():
    """l'intonaco stinto e graffiato attorno al portale: grappoli di chiazze chiare a bordo frastagliato, sottili come un foglio."""
    for x, z, r, h, quante in ((1.18, 5.55, 0.34, 0.42, 26), (1.48, 5.25, 0.20, 0.26, 12), (2.05, 2.55, 0.16, 0.18, 9), (1.63, 1.75, 0.06, 0.55, 12), (2.25, 0.85, 0.22, 0.13, 8), (-1.78, 2.55, 0.10, 0.42, 14), (-2.0, 3.00, 0.16, 0.13, 9),
                               (-2.25, 1.55, 0.18, 0.05, 5), (-0.95, 7.35, 0.26, 0.07, 7), (3.1, 1.2, 0.22, 0.28, 10), (4.6, 0.8, 0.45, 0.22, 14), (-3.4, 0.9, 0.30, 0.18, 9), (7.9, 1.0, 0.55, 0.32, 18), (10.8, 2.2, 0.25, 0.32, 9),
                               (-8.8, 7.0, 0.30, 0.10, 8), (-6.2, 1.1, 0.5, 0.25, 12)):
        for _ in range(round(quante * 1.6)):
            a, e = RNG.uniform(0, 2 * math.pi), abs(RNG.normal(0, 0.55))
            px, pz, n = x + r * e * math.cos(a), z + h * e * math.sin(a), 9
            q = RNG.uniform(0.022, 0.075) * min(1.0, 3.2 * min(r, h) + 0.35)
            k = q * RNG.uniform(0.45, 1.35, n)
            p = [(px + 0.8 * k[i] * math.cos(2 * math.pi * i / n), pz + 1.25 * k[i] * math.sin(2 * math.pi * i / n)) for i in range(n)]
            d = piega(px) + RNG.uniform(0.0025, 0.0045)
            kit.add(SB, [kit.P(u, w, d) for u, w in p], [list(range(n))])
    # il piede del muro, sbiadito e verdastro d'umido: una striscia a bordo irregolare che segue la discesa della via
    for x0, x1 in ((-14.4, -1.60), (1.56, XD)):
        n = round((x1 - x0) / 0.16)
        xs = np.linspace(x0, x1, n + 1)
        nodi = np.arange(x0 - 1, x1 + 2, 0.9)
        z = 0.20 - 0.026 * xs + np.interp(xs, nodi, RNG.uniform(0.10, 0.62, len(nodi))) + RNG.uniform(-0.06, 0.06, n + 1)
        v = [kit.P(x, -0.9, piega(x) + 0.002) for x in xs] + [kit.P(x, q, piega(x) + 0.002) for x, q in zip(xs, z)]
        kit.add(UM, v, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)])
    # il tubo di cotto che scarica sulla via, a destra
    kit.disc(TC, 3.36, 0.42, 0.075, -0.05, 0.030, 14)
    kit.disc(BU, 3.36, 0.42, 0.052, -0.05, 0.034, 14)


# ---- sculture -----------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {}
    q = [("u", (0, 0.22, 0.02), (0.26, 0.30, 0.075)), ("u", (0, 0.50, 0.07), (0.32, 0.28, 0.090)), ("u", (0, 0.74, 0.16), (0.34, 0.17, 0.12)), ("c", (-0.17, 0.87, 0.30), (0.17, 0.87, 0.30), 0.095, 0.095)]
    for l in LAT:
        q += [("u", (l * 0.24, 0.24, 0.05), (0.115, 0.125, 0.075)), ("u", (l * 0.33, 0.48, 0.10), (0.125, 0.130, 0.085)), ("u", (l * 0.33, 0.73, 0.20), (0.125, 0.125, 0.095)), ("u", (l * 0.23, 0.88, 0.32), (0.105, 0.095, 0.085))]
    r = [([(l * 0.045, 0.06), (l * 0.075, 0.40), (l * 0.10, 0.88)], 0.045, -0.040) for l in LAT] + [([(l * 0.10, a), (l * 0.24, a + 0.08), (l * 0.44, a + 0.11)], 0.045, -0.050) for l in LAT for a in (0.26, 0.50, 0.73)]
    D["foglia"] = D["foglia_su"] = statue.alleggerisci(lan.incidi(scolpisci("gbm_foglia", q, 0.030, 10 ** 6, 1), r, 0.04), 260)
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = scolpisci("gbm_rosa", q, 0.045, 110, 1)
    # cespo d'acanto delle candelabre, alto 0,24: cinque foglie lobate che si aprono, più due riccioli in basso
    q = [("c", (0, 0.0, 0.012), (0, 0.10, 0.020), 0.022, 0.026)]
    for l, a, lun in ((0, 0.0, 0.200), (-1, 0.42, 0.180), (1, 0.42, 0.180), (-1, 0.95, 0.130), (1, 0.95, 0.130)):
        sx, cz = l * math.sin(a), math.cos(a)
        for t, w in ((0.35, 0.026), (0.60, 0.031), (0.82, 0.026), (1.0, 0.017)):
            q.append(("u", (sx * lun * t, 0.03 + cz * lun * t, 0.018 + 0.010 * math.sin(t * 3.1)), (w, w, 0.017)))
    q += [("u", (l * 0.062, 0.018, 0.018), (0.024, 0.022, 0.017)) for l in LAT] + [("u", (0, 0.005, 0.022), (0.036, 0.018, 0.022))]
    r = [([(0, 0.04), (0, 0.21)], 0.0075, -0.008)] + [([(l * 0.022, 0.06), (l * 0.072, 0.185)], 0.0075, -0.008) for l in LAT] + [([(l * 0.030, 0.04), (l * 0.105, 0.10)], 0.0075, -0.007) for l in LAT]
    r += [([(l * 0.040, 0.05), (l * 0.036, 0.13), (l * 0.030, 0.19)], 0.008, -0.010) for l in LAT] + [([(l * 0.045, 0.035), (l * 0.085, 0.09), (l * 0.105, 0.135)], 0.008, -0.010) for l in LAT]
    D["cespo"] = statue.alleggerisci(lan.incidi(scolpisci("gbm_cespo", q, 0.0055, 10 ** 6, 1), r, 0.006), 620)
    # vasetto ai piedi della candelabra
    q = [("t", (0, 0.0, 0.0), (0, 0.03, 0.0), 0.045, 0.035), ("u", (0, 0.095, 0.010), (0.062, 0.055, 0.034)), ("t", (0, 0.14, 0.0), (0, 0.175, 0.0), 0.030, 0.045), ("c", (-0.052, 0.18, 0.012), (0.052, 0.18, 0.012), 0.012, 0.012)]
    D["vasetto"] = scolpisci("gbm_vasetto", q, 0.0075, 300, 1)
    # rametto dei pannelli stretti
    q = [("c", (0, 0.0, 0.010), (0, 0.30, 0.010), 0.008, 0.008)]
    for k in range(5):
        for l in LAT:
            q += [("u", (l * 0.026, 0.04 + 0.058 * k, 0.012), (0.022, 0.014, 0.012)), ("u", (l * 0.040, 0.058 + 0.058 * k, 0.012), (0.012, 0.012, 0.010))]
    D["rametto"] = scolpisci("gbm_rametto", q, 0.0065, 420, 1)
    # sasso smussato e consumato
    D["sasso"] = scolpisci("gbm_sasso", [("u", (0, 0, 0), (0.30, 0.13, 0.20)), ("u", (0.12, -0.02, 0.05), (0.22, 0.10, 0.16)), ("u", (-0.14, 0.01, -0.03), (0.17, 0.11, 0.17))], 0.05, 130, 2)
    return D


def consumato(p=0.12):
    """la pietra è mangiata: ogni tanto un ornamento manca."""
    return RNG.random() < p


# ---- portale ------------------------------------------------------------------------------------------------------------------------
def denti(x, z0, z1, d, q, passo=0.086, w=0.040, h=0.052):
    """orlo a foglioline appuntite lungo i pannelli; q = verso in cui guardano."""
    n = max(1, round((z1 - z0) / passo))
    for i in range(n):
        if not consumato(0.08):
            scaglia(SF, x + q * h * 0.35, z0 + (z1 - z0) * (i + 0.5) / n, q, 0, w * RNG.uniform(1.2, 1.5), h * RNG.uniform(0.85, 1.1), d, 0.016)


def stipite(D, s):
    a, b, c = 0.90, 1.28, 1.52
    box(ST, *tra(s, VANO, 0.92), 0.30, 4.12, -0.40, 0.055)
    # l'orlo a ovoli che gira attorno alla porta
    pr = [(0.0, -0.10), (0.0, 0.045), (0.12, 0.075), (0.35, 0.100), (0.70, 0.112), (1.0, 0.100), (1.0, -0.10)]
    d0, f0 = [(s * VANO, 0.72), (s * VANO, ZV)], [(s * (a + 0.01), 0.72), (s * (a + 0.01), ZV + 0.11)]
    aperto(ST, *((d0, f0) if s < 0 else (d0[::-1], f0[::-1])), pr)
    n = 27
    for i in range(n):
        z = 0.90 + (3.62 - 0.90) * (i + 0.5) / n
        if (s < 0 and 1.28 < z < 1.75 and i % 3) or consumato(0.07):
            continue                                       # in basso, a sinistra, gli ovoli sono quasi spariti
        uovo(s * 0.850, z, 0, -s, 0.098, 0.088, 0.088, 0.034 * RNG.uniform(0.75, 1.1))
    aperto(FD, *((d0, f0) if s < 0 else (d0[::-1], f0[::-1])), [(0.16, 0.06), (0.16, 0.081), (0.35, 0.1015), (0.70, 0.1135), (0.92, 0.106), (0.92, 0.06)])
    # lesena grande: due rocchi col giunto aperto, pannello incassato con la candelabra
    for z0, z1, e in ((0.60, 2.585, 0.0), (2.600, 3.56, -0.004)):
        box(ST, *tra(s, a, b), z0, z1, -0.25, 0.130)
        box(FD, *tra(s, a + 0.07, b - 0.07), z0 + 0.01, z1 - 0.01, 0.10, 0.1355)
        for x0, x1 in ((a, a + 0.075), (b - 0.075, b)):
            box(ST, *tra(s, x0, x1), z0, z1, 0.10, 0.170 + e)
    box(SO, *tra(s, a + 0.01, b - 0.01), 2.57, 2.615, 0.0, 0.130)
    for z0, z1 in ((0.80, 1.00), (3.44, 3.56)):
        box(ST, *tra(s, a + 0.07, b - 0.07), z0, z1, 0.10, 0.170)
    m = s * (a + b) / 2
    denti(s * (a + 0.075), 1.02, 3.42, 0.140, s)
    denti(s * (b - 0.075), 1.02, 3.42, 0.140, -s)
    posa(SF, D["vasetto"], m, 1.01, 0.137, 1.05)
    posa(SF, D["cespo"], m, 1.19, 0.137, 0.80)
    tube(SF, (m, 1.36, 0.142), (m, 1.95, 0.142), 0.012, 0.009, 5)
    for z, k in ((1.50, 0.55), (1.72, 0.50)):
        posa(SF, D["cespo"], m, z, 0.128, k)
    posa(SF, D["cespo"], m, 2.215, 0.137, 0.92, 1, giro=math.pi)
    posa(SF, D["cespo"], m, 2.245, 0.137, 0.92)
    lathe(SF, m, 0.140, 0.0, [(2.200, 0.030), (2.215, 0.048), (2.245, 0.048), (2.260, 0.030)], seg=10)
    posa(SF, D["cespo"], m, 2.78, 0.128, 0.62)
    tube(SF, (m, 2.90, 0.140), (m, 3.10, 0.140), 0.010, 0.010, 5)
    posa(SF, D["cespo"], m, 3.385, 0.137, 0.86, 1, giro=math.pi)
    box(SF, m - 0.075, m + 0.075, 3.375, 3.405, 0.12, 0.158)
    for q in LAT:
        balla(SF, m + q * 0.078, 3.39, 0.142, 0.021, 6)
    # lesena stretta, più indietro
    box(ST, *tra(s, b - 0.01, c), 0.60, 3.56, -0.20, 0.075)
    box(FD, *tra(s, b + 0.04, c - 0.07), 0.62, 3.54, 0.05, 0.0805)
    for x0, x1 in ((b, b + 0.050), (c - 0.075, c)):
        box(ST, *tra(s, x0, x1), 0.60, 3.56, 0.05, 0.110)
    for z0, z1 in ((0.80, 1.00), (3.44, 3.56)):
        box(ST, *tra(s, b + 0.04, c - 0.07), z0, z1, 0.05, 0.110)
    m2 = s * (b + 0.050 + c - 0.075) / 2
    denti(s * (b + 0.050), 1.02, 3.42, 0.084, s, 0.086, 0.032, 0.034)
    denti(s * (c - 0.075), 1.02, 3.42, 0.084, -s, 0.086, 0.032, 0.034)
    for z in (1.04, 1.44, 1.86, 2.28, 2.72, 3.10):
        posa(SF, D["rametto"], m2, z, 0.080, 0.98)
    for i in range(40):
        z = 0.98 + 0.0635 * i
        if z < 3.5 and not consumato(0.10):
            balla(SF, s * (c - 0.024), z, 0.108, 0.020, 5)
    # zoccolo e base attica
    q = lato([(a - 0.10, 0.02), (a - 0.10, 0.17), (b, 0.17), (b, 0.11), (c, 0.11), (c, -0.20)], s)
    corsa(ST, q, [(0.045, 0.10), (0.045, 0.655), (0.030, 0.690), (0.010, 0.72)], -0.12)
    corsa(ST, q, [(0.010, 0.71), (0.042, 0.725), (0.050, 0.755), (0.042, 0.785), (0.015, 0.795), (0.012, 0.820), (0.026, 0.830), (0.032, 0.850), (0.026, 0.870), (0.006, 0.885), (0.0, 0.92)], -0.12)
    # capitelli
    x0, x1 = tra(s, a + 0.015, b - 0.005)
    lsi.capitello(D, SF, x0, x1, 0.165, 3.545, 3.885)
    x0, x1 = tra(s, b + 0.045, c + 0.005)
    lsi.capitello(D, SF, x0, x1, 0.105, 3.545, 3.885)
    box(ST, *tra(s, a, c), 3.50, 3.90, -0.25, 0.09)
    lontana(SC, rett(*tra(s, a - 0.03, c + 0.06), 3.54, 3.89), 0.0, 0.21)
    for z0, z1 in ((1.0, 1.9), (2.0, 2.5), (3.15, 3.42)):
        lontana(SC, rett(m - 0.09, m + 0.09, z0, z1), 0.1, 0.158, False)


def architrave():
    """fasce sopra la porta (più alte in mezzo, dove non ci sono i capitelli), poi la fascia che gira anche sulle lesene."""
    box(ST, -0.92, 0.92, ZV, 4.45, -0.40, 0.060)
    v = VANO + 0.10
    pr = [(0.0, -0.10), (0.0, 0.045), (0.12, 0.075), (0.35, 0.100), (0.70, 0.112), (1.0, 0.100), (1.0, -0.10)]
    aperto(ST, [(-VANO, ZV), (VANO, ZV)], [(-v, ZV + 0.11), (v, ZV + 0.11)], pr)
    aperto(FD, [(-VANO, ZV), (VANO, ZV)], [(-v, ZV + 0.11), (v, ZV + 0.11)], [(0.16, 0.06), (0.16, 0.081), (0.35, 0.1015), (0.70, 0.1135), (0.92, 0.106), (0.92, 0.06)])
    n = 17
    for i in range(n):
        x = -0.80 + 1.60 * (i + 0.5) / n
        if x < 0.56 or i % 2:                              # a destra l'angolo è consumato
            uovo(x, ZV + 0.052, 1, 0, 0.092, 0.092, 0.088, 0.036 * RNG.uniform(0.8, 1.1))
    pl = [(-v, 0.05), (v, 0.05)]
    corsa(ST, pl, [(0.050, 3.785), (0.062, 3.795), (0.062, 3.815), (0.045, 3.825), (0.045, 3.885), (0.066, 3.890), (0.070, 3.905), (0.066, 3.920), (0.055, 3.925), (0.055, 3.985), (0.080, 3.990), (0.080, 4.010)], -0.15)
    for i in range(34):                                    # perle e dadi: a destra restano solo a tratti
        x = -0.87 + 1.74 * (i + 0.5) / 34
        if x > 0.50 and consumato(0.75) or consumato(0.08):
            continue
        balla(SF, x, 3.805, 0.112, 0.014, 5)
        balla(SF, x, 3.905, 0.120, 0.015, 5)
        if i % 4 != 3:
            box(SO, x - 0.012, x + 0.012, 3.842, 3.872, 0.05, 0.0975)
            box(SO, x - 0.012, x + 0.012, 3.940, 3.970, 0.05, 0.1075)
    corsa(ST, due(PIANTA), [(0.0, 3.885), (0.0, 3.900), (0.015, 3.905), (0.018, 3.930), (0.008, 3.935), (0.008, 3.985), (0.024, 3.990), (0.024, 4.010), (0.032, 4.020), (0.060, 4.085), (0.066, 4.095), (0.066, 4.125), (0.0, 4.15)], -0.15)
    fondo(due(PIANTA), [(0.034, 4.022), (0.060, 4.084)])
    fila(due(PIANTA), 0.030, 0.062, lca.fogliolina(SF, 4.020, 4.088, 0.0, 0.034, 0.9, 0.012), 0.06)
    fila(due(PIANTA), 0.016, 0.040, lca.perla(SF, 3.918, 0.015), 0.10)
    lontana(SC, rett(-0.88, 0.88, 3.70, 4.0), 0.0, 0.125, False)


def rosone(x, z, d, r, petali=12, mezzo=False):
    """margherita a petali larghi; mezzo = solo la metà di sotto, il resto è consumato."""
    for i in range(petali):
        a = 2 * math.pi * (i + 0.5) / petali
        if mezzo and math.sin(a) > 0.15:
            continue
        scaglia(SF, x + 0.64 * r * math.cos(a), z + 0.64 * r * math.sin(a), math.cos(a), math.sin(a), r * 0.42, r * 0.66, d, r * 0.16)
    balla(SF, x, z, d, r * 0.30, 7)


def fregio(D):
    corsa(ST, due(PIANTA), [(0.0, 4.10), (0.0, 4.46)], -0.15)
    for x, r in ((0.0, 0.165), (-0.60, 0.115), (0.60, 0.115)):
        rosone(x, 4.330, 0.100, r, 14, True)
    corsa(ST, [(-0.90, 0.10), (0.90, 0.10)], [(0.0, 4.355), (0.018, 4.36), (0.022, 4.372), (0.030, 4.42), (0.034, 4.43)], -0.05)
    fondo([(-0.90, 0.10), (0.90, 0.10)], [(0.020, 4.364), (0.030, 4.418)])
    fila([(-0.90, 0.10), (0.90, 0.10)], 0.018, 0.074, lambda x, p: None if consumato(0.15) else scaglia(SF, x, 4.392, 0, -1, p * 0.80, 0.070, 0.0, 0.020), 0.06)
    for s in LAT:                                          # riquadri sulle lesene: rosa a sinistra e a destra, cornicetta su quelle strette
        c = s * 1.09
        anello(ST, rett(c - 0.125, c + 0.125, 4.185, 4.395), rett(c - 0.165, c + 0.165, 4.155, 4.425), [(0, 0.15), (0, 0.186), (0.5, 0.194), (1, 0.186), (1, 0.15)])
        box(FD, c - 0.122, c + 0.122, 4.188, 4.392, 0.15, 0.1715)
        rosone(c, 4.29, 0.170, 0.095, 8)
        c = s * 1.40
        anello(ST, rett(c - 0.060, c + 0.060, 4.195, 4.385), rett(c - 0.092, c + 0.092, 4.160, 4.420), [(0, 0.09), (0, 0.124), (0.5, 0.132), (1, 0.124), (1, 0.09)])
        box(FD, c - 0.058, c + 0.058, 4.198, 4.382, 0.09, 0.1115)
        posa(SF, D["rametto"], c, 4.20, 0.110, 0.85, kz=0.56)


CORN = [(0.0, 4.425), (0.012, 4.430), (0.030, 4.460), (0.038, 4.485), (0.045, 4.490), (0.045, 4.575), (0.105, 4.580), (0.115, 4.592), (0.170, 4.650), (0.180, 4.665), (0.262, 4.670), (0.262, 4.715), (0.270, 4.720), (0.276, 4.728), (0.292, 4.745), (0.322, 4.775), (0.330, 4.785)]


def fondo(pl, pr, piu=0.002):
    """striscia più scura dietro foglie, ovoli e dentelli: lo sporco che nella pietra vera resta negli incavi."""
    corsa(FD, pl, [(o + piu, z) for o, z in pr], -0.02)


def cornice():
    pl = due(PIANTA)
    corsa(ST, pl, CORN, -0.25)
    fondo(pl, [(0.030, 4.440), (0.038, 4.485)], 0.0)
    fondo(pl, [(0.045, 4.494), (0.045, 4.574)])
    fondo(pl, [(0.118, 4.596), (0.168, 4.648)])
    fondo(pl, [(0.278, 4.730), (0.292, 4.745), (0.318, 4.771)])
    corsa(CS, pl, [(0.322, 4.772), (0.332, 4.785), (0.332, 4.812), (0.0, 4.835)], -0.25)
    fila(pl, 0.022, 0.060, lca.fogliolina(SF, 4.432, 4.482, 0.0, 0.026, 0.9, 0.010), 0.06)
    lsi.dentelli(SF, pl, 4.497, 4.572, 0.045, 0.098, 0.082, 0.10)
    fila(pl, 0.128, 0.070, lambda x, p: None if consumato(0.06) else uovo(x, 4.622, 1, 0, p, 0.076, 0.0, 0.050), 0.10)
    fila(pl, 0.262, 0.105, lambda x, p: [box(SO, x + q * 0.020 - 0.010, x + q * 0.020 + 0.010, 4.682, 4.704, -0.02, 0.003) for q in LAT], 0.12)
    fila(pl, 0.292, 0.062, lambda x, p: scaglia(SC, x, 4.750, 0.25, 1, p * 0.92, 0.075, 0.0, 0.030), 0.10)


def timpano(D):
    """due spioventi interrotti in mezzo, dove sale la finestra; la cornice gira e torna al muro."""
    z0, z1, x0, x1, dm = 4.815, 5.45, 1.785, 0.60, 0.11
    for s in LAT:
        su = [(s * x0, z0), (s * x1, z1)]
        giu = [(x, z - 0.265) for x, z in su]
        if s > 0:
            su, giu = su[::-1], giu[::-1]
        k = lambda h: 1 - (0.265 - h) / 0.265              # da metri sotto l'orlo a parte della fascia
        pr = [(k(0.0), 0.0), (k(0.0), dm + 0.03), (k(0.030), dm + 0.045), (k(0.034), dm + 0.055), (k(0.085), dm + 0.055), (k(0.088), dm + 0.110), (k(0.135), dm + 0.165), (k(0.140), dm + 0.245), (k(0.180), dm + 0.250), (k(0.186), dm + 0.262),
              (k(0.240), dm + 0.325), (k(0.244), dm + 0.332), (k(0.244), 0.0)]
        aperto(ST, giu, su, pr)
        for a_, b_ in (((k(0.090), dm + 0.115), (k(0.133), dm + 0.166)), ((k(0.190), dm + 0.270), (k(0.238), dm + 0.326)), ((k(0.036), dm + 0.0575), (k(0.084), dm + 0.0575))):
            aperto(FD, giu, su, [(a_[0], 0.0), a_, b_, (b_[0], 0.0)])
        cima = [(x, z - 0.024) for x, z in su]
        aperto(CS, cima, su, [(0, 0.0), (0, dm + 0.335), (1, dm + 0.345), (1, 0.0)])
        t = math.atan2(su[1][1] - su[0][1], su[1][0] - su[0][0])
        ck = math.cos(t)
        dentelli_su(su, (-0.265 + 0.040) * ck, (-0.265 + 0.083) * ck, dm, dm + 0.096, 0.082)
        for x, z, tx, tz in in_fila(su, 0.078):            # fogliame sulle due gole
            if not consumato(0.05):
                scaglia(SC, x + tz * 0.050 * ck, z - tx * 0.050 * ck, -tz + 0.35 * tx * s, tx + 0.35 * tz * s, 0.070, 0.080, dm + 0.285, 0.036)
        for x, z, tx, tz in in_fila(su, 0.105):
            for q in LAT:
                e = q * 0.020
                box(SO, x + tx * e + tz * 0.105 * ck - 0.010, x + tx * e + tz * 0.105 * ck + 0.010, z + tz * e - tx * 0.105 * ck - 0.010, z + tz * e - tx * 0.105 * ck + 0.010, dm + 0.22, dm + 0.2505)
        for x, z, tx, tz in in_fila(su, 0.070):
            if not consumato(0.06):
                uovo(x + tz * 0.152 * ck, z - tx * 0.152 * ck, tx, tz, 0.068, 0.062, dm + 0.125, 0.046)
        # il giro di testa, dalla punta al muro
        pl = lato([(x1 + 0.03, 0.0), (x1 + 0.03, dm + 0.20)], 1)
        pl = [(s * x, d) for x, d in pl]
        if s < 0:
            pl = pl[::-1]
        pl = pl[::-1] if s > 0 else pl[::-1]
        corsa(ST, pl, [(0.0, z1 - 0.235), (0.012, z1 - 0.15), (0.028, z1 - 0.145), (0.028, z1 - 0.10), (0.050, z1 - 0.040), (0.058, z1 - 0.030), (0.058, z1 - 0.004), (0.0, z1 - 0.002)], -0.05)
        # il fondo del timpano, a foglie consumate
        prisma(FD, [(s * 1.62, 4.80), (s * 0.60, 4.80), (s * 0.60, 5.20)], 0.0, dm)
        for x in np.arange(0.68, 1.45, 0.075):
            for z in np.arange(4.85, 5.15, 0.062):
                if z < 4.80 + (1.55 - x) * 0.40 and (s < 0 or RNG.random() < 0.35):
                    a = RNG.uniform(-0.9, 0.9)
                    scaglia(SF, s * (x + RNG.uniform(-0.02, 0.02)), z, math.sin(a), math.cos(a), 0.062, 0.088, dm - 0.004, RNG.uniform(0.020, 0.045))
        lontana(SC, [(s * 1.80, 4.72), (s * 0.60, 5.36), (s * 0.60, 5.10), (s * 1.75, 4.60)], 0.05, dm + 0.30, False)


def faretto():
    """il faro di servizio posato sulla cornice, a sinistra della finestra."""
    prisma(FA, [(-0.62, 4.93), (-0.30, 4.86), (-0.28, 4.90), (-0.40, 5.05), (-0.60, 5.07)], 0.12, 0.36)
    prisma(VT, [(-0.60, 4.925), (-0.32, 4.865), (-0.30, 4.885), (-0.585, 4.945)], 0.14, 0.37)
    prisma(FE, [(-0.40, 4.89), (-0.13, 4.84), (-0.13, 4.90), (-0.36, 5.04)], 0.15, 0.31)
    tube(FE, (-0.46, 4.80, 0.24), (-0.46, 4.95, 0.24), 0.014, seg=5)


def finestra():
    a, b, z0, z1 = FIN
    w = 0.165
    d0 = [(a, z0), (a, z1), (b, z1), (b, z0)][::-1]
    f0 = [(a - w, z0), (a - w, z1 + w), (b + w, z1 + w), (b + w, z0)][::-1]
    aperto(ST, d0, f0, [(0.0, -0.22), (0.0, 0.100), (0.10, 0.112), (0.18, 0.104), (0.22, 0.130), (0.36, 0.140), (0.42, 0.158), (0.52, 0.166), (0.60, 0.160), (0.62, 0.186), (0.74, 0.206), (0.78, 0.211), (1.0, 0.211), (1.0, -0.05)])
    d = 0.0
    box(VT, a - 0.02, b + 0.02, z0, z1 + 0.02, d - 0.10, d - 0.060)
    for x0, x1, e in ((a, a + 0.060, 0.0), (b - 0.060, b, 0.0), (0.085, 0.175, 0.012)):
        box(LG, x0, x1, z0, z1, d - 0.08, d + e)
    for z, h, e in ((z1 - 0.030, 0.060, 0.0), (5.815, 0.100, 0.008)):
        box(LG, a, b, z - h / 2, z + h / 2, d - 0.08, d + e)
    for z in (6.445, 6.135, 5.485, 5.195, 4.900):
        box(LG, a + 0.05, b - 0.05, z - 0.016, z + 0.016, d - 0.075, d - 0.012)
    for x in (-0.125, 0.385):
        box(LG, x - 0.016, x + 0.016, z0, z1 - 0.05, d - 0.075, d - 0.010)


def porta():
    d = -0.12
    box(BU, -0.93, 0.93, 0.30, 3.90, -0.44, -0.30)
    box(PO, -VANO - 0.02, VANO + 0.02, SOGLIA - 0.03, ZV + 0.02, d - 0.08, d - 0.030)
    xs = [-0.80, -0.555, -0.235, 0.0, 0.235, 0.555, 0.80]
    zs = [0.93, 1.335, 1.570, 2.045, 2.290, 2.745, 2.985, 3.415, 3.68]
    box(PO, -VANO, VANO, SOGLIA - 0.02, zs[0], d - 0.05, d + 0.004)
    for i, x in enumerate(xs):
        box(PO, max(x - 0.028, -VANO), min(x + 0.028, VANO), zs[0] - 0.02, ZV, d - 0.05, d + (0.010 if i == 3 else 0.0))
    for z in zs:
        box(PO, -VANO, VANO, z - 0.026, min(z + 0.026, ZV), d - 0.05, d - 0.001)
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            q, f = rett(x0 + 0.062, x1 - 0.062, z0 + 0.066, z1 - 0.058), rett(x0 + 0.026, x1 - 0.026, z0 + 0.022, z1 - 0.022)
            anello(PL, q, f, [(0, d - 0.05), (0, d - 0.012), (0.35, d + 0.006), (0.62, d + 0.022), (1.0, d + 0.018), (1.0, d - 0.05)])
    kit.disc(FE, 0.285, 1.86, 0.030, d - 0.02, d + 0.012, 8)
    anello(FE, [(0.285 + 0.034 * math.cos(t), 1.825 + 0.034 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, False)], [(0.285 + 0.046 * math.cos(t), 1.825 + 0.046 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, False)],
           [(0, d + 0.012), (0, d + 0.026), (1, d + 0.026), (1, d + 0.012)])
    box(FE, 0.345, 0.375, 1.10, 1.33, d, d + 0.014)
    for z in (1.18, 2.20, 3.11):                           # i ganci di ferro della vecchia chiusura, nello stipite di sinistra
        tube(FE, (-VANO - 0.02, z + 0.045, 0.015), (-VANO + 0.045, z, -0.055), 0.016, 0.010, 5)


# ---- scalini, ringhiere, vasi, cartello --------------------------------------------------------------------------------------------
def scalini(D):
    lastra(GR, [(-1.52, 0.02), (-1.60, 0.36), (-1.50, 0.50), (-1.36, 0.555), (-0.55, 0.570), (0.35, 0.560), (1.02, 0.565), (1.20, 0.50), (1.30, 0.32), (1.34, 0.02)], -0.6, 0.375)
    lastra(GR, [(-1.47, 0.03), (-1.54, 0.34), (-1.44, 0.47), (-1.32, 0.515), (0.35, 0.525), (0.98, 0.525), (1.15, 0.46), (1.25, 0.30), (1.28, 0.03)], 0.36, 0.392)
    lastra(ST, [(-0.92, -0.30), (-0.92, 0.215), (0.92, 0.215), (0.92, -0.30)], 0.30, 0.610)
    lastra(GB, [(-0.93, -0.30), (-0.93, 0.225), (0.93, 0.225), (0.93, -0.30)], 0.605, SOGLIA)
    posa(GR, D["sasso"], -1.78, 0.18, 0.28, 1.0)
    posa(CS, D["sasso"], 1.42, 0.20, 0.36, 0.78, -1)


def ringhiera(x):
    f, r = 0.485, 0.165                                    # piedi davanti e dietro
    for d, z1 in ((f, 1.19), (r, 1.355)):
        box(FE, x - 0.022, x + 0.022, 0.38, z1, d - 0.012, d + 0.012)
        box(FE, x - 0.055, x + 0.055, 0.385, 0.402, d - 0.045, d + 0.045)
    k = lambda d: (f - d) / (f - r)
    tube(FE, (x, 0.455, f), (x, 0.60, r), 0.009, seg=5)
    for d in (0.385, 0.270):
        zb, zt = 0.455 + 0.145 * k(d), 1.19 + 0.165 * k(d)
        zm = (zb + zt) / 2 - 0.03
        tube(FE, (x, zb, d), (x, zt, d), 0.008, seg=5)
        for i in range(4):                                 # il cestello attorcigliato
            p = [(x + 0.026 * math.sin(t) * math.cos(1.6 * t / math.pi + i * math.pi / 2), zm - 0.045 * math.cos(t), d + 0.026 * math.sin(t) * math.sin(1.6 * t / math.pi + i * math.pi / 2)) for t in np.linspace(0, math.pi, 5)]
            for u, v in zip(p, p[1:]):
                tube(FE, u, v, 0.0045, seg=4)
    c = [(x, 1.355, r - 0.02), (x, 1.19, f), (x, 1.165, f + 0.045), (x, 1.135, f + 0.050)]
    for u, v in zip(c, c[1:]):
        tube(FE, u, v, 0.019, seg=6)
    tube(FE, (x, 0.60, r), (x + 0.02, 0.56, 0.05), 0.014, seg=5)


def vasi():
    # vaso rosso scuro con l'alberello, a sinistra
    x0, x1, z0, z1, d0, d1 = -2.42, -1.72, 0.18, 0.665, 0.04, 0.50
    t = 0.09
    v = [kit.P(x, z0, d) for x, d in ((x0 + t, d0 + 0.05), (x1 - t, d0 + 0.05), (x1 - t, d1 - 0.07), (x0 + t, d1 - 0.07))] + [kit.P(x, z1, d) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    kit.add(VR, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    corsa(VR, [(x0, d0), (x0, d1), (x1, d1), (x1, d0)], [(0.0, z1 - 0.05), (0.014, z1 - 0.045), (0.014, z1 + 0.01), (-0.02, z1 + 0.012)], -0.03)
    box(TR, x0 + 0.02, x1 - 0.02, z1 - 0.02, z1 + 0.004, d0 + 0.02, d1 - 0.02)
    cx, cd = (x0 + x1) / 2, (d0 + d1) / 2
    tronco = statue.curva([(cx + 0.02, 0.64, cd), (cx + 0.09, 0.76, cd + 0.02), (cx + 0.03, 0.90, cd), (cx + 0.10, 1.05, cd - 0.02)], 0.05)
    for u, w in zip(tronco, tronco[1:]):
        tube(TR, u, w, 0.024, seg=6)
    rng = np.random.default_rng(8)
    for px, pz, pd, r, h in ((cx + 0.22, 1.07, cd, 0.24, 0.085), (cx - 0.18, 0.98, cd + 0.04, 0.25, 0.10), (cx + 0.02, 1.18, cd - 0.03, 0.24, 0.10), (cx - 0.33, 0.83, cd + 0.03, 0.16, 0.09)):
        tube(TR, (cx + 0.05, 0.90, cd), (px, pz - 0.03, pd), 0.012, 0.006, 5)
        lathe(FO, px, pd, pz, [(-h * 0.75, r * 0.25), (-h * 0.45, r * 0.62), (0.0, r * 0.80), (h * 0.55, r * 0.55), (h * 0.80, r * 0.2)], seg=9, squash=0.72)
        for _ in range(34):
            a, e = rng.uniform(0, 2 * math.pi), rng.uniform(-0.7, 1.2)
            u = np.array((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)))
            p = np.array((px, pz, pd)) + u * (r * 0.82, h * 0.9, r * 0.60)
            statue.foglia(FO, tuple(p), tuple(p + u * 0.050 + rng.uniform(-0.020, 0.020, 3)), 0.017, (0, 1, 0.3), 0.004)
    # fioriera di cotto con la pianta a foglie lunghe, a destra
    x0, x1, z0, z1, d0, d1 = 1.60, 1.93, 0.13, 0.525, 0.05, 0.655
    v = [kit.P(x, z0, d) for x, d in ((x0 + 0.02, d0 + 0.02), (x1 - 0.02, d0 + 0.02), (x1 - 0.02, d1 - 0.02), (x0 + 0.02, d1 - 0.02))] + [kit.P(x, z1 - 0.03, d) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    kit.add(TC, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    giro = [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)]
    corsa(TC, giro, [(0.0, z1 - 0.055), (0.018, z1 - 0.050), (0.018, z1), (-0.012, z1 + 0.002)], -0.025)
    corsa(TC, giro, [(-0.012, z0 + 0.03), (0.006, z0 + 0.035), (0.006, z0 + 0.055), (-0.010, z0 + 0.06)], -0.03)
    box(TR, x0 + 0.02, x1 - 0.02, z1 - 0.05, z1 - 0.022, d0 + 0.02, d1 - 0.02)
    cx, cd = (x0 + x1) / 2, (d0 + d1) / 2 - 0.02
    tube(TR, (cx, 0.48, cd), (cx + 0.01, 0.98, cd), 0.018, 0.012, 6)
    for i in range(34):
        a, z = i * 2.399, 0.62 + 0.40 * (i / 34)
        e = 0.15 + 0.85 * (i / 34)
        l = 0.36 * (1 - 0.25 * abs(i / 17 - 1))
        u = np.array((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)))
        p0 = np.array((cx, z, cd))
        p1 = p0 + u * l * 0.55
        p2 = p1 + (u * (1, 0.35, 1) + (0, -0.32, 0)) * l * 0.55
        if p1[2] < 0.03 or p2[2] < 0.03:
            continue
        statue.foglia(FO, tuple(p0 + u * 0.02), tuple(p1), 0.026, (0, 1, 0.2), 0.008)
        statue.foglia(FO, tuple(p1 - u * 0.03), tuple(p2), 0.034, (0, 1, 0.2), 0.010)


def cartello():
    """la targa marrone delle chiese del centro storico, sul suo palo."""
    x, d = 2.04, 0.37
    lathe(FE, x, d, 0.0, [(-0.30, 0.046), (1.16, 0.046), (1.17, 0.056), (1.19, 0.056), (1.20, 0.044), (1.225, 0.044), (1.23, 0.054), (1.25, 0.054), (1.26, 0.034), (2.06, 0.034), (2.07, 0.046), (2.09, 0.046), (2.10, 0.034), (2.125, 0.034), (2.13, 0.044), (2.15, 0.044), (2.16, 0.028), (2.74, 0.028)], seg=10)
    a, b, z0, z1 = 1.735, 2.345, 2.725, 3.130
    box(FE, a, b, z0, z1, d - 0.022, d + 0.010)
    box(CA, a + 0.018, b - 0.018, z0 + 0.018, z1 - 0.018, d, d + 0.016)
    e, k = 0.034, 0.030                                    # filetto chiaro con gli angoli rientrati
    p = [(a + e + k, z0 + e), (b - e - k, z0 + e), (b - e - k, z0 + e + k), (b - e, z0 + e + k), (b - e, z1 - e - k), (b - e - k, z1 - e - k), (b - e - k, z1 - e), (a + e + k, z1 - e), (a + e + k, z1 - e - k), (a + e, z1 - e - k), (a + e, z0 + e + k), (a + e + k, z0 + e + k)]
    for u, w in zip(p, p[1:] + p[:1]):
        box(LC, min(u[0], w[0]) - 0.0025, max(u[0], w[0]) + 0.0025, min(u[1], w[1]) - 0.0025, max(u[1], w[1]) + 0.0025, d + 0.010, d + 0.0185)
    for t, z, h, l in (("Confraternita", 3.040, 0.048, 0.32), ("di San Giuseppe", 2.980, 0.048, 0.38), ("e della Buona Morte", 2.918, 0.048, 0.47), ("già chiesa dei Santi Pietro e Paolo", 2.848, 0.030, 0.45), ("sec. XVI", 2.808, 0.028, 0.12)):
        kit.inscription(t, x - l / 2, x + l / 2, z, h, d + 0.019, LC)
    for q in LAT:
        chiocciola(FE, x + q * 0.062, 2.680, 0.036, d - 0.008, d + 0.008, q, 1.3, 0.22)


# ---- dietro la facciata ------------------------------------------------------------------------------------------------------------
def corpi():
    """terrazze a tre quote dietro il muro, la torretta imbiancata e il cortiletto di dietro (dalle ortofoto: altezze stimate)."""
    def vasca(pianta, z, zp, sp=0.32, mat=LA):
        """blocco con la terrazza a quota z e il parapetto attorno fino a zp."""
        lastra(mat, pianta, -1.2, z - 0.02)
        c = (sum(p[0] for p in pianta) / len(pianta), sum(p[1] for p in pianta) / len(pianta))
        dentro = [(x + (c[0] - x) * sp / max(abs(x - c[0]), 0.5), d + (c[1] - d) * sp / max(abs(d - c[1]), 0.5)) for x, d in pianta]
        lastra(TT, dentro, z - 0.10, z)
        for i in range(len(pianta)):
            j = (i + 1) % len(pianta)
            lastra(mat, [pianta[i], pianta[j], dentro[j], dentro[i]], z - 0.05, zp)
    vasca([(-14.38, -0.86), (-7.32, -0.75), (-7.32, -7.6), (-14.0, -8.3)], 12.30, 12.62)
    vasca([(-14.0, -8.28), (-8.28, -7.68), (-8.28, -10.6), (-13.8, -10.7)], 9.60, 11.40)
    vasca([(-7.30, -0.74), (6.55, -0.74), (6.42, -10.65), (-1.70, -10.48), (-1.70, -11.05), (-7.30, -10.80)], 13.20, 13.55)
    vasca([(6.57, -0.74), (13.28, -0.74), (11.90, -12.28), (6.32, -11.48)], 12.20, 12.62)
    # la torretta, poco sopra i cinque metri dal terrazzo
    t = [(-8.30, -6.45), (-4.60, -6.45), (-4.60, -10.05), (-8.30, -10.05)]
    vasca(t, 17.05, 17.45, 0.26)
    giro = [(x, d) for x, d in (t[3], t[0], t[1], t[2], t[3])]
    corsa(LA, giro, [(0.0, 16.86), (0.05, 16.90), (0.09, 16.98), (0.09, 17.06), (0.0, 17.09)], -0.10)
    for x, d in ((-14.35, -1.5), (-13.85, -10.0)):         # le due finestrelle sul fianco del vicolo (si vedono nell'ortofoto del 2016)
        prima = volto(x, d, -math.pi / 2)
        anello(LA, rett(-0.22, 0.22, 10.35, 10.95), rett(-0.32, 0.32, 10.25, 11.05), [(0, -0.15), (0, 0.03), (1, 0.03), (1, -0.15)])
        box(BU, -0.23, 0.23, 10.34, 10.96, -0.10, 0.015)
        kit.frame[:] = prima


def masse():
    """collisioni: pochi blocchi al posto dei pezzi fini."""
    def f():
        m = piega(XS)
        for a, b in ((XS, -8.4), (-8.4, -2.2)):
            box(MB, a, b, -1.2, 13.0, -0.85, piega((a + b) / 2) + 0.02)
        box(MB, -2.2, -0.80, -1.2, 14.1, -0.85, 0.01)
        box(MB, 0.80, XD, -1.2, 14.1, -0.85, 0.01)
        box(MB, -0.81, 0.81, ZV, 14.1, -0.85, 0.01)
        box(PO, -0.81, 0.81, 0.0, 3.8, -0.8, -0.10)
        lastra(MB, [(-16.3, m), (XS + 0.1, m), (-13.85, -10.75), (-14.95, -10.75)], -1.2, 8.5)
        for s in LAT:
            box(ST, *tra(s, 0.80, 1.55), 0.0, 4.5, -0.1, 0.18)
        box(ST, -1.75, 1.75, 4.45, 4.85, -0.1, 0.44)
        lastra(GR, [(-1.52, 0.02), (-1.58, 0.40), (-1.36, 0.555), (1.02, 0.565), (1.28, 0.36), (1.34, 0.02)], -0.6, 0.392)
        box(GB, -0.93, 0.93, 0.3, SOGLIA, -0.3, 0.225)
        for x in (-1.09, 0.80):
            box(FE, x - 0.03, x + 0.03, 0.3, 1.30, 0.14, 0.52)
        box(VR, -2.42, -1.72, 0.0, 0.67, 0.04, 0.50)
        box(TC, 1.60, 1.93, 0.0, 0.53, 0.05, 0.655)
        box(FE, 1.99, 2.09, -0.3, 2.74, 0.32, 0.42)
        lastra(LA, [(-14.4, -0.7), (13.3, -0.7), (11.9, -12.28), (6.3, -11.48), (6.42, -10.65), (-13.8, -10.7)], -1.2, 12.6)
        box(LA, -8.3, -4.6, 12.5, 17.4, -10.05, -6.45)
    solo_urto(f)


# ---- texture -----------------------------------------------------------------------------------------------------------------------
def intonaco():
    """tre texture da 7 metri che continuano una nell'altra: chiazze larghe, rappezzi, e le colature sotto le due quote della cimasa."""
    n, rng = 256, np.random.default_rng(1720)

    def morbida(c):
        m = nuvole(rng, n, c)
        for asse in (0, 1):                                # sfocata tre volte: via gli spigoli dritti delle celle
            for _ in range(3):
                m = sum(np.roll(m, k, asse) for k in range(-n // c // 3, n // c // 3 + 1)) / (n // c // 3 - (-n // c // 3) + 1)
        return m / max(1e-6, np.abs(m).max())
    largo, medio, fino = morbida(4), morbida(8), nuvole(rng, n, 32)         # si ripetono anche in verticale: la giunta non si vede
    z = (np.arange(n) + 0.5) / n * 7 + 7
    x = (np.arange(n) + 0.5) / n * 7
    fili = np.interp(np.arange(n), np.arange(0, n, 3), rng.uniform(0, 1, len(range(0, n, 3)))) ** 2.2
    base = np.array(kit.COLORS[MB]) * (1 + 0.040 * largo + 0.035 * medio + 0.030 * fino)[..., None]
    fuori = {}
    for nome, cima, lungo in ((MB, None, 0), (MA, 12.62, 1.05), (MC, 13.76, 1.15)):
        t = base * (1 + 0.022 * rng.uniform(-1, 1, (n, n)))[..., None]
        if cima:
            q = (cima - z) / lungo
            k = np.where((q > -0.03) & (q < 1), np.clip(1 - q, 0, 1), 0)[:, None]
            colpi = 0.55 * np.clip(k * 1.5 + fili[None] * 1.1 - 1.05, 0, 1)[..., None]
            t = t * (1 - colpi) + np.array((0.52, 0.43, 0.31)) * colpi
        for _ in range(11):                                # rappezzi e graffi chiari, lontani dalla giunta
            cx, cz, r = rng.uniform(0, 7), rng.uniform(0.7, 6.3), rng.uniform(0.05, 0.20)
            dx = np.abs(x - cx)
            m = np.hypot(np.minimum(dx, 7 - dx)[None], (z - 7 - cz)[:, None] * rng.uniform(0.6, 1.6)) + 0.16 * fino
            t[m < r] = t[m < r] * 0.86 + np.array((0.93, 0.80, 0.61)) * 0.14
        fuori[nome] = salva(nome, np.clip(t, 0, 1), FILE)
    return fuori


def tufo(nome, seme, fori, forza):
    """pietra leccese mangiata dal sale: chiazze calde e fredde, buchetti piccoli, più fitti dove la pietra è malata."""
    n, rng = 128, np.random.default_rng(seme)
    male = np.clip(0.5 + nuvole(rng, n, 8) * 1.6, 0, 1)
    t = 1 + forza * (0.9 * nuvole(rng, n, 4) + 0.9 * nuvole(rng, n, 16) + 0.5 * nuvole(rng, n, 64)) + rng.uniform(-0.05, 0.05, (n, n))
    for _ in range(fori):
        a, b = rng.integers(n), rng.integers(n)
        if rng.random() < male[b, a]:
            q = rng.uniform(0.74, 0.90)
            t[b, a] *= q
            t[b, (a + 1) % n] *= (1 + q) / 2
            t[(b - 1) % n, a] *= 1.05
    caldo = 0.035 * nuvole(rng, n, 4)
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None] * np.stack((1 + caldo, np.ones((n, n)), 1 - 1.6 * caldo), -1), 0, 1), FILE)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    muri()
    scrostature()
    for s in LAT:
        stipite(D, s)
    architrave()
    fregio(D)
    cornice()
    timpano(D)
    faretto()
    finestra()
    porta()
    scalini(D)
    for x in (-1.09, 0.80):
        ringhiera(x)
    vasi()
    cartello()
    corpi()
    masse()
    for m in (SC, SO, BU, FD):                                 # materiali usati solo da lontano: un sassolino murato li fa esistere
        box(m, -0.02, 0.02, 8.0, 8.04, -0.5, -0.46)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.25
    ob["lod1_fermi"] = ",".join((MA, MC, MB, UM, MI, SB, GR, GB, LA, TT, VT, CA, VR, TC))
    ob["lod1_via"] = ",".join((SF, SO, LC, PL))
    if not bozza:
        piazza = [(x, -5 - d, z) for x, d, z in ((0, 4, 1.5), (-5, 3.5, 1.5), (5, 3.5, 1.5), (-10, 4, 1.5), (9, 4, 1.5), (2.5, 2, 1.5), (-2.5, 2, 1.5), (0, 5, 8), (0.8, 1.2, 1.5))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=piazza, suolo=-0.9))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1649, {
        UM: r(0.10, 0.01), MI: r(0.05), SB: r(0.07), SO: r(0.08), PO: r(0.16, 0.012), PL: r(0.14, 0.012), LG: r(0.14, 0.008), VT: r(0.08, 0.0), FE: r(0.08, 0.004), GR: r(0.12, 0.03), GB: r(0.09, 0.02), BU: r(0.05, 0.0), VR: r(0.07, 0.004), TC: r(0.07, 0.004),
        FO: r(0.22, 0.02), TR: r(0.15, 0.02), CA: r(0.04, 0.0), LC: r(0.02, 0.0), FA: r(0.08, 0.004), MM: r(0.04, 0.004), LA: ("rumore", 128, 0.045, 0.003), TT: ("conci", 128, 8, 8, 0.05, 0.90, 0.10)})
    img.update(intonaco())
    for nome, seme, fori, forza in ((ST, 3, 900, 0.10), (FD, 7, 500, 0.10), (SC, 4, 700, 0.09), (SF, 5, 500, 0.09), (CS, 6, 1100, 0.16)):
        img[nome] = tufo(nome, seme, fori, forza)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
