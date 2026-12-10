# Mette un personaggio sullo scheletro e le animazioni CC0 della Universal Animation Library di Quaternius.
# Personaggi: MPFB (Tools/persona_mpfb.py, rig "game_engine") oppure Microsoft Rocketbox (MIT, scheletro Biped
# "Bip01 ...": aprire prima l'FBX in Blender e salvarlo in .blend).
# Uso: blender -b <personaggio.blend> --python Tools/rig_ual.py -- <AnimationLibrary_Godot_Standard.glb> <out.fbx|.blend> [Anim1,Anim2,...] [--solo-mesh] [--tex-size 512]
#   --solo-mesh     esporta solo mesh + armatura UAL senza duplicare le clip nell'FBX (~500 KB invece di ~11 MB!)
#   --tex-size N    lato massimo texture pelle/vestiti (default: 1024 pelle, 512 vestiti)
# 1) il corpo MPFB (in A-pose) viene messo nella T-pose di Quaternius e la posa diventa la forma di riposo;
# 2) lo scheletro Quaternius si sposta sulle articolazioni del personaggio (stesso orientamento delle ossa,
#    cosi' le animazioni valgono senza ritoccarle); 3) i pesi di MPFB passano alle ossa omonime di Quaternius.
import bpy, sys, os
from mathutils import Matrix

raw_args = sys.argv[sys.argv.index("--") + 1:]
solo_mesh = "--solo-mesh" in raw_args
# --viso: tiene le forme del viso di Rocketbox *_facial.fbx (bocca per le sillabe ed espressioni), le altre vanno via
viso = "--viso" in raw_args
VISO = ["AA_VI_%02d" % i for i in range(15)] + ["AK_%02d" % i for i in
        (1, 2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 30, 31, 44, 45, 50, 51)]
tex_override = None
pos_args = []
i = 0
while i < len(raw_args):
    if raw_args[i] in ("--solo-mesh", "--viso"):
        i += 1
    elif raw_args[i] == "--tex-size" and i + 1 < len(raw_args):
        tex_override = int(raw_args[i + 1])
        i += 2
    else:
        pos_args.append(raw_args[i])
        i += 1

ual, out = pos_args[0], pos_args[1]
anims = pos_args[2].split(",") if len(pos_args) > 2 else []

MAPPA = {"Root": "root", "pelvis": "DEF-hips", "spine_01": "DEF-spine.001", "spine_02": "DEF-spine.002",
         "spine_03": "DEF-spine.003", "neck_01": "DEF-neck", "head": "DEF-head"}
for s, S in (("l", "L"), ("r", "R")):
    for m, u in (("clavicle", "shoulder"), ("upperarm", "upper_arm"), ("lowerarm", "forearm"), ("hand", "hand"),
                 ("thigh", "thigh"), ("calf", "shin"), ("foot", "foot"), ("ball", "toe")):
        MAPPA[f"{m}_{s}"] = f"DEF-{u}.{S}"
    for f in ("index", "middle", "pinky", "ring"):
        for i in (1, 2, 3): MAPPA[f"{f}_0{i}_{s}"] = f"DEF-f_{f}.0{i}.{S}"
    for i in (1, 2, 3): MAPPA[f"thumb_0{i}_{s}"] = f"DEF-thumb.0{i}.{S}"
