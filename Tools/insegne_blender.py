"""Attrezzi per fare le insegne dei negozi senza IA: lettere e pannelli in rilievo con materiali veri, disegnati da Blender.

Non si lancia da solo: lo usano Tools/insegne_officina.py e i Tools/insegne_vere*.py, dove c'è una funzione per insegna. Le misure sono in metri, col centro
dell'insegna nello zero, x a destra, y in alto e z verso chi guarda.
Le scritte e le figure passano da Tools/lettere.py, che ha bisogno di python3 con le sue librerie. Metodo: skill salento-grafiche.
"""
import json
import math
import os
import random
import subprocess
import sys

import bpy
from mathutils import Vector

ABRIL, ALFA, ANTON, ARCHIVO, BUNGEE = "AbrilFatface.ttf", "AlfaSlabOne.ttf", "Antonio-Bold.ttf", "ArchivoBlack.ttf", "Bungee.ttf"
CAVEAT, CINZEL, COMFORTAA, FREDOKA = "CaveatBrush.ttf", "Cinzel.ttf", "Comfortaa-Bold.ttf", "Fredoka-SemiBold.ttf"
GREAT, JOSEFINO, KAUSHAN = "GreatVibes.ttf", "JosefinSans-SemiBold.ttf", "KaushanScript.ttf"
LILITA, LOBSTER, META, OLEO, OSWALD = "LilitaOne.ttf", "Lobster-Regular.ttf", "Metamorphous.ttf", "OleoScript-Bold.ttf", "Oswald.ttf"
PACIFICO, PLAYBALL, PLAYFAIR, POPPINS = "Pacifico-Regular.ttf", "Playball-Regular.ttf", "PlayfairDisplay-Bold.ttf", "Poppins-Medium.ttf"
RACING, RIGHTEOUS, RYE, SANSITA = "RacingSansOne.ttf", "Righteous.ttf", "Rye.ttf", "SansitaSwashed-Bold.ttf"
TITAN, YESTER = "TitanOne-Regular.ttf", "Yesteryear.ttf"


QUI = os.path.dirname(os.path.abspath(__file__))


PROVA = "--prova" in sys.argv        # metà grandezza e pochi campioni: per guardare la composizione in pochi secondi


def scena(luce=1., cielo=1., vista="Standard", tela=(3.2, 1.), px=320):
    """Tela vuota vista di fronte, un cielo da riflettere, luce grande da in alto a sinistra. vista "AgX" per il neon.
    tela in metri; le insegne a bandiera sono piccole e si fanno a 800 px al metro."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CYCLES", 10 if PROVA else 36, True, 4
    s.render.resolution_percentage = 50 if PROVA else 100
    s.render.film_transparent, s.render.resolution_x, s.render.resolution_y = True, round(tela[0] * px), round(tela[1] * px)
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = vista
    if vista == "AgX":
        s.view_settings.look = "AgX - Medium High Contrast"
    else:
        s.view_settings.exposure = -.55
    cam = bpy.data.cameras.new("camera")
    cam.type, cam.ortho_scale = "ORTHO", max(tela)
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
    for p, c in ((.34, (.16, .14, .12, 1)), (.41, (.05, .05, .055, 1)), (.485, (.85, .86, .88, 1)), (.68, (1.1, 1.12, 1.15, 1))):
        e.new(p).color = c
    for dove, lato, forza, col in (((-1.6, 2.4, 2.2), .5, 130, (1, .95, .86)), ((2.5, -1, 3), 2.5, 18, (.8, .9, 1))):
        a = bpy.data.lights.new("luce", "AREA")
        a.size, a.energy, a.color = lato, forza * luce, col
        o = bpy.data.objects.new("luce", a)
        o.location, o.rotation_euler = dove, (-Vector(dove)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)


def materiale(col, metallo=0., ruvido=.4, col2=None, scala=(3, 3, 3), sporco=.35, rilievo=0., acceso=0., lucido=0., vene=None, scrosta=None):
    """Colore (con un secondo colore a macchie, o a venature se scala è allungata), sporco che cola, vernice lucida, luce propria.
    vene: (colore, scala) per il marmo; scrosta: (colore sotto, quanta ne è saltata da 0 a 1) per la vernice vecchia."""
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
    if scrosta:
        c = mescola(scalino(rumore((3.1, 4.3, 3), 12, .6), .70 - scrosta[1] * .25, .71 - scrosta[1] * .25), c, scrosta[0])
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


def tubi(linee, mat, z, raggio, x=0., y=0., fine=1.):
    """Tubi lungo le linee date. fine: quanto è grosso l'ultimo punto rispetto al primo (0,2 per code, tentacoli, rami)."""
    cu = bpy.data.curves.new("tubi", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", raggio, 5, True
    for a in linee:
        s = cu.splines.new("POLY")
        s.use_cyclic_u = len(a) > 3 and math.dist(a[0], a[-1]) < 1e-4                         # un anello si chiude davvero: coi due capi accostati resta un taglietto
        a = a[:-1] if s.use_cyclic_u else a
        s.points.add(len(a) - 1)
        for i, (p, (px, py)) in enumerate(zip(s.points, a)):
            p.co, p.radius = (px + x, py + y, z, 1), 1 + (fine - 1) * i / max(1, len(a) - 1)
    cu.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("tubi", cu))


