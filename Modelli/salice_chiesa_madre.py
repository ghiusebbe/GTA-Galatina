"""
Chiesa Madre di Santa Maria Assunta a Salice Salentino (piazza Plebiscito): facciata in carparo ricostruita dopo il crollo del 1689, tre ordini con volute e
guglie, portale in pietra leccese con l'Assunta, campanile di fine Settecento con la cupolina di maioliche a zig zag.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/salice_chiesa_madre.blend --python Modelli/salice_chiesa_madre.py [-- bozza]
    blender -b Modelli/salice_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme alla carta della Regione (Tools/sorgenti/salice_chiesa_madre/misure.json); fianco destro dal disegno del progetto di restauro.
Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), z dal marciapiede davanti ai gradini, d sporgenza dal muro delle ali.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, conca, lato, prisma, quattro  # noqa: E402
from kit import ball, box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import GH, contorno_arco, lontana, lontano_tornito, rett  # noqa: E402
from scultura import _ritto, anello, chiocciola, corsa, curva, lastra, muro_forato, nastro, posa, sagoma, scolpisci, solido, specchia, tornito, viso  # noqa: E402

ID = "salice_chiesa_madre"
P_ = "slcm_"
PF, PN, PT, SB, MO, SC, PL, ST, IN, TT, LE, VE, FE, BZ, GA, BL, BU = (P_ + n for n in (
    "conci_facciata", "conci_fianchi", "conci_torre", "tufo_basso", "modanature", "cornice_scura", "pietra_leccese", "statue", "intonaco", "lastrico", "legno", "vetro", "ferro",
    "bronzo", "gradini", "balaustri", "buio"))
MB, MV = P_ + "maiolica_bianca", P_ + "maiolica_verde"
kit.COLORS.update({
    PF: (0.845, 0.775, 0.635), PN: (0.79, 0.705, 0.55), PT: (0.755, 0.69, 0.56), SB: (0.79, 0.68, 0.485), MO: (0.86, 0.79, 0.65), SC: (0.715, 0.655, 0.53), PL: (0.90, 0.845, 0.72), ST: (0.885, 0.83, 0.71),
    IN: (0.90, 0.88, 0.82), TT: (0.67, 0.645, 0.575), LE: (0.235, 0.155, 0.115), VE: (0.17, 0.24, 0.29), FE: (0.13, 0.13, 0.14), BZ: (0.22, 0.21, 0.18), GA: (0.70, 0.665, 0.585), BL: (0.77, 0.71, 0.585),
    BU: (0.10, 0.09, 0.08), MB: (0.80, 0.81, 0.76), MV: (0.10, 0.235, 0.235)})
kit.TILE.update({PF: 2.0, PN: 2.0, PT: 2.0, SB: 2.0, MO: 3.0, SC: 2.0, PL: 2.0, ST: 1.5, IN: 3.0, TT: 3.0, LE: 1.5, VE: 1.0, FE: 1.0, BZ: 1.0, GA: 2.0, BL: 1.5, BU: 1.0, MB: 1.0, MV: 1.0})
A, B_ = (-10.3, -8.0), (10.3, -8.0)                        # il punto del luogo sta 8 m dietro la facciata

FONDO = -0.8
W = 10.30                                                  # mezza facciata
XB = 5.30                                                  # spigolo del corpo centrale
B, P = 0.22, 0.38                                          # filo del muro centrale e delle lesene
FF = -1.15                                                 # spessore del corpo di facciata
ZA = 9.55                                                  # cima delle ali
Z1, Z2 = 9.70, 15.95                                       # cima del primo e del secondo cornicione
ZG = 0.80                                                  # piano in cima alla gradinata
LES1 = ((1.77, 2.70), (4.10, 5.02))                        # lesene del primo ordine
LES2 = ((1.88, 2.58), (4.22, 4.92))                        # e del secondo
NAV, ZN = 4.20, 16.40                                      # mezza navata, cima dei suoi parapetti
XL, T0, T1 = 10.12, -19.10, -27.15                         # muri delle navatelle; transetto
TA, TB = -11.90, 12.50
XT, DT, HT = -5.86, -29.90, 2.78                           # campanile: centro e mezza larghezza


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def piano(d):
    """sposta il piano di lavoro a sporgenza d. Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, ux, uy, nx, ny]
    return prima


def risalti(lesene, xe=XB, b=B, p=P, da=0.0):
    """pianta del corpo centrale: muro, lesene in fuori, fianchi."""
    q = [(xe, da), (xe, b)]
    for x0, x1 in lesene[::-1]:
        q += [(x1, b), (x1, p), (x0, p), (x0, b)]
    return [(-x, d) for x, d in q] + q[::-1]


def ribassato(c, r, z0, zs, zv, n=10):
    """vano con l'arco ribassato: spalle a zs, chiave a zv."""
    f = zv - zs
    R = (r * r + f * f) / (2 * f)
    a = math.asin(r / R)
    return [(c - r, z0), (c + r, z0)] + [(c + R * math.sin(t), zv - R + R * math.cos(t)) for t in (a - 2 * a * k / n for k in range(n + 1))]


def scala_foro(foro, t):
    """contorno allargato di t: rettangoli e archi (ogni punto si sposta dal centro del vano)."""
    cx, cz = sum(p[0] for p in foro) / len(foro), (min(p[1] for p in foro) + max(p[1] for p in foro)) / 2
    hx, hz = max(p[0] for p in foro) - cx, max(p[1] for p in foro) - cz
    return [(cx + (x - cx) * (hx + t) / hx, cz + (z - cz) * (hz + t) / hz) for x, z in foro]


def mostra(mat, foro, t, dietro, sporge):
    """cornice piatta con un listello all'orlo attorno a un vano."""
    anello(mat, scala_foro(foro, -0.008), scala_foro(foro, t), [(0, dietro), (0, sporge * 0.6), (0.55, sporge * 0.6), (0.6, sporge), (1, sporge), (1, -0.03)])


def lesena(mat, x0, x1, z0, z1, p=P):
    box(mat, x0, x1, z0, z1, B - 0.3, p)


def anta(x0, x1, prof, mat=MO, b=B, p=P):
    """cornicetta che gira attorno a una lesena."""
    corsa(mat, [(x0, b - 0.02), (x0, p), (x1, p), (x1, b - 0.02)], prof, -0.1)


def cornicetta(c, w, z0, z1, d=B):
    """mensola a gola sopra le nicchie."""
    corsa(MO, [(c - w, d - 0.05), (c - w, d), (c + w, d), (c + w, d - 0.05)], [(0.02, z0), (0.05, z0 + 0.03), (0.05, z0 + 0.10), (0.13, z0 + 0.20), (0.16, z0 + 0.22), (0.16, z1), (0.0, z1 + 0.03)], -0.05)
    lontana(MO, rett(c - w - 0.1, c + w + 0.1, z0 + 0.1, z1), d, d + 0.15)


def voluta(mat, x, z, d, r, s, sp=0.14):
    kit.disc(mat, x, z, r * 0.98, d - sp, d - 0.03, 14)
    chiocciola(mat, x, z, r, d - 0.05, d, s, 1.7, 0.26)
    kit.disc(mat, x, z, r * 0.24, d - 0.05, d + 0.012, 8)


