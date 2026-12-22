"""Viste piatte di un veicolo (fianco sinistro, destro, dall'alto, 200 px/m) su cui far dipingere la livrea
(Nano Banana), e il foglio unico con tutte le viste di più mezzi.
Uso:  blender -b --python Tools/livree_viste.py -- <cartella_uscita> <id> [<id> ...]
Esce: <cartella>/<id>_{sinistra,destra,sopra}.png, <id>_viste.json, livree_da_dipingere.png e foglio.json.
Poi l'immagine dipinta si ritaglia con Tools/livree_ritaglia.py."""
import bpy, sys, os, math, json
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VEICOLI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
PX = 200


def viste(fbx, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    for o in list(bpy.data.objects):
        if o.name.startswith("Scritte"):
            bpy.data.objects.remove(o, do_unlink=True)
    ms = [o for o in bpy.data.objects if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_shadows = "FLAT", "TEXTURE", False   # niente ombre: si dipingono i colori veri
    # ...ma la forma deve leggersi anche su un mezzo bianco: contorno e spigoli scuri, sfondo del foglio più scuro
    sh.show_object_outline, sh.object_outline_color = True, (0.05, 0.05, 0.06)
    sh.show_cavity, sh.cavity_type = True, "SCREEN"
    sh.curvature_ridge_factor, sh.curvature_valley_factor = 0.0, 2.0
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w")
    sc.render.film_transparent = True
    m = 0.15
    info = {}

    def vista(nome, loc, rot, larg, alt, centro):
        cam = bpy.data.cameras.new(nome)
        cam.type, cam.ortho_scale = "ORTHO", max(larg, alt)
        co = bpy.data.objects.new(nome, cam)
        sc.collection.objects.link(co)
        sc.camera = co
        co.location, co.rotation_euler = loc, rot
        sc.render.resolution_x, sc.render.resolution_y = int(round(larg * PX)), int(round(alt * PX))
        sc.render.filepath = f"{out}_{nome}.png"
        bpy.ops.render.render(write_still=True)
        info[nome] = {"centro": list(centro), "larg": larg, "alt": alt, "px_m": PX}

    L, H, W = hi.y - lo.y + 2 * m, hi.z - lo.z + 2 * m, hi.x - lo.x + 2 * m
    cy, cz = (lo.y + hi.y) / 2, (lo.z + hi.z) / 2
    vista("sinistra", (20, cy, cz), (math.radians(90), 0, math.radians(90)), L, H, (cy, cz))   # muso a sinistra
    vista("destra", (-20, cy, cz), (math.radians(90), 0, math.radians(-90)), L, H, (cy, cz))   # muso a destra
    vista("sopra", (0, cy, 20), (0, 0, 0), W, L, (0, cy))                                      # muso in basso
    vista("fronte", (0, -20, cz), (math.radians(90), 0, 0), W, H, (0, cz))                    # per i confronti
    json.dump(info, open(out + "_viste.json", "w"), indent=1)


def foglio(cartella, ids):
    import numpy as np
    viste_n = ["sinistra", "destra", "sopra"]
    imgs = {}
    for i in ids:
        for v in viste_n:
            im = bpy.data.images.load(os.path.join(cartella, f"{i}_{v}.png"))
            w, h = im.size
            a = np.empty(w * h * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            imgs[(i, v)] = a.reshape(h, w, 4)[::-1]          # righe dall'alto
    colw = [max(imgs[(i, v)].shape[1] for i in ids) for v in viste_n]
    righe = [max(imgs[(i, v)].shape[0] for v in viste_n) for i in ids]
    pad, et = 30, 50
    W = sum(colw) + pad * 4
    H = sum(righe) + (pad + et) * len(ids) + pad
    f = np.ones((H, W, 4), dtype=np.float32)
    FONDO = (92, 102, 117)                   # blu-grigio scuro: il bianco si stacca (lo legge livree_ritaglia.py)
    f[..., :3] = np.array(FONDO) / 255
    pos = {}
    y = pad
    for r, i in enumerate(ids):
        x = pad
        for c, v in enumerate(viste_n):
            a = imgs[(i, v)]
            h, w = a.shape[:2]
            blocco = f[y + et:y + et + h, x:x + w]
            blocco[..., :3] = a[..., :3] * a[..., 3:] + blocco[..., :3] * (1 - a[..., 3:])
            pos[f"{i}_{v}"] = [x, y + et, w, h]
            x += colw[c] + pad
        y += et + righe[r] + pad
    im = bpy.data.images.new("foglio", W, H, alpha=True)
    im.pixels.foreach_set(f[::-1].ravel())
    im.filepath_raw = os.path.join(cartella, "livree_da_dipingere.png")
    im.file_format = "PNG"
    im.save()
    json.dump({"size": [W, H], "pos": pos, "fondo": FONDO}, open(os.path.join(cartella, "foglio.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    cartella, ids = a[0], a[1:]
    os.makedirs(cartella, exist_ok=True)
    for i in ids:
        viste(os.path.join(VEICOLI, i + ".fbx"), os.path.join(cartella, i))
    foglio(cartella, ids)
    print("[livree] foglio:", os.path.join(cartella, "livree_da_dipingere.png"),
          "(i titoli sopra le viste: scrivili tu nel messaggio, qui ci sono solo le auto)")