FATTE = {}


def lettere(**arg):
    chiave = json.dumps(arg, sort_keys=True)
    if chiave not in FATTE:
        pulito = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}      # non il Python di Blender
        FATTE[chiave] = json.loads(subprocess.check_output(["python3", os.path.join(QUI, "lettere.py"), json.dumps(arg)], env=pulito))
    return FATTE[chiave]


# come sta un pezzo sul pannello: spessore, smusso, distacco
MAGRI = {"AbrilFatface.ttf": .0035, "PlayfairDisplay-Bold.ttf": .004, "VollkornSC-Bold.ttf": .004, "Cinzel.ttf": .003}   # aste sottili: metri in più
STILI = {"dipinta": (.0008, .0004, 0), "rilievo": (.012, .0025, 0), "gonfia": (.018, .012, 0), "scatola": (.034, .003, .016)}


def pezzo(anelli, mat, z, stile="dipinta", x=0., y=0.):
    alto, smusso, stacco = STILI[stile]
    forma(anelli, mat, z + stacco, alto, smusso, x, y)


def gira(anelli, gradi=0., specchio=False):
    c, s, m = math.cos(math.radians(gradi)), math.sin(math.radians(gradi)), -1 if specchio else 1
    return [[(m * x * c - y * s, m * x * s + y * c) for x, y in a] for a in anelli]


def arco(r):
    """Per testo(piega=...): scritta lungo un cerchio di raggio r (metri). Positivo: gobba in su; negativo: sorriso."""
    return lambda x, y: ((r + y) * math.sin(x / r), (r + y) * math.cos(x / r) - r)


def pancia(mezza, k):
    """Per testo(piega=...): lettere più alte in mezzo (k positivo) o ai lati (negativo). mezza: metà della larghezza."""
    return lambda x, y: (x, y * (1 + k * (1 - (x / mezza)**2)))


def testo(t, font, x, y, z, larg, mat, stile="dipinta", alt=None, spazio=0., peso=None, grasso=0., ancora="c", contorno=None, piega=None, gradi=0.):
    """Scritta larga al massimo `larg` e alta al massimo `alt`. ancora "s" o "d": x è il bordo sinistro o destro.
    grasso: metri in più sul bordo, per le aste sottili (se no lo smusso se le mangia). contorno: (materiale, metri) dipinto sotto.
    piega: funzione che sposta i punti (arco, pancia); gradi: tutta storta."""
    storta = lambda a: gira([[piega(*p) for p in r] for r in a] if piega else a, gradi)
    arg = dict(testo=t, font=font, larg=larg, alt=alt, spazio=spazio, peso=peso)
    if stile != "gonfia":
        arg["tondo"] = .0008 if stile == "dipinta" else .0015
        grasso = max(grasso, MAGRI.get(font, 0) * (.4 if stile == "dipinta" else 1))
    if piega:
        arg["fitto"] = .02
    a = lettere(allarga=grasso - STILI[stile][1] * .7, **arg)
    mezza = max(p[0] for r in a for p in r)
    x += {"c": 0, "s": mezza, "d": -mezza}[ancora]
    if contorno:
        pezzo(storta(lettere(allarga=grasso + contorno[1], **arg)), contorno[0], z, "dipinta", x, y)
        z += .0018
    pezzo(storta(a), mat, z, stile, x, y)
    return x - mezza, x + mezza


