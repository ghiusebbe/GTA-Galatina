"""
Il tavolo di briscola dei bar: tavolo quadrato di legno da 80 cm col panno verde consumato, due sedie dipinte una di fronte
all'altra e due caffè in ghiaccio. Lo usa Missions/TavoloBriscola.cs, che ci mette sopra carte, soldi e quaderno.

Misure (in metri, uguali in TavoloBriscola.Scena.cs e in Core/PosaCarte.cs): il piano è a 0,755; le sedie hanno il centro del
sedile a 0,60 dal centro del tavolo e a 0,46 da terra. Il giocatore sta dalla parte -Y (in Unity -Z), l'avversario dall'altra.

    blender -b --python Tools/modelli/tavolo_briscola.py
La sedia è painted_wooden_chair_02 di Poly Haven (CC0), in Tools/ref_models/polyhaven/; il legno è wood_table_worn (CC0).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import RADICE, esporta_prop, materiale, nuova_scena, srgb  # noqa: E402

TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")
SEDIA = os.path.join(RADICE, "Tools", "ref_models", "polyhaven", "painted_wooden_chair_02")
LEGNO = os.path.join(RADICE, "Tools", "sorgenti", "carte", "legno_tavolo.jpg")
PIANO, LATO, BORDO, SEDILE_Y, SEDILE_Z = .755, .80, .045, .60, .46


def salva(nome, a):
    """a: righe dall'alto, 0-1, sRGB"""
    h, w = a.shape[:2]
    img = bpy.data.images.new(nome, w, h)
    img.pixels = np.dstack([np.clip(a[::-1], 0, 1), np.ones((h, w))]).astype("float32").ravel()
    img.filepath_raw, img.file_format = os.path.join(TEX, nome + ".png"), "PNG"
    img.save()


def morbido(rng, n, celle):
    """macchie sfumate: numeri a caso su una griglia larga, ripresi coi coseni"""
    g = rng.random((celle + 1, celle + 1))
    x = np.linspace(0, celle, n, endpoint=False)
    i, f = x.astype(int), x - x.astype(int)
    f = f * f * (3 - 2 * f)
    a = g[i][:, i] * (1 - f)[None] + g[i][:, i + 1] * f[None]
    b = g[i + 1][:, i] * (1 - f)[None] + g[i + 1][:, i + 1] * f[None]
    return a * (1 - f)[:, None] + b * f[:, None]


def panno():
    """Panno verde da bar: trama fitta, consumato dove si calano le carte, scolorito a chiazze, con gli aloni dei bicchieri."""
    n, rng = 512, np.random.default_rng(11)
    yy, xx = np.mgrid[:n, :n] / n - .5
    a = np.ones((n, n, 3)) * [.140, .330, .225]
    chiazze = morbido(rng, n, 5) * .6 + morbido(rng, n, 14) * .4
    a *= (.86 + .26 * chiazze)[..., None]
    logoro = np.exp(-((xx / .24) ** 2 + (yy / .20) ** 2)) * (.65 + .5 * morbido(rng, n, 24))
    a += logoro[..., None] * np.array([.085, .085, .062])
    trama = (np.arange(n) % 2)[:, None] * .035 + (np.arange(n) % 2)[None] * .035
    a *= (1 - trama + (rng.random((n, n)) - .5) * .11)[..., None]
    for cx, cy, r, f in ((-.34, .27, .052, .16), (.31, -.33, .050, .13), (.35, .20, .052, .10), (-.30, -.36, .048, .08)):
        d = np.hypot(xx - cx, yy - cy)
        giro = .55 + .45 * np.cos(np.arctan2(yy - cy, xx - cx) * 1.0 + cx * 20)
        a *= 1 - (f * np.exp(-((d - r) / .006) ** 2) * giro)[..., None]
    bordo = np.minimum(.5 - np.abs(xx), .5 - np.abs(yy))
    a *= (1 - .32 * np.exp(-bordo / .018))[..., None]
    salva("tavolo_briscola_panno", a)


