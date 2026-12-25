"""
Le figure della corsa dei cavalli (sala SalentoBet), in un foglio solo: Resources/Salento/Hud/corsa_cavalli.png, 4096 x 2048, con le
misure in corsa_cavalli_misure.json. Prima le foto, con Blender; poi il foglio, con Python (numpy e pillow):

    blender -b -t 2 --python Tools/corsa_cavalli.py -- [--prova <cartella>] [--pose 0,3,10] [cavallo_<n>] [campagna] [steccato] [gente] [tribuna] [gabbia]
    python3 Tools/corsa_cavalli.py [--prova <cartella>]

Sei cavalli visti di fianco, ognuno col suo mantello, il fantino coi suoi colori e il numero: dieci pose di galoppo e una da fermo. Dietro
ci sono la staccionata, la gente, la tribuna e la campagna. Campagna, staccionata e pista si ripetono: il bordo destro continua nel
sinistro. Senza nomi le rifa tutte; le foto restano in Tools/sorgenti/cavalli/. Con --prova niente finisce nel gioco. Chi muove tutto e'
Missions/CorsaCavalli.cs.

Il cavallo e' "Title Midnight - Rigged & Animated Western Horse" di Hoodbooger420 (Sketchfab, CC-BY 4.0), 12 MB: non sta nel progetto, si
scarica da https://sketchfab.com/3d-models/3802d005903c4a4d8d0d689367f77b15 in glb e si passa con CAVALLO=<file.glb>.
Gli FBX sono in Git LFS: git lfs pull --include="Assets/Salento/Animazioni/animazioni.fbx" e quelli dei personaggi nominati qui sotto
(Resources/Salento/Personaggi/).
"""
import json
import math
import os
import random
import sys

import numpy as np

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = None                       # senza Blender: si monta solo il foglio

QUI = os.path.dirname(os.path.abspath(__file__))
RISORSE = os.path.join(os.path.dirname(QUI), "Assets", "Salento", "Resources", "Salento")
FOTO = os.path.join(QUI, "sorgenti", "cavalli")
L, H = 4096, 2048
POSE, FERMO = 10, 10                                     # pose del galoppo; dopo c'e' quella da fermo
CELLA, LARGA = (256, 208), 3.4                            # metri di foto: 75,3 pixel al metro, alta 2,76
ZONE = {"campagna": (0, 1040, 2048, 288), "steccato": (2048, 1040, 2048, 96), "pista": (2048, 1136, 2048, 192),       # x, y dall'alto, larghezza, altezza
        "tribuna": (2560, 832, 640, 208), "gabbia": (3200, 832, 256, 208),
        "gente": (0, 1332, 1024, 104), "titolo": (1024, 1332, 640, 104),
        "scacchi": (2048, 1328, 64, 256), "polvere": (2112, 1328, 128, 128), "ombra": (2240, 1328, 256, 64), "freccia": (2240, 1392, 64, 64),
        "tondo": (2304, 1392, 64, 64), "tessera": (2368, 1392, 64, 64), "bagliore": (2112, 1456, 128, 128), "traguardo": (2240, 1456, 64, 128), "bianco": (2496, 1328, 16, 16)}
LETTERE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÀÈÉÌÒÙàèéìòù0123456789.,:;!?'’°€+-–%/()«» "
RIGHE, CORPO = (1440, 1504), 48                            # due righe di lettere alte 60
ALZATA = 9                                               # gradi da cui si guardano
# mantello, criniera, zampe (None = come il mantello), quante balzane bianche; casacca, numero
CAVALLI = [((.60, .59, .57), (.78, .77, .74), (.30, .30, .31), 0, (.80, .05, .04), (1, 1, 1)),                  # grigio
           ((.52, .22, .08), (.80, .60, .36), None, 2, (.90, .89, .85), (.05, .04, .04)),                       # sauro, criniera chiara
           ((.25, .088, .028), (.03, .025, .02), (.045, .03, .025), 0, (.05, .16, .62), (1, 1, 1)),                 # baio
           ((.045, .042, .045), (.02, .02, .02), None, 1, (.95, .66, .03), (.05, .04, .04)),                     # morello
           ((.16, .065, .03), (.025, .02, .018), (.035, .025, .02), 4, (.03, .40, .10), (1, 1, 1)),              # baio scuro, balzane bianche
           ((.40, .33, .26), (.16, .12, .09), (.22, .17, .13), 0, (.035, .035, .04), (1, .75, .20))]             # color ciuccio


def scena(larga, alta, campioni):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    FATTI.clear()
    FORME.clear()
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", campioni, False
    s.cycles.max_bounces, s.cycles.transparent_max_bounces = 3, 12
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = larga, alta
    s.view_settings.view_transform = "Standard"
    s.world = bpy.data.worlds.new("cielo")
    s.world.use_nodes = True
    n = s.world.node_tree.nodes["Background"].inputs
    n[0].default_value, n[1].default_value = (.70, .82, 1, 1), .75
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy, sole.data.angle, sole.data.color = 2.7, .03, (1, .93, .82)
    sole.rotation_euler = (math.radians(42), math.radians(-24), 0)               # dall'alto, davanti e un po' da sinistra
    s.collection.objects.link(sole)
    return s


def camera(s, larga_m, centro, alzata):
    """Fotografia di fianco senza prospettiva, da 'alzata' gradi sopra l'orizzonte; guarda verso +Y."""
    c = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    c.data.type, c.data.sensor_fit, c.data.ortho_scale, c.data.clip_end = "ORTHO", "HORIZONTAL", larga_m, 400
    a = math.radians(alzata)
    verso = Vector((0, -math.cos(a), math.sin(a)))
    c.location, c.rotation_euler = Vector(centro) + verso * 120, verso.to_track_quat("Z", "Y").to_euler()
    s.collection.objects.link(c)
    s.camera = c


