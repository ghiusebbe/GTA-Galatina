"""
Interno della Sala Slot SalentoBet (oggetto unico "sala_slot_interno", JSON leggero + texture): ci si entra a piedi
dalla porta della sala, come negli interni di GTA (SalaSlotInterno.cs). Ha l'aspetto di un centro scommesse
di oggi (marchio inventato, SalentoBet: niente marchi veri, vedi Docs/Salento/STORIA.md). Stanza 9 x 12 m alta 3,4:
- pavimento chiaro a piastrelle grandi, pareti bianche con la fascia blu e il filo giallo, soffitto a pannelli luminosi;
- in fondo la parete di schermi (4 x 2): tre li disegna il gioco (partita, palinsesto, Apette), gli altri hanno
  quote, classifica, campo e il marchio;
- al centro due banconi alti per compilare le schedine, con sgabelli, block-notes e portaschedine;
- a destra la cassa con l'insegna SalentoBet, poi l'angolo con le poltroncine e due schermi;
- a sinistra tre totem self-service vicino all'ingresso e l'angolo slot dietro un divisorio;
- telecamere agli angoli, piante all'ingresso, cartello del pavimento bagnato, cestini.
Arredi veri presi da internet, alleggeriti e con le texture ridotte a 128 px:
- Poly Haven (CC0, in Tools/ref_models/polyhaven/<id>/, glTF 1k): bar_chair_round_01, modern_arm_chair_01,
  security_camera_01, WetFloorSign_01, office_notepads, potted_plant_02;
- Sketchfab (CC-BY, in Tools/ref_models/sketchfab/<nome>/model.glb; autori e link in
  Tools/sorgenti/sala_slot_interno/LEGGIMI.md e in Docs/Salento/CREDITI.md): totem_biglietti, bancone_curvo,
  bancone_l (la cassa), cassa_pos (i registratori).
Le slot non sono qui: sono oggetti a sé coi rulli che girano (Tools/modelli/slot_taranta.py), qui ci sono solo gli sgabelli.

Convenzioni (come Tools/modelli/officina.py): origine al centro del pavimento, la porta d'ingresso sulla parete a -Y,
la parete degli schermi a +Y. In Unity (x, z, y): la porta è a -Z. Le posizioni dei punti dove si gioca sono
ripetute in SalaSlotInterno.cs: se sposti slot, cassa, totem, banconi o schermi, aggiornale anche lì.

    blender -b --python Tools/modelli/sala_slot.py                     # esporta e fa le anteprime
    blender -b --python Tools/modelli/sala_slot.py -- --senza-anteprima
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (CARTELLA_ANTEPRIME, RADICE, _collega, box, cilindro, esporta_prop, materiale, nuova_scena,  # noqa: E402
                     srgb, uv_cubo)

SORGENTI = os.path.join(RADICE, "Tools", "ref_models", "polyhaven")
SORGENTI_SKETCHFAB = os.path.join(RADICE, "Tools", "ref_models", "sketchfab")
CARTELLA_TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")
LARGA, LUNGA, ALTA = 9.0, 12.0, 3.4
X, Y = LARGA / 2, LUNGA / 2

# ---- posizioni usate anche dal gioco (SalaSlotInterno.cs)
TOTEM_Y = [-4.7, -3.9, -3.1]                           # totem sulla parete sinistra (guardano +X)
SLOT_Y = [-1.6 + i * 0.82 for i in range(6)]           # slot sulla parete sinistra, dietro il divisorio
BANCONI = [(0.0, -0.9), (0.0, 1.5)]                    # banconi alti delle schedine (centro), lunghi 2,8 lungo X
BANCONE_MISURE = (2.8, 0.9, 1.1)
ALTO_BANCONE = 1.1
CASSA_Y = (-4.9, -2.1)                                 # bancone della cassa lungo la parete destra
PARETE_X = [-2.43, -0.81, 0.81, 2.43]                  # colonne della parete di schermi
SCHERMO_L, SCHERMO_H = 1.56, 0.88
RIGA_Z = [1.78, 2.74]                                  # centro della riga bassa e di quella alta
# schermi disegnati dal gioco: riga bassa, colonne 0, 1, 2 (partita, palinsesto, Apette)


# ------------------------------------------------------------------ texture generate (128 px, stile PS2)

def _salva_png(nome, rgb):
    """rgb: array (h, w, 3) 0-255, riga 0 in alto. Salva in Resources/Salento/Textures/props/<nome>.png."""
    h, w, _ = rgb.shape
    img = bpy.data.images.new(nome, w, h, alpha=False)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[:, :, :3] = np.flipud(np.clip(rgb, 0, 255)).astype(np.float32) / 255.0
    img.pixels.foreach_set(px.ravel())
    os.makedirs(CARTELLA_TEX, exist_ok=True)
    img.filepath_raw = os.path.join(CARTELLA_TEX, nome + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def tex_piastrelle():
    """Gres chiaro 60 x 60 con fughe grigie: 128 px = 1,2 m (2 x 2 piastrelle), venatura leggera."""
    n = 128
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:n, 0:n]
    rgb = np.zeros((n, n, 3), dtype=np.float32)
    rgb[:] = (214, 212, 206)
    macchie = rng.random((16, 16))
    rgb *= (0.95 + 0.07 * np.kron(macchie, np.ones((8, 8))))[:, :, None]
    rgb += rng.normal(0, 3, (n, n, 1))
    rgb[((xx // 64) + (yy // 64)) % 2 == 1] *= 0.97   # le due piastrelle in diagonale un filo più scure
    rgb[((xx % 64) < 1) | ((yy % 64) < 1)] = (150, 150, 148)
    return _salva_png("sala_piastrelle", rgb)


def _righe_testo(rgb, x0, y0, w, colore, rng, alto=3):
    """Una finta riga di testo (blocchetti chiari): a 128 px si legge come una scritta."""
    x = x0
    while x < x0 + w - 4:
        lw = int(rng.integers(3, 12))
        rgb[y0:y0 + alto, x:min(x + lw, x0 + w)] = colore
        x += lw + 2


def tex_quote():
    """Schermo del palinsesto: testata gialla, righe di partite con le quote nei riquadri."""
    w, h = 128, 72
    rng = np.random.default_rng(5)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[:] = (14, 34, 92)
    rgb[0:10] = (240, 196, 30)
    _righe_testo(rgb, 4, 3, 70, (20, 30, 70), rng)
    for r in range(6):
        y = 14 + r * 9
        rgb[y - 1:y + 7, 2:126] = (22, 48, 120) if r % 2 else (18, 40, 104)
        _righe_testo(rgb, 4, y + 2, 64, (230, 234, 240), rng)
        for c in range(3):
            x = 74 + c * 17
            rgb[y:y + 6, x:x + 15] = (240, 240, 240)
            rgb[y + 2:y + 4, x + 4:x + 11] = (20, 40, 100)
    return _salva_png("sala_schermo_quote", rgb)


def tex_classifica():
    """Classifica del campionato virtuale: nomi, punti, le prime tre righe verdi e le ultime due rosse."""
    w, h = 128, 72
    rng = np.random.default_rng(8)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[:] = (240, 242, 246)
    rgb[0:9] = (14, 34, 92)
    _righe_testo(rgb, 4, 3, 60, (240, 196, 30), rng)
    for r in range(10):
        y = 11 + r * 6
        if r < 3:
            rgb[y:y + 6, 0:6] = (40, 160, 70)
        elif r > 7:
            rgb[y:y + 6, 0:6] = (200, 50, 50)
        rgb[y + 5, 0:128] = (200, 204, 212)
        _righe_testo(rgb, 9, y + 1, 70, (30, 34, 50), rng)
        rgb[y + 1:y + 4, 110:120] = (30, 34, 50)
    return _salva_png("sala_schermo_classifica", rgb)


def tex_campo():
    """Partita ferma, ripresa dall'alto in diagonale: righe, giocatori, sovrimpressione del punteggio."""
    w, h = 128, 72
    rng = np.random.default_rng(2)
    yy, xx = np.mgrid[0:h, 0:w]
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[:] = (44, 128, 56)
    rgb[((xx + yy // 2) // 14) % 2 == 0] = (52, 142, 64)
    rgb[np.abs(xx - 64 - (yy - 36) * 0.3) < 0.8] = (230, 236, 226)
    rgb[np.abs(np.hypot((xx - 64) * 0.8, yy - 40) - 11) < 0.7] = (230, 236, 226)
    for i in range(14):
        x, y = rng.integers(10, 118), rng.integers(14, 66)
        rgb[y - 2:y + 2, x - 1:x + 1] = (220, 40, 40) if i % 2 else (245, 245, 245)
    rgb[3:11, 4:58] = (14, 34, 92)
    rgb[3:11, 26:36] = (240, 196, 30)
    _righe_testo(rgb, 6, 5, 18, (240, 240, 240), rng)
    _righe_testo(rgb, 38, 5, 18, (240, 240, 240), rng)
    return _salva_png("sala_schermo_campo", rgb)


def tex_logo():
    """Schermo del marchio: fondo blu a raggi, il pallone giallo e la fascia (il nome è scritto in 3D sopra)."""
    w, h = 128, 72
    yy, xx = np.mgrid[0:h, 0:w]
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    a = np.arctan2(yy - 36, xx - 64)
    rgb[:] = (16, 44, 120)
    rgb[(np.floor(a * 6 / math.pi) % 2) == 0] = (22, 58, 150)
    r = np.hypot(xx - 64, yy - 30)
    rgb[r < 14] = (240, 196, 30)
    rgb[(r < 14) & ((np.abs(xx - 64) < 1.2) | (np.abs(yy - 30) < 1.2))] = (200, 150, 20)
    rgb[62:70] = (240, 196, 30)
    return _salva_png("sala_schermo_logo", rgb)


def materiale_tex(nome, tex):
    m = materiale(nome, srgb(255, 255, 255))
    m["tex"] = "props/" + tex
    return m


def uv_riquadro(ob, asse_u, u0, du, v0, dv, specchio=False):
    """Coordinate texture che coprono il riquadro una volta: u lungo asse_u (0 = x, 1 = y), v lungo z."""
    me = ob.data
    uv = (me.uv_layers.active or me.uv_layers.new()).data
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u = (co[asse_u] - u0) / du
            uv[li].uv = (1 - u if specchio else u, (co.z - v0) / dv)


def schermo(nome, centro, l, h, mat, verso, cornice):
    """Schermo piatto appeso col centro in centro: cornice nera e superficie. verso: '-y' (parete di fondo) o '-x'."""
    cx, cy, cz = centro
    if verso == "-y":
        box(nome + "_cornice", (cx, cy + 0.04, cz - h / 2 - 0.03), (l + 0.06, 0.06, h + 0.06), cornice)
        s = box(nome, (cx, cy, cz - h / 2), (l, 0.01, h), mat)
        uv_riquadro(s, 0, cx - l / 2, l, cz - h / 2, h)
    else:
        box(nome + "_cornice", (cx + 0.04, cy, cz - h / 2 - 0.03), (0.06, l + 0.06, h + 0.06), cornice)
        s = box(nome, (cx, cy, cz - h / 2), (0.01, l, h), mat)
        uv_riquadro(s, 1, cy - l / 2, l, cz - h / 2, h, specchio=True)
    return s


# ------------------------------------------------------------------ arredi di Poly Haven (come officina.py)

_modelli = {}


def immagine_base(mat):
    if not mat or not mat.use_nodes:
        return None
    for nodo in mat.node_tree.nodes:
        if nodo.type == "BSDF_PRINCIPLED":
            for link in nodo.inputs["Base Color"].links:
                if link.from_node.type == "TEX_IMAGE":
                    return link.from_node.image
    return None


def _sorgente(pid):
    """Percorso del modello: Poly Haven (glTF) o Sketchfab (glb, CC-BY: autori in Tools/sorgenti/sala_slot_interno)."""
    for f in (os.path.join(SORGENTI, pid, "model.gltf"), os.path.join(SORGENTI_SKETCHFAB, pid, "model.glb")):
        if os.path.exists(f):
            return f
    raise FileNotFoundError(pid)


def arredo(pid, tris, lato, pos, rot=0.0, scala=1.0, larghezza=None, misure=None, specchio=False):
    """Una copia di un modello scaricato, alleggerito, con la texture ridotta, appoggiato in pos (centro della base),
    girato di rot radianti attorno a Z. larghezza: riscalato perché sia largo tot metri (lungo X, prima di girarlo);
    misure: (x, y, z) in metri dopo averlo girato, per adattarlo al suo posto; specchio: ribaltato a destra-sinistra."""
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
            if o.type != "MESH":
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
            ob.shape_key_clear()
        if len(ob.data.polygons) > tris:
            mod = ob.modifiers.new("dec", "DECIMATE")
            mod.ratio = max(0.01, tris / len(ob.data.polygons))
            bpy.ops.object.modifier_apply(modifier="dec")
        os.makedirs(CARTELLA_TEX, exist_ok=True)
        for i, mat in enumerate(ob.data.materials):
            img = immagine_base(mat)
            nome_tex = f"sala_{pid.lower()}_{i}"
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
                if min(img.pixels[:][3::4]) < 0.5:       # bordo trasparente (l'insegna JACKPOT): senza, in gioco è nero
                    mat["cutout"] = True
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
    mn, mx = scatola()
    k = scala * (larghezza / (mx.x - mn.x) if larghezza else 1.0)
    me.transform(Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
    if specchio:
        me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        me.flip_normals()
    me.transform(Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(k, 4))
    if misure:
        mn, mx = scatola()
        d = mx - mn
        me.transform(Matrix.Diagonal((misure[0] / d.x, misure[1] / d.y, misure[2] / d.z, 1.0)))
        mn, mx = scatola()
        me.transform(Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
    me.transform(Matrix.Translation(pos))
    return ob


# ------------------------------------------------------------------ scritte 3D

def scritta(testo, centro, altezza, mat, verso, spessore=0.02):
    """Testo 3D in piedi centrato in centro, alto circa altezza metri. verso: dove guarda ('+x', '-x', '+y', '-y')."""
    cu = bpy.data.curves.new("scritta", "FONT")
    cu.body = testo
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = altezza * 1.38
    cu.extrude = spessore / 2 if spessore >= 0.01 else 0.0   # le scritte piccole sono piatte: metà triangoli
    cu.resolution_u = 1
    ob = bpy.data.objects.new("scritta", cu)
    _collega(ob)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    rz = {"-y": 0.0, "+x": math.pi / 2, "+y": math.pi, "-x": -math.pi / 2}[verso]
    ob.data.transform(Matrix.Translation(centro) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))
    return ob


def ruota(oggetti, rz, x, y):
    for o in oggetti:
        o.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rz, 4, "Z"))


# ------------------------------------------------------------------ pezzi

def slot_machine(x, y):
    """Solo lo sgabello: la macchina è l'oggetto "slot_taranta" (Tools/modelli/slot_taranta.py) e la mette SalaSlotInterno.cs,
    perché i rulli girano. Lo sgabello sta a 1,18 dalla parete, cioè a 0,56 dal filo del ripiano: ci si siede SlotTaranta.cs."""
    arredo("bar_chair_round_01", 200, 128, (x + 1.18, y, 0), rot=math.pi / 2, scala=0.85)


def totem(x, y):
    """Totem self-service per le schedine (modello Sketchfab "totem_biglietti"), contro la parete sinistra, guarda +X."""
    arredo("totem_biglietti", 700, 128, (x + 0.24, y, 0), rot=math.pi, misure=(0.46, 0.58, 1.75))


def bancone_schedine(cx, cy, M):
    """Bancone alto e curvo per compilare le schedine (modello Sketchfab "bancone_curvo"): la parte concava guarda
    l'ingresso, così chi scrive ha davanti la parete di schermi. Sopra: portaschedine, penne, block-notes."""
    arredo("bancone_curvo", 600, 128, (cx, cy, 0), misure=BANCONE_MISURE)
    for k in (-1, 1):
        x = cx + k * 0.75
        box("portaschedine", (x, cy + 0.12, ALTO_BANCONE), (0.34, 0.14, 0.2), M["acciaio"])
        for s, col in enumerate((M["schedina_rosa"], M["schedina_bianca"], M["schedina_verde"])):
            box("schedine", (x - 0.1 + s * 0.1, cy + 0.12, ALTO_BANCONE + 0.08), (0.08, 0.15, 0.13), col)
        arredo("office_notepads", 40, 128, (x - k * 0.4, cy, ALTO_BANCONE), rot=0.3 * k, larghezza=0.22)
    for x in (-0.9, 0.0, 0.9):
        arredo("bar_chair_round_01", 200, 128, (cx + x, cy - 0.75, 0), scala=0.95)


def costruisci():
    nuova_scena()
    for f in (tex_piastrelle, tex_quote, tex_classifica, tex_campo, tex_logo):
        f()
    M = {
        "pavimento": materiale_tex("sala_piastrelle", "sala_piastrelle"),
        "muro": materiale("sala_muro", srgb(236, 236, 232)),
        "soffitto": materiale("sala_soffitto", srgb(228, 228, 224)),
        "blu": materiale("sala_blu", srgb(20, 52, 130)),
        "blu_scuro": materiale("sala_blu_scuro", srgb(12, 28, 78)),
        "giallo": materiale("sala_giallo", srgb(240, 192, 30)),
        "nero": materiale("sala_nero", srgb(24, 24, 28)),
        "acciaio": materiale("sala_acciaio", srgb(176, 178, 184)),
        "piano": materiale("sala_piano", srgb(244, 242, 236)),
        "vetro_satinato": materiale("sala_vetro_satinato", srgb(196, 214, 226)),
        "schedina_rosa": materiale("sala_schedina_rosa", srgb(240, 170, 190)),
        "schedina_bianca": materiale("sala_schedina_bianca", srgb(246, 246, 240)),
        "schedina_verde": materiale("sala_schedina_verde", srgb(170, 220, 170)),
        "porta": materiale("sala_porta", srgb(150, 176, 196)),
        "bianco": materiale("sala_bianco", srgb(246, 246, 244)),
        # "neon_" e "schermo_" in gioco sono accesi (SalaSlotInterno li disegna senza luce né ombra)
        "neon_giallo": materiale("neon_giallo", srgb(255, 210, 40), emissione=srgb(255, 210, 40)),
        "neon_azzurro": materiale("neon_azzurro", srgb(80, 200, 255), emissione=srgb(80, 200, 255)),
        "neon_rosso": materiale("neon_rosso", srgb(255, 52, 52), emissione=srgb(255, 52, 52)),
        "neon_verde": materiale("neon_verde", srgb(40, 230, 110), emissione=srgb(40, 230, 110)),
        "schermo_tv": materiale("schermo_tv", srgb(18, 22, 30)),
        "schermo_quote": materiale_tex("schermo_quote", "sala_schermo_quote"),
        "schermo_classifica": materiale_tex("schermo_classifica", "sala_schermo_classifica"),
        "schermo_campo": materiale_tex("schermo_campo", "sala_schermo_campo"),
        "schermo_logo": materiale_tex("schermo_logo", "sala_schermo_logo"),
        "luce": materiale("lanterna_pannello", srgb(255, 252, 244), emissione=(1.0, 0.99, 0.95)),
    }

    # ---- scatola: piastrelle, pareti bianche con fascia blu bassa e filo giallo, soffitto a pannelli
    uv_cubo(box("pavimento", (0, 0, -0.3), (LARGA + 0.6, LUNGA + 0.6, 0.3), M["pavimento"]), 1.2)
    for nome, c, d in (("parete_sx", (-X - 0.15, 0, 0), (0.3, LUNGA + 0.6, ALTA)), ("parete_dx", (X + 0.15, 0, 0), (0.3, LUNGA + 0.6, ALTA)),
                       ("parete_fondo", (0, Y + 0.15, 0), (LARGA, 0.3, ALTA)), ("parete_ingresso", (0, -Y - 0.15, 0), (LARGA, 0.3, ALTA))):
        box(nome, c, d, M["muro"])
    for nome, c, d in (("f_sx", (-X + 0.015, 0, 0), (0.03, LUNGA, 1.1)), ("f_dx", (X - 0.015, 0, 0), (0.03, LUNGA, 1.1)),
                       ("f_fondo", (0, Y - 0.015, 0), (LARGA, 0.03, 1.1)), ("f_ingresso", (0, -Y + 0.015, 0), (LARGA, 0.03, 1.1))):
        box(nome, c, d, M["blu"])
        dd = (d[0] + 0.01 if d[0] < 1 else d[0], d[1] + 0.01 if d[1] < 1 else d[1], 0.06)
        box(nome + "_filo", (c[0], c[1], 1.1), dd, M["giallo"])
        box(nome + "_battiscopa", (c[0], c[1], 0), (dd[0], dd[1], 0.1), M["nero"])
    box("soffitto", (0, 0, ALTA), (LARGA + 0.6, LUNGA + 0.6, 0.3), M["soffitto"])
    for px in (-2.4, 0.0, 2.4):
        for py in (-4.2, -1.4, 1.4, 4.2):
            box("pannello_cornice", (px, py, ALTA - 0.02), (0.66, 0.66, 0.02), M["acciaio"])
            box("pannello_luce", (px, py, ALTA - 0.03), (0.6, 0.6, 0.02), M["luce"])
    box("led_fondo", (0, Y - 0.05, ALTA - 0.12), (LARGA - 0.4, 0.04, 0.05), M["neon_giallo"])

    # ---- ingresso: porta a vetri satinati, uscita, cartelli, piante, cartello del pavimento bagnato
    box("porta_telaio", (0, -Y + 0.03, 0), (2.0, 0.06, 2.45), M["acciaio"])
    for sx in (-0.47, 0.47):
        box("porta_anta", (sx, -Y + 0.07, 0.04), (0.88, 0.03, 2.3), M["porta"])
        box("porta_fascia", (sx, -Y + 0.09, 1.0), (0.88, 0.01, 0.12), M["blu"])
        box("porta_maniglione", (sx - math.copysign(0.32, sx), -Y + 0.13, 0.9), (0.04, 0.04, 0.6), M["acciaio"])
    box("uscita", (0, -Y + 0.04, 2.6), (0.5, 0.04, 0.18), M["neon_verde"])
    scritta("USCITA", (0, -Y + 0.075, 2.69), 0.1, M["bianco"], "+y", 0.01)
    disco = cilindro("cartello_18", (1.7, -Y + 0.02, 1.7), 0.25, 0.03, M["neon_rosso"], lati=16)
    disco.data.transform(Matrix.Translation((1.7, -Y + 0.02, 1.7)) @ Matrix.Rotation(math.pi / 2, 4, "X")
                         @ Matrix.Translation((-1.7, Y - 0.02, -1.7)))
    scritta("18+", (1.7, -Y + 0.06, 1.7), 0.18, M["bianco"], "+y", 0.01)
    scritta("VIETATO AI MINORI", (1.7, -Y + 0.03, 1.3), 0.07, M["blu_scuro"], "+y", 0.005)
    scritta("Gioca responsabile", (-1.9, -Y + 0.03, 1.7), 0.09, M["blu_scuro"], "+y", 0.005)
    for x in (-1.45, 1.45):
        arredo("potted_plant_02", 500, 128, (x, -Y + 0.45, 0), scala=1.15)
    arredo("WetFloorSign_01", 120, 128, (0.9, -Y + 1.5, 0), rot=0.5)

    # ---- sinistra: tre totem vicino all'ingresso, divisorio satinato, angolo slot con l'insegna
    for y in TOTEM_Y:
        totem(-X + 0.02, y)
    box("divisorio", (-X + 0.75, -2.35, 0), (1.5, 0.06, 2.0), M["vetro_satinato"])
    box("divisorio_bordo", (-X + 0.75, -2.35, 2.0), (1.5, 0.08, 0.04), M["giallo"])
    for y in SLOT_Y:
        slot_machine(-X + 0.02, y)
    box("angolo_slot_insegna", (-X + 0.02, 0.45, 2.38), (0.04, 2.6, 0.5), M["blu_scuro"])
    scritta("AREA SLOT", (-X + 0.05, 0.45, 2.63), 0.26, M["neon_giallo"], "+x")

    # ---- destra: cassa con due terminali, insegna; poi l'angolo delle poltroncine con due schermi
    y0, y1 = CASSA_Y
    bx = X - 1.5
    ym = (y0 + y1) / 2
    # bancone a L preso da Sketchfab: lato lungo verso la sala, lato corto verso il fondo; sopra due casse
    arredo("bancone_l", 1500, 128, ((bx - 0.33 + X) / 2, ym, 0), rot=-math.pi / 2, specchio=True,
           misure=(X - bx + 0.33, y1 - y0, 1.05))
    for yy in (y0 + 0.8, y1 - 1.0):
        arredo("cassa_pos", 400, 128, (bx + 0.05, yy, 1.05), rot=-math.pi / 2, misure=(0.36, 0.44, 0.36))
    box("insegna_pannello", (X - 0.04, ym, 1.75), (0.06, 2.6, 0.95), M["blu"])
    box("insegna_filo", (X - 0.075, ym, 1.85), (0.01, 2.5, 0.04), M["giallo"])
    scritta("SalentoBet", (X - 0.08, ym, 2.35), 0.36, M["neon_giallo"], "-x", 0.03)
    scritta("SCOMMESSE  -  VIRTUALI  -  SLOT", (X - 0.08, ym, 2.0), 0.08, M["bianco"], "-x", 0.006)
    for yy, mat in ((-0.2, M["schermo_classifica"]), (1.75, M["schermo_campo"])):
        schermo("schermo_destra", (X - 0.07, yy, 2.15), SCHERMO_L, SCHERMO_H, mat, "-x", M["nero"])
    for yy in (-0.6, 0.6, 1.8):
        arredo("modern_arm_chair_01", 420, 128, (2.75, yy, 0), rot=math.pi / 2, larghezza=0.75)
    for yy in (0.0, 1.2):
        box("tavolino_basso", (3.5, yy, 0), (0.45, 0.45, 0.42), M["piano"])

    # ---- centro: banconi delle schedine e cestini
    for (cx, cy) in BANCONI:
        bancone_schedine(cx, cy, M)
    for (x, y) in ((-1.9, -2.6), (1.9, 3.4)):
        cilindro("cestino", (x, y, 0), 0.2, 0.62, M["acciaio"], lati=10)
        cilindro("cestino_bordo", (x, y, 0.62), 0.21, 0.04, M["nero"], lati=10)

    # ---- fondo: la parete di schermi 4 x 2 su un pannello blu, con la mensola sotto
    box("parete_schermi", (0, Y - 0.03, 1.25), (4 * 1.62 + 0.2, 0.04, 2.08), M["blu_scuro"])
    fissi = {(3, 0): "schermo_quote", (0, 1): "schermo_classifica", (1, 1): "schermo_logo", (2, 1): "schermo_campo", (3, 1): "schermo_quote"}
    for c, x in enumerate(PARETE_X):
        for r, z in enumerate(RIGA_Z):
            mat = M[fissi[(c, r)]] if (c, r) in fissi else M["schermo_tv"]
            schermo("schermo_parete", (x, Y - 0.12, z), SCHERMO_L, SCHERMO_H, mat, "-y", M["nero"])
    scritta("SalentoBet", (PARETE_X[1], Y - 0.128, RIGA_Z[1] - 0.06), 0.18, M["bianco"], "-y", 0.006)
    box("mensola_schermi", (0, Y - 0.18, 1.0), (6.6, 0.3, 0.05), M["piano"])

    # ---- telecamere agli angoli, sotto il soffitto
    for (x, y, r) in ((-X + 0.25, -Y + 0.25, -math.pi / 4), (X - 0.25, -Y + 0.25, math.pi / 4),
                      (-X + 0.25, Y - 0.25, -3 * math.pi / 4), (X - 0.25, Y - 0.25, 3 * math.pi / 4)):
        arredo("security_camera_01", 120, 128, (x, y, ALTA - 0.35), rot=r, larghezza=0.25)


def anteprima(nome, da, verso, lente=18):
    scena = bpy.context.scene
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    _collega(cam)
    cam.location = da
    cam.rotation_euler = (Vector(verso) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    scena.camera = cam
    luci = []
    for px in (-2.4, 0.0, 2.4):
        for py in (-4.2, -1.4, 1.4, 4.2):
            l = bpy.data.objects.new("Luce", bpy.data.lights.new("Luce", "POINT"))
            _collega(l)
            l.location = (px, py, ALTA - 0.3)
            l.data.energy = 110
            l.data.color = (1.0, 0.97, 0.92)
            l.data.shadow_soft_size = 0.4
            luci.append(l)
    scena.render.engine = "CYCLES"
    scena.cycles.samples = 24
    scena.cycles.device = "CPU"
    scena.render.resolution_x, scena.render.resolution_y = 1280, 720
    os.makedirs(CARTELLA_ANTEPRIME, exist_ok=True)
    scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("ANTEPRIMA", scena.render.filepath)
    bpy.data.objects.remove(cam)
    for l in luci:
        bpy.data.objects.remove(l)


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
        t = nodi.new("ShaderNodeTexImage")
        t.image = img
        t.interpolation = "Closest"
        m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if m.name.startswith("schermo"):
            m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.0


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
esporta_prop("sala_slot_interno")
_tri = {}
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        _tri[o.name.split(".")[0]] = _tri.get(o.name.split(".")[0], 0) + len(o.data.loop_triangles)
print("TRIANGOLI", sum(_tri.values()), sorted(_tri.items(), key=lambda t: -t[1])[:12])
if "--senza-anteprima" not in sys.argv:
    collega_texture()
    anteprima("sala_slot_interno_1", (0.0, -Y + 0.5, 1.75), (0.0, 2.5, 1.5), lente=16)
    anteprima("sala_slot_interno_2", (X - 0.6, Y - 0.8, 2.6), (-2.0, -3.0, 0.9), lente=16)
    anteprima("sala_slot_interno_3", (1.4, -2.9, 1.6), (-X, -1.0, 1.2), lente=18)
    anteprima("sala_slot_interno_4", (0.2, -4.6, 1.7), (X - 1.0, -3.0, 0.9), lente=18)
