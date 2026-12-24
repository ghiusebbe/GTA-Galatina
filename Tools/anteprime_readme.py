"""
Immagini del README, fatte coi modelli e i disegni di adesso (gli stessi file che usa il gioco), in Docs/Salento/anteprime/.

  python3 Tools/anteprime_readme.py grafiche
      copertina.jpg (la schermata d'avvio: dipinto, velatura e logo) e loghi_paesi.jpg. Serve pillow, non Blender.

  blender -b --python Tools/anteprime_readme.py -- veicoli <uscita.jpg> <id>[:colore] [<id>[:colore]...]
      I veicoli in due file sfalsate, di tre quarti, sull'asfalto. Colore = vernice in esadecimale (senza: com'è nel file).
  blender -b --python Tools/anteprime_readme.py -- luogo <uscita.jpg> <id> [giro metri lente] [veicolo:destra:avanti:gradi[:colore] ...]
      Un monumento visto dalla piazza, con qualche veicolo davanti. giro = gradi attorno alla facciata (0 = di fronte),
      metri = distanza dalla facciata, lente = millimetri (meno = più largo). La camera resta dritta: i muri non pendono.
      I veicoli si mettono rispetto alla camera: metri a destra (meno = a sinistra) e metri in avanti.

Non sono foto dal gioco: luce e cielo sono di Blender. Se rifai un modello che si vede nel README, rilancia il comando
scritto in Docs/Salento/anteprime/LEGGIMI.md. In cloud prima servono i file veri:  git lfs pull --include="<file>.fbx"
"""
import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:         # "grafiche" si fa con python3 e basta
    bpy = None

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VEICOLI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
LUOGHI = os.path.join(ROOT, "Assets", "Salento", "Modelli")
RISORSE = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento")
SUOLI = os.path.join(RISORSE, "Textures")
USCITA = os.path.join(ROOT, "Docs", "Salento", "anteprime")


def importa(percorso):
    """Un FBX sotto un perno; restano solo i pezzi che si vedono da vicino."""
    if os.path.getsize(percorso) < 1000:
        sys.exit(f"{percorso} è un segnaposto Git LFS: scaricalo con git lfs pull")
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=percorso)
    nuovi = [o for o in bpy.data.objects if o not in prima]
    perno = bpy.data.objects.new("perno", None)
    bpy.context.scene.collection.objects.link(perno)
    for o in nuovi:
        if o.parent is None:
            o.parent = perno
        n = o.name.lower()
        if any(s in n for s in ("_lod1", "_lod2", "collider", "_col.")):
            o.hide_render = True
    return perno, [o for o in nuovi if o.type == "MESH" and not o.hide_render]


def colori_dal_gioco(gia_fatti):
    """Nell'FBX i colori piatti sono scritti in sRGB, come li legge Unity: qui si riportano in lineare."""
    for m in bpy.data.materials:
        if m.name in gia_fatti or not m.use_nodes:
            continue
        gia_fatti.add(m.name)
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
                c = n.inputs["Base Color"].default_value
                n.inputs["Base Color"].default_value = (*(x ** 2.2 for x in c[:3]), 1)


def ingombro(pezzi):
    bpy.context.view_layer.update()
    p = [o.matrix_world @ Vector(c) for o in pezzi for c in o.bound_box]
    return [min(v[i] for v in p) for i in range(3)], [max(v[i] for v in p) for i in range(3)]


def materiale(nome, colore, ruvido=0.9, texture=None, passo=4.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colore, 1)
    b.inputs["Roughness"].default_value = ruvido
    b.inputs["Specular IOR Level"].default_value = 0.2
    if texture and os.path.exists(texture):
        im, co, mp = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
        im.image = bpy.data.images.load(texture)
        mp.inputs["Scale"].default_value = (1 / passo,) * 3
        t.links.new(co.outputs["Object"], mp.inputs[0])
        t.links.new(mp.outputs[0], im.inputs[0])
        t.links.new(im.outputs[0], b.inputs["Base Color"])
    return m


