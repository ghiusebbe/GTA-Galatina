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


def suolo(x0, x1, y0, y1, colore):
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
    me.from_pydata([(x, y, alto(x, y) if alto else -0.02) for x, y in v], [], f)
    me.update()
    o = bpy.data.objects.new("anteprima_suolo", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("anteprima_suolo")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colore, 1)
    me.materials.append(m)
    return o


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


def scatto(arg):
    file, (camera, punto) = os.path.abspath(arg[0]), ([float(n) for n in a.split(",")] for a in arg[1:3])
    lente = float(arg[3]) if len(arg) > 3 and arg[3] != "bozza" else 50.0
    ris = tuple(int(n) for n in arg[4].split(",")) if len(arg) > 4 and "," in arg[4] else (900, 1200)
    sc, cam = scena((0.55, 0.70, 0.90))
    if "bozza" in arg:
        arg = [a for a in arg if a != "bozza"]
        sc.eevee.taa_render_samples = 12
    if len(arg) > 5:
        bpy.data.objects["anteprima_sole"].rotation_euler[2] = math.radians(float(arg[5]))
    suolo(-160, 160, -160, 160, (0.6, 0.57, 0.5))        # i fianchi lunghi (Teatro Apollo, 63 m) uscivano dal bordo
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
