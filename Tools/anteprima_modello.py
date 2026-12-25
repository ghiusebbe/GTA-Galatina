"""
Anteprime di un modello di luogo e foglio di confronto fra modelli, da lanciare con Blender.

  blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- <cartella> [viste...]
      Viste (tutte se non ne indichi): insieme, fronte, dettaglio, retro. Un PNG per vista in <cartella>.
      La camera si regola da sola sulle misure della collezione "Modello" (facciata verso -Y, base a Z=0).
      Ogni vista dura 20-25 secondi: se hai un tempo limite di due minuti, chiedine al massimo quattro.

  blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- --foto <misure.json> <cartella foto> <uscita.png> [foto...]
      Rende il modello dallo stesso punto in cui è stata scattata ogni foto e mette in fila: foto | modello | sovrapposti.
      Le camere le calcola Tools/fotocamera_foto.py. È il controllo della prospettiva: obbligatorio per i monumenti veri.

  blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- --scatto <uscita.png> <x,z,d> <x,z,d> [lente] [larg,alt] [sole] [bozza]
      Uno scatto solo da dove vuoi: punto della camera, punto guardato (coordinate del modello: x dall'asse, z da terra, d verso chi
      guarda), lente in mm (50), pixel (900,1200), gradi del sole attorno al verticale (-40). Per i primi piani di statue e dettagli.
      Con "bozza" in fondo è quattro volte più svelto: per le prove; senza, per l'immagine da mostrare.
      Con "interno" si accendono le lampade del campo `interno` di world.json (Bar Sport, casa di nonna Tetta).
      Con "arredi" ci sono anche gli alberi, gli arredi e i muretti a secco del luogo (campi `arredi` e `muretti` di world.json);
      con "mare=<quota>" l'acqua a quella quota. Il suolo si cambia con "suolo=<texture>" (suolo_bosco, suolo_incolto...).

  blender -b --python Tools/anteprima_modello.py -- --confronto <immagine.png> <id> <id> [<id>...]
      Mette in fila i modelli Modelli/<id>.blend alla stessa scala, stessa luce e fondo grigio, e stampa
      per ognuno larghezza, altezza, triangoli e lato delle texture.
      I .blend presi da Git LFS in cloud hanno le texture con i percorsi del PC: lo script lo dice e li mostra
      senza texture. Per quei modelli il confronto vale per scala e quantità di dettaglio, non per i colori.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def scena(sfondo, energia_cielo=0.9):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version < (5, 0, 0) else "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("anteprima")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*sfondo, 1)
    bg.inputs[1].default_value = energia_cielo
    sole = bpy.data.objects.new("anteprima_sole", bpy.data.lights.new("anteprima_sole", "SUN"))
    sc.collection.objects.link(sole)
    sole.data.energy = 3.0
    sole.rotation_euler = (math.radians(55), 0, math.radians(-40))
    cam = bpy.data.objects.new("anteprima_cam", bpy.data.cameras.new("anteprima_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def fossato():
    """sagoma dello scavo (campo `scavo` del luogo in world.json) nelle coordinate del modello aperto; None se il terreno è intero."""
    id_ = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
    with open(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "world.json"), encoding="utf-8") as f:
        luogo = next((p for p in json.load(f)["pois"] if p["id"] == id_), {})
    if not luogo.get("scavo"):
        return None
    a = math.radians(luogo.get("heading", 0))
    pt = [[float(n) for n in c.split(",")] for c in luogo["scavo"].split(";")]
    return [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in pt]


def pendio():
    """funzione quota(x, y) nelle coordinate del modello aperto, dal file Tools/sorgenti/<id>/terreno.json (chi segue il pendio
    vero, "terrenoVero", se lo salva dai nodi di rilievo.bytes); None se non c'è: il terreno è piano."""
    file = os.path.join(REPO, "Tools", "sorgenti", os.path.splitext(os.path.basename(bpy.data.filepath))[0], "terreno.json")
    if not os.path.isfile(file):
        return None
    with open(file, encoding="utf-8") as f:
        t = json.load(f)
    a, q, passo, (px, pz) = math.radians(t["verso"]), t["quote"], t["passo"], t["punto"]
    mx, mz = len(q[0]) - 1.001, len(q) - 1.001

    def quota(x, y):
        gx = min(max(px + (x * math.cos(a) + y * math.sin(a)) / passo, 0), mx)
        gz = min(max(pz + (-x * math.sin(a) + y * math.cos(a)) / passo, 0), mz)
        i, j = int(gx), int(gz)
        u, v, (a0, b0), (c0, e0) = gx - i, gz - j, q[j][i:i + 2], q[j + 1][i:i + 2]
        return a0 + (b0 - a0) * u + (e0 - b0) * v if u >= v else a0 + (e0 - c0) * u + (c0 - a0) * v
    return quota