# ---- sculture --------------------------------------------------------------------------------------------------------------
def sculture():
    """statue dalle foto: sotto un vescovo (Sant'Agostino) e San Francesco, sopra San Tommaso e San Domenico, sul portale l'Assunta coi due putti."""
    D, T = {}, viso(0.02, 1.535, 0.045, 0.122, 0.09)
    mitra = [("t", (0.02, 1.62, 0.02), (0.02, 1.70, 0.02), 0.120, 0.128), ("t", (0.02, 1.69, 0.02), (0.02, 1.84, 0.02), 0.128, 0.070), ("t", (0.02, 1.83, 0.02), (0.02, 1.96, 0.02), 0.072, 0.016), ("c", (0.02, 1.64, 0.145), (0.02, 1.88, 0.07), 0.017, 0.013)]
    chiesetta = [("b", (0.31, 1.20, 0.17), (0.075, 0.085, 0.075)), ("t", (0.31, 1.27, 0.17), (0.31, 1.40, 0.17), 0.075, 0.015)]
    stola = [("c", (0.02 + l * 0.10, 1.30, 0.11), (0.02 + l * 0.06, 0.55, 0.23), 0.032, 0.040) for l in (-1, 1)] + [("t", (0.02, 0.60, 0.0), (0.02, 1.15, 0.0), 0.235, 0.18)]
    mantello = [("c", (0.02 + l * 0.21, 1.25, -0.02), (l * 0.33, 0.95, 0.02), 0.075, 0.075) for l in (-1, 1)] + [("c", (l * 0.33, 0.97, 0.02), (l * 0.27, 0.14, 0.0), 0.070, 0.085) for l in (-1, 1)]
    mantello += [("c", (l * 0.27, 0.95, -0.04), (l * 0.20, 0.10, -0.06), 0.10, 0.11) for l in (-1, 1)] + [("u", (0.02, 1.32, -0.03), (0.20, 0.09, 0.13))]
    D["agostino"] = scolpisci("salice_agostino", _ritto(((-0.31, 1.02, 0.08), (0.31, 1.00, 0.06)), ((-0.27, 1.22, 0.19), (0.31, 1.10, 0.18)), T, mitra + chiesetta + stola + mantello, manto=0), 0.0115, 2800, 2)
    # San Francesco: il crocifisso alzato in una mano, l'altro braccio col gomito in fuori e la mano sul petto
    saio = [("u", (0.02, 1.33, -0.02), (0.19, 0.085, 0.14)), ("c", (-0.16, 0.95, 0.10), (0.20, 0.95, 0.10), 0.034, 0.034), ("c", (0.07, 0.94, 0.17), (0.10, 0.42, 0.24), 0.020, 0.020), ("c", (0.36, 1.05, 0.05), (0.30, 0.88, 0.06), 0.06, 0.05)]
    croce = [("c", (-0.37, 1.16, 0.17), (-0.31, 1.56, 0.17), 0.018, 0.018), ("c", (-0.44, 1.41, 0.17), (-0.22, 1.44, 0.17), 0.017, 0.017), ("c", (-0.35, 1.28, 0.19), (-0.325, 1.44, 0.19), 0.026, 0.024)]
    D["francesco"] = scolpisci("salice_francesco", _ritto(((-0.28, 1.05, 0.10), (0.38, 1.07, 0.04)), ((-0.35, 1.26, 0.17), (-0.02, 1.13, 0.20)), T, saio + croce, manto=0), 0.0115, 2600, 2)
    # San Tommaso: la testa manca (2007 e 2022), resta il collo; maniche larghe, una mano al petto e l'altra in fuori
    maniche = [("c", (-0.36, 1.02, 0.06), (-0.33, 0.78, 0.07), 0.075, 0.055), ("c", (-0.24, 1.05, 0.13), (-0.33, 0.80, 0.08), 0.055, 0.045), ("c", (0.33, 1.06, 0.08), (0.34, 0.70, 0.08), 0.060, 0.045), ("c", (0.35, 1.12, 0.12), (0.35, 0.72, 0.09), 0.045, 0.040)]
    cappa = [("u", (0.02, 1.32, -0.01), (0.22, 0.10, 0.14)), ("b", (0.02, 0.62, 0.17), (0.075, 0.50, 0.022)), ("u", (0.02, 1.40, 0.02), (0.085, 0.045, 0.085))]
    D["tommaso"] = scolpisci("salice_tommaso", _ritto(((-0.37, 1.04, 0.05), (0.33, 1.05, 0.05)), ((-0.05, 1.20, 0.19), (0.38, 1.18, 0.14)), [], cappa + maniche, manto=0), 0.0115, 2600, 2)
    # San Domenico: avvolto nel mantello, il libro al petto, un giglio nell'altra mano
    libro = [("b", (-0.06, 1.16, 0.20), (0.095, 0.075, 0.030)), ("c", (0.24, 0.98, 0.21), (0.40, 1.30, 0.14), 0.024, 0.030), ("u", (0.41, 1.33, 0.14), (0.045, 0.055, 0.04)), ("b", (0.02, 0.60, 0.17), (0.075, 0.48, 0.022))]
    D["domenico"] = scolpisci("salice_domenico", _ritto(((-0.32, 1.02, 0.08), (0.33, 1.02, 0.06)), ((-0.10, 1.14, 0.20), (0.29, 1.08, 0.19)), viso(0.04, 1.535, 0.045, 0.122, 0.09), libro + mantello, manto=0), 0.0115, 2800, 2)
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.105, 1.54, -0.04), (0.02 + l * 0.15, 1.26, -0.05), 0.045, 0.055) for l in (-1, 1)]
    D["assunta"] = scolpisci("salice_assunta", _ritto(((-0.33, 1.02, 0.08), (0.33, 1.04, 0.08)), ((-0.24, 0.90, 0.20), (0.40, 1.42, 0.17)), viso(0.02, 1.535, 0.045, 0.120), velo + [("c", (-0.24, 1.15, -0.04), (-0.33, 0.45, 0.0), 0.06, 0.09)]), 0.0115, 3000, 2)
    # nuvola con le testine, sotto l'Assunta
    q = [("t", (0, 0.0, 0.02), (0, 0.10, 0.02), 0.36, 0.38), ("t", (0, 0.10, 0.02), (0, 0.36, 0.02), 0.31, 0.29), ("t", (0, 0.35, 0.02), (0, 0.42, 0.02), 0.34, 0.34)]
    for t in (-1.35, -0.8, -0.27, 0.27, 0.8, 1.35):            # festoni appesi
        q += [("u", (0.32 * math.sin(t), 0.27, 0.02 + 0.32 * math.cos(t)), (0.085, 0.11, 0.06))]
    for x in (-0.20, 0.02, 0.22):
        q += [("u", (x, 0.16, 0.20), (0.080, 0.090, 0.075)), ("u", (x, 0.155, 0.275), (0.016, 0.020, 0.018))]
        q += [("u", (x + l * 0.11, 0.12, 0.17), (0.07, 0.035, 0.04)) for l in (-1, 1)]
    D["testina"] = scolpisci("salice_testina", viso(0.0, 0.10, 0.0, 0.10) + [("u", (0, 0.03, -0.02), (0.08, 0.04, 0.05))], 0.009, 700, 1)
    D["nuvola"] = scolpisci("salice_nuvola", q, 0.012, 1400, 1)
    # putto in piedi, il corpo storto, un braccio verso la Vergine
    q = [("u", (0.02, 0.40, 0.0), (0.105, 0.10, 0.09)), ("u", (0.0, 0.54, 0.0), (0.10, 0.13, 0.085)), ("u", (-0.01, 0.66, 0.0), (0.12, 0.07, 0.08)), ("c", (-0.01, 0.70, 0.01), (0.0, 0.78, 0.02), 0.045, 0.04)] + viso(0.0, 0.855, 0.03, 0.105)
    q += [("c", (-0.05, 0.36, 0.01), (-0.09, 0.20, 0.06), 0.070, 0.052), ("c", (-0.09, 0.20, 0.06), (-0.10, 0.04, 0.01), 0.050, 0.036), ("c", (0.07, 0.36, 0.0), (0.14, 0.20, 0.03), 0.070, 0.052), ("c", (0.14, 0.20, 0.03), (0.10, 0.04, 0.0), 0.050, 0.036)]
    q += [("c", (-0.11, 0.67, 0.0), (-0.22, 0.52, 0.04), 0.045, 0.040), ("c", (-0.22, 0.52, 0.04), (-0.16, 0.36, 0.10), 0.040, 0.032), ("c", (0.10, 0.67, 0.0), (0.24, 0.62, 0.05), 0.045, 0.040), ("c", (0.24, 0.62, 0.05), (0.30, 0.76, 0.08), 0.038, 0.030)]
    q += [("c", (-0.10, 0.44, 0.08), (0.13, 0.36, 0.08), 0.045, 0.045), ("c", (-0.12, 0.44, 0.0), (-0.20, 0.10, -0.05), 0.05, 0.06), ("b", (0, 0.02, 0.0), (0.18, 0.025, 0.12))]
    q += [("c", (l * 0.05, 0.64, -0.07), (l * 0.24, 0.80 - 0.10 * k, -0.10), 0.05, 0.022) for l in (-1, 1) for k in range(3)]
    D["putto"] = scolpisci("salice_putto", q, 0.0105, 1700, 1)
    # vaso con la fiamma (sulle volute del terzo ordine) e vaso di frutta (ai lati dell'Assunta)
    q = [("u", (0, 0.42, 0), (0.25, 0.20, 0.22)), ("t", (0, 0.10, 0), (0, 0.26, 0), 0.075, 0.12), ("t", (0, 0.0, 0), (0, 0.10, 0), 0.18, 0.08), ("t", (0, 0.56, 0), (0, 0.62, 0), 0.20, 0.23)]
    q += [("u", (0.235 * math.cos(t), 0.40, 0.21 * math.sin(t)), (0.05, 0.14, 0.05)) for t in (2 * math.pi * k / 9 for k in range(9))]
    fiamma = [("c", (a, 0.62, b), (a * 0.9 + e, 0.62 + h, b * 0.8), 0.085, 0.020) for a, b, e, h in ((-0.15, 0.05, -0.02, 0.28), (-0.06, 0.10, 0.03, 0.44), (0.05, 0.08, -0.03, 0.36), (0.15, 0.04, 0.03, 0.30), (0.0, -0.08, 0.0, 0.42), (-0.11, -0.05, -0.04, 0.32), (0.11, -0.05, 0.04, 0.34))]
    D["fiaccola"] = scolpisci("salice_fiaccola", q + fiamma, 0.014, 1700, 1)
    frutta = [("t", (0, 0.58, 0), (0, 1.04, 0), 0.20, 0.03)] + [("u", (0.215 * math.cos(2.4 * k) * (1 - k / 30), 0.63 + 0.0175 * k, 0.20 * math.sin(2.4 * k) * (1 - k / 30)), (0.066, 0.066, 0.066)) for k in range(27)]
    manici = [("c", (l * 0.22, 0.52, 0), (l * 0.33, 0.44, 0), 0.032, 0.032) for l in (-1, 1)] + [("c", (l * 0.33, 0.44, 0), (l * 0.21, 0.30, 0), 0.032, 0.026) for l in (-1, 1)]
    D["frutta"] = scolpisci("salice_frutta", q + frutta + manici, 0.014, 1700, 1)
    # pigna a foglie in cima ai pinnacoli piccoli
    q = [("u", (0, 0.20, 0), (0.155, 0.16, 0.13)), ("t", (0, 0.0, 0), (0, 0.10, 0), 0.12, 0.07), ("t", (0, 0.32, 0), (0, 0.44, 0), 0.075, 0.03), ("u", (0, 0.46, 0), (0.055, 0.06, 0.05)), ("c", (0, 0.48, 0), (0, 0.58, 0), 0.03, 0.012)]
    q += [("c", (l * 0.03, 0.08, 0.11), (l * 0.13, 0.27, 0.09), 0.03, 0.02) for l in (-1, 1)] + [("u", (0, 0.20, 0.12), (0.055, 0.075, 0.03))]
    D["pigna"] = scolpisci("salice_pigna", q, 0.0125, 900, 1)
    return D


def statua(m, c, z, d, k, testa=True):
    posa(ST, m, c, z, d, k)
    h = 1.70 * k
    capo = [(c + 0.07 * k, z + h), (c - 0.05 * k, z + h)] if testa else []
    lontana(ST, [(c - 0.24 * k, z), (c + 0.26 * k, z), (c + 0.27 * k, z + 0.70 * h), (c + 0.08 * k, z + 0.82 * h)] + capo + [(c - 0.06 * k, z + 0.82 * h), (c - 0.25 * k, z + 0.70 * h)], d - 0.1, d + 0.12 * k)


# ---- le ali, basse e lisce --------------------------------------------------------------------------------------------------
SMUSSO = 0.34                                              # spigolo della facciata tagliato in basso, per i carri


