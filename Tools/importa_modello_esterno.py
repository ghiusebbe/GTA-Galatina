"""
Pipeline universale Blender -> Unity per modelli 3D esterni (Hunyuan3D, Tripo AI,
Meshy, RealityScan, Mixamo, Quaternius, Kenney, Poly Haven).

Importa .glb / .gltf / .fbx / .obj, normalizza origine (base a Z=0, centrato X/Y),
scala in metri reali, orienta con --yaw, ridimensiona le texture (default <= 256 px),
decima al budget di triangoli richiesto, genera automaticamente:
  - <id>_LOD0, <id>_LOD1, <id>_collider  (per modelli statici, compatibile con LandmarkPrefabTools.cs)
  - oppure conserva Armature + animazioni (automatico se rileva uno scheletro, o con --rigged)
ed esporta un .fbx pronto per Unity (con texture copiate in .fbm/).

Uso:
    blender -b --python Tools/importa_modello_esterno.py -- <file_input> <id_output> [opzioni]

Opzioni principali:
    --tipo landmark|veicolo|personaggio|prop   Cartella di destinazione e budget default (default: landmark)
    --out <percorso.fbx>                       Percorso FBX esplicito (sovrascrive --tipo)
    --height <metri>                           Scala l'altezza totale (asse Z) in metri
    --length <metri>                           Scala la dimensione orizzontale maggiore (X o Y) in metri
    --yaw <gradi>                              Ruota attorno a Z (es. 90, 180, -90)
    --tris <numero>                            Budget massimo triangoli LOD0 (0 = non decimare)
    --tex-size <px>                            Lato massimo texture in pixel (default: 256; 0 = lascia originale)
    --rigged                                   Forza export con Armature/skinning/animazioni
    --static                                   Forza export statico con LOD0/LOD1/collider
    --keep-parts                               Non unire le mesh (utile es. per ruote separate nei veicoli)
    --preview <percorso.png>                   Renderizza un'anteprima EEVEE 3/4 per controllo visivo
"""
import argparse
import math
import os
import shutil
import sys
import tempfile

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

DEFAULTS_BY_TYPE = {
    "landmark":    {"out_dir": os.path.join(ROOT, "Assets", "Salento", "Modelli"),    "tris": 8000, "tex_size": 256},
    "veicolo":     {"out_dir": os.path.join(ROOT, "Assets", "Salento", "Veicoli"),    "tris": 3500, "tex_size": 256},
    "personaggio": {"out_dir": os.path.join(ROOT, "Assets", "Salento", "Personaggi"), "tris": 0,    "tex_size": 256},
    "prop":        {"out_dir": os.path.join(ROOT, "Modelli", "props_cc0"),            "tris": 500,  "tex_size": 256},
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="importa_modello_esterno.py")
    p.add_argument("input_path", help="Percorso del file .glb/.gltf/.fbx/.obj")
    p.add_argument("output_id", help="ID del modello in uscita (senza estensione)")
    p.add_argument("--tipo", choices=list(DEFAULTS_BY_TYPE.keys()), default="landmark")
    p.add_argument("--out", default=None, help="Percorso FBX esplicito")
    p.add_argument("--height", type=float, default=None, help="Altezza target in metri (asse Z)")
    p.add_argument("--length", type=float, default=None, help="Lunghezza orizzontale target in metri (max X/Y)")
    p.add_argument("--yaw", type=float, default=0.0, help="Rotazione Z in gradi")
    p.add_argument("--tris", type=int, default=None, help="Budget massimo triangoli LOD0 (0 = nessuna decimazione)")
    p.add_argument("--tex-size", type=int, default=None, help="Lato massimo texture in pixel (0 = invariate)")
    p.add_argument("--rigged", action="store_true", help="Conserva Armature e animazioni")
    p.add_argument("--static", action="store_true", help="Forza mesh statica con LOD0/LOD1/collider")
    p.add_argument("--keep-parts", action="store_true", help="Mantieni le mesh separate senza join")
    p.add_argument("--preview", default=None, help="Percorso PNG per anteprima EEVEE")
    return p.parse_args(argv)