def dalla_riva(v):
    """metri dalla linea di costa del gioco (positivi a terra) per un elenco di punti (x, y) del modello aperto."""
    sys.path.insert(0, os.path.join(REPO, "Tools"))
    import proiezione
    with open(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "world.json"), encoding="utf-8") as f:
        w = json.load(f)
    id_, p = os.path.splitext(os.path.basename(bpy.data.filepath))[0], proiezione.Proiezione(w)
    luogo = next(q for q in w["pois"] if q["id"] == id_)
    t = next((t for t in w["towns"] if t["id"] == luogo.get("town")), luogo)
    s, a = luogo.get("offset") or {}, math.radians(luogo.get("heading", 0))
    qui = np.array(p.gioco(t["lat"], t["lon"])[:2], float) + ((luogo["lon"] - t["lon"]) * 111320 * math.cos(math.radians(w["origin"]["lat"])) + s.get("x", 0),
                                                              (luogo["lat"] - t["lat"]) * 110574 + s.get("y", 0))
    c = np.array([p.gioco(q["lat"], q["lon"])[:2] for q in w["coastline"]], float) - qui
    c = np.stack([c[:, 0] * math.cos(a) - c[:, 1] * math.sin(a), c[:, 0] * math.sin(a) + c[:, 1] * math.cos(a)], 1)
    v, d, dentro = np.array(v, float), np.full(len(v), 1e9), np.zeros(len(v), bool)
    for a, b in zip(c, np.roll(c, -1, 0)):
        if a[1] != b[1]:
            dentro ^= ((a[1] > v[:, 1]) != (b[1] > v[:, 1])) & (v[:, 0] < (b[0] - a[0]) * (v[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
        k = np.clip(((v - a) @ (b - a)) / max(1e-9, (b - a) @ (b - a)), 0, 1)
        d = np.minimum(d, np.hypot(*(v - a - k[:, None] * (b - a)).T))
    return np.where(dentro, d, -d)


def suolo(x0, x1, y0, y1, colore, mare=None):
    me = bpy.data.meshes.new("anteprima_suolo")
    v, f, buco, alto = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [[0, 1, 2, 3]], fossato(), pendio()
    if alto:
        n, m = math.ceil((x1 - x0) / 2), math.ceil((y1 - y0) / 2)
        v = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m) for j in range(m + 1) for i in range(n + 1)]
        f = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)]
    elif buco:                                           # il gioco apre il terreno sopra i fossati: senza buco l'anteprima li coprirebbe
        n = len(buco)
        v, _, f, _, _, _ = delaunay_2d_cdt([Vector(p) for p in v + buco], [(i, (i + 1) % 4) for i in range(4)] + [(4 + i, 4 + (i + 1) % n) for i in range(n)], [], 0, 1e-5)
        dentro = lambda x, y: sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(buco, buco[1:] + buco[:1])) % 2
        f = [t for t in f if not dentro(sum(v[i].x for i in t) / 3, sum(v[i].y for i in t) / 3)]
    z = [alto(x, y) if alto else -0.02 for x, y in v]
    if mare is not None:                                 # la terra finisce alla riva: di là scende sott'acqua, di qua venti metri di roccia
        riva = dalla_riva(v)
        z = [h if d > 0 else min(h, mare - 1.5 + 0.4 * max(d, -8)) for h, d in zip(z, riva)]
    me.from_pydata([(x, y, h) for (x, y), h in zip(v, z)], [], f)
    me.update()
    o = bpy.data.objects.new("anteprima_suolo", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("anteprima_suolo")
    m.use_nodes = True
    me.materials.append(m)
    _suolo(m, colore)
    if mare is not None:
        m = bpy.data.materials.new("anteprima_riva")
        m.use_nodes = True
        me.materials.append(m)
        _suolo(m, "suolo_roccia")
        for p in me.polygons:
            p.material_index = int(sum(riva[i] for i in p.vertices) / len(p.vertices) < 20)
    return o


def _suolo(m, colore):
    """colore (r, g, b) o texture del suolo del gioco, un quadrato ogni 6 metri."""
    b = m.node_tree.nodes["Principled BSDF"]
    if isinstance(colore, str):
        t, c, s = (m.node_tree.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeTexCoord", "ShaderNodeVectorMath"))
        t.image = bpy.data.images.load(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "Textures", colore + ".jpg"), check_existing=True)
        s.operation, s.inputs[1].default_value = "MULTIPLY", (1 / 6,) * 3
        m.node_tree.links.new(c.outputs["Object"], s.inputs[0])
        m.node_tree.links.new(s.outputs[0], t.inputs[0])
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 1.0
    else:
        b.inputs["Base Color"].default_value = (*colore, 1)


def misure(oggetti):
    pts = [o.matrix_world @ Vector(c) for o in oggetti if o.type == "MESH" for c in o.bound_box]
    if not pts:
        sys.exit('Nessuna mesh nella collezione "Modello".')
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def scatta(sc, cam, file, pos, verso, lente, ris):
    cam.location = pos
    cam.data.lens = lente
    cam.rotation_euler = (Vector(verso) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = ris
    sc.render.filepath = file
    bpy.ops.render.render(write_still=True)
    print("Salvata:", file)


def anteprime(cartella, viste):
    col = bpy.data.collections.get("Modello")
    if not col:
        sys.exit('Questo .blend non ha la collezione "Modello": costruisci prima il modello.')
    lo, hi = misure(col.all_objects)
    c = (lo + hi) / 2
    larg, prof, alt = hi.x - lo.x, hi.y - lo.y, hi.z
    lato = max(larg, alt)
    sc, cam = scena((0.55, 0.70, 0.90))
    suolo(c.x - 4 * lato - 40, c.x + 4 * lato + 40, c.y - 4 * lato - 40, c.y + 4 * lato + 40, (0.6, 0.57, 0.5))
    rif = bpy.data.collections.get("Riferimento")
    alto = alt > larg * 1.2
    ris = (900, 1200) if alto else (1280, 960)
    d = lato * 1.25 + 5         # distanza che fa entrare tutto con una lente da 32 mm
    tutte = {
        # nome: (posizione, punto guardato, lente, nasconde i vicini)
        "insieme": ((c.x - d * 0.45, lo.y - d * 0.9, max(1.7, alt * 0.35)), (c.x, c.y, alt * 0.5), 32, False),
        "fronte": ((c.x, lo.y - d, alt * 0.5), (c.x, c.y, alt * 0.5), 32, True),
        "dettaglio": ((c.x + min(2.5, larg * 0.2), lo.y - max(7.0, min(larg, alt) * 0.6), 1.7), (c.x, lo.y, min(alt * 0.45, 4.0)), 35, True),
        "retro": ((c.x + d * 0.5, hi.y + d * 0.9, alt * 0.75), (c.x, c.y, alt * 0.45), 32, True),
    }
    os.makedirs(cartella, exist_ok=True)
    for nome in viste or list(tutte):
        if nome not in tutte:
            sys.exit(f"Vista '{nome}' sconosciuta. Viste: {', '.join(tutte)}")
        pos, verso, lente, soli = tutte[nome]
        if rif:
            rif.hide_render = soli      # le sagome dei vicini coprono i primi piani
        scatta(sc, cam, os.path.join(cartella, nome + ".png"), pos, verso, lente, ris)
    print(f"MISURE larghezza {larg:.1f} m, profondità {prof:.1f} m, altezza {alt:.1f} m")


def arredi():
    """alberi, arredi (Resources/Salento/Props) e muretti a secco del luogo, posati come li posa il gioco: sul terreno."""
    base = os.path.join(REPO, "Assets", "Salento", "Resources", "Salento")
    with open(os.path.join(base, "world.json"), encoding="utf-8") as f:
        id_ = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
        luogo = next((p for p in json.load(f)["pois"] if p["id"] == id_), {})
    alto, mesh = pendio() or (lambda x, y: 0.0), {}

    def materiale(m):
        nome = "arredo_" + m["name"]
        if nome in bpy.data.materials:
            return bpy.data.materials[nome]
        mat = bpy.data.materials.new(nome)
        mat.use_nodes = True
        b = mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.95
        b.inputs["Base Color"].default_value = (*m["color"][:3], 1)
        file = os.path.join(base, "Textures", *m.get("tex", "").split("/")) + ".png"
        if m.get("tex") and os.path.isfile(file):
            n = mat.node_tree.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(file, check_existing=True)
            mat.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])
            if m.get("cutout"):
                s = mat.node_tree.nodes.new("ShaderNodeMath")
                s.operation = "GREATER_THAN"
                s.inputs[1].default_value = 0.4
                mat.node_tree.links.new(n.outputs["Alpha"], s.inputs[0])
                mat.node_tree.links.new(s.outputs[0], b.inputs["Alpha"])
        return mat

    def pezzo(nome):
        if nome not in mesh:
            with open(os.path.join(base, "Props", nome + ".json"), encoding="utf-8") as f:
                d = json.load(f)
            v, t, uv, chi = [], [], [], []
            for p in d["parts"]:
                o = len(v)
                v += [(p["v"][i], p["v"][i + 2], p["v"][i + 1]) for i in range(0, len(p["v"]), 3)]
                u = p.get("uv") or [0.0] * (len(p["v"]) // 3 * 2)                # pezzi a tinta unita: senza texture
                uv += [(u[i], u[i + 1]) for i in range(0, len(u), 2)]
                t += [(p["t"][i] + o, p["t"][i + 2] + o, p["t"][i + 1] + o) for i in range(0, len(p["t"]), 3)]
                chi += [p["m"]] * (len(p["t"]) // 3)
            me = bpy.data.meshes.new("arredo_" + nome)
            me.from_pydata(v, [], t)
            strato = me.uv_layers.new(name="UVMap").data
            for li in me.loops:
                strato[li.index].uv = uv[li.vertex_index]
            for m in d["materials"]:
                me.materials.append(materiale(m))
            me.polygons.foreach_set("material_index", chi)
            mesh[nome] = me
        return mesh[nome]
    for voce in filter(None, luogo.get("arredi", "").split(";")):
        nome, n = voce.split(":")
        n = [float(k) for k in n.split(",")]
        n += [1.0, 0.0, 0.0][len(n) - 2:]
        o = bpy.data.objects.new("arredo", pezzo(nome))
        o.location = (n[0], n[1], alto(n[0], n[1]) + n[4])
        o.rotation_euler = (0, 0, -math.radians(n[3]))
        o.scale = (n[2],) * 3
        bpy.context.scene.collection.objects.link(o)
    v, f = [], []
    for muro in filter(None, luogo.get("muretti", "").split("|")):            # sagoma semplice: le pietre le mette il gioco
        punti = [Vector([float(k) for k in p.split(",")]) for p in muro.split(";")]
        for p, q in zip(punti, punti[1:]):
            passi, lato = max(1, round((q - p).length / 2)), (q - p).orthogonal().normalized()
            for i in range(passi):
                o = len(v)
                for c in (p.lerp(q, i / passi), p.lerp(q, (i + 1) / passi)):
                    v += [(c.x + lato.x * s, c.y + lato.y * s, alto(c.x, c.y) + h) for s, h in ((-0.32, -0.3), (-0.22, 0.85), (0.22, 0.85), (0.32, -0.3))]
                f += [[o, o + 1, o + 5, o + 4], [o + 1, o + 2, o + 6, o + 5], [o + 2, o + 3, o + 7, o + 6], [o, o + 3, o + 2, o + 1], [o + 4, o + 5, o + 6, o + 7]]
    if v:
        me = bpy.data.meshes.new("arredo_muretti")
        me.from_pydata(v, [], f)
        me.materials.append(materiale({"name": "muretti", "color": (0.30, 0.25, 0.18), "tex": "muretto_secco"}))
        strato = me.uv_layers.new(name="UVMap").data
        for p in me.polygons:                            # un quadrato di pietre ogni metro e mezzo
            n = p.normal
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                strato[li].uv = ((c.y if abs(n.x) > abs(n.y) else c.x) / 1.5, (c.z if abs(n.z) < 0.7 else c.y) / 1.5)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("arredo_muretti", me))


def interno(sc, quota=None):
    """le lampade di un interno (campo `interno.luci` di world.json), e il cielo abbassato come fa il gioco quando la camera è dentro.
    quota = altezza della camera: le lampade degli altri piani, che da lì non si vedono, non si calcolano."""
    with open(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "world.json"), encoding="utf-8") as f:
        id_ = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
        luogo = next((p for p in json.load(f)["pois"] if p["id"] == id_), {})
    for voce in filter(None, luogo.get("interno", {}).get("luci", "").split(";")):
        x, y, z = (float(n) for n in voce.split(","))
        if quota is not None and abs(y - quota) > 2.6:
            continue
        l = bpy.data.lights.new("lampada", "POINT")
        l.energy, l.color, l.shadow_soft_size = 95, (1.0, 0.80, 0.56), 0.35
        o = bpy.data.objects.new("lampada", l)
        o.location = (x, z, y)
        sc.collection.objects.link(o)
    sys.path.insert(0, os.path.join(REPO, "Tools"))
    import foto_interni                                   # chi ci sta, con le pose del gioco (servono gli FBX veri: git lfs pull)
    with open(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "personaggi.json"), encoding="utf-8") as f:
        chi = {c["model"]: c for c in json.load(f)["personaggi"]}
    stanze = [[float(n) for n in v.split(",")] for v in luogo.get("interno", {}).get("stanza", "").split(";") if v]      # il pavimento è quello della prima che li contiene
    for voce in filter(None, luogo.get("interno", {}).get("persone", "").split(";")):
        modello, dove = voce.split(":")
        c, (x, z, giro, *posa) = chi[int(modello.split("/")[0])], dove.split(",")
        piano = next((q[4] for q in stanze if q[0] <= float(x) <= q[1] and q[2] <= float(z) <= q[3]), stanze[0][4] if stanze else 0.0)
        file = os.path.join(foto_interni.PERSONAGGI, os.path.basename(c["risorsa"]) + ".fbx")
        if os.path.getsize(file) > 1000:
            foto_interni.persona(os.path.basename(c["risorsa"]), "Sitting_Idle_Loop" if posa else "Idle_Loop", 0.6, float(x), float(z), -float(giro), scala=c.get("altezza", 1.0), z=piano,
                                 tex=os.path.basename(c.get("texture", "")))
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs[1].default_value *= 0.55


