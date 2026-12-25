"""
Cementificio di Galatina (nel gioco "Colacalce", nome inventato): torre di preriscaldo, forno rotante, silos, capannoni, prato e viali. Dicembre 2026.

    blender -b --python Tools/blender_landmark.py -- crea galatina_cementificio          # una volta
    blender -b Modelli/galatina_cementificio.blend --python Modelli/galatina_cementificio.py
    blender -b Modelli/galatina_cementificio.blend --python Tools/blender_landmark.py -- esporta

Coordinate della ricetta: metri dal punto del luogo lungo gli assi dello stabilimento, e = levante, n = tramontana, z = altezza da terra. Lo stabilimento
è girato di 10,7 gradi in senso orario rispetto al nord: tutto si costruisce dritto e si gira alla fine (`gira`), così anche le texture restano dritte.
Piante, altezze e camini vengono dalle carte (Tools/sorgenti/galatina_cementificio/LEGGIMI.md dice da dove, e che cosa è stimato).
Il terreno del gioco qui è in piano (campo `spianata` del luogo): il piazzale è un foglio solo, senza sovrapposizioni, a SU metri da terra.
Alberi e lampioni sono `arredi` del luogo: `-- arredi` riscrive in world.json arredi, lastricato e clearArea.
"""
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402

ID = "galatina_cementificio"
RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GIRO = math.radians(10.7)
SU = 0.06                                                       # quanto il piazzale sta sopra il terreno del gioco
NOME = "COLACALCE"
xy = lambda e, n: (e * math.cos(GIRO) + n * math.sin(GIRO), -e * math.sin(GIRO) + n * math.cos(GIRO))      # pianta vera (est, nord)

# ---- materiali: quelli con la texture e, in un foglio solo di tinte unite, tutto il resto (una chiamata di disegno invece di diciotto) ------
TORRE, CLS, BIANCO, LAM, OLIVA, GIALLINA, BLOCCHI, TETTO = ["cem_" + k for k in ("torre", "cls", "bianco", "lamiera", "oliva", "giallina", "blocchi", "tetto")]
PIAZZALE, POLVERE, ASFALTO, PRATO, SIEPE = ["cem_" + k for k in ("piazzale", "polvere", "asfalto", "prato", "siepe")]
RING, TINTE = "cem_ringhiere", "cem_tinte"
kit.COLORS.update({
    TORRE: (0.87, 0.81, 0.68),       # calcestruzzo crema della torre e del silo della farina
    CLS: (0.68, 0.65, 0.58),         # calcestruzzo grigio dei silos del cemento
    BIANCO: (0.88, 0.87, 0.83),      # pareti dipinte di bianco
    LAM: (0.71, 0.70, 0.63),         # lamiera grecata grigio chiara
    OLIVA: (0.70, 0.68, 0.46),       # lamiera grecata verde oliva
    GIALLINA: (0.82, 0.79, 0.60),    # nastri coperti e tetti giallo pallido
    BLOCCHI: (0.66, 0.63, 0.57),     # pilastri del forno, casseforme a corsi
    TETTO: (0.62, 0.58, 0.51),       # fibrocemento e guaine
    PIAZZALE: (0.67, 0.65, 0.61), POLVERE: (0.74, 0.69, 0.60), ASFALTO: (0.47, 0.46, 0.44),
    PRATO: (0.34, 0.44, 0.19), SIEPE: (0.55, 0.59, 0.23), RING: (0.24, 0.25, 0.25), TINTE: (0.5, 0.5, 0.5)})
