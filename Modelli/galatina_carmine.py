"""
Chiesa del Carmine a Galatina (facciata del 1724): due ordini di lesene coi capitelli scolpiti, l'attico con le volute, le guglie e il
frontone spezzato, il portale con la Madonna in cima; davanti il sagrato con la ringhiera, la croce di ferro e le palme.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatina_carmine.blend --python Modelli/galatina_carmine.py [-- bozza]
    blender -b Modelli/galatina_carmine.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto con la macchina ricostruita, pianta di OpenStreetMap, Carta Tecnica, ortofoto di più anni
(Tools/sorgenti/galatina_carmine/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso la piazza (0 = filo del muro fra le lesene),
z = 0 sul pavimento del sagrato, che sta 60 cm sopra il terreno del gioco in quel punto. L'origine del modello è 5 m dietro la facciata.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import galatina_carmine_figure as figure  # noqa: E402
import lecce_angelo as lan  # noqa: E402
import lecce_carmine as lca  # noqa: E402
import lecce_grazia as lgr  # noqa: E402
import lecce_santirene as lsi  # noqa: E402
import statue  # noqa: E402
from casarano_casaranello import nuvole, salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla, conchiglia, curvo, dente, fila, fogliolina, giro, lungo, scaglia, tra  # noqa: E402
from lecce_grazia import aperto  # noqa: E402
from nardo_teatro import lontana as _lontana, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, lastra, nastro, posa, scolpisci, solido, volto  # noqa: E402

ID = "galatina_carmine"
N, FILE = "gca_", "galatina_ca_"
GIU = -0.604                                               # dalla quota del sagrato (z = 0) a quella del modello (terreno.json)
kit.P = lambda x, z, d: _P(x, z - GIU, d)
LAT = (-1, 1)

MW, MU, MA, LE, CO, CF, SC, SF, SO, OC, SP, ZO, UM, PO, PI, LG, VT, FE, FI, IN, IC, PL, TG, BU, PB, CE, TE, BG, CR, LA, CI, GL, TR, VS, LT, PV, SA, CA, AT = (N + n for n in (
    "muro_caldo", "muro", "muro_alto", "lesene", "cornici", "cornici_fini", "scolpito", "scolpito_fine", "solchi", "ocra", "muschio", "zoccolo", "umido", "porta", "porta_intagli", "infisso", "vetro", "ferro", "ferro_croce",
    "intonaco", "intonaco_scuro", "pluviali", "tegole", "buio", "pavimento", "cemento", "terra", "bugnato", "cordolo", "lapide", "vaso_crema", "globo", "tronco", "foglie", "lettere", "palo_verde", "scolpito_alto", "cornici_alte", "muro_attico"))
kit.COLORS.update({
    MW: (0.82, 0.73, 0.60), MU: (0.835, 0.79, 0.72), MA: (0.775, 0.745, 0.685), LE: (0.82, 0.775, 0.705), CO: (0.775, 0.715, 0.615), CF: (0.78, 0.72, 0.62), SC: (0.755, 0.69, 0.585), SF: (0.785, 0.72, 0.61), SA: (0.685, 0.63, 0.545), CA: (0.695, 0.65, 0.57), AT: (0.665, 0.645, 0.595), SO: (0.56, 0.49, 0.385),
    OC: (0.79, 0.655, 0.465), SP: (0.445, 0.425, 0.30), ZO: (0.80, 0.72, 0.59), UM: (0.60, 0.565, 0.41), PO: (0.085, 0.072, 0.066), PI: (0.115, 0.098, 0.088), LG: (0.26, 0.16, 0.13), VT: (0.36, 0.42, 0.46), FE: (0.16, 0.165, 0.17), FI: (0.27, 0.215, 0.19),
    IN: (0.76, 0.70, 0.605), IC: (0.655, 0.60, 0.525), PL: (0.23, 0.195, 0.175), TG: (0.69, 0.60, 0.50), BU: (0.05, 0.045, 0.04), PB: (0.86, 0.835, 0.78), CE: (0.62, 0.60, 0.555), TE: (0.40, 0.33, 0.215), BG: (0.60, 0.555, 0.475), CR: (0.70, 0.66, 0.58),
    LA: (0.88, 0.875, 0.85), CI: (0.83, 0.735, 0.565), GL: (0.89, 0.72, 0.42), TR: (0.32, 0.25, 0.18), VS: (0.20, 0.33, 0.13), LT: (0.17, 0.16, 0.16), PV: (0.17, 0.32, 0.26)})
kit.TILE.update({SA: 1.4, CA: 2.0, AT: 4.0, MW: 4.0, MU: 4.0, MA: 4.0, LE: 4.0, CO: 2.0, CF: 2.0, SC: 1.4, SF: 1.4, SO: 1.4, OC: 2.0, SP: 2.0, ZO: 2.4, UM: 2.0, PO: 1.0, PI: 1.0, LG: 1.0, VT: 1.0, FE: 1.0, FI: 1.0, IN: 6.0, IC: 4.0, PL: 1.0, TG: 3.0, BU: 1.0,
                 PB: 1.6, CE: 4.0, TE: 3.0, BG: 2.0, CR: 2.0, LA: 1.0, CI: 1.0, GL: 1.0, TR: 1.0, VS: 1.0, LT: 1.0, PV: 1.0})
A, B = (-16.0, -5.0), (16.0, -5.0)
_add = kit.add
IN_ALTO = ((18.90, {MA: AT, LE: AT, MU: AT, CO: CA, CF: CA, SC: SA, SF: SA}), (11.60, {LE: MA, CO: CA, CF: CA, SC: SA, SF: SA}), (11.02, {CO: CA, CF: CA}))


def aggiungi(mat, verts, faces):
    """la pietra in alto è più grigia e più scura: il materiale cambia secondo la quota del pezzo."""
    if N in mat and verts:
        z = min(v[2] for v in verts) + GIU
        for quota, cambi in IN_ALTO:
            if z > quota:
                mat = cambi.get(mat, mat)
                break
    _add(mat, verts, faces)


kit.add = aggiungi


def lontana(mat, pts, d0, d1, fianchi=True):
    """sagoma per la versione da lontano, con lo stesso cambio di colore in alto."""
    z = min(p[1] for p in pts)
    _lontana(next((cambi.get(mat, mat) for quota, cambi in IN_ALTO if z > quota), mat), pts, d0, d1, fianchi)


def da_lontano(punti, x, z, d0, d1):
    """sagoma di una figura vista da lontano: punti attorno alla sua origine."""
    lontana(SC, [(x + a, z + b) for a, b in punti], d0, d1)
for m_ in (lca, lgr, lsi, lan):                            # gli attrezzi delle altre chiese disegnano coi materiali di questa
    for k_, v_ in dict(MU=MU, LE=LE, LI=LE, SO=SO, CO=CO, CF=CF, SC=SC, SF=SF, OM=SO, ZO=ZO, NI=OC, SP=SP, PA=LE, FILE=FILE).items():
        setattr(m_, k_, v_)
lsi.FI, lsi.SO, lsi.SA = SF, SO, SO

# ---- quote e piante -----------------------------------------------------------------------------------------------------------------
OP = 0.224                                                 # asse del portale: 22 cm a destra di quello della facciata
VANO, ZV = 1.19, 4.46                                      # porta: mezza luce e architrave
NB = (OP - 3.60, OP + 3.50)                                # assi delle nicchie basse
NA = (-3.62, 3.65)                                         # assi delle edicole alte
W2 = -0.04                                                 # filo del muro alto
M1 = [(5.45, 0.0), (5.45, 0.06), (6.0, 0.06), (6.0, 0.13), (6.85, 0.13), (6.85, 0.06), (7.2, 0.06), (7.2, -1.45)]
M2 = [(5.58, W2), (5.58, 0.04), (6.04, 0.04), (6.04, 0.12), (6.85, 0.12), (6.85, 0.04), (7.2, 0.04), (7.2, -1.15)]
M3 = [(2.60, -0.12), (2.60, -0.05), (2.95, -0.05), (2.95, 0.0), (3.75, 0.0), (3.75, -0.05), (4.10, -0.05), (4.10, -0.95)]
FX = -7.42                                                 # filo del fianco basso; quello alto della navata sta a -6,40
NX = 6.40
FONDO = -34.0
RNG = np.random.default_rng(1724)


def due(m):
    return [(-x, d) for x, d in m[::-1] if x > 1e-6] + [p for p in m if p[0] > 1e-6]


def lato(m, s):
    return m if s > 0 else [(-x, d) for x, d in m[::-1]]


def spec(s, pts):
    return [(s * x, z) for x, z in pts]


def arcata(c, z0, zi, r, n=16, rz=None):
    """contorno di un vano ad arco: base a z0, imposta a zi, raggio r."""
    return [(c + r, z0)] + [(c + r * math.cos(math.pi * k / n), zi + (rz or r) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(c - r, z0)]


def spalle(c, z0, z1, w, zi, r, n=16):
    """vano dritto fino a z1 e poi, più stretto, ad arco."""
    return [(c + w, z0), (c + w, z1)] + [(c + r * math.cos(math.pi * k / n), zi + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(c - w, z1), (c - w, z0)]


# ---- muri della facciata ------------------------------------------------------------------------------------------------------------
def muri():
    a, b = OP - VANO, OP + VANO
    # sotto i due metri la pietra è più gialla: due materiali che continuano gli stessi corsi
    for x0, x1 in ((-5.50, a), (b, 5.50)):
        box(MW, x0, x1, -1.0, 2.02, -1.40, 0.0)
    fori = [(spalle(c, 2.20, 4.09, 0.47, 4.10, 0.375), -0.40) for c in NB]
    solido(MU, [(-5.50, 2.02), (a, 2.02), (a, ZV), (b, ZV), (b, 2.02), (5.50, 2.02), (5.50, 9.05), (-5.50, 9.05)], fori, -1.40, 0.0)
    box(CR, a - 0.02, b + 0.02, -0.4, 0.11, -1.2, 0.02)    # soglia grigia
    box(CO, -7.15, 7.15, 9.0, 10.95, -1.40, 0.0)
    fin = spalle(0.015, 13.10, 15.62, 0.84, 15.63, 0.735, 18)
    solido(MA, rett(-5.62, 5.62, 10.9, 18.6), [(fin, -0.45)] + [(arcata(c, 13.02, 14.74, 0.50, 14), -0.44) for c in NA], -1.10, W2)
    for s in LAT:
        for x0, x1, d in ((5.45, 7.2, 0.06), (6.0, 6.85, 0.13)):
            box(MW, *tra(s, x0, x1), -1.0, 2.02, -1.45, d)
            box(LE, *tra(s, x0, x1), 2.02, 9.05, -1.45, d)
        for x0, x1, d in ((5.58, 7.2, 0.04), (6.04, 6.85, 0.12)):
            box(LE, *tra(s, x0, x1), 10.9, 18.6, -1.15, d)
        # zoccolo e basi delle lesene
        z = [(OP - 1.70 if s < 0 else OP + 1.70, -0.3)]
        pl = [(s * z[0][0], 0.0)] + M1
        corsa(ZO, lato(pl, s), [(0.065, -1.0), (0.065, 0.78), (0.050, 0.83), (0.0, 0.86)], -0.4)
        corsa(LE, lato(M1, s), [(0.066, 0.80), (0.072, 0.86), (0.072, 0.90), (0.050, 0.925), (0.030, 0.94), (0.050, 0.965), (0.050, 0.995), (0.0, 1.03)], -0.4)
        # parapetto sopra la prima cornice: lo zoccolo dell'ordine alto, coi blocchi sotto le lesene
        corsa(LE, lato(M2, s), [(0.06, 10.9), (0.06, 11.84), (0.075, 11.86), (0.075, 11.94), (0.055, 11.97), (0.035, 12.01), (0.055, 12.05), (0.055, 12.09), (0.0, 12.14)], -0.4)
        corsa(SP, lato(M2, s), [(0.076, 11.90), (0.080, 11.945), (0.058, 11.972)], -0.2)
    corsa(SP, [(-5.6, W2), (5.6, W2)], [(0.02, 11.70), (0.05, 11.74), (0.05, 11.86), (0.0, 11.90)], -0.2)
    corsa(CO, [(-5.6, W2), (5.6, W2)], [(0.045, 10.9), (0.045, 11.71)], -0.2)


def umido():
    """verde d'umido: a destra in basso, sopra lo zoccolo del portale, e sul parapetto, dal piede in su e a colature dalla cima."""
    for x0, x1, z0, h0, h1, d, v_ in ((OP + 1.74, 5.42, 0.0, 0.22, 0.58, 0.068, 1), (-5.42, OP - 1.74, 0.0, 0.05, 0.20, 0.068, 1), (-5.55, 5.55, 10.98, 0.06, 0.30, W2 + 0.048, 1), (-5.55, 5.55, 11.712, 0.04, 0.34, W2 + 0.049, -1)):
        n = round((x1 - x0) / 0.11)
        xs = np.linspace(x0, x1, n + 1)
        nodi = np.arange(x0 - 1, x1 + 2, 0.45)
        h = np.interp(xs, nodi, RNG.uniform(h0, h1, len(nodi))) + RNG.uniform(-0.05, 0.05, n + 1)
        v = [kit.P(x, z0, d) for x in xs] + [kit.P(x, z0 + v_ * max(q, 0.02), d) for x, q in zip(xs, h)]
        kit.add(UM, v, [[i, i + 1, n + 2 + i, n + 1 + i][::v_] for i in range(n)])


def fascia(pl, pr, dentro, z0, z1, sp, passo, muschio, dietro):
    """cornicione: profilo pr, ombra dietro ai dentelli, dentelli, e la cimasa scura di muschio."""
    corsa(CO, pl, pr, dietro)
    corsa(SO, pl, [(dentro + 0.004, z0), (dentro + 0.004, z1)], -0.05)
    fila(pl, dentro, passo, dente(CF, z0, z1, sp, 0.60), 0.10)
    corsa(SP, pl, muschio, dietro)


def trabeazioni():
    pl = due(M1)
    fascia(pl, [(0.0, 8.85), (0.022, 8.87), (0.022, 9.02), (0.038, 9.03), (0.038, 9.21), (0.055, 9.22), (0.055, 9.36), (0.085, 9.40), (0.105, 9.45), (0.105, 9.50), (0.0, 9.54), (0.0, 10.08), (0.030, 10.10), (0.040, 10.14), (0.090, 10.20), (0.100, 10.24),
                (0.100, 10.42), (0.200, 10.43), (0.215, 10.47), (0.285, 10.52), (0.300, 10.545), (0.600, 10.55), (0.600, 10.70), (0.630, 10.71), (0.645, 10.76), (0.715, 10.83), (0.735, 10.85), (0.735, 10.875)],
           0.10, 10.25, 10.415, 0.092, 0.195, [(0.732, 10.86), (0.748, 10.875), (0.745, 10.915), (0.30, 10.97)], -1.4)
    pl = due(M2)
    fascia(pl, [(0.0, 17.12), (0.018, 17.13), (0.018, 17.28), (0.034, 17.29), (0.034, 17.46), (0.050, 17.47), (0.050, 17.58), (0.080, 17.63), (0.095, 17.67), (0.095, 17.71), (0.0, 17.75), (0.0, 18.05), (0.030, 18.07), (0.070, 18.16), (0.080, 18.20),
                (0.080, 18.40), (0.160, 18.41), (0.175, 18.45), (0.215, 18.50), (0.225, 18.52), (0.395, 18.525), (0.395, 18.67), (0.415, 18.68), (0.425, 18.74), (0.470, 18.87), (0.485, 18.90), (0.485, 18.93)],
           0.08, 18.22, 18.385, 0.075, 0.175, [(0.482, 18.91), (0.497, 18.93), (0.494, 18.975), (0.12, 19.02)], -1.1)
    for z0, z1, d in ((10.25, 10.41, 0.17), (18.22, 18.38, 0.12)):
        lontana(CO, rett(-7.2, 7.2, z0, z1), -0.1, d)


