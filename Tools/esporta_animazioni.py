"""
Esporta la libreria di Tools/libreria_animazioni.py in un FBX per Unity (Resources/Salento/Personaggi/animazioni.fbx):
lo scheletro UAL1 col manichino e tutte le clip, girato e chiamato come quello che rig_ual.py mette nei personaggi
("Armature", mezzo giro su Z): le clip si legano alle stesse ossa (Armature/root/DEF-hips/...) di uccio.fbx e della folla.
PersonaAnimator prende da qui le clip che uccio.fbx non ha.

    blender -b --python Tools/esporta_animazioni.py -- <libreria.glb> <animazioni.fbx>
"""
import math
import sys

import bpy
from mathutils import Matrix

lib, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=lib)
sc = bpy.context.scene
U = next(o for o in sc.objects if o.type == "ARMATURE")
mesh = [o for o in sc.objects if o.type == "MESH"]
U.name = "Armature"
if U.animation_data:
    for tr in list(U.animation_data.nla_tracks):
        U.animation_data.nla_tracks.remove(tr)
    U.animation_data.action = None
for pb in U.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)

# come rig_ual.py: mezzo giro su Z di ossa e mesh, in Unity guarda verso +Z
R = Matrix.Rotation(math.pi, 4, "Z")
bpy.context.view_layer.objects.active = U
bpy.ops.object.mode_set(mode="EDIT")
for eb in U.data.edit_bones:
    eb.use_connect = False
for eb in U.data.edit_bones:
    eb.transform(U.matrix_world.inverted() @ R @ U.matrix_world, roll=True)
bpy.ops.object.mode_set(mode="OBJECT")
for o in mesh:
    o.data.transform(o.matrix_world.inverted() @ R @ o.matrix_world)

if not U.animation_data:
    U.animation_data_create()
scelte = sorted(a.name for a in bpy.data.actions if not a.name.startswith("A_TPose"))
for n in scelte:
    a = bpy.data.actions[n]
    a.use_fake_user = True
    tr = U.animation_data.nla_tracks.new()
    tr.name = n
    tr.strips.new(n, int(a.frame_range[0]), a)
bpy.ops.object.select_all(action="DESELECT")
U.select_set(True)
for o in mesh:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, add_leaf_bones=False, bake_anim=True,
                         bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False,
                         bake_anim_force_startend_keying=True, path_mode="RELATIVE", embed_textures=False,
                         armature_nodetype="NULL", apply_scale_options="FBX_SCALE_UNITS")
print("ESPORTATE", len(scelte), "clip in", out)