def ala(s):
    fin = [(s * x, z) for x, z in rett(6.06, 7.12, 4.42, 6.55)]
    fin = fin if s > 0 else fin[::-1]
    r = lambda *a: [(s * x, z) for x, z in rett(*a)][::s]
    # specchi incassati di 5 cm: uno grande con la finestra, uno stretto sotto la cima
    solido(PF, r(XB - 0.05, 9.38, FONDO, ZA - 0.12), [(r(5.80, 9.30, 2.30, 7.66), None), (r(5.80, 9.05, 8.42, 8.86), None)], -0.10, 0.0)
    muro_forato(PF, *X(s, XB - 0.05, 9.42), FONDO, ZA - 0.12, fin, FF, -0.05)
    base = piano(-0.05)
    mostra(MO, fin, 0.20, -0.50, 0.06)
    box(MO, *X(s, 5.80, 7.38), 4.14, 4.26, -0.05, 0.11)
    kit.frame[:] = base
    box(VE, *X(s, 6.0, 7.2), 4.3, 6.6, -0.62, -0.50)
    box(BU, *X(s, 6.0, 7.2), 4.3, 6.6, FF + 0.1, -0.7)
    for x in (6.41, 6.77):
        box(FE, *X(s, x - 0.015, x + 0.015), 4.42, 6.55, -0.51, -0.47)
    for z in (4.95, 5.48, 6.01):
        box(FE, *X(s, 6.06, 7.12), z - 0.015, z + 0.015, -0.51, -0.47)
    # spigolo: smussato fino a 2,9 m, poi vivo
    f = lambda pl: [(s * x, d) for x, d in pl][::s]
    lastra(PF, f([(9.36, FF), (W, FF), (W, -SMUSSO), (W - SMUSSO, 0.0), (9.36, 0.0)]), FONDO, 2.95)
    lastra(PF, f([(9.36, FF), (W, FF), (W, 0.0), (9.36, 0.0)]), 3.22, ZA - 0.12)
    v = [kit.P(s * x, z, d) for x, z, d in ((9.36, 2.95, FF), (W, 2.95, FF), (W, 2.95, -SMUSSO), (W - SMUSSO, 2.95, 0.0), (9.36, 2.95, 0.0), (9.36, 3.22, FF), (W, 3.22, FF), (W, 3.22, 0.0), (9.36, 3.22, 0.0))]
    kit.add(PF, v, [[0, 1, 2, 3, 4], [5, 6, 7, 8], [0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 7], [3, 4, 8, 7], [4, 0, 5, 8]])
    # zoccolo di tufo giallo e cimasa sottile, che girano sul fianco
    pl = [(XB - 0.03, 0.0), (W - SMUSSO, 0.0), (W, -SMUSSO), (W, FF)]
    pt = [(XB - 0.03, 0.0), (W, 0.0), (W, FF)]
    pl, pt = (pl, pt) if s > 0 else ([(-x, d) for x, d in q[::-1]] for q in (pl, pt))
    corsa(SB, pl, [(0.06, FONDO), (0.06, 2.06)], -0.2)
    corsa(SB, pl, [(0.06, 2.055), (0.10, 2.10), (0.10, 2.17), (0.0, 2.24)], -0.2)
    corsa(MO, pt, [(0.0, ZA - 0.16), (0.05, ZA - 0.13), (0.10, ZA - 0.08)], -0.3)
    corsa(SC, pt, [(0.10, ZA - 0.085), (0.13, ZA - 0.05), (0.13, ZA - 0.01), (-0.3, ZA)], -0.3)


# ---- primo ordine ------------------------------------------------------------------------------------------------------------
def nicchia(c, r, z0, zs, w, statua_, zp, k, testa=True):
    """nicchia ad arco con la mostra a due fasce, il davanzale e la statua sul suo piedistallo."""
    foro = contorno_arco(c, r, z0, zs, 14)
    base = piano(B)
    mostra(MO, foro, w, -0.06, 0.06)
    kit.frame[:] = base
    base = piano(B - 0.05)
    conca(PF, c, r + 0.005, z0 - 0.02, zs, 0.52)
    kit.frame[:] = base
    corsa(MO, [(c - r - 0.24, B - 0.03), (c - r - 0.24, B), (c + r + 0.24, B), (c + r + 0.24, B - 0.03)], [(0.03, z0 - 0.27), (0.06, z0 - 0.22), (0.06, z0 - 0.12), (0.13, z0 - 0.06), (0.13, z0), (-0.02, z0 + 0.012)], -0.35)
    if zp > z0:                                            # piedistallo a riccioli
        lathe(ST, c, B - 0.12, z0, [(0.0, 0.29), (0.05, 0.30), (0.08, 0.25), (zp - z0 - 0.10, 0.27), (zp - z0 - 0.05, 0.31), (zp - z0, 0.31)], seg=10)
        for q in (-1, 1):
            chiocciola(ST, c + q * 0.13, z0 + 0.24, 0.115, B + 0.10, B + 0.17, -q, 1.4, 0.32)
    statua(statua_, c, zp, B - 0.12, k, testa)
    return foro



def primo_ordine(D):
    foro_porta = rett(-1.27, 1.27, FONDO, 5.91)
    fori = [(foro_porta, None)]
    for c, m in ((-3.40, "agostino"), (3.40, "francesco")):
        fori.append((nicchia(c, 0.50, 4.48, 6.05, 0.15, D[m], 4.98, 0.80), None))
        cornicetta(c, 0.60, 7.12, 7.40)
        solido(PF, rett(c - 0.68, c + 0.68, 4.45, 6.86), [(scala_foro(fori[-1][0], 0.12), None)], B - 0.1, B + 0.022)
    solido(PF, rett(-XB, XB, FONDO, Z1 - 0.15), fori, B - 0.25, B)
    for s in (-1, 1):
        box(PF, *X(s, 1.24, XB), FONDO, Z1 - 0.15, FF, B - 0.60)
        box(PF, *X(s, XB - 0.3, XB), FONDO, Z1 - 0.15, FF, B - 0.20)
        for x0, x1 in LES1:
            a, b = X(s, x0, x1)
            lesena(PF, a, b, FONDO, 8.6)
            anta(a, b, [(0.02, 7.62), (0.05, 7.65), (0.05, 7.70), (0.015, 7.72), (0.015, 7.86), (0.05, 7.89), (0.11, 8.00), (0.11, 8.10), (0.14, 8.12), (0.14, 8.17), (0.0, 8.19)])
    box(PF, -1.24, 1.24, 5.88, Z1 - 0.15, FF, B - 0.60)
    pl = risalti(LES1)
    m = len(pl) // 2
    for q in (pl[:m] + [(-1.72, B)], [(1.72, B)] + pl[m:]):    # lo zoccolo si ferma agli stipiti
        corsa(SB, q, [(0.07, FONDO), (0.07, 2.06)], -0.2)
        corsa(SB, q, [(0.07, 2.055), (0.11, 2.10), (0.11, 2.17), (0.0, 2.24)], -0.2)
    corsa(PF, pl, [(0.0, 8.16), (0.025, 8.18), (0.025, 8.32), (0.045, 8.33), (0.045, 8.46)], -0.2)
    corsa(MO, pl, [(0.05, 8.455), (0.09, 8.50), (0.09, 8.54), (0.0, 8.56)], -0.2)
    cornicione(pl, Z1, 0.42)


def cornicione(pl, z, sporto, dentro=-0.4, oltre=0.0):
    """gola, dentelli e gocciolatoio che seguono i risalti."""
    corsa(MO, pl, [(0.0, z - 0.60), (0.05, z - 0.57), (0.07, z - 0.52), (0.07, z - 0.34)], dentro)
    muro, pl = pl, [(x + math.copysign(oltre, x) if i in (0, 1, len(pl) - 2, len(pl) - 1) else x, d) for i, (x, d) in enumerate(pl)]
    corsa(MO, pl, [(0.16, z - 0.345), (0.20, z - 0.31), (sporto - 0.10, z - 0.28), (sporto - 0.05, z - 0.27), (sporto - 0.05, z - 0.14)], dentro)
    corsa(SC, pl, [(sporto - 0.05, z - 0.145), (sporto - 0.02, z - 0.11), (sporto + 0.03, z - 0.05), (sporto + 0.03, z - 0.01), (dentro, z + 0.05)], dentro)
    for (xa, da), (xb, db) in zip(muro, muro[1:]):
        if abs(da - db) > 1e-6 or xb - xa < 0.2:
            continue
        n = max(1, round((xb - xa) / 0.12))
        for i in range(n):
            x = xa + (xb - xa) * (i + 0.5) / n
            box(PL, x - 0.031, x + 0.031, z - 0.465, z - 0.35, da, da + 0.135)
        if xb - xa > 0.4:
            lontana(PL, rett(xa, xb, z - 0.46, z - 0.35), 0, da + 0.11, False)


# ---- portale -----------------------------------------------------------------------------------------------------------------
def fregio_verticale(c, z0, z1, d):
    """candelabra sullo stipite: girali alternati con fiori e foglie, fitti."""
    n = round((z1 - z0) / 0.37)
    h = (z1 - z0) / n
    for k in range(n):
        z, s = z0 + h * (k + 0.5), 1 if k % 2 else -1
        nastro(ST, [(c + s * (0.145 * math.cos(t) - 0.02), z + 0.52 * h * math.sin(t)) for t in (math.pi * j / 7 - math.pi / 2 for j in range(8))], [0.03, 0.045, 0.05, 0.05, 0.05, 0.05, 0.045, 0.03], d - 0.01, d + 0.045)
        for j in range(5):                                 # fiore
            t = 2 * math.pi * j / 5 + k
            ball(ST, c - s * 0.045 + 0.050 * math.cos(t), z + 0.050 * math.sin(t), d + 0.005, 0.034, 5)
        ball(ST, c - s * 0.045, z, d + 0.02, 0.028, 5)
        for x, w, q, l in ((-0.145, 0.10, 1, 0.12), (-0.15, -0.08, -1, 0.10), (0.08, 0.17, 1, 0.09)):      # foglie
            nastro(ST, [(c + s * x, z + w - q * l * 0.5), (c + s * (x + 0.03), z + w), (c + s * (x + 0.075), z + w + q * l * 0.5)], [0.015, 0.05, 0.015], d - 0.01, d + 0.035)


