"""
Pezzi comuni per monumenti con statue di bronzo o di pietra (monumenti ai caduti, statue su piedistallo, busti). Li usano galatina_caduti.py
e lecce_caduti.py, che sono gli esempi completi; il metodo è nella skill salento-monumenti-statue.

    import statue
    from statue import Ricalco, catena, dipingi, elmetto, foglia, gira, ingombro, patina, testa, tronco

Coordinate come in kit.P: x dall'asse (destra di chi guarda), z da terra, d verso chi guarda. Le figure si fanno con scultura.scolpisci().
"""
import json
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


def curva(pt, passo=2.2):
    """linea morbida per i punti dati, uno ogni `passo` (misurato sulle prime due coordinate): una piega segue il corpo invece di tagliarci dentro."""
    pt = [np.array(q, float) for q in pt]
    pt = [2 * pt[0] - pt[1]] + pt + [2 * pt[-1] - pt[-2]]
    out = []
    for a, b, c, d in zip(pt, pt[1:], pt[2:], pt[3:]):
        n = max(1, round(math.dist(b[:2], c[:2]) / passo))
        out += [tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in (i / n for i in range(n))]
    return out + [tuple(pt[-2])]


def filo(punti, r0, r1=None, lati=8):
    """come catena(), ma un tubo solo già chiuso: per pieghe lunghe con tanti punti. r0 può essere la lista dei raggi, uno per punto (braccia e gambe)."""
    r1, P = r0 if r1 is None else r1, [np.array(q, float) for q in punti]
    T = [P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)] for i in range(len(P))]
    T = [t / max(1e-9, np.linalg.norm(t)) for t in T]
    R = list(r0) if hasattr(r0, "__len__") else [r0 + (r1 - r0) * i / (len(P) - 1) for i in range(len(P))]
    giri = [(P[0] - T[0] * R[0] * 0.8, T[0], R[0] * 0.55)] + list(zip(P, T, R)) + [(P[-1] + T[-1] * R[-1] * 0.8, T[-1], R[-1] * 0.55)]
    v, u = [], np.cross(T[0], (0.0, 0.0, 1.0) if abs(T[0][2]) < 0.9 else (1.0, 0.0, 0.0))
    for p, t, r in giri:
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        v += [tuple(p + (u * math.cos(a) + w * math.sin(a)) * r) for a in (2 * math.pi * k / lati for k in range(lati))]
    n = len(giri)
    f = [(lati * i + k, lati * i + (k + 1) % lati, lati * i + lati + (k + 1) % lati, lati * i + lati + k) for i in range(n - 1) for k in range(lati)]
    return [("m", v, f + [tuple(range(lati))[::-1], tuple(range(lati * n - lati, lati * n))])]


