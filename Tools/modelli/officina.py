"""
Interno dell'officina (oggetto unico "officina_interno", JSON leggero + texture): ci si entra con l'auto dalla
serranda, come nei garage di GTA. Stanzone 11 x 13 m alto 4,4, da officina di paese vissuta: cemento macchiato
d'olio, pareti a smalto verde in basso e intonaco ingiallito sopra, neon al soffitto.
Gli arredi sono modelli già fatti, non scatole:
  - Sketchfab (CC-BY, autori in Tools/sorgenti/officina_interno/LEGGIMI.md): ponte sollevatore a due colonne, banco con
    pannello degli attrezzi, banco vecchio, gru per motori, portagomme, carrello rosso, sgabello e carrellino da
    meccanico, cric, pannello forato, fusti;
  - Poly Haven (CC0): serranda, gomme, cerchi, cassettiera, tanica, compressore, scaffali, estintore, plafoniere.
L'auto sta nell'origine col muso verso +Y; la serranda è sulla parete a -Y. Il centro (fra le colonne del ponte e
fino alla serranda) resta libero: ci passa l'auto.

Prima scarica i modelli: Poly Haven glTF 1k in Tools/ref_models/polyhaven/<id>/, Sketchfab glb in
Tools/ref_models/sketchfab/<nome>/model.glb (git lfs pull --include="Tools/ref_models/**").
    blender -b --python Tools/modelli/officina.py
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (CARTELLA_ANTEPRIME, RADICE, _collega, box, esporta_prop, materiale, nuova_scena, srgb,  # noqa: E402
                     uv_cubo)

SORGENTI = os.path.join(RADICE, "Tools", "ref_models", "polyhaven")
SORGENTI_SKETCHFAB = os.path.join(RADICE, "Tools", "ref_models", "sketchfab")
CARTELLA_TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")
LARGA, LUNGA, ALTA = 11.0, 13.0, 4.4
X, Y = LARGA / 2, LUNGA / 2
PONTE_X = 1.72   # le colonne del ponte, ai lati dell'auto


# ------------------------------------------------------------------ texture generate (stile PS2)

def _salva_png(nome, rgba):
    """rgba: array (h, w, 3 o 4) 0-255, riga 0 in alto. Salva in Resources/Salento/Textures/props/<nome>.png."""
    h, w, c = rgba.shape
    img = bpy.data.images.new(nome, w, h, alpha=c == 4)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[:, :, :c] = np.flipud(np.clip(rgba, 0, 255)).astype(np.float32) / 255.0
    img.pixels.foreach_set(px.ravel())
    os.makedirs(CARTELLA_TEX, exist_ok=True)
    img.filepath_raw = os.path.join(CARTELLA_TEX, nome + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def _rumore(rng, n, scale):
    """Rumore morbido n x n, ripetibile ai bordi (somma di ottave a griglia)."""
    out = np.zeros((n, n))
    for s, peso in scale:
        g = rng.random((s, s))
        g = np.kron(g, np.ones((n // s, n // s)))
        # sfuma con una media mobile circolare
        k = n // s
        for asse in (0, 1):
            acc = np.zeros_like(g)
            for d in range(-k // 2, k // 2 + 1):
                acc += np.roll(g, d, axis=asse)
            g = acc / (k + 1)
        out += g * peso
    return out / sum(p for _, p in scale)


def _macchie(rng, n, quante, rmin, rmax):
    """Macchie tonde e sfrangiate (0-1), ripetibili ai bordi."""
    yy, xx = np.mgrid[0:n, 0:n]
    m = np.zeros((n, n))
    for _ in range(quante):
        cx, cy, r = rng.random() * n, rng.random() * n, rmin + rng.random() * (rmax - rmin)
        dx = np.minimum(abs(xx - cx), n - abs(xx - cx))
        dy = np.minimum(abs(yy - cy), n - abs(yy - cy)) * (0.6 + rng.random() * 0.8)
        m = np.maximum(m, np.clip(1.0 - np.sqrt(dx ** 2 + dy ** 2) / r, 0, 1) ** 0.6)
    return m


def tex_pavimento():
    """Cemento lisciato grigio caldo, giunti ogni 4 m (i bordi della texture), aloni scuri e graffi."""
    n, rng = 256, np.random.default_rng(7)
    base = np.array([132, 127, 118], dtype=float)
    r = _rumore(rng, n, [(8, 0.5), (32, 0.35), (128, 0.15)])
    rgb = base[None, None, :] * (0.86 + 0.26 * r[:, :, None])
    rgb *= 1.0 - 0.18 * _macchie(rng, n, 9, 10, 34)[:, :, None]          # aloni d'olio vecchi
    rgb += (rng.random((n, n, 1)) - 0.5) * 10                               # grana
    for _ in range(40):                                                     # graffi chiari
        x, y, l = rng.integers(0, n), rng.integers(0, n), rng.integers(6, 22)
        for i in range(l):
            rgb[(y + i // 3) % n, (x + i) % n] += 16
    rgb[0:2, :] *= 0.62                                                     # giunti
    rgb[:, 0:2] *= 0.62
    return _salva_png("off_pavimento", rgb)


def tex_muro():
    """Una parete intera alta 4,4 m: zoccolo a smalto verde (1,3 m) con il filo scuro, intonaco ingiallito sopra,
    sporco che sale dal basso e colature; sotto il soffitto più scuro (fumo)."""
    n, rng = 256, np.random.default_rng(11)
    v = (np.arange(n)[::-1] / n * ALTA)[:, None]                            # metri da terra, riga 0 in alto
    r = _rumore(rng, n, [(8, 0.5), (32, 0.3), (128, 0.2)])
    intonaco = np.array([186, 170, 138], dtype=float)
    smalto = np.array([62, 92, 80], dtype=float)
    rgb = np.where((v < 1.3)[:, :, None], smalto, intonaco) * (0.9 + 0.18 * r[:, :, None])
    filo = (v >= 1.3) & (v < 1.36)
    rgb[np.broadcast_to(filo, (n, n))] = (34, 36, 34)
    # sporco: in basso sullo smalto (scarpe, ruote), e sopra lo zoccolo un alone che sale
    sporco = np.clip(1.0 - v / 0.5, 0, 1) * 0.35 + np.clip(1.0 - (v - 1.36) / 1.2, 0, 1) * (v >= 1.36) * 0.18
    rgb *= 1.0 - sporco * (0.6 + 0.6 * r)[:, :, None]
    rgb *= 1.0 - 0.22 * np.clip((v - 3.6) / 0.8, 0, 1)[:, :, None]          # fumo sotto il soffitto
    # colature dall'alto, qua e là
    for _ in range(6):
        x, l = rng.integers(0, n), rng.integers(15, 60)
        y0 = rng.integers(5, 60)
        rgb[y0:y0 + l, x] *= 0.94
    # scrostature sullo smalto
    scr = _macchie(rng, n, 10, 2, 6) > 0.4
    rgb[scr & (v < 1.25)] = intonaco * 0.8
    rgb += (rng.random((n, n, 1)) - 0.5) * 8
    return _salva_png("off_muro", rgb)


def tex_macchia():
    """Macchia d'olio fresca, con l'alpha (si mette a terra su un quadrato, ritagliata)."""
    n, rng = 128, np.random.default_rng(3)
    yy, xx = np.mgrid[0:n, 0:n] / n - 0.5
    ang = np.arctan2(yy, xx)
    bordo = 0.36 + 0.06 * np.sin(ang * 3 + 1) + 0.04 * np.sin(ang * 7) + 0.02 * np.sin(ang * 13 + 2)
    d = np.sqrt(xx ** 2 + yy ** 2)
    dentro = d < bordo
    gocce = _macchie(rng, n, 6, 3, 7) > 0.3
    a = (dentro | (gocce & (d < 0.49))) * 255.0
    rgb = np.zeros((n, n, 4))
    rgb[:, :, :3] = np.array([38, 35, 32]) * (0.8 + 0.4 * (d / 0.5))[:, :, None]
    rgb[:, :, 3] = a
    return _salva_png("off_macchia", rgb)


def quadro_a_muro(nome, x, y, z, larga, alta, mat):
    """Un foglio appeso alla parete sinistra (x = -X), che guarda verso +X: texture intera, u verso +Y."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    vs = [bm.verts.new((x, y + du * larga - larga / 2, z + dv * alta)) for (du, dv) in ((0, 0), (1, 0), (1, 1), (0, 1))]
    f = bm.faces.new(vs)
    for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = c
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(nome, me)
    _collega(ob)
    return ob


