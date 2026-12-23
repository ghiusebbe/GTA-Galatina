"""
Monumento ai Caduti di Soleto (viale Raimondello Orsini, davanti alla scuola): due pilastri di cemento bianco alti e stretti che stringono un
rilievo di terracotta a figure intrecciate; ai lati due aiuole di cemento a punta, davanti la lastra con la dedica, attorno cordolo, paletti e catene.

    blender -b Modelli/soleto_caduti.blend --python Modelli/soleto_caduti.py [-- bozza] [-- pietra]
    blender -b Modelli/soleto_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto di fronte e la pianta dalle foto aeree (Tools/sorgenti/soleto_caduti/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate come nelle misure: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda dal centro del pilone, in metri veri.
Il rilievo è ricalcato sulla foto: C() vuole i pixel della foto da 568x424, la sporgenza dal fondo e i raggi in centimetri.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, tube  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, catena, curva, dipingi, filo, ingombro, patina, testa  # noqa: E402

ID = "soleto_caduti"
CE, CN, IN, CO, LA, LE, TE, TS, TF, TM, VE, PR, FO = "sol_cemento", "sol_cemento_cima", "sol_intonaco", "sol_cordolo", "sol_lapide", "sol_lettere", "sol_terracotta", "sol_terracotta_ombra", "sol_terracotta_fondo", "sol_terracotta_muschio", "sol_ferro", "sol_prato", "sol_fori"
kit.COLORS.update({CE: (0.825, 0.795, 0.735), CN: (0.610, 0.560, 0.480), IN: (0.735, 0.690, 0.610), CO: (0.560, 0.525, 0.465), LA: (0.860, 0.855, 0.835), LE: (0.170, 0.155, 0.145), TE: (0.750, 0.530, 0.385),
                   TS: (0.610, 0.415, 0.295), TF: (0.450, 0.300, 0.220), TM: (0.640, 0.520, 0.385), VE: (0.130, 0.250, 0.205), PR: (0.340, 0.390, 0.200), FO: (0.200, 0.185, 0.170)})
kit.TILE.update({CE: 2.6, CN: 1.6, IN: 2.4, CO: 1.9, LA: 1.8, LE: 0.8, TE: 1.7, TS: 1.7, TF: 1.7, TM: 1.7, VE: 0.8, PR: 1.6, FO: 0.8})
S = scultura.scolpisci
SX = (-1, 1)
FONDO = 0.10                                                           # piano di fondo del rilievo
ALTO, BASSO = 7.63, 1.12                                               # cima e piede dei pilastri
_F = Ricalco(ID, "a")
R = lambda px, py, h: _F.punto(px * 4, py * 4, FONDO + h)
C = lambda pt, r0, r1=None: catena([R(*q) for q in pt], r0 / 100, None if r1 is None else r1 / 100)
CF = lambda pt, r0, r1: filo([R(*q) for q in curva(pt)], r0 / 100, r1 / 100)
U = lambda px, py, h, *r: ("u", R(px, py, h), tuple(q / 100 for q in r))


def estrudi(mat, pianta, sotto, sopra):
    """pianta (x, d) antioraria vista dall'alto, con quota di sotto e di sopra data da due funzioni di (x, d)."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pianta, pianta[1:] + pianta[:1])) > 0:
        pianta = pianta[::-1]
    n = len(pianta)
    kit.add(mat, [kit.P(x, f(x, d), d) for f in (sotto, sopra) for x, d in pianta], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])


def anello(mat, fuori, dentro, sotto, sopra):
    """bordo di un'aiuola: la faccia di sopra fra due piante con gli stessi punti, e il risvolto interno."""
    n = len(fuori)
    v = [kit.P(x, sopra(x, d), d) for x, d in fuori] + [kit.P(x, sopra(x, d), d) for x, d in dentro] + [kit.P(x, sotto(x, d), d) for x, d in dentro]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [[i, j, n + j, n + i], [n + i, n + j, 2 * n + j, 2 * n + i]]
    kit.add(mat, v, f)


