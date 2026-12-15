"""Veicoli nostri vestiti con il "Low Poly Car material System" (Daniel Zhabotinsky, Sketchfab Standard).

La forma la fa Modelli/veicoli.py (il nostro costruttore, misure vere); qui sopra si mettono i pezzi della serie
Sketchfab, così il veicolo sembra fratello delle auto prese da lì:
  - ruote: un cerchio della raccolta (con la sua gomma), messo al posto e alla misura della ruota nostra;
  - fari, frecce e fanalini: ritagliati dalla texture comune UCB_Lights_and_Glass e proiettati sulle facce.
La carrozzeria resta "vernice" (il gioco la colora).

Uso:  blender -b --python Modelli/veicoli_serie.py -- [id ...]      (senza id: tutti quelli in SERIE)
Esce: Assets/Salento/Resources/Salento/Veicoli/<id>.fbx (Modelli/veicoli.py salta questi id).
"""
import os
import sys
import zipfile

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import veicoli                      # noqa: E402  (il costruttore delle forme)
import veicoli_esterni as ve        # noqa: E402  (texture ridotte ed esportazione, come le auto Sketchfab)

ZIP = os.path.join(HERE, "veicoli_esterni", "low_poly_car_material_system.zip")
LUCI = "textures/UCB_Lights_and_Glass_baseColor.jpeg"
GOMME = "textures/RB1c_Tire_1k_baseColor.jpeg"
SOTTO = "textures/UCB_BOTTOM_GT_baseColor.png"
GRIGLIA = (10, 520, 470, 755)                     # lamelle orizzontali in UCB_BOTTOM_GT (pixel su 2048, dall'alto)

# Pezzi di UCB_Lights_and_Glass (2048 px, in pixel dall'alto a sinistra: x0, y0, x1, y1)
RITAGLI = {
    "faro_tondo": (1262, 22, 1496, 256),        # faro tondo grande a lenticolare
    "freccia_tonda": (1493, 19, 1561, 87),      # piccola freccia tonda arancio
    "fanale_rosso": (1752, 18, 1932, 133),      # fanale posteriore: parte rossa
    "fanale_arancio": (1932, 18, 2018, 133),    #                     e parte arancio
}

# id -> (cerchio della raccolta, dove vanno i ritagli: materiale nostro -> ritaglio)
SERIE = {
    "600": {"cerchio": "Wheel_Stamped_Classic", "luci": {"fanale": "faro_tondo", "freccia": "freccia_tonda",
                                                          "fanale_rosso": "fanale_rosso"},
            "griglia": (-0.21, 0.21, 0.53, 0.66),     # x e z (m) della griglia sul muso, sotto il faro
            "fessure": True},                         # linee scure attorno agli sportelli
}


def estrai(nome):
    d = os.path.join(ve._TEX_DIR, "serie")
    os.makedirs(d, exist_ok=True)
    with zipfile.ZipFile(ZIP) as z:
        z.extract(nome, d)
        if nome.endswith(".gltf"):
            for n in z.namelist():
                if n.endswith(".bin") or n.startswith("textures/"):
                    z.extract(n, d)
    return os.path.join(d, nome)


def ricampiona(arr, w, h):
    """Rimpicciolisce un ritaglio RGBA facendo la media di 4x4 campioni per pixel (niente librerie esterne)."""
    H, W = arr.shape[:2]
    k = 4
    ys = ((np.arange(h * k) + 0.5) * H / (h * k)).astype(int).clip(0, H - 1)
    xs = ((np.arange(w * k) + 0.5) * W / (w * k)).astype(int).clip(0, W - 1)
    return arr[ys][:, xs].reshape(h, k, w, k, 4).mean(axis=(1, 3))


def atlante_luci():
    """Un'immagine piccola con i soli ritagli che servono (256 px); ritorna immagine e rettangoli UV."""
    src = ve.pixel(bpy.data.images.load(estrai(LUCI)))[::-1]    # riga 0 = in alto, come i numeri di RITAGLI
    posti = {"faro_tondo": (0, 0, 128, 128), "freccia_tonda": (128, 0, 192, 64),
             "fanale_rosso": (0, 128, 168, 192), "fanale_arancio": (168, 128, 256, 192)}
    out = np.zeros((256, 256, 4), dtype=np.float32)
    out[..., :3] = 0.02
    out[..., 3] = 1.0
    uv = {}
    for k, (x0, y0, x1, y1) in posti.items():
        a0, b0, a1, b1 = RITAGLI[k]
        out[y0:y1, x0:x1] = ricampiona(src[b0:b1, a0:a1], x1 - x0, y1 - y0)
        m = 2                                                   # un filo di margine contro le sbavature
        uv[k] = ((x0 + m) / 256, 1 - (y1 - m) / 256, (x1 - m) / 256, 1 - (y0 + m) / 256)
    return ve.salva_png("luci_serie", out[::-1].copy()), uv


