"""
Arredi urbani da Poly Haven (CC0) per i paesi, esportati come oggetti ripetuti (JSON leggero + texture):
  lampione         lanterna su palo (street_lamp_01)
  lanterna_muro    lanterna a braccio da facciata (street_lamp_02), il muro è a y = 0
  panchina         panchina in ghisa e listelli di legno, modellata da noi (kit.panchina(), la stessa delle piazze)
  vaso_terracotta  vaso di coccio (planter_pot_clay)
  vaso_pianta      vaso con pianta (potted_plant_02)
  tavolino_bar     tavolino con due sedie da dehors (outdoor_table_chair_set_01)

Prima scarica i modelli glTF 1k in Tools/ref_models/polyhaven/<id>/ (model.gltf + textures/).
    blender -b --python Tools/modelli/props_citta.py              (tutti)
    blender -b --python Tools/modelli/props_citta.py -- panchina  (solo quelli nominati)
"""
import math
import os
import shutil
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import RADICE, esporta_prop, nuova_scena  # noqa: E402
sys.path.insert(0, os.path.join(RADICE, "Modelli"))
import kit  # noqa: E402

SORGENTI = os.path.join(RADICE, "Tools", "ref_models", "polyhaven")
CARTELLA_TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")

# nome gioco: (id Poly Haven, filtro sugli oggetti, triangoli massimi, lato texture, muro, gira)
#   muro: il retro va a y = 0 (oggetti appesi alle facciate); gira: ruota di 180° (il davanti deve guardare +Y)
PROPS = {
    "lampione": ("street_lamp_01", None, 1200, 256, False, False),
    "lanterna_muro": ("street_lamp_02", None, 900, 256, True, True),
    "vaso_terracotta": ("planter_pot_clay", None, 300, 128, False, False),
    "vaso_pianta": ("potted_plant_02", lambda o: not o.name.endswith("dirt"), 900, 256, False, False),
    "tavolino_bar": ("outdoor_table_chair_set_01", None, 1400, 256, False, False),
    "lavagnetta": ("standing_chalkboard_01", None, 2400, 256, False, False),
    "portone": ("large_castle_door", None, 500, 256, True, False),
    "serranda_1": ("rollershutter_door", lambda o: not o.name.endswith("graffiti"), 400, 256, True, True),
    "serranda_2": ("rollershutter_door", lambda o: o.name.endswith("graffiti"), 400, 256, True, True),
}


def immagine_base(mat):
    """La texture del colore base (Principled BSDF -> Base Color)."""
    if not mat or not mat.use_nodes:
        return None
    for nodo in mat.node_tree.nodes:
        if nodo.type == "BSDF_PRINCIPLED":
            for link in nodo.inputs["Base Color"].links:
                if link.from_node.type == "TEX_IMAGE":
                    return link.from_node.image
    return None


def prepara(nome, pid, filtro, tris_max, lato, muro, gira):
    nuova_scena()
    bpy.ops.import_scene.gltf(filepath=os.path.join(SORGENTI, pid, "model.gltf"))
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH" or (filtro and not filtro(o)):
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]

    # un oggetto per materiale (esporta_prop legge un solo materiale per oggetto)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]

    # meno triangoli, in proporzione a quanti ne ha ogni pezzo
    totale = sum(len(o.data.polygons) for o in meshes)
    if totale > tris_max:
        for o in meshes:
            mod = o.modifiers.new("dec", "DECIMATE")
            mod.ratio = max(0.02, tris_max / totale)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier="dec")

    # base a quota 0, centrato; per le lanterne a muro il muro va a y = 0 e la lanterna sporge verso +Y
    # (in street_lamp_02 la piastra a muro è sul lato +Y: si gira di 180°)
    if gira:
        for o in meshes:
            o.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
        bpy.context.view_layer.update()   # altrimenti bound_box resta quello di prima
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    sposta = Vector((-(mn.x + mx.x) / 2, -mn.y if muro else -(mn.y + mx.y) / 2, -mn.z))
    for o in meshes:
        o.location += sposta
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.transform_apply(location=True)

    # materiali: vetro/lampadina -> "lanterna" (il gioco usa il suo vetro caldo); gli altri con texture ridotta
    os.makedirs(CARTELLA_TEX, exist_ok=True)
    for i, o in enumerate(sorted(meshes, key=lambda o: o.name)):
        mat = o.data.materials[0] if o.data.materials else None
        if not mat:
            continue
        low = mat.name.lower()
        if "glass" in low or "bulb" in low:
            mat.name = "lanterna_" + nome
            continue
        img = immagine_base(mat)
        nome_tex = f"{nome}_{i}"
        mat.name = nome_tex + ("_foglie" if "leaves" in low else "")
        if img:
            img = img.copy()
            img.scale(lato, lato)
            img.filepath_raw = os.path.join(CARTELLA_TEX, nome_tex + ".png")
            img.file_format = "PNG"
            img.save()
            mat["tex"] = "props/" + nome_tex
    dims = mx - mn
    print(f"{nome}: {sum(len(o.data.polygons) for o in meshes)} facce, {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} m")
    esporta_prop(nome)


def panchina():
    """la panchina delle piazze (Modelli/kit.py), con la sua texture copiata fra quelle degli arredi."""
    nuova_scena()
    me = kit.panchina()
    me.materials[0]["tex"] = "props/panchina"
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("panchina", me))
    shutil.copyfile(os.path.join(RADICE, "Modelli", "textures", "salento_panchina.png"), os.path.join(CARTELLA_TEX, "panchina.png"))
    esporta_prop("panchina")


chiesti = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for nome, args in PROPS.items():
    if not chiesti or nome in chiesti:
        prepara(nome, *args)
if not chiesti or "panchina" in chiesti:
    panchina()