def pilone(sol):
    """i due pilastri sospesi, larghi in fronte e più stretti verso il rilievo, a cinque getti di cemento coi fori dei tiranti."""
    sol(True)
    getto = (ALTO - BASSO) / 5
    for s in SX:
        pianta = [(s * x, d) for x, d in ((0.735, 0.60), (0.750, 0.585), (0.750, -0.585), (0.735, -0.60), (0.575, -0.60), (0.445, -0.20), (0.445, 0.20), (0.575, 0.60))]
        cx, stretto = s * 0.62, lambda k: [(x + (cx - x) * k, d * (1 - k * 0.6)) for x, d in pianta]
        giri = [(BASSO, 0.0)]
        for i in range(1, 5):
            z = BASSO + getto * i
            giri += [(z - 0.008, 0.0), (z, 0.045), (z + 0.008, 0.0)]
        giri += [(ALTO - 0.055, 0.0), (ALTO - 0.012, 0.12), (ALTO, 0.34)]
        v = [kit.P(x, z, d) for z, k in giri for x, d in stretto(k)]
        f = [[8 * i + k, 8 * i + (k + 1) % 8, 8 * i + 8 + (k + 1) % 8, 8 * i + 8 + k] for i in range(len(giri) - 1) for k in range(8)] + [list(range(8))[::-1], [8 * len(giri) - 8 + k for k in range(8)]]
        kit.add(CE, v, f[:-18] + [f[-2]])
        kit.add(CN, v, f[-18:-2] + [f[-1]])                            # la cima è annerita dalla pioggia
    box(CE, -0.42, 0.42, -0.05, BASSO + 0.02, -0.34, 0.34)             # dado che regge tutto
    box(TF, -0.45, 0.45, BASSO, 7.47, -0.12, FONDO)
    box(CE, -0.45, 0.45, BASSO, 7.45, -0.20, -0.12)                    # retro liscio (stimato)
    sol(False)
    for s in SX:                                                       # fori: tre per getto, sulla fronte, sul fianco e dietro
        for i in range(5):
            for k in range(3):
                z = BASSO + getto * (i + (k + 0.5) / 3)
                for q in ((s * 0.662, 0.6008, 0), (s * 0.7508, 0.22, 1), (s * 0.7508, -0.32, 1), (s * 0.662, -0.6008, 0)):
                    p = [(math.cos(a) * 0.017, math.sin(a) * 0.017) for a in (math.pi * (j + 0.5) / 3 for j in range(6))]
                    v = [kit.P(q[0] + (0 if q[2] else a), z + b, q[1] + (a if q[2] else 0)) for a, b in p]
                    giro = list(range(6)) if (q[1] > 0 if not q[2] else s < 0) else list(range(6))[::-1]
                    kit.add(FO, v, [giro])


