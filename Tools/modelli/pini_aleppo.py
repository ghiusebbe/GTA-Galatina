"""
Pini d'Aleppo (Pinus halepensis), quelli delle pinete della costa salentina (oggetti ripetuti, JSON leggero per il gioco):
  pino_3, pino_4      fusto grigio e storto, rami a più altezze, chioma chiara a ciuffi staccati da cui passa la luce

    blender -b --python Tools/modelli/pini_aleppo.py
Anteprima in Docs/Salento/modelli/pini_aleppo.png. Il nome comincia con "pino_" apposta: il gioco li mescola da solo ai pini a ombrello
(alberi_citta.py) in tutte le pinete e fa solido il tronco. La chioma è larga una decina di metri come la loro (Natura.cs conta su questo).
"""
import math
import os
import random
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import esporta_prop, nuova_scena, render_anteprima  # noqa: E402
from _alberi import chioma, mat_tex, mostra, tex_chioma, tex_corteccia, tronco  # noqa: E402

T_FOGLIE = tex_chioma("chioma_aleppo", (58, 82, 42), (146, 166, 92), 31, foglia=(6.5, 0.85), n=125, aghi=True)
T_CORTECCIA = tex_corteccia("corteccia_aleppo", (138, 120, 104), 32, fessure=0.14)


def aleppo(seed, piega, h):
    """fusto a due curve; i rami escono a spirale da metà altezza in su, sempre più corti, ognuno col suo ciuffo; in cima una testa rotta."""
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex("aleppo_foglie", T_FOGLIE, cutout=True), mat_tex("aleppo_tronco", T_CORTECCIA)
    lato = rng.uniform(0, 6.28)
    fusto = lambda t: Vector((piega * math.sin(t * 2.5), 0.35 * piega * math.sin(t * 5.2 + 0.6) - 0.35 * piega * math.sin(0.6), h * 0.86 * t))
    pts = [fusto(t) for t in (0, 0.14, 0.3, 0.46, 0.62, 0.8, 1)]
    tronco("tronco", pts, [0.36, 0.27, 0.24, 0.215, 0.18, 0.13, 0.07], corteccia, rng, lati=8, nodi=0.10, metri_tex=1.4)
    ciuffi, n = [], 6
    for k in range(n):
        t = 0.46 + 0.42 * k / (n - 1)
        a = lato + 2.4 * k + rng.uniform(-0.35, 0.35)
        l = (3.9 - 2.0 * k / (n - 1)) * rng.uniform(0.85, 1.12)
        da = fusto(t)
        fuori = Vector((math.cos(a), math.sin(a), 0))
        fine = da + fuori * l + Vector((0, 0, rng.uniform(0.9, 1.7)))
        gomito = da + fuori * l * 0.5 + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.25))
        tronco(f"ramo{k}", [da, gomito, fine], [0.12 - 0.008 * k, 0.085, 0.04], corteccia, rng, lati=5, nodi=0.06)
        g = rng.uniform(0.9, 1.1) * (1.0 - 0.18 * k / (n - 1))
        ciuffi.append((fine + Vector((0, 0, 0.35)), (1.65 * g, 1.65 * g, 0.75 * g)))
        ciuffi.append((da.lerp(fine, 0.62) + Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), 0.75)), (1.05 * g, 1.05 * g, 0.55 * g)))
    cima = pts[-1]
    ciuffi += [(cima + Vector((0.2, 0, 0.5)), (1.5, 1.5, 0.85)), (cima + Vector((-0.7, 0.6, -0.5)), (1.2, 1.2, 0.6))]
    chioma("chioma", ciuffi, foglie, rng, lato=1.75, densita=1.0)


for s, (seme, piega, h) in {3: (71, 1.0, 11.2), 4: (86, -1.6, 9.6)}.items():
    aleppo(seme, piega, h)
    esporta_prop(f"pino_{s}")

mostra(("pino_1", "pino_3", "pino_4", "pino_2"), lambda nome: 11)
render_anteprima("pini_aleppo", distanza=50, altezza_camera=5, larga=True)
