"""L'officina delle insegne vere: si costruiscono come le farebbe un insegnista, non come un disegno in rilievo.

Assi, cornici a profilo, lettere scatolate staccate dal fondo, staffe, lampade a collo d'oca, cassonetti accesi, neon, lettere incise,
pietra e legno incisi. Lo usa Tools/insegne_vere.py, una funzione per insegna. Misure in metri: x a destra, y in alto, z verso la strada;
il muro sta a z = 0. Si guarda quasi di fronte (INCLINA), col sole velato in alto a sinistra.
Legni, pietre e lamiere sono foto di materiali veri: le scarica Tools/insegne_materiali.py in Tools/ref_models/insegne (non sta nel repository).
Metodo: skill salento-grafiche, insegne-vere.md.
"""
import math
import os
import random
import sys
import traceback
import zlib

import bpy
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_blender import *  # noqa: E402,F403
from insegne_blender import INSEGNE, MAGRI, PROVA, QUI, lettere  # noqa: E402

ROBA, SUPERFICI = os.path.join(QUI, "ref_models", "insegne"), os.path.join(QUI, "sorgenti", "insegne", "superfici")
INCLINA = 2.5                       # gradi: quasi di fronte, come una foto fatta dall'altro lato della strada
LUCI = []                           # gli oggetti accesi: attorno a loro si aggiunge l'alone
ALONE = [0.]
SEME = [0.]                         # cambia con il nome dell'insegna: se no le scheggiature cadono sempre nello stesso posto


