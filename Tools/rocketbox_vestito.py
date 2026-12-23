# Vestito nuovo per un personaggio Rocketbox: la testa (viso, capelli) di uno sul corpo vestito di un altro.
# Le teste Rocketbox si attaccano al collo con la stessa cucitura (20 spigoli), quindi basta spostare la testa,
# saldare i vertici della cucitura e ricolorare la pelle del corpo (mani, braccia, collo) come quella del viso.
# Uso: blender -b --python Tools/rocketbox_vestito.py -- <testa.fbx> <corpo.fbx> <out.blend> [--tieni-cappello]
#      --tieni-cappello: il berretto della divisa (che Rocketbox mette nella mesh della testa) resta sulla testa nuova
#      (le texture stanno in <cartella dell'fbx>/../Textures, come nel repository Rocketbox)
# Poi: blender -b <out.blend> --python Tools/rig_ual.py -- <UAL.glb> <out.fbx> [animazioni]
import bpy, bmesh, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index("--") + 1:]
testa_fbx, corpo_fbx, out = a[:3]
tieni_cappello = "--tieni-cappello" in a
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
    return "head" in n or "opacity" in n or "glasses" in n   # viso, ciocche trasparenti, occhiali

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
def cappello(o):
    """Facce del berretto nella mesh della testa: nella texture stanno sotto il viso (v < 0.47) e sono stoffa scura,
    mentre occhi, denti e collo sono colorati."""
    img = next(n.image for mat in o.data.materials if "head" in mat.name for n in mat.node_tree.nodes
               if n.type == 'TEX_IMAGE' and "color" in n.image.filepath.lower())
    w, h = img.size; px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.active; via = set()
    for f in bm.faces:
        if not e_testa(o, f) or "opacity" in o.data.materials[f.material_index].name.lower(): continue
        u = sum(l[uv].uv.x for l in f.loops) / len(f.loops) % 1; v = sum(l[uv].uv.y for l in f.loops) / len(f.loops) % 1
        c = px[int(v * (h - 1)), int(u * (w - 1)), :3]
        if v < 0.47 and (c.max() < 0.3 or c.max() - c.min() > 0.25 and c[0] > c[1] * 2):   # stoffa scura o la fascia rossa
            via.add(f.index)
    # il berretto è fatto di pezzi staccati dalla testa: si tiene il pezzo intero se è quasi tutto berretto,
    # così la fiamma d'argento e i bordi più chiari non lasciano buchi
    tieni, visti = set(), set()
    for f in bm.faces:
        if f.index in visti or not e_testa(o, f): continue
        pezzo, coda = {f.index}, [f]
        while coda:
            g = coda.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in pezzo and e_testa(o, h):
                        pezzo.add(h.index); coda.append(h)
        visti |= pezzo
        if len(pezzo & via) > 0.6 * len(pezzo): tieni |= pezzo
    bm.free()
    return tieni

def via_facce(o, tieni_testa, salva=()):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if e_testa(o, f) != tieni_testa and f.index not in salva], context='FACES')
    bm.to_mesh(o.data); bm.free()
berretto = cappello(C) if tieni_cappello else set()
print("facce del berretto tenute:", len(berretto))


def cranio(o, facce, z0, z1):
    """Ingombro del cranio (senza ciocche "opacity") fra due altezze: centro x/y, larghezza, profondità."""
    mw = o.matrix_world
    pts = [mw @ o.data.vertices[i].co for f in facce for i in f.vertices]
    pts = [q for q in pts if z0 < q.z < z1]
    xs = [q.x for q in pts]; ys = [q.y for q in pts]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)


def cima(o, facce):
    mw = o.matrix_world
    return max((mw @ o.data.vertices[i].co).z for f in facce for i in f.vertices)


if berretto:   # la testa originale della divisa, quella su cui il berretto calza giusto
    zfascia = min((C.matrix_world @ C.data.vertices[i].co).z for f in C.data.polygons if f.index in berretto for i in f.vertices)
    fv = [f for f in C.data.polygons if f.index not in berretto and e_testa(C, f)
          and "opacity" not in C.data.materials[f.material_index].name.lower()]
    cranio_vecchio = cranio(C, fv, zfascia, zfascia + 0.07)
    cima_vecchia = cima(C, fv)
via_facce(T, True); via_facce(C, False, berretto)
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

# 2b) col berretto della divisa: il berretto si sposta e si allarga sulla testa nuova (la testa resta com'è),
#     in proporzione a quanto il cranio nuovo è più largo di quello della divisa all'altezza della fascia
if berretto:
    fn = [f for f in T.data.polygons if "opacity" not in T.data.materials[f.material_index].name.lower()]
    dz = cima(T, fn) - cima_vecchia                     # le teste più alte portano il berretto più su
    nuovo = cranio(T, fn, zfascia + dz, zfascia + dz + 0.07)
    ox, oy, lv, pv = cranio_vecchio; hx, hy, ln, pn = nuovo
    s = max(1.0, ln / lv, pn / pv) * 1.02          # 2% d'aria
    print("berretto: x%.2f, spostato di %.1f cm, alzato di %.1f cm" % (s, 100 * ((hx - ox) ** 2 + (hy - oy) ** 2) ** 0.5, 100 * dz))
    mwc = C.matrix_world; invc = mwc.inverted()
    chiavi = list(C.data.shape_keys.key_blocks) if C.data.shape_keys else []
    for v in C.data.vertices:
        if (mwc @ v.co).z < zfascia - 0.005: continue          # solo il berretto, non il corpo
        for co in [v.co] + [kb.data[v.index].co for kb in chiavi]:
            q = mwc @ co
            q.x = hx + (q.x - ox) * s; q.y = hy + (q.y - oy) * s; q.z = zfascia + dz + (q.z - zfascia) * s
            co[:] = invc @ q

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