def scatta(s, nome, dove):
    s.render.filepath = os.path.join(dove, nome + ".png")
    s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
    bpy.ops.render.render(write_still=True)
    print("FOTO", s.render.filepath)


# ---------------------------------------------------------------- gli oggetti del gioco

FATTI, FORME = {}, {}                                   # materiali e forme già caricati nella scena di adesso


def materiale(m):
    k = m["name"], m.get("tex"), tuple(m["color"])
    if k in FATTI:
        return FATTI[k]
    mt = FATTI[k] = bpy.data.materials.new(m["name"])
    mt.use_nodes = True
    b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .9, .1
    b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in m["color"]], 1)
    if m.get("tex"):
        for e in (".png", ".jpg"):
            f = os.path.join(RISORSE, "Textures", m["tex"] + e)
            if os.path.exists(f):
                t = mt.node_tree.nodes.new("ShaderNodeTexImage")
                t.image = bpy.data.images.load(f, check_existing=True)
                mt.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
                if m.get("cutout"):
                    mt.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
    return mt


def oggetto(nome, x, y, giro=0.0, scala=1.0, z=0.0, ripeti=0.0):
    """Un oggetto di Props/ appoggiato a terra; con 'ripeti' ce n'è una copia ogni tot metri di lato, per far continuare il bordo."""
    if nome not in FORME:
        d = json.load(open(os.path.join(RISORSE, "Props", nome + ".json"), encoding="utf-8"))
        v, f, uv, mi, base = [], [], [], [], 0
        for p in d["parts"]:
            q = np.array(p["v"], float).reshape(-1, 3)[:, [0, 2, 1]]
            t = np.array(p["t"]).reshape(-1, 3)[:, ::-1]
            u = np.array(p["uv"], float).reshape(-1, 2) if p.get("uv") else np.zeros((len(q), 2))
            v += q.tolist()
            f += (t + base).tolist()
            uv.append(u[t].reshape(-1, 2))
            mi += [p["m"]] * len(t)
            base += len(q)
        me = FORME[nome] = bpy.data.meshes.new(nome)
        me.from_pydata(v, [], f)
        me.uv_layers.new().data.foreach_set("uv", np.concatenate(uv).ravel())
        for m in d["materials"]:
            me.materials.append(materiale(m))
        me.polygons.foreach_set("material_index", mi)
    for k in (-1, 0, 1) if ripeti else (0,):
        o = bpy.data.objects.new(nome, FORME[nome])
        o.matrix_world = Matrix.Translation((x + k * ripeti, y, z)) @ Matrix.Rotation(math.radians(giro), 4, "Z") @ Matrix.Scale(scala, 4)
        bpy.context.scene.collection.objects.link(o)


def terra(z, y0, y1, texture, colore, passo=6.0):
    me = bpy.data.meshes.new("terra")
    me.from_pydata([(-300, y0, z), (300, y0, z), (300, y1, z), (-300, y1, z)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set("uv", [-300 / passo, y0 / passo, 300 / passo, y0 / passo, 300 / passo, y1 / passo, -300 / passo, y1 / passo])
    me.materials.append(materiale({"name": "terra_" + texture, "tex": texture, "color": colore}))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("terra", me))


def campagna(dove):
    """80 metri di campagna che si ripetono: terra rossa, ulivi, una pajara, un casolare, fichi d'India, un campanile lontano."""
    W = 80.0                                             # 25,6 pixel al metro; la foto è alta 288 / 25,6 = 11,25 m
    s = scena(2048, 288, 40)
    camera(s, W, (0, 0, 4.75), 3.6)
    terra(0, -30, 84, "terra_rossa", (.55, .30, .17), 10)
    r = random.Random(12)
    for i in range(26):                                   # in fondo una fila di alberi, più piccoli perché lontani
        x = -W / 2 + W * (i + r.random() * .7) / 26
        oggetto(r.choice(["ulivo_1", "ulivo_2", "ulivo_3", "ulivo_4", "pino_1", "ulivo_2"]), x, 70 + r.random() * 6, r.random() * 360, .42 + r.random() * .1, ripeti=W)
    oggetto("campanile_1", 27, 60, 20, .34, ripeti=W)
    for x, dy in ((23.6, 1), (30.2, 2), (33, 0)):
        oggetto("casolare_%d" % (1 + int(x) % 3), x, 58 + dy, 10, .42, ripeti=W)
    for x, y, n, g, k in ((-33, 16, "pajara_1", 20, 1), (-6, 20, "casolare_2", 8, 1), (15, 15, "pajara_2", 200, .9), (-15.5, 10, "pozzo", 30, .9), (3.6, 9, "balle_pila", 100, .75)):
        oggetto(n, x, y, g, k, ripeti=W)
    for x, y in ((-25, 14), (-19, 22), (-11.5, 17), (1.5, 24), (8, 13), (21, 17), (27, 11), (33.5, 19), (38, 13), (-39, 24)):
        oggetto("ulivo_%d" % r.randint(1, 4), x, y, r.random() * 360, .85 + r.random() * .25, ripeti=W)
    for x, n in ((-28.5, "fico_india_2"), (-21.6, "fico_india_3"), (-3, "fico_india_1"), (11.6, "fico_india_2"), (18, "agave_1"), (30.4, "fico_india_3"), (36, "agave_1"), (-9.4, "spaventapasseri"), (24.4, "catasta_legna")):
        oggetto(n, x, 4 + r.random() * 2, r.random() * 360, 1.1, ripeti=W)
    for x in (-36, -16, 4, 24):
        oggetto("palo_luce", x, 6.5, 90, .92, ripeti=W)
    for i in range(70):
        oggetto(r.choice(["erba_secca", "erba_fiorita", "erba_secca", "arbusto_lentisco_1"]), -W / 2 + r.random() * W, 1 + r.random() * 9, r.random() * 360, .6 + r.random() * .5, ripeti=W)
    scatta(s, "campagna", dove)


def solido(nome, v, f, colore, liscio=False):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], f)
    me.materials.append(materiale({"name": nome, "color": colore}))
    if liscio:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def trave(nome, a, b, spesso, colore, lati=10):
    """Un tubo da a a b."""
    a, b = Vector(a), Vector(b)
    q = (b - a).to_track_quat("Z", "Y").to_matrix()
    giro = [q @ Vector((math.cos(k * 2 * math.pi / lati), math.sin(k * 2 * math.pi / lati), 0)) * spesso for k in range(lati)]
    return solido(nome, [p + g for p in (a, b) for g in giro], [(k, (k + 1) % lati, lati + (k + 1) % lati, lati + k) for k in range(lati)] + [tuple(range(lati))[::-1], tuple(range(lati, 2 * lati))], colore, True)