def scatto(arg):
    extra = {a.split("=")[0]: a.split("=")[-1] for a in arg if a in ("arredi", "interno") or a.startswith(("mare=", "suolo="))}
    arg = [a for a in arg if a.split("=")[0] not in extra]
    file, (camera, punto) = os.path.abspath(arg[0]), ([float(n) for n in a.split(",")] for a in arg[1:3])
    lente = float(arg[3]) if len(arg) > 3 and arg[3] != "bozza" else 50.0
    ris = tuple(int(n) for n in arg[4].split(",")) if len(arg) > 4 and "," in arg[4] else (900, 1200)
    sc, cam = scena((0.55, 0.70, 0.90))
    if "bozza" in arg:
        arg = [a for a in arg if a != "bozza"]
        sc.eevee.taa_render_samples = 12
    if len(arg) > 5:
        bpy.data.objects["anteprima_sole"].rotation_euler[2] = math.radians(float(arg[5]))
    suolo(-160, 160, -160, 160, extra.get("suolo", (0.6, 0.57, 0.5)), float(extra["mare"]) if "mare" in extra else None)        # i fianchi lunghi (Teatro Apollo, 63 m) uscivano dal bordo
    if "arredi" in extra:
        arredi()
    if "interno" in extra:
        interno(sc, camera[1])
    if "mare" in extra:
        bpy.ops.mesh.primitive_plane_add(size=1200, location=(0, 0, float(extra["mare"])))
        m = bpy.data.materials.new("anteprima_mare")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.06, 0.30, 0.38, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
        bpy.context.object.data.materials.append(m)
    rif = bpy.data.collections.get("Riferimento")
    if rif:
        rif.hide_render = True
    scatta(sc, cam, file, (camera[0], -camera[2], camera[1]), (punto[0], -punto[2], punto[1]), lente, ris)