def attico():
    a = 4.10
    box(MA, -2.62, 2.62, 18.9, 24.1, -0.95, -0.12)
    for s in LAT:
        box(LE, *tra(s, 2.60, a), 18.9, 24.1, -0.95, -0.05)
        box(LE, *tra(s, 2.95, 3.75), 18.9, 24.1, -0.95, 0.0)
        corsa(LE, lato(M3, s), [(0.055, 18.9), (0.055, 19.42), (0.030, 19.46), (0.030, 19.50), (0.0, 19.53)], -0.3)
    pl = due(M3)
    fascia(pl, [(0.0, 23.20), (0.020, 23.22), (0.040, 23.29), (0.050, 23.31), (0.050, 23.45), (0.105, 23.46), (0.115, 23.49), (0.150, 23.53), (0.160, 23.55), (0.250, 23.555), (0.250, 23.70), (0.265, 23.71), (0.275, 23.78), (0.310, 23.92), (0.322, 23.95), (0.322, 24.0)],
           0.05, 23.32, 23.435, 0.048, 0.115, [(0.318, 23.97), (0.335, 23.99), (0.332, 24.045), (0.0, 24.09)], -0.95)
    # il frontone spezzato: due spicchi col lato di dentro incavato e la cornice lungo lo spiovente
    for s in LAT:
        dentro = curvo([(1.80, 24.02), (1.98, 24.45), (2.10, 25.05), (2.19, 25.98)], 4)
        p = spec(s, [(4.02, 24.02)] + dentro[::-1])
        prisma(MA, p if s < 0 else p[::-1], -0.75, -0.06)
        su = [(s * 4.05, 24.05), (s * 2.20, 26.02)]
        giu = [(s * 3.62, 24.05), (s * 2.155, 25.60)]
        if s > 0:
            su, giu = su[::-1], giu[::-1]
        aperto(CO, giu, su, [(0.0, -0.70), (0.0, 0.0), (0.18, 0.035), (0.22, 0.055), (0.50, 0.060), (0.54, 0.105), (0.78, 0.150), (0.82, 0.175), (1.0, 0.180), (1.0, -0.72)])
        aperto(SP, [(x + (u - x) * 0.96, z + (w - z) * 0.96) for (x, z), (u, w) in zip(giu, su)], [(x + (u - x) * 1.035, z + (w - z) * 1.035) for (x, z), (u, w) in zip(giu, su)], [(0.0, -0.73), (0.0, 0.183), (1.0, 0.186), (1.0, -0.73)])
    # piedistallo della croce, a campana, col dado in cima
    c = -0.02
    fianco = curvo([(0.84, 24.02), (0.66, 24.32), (0.575, 24.66), (0.555, 25.40)], 3)
    prisma(MA, [(c + x, z) for x, z in fianco] + [(c - x, z) for x, z in fianco[::-1]], -0.80, 0.02)
    pl = [(c - 0.555, -0.80), (c - 0.555, 0.02), (c + 0.555, 0.02), (c + 0.555, -0.80)]
    corsa(CO, pl, [(0.0, 25.34), (0.02, 25.36), (0.055, 25.44), (0.070, 25.46), (0.070, 25.52), (0.0, 25.54)], -0.3)
    corsa(SP, pl, [(0.066, 25.51), (0.074, 25.525), (0.0, 25.565)], -0.35)
    for s in LAT:
        chiocciola(CO, c + s * 0.42, 25.61, 0.075, -0.45, -0.02, s, 1.2, 0.36)
    box(MA, c - 0.27, c + 0.27, 25.5, 26.30, -0.62, -0.10)
    corsa(CO, [(c - 0.27, -0.62), (c - 0.27, -0.10), (c + 0.27, -0.10), (c + 0.27, -0.62)], [(0.0, 26.18), (0.03, 26.20), (0.05, 26.26), (0.05, 26.38), (0.0, 26.41)], -0.24)
    croce_cima(c, 26.41, -0.36)
    # le volute che scendono ai lati, chiuse da un ricciolo sopra e uno sotto
    for s in LAT:
        orlo = curvo([(4.27, 22.55), (4.25, 21.55), (4.27, 20.82), (4.42, 20.26), (4.76, 19.94), (5.12, 19.86), (5.42, 20.00), (5.52, 20.24)], 4)
        prisma(MA, spec(s, [(4.05, 18.95)] + [(4.05, 22.60)] + orlo + [(5.62, 20.15), (5.62, 18.95)])[::-s], -0.70, -0.13)
        nastro(CO, spec(s, orlo), 0.17, -0.74, -0.06)
        nastro(SP, spec(s, [(x + 0.055, z + 0.055) for x, z in orlo[6:-3]]), 0.05, -0.75, -0.055)
        chiocciola(CO, s * 4.33, 22.76, 0.225, -0.72, -0.02, s, 1.5, 0.30)
        chiocciola(CO, s * 5.33, 20.32, 0.205, -0.72, -0.02, -s, 1.4, 0.30)
        lontana(CO, giro(s * 4.33, 22.75, 0.2, 0.2, 8), -0.7, -0.04)
        guglia(s)