def cassa(nome, a, b, colore):
    (x, y, z), (X, Y, Z) = a, b
    return solido(nome, [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z), (x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], colore)


BIANCO = (.93, .92, .88)


def steccato(dove):
    """La staccionata bianca dell'ippodromo con la siepe dietro: 25,6 metri che si ripetono."""
    W = 2048 / 80.0
    s = scena(2048, 96, 48)
    camera(s, W, (0, 0, .52), ALZATA)
    r = random.Random(5)
    trave("corrimano", (-W, 0, 1.0), (W, 0, 1.0), .055, BIANCO)
    trave("traversa", (-W, .02, .52), (W, .02, .52), .035, BIANCO)
    for i in range(-10, 11):
        trave("palo", (i * W / 10, .05, 0), (i * W / 10, .05, 1.0), .045, BIANCO)
    for i in range(64):
        oggetto(r.choice(["arbusto_lentisco_1", "arbusto_lentisco_2"]), -W / 2 + (i + r.random() * .5) * W / 64, .75 + r.random() * .2, r.random() * 360, .62 + r.random() * .12, ripeti=W)
    for i in range(40):
        oggetto(r.choice(["erba_fiorita", "erba_secca", "erba_fiorita"]), -W / 2 + r.random() * W, .1 + r.random() * .4, r.random() * 360, .35 + r.random() * .25, ripeti=W)
    scatta(s, "steccato", dove)


def tribuna(dove):
    """La tribuna del traguardo: cinque gradoni pieni di gente, il tetto e le bandierine; 16 metri per 5,2."""
    W = 16.0
    s = scena(1280, 416, 48)
    camera(s, W, (0, 0, 2.45), ALZATA)
    for i in range(5):
        cassa("gradone", (-7.2, i * .8, 0), (7.2, i * .8 + .8, .75 + i * .42), (.80, .77, .70))
        trave("bordo", (-7.2, i * .8, .75 + i * .42), (7.2, i * .8, .75 + i * .42), .03, (.55, .52, .47))
    cassa("fondo", (-7.4, 4.0, 0), (7.4, 4.2, 4.05), (.72, .60, .42))
    cassa("zoccolo", (-7.2, -.06, 0), (7.2, 0, .74), (.16, .40, .24))
    for x in (-7.2, -2.4, 2.4, 7.2):
        trave("pilastro", (x, .15, 0), (x, .15, 4.35), .07, BIANCO)
    solido("tetto", [(-7.7, -.5, 4.30), (7.7, -.5, 4.30), (7.7, 2.6, 4.36), (-7.7, 2.6, 4.36), (-7.7, -.5, 4.14), (7.7, -.5, 4.14)], [(0, 1, 2, 3), (4, 5, 1, 0)], (.62, .14, .10))
    for i in range(22):                                   # bandierine lungo il tetto
        x = -7.6 + i * 15.2 / 22
        solido("bandierina", [(x, -.55, 4.14), (x + .6, -.55, 4.14), (x + .3, -.55, 3.74)], [(0, 1, 2)], [(.95, .72, .12), BIANCO, (.15, .45, .75)][i % 3])
    s.cycles.use_denoising = True
    bpy.data.objects["sole"].rotation_euler = (math.radians(66), math.radians(-14), 0)      # basso: entra sotto il tetto
    pubblico(s, [(-6.9 + (i + .5) * 13.8 / 15 + (k % 2) * .4 - .2, k * .8 + .45, .75 + k * .42) for k in range(5) for i in range(15)], .22, 9)
    scatta(s, "tribuna", dove)


def gabbia(dove):
    """Un posto delle gabbie di partenza, di fianco: il telaio verde col cassone sopra; lo sportello davanti e' gia' aperto."""
    s = scena(CELLA[0] * 2, CELLA[1] * 2, 64)
    camera(s, LARGA, (-.09, 0, 1.27), ALZATA)
    verde = (.10, .33, .20)
    for x in (-1.42, 1.38):
        trave("montante", (x, 0, 0), (x, 0, 2.40), .05, verde)
        trave("piede", (x - .16, 0, .03), (x + .16, 0, .03), .045, verde)
    cassa("cassone", (-1.50, -.12, 2.36), (1.46, .12, 2.56), verde)
    cassa("fascia", (-1.50, -.13, 2.42), (1.46, -.12, 2.49), BIANCO)
    for x in (-1.42, 1.38):
        trave("spranga", (x, 0, 2.05), (x + (.3 if x < 0 else -.3), 0, 2.38), .025, verde)
    scatta(s, "gabbia", dove)


# ---------------------------------------------------------------- la gente