def materiale_tex(nome, tex, cutout=False):
    m = materiale(nome, (1, 1, 1))
    m["tex"] = "props/" + tex
    if cutout:
        m["cutout"] = True
    return m


def macchia(pos, lato, rot, mat):
    """Una macchia a terra: quadrato con la texture intera, appena sopra il pavimento."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    c, s = math.cos(rot), math.sin(rot)
    vs = []
    for (u, v) in ((0, 0), (1, 0), (1, 1), (0, 1)):
        x, y = (u - 0.5) * lato, (v - 0.5) * lato
        vs.append(bm.verts.new((pos[0] + x * c - y * s, pos[1] + x * s + y * c, 0.004)))
    f = bm.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (u, v)
    me = bpy.data.meshes.new("macchia")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new("macchia", me)
    _collega(ob)
    return ob


# ------------------------------------------------------------------ arredi scaricati (come sala_slot.py)

_modelli = {}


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


def _sorgente(pid):
    for f in (os.path.join(SORGENTI, pid, "model.gltf"), os.path.join(SORGENTI_SKETCHFAB, pid, "model.glb")):
        if os.path.exists(f):
            return f
    raise FileNotFoundError(pid)


def arredo(pid, tris, lato, pos, rot=0.0, misure=None, larghezza=None, filtro=None, sdraiato=False, a_muro=False):
    """Una copia di un modello scaricato: alleggerito (tris facce), texture ridotta a lato px, appoggiato in pos
    (centro della base) e girato di rot attorno a Z. misure: (x, y, z) in metri dopo averlo girato;
    larghezza: riscalato in proporzione perché sia largo tot metri lungo X (prima di girarlo);
    a_muro: pos è il punto del retro (y minimo prima di girarlo); sdraiato: coricato sul fianco."""
    if pid not in _modelli:
        prima = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=_sorgente(pid))
        nuovi = [o for o in bpy.context.scene.objects if o not in prima]
        for o in nuovi:   # i glb di Sketchfab hanno vuoti genitori scalati: tieni la posizione vera prima di toglierli
            if o.type == "MESH":
                mw = o.matrix_world.copy()
                o.parent = None
                o.matrix_world = mw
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
        if len(ob.data.polygons) > tris:
            mod = ob.modifiers.new("dec", "DECIMATE")
            mod.ratio = max(0.01, tris / len(ob.data.polygons))
            bpy.ops.object.modifier_apply(modifier="dec")
        os.makedirs(CARTELLA_TEX, exist_ok=True)
        for i, mat in enumerate(ob.data.materials):
            low = mat.name.lower()
            if "glass" in low or "bulb" in low or "emis" in low:
                mat.name = "lanterna_off_" + pid
                continue
            img = immagine_base(mat)
            nome_tex = f"off_{pid.lower()}_{i}"
            if mat.use_nodes:
                for nodo in mat.node_tree.nodes:
                    if nodo.type == "BSDF_PRINCIPLED":   # il colore pieno, per i materiali senza texture
                        mat.diffuse_color = nodo.inputs["Base Color"].default_value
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

    def scatola():
        pts = [v.co for v in me.vertices]
        return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))
    if sdraiato:
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    mn, mx = scatola()
    k = larghezza / (mx.x - mn.x) if larghezza else 1.0
    me.transform(Matrix.Translation((-(mn.x + mx.x) / 2, -mn.y if a_muro else -(mn.y + mx.y) / 2, -mn.z)))
    # prima i quarti di giro e le misure (così non si deforma), poi il poco che resta della rotazione
    quarti = round(rot / (math.pi / 2)) * (math.pi / 2)
    me.transform(Matrix.Rotation(quarti, 4, "Z") @ Matrix.Scale(k, 4))
    if misure:
        mn, mx = scatola()
        d = mx - mn
        me.transform(Matrix.Diagonal((misure[0] / d.x, misure[1] / d.y, misure[2] / d.z, 1.0)))
        mn, mx = scatola()
        me.transform(Matrix.Translation((-(mn.x + mx.x) / 2, -mn.y if a_muro else -(mn.y + mx.y) / 2, -mn.z)))
    me.transform(Matrix.Translation(pos) @ Matrix.Rotation(rot - quarti, 4, "Z"))
    return ob


# ------------------------------------------------------------------ la stanza

def costruisci():
    nuova_scena()
    tex_pavimento()
    tex_muro()
    tex_macchia()
    pavimento = materiale_tex("off_pavimento", "off_pavimento")
    muro = materiale_tex("off_muro", "off_muro")
    olio = materiale_tex("off_macchia", "off_macchia", cutout=True)
    soffitto = materiale("off_soffitto", srgb(150, 146, 136))
    trave = materiale("off_trave", srgb(110, 106, 98))
    giallo = materiale("off_giallo", srgb(214, 168, 30))
    nero = materiale("off_nero", srgb(30, 30, 32))
    acciaio = materiale("off_acciaio", srgb(110, 114, 118))

    # scatola: pavimento, quattro pareti (spesse: da dentro si vede la faccia interna), soffitto con due travi.
    # Le pareti hanno una texture alta come loro (4,4 m): zoccolo, filo e intonaco sono già dipinti.
    uv_cubo(box("pavimento", (0, 0, -0.3), (LARGA + 0.6, LUNGA + 0.6, 0.3), pavimento), 4.0)
    for nome, c, d in (("parete_sx", (-X - 0.15, 0, 0), (0.3, LUNGA + 0.6, ALTA)), ("parete_dx", (X + 0.15, 0, 0), (0.3, LUNGA + 0.6, ALTA)),
                       ("parete_fondo", (0, Y + 0.15, 0), (LARGA, 0.3, ALTA)), ("parete_ingresso", (0, -Y - 0.15, 0), (LARGA, 0.3, ALTA))):
        uv_cubo(box(nome, c, d, muro), ALTA)
    box("soffitto", (0, 0, ALTA), (LARGA + 0.6, LUNGA + 0.6, 0.3), soffitto)
    for y in (-2.2, 2.2):
        box("trave", (0, y, ALTA - 0.35), (LARGA, 0.3, 0.35), trave)

    # serranda vista da dentro, sulla parete d'ingresso, con il cassonetto sopra
    arredo("rollershutter_door", 400, 256, (0, -Y + 0.02, 0), larghezza=3.8, a_muro=True, filtro=lambda o: not o.name.endswith("graffiti"))
    box("cassonetto", (0, -Y + 0.2, 3.25), (4.2, 0.4, 0.4), acciaio)

    # posto dell'auto: strisce gialle consumate, griglia di scolo, macchie d'olio sotto il motore
    for x in (-2.3, 2.3):
        box("striscia", (x, 0, 0.002), (0.1, 6.2, 0.004), giallo)
    box("griglia", (0, 4.6, 0.001), (2.4, 0.3, 0.008), nero)
    for (x, y, l, r) in ((0.15, 1.3, 1.3, 0.4), (-0.4, -1.0, 0.8, 1.9), (0.7, 2.3, 0.55, 2.6), (-3.4, 0.9, 0.9, 0.8),
                         (3.6, 4.8, 1.0, 2.2), (-2.6, 4.9, 0.7, 1.1), (2.9, -3.2, 0.6, 0.3)):
        macchia((x, y), l, r, olio)

    # ponte sollevatore a due colonne, ai lati dell'auto (bracci a terra, verso il centro)
    arredo("ponte_due_colonne", 1600, 256, (0, 0.2, 0), larghezza=2 * PONTE_X + 0.5)   # in proporzione: alto ~3,2 m

    # parete sinistra: banco lungo con pannello degli attrezzi e cassettiere, sgabello, carrello rosso
    arredo("banco_officina", 900, 256, (-X + 0.42, 1.7, 0), rot=math.pi / 2, misure=(0.8, 3.7, 1.75))
    arredo("sgabello_meccanico", 300, 128, (-X + 1.3, 0.9, 0), rot=0.6, misure=(0.42, 0.42, 0.5))
    arredo("carrello_rosso", 500, 128, (-3.05, -0.6, 0), rot=-0.35, misure=(0.5, 0.95, 0.85))
    arredo("pannello_forato", 24, 256, (-X + 0.03, -2.2, 1.25), rot=math.pi, misure=(0.04, 2.0, 1.15))
    arredo("metal_tool_chest", 450, 256, (-X + 0.45, -2.2, 0), rot=-math.pi / 2)
    arredo("metal_jerrycan", 220, 128, (-X + 0.35, -3.3, 0), rot=0.4)
    arredo("korean_fire_extinguisher_01", 320, 128, (-X + 0.2, -5.6, 0), rot=math.pi / 2)

    # parete di fondo: banco vecchio, scaffale, gru per motori, compressore
    arredo("banco_vecchio", 900, 256, (-2.4, Y - 0.5, 0), rot=0, misure=(1.9, 0.9, 1.62))
    arredo("steel_frame_shelves_01", 500, 256, (0.6, Y - 0.05, 0), rot=math.pi, larghezza=2.4, a_muro=True)
    arredo("gru_motori", 900, 256, (-X + 1.2, Y - 1.6, 0), rot=math.pi * 0.75, misure=(1.1, 1.7, 1.95))
    arredo("old_military_compressor", 700, 256, (2.6, Y - 0.6, 0), rot=math.pi)

    # parete destra: portagomme pieno, gomme in pila e appoggiate, fusti nell'angolo, cerchi
    arredo("portagomme", 700, 256, (X - 0.45, 1.6, 0), rot=0, misure=(0.85, 2.5, 2.4))
    for (x, y, n) in ((X - 0.55, -0.6, 4), (X - 1.25, -0.9, 2)):
        for i in range(n):
            arredo("old_tyre", 260, 128, (x, y, i * 0.165), rot=i * 0.7, sdraiato=True)
    for y in (-1.8, -2.35):
        arredo("old_tyre", 260, 128, (X - 0.5, y, 0), rot=math.pi / 2 + 0.25)   # in piedi, appoggiate al muro
    arredo("rusted_wheel_rim_01", 260, 128, (X - 0.6, 3.6, 0), sdraiato=True)
    for (pid, x, y, r) in (("fusto_blu", X - 0.5, Y - 0.5, 0.0), ("fusto_rosso", X - 1.15, Y - 0.45, 1.2),
                           ("fusto_blu", X - 0.5, Y - 1.15, 2.1), ("barrel_03", X - 1.8, Y - 0.5, 0.5)):
        arredo(pid, 300, 128, (x, y, 0), rot=r, misure=(0.6, 0.6, 0.88))

    # a terra vicino all'auto: il carrellino per andare sotto e il cric
    arredo("carrellino_meccanico", 400, 128, (2.9, 0.4, 0), rot=math.pi / 2 + 0.2, misure=(0.46, 1.0, 0.12))
    arredo("cric", 400, 128, (-2.8, 2.4, 0), rot=0.8, misure=(0.7, 0.3, 0.2))
    arredo("tool_cart", 650, 256, (3.0, -4.6, 0), rot=0.5)

    # il calendario del ricambista (Tools/genera_calendario_officina.py), appeso fra il pannello e il banco
    quadro_a_muro("calendario", -X + 0.012, -0.75, 1.45, 0.42, 0.63, materiale_tex("off_calendario", "off_calendario"))

    # plafoniere al neon (il tubo è "lanterna": in gioco è acceso)
    luce = materiale("lanterna_neon", srgb(255, 250, 235), emissione=(1.0, 0.97, 0.9))
    for x in (-2.6, 2.6):
        for y in (-3.6, 0.0, 3.6):
            box("plafoniera", (x, y, ALTA - 0.5), (0.16, 1.5, 0.06), acciaio)
            box("tubo_neon", (x, y, ALTA - 0.54), (0.06, 1.4, 0.04), luce)


def collega_texture():
    """Per le anteprime: ogni materiale con "tex" mostra quella texture (in gioco la carica il gioco dal nome)."""
    for m in bpy.data.materials:
        tex = m.get("tex")
        if not tex or not m.use_nodes:
            continue
        nome = tex.split("/")[-1]
        img = bpy.data.images.get(nome) or bpy.data.images.load(os.path.join(CARTELLA_TEX, nome + ".png"))
        nodi = m.node_tree.nodes
        bsdf = next((n for n in nodi if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        for l in list(bsdf.inputs["Base Color"].links):
            m.node_tree.links.remove(l)
        t = nodi.new("ShaderNodeTexImage")
        t.image = img
        t.interpolation = "Closest"
        m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if m.get("cutout"):
            m.node_tree.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
            m.blend_method = "CLIP" if hasattr(m, "blend_method") else None


def anteprima(nome, da, verso, lente=18):
    scena = bpy.context.scene
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    _collega(cam)
    cam.location = da
    cam.rotation_euler = (Vector(verso) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    scena.camera = cam
    luci = []
    for x in (-2.6, 2.6):
        for y in (-3.6, 0.0, 3.6):
            l = bpy.data.objects.new("Luce", bpy.data.lights.new("Luce", "POINT"))
            _collega(l)
            l.location = (x, y, ALTA - 0.7)
            l.data.energy = 300
            l.data.color = (1.0, 0.95, 0.85)
            l.data.shadow_soft_size = 0.6
            luci.append(l)
    scena.render.engine = "CYCLES"
    scena.cycles.samples = 32
    scena.cycles.device = "CPU"
    scena.render.resolution_x, scena.render.resolution_y = 1280, 720
    os.makedirs(CARTELLA_ANTEPRIME, exist_ok=True)
    scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("ANTEPRIMA", scena.render.filepath)
    bpy.data.objects.remove(cam)
    for l in luci:
        bpy.data.objects.remove(l)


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
tri = sum(len(o.data.loop_triangles) for o in bpy.context.scene.objects if o.type == "MESH" and (o.data.calc_loop_triangles() or True))
print("TRIANGOLI", tri)
esporta_prop("officina_interno")
if "--senza-anteprima" not in sys.argv:
    collega_texture()
    if "--insegna" in sys.argv:
        # solo per l'anteprima: l'insegna in gioco la monta OfficinaGarage.cs (cambia da officina a officina)
        img = bpy.data.images.load(sys.argv[sys.argv.index("--insegna") + 1])
        m = materiale("anteprima_insegna", (1, 1, 1))
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.2, Y - 0.04, 3.2), rotation=(math.pi / 2, 0, 0))
        pl = bpy.context.active_object
        pl.scale = (3.34, 1.14, 1)
        pl.data.materials.append(m)
    anteprima("officina_interno_1", (X - 0.7, -Y + 0.7, 2.7), (-1.5, 1.5, 0.9))
    anteprima("officina_interno_2", (-X + 2.2, Y - 2.4, 2.4), (2.5, -1.5, 0.6))
