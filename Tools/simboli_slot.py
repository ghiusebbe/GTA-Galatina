"""
I sei simboli della slot "La Taranta d'Oro", in 3D: limone, campana, pasticciotto, tamburello, taranta e il sette.

    blender -b -t 2 --python Tools/simboli_slot.py -- [--prova <cartella>] [simbolo...]

Scrive Tools/sorgenti/slot/simbolo_<nome>.png (512 px, fondo trasparente); con --prova li fa piccoli in un'altra cartella.
Il foglio dei rulli e i vetri della macchina li compone poi Tools/genera_slot.py.
Il limone è il modello "Lemon" di Poly Haven (CC0); il resto è fatto qui.
"""
import bpy, math, os, random, sys
from mathutils import Vector, Matrix

QUI = os.path.dirname(os.path.abspath(__file__))
argomenti = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROVA = None
if "--prova" in argomenti:
    i = argomenti.index("--prova")
    PROVA = argomenti[i + 1]
    del argomenti[i:i + 2]
USCITA = PROVA or os.path.join(QUI, "sorgenti", "slot")
SIMBOLI = ["limone", "campana", "pasticciotto", "tamburello", "taranta", "sette"]


# ------------------------------------------------------------------ attrezzi

def materiale(nome, colore, ruvido=0.4, metallo=0.0, vernice=0.0, sotto=0.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in colore], 1)
    b.inputs["Roughness"].default_value = ruvido
    b.inputs["Metallic"].default_value = metallo
    b.inputs["Coat Weight"].default_value = vernice
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Subsurface Weight"].default_value = sotto
    b.inputs["Subsurface Radius"].default_value = (0.1, 0.05, 0.02)
    return m