kit.TILE.update({TORRE: 8.0, CLS: 6.0, BIANCO: 6.0, LAM: 4.0, OLIVA: 4.0, GIALLINA: 4.0, BLOCCHI: 4.0, TETTO: 6.0, PIAZZALE: 10.0, POLVERE: 10.0, ASFALTO: 8.0,
                 PRATO: 6.0, SIEPE: 2.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (PIAZZALE, POLVERE, ASFALTO, PRATO)
TINTA = {"acciaio": (0.66, 0.68, 0.70), "zinco": (0.50, 0.52, 0.52), "scuro": (0.09, 0.09, 0.10), "nero": (0.17, 0.17, 0.17), "ruggine": (0.42, 0.26, 0.17), "colonna": (0.40, 0.45, 0.42),
         "bruno": (0.32, 0.21, 0.19), "blu": (0.12, 0.29, 0.54), "azzurro": (0.52, 0.63, 0.70), "rosso": (0.60, 0.16, 0.12), "giallo": (0.84, 0.66, 0.14), "ocra": (0.62, 0.60, 0.42),
         "vetro": (0.15, 0.19, 0.22), "forno": (0.90, 0.90, 0.88), "vernice": (0.88, 0.87, 0.83), "infissi": (0.44, 0.45, 0.43), "cordolo": (0.72, 0.68, 0.60), "carbone": (0.13, 0.12, 0.12),
         "calcare": (0.77, 0.71, 0.60), "acqua": (0.17, 0.25, 0.22), "gomma": (0.06, 0.06, 0.06), "tenda": (0.93, 0.93, 0.90), "portone": (0.36, 0.26, 0.21), "verde": (0.27, 0.42, 0.37), "fascia": (0.79, 0.77, 0.69)}
for k, c in TINTA.items():
    kit.COLORS["t_" + k] = c


# ---- attrezzi, tutti in (e, n, z) ---------------------------------------------------------------------------------------
def box(m, e0, e1, n0, n1, z0, z1):
    v = [(e, n, z) for n in (n0, n1) for z in (z0, z1) for e in (e0, e1)]
    kit.add(m, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def cil(m, e, n, z0, z1, r0, r1=None, seg=12):
    kit.cyl(m, e, -n, z0, z1, r0, r1, seg)


def tornio(m, e, n, prof, seg=16):
    kit.lathe(m, e, -n, 0.0, prof, seg=seg)


def scatola(m, p, q, larga, alta, capi=True):
    """parallelepipedo da p a q (punti sull'asse del fondo): nastri coperti, travi, rampe."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    s = Vector((d.y, -d.x, 0))
    s = s.normalized() * larga / 2 if s.length > 1e-6 else Vector((larga / 2, 0, 0))
    u = Vector((0, 0, alta)) if abs(d.z) < 0.99 else Vector((0, alta, 0))
    v = [tuple(a + b + c) for a in (p, q) for c in (Vector(), u) for b in (-s, s)]
    kit.add(m, v, [[0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]] + ([[0, 2, 3, 1], [4, 5, 7, 6]] if capi else []))


def asta(m, p, q, s=0.12):
    """profilo quadro fra due punti, senza capi: quattro facce."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    a = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized() * s / 2
    b = d.cross(a).normalized() * s / 2
    v = [tuple(c + k) for c in (p, q) for k in (a + b, a - b, -a - b, -a + b)]
    kit.add(m, v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def tubo(m, pts, r, seg=10, capi=True):
    """tubo che segue una spezzata; r può essere un numero o uno per punto."""
    P = [Vector(p) for p in pts]
    R = r if isinstance(r, (list, tuple)) else [r] * len(P)
    dirs = [((P[min(i + 1, len(P) - 1)] - P[i]).normalized() + (P[i] - P[max(i - 1, 0)]).normalized() if 0 < i < len(P) - 1 else (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])).normalized()
            for i in range(len(P))]
    a = dirs[0].cross(Vector((0, 0, 1)) if abs(dirs[0].z) < 0.9 else Vector((0, 1, 0))).normalized()
    v = []
    for i, (p, d) in enumerate(zip(P, dirs)):
        a = (a - d * a.dot(d)).normalized()
        b = d.cross(a)
        k = 1.0 if i in (0, len(P) - 1) else 1 / max(0.6, d.dot((P[i] - P[i - 1]).normalized()))       # nel gomito la sezione si allarga un po'
        v += [tuple(p + (a * math.cos(t) + b * math.sin(t)) * R[i] * (1 + (k - 1) * 0.5)) for t in (2 * math.pi * j / seg for j in range(seg))]
    f = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(len(P) - 1) for j in range(seg)]
    kit.add(m, v, f + ([list(range(seg))[::-1], list(range((len(P) - 1) * seg, len(P) * seg))] if capi else []))


def ringhiera(pts, h=1.1, passo=2.6, chiusa=False):
    pts = list(pts) + ([pts[0]] if chiusa else [])
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q)
        if L < 0.05:
            continue
        for k in (0.55, 1.0):
            asta(RING, (p[0], p[1], p[2] + h * k), (q[0], q[1], q[2] + h * k), 0.07)
        n = max(1, round(L / passo))
        for i in range(n):
            t = i / n
            c = [p[j] + (q[j] - p[j]) * t for j in range(3)]
            asta(RING, c, (c[0], c[1], c[2] + h), 0.07)


giro_box = lambda e0, e1, n0, n1, z: [(e0, n0, z), (e1, n0, z), (e1, n1, z), (e0, n1, z)]
giro_cil = lambda e, n, r, z, seg=16: [(e + r * math.cos(2 * math.pi * i / seg), n + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]


def piano(e0, e1, n0, n1, z, ring=True, m="t_nero"):
    """ballatoio di grigliato con la ringhiera attorno."""
    box(m, e0, e1, n0, n1, z - 0.18, z)
    if ring:
        ringhiera(giro_box(e0, e1, n0, n1, z), chiusa=True)


def ballatoio(e, n, r0, r1, z, seg=16, m="t_nero", ring=True):
    """anello di grigliato attorno a un cilindro."""
    a, b = giro_cil(e, n, r0, z, seg), giro_cil(e, n, r1, z, seg)
    v = a + b + [(x, y, z - 0.18) for x, y, z in b]
    kit.add(m, v, [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)] + [[seg + i, seg + (i + 1) % seg, 2 * seg + (i + 1) % seg, 2 * seg + i] for i in range(seg)]
            + [[2 * seg + i, 2 * seg + (i + 1) % seg, (i + 1) % seg, i] for i in range(seg)])
    if ring:
        ringhiera(b, chiusa=True)


def scala(p, q, larga=1.0, m="t_nero"):
    scatola(m, p, q, larga, 0.16)
    d = Vector((q[0] - p[0], q[1] - p[1], 0)).normalized()
    s = Vector((d.y, -d.x, 0)) * larga / 2
    for k in (-1, 1):
        ringhiera([tuple(Vector(p) + s * k), tuple(Vector(q) + s * k)])


def traliccio(m, p, q, w, h, campate, s=0.16):
    """trave reticolare: quattro correnti, diagonali sui fianchi, traversi sotto."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    k = Vector((d.y, -d.x, 0)).normalized() * w / 2
    u = Vector((0, 0, h))
    for a in (k, -k):
        asta(m, p + a, q + a, s)
        asta(m, p + a + u, q + a + u, s)
        for i in range(campate):
            x, y = p.lerp(q, i / campate), p.lerp(q, (i + 1) / campate)
            asta(m, x + a + (u if i % 2 else Vector()), y + a + (Vector() if i % 2 else u), s * 0.7)
            asta(m, x + a, x + a + u, s * 0.7)
    for i in range(campate + 1):
        x = p.lerp(q, i / campate)
        asta(m, x + k, x - k, s * 0.7)


def pilone(m, e, n, z0, z1, w0, w1, piani, s=0.22):
    """torre a traliccio."""
    P = lambda i, j: Vector((e + (w0 + (w1 - w0) * j / piani) / 2 * (1 if i in (0, 3) else -1), n + (w0 + (w1 - w0) * j / piani) / 2 * (1 if i < 2 else -1), z0 + (z1 - z0) * j / piani))
    for i in range(4):
        asta(m, P(i, 0), P(i, piani), s)
        for j in range(piani):
            a, b = (i, (i + 1) % 4) if j % 2 else ((i + 1) % 4, i)
            asta(m, P(a, j), P(b, j + 1), s * 0.55)
            asta(m, P(i, j + 1), P((i + 1) % 4, j + 1), s * 0.55)


def cavalletto(m, e, n, z, larga, lungo_n=False, s=0.4):
    """gambe a V rovesciata sotto un nastro."""
    k = larga / 2 + z * 0.06
    for a in (-1, 1):
        asta(m, (e, n + a * k, 0) if lungo_n else (e + a * k, n, 0), (e, n + a * larga / 2, z) if lungo_n else (e + a * larga / 2, n, z), s)
    for t in (0.35, 0.7):
        w = k + (larga / 2 - k) * t
        asta(m, (e, n - w, z * t) if lungo_n else (e - w, n, z * t), (e, n + w, z * t) if lungo_n else (e + w, n, z * t), s * 0.6)


def lamiera(m, e0, e1, n0, n1, z0, z1, fasce=(), spigoli="t_bruno", banda="t_fascia", tetto=TETTO):
    """volume rivestito di lamiera: scossaline orizzontali sporgenti, spigoli scuri, bordo del tetto."""
    box(m, e0, e1, n0, n1, z0, z1)
    for z in fasce:
        box(banda, e0 - 0.07, e1 + 0.07, n0 - 0.07, n1 + 0.07, z - 0.35, z + 0.35)
    if spigoli:
        for e in (e0, e1):
            for n in (n0, n1):
                box(spigoli, e - 0.16, e + 0.16, n - 0.16, n + 0.16, z0, z1 + 0.05)
    box(spigoli or "t_infissi", e0 - 0.1, e1 + 0.1, n0 - 0.1, n1 + 0.1, z1, z1 + 0.25)
    box(tetto, e0 + 0.35, e1 - 0.35, n0 + 0.35, n1 - 0.35, z1 + 0.1, z1 + 0.5)


def aperture(m, lato, fisso, spazi, z0, z1, fuori=0.05, cornice=None):
    """pannelli scuri (porte, finestre) su una facciata: lato N/S/E/O, fisso = quota della facciata, spazi = [(da, a)]."""
    for a, b in spazi:
        for mm, k, g in ((cornice, 0.6, 0.14), (m, 1.0, 0.0)) if cornice else ((m, 1.0, 0.0),):
            f = fuori * k
            c = {"N": (a - g, b + g, fisso - 0.1, fisso + f), "S": (a - g, b + g, fisso - f, fisso + 0.1), "E": (fisso - 0.1, fisso + f, a - g, b + g), "O": (fisso - f, fisso + 0.1, a - g, b + g)}[lato]
            box(mm, *c, z0 - g, z1 + g)


URTI = {"v": [], "f": []}
PIANTE = []                                                     # piante delle collisioni che partono da terra: lì niente alberi e lampioni


def urto(pts, z0, z1):
    """collisione: prisma semplice con la pianta data."""
    o, n = len(URTI["v"]), len(pts)
    if z0 < 3:
        PIANTE.append(list(pts))
    URTI["v"] += [(e, m, z) for z in (z0, z1) for e, m in pts]
    larga = max(max(p[k] for p in pts) - min(p[k] for p in pts) for k in (0, 1))
    if z0 > 0:                                                                       # il fondo a terra e la cima dei pilastri non si toccano mai
        URTI["f"] += [[o + i for i in range(n)][::-1]]
    if larga > 1.2:
        URTI["f"] += [[o + n + i for i in range(n)]]
    URTI["f"] += [[o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i] for i in range(n)]


urto_box = lambda e0, e1, n0, n1, z0, z1: urto([(e0, n0), (e1, n0), (e1, n1), (e0, n1)], z0, z1)
urto_cil = lambda e, n, r, z0, z1, seg=12: urto([p[:2] for p in giro_cil(e, n, r / math.cos(math.pi / seg) * 0.99, 0, seg)], z0, z1)


def urto_asse(p, q, larga, alta):
    o = len(URTI["v"])
    tmp, kit.parts = kit.parts, {}
    scatola("x", p, q, larga, alta)
    v, f = kit.parts["x"]
    kit.parts = tmp
    URTI["v"] += v
    URTI["f"] += [[i + o for i in g] for g in f]


# ---- 1. linea del forno -------------------------------------------------------------------------------------------------
def torre():
    """torre di preriscaldo: 23,6 x 18,7 m con gli spigoli tondi, 75 m di calcestruzzo, vani aperti a levante e a ponente."""
    e0, e1, n0, n1, r, H = 66.0, 89.6, 33.5, 52.2, 3.6, 75.0
    HB, taglio = 69.8, 79.0                                                          # a ponente della striscia azzurra il muro è più basso
    va, vb = 38.6, 45.2                                                              # i vani, da n a n
    giro = []
    for ce, cn, t0 in ((e1 - r, n1 - r, 0), (e0 + r, n1 - r, 90), (e0 + r, n0 + r, 180), (e1 - r, n0 + r, 270)):
        giro += [(ce + r * math.cos(math.radians(t0 + a)), cn + r * math.sin(math.radians(t0 + a))) for a in np.linspace(0, 90, 7)]
    for a, b in zip(giro, giro[1:] + giro[:1]):
        if abs(a[0] - b[0]) < 0.01 and abs(a[1] - b[1]) > 5:                          # le due facce coi vani si fanno a pezzi
            continue
        if a[0] > taglio > b[0] and a[1] > 50:
            kit.add(TORRE, [(*a, 0), (taglio, n1, 0), (taglio, n1, H), (*a, H)], [[0, 1, 2, 3]])
            a = (taglio, n1)
        h = HB if a[0] <= taglio and a[1] > vb else H
        kit.add(TORRE, [(*a, 0), (*b, 0), (*b, h), (*a, h)], [[0, 1, 2, 3]])
    lev = [(8.9, 18.9), (25.4, 28.8), (32.9, 39.6), (47.0, 49.9), (54.4, 64.6), (69.3, 75.0)]
    pon = [(3.0, 9.0), (30.0, 36.0), (48.2, 53.6), (61.0, 69.0)]
    for x, vani, s in ((e1, lev, 1), (e0, pon, -1)):
        a, b = n0 + r, n1 - r
        faccia = lambda m0, m1, z0, z1: kit.add(TORRE, [(x, m0, z0), (x, m1, z0), (x, m1, z1), (x, m0, z1)], [[0, 1, 2, 3]])
        faccia(a, va, 0, H)
        faccia(vb, b, 0, HB if s < 0 else H)
        z = 0.0
        for z0, z1 in vani + [(H, H)]:
            if z0 > z:
                faccia(va, vb, z, z0)
            if z1 > z0:                                                              # mazzette del vano e buio dentro
                d = x - s * 4.5
                kit.add(TORRE, [(x, va, z0), (x, va, z1), (x - s * 0.6, va, z1), (x - s * 0.6, va, z0), (x, vb, z0), (x, vb, z1), (x - s * 0.6, vb, z1), (x - s * 0.6, vb, z0)],
                        [[0, 1, 2, 3], [4, 7, 6, 5], [0, 3, 7, 4], [1, 5, 6, 2]])
                y = x - s * 0.6
                kit.add("t_scuro", [(y, va, z0), (y, vb, z0), (y, vb, z1), (y, va, z1), (d, va, z0), (d, vb, z0), (d, vb, z1), (d, va, z1)],
                        [[4, 5, 6, 7], [0, 4, 7, 3], [1, 2, 6, 5], [3, 7, 6, 2]] if z1 < H else [[4, 5, 6, 7], [0, 4, 7, 3], [1, 2, 6, 5]])
                kit.add("t_zinco", [(y, va, z0), (y, vb, z0), (d, vb, z0), (d, va, z0)], [[0, 1, 2, 3]])
                ringhiera([(x - s * 0.3, va + 0.1, z0), (x - s * 0.3, vb - 0.1, z0)])
            z = z1
    # dentro i vani: i due condotti d'argento di quello alto, una scaletta e qualche tubo negli altri
    for n in (40.3, 43.5):
        tubo("t_acciaio", [(87.6, n, 54.4), (87.6, n, 64.6)], 1.25, 12, False)
        for z in (56.5, 59.5, 62.5):
            tubo("t_zinco", [(87.6, n, z), (87.6, n, z + 0.3)], 1.36, 12)
    scala((87.8, 39.4, 33.0), (87.8, 43.6, 37.0), 0.9, "t_giallo")
    tubo("t_ruggine", [(87.0, 38.7, 35.6), (87.0, 45.1, 35.6)], 0.5, 8)
    tubo("t_zinco", [(68.6, 40.0, 61.0), (68.6, 40.0, 69.0)], 1.2, 10, False)
    aperture("t_scuro", "E", e1, [(46.4, 47.5)], 31.4, 33.6)
    aperture("t_portone", "N", n1, [(70, 73)], 0, 3.2)
    # strisce verticali azzurre: quella chiara a tramontana, quella blu a mezzogiorno
    box("t_azzurro", 79.0, 80.4, n1 - 0.05, n1 + 0.10, 0, HB)
    box("t_blu", 80.0, 81.6, n0 - 0.12, n0 + 0.05, 0, H - 4)
    # scala ocra a sbalzo sull'angolo di mezzogiorno
    piano(e1, e1 + 2.6, 40.0, 45.6, 47.0, m="t_ocra")
    scala((e1 + 1.4, 40.4, 47.0), (e1 + 1.4, 35.2, 43.0), 1.6, "t_ocra")
    piano(e1 - 1.0, e1 + 2.6, 30.8, 35.4, 43.0, m="t_ocra")
    piano(e1 - 1.0, e1 + 2.6, 30.8, 35.4, 45.6, m="t_ocra")
    for n in (31.0, 35.2):
        for e in (e1 - 0.8, e1 + 2.4):
            asta("t_ocra", (e, n, 42.6), (e, n, 46.6), 0.18)
        asta("t_ocra", (e1 + 2.4, n, 42.6), (e1 - 0.4, max(n, 34.4), 38.6), 0.18)
    for n in (40.4, 45.2):
        asta("t_ocra", (e1 + 2.4, n, 46.8), (e1, n, 44.0), 0.18)
    greco, resto = [p for p in giro if p[0] > taglio and p[1] > vb], [p for p in giro if p[1] < vb]
    kit.slab(TETTO, greco + [(taglio, n1), (taglio, vb), (e0, vb)] + resto, H - 0.4, H)
    basso = [p for p in giro if p[0] <= taglio and p[1] > vb]
    kit.slab(TETTO, [(taglio, n1)] + basso + [(e0, vb), (taglio, vb)], HB - 0.4, HB - 0.05)
    kit.add(TORRE, [(taglio, vb, HB - 0.4), (taglio, n1, HB - 0.4), (taglio, n1, H), (taglio, vb, H), (e0, vb, HB - 0.4), (e0, vb, H)], [[0, 1, 2, 3], [0, 3, 5, 4]])
    for a, b in zip([(taglio, n1)] + basso, basso):                                  # il muro visto da dentro
        kit.add(TORRE, [(b[0], b[1] - 0.3, HB - 0.2), (a[0], a[1] - 0.3, HB - 0.2), (a[0], a[1] - 0.3, HB), (b[0], b[1] - 0.3, HB)], [[0, 1, 2, 3]])
    # corpo basso ai piedi, a tramontana
    lamiera(LAM, 67.4, 88.0, 53.0, 56.0, 0, 5.2, spigoli=None)
    aperture("t_infissi", "N", 56.0, [(70, 74), (77, 81), (83.5, 86.5)], 0.4, 3.6)
    urto(giro[::3], 0, H)
    urto_box(67.4, 88.0, 53.0, 56.0, 0, 5.4)


def cima():
    """in cima alla torre: castello d'acciaio, cicloni d'argento, i due colli d'oca ocra e il camino bianco e rosso."""
    for e in (69.5, 77.5, 87.6):
        for n in (35.0, 43.0, 51.0):
            asta("t_nero", (e, n, 69.8 if e < 79 and n > 45.2 else 75), (e, n, 84), 0.42)
    for z in (78.4, 81.2, 84.0):
        for n in (35.0, 43.0, 51.0):
            asta("t_nero", (69.5, n, z), (87.6, n, z), 0.36)
        for e in (69.5, 77.5, 87.6):
            asta("t_nero", (e, 35.0, z), (e, 51.0, z), 0.36)
    for e0, n0, e1, n1 in ((69.5, 51, 77.5, 51), (87.6, 35, 87.6, 43), (87.6, 51, 87.6, 43), (69.5, 35, 77.5, 35), (69.5, 35, 69.5, 43)):
        asta("t_nero", (e0, n0, 75), (e1, n1, 81.2), 0.2)
        asta("t_nero", (e1, n1, 75), (e0, n0, 81.2), 0.2)
    piano(67.0, 88.6, 34.4, 51.4, 78.4)
    kit.slab("t_nero", [(74, 32.6), (89, 32.6), (91.6, 35.4), (91.6, 50.4), (89, 53.4), (78, 53.4), (74, 50)], 83.8, 84.0)
    ringhiera([(74, 32.6, 84), (89, 32.6, 84), (91.6, 35.4, 84), (91.6, 50.4, 84), (89, 53.4, 84), (78, 53.4, 84), (74, 50, 84)], chiusa=True)
    ringhiera([(79.2, 51.8, 75), (86.0, 51.8, 75), (89.2, 48.6, 75), (89.2, 45.4, 75)])
    ringhiera([(89.2, 38.4, 75), (89.2, 37.0, 75), (86.0, 33.9, 75), (69.6, 33.9, 75), (66.4, 37.0, 75), (66.4, 45.0, 75), (78.8, 45.0, 75)])
    # cicloni di sotto
    for e, n, r in ((74.6, 48.4, 2.9), (80.6, 38.0, 2.9)):
        z = 69.8 if n > 45.2 else 75.0
        tornio("t_acciaio", e, n, [(z, 1.0), (z + 4.4, r * 0.86), (z + 4.4, r), (83.8, r)], 14)
        for z in (78.6, 80.8, 83.0):
            tornio("t_zinco", e, n, [(z, r + 0.1), (z + 0.25, r + 0.1)], 14)
    # cicloni alti
    for e, n, z0, z1 in ((84.0, 48.0, 87.6, 96.6), (81.6, 37.4, 86.6, 94.4)):
        r = 2.6
        tornio("t_acciaio", e, n, [(z0 - 3.6, 1.1), (z0, r), (z1, r), (z1 + 0.5, r * 0.75)], 16)
        for z in np.linspace(z0 + 0.6, z1 - 0.6, 5):
            tornio("t_zinco", e, n, [(z, r + 0.12), (z + 0.28, r + 0.12)], 16)
        ballatoio(e, n, r, r + 1.2, z0 + 3.2, 12)
    # castelletto fra i due cicloni
    for e in (79.0, 83.4):
        for n in (41.0, 44.4):
            asta("t_zinco", (e, n, 84), (e, n, 95), 0.22)
    for z in (87.5, 91.2, 95.0):
        piano(79.0, 83.4, 41.0, 44.4, z, m="t_zinco")
    for z in (84.0, 87.5, 91.2):
        asta("t_zinco", (83.4, 41.0, z), (83.4, 44.4, z + 3.6), 0.14)
        asta("t_zinco", (83.4, 44.4, z), (83.4, 41.0, z + 3.6), 0.14)
        asta("t_zinco", (79.0, 44.4, z), (83.4, 44.4, z + 3.6), 0.14)
    # colli d'oca
    tubo("t_ocra", [(84.0, 48.0, 97.0), (83.7, 48.1, 98.4), (82.6, 48.2, 99.6), (80.8, 48.4, 100.0), (79.0, 48.6, 99.0), (77.7, 48.8, 97.0), (75.9, 49.0, 92.0), (73.6, 49.3, 84.0), (72.0, 49.6, 78.0), (70.2, 49.6, 69.9)],
         [1.8, 1.8, 1.8, 1.75, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7], 12)
    for a, b in (((76.5, 48.95, 93.6), (76.3, 48.97, 93.1)), ((73.75, 49.28, 84.6), (73.6, 49.3, 84.0)), ((72.6, 49.5, 80.3), (72.4, 49.53, 79.7))):
        tubo("t_ruggine", [a, b], 1.95, 12)
    tubo("t_ocra", [(81.6, 37.4, 94.8), (81.2, 37.9, 96.2), (79.9, 39.0, 97.0), (78.2, 40.2, 96.0), (76.6, 41.2, 92.5), (74.6, 42.2, 85.0), (73.4, 42.6, 78.0), (73.4, 42.6, 75.0)], 1.35, 10)
    # camino: 100 m, diametro 5
    e, n = 69.6, 36.4
    tornio("t_zinco", e, n, [(74.5, 2.5), (90.6, 2.5)], 20)
    for z0, z1, c in ((90.6, 93.1, "vernice"), (93.1, 95.6, "rosso"), (95.6, 98.4, "vernice"), (98.4, 100.0, "nero")):
        tornio("t_" + c, e, n, [(z0, 2.5), (z1, 2.5)], 20)
    tornio("t_scuro", e, n, [(100.0, 2.3), (100.02, 0.1)], 20)
    ballatoio(e, n, 2.5, 4.2, 87.0, 16)
    ballatoio(e, n, 2.5, 3.5, 98.6, 16)
    for z in (77.5, 81.5, 85.0):
        tornio("t_nero", e, n, [(z, 2.62), (z + 0.3, 2.62)], 20)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        box("t_rosso", e + 3.4 * math.cos(a) - 0.2, e + 3.4 * math.cos(a) + 0.2, n + 3.4 * math.sin(a) - 0.2, n + 3.4 * math.sin(a) + 0.2, 99.6, 100.1)


def forno():
    """forno rotante: cilindro bianco di 4,7 m in pendenza su tre pilastri, anelli neri, corona gialla, condotto dell'aria sopra."""
    A, C = Vector((87.2, 42.0, 14.1)), Vector((152.0, 42.0, 12.2))
    P = lambda e: A.lerp(C, (e - A.x) / (C.x - A.x))
    r = 2.35
    tubo("t_forno", [P(87.2), P(152)], r, 24)
    for e in (92.8, 124.0, 144.6):                                                   # anelli di rotolamento coi loro denti
        tubo("t_nero", [P(e), P(e + 1.5)], r + 0.38, 24)
        for k in range(24):
            a = 2 * math.pi * k / 24
            c = P(e + 1.5) + Vector((0, math.cos(a), math.sin(a))) * (r + 0.12)
            asta("t_zinco", c, c + Vector((0.7, 0, 0)), 0.2)
    tubo("t_giallo", [P(105.6), P(107.4)], r + 0.75, 24)                              # corona dentata nel carter giallo
    for k in range(24):
        a = 2 * math.pi * k / 24
        d = Vector((0, math.cos(a), math.sin(a)))
        asta("t_giallo", P(105.5) + d * (r + 0.85), P(107.5) + d * (r + 0.85), 0.24)
    # pilastri di blocchi, col ballatoio
    for e0, e1, h in ((97.8, 110.0, 7.9), (122.2, 130.6, 6.9), (142.4, 148.4, 6.3)):
        box(BLOCCHI, e0, e1, 37.6, 47.0, 0, h - 0.7)
        box(BLOCCHI, e0 - 0.5, e1 + 0.5, 37.1, 47.5, h - 0.7, h)
        urto_box(e0, e1, 37.6, 47.0, 0, h)
        for n in (39.6, 44.4):                                                       # rulli e sopporti sotto l'anello
            e = {97.8: 98.6, 122.2: 124.7, 142.4: 145.3}[e0]
            z = P(e).z - r - 0.9
            tubo("t_nero", [(e - 0.9, n, z), (e + 0.9, n, z)], 0.95, 12)
            box("t_zinco", e - 1.7, e + 1.7, n - 0.8, n + 0.8, h, z - 0.3)
        aperture("t_portone", "N", 47.0, [(e0 + 1.2, e0 + 2.6)], 0, 2.6)
    box("t_nero", 96.0, 150.0, 45.6, 48.8, 6.7, 6.9)
    box("t_nero", 96.0, 150.0, 36.0, 38.0, 6.7, 6.9)
    ringhiera([(114.6, 48.8, 6.9), (150.0, 48.8, 6.9)])
    ringhiera([(96.0, 36.0, 6.9), (150.0, 36.0, 6.9)])
    box("t_nero", 90.0, 98.0, 45.6, 48.4, 7.7, 7.9)
    ringhiera([(90.0, 48.4, 7.9), (100.6, 48.4, 7.9)])
    scala((97.0, 49.6, 7.7), (91.0, 49.6, 10.6), 1.0)
    for e in (100.5, 111.5, 118.0, 134.5, 139.5):
        for n in (37.0, 48.4):
            asta("t_colonna", (e, n, 0), (e, n, 6.7), 0.3)
    asta("t_colonna", (134.5, 48.4, 0), (139.5, 48.4, 6.7), 0.24)
    asta("t_colonna", (139.5, 48.4, 0), (134.5, 48.4, 6.7), 0.24)
    for e in (99.6, 126.6, 130.5, 137.0, 146.8):                                     # motori e ventilatori blu
        tubo("t_blu", [(e, 46.6, 8.2), (e, 48.0, 8.2)], [0.95, 0.55], 12)
        box("t_nero", e - 0.7, e + 0.7, 46.4, 47.6, 6.9, 7.5)
    for e in (121.6, 128.6, 142.0, 149.0):
        box("t_nero", e - 1.1, e + 1.1, 45.9, 46.1, 8.8, 10.0)
    # capanno oliva dei motori della corona
    g = [(101.0, 7.9), (113.4, 7.9), (113.4, 8.4), (110.2, 13.4), (101.0, 14.1)]
    kit.add(OLIVA, [(e, n, z) for n in (45.0, 49.2) for e, z in g], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)])
    box("t_ocra", 100.7, 110.4, 44.7, 49.5, 14.0, 14.2)
    aperture("t_scuro", "N", 49.2, [(111.2, 112.4)], 7.9, 9.9)
    box("t_nero", 100.6, 114.6, 44.8, 50.4, 7.7, 7.9)
    ringhiera([(100.6, 50.4, 7.9), (114.6, 50.4, 7.9)])
    # aria terziaria: condotto d'argento dalla griglia alla torre, l'ultimo pezzo arrugginito
    Q = lambda e: Vector((86.0, 43.4, 27.4)).lerp(Vector((151.5, 43.4, 19.0)), (e - 86.0) / 65.5)
    tubo("t_ruggine", [Q(86), Q(98.4)], 1.36, 14)
    tubo("t_acciaio", [Q(98.4), Q(151.5)], 1.3, 14)
    for e in (98.4, 101.6, 104.6, 107.6, 120.0, 133.4):
        tubo("t_zinco", [Q(e), Q(e + 0.6)], 1.62, 14)
    for e in (111, 115, 124, 128, 137, 141, 145):
        tubo("t_zinco", [Q(e), Q(e + 0.25)], 1.42, 14)
    z = Vector((0, 0, -3.2))
    traliccio("t_colonna", Q(89.8) + z, Q(108.4) + z, 4.2, 1.7, 9, 0.24)
    for n in (42.2, 44.6):
        scatola("t_nero", (108.4, n, Q(108.4).z - 1.95), (150.0, n, Q(150).z - 1.95), 0.28, 0.6)
    for e in (108.4, 121.4, 135.2):
        for n in (38.6, 48.2):
            box("t_colonna", e - 0.28, e + 0.28, n - 0.28, n + 0.28, 0, Q(e).z - 1.6)
            urto_box(e - 0.3, e + 0.3, n - 0.3, n + 0.3, 0, 8)
        box("t_colonna", e - 0.3, e + 0.3, 38.3, 48.5, Q(e).z - 2.4, Q(e).z - 1.7)
    for e in (104.0, 130.0):
        piano(e - 0.9, e + 0.9, 43.0, 45.4, Q(e).z + 1.5, m="t_zinco")
    urto_asse((90, 42, 10.6), (150, 42, 9.4), 4.6, 4.6)


