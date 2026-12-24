"""Fotografa di lato un modello d'arma (glb) per farne l'icona della HUD: sfondo trasparente, 640x640, luce dall'alto a sinistra.

  blender -b --python Tools/icone_armi.py -- <modello.glb> <uscita.png> [specchio 0/1] [pezzi da nascondere, con la virgola]
  ASSE="x,y,z"  guarda da quella parte (di solito sceglie da solo il lato più largo)    LUCE=0.3  luce più debole

I modelli (tutti Sketchfab, CC BY 4.0) si scaricano a mano o con la sua API; le foto già fatte sono in Tools/sorgenti/hud/armi:
  pistola       low-poly-beretta-92fs-859943889553467eaa0203400117c595   specchio 1
  mitraglietta  low-poly-mini-uzi-4b585cdf292d4f0798ce40f0d5ff2507       ASSE=0,-1,0, nascosto Object_12 (il calcio ripiegato)
  doppietta     907aa49d5ae94bfc952d37f686f26ad1                         specchio 1
  fucile        5df7cc598b134b1cb19d41669df05c4b
  mazza         2669cf86386747449611396c0409db47
  pugno         6327d45995ce45dc8b11905826998b41                         ASSE=1,0,0 LUCE=0.30, poi genera_hud.py pugno
Dopo: python3 Tools/genera_hud.py armi
"""
import os
import sys

import bpy
from mathutils import Vector

src, out, specchio, nascondi = (sys.argv[sys.argv.index("--") + 1:] + ["0", ""])[:4]
luce = float(os.environ.get("LUCE", "1"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
s = bpy.context.scene
for o in s.objects:
    o.animation_data_clear()
    if o.type == "MESH" and (o.name in nascondi.split(",") or o.name.startswith("Icosphere")): o.hide_render = True

pezzi = [o for o in s.objects if o.type == "MESH" and not o.hide_render]
dg = bpy.context.evaluated_depsgraph_get()
P = [o.evaluated_get(dg).matrix_world @ v.co for o in pezzi for v in o.data.vertices]
mn, mx = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max))
d, centro = mx - mn, (mn + mx) / 2
i = min(range(3), key=lambda i: d[i])
v = Vector((0, 0, 0))
v[i] = 1 if i == 2 or specchio != "1" else -1
if os.environ.get("ASSE"):
    v = Vector([float(q) for q in os.environ["ASSE"].split(",")])
    d = d * 2.2

cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
s.collection.objects.link(co)
s.camera = co
L = max(d)
cam.type, cam.ortho_scale, cam.clip_start, cam.clip_end = "ORTHO", L * 1.06, L * .01, L * 10
co.location = centro + v * L * 3
co.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
bpy.context.view_layer.update()
m = co.matrix_world.to_3x3()


def sole(direzione, energia, colore):
    l = bpy.data.lights.new("s", "SUN")
    l.energy, l.color, l.angle = energia * luce, colore, .05
    o = bpy.data.objects.new("s", l)
    s.collection.objects.link(o)
    o.rotation_euler = (-(m @ Vector(direzione))).to_track_quat("-Z", "Y").to_euler()


sole((-.5, 1, .75), 5.5, (1, .95, .85))
sole((.6, -.7, .4), 1.2, (.7, .8, 1))
w = bpy.data.worlds.new("w")
s.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .8 * luce
s.render.engine = "CYCLES"
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 16, False, 3
s.render.resolution_x = s.render.resolution_y = 640
s.render.film_transparent = True
s.view_settings.view_transform = "Standard"
s.render.filepath = out
bpy.ops.render.render(write_still=True)
