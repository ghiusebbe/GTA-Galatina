"""
Oggetti ripetuti della campagna salentina (esportati come JSON leggero per il gioco):
  ulivo_1..4        ulivi secolari, tronco contorto diviso in più fusti, chioma argentata irregolare
  ulivo_secco_1..2  ulivi seccati dalla Xylella: rami spogli e grigi
  pajara_1          pajara (furnieddhru) circolare a gradoni con scaletta esterna
  pajara_2          pajara a pianta quadrata

    blender -b --python Tools/modelli/props_campagna.py
"""
import math
import os
import random
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401
from _comune import _mesh_da_bmesh, ciuffo, tubo  # noqa: E402,F401
from _alberi import chioma, mostra, mat_tex, tex_chioma, tex_corteccia, tronco, CARTELLA_TEX  # noqa: E402


T_FOGLIE = tex_chioma("chioma_ulivo", (84, 98, 72), (182, 190, 162), 7, foglia=(8.5, 2.0), n=360)
T_FOGLIE_SECCHE = tex_chioma("chioma_ulivo_secco", (92, 74, 44), (170, 140, 86), 8, foglia=(7.0, 1.8), n=90)
T_TRONCO = tex_corteccia("corteccia_ulivo", (104, 92, 76), 9, fessure=0.32)
T_TRONCO_SECCO = tex_corteccia("corteccia_ulivo_secco", (150, 142, 128), 10, fessure=0.22)


def ulivo(seed, secco=False):
    """Ulivo secolare: ceppo largo e svasato che si apre in 2-3 fusti contorti, rami, chioma argentata a ciuffi."""
    rng = random.Random(seed)
    nuova_scena()
    legno = mat_tex("ulivo_secco" if secco else "ulivo_tronco", T_TRONCO_SECCO if secco else T_TRONCO)
    foglie = mat_tex("ulivo_foglie", T_FOGLIE, cutout=True)
    # ceppo: basso, largo, con le radici che affiorano
    tronco("ceppo", [(0, 0, -0.1), (0, 0, 0.25), (0.05, 0, 0.7)], [0.75, 0.55, 0.5], legno, rng, lati=10, nodi=0.25)
    n_fusti = rng.choice((2, 3, 3))
    cime = []
    for f in range(n_fusti):
        ang = 2 * math.pi * f / n_fusti + rng.uniform(-0.4, 0.4)
        lean = rng.uniform(0.6, 1.1)
        h = rng.uniform(2.0, 2.7)
        pts, raggi = [], []
        for k in range(6):
            t = k / 5
            torsione = math.sin(t * math.pi * 2 + seed + f) * 0.22
            pts.append((math.cos(ang) * (0.18 + lean * t) + math.cos(ang + 1.6) * torsione,
                        math.sin(ang) * (0.18 + lean * t) + math.sin(ang + 1.6) * torsione, 0.4 + h * t))
            raggi.append(0.34 - 0.2 * t)
        tronco(f"fusto{f}", pts, raggi, legno, rng, lati=7, nodi=0.22)
        cime.append(Vector(pts[-1]))
        for r in range(2 if not secco else 3):
            a2 = ang + rng.uniform(-1.0, 1.0)
            l = rng.uniform(1.0, 1.7)
            fine = Vector(pts[-1]) + Vector((math.cos(a2) * l, math.sin(a2) * l, rng.uniform(0.6, 1.3)))
            tronco(f"ramo{f}{r}", [pts[-1], (Vector(pts[-1]) + fine) / 2 + Vector((0, 0, 0.15)), fine],
                   [0.12, 0.08, 0.04], legno, rng, lati=5, nodi=0.1)
            cime.append(fine)
    if secco:
        # rametti spogli e qualche ciuffo di foglie secche
        for i, c in enumerate(cime):
            for r in range(3):
                a3 = rng.uniform(0, 2 * math.pi)
                fine = c + Vector((math.cos(a3) * 0.8, math.sin(a3) * 0.8, rng.uniform(0.2, 0.9)))
                tronco(f"rametto{i}{r}", [c, (c + fine) / 2, fine], [0.04, 0.025, 0.012], legno, rng, lati=4, nodi=0.05)
        if seed % 2 == 0:
            secche = mat_tex("foglie_secche", T_FOGLIE_SECCHE, cutout=True)
            chioma("chioma_secca", [(cime[0] + Vector((0, 0, 0.3)), (0.8, 0.8, 0.5))], secche, rng, lato=1.2)
        return esporta_prop(f"ulivo_secco_{seed - 10}")
    # chioma: un ciuffo su ogni cima e un paio a riempire, larga e bassa come gli ulivi potati del Salento
    ciuffi = [(c + Vector((0, 0, 0.3)), (rng.uniform(1.1, 1.5), rng.uniform(1.1, 1.5), rng.uniform(0.75, 1.0))) for c in cime]
    centro = sum(cime, Vector()) / len(cime)
    ciuffi.append((centro + Vector((0, 0, 0.6)), (1.8, 1.8, 1.0)))
    chioma("chioma", ciuffi, foglie, rng, lato=1.5, densita=1.3)
    return esporta_prop(f"ulivo_{seed}")