def farina():
    """silo della farina cruda, il mulino e i filtri a ponente della torre, col grande collo d'oca."""
    e, n, r = 73.7, 15.7, 10.2
    cil(TORRE, e, n, 0, 65, r, seg=36)
    ballatoio(e, n, r - 0.1, r + 0.35, 65.0, 36, "t_zinco")
    for a in (35, 100, 200, 300):
        c = math.cos(math.radians(a)) * 6, math.sin(math.radians(a)) * 6
        box("t_zinco", e + c[0] - 1, e + c[0] + 1, n + c[1] - 0.8, n + c[1] + 0.8, 65, 66.8)
    lamiera(LAM, 60.8, 64.4, 19.6, 23.2, 0, 67.5, spigoli=None)                        # elevatore a tazze e scala
    asta("t_zinco", (66.4, 23.6, 0), (66.4, 23.6, 66), 0.9)
    lamiera(LAM, 83.2, 87.8, 13.6, 18.4, 0, 14, spigoli=None)
    tubo("t_verde", [(80.0, 24.0, 30), (80.0, 28.6, 34), (80.0, 33.6, 34)], 0.5, 8)
    urto_cil(e, n, r, 0, 65)
    # filtro e mulino della farina
    N0, N1 = 32.8, 53.0
    box(BIANCO, -6.5, 66.0, N0, N1, 0, 12.5)
    box("t_fascia", -9.4, 66.0, N1 - 0.1, N1 + 0.9, 11.8, 12.5)
    aperture("t_portone", "N", N1, [(56.2, 61.0), (27.9, 36.0), (9.9, 17.6)], 0, 7.0, cornice="t_infissi")
    for a in (51.0, 43.0, 25.0, 6.0, -1.0):                                         # gruppetti di finestrelle a lamelle
        aperture("t_infissi", "N", N1, [(a - 1.3 * k, a - 1.3 * k + 0.8) for k in range(4)], 4.4, 6.6, 0.05, "t_zinco")
    aperture("t_portone", "S", N0, [(46, 50), (56, 61)], 0, 5.0, cornice="t_infissi")
    lamiera(OLIVA, -6.7, 66.1, N0 - 0.2, N1 + 0.2, 12.5, 28.0, (19.6,), None)
    lamiera(OLIVA, 31.0, 45.4, N0 - 0.25, N1 + 0.25, 28.0, 38.5, (29.4,), None)
    ringhiera(giro_box(31.2, 45.2, N0, N1, 38.7), chiusa=True)
    lamiera(OLIVA, -6.75, 5.6, 35.0, N1 + 0.25, 28.0, 38.4, (29.4,), None)
    ringhiera(giro_box(-6.5, 5.4, 35.2, N1, 38.6), chiusa=True)
    ringhiera([(5.6, N1, 28.2), (31, N1, 28.2)])
    ringhiera([(45.4, N1, 28.2), (66, N1, 28.2)])
    # sul tetto: cassoni del filtro, ventola chiara, i due condotti beige verso la torre
    box("t_infissi", 7.2, 17.6, 44.6, 52.0, 28.2, 34.8)
    for k in range(6):
        box("t_ocra", 7.0 + k * 2.08, 7.3 + k * 2.08, 52.0, 52.25, 28.2, 34.8)
    for z in (30.4, 32.6):
        box("t_ocra", 7.0, 17.8, 52.0, 52.22, z, z + 0.25)
    scala((13.0, 53.0, 28.3), (7.4, 53.0, 34.6), 1.0, "t_giallo")
    tornio("t_vernice", 22.6, 47.6, [(28.0, 3.6), (29.2, 3.6), (33.8, 1.2), (35.2, 1.2)], 14)
    tubo("t_vernice", [(24.0, 47.6, 30.4), (31.2, 47.6, 34.2)], 1.3, 10)
    for n, z in ((48.8, 31.2), (43.0, 31.8)):
        tubo("t_ocra", [(45.2, n, z), (50.0, n, z), (53.0, n, z + 1.6), (57.0, n, z + 1.6), (61.0, n, z - 0.4), (66.6, n, z - 0.4)], 2.3, 14)
        for e in (49.6, 57.2, 62.6):
            tubo("t_infissi", [(e, n, z + (1.5 if e == 57.2 else -0.2)), (e + 0.4, n, z + (1.4 if e == 57.2 else -0.4))], 2.55, 14)
    box("t_infissi", 45.6, 48.6, 38.0, 41.0, 28.0, 36.0)
    # separatore e collo d'oca
    e, n = -1.8, 43.6
    tornio(OLIVA, e, n, [(38.4, 3.9), (47.0, 3.9)], 20)
    tornio("t_vernice", e, n, [(47.0, 3.7), (53.0, 2.35), (55.8, 2.2)], 20)
    ballatoio(e, n, 3.9, 5.3, 47.0, 16)
    ballatoio(e, n, 2.3, 3.6, 53.2, 16)
    ballatoio(e, n, 3.9, 4.9, 42.6, 12, "t_zinco")
    scala((2.6, 47.6, 38.6), (2.6, 43.4, 42.6), 0.9, "t_giallo")
    scala((3.0, 40.6, 42.6), (3.0, 45.0, 47.0), 0.9, "t_giallo")
    R, c = 4.4, e + 4.4
    arco = [(c - R * math.cos(t), n, 55.8 + R * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
    tubo("t_vernice", arco + [(c + R, n, 50), (c + R, n, 28)], [2.2] * 13 + [2.1, 2.1], 16)
    for k in (3, 9):
        a, b = Vector(arco[k]), Vector(arco[k]).lerp(Vector(arco[k + 1]), 0.35)
        tubo("t_ruggine", [a, b], 2.42, 16)
    urto_box(-6.7, 66.0, N0 - 0.2, N1 + 0.2, 0, 28.0)
    urto_box(31.0, 45.4, N0 - 0.2, N1 + 0.2, 28.0, 38.5)
    urto_box(-6.7, 5.6, 35.0, N1 + 0.2, 28.0, 47.0)
    # corpi a mezzogiorno: trattamento gas e testata del nastro
    lamiera(OLIVA, -3.9, 29.5, 13.6, 27.0, 0, 23.0, (8.0, 16.0), None)
    aperture("t_scuro", "S", 13.6, [(0, 6), (10, 16), (20, 26)], 0, 5.5, cornice="t_infissi")
    tornio("t_acciaio", -9.6, 22.4, [(0, 2.4), (24, 2.4), (28, 1.0), (34, 1.0)], 16)
    kit.add(BIANCO, [(a, b, z) for a in (32.0, 43.0) for b, z in ((10.0, 0), (32.6, 0), (32.6, 25.5), (28.5, 35.5), (23.0, 35.5), (10.0, 23.0))],
            [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6] for i in range(6)])
    aperture("t_scuro", "S", 10.0, [(34.5, 40.5)], 0, 5.0, cornice="t_infissi")
    urto_box(-3.9, 29.5, 13.6, 27.0, 0, 23.0)
    urto_box(32.0, 43.0, 10.0, 32.6, 0, 24.0)


def griglia():
    """raffreddamento del clinker: capannone di lamiera aperto sotto, silo tondo, ponte."""
    B0 = 7.6
    lamiera(LAM, 149.7, 172.2, 33.9, 51.0, B0, 24.5, (10.9, 17.8))
    lamiera(LAM, 172.2, 183.4, 20.3, 51.0, B0, 34.5, (10.9, 17.8, 24.5, 31.0))
    for e, n in ((153, 48), (157.5, 48), (162, 48), (166.5, 48), (155, 38), (164, 38)):            # sfiati sul tetto
        cil("t_zinco", e, n, 24.9, 26.0, 0.55, seg=8)
        cil("t_nero", e, n, 26.0, 26.25, 0.85, seg=8)
    lamiera(LAM, 174.0, 181.0, 40.0, 46.0, 34.9, 37.0, (), None)
    ringhiera([(149.9, 50.8, 24.8), (172, 50.8, 24.8)])
    ringhiera([(149.9, 50.8, 24.8), (149.9, 34.1, 24.8)])
    ringhiera([(172.4, 50.8, 34.8), (183.2, 50.8, 34.8), (183.2, 20.5, 34.8), (172.4, 20.5, 34.8)], chiusa=True)
    aperture("t_bruno", "O", 149.7, [(48.8, 50.0)], 10.0, 13.2)
    aperture("t_scuro", "O", 149.7, [(41.9, 45.0)], 17.6, 20.8)
    for e in (149.9, 155.6, 161.2, 166.8, 172.2, 177.8, 183.2):
        for n in ([34.2, 42.6, 50.7] if e < 172 else [20.6, 28.0, 34.2, 42.6, 50.7]):
            box("t_colonna", e - 0.3, e + 0.3, n - 0.3, n + 0.3, 0, B0)
            urto_box(e - 0.3, e + 0.3, n - 0.3, n + 0.3, 0, B0)
    for a, b in ((155.6, 161.2), (166.8, 172.2)):
        asta("t_colonna", (a, 50.7, 0), (b, 50.7, B0), 0.34)
    asta("t_acciaio", (151.6, 50.4, 0), (149.8, 50.4, B0 + 1.0), 0.8)
    asta("t_colonna", (183.2, 42.6, 0), (183.2, 50.7, B0), 0.34)
    # le macchine sotto: cassa della griglia, tubi, ballatoi
    box("t_infissi", 152.0, 181.0, 37.4, 46.4, 1.2, 6.2)
    for e in range(154, 181, 3):
        box("t_zinco", e - 0.12, e + 0.12, 46.4, 46.65, 1.2, 6.2)
    for z in (2.9, 4.6):
        box("t_zinco", 152.0, 181.0, 46.4, 46.6, z, z + 0.16)
    aperture("t_giallo", "N", 46.4, [(163.4, 165.6)], 2.0, 3.6, 0.3)
    piano(152.0, 181.0, 46.7, 48.2, 3.4)
    scala((160.6, 49.0, 7.2), (166.6, 49.0, 0.2), 1.1)
    for e in (154.0, 158.5, 170.0, 175.0):
        tubo("t_zinco", [(e, 47.4, 0), (e, 47.4, 1.0), (e, 45.6, 1.8)], 0.7, 10)
    box("t_scuro", 150.2, 183.0, 34.4, 36.6, 0, B0)
    box("t_nero", 149.9, 183.2, 34.1, 50.8, B0 - 0.12, B0 + 0.1)
    box("t_nero", 172.4, 183.2, 20.5, 34.2, B0 - 0.12, B0 + 0.1)
    for e in (152.8, 158.4, 164.0, 169.5, 175.0, 180.5):
        box("t_colonna", e - 0.2, e + 0.2, 34.2, 50.7, B0 - 0.8, B0 - 0.12)
    urto_box(152.0, 181.0, 37.4, 47.8, 0, B0)
    # silo di 40 m
    e, n, r = 202.0, 40.5, 6.5
    cil(CLS, e, n, 0, 40, r, seg=28)
    ballatoio(e, n, r - 0.1, r + 0.5, 40.0, 28, "t_zinco")
    asta("t_zinco", (e + 4.9, n - 4.9, 0), (e + 4.9, n - 4.9, 41), 0.7)
    for a in range(20, 380, 40):
        c = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        s = Vector((c.y, -c.x, 0)) * 1.7
        p = Vector((e, n, 0)) + c * (r + 0.06)
        kit.add("t_scuro", [tuple(p - s), tuple(p + s), tuple(p + s + Vector((0, 0, 9.2))), tuple(p - s + Vector((0, 0, 9.2)))], [[0, 1, 2, 3]])
    lamiera(LAM, 183.4, 196.6, 34.6, 44.4, 24.0, 33.0, (28.5,), None)
    pilone("t_verde", 190.0, 39.5, 0, 24.0, 5.0, 5.0, 5, 0.4)
    for e2, n2 in ((187.6, 37.1), (192.4, 37.1), (187.6, 41.9), (192.4, 41.9)):
        urto_box(e2 - 0.25, e2 + 0.25, n2 - 0.25, n2 + 0.25, 0, 8)
    lamiera(LAM, 198.0, 206.0, 36.6, 44.4, 40.2, 43.0, (), None)
    urto_cil(e, n, r, 0, 40)
    urto_box(149.7, 172.2, 33.9, 51.0, B0, 24.5)
    urto_box(172.2, 183.4, 20.3, 51.0, B0, 34.5)
    urto_box(183.4, 196.6, 34.6, 44.4, 24, 33)
    # cabina elettrica
    box(BIANCO, 149.4, 165.8, 14.0, 29.2, 0, 5.0)
    box(TETTO, 149.1, 166.1, 13.7, 29.5, 5.0, 5.3)
    aperture("t_infissi", "E", 165.8, [(16, 18.4), (20.5, 23), (25, 27.4)], 0, 2.8)
    aperture("t_infissi", "S", 14.0, [(152, 154.4), (158, 160.4)], 0, 2.8)
    urto_box(149.4, 165.8, 14.0, 29.2, 0, 5.3)


# ---- 2. clinker e cemento -----------------------------------------------------------------------------------------------
def clinker():
    e, n, r = 185.9, -43.4, 20.0
    cil(BIANCO, e, n, 0, 45, r, seg=48)
    for z0, z1 in ((32.4, 35.2), (36.6, 37.7)):
        tornio("t_blu", e, n, [(z0, r), (z0, r + 0.16), (z1, r + 0.16), (z1, r)], 48)
    tornio(BIANCO, e, n, [(45.0, r + 0.5), (45.8, r + 0.5), (57.4, 5.4)], 48)
    ringhiera(giro_cil(e, n, r + 0.4, 45.8, 24), chiusa=True)
    for k in range(16):                                                              # nervature del cono e colature
        a = 2 * math.pi * k / 16
        c, s = math.cos(a), math.sin(a)
        asta("t_infissi", (e + r * c, n + r * s, 46.1), (e + 5.4 * c, n + 5.4 * s, 57.6), 0.3)
    tornio(LAM, e, n, [(57.0, 5.6), (64.0, 5.6)], 8)
    tornio(TETTO, e, n, [(64.0, 5.8), (64.3, 5.8)], 8)
    tornio("t_fascia", e, n, [(57.0, 5.8), (57.6, 5.8)], 8)
    tornio("t_infissi", e, n, [(60.4, 5.7), (60.9, 5.7)], 8)
    p, q = (184.5, 28.0, 13.0), (184.5, -37.5, 57.8)
    scatola(LAM, p, q, 3.6, 3.4)
    scatola("t_bruno", (184.5, 28.0, 12.7), (184.5, -37.5, 57.5), 3.8, 0.3)
    for t in (0.30, 0.52):
        c = Vector(p).lerp(Vector(q), t)
        pilone("t_colonna", c.x, c.y, 0, c.z - 0.3, 4.6, 3.4, 5, 0.4)
    box("t_bruno", 183.6, 185.4, n + r - 0.5, n + r + 1.0, 45, 47)
    aperture("t_portone", "S", n - r, [(e - 2.4, e + 2.4)], 0, 5, 0.3)
    urto_cil(e, n, r, 0, 45, 16)
    urto_asse(p, q, 3.6, 3.4)
    # secondo deposito, col cono basso
    e, n, r = 221.5, 12.0, 17.8
    cil(BIANCO, e, n, 0, 12, r, seg=40)
    tornio(TETTO, e, n, [(11.9, r + 0.5), (12.3, r + 0.5), (28.4, 4.0)], 40)
    for k in range(20):
        a = 2 * math.pi * k / 20
        c, s = math.cos(a), math.sin(a)
        asta("t_infissi", (e + r * c, n + r * s, 12.8), (e + 4 * c, n + 4 * s, 28.7), 0.24)
    tornio("t_infissi", e, n, [(27.6, 3.4), (28.6, 3.4)], 8)
    tornio(OLIVA, e, n, [(28.6, 4.6), (34.6, 4.6)], 8)
    tornio("t_bruno", e, n, [(31.4, 4.7), (31.8, 4.7)], 8)
    tornio(TETTO, e, n, [(34.6, 4.8), (34.8, 4.8)], 8)
    scatola(OLIVA, (205.0, 35.4, 34.4), (218.4, 16.6, 30.0), 3.2, 3.2)
    urto_cil(e, n, r, 0, 12, 14)
    o = len(URTI["v"])
    g = giro_cil(e, n, r, 12.0, 14) + giro_cil(e, n, 4.6, 28.4, 14)
    URTI["v"] += g
    URTI["f"] += [[o + i, o + (i + 1) % 14, o + 14 + (i + 1) % 14, o + 14 + i] for i in range(14)]
    box(BIANCO, 220.4, 231.2, -14.4, -4.4, 0, 6.0)
    box(TETTO, 220.1, 231.5, -14.7, -4.1, 6.0, 6.3)
    aperture("t_portone", "S", -14.4, [(223.0, 228.0)], 0, 4.4)
    urto_box(220.4, 231.2, -14.4, -4.4, 0, 6.2)


def cemento():
    """quattro silos del cemento, il ponte che li unisce, il palazzo dell'insacco."""
    for n in (-89.5, -122.0):
        cil(CLS, 276.1, n, 0, 58, 9.0, seg=32)
        ballatoio(276.1, n, 8.9, 9.5, 58.0, 32, "t_zinco")
        for s, a in ((1, "E"), (-1, "O")):                                           # sotto ci passano le cisterne
            aperture("t_scuro", a, 276.1 + s * 8.95, [(n - 2.2, n + 2.2)], 0, 5.2, 0.35, "t_giallo")
        box("t_zinco", 274.0, 278.0, n - 1.6, n + 1.6, 58, 60.4)
        urto_cil(276.1, n, 9.0, 0, 58, 14)
    lamiera(LAM, 270.4, 281.8, -112.4, -98.7, 0, 60.0, (12, 24, 36, 48), None)
    lamiera(LAM, 272.4, 279.8, -109.5, -101.5, 60.0, 63.6, (), None)
    tubo("t_zinco", [(283.2, -103.0, 0), (283.2, -103.0, 62)], 0.75, 10)
    for z in range(6, 58, 6):                                                        # scala esterna fra i silos
        k = (z // 6) % 2
        scala((283.0 + 0.6, -99.0 - 5 * k, z), (283.0 + 0.6, -104.0 + 5 * k, z + 6), 1.0, "t_zinco")
    urto_box(270.4, 282.0, -112.4, -98.7, 0, 63)
    box(BIANCO, 267.0, 270.4, -112.2, -101.0, 0, 9.0)
    # silos piccoli
    for n in (18.7, 34.1):
        cil(CLS, 276.2, n, 0, 36, 6.8, seg=26)
        ballatoio(276.2, n, 6.7, 7.3, 36.0, 26, "t_zinco")
        aperture("t_scuro", "O", 276.2 - 6.75, [(n - 2.0, n + 2.0)], 0, 5.0, 0.35, "t_giallo")
        aperture("t_scuro", "E", 276.2 + 6.75, [(n - 2.0, n + 2.0)], 0, 5.0, 0.35, "t_giallo")
        urto_cil(276.2, n, 6.8, 0, 36, 12)
    lamiera(OLIVA, 272.6, 280.0, 13.4, 24.0, 36.0, 41.6, (), None)
    lamiera(OLIVA, 271.4, 280.6, 29.4, 42.0, 36.0, 43.6, (39.8,), None)
    for e, n, z in ((274.4, 20.6, 41.8), (274.0, 36.0, 43.8)):
        lamiera("t_colonna", e, e + 3.6, n, n + 3.6, z, z + 5.4, (), None, "t_zinco", "t_zinco")
        ringhiera(giro_box(e - 0.6, e + 4.2, n - 0.6, n + 4.2, z + 5.6), chiusa=True)
    ringhiera(giro_box(271.6, 280.4, 29.6, 41.8, 43.9), chiusa=True)
    # ponte del cemento, sul suo pilone
    a, b = (276.2, -80.4, 53.6), (276.2, 13.6, 43.2)
    scatola(OLIVA, a, b, 3.4, 3.0)
    scatola("t_bruno", (a[0], a[1], a[2] - 0.5), (b[0], b[1], b[2] - 0.5), 3.5, 0.5)
    scatola("t_infissi", (a[0], a[1], a[2] + 3.0), (b[0], b[1], b[2] + 3.0), 3.8, 0.2)
    for t in np.linspace(0.04, 0.96, 16):
        c = Vector(a).lerp(Vector(b), t)
        for s in (-1, 1):
            box("t_vetro", c.x + s * 1.68 - 0.06, c.x + s * 1.68 + 0.06, c.y - 0.9, c.y + 0.9, c.z + 1.5, c.z + 2.3)
    pilone("t_zinco", 276.2, -34.0, 0, 48.0, 8.4, 3.2, 9, 0.5)
    for s in (-1, 1):
        for u in (-1, 1):
            urto_box(276.2 + s * 4.2 - 0.4, 276.2 + s * 4.2 + 0.4, -34 + u * 4.2 - 0.4, -34 + u * 4.2 + 0.4, 0, 6)
    urto_asse(a, b, 3.4, 3.0)
    # insacco: corpi ocra a gradoni con le finestre a nastro
    for e0, e1, n0, n1, h, z0 in ((265.3, 292.5, 42.8, 56.2, 22.0, 0), (268.7, 292.5, 56.2, 66.0, 16.0, 0), (292.5, 317.2, 55.3, 66.0, 12.0, 0), (270.4, 283.0, 44.0, 54.0, 27.0, 22.0)):
        lamiera(OLIVA, e0, e1, n0, n1, z0, h, (), None, GIALLINA)
        for z in np.arange(max(z0, 4.6), h - 1.6, 4.4):
            if n1 in (66.0, 56.2) and (n1 == 66.0 or z > 16):
                aperture("t_vetro", "N", n1, [(e0 + 1.0, e1 - 1.0)], z, z + 1.1)
            aperture("t_vetro", "O", e0, [(n0 + 0.9, n1 - 0.9)], z, z + 1.1)
        ringhiera(giro_box(e0 + 0.2, e1 - 0.2, n0 + 0.2, n1 - 0.2, h + 0.3), chiusa=True)
        if z0 == 0:
            urto_box(e0, e1, n0, n1, 0, h)
    aperture("t_scuro", "O", 265.3, [(46.5, 52.5)], 0, 4.0)
    capannone(270.4, 325.0, 66.0, 95.6, 7.4, 9.4, BIANCO, TETTO, asse="e", porte={"O": [(70, 76), (82, 88)], "E": [(72, 78), (84, 90)]}, nastro=True)
    capannone(338.8, 358.4, -4.0, 56.5, 7.0, 8.6, BIANCO, TETTO, asse="n", porte={"O": [(4, 10), (20, 26), (36, 42)], "N": [(345, 352)]})
    for n in (47.0, 53.8):
        scatola(GIALLINA, (292.4, n, 5.0), (339.0, n, 5.0), 2.4, 2.6)
        for e in (302, 314, 326):
            cavalletto("t_colonna", e, n, 5.0, 2.2, True, 0.3)
        urto_asse((317.0, n, 5.0), (339.0, n, 5.0), 2.4, 2.6)
    capannone(277.0, 318.0, -31.8, -8.5, 6.6, 8.0, BIANCO, TETTO, asse="e", porte={"O": [(-24, -17)], "S": [(284, 289), (298, 303)], "N": [(290, 296)]})


def mulini():
    """mulini del cemento: grande scatola di lamiera, silos del clinker sul tetto, camini dei filtri."""
    for e0, e1, n0, n1, z0, z1 in ((179.7, 212.9, -126.8, -87.4, 5.5, 37.0), (195.4, 229.2, -147.3, -100.5, 5.5, 42.0), (229.2, 239.5, -147.3, -127.5, 0, 20.0), (214.9, 222.3, -150.8, -147.3, 0, 26.0)):
        lamiera(LAM, e0, e1, n0, n1, z0, z1, tuple(z for z in (12.0, 20.5, 29.0, 36.0) if z < z1 - 2), None)
        ringhiera(giro_box(e0 + 0.3, e1 - 0.3, n0 + 0.3, n1 - 0.3, z1 + 0.3), chiusa=True)
        if z0:
            box("t_scuro", e0 + 1.6, e1 - 1.6, n0 + 1.6, n1 - 1.6, 0, z0)
            for e in np.arange(e0 + 0.4, e1, (e1 - e0 - 0.8) / 6):
                for n in (n0 + 0.4, n1 - 0.4):
                    box("t_colonna", e - 0.35, e + 0.35, n - 0.35, n + 0.35, 0, z0)
            for n in np.arange(n0 + 0.4, n1, (n1 - n0 - 0.8) / 6):
                for e in (e0 + 0.4, e1 - 0.4):
                    box("t_colonna", e - 0.35, e + 0.35, n - 0.35, n + 0.35, 0, z0)
        urto_box(e0, e1, n0, n1, 0, z1)
    for e in (187.0, 201.0, 215.0):                                                  # le teste dei tre mulini, a tramontana
        box("t_infissi", e - 2.4, e + 2.4, (-87.6 if e < 212 else -100.7), (-86.6 if e < 212 else -99.6), 0, 4.6)
        aperture("t_portone", "N", -86.6 if e < 212 else -99.6, [(e - 1.8, e + 1.8)], 0, 4.0)
    for e0, e1, n0, n1, z0, h in ((181.5, 194.0, -120, -112, 37, 5), (182, 192, -104, -92, 37, 3.4), (199.5, 208, -99, -90, 37, 6.4), (200, 226, -143, -132, 42, 4.6), (206, 214, -126, -116, 42, 6.8), (218, 226, -124, -106, 42, 3.2)):
        lamiera(LAM, e0, e1, n0, n1, z0, z0 + h, (), None)
    for e, n, h, r in ((225, -120, 47, 0.35), (225, -101.5, 48, 0.9), (216, -101.5, 46, 0.62), (194, -98, 43, 0.62), (187, -98, 43.5, 0.9), (199, -146, 45, 0.3), (201, -136, 50, 0.3), (220, -137, 50, 0.3), (227, -128, 46, 0.3)):
        cil("t_acciaio", e, n, 36 if h < 44 else 41, h, r, seg=10)
        tornio("t_zinco", e, n, [(h - 0.5, r + 0.12), (h, r + 0.12)], 10)
    for e in (194.0, 199.0):                                                         # additivi e solfato
        cil("t_acciaio", e, -129.6 + 3.2, 0, 5.0, 1.9, seg=12)
    cil("t_acciaio", 189.3, -144.6, 0, 18, 2.6, seg=14)
    urto_cil(189.3, -144.6, 2.6, 0, 18, 8)
    # nastro dei costituenti: dalla tramoggia sale fino in cima ai mulini
    p, q = (45.0, -138.5, 2.4), (196.0, -138.5, 36.0)
    scatola(GIALLINA, p, q, 3.6, 3.0)
    scatola("t_bruno", (45.0, -138.5, 2.1), (196.0, -138.5, 35.7), 3.7, 0.3)
    for e in (66, 86, 106, 126, 146, 166, 182):
        z = 2.4 + (e - 45) / 151 * 33.6
        cavalletto("t_colonna", e, -138.5, z - 0.3, 3.2, True)
        for s in (-1, 1):
            urto_box(e - 0.3, e + 0.3, -138.5 + s * (1.6 + z * 0.06) - 0.3, -138.5 + s * (1.6 + z * 0.06) + 0.3, 0, 4)
    urto_asse(p, q, 3.6, 3.0)
    scatola(LAM, (229.0, -107.0, 9.0), (270.6, -107.0, 9.0), 4.0, 3.0)
    for e in (241, 254):
        cavalletto("t_colonna", e, -107.0, 9.0, 3.4, True)
    urto_asse((229.0, -107.0, 9.0), (270.6, -107.0, 9.0), 4.0, 3.0)
    # serbatoio nella sua vasca
    cil("t_ocra", 256.8, -43.5, 0, 15.4, 8.2, seg=28)
    tornio("t_infissi", 256.8, -43.5, [(15.4, 8.3), (15.7, 8.3), (16.8, 0.2)], 28)
    for z in (4, 8, 12):
        tornio("t_infissi", 256.8, -43.5, [(z, 8.27), (z + 0.2, 8.27)], 28)
    ringhiera(giro_cil(256.8, -43.5, 8.1, 15.7, 16), chiusa=True)
    urto_cil(256.8, -43.5, 8.2, 0, 15.6, 12)
    muro([(239.2, -28.6), (270.4, -28.6), (272.6, -52.0), (264.0, -60.0), (239.2, -60.0), (239.2, -28.6)], 1.5, 0.35)
    box(BLOCCHI, 227.1, 236.6, -51.5, -39.9, 0, 5.4)
    box(TETTO, 226.8, 236.9, -51.8, -39.6, 5.4, 5.7)
    aperture("t_portone", "O", 227.1, [(-47, -44)], 0, 3)
    urto_box(227.1, 236.6, -51.5, -39.9, 0, 5.6)


def vecchia_linea():
    """gruppo vecchio: due silos delle ceneri, castello di cemento coi vani vuoti, torri nere."""
    for e, n, r in ((130.0, -19.5, 6.5), (128.9, -37.0, 8.4)):
        cil(CLS, e, n, 0, 29.5, r, seg=26)
        ballatoio(e, n, r - 0.1, r + 0.5, 29.5, 26, "t_zinco")
        box("t_infissi", e - 1.6, e + 1.6, n - 1.4, n + 1.4, 29.5, 32.4)
        urto_cil(e, n, r, 0, 29.5, 12)
    for z in (6.5, 13.0, 19.5, 25.6):                                                # telaio di cemento a quattro piani
        box(CLS, 139.0, 157.6, -45.6, -11.4, z - 0.5, z)
        ringhiera([(157.4, -45.4, z), (157.4, -11.6, z), (139.2, -11.6, z)])
    for e in (139.6, 148.2, 157.0):
        for n in (-45.0, -36.8, -28.4, -20.0, -12.0):
            box(CLS, e - 0.4, e + 0.4, n - 0.4, n + 0.4, 0, 25.6)
            urto_box(e - 0.4, e + 0.4, n - 0.4, n + 0.4, 0, 8)
    urto_box(139.0, 157.6, -45.6, -11.4, 25.1, 25.6)
    box(CLS, 139.6, 157.0, -45.0, -36.8, 6.5, 25.6)
    box(CLS, 148.2, 157.0, -20.0, -12.0, 0, 13.0)
    aperture("t_scuro", "E", 157.0, [(-18.6, -13.6)], 7.4, 11.6)
    aperture("t_scuro", "E", 157.0, [(-43.6, -38.2)], 14.2, 18.4)
    for e, n, r, z0, z1 in ((146.0, -24.0, 2.5, 6.5, 37.0), (152.4, -31.0, 2.0, 13.0, 35.0), (143.0, -32.6, 1.7, 13.0, 33.0)):
        tornio("t_nero", e, n, [(z0, r * 0.5), (z0 + 5, r), (z1 - 1.5, r), (z1, r * 0.6)], 14)
        for z in (27.6, z1 - 3.6):
            ballatoio(e, n, r, r + 1.6, z, 10, "t_nero")
        cil("t_nero", e, n, z1, z1 + 2.4, 0.4, seg=8)
        tubo("t_nero", [(e, n, z1 - 0.6), (e - 1.6, n + 1.4, z1 + 1.0), (e - 3.0, n + 2.4, z1 - 1.0), (e - 3.0, n + 2.4, 25.6)], 0.6, 8)
    for e, n in ((141, -14), (155, -42), (155, -25)):
        pilone("t_ruggine", e, n, 25.6, 34.0, 3.4, 3.4, 3, 0.26)
    piano(153.0, 157.4, -44.2, -39.8, 34.0, m="t_ruggine")
    k = [(-45.0, 25.6), (-37.0, 25.6), (-37.0, 31.0), (-41.0, 33.6), (-45.0, 31.0)]          # la casetta col tetto a punta
    kit.add(CLS, [(e, n, z) for e in (141.0, 148.0) for n, z in k], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)])
    aperture("t_scuro", "E", 148.0, [(-43.4, -38.6)], 26.4, 30.0)
    lamiera(LAM, 142.6, 163.0, -58.6, -51.8, 0, 9.0, (), None)
    lamiera(LAM, 142.6, 150.0, -58.6, -51.8, 9.0, 26.0, (17.0,), None)
    scatola(GIALLINA, (148.0, -58.0, 24.0), (118.0, -76.0, 15.0), 2.6, 2.4)
    urto_box(142.6, 163.0, -58.6, -51.8, 0, 9.0)
    urto_box(142.6, 150.0, -58.6, -51.8, 9.0, 26.0)
    # deposito dei costituenti, tetto a quattro falde
    e0, e1, n0, n1 = 82.2, 154.0, -94.8, -60.6
    v = [(e0 - 0.6, n0 - 0.6, 10), (e1 + 0.6, n0 - 0.6, 10), (e1 + 0.6, n1 + 0.6, 10), (e0 - 0.6, n1 + 0.6, 10), (e0 + 6, -74.5, 17.2), (e1 - 6, -74.5, 17.2)]
    kit.add(TETTO, v, [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4], [3, 2, 1, 0]])
    box(BLOCCHI, e0, e1, n0, n1, 0, 3.2)
    box(LAM, e0 + 0.1, e1 - 0.1, n0 + 0.1, n1 - 0.1, 3.2, 10)
    for e in np.linspace(e0 + 0.3, e1 - 0.3, 9):
        for n in (n0, n1):
            box("t_infissi", e - 0.25, e + 0.25, n - 0.2, n + 0.2, 0, 10)
    aperture("t_scuro", "S", n0, [(92.6, 99.6), (110.6, 117.6), (128.6, 135.6)], 0, 6.4, cornice="t_infissi")
    aperture("t_scuro", "N", n1, [(101.6, 108.6), (137.6, 143.0)], 0, 6.0, cornice="t_infissi")
    urto_box(e0, e1, n0, n1, 0, 10)
    urto_box(e0 + 6, e1 - 6, -82, -68, 10, 16)
    # mulino del carbone e i suoi annessi
    lamiera(LAM, 62.6, 106.8, -13.0, 2.0, 0, 9.3, (), None)                          # parte bassa e blocco alto: gronde della carta, 9,3 e 19,7
    lamiera(LAM, 73.6, 100.7, -12.9, -3.5, 9.3, 19.7, (14.5,), None)
    ringhiera([(73.8, -12.7, 20.0), (100.5, -12.7, 20.0), (100.5, -3.7, 20.0), (73.8, -3.7, 20.0)], chiusa=True)
    box("t_vernice", 84.8, 91.2, -8.3, -4.9, 19.7, 21.9)
    lamiera(LAM, 100.5, 115.4, -5.0, 2.6, 0, 12.6, (), None)
    tornio("t_acciaio", 103.6, -8.0, [(0, 2.6), (17, 2.6), (18.6, 0.5)], 14)
    tubo("t_acciaio", [(78, -8, 19.6), (78, -8, 22.4), (82, -8, 22.4), (82, -8, 19.6)], 0.8, 10)
    cil("t_acciaio", 96.0, -9.0, 19.6, 28, 0.55, seg=10)
    aperture("t_scuro", "S", -13.0, [(66, 70), (74, 78), (92, 97)], 0, 4.4)
    urto_box(62.6, 106.8, -13.0, 2.0, 0, 9.3)
    urto_box(73.6, 100.7, -12.9, -3.5, 9.3, 19.7)
    urto_box(100.0, 115.4, -10.4, 2.6, 0, 12.6)
    lamiera(OLIVA, 110.8, 125.2, 19.8, 28.4, 0, 27.0, (9.0, 18.0), None)
    for e in (114.2, 121.8):
        cil("t_acciaio", e, 24.1, 27, 34, 2.6, seg=14)
        cil("t_acciaio", e, 24.1, 34, 34.4, 2.7, seg=14)
    lamiera(LAM, 103.0, 115.0, 2.6, 9.8, 0, 6.0, (), None)
    urto_box(110.8, 125.2, 19.8, 28.4, 0, 27.0)
    urto_box(103.0, 115.0, 2.6, 9.8, 0, 6.0)
    capannone(89.2, 100.8, -31.6, -21.6, 5.0, 6.0, BIANCO, TETTO, asse="e", porte={"S": [(93, 97)]})
    for k in range(9):                                                               # la fila di cabine
        e = 72.0 + k * 7.6
        box("t_vernice" if k % 3 else "t_ocra", e, e + 6.0, -55.0, -51.6, 0, 3.0)
        aperture("t_portone", "S", -55.0, [(e + 1, e + 2)], 0, 2.2)
    urto_box(72.0, 138.8, -55.0, -51.6, 0, 3.0)


