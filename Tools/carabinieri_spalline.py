# Divisa dei carabinieri sul poliziotto Rocketbox: toglie la radio dalla spalla e sposta le controspalline.
# Le controspalline del poliziotto Rocketbox stanno troppo indietro e sporgono sopra il braccio: sulla divisa dei
# carabinieri vanno in cima alla spalla, dal colletto alla cucitura della manica. Sposta quei pezzi (riconosciuti dalle
# loro UV nella texture m172_body: x 600-735 e 1350-1485, y 1010-1068 su 2048) e li adagia sulla spalla.
# Uso (lo lancia genera_folla_rocketbox.py per le ricette con "spalline": true): blender -b <file.blend> --python Tools/carabinieri_spalline.py
import bpy
import numpy as np
from mathutils import Vector

SPOSTA = np.array([0.035, -0.02])        # verso il collo (in |x|) e in avanti (y), in metri su un uomo di 1.80

for o in [x for x in bpy.data.objects if x.type == 'MESH']:
    me = o.data
    corpo = {i for i, m in enumerate(me.materials) if m and "body" in m.name.lower()}
    if not corpo or not me.uv_layers: continue
    uv = me.uv_layers.active.data
    pezzo = set()
    for f in me.polygons:
        if f.material_index not in corpo: continue
        u = np.mean([uv[l].uv[0] for l in f.loop_indices]) * 2048
        v = (1 - np.mean([uv[l].uv[1] for l in f.loop_indices])) * 2048
        if (600 < u < 735 or 1350 < u < 1485) and 1010 < v < 1068: pezzo.update(f.vertices)
    if not pezzo: continue
    mw = o.matrix_world; inv = mw.inverted()
    P = np.array([mw @ v.co for v in me.vertices])
    k = P[:, 2].max() / 1.8 if P[:, 2].max() > 0 else 1.0
    # la superficie della giacca sulle spalle (senza i pezzi da spostare): si cerca col raggio dall'alto
    from mathutils.bvhtree import BVHTree
    facce = [list(f.vertices) for f in me.polygons if f.material_index in corpo and not (set(f.vertices) & pezzo)]
    giacca = BVHTree.FromPolygons([Vector(q) for q in P], facce)

    def sopra(x, y):
        hit = giacca.ray_cast(Vector((x, y, 1.65 * k)), Vector((0, 0, -1)), 0.4 * k)
        return hit[0].z if hit[0] is not None else None

    chiavi = list(me.shape_keys.key_blocks) if me.shape_keys else []
    spostati = 0
    for i in pezzo:
        p = P[i]
        lato = 1 if p[0] > 0 else -1
        nx, ny = p[0] - lato * SPOSTA[0] * k, p[1] + SPOSTA[1] * k
        z1 = sopra(nx, ny)                       # adagiata sulla giacca, 7 mm sopra la stoffa
        dz = (z1 + 0.007 * k - p[2]) if z1 is not None else 0.0
        d = Vector((nx - p[0], ny - p[1], dz))
        for co in [me.vertices[i].co] + [kb.data[i].co for kb in chiavi]:
            co[:] = inv @ (mw @ co + d)
        spostati += 1
    print(o.name, "controspalline spostate:", spostati)
# via la radio del poliziotto con il suo filo (materiale "equpiment" sopra la cintura, z > 1.03 m)
import bmesh
for o in [x for x in bpy.data.objects if x.type == 'MESH']:
    me = o.data
    equ = {i for i, m in enumerate(me.materials) if m and "equ" in m.name.lower()}
    if not equ: continue
    mw = o.matrix_world
    k = max((mw @ v.co).z for v in me.vertices) / 1.8
    bm = bmesh.new(); bm.from_mesh(me)
    via = [f for f in bm.faces if f.material_index in equ and (mw @ f.calc_center_median()).z > 1.03 * k]
    bmesh.ops.delete(bm, geom=via, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()
    print(o.name, "radio tolta:", len(via), "facce")
bpy.ops.wm.save_mainfile()