def import_file(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        sys.exit(f"Formato non supportato: {ext} (usa .glb, .gltf, .fbx o .obj)")


def remove_non_model_objects():
    """Rimuove luci, camere e collezioni ausiliarie glTF_not_exported (es. bone shapes Icosphere)."""
    for coll in list(bpy.data.collections):
        if coll.name.startswith("glTF_not_exported"):
            for ob in list(coll.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(coll)
    for ob in list(bpy.data.objects):
        if ob.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(ob, do_unlink=True)


def mesh_tri_count(ob):
    return sum(max(0, len(p.vertices) - 2) for p in ob.data.polygons)


def world_bbox(mesh_objects):
    """Calcola la bounding box globale (min_v, max_v) valutata tramite depsgraph."""
    deps = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for ob in mesh_objects:
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        if not me:
            continue
        mw = ev.matrix_world
        for v in me.vertices:
            co = mw @ v.co
            xs.append(co.x)
            ys.append(co.y)
            zs.append(co.z)
        ev.to_mesh_clear()
    if not xs:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def prepare_textures(max_size, temp_dir):
    """Ridimensiona e salva su disco tutte le texture usate cosi' FBX COPY le esporta pulite."""
    used_images = set()
    for mat in bpy.data.materials:
        if not mat or not mat.use_nodes or not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "TEX_IMAGE" and node.image:
                used_images.add(node.image)

    saved = 0
    for idx, img in enumerate(sorted(used_images, key=lambda i: i.name)):
        if img.size[0] == 0 or img.size[1] == 0:
            continue
        w, h = img.size[0], img.size[1]
        if max_size and max_size > 0 and max(w, h) > max_size:
            scale = max_size / float(max(w, h))
            nw = max(4, int(round(w * scale)))
            nh = max(4, int(round(h * scale)))
            img.scale(nw, nh)
            print(f"  Texture '{img.name}': {w}x{h} -> {nw}x{nh}")
        else:
            print(f"  Texture '{img.name}': {w}x{h} (invariata)")

        clean_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in os.path.splitext(img.name)[0])
        if not clean_name:
            clean_name = f"tex_{idx}"
        out_png = os.path.join(temp_dir, f"{clean_name}.png")
        if img.packed_file:
            img.unpack(method="REMOVE")
        img.filepath_raw = out_png
        img.file_format = "PNG"
        img.save()
        saved += 1
    return saved


def decimate_object(ob, target_tris):
    cur = mesh_tri_count(ob)
    if not target_tris or target_tris <= 0 or cur <= target_tris:
        return cur
    ratio = max(0.05, min(0.99, target_tris / float(cur)))
    mod = ob.modifiers.new("dec", "DECIMATE")
    mod.ratio = ratio
    mod.use_collapse_triangulate = False
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    new_me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old_me = ob.data
    ob.data = new_me
    ob.modifiers.clear()
    if old_me.users == 0:
        bpy.data.meshes.remove(old_me)
    return mesh_tri_count(ob)


def build_static_lods(meshes, output_id, yaw_deg, target_h, target_l, max_tris, keep_parts):
    """Normalizza mesh statiche e genera LOD0/LOD1/collider (o mantiene parti separate)."""
    scene = bpy.context.scene
    export_coll = bpy.data.collections.new("Export")
    scene.collection.children.link(export_coll)

    # Applica i modificatori e trasforma tutte le mesh nello spazio mondo
    baked = []
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in meshes:
        ev = ob.evaluated_get(deps)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(ob.matrix_world)
        nob = bpy.data.objects.new(ob.name, me)
        export_coll.objects.link(nob)
        baked.append(nob)

    # Rimuovi gli oggetti originali importati
    for ob in list(bpy.data.objects):
        if ob not in baked:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Calcola trasformazione di normalizzazione (centra X/Y, base Z=0, ruota yaw, scala)
    bmin, bmax = world_bbox(baked)
    size = bmax - bmin
    cx = (bmin.x + bmax.x) * 0.5
    cy = (bmin.y + bmax.y) * 0.5
    cz = bmin.z

    scale_factor = 1.0
    if target_h and size.z > 1e-5:
        scale_factor = target_h / size.z
    elif target_l and max(size.x, size.y) > 1e-5:
        scale_factor = target_l / max(size.x, size.y)

    rot_m = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ").to_matrix().to_4x4()
    scale_m = Matrix.Scale(scale_factor, 4)
    trans_m = Matrix.Translation((-cx, -cy, -cz))
    norm_m = scale_m @ rot_m @ trans_m

    for ob in baked:
        ob.data.transform(norm_m)
        ob.data.update()

    # Ri-allinea finemente X/Y al centro e Z=0 dopo rotazione
    bmin2, bmax2 = world_bbox(baked)
    fix_m = Matrix.Translation((-(bmin2.x + bmax2.x) * 0.5, -(bmin2.y + bmax2.y) * 0.5, -bmin2.z))
    for ob in baked:
        ob.data.transform(fix_m)
        ob.data.update()

    if keep_parts:
        total_tris = sum(mesh_tri_count(o) for o in baked)
        if max_tris and max_tris > 0 and total_tris > max_tris:
            ratio = max_tris / float(total_tris)
            for ob in baked:
                decimate_object(ob, max(12, int(mesh_tri_count(ob) * ratio)))
        return baked

    # Unisci tutto in una singola mesh LOD0
    if len(baked) > 1:
        bpy.context.view_layer.update()
        with bpy.context.temp_override(active_object=baked[0], selected_editable_objects=baked):
            bpy.ops.object.join()
    lod0 = baked[0]
    lod0.name = f"{output_id}_LOD0"
    lod0.data.name = f"{output_id}_LOD0"

    if max_tris and max_tris > 0:
        decimate_object(lod0, max_tris)

    lod0_tris = mesh_tri_count(lod0)

    # LOD1 (~50% dei triangoli di LOD0, almeno 32 tris)
    lod1_me = lod0.data.copy()
    lod1_me.name = f"{output_id}_LOD1"
    lod1 = bpy.data.objects.new(f"{output_id}_LOD1", lod1_me)
    export_coll.objects.link(lod1)
    if lod0_tris > 120:
        decimate_object(lod1, max(32, int(lod0_tris * 0.5)))

    # Collider (~30% dei triangoli, massimo 1200 tris, mai vuoto)
    col_me = lod0.data.copy()
    col_me.name = f"{output_id}_collider"
    col = bpy.data.objects.new(f"{output_id}_collider", col_me)
    export_coll.objects.link(col)
    col_target = min(1200, max(24, int(lod0_tris * 0.3)))
    if lod0_tris > col_target:
        decimate_object(col, col_target)

    return [lod0, lod1, col]


def normalize_rigged(meshes, armatures, yaw_deg, target_h, target_l, max_tris):
    """Normalizza un modello con Armature (personaggi Mixamo / Kenney / Quaternius) preservando skinning e animazioni."""
    bpy.context.view_layer.update()
    bmin, bmax = world_bbox(meshes)
    size = bmax - bmin
    cx = (bmin.x + bmax.x) * 0.5
    cy = (bmin.y + bmax.y) * 0.5
    cz = bmin.z

    scale_factor = 1.0
    if target_h and size.z > 1e-5:
        scale_factor = target_h / size.z
    elif target_l and max(size.x, size.y) > 1e-5:
        scale_factor = target_l / max(size.x, size.y)

    # Crea un nodo radice pulito o trasforma i top-level roots preservando gerarchia e animazioni
    roots = [ob for ob in bpy.context.scene.objects if ob.parent is None]
    rot_m = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ").to_matrix().to_4x4()
    scale_m = Matrix.Scale(scale_factor, 4)
    trans_m = Matrix.Translation((-cx, -cy, -cz))
    norm_m = scale_m @ rot_m @ trans_m

    for r in roots:
        r.matrix_world = norm_m @ r.matrix_world

    bpy.context.view_layer.update()
    bmin2, bmax2 = world_bbox(meshes)
    fix_m = Matrix.Translation((-(bmin2.x + bmax2.x) * 0.5, -(bmin2.y + bmax2.y) * 0.5, -bmin2.z))
    for r in roots:
        r.matrix_world = fix_m @ r.matrix_world
    bpy.context.view_layer.update()

    # Decimazione opzionale sulle mesh skinned SOLO se richiesta esplicitamente (--tris > 0)
    total_tris = sum(mesh_tri_count(m) for m in meshes)
    if max_tris and max_tris > 0 and total_tris > max_tris:
        print(f"  ATTENZIONE: decimazione su mesh riggata ({total_tris} -> {max_tris} tris); usa --tris 0 per preservare topologia/skinning originali.")
        ratio = max_tris / float(total_tris)
        for m in meshes:
            if m.data.shape_keys:
                continue
            mod = m.modifiers.new("dec", "DECIMATE")
            mod.ratio = max(0.2, min(0.99, ratio))
            with bpy.context.temp_override(active_object=m, selected_editable_objects=[m]):
                bpy.ops.object.modifier_apply(modifier=mod.name)

    return list(bpy.context.scene.objects)


def render_preview(objects, preview_path):
    """Renderizza un'anteprima EEVEE 3/4 per verificare scala, orientamento e texture."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = preview_path

    # Nascondi LOD1 e collider dal render
    hidden = []
    render_meshes = []
    for ob in objects:
        if ob.type != "MESH":
            continue
        if ob.name.endswith("_LOD1") or ob.name.endswith("_collider"):
            ob.hide_render = True
            hidden.append(ob)
        else:
            render_meshes.append(ob)

    bmin, bmax = world_bbox(render_meshes)
    center = (bmin + bmax) * 0.5
    size = bmax - bmin
    radius = max(0.5, size.length * 0.5)

    # Sfondo cielo luminoso salentino
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.58, 0.76, 0.96, 1.0)
        bg.inputs[1].default_value = 1.1

    # Piano d'appoggio neutrale con griglia visiva implicita (colore pietra chiara)
    bpy.ops.mesh.primitive_plane_add(size=max(12.0, radius * 8.0), location=(0, 0, -0.005))
    ground = bpy.context.active_object
    gmat = bpy.data.materials.new("PreviewGround")
    gmat.use_nodes = True
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.76, 0.72, 0.64, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.9
    ground.data.materials.append(gmat)

    # Luce solare 3/4 + fill
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 3.2
    sun = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Euler((math.radians(48), math.radians(15), math.radians(-35)), "XYZ")

    fill_data = bpy.data.lights.new("Fill", type="SUN")
    fill_data.energy = 0.9
    fill = bpy.data.objects.new("Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.rotation_euler = Euler((math.radians(65), 0.0, math.radians(145)), "XYZ")

    # Camera 3/4 frontale (guarda da -Y/+X verso il centro, quindi mostra la facciata -Y)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 45.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    dist = radius * 2.7
    cam_pos = center + Vector((dist * 0.58, -dist * 0.78, max(size.z * 0.25, dist * 0.34)))
    cam.location = cam_pos
    direction = center - cam_pos
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
    bpy.ops.render.render(write_still=True)

    # Pulizia oggetti temporanei di anteprima
    for tmp in (ground, sun, fill, cam):
        bpy.data.objects.remove(tmp, do_unlink=True)
    for ob in hidden:
        ob.hide_render = False
    print(f"Anteprima salvata: {preview_path}")


def main():
    args = parse_args()
    in_path = os.path.abspath(args.input_path)
    if not os.path.isfile(in_path):
        sys.exit(f"File di input non trovato: {in_path}")

    defaults = DEFAULTS_BY_TYPE[args.tipo]
    max_tris = defaults["tris"] if args.tris is None else args.tris
    tex_size = defaults["tex_size"] if args.tex_size is None else args.tex_size

    if args.out:
        out_fbx = os.path.abspath(args.out)
    elif args.tipo == "prop":
        out_fbx = os.path.join(defaults["out_dir"], args.output_id, f"{args.output_id}.fbx")
    else:
        out_fbx = os.path.join(defaults["out_dir"], f"{args.output_id}.fbx")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"

    print(f"Importo {in_path} ...")
    import_file(in_path)
    remove_non_model_objects()

    meshes = [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]
    armatures = [ob for ob in bpy.context.scene.objects if ob.type == "ARMATURE"]
    if not meshes:
        sys.exit("Nessuna mesh trovata nel file importato!")

    is_rigged = (bool(armatures) and not args.static) or args.rigged
    orig_tris = sum(mesh_tri_count(m) for m in meshes)
    print(f"Trovate {len(meshes)} mesh ({orig_tris} tris), {len(armatures)} armature -> modalita' {'RIGGED' if is_rigged else 'STATICA'}")

    temp_tex_dir = tempfile.mkdtemp(prefix="salento_tex_")
    try:
        prepare_textures(tex_size, temp_tex_dir)

        if is_rigged:
            export_objs = normalize_rigged(meshes, armatures, args.yaw, args.height, args.length, max_tris)
        else:
            export_objs = build_static_lods(
                meshes, args.output_id, args.yaw, args.height, args.length, max_tris, args.keep_parts
            )

        export_meshes = [o for o in export_objs if o.type == "MESH"]
        bmin, bmax = world_bbox([o for o in export_meshes if not (o.name.endswith("_LOD1") or o.name.endswith("_collider"))])
        dim = bmax - bmin
        print(f"Dimensioni finali (m): X={dim.x:.2f}, Y={dim.y:.2f}, Z={dim.z:.2f} | base Z={bmin.z:.3f}")
        for o in export_meshes:
            print(f"  {o.name}: {mesh_tri_count(o)} triangoli")

        if args.preview:
            render_preview(export_objs, os.path.abspath(args.preview))

        os.makedirs(os.path.dirname(out_fbx), exist_ok=True)
        bpy.ops.object.select_all(action="DESELECT")
        for o in export_objs:
            if o.name in bpy.data.objects:
                o.select_set(True)

        if is_rigged:
            bpy.ops.export_scene.fbx(
                filepath=out_fbx,
                use_selection=True,
                object_types={"ARMATURE", "MESH", "EMPTY"},
                apply_scale_options="FBX_SCALE_ALL",
                axis_forward="-Z",
                axis_up="Y",
                bake_space_transform=False,
                add_leaf_bones=False,
                primary_bone_axis="Y",
                secondary_bone_axis="X",
                bake_anim=bool(bpy.data.actions),
                path_mode="COPY",
                embed_textures=False,
            )
        else:
            bpy.ops.export_scene.fbx(
                filepath=out_fbx,
                use_selection=True,
                object_types={"MESH", "EMPTY"},
                apply_scale_options="FBX_SCALE_ALL",
                axis_forward="Z",
                axis_up="Y",
                bake_space_transform=True,
                path_mode="COPY",
                embed_textures=False,
            )
        print(f"Esportato FBX Unity-ready: {out_fbx}")
    finally:
        shutil.rmtree(temp_tex_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
