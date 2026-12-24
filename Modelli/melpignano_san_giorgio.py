"""
Piazza San Giorgio a Melpignano, il lato della chiesa: Chiesa Madre di San Giorgio col portale del santo a cavallo, Torre dell'Orologio col castello di ferro
delle campane, Cappella dell'Assunta col portale barocco e le finestre traforate, sagrato a due gradini coi lampioni.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/melpignano_san_giorgio.blend --python Modelli/melpignano_san_giorgio.py [-- bozza]
    blender -b Modelli/melpignano_san_giorgio.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme più le ortofoto e la Carta Tecnica (Tools/sorgenti/melpignano_san_giorgio/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x dall'asse della porta della chiesa (a destra di chi guarda), d sporgenza verso chi guarda (0 = facciata), z dalla soglia della porta:
la piazza sta ZT più in basso, ai piedi dei gradini.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import nuvole, salva, tondo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, punte, sagoma, solido, specchia, su_faccia  # noqa: E402

ID = "melpignano_san_giorgio"
P_, FILE = "msg_", "melpignano_sg_"
PI, PA, CO, LI, PT, ST, ZO, TB, TM, TA, IN, CA, MC, MD, TR, RO, VP, LG, VT, IF, FE, GB, MA, SC, QU, BZ, BU, SA, GR, PL, CP, TG = (P_ + n for n in (
    "pietra", "attico", "cornici", "licheni", "portale", "statue", "zoccolo", "torre_bassa", "torre_media", "torre_alta", "intonaco", "cappella", "macchie", "macchie_scure", "terrazze", "porta_rossa", "porta_verde",
    "porta_legno", "vetro", "infissi", "ferro", "globi", "marmo", "scritte", "quadrante", "bronzo", "buio", "sagrato", "gradini", "pluviale", "campanile", "transenne"))
kit.COLORS.update({
    PI: (0.855, 0.785, 0.65), PA: (0.755, 0.69, 0.56), CO: (0.665, 0.625, 0.53), LI: (0.50, 0.40, 0.27), PT: (0.85, 0.765, 0.635), ST: (0.72, 0.68, 0.59), ZO: (0.755, 0.69, 0.56), TB: (0.875, 0.80, 0.655), TM: (0.845, 0.75, 0.595),
    TA: (0.775, 0.71, 0.58), IN: (0.70, 0.67, 0.60), CA: (0.84, 0.745, 0.58), MC: (0.775, 0.71, 0.59), MD: (0.655, 0.605, 0.51), TR: (0.70, 0.68, 0.62), RO: (0.47, 0.265, 0.195), VP: (0.31, 0.44, 0.38), LG: (0.34, 0.265, 0.195),
    VT: (0.50, 0.525, 0.545), IF: (0.33, 0.32, 0.30), FE: (0.13, 0.13, 0.14), GB: (0.90, 0.89, 0.76), MA: (0.875, 0.87, 0.845), SC: (0.56, 0.55, 0.52), QU: (0.94, 0.94, 0.92), BZ: (0.235, 0.25, 0.225), BU: (0.055, 0.05, 0.045),
    SA: (0.64, 0.595, 0.515), GR: (0.665, 0.625, 0.545), PL: (0.27, 0.195, 0.165), CP: (0.76, 0.69, 0.565), TG: (0.80, 0.64, 0.42)})
kit.TILE.update({PI: 4.0, PA: 3.6, CO: 2.0, LI: 1.2, PT: 1.6, ST: 1.2, ZO: 2.4, TB: 3.0, TM: 4.0, TA: 3.0, IN: 4.0, CA: 4.0, MC: 1.2, MD: 1.2, TR: 3.0, RO: 1.2, VP: 1.0, LG: 1.0, VT: 1.0, IF: 1.0, FE: 1.0, GB: 1.0, MA: 2.0, SC: 1.0, QU: 1.0,
                 BZ: 1.0, BU: 1.0, SA: 3.0, GR: 2.4, PL: 1.0, CP: 3.6, TG: 1.0})
A, B = (-7.6, -8.0), (7.6, -8.0)                           # il punto del luogo sta 8 m dietro la facciata, sull'asse della porta

ZT = 0.52
FONDO = -1.6                                               # i muri scendono un metro sotto la piazza
_P = kit.P


def alza(x, z, d):
    return _P(x, z + ZT, d)


kit.P = alza                                               # tutte le quote di questo file partono dalla soglia della porta, il modello dalla piazza

LAT = (1, -1)
W0, W1 = -7.60, 6.62                                       # spigoli della facciata: a destra comincia la torre
XA = -0.10                                                 # asse dell'attico, appena a sinistra di quello della porta
T0, T1 = 6.66, 11.72                                       # torre dell'orologio
K0, K1, KD = 11.85, 21.45, -0.12                           # cappella dell'Assunta, un palmo più indietro
KC = 16.53                                                 # asse del suo portale


def lato(s, p, c=0.0):
    """contorno di destra (x dall'asse c) portato a sinistra se s = -1."""
    return [(c + s * x, z) for x, z in p][::s]


def pianta(s, pl, c=0.0):
    """linea di pianta (x, d) di destra portata a sinistra se s = -1, sempre percorsa da sinistra a destra."""
    return [(c + x, d) for x, d in pl] if s > 0 else [(c - x, d) for x, d in pl][::-1]


def disegno(mat, contorno, d0, d1, fori=()):
    solido(mat, contorno, [(c, None) for c in fori], d0, d1)


def interpola(mezzo, z):
    """mezza larghezza del contorno (dall'alto in basso) alla quota z."""
    out = [xa + (xb - xa) * (z - za) / (zb - za) for (xa, za), (xb, zb) in zip(mezzo, mezzo[1:]) if za != zb and min(za, zb) <= z <= max(za, zb)]
    return max(out) if out else 0.0


def ellisse(x, z, a, b, n=20):
    return [(x + a * math.cos(2 * math.pi * k / n), z + b * math.sin(2 * math.pi * k / n)) for k in range(n)]


def arco_vano(c, z0, zi, r, n=12):
    """vano ad arco tondo: soglia z0, imposta zi, raggio r."""
    return [(c - r, z0), (c + r, z0)] + [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]


FOGLIA = [(0, 1), (0.20, 0.80), (0.14, 0.58), (0.42, 0.62), (0.56, 0.38), (0.34, 0.24), (0.60, 0.10), (0.52, -0.20), (0.26, -0.22), (0.30, -0.60), (0, -0.60)]


def foglia(mat, x, z, k, ang, d0, d1):
    """ciuffo d'acanto piatto col dorso rialzato, girato di ang (radianti, 0 = in su)."""
    c, s = math.cos(ang), math.sin(ang)
    p = [(x + k * (a * c - b * s), z + k * (a * s + b * c)) for a, b in specchia(FOGLIA)]
    prisma(mat, p, d0, d1)
    nastro(mat, [(x + k * (-b * s), z + k * (b * c)) for b in (-0.55, 0.0, 0.55, 0.92)], [0.20 * k, 0.22 * k, 0.16 * k, 0.05 * k], d1 - 0.01, d1 + 0.07 * k ** 0.5)


def striscia(mat, x, z0, z1, w, rnd, d):
    """colatura d'acqua disegnata sul muro: bordi mossi, si assottiglia verso il basso e serpeggia appena."""
    n = max(4, round((z1 - z0) / 0.32))
    v, c = [], x
    for k in range(n + 1):
        t = k / n                                          # 0 = in cima
        largo = w * 0.5 * (1.0 if t < 0.35 else max(0.10, 1 - (t - 0.35) * 1.38))
        c += rnd.uniform(-0.05, 0.05) * w if k else 0.0
        v += [kit.P(c - largo * rnd.uniform(0.72, 1.18), z1 - (z1 - z0) * t, d), kit.P(c + largo * rnd.uniform(0.72, 1.18), z1 - (z1 - z0) * t, d)]
    kit.add(mat, v, [[2 * k + 2, 2 * k + 3, 2 * k + 1, 2 * k] for k in range(n)])


def colatura(x, z0, z1, w, seme, d=0.0, scure=3):
    """macchia sotto le cornici: un alone largo e dentro qualche riga più scura di lunghezza diversa."""
    rnd = random.Random(seme)
    striscia(MC, x, z0, z1, w * 1.25, rnd, d + 0.010)
    for k in range(scure):
        e = (k + 0.5) / scure - 0.5
        striscia(MD, x + e * w * 0.8, z1 - (z1 - z0) * (0.88 if k == scure // 2 else rnd.uniform(0.25, 0.6)), z1, w * (0.62 if scure == 1 else rnd.uniform(0.28, 0.42)), rnd, d + 0.018)


# ---- facciata della chiesa -----------------------------------------------------------------------------------------------------------------
FIN_D = [(0, 10.72), (0.22, 10.66), (0.42, 10.48), (0.55, 10.22), (0.60, 10.08), (0.60, 9.85), (0.62, 9.55), (0.73, 9.25), (0.86, 8.98), (0.91, 8.62), (0.87, 8.28), (0.73, 7.97), (0.50, 7.76), (0.42, 7.67), (0, 7.65)]
FIN_F = [(0, 11.12), (0.35, 11.05), (0.66, 10.82), (0.86, 10.52), (0.92, 10.20), (0.87, 9.85), (0.88, 9.65), (1.0, 9.36), (1.14, 9.05), (1.20, 8.62), (1.15, 8.18), (1.0, 7.88), (0.97, 7.70), (0.97, 7.44), (0, 7.44)]
LAT_D = [(0, 8.75), (0.24, 8.67), (0.40, 8.50), (0.45, 8.33), (0.44, 8.15), (0.56, 7.97), (0.69, 7.68), (0.69, 7.38), (0.62, 7.20), (0.52, 7.06), (0.52, 6.88), (0, 6.88)]
LAT_F = [(0, 8.99), (0.34, 8.92), (0.58, 8.70), (0.72, 8.58), (0.70, 8.28), (0.80, 8.05), (0.92, 7.72), (0.93, 7.35), (0.86, 7.10), (0.77, 6.97), (0.77, 6.66), (0, 6.66)]
FC = -0.06                                                 # asse del finestrone
FINESTRE = ((-5.05, 0.0), (4.92, 0.05))


def facciata():
    lat_ = [([(x, z + e) for x, z in specchia(LAT_D, c)], [(x, z + e) for x, z in specchia(LAT_F, c)]) for c, e in FINESTRE]
    fin = specchia(FIN_D, FC)
    solido(PI, rett(W0, W1, FONDO, 12.02), [(fin, None), (rett(-0.90, 0.90, -0.03, 3.18), None)] + [(a, None) for a, _ in lat_], -0.75, 0.0)
    finestra(fin, specchia(FIN_F, FC), FIN_D, FC, 0.0, (8.42, 9.18, 9.98), 1.0)
    for (a, b), (c, e) in zip(lat_, FINESTRE):
        finestra(a, b, LAT_D, c, e, (7.45, 8.08), 0.8)
        box(CO, c - 0.80, c + 0.80, 6.62 + e, 6.70 + e, -0.05, 0.13)
    # cappello del finestrone, mascherina in chiave, cartiglio sotto
    linea = [(FC - 1.27, 11.13), (FC - 1.02, 11.19)] + [(FC + 0.86 * math.sin(t) / math.sin(0.95), 11.65 - 0.44 * (1 - math.cos(t)) / (1 - math.cos(0.95))) for t in (0.95 * k / 6 for k in range(-6, 7))] + [(FC + 1.02, 11.19), (FC + 1.27, 11.13)]
    sagoma(CO, linea, [(-0.06, 0.04), (0.0, 0.07), (0.04, 0.10), (0.07, 0.18), (0.13, 0.22), (0.17, 0.22), (0.20, 0.02)], 0.0, -0.08)
    sagoma(PI, [(x, z) for x, z in linea[1:-1]], [(-0.40, 0.02), (-0.36, 0.055), (-0.06, 0.055)], 0.0, -0.08)
    for s in LAT:
        box(PI, *sorted((FC + s * 0.86, FC + s * 1.10)), 10.62, 10.78, -0.05, 0.12)
        box(PI, *sorted((FC + s * 0.88, FC + s * 1.04)), 10.42, 10.62, -0.05, 0.07)
    posa(PT, scultura.bestiario()["testina_piccola"], FC, 10.98, 0.08, 0.75)
    cart = specchia([(0, 7.24), (0.12, 7.29), (0.30, 7.30), (0.46, 7.22), (0.53, 7.07), (0.46, 6.93), (0.30, 6.86), (0.12, 6.87), (0, 6.92)], FC)
    dentro = [(FC + (x - FC) * 0.86, 7.08 + (z - 7.08) * 0.76) for x, z in cart]
    disegno(PI, cart, -0.05, 0.03)
    anello(PT, dentro, cart, [(0, 0.02), (0, 0.045), (0.5, 0.07), (1, 0.05), (1, -0.02)])
    for s in LAT:
        chiocciola(PT, FC + s * 0.11, 7.26, 0.07, 0.02, 0.085, s, 1.2, 0.4)
        chiocciola(PT, FC + s * 0.11, 6.89, 0.055, 0.02, 0.08, s, 1.2, 0.4)
        chiocciola(PT, FC + s * 0.49, 7.08, 0.06, 0.02, 0.08, -s, 1.2, 0.4)
    for x in (-4.67, 4.25):                                # feritoie
        box(BU, x - 0.025, x + 0.025, 10.56, 10.84, -0.02, 0.012)
    # zoccolo, cornicione
    for a, b in ((W0, -1.50), (1.50, W1)):
        pl = [(a, 0.0), (b, 0.0)] if a != W0 else [(W0, -0.9), (W0, 0.0), (b, 0.0)]
        corsa(ZO, pl, [(0.045, FONDO), (0.045, 0.72), (0.03, 0.78), (0.0, 0.84)], -0.1)
    pl = [(W0 + 0.3, -0.75), (W0, -0.75), (W0, 0.0), (W1 + 0.02, 0.0)]
    corsa(CO, pl, [(0.0, 11.78), (0.03, 11.80), (0.03, 11.90), (0.06, 11.93), (0.06, 12.02), (0.12, 12.08), (0.18, 12.16), (0.22, 12.18), (0.22, 12.28), (0.27, 12.33), (0.30, 12.40), (0.30, 12.43), (0.0, 12.47)], -0.3)
    corsa(LI, pl, [(0.27, 12.425), (0.27, 12.445), (0.0, 12.485)], -0.2)
    # l'acqua del tetto ha macchiato la pietra sempre negli stessi punti
    for i, (x, a, b, w, n) in enumerate(((-6.12, 5.2, 11.78, 0.58, 3), (-6.55, 2.6, 11.78, 0.26, 1), (-2.60, 1.6, 11.78, 0.42, 3), (-7.30, 5.0, 11.78, 0.26, 1), (-5.35, 10.4, 11.78, 0.75, 3), (-3.35, 8.6, 11.78, 0.34, 2),
                                         (2.62, 9.9, 11.78, 0.30, 2), (3.40, 9.5, 11.78, 0.34, 2), (4.95, 9.35, 11.78, 0.40, 3), (5.62, 9.7, 11.78, 0.34, 2), (6.36, 8.3, 11.78, 0.24, 1), (-1.74, 0.9, 5.8, 0.30, 2), (1.70, 2.2, 5.8, 0.20, 1),
                                         (-5.72, 1.4, 6.62, 0.34, 1), (5.55, 5.2, 6.68, 0.20, 1), (-0.9, 11.42, 11.78, 0.3, 1))):
        colatura(x, a, b, w, 11 + i, 0.0, n)


def finestra(dentro, fuori, mezzo, c, e, traverse, k):
    """finestra mistilinea: strombo, mostra a gola, vetro con le traverse di ferro."""
    anello(PI, dentro, fuori, [(0, -0.72), (0, -0.05), (0.06, 0.03), (0.30, 0.06), (0.42, 0.03), (0.58, 0.03), (0.70, 0.085), (0.90, 0.085), (1, 0.04), (1, -0.05)])
    solido(VT, dentro, [], -0.62, -0.50)
    for z in traverse:
        x = interpola(mezzo, z)
        box(IF, c - x, c + x, z + e - 0.05, z + e + 0.05, -0.52, -0.44)


# ---- attico ------------------------------------------------------------------------------------------------------------------------------
ALA = [(6.30, 13.24), (5.95, 13.33), (5.55, 13.55), (5.10, 13.95), (4.70, 14.42), (4.35, 14.98), (4.10, 15.45), (3.90, 15.85)]
ARC_R, ARC_Z = 2.02, 15.30                                 # arco del fastigio: raggio e centro


def arco_alto(r, n=16, z0=16.05):
    t0 = math.asin((z0 - ARC_Z) / r)
    return [(r * math.cos(t), ARC_Z + r * math.sin(t)) for t in (t0 + (math.pi / 2 - t0) * k / n for k in range(n + 1))]


def attico():
    mezzo = [(0, 17.32)] + arco_alto(ARC_R)[-2::-1] + [(3.80, 16.05), (3.88, 15.85)] + ALA[-2::-1] + [(6.30, 12.40)]
    nic = arco_vano(XA - 0.01, 13.93, 15.60, 0.50)
    solido(PA, specchia(mezzo, XA), [(nic, -0.46)], -0.62, 0.0)
    # fascia di base con la cornicetta, dadi sotto le lesene e agli spigoli
    solido(PA, rett(-7.0, W1, 12.40, 13.06), [], -0.55, 0.06)
    pl = [(-7.0, -0.55), (-7.0, 0.11), (-6.45, 0.11), (-6.45, 0.06), (XA - 3.53, 0.06), (XA - 3.53, 0.12), (XA - 2.93, 0.12), (XA - 2.93, 0.06), (XA + 2.93, 0.06), (XA + 2.93, 0.12), (XA + 3.53, 0.12), (XA + 3.53, 0.06), (6.20, 0.06), (6.20, 0.11), (W1, 0.11)]
    corsa(CO, pl, [(0.0, 12.98), (0.03, 13.0), (0.05, 13.05), (0.10, 13.08), (0.10, 13.15), (0.0, 13.19)], -0.18)
    corsa(LI, pl, [(0.085, 13.148), (0.085, 13.165), (0.0, 13.20)], -0.14)
    for a, b, d in ((-7.0, -6.45, 0.11), (6.20, W1, 0.11), (XA - 3.53, XA - 2.93, 0.12), (XA + 2.93, XA + 3.53, 0.12)):
        box(PA, a, b, 12.42, 13.0, -0.3, d)
    D, Q = scultura.santi(), scultura.bestiario()
    for s in LAT:
        sx = lambda a, b: sorted((XA + s * a, XA + s * b))
        # lesene a bugne
        box(PA, *sx(2.96, 3.44), 13.15, 15.95, -0.1, 0.045)
        for k in range(11):
            box(PA, *sx(2.94, 3.46), 13.24 + 0.246 * k, 13.24 + 0.246 * k + 0.19, 0.0, 0.105)
        # ala curva col suo cordolo e il ricciolo in cima
        ala = [(x, z) for x, z in curva(ALA, 3)]
        sagoma(CO, [(XA + s * x, z) for x, z in ala][::-s], [(-0.17, 0.03), (-0.13, 0.08), (-0.02, 0.10), (0.03, 0.13), (0.09, 0.13), (0.10, 0.0)], 0.0, -0.6)
        solido(CO, tondo(XA + s * 3.95, 16.02, 0.19, 14), [], -0.45, 0.07)
        chiocciola(CO, XA + s * 3.95, 16.02, 0.20, 0.03, 0.14, -s, 1.5, 0.30)
        # cornice sopra le lesene e tratto piano fino all'arco
        pl = pianta(s, [(1.86, 0.0), (2.72, 0.0), (2.72, 0.10), (3.66, 0.10), (3.66, -0.45)], XA)
        corsa(CO, pl, [(0.0, 15.86), (0.03, 15.88), (0.05, 15.94), (0.11, 16.0), (0.14, 16.02), (0.14, 16.09), (0.0, 16.13)], -0.12)
        box(PA, *sx(2.72, 3.66), 15.8, 16.10, -0.5, 0.10)
        pinnacolo(XA + s * 3.20)
        # statue agli spigoli sui dadi a voluta
        c = -6.62 if s < 0 else 6.24
        disegno(CO, [(c + s * x, z) for x, z in ((0.36, 13.17), (0.36, 13.72), (0.30, 13.90), (-0.30, 13.90), (-0.34, 13.70), (-0.44, 13.42), (-0.62, 13.24), (-0.62, 13.17))], -0.46, 0.05)
        chiocciola(CO, c - s * 0.02, 13.55, 0.27, 0.0, 0.12, -s, 1.8, 0.24)
        box(CO, c - 0.31, c + 0.31, 13.86, 13.97, -0.48, 0.09)
        posa(ST, D["palma" if s < 0 else "orante"], c, 13.96, -0.19, 1.40 / 1.70 if s < 0 else 1.30 / 1.72, s)
    # arco del fastigio con la cresta di foglie
    a = arco_alto(ARC_R, 12, 15.98)
    linea = [(XA + x, z) for x, z in a] + [(XA - x, z) for x, z in a[-2::-1]]
    sagoma(CO, linea[::-1], [(-0.26, 0.02), (-0.20, 0.05), (-0.12, 0.05), (-0.08, 0.10), (-0.01, 0.13), (0.03, 0.16), (0.07, 0.16), (0.09, 0.0)], 0.0, -0.5)
    for s in LAT:
        for k in range(8):
            t = 0.60 + 0.108 * k
            r = ARC_R + 0.18 + 0.035 * (k % 2)
            foglia(CO, XA + s * r * math.cos(t), ARC_Z + r * math.sin(t), 0.20, s * (t - math.pi / 2) + s * -0.35, -0.30, 0.05)
        solido(CO, [(XA + s * x, z) for x, z in [(ARC_R * 1.0 * math.cos(t), ARC_Z + ARC_R * math.sin(t)) for t in (0.42 + 0.12 * k for k in range(9))] + [((ARC_R + 0.19) * math.cos(t), ARC_Z + (ARC_R + 0.19) * math.sin(t)) for t in (0.42 + 0.12 * k for k in range(8, -1, -1))]][::s], [], -0.26, 0.0)
        for x, k, g in ((2.62, 0.16, 0.0), (2.38, 0.19, 0.25), (2.12, 0.20, 0.45)):
            foglia(CO, XA + s * x, 16.23, k, s * g, -0.28, 0.05)
        chiocciola(CO, XA + s * 0.42, 17.52, 0.12, -0.32, 0.11, s, 1.2, 0.4)
        foglia(CO, XA + s * 0.40, 17.72, 0.17, -s * 0.5, -0.24, 0.07)
    ped = specchia([(0, 18.02), (0.25, 18.02), (0.26, 17.88), (0.31, 17.72), (0.42, 17.50), (0.62, 17.30), (0.70, 17.10), (0, 17.10)], XA)
    disegno(CO, ped, -0.48, 0.08)
    foglia(CO, XA, 17.72, 0.17, math.pi, 0.0, 0.10)
    corsa(CO, [(XA - 0.25, -0.48), (XA - 0.25, 0.08), (XA + 0.25, 0.08), (XA + 0.25, -0.48)], [(0.0, 17.98), (0.03, 18.02), (0.06, 18.10), (0.06, 18.18), (0.0, 18.20)], -0.2)
    croce()
    nicchia(nic)
    for i, (x, za, zb, w) in enumerate(((-2.42, 13.9, 15.86, 0.30), (2.30, 13.5, 15.86, 0.34), (-1.95, 14.8, 15.86, 0.22), (0.20, 13.25, 13.72, 0.5))):
        colatura(x, za, zb, w, 40 + i, 0.0, 1)


def croce():
    d = -0.24
    for e in (-0.035, 0.035):
        tube(FE, (XA + 0.02 + e, 18.15, d), (XA + 0.02 + e, 20.30, d), 0.012, seg=5)
        tube(FE, (XA - 0.53, 19.70 + e, d), (XA + 0.57, 19.70 + e, d), 0.012, seg=5)
    for k in range(17):
        z = 18.30 + 0.12 * k
        box(FE, XA - 0.015, XA + 0.055, z - 0.010, z + 0.010, d - 0.01, d + 0.01)
    for x, z in ((XA + 0.02, 20.36), (XA - 0.60, 19.70), (XA + 0.64, 19.70)):
        anello(FE, tondo(x, z, 0.035, 8), tondo(x, z, 0.075, 8), [(0, d - 0.012), (0, d + 0.012), (1, d + 0.012), (1, d - 0.012)])


def pinnacolo(x):
    """base svasata a quattro facce coi fogliami, collo, palla."""
    z0, d = 16.10, -0.18
    prof = [(0.0, 0.44), (0.10, 0.46), (0.26, 0.44), (0.42, 0.36), (0.58, 0.25), (0.78, 0.165), (1.0, 0.125), (1.12, 0.12)]
    v, n = [], len(prof)
    for h, r in prof:
        v += [kit.P(x + a * r, z0 + h, d + b * min(r, 0.30)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    kit.add(CO, v, [[0, 3, 2, 1], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]] + [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)])
    box(CO, x - 0.165, x + 0.165, z0 + 1.10, z0 + 1.18, d - 0.165, d + 0.165)
    lathe(CO, x, d, z0 + 1.17, [(0.0, 0.13), (0.04, 0.09), (0.08, 0.13), (0.17, 0.155), (0.26, 0.12), (0.31, 0.03)], seg=10)
    foglia(CO, x, z0 + 1.0, 0.13, math.pi, d + 0.10, d + 0.135)
    for s in LAT:
        foglia(CO, x + s * 0.36, z0 + 0.52, 0.17, -s * 0.35, d - 0.10, d + 0.12)
        nastro(CO, curva([(x + s * a, z0 + h) for a, h in ((0.34, 0.12), (0.30, 0.34), (0.20, 0.56), (0.11, 0.80))], 3), 0.035, d + 0.10, d + 0.29)


def santo_nicchia():
    """la statua della nicchia: in piedi, il panno ai fianchi, un braccio alzato e nell'altra mano lo stendardo; ai lati due rami."""
    q = scultura._uomo((0.02, 0.905, 0.07), (0, 0.69, 0.03), (0.0, 0.46, 0.0), ((-0.27, 0.69, 0.03), (0.24, 0.62, 0.02)), ((-0.33, 0.88, 0.07), (0.25, 0.78, 0.09)), ((-0.085, 0.27, 0.07), (0.085, 0.26, 0.03)), ((-0.10, 0.05, 0.02), (0.10, 0.05, 0.0)), 0.04)
    q += [("c", (-0.15, 0.48, 0.07), (0.16, 0.46, 0.08), 0.070, 0.070), ("c", (-0.14, 0.42, 0.09), (0.15, 0.38, 0.09), 0.062, 0.062), ("c", (0.15, 0.45, 0.05), (0.21, 0.27, 0.05), 0.050, 0.030), ("b", (0, 0.02, 0), (0.19, 0.02, 0.14))]
    q += [("c", (0.19, 0.03, 0.0), (0.285, 0.98, 0.05), 0.022, 0.018), ("b", (0.31, 0.90, 0.04), (0.07, 0.075, 0.018)), ("c", (0.24, 0.03, -0.06), (0.22, 0.52, -0.07), 0.030, 0.014),
          ("c", (-0.17, 0.03, -0.06), (-0.30, 0.56, -0.07), 0.034, 0.012), ("c", (-0.14, 0.03, -0.07), (-0.20, 0.48, -0.09), 0.030, 0.012)]
    return scultura.scolpisci("msg_santo_nicchia", q, 0.0105, 2100, 1)


def nicchia(nic):
    c = XA - 0.01
    largo = arco_vano(c, 13.86, 15.60, 0.70)
    anello(PT, nic, largo, [(0, -0.44), (0, 0.03), (0.25, 0.05), (0.45, 0.02), (0.65, 0.07), (1, 0.05), (1, -0.05)])
    for s in LAT:
        box(PT, *sorted((c + s * 0.50, c + s * 0.76)), 15.55, 15.68, -0.05, 0.10)
        chiocciola(PT, c + s * 0.83, 15.84, 0.105, -0.02, 0.09, s, 1.3, 0.36)
        nastro(PT, curva([(c + s * x, z) for x, z in ((0.80, 15.72), (0.84, 15.60), (0.80, 15.48))], 3), 0.06, -0.02, 0.07)
        for k in range(4):
            t = 0.35 + 0.33 * k
            foglia(PT, c + s * 0.80 * math.cos(t), 15.60 + 0.80 * math.sin(t), 0.12, s * (t - math.pi / 2), -0.02, 0.07)
        ramo = [(0.06, 13.62), (0.20, 13.50), (0.36, 13.58), (0.50, 13.66), (0.64, 13.58), (0.68, 13.46)]
        nastro(PT, curva([(c + s * x, z) for x, z in ramo], 3), 0.075, -0.02, 0.06)
        for x, z, k, a in ((0.30, 13.62, 0.13, 0.5), (0.34, 13.45, 0.12, 2.6), (0.56, 13.52, 0.12, 2.9), (0.10, 13.42, 0.12, 2.8)):
            foglia(PT, c + s * x, z, k, -s * a, -0.02, 0.06)
    foglia(PT, c, 16.42, 0.17, 0.0, -0.02, 0.10)
    foglia(PT, c, 13.52, 0.16, math.pi, -0.02, 0.08)
    corsa(CO, [(c - 0.70, 0.0), (c - 0.70, 0.12), (c + 0.70, 0.12), (c + 0.70, 0.0)], [(0.0, 13.72), (0.03, 13.75), (0.05, 13.82), (0.08, 13.85), (0.08, 13.92), (0.0, 13.94)], -0.18)
    box(ST, c - 0.27, c + 0.27, 13.93, 14.05, -0.40, -0.02)
    disegno(ST, [(c + x, z) for x, z in ((-0.36, 14.04), (0.36, 14.04), (0.33, 14.20), (0.24, 14.25), (-0.24, 14.25), (-0.33, 14.20))], -0.38, -0.03)
    posa(ST, scultura.bestiario()["testina_piccola"], c, 14.12, -0.05, 0.42)
    posa(PT, santo_nicchia(), c, 14.24, -0.22, 1.36)


# ---- portale ------------------------------------------------------------------------------------------------------------------------------
def san_giorgio():
    """gruppo della lunetta: il santo a cavallo infilza il drago (origine sulla cornice, sull'asse della porta)."""
    u, c = "u", "c"
    q = [(c, (-0.06, 0.52, 0.15), (0.44, 0.52, 0.12), 0.150, 0.155), (u, (-0.13, 0.54, 0.16), (0.14, 0.17, 0.13)), (c, (-0.10, 0.62, 0.17), (-0.235, 0.88, 0.20), 0.130, 0.088), (c, (-0.235, 0.93, 0.21), (-0.325, 0.73, 0.27), 0.076, 0.046),
         (u, (-0.335, 0.70, 0.28), (0.050, 0.044, 0.045)), (c, (-0.21, 0.98, 0.18), (-0.20, 1.06, 0.18), 0.022, 0.008), (c, (-0.18, 0.98, 0.24), (-0.17, 1.06, 0.24), 0.022, 0.008), (c, (-0.13, 0.94, 0.18), (0.0, 0.70, 0.16), 0.046, 0.055),
         (u, (0.47, 0.51, 0.12), (0.175, 0.17, 0.135)), (c, (0.52, 0.44, 0.16), (0.61, 0.25, 0.15), 0.090, 0.048), (c, (0.61, 0.25, 0.15), (0.565, 0.05, 0.17), 0.045, 0.032), (u, (0.545, 0.03, 0.18), (0.060, 0.038, 0.050)),
         (c, (0.46, 0.42, 0.05), (0.36, 0.24, 0.07), 0.07, 0.042), (c, (0.36, 0.24, 0.07), (0.31, 0.12, 0.09), 0.038, 0.030), (c, (0.61, 0.60, 0.08), (0.72, 0.42, 0.09), 0.045, 0.045), (c, (0.72, 0.42, 0.09), (0.80, 0.13, 0.10), 0.045, 0.024),
         (c, (-0.14, 0.46, 0.22), (-0.42, 0.51, 0.25), 0.070, 0.044), (c, (-0.42, 0.51, 0.25), (-0.49, 0.33, 0.26), 0.040, 0.030), (u, (-0.51, 0.29, 0.27), (0.050, 0.038, 0.045)), (c, (-0.12, 0.44, 0.09), (-0.36, 0.43, 0.11), 0.060, 0.038),
         (c, (-0.36, 0.43, 0.11), (-0.42, 0.29, 0.12), 0.034, 0.026),
         (c, (0.09, 0.66, 0.18), (0.15, 0.87, 0.18), 0.100, 0.118), (c, (0.14, 0.95, 0.18), (0.14, 1.03, 0.19), 0.055, 0.055),
         (c, (0.23, 0.92, 0.23), (0.26, 0.76, 0.29), 0.055, 0.048), (c, (0.26, 0.76, 0.29), (0.05, 0.80, 0.34), 0.046, 0.036), (u, (0.02, 0.81, 0.34), (0.042, 0.040, 0.036)), (c, (0.22, 0.90, 0.12), (0.32, 0.62, 0.10), 0.070, 0.090),
         (c, (0.08, 0.64, 0.27), (-0.02, 0.44, 0.32), 0.076, 0.056), (c, (-0.02, 0.44, 0.32), (0.01, 0.19, 0.30), 0.050, 0.036), (u, (-0.02, 0.15, 0.31), (0.076, 0.028, 0.036)),
         (u, (0.17, 0.62, 0.20), (0.17, 0.080, 0.145)), (c, (0.18, 0.60, 0.29), (0.27, 0.42, 0.28), 0.052, 0.052), (c, (0.02, 0.90, 0.30), (-0.68, 0.755, 0.25), 0.020, 0.016),
         (u, (-0.62, 0.23, 0.15), (0.185, 0.175, 0.13)), (c, (-0.70, 0.32, 0.16), (-0.84, 0.50, 0.17), 0.120, 0.088), (c, (-0.84, 0.50, 0.17), (-0.80, 0.70, 0.20), 0.084, 0.062), (c, (-0.80, 0.76, 0.21), (-0.655, 0.80, 0.25), 0.066, 0.032),
         (c, (-0.77, 0.70, 0.22), (-0.655, 0.655, 0.25), 0.042, 0.022), (c, (-0.84, 0.82, 0.20), (-0.80, 0.94, 0.20), 0.034, 0.012), (c, (-0.88, 0.74, 0.19), (-0.96, 0.82, 0.18), 0.030, 0.010),
         (c, (-0.50, 0.18, 0.23), (-0.42, 0.05, 0.27), 0.056, 0.036), (c, (-0.74, 0.12, 0.21), (-0.80, 0.03, 0.28), 0.056, 0.040), (c, (-0.62, 0.38, 0.24), (-0.47, 0.30, 0.28), 0.052, 0.034)]
    q += [(c, (-0.72, 0.38 + 0.055 * k, 0.24), (-1.0 + 0.045 * k, 0.47 + 0.080 * k, 0.17), 0.038, 0.017) for k in range(4)]
    q += scultura.viso(0.125, 1.09, 0.21, 0.094, 0.0, 1)
    coda = [(-0.72 - 0.19 + 0.115 * math.cos(t), 0.17 + 0.115 * math.sin(t), 0.15) for t in (0.2 + 0.62 * k for k in range(9))]
    q += [(c, a, b, 0.046 - 0.0028 * i, 0.044 - 0.0028 * i) for i, (a, b) in enumerate(zip(coda, coda[1:]))]
    return scultura.scolpisci("msg_san_giorgio", q, 0.0115, 5600, 1)


def grifo():
    """drago alato del fregio, di profilo verso destra: largo 0,6, alto 0,34."""
    c = "c"
    q = [(c, (-0.02, 0.09, 0.04), (0.13, 0.14, 0.05), 0.050, 0.055), (c, (0.14, 0.15, 0.05), (0.19, 0.27, 0.06), 0.045, 0.030), (c, (0.185, 0.29, 0.06), (0.255, 0.27, 0.07), 0.034, 0.018), (c, (0.17, 0.31, 0.06), (0.15, 0.355, 0.05), 0.015, 0.006),
         (c, (0.15, 0.10, 0.06), (0.21, 0.02, 0.06), 0.030, 0.018), (c, (-0.05, 0.08, 0.04), (-0.17, 0.11, 0.04), 0.045, 0.030), (c, (-0.17, 0.11, 0.04), (-0.25, 0.20, 0.04), 0.030, 0.022), (c, (-0.25, 0.20, 0.04), (-0.17, 0.26, 0.04), 0.022, 0.014)]
    q += [(c, (0.09, 0.18, 0.06), (-0.10 + 0.04 * k, 0.24 + 0.045 * k, 0.05), 0.026, 0.012) for k in range(3)]
    return scultura.scolpisci("msg_grifo", q, 0.0095, 700, 1)


def portale():
    Q = scultura.bestiario()
    # porta: due battenti di legno rosso scrostato, soglia di marmo
    d = -0.40
    box(RO, -0.90, 0.90, 0.0, 3.20, d - 0.08, d)
    for s in LAT:
        for z0, z1 in ((0.10, 0.80), (0.86, 2.28), (2.36, 3.12)):
            anello(RO, rett(*sorted((s * 0.10, s * 0.80)), z0 + 0.04, z1 - 0.04), rett(*sorted((s * 0.05, s * 0.86)), z0, z1), [(0, d - 0.01), (0, d + 0.012), (1, d + 0.018), (1, d - 0.01)])
    box(BU, -0.008, 0.008, 0.0, 3.18, d, d + 0.006)
    rnd = random.Random(8)
    for k in range(34):                                    # in basso la vernice è andata via e si vede il legno grigio
        x = -0.86 + 1.72 * (k + rnd.uniform(0.2, 0.8)) / 34
        if abs(x) > 0.03:
            z0 = 0.02
            prisma(SC, [(x - 0.017, z0), (x + 0.017, z0), (x + 0.006, z0 + rnd.uniform(0.18, 0.62)), (x - 0.010, z0 + 0.16)], d, d + 0.021)
    box(FE, -0.27, -0.16, 1.21, 1.26, d, d + 0.04)
    box(MA, -0.92, 0.96, -0.16, 0.0, -0.45, 0.10)
    # stipiti a rilievo, architrave
    anello(PT, rett(-0.88, 0.88, -0.02, 3.17), rett(-1.02, 1.02, -0.03, 3.33), [(0, -0.42), (0, 0.06), (0.25, 0.085), (0.75, 0.085), (1, 0.11), (1, -0.05)])
    for s in LAT:
        punte(PT, 0.15, 3.15, s * 0.95, 0.08, 26, 0.045, 0.05, True)
    punte(PT, -0.95, 0.95, 3.25, 0.08, 18, 0.05, 0.045)
    box(PT, -1.05, 1.05, 3.31, 4.05, -0.05, 0.12)
    corsa(PT, [(-1.0, 0.12), (1.0, 0.12)], [(0.0, 3.33), (0.02, 3.35), (0.02, 3.44), (0.05, 3.46), (0.05, 3.50), (0.09, 3.56), (0.09, 3.61), (0.0, 3.63)], -0.1)
    punte(PT, -0.96, 0.96, 3.42, 0.135, 30, 0.028, 0.03)
    g = grifo()
    for s in LAT:                                          # draghi alati affrontati, il sole in mezzo
        posa(PT, g, s * 0.76, 3.645, 0.11, 0.98, s)
        posa(PT, g, s * 0.40, 3.645, 0.11, 0.98, -s)
        posa(PT, scultura.leggera("fiore", 60), s * 0.585, 3.80, 0.11, 0.42)
    prisma(PT, [((0.155 if k % 2 else 0.105) * math.cos(math.pi * k / 16), 3.81 + (0.155 if k % 2 else 0.105) * math.sin(math.pi * k / 16)) for k in range(32)], 0.10, 0.155)
    ball(PT, 0.0, 3.81, 0.145, 0.075, 10)
    for s in LAT:
        colonna_portale(s, Q)
    # cornice coi risalti sulle colonne
    pl = [(-1.46, 0.0), (-1.46, 0.42), (-0.96, 0.42), (-0.96, 0.12), (0.96, 0.12), (0.96, 0.42), (1.46, 0.42), (1.46, 0.0)]
    corsa(PT, pl, [(0.0, 3.93), (0.03, 3.95), (0.03, 4.01), (0.08, 4.04), (0.10, 4.06), (0.20, 4.07), (0.20, 4.16), (0.24, 4.20), (0.27, 4.26), (0.27, 4.29), (0.0, 4.32)], -0.12)
    corsa(LI, pl, [(0.25, 4.288), (0.25, 4.305), (0.0, 4.335)], -0.1)
    for a, b, e in ((-0.94, 0.94, 0.12), (-1.44, -0.98, 0.42), (0.98, 1.44, 0.42)):
        n = round((b - a) / 0.105)
        for k in range(n):
            x = a + (b - a) * (k + 0.5) / n
            box(PT, x - 0.03, x + 0.03, 3.99, 4.045, e + 0.02, e + 0.085)
    for s in LAT:
        box(PT, *sorted((s * 0.96, s * 1.46)), 3.95, 4.31, -0.02, 0.42)
    lunetta(Q)


def colonna_portale(s, Q):
    """plinto col leone, base a vaso baccellato, fusto coi girali, capitello coi delfini, dado con la rosa."""
    c, d = s * 1.215, 0.22
    sx = lambda a, b: sorted((c - a, c + b))
    box(PT, *sorted((s * 1.02, s * 1.50)), -0.10, 3.95, -0.05, 0.06)
    for q in (1.45,):                                      # la treccia lungo il bordo
        for k in range(20):
            anello(PT, tondo(s * q, 1.05 + 0.115 * k, 0.018, 6), tondo(s * q, 1.05 + 0.115 * k, 0.045, 6), [(0, 0.05), (0, 0.075), (1, 0.075), (1, 0.05)])
    box(PT, c - 0.22, c + 0.22, -0.16, 0.90, -0.05, 0.40)
    pl = [(c - 0.22, 0.0), (c - 0.22, 0.40), (c + 0.22, 0.40), (c + 0.22, 0.0)]
    corsa(PT, pl, [(0.06, -0.20), (0.06, -0.02), (0.03, 0.03), (0.0, 0.06)], -0.1)
    corsa(PT, pl, [(0.0, 0.74), (0.02, 0.76), (0.04, 0.81), (0.07, 0.84), (0.07, 0.90), (0.0, 0.92)], -0.1)
    posa(PT, Q["leone_passante"], c, 0.12, 0.38, 0.47, s)
    box(PT, c - 0.20, c + 0.20, 0.90, 1.04, d - 0.20, d + 0.20)
    lathe(PT, c, d, 1.03, [(0.0, 0.17), (0.05, 0.185), (0.08, 0.15), (0.12, 0.19), (0.20, 0.215), (0.28, 0.21), (0.31, 0.17), (0.35, 0.185), (0.40, 0.165), (0.47, 0.155), (1.30, 0.155), (1.90, 0.145), (1.93, 0.165), (1.97, 0.165), (2.0, 0.14)], seg=16)
    for k in range(12):                                    # baccelli del vaso
        t = 2 * math.pi * k / 12
        if math.sin(t) > -0.5:
            tube(PT, (c + 0.185 * math.cos(t), 1.13, d + 0.185 * math.sin(t)), (c + 0.212 * math.cos(t), 1.28, d + 0.212 * math.sin(t)), 0.022, 0.030, 5)
    gi = scultura.leggera("girale", 90)
    for k in range(6):
        for e, x in ((0, -0.045), (1, 0.045)):
            posa(PT, gi, c + x, 1.62 + 0.235 * k, d + 0.115, 0.30, -1 if (k + e) % 2 else 1)
    # capitello
    lathe(PT, c, d, 3.02, [(0.0, 0.135), (0.10, 0.145), (0.20, 0.185), (0.24, 0.20)], seg=12)
    for q in LAT:
        chiocciola(PT, c + q * 0.17, 3.20, 0.085, d + 0.04, d + 0.20, q, 1.4, 0.36)
        foglia(PT, c + q * 0.085, 3.10, 0.085, 0.0, d + 0.10, d + 0.165)
    foglia(PT, c, 3.10, 0.11, 0.0, d + 0.13, d + 0.185)
    box(PT, c - 0.235, c + 0.235, 3.255, 3.32, -0.02, d + 0.21)
    prisma(PT, tondo(c, 3.29, 0.05, 8), d + 0.1, d + 0.24)
    box(PT, c - 0.21, c + 0.21, 3.31, 3.96, -0.02, 0.38)
    corsa(PT, [(c - 0.21, 0.0), (c - 0.21, 0.38), (c + 0.21, 0.38), (c + 0.21, 0.0)], [(0.0, 3.44), (0.03, 3.47), (0.06, 3.54), (0.09, 3.56), (0.09, 3.61), (0.0, 3.63)], -0.1)
    punte(PT, c - 0.20, c + 0.20, 3.42, 0.38, 5, 0.03, 0.03)
    for k in range(8):
        t = math.pi * k / 4 + 0.2
        ball(PT, c + 0.095 * math.cos(t), 3.785 + 0.095 * math.sin(t), 0.39, 0.045, 6)
    ball(PT, c, 3.785, 0.41, 0.05, 8)


def lunetta(Q):
    z0, zi, r = 4.31, 4.42, 1.03
    vano = [(-r, z0 - 0.02), (r, z0 - 0.02)] + [(r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * k / 18 for k in range(19))]
    solido(PT, rett(-1.50, 1.50, 4.26, 5.92), [(vano, 0.02)], -0.05, 0.13)
    grande = [(-1.27, z0 - 0.02), (1.27, z0 - 0.02)] + [(1.27 * math.cos(t), zi + 1.27 * math.sin(t)) for t in (math.pi * k / 18 for k in range(19))]
    prof = [(0, 0.02), (0, 0.15), (0.18, 0.18), (0.42, 0.18), (0.50, 0.22), (0.60, 0.26), (0.88, 0.26), (1, 0.21), (1, 0.05)]
    n, v = len(prof), []
    for (xa, za), (xb, zb) in list(zip(vano, grande))[1:] + [(vano[0], grande[0])]:
        v += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, e) for t, e in prof]
    m = len(v) // n
    kit.add(PT, v, [[i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n] for i in range(m - 1) for k in range(n)] + [list(range(n)), list(range((m - 1) * n, m * n))[::-1]])
    for k in range(26):                                    # foglie d'alloro sull'archivolto
        t = math.pi * (k + 0.5) / 26
        x, z = 1.205 * math.cos(t), zi + 1.205 * math.sin(t)
        a = t + 0.55
        prisma(PT, [(x + p * math.cos(a) - q * math.sin(a), z + p * math.sin(a) + q * math.cos(a)) for p, q in ((0, -0.07), (0.035, 0), (0, 0.07), (-0.035, 0))], 0.24, 0.285)
    solido(CA, vano, [], 0.0, 0.032)                       # il fondo intonacato, più caldo
    posa(PT, san_giorgio(), 0.0, z0, 0.02, 1.0)
    for s in LAT:
        c = s * 1.42
        box(PT, c - 0.075, c + 0.075, 4.30, 5.64, 0.0, 0.17)
        box(PT, c - 0.045, c + 0.045, 4.38, 5.56, 0.0, 0.182)
        corsa(PT, [(c - 0.075, 0.0), (c - 0.075, 0.17), (c + 0.075, 0.17), (c + 0.075, 0.0)], [(0.0, 5.60), (0.02, 5.62), (0.02, 5.65), (0.0, 5.67), (0.02, 5.74), (0.05, 5.80), (0.05, 5.86), (0.0, 5.88)], -0.06)
        # scudo con l'albero
        e = s * 1.125
        scudo = specchia([(0, 5.84), (0.05, 5.80), (0.12, 5.86), (0.20, 5.76), (0.185, 5.60), (0.195, 5.42), (0.13, 5.28), (0, 5.20)], e)
        prisma(PT, scudo, 0.10, 0.185)
        box(PT, e - 0.012, e + 0.012, 5.30, 5.55, 0.17, 0.20)
        ball(PT, e, 5.64, 0.17, 0.085, 8)
        for q in LAT:
            tube(PT, (e, 5.44, 0.19), (e + q * 0.055, 5.55, 0.19), 0.010, seg=4)
        nastro(PT, curva([(s * x, z) for x, z in ((1.27, 5.26), (1.30, 5.12), (1.25, 5.0), (1.29, 4.90))], 3), 0.035, 0.10, 0.155)
    pl = [(-1.52, 0.0), (-1.52, 0.17), (1.52, 0.17), (1.52, 0.0)]
    box(PT, -1.52, 1.52, 5.86, 6.05, -0.05, 0.17)
    corsa(PT, pl, [(0.0, 5.84), (0.03, 5.87), (0.05, 5.92), (0.11, 5.95), (0.11, 6.01), (0.15, 6.04), (0.17, 6.09), (0.0, 6.12)], -0.12)
    corsa(LI, pl, [(0.155, 6.085), (0.155, 6.10), (0.0, 6.135)], -0.1)


# ---- lapide, lampade, lampioni ---------------------------------------------------------------------------------------------------------------
def lapide():
    x0, x1, z0, z1 = 3.74, 5.04, 2.22, 5.18
    box(MA, x0, x1, z0, z1, -0.02, 0.045)
    rnd = random.Random(4)                                 # le righe dei nomi, volutamente illeggibili
    for k in range(4):
        w = rnd.uniform(0.32, 0.55)
        box(SC, 4.39 - w, 4.39 + w, 4.56 - 0.075 * k, 4.585 - 0.075 * k, 0.03, 0.049)
    for k in range(27):
        z = 4.18 - 0.059 * k
        a, b = rnd.uniform(0.18, 0.28), rnd.uniform(0.22, 0.40)
        box(SC, 4.07, 4.07 + a, z, z + 0.020, 0.03, 0.049)
        box(SC, 4.13 + a, 4.13 + a + b, z, z + 0.020, 0.03, 0.049)
    box(SC, 4.20, 4.60, 2.50, 2.525, 0.03, 0.049)
    for x in (x0 + 0.13, x1 - 0.13):
        for z in (z0 + 0.28, z1 - 0.29):
            lathe_fronte(BZ, x, z, 0.045, 0.055, 0.045)
    # corona di bronzo con la stella
    c, h = 4.47, 4.95
    for s in LAT:
        for k in range(9):
            t = -math.pi / 2 + s * (0.25 + 0.30 * k)
            for q in (-0.05, 0.05):
                x, z, a = c + (0.27 + q) * math.cos(t), h + (0.27 + q) * math.sin(t), t + s * (1.05 if q < 0 else 0.5)
                prisma(BZ, [(x + p * math.cos(a) - e * math.sin(a), z + p * math.sin(a) + e * math.cos(a)) for p, e in ((0.10, 0), (0.0, 0.032), (-0.06, 0), (0.0, -0.032))], 0.045, 0.085)
        nastro(BZ, curva([(c + s * a, h + b) for a, b in ((0.02, -0.28), (0.20, -0.36), (0.36, -0.34), (0.44, -0.40))], 3), 0.045, 0.045, 0.075)
    prisma(BZ, [(c + (0.13 if k % 2 == 0 else 0.055) * math.sin(math.pi * k / 5), h + 0.03 + (0.13 if k % 2 == 0 else 0.055) * math.cos(math.pi * k / 5)) for k in range(10)], 0.045, 0.08)


def lathe_fronte(mat, x, z, r, d, alto):
    prisma(mat, tondo(x, z, r, 8), d - 0.03, d + alto * 0.4)


def lampada(c, z=2.90):
    """lampada a muro: conchiglia d'acanto di ghisa e quattro globi."""
    for k, (a, g) in enumerate(((0.0, 0.30), (0.62, 0.27), (-0.62, 0.27), (1.15, 0.22), (-1.15, 0.22), (math.pi, 0.26), (2.5, 0.20), (-2.5, 0.20))):
        foglia(FE, c + math.sin(-a) * -0.10, z + 0.05 + math.cos(a) * 0.10, g * 0.62, -a, 0.0, 0.10 - 0.01 * k)
    ball(FE, c, z, 0.10, 0.10, 8)
    for x, d, h in ((-0.33, 0.20, 0.13), (-0.12, 0.33, 0.17), (0.12, 0.33, 0.17), (0.33, 0.20, 0.13)):
        tube(FE, (c + x * 0.3, z, 0.08), (c + x, z - 0.04, d), 0.022, seg=5)
        tube(FE, (c + x, z - 0.05, d), (c + x, z + h - 0.03, d), 0.030, 0.045, 6)
        ball(GB, c + x, z + h + 0.045, d, 0.082, 10)


def lampione(x, d, z=-0.20):
    lathe(GR, x, d, z - 0.06, [(0.0, 0.66), (0.17, 0.66), (0.20, 0.64), (0.22, 0.62)], seg=20)
    z += 0.16
    lathe(FE, x, d, z, [(0.0, 0.11), (0.10, 0.12), (0.14, 0.08), (0.80, 0.075), (0.84, 0.10), (0.90, 0.075), (1.90, 0.070), (1.94, 0.095), (2.0, 0.060), (3.35, 0.045), (3.38, 0.08), (3.44, 0.05), (4.02, 0.035), (4.06, 0.08), (4.12, 0.09)], seg=10)
    ball(GB, x, z + 4.27, d, 0.175, 12)
    for k in range(4):
        t = math.pi / 4 + math.pi / 2 * k
        c, s = math.cos(t), math.sin(t)
        for (ra, za), (rb, zb), r in (((0.05, 3.40), (0.16, 3.30), 0.020), ((0.16, 3.30), (0.30, 3.36), 0.020), ((0.30, 3.36), (0.38, 3.52), 0.022), ((0.04, 3.62), (0.15, 3.56), 0.014), ((0.15, 3.56), (0.24, 3.36), 0.014), ((0.16, 3.30), (0.22, 3.20), 0.014), ((0.22, 3.20), (0.14, 3.16), 0.014)):
            tube(FE, (x + ra * c, z + za, d + ra * s), (x + rb * c, z + zb, d + rb * s), r, seg=5)
        lathe(FE, x + 0.38 * c, d + 0.38 * s, z + 3.50, [(0.0, 0.03), (0.04, 0.06), (0.10, 0.085), (0.12, 0.08)], seg=8)
        ball(GB, x + 0.38 * c, z + 3.77, d + 0.38 * s, 0.165, 12)
        for (ra, za), (rb, zb) in (((0.07, 0.34), (0.17, 0.26)), ((0.17, 0.26), (0.14, 0.12)), ((0.14, 0.12), (0.24, 0.02)), ((0.24, 0.02), (0.27, 0.10))):
            tube(FE, (x + ra * c, z + za, d + ra * s), (x + rb * c, z + zb, d + rb * s), 0.018, seg=5)


# ---- torre dell'orologio ------------------------------------------------------------------------------------------------------------------------
def torre():
    c, dt = (T0 + T1) / 2, -3.50
    giro = [(T0, -0.62), (T0, 0.0), (T1, 0.0), (T1, -0.62)]   # le cornici girano appena sui fianchi, che sono intonaco liscio
    porta_, fin = rett(8.72, 10.0, -0.02, 2.60), rett(8.72, 10.0, 3.52, 4.57)
    # ordine basso: bugnato liscio color crema
    solido(TB, rett(T0, T1 + 0.13, FONDO, 6.0), [(porta_, None), (fin, None)], -0.55, -0.02)
    box(TM, T0, T1, FONDO, 6.0, dt, -0.5)
    v0, v1 = 8.55, 10.17
    for k in range(13):
        z0, z1 = 0.74 + 0.394 * k + 0.018, 0.74 + 0.394 * (k + 1) - 0.018
        if k == 12:
            box(TB, T0, T1 + 0.13, 5.47, 5.84, -0.1, 0.0)
        elif k in (5, 6, 11):                               # i corsi tagliati dalle piattabande
            e = {5: (0.0, 0.18), 6: (0.18, 0.0), 11: (0.06, 0.26)}[k]
            for s in LAT:
                a, b = (T0, v0) if s < 0 else (v1, T1 + 0.13)
                p = [(a, z0), (b - e[0], z0), (b - e[1], z1), (a, z1)] if s < 0 else [(a + e[0], z0), (b, z0), (b, z1), (a + e[1], z1)]
                prisma(TB, p, -0.1, 0.0)
        else:
            box(TB, T0, v0, z0, z1, -0.1, 0.0)
            box(TB, v1, T1 + 0.13, z0, z1, -0.1, 0.0)
    for zb, zt_ in ((2.73, 3.44), (4.70, 5.45)):              # cunei delle piattabande
        for k in range(5):
            f = lambda t, w: 9.36 + (t - 2.5) * w
            prisma(TB, [(f(k, 0.31) + 0.01, zb), (f(k + 1, 0.31) - 0.01, zb), (f(k + 1, 0.40) - 0.01, zt_), (f(k, 0.40) + 0.01, zt_)], -0.1, 0.0)
    for v in (porta_, fin):
        g = [(9.36 + (x - 9.36) * 1.125, z + (0.10 if z == max(q[1] for q in v) else (-0.08 if v is fin else 0.0))) for x, z in v]
        anello(TB, v, g, [(0, -0.40), (0, -0.03), (0.4, 0.015), (1, 0.015), (1, -0.06)])
    corsa(TB, [(T0, 0.0), (8.62, 0.0)], [(0.035, FONDO), (0.035, 0.60), (0.06, 0.63), (0.06, 0.70), (0.0, 0.74)], -0.1)
    corsa(TB, [(10.10, 0.0), (T1 + 0.13, 0.0)], [(0.035, FONDO), (0.035, 0.60), (0.06, 0.63), (0.06, 0.70), (0.0, 0.74)], -0.1)
    porta_verde(8.72, 10.0, 0.0, 2.60, -0.32, (0.66, 1.30, 1.98))
    box(BU, 8.72, 10.0, 3.52, 4.57, -0.42, -0.36)
    box(MA, 8.70, 10.02, -0.10, 0.0, -0.4, 0.06)
    for x in (9.36,):
        box(IF, x - 0.03, x + 0.03, 3.52, 4.57, -0.36, -0.30)
    box(IF, 8.72, 10.0, 4.02, 4.07, -0.36, -0.30)
    for a, b in ((8.72, 8.79), (9.93, 10.0)):
        box(IF, a, b, 3.52, 4.57, -0.36, -0.29)
    for z in (3.52, 4.50):
        box(IF, 8.72, 10.0, z, z + 0.07, -0.36, -0.29)
    # cornicione a mensole
    pl = [(T0, -0.3), (T0, 0.0), (T1 + 0.10, 0.0), (T1 + 0.10, -0.12)]
    corsa(TB, pl, [(0.0, 5.80), (0.03, 5.83), (0.03, 5.88), (0.05, 5.90), (0.05, 5.98), (0.10, 6.04), (0.12, 6.10), (0.12, 6.32), (0.30, 6.33), (0.0, 6.36)], -0.2)
    corsa(CO, pl, [(0.0, 6.32), (0.36, 6.33), (0.36, 6.40), (0.40, 6.44), (0.42, 6.50), (0.0, 6.55)], -0.2)
    corsa(LI, pl, [(0.41, 6.495), (0.41, 6.515), (0.0, 6.78)], -0.1)
    for k in range(17):
        x = T0 - 0.12 + 0.335 * k
        box(TB, x - 0.06, x + 0.06, 6.16, 6.34, 0.0, 0.32)
    # secondo ordine: cantonali bugnati, stemma e targa
    box(TM, T0 + 0.06, T1 - 0.06, 5.9, 12.2, -0.62, 0.0)
    lastra(IN, [(T0 + 0.08, -0.6), (T1 - 0.08, -0.6), (T1 - 0.26, dt), (T0 + 0.08, dt)][::-1], 5.9, 19.46)
    for k in range(9):
        z0 = 6.86 + 0.495 * k
        w = 1.18 if k % 2 == 0 else 0.80
        for s in LAT:
            m = c + s * (T1 - T0) / 2
            box(PI, *sorted((m, m - s * w)), z0, z0 + 0.465, -0.60, 0.055)
            anello(PI, rett(*sorted((m - s * 0.13, m - s * (w - 0.09))), z0 + 0.085, z0 + 0.38), rett(*sorted((m - s * 0.09, m - s * (w - 0.05))), z0 + 0.045, z0 + 0.42), [(0, 0.05), (0, 0.075), (1, 0.075), (1, 0.05)])
    stemma(c)
    corsa(TM, giro, [(0.0, 11.30), (0.03, 11.32), (0.03, 11.44), (0.05, 11.46), (0.05, 11.55), (0.09, 11.60), (0.09, 11.65), (0.0, 11.67)], -0.2)
    corsa(TM, giro, [(0.03, 11.66), (0.03, 11.96)], -0.2)
    corsa(TA, giro, [(0.03, 11.94), (0.08, 12.0), (0.08, 12.16), (0.20, 12.20), (0.0, 12.25)], -0.3)
    corsa(CO, giro, [(0.0, 12.18), (0.20, 12.195), (0.34, 12.26), (0.36, 12.28), (0.36, 12.36), (0.40, 12.40), (0.44, 12.48), (0.0, 12.54)], -0.3)
    corsa(LI, giro, [(0.42, 12.475), (0.42, 12.50), (0.0, 12.72)], -0.2)
    for k in range(39):                                    # dentelli
        x = T0 + (T1 - T0) * (k + 0.5) / 39
        box(TM, x - 0.038, x + 0.038, 12.05, 12.155, 0.0, 0.16)
    for s in LAT:
        for k in range(4):
            d = -0.60 + 0.15 * (k + 0.5)
            box(TM, *sorted((c + s * ((T1 - T0) / 2 + 0.02), c + s * ((T1 - T0) / 2 + 0.16))), 12.05, 12.155, d - 0.038, d + 0.038)
    ordine_orologio(c, dt)


def porta_verde(x0, x1, z0, z1, d, traverse):
    """porta di lamiera verde a due battenti."""
    box(VP, x0, x1, z0, z1, d - 0.06, d)
    m = (x0 + x1) / 2
    box(BU, m - 0.008, m + 0.008, z0, z1, d, d + 0.005)
    for z in (z0 + 0.03,) + tuple(traverse) + (z1 - 0.06,):
        box(VP, x0, x1, z - 0.025, z + 0.025, d, d + 0.022)
    for x in (x0 + 0.03, m - 0.045, m + 0.045, x1 - 0.03):
        box(VP, x - 0.025, x + 0.025, z0, z1, d, d + 0.022)


def stemma(c):
    s_ = specchia([(0, 10.05), (0.14, 10.02), (0.25, 9.92), (0.29, 9.72), (0.27, 9.50), (0.22, 9.28), (0.12, 9.14), (0, 9.08)], c)
    disegno(PT, s_, -0.03, 0.05)
    anello(PT, ellisse(c, 9.62, 0.155, 0.235, 14), ellisse(c, 9.62, 0.21, 0.29, 14), [(0, 0.04), (0, 0.09), (0.5, 0.115), (1, 0.09), (1, 0.03)])
    for s in LAT:
        chiocciola(PT, c + s * 0.23, 9.92, 0.085, 0.0, 0.10, s, 1.3, 0.36)
        chiocciola(PT, c + s * 0.20, 9.28, 0.075, 0.0, 0.10, -s, 1.3, 0.36)
        foglia(PT, c + s * 0.29, 9.60, 0.12, -s * 1.3, 0.0, 0.06)
    prisma(PT, [(c + x, z) for x, z in ((-0.14, 10.02), (0.14, 10.02), (0.19, 10.17), (0.10, 10.12), (0.05, 10.22), (0, 10.13), (-0.05, 10.22), (-0.10, 10.12), (-0.19, 10.17))], 0.0, 0.10)
    foglia(PT, c, 9.16, 0.13, math.pi, 0.0, 0.08)
    box(TM, c - 0.37, c + 0.37, 8.32, 8.82, -0.02, 0.03)
    anello(TM, rett(c - 0.31, c + 0.31, 8.39, 8.76), rett(c - 0.37, c + 0.37, 8.32, 8.82), [(0, 0.02), (0, 0.045), (1, 0.05), (1, 0.0)])


def ordine_orologio(c, dt):
    """terzo ordine: lesene binate corinzie, quadrante a numeri romani, cornice, parapetto e castello delle campane."""
    f, m = -0.12, (T1 - T0) / 2 - 0.02
    a, b = c - m, c + m
    box(TA, a, b, 12.3, 19.0, -0.62, f)
    ris = lambda e: [(a, -0.62), (a, f + e), (a + 1.32, f + e), (a + 1.32, f), (b - 1.32, f), (b - 1.32, f + e), (b, f + e), (b, -0.62)]
    for s in LAT:
        x0 = c + s * m
        box(TA, *sorted((x0, x0 - s * 1.32)), 12.5, 13.12, -0.5, f + 0.12)
        for w0, w1 in ((0.03, 0.46), (0.84, 1.27)):
            g0, g1 = sorted((x0 - s * w0, x0 - s * w1))
            box(TA, g0, g1, 13.18, 17.25, -0.4 if w0 > 0.5 else -0.55, f + 0.085)
            pl = [(g0, f), (g0, f + 0.085), (g1, f + 0.085), (g1, f)]
            corsa(TA, pl, [(0.05, 13.18), (0.05, 13.27), (0.02, 13.32), (0.03, 13.37), (0.0, 13.41)], -0.08)
            corsa(TA, pl, [(0.0, 17.0), (0.025, 17.02), (0.025, 17.06), (0.0, 17.08)], -0.08)
            capitello_lesena((g0 + g1) / 2, f + 0.085)
    corsa(TA, ris(0.12), [(0.0, 13.08), (0.03, 13.11), (0.05, 13.17), (0.05, 13.22), (0.0, 13.24)], -0.2)
    # orologio
    o = 15.98
    prof = [(0, -0.03), (0, 0.02), (0.10, 0.05), (0.25, 0.05), (0.30, 0.09), (0.55, 0.12), (0.72, 0.09), (0.76, 0.05), (0.92, 0.05), (1, 0.02), (1, -0.05)]
    anello(TA, tondo(c, o, 0.72, 32), tondo(c, o, 1.06, 32), [(t, f + e) for t, e in prof])
    solido(QU, tondo(c, o, 0.735, 32), [], f - 0.05, f + 0.012)
    for k, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        ora(c, o, math.pi / 2 - math.pi / 6 * k, t, f + 0.018)
    for k in range(60):
        if k % 5:
            t = math.pi / 30 * k
            x, z = c + 0.69 * math.cos(t), o + 0.69 * math.sin(t)
            prisma(BU, tondo(x, z, 0.009, 4), f, f + 0.018)
    for t, l, w in ((math.pi / 2 - math.radians(305), 0.40, 0.034), (math.pi / 2 - math.radians(60), 0.60, 0.026)):    # dieci e dieci
        p = lambda r, e: (c + r * math.cos(t) - e * math.sin(t), o + r * math.sin(t) + e * math.cos(t))
        prisma(BU, [p(-0.14, w * 0.7), p(-0.14, -w * 0.7), p(l * 0.75, -w), p(l, 0), p(l * 0.75, w)], f + 0.02, f + 0.035)
    prisma(BU, tondo(c, o, 0.045, 10), f, f + 0.045)
    # trabeazione, cornice, parapetto
    corsa(TA, ris(0.09), [(0.0, 17.70), (0.03, 17.72), (0.03, 17.82), (0.05, 17.84), (0.05, 17.92), (0.09, 17.97), (0.0, 17.99)], -0.25)
    corsa(TA, ris(0.09), [(0.0, 17.96), (0.0, 18.20), (0.05, 18.24), (0.08, 18.32), (0.20, 18.36), (0.0, 18.40)], -0.25)
    corsa(CO, ris(0.09), [(0.0, 18.34), (0.20, 18.355), (0.36, 18.40), (0.36, 18.49), (0.40, 18.53), (0.44, 18.60), (0.44, 18.64), (0.0, 18.68)], -0.25)
    corsa(LI, ris(0.09), [(0.42, 18.635), (0.42, 18.65), (0.0, 18.72)], -0.2)
    corsa(PA, ris(0.05), [(0.0, 18.66), (0.0, 19.40), (0.05, 19.42), (0.06, 19.50), (0.0, 19.53)], -0.28)
    for s in LAT:                                          # specchi del parapetto
        x0 = c + s * m
        g0, g1 = sorted((x0 - s * 0.14, x0 - s * 1.16))
        anello(PA, rett(g0 + 0.05, g1 - 0.05, 18.86, 19.28), rett(g0, g1, 18.81, 19.33), [(0, f + 0.04), (0, f + 0.07), (1, f + 0.07), (1, f + 0.04)])
    anello(PA, rett(c - 1.10, c + 1.10, 18.86, 19.28), rett(c - 1.16, c + 1.16, 18.81, 19.33), [(0, f - 0.01), (0, f + 0.02), (1, f + 0.02), (1, f - 0.01)])
    castello(9.18, -0.68)


def capitello_lesena(x, d):
    """capitello corinzio semplificato per lesena larga 0,43."""
    z = 17.07
    prisma(TA, [(x - 0.205, z), (x + 0.205, z), (x + 0.25, z + 0.40), (x + 0.30, z + 0.55), (x - 0.30, z + 0.55), (x - 0.25, z + 0.40)], d - 0.12, d + 0.02)
    for e in (-0.135, 0.0, 0.135):
        foglia(TA, x + e, z + 0.12, 0.12, 0.0, d, d + 0.05)
    for e in (-0.07, 0.07):
        foglia(TA, x + e, z + 0.29, 0.13, 0.0, d, d + 0.06)
    for s in LAT:
        chiocciola(TA, x + s * 0.235, z + 0.47, 0.085, d - 0.04, d + 0.10, s, 1.3, 0.38)
        foglia(TA, x + s * 0.22, z + 0.28, 0.12, -s * 0.5, d - 0.02, d + 0.05)
    box(TA, x - 0.30, x + 0.30, z + 0.55, z + 0.65, d - 0.14, d + 0.09)
    prisma(TA, tondo(x, z + 0.58, 0.05, 8), d, d + 0.13)


def ora(c, o, t, testo, d):
    """numero romano col piede verso il centro."""
    larghi = {"I": 0.040, "V": 0.075, "X": 0.080}
    tot = sum(larghi[q] for q in testo)
    x = -tot / 2
    p = lambda e, h: (c + (0.565 + h) * math.cos(t) + e * math.sin(t), o + (0.565 + h) * math.sin(t) - e * math.cos(t))
    tratto = lambda xa, ha, xb, hb, w=0.012: prisma(BU, [p(xa - w, ha), p(xa + w, ha), p(xb + w, hb), p(xb - w, hb)], d - 0.02, d)
    for q in testo:
        m, h = x + larghi[q] / 2, 0.085
        if q == "I":
            tratto(m, -h, m, h)
        elif q == "V":
            tratto(m, -h, m - 0.028, h)
            tratto(m, -h, m + 0.028, h, 0.007)
        else:
            tratto(m + 0.030, -h, m - 0.030, h)
            tratto(m - 0.030, -h, m + 0.030, h, 0.007)
        x += larghi[q]


def castello(x, d):
    """telaio di ferro battuto a lira, parallelo alla facciata, coi riccioli e le due campane una sopra l'altra."""
    tubo = lambda pt, r=0.017: [tube(FE, (x + a[0], a[1], d), (x + b[0], b[1], d), r, seg=4) for a, b in zip(pt, pt[1:])]

    def ricciolo(s, cx, cz, r, t0, giri, piede=None, ry=1.0):
        """spirale che si chiude verso il centro; piede = da dove parte il gambo."""
        n = max(6, round(giri * 9))
        pt = [(s * (cx + r * (1 - 0.78 * k / n) * math.cos(t0 + 2 * math.pi * giri * k / n)), cz + r * ry * (1 - 0.78 * k / n) * math.sin(t0 + 2 * math.pi * giri * k / n)) for k in range(n + 1)]
        tubo(([(s * piede[0], piede[1])] if piede else []) + pt)

    for s in LAT:
        tubo([(s * 0.66, 19.3), (s * 0.62, 20.79), (s * 0.60, 22.0)], 0.030)
        ball(FE, x + s * 0.60, 22.07, d, 0.055, 6)
        for e in LAT:                                      # puntoni che lo tengono dritto
            tube(FE, (x + s * 0.62, 20.60, d), (x + s * 0.74, 19.4, d + e * 0.42 - 0.12), 0.022, seg=5)
        ricciolo(s, 0.87, 21.98, 0.20, math.radians(200), -1.35, (0.62, 21.52))
        ricciolo(s, 0.72, 21.55, 0.10, math.radians(150), 1.0)
        ricciolo(s, 0.86, 20.10, 0.17, math.radians(-150), -1.2, (0.65, 19.62))
        ricciolo(s, 0.46, 21.80, 0.10, math.radians(60), 1.0)
        ricciolo(s, 0.47, 20.60, 0.10, math.radians(60), 1.0)
        ricciolo(s, 0.40, 20.96, 0.11, math.radians(180), -1.0, (0.61, 20.82))
        ricciolo(s, 0.30, 22.12, 0.18, math.radians(-30), 1.35, (0.60, 21.97))
        ricciolo(s, 0.12, 22.60, 0.085, math.radians(-100), 1.0)
        tubo([(s * 0.26, 22.30), (s * 0.15, 22.34), (s * 0.15, 22.46), (s * 0.04, 22.50)])
    for z in (20.79, 21.95):
        tube(FE, (x - 0.62, z, d), (x + 0.62, z, d), 0.022, seg=5)
    tube(FE, (x, 21.90, d), (x, 23.29, d), 0.016, seg=5)
    tubo([(0.0, 22.90), (0.11, 22.93), (0.15, 23.05)], 0.011)
    for z, k in ((20.13, 1.0), (21.25, 0.92)):
        lathe(RO, x, d, z, [(0.0, 0.27 * k), (0.04, 0.275 * k), (0.10, 0.22 * k), (0.30, 0.17 * k), (0.42, 0.155 * k), (0.49, 0.10 * k), (0.53, 0.02)], seg=14)
        lathe(FE, x, d, z - 0.08, [(0.0, 0.03), (0.05, 0.05), (0.10, 0.03)], seg=6)
        box(FE, x - 0.04, x + 0.04, z + 0.49, z + 0.70, d - 0.04, d + 0.04)


# ---- cappella dell'Assunta --------------------------------------------------------------------------------------------------------------------------
def cappella():
    f = KD
    fin = [(13.85, 4.50, 5.72, 0.425, 0.69, 4.19, 5.98), (19.22, 4.50, 5.72, 0.40, 0.69, 4.19, 5.98), (16.57, 5.28, 7.10, 0.475, 0.79, 4.93, 7.47)]
    porta_, bassa = rett(KC - 0.81, KC + 0.81, -0.02, 3.12), rett(11.95, 12.66, 0.02, 1.98)
    solido(CA, rett(K0, K1, FONDO, 9.0), [(rett(c - w, c + w, a, b), None) for c, a, b, w, *_ in fin] + [(porta_, None), (bassa, None)], f - 0.65, f)
    corsa(CO, [(K0, f), (K1, f)], [(0.0, 8.90), (0.03, 8.92), (0.06, 8.99), (0.10, 9.02), (0.10, 9.09), (0.0, 9.12)], -0.3)
    corsa(LI, [(K0, f), (K1, f)], [(0.08, 9.085), (0.08, 9.10), (0.0, 9.135)], -0.2)
    for a, b in ((12.75, 14.94), (18.12, K1)):
        corsa(ZO, [(a, f), (b, f)], [(0.04, FONDO), (0.04, 0.72), (0.06, 0.76), (0.06, 0.82), (0.0, 0.87)], -0.1)
    corsa(ZO, [(K0, f), (11.92, f)], [(0.03, FONDO), (0.03, 0.72), (0.0, 0.76)], -0.05)
    porta_verde(11.95, 12.66, 0.02, 1.98, f - 0.14, (0.46, 1.46))
    kit_d = f
    for c, a, b, w, W, A_, B_ in fin:
        finestra_traforata(c, a, b, w, W, A_, B_, kit_d)
    rnd = random.Random(3)                                 # la cima del muro è annerita, a frange
    orlo = [(K0 + (K1 - K0) * k / 40, 8.62 + 0.10 * math.sin(k * 0.9) - rnd.uniform(0, 0.12)) for k in range(41)]
    solido(MC, orlo + [(K1, 8.95), (K0, 8.95)], [], f - 0.02, f + 0.006)
    for k, x in enumerate((12.3, 13.35, 14.3, 15.2, 15.95, 17.55, 18.35, 19.3, 20.2, 20.95)):
        colatura(x, (7.6, 7.0, 7.9, 6.7, 7.75, 6.3, 7.3, 7.7, 7.0, 7.5)[k], 8.93, 0.30 + 0.06 * (k % 3), 70 + k, f + 0.002, 1 + k % 3)
    portale_barocco(f)
    # pluviale fra torre e cappella
    x, d = 11.78, 0.13
    prisma(PL, [(x - 0.10 + 0.0, 5.42), (x + 0.22, 5.42), (x + 0.36, 5.74), (x + 0.36, 5.82), (x - 0.04, 5.82), (x - 0.04, 5.74)], f, f + 0.30)
    tube(PL, (x + 0.12, 5.45, f + 0.12), (x - 0.04, 5.15, d), 0.055, seg=8)
    tube(PL, (x - 0.04, 5.17, d), (x - 0.04, -0.05, d), 0.055, seg=8)
    tube(PL, (x - 0.04, -0.03, d), (x - 0.02, -0.12, d + 0.10), 0.055, seg=8)


def finestra_traforata(c, z0, z1, w, W, a, b, f):
    """transenna di pietra a ottagoni e tondi, mostra strombata coi fregi."""
    den = rett(c - w, c + w, z0, z1)
    anello(CA, den, rett(c - W, c + W, a, b), [(0, f - 0.60), (0, f - 0.26), (0.55, f + 0.0), (0.62, f + 0.05), (0.90, f + 0.075), (1, f + 0.04), (1, f - 0.05)])
    righe = 6 if b - a > 2 else 4
    pz, px = (z1 - z0) / righe, 2 * w / 4
    fori = []
    for i in range(4):
        for j in range(righe):
            x, z, p, q = c - w + px * (i + 0.5), z0 + pz * (j + 0.5), px * 0.40, pz * 0.41
            fori.append([(x + p * u, z + q * v) for u, v in ((1, -0.45), (1, 0.45), (0.45, 1), (-0.45, 1), (-1, 0.45), (-1, -0.45), (-0.45, -1), (0.45, -1))])
            if i < 3 and j < righe - 1:
                fori.append(tondo(x + px / 2, z + pz / 2, px * 0.155, 6))
    solido(TG, rett(c - w - 0.01, c + w + 0.01, z0 - 0.01, z1 + 0.01), [(g, None) for g in fori], f - 0.36, f - 0.27)
    solido(BU, rett(c - w, c + w, z0, z1), [], f - 0.62, f - 0.50)
    # fregio della mostra: file di punte e foglie, architrave a gradini
    for s in LAT:
        x = c + s * (W - 0.075)
        punte(CA, a + 0.12, b - 0.14, x, f + 0.066, round((b - a) / 0.075), 0.042, 0.06, True)
        punte(CA, a + 0.30, b - 0.40, c + s * (w + (W - w) * 0.42), f - 0.07, round((b - a) / 0.09), 0.05, 0.07, True)
        box(CO, *sorted((c + s * (w + 0.02), c + s * (w + 0.13))), z1 + 0.02, b - 0.08, f - 0.24, f + 0.05)
    punte(CA, c - W + 0.1, c + W - 0.1, a + 0.075, f + 0.066, round(W * 2 / 0.075), 0.042, 0.06)
    corsa(CO, [(c - W, f), (c + W, f)], [(0.04, b - 0.10), (0.06, b - 0.06), (0.11, b - 0.02), (0.11, b + 0.03), (0.0, b + 0.05)], -0.1)
    box(CO, c - w - 0.02, c + w + 0.02, z1, b - 0.08, f - 0.30, f - 0.02)


def putto():
    q = scultura._uomo((0.02, 0.84, 0.03), (0, 0.60, 0.0), (0, 0.34, 0.0), ((-0.20, 0.52, 0.06), (0.21, 0.56, 0.02)), ((-0.02, 0.58, 0.17), (0.09, 0.66, 0.16)), ((-0.08, 0.19, 0.05), (0.09, 0.19, 0.02)), ((-0.09, 0.05, 0.0), (0.11, 0.05, -0.01)))
    q += [p for s in LAT for p in scultura._penne(s, 0.10 * s, 0.62, -0.08, 4, 0.22, 0.5, 1.4, 0.035)] + [("b", (0, 0.02, 0), (0.17, 0.02, 0.12)), ("c", (-0.10, 0.33, 0.08), (0.12, 0.31, 0.08), 0.045, 0.045)]
    return scultura.scolpisci("msg_putto", q, 0.0105, 1500, 1)


def portale_barocco(f):
    S, Q, F = scultura.santi(), scultura.bestiario(), scultura.figure()
    c = KC
    # porta di legno scuro a doghe, soglia
    d = f - 0.34
    box(LG, c - 0.82, c + 0.82, 0.0, 3.14, d - 0.08, d)
    for x in (-0.42, 0.0, 0.42):
        box(BU, c + x - 0.007, c + x + 0.007, 0.05, 3.10, d, d + 0.005)
    anello(LG, rett(c - 0.40, c + 0.40, 0.06, 2.12), rett(c - 0.425, c + 0.425, 0.05, 2.145), [(0, d), (0, d + 0.008), (1, d + 0.008), (1, d)])
    box(MA, c - 0.92, c + 0.92, -0.09, 0.0, f - 0.4, f + 0.24)
    anello(PT, rett(c - 0.81, c + 0.81, -0.02, 3.12), rett(c - 0.96, c + 0.96, -0.03, 3.27), [(0, f - 0.40), (0, f + 0.05), (0.30, f + 0.05), (0.36, f + 0.085), (0.85, f + 0.10), (1, f + 0.10), (1, f - 0.05)])
    for s in LAT:
        punte(PT, 0.05, 3.20, c + s * 0.905, f + 0.092, 42, 0.035, 0.03, True)
    punte(PT, c - 0.88, c + 0.88, 3.205, f + 0.092, 24, 0.035, 0.03)
    fr, gi, ro = Q["vaso_fregio"], scultura.leggera("girale", 120), Q["fiore"]
    for s in LAT:
        m = c + s * 1.17
        sx = lambda a, b: sorted((m + s * a, m + s * b))
        # piedistallo con la grottesca
        box(PT, m - 0.21, m + 0.21, -0.20, 1.0, f - 0.05, f + 0.17)
        pl = [(m - 0.21, f), (m - 0.21, f + 0.17), (m + 0.21, f + 0.17), (m + 0.21, f)]
        corsa(PT, pl, [(0.03, -0.20), (0.03, 0.03), (0.0, 0.06)], -0.08)
        corsa(PT, pl, [(0.0, 0.66), (0.03, 0.69), (0.03, 0.73), (0.0, 0.75), (0.0, 0.86), (0.03, 0.89), (0.06, 0.94), (0.06, 0.99), (0.0, 1.01)], -0.08)
        anello(PT, rett(m - 0.155, m + 0.155, 0.12, 0.60), rett(m - 0.185, m + 0.185, 0.09, 0.63), [(0, f + 0.16), (0, f + 0.195), (1, f + 0.195), (1, f + 0.16)])
        posa(PT, fr, m, 0.14, f + 0.16, 0.44)
        posa(PT, scultura.leggera("testina_piccola", 90), m, 0.40, f + 0.19, 0.42)
        # lesena: rosoni e girali alternati
        box(PT, m - 0.19, m + 0.19, 1.0, 3.18, f - 0.05, f + 0.08)
        anello(PT, rett(m - 0.135, m + 0.135, 1.06, 3.10), rett(m - 0.19, m + 0.19, 1.01, 3.16), [(0, f + 0.07), (0, f + 0.12), (0.6, f + 0.135), (1, f + 0.12), (1, f + 0.05)])
        for z in (1.72, 2.37):
            anello(PT, tondo(m, z, 0.055, 14), tondo(m, z, 0.125, 14), [(0, f + 0.08), (0, f + 0.10), (0.35, f + 0.135), (0.60, f + 0.10), (0.85, f + 0.13), (1, f + 0.08)])
            ball(PT, m, z, f + 0.09, 0.05, 8)
        for z, t0 in ((1.06, 0.0), (3.10, math.pi)):          # mezzi rosoni in fondo e in cima
            for r in (0.11, 0.06):
                nastro(PT, [(m + r * math.cos(t0 + math.pi * k / 8), z + r * math.sin(t0 + math.pi * k / 8)) for k in range(9)], 0.030, f + 0.07, f + 0.13)
        for z, k in ((1.36, 1), (2.05, -1), (2.74, 1)):
            for q in LAT:
                posa(PT, gi, m + q * 0.055, z + 0.02, f + 0.07, 0.33, q * k)
            posa(PT, scultura.leggera("fiore", 50), m, z + 0.10, f + 0.09, 0.30)
        # capitello con le voluttine
        box(PT, m - 0.20, m + 0.20, 3.17, 3.44, f - 0.05, f + 0.11)
        for q in LAT:
            chiocciola(PT, m + q * 0.145, 3.33, 0.095, f + 0.05, f + 0.19, q, 1.4, 0.36)
        foglia(PT, m, 3.26, 0.10, 0.0, f + 0.08, f + 0.16)
        box(PT, m - 0.25, m + 0.25, 3.42, 3.48, f - 0.05, f + 0.18)
        # fianchi: volute in basso, mensola (col putto solo a sinistra), testa barbuta in alto
        chiocciola(PT, m + s * 0.36, 0.83, 0.15, f - 0.03, f + 0.10, s, 1.5, 0.32)
        nastro(PT, curva([(m + s * x, z) for x, z in ((0.27, 0.72), (0.31, 0.52), (0.26, 0.30), (0.25, 0.02))], 3), [0.10] * 7 + [0.07] * 3, f - 0.03, f + 0.08)
        nastro(PT, curva([(m + s * x, z) for x, z in ((0.62, 1.06), (0.46, 1.03), (0.33, 1.08), (0.25, 1.24))], 3), 0.10, f - 0.03, f + 0.12)
        k = m + s * 0.58
        chiocciola(PT, k, 1.12, 0.115, f - 0.02, f + 0.20, s, 1.4, 0.34)
        box(PT, k - 0.17, k + 0.17, 1.25, 1.31, f - 0.02, f + 0.27)
        if s < 0:
            posa(ST, putto(), k, 1.30, f + 0.13, 0.82)
        else:
            box(PT, k - 0.15, k + 0.15, 1.30, 1.52, f - 0.02, f + 0.07)
        posa(PT, F["erma"], m + s * 0.28, 2.32, f + 0.02, 0.60, s)
        chiocciola(PT, m + s * 0.29, 2.32, 0.10, f - 0.02, f + 0.10, -s, 1.3, 0.36)
        nastro(PT, curva([(m + s * x, z) for x, z in ((0.22, 2.20), (0.24, 1.9), (0.22, 1.5), (0.24, 1.25))], 3), 0.05, f - 0.02, f + 0.05)
    # trabeazione
    box(PT, c - 1.38, c + 1.38, 3.26, 3.98, f - 0.05, f + 0.13)
    pl = [(c - 1.38, f), (c - 1.38, f + 0.19), (c - 0.96, f + 0.19), (c - 0.96, f + 0.13), (c + 0.96, f + 0.13), (c + 0.96, f + 0.19), (c + 1.38, f + 0.19), (c + 1.38, f)]
    for s in LAT:
        box(PT, *sorted((c + s * 0.96, c + s * 1.38)), 3.48, 3.98, f - 0.02, f + 0.19)
    corsa(PT, pl, [(0.0, 3.47), (0.02, 3.49), (0.02, 3.54), (0.04, 3.56), (0.04, 3.61), (0.07, 3.65), (0.07, 3.69), (0.0, 3.71)], -0.1)
    corsa(PT, pl, [(0.0, 3.88), (0.03, 3.90), (0.03, 3.97), (0.10, 3.99), (0.16, 4.01), (0.16, 4.07), (0.21, 4.11), (0.21, 4.14), (0.0, 4.16)], -0.12)
    corsa(LI, pl, [(0.20, 4.135), (0.20, 4.15), (0.0, 4.175)], -0.1)
    punte(PT, c - 0.95, c + 0.95, 3.935, f + 0.16, 28, 0.03, 0.03)
    # cartiglio ovale
    ov = lambda a, b: ellisse(c, 3.36, a, b, 22)
    prisma(PT, ov(0.40, 0.17), f + 0.08, f + 0.215)
    anello(PT, ov(0.37, 0.15), ov(0.44, 0.215), [(0, f + 0.20), (0, f + 0.235), (0.5, f + 0.255), (1, f + 0.23), (1, f + 0.1)])
    for s in LAT:
        prisma(PT, [(c + s * x, 3.36 + z) for x, z in ((0.42, -0.10), (0.56, 0.0), (0.42, 0.10))], f + 0.1, f + 0.20)
        chiocciola(PT, c + s * 0.10, 3.63, 0.075, f + 0.1, f + 0.23, s, 1.3, 0.38)
        chiocciola(PT, c + s * 0.24, 3.58, 0.05, f + 0.1, f + 0.21, s, 1.2, 0.4)
    ball(PT, c, 3.66, f + 0.17, 0.05, 6)
    coronamento(c, f, S)


def coronamento(c, f, S):
    """sopra la cornice: due vasi baccellati sulle basi a volute e la Madonna in mezzo."""
    m = f + 0.12
    for s in LAT:
        x = c + s * 1.19
        disegno(ST, specchia([(0, 4.53), (0.20, 4.53), (0.22, 4.40), (0.30, 4.26), (0.42, 4.15), (0, 4.15)], x), f - 0.02, m + 0.08)
        box(ST, x - 0.24, x + 0.24, 4.52, 4.59, f - 0.02, m + 0.14)
        for q in LAT:
            chiocciola(ST, x + q * 0.10, 4.37, 0.085, m, m + 0.13, q, 1.3, 0.36)
            chiocciola(ST, x + q * 0.31, 4.41, 0.11, f, m + 0.11, -q, 1.4, 0.34)
            nastro(ST, curva([(x + q * a, z) for a, z in ((0.32, 4.29), (0.40, 4.20), (0.50, 4.22), (0.56, 4.32))], 3), 0.075, f, m + 0.08)
            foglia(ST, x + q * 0.50, 4.27, 0.13, -q * 1.2, f, m + 0.06)
        posa(ST, S["pigna"], x, 4.58, m, 0.285)
    for s in LAT:
        chiocciola(ST, c + s * 0.25, 4.37, 0.175, f, m + 0.16, s, 1.7, 0.27)
        nastro(ST, [(c + s * a, z) for a, z in ((0.40, 4.24), (0.30, 4.18), (0.16, 4.17))], 0.05, f, m + 0.10)
    prisma(ST, [(c - 0.14, 4.15), (c + 0.14, 4.15), (c + 0.22, 4.60), (c - 0.22, 4.60)], f, m + 0.10)
    corsa(ST, [(c - 0.22, f), (c - 0.22, m + 0.12), (c + 0.22, m + 0.12), (c + 0.22, f)], [(0.0, 4.58), (0.02, 4.60), (0.05, 4.66), (0.05, 4.72), (0.0, 4.73)], -0.1)
    posa(ST, S["orante"], c, 4.72, m - 0.01, 1.05 / 1.72)


# ---- sagrato ----------------------------------------------------------------------------------------------------------------------------------------
# orlo del gradino alto (x, d), dalla ringhiera al cantone della cappella
ORLO = [(-8.10, 7.40), (-5.90, 8.10), (-2.0, 8.50), (1.2, 8.50), (4.1, 8.25), (5.6, 7.35), (7.3, 5.75), (9.0, 5.30), (11.8, 5.0), (16.0, 4.75), (20.9, 4.5)]
SCALINI_N = [(-11.9, 2.9), (-9.6, 4.3)]                    # il pezzo di gradini a sinistra della rampa


def fuori(pl, o):
    return scultura.scosta(pl, o)


def sagrato():
    alto = [(20.9, KD - 0.1), (-7.4, KD - 0.1), (-7.4, -13.6), (-11.9, -13.6), (-11.9, 2.9), (-9.6, 4.3), (-9.6, 2.0), (-8.1, 2.0)]
    lastra(SA, (alto + ORLO)[::-1], FONDO + 1.0, -0.20)
    # due alzate di pietra consumata
    for k, (z, o) in enumerate(((-0.20, 0.0), (-0.36, 0.40))):
        for pl in (ORLO, SCALINI_N):
            a, b = fuori(pl, o - 0.42), fuori(pl, o + 0.03)
            lastra(GR, (a + b[::-1])[::-1] if pl is ORLO else (a + b[::-1])[::-1], z - 0.40, z + 0.004)
    # rampa con la ringhierina
    v = [kit.P(x, z, d) for x in (-9.62, -8.08) for d, z in ((1.7, FONDO + 1.0), (1.7, -0.197), (2.1, -0.197), (5.35, -0.52), (5.35, FONDO + 1.0))]
    kit.add(SA, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
    q = lambda d: -0.197 - 0.323 * max(0.0, min(1.0, (d - 2.1) / 3.25))
    x = -8.02
    for h, r in ((0.95, 0.022), (0.80, 0.012), (0.12, 0.014)):
        tube(FE, (x, q(2.0) + h, 2.0), (x, q(5.3) + h, 5.3), r, seg=5)
    for k in range(23):
        d = 2.0 + 3.3 * k / 22
        tube(FE, (x, q(d) + (0.0 if k in (0, 11, 22) else 0.12), d), (x, q(d) + 0.95, d), 0.018 if k in (0, 11, 22) else 0.009, seg=4)


# ---- fianchi, retro, tetti ----------------------------------------------------------------------------------------------------------------------------
def faccia(s, x, d0, d1):
    """piano di lavoro su un fianco: rende mezza larghezza, funzione dalla d della pianta alla x della faccia, piano di prima."""
    w, base = su_faccia((x, d0), (x, d1)) if s > 0 else su_faccia((-x, d1), (-x, d0))
    return w, (lambda d: s * (-w + (d0 - d))), base


def fianchi():
    # fianco nord intonacato, con le due finestre strombate
    w, u, base = faccia(-1, 7.60, -0.70, -13.40)
    vani = [arco_vano(u(d), 6.60, 9.05, 1.0) for d in (-4.65, -11.40)]
    solido(IN, rett(-w, w, 0.80, 11.40), [(v, None) for v in vani], -0.80, -0.02)
    solido(ZO, rett(-w, w, FONDO, 0.84), [], -0.5, 0.03)
    for v, d in zip(vani, (-4.65, -11.40)):
        den = [(u(d) + (x - u(d)) * 0.62, 6.78 + (z - 6.60) * 0.86) for x, z in v]
        anello(PI, den, v, [(0, -0.80), (0, -0.68), (1, -0.03), (1, -0.80)])
        solido(VT, den, [], -0.78, -0.72)
        for z in (7.5, 8.2, 8.9):
            box(IF, u(d) - 0.62, u(d) + 0.62, z - 0.02, z + 0.02, -0.73, -0.69)
        box(IF, u(d) - 0.02, u(d) + 0.02, 6.78, 9.72, -0.73, -0.69)
    corsa(CO, [(-w, 0.0), (w, 0.0)], [(0.0, 11.28), (0.05, 11.32), (0.08, 11.40), (0.08, 11.47), (0.0, 11.50)], -0.3)
    for d in (-1.75, -6.95):                               # doccioni
        box(CO, u(d) - 0.10, u(d) + 0.10, 10.30, 10.46, -0.1, 0.95)
    tube(PL, (u(-13.22), 10.4, 0.10), (u(-13.22), -0.1, 0.10), 0.06, seg=6)
    kit.frame[:] = base
    box(PI, W0, W0 + 0.7, 0.8, 12.0, -0.78, -0.4)
    # transetto nord
    x0, x1, a, b = -11.90, -7.60, -13.40, -22.0
    v = arco_vano(-9.30, 6.50, 8.75, 0.80)
    solido(PI, rett(x0, x1 + 0.3, FONDO, 11.05), [(v, None), (rett(-8.86, -8.26, 0.02, 2.20), None)], a - 0.7, a)
    den = [(-9.30 + (x + 9.30) * 0.74, 6.50 + (z - 6.50) * 0.82) for x, z in v]
    anello(PI, den, v, [(0, a - 0.70), (0, a - 0.60), (1, a - 0.01), (1, a - 0.70)])
    solido(BU, den, [], a - 0.69, a - 0.64)
    for k in range(5):
        x = -9.30 + 0.59 * (k - 2) / 2
        box(MA, x - 0.022, x + 0.022, 6.50, 8.35 + (0.60 if k == 2 else 0.45 if k in (1, 3) else 0.0), a - 0.65, a - 0.60)
    for k in range(6):
        box(MA, -9.89, -8.71, 6.52 + 0.37 * k, 6.565 + 0.37 * k, a - 0.65, a - 0.60)
    box(RO, -8.86, -8.26, 0.02, 2.20, a - 0.2, a - 0.12)
    for k in range(5):
        box(RO, -8.80, -8.32, 0.14 + 0.41 * k, 0.45 + 0.41 * k, a - 0.13, a - 0.10)
    corsa(PT, [(-8.95, a), (-8.15, a)], [(0.0, 2.92), (0.04, 2.95), (0.14, 3.04), (0.17, 3.12), (0.0, 3.16)], -0.1)
    for s in LAT:
        chiocciola(PT, -8.55 + s * 0.42, 2.58, 0.13, a - 0.02, a + 0.06, -s, 1.4, 0.34)
    posa(PT, scultura.bestiario()["conchiglia"], -8.55, 2.58, a, 0.45)
    box(PI, x0, -8.98, FONDO, 5.35, a - 0.1, a + 0.32)
    prisma_tetto(CO, x0, -8.98, 5.35, 5.72, a + 0.34, a)
    lastra(PI, [(x0, a - 0.69), (x1 + 0.3, a - 0.69), (x1 + 0.3, b), (x0, b)][::-1], FONDO, 11.0)
    corsa(CO, [(x0 + 0.3, b), (x0, b), (x0, a), (x1, a)], [(0.0, 10.92), (0.04, 10.95), (0.07, 11.02), (0.07, 11.10), (0.0, 11.13)], -0.3)
    # navata, navatelle, transetto sud, abside, sacrestia
    box(IN, W0 + 0.80, 7.40, FONDO, 11.30, -21.0, -0.7)
    box(IN, W0 + 0.02, W0 + 0.85, FONDO, 11.30, -21.0, -13.35)
    box(TR, W0 + 0.3, 7.1, 11.2, 11.34, -20.8, -0.7)
    box(PI, -3.90, 3.60, 11.2, 12.95, -21.0, -0.6)
    corsa(CO, [(-3.90, -0.62), (-3.90, -21.0), (3.60, -21.0), (3.60, -0.62)][::-1], [(0.0, 12.85), (0.05, 12.90), (0.05, 13.0), (0.0, 13.02)], -0.3)
    prisma(TR, [(-3.75, 12.90), (3.45, 12.90), (3.45, 12.95), (-0.15, 13.16), (-3.75, 12.95)], -20.9, -0.62)
    corsa(CO, [(7.40, -0.7), (7.40, -21.0), (W0 + 0.02, -21.0)][::-1], [(0.0, 11.20), (0.05, 11.24), (0.05, 11.42), (0.0, 11.45)], -0.3)
    box(IN, 7.2, 10.45, FONDO, 10.40, -21.3, -13.10)
    box(TR, 7.3, 10.30, 10.30, 10.46, -21.1, -13.25)
    lastra(PI, [(-6.40, -20.8), (-6.40, -28.5), (3.95, -28.5), (3.95, -20.8)], FONDO, 9.80)
    corsa(CO, [(-6.40, -21.0), (-6.40, -28.5), (3.95, -28.5), (3.95, -21.0)][::-1], [(0.0, 9.70), (0.05, 9.74), (0.05, 9.90), (0.0, 9.93)], -0.3)
    lastra(IN, [(3.9, -20.8), (3.9, -27.0), (6.75, -27.0), (6.75, -28.7), (13.90, -28.7), (13.90, -21.0)], FONDO, 7.70)
    lastra(TR, [(4.0, -21.0), (4.0, -26.8), (6.9, -26.8), (6.9, -28.5), (13.75, -28.5), (13.75, -21.0)], 7.6, 7.78)
    box(IN, 9.15, 12.15, FONDO, 4.60, -30.5, -28.6)
    # cappella: atrio basso davanti, aula alta dietro
    box(CA, K0, K1, FONDO, 8.92, -6.3, KD - 0.6)
    box(TR, K0 + 0.1, K1 - 0.1, 8.85, 8.98, -6.3, KD - 0.3)
    box(CA, 11.25, K1, FONDO, 10.80, -21.45, -6.20)
    corsa(CO, [(11.25, -21.45), (11.25, -6.20), (K1, -6.20), (K1, -21.45), (11.6, -21.45)], [(0.0, 10.70), (0.05, 10.75), (0.05, 10.93), (0.0, 10.97)], -0.3)
    box(TR, 11.45, K1 - 0.2, 10.70, 10.86, -21.25, -6.40)
    prisma(TR, [(18.95, 10.8), (20.20, 10.8), (20.20, 10.98), (18.95, 11.46)], -7.9, -6.55)       # abbaino della scala
    campanile()


def prisma_tetto(mat, x0, x1, za, zb, da, db):
    """falda: bassa (za) in fuori a da, alta (zb) contro il muro a db."""
    v = [kit.P(x, z, d) for x in (x0, x1) for d, z in ((da, za - 0.05), (da, za), (db, zb), (db, za - 0.05))]
    kit.add(mat, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def campanile():
    """torre dietro l'abside: dalla piazza non si vede; pianta e altezza dalle ortofoto e dalla Carta Tecnica, il resto è semplice."""
    x0, x1, d0, d1 = 2.35, 7.25, -20.9, -25.9
    lastra(CP, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)][::-1], FONDO, 18.6)
    giro = [(x0, d1), (x0, d0), (x1, d0), (x1, d1), (x0, d1), (x0, d0 - 0.5)]
    corsa(CO, giro, [(0.0, 13.55), (0.05, 13.60), (0.12, 13.70), (0.12, 13.80), (0.0, 13.84)], -0.2)
    corsa(CO, giro, [(0.0, 18.25), (0.06, 18.30), (0.10, 18.42), (0.24, 18.50), (0.28, 18.62), (0.0, 18.68)], -0.2)
    corsa(CP, giro, [(0.0, 18.6), (0.0, 19.05), (0.04, 19.07), (0.04, 19.13), (0.0, 19.15)], -0.25)
    c = [(x0, d1), (x0, d0), (x1, d0), (x1, d1)]
    for i in range(4):
        w, base = su_faccia(c[i], c[(i + 1) % 4])
        v = arco_vano(0.0, 14.7, 16.6, 0.62)
        anello(CO, v, [(x * 1.28, 14.6 if z < 15 else 16.6 + (z - 16.6) * 1.28) for x, z in v], [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
        solido(BU, v, [], -0.03, 0.015)
        for s in LAT:
            box(CO, *sorted((s * w, s * (w - 0.45))), 13.8, 18.3, -0.05, 0.04)
        kit.frame[:] = base


def da_lontano():
    """sagome semplici che si vedono solo nella versione da lontano, dove i pezzi piccoli sono stati tolti."""
    for x, d in LAMPIONI:
        lontana(FE, rett(x - 0.36, x + 0.36, 3.26, 3.40), d - 0.03, d + 0.03, False)
        for a, b in ((-0.27, 0.27), (0.27, 0.27), (-0.27, -0.27), (0.27, -0.27)):
            lontana(GB, tondo(x + a, 3.73, 0.165, 6), d + b - 0.05, d + b + 0.05, False)
    for c in (-2.75, 2.85):
        lontana(FE, [(c - 0.36, 2.96), (c, 2.70), (c + 0.36, 2.96), (c, 3.12)], 0.0, 0.16, False)
        for a in (-0.33, -0.12, 0.12, 0.33):
            lontana(GB, tondo(c + a, 3.07, 0.082, 6), 0.16, 0.26, False)
    lontana(BZ, [(4.47 + a, 4.95 + b) for a, b in ((-0.16, 0.30), (-0.32, 0.10), (-0.30, -0.14), (-0.42, -0.36), (0.42, -0.36), (0.30, -0.14), (0.32, 0.10), (0.16, 0.30), (0.12, -0.12), (-0.12, -0.12))], 0.03, 0.06, False)
    for k in range(8):
        lontana(SC, rett(4.10, 4.68, 2.70 + 0.245 * k, 2.80 + 0.245 * k), 0.03, 0.052, False)
    for c, a, b, w in ((13.85, 4.50, 5.72, 0.425), (19.22, 4.50, 5.72, 0.40), (16.57, 5.28, 7.10, 0.475)):
        for k in range(5):
            x = c - w + 2 * w * k / 4
            lontana(TG, rett(x - 0.035, x + 0.035, a, b), KD - 0.36, KD - 0.30, False)
        n = 6 if b - a > 1.5 else 4
        for k in range(n + 1):
            z = a + (b - a) * k / n
            lontana(TG, rett(c - w, c + w, z - 0.045, z + 0.045), KD - 0.36, KD - 0.29, False)


# ---- collisioni, montaggio ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for a, b in ((W0, -0.88), (0.88, W1)):
            box(PI, a, b, FONDO, 12.4, -0.75, 0.05)
        box(PI, -0.88, 0.88, FONDO, 12.4, -0.75, -0.40)
        for s in LAT:
            box(PT, *sorted((s * 1.0, s * 1.46)), FONDO, 4.3, 0.0, 0.45)
        prisma(PA, [(-7.0, 12.4), (6.5, 12.4), (6.5, 13.2), (4.0, 15.8), (3.6, 16.6), (1.7, 16.9), (0.4, 18.2), (-0.6, 18.2), (-1.9, 16.9), (-3.8, 16.6), (-4.2, 15.8), (-7.0, 13.2)], -0.6, 0.0)
        box(IN, W0, 7.40, FONDO, 11.45, -21.0, -0.7)
        box(PI, -3.90, 3.60, 11.4, 13.1, -21.0, -0.6)
        box(PI, -11.90, W0, FONDO, 11.1, -22.0, -13.40)
        box(PI, -11.90, -8.98, FONDO, 5.5, -13.4, -13.08)
        box(TB, T0, T1 + 0.13, FONDO, 6.5, -3.5, 0.0)
        box(TM, T0, T1, 6.5, 19.5, -3.45, -0.05)
        box(CA, K0, KC - 0.81, FONDO, 9.1, -6.3, KD)
        box(CA, KC + 0.81, K1, FONDO, 9.1, -6.3, KD)
        box(CA, KC - 0.81, KC + 0.81, FONDO, 9.1, -6.3, KD - 0.34)
        for s in LAT:
            box(PT, *sorted((KC + s * 0.95, KC + s * 1.42)), FONDO, 4.15, KD, KD + 0.2)
        box(CA, 11.25, K1, FONDO, 10.95, -21.45, -6.2)
        box(IN, 7.2, 10.45, FONDO, 10.45, -21.3, -13.1)
        box(PI, -6.40, 3.95, FONDO, 9.9, -28.5, -20.8)
        lastra(IN, [(3.9, -20.8), (3.9, -27.0), (6.75, -27.0), (6.75, -28.7), (13.90, -28.7), (13.90, -21.0)], FONDO, 7.78)
        box(IN, 9.15, 12.15, FONDO, 4.6, -30.5, -28.6)
        box(CP, 2.35, 7.25, FONDO, 19.1, -25.9, -20.9)
        # sagrato: piano e gradini come rampe, così si sale lisci
        alto = [(20.9, KD - 0.1), (-7.4, KD - 0.1), (-7.4, -13.6), (-11.9, -13.6), (-11.9, 2.9), (-9.6, 4.3), (-9.6, 2.0), (-8.1, 2.0)]
        lastra(SA, (alto + ORLO)[::-1], -0.9, -0.20)
        for pl in (ORLO, SCALINI_N):
            a, b = pl, fuori(pl, 0.95)
            n = len(pl)
            v = [kit.P(x, -0.20, d) for x, d in a] + [kit.P(x, -ZT, d) for x, d in b] + [kit.P(x, -0.9, d) for x, d in b] + [kit.P(x, -0.9, d) for x, d in a]
            kit.add(GR, v, [[i + k * n, i + 1 + k * n, i + 1 + (k + 1) % 4 * n, i + (k + 1) % 4 * n] for k in range(4) for i in range(n - 1)] + [[0, n, 2 * n, 3 * n], [4 * n - 1, 3 * n - 1, 2 * n - 1, n - 1]])
        v = [kit.P(x, z, d) for x in (-9.62, -8.08) for d, z in ((1.7, -0.9), (1.7, -0.197), (2.1, -0.197), (5.35, -0.52), (5.35, -0.9))]
        kit.add(SA, v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
        box(FE, -8.05, -7.99, -0.6, 0.75, 2.0, 5.3)
        for x, d in LAMPIONI:
            box(FE, x - 0.12, x + 0.12, -0.3, 4.2, d - 0.12, d + 0.12)
            box(GR, x - 0.55, x + 0.55, -0.3, -0.03, d - 0.55, d + 0.55)
    solo_urto(f)


LAMPIONI = ((-5.80, 4.60), (6.20, 4.40))


def conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme, n=256):
    """muro di conci squadrati e puliti: corsi quasi uguali, giunti sottili, poche ombre. lungo = in quadretti, buchi = quanti."""
    rng = np.random.default_rng(seme)
    tagli = np.round(np.arange(corsi + 1) * n / corsi + np.r_[0, rng.uniform(-0.12, 0.12, corsi - 1), 0] * n / corsi).astype(int)
    t, caldo = np.ones((n, n)), np.zeros((n, n))
    for z0, z1 in zip(tagli, tagli[1:]):
        k = max(2, round(n / lungo + rng.uniform(-0.6, 0.6)))
        xs = np.sort((np.arange(k) + rng.uniform(-0.30, 0.30, k) + rng.random()) * n / k % n).astype(int)
        for a, b in zip(xs, np.r_[xs[1:], xs[0] + n]):
            q = np.arange(a, b) % n
            t[z0:z1, q], caldo[z0:z1, q] = 1 + rng.normal(0, var), rng.normal(0, 0.007)
            t[z0:z1, a % n] *= giunto + 0.03
        t[z0, :] *= giunto
    t = t * (1 + nuvole(rng, n, 4) * macchie * 0.6 + nuvole(rng, n, 32) * macchie + rng.uniform(-0.03, 0.03, (n, n)))
    for _ in range(buchi):
        a, b, w = rng.integers(n), rng.integers(n), rng.integers(1, 4)
        t[b, np.arange(a, a + w) % n] *= rng.uniform(0.72, 0.88)
    c = np.array(kit.COLORS[nome]) * t[..., None]
    c[..., 0] += caldo
    c[..., 2] -= caldo
    return salva(nome, c, FILE)


def calce(nome, macchie, grana, n=128):
    """intonaco: nuvole larghe e grana leggera, senza buchi."""
    rng = np.random.default_rng(1794 + len(nome))
    t = 1 + nuvole(rng, n, 4) * macchie + nuvole(rng, n, 16) * macchie * 0.8 + rng.uniform(-grana, grana, (n, n))
    return salva(nome, np.array(kit.COLORS[nome]) * t[..., None], FILE)


def tavole(nome, n=128):
    """legno verniciato e sbiadito: righe verticali appena diverse."""
    rng = np.random.default_rng(len(nome))
    return salva(nome, np.array(kit.COLORS[nome]) * (1 + nuvole(rng, n, 8) * 0.10 + np.repeat(rng.uniform(-0.07, 0.07, (1, n)), n, 0) + rng.uniform(-0.03, 0.03, (n, n)))[..., None], FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    facciata()
    attico()
    portale()
    lapide()
    for x in (-2.75, 2.85):
        lampada(x)
    torre()
    cappella()
    sagrato()
    for x, d in LAMPIONI:
        lampione(x, d)
    fianchi()
    da_lontano()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.55
    ob["lod1_fermi"] = ",".join((PI, TB, TM, CA, IN, TR, SA, QU, MA, GB))
    ob["lod1_via"] = ",".join((SC, TG))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1794, {
        CO: rumore(0.09, 0.02), LI: rumore(0.16, 0.02), PT: rumore(0.06, 0.004), ST: rumore(0.09, 0.004), MC: rumore(0.08, 0.02), MD: rumore(0.10, 0.03), TR: rumore(0.09, 0.01), LG: rumore(0.12, 0.0), VT: rumore(0.05, 0.0),
        IF: rumore(0.06, 0.0), FE: rumore(0.06, 0.0), GB: rumore(0.02, 0.0), MA: rumore(0.035, 0.0), SC: rumore(0.03, 0.0), QU: rumore(0.01, 0.0), BZ: rumore(0.12, 0.0), BU: rumore(0.02, 0.0), GR: rumore(0.12, 0.03), PL: rumore(0.10, 0.0), TG: rumore(0.08, 0.0),
        SA: ("conci", 128, 5, 5, 0.05, 0.90, 0.08)})
    for nome, corsi, lungo, var, macchie, buchi, seme in ((PI, 14, 30, 0.013, 0.035, 130, 5), (PA, 12, 30, 0.030, 0.07, 260, 6), (TM, 13, 30, 0.016, 0.03, 60, 7), (TA, 10, 30, 0.018, 0.04, 60, 8), (CA, 14, 26, 0.024, 0.05, 200, 9), (CP, 12, 30, 0.03, 0.05, 160, 10), (ZO, 8, 44, 0.045, 0.10, 300, 11)):
        img[nome] = conci(nome, corsi, lungo, var, macchie, buchi, 0.90, seme)
    img[TB] = calce(TB, 0.020, 0.020)
    img[IN] = calce(IN, 0.055, 0.030)
    img[RO] = tavole(RO)
    img[VP] = calce(VP, 0.06, 0.02)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