def nastri():
    """i nastri coperti che attraversano lo stabilimento, la tramoggia dell'essiccatoio, la vasca dell'acqua."""
    p, q = (-25.2, -284.0, 3.0), (37.6, 26.0, 32.0)
    P = lambda t: Vector(p).lerp(Vector(q), t)
    scatola(GIALLINA, p, q, 3.4, 2.7)
    scatola("t_infissi", (p[0], p[1], p[2] + 2.7), (q[0], q[1], q[2] + 2.7), 3.7, 0.14)
    scatola("t_bruno", (p[0], p[1], p[2] - 0.5), (q[0], q[1], q[2] - 0.5), 2.6, 0.5)
    for t in np.linspace(0.12, 0.93, 11):
        c = P(t)
        cavalletto("t_zinco", c.x, c.y, c.z - 0.4, 3.0)
        for s in (-1, 1):
            k = 1.5 + c.z * 0.06
            urto_box(c.x + s * k - 0.3, c.x + s * k + 0.3, c.y - 0.3, c.y + 0.3, 0, 4)
    urto_asse(p, q, 3.4, 2.8)
    # carbone: la tettoia bassa dello scarico, il nastro che da terra sale alla torre delle tramogge, e uno che arriva dal deposito
    capannone(-42.0, -7.2, -4.7, 0.5, 2.2, 3.0, BIANCO, "t_vernice")
    aperture("t_scuro", "O", -42.0, [(-4.0, -0.2)], 0, 1.8)
    p, q = (-8.0, -1.9, 0.2), (101.8, -1.9, 20.6)                                     # pendenza dall'ombra (2023) e da quanto si sposta fra due foto aeree
    scatola("t_vernice", p, q, 2.0, 2.0)
    scatola("t_infissi", (6.0, -0.5, 2.6), (101.8, -0.5, 20.4), 0.8, 0.12)             # passerella
    for e in (12, 38, 49.5, 60):
        cavalletto("t_colonna", e, -1.9, 0.2 + (e + 8) * 20.4 / 109.8, 2.0, True, 0.3)
        k = 1.0 + (0.2 + (e + 8) * 20.4 / 109.8) * 0.06
        for s in (-1, 1):
            urto_box(e - 0.25, e + 0.25, -1.9 + s * k - 0.25, -1.9 + s * k + 0.25, 0, 4)
    for e in (70, 82, 94):                                                            # sopra il tetto basso, accanto al blocco alto
        for n in (-2.7, -1.1):
            asta("t_colonna", (e, n, 9.2), (e, n, 0.3 + (e + 8) * 20.4 / 109.8), 0.26)
    urto_asse(p, q, 2.0, 2.0)
    pilone("t_zinco", 26.6, -1.9, 0, 12.0, 4.8, 4.8, 3, 0.28)                          # dove scarica il nastro del deposito
    piano(24.2, 29.0, -4.3, 0.5, 11.9)
    for e in (24.2, 29.0):
        for n in (-4.3, 0.5):
            urto_box(e - 0.25, e + 0.25, n - 0.25, n + 0.25, 0, 4)
    for e in (101.0, 104.4):
        pilone("t_zinco", e, -1.4, 9.2, 24.0, 3.4, 3.4, 4, 0.26)
    piano(99.3, 106.1, -3.1, 0.3, 20.2)
    tubo("t_acciaio", [(103.0, -1.6, 21.4), (105.0, -1.6, 20.0), (107.4, -1.6, 12.4)], 0.6, 10)
    scatola(LAM, (26.6, -250.0, 5.0), (26.6, -1.8, 9.0), 2.6, 2.3)
    for n in (-232, -208, -184, -124, -100, -76, -52, -28):
        cavalletto("t_colonna", 26.6, n, 5.0 + (n + 250) / 62, 2.4, False, 0.3)
    urto_asse((26.6, -250.0, 5.0), (26.6, -1.8, 9.0), 2.6, 2.3)
    lamiera(LAM, 4.0, 45.0, -251.4, -248.0, 4.4, 7.6, (), None)
    for e in (8, 20, 32):
        cavalletto("t_colonna", e, -249.7, 4.4, 3.0, True, 0.3)
    lamiera(LAM, 33.5, 44.0, -266.0, -246.8, 0, 8.6, (), None)
    aperture("t_scuro", "E", 44.0, [(-262, -256)], 0, 5)
    urto_box(33.5, 44.0, -266.0, -246.8, 0, 8.6)
    scatola(LAM, (8.0, -276.0, 11.0), (12.6, -250.0, 5.0), 2.4, 2.2)
    # tubazione su pali
    tubo("t_zinco", [(57.6, 37.0, 6.0), (56.0, 35.0, 6.0), (56.0, 24.0, 6.0), (56.0, -94.0, 6.0), (57.6, -96.4, 6.0), (64.0, -96.4, 6.0)], 0.55, 10)
    for n in range(-90, 24, 14):
        asta("t_infissi", (56.0, n, 0), (56.0, n, 5.5), 0.3)
    # essiccatoio: tramoggia, tamburo, cicloni
    lamiera(LAM, 11.4, 46.6, -141.0, -130.5, 0, 7.0, (), None)
    lamiera(LAM, 12.0, 22.0, -140.4, -131.0, 7.0, 13.0, (), None)
    aperture("t_scuro", "N", -130.5, [(16, 22), (30, 36)], 0, 4.6)
    tubo("t_infissi", [(18.6, -144.0, 5.2), (18.6, -178.0, 4.0)], 2.0, 16)
    for n in (-150.0, -170.0):
        tubo("t_nero", [(18.6, n, 5.0 + (n + 144) * 0.035), (18.6, n - 1.0, 4.96 + (n + 144) * 0.035)], 2.3, 16)
        box(BLOCCHI, 15.6, 21.6, n - 2.2, n + 1.2, 0, 2.4)
    lamiera(LAM, 15.0, 23.0, -186.0, -178.0, 0, 9.0, (), None)
    lamiera(LAM, 36.6, 45.6, -170.0, -152.0, 3.0, 12.4, (), None)
    for e in (37, 45.2):
        for n in (-169.6, -161, -152.4):
            asta("t_colonna", (e, n, 0), (e, n, 3), 0.4)
    for n in (-166.0, -161.0, -156.0):
        cil("t_acciaio", 39.6, n, 12.4, 14.6, 1.1, seg=10)
        cil("t_acciaio", 43.0, n, 12.4, 14.6, 1.1, seg=10)
    tubo("t_acciaio", [(23, -182, 7), (40, -182, 7), (41, -178, 9), (41, -170, 10)], 0.9, 10)
    cil("t_acciaio", 49.0, -161.0, 0, 21, 0.9, seg=12)
    lamiera(LAM, 60.6, 73.4, -190.8, -185.6, 0, 4.6, (), None)
    urto_box(11.4, 46.6, -141.0, -130.5, 0, 7.0)
    urto_box(15.0, 23.0, -186.0, -141.0, 0, 7.4)
    urto_box(36.4, 45.8, -170.0, -152.0, 0, 12.4)
    urto_box(60.6, 73.4, -190.8, -185.6, 0, 4.6)
    # vasca di raffreddamento
    muro([(37.0, -60.4), (49.6, -60.4), (49.6, -26.8), (37.0, -26.8), (37.0, -60.4)], 1.0, 0.35, BLOCCHI)
    kit.add("t_acqua", [(37.2, -60.2, 0.7), (49.4, -60.2, 0.7), (49.4, -27.0, 0.7), (37.2, -27.0, 0.7)], [[0, 1, 2, 3]])
    urto_box(37.0, 49.6, -60.4, -26.8, 0, 0.7)