def base(sol):
    """cordolo a sei lati col prato, due aiuole che scendono verso le punte, lastra inclinata con la dedica."""
    sol(True)
    esag = lambda a, b, c: [(0, c), (a, b), (a, -b), (0, -c), (-a, -b), (-a, b)]
    estrudi(CO, esag(4.68, 1.46, 3.32), lambda x, d: -0.10, lambda x, d: 0.170)
    sol(False)
    estrudi(PR, esag(4.50, 1.36, 3.12), lambda x, d: 0.10, lambda x, d: 0.176)
    sol(True)
    for s in SX:
        # fronte dell'aiuola, poi il lato interno che curva verso il pilone, e lo stesso dietro
        cuneo = lambda x, d: 0.635 - (abs(x) - 1.72) * 0.115
        curva = [(1.60, 2.08), (1.22, 1.90), (0.92, 1.62), (0.74, 1.25), (0.67, 0.85), (0.66, 0.40)]
        fuori = [(x, d) for x, d in curva] + [(x, -d) for x, d in curva[::-1]]
        n = len(fuori)
        v = [kit.P(s * (x + (0.30 if x < 1.55 else 0) * (1 if abs(d) > 0.6 else 0.1)), 0.05, d) for x, d in fuori] + [kit.P(s * x, 0.70, d) for x, d in fuori] + [kit.P(s * x, 0.775, d) for x, d in fuori]
        f = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in (0, 1) for i in range(n - 1)]
        dietro = [(1.74, 2.04), (1.74, -2.04)]                         # taglio verso l'aiuola, dove il bordo scende di uno scalino
        k = len(v)
        v += [kit.P(s * x, z, d) for z in (0.05, 0.775) for x, d in dietro]
        f += [[0, 2 * n, k + 2, k], [n - 1, k + 1, k + 3, 3 * n - 1], [k, k + 2, k + 3, k + 1], [2 * n + i for i in range(n)] + [k + 3, k + 2]]
        kit.add(IN, v, f if s > 0 else [q[::-1] for q in f])
        P = [(1.74, 2.04), (4.13, 0.98), (4.13, -0.98), (1.74, -2.04)]
        I = [(1.80, 1.74), (3.90, 0.80), (3.90, -0.80), (1.80, -1.74)]
        P, I = [[(s * x, d) for x, d in q][::s] for q in (P, I)]
        n = 4
        v = [kit.P(x, 0.05, d) for x, d in P] + [kit.P(x, cuneo(x, d) - 0.045, d) for x, d in P]
        kit.add(IN, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
        G = [(x + s * (0.035 if abs(x) > 3 else 0), d + math.copysign(0.035, d)) for x, d in P]      # copertina che sporge di 3 cm
        v = [kit.P(x, cuneo(x, d) + e, d) for e in (-0.055, 0.0) for x, d in G]
        kit.add(IN, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[3, 2, 1, 0]])
        anello(IN, G, I, lambda x, d: cuneo(x, d) - 0.10, cuneo)
        kit.add(PR, [kit.P(x, cuneo(x, d) - 0.035, d) for x, d in I], [[0, 1, 2, 3]])
    # lastra della dedica: fianchi incavati, inclinata di diciotto gradi, su un muretto rientrato
    zl = lambda x, d: 0.360 + (1.90 - d) * 0.322
    fianco = [(1.015, 1.90), (0.880, 1.70), (0.765, 1.45), (0.690, 1.15), (0.665, 0.72)]
    L = [(-x, d) for x, d in fianco] + [(x, d) for x, d in fianco[::-1]]
    estrudi(LA, L, lambda x, d: zl(x, d) - 0.055, zl)
    estrudi(IN, [(x * 0.92, d - 0.06) for x, d in L], lambda x, d: 0.05, lambda x, d: zl(x, d) - 0.05)
    sol(False)
    prima, sans = kit._font, "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    if os.path.exists(sans):                                           # lettere a bastone, come sulla lastra vera
        kit._font = bpy.data.fonts.load(sans)
    for t, py, x0, x1, h in (("SOLETO", 347.7, 268.9, 299.0, 0.115), ("AI SUOI CADUTI", 351.8, 256.0, 311.5, 0.100), ("DI TUTTE LE GUERRE", 355.6, 249.0, 314.5, 0.095)):
        d = 1.3
        for _ in range(12):                                            # dove la riga della foto tocca la lastra
            d = 1.90 - (_F.punto(284 * 4, py * 4, d)[1] - 0.360) / 0.322
        a, b = _F.punto(x0 * 4, py * 4, d)[0], _F.punto(x1 * 4, py * 4, d)[0]
        k = len(kit.parts[LE][0]) if LE in kit.parts else 0
        kit.inscription(t, a - 0.5, b + 0.5, 0.0, h, 0.0, LE, 1)
        v = kit.parts[LE][0]
        lx = [q[0] for q in v[k:]]
        sc, m = (b - a) / (max(lx) - min(lx)), (min(lx) + max(lx)) / 2
        for i in range(k, len(v)):
            y = v[i][2] * 1.25
            dd = d - y * 0.952
            v[i] = kit.P((a + b) / 2 + (v[i][0] - m) * sc, zl(0, dd) + 0.004, dd)
    kit._font = prima


def recinto(sol):
    """paletti verdi ogni metro sul cordolo e catene che pendono; a destra due paletti bassi con la catena a terra."""
    lato = lambda x: 1.36 + (3.16 - 1.36) * (1 - abs(x) / 4.56)
    xs = [-4.56 + 9.12 * i / 9 for i in range(10)]
    giro = [(x, lato(x)) for x in xs] + [(4.56, 0.45), (4.56, -0.45)] + [(x, -lato(x)) for x in xs[::-1]] + [(-4.56, -0.45), (-4.56, 0.45)]
    for x, d in giro:
        box(VE, x - 0.021, x + 0.021, 0.12, 0.875, d - 0.021, d + 0.021)
        ingombro(x - 0.03, x + 0.03, 0.1, 0.875, d - 0.03, d + 0.03)

    def pende(a, b, za, zb, giu, m=9):
        p = [(a[0] + (b[0] - a[0]) * t, za + (zb - za) * t - giu * 4 * t * (1 - t), a[1] + (b[1] - a[1]) * t) for t in (i / m for i in range(m + 1))]
        for q, r in zip(p, p[1:]):
            tube(VE, q, r, 0.0105, seg=4)
    for a, b in zip(giro, giro[1:] + giro[:1]):
        pende(a, b, 0.845, 0.845, 0.33)
    for x in (2.08, 3.09):
        d = lato(x) - 0.12
        box(VE, x - 0.021, x + 0.021, 0.12, 0.400, d - 0.021, d + 0.021)
        for s in SX:
            pende((x, d), (x + s * 0.42, d - s * 0.19), 0.38, 0.185, 0.03, 4)