def attrezzi():
    """Tools/pilota_moto.py sa mettere in posa un personaggio: se ne usano i pezzi, senza il suo main."""
    codice = open(os.path.join(QUI, "pilota_moto.py"), encoding="utf-8").read()
    P = {"__file__": os.path.join(QUI, "pilota_moto.py"), "__name__": "pilota"}
    exec(compile(codice.rsplit("\nmain()", 1)[0], "pilota_moto.py", "exec"), P)
    return P


GENTE = [("folla_uomo_04", "Dance_Loop", 6), ("folla_donna_01", "Yes", 12), ("folla_anziano_01", "Idle_FoldArms_Loop", 3), ("folla_donna_06", "Dance_Loop", 14),
         ("folla_uomo_07", "Arrabbiato_Loop", 9), ("folla_donna_09", "Sorpreso", 12), ("folla_anziana_01", "Idle_Talking_Loop", 8), ("folla_donna_04", "Dance_Loop", 24)]


def pubblico(s, posti, sparsi, seme):
    """Le otto persone di GENTE, a giro, nei posti dati (x, y, z), guardando la pista."""
    P = attrezzi()
    fisso = set(bpy.data.objects)
    arm = next(o for o in P["importa"](os.path.join(P["SALENTO"], "Animazioni", "animazioni.fbx")) if o.type == "ARMATURE")
    arm.animation_data_create()
    pose = []
    for _, nome, f in GENTE:
        a = next(a for a in bpy.data.actions if a.name.endswith("|" + nome))
        arm.animation_data.action = a
        arm.animation_data.action_slot = a.slots[0]
        for k in (f - 1, f):
            s.frame_set(k)
        bpy.context.view_layer.update()
        pose.append({b.name: np.array(arm.matrix_world @ b.matrix) for b in arm.pose.bones})
    for o in [o for o in bpy.data.objects if o not in fisso]:
        bpy.data.objects.remove(o, do_unlink=True)
    r = random.Random(4 + seme)
    pezzi = []
    for (chi, _, _), posa in list(zip(GENTE, pose))[:len(posti)]:
        prima = set(bpy.data.objects)
        p = P["Persona"](chi, posa)
        for o in [o for o in bpy.data.objects if o not in prima]:
            bpy.data.objects.remove(o, do_unlink=True)
        p.in_scena()
        pezzi.append([o.data for o in bpy.data.objects if o not in prima])
        for o in [o for o in bpy.data.objects if o not in prima]:
            bpy.data.objects.remove(o, do_unlink=True)
    for i, (x, y, z) in enumerate(posti):
        quale = i if len(posti) <= 8 else r.randrange(8)
        m = Matrix.Translation((x + r.uniform(-sparsi, sparsi), y, z)) @ Matrix.Rotation(r.uniform(-.5, .5), 4, "Z")
        for d in pezzi[quale]:
            o = bpy.data.objects.new("pubblico", d)
            o.matrix_world = m
            s.collection.objects.link(o)


def gente(dove):
    """Otto persone dietro alla staccionata: si vedono dalla vita in su."""
    W = 1024 / 88.0
    s = scena(1024, 104, 48)
    camera(s, W, (0, 0, 1.52), ALZATA)
    r = random.Random(4)
    pubblico(s, [(-W / 2 + (i + .5) * W / 8, 1.0 + r.uniform(0, .5), 0) for i in range(8)], .2, 0)
    scatta(s, "gente", dove)


# ---------------------------------------------------------------- i cavalli

def tinta(nome, colore, ruvido=.75):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Specular IOR Level"].default_value = (*colore, 1), ruvido, .25
    return m


def mantello(o, corpo, crine, zampe, balzane):
    """Il cavallo e' un pezzo solo e nero: i colori si danno ai vertici, da dove stanno sul cavallo fermo (centimetri, muso verso +x)."""
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    x, y, z = co.reshape(-1, 3).T
    nomi = {g.index: g.name for g in o.vertex_groups}
    coda = np.zeros(n)
    for v in me.vertices:
        coda[v.index] = sum(g.weight for g in v.groups if nomi[g.group].startswith("Tail"))
    # la criniera: sopra questa linea del collo, e il ciuffo in mezzo alle orecchie
    linea = np.interp(x, [14, 22, 45, 62, 80, 97], [157, 163, 180, 198, 212, 216]) - np.where(y > 4, np.interp(x, [20, 45, 65, 80], [4, 24, 24, 0]), 0)
    chioma = ((x > 14) & (x < 97) & (z > linea)) | ((x >= 97) & (z > 214 - (x - 97) * .85) & (np.abs(y) < 8) & (z < 218))
    c = np.tile(np.array(corpo, np.float32), (n, 1))
    pancia = np.clip((118 - z) / 30, 0, 1)[:, None] * ((z > 80) & (np.abs(x) < 60))[:, None]
    c *= 1 + pancia * .25                                 # sotto e' piu' chiaro
    if zampe:
        giu = np.clip((78 - z) / 26, 0, 1)[:, None]
        c = c * (1 - giu) + np.array(zampe) * giu
        muso = np.clip((x - 108) / 12, 0, 1)[:, None] * ((z < 178) & (z > 140))[:, None]
        c = c * (1 - muso) + np.array(zampe) * muso
    quali = [(x < -30) & (y < 0), (x < -30) & (y > 0), (x > 30) & (x < 75) & (y < 0), (x > 30) & (x < 75) & (y > 0)][:balzane]
    for q in quali:
        c[q & (z < 34) & (coda < .3)] = (.80, .78, .74)
    if balzane:                                           # la lista bianca sul muso
        c[(np.abs(y) < 4.5) & (x > 104) & (z > 166) & (z < 205) & ~chioma] = (.82, .80, .76)
    c[(z < 9) & (coda < .3)] = (.10, .085, .07)            # zoccoli
    c[chioma | (coda > .35)] = crine
    a = me.color_attributes.new("mantello", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.column_stack([c, np.ones(n)]).astype(np.float32).ravel())
    m = me.materials[0]
    t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    foto = next(l.from_node for l in b.inputs["Base Color"].links)
    for i in ("Base Color", "Metallic", "Emission Color"):
        for l in list(b.inputs[i].links):
            t.links.remove(l)
    b.inputs["Emission Strength"].default_value, b.inputs["Metallic"].default_value, b.inputs["Specular IOR Level"].default_value = 0, 0, .2
    at, mix, grigi, curva = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeMix"), t.nodes.new("ShaderNodeRGBToBW"), t.nodes.new("ShaderNodeMapRange")
    at.layer_name = "mantello"
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1
    curva.inputs["From Min"].default_value, curva.inputs["From Max"].default_value = 0, .035        # le luci dipinte sul nero diventano muscoli
    curva.inputs["To Min"].default_value, curva.inputs["To Max"].default_value = .62, 1.12
    t.links.new(foto.outputs["Color"], grigi.inputs[0])
    t.links.new(grigi.outputs[0], curva.inputs["Value"])
    t.links.new(at.outputs[0], next(i for i in mix.inputs if i.identifier == "A_Color"))
    t.links.new(curva.outputs["Result"], next(i for i in mix.inputs if i.identifier == "B_Color"))
    t.links.new(next(q for q in mix.outputs if q.identifier == "Result_Color"), b.inputs["Base Color"])
    return x, y, z


