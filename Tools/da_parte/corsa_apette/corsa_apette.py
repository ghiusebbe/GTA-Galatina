"""
Le figure della corsa delle Apette (sala SalentoBet), in un foglio solo: Resources/Salento/Hud/corsa_apette.png, 2048 x 1024, con le
misure in corsa_apette_misure.json. Prima le foto, con Blender; poi il foglio, con Python (numpy e pillow):

    blender -b -t 2 --python Tools/corsa_apette.py -- [--prova <cartella>] [piloti] [pilota_<n>] [campagna] [muretto] [gente]
    python3 Tools/corsa_apette.py [--prova <cartella>]

Sono foto dei modelli del gioco: i quattro mezzi visti di fianco con chi li guida, la campagna che scorre dietro, il muretto lungo la
strada e la gente che tifa. Campagna, muretto e strada si ripetono: il bordo destro continua nel sinistro. Senza nomi le rifà tutte;
le foto restano in Tools/sorgenti/apette/. Con --prova niente finisce nel gioco. Chi muove tutto è Missions/CorsaApette.cs.

Gli FBX sono in Git LFS: git lfs pull --include="Assets/Salento/Resources/Salento/Veicoli/{600,462,410,531}.fbx,Assets/Salento/Animazioni/animazioni.fbx"
e quelli dei personaggi nominati qui sotto (Resources/Salento/Personaggi/).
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
FOTO = os.path.join(QUI, "sorgenti", "apette")
L, H = 2048, 1024
ZONE = {"campagna": (0, 0, 2048, 288), "muretto": (0, 288, 2048, 96),       # x, y dall'alto, larghezza, altezza
        **{f"pilota_{i}": (i * 384, 384, 384, 256) for i in range(4)},
        "scacchi": (1536, 384, 64, 256), "polvere": (1600, 384, 128, 128), "ombra": (1728, 384, 256, 64), "freccia": (1728, 448, 64, 64),
        "tondo": (1792, 448, 64, 64), "tessera": (1856, 448, 64, 64), "bagliore": (1600, 512, 128, 128), "bandiera": (1728, 512, 128, 96),
        "bianco": (1984, 384, 16, 16), "strada": (0, 640, 2048, 160), "gente": (0, 800, 1024, 104), "titolo": (1024, 800, 640, 104)}
LETTERE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÀÈÉÌÒÙàèéìòù0123456789.,:;!?'’°€+-–%/()«» "
RIGHE, CORPO = (904, 964), 48                            # due righe di lettere alte 60
ALZATA = 9                                               # gradi da cui si guardano i mezzi
PILOTI = [("531", "folla_anziano_01", (.93, .30, .02), 4.0),       # veicolo, chi si vede sopra, tinta, metri di foto; dal fondo della strada: dietro i più alti
          ("600", None, (.93, .62, .05), 3.1), ("462", "folla_uomo_02", (.90, .90, .86), 3.1), ("410", None, (.72, .05, .04), 4.35)]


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
    s = scena(L, 288, 40)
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


def muretto(dove):
    """Il muretto a secco sul bordo della strada: 44,5 metri, a grandezza dei mezzi."""
    W = 2048 / 88.0
    s = scena(L, 96, 48)
    camera(s, W, (0, 0, .50), ALZATA)
    r = random.Random(5)
    # come World/Muretto.cs: moduli da 2 metri che si incastrano (la fine dell'uno è l'inizio dell'altro) attorno a un nucleo scuro
    fila = ["aa1", "ab1", "bb1", "bc1", "cc1", "ac1", "aa2", "ab2", "bb2", "bc2", "cc2", "ac2"]
    passo = W / len(fila)
    for i, n in enumerate(fila):
        oggetto("muretto_" + n, -W / 2 + (i + .5) * passo, .4, 90 if n[:2] == "ac" else -90, 1.0, ripeti=W)      # ac girato va da c ad a
    me = bpy.data.meshes.new("nucleo")
    me.from_pydata([(x, .4 + y, z) for x in (-W, W) for y, z in ((-.33, 0), (-.20, .78), (.20, .78), (.33, 0))], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)])
    me.materials.append(materiale({"name": "nucleo", "color": (.33, .30, .26)}))
    s.collection.objects.link(bpy.data.objects.new("nucleo", me))
    for i in range(16):
        oggetto(r.choice(["erba_secca", "erba_fiorita", "erba_secca"]), -W / 2 + r.random() * W, -.35 - r.random() * .3, r.random() * 360, .45 + r.random() * .25, ripeti=W)
    scatta(s, "muretto", dove)


# ---------------------------------------------------------------- i mezzi

def attrezzi():
    """Tools/pilota_moto.py sa mettere in posa un personaggio: se ne usano i pezzi, senza il suo main."""
    codice = open(os.path.join(QUI, "pilota_moto.py"), encoding="utf-8").read()
    P = {"__file__": os.path.join(QUI, "pilota_moto.py"), "__name__": "pilota"}
    exec(compile(codice.rsplit("\nmain()", 1)[0], "pilota_moto.py", "exec"), P)
    return P


GENTE = [("folla_uomo_04", "Dance_Loop", 6), ("folla_donna_01", "Yes", 12), ("folla_anziano_01", "Idle_FoldArms_Loop", 3), ("folla_donna_06", "Dance_Loop", 14),
         ("folla_uomo_07", "Arrabbiato_Loop", 9), ("folla_donna_09", "Sorpreso", 12), ("folla_anziana_01", "Idle_Talking_Loop", 8), ("folla_donna_04", "Dance_Loop", 24)]


def gente(dove):
    """Otto persone dietro al muretto, a grandezza dei mezzi: si vedono dalla vita in su."""
    P = attrezzi()
    W = 1024 / 88.0
    s = scena(1024, 104, 48)
    camera(s, W, (0, 0, 1.52), ALZATA)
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
    via = [o for o in bpy.data.objects if o not in fisso]
    for o in via:
        bpy.data.objects.remove(o, do_unlink=True)
    r = random.Random(4)
    for i, ((chi, _, _), posa) in enumerate(zip(GENTE, pose)):
        prima = set(bpy.data.objects)
        p = P["Persona"](chi, posa)
        for o in [o for o in bpy.data.objects if o not in prima]:
            bpy.data.objects.remove(o, do_unlink=True)
        p.in_scena()
        for o in [o for o in bpy.data.objects if o not in prima]:
            o.matrix_world = Matrix.Translation((-W / 2 + (i + .5) * W / 8 + r.uniform(-.2, .2), 1.0 + r.uniform(0, .5), 0)) @ Matrix.Rotation(r.uniform(-.5, .5), 4, "Z")
    scatta(s, "gente", dove)


def bianca(mat):
    """La Vespetta della corsa è bianca: nella sua texture si schiarisce solo la lamiera rossa, non sella, gomme e cromo."""
    im = next(n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
    p = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(p)
    p = p.reshape(-1, 4)
    alto, basso = p[:, :3].max(1), p[:, :3].min(1)
    rosso = np.clip(((alto - basso) / np.maximum(alto, 1e-3) - .5) / .15, 0, 1) * (p[:, 0] >= alto - 1e-4) * np.clip((alto - .12) / .08, 0, 1)
    chiaro = np.clip(alto / np.percentile(alto[rosso > .9], 70), 0, 1.1)[:, None] * np.array([.88, .87, .82])
    p[:, :3] += (chiaro - p[:, :3]) * rosso[:, None]
    im.pixels.foreach_set(p.ravel())
    im.update()


def ruote(i, larga, dove):
    """Dove stanno, nella foto, le due ruote dal lato che si vede (centro e raggio in pixel) e la linea di terra: in gioco girano."""
    bpy.context.view_layer.update()
    a, k, alta, fuori, terra = math.radians(ALZATA), 384 / larga, larga * 256 / 384, [], []
    tutte = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("Ruota") and len(o.data.vertices):
            v = np.array([o.matrix_world @ Vector(b) for b in o.bound_box])
            tutte.append((v.min(0), v.max(0)))
    for davanti in (False, True):
        q, w = min((r for r in tutte if (r[0][1] + r[1][1] < 0) == davanti), key=lambda r: r[0][0])
        raggio, z, y = (w[2] - q[2]) / 2, (q[2] + w[2]) / 2, q[0]                # la faccia di fuori della ruota
        def alto(z, y): return 128 - k * ((z - (alta / 2 * .90 - .02)) * math.cos(a) + y * math.sin(a))      # noqa: E704, E731
        fuori += [192 - k * (q[1] + w[1]) / 2, alto(z, y), raggio * k]
        terra.append(alto(q[2], y))
    with open(os.path.join(dove, f"pilota_{i}.json"), "w") as f:
        json.dump({"metri": larga, "terra": round(float(np.mean(terra)), 1), "ruote": [round(float(x), 1) for x in fuori]}, f)


def piloti(dove, quali=range(4)):
    P = attrezzi()
    voci = {str(v["model"]): v for v in json.load(open(os.path.join(RISORSE, "veicoli.json"), encoding="utf-8-sig"))["veicoli"]}
    for i in quali:
        mod, chi, tinta, larga = PILOTI[i]
        s = scena(384 * 2, 256 * 2, 72)
        if chi:
            persona = P["Persona"](chi, P["clip_seduta"]())
            for o in [o for o in bpy.data.objects if o.name != "sole"]:
                bpy.data.objects.remove(o, do_unlink=True)
        for o in P["importa"](os.path.join(RISORSE, "Veicoli", mod + ".fbx")):
            for m in {x.material for x in o.material_slots if x.material}:
                b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
                if b and m.name.startswith("vernice"):
                    for k in list(b.inputs["Base Color"].links):
                        m.node_tree.links.remove(k)
                    b.inputs["Base Color"].default_value = (*tinta, 1)
                    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = .35, 0
        ruote(i, larga, dove)
        if mod == "462":
            bianca(bpy.data.materials["lamiera_vespa"])
        if chi:
            v = voci[mod]
            P["in_sella"](persona, v["seat"], v.get("manubrio"), v.get("gambe", 0), v.get("pedane"))
            persona.in_scena()
        # i mezzi guardano -Y: si girano verso destra (+X) e si vedono dal loro fianco
        gira = Matrix.Rotation(math.radians(90), 4, "Z")
        for o in [o for o in bpy.context.scene.objects if o.parent is None and o.type != "LIGHT"]:
            o.matrix_world = gira @ o.matrix_world
        alta = larga * 256 / 384
        camera(s, larga, (0, 0, alta / 2 * .90 - .02), ALZATA)
        scatta(s, f"pilota_{i}", dove)


# ---------------------------------------------------------------- il foglio (Python normale)

def monta(dove, uscita):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    foglio = np.zeros((H, L, 4), np.float32)

    def metti(nome, a):
        x, y, w, h = ZONE[nome]
        foglio[y:y + h, x:x + w, :a.shape[2]] = a
        if a.shape[2] == 3:
            foglio[y:y + h, x:x + w, 3] = 1

    def leggi(nome):
        """Una foto alla misura della sua zona. Rimpicciolire a colori premoltiplicati: niente bordi scuri."""
        im = Image.open(os.path.join(dove, nome + ".png")).convert("RGBA")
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
    for n in ("muretto", "gente", *[f"pilota_{i}" for i in range(4)]):
        metti(n, sbava(leggi(n)))

    # la strada: l'asfalto del gioco schiacciato dalla prospettiva, strisce consumate, terra rossa ai bordi
    w, h = ZONE["strada"][2:]
    t = Image.open(os.path.join(RISORSE, "Textures", "asfalto_rattoppato.png")).convert("RGB").resize((512, 160), Image.LANCZOS)
    a = np.tile(np.asarray(t, np.float32) / 255, (1, 4, 1))
    a = np.clip((a - a.mean()) * 1.5 + .36, 0, 1) * [1, .98, .95]
    grana = np.asarray(Image.fromarray((r.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 - .5
    macchie = np.asarray(Image.fromarray((np.tile(r.random((h, w)), (1, 3)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32)[:, w:2 * w] / 255 - .5
    a += (grana * .35 + macchie * 1.6)[..., None]
    for k in range(1, 4):                                                                   # le strisce fra le corsie
        y = int(h * (.06 + .88 * k / 4))
        for x in range(0, w, 512):
            z = np.clip(.8 + grana[y:y + 4, x + 60:x + 300] * 3, 0, 1)[..., None]
            a[y:y + 4, x + 60:x + 300] = a[y:y + 4, x + 60:x + 300] * (1 - z) + np.array([.90, .89, .84]) * z
    bordo = np.abs(np.arange(h) - h / 2)[:, None] / (h / 2) + grana * .10 + macchie * .5
    z = np.clip((bordo - .955) / .05, 0, 1)[..., None]
    a = a * (1 - z) + (np.array([.56, .33, .20]) + (grana * .6)[..., None]) * z
    metti("strada", np.clip(a, 0, 1))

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
    w, h = ZONE["bandiera"][2:]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    onda = 7 * np.sin(X / w * 7.5) * (X / w)
    u, v = X / w, (Y - 10 - onda) / (h - 22)
    q = (np.floor(u * 6) + np.floor(v * 4)) % 2
    luce = 1 + .22 * np.cos(X / w * 7.5)
    metti("bandiera", np.dstack([np.clip(np.where(q > 0, .92, .08) * luce, 0, 1)] * 3 + [((v >= 0) & (v < 1)).astype(np.float32)]))
    Y, X = np.mgrid[0:128, 0:128] / 63.5 - 1
    sbuffi = np.zeros((128, 128))
    for _ in range(26):                                                                     # una nuvoletta di polvere: tanti sbuffi morbidi
        g, d, m = r.random() * 6.28, r.random() ** .7 * .5, .22 + r.random() * .22
        sbuffi += np.clip(1 - np.hypot(X - d * math.cos(g), Y - d * math.sin(g) * .8) / m, 0, 1) ** 1.5 * .45
    metti("polvere", np.dstack([np.full((128, 128), k) for k in (.80, .68, .54)] + [np.clip(sbuffi, 0, 1) * .85 * np.clip((1 - np.hypot(X, Y)) * 4, 0, 1)]))
    metti("bagliore", np.dstack([np.ones((128, 128))] * 3 + [np.clip(1 - np.hypot(X, Y), 0, 1) ** 2.2]))
    Y, X = (np.mgrid[0:64, 0:256] + .5) / np.array([32, 128])[:, None, None] - 1
    metti("ombra", np.dstack([np.zeros((64, 256))] * 3 + [np.clip(1.15 - np.hypot(X, Y), 0, 1) ** 1.2 * .62]))

    # il titolo, dorato col bordo scuro
    caratteri = os.path.join(RISORSE, "Hud")
    w, h = ZONE["titolo"][2:]
    f = ImageFont.truetype(os.path.join(caratteri, "OleoScript-Bold.ttf"), 78 * 3)
    grande = lambda sp: Image.new("L", (w * 3, h * 3), 0)      # noqa: E731
    lettere, orlo = grande(0), grande(1)
    ImageDraw.Draw(lettere).text((w * 1.5, h * 1.5), "Corsa delle Apette", font=f, fill=255, anchor="mm")
    ImageDraw.Draw(orlo).text((w * 1.5, h * 1.5), "Corsa delle Apette", font=f, fill=255, anchor="mm", stroke_width=15, stroke_fill=255)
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
        if x + largo > L - 4:
            x, riga = 4, riga + 1
        im = Image.new("L", (largo * 4, 240), 0)
        ImageDraw.Draw(im).text((12, 184), c, font=f, fill=255, anchor="ls")                # la linea di base è a 46 dall'alto
        g = np.asarray(im, np.float32).reshape(60, 4, largo, 4).mean((1, 3)) / 255
        foglio[RIGHE[riga]:RIGHE[riga] + 60, x:x + largo] = np.dstack([np.ones_like(g)] * 3 + [g])
        misure.append({"c": c, "x": x, "y": RIGHE[riga], "w": largo, "passo": round(passo, 2)})
        x += largo + 2
    piloti = [json.load(open(os.path.join(dove, f"pilota_{i}.json"))) for i in range(4)]
    for i, p in enumerate(piloti):                                                         # dove comincia e finisce il mezzo nella foto
        x, y, w, h = ZONE[f"pilota_{i}"]
        pieno = foglio[y:y + h, x:x + w, 3] > .5
        colonne, righe = np.nonzero(pieno.any(0))[0], np.nonzero(pieno.any(1))[0]
        p["coda"], p["muso"], p["tetto"] = int(colonne[0]), int(colonne[-1]) + 1, int(righe[0])
    Image.fromarray((np.clip(foglio, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(uscita + ".png", optimize=True)
    with open(uscita + "_misure.json", "w", encoding="utf-8") as g:
        g.write('{\n  "piloti": [\n' + ",\n".join("    " + json.dumps(p) for p in piloti) + '\n  ],\n  "lettere": [\n'
                + ",\n".join("    " + json.dumps(m, ensure_ascii=False) for m in misure) + "\n  ]\n}\n")
    print("FOGLIO", uscita + ".png")


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:] if bpy is None else []
    prova = a.pop(a.index("--prova") + 1) if "--prova" in a else None
    dove = prova or FOTO
    os.makedirs(dove, exist_ok=True)
    if bpy is None:
        monta(dove, os.path.join(prova or os.path.join(RISORSE, "Hud"), "corsa_apette"))
    else:
        for f in [x for x in a if x in ("piloti", "campagna", "muretto", "gente") or x[:-1] == "pilota_"] or ["piloti", "campagna", "muretto", "gente"]:
            if f[:-1] == "pilota_":
                piloti(dove, [int(f[-1])])
            else:
                globals()[f](dove)
