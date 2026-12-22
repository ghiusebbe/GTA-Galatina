"""Guardare un veicolo dell'officina (.blend salvato dalla ricetta con `-- <cartella>`): render di controllo.
Vedi la skill salento-veicolo-da-disegni, punto 5. Le inquadrature si adattano all'ingombro del mezzo.

Uso: blender -b <mezzo.blend> --python Tools/officina_viste.py -- <comando> ...

  eevee <prefisso> [viste] [r,g,b]
        render EEVEE con sole e pavimento, uno per vista: <prefisso>_<vista>.png. Viste (separate da virgole):
        av, di (tre quarti davanti e dietro), fianco, alto, muso, coda, ruota, vetro (l'abitacolo dal parabrezza),
        sotto (da sotto, senza pavimento: quello che si vede quando l'auto si ribalta).
        Senza elenco: av,di. Il colore è quello della vernice (di serie un rosso: il bianco su fondo chiaro non
        si legge).
  orto  <uscita.png> <vista> [cu cv larghezza_m] [pixel]
        vista dritta (ortografica) in Workbench coi colori dei materiali, senza riflessi: fianco, fronte, dietro,
        sopra. Senza cu cv larghezza inquadra tutto il mezzo; con, ingrandisce una zona (centro in metri).
        Separa un difetto della geometria da un riflesso di EEVEE.
  pezzi <uscita.png> [vista]
        un colore per oggetto (vetri nascosti) dalla vista scelta (di serie: vetro), e l'elenco colore -> pezzo:
        dice di chi è una macchia che non si capisce.
  foto  <misure_camere.json> <foto> <uscita.png> [pixel di larghezza]
        il mezzo visto dalla stessa macchina fotografica di una foto vera (Tools/foto_veicolo.py camere), senza sfondo: poi
        `foto_veicolo.py sovrapponi` lo mette sopra la foto.
  conta
        triangoli pezzo per pezzo e in tutto, da mettere accanto alla tabella della serie.
"""
import colorsys
import json
import math
import sys

import bpy
from mathutils import Matrix, Vector

VISTE = {"av": (1.45, -1.75, 0.60), "di": (-1.40, 1.80, 0.65), "fianco": (2.4, 0.0, 0.25), "alto": (1.1, -1.0, 1.85),
         "ruota": None, "muso": None, "coda": None, "vetro": None, "sotto": None}


def ingombro():
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p))
            hi = Vector(map(max, hi, p))
    return lo, hi


def camera():
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam_controllo", bpy.data.cameras.new("cam_controllo"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def punta(cam, pos, mira):
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(mira) - cam.location).to_track_quat("-Z", "Y").to_euler()


def inquadratura(nome, lo, hi):
    """Posizione e mira della camera: quelle lontane in lunghezze del mezzo, i primi piani in metri dal pezzo."""
    L, H, W = hi.y - lo.y, hi.z, (hi.x - lo.x) / 2
    cy = (lo.y + hi.y) / 2
    if VISTE.get(nome):
        k = VISTE[nome]
        return (k[0] * L, cy + k[1] * L, k[2] * L), (0, cy, H * 0.45)
    if nome == "muso":
        return (1.6, lo.y - 2.6, 1.1), (0.0, lo.y + 0.25, H * 0.42)
    if nome == "coda":
        return (-1.4, hi.y + 2.8, 1.2), (0.0, hi.y - 0.25, H * 0.50)
    if nome == "ruota":
        return (W + 1.9, lo.y - 1.2, 0.9), (W, lo.y + 0.45, 0.42)
    if nome == "vetro":
        return (1.3, lo.y + L * 0.02 - 1.0, H + 0.35), (0.45, lo.y + L * 0.22, H * 0.70)
    if nome == "sotto":
        return (L * 0.55, cy - L * 0.75, -L * 0.75), (0, cy, 0.2)
    raise SystemExit(f"vista sconosciuta: {nome} (ci sono {', '.join(VISTE)})")


def eevee(pref, viste="av,di", colore="0.75,0.08,0.06"):
    sc = bpy.context.scene
    col = tuple(float(c) for c in colore.split(","))
    for m in bpy.data.materials:
        if m.name.endswith("_Bodymat") and m.use_nodes:
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*col, 1)
            b.inputs["Roughness"].default_value = 0.35
    motori = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in motori else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1000, 640
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    w = bpy.data.worlds.new("mondo_controllo")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.88, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sc.collection.objects.link(sole)
    sole.data.energy = 3.5
    sole.rotation_euler = (math.radians(50), 0, math.radians(35))
    lo, hi = ingombro()
    bpy.ops.mesh.primitive_plane_add(size=40)
    terra = bpy.context.object
    mt = bpy.data.materials.new("terra_controllo")
    mt.use_nodes = True
    mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.40, 0.37, 1)
    terra.data.materials.append(mt)
    cam = camera()
    cam.data.lens = 50
    for nome in viste.split(","):
        punta(cam, *inquadratura(nome, lo, hi))
        terra.hide_render = nome == "sotto"
        sole.rotation_euler = (math.radians(140 if nome == "sotto" else 50), 0, math.radians(35))
        sc.render.filepath = f"{pref}_{nome}.png"
        bpy.ops.render.render(write_still=True)