def fig(nome, x, y, z, larg, mat, alt=None, stile="dipinta", gradi=0., specchio=False, fondo=None, grasso=0., cima=None):
    """Figura da Tools/sorgenti/insegne. fondo: materiale della sagoma piena dietro, così i vuoti prendono un secondo colore.
    cima: (materiale, quota) per i pezzi staccati che stanno più in alto, da -0,5 a 0,5 dell'altezza (le foglie dell'uva)."""
    if fondo:
        pezzo(gira(lettere(figura=nome, larg=larg, alt=alt, pieno=True, allarga=.003), gradi, specchio), fondo, z, "dipinta", x, y)
        z += .0018
    a = lettere(figura=nome, larg=larg, alt=alt, allarga=grasso - STILI[stile][1] * .7)
    if cima:
        alta = 2 * max(q[1] for b in a for q in b)
        su = [b for b in a if sum(q[1] for q in b) / len(b) > cima[1] * alta]
        pezzo(gira(su, gradi, specchio), cima[0], z, stile, x, y)
        a = [b for b in a if b not in su]
    pezzo(gira(a, gradi, specchio), mat, z, stile, x, y)


def tinta(esa, k=1.25):
    """Colore da "#rrggbb", un po' più chiaro perché la scena lo scurisce."""
    v = [int(esa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(min(1., (c / 12.92 if c <= .04045 else ((c + .055) / 1.055)**2.4) * k) for c in v)


def scuro(c, k=.75):
    return tuple(v * k for v in c)


CREMA, BIANCO, NERO = tinta("#f3e6c8"), tinta("#f4f2ea", 1.1), (.02, .02, .022)


# --- forme
def rett(w, h, r=.004):
    p = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        p += [(cx + r * math.cos(math.radians(a + 9 * i)), cy + r * math.sin(math.radians(a + 9 * i))) for i in range(11)]
    return p


def telaio(w, h, r, largo):
    return [rett(w, h, r), rett(w - 2 * largo, h - 2 * largo, max(.005, r - .01))[::-1]]


def cerchio(cx, cy, rx, ry=None, n=32, da=0., a=360.):
    return [(cx + rx * math.cos(math.radians(da + (a - da) * i / n)), cy + (ry or rx) * math.sin(math.radians(da + (a - da) * i / n))) for i in range(n + 1)]


def disco(cx, cy, rx, ry=None):
    return [cerchio(cx, cy, rx, ry)[:-1]]


def stella(cx, cy, r, punte=5, dentro=.42, gradi=90.):
    return [[(cx + (r if i % 2 == 0 else r * dentro) * math.cos(math.radians(gradi + 180 * i / punte)),
              cy + (r if i % 2 == 0 else r * dentro) * math.sin(math.radians(gradi + 180 * i / punte))) for i in range(2 * punte)]]


def striscia(punti, largo):
    """Linea spessa col colore piatto, larga `largo` in mezzo e sottile ai capi (pennellata)."""
    su, giu = [], []
    for i, (x, y) in enumerate(punti):
        (x0, y0), (x1, y1) = punti[max(0, i - 1)], punti[min(len(punti) - 1, i + 1)]
        d, w = math.hypot(x1 - x0, y1 - y0) or 1, largo * (.25 + .75 * math.sin(math.pi * i / (len(punti) - 1))) / 2
        su.append((x - (y1 - y0) / d * w, y + (x1 - x0) / d * w))
        giu.append((x + (y1 - y0) / d * w, y - (x1 - x0) / d * w))
    return [su + giu[::-1]]


def margine(anelli, allarga=0., tondo=.002, unione=False, meno=(), dentro=None):
    """La stessa sagoma più larga (o più stretta, col meno): per cornici, filetti e fondi che seguono la forma. unione: prima fonde i pezzi; meno: sagome da togliere; dentro: tiene solo quello che sta in questa."""
    puliti = lambda aa: [[list(p) for p in a] for a in aa]
    return lettere(anelli=puliti(anelli), allarga=allarga, tondo=tondo, unione=unione, meno=puliti(meno), **({"dentro": puliti([dentro])[0]} if dentro else {}))


def lungo(anello, passo):
    """Punti a distanza uguale lungo una sagoma chiusa (lampadine, borchie, cuciture)."""
    giro = list(anello) + [anello[0]]
    tratti = [math.dist(a, b) for a, b in zip(giro, giro[1:])]
    tutto, n = sum(tratti), max(3, round(sum(tratti) / passo))
    out, i, fatto = [], 0, 0.
    for k in range(n):
        s = tutto * k / n
        while i < len(tratti) - 1 and fatto + tratti[i] < s:
            fatto += tratti[i]
            i += 1
        t = (s - fatto) / (tratti[i] or 1)
        out.append((giro[i][0] + (giro[i + 1][0] - giro[i][0]) * t, giro[i][1] + (giro[i + 1][1] - giro[i][1]) * t))
    return out


# --- materiali e supporti: ogni supporto restituisce la quota del suo davanti, dove si appoggiano le scritte
def ottone(sporco=.10):
    return materiale((.72, .40, .10), 1, .2, sporco=sporco)


def oro_dipinto():
    return materiale((.86, .54, .13), .55, .34, (.70, .40, .08), (5, 5, 5), .12)


def ferro(col=(.028, .028, .03)):
    return materiale(col, .5, .5, scuro(col, 1.8), (9, 9, 9), .1, .15)


def vernice(col, sporco=.12, **altro):
    return materiale(col, 0, .42, sporco=sporco, **altro)


def cassonetto(col, w=3.12, h=.94, luce=.45, sporco=.24, col2=None):
    """Cassonetto luminoso: telaio d'alluminio e plastica che fa un po' di luce."""
    forma(telaio(w, h, .02, .06), materiale((.55, .55, .56), 1, .36, sporco=.4), 0, .09, .01)
    forma([rett(w - .08, h - .08, .01)], materiale(col, 0, .25, col2 or scuro(col, .86), (1.2, 1.2, 1), sporco, acceso=luce, lucido=.3), 0, .03, .001)
    return .0325


def fascia(col, bordo=None, filo=None, w=3.1, h=.9, tondo=.02, **altro):
    """Pannello verniciato, con una cornicetta (bordo) e un filetto dipinto (filo)."""
    altro = {"sporco": .28, "rilievo": .06, **altro}
    forma([rett(w, h, tondo)], materiale(col, 0, .42, scuro(col, .82), (2.2, 2.2, 2.2), **altro), 0, .028, .006)
    if bordo:
        forma(telaio(w, h, tondo, .042), bordo, .034, .008, .007)
    if filo:
        forma(telaio(w - .15, h - .15, tondo, .007), filo, .04, .0008, .0004)
    return .0405


def tavola(col, col2, w=3.1, h=.9, assi=3, vivo=0., sporco=.3, **altro):
    """Assi di legno, ognuna con le sue venature. vivo: quanto è irregolare il bordo, in metri."""
    m = materiale(col, 0, .5, col2, (1.1, 24, 6), sporco, .5, **altro)
    onda = lambda x, k: vivo * (math.sin(x * 2.3 + k) * .5 + math.sin(x * 5.9 + k * 3) * .3 + math.sin(x * 13 + k * 7) * .2)
    alta = h / assi
    for i in range(assi):
        a, b, n = -h / 2 + i * alta + .003, -h / 2 + (i + 1) * alta - .003, 60
        fine = [w / 2 + vivo * .8 * math.sin(i * 4.1 + k) for k in (0, 2)]
        giu = [(-fine[0] + (fine[0] + fine[1]) * k / n, a + (onda(k / 9, 1) if i == 0 else 0)) for k in range(n + 1)]
        su = [(-fine[0] + (fine[0] + fine[1]) * k / n, b + (onda(k / 9, 5) if i == assi - 1 else 0)) for k in range(n + 1)]
        forma([[(x + 9.7 * i, y) for x, y in giu + su[::-1]]], m, .002 * (i % 2), .03, .007, -9.7 * i)
    return .0465


def legno(col, col2, sporco=.3, **altro):
    return materiale(col, 0, .5, col2, (1.1, 24, 6), sporco, .5, **altro)


def sagoma(anelli, col, bordo=None, filo=None, largo=.042, alto=.028, **altro):
    """Come fascia, ma della forma che si vuole: arco, ovale, freccia, pesce. col: colore o materiale. Più pezzi insieme: prima margine(..., unione=True)."""
    altro = {"sporco": .28, "rilievo": .06, **altro}
    m = col if isinstance(col, bpy.types.Material) else materiale(col, 0, .42, scuro(col, .82), (2.2, 2.2, 2.2), **altro)
    forma(anelli, m, 0, alto, .006)
    if bordo:
        forma(margine(anelli, .004) + margine(anelli, -largo), bordo, alto + .006, .008, .007)
    if filo:
        forma(margine(anelli, -.075) + margine(anelli, -.082), filo, alto + .012, .0008, .0004)
    return alto + .0125


def lampadine(punti, mat, z, raggio=.018):
    """Lampadine tonde. mat: un materiale, o una lista di colori da alternare."""
    import bmesh
    mat, palle = mat if isinstance(mat, list) else [mat], []
    for m in mat:
        me, bm = bpy.data.meshes.new("lampadina"), bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=raggio)
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)
        me.materials.append(m)
        palle.append(me)
    for i, (x, y) in enumerate(punti):
        o = bpy.data.objects.new("lampadina", palle[i % len(palle)])
        o.location = (x, y, z)
        bpy.context.scene.collection.objects.link(o)


