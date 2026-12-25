"""
Palme a ventaglio dei giardini e dei sagrati (oggetti ripetuti, JSON leggero per il gioco):
  palma_3   washingtonia alta e sottile, 18 m: fusto liscio, gonna di foglie secche, chioma piccola e tonda
  palma_4   la stessa palma bassa e larga, 4,2 m: fusto corto e fibroso, ventagli grandi che ricadono
Nate per il sagrato del Carmine a Galatina; si mettono col campo `arredi` di un luogo.

    blender -b --python Tools/modelli/palme_ventaglio.py
Anteprima in Docs/Salento/modelli/palme_ventaglio.png.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import _mesh_da_bmesh, esporta_prop, nuova_scena, render_anteprima  # noqa: E402
from _alberi import N, mat_tex, mostra, rumore, salva_tex, tex_corteccia, tronco  # noqa: E402

PICCIOLO = 0.22                                            # parte bassa della texture: solo il gambo della foglia


def tex_ventaglio(nome, scuro, chiaro, seed, sfilacciata=0.0):
    """foglia a ventaglio: gambo in basso, poi le lamine a raggiera unite fino a metà e staccate in punta."""
    rng = np.random.default_rng(seed)
    v, u = (np.mgrid[0:N, 0:N] + 0.5) / N
    x, y = (u - 0.5) * 2, (v - PICCIOLO) / (1 - PICCIOLO) * 2 - 0.62
    r, a = np.hypot(x, y + 0.62 - 0.02), np.arctan2(x, y + 0.60)
    n, apre = 25, math.radians(128)
    k = (a / apre + 1) / 2 * n
    i = np.clip(np.floor(k).astype(int), 0, n - 1)
    dentro = np.abs((k % 1) - 0.5) * 2                     # 0 = mezzo della lamina, 1 = piega fra due
    lung = (0.97 + 0.10 * np.cos(a * 1.1) - 0.10 * rng.uniform(0, 1 + 4 * sfilacciata, n)[i]) * np.where(np.abs(a) > 1.2, 0.80, 1.0)
    t = r / lung
    largo = np.where(t < 0.50, 1.02, np.clip(1.02 - ((t - 0.50) / 0.50) ** 0.8, 0, 1))
    foglia = (np.abs(a) < apre) & (t < 1) & (dentro < largo) & (y > -0.62)
    gambo = (np.abs(x) < 0.035) & (v < PICCIOLO + 0.10)
    tono = np.clip(0.62 - 0.45 * dentro + 0.35 * rumore(N, 8, rng) + 0.18 * (t - 0.5), 0, 1)
    scuro, chiaro = np.array(scuro) / 255, np.array(chiaro) / 255
    rgb = scuro[None, None] * (1 - tono[..., None]) + chiaro[None, None] * tono[..., None]
    rgb[gambo] = (scuro + chiaro) / 2 * 1.1
    return salva_tex(nome, rgb, (foglia | gambo).astype(float))


VERDE = tex_ventaglio("ventaglio_palma", (58, 78, 42), (146, 160, 92), 5)
SECCA = tex_ventaglio("ventaglio_palma_secco", (96, 76, 52), (168, 140, 100), 6, 0.10)
FUSTO = tex_corteccia("corteccia_washingtonia", (138, 124, 106), 7, fessure=0.12)


def ventaglio(bm, uvl, base, ang, elev, gambo, largo, cade):
    """una foglia: gambo e ventaglio piegato lungo il mezzo, con la punta che ricade."""
    fuori, lato = Vector((math.cos(ang), math.sin(ang), 0)), Vector((-math.sin(ang), math.cos(ang), 0))
    p, e, file, passi = Vector(base), elev, [], ((0.0, 0.0), (PICCIOLO, gambo), (0.60, largo * 0.5), (1.0, largo * 0.5))
    for v, passo in passi:
        p = p + (fuori * math.cos(e) + Vector((0, 0, math.sin(e)))) * passo
        su = Vector((0, 0, math.cos(e))) - fuori * math.sin(e)
        w = largo * 0.5
        piega = 0.0 if v < 0.3 else 0.20 * largo
        file.append([(bm.verts.new(p + lato * (w * s) - su * (piega if s else 0.0)), (0.5 + s * 0.5, v)) for s in (-1, 0, 1)])
        e -= cade
    for a, b in zip(file, file[1:]):
        for j in range(2):
            giro = (a[j], a[j + 1], b[j + 1], b[j])
            f = bm.faces.new([q for q, _ in giro])
            for loop, (_, uv) in zip(f.loops, giro):
                loop[uvl].uv = uv


def chioma(nome, mat, cima, foglie, centro, raggi):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    for f in foglie:
        ventaglio(bm, uvl, cima, *f)
    ob = _mesh_da_bmesh(nome, bm, mat)
    ob["centro_chioma"], ob["raggi_chioma"], ob["doppia"] = list(centro), list(raggi), 1


def palma(seed, h, raggi, quante, gambo, largo, secche):
    rng = random.Random(seed)
    nuova_scena()
    fusto, verde, secca = mat_tex("washingtonia_tronco", FUSTO), mat_tex("washingtonia_foglie", VERDE, cutout=True), mat_tex("washingtonia_secche", SECCA, cutout=True)
    storta = 0.022 * h
    pts = [Vector((storta * math.sin(t * 2.4), 0.4 * storta * math.sin(t * 4), h * t)) for t in np.linspace(0, 1, len(raggi))]
    tronco("tronco", pts, raggi, fusto, rng, lati=8, nodi=0.05, metri_tex=1.1)
    cima = pts[-1] - Vector((0, 0, 0.10))
    r = gambo + largo
    chioma("foglie", verde, cima, [(2.399 * k, math.radians(78 - 112 * (k / quante) ** 0.9 + rng.uniform(-8, 8)), gambo * rng.uniform(0.8, 1.2), largo * rng.uniform(0.85, 1.1), rng.uniform(0.15, 0.34)) for k in range(quante)],
           cima, (r, r, r * 0.9))
    chioma("secche", secca, cima - Vector((0, 0, 0.12)), [(2.399 * k, math.radians(-52 - 26 * k / secche + rng.uniform(-6, 6)), gambo * rng.uniform(0.5, 0.9), largo * rng.uniform(0.7, 0.95), rng.uniform(0.05, 0.15)) for k in range(secche)],
           cima, (r, r, r * 1.3))


palma(3, 16.9, [0.42, 0.27, 0.23, 0.21, 0.20, 0.19, 0.18, 0.19], 34, 0.75, 1.15, 16)
esporta_prop("palma_3")
palma(4, 2.6, [0.27, 0.21, 0.20, 0.22, 0.20], 30, 0.80, 1.25, 9)
esporta_prop("palma_4")

mostra(("palma_4", "palma_4", "palma_3", "palma_4"), lambda nome: 4.5)
bpy.context.scene.cycles.transparent_max_bounces = 64      # tante foglie ritagliate una dietro l'altra: con 8 il cuore viene nero
render_anteprima("palme_ventaglio", distanza=24, altezza_camera=5)