def grezza(pezzo, forza=1.0):
    """la creta non è liscia: gobbe da pollice e graffi di stecca, pochi millimetri."""
    v, f = pezzo
    out = []
    for p in v:
        a, b = Vector(p) * 11.0, Vector(p) * 34.0
        n, m = noise.noise_vector(a), noise.noise_vector(b)
        out.append(tuple(c + forza * (0.0125 * n[i] + 0.0065 * m[i]) for i, c in enumerate(p)))
    return out, f


def pieghe(su, a, b, n, r0, r1, seme, storte=0.3):
    """n pieghe fra due linee di pixel (px, py, h) con gli stessi punti, a passo e grossezza irregolari, posate con `su`."""
    rng, q = random.Random(seme), []
    for i in range(n):
        t = (i + rng.uniform(-storte, storte)) / max(1, n - 1)
        k = rng.uniform(0.75, 1.3)
        onda = [rng.uniform(-0.35, 0.35) for _ in a]
        q += su([tuple(u + (w - u) * t + (o if j == 1 else 0) for j, (u, w) in enumerate(zip(p, s))) for p, s, o in zip(a, b, onda)], r0 * k, r1 * k)
    return q


def rilievo():
    """cinque gruppi di figure, dall'alto in basso; sporgenza dal fondo fra 5 e 40 centimetri. Prima i corpi, poi pieghe, braccia e mani posate sopra."""
    ingombro(-0.45, 0.45, BASSO, 7.5, FONDO, 0.42)
    corpi = []

    def corpo(nome, q, voxel, tris, liscia=2):
        p = grezza(S("sol_" + nome, q, voxel, tris, liscia))
        corpi.append(p)
        posa(TE, p, 0, 0, 0)
    pezzo = lambda nome, q, tris, voxel=0.0088, liscia=0, forza=0.7: posa(TE, grezza(S("sol_" + nome, q, voxel, tris, liscia), forza), 0, 0, 0)
    # fondo mosso: panni larghi e bassi che riempiono i vuoti, anche nella parte destra in ombra
    q, rng = [], random.Random(3)
    for k in range(9):
        x = 266.5 + 4.4 * k
        q += C([(x + rng.uniform(-1.2, 1.2), y, rng.uniform(-0.075, -0.035)) for y in (40, 78, 116, 155, 194, 232, 270, 296, 321)], rng.uniform(8.5, 11), rng.uniform(8.5, 11))
    corpo("fondo", q, 0.0160, 3000, 1)
    # 1. la figura a braccia alzate sotto il manto: petto coperto dal panno, arco delle costole e ventre scoperti
    q = C([(282, 69, 0.14), (283, 80, 0.16)], 17, 17) + C([(283, 80, 0.13), (284, 88, 0.12), (285, 98, 0.12), (285, 108, 0.14), (285, 116, 0.12)], 18, 19) + C([(272, 69, 0.18), (281, 66, 0.20), (291, 69, 0.17)], 9.5, 9.5)
    q += [U(285, 104, 0.20, 15, 19, 13)] + C([(279, 96, 0.17), (281, 90.5, 0.20), (284.5, 88, 0.21), (288, 90, 0.20), (290.5, 96, 0.16)], 8.0, 8.0) + C([(282, 64, 0.20), (282, 58, 0.20)], 7, 7)
    q += C([(291, 74, 0.07), (292, 90, 0.05), (291, 112, 0.07)], 12, 13)
    corpo("busto", q, 0.0130, 3400)
    # 2. fianchi e gambe
    q = [U(284, 125, 0.17, 23, 22, 16)] + C([(271, 113, 0.18), (271.5, 124, 0.23), (276, 134, 0.20)], 10, 11) + C([(279, 134, 0.16), (279, 148, 0.16), (280, 157, 0.12)], 12, 10) + C([(289, 134, 0.14), (289, 150, 0.13), (289, 160, 0.10)], 11, 9)
    corpo("fianchi", q, 0.0130, 2600)
    # 3. il corpo riverso, e sotto un altro col capo chino dentro il braccio
    q = C([(281, 171, 0.15), (281, 180, 0.15)], 19, 17) + C([(271, 172, 0.16), (290, 172, 0.14)], 9, 9) + [U(275, 178, 0.22, 10, 9, 9), U(287, 178, 0.19, 9, 9, 8)] + C([(269, 188, 0.10), (276, 192, 0.12)], 10, 9)
    q += [U(285, 194.5, 0.18, 13, 15, 13), U(290, 208, 0.14, 15, 16, 14)] + C([(274, 194, 0.20), (279, 203, 0.26), (287, 211, 0.24)], 9.5, 11)
    corpo("riverso", q, 0.0130, 3400)
    # 4. i corpi intrecciati a metà
    q = [U(270, 206, 0.16, 11, 20, 14)] + C([(269.5, 214, 0.17), (269.5, 232, 0.20), (271.5, 248, 0.18), (274.5, 260, 0.15)], 9, 4.5) + C([(291.5, 214, 0.14), (293, 232, 0.17), (292, 243, 0.16)], 8.5, 7)
    q += [U(286, 251, 0.17, 17, 14, 13), U(284, 240, 0.06, 14, 20, 10)] + C([(277.5, 224, 0.17), (277.8, 238, 0.20), (281, 250, 0.20)], 5.2, 5.4)
    corpo("corpi", q, 0.0125, 3000)
    # 5. la schiena larga in basso, che nasce da sotto i corpi, e il nucleo del fascio
    q = C([(273, 258, 0.08), (272, 275, 0.12), (271.5, 300, 0.12), (271, 320, 0.09)], 17, 17) + C([(283, 259, 0.09), (283, 276, 0.12), (283, 300, 0.12), (284, 318, 0.06)], 18, 18) + C([(269, 262, 0.14), (268.5, 290, 0.15), (268.5, 319, 0.12)], 6, 6)
    q += [U(282, 297, 0.16, 20, 15, 16), U(276, 283, 0.15, 14, 22, 13), U(284.5, 312, 0.21, 16.5, 21, 14), U(289, 302.5, 0.27, 8.5, 5.5, 8)]
    corpo("schiena", q, 0.0135, 3000)
    k = [len(v) for v, f in corpi]
    P = _F.sopra(([q for v, f in corpi for q in v], [[i + sum(k[:j]) for i in q] for j, (v, f) in enumerate(corpi) for q in f]), unisci=filo)
    SU = lambda pt, r0, r1=None: P([(px * 4, py * 4, FONDO + h) for px, py, h in curva(pt)], r0 / 100, None if r1 is None else r1 / 100)

    # braccia e manto della prima
    q = C([(271, 68, 0.20), (267.5, 60, 0.22), (267.8, 53.5, 0.25)], 7.2, 5.6) + C([(267.8, 53.5, 0.25), (272, 50, 0.28), (277, 48, 0.29)], 5.2, 4.0)
    q += C([(291, 68, 0.18), (295.5, 62, 0.21), (294, 56, 0.25)], 6.8, 5.2) + C([(294, 56, 0.25), (289, 51.5, 0.29), (283, 48.5, 0.30)], 5.2, 3.8)
    for k in range(4):                                                 # dita intrecciate sopra la testa
        q += C([(277 + k * 1.5, 46 + k * 0.5, 0.33), (279.5 + k * 1.3, 49.3 + k * 0.4, 0.33)], 1.8, 1.3)
    pezzo("braccia", q, 2200, 0.0098, 1)
    q = pieghe(SU, [(269, 67, 0.2), (275, 71, 0.2), (283, 72, 0.2), (293, 67, 0.15)], [(270, 75, 0.2), (276, 81, 0.2), (284, 82, 0.2), (294, 79, 0.15)], 6, 2.9, 2.3, 4)
    q += SU([(270, 69, 0.2), (275, 76, 0.2), (281, 78, 0.2)], 4.6, 3.6) + SU([(292, 70, 0.2), (287, 75, 0.2), (281, 77, 0.2)], 3.8, 3.2)                                 # mani che stringono il panno
    for k in range(4):
        q += SU([(279.5 + k * 1.0, 75.0 + k * 0.4, 0.2), (281.5 + k * 1.0, 78.5 + k * 0.4, 0.2)], 1.9, 1.4)
    pezzo("petto", q, 2800)
    q = pieghe(CF, [(278, 45, 0.26), (287, 48, 0.32), (293, 54, 0.30), (297.5, 62, 0.22), (298, 74, 0.12)], [(275, 40, 0.13), (289, 41, 0.18), (299, 47, 0.15), (302, 60, 0.08), (302, 78, 0.04)], 8, 2.7, 2.0, 5, 0.25)
    q += pieghe(CF, [(279, 42, 0.18), (270, 45, 0.17), (265.8, 56, 0.10), (266, 72, 0.08)], [(278, 46, 0.24), (271, 50, 0.20), (268, 62, 0.13), (268, 76, 0.12)], 5, 2.5, 2.0, 6, 0.25)
    q += pieghe(CF, [(265.5, 38.5, 0.02), (276, 38.5, 0.06), (288, 38, 0.05), (303, 38, 0.02)], [(266, 44, 0.05), (277, 43.5, 0.12), (290, 43.5, 0.13), (303, 46, 0.03)], 5, 4.2, 4.2, 15, 0.25)
    pezzo("manto", q, 5200, 0.0092)
    # il panno attorno ai fianchi
    q = pieghe(SU, [(271, 89, 0.24), (272.5, 100, 0.2), (278, 106.5, 0.2), (287, 113.5, 0.2), (298, 116.5, 0.14)], [(268.5, 97, 0.14), (269.5, 107, 0.2), (276, 114, 0.2), (286, 123.5, 0.2), (298, 127, 0.14)], 10, 2.2, 1.7, 7)
    q += pieghe(SU, [(268.5, 123, 0.2), (273.5, 131, 0.2), (283, 134.5, 0.2), (297, 136, 0.14)], [(270, 136, 0.2), (276, 142, 0.2), (285, 144, 0.2), (297, 146, 0.12)], 9, 2.0, 1.6, 8)
    q += pieghe(SU, [(272, 135, 0.2), (279, 140, 0.2), (285.5, 146, 0.2)], [(272, 143, 0.2), (276, 148, 0.2), (281, 153, 0.2)], 5, 1.7, 1.2, 9)
    pezzo("panno", q, 7600, 0.0082)
    q = pieghe(SU, [(266.8, 60, 0.02), (267.0, 92, 0.03), (266.2, 125, 0.05), (266.4, 148, 0.05), (267.5, 173, 0.04)], [(270.5, 62, 0.02), (270.3, 92, 0.03), (269.5, 125, 0.05), (270.8, 148, 0.05), (271.5, 172, 0.04)], 4, 2.2, 2.0, 16)
    q += pieghe(SU, [(296, 74, 0), (296, 110, 0), (296.5, 150, 0), (296, 205, 0), (297, 262, 0), (296, 320, 0)], [(303.5, 60, 0), (303, 110, 0), (303, 160, 0), (303.5, 205, 0), (303, 262, 0), (303, 320, 0)], 4, 4.4, 4.4, 17)
    pezzo("pendenti", q, 4200, 0.0105)
    # corpo riverso: braccio sotto la testa, mano alla fronte; sotto, il braccio che chiude il capo chino
    q = C([(272, 167.5, 0.29), (281, 167, 0.34), (290.5, 164.5, 0.34)], 5.0, 4.0) + C([(291, 164, 0.33), (288.5, 155, 0.33), (286.3, 149.5, 0.33)], 4.2, 3.0) + [U(285.5, 148, 0.34, 4.2, 4.4, 3.0)]
    for k in range(4):
        q += C([(286.8 - k * 1.1, 147, 0.35), (285.6 - k * 1.3, 144.6 + k * 0.7, 0.36), (283.6 - k * 1.0, 144.6 + k * 1.2, 0.34)], 1.6, 1.0)
    q += C([(268, 175, 0.20), (269, 184, 0.25), (277, 188.5, 0.29), (280, 186, 0.29)], 5.8, 4.0) + C([(278, 185, 0.27), (284, 182.5, 0.32), (290.5, 184.5, 0.33), (294, 190, 0.30), (294.8, 197, 0.24), (291, 201, 0.20)], 4.4, 3.2)
    q += pieghe(SU, [(272, 171, 0.2), (281, 173, 0.2), (293, 169, 0.12)], [(270, 181, 0.2), (279, 183, 0.2), (293, 181, 0.12)], 5, 3.4, 2.6, 10) + pieghe(SU, [(280, 188, 0.2), (281, 195, 0.2), (282, 202, 0.2)], [(290, 188, 0.2), (289, 195, 0.2), (287, 202, 0.2)], 6, 2.1, 1.5, 18)
    q += SU([(279, 200, 0.2), (285, 202, 0.2), (293, 201, 0.15)], 2.0, 1.5) + C([(275, 157, 0.20), (273.5, 163, 0.20)], 4.5, 4.5) + SU([(275, 196, 0.2), (280, 205, 0.2), (286, 212, 0.2)], 1.8, 1.3)
    pezzo("riverso_sopra", q, 7000, 0.0084)
    # corpi intrecciati
    q = SU([(267.5, 201, 0.2), (271, 198.5, 0.2), (274.5, 202, 0.2), (276.5, 210, 0.2)], 3.0, 2.2) + SU([(269, 205, 0.2), (269.5, 212, 0.2), (274, 216, 0.2)], 3.4, 2.4) + SU([(272, 203, 0.2), (272.5, 210, 0.2), (278, 214, 0.2)], 2.2, 1.6)
    q += C([(283, 221, 0.24), (288.5, 226, 0.31), (290.5, 233, 0.30), (287, 234.5, 0.28), (284, 230, 0.25)], 3.4, 2.6) + C([(287, 217.5, 0.22), (291.5, 224.5, 0.27)], 3.2, 2.6)
    q += pieghe(SU, [(292, 213, 0.2), (293, 226, 0.2), (292, 242, 0.2)], [(296, 212, 0.1), (296, 226, 0.12), (296, 242, 0.12)], 4, 2.2, 1.7, 19) + SU([(290, 215, 0.2), (292, 217, 0.2), (293.5, 221, 0.2)], 2.8, 2.0)
    q += pieghe(SU, [(267, 217, 0.2), (267.2, 236, 0.2), (271, 252, 0.2), (275.5, 263, 0.15)], [(274, 216, 0.2), (274, 236, 0.2), (275.5, 249, 0.2), (279, 263, 0.15)], 7, 2.0, 1.2, 11)
    q += pieghe(SU, [(279, 232, 0.2), (281, 243, 0.2), (285, 247.5, 0.2), (292.5, 243, 0.2), (294.5, 252, 0.2), (295.5, 264, 0.12)], [(277, 236, 0.2), (280, 250, 0.2), (284, 256, 0.2), (290, 255, 0.2), (292.5, 257, 0.2), (293, 265, 0.12)], 6, 2.0, 1.4, 12)
    q += pieghe(SU, [(279, 257.5, 0.1), (285, 257, 0.1), (292, 256.5, 0.1)], [(279, 261, 0.1), (285, 262, 0.1), (292, 261, 0.1)], 3, 1.8, 1.6, 20)
    for k in range(4):                                                 # mano che pende
        q += SU([(274.5 + k * 0.9, 258, 0.2), (275 + k * 1.3, 262, 0.2), (275.5 + k * 1.4, 266 - k * 0.4, 0.2)], 1.6, 1.0)
    pezzo("corpi_sopra", q, 7600, 0.0082)
    # in basso: pieghe appena segnate sulla schiena, mano a destra, fascio di steli legato in cima
    q = SU([(290, 292, 0.1), (284, 297.5, 0.1), (279, 303, 0.1), (275.5, 312, 0.1)], 1.8, 1.4)
    for k in range(11):
        t = k / 10 * 2 - 1
        q += SU([(287.5 + t * 3.6, 304 + 0.9 * abs(t), 0.2), (285.2 + t * 7.4, 309, 0.2), (284.6 + t * 8.6, 315, 0.2), (285 + t * 6.6, 321, 0.2)], 1.8, 1.4)
    q += pieghe(SU, [(281, 302, 0.2), (287, 299.5, 0.2), (293, 300, 0.2)], [(281.5, 305.5, 0.2), (287, 304.2, 0.2), (293, 305, 0.2)], 3, 2.2, 1.9, 13, 0.1) + SU([(276, 319, 0.2), (284, 322, 0.2), (294, 320.5, 0.2)], 2.8, 2.6)
    q += C([(294.5, 271, 0.22), (292, 276, 0.26), (290.5, 278.5, 0.29)], 4.4, 3.2) + C([(280, 281, 0.24), (284, 283, 0.28), (287, 286.5, 0.27)], 3.2, 2.2) + C([(292, 288, 0.20), (293.5, 298, 0.16)], 6.0, 5.0)
    for k in range(4):
        q += C([(292.5 - k * 0.9, 275.5 + k * 0.3, 0.30), (290.6 - k * 1.1, 277.6 + k * 0.3, 0.32), (289.2 - k * 0.8, 279.6 + k * 0.4, 0.30)], 1.5, 1.0)
    pezzo("fascio", q, 7000, 0.0082)
    # teste: visi generici dei passanti, capelli a ciocche
    for nome, file, px, py, h, alto, giro, giu, piega in (("a", "folla_donna_02", 283.5, 56, 0.33, 0.30, 25, 14, 16), ("b", "folla_uomo_02", 280, 160.5, 0.31, 0.25, -20, -10, 62),
                                                          ("c", "folla_uomo_02", 280, 222, 0.26, 0.21, 20, 22, -30), ("d", "folla_uomo_02", 289.8, 283, 0.27, 0.23, -55, 18, 20)):
        x, z, d = R(px, py, h)
        posa(TE, grezza(testa(file, alto, giro, giu, piega, 900), 0.35), x, z, d)
        a, k = math.radians(piega), alto / 0.225
        q, rng = [("u", (x + math.sin(a) * 0.035 * k, z + math.cos(a) * 0.035 * k, d - 0.035 * k), (0.082 * k, 0.095 * k, 0.090 * k))], random.Random(px)
        for i in range(13):
            b = math.radians(-100 + 200 * i / 12) + a
            u = lambda r, e: (x + math.sin(b) * r * k + math.sin(a) * 0.03 * k, z + math.cos(b) * r * k + math.cos(a) * 0.03 * k, d + e * k)
            q += catena([u(0.055, 0.050), u(0.090, 0.018 + rng.uniform(-0.01, 0.01)), u(0.104 + rng.uniform(0, 0.02), -0.045)], 0.018 * k, 0.012 * k)
        pezzo("capelli_" + nome, q, 900, 0.0095, 0, 0.4)