def portale(D):
    d = B
    box(PL, -1.95, 1.95, ZG - 0.3, 1.05, d - 0.3, d + 0.62)
    box(PL, -1.74, 1.74, 1.045, 1.22, d - 1.2, d + 0.30)
    for s in (-1, 1):
        box(PL, *X(s, 1.24, 1.76), 1.2, 5.9, d - 0.62, d + 0.20)
        box(PL, *X(s, 1.21, 1.80), 1.2, 1.44, d - 0.4, d + 0.25)
        for a, b in ((1.24, 1.30), (1.70, 1.76)):
            box(PL, *X(s, a, b), 1.44, 5.62, d, d + 0.235)
        fregio_verticale(s * 1.50, 1.52, 5.55, d + 0.20)
        # capitello a fogliame coi riccioli
        box(PL, *X(s, 1.19, 1.81), 5.62, 5.69, d - 0.1, d + 0.26)
        for q in (-1, 1):
            chiocciola(ST, s * 1.50 + q * 0.20, 5.96, 0.135, d + 0.20, d + 0.31, -q, 1.5, 0.30)
        for x, z, r in ((-0.13, 5.76, 0.075), (0.0, 5.80, 0.095), (0.13, 5.76, 0.075), (0.0, 6.0, 0.07)):
            ball(ST, s * 1.50 + x, z, d + 0.22, r, 7)
        box(PL, *X(s, 1.17, 1.83), 6.10, 6.18, d - 0.1, d + 0.30)
        # orecchie a volute sul fianco degli stipiti
        for z0, r, q in ((4.35, 0.13, 1), (5.10, 0.10, -1)):
            chiocciola(ST, s * 1.86, z0, r, d - 0.02, d + 0.14, s * q, 1.5, 0.30)
        nastro(ST, [(s * 1.80, 4.45), (s * 1.92, 4.62), (s * 1.94, 4.85), (s * 1.82, 5.02)], 0.06, d - 0.02, d + 0.12)
        # dado del fregio con la rosetta
        box(PL, *X(s, 1.24, 1.76), 6.17, 6.66, d - 0.1, d + 0.25)
        for k in range(6):
            ball(ST, s * 1.50 + 0.10 * math.cos(math.pi * k / 3), 6.42 + 0.10 * math.sin(math.pi * k / 3), d + 0.25, 0.062, 6)
        ball(ST, s * 1.50, 6.42, d + 0.27, 0.055, 6)
    box(PL, -1.24, 1.24, 5.87, 6.66, d - 0.62, d + 0.15)
    box(PL, -1.24, 1.24, 5.87, 5.98, d - 0.62, d + 0.19)
    # cartiglio e testina alata al centro
    ov = [(0.36 * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), 6.22 + 0.165 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))]
    prisma(ST, ov, d + 0.14, d + 0.18)
    anello(ST, scala_foro(ov, -0.055), scala_foro(ov, 0.03), [(0, d + 0.17), (0.2, d + 0.215), (0.8, d + 0.215), (1, d + 0.17), (1, d + 0.14)])
    for s in (-1, 1):
        chiocciola(ST, s * 0.43, 6.33, 0.10, d + 0.14, d + 0.24, s, 1.4, 0.32)
        chiocciola(ST, s * 0.43, 6.12, 0.085, d + 0.14, d + 0.23, -s, 1.3, 0.32)
        nastro(ST, [(s * 0.40, 6.02), (s * 0.24, 6.045), (s * 0.08, 6.01)], [0.03, 0.05, 0.02], d + 0.14, d + 0.21)
        for k in range(3):                                 # ali
            nastro(ST, [(s * 0.07, 6.50 - 0.02 * k), (s * (0.20 - 0.02 * k), 6.56 - 0.045 * k), (s * (0.33 - 0.045 * k), 6.55 - 0.07 * k)], [0.05, 0.055, 0.02], d + 0.13, d + 0.19 + 0.012 * k)
    posa(ST, D["testina"], 0.0, 6.40, d + 0.18, 1.0)
    lontana(ST, [(-0.45, 6.05), (0.45, 6.05), (0.45, 6.40), (0.15, 6.60), (-0.15, 6.60), (-0.45, 6.40)], d, d + 0.20)
    r = 0.10
    pl = [(-1.76, d - 0.05), (-1.76, d + 0.15 + r), (-1.24, d + 0.15 + r), (-1.24, d + 0.15), (1.24, d + 0.15), (1.24, d + 0.15 + r), (1.76, d + 0.15 + r), (1.76, d - 0.05)]
    corsa(PL, pl, [(0.0, 6.62), (0.04, 6.65), (0.06, 6.70), (0.06, 6.78)], -0.2)
    corsa(PL, pl, [(0.10, 6.775), (0.12, 6.80), (0.19, 6.83), (0.19, 6.90), (0.22, 6.93), (0.24, 6.98), (0.24, 7.01), (-0.2, 7.05)], -0.2)
    n = 44
    for i in range(n):
        box(ST, -1.72 + 3.44 * (i + 0.5) / n - 0.021, -1.72 + 3.44 * (i + 0.5) / n + 0.021, 6.70, 6.775, d + 0.1, d + (0.33 if abs(3.44 * (i + 0.5) / n - 1.72) > 1.24 else 0.23))
    # l'Assunta sulla nuvola, i putti, i vasi di frutta
    posa(ST, D["nuvola"], 0.0, 7.04, d + 0.20, 1.0)
    statua(D["assunta"], 0.0, 7.45, d + 0.20, 0.88)
    lontana(ST, [(-0.45, 7.04), (0.45, 7.04), (0.38, 7.46), (-0.38, 7.46)], d, d + 0.40)
    for s in (-1, 1):
        posa(ST, D["putto"], s * 0.72, 7.04, d + 0.22, 0.95, -s)
        lontana(ST, [(s * 0.72 - 0.13, 7.04), (s * 0.72 + 0.13, 7.04), (s * 0.72 + 0.20, 7.60), (s * 0.72 + 0.06, 7.95), (s * 0.72 - 0.06, 7.95), (s * 0.72 - 0.20, 7.60)], d, d + 0.28)
        x = s * 1.62
        box(PL, x - 0.22, x + 0.22, 7.03, 7.09, d - 0.05, d + 0.42)
        box(PL, x - 0.185, x + 0.185, 7.08, 7.36, d - 0.05, d + 0.38)
        box(PL, x - 0.22, x + 0.22, 7.355, 7.42, d - 0.05, d + 0.42)
        for a, b, e, f in ((-0.14, 0.14, 7.12, 7.145), (-0.14, 0.14, 7.30, 7.325), (-0.14, -0.115, 7.12, 7.325), (0.115, 0.14, 7.12, 7.325), (-0.07, 0.07, 7.20, 7.245)):
            box(ST, x + a, x + b, e, f, d + 0.36, d + 0.40)
        posa(ST, D["frutta"], x, 7.42, d + 0.18, 0.88)
        lontana(ST, [(x - 0.10, 7.42), (x + 0.10, 7.42), (x + 0.26, 7.80), (x + 0.12, 8.36), (x - 0.12, 8.36), (x - 0.26, 7.80)], d, d + 0.34)
    porta(d - 0.42)


def porta(d):
    """portone di legno scuro a due battenti, quattro riquadri per parte."""
    box(BU, -1.26, 1.26, 1.1, 5.9, d - 0.3, d - 0.08)
    for s in (-1, 1):
        box(LE, *X(s, 0.012, 1.25), 1.2, 5.88, d - 0.1, d)
        for z0, z1 in ((1.36, 2.12), (2.30, 3.36), (3.54, 4.60), (4.78, 5.72)):
            a, b = X(s, 0.16, 1.10)
            anello(LE, rett(a + 0.10, b - 0.10, z0 + 0.10, z1 - 0.10), rett(a, b, z0, z1), [(0, d - 0.02), (0, d + 0.015), (0.5, d + 0.045), (1, d + 0.045), (1, d - 0.02)])
            box(LE, a + 0.20, b - 0.20, z0 + 0.20, z1 - 0.20, d - 0.02, d + 0.028)
    box(LE, -0.035, 0.035, 1.2, 5.88, d - 0.02, d + 0.05)
    ball(BZ, 0.13, 3.0, d + 0.06, 0.045, 6)


# ---- secondo ordine ----------------------------------------------------------------------------------------------------------
def capitello(x0, x1, z):
    """ionico, largo quanto la lesena, le volute appena fuori."""
    anta(x0, x1, [(0.0, z), (0.03, z + 0.02), (0.03, z + 0.06), (0.0, z + 0.08)])
    box(MO, x0 - 0.03, x1 + 0.03, z + 0.20, z + 0.40, B, P + 0.10)
    anta(x0 - 0.05, x1 + 0.05, [(0.08, z + 0.395), (0.12, z + 0.42), (0.12, z + 0.47), (0.0, z + 0.48)])
    for q, x in ((-1, x0), (1, x1)):
        voluta(ST, x + q * 0.03, z + 0.23, P + 0.16, 0.145, -q, 0.30)
    for k in range(4):
        x = x0 + (x1 - x0) * (k + 0.5) / 4
        ball(ST, x, z + 0.24, P + 0.09, 0.060, 6)
    lontana(ST, rett(x0 - 0.16, x1 + 0.16, z + 0.06, z + 0.38), B, P + 0.14)


CURVA2 = [(5.52, 13.45), (5.55, 12.85), (5.70, 12.25), (5.98, 11.75), (6.38, 11.36), (6.95, 11.08)]


def secondo_ordine(D):
    fin = ribassato(0.0, 0.63, 10.62, 13.02, 13.26)
    fori = [(fin, None)]
    for c, m in ((-3.42, "tommaso"), (3.42, "domenico")):
        fori.append((nicchia(c, 0.42, 11.50, 12.58, 0.15, D[m], 11.50, 0.83, m != "tommaso"), None))
        cornicetta(c, 0.62, 13.62, 13.94)
        solido(PF, rett(c - 0.60, c + 0.60, 11.47, 13.38), [(scala_foro(fori[-1][0], 0.12), None)], B - 0.1, B + 0.022)
    solido(PF, rett(-XB, XB, Z1 - 0.1, Z2 - 0.15), fori, B - 0.25, B)
    for s in (-1, 1):
        box(PF, *X(s, 0.63, XB), Z1 - 0.1, Z2 - 0.15, FF, B - 0.60)
        box(PF, *X(s, XB - 0.3, XB), Z1 - 0.1, Z2 - 0.15, FF, B - 0.20)
        for x0, x1 in LES2:
            a, b = X(s, x0, x1)
            lesena(PF, a, b, Z1, 14.9)
            lesena(PF, a - 0.10, b + 0.10, Z1, 10.36, P + 0.08)
            anta(a, b, [(0.10, 10.355), (0.10, 10.40), (0.05, 10.47), (0.0, 10.56)])
            capitello(a, b, 14.0)
    box(PF, -0.7, 0.7, Z1 - 0.1, 10.62, FF, B - 0.60)
    box(PF, -0.7, 0.7, 13.26, Z2 - 0.15, FF, B - 0.60)
    # finestra: riquadro sporgente, mostra con le orecchie, frontoncino curvo
    solido(PF, rett(-1.55, 1.55, 10.18, 13.86), [(scala_foro(fin, 0.05), None)], B - 0.1, B + 0.04)
    base = piano(B)
    mostra(MO, fin, 0.24, -0.55, 0.09)
    for s in (-1, 1):
        box(MO, *X(s, 0.80, 1.06), 13.06, 13.72, 0.0, 0.085)
    box(MO, -1.06, 1.06, 13.48, 13.72, 0.0, 0.080)
    box(MO, -0.98, 0.98, 10.24, 10.40, 0.0, 0.10)
    corsa(MO, [(-1.06, 0.0), (-1.06, 0.08), (1.06, 0.08), (1.06, 0.0)], [(0.02, 13.70), (0.05, 13.74), (0.05, 13.80), (0.16, 13.88), (0.18, 13.95), (0.0, 13.98)], -0.08)
    frontone = [(1.26 * math.sin(t) / math.sin(0.8), 13.97 + 0.46 * (math.cos(t) - math.cos(0.8)) / (1 - math.cos(0.8))) for t in (-0.8 + 1.6 * k / 14 for k in range(15))]
    prisma(PF, [(-1.15, 13.95)] + frontone[1:-1] + [(1.15, 13.95)], -0.05, 0.08)
    sagoma(MO, frontone, [(-0.02, 0.10), (0.04, 0.20), (0.11, 0.26), (0.13, 0.26)], dietro=-0.05)
    kit.frame[:] = base
    d = B - 0.62
    prisma(VE, scala_foro(fin, 0.05), d - 0.05, d + 0.06)
    for x in (-0.42, -0.21, 0.0, 0.21, 0.42):
        box(FE, x - 0.011, x + 0.011, 10.62, 13.12 + 0.10 * (1 - abs(x) / 0.42), d, d + 0.09)
    for k in range(12):
        box(FE, -0.63, 0.63, 10.80 + 0.2 * k - 0.010, 10.80 + 0.2 * k + 0.010, d, d + 0.085)
    pl = risalti(LES2)
    corsa(PF, pl, [(0.0, 14.45), (0.02, 14.47), (0.02, 14.58), (0.045, 14.59), (0.045, 14.68)], -0.2)
    corsa(MO, pl, [(0.05, 14.675), (0.09, 14.71), (0.09, 14.75), (0.0, 14.77)], -0.2)
    cornicione(pl, Z2, 0.44, -0.55, 0.26)
    # muri concavi ai lati, con la copertina, e guglie in fondo
    for s in (-1, 1):
        filo = curva(CURVA2, 4)
        pts = [(5.0, Z2 - 0.5), (5.52, Z2 - 0.5)] + filo + [(6.95, 11.0), (7.82, 11.0), (7.82, Z1 - 0.2), (5.0, Z1 - 0.2)]
        solido(PF, [(s * x, z) for x, z in pts][::-s], [], -0.62, 0.02)
        nastro(SC, [(s * x, z) for x, z in filo], 0.07, -0.66, 0.07)
        corsa(PF, [(s * x, d_) for x, d_ in ((5.35, 0.02), (7.82, 0.02), (7.82, -0.62))][::s], [(0.0, ZA), (0.06, ZA), (0.06, 10.08), (0.0, 10.14)], -0.1)
        guglia(s * 7.36)
        kit.disc(BU, s * 4.22, 13.55, 0.15, P - 0.05, P + 0.34, 10)                                 # i fari tondi


