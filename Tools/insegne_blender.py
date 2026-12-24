"""Insegne dei negozi senza IA: scritte e pannelli in rilievo con materiali veri (legno, marmo, ottone, neon, cassonetto), da Blender.

Uso:  blender -b --python Tools/insegne_blender.py -- <cartella> [id...]
      scrive <cartella>/<id>.png, 1024x320 con sfondo trasparente = 3,2 x 1 m sulla facciata, come le vuole il gioco.
      Per metterla nel gioco: copiarla in Tools/grafiche_ia/insegne/ e in Assets/Salento/Resources/Salento/Insegne/.
Le misure sono in metri, col centro dell'insegna nello zero. Un'insegna nuova è una funzione in fondo, aggiunta a INSEGNE con
l'id del negozio (Tools/negozi_<paese>.json). Circa mezzo minuto l'una: conviene lanciarne poche per volta, in parallelo.
Le scritte passano da Tools/lettere.py, che ha bisogno di python3 con le sue librerie. Metodo: skill salento-grafiche.
"""
import json
import math
import os
import subprocess
import sys

import bpy
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))


def scena(luce=1., cielo=1., vista="Standard"):
    """Tela vuota vista dall'alto, un cielo da riflettere, luce grande da in alto a sinistra. vista "AgX" per il neon."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CYCLES", 40, True, 5
    s.render.film_transparent, s.render.resolution_x, s.render.resolution_y = True, 1024, 320
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = vista
    if vista == "AgX":
        s.view_settings.look = "AgX - Medium High Contrast"
    else:
        s.view_settings.exposure = -.55
    cam = bpy.data.cameras.new("camera")
    cam.type, cam.ortho_scale = "ORTHO", 3.2
    s.camera = bpy.data.objects.new("camera", cam)
    s.camera.location = (0, 0, 5)
    s.collection.objects.link(s.camera)
    s.world = bpy.data.worlds.new("cielo")
    s.world.use_nodes = True
    n, l = s.world.node_tree.nodes, s.world.node_tree.links
    tc, sep, quota, rampa = (n.new("ShaderNode" + x) for x in ("TexCoord", "SeparateXYZ", "MapRange", "ValToRGB"))
    quota.inputs[1].default_value = -1
    l.new(tc.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs[1], quota.inputs[0])
    l.new(quota.outputs[0], rampa.inputs[0])
    l.new(rampa.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = cielo
    e = rampa.color_ramp.elements
    e[0].color, e[1].color = (.10, .085, .07, 1), (.75, .85, 1, 1)
    for p, c in ((.40, (.16, .14, .12, 1)), (.47, (.05, .05, .055, 1)), (.53, (.85, .86, .88, 1)), (.70, (1.1, 1.12, 1.15, 1))):
        e.new(p).color = c
    for dove, lato, forza, col in (((-1.6, 2.4, 2.2), .5, 130, (1, .95, .86)), ((2.5, -1, 3), 2.5, 18, (.8, .9, 1))):
        a = bpy.data.lights.new("luce", "AREA")
        a.size, a.energy, a.color = lato, forza * luce, col
        o = bpy.data.objects.new("luce", a)
        o.location, o.rotation_euler = dove, (-Vector(dove)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)


def materiale(col, metallo=0., ruvido=.4, col2=None, scala=(3, 3, 3), sporco=.35, rilievo=0., acceso=0., lucido=0., vene=None):
    """Colore (con un secondo colore a macchie, o a venature se scala è allungata), sporco che cola, vernice lucida, luce propria.
    vene: (colore, scala) per il marmo."""
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b, tc = n["Principled BSDF"], n.new("ShaderNodeTexCoord")
    b.inputs["Metallic"].default_value, b.inputs["Coat Weight"].default_value = metallo, lucido

    def rumore(sc, dettaglio=6, storto=0.):
        mp, x = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value = sc
        x.inputs["Scale"].default_value, x.inputs["Detail"].default_value, x.inputs["Distortion"].default_value = 1, dettaglio, storto
        l.new(tc.outputs["Object"], mp.inputs[0])
        l.new(mp.outputs[0], x.inputs[0])
        return x.outputs[0]

    def scalino(v, a, z, fino=1.):
        r = n.new("ShaderNodeMapRange")
        r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[4].default_value = a, z, fino
        l.new(v, r.inputs[0])
        return r.outputs[0]

    def mescola(quanto, a, c):
        x = n.new("ShaderNodeMix")
        x.data_type = "RGBA"
        for i, v in ((0, quanto), (6, a), (7, c)):
            if isinstance(v, bpy.types.NodeSocket):
                l.new(v, x.inputs[i])
            else:
                x.inputs[i].default_value = (*v, 1)
        return x.outputs[2]
    c, grana = col, rumore(scala, 8, .4)
    if col2:
        c = mescola(scalino(grana, .36, .64), col, col2)
    if vene:                                         # dove il rumore passa per la metà: linee sottili e irregolari
        meno, ass = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
        meno.operation, ass.operation, meno.inputs[1].default_value = "SUBTRACT", "ABSOLUTE", .5
        l.new(rumore(vene[1], 10, 1.6), meno.inputs[0])
        l.new(meno.outputs[0], ass.inputs[0])
        c = mescola(scalino(ass.outputs[0], .022, 0, .65), c, vene[0])
    if sporco:
        c = mescola(scalino(rumore((14, 1.1, 3), 5), .5, .78, sporco), c, (.16, .12, .08))
        c = mescola(scalino(rumore((2.3, 2.3, 2.3), 8), .52, .75, sporco * .7), c, (.22, .18, .12))
    opaco = n.new("ShaderNodeMapRange")
    opaco.inputs[3].default_value, opaco.inputs[4].default_value = max(.03, ruvido - .1), min(1, ruvido + .18)
    l.new(rumore((5, 5, 5), 9), opaco.inputs[0])
    l.new(opaco.outputs[0], b.inputs["Roughness"])
    for presa in ("Base Color", "Emission Color") if acceso else ("Base Color",):
        if isinstance(c, tuple):
            b.inputs[presa].default_value = (*c, 1)
        else:
            l.new(c, b.inputs[presa])
    b.inputs["Emission Strength"].default_value = acceso
    if rilievo:
        bu = n.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = rilievo, .01
        l.new(grana, bu.inputs["Height"])
        l.new(bu.outputs[0], b.inputs["Normal"])
    return m


def forma(anelli, mat, z=0., alto=.02, smusso=.006, x=0., y=0.):
    """Lastra dalla sagoma data (il secondo anello, se c'è, è il buco), appoggiata a quota z e con lo spigolo smussato."""
    cu = bpy.data.curves.new("forma", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", alto / 2, smusso, 4
    for a in anelli:
        s = cu.splines.new("POLY")
        s.points.add(len(a) - 1)
        for p, (px, py) in zip(s.points, a):
            p.co = (px, py, 0, 1)
        s.use_cyclic_u = True
    cu.materials.append(mat)
    o = bpy.data.objects.new("forma", cu)
    o.location = (x, y, z + alto / 2 + smusso)
    bpy.context.scene.collection.objects.link(o)


def tubi(linee, mat, z, raggio, x=0., y=0.):
    cu = bpy.data.curves.new("tubi", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", raggio, 5, True
    for a in linee:
        s = cu.splines.new("POLY")
        s.points.add(len(a) - 1)
        for p, (px, py) in zip(s.points, a):
            p.co = (px + x, py + y, z, 1)
    cu.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("tubi", cu))


def lettere(**arg):
    pulito = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}      # non il Python di Blender
    return json.loads(subprocess.check_output(["python3", os.path.join(QUI, "lettere.py"), json.dumps(arg)], env=pulito))


def scritta(t, font, x, y, z, alto, smusso, mat, larg, spazio=0., peso=None, grasso=0.):
    """grasso: metri in più sul bordo, per i caratteri con le aste sottili (se no lo smusso se le mangia)."""
    forma(lettere(testo=t, font=font, larg=larg, spazio=spazio, peso=peso, allarga=grasso - smusso * .7), mat, z, alto, smusso, x, y)


def rett(w, h, r):
    p = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        p += [(cx + r * math.cos(math.radians(a + 9 * i)), cy + r * math.sin(math.radians(a + 9 * i))) for i in range(11)]
    return p


def telaio(w, h, r, largo):
    return [rett(w, h, r), rett(w - 2 * largo, h - 2 * largo, max(.005, r - .01))[::-1]]


def cerchio(cx, cy, rx, ry=None, n=32, da=0., a=360.):
    return [(cx + rx * math.cos(math.radians(da + (a - da) * i / n)), cy + (ry or rx) * math.sin(math.radians(da + (a - da) * i / n))) for i in range(n + 1)]


# ---------------------------------------------------------------- le insegne, una per tipo
def real_scalone():
    """Lettere lucide su pannello crema in una cornice di legno, anni '60."""
    scena()
    legno = materiale((.16, .055, .02), 0, .35, (.05, .016, .007), (1.2, 26, 6), .25, .35, lucido=.4)
    crema = materiale((.86, .74, .50), 0, .3, (.76, .62, .38), (2, 2, 2), .4)
    rosso = materiale((.33, .008, .03), 0, .12, sporco=.06, lucido=1)
    oro, bruno = materiale((.80, .50, .16), 1, .24, sporco=.15), materiale((.16, .05, .02), sporco=0)
    forma(telaio(3.1, .9, .03, .12), legno, 0, .05, .022)
    forma([rett(2.95, .75, .01)], crema, -.03, .02, .001)
    forma(telaio(2.80, .60, .02, .0125), oro, 0, .004, .002)
    scritta("Pasticceria", "Playball-Regular.ttf", -.85, .07, 0, .002, .0005, bruno, .90, grasso=.0015)
    scritta("pasticciotti · dolci salentini", "Poppins-Medium.ttf", -.85, -.17, 0, .001, .0004, bruno, .92, .03, grasso=.0010)
    scritta("Scalone", "Lobster-Regular.ttf", .46, .035, 0, .03, .013, rosso, 1.55)


def real_cose_costose():
    """Lettere d'ottone su una lastra di marmo."""
    scena()
    marmo = materiale((.88, .87, .84), 0, .16, (.72, .72, .72), (1.6, 2.6, 2), .10, lucido=.4, vene=((.23, .23, .25), (1.1, 2.3, 1)))
    ottone = materiale((.72, .40, .10), 1, .2, sporco=.10)
    bronzo = materiale((.20, .10, .025), .3, .4, sporco=.05)       # scritta piccola: scura, se no sul marmo sparisce
    forma([rett(3.0, .86, .015)], marmo, 0, .04, .008)
    scritta("Cose Costose", "Cinzel.ttf", 0, .075, .075, .034, .005, ottone, 2.3, .03, 900, .004)
    scritta("ORO · ARGENTO", "Cinzel.ttf", 0, -.245, .057, .003, .0008, bronzo, 1.02, .12, 700, .0024)
    for s in (-1, 1):
        forma([rett(.72, .008, .002)], ottone, .06, .004, .002, s * .98, -.245)
        for t in (-1, 1):
            forma([cerchio(0, 0, .022)], ottone, .056, .006, .008, s * 1.42, t * .35)


def real_pizza_follia():
    """Neon: la luce la fanno i tubi, tutto il resto è scuro."""
    scena(.35, .22, "AgX")
    nero, ferro = materiale((.018, .018, .022), 0, .35, sporco=.12, lucido=.3), materiale((.45, .45, .47), 1, .3)
    rosso = materiale((1, .035, .03), sporco=0, acceso=7)
    verde, giallo = materiale((.03, 1, .16), sporco=0, acceso=4.5), materiale((1, .45, .04), sporco=0, acceso=5)
    forma([rett(3.1, .92, .05)], nero, 0, .05, .012)
    forma(telaio(3.12, .94, .06, .035), ferro, .05, .02, .006)
    tubi(lettere(testo="Pizza Follia", font="Pacifico-Regular.ttf", larg=2.27, neon=True), rosso, .115, .0105, -.27)
    tubi([[(-1.35, y), (.95, y)] for y in (-.36, .37)], verde, .10, .008)
    tubi([[(-.22, .17), (0, -.28), (.22, .17)], cerchio(0, .15, .24, .075, 24, 0, 180), [(-.24, .15), (.24, .15)]], giallo, .11, .0105, 1.18)
    tubi([cerchio(-.07, .08, .04), cerchio(.075, .06, .035), cerchio(0, -.08, .03)], rosso, .11, .008, 1.18)


def real_tuttocento():
    """Cassonetto luminoso: telaio d'alluminio e plastica che fa un po' di luce."""
    scena(.75, .75)
    alluminio = materiale((.55, .55, .56), 1, .36, sporco=.4)
    giallo = materiale((.95, .50, .012), 0, .25, (.90, .56, .05), (1.2, 1.2, 1), .22, acceso=.55, lucido=.3)
    rosso = materiale((.62, .008, .008), 0, .3, (.52, .02, .012), sporco=.10, acceso=.3)
    forma(telaio(3.12, .94, .02, .07), alluminio, 0, .09, .01)
    forma([rett(3.02, .84, .01)], giallo, 0, .03, .001)
    scritta("TUTTOCENTO", "TitanOne-Regular.ttf", 0, .075, .032, .003, .002, rosso, 2.55)
    scritta("casalinghi · regali", "Poppins-Medium.ttf", 0, -.25, .032, .002, .001, rosso, 1.3)


INSEGNE = {f.__name__: f for f in (real_scalone, real_cose_costose, real_pizza_follia, real_tuttocento)}

if __name__ == "__main__":
    cartella, *quali = sys.argv[sys.argv.index("--") + 1:]
    for nome in quali or INSEGNE:
        INSEGNE[nome]()
        bpy.context.scene.render.filepath = os.path.join(os.path.abspath(cartella), nome + ".png")
        bpy.ops.render.render(write_still=True)