def tinte(ob):
    """la creta a tre tinte: più scura dove è incassata fra i corpi, grigia di muschio dove guarda in su in cima."""
    me = ob.data
    m = {n: me.materials.find(n) for n in (TE, TS, TF, TM)}
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    giro = [Vector((math.cos(a) * math.sin(b), -math.cos(b), math.sin(a) * math.sin(b))) for b, n in ((0.35, 4), (0.85, 8), (1.25, 8)) for a in (2 * math.pi * i / n for i in range(n))]
    luce = {}
    for p in me.polygons:
        if p.material_index == m[TE]:
            o = p.center + p.normal * 0.004
            v = [g for g in giro if g.dot(p.normal) > 0]
            luce[p.index] = sum(bvh.ray_cast(o, g, 0.32)[0] is None for g in v) / len(giro)
    vicini = {}
    for i in luce:                                                     # media coi vicini: niente triangolini isolati
        for v in me.polygons[i].vertices:
            vicini.setdefault(v, []).append(i)
    for i in luce:
        q = [luce[j] for v in me.polygons[i].vertices for j in vicini[v]]
        p, k = me.polygons[i], sum(q) / len(q)
        p.material_index = m[TF] if k < 0.20 else m[TS] if k < 0.40 else m[TM] if p.normal.z > 0.30 and p.center.z > 7.12 else m[TE]