def scena(largo, alto, texture_suolo, passo):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version < (5, 0, 0) else "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = largo, alto
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    # cielo sfumato: caldo e chiaro all'orizzonte, azzurro in alto
    w = bpy.data.worlds.new("cielo")
    sc.world = w
    w.use_nodes = True
    t = w.node_tree
    co, sep, ramp = (t.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.80, 0.74, 0.62, 1)
    e[1].position, e[1].color = 0.55, (0.10, 0.27, 0.60, 1)
    m = e.new(0.12)
    m.color = (0.45, 0.62, 0.80, 1)
    t.links.new(co.outputs["Generated"], sep.inputs[0])
    t.links.new(sep.outputs["Z"], ramp.inputs[0])
    t.links.new(ramp.outputs[0], t.nodes["Background"].inputs[0])
    t.nodes["Background"].inputs[1].default_value = 0.85
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy, sole.data.color, sole.data.angle = 3.6, (1.0, 0.90, 0.74), math.radians(0.6)
    sole.rotation_euler = (math.radians(52), 0, math.radians(38))
    sc.collection.objects.link(sole)
    bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -0.03))
    bpy.context.object.data.materials.append(materiale("suolo", (0.30, 0.29, 0.28), texture=texture_suolo, passo=passo))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_end = 3000
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def guarda(cam, da, a, lente):
    cam.location = da
    cam.rotation_euler = (Vector(a) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente


def metti_veicolo(voce, x, y, gradi, fatti, vernice=""):
    perno, pezzi = importa(os.path.join(VEICOLI, voce + ".fbx"))
    colori_dal_gioco(fatti)
    if vernice:             # in gioco la vernice bianca del file viene moltiplicata per il colore scelto
        rgb = [(int(vernice[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
        for m in {m for o in pezzi for m in o.data.materials if m and m.name.lower().startswith("vernice")}:
            t = m.node_tree
            base = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
            if base.is_linked:
                mix = t.nodes.new("ShaderNodeMix")
                mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
                mix.inputs["Factor"].default_value = 1
                a, b, esce = (next(s for s in l if s.type == "RGBA" and s.name == n)
                              for l, n in ((mix.inputs, "A"), (mix.inputs, "B"), (mix.outputs, "Result")))
                t.links.new(base.links[0].from_socket, a)
                b.default_value = (*rgb, 1)
                t.links.new(esce, base)
            else:
                base.default_value = (*(c * v for c, v in zip(base.default_value, rgb)), 1)
    perno.rotation_euler = (0, 0, math.radians(gradi))
    perno.location = (x, y, 0)
    a, b = ingombro(pezzi)
    perno.location.z -= a[2]
    print(f"[readme] {voce}: {b[0] - a[0]:.2f} x {b[1] - a[1]:.2f} x {b[2] - a[2]:.2f}")


def render(sc, uscita):
    os.makedirs(os.path.dirname(os.path.abspath(uscita)), exist_ok=True)
    sc.render.filepath = os.path.abspath(uscita)
    bpy.ops.render.render(write_still=True)
    print("[readme] scritto", uscita)


def veicoli(uscita, voci):
    fatti = set()
    dietro = (len(voci) + 1) // 2
    for k, v in enumerate(voci):
        mid, _, vernice = v.partition(":")
        fila = 0 if k >= dietro else 1
        i, n = (k - dietro, len(voci) - dietro) if fila == 0 else (k, dietro)
        metti_veicolo(mid, (i - (n - 1) / 2) * 3.2 - (0 if fila else 1.5), fila * 4.6, -32, fatti, vernice)
    sc, cam = scena(1600, 600, os.path.join(SUOLI, "asfalto.png"), 6)
    guarda(cam, (-1.0, -17.5, 5.4), (-1.0, 1.6, 0.7), 47)
    render(sc, uscita)


def luogo(uscita, mid, resto):
    fatti = set()
    numeri = [float(x) for x in resto if ":" not in x]
    giro, metri, lente = numeri + [25, 45, 28][len(numeri):]
    _, pezzi = importa(os.path.join(LUOGHI, mid + ".fbx"))
    colori_dal_gioco(fatti)
    a, b = ingombro(pezzi)
    print(f"[readme] {mid}: da {[round(v, 1) for v in a]} a {[round(v, 1) for v in b]}")
    r, cx = math.radians(giro), (a[0] + b[0]) / 2
    occhio = Vector((cx + math.sin(r) * metri, a[1] - math.cos(r) * metri, 1.7))
    avanti, destra = Vector((-math.sin(r), math.cos(r), 0)), Vector((math.cos(r), math.sin(r), 0))
    for v in (x for x in resto if ":" in x):
        veicolo, dx, dy, gradi, *vernice = v.split(":")
        p = occhio + destra * float(dx) + avanti * float(dy)
        metti_veicolo(veicolo, p.x, p.y, float(gradi) + giro, fatti, *vernice)
    sc, cam = scena(1200, 800, os.path.join(SUOLI, "basolato.png"), 3)
    guarda(cam, occhio, (cx, a[1], occhio.z), lente)
    cam.data.shift_y = 0.2          # l'orizzonte in basso, senza alzare la camera
    render(sc, uscita)


def grafiche():
    import glob
    import numpy as np
    from PIL import Image
    os.makedirs(USCITA, exist_ok=True)

    # copertina: stesse misure e stessa velatura di MissionHUD.LogoIniziale
    fondo = np.asarray(Image.open(os.path.join(RISORSE, "Hud", "caricamento_1.jpg")).convert("RGB"), float) / 255
    H, W = fondo.shape[:2]
    y, x = np.mgrid[0:H, 0:W]
    d = np.clip(np.hypot((x + 0.5) / W - 0.5, (y + 0.5) / H - 0.5) * 1.6, 0, 1)
    velo = (0.3 + 0.55 * d * d)[..., None]
    im = Image.fromarray(((fondo * (1 - velo) + np.array([0.05, 0.03, 0.02]) * velo) * 255).astype("uint8"))
    logo = Image.open(os.path.join(RISORSE, "Hud", "logo_salento_stories.png")).convert("RGBA")
    w = int(min(W * 0.5, H * 0.95, 900))
    logo = logo.resize((w, w * logo.height // logo.width), Image.LANCZOS)
    im.paste(logo, ((W - logo.width) // 2, (H - logo.height) // 2), logo)
    im.save(os.path.join(USCITA, "copertina.jpg"), quality=88)

    # i loghi che compaiono quando si entra in un paese
    loghi = sorted(glob.glob(os.path.join(RISORSE, "Loghi", "*.png")))
    col, cw, ch = 5, 256, 112
    righe = -(-len(loghi) // col)
    tav = Image.new("RGB", (col * cw, righe * ch + 24), (48, 28, 18))
    inizi = [r * len(loghi) // righe for r in range(righe + 1)]      # file quasi uguali e centrate, senza un logo solo in fondo
    for r in range(righe):
        fila = loghi[inizi[r]:inizi[r + 1]]
        for k, f in enumerate(fila):
            g = Image.open(f).convert("RGBA")
            g = g.crop(g.getbbox())
            g.thumbnail((cw - 36, ch - 26), Image.LANCZOS)
            tav.paste(g, (round((k + (col - len(fila)) / 2) * cw) + (cw - g.width) // 2, 12 + r * ch + (ch - g.height) // 2), g)
    tav.save(os.path.join(USCITA, "loghi_paesi.jpg"), quality=90)
    print(f"[readme] copertina.jpg e loghi_paesi.jpg ({len(loghi)} loghi) in Docs/Salento/anteprime")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:] if bpy is None else []
    if args == ["grafiche"]:
        grafiche()
        sys.exit()
    if bpy is None or len(args) < 3 or args[0] not in ("veicoli", "luogo"):
        sys.exit(__doc__)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if args[0] == "veicoli":
        veicoli(args[1], args[2:])
    else:
        luogo(args[1], args[2], args[3:])