def tinte_materiali():
    for m in bpy.data.materials:
        n = m.name
        if n.endswith("_Bodymat"):
            m.diffuse_color = (0.8, 0.35, 0.3, 1)
        elif "GenMask" in n:
            m.diffuse_color = (0.02, 0.02, 0.02, 1)
        elif "Transperent" in n:
            m.diffuse_color = (0.3, 0.5, 0.7, 1)
        elif "Chrome" in n:
            m.diffuse_color = (0.85, 0.85, 0.9, 1)
        elif "Interior" in n or "BOTTOM" in n:
            m.diffuse_color = (0.15, 0.15, 0.15, 1)


def orto(out, vista, cu=None, cv=None, larg=None, px=1400):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "MATERIAL", False
    tinte_materiali()
    lo, hi = ingombro()
    centro = {"fianco": ((lo.y + hi.y) / 2, hi.z / 2, hi.y - lo.y), "sopra": (0.0, (lo.y + hi.y) / 2, hi.y - lo.y),
              "fronte": (0.0, hi.z / 2, hi.x - lo.x), "dietro": (0.0, hi.z / 2, hi.x - lo.x)}
    if vista not in centro:
        raise SystemExit("vista: fianco, fronte, dietro o sopra")
    if cu is None:
        cu, cv, larg = centro[vista][0], centro[vista][1], centro[vista][2] * 1.12
        if vista == "sopra":
            cu, cv = cv, cu                      # da sopra l'immagine è larga lungo Y: si gira la camera
    cu, cv, larg, px = float(cu), float(cv), float(larg), int(px)
    cam = camera()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = larg
    r = math.radians
    if vista == "fianco":                        # da sinistra (+X): muso a sinistra nell'immagine
        cam.location, cam.rotation_euler = (20, cu, cv), (r(90), 0, r(90))
    elif vista == "fronte":
        cam.location, cam.rotation_euler = (cu, -20, cv), (r(90), 0, 0)
    elif vista == "dietro":
        cam.location, cam.rotation_euler = (cu, 20, cv), (r(90), 0, r(180))
    else:                                        # da sopra: muso a sinistra, come il fianco
        cam.location, cam.rotation_euler = (cv, cu, 20), (0, 0, r(90))
    sc.render.resolution_x, sc.render.resolution_y = px, int(px * 0.6)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def pezzi(out, vista="vetro"):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type = "FLAT", "OBJECT"
    sc.view_settings.view_transform = "Standard"        # i colori dell'immagine sono quelli dell'elenco
    ms = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name)
    for o in ms:
        if o.name.startswith(("Glass", "Windshield")):
            o.hide_render = True
    lo, hi = ingombro()
    for i, o in enumerate(ms):
        c = colorsys.hsv_to_rgb(i / len(ms), 0.9 if i % 2 else 0.55, 0.95)
        o.color = (*c, 1)
        print("PEZZO", o.name, "rgb", [int(255 * v) for v in c])
    cam = camera()
    cam.data.lens = 50
    punta(cam, *inquadratura(vista, lo, hi))
    sc.render.resolution_x, sc.render.resolution_y = 1000, 640
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def foto(camere, nome, out, px=1600):
    with open(camere, encoding="utf-8") as f:
        d = json.load(f)
    c = d.get("foto", d)[nome]
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "MATERIAL", True
    tinte_materiali()
    larg, alt = c["dim"]
    cam = camera()
    cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", 36.0
    cam.data.lens = 36.0 * c["f"] / larg
    destra, giu, avanti = (Vector(r) for r in c["R"])
    m = Matrix((destra, -giu, -avanti)).transposed().to_4x4()
    m.translation = Vector(c["c"])
    cam.matrix_world = m
    sc.render.resolution_x, sc.render.resolution_y = int(px), round(int(px) * alt / larg)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def conta():
    tot = 0
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != "MESH":
            continue
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        tot += n
        print(f"TRIANGOLI {o.name:24s} {n:6d}")
    print(f"TRIANGOLI {'totale':24s} {tot:6d}")


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    comandi = {"eevee": eevee, "orto": orto, "pezzi": pezzi, "foto": foto, "conta": conta}
    if not a or a[0] not in comandi:
        raise SystemExit(__doc__)
    comandi[a[0]](*a[1:])