# ---- 3. officine, uffici, capannoni ---------------------------------------------------------------------------------------
def muro(pts, h, s=0.25, m=BLOCCHI, copertina=None):
    for a, b in zip(pts, pts[1:]):
        scatola(m, (*a, 0), (*b, 0), s, h)
        if copertina:
            scatola(copertina, (*a, h), (*b, h), s + 0.14, 0.12)
        urto_asse((*a, 0), (*b, 0), s, h)


def capannone(e0, e1, n0, n1, h, colmo, pareti, tetto, asse="e", porte=None, nastro=False, aperto=(), dove=0.5):
    """capannone a due falde: asse = verso del colmo; dove = posizione del colmo sulla luce; aperto = lati senza testata."""
    c = (n0 + (n1 - n0) * dove) if asse == "e" else (e0 + (e1 - e0) * dove)
    s = 0.5
    if asse == "e":
        prof, T = [(n0, 0), (n1, 0), (n1, h), (c, colmo), (n0, h)], lambda t, k, z: (t, k, z)
        capi, bordo = (e0, e1), [(n0 - s, h - 0.12), (c, colmo + 0.08), (n1 + s, h - 0.12)]
    else:
        prof, T = [(e0, 0), (e1, 0), (e1, h), (c, colmo), (e0, h)], lambda t, k, z: (k, t, z)
        capi, bordo = (n0, n1), [(e0 - s, h - 0.12), (c, colmo + 0.08), (e1 + s, h - 0.12)]
    v = [T(t, k, z) for t in capi for k, z in prof]
    f = [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in (1, 4)]
    f += [[0, 1, 2, 3, 4]] * (0 not in aperto) + [[9, 8, 7, 6, 5]] * (1 not in aperto)
    kit.add(pareti, v, f)
    w = [T(t, k, z + d) for d in (0, 0.22) for t in (capi[0] - s, capi[1] + s) for k, z in bordo]
    kit.add(tetto, w, [[6, 7, 10, 9], [7, 8, 11, 10], [0, 3, 4, 1], [1, 4, 5, 2], [0, 6, 9, 3], [2, 5, 11, 8], [0, 1, 7, 6], [1, 2, 8, 7], [3, 9, 10, 4], [4, 10, 11, 5]])
    for lato, spazi in (porte or {}).items():
        aperture("t_portone", lato, {"N": n1, "S": n0, "E": e1, "O": e0}[lato], spazi, 0, min(4.6, h - 1.4), cornice="t_infissi")
    if nastro:
        for lato, x, a, b in (("N", n1, e0, e1), ("S", n0, e0, e1), ("E", e1, n0, n1), ("O", e0, n0, n1)):
            aperture("t_vetro", lato, x, [(a + 1.2, b - 1.2)], h - 1.9, h - 0.9)
    if not aperto:
        urto_box(e0, e1, n0, n1, 0, h)


