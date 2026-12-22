"""
Veicoli scaricati da Sketchfab (glTF, CC-BY 4.0) messi nel formato dei veicoli del gioco.

Legge Modelli/veicoli_esterni.json e, per ogni modello, apre lo zip scaricato da Sketchfab
(Modelli/veicoli_esterni/<zip>) e scrive Assets/Salento/Resources/Salento/Veicoli/<id>.fbx con:
  - i pezzi coi nomi che il gioco cerca (Core/Car.cs, Core/CarParts.cs, Core/Looks.cs):
      Scocca, DettagliScocca, Interni, ParaurtiAnt, ParaurtiPost, FariAnt, FariPost, Targhe,
      Vetro_Parabrezza, Vetro_Lunotto, Vetro_Lato0..n, Ruota0..3 (0 davanti sinistra, 1 davanti destra,
      2 dietro sinistra, 3 dietro destra; origine al centro della ruota), Mod_Spoiler, Mod_Lampeggiante;
  - i materiali coi nomi del gioco: vernice (il gioco la ricolora), vetro_auto, interni, plastica_sotto, gomma,
    cerchione, cromo, fanale, fanale_rosso, targa... (Looks.PolishVehicle, CarParts: "fanal*" si spegne se rotto);
  - meno triangoli (budget nel JSON) e texture da 256 px, stile PS2;
  - niente marchi: via stemmi e scritte del modello, targhe italiane disegnate qui (se il modello non ha la targa
    a parte, come il furgone, si ricava dal rettangolo piatto della carrozzeria: estrai_targhe).
Il muso guarda verso -Y (in Unity +Z), le ruote poggiano a Z=0, come i veicoli di Modelli/veicoli.py.

Uso:
  blender -b --python Modelli/veicoli_esterni.py                  # tutti
  blender -b --python Modelli/veicoli_esterni.py -- 406 466       # solo alcuni id
  blender -b --python Modelli/veicoli_esterni.py -- anteprima     # Docs/Salento/veicoli_esterni.png (dagli FBX)
"""
import json
import math
import os
import re
import sys
import tempfile
import zipfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
SORGENTI = os.path.join(HERE, "veicoli_esterni")
with open(os.path.join(HERE, "veicoli_esterni.json"), encoding="utf-8") as _f:
    CFG = json.load(_f)
TEX_PX = CFG.get("texture_px", 256)
BUDGET = CFG["budget"]

# ---- 1. che pezzo è ogni oggetto del modello (prima regola che combacia col nome) ----------------------
# (espressione sul nome, pezzo, materiale forzato o None). Pezzo None = si butta.
REGOLE = [
    (r"badge|material_container|decal|bullbar", None, None),   # stemmi, scritte, paraurti a spinta americano
    (r"caliper", "DettagliScocca", None),
    (r"steering", "Interni", None),
    (r"windshield", "Vetro_Parabrezza", "vetro_auto"),
    (r"glass_rear|trunkdoor_glass", "Vetro_Lunotto", "vetro_auto"),
    (r"glass_driver", "Vetro_Lato0", "vetro_auto"),
    (r"glass_pass", "Vetro_Lato1", "vetro_auto"),
    (r"(^|_)door_l($|_)", "Porta0", None),          # sportelli già tagliati nella ricetta d'officina: qui prendono
    (r"(^|_)door_r($|_)", "Porta1", None),          # il perno e il vetro (sportelli_pronti)
    (r"popup", "Faro", None),                       # fari a scomparsa: diventano Faro0/Faro1 col perno (CarParts li alza)
    (r"headlights?_glass", "FariAnt", "fanale_vetro"),
    (r"taillights?_glass|glass_stoplights", "FariPost", "fanale_rosso_vetro"),
    (r"glass_reverse|reverse", "FariPost", "retromarcia"),
    (r"brakelights?", "FariPost", "fanale_rosso"),
    (r"taillights?|rearlights?|backlights?", "FariPost", None),           # fanalini dietro con la texture della serie
    (r"headlights?|blinkers?|lih?gh?ts", "FariAnt", None),
    (r"glass", "Vetro_Lato2", "vetro_auto"),
    (r"bumper_?front", "ParaurtiAnt", None),
    (r"bumper_?rear", "ParaurtiPost", None),
    (r"spoiler", "Mod_Spoiler", None),
    (r"lightbar|copstuff", "Mod_Lampeggiante", None),
    (r"interior", "Interni", None),
    (r"numberplate", "Targhe", "targa"),
    (r"bottom|suspension|trim|engine|trunk_tray|void|hood_inner", "DettagliScocca", None),
]
RUOTA = re.compile(r"(?:wheel|whell)(?:stock|sport|custom|hubcaps)?_?(fl|fr|rl|rr|\d+)", re.I)

# ---- 2. che materiale del gioco diventa ogni materiale del modello ---------------------------------------
# (espressione sul nome del materiale, materiale del gioco, tiene la texture?)
MATERIALI = [
    (r"bodymat|(^|_)body($|_)", "vernice", True),
    (r"interior", "interni", True),
    (r"bottom|material_361|void|genmasktrim", "plastica_sotto", True),
    (r"tire|tyre", "gomma", True),
    (r"rim", "cerchione", True),
    (r"chrome", "cromo", True),
    (r"numberplate", "targa", False),
    (r"glass|transperent|transparent", "vetro_auto", False),
    (r"light", "fanale", True),
]
COLORI = {   # colore di base dei materiali senza texture (sRGB come in Modelli/kit.py)
    "vernice": (0.80, 0.80, 0.80), "vetro_auto": (0.04, 0.07, 0.10), "gomma": (0.08, 0.08, 0.08),
    "cromo": (0.75, 0.76, 0.78), "plastica_sotto": (0.10, 0.10, 0.11), "interni": (0.06, 0.06, 0.07),
    "fanale": (0.95, 0.93, 0.85), "fanale_vetro": (0.80, 0.84, 0.88), "fanale_rosso": (0.72, 0.05, 0.04),
    "fanale_rosso_vetro": (0.70, 0.08, 0.06), "retromarcia": (0.95, 0.97, 1.00), "luce_blu": (0.10, 0.36, 0.96),
    "blu_cc": (1.0, 1.0, 1.0), "cerchione": (0.70, 0.71, 0.73),
}


def regola(nome):
    n = nome.lower()
    for pat, pezzo, mat in REGOLE:
        if re.search(pat, n):
            return pezzo, mat
    return "Scocca", None


def materiale_gioco(nome_src):
    n = nome_src.lower()
    for pat, nome, tex in MATERIALI:
        if re.search(pat, n):
            return nome, tex
    return "plastica_sotto", True


# ---- texture -----------------------------------------------------------------------------------------
_TEX_DIR = tempfile.mkdtemp(prefix="veicoli_esterni_")


def immagine_src(mat):
    """L'immagine della Base Color del materiale glTF (o None)."""
    if not mat or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            for l in n.inputs["Base Color"].links:
                nodo = l.from_node
                while nodo is not None and nodo.type != "TEX_IMAGE":
                    ins = [i for i in nodo.inputs if i.is_linked]
                    nodo = ins[0].links[0].from_node if ins else None
                if nodo is not None:
                    return nodo.image
    return None


def colore_src(mat):
    for n in (mat.node_tree.nodes if mat and mat.use_nodes else []):
        if n.type == "BSDF_PRINCIPLED":
            return tuple(c ** (1 / 2.2) for c in n.inputs["Base Color"].default_value[:3])   # sRGB, come COLORI
    return (0.8, 0.8, 0.8)