def macchie(m, colori, scala, rilievo=0.0, contrasto=(0.35, 0.7), dettaglio=6.0, altezza=None):
    """Colore a macchie (e volendo il rilievo) su un materiale. altezza=(z0, z1): i colori seguono l'altezza, mossi dal rumore."""
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    coord = n.new("ShaderNodeTexCoord")
    rumore = n.new("ShaderNodeTexNoise")
    rumore.inputs["Scale"].default_value = scala
    rumore.inputs["Detail"].default_value = dettaglio
    l.new(coord.outputs["Object"], rumore.inputs["Vector"])
    fattore = rumore.outputs["Fac"]
    if altezza:
        sep = n.new("ShaderNodeSeparateXYZ")
        l.new(coord.outputs["Object"], sep.inputs[0])
        mappa = n.new("ShaderNodeMapRange")
        mappa.inputs["From Min"].default_value, mappa.inputs["From Max"].default_value = altezza
        l.new(sep.outputs["Z"], mappa.inputs["Value"])
        somma = n.new("ShaderNodeMath")
        somma.operation = "MULTIPLY_ADD"
        somma.inputs[1].default_value = 0.6
        l.new(fattore, somma.inputs[0])
        sposta = n.new("ShaderNodeMath")
        sposta.operation = "SUBTRACT"
        sposta.inputs[1].default_value = 0.3
        l.new(mappa.outputs[0], sposta.inputs[0])
        l.new(sposta.outputs[0], somma.inputs[2])
        fattore = somma.outputs[0]
    rampa = n.new("ShaderNodeValToRGB")
    e = rampa.color_ramp.elements
    while len(e) < len(colori):
        e.new(0.5)
    for i, c in enumerate(colori):
        e[i].position = contrasto[0] + (contrasto[1] - contrasto[0]) * i / (len(colori) - 1)
        e[i].color = (*[x ** 2.2 for x in c], 1)
    l.new(fattore, rampa.inputs["Fac"])
    l.new(rampa.outputs["Color"], b.inputs["Base Color"])
    if rilievo:
        bump = n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = rilievo
        bump.inputs["Distance"].default_value = 0.05
        l.new(rumore.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def oggetto(nome, vertici, facce, mat, liscio=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(vertici, [], facce)
    me.update()
    me.materials.append(mat)
    if liscio:
        me.shade_smooth()
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tornito(nome, profilo, mat, giri=96, sx=1.0, sy=1.0):
    """profilo: [(raggio, z)...]"""
    v, f = [], []
    for r, z in profilo:
        for i in range(giri):
            a = 2 * math.pi * i / giri
            v.append((r * math.cos(a) * sx, r * math.sin(a) * sy, z))
    for k in range(len(profilo) - 1):
        for i in range(giri):
            j = (i + 1) % giri
            f.append((k * giri + i, k * giri + j, (k + 1) * giri + j, (k + 1) * giri + i))
    return oggetto(nome, v, f, mat)


def curva(nome, punti, raggi, mat, lati=12):
    cu = bpy.data.curves.new(nome, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = lati // 4
    cu.use_fill_caps = True
    s = cu.splines.new("NURBS")
    s.points.add(len(punti) - 1)
    for p, q, r in zip(s.points, punti, raggi):
        p.co = (*q, 1)
        p.radius = r
    s.use_endpoint_u = True
    s.order_u = min(4, len(punti))
    s.resolution_u = 12
    cu.materials.append(mat)
    o = bpy.data.objects.new(nome, cu)
    bpy.context.scene.collection.objects.link(o)
    return o


def palla(nome, centro, raggi, mat, giro=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    o = bpy.context.object
    o.name = nome
    o.scale = raggi
    o.rotation_euler = giro
    o.location = centro
    o.data.materials.append(mat)
    o.data.shade_smooth()
    return o


def foglia(centro, giro, lunga, larga, mat):
    v, f, n = [], [], 14
    for i in range(n + 1):
        t = i / n
        w = larga * math.sin(math.pi * t ** 0.8) * 0.5 + 0.004
        piega = -0.16 * lunga * (t - 0.5) ** 2 * 4
        for s in (-1, 0, 1):
            v.append((s * w, t * lunga, piega + (0.18 * w if s else 0)))
    for i in range(n):
        for k in range(2):
            a = i * 3 + k
            f.append((a, a + 1, a + 4, a + 3))
    o = oggetto("foglia", v, f, mat)
    o.location = centro
    o.rotation_euler = giro
    m = o.modifiers.new("s", "SOLIDIFY")
    m.thickness = 0.012
    o.modifiers.new("l", "SUBSURF").render_levels = 2
    return o


# ------------------------------------------------------------------ i simboli (circa due metri, attorno allo zero, visti da -y)

def limone():
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(QUI, "ref_models", "polyhaven", "lemon", "model.gltf"))
    nuovi = [o for o in bpy.data.objects if o not in prima and o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in nuovi for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    centro, k = (mn + mx) / 2, 1.95 / max(mx - mn)
    lungo = max(range(3), key=lambda i: (mx - mn)[i])
    verso = {0: Matrix.Identity(4), 1: Matrix.Rotation(-math.pi / 2, 4, "Z"), 2: Matrix.Rotation(math.pi / 2, 4, "Y")}[lungo]
    gira = Matrix.Rotation(math.radians(24), 4, "Y") @ Matrix.Rotation(math.radians(18), 4, "Z")
    for o in nuovi:
        o.matrix_world = Matrix.Translation((0.05, 0, -0.12)) @ gira @ Matrix.Scale(k, 4) @ verso @ Matrix.Translation(-centro) @ o.matrix_world
        for m in o.data.materials:
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Coat Weight"].default_value = 0.35
            ing = b.inputs["Base Color"]
            if ing.links:       # più giallo e più vivo: a grandezza di gioco la foto è spenta
                hs = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                hs.inputs["Saturation"].default_value = 1.25
                hs.inputs["Value"].default_value = 1.7
                da = ing.links[0].from_socket
                m.node_tree.links.new(da, hs.inputs["Color"])
                m.node_tree.links.new(hs.outputs["Color"], ing)
    verde = macchie(materiale("foglia", (0.2, 0.5, 0.14), 0.35, vernice=0.4), [(0.13, 0.42, 0.1), (0.36, 0.66, 0.18)], 3)
    foglia((-0.72, -0.12, 0.42), (math.radians(62), math.radians(-8), math.radians(-52)), 1.0, 0.46, verde)
    foglia((-0.72, -0.05, 0.42), (math.radians(80), math.radians(20), math.radians(22)), 0.72, 0.36, verde)


def campana():
    oro = materiale("oro", (1.0, 0.74, 0.22), 0.2, 1.0)
    scuro = materiale("ottone", (0.62, 0.38, 0.1), 0.35, 1.0)
    p = [(0.0, 0.82), (0.2, 0.81), (0.36, 0.74), (0.45, 0.6), (0.49, 0.4), (0.53, 0.15), (0.6, -0.1), (0.71, -0.32), (0.85, -0.48), (0.93, -0.56),
         (0.95, -0.63), (0.92, -0.69), (0.84, -0.7), (0.76, -0.62), (0.55, -0.3), (0.4, 0.3), (0.0, 0.6)]
    ob = [tornito("campana", p, oro)]
    for z, r in ((0.5, 0.475), (-0.22, 0.66), (-0.4, 0.785)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.026, major_segments=96, location=(0, 0, z))
        bpy.context.object.data.materials.append(oro)
        bpy.context.object.data.shade_smooth()
        ob.append(bpy.context.object)
    ob.append(palla("battaglio", (0, 0, -0.78), (0.2, 0.2, 0.2), scuro))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.05, location=(0, 0, 0.93), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(oro)
    bpy.context.object.data.shade_smooth()
    ob.append(bpy.context.object)
    rosso = materiale("nastro", (0.85, 0.06, 0.08), 0.3, vernice=0.5)
    for s in (-1, 1):       # il fiocco
        ob.append(curva("fiocco", [(0, -0.46, 0.6), (s * 0.3, -0.62, 0.86), (s * 0.62, -0.55, 0.74), (s * 0.5, -0.5, 0.5), (0, -0.48, 0.58)], [0.05, 0.11, 0.12, 0.1, 0.05], rosso))
        ob.append(curva("coda", [(0, -0.5, 0.56), (s * 0.18, -0.6, 0.34), (s * 0.24, -0.66, 0.08), (s * 0.4, -0.74, -0.12)], [0.06, 0.09, 0.08, 0.06], rosso))
    ob.append(palla("nodo", (0, -0.52, 0.58), (0.12, 0.09, 0.11), rosso))
    gira = Matrix.Rotation(math.radians(12), 4, "Y") @ Matrix.Rotation(math.radians(8), 4, "X")
    for o in ob:
        o.matrix_world = gira @ o.matrix_basis


def pasticciotto():
    """Intero dietro, tagliato davanti: si deve vedere la crema."""
    frolla = macchie(materiale("frolla", (0.8, 0.5, 0.2), 0.42, vernice=0.55), [(0.36, 0.14, 0.03), (0.74, 0.38, 0.1), (0.93, 0.62, 0.24)], 2.2, 0.12, (0.32, 0.62), 9)
    dentro = macchie(materiale("mollica", (0.95, 0.75, 0.42), 0.7), [(0.9, 0.66, 0.32), (0.98, 0.82, 0.52)], 12, 0.25)
    crema = macchie(materiale("crema", (1.0, 0.86, 0.32), 0.25, vernice=0.6, sotto=0.2), [(1.0, 0.76, 0.12), (1.0, 0.86, 0.3)], 3, 0.1)

    def guscio(nome, r, giu, su, mat, orlo=0.0):
        """Ovale: fondo stretto dello stampo, fianchi che si aprono, orlo di frolla e cupola bassa."""
        fianco = giu + 0.36
        p = [(0, giu), (r * 0.7, giu), (r * 0.76, giu + 0.04), (r * 0.86, giu + 0.2), (r * 0.94, fianco - 0.04)]
        if orlo:
            p += [(r * 0.96 + orlo, fianco - 0.03), (r * 0.97 + orlo, fianco + 0.015), (r * 0.95, fianco + 0.045), (r * 0.9, fianco + 0.035)]
        p += [(r * 0.89 * math.cos(a), fianco + 0.03 + (su - fianco - 0.03) * math.sin(a) ** 0.85) for a in [math.pi / 2 * k / 14 for k in range(1, 15)]]
        o = tornito(nome, p, mat, 128, 1.0, 0.7)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=0.0005)
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        o.select_set(False)
        return o

    def taglia(o, mat, y):
        """Toglie quello che sta davanti a y (piano) e chiude il taglio col materiale mat."""
        o.data.materials.append(mat)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        o.active_material_index = 1
        bpy.ops.mesh.bisect(plane_co=(0, y, 0), plane_no=(0.0, 1, 0), use_fill=True, clear_inner=True)
        bpy.ops.object.material_slot_assign()
        bpy.ops.object.mode_set(mode="OBJECT")
        o.select_set(False)

    intero = guscio("intero", 0.94, -0.3, 0.36, frolla, 0.035)
    intero.matrix_world = Matrix.Translation((0.08, 0.5, 0.3)) @ Matrix.Rotation(math.radians(46), 4, "X") @ Matrix.Rotation(math.radians(-16), 4, "Z")
    mezzo = guscio("mezzo", 0.98, -0.3, 0.38, frolla, 0.035)
    taglia(mezzo, dentro, -0.04)
    ripieno = guscio("ripieno", 0.88, -0.2, 0.27, crema)
    taglia(ripieno, crema, -0.06)
    for o in (mezzo, ripieno):
        o.matrix_world = Matrix.Translation((-0.04, -0.72, -0.5)) @ Matrix.Rotation(math.radians(8), 4, "Y") @ Matrix.Rotation(math.radians(16), 4, "X") @ Matrix.Rotation(math.radians(-7), 4, "Z") @ Matrix.Scale(0.94, 4)


def tamburello():
    legno = macchie(materiale("legno", (0.7, 0.4, 0.16), 0.4, vernice=0.6), [(0.5, 0.25, 0.09), (0.78, 0.47, 0.2)], 4, 0.05)
    pelle = macchie(materiale("pelle", (0.95, 0.88, 0.72), 0.55), [(0.9, 0.79, 0.58), (0.98, 0.93, 0.8)], 1.6)
    ottone = materiale("ottone", (1.0, 0.78, 0.32), 0.22, 1.0)
    rosso = materiale("rosso", (0.82, 0.08, 0.07), 0.35, vernice=0.4)
    nero = materiale("nero", (0.12, 0.05, 0.04), 0.5)
    ob = [tornito("cerchio", [(0.86, -0.16), (0.97, -0.17), (0.99, -0.14), (0.99, 0.14), (0.97, 0.17), (0.86, 0.17), (0.86, -0.16)], legno, 128),
          tornito("pelle", [(0, 0.16), (0.5, 0.165), (0.87, 0.16)], pelle, 128),
          tornito("filo", [(0.84, 0.165), (0.86, 0.19), (0.95, 0.19), (0.99, 0.15)], rosso, 128)]
    # la taranta dipinta sulla pelle
    ob.append(tornito("pancia", [(0, 0.172), (0.17, 0.171)], nero, 48, 0.8, 1.15))
    ob[-1].location = (0, -0.08, 0)
    ob.append(tornito("capo", [(0, 0.173), (0.1, 0.172)], nero, 48))
    ob[-1].location = (0, 0.17, 0)
    for s in (-1, 1):
        for k, (g, r) in enumerate(((58, 0.46), (22, 0.44), (-14, 0.44), (-52, 0.5))):
            a, b = math.radians(g), math.radians(g + (20 if k < 2 else -20))
            ob.append(curva("zampa", [(s * 0.05, 0.12 - k * 0.03, 0.17), (s * r * 0.55 * math.cos(a), 0.1 + r * 0.62 * math.sin(a), 0.172),
                                      (s * r * 0.8 * math.cos(b), 0.08 + r * 1.0 * math.sin(b), 0.172), (s * r * 1.06 * math.cos(b), 0.05 + r * 1.36 * math.sin(b), 0.17)],
                            [0.026, 0.026, 0.02, 0.01], nero))
            ob[-1].scale = (1.2, 1.2, 1)
    for i in range(10):     # i sonagli, a coppie, nelle finestre del cerchio
        a = 2 * math.pi * (i + 0.5) / 10
        for h in (-0.035, 0.035):
            o = tornito("sonaglio", [(0, h + 0.02), (0.05, h + 0.02), (0.06, h), (0.15, h - 0.004), (0.155, h - 0.012), (0.0, h - 0.014)], ottone, 40)
            o.location = (0.98 * math.cos(a), 0.98 * math.sin(a), 0)
            ob.append(o)
    nastri = [((0.85, 0.06, 0.08), -0.1, 0.0), ((0.98, 0.75, 0.1), 0.0, 0.14), ((0.1, 0.5, 0.25), 0.1, 0.05)]
    for c, dx, giu in nastri:
        m = materiale("nastro", c, 0.35, vernice=0.4)
        o = curva("nastro", [(0.62 + dx, -0.72, 0.1), (0.7 + dx, -0.98, 0.05), (0.62 + dx * 1.5, -1.12 - giu, 0.12), (0.8 + dx * 2, -1.28 - giu, 0.02)], [0.05, 0.06, 0.06, 0.045], m)
        o.data.bevel_depth = 1.0
        o.scale = (1, 1, 0.5)
        ob.append(o)
    gira = Matrix.Translation((-0.04, 0, 0.1)) @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Rotation(math.radians(66), 4, "X") @ Matrix.Rotation(math.radians(8), 4, "Z") @ Matrix.Scale(0.9, 4)
    for o in ob:
        o.matrix_world = gira @ o.matrix_basis


def taranta():
    pelo = macchie(materiale("pelo", (0.2, 0.1, 0.06), 0.5, vernice=0.25), [(0.1, 0.035, 0.02), (0.34, 0.14, 0.06)], 9, 0.5)
    arancio = materiale("arancio", (1.0, 0.42, 0.04), 0.35, vernice=0.5)
    occhio = materiale("occhio", (0.7, 0.02, 0.02), 0.08, vernice=1.0)
    ob = [palla("addome", (0, 0, -0.42), (0.42, 0.36, 0.5), pelo), palla("torace", (0, -0.06, 0.2), (0.3, 0.25, 0.3), pelo)]
    for z, w in ((-0.18, 0.2), (-0.42, 0.26), (-0.66, 0.18)):    # i segni sull'addome, a punta come nella taranta vera
        y = -0.36 * math.sqrt(max(0.0, 1 - ((z + 0.42) / 0.5) ** 2))
        ob.append(curva("segno", [(-w, y * 0.86, z - 0.09), (-w * 0.4, y - 0.015, z - 0.01), (0, y - 0.03, z + 0.05), (w * 0.4, y - 0.015, z - 0.01), (w, y * 0.86, z - 0.09)], [0.02, 0.045, 0.05, 0.045, 0.02], arancio))
    for s in (-1, 1):
        ob.append(palla("occhio", (s * 0.1, -0.27, 0.36), (0.06, 0.05, 0.06), occhio))
        ob.append(palla("occhio2", (s * 0.045, -0.25, 0.45), (0.03, 0.03, 0.03), occhio))
        ob.append(curva("chele", [(s * 0.08, -0.12, 0.44), (s * 0.13, -0.24, 0.6), (s * 0.05, -0.26, 0.7)], [0.075, 0.06, 0.012], pelo))
        for a, b, c, r in (((0.5, 0.52), (0.62, 0.94), (0.42, 1.12), 0.4), ((0.62, 0.3), (0.95, 0.48), (1.06, 0.24), 0.2), ((0.6, 0.02), (0.96, -0.02), (1.08, -0.42), 0.12), ((0.52, -0.2), (0.86, -0.62), (0.72, -1.06), 0.02)):
            ob.append(curva("zampa", [(s * 0.2, -0.04, r), (s * a[0], -0.34, a[1]), (s * b[0], -0.24, b[1]), (s * c[0], 0.0, c[1])], [0.075, 0.085, 0.062, 0.02], pelo))
            m1 = [(s * a[0] * 0.98, -0.26, a[1]), (s * (a[0] * 0.8 + b[0] * 0.2), -0.262, a[1] * 0.8 + b[1] * 0.2)]
            ob.append(curva("anello", [(x, y, z) for x, y, z in m1], [0.084, 0.084], arancio))
    gira = Matrix.Rotation(math.radians(-10), 4, "Y") @ Matrix.Scale(0.88, 4)
    for o in ob:
        o.matrix_world = gira @ o.matrix_basis


def sette():
    oro = materiale("oro", (1.0, 0.8, 0.28), 0.3, 0.75)
    rosso = materiale("rosso", (0.9, 0.03, 0.05), 0.22, vernice=1.0)
    carattere = bpy.data.fonts.load(os.path.join(QUI, "caratteri", "AlfaSlabOne.ttf"))
    for nome, dentro, spesso, smusso, y, m in (("bordo", 0.05, 0.2, 0.05, 0.0, oro), ("faccia", -0.012, 0.1, 0.05, -0.2, rosso)):
        cu = bpy.data.curves.new(nome, "FONT")
        cu.body = "7"
        cu.font = carattere
        cu.align_x = cu.align_y = "CENTER"
        cu.size = 3.1
        cu.offset = dentro
        cu.extrude = spesso
        cu.bevel_depth = smusso
        cu.bevel_resolution = 5
        cu.resolution_u = 24
        cu.materials.append(m)
        o = bpy.data.objects.new(nome, cu)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Rotation(math.radians(6), 4, "Y") @ Matrix.Rotation(math.radians(-14), 4, "Z") @ Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")


# ------------------------------------------------------------------ luce e scatto

def scena(lato, campioni):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = campioni
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 6
    s.render.resolution_x = s.render.resolution_y = lato
    s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    w = bpy.data.worlds.new("cielo")
    s.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    # studio: chiaro in alto, scuro in basso, così il metallo ha qualcosa da riflettere
    c = n.new("ShaderNodeTexCoord")
    x = n.new("ShaderNodeSeparateXYZ")
    r = n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.3, (0.1, 0.07, 0.05, 1)
    e[1].position, e[1].color = 0.75, (1, 1, 1, 1)
    e.new(0.5).color = (0.42, 0.36, 0.3, 1)
    m = n.new("ShaderNodeMath")
    m.operation = "MULTIPLY_ADD"
    m.inputs[1].default_value = m.inputs[2].default_value = 0.5
    l.new(c.outputs["Generated"], x.inputs[0])
    l.new(x.outputs["Z"], m.inputs[0])
    l.new(m.outputs[0], r.inputs["Fac"])
    l.new(r.outputs["Color"], n["Background"].inputs["Color"])
    n["Background"].inputs["Strength"].default_value = 0.75
    for dove, forza, lato_luce, tinta in (((-2.6, -3.6, 3.4), 330, 2.2, (1, 0.96, 0.88)), ((3.4, -2.2, 0.6), 80, 2.4, (0.85, 0.92, 1)), ((0.5, 3.0, 3.2), 260, 1.6, (1, 0.9, 0.75))):
        lu = bpy.data.lights.new("luce", "AREA")
        lu.energy, lu.size, lu.color = forza, lato_luce, tinta
        o = bpy.data.objects.new("luce", lu)
        o.location = dove
        o.rotation_euler = (-Vector(dove)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)
    ca = bpy.data.cameras.new("camera")
    ca.lens = 85
    o = bpy.data.objects.new("camera", ca)
    o.location = (0, -5.9, 0.9)
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(o)
    s.camera = o


if __name__ == "__main__":
    os.makedirs(USCITA, exist_ok=True)
    for nome in argomenti or SIMBOLI:
        random.seed(7)
        scena(256 if PROVA else 512, 24 if PROVA else 110)
        globals()[nome]()
        bpy.context.scene.render.filepath = os.path.join(USCITA, f"simbolo_{nome}.png")
        bpy.ops.render.render(write_still=True)
        print("simbolo", nome)