def mosaico(w, h, y0, z, zone, fondo, passo=.0205, seme=1):
    """Tessere tagliate a mano. zone: [(anelli, [materiali])], vince la prima che contiene la tessera; fondo: [materiali] per tutto il resto."""
    import numpy as np
    r, nx, ny = random.Random(seme), int(w / passo), int(h / passo)
    X, Y = (v.ravel() for v in np.meshgrid((np.arange(nx) - nx / 2 + .5) * passo, (np.arange(ny) - ny / 2 + .5) * passo + y0))
    quale = np.full(X.shape, len(zone))
    for k in range(len(zone) - 1, -1, -1):
        dentro = np.zeros(X.shape, bool)
        for a in zone[k][0]:
            for (x1, y1), (x2, y2) in zip(a, a[1:] + a[:1]):
                if y1 != y2:
                    dentro ^= ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1) + x1)
        quale[dentro] = k
    pezzi = {}
    for x, y, q in zip(X.tolist(), Y.tolist(), quale.tolist()):
        mat = r.choice(zone[q][1] if q < len(zone) else fondo)
        v, f, _ = pezzi.setdefault(mat.name, ([], [], mat))
        a, storto, n, su = passo * r.uniform(.42, .48), r.uniform(-.10, .10), len(v), z + r.uniform(.006, .009)
        px, py = r.uniform(-.06, .06), r.uniform(-.06, .06)      # ognuna un po' inclinata: così luccicano a caso
        for k, quota in ((1., z - .004), (.84, su)):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                dx, dy = k * a * (sx - sy * storto), k * a * (sy + sx * storto)
                v.append((x + dx, y + dy, quota + (dx * px + dy * py if k < 1 else 0)))
        f += [tuple(n + i for i in c) for c in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    for v, f, mat in pezzi.values():
        me = bpy.data.meshes.new("tessere")
        me.from_pydata(v, [], f)
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("tessere", me))


