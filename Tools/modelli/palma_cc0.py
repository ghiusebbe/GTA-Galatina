"""
Palma vera per giardini e stazioni (oggetto ripetuto, JSON leggero per il gioco):
  palma_2   "Palm tree V2 - low poly edition" di Nobiax (yughues), ridotta da Julius per OpenGameArt: CC0.
            Sorgenti in Modelli/props_cc0/palm_tree_nobiax. 451 triangoli, alta 9 m (allargata di 1,6), fronde ritagliate dalla texture.

    blender -b --python Tools/modelli/palma_cc0.py [-- file.blend per l'anteprima]
"""
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import RADICE, _mesh_da_bmesh, esporta_prop, nuova_scena  # noqa: E402
from _alberi import CARTELLA_TEX, mat_tex  # noqa: E402

SORGENTE = os.path.join(RADICE, "Modelli", "props_cc0", "palm_tree_nobiax")
ALTEZZA = 9.0
LARGO = 1.6          # l'originale è molto esile: fusto e chioma allargati

nuova_scena()
# texture: 256 px, con il colore delle foglie anche dove è trasparente (niente bordi bianchi con le mipmap)
img = bpy.data.images.load(os.path.join(SORGENTE, "diffus512.png"))
img.scale(256, 256)
px = np.array(img.pixels[:], dtype=np.float32).reshape(256, 256, 4)
px[px[..., 3] < 0.5, :3] = (0.20, 0.24, 0.10)
img.pixels[:] = px.ravel()
img.filepath_raw = os.path.join(CARTELLA_TEX, "fronda_palma_vera.png")
img.file_format = "PNG"
img.save()

vs, vt, facce = [], [], []
for riga in open(os.path.join(SORGENTE, "palm_tree_lowpoly.obj")):
    p = riga.split()
    if not p:
        continue
    if p[0] == "v":
        vs.append(tuple(float(x) for x in p[1:4]))
    elif p[0] == "vt":
        vt.append((float(p[1]), float(p[2])))
    elif p[0] == "f":
        facce.append([(int(q.split("/")[0]) - 1, int(q.split("/")[1]) - 1) for q in p[1:]])
k = ALTEZZA / max(v[1] for v in vs)


def opaco(u, v):
    return px[min(255, max(0, int(v * 256))), min(255, max(0, int(u * 256))), 3] > 0.5


def pieno(f):
    """fusto: la faccia sta tutta nella parte opaca della texture (vertici e centro)."""
    uv = [vt[j] for _, j in f]
    uv.append((sum(a for a, _ in uv) / len(uv), sum(b for _, b in uv) / len(uv)))
    return all(opaco(*q) for q in uv)


tronco_mat = mat_tex("palma_vera_tronco", "props/fronda_palma_vera")
foglie_mat = mat_tex("palma_vera_foglie", "props/fronda_palma_vera", cutout=True)
for nome, scelta, mat in (("tronco", True, tronco_mat), ("fronde", False, foglie_mat)):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    fatti = {}
    for f in facce:
        if pieno(f) != scelta:
            continue
        for i, _ in f:
            if i not in fatti:
                x, y, z = vs[i]
                fatti[i] = bm.verts.new((x * k * LARGO, -z * k * LARGO, y * k))     # OBJ con y in alto -> z in alto
        try:
            faccia = bm.faces.new([fatti[i] for i, _ in f])
        except ValueError:
            continue
        faccia.smooth = scelta
        for loop, (_, j) in zip(faccia.loops, f):
            loop[uvl].uv = vt[j]
    ob = _mesh_da_bmesh(nome, bm, mat)
    if not scelta:
        ob["centro_chioma"] = [0.0, 0.0, ALTEZZA * 0.92]
        ob["raggi_chioma"] = [4.0, 4.0, 2.0]
        ob["doppia"] = 1
    print(nome, len(ob.data.polygons), "facce")
esporta_prop("palma_2")

if "--" in sys.argv and sys.argv[-1].endswith(".blend"):          # anteprima: materiali con la texture e il ritaglio
    c = bpy.data.collections.new("Modello")
    bpy.context.scene.collection.children.link(c)
    for ob in list(bpy.context.scene.objects):
        bpy.context.scene.collection.objects.unlink(ob)
        c.objects.link(ob)
        m = ob.data.materials[0]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        bsdf = m.node_tree.nodes["Principled BSDF"]
        m.node_tree.links.new(nodo.outputs["Color"], bsdf.inputs["Base Color"])
        if m.get("cutout"):
            m.node_tree.links.new(nodo.outputs["Alpha"], bsdf.inputs["Alpha"])
    img.pack()
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