def _pixel(file, lato=None):
    """immagine come matrice RGB, righe dall'alto; con `lato` la ridimensiona."""
    im = bpy.data.images.load(file)
    if lato and tuple(im.size) != tuple(lato):
        im.scale(*lato)
    w, h = im.size
    t = np.array(im.pixels[:], np.float32).reshape(h, w, -1)[::-1, :, :3]
    bpy.data.images.remove(im)
    return t


def dalle_foto(misure_json, cartella, out, scelte):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from fotocamera_foto import giro
    with open(misure_json, encoding="utf-8") as f:
        dati = json.load(f)
    mod = dati["modello"]
    S, (cx, cy), (ux, uy) = mod["scala"], mod["origine"], mod["asse"]
    col = bpy.data.collections.get("Modello")
    if not col:
        sys.exit('Questo .blend non ha la collezione "Modello": costruisci prima il modello.')
    sc, cam = scena((0.62, 0.70, 0.80), 0.7)
    sc.eevee.taa_render_samples = 16                     # basta per confrontare le forme, ed è quattro volte più svelto
    dentro = set(col.all_objects)
    for o in sc.objects:                                 # i vicini di riferimento coprirebbero la vista
        o.hide_render = o.type == "MESH" and o not in dentro
    terra = suolo(-150, 150, -150, 150, (0.6, 0.57, 0.5))
    piana = fossato()                                    # col fossato il terreno resta piano e bucato
    if not piana:
        terra.data.clear_geometry()
        terra.data.from_pydata([(0, 0, 0)] * 6, [], [[0, 1, 2, 3], [3, 2, 4, 5]])
    avanti = max((v[0] - cx) * uy - (v[1] - cy) * ux for o in dentro if o.type == "MESH" for v in (o.matrix_world @ Vector(c) for c in o.bound_box))
    bpy.data.objects["anteprima_sole"].rotation_euler = Vector((0.55 * ux - 1.0 * uy, 0.55 * uy + 1.0 * ux, -1.15)).to_track_quat("-Z", "Y").to_euler()
    file_out, strisce = os.path.abspath(out), []
    for nome, foto in dati["foto"].items():
        if scelte and nome not in scelte:
            continue
        if "camera" not in foto:
            sys.exit(f"foto '{nome}' senza camera: lancia prima Tools/fotocamera_foto.py {misure_json}")
        t, (w, h) = foto["camera"], foto["lato"]
        # assi della camera nelle misure (x, z, d) e poi nel modello: x lungo il muro, d verso chi guarda
        R = np.diag([1, -1, -1]) @ giro(*t[1:4])
        al_modello = np.array([[ux, 0, -uy], [uy, 0, ux], [0, -1, 0]], float)
        assi = al_modello @ R.T
        x, z, d = t[4] * S, t[5] * S + mod.get("terra", 0.0), t[6] * S
        cam.matrix_world = Matrix.Translation((cx + ux * x + uy * d, cy + uy * x - ux * d, z)) @ Matrix(assi.tolist()).to_4x4()
        # la piazza vera può essere in pendenza: piana sotto il modello, poi scende fino ai piedi di chi ha fatto la foto
        giu = 0.0 if piana else min(0.0, (cam.matrix_world.translation.z - 1.5) / max(5.0, d - avanti)) * 150
        for v, (a, b, q) in zip([] if piana else terra.data.vertices, ((-200, -150, 0), (200, -150, 0), (200, avanti, 0), (-200, avanti, 0), (200, avanti + 150, giu), (-200, avanti + 150, giu))):
            v.co = (cx + ux * a + uy * b, cy + uy * a - ux * b, q - 0.02)
        terra.data.update()
        cam.data.clip_start = foto.get("taglia", 0.1)    # metri da saltare: una camera stimata mezzo passo dentro un muro
        cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", 36
        cam.data.lens, cam.data.shift_y, cam.data.shift_x = t[0] * 36, t[7], -t[8] if len(t) > 8 else 0.0
        k = 900 / h
        sc.render.resolution_x, sc.render.resolution_y = lato = (round(w * k), 900)
        sc.render.filepath = file_out + f".{nome}.png"
        bpy.ops.render.render(write_still=True)
        vera, finta = _pixel(os.path.join(cartella, foto["file"]), lato), _pixel(sc.render.filepath)
        os.remove(sc.render.filepath)
        strisce.append(np.concatenate([vera, finta, vera * 0.5 + finta * 0.5], axis=1))
    larga = max(t.shape[1] for t in strisce)
    foglio = np.concatenate([np.pad(t, ((0, 10), (0, larga - t.shape[1]), (0, 0)), constant_values=0.1) for t in strisce])
    h, w = foglio.shape[:2]
    im = bpy.data.images.new("foglio", w, h)
    im.pixels[:] = np.concatenate([foglio[::-1], np.ones((h, w, 1), np.float32)], axis=2).ravel()
    im.filepath_raw, im.file_format = file_out, "PNG"
    im.save()
    print("Salvata:", out, "(foto | modello | sovrapposti)")


