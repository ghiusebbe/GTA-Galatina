"""I disegnini accanto ai nomi nei loghi dei paesi (torri, faro, lanterna, maschera...): oggetti 3D semplici ripresi da Blender.

Uso:  blender -b -t 1 --python Tools/loghi_figure.py -- [--prova] [figura...]
Scrive Tools/sorgenti/loghi/<figura>.png (sfondo trasparente). Poi Tools/loghi_paesi.py li mette accanto alle lettere, col bordo scuro.
Misure a occhio: ogni figura sta in un paio di unità, x a destra, z in alto, y verso il fondo. Metodo: skill salento-grafiche.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

from insegne_blender import PROVA, QUI, materiale, scuro, tinta  # noqa: E402

USCITA = os.path.join(QUI, "sorgenti", "loghi")
FIGURE = {}


def figura(f):
    FIGURE[f.__name__] = f
    return f


def scena(giu=12., lato=0.):
    """Cielo chiaro, sole da in alto a sinistra, linee scure sugli spigoli come in un'illustrazione. giu, lato: gradi della camera."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CYCLES", 12 if PROVA else 64, True, 4
    s.render.film_transparent, s.render.image_settings.color_mode, s.view_settings.view_transform = True, "RGBA", "Standard"
    s.view_settings.exposure = -.1
    s.world = bpy.data.worlds.new("cielo")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (.62, .74, .95, 1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = .62
    sole = bpy.data.lights.new("sole", "SUN")
    sole.energy, sole.angle, sole.color = 3.4, .12, (1, .93, .80)
    o = bpy.data.objects.new("sole", sole)
    o.rotation_euler = Vector((.75, .85, -1.0)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(o)
    cam = bpy.data.cameras.new("camera")
    cam.type = "ORTHO"
    s.camera = bpy.data.objects.new("camera", cam)
    s.camera.rotation_euler = (math.radians(90 - giu), 0, math.radians(lato))
    s.collection.objects.link(s.camera)
    s.render.use_freestyle = True
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(125)
    for vecchio in list(fs.linesets):
        fs.linesets.remove(vecchio)
    ls = fs.linesets.new("linee")
    ls.select_silhouette = ls.select_border = ls.select_crease = ls.select_material_boundary = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("linea")
    ls.linestyle.color, ls.linestyle.alpha, ls.linestyle.thickness = (.09, .05, .035), .72, 1.1 if PROVA else 2.6


def scatta(nome):
    """Inquadra tutto quello che c'è, coi bordi stretti, e salva alto 700 px (o largo 900)."""
    s, cam = bpy.context.scene, bpy.context.scene.camera
    bpy.context.view_layer.update()
    inv = cam.matrix_world.to_3x3().inverted()
    p = []
    dep = bpy.context.evaluated_depsgraph_get()
    for o in s.objects:
        if o.type in ("MESH", "CURVE"):
            e = o.evaluated_get(dep)
            m = e.to_mesh()
            p += [inv @ (o.matrix_world @ v.co) for v in m.vertices]
            e.to_mesh_clear()
    x0, x1 = min(v.x for v in p), max(v.x for v in p)
    y0, y1 = min(v.y for v in p), max(v.y for v in p)
    w, h = (x1 - x0) * 1.06, (y1 - y0) * 1.06
    k = min(700 / h, 900 / w)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = round(w * k), round(h * k), 45 if PROVA else 100
    cam.data.ortho_scale, cam.data.clip_end = max(w, h), 200
    cam.location = cam.matrix_world.to_3x3() @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 60))
    s.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- pezzi
def mesh(punti, facce, mat, quali=None, liscio=False):
    me = bpy.data.meshes.new("m")
    me.from_pydata(punti, [], facce)
    for m in mat if isinstance(mat, (list, tuple)) else [mat]:
        me.materials.append(m)
    for i, f in enumerate(me.polygons):
        f.use_smooth = liscio
        if quali:
            f.material_index = quali[i]
    me.validate()
    o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tornito(profilo, lati, mat, x=0., y=0., z=0., gira=0., quale=None, liscio=None, storto=None):
    """Solido di giro: profilo = [(raggio, quota)...] dal basso. quale(lato, fascia) = numero del materiale; storto(p) sposta i punti."""
    pp, ff, qq = [], [], []
    for r, q in profilo:
        for i in range(lati):
            a = math.radians(gira) + 2 * math.pi * i / lati
            v = Vector((r * math.cos(a), r * math.sin(a), q))
            pp.append(storto(v) if storto else v)
    for j in range(len(profilo) - 1):
        for i in range(lati):
            ff.append((j * lati + i, j * lati + (i + 1) % lati, (j + 1) * lati + (i + 1) % lati, (j + 1) * lati + i))
            qq.append(quale(i, j) if quale else 0)
    ff += [tuple(range(lati))[::-1], tuple(range((len(profilo) - 1) * lati, len(profilo) * lati))]
    qq += [0, 0]
    o = mesh(pp, ff, mat, qq, lati > 12 if liscio is None else liscio)
    o.location = (x, y, z)
    return o


