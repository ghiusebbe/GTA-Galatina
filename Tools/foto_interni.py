"""
Le "fotografie" appese negli interni: scatti fatti in Blender ai personaggi del gioco messi in posa (le stesse clip di Personaggi/Clip), con la
divisa bianca e nera con la stella (i colori veri del calcio a Galatina). Niente persone vere. Poi Tools/figure_interni.py ci mette scritte e cornici.

    git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/*.fbx"
    blender -b --python Tools/foto_interni.py -- [luogo o scatto ...]        (es. galatina_bar, oppure nozze uliveto)
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from fbx_corpo import PERSONAGGI, Clip, Corpo  # noqa: E402

USCITA = os.path.join(QUI, "sorgenti", "galatina_bar", "foto")
VERDE, CREMA, ROSSO, GIALLO = (0.012, 0.15, 0.055), (0.84, 0.78, 0.62), (0.45, 0.02, 0.015), (0.75, 0.46, 0.03)
BIANCO, NERO = (0.62, 0.62, 0.60), (0.016, 0.016, 0.018)
GALATINA = (BIANCO, NERO, BIANCO, NERO)                                # i colori veri: maglia bianca con la stella nera...
FUORI_CASA = (NERO, BIANCO, NERO, BIANCO)                              # ...o viceversa (lo dice l'utente, che è di lì)
_corpi, _clip = {}, {}


def lin(c):
    return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in c)


def tinta(nome, c, luce=0.0, ruvido=0.8):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = ruvido
    if luce:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = luce
    return m


def trova(nome, m, tex=""):
    """la texture sta nella cartella del personaggio o, se la testa è quella di un altro, nella sua."""
    d = [x for x in (tex, nome + "_tex", nome + "_tex_2") if x] + sorted(x for x in os.listdir(PERSONAGGI) if x.endswith("_tex"))
    return next(p for p in (os.path.join(PERSONAGGI, x, m + "_color.png") for x in d) if os.path.exists(p))


def materiale(nome, m, divisa, tono, tex=""):
    """la texture del personaggio; con la divisa, i colori si danno all'altezza del corpo in posa a T (attributo riposo)."""
    chiave = f"{nome}|{m}|{divisa}|{tono}|{tex}"
    if chiave in bpy.data.materials:
        return bpy.data.materials[chiave]
    k = bpy.data.materials.new(chiave)
    k.use_nodes = True
    t, N = k.node_tree, k.node_tree.nodes
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.75
    img = N.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(trova(nome, m, tex), check_existing=True)
    hsv = N.new("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = tono
    t.links.new(img.outputs["Color"], hsv.inputs["Color"])
    esce = hsv.outputs["Color"]
    if "opacity" in m:
        t.links.new(img.outputs["Alpha"], b.inputs["Alpha"])
    elif divisa:
        maglia, calzoni, calze, riga = divisa
        a = N.new("ShaderNodeAttribute"); a.attribute_name = "riposo"
        s = N.new("ShaderNodeSeparateXYZ"); t.links.new(a.outputs["Vector"], s.inputs[0])

        def conta(op, x, y):
            n = N.new("ShaderNodeMath"); n.operation = op
            for i, v in enumerate((x, y)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    t.links.new(v, n.inputs[i])
            return n.outputs[0]

        x, y = conta("ABSOLUTE", s.outputs[0], 0), s.outputs[1]
        braccia = conta("MULTIPLY", conta("GREATER_THAN", x, 0.43), conta("GREATER_THAN", y, 1.15))      # avambracci e mani: pelle
        # stella a cinque punte sul petto: raggio come funzione dell'angolo attorno a (0, 1.29)
        sx, sy = conta("SUBTRACT", s.outputs[0], 0.0), conta("SUBTRACT", y, 1.285)
        r = conta("POWER", conta("ADD", conta("MULTIPLY", sx, sx), conta("MULTIPLY", sy, sy)), 0.5)
        ang = conta("PINGPONG", conta("ADD", conta("ARCTAN2", sx, sy), 2 * math.pi), math.pi / 5)
        # nello spicchio di 36 gradi il lato della stella è la retta fra la punta (R, 0) e la rientranza (0.40 R, 36 gradi)
        R = 0.112
        ax, ay, bx, by = R, 0.0, 0.40 * R * math.cos(math.pi / 5), 0.40 * R * math.sin(math.pi / 5)
        px, py = conta("MULTIPLY", r, conta("COSINE", ang, 0)), conta("MULTIPLY", r, conta("SINE", ang, 0))
        lato = conta("SUBTRACT", conta("MULTIPLY", conta("SUBTRACT", px, ax), by - ay), conta("MULTIPLY", conta("SUBTRACT", py, ay), bx - ax))
        fascia = conta("MULTIPLY", conta("LESS_THAN", lato, 0.0 if riga else -9), conta("GREATER_THAN", s.outputs[2], 0.0))
        orlo = conta("MULTIPLY", conta("GREATER_THAN", x, 0.405), conta("GREATER_THAN", y, 1.15))
        for c, q in ((maglia, conta("GREATER_THAN", y, 0.97)), (riga or maglia, conta("MAXIMUM", fascia, orlo)), (calzoni, conta("LESS_THAN", y, 0.97)),
                     (lin((206, 150, 116)), conta("LESS_THAN", y, 0.64)), (calze, conta("LESS_THAN", y, 0.43)), ((0.012, 0.011, 0.011), conta("LESS_THAN", y, 0.085))):
            mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
            fuori = conta("MULTIPLY", q, conta("SUBTRACT", 1.0, braccia))
            if "head" in m:
                fuori = conta("MULTIPLY", fuori, conta("LESS_THAN", y, 1.485))
            t.links.new(fuori, mix.inputs[0])
            t.links.new(esce, mix.inputs[6])
            mix.inputs[7].default_value = (*c, 1)
            esce = mix.outputs[2]
    t.links.new(esce, b.inputs["Base Color"])
    return k


def persona(nome, clip, t, x, y, giro=0.0, divisa=None, tono=1.0, scala=1.0, z=0.0, ritocca=None, tex=""):
    """un personaggio in posa: guarda verso +y, giro in gradi antiorari. ritocca(rot): cambia le ossa prima di posarle."""
    c = _corpi.setdefault(nome, None) or _corpi.update({nome: Corpo(os.path.join(PERSONAGGI, nome + ".fbx"))}) or _corpi[nome]
    k = _clip.setdefault(clip, None) or _clip.update({clip: Clip(clip)}) or _clip[clip]
    riposo = c.posa().copy()
    rot, pos = k.a(t)
    if ritocca:
        ritocca(rot)
    v = c.posa(rot, pos)
    if divisa:                                                         # stoffa un po' larga
        me = bpy.data.meshes.new("_")
        me.from_pydata(v[:, [0, 2, 1]].tolist(), [], c.t.tolist())
        n = np.zeros(len(v) * 3); me.vertices.foreach_get("normal", n)
        n = n.reshape(-1, 3)[:, [0, 2, 1]]
        ry, rx = riposo[:, 1], np.abs(riposo[:, 0])
        largo = np.where((ry > 0.97) & (ry < 1.44) & (rx < 0.43), 0.014, 0) + np.where((ry > 0.64) & (ry <= 0.97), 0.020, 0) + np.where((ry > 0.08) & (ry < 0.43), 0.008, 0)
        v = v + n * largo[:, None]
        bpy.data.meshes.remove(me)
    v = v * scala
    a = math.radians(giro)
    q = np.c_[x + v[:, 0] * math.cos(a) - v[:, 2] * math.sin(a), y + v[:, 0] * math.sin(a) + v[:, 2] * math.cos(a), z + v[:, 1]]
    me = bpy.data.meshes.new(nome)
    me.from_pydata(q.tolist(), [], c.t.tolist())
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", c.uvc[c.c].reshape(-1, 2).astype(np.float32).ravel())
    at = me.attributes.new("riposo", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", riposo.astype(np.float32).ravel())
    for m in c.mat:
        me.materials.append(materiale(nome, m, divisa, tono, tex))
    me.polygons.foreach_set("material_index", c.m.astype(np.int32))
    me.polygons.foreach_set("use_smooth", [True] * len(c.t))
    me.update()
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)                        # non nel gruppo attivo: nel .blend di un modello può essere nascosto
    return o


def cubo(m, x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    me = bpy.data.meshes.new("cubo")
    me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m)
    o = bpy.data.objects.new("cubo", me)
    bpy.context.collection.objects.link(o)
    return o


def filo(m, punti, r):
    c = bpy.data.curves.new("filo", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 1
    s = c.splines.new("POLY")
    s.points.add(len(punti) - 1)
    for p, q in zip(s.points, punti):
        p.co = (*q, 1)
    c.materials.append(m)
    o = bpy.data.objects.new("filo", c)
    bpy.context.collection.objects.link(o)


def palla(m, x, y, z, r, seg=16):
    """sfera; quelle uguali dividono la stessa mesh (le luminarie sono centinaia)."""
    nome = f"palla{seg}{m.name}"
    me = bpy.data.meshes.get(nome)
    if not me:
        me, k = bpy.data.meshes.new(nome), seg // 2
        v = [(math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / seg), math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / seg), math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(seg)]
        me.from_pydata(v, [], [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(k) for i in range(seg)])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(m)
    o = bpy.data.objects.new("palla", me)
    o.location, o.scale = (x, y, z), (r, r, r)
    bpy.context.collection.objects.link(o)
    return o


def terreno(nome, a, b, scala, striscia=0.0):
    """prato spelacchiato: due colori col rumore; striscia = larghezza delle fasce di taglio."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    t, N = m.node_tree, m.node_tree.nodes
    co = N.new("ShaderNodeTexCoord")
    r = N.new("ShaderNodeTexNoise"); r.inputs["Scale"].default_value = scala; r.inputs["Detail"].default_value = 6
    t.links.new(co.outputs["Object"], r.inputs["Vector"])
    g = N.new("ShaderNodeValToRGB")
    g.color_ramp.elements[0].position, g.color_ramp.elements[1].position = 0.40, 0.62
    g.color_ramp.elements[0].color, g.color_ramp.elements[1].color = (*a, 1), (*b, 1)
    t.links.new(r.outputs["Fac"], g.inputs[0])
    esce = g.outputs[0]
    if striscia:
        s = N.new("ShaderNodeSeparateXYZ"); t.links.new(co.outputs["Object"], s.inputs[0])
        p = N.new("ShaderNodeMath"); p.operation = "PINGPONG"; p.inputs[1].default_value = striscia; t.links.new(s.outputs[0], p.inputs[0])
        q = N.new("ShaderNodeMath"); q.operation = "GREATER_THAN"; q.inputs[1].default_value = striscia / 2; t.links.new(p.outputs[0], q.inputs[0])
        k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; k.blend_type = "MULTIPLY"; k.inputs[7].default_value = (0.62, 0.66, 0.55, 1)
        t.links.new(q.outputs[0], k.inputs[0]); t.links.new(esce, k.inputs[6])
        esce = k.outputs[2]
    t.links.new(esce, N["Principled BSDF"].inputs["Base Color"])
    N["Principled BSDF"].inputs["Roughness"].default_value = 1
    return m


def scritta(t, x, y, z, alto, m, giro=180):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.align_x, c.align_y = t, alto, "CENTER", "CENTER"
    f = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(f):
        c.font = bpy.data.fonts.load(f, check_existing=True)
    c.materials.append(m)
    o = bpy.data.objects.new("t", c)
    o.location, o.rotation_euler = (x, y, z), (math.pi / 2, 0, math.radians(giro))
    bpy.context.collection.objects.link(o)


def scena(cielo, forza, sole=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    N, t = w.node_tree.nodes, w.node_tree
    bg = N.get("Background") or N.new("ShaderNodeBackground")
    co, s, g = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    t.links.new(co.outputs["Generated"], s.inputs[0]); t.links.new(s.outputs[2], g.inputs[0])
    g.color_ramp.elements[0].color, g.color_ramp.elements[1].color = (*cielo[0], 1), (*cielo[1], 1)
    g.color_ramp.elements[1].position = 0.45
    t.links.new(g.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = forza
    if sole:
        l = bpy.data.lights.new("sole", "SUN")
        l.energy, l.angle, l.color = sole[0], 0.02, sole[2] if len(sole) > 2 else (1, 0.93, 0.80)
        o = bpy.data.objects.new("sole", l)
        o.rotation_euler = Vector(sole[1]).to_track_quat("Z", "Y").to_euler()      # sole[1] = da che parte sta
        bpy.context.collection.objects.link(o)


def scatta(nome, da, a, lente, w, h, k=3):
    sc = bpy.context.scene
    c = bpy.data.cameras.new("c")
    c.lens = lente
    o = bpy.data.objects.new("c", c)
    o.location = da
    o.rotation_euler = (Vector(a) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    sc.camera = o
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = w * k, h * k
    os.makedirs(USCITA, exist_ok=True)
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    sc.render.image_settings.color_mode = "RGB"
    bpy.ops.render.render(write_still=True)


# ---- gli scatti -----------------------------------------------------------------------------------------------------------
UOMINI = ["bagnante_uomo_02", "bagnante_uomo_03", "folla_uomo_01", "bagnante_uomo_01", "folla_uomo_05", "bagnante_uomo_04", "folla_uomo_03", "gino"]


def campo(muro=(0.50, 0.38, 0.22), insegne=True):
    cubo(terreno("prato", lin((112, 104, 62)), lin((160, 128, 84)), 1.1), -30, 30, -20, 20, -0.1, 0)
    m = terreno("muro", muro, tuple(v * 0.72 for v in muro), 2.2)
    cubo(m, -14, 14, -6.6, -6.2, 0, 2.5)
    cubo(tinta("copertina", tuple(v * 1.25 for v in muro)), -14, 14, -6.7, -6.1, 2.5, 2.62)
    if insegne:
        for x, w, t, f, c in ((-4.2, 3.6, "BAR SPORT", ROSSO, (0.9, 0.85, 0.7)), (0.0, 4.2, "OLIO E VINO", (0.02, 0.10, 0.30), (0.9, 0.9, 0.85)), (4.3, 3.8, "PASTICCIOTTI", GIALLO, (0.25, 0.02, 0.01))):
            cubo(tinta("cartello" + t, f), x - w / 2, x + w / 2, -6.2, -6.12, 0.75, 1.75)
            scritta(t, x, -6.10, 1.25, 0.50, tinta("lettere" + t, c))
    ferro = tinta("palo", (0.75, 0.74, 0.70))
    filo(ferro, [(-3.66, -4.4, 0), (-3.66, -4.4, 2.44), (3.66, -4.4, 2.44), (3.66, -4.4, 0)], 0.05)
    rete = tinta("rete", (0.70, 0.70, 0.66))
    for i in range(37):
        x = -3.6 + 0.2 * i
        filo(rete, [(x, -4.42, 2.40), (x, -5.6, 1.6), (x, -5.8, 0)], 0.006)
    for z in (0.3, 0.6, 0.9, 1.2, 1.5):
        filo(rete, [(-3.6, -5.8 + 0.1 * z, z), (3.6, -5.8 + 0.1 * z, z)], 0.006)
    r = random.Random(4)
    for i in range(16):                                                # pini dietro il muro
        x = -13 + 1.75 * i + r.uniform(-0.4, 0.4)
        filo(tinta("tronco", (0.10, 0.06, 0.035)), [(x, -11, 0), (x + 0.2, -11, 4.2)], 0.14)
        for _ in range(5):
            o = palla(tinta("chioma%d" % (i % 3), ((0.03, 0.085, 0.02), (0.045, 0.11, 0.03), (0.025, 0.065, 0.02))[i % 3]), x + r.uniform(-0.9, 0.9), -11 + r.uniform(-0.6, 0.6), 4.3 + r.uniform(-0.3, 0.6), r.uniform(0.6, 1.0), 10)
            o.scale = [q * k for q, k in zip(o.scale, (1.2, 1, 0.62))]


def gol():
    """la corsa dopo il gol, con la maglia nera e la stella bianca."""
    scena(((0.66, 0.77, 0.88), (0.16, 0.36, 0.74)), 0.75, (3.8, (0.7, 1.0, 0.9)))
    campo()
    di = FUORI_CASA
    for nome, clip, t, x, y, g, k in (("bagnante_uomo_02", "Jump_Loop", 0.30, 0.10, 1.30, -6, 0.42), ("folla_uomo_01", "Sprint_Loop", 0.16, 1.45, 0.55, 14, 0), ("bagnante_uomo_04", "Sprint_Loop", 0.42, -1.25, 0.70, -16, 0),
                                      ("folla_uomo_05", "Jog_Fwd_Loop", 0.30, 2.55, -0.90, 22, 0), ("gino", "Jog_Fwd_Loop", 0.62, -2.35, -0.80, -20, 0)):
        persona(nome, clip, t, x, y, g, di, z=k)
    persona("folla_uomo_03", "Disperato_Loop", 0.8, 0.75, -3.4, 170, (ROSSO, GIALLO, ROSSO, None))     # il portiere degli altri
    palla(tinta("pallone", (0.80, 0.80, 0.78)), -0.55, -4.9, 0.11, 0.11)
    scatta("gol", (-0.35, 8.4, 1.25), (0.05, 0, 1.12), 62, 100, 72)


def testa_alta(gradi):
    """raddrizza il collo di chi sta accosciato: in foto si guarda l'obiettivo."""
    def f(rot):
        a = math.radians(gradi) / 2
        for o in ("DEF-neck", "DEF-head"):
            x, y, z, w = rot[o]
            s, c = math.sin(-a / 2), math.cos(-a / 2)
            rot[o] = np.array([w * s + x * c, y * c + z * s, z * c - y * s, w * c - x * s])
    return f


def squadra():
    scena(((0.62, 0.74, 0.86), (0.13, 0.34, 0.72)), 0.75, (3.6, (0.55, 1.0, 1.0)))
    campo()
    r = random.Random(2)
    di = GALATINA
    persona("folla_anziano_01", "Idle_Loop", 0.4, 3.05, -0.7, 8)       # il mister e il massaggiatore
    persona("folla_uomo_07", "Idle_FoldArms_Loop", 0.8, -3.0, -0.75, -8)
    for i in range(6):
        portiere = i == 0
        persona(UOMINI[i % 8], "Idle_FoldArms_Loop" if i != 3 else "Idle_Loop", 0.3 * i, 2.02 - 0.80 * i, -0.7 + r.uniform(-0.06, 0.06), r.uniform(-7, 7),
                ((0.03, 0.16, 0.07), NERO, (0.03, 0.16, 0.07), None) if portiere else di, r.uniform(0.86, 1.06), r.uniform(0.97, 1.045))
    for i in range(5):
        persona(UOMINI[(i * 3 + 6) % 8], "Crouch_Idle_Loop", 0.4 * i, 1.72 - 0.86 * i, 0.45 + r.uniform(-0.05, 0.05), r.uniform(-8, 8), di, r.uniform(0.86, 1.06), r.uniform(0.97, 1.03), ritocca=testa_alta(-28))
    palla(tinta("pallone", (0.80, 0.80, 0.78)), 0.0, 1.15, 0.11, 0.11)
    scatta("squadra", (0.25, 8.6, 1.50), (0, 0, 0.90), 58, 156, 92)


def vecchia():
    scena(((0.75, 0.75, 0.75), (0.45, 0.45, 0.45)), 0.9, (2.6, (-0.7, 0.9, 1.1)))
    campo(insegne=False)
    r = random.Random(9)
    di = GALATINA
    persona("don_toto", "Idle_Loop", 0.2, -2.55, -0.5, -6)
    for i in range(7):
        persona(UOMINI[(i * 5 + 1) % 8], ("Idle_Loop", "Idle_FoldArms_Loop")[i % 2], 0.33 * i, 2.35 - 0.68 * i, -0.6 + r.uniform(-0.1, 0.1), r.uniform(-12, 12), di, r.uniform(0.75, 1.0), r.uniform(0.95, 1.04))
    for i in range(4):
        persona(UOMINI[(i * 3 + 2) % 8], "Crouch_Idle_Loop", 0.5 * i, 1.40 - 0.92 * i, 0.5, r.uniform(-9, 9), di, r.uniform(0.75, 1.0), ritocca=testa_alta(-26))
    palla(tinta("pallone", (0.30, 0.18, 0.10)), 0.02, 1.15, 0.11, 0.11)
    scatta("vecchia", (-0.5, 8.0, 1.55), (-0.10, 0, 0.88), 57, 96, 60)


def partita():
    scena(((0.70, 0.80, 0.90), (0.25, 0.45, 0.80)), 0.8, (3.8, (0.8, 0.6, 1.2)))
    cubo(terreno("prato", lin((66, 128, 50)), lin((84, 146, 58)), 0.9, 5.5), -60, 60, -40, 40, -0.1, 0)
    b = tinta("gesso", (0.85, 0.87, 0.83))
    for q in ((-60, 60, -19.1, -18.98), (-16.5, -16.38, -19, 12), (-16.5, 0.0, 12, 12.12), (-5.5, -5.38, -3, 6), (0.0, 0.12, -19, 40)):
        cubo(b, *q, 0, 0.012)
    r = random.Random(6)
    grad = tinta("gradinata", (0.32, 0.30, 0.27))
    for k in range(7):
        cubo(grad, -45, 45, -25 - 0.8 * k, -24.2 - 0.8 * k, 0, 0.8 + 0.42 * k)
        for i in range(120):
            if r.random() < 0.82:
                x = -36 + 0.6 * i + r.uniform(-0.1, 0.1)
                c = r.choice(range(7))
                m = tinta("tifo%d" % c, (VERDE, CREMA, ROSSO, (0.03, 0.08, 0.30), NERO, BIANCO, GIALLO)[c])
                cubo(m, x - 0.2, x + 0.2, -24.9 - 0.8 * k, -24.6 - 0.8 * k, 0.8 + 0.42 * k, 1.45 + 0.42 * k)
                cubo(tinta("facce", lin((206, 150, 116))), x - 0.1, x + 0.1, -24.85 - 0.8 * k, -24.65 - 0.8 * k, 1.45 + 0.42 * k, 1.72 + 0.42 * k)
    for i in range(12):
        cubo(tinta("bordo%d" % (i % 4), (ROSSO, (0.80, 0.78, 0.70), (0.02, 0.10, 0.35), VERDE)[i % 4]), -33 + 5.5 * i, -27.7 + 5.5 * i, -21.4, -21.3, 0, 0.95)
    noi, loro = FUORI_CASA, (ROSSO, GIALLO, ROSSO, None)
    for i, (n, clip, t, x, y, g, d) in enumerate((
            ("bagnante_uomo_02", "Calcio", 0.70, -7.6, 1.6, 75, noi), ("bagnante_uomo_03", "Sprint_Loop", 0.10, -9.5, 0.2, 60, loro), ("folla_uomo_01", "Jog_Fwd_Loop", 0.45, -5.6, -3.2, 100, loro),
            ("bagnante_uomo_01", "Jog_Fwd_Loop", 0.10, -12.6, -3.6, 70, noi), ("bagnante_uomo_04", "Sprint_Loop", 0.40, -4.6, 4.0, 110, noi), ("folla_uomo_05", "Idle_Loop", 0.1, -11.8, 3.8, 90, loro),
            ("folla_uomo_03", "Jog_Fwd_Loop", 0.7, -8.4, -7.5, 80, noi), ("bagnante_uomo_02", "Jog_Fwd_Loop", 0.3, -13.6, 0.8, 80, loro))):
        persona(n, clip, t, x, y, g, d, 1.0, 1.0)
    palla(tinta("pallone", (0.9, 0.9, 0.88)), -8.75, 1.95, 0.16, 0.13)
    scatta("partita", (-7.0, 21, 7.4), (-8.6, 0, 0.65), 58, 112, 80)


def sagra():
    scena(((0.10, 0.035, 0.10), (0.008, 0.010, 0.05)), 1.0)
    cubo(terreno("chianche", (0.32, 0.25, 0.17), (0.24, 0.19, 0.13), 1.5), -30, 30, -40, 10, -0.1, 0)
    luci = [tinta("lampadina%d" % i, c, 9.0) for i, c in enumerate(((1.0, 0.62, 0.16), (1.0, 0.07, 0.05), (0.08, 0.80, 0.20), (0.10, 0.35, 1.0)))]
    legno = tinta("legno", (0.62, 0.60, 0.55))
    for k in range(5):                                                 # la galleria di luminarie
        y, s = -5.5 - 4.2 * k, 3.0
        for g, (q, c) in enumerate(((1.0, 0), (0.86, 1), (0.72, 2), (0.58, 0))):
            for i in range(41):
                a = math.pi * i / 40
                palla(luci[c], s * q * math.cos(a), y, 2.9 + s * q * math.sin(a) * 1.12, 0.065, 6)
        for i in range(-3, 4):
            for j in range(9):
                f = 0.58 + 0.42 * j / 8
                a = math.pi * (i + 4) / 8
                palla(luci[3 if i % 2 else 0], s * f * math.cos(a), y, 2.9 + s * f * math.sin(a) * 1.12, 0.05, 6)
        for sx in (-1, 1):
            filo(legno, [(sx * s, y, 0), (sx * s, y, 2.9)], 0.07)
            for j in range(12):
                palla(luci[j % 4], sx * (s - 0.02), y + 0.1, 0.5 + 0.21 * j, 0.06, 6)
    r = random.Random(3)
    for i in range(14):                                                # la gente attorno
        s = -1 if i % 2 else 1
        persona(("folla_uomo_01", "folla_donna_05", "folla_uomo_03", "gino", "folla_uomo_05")[i % 5], "Idle_Talking_Loop", 0.2 * i, s * r.uniform(1.7, 2.7), -3.4 - 0.75 * (i // 2), -s * r.uniform(40, 80), tono=0.8)
    for x, y, g, t, col in ((0.42, 0.15, -24, 0.18, (0.55, 0.012, 0.015)), (-0.95, -1.35, 30, 0.62, (0.62, 0.50, 0.36))):
        def tamburello(rot):                                           # il braccio alzato è quello di chi regge la torcia
            su = Clip("Idle_Torch_Loop").a(0.3)[0]
            for o in rot:
                if o.endswith(".R") and any(k in o for k in ("shoulder", "arm", "hand", "f_", "thumb")):
                    rot[o] = su[o]
        persona("folla_donna_02", "Dance_Loop", t, x, y, g, (col, col, (0.6, 0.45, 0.35), None), ritocca=tamburello)
        gonna(x, y, g, col, t)
        h, a = _corpi["folla_donna_02"].osso("DEF-f_middle.01.R"), math.radians(g)
        q = Vector((x + h[0] * math.cos(a) - h[2] * math.sin(a), y + h[0] * math.sin(a) + h[2] * math.cos(a), h[1] + 0.13))
        o = palla(tinta("pelle_tamburo", (0.80, 0.68, 0.46)), *q, 0.155, 24)
        o.scale, o.rotation_euler = (0.155, 0.02, 0.155), (0, 0, 0.2)
        filo(tinta("cerchio", (0.45, 0.20, 0.05)), [q + Vector((0.16 * math.cos(b), 0.03 * math.cos(b), 0.16 * math.sin(b))) for b in [math.pi * k / 12 for k in range(25)]], 0.022)
    for x, y, z, e, c in ((1.3, 3.0, 2.6, 260, (1, 0.78, 0.55)), (-2.4, 1.0, 2.6, 170, (1, 0.35, 0.20)), (0, -3.5, 4.0, 420, (1, 0.70, 0.35))):
        l = bpy.data.lights.new("l", "POINT"); l.energy, l.color, l.shadow_soft_size = e, c, 0.3
        o = bpy.data.objects.new("l", l); o.location = (x, y, z)
        bpy.context.collection.objects.link(o)
    scatta("sagra", (0.15, 5.0, 1.10), (0.0, 0, 1.52), 50, 100, 112)


def veste(m, profilo, pieghe, fondo, seme=0.0, da=0.0, a=2 * math.pi):
    """panno in piedi: profilo = [(altezza, raggio x, raggio y, dove sta il centro in y)], con le pieghe che crescono verso il fondo."""
    n, v, f = 72, [], []
    for j, (z, rx, ry, cy) in enumerate(profilo):
        k = j / (len(profilo) - 1)
        for i in range(n + 1):
            q = da + (a - da) * i / n
            p = 1 + fondo * k * math.sin(pieghe * q + seme + 0.8 * k)
            v.append((rx * p * math.cos(q), cy + ry * p * math.sin(q), z))
    for j in range(len(profilo) - 1):
        for i in range(n):
            f.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    me = bpy.data.meshes.new("veste")
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.materials.append(m)
    bpy.context.collection.objects.link(bpy.data.objects.new("veste", me))


def santino():
    """San Pietro con le chiavi, da immaginetta."""
    scena(((0.95, 0.78, 0.46), (0.16, 0.36, 0.72)), 1.0, (3.0, (0.6, 1.0, 0.9)))
    blu, oro = (0.03, 0.09, 0.34), (0.80, 0.48, 0.05)
    persona("folla_anziano_01", "Idle_FoldArms_Loop", 0.3, 0, 0, 4, (blu, blu, blu, None))
    veste(tinta("tunica", blu), [(1.47, 0.13, 0.11, 0.0), (1.38, 0.24, 0.16, 0.0), (1.10, 0.25, 0.20, 0.02), (0.60, 0.29, 0.24, 0.02), (0.02, 0.36, 0.30, 0.02)], 11, 0.13)
    veste(tinta("manto", (0.72, 0.36, 0.03)), [(1.49, 0.15, 0.13, -0.02), (1.40, 0.28, 0.20, -0.02), (1.05, 0.36, 0.30, -0.02), (0.55, 0.39, 0.33, -0.02), (0.05, 0.44, 0.36, -0.02)], 9, 0.10, 1.0, math.radians(118), math.radians(400))
    barba = tinta("barba", (0.42, 0.40, 0.37), ruvido=1.0)
    for x, y, z, rx, ry, rz in ((0, 0.075, 1.555, 0.055, 0.045, 0.080), (0.042, 0.055, 1.600, 0.026, 0.045, 0.060), (-0.042, 0.055, 1.600, 0.026, 0.045, 0.060), (0, 0.108, 1.628, 0.036, 0.016, 0.010)):
        o = palla(barba, x, y, z, 1, 20)
        o.scale = (rx, ry, rz)
    aureola = [Vector((0.20 * math.cos(b), -0.04, 1.68 + 0.20 * math.sin(b))) for b in [math.pi * k / 24 for k in range(49)]]
    filo(tinta("aureola", (1.0, 0.72, 0.15), 1.6), aureola, 0.011)
    o = palla(tinta("luce", (1.0, 0.80, 0.36), 0.9), 0, -0.08, 1.68, 0.19, 32)
    o.scale = (0.19, 0.005, 0.19)
    for s, m in ((0.0, tinta("oro", oro, 0.25)), (0.075, tinta("argento", (0.62, 0.62, 0.62), 0.2))):      # le due chiavi
        filo(m, [(-0.16 + s, 0.33, 1.02), (0.12 + s, 0.33, 1.30)], 0.013)
        filo(m, [(-0.16 + s + 0.05 * math.cos(b) - 0.035, 0.33, 1.02 + 0.05 * math.sin(b) - 0.035) for b in [math.pi * k / 8 for k in range(17)]], 0.012)
        for q in (0.02, 0.07):
            filo(m, [(0.12 + s - q, 0.33, 1.30 - q), (0.17 + s - q, 0.33, 1.25 - q)], 0.012)
    scatta("santino", (0.0, 4.6, 1.50), (0, 0, 1.33), 112, 43, 63, 5)


# ---- casa di nonna Tetta --------------------------------------------------------------------------------------------------
def ulivo(x, y, seme, alto=1.0):
    """ulivo vecchio: tronco storto a due rami e chioma d'argento."""
    r = random.Random(seme)
    tronco = tinta("tronco_ulivo", (0.15, 0.115, 0.080), ruvido=1.0)
    for a, giro in ((0.30, 0.0), (0.22, 2.1), (0.20, 4.0)):
        filo(tronco, [(x + 0.18 * math.cos(giro), y + 0.18 * math.sin(giro), 0), (x + 0.10 * math.cos(giro + 1), y + 0.10 * math.sin(giro + 1), 0.7 * alto), (x + 0.42 * math.cos(giro + 1.8), y + 0.42 * math.sin(giro + 1.8), 1.6 * alto), (x + 0.95 * math.cos(giro + 2), y + 0.95 * math.sin(giro + 2), 2.4 * alto)], a)
    for _ in range(46):
        a, q = r.uniform(0, 2 * math.pi), math.sqrt(r.random()) * 1.75
        c = r.randrange(3)
        o = palla(tinta("foglie%d" % c, ((0.13, 0.17, 0.075), (0.18, 0.22, 0.115), (0.09, 0.125, 0.05))[c], ruvido=1.0), x + q * math.cos(a), y + q * math.sin(a), alto * (2.75 + r.uniform(-0.55, 0.75) - 0.18 * q), r.uniform(0.30, 0.52), 10)
        o.scale = [v * w for v, w in zip(o.scale, (1.1, 1.1, 0.72))]


def nozze():
    """i nonni sposi, davanti a una chiesa di campagna. Il nonno da giovane è uguale a Uccio: lo dicono tutti."""
    scena(((0.80, 0.80, 0.80), (0.55, 0.55, 0.55)), 0.9, (2.6, (-0.7, 1.0, 1.1)))
    cubo(terreno("chianche", (0.42, 0.38, 0.32), (0.32, 0.29, 0.24), 1.5), -30, 30, -20, 20, -0.1, 0)
    pietra = terreno("pietra", (0.56, 0.48, 0.36), (0.46, 0.38, 0.28), 1.6)
    cubo(pietra, -6, 6, -2.6, -2.0, 0, 7)
    cubo(tinta("portone", (0.10, 0.065, 0.04)), -1.0, 1.0, -2.02, -1.96, 0.3, 3.1)
    cubo(tinta("battuta", (0.05, 0.03, 0.02)), -0.02, 0.02, -1.96, -1.94, 0.3, 3.1)
    chiara = tinta("mostra", (0.66, 0.60, 0.48))
    for a in ((-1.35, -1.0, 0.3, 3.1), (1.0, 1.35, 0.3, 3.1), (-1.55, 1.55, 3.1, 3.42), (-1.7, 1.7, 3.42, 3.56), (-2.2, -1.8, 0, 7), (1.8, 2.2, 0, 7)):
        cubo(chiara, a[0], a[1], -2.0, -1.82, a[2], a[3])
    for k in range(2):
        cubo(chiara, -1.9 + 0.2 * k, 1.9 - 0.2 * k, -2.0, -0.95 - 0.35 * k, 0, 0.15 * (k + 1))
    persona("uccio_elegante", "Idle_Loop", 0.4, 0.34, 0.10, 8)
    persona("folla_donna_08", "Idle_Loop", 0.7, -0.36, 0.12, -9, (BIANCO, BIANCO, BIANCO, None), scala=0.97)      # lei: vestito bianco lungo, velo e fiori
    veste(tinta("abito", (0.80, 0.79, 0.76), ruvido=0.9), [(1.22, 0.150, 0.130, 0.0), (1.14, 0.158, 0.140, 0.0), (1.02, 0.150, 0.140, 0.01), (0.86, 0.22, 0.20, 0.0), (0.45, 0.32, 0.30, -0.02), (0.02, 0.46, 0.44, -0.04)], 13, 0.07)
    [x for x in bpy.context.scene.collection.all_objects if x.name.startswith("veste")][-1].location = (-0.36, 0.12, 0)
    veste(tinta("velo", (0.86, 0.86, 0.85), ruvido=1.0), [(1.66, 0.085, 0.090, 0.0), (1.58, 0.120, 0.115, -0.01), (1.35, 0.20, 0.15, -0.05), (0.80, 0.32, 0.22, -0.09), (0.10, 0.48, 0.34, -0.16)], 9, 0.10, 0.5, math.radians(172), math.radians(368))
    [x for x in bpy.context.scene.collection.all_objects if x.name.startswith("veste")][-1].location = (-0.36, 0.12, 0)
    r = random.Random(3)
    for i in range(26):
        palla(tinta("fiore%d" % (i % 3), ((0.85, 0.84, 0.80), (0.60, 0.42, 0.40), (0.18, 0.26, 0.12))[i % 3]), -0.36 + r.gauss(0, 0.055), 0.36 + r.gauss(0, 0.03), 1.00 + r.gauss(0, 0.05), 0.030, 8)
    scatta("nozze", (-0.05, 5.6, 1.45), (0, 0, 1.12), 78, 96, 120)


def uliveto():
    """nonna Tetta all'uliveto col nonno, qualche anno fa."""
    scena(((0.80, 0.84, 0.86), (0.30, 0.50, 0.78)), 0.8, (3.4, (0.8, 0.8, 0.9)))
    cubo(terreno("terra", lin((150, 84, 52)), lin((176, 112, 72)), 1.4), -40, 40, -40, 20, -0.1, 0)
    ulivo(0.15, -1.75, 4, 1.05)
    for i, (x, y) in enumerate(((-5.2, -7.0), (4.6, -6.4), (-1.2, -11.5), (8.6, -12.5), (-9.5, -13.0), (3.4, -16.0))):
        ulivo(x, y, 20 + i)
    r = random.Random(8)
    for i in range(70):                                                # muretto a secco in fondo
        palla(tinta("sasso%d" % (i % 3), ((0.46, 0.40, 0.31), (0.38, 0.33, 0.26), (0.52, 0.46, 0.37))[i % 3]), -14 + 0.41 * i + r.uniform(-0.1, 0.1), -19, 0.3 + 0.35 * (i % 2), 0.36, 7)
    persona("nonna_tetta", "Idle_Loop", 0.5, -0.48, 0.15, -8, scala=0.92)
    persona("folla_anziano_01", "Idle_FoldArms_Loop", 0.6, 0.52, 0.10, 9, scala=0.96)
    scatta("uliveto", (0.2, 6.2, 1.55), (0.05, 0, 1.28), 72, 120, 84)


def torino():
    """la foto mandata da Torino: palazzi, montagne e una guglia, d'inverno."""
    scena(((0.86, 0.87, 0.90), (0.48, 0.58, 0.72)), 0.9, (2.2, (-0.9, 0.8, 0.8)))
    cubo(terreno("piazza", (0.30, 0.29, 0.28), (0.22, 0.215, 0.21), 2.0), -60, 60, -80, 20, -0.1, 0)
    for i in range(9):
        x, h = -26 + 6.4 * i, (9, 11, 10, 12, 9, 11, 10, 12, 9)[i]
        cubo(tinta("palazzo%d" % (i % 3), ((0.50, 0.40, 0.26), (0.46, 0.36, 0.27), (0.54, 0.46, 0.33))[i % 3]), x - 3.1, x + 3.1, -34, -30, 0, h)
        cubo(tinta("tetto", (0.16, 0.13, 0.12)), x - 3.2, x + 3.2, -34.2, -29.8, h, h + 0.7)
        for a in range(4):
            for b in range(3):
                cubo(tinta("finestra", (0.09, 0.10, 0.12)), x - 2.3 + 1.4 * a, x - 1.6 + 1.4 * a, -30.02, -29.95, 1.6 + 2.8 * b, 3.2 + 2.8 * b)
    m = tinta("guglia", (0.40, 0.41, 0.42))                            # una cupola con la guglia, di fantasia
    cubo(m, 5.0, 11.0, -44, -38, 0, 14)
    for k in range(8):
        cubo(m, 5.4 + 0.33 * k, 10.6 - 0.33 * k, -43.6 + 0.33 * k, -38.4 - 0.33 * k, 14 + 0.8 * k, 14.8 + 0.8 * k)
    filo(m, [(8, -41, 20), (8, -41, 31)], 0.28)
    neve = tinta("neve", (0.78, 0.81, 0.86), ruvido=1.0)
    for x, h, w in ((-46, 17, 26), (-20, 24, 30), (14, 20, 30), (44, 25, 30)):
        me = bpy.data.meshes.new("monte")
        me.from_pydata([(x - w, -110, 0), (x + w, -110, 0), (x, -110, h), (x - w * 0.4, -110, h * 0.72), (x + w * 0.45, -110, h * 0.62)], [], [(0, 1, 4, 2, 3)])
        me.materials.append(neve)
        bpy.context.collection.objects.link(bpy.data.objects.new("monte", me))
    persona("uccio_jeans", "Idle_Loop", 0.5, -0.25, 0.0, 5)
    scatta("torino", (0.55, 2.9, 1.25), (0.25, 0, 1.58), 34, 92, 68)


def mare():
    """Uccio e Gino a vent'anni, in spiaggia."""
    scena(((0.70, 0.86, 0.94), (0.16, 0.42, 0.80)), 0.9, (3.8, (0.7, 1.0, 1.0)))
    cubo(terreno("sabbia", lin((236, 212, 168)), lin((224, 196, 150)), 2.4), -30, 30, -5, 20, -0.1, 0)
    cubo(terreno("acqua", lin((54, 176, 190)), lin((90, 200, 206)), 0.5), -80, 80, -26, -5, -0.13, -0.03)
    cubo(tinta("largo", lin((24, 96, 160))), -160, 160, -160, -26, -0.13, -0.03)
    for x, c in ((-2.6, ROSSO), (3.0, (0.02, 0.16, 0.42))):            # ombrelloni
        filo(tinta("asta", (0.8, 0.8, 0.8)), [(x, -2.6, 0), (x, -2.6, 2.3)], 0.025)
        for i in range(8):
            a, b = math.pi * i / 4, math.pi * (i + 1) / 4
            me = bpy.data.meshes.new("telo")
            me.from_pydata([(x, -2.6, 2.4), (x + 1.25 * math.cos(a), -2.6 + 1.25 * math.sin(a), 1.95), (x + 1.25 * math.cos(b), -2.6 + 1.25 * math.sin(b), 1.95)], [], [(0, 1, 2)])
            me.materials.append(tinta("telo%s%d" % (x, i % 2), c if i % 2 else (0.85, 0.84, 0.80)))
            bpy.context.collection.objects.link(bpy.data.objects.new("telo", me))
    persona("uccio_estate", "Idle_Loop", 0.4, 0.36, 0.0, 10)
    persona("gino", "Idle_FoldArms_Loop", 0.5, -0.38, 0.05, -8)
    palla(tinta("pallone", (0.86, 0.80, 0.30)), 0.02, 0.50, 0.12, 0.12)
    scatta("mare", (0.1, 5.0, 1.45), (0, 0, 1.16), 66, 104, 78)


def ritratto():
    """il nonno, dallo studio del fotografo."""
    scena(((0.34, 0.30, 0.26), (0.16, 0.14, 0.12)), 0.8, (3.0, (-0.8, 1.0, 0.7)))
    cubo(tinta("fondale", (0.17, 0.15, 0.125), ruvido=1.0), -3, 3, -1.2, -1.1, 0, 4)
    persona("folla_anziano_01", "Idle_Loop", 0.2, 0, 0, 14)
    scatta("ritratto", (0.15, 3.6, 1.60), (0, 0, 1.50), 120, 54, 72, 4)


def gonna(x, y, giro, col, seme):
    """gonna larga che gira."""
    n, r = 40, random.Random(int(seme * 100))
    v, f = [], []
    for j in range(7):
        k = j / 6
        for i in range(n):
            a = 2 * math.pi * i / n
            q = 0.17 + 0.52 * k ** 1.15 + 0.07 * k * math.sin(5 * a + 2 * k + seme * 9)
            v.append((x + q * math.cos(a), y + q * math.sin(a), 1.03 - 0.80 * k + 0.16 * k * math.sin(a + seme * 7) + 0.03 * k * math.cos(5 * a)))
    for j in range(6):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new("gonna")
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.materials.append(tinta("gonna%.2f" % seme, col))
    bpy.context.collection.objects.link(bpy.data.objects.new("gonna", me))


# ---- Pasticceria De Paolis --------------------------------------------------------------------------------------------------
def grembiule(x, y, giro=0.0, c=(0.80, 0.79, 0.75)):
    """pettorina e grembiule bianco davanti a un personaggio."""
    veste(tinta("grembiule", c, ruvido=1.0), [(1.36, 0.125, 0.150, 0.0), (1.12, 0.165, 0.158, 0.0), (1.02, 0.185, 0.165, 0.0), (0.80, 0.215, 0.195, 0.01), (0.52, 0.225, 0.215, 0.02)], 7, 0.03, 0.4, math.radians(28), math.radians(152))
    o = [q for q in bpy.context.scene.collection.all_objects if q.name.startswith("veste")][-1]
    o.location, o.rotation_euler = (x, y, 0), (0, 0, math.radians(giro))


def dolcetto(x, y, z, giro=0.0, s=1.0):
    """un pasticciotto: ovale e dorato."""
    o = palla(tinta("pasta", lin((206, 142, 66)), ruvido=0.7), x, y, z + 0.018 * s, 1, 18)
    o.scale, o.rotation_euler = (0.056 * s, 0.040 * s, 0.024 * s), (0, 0, giro)
    o = palla(tinta("orlo_pasta", lin((168, 104, 44)), ruvido=0.8), x, y, z + 0.010 * s, 1, 18)
    o.scale, o.rotation_euler = (0.060 * s, 0.044 * s, 0.014 * s), (0, 0, giro)


def fondazione():
    """1961: il nonno apre la pasticceria. Da giovane ha la faccia di Uccio."""
    scena(((0.80, 0.80, 0.80), (0.55, 0.55, 0.55)), 0.9, (2.6, (-0.7, 1.0, 1.1)))
    cubo(terreno("chianche", (0.42, 0.38, 0.32), (0.32, 0.29, 0.24), 1.5), -30, 30, -20, 20, -0.1, 0)
    cubo(terreno("muro", (0.66, 0.60, 0.48), (0.58, 0.52, 0.41), 1.2), -8, 8, -2.4, -1.6, 0, 6)
    scuro, chiara = tinta("dentro", (0.030, 0.026, 0.022)), tinta("mostra", (0.70, 0.65, 0.54))
    legno = tinta("legno_porta", (0.13, 0.075, 0.04))
    for a, b, z0 in ((-0.62, 0.62, 0.12), (1.15, 2.75, 0.85), (-2.75, -1.15, 0.85)):
        cubo(scuro, a, b, -1.62, -1.585, z0, 2.45)
        for u0, u1, w0, w1 in ((a - 0.16, a, z0, 2.62), (b, b + 0.16, z0, 2.62), (a, b, 2.45, 2.62)):
            cubo(chiara, u0, u1, -1.6, -1.52, w0, w1)
        for u in (a + 0.03, (a + b) / 2, b - 0.03):
            cubo(legno, u - 0.03, u + 0.03, -1.59, -1.55, z0, 2.45)
    r = random.Random(4)
    for s in (-1, 1):                                                  # dolci in vetrina
        cubo(chiara, s * 1.95 - 0.8, s * 1.95 + 0.8, -1.6, -1.42, 0.72, 0.86)
        for i in range(9):
            for j in range(3):
                palla(tinta("vassoio%d" % (r.randrange(3)), ((0.62, 0.45, 0.24), (0.74, 0.68, 0.56), (0.48, 0.30, 0.17))[r.randrange(3)]), s * 1.95 - 0.64 + 0.16 * i, -1.54, 0.90 + 0.34 * j, 0.040, 10)
    cubo(tinta("insegna", (0.045, 0.085, 0.060)), -2.7, 2.7, -1.6, -1.50, 2.78, 3.30)
    scritta("PASTICCERIA DE PAOLIS", 0, -1.48, 3.04, 0.32, tinta("oro", (0.75, 0.56, 0.22), 0.15))
    persona("uccio_elegante", "Idle_FoldArms_Loop", 0.4, 0.36, 0.10, 4)
    persona("folla_donna_08", "Idle_Loop", 0.7, -0.40, 0.12, -10, scala=0.97)
    grembiule(0.36, 0.10, 4)
    grembiule(-0.40, 0.12, -10)
    scatta("fondazione", (-0.1, 6.2, 1.50), (0.0, 0, 1.66), 66, 112, 88)


def fatia():
    """il primo giorno di lavoro di Uccio: un vassoio intero per terra, e zio Cosimo che guarda."""
    scena(((0.80, 0.82, 0.80), (0.62, 0.66, 0.66)), 0.9, (2.4, (0.5, 1.0, 1.2)))
    cubo(terreno("cotto", lin((172, 128, 96)), lin((152, 108, 80)), 2.0), -8, 8, -6, 8, -0.1, 0)
    cubo(tinta("muro", (0.72, 0.68, 0.56)), -8, 8, -1.8, -1.7, 1.75, 5)
    for i in range(34):                                                # mattonelle bianche
        for j in range(12):
            cubo(tinta("mattonella%d" % ((i * 7 + j * 3) % 3), ((0.74, 0.75, 0.72), (0.69, 0.71, 0.68), (0.77, 0.77, 0.74))[(i * 7 + j * 3) % 3]), -2.55 + 0.15 * i + 0.004, -2.40 + 0.15 * i - 0.004, -1.75, -1.68, 0.15 * j + 0.004, 0.15 * j + 0.146)
    acciaio = tinta("acciaio", (0.42, 0.44, 0.46), ruvido=0.35)
    cubo(acciaio, 0.85, 2.3, -1.68, -0.95, 0, 1.75)                    # il forno
    for z in (0.55, 1.05):
        cubo(tinta("bocca", (0.90, 0.36, 0.06), 0.8), 1.02, 2.12, -0.96, -0.94, z, z + 0.24)
        cubo(tinta("nero", (0.02, 0.02, 0.02)), 1.0, 2.14, -0.955, -0.93, z + 0.28, z + 0.33)
    cubo(tinta("marmo", (0.74, 0.73, 0.70)), -2.4, -1.0, -1.68, -1.0, 0.82, 0.88)
    cubo(tinta("banco", (0.30, 0.18, 0.09)), -2.35, -1.05, -1.66, -1.06, 0, 0.82)
    for k in range(3):
        o = palla(tinta("sacco", (0.72, 0.66, 0.54), ruvido=1.0), -2.0 + 0.36 * k, -1.35, 1.03, 1, 16)
        o.scale = (0.17, 0.14, 0.18)
    persona("uccio_tuta", "Disperato_Loop", 0.6, -0.42, 0.10, -14)
    persona("zio_cosimo", "Arrabbiato_Loop", 0.7, 0.62, -0.10, 34, scala=0.97)
    grembiule(-0.42, 0.10, -14)
    r = random.Random(11)
    for _ in range(30):
        a, q = r.uniform(0, 2 * math.pi), math.sqrt(r.random()) * 0.72
        dolcetto(0.05 + q * math.cos(a) * 1.25, 0.95 + q * math.sin(a) * 0.62, r.choice((0, 0, 0.03)), r.uniform(0, 3), 1.35)
    o = cubo(acciaio, -0.34, 0.34, -0.23, 0.23, 0, 0.02)
    o.location, o.rotation_euler = (0.22, 0.62, 0.10), (math.radians(28), math.radians(6), 0.5)
    for _ in range(26):                                                # la farina, dappertutto
        a, q = r.uniform(0, 2 * math.pi), math.sqrt(r.random()) * 0.55
        o = palla(tinta("farina", (0.86, 0.85, 0.82), ruvido=1.0), -0.45 + q * math.cos(a), 0.55 + q * math.sin(a), 0.002, 1, 14)
        o.scale = (r.uniform(0.04, 0.13), r.uniform(0.03, 0.09), 0.006)
    scatta("fatia", (0.15, 5.2, 1.95), (0.08, 0.25, 0.86), 56, 112, 80)


def premio():
    """zio Cosimo col vassoio migliore della sua vita, la sera della festa."""
    scena(((0.10, 0.11, 0.22), (0.035, 0.045, 0.13)), 1.0, (2.2, (0.3, 1.0, 0.8), (1.0, 0.92, 0.80)))
    cubo(terreno("chianche", (0.42, 0.36, 0.28), (0.32, 0.27, 0.21), 1.5), -30, 30, -20, 20, -0.1, 0)
    colori = [tinta("lume%d" % i, c, 0.9) for i, c in enumerate(((1.0, 0.72, 0.24), (0.95, 0.16, 0.10), (0.20, 0.75, 0.30), (0.22, 0.44, 1.0)))]
    bianco = tinta("telaio", (0.62, 0.60, 0.54))
    for k, d in enumerate((-3.2, -5.2)):                               # gli archi delle luminarie
        for q, m in ((1.55, 0), (1.95, 1), (2.35, 2 + k)):
            for i in range(33):
                a = math.pi * i / 32
                palla(colori[m], q * math.cos(a), d, 1.45 + q * math.sin(a), 0.040, 8)
        for s in (-1, 1):
            cubo(bianco, *sorted((s * 1.50, s * 2.42)), d - 0.10, d - 0.04, 0, 1.45)
            for j in range(9):
                for i in range(3):
                    palla(colori[(i + j) % 4], s * (1.60 + 0.36 * i), d, 0.12 + 0.16 * j, 0.034, 8)
    persona("zio_cosimo", "Idle_Loop", 0.4, 0, 0, 0, scala=0.97)
    grembiule(0, 0)
    legno = tinta("tavolo", (0.36, 0.21, 0.10))                        # il banco davanti, con la piramide di pasticciotti
    cubo(tinta("tovaglia", (0.80, 0.78, 0.72)), -0.62, 0.62, 0.30, 0.78, 0.0, 0.94)
    cubo(legno, -0.66, 0.66, 0.27, 0.81, 0.94, 0.965)
    for j, n in enumerate((6, 5, 4, 3, 2, 1)):
        for i in range(n):
            for q in range(3 - (j > 1) - (j > 3)):
                dolcetto((i - (n - 1) / 2) * 0.128, 0.68 - 0.09 * q, 0.965 + 0.040 * j, 0.1 * ((i + j) % 3 - 1), 1.1)
    oro = tinta("coppa", (0.85, 0.55, 0.10), 0.12, 0.25)
    for s in (-1, 1):
        for z, a in ((0.97, 0.055), (1.03, 0.018), (1.10, 0.018), (1.17, 0.060), (1.25, 0.082)):
            o = palla(oro, s * 0.50, 0.55, z, 1, 18)
            o.scale = (a, a, 0.055)
    scatta("premio", (0.0, 4.3, 1.55), (0, 0, 1.45), 86, 76, 88)


def arcate(x0, d, larghi, seme=0, alto=1.45):
    """un arco di luminarie: giri di lampadine colorate su due piedritti."""
    colori = [tinta("lume%d" % i, c, 0.9) for i, c in enumerate(((1.0, 0.72, 0.24), (0.95, 0.16, 0.10), (0.20, 0.75, 0.30), (0.22, 0.44, 1.0)))]
    bianco = tinta("telaio", (0.62, 0.60, 0.54))
    for k, q in enumerate(larghi):
        for i in range(int(12 * q) + 9):
            a = math.pi * i / (int(12 * q) + 8)
            palla(colori[(k + seme) % 4], x0 + q * math.cos(a), d, alto + q * math.sin(a), 0.042, 8)
    for s in (-1, 1):
        cubo(bianco, *sorted((x0 + s * (larghi[0] - 0.05), x0 + s * (larghi[-1] + 0.06))), d - 0.10, d - 0.04, 0, alto)
        for j in range(int(alto / 0.16)):
            for i, q in enumerate(larghi):
                palla(colori[(i + j) % 4], x0 + s * q, d, 0.12 + 0.16 * j, 0.034, 8)


def festa():
    """Scrascia alla festa che ha pagato lui, fra Lu Scarpone e il capobanda."""
    scena(((0.10, 0.11, 0.22), (0.035, 0.045, 0.13)), 1.0, (2.4, (0.3, 1.0, 0.8), (1.0, 0.92, 0.80)))
    cubo(terreno("chianche", (0.42, 0.36, 0.28), (0.32, 0.27, 0.21), 1.5), -30, 30, -20, 20, -0.1, 0)
    arcate(0, -2.6, (1.75, 2.10, 2.45, 2.80), 0)
    for s in (-1, 1):
        arcate(s * 4.6, -2.8, (0.95, 1.25, 1.55), 1, 1.2)
    arcate(0, -5.6, (1.30, 1.70, 2.10), 2, 2.4)
    persona("spada", "Idle_Loop", 0.5, 0, 0.25, 2)
    persona("scarpone", "Idle_FoldArms_Loop", 0.4, -0.86, -0.05, -10)
    persona("bandista_04", "Idle_Loop", 0.8, 0.86, -0.05, 12, tex="capubanda_tex")
    scatta("festa", (0.1, 6.4, 1.55), (0, 0, 1.62), 52, 124, 88)


def erede():
    """Scrascia e Junior il giorno che hanno aperto il lido."""
    scena(((0.70, 0.86, 0.94), (0.16, 0.42, 0.80)), 0.9, (3.8, (0.7, 1.0, 1.0)))
    cubo(terreno("sabbia", lin((236, 212, 168)), lin((224, 196, 150)), 2.4), -30, 30, -5, 20, -0.1, 0)
    cubo(terreno("acqua", lin((54, 176, 190)), lin((90, 200, 206)), 0.5), -80, 80, -26, -5, -0.13, -0.03)
    cubo(tinta("largo", lin((24, 96, 160))), -160, 160, -160, -26, -0.13, -0.03)
    legno, telo = tinta("palo", lin((206, 176, 130))), tinta("telo", (0.86, 0.85, 0.80))
    for x in (-1.9, 1.9):                                              # il portale del lido
        cubo(legno, x - 0.07, x + 0.07, -2.2, -2.06, 0, 2.55)
    cubo(telo, -2.1, 2.1, -2.18, -2.06, 2.12, 2.62)
    scritta("LIDO JUNIOR", 0, -2.04, 2.36, 0.34, tinta("blu", (0.02, 0.10, 0.34)))
    persona("folla_elegante_01", "Idle_Loop", 0.3, 0.40, 0.0, 8)
    persona("spada", "Idle_FoldArms_Loop", 0.5, -0.38, 0.10, -8)
    filo(tinta("nastro", ROSSO), [(-1.85, 0.62, 0.98), (-0.9, 0.66, 0.90), (0, 0.68, 0.88), (0.9, 0.66, 0.90), (1.85, 0.62, 0.98)], 0.022)
    scatta("erede", (0.1, 5.4, 1.50), (0, 0, 1.40), 56, 104, 82)


def sposi():
    """i due di Milano, di spalle davanti agli ulivi: la foto che si fanno fare tutti."""
    scena(((0.92, 0.76, 0.56), (0.40, 0.50, 0.74)), 0.9, (3.0, (-0.8, 0.9, 0.5), (1.0, 0.84, 0.62)))
    cubo(terreno("terra", lin((176, 104, 66)), lin((150, 86, 54)), 1.4), -40, 40, -40, 20, -0.1, 0)
    r = random.Random(8)
    for j in range(4):
        for i in range(26):
            o = palla(tinta("sasso%d" % (i % 3), ((0.62, 0.56, 0.44), (0.54, 0.49, 0.39), (0.68, 0.62, 0.50))[i % 3], ruvido=1.0), -3.2 + 0.25 * i + 0.12 * (j % 2), -1.6 + r.uniform(-0.05, 0.05), 0.12 + 0.20 * j, 1, 8)
            o.scale = (r.uniform(0.12, 0.17), 0.14, r.uniform(0.09, 0.13))
    for x, y, q in ((-2.4, -5.0, 1.1), (2.6, -6.2, 1.2), (0.2, -10, 1.3)):
        ulivo(x, y, int(x * 7), q)
    persona("folla_donna_02", "Idle_Loop", 0.4, -0.26, 0.0, 172, (BIANCO, BIANCO, BIANCO, None), scala=0.97)
    persona("folla_elegante_01", "Idle_Loop", 0.9, 0.30, 0.0, 186)
    for m, profilo, pieghe, fondo, da, a in (
            (tinta("abito", (0.84, 0.83, 0.80), ruvido=0.9), [(1.34, 0.165, 0.135, 0.0), (1.20, 0.155, 0.135, 0.0), (1.04, 0.150, 0.140, 0.01), (0.86, 0.20, 0.19, 0.0), (0.45, 0.28, 0.27, -0.02), (0.02, 0.42, 0.46, -0.12)], 13, 0.07, 0, 2 * math.pi),
            (tinta("velo", (0.90, 0.89, 0.87), ruvido=1.0), [(1.66, 0.075, 0.095, 0.0), (1.56, 0.115, 0.125, -0.02), (1.42, 0.19, 0.16, -0.06), (1.28, 0.21, 0.18, -0.08), (0.80, 0.26, 0.23, -0.11), (0.03, 0.40, 0.46, -0.34)], 9, 0.10, math.radians(188), math.radians(352))):
        veste(m, profilo, pieghe, fondo, 0.0, da, a)
        o = [q for q in bpy.context.scene.collection.all_objects if q.name.startswith("veste")][-1]
        o.location, o.rotation_euler = (-0.26, 0.0, 0), (0, 0, math.radians(172))
    scatta("sposi", (0.0, 4.6, 1.45), (0, 0, 1.16), 74, 72, 96)


SCATTI = {"galatina_bar": (squadra, vecchia, partita, gol, sagra, santino), "galatina_casa_nonna": (nozze, uliveto, torino, mare, ritratto),
          "galatina_pasticceria": (fondazione, fatia, premio), "masseria_li_ragni": (festa, erede, sposi)}


def main():
    global USCITA
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for luogo, scatti in SCATTI.items():
        USCITA = os.path.join(QUI, "sorgenti", luogo, "foto")
        for f in scatti:
            if f.__name__ in args or luogo in args or not args:
                f()
                print("foto:", f.__name__)


if __name__ == "__main__":
    main()