class Ricalco:
    """Ricalca una figura su una foto con la camera già trovata da Tools/fotocamera_foto.py: si leggono i pixel, si dice quanto sporge.

    r = Ricalco("lecce_caduti", "fg2")
    r.punto(px, py, d)                         -> (x, z, d) in metri
    r.linea([(px, py, d), ...], r0, r1)        -> catena(): bordo, piega, penna che segue la linea della foto
    pelle = r.sopra(corpo)                     corpo = quello che rende scultura.scolpisci()
    pelle([(px, py, d), ...], r0, r1)          -> come linea(), ma appoggiata sul corpo: una piega con d sbagliata non ci sparisce dentro
    """

    def __init__(self, modello, foto):
        with open(os.path.join(kit.HERE, "..", "Tools", "sorgenti", modello, "misure.json"), encoding="utf-8") as f:
            v = json.load(f)["foto"][foto]
        self.lato, self.cam = v["lato"], v["camera"]
        a, b, c = self.cam[1:4]
        self.giro = (np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
                     @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]))

    def punto(self, px, py, d):
        t, (w, h) = self.cam, self.lato
        r = np.array([(px / w - 0.5 - t[8]) / t[0], ((py - h / 2) / w - t[7]) / t[0], 1.0]) @ self.giro
        k = (t[6] - d) / r[2]
        return t[4] + k * r[0], t[5] - k * r[1], d

    def linea(self, punti, r0, r1=None):
        return catena([self.punto(*q) for q in punti], r0, r1)

    def sopra(self, corpo, staccato=0.07, unisci=catena, fuori=0.30):
        """`staccato`: se d è almeno così più avanti della pelle il panno pende libero e resta dov'è; unisci=filo per le pieghe lunghe;
        `fuori`: quanto il centro del rotolo sta sopra la pelle, in raggi (negativo = affondato: piega larga e bassa, non un cordoncino)."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        albero = BVHTree.FromPolygons([Vector(q) for q in corpo[0]], corpo[1])
        occhio = Vector(self.cam[4:7])

        def su(px, py, d, r):
            p = Vector(self.punto(px, py, d))
            q = albero.ray_cast(occhio, (p - occhio).normalized())[0]
            return tuple(p) if q is None or d - q.z > staccato else self.punto(px, py, q.z + r * fuori)
        return lambda punti, r0, r1=None: unisci([su(*q, r0 if i == 0 or r1 is None else r1) for i, q in enumerate(punti)], r0, r1)

    def pixel(self, v):
        """il contrario di punto(): vertici (x, z, d) -> pixel della foto, più la distanza dalla camera."""
        t, (w, h) = self.cam, self.lato
        q = np.c_[v[:, 0] - t[4], t[5] - v[:, 1], t[6] - v[:, 2]] @ self.giro.T
        return np.c_[w * (0.5 + t[8] + t[0] * q[:, 0] / q[:, 2]), h / 2 + w * (t[7] + t[0] * q[:, 1] / q[:, 2])], q[:, 2]

    def scolpisci_pieghe(self, pezzo, righe, passo=6):
        """pieghe vere, tirate fuori dalla superficie invece che appoggiate sopra. righe = [([(px, py), ...], larga in pixel, alta in metri)]: una cresta
        morbida con un solco per lato, che sfuma ai capi; alta < 0 = incisione. Vuole una pelle fitta: prima scolpisci() con tanti triangoli, poi alleggerisci()."""
        v, f = np.array(pezzo[0], float), pezzo[1]
        n = np.zeros_like(v)
        for q in f:
            k = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
            n[q] += k
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        occhio = np.array(self.cam[4:7]) - v
        occhio /= np.linalg.norm(occhio, axis=1)[:, None]
        verso = (n * occhio).sum(1)
        if np.median(verso[np.argsort(-v[:, 2])[:200]]) < 0:           # facce in senso contrario
            n, verso = -n, -verso
        uv, _ = self.pixel(v)
        alza = np.zeros(len(v))
        for pt, largo, alto in righe:
            L = np.array([q[:2] for q in curva([(*q[:2], 0.0) for q in pt], passo)])
            vivo = np.nonzero((verso > 0.05) & (uv > L.min(0) - 3 * largo).all(1) & (uv < L.max(0) + 3 * largo).all(1))[0]
            if not len(vivo):
                continue
            a, ab = L[:-1], np.diff(L, axis=0)
            q = uv[vivo][:, None, :] - a[None]
            k = np.clip((q * ab).sum(2) / np.maximum((ab ** 2).sum(1), 1e-9), 0, 1)
            e = np.hypot(*np.moveaxis(q - k[..., None] * ab, 2, 0))
            j = e.argmin(1)
            t, r = (j + k[np.arange(len(j)), j]) / len(ab), e.min(1) / largo
            capo = np.clip(np.minimum(t, 1 - t) * 5 + 0.15, 0, 1)
            alza[vivo] += alto * capo * (1.35 * np.exp(-(r * 1.5) ** 2) - 0.45 * np.exp(-(r / 1.3) ** 2)) * np.clip(verso[vivo] * 2.5, 0, 1)
        return [tuple(q) for q in v + n * alza[:, None]], f


def alleggerisci(pezzo, tris):
    """lo stesso pezzo con circa `tris` triangoli."""
    me = bpy.data.meshes.new("pelle")
    me.from_pydata([(x, d, z) for x, z, d in pezzo[0]], [], pezzo[1])
    ob = bpy.data.objects.new("pelle", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("alleggerisci", "DECIMATE")
    m.ratio = min(1.0, tris / max(1, sum(len(q) - 2 for q in pezzo[1])))
    bpy.context.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    fatto = [(q.co.x, q.co.z, q.co.y) for q in m2.vertices], [list(q.vertices) for q in m2.polygons]
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(m2)
    return fatto


def foglia(mat, a, b, w, su, piega=0.012):
    """fogliolina lanceolata da a a b, larga 2w, col nervo in rilievo; `su` = verso in cui guarda. Si vede da tutte e due le parti."""
    a, b, su = np.array(a), np.array(b), np.array(su, float)
    t = b - a
    l = np.cross(t, su)
    l /= np.linalg.norm(l) or 1
    m = a + t * 0.42
    v = [kit.P(*q) for q in (a, m - l * w + su * piega * 0.2, b, m + l * w + su * piega * 0.2, m + su * piega)]
    f = [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    kit.add(mat, v, f)
    r = kit.P(*(a - su / (np.linalg.norm(su) or 1) * 0.003))            # il rovescio sta 3 mm sotto: se coincidesse, da lontano (LOD1) sparirebbe
    s = np.array(r) - np.array(v[0])
    kit.add(mat, [tuple(np.array(q) + s) for q in v], [q[::-1] for q in f])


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
