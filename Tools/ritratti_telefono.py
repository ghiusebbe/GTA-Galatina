"""Le foto dei contatti del telefono: il busto di un personaggio del gioco, fondo trasparente (circa 10 s l'uno).

    blender -b -t 4 --python Tools/ritratti_telefono.py -- Tools/sorgenti/telefono/facce 384 nonna_tetta gino ...
    ... parcheggio_pippi:folla_uomo_03        chi è uno della folla vestito in un altro modo (la cartella parcheggio_pippi_tex)

Il .fbx del personaggio deve esserci davvero (git lfs pull). Poi python3 Tools/genera_telefono.py le mette su uno sfondo e nel gioco.
"""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; fuori, lato, ids = a[0], int(a[1]), a[2:]
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets/Salento/Resources/Salento/Personaggi/")
# di quanto si gira la telecamera: ognuno guarda un po' da una parte
GIRA = {"nonna_tetta": 14, "gino": -16, "don_mimmo": 18, "commissaria": -10, "don_toto": -20, "mesciu_ninu": 4, "ninetta": 14, "spada": -8, "scarpone": 10, "zio_cosimo": -14, "mamma_nzina": 12, "greco": 6, "uccio": -12,
        "parcheggio_pippi": 12, "parcheggio_vitu": -14, "parcheggio_gigi": 8}
for i in ids:
    i, corpo = (i.split(":") + [i])[:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=P + corpo + ".fbx", use_anim=False)
    sc = bpy.context.scene
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    ossa = {b.name: b for b in arm.data.bones}
    testa = next(b for n, b in ossa.items() if "head" in n.lower() and "top" not in n.lower())
    mesh = [o for o in sc.objects if o.type == "MESH"]
    for o in mesh:
        if "LOD" in o.name and "LOD0" not in o.name: o.hide_render = True
    h = arm.matrix_world @ testa.head_local
    for m in {m for o in mesh for m in o.data.materials if m}:
        for n in (m.node_tree.nodes if m.use_nodes else []):
            if n.type == "BSDF_PRINCIPLED": n.inputs["Roughness"].default_value = .75; n.inputs["Specular IOR Level"].default_value = .25
            vestito = P + i + "_tex/" + os.path.basename(n.image.filepath.replace("\\", "/")) if corpo != i and n.type == "TEX_IMAGE" and n.image else ""
            if os.path.exists(vestito): n.image = bpy.data.images.load(vestito)
            if n.type == "TEX_IMAGE" and (not n.image or not n.image.has_data and n.image.size[0] == 0): print("  manca", n.image and n.image.filepath)
    alt = .235; centro = Vector((h.x, h.y, h.z + alt * (.52 if i in ("don_toto", "greco") else .36)))      # chi ha il cappello sta più in basso
    if i == "mesciu_ninu": alt = .27; centro = Vector((h.x, h.y, h.z + .02))
    r = math.radians(GIRA.get(i, 0)); d = 1.9
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 85; cam.data.sensor_width = 36
    cam.location = centro + Vector((math.sin(r) * d, math.cos(r) * d, .04)); cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = 2 * math.atan(alt * .80 / d)
    def luce(pos, e, col, g):
        l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.color = col; l.size = g
        o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); pos = (-pos[0], -pos[1], pos[2]); o.location = centro + Vector(pos); o.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    luce((-.7, -1.7, .7), 44, (1, .95, .88), 1.1); luce((1.2, -1.3, -.1), 20, (.85, .92, 1), 1.6); luce((.9, 1.1, .9), 40, (1, .78, .5), .5)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .55, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
    sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = lato; sc.render.filepath = os.path.join(fuori, i + ".png"); bpy.ops.render.render(write_still=True)
