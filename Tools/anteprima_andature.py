"""
Anteprima delle andature (Tools/andature_100style.py) coi personaggi del gioco, da lanciare con Blender. Il pavimento scorre alla velocità
scritta in andature.json, la stessa a cui il gioco sposta il personaggio: se un piede appoggiato si muove sulle mattonelle, pattina.

    blender -b --python Tools/anteprima_andature.py -- <uscita.png|uscita.mp4> <personaggio:andatura[:passo|fermo|corsa|parla]> [...]
        [--secondi 4] [--fps 20] [--istanti 6] [--lato 480] [--da 35] [--bello] [--clip]

  PNG: una riga per personaggio, --istanti pose lungo il giro. MP4: tutti in fila che camminano.
  --bello: luce e ombre di EEVEE (lento). Senza, un disegno svelto.
  --clip: dopo i due punti c'è il nome di una clip qualunque di Personaggi/Clip (per esempio uccio:Walk_Loop); il pavimento sta fermo.
  I personaggi sono in Git LFS: git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/<nome>.fbx"
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fbx_corpo as F

a, pos, opz = sys.argv[sys.argv.index("--") + 1:], [], {"secondi": 4.0, "fps": 20, "istanti": 6, "lato": 480, "da": 35.0}
i = 0
while i < len(a):
    if a[i] in ("--clip", "--bello"):
        opz[a[i][2:]] = True
    elif a[i].startswith("--"):
        opz[a[i][2:]] = type(opz[a[i][2:]])(a[i + 1])
        i += 1
    else:
        pos.append(a[i])
    i += 1
uscita, scelti = pos[0], pos[1:]
video = uscita.endswith(".mp4")
TAB = {v["id"]: v for v in json.load(open(os.path.join(F.PERSONAGGI, "..", "andature.json"), encoding="utf-8"))["andature"]}
PASSO_X = 1.25

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def materiale(nome, col):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    m.diffuse_color = (*col, 1)
    return m


chiaro, scuro = materiale("chiaro", (0.62, 0.55, 0.42)), materiale("scuro", (0.45, 0.38, 0.28))


class Attore:
    def __init__(self, testo, x):
        p = testo.split(":")
        self.nome, self.x = p[0], x
        if opz.get("clip"):
            self.clip, self.vel, self.scritta = F.Clip(p[1]), 0.0, p[1]
        else:
            v, tipo = TAB[p[1]], p[2] if len(p) > 2 else "passo"
            self.clip = F.Clip(v[tipo])
            self.vel = {"passo": v["velocita"], "corsa": v.get("velocitaCorsa", 0.0)}.get(tipo, 0.0)
            self.scritta = v["nome"]
        f = os.path.join(F.PERSONAGGI, self.nome + ".fbx")
        self.corpo = F.Corpo(f)
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=f, use_anim=False)
        nuovi = [o for o in bpy.data.objects if o not in prima]
        self.o = next(o for o in nuovi if o.type == "MESH")
        self.o.modifiers.clear()
        if self.o.data.shape_keys:
            self.o.shape_key_clear()
        self.o.parent = None
        self.o.matrix_world.identity()
        self.o.data.transform(self.o.matrix_world)
        if len(self.o.data.vertices) != len(self.corpo.v):
            raise RuntimeError(f"{self.nome}: vertici diversi fra Blender e fbx_corpo")
        for m in self.o.data.materials:                             # solo colore: rilievi e riflessi qui non servono
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            for k in ("Normal", "Metallic", "Specular IOR Level", "Roughness"):
                for l in list(b.inputs[k].links):
                    m.node_tree.links.remove(l)
            b.inputs["Roughness"].default_value = 0.85
            b.inputs["Specular IOR Level"].default_value = 0.15
        for o in nuovi:
            if o is not self.o:
                bpy.data.objects.remove(o)
        # mattonelle da mezzo metro
        v, t, mat = [], [], []
        for r in range(-8, 9):
            for c in (0, 1):
                k = len(v)
                x0, y0 = -0.5 + 0.5 * c, r * 0.5
                v += [(x0, y0, 0), (x0 + 0.5, y0, 0), (x0 + 0.5, y0 + 0.5, 0), (x0, y0 + 0.5, 0)]
                t.append((k, k + 1, k + 2, k + 3))
                mat.append((r + c) % 2)
        me = bpy.data.meshes.new("piano")
        me.from_pydata(v, [], t)
        me.materials.append(chiaro); me.materials.append(scuro)
        me.polygons.foreach_set("material_index", mat)
        self.piano = bpy.data.objects.new("piano", me)
        sc.collection.objects.link(self.piano)

    def metti(self, t, x=None, y=0.0):
        """Unity (x a destra, y su, z avanti) -> Blender (x, z, y), camminando verso -Y. In fila stanno di traverso alla camera."""
        if x is None:
            x, y = self.x * math.cos(math.radians(opz["da"])), self.x * math.sin(math.radians(opz["da"]))
        v = self.corpo.posa(*self.clip.a(t % self.clip.fine))
        w = np.empty_like(v)
        w[:, 0], w[:, 1], w[:, 2] = -v[:, 0] + x, -v[:, 2] + y, v[:, 1]
        self.o.data.vertices.foreach_set("co", w.ravel())
        self.o.data.update()
        self.piano.location = (x, y + (self.vel * t) % 1.0, 0)


attori = [Attore(t, k * PASSO_X) for k, t in enumerate(scelti)]
luce = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
luce.data.energy, luce.data.angle, luce.rotation_euler = 3.6, 0.05, (math.radians(48), 0, math.radians(-35))
sc.collection.objects.link(luce)
w = bpy.data.worlds.new("cielo")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (0.55, 0.68, 0.85, 1), 0.8
sc.world = w
if opz.get("bello"):                                              # EEVEE: 4 s a immagine senza scheda grafica
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 8
else:                                                             # Workbench: più svelto, basta per guardare i movimenti
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "TEXTURE"
    sc.display.shading.show_shadows, sc.display.shading.shadow_intensity = True, 0.35
    sc.display.light_direction = (-0.35, -0.45, 0.82)
    w.color = (0.19, 0.27, 0.36)
    sc.view_settings.exposure, sc.display.shading.show_specular_highlight = 1.1, False
    sc.display.render_aa = "FXAA"
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"


def inquadra(centro, largo, alto, gradi):
    g, su = math.radians(gradi), math.radians(12)
    d = np.array([math.sin(g) * math.cos(su), -math.cos(g) * math.cos(su), math.sin(su)])
    cam.location = np.array(centro) + d * 12
    cam.rotation_euler = (math.radians(90) - su, 0, g)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.ortho_scale = max(alto, largo * sc.render.resolution_y / sc.render.resolution_x)


if video:
    n = len(attori)
    largo, meta = (n - 1) * PASSO_X + 1.3, (n - 1) * PASSO_X / 2
    sc.render.resolution_x, sc.render.resolution_y = int(opz["lato"] * largo / 2.15) // 2 * 2, int(opz["lato"]) // 2 * 2
    inquadra((meta * math.cos(math.radians(opz["da"])), meta * math.sin(math.radians(opz["da"])), 0.93), largo, 2.15, opz["da"])
    N = int(opz["secondi"] * opz["fps"])
    sc.render.fps = opz["fps"]
    cartella = uscita[:-4] + "_f"
    os.makedirs(cartella, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    for f in range(N):
        for q in attori:
            q.metti(f / opz["fps"])
        sc.render.filepath = os.path.join(cartella, "%04d.png" % f)
        bpy.ops.render.render(write_still=True)
    print("FOTOGRAMMI", N, "in", cartella)
else:
    n, m = opz["istanti"], len(attori)
    L = int(opz["lato"])
    sc.render.resolution_x, sc.render.resolution_y = L * 2 // 3, L
    sc.render.image_settings.file_format = "PNG"
    foglio = np.zeros((m * L, n * (L * 2 // 3), 4), np.float32)
    for r, q in enumerate(attori):
        for z in attori:
            z.o.hide_render = z.piano.hide_render = z is not q
        inquadra((0, 0, 0.93), 1.4, 2.1, opz["da"])
        for k in range(n):
            q.metti(q.clip.fine * k / n, 0.0)
            sc.render.filepath = uscita + ".tmp.png"
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(sc.render.filepath)
            px = np.array(im.pixels[:], np.float32).reshape(L, L * 2 // 3, 4)
            foglio[(m - 1 - r) * L:(m - r) * L, k * (L * 2 // 3):(k + 1) * (L * 2 // 3)] = px
            bpy.data.images.remove(im)
    os.remove(uscita + ".tmp.png")
    im = bpy.data.images.new("foglio", foglio.shape[1], foglio.shape[0])
    im.pixels.foreach_set(foglio.ravel())
    im.filepath_raw, im.file_format = uscita, "PNG"
    im.save()
    print("FATTO", uscita)