def pietra(w=3.05, h=.88):
    forma([rett(w, h, .008)], materiale((.80, .66, .43), 0, .85, (.66, .52, .32), (5, 5, 5), .3, .55), 0, .04, .007)
    return .0545

def maiolica(nx=9, ny=3, lato=.304):
    """Piastrelle bianche smaltate, una per una, con le fughe."""
    m = materiale(tinta("#f2f0e6", 1.05), 0, .10, (.80, .82, .84), (3, 3, 3), .1, lucido=1)
    forma([rett(nx * lato - .016, ny * lato - .012, .006)], materiale(tinta("#8f8a7c"), 0, .9, sporco=.2), -.012, .012, .002)
    for i in range(nx):
        for j in range(ny):
            forma([[(p[0] + (i - nx / 2 + .5) * lato, p[1] + (j - ny / 2 + .5) * lato) for p in rett(lato - .010, lato - .010, .008)]], m, .002 * ((i * 7 + j * 3) % 3) / 3, .02, .004)
    return .0305


def lastra(col, vena, w=3.0, h=.86):
    """Marmo lucido con le vene."""
    forma([rett(w, h, .015)], materiale(col, 0, .16, scuro(col, .84), (1.6, 2.6, 2), .10, lucido=.4, vene=(vena, (1.1, 2.3, 1))), 0, .04, .008)
    return .0565


def sotto(t, x, y, z, larg, mat, font=POPPINS, alt=.085, spazio=.04, **altro):
    """La riga piccola sotto il nome: piatta, se no da lontano si impasta."""
    testo(t, font, x, y, z, larg, mat, "dipinta", alt, spazio, grasso=.0012, **altro)


# --- disegni che servono a più insegne
ROSSO, BLU, GIALLO = tinta("#c4281e"), tinta("#1d3f94"), tinta("#f2c230")


