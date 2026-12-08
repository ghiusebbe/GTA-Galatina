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
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (CARTELLA_PROPS, RADICE, _mesh_da_bmesh, ciuffo, esporta_prop, materiale,  # noqa: E402
                     nuova_scena, render_anteprima, srgb, tubo, uv_cubo)

CARTELLA_TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")


# ---- texture (128 px: macchie di foglie, corteccia a strisce) ----------------------------------
def rumore(n, celle, rng):
    g = rng.uniform(-1, 1, (celle, celle))
    xs = np.linspace(0, celle, n, endpoint=False)
    i0 = np.floor(xs).astype(int) % celle
    i1 = (i0 + 1) % celle
    f = xs - np.floor(xs)
    f = f * f * (3 - 2 * f)
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
    b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def salva_tex(nome, rgb):
    n = rgb.shape[0]
    img = bpy.data.images.new(nome, n, n, alpha=False)
    px = np.ones((n, n, 4), dtype=np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    img.pixels[:] = px.ravel()
    os.makedirs(CARTELLA_TEX, exist_ok=True)
    img.filepath_raw = os.path.join(CARTELLA_TEX, nome + ".png")
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return "props/" + nome


def tex_foglie(nome, colore, seed):
    rng = np.random.default_rng(seed)
    base = np.array(colore, dtype=np.float32) / 255
    v = 0.75 + 0.35 * rumore(128, 16, rng) + 0.2 * rumore(128, 48, rng) + rng.uniform(-0.12, 0.12, (128, 128))
    luci = rng.random((128, 128)) < 0.04                  # foglie che prendono il sole
    v[luci] += 0.35
    return salva_tex(nome, base[None, None, :] * v[..., None])


def tex_corteccia(nome, colore, seed, squame=False):
    rng = np.random.default_rng(seed)
    base = np.array(colore, dtype=np.float32) / 255
    righe = np.tile(rng.uniform(-1, 1, (1, 128)), (128, 1))
    v = 0.85 + 0.12 * np.repeat(rumore(128, 32, rng)[:, :8], 16, axis=1) + 0.1 * righe + rng.uniform(-0.06, 0.06, (128, 128))
    if squame:   # cicatrici a rombo delle palme
        y, x = np.mgrid[0:128, 0:128]
        v *= 0.8 + 0.25 * (np.abs(((x + y) % 32) - 16) > 3) * (np.abs(((x - y) % 32) - 16) > 3)
    return salva_tex(nome, base[None, None, :] * v[..., None])


def mat_tex(nome, colore, tex):
    m = materiale(nome, srgb(*colore))
    m["tex"] = tex
    return m


def unisci(nomi_prefisso, nome):
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith(nomi_prefisso)]
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = nome
    return obs[0]


# ---- modelli ------------------------------------------------------------------------------------
def pino(seed, foglie, corteccia):
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex(*foglie), mat_tex(*corteccia)
    h = rng.uniform(9.5, 11.5)
    lean = Vector((rng.uniform(0.4, 1.1), rng.uniform(-0.3, 0.3), 0))
    pts = [Vector((0, 0, 0)) + lean * (t * t) + Vector((0, 0, h * 0.72 * t)) for t in (0, 0.25, 0.5, 0.75, 1)]
    tubo("tronco", pts, [0.42, 0.3, 0.26, 0.23, 0.2], corteccia, lati=7)
    cima = pts[-1]
    punte = []
    for k in range(4):
        a = 2 * math.pi * k / 4 + rng.uniform(-0.4, 0.4)
        l = rng.uniform(2.2, 3.2)
        fine = cima + Vector((math.cos(a) * l, math.sin(a) * l, rng.uniform(1.2, 2.0)))
        tubo(f"ramo{k}", [cima, (cima + fine) / 2 + Vector((0, 0, 0.3)), fine], [0.17, 0.11, 0.06], corteccia, lati=5)
        punte.append(fine)
    # chioma a ombrello: ciuffi piatti sulle punte dei rami e in mezzo
    centro = sum(punte, Vector()) / len(punte)
    for i, p in enumerate(punte):
        ciuffo(f"chioma_p{i}", p + Vector((0, 0, 0.5)), rng.uniform(1.8, 2.3), foglie, rng, schiaccia=0.42, scabro=0.1)
    for i in range(11):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.5, 3.6)
        ciuffo(f"chioma_{i}", centro + Vector((math.cos(a) * r, math.sin(a) * r, rng.uniform(0.6, 1.3))),
               rng.uniform(1.3, 1.9), foglie, rng, schiaccia=0.4, scabro=0.1)


def leccio(seed, foglie, corteccia):
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex(*foglie), mat_tex(*corteccia)
    h0 = rng.uniform(2.0, 2.6)
    tubo("tronco", [(0, 0, 0), (0.1, 0, h0 * 0.5), (0.15, 0.05, h0)], [0.3, 0.24, 0.22], corteccia, lati=7)
    cima = Vector((0.15, 0.05, h0))
    punte = []
    for k in range(3):
        a = 2 * math.pi * k / 3 + rng.uniform(-0.5, 0.5)
        fine = cima + Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, rng.uniform(1.6, 2.2)))
        tubo(f"ramo{k}", [cima, fine], [0.16, 0.08], corteccia, lati=5)
        punte.append(fine)
    centro = sum(punte, Vector()) / 3 + Vector((0, 0, 0.9))
    for i in range(11):
        a = 2 * math.pi * i / 11 + rng.uniform(-0.3, 0.3)
        r = rng.uniform(1.2, 2.0)
        ciuffo(f"chioma_{i}", centro + Vector((math.cos(a) * r, math.sin(a) * r, rng.uniform(-0.6, 0.6))),
               rng.uniform(1.1, 1.6), foglie, rng, schiaccia=0.85, scabro=0.1)
    ciuffo("chioma_cima", centro + Vector((0, 0, 1.1)), 1.7, foglie, rng, schiaccia=0.8, scabro=0.1)