def pajara_tonda():
    nuova_scena()
    pietra = materiale("pietra_a_secco", srgb(178, 168, 148))
    scura = materiale("pietra_a_secco_scura", srgb(150, 140, 120))
    # gradoni: ogni anello di pietre è un tronco di cono leggermente diverso
    z = 0.0
    for i, (r0, r1, h) in enumerate(((4.4, 4.1, 1.4), (4.1, 3.8, 1.3), (3.3, 3.0, 1.1), (3.0, 2.6, 1.0), (2.1, 1.6, 0.9))):
        cilindro(f"anello{i}", (0, 0, z), r0, h, pietra if i % 2 == 0 else scura, lati=18, raggio_alto=r1)
        z += h
    cilindro("chiusura", (0, 0, z), 1.6, 0.5, pietra, lati=12, raggio_alto=0.9)
    # scaletta esterna a spirale (lastre di pietra sporgenti)
    for k in range(10):
        a = math.radians(-40 + k * 18)
        r = 4.15 if k < 5 else 3.5
        box(f"gradino{k}", (math.cos(a) * r, math.sin(a) * r, 0.35 + k * 0.42), (1.0, 0.6, 0.22), scura, rot_z=a + math.pi / 2)
    # porta d'ingresso con architrave (verso +Y)
    box("porta", (0, 4.3, 0), (0.9, 0.3, 1.6), OMBRA())
    box("architrave", (0, 4.25, 1.6), (1.5, 0.4, 0.3), scura)
    return esporta_prop("pajara_1")


def pajara_quadra():
    nuova_scena()
    pietra = materiale("pietra_a_secco", srgb(178, 168, 148))
    scura = materiale("pietra_a_secco_scura", srgb(150, 140, 120))
    z = 0.0
    for i, (lato, h) in enumerate(((7.0, 1.8), (5.8, 1.4), (4.4, 1.1))):
        box(f"gradone{i}", (0, 0, z), (lato, lato, h), pietra if i % 2 == 0 else scura)
        z += h
    piramide("tetto", (0, 0, z), 2.6, 1.6, pietra, lati=4)
    for k in range(6):
        box(f"scalino{k}", (3.7, -2.8 + k * 0.6, k * 0.5), (0.7, 0.6, 0.5), scura)
    box("porta", (0, 3.55, 0), (0.9, 0.2, 1.6), OMBRA())
    box("architrave", (0, 3.55, 1.6), (1.4, 0.3, 0.3), scura)
    return esporta_prop("pajara_2")


tot = 0
for s in (1, 2, 3, 4):
    tot += ulivo(s)
for s in (11, 12):
    tot += ulivo(s, secco=True)
pajara_tonda()
pajara_quadra()

# anteprima: tutti insieme in una scena, come li vedrà il gioco
mostra(("ulivo_1", "ulivo_2", "ulivo_3", "ulivo_4", "ulivo_secco_1", "ulivo_secco_2", "pajara_1", "pajara_2"),
       lambda nome: 10 if nome.startswith("pajara") else 6.5)
render_anteprima("campagna", distanza=40, altezza_camera=9, larga=True)
