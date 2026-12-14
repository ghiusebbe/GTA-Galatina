"""
Interno dell'officina (oggetto unico "officina_interno", JSON leggero + texture): ci si entra con l'auto dalla
serranda, come nei garage di GTA. Stanzone 11 x 13 m alto 4,4: pavimento in cemento con le strisce del ponte,
zoccolatura a smalto, ponte sollevatore a due colonne al centro, banco da lavoro, e arredi veri di Poly Haven (CC0):
pneumatici, cerchi, cassettiera e carrello degli attrezzi, scaffali, fusti, tanica, compressore, estintore, neon.
L'auto sta nell'origine col muso verso +Y; la serranda è sulla parete a -Y.

Prima scarica i modelli glTF 1k in Tools/ref_models/polyhaven/<id>/ (model.gltf + textures/).
    blender -b --python Tools/modelli/officina.py
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (CARTELLA_ANTEPRIME, RADICE, _collega, box, cilindro, esporta_prop, materiale, nuova_scena, srgb,  # noqa: E402
                     uv_cubo)




def immagine_base(mat):
    """La texture del colore base (Principled BSDF -> Base Color)."""
    if not mat or not mat.use_nodes:
        return None
    for nodo in mat.node_tree.nodes:
        if nodo.type == "BSDF_PRINCIPLED":
            for link in nodo.inputs["Base Color"].links:
                if link.from_node.type == "TEX_IMAGE":
                    return link.from_node.image
    return None


SORGENTI = os.path.join(RADICE, "Tools", "ref_models", "polyhaven")
CARTELLA_TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")
LARGA, LUNGA, ALTA = 11.0, 13.0, 4.4
_modelli = {}


def arredo(pid, tris, lato, pos, rot=0.0, scala=1.0, filtro=None, larghezza=None, a_muro=False, sdraiato=False):
    """Una copia di un modello Poly Haven: alleggerita, con la texture ridotta, appoggiata in pos (centro della base).
    larghezza: riscalato perché sia largo tot metri; a_muro: il retro (y minimo) va in pos; sdraiato: coricato sul fianco."""
    if pid not in _modelli:
        prima = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(SORGENTI, pid, "model.gltf"))
        nuovi = [o for o in bpy.context.scene.objects if o not in prima]
        for o in list(nuovi):
            if o.type != "MESH" or (filtro and not filtro(o)):
                nuovi.remove(o)
                bpy.data.objects.remove(o, do_unlink=True)
        bpy.ops.object.select_all(action="DESELECT")
        for o in nuovi:
            o.select_set(True)
        bpy.context.view_layer.objects.active = nuovi[0]
        if len(nuovi) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if ob.data.shape_keys:
            ob.shape_key_clear()   # con le chiavi di forma il Decimate non si applica
        totale = len(ob.data.polygons)
        if totale > tris:
            mod = ob.modifiers.new("dec", "DECIMATE")
            mod.ratio = max(0.01, tris / totale)
            bpy.ops.object.modifier_apply(modifier="dec")
        os.makedirs(CARTELLA_TEX, exist_ok=True)
        for i, mat in enumerate(ob.data.materials):
            low = mat.name.lower()
            if "glass" in low or "bulb" in low or "light" in low or "emis" in low:
                mat.name = "lanterna_off_" + pid
                continue
            img = immagine_base(mat)
            nome_tex = f"off_{pid}_{i}"
            mat.name = nome_tex
            if img:
                img = img.copy()
                img.scale(lato, lato)
                img.filepath_raw = os.path.join(CARTELLA_TEX, nome_tex + ".png")
                img.file_format = "PNG"
                img.save()
                mat["tex"] = "props/" + nome_tex
        ob.hide_render = True
        ob.name = "sorgente_" + pid
        _modelli[pid] = ob
    src = _modelli[pid]
    ob = bpy.data.objects.new(pid, src.data.copy())
    _collega(ob)
    me = ob.data
    if sdraiato:
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    pts = [v.co for v in me.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    k = scala * (larghezza / (mx.x - mn.x) if larghezza else 1.0)
    me.transform(Matrix.Translation((-(mn.x + mx.x) / 2, -mn.y if a_muro else -(mn.y + mx.y) / 2, -mn.z)))
    me.transform(Matrix.Translation(pos) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(k, 4))
    return ob, (mx - mn) * k


def costruisci():
    nuova_scena()
    cemento = materiale("off_cemento", srgb(134, 131, 124))
    smalto = materiale("off_zoccolo", srgb(88, 104, 98))
    muro = materiale("off_muro", srgb(226, 220, 204))
    muro["tex"] = "intonaco_bianco"
    soffitto = materiale("off_soffitto", srgb(206, 202, 190))
    giallo = materiale("off_giallo", srgb(232, 186, 36))
    nero = materiale("off_nero", srgb(30, 30, 32))
    blu = materiale("off_ponte", srgb(34, 78, 150))
    acciaio = materiale("off_acciaio", srgb(120, 124, 130))
    legno = materiale("off_banco", srgb(140, 104, 66))
    macchia = materiale("off_olio", srgb(84, 80, 74))
    rosso = materiale("off_rosso", srgb(176, 44, 36))
    X, Y = LARGA / 2, LUNGA / 2

    # scatola: pavimento, quattro pareti (spesse: da dentro si vede la faccia interna), soffitto con due travi
    box("pavimento", (0, 0, -0.3), (LARGA + 0.6, LUNGA + 0.6, 0.3), cemento)
    for nome, c, d in (("parete_sx", (-X - 0.15, 0, 0), (0.3, LUNGA + 0.6, ALTA)), ("parete_dx", (X + 0.15, 0, 0), (0.3, LUNGA + 0.6, ALTA)),
                       ("parete_fondo", (0, Y + 0.15, 0), (LARGA, 0.3, ALTA)), ("parete_ingresso", (0, -Y - 0.15, 0), (LARGA, 0.3, ALTA))):
        uv_cubo(box(nome, c, d, muro), 3.0)
    box("soffitto", (0, 0, ALTA), (LARGA + 0.6, LUNGA + 0.6, 0.3), soffitto)
    for y in (-2.2, 2.2):
        box("trave", (0, y, ALTA - 0.35), (LARGA, 0.3, 0.35), soffitto)
    # zoccolatura a smalto alta 1,3 m con il filo scuro sopra, come nelle officine di paese
    for nome, c, d in (("z_sx", (-X + 0.01, 0, 0), (0.02, LUNGA, 1.3)), ("z_dx", (X - 0.01, 0, 0), (0.02, LUNGA, 1.3)),
                       ("z_fondo", (0, Y - 0.01, 0), (LARGA, 0.02, 1.3)), ("z_ingresso", (0, -Y + 0.01, 0), (LARGA, 0.02, 1.3))):
        box(nome, c, d, smalto)
        box(nome + "_filo", (c[0] * 0.999, c[1] * 0.999, 1.3), (d[0] + 0.004 if d[0] < 1 else d[0], d[1] + 0.004 if d[1] < 1 else d[1], 0.05), nero)

    # serranda vista da dentro, sulla parete d'ingresso, con il cassonetto sopra
    arredo("rollershutter_door", 400, 256, (0, -Y + 0.02, 0), larghezza=3.8, a_muro=True, filtro=lambda o: not o.name.endswith("graffiti"))
    box("cassonetto", (0, -Y + 0.2, 3.25), (4.2, 0.4, 0.4), acciaio)

    # posto dell'auto: strisce gialle e nere, macchie d'olio, griglia di scolo
    for x in (-1.9, 1.9):
        box("striscia", (x, 0, 0.002), (0.12, 6.2, 0.006), giallo)
    for y in (-3.1, 3.1):
        box("striscia", (0, y, 0.002), (3.92, 0.12, 0.006), giallo)
    for (x, y, r) in ((0.3, 0.9, 0.55), (-0.5, -1.2, 0.4), (2.9, 3.4, 0.6), (-3.4, -2.0, 0.45)):
        cilindro("olio", (x, y, 0.001), r, 0.004, macchia, lati=10)
    box("griglia", (0, 4.6, 0.001), (2.4, 0.3, 0.008), nero)

    # ponte sollevatore a due colonne: colonne blu, piastre, bracci gialli a terra, traversa in alto
    for sx in (-1, 1):
        x = sx * 1.72
        box("colonna", (x, 0, 0), (0.28, 0.4, 3.0), blu)
        box("piastra", (x, 0, 0), (0.6, 0.7, 0.03), acciaio)
        box("carrello", (x - sx * 0.2, 0, 0.12), (0.14, 0.3, 0.3), nero)
        for a in (-0.55, 0.55):
            box("braccio", (x - sx * 0.62, a * 1.05, 0.1), (1.05, 0.1, 0.07), giallo, rot_z=-sx * a)
            cilindro("tampone", (x - sx * 1.1, a * 1.7, 0.1), 0.09, 0.1, nero, lati=8)
    box("traversa", (0, 0, 3.0), (3.72, 0.2, 0.14), blu)
    box("quadro", (-1.72 - 0.2, 0, 1.3), (0.14, 0.22, 0.34), acciaio)

    # banco da lavoro lungo la parete sinistra, con cassettiera, morsa di fortuna e pannello degli attrezzi
    bx = -X + 0.5
    box("piano_banco", (bx, 1.5, 0.86), (0.8, 3.0, 0.07), legno)
    for y in (0.15, 1.5, 2.85):
        box("gamba", (bx, y, 0), (0.7, 0.07, 0.86), acciaio)
    box("ripiano_banco", (bx, 1.5, 0.25), (0.7, 2.8, 0.04), acciaio)
    box("pannello", (-X + 0.03, 1.5, 1.25), (0.04, 2.8, 1.1), legno)
    for i, (y, h) in enumerate(((0.5, 0.45), (0.75, 0.3), (1.0, 0.5), (1.3, 0.25), (1.6, 0.4), (2.0, 0.35), (2.3, 0.5), (2.6, 0.28))):
        box("attrezzo", (-X + 0.07, y, 1.95 - h), (0.02, 0.05 + 0.03 * (i % 3), h), acciaio if i % 2 else rosso)
    arredo("metal_tool_chest", 450, 256, (bx, 2.3, 0.93), rot=math.pi / 2)
    arredo("metal_jerrycan", 220, 128, (bx, 0.5, 0.29), rot=0.4)
    arredo("tool_cart", 650, 256, (-3.0, -1.4, 0), rot=0.5)
    arredo("old_military_compressor", 700, 256, (-X + 0.9, 5.4, 0), rot=math.pi / 2)

    # scaffali sulla parete di fondo, fusti nell'angolo
    for x in (-2.6, 1.0):
        arredo("steel_frame_shelves_01", 500, 256, (x, Y - 0.05, 0), rot=math.pi, larghezza=2.6, a_muro=True)
    for (x, y, r) in ((X - 0.6, Y - 0.6, 0.0), (X - 1.35, Y - 0.55, 1.2), (X - 0.65, Y - 1.4, 2.1)):
        arredo("barrel_03", 260, 128, (x, y, 0), rot=r)

    # gomme: due pile, una appoggiata al muro, e qualche cerchio
    for (x, y, n) in ((X - 0.55, 1.2, 5), (X - 0.55, 1.95, 3)):
        for i in range(n):
            arredo("old_tyre", 260, 128, (x, y, i * 0.165), rot=i * 0.7, sdraiato=True)
    for (x, y) in ((X - 0.5, 0.2), (X - 0.5, -0.5)):
        arredo("old_tyre", 260, 128, (x, y, 0), rot=math.pi / 2 + 0.25)   # in piedi, appoggiate al muro
    arredo("rusted_wheel_rim_01", 260, 128, (X - 0.55, 2.75, 0), sdraiato=True)
    arredo("rusted_wheel_rim_01", 260, 128, (X - 0.6, 2.72, 0.16), rot=0.6, sdraiato=True)
    arredo("korean_fire_extinguisher_01", 320, 128, (X - 0.2, -4.2, 0), rot=math.pi / 2)

    # neon al soffitto (il tubo è "lanterna": in gioco è acceso)
    luce = materiale("lanterna_neon", srgb(255, 250, 235), emissione=(1.0, 0.97, 0.9))
    for x in (-2.6, 2.6):
        for y in (-3.6, 0.0, 3.6):
            box("plafoniera", (x, y, ALTA - 0.5), (0.16, 1.5, 0.06), acciaio)
            box("tubo_neon", (x, y, ALTA - 0.54), (0.06, 1.4, 0.04), luce)


def anteprima(nome, da, verso, lente=18):
    scena = bpy.context.scene
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    _collega(cam)
    cam.location = da
    cam.rotation_euler = (Vector(verso) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    scena.camera = cam
    for x in (-2.6, 2.6):
        for y in (-3.6, 0.0, 3.6):
            l = bpy.data.objects.new("Luce", bpy.data.lights.new("Luce", "POINT"))
            _collega(l)
            l.location = (x, y, ALTA - 0.7)
            l.data.energy = 420
            l.data.shadow_soft_size = 0.6
    scena.render.engine = "CYCLES"
    scena.cycles.samples = 40
    scena.cycles.device = "CPU"
    scena.render.resolution_x, scena.render.resolution_y = 1280, 720
    os.makedirs(CARTELLA_ANTEPRIME, exist_ok=True)
    scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("ANTEPRIMA", scena.render.filepath)
    bpy.data.objects.remove(cam)


costruisci()
for o in list(bpy.context.scene.objects):
    if o.name.startswith("sorgente_"):
        bpy.data.objects.remove(o, do_unlink=True)
# esporta_prop legge un materiale per oggetto: i modelli con più materiali vanno divisi
for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.materials) > 1]:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
esporta_prop("officina_interno")
if "--senza-anteprima" not in sys.argv:
    anteprima("officina_interno_1", (LARGA / 2 - 0.7, -LUNGA / 2 + 0.7, 2.7), (-1.5, 1.5, 0.9))
    anteprima("officina_interno_2", (-LARGA / 2 + 2.2, LUNGA / 2 - 2.4, 2.4), (2.5, -1.5, 0.6))