def confronto(out, ids):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, cam = scena((0.5, 0.5, 0.5), 1.0)
    x, alt_max = 0.0, 0.0
    for nome in ids:
        path = os.path.join(REPO, "Modelli", nome + ".blend")
        if not os.path.exists(path) or os.path.getsize(path) < 1024:
            sys.exit(f"{path}: manca o è un segnaposto Git LFS (git lfs pull --include=\"Modelli/{nome}.blend\")")
        with bpy.data.libraries.load(path) as (src, dst):
            dst.collections = [n for n in src.collections if n == "Modello"]
        if not dst.collections:
            sys.exit(f'{nome}.blend non ha la collezione "Modello"')
        obs = list(dst.collections[0].all_objects)
        for o in obs:
            sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        lo, hi = misure(obs)
        mesh = [o for o in obs if o.type == "MESH"]
        tris = sum(len(p.vertices) - 2 for o in mesh for p in o.data.polygons)
        tex = sorted({n.image.size[0] for o in mesh for m in o.data.materials if m and m.use_nodes
                      for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.size[0]})
        print(f"CONFRONTO {nome}: larghezza {hi.x - lo.x:.1f} m, altezza {hi.z:.1f} m, {tris} triangoli, texture {tex or 'nessuna'}")
        persi = 0
        for o in mesh:      # texture introvabili: via il nodo, così il pezzo esce del suo colore base e non rosa
            for m in o.data.materials:
                if m and m.use_nodes:
                    for n in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and (not n.image or not n.image.size[0])]:
                        m.node_tree.nodes.remove(n)
                        persi += 1
        if persi:
            print(f"  {nome}: {persi} texture non trovate, mostrato senza (i colori NON sono quelli veri)")
        for o in obs:
            if not o.parent:
                o.location.x += x - lo.x
                o.location.y -= lo.y
        x += (hi.x - lo.x) + 6
        alt_max = max(alt_max, hi.z)
    x -= 6
    suolo(-80, x + 80, -150, 150, (0.45, 0.45, 0.45))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = x + 8
    larg_px = 1800
    alt_px = max(500, int(larg_px * (alt_max * 1.25 + 6) / (x + 8)))
    cam.location = (x / 2, -120, alt_max * 0.5 + 30)
    scatta(sc, cam, out, tuple(cam.location), (x / 2, 0, alt_max * 0.5), 50, (larg_px, alt_px))


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not arg:
        sys.exit(__doc__)
    if arg[0] == "--confronto":
        if len(arg) < 4:
            sys.exit("Servono l'immagine di uscita e almeno due id di modelli.")
        confronto(arg[1], arg[2:])
    elif arg[0] == "--scatto":
        if len(arg) < 4:
            sys.exit("Servono l'immagine di uscita, il punto della camera e il punto guardato.")
        scatto(arg[1:])
    elif arg[0] == "--foto":
        if len(arg) < 4:
            sys.exit("Servono misure.json, la cartella delle foto e l'immagine di uscita.")
        dalle_foto(arg[1], arg[2], arg[3], arg[4:])
    else:
        anteprime(arg[0], arg[1:])


if __name__ == "__main__":
    main()