def strada(tela=(3.2, 1.3), sole=1., cielo=1., esposizione=-.62, alone=0., px=320, notte=False):
    """La scena: una piazza vera attorno, il muro che prende l'ombra. notte: per il neon, che coi colori di giorno si brucia. alone: quanto sbava la luce dei pezzi accesi (0,3-1)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    LUCI.clear()
    FOTO.clear()
    ALONE[0] = alone
    s = bpy.context.scene
    c = s.cycles
    s.render.engine, c.samples, c.use_denoising, c.max_bounces, c.sample_clamp_indirect, c.transparent_max_bounces = "CYCLES", 14 if PROVA else 20, True, 5, 3, 8
    s.render.resolution_percentage = 50 if PROVA else 100
    s.render.film_transparent, s.render.resolution_x, s.render.resolution_y = True, round(tela[0] * px), round(tela[1] * px)
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = ("AgX", "AgX - Medium High Contrast", esposizione) if notte else ("Standard", "None", esposizione)
    cam, a = bpy.data.cameras.new("camera"), math.radians(INCLINA)
    cam.type, cam.ortho_scale = "ORTHO", max(tela)
    s.camera = bpy.data.objects.new("camera", cam)
    s.camera.location, s.camera.rotation_euler = (0, -8 * math.sin(a), 8 * math.cos(a)), (a, 0, 0)
    s.collection.objects.link(s.camera)
    s.world = bpy.data.worlds.new("cielo")
    s.world.use_nodes = True
    n, l = s.world.node_tree.nodes, s.world.node_tree.links
    tc, alza, volta, im = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeVectorRotate"), n.new("ShaderNodeVectorRotate"), n.new("ShaderNodeTexEnvironment")
    im.image = bpy.data.images.load(os.path.join(SUPERFICI, "cielo.hdr"))
    alza.rotation_type, volta.rotation_type = "X_AXIS", "Z_AXIS"                              # l'alto dell'insegna è y, quello della foto z
    alza.inputs["Angle"].default_value = math.radians(90)
    neutro = n.new("ShaderNodeHueSaturation")                                                  # la luce della piazza è rosata: quasi grigia, se no l'avorio diventa pesca
    neutro.inputs["Saturation"].default_value = .25
    for p, q in ((tc.outputs["Generated"], alza.inputs[0]), (alza.outputs[0], volta.inputs[0]), (volta.outputs[0], im.inputs[0]), (im.outputs[0], neutro.inputs["Color"]), (neutro.outputs[0], n["Background"].inputs[0])):
        l.new(p, q)
    n["Background"].inputs[1].default_value = 1.75 * cielo
    if sole:
        lu = bpy.data.lights.new("sole", "SUN")
        lu.energy, lu.angle, lu.color = 1.35 * sole, math.radians(14), (1, .985, .95)       # sole velato: ombre corte e morbide
        o = bpy.data.objects.new("sole", lu)
        o.rotation_euler = Vector((.28, -.55, -1)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)
    me = bpy.data.meshes.new("muro")
    me.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    muro = metti(bpy.data.objects.new("muro", me))
    muro.is_shadow_catcher = True


def metti(o):
    bpy.context.scene.collection.objects.link(o)
    return o


# --- superfici
FOTO = {}


class Nodi:
    """Un materiale che si monta a pezzi: colore, ruvidezza, rilievi."""

    def __init__(self, nome):
        self.m = bpy.data.materials.new(nome)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links
        self.b = self.n["Principled BSDF"]
        tc, ob, caso = self.n.new("ShaderNodeTexCoord"), self.n.new("ShaderNodeObjectInfo"), self.n.new("ShaderNodeVectorMath")
        caso.operation, caso.inputs[1].default_value = "MULTIPLY_ADD", (7.3 + 11 * SEME[0], 5.1 + 17 * SEME[0], 3.7)         # ogni pezzo, e ogni insegna, prende la foto in un punto diverso
        self.l.new(ob.outputs["Random"], caso.inputs[0])
        self.l.new(tc.outputs["Object"], caso.inputs[2])
        self.dove, self.qui, self.normale = caso.outputs[0], tc.outputs["Object"], None

    def foto(self, nome, metri, gradi=0., colore=False):
        mp, x = self.n.new("ShaderNodeMapping"), self.n.new("ShaderNodeTexImage")
        qui = os.path.join(SUPERFICI, nome + ".jpg")
        x.image = bpy.data.images.load(qui if os.path.exists(qui) else os.path.join(ROBA, nome + ".jpg"), check_existing=True)
        if not colore:
            x.image.colorspace_settings.name = "Non-Color"
        x.projection, x.projection_blend = "BOX", .2
        mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (1 / metri,) * 3, (0, 0, math.radians(gradi + 90))   # Blender la stende girata di un quarto
        self.l.new(self.dove, mp.inputs[0])
        self.l.new(mp.outputs[0], x.inputs[0])
        return x.outputs[0]

    def rumore(self, scala, dettaglio=6):
        mp, x = self.n.new("ShaderNodeMapping"), self.n.new("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value = scala if isinstance(scala, tuple) else (scala,) * 3
        x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = 1, dettaglio
        self.l.new(self.dove, mp.inputs[0])
        self.l.new(mp.outputs[0], x.inputs[0])
        return x.outputs[0]

    def fra(self, v, a, z, da=0., fino=1.):
        r = self.n.new("ShaderNodeMapRange")
        for i, q in ((1, a), (2, z), (3, da), (4, fino)):
            r.inputs[i].default_value = q
        self.l.new(v, r.inputs[0])
        return r.outputs[0]

    def conto(self, op, v, w):
        x = self.n.new("ShaderNodeMath")
        x.operation = op
        for i, q in enumerate((v, w)):
            self._in(q, x.inputs[i])
        return x.outputs[0]

    def _in(self, v, presa):
        if isinstance(v, bpy.types.NodeSocket):
            self.l.new(v, presa)
        else:
            presa.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v

    def mescola(self, quanto, a, c, modo="MIX"):
        x = self.n.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", modo
        for i, v in ((0, quanto), (6, a), (7, c)):
            self._in(v, x.inputs[i])
        return x.outputs[2]

    def rilievo(self, altezza, metri, forza=1.):
        bu = self.n.new("ShaderNodeBump")
        bu.invert, bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = metri < 0, forza, abs(metri)
        self.l.new(altezza, bu.inputs["Height"])
        if self.normale:
            self.l.new(self.normale, bu.inputs["Normal"])
        self.normale = bu.outputs[0]

    def spigoli(self, raggio=.006):
        """1 dove il pezzo fa spigolo: lì la vernice se ne va per prima."""
        bev, geo, pro = self.n.new("ShaderNodeBevel"), self.n.new("ShaderNodeNewGeometry"), self.n.new("ShaderNodeVectorMath")
        bev.samples, bev.inputs[0].default_value, pro.operation = 4, raggio, "DOT_PRODUCT"
        self.l.new(bev.outputs[0], pro.inputs[0])
        self.l.new(geo.outputs["Normal"], pro.inputs[1])
        return self.fra(pro.outputs["Value"], .995, .88)

    def sporca(self, c, quanto, angoli=.05):
        """Lo sporco negli angoli e le colature sotto gli sporti."""
        ao = self.n.new("ShaderNodeAmbientOcclusion")
        ao.samples, ao.inputs["Distance"].default_value = 4, angoli
        c = self.mescola(self.fra(ao.outputs["AO"], .95, .30, 0, min(1, 1.1 * quanto)), c, (.030, .022, .015))
        zone = self.fra(self.rumore((1.4, .8, 1), 4), .42, .68)                                # qua e là, non dappertutto
        c = self.mescola(self.fra(self.rumore((1.1, 1.8, 1), 5), .40, .80, 0, .30 * quanto), c, (.30, .22, .12), "MULTIPLY")
        return self.mescola(self.conto("MULTIPLY", self.fra(self.foto("colate", 2.6), .35, 1., 0, min(1, .5 * quanto)), zone), c, (.16, .115, .070))

    def fine(self, colore, ruvido, metallo=0., vernice=0.):
        self._in(colore, self.b.inputs["Base Color"])
        self._in(ruvido, self.b.inputs["Roughness"])
        self._in(metallo, self.b.inputs["Metallic"])
        self.b.inputs["Specular IOR Level"].default_value = .5 if vernice > .4 else .22       # la vernice opaca riflette poco: se no il nero è grigio
        self.b.inputs["Coat Weight"].default_value, self.b.inputs["Coat Roughness"].default_value = vernice, .10
        if self.normale:
            self.l.new(self.normale, self.b.inputs["Normal"])
        return self.m


def unica(f):
    """La stessa superficie chiesta due volte è lo stesso materiale."""
    def g(*a, **k):
        chiave = (f.__name__, repr(a), repr(sorted(k.items())))
        if chiave not in FOTO:
            FOTO[chiave] = f(*a, **k)
        return FOTO[chiave]
    return g


@unica
def vero(nome, metri=1., gradi=0., tinge=None, forza=.8, luce=1., lucido=0., ruvido=(.35, .8), sporco=.35, fondo=.006):
    """Una superficie fotografata coi suoi colori (legno, pietra, stoffa...). tinge: colore che la vela, forza quanto."""
    t = Nodi(nome)
    c = t.foto(nome, metri, gradi, True)
    if tinge:
        c = t.mescola(forza, c, tinge, "MULTIPLY" if forza > .95 else "COLOR")
    if luce != 1:
        c = t.mescola(1., c, (luce,) * 3, "MULTIPLY")
    try:
        alto = t.foto(nome + "_alto", metri, gradi)
    except RuntimeError:
        alto = c
    t.rilievo(alto, fondo)
    return t.fine(t.sporca(c, sporco), t.fra(alto, 0, 1, *ruvido[::-1]), 0, lucido)


@unica
def dipinto(colore, sotto=None, usura=.5, ruvido=.35, lucido=.25, legno=False, sporco=.35):
    """Vernice vera su lamiera o su legno: sbiadita, graffiata, saltata sugli spigoli. usura da 0 (nuova) a 1 (da buttare)."""
    t = Nodi("dipinto")
    c = t.mescola(t.fra(t.rumore((.8, 1.5, 1), 5), .35, .75, 0, .35 * usura), colore, tuple(.6 * v + .22 for v in colore))
    if legno:                                                                                  # la vena del legno si sente sotto lo smalto
        t.rilievo(t.foto("legno", .8, 90), .0011)
    else:
        t.rilievo(t.rumore(2.2, 3), .004, .5)                                                  # la lamiera non è mai piatta
    c = t.mescola(t.fra(t.foto("graffi", 1.0), .45, 1, 0, .5 * usura), c, tuple(.5 * v + .30 for v in colore))
    via = t.conto("MULTIPLY", t.fra(t.foto("schegge", 1.2), .3, .6), t.fra(t.rumore(1.9, 3), .72 - .20 * usura, .75 - .20 * usura))
    via = t.conto("MAXIMUM", via, t.conto("MULTIPLY", t.spigoli(), t.fra(t.rumore(20, 6), .68 - .22 * usura, .73 - .22 * usura)))
    nudo = sotto or ((.23, .14, .075) if legno else t.mescola(t.fra(t.foto("ruggine", .4), .2, .8), (.10, .042, .020), (.22, .20, .19)))
    c = t.mescola(via, c, nudo)
    t.rilievo(via, -.0009, .7)
    r = t.conto("MAXIMUM", t.fra(t.foto("metallo", .8), 0, 1, min(1, ruvido + .14), max(.05, ruvido - .10)), t.conto("MULTIPLY", via, .8))
    return t.fine(t.sporca(c, sporco), r, 0, lucido)


@unica
def metallo(tipo="ottone", ruvido=None, sporco=.4, macchie=.75):
    """ottone, bronzo, acciaio, cromo, alluminio, ferro, corten, oro (foglia), rame. macchie: quanto è ossidato; sotto 0,25 è lucidato a specchio."""
    colore, scuro_, r = {"ottone": ((.78, .53, .20), (.30, .17, .05), .24), "bronzo": ((.42, .25, .12), (.10, .065, .035), .36), "acciaio": ((.60, .60, .60), (.32, .32, .33), .24),
                         "alluminio": ((.66, .67, .68), (.42, .43, .44), .34), "ferro": ((.060, .058, .058), (.028, .026, .025), .48), "corten": ((.30, .115, .045), (.11, .040, .018), .80),
                         "oro": ((.95, .62, .22), (.62, .34, .09), .26), "cromo": ((.80, .82, .85), (.10, .11, .13), .12), "rame": ((.72, .32, .18), (.22, .10, .06), .30)}[tipo]
    t = Nodi(tipo)
    r = ruvido or r
    if macchie < .25:                                                                          # lucidato: niente grana, solo il cielo chiaro sopra e la strada scura sotto
        sep, ry = t.n.new("ShaderNodeSeparateXYZ"), t.n.new("ShaderNodeValToRGB")
        t.l.new(t.qui, sep.inputs[0])
        t.l.new(t.fra(t.conto("ADD", sep.outputs[1], t.fra(t.rumore((2.2, .6, 1), 2), .3, .7, -.05, .05)), -.30, .30), ry.inputs[0])
        e = ry.color_ramp.elements
        for i, (dove, k) in enumerate(((0, .95), (.30, .62), (.47, .20 if tipo == "cromo" else .55), (.53, 1.), (.75, .78), (1., .50 if tipo == "cromo" else .70))):
            q = e[i] if i < 2 else e.new(dove)
            q.position, q.color = dove, (*(b + (a - b) * k for a, b in zip(colore, scuro_)), 1)
        return t.fine(t.sporca(ry.outputs[0], sporco, .03), t.fra(t.foto("graffi", .7), .3, 1, r, r + .2), .75)
    onda = t.foto("ruggine" if tipo == "corten" else "metallo", .5)
    c = t.mescola(t.fra(onda, .15, .95, 0, macchie), colore, scuro_)
    c = t.mescola(t.conto("MULTIPLY", t.spigoli(.004), .5), c, tuple(min(1, 1.35 * v + .03) for v in colore))
    t.rilievo(onda, .0025 if tipo in ("ferro", "corten", "bronzo") else .0006, .5)
    spa = t.foto("spazzolato", .6)
    return t.fine(t.sporca(c, sporco, .03), t.conto("ADD", t.fra(onda, 0, 1, 0, .22), t.fra(spa, 0, 1, max(.06, r - .06), r + .06)), .0 if tipo == "corten" else .85 if tipo == "ferro" else 1)


@unica
def liscio(colore, ruvido=.35, lucido=.3, sporco=.15):
    """Plastica, plexiglas pieno, smalto nuovo."""
    t = Nodi("liscio")
    return t.fine(t.sporca(t.mescola(0., colore, colore), sporco), t.fra(t.foto("graffi", .8), .3, 1, ruvido, min(1, ruvido + .3)), 0, lucido)


@unica
def acceso(colore, forza=2., tubi_=0, larga=3.):
    """Plexiglas con la luce dietro. tubi_: quanti neon orizzontali ci sono dentro, che si indovinano."""
    t = Nodi("acceso")
    k = t.fra(t.rumore((.7, 1.3, 1), 2), .3, .7, .78, 1.05)
    if tubi_:
        sep, x = t.n.new("ShaderNodeSeparateXYZ"), t.n.new("ShaderNodeMath")
        t.l.new(t.qui, sep.inputs[0])
        x.operation = "COSINE"
        t.l.new(t.conto("MULTIPLY", sep.outputs[1], 2 * math.pi * tubi_), x.inputs[0])
        k = t.conto("MULTIPLY", k, t.fra(x.outputs[0], -1, 1, .74, 1.12))
    t._in(t.sporca(t.mescola(0., colore, colore), .30, .06), t.b.inputs["Emission Color"])
    c = tuple(.22 * v for v in colore)                                                         # di giorno il sole non lo sbianca
    t.l.new(t.conto("MULTIPLY", k, forza), t.b.inputs["Emission Strength"])
    return t.fine(c, .22, 0, .5)


@unica
def sbiadito(colore, fondo, quanto=.5, grana=9., luce=1.):
    """Colore mangiato dal tempo o steso col gesso: sotto si rivede il fondo. quanto da 0 a 1."""
    t = Nodi("sbiadito")
    via = t.fra(t.conto("ADD", t.conto("MULTIPLY", t.rumore(grana, 9), .62), t.conto("MULTIPLY", t.foto("metallo", .5), .38)), .74 - .38 * quanto, .84 - .30 * quanto)
    return t.fine(t.mescola(via, colore, fondo), .9)


@unica
def marmo(colore=(.80, .78, .73), vena=(.30, .29, .28)):
    """Lastra levigata con le vene sottili."""
    t = Nodi("marmo")
    v = t.conto("ABSOLUTE", t.conto("SUBTRACT", t.rumore((1.3, 2.1, 1), 9), .5), 0)
    c = t.mescola(t.fra(v, .030, 0, 0, .70), t.mescola(t.fra(t.rumore(1.1, 5), .35, .7), colore, tuple(.86 * q for q in colore)), vena)
    return t.fine(t.sporca(c, .3), .25, 0, .3)


@unica
def plexi(colore=(.9, .97, 1.), pieno=.10):
    """Plexiglas trasparente: si vede il muro dietro, sui bordi si scurisce. pieno: quanto è velato."""
    t = Nodi("plexi")
    tra, lus, vel, a, b, taglio = (t.n.new("ShaderNode" + x) for x in ("BsdfTransparent", "BsdfGlossy", "BsdfDiffuse", "MixShader", "MixShader", "LayerWeight"))
    tra.inputs[0].default_value, vel.inputs[0].default_value, lus.inputs[1].default_value = (*(.55 + .45 * v for v in colore), 1), (*colore, 1), .05
    taglio.inputs[0].default_value = .3
    t.l.new(t.fra(taglio.outputs["Facing"], 0, .9, pieno, .8), a.inputs[0])
    t.l.new(tra.outputs[0], a.inputs[1])
    t.l.new(vel.outputs[0], a.inputs[2])
    b.inputs[0].default_value = .07
    t.l.new(a.outputs[0], b.inputs[1])
    t.l.new(lus.outputs[0], b.inputs[2])
    t.l.new(b.outputs[0], t.n["Material Output"].inputs[0])
    return t.m


# --- pezzi
def scatola(w, h, d, mat, x=0., y=0., z=0., smusso=.003, gradi=0.):
    """Un'asse, un pannello, un profilato: z è il dietro, d lo spessore."""
    v = [(sx * w / 2, sy * h / 2, sz * d / 2) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    me = bpy.data.meshes.new("scatola")
    me.from_pydata(v, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    me.materials.append(mat)
    o = metti(bpy.data.objects.new("scatola", me))
    o.location, o.rotation_euler = (x, y, z + d / 2), (0, 0, math.radians(gradi))
    if smusso:
        b = o.modifiers.new("smusso", "BEVEL")
        b.width, b.segments = smusso, 3
        for p in me.polygons:
            p.use_smooth = True
        o.modifiers.new("piani", "WEIGHTED_NORMAL")
    return o


def _scheggia(o, anelli):
    """Quanto il pezzo esce dal suo contorno: sulle punte strette lo smusso di Blender schizza via."""
    p = []
    for a in anelli:
        for u, v in zip(a, list(a[1:]) + [a[0]]):
            n = int(math.dist(u, v) / .0025) + 1
            p += [(u[0] + (v[0] - u[0]) * t / n, u[1] + (v[1] - u[1]) * t / n, 0) for t in range(n)]
    albero = KDTree(len(p))
    for i, q in enumerate(p):
        albero.insert(q, i)
    albero.balance()
    peggio = max((albero.find((v.co.x, v.co.y, 0))[2] for v in o.to_mesh().vertices), default=0)
    o.to_mesh_clear()
    return peggio


def sagomato(anelli, d, mat, z=0., smusso=.002, x=0., y=0., gradi=0.):
    """Una lastra tagliata su misura (il secondo anello è il buco): z è il dietro, d lo spessore vero. Se lo smusso è troppo per le punte, lo stringe da sola."""
    smusso = min(smusso, d / 2)
    cu = bpy.data.curves.new("sagoma", "CURVE")
    cu.dimensions, cu.fill_mode, cu.bevel_resolution = "2D", "BOTH", 3
    for a in anelli:
        s = cu.splines.new("POLY")
        s.points.add(len(a) - 1)
        for p, (px, py) in zip(s.points, a):
            p.co = (px, py, 0, 1)
        s.use_cyclic_u = True
    cu.materials.append(mat)
    o = metti(bpy.data.objects.new("sagoma", cu))
    while True:
        cu.extrude, cu.bevel_depth, cu.offset = max(.0001, d / 2 - smusso), smusso, -smusso
        if smusso < .0009:
            break
        bpy.context.view_layer.update()
        if _scheggia(o, anelli) <= smusso * 2 + .0004:
            break
        smusso = smusso * .6 if smusso > .0015 else 0.
    o.location, o.rotation_euler = (x, y, z + d / 2), (0, 0, math.radians(gradi))
    return o


def tubo(punti, r, mat, chiuso=False, morbido=True):
    """Tondino, filo, corda, neon: punti in tre dimensioni."""
    cu = bpy.data.curves.new("tubo", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", r, 5, True, 10
    s = cu.splines.new("NURBS" if morbido else "POLY")
    s.points.add(len(punti) - 1)
    for p, q in zip(s.points, punti):
        p.co = (*q, 1)
    s.use_cyclic_u = chiuso
    if morbido:
        s.use_endpoint_u, s.order_u = True, min(4, len(punti))
    cu.materials.append(mat)
    return metti(bpy.data.objects.new("tubo", cu))


def cornice(w, h, sezione, mat, x=0., y=0., z=0.):
    """Una cornice col suo profilo da falegname, tagliata a 45 gradi. sezione: [(fuori, davanti)] dal bordo interno a quello esterno."""
    v, f, n = [], [], len(sezione)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        v += [(sx * (w / 2 + a), sy * (h / 2 + a), b) for a, b in sezione]
    for k in range(4):
        q = (k + 1) % 4
        f += [(k * n + i, q * n + i, q * n + i + 1, k * n + i + 1) for i in range(n - 1)]
    me = bpy.data.meshes.new("cornice")
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    o = metti(bpy.data.objects.new("cornice", me))
    o.location = (x, y, z)
    for p in me.polygons:
        p.use_smooth = False
    return o


GOLA = [(0, .000), (0, .030), (.010, .034), (.016, .034), (.018, .044), (.026, .056), (.038, .062), (.050, .060), (.056, .052), (.058, .046), (.066, .046), (.070, .042), (.070, 0)]


def nel_pieno(px, py, anelli):
    """Se il punto cade sul pieno della sagoma, e non in un buco o fuori."""
    return sum((q[1] > py) != (w[1] > py) and px < (w[0] - q[0]) * (py - q[1]) / (w[1] - q[1]) + q[0] for a in anelli for q, w in zip(a, a[1:] + a[:1])) % 2 == 1


def scritta(t, font, x, y, z, larg, alt, mat, d=.03, stacco=0., spazio=0., peso=None, grasso=0., ancora="c", gradi=0., piega=None, distanziali=None, smusso=.0026):
    """Lettere vere, con lo spessore: tagliate nell'ottone, nel legno o nel plexiglas. stacco: quanto sono staccate dal fondo, coi distanziali."""
    a = lettere(testo=t, font=font, larg=larg or 9, alt=alt, spazio=spazio, peso=peso, tondo=.0008, allarga=max(grasso, MAGRI.get(font, 0) * min(1, (alt or .3) / .30)), **({"fitto": .02} if piega else {}))
    if piega:
        a = [[piega(*p) for p in r] for r in a]
    mezza = max(p[0] for r in a for p in r)
    x += {"c": 0, "s": mezza, "d": -mezza}[ancora]
    o = sagomato(a, d, mat, z + stacco, smusso, x, y, gradi)
    if stacco and distanziali:
        for b in a:
            px, py = sum(p[0] for p in b) / len(b), sum(p[1] for p in b) / len(b)
            if nel_pieno(px, py, a):                                                        # dal buco della O si vedrebbero
                tubo([(x + px, y + py, z), (x + px, y + py, z + stacco)], .005, distanziali, morbido=False)
    return o


def scritta_piatta(t, font, x, y, z, larg, alt, mat, **altro):
    """Pennello o pellicola adesiva: mezzo millimetro."""
    return scritta(t, font, x, y, z, larg, alt, mat, d=.0008, smusso=.0002, **altro)


def bullone(x, y, z, r, mat, gradi=20.):
    """Testa esagonale con la rondella."""
    sagomato([cerchio(0, 0, r * 1.45, n=28)[:-1]], .003, mat, z, .0006, x, y)
    sagomato([cerchio(0, 0, r, n=6)[:-1]], r * .8, mat, z + .003, .0010, x, y, gradi)


def borchia(x, y, z, r, mat):
    """Testa tonda, a goccia."""
    me = bpy.data.meshes.new("borchia")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    me.materials.append(mat)
    o = metti(bpy.data.objects.new("borchia", me))
    o.location, o.scale = (x, y, z), (1, 1, .55)
    return o


def tornito(profilo, mat, x, y, z, asse="Y", n=40):
    """Un pezzo di tornio: profilo [(raggio, lungo l'asse)]. asse "Y" sta in piedi, "Z" viene verso chi guarda."""
    v, f, m = [], [], len(profilo)
    for k in range(n):
        a = 2 * math.pi * k / n
        v += [(r * math.cos(a), h, r * math.sin(a)) if asse == "Y" else (r * math.cos(a), r * math.sin(a), h) for r, h in profilo]
    for k in range(n):
        q = (k + 1) % n
        f += [(k * m + i, q * m + i, q * m + i + 1, k * m + i + 1) for i in range(m - 1)]
    me = bpy.data.meshes.new("tornito")
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = metti(bpy.data.objects.new("tornito", me))
    o.location = (x, y, z)
    return o


def lampada(x, y, mat, sporge=.34, alza=.13, forza=9., apre=.085, verso=-.30):
    """Lampada a collo d'oca avvitata al muro sopra l'insegna, accesa, che le fa luce addosso."""
    tornito([(0, .018), (.030, .016), (.042, .008), (.044, 0)], mat, x, y, 0, "Z")
    tubo([(x, y, .01), (x, y + alza * .8, .02), (x, y + alza * 1.25, sporge * .45), (x, y + alza, sporge * .92), (x, y + alza * .55, sporge)], .0085, mat)
    dentro = acceso((1, .72, .36), 5.)
    giro = Matrix.Translation((x, y + alza * .50, sporge)) @ Matrix.Rotation(math.radians(-24), 4, "X")
    for prof, m in (([(.018, .030), (.024, .018), (.030, .0), (.052, -.030), (apre, -.066), (apre + .004, -.072), (apre - .004, -.071), (.046, -.034), (.0, -.020)], mat), ([(0, -.024), (.018, -.030), (.026, -.046), (.018, -.062), (0, -.068)], dentro)):
        tornito(prof, m, 0, 0, 0).matrix_world = giro
    lu = bpy.data.lights.new("faretto", "SPOT")
    lu.energy, lu.color, lu.spot_size, lu.spot_blend, lu.shadow_soft_size = forza, (1, .74, .42), math.radians(120), .9, .03
    o = metti(bpy.data.objects.new("faretto", lu))
    o.location, o.rotation_euler = (x, y + alza * .50 - .085, sporge), Vector((0, verso - alza * .5, -sporge)).to_track_quat("-Z", "Y").to_euler()


def ricciolo(x, y, z, r, giri, mat, spesso=.010, verso=1, parte=0., coda=None):
    """Una voluta di ferro battuto; coda: punti (x, y) da cui arriva il tondino."""
    p = [(xx, yy, z) for xx, yy in coda or []]
    n = round(28 * giri)
    for k in range(n + 1):
        a, q = math.radians(parte) + verso * 2 * math.pi * giri * k / n, r * (1 - .86 * k / n)
        p.append((x + q * math.cos(a), y + q * math.sin(a), z))
    tubo(p, spesso, mat)
    borchia(p[-1][0], p[-1][1], z, spesso * 1.8, mat)


def catena(a, b, mat, maglia=.045, filo=.0055):
    """Una catena tesa fra due punti (x, y, z)."""
    a, b = Vector(a), Vector(b)
    n = max(2, round((b - a).length / (maglia * .74)))
    d = (b - a).normalized()
    lato = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
    lato = (lato - d * lato.dot(d)).normalized()
    altro = d.cross(lato)
    for k in range(n):
        c, u = a + (b - a) * ((k + .5) / n), (lato, altro)[k % 2]
        tubo([tuple(c + d * (maglia / 2 * math.cos(t)) + u * (maglia * .30 * math.sin(t))) for t in (2 * math.pi * j / 12 for j in range(12))], filo, mat, True)


def neon(linee, colore, z, r=.007, x=0., y=0., forza=2.6, sostegni=True):
    """Tubo di vetro acceso, coi sostegni e il pezzo verniciato di nero dove torna indietro."""
    mat, vetro = acceso(colore, forza), liscio((.55, .60, .62), .05, 1.)
    for a in linee:
        chiuso = math.dist(a[0], a[-1]) < 1e-4
        b = [(px + x, py + y, z) for px, py in (a[:-1] if chiuso else a)]
        LUCI.append(tubo(b, r, mat, chiuso, False))
        if sostegni:
            for px, py, _ in b[::max(6, len(b) // 3)]:
                tubo([(px, py, z - .035), (px, py, z)], .0030, vetro, morbido=False)


def quadro(w, h, fondo, legno_, x=0., y=0., z=.012, largo=1., filo=None):
    """Il pannello dipinto nella sua cornice modanata: la forma delle insegne delle botteghe vecchie. w e h sono di fuori. Restituisce la quota del pannello."""
    b = .070 * largo
    scatola(w - .02, h - .02, .020, fondo, x, y, z, .001)
    cornice(w - 2 * b, h - 2 * b, [(a * largo, d) for a, d in GOLA], legno_, x, y, z + .018)
    if filo:
        cornice(w - 2 * b, h - 2 * b, [(-.0005, .001), (-.0005, .010), (.010, .012), (.012, .0)], filo, x, y, z + .042)
    return z + .0205


def disegnino(nome, x, y, z, larg, mat, spesso=.0035, gradi=0.):
    """Una figura di Tools/sorgenti/insegne a tratto sottile, come fatta a pennello."""
    for a in gira(lettere(figura=nome, larg=larg, alt=None, tondo=.0008), gradi):
        o = tubo([(px, py, 0) for px, py in a[::2]], spesso, mat, True, False)
        o.location, o.scale = (x, y, z), (1, 1, .12)


def cassonetto_(w, h, colore, telaio_, x=0., y=0., z=.01, d=.14, forza=.42, tubi_=3):
    """Il cassonetto dei negozi: scatola di alluminio, plexiglas acceso, cornicetta. Restituisce la quota della faccia."""
    scatola(w, h, d, telaio_, x, y, z, .004)
    LUCI.append(scatola(w - .08, h - .08, .004, acceso(colore, forza, tubi_), x, y, z + d - .001, 0))
    cornice(w - .10, h - .10, [(0, 0), (0, .014), (.046, .014), (.049, .011), (.049, 0)], telaio_, x, y, z + d - .002)
    return z + d + .0035


def retro(t, font, x, y, z, larg, alt, mat, luce, d=.03, stacco=.035, **altro):
    """Lettere di lamiera staccate, con la luce che esce da dietro."""
    a = dict(altro)
    LUCI.append(scritta(t, font, x, y, z, larg, alt, luce, d=.006, stacco=.012, **{**a, "grasso": a.get("grasso", 0) + .006}))
    return scritta(t, font, x, y, z, larg, alt, mat, d=d, stacco=stacco, **altro)


def inciso(contorno, scritte, mat, fondo, x=0., y=0., z=0., d=.05, prof=.014):
    """Lettere scavate nella pietra o nel legno. scritte: [(testo, carattere, x, y, larg, alt, peso)]."""
    buchi = [[(px + sx, py + sy) for px, py in a] for t, font, sx, sy, larg, alt, peso in scritte for a in lettere(testo=t, font=font, larg=larg, alt=alt, spazio=0., peso=peso, tondo=.0008, allarga=MAGRI.get(font, 0))]
    sagomato([contorno], d - prof, fondo, z, .003, x, y)
    return sagomato([contorno] + buchi, prof, mat, z + d - prof - .0005, .0022, x, y)


def tenda(w, h, mat, x=0., y=0., z=0., pieghe=17, fonda=.035, seme=3):
    """Un sipario: stoffa pesante che cade a pieghe."""
    r = random.Random(seme)
    fasi = [r.uniform(-.5, .5) for _ in range(pieghe + 2)]
    nx, ny, v = pieghe * 14, 14, []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, q = i / nx, j / ny
            k = u * pieghe
            f_ = fasi[int(k)] * (1 - k % 1) + fasi[int(k) + 1] * (k % 1)
            v.append(((u - .5) * w * (1 - .012 * math.sin(math.pi * q)), h / 2 - q * h, fonda * (1 + math.sin(2 * math.pi * k + f_ * 1.6 + .5 * f_ * q)) * (.75 + .25 * q)))
    me = bpy.data.meshes.new("tenda")
    me.from_pydata(v, [], [(a, a + nx + 1, a + nx + 2, a + 1) for j in range(ny) for a in range(j * (nx + 1), j * (nx + 1) + nx)])
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = metti(bpy.data.objects.new("tenda", me))
    o.location = (x, y, z)
    return o


def maglia(nome, v, f, mat, x=0., y=0., z=0., liscia=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = liscia
    o = metti(bpy.data.objects.new(nome, me))
    o.location = (x, y, z)
    return o


def ondulata(w, h, mat, x=0., y=0., z=0., passo=.076, fonda=.018):
    """Lamiera ondulata, le onde in piedi."""
    n = round(w / passo) * 10
    v = [((i / n - .5) * w, sy * h / 2, fonda / 2 * (1 + math.cos(2 * math.pi * i / 10))) for sy in (1, -1) for i in range(n + 1)]
    return maglia("ondulata", v, [(i, i + n + 1, i + n + 2, i + 1) for i in range(n)], mat, x, y, z)


def tendone(w, mats, su=.52, giu=-.18, sporge=.30, cade=.20, strisce=15, denti=True):
    """Tenda da sole vista di fronte: strisce, il telo che scende e la balza coi denti. Restituisce l'angolo del telo e la z della balza."""
    a, l_ = math.atan2(sporge, su - giu), w / strisce
    for k in range(strisce):
        x0, m = -w / 2 + k * l_, mats[k % len(mats)]
        n, v = 8, []
        for j in range(n + 1):
            t = j / n
            for i in (0, 1):
                v.append((x0 + i * l_, su + (giu - su) * t, .02 + sporge * t - .020 * math.sin(math.pi * t)))
        maglia("telo", v, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(n)], m)
        orlo = [(x0 + l_ * i / 12, giu - cade + (-.045 * math.sin(math.pi * i / 12) if denti else 0)) for i in range(13)]
        o = sagomato([[(x0, giu), (x0 + l_, giu)] + orlo[::-1]], .004, m, .02 + sporge, .0008)
    tubo([(-w / 2, giu, .02 + sporge), (w / 2, giu, .02 + sporge)], .009, metallo("alluminio"), morbido=False)
    return a, .02 + sporge + .0045


PUNTINI = {k: bytes.fromhex(v) for k, v in dict(                       # il carattere dei display: cinque colonne da sette puntini, il primo bit in alto
    A="7E1111117E", B="7F49494936", C="3E41414122", D="7F4141221C", E="7F49494941", F="7F09090901", G="3E4149497A", H="7F0808087F", I="00417F4100", J="2040413F01",
    K="7F08142241", L="7F40404040", M="7F020C027F", N="7F0408107F", O="3E4141413E", P="7F09090906", Q="3E4151215E", R="7F09192946", S="4649494931", T="01017F0101",
    U="3F4040403F", V="1F2040201F", W="3F4038403F", X="6314081463", Y="0708700807", Z="6151494543").items()}


def led(w, h, scritte, z, passo=.0215, spento=(.030, .010, .008)):
    """Display a puntini. scritte: [(testo in maiuscolo, riga del primo puntino dall'alto, puntini per punto, colore)], centrate."""
    nx, ny, acceso_ = int(w / passo), int(h / passo), {}
    for t, riga, k, c_ in scritte:
        x0 = (nx - (6 * len(t) - 1) * k) // 2
        for i, l_ in enumerate(t):
            for col, b in enumerate(PUNTINI.get(l_, b"\0\x08\x08\x08\0" if l_ == "-" else bytes(5))):
                for r in range(7):
                    if b >> r & 1:
                        acceso_.update({(x0 + (6 * i + col) * k + a, riga + r * k + e): c_ for a in range(k) for e in range(k)})
    punti = {}
    for i in range(nx):
        for j in range(ny):
            punti.setdefault(acceso_.get((i, j)), []).append(((i - (nx - 1) / 2) * passo, ((ny - 1) / 2 - j) * passo))
    for c_, pp in punti.items():
        r = passo * .38
        v = [(px + r * math.cos(math.pi * k / 4), py + r * math.sin(math.pi * k / 4), 0) for px, py in pp for k in range(8)]
        o = maglia("led", v, [tuple(range(b, b + 8)) for b in range(0, len(v), 8)], acceso(c_, 1.6) if c_ else liscio(spento, .4), 0, 0, z)
        if c_:
            LUCI.append(o)


def cuciti(anello, mat, z, passo=.042, r=.0035):
    """Una cucitura a punti lungo una linea."""
    for px, py, g in perle([anello], passo):
        dx, dy = math.cos(math.radians(g)) * passo * .33, math.sin(math.radians(g)) * passo * .33
        tubo([(px - dx, py - dy, z), (px, py, z + r), (px + dx, py + dy, z)], r, mat)


def persiana(w, h, mat, x=0., y=0., z=0., passo=.052, telaio_=.07):
    """Un'anta di persiana con le stecche inclinate."""
    for s in (-1, 1):
        scatola(telaio_, h, .045, mat, x + s * (w - telaio_) / 2, y, z, .004)
        scatola(w - 2 * telaio_, telaio_, .045, mat, x, y + s * (h - telaio_) / 2, z, .004)
    n = int((h - 2 * telaio_) / passo)
    for k in range(n):
        o = scatola(w - 2 * telaio_, passo * 1.25, .009, mat, x, y + (k - (n - 1) / 2) * passo, z + .016, .002)
        o.rotation_euler = (math.radians(-38), 0, 0)


def listelli(w, h, mat, x=0., y=0., z=0., largo=.045, vuoto=.022, d=.03, seme=5):
    """Listelli di legno in piedi su due traverse."""
    n, r = int(w / (largo + vuoto)), random.Random(seme)
    for s in (-1, 1):
        scatola(w * .97, .05, .02, mat, x, y + s * h * .32, z, .002)
    for k in range(n):
        scatola(largo, h, d, mat, x + (k - (n - 1) / 2) * (largo + vuoto), y + r.uniform(-.004, .004), z + .02, .003)
    return z + .02 + d


def perle(linee, passo):
    """Punti a distanza uguale lungo le linee: lampadine, punti di cucito."""
    for a in linee:
        tutto = sum(math.dist(p, q) for p, q in zip(a, a[1:]))
        n = max(1, round(tutto / passo))
        mete, fatta, k = [tutto * i / n for i in range(n + 1)], 0., 0
        if math.dist(a[0], a[-1]) < 1e-4:
            mete.pop()
        for p, q in zip(a, a[1:]):
            d = math.dist(p, q)
            while k < len(mete) and mete[k] <= fatta + d + 1e-9:
                t = (mete[k] - fatta) / d if d else 0
                yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
                k += 1
            fatta += d


def bulbi(punti, z, r=.016, mat=None, x=0., y=0.):
    """Lampadine accese a mezza sfera, col portalampada."""
    mat, giro = mat or acceso((1, .66, .30), 3.), metallo("ottone")
    for px, py, *_ in punti:
        tornito([(r * 1.25, 0), (r * 1.25, r * .5), (r * .9, r * .6)], giro, x + px, y + py, z, "Z", 14)
        LUCI.append(tornito([(r * .8, r * .4), (r, r * 1.0), (r * .82, r * 1.6), (r * .4, r * 1.95), (0, r * 2.05)], mat, x + px, y + py, z, "Z", 14))


# --- fine: alone e bordi
def _leggi(file):
    import numpy as np
    im = bpy.data.images.load(file, check_existing=False)
    w, h = im.size
    p = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(p)
    return im, p.reshape(h, w, 4)


def _sfoca(a, r):
    import numpy as np
    r = max(1, round(r))
    for asse in (0, 1, 0, 1, 0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == asse else (0, 0) for k in range(a.ndim)]), axis=asse)
        a = (np.take(c, range(2 * r + 1, c.shape[asse]), asse) - np.take(c, range(0, c.shape[asse] - 2 * r - 1), asse)) / (2 * r + 1)
    return a


def finisci(file, tela_l=3.2):
    """Dopo il disegno: l'alone attorno alle luci, e l'ombra che si spegne prima del bordo dell'immagine."""
    import numpy as np
    s = bpy.context.scene
    luce = None
    if LUCI and ALONE[0]:
        for o in s.objects:
            o.hide_render = o.type == "LIGHT" or o.name.startswith("muro")
            o.is_holdout = o not in LUCI                                                       # chi sta davanti alla luce la copre
        s.cycles.samples, s.render.filepath = 6, file[:-4] + "_luci.png"
        bpy.ops.render.render(write_still=True)
        im, q = _leggi(s.render.filepath)
        luce = q[..., :3] * q[..., 3:]
        magro = luce.min(-1, keepdims=True) * .75                                              # l'alone è più colorato del tubo
        luce = (luce - magro) * (luce.max(-1, keepdims=True) / np.maximum(luce.max(-1, keepdims=True) - magro, 1e-4))
        bpy.data.images.remove(im)
        os.remove(s.render.filepath)
    im, p = _leggi(file)
    h, w = p.shape[:2]
    m = w / tela_l
    a = p[..., 3].copy()
    x, y = (np.minimum(np.arange(n), np.arange(n)[::-1]) / (.045 * m) for n in (w, h))
    velo = np.clip(np.minimum(x[None, :], y[:, None]), 0, 1)
    vuoto = (p[..., :3].max(-1) < .03) & (a < .97)
    a[vuoto] *= velo[vuoto]
    if luce is not None:
        g = ALONE[0] * (1.2 * _sfoca(luce, .010 * m) + 1.8 * _sfoca(luce, .035 * m) + 2.2 * _sfoca(luce, .10 * m)) * velo[..., None]
        g = 1 - np.exp(-g)
        forte = g.max(-1)
        sopra = p[..., :3] * a[..., None] + g * (1 - p[..., :3] * a[..., None])
        a = a + (1 - a) * forte
        p[..., :3] = np.clip(sopra / np.maximum(a, 1e-4)[..., None], 0, 1)
    p[..., 3] = a
    im.pixels.foreach_set(p.astype(np.float32).ravel())
    im.filepath_raw, im.file_format = file, "PNG"
    im.save()
    bpy.data.images.remove(im)


def costruisci_tutte():
    cartella, *quali = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--prova"]
    male = []
    for nome in quali or INSEGNE:
        SEME[0] = zlib.crc32(nome.encode()) % 997 / 997
        try:
            INSEGNE[nome]()
        except Exception:                                          # una sbagliata non ferma le altre
            traceback.print_exc()
            male.append(nome)
            continue
        f = os.path.join(os.path.abspath(cartella), nome + ".png")
        bpy.context.scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        finisci(f)
    if male:
        print("NON DISEGNATE:", *male)
        sys.exit(1)
