"""
Le fotografie dei soggetti delle banconote del tavolo di briscola, prese dai modelli del gioco: ulivo, torre dell'orologio di Galatina,
faro di Punta Palascia, guglia di Soleto e Santa Croce. Tools/genera_carte.py le trasforma in incisioni.

    git lfs pull --include="Assets/Salento/Modelli/*.fbx"      (quelli dei quattro monumenti)
    blender -b --python Tools/soggetti_banconote.py -- [soggetto...]

Scrive Tools/sorgenti/carte/soggetto_<nome>.png, in grigio con lo sfondo trasparente.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, "..")
RIS = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento")
MODELLI = os.path.join(RADICE, "Assets", "Salento", "Modelli")
USCITA = os.path.join(QUI, "sorgenti", "carte")

# nome: (modello, giro della camera, altezza della camera rispetto al centro, sole da sinistra (gradi), taglio: da che altezza a che altezza in parti del totale)
SOGGETTI = {
    "ulivo": ("ulivo_1", 20, -.02, 50, (0, 1)),
    "torre": ("galatina_torre_orologio", 28, -.25, 55, (0, 1)),
    "faro": ("punta_palascia", 30, -.15, 55, (0, 1)),
    "guglia": ("soleto_guglia", 32, -.28, 55, (0, 1)),
    "croce": ("lecce_santa_croce", 14, -.25, 50, (0, 1)),
}


def prop(nome):
    """Un arredo dal JSON leggero del gioco (y in su) agli assi di Blender."""
    d = json.load(open(os.path.join(RIS, "Props", nome + ".json"), encoding="utf-8"))
    mats = []
    for m in d["materials"]:
        mt = bpy.data.materials.new(m["name"])
        mt.use_nodes = True
        nt, b = mt.node_tree, mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = .9
        if m.get("tex"):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(RIS, "Textures", m["tex"] + ".png"))
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
            if m.get("cutout"):
                nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        mats.append(mt)
    for p in d["parts"]:
        v, t, uv = p["v"], p["t"], p["uv"]
        me = bpy.data.meshes.new("p")
        me.from_pydata([(v[i], v[i + 2], v[i + 1]) for i in range(0, len(v), 3)], [], [(t[i], t[i + 2], t[i + 1]) for i in range(0, len(t), 3)])
        l = me.uv_layers.new()
        for k in me.loops:
            l.data[k.index].uv = uv[k.vertex_index * 2:k.vertex_index * 2 + 2]
        me.materials.append(mats[p["m"]])
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("p", me))


def scatta(nome, lato=800):
    modello, giro, su, sole, (da, a) = SOGGETTI[nome]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    f = os.path.join(MODELLI, modello + ".fbx")
    if os.path.exists(f):
        bpy.ops.import_scene.fbx(filepath=f)
        for o in list(s.objects):
            if o.type != "MESH" or "LOD1" in o.name or "LOD2" in o.name or "collider" in o.name.lower():
                bpy.data.objects.remove(o)
    else:
        prop(modello)
    bpy.context.view_layer.update()
    pt = [o.matrix_world @ Vector(c) for o in s.objects for c in o.bound_box]
    lo, hi = [min(p[i] for p in pt) for i in range(3)], [max(p[i] for p in pt) for i in range(3)]
    print(nome, "misure", [round(h - l, 1) for l, h in zip(lo, hi)], [o.name for o in s.objects][:6])
    alto = hi[2] - lo[2]
    centro = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + alto * (da + a) / 2))
    dist = max(hi[0] - lo[0], alto * (a - da)) * 4
    g = math.radians(giro)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    s.collection.objects.link(cam)
    cam.location = centro + Vector((math.sin(g) * dist, -math.cos(g) * dist, su * alto))
    cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_end = 5000
    cam.data.angle = 2 * math.atan(max((hi[0] - lo[0]) * 1.05, alto * (a - da) * 1.08) / 2 / dist)
    s.camera = cam
    l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    l.data.energy, l.data.angle = 4.2, .02
    l.rotation_euler = (math.radians(52), 0, g - math.radians(sole))
    s.collection.objects.link(l)
    w = bpy.data.worlds.new("w")
    s.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[1].default_value = .55
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 32, False
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = lato
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = os.path.join(USCITA, f"soggetto_{nome}.png")
    bpy.ops.render.render(write_still=True)


for n in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or SOGGETTI:
    scatta(n)