def coperta(o, x, y, z, colore):
    """Il panno col numero: le facce del dorso, gonfiate di un centimetro e mezzo; si muove col cavallo."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(c.data)
    bm.verts.ensure_lookup_table()
    for punto, verso in (((-52, 0, 0), (-1, 0, 0)), ((0, 0, 0), (1, 0, 0)), ((0, 0, 122), (0, 0, -1)), ((0, 0, 172), (0, 0, 1))):      # tagli dritti
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=punto, plane_no=verso, clear_outer=True)
    for v in bm.verts:
        v.co += v.normal * 1.6
    bm.to_mesh(c.data)
    c.data.materials.clear()
    c.data.materials.append(tinta("coperta", colore, .9))
    return c


PEZZI = (("casacca", ("spine", "shoulder", "breast", "upper_arm", "forearm")), ("calzoni", ("hips", "pelvis", "thigh")), ("stivali", ("shin", "foot", "toe")))


def fantino(casacca):
    """Un personaggio del gioco accucciato sulle staffe, coi colori della scuderia. Restituisce i suoi pezzi, gia' al loro posto sul cavallo."""
    P = attrezzi()
    prima = set(bpy.data.objects)
    P["BUSTO_MAX"] = 80
    p = P["Persona"]("folla_anziano_01", P["clip_seduta"]())
    for o in [o for o in bpy.data.objects if o not in prima]:
        bpy.data.objects.remove(o, do_unlink=True)
    # coordinate di Unity: destra, su, avanti. Sedere alto, ginocchia piegate, mani basse sul collo
    P["in_sella"](p, np.array(SELLA), MANI, 14, STAFFE)
    p.gira("DEF-neck", P["gira_asse"](np.eye(3)[0], -26))
    p.gira("DEF-head", P["gira_asse"](np.eye(3)[0], -22))
    testa, alto = p.pos("DEF-head").copy(), p.r[p.nomi.index("DEF-head")] @ p.rr[p.nomi.index("DEF-head")].T
    p.in_scena()
    nuovi = [o for o in bpy.data.objects if o not in prima]
    divisa = tinta("divisa", casacca)
    t = divisa.node_tree
    su, giu, a, b = (t.nodes.new(x) for x in ("ShaderNodeVertexColor", "ShaderNodeSeparateColor", "ShaderNodeMix", "ShaderNodeMix"))
    su.layer_name = "divisa"
    t.links.new(su.outputs[0], giu.inputs[0])
    for m, soglia, sotto, sopra in ((a, "Green", (.86, .85, .81, 1), (.03, .025, .02, 1)), (b, "Red", None, (*casacca, 1))):       # calzoni e stivali; poi la casacca
        q = t.nodes.new("ShaderNodeMath")
        q.operation = "GREATER_THAN"
        q.inputs[1].default_value = .5
        t.links.new(giu.outputs[soglia], q.inputs[0])
        m.data_type = "RGBA"
        t.links.new(q.outputs[0], m.inputs["Factor"])
        if sotto:
            m.inputs[6].default_value = sotto
        else:
            t.links.new(a.outputs[2], m.inputs[6])
        m.inputs[7].default_value = sopra
    t.links.new(b.outputs[2], t.nodes["Principled BSDF"].inputs["Base Color"])
    for o, (_, _, w) in zip(nuovi, p.mesh):              # dove finisce un capo e comincia l'altro lo dicono le ossa: il taglio viene netto anche in mezzo a una faccia
        pesi = np.stack([w[:, [any(q in nome for q in chiavi) for nome in p.nomi]].sum(1) for _, chiavi in PEZZI], 1)
        o.data.color_attributes.new("divisa", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([pesi[:, 0], pesi[:, 2], pesi[:, 1], np.ones(len(w))]).astype(np.float32).ravel())
        o.data.materials.append(divisa)
        vestito = pesi.sum(1) > .5
        for f in o.data.polygons:
            if vestito[list(f.vertices)].mean() > .5:
                f.material_index = len(o.data.materials) - 1
    # il casco: una calotta con la visiera, girata come la testa
    vv, ff, N = [], [], 20
    for j in range(8):
        a = j / 7 * math.pi * .60
        for i in range(N):
            b = i * 2 * math.pi / N
            vv.append((math.sin(a) * math.cos(b) * .118, math.cos(a) * .135, math.sin(a) * math.sin(b) * .150))
    ff = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(7) for i in range(N)]
    k = len(vv)
    vv += [(math.cos(b) * q, .015 - (q > .12) * .02, math.sin(b) * q * 1.18 + .025) for q in (.10, .155) for b in np.linspace(.5, math.pi - .5, 9)]
    ff += [(k + i, k + i + 1, k + 10 + i, k + 9 + i) for i in range(8)]
    pt = (alto @ (np.array(vv) + [0, .085, -.002]).T).T + testa
    me = bpy.data.meshes.new("casco")
    me.from_pydata(np.stack([-pt[:, 0], -pt[:, 2], pt[:, 1]], 1).tolist(), [], ff)
    me.polygons.foreach_set("use_smooth", [True] * len(ff))
    me.materials.append(tinta("casco", casacca, .35))
    casco = bpy.data.objects.new("casco", me)
    bpy.context.scene.collection.objects.link(casco)
    return nuovi + [casco]