def officine():
    """la lunga officina bianca con la fascia blu, davanti alla torre."""
    e0, e1, n0, n1, h = -3.2, 122.6, 82.7, 103.0, 10.0
    capannone(e0, e1, n0, n1, h, 11.3, BIANCO, TETTO)
    box(BIANCO, e0 - 0.1, e1 + 0.1, n1 - 0.05, n1 + 0.18, h - 0.7, h + 0.5)
    box(BIANCO, e0 - 0.1, e1 + 0.1, n0 - 0.18, n0 + 0.05, h - 0.7, h + 0.5)
    box("t_blu", e0 - 0.06, e1 + 0.06, n0 - 0.06, n1 + 0.06, 6.3, 6.85)
    kit.add(BIANCO, [(e1 + d, n, z) for d in (0, 0.2) for n, z in ((n0, h), (n1, h), (n1, h + 0.5), ((n0 + n1) / 2, 11.7), (n0, h + 0.5))], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)])
    passo = (e1 - e0) / 26
    for i in range(26):
        a = e0 + i * passo
        for lato, n in (("N", n1), ("S", n0)):
            s = 1 if lato == "N" else -1
            aperture("t_vetro", lato, n, [(a + 0.35, a + passo - 0.35)], 7.35, 9.0, 0.03)
            for k in (1, 2, 3):
                e = a + 0.35 + (passo - 0.7) * k / 4
                box("t_infissi", e - 0.05, e + 0.05, min(n, n + s * 0.07), max(n, n + s * 0.07), 7.35, 9.0)
            box("t_infissi", a + 0.35, a + passo - 0.35, min(n, n + s * 0.07), max(n, n + s * 0.07), 8.1, 8.2)
        if i % 2 == 0:
            box("t_vernice", a - 0.08, a + 0.08, n1, n1 + 0.22, 1.6, h - 0.7)
            box("t_infissi", a - 0.25, a + 0.25, n1, n1 + 0.3, 1.0, 1.6)
        if i % 3 == 1:
            aperture("t_infissi", "N", n1, [(a + 1.2, a + 3.2)], 2.4, 4.4, 0.06, "t_zinco")
    aperture("t_portone", "S", n0, [(a, a + 5) for a in (4, 18, 34, 50, 66, 84, 102)], 0, 5, cornice="t_zinco")
    aperture("t_vetro", "E", e1, [(n0 + 1.2, n1 - 1.2)], 7.4, 9.2)
    for n in np.linspace(n0 + 1.2, n1 - 1.2, 9)[1:-1]:
        box("t_infissi", e1, e1 + 0.09, n - 0.05, n + 0.05, 7.4, 9.2)
    aperture("t_vetro", "E", e1, [(86, 89), (96, 99)], 2.4, 4.2, cornice="t_infissi")
    aperture("t_portone", "E", e1, [(91, 94)], 0, 3.4, cornice="t_infissi")


def uffici():
    """palazzina degli uffici sul prato (pannelli bianchi e strisce nere) e palazzina bianca all'ingresso del piazzale."""
    h = 8.6
    box(BIANCO, 165.3, 181.1, 122.8, 135.4, 0, h)
    box(BIANCO, 156.0, 165.3, 120.0, 137.8, 0, h)
    for a in ((165.3, 181.1, 122.8, 135.4), (156.0, 165.3, 120.0, 137.8)):
        box("t_infissi", a[0] - 0.08, a[1] + 0.08, a[2] - 0.08, a[3] + 0.08, h, h + 0.22)
        box(TETTO, a[0] + 0.2, a[1] - 0.2, a[2] + 0.2, a[3] - 0.2, h, h + 0.26)
    box("t_vetro", 166.0, 175.6, 126.0, 135.2, h, h + 2.0)
    for e in (166.0, 169.4, 172.6, 175.4):
        box(BIANCO, e - 0.7, e + 0.7, 125.8, 135.7, h, h + 2.0)
    box("t_infissi", 165.0, 176.4, 125.5, 136.0, h + 2.0, h + 2.25)
    for lato, x, nere in (("N", 135.4, [(178.4, 176.0), (174.2, 172.6), (171.6, 170.6), (169.6, 168.4), (167.6, 166.4)]), ("N", 137.8, [(162.9, 160.4)]),
                          ("S", 122.8, [(179.0, 176.4), (173.6, 171.2), (168.6, 166.2)]), ("S", 120.0, [(162.6, 158.8)]), ("E", 181.1, [(127.4, 130.8)]), ("O", 156.0, [(124.4, 127.0), (131.4, 134.0)])):
        aperture("t_scuro", lato, x, [(min(p), max(p)) for p in nere], 0.3, h - 0.25, 0.06)
        for p in nere:                                                               # vetri e davanzali nelle strisce
            a, b = min(p) + 0.15, max(p) - 0.15
            for z in (1.2, 4.9):
                aperture("t_vetro", lato, x, [(a, b)], z, z + 2.0, 0.10)
                aperture("t_vernice", lato, x, [(a, b)], z + 2.0, z + 2.12, 0.14)
                aperture("t_vernice", lato, x, [(a, b)], z + 0.9, z + 0.98, 0.14)
    for lato, x, a, b in (("N", 135.4, 165.3, 181.1), ("N", 137.8, 156.0, 165.3), ("E", 181.1, 122.8, 135.4), ("O", 156.0, 120.0, 137.8)):
        for t in np.arange(a + 1.35, b - 0.6, 1.35):                                 # giunti dei pannelli
            aperture("t_cordolo", lato, x, [(t - 0.03, t + 0.03)], 0.2, h, 0.02)
    box("t_cordolo", 167.0, 173.0, 135.4, 138.4, 0, 0.32)
    box("t_cordolo", 167.6, 172.4, 138.4, 138.8, 0, 0.16)
    urto_box(165.3, 181.1, 122.8, 135.4, 0, h)
    urto_box(156.0, 165.3, 120.0, 137.8, 0, h)
    # palazzina bianca
    h = 7.6
    P = [(224.6, 81.1), (265.7, 81.1), (265.7, 99.2), (249.3, 99.2), (249.3, 96.5), (241.7, 96.5), (241.7, 103.4), (224.6, 103.4)]
    kit.slab(BIANCO, P, 0, h)
    kit.slab("t_infissi", [(224.4, 80.9), (265.9, 80.9), (265.9, 99.4), (249.1, 99.4), (249.1, 96.7), (241.9, 96.7), (241.9, 103.6), (224.4, 103.6)], h, h + 0.3)
    kit.slab(TETTO, [(224.9, 81.4), (265.4, 81.4), (265.4, 98.9), (249.6, 98.9), (249.6, 96.2), (241.4, 96.2), (241.4, 103.1), (224.9, 103.1)], h, h + 0.33)
    for z in (1.1, 4.7):
        aperture("t_vetro", "N", 103.4, [(a, a + 2.4) for a in (226.0, 229.8, 233.6, 237.4)], z, z + 1.5, cornice="t_infissi")
        aperture("t_vetro", "N", 99.2, [(a, a + 2.4) for a in (251.0, 254.8, 258.6, 262.0)], z, z + 1.5, cornice="t_infissi")
        aperture("t_vetro", "O", 224.6, [(a, a + 2.4) for a in (83, 87.4, 91.8, 96.2, 100)], z, z + 1.5, cornice="t_infissi")
        aperture("t_vetro", "S", 81.1, [(a, a + 2.4) for a in np.arange(227, 262, 4.4)], z, z + 1.5, cornice="t_infissi")
        aperture("t_vetro", "E", 265.7, [(a, a + 2.4) for a in (83, 88, 93)], z, z + 1.5, cornice="t_infissi")
    aperture("t_portone", "N", 96.5, [(244.2, 247.2)], 0, 2.8, cornice="t_vernice")
    box("t_infissi", 251.5, 256.0, 88.0, 92.0, h, h + 1.6)
    urto(P, 0, h)
    # tettoia del parcheggio
    kit.add(LAM, [(e, n, z) for e in (240.6, 266.2) for n, z in ((121.6, 2.6), (134.0, 3.1), (134.0, 3.25), (121.6, 2.75))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)])
    for e in np.linspace(241.4, 265.4, 6):
        asta("t_zinco", (e, 133.0, 0), (e, 133.0, 3.0), 0.18)
        asta("t_zinco", (e, 133.0, 1.8), (e, 128.0, 2.8), 0.12)
        urto_box(e - 0.1, e + 0.1, 132.9, 133.1, 0, 2.8)


def depositi():
    """il grande capannone delle materie prime, quello del coke, i capannoni di ponente, la sottostazione."""
    # materie prime: una falda sola che sale verso mezzogiorno, con la saetta bianca dipinta
    e0, e1, n0, n1, a, b = -265.0, -53.0, -329.0, -301.5, 8.2, 17.0
    Z = lambda n: a + (n1 - n) / (n1 - n0) * (b - a)
    f = [(n0, b), (n1 + 1.0, Z(n1 + 1.0))]
    kit.add(GIALLINA, [(e, n, z + d) for d in (-0.25, 0) for e in (e0 - 0.6, e1 + 0.6) for n, z in f], [[4, 5, 7, 6], [0, 2, 3, 1], [1, 3, 7, 5], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2]])
    kit.add(GIALLINA, [(e, n, z) for e in (e0 - 0.6, e1 + 0.6) for n, z in ((n0, b), (n0 - 3.4, 14.4), (n0 - 3.4, 14.15), (n0, 16.75))], [[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 2, 1], [4, 5, 6, 7]])
    sa = [((e0 - 0.6, -306.6), (e0 - 0.6, -312.0)), ((-176.0, -306.6), (-172.0, -312.0)), ((-138.6, -323.4), (-142.6, -328.4)), ((e1 + 0.6, -323.4), (e1 + 0.6, -328.4))]
    for (p, q), (r, s) in zip(sa, sa[1:]):
        kit.add("t_vernice", [(x, y, Z(y) + 0.10) for x, y in (p, q, s, r)], [[0, 1, 2, 3]])
    box(BLOCCHI, e0, e1, n0 - 0.4, n0, 0, 4.0)
    box(GIALLINA, e0, e1, n0 - 0.25, n0 - 0.05, 4.0, 16.8)
    box(BLOCCHI, e0, e1, n1, n1 + 0.4, 0, 3.4)
    kit.add(GIALLINA, [(e1, n0, 0), (e1, n1, 0), (e1, n1, a - 0.3), (e1, n0, b - 0.3)], [[0, 1, 2, 3]])
    for e in np.linspace(e0, e1, 19):                                                # portali d'acciaio
        for p, q in (((e, n1 + 0.2, 0), (e, n1 + 0.2, a)), ((e, n0 - 0.2, 0), (e, n0 - 0.2, b - 0.2)), ((e, n0, b - 0.7), (e, n1, a - 0.7))):
            asta("t_ocra", p, q, 0.45)
    for e, h, c in ((-250, 7.5, "calcare"), (-222, 8.5, "calcare"), (-190, 7.0, "ruggine"), (-160, 8.0, "calcare"), (-128, 7.2, "calcare"), (-96, 8.2, "ruggine"), (-70, 6.8, "calcare")):
        tornio("t_" + c, e, -316.0, [(0, 13.0), (h * 0.5, 7.4), (h, 0.8)], 12)
        urto_cil(e, -316.0, 9.0, 0, h * 0.4, 8)
    aperture("t_scuro", "E", e1, [(-326, -316), (-312, -304)], 0, 6.0, cornice="t_ocra")
    urto_box(e0, e1, n0 - 0.5, n0, 0, 17)
    urto_box(e0, e1, n1, n1 + 0.5, 0, 8)
    urto_box(e1 - 0.3, e1, n0, n1, 0, 12)
    o = len(URTI["v"])
    URTI["v"] += [(e0, n0, b), (e1, n0, b), (e1, n1, a), (e0, n1, a)]
    URTI["f"] += [[o, o + 1, o + 2, o + 3]]
    # corpi attorno
    capannone(-43.0, -15.6, -329.0, -288.4, 9.0, 10.2, LAM, TETTO, asse="n", porte={"S": [(-38, -31), (-27, -20)]})
    capannone(2.7, 31.4, -367.2, -276.8, 11.4, 18.0, GIALLINA, GIALLINA, asse="n", porte={"S": [(8, 15), (19, 26)], "E": [(-350, -342), (-322, -314), (-296, -288)]}, dove=0.36)
    box(BLOCCHI, 2.5, 31.6, -367.4, -276.6, 0, 3.4)
    lamiera(LAM, -97.2, -72.8, -373.0, -360.0, 0, 8.0, (), None)
    lamiera(LAM, -119.4, -97.0, -366.8, -362.5, 3.6, 6.4, (), None)
    for e in (-116, -108):
        cavalletto("t_colonna", e, -364.6, 3.6, 3.4, True, 0.3)
    scatola(GIALLINA, (-91.0, -360.0, 6.0), (-91.0, -330.0, 13.0), 4.0, 2.8)
    lamiera(LAM, -140.6, -133.2, -381.5, -362.3, 0, 6.6, (), None)
    lamiera(LAM, -227.4, -194.4, -396.0, -381.0, 0, 6.0, (), None)
    aperture("t_portone", "N", -381.0, [(-222, -216), (-206, -200)], 0, 4.2)
    lamiera(LAM, -34.0, -17.0, -290.0, -278.0, 0, 11.0, (), None)                      # torre di partenza del nastro lungo
    scatola(LAM, (-43.0, -291.0, 6.0), (-119.0, -291.4, 2.6), 2.6, 2.4)
    for e in (-60, -80, -100):
        cavalletto("t_colonna", e, -291.2, 6.0 - (-43 - e) * 0.045, 2.4, True, 0.3)
    for u in ((-97.2, -72.8, -373.0, -360.0, 8), (-140.6, -133.2, -381.5, -362.3, 6.6), (-227.4, -194.4, -396.0, -381.0, 6), (-34, -17, -290, -278, 11)):
        urto_box(*u[:4], 0, u[4])
    # piazzale di deposito a ponente, col capannone bianco e il muro
    capannone(-138.0, -113.6, -51.0, -9.2, 6.0, 8.2, "t_tenda", "t_tenda", asse="n", porte={"N": [(-130, -122)], "S": [(-130, -122)]})
    muro([(-243.0, 15.4), (-107.0, 15.4)], 2.3)
    muro([(-243.0, 15.4), (-258.6, -77.0), (-120.0, -84.6), (-107.4, -80.0)], 2.3)
    muro([(-107.4, -61.0), (-107.4, 4.0)], 2.3)
    rng = np.random.default_rng(12)
    for e, n, lu in [(-186 + 9 * k, y, 7.5) for k in range(4) for y in (-66.0, -72.8)] + [(-160 + 6.5 * k, 11.0, 5) for k in range(4)]:      # cataste di ferro e legname
        h = rng.uniform(0.8, 1.6)
        box(("t_ruggine", "t_ocra", "t_infissi")[rng.integers(3)], e, e + lu, n - 0.9, n + 0.9, 0, h)
        urto_box(e, e + lu, n - 0.9, n + 0.9, 0, h)
    lamiera(LAM, -140.4, -100.2, 28.2, 47.6, 0, 13.4, (), None)
    aperture("t_portone", "O", -140.4, [(32, 38)], 0, 5)
    aperture("t_portone", "N", 47.6, [(-134, -128), (-114, -108)], 0, 5)
    urto_box(-140.4, -100.2, 28.2, 47.6, 0, 13.4)
    capannone(-81.8, -53.6, -39.9, 0.0, 9.0, 10.6, LAM, TETTO, asse="n", porte={"N": [(-78, -71), (-65, -58)], "S": [(-72, -64)]})
    scatola(TETTO, (-53.6, -19.8, 7.6), (-42.6, -19.8, 6.0), 39.8, 0.25)
    for n in (-39, -26, -13, -0.6):
        asta("t_infissi", (-42.8, n, 0), (-42.8, n, 6.0), 0.3)
    capannone(-49.8, -40.0, 77.4, 99.6, 7.0, 7.8, BIANCO, TETTO, asse="n", porte={"E": [(82, 86), (91, 95)]})
    for a, b, h in (((-199.0, 65.0), (-172.0, 107.0), 3.6),):                          # tettoia lunga dei rifiuti
        d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        s = Vector((d.y, -d.x, 0)) * 4.2
        scatola(TETTO, (*a, h), (*b, h), 9.0, 0.22)
        scatola(BLOCCHI, tuple(Vector((*a, 0)) - s), tuple(Vector((*b, 0)) - s), 0.3, h)
        urto_asse(tuple(Vector((*a, 0)) - s), tuple(Vector((*b, 0)) - s), 0.3, h)
        for t in np.linspace(0.02, 0.98, 7):
            c = Vector((*a, 0)).lerp(Vector((*b, 0)), t) + s
            asta("t_infissi", c, c + Vector((0, 0, h)), 0.25)
    # sottostazione elettrica
    muro([(-92.0, 72.0), (-76.0, 72.0)], 0.5)
    ringhiera([(-92, 110, 0), (-92, 88, 0), (-76, 72, 0), (-54, 71, 0), (-50.5, 74, 0), (-50.5, 110, 0)], 2.2, 3.2, True)
    for e in (-86.0, -74.0, -62.0):
        for n in (80.0 if e > -80 else 92.0, 104.0):
            asta("t_zinco", (e, n, 0), (e, n, 9.0), 0.45)
        asta("t_zinco", (e, 80.0 if e > -80 else 92.0, 9.0), (e, 104.0, 9.0), 0.4)
        for n in (94.0, 98.0, 102.0):
            asta("t_bruno", (e, n, 9.0), (e, n, 7.4), 0.3)
            asta("t_nero", (-86.0, n, 7.4), (-56.0, n, 7.4), 0.06)
    for e, n in ((-58.0, 80.0), (-58.0, 89.0), (-58.0, 98.0)):
        box("t_infissi", e - 2.0, e + 2.0, n - 2.6, n + 2.6, 0.4, 3.6)
        box("t_zinco", e - 2.7, e - 2.0, n - 2.2, n + 2.2, 0.8, 3.2)
        for k in (-1.4, 0, 1.4):
            asta("t_bruno", (e, n + k, 3.6), (e, n + k, 5.0), 0.28)
        urto_box(e - 2.7, e + 2.0, n - 2.6, n + 2.6, 0, 3.6)
    for e in (-80.0, -72.0, -68.0):
        for n in (92.0, 96.0, 100.0):
            asta("t_zinco", (e, n, 0), (e, n, 2.4), 0.24)
            asta("t_bruno", (e, n, 2.4), (e, n, 4.0), 0.3)