# osso -> articolazione verso cui punta (per raddrizzarlo come in Quaternius)
PUNTA = {"spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "neck_01", "neck_01": "head"}
for s in "lr":
    for x, y in (("clavicle", "upperarm"), ("upperarm", "lowerarm"), ("lowerarm", "hand"), ("hand", "middle_01"),
                 ("thigh", "calf"), ("calf", "foot"), ("foot", "ball")):
        PUNTA[f"{x}_{s}"] = f"{y}_{s}"
    for f in ("index", "middle", "pinky", "ring", "thumb"):
        PUNTA[f"{f}_01_{s}"] = f"{f}_02_{s}"; PUNTA[f"{f}_02_{s}"] = f"{f}_03_{s}"

sc = bpy.context.scene
K = next(o for o in sc.objects if o.type == 'ARMATURE')
if "Bip01 Pelvis" in K.data.bones:  # Rocketbox (Biped di 3ds Max)
    B = "Bip01 "
    MAPPA = {B + "Pelvis": "DEF-hips", B + "Spine": "DEF-spine.001", B + "Spine1": "DEF-spine.002",
             B + "Spine2": "DEF-spine.003", B + "Neck": "DEF-neck", B + "Head": "DEF-head"}
    PUNTA = {B + "Spine": B + "Spine1", B + "Spine1": B + "Spine2", B + "Spine2": B + "Neck", B + "Neck": B + "Head"}
    for S in "LR":
        b = f"{B}{S} "
        for m, u in (("Clavicle", "shoulder"), ("UpperArm", "upper_arm"), ("Forearm", "forearm"), ("Hand", "hand"),
                     ("Thigh", "thigh"), ("Calf", "shin"), ("Foot", "foot"), ("Toe0", "toe")):
            MAPPA[b + m] = f"DEF-{u}.{S}"
        for x, y in (("Clavicle", "UpperArm"), ("UpperArm", "Forearm"), ("Forearm", "Hand"), ("Hand", "Finger2"),
                     ("Thigh", "Calf"), ("Calf", "Foot"), ("Foot", "Toe0")):
            PUNTA[b + x] = b + y
        for k, f in enumerate(("thumb", "index", "middle", "ring", "pinky")):
            for i, suf in enumerate(("", "1", "2")):
                MAPPA[f"{b}Finger{k}{suf}"] = f"DEF-thumb.0{i+1}.{S}" if f == "thumb" else f"DEF-f_{f}.0{i+1}.{S}"
            PUNTA[f"{b}Finger{k}"] = f"{b}Finger{k}1"; PUNTA[f"{b}Finger{k}1"] = f"{b}Finger{k}2"
if any(o.name.endswith(("male1591", "female1605", "male_generic", "female_generic", "proxy741")) for o in sc.objects):
    bpy.data.objects.remove(bpy.data.objects["Human"])  # c'e' il proxy: la mesh base (pesante) non serve
mesh = [o for o in sc.objects if o.type == 'MESH']

if ual.lower().endswith(".fbx"):
    bpy.ops.import_scene.fbx(filepath=ual)
else:
    bpy.ops.import_scene.gltf(filepath=ual)
U = next(o for o in sc.objects if o.type == 'ARMATURE' and o != K)
for o in list(sc.objects):
    if o.type == 'MESH' and o not in mesh: bpy.data.objects.remove(o)
if U.animation_data:
    U.animation_data.action = None
for _pb in U.pose.bones:
    _pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
# Se lo scheletro UAL arriva da un FBX gia' esportato verso +Y (es. uccio.fbx), DEF-hand.L sta su X < 0:
# riportiamolo in posa canonica (-Y) prima del retargeting, cosi' la rotazione finale di 180° lo porta su +Z.
if "DEF-hand.L" in U.data.bones and (U.matrix_world @ U.data.bones["DEF-hand.L"].head_local).x < 0:
    import math as _m
    _R = Matrix.Rotation(_m.pi, 4, 'Z')
    bpy.context.view_layer.objects.active = U
    bpy.ops.object.mode_set(mode='EDIT')
    for _eb in U.data.edit_bones:
        _eb.use_connect = False
    for _eb in U.data.edit_bones:
        _eb.transform(U.matrix_world.inverted() @ _R @ U.matrix_world, roll=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    for _pb in U.pose.bones:
        _pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
rest = {b.name: U.matrix_world @ b.head_local for b in U.data.bones}

# 1) A-pose -> T-pose di Quaternius
def testa(n): return K.matrix_world @ K.pose.bones[n].head
for b in K.data.bones:  # ordine dal bacino verso le estremita'
    if b.name not in PUNTA: continue
    pb = K.pose.bones[b.name]; c = PUNTA[b.name]
    rot = (testa(c) - testa(b.name)).rotation_difference(rest[MAPPA[c]] - rest[MAPPA[b.name]]).to_matrix().to_4x4()
    h = testa(b.name)  # rotazione in coordinate del mondo (lo scheletro Rocketbox ha scala 0.01)
    pb.matrix = K.matrix_world.inverted() @ Matrix.Translation(h) @ rot @ Matrix.Translation(-h) @ K.matrix_world @ pb.matrix
    bpy.context.view_layer.update()
import numpy as np
def liscia_pesi(o, volte=4):
    """Pesi mediati con i vicini lungo gli spigoli (meta e meta), somma per vertice invariata."""
    nv, ng = len(o.data.vertices), len(o.vertex_groups)
    W = np.zeros((nv, ng), np.float32)
    for v in o.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    e = np.array([ed.vertices[:] for ed in o.data.edges]); somma = W.sum(1, keepdims=True)
    for _ in range(volte):
        acc = np.zeros_like(W); cnt = np.zeros((nv, 1), np.float32)
        np.add.at(acc, e[:, 0], W[e[:, 1]]); np.add.at(acc, e[:, 1], W[e[:, 0]])
        np.add.at(cnt, e[:, 0], 1); np.add.at(cnt, e[:, 1], 1)
        W = 0.5 * W + 0.5 * np.where(cnt > 0, acc / np.maximum(cnt, 1), W)
    W *= somma / np.maximum(W.sum(1, keepdims=True), 1e-6)
    for gi, vg in enumerate(o.vertex_groups):
        col = W[:, gi]; vg.remove(list(range(nv)))
        for i in np.nonzero(col > 0.002)[0]: vg.add([int(i)], float(col[i]), "REPLACE")

def applica_con_forme(o):
    """convert non va con le forme: applica la posa (braccia in T) alla base e a ogni forma, una alla volta,
    se no la mesh resta a braccia giù e in gioco le mani vengono tirate via (le "ali")."""
    kb = o.data.shape_keys.key_blocks
    for k in kb: k.value = 0.0

    def coordinate():
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        e = o.evaluated_get(dg); me = e.to_mesh()
        c = [v.co.copy() for v in me.vertices]; e.to_mesh_clear(); return c

    base = coordinate()
    forme = {}
    for k in kb[1:]:
        k.value = 1.0; forme[k.name] = coordinate(); k.value = 0.0
    for m in list(o.modifiers): o.modifiers.remove(m)
    for i, c in enumerate(base): o.data.vertices[i].co = c; kb[0].data[i].co = c
    for k in kb[1:]:
        for i, c in enumerate(forme[k.name]): k.data[i].co = c
    print("posa applicata con", len(kb) - 1, "forme")


PROXY = ("male1591", "female1605", "male_generic", "female_generic", "proxy741", "Human")
corpo = next((o for o in mesh if o.name.endswith(PROXY)), max(mesh, key=lambda o: len(o.data.polygons)))
for o in mesh:
    bpy.context.view_layer.objects.active = o
    if o.data.shape_keys and viso:
        for kb in list(o.data.shape_keys.key_blocks)[1:]:
            if not any(kb.name.startswith(v) for v in VISO): o.shape_key_remove(kb)

        print("forme del viso tenute:", len(o.data.shape_keys.key_blocks) - 1)
    elif o.data.shape_keys: bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    if o != corpo and o.vertex_groups:
        # vestiti: pesi smussati, se no il maglione fa le spalline quando il braccio sale in T-pose
        liscia_pesi(o)
    for m in list(o.modifiers):
        if m.type != 'ARMATURE': o.modifiers.remove(m)
    # Decimate per i capi troppo pesanti (stivali 15k). Niente Corrective Smooth: fa rientrare i vestiti nel corpo
    if o != corpo and len(o.data.polygons) > 3000: o.modifiers.new("dec", "DECIMATE").ratio = 3000 / len(o.data.polygons)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    if not o.data.shape_keys: bpy.ops.object.convert(target='MESH')  # applica tutto, i gruppi di vertici restano
    else: applica_con_forme(o)

# pelle sotto i vestiti: via le facce del corpo coperte (un raggio lungo la normale tocca un capo entro 4 cm)
import bmesh
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
capi = [BVHTree.FromObject(o, dg) for o in mesh if o != corpo and not any(k in o.name for k in ("low-poly", "eyebrow", "eyelash", "high-poly"))]
if capi:  # solo MPFB: Rocketbox ha corpo e vestiti in una mesh
    bm = bmesh.new(); bm.from_mesh(corpo.data); mw = corpo.matrix_world; r3 = mw.to_3x3()
    coperto = {v.index for v in bm.verts
               if any(t.ray_cast(mw @ v.co - (r3 @ v.normal).normalized() * 0.005, (r3 @ v.normal).normalized(), 0.045)[0] for t in capi)}
    via = [f for f in bm.faces if all(v.index in coperto for v in f.verts)]
    bmesh.ops.delete(bm, geom=via, context='FACES'); bm.to_mesh(corpo.data); bm.free()
    print("pelle coperta tolta:", len(via), "facce")
pos = {MAPPA[b.name]: testa(b.name) for b in K.data.bones if b.name in MAPPA}

# 2) scheletro Quaternius sulle articolazioni
s = (pos["DEF-neck"].z - pos["DEF-hips"].z) / (rest["DEF-neck"].z - rest["DEF-hips"].z)
pos["root"] = pos["DEF-hips"].copy(); pos["root"].z = 0.0  # a terra sotto il bacino
bpy.context.view_layer.objects.active = U
bpy.ops.object.mode_set(mode='EDIT')
inv = U.matrix_world.inverted()
for eb in U.data.edit_bones: eb.use_connect = False
for eb in U.data.edit_bones:
    v, roll = eb.tail - eb.head, eb.roll
    eb.head = inv @ pos.get(eb.name, rest[eb.name] * s); eb.tail = eb.head + v * s; eb.roll = roll
bpy.ops.object.mode_set(mode='OBJECT')

# 3) pesi MPFB -> ossa Quaternius, una mesh sola sullo scheletro nuovo
for o in mesh:
    # ossa senza corrispondente (viso, occhi, mascella di Rocketbox): i pesi passano al primo antenato mappato
    for g in list(o.vertex_groups):
        b = K.data.bones.get(g.name)
        while b and b.name not in MAPPA: b = b.parent
        if g.name in MAPPA or b is None: continue
        dest = o.vertex_groups.get(b.name) or o.vertex_groups.new(name=b.name)
        for v in o.data.vertices:
            for ge in v.groups:
                if ge.group == g.index: dest.add([v.index], ge.weight, 'ADD')
        o.vertex_groups.remove(g)
    for g in o.vertex_groups:
        if g.name in MAPPA: g.name = MAPPA[g.name]
    mw = o.matrix_world.copy(); o.parent = U; o.matrix_world = mw
    o.modifiers.new("Armature", 'ARMATURE').object = U
bpy.ops.object.select_all(action='DESELECT')
for o in mesh: o.select_set(True)
bpy.context.view_layer.objects.active = corpo
bpy.ops.object.join()
bpy.data.objects.remove(K)
corpo.name = os.path.splitext(os.path.basename(out))[0]; U.name = "Armature"

# animazioni: tracce NLA per l'export (saltate se --solo-mesh, cosi' l'FBX pesa ~500 KB e usa le clip condivise)
if solo_mesh:
    if U.animation_data:
        for tr in list(U.animation_data.nla_tracks):
            U.animation_data.nla_tracks.remove(tr)
        U.animation_data.action = None
    for _pb in U.pose.bones:
        _pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    scelte = []
else:
    if not U.animation_data:
        U.animation_data_create()
    for act in bpy.data.actions: act.use_fake_user = True
    scelte = anims or sorted(x.name for x in bpy.data.actions if x.name != "A_TPose")
    for an in scelte:
        act = bpy.data.actions[an]
        tr = U.animation_data.nla_tracks.new(); tr.name = an; tr.strips.new(an, int(act.frame_range[0]), act)  # in FBX diventa "an.001": lo toglie PersonaAnimator
print("triangoli", sum(len(p.vertices) - 2 for p in corpo.data.polygons), "animazioni", len(scelte), "(solo-mesh)" if solo_mesh else "")

# l'FBX porta solo una texture attaccata direttamente al Base Color: salta i nodi di MakeSkin
for mat in corpo.data.materials:
    if not (mat and mat.node_tree): continue
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None); coda = [bsdf.inputs["Base Color"]] if bsdf else []
    while coda:
        l = coda.pop(0).links
        if l and l[0].from_node.type == "TEX_IMAGE" and not any(k in l[0].from_node.image.name.lower() for k in ("_ao", "norm", "bump")):  # la diffusa, non l'occlusione
            mat.node_tree.links.new(l[0].from_node.outputs[0], bsdf.inputs["Base Color"]); break
        if l: coda += list(l[0].from_node.inputs)

# texture leggere per Unity: 512 px i vestiti, 1024 la pelle (o --tex-size per la folla)
def nome_file(im):
    """Nome dal file d'origine (m027_head_color) se c'e', se no dal datablock (\"Map #0\" non dice niente)."""
    f = os.path.splitext(os.path.basename(im.filepath_raw.replace("\\", "/")))[0]
    return f if f and not f.startswith("//") else im.name

for im in bpy.data.images:
    if im.size[0] == 0: continue
    default_lato = 1024 if any(k in nome_file(im).lower() for k in ("skin", "male_diffuse", "body", "head")) else 512
    lato = min(default_lato, tex_override) if tex_override else default_lato
    if max(im.size) > lato: im.scale(lato, lato); im.pack()

if out.endswith(".blend"):
    bpy.ops.wm.save_as_mainfile(filepath=out)
else:
    # mezzo giro su Z di ossa e mesh insieme: in Unity guarda verso +Z. Le pose sono relative alle ossa
    # e restano valide; cambiare axis_forward non serve, Unity (bakeAxisConversion) legge gli assi dal file
    import math
    R = Matrix.Rotation(math.pi, 4, 'Z')
    bpy.context.view_layer.objects.active = U; bpy.ops.object.mode_set(mode='EDIT')
    for eb in U.data.edit_bones: eb.transform(U.matrix_world.inverted() @ R @ U.matrix_world, roll=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    corpo.data.transform(corpo.matrix_world.inverted() @ R @ corpo.matrix_world, shape_keys=True)
    # texture in PNG accanto all'FBX (<nome>_tex/): Unity non estrae quelle incorporate e lascia i materiali bianchi
    import re
    cartella = os.path.abspath(os.path.splitext(out)[0] + "_tex"); os.makedirs(cartella, exist_ok=True)
    for im in {n.image for m in corpo.data.materials if m and m.node_tree for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
        nome = re.sub(r"[^A-Za-z0-9_.-]", "_", re.sub(r"\.png(\.\d+)?$", "", nome_file(im), flags=re.I)) + ".png"
        f = os.path.join(cartella, nome); im.file_format = "PNG"; im.save(filepath=f); im.filepath_raw = f
    bpy.ops.object.select_all(action='DESELECT'); U.select_set(True); corpo.select_set(True)
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, add_leaf_bones=False, bake_anim=not solo_mesh,
                             bake_anim_use_nla_strips=not solo_mesh, bake_anim_use_all_actions=False,
                             bake_anim_force_startend_keying=not solo_mesh, path_mode='RELATIVE', embed_textures=False,
                             armature_nodetype='NULL', apply_scale_options='FBX_SCALE_UNITS')
print("salvato", out)