SELLA, MANI, STAFFE = (0, 1.42, .0), (.05, 1.74, .36, .12, 1.74, .34), (.27, 1.24, -.06)       # metri dal centro del cavallo: destra, su, avanti


def cavalli(dove, quali=range(6), pose=range(POSE + 1)):
    for n in quali:
        corpo, crine, zampe, balzane, casacca, cifra = CAVALLI[n]
        s = scena(CELLA[0] * 2, CELLA[1] * 2, 40)
        s.view_settings.exposure = -.45
        bpy.ops.import_scene.gltf(filepath=os.environ["CAVALLO"])
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        for o in [o for o in bpy.data.objects if o.name == "Icosphere" or o.name == "Object_9"]:       # la forma delle ossa, la sella da cowboy
            bpy.data.objects.remove(o, do_unlink=True)
        cav = bpy.data.objects["Object_7"]
        x, y, z = mantello(cav, corpo, crine, zampe, balzane)
        coperta(cav, x, y, z, casacca)
        uomo = fantino(casacca)
        gira = Matrix.Rotation(math.radians(90), 4, "Z")   # il fantino guarda -Y: verso +X
        # il numero, sul fianco che si vede
        t = bpy.data.curves.new("numero", "FONT")
        t.body, t.size, t.align_x, t.align_y, t.extrude = str(n + 1), .35, "CENTER", "CENTER", .004
        t.font = bpy.data.fonts.load(os.path.join(RISORSE, "Hud", "BarlowSemiCondensed-Bold.ttf"))
        t.materials.append(tinta("cifra", cifra, .9))
        num = bpy.data.objects.new("numero", t)
        s.collection.objects.link(num)
        num.visible_shadow = False
        camera(s, LARGA, (-.09, 0, 1.27), ALZATA)
        arm.animation_data_create()
        for tr in arm.animation_data.nla_tracks:
            tr.mute = True
        ossa = arm.pose.bones

        def posa(azione, f, corre):
            """Il fotogramma dell'azione; di corsa col collo disteso, la coda al vento e la falcata piu' lunga."""
            for b in ossa:
                b.matrix_basis = Matrix()
            a = bpy.data.actions[azione]
            arm.animation_data.action, arm.animation_data.action_slot = a, a.slots[0]
            s.frame_set(int(f), subframe=f - int(f))
            bpy.context.view_layer.update()
            arm.animation_data.action = None              # la posa resta, e adesso si puo' ritoccare
            if corre:
                lato = Vector((0, 1, 0))
                for osso, g in (("Neck_5", 13), ("Poll_4", 14), ("Head_3", -36), ("Tail1_21", 38), ("Tail2_20", -26)):
                    b = ossa[osso]
                    m = arm.matrix_world @ b.matrix
                    perno = m.translation.copy()
                    m = Matrix.Translation(perno) @ Matrix.Rotation(math.radians(g), 4, lato) @ Matrix.Translation(-perno) @ m
                    b.matrix = arm.matrix_world.inverted() @ m
                    bpy.context.view_layer.update()
        for k in pose:
            if k < POSE:
                posa("Gallop", .8 + 12.8 * k / POSE, True)
            else:
                posa("Idle_HeadTail", 20, False)
            sella = (arm.matrix_world @ ossa["Saddle_17"].matrix).translation
            d = Vector(((sella.x + .118) * .5, 0, (sella.z - SELLA0) * .8))
            for o in uomo:
                o.matrix_world = Matrix.Translation(d) @ gira
            num.matrix_world = Matrix.Translation((sella.x - .20, -.55, sella.z - .15 - .2 * math.tan(math.radians(ALZATA)))) @ Matrix.Rotation(math.radians(90), 4, "X")
            scatta(s, f"cavallo_{n}_{k:02d}", dove)


SELLA0 = 1.62                                            # quanto e' alto il dorso nella posa su cui e' misurato il fantino


# ---------------------------------------------------------------- il foglio (Python normale)

