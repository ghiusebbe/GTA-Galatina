"""
Pezzi comuni per monumenti con statue di bronzo o di pietra (monumenti ai caduti, statue su piedistallo, busti). Li usa galatina_caduti.py,
che è l'esempio completo; il metodo è nella skill salento-monumenti-statue.

    import statue
    from statue import catena, dipingi, elmetto, gira, ingombro, patina, testa, tronco

Coordinate come in kit.P: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda. Le figure si fanno con scultura.scolpisci().
"""
import math
import os

import bmesh
import bpy
import numpy as np

import kit
import scultura

RES = os.path.join(kit.HERE, "..", "Assets", "Salento", "Resources", "Salento")


def catena(punti, r0, r1=None):
    """rotolo che passa per una fila di punti, da r0 a r1."""
    r1, k = r0 if r1 is None else r1, len(punti) - 1
    return [("c", a, b, r0 + (r1 - r0) * i / k, r0 + (r1 - r0) * (i + 1) / k) for i, (a, b) in enumerate(zip(punti, punti[1:]))]


def gira(pezzo, giro=0.0, giu=0.0, piega=0.0):
    """ruota un pezzo (vertici x, z, d attorno all'origine): prima inclina di lato, poi china, poi volta a destra. Gradi."""
    v, f = pezzo
    out = []
    g, c, p = (math.radians(a) for a in (giro, giu, piega))
    for x, z, d in v:
        x, z = x * math.cos(p) + z * math.sin(p), -x * math.sin(p) + z * math.cos(p)
        z, d = z * math.cos(c) - d * math.sin(c), z * math.sin(c) + d * math.cos(c)
        x, d = x * math.cos(g) + d * math.sin(g), -x * math.sin(g) + d * math.cos(g)
        out.append((x, z, d))
    return out, f


def testa(file, alto, giro, giu, piega=0.0, tris=1500):
    """viso generico dei passanti (Microsoft Rocketbox, licenza MIT) senza capelli, alto `alto` metri dal mento alla cima, col centro nell'origine.
    giro > 0 = guarda verso la destra di chi osserva, giu > 0 = china."""
    prima = {k: set(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials", "images", "armatures", "actions")}
    bpy.ops.import_scene.fbx(filepath=os.path.join(RES, "Personaggi", file + ".fbx"))
    nuovi = [o for o in bpy.data.objects if o not in prima["objects"]]
    for o in nuovi:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    bpy.context.view_layer.update()
    ob = next(o for o in nuovi if o.type == "MESH" and any(m and "_head" in m.name for m in o.data.materials))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    k = next(i for i, m in enumerate(ob.data.materials) if m.name.split(".")[0].endswith("_head"))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    isole, visti = [], set()
    for v in bm.verts:
        if v in visti:
            continue
        isola, coda = {v}, [v]
        while coda:
            for e in coda.pop().link_edges:
                for w in e.verts:
                    if w not in isola:
                        isola.add(w)
                        coda.append(w)
        visti |= isola
        isole.append(isola)
    grande = max(isole, key=len)
    cima, avanti = max(v.co.z for v in grande), max(v.co.y for v in grande)
    tieni = set(grande)
    for p in isole:                                                    # gli occhi sono isole piccole nella metà davanti
        if len(p) < 200 and min(v.co.y for v in p) > avanti - 0.09 and min(v.co.z for v in p) > cima - 0.18:
            tieni |= p
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in tieni or v.co.z < cima - 0.275], context="VERTS")
    me = bpy.data.meshes.new("testa")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("testa", me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("alleggerisci", "DECIMATE")
    r.ratio = min(1.0, tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons)))
    bpy.context.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    cx, sc = sum(v.co.x for v in m2.vertices) / len(m2.vertices), alto / 0.225
    pezzo = [(-(v.co.x - cx) * sc, (v.co.z - cima + 0.112) * sc, (v.co.y - avanti + 0.105) * sc) for v in m2.vertices], [list(p.vertices) for p in m2.polygons]
    for k in ("objects", "meshes", "materials", "images", "armatures", "actions"):
        for x in [x for x in getattr(bpy.data, k) if x not in prima[k]]:
            getattr(bpy.data, k).remove(x)
    return gira(pezzo, giro, giu, piega)


def elmetto():
    """elmetto Adrian: calotta ovale, falda, cresta e bordo. Origine al centro della falda, lungo in d."""
    prof = [(0.150, 0.0), (0.147, 0.030), (0.134, 0.066), (0.108, 0.094), (0.070, 0.112), (0.022, 0.122), (0.000, 0.126), (-0.012, 0.142), (-0.024, 0.158), (-0.031, 0.160), (-0.022, 0.140), (-0.004, 0.118)]
    v, f, n = [], [], 28
    for z, r in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((r * 0.86 * math.cos(a), z - (0.010 * abs(math.cos(a)) if r > 0.13 else 0), r * 1.10 * math.sin(a)))
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)] + [list(range(n))]
    c = [(math.cos(t), math.sin(t)) for t in (math.pi * (0.10 + 0.86 * k / 10) for k in range(11))]            # cresta da davanti a dietro
    o = len(v)
    for a, b in c:
        for x, k in ((-0.020, 0.99), (-0.013, 1.09), (0.013, 1.09), (0.020, 0.99)):
            v.append((x, 0.150 * k * b, 0.133 * k * a))
    f += [[o + 4 * i + k, o + 4 * i + k + 1, o + 4 * i + k + 5, o + 4 * i + k + 4] for i in range(10) for k in range(3)] + [[o, o + 1, o + 2, o + 3], [o + 40, o + 41, o + 42, o + 43]]
    return v, f


def tronco(mat, livelli):
    """blocco a pianta quadrata fatto di livelli (z, mezza larghezza, mezza profondità): fusto rastremato, gole, cornici."""
    v = [kit.P(sx * a, z, sd * b) for z, a, b in livelli for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(livelli)
    f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)]
    kit.add(mat, v, f + [[0, 1, 2, 3][::-1], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


def ingombro(x0, x1, z0, z1, d0, d1):
    """scatola che va solo nella mesh delle collisioni, al posto di pezzi con troppi triangoli (roccia, ciotole, statue)."""
    k, C = len(scultura._COLL["v"]), scultura._COLL
    C["v"].extend(kit.P(x, z, d) for z in (z0, z1) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1)))
    C["f"].extend([[k + i for i in f] for f in ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7])])


def dipingi(nome, n, f, file):
    """texture propria, salvata in Modelli/textures/<file>.png: f(u, v) rende i colori; u, v = metri / kit.TILE, quindi macchie e colature cadono al posto giusto."""
    v, u = (np.mgrid[0:n, 0:n] + 0.5) / n
    t = np.clip(f(u, v), 0, 1)
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    im = bpy.data.images.new(nome, n, n)
    im.pixels[:] = np.concatenate([t, np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    im.filepath_raw = os.path.join(kit.HERE, "textures", file + ".png")
    im.file_format = "PNG"
    im.save()
    return im


def patina(ob, mat):
    """bronzo senza giunte: una proiezione sola per tutta la figura, niente spigoli finti fra i triangoli piccoli."""
    me, k = ob.data, ob.data.materials.find(mat)
    uv, minuti = me.uv_layers[0].data, set()
    for p in me.polygons:
        if p.material_index != k:
            continue
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((c.x + 0.7 * c.y) / kit.TILE[mat], c.z / kit.TILE[mat])
        if p.area < 0.003:
            minuti.update(p.edge_keys)
    for e in me.edges:
        if e.key in minuti:
            e.use_edge_sharp = False