# ---- 4. suolo, prato, siepi, segni a terra ----------------------------------------------------------------------------------
VIALE = [(44, 262), (45, 252), (50, 240), (60, 231), (76, 226.6), (100, 226.4), (130, 227), (150, 225), (170, 219.4), (188, 211.6), (203, 202.6), (212, 192), (215.6, 180), (216, 150), (216, 108)]
PONENTE = [(38, 254), (26, 238), (0, 229), (-38, 212), (-75, 190), (-105, 170), (-126, 152), (-136, 136)]


def striscia(pts, w):
    """nastro largo w attorno a una linea."""
    P = [Vector(p) for p in pts]
    s, d = [], []
    for i, p in enumerate(P):
        a = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        k = Vector((-a.y, a.x)) * w / 2
        s.append(tuple(p + k))
        d.append(tuple(p - k))
    return s + d[::-1]


tondo = lambda e, n, r, k=24: [(e + r * math.cos(2 * math.pi * i / k), n + r * math.sin(2 * math.pi * i / k)) for i in range(k)]
SUOLI = [       # l'ultimo che copre un punto vince
    (PIAZZALE, [(-10, 118), (34, 117), (140, 117), (145, 110), (224, 110), (330, 110), (372, 62), (372, -12), (346, -60), (332, -104), (314, -140), (290, -156), (180, -156), (166, -128), (162, -100), (162, -96),
                (112, -150), (108, -186), (52, -184), (47, -192), (-2, -192), (-13, -120), (0, -66), (-12, 0), (-14, 60)]),
    (POLVERE, [(-3, -190), (-2, -262), (-68, -262), (-68, -290), (-100, -297), (-135, -289), (-140, -283), (-140, -240), (-225, -242), (-262, -268), (-285, -268), (-285, -290), (-268, -297), (-268, -400), (10, -400),
               (42, -394), (56, -380), (54, -345), (62, -315), (78, -287), (72, -250), (66, -225), (52, -204), (47, -190)]),
    (POLVERE, [(-243, 15), (-107, 15), (-107, 4), (-107, -61), (-95, -52), (-86, -42), (-86, 8), (-96, 28), (-262, 30), (-262, 37), (-230, 37), (-184, 38), (-140, 29), (-140, 50), (-168, 56), (-130, 70),
               (-92, 71), (-92, 112), (-110, 112), (-128, 128), (-140, 138), (-150, 130), (-168, 104), (-200, 60), (-236, 38), (-262, 37), (-262, -92), (-188, -92), (-170, -108), (-150, -94), (-118, -94), (-84, -58),
               (-86, -42), (-95, -52), (-107, -61), (-107, -80), (-120, -84), (-258, -77)][:0]),
    (POLVERE, [(-262, 36), (-262, -92), (-188, -92), (-170, -108), (-150, -94), (-118, -94), (-84, -60), (-83, 30), (-95, 30), (-100, 36), (-184, 38), (-230, 37)]),
    (ASFALTO, [(-236, 38), (-184, 38), (-172, 52), (-140, 56), (-92, 60), (-34, 62), (-14, 60), (-10, 118), (-46, 114), (-112, 116), (-118, 132), (-130, 150), (-142, 142), (-150, 128), (-172, 98), (-204, 58)]),
    (ASFALTO, [(-84, 8), (-84, 30), (-48, 28), (-40, 10), (-16, 4), (-12, 0), (0, -66), (-13, -120), (-3, -190), (-14, -190), (-26, -120), (-16, -66), (-44, -42), (-84, -42)]),
    (ASFALTO, striscia(PONENTE, 7.6)),
    (ASFALTO, striscia(VIALE, 9.0)),
    (ASFALTO, [(24, 271.9), (66, 259.8), (62, 247), (52, 236), (34, 240), (26, 252)]),
    (ASFALTO, [(222, 193), (232, 196), (252, 186), (276, 172), (284, 150), (290, 108), (222, 108)]),
    (PRATO, [(36, 118.6), (140, 118.6), (146, 111.6), (210.6, 111.6), (210.6, 180), (207.6, 190), (200, 199), (186, 206.4), (168, 214.2), (150, 219.8), (130, 221.8), (100, 221.2), (74, 221.4), (57, 226), (46, 234), (38, 240)]),
    (POLVERE, striscia([(188.6, 208), (194.6, 198), (198.4, 182), (200.4, 164), (200.8, 140), (200.8, 111)], 3.2)),
    (POLVERE, tondo(168, 195.6, 7.6)),
    (POLVERE, [(166.6, 202), (169.4, 202), (170.6, 214.4), (166.8, 215.6)]),
    (POLVERE, [(152, 110), (152, 118), (186, 118), (186, 110)]),
    (POLVERE, [(166.6, 118), (173.4, 118), (173.4, 123), (166.6, 123)]),
]
SUOLI = [(m, p) for m, p in SUOLI if p]


def dentro(p, poly):
    r = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            r = not r
    return r


def suolo():
    """un foglio solo: tutti i contorni insieme fanno una triangolazione, ogni triangolo prende il materiale di chi lo copre per ultimo."""
    v, lati = [], []
    for _, p in SUOLI:
        o = len(v)
        v += [Vector(q) for q in p]
        lati += [(o + i, o + (i + 1) % len(p)) for i in range(len(p))]
    V, E, F, *_ = delaunay_2d_cdt(v, lati, [], 0, 1e-4)
    V = [(p.x, p.y) for p in V]
    conta = {}
    for f in F:
        c = (sum(V[i][0] for i in f) / 3, sum(V[i][1] for i in f) / 3)
        m = next((m for m, p in reversed(SUOLI) if dentro(c, p)), None)
        if not m:
            continue
        kit.add(m, [(*V[i], SU) for i in f], [[0, 1, 2]])
        o = len(URTI["v"])
        URTI["v"] += [(*V[i], SU) for i in f]
        URTI["f"].append([o, o + 1, o + 2])
        for a, b in zip(f, f[1:] + f[:1]):
            conta.setdefault((min(a, b), max(a, b)), []).append((a, b, m))
    for q in conta.values():                                                         # orlo verso il terreno
        if len(q) == 1:
            a, b, m = q[0]
            d = (Vector(V[b]) - Vector(V[a])).normalized()
            k = Vector((d.y, -d.x)) * 0.35
            kit.add(m, [(*V[a], SU), (*(Vector(V[a]) + k), -0.12), (*(Vector(V[b]) + k), -0.12), (*V[b], SU)], [[0, 1, 2, 3]])


def segno(pts, z=SU + 0.02, m="t_vernice"):
    kit.add(m, [(*p, z) for p in pts], [list(range(len(pts)))])


LETTERE = {"C": ("####", "#...", "#...", "#...", "####"), "O": ("####", "#..#", "#..#", "#..#", "####"), "L": ("#...", "#...", "#...", "#...", "####"),
           "A": (".##.", "#..#", "####", "#..#", "#..#"), "E": ("####", "#...", "###.", "#...", "####")}


def giardino():
    # il nome in bosso, da leggere arrivando da tramontana
    c, d, e = 0.84, 1.14, 188.6                                                      # quadretti: larghi c, alti d (ortofoto: lettere di 5,7 m ogni 3,9)
    for lettera in NOME:
        righe = LETTERE[lettera]
        for j, r in enumerate(righe):                                                # i tratti orizzontali interi, poi quelli in piedi
            i = 0
            while i < 4:
                k = i
                while k < 4 and r[k] == "#":
                    k += 1
                if k > i:
                    box(SIEPE, e - k * c, e - i * c, 149.2 + j * d, 149.2 + (j + 1) * d, 0, 1.05 + 0.05 * ((i + j) % 2))
                i = max(k, i + 1)
        e -= 4.62 * c
    # cordoli attorno al prato e al viale
    P = SUOLI[[m for m, _ in SUOLI].index(PRATO)][1]
    for a, b in zip(P, P[1:] + P[:1]):
        scatola("t_cordolo", (*a, 0), (*b, 0), 0.26, 0.17)
    v = striscia(VIALE, 9.4)
    for a, b in zip(v[4:len(VIALE) - 1], v[5:len(VIALE)]):
        if a[0] < 208:
            scatola("t_cordolo", (*a, 0), (*b, 0), 0.26, 0.17)
    # siepe verso la provinciale, muretto e nome all'ingresso
    S = [(70, 246), (100, 243.4), (130, 241.6), (155, 237), (180, 228.6), (205, 217), (230, 204.6), (256, 191.6), (282, 178)]
    for a, b in zip(S, S[1:]):
        scatola(PRATO, (*a, 0), (*b, 0), 1.3, 1.7)
        urto_asse((*a, 0), (*b, 0), 1.0, 1.7)
    for a, b in (((64.0, 256.6), (70.0, 246.6)), ((24.6, 267.0), (20.6, 255.0))):
        muro([a, b], 1.5, 0.4, BIANCO, "t_cordolo")
        for p in (a, b):
            box(BIANCO, p[0] - 0.45, p[0] + 0.45, p[1] - 0.45, p[1] + 0.45, 0, 2.2)
            box("t_cordolo", p[0] - 0.55, p[0] + 0.55, p[1] - 0.55, p[1] + 0.55, 2.2, 2.35)
    a, b = (86.0, 249.6), (74.0, 249.6)                                               # muro col nome, girato verso chi arriva
    box(BIANCO, 74.0, 86.0, 249.2, 249.6, 0, 2.5)
    box("t_cordolo", 73.8, 86.2, 249.1, 249.7, 2.5, 2.65)
    urto_box(74.0, 86.0, 249.2, 249.6, 0, 2.5)
    kit.set_frame(b, a)
    if kit.P(0, 0, 1)[1] < 249.6:
        kit.set_frame(a, b)
    kit.inscription(NOME, -5.2, 5.2, 1.62, 1.0, 0.03, res=4)
    kit.inscription("CEMENTI - GALATINA", -3.6, 3.6, 0.72, 0.42, 0.03, res=3)
    kit.set_origin()
    # piazzola dell'elicottero
    for k in range(3):
        t0, t1 = math.pi / 2 + k * 2 * math.pi / 3, math.pi / 2 + (k + 1) * 2 * math.pi / 3
        R = lambda t, r: (168 + r * math.cos(t), 195.6 + r * math.sin(t))
        segno([R(t0, 5.6), R(t1, 5.6), R(t1, 4.7), R(t0, 4.7)], m="t_giallo")
    for x0, x1, y0, y1 in ((-1.2, -0.7, -1.5, 1.5), (0.7, 1.2, -1.5, 1.5), (-0.7, 0.7, -0.25, 0.25)):
        segno([(168 + x0, 195.6 + y0), (168 + x1, 195.6 + y0), (168 + x1, 195.6 + y1), (168 + x0, 195.6 + y1)], m="t_giallo")
    # segnaletica del piazzale: attraversamenti, mezzeria e STOP del viale
    for i in range(34):
        segno([(126 + i * 2.8, 106.4), (127.5 + i * 2.8, 106.4), (127.5 + i * 2.8, 109.0), (126 + i * 2.8, 109.0)])
    for e0, e1, na, nb in ((168.2, 171.0, 56, 104), (128.6, 131.4, 60, 102)):
        for n in np.arange(na, nb, 1.3):
            segno([(e0, n), (e1, n), (e1, n + 0.62), (e0, n + 0.62)])
    linea = [(124, 77), (160, 77.6), (190, 79), (204, 84), (211, 94), (212.6, 106)]
    for a, b in zip(linea, linea[1:]):
        segno(striscia([a, b], 0.18))
    P = [Vector(p) for p in VIALE[1:-1]]
    for a, b in zip(P, P[1:]):
        L, d = (b - a).length, (b - a).normalized()
        for t in np.arange(0, L - 2.5, 5.0):
            segno(striscia([tuple(a + d * t), tuple(a + d * (t + 2.6))], 0.14))
    segno([(45, 264.1), (58, 260.4), (58, 261.0), (45, 264.7)])
    for i in range(9):                                                               # posti auto
        segno([(241 + i * 3.2, 122), (241.12 + i * 3.2, 122), (241.12 + i * 3.2, 127), (241 + i * 3.2, 127)])
    for i in range(16):
        segno([(232 + i * 2.9, 158), (232.12 + i * 2.9, 158), (232.12 + i * 2.9, 163), (232 + i * 2.9, 163)])


def torri_faro():
    """pali alti con la corona di fari."""
    for e, n in ((222.0, 214.0), (-22.0, 108.0), (62.0, -66.0), (240.0, -84.0), (-52.0, -276.0), (-110.0, -388.0), (330.0, 60.0), (-104.0, 60.0)):
        tubo("t_zinco", [(e, n, 0), (e, n, 29)], [0.38, 0.17], 10)
        cil("t_zinco", e, n, 28.4, 28.7, 1.3, seg=12)
        for k in range(6):
            a = 2 * math.pi * k / 6
            c, s = math.cos(a), math.sin(a)
            box("t_vernice", e + 1.5 * c - 0.35, e + 1.5 * c + 0.35, n + 1.5 * s - 0.35, n + 1.5 * s + 0.35, 28.1, 28.6)
        box(CLS, e - 0.8, e + 0.8, n - 0.8, n + 0.8, 0, 0.5)
        urto_box(e - 0.5, e + 0.5, n - 0.5, n + 0.5, 0, 12)


