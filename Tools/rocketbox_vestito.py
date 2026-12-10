# Vestito nuovo per un personaggio Rocketbox: la testa (viso, capelli) di uno sul corpo vestito di un altro.
# Le teste Rocketbox si attaccano al collo con la stessa cucitura (20 spigoli), quindi basta spostare la testa,
# saldare i vertici della cucitura e ricolorare la pelle del corpo (mani, braccia, collo) come quella del viso.
# Uso: blender -b --python Tools/rocketbox_vestito.py -- <testa.fbx> <corpo.fbx> <out.blend>
#      (le texture stanno in <cartella dell'fbx>/../Textures, come nel repository Rocketbox)
# Poi: blender -b <out.blend> --python Tools/rig_ual.py -- <UAL.glb> <out.fbx> [animazioni]
import bpy, bmesh, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index("--") + 1:]
testa_fbx, corpo_fbx, out = a[:3]
bpy.ops.wm.read_factory_settings(use_empty=True)

def importa(f):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    nuovi = set(bpy.data.objects) - prima
    tex = os.path.join(os.path.dirname(f), "..", "Textures")
    m = next(o for o in nuovi if o.type == 'MESH')
    for mat in m.data.materials:  # i percorsi nell'FBX puntano a una cartella interna di Microsoft
        for n in mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                n.image.filepath = os.path.abspath(os.path.join(tex, os.path.basename(n.image.filepath.replace("\\", "/"))))
                n.image.reload()
    return m, nuovi

def e_testa(o, f):
    n = o.data.materials[f.material_index].name.lower()
    return "head" in n or "opacity" in n

def cucitura(o):
    """Vertici sul confine testa/corpo (coordinate del mondo) e colore medio della pelle del collo nella texture della testa."""
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.active
    vs = {v for e in bm.edges if len({e_testa(o, f) for f in e.link_faces}) == 2 for v in e.verts}
    # pelle: i pixel della texture della testa sotto le facce della testa vicine alla cucitura (il collo)
    zc = np.mean([(o.matrix_world @ v.co).z for v in vs])
    uvs = [l[uv].uv.copy() for f in bm.faces if e_testa(o, f) for l in f.loops
           if abs((o.matrix_world @ l.vert.co).z - zc) < 0.06]
    pos = [o.matrix_world @ v.co for v in vs]; bm.free()
    img = next(n.image for mat in o.data.materials if "head" in mat.name for n in mat.node_tree.nodes
               if n.type == 'TEX_IMAGE' and "color" in n.image.filepath.lower())
    w, h = img.size; px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)
    pelle = np.median([px[int(u.y % 1 * (h - 1)), int(u.x % 1 * (w - 1)), :3] for u in uvs], 0)
    return pos, pelle

T, oggetti_t = importa(testa_fbx)
C, _ = importa(corpo_fbx)
pos_t, pelle_t = cucitura(T)
pos_c, pelle_c = cucitura(C)
print("pelle testa", pelle_t.round(3), "pelle corpo", pelle_c.round(3))

# 1) testa nuova al posto giusto: centro della cucitura su centro della cucitura
d = sum(pos_c, Vector()) / len(pos_c) - sum(pos_t, Vector()) / len(pos_t)
def via_facce(o, tieni_testa):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if e_testa(o, f) != tieni_testa], context='FACES')
    bm.to_mesh(o.data); bm.free()
via_facce(T, True); via_facce(C, False)
mw = T.matrix_world.copy(); T.parent = None; T.matrix_world = mw
T.data.transform(T.matrix_world.inverted() @ Matrix.Translation(d) @ T.matrix_world, shape_keys=True)

# 2) saldatura: ogni vertice del bordo della testa va sul vertice piu' vicino del bordo del corpo
kd = KDTree(len(pos_c))
for i, p in enumerate(pos_c): kd.insert(p, i)
kd.balance()
inv = T.matrix_world.inverted(); mosse = 0
for v in T.data.vertices:
    p = T.matrix_world @ v.co
    q, _, dist = kd.find(p)
    if dist < 0.02:
        v.co = inv @ q; mosse += 1
        if T.data.shape_keys:   # testa *_facial: le forme del viso hanno coordinate assolute, la cucitura va spostata anche lì
            for kb in T.data.shape_keys.key_blocks: kb.data[v.index].co = inv @ q
print("vertici della cucitura saldati:", mosse)

# 3) pelle del corpo come quella del viso: i pixel vicini al colore della pelle originale cambiano tinta
img = next(n.image for mat in C.data.materials if "body" in mat.name for n in mat.node_tree.nodes
           if n.type == 'TEX_IMAGE' and "color" in n.image.filepath.lower())
w, h = img.size; px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)
rgb = px[..., :3]; lum = rgb.mean(2, keepdims=True) + 1e-4; lp = pelle_c.mean()
# stessa tinta (colore diviso luminosita') e luminosita' non troppo lontana
simile = (np.abs(rgb / lum - pelle_c / lp).sum(2) < 0.35) & (np.abs(lum[..., 0] - lp) < 0.25)
peso = simile.astype(np.float32)
for _ in range(2): peso = np.maximum(peso, 0.5 * (np.roll(peso, 1, 0) + np.roll(peso, -1, 1)))  # bordi morbidi
rgb[:] = rgb * (1 - peso[..., None]) + np.clip(rgb * (pelle_t / np.maximum(pelle_c, 1e-3)), 0, 1) * peso[..., None]
img.pixels = px.ravel(); img.pack()
print("pixel di pelle ricolorati:", int(simile.sum()))

# 4) una mesh sola sullo scheletro del corpo (le ossa hanno gli stessi nomi Biped)
da_togliere = [o.name for o in oggetti_t if o != T]  # armatura e vuoti della testa
if T.data.shape_keys:   # join tiene le forme degli altri solo se l'oggetto attivo ne ha con lo stesso nome
    C.shape_key_add(name="Basis", from_mix=False)
    for kb in T.data.shape_keys.key_blocks[1:]: C.shape_key_add(name=kb.name, from_mix=False)
bpy.ops.object.select_all(action='DESELECT'); T.select_set(True); C.select_set(True)
bpy.context.view_layer.objects.active = C; bpy.ops.object.join()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.0005); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.material_slot_remove_unused()  # via la testa del corpo e il corpo della testa (texture inutili)
for n in da_togliere:
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
print("triangoli", sum(len(p.vertices) - 2 for p in C.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
print("salvato", out)