def guglia(x):
    d, h = -0.30, 0.36
    box(PF, x - 0.46, x + 0.46, 10.9, 11.12, d - 0.40, d + 0.40)
    corsa(SC, [(x - 0.46, d - 0.40), (x - 0.46, d + 0.40), (x + 0.46, d + 0.40), (x + 0.46, d - 0.40)], [(0.0, 11.08), (0.05, 11.12), (0.05, 11.17), (-0.15, 11.19)], -0.3)
    box(PF, x - h, x + h, 11.15, 11.98, d - h, d + h)
    box(SC, x - h - 0.06, x + h + 0.06, 11.97, 12.04, d - h - 0.06, d + h + 0.06)
    a, b = 0.27, 0.075
    v = [kit.P(x + q * r, z, d + e * r) for z, r in ((12.03, a), (13.58, b)) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(PF, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    ball(MO, x, 13.76, d, 0.205, 12)


# ---- terzo ordine ------------------------------------------------------------------------------------------------------------
CURVA3 = [(2.80, 18.02), (2.95, 17.74), (3.24, 17.42), (3.62, 17.14), (4.02, 16.97), (4.35, 16.93)]
CIMA = [(-3.02, 19.76), (-1.86, 19.76), (-1.60, 19.80), (-1.30, 19.91), (-0.95, 20.04), (-0.50, 20.15), (0.0, 20.19), (0.50, 20.15), (0.95, 20.04), (1.30, 19.91), (1.60, 19.80), (1.86, 19.76), (3.02, 19.76)]


def terzo_ordine(D):
    d0, d1 = -0.75, 0.10                                   # spessore del fastigio, muro in mezzo
    oc = lambda a, b: [(s * (a - b * 0.95) + b * 0.95 * math.cos(t), 17.08 + b * math.sin(t)) for s, t0 in ((1, -math.pi / 2), (-1, math.pi / 2)) for t in (t0 + math.pi * k / 9 for k in range(10))]
    solido(PF, [(-2.82, Z2 - 0.2), (2.82, Z2 - 0.2), (2.82, 19.3), (1.8, 19.5), (0.9, 19.75), (0.0, 19.9), (-0.9, 19.75), (-1.8, 19.5), (-2.82, 19.3)], [(oc(0.80, 0.42), None)], d0, d1)
    anello(MO, oc(0.79, 0.41), oc(1.04, 0.63), [(0, d1 - 0.3), (0, d1 - 0.10), (0.45, d1 + 0.05), (0.5, d1 + 0.09), (0.9, d1 + 0.09), (1, d1 + 0.05), (1, d1 - 0.05)])
    # lesene ai lati e fascia ad arco, lisce, appena in fuori
    archetto = [(-1.96, 18.86), (-1.48, 18.86)] + [(1.48 * math.sin(t) / math.sin(0.9), 18.86 + 0.40 * (math.cos(t) - math.cos(0.9)) / (1 - math.cos(0.9))) for t in (-0.9 + 1.8 * k / 12 for k in range(1, 12))] + [(1.48, 18.86), (1.96, 18.86)]
    for s in (-1, 1):
        box(PF, *X(s, 1.96, 2.58), Z2 - 0.05, 19.4, d1 - 0.1, d1 + 0.10)
        box(PF, *X(s, 1.90, 2.64), Z2 - 0.05, 16.12, d1 - 0.1, d1 + 0.14)
    prisma(PF, archetto + [(1.96, 19.45), (0.95, 19.72), (0.0, 19.86), (-0.95, 19.72), (-1.96, 19.45)], d1 - 0.1, d1 + 0.094)
    box(SC, -0.42, 0.42, 17.90, 17.97, d1 - 0.1, d1 + 0.09)
    # cornice mossa in cima, con i fianchi
    sagoma(MO, [(x * 0.955, z) for x, z in CIMA], [(-0.62, d1 + 0.10), (-0.57, d1 + 0.15), (-0.40, d1 + 0.17), (-0.36, d1 + 0.22), (-0.28, d1 + 0.22)], dietro=d0 - 0.015)
    sagoma(MO, CIMA, [(-0.285, d1 + 0.27), (-0.24, d1 + 0.32), (-0.12, d1 + 0.35)], dietro=d0 - 0.04)
    sagoma(SC, [(x * 1.013, z) for x, z in CIMA], [(-0.125, d1 + 0.36), (-0.08, d1 + 0.40), (0.0, d1 + 0.40)], dietro=d0 - 0.08)
    for s in (-1, 1):
        filo = curva(CURVA3, 4)
        pts = filo + [(4.35, Z2 - 0.2), (2.6, Z2 - 0.2), (2.6, 18.02)]
        solido(PF, [(s * x, z) for x, z in pts][::-s], [], d0 + 0.10, d1 - 0.06)
        nastro(SC, [(s * x, z) for x, z in filo], 0.06, d0 + 0.07, d1 - 0.01)
        # voluta sul suo zoccolo, col vaso fiammeggiante
        x = s * 4.66
        box(PF, x - 0.31, x + 0.31, Z2 - 0.1, 16.45, d0 + 0.10, d1 + 0.02)
        tornito(PF, x, 16.62, [(0.0, d0 + 0.08), (0.47, d0 + 0.08), (0.47, d1), (0.45, d1 + 0.03), (0.0, d1 + 0.03)], 20)
        chiocciola(ST, x, 16.62, 0.455, d1 + 0.0, d1 + 0.09, s, 2.2, 0.20)
        nastro(ST, [(x + s * 0.26, 16.30), (x + s * 0.40, 16.28), (x + s * 0.50, 16.36)], [0.10, 0.09, 0.04], d0 + 0.2, d1 + 0.05)
        dm = (d0 + d1) / 2 + 0.1
        for w, z0, z1 in ((0.32, 17.0, 17.09), (0.27, 17.08, 17.20), (0.31, 17.19, 17.27)):
            box(MO, x - w, x + w, z0, z1, dm - w * 0.9, dm + w * 0.9)
        posa(ST, D["fiaccola"], x, 17.26, dm, 1.34)
        lontana(ST, [(x - 0.12, 17.26), (x + 0.12, 17.26), (x + 0.35, 17.84), (x + 0.22, 18.40), (x, 18.68), (x - 0.22, 18.40), (x - 0.35, 17.84)], dm - 0.12, dm + 0.12)
        fastigio(s * 2.36, 19.75, 0.52, 0.52)
        posa(ST, D["pigna"], s * 2.36, 20.25, dm, 1.38)
        lontana(ST, [(s * 2.36 - 0.12, 20.20), (s * 2.36 + 0.12, 20.20), (s * 2.36 + 0.18, 20.50), (s * 2.36, 20.94), (s * 2.36 - 0.18, 20.50)], dm - 0.08, dm + 0.08)
    fastigio(0.0, 20.15, 0.64, 0.82)
    croce()


def fastigio(x, z, w, h):
    """zoccoletto coi due riccioli che si guardano: regge pinnacoli e croce."""
    d = -0.27
    prisma(PF, [(x - w * 0.78, z), (x + w * 0.78, z), (x + w * 0.92, z + 0.45 * h), (x + w * 0.62, z + 0.72 * h), (x + 0.24 * w, z + h), (x - 0.24 * w, z + h), (x - w * 0.62, z + 0.72 * h), (x - w * 0.92, z + 0.45 * h)], d - 0.22, d + 0.24)
    for s in (-1, 1):
        r = min(0.36 * w, 0.42 * h)
        kit.disc(ST, x + s * 0.60 * w, z + 0.56 * h, r, d - 0.24, d + 0.26, 12)
        chiocciola(ST, x + s * 0.60 * w, z + 0.56 * h, r * 1.02, d + 0.25, d + 0.33, -s, 1.8, 0.26)
        nastro(ST, [(x + s * 0.90 * w, z + 0.40 * h), (x + s * 1.02 * w, z + 0.72 * h), (x + s * 0.98 * w, z + 0.98 * h)], [0.09, 0.08, 0.03], d - 0.2, d + 0.28)
        nastro(ST, [(x + s * 0.16 * w, z + 0.10 * h), (x + s * 0.20 * w, z + 0.55 * h), (x + s * 0.34 * w, z + 1.02 * h)], [0.07, 0.09, 0.05], d - 0.2, d + 0.30)


def croce():
    """croce di ferro a traforo, con le punte a lancia."""
    d, zc, r = -0.27, 22.52, 0.020
    q = 0.065
    giro = [(q, 20.95), (q, zc - q), (0.46, zc - q), (0.52, zc - 0.14), (0.67, zc), (0.52, zc + 0.14), (0.46, zc + q), (q, zc + q), (q, 22.90), (0.13, 22.96), (0.0, 23.15)]
    for s in (-1, 1):
        for a, b in zip(giro, giro[1:]):
            tube(FE, (s * a[0], a[1], d), (s * b[0], b[1], d), r, seg=5)
    tube(FE, (0.0, 20.90, d), (0.0, 22.92, d), 0.012, seg=4)
    tube(FE, (-0.5, zc, d), (0.5, zc, d), 0.012, seg=4)
    lontana(FE, rett(-0.06, 0.06, 20.9, 23.1), d - 0.02, d + 0.02)
    lontana(FE, rett(-0.62, 0.62, zc - 0.06, zc + 0.06), d - 0.02, d + 0.021)


# ---- gradinata ---------------------------------------------------------------------------------------------------------------
def gradinata(sol):
    """mezzo ottagono di quattro gradini."""
    p = lambda k: [(-(5.95 - 0.36 * k), 0.02), (-(5.95 - 0.36 * k), 2.80 - 0.18 * k), (-(2.50 - 0.16 * k), 5.0 - 0.37 * k), (2.50 - 0.16 * k, 5.0 - 0.37 * k), (5.95 - 0.36 * k, 2.80 - 0.18 * k), (5.95 - 0.36 * k, 0.02)]
    sol(True)
    for k in range(4):
        z = ZG * (k + 1) / 4
        lastra(GA, p(k), FONDO, z - 0.05)
    sol(False)
    for k in range(4):                                     # la pedata sporge di 2 cm
        z = ZG * (k + 1) / 4
        lastra(GA, scultura.scosta(p(k), 0.02), z - 0.055, z)
    # corrimano di ferro a destra
    q = [(4.30, 1.72, B + 0.20), (4.75, 1.66, 0.36), (5.60, 1.02, 0.36), (5.95, 0.95, 0.36)]
    for a, b in zip(q, q[1:]):
        tube(FE, a, b, 0.022, seg=6)
    for x, z in ((4.75, 1.66), (5.60, 1.02)):
        tube(FE, (x, z, 0.36), (x, z - 0.05, 0.0), 0.014, seg=5)


# ---- corpo della chiesa --------------------------------------------------------------------------------------------------------
def finestra(c, r, z0, zs, zv, d, grata=True):
    """vano ad arco ribassato con la mostra liscia e il vetro (nel piano di lavoro del muro)."""
    f = ribassato(c, r, z0, zs, zv, 8)
    mostra(MO, f, 0.16, d, 0.05)
    prisma(VE, scala_foro(f, 0.04), d - 0.05, d + 0.03)
    for x in (c - r / 3, c + r / 3) if grata else ():
        box(FE, x - 0.012, x + 0.012, z0, zs, d, d + 0.06)
    for k in range(1, int((zs - z0) / 0.5) + 1) if grata else ():
        box(FE, c - r, c + r, z0 + 0.5 * k - 0.012, z0 + 0.5 * k + 0.012, d, d + 0.055)
    return f


def navatella(s):
    """fianco della navata laterale: lesene lisce, zoccolo, cimasa; a destra anche la porticina con la scaletta."""
    a0, a1 = -FF, -T0
    base = lato(s, XL, 0.0)
    r = lambda x0, x1, z0, z1: rett(*X(s, x0, x1), z0, z1)
    tagli = [(2.05, 6.75), (7.35, 12.05)] + ([(12.65, 16.25)] if s > 0 else [(12.65, 18.35)])
    fori = [(r(a, b, 2.30, 7.95), -0.09) for a, b in tagli]
    if s > 0:
        fori.append((r(16.95, 18.25, 0.9, 4.30), -0.55))
    solido(PN, r(a0, a1 + 0.05, FONDO, ZA - 0.12), fori, -0.70, 0.0)
    pl = [(x, 0.0) for x in X(s, a0 - 0.01, a1)]
    if s > 0:
        # la porticina: vano di pietra, legno, gradini con il muretto verso strada
        a, b = 16.95, 18.25
        for x0, x1 in ((a - 0.20, a + 0.01), (b - 0.01, b + 0.20)):
            box(MO, x0, x1, 0.9, 4.50, -0.1, 0.06)
        box(MO, a - 0.20, b + 0.20, 4.29, 4.50, -0.1, 0.06)
        box(MO, a - 0.28, b + 0.28, 4.50, 4.62, -0.1, 0.16)
        box(LE, a - 0.05, b + 0.05, 0.85, 4.35, -0.56, -0.36)
        for q in (0, 1):
            m = a + 0.65 * q
            for z0, z1 in ((1.05, 2.0), (2.15, 3.1), (3.25, 4.15)):
                box(LE, m + 0.12, m + 0.53, z0, z1, -0.4, -0.33)
        box(FE, a + 0.64, a + 0.66, 0.9, 4.3, -0.4, -0.35)
        for k in range(5):
            box(GA, 14.75 + 0.36 * k, a1 - 0.05, FONDO, 0.18 * (k + 1), 0.02, 1.30)
        prisma(PN, [(14.55, FONDO), (a1 - 0.04, FONDO), (a1 - 0.04, 1.75), (16.55, 1.75), (14.55, 0.85)], 1.30, 1.55)
        prisma(SC, [(14.50, 0.84), (16.55, 1.74), (a1 - 0.04, 1.74), (a1 - 0.04, 1.84), (16.52, 1.84), (14.50, 0.94)], 1.25, 1.60)
        zoc = [X(s, a0 - 0.01, 14.6), (a1 - 0.03, a1)]
    else:
        zoc = [X(s, a0 - 0.01, a1)]
    for x0, x1 in zoc:
        corsa(SB, [(x0, 0.0), (x1, 0.0)], [(0.06, FONDO), (0.06, 2.06), (0.10, 2.10), (0.10, 2.17), (0.0, 2.24)], -0.2)
    corsa(MO, pl, [(0.0, 8.35), (0.04, 8.38), (0.04, 8.48), (0.0, 8.52)], -0.1)
    corsa(SC, pl, [(0.0, ZA - 0.14), (0.08, ZA - 0.10), (0.10, ZA - 0.05), (0.10, ZA - 0.01), (-0.35, ZA)], -0.35)
    kit.frame[:] = base
    box(TT, *X(s, NAV - 0.1, XL - 0.3), 8.6, 8.92, T0 - 0.1, FF + 0.1)
    box(PF, *X(s, NAV - 0.1, W), 8.8, ZA - 0.13, FF - 0.02, FF + 0.1)


def navata():
    for s in (-1, 1):
        base = lato(s, NAV, 0.0)
        a0, a1 = -FF, -T0
        fori = []
        for k in range(4):
            c = 3.35 + 4.42 * k
            f = finestra(s * c, 0.48, 11.75, 13.75, 13.98, -0.45)
            fori += [(f, None)]
        solido(PN, rett(*X(s, a0 - 0.1, a1 + 0.05), 8.7, ZN - 0.10), fori, -0.45, 0.0)
        box(BU, *X(s, a0, a1), 9.0, ZN - 1.2, -1.2, -0.62)
        for k in range(5):
            p = 1.14 + 4.42 * k
            box(PN, *X(s, max(a0, p - 0.30), min(a1, p + 0.30)), 8.8, ZN - 0.65, -0.1, 0.10)
        box(PN, *X(s, a0, a1), ZN - 0.66, ZN - 0.10, -0.1, 0.10)
        corsa(SC, [(x, 0.10) for x in X(s, a0, a1)], [(0.0, ZN - 0.11), (0.05, ZN - 0.09), (0.05, ZN - 0.02), (-0.45, ZN)], -0.45)
        kit.frame[:] = base
    box(TT, -NAV + 0.35, NAV - 0.35, 15.0, 15.42, T0 - 0.1, FF + 0.05)
    box(PF, -NAV, NAV, 15.2, ZN - 0.05, FF - 0.35, FF + 0.45)


def bracci():
    """transetto: finestra rettangolare sul davanti, finestrone sul fianco dentro uno specchio, cornice e parapetto arretrato."""
    for s, xe in ((-1, -TA), (1, TB)):
        base = piano(T0)
        c = s * 7.9
        f = rett(c - 0.62, c + 0.62, 11.7, 13.5)
        mostra(MO, f, 0.18, -0.4, 0.05)
        solido(PN, rett(*X(s, NAV - 0.1, xe), FONDO, 15.0), [(f, None)], -0.55, 0.0)
        box(VE, c - 0.7, c + 0.7, 11.6, 13.6, -0.52, -0.40)
        box(FE, c - 0.012, c + 0.012, 11.7, 13.5, -0.41, -0.36)
        box(FE, c - 0.62, c + 0.62, 12.58, 12.604, -0.41, -0.365)
        kit.frame[:] = base
        base = lato(s, xe, 0.0)
        a, b = -T0, -T1
        m = (a + b) / 2
        g = finestra(s * m, 0.55, 10.9, 13.4, 13.66, -0.45)
        solido(PN, rett(*X(s, a, b), FONDO, 15.0), [(g, None)], -0.55, -0.06)
        for x0, x1 in ((a, a + 0.95), (b - 0.95, b)):      # cantonali
            box(PN, *X(s, x0, x1), FONDO, 15.0, -0.1, 0.0)
        box(PN, *X(s, a + 0.9, b - 0.9), FONDO, 2.3, -0.1, 0.0)
        box(PN, *X(s, a + 0.9, b - 0.9), 8.7, 9.5, -0.1, 0.0)
        box(PN, *X(s, a + 0.9, b - 0.9), 14.3, 15.0, -0.1, 0.0)
        x = [(q, 0.0) for q in X(s, a - 0.012, b + 0.012)]
        corsa(SC, x, [(0.0, 9.44), (0.06, 9.48), (0.06, 9.56), (-0.1, 9.60)], -0.12)
        corsa(SB, x, [(0.06, FONDO), (0.06, 2.06), (0.10, 2.10), (0.10, 2.17), (0.0, 2.24)], -0.2)
        kit.frame[:] = base
        q = [(NAV + 0.10, T0), (xe, T0), (xe, T1), (4.0 if s > 0 else 8.5, T1)]
        q = [(s * x_, d) for x_, d in q][::-s]
        corsa(MO, q, [(0.0, 14.92), (0.05, 14.98), (0.05, 15.08), (0.16, 15.18), (0.20, 15.22), (0.20, 15.30)], -0.3)
        corsa(SC, q, [(0.20, 15.295), (0.25, 15.34), (0.27, 15.44), (0.27, 15.50), (-0.45, 15.60)], -0.45)
        x0, x1 = X(s, NAV - 0.1, xe - 0.40)                # parapetto arretrato
        for u, v, w, z in ((x0, x1, T0 - 0.65, T0 - 0.30), (x0, x1, T1 + 0.30, T1 + 0.65), (*X(s, xe - 0.75, xe - 0.40), T1 + 0.31, T0 - 0.31)):
            box(PN, u, v, 15.4, ZN - 0.08, w, z)
        for u, v, w, z in ((x0, x1, T0 - 0.70, T0 - 0.25), (x0, x1, T1 + 0.25, T1 + 0.70), (*X(s, xe - 0.80, xe - 0.35), T1 + 0.26, T0 - 0.26)):
            box(SC, u, v, ZN - 0.09, ZN + (0.0 if w < T0 - 1 and z > T1 + 1 else 0.012), w, z)
    box(PN, TA + 0.5, TB - 0.5, FONDO, 15.0, T1, T1 + 0.5)
    box(PN, TA + 0.02, TA + 0.6, FONDO, 15.0, T1, T1 + 0.4)
    box(PN, TB - 0.6, TB - 0.02, FONDO, 15.0, T1, T1 + 0.4)
    box(TT, TA + 0.5, TB - 0.5, 15.0, 15.41, T1 + 0.4, T0 - 0.4)


def dietro():
    """coro e corpi bassi: solo pianta e altezze sono misurate."""
    x0, x1, dc = -3.15, 4.40, -35.40
    box(PN, x0, x1, FONDO, ZN - 0.10, dc, T1 + 0.05)
    corsa(SC, [(x1, T1 + 0.3), (x1, dc), (x0, dc), (x0, DT - HT)], [(0.0, ZN - 0.5), (0.06, ZN - 0.46), (0.06, ZN - 0.38), (0.0, ZN - 0.36)], -0.05)
    corsa(SC, [(x1, T1 + 0.3), (x1, dc), (x0, dc), (x0, DT - HT)], [(0.0, ZN - 0.12), (0.05, ZN - 0.09), (0.05, ZN - 0.02), (-0.4, ZN)], -0.4)
    box(TT, x0 + 0.3, x1 - 0.3, ZN - 0.3, ZN - 0.09, dc + 0.3, T1 + 0.3)
    base = lato(1, x1, 0.0)
    g = finestra(31.4, 0.5, 11.2, 13.4, 13.62, -0.02, False)
    kit.frame[:] = base
    # corpo a destra, con la finestra nello specchio
    zr = 7.45
    box(PN, 4.3, 13.55, FONDO, zr - 0.32, -39.70, T1 + 0.05)
    box(TT, -8.2, -3.0, FONDO, 5.868, -35.2, -32.5)            # cortiletto dietro il campanile, coperto
    base = lato(1, 13.55, 0.0)
    for a, b in ((27.2, 28.1), (32.9, 33.7), (38.8, 39.7)):
        box(PN, a, b, FONDO, zr - 0.1, -0.1, 0.07)
    for c in (30.5, 36.25):
        f = rett(c - 0.5, c + 0.5, 3.4, 5.3)
        anello(MO, f, scala_foro(f, 0.16), [(0, -0.05), (0, 0.06), (1, 0.06), (1, -0.05)])
        box(VE, c - 0.55, c + 0.55, 3.35, 5.35, -0.1, 0.02)
        box(FE, c - 0.012, c + 0.012, 3.4, 5.3, 0.0, 0.035)
        box(FE, c - 0.5, c + 0.5, 4.34, 4.364, 0.0, 0.034)
    corsa(SB, [(27.15, 0.0), (39.715, 0.0)], [(0.09, FONDO), (0.09, 2.06), (0.12, 2.10), (0.12, 2.17), (0.0, 2.24)], -0.2)
    kit.frame[:] = base
    corsa(SC, [(13.55, T1), (13.55, -39.70), (4.3, -39.70)], [(0.0, zr - 0.40), (0.07, zr - 0.14), (0.14, zr - 0.09), (0.14, zr - 0.02), (-0.35, zr)], -0.35)
    box(TT, 4.3, 13.3, zr - 0.5, zr - 0.30, -39.4, T1)
    # sagrestia a sinistra, corpo basso in fondo
    zs = 8.30
    s1 = [(TA + 0.3, -19.95), (-15.80, -19.95), (-19.40, -31.60), (-9.35, -35.40), (-8.0, -35.40), (-8.0, T1 + 0.3), (TA + 0.3, T1 + 0.3)]
    s2 = [(-9.35, -35.0), (-9.85, -37.90), (5.90, -43.70), (7.45, -39.50), (7.45, -35.0)]
    for pl, z, a, b in ((s1, zs, 0, 5), (s2, 6.2, 0, 4)):
        lastra(PN, pl[::-1], FONDO, z - 0.35)
        giro = pl[a:b][::-1]
        corsa(PN, giro, [(0.0, FONDO), (0.0, z - 0.10)], -0.3)
        corsa(SC, giro, [(0.0, z - 0.14), (0.08, z - 0.09), (0.08, z - 0.02), (-0.35, z)], -0.35)
        lastra(TT, scultura.allarga(pl[::-1], -0.25), z - 0.5, z - 0.33)
        corsa(SB, giro, [(0.05, FONDO), (0.05, 1.0), (0.0, 1.05)], -0.1)
    for (p, q), ts in (((s1[1], s1[2]), (0.28, 0.72)), ((s1[2], s1[3]), (0.3, 0.7))):
        w, base = scultura.su_faccia(q, p)
        for t in ts:
            c = -w + 2 * w * t
            box(MO, c - 0.62, c + 0.62, 3.0, 5.2, -0.05, 0.05)
            box(VE, c - 0.45, c + 0.45, 3.2, 5.0, -0.05, 0.07)
            box(FE, c - 0.02, c + 0.02, 3.2, 5.0, 0.0, 0.085)
        kit.frame[:] = base


# ---- campanile ---------------------------------------------------------------------------------------------------------------
def quadro(h):
    """pianta quadrata del campanile, tutto il giro."""
    return [(XT, DT - h), (XT - h, DT - h), (XT - h, DT + h), (XT + h, DT + h), (XT + h, DT - h), (XT, DT - h)]


def ottagono(a):
    """ottagono con le facce a distanza a dal centro, una faccia verso chi guarda; antiorario visto dall'alto nel piano (x, -d)."""
    r = a / math.cos(math.pi / 8)
    return [(XT + r * math.sin(t), DT + r * math.cos(t)) for t in (math.pi / 8 + math.pi / 4 * k for k in range(8))]


def campanile():
    h1, h2, zm, zb = HT, 2.64, 23.75, 30.55
    box(PT, XT - h1, XT + h1, FONDO, zm - 0.2, DT - h1, DT + h1)
    corsa(MO, quadro(h1), [(0.0, 22.35), (0.05, 22.40), (0.05, 22.50), (0.0, 22.54)], -0.1)
    corsa(MO, quadro(h1), [(0.0, 23.02), (0.06, 23.08), (0.10, 23.18), (0.24, 23.34), (0.32, 23.40), (0.32, 23.50)], -0.4)
    corsa(SC, quadro(h1), [(0.32, 23.495), (0.38, 23.55), (0.40, 23.62), (0.40, 23.68), (-0.4, zm + 0.05)], -0.4)
    for fr, l in quattro(XT, DT, h1, h1):                  # finestrine sopra il tetto del transetto
        base, kit.frame[:] = kit.frame[:], fr
        f = ribassato(0.0, 0.42, 18.6, 19.9, 20.1, 6)
        mostra(MO, f, 0.16, -0.03, 0.05)
        prisma(BU, scala_foro(f, 0.03), -0.05, 0.02)
        kit.frame[:] = base
    # cella: un arco per lato dentro uno specchio
    box(BU, XT - h2 + 0.75, XT + h2 - 0.75, zm, 29.6, DT - h2 + 0.75, DT + h2 - 0.75)
    for i, (fr, l) in enumerate(quattro(XT, DT, h2, h2)):
        base, kit.frame[:] = kit.frame[:], fr
        w = h2 if i % 2 == 0 else h2 - 0.5
        foro = contorno_arco(0.0, 0.68, 24.9, 26.95, 12)
        solido(PT, rett(-w, w, zm, 29.55), [(foro, None)], -0.5, -0.07)
        for s in (-1, 1):
            box(PT, *X(s, h2 - 0.72, h2 - (0.0 if i % 2 == 0 else 0.07)), zm, 29.55, -0.3, 0.0)
        box(PT, -h2 + 0.7, h2 - 0.7, 28.85, 29.55, -0.3, 0.0)
        box(PT, -h2 + 0.7, h2 - 0.7, zm, 24.3, -0.3, 0.0)
        prima = piano(-0.07)
        mostra(MO, foro, 0.18, -0.4, 0.06)
        kit.frame[:] = prima
        for k in range(5):
            box(FE, -0.68 + 0.34 * k - 0.012, -0.68 + 0.34 * k + 0.012, 24.9, 27.5, -0.42, -0.39)
        box(FE, -0.68, 0.68, 25.85, 25.88, -0.43, -0.38)
        for s in (-1, 1):                                  # catene di ferro
            box(FE, *X(s, 0.95, 1.40), 28.24, 28.32, -0.08, 0.05)
        kit.frame[:] = base
    corsa(MO, quadro(h2), [(0.0, 29.32), (0.04, 29.36), (0.04, 29.46), (0.01, 29.49), (0.05, 29.80), (0.14, 30.05), (0.26, 30.22), (0.30, 30.26), (0.30, 30.34)], -0.5)
    corsa(SC, quadro(h2), [(0.30, 30.335), (0.35, 30.38), (0.38, 30.46), (0.38, 30.52), (-0.5, zb + 0.02)], -0.5)
    lastra(TT, [(XT - 2.4, DT - 2.4), (XT + 2.4, DT - 2.4), (XT + 2.4, DT + 2.4), (XT - 2.4, DT + 2.4)][::-1], 30.2, zb)
    balaustrata(zb, 2.86)
    lanterna(zb)


def balaustrata(z, h):
    zt = z + 0.88
    for fr, l in quattro(XT, DT, h, h):
        base, kit.frame[:] = kit.frame[:], fr
        i = 0.004 if abs(fr[2] - base[2]) > 1e-6 else 0.0     # i lati opposti si incrociano agli angoli: 4 mm di scarto
        box(MO, -h + i, h - i, z, z + 0.12 - i, -0.26, 0.0 - i)
        box(MO, -h + i, h - i, zt - 0.14, zt - 0.05 - i, -0.26, 0.02 - i)
        box(SC, -h - 0.03 + i, h + 0.03 - i, zt - 0.055, zt - i, -0.30, 0.05 - i)
        box(PT, h - 0.34, h - 0.006, z + 0.1, zt - 0.1, -0.33, -0.006)
        n = 9
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.535
            lathe(BL, x, -0.13, z + 0.10, [(0.0, 0.115), (0.06, 0.115), (0.09, 0.075), (0.22, 0.145), (0.36, 0.07), (0.48, 0.115), (0.55, 0.075), (0.60, 0.115), (0.66, 0.115)], seg=7)
            lontana(BL, rett(x - 0.07, x + 0.07, z + 0.1, zt - 0.12), -0.16, -0.10)
        kit.frame[:] = base


def lanterna(z0):
    """tamburo ottagono con otto archi aperti e cupolina di maioliche."""
    a, zc = 2.16, 34.60
    faccia = a * math.tan(math.pi / 8)
    o = ottagono(a)
    for k in range(8):
        w, base = scultura.su_faccia(o[k], o[(k + 1) % 8])
        foro = contorno_arco(0.0, 0.43, z0 + 0.55, 33.25, 10)
        for mat, d0, d1, e in ((PT, -0.30, 0.0, 0.0), (IN, -0.48, -0.30, 0.18)):
            f = w - e * 0.41
            solido(mat, rett(-f, f, z0 - 0.1, zc), [(foro, None)], d0, d1)
        prima = kit.frame[:]
        anello(MO, scala_foro(foro, -0.008), scala_foro(foro, 0.13), [(0, -0.12), (0, 0.03), (1, 0.03), (1, -0.05)])
        for s in (-1, 1):                                  # lesenine agli spigoli, col capitello a mensola
            box(PT, *X(s, w - 0.24, w + 0.02), z0, 33.97, -0.1, 0.07)
            box(MO, *X(s, w - 0.28, w + 0.05), 33.95, 34.03, -0.1, 0.12)
            box(MO, *X(s, w - 0.25, w + 0.05), 34.02, 34.27, -0.1, 0.10)
            box(MO, *X(s, w - 0.30, w + 0.06), 34.26, 34.34, -0.1, 0.16)
        kit.frame[:] = base
    giro = [((o[-1][0] + o[0][0]) / 2, (o[-1][1] + o[0][1]) / 2)] + o + [((o[-1][0] + o[0][0]) / 2, (o[-1][1] + o[0][1]) / 2)]
    corsa(PT, giro, [(0.0, zc - 0.2), (0.0, zc + 0.05)], -0.4)
    corsa(MO, giro, [(0.0, zc), (0.05, zc + 0.03), (0.07, zc + 0.20), (0.18, zc + 0.36), (0.22, zc + 0.40), (0.22, zc + 0.48)], -0.4)
    corsa(SC, giro, [(0.22, zc + 0.475), (0.27, zc + 0.52), (0.28, zc + 0.62), (-0.4, zc + 0.72)], -0.4)
    lastra(IN, ottagono(a - 0.2)[::-1], zc - 0.12, zc + 0.3)
    # campana appesa a una trave
    box(LE, XT - 1.9, XT + 1.9, 33.0, 33.18, DT - 0.09, DT + 0.09)
    lathe(BZ, XT, DT, 31.75, [(0.0, 0.56), (0.05, 0.58), (0.16, 0.50), (0.38, 0.39), (0.75, 0.33), (0.98, 0.28), (1.08, 0.16), (1.12, 0.05)], seg=16)
    tube(FE, (XT, 32.8, DT), (XT, 33.05, DT), 0.05, seg=5)
    cupola(zc + 0.62)


CUPOLA = curva([(2.06, 0.0), (2.02, 0.46), (1.86, 0.96), (1.54, 1.52), (1.09, 2.02), (0.57, 2.40), (0.16, 2.58)], 4)


def cupola(z0):
    """otto spicchi verdi; sopra, zig zag di maioliche bianche: strisce sottili in rilievo che seguono la curva."""
    k8, m = math.cos(math.pi / 8), len(CUPOLA)
    lung = [0.0]
    for p, q in zip(CUPOLA, CUPOLA[1:]):
        lung.append(lung[-1] + math.dist(p, q))
    tot = lung[-1]

    def punto(k, u, v, e):
        """spicchio k, u da -1 a 1 lungo la faccia, v da 0 a 1 salendo, e = spessore."""
        s = v * tot
        i = max(0, min(m - 2, next((i for i in range(m - 1) if lung[i + 1] >= s - 1e-9), m - 2)))
        t = (s - lung[i]) / (lung[i + 1] - lung[i])
        (ra, za), (rb, zb) = CUPOLA[i], CUPOLA[i + 1]
        r, z = ra + (rb - ra) * t, za + (zb - za) * t
        nr, nz = (zb - za), (ra - rb)
        n = math.hypot(nr, nz)
        r, z = r + e * nr / n, z + e * nz / n
        c = math.pi / 4 * k
        x, y = r * math.tan(math.pi / 8) * u, r
        return kit.P(XT + y * math.sin(c) + x * math.cos(c), z0 + z, DT + y * math.cos(c) - x * math.sin(c))

    v = []
    for r, z in CUPOLA:
        v += [kit.P(XT + r / k8 * math.sin(t), z0 + z, DT + r / k8 * math.cos(t)) for t in (math.pi / 8 + math.pi / 4 * j for j in range(8))]
    f = [[i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j] for i in range(m - 1) for j in range(8)]
    kit.add(MV, v, f + [list(range(8))[::-1], list(range((m - 1) * 8, m * 8))])
    # strisce: v(u) = base + pendenza * |u|, la punta in basso
    for k in range(8):
        for s in (-1, 1):
            for b in (-0.13, 0.07, 0.27, 0.47, 0.67):
                n, giro = 4, []
                for i in range(n + 1):
                    u = i / n * 0.93
                    v0, v1 = b + 0.27 * u, b + 0.27 * u + 0.075
                    v0, v1 = max(0.012, min(0.985, v0)), max(0.012, min(0.985, v1))
                    giro.append([punto(k, s * u, v0, -0.02), punto(k, s * u, v1, -0.02), punto(k, s * u, v1, 0.022), punto(k, s * u, v0, 0.022)])
                vv = [p for g in giro for p in g]
                ff = [[4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4] for i in range(n) for j in range(4)] + [[0, 1, 2, 3], [4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n]]
                kit.add(MB, *scultura._salda(vv, ff))
        c = math.pi / 4 * k + math.pi / 8                  # costoloni
        q = [(XT + r / k8 * math.sin(c), z0 + z, DT + r / k8 * math.cos(c)) for r, z in CUPOLA[::4]]
        for p, w in zip(q, q[1:]):
            tube(MB, p, w, 0.040, seg=5)
    lathe(SC, XT, DT, z0 + 2.52, [(0.0, 0.24), (0.08, 0.22), (0.14, 0.12), (0.26, 0.14), (0.34, 0.04)], seg=8)
    zt = z0 + 2.75
    tube(FE, (XT, zt, DT), (XT, zt + 1.15, DT), 0.028, seg=5)
    tube(FE, (XT - 0.36, zt + 0.78, DT), (XT + 0.36, zt + 0.78, DT), 0.026, seg=5)
    for x, z in ((-0.36, zt + 0.78), (0.36, zt + 0.78), (0.0, zt + 1.15)):
        ball(FE, XT + x, z, DT, 0.05, 6)
    lontana(FE, rett(XT - 0.03, XT + 0.03, zt, zt + 1.15), DT - 0.02, DT + 0.02)
    lontana(FE, rett(XT - 0.36, XT + 0.36, zt + 0.75, zt + 0.81), DT - 0.02, DT + 0.021)


# ---- collisioni ----------------------------------------------------------------------------------------------------------------
def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def masse():
    def f():
        box(PF, -W, W, FONDO, ZA, FF, 0.0)
        box(PF, -XB, XB, FONDO, Z2, FF, B)
        for s in (-1, 1):
            for x0, x1 in LES1:
                box(PF, *X(s, x0, x1), FONDO, Z1, 0.0, P)
            box(PN, *X(s, NAV, XL), FONDO, ZA, T0, FF)
        box(PF, -2.8, 2.8, Z2, 19.9, -0.75, 0.1)
        box(PN, -NAV, NAV, FONDO, ZN, T0, FF)
        box(PN, TA, TB, FONDO, ZN, T1, T0)
        box(PN, -3.15, 4.40, FONDO, ZN, -35.4, T1)
        box(PN, -8.2, -3.0, FONDO, 5.87, -35.2, -32.5)
        box(PN, 4.3, 13.55, FONDO, 7.45, -39.7, T1)
        lastra(PN, [(TA + 0.3, -19.95), (-15.80, -19.95), (-19.40, -31.60), (-9.35, -35.40), (-8.0, -35.40), (-8.0, T1), (TA + 0.3, T1)][::-1], FONDO, 8.3)
        lastra(PN, [(-9.35, -35.0), (-9.85, -37.90), (5.90, -43.70), (7.45, -39.50), (7.45, -35.0)][::-1], FONDO, 6.2)
        box(PT, XT - HT, XT + HT, FONDO, 30.6, DT - HT, DT + HT)
        lastra(PT, ottagono(2.16)[::-1], 30.5, 35.2)
        box(PL, -1.95, 1.95, ZG - 0.3, 1.05, 0.0, B + 0.62)
        box(PL, -1.24, 1.24, 1.0, 1.22, 0.0, B + 0.30)
        for s in (-1, 1):
            box(PL, *X(s, 1.24, 1.76), 1.0, 7.0, 0.0, B + 0.20)
        base = lato(1, XL, 0.0)
        wedge(GA, 14.75, 16.55, [(0.0, FONDO), (1.30, FONDO), (1.30, 0.18), (0.0, 0.18)])
        prisma(GA, [(14.60, FONDO), (18.98, FONDO), (18.98, 0.90), (16.20, 0.90), (14.60, 0.05)], 0.0, 1.30)
        prisma(PN, [(14.55, FONDO), (19.0, FONDO), (19.0, 1.84), (16.55, 1.84), (14.55, 0.94)], 1.30, 1.55)
        kit.frame[:] = base
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    for s in (-1, 1):
        ala(s)
        navatella(s)
    primo_ordine(D)
    portale(D)
    secondo_ordine(D)
    terzo_ordine(D)
    gradinata(sol)
    navata()
    bracci()
    dietro()
    campanile()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join((PF, PN, PT, SB, TT, VE, BU, IN, SC, GA, LE, MV))
    ob["lod1_via"] = ",".join((ST, FE, BL, GH, BZ))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("salice_cm_", 1713, {
        PF: ("conci", 256, 7, 3, 0.035, 1.06, 0.025), PN: ("conci", 256, 7, 3, 0.03, 1.08, 0.03), PT: ("conci", 256, 7, 3, 0.03, 1.08, 0.03), SB: ("conci", 256, 7, 3, 0.035, 1.10, 0.03),
        MO: rumore(0.06), SC: rumore(0.15, 0.02), PL: rumore(0.05, 0.0), ST: rumore(0.06, 0.004), IN: rumore(0.04, 0.0), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), LE: rumore(0.10, 0.0),
        VE: rumore(0.10, 0.0), FE: rumore(0.05, 0.0), BZ: rumore(0.10, 0.0), GA: rumore(0.045, 0.004), BL: rumore(0.08, 0.0), BU: rumore(0.05, 0.0), MB: rumore(0.05, 0.0), MV: rumore(0.18, 0.01)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