def texture():
    rng = np.random.default_rng(1970)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        B = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (B(0, 0) * (1 - fx) + B(1, 0) * fx) * (1 - fy) + (B(0, 1) * (1 - fx) + B(1, 1) * fx) * fy

    def liscio(nome, a, macchie=0.0, verde=0.0):
        def f(u, v):
            t = np.array(kit.COLORS[nome]) * (1 + morbido(256, 5, 4) * a + morbido(256, 26, 6) * a * 0.8 + morbido(256, 50, 50) * a * 0.6 + rng.uniform(-0.025, 0.025, (256, 256)))[..., None]
            m = np.clip(morbido(256, 70, 60) + 0.5 * morbido(256, 7, 6) - 0.75, 0, 1)[..., None] * macchie
            g = np.clip(morbido(256, 5, 5) + morbido(256, 17, 15) * 0.6 - 0.35, 0, 0.6)[..., None] * verde        # muschio e polvere grigia
            return (t * (1 - g) + np.array((0.520, 0.470, 0.340)) * g) * (1 - m)
        return f

    fai = lambda nome, f, n=256: dipingi(nome, n, f, "soleto_cad_" + nome.split("_", 1)[1])
    piccola = lambda m: fai(m, lambda u, v: np.array(kit.COLORS[m]) * (1 + rng.uniform(-0.07, 0.07, (32, 32)))[..., None], 32)
    return {CE: fai(CE, liscio(CE, 0.06, 0.16)), CN: fai(CN, liscio(CN, 0.14, 0.30)), IN: fai(IN, liscio(IN, 0.07, 0.12)), CO: fai(CO, liscio(CO, 0.10, 0.22)), LA: fai(LA, liscio(LA, 0.03)), TE: fai(TE, liscio(TE, 0.07, 0.10, 0.75)),
            TS: fai(TS, liscio(TS, 0.07, 0.12, 0.5)), TF: fai(TF, liscio(TF, 0.08, 0.15, 0.2)), TM: fai(TM, liscio(TM, 0.10, 0.20, 0.9)), PR: fai(PR, liscio(PR, 0.16, 0.35)), LE: piccola(LE), VE: piccola(VE), FO: piccola(FO)}


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    pilone(sol)
    base(sol)
    recinto(sol)
    if not solo_pietra:
        rilievo()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not solo_pietra:
        for m in (TS, TM):                                             # le altre due tinte della creta: stesso materiale, altra texture
            if m in bpy.data.materials:
                bpy.data.materials.remove(bpy.data.materials[m])
            c = ob.data.materials[ob.data.materials.find(TE)].copy()
            c.name = m
            ob.data.materials.append(c)
        patina(ob, TE)
        tinte(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.025                                             # da lontano restano catene, paletti e scritta
    ob["lod1_fermi"] = ",".join((LE, VE))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
