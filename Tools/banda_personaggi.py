"""
Musicisti della banda del paese, dai modelli dei carabinieri (Rocketbox, MIT) già sullo scheletro del gioco:

    blender -b --python-exit-code 1 --python Tools/banda_personaggi.py

Un musicista non porta fondina, radio e manette: toglie i pezzi con le texture m172_equipment e m172_pistol e salva
bandista_01..04.fbx con le stesse opzioni di rig_ual.py. Ossa, pesi e forme del viso restano quelli (li controlla alla fine).
Le texture sono quelle dei carabinieri; i colori della divisa li cambia "texture" in personaggi.json (Tools/casarano_vestiti.py).
"""
import glob
import os
import random
import re

import bmesh
import bpy

QUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento", "Personaggi")
QUI = os.path.normpath(QUI)
FACCE = {"bandista_01": "carabiniere_05", "bandista_02": "carabiniere_02", "bandista_03": "carabiniere_01", "bandista_04": "carabiniere_04"}


def apri(nome):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(QUI, nome + ".fbx"))


def misure():
    """Ossa, vertici e forme del viso del corpo senza attrezzatura: devono restare uguali."""
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ossa = {b.name: [round(v, 4) for r in (arm.matrix_world @ b.matrix_local) for v in r] for b in arm.data.bones}
    corpi = {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            z = [(o.matrix_world @ v.co).z for v in o.data.vertices]
            corpi[o.name] = (len(o.data.vertices), round(min(z), 3), round(max(z), 3), len(o.vertex_groups),
                             len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0, o.parent.name if o.parent else "")
    return ossa, corpi, [round(v, 4) for r in arm.matrix_world for v in r]


def main():
    for nuovo, da in FACCE.items():
        apri(da)
        tex = os.path.join(QUI, da + "_tex")
        for im in bpy.data.images:
            f = glob.glob(os.path.join(tex, os.path.basename(im.filepath.replace("\\", "/"))))
            if f:
                im.filepath = f[0]
                im.filepath_raw = f[0]
        for o in [x for x in bpy.data.objects if x.type == "MESH"]:
            me = o.data
            via = [i for i, m in enumerate(me.materials) if m and ("equ" in m.name.lower() or "pistol" in m.name.lower())]
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in via], context="FACES")
            bm.to_mesh(me)
            bm.free()
            for i in sorted(via, reverse=True):
                me.materials.pop(index=i)
        next(o for o in bpy.data.objects if o.type == "MESH").name = nuovo
        prima = misure()
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.objects:
            o.select_set(o.type in ("ARMATURE", "MESH"))
        out = os.path.join(QUI, nuovo + ".fbx")
        bpy.ops.export_scene.fbx(filepath=out, use_selection=True, add_leaf_bones=False, bake_anim=False, path_mode="RELATIVE",
                                 embed_textures=False, armature_nodetype="NULL", apply_scale_options="FBX_SCALE_UNITS")
        testo = open(os.path.join(QUI, da + ".fbx.meta"), encoding="utf-8").read()
        guid = "%032x" % random.Random("banda/" + nuovo).getrandbits(128)
        with open(out + ".meta", "w", encoding="utf-8", newline="\n") as f:
            f.write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))
        apri(nuovo)
        dopo = misure()
        diverse = [n for n in prima[0] if max(abs(a - b) for a, b in zip(prima[0][n], dopo[0].get(n, [9] * 16))) > 0.002]
        if diverse or prima[1] != dopo[1] or prima[2] != dopo[2] or len(prima[0]) != len(dopo[0]):
            raise SystemExit(f"{nuovo}: cambiato qualcosa oltre all'attrezzatura: ossa {diverse[:4]}, corpi {prima[1]} -> {dopo[1]}, {prima[2]} -> {dopo[2]}")
        print("ok", nuovo, "da", da, len(dopo[0]), "ossa,", dopo[1], os.path.getsize(out) // 1024, "KB")


main()