def pixel(img):
    """Pixel RGBA (float, alto->basso come in Blender: riga 0 = fondo) di un'immagine Blender."""
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def salva_png(nome, arr):
    """Salva un array RGBA (riga 0 = fondo) come PNG e lo carica in Blender."""
    h, w = arr.shape[:2]
    img = bpy.data.images.new(nome, w, h, alpha=True)
    img.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
    img.filepath_raw = os.path.join(_TEX_DIR, nome + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def riduci(arr, px=TEX_PX):
    """Riduce a px x px facendo la media a blocchi (texture filtrata, come la PS2: niente pixel netti)."""
    h, w = arr.shape[:2]
    if h <= px and w <= px:
        return arr
    fy, fx = max(1, h // px), max(1, w // px)
    arr = arr[: (h // fy) * fy, : (w // fx) * fx]
    return arr.reshape(h // fy, fy, w // fx, fx, 4).mean(axis=(1, 3))


def immagine_ridotta(img, nome):
    return salva_png(nome, riduci(pixel(img)))


def materiale(nome, colore, img=None):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    lin = [c ** 2.2 for c in colore]
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    m.diffuse_color = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35 if nome.startswith(("vernice", "blu_cc", "vetro", "cromo", "fanal")) else 0.8
    if nome.startswith(("cromo", "cerchione")):
        bsdf.inputs["Metallic"].default_value = 0.8
    if img is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# ---- targa italiana disegnata a pixel (niente font esterni) ---------------------------------------------
_FONT = {  # 5x7, righe dall'alto
    "A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110",
    "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110",
    "E": "11111100001000011110100001000011111", "F": "11111100001000011110100001000010000",
    "G": "01110100011000010111100011000101111", "H": "10001100011000111111100011000110001",
    "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111",
    "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001",
    "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100",
    "X": "10001100010101000100010101000110001", "Z": "11111000010001000100010001000011111",
    "0": "01110100011001110101110011000101110", "1": "00100011000010000100001000010001110",
    "2": "01110100010000100010001000100011111", "3": "11110000010000101110000010000111110",
    "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110",
    "6": "00110010001000011110100011000101110", "7": "11111000010001000100010000100001000",
    "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010001001100",
}


def targa_italiana(testo, w=256, h=56):
    """Targa bianca con le bande blu ai lati e il testo nero (riga 0 = fondo, come vuole Blender)."""
    a = np.ones((h, w, 4), dtype=np.float32)
    a[..., :3] = (0.93, 0.93, 0.90)
    banda = w // 11
    a[:, :banda, :3] = (0.05, 0.18, 0.62)
    a[:, w - banda:, :3] = (0.05, 0.18, 0.62)
    a[:2, :, :3] = a[-2:, :, :3] = a[:, :2, :3] = a[:, -2:, :3] = 0.15
    sc = max(1, min((h - 10) // 7, (w - 2 * banda - 10) // (len(testo) * 6)))   # il testo sta tra le bande blu
    larg = len(testo) * 6 * sc
    x0 = banda + (w - 2 * banda - larg) // 2
    y0 = (h - 7 * sc) // 2
    for i, ch in enumerate(testo):
        g = _FONT.get(ch)
        if g is None:
            continue
        for r in range(7):
            for c in range(5):
                if g[r * 5 + c] == "1":
                    yy = h - 1 - (y0 + r * sc)
                    xx = x0 + i * 6 * sc + c * sc
                    a[yy - sc + 1: yy + 1, xx: xx + sc, :3] = 0.05
    return a


# ---- geometria -----------------------------------------------------------------------------------------
def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def unisci(objs, nome):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = nome
    o.data.name = nome
    return o


def applica_trasformazioni():
    """Toglie gerarchie e vuoti del glTF: restano mesh con le coordinate già applicate."""
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH":
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def semplifica(o, budget):
    """Decimate fino al budget di triangoli; poi spigoli vivi dove l'angolo supera 40°."""
    t = tris(o)
    if t <= budget:
        return
    mod = o.modifiers.new("dec", "DECIMATE")
    mod.ratio = max(0.05, budget / t)
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if o.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(40))


def rimappa_targa(o):
    """Ogni targa (isola staccata) prende tutta la texture: proiezione sul suo piano più largo."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.verify()
    bm.faces.ensure_lookup_table()
    visti, isole = set(), []
    for f0 in bm.faces:
        if f0.index in visti:
            continue
        isola, coda = [], [f0]
        visti.add(f0.index)
        while coda:
            f = coda.pop()
            isola.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in visti:
                        visti.add(g.index)
                        coda.append(g)
        isole.append(isola)

    # Nei modelli scaricati una targa è fatta di tanti pezzetti staccati: se ognuno prendesse tutta la texture
    # il numero si ripeterebbe. Pezzi a meno di 3 cm l'uno dall'altro sono la stessa targa.
    def scatola(isola):
        cs = [v.co for f in isola for v in f.verts]
        return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]

    gruppi = [[isola, *scatola(isola)] for isola in isole]
    unito = True
    while unito:
        unito = False
        for i in range(len(gruppi)):
            for j in range(i + 1, len(gruppi)):
                a, b = gruppi[i], gruppi[j]
                if all(a[1][k] - 0.03 <= b[2][k] and b[1][k] - 0.03 <= a[2][k] for k in range(3)):
                    a[0] = a[0] + b[0]
                    a[1] = [min(a[1][k], b[1][k]) for k in range(3)]
                    a[2] = [max(a[2][k], b[2][k]) for k in range(3)]
                    del gruppi[j]
                    unito = True
                    break
            if unito:
                break

    for isola, _lo, _hi in gruppi:
        vs = {v for f in isola for v in f.verts}
        xs = [v.co.x for v in vs]
        ys = [v.co.y for v in vs]
        zs = [v.co.z for v in vs]
        lato = (max(xs) - min(xs)) >= (max(ys) - min(ys))      # targa larga in X (davanti/dietro) o in Y
        a0, a1 = (min(xs), max(xs)) if lato else (min(ys), max(ys))
        z0, z1 = min(zs), max(zs)
        for f in isola:
            fuori = f.normal.y if lato else f.normal.x
            for l in f.loops:
                c = l.vert.co
                u = ((c.x if lato else c.y) - a0) / max(1e-6, a1 - a0)
                if fuori > 0:          # guardata dall'altra parte: si legge dritta lo stesso
                    u = 1 - u
                l[uv].uv = (u, (c.z - z0) / max(1e-6, z1 - z0))
    bm.to_mesh(o.data)
    bm.free()


def estrai_targhe(scocca, mat):
    """Per i modelli senza targa a parte (il furgone): il rettangolo piatto più avanti e più indietro della
    carrozzeria, in basso al centro, diventa l'oggetto Targhe con la targa disegnata."""
    me = scocca.data
    scelte = []
    for verso in (-1, 1):                               # -1 davanti (muso verso -Y), +1 dietro
        cand = [p for p in me.polygons
                if p.normal.y * verso > 0.97 and abs(p.center.x) < 0.45 and p.center.z < 1.0]
        if not cand:
            continue
        # un piano alla volta, dal più sporgente: il primo con le misure di una targa (il paraurti è troppo largo)
        for y0 in sorted({round(p.center.y, 2) for p in cand}, key=lambda y: -y * verso)[:6]:
            pezzi = [p for p in cand if abs(p.center.y - y0) < 0.012]
            xs = [me.vertices[i].co.x for p in pezzi for i in p.vertices]
            zs = [me.vertices[i].co.z for p in pezzi for i in p.vertices]
            larg, alt = max(xs) - min(xs), max(zs) - min(zs)
            if 0.3 < larg < 0.62 and 0.08 < alt < 0.22:
                scelte += [p.index for p in pezzi]
                break
    if not scelte:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    scocca.select_set(True)
    bpy.context.view_layer.objects.active = scocca
    for v in me.vertices:
        v.select = False
    for e in me.edges:
        e.select = False
    for p in me.polygons:
        p.select = p.index in scelte
        if p.select:
            for i in p.vertices:
                me.vertices[i].select = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    t = next(o for o in bpy.context.selected_objects if o is not scocca)
    t.name = t.data.name = "Targhe"
    t.data.materials.clear()
    t.data.materials.append(mat)
    for p in t.data.polygons:
        p.material_index = 0
    rimappa_targa(t)
    print(f"[esterno]   targa ricavata dalla carrozzeria ({len(scelte)} facce)")
    return t


# ---- livrea: fondo, tetto e pellicola con righe e scritte --------------------------------------------------
# Molti modelli usano lo stesso pezzo di texture per più parti (i due fianchi, kit e carrozzeria): disegnare le
# scritte nella texture della carrozzeria le farebbe comparire doppie, storte o a specchio. Per questo:
#   - fondo: tinta unita (materiale senza texture) o la texture del modello moltiplicata per "tinta";
#   - tetto: le facce in alto, rivolte in su, passano al materiale bianco_auto (pezzo di lamiera vero, bordi netti);
#   - righe e scritte: una "pellicola", copia dei triangoli della lamiera staccata di 3 mm, con UV sue e una texture
#     che ripete la lamiera e ci stampa sopra i disegni di Tools/genera_livree.py (100 px = 1 m).
def _carica(percorso):
    """PNG -> array RGBA (riga 0 = fondo)."""
    return pixel(bpy.data.images.load(percorso))


def _campiona(arr, u, v):
    h, w = arr.shape[:2]
    return arr[min(h - 1, max(0, int(v * h))), min(w - 1, max(0, int(u * w)))]


def tetto_bianco(finali, mat_vernice, alt, mat_tetto):
    for o in finali:
        me = o.data
        idx = [i for i, m in enumerate(me.materials) if m is mat_vernice]
        if not idx:
            continue
        me.materials.append(mat_tetto)
        k = len(me.materials) - 1
        for p in me.polygons:
            if p.material_index in idx and p.normal.z > 0.80 and p.center.z > alt * 0.84:
                p.material_index = k


def pellicola(finali, mat_vernice, liv, y0, nome_mat, base=None, fondo=(0.8, 0.8, 0.8), W=1024, H=512):
    """Pezzo 'Scritte' con fianco sinistro, fianco destro e cofano: ogni zona ha il suo riquadro nella texture,
    larga perché le scritte sono lunghe (fianchi: tutta la larghezza, un quarto dell'altezza ciascuno)."""
    zone = []                                   # (nome, disegno, riquadro UV u0,v0,u1,v1, prende(normale), a_metri(p))
    if liv.get("fianco"):
        sx = _carica(os.path.join(HERE, liv["fianco"]))
        dx = _carica(os.path.join(HERE, liv["fianco"].replace("_fianco.png", "_fianco_dx.png")))
        zone.append(("sx", sx, (0.0, 0.0, 1.0, 0.25), lambda n: n.x > 0.45,
                     lambda p, a=sx: ((p.y - y0) * 100, p.z * 100)))
        zone.append(("dx", dx, (0.0, 0.25, 1.0, 0.5), lambda n: n.x < -0.45,
                     lambda p, a=dx: (a.shape[1] - (p.y - y0) * 100, p.z * 100)))
    if liv.get("cofano"):
        cf = _carica(os.path.join(HERE, liv["cofano"]))
        zone.append(("cofano", cf, (0.0, 0.5, 1.0, 1.0), lambda n: n.z > 0.45,
                     lambda p: ((p.x + 1.0) * 100, (p.y - y0) * 100)))
    if not zone:
        return None
    # riquadro in pixel del disegno che ha qualcosa (con 6 cm di margine), per prendere solo i triangoli utili
    for i, (nome, arr, uvr, prende, a_metri) in enumerate(zone):
        ys_, xs_ = np.nonzero(arr[..., 3] > 0.02)
        zone[i] = (nome, arr, uvr, prende, a_metri, (xs_.min() - 6, ys_.min() - 6, xs_.max() + 6, ys_.max() + 6))

    bm = bmesh.new()
    uv_new = bm.loops.layers.uv.new("UVMap")
    lavoro = []
    for o in finali:
        me = o.data
        idx = {i for i, m in enumerate(me.materials) if m is mat_vernice}
        if not idx:
            continue
        me.calc_loop_triangles()
        uvl = me.uv_layers.active.data if me.uv_layers else None
        for lt in me.loop_triangles:
            if lt.material_index not in idx:
                continue
            n = lt.normal
            P = [o.matrix_world @ me.vertices[v].co for v in lt.vertices]
            for nome, arr, uvr, prende, a_metri, box in zone:
                if not prende(n):
                    continue
                D = [a_metri(p) for p in P]
                if max(d[0] for d in D) < box[0] or min(d[0] for d in D) > box[2] or \
                   max(d[1] for d in D) < box[1] or min(d[1] for d in D) > box[3]:
                    continue
                vs = [bm.verts.new(p + n * 0.003) for p in P]
                f = bm.faces.new(vs)
                nuove = []
                for l, d in zip(f.loops, D):
                    u = (min(box[2], max(box[0], d[0])) - box[0]) / (box[2] - box[0])
                    v = (min(box[3], max(box[1], d[1])) - box[1]) / (box[3] - box[1])
                    uv = (uvr[0] + u * (uvr[2] - uvr[0]), uvr[1] + v * (uvr[3] - uvr[1]))
                    l[uv_new].uv = uv
                    nuove.append(uv)
                vecchie = [uvl[l].uv.copy() for l in lt.loops] if uvl is not None else None
                lavoro.append((nuove, vecchie, D, arr))
                break
    if not lavoro:
        bm.free()
        return None
    tex = np.ones((H, W, 4), dtype=np.float32)
    tex[..., :3] = fondo
    for nuove, vecchie, D, arr in lavoro:
        xs = [u * W for u, v in nuove]
        ys = [v * H for u, v in nuove]
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-9:
            continue
        for yy in range(int(max(0, min(ys) - 1)), int(min(H - 1, max(ys) + 1)) + 1):
            for xx in range(int(max(0, min(xs) - 1)), int(min(W - 1, max(xs) + 1)) + 1):
                cx, cy = xx + 0.5, yy + 0.5
                b0 = ((ys[1] - ys[2]) * (cx - xs[2]) + (xs[2] - xs[1]) * (cy - ys[2])) / d
                b1 = ((ys[2] - ys[0]) * (cx - xs[2]) + (xs[0] - xs[2]) * (cy - ys[2])) / d
                b2 = 1 - b0 - b1
                if min(b0, b1, b2) < -0.05:
                    continue
                if base is not None and vecchie is not None:
                    uo = vecchie[0] * b0 + vecchie[1] * b1 + vecchie[2] * b2
                    col = _campiona(base, uo.x, uo.y)[:3].copy()
                else:
                    col = np.array(fondo, dtype=np.float32)
                x_ = int(D[0][0] * b0 + D[1][0] * b1 + D[2][0] * b2)
                y_ = int(D[0][1] * b0 + D[1][1] * b1 + D[2][1] * b2)
                if 0 <= x_ < arr.shape[1] and 0 <= y_ < arr.shape[0] and arr[y_, x_, 3] > 0.02:
                    a_ = arr[y_, x_, 3]
                    col = col * (1 - a_) + arr[y_, x_, :3] * a_
                tex[yy, xx, :3] = col
    me = bpy.data.meshes.new("Scritte")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(materiale(nome_mat + "_scritte", (1, 1, 1), salva_png("scritte_" + nome_mat, tex)))
    ob = bpy.data.objects.new("Scritte", me)
    bpy.context.scene.collection.objects.link(ob)
    finali.append(ob)
    return ob


def pulisci_scritte(arr, tieni):
    """Toglie la livrea dipinta nella texture del modello (bande colorate, scritte bianche): quei pixel
    prendono il grigio della lamiera, poi riportato a bianco. 'tieni' = rettangoli [u0, v0, u1, v1]
    (0..1, v dal basso) da non toccare, per esempio i dettagli di porte e interni."""
    rgb = arr[..., :3]
    sat = rgb.max(-1) - rgb.min(-1)
    lum = rgb.mean(-1)
    grigio = np.median(rgb[(sat < 0.05) & (lum > 0.6)], axis=0)
    via = (sat > 0.10) | (lum > grigio.mean() + 0.03)
    nucleo = via.copy()
    for dy in (-1, 0, 1):                                  # anche il bordo sfumato delle scritte
        for dx in (-1, 0, 1):
            via |= np.roll(np.roll(nucleo, dy, 0), dx, 1)
    h, w = via.shape
    for u0, v0, u1, v1 in (tieni if isinstance(tieni, list) else []):
        via[int(v0 * h):int(v1 * h), int(u0 * w):int(u1 * w)] = False
    out = arr.copy()
    out[via, :3] = grigio
    out[..., :3] = np.clip(out[..., :3] / grigio.max(), 0, 1)   # la lamiera torna bianca: il colore lo dà la tinta
    return out


def dipinto(finali, vern, liv, nome_id):
    """Livrea dipinta sopra le viste piatte del modello (fianco sinistro, destro, dall'alto: Nano Banana, poi
    ritagliate e rimesse a misura): ogni faccia di carrozzeria prende i colori dalla vista verso cui guarda,
    proiettata dritta; le facce che guardano avanti o indietro prendono il colore pieno 'retro'.
    Le viste stanno affiancate in una texture sola."""
    base = os.path.join(HERE, liv["dipinto"])
    viste = json.load(open(base + "_viste.json"))
    img = {v: _carica(f"{base}_{v}.png") for v in ("sinistra", "destra", "sopra")}
    hs, ws = img["sinistra"].shape[:2]
    ht, wt = img["sopra"].shape[:2]
    W, H = ws + wt + 16, max(2 * hs, ht)       # + una striscia del colore pieno, per muso e coda
    atlante = np.zeros((H, W, 4), dtype=np.float32)
    atlante[..., 3] = 1
    atlante[:, ws + wt:, :3] = liv.get("retro", (0.8, 0.8, 0.8))
    # _carica dà le righe dal fondo (come Blender): sinistra in basso, destra sopra, vista dall'alto a destra
    posto = {"sinistra": (0, 0), "destra": (0, hs), "sopra": (ws, 0)}
    for v, (x0, y0) in posto.items():
        a = img[v]
        atlante[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    passo = max(1, int(math.ceil(max(W, H) / 1024)))
    tex = salva_png(f"dipinto_{nome_id}", atlante[::passo, ::passo].copy())
    mat = materiale(liv["materiale"], (1, 1, 1), tex)

    def uv(v, p):
        vi = viste[v]
        k = vi["px_m"]
        if v == "sinistra":        # muso a sinistra: x cresce con Y
            x = (p.y - (vi["centro"][0] - vi["larg"] / 2)) * k
            y = (p.z - (vi["centro"][1] - vi["alt"] / 2)) * k
        elif v == "destra":        # muso a destra: x cresce con -Y
            x = ((vi["centro"][0] + vi["larg"] / 2) - p.y) * k
            y = (p.z - (vi["centro"][1] - vi["alt"] / 2)) * k
        else:                      # dall'alto, muso in basso: x cresce con X, y (dal fondo) cresce con Y
            x = (p.x - (vi["centro"][0] - vi["larg"] / 2)) * k
            y = (p.y - (vi["centro"][1] - vi["alt"] / 2)) * k
        x0, y0 = posto[v]
        hh, ww = img[v].shape[:2]
        x = min(max(x, 0.5), ww - 0.5)
        y = min(max(y, 0.5), hh - 0.5)
        return ((x0 + x) / W, (y0 + y) / H)

    for o in finali:
        if o.type != "MESH" or vern.name not in [m.name for m in o.data.materials if m]:
            continue
        me = o.data
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        uvl = me.uv_layers.active.data
        idx = [i for i, m in enumerate(me.materials) if m is vern]
        for poly in me.polygons:
            if poly.material_index not in idx:
                continue
            n = o.matrix_world.to_3x3() @ poly.normal
            if abs(n.y) > 0.7:                 # facce davanti e dietro: dalle viste uscirebbero a strisce
                for li in poly.loop_indices:
                    uvl[li].uv = ((W - 8) / W, 0.5)
                continue
            v = "sopra" if n.z > max(abs(n.x), 0.35) else ("sinistra" if n.x >= 0 else "destra")
            for li in poly.loop_indices:
                p = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
                uvl[li].uv = uv(v, p)
        for i in idx:
            me.materials[i] = mat


def taglia_dritto(bm, y_av, y_di, z_giu, z_su=None):
    """Taglia la mesh lungo i bordi dello sportello (due piani verticali e uno orizzontale), così le facce prese
    per centro hanno i bordi dritti e non a dente di sega."""
    piani = [((0, y_av, 0), (0, 1, 0)), ((0, y_di, 0), (0, 1, 0)), ((0, 0, z_giu), (0, 0, 1))]
    if z_su is not None:
        piani.append(((0, 0, z_su), (0, 0, 1)))
    for co, no in piani:
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=0.0005)


def stacca_scatola(o, lato, box):
    """Toglie da `o` le facce dentro la scatola {"x": da |x|, "y": [a, b], "z": [a, b]} dal lato dato e le ritorna come
    oggetto a sé (None se non ce ne sono): lo specchietto, che deve seguire lo sportello."""
    dentro = lambda c: c.x * lato > box["x"] and box["y"][0] < c.y < box["y"][1] and box["z"][0] < c.z < box["z"][1]
    pezzi = []
    for togli in (True, False):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        via = [f for f in bm.faces if dentro(f.calc_center_median()) != togli]
        if togli and len(via) == len(bm.faces):
            bm.free()
            return None
        bmesh.ops.delete(bm, geom=via, context="FACES")
        pezzi.append(bm)
    me = o.data.copy()
    pezzi[0].to_mesh(me)
    pezzi[1].to_mesh(o.data)
    o.matrix_world = Matrix()
    for bm in pezzi:
        bm.free()
    nuovo = bpy.data.objects.new("specchietto", me)
    bpy.context.scene.collection.objects.link(nuovo)
    return nuovo


def sportelli(finali, voce):
    """Ritaglia gli sportelli davanti (Porta0 sinistra = guidatore, Porta1 destra) dalla carrozzeria.
    Nei modelli della serie gli sportelli sono attaccati alla scocca, ma il vetro dello sportello è un pezzo a sé
    (Vetro_Lato0/1): da lì si ricava la sagoma. Davanti: lo spigolo basso del vetro; dietro: la fine del vetro;
    sotto: poco sotto il centro delle ruote; sopra: la cornice del finestrino. Le facce di fianco in quel
    riquadro diventano lo sportello, con una pannellatura interna scura spessa 4 cm e il perno sulla cerniera
    davanti; il vetro diventa figlio dello sportello e si apre con lui. 'sportelli': {"avanti": m, "dietro": m}
    sposta i tagli se servono ritocchi. Per le auto col montante davanti molto inclinato: "avanti_basso": m sposta
    il taglio davanti solo sotto il vetro (sportello a L, come quello vero); "sotto": quota del bordo basso;
    "specchietto": {"x": da |x|, "y": [a, b], "z": [a, b]} la scatola con lo specchietto, che va tutto con lo sportello;
    "verso": "su" per gli sportelli che si alzano ruotando in avanti (Lamborghina Diavulu);
    "isole": true porta con lo sportello anche i pezzi staccati che ci stanno sopra per intero (maniglia,
    listello, specchietto), invece delle sole facce girate di fianco."""
    scocca = next(o for o in finali if o.name == "Scocca")
    ruota = next(o for o in finali if o.name == "Ruota0")
    r = ruota.dimensions.z / 2
    ritocchi = voce.get("sportelli") if isinstance(voce.get("sportelli"), dict) else {}
    interno = materiale("interni_porta", (0.10, 0.10, 0.11))
    for vetro in [o for o in finali if o.name in ("Vetro_Lato0", "Vetro_Lato1")]:
        P = np.array([(vetro.matrix_world @ v.co)[:] for v in vetro.data.vertices])
        lato = 1 if P[:, 0].mean() > 0 else -1               # +X = sinistra (il muso guarda -Y)
        zb = P[:, 2].min()
        y_av = P[P[:, 2] < zb + 0.06][:, 1].min() + ritocchi.get("avanti", 0.0)
        y_basso = y_av + ritocchi.get("avanti_basso", 0.0)   # sotto il vetro (montante inclinato: sportello a L)
        y_di = P[:, 1].max() + 0.02 + ritocchi.get("dietro", 0.0)
        z_su = P[:, 2].max() + 0.035
        z_giu = ritocchi.get("sotto", r * 0.85)
        a_v, b_v = np.polyfit(P[:, 2], np.abs(P[:, 0]), 1)   # il vetro pende verso l'interno: |x| = a*z + b
        x_vetro = lambda z: a_v * z + b_v
        specchio = []
        if ritocchi.get("specchietto"):                        # tutto con lo sportello, mai tagliato a metà
            specchio = [stacca_scatola(o, lato, ritocchi["specchietto"]) for o in finali if o.name in ("Scocca", "DettagliScocca")]
        me = scocca.data
        bm = bmesh.new()
        bm.from_mesh(me)
        taglia_dritto(bm, y_av, y_di, z_giu, z_su)
        if y_basso != y_av:                                    # i due tagli in più della L (interi: un taglio fatto
            for co, no in (((0, y_basso, 0), (0, 1, 0)), ((0, 0, zb), (0, 0, 1))):   # solo in zona lascia punte)
                geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=0.0005)
        prese = []
        for f in bm.faces:
            c = f.calc_center_median()
            n = f.normal
            if not ((y_basso if c.z < zb else y_av) < c.y < y_di and z_giu < c.z < z_su) or c.x * lato <= 0:
                continue
            if c.z < zb:                                       # pannello: facce che guardano di fianco
                if n.x * lato > 0.25:
                    prese.append(f)
            elif abs(c.x) > x_vetro(c.z) - 0.03 and n.z < 0.9:  # cornice del finestrino, fuori dal vetro
                prese.append(f)
        if prese and ritocchi.get("isole"):                    # pezzi staccati tutti dentro lo sportello: interi
            gia, visti = set(prese), set()
            for f0 in bm.faces:
                if f0 in visti:
                    continue
                isola, pila = [], [f0]
                visti.add(f0)
                while pila:
                    f = pila.pop()
                    isola.append(f)
                    for v in f.verts:
                        for g in v.link_faces:
                            if g not in visti:
                                visti.add(g)
                                pila.append(g)
                if len(isola) < 600 and all(y_basso - 0.005 <= v.co.y <= y_di + 0.005 and z_giu <= v.co.z <= z_su
                                            and v.co.x * lato > x_vetro(zb) - 0.12 for f in isola for v in f.verts):
                    prese += [f for f in isola if f not in gia]
        if not prese:
            bm.free()
            continue
        nb = bmesh.new()
        mappa = {}
        uvs, uvd = bm.loops.layers.uv.active, None
        if uvs is not None:
            uvd = nb.loops.layers.uv.new("UVMap")
        for f in prese:
            vs = []
            for v in f.verts:
                if v not in mappa:
                    mappa[v] = nb.verts.new(v.co)
                vs.append(mappa[v])
            try:
                g = nb.faces.new(vs)
            except ValueError:
                continue
            g.material_index = f.material_index
            g.smooth = f.smooth
            if uvd is not None:
                for la, lb in zip(f.loops, g.loops):
                    lb[uvd].uv = la[uvs].uv
        bmesh.ops.delete(bm, geom=prese, context="FACES")
        bm.to_mesh(me)
        bm.free()
        # pannellatura interna: le stesse facce, girate e spostate verso l'interno
        n_mat = len(me.materials)
        dentro = [nb.faces.new([nb.verts.new(v.co - Vector((lato * 0.04, 0, 0))) for v in reversed(f.verts)])
                  for f in list(nb.faces)]
        for f in dentro:
            f.material_index = n_mat
        # il pannello della portiera dentro l'abitacolo (sta nel pezzo Interni) resterebbe lì a porta aperta
        interni = next((o for o in finali if o.name == "Interni"), None)
        if interni is not None:
            bi = bmesh.new()
            bi.from_mesh(interni.data)
            taglia_dritto(bi, y_basso, y_di, z_giu)
            via = []
            for f in bi.faces:
                c = f.calc_center_median()
                if y_basso < c.y < y_di and z_giu < c.z < zb + 0.05 and c.x * lato > x_vetro(zb) - 0.12 \
                        and f.calc_area() < 0.05:
                    via.append(f)
            if via:                     # via dall'abitacolo: lo copre la pannellatura scura dello sportello
                bmesh.ops.delete(bi, geom=via, context="FACES")
                bi.to_mesh(interni.data)
            bi.free()
        nome = "Porta0" if lato > 0 else "Porta1"
        pm = bpy.data.meshes.new(nome)
        nb.to_mesh(pm)
        nb.free()
        for m in me.materials:
            pm.materials.append(m)
        pm.materials.append(interno)
        porta = bpy.data.objects.new(nome, pm)
        bpy.context.scene.collection.objects.link(porta)
        xs = [v.co.x for v in pm.vertices]
        cerniera = Vector((max(xs) if lato > 0 else min(xs), y_basso + 0.01, (z_giu + zb) / 2))
        if any(specchio):
            porta = unisci([porta] + [o for o in specchio if o], nome)
            pm = porta.data
        pm.transform(Matrix.Translation(-cerniera))
        porta.location = cerniera
        bpy.context.view_layer.update()                       # la livrea dipinta legge matrix_world
        vetro.data.transform(vetro.matrix_world)              # il vetro nello spazio dello sportello, perno compreso
        vetro.data.transform(Matrix.Translation(-cerniera))
        vetro.matrix_world = Matrix()
        vetro.parent = porta
        vetro.matrix_parent_inverse = Matrix()
        vetro.location = (0, 0, 0)
        if ritocchi.get("verso") == "su":                     # segno per CarParts: lo sportello si alza invece di girare
            segno = bpy.data.objects.new(f"Verso_Su{0 if lato > 0 else 1}", None)
            bpy.context.scene.collection.objects.link(segno)
            segno.parent = porta
        finali.append(porta)
        print(f"[esterno] {nome}: {len(prese)} facce, da {y_basso:.2f} a {y_di:.2f} m, alto {z_giu:.2f}-{z_su:.2f}")


def sportelli_pronti(finali):
    """Sportelli che arrivano già staccati (Door_L / Door_R delle ricette d'officina): perno sulla cerniera davanti,
    vetro figlio dello sportello."""
    for i, nome in enumerate(("Porta0", "Porta1")):
        porta = next(o for o in finali if o.name == nome)
        vetro = next(o for o in finali if o.name == f"Vetro_Lato{i}")
        porta.data.transform(porta.matrix_world)
        porta.matrix_world = Matrix()
        P = np.array([v.co[:] for v in porta.data.vertices])
        lato = 1 if P[:, 0].mean() > 0 else -1
        y0 = P[:, 1].min()
        bordo = P[P[:, 1] < y0 + 0.02]
        cerniera = Vector((lato * np.abs(bordo[:, 0]).max(), y0 + 0.01, (bordo[:, 2].min() + bordo[:, 2].max()) / 2))
        porta.data.transform(Matrix.Translation(-cerniera))
        porta.location = cerniera
        vetro.data.transform(vetro.matrix_world)
        vetro.data.transform(Matrix.Translation(-cerniera))
        vetro.matrix_world = Matrix()
        vetro.parent = porta
        vetro.matrix_parent_inverse = Matrix()
        vetro.location = (0, 0, 0)
        bpy.context.view_layer.update()
        print(f"[esterno] {nome}: {tris(porta)} triangoli, cerniera a y {cerniera.y:.2f}, x {cerniera.x:.2f}")


FARO_ALZATO = 38       # gradi di apertura dei fari a scomparsa: come LampAngle in CarParts.cs


def fari_a_scomparsa(finali, voce):
    """Il pezzo "Faro" (coperchi dei fari a scomparsa) diviso in Faro0 (sinistra) e Faro1 (destra), col perno sul bordo
    dietro del coperchio: in gioco CarParts li alza quando si accendono le luci. Se il modello ha solo i coperchi, il
    campo "fari_scomparsa": {"luci": quante per lato, "ritaglio": [x0, y0, x1, y1] sulla texture delle luci da 2048,
    "alto": altezza della cassetta} aggiunge sotto la cassetta nera coi fari, girata in modo che guardi dritto avanti
    a coperchio alzato."""
    tutto = next((o for o in finali if o.name == "Faro"), None)
    if tutto is None:
        return
    opz = voce.get("fari_scomparsa")
    sn, cs = math.sin(math.radians(FARO_ALZATO)), math.cos(math.radians(FARO_ALZATO))
    tutto.data.transform(tutto.matrix_world)
    tutto.matrix_world = Matrix()
    finali.remove(tutto)
    for lato, nome in ((1, "Faro0"), (-1, "Faro1")):            # +X = sinistra (il muso guarda -Y)
        me = tutto.data.copy()
        me.name = nome
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * lato < 0], context="FACES")
        P = np.array([v.co[:] for v in bm.verts])
        x0, x1, y0, y1 = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()
        z_di = P[P[:, 1] > y1 - 0.015][:, 2].max()
        if opz:
            uvl = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
            nero, luce = len(me.materials), len(me.materials) + 1
            me.materials.append(materiale("plastica_fessura", (0.035, 0.035, 0.04)))
            me.materials.append(next(m for o in finali if o.type == "MESH" for m in o.data.materials
                                     if m and re.fullmatch(r"fanale(_\d+)?(\.\d+)?", m.name)
                                     and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)))
            alto = opz.get("alto", 0.15)
            z_av = P[P[:, 1] < y0 + 0.03][:, 2].min()
            a, b = x0 + 0.02, x1 - 0.02
            p0 = Vector((0, y0 + 0.03, z_av - 0.004))
            giu = Vector((0, sn, -cs))                           # lungo la faccia davanti, verso il basso
            fuori = Vector((0, -cs, -sn))                        # dove guarda la faccia
            sez = [p0, p0 + giu * alto, Vector((0, y1 - 0.012, z_di - 0.07)), Vector((0, y1 - 0.012, z_di - 0.014))]
            va, vb = ([bm.verts.new((x, q.y, q.z)) for q in sez] for x in (a, b))
            nuove = [bm.faces.new((va[i], vb[i], vb[(i + 1) % 4], va[(i + 1) % 4])) for i in range(4)]
            nuove += [bm.faces.new(va), bm.faces.new(vb)]
            bmesh.ops.recalc_face_normals(bm, faces=nuove)
            for f in nuove:
                f.material_index = nero
            u0, v0, u1, v1 = (q / 2048 for q in opz["ritaglio"])
            n = opz.get("luci", 1)
            passo = (b - a - 0.012) / n
            for i in range(n):
                xa, xb = a + 0.012 + i * passo, a + (i + 1) * passo
                q = [Vector((x, 0, 0)) + p0 + giu * t + fuori * 0.004 for x, t in
                     ((xa, 0.014), (xb, 0.014), (xb, min(alto, 0.115)), (xa, min(alto, 0.115)))]
                f = bm.faces.new([bm.verts.new(c) for c in q])
                f.normal_update()
                for l, uv in zip(f.loops, ((u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1))):
                    l[uvl].uv = uv
                if f.normal.dot(fuori) < 0:
                    f.normal_flip()
                f.material_index = luce
        bm.to_mesh(me)
        bm.free()
        perno = Vector(((x0 + x1) / 2, y1, z_di - 0.006))
        me.transform(Matrix.Translation(-perno))
        o = bpy.data.objects.new(nome, me)
        o.location = perno
        bpy.context.scene.collection.objects.link(o)
        finali.append(o)
        print(f"[esterno] {nome}: {tris(o)} triangoli, perno a y {perno.y:.2f}, z {perno.z:.2f}")
    bpy.data.objects.remove(tutto, do_unlink=True)
    bpy.context.view_layer.update()


def fessure(objs, larga=0.007):
    """Linea scura (fessura) lungo il bordo esterno di ogni sportello: segue lo sportello quando si apre."""
    mat = materiale("plastica_fessura", (0.035, 0.035, 0.04))
    for o in [o for o in objs if o.name.startswith("Porta")]:
        me = o.data
        lato = 1.0 if o.location.x > 0 else -1.0
        nomi = [m.name.split(".")[0] if m else "" for m in me.materials]
        pelle = [p for p in me.polygons if nomi[p.material_index] == "vernice" and p.normal.x * lato > 0.6]
        if not pelle:
            continue
        conta = {}
        for p in pelle:
            for e in p.edge_keys:
                conta.setdefault(e, []).append(p)
        # solo i bordi veri dello sportello (dove è stato tagliato), non quelli fra la pelle e un solco o un
        # listello di un altro materiale
        # (per posizione: il glTF divide i vertici dove cambia il materiale)
        def chiave(e):
            return frozenset(tuple(round(c, 4) for c in me.vertices[i].co) for i in e)
        tutte = {}
        for p in me.polygons:
            for e in p.edge_keys:
                k = chiave(e)
                tutte[k] = tutte.get(k, 0) + 1
        conta = {e: ps for e, ps in conta.items() if tutte[chiave(e)] == 1}
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        if mat.name not in [m.name for m in me.materials]:
            me.materials.append(mat)
        mi = [m.name for m in me.materials].index(mat.name)
        for (a, b), ps in conta.items():
            if len(ps) != 1:
                continue
            p = ps[0]
            va, vb = me.vertices[a].co, me.vertices[b].co
            n = p.normal
            dentro = n.cross(vb - va)        # perpendicolare al bordo, sul piano della faccia
            if dentro.length < 1e-6:
                continue
            if dentro.dot(p.center - (va + vb) / 2) < 0:
                dentro = -dentro
            dentro = dentro.normalized() * larga
            su = n * 0.0025
            q = [bm.verts.new(v) for v in (va + su, vb + su, vb + su + dentro, va + su + dentro)]
            f = bm.faces.new(q)
            f.material_index = mi
            if f.normal.dot(n) < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()


def applica_livrea(finali, vern, liv, y0, alt, nome_id):
    if liv.get("dipinto"):
        return dipinto(finali, vern, liv, nome_id)
    base = None
    tinta = np.array(liv.get("tinta", (1, 1, 1)), dtype=np.float32)
    if liv.get("fondo") is not None:
        nuovo = materiale(liv["materiale"], tuple(liv["fondo"]))
        fondo = tuple(liv["fondo"])
    else:
        img = immagine_src(vern)
        if img is not None:
            base = pixel(img).copy()
            if liv.get("pulisci"):
                base = pulisci_scritte(base, liv["pulisci"])
            base[..., :3] = np.clip(base[..., :3] * tinta, 0, 1)
            nuovo = materiale(liv["materiale"], (1, 1, 1), salva_png(f"livrea_{nome_id}", base))
        else:
            nuovo = materiale(liv["materiale"], tuple(tinta))
        fondo = tuple(float(c) for c in tinta)
    if liv.get("tetto") is not None:
        tetto_bianco(finali, vern, alt, materiale("bianco_auto", tuple(liv["tetto"])))
    pellicola(finali, vern, liv, y0, liv["materiale"], base=base, fondo=fondo)
    for o in finali:
        for slot in o.material_slots:
            if slot.material is vern:
                slot.material = nuovo


def barra_scaricata(finali, y_centro, z_tetto, larghezza):
    """Lampeggiante moderno basso (modello CC-BY di Soldier73s, zip in veicoli_esterni/lampeggiante_lowpoly.zip):
    base scura, vetro chiaro al centro, le due estremità diventano calotte blu (LenteSx, LenteDx) che il gioco
    fa lampeggiare. Lungo il 62% della larghezza dell'auto."""
    cartella = tempfile.mkdtemp(prefix="lampeggiante_")
    with zipfile.ZipFile(os.path.join(SORGENTI, "lampeggiante_lowpoly.zip")) as z:
        z.extractall(cartella)
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(cartella, "scene.gltf"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    bpy.ops.object.select_all(action="DESELECT")
    for o in nuovi:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in nuovi if o.type == "MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mesh = [o for o in nuovi if o.type == "MESH"]
    for o in nuovi:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    pts = np.array([(o.matrix_world @ v.co)[:] for o in mesh for v in o.data.vertices])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    k = larghezza * 0.62 / (hi[0] - lo[0])
    m = Matrix.Translation((0, y_centro, z_tetto - 0.005)) @ Matrix.Scale(k, 4) @ \
        Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    for o in mesh:
        o.data.transform(m)
        o.matrix_world = Matrix()
    mat_base = materiale("plastica", (0.07, 0.07, 0.08))
    mat_vetro = materiale("cromo_lampeggiante", (0.82, 0.84, 0.86))
    blu = materiale("luce_blu", COLORI["luce_blu"])
    mezzo = (hi[0] - lo[0]) / 2 * k * 0.52          # oltre questa distanza dal centro: calotta blu
    lenti = {"LenteSx": [], "LenteDx": []}
    base_pezzi = []
    for o in mesh:
        nome_src = o.data.materials[0].name if o.data.materials else ""
        if re.search(r"mdst", nome_src):                      # luci interne: non servono
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if re.search(r"preto", nome_src):                     # base nera e piedini
            o.data.materials.clear(); o.data.materials.append(mat_base)
            base_pezzi.append(o)
            continue
        # vetri: le facce alle estremità vanno nelle due calotte, il resto è il vetro chiaro del centro
        bm = bmesh.new(); bm.from_mesh(o.data)
        for lato, segno in (("LenteSx", 1), ("LenteDx", -1)):
            bm2 = bm.copy()
            via = [f for f in bm2.faces if not (f.calc_center_median().x * segno > mezzo)]
            bmesh.ops.delete(bm2, geom=via, context="FACES")
            if bm2.faces:
                me = bpy.data.meshes.new(lato); bm2.to_mesh(me)
                me.materials.append(blu)
                ob = bpy.data.objects.new(lato, me); bpy.context.scene.collection.objects.link(ob)
                lenti[lato].append(ob)
            bm2.free()
        via = [f for f in bm.faces if abs(f.calc_center_median().x) > mezzo]
        bmesh.ops.delete(bm, geom=via, context="FACES")
        bm.to_mesh(o.data); bm.free()
        o.data.materials.clear(); o.data.materials.append(mat_vetro)
        base_pezzi.append(o)
    base = unisci(base_pezzi, "Mod_Lampeggiante")
    for lato, pezzi in lenti.items():
        lente = unisci(pezzi, lato)
        lente.parent = base
    finali.append(base)


def barra_blu(finali, y_centro, z_tetto):
    """Lampeggiante dei carabinieri come quelli veri: base sottile con gli spigoli arrotondati e due calotte blu.
    Le calotte sono pezzi a sé (LenteSx, LenteDx, figli di Mod_Lampeggiante): in inseguimento il gioco
    (Core/WantedSystem.cs, CarabinieriLightbar) le fa lampeggiare una per volta."""
    z = z_tetto - 0.005
    centro = Vector((0, y_centro, z))

    def oggetto(nome, bm, mat):
        me = bpy.data.meshes.new(nome)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        ob = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.02, v.co.y * 0.22, v.co.z * 0.05 + 0.025))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.018, segments=2, affect="EDGES")
    base = oggetto("Mod_Lampeggiante", bm, materiale("plastica", (0.07, 0.07, 0.08)))
    base.location = centro
    blu = materiale("luce_blu", COLORI["luce_blu"])
    for nome, x in (("LenteSx", 0.25), ("LenteDx", -0.25)):      # sinistra = +X (il muso guarda -Y)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS")
        for v in bm.verts:
            v.co = Vector((v.co.x * 0.23, v.co.y * 0.095, v.co.z * 0.075))
        lente = oggetto(nome, bm, blu)
        lente.location = Vector((x, 0, 0.045))
        lente.parent = base
    finali.append(base)