def guglia(s):
    c, w = s * 6.47, 0.64
    pl = [(c - w, -0.98), (c - w, 0.0), (c - 0.33, 0.0), (c - 0.33, 0.045), (c + 0.33, 0.045), (c + 0.33, 0.0), (c + w, 0.0), (c + w, -0.98)]
    lastra(MA, pl, 18.9, 21.00)
    corsa(CO, pl, [(0.0, 20.72), (0.02, 20.74), (0.02, 20.80), (0.05, 20.86), (0.075, 20.90), (0.075, 20.98), (0.0, 21.00)], -0.3)
    corsa(SP, pl, [(0.070, 20.96), (0.082, 20.98), (0.0, 21.04)], -0.45)
    for q in LAT:
        nastro(CO, curvo([(c + q * 0.36, 21.02), (c + q * 0.52, 21.20), (c + q * 0.68, 21.04)], 3), 0.10, -0.55, -0.15)
        chiocciola(CO, c + q * 0.44, 21.24, 0.105, -0.56, -0.13, q, 1.3, 0.34)
    d = -0.36
    for r0, r1, z0, z1, m in ((0.36, 0.33, 20.98, 21.42, CO), (0.39, 0.39, 21.38, 21.46, CO), (0.345, 0.055, 21.44, 22.98, MA)):
        v = [kit.P(c + a * r0, z0, d + b * r0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(c + a * r1, z1, d + b * r1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        kit.add(m, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    lathe(SP, c, d, 22.96, [(0.0, 0.05), (0.03, 0.075), (0.07, 0.06), (0.16, 0.145), (0.28, 0.165), (0.40, 0.14), (0.49, 0.07), (0.52, 0.01)], seg=10)


def croce_cima(c, z, d):
    """croce di ferro sul frontone, coi bracci a punta di freccia."""
    for q in LAT:
        box(FE, c + q * 0.045 - 0.012, c + q * 0.045 + 0.012, z - 0.05, z + 1.32, d - 0.015, d + 0.015)
        box(FE, c - 0.36, c + 0.36, z + 0.92 + q * 0.045 - 0.012, z + 0.92 + q * 0.045 + 0.012, d - 0.015, d + 0.015)
    for x, w, u, v in ((c, z + 1.32, 0, 1), (c - 0.36, z + 0.92, -1, 0), (c + 0.36, z + 0.92, 1, 0)):
        p = [(x + u * 0.16, w + v * 0.16), (x - v * 0.10 + 0 * u, w + u * 0.10), (x + v * 0.10, w - u * 0.10)]
        prisma(FE, p if u * 0 + 1 and (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]) > 0 else p[::-1], d - 0.012, d + 0.012)


# ---- sculture -----------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {}
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = scolpisci("gca_rosa", q, 0.045, 110, 1)
    # cespo d'acanto alto 0,24: cinque foglie lobate che si aprono, più due riccioli in basso
    q = [("c", (0, 0.0, 0.012), (0, 0.10, 0.020), 0.022, 0.026)]
    for l, a, lun in ((0, 0.0, 0.200), (-1, 0.42, 0.180), (1, 0.42, 0.180), (-1, 0.95, 0.130), (1, 0.95, 0.130)):
        sx, cz = l * math.sin(a), math.cos(a)
        for t, w in ((0.35, 0.026), (0.60, 0.031), (0.82, 0.026), (1.0, 0.017)):
            q.append(("u", (sx * lun * t, 0.03 + cz * lun * t, 0.018 + 0.010 * math.sin(t * 3.1)), (w, w, 0.017)))
    q += [("u", (l * 0.062, 0.018, 0.018), (0.024, 0.022, 0.017)) for l in LAT] + [("u", (0, 0.005, 0.022), (0.036, 0.018, 0.022))]
    r = [([(0, 0.04), (0, 0.21)], 0.0075, -0.008)] + [([(l * 0.022, 0.06), (l * 0.072, 0.185)], 0.0075, -0.008) for l in LAT] + [([(l * 0.030, 0.04), (l * 0.105, 0.10)], 0.0075, -0.007) for l in LAT]
    r += [([(l * 0.040, 0.05), (l * 0.036, 0.13), (l * 0.030, 0.19)], 0.008, -0.010) for l in LAT] + [([(l * 0.045, 0.035), (l * 0.085, 0.09), (l * 0.105, 0.135)], 0.008, -0.010) for l in LAT]
    D["cespo"] = statue.alleggerisci(lan.incidi(scolpisci("gca_cespo", q, 0.0055, 10 ** 6, 1), r, 0.006), 460)
    # foglia d'acanto dei capitelli (larga 1, alta 1, la cima si rovescia in fuori di 0,45)
    q = [("u", (0, 0.22, 0.02), (0.26, 0.30, 0.075)), ("u", (0, 0.50, 0.07), (0.32, 0.28, 0.090)), ("u", (0, 0.74, 0.16), (0.34, 0.17, 0.12)), ("c", (-0.17, 0.87, 0.30), (0.17, 0.87, 0.30), 0.095, 0.095), ("c", (-0.12, 0.79, 0.40), (0.12, 0.79, 0.40), 0.070, 0.070)]
    for l in LAT:
        q += [("u", (l * 0.24, 0.24, 0.05), (0.115, 0.125, 0.075)), ("u", (l * 0.33, 0.48, 0.10), (0.125, 0.130, 0.085)), ("u", (l * 0.33, 0.73, 0.20), (0.125, 0.125, 0.095)), ("u", (l * 0.23, 0.88, 0.32), (0.105, 0.095, 0.085))]
    r = [([(l * 0.045, 0.06), (l * 0.075, 0.40), (l * 0.10, 0.88)], 0.045, -0.040) for l in LAT] + [([(l * 0.10, a), (l * 0.24, a + 0.08), (l * 0.44, a + 0.11)], 0.045, -0.050) for l in LAT for a in (0.26, 0.50, 0.73)]
    D["acanto"] = statue.alleggerisci(lan.incidi(scolpisci("gca_acanto", q, 0.030, 10 ** 6, 1), r, 0.04), 420)
    D["acantino"] = statue.alleggerisci(D["acanto"], 200)
    D["cespino"] = statue.alleggerisci(D["cespo"], 230)
    q = [("u", (0, -0.02, 0.05), (0.075, 0.05, 0.05))] + [("u", (0.075 * k_ * math.cos(a), -0.08 - 0.07 * j, 0.05 + 0.06 * k_ * math.sin(a)), (0.046, 0.05, 0.046)) for j, (n, k_) in enumerate(((5, 1.0), (6, 1.1), (5, 0.9), (4, 0.6), (1, 0.0))) for a in (2 * math.pi * i / n + j for i in range(n))]
    D["grappolo"] = scolpisci("gca_grappolo", q, 0.0135, 420, 1)
    q = [("u", (0, 0.12, 0.03), (0.075, 0.13, 0.055)), ("c", (0, 0.20, 0.03), (0.02, 0.32, 0.04), 0.055, 0.038), ("c", (0.02, 0.33, 0.045), (0.06, 0.315, 0.05), 0.026, 0.008), ("c", (-0.06, 0.18, 0.03), (-0.13, -0.04, 0.02), 0.045, 0.022), ("c", (0.03, 0.02, 0.03), (0.05, -0.06, 0.02), 0.026, 0.020)]
    D["uccello"] = scolpisci("gca_uccello", q, 0.0115, 300, 1)
    figure.tutte(D)
    intagli(D)
    return D


def intagli(D):
    """pannelli della porta: maschera coi cartocci, candelabra stretta, rosetta, fregio basso. Zero al centro."""
    q = [("u", (0, 0.02, 0.015), (0.075, 0.095, 0.030)), ("u", (0, -0.13, 0.012), (0.095, 0.055, 0.022)), ("u", (0, 0.16, 0.012), (0.050, 0.045, 0.024))]
    for l in LAT:
        q += [("u", (l * (0.115 + 0.020 * math.cos(2.0 * k)), 0.19 - 0.075 * k, 0.010), (0.045, 0.034, 0.024)) for k in range(6)] + [("c", (l * 0.03, 0.06, 0.03), (l * 0.12, 0.15, 0.018), 0.020, 0.014), ("c", (l * 0.04, -0.06, 0.03), (l * 0.12, -0.02, 0.018), 0.018, 0.012), ("u", (l * 0.030, 0.045, 0.040), (0.014, 0.012, 0.012)), ("u", (l * 0.055, -0.20, 0.010), (0.045, 0.028, 0.018))]
    D["int_grande"] = scolpisci("gca_int_grande", q, 0.0120, 330, 1)
    q = [("u", (0.012 * math.cos(3.1 * k), 0.185 - 0.062 * k, 0.012), (0.036 + 0.008 * (k % 2), 0.032, 0.022)) for k in range(7)] + [("u", (l * 0.036, 0.15 - 0.062 * k, 0.006), (0.022, 0.018, 0.014)) for l in LAT for k in range(6)]
    D["int_stretto"] = scolpisci("gca_int_stretto", q, 0.0130, 130, 1)
    q = [("u", (0.044 * math.cos(a), 0.040 * math.sin(a), 0.008), (0.030, 0.030, 0.018)) for a in (2 * math.pi * k / 6 for k in range(6))] + [("u", (0, 0, 0.016), (0.022, 0.022, 0.018))]
    D["int_rosa"] = scolpisci("gca_int_rosa", q, 0.0120, 80, 1)
    q = [("u", (0, 0, 0.012), (0.050, 0.045, 0.026))] + [("u", (l * (0.060 + 0.036 * k), 0.012 * math.cos(2.2 * k), 0.008), (0.030, 0.032 - 0.004 * k, 0.018)) for l in LAT for k in range(4)]
    D["int_largo"] = scolpisci("gca_int_largo", q, 0.0120, 130, 1)


# ---- portale ------------------------------------------------------------------------------------------------------------------------
P0 = [(1.22, 0.10), (1.22, 0.19), (1.72, 0.19), (1.72, 0.12), (1.98, 0.12), (1.98, -0.10)]


def asse(pts):
    """dalla mezza pianta (o dalle x contate dall'asse del portale) alle x della facciata."""
    return [(OP + x, w) for x, w in pts]


def porta(D):
    d = -0.62
    box(BU, OP - VANO - 0.05, OP + VANO + 0.05, 0.0, ZV + 0.05, d - 0.35, d - 0.12)
    box(PO, OP - VANO - 0.02, OP + VANO + 0.02, 0.10, ZV + 0.02, d - 0.10, d)
    xs = [0.0, 0.315, 0.835, VANO]
    righe = [(0.15, 0.48, None), (0.50, 1.06, "int_grande"), (1.10, 1.40, "int_largo"), (1.52, 2.06, "int_grande"), (2.12, 2.40, "int_largo"), (2.48, 3.02, "int_grande"), (3.10, 3.35, "int_largo"), (3.44, 3.98, "int_grande"), (4.05, 4.36, "int_largo")]
    piccolo = {"int_grande": "int_stretto", "int_largo": "int_rosa"}
    for s in LAT:
        for x in xs[1:-1]:
            box(PO, OP + s * x - 0.022, OP + s * x + 0.022, 0.12, ZV, d - 0.02, d + 0.030)
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            a, b = sorted((OP + s * (x0 + 0.030), OP + s * (x1 - 0.030)))
            for z0, z1, cosa in righe:
                anello(PO, rett(a + 0.042, b - 0.042, z0 + 0.042, z1 - 0.042), rett(a, b, z0, z1), [(0, d - 0.02), (0, d + 0.004), (0.5, d + 0.030), (1, d + 0.036), (1, d - 0.02)])
                box(PO, a + 0.052, b - 0.052, z0 + 0.052, z1 - 0.052, d - 0.02, d + 0.014)
                if cosa:
                    posa(PI, D[cosa if i == 1 else piccolo[cosa]], (a + b) / 2, (z0 + z1) / 2, d + 0.012, 0.92, s)
    box(PO, OP - 0.030, OP + 0.030, 0.12, ZV, d - 0.02, d + 0.052)
    kit.ball(CI, OP - 0.075, 1.47, d + 0.055, 0.026, 7)
    anello(FE, giro(OP - 0.19, 1.27, 0.026, 0.026, 10), giro(OP - 0.19, 1.27, 0.036, 0.036, 10), [(0, d + 0.01), (0, d + 0.030), (1, d + 0.030), (1, d + 0.01)])
    lontana(PO, rett(OP - VANO, OP + VANO, 0.12, ZV), 0, d + 0.050, False)


def candelabra(D, x, d, s):
    """fiori, uccelli e cespi d'acanto uno sull'altro."""
    for z, k, giu in ((3.42, 0.95, 0), (2.94, 1.05, 0), (2.70, 0.95, 0), (2.52, 0.78, 1), (1.98, 0.95, 1), (1.76, 0.80, 0), (1.60, 0.72, 0), (1.27, 0.60, 0), (1.52, 0.50, 1)):
        posa(SF, D["cespino"], x, z + (0.20 * k if giu else 0), d, k, 1, giro=math.pi if giu else 0.0)
    for q in LAT:
        posa(SF, D["rosa"], x + q * 0.055, 3.76, d, 0.13)
        posa(SF, D["uccello"], x + q * 0.075, 2.16, d - 0.010, 0.78, -q)
        nastro(SF, curvo([(x + q * 0.02, 2.44), (x + q * 0.12, 2.42), (x + q * 0.14, 2.32)], 2), 0.030, d - 0.01, d + 0.030)
    posa(SF, D["rosa"], x, 3.67, d, 0.14)
    posa(SF, D["grappolo"], x, 3.50, d - 0.02, 0.52)
    for q in LAT:                                          # l'aquila ad ali aperte
        for k in range(5):
            scaglia(SF, x + q * (0.055 + 0.022 * k), 3.27 + 0.022 * k, q * 0.25, -1, 0.032, 0.13 - 0.010 * k, d, 0.024)
    posa(SF, D["uccello"], x, 3.13, d, 0.80)
    tube(SF, (x, 1.30, d + 0.004), (x, 3.55, d + 0.004), 0.010, seg=5)


def stipite(D, s):
    X = lambda a: OP + s * a
    box(LE, *tra(1, X(VANO - 0.005), X(1.28)), 0.10, 4.50, -1.35, 0.035)
    for i in range(62):                                    # filo di perle lungo il vano
        lan.perlina(X(1.235), 0.62 + 0.0625 * i, 0.036, 0.019)
    box(LE, *tra(1, X(1.27), X(1.70)), 0.0, 4.50, -0.30, 0.095)
    a, b = tra(1, X(1.28), X(1.695))
    anello(LE, rett(a + 0.045, b - 0.045, 1.20, 3.84), rett(a, b, 1.10, 3.88), [(0, 0.09), (0, 0.118), (0.4, 0.140), (1, 0.140), (1, 0.05)])
    box(LE, a, b, 0.50, 1.10, -0.1, 0.140)
    corsa(ZO, [(a - 0.035, -0.1), (a - 0.035, 0.150), (b + 0.020, 0.150), (b + 0.020, -0.1)], [(0.035, -0.5), (0.035, 0.47), (0.020, 0.51), (0.0, 0.53)], -0.1)
    m = (a + b) / 2
    candelabra(D, m, 0.094, s)
    # capitello: tre foglie ritte e il cuscino ionico a foglie sdraiate
    box(LE, a + 0.01, b - 0.01, 3.88, 4.50, -0.1, 0.130)
    corsa(CO, [(a, -0.1), (a, 0.130), (b, 0.130), (b, -0.1)], [(0.0, 3.86), (0.020, 3.875), (0.020, 3.905), (0.0, 3.92)], -0.1)
    for q in (-1, 0, 1):
        posa(SF, D["acantino"], m + q * 0.10, 3.93, 0.128, 0.12, 1, kz=0.21)
    prima = volto(m, 0.165, 0.0)
    for q in LAT:
        profilo = [(0.0, 0.052), (0.035, 0.050), (0.055, 0.066), (0.14, 0.088), (0.185, 0.080), (0.21, 0.060), (0.225, 0.070), (0.255, 0.070)]
        for (u0, r0), (u1, r1) in zip(profilo, profilo[1:]):
            tube(SF, (q * u0, 4.245, 0.0), (q * u1, 4.245, 0.0), r0, r1, 10)
        for k in range(5):
            a_ = -0.7 + 0.55 * k
            tube(SF, (q * 0.06, 4.245 + 0.072 * math.sin(a_), 0.072 * math.cos(a_)), (q * 0.19, 4.245 + 0.082 * math.sin(a_), 0.082 * math.cos(a_)), 0.013, 0.020, 4)
    kit.frame[:] = prima
    lontana(CO, rett(a - 0.02, b + 0.02, 4.17, 4.33), 0.1, 0.23)
    for z0, z1 in ((3.0, 3.8), (2.1, 2.9), (1.3, 1.95)):
        lontana(SC, rett(m - 0.12, m + 0.12, z0, z1), 0.05, 0.12, False)
    # fuori dallo stipite: testina di putto col colletto, frutta, voluta e mensolina
    box(LE, *tra(1, X(1.69), X(1.76)), 2.0, 4.50, -0.1, 0.050)
    posa(SF, D["testa"], X(1.865), 4.37, 0.060, 1.0, s)
    for q in LAT:
        nastro(SF, curvo([(X(1.865) + q * 0.13, 4.24), (X(1.865) + q * 0.10, 4.13), (X(1.865), 4.04)], 2), 0.055, -0.02, 0.090)
    posa(SF, D["grappolo"], X(1.84), 4.06, 0.030, 1.28)
    nastro(SF, curvo([(X(1.72), 3.98), (X(1.95), 3.99), (X(1.99), 3.90)], 2), 0.030, -0.02, 0.05)
    nastro(LE, curvo([(X(1.76), 3.47), (X(1.90), 3.36), (X(1.99), 3.18), (X(1.95), 3.02), (X(1.80), 2.93), (X(1.74), 2.86)], 3), [0.05, 0.06, 0.07, 0.08, 0.085, 0.09, 0.095, 0.095, 0.09, 0.08, 0.075, 0.07, 0.06, 0.06, 0.05, 0.05], -0.03, 0.085)
    nastro(SF, curvo([(X(1.90), 3.33), (X(1.82), 3.16), (X(1.88), 3.02)], 2), 0.045, -0.03, 0.060)
    posa(SF, D["acantino"], X(1.83), 3.38, 0.03, 0.11, s, kz=0.20)
    chiocciola(SF, X(1.80), 2.82, 0.075, -0.02, 0.095, s, 1.5, 0.30)
    corsa(CO, [(tra(1, X(1.70), X(1.93))[0], -0.05), (tra(1, X(1.70), X(1.93))[0], 0.070), (tra(1, X(1.70), X(1.93))[1], 0.070), (tra(1, X(1.70), X(1.93))[1], -0.05)], [(-0.045, 2.58), (-0.02, 2.60), (-0.01, 2.65), (0.0, 2.68), (0.0, 2.72)], -0.03)
    nastro(LE, curvo([(X(1.84), 2.60), (X(1.86), 2.44), (X(1.78), 2.28), (X(1.82), 2.18)], 3), [0.16, 0.16, 0.155, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10, 0.09], -0.03, 0.075)
    chiocciola(SF, X(1.84), 2.27, 0.070, -0.02, 0.095, s, 1.3, 0.34)
    posa(SF, D["acantino"], X(1.76), 2.24, 0.04, 0.11, s, kz=0.17, giro=math.pi)
    lontana(SC, [(X(1.72), 4.50), (X(1.98), 4.50), (X(1.98), 3.70), (X(1.84), 3.50), (X(1.99), 3.20), (X(1.75), 2.80), (X(1.93), 2.70), (X(1.75), 2.10)][::s], -0.02, 0.09)


def girale(x, z, r, s, d, foglie=5):
    """tralcio che si arrotola attorno a un fiore, con le foglie in fuori."""
    chiocciola(SF, x, z, r, d - 0.02, d + 0.040, s, 1.5, 0.26)
    balla(SF, x, z, d + 0.030, r * 0.26, 6)
    for k in range(foglie):
        a = 0.5 + 2 * math.pi * k / (foglie + 0.6)
        scaglia(SF, x + s * 1.02 * r * math.cos(a), z - 1.02 * r * math.sin(a), s * (math.cos(a) - 0.7 * math.sin(a)), -math.sin(a) - 0.7 * math.cos(a), r * 0.46, r * 0.78, d, 0.034)


def trabeazione_portale(D):
    pl = [(2 * OP - x, d) for x, d in asse(P0)[::-1]] + asse(P0)
    box(LE, OP - 1.95, OP + 1.95, ZV - 0.02, 5.60, -1.35, 0.10)
    for s in LAT:
        m = lato(P0[1:], s)
        m = [(OP + x, d) for x, d in m]
        corsa(CO, m, [(0.0, 4.48), (0.012, 4.53), (0.035, 4.56), (0.035, 4.60), (0.0, 4.63), (0.010, 4.66), (0.0, 4.76), (0.015, 4.78), (0.055, 4.83), (0.060, 4.85), (0.060, 4.895), (0.0, 4.92), (0.0, 5.40)], -0.08)
        fila(m, 0.012, 0.055, fogliolina(SF, 4.535, 4.60, 0.0, 0.036, 0.9, 0.010), 0.05)
        fila(m, 0.018, 0.055, fogliolina(SF, 4.785, 4.86, 0.0, 0.050, 0.9, 0.010), 0.05)
        c = OP + s * 1.47
        anello(CO, rett(c - 0.185, c + 0.185, 4.975, 5.335), rett(c - 0.215, c + 0.215, 4.945, 5.365), [(0, 0.17), (0, 0.202), (1, 0.210), (1, 0.17)])
        box(SO, c - 0.183, c + 0.183, 4.977, 5.333, 0.1, 0.1925)
        posa(SF, D["cespino"], c, 5.03, 0.188, 1.22)
        for q in LAT:
            chiocciola(SF, c + q * 0.105, 5.05, 0.050, 0.17, 0.225, q, 1.2, 0.36)
        x = OP + s * 1.85
        for z, r, v in ((5.24, 0.075, 1), (5.03, 0.060, -1)):
            chiocciola(SF, x, z, r, 0.10, 0.155, s * v, 1.3, 0.34)
        nastro(SF, curvo([(x - s * 0.06, 5.32), (x + s * 0.07, 5.16), (x + s * 0.02, 5.02)], 2), 0.034, 0.10, 0.15)
        # primo fregio: i girali che nascono dalla conchiglia
        for dx, z, r, v in ((0.36, 4.68, 0.105, -1), (0.66, 4.70, 0.135, 1), (0.98, 4.67, 0.120, -1)):
            girale(OP + s * dx, z, r, s * v, 0.098)
        nastro(SF, curvo([(OP + s * 0.14, 4.56), (OP + s * 0.34, 4.55), (OP + s * 0.52, 4.62), (OP + s * 0.68, 4.86), (OP + s * 0.86, 4.80), (OP + s * 0.98, 4.55), (OP + s * 1.16, 4.62)], 3), 0.030, 0.08, 0.128)
        # secondo fregio: mezzo rosone, cartoccio, fiore
        for dx, r in ((0.60, 0.075), (1.19, 0.105)):
            posa(SF, D["rosa"], OP + s * dx, 5.14, 0.10, r * 2.0)
        for q in LAT:
            nastro(SF, curvo([(OP + s * (0.92 + q * 0.13), 5.14), (OP + s * (0.92 + q * 0.07), 5.25), (OP + s * 0.92, 5.27)], 2), 0.034, 0.08, 0.130)
            nastro(SF, curvo([(OP + s * (0.92 + q * 0.13), 5.14), (OP + s * (0.92 + q * 0.07), 5.03), (OP + s * 0.92, 5.01)], 2), 0.034, 0.08, 0.130)
            scaglia(SF, OP + s * (0.60 + q * 0.14), 5.14, q * s, 0, 0.060, 0.120, 0.09, 0.035)
        balla(SF, OP + s * 0.92, 5.14, 0.115, 0.030, 6)
        nastro(SF, [(OP + s * 0.20, 5.14), (OP + s * 0.44, 5.14)], [0.05, 0.02], 0.08, 0.122)
        lontana(SC, rett(*tra(1, OP + s * 0.22, OP + s * 1.10), 4.56, 4.82), 0.09, 0.125, False)
    anello(SF, giro(OP, 5.14, 0.115, 0.115, 18), giro(OP, 5.14, 0.155, 0.155, 18), [(0, 0.09), (0, 0.125), (0.5, 0.138), (1, 0.120), (1, 0.09)])
    posa(SF, D["rosa"], OP, 5.14, 0.10, 0.22)
    conchiglia(OP, 4.66, 0.115, 0.098, 0.060, 7, SF)
    for q in LAT:
        chiocciola(SF, OP + q * 0.13, 4.61, 0.075, 0.08, 0.145, q, 1.4, 0.32)
        posa(SF, D["acantino"], OP + q * 0.11, 4.55, 0.10, 0.12, q, kz=0.20, giro=-q * 0.9)
    corsa(CO, [(OP - 1.22, 0.10), (OP + 1.22, 0.10)], [(0.0, 4.46), (0.020, 4.47), (0.020, 4.50), (0.0, 4.515)], -0.05)
    corsa(CO, [(OP - 1.22, 0.10), (OP + 1.22, 0.10)], [(0.0, 4.86), (0.028, 4.875), (0.028, 4.91), (0.0, 4.93)], -0.05)
    fascia(pl, [(0.0, 5.36), (0.020, 5.375), (0.020, 5.46), (0.055, 5.465), (0.065, 5.50), (0.110, 5.54), (0.120, 5.555), (0.225, 5.56), (0.225, 5.64), (0.240, 5.645), (0.270, 5.70), (0.280, 5.715), (0.280, 5.745)],
           0.020, 5.385, 5.452, 0.040, 0.078, [(0.277, 5.735), (0.292, 5.750), (0.288, 5.785), (0.0, 5.835)], -0.2)
    fila(pl, 0.062, 0.062, fogliolina(SF, 5.49, 5.55, 0.0, 0.048, 0.85, 0.008), 0.05)


def cimasa(D):
    """sopra il portale: volute spezzate, la mensola a cartocci e l'ottagono di foglie con la Madonna."""
    d0, d1 = -0.02, 0.24
    for s in LAT:
        X = lambda a: OP + s * a
        L = lambda pts: curvo([(X(a), z) for a, z in pts], 4)
        # voluta grande: la gamba di fuori, la testa a ricciolo, la spirale di dentro
        nastro(LE, L([(1.84, 5.80), (1.79, 6.10), (1.72, 6.40), (1.60, 6.60), (1.42, 6.68), (1.27, 6.62), (1.23, 6.52)]), 0.100, d0, d1)
        nastro(LE, L([(1.50, 6.60), (1.44, 6.42), (1.34, 6.28), (1.22, 6.20), (1.20, 6.05), (1.30, 5.96)]), 0.105, d0, d1 - 0.02)
        chiocciola(LE, X(1.345), 6.14, 0.165, d0, d1 + 0.01, -s, 1.6, 0.30)
        chiocciola(LE, X(1.265), 6.56, 0.075, d0, d1 + 0.02, -s, 1.2, 0.40)
        lungo(SP, L([(1.72, 6.46), (1.60, 6.66), (1.42, 6.735), (1.25, 6.68), (1.19, 6.56)]), 0.070, 0.10, 0.085, d0 + 0.05, d1 - 0.02)
        for k in range(4):
            scaglia(SF, X(1.82 - 0.010 * k), 6.24 + 0.115 * k, s * 0.55, 1, 0.085, 0.17, d0 + 0.10, 0.10)
        lathe(LE, X(1.565), 0.10, 5.80, [(0.0, 0.17), (0.06, 0.16), (0.10, 0.11), (0.20, 0.125), (0.28, 0.095), (0.36, 0.035), (0.46, 0.020)], seg=8, squash=0.6)
        balla(SF, X(1.565), 6.02, 0.175, 0.040, 6)
        # ricciolo di testa, sull'orlo della cornice
        nastro(SP, L([(1.93, 5.80), (2.14, 5.84), (2.24, 5.98), (2.20, 6.13), (2.08, 6.15)]), 0.085, d0 + 0.02, d1 - 0.02)
        chiocciola(LE, X(2.095), 6.03, 0.105, d0 + 0.02, d1, -s, 1.4, 0.32)
        # ricciolo di dentro
        nastro(LE, L([(1.12, 5.80), (1.08, 6.00), (0.96, 6.16), (0.80, 6.23), (0.68, 6.20)]), 0.085, d0, d1 - 0.03)
        lungo(SP, L([(1.12, 5.98), (0.98, 6.21), (0.80, 6.275), (0.66, 6.24)]), 0.065, 0.085, 0.075, d0 + 0.05, d1 - 0.06)
        chiocciola(LE, X(0.86), 5.96, 0.120, d0, d1 - 0.01, s, 1.5, 0.30)
        # la mensola di mezzo
        nastro(LE, L([(0.82, 5.86), (0.58, 5.82), (0.32, 5.88), (0.13, 6.02), (0.05, 6.14), (0.10, 6.26), (0.25, 6.36), (0.27, 6.45)]), 0.115, d0, d1)
        lungo(SF, L([(0.78, 5.90), (0.56, 5.87), (0.34, 5.92), (0.17, 6.04)]), 0.062, 0.080, 0.070, d1 - 0.02, 0.045)
        chiocciola(LE, X(0.235), 6.30, 0.110, d0, d1 + 0.02, s, 1.4, 0.30)
        chiocciola(LE, X(0.36), 6.01, 0.060, d0, d1 - 0.02, -s, 1.2, 0.36)
        lontana(CO, [(X(1.84), 5.80), (X(1.72), 6.45), (X(1.42), 6.74), (X(1.20), 6.58), (X(1.36), 6.40), (X(1.18), 5.80)][::s], d0, d1)
        lontana(CO, [(X(1.12), 5.80), (X(0.96), 6.20), (X(0.70), 6.25), (X(0.75), 5.80)][::s], d0, d1 - 0.05)
        lontana(CO, [(X(2.24), 5.80), (X(2.22), 6.12), (X(2.00), 6.12), (X(2.00), 5.80)][::s], d0, d1 - 0.05)
    lontana(CO, [(OP - 0.6, 5.80), (OP + 0.6, 5.80), (OP + 0.10, 6.10), (OP + 0.33, 6.42), (OP - 0.33, 6.42), (OP - 0.10, 6.10)], d0, d1)
    prisma(OC, [(OP - 0.55, 5.80), (OP + 0.55, 5.80), (OP + 0.2, 6.3), (OP - 0.2, 6.3)], -0.05, 0.05)
    # ottagono
    c, w, z0, z1, t = OP - 0.009, 0.875, 6.24, 8.56, 0.41
    ott = lambda e: [(c - w + e, z0 + t + 0.41 * e), (c - w + t + 0.41 * e, z0 + e), (c + w - t - 0.41 * e, z0 + e), (c + w - e, z0 + t + 0.41 * e), (c + w - e, z1 - t - 0.41 * e), (c + w - t - 0.41 * e, z1 - e), (c - w + t + 0.41 * e, z1 - e), (c - w + e, z1 - t - 0.41 * e)]
    prisma(OC, ott(0.12), -0.05, 0.012)
    anello(LE, ott(0.165), ott(0.0), [(0, -0.05), (0, 0.030), (0.15, 0.045), (0.25, 0.035), (0.90, 0.035), (0.95, 0.020), (1, 0.015), (1, -0.05)])
    m = ott(0.075)
    for i in range(8):                                     # foglie, frutti e fiori fitti; in basso si fermano sulla mensola
        a, b = m[i], m[(i + 1) % 8]
        n = max(2, round(math.dist(a, b) / 0.125))
        for k in range(n):
            u = (k + 0.5) / n
            x, z = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            if i == 1 and abs(x - OP) < 0.30:
                continue
            tx, tz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
            if k % 3 == 1:
                posa(SF, D["rosa"], x, z, 0.030, 0.135)
            else:
                for q in LAT:
                    scaglia(SF, x - tz * q * 0.034, z + tx * q * 0.034, tx * 0.9 - tz * q * 0.5, tz * 0.9 + tx * q * 0.5, 0.066, 0.125, 0.034, 0.055)
    for a, b in zip(ott(0.148), ott(0.148)[1:] + ott(0.148)[:1]):
        n = round(math.dist(a, b) / 0.048)
        for k in range(n):
            lan.perlina(a[0] + (b[0] - a[0]) * (k + 0.5) / n, a[1] + (b[1] - a[1]) * (k + 0.5) / n, 0.040, 0.016)
    # la Madonna sulle due file di testine alate
    posa(SC, D["madonna"], OP, 6.50, 0.02)
    corona(OP + 0.040, 8.255, 0.105, 0.098, 0.105)
    da_lontano([(-0.30, 0), (0.42, 0), (0.48, 0.5), (0.42, 0.95), (0.42, 1.5), (0.30, 1.62), (0.15, 1.85), (-0.03, 1.85), (-0.08, 1.5), (-0.30, 1.45), (-0.33, 0.9), (-0.38, 0.5)], OP, 6.50, 0.0, 0.13)


def corona(x, z, d, r, h):
    lathe(SF, x, d, z, [(0.0, r * 0.86), (h * 0.12, r * 0.98), (h * 0.30, r * 0.98), (h * 0.36, r * 0.90), (h * 0.62, r * 1.02), (h * 0.66, r * 0.4)], seg=12)
    for k in range(9):
        a = 2 * math.pi * k / 9
        balla(SF, x + r * 1.02 * math.cos(a), z + h * 0.80, d + r * 1.02 * math.sin(a), r * 0.20, 5)


# ---- nicchie, edicole, finestrone ---------------------------------------------------------------------------------------------------
def valva(x, z, r, d, prof, n, mat):
    """conchiglia col suo guscio dietro, che chiude i vuoti fra le punte."""
    prisma(mat, [(x + 1.03 * r * math.cos(math.pi * k / 16), z + 1.03 * r * math.sin(math.pi * k / 16)) for k in range(17)], d - 0.03, d + 0.10 * prof)
    conchiglia(x, z, r, d, prof, n, mat)


def nicchia_bassa(D, j):
    c, s = NB[j], (-1, 1)[j]
    X = lambda q, a: c + q * a
    # fondo ocra e valva
    box(OC, c - 0.465, c + 0.465, 2.205, 4.085, -0.44, -0.392)
    for q in LAT:
        box(OC, *tra(1, X(q, 0.462), X(q, 0.50)), 2.205, 4.085, -0.40, -0.03)
    prisma(OC, arcata(c, 4.05, 4.10, 0.37), -0.44, -0.30)
    valva(c, 4.105, 0.345, -0.302, 0.115, 13, CO)
    lastra(CO, [(c - 0.40, -0.40), (c - 0.40, -0.06), (c - 0.25, -0.13), (c, -0.16), (c + 0.25, -0.13), (c + 0.40, -0.06), (c + 0.40, -0.40)], 4.04, 4.10)
    # riquadro: listelli a gradino, cordone attorcigliato che fa le spalle e l'arco
    anello(LE, rett(c - 0.63, c + 0.63, 2.075, 4.70), rett(c - 0.695, c + 0.695, 2.01, 4.765), [(0, -0.02), (0, 0.055), (0.30, 0.060), (0.35, 0.085), (0.9, 0.090), (1, 0.080), (1, -0.02)])
    solido(LE, rett(c - 0.64, c + 0.64, 2.07, 4.71), [(spalle(c, 2.19, 4.08, 0.48, 4.10, 0.385), None)], -0.05, 0.042)
    giro_ = [(X(-1, 0.30), 2.145), (X(-1, 0.53), 2.145), (X(-1, 0.53), 4.13), (X(-1, 0.455), 4.13)] + [(c + 0.44 * math.cos(a), 4.12 + 0.44 * math.sin(a)) for a in (math.pi * (1 - k / 14) for k in range(1, 14))] + [(X(1, 0.455), 4.13), (X(1, 0.53), 4.13), (X(1, 0.53), 2.145), (X(1, 0.30), 2.145)]
    scultura.cordone(SF, [(x, z, 0.055) for x, z in giro_], 0.047, 0.075, 5, 0.40, 1)
    for q in LAT:                                          # foglie negli angoli
        posa(SF, D["rosa"], X(q, 0.500), 4.555, 0.045, 0.14)
        for a, k in ((0.0, 0.95), (-0.55, 0.72), (0.5, 0.62), (math.pi * 0.5, 0.88), (math.pi * 0.72, 0.62)):
            posa(SF, D["cespino"], X(q, 0.490) - q * 0.02 * math.sin(a), 4.545, 0.040, 0.78 * k, 1, giro=q * (math.pi * 0.5 + a), kz=1.0 * k)
        # mensola d'acanto coi suoi dadi, e la goccia sotto
        x = X(q, 0.815)
        kit.wedge(LE, x - 0.105, x + 0.105, [(-0.02, 4.72), (-0.02, 4.28), (0.10, 4.28), (0.13, 4.34), (0.09, 4.42), (0.11, 4.55), (0.17, 4.68), (0.17, 4.72)])
        posa(SF, D["cespino"], x, 4.70, 0.135, 1.05, 1, giro=math.pi, kz=1.30)
        for v in LAT:
            nastro(SF, [(x + v * 0.085, 4.68), (x + v * 0.080, 4.50), (x + v * 0.088, 4.34)], 0.028, 0.0, 0.14)
        lathe(SF, x, 0.11, 4.315, [(-0.045, 0.03), (0.0, 0.05), (0.045, 0.03)], seg=8, squash=1.0)
        tube(SF, (x - 0.10, 4.315, 0.105), (x + 0.10, 4.315, 0.105), 0.040, seg=7)
        prisma(CO, [(x - 0.080, 4.28), (x + 0.080, 4.28), (x + 0.050, 4.20), (x, 4.10), (x - 0.050, 4.20)], -0.02, 0.055)
        balla(SF, x, 4.225, 0.055, 0.032, 6)
        # striscia di riccioli ai lati
        y = X(q, 0.820)
        for z, r, v in ((3.845, 0.095, 1), (3.600, 0.070, -1), (3.185, 0.105, 1), (2.790, 0.100, 1), (2.345, 0.082, -1)):
            chiocciola(SF, y + q * 0.005 * v, z, r, -0.02, 0.060, q * v, 1.5, 0.30)
        for linea in ([(y - q * 0.09, 3.80), (y + q * 0.02, 3.72), (y + q * 0.085, 3.62)], [(y + q * 0.06, 3.55), (y - q * 0.04, 3.44), (y - q * 0.07, 3.30), (y - q * 0.10, 3.20)], [(y - q * 0.09, 2.74), (y + q * 0.02, 2.64), (y + q * 0.03, 2.50), (y + q * 0.08, 2.38)]):
            nastro(SF, curvo(linea, 3), 0.042, -0.02, 0.050)
        for a in (-0.06, 0.0, 0.06):
            nastro(SF, [(y + a, 2.90), (y + a * 0.55, 2.98), (y + a, 3.07)], [0.050, 0.032, 0.050], -0.02, 0.060)
        for z, v in ((3.33, 1), (2.68, -1)):
            for k in range(4):
                scaglia(SF, y + q * (-0.05 + 0.034 * k), z + 0.012 * k * v, q * 0.6, v, 0.045, 0.085, 0.030, 0.035)
        lontana(SC, rett(y - 0.09, y + 0.09, 2.27, 3.93), -0.02, 0.05)
        lontana(SC, rett(x - 0.10, x + 0.10, 4.12, 4.72), -0.02, 0.13)
    # cornice
    pl = [(c - 0.94, -0.05), (c - 0.94, 0.17), (c - 0.70, 0.17), (c - 0.70, 0.08), (c + 0.70, 0.08), (c + 0.70, 0.17), (c + 0.94, 0.17), (c + 0.94, -0.05)]
    corsa(CO, pl, [(0.0, 4.71), (0.012, 4.735), (0.012, 4.775), (0.035, 4.790), (0.035, 4.815), (0.050, 4.850), (0.060, 4.880), (0.110, 4.885), (0.110, 4.930), (0.125, 4.940), (0.150, 4.975), (0.150, 4.990)], -0.15)
    corsa(SP, pl, [(0.147, 4.982), (0.160, 4.995), (0.156, 5.020), (0.0, 5.045)], -0.15)
    # peduccio coi due cherubini
    pd = [(c - 0.30, -0.35), (c - 0.30, 0.02), (c - 0.24, 0.13), (c + 0.24, 0.13), (c + 0.30, 0.02), (c + 0.30, -0.35)]
    corsa(CO, pd, [(-0.05, 2.33), (0.0, 2.35), (0.055, 2.395), (0.060, 2.40), (0.060, 2.44), (0.0, 2.455)], -0.2)
    corsa(SP, pd, [(0.050, 2.43), (0.063, 2.440), (0.055, 2.462), (0.0, 2.47)], -0.2)
    lastra(LE, [(c - 0.27, -0.35), (c - 0.27, 0.06), (c + 0.27, 0.06), (c + 0.27, -0.35)], 2.45, 2.545)
    prisma(LE, [(c - 0.20, 2.10), (c + 0.20, 2.10), (c + 0.28, 2.36), (c - 0.28, 2.36)], -0.30, 0.03)
    for q in LAT:
        posa(SC, D["testa"], X(q, 0.31), 2.275, 0.060, 0.72, 1, giro=-q * 0.35)
        nastro(SF, curvo([(X(q, 0.40), 2.18), (X(q, 0.36), 2.07), (X(q, 0.24), 2.035), (X(q, 0.12), 2.09), (X(q, 0.07), 2.20), (X(q, 0.09), 2.32)], 3), [0.05, 0.06, 0.07, 0.08, 0.09, 0.095, 0.10, 0.105, 0.11, 0.115, 0.115, 0.11, 0.105, 0.10, 0.09, 0.07], 0.0, 0.095)
        for k in range(4):
            nastro(SF, curvo([(X(q, 0.27 - 0.028 * k), 2.06 + 0.006 * k), (X(q, 0.155 - 0.012 * k), 2.10 + 0.012 * k), (X(q, 0.115 - 0.022 * k), 2.31 - 0.012 * k)], 2), 0.018, 0.07, 0.112)
    lontana(SC, [(c - 0.40, 2.35), (c - 0.35, 2.05), (c + 0.35, 2.05), (c + 0.40, 2.35)], 0.0, 0.11)
    posa(SC, D["frate1" if j == 0 else "frate2"], c, 2.55, -0.20)
    da_lontano([(-0.17, 0), (0.20, 0), (0.26, 0.5), (0.36, 0.9), (0.22, 1.18), (0.10, 1.27), (0.11, 1.46), (-0.07, 1.46), (-0.07, 1.27), (-0.26, 1.18), (-0.30, 0.5)], c, 2.55, -0.20, 0.02)


def edicola_alta(D, j):
    c = NA[j]
    w = W2
    X = lambda q, a: c + q * a
    box(OC, c - 0.49, c + 0.49, 13.03, 14.75, w - 0.46, w - 0.395)
    for q in LAT:
        box(OC, *tra(1, X(q, 0.492), X(q, 0.53)), 13.03, 14.75, w - 0.42, w - 0.03)
    prisma(OC, arcata(c, 14.70, 14.74, 0.49), w - 0.46, w - 0.30)
    valva(c, 14.72, 0.475, w - 0.31, 0.17, 9, CO)
    sagoma_ = lambda r, n=18: [(c + r * math.cos(math.pi * (1 - k / n)), 14.76 + r * math.sin(math.pi * (1 - k / n))) for k in range(n + 1)]
    aperto(LE, sagoma_(0.50), sagoma_(0.70), [(0, -0.12), (0, 0.045), (0.15, 0.065), (0.80, 0.065), (0.84, 0.095), (1, 0.095), (1, -0.12)])
    for q in LAT:
        # pilastrino fiorito, base e trabeazione corta
        x = X(q, 0.705)
        box(LE, x - 0.145, x + 0.145, 13.18, 14.55, w - 0.05, w + 0.10)
        for z, k in ((14.40, 0.24), (14.00, 0.30), (13.92, 0.24), (13.45, 0.22)):
            posa(SF, D["rosa"], x, z, w + 0.09, k)
        for z, k, g in ((14.16, 0.70, 1), (13.62, 0.75, 1), (13.66, 0.55, 0), (13.34, 0.55, 1), (14.40, 0.55, 1)):
            posa(SF, D["cespino"], x, z, w + 0.095, k, 1, giro=math.pi if g else 0.0)
        a, b = x - 0.145, x + 0.145
        pt = [(a, w - 0.05), (a, w + 0.10), (b, w + 0.10), (b, w - 0.05)]
        corsa(CO, pt, [(0.0, 14.53), (0.020, 14.55), (0.020, 14.59), (0.045, 14.61), (0.045, 14.66), (0.0, 14.68), (0.0, 14.72), (0.030, 14.73), (0.030, 14.79), (0.095, 14.80), (0.095, 14.835), (0.115, 14.86), (0.115, 14.875)], -0.05)
        corsa(SP, pt, [(0.112, 14.868), (0.125, 14.88), (0.0, 14.91)], -0.10)
        fila(pt, 0.030, 0.050, dente(CF, 14.735, 14.785, 0.030, 0.55), 0.05)
        corsa(CO, pt, [(0.0, 12.98), (0.040, 13.00), (0.055, 13.02), (0.055, 13.12), (0.075, 13.13), (0.075, 13.17)], -0.05)
        corsa(SP, pt, [(0.072, 13.165), (0.085, 13.175), (0.0, 13.21)], -0.05)
        # foglie arricciate in fuori, una sopra l'altra
        for z, k, g in ((14.30, 0.26, 0.75), (14.08, 0.31, 0.95), (13.78, 0.31, 2.05), (13.56, 0.27, 2.30)):
            posa(SF, D["acanto"], X(q, 0.80), z, w - 0.01, 0.80 * k, q, kz=1.12 * k, giro=-q * g)
            posa(SF, D["acantino"], X(q, 0.84), z - 0.05, w - 0.01, 0.5 * k, q, kz=0.7 * k, giro=-q * (g + 0.55))
        nastro(LE, curvo([(X(q, 0.86), 14.52), (X(q, 0.88), 14.20), (X(q, 0.86), 13.93), (X(q, 0.88), 13.62), (X(q, 0.92), 13.42)], 3), 0.040, w - 0.02, w + 0.05)
        chiocciola(SF, X(q, 0.98), 13.40, 0.055, w - 0.02, w + 0.06, q, 1.3, 0.36)
        # voluta grande sopra la trabeazione, con la foglia dentro, e il rosone sull'arco
        ramo = curvo([(X(q, 1.06), 14.90), (X(q, 1.13), 15.06), (X(q, 1.15), 15.30), (X(q, 1.09), 15.50), (X(q, 0.97), 15.61), (X(q, 0.86), 15.56)], 3)
        nastro(LE, ramo, 0.085, w - 0.03, w + 0.15)
        lungo(SP, [(x_ + q * 0.045, z_ + 0.012) for x_, z_ in ramo], 0.070, 0.085, 0.078, w + 0.06, 0.080)
        chiocciola(LE, X(q, 0.885), 15.50, 0.075, w - 0.03, w + 0.17, -q, 1.3, 0.36)
        nastro(LE, curvo([(X(q, 0.84), 15.44), (X(q, 0.80), 15.26), (X(q, 0.66), 15.22), (X(q, 0.58), 15.32)], 3), 0.060, w - 0.03, w + 0.11)
        for k in range(4):
            scaglia(SF, X(q, 0.93 + 0.030 * k), 15.30 - 0.085 * k, -q * 0.7, 0.8, 0.075, 0.15, w + 0.03, 0.065)
        posa(SF, D["cespino"], X(q, 0.69), 14.91, w + 0.06, 0.95)
        posa(SF, D["rosa"], X(q, 0.500), 15.325, w + 0.10, 0.34)
        for k in range(5):
            a_ = 0.6 + 1.2 * k
            scaglia(SF, X(q, 0.500) + 0.125 * math.cos(a_), 15.325 + 0.125 * math.sin(a_), math.cos(a_), math.sin(a_), 0.085, 0.09, w + 0.08, 0.040)
        # le foglie a pennacchio ai lati della chiave
        for x_, z_, k, g in ((0.40, 15.50, 0.34, 0.15), (0.50, 15.52, 0.28, 0.70), (0.30, 15.50, 0.26, -0.25)):
            posa(SF, D["acanto"], X(q, x_), z_, w + 0.02, 0.62 * k, q, kz=1.25 * k, giro=-q * g)
        # base a volute con le palmette
        nastro(LE, curvo([(X(q, 0.98), 12.98), (X(q, 0.92), 12.82), (X(q, 0.78), 12.58), (X(q, 0.62), 12.48), (X(q, 0.52), 12.60), (X(q, 0.36), 12.70), (X(q, 0.22), 12.60), (X(q, 0.16), 12.46)], 3), 0.075, w - 0.03, w + 0.12)
        chiocciola(LE, X(q, 0.72), 12.83, 0.125, w - 0.03, w + 0.15, q, 1.6, 0.28)
        lungo(SF, curvo([(X(q, 0.56), 12.65), (X(q, 0.40), 12.755), (X(q, 0.24), 12.69)], 3), 0.055, 0.075, 0.065, w + 0.04, 0.055)
        for k in range(3):
            posa(SF, D["acantino"], X(q, 0.84 + 0.075 * k), 12.66 + 0.090 * k, w + 0.01, 0.17, q, kz=0.24, giro=-q * (1.15 - 0.12 * k))
        prisma(LE, [(X(q, 0.98), 12.99), (X(q, 0.80), 12.60), (X(q, 0.55), 12.50), (X(q, 0.42), 12.68), (X(q, 0.20), 12.55), (X(q, 0.10), 12.99)][::q], w - 0.05, w + 0.030)
        lontana(CO, [(X(q, 0.98), 13.0), (X(q, 1.10), 12.90), (X(q, 0.70), 12.46), (X(q, 0.40), 12.70), (X(q, 0.15), 12.50), (X(q, 0.10), 13.0)][::q], w, w + 0.12)
        lontana(CO, [(X(q, 0.58), 14.90), (X(q, 1.12), 14.90), (X(q, 1.17), 15.40), (X(q, 0.95), 15.65), (X(q, 0.60), 15.95), (X(q, 0.40), 15.95), (X(q, 0.40), 15.45)][::q], w, w + 0.12)
        lontana(SC, [(X(q, 0.85), 13.35), (X(q, 1.06), 13.55), (X(q, 1.08), 14.25), (X(q, 0.86), 14.50)][::q], w, w + 0.06)
        # le due testine che reggono il piede della santa
        prima = volto(X(q, 0.10), w + 0.10, q * 0.55)
        posa(SC, D["testa"], q * 0.03, 13.24, 0.02, 0.86)
        kit.frame[:] = prima
    # chiave a mensola, riccioli e giglio in cima
    kit.wedge(LE, c - 0.23, c + 0.23, [(w - 0.05, 15.64), (w - 0.05, 15.30), (w + 0.12, 15.32), (w + 0.17, 15.42), (w + 0.14, 15.52), (w + 0.21, 15.64)])
    for q in LAT:
        chiocciola(SF, X(q, 0.145), 15.44, 0.085, w, w + 0.215, q, 1.4, 0.34)
    posa(SF, D["acantino"], c, 15.33, w + 0.16, 0.15, 1, kz=0.28)
    pk = [(c - 0.25, w - 0.05), (c - 0.25, w + 0.18), (c + 0.25, w + 0.18), (c + 0.25, w - 0.05)]
    corsa(CO, pk, [(0.0, 15.62), (0.03, 15.64), (0.060, 15.68), (0.060, 15.715), (0.0, 15.74)], -0.15)
    for q in LAT:
        chiocciola(LE, X(q, 0.135), 15.875, 0.125, w - 0.03, w + 0.17, -q, 1.5, 0.30)
        nastro(LE, curvo([(X(q, 0.24), 15.78), (X(q, 0.30), 15.92), (X(q, 0.24), 16.06), (X(q, 0.11), 16.14), (X(q, 0.055), 16.30), (X(q, 0.09), 16.48), (X(q, 0.13), 16.56)], 3), 0.060, w - 0.03, w + 0.14)
        chiocciola(LE, X(q, 0.105), 16.52, 0.050, w - 0.02, w + 0.15, q, 1.2, 0.38)
    balla(SF, c, 16.02, w + 0.10, 0.050, 6)
    prisma(SF, [(c - 0.055, 16.42), (c + 0.055, 16.42), (c + 0.035, 16.58), (c, 16.72), (c - 0.035, 16.58)], w - 0.02, w + 0.13)
    lontana(CO, [(c - 0.26, 15.35), (c + 0.26, 15.35), (c + 0.30, 15.95), (c + 0.08, 16.25), (c + 0.12, 16.55), (c, 16.72), (c - 0.12, 16.55), (c - 0.08, 16.25), (c - 0.30, 15.95)], w, w + 0.15)
    # piede della santa, foglia, mensolina
    pd = [(c - 0.22, w - 0.35), (c - 0.24, w + 0.08), (c - 0.10, w + 0.19), (c + 0.10, w + 0.19), (c + 0.24, w + 0.08), (c + 0.22, w - 0.35)]
    corsa(CO, pd, [(-0.03, 13.34), (0.0, 13.36), (0.045, 13.39), (0.045, 13.425), (0.0, 13.44)], -0.15)
    prisma(LE, [(c - 0.13, 12.45), (c + 0.13, 12.45), (c + 0.22, 13.37), (c - 0.22, 13.37)], w - 0.35, w + 0.055)
    posa(SF, D["cespino"], c, 12.50, w + 0.050, 1.55, 1, kz=1.75)
    for q in LAT:
        posa(SF, D["acantino"], X(q, 0.10), 12.52, w + 0.045, 0.15, q, kz=0.46, giro=-q * 0.18)
    pm = [(c - 0.20, w - 0.05), (c - 0.20, w + 0.15), (c + 0.20, w + 0.15), (c + 0.20, w - 0.05)]
    corsa(CO, pm, [(-0.02, 12.35), (0.0, 12.36), (0.0, 12.41), (0.060, 12.42), (0.060, 12.455), (0.0, 12.47)], -0.05)
    fila(pm, 0.0, 0.052, dente(CF, 12.365, 12.408, 0.028, 0.55), 0.05)
    prisma(LE, [(c - 0.12, 12.17), (c + 0.12, 12.17), (c + 0.19, 12.36), (c - 0.19, 12.36)], w - 0.05, w + 0.10)
    for a in (-0.10, 0.0, 0.10):
        nastro(SF, [(c + a * 0.75, 12.18), (c + a, 12.27), (c + a * 1.45, 12.35)], [0.045, 0.055, 0.060], w, w + 0.135)
    corsa(CO, [(c - 0.12, w - 0.05), (c - 0.12, w + 0.09), (c + 0.12, w + 0.09), (c + 0.12, w - 0.05)], [(0.0, 12.11), (0.030, 12.12), (0.040, 12.16), (0.0, 12.18)], -0.05)
    posa(SC, D["monaca1" if j == 0 else "monaca2"], c, 13.435 if j == 0 else 13.51, w - 0.19)
    da_lontano([(-0.28, 0), (0.28, 0), (0.32, 0.9), (0.31, 1.13), (0.12, 1.22), (0.11, 1.53), (-0.06, 1.56), (-0.10, 1.22), (-0.33, 1.13), (-0.32, 0.5)], c, 13.47, w - 0.19, w + 0.02)
    lontana(SC, rett(c - 0.27, c + 0.27, 13.10, 13.42), w - 0.05, w + 0.09)


def finestrone(D):
    c, w = 0.015, W2
    X = lambda q, a: c + q * a
    # telaio, vetri, montanti
    v = w - 0.30
    prisma(VT, spalle(c, 13.09, 15.61, 0.845, 15.63, 0.74, 18), v - 0.06, v - 0.02)
    for x0, x1, z0, z1 in ((-0.845, -0.80, 13.10, 15.62), (0.80, 0.845, 13.10, 15.62), (-0.305, -0.265, 13.10, 15.60), (0.265, 0.305, 13.10, 15.60), (-0.84, 0.84, 13.09, 13.13), (-0.84, 0.84, 13.895, 13.935), (-0.84, 0.84, 14.70, 14.74), (-0.84, 0.84, 15.53, 15.60)):
        box(LG, c + x0, c + x1, z0, z1, v - 0.05, v + 0.015)
    arco(LG, c, 15.62, 0.695, 0.695, 0.045, v - 0.05, v + 0.015, 18)
    arco(LG, c, 15.60, 0.265, 0.265, 0.040, v - 0.05, v + 0.015, 12)
    for q in LAT:
        nastro(LG, [(X(q, 0.17), 15.83), (X(q, 0.36), 16.24)], 0.038, v - 0.05, v + 0.012)
    for q in LAT:
        # stipite: listello liscio, foglie a mazzetti, listello di fuori
        box(LE, *tra(1, X(q, 0.835), X(q, 1.235)), 12.90, 16.02, w - 0.10, w + 0.045)
        box(LE, *tra(1, X(q, 1.14), X(q, 1.235)), 12.86, 16.02, w - 0.05, w + 0.075)
        corsa(CO, [(tra(1, X(q, 1.09), X(q, 1.235))[0], w), (tra(1, X(q, 1.09), X(q, 1.235))[0], w + 0.075), (tra(1, X(q, 1.09), X(q, 1.235))[1], w + 0.075), (tra(1, X(q, 1.09), X(q, 1.235))[1], w)], [(0.0, 15.98), (0.02, 16.0), (0.02, 16.03), (0.0, 16.04)], -0.05)
        for k in range(7):
            z = 13.12 + 0.395 * k
            posa(SF, D["acantino"], X(q, 0.995), z + 0.10, w + 0.045, 0.19, q, kz=0.30, giro=-q * 0.10)
            for e in (0, 1, 2):
                scaglia(SF, X(q, 0.935 + 0.012 * e), z + 0.045 + 0.080 * e, -q * 0.7, 0.55, 0.070, 0.105, w + 0.045, 0.055)
            balla(SF, X(q, 0.995), z + 0.035, w + 0.075, 0.040, 6)
        # ornati di fianco: riccioli, capitellino, tralcio, goccia
        S = lambda p: [(X(q, a), z) for a, z in p]
        nastro(SF, curvo(S([(1.28, 16.00), (1.36, 15.86), (1.34, 15.72), (1.42, 15.62), (1.54, 15.66)]), 3), 0.060, w - 0.02, w + 0.075)
        nastro(LE, curvo(S([(1.30, 15.02), (1.38, 15.16), (1.42, 15.32), (1.54, 15.44), (1.60, 15.58), (1.52, 15.68)]), 3), [0.05, 0.06, 0.07, 0.08, 0.085, 0.09, 0.09, 0.09, 0.085, 0.08, 0.075, 0.07, 0.065, 0.06, 0.055, 0.05], w - 0.02, w + 0.095)
        chiocciola(SF, X(q, 1.525), 15.60, 0.090, w - 0.02, w + 0.105, q, 1.4, 0.32)
        ps = sorted((X(q, 1.235), X(q, 1.50)))
        corsa(CO, [(ps[0], w - 0.02), (ps[0], w + 0.055), (ps[1], w + 0.055), (ps[1], w - 0.02)], [(-0.04, 14.84), (0.0, 14.88), (0.0, 14.92), (0.020, 14.935), (0.020, 14.975), (0.0, 14.99)], -0.02)
        nastro(SF, curvo(S([(1.36, 14.80), (1.42, 14.66), (1.38, 14.50), (1.28, 14.42)]), 3), 0.055, w - 0.02, w + 0.070)
        nastro(LE, curvo(S([(1.50, 14.52), (1.57, 14.34), (1.52, 14.12), (1.50, 13.90), (1.55, 13.64)]), 3), [0.05, 0.06, 0.07, 0.075, 0.08, 0.08, 0.075, 0.07, 0.065, 0.06, 0.05, 0.045, 0.035], w - 0.02, w + 0.085)
        chiocciola(SF, X(q, 1.46), 14.50, 0.055, w - 0.02, w + 0.090, -q, 1.2, 0.38)
        lungo(SF, curvo(S([(1.60, 14.44), (1.62, 14.30), (1.57, 14.10)]), 3), 0.052, 0.060, 0.055, w + 0.03, 0.050)
        posa(SF, D["rosa"], X(q, 1.36), 14.05, w + 0.02, 0.17)
        nastro(SF, curvo(S([(1.26, 13.62), (1.32, 13.76), (1.46, 13.84), (1.50, 13.70)]), 3), 0.040, w - 0.02, w + 0.060)
        chiocciola(SF, X(q, 1.40), 13.30, 0.095, w - 0.02, w + 0.085, q, 1.5, 0.32)
        for k in range(3):
            balla(SF, X(q, 1.29), 13.10 - 0.075 * k, w + 0.045, 0.042, 6)
        nastro(SF, curvo(S([(1.25, 12.94), (1.30, 12.84), (1.24, 12.74), (1.36, 12.76)]), 3), 0.050, w - 0.02, w + 0.070)
        lontana(SC, S([(1.23, 13.0), (1.45, 13.25), (1.35, 13.5), (1.55, 13.7), (1.60, 14.4), (1.42, 14.75), (1.52, 14.98), (1.23, 14.99)])[::q], w, w + 0.07)
        lontana(SC, S([(1.23, 15.0), (1.35, 15.0), (1.60, 15.55), (1.40, 15.75), (1.23, 16.0)])[::q], w, w + 0.08)
        # il frontoncino spezzato sopra l'arco
        spez = curvo(S([(1.13, 16.40), (0.99, 16.66), (0.80, 16.92), (0.62, 17.05), (0.50, 17.04)]), 3)
        nastro(LE, spez, 0.095, w - 0.03, w + 0.17)
        lungo(SP, [(x_ + q * 0.030, z_ + 0.050) for x_, z_ in spez], 0.066, 0.080, 0.072, w + 0.08, 0.080)
        chiocciola(LE, X(q, 1.17), 16.17, 0.145, w - 0.03, w + 0.15, q, 1.5, 0.30)
        nastro(LE, S([(1.00, 16.46), (1.16, 16.44)]), 0.050, w - 0.03, w + 0.16)
        nastro(LE, curvo(S([(0.60, 17.00), (0.58, 16.86), (0.66, 16.74), (0.80, 16.70)]), 3), 0.050, w - 0.03, w + 0.12)
        nastro(SF, curvo(S([(0.12, 16.72), (0.22, 16.90), (0.34, 17.04), (0.36, 17.15), (0.27, 17.16)]), 3), [0.05, 0.07, 0.09, 0.10, 0.11, 0.115, 0.12, 0.12, 0.11, 0.10, 0.085, 0.07, 0.05], w - 0.03, w + 0.16)
        for k in range(4):
            scaglia(SF, X(q, 0.18 + 0.050 * k), 16.84 + 0.070 * k, q * 0.7, 0.8, 0.085, 0.14, w + 0.10, 0.060)
        for a, k in ((0.62, 0.95), (0.86, 0.85)):
            posa(SF, D["acantino"], X(q, a), 16.48 + 0.0 * k, w + 0.10, 0.16, q, kz=0.28, giro=-q * 0.4)
        lontana(CO, S([(0.98, 16.0), (1.30, 16.08), (1.28, 16.30), (1.16, 16.46), (0.85, 16.95), (0.5, 17.10), (0.2, 17.12), (0.12, 16.80), (0.55, 16.72), (0.85, 16.40)])[::q], w, w + 0.14)
        # peducci piccoli sotto
        x = X(q, 0.92)
        corsa(CO, [(x - 0.20, w - 0.02), (x - 0.20, w + 0.085), (x + 0.20, w + 0.085), (x + 0.20, w - 0.02)], [(0.0, 12.70), (0.020, 12.72), (0.020, 12.755), (0.0, 12.77)], -0.02)
        prisma(LE, [(x - 0.17, 12.71), (x + 0.17, 12.71), (x + 0.05, 12.40), (x - 0.05, 12.40)], w - 0.02, w + 0.045)
        for v_ in LAT:
            chiocciola(SF, x + v_ * 0.120, 12.60, 0.070, w - 0.02, w + 0.090, v_, 1.4, 0.32)
        posa(SF, D["rosa"], x, 12.61, w + 0.05, 0.12)
        posa(SF, D["cespino"], x, 12.42, w + 0.045, 0.55)
        prisma(CO, [(x - 0.06, 12.38), (x + 0.06, 12.38), (x + 0.03, 12.32), (x, 12.23), (x - 0.03, 12.32)], w - 0.02, w + 0.055)
        lontana(CO, [(x - 0.20, 12.72), (x + 0.20, 12.72), (x, 12.25)][::-1], w, w + 0.07)
    # arco: fascia liscia, foglie a mazzetti, listello
    arco(LE, c, 15.63, 0.725, 0.725, 0.085, w - 0.10, w + 0.055, 24)
    arco(LE, c, 15.63, 0.81, 0.81, 0.27, w - 0.10, w + 0.035, 24)
    arco(CO, c, 15.63, 1.075, 1.075, 0.070, w - 0.05, w + 0.105, 24)
    for q in LAT:
        for a in (0.42, 0.83, 1.24):
            x, z = X(q, 0.945 * math.cos(a)), 15.63 + 0.945 * math.sin(a)
            for e in (-1, 0, 1):
                b = a + e * 0.115
                posa(SF, D["acantino"], X(q, 0.86 * math.cos(b)), 15.63 + 0.86 * math.sin(b), w + 0.035, 0.115, 1, kz=0.21, giro=(b - math.pi / 2) if q > 0 else (math.pi / 2 - b))
            balla(SF, X(q, 0.86 * math.cos(a)), 15.63 + 0.86 * math.sin(a), w + 0.080, 0.034, 6)
    # chiave, dado e vaso di fiori che taglia l'architrave
    prisma(LE, [(c - 0.13, 16.60), (c + 0.13, 16.60), (c + 0.17, 17.05), (c - 0.17, 17.05)], w - 0.05, w + 0.13)
    posa(SF, D["cespino"], c, 16.68, w + 0.12, 1.25)
    corsa(CO, [(c - 0.16, w - 0.02), (c - 0.16, w + 0.19), (c + 0.16, w + 0.19), (c + 0.16, w - 0.02)], [(0.0, 17.02), (0.0, 17.12), (0.030, 17.14), (0.030, 17.18), (0.0, 17.20)], -0.05)
    lathe(CO, c, w + 0.13, 17.18, [(0.0, 0.10), (0.05, 0.10), (0.08, 0.075), (0.12, 0.10), (0.20, 0.20), (0.30, 0.235), (0.40, 0.18), (0.46, 0.10), (0.52, 0.10), (0.56, 0.14), (0.59, 0.12)], seg=12)
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        nastro_ = [(0.12, 17.32), (0.235, 17.46), (0.19, 17.60)]
        for (r0, z0), (r1, z1) in zip(nastro_, nastro_[1:]):
            tube(SF, (c + r0 * math.cos(a), z0, w + 0.13 + r0 * math.sin(a)), (c + r1 * math.cos(a), z1, w + 0.13 + r1 * math.sin(a)), 0.026, 0.030, 4)
    for q in LAT:
        nastro(SF, curvo([(X(q, 0.20), 17.40), (X(q, 0.30), 17.50), (X(q, 0.27), 17.66), (X(q, 0.20), 17.70)], 3), 0.045, w + 0.08, w + 0.17)
    fiori = random.Random(4)
    for x, z, k, g in ((0.0, 17.76, 1.35, 0.0), (-0.09, 17.74, 1.10, 0.55), (0.09, 17.74, 1.10, -0.55), (0.0, 17.92, 0.95, 0.0), (-0.12, 17.72, 0.80, 1.15), (0.12, 17.72, 0.80, -1.15)):
        posa(SF, D["cespino"], c + x, z, w + 0.10 + 0.03 * fiori.random(), k, 1, giro=g)
    for x, z in ((-0.13, 17.92), (0.13, 17.92), (0.0, 17.86), (-0.07, 18.02), (0.07, 18.02)):
        posa(SF, D["rosa"], c + x, z, w + 0.15, 0.13)
    lontana(CO, [(c - 0.17, 16.75), (c + 0.17, 16.75), (c + 0.10, 17.25), (c + 0.24, 17.50), (c + 0.12, 17.72), (c + 0.22, 17.90), (c, 18.18), (c - 0.22, 17.90), (c - 0.12, 17.72), (c - 0.24, 17.50), (c - 0.10, 17.25)], w, w + 0.24)
    # davanzale di foglie, mensola a volute e goccia
    box(LE, c - 1.10, c + 1.10, 12.95, 13.09, w - 0.30, w + 0.055)
    fila([(c - 1.08, w + 0.055), (c + 1.08, w + 0.055)], 0.0, 0.092, lambda x, p: scaglia(SF, x, 13.025, 0.25, 1, p * 0.95, 0.135, 0.0, 0.050), 0.05)
    corsa(SP, [(c - 0.84, w - 0.10), (c + 0.84, w - 0.10)], [(0.0, 13.085), (0.12, 13.088), (0.12, 13.098), (0.0, 13.11)], -0.15)
    corsa(CO, [(c - 0.62, w - 0.02), (c - 0.62, w + 0.085), (c + 0.62, w + 0.085), (c + 0.62, w - 0.02)], [(0.0, 12.83), (0.020, 12.85), (0.020, 12.88), (0.0, 12.90)], -0.02)
    prisma(LE, [(c - 0.60, 12.84), (c - 0.52, 12.48), (c - 0.26, 12.44), (c - 0.08, 12.30), (c + 0.08, 12.30), (c + 0.26, 12.44), (c + 0.52, 12.48), (c + 0.60, 12.84)], w - 0.02, w + 0.045)
    for q in LAT:
        chiocciola(LE, X(q, 0.375), 12.665, 0.130, w - 0.02, w + 0.125, q, 1.6, 0.28)
        nastro(LE, curvo([(X(q, 0.28), 12.78), (X(q, 0.24), 12.62), (X(q, 0.16), 12.46), (X(q, 0.07), 12.30)], 3), 0.060, w - 0.02, w + 0.105)
        nastro(SF, curvo([(X(q, 0.60), 12.80), (X(q, 0.57), 12.62), (X(q, 0.44), 12.45), (X(q, 0.28), 12.42), (X(q, 0.18), 12.30)], 3), 0.060, w - 0.02, w + 0.095)
        for k in range(4):
            scaglia(SF, X(q, 0.60 + 0.016 * k), 12.48 + 0.060 * k, q * 0.8, 0.6, 0.070, 0.13, w + 0.03, 0.060)
    posa(SF, D["cespino"], c, 12.46, w + 0.045, 1.55, 1, kz=1.50)
    posa(SF, D["rosa"], c, 12.60, w + 0.075, 0.17)
    corsa(CO, [(c - 0.17, w - 0.02), (c - 0.17, w + 0.13), (c + 0.17, w + 0.13), (c + 0.17, w - 0.02)], [(-0.02, 12.20), (0.0, 12.21), (0.035, 12.24), (0.035, 12.275), (0.0, 12.29)], -0.05)
    prisma(LE, [(c - 0.17, 12.21), (c + 0.17, 12.21), (c + 0.10, 12.08), (c, 11.99), (c - 0.10, 12.08)], w - 0.02, w + 0.085)
    lontana(CO, [(c - 0.60, 12.88), (c - 0.62, 12.55), (c - 0.30, 12.42), (c - 0.17, 12.25), (c, 12.0), (c + 0.17, 12.25), (c + 0.30, 12.42), (c + 0.62, 12.55), (c + 0.60, 12.88)], w, w + 0.10)


# ---- stemma e fregetti dell'attico --------------------------------------------------------------------------------------------------
def stemma(D):
    c, w = -0.09, -0.12
    # scudo sagomato: un monte a triangolo e due stelle (araldica non identificata: le figure sono quelle che si vedono, semplificate)
    scudo = [(c - 0.36, 22.12), (c - 0.40, 21.55), (c - 0.33, 21.20), (c - 0.18, 21.04), (c, 21.00), (c + 0.18, 21.04), (c + 0.33, 21.20), (c + 0.40, 21.55), (c + 0.36, 22.12), (c + 0.16, 22.05), (c, 22.12), (c - 0.16, 22.05)]
    prisma(LE, scudo, w - 0.05, w + 0.080)
    v = [kit.P(c - 0.26, 21.20, w + 0.075), kit.P(c + 0.26, 21.20, w + 0.075), kit.P(c, 21.66, w + 0.075), kit.P(c, 21.34, w + 0.170)]
    kit.add(SF, v, [[0, 1, 3], [1, 2, 3], [2, 0, 3], [0, 2, 1]])
    for x, z, r in ((-0.20, 21.86, 0.075), (0.22, 21.90, 0.055)):
        prisma(SF, [(c + x + r * (1 if k % 2 == 0 else 0.42) * math.sin(math.pi * k / 6), z + r * (1 if k % 2 == 0 else 0.42) * math.cos(math.pi * k / 6)) for k in range(12)], w + 0.07, w + 0.105)
    for q in LAT:
        X = lambda a: c + q * a
        L = lambda p, n=3: curvo([(X(a), z) for a, z in p], n)
        for x, z, r, s in ((0.26, 22.36, 0.150, -1), (0.72, 22.38, 0.170, 1), (0.82, 21.82, 0.185, 1), (0.78, 21.36, 0.190, -1), (0.42, 21.34, 0.125, 1), (0.17, 20.96, 0.135, -1)):
            chiocciola(SF, X(x), z, r, w - 0.02, w + 0.150, q * s, 1.6, 0.28)
        nastro(LE, L([(0.04, 22.24), (0.22, 22.22), (0.42, 22.30), (0.55, 22.50), (0.74, 22.55)]), 0.070, w - 0.02, w + 0.130)
        nastro(LE, L([(0.42, 22.10), (0.60, 22.02), (0.80, 22.02), (0.98, 21.90)]), 0.065, w - 0.02, w + 0.130)
        nastro(LE, L([(0.98, 21.72), (0.86, 21.62), (0.66, 21.58), (0.52, 21.48)]), 0.070, w - 0.02, w + 0.130)
        nastro(LE, L([(0.96, 21.30), (0.80, 21.16), (0.56, 21.14), (0.46, 20.98), (0.30, 20.86)]), 0.070, w - 0.02, w + 0.130)
        nastro(LE, L([(0.50, 21.95), (0.44, 21.72), (0.50, 21.55), (0.40, 21.48)]), 0.060, w - 0.02, w + 0.140)
        for a, z, tx, tz in ((0.52, 22.62, 0.3, 1), (0.92, 22.52, 1, 0.4), (1.02, 21.98, 1, 0.5), (1.02, 21.20, 1, -0.5), (0.58, 20.96, 0.8, -0.6), (0.10, 22.52, 0, 1)):
            scaglia(SF, X(a), z, q * tx, tz, 0.110, 0.150, w + 0.02, 0.070)
        lontana(CO, [(X(0.05), 22.56), (X(0.90), 22.58), (X(1.02), 21.95), (X(0.90), 21.62), (X(0.98), 21.20), (X(0.50), 21.05), (X(0.10), 20.82)][::q], w, w + 0.11)
        # i nastri sotto la corona
        nastro(LE, L([(0.60, 22.98), (0.48, 22.84), (0.40, 22.68), (0.28, 22.72), (0.30, 22.90)]), 0.080, w - 0.02, w + 0.150)
    # corona sporgente: calotta, cerchio e punte
    pl = [(c + 0.74 * math.cos(a), w + 0.40 * math.sin(a)) for a in (math.pi * (1 - k / 12) for k in range(13))]
    corsa(CO, pl, [(-0.30, 22.88), (-0.08, 22.98), (0.0, 23.03), (0.0, 23.09), (-0.03, 23.10)], -0.05)
    lastra(CO, [(c + 0.72 * math.cos(a), w + 0.38 * math.sin(a)) for a in (math.pi * (1 - k / 12) for k in range(13))][::-1], 22.98, 23.10)
    for k in range(11):
        a = math.pi * (k + 0.5) / 11
        x, d = c + 0.70 * math.cos(a), w + 0.37 * math.sin(a)
        tube(SF, (x, 23.08, d), (c + 0.60 * math.cos(a), 23.32, w + 0.30 * math.sin(a)), 0.050, 0.022, 5)
        if k % 2 == 0:
            balla(SP, c + 0.60 * math.cos(a), 23.36, w + 0.31 * math.sin(a), 0.042, 6)
    lontana(CO, [(c - 0.74, 23.0), (c + 0.74, 23.0), (c + 0.60, 23.36), (c - 0.60, 23.36)], w, w + 0.33)
    posa(SF, D["rosa"], c, 22.80, w + 0.02, 0.20)
    kit.inscription("1724", c - 0.29, c + 0.29, 20.66, 0.20, w + 0.012, SO)
    # quattro fregetti negli angoli del pannello
    for q in LAT:
        for z, v in ((23.22, 1), (19.96, -1)):
            x = q * 2.44
            for e in LAT:
                for f in LAT:
                    chiocciola(SF, x + e * 0.075, z + f * 0.085, 0.080, w - 0.02, w + 0.055, e * f, 1.4, 0.34)
            balla(SF, x, z, w + 0.045, 0.045, 6)
            posa(SF, D["acantino"], x, z - v * 0.05, w + 0.02, 0.10, 1, kz=0.26, giro=0.0 if v < 0 else math.pi)
            lontana(CO, rett(x - 0.15, x + 0.15, z - 0.17, z + 0.17), w, w + 0.04, False)


# ---- capitelli ----------------------------------------------------------------------------------------------------------------------
def mezzo_capitello(D, a, b, d, z0, z1, alto=False):
    """capitello della striscia stretta accanto alla lesena: foglie una sull'altra, in quello alto una foglia lunga con la voluta."""
    c, H = (a + b) / 2, z1 - z0
    kit.wedge(CO, a, b, [(d - 0.2, z0), (d + 0.008, z0), (d + 0.035, z0 + 0.6 * H), (d + 0.075, z1 - 0.09 * H), (d - 0.2, z1 - 0.09 * H)])
    box(CO, a - 0.02, b + 0.02, z1 - 0.09 * H, z1, d - 0.2, d + 0.115)
    box(CF, a - 0.01, b + 0.01, z0 - 0.02, z0 + 0.05, d - 0.2, d + 0.028)
    if alto:
        posa(SF, D["acantino"], c, z0 + 0.04 * H, d + 0.01, 0.34, 1, kz=0.36 * H)
        posa(SF, D["acantino"], c, z0 + 0.10 * H, d + 0.03, 0.32, 1, kz=0.56 * H)
        for q in LAT:
            chiocciola(SF, c + q * 0.10, z1 - 0.20 * H, 0.10 * H, d, d + 0.115, q, 1.3, 0.34)
    else:
        for k in range(4):
            posa(SF, D["acantino"], c + (0.02 if k % 2 else -0.02), z0 + (0.03 + 0.225 * k) * H, d + 0.008 + 0.016 * k, 0.27, 1, kz=0.25 * H, giro=0.25 if k % 2 else -0.25)


def capitello(D, c, w, d, z0, z1, alto):
    """capitello della lesena, largo w alla base: in basso volute grandi, steli arricciati e mascherone; in alto corinzio con due file di foglie."""
    H, m = z1 - z0, w / 2
    kit.wedge(CO, c - m, c + m, [(d - 0.2, z0), (d + 0.01, z0), (d + 0.04, z0 + 0.55 * H), (d + 0.10, z1 - 0.10 * H), (d - 0.2, z1 - 0.10 * H)])
    box(CF, c - m - 0.02, c + m + 0.02, z0 - 0.025, z0 + 0.05, d - 0.2, d + 0.035)
    # abaco: tavola coi lati incavati, a due gradini
    for k, (za, zb) in enumerate(((z1 - 0.115 * H, z1 - 0.045 * H), (z1 - 0.045 * H, z1))):
        e = 0.025 * k
        fronte = [(c + (m + 0.17 + e) * t, d + 0.12 + e + 0.13 * t * t) for t in (-1, -0.8, -0.55, -0.28, 0, 0.28, 0.55, 0.8, 1)]
        lastra(CO if k else CF, [(c - m - 0.05 - e, d - 0.2)] + [(c - m - 0.17 - e, d + 0.16)] + fronte + [(c + m + 0.17 + e, d + 0.16), (c + m + 0.05 + e, d - 0.2)], za, zb)
    for q in LAT:
        if alto:
            posa(SF, D["acanto"], c + q * 0.17 * w / 0.8, z0 + 0.03 * H, d + 0.015, 0.30, 1, kz=0.36 * H)
            posa(SF, D["acanto"], c + q * (m - 0.015), z0 + 0.03 * H, d + 0.030, 0.33, 1, kz=0.60 * H, giro=-q * 0.06)
            chiocciola(SF, c + q * (m - 0.03), z1 - 0.235 * H, 0.112 * H, d + 0.03, d + 0.20, q, 1.6, 0.30)
            nastro(SF, curvo([(c + q * 0.02, z0 + 0.48 * H), (c + q * 0.10, z0 + 0.64 * H), (c + q * (m - 0.13), z0 + 0.72 * H), (c + q * (m - 0.05), z0 + 0.86 * H)], 3), [0.03, 0.035, 0.04, 0.045, 0.05, 0.05, 0.05, 0.045, 0.04, 0.035], d + 0.02, d + 0.13)
        else:
            chiocciola(SF, c + q * (m - 0.02), z1 - 0.40 * H, 0.185, d + 0.02, d + 0.17, q, 1.7, 0.30)
            posa(SF, D["acanto"], c + q * (m - 0.05), z0 + 0.03 * H, d + 0.030, 0.35, 1, kz=0.44 * H)
            gambo = curvo([(c + q * 0.02, z0 + 0.05 * H), (c + q * 0.10, z0 + 0.24 * H), (c + q * 0.21, z0 + 0.40 * H), (c + q * 0.16, z0 + 0.52 * H)], 3)
            nastro(SF, gambo, [0.035, 0.035, 0.04, 0.045, 0.045, 0.045, 0.045, 0.04, 0.035, 0.03], d + 0.01, d + 0.09)
            nastro(SF, curvo([(c + q * 0.04, z0 + 0.10 * H), (c + q * 0.07, z0 + 0.22 * H), (c + q * 0.14, z0 + 0.25 * H), (c + q * 0.12, z0 + 0.17 * H)], 2), 0.032, d + 0.01, d + 0.08)
            chiocciola(SF, c + q * 0.085, z1 - 0.10 * H, 0.075, d + 0.05, d + 0.20, -q, 1.4, 0.34)
    if alto:
        posa(SF, D["acanto"], c, z0 + 0.36 * H, d + 0.03, 0.22, 1, kz=0.26 * H)
        posa(SF, D["cespo"], c, z1 - 0.17 * H, d + 0.12, 1.05)
    else:
        posa(SF, D["cespo"], c, z0 + 0.62 * H, d + 0.05, 1.15, 1, giro=math.pi)
        posa(SF, D["rosa"], c, z0 + 0.72 * H, d + 0.08, 0.26)


def capitelli(D):
    for m, z0, z1, alto in ((M1, 7.77, 8.87, False), (M2, 16.08, 17.13, True)):
        x0, x1, x2, x3 = m[0][0], m[2][0], m[4][0], m[6][0]
        for s in LAT:
            capitello(D, s * (x1 + x2) / 2, x2 - x1, m[3][1], z0, z1, alto)
            for a, b in ((x0, x1 - 0.02), (x2 + 0.02, x3)):
                mezzo_capitello(D, *tra(s, a, b), m[1][1], z0, z1, alto)
            # lo stesso capitello gira sul fianco
            prima = volto(s * x3, 0, s * math.pi / 2)
            dd = m[-1][1]
            a, b = (dd + 0.02, 0.0) if s < 0 else (0.0, -dd - 0.02)
            for k in range(2):
                t = a + (b - a) * (k + 0.5) / 2
                mezzo_capitello(D, t - (b - a) / 4 + 0.03, t + (b - a) / 4 - 0.03, 0.0, z0, z1, alto)
            kit.frame[:] = prima


# ---- fianchi, retro, tetti ----------------------------------------------------------------------------------------------------------
def pluviale(x, z0, z1, d=0.0):
    """tubo di lamiera scura con l'imbuto in cima (sul piano del fianco)."""
    box(PL, x - 0.055, x + 0.055, z0, z1 - 0.30, d - 0.02, d + 0.115)
    kit.wedge(PL, x - 0.06, x + 0.06, [(d - 0.02, z1 - 0.32), (d + 0.12, z1 - 0.32), (d + 0.24, z1 - 0.06), (d + 0.24, z1), (d - 0.02, z1)])
    prisma(PL, [(x - 0.06, z1 - 0.32), (x + 0.06, z1 - 0.32), (x + 0.21, z1 - 0.06), (x + 0.21, z1), (x - 0.21, z1), (x - 0.21, z1 - 0.06)], d - 0.01, d + 0.20)
    for z in np.arange(z0 + 1.2, z1 - 0.6, 2.4):
        box(PL, x - 0.075, x + 0.075, z, z + 0.05, d - 0.02, d + 0.13)


GRONDA = [(0.0, -0.62), (0.03, -0.60), (0.05, -0.50), (0.05, -0.44), (0.10, -0.38), (0.12, -0.30), (0.12, -0.24), (0.26, -0.16), (0.28, -0.10), (0.28, -0.02), (0.0, 0.0)]


def gronda(mat, pl, z, k=1.0):
    corsa(mat, pl, [(o * k, z + h * k) for o, h in GRONDA], -0.3)
    corsa(SP, pl, [(0.27 * k, z - 0.06 * k), (0.295 * k, z - 0.05 * k), (0.292 * k, z + 0.015), (0.0, z + 0.05)], -0.3)


def fianco(D):
    s6 = -NX
    # muro alto della navata, con le due finestre strombate
    prima = volto(s6, 0, -math.pi / 2)
    fin = [(arcata(c, 11.9, 15.4, 1.0, 12, 0.5), None) for c in (-11.0, -17.4)]
    solido(IN, rett(-25.3, -1.05, 8.4, 19.6), fin, -1.0, 0.0)
    for c in (-11.0, -17.4):
        # strombo: il vetro è più stretto del vano di fuori
        solido(IN, arcata(c, 11.88, 15.4, 1.02, 12, 0.52), [(arcata(c, 12.3, 14.7, 0.62, 10, 0.40), None)], -0.85, -0.62)
        prisma(VT, arcata(c, 12.2, 14.7, 0.66, 10, 0.42), -0.80, -0.76)
        for a in (-0.21, 0.21):
            box(FE, c + a - 0.015, c + a + 0.015, 12.3, 15.05, -0.77, -0.735)
        for z in (12.9, 13.5, 14.1, 14.7):
            box(FE, c - 0.62, c + 0.62, z - 0.015, z + 0.015, -0.77, -0.735)
        box(CO, c - 1.06, c + 1.06, 11.82, 11.90, -0.6, 0.035)
    for d in (-7.6, -14.2, -22.0):
        pluviale(d, 8.7, 18.9)
    kit.frame[:] = prima
    gronda(CO, [(s6, -25.3), (s6, -1.05)], 20.0)
    box(IN, s6, s6 + 0.6, 19.4, 19.9, -25.3, -1.05)
    tube(PL, (s6 + 0.1, 19.45, -1.35), (s6 - 1.35, 18.9, -1.35), 0.09, 0.11, 7)
    # muro basso delle cappelle, col tettuccio
    prima = volto(FX, 0, -math.pi / 2)
    box(IN, -25.25, -1.40, -1.6, 8.40, -1.1, 0.0)
    for a, b in ((-8.2, -7.1), (-14.3, -13.3), (-20.3, -19.8)):
        box(IN, a, b, -1.6, 8.38, -0.1, 0.045)
    corsa(CO, [(-25.25, 0.0), (-1.40, 0.0)], [(0.0, 8.36), (0.05, 8.40), (0.08, 8.48), (0.12, 8.52), (0.12, 8.60), (0.0, 8.64)], -0.2)
    corsa(SP, [(-25.25, 0.0), (-1.40, 0.0)], [(0.115, 8.58), (0.135, 8.60), (0.0, 8.68)], -0.2)
    kit.wedge(TG, -25.25, -1.40, [(-1.2, 8.4), (0.10, 8.4), (0.10, 8.62), (-1.05, 9.02), (-1.2, 9.02)])
    for d in (-6.6, -15.0):
        pluviale(d, 0.3, 8.2)
    # zoccolo scuro d'umido
    striscia(IC, -25.2, -1.45, -1.6, 0.75, 0.006)
    for a, b in ((-8.2, -7.1), (-14.3, -13.3), (-20.3, -19.8)):
        striscia(IC, a - 0.004, b + 0.004, -1.6, 0.72, 0.051)
    # la porticina murata
    box(IC, -23.05, -21.25, -1.6, 3.0, -0.1, 0.012)
    anello(LE, rett(-22.95, -21.35, -2.0, 2.92), rett(-23.25, -21.05, -2.3, 3.22), [(0, -0.05), (0, 0.03), (0.3, 0.05), (0.35, 0.075), (0.85, 0.08), (1, 0.06), (1, -0.05)])
    box(LE, -23.40, -20.90, 3.20, 3.62, -0.05, 0.07)
    corsa(CO, [(-23.45, -0.05), (-23.45, 0.08), (-20.85, 0.08), (-20.85, -0.05)], [(0.0, 3.58), (0.03, 3.62), (0.06, 3.72), (0.20, 3.76), (0.22, 3.86), (0.0, 3.92)], -0.1)
    corsa(SP, [(-23.45, -0.05), (-23.45, 0.08), (-20.85, 0.08), (-20.85, -0.05)], [(0.215, 3.85), (0.235, 3.865), (0.0, 3.955)], -0.1)
    # testata del transetto e coro, più in fuori di un palmo
    box(IN, -27.40, -25.20, -2.3, 20.0, -1.2, 0.03)
    for a, b in ((-25.95, -25.20), (-27.40, -26.55)):
        box(IN, a, b, -2.3, 20.0, -1.0, 0.13)
    striscia(IC, -25.95, -25.20, -2.3, 0.7, 0.136)
    striscia(IC, -27.40, -26.55, -2.3, 0.7, 0.136)
    box(IN, FONDO, -27.35, -2.6, 16.4, -1.2, 0.0)
    box(IN, FONDO, FONDO + 0.95, -2.6, 16.4, -1.0, 0.09)
    striscia(IC, FONDO + 0.95, -27.40, -2.6, 0.5, 0.006)
    pluviale(FONDO + 1.45, 0.0, 16.0)
    kit.frame[:] = prima
    gronda(CO, [(NX, -27.45), (FX - 0.03, -27.45), (FX - 0.03, -25.15), (s6 + 0.3, -25.15)], 20.6)
    gronda(CO, [(NX, FONDO), (FX, FONDO), (FX, -27.3)], 17.0)


def striscia(mat, x0, x1, z0, z1, d):
    """velo di colore appoggiato al muro, col bordo mosso in alto."""
    n = max(2, round((x1 - x0) / 0.35))
    xs = np.linspace(x0, x1, n + 1)
    h = z1 + RNG.uniform(-0.10, 0.10, n + 1) * min(1, (z1 - z0) / 2)
    v = [kit.P(x, z0, d) for x in xs] + [kit.P(x, q, d) for x, q in zip(xs, h)]
    kit.add(mat, v, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)])


def corpi():
    """quello che dalla piazza si vede poco: lato del convento, retro (stimato: liscio) e tetti (dalle ortofoto)."""
    # lato destro: sopra le stanze del convento sbuca la navata
    prima = volto(NX, 0, math.pi / 2)
    box(IN, 1.05, 25.3, 8.4, 19.6, -0.9, 0.0)
    for d in (7.6, 14.2, 22.0):
        pluviale(d, 14.4, 18.9)
    kit.frame[:] = prima
    gronda(CO, [(NX, -1.05), (NX, -25.3)], 20.0)
    box(IN, NX - 0.6, NX, 19.4, 19.9, -25.3, -1.05)
    lastra(IN, [(6.35, -27.4), (6.35, -1.42), (7.15, -1.42), (7.62, -1.3), (7.70, -27.4)], -1.0, 14.35)
    lastra(TG, [(6.35, -27.35), (6.35, -1.42), (7.68, -1.42), (7.72, -27.35)], 14.3, 14.45)
    box(IN, 6.0, 7.45, -1.0, 20.0, -27.40, -25.2)
    lastra(IN, [(6.0, FONDO), (6.0, -27.35), (7.42, -27.35), (7.42, FONDO)], -2.6, 16.4)
    gronda(CO, [(7.42, -27.3), (7.42, FONDO)], 17.0)
    gronda(CO, [(NX - 0.4, -25.15), (7.45, -25.15), (7.45, -27.45)], 20.6)
    # retro
    prima = volto(0, FONDO, math.pi)
    box(IN, -7.42, 7.42, -2.6, 16.4, -0.9, 0.0)
    for s in LAT:
        box(IN, *tra(s, 6.47, 7.42), -2.6, 16.4, -0.5, 0.09)
    striscia(IC, -6.47, 6.47, -2.6, 0.3, 0.006)
    kit.frame[:] = prima
    gronda(CO, [(7.42, FONDO), (FX, FONDO)], 17.0)
    prima = volto(0, -27.40, math.pi)
    box(IN, -7.45, 7.45, 16.0, 20.0, -0.8, 0.0)
    kit.frame[:] = prima
    # tetti: navata a due falde basse, transetto e coro
    for z0, z1, d0, d1, w in ((19.96, 21.15, -25.4, -0.9, NX + 0.12), (20.56, 21.75, -27.5, -25.1, 7.55), (16.96, 18.3, FONDO - 0.1, -27.3, 7.52)):
        prisma(TG, [(-w, z0 - 0.03), (w, z0 - 0.03), (w, z0), (0, z1), (-w, z0)], d0, d1)
    box(MA, -4.0, 4.0, 18.5, 21.0, -1.1, -0.9)
    box(IN, -7.42, 7.42, 19.6, 20.52, -27.3, -25.12)


# ---- sagrato ------------------------------------------------------------------------------------------------------------------------
SAGR = [(-17.0, -38.0), (-16.0, -26.8), (-15.75, -19.0), (-15.6, -12.0), (-15.2, -4.0), (-14.7, 2.4), (-14.1, 6.4), (-12.9, 10.1), (-11.2, 12.4), (-9.1, 14.4), (-7.2, 15.7), (-5.1, 16.7), (-3.4, 17.25), (-1.8, 17.6), (1.0, 17.8), (4.10, 17.9)]
CORD = [0.44, 0.36, 0.28, 0.20, 0.12, 0.05, 0.0, -0.03, -0.05, -0.05, -0.05, -0.05, -0.05, -0.05, -0.05, -0.05]
SPESSO = 0.42


def lungo_muro(mat, fuori, dentro, basso, alto):
    """muro che segue una linea spezzata, con la cima che sale e scende."""
    n = len(fuori)
    v = [kit.P(x, z, d) for (x, d), z in zip(fuori, basso)] + [kit.P(x, z, d) for (x, d), z in zip(fuori, alto)] + [kit.P(x, z, d) for (x, d), z in zip(dentro, alto)] + [kit.P(x, z, d) for (x, d), z in zip(dentro, basso)]
    f = []
    for i in range(n - 1):
        f += [[i, i + 1, n + i + 1, n + i], [n + i, n + i + 1, 2 * n + i + 1, 2 * n + i], [2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i]]
    f += [[0, n, 2 * n, 3 * n], [n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1]]
    kit.add(mat, v, f)


def ringhiera(pl, zs, h, grossa=False, palo=2.1, passo=0.135, anelli=False):
    """sbarre tonde fra due correnti lungo la linea pl; zs = quota del piede punto per punto."""
    for (p, z0), (q, z1) in zip(zip(pl, zs), zip(pl[1:], zs[1:])):
        L = math.dist(p, q)
        at = lambda t, z: ((p[0] + (q[0] - p[0]) * t / L), z0 + (z1 - z0) * t / L + z, p[1] + (q[1] - p[1]) * t / L)
        r = 0.045 if grossa else 0.018
        tube(FE, at(0, h - r), at(L, h - r), r, r, 4)
        tube(FE, at(0, 0.09), at(L, 0.09), 0.016 if not grossa else 0.03, 0.016 if not grossa else 0.03, 4)
        n = max(1, round(L / passo))
        for k in range(n):
            t = (k + 0.5) * L / n
            tube(FE, at(t, 0.08), at(t, h - 0.02), 0.0085, 0.0085, 3)
            if anelli:                                     # i ricciolini sotto il corrente
                a, b = at(t - 0.030, h - 0.065), at(t + 0.030, h - 0.065)
                tube(FE, a, b, 0.016, 0.016, 4)
        m = max(1, round(L / palo))
        for k in range(m):
            tube(FE, at(k * L / m, -0.05), at(k * L / m, h + 0.02), 0.028, 0.028, 4)
    x, d = pl[-1]
    tube(FE, (x, zs[-1] - 0.05, d), (x, zs[-1] + h + 0.02, d), 0.028, 0.028, 4)


def sagrato():
    dentro = scultura.scosta(SAGR, -SPESSO)
    fuori = scultura.scosta(SAGR, 0.05)
    asse_ = scultura.scosta(SAGR, -0.20)
    lungo_muro(BG, SAGR, dentro, [-3.4] * len(SAGR), [z - 0.27 for z in CORD])
    lungo_muro(CR, fuori, scultura.scosta(SAGR, -SPESSO - 0.02), [z - 0.30 for z in CORD], CORD)
    ringhiera(asse_[:7], CORD[:7], 1.02)
    ringhiera(asse_[6:], CORD[6:], 0.98, anelli=True)
    # i due pilastrini tozzi dell'ingresso, col cappello a piramide (posizione stimata: sul lato destro)
    for d in (14.55, 10.75):
        box(CR, 4.02, 4.68, -0.9, 0.12, d - 0.33, d + 0.33)
        corsa(CR, [(4.02, d - 0.33), (4.02, d + 0.33), (4.68, d + 0.33), (4.68, d - 0.33), (4.02, d - 0.33)], [(0.0, 0.05), (0.04, 0.07), (0.09, 0.13), (0.09, 0.20), (0.0, 0.22)], -0.2)
        v = [kit.P(4.35 + a * 0.40, 0.20, d + b * 0.40) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(4.35, 0.46, d)]
        kit.add(CR, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
    ringhiera([(4.10, 17.55), (4.35, 14.95)], [-0.05, -0.05], 0.90)
    ringhiera([(4.38, 10.35), (4.62, 7.70), (7.50, 4.95)], [-0.02, -0.02, -0.02], 0.98, grossa=True)
    # i due battenti aperti verso il muro
    for d, e in ((14.18, 13.6), (11.12, 11.7)):
        ringhiera([(4.20, d), (2.75, e)], [0.02, 0.02], 0.86, passo=0.12)
    box(CR, 4.00, 4.42, -0.8, -0.005, 17.9 - 3.0, 17.85)
    lastra(CR, [(4.20, 5.0), (4.20, 10.4), (4.56, 10.4), (4.80, 7.80), (7.60, 5.10), (7.60, 4.80)], -0.8, -0.012)
    # piani: la lisca bianca, il cemento a quadretti, il marciapiede e la terra lungo il fianco
    lastra(PB, [(-7.55, -0.05), (-7.55, 5.20), (7.45, 5.20), (7.45, -0.05)], -0.8, 0.0)
    pd = scultura.scosta(SAGR, -SPESSO + 0.05)
    lastra(CE, [(-13.95, 5.15)] + pd[7:-1] + [(4.05, 17.50), (4.30, 14.5), (4.30, 10.6), (4.45, 7.60), (7.0, 5.15)], -0.8, -0.012)
    lastra(CE, [(-13.6, -1.2), (-14.32, 2.4), (-13.98, 5.18), (-7.5, 5.18), (-7.5, -1.2)], -0.8, -0.014)
    lastra(CE, [(FX - 1.45, -37.5), (FX - 1.45, -1.15), (FX + 0.1, -1.15), (FX + 0.1, -33.9), (7.4, -33.9), (7.4, -37.5)], -2.8, -0.016)
    lastra(TE, [(-16.50, -37.6), (-15.62, -26.8), (-15.22, -12.0), (-14.84, -4.0), (-14.60, -1.15), (FX - 1.40, -1.15), (FX - 1.40, -37.6)], -2.8, 0.03)
    lastra(BG, [(-17.0, -38.0), (-17.0, -37.55), (7.4, -37.55), (7.4, -38.0)], -3.4, 0.45)
    corsa(CR, [(FX - 1.38, -37.5), (FX - 1.38, -1.15)][::-1], [(0.0, -0.3), (0.0, 0.10), (0.0, 0.12)], -0.12)
    # rosa dei venti intarsiata davanti alla porta
    for k in range(8):
        a, L = k * math.pi / 4, 0.42 if k % 2 == 0 else 0.26
        x, d = 0.17 + 0.05 * math.cos(a), 2.87 + 0.05 * math.sin(a)
        p = [(x - 0.028 * math.sin(a), d + 0.028 * math.cos(a)), (0.17 + L * math.cos(a), 2.87 + L * math.sin(a)), (x + 0.028 * math.sin(a), d - 0.028 * math.cos(a))]
        kit.add(FI, [kit.P(x_, 0.006, d_) for x_, d_ in p], [[0, 2, 1]])
    # cancelletto grigio fra la chiesa e il giardino
    for x0, x1 in ((-10.9, -7.55), (-14.5, -10.95)):
        for z in (0.10, 1.05):
            box(FE, x0, x1, z, z + 0.08, -1.0, -0.94)
        n = 2
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            box(FE, x - 0.04, x + 0.04, 0.02, 1.13, -1.01, -0.93)
        for k in range(round((x1 - x0) / 0.135)):
            tube(FE, (x0 + 0.07 + k * 0.135, 0.15, -0.97), (x0 + 0.07 + k * 0.135, 1.06, -0.97), 0.009, 0.009, 3)
    # panche di pietra
    for x, d, g in ((-5.0, 14.6, 0.36), (-1.2, 16.2, 0.10), (-11.3, 5.6, 1.15)):
        prima = volto(x, d, g)
        for q in LAT:
            box(CR, q * 0.72 - 0.17, q * 0.72 + 0.17, -0.1, 0.36, -0.20, 0.20)
        corsa(CR, [(-1.15, -0.27), (-1.15, 0.27), (1.15, 0.27), (1.15, -0.27)], [(0.0, 0.34), (0.03, 0.37), (0.03, 0.45), (0.0, 0.47)], -0.3)
        box(CR, -1.15, 1.15, 0.36, 0.468, -0.27, 0.0)
        kit.frame[:] = prima
    # palo verde coi due fari, sul marciapiede fuori dal muro
    tube(PV, (-8.5, -1.3, 15.45), (-8.5, 11.0, 15.45), 0.075, 0.045, 8)
    box(PV, -8.82, -8.18, 10.86, 10.92, 15.41, 15.49)
    box(PV, -8.70, -8.30, 5.38, 5.43, 15.42, 15.48)
    for q in LAT:
        box(FE, *tra(1, -8.5 + q * 0.09, -8.5 + q * 0.50), 10.94, 11.32, 15.18, 15.40)
        box(FE, *tra(1, -8.5 + q * 0.12, -8.5 + q * 0.26), 5.36, 5.52, 15.28, 15.44)


def croce_missione(x=5.05, d=3.85):
    """la croce di ferro del 1935 sul piedistallo di pietra, girata verso l'ingresso."""
    prima = volto(x, d, -0.30)
    corsa(CR, [(-0.62, -0.75), (-0.62, 0.75), (0.62, 0.75), (0.62, -0.75), (-0.62, -0.75)], [(0.0, -0.1), (0.0, 0.20), (-0.04, 0.24), (-0.19, 0.40), (-0.20, 0.42)], -0.3)
    lastra(ZO, [(-0.42, -0.55), (-0.42, 0.55), (0.42, 0.55), (0.42, -0.55)], 0.35, 1.18)
    lastra(UM, [(-0.425, -0.555), (-0.425, 0.555), (0.425, 0.555), (0.425, -0.555)], 0.98, 1.185)
    lastra(CR, [(-0.30, -0.42), (-0.30, 0.42), (0.30, 0.42), (0.30, -0.42)], 1.15, 1.28)
    box(LA, -0.20, 0.20, 0.42, 1.04, 0.5, 0.568)
    for t, z, h, l in (("SACRA MISSIONE", 0.875, 0.042, 0.165), ("MARZO ANNO GIUBILARE", 0.785, 0.034, 0.170), ("1935", 0.705, 0.036, 0.040), ("PRETI DELLA MISSIONE", 0.59, 0.034, 0.165)):
        kit.inscription(t, -l, l, z, h, 0.571, LT)
    box(LT, -0.045, 0.045, 0.650, 0.654, 0.56, 0.571)
    for a, b in ((-0.18, 0.46), (0.18, 0.46), (-0.18, 1.0), (0.18, 1.0)):
        balla(FI, a, b, 0.568, 0.012, 5)
    # palo doppio, bracci a freccia, raggiera
    w, zc = 0.055, 3.55
    for q in LAT:
        box(FI, q * 0.085 - 0.022, q * 0.085 + 0.022, 1.25, zc + 0.85, -0.05, 0.05)
    box(FI, -0.075, 0.075, 1.25, zc + 0.75, -0.012, 0.012)
    for z in (1.6, 2.4, 3.1):
        box(FI, -0.10, 0.10, z, z + 0.05, -0.04, 0.04)
    for q in LAT:
        box(FI, *tra(q, 0.05, 0.62), zc - 0.085, zc + 0.085, -0.045, 0.045)
        for t in LAT:
            box(FI, *tra(q, 0.05, 0.36), *sorted((zc + t * 0.13, zc + t * 0.16)), -0.03, 0.03)
            box(FI, *tra(q, 0.34, 0.37), *sorted((zc + t * 0.08, zc + t * 0.16)), -0.03, 0.03)
    for u, v in ((1, 0), (-1, 0), (0, 1)):
        c = (u * 0.62, zc + v * (0.85 if v else 0))
        p = [(c[0] + v * 0.23 - u * 0.02, c[1] + u * 0.23 - v * 0.02), (c[0] + u * 0.22, c[1] + v * 0.24), (c[0] - v * 0.23 - u * 0.02, c[1] - u * 0.23 - v * 0.02)]
        for a, b in zip(p, p[1:] + p[:1]):
            tube(FI, (a[0], a[1], 0), (b[0], b[1], 0), 0.020, 0.020, 4)
    r = 0.42
    for k in range(24):
        a, b = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        tube(FI, (r * math.cos(a), zc + r * math.sin(a), 0), (r * math.cos(b), zc + r * math.sin(b), 0), 0.018, 0.018, 4)
        if k % 6:
            tube(FI, (r * math.cos(a), zc + r * math.sin(a), 0), ((r + 0.10) * math.cos(a), zc + (r + 0.10) * math.sin(a), 0), 0.018, 0.003, 4)
    kit.frame[:] = prima


def vaso(x, d, k, g, seme, pianta=True, verde=False):
    """vaso ottagonale coi quadrilobi, e la cycas."""
    prima = volto(x, d, g)
    ott = lambda r: [(r * math.cos(math.pi * (0.125 + 0.25 * i)), r * math.sin(math.pi * (0.125 + 0.25 * i))) for i in range(8)]
    prof = [(0.36, 0.05), (0.36, 0.17), (0.335, 0.19), (0.365, 0.24), (0.355, 0.30), (0.29, 0.38), (0.285, 0.44), (0.40, 0.53), (0.42, 0.54), (0.42, 0.565), (0.385, 0.575), (0.385, 0.80), (0.41, 0.82), (0.43, 0.84), (0.43, 0.875), (0.36, 0.875), (0.35, 0.80)]
    v, f = [], []
    for r, z in prof:
        v += [kit.P(a * k, z * k, b * k) for a, b in ott(r)]
    for i in range(len(prof) - 1):
        f += [[8 * i + j, 8 * i + 8 + j, 8 * i + 8 + (j + 1) % 8, 8 * i + (j + 1) % 8] for j in range(8)]
    kit.add(CI, v, f)
    kit.add(TE, [kit.P(a * k, 0.82 * k, b * k) for a, b in ott(0.37)], [list(range(8))[::-1]])
    for q in LAT:
        box(CR, *tra(q, 0.12 * k, 0.30 * k), 0.0, 0.06 * k, -0.2 * k, 0.2 * k)
    for i in range(8):                                     # quadrilobo su ogni faccia
        a = math.pi / 4 * i
        ap = 0.385 * k * math.cos(math.pi / 8)
        pr = volto(ap * math.sin(a), ap * math.cos(a), a)
        for u, w in ((0.036, 0), (-0.036, 0), (0, 0.036), (0, -0.036)):
            nastro(CI, [(k * (u + 0.034 * math.cos(b)), k * (0.688 + w + 0.034 * math.sin(b))) for b in (math.atan2(w, u) - 1.9 + 3.8 * t / 5 for t in range(6))], 0.011 * k, -0.01, 0.010)
        kit.frame[:] = pr
    if pianta:
        cycas(k, seme)
    if verde:                                              # il ciuffo che trabocca da un lato
        rng = random.Random(seme)
        for _ in range(26):
            a, z = rng.uniform(2.2, 4.3), rng.uniform(0.45, 0.95)
            r = 0.46 + 0.10 * math.sin((z - 0.45) * 5)
            balla(VS, r * k * math.cos(a), z * k, 0.36 * k * math.sin(a), 0.085, 5)
    kit.frame[:] = prima


def cycas(k, seme):
    """fusto squamato e corona di foglie a pettine arcuate."""
    rng = random.Random(seme)
    lathe(TR, 0, 0, 0.80 * k, [(0.0, 0.10)] + [(0.035 * i, 0.105 + 0.014 * (i % 2)) for i in range(1, 11)] + [(0.40, 0.06)], seg=9)
    z0 = 0.80 * k + 0.36
    for i in range(17):
        a = i * 2.39996
        su = 0.95 - 0.055 * i + rng.uniform(-0.06, 0.06)    # angolo di partenza: le prime dritte, le ultime coricate
        L = 0.62 + 0.10 * rng.random()
        punti, x, z, an = [], 0.03, z0, su * 1.35
        for t in range(8):
            punti.append((x, z))
            x, z, an = x + L / 7 * math.cos(an), z + L / 7 * math.sin(an), an - 0.17
        ca, sa = math.cos(a), math.sin(a)
        v = []
        for t, (x, z) in enumerate(punti):
            w = (0.03, 0.085, 0.115, 0.125, 0.12, 0.105, 0.075, 0.015)[t]
            for q, giu in ((-1, 0.35), (0, 0.0), (1, 0.35)):
                v.append(kit.P(x * ca - q * w * sa, z + giu * w * 0.6 * abs(q), x * sa + q * w * ca))
        f = []
        for t in range(7):
            for q in range(2):
                b = 3 * t + q
                f.append([b, b + 1, b + 4, b + 3])
        kit.add(VS, v, f + [g[::-1] for g in f])


def lampioncini():
    """due bracci di ferro col globo giallo ai lati del portale."""
    for x, z, d in ((-2.02, 4.82, 0.58), (2.42, 4.80, 0.60)):
        kit.ball(GL, x, z, d, 0.165, 14)
        lathe(FE, x, d, z - 0.32, [(0.0, 0.02), (0.05, 0.05), (0.09, 0.10), (0.13, 0.14), (0.16, 0.13), (0.18, 0.09)], seg=10)
        for k in range(10):
            a = 2 * math.pi * k / 10
            balla(FE, x + 0.135 * math.cos(a), z - 0.18, d + 0.135 * math.sin(a), 0.020, 4)
        for z0, z1 in ((z + 0.15, z + 0.62), (z - 0.85, z - 0.30)):
            box(FE, x - 0.014, x + 0.014, z0, z1, d - 0.012, d + 0.012)
        for a in (0.28, 0.52, -0.44, -0.80):
            box(FE, x - 0.055, x + 0.055, z + a, z + a + 0.012, d - 0.012, d + 0.012)
        lontana(FE, rett(x - 0.05, x + 0.05, z - 0.8, z + 0.6), d - 0.02, d + 0.02)
        # il braccio che torna al muro, con un ricciolo
        prima = volto(x, 0, math.pi / 2)
        for p in ([(0.0, z - 0.50), (-0.20, z - 0.40), (-0.42, z - 0.42), (-d, z - 0.34)], [(0.0, z - 0.70), (-0.16, z - 0.76), (-0.30, z - 0.62), (-0.22, z - 0.52)], [(0.0, z + 0.36), (-0.25, z + 0.46), (-0.48, z + 0.36), (-d, z + 0.30)]):
            nastro(FE, curvo([(a, b) for a, b in p], 3), 0.022, -0.010, 0.010)
        box(FE, -0.03, 0.0, z - 0.85, z + 0.55, -0.02, 0.02)
        kit.frame[:] = prima


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        a, b = OP - VANO, OP + VANO
        for x0, x1 in ((-7.2, a), (b, 7.2)):
            box(MU, x0, x1, -1.0, 18.9, -1.45, 0.05)
        box(MU, a, b, ZV, 18.9, -1.45, 0.05)
        box(PO, a, b, 0.0, ZV, -1.0, -0.62)
        box(CR, a, b, -0.4, 0.11, -1.2, 0.0)
        for s in LAT:
            box(LE, *tra(1, OP + s * VANO, OP + s * 1.80), -0.5, 5.7, -0.1, 0.17)
            box(LE, *tra(s, 5.40, 7.25), -0.5, 0.9, -1.4, 0.12)
            box(CO, *tra(s, 6.0, 7.1), 18.9, 21.0, -1.0, 0.0)
        box(CO, OP - 2.2, OP + 2.2, 5.5, 5.85, -0.1, 0.38)
        box(CO, -7.9, 7.9, 10.5, 10.95, -1.5, 0.75)
        box(CO, -7.6, 7.6, 18.5, 19.0, -1.2, 0.55)
        box(MA, -4.1, 4.1, 18.9, 24.1, -0.95, 0.0)
        lastra(IN, [(FX, FONDO), (FX, -1.4), (7.65, -1.4), (7.65, -27.4), (7.42, FONDO)], -2.6, 8.65)
        box(IN, -NX, NX, 8.6, 20.0, -25.3, -1.05)
        box(IN, FX, 7.45, 8.6, 20.6, -27.4, -25.2)
        box(IN, FX, 7.42, 8.6, 17.0, FONDO, -27.3)
        for z0, z1, d0, d1, w in ((19.9, 21.15, -25.4, -0.9, NX + 0.12), (20.5, 21.75, -27.5, -25.1, 7.55), (16.9, 18.3, FONDO, -27.3, 7.52)):
            prisma(TG, [(-w, z0 - 0.25), (w, z0 - 0.25), (w, z0), (0, z1), (-w, z0)], d0, d1)
        # sagrato: i piani, il muro, la ringhiera come lastra sottile
        lastra(PB, [(-7.55, -0.05), (-7.55, 5.20), (7.45, 5.20), (7.45, -0.05)], -0.8, 0.0)
        pd = scultura.scosta(SAGR, -SPESSO + 0.05)
        lastra(CE, [(-13.95, 5.15)] + pd[7:-1] + [(4.05, 17.50), (4.30, 14.5), (4.30, 10.6), (4.45, 7.60), (7.0, 5.15)], -0.8, -0.012)
        lastra(CE, [(-13.6, -1.2), (-14.32, 2.4), (-13.98, 5.18), (-7.5, 5.18), (-7.5, -1.2)], -0.8, -0.014)
        lastra(TE, [(-16.50, -37.6), (-15.62, -26.8), (-15.22, -12.0), (-14.84, -4.0), (-14.60, -1.15), (FX + 0.05, -1.15), (FX + 0.05, -33.95), (7.4, -33.95), (7.4, -37.6)], -2.8, 0.03)
        lungo_muro(BG, SAGR, scultura.scosta(SAGR, -SPESSO), [-3.4] * len(SAGR), CORD)
        lungo_muro(FE, scultura.scosta(SAGR, -0.17), scultura.scosta(SAGR, -0.23), [z - 0.1 for z in CORD], [z + 1.0 for z in CORD])
        lastra(BG, [(-17.0, -38.0), (-17.0, -37.55), (7.4, -37.55), (7.4, -38.0)], -3.4, 1.4)
        for p, q in (((4.10, 17.7), (4.35, 14.6)), ((4.38, 10.7), (4.62, 7.70)), ((4.62, 7.70), (7.50, 4.95)), ((-14.6, -0.97), (-7.45, -0.97)), ((4.20, 14.18), (2.75, 13.6)), ((4.20, 11.12), (2.75, 11.7))):
            L = math.dist(p, q)
            n = ((q[1] - p[1]) / L * 0.03, -(q[0] - p[0]) / L * 0.03)
            lastra(FE, [(p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1]), (q[0] - n[0], q[1] - n[1]), (p[0] - n[0], p[1] - n[1])], -0.5, 0.95)
        box(CR, 4.00, 4.42, -0.8, -0.005, 14.9, 17.85)
        lastra(CR, [(4.20, 5.0), (4.20, 10.4), (4.56, 10.4), (4.80, 7.80), (7.60, 5.10), (7.60, 4.80)], -0.8, -0.012)
        for d in (14.55, 10.75):
            box(CR, 3.95, 4.75, -0.9, 0.35, d - 0.4, d + 0.4)
        for x, d, g in ((-5.0, 14.6, 0.36), (-1.2, 16.2, 0.10), (-11.3, 5.6, 1.15)):
            prima = volto(x, d, g)
            box(CR, -1.18, 1.18, -0.1, 0.47, -0.3, 0.3)
            kit.frame[:] = prima
        prima = volto(5.05, 3.85, -0.30)
        box(CR, -0.62, 0.62, -0.1, 0.30, -0.75, 0.75)
        box(ZO, -0.42, 0.42, 0.2, 1.25, -0.55, 0.55)
        box(FI, -0.10, 0.10, 1.2, 4.4, -0.05, 0.05)
        kit.frame[:] = prima
        for x, d, k, *_ in VASI:
            box(CI, x - 0.38 * k, x + 0.38 * k, 0.0, 0.87 * k, d - 0.38 * k, d + 0.38 * k)
        box(PV, -8.57, -8.43, -1.2, 11.0, 15.38, 15.52)
    solo_urto(f)


VASI = ((4.55, 1.45, 0.72, 0.1, 5), (4.62, 5.0, 0.85, 0.35, 8), (6.55, 4.55, 0.80, 0.2, 11))


# ---- texture -----------------------------------------------------------------------------------------------------------------------
def quadretti(nome, n=128):
    """cemento battuto a quadretti di dieci centimetri, con le chiazze scure e il verde."""
    rng = np.random.default_rng(12)
    t = 1 + 0.10 * nuvole(rng, n, 4) + 0.12 * nuvole(rng, n, 16) + rng.uniform(-0.07, 0.07, (n, n))
    i = np.arange(n) % 4 == 0
    t[i, :] *= 0.80
    t[:, i] *= 0.80
    verde = np.clip(nuvole(rng, n, 4) * 1.5 - 0.35, 0, 1)[..., None]
    c = np.array(kit.COLORS[nome]) * t[..., None]
    return salva(nome, np.clip(c * (1 - 0.35 * verde) + 0.35 * verde * np.array((0.42, 0.42, 0.24)), 0, 1), FILE)


def lisca(nome, n=128):
    """lastre bianche posate a spina, 80 x 40 cm."""
    rng = np.random.default_rng(3)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    y, x = np.mgrid[0:n, 0:n]
    m = n // 4                                             # modulo da 40 cm
    a, b = x // m, y // m
    k = (a - b) % 4                                        # spina: due moduli in orizzontale, due in verticale
    ident = np.where(k == 0, a * 7 + b, np.where(k == 1, (a - 1) % 4 * 7 + b, np.where(k == 2, 50 + a * 7 + b, 50 + a * 7 + (b - 1) % 4)))
    toni = rng.uniform(-0.035, 0.035, 200)
    t *= (1 + toni[ident])[..., None]
    fuga = (ident != np.roll(ident, 1, 0)) | (ident != np.roll(ident, 1, 1))
    t[fuga] *= 0.86
    t *= (1 + 0.02 * nuvole(rng, n, 16) + rng.uniform(-0.015, 0.015, (n, n)))[..., None]
    return salva(nome, np.clip(t, 0, 1), FILE)


def intonaco():
    """fianco: beige grigiastro con chiazze larghe e colature scure; si ripete ogni sei metri."""
    n, rng = 256, np.random.default_rng(602)

    def morbida(c):
        m = nuvole(rng, n, c)
        for asse_ in (0, 1):
            for _ in range(3):
                m = sum(np.roll(m, k, asse_) for k in range(-n // c // 3, n // c // 3 + 1)) / (n // c // 3 - (-n // c // 3) + 1)
        return m / max(1e-6, np.abs(m).max())
    largo, medio, fino = morbida(4), morbida(8), nuvole(rng, n, 32)
    fili = np.interp(np.arange(n), np.arange(0, n + 8, 8), np.r_[rng.uniform(0, 1, 32), 0.5]) ** 2.0
    fuori = {}
    for nome, forza in ((IN, 0.075), (IC, 0.06)):
        cola = fili[None] * np.clip(0.55 + 0.6 * largo, 0, 1)
        t = 1 + 0.045 * largo + 0.040 * medio + 0.030 * fino - forza * cola + rng.uniform(-0.022, 0.022, (n, n))
        c = np.array(kit.COLORS[nome]) * t[..., None]
        fuori[nome] = salva(nome, np.clip(c, 0, 1), FILE)
    return fuori


def bugne(nome, n=128):
    """tufo martellato: gobbe scure e chiare."""
    rng = np.random.default_rng(8)
    g = nuvole(rng, n, 32) + 0.7 * nuvole(rng, n, 64)
    rilievo = g - np.roll(np.roll(g, 2, 0), -1, 1)
    t = 1 + 0.42 * rilievo + 0.10 * nuvole(rng, n, 4) + rng.uniform(-0.04, 0.04, (n, n))
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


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
    umido()
    trabeazioni()
    attico()
    capitelli(D)
    porta(D)
    for s in LAT:
        stipite(D, s)
    trabeazione_portale(D)
    cimasa(D)
    for j in (0, 1):
        nicchia_bassa(D, j)
        edicola_alta(D, j)
    finestrone(D)
    stemma(D)
    lampioncini()
    fianco(D)
    corpi()
    sagrato()
    croce_missione()
    for x, d, k, g, seme in VASI:
        vaso(x, d, k, g, seme, verde=seme == 5)
    masse()
    for i, m in enumerate((MW, MU, MA, LE, CO, CF, SC, SF, SO, FE)):   # materiali usati anche da lontano: un sassolino murato li fa esistere
        box(m, -0.02 + 0.1 * i, 0.02 + 0.1 * i, 12.0, 12.04, -0.8, -0.76)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((MW, MU, MA, AT, LE, CO, IN, TG, PB, CE, TE, BG, CR, VT, OC, LG, IC, UM, FI))
    ob["lod1_via"] = ",".join((SF, SC, SA, CF, SO, PI, LT))
    if not bozza:
        piazza = [(x, -5 - d, z) for x, d, z in ((0, 8, 1.6), (-6, 8, 1.6), (5, 12, 1.6), (0, 20, 1.2), (-20, 14, 0.5), (12, 22, 1.4), (-24, 0, 0.0), (-20, -20, 0.0), (0, 3, 1.6), (2.4, 2, 1.6), (-3, 2, 1.6), (0, 12, 12), (-11, -12, 1.8), (9, 11, 1.6))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=piazza, suolo=-2.4))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    conci = lambda v, f=0.93, m=0.04: ("conci", 256, 11, 6, v, f, m)
    img = scultura.pietre_texture(FILE, 1724, {
        MW: conci(0.050), MU: conci(0.030), MA: conci(0.040, 0.94, 0.06), AT: conci(0.040, 0.94, 0.08), LE: ("conci", 256, 11, 6, 0.028, 0.96, 0.04), CO: r(0.06), CF: r(0.05), SC: r(0.06), SF: r(0.05), SA: r(0.09), CA: r(0.10), SO: r(0.08), OC: r(0.06, 0.001), SP: r(0.18, 0.012), ZO: ("conci", 128, 6, 5, 0.07, 0.86, 0.10),
        UM: r(0.16, 0.01), PO: r(0.10, 0.008), PI: r(0.10, 0.008), LG: r(0.06), VT: r(0.05, 0.0), FE: r(0.08, 0.004), FI: r(0.12, 0.01), PL: r(0.10, 0.006), TG: r(0.10, 0.008), BU: r(0.05, 0.0), TE: r(0.18, 0.04), CR: r(0.12, 0.010), LA: r(0.04, 0.0),
        CI: r(0.05, 0.004), GL: r(0.05, 0.0), TR: r(0.20, 0.03), VS: r(0.14, 0.0), LT: r(0.02, 0.0), PV: r(0.05, 0.0)})
    img.update(intonaco())
    img[CE], img[PB], img[BG] = quadretti(CE), lisca(PB), bugne(BG)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