def fronda(bm, base, ang, elev, lung, larg):
    """Fronda di palma: nastro ad arco piegato a V, con le due facce (si vede da sopra e da sotto)."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    lato = Vector((-math.sin(ang), math.cos(ang), 0))
    n = 6
    file = []
    for k in range(n + 1):
        t = k / n
        # arco: sale con l'angolo iniziale e poi ricade per il peso
        p = base + d * (lung * t * math.cos(elev)) + Vector((0, 0, lung * t * math.sin(elev) - 1.6 * lung * 0.35 * t * t))
        w = larg * math.sin(math.pi * min(1, t * 1.15)) ** 0.6 if k else 0.05
        file.append((p + lato * w + Vector((0, 0, -0.08 * w)), p + Vector((0, 0, 0.06)), p - lato * w + Vector((0, 0, -0.08 * w))))
    davanti = [[bm.verts.new(q) for q in tri] for tri in file]
    dietro = [[bm.verts.new(q) for q in tri] for tri in file]   # vertici propri: normali verso l'altro lato
    for k in range(n):
        for j in range(2):
            v, w = davanti, dietro
            bm.faces.new((v[k][j], v[k][j + 1], v[k + 1][j + 1], v[k + 1][j]))
            bm.faces.new((w[k + 1][j], w[k + 1][j + 1], w[k][j + 1], w[k][j]))


def palma(seed, foglie, corteccia):
    rng = random.Random(seed)
    nuova_scena()
    foglie, corteccia = mat_tex(*foglie), mat_tex(*corteccia)
    h = rng.uniform(6.5, 8.0)
    pts = [Vector((0.15 * math.sin(t * 2), 0, h * t)) for t in np.linspace(0, 1, 9)]
    raggi = [0.62 if k == 0 else (0.5 if k % 2 else 0.46) for k in range(9)]
    tubo("tronco", pts, raggi, corteccia, lati=9)
    cima = pts[-1]
    bm = bmesh.new()
    for k in range(22):
        ang = 2 * math.pi * k / 22 * 2.4    # disposizione a spirale
        elev = math.radians(55 - 75 * (k / 21) + rng.uniform(-6, 6))
        fronda(bm, cima + Vector((0, 0, 0.2)), ang, elev, rng.uniform(3.4, 4.3), 0.45)
    _mesh_da_bmesh("fronde", bm, foglie)
    ciuffo("chioma_capo", cima + Vector((0, 0, 0.15)), 0.65, foglie, rng, schiaccia=1.0)


def finisci(nome):
    """UV a proiezione cubica su chioma e tronco (le texture si ripetono ogni 2 m), poi export."""
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH":
            uv_cubo(o, 2.0)
            for poly in o.data.polygons:   # normali lisce: chiome tonde, non a faccette
                poly.use_smooth = not o.name.startswith("fronde")
    print(nome, sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH"), "facce")
    esporta_prop(nome)


t_pino = tex_foglie("foglie_pino", (62, 98, 52), 1)
t_leccio = tex_foglie("foglie_leccio", (52, 78, 44), 2)
t_palma = tex_foglie("foglie_palma", (98, 128, 62), 3)
c_pino = tex_corteccia("corteccia_pino", (120, 88, 66), 4)
c_leccio = tex_corteccia("corteccia_leccio", (92, 84, 76), 5)
c_palma = tex_corteccia("corteccia_palma", (128, 110, 86), 6, squame=True)

for s in (1, 2):
    pino(s, ("foglie_pino", (62, 98, 52), t_pino), ("corteccia_pino", (120, 88, 66), c_pino))
    finisci(f"pino_{s}")
for s in (1, 2):
    leccio(10 + s, ("foglie_leccio", (52, 78, 44), t_leccio), ("corteccia_leccio", (92, 84, 76), c_leccio))
    finisci(f"leccio_{s}")
palma(21, ("foglie_palma", (98, 128, 62), t_palma), ("corteccia_palma", (128, 110, 86), c_palma))
finisci("palma_1")

# anteprima: i cinque alberi in fila, con le loro texture
import json  # noqa: E402

nuova_scena()
x = 0
for nome in ("pino_1", "pino_2", "leccio_1", "leccio_2", "palma_1"):
    d = json.load(open(os.path.join(CARTELLA_PROPS, nome + ".json")))
    larg = 11 if nome.startswith("pino") else 8
    x += larg / 2
    for p in d["parts"]:
        m = d["materials"][p["m"]]
        mat = materiale(m["name"] + "_ant", (1, 1, 1))
        if m.get("tex"):
            img = bpy.data.images.load(os.path.join(CARTELLA_TEX, m["tex"].split("/")[-1] + ".png"))
            nt = mat.node_tree
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
            nt.links.new(tn.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new()
        vs = [bm.verts.new((p["v"][i] + x, p["v"][i + 2], p["v"][i + 1])) for i in range(0, len(p["v"]), 3)]
        uv = p.get("uv") or []
        for i in range(0, len(p["t"]), 3):
            idx = (p["t"][i], p["t"][i + 2], p["t"][i + 1])
            try:
                f = bm.faces.new([vs[j] for j in idx])
            except ValueError:
                continue
            if uv:
                for loop, j in zip(f.loops, idx):
                    loop[uvl].uv = (uv[2 * j], uv[2 * j + 1])
        o = _mesh_da_bmesh(nome, bm, mat)
        for poly in o.data.polygons:
            poly.use_smooth = True
    x += larg / 2
render_anteprima("alberi_citta", distanza=58, altezza_camera=7, larga=True)