def onde(x0, x1, y, mat, z, alta=.014, largo=.020, passo=.055):
    n = int((x1 - x0) / passo * 2)
    pezzo(striscia([(x0 + (x1 - x0) * t / n, y + alta * math.sin(t * math.pi / 2)) for t in range(n + 1)], largo), mat, z)


def curva(punti, chiusa=True, n=8):
    """Linea morbida che passa per tutti i punti dati: per disegnare a mano scarpe, pesci, rami."""
    p, out = list(punti), []
    m = len(p)
    for i in range(m if chiusa else m - 1):
        a, b, c, d = (p[(i + k) % m] if chiusa else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in (j / n for j in range(n)):
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t**2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t**3) for q in (0, 1)))
    return out if chiusa else out + [p[-1]]


def fiore(x, y, r, petali, cuore, z, n=9, giro=0.):
    """Un fiore visto di fronte: n petali e il bottone."""
    for i in range(n):
        forma(gira([cerchio(0, r * .60, r * 1.9 / n, r * .42, 20)[:-1]], 360 * i / n + giro), petali, z + .0012 * (3 if i == n - 1 and i % 3 == 0 else i % 3), .006, .005, x, y)     # l'ultimo non alla quota del primo
    forma(disco(x, y, r * .34), cuore, z + .008, .008, .008)


def sposta(anelli, dx, dy):
    """La stessa sagoma in un altro punto."""
    return [[(x + dx, y + dy) for x, y in a] for a in anelli]


def specchia(meta):
    """La metà destra di una sagoma (dall'alto in basso, x positive) -> la sagoma intera: vasi, campane, colonne."""
    return [list(meta) + [(-x, y) for x, y in list(meta)[::-1]]]


def lettera(c, font, x, y, z, alt, mat, stile="rilievo", larg=1., gradi=0., contorno=None):
    """Una lettera sola, centrata: per quelle messe una per oggetto. Restituisce metà della sua larghezza."""
    arg = dict(testo=c, font=font, larg=larg, alt=alt, spazio=0, peso=None, tondo=.0015)
    a = lettere(allarga=MAGRI.get(font, 0) - STILI[stile][1] * .7, **arg)
    if contorno:
        pezzo(gira(lettere(allarga=contorno[1], **arg), gradi), contorno[0], z, "dipinta", x, y)
        z += .0018
    pezzo(gira(a, gradi), mat, z, stile, x, y)
    return max(q[0] for r in a for q in r)


def in_fila(parola, font, larg, alt, vuoto=.03, altre=None):
    """Lettere una per una, strette quanto serve per stare in `larg`: [(carattere, x, altezza, metà larghezza)], centrate.
    alt: una misura o una lista. vuoto: almeno il doppio del contorno, se no i contorni si toccano e vengono neri. altre: {carattere: metà larghezza} per gli oggetti."""
    alte = alt if isinstance(alt, list) else [alt] * len(parola)
    mezze = [altre[c] if altre and c in altre else .06 if c == " " else
             max(p[0] for q in lettere(testo=c, font=font, larg=1., alt=h, spazio=0, peso=None, tondo=.0015, allarga=0.) for p in q) for c, h in zip(parola, alte)]
    k = min(1., (larg - vuoto * (len(parola) - 1)) / (2 * sum(mezze)))
    x, out = -(2 * k * sum(mezze) + vuoto * (len(parola) - 1)) / 2, []
    for c, h, m in zip(parola, alte, mezze):
        out.append((c, x + k * m, k * h, k * m))
        x += 2 * k * m + vuoto
    return out


def cuciture(anello, mat, z, passo=.07, largo=.011):
    """Punti di filo lungo una sagoma chiusa."""
    p, punti = lungo(anello, passo), []
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        punti += sposta(gira([rett(passo * .60, largo, largo * .4)], math.degrees(math.atan2(y1 - y0, x1 - x0))), (x0 + x1) / 2, (y0 + y1) / 2)
    pezzo(punti, mat, z)


def bandiera(w, h):
    scena(tela=(w, h), px=800)


INSEGNE = {}


def insegna(nome):
    """Decoratore: segna la funzione come insegna del negozio `nome` (l'id in Tools/negozi_<paese>.json)."""
    def segna(f):
        INSEGNE[nome] = f
        return f
    return segna


def disegna_tutte():
    cartella, *quali = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--prova"]
    for nome in quali or INSEGNE:
        INSEGNE[nome]()
        bpy.context.scene.render.filepath = os.path.join(os.path.abspath(cartella), nome + ".png")
        bpy.ops.render.render(write_still=True)
