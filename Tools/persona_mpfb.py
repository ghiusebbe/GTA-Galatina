# Crea un personaggio con MPFB (MakeHuman per Blender, asset CC0): corpo vero, vestiti e scheletro "game_engine".
# Uso (Blender >= 4.2 con l'estensione MPFB e i pacchetti CC0 caricati):
#   blender -b --python Tools/persona_mpfb.py -- <personaggio.json> <out.blend>
# Il json descrive il personaggio: "phenotype" (gender, age, muscle, weight, height, proportions, race),
# "skin", "proxy", "eyebrows", "hair", "clothes" (cartelle della libreria MPFB) e "colori" opzionali
# {"nome_materiale": [r, g, b]} per ritingere i vestiti come nei riferimenti.
import bpy, sys, json
from bl_ext.user_default.mpfb.services.humanservice import HumanService

a = sys.argv[sys.argv.index("--") + 1:]
p = json.load(open(a[0], encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True)

def f(kind, name, ext): return f"{name}/{name}.{ext}" if name else ""
info = HumanService._create_default_human_info_dict()
info["phenotype"].update(p["phenotype"])
info["rig"] = "game_engine"
info["skin_mhmat"] = f("skins", p["skin"], "mhmat")
info["skin_material_type"] = "MAKESKIN"
info["proxy"] = f("proxymeshes", p.get("proxy", ""), "proxy")
info["eyes"] = "low-poly/low-poly.mhclo"
info["eyebrows"] = f("eyebrows", p.get("eyebrows", "eyebrow001"), "mhclo")
info["hair"] = f("hair", p.get("hair", ""), "mhclo")
info["clothes"] = [f"{c}/{c}.mhclo" for c in p["clothes"]]
info["clothes_material_type"] = "MAKESKIN"
info["alternative_materials"] = {}
s = HumanService.get_default_deserialization_settings()
s["subdiv_levels"] = 0
s["override_skin_model"] = "MAKESKIN"
basemesh = HumanService.deserialize_from_dict(info, s)

import os, glob
from mathutils import Vector
from bl_ext.user_default.mpfb.services.locationservice import LocationService
vesti = {c: o for o in bpy.data.objects if o.type == "MESH" for c in p["clothes"] + [p.get("hair", "-")] if o.name.endswith(c)}

# capi senza materiale (es. la coppola): materiale semplice con la prima PNG della sua cartella
for c, o in vesti.items():  # (capelli compresi)
    if o.data.materials and o.data.materials[0]: continue
    png = sorted(g for g in glob.glob(os.path.join(LocationService.get_user_data("clothes"), c, "*.png")) if "norm" not in g.lower())
    m = bpy.data.materials.new(o.name); m.use_nodes = True
    if png:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(png[0])
        m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    o.data.materials.append(m)

# Ritocchi scritti nei pixel (copia della texture, impacchettata nel .blend): l'FBX porta solo la texture,
# non i nodi, quindi niente tinte fatte con i nodi.
import numpy as np
def base_tex(mat):
    """Il nodo immagine che arriva al Base Color (risalendo i nodi MakeSkin)."""
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); coda = [bsdf.inputs["Base Color"]]
    while coda:
        for l in coda.pop(0).links:
            if l.from_node.type == 'TEX_IMAGE' and not any(k in l.from_node.image.name.lower() for k in ("_ao", "norm", "bump")): return l.from_node
            coda += list(l.from_node.inputs)

def ritocca_pixel(mat, f):
    tex = base_tex(mat); im = tex.image.copy(); tex.image = im
    w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1]  # righe dall'alto
    im.name = im.filepath_raw = mat.name + "_ritoccata.png"; im.file_format = "PNG"  # senza ".png" Unity non legge la texture dentro l'FBX
    f(px); im.pixels = px[::-1].ravel(); im.pack()

# "ritocca": {capo: [[x0,y0,x1,y1], ...]} pixel dall'alto a sinistra: via scritte e loghi (colorati o scuri)
# riempiendoli con la stoffa intorno
def togli_logo(rett):
    def f(px):
        for x0, y0, x1, y1 in rett:
            z = px[y0:y1, x0:x1, :3]; lum = z.mean(2)
            brutto = (z[..., 0] - z[..., 2] > 0.08) | (lum < np.median(lum) - 0.05)
            for _ in range(3): brutto = brutto | np.roll(brutto, 1, 0) | np.roll(brutto, -1, 0) | np.roll(brutto, 1, 1) | np.roll(brutto, -1, 1)
            buono = ~brutto
            for _ in range(80):  # diffusione dai pixel buoni
                s = np.zeros_like(z); n = np.zeros(lum.shape, np.float32)
                for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    s += np.roll(z * buono[..., None], (dy, dx), (0, 1)); n += np.roll(buono, (dy, dx), (0, 1))
                nuovo = ~buono & (n > 0); z[nuovo] = s[nuovo] / n[nuovo][:, None]; buono |= nuovo
            px[y0:y1, x0:x1, :3] = z
    return f
for c, rett in p.get("ritocca", {}).items(): ritocca_pixel(vesti[c].data.materials[0], togli_logo(rett))

# "colori": {capo: [r, g, b, (luce)]} luminanza della texture (tiene trama e pieghe) per il colore voluto;
# "luce" opzionale schiarisce (capelli scuri -> grigi)
def tinta(rgb):
    luce = rgb[3] if len(rgb) > 3 else 0.0
    def f(px):
        lum = px[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        px[..., :3] = (luce + lum * (1 - luce))[..., None] * np.minimum(1, 2 * np.array(rgb[:3], np.float32))
    return f
for c, rgb in p.get("colori", {}).items(): ritocca_pixel(vesti[c].data.materials[0], tinta(rgb))

# "pelle": [r, g, b] moltiplica l'incarnato (es. piu' caldo e scuro per un salentino abbronzato)
if "pelle" in p:
    def scalda(px): px[..., :3] *= np.array(p["pelle"], np.float32)
    ritocca_pixel(bpy.data.materials["Human.body"], scalda)


# "sotto": {capo: [capi sopra]} -> via le facce del capo che stanno nell'altezza di quelli sopra (bordi che spuntano)
import bmesh
for c, sopra in p.get("sotto", {}).items():
    o = vesti[c]; bm = bmesh.new(); bm.from_mesh(o.data)
    for s in sopra:
        zs = [(vesti[s].matrix_world @ v.co).z for v in vesti[s].data.vertices]; z0, z1 = min(zs) + 0.05, max(zs) - 0.06
        via = [f for f in bm.faces if any(z0 < (o.matrix_world @ v.co).z < z1 for v in f.verts)]
        bmesh.ops.delete(bm, geom=via, context='FACES'); print("tolte", len(via), "facce di", c, "sotto", s)
    bm.to_mesh(o.data); bm.free()
print("OGGETTI", [(o.name, o.type, len(o.data.polygons) if o.type == 'MESH' else '') for o in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath=a[1])
print("salvato", a[1])