def scatola(x, y, z, dx, dy, dz, mat, gira=0., stretta=1.):
    """Parallelepipedo appoggiato a quota z; stretta: quanto si restringe in cima."""
    pp = [(sx * dx / 2 * k, sy * dy / 2 * k, q) for q, k in ((0, 1), (dz, stretta)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = mesh(pp, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    o.location, o.rotation_euler.z = (x, y, z), math.radians(gira)
    return o


def tubo(punti, raggi, mat, piatto=0., chiuso=False):
    """Tubo lungo una linea, col raggio che cambia; piatto: nastro largo tanto invece del tubo."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions, cu.use_fill_caps, cu.bevel_resolution, cu.resolution_u = "3D", True, 5, 6
    if piatto:
        cu.extrude, cu.bevel_depth = piatto, .006
    else:
        cu.bevel_depth = 1
    s = cu.splines.new("NURBS")
    s.points.add(len(punti) - 1)
    for i, (p, q) in enumerate(zip(s.points, punti)):
        p.co = (*q, 1)
        p.radius = 1 if piatto else raggi[i] if isinstance(raggi, (list, tuple)) else raggi
    s.order_u, s.use_endpoint_u, s.use_cyclic_u = 4, True, chiuso
    cu.materials.append(mat)
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    return o


def palla(x, y, z, r, mat, scala=(1, 1, 1), ruvida=0., seme=0, fine=4, liscio=True, schiaccia=None):
    """Sfera, o sasso se ruvida: quanto è storta in superficie. schiaccia: quota sotto cui è tagliata piatta."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=1)
    for v in bm.verts:
        if ruvida:
            v.co *= 1 + ruvida * (noise.noise(v.co * 1.7 + Vector((seme * 7.1, 0, 0))) + .5 * noise.noise(v.co * 4 + Vector((0, seme * 5.3, 0))))
        v.co = Vector((v.co.x * r * scala[0], v.co.y * r * scala[1], v.co.z * r * scala[2]))
        if schiaccia is not None:
            v.co.z = max(v.co.z, schiaccia)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = liscio
    me.materials.append(mat)
    o = bpy.data.objects.new("p", me)
    o.location = (x, y, z)
    bpy.context.scene.collection.objects.link(o)
    return o


def lastra(punti, y, spesso, mat):
    """Sagoma piatta verso chi guarda (punti x, z), davanti a quota y."""
    n = len(punti)
    pp = [(a, y, b) for a, b in punti] + [(a, y + spesso, b) for a, b in punti]
    return mesh(pp, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat)


def gruppo(m, fai):
    """Tutto quello che fai() costruisce, spostato e girato dalla matrice m."""
    prima = set(bpy.data.objects)
    fai()
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - prima:
        o.matrix_world = m @ o.matrix_world


def muratura(col, col2, larga=.17, alta=.085, malta=None):
    """Blocchi di pietra squadrata, a file sfalsate."""
    m = materiale(col, 0, .85, col2, (3, 3, 3), .3, .3)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    tc, sep, som, com, br, mix = (n.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "Math", "CombineXYZ", "TexBrick", "Mix"))
    l.new(tc.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs[0], som.inputs[0])
    l.new(sep.outputs[1], som.inputs[1])
    l.new(som.outputs[0], com.inputs[0])
    l.new(sep.outputs[2], com.inputs[1])
    l.new(com.outputs[0], br.inputs["Vector"])
    for k, v in (("Scale", 1), ("Brick Width", larga), ("Row Height", alta), ("Mortar Size", .008), ("Mortar Smooth", .3), ("Bias", -.2)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value = (1, 1, 1, 1), (.80, .76, .70, 1)
    br.inputs["Mortar"].default_value = (*(malta or (.42, .34, .26)), 1)
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    vecchio = b.inputs["Base Color"].links[0].from_socket
    l.new(vecchio, mix.inputs[6])
    l.new(br.outputs["Color"], mix.inputs[7])
    l.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def scoglio(col="#a8937a"):
    c = tinta(col)
    return materiale(c, 0, .9, scuro(c, .62), (4, 4, 7), .35, .5)


def acqua():
    return materiale(tinta("#2f9fc4"), 0, .12, tinta("#1a6f9e"), (5, 5, 5), 0, .3, lucido=.6)


def pozza(rx, ry, x=0., y=0., z=0., seme=1):
    """Un po' di mare ai piedi, col filo di schiuma."""
    bordo = [(1 + .07 * math.sin(3 * a + seme) + .05 * math.sin(7 * a + 2 * seme)) for a in [2 * math.pi * i / 48 for i in range(48)]]
    for k, q, h, m in ((1, 1, .045, acqua()), (1, .97, .055, materiale((.9, .96, .98), 0, .5, sporco=0)), (1, .92, .062, acqua())):
        p = [(x + rx * q * bordo[i] * math.cos(2 * math.pi * i / 48), y + ry * q * bordo[i] * math.sin(2 * math.pi * i / 48)) for i in range(48)]
        mesh([(a, b, z - .05) for a, b in p] + [(a, b, z + h - .05) for a, b in p],
             [tuple(range(48, 96)), tuple(range(48))[::-1]] + [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)], m)


PIETRA, PIETRA2 = tinta("#e8d3a4"), tinta("#cdb07c")


# ---------------------------------------------------------------- le figure
@figura
def quattro_colonne():
    """I quattro torrioni di Santa Maria al Bagno: quel che resta di una torre dopo il crollo del mezzo."""
    scena(10)
    m = muratura(PIETRA, PIETRA2, .26, .12)
    for k, (x, y, r, h) in enumerate(((-1.55, 0, .47, 1.42), (-.52, .25, .42, 1.28), (.52, .25, .42, 1.36), (1.55, 0, .47, 1.20))):
        rotto = lambda v, k=k, h=h: Vector((v.x, v.y, v.z if v.z < h - .02 else v.z + .16 * noise.noise(Vector((v.x * 4, v.y * 4, k * 3.7))) + .10 * math.sin(math.atan2(v.y, v.x) * 2 + k)))
        tornito([(r * 1.16, 0), (r * 1.10, .28), (r * 1.13, .30), (r * 1.13, .36), (r * 1.06, .38), (r * .96, h * .72), (r * .92, h), (r * .60, h - .05)], 20, m, x, y, 0, k * 20, storto=rotto, liscio=False)
        for i in range(4):
            palla(x + (i - 1.5) * .28, y - r * 1.1 - .04 * (i % 2), .03, .09 + .03 * (i % 3), scoglio("#cdb58a"), (1.2, 1, .8), .5, k * 5 + i, 2, False)
    scatta("quattro_colonne")


def torre_quadra(x, y, z, lato, h, gira, merli=True):
    m = muratura(PIETRA, PIETRA2, .16 * lato, .085 * lato)
    c = materiale(scuro(PIETRA, .95), 0, .8, sporco=.2)
    g = 45 + gira
    r = lato / math.sqrt(2)
    tornito([(r * 1.20, 0), (r * 1.0, h * .52)], 4, m, x, y, z, g, liscio=False)                          # la scarpa
    tornito([(r * 1.06, 0), (r * 1.06, lato * .05)], 4, c, x, y, z + h * .52, g, liscio=False)
    tornito([(r * .99, 0), (r * .99, h * .38)], 4, m, x, y, z + h * .55, g, liscio=False)
    tornito([(r * .99, 0), (r * 1.12, lato * .08), (r * 1.12, lato * .15)], 4, c, x, y, z + h * .92, g, liscio=False)
    if merli:
        M = Matrix.Translation((x, y, z + h * .92 + lato * .15)) @ Matrix.Rotation(math.radians(gira), 4, "Z")
        q = lato * .56 * 1.0

        def fai():
            for i in range(4):
                for t in (-1, -.33, .33, 1) if i % 2 == 0 else (-.33, .33):
                    a, b = ((t * q, (-1 if i == 0 else 1) * q) if i % 2 == 0 else ((-1 if i == 1 else 1) * q, t * q))
                    scatola(a, b, 0, lato * .19, lato * .19, lato * .17, c)
        gruppo(M, fai)
    buio = materiale((.03, .022, .018), 0, .9, sporco=0)
    gruppo(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(gira), 4, "Z"), lambda: scatola(0, -lato * .497, h * .68, lato * .16, lato * .04, lato * .26, buio))


@figura
def torre_scoglio():
    """Torre di Santa Caterina in cima allo scoglio, con la barca a vela sotto."""
    scena(11)
    pozza(1.55, .62, .05, -.25)
    s = scoglio("#b39a78")
    for x, y, z, r, k in ((.30, .1, .15, .80, 1), (-.30, .12, .05, .55, 2), (.85, .0, .05, .50, 3), (.15, -.35, .0, .42, 4), (.55, -.38, .05, .36, 5), (-.62, .0, .0, .30, 6)):
        palla(x, y, z, r, s, (1, .8, 1.0), .55, k, 3, False, -.05 - z)
    torre_quadra(.33, .12, .82, .86, 1.45, 20)
    legno, bianco = materiale(tinta("#8a4a22"), 0, .5, sporco=.1), materiale((.93, .92, .88), 0, .6, (.80, .80, .80), (2, 2, 2), .05)

    def barca():
        n = 15
        pp, ff = [], []
        for i in range(n):
            t = i / (n - 1) * 2 - 1
            w = .125 * (1 - abs(t)**2.6) + .004
            for a, q in ((-1, .16 + .05 * t * t), (0, .0 + .05 * t * t), (1, .16 + .05 * t * t)):
                pp.append((t * .42, a * w, q))
        for i in range(n - 1):
            for a in (0, 1):
                ff.append((i * 3 + a, i * 3 + a + 1, i * 3 + a + 4, i * 3 + a + 3))
            ff.append((i * 3, i * 3 + 3, i * 3 + 5, i * 3 + 2))
        mesh(pp, ff, legno)
        tubo([(0, 0, .1), (0, 0, .6), (0, 0, 1.12)], .014, legno)
        lastra([(.03, .24), (.03, 1.08), (.13, .80), (.24, .50), (.33, .24)], -.02, .012, bianco)
        lastra([(-.03, .26), (-.03, .98), (-.15, .62), (-.30, .26)], -.02, .012, bianco)
    gruppo(Matrix.Translation((-.98, -.55, .02)) @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Rotation(math.radians(-4), 4, "Y"), barca)
    scatta("torre_scoglio")


@figura
def buganvillea():
    scena(4)
    r = random.Random(4)
    ramo, foglia = materiale(tinta("#6a4a2c"), 0, .8, sporco=.2), materiale(tinta("#4f7a34"), 0, .5, tinta("#365a24"), (6, 6, 6), .05)
    fucsia = [materiale(tinta(c), 0, .5, tinta(d), (7, 7, 7), .0) for c, d in (("#e0218a", "#b3126a"), ("#f04aa6", "#d02384"), ("#c4157a", "#920c58"))]
    linea = [(-.72, 0, -1.02), (-.50, .05, -.62), (-.42, 0, -.15), (-.12, .04, .32), (.26, 0, .66), (.66, 0, .82)]
    tubo(linea, [.050, .045, .038, .030, .020, .010], ramo)
    tubo([(-.43, 0, -.2), (-.62, .02, .15), (-.60, 0, .55), (-.40, 0, .85)], [.028, .024, .018, .008], ramo)
    tubo([(-.46, 0, -.5), (-.12, .02, -.40), (.16, 0, -.18), (.36, 0, -.20)], [.026, .022, .016, .008], ramo)

    def petalo(c, n, giro, lungo, largo, mat):
        """Foglia a punta, piegata nel mezzo: n = da che parte guarda."""
        q = n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(giro, 4, "Z")
        p = [(0, 0, 0), (.32, .5, .10), (.70, .42, .12), (1, 0, .05), (.70, -.42, .12), (.32, -.5, .10), (.5, 0, .0)]
        o = mesh([(a * lungo, b * largo, d * lungo) for a, b, d in p], [(0, 6, 1), (1, 6, 2), (2, 6, 3), (3, 6, 4), (4, 6, 5), (5, 6, 0)], mat)
        o.matrix_world = Matrix.Translation(c) @ q
    centri = [(-.44, .0), (-.30, .16), (-.10, .36), (.10, .55), (.32, .70), (.58, .80), (-.62, .22), (-.60, .55), (-.40, .84), (-.22, .62), (-.48, .42), (.02, .20), (-.20, -.04),
              (-.52, -.24), (-.20, -.38), (.08, -.24), (.34, -.20), (.20, .36), (.44, .52), (-.02, .74), (.20, .02), (-.36, -.52)]
    for i, (x, z) in enumerate(centri):
        for _ in range(2):
            n = Vector((r.uniform(-.7, .7), -1, r.uniform(-.5, .8))).normalized()
            petalo(Vector((x + r.uniform(-.12, .12), .06, z + r.uniform(-.12, .12))), n, r.uniform(0, 6.28), .26, .20, foglia)
        for j in range(3):
            c = Vector((x + r.uniform(-.085, .085), -.10 - .05 * j, z + r.uniform(-.085, .085)))
            n = Vector((r.uniform(-.5, .5), -1, r.uniform(-.3, .6))).normalized()
            g, mat = r.uniform(0, 6.28), fucsia[(i + j) % 3]
            for k in range(3):
                petalo(c, n, g + k * 2.094, .150, .165, mat)
            palla(*(c + n * .035), .016, materiale((1, .92, .55), sporco=0), fine=1)
    scatta("buganvillea")


@figura
def maschera():
    """La maschera di cartapesta che ride, col cappello da giullare."""
    scena(3, 0)
    carta = lambda c, d=.80: materiale(tinta(c), 0, .55, scuro(tinta(c), d), (3.2, 3.2, 3.2), .10, .45, lucido=.25)
    viso, rosso, blu, giallo, nero = carta("#ffdcae", .90), carta("#d8281e"), carta("#1f62b8"), carta("#f6c21c"), materiale((.022, .014, .012), 0, .6, sporco=0)
    oro = materiale((.86, .52, .12), 1, .28, sporco=.1)
    palla(0, 0, 0, 1, viso, (.60, .42, .74), .035, 2, 5)
    palla(0, -.06, -.60, .19, viso, (1.1, 1, .8), 0)                                                      # il mento
    davanti = lambda x, z: -.42 * math.sqrt(max(.02, 1 - (x / .60)**2 - (z / .74)**2)) - .012
    for s in (-1, 1):
        a = [(s * .245 + .135 * math.cos(math.radians(t)), .020 + .105 * math.sin(math.radians(t))) for t in range(10, 171, 16)]
        tubo([(x, davanti(x, z), z) for x, z in a], [.012 + .030 * math.sin(math.pi * i / 10) for i in range(11)], nero)      # occhi che ridono
        a = [(s * .255 + .150 * math.cos(math.radians(t)), .165 + .10 * math.sin(math.radians(t))) for t in range(20, 161, 14)]
        tubo([(x, davanti(x, z), z) for x, z in a], [.010 + .020 * math.sin(math.pi * i / 10) for i in range(11)], rosso)
        palla(s * .375, -.265, -.135, .125, carta("#f07a62"), (1, .5, 1))                                 # le guance
    palla(0, -.47, -.055, .105, rosso, (.95, 1.35, .95))
    def fessura(larga, su, giu, dy, mat, n=24):
        """Striscia fra due curve che segue la faccia: labbra, bocca, denti."""
        xx = [-larga + 2 * larga * i / n for i in range(n + 1)]
        p = [(x, davanti(x, f(x / larga)) - dy, f(x / larga)) for f in (giu, su) for x in xx]
        mesh(p, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], mat)
    fessura(.405, lambda t: -.175 - .075 * (1 - t * t), lambda t: -.175 - .370 * (1 - t * t)**.72, .006, rosso)
    fessura(.365, lambda t: -.200 - .070 * (1 - t * t), lambda t: -.200 - .300 * (1 - t * t)**.72, .016, nero)
    fessura(.330, lambda t: -.212 - .062 * (1 - t * t), lambda t: -.212 - .145 * (1 - t * t)**.72, .026, materiale((.95, .94, .90), 0, .4, sporco=0))
    # il cappello: una fascia e tre punte che ricadono coi sonagli
    fascia = [(.60 * .97 * math.cos(math.radians(t)), -.44 * math.sin(math.radians(t)) - .01, .34 + .05 * math.sin(math.radians(t))) for t in range(-10, 191, 20)]
    for linea, mat in ((((-.18, 0, .52), (-.42, 0, .86), (-.80, -.02, 1.00), (-1.06, -.05, .72), (-1.10, -.08, .34)), rosso),
                       (((.18, 0, .52), (.42, 0, .86), (.80, -.02, 1.00), (1.06, -.05, .72), (1.10, -.08, .34)), blu),
                       (((0, .06, .50), (0, .06, .86), (.05, .04, 1.18), (.18, .02, 1.42), (.38, .0, 1.46)), giallo)):
        tubo(linea, [.36, .29, .20, .11, .035], mat)
        x, y, z = linea[-1]
        palla(x, y, z - .05, .085, oro)
        lastra([(x - .05, z - .075), (x + .05, z - .075), (x + .05, z - .090), (x - .05, z - .090)], y - .092, .03, nero)
    tubo(fascia, .070, giallo)
    scatta("maschera")