def cisterna(e, n, giro=0.0):
    """semirimorchio del cemento sfuso, senza motrice."""
    tmp, kit.parts = kit.parts, {}
    tubo("t_tenda", [(-5.0, 0, 2.5), (-4.4, 0, 2.55), (-1.6, 0, 2.35), (0.0, 0, 2.25), (1.6, 0, 2.35), (4.6, 0, 2.6), (5.2, 0, 2.6)], [0.7, 1.15, 1.25, 1.25, 1.25, 1.2, 0.7], 14)
    for x in (-2.6, 2.4):
        kit.add("t_tenda", [(x - 1.6, -0.9, 2.0), (x + 1.6, -0.9, 2.0), (x + 1.6, 0.9, 2.0), (x - 1.6, 0.9, 2.0), (x, 0, 0.75)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    for y in (-0.5, 0.5):
        scatola("t_infissi", (-5.0, y, 1.15), (5.0, y, 1.15), 0.16, 0.3)
    for x in (-4.6, -3.3, -2.0):
        for y in (-1.0, 1.0):
            tubo("t_gomma", [(x, y - 0.16, 0.52), (x, y + 0.16, 0.52)], 0.52, 12)
            tubo("t_zinco", [(x, y * 1.17, 0.52), (x, y * 1.18, 0.52)], 0.26, 8)
    for y in (-0.8, 0.8):
        asta("t_infissi", (3.4, y, 0), (3.4, y, 1.2), 0.16)
    box("t_rosso", -5.2, -5.05, -1.1, 1.1, 0.8, 1.15)
    box("t_nero", -3.6, 3.8, -0.3, 0.3, 3.55, 3.62)
    for s in (-1, 1):
        box("t_verde", -2.0, 2.0, min(s * 1.24, s * 1.28), max(s * 1.24, s * 1.28), 2.15, 2.4)
    pezzi, kit.parts = kit.parts, tmp
    c, s = math.cos(giro), math.sin(giro)
    for m, (v, f) in pezzi.items():
        kit.add(m, [(e + x * c - y * s, n + x * s + y * c, z + SU) for x, y, z in v], f)
    urto_asse((e - 5 * c, n - 5 * s, 0), (e + 5 * c, n + 5 * s, 0), 2.4, 3.6)


# ---- texture ------------------------------------------------------------------------------------------------------------
def texture():
    rng = np.random.default_rng(1950)
    S = 256
    N = lambda k: roccia.nuvole(rng, S, k)
    img = {}
    riga, col = np.mgrid[0:S, 0:S]                                                   # riga 0 = in basso

    def base(m, a=0.04, b=0.03, c=0.02):
        return np.ones((S, S, 3)) * np.array(kit.COLORS[m]) * (1 + a * N(900) + b * N(30) + rng.uniform(-c, c, (S, S)))[..., None]

    def colature(t, forza, alte=60, larghe=2.2):                                     # sporco che scende: righe strette e lunghe (pixel)
        f = (np.fft.fftfreq(S)[:, None] * alte) ** 2 + (np.fft.fftfreq(S)[None] * larghe) ** 2
        a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(S, S))) * np.exp(-f * 2 * math.pi ** 2)).real
        a = np.clip(a / a.std(), 0, 3) / 3
        return t * (1 - forza * a)[..., None]

    def salva(m, t):
        img[m] = roccia.immagine(m, t, os.path.join(kit.HERE, "textures"))

    t = colature(base(TORRE, 0.015, 0.012, 0.012), 0.12)                               # getto a casseri rampanti: una riga ogni metro e venti circa
    for i in range(0, S, 37):
        t[i:i + 1] *= 0.90
        t[i + 1:i + 2] *= 1.04
        salva(TORRE, t)
    t = colature(base(CLS, 0.025, 0.02, 0.02), 0.18)
    for i in range(0, S, 32):
        t[i:i + 2] *= 0.88
    for i in range(16, S, 64):
        t[i % S] *= 0.95
    salva(CLS, t)
    t = colature(base(BIANCO, 0.01, 0.01, 0.008), 0.09)
    salva(BIANCO, t)
    onda = np.array([0.80, 0.90, 1.05, 1.10, 1.08, 1.05, 0.93, 0.84])[col % 8 // 1]    # greca da 12,5 cm
    for m, f in ((LAM, 0.12), (OLIVA, 0.08), (GIALLINA, 0.07)):
        t = colature(base(m, 0.012, 0.008, 0.008), f) * onda[..., None]
        t[126:128] *= 0.80
        t[0:1] *= 0.86
        t[(riga % 128 == 100) & (col % 32 == 4)] *= 0.7                               # viti
        salva(m, t)
    t = colature(base(BLOCCHI, 0.03, 0.02, 0.02), 0.14)
    for i in range(8):
        a = i * 32
        t[a:a + 1] *= 0.76
        t[a + 1:a + 2] *= 1.06
        for j in range(4):
            x = (j * 64 + (32 if i % 2 else 0)) % S
            t[a:a + 32, x] *= 0.86
            t[a:a + 32, x:x + 64] *= 1 + rng.uniform(-0.035, 0.035)
    salva(BLOCCHI, t)
    t = base(TETTO, 0.03, 0.03, 0.025) * np.where(col % 16 < 2, 0.90, 1.0)[..., None]
    t[::64] *= 0.84
    salva(TETTO, t)
    t = base(PIAZZALE, 0.022, 0.02, 0.025)                                            # cemento del piazzale: rappezzi, giunti, polvere chiara, macchie d'olio
    t = np.where((N(700) > 0.8)[..., None], t * np.array((1.05, 1.045, 1.03)), t)
    t = np.where((N(120) > 2.2)[..., None], t * 0.92, t)
    t[0:1] *= 0.80
    t[:, 0:1] *= 0.80
    t[128:129] *= 0.88
    salva(PIAZZALE, t)
    t = base(POLVERE, 0.022, 0.02, 0.025)
    t = np.where((N(500) > 1.0)[..., None], t * np.array((0.965, 0.96, 0.95)), t)
    t[N(3) > 2.4] *= 0.85
    salva(POLVERE, t)
    t = base(ASFALTO, 0.02, 0.02, 0.05)
    t = np.where((N(600) > 0.9)[..., None], t * 1.04, t)
    salva(ASFALTO, t)
    t = base(PRATO, 0.03, 0.04, 0.08)
    t = np.where((N(400) > 1.2)[..., None], t * np.array((1.07, 1.02, 0.97)), t)
    salva(PRATO, t)
    t = base(SIEPE, 0.06, 0.12, 0.16)
    t[N(3) > 1.2] *= 1.35
    t[N(4) < -1.1] *= 0.62
    salva(SIEPE, t)
    t = np.zeros((64, 64, 3))                                                        # tinte unite: caselle da 8 pixel
    for i, c in enumerate(TINTA.values()):
        y, x = divmod(i, 8)
        t[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = c
    salva(TINTE, t)
    return img


def unisci_tinte():
    """i materiali t_* diventano uno solo; rende, faccia per faccia, la casella del foglio."""
    caselle, v, f = [], [], []
    for i, k in enumerate(TINTA):
        q = kit.parts.pop("t_" + k, None)
        if q:
            o = len(v)
            v += q[0]
            f += [[j + o for j in g] for g in q[1]]
            caselle += [i] * len(q[1])
    kit.parts[TINTE] = (v, f)
    return caselle


def gira(ob):
    c, s = math.cos(GIRO), math.sin(GIRO)
    for v in ob.data.vertices:
        e, n, z = v.co
        v.co = (e * c + n * s, -e * s + n * c, z)
    ob.data.update()


def contorno():
    """giro del piazzale e del prato (per lastricato e clearArea), nella pianta vera."""
    return ";".join("%.1f,%.1f" % xy(e, n) for e, n in PERIMETRO)


PERIMETRO = [(24, 271.9), (66, 259.8), (70, 244), (130, 238), (170, 229), (210, 212), (236, 200), (284, 174), (292, 112), (332, 112), (374, 62), (374, -12), (348, -60), (334, -104), (316, -142), (290, -158),
             (170, -158), (112, -192), (74, -200), (82, -286), (66, -314), (60, -384), (42, -397), (-270, -402), (-288, -290), (-288, -266), (-262, -266), (-225, -240), (-138, -238), (-60, -258), (-6, -258),
             (-18, -190), (-30, -120), (-22, -68), (-46, -46), (-84, -62), (-118, -97), (-264, -97), (-264, 40), (-208, 60), (-176, 100), (-140, 145), (-108, 176), (-76, 196), (-38, 218), (0, 235), (20, 244)]


def arredi():
    """alberi e lampioni nei punti dell'ortofoto 2023: [nome, e, n, scala]."""
    rng = np.random.default_rng(7)
    A = []
    metti = lambda nome, e, n, s=1.0, giro=None: A.append((nome, e, n, s, rng.uniform(0, 360) if giro is None else giro))
    for e, n, s in ((14, 206, 1.7), (22, 212, 1.5), (52, 207, 1.7), (60, 200, 1.3), (57, 186, 1.0), (47, 230, 0.9)):                      # le due chiome grandi e il gruppo sotto
        metti("pino_%d" % rng.integers(1, 5), e, n, s)
    for e, n in ((74, 240), (112, 236.6), (124, 236.4), (136, 236), (147, 233.6), (158, 231.4), (168, 228), (190, 220.6), (207, 211.6), (214, 207.4)):
        metti("pino_%d" % rng.integers(1, 5), e, n, rng.uniform(0.75, 1.0))
    for e, n in ((205.6, 205), (205.4, 192), (205.6, 165), (205.6, 150), (205.2, 136), (205.2, 120), (163, 213.4), (175, 211), (191, 162), (195, 156)):  # Washingtonie lungo il vialetto
        metti("palma_%d" % (1 + rng.integers(0, 2)), e, n, rng.uniform(0.95, 1.2))
    for e, n in ((147, 153), (150, 159), (149, 145), (152, 139), (150, 126), (148, 119), (155, 114), (163, 113), (146, 113)):              # palme delle Canarie degli uffici
        metti("palma_%d" % (3 + rng.integers(0, 2)), e, n, rng.uniform(0.85, 1.05))
    for e, n, s in ((187, 134, 1.1), (190, 128, 1.1), (179, 115.4, 0.9), (186, 116, 1.0), (193, 116.6, 1.0), (91, 200, 0.8), (76, 190, 0.8), (66, 162, 0.7), (117, 122, 0.8), (136, 131.6, 0.6)):
        metti("leccio_%d" % rng.integers(1, 3), e, n, s)
    for n in (199, 185, 174, 163, 150, 136, 124, 112):                                                                                      # filari del parcheggio
        metti("leccio_%d" % rng.integers(1, 3), 227, n, 0.9)
    for e, n in ((238, 193.6), (249.6, 186), (257, 182.6), (267.6, 175), (239.6, 113), (250.6, 113)):
        metti("leccio_%d" % rng.integers(1, 3), e, n, 0.9)
    for e, n in ((107, 190), (139, 211), (138, 164), (59, 158), (71, 125.6), (87, 134), (96, 168), (55, 133), (40, 146), (40, 122)):
        metti("arbusto_oleandro_%d" % rng.integers(1, 3), e, n, rng.uniform(0.9, 1.4))
    for e in np.arange(-268, 58, 23):                                                                                                       # fondo a mezzogiorno
        metti("pino_%d" % rng.integers(1, 5), e + rng.uniform(-4, 4), -407 + rng.uniform(-2, 2), rng.uniform(0.8, 1.1))
    for e in np.arange(-86, -4, 13):
        metti("ulivo_%d" % rng.integers(1, 3) if os.path.exists(os.path.join(RADICE, "Assets/Salento/Resources/Salento/Props/ulivo_1.json")) else "leccio_1", e, -386, 0.8)
    for e, n in ((-100, 20), (-96, -8), (-100, -40), (-128, 144), (-108, 140), (-84, 136), (-62, 130), (-30, 124), (-126, 54.6), (-112, 54), (-60, 64), (-30, 66)):
        metti("pino_%d" % rng.integers(1, 5), e, n, rng.uniform(0.7, 1.0))
    for e, n in ((67, 232.6), (100, 233), (140, 232.4), (178, 221.4), (209, 200), (222, 172), (222, 143), (222, 116), (128, 112), (90, 112), (50, 112), (10, 112),                       # lampioni
                 (196, 78), (150, 78), (244, 40), (244, -4), (204, -70), (172, -70), (112, -44), (60, 24), (60, 66), (20, 66), (-20, 34), (-2, -40), (320, 40), (330, -30), (258, -70), (300, -80),
                 (60, -116), (4, -200), (50, -220), (54, -270), (40, -330), (-50, -340), (-120, -340), (-190, -340), (-250, -340), (-20, 222), (-80, 186), (-110, 128), (-90, 64), (-150, 60), (-100, -70)):
        metti("lampione", e, n, 1.0, 0)
    return A


def scrivi_mondo():
    f = os.path.join(RADICE, "Assets/Salento/Resources/Salento/world.json")
    righe = open(f, encoding="utf-8").read().split("\n")
    i = next(k for k, l in enumerate(righe) if '"id": "%s"' % ID in l)
    muri = PIANTE
    A = []
    for a in arredi():
        r = 1.2 if a[0].startswith("lampione") else 2.2 * a[3]
        prove = [(a[1] + r * math.cos(k * math.pi / 4), a[2] + r * math.sin(k * math.pi / 4)) for k in range(8)] + [(a[1], a[2])]
        m = next((m for m, p in reversed(SUOLI) if dentro((a[1], a[2]), p)), None)
        if any(dentro(q, p) for p in muri for q in prove):
            print("   arredo tolto, cade in un muro:", a[0], round(a[1]), round(a[2]))
        elif not a[0].startswith("lampione") and m in (ASFALTO, PIAZZALE) and a[1] < 224:
            print("   arredo tolto, cade sull'asfalto:", a[0], round(a[1]), round(a[2]))
        else:
            A.append(a)
    testo = ";".join("%s:%.1f,%.1f,%.2f,%d" % (nome, *xy(e, n), s, (g + math.degrees(GIRO)) % 360) for nome, e, n, s, g in A)
    l = re.sub(r', "(arredi|lastricato)": "[^"]*"', "", righe[i])
    l = re.sub(r'"clearArea": "[^"]*"', '"clearArea": "%s"' % contorno(), l)
    coda = "," if l.rstrip().endswith(",") else ""
    righe[i] = l.rstrip().rstrip(",").rstrip()[:-1].rstrip() + ', "lastricato": "%s", "arredi": "%s" }%s' % (contorno(), testo, coda)
    json.loads("\n".join(righe))
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(righe))
    print("world.json: %d arredi" % len(A))


conta = lambda: sum(len(f) - 2 for _, fs in kit.parts.values() for f in fs)


def main():
    kit.start()
    for f in (torre, cima, forno, farina, griglia, clinker, cemento, mulini, vecchia_linea, nastri, officine, uffici, depositi, suolo, giardino, torri_faro):
        prima = conta()
        f()
        print("   %-14s %6d" % (f.__name__, conta() - prima))
    for k in range(5):
        cisterna(248.0, 22.0 + k * 4.2)
    caselle = unisci_tinte()
    for m in sorted(kit.parts, key=lambda m: -len(kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.vesti(ob, texture())
    k = ob.data.materials.find(TINTE)
    uv, q = ob.data.uv_layers[0].data, 0
    for p in ob.data.polygons:
        if p.material_index == k:
            y, x = divmod(caselle[q], 8)
            q += 1
            for li in p.loop_indices:
                uv[li].uv = ((x + 0.5) / 8, (y + 0.5) / 8)
    assert q == len(caselle)
    gira(ob)
    print("prima di togliere le facce nascoste:", sum(len(p.vertices) - 2 for p in ob.data.polygons))
    if "svelto" not in sys.argv:
        scultura.togli_nascoste(ob, passo=3.0, raggi=16)
    print("dopo:", sum(len(p.vertices) - 2 for p in ob.data.polygons))
    ob["lod1_min"], ob["lod1_via"], ob["lod1_spigoli"] = 2.4, RING, True
    cc = bpy.data.collections.get("Collider") or bpy.data.collections.new("Collider")
    if cc.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(cc)
    for o in list(cc.objects):
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(ID + "_collisioni")
    me.from_pydata(URTI["v"], [], URTI["f"])
    me.update()
    c = bpy.data.objects.new(me.name, me)
    cc.objects.link(c)
    cc.hide_render = True
    gira(c)
    print(f"{ID}: {sum(len(p.vertices) - 2 for p in ob.data.polygons)} triangoli, collisioni {sum(len(p.vertices) - 2 for p in me.polygons)}, {len(ob.data.materials)} materiali")
    if "arredi" in sys.argv:
        scrivi_mondo()
    kit.save()


if __name__ == "__main__":
    main()
