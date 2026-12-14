"""Automotrice delle Ferrovie del Sud Estremo, da un modello scaricato e ridipinto (celeste e bianca col muso rosso).

    blender -b --factory-startup --python Modelli/treno.py -- <cartella con scene.gltf>      rifà Modelli/treno.blend
    blender -b Modelli/treno.blend --python Tools/blender_landmark.py -- esporta

Originale: "Simple Italian Train 3D model" di pasticcia (https://sketchfab.com/pasticciona), CC-BY 4.0,
https://sketchfab.com/3d-models/simple-italian-train-3d-model-2ce6f009744b4807a25ef5f7b4e36b8b
Cosa cambia: livrea, sporco e righe, via gli interni (i vetri sono scuri), carrelli alleggeriti, texture da 512 a 128 px.
Origine sul piano del ferro a metà cassa, asse lungo x. Le texture vanno anche in Resources/Salento/Textures.
"""
import math
import os
import shutil
import sys

import bpy
import numpy as np
from mathutils import Matrix

QUI = os.path.dirname(os.path.abspath(__file__))
GIOCO = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Textures")
CELESTE, BIANCO, ROSSO = (0.30, 0.60, 0.78), (0.86, 0.87, 0.84), (0.80, 0.14, 0.13)
LATO = {"train_exterior": 512, "accs": 256, "bogie_mat": 256, "frontaccs": 256, "driver_doors": 128, "frontdoor": 128, "sidedoors": 128}
TIENI = {"bogie_mat": 0.35, "accs": 0.6, "frontaccs": 0.5, "frontdoor": 0.5, "driver_doors": 0.6, "train_exterior": 0.8}   # triangoli tenuti


def ridipingi(nome, px):
    """px: righe dal basso, RGB fra 0 e 1. Ogni tinta piatta dell'originale diventa quella nuova, tenendo le ombre."""
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    alto, basso = px.max(-1), px.min(-1)
    sat = (alto - basso) / np.maximum(alto, 1e-4)
    out = px.copy()
    for maschera, tinta in ((sat > 0.5) & (g >= r) & (g > b), CELESTE), ((sat > 0.5) & (b > g), ROSSO), ((sat > 0.5) & (r > 1.5 * g), ROSSO), \
            ((sat < 0.2) & (alto > 0.5) & (nome in ("train_exterior", "sidedoors", "driver_doors", "frontdoor")), BIANCO):
        if maschera.sum() < 50:
            continue
        luce = alto / np.median(alto[maschera])
        out[maschera] = (np.clip(luce, 0.5, 1.25)[..., None] * np.array(tinta))[maschera]
    if nome == "train_exterior":                       # sporco: colature dai finestrini, polvere rossa in basso, righe
        h, w, _ = px.shape
        caso = np.random.default_rng(7)
        for x0, x1 in ((0, int(w * 0.1825)), (int(w * 0.1825), int(w * 0.3675))):        # le due fiancate: il tetto è a x0
            t = np.linspace(0, 1, x1 - x0)[None, :]
            col = np.repeat(caso.random(h // 6 + 1), 6)[:h, None] ** 3
            fine = caso.random((h, 1)) ** 6
            colature = np.clip(0.55 * col + 0.5 * fine, 0, 1) * np.clip((t - 0.2) * 2, 0, 1)
            polvere = np.clip((t - 0.62) * 2.2, 0, 1) * (0.55 + 0.45 * np.repeat(caso.random(h // 20 + 1), 20)[:h, None])
            zona = out[:, x0:x1]
            zona *= (1 - 0.42 * colature)[..., None]
            zona[:] = zona * (1 - 0.45 * polvere[..., None]) + np.array((0.36, 0.22, 0.15)) * 0.45 * polvere[..., None]
        for _ in range(26):                            # graffi chiari
            y, x, n = caso.integers(h), caso.integers(int(w * 0.36)), caso.integers(8, 60)
            out[y:y + n, x:x + 1] = out[y:y + n, x:x + 1] * 0.7 + 0.22
    return np.clip(out, 0, 1)


def texture(nome, immagine):
    w, h = immagine.size
    px = np.empty(w * h * 4, np.float32)
    immagine.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    px = ridipingi(nome, px.astype(np.float64))
    k = w // LATO[nome]
    px = px[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 3).mean((1, 3))
    im = bpy.data.images.new("treno_" + nome, w // k, h // k)
    im.pixels.foreach_set(np.concatenate([px, np.ones(px.shape[:2] + (1,))], -1).astype(np.float32).ravel())
    im.filepath_raw = os.path.join(QUI, "textures", f"treno_{nome}.png")
    im.file_format = "PNG"
    im.save()
    shutil.copy(im.filepath_raw, GIOCO)
    return im


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(sys.argv[sys.argv.index("--") + 1], "scene.gltf"))
materiali = {}
for m in bpy.data.materials[:]:
    nuovo = bpy.data.materials.new("treno_" + m.name)
    nuovo.use_nodes = True
    p = nuovo.node_tree.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.6
    if m.name == "glass":
        nuovo.name = "treno_finestrini"                # non "vetro": quello il gioco lo fa trasparente
        p.inputs["Base Color"].default_value = (0.02, 0.035, 0.045, 1)
        p.inputs["Roughness"].default_value = 0.15
    elif m.name in LATO:
        col = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
        nodo = col.links[0].from_node
        while nodo.type != "TEX_IMAGE":
            nodo = next(i for i in nodo.inputs if i.links).links[0].from_node
        t = nuovo.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = texture(m.name, nodo.image)
        nuovo.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    materiali[m.name] = nuovo

coll = bpy.data.collections.new("Modello")
bpy.context.scene.collection.children.link(coll)
gira = Matrix.Translation((0, 0, 1.86)) @ Matrix.Rotation(math.pi / 2, 4, "Z")       # ruote sul piano del ferro
for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    nome = ob.data.materials[0].name
    if nome == "train_interior":
        continue
    me = ob.data.copy()
    me.transform(gira @ ob.matrix_world)
    me.materials.clear()
    me.materials.append(materiali[nome])
    nuovo = bpy.data.objects.new("pezzo", me)
    coll.objects.link(nuovo)
    if nome in TIENI:
        mod = nuovo.modifiers.new("meno", "DECIMATE")
        mod.ratio = TIENI[nome]
        bpy.context.view_layer.update()
        nuovo.data = bpy.data.meshes.new_from_object(nuovo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        nuovo.modifiers.clear()
urto = bpy.data.collections.new("Collider")
bpy.context.scene.collection.children.link(urto)
urto.hide_render = True
x, y, z0, z1 = 11.3, 1.45, 0.2, 3.95
me = bpy.data.meshes.new("urto")
me.from_pydata([(a * x, b * y, c) for c in (z0, z1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [],
               [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
urto.objects.link(bpy.data.objects.new("urto", me))

for ob in [o for o in bpy.data.objects if o.name not in coll.objects and o.name not in urto.objects]:
    bpy.data.objects.remove(ob)
for _ in range(3):
    bpy.ops.outliner.orphans_purge(do_recursive=True)
print("treno:", sum(len(p.vertices) - 2 for o in coll.objects for p in o.data.polygons), "triangoli")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(QUI, "treno.blend"), compress=True)