@figura
def trombetta():
    scena(6)
    rosso, giallo, blu, bianco = (materiale(tinta(c), 0, .35, scuro(tinta(c), .85), (3, 3, 3), .06, .15, lucido=.5) for c in ("#d8281e", "#f8c51e", "#2a6fc8", "#f6f1e4"))
    oro = materiale((.86, .52, .12), 1, .25, sporco=.08)

    def corpo():
        prof = [(.055, -1.05), (.075, -.95)] + [(.075 + .33 * (t / 10)**1.7, -.95 + 1.50 * t / 10) for t in range(1, 11)]
        tornito(prof, 40, [rosso, giallo], quale=lambda i, j: (j // 2) % 2, liscio=True)
        tornito([(.405, .55), (.47, .60), (.47, .64), (.36, .60), (.10, .10)], 40, oro, liscio=True)
        tornito([(.0, -1.20), (.075, -1.18), (.085, -1.12), (.05, -1.04)], 24, oro, liscio=True)
    gruppo(Matrix.Rotation(math.radians(-38), 4, "Z") @ Matrix.Rotation(math.radians(52), 4, "Y"), corpo)
    nastro = lambda x0, z0, x1, z1, giri, r, mat, f=0.: tubo([(x0 + (x1 - x0) * t / (giri * 12) + r * math.cos(f + t * math.pi / 6), -.72 + r * .9 * math.sin(f + t * math.pi / 6),
                                                              z0 + (z1 - z0) * t / (giri * 12) + .15 * math.sin(math.pi * t / (giri * 12))) for t in range(giri * 12 + 1)], 0, mat, piatto=.045)
    nastro(.52, .36, .92, -1.0, 5, .125, blu)
    nastro(.36, .52, -.62, .92, 4, .105, rosso, 1.)
    nastro(.42, .26, .26, -.98, 4, .105, giallo, 2.)
    scatta("trombetta")


@figura
def chiesetta():
    """Santa Maria della Croce a Casaranello: facciata a capanna bassa, cupola schiacciata."""
    scena(16, 26)
    m, c = muratura(PIETRA, PIETRA2, .22, .11), materiale(scuro(PIETRA, .97), 0, .8, sporco=.25)
    buio, tegole = materiale((.05, .035, .028), 0, .9, sporco=0), materiale(tinta("#c79a62"), 0, .8, tinta("#a87848"), (8, 8, 8), .3, .3)

    def capanna(x0, x1, y0, y1, h, alto, mat):
        """Corpo col tetto a due falde, colmo lungo y."""
        xm = (x0 + x1) / 2
        p = [(x0, y0, 0), (x1, y0, 0), (x1, y0, h), (xm, y0, h + alto), (x0, y0, h)]
        p += [(a, y1, q) for a, b, q in p]
        mesh(p, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (4, 9, 5, 0)], mat)
        g = .07
        for a, b in (((x0 - g, h - g * alto / (xm - x0)), (xm, h + alto)), ((xm, h + alto), (x1 + g, h - g * alto / (x1 - xm)))):
            mesh([(a[0], y0 - g, a[1]), (b[0], y0 - g, b[1]), (b[0], y1 + g, b[1]), (a[0], y1 + g, a[1])] + [(a[0], y0 - g, a[1] + .06), (b[0], y0 - g, b[1] + .06), (b[0], y1 + g, b[1] + .06), (a[0], y1 + g, a[1] + .06)],
                 [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], tegole)
    capanna(-.48, .48, -1.05, 1.05, .86, .30, m)                                                           # la navata
    scatola(-.72, 0, 0, .50, 1.90, .56, m)
    scatola(.72, 0, 0, .50, 1.90, .56, m)
    for s in (-1, 1):
        scatola(s * .73, 0, .56, .60, 2.0, .06, tegole)
    tornito([(.50, 0), (.50, .34)], 8, m, 0, .42, .98, 22.5, liscio=False)                                 # il tamburo e la cupola
    tornito([(.56, 0), (.56, .06), (.40, .20), (.20, .29), (.03, .33)], 8, tegole, 0, .42, 1.32, 22.5, liscio=False)
    palla(0, .42, 1.70, .05, c)
    scatola(0, -1.06, 0, .30, .05, .48, c)
    scatola(0, -1.08, 0, .21, .05, .42, buio)
    tornito([(.15, 0), (.15, .05)], 24, c, 0, 0, 0, liscio=False).matrix_world = Matrix.Translation((0, -1.05, .76)) @ Matrix.Rotation(math.radians(90), 4, "X")
    tornito([(.105, 0), (.105, .06)], 24, buio, 0, 0, 0, liscio=False).matrix_world = Matrix.Translation((0, -1.05, .76)) @ Matrix.Rotation(math.radians(90), 4, "X")
    prato = materiale(tinta("#7f9a4a"), 0, .9, tinta("#5f7a34"), (6, 6, 6), .2, .4)
    tornito([(1.55, -.10), (1.55, -.02), (1.48, .0)], 40, prato, 0, 0, -.0, storto=lambda v: Vector((v.x, v.y * 1.05, v.z)))
    for x, y, h in ((-1.14, -.70, .42), (1.20, -.35, .52), (1.12, -.90, .34)):
        palla(x, y, h * .55, h * .48, materiale(tinta("#5c7f34"), 0, .8, tinta("#3f5f22"), (9, 9, 9), .1, .5), (1, 1, 1.1), .35, int(h * 100), 3, False)
    scatta("chiesetta")


@figura
def faro_scacchi():
    """Il faro di Torre San Giovanni: ottagono largo a scacchi bianchi e neri, lanterna in cima."""
    scena(11)
    nero, bianco = materiale((.030, .030, .034), 0, .5, sporco=.10), materiale((.90, .89, .85), 0, .6, sporco=.28)
    rame, vetro = materiale(tinta("#c0713a"), .9, .35, tinta("#8f4c22"), (6, 6, 6), .15), materiale(tinta("#ffd877"), 0, .1, sporco=0, acceso=1.6)
    n = 6
    prof = [(.98 - .17 * i / n, 1.62 * i / n) for i in range(n + 1)]
    lati = 8
    pp, ff, qq = [], [], []                                                                                # ogni faccia divisa in due scacchi
    for r, q in prof:
        for i in range(lati):
            a, b = (math.radians(22.5 + 45 * (i + d) + 6) for d in (0, 1))
            A, B = Vector((r * math.cos(a), r * math.sin(a), q)), Vector((r * math.cos(b), r * math.sin(b), q))
            pp += [A, (A + B) / 2]
    w = lati * 2
    for j in range(n):
        for i in range(w):
            ff.append((j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i))
            qq.append((i + j) % 2)
    mesh(pp, ff, [bianco, nero], qq)
    c = materiale((.88, .84, .74), 0, .7, sporco=.3)
    tornito([(.86, 0), (.96, .08), (.96, .17), (.60, .17)], 8, c, 0, 0, 1.62, 28.5, liscio=False)
    for i in range(8):
        a = math.radians(28.5 + 45 * i)
        b = a + math.radians(45)
        for t in (0, .5):
            p = Vector((math.cos(a), math.sin(a), 0)) * (1 - t) + Vector((math.cos(b), math.sin(b), 0)) * t
            tubo([p * .90 + Vector((0, 0, 1.78)), p * .90 + Vector((0, 0, 1.88)), p * .90 + Vector((0, 0, 1.99))], .017, nero)
    tubo([(.90 * math.cos(t * math.pi / 16), .90 * math.sin(t * math.pi / 16), 1.99) for t in range(32)], .020, nero, chiuso=True)
    tornito([(.40, 0), (.40, .24), (.34, .26)], 8, bianco, 0, 0, 1.78, 28.5, liscio=False)
    tornito([(.29, 0), (.29, .34)], 8, vetro, 0, 0, 2.02, 28.5, liscio=False)
    for i in range(8):
        a = math.radians(28.5 + 45 * i)
        tubo([(.30 * math.cos(a), .30 * math.sin(a), q) for q in (2.02, 2.2, 2.38)], .020, rame)
    tornito([(.38, 0), (.36, .05), (.28, .16), (.13, .25), (.045, .28), (.045, .34)], 16, rame, 0, 0, 2.36, liscio=True)
    palla(0, 0, 2.74, .065, rame)
    for x, y, r, k in ((-.85, -.45, .30, 1), (-.35, -.85, .26, 2), (.25, -.92, .30, 3), (.80, -.55, .28, 4), (1.02, .0, .24, 5), (-1.05, .0, .22, 6)):
        palla(x, y, .0, r, scoglio("#b9a27c"), (1.2, 1, .75), .5, k, 2, False, -.06)
    scatta("faro_scacchi")


@figura
def ombrellone():
    scena(8)
    giallo, bianco = materiale(tinta("#ffc61a"), 0, .6, scuro(tinta("#ffc61a"), .9), (3, 3, 3), .04), materiale((.95, .94, .90), 0, .6, sporco=.04)
    legno = materiale(tinta("#b98a52"), 0, .5, sporco=.1)
    sabbia = materiale(tinta("#e8cd94"), 0, .95, tinta("#d3b272"), (8, 8, 8), .1, .5)

    def fai():
        n, sp = 48, 12
        prof = [(1.10, 1.38), (1.02, 1.56), (.84, 1.76), (.58, 1.92), (.30, 2.02), (.02, 2.06)]
        onda = lambda v: Vector((v.x, v.y, v.z + (.05 * abs(math.sin(math.atan2(v.y, v.x) * sp / 2)) if v.z < 1.40 else 0)))
        tornito(prof, n, [giallo, bianco], quale=lambda i, j: (i * sp // n) % 2, liscio=True, storto=onda)
        tubo([(0, 0, -.1), (0, 0, 1), (0, 0, 2.05)], .040, legno)
        palla(0, 0, 2.11, .062, giallo)
    gruppo(Matrix.Translation((.10, 0, .02)) @ Matrix.Rotation(math.radians(14), 4, "Y"), fai)
    palla(.10, 0, -.02, .62, sabbia, (1.35, 1, .30), .12, 3, 4, True, -.05)
    rosso = materiale(tinta("#d8432e"), 0, .5, sporco=0)
    palla(.98, -.35, .16, .20, bianco)                                                                      # il pallone
    for g in (0, 60, 120):
        a = math.radians(g + 20)
        tubo([(.98 + .203 * math.cos(t * math.pi / 12) * math.cos(a), -.35 + .203 * math.cos(t * math.pi / 12) * math.sin(a), .16 + .203 * math.sin(t * math.pi / 12)) for t in range(24)], .020, rosso, chiuso=True)
    scatta("ombrellone")


@figura
def sacco_sale():
    scena(20)
    iuta = materiale(tinta("#b98d55"), 0, .95, tinta("#8f6735"), (60, 60, 14), .3, .9)
    sale = materiale((.93, .95, .97), 0, .5, (.78, .83, .88), (14, 14, 14), 0, .8)
    molle = lambda v: Vector((v.x * (1 + .07 * math.sin(3 * math.atan2(v.y, v.x) + v.z * 3)), v.y * (1 + .05 * math.cos(2 * math.atan2(v.y, v.x))), v.z + .03 * math.sin(2 * math.atan2(v.y, v.x) + 1)))
    tornito([(.55, 0), (.72, .05), (.80, .22), (.80, .48), (.72, .78), (.63, 1.0), (.62, 1.12)], 48, iuta, storto=molle)
    for k, (r, q, g) in enumerate(((.665, 1.10, .085), (.70, 1.03, .070))):
        p = [molle(Vector((r * math.cos(t * math.pi / 14), r * math.sin(t * math.pi / 14), q))) for t in range(28)]
        tubo([tuple(v) for v in p], g, iuta, chiuso=True)
    palla(0, 0, 1.08, .60, sale, (1, 1, .52), .16, 5, 5, False)
    r = random.Random(3)
    for i in range(70):                                                                                       # i grani grossi, sopra e caduti a terra
        a, d = r.uniform(0, 6.28), r.random()**.6
        if i < 44:
            x, y, z = .52 * d * math.cos(a), .52 * d * math.sin(a), 1.08 + .30 * math.sqrt(max(0, 1 - d * d * .8))
        else:
            a = r.uniform(4.0, 5.45)
            x, y, z = (.86 + .30 * d) * math.cos(a), (.86 + .22 * d) * math.sin(a), .02
        o = scatola(0, 0, -.035, .075, .075, .07, sale)
        o.matrix_world = Matrix.Translation((x, y, z + .02)) @ Matrix.Rotation(r.uniform(0, 3), 4, Vector((r.random(), r.random(), r.random())).normalized()) @ Matrix.Scale(r.uniform(.7, 1.3), 4)
    for i in range(9):                                                                                        # la cucitura
        a = math.radians(238 + 0 * i)
        q = .16 + .095 * i
        rr = .80 if q < .5 else .80 - .16 * (q - .5) / .5
        v = molle(Vector((rr * math.cos(a), rr * math.sin(a), q))) * 1.012
        tubo([(v.x - .055, v.y + .02, v.z), (v.x, v.y - .015, v.z + .012), (v.x + .055, v.y - .025, v.z + .03)], .013, materiale(tinta("#5f4020"), 0, .9, sporco=0))
    scatta("sacco_sale")


@figura
def lanterna():
    scena(9)
    ferro = materiale((.10, .095, .10), .7, .45, (.16, .12, .09), (6, 6, 6), .25, .3)
    luce, fiamma = materiale(tinta("#ffb63a"), 0, .2, sporco=0, acceso=1.5), materiale(tinta("#fff0b0"), sporco=0, acceso=4)
    tornito([(.40, 0), (.42, .04), (.42, .12), (.32, .18), (.30, .30), (.36, .34), (.36, .40)], 32, ferro, z=.42)
    tornito([(.25, 0), (.33, .16), (.345, .32), (.30, .50), (.22, .62)], 32, luce, z=.82)
    lastra([(.0, 1.38), (.055, 1.24), (.085, 1.10), (.06, .98), (0, .94), (-.06, .98), (-.085, 1.10), (-.045, 1.26)], -.36, .015, fiamma)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        tubo([(q * math.cos(a), q * math.sin(a), z) for q, z in ((.36, .80), (.385, .98), (.385, 1.18), (.30, 1.46))], .020, ferro)
    for q, z in ((.392, 1.02), (.385, 1.20)):
        tubo([(q * math.cos(t * math.pi / 12), q * math.sin(t * math.pi / 12), z) for t in range(24)], .016, ferro, chiuso=True)
    tornito([(.34, 0), (.34, .05), (.24, .12), (.20, .22), (.26, .25), (.22, .33), (.08, .40), (.03, .42)], 32, ferro, z=1.44)
    tubo([(-.40, 0, .88), (-.58, 0, 1.15), (-.56, 0, 1.65), (-.30, 0, 2.08), (0, 0, 2.18), (.30, 0, 2.08), (.56, 0, 1.65), (.58, 0, 1.15), (.40, 0, .88)], .024, ferro)
    s = scoglio("#8c8a88")
    for x, y, r, k in ((0, .05, .72, 1), (-.62, -.02, .42, 2), (.62, .0, .46, 3), (.15, -.38, .36, 4), (-.35, -.34, .30, 5)):
        palla(x, y, .05, r, s, (1, .85, .56), .45, k, 3, False, -.05)
    scatta("lanterna")


def ottone():
    return materiale(tinta("#f0b83c"), .82, .20, tinta("#c98a22"), (2, 2, 2), .10, .05)


@figura
def grancassa():
    """La grancassa della banda: cerchi rossi, fusto blu, tiranti d'ottone e la mazza appoggiata davanti."""
    scena(8)
    blu, rosso, oro = materiale(tinta("#1f3f8f"), .1, .35, tinta("#183070"), (3, 3, 3), .1, .1), materiale(tinta("#c02a22"), .1, .3, sporco=.05), ottone()
    pelle, rosone = materiale(tinta("#f6e8c8"), 0, .6, tinta("#dcc392"), (2, 2, 2), .25, .1), materiale(tinta("#2450a8"), 0, .5, sporco=0)

    def cassa():
        tornito([(.94, 0), (.94, .62)], 64, blu)
        for q in (-.03, .51):
            tornito([(.97, 0), (1.03, .02), (1.03, .12), (.97, .14)], 64, rosso, z=q)
        tornito([(.90, 0), (.90, .012)], 64, pelle, z=.645)
        for i in range(10):
            a = math.radians(18 + 36 * i)
            c, s = math.cos(a), math.sin(a)
            tubo([(1.06 * c, 1.06 * s, z) for z in (-.02, .2, .45, .68)], .022, oro)
            palla(1.06 * c, 1.06 * s, .69, .045, oro)
        punti = [((.50 if k % 2 == 0 else .25) * math.cos(math.radians(90 + 22.5 * k)), (.50 if k % 2 == 0 else .25) * math.sin(math.radians(90 + 22.5 * k))) for k in range(16)]
        mesh([(a, b, .660) for a, b in punti] + [(0, 0, .690)], [(i, (i + 1) % 16, 16) for i in range(16)], rosone)
        tornito([(.13, 0), (.13, .03), (.09, .05)], 28, oro, z=.668)
    gruppo(Matrix.Rotation(math.radians(-33), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"), cassa)
    legno = materiale(tinta("#b9793a"), 0, .5, tinta("#8a5424"), (3, 3, 9), .2, .1)
    tubo([(-.92, -1.05, -1.02), (-.45, -1.05, -.72), (.02, -1.05, -.42)], .040, legno)
    palla(.15, -1.05, -.33, .19, materiale(tinta("#fbf3e2"), 0, .95, tinta("#d9ccb0"), (9, 9, 9), .3, .6), (1.15, 1, 1))
    scatta("grancassa")


@figura
def cornetta():
    """La cornetta della banda, d'ottone, che suona verso l'alto; un garofano rosso (la Madonna del Garofano) infilato fra i tubi."""
    scena(6)
    oro, dentro, perla = ottone(), materiale(tinta("#8a5a14"), .6, .4, sporco=.1), materiale(tinta("#fbf6ea"), 0, .2, sporco=0)

    def garofano():
        verde, rosso = materiale(tinta("#5d7f3a"), 0, .6, tinta("#43602a"), (5, 5, 5), .2, .1), materiale(tinta("#d3242c"), 0, .55, tinta("#9d141d"), (6, 6, 6), .25, .2)
        tubo([(0, 0, -.95), (.04, 0, -.45), (0, 0, 0)], .026, verde)
        tornito([(.03, -.16), (.075, -.10), (.085, .02), (.10, .08)], 20, verde)
        for giro, (r, z, n) in enumerate(((.31, .10, 11), (.23, .19, 9), (.13, .26, 6))):
            for i in range(n):
                a = 2 * math.pi * (i + .5 * giro) / n
                palla(r * .62 * math.cos(a), r * .62 * math.sin(a), z, r * .52, rosso, (1, 1, .55), .5, giro * 20 + i, 3)
        for x, z, g in ((.13, -.55, 1), (-.13, -.70, -1)):
            tubo([(0, 0, z), (x * .8, -.01, z + .12), (x * 1.6, -.02, z + .34 * abs(g))], [.022, .034, .004], verde)

    def tromba():
        alto, basso = .30, -.26
        campana = [(.075, 0), (.080, .35), (.095, .62), (.125, .84), (.18, 1.02), (.27, 1.15), (.40, 1.24), (.52, 1.285), (.535, 1.30), (.52, 1.305), (.38, 1.255), (.24, 1.16), (.10, .95)]
        gruppo(Matrix.Translation((.55, .10, alto)) @ Matrix.Rotation(math.radians(90), 4, "Y"),
               lambda: tornito(campana, 56, [oro, dentro], quale=lambda i, j: 1 if j > 9 else 0, liscio=True))
        tubo([(.60, .10, alto), (.2, .10, alto), (-.55, .10, alto), (-.95, .10, alto), (-1.10, .10, .02), (-.95, .10, basso), (-.6, .10, basso), (-.22, .10, basso)], .070, oro)
        tubo([(-1.42, -.10, alto), (-.6, -.10, alto), (.40, -.10, alto), (.80, -.10, alto), (.95, -.10, .02), (.80, -.10, basso), (.5, -.10, basso), (.20, -.10, basso)], .055, oro)
        gruppo(Matrix.Translation((-1.40, -.10, alto)) @ Matrix.Rotation(math.radians(-90), 4, "Y"),
               lambda: tornito([(.045, 0), (.055, .10), (.10, .20), (.115, .25), (.09, .26)], 28, oro))
        for i in (-1, 0, 1):
            x = .24 * i
            tornito([(.07, -.50), (.105, -.46), (.105, -.38), (.095, -.37), (.095, .36), (.11, .37), (.11, .44), (.07, .47), (.028, .48), (.028, .62)], 28, oro, x=x)
            tornito([(.07, 0), (.075, .02), (.06, .05)], 24, perla, x=x, z=.62)
        tubo([(.36, -.16, alto + .06), (.48, -.17, alto + .20), (.62, -.16, alto + .06)], .022, oro)
    gruppo(Matrix.Rotation(math.radians(-24), 4, "Z") @ Matrix.Rotation(math.radians(-27), 4, "Y"), tromba)
    gruppo(Matrix.Translation((-.46, -.34, .62)) @ Matrix.Rotation(math.radians(-24), 4, "Y"), garofano)
    scatta("cornetta")


@figura
def mazzesorde():
    """Un ciuffo di mazzesorde (le "salsicce" marroni della palude) coi piedi nell'acqua del canale."""
    scena(9)
    gambo, foglia, foglia2 = (materiale(tinta(a), 0, .6, tinta(b), (4, 4, 9), .2, .1) for a, b in (("#a9a24a", "#7d7a32"), ("#7f9a3c", "#5d7a2c"), ("#a8b552", "#7f9036")))
    velluto = materiale(tinta("#8a4b22"), 0, .95, tinta("#5e2f13"), (14, 14, 14), .3, .4)
    pozza(1.02, .55, seme=4)
    for x, y, h, dx, g in ((-.10, .02, 2.55, -.10, 1.0), (.30, .12, 2.15, .26, .9), (-.46, .10, 1.92, -.34, .88), (.06, -.18, 1.62, .10, .80)):
        cima = Vector((x + dx, y, h))
        p = [Vector((x, y, 0)).lerp(cima, k / 6) + Vector((-dx * .35 * math.sin(math.pi * k / 6), 0, 0)) for k in range(7)]
        tubo([tuple(q) for q in p], .030, gambo)
        d = (p[-1] - p[-2]).normalized()
        tubo([tuple(cima + d * z) for z in (-.02, .04, .10, .50 * g, .56 * g, .60 * g)], [.05, .115, .135, .135, .105, .035], velluto)
        tubo([tuple(cima + d * z) for z in (.58 * g, .84 * g)], [.030, .008], gambo)
    for x, y, h, dx, m in ((-.30, -.10, 1.75, -.62, foglia), (.18, -.16, 1.95, .52, foglia), (-.02, .16, 2.35, .16, foglia2), (.42, 0, 1.35, .60, foglia2),
                           (-.55, .02, 1.25, -.50, foglia2), (-.18, .14, 2.20, -.34, foglia2), (.02, -.26, 1.15, -.20, foglia), (.26, -.24, 1.05, .30, foglia)):
        q = []                                                                           # una lama che si piega in fuori: larga di fronte, sottile di lato
        for k in range(11):
            u = k / 10
            q.append((x + dx * u * u, y, h * (u - .16 * u ** 4), .080 * (1 - u ** 3) + .004))
        mesh([(a + s * l, b + p, c) for a, b, c, l in q for s, p in ((-1, 0), (0, -.022), (1, 0), (0, .022))],
             [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(10) for i in range(4)], m)
    scatta("mazzesorde")


@figura
def folaga():
    """La folaga di Acquatina: nera e tonda, becco e fronte bianchi, occhio rosso, a galla nel canale."""
    scena(9, 0)
    nero, grigio = materiale(tinta("#3a4048"), 0, .55, tinta("#23272e"), (3, 3, 3), .2, .15), materiale(tinta("#5b636d"), 0, .6, tinta("#3c434c"), (3, 3, 3), .2, .15)
    bianco, rosso, buio = materiale(tinta("#fbf5e6"), 0, .3, sporco=.02), materiale(tinta("#d8281e"), 0, .15, sporco=0), materiale(tinta("#0c0c0e"), 0, .1, sporco=0)
    pozza(1.55, .72, z=-.02, seme=2)
    palla(.10, 0, .42, .80, nero, (1.22, .78, .66), schiaccia=None)
    palla(.30, -.40, .52, .52, grigio, (1.35, .42, .66))                                 # l'ala chiusa
    palla(.92, 0, .66, .30, nero, (1.35, .75, .62))                                      # la coda all'insù
    tubo([(-.55, 0, .55), (-.72, 0, .85), (-.74, 0, 1.15), (-.74, 0, 1.32)], [.36, .27, .23, .24], nero)
    palla(-.78, 0, 1.40, .34, nero, (1.08, .92, .96))
    tubo([(-1.00, 0, 1.36), (-1.20, 0, 1.31), (-1.42, 0, 1.23)], [.135, .095, .015], bianco)
    palla(-1.035, 0, 1.47, .165, bianco, (.62, .70, 1.25))                                # lo scudo bianco sulla fronte
    palla(-.90, -.285, 1.46, .066, rosso)
    palla(-.915, -.338, 1.463, .032, buio)
    palla(-.935, -.362, 1.485, .012, bianco)
    scatta("folaga")


@figura
def bombardiere():
    """Il quadrimotore del campo d'aviazione di San Pancrazio (1943-45), senza insegne: verde oliva, pancia lucida, code gialle."""
    scena(26, -34)
    oliva, lamiera = materiale(tinta("#7f8747"), .1, .55, tinta("#626a35"), (4, 4, 4), .25, .3), materiale(tinta("#c9ced2"), .7, .32, tinta("#9da4aa"), (3, 3, 3), .2, .1)
    giallo, nero = materiale(tinta("#f4b92c"), 0, .45, tinta("#cf8f16"), (3, 3, 3), .2, .2), materiale(tinta("#2a2c2e"), .2, .4, sporco=0)
    vetro = materiale(tinta("#8fd0e8"), 0, .08, tinta("#5aa3c4"), (2, 2, 2), 0, 0, lucido=.8)
    tubo([(-1.50, 0, .02), (-1.30, 0, .02), (-.80, 0, .04), (0, 0, .05), (.80, 0, .08), (1.35, 0, .15), (1.72, 0, .20)], [.15, .27, .335, .345, .29, .18, .09], oliva)
    palla(-1.46, 0, .02, .235, vetro, (1.05, .98, .98))                                  # il muso a vetri
    palla(-.92, 0, .30, .20, vetro, (1.35, .85, .75))                                    # la cabina

    def ala(x0, x1, corda, punta, mezza, z, su, spesso, mat):
        for s in (-1, 1):
            q = [(x0, 0, z), (x1, 0, z), (x1 - (corda - punta) * .35, s * mezza, z + su), (x0 + (corda - punta) * .65, s * mezza, z + su)]
            pp = [(a, b, c + k * spesso * (1 if i < 2 else .45)) for k in (-.5, .5) for i, (a, b, c) in enumerate(q)]
            f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
            mesh(pp, f if s < 0 else [g[::-1] for g in f], mat)
    ala(-.52, .22, .74, .36, 2.05, .27, .10, .12, oliva)
    ala(1.18, 1.62, .44, .34, .74, .24, .0, .06, oliva)
    for s in (-1, 1):                                                                    # le due code tonde
        pp = [(1.42 + .33 * math.cos(a), .24 + .02 + .40 * math.sin(a)) for a in [2 * math.pi * i / 28 for i in range(28)]]
        lastra(pp, s * .74 - .03, .06, giallo)
        for y in (.66, 1.24):
            z = .27 + .10 * y / 2.05 - .03
            tubo([(-.98, s * y, z), (-.90, s * y, z), (-.55, s * y, z), (-.05, s * y, z)], [.15, .175, .165, .05], lamiera)
            palla(-1.03, s * y, z, .075, giallo, (1.3, 1, 1))
            for i in range(3):
                a = math.radians(24 + 120 * i + 31 * y)
                for r0, r1, m in ((.05, .31, nero), (.31, .38, giallo)):
                    u, v = (math.cos(a), math.sin(a)), (-math.sin(a) * .035, math.cos(a) * .035)
                    p = [(s * y + u[0] * r + k * v[0], z + u[1] * r + k * v[1]) for r, k in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]
                    q = [(-1.06, a_, b_) for a_, b_ in p] + [(-1.035, a_, b_) for a_, b_ in p]
                    mesh(q, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)
    tubo([(.60, 0, .075), (.66, 0, .078), (.72, 0, .08), (.78, 0, .082)], [.322, .320, .316, .310], giallo)
    scatta("bombardiere")


@figura
def focara():
    """La focara di Sant'Antonio alla Macchia, il 17 gennaio: fascine di vite e sarmenti accatastate, con la fiamma in cima."""
    scena(10)
    r = random.Random(7)
    legni = [materiale(tinta(c), 0, .95, tinta(d), (8, 8, 8), .3, .5) for c, d in (("#8a5a30", "#5e3a1c"), ("#a87342", "#79502a"), ("#6d4524", "#4a2d15"))]
    for giro, (q, z, n) in enumerate(((.98, .16, 22), (.84, .42, 19), (.68, .68, 16), (.50, .92, 12), (.32, 1.12, 8))):
        for i in range(n):                                                               # le fascine, a corona, un po' storte
            a = 2 * math.pi * (i + .5 * (giro % 2)) / n
            c, s = math.cos(a), math.sin(a)
            g, h = r.uniform(-.10, .10), r.uniform(.24, .33)
            p = [(q * k * c - g * s * e, q * k * s + g * c * e, z + h * e) for k, e in ((1.07, -.55), (1.0, 0), (.80, .6))]
            tubo(p, [.075, .085, .06], legni[r.randrange(3)])
    tornito([(.86, 0), (.80, .5), (.45, 1.0), (.1, 1.3)], 24, legni[2])
    rosso, arancio, oro, bianco = (materiale(tinta(c), 0, .6, sporco=0, acceso=e) for c, e in (("#e0331a", .75), ("#ff7a14", 1.0), ("#ffc02e", 1.25), ("#fff2b8", 1.6)))

    def fiamma(x, z, larga, alta, y, mat, piega=0.):
        su = [(.50, 0), (.56, .16), (.47, .36), (.30, .55), (.17, .74), (.03, 1.0)]
        giu = [(-.10, .72), (-.20, .56), (-.38, .40), (-.55, .20), (-.50, 0)]
        p = (su + giu)[::-1]
        for _ in range(2):                                                               # gli spigoli si arrotondano, la punta resta
            p = [q for i, v in enumerate(p) for u in (p[(i + 1) % len(p)],)
                 for q in ((v,) if v[1] == 1 else ((.75 * v[0] + .25 * u[0], .75 * v[1] + .25 * u[1]),)) + (() if u[1] == 1 else ((.25 * v[0] + .75 * u[0], .25 * v[1] + .75 * u[1]),))]
        lastra([(x + larga * a + piega * b * b, z + alta * b) for a, b in p], y, .03, mat)
    fiamma(-.52, .70, .62, 1.05, -.66, rosso, -.16)
    fiamma(.55, .66, .62, 1.12, -.66, rosso, .18)
    fiamma(0, .70, 1.10, 1.95, -.70, rosso, .06)
    fiamma(-.30, .66, .50, .98, -.76, arancio, -.10)
    fiamma(.34, .64, .50, 1.00, -.76, arancio, .12)
    fiamma(.02, .64, .72, 1.42, -.80, arancio, .05)
    fiamma(-.03, .62, .52, 1.00, -.86, oro, .03)
    fiamma(.0, .62, .28, .62, -.92, bianco)
    for x, z, k in ((-.62, 2.05, .055), (.60, 2.12, .045), (.34, 2.48, .05), (-.30, 2.42, .04)):   # le faville
        palla(x, -.7, z, k, oro)
    for x, y, k, s in ((-.95, -.45, .17, 1), (.98, -.42, .19, 2), (-.55, -.86, .15, 3), (.50, -.90, .16, 4), (0, -1.0, .13, 5)):
        palla(x, y, .02, k, scoglio("#b9a988"), (1.2, 1, .8), .3, s, 3, False, -.05)
    scatta("focara")


if __name__ == "__main__":
    os.makedirs(USCITA, exist_ok=True)
    chieste = [a for a in sys.argv[sys.argv.index("--") + 1:] if not a.startswith("--")] if "--" in sys.argv else []
    for nome in chieste or FIGURE:
        FIGURE[nome]()