def monta(dove, uscita):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    foglio = np.zeros((H, L, 4), np.float32)
    for f in sorted(os.listdir(dove)):                    # le foto appena fatte si tengono in webp: un decimo del posto
        if f.endswith(".png"):
            Image.open(os.path.join(dove, f)).save(os.path.join(dove, f[:-3] + "webp"), quality=95, method=2)
            os.remove(os.path.join(dove, f))

    def metti(nome, a):
        x, y, w, h = ZONE[nome]
        foglio[y:y + h, x:x + w, :a.shape[2]] = a
        if a.shape[2] == 3:
            foglio[y:y + h, x:x + w, 3] = 1

    def leggi(nome):
        """Una foto alla misura della sua zona. Rimpicciolire a colori premoltiplicati: niente bordi scuri."""
        im = Image.open(os.path.join(dove, nome + ".webp")).convert("RGBA")
        a = np.asarray(im, np.float32) / 255
        a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
        w, h = ZONE[nome][2:]
        k = im.width // w
        a = a.reshape(h, k, w, k, 4).mean((1, 3))
        a[..., :3] /= np.maximum(a[..., 3:], 1e-4)
        return a

    def sbava(a, giri=6):
        """Sotto il trasparente si allarga il colore del bordo: da lontano (mipmap) non esce un filo nero."""
        c, m = a[..., :3] * (a[..., 3:] > .02), (a[..., 3] > .02).astype(np.float32)
        for _ in range(giri):
            n = sum(np.roll(np.roll(m, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))
            t = sum(np.roll(np.roll(c * m[..., None], i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))
            nuovo = (m == 0) & (n > 0)
            c[nuovo] = t[nuovo] / n[nuovo][:, None]
            m[nuovo] = 1
        return np.dstack([c, a[..., 3]])

    # la campagna col suo cielo: chiaro all'orizzonte, qualche nuvola lunga (si ripete anche lei)
    w, h = ZONE["campagna"][2:]
    a = leggi("campagna")
    v = np.linspace(0, 1, h)[:, None, None]
    cielo = np.repeat(np.array([.33, .57, .86]) * (1 - v) + np.array([.86, .93, .97]) * v, w, 1)
    X, Y = np.meshgrid(np.arange(w) / w * 2 * np.pi, np.arange(h) / h)
    r = np.random.default_rng(3)
    nubi = sum(np.sin(X * k + r.random() * 6.3 + 3 * np.sin(Y * (4 + k) + r.random() * 6)) * np.sin(Y * 9 * (1 + k * .13) + r.random() * 6) / k ** .5 for k in (2, 3, 5, 8, 13, 21))
    nubi = np.clip((nubi - .8) * .55, 0, .8)[..., None] * np.clip(1.25 - 2.2 * Y, 0, 1)[..., None]
    cielo = cielo * (1 - nubi) + np.array([1, .985, .96]) * nubi
    metti("campagna", a[..., :3] * a[..., 3:] + cielo * (1 - a[..., 3:]))
    for n in ("steccato", "gente", "tribuna", "gabbia"):
        metti(n, sbava(leggi(n)))
    for i in range(len(CAVALLI)):
        for k in range(POSE + 1):
            j = i * (POSE + 1) + k
            ZONE[f"cavallo_{i}_{k:02d}"] = (j % 16 * CELLA[0], j // 16 * CELLA[1], *CELLA)
            metti(f"cavallo_{i}_{k:02d}", sbava(leggi(f"cavallo_{i}_{k:02d}")))

    # la pista: erba tosata a strisce, con le zolle
    w, h = ZONE["pista"][2:]
    t = Image.open(os.path.join(RISORSE, "Textures", "prato_verde.png")).convert("RGB").resize((256, 96), Image.LANCZOS)
    a = np.tile(np.asarray(t, np.float32) / 255, (2, 8, 1))
    a = (a - a.mean((0, 1))) * .42 + np.array([.35, .48, .19])
    grana = np.asarray(Image.fromarray((r.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 - .5
    macchie = np.asarray(Image.fromarray((np.tile(r.random((h, w)), (1, 3)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32)[:, w:2 * w] / 255 - .5
    Y, X = np.mgrid[0:h, 0:w]
    strisce = np.clip(np.sin((X + (Y / h - .5) * -140) / w * 2 * np.pi * 8) * 9, -1, 1) * .10          # di sbieco come le linee sulla pista
    a = a * (1 + strisce + macchie * .7)[..., None] + (grana * .22)[..., None] * [.9, 1, .6]
    zolle = np.clip((macchie + grana * .55 - .085) * 14, 0, 1)[..., None] * .38
    a = a * (1 - zolle) + np.array([.40, .31, .17]) * zolle
    metti("pista", np.clip(a, 0, 1))

    # pezzi piccoli, disegnati grandi e rimpiccioliti
    def pezzo(nome, disegna, k=4):
        w, h = ZONE[nome][2:]
        im = Image.new("RGBA", (w * k, h * k), (255, 255, 255, 0))
        disegna(ImageDraw.Draw(im), w * k, h * k)
        a = np.asarray(im, np.float32) / 255
        a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]).reshape(h, k, w, k, 4).mean((1, 3))
        a[..., :3] /= np.maximum(a[..., 3:], 1e-4)
        a[a[..., 3] < 1e-3, :3] = 1
        metti(nome, a)
    metti("bianco", np.ones((16, 16, 4)))
    pezzo("tondo", lambda d, w, h: d.ellipse((8, 8, w - 9, h - 9), fill="white"))
    pezzo("tessera", lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), 72, fill="white"))      # angoli da 18: si allunga dal mezzo
    pezzo("freccia", lambda d, w, h: (d.polygon([(4, 24), (w - 5, 24), (w / 2, h - 6)], fill=(14, 9, 6)), d.polygon([(40, 48), (w - 41, 48), (w / 2, h - 52)], fill="white")))
    q = np.indices((256, 64)) // 16
    metti("scacchi", np.repeat(np.where((q[0] + q[1]) % 2, .93, .07)[..., None], 3, 2) + grana[:128].reshape(-1)[:256 * 64].reshape(256, 64, 1) * .25)
    # il palo d'arrivo: bianco, con in cima il disco rosso
    pezzo("traguardo", lambda d, w, h: (d.rectangle((w / 2 - 13, 120, w / 2 + 13, h), fill=(40, 34, 30)), d.rectangle((w / 2 - 9, 120, w / 2 + 9, h), fill=(244, 240, 230)),
                                        d.ellipse((8, 4, w - 9, w - 13), fill=(40, 34, 30)), d.ellipse((14, 10, w - 15, w - 19), fill=(214, 34, 24)), d.ellipse((74, 70, w - 75, w - 79), fill=(246, 242, 232))))
    Y, X = np.mgrid[0:128, 0:128] / 63.5 - 1
    sbuffi = np.zeros((128, 128))
    for _ in range(26):                                                                     # una nuvoletta di polvere: tanti sbuffi morbidi
        g, d, m = r.random() * 6.28, r.random() ** .7 * .5, .22 + r.random() * .22
        sbuffi += np.clip(1 - np.hypot(X - d * math.cos(g), Y - d * math.sin(g) * .8) / m, 0, 1) ** 1.5 * .45
    metti("polvere", np.dstack([np.full((128, 128), k) for k in (.62, .55, .40)] + [np.clip(sbuffi, 0, 1) * .85 * np.clip((1 - np.hypot(X, Y)) * 4, 0, 1)]))
    metti("bagliore", np.dstack([np.ones((128, 128))] * 3 + [np.clip(1 - np.hypot(X, Y), 0, 1) ** 2.2]))
    Y, X = (np.mgrid[0:64, 0:256] + .5) / np.array([32, 128])[:, None, None] - 1
    metti("ombra", np.dstack([np.zeros((64, 256))] * 3 + [np.clip(1.15 - np.hypot(X, Y), 0, 1) ** 1.2 * .62]))

    # il titolo, dorato col bordo scuro
    caratteri = os.path.join(RISORSE, "Hud")
    w, h = ZONE["titolo"][2:]
    f = ImageFont.truetype(os.path.join(caratteri, "OleoScript-Bold.ttf"), 78 * 3)
    grande = lambda sp: Image.new("L", (w * 3, h * 3), 0)      # noqa: E731
    lettere, orlo = grande(0), grande(1)
    ImageDraw.Draw(lettere).text((w * 1.5, h * 1.5), "Corsa dei Cavalli", font=f, fill=255, anchor="mm")
    ImageDraw.Draw(orlo).text((w * 1.5, h * 1.5), "Corsa dei Cavalli", font=f, fill=255, anchor="mm", stroke_width=15, stroke_fill=255)
    m, o = (np.asarray(x.resize((w, h), Image.LANCZOS), np.float32)[..., None] / 255 for x in (lettere, orlo))
    v = np.clip((np.arange(h) / h - .2) / .6, 0, 1)[:, None, None]
    oro = np.array([1, .90, .55]) * (1 - v) + np.array([.93, .56, .12]) * v
    metti("titolo", np.concatenate([oro * m + np.array([.30, .05, .03]) * (1 - m), o], 2))

    # le lettere della diretta: bianche, il colore lo dà il gioco
    f = ImageFont.truetype(os.path.join(caratteri, "BarlowSemiCondensed-Bold.ttf"), CORPO * 4)
    misure, x, riga = [], 4, 0
    for c in LETTERE:
        passo = f.getlength(c) / 4
        largo = int(math.ceil(passo)) + 6
        if x + largo > 2040:
            x, riga = 4, riga + 1
        im = Image.new("L", (largo * 4, 240), 0)
        ImageDraw.Draw(im).text((12, 184), c, font=f, fill=255, anchor="ls")                # la linea di base è a 46 dall'alto
        g = np.asarray(im, np.float32).reshape(60, 4, largo, 4).mean((1, 3)) / 255
        foglio[RIGHE[riga]:RIGHE[riga] + 60, x:x + largo] = np.dstack([np.ones_like(g)] * 3 + [g])
        misure.append({"c": c, "x": x, "y": RIGHE[riga], "w": largo, "passo": round(passo, 2)})
        x += largo + 2
    corridori = []
    for i in range(len(CAVALLI)):                                                          # dove comincia e finisce il cavallo, in media, e dov'e' terra
        q = []
        for k in range(POSE + 1):
            x, y, w, h = ZONE[f"cavallo_{i}_{k:02d}"]
            pieno = foglio[y:y + h, x:x + w, 3] > .5
            colonne, righe = np.nonzero(pieno.any(0))[0], np.nonzero(pieno.any(1))[0]
            q.append((colonne[0], colonne[-1] + 1, righe[0], righe[-1] + 1))
        q = np.array(q, float)
        corridori.append({"coda": round(q[:POSE, 0].mean(), 1), "muso": round(q[:POSE, 1].mean(), 1), "musoFermo": q[POSE, 1], "tetto": q[:POSE, 2].min(), "terra": round(np.sort(q[:POSE, 3])[-3:].mean() - 2, 1)})
    Image.fromarray((np.clip(foglio, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(uscita + ".png", optimize=True)
    with open(uscita + "_misure.json", "w", encoding="utf-8") as g:
        g.write('{\n  "corridori": [\n' + ",\n".join("    " + json.dumps(p) for p in corridori) + '\n  ],\n  "lettere": [\n'
                + ",\n".join("    " + json.dumps(m, ensure_ascii=False) for m in misure) + "\n  ]\n}\n")
    print("FOGLIO", uscita + ".png")


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:] if bpy is None else []
    prova = a.pop(a.index("--prova") + 1) if "--prova" in a else None
    pose = [int(k) for k in a.pop(a.index("--pose") + 1).split(",")] if "--pose" in a else range(POSE + 1)
    dove = prova or FOTO
    os.makedirs(dove, exist_ok=True)
    if bpy is None:
        monta(dove, os.path.join(prova or os.path.join(RISORSE, "Hud"), "corsa_cavalli"))
    else:
        tutte = ["campagna", "steccato", "gente", "tribuna", "gabbia", *[f"cavallo_{i}" for i in range(len(CAVALLI))]]
        for f in [x for x in a if x in tutte] or tutte:
            if f.startswith("cavallo_"):
                cavalli(dove, [int(f[-1])], pose)
            else:
                globals()[f](dove)
