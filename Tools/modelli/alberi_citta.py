"""
Alberi dei paesi (oggetti ripetuti, JSON leggero per il gioco, con texture di foglie e corteccia):
  pino_1, pino_2      pino domestico a ombrello (Pinus pinea): fusto alto e un po' storto, chioma piatta e larga
  leccio_1, leccio_2  leccio (Quercus ilex), l'albero dei viali e delle ville comunali: chioma tonda e scura
  palma_1             palma delle Canarie (Phoenix canariensis) delle piazze: fusto squamato e fronde ad arco

    blender -b --python Tools/modelli/alberi_citta.py
Anteprima in Docs/Salento/modelli/alberi_citta.png.
"""
import math
import os
import random
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import _mesh_da_bmesh, esporta_prop, nuova_scena, render_anteprima  # noqa: E402
from _alberi import chioma, mat_tex, mostra, tex_chioma, tex_corteccia, tex_fronda, tronco  # noqa: E402

T_PINO = tex_chioma("chioma_pino", (40, 66, 38), (112, 140, 78), 1, foglia=(7.0, 0.9), n=150, aghi=True)
T_LECCIO = tex_chioma("chioma_leccio", (34, 52, 30), (98, 118, 70), 2, foglia=(5.5, 3.2), n=420)
T_PALMA = tex_fronda("fronda_palma", (62, 92, 44), (138, 162, 90), 3)
C_PINO = tex_corteccia("corteccia_pino", (124, 90, 66), 4, fessure=0.35)
C_LECCIO = tex_corteccia("corteccia_leccio", (88, 80, 72), 5)
C_PALMA = tex_corteccia("corteccia_palma", (128, 110, 86), 6, squame=True, fessure=0.0)


def pino(seed):
    """Pino domestico a ombrello: fusto alto e un po' storto, rami che si aprono in alto, chioma piatta e larga."""
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex("pino_foglie", T_PINO, cutout=True), mat_tex("pino_tronco", C_PINO)
    h = rng.uniform(9.5, 11.5)
    lean = Vector((rng.uniform(0.4, 1.1), rng.uniform(-0.3, 0.3), 0))
    pts = [lean * (t * t) + Vector((0, 0, h * 0.72 * t)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    tronco("tronco", pts, [0.45, 0.33, 0.29, 0.26, 0.23, 0.2], corteccia, rng, lati=8, nodi=0.08, metri_tex=1.6)
    cima = pts[-1]
    ciuffi = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        l = rng.uniform(2.4, 3.4)
        fine = cima + Vector((math.cos(a) * l, math.sin(a) * l, rng.uniform(1.0, 1.8)))
        tronco(f"ramo{k}", [cima, (cima + fine) / 2 + Vector((0, 0, 0.3)), fine], [0.17, 0.11, 0.06], corteccia, rng, lati=5, nodi=0.05)
        ciuffi.append((fine + Vector((0, 0, 0.5)), (2.0, 2.0, 0.75)))
    centro = sum((c for c, _ in ciuffi), Vector()) / len(ciuffi)
    ciuffi.append((centro + Vector((0, 0, 0.7)), (2.6, 2.6, 0.8)))
    chioma("chioma", ciuffi, foglie, rng, lato=2.0, densita=1.2)


def leccio(seed):
    """Leccio dei viali e delle ville comunali: tronco corto, chioma tonda, fitta e scura."""
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex("leccio_foglie", T_LECCIO, cutout=True), mat_tex("leccio_tronco", C_LECCIO)
    h0 = rng.uniform(2.0, 2.6)
    cima = Vector((0.15, 0.05, h0))
    tronco("tronco", [(0, 0, 0), (0.1, 0, h0 * 0.5), cima], [0.3, 0.24, 0.22], corteccia, rng, lati=8, nodi=0.12)
    punte = []
    for k in range(3):
        a = 2 * math.pi * k / 3 + rng.uniform(-0.5, 0.5)
        fine = cima + Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, rng.uniform(1.6, 2.2)))
        tronco(f"ramo{k}", [cima, fine], [0.16, 0.08], corteccia, rng, lati=5, nodi=0.05)
        punte.append(fine)
    centro = sum(punte, Vector()) / 3 + Vector((0, 0, 0.6))
    ciuffi = [(centro, (2.3, 2.3, 2.0))]
    for i in range(6):
        a = 2 * math.pi * i / 6 + rng.uniform(-0.3, 0.3)
        ciuffi.append((centro + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, rng.uniform(-0.5, 0.6))), (1.3, 1.3, 1.1)))
    chioma("chioma", ciuffi, foglie, rng, lato=1.4, densita=1.4)


def fronda(bm, uvl, base, ang, elev, lung, larg):
    """Fronda di palma: nastro ad arco piegato a V con le foglioline nella texture (u attraverso, v lungo)."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    lato = Vector((-math.sin(ang), math.cos(ang), 0))
    n = 6
    file = []
    for k in range(n + 1):
        t = k / n
        p = base + d * (lung * t * math.cos(elev)) + Vector((0, 0, lung * t * math.sin(elev) - 1.6 * lung * 0.35 * t * t))
        file.append((p + lato * larg + Vector((0, 0, -0.12 * larg)), p + Vector((0, 0, 0.05)), p - lato * larg + Vector((0, 0, -0.12 * larg))))
    vs = [[bm.verts.new(q) for q in tri] for tri in file]
    for k in range(n):
        for j in range(2):
            f = bm.faces.new((vs[k][j], vs[k][j + 1], vs[k + 1][j + 1], vs[k + 1][j]))
            for loop, (jj, kk) in zip(f.loops, ((j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1))):
                loop[uvl].uv = (jj / 2, kk / n)


def palma(seed):
    """Palma delle Canarie delle piazze: fusto squamato, ingrossato in cima, corona di fronde ad arco."""
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex("palma_foglie", T_PALMA, cutout=True), mat_tex("palma_tronco", C_PALMA)
    h = rng.uniform(6.5, 8.0)
    pts = [Vector((0.15 * math.sin(t * 2), 0, h * t)) for t in (0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0)]
    raggi = [0.62, 0.5, 0.47, 0.46, 0.46, 0.48, 0.55, 0.5]
    tronco("tronco", pts, raggi, corteccia, rng, lati=9, nodi=0.04, metri_tex=1.0)
    cima = pts[-1]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    for k in range(26):
        ang = 2 * math.pi * k / 26 * 2.4    # disposizione a spirale
        elev = math.radians(60 - 85 * (k / 25) + rng.uniform(-6, 6))
        fronda(bm, uvl, cima + Vector((0, 0, 0.2)), ang, elev, rng.uniform(3.6, 4.6), 0.75)
    ob = _mesh_da_bmesh("fronde", bm, foglie)
    ob["centro_chioma"] = list(cima + Vector((0, 0, 0.3)))
    ob["raggi_chioma"] = [4.0, 4.0, 1.5]
    ob["doppia"] = 1


for s in (1, 2):
    pino(s)
    esporta_prop(f"pino_{s}")
for s in (1, 2):
    leccio(10 + s)
    esporta_prop(f"leccio_{s}")
palma(21)
esporta_prop("palma_1")

mostra(("pino_1", "pino_2", "leccio_1", "leccio_2", "palma_1"), lambda nome: 11 if nome.startswith("pino") else 8)
render_anteprima("alberi_citta", distanza=58, altezza_camera=7, larga=True)