def legno():
    img = bpy.data.images.load(LEGNO)
    n = img.size[0]
    a = np.array(img.pixels[:]).reshape(n, n, -1)[::-1, :, :3]
    a = a[::2, ::2] * .25 + a[1::2, ::2] * .25 + a[::2, 1::2] * .25 + a[1::2, 1::2] * .25
    salva("tavolo_briscola_legno", a * [.86, .80, .74])


def con_texture(nome):
    m = materiale("tavolo_" + nome, (.8, .8, .8))
    m["tex"] = "props/tavolo_briscola_" + nome
    m.use_nodes = True                                      # per l'anteprima
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(TEX, "tavolo_briscola_" + nome + ".png"))
    nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def oggetto(nome, pezzi, mat, spigoli=True):
    """pezzi: (facce, uv) con facce = liste di quattro punti"""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for punti, cu in pezzi:
        f = bm.faces.new([bm.verts.new(p) for p in punti])
        for l, c in zip(f.loops, cu):
            l[uv].uv = c
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    if spigoli:
        o["spigoli"] = True
    bpy.context.scene.collection.objects.link(o)
    return o


def asse(x0, x1, y0, y1, z0, z1, lungo="x", giu=1.0, sfasa=0.0):
    """Una tavola: sei facce, la vena lungo il lato lungo (nella texture va in orizzontale). giu: quanto si assottiglia sotto."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    v = [Vector((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for i in range(4):
        v[i].x, v[i].y = cx + (v[i].x - cx) * giu, cy + (v[i].y - cy) * giu
    pezzi, asse_v = [], {"x": 0, "y": 1, "z": 2}[lungo]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        p = [v[i] for i in q]
        n = (p[1] - p[0]).cross(p[2] - p[0])
        k = max(range(3), key=lambda i: abs(n[i]))
        altri = [i for i in range(3) if i != k]
        u = asse_v if asse_v != k else altri[0]
        w = next(i for i in altri if i != u)
        pezzi.append((p, [(c[u] * 1.1 + sfasa, c[w] * 1.1 + sfasa * 2.7) for c in p]))
    return pezzi


def tavolo():
    l, g, m = LATO / 2, LATO / 2 - BORDO, con_texture("legno")
    pezzi = asse(-l, l, -l, -g, PIANO - .032, PIANO + .003, "x", 1, .1) + asse(-l, l, g, l, PIANO - .032, PIANO + .003, "x", 1, .4)
    pezzi += asse(-l, -g, -g, g, PIANO - .032, PIANO + .003, "y", 1, .7) + asse(g, l, -g, g, PIANO - .032, PIANO + .003, "y", 1, .25)
    for s in (-1, 1):
        a = l - .055
        pezzi += asse(-a, a, s * a - .010, s * a + .010, PIANO - .120, PIANO - .032, "x", 1, .3 + s * .1)
        pezzi += asse(s * a - .010, s * a + .010, -a, a, PIANO - .120, PIANO - .032, "y", 1, .5 + s * .1)
        for t in (-1, 1):
            x, y = s * a, t * a
            pezzi += asse(x - .026, x + .026, y - .026, y + .026, 0, PIANO - .032, "z", .72, .2 + s * .3 + t * .17)
    oggetto("tavolo", pezzi, m)
    q = [(-g, -g), (g, -g), (g, g), (-g, g)]
    oggetto("panno", [([Vector((x, y, PIANO)) for x, y in q], [(0, 0), (1, 0), (1, 1), (0, 1)]),
                      ([Vector((x, y, PIANO - .030)) for x, y in reversed(q)], [(0, 0)] * 4)], con_texture("panno"))


def sedie(lontane=SEDILE_Y, gradi=(0, 180)):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SEDIA, "model.gltf"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    o = next(x for x in nuovi if x.type == "MESH")
    o.data.transform(o.matrix_world)
    me = o.data
    for x in nuovi:
        bpy.data.objects.remove(x, do_unlink=True)
    v = np.array([p.co for p in me.vertices])
    print("sedia", v.min(0), v.max(0), len(me.polygons))
    # lo schienale è la parte alta: deve stare lontano dal tavolo
    alto = v[v[:, 2] > v[:, 2].max() - .2]
    dietro = alto[:, 1].mean() - v[:, 1].mean()
    sedile = v[(v[:, 2] > .38) & (v[:, 2] < .52)]
    print("sedile a", np.round(np.unique(np.round(sedile[:, 2], 2), return_counts=True), 2), "schienale", dietro)
    if dietro > 0:
        me.transform(Matrix.Rotation(math.pi, 4, "Z"))
    img = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and "diff" in n.image.name).copy()
    img.scale(512, 512)
    img.filepath_raw, img.file_format = os.path.join(TEX, "sedia_dipinta.png"), "PNG"
    img.save()
    mat = me.materials[0]
    mat.name = "sedia_dipinta"
    mat["tex"] = "props/sedia_dipinta"
    v = np.array([p.co for p in me.vertices])
    cx, cy = (v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 1].min() + v[:, 1].max()) / 2
    # la seduta: la quota della faccia più grande che guarda in su
    piatte = [p for p in me.polygons if p.normal.z > .9]
    seduta = max(piatte, key=lambda p: p.area).center.z
    k = SEDILE_Z / seduta
    print("seduta vera", seduta, "scala", k)
    for g in gradi:                                         # 0: chi gioca, le spalle a -Y
        c = me.copy()
        c.transform(Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Translation((0, -lontane, 0))
                    @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation((-cx, -cy, 0)))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("sedia", c))


def caffe(x, y):
    """bicchierino di caffè in ghiaccio: vetro grosso, caffè scuro fino a due terzi, cubetti che spuntano"""
    def tornito(nome, prof, mat, lati=14):
        bm = bmesh.new()
        giri = [[bm.verts.new((x + r * math.cos(t), y + r * math.sin(t), PIANO + z)) for t in (2 * math.pi * k / lati for k in range(lati))] for r, z in prof]
        for a, b in zip(giri, giri[1:]):
            for k in range(lati):
                bm.faces.new([a[k], a[(k + 1) % lati], b[(k + 1) % lati], b[k]])
        bm.faces.new(giri[-1])
        me = bpy.data.meshes.new(nome)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(nome, me))
    chiaro, nero = materiale("bicchiere_bordo", srgb(206, 218, 216), .1), materiale("caffe_ghiaccio", srgb(64, 34, 18), .15)
    tornito("fondo", [(.0265, 0), (.0275, .012)], chiaro)
    tornito("caffe", [(.0275, .012), (.031, .052)], nero)
    tornito("orlo", [(.031, .052), (.0335, .080), (.0315, .080), (.0295, .054), (.0295, .053)], chiaro)
    ghiaccio = materiale("ghiaccio", srgb(214, 206, 196), .1)
    for dx, dy, g in ((-.010, .004, 20), (.011, -.006, 55)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=.019, matrix=Matrix.Translation((x + dx, y + dy, PIANO + .054)) @ Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Rotation(.3, 4, "X"))
        me = bpy.data.meshes.new("ghiaccio")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(ghiaccio)
        o = bpy.data.objects.new("ghiaccio", me)
        bpy.context.scene.collection.objects.link(o)


def finisci(nome):
    esporta_prop(nome)
    if "--salva" in sys.argv:                               # la scena per le prove
        bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--salva") + 1])


if __name__ == "__main__":
    nuova_scena()
    panno()
    legno()
    tavolo()
    sedie()
    caffe(-.315, .215)
    caffe(.315, -.255)
    finisci("tavolo_briscola")