def mesh_cerchio(nome):
    """Importa la raccolta e ritorna (vertici in coordinate mondo, facce, uv) del cerchio chiesto."""
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=estrai("scene.gltf"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    bpy.context.view_layer.update()
    src = next(o for o in nuovi if o.type == "MESH" and o.name.startswith(nome + "_"))
    me = src.data
    vs = np.array([tuple(src.matrix_world @ v.co) for v in me.vertices])
    facce = [tuple(p.vertices) for p in me.polygons]
    uvl = me.uv_layers.active.data
    uvs = [[tuple(uvl[li].uv) for li in p.loop_indices] for p in me.polygons]
    for o in nuovi:
        bpy.data.objects.remove(o, do_unlink=True)
    return vs, facce, uvs


def ruote_serie(objs, cerchio):
    vs, facce, uvs = mesh_cerchio(cerchio)
    lo, hi = vs.min(0), vs.max(0)
    c = (lo + hi) / 2
    ext = hi - lo
    ax = int(np.argmin(ext))                                    # l'asse della ruota è il lato più corto
    rel = vs - c
    fuori = 1.0 if (rel[:, ax] > 0).sum() >= (rel[:, ax] < 0).sum() else -1.0   # il lato col disegno del cerchio
    altri = [k for k in range(3) if k != ax]
    img = ve.salva_png("gomme_serie", ve.riduci(ve.pixel(bpy.data.images.load(estrai(GOMME)))))
    mat = ve.materiale("gomma_serie", (1, 1, 1), img)
    for o in [o for o in objs if o.name.startswith("Ruota")]:
        r = o.dimensions.z / 2
        w = o.dimensions.x
        lato = 1.0 if o.location.x > 0 else -1.0
        # asse della ruota -> X del gioco, lato col disegno verso l'esterno; diametro e larghezza come la nostra
        nv = np.zeros_like(rel)
        nv[:, 0] = rel[:, ax] / ext[ax] * w * fuori * lato
        nv[:, 1] = rel[:, altri[0]] / ext[altri[0]] * 2 * r
        nv[:, 2] = rel[:, altri[1]] / ext[altri[1]] * 2 * r
        me = bpy.data.meshes.new(o.name)
        me.from_pydata([tuple(v) for v in nv], [], facce)
        me.update()
        verso = sum(pp.normal.dot(pp.center) * pp.area for pp in me.polygons)
        if verso < 0:                                           # specchiata: le facce guardano dentro, si girano
            me.flip_normals()
        uv = me.uv_layers.new(name="UVMap")
        for p, quad in zip(me.polygons, uvs):
            for li, u in zip(p.loop_indices, quad):
                uv.data[li].uv = u
        me.materials.append(mat)
        vecchia = o.data
        o.data = me
        bpy.data.meshes.remove(vecchia)


def luci_serie(objs, luci):
    img, uvr = atlante_luci()
    mats = {"fanale": ve.materiale("fanale_serie", (1, 1, 1), img),
            "fanale_rosso": ve.materiale("fanale_rosso_serie", (1, 1, 1), img)}
    for o in objs:
        me = o.data
        nomi = [m.name.split(".")[0] if m else "" for m in me.materials]
        for base, ritaglio in luci.items():
            if base not in nomi:
                continue
            idx = nomi.index(base)
            dest = mats["fanale_rosso" if base == "fanale_rosso" else "fanale"]
            if dest.name not in [m.name for m in me.materials]:
                me.materials.append(dest)
            di = [m.name for m in me.materials].index(dest.name)
            uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
            facce = [p for p in me.polygons if p.material_index == idx]
            # un gruppo per lato (sinistra / destra / centro) e per muso o coda: ognuno prende tutto il ritaglio
            gruppi = {}
            for p in facce:
                c = o.matrix_world @ p.center
                k = (0 if abs(c.x) < 0.05 else (1 if c.x > 0 else -1), c.y > 0)
                gruppi.setdefault(k, []).append(p)
            for (lato, dietro), ps in gruppi.items():
                pts = [o.matrix_world @ me.vertices[v].co for p in ps for v in p.vertices]
                x0, x1 = min(q.x for q in pts), max(q.x for q in pts)
                z0, z1 = min(q.z for q in pts), max(q.z for q in pts)
                rit = "fanale_arancio" if (base == "freccia" and dietro) else ritaglio   # frecce di coda
                u0, v0, u1, v1 = uvr[rit]
                for p in ps:
                    p.material_index = di
                    for li, vi in zip(p.loop_indices, p.vertices):
                        q = o.matrix_world @ me.vertices[vi].co
                        s = (q.x - x0) / max(x1 - x0, 1e-4)
                        if dietro:
                            s = 1 - s                           # visto da dietro la sinistra è a destra
                        t = (q.z - z0) / max(z1 - z0, 1e-4)
                        uv.data[li].uv = (u0 + s * (u1 - u0), v0 + t * (v1 - v0))
        # toglie i materiali rimasti senza facce
        usati = {p.material_index for p in me.polygons}
        for i in reversed(range(len(me.materials))):
            if i not in usati:
                me.materials.pop(index=i)                       # Blender rinumera da solo le facce



def fessure(objs, larga=0.007):
    """Linea scura (fessura) lungo il bordo esterno di ogni sportello: segue lo sportello quando si apre."""
    mat = ve.materiale("plastica_fessura", (0.035, 0.035, 0.04))
    for o in [o for o in objs if o.name.startswith("Porta")]:
        me = o.data
        lato = 1.0 if o.location.x > 0 else -1.0
        nomi = [m.name.split(".")[0] if m else "" for m in me.materials]
        pelle = [p for p in me.polygons if nomi[p.material_index] == "vernice" and p.normal.x * lato > 0.6]
        if not pelle:
            continue
        conta = {}
        for p in pelle:
            for e in p.edge_keys:
                conta.setdefault(e, []).append(p)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        if mat.name not in [m.name for m in me.materials]:
            me.materials.append(mat)
        mi = [m.name for m in me.materials].index(mat.name)
        for (a, b), ps in conta.items():
            if len(ps) != 1:
                continue
            p = ps[0]
            va, vb = me.vertices[a].co, me.vertices[b].co
            n = p.normal
            dentro = p.center - (va + vb) / 2
            dentro -= n * dentro.dot(n)
            if dentro.length < 1e-5:
                continue
            dentro = dentro.normalized() * larga
            su = n * 0.0025
            q = [bm.verts.new(v) for v in (va + su, vb + su, vb + su + dentro, va + su + dentro)]
            f = bm.faces.new(q)
            f.material_index = mi
            if f.normal.dot(n) < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()


def griglia(objs, x0, x1, z0, z1):
    """Griglia a lamelle (texture della serie) appoggiata sul muso: punti trovati sparando raggi sulla carrozzeria."""
    sc = next(o for o in objs if o.name == "Scocca")
    dg = bpy.context.evaluated_depsgraph_get()
    albero = BVHTree.FromObject(sc, dg)
    src = ve.pixel(bpy.data.images.load(estrai(SOTTO)))[::-1]
    a0, b0, a1, b1 = GRIGLIA
    tex = ricampiona(src[b0:b1, a0:a1], 128, 64)
    img = ve.salva_png("griglia_serie", tex[::-1].copy())
    mat = ve.materiale("plastica_griglia", (1, 1, 1), img)
    nx, nz = 9, 5
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    righe = []
    for j in range(nz + 1):
        riga = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            z = z0 + (z1 - z0) * j / nz
            hit = albero.ray_cast(Vector((x, -5.0, z)), Vector((0, 1, 0)))
            if hit[0] is None:
                bm.free()
                raise RuntimeError(f"griglia: il muso non c'è in x={x:.2f} z={z:.2f}")
            riga.append((bm.verts.new(hit[0] + hit[1] * 0.004), i / nx, j / nz))
        righe.append(riga)
    for j in range(nz):
        for i in range(nx):
            qs = [righe[j][i], righe[j][i + 1], righe[j + 1][i + 1], righe[j + 1][i]]
            f = bm.faces.new([q[0] for q in qs])
            for l, q in zip(f.loops, qs):
                l[uv].uv = (q[1], q[2])
            if f.normal.y > 0:                                  # deve guardare avanti (-Y)
                f.normal_flip()
    me = bpy.data.meshes.new("Griglia")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    # dentro la Scocca: niente pezzi nuovi per il gioco
    g = bpy.data.objects.new("Griglia", me)
    bpy.context.scene.collection.objects.link(g)
    with bpy.context.temp_override(active_object=sc, selected_editable_objects=[sc, g]):
        bpy.ops.object.join()

def fai(id_):
    voce = SERIE[id_]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs = veicoli.costruisci(id_)
    ruote_serie(objs, voce["cerchio"])
    luci_serie(objs, voce["luci"])
    if voce.get("fessure"):
        fessure(objs)
    if voce.get("griglia"):
        griglia(objs, *voce["griglia"])
    bpy.context.view_layer.update()
    ve.esporta(id_, objs)
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[serie] {id_}: {len(objs)} pezzi, {tris} triangoli")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for i in args or list(SERIE):
        fai(i)