def insegna_taxi(finali, y_centro, z_tetto, disegno):
    """Insegna TAXI sul tetto: scatoletta 0,50 x 0,13 m alta 0,13, con la scritta davanti e dietro
    (dritta da tutte e due le parti) e il resto giallo chiaro. Pezzo Mod_Insegna (materiale fanale_taxi)."""
    img = bpy.data.images.load(os.path.join(HERE, disegno))
    mat = materiale("fanale_taxi", (1, 1, 1), img)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.50, v.co.y * (0.13 if v.co.z < 0 else 0.09), (v.co.z + 0.5) * 0.13))
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            x, z = l.vert.co.x, l.vert.co.z
            if abs(n.y) > 0.5:                     # davanti (-Y) e dietro (+Y): la scritta, dritta per chi guarda
                u = (x / 0.50 + 0.5) if n.y < 0 else (0.5 - x / 0.50)
                l[uv].uv = (u, z / 0.13)
            else:                                   # fianchi e sopra: un angolo giallo senza scritta
                l[uv].uv = (0.02, 0.05)
    me = bpy.data.meshes.new("Mod_Insegna")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new("Mod_Insegna", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector((0, y_centro, z_tetto - 0.01))
    finali.append(ob)


# ---- un modello --------------------------------------------------------------------------------------
def muso_dai_nomi(objs):
    """Se il JSON non dice dov'è il muso: lo dicono le ruote chiamate FL/FR (davanti) e RL/RR (dietro)."""
    d, r = [], []
    for o in objs:
        m = RUOTA.search(o.name)
        if m and m.group(1).upper() in ("FL", "FR", "RL", "RR"):
            c = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / max(1, len(o.data.vertices))
            (d if m.group(1).upper()[0] == "F" else r).append(c)
    if not d or not r:
        raise RuntimeError("non so dov'è il muso: scrivi \"muso\" nel JSON")
    v = sum(d, Vector()) / len(d) - sum(r, Vector()) / len(r)
    if abs(v.x) > abs(v.y):
        return "+X" if v.x > 0 else "-X"
    return "+Y" if v.y > 0 else "-Y"


def ruote_da_isole(objs):
    """Moto e scooter: le ruote sono pezzi staccati dentro un'unica mesh. Divido le isole, trovo le due
    gomme che toccano terra (le più grandi in basso, una davanti e una dietro) e segno con "ruota_moto"
    tutte le isole che stanno dentro la loro sfera (gomma, cerchio, mozzo)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    isole = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    info = []
    for o in isole:
        p = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
        lo, hi = p.min(axis=0), p.max(axis=0)
        info.append((o, lo, hi, (lo + hi) / 2))
    zmin = min(i[1][2] for i in info)
    # gomma: tocca terra ed è alta come larga in Y (un disco visto di lato)
    gomme = [i for i in info if i[1][2] < zmin + 0.04 and (i[2][2] - i[1][2]) > 0.25
             and abs((i[2][2] - i[1][2]) - (i[2][1] - i[1][1])) < 0.08]
    gomme.sort(key=lambda i: -(i[2][2] - i[1][2]))
    scelte = []
    for g in gomme:
        if all(abs(g[3][1] - s[3][1]) > 0.5 for s in scelte):
            scelte.append(g)
        if len(scelte) == 2:
            break
    if len(scelte) != 2:
        raise RuntimeError(f"scooter: trovate {len(scelte)} gomme a terra invece di 2")
    # il gioco tiene le ruote delle moto sull'asse (Car.cs): raddrizzo il modello sulla linea fra le due gomme
    a, b = sorted((g[3] for g in scelte), key=lambda c: c[1])
    ang = math.atan2(b[0] - a[0], b[1] - a[1])
    m = Matrix.Translation((-(a[0] + b[0]) / 2, 0, 0)) @ Matrix.Rotation(ang, 4, "Z")
    for o in isole:
        o.data.transform(m)
        o.data.update()
    info = []
    for o in isole:
        p = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
        lo, hi = p.min(axis=0), p.max(axis=0)
        info.append((o, lo, hi, (lo + hi) / 2))
    scelte = [next(i for i in info if i[0] is g[0]) for g in scelte]
    for k, g in enumerate(sorted(scelte, key=lambda g: g[3][1])):   # muso già verso -Y: davanti = Y più basso
        r = (g[2][2] - g[1][2]) / 2 * 1.05
        for o, lo, hi, c in info:
            if np.all(lo >= g[3] - r) and np.all(hi <= g[3] + r):
                o["ruota_moto"] = "F" if k == 0 else "R"
                o["centro_ruota"] = [float(x) for x in g[3]]      # il perno è il centro della gomma
    # il cavalletto abbassato (pezzi bassi che toccano terra, non ruote): in moto si guida col cavalletto su
    for o, lo, hi, c in info:
        if "ruota_moto" not in o and lo[2] < zmin + 0.012 and hi[2] < 0.35:
            print("[esterno] tolgo il cavalletto:", o.name)
            isole.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
    return isole


def costruisci(voce):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    zpath = os.path.join(SORGENTI, voce["zip"])
    cartella = tempfile.mkdtemp(prefix="sketchfab_")
    with zipfile.ZipFile(zpath) as z:
        z.extractall(cartella)
    bpy.ops.import_scene.gltf(filepath=os.path.join(cartella, "scene.gltf"))
    applica_trasformazioni()

    # orientamento: muso verso -Y; poi misura vera e ruote a terra
    objs = []
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        if voce.get("togli") and (re.search(voce["togli"], o.name, re.I) or
                                  any(m and re.search(voce["togli"], m.name, re.I) for m in o.data.materials)):
            bpy.data.objects.remove(o, do_unlink=True)        # pezzi da togliere: prima di misurare
        else:
            objs.append(o)
    rot = {"+X": -math.pi / 2, "-X": math.pi / 2, "+Y": math.pi, "-Y": 0.0}[voce.get("muso") or muso_dai_nomi(objs)]
    for o in objs:
        o.data.transform(Matrix.Rotation(rot, 4, "Z"))
    pts = np.array([v.co[:] for o in objs for v in o.data.vertices])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    k = voce["lunghezza"] / (hi[1] - lo[1])
    centro = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    for o in objs:
        o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-centro))
        o.data.update()

    # materiali del gioco al posto di quelli del modello
    cache = {}
    def mat_gioco(src, forzato, con_texture=False):
        nome, tiene = (forzato, con_texture) if forzato else materiale_gioco(src.name if src else "")
        for pat, nuovo in voce.get("materiali", {}).items():      # nomi decisi per questo modello
            if src is not None and re.search(pat, src.name, re.I):
                nome, tiene = nuovo, True
        img = immagine_src(src) if tiene else None
        if nome == "vernice" and voce.get("vernice"):
            img = bpy.data.images.load(os.path.join(cartella, voce["vernice"]))
        if nome == "targa":
            img = cache.get("_targa_img")
            if img is None:
                img = cache["_targa_img"] = salva_png(f"targa_{voce['id']}", targa_italiana(voce.get("targa", "LE" + voce["id"][-3:] + "GT")))
        chiave = (nome, img.name if img else None)
        if chiave not in cache:
            ridotta = img
            if img is not None and nome != "targa":
                px = riduci(pixel(img), voce.get("texture_px", TEX_PX))
                if nome == "plastica_sotto":      # la texture delle fessure (GenMaskTrim) ha l'alfa quasi a zero:
                    px[..., 3] = 1.0              # con quello i pezzi neri uscirebbero trasparenti
                ridotta = salva_png(f"{voce['id']}_{nome}_{len(cache)}", px)
            colore = (1, 1, 1) if ridotta is not None else COLORI.get(nome, colore_src(src) if src else (0.5, 0.5, 0.5))
            nome_m = nome if not any(k[0] == nome for k in cache if isinstance(k, tuple)) else f"{nome}_{len(cache)}"
            cache[chiave] = materiale(nome_m, colore, ridotta)
        return cache[chiave]

    if voce.get("ruote") == 2:
        objs = ruote_da_isole(objs)
    gruppi, ruote = {}, {}
    for o in objs:
        m = RUOTA.search(o.name)
        if o.get("ruota_moto"):
            pezzo, forzato = "Ruota:" + o["ruota_moto"], None
        elif m and "steering" not in o.name.lower() and "caliper" not in o.name.lower():
            pezzo, forzato = "Ruota:" + m.group(1).upper(), None
        else:
            pezzo, forzato = regola(o.name)
        proprio = next((v for pat, v in voce.get("pezzi", {}).items() if re.search(pat, o.name, re.I)), None)
        if proprio:                                 # vetrini di fari e fanali col disegno nella loro texture
            pezzo, forzato = proprio
        if pezzo is None:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        for i, slot in enumerate(o.material_slots):
            slot.material = mat_gioco(slot.material, forzato, bool(proprio))
        gruppi.setdefault(pezzo, []).append(o)

    # ruote: i pezzi si raggruppano per posizione (non per nome: c'è chi chiama due ruote "RL"),
    # poi chi è davanti (Y più basso) e a sinistra (X più alto, il muso guarda -Y)
    pezzi_ruota = [o for kk in [k for k in gruppi if k.startswith("Ruota:")] for o in gruppi.pop(kk)]
    mucchi = []
    for o in pezzi_ruota:
        p = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
        c = (p.min(axis=0) + p.max(axis=0)) / 2
        for mu in mucchi:
            if np.linalg.norm(mu[0] - c) < 0.25:
                mu[1].append(o)
                break
        else:
            mucchi.append([c, [o]])
    attese = voce.get("ruote", 4)
    if len(mucchi) != attese:
        raise RuntimeError(f"{voce['id']}: trovate {len(mucchi)} ruote invece di {attese}")
    nomi = {}
    ordinate = sorted(range(len(mucchi)), key=lambda i: mucchi[i][0][1])
    if attese == 2:              # scooter: davanti Ruota0, dietro Ruota2; Ruota1 e Ruota3 sono vuoti nello stesso posto
        coppie = ((ordinate[:1], 0), (ordinate[1:], 2))
    elif attese == 3:            # Ape: davanti Ruota0 (Ruota1 è un vuoto nello stesso posto), dietro Ruota2 e Ruota3
        coppie = ((ordinate[:1], 0), (ordinate[1:], 2))
    else:
        coppie = ((ordinate[:2], 0), (ordinate[2:], 2))
    for coppia, base in coppie:
        for j, i in enumerate(sorted(coppia, key=lambda i: -mucchi[i][0][0])):
            gruppi[f"Ruota{base + j}"] = mucchi[i][1]

    finali = []
    for pezzo, lista in gruppi.items():
        nome = nomi.get(pezzo, pezzo)
        centro = next((list(x["centro_ruota"]) for x in lista if "centro_ruota" in x), None)
        # il guscio interno dei mezzi d'officina (Interior_Shell) sta a 2,5 cm dalla lamiera: semplificato la buca
        gusci = [x for x in lista if re.search(r"interior_shell", x.name, re.I)] if pezzo == "Interni" else []
        resto = [x for x in lista if x not in gusci]
        o = unisci(resto or gusci, nome)
        if resto:
            semplifica(o, {**BUDGET, **voce.get("budget", {})}.get("Ruota" if nome.startswith("Ruota") else nome, 10 ** 6))
            if gusci:
                o = unisci([o] + gusci, nome)
        finali.append(o)
        if nome.startswith("Ruota"):
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            if centro is not None:
                bpy.context.scene.cursor.location = centro
                bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
            else:
                bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
        if nome == "Targhe":
            rimappa_targa(o)

    if attese in (2, 3):         # Car vuole 4 ruote: quelle che mancano sono punti vuoti sugli stessi centri
        for vera, vuota in (("Ruota0", "Ruota1"), ("Ruota2", "Ruota3"))[:4 - attese]:
            src = next(o for o in finali if o.name == vera)
            e = bpy.data.objects.new(vuota, None)
            e.location = src.location
            bpy.context.scene.collection.objects.link(e)
            finali.append(e)

    scocca = next(o for o in finali if o.name == "Scocca")
    if not any(o.name == "Targhe" for o in finali):
        t = estrai_targhe(scocca, mat_gioco(None, "targa"))
        if t is not None:
            finali.append(t)
    mesh = [o for o in finali if o.type == "MESH"]
    zs = [v.co.z for v in scocca.data.vertices]
    alt = max(zs)
    y0 = min(min((o.matrix_world @ Vector(c)).y for c in o.bound_box) for o in mesh)
    dim = (voce["lunghezza"], max(o.dimensions.x for o in mesh), alt)
    fari_a_scomparsa(finali, voce)
    mesh = [o for o in finali if o.type == "MESH"]
    if any(o.name == "Porta0" for o in finali):
        sportelli_pronti(finali)
    elif voce.get("sportelli"):
        sportelli(finali, voce)
        mesh = [o for o in finali if o.type == "MESH"]
        if voce.get("fessure"):
            fessure(finali)
    liv = voce.get("livrea")
    if liv:
        vern = next((m for o in mesh for m in o.data.materials if m and m.name.startswith("vernice")), None)
        if vern is not None:
            applica_livrea(mesh, vern, liv, y0, alt, voce["id"])
            finali += [o for o in mesh if o not in finali]       # la pellicola con le scritte
    tetto = [v.co for v in scocca.data.vertices if v.co.z > alt - 0.06]
    if voce.get("barra_blu"):
        barra_scaricata(finali, sum(c.y for c in tetto) / len(tetto), alt, dim[1])
    if voce.get("insegna_taxi"):
        insegna_taxi(finali, sum(c.y for c in tetto) / len(tetto), alt, voce["insegna_taxi"])

    totale = sum(tris(o) for o in finali if o.type == "MESH")
    print(f"[esterno] {voce['id']} {voce['nome']}: {len(finali)} pezzi, {totale} triangoli, "
          f"{dim[0]:.2f} x {dim[1]:.2f} x {dim[2]:.2f} m")
    return finali


def esponente_colori(e):
    """Colori piatti dei materiali elevati a 'e'. Unity (spazio Gamma) legge i numeri dell'FBX così come sono: nel file
    vanno in sRGB, se no in gioco escono scuri (il blu dei carabinieri diventava nero)."""
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.use_nodes else []):
            if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
                c = n.inputs["Base Color"].default_value
                n.inputs["Base Color"].default_value = (*(x ** e for x in c[:3]), 1.0)


def esporta(nome, objs):
    esponente_colori(1 / 2.2)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive:      # le lenti del lampeggiante
            c.select_set(True)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, nome + ".fbx"),
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        add_leaf_bones=False,
        bake_anim=False,
        mesh_smooth_type="EDGE",
        path_mode="COPY",
        embed_textures=True,
    )


# ---- anteprima --------------------------------------------------------------------------------------
def anteprima(ids, out):
    """Tutti gli FBX in fila, sole e ombre (EEVEE), vista 3/4 dal davanti e dal dietro."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    passo = 5.6
    per_riga = 8                    # 4 mezzi per riga (davanti e dietro); le righe dopo stanno più indietro
    dy = 9.2                        # 9,2 m in profondità = 4,6 m più in alto nell'immagine
    n = 0
    for mid in ids:
        for rot in (math.radians(-35), math.radians(180 + 35)):   # davanti e dietro, di tre quarti
            prima = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, mid + ".fbx"))
            perno = bpy.data.objects.new(f"p{n}", None)
            sc.collection.objects.link(perno)
            for o in bpy.data.objects:
                if o not in prima and o.parent is None and o is not perno:
                    o.parent = perno
            perno.location = ((n % per_riga) * passo, (n // per_riga) * dy, 0)
            perno.rotation_euler = (0, 0, rot)
            n += 1
    esponente_colori(2.2)
    cols, righe = min(n, per_riga), (n + per_riga - 1) // per_riga
    bpy.ops.mesh.primitive_plane_add(size=400, location=((cols - 1) * passo / 2, 0, 0))
    terra = bpy.context.object
    tm = bpy.data.materials.new("asfalto")
    tm.diffuse_color = (0.35, 0.35, 0.36, 1)
    tm.use_nodes = True
    tm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.30, 0.31, 1)
    terra.data.materials.append(tm)
    sole = bpy.data.lights.new("sole", "SUN")
    sole.energy = 3.2
    so = bpy.data.objects.new("sole", sole)
    so.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(so)
    w = bpy.data.worlds.new("cielo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.72, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = w
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = cols * passo
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    co.location = ((cols - 1) * passo / 2, -20 + (righe - 1) * dy / 2, 12.3)
    co.rotation_euler = (math.radians(60), 0, 0)
    sc.camera = co
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    sc.render.resolution_x = 420 * cols
    sc.render.resolution_y = int(420 * 4.6 / passo) * righe
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("[esterno] anteprima:", out)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    voci = {v["id"]: v for v in CFG["modelli"]}
    if args[:1] == ["anteprima"]:
        anteprima(args[1:] or list(voci), os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_esterni.png"))
    else:
        for mid in args or voci:
            objs = costruisci(voci[mid])
            esporta(mid, objs)
