"""Officina: attrezzi per fare veicoli NOSTRI nello stesso formato dei modelli "Low poly model" della serie
Sketchfab (Daniel Zhabotinsky), così passano dallo stesso convertitore (Modelli/veicoli_esterni.py) e
escono identici agli altri: stessi nomi dei pezzi, stesse texture comuni del "Low Poly Car material System"
(Modelli/veicoli_esterni/low_poly_car_material_system.zip), stessi sportelli, targa, ruote e budget.

Una ricetta (es. Modelli/officina/ape50.py) chiama questi attrezzi e alla fine `esporta_zip`: lo zip va in
Modelli/veicoli_esterni/ e la sua voce in Modelli/veicoli_esterni.json, come un modello scaricato.

Convenzioni (come i modelli della serie dopo il convertitore): metri veri, muso verso -Y, sinistra = +X,
terra a z = 0. Nomi dei pezzi che il convertitore riconosce (vedi REGOLE in veicoli_esterni.py):
  Body (carrozzeria, materiale *_Bodymat), Glass_Driver / Glass_Passanger (vetri degli sportelli: si
  aprono con loro; la portiera resta attaccata al Body col suo solco, la taglia Modelli/sportelli.py), Windshield, Glass_Rear, Headlights, Blinkers, Taillights, Numberplate_*,
  Interior*, Bottom*/Suspension*, *Trim* (guarnizioni), Wheel_FL/FR/RL/RR.

Uso: blender -b --python Modelli/officina/<ricetta>.py
"""
import json
import math
import os
import shutil
import sys
import tempfile
import zipfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
MODELLI = os.path.dirname(QUI)
SORGENTI = os.path.join(MODELLI, "veicoli_esterni")
MATSYS = os.path.join(SORGENTI, "low_poly_car_material_system.zip")

# Pezzi della texture comune UCB_Lights_and_Glass (2048 px; pixel x0, y0, x1, y1 contati dall'alto a sinistra)
LUCI = {
    "faro_tondo": (1262, 22, 1496, 256),
    "freccia_tonda": (1493, 19, 1561, 87),
    "fanale_rosso_tondo": (1036, 236, 1180, 380),
    "fanale_rettangolare": (1752, 18, 2018, 133),     # rosso + arancio, da camion
    "retromarcia": (1752, 140, 2018, 200),
    "fanale_quadro": (1040, 620, 1196, 800),          # arancio sopra, rosso sotto (berline anni '80)
    "freccia_arancio": (1530, 850, 1750, 1010),
    "fendinebbia": (1240, 1500, 1440, 1590),          # vetro chiaro rigato
    "faro_rettangolare": (1440, 344, 1786, 464),      # faro largo rigato (utilitarie anni '80 e '90)
    "freccia_ambra": (1066, 866, 1234, 990),          # arancio pieno, accanto al faro
}
UV_NERO_LUCI = (0.635, 0.121)  # punto nero della stessa texture: bordi e fianchi dei fari


# ---- scena e materiali della serie ------------------------------------------------------------------------
class Officina:
    def __init__(self, nome):
        self.nome = nome
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.dir = tempfile.mkdtemp(prefix="officina_")
        with zipfile.ZipFile(MATSYS) as z:
            z.extractall(self.dir)
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(self.dir, "scene.gltf"))
        bpy.context.view_layer.update()
        self._raccolta = [o for o in bpy.data.objects if o not in prima]
        self.mat = {m.name: m for m in bpy.data.materials}
        corpo = bpy.data.materials.new(f"{nome}_Bodymat")       # vernice: bianca, la colora il gioco
        corpo.use_nodes = True
        corpo.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
        self.mat["corpo"] = corpo
        luci = self.mat["UCB_Lights_and_Glass"].copy()          # copia col nome giusto: il convertitore la fa
        luci.name = f"{nome}_Lights"                            # diventare "fanale" con la texture
        self.mat["luci"] = luci
        cromo = bpy.data.materials.new(f"{nome}_Chrome")        # "chrome" nel nome: il convertitore lo fa cromo
        cromo.use_nodes = True
        bsdf = cromo.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.75, 0.76, 0.78, 1)
        bsdf.inputs["Metallic"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.25
        self.mat["cromo"] = cromo
        scuro = self.mat["UCB_GenMaskTrim"]                     # nella serie è una maschera quasi trasparente; il
        for l in list(scuro.node_tree.links):                   # convertitore la fa plastica scura piena: piena
            if l.to_socket.name == "Alpha":                     # anche qui, se no nei render di prova i pezzi
                scuro.node_tree.links.remove(l)                 # scuri a parte (listelli, paraspruzzi) spariscono
        scuro.blend_method = "OPAQUE"
        self.pezzi = []

    def m(self, chiave):
        """Materiale della serie per nome corto."""
        nomi = {"luci": "luci", "vetro": "UCB_Lights_and_Glass_Transperent",
                "sotto": "UCB_BOTTOM_GT", "interni": "UCB_Interior_Trim", "targa": "Numberplates_Misk_U",
                "gomma": "RB1c_Tire_1k", "fessura": "UCB_GenMaskTrim", "corpo": "corpo"}
        return self.mat[nomi.get(chiave, chiave)]

    def oggetto(self, nome, bm, *mats):
        me = bpy.data.meshes.new(nome)
        bm.to_mesh(me)
        bm.free()
        for mt in mats:
            me.materials.append(mt)
        o = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(o)
        self.pezzi.append(o)
        return o

    # ---- ruote: un cerchio della raccolta, alla misura giusta ----------------------------------------
    def ruota(self, nome, centro, raggio, larga, cerchio="Wheel_Stamped_Classic", fuori=1):
        """`fuori` = +1 se il disegno del cerchio guarda +X (ruota sinistra), -1 se guarda -X."""
        src = next(o for o in self._raccolta if o.type == "MESH" and o.name.startswith(cerchio + "_"))
        vs = np.array([tuple(src.matrix_world @ v.co) for v in src.data.vertices])
        lo, hi = vs.min(0), vs.max(0)
        ext, c = hi - lo, (lo + hi) / 2
        ax = int(np.argmin(ext))
        rel = vs - c
        lato_disegno = 1.0 if (rel[:, ax] > 0).sum() >= (rel[:, ax] < 0).sum() else -1.0
        altri = [k for k in range(3) if k != ax]
        nv = np.zeros_like(rel)
        nv[:, 0] = rel[:, ax] / ext[ax] * larga * lato_disegno * fuori
        nv[:, 1] = rel[:, altri[0]] / ext[altri[0]] * 2 * raggio
        nv[:, 2] = rel[:, altri[1]] / ext[altri[1]] * 2 * raggio
        me = bpy.data.meshes.new(nome)
        me.from_pydata([tuple(v + np.array(centro)) for v in nv], [], [tuple(p.vertices) for p in src.data.polygons])
        uv = me.uv_layers.new(name="UVMap")
        uvs = src.data.uv_layers.active.data
        for p, q in zip(me.polygons, src.data.polygons):
            for li, lj in zip(p.loop_indices, q.loop_indices):
                uv.data[li].uv = uvs[lj].uv
        me.update()
        cc = Vector(centro)
        if sum((p.center - cc).dot(p.normal) * p.area for p in me.polygons) < 0:
            me.flip_normals()
        me.materials.append(self.m("gomma"))
        o = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(o)
        self.pezzi.append(o)
        return o

    # ---- esportazione nel formato della serie --------------------------------------------------------
    def pulisci(self):
        """Toglie dalla scena la raccolta del material system: restano solo i pezzi del mezzo."""
        for o in self._raccolta:
            if o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        self._raccolta = []
        for o in list(bpy.context.scene.objects):
            if o not in self.pezzi:
                bpy.data.objects.remove(o, do_unlink=True)

    def consegna(self, cartella=None):
        """Fine della ricetta. Con una cartella (`blender -b --python <ricetta>.py -- <cartella>`): prova, salva
        lì `<nome>.blend` (per Tools/officina_viste.py), `<nome>_triangoli.npz` (per Tools/tavola_disegno.py
        confronta) e `<nome>_officina.zip` (per Tools/confronta_modelli.py). Senza: la zip va in
        Modelli/veicoli_esterni/, pronta per il convertitore (solo quando il mezzo entra nel gioco)."""
        if cartella is None:
            a = argomenti()
            cartella = a[0] if a else None
        if not cartella:
            return self.esporta_zip(f"{self.nome}_officina.zip")
        os.makedirs(cartella, exist_ok=True)
        salva_triangoli(self, os.path.join(cartella, f"{self.nome}_triangoli.npz"))
        self.pulisci()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(cartella, f"{self.nome}.blend"))
        self.esporta_zip(f"{self.nome}_officina.zip", cartella)

    def esporta_zip(self, nome_zip, cartella=None):
        self.pulisci()
        out = tempfile.mkdtemp(prefix="officina_out_")
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, "scene.gltf"), export_format="GLTF_SEPARATE",
                                  export_texture_dir="textures", use_selection=True, export_yup=True)
        dest = os.path.join(cartella or SORGENTI, nome_zip)
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
            for radice, _, files in os.walk(out):
                for f in files:
                    p = os.path.join(radice, f)
                    z.write(p, os.path.relpath(p, out))
        shutil.rmtree(out, ignore_errors=True)
        tris = sum(len(p.vertices) - 2 for o in self.pezzi for p in o.data.polygons)
        print(f"[officina] {nome_zip}: {len(self.pezzi)} pezzi, {tris} triangoli")


def argomenti():
    """Gli argomenti della ricetta, dopo `--` sulla riga di comando di Blender."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def salva_triangoli(off, percorso):
    """Triangoli di tutti i pezzi (coordinate vere) in un .npz, per il confronto col disegno
    (Tools/tavola_disegno.py confronta) e con un altro modello."""
    dg = bpy.context.evaluated_depsgraph_get()
    tri, nomi = [], []
    for o in off.pezzi:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.calc_loop_triangles()
        vs = [tuple(o.matrix_world @ v.co) for v in me.vertices]
        for t in me.loop_triangles:
            tri.append([vs[i] for i in t.vertices])
            nomi.append(o.name)
        oe.to_mesh_clear()
    np.savez_compressed(percorso, tri=np.array(tri, np.float32), nome=np.array(nomi))
    print(f"[officina] {len(tri)} triangoli in {percorso}")


# ---- geometria ------------------------------------------------------------------------------------------
def rettangolo_tondo(cy0, cy1, w, r_av, r_di, n_ang=6, n_av=6, n_lato=8, n_di=4):
    """Pianta di una fetta: rettangolo con angoli tondi (davanti y0 < dietro y1, mezza larghezza w).
    Sempre lo stesso numero di punti, nello stesso ordine: le fette si uniscono una con l'altra."""
    r_av = min(r_av, w * 0.999, (cy1 - cy0) * 0.49)
    r_di = min(r_di, w * 0.999, (cy1 - cy0) * 0.49)
    pts = []
    def arco(cx, cy, r, a0, a1):
        for i in range(n_ang):
            a = a0 + (a1 - a0) * i / n_ang
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    def retta(p, q, n):
        for i in range(n):
            t = i / n
            pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    # parte dal centro davanti e gira verso sinistra (+X): davanti, angolo, fianco, angolo, dietro...
    retta((0, cy0), (w - r_av, cy0), n_av // 2)
    arco(w - r_av, cy0 + r_av, r_av, -math.pi / 2, 0)
    retta((w, cy0 + r_av), (w, cy1 - r_di), n_lato)
    arco(w - r_di, cy1 - r_di, r_di, 0, math.pi / 2)
    retta((w - r_di, cy1), (-(w - r_di), cy1), n_di * 2)
    arco(-(w - r_di), cy1 - r_di, r_di, math.pi / 2, math.pi)
    retta((-w, cy1 - r_di), (-w, cy0 + r_av), n_lato)
    arco(-(w - r_av), cy0 + r_av, r_av, math.pi, 1.5 * math.pi)
    retta((-(w - r_av), cy0), (0, cy0), n_av - n_av // 2)
    return pts


def interpola(tab, z):
    """Valore lineare in una tabella [(z, valore), ...] ordinata per z."""
    if z <= tab[0][0]:
        return tab[0][1]
    for (z0, a), (z1, b) in zip(tab, tab[1:]):
        if z <= z1:
            t = (z - z0) / (z1 - z0)
            return a + (b - a) * t
    return tab[-1][1]


def guscio_a_fette(fette, tappo_sotto=True, tappo_sopra=True):
    """Carrozzeria da fette orizzontali: [(z, [(x, y), ...]), ...] tutte con lo stesso numero di punti."""
    bm = bmesh.new()
    anelli = [[bm.verts.new((x, y, z)) for x, y in pts] for z, pts in fette]
    n = len(anelli[0])
    for a, b in zip(anelli, anelli[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if tappo_sotto:
        bm.faces.new(list(reversed(anelli[0])))
    if tappo_sopra:
        bm.faces.new(anelli[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _prisma(bm, poli, asse, da, a):
    """Prisma: il poligono (coordinate nelle due direzioni diverse da `asse`) tirato lungo `asse` da `da` ad `a`."""
    def p3(u, v, t):
        c = [0.0, 0.0, 0.0]
        altri = [k for k in range(3) if k != asse]
        c[altri[0]], c[altri[1]], c[asse] = u, v, t
        return c
    giu = [bm.verts.new(p3(u, v, da)) for u, v in poli]
    su = [bm.verts.new(p3(u, v, a)) for u, v in poli]
    n = len(poli)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((giu[i], giu[j], su[j], su[i]))
    bm.faces.new(list(reversed(giu)))
    bm.faces.new(su)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def scafo_da_sagome(sag):
    """Carrozzeria uguale a un disegno in proiezione ortogonale: la parte comune alle tre sagome (fianco, fronte,
    sopra; da Tools/sagome_da_proiezioni.py) tirate ognuna lungo la sua direzione. Le parti dritte del disegno
    (parabrezza inclinato, fianchi) diventano piani lisci; le curve restano curve."""
    oggetti = []
    for nome, asse, poli in (("fianco", 0, [(y, z) for y, z in sag["fianco"]]),
                             ("fronte", 1, [(x, z) for x, z in sag["fronte"]]),
                             ("sopra", 2, [(x, y) for x, y in sag["sopra"]])):
        bm = bmesh.new()
        _prisma(bm, poli, asse, -3.0, 3.0)
        me = bpy.data.meshes.new("_" + nome)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("_" + nome, me)
        bpy.context.scene.collection.objects.link(o)
        oggetti.append(o)
    base = oggetti[0]
    for o in oggetti[1:]:
        md = base.modifiers.new("x", "BOOLEAN")
        md.operation, md.solver, md.object = "INTERSECT", "EXACT", o
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(base.evaluated_get(dg))
    bm = bmesh.new()
    bm.from_mesh(me)
    for o in oggetti:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.dissolve_limit(bm, verts=bm.verts, edges=bm.edges, angle_limit=math.radians(1.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def loft(anelli, tappo_primo=True, tappo_ultimo=True):
    """Superficie che passa per anelli chiusi di punti 3D [(x, y, z), ...], tutti con lo stesso numero di punti."""
    bm = bmesh.new()
    vv = [[bm.verts.new(p) for p in a] for a in anelli]
    n = len(vv[0])
    for a, b in zip(vv, vv[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if tappo_primo:
        bm.faces.new(list(reversed(vv[0])))
    if tappo_ultimo:
        bm.faces.new(vv[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def solco(z, largo=0.012, fondo=0.006):
    """Solco orizzontale tutto attorno alla carrozzeria (per `scafo_ad_anelli(rilievi=...)`): [(z, spostamento)]."""
    return [(z - largo / 2, 0.0), (z - largo / 4, -fondo), (z + largo / 4, -fondo), (z + largo / 2, 0.0)]


def modanatura(z, alta=0.03, sporge=0.008):
    """Modanatura (listello in rilievo) orizzontale attorno alla carrozzeria, con i fianchi smussati."""
    return [(z - alta / 2, 0.0), (z - alta / 2 + sporge * 0.6, sporge), (z + alta / 2 - sporge * 0.6, sporge),
            (z + alta / 2, 0.0)]


def _sposta_anello(pts, d):
    """Sposta i punti di un anello orizzontale di `d` metri verso fuori (d < 0: verso dentro)."""
    n = len(pts)
    out = []
    for i in range(n):
        a, b = pts[i - 1], pts[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        lung = math.hypot(tx, ty) or 1.0
        out.append((pts[i][0] + d * ty / lung, pts[i][1] - d * tx / lung, pts[i][2]))
    return out


def scafo_ad_anelli(sag, zs, muso=None, mezza_max=None, y_pianta=None, r_av=0.10, r_di=0.04,
                    n_ang=6, n_av=6, n_lato=10, n_di=4, rilievi=()):
    """Carrozzeria liscia dalle tre sagome: un anello orizzontale (rettangolo con angoli tondi) per ogni quota di
    `zs`. A ogni quota muso e coda vengono dal fianco, la mezza larghezza dal fronte, e lungo il fianco la
    larghezza segue la sagoma "sopra". Tutti gli anelli hanno gli stessi punti nello stesso ordine: con quote fitte
    dove il profilo cambia, oblique e spigoli vengono lisci (niente facce piatte da intersezione, niente gradini).
    `muso(z)` e `mezza_max(z)` sostituiscono, se dati, i valori letti dal fianco e dal fronte (per lasciare fuori
    pezzi che nel disegno stanno davanti o di lato, come il parafango o il cassone); `y_pianta` = (y0, y1) limita
    dove leggere la larghezza sulla sagoma "sopra".
    `r_av`, `r_di` (raggi degli angoli in pianta) possono essere funzioni della quota.
    `rilievi`: liste da `solco()` e `modanatura()`; le quote di `zs` troppo vicine a un rilievo vengono saltate."""
    sg = Sagome(sag)
    sposta = {}
    for r in rilievi:
        sposta.update(dict(r))
    zs = sorted([z for z in zs if all(abs(z - q) > 0.006 for r in rilievi for q in (r[0][0], r[-1][0]))
                 and not any(r[0][0] < z < r[-1][0] for r in rilievi)] + list(sposta))
    anelli = []
    for z in zs:
        y0 = muso(z) if muso else sg.muso(z)
        y1 = sg.retro(z)
        w = sg.mezza(z)
        if mezza_max:
            w = min(w, mezza_max(z))
        giro = rettangolo_tondo(y0, y1, w, r_av(z) if callable(r_av) else r_av,
                                r_di(z) if callable(r_di) else r_di, n_ang, n_av, n_lato, n_di)
        pts = []
        for x, y in giro:
            yp = min(max(y, y_pianta[0]), y_pianta[1]) if y_pianta else y
            lim = max(abs(v) for v in _tagli(sag["sopra"], 1, yp, 0))
            if abs(x) > lim:
                x = math.copysign(lim, x)
            pts.append((x, y, z))
        if sposta.get(z):
            pts = _sposta_anello(pts, sposta[z])
        anelli.append(pts)
    return loft(anelli)


# ---- carrozzeria a binari: linee di stile in 3D unite da sezioni ------------------------------------------
def binario(yz, x):
    """Linea di stile in 3D. `yz` = [(y, z)] letta sul fianco, `x` = numero o funzione x(y, z) (la larghezza letta
    sulla vista da sopra, da davanti o da dietro). Ritorna [(x, y, z)] in ordine di y."""
    return [((x(y, z) if callable(x) else x), y, z) for y, z in sorted(yz)]


def su_binario(b, y):
    """Punto del binario `b` alla stazione y (fuori dal binario: il suo estremo)."""
    ys = [p[1] for p in b]
    return (float(np.interp(y, ys, [p[0] for p in b])), float(y), float(np.interp(y, ys, [p[2] for p in b])))


def _cr(p0, p1, p2, p3, t, a=0.5):
    """Catmull-Rom centripeta fra p1 e p2 (niente anse né cuspidi)."""
    P = [np.array(p, float) for p in (p0, p1, p2, p3)]
    t0 = 0.0
    t1 = t0 + max(np.linalg.norm(P[1] - P[0]), 1e-6) ** a
    t2 = t1 + max(np.linalg.norm(P[2] - P[1]), 1e-6) ** a
    t3 = t2 + max(np.linalg.norm(P[3] - P[2]), 1e-6) ** a
    u = t1 + (t2 - t1) * t
    A1 = (t1 - u) / (t1 - t0) * P[0] + (u - t0) / (t1 - t0) * P[1]
    A2 = (t2 - u) / (t2 - t1) * P[1] + (u - t1) / (t2 - t1) * P[2]
    A3 = (t3 - u) / (t3 - t2) * P[2] + (u - t2) / (t3 - t2) * P[3]
    B1 = (t2 - u) / (t2 - t0) * A1 + (u - t0) / (t2 - t0) * A2
    B2 = (t3 - u) / (t3 - t1) * A2 + (u - t1) / (t3 - t1) * A3
    return tuple((t2 - u) / (t2 - t1) * B1 + (u - t1) / (t2 - t1) * B2)


def sezione(punti, tra, spigoli=()):
    """Mezza sezione (x >= 0) per i punti dei binari, in ordine dal centro in alto al centro in basso: fra il punto j
    e il j+1 mette `tra[j]` punti su una curva morbida; sugli `spigoli` (indici dei binari) la curva si spezza.
    Ritorna (punti, indici dei binari nella sezione)."""
    n = len(punti)
    specchio = lambda p: (-p[0], p[1], p[2])
    out, idx = [tuple(punti[0])], [0]
    for j in range(n - 1):
        p1, p2 = np.array(punti[j], float), np.array(punti[j + 1], float)
        if j in spigoli:
            p0 = 2 * p1 - p2
        else:
            p0 = punti[j - 1] if j > 0 else specchio(punti[1])
        if j + 1 in spigoli:
            p3 = 2 * p2 - p1
        else:
            p3 = punti[j + 2] if j + 2 < n else specchio(punti[n - 2])
        for k in range(1, tra[j] + 1):
            out.append(_cr(p0, p1, p2, p3, k / (tra[j] + 1)))
        out.append(tuple(punti[j + 1]))
        idx.append(len(out) - 1)
    return out, idx


def scafo_a_binari(binari, stazioni, tra, spigoli=(), tappi=True):
    """Carrozzeria dalle linee di stile. `binari`: linee 3D (da `binario`) in ordine attorno alla mezza sezione,
    dal centro in alto (x = 0) al centro in basso (x = 0), tutte dalla stessa y davanti alla stessa y dietro.
    A ogni y di `stazioni` la sezione passa per i binari (vedi `sezione`), poi viene specchiata e chiusa.
    Gli spigoli lungo i binari in `spigoli` sono marcati vivi. Ritorna (bmesh, anelli)."""
    anelli, idx = [], None
    for y in stazioni:
        mezza, idx = sezione([su_binario(b, y) for b in binari], tra, spigoli)
        anelli.append(mezza + [(-x, yy, z) for x, yy, z in reversed(mezza[1:-1])])
    bm = bmesh.new()
    vv = [[bm.verts.new(p) for p in a] for a in anelli]
    n = len(vv[0])
    for a, b in zip(vv, vv[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if tappi:
        bm.faces.new(list(reversed(vv[0])))
        bm.faces.new(vv[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    vivi = set()
    for j in spigoli:
        i = idx[j]
        vivi |= {i, (n - i) % n}
    for a, b in zip(vv, vv[1:]):
        for i in vivi:
            e = bm.edges.get((a[i], b[i]))
            if e:
                e.smooth = False
    for e in bm.edges:                       # bordi dei tappi
        if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces):
            e.smooth = False
    return bm, anelli


def scorrimento(y_faccia, profilo, sfuma=0.15, arco=None, sfuma_arco=0.30):
    """Quanto scorre lungo Y un punto (x, y, z) con `inclina_faccia`: ritorna la funzione dy(x, y, z). Serve anche alla
    ricetta per scrivere i binari alla loro posizione finale: la quota a una stazione y si legge a y + dy."""
    zs, ys = tab(profilo)
    xs, ds = tab(arco) if arco else ([0.0, 1.0], [0.0, 0.0])

    def dy(x, y, z):
        d = abs(y - y_faccia)
        a = (float(np.interp(z, zs, ys)) - y_faccia) * (1.0 - d / sfuma) ** 2 if d < sfuma else 0.0
        b = float(np.interp(abs(x), xs, ds)) * (1.0 - d / sfuma_arco) ** 2 if arco and d < sfuma_arco else 0.0
        return a + b
    return dy


def inclina_faccia(bm, y_faccia, profilo, sfuma=0.15, arco=None, sfuma_arco=0.30):
    """Muso o coda che non sono verticali (pendono in avanti, o la lamiera rientra verso il basso): `scafo_a_binari`
    chiude la scocca con una faccia piana a `y_faccia`. `profilo` = [(z, y)] della lamiera letta di fianco a
    griglia metrica (la y più sporgente è `y_faccia`). I vertici entro `sfuma` metri dalla faccia scorrono lungo Y
    quanto chiede il profilo alla loro quota, sempre meno allontanandosi. Da chiamare subito dopo lo scafo, prima
    dei tagli.
    `arco` = [(|x|, dy)]: muso o coda curvi visti da sopra (di quanto la lamiera va indietro lontano dal centro,
    letto sulla vista da sopra); vuole `tappo_a_strisce` prima, se no la faccia non ha vertici per piegarsi.
    Per non ripiegare la lamiera: 2 * scorrimento / sfuma, sommato sui due, deve restare sotto 1."""
    dy = scorrimento(y_faccia, profilo, sfuma, arco, sfuma_arco)
    for v in bm.verts:
        v.co.y += dy(v.co.x, v.co.y, v.co.z)
    bm.normal_update()


def tappo_a_strisce(bm, y_faccia, xs, zs=()):
    """Taglia la faccia che chiude la scocca a `y_faccia` in strisce verticali alle ascisse `xs` (e orizzontali alle quote
    `zs`): così `inclina_faccia` con `arco` la può curvare. Al posto di `tappi_in_triangoli`, che poi va chiamato
    lo stesso per i pezzi con più di quattro lati."""
    for k, valori in ((0, xs), (2, zs)):
        no = Vector((1, 0, 0)) if k == 0 else Vector((0, 0, 1))
        for c in valori:
            facce = [f for f in bm.faces if all(abs(v.co.y - y_faccia) < 1e-5 for v in f.verts)]
            geom = facce + list({e for f in facce for e in f.edges}) + list({v for f in facce for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=no * c, plane_no=no)
    bm.normal_update()


# ---- attrezzi per le auto: passaruota, viste del disegno, decalchi ---------------------------------------
_VISTE = {   # vista: (assi delle coordinate 2D, asse di proiezione)
    "fianco": ((1, 2), 0), "fronte": ((0, 2), 1), "dietro": ((0, 2), 1), "sopra": ((0, 1), 2)}


def _da_vista(vista, u, v, t):
    (a, b), c = _VISTE[vista]
    p = [0.0, 0.0, 0.0]
    p[a], p[b], p[c] = u, v, t
    return Vector(p)


def _direzione(vista, segno):
    """Da dove si guarda: fianco +1 = da sinistra (+X), fronte = da -Y, dietro = da +Y, sopra = dall'alto."""
    c = _VISTE[vista][1]
    d = [0.0, 0.0, 0.0]
    d[c] = {"fianco": segno, "fronte": -1, "dietro": 1, "sopra": 1}[vista]
    return Vector(d)


def _dentro(p, poli):
    x, y = p
    ok = False
    for i in range(len(poli)):
        (x0, y0), (x1, y1) = poli[i - 1], poli[i]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            ok = not ok
    return ok


def _booleano(bm, altri, operazione="DIFFERENCE"):
    """Booleano EXACT fra il bmesh e una lista di bmesh: ritorna un bmesh nuovo."""
    def ogg(b, nome):
        me = bpy.data.meshes.new(nome)
        b.to_mesh(me)
        o = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(o)
        return o
    base = ogg(bm, "_base")
    tagli = [ogg(b, f"_taglio{i}") for i, b in enumerate(altri)]
    for o in tagli:
        md = base.modifiers.new("b", "BOOLEAN")
        md.operation, md.solver, md.object = operazione, "EXACT", o
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(base.evaluated_get(dg))
    out = bmesh.new()
    out.from_mesh(me)
    for o in [base] + tagli:
        m_ = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(m_)
    bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(out, faces=out.faces)
    return out


def _giro_arco(a, seg=24):
    """Il contorno (y, z) di un arco: il cerchio (y, z, raggio), oppure la sagoma data come quinto valore."""
    if len(a) > 4 and a[4]:
        return [tuple(p) for p in a[4]]
    y, z, r = a[:3]
    return [(y + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def passaruota(bm, ruote, seg=24, x_fuori=0.93):
    """Taglia i passaruota nella carrozzeria: per ogni ruota (y, z, raggio, x_dentro) un cilindro lungo X da
    ±x_dentro verso fuori, a destra e a sinistra. Un arco non tondo (schiacciato, a trapezio, che copre mezza
    gomma) ha un quinto valore: la sua sagoma [(y, z)] chiusa, che scende sotto la carrozzeria; il raggio resta
    quello del cerchio che la contiene. Ritorna (carrozzeria nuova, vasche dei passaruota): le vasche sono la
    striscia dentro l'arco (materiale del sotto), da x_dentro a `x_fuori` (appena dentro la fiancata)."""
    cilindri = []
    vasche = bmesh.new()
    for a in ruote:
        y, z, r, xd = a[:4]
        giro = _giro_arco(a, seg)
        sopra = [p for p in giro if p[1] >= z - 1e-6] if len(a) > 4 and a[4] else \
            [(y + r * 0.995 * math.cos(math.pi * (i - 1) / (seg // 2)), z + r * 0.995 * math.sin(math.pi * (i - 1) / (seg // 2)))
             for i in range(seg // 2 + 3)]
        for s in (1, -1):
            c = bmesh.new()
            _prisma(c, giro, 0, *sorted((s * xd, s * 3.0)))
            cilindri.append(c)
            vv = [[vasche.verts.new((s * xd, py, pz)), vasche.verts.new((s * x_fuori, py, pz))] for py, pz in sopra]
            for p, q in zip(vv, vv[1:]):
                f = vasche.faces.new((p[0], p[1], q[1], q[0]))
                if (f.calc_center_median() - Vector((s * xd, y, z))).dot(f.normal) > 0:
                    f.normal_flip()
            f = vasche.faces.new([vasche.verts.new((s * xd, py, pz)) for py, pz in sopra])
            if f.normal.x * s < 0:
                f.normal_flip()
    out = _booleano(bm, cilindri)
    for c in cilindri:
        c.free()
    bm.free()
    return out, vasche


def _vicino_al_giro(p, giro, tol):
    """Il punto (y, z) sta sul contorno chiuso `giro` (entro `tol`)?"""
    for (y0, z0), (y1, z1) in zip(giro, giro[1:] + giro[:1]):
        dy, dz = y1 - y0, z1 - z0
        t = max(0.0, min(1.0, ((p[0] - y0) * dy + (p[1] - z0) * dz) / ((dy * dy + dz * dz) or 1.0)))
        if math.hypot(p[0] - y0 - t * dy, p[1] - z0 - t * dz) < tol:
            return True
    return False


def facce_passaruota(bm, ruote, tolleranza=0.003):
    """Le facce che `passaruota` ha lasciato dentro ogni arco (cerchio o sagoma): la vasca e la sua parete in
    fondo. Si colorano scure come il sotto."""
    out = []
    for f in bm.faces:
        for a in ruote:
            y, z, r, xd = a[:4]
            if len(a) > 4 and a[4]:
                giro = _giro_arco(a)
                sul_bordo = all(_vicino_al_giro((v.co.y, v.co.z), giro, tolleranza) for v in f.verts)
                dentro = all(_dentro((v.co.y, v.co.z), giro) or _vicino_al_giro((v.co.y, v.co.z), giro, tolleranza)
                             for v in f.verts)
            else:
                sul_bordo = all(abs(math.hypot(v.co.y - y, v.co.z - z) - r) < tolleranza for v in f.verts)
                dentro = all(math.hypot(v.co.y - y, v.co.z - z) < r + tolleranza for v in f.verts)
            if sul_bordo or (dentro and all(abs(abs(v.co.x) - xd) < tolleranza for v in f.verts)):
                out.append(f)
                break
    return out


def taglia_vista(bm, poli, vista, segno=1, scelta=None, locale=False, soglia=0.25, convesso=False):
    """Taglia la carrozzeria lungo i lati del poligono `poli` (coordinate della vista: fianco (y, z), fronte e
    dietro (x, z), sopra (x, y)), solo sulle facce che guardano verso chi osserva (o scelte da `scelta`), e ritorna
    le facce che stanno dentro il poligono: per finestrini, sportelli, pannelli disegnati sulla vista.
    `locale`: ogni lato taglia solo il suo tratto, come un coltello (i pezzi di taglio che escono dal lato
    vengono richiusi): molti meno triangoli per solchi e linee curve. `soglia`: quanto una faccia deve guardare
    verso chi osserva (coseno); più bassa per i vetri molto inclinati, dove il vetro raccorda col cofano.
    `convesso`: per i poligoni convessi (i vetri): ogni lato taglia solo le facce rimaste dentro i lati precedenti.
    La lamiera intorno resta quasi intera: i tagli in più, sui montanti curvi, si vedono come macchie nei riflessi."""
    d = _direzione(vista, segno)
    (a, b), _ = _VISTE[vista]
    def guarda(f):
        return f.normal.dot(d) > soglia and (scelta is None or scelta(f))
    def vicina(f, u0, v0, u1, v1, m=0.002):
        us = [v.co[a] for v in f.verts]
        vs = [v.co[b] for v in f.verts]
        return (min(us) <= max(u0, u1) + m and max(us) >= min(u0, u1) - m and
                min(vs) <= max(v0, v1) + m and max(vs) >= min(v0, v1) - m)
    if convesso:
        return _taglia_convesso(bm, poli, a, b, vista, d, guarda)
    vecchi = set(bm.verts)
    for i in range(len(poli)):
        (u0, v0), (u1, v1) = poli[i - 1], poli[i]
        p0, p1 = _da_vista(vista, u0, v0, 0), _da_vista(vista, u1, v1, 0)
        no = (p1 - p0).cross(d)
        if no.length < 1e-9:
            continue
        bm.normal_update()
        facce = [f for f in bm.faces if guarda(f) and (not locale or vicina(f, u0, v0, u1, v1))]
        if not facce:
            continue
        geom = list({v for f in facce for v in f.verts}) + list({e for f in facce for e in f.edges}) + facce
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=no.normalized())
    if locale:
        _richiudi_tagli(bm, poli, a, b, vecchi)
    bm.normal_update()
    return [f for f in bm.faces if guarda(f) and _dentro((f.calc_center_median()[a], f.calc_center_median()[b]), poli)]


SCARTO_TAGLIO = 0.0             # vertici piu' vicini di cosi' al taglio contano come gia' sul taglio. Con molti finestrini in fila (stessa
                                # quota) mettilo a 1e-4: se no ogni finestrino ritaglia lo stesso bordo e lascia schegge di area zero


def _taglia_convesso(bm, poli, a, b, vista, d, guarda, eps=1e-5):
    """Il taglio di `taglia_vista` per un poligono convesso: a ogni lato restano in gioco solo le facce che hanno
    qualcosa dentro. Prima i lati lunghi: così quelli corti (i capi di una fessura) tagliano solo la striscia."""
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poli, poli[1:] + poli[:1]))
    verso = 1 if area > 0 else -1
    bm.normal_update()
    facce = [f for f in bm.faces if guarda(f)]             # liste e non insiemi: stesso modello a ogni giro
    for i in sorted(range(len(poli)), key=lambda k: -math.dist(poli[k - 1], poli[k])):
        (u0, v0), (u1, v1) = poli[i - 1], poli[i]
        lungo = math.hypot(u1 - u0, v1 - v0)
        if lungo < 1e-9:
            continue
        def dentro(v):                       # metri dentro il lato (negativo: fuori)
            return verso * ((u1 - u0) * (v.co[b] - v0) - (v1 - v0) * (v.co[a] - u0)) / lungo
        facce = [f for f in facce if any(dentro(v) > eps for v in f.verts)]
        if not facce:
            return []
        p0, p1 = _da_vista(vista, u0, v0, 0), _da_vista(vista, u1, v1, 0)
        geom = list(dict.fromkeys(v for f in facce for v in f.verts)) + \
            list(dict.fromkeys(e for f in facce for e in f.edges)) + facce
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=(p1 - p0).cross(d).normalized(), dist=SCARTO_TAGLIO)
        nuove = [g for g in r["geom"] if isinstance(g, bmesh.types.BMFace)]
        facce = [f for f in dict.fromkeys(facce + nuove) if f.is_valid]
    bm.normal_update()
    return [f for f in facce if _dentro((f.calc_center_median()[a], f.calc_center_median()[b]), poli)]


def _richiudi_tagli(bm, poli, a, b, vecchi, eps=1e-5):
    """Dopo i tagli lungo le rette dei lati: toglie i pezzi di taglio che stanno fuori da ogni lato (oltre i suoi
    estremi) e i vertici rimasti in mezzo a uno spigolo dritto."""
    lati = []
    for i in range(len(poli)):
        p0, p1 = np.array(poli[i - 1], float), np.array(poli[i], float)
        dd = p1 - p0
        n2 = float(dd @ dd)
        if n2 > 1e-12:
            lati.append((p0, dd, n2))
    def sul_lato(q, p0, dd, n2):            # (sulla retta?, parametro lungo il lato)
        w = q - p0
        t = float(w @ dd) / n2
        return abs(float(w[0] * dd[1] - w[1] * dd[0])) / math.sqrt(n2) < eps, t
    via = []
    for e in bm.edges:
        if e.verts[0] in vecchi and e.verts[1] in vecchi:
            continue
        q0 = np.array((e.verts[0].co[a], e.verts[0].co[b]))
        q1 = np.array((e.verts[1].co[a], e.verts[1].co[b]))
        su_retta, dentro_lato = False, False
        for p0, dd, n2 in lati:
            r0, t0 = sul_lato(q0, p0, dd, n2)
            r1, t1 = sul_lato(q1, p0, dd, n2)
            if r0 and r1:
                su_retta = True
                if -1e-4 <= (t0 + t1) / 2 <= 1 + 1e-4:
                    dentro_lato = True
                    break
        if su_retta and not dentro_lato and len(e.link_faces) == 2:
            via.append(e)
    capi = {v for e in via for v in e.verts if v not in vecchi}
    if via:
        bmesh.ops.dissolve_edges(bm, edges=via, use_verts=False, use_face_split=False)
    dritti = []
    for v in capi:
        if v.is_valid and len(v.link_edges) == 2:
            e0, e1 = v.link_edges
            d0 = e0.other_vert(v).co - v.co
            d1 = e1.other_vert(v).co - v.co
            if d0.length > 1e-9 and d1.length > 1e-9 and d0.normalized().dot(d1.normalized()) < -0.9999:
                dritti.append(v)
    if dritti:
        bmesh.ops.dissolve_verts(bm, verts=dritti)


def striscia(linea, mezza):
    """Poligono stretto (larghezza 2 * `mezza`) attorno a una linea aperta [(u, v)] di una vista."""
    P = np.array(linea, float)
    n = len(P)
    sx, dx = [], []
    for i in range(n):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        t = t / (np.linalg.norm(t) or 1.0)
        no = np.array((-t[1], t[0])) * mezza
        sx.append(tuple(P[i] + no))
        dx.append(tuple(P[i] - no))
    return sx + dx[::-1]


def incavo_vista(bm, poli, vista, segno=1, fondo=0.01, materiale=1, scelta=None, bordo=0.0, locale=True, convesso=False):
    """Incavo disegnato in una vista (alloggio dei fari, griglia, prese d'aria, vano della targa, maniglia): il
    poligono viene tagliato sulla carrozzeria e spinto dentro di `fondo`, con un bordo inclinato largo `bordo`.
    Fondo e pareti prendono il materiale `materiale` (None: restano com'erano). Ritorna le facce dell'incavo.
    `locale=False` (taglio intero) sulle facce grandi, come la faccia piatta del muso: lì il coltello "locale",
    richiudendo i tagli, rimette insieme pezzi dentro e fuori dal poligono; poi `alleggerisci` toglie i tagli
    in più. `convesso` (vedi `taglia_vista`): se il poligono lo è, sulla lamiera tonda costa molti meno triangoli.
    `fondo` = 0: solo il colore, senza scavare. Per le fessure che attraversano una piega netta o un gradino della
    lamiera: lì lo scavo segue normali che si ribaltano e lascia triangoli neri larghi mezza porta."""
    facce = taglia_vista(bm, poli, vista, segno, scelta, locale=locale, convesso=convesso)
    if not facce:
        return []
    tutte = facce
    if fondo or bordo:
        r = bmesh.ops.inset_region(bm, faces=facce, thickness=bordo, depth=-fondo, use_even_offset=True)
        tutte = list(set(facce) | set(r["faces"]))
    if materiale is not None:
        for f in tutte:
            f.material_index = materiale
    return tutte


def solco_vista(bm, linea, vista, segno=1, largo=0.008, fondo=0.006, scelta=None, materiale=1, locale=True):
    """Solco scuro lungo una linea disegnata in una vista (fessure di porte, cofano, portellone, sportellino):
    la striscia larga `largo` attorno alla linea viene tagliata sulla carrozzeria, spinta dentro di `fondo` e
    data al materiale `materiale` (la fessura scura). Ritorna le facce del solco."""
    tutte = incavo_vista(bm, striscia(linea, largo / 2), vista, segno, fondo, materiale, scelta, locale=locale)
    uv_punto(bm, tutte)
    return tutte


def riquadro(u0, v0, u1, v1, r=0.0, n=3):
    """Rettangolo (con gli angoli tondi di raggio `r`) come poligono di una vista."""
    if r <= 0:
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    out = []
    for cu, cv, a0 in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return out


def allarga(poli, d):
    """Poligono convesso spinto in fuori di `d` metri su ogni lato (la guarnizione nera attorno a un vetro)."""
    P = np.array(poli, float)
    P = P[np.linalg.norm(P - np.roll(P, 1, axis=0), axis=1) > 1e-4]
    area = float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
    t = np.roll(P, -1, axis=0) - P
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.stack([t[:, 1], -t[:, 0]], 1) * (1 if area > 0 else -1)          # normale in fuori di ogni lato
    m = n + np.roll(n, 1, axis=0)
    m /= np.maximum((m * m).sum(1), 0.8)[:, None] / 2                        # agli angoli: incrocio dei due lati
    return [tuple(float(c) for c in p) for p in P + m * d]


def specchia_u(poli):
    """Lo stesso poligono dall'altra parte dell'asse (u -> -u), girato nello stesso verso."""
    return [(-u, v) for u, v in reversed(poli)]


def unisci(bm, altro, materiale=None, libera=True):
    """Copia le facce di `altro` dentro `bm` (vertici uguali messi insieme, UV comprese); `materiale` le forza
    tutte su quel materiale."""
    uv_a = altro.loops.layers.uv.active
    uv_b = bm.loops.layers.uv.verify() if uv_a is not None else None
    mappa = {}
    for f in altro.faces:
        vs, giri = [], []                         # due vertici di fila uguali contano uno: scartare la faccia intera
        for l in f.loops:                         # per un lato lungo zero lasciava un buco nella carrozzeria
            k = tuple(round(c, 5) for c in l.vert.co)
            if k not in mappa:
                mappa[k] = bm.verts.new(l.vert.co)
            if not vs or vs[-1] is not mappa[k]:
                vs.append(mappa[k])
                giri.append(l)
        if len(vs) > 1 and vs[0] is vs[-1]:
            vs.pop()
            giri.pop()
        if len(vs) < 3 or len(set(vs)) < len(vs):
            continue
        try:
            g = bm.faces.new(vs)
        except ValueError:
            continue
        g.material_index = f.material_index if materiale is None else materiale
        if uv_a is not None:
            for la, lb in zip(giri, g.loops):
                lb[uv_b].uv = la[uv_a].uv
    if libera:
        altro.free()


def luce(dest, bm_src, poli, vista, rett, segno=1, scostamento=0.004, anelli=1):
    """Faro o fanale appoggiato sulla carrozzeria (`decalco`), con la faccia davanti sul ritaglio `rett` della
    texture delle luci e i fianchi neri; finisce dentro `dest`. Ritorna False se non tocca la carrozzeria."""
    r = decalco(bm_src, poli, vista, segno, scostamento, anelli)
    if r is None:
        return False
    out, davanti = r
    # assi della texture come li vede chi guarda: la destra dell'immagine e l'alto
    destra = {"fronte": (1, 0, 0), "dietro": (-1, 0, 0), "fianco": (0, segno, 0), "sopra": (1, 0, 0)}[vista]
    alto = (0, -1, 0) if vista == "sopra" else (0, 0, 1)
    uv_piano(out, davanti, destra, alto, rett)
    uv_punto(out, [f for f in out.faces if f not in davanti], UV_NERO_LUCI)
    unisci(dest, out)
    return True


def decalco(bm_src, poli, vista, segno=1, scostamento=0.004, anelli=3):
    """Pezzo sottile appoggiato sulla carrozzeria (fari, fanali, griglie, prese d'aria): il poligono `poli`,
    disegnato nella vista, viene proiettato sulla superficie di `bm_src` lungo la direzione della vista e
    staccato di `scostamento`. Ritorna (bmesh, facce davanti) oppure None se non tocca la carrozzeria."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(bm_src)
    d = _direzione(vista, segno)
    cu = sum(p[0] for p in poli) / len(poli)
    cv = sum(p[1] for p in poli) / len(poli)
    out = bmesh.new()
    giri = []
    for k in range(anelli, 0, -1):
        f = k / anelli
        giro = []
        for u, v in poli:
            uu, vv = cu + (u - cu) * f, cv + (v - cv) * f
            origine = _da_vista(vista, uu, vv, 0) + d * 12.0
            hit, no, _, _ = albero.ray_cast(origine, -d, 24.0)
            if hit is None or no.dot(d) <= 0 or hit.dot(d) <= 0:
                out.free()
                return None
            giro.append(out.verts.new(hit + no * scostamento))
        giri.append(giro)
    origine = _da_vista(vista, cu, cv, 0) + d * 12.0
    hit, no, _, _ = albero.ray_cast(origine, -d, 24.0)
    if hit is None:
        out.free()
        return None
    centro = out.verts.new(hit + no * scostamento)
    n = len(poli)
    for a, b in zip(giri, giri[1:]):
        for i in range(n):
            out.faces.new((a[i - 1], a[i], b[i], b[i - 1]))
    for i in range(n):
        out.faces.new((giri[-1][i - 1], giri[-1][i], centro))
    out.normal_update()
    for f in out.faces:
        if f.normal.dot(d) < 0:
            f.normal_flip()
    # bordo: una striscia verso la carrozzeria, così di lato non si vede il pezzo staccato
    bordo = []
    for i in range(n):
        v0, v1 = giri[0][i - 1], giri[0][i]
        g0 = out.verts.new(v0.co - d * scostamento * 1.5)
        g1 = out.verts.new(v1.co - d * scostamento * 1.5)
        bordo.append(out.faces.new((v0, g0, g1, v1)))
    davanti = [f for f in out.faces if f not in bordo]
    out.normal_update()
    return out, davanti


def fascia(bm_src, linea, largo, vista, segno=1, scostamento=0.01, tondo=0.4):
    """Modanatura in rilievo lungo una linea aperta [(u, v)] di una vista (bordi dei passaruota, listelli,
    minigonne): la striscia larga `largo` attorno alla linea viene proiettata sulla carrozzeria lungo la vista e
    staccata di `scostamento`, con i fianchi che scendono fino alla superficie; `tondo` (0-1) smussa i fianchi.
    I tratti dove la vista non trova la carrozzeria restano fuori. Una linea che finisce dov'è cominciata
    (cornici di fari e griglie) fa un anello chiuso, senza tacca. Ritorna il bmesh (vuoto se non tocca)."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(bm_src)
    d = _direzione(vista, segno)
    P = np.array(linea, float)
    chiusa = len(P) > 3 and np.allclose(P[0], P[-1], atol=1e-6)
    if chiusa:
        P = P[:-1]
    n = len(P)
    sezioni = []                      # per punto: [base fuori, cima fuori, cima dentro, base dentro] o None
    for i in range(n):
        if chiusa:
            t = P[(i + 1) % n] - P[(i - 1) % n]
        else:
            t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        t = t / (np.linalg.norm(t) or 1.0)
        no = np.array((-t[1], t[0])) * largo / 2
        colpi = []
        for q in (P[i] + no, P[i] - no):
            hit, nor, _, _ = albero.ray_cast(_da_vista(vista, q[0], q[1], 0) + d * 5.0, -d, 10.0)
            if hit is not None and (nor.dot(d) <= 0 or hit.dot(d) <= 0):
                hit = None                    # passato da un vetro aperto: colpirebbe l'altro fianco da dentro
            colpi.append(None if hit is None else (hit, nor))
        if None in colpi:
            sezioni.append(None)
            continue
        (h0, n0), (h1, n1) = colpi
        m = (h1 - h0) * (tondo * 0.5 * scostamento / max((h1 - h0).length, 1e-6))
        sezioni.append([h0 - d * 0.002, h0 + n0 * scostamento + m, h1 + n1 * scostamento - m, h1 - d * 0.002])
    out = bmesh.new()
    corsa, cima = [], []
    if chiusa and None not in sezioni:
        giro = [[out.verts.new(p) for p in sz] for sz in sezioni]
        for a, b in zip(giro, giro[1:] + giro[:1]):
            for k in range(3):
                f = out.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
                if k == 1:
                    cima.append(f)
        sezioni = []
    for sz in sezioni + [None]:
        if sz is not None:
            corsa.append([out.verts.new(p) for p in sz])
            continue
        for a, b in zip(corsa, corsa[1:]):
            for k in range(3):
                f = out.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
                if k == 1:
                    cima.append(f)
        if len(corsa) > 1:
            out.faces.new(corsa[0])
            out.faces.new(list(reversed(corsa[-1])))
        corsa = []
    out.normal_update()
    if sum(f.normal.dot(d) for f in cima) < 0:      # facce costruite tutte nello stesso verso: si girano insieme
        for f in out.faces:
            f.normal_flip()
        out.normal_update()
    return out


def nastro_3d(bm_src, a, b, nt=8, nw=2, scostamento=0.003, rett=None, bordo=True):
    """Pezzo sottile appoggiato alla lamiera fra due linee nello spazio, `a` e `b` = [(x, y, z)] nello stesso verso: fari,
    fanali e placche che girano su un angolo tondo, letti in tre dimensioni (per esempio da più foto). Non serve una vista:
    ogni punto della griglia `nt` x `nw` fra le due linee va sul punto più vicino della lamiera, staccato di `scostamento`;
    il `bordo` torna alla lamiera. `rett`: ritaglio della texture (u lungo le linee, v da `a` a `b`). Le due linee possono
    avere un estremo in comune. Ritorna (bmesh, celle[t][w])."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(bm_src)

    def lungo(P, n):
        P = np.array(P, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        t = np.linspace(0, d[-1], n + 1)
        return np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1)
    A, B = lungo(a, nt), lungo(b, nt)
    out = bmesh.new()
    righe, basi = [], []
    for p, q in zip(A, B):
        r, g = [], []
        for w in np.linspace(0, 1, nw + 1):
            hit, no, _, _ = albero.find_nearest(Vector(p + (q - p) * w))
            r.append(out.verts.new(hit + no * scostamento))
            g.append((hit - no * 0.002))
        righe.append(r)
        basi.append(g)
    uv = out.loops.layers.uv.verify()
    centro = sum((v.co for r in righe for v in r), Vector()) / ((nt + 1) * (nw + 1))
    fuori = albero.find_nearest(centro)[1]
    celle = []
    for i in range(nt):
        riga = []
        for k in range(nw):
            f = out.faces.new((righe[i][k], righe[i + 1][k], righe[i + 1][k + 1], righe[i][k + 1]))
            if rett:
                for l, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                    l[uv].uv = (rett[0] + (rett[2] - rett[0]) * ii / nt, rett[1] + (rett[3] - rett[1]) * kk / nw)
            riga.append(f)
        celle.append(riga)
    lati = []
    if bordo:
        giro = [(i, 0) for i in range(nt)] + [(nt, k) for k in range(nw)] + [(i, nw) for i in range(nt, 0, -1)] + [(0, k) for k in range(nw, 0, -1)]
        giu = {q: out.verts.new(basi[q[0]][q[1]]) for q in giro}
        for p, q in zip(giro, giro[1:] + giro[:1]):
            lati.append(out.faces.new((righe[p[0]][p[1]], giu[p], giu[q], righe[q[0]][q[1]])))
        if rett:
            uv_punto(out, lati, UV_NERO_LUCI)
    out.normal_update()
    if sum(f.normal.dot(fuori) * f.calc_area() for r in celle for f in r) < 0:
        bmesh.ops.reverse_faces(out, faces=out.faces[:])
        out.normal_update()
    return out, celle


def linea_3d(bm_src, punti, largo, scostamento=0.002, chiusa=False, passo=0.035):
    """Filo largo `largo` appoggiato alla lamiera lungo una linea nello spazio [(x, y, z)]: cuciture, guarnizioni e cornici
    che girano su angoli tondi, dove `solco_vista` e `fascia` (che guardano da una vista sola) vengono a gradini.
    I tratti più lunghi di `passo` si spezzano: fra due punti lontani il filo passerebbe sotto la lamiera curva."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(bm_src)
    P = [Vector(p) for p in punti]
    n = len(P)
    if chiusa and (P[0] - P[-1]).length < 1e-6:
        P.pop()
    fitti = []
    for p, q in list(zip(P, P[1:])) + ([(P[-1], P[0])] if chiusa else []):
        m = max(1, math.ceil((q - p).length / passo))
        fitti += [p.lerp(q, i / m) for i in range(m)]
    P = fitti if chiusa else fitti + [P[-1]]
    n = len(P)
    out = bmesh.new()
    sez = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if chiusa else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        hit, no, _, _ = albero.find_nearest(p)
        lato = no.cross(t).normalized() * largo / 2
        riga = []
        for k, su in ((-1, -0.002), (-1, scostamento), (1, scostamento), (1, -0.002)):
            h, m, _, _ = albero.find_nearest(hit + lato * k)
            riga.append(out.verts.new(h + m * su))
        sez.append((riga, no))
    coppie = list(zip(sez, sez[1:])) + ([(sez[-1], sez[0])] if chiusa else [])
    cima = 0.0
    for (r, no), (q, _) in coppie:
        for k in range(3):
            f = out.faces.new((r[k], q[k], q[k + 1], r[k + 1]))
            if k == 1:
                f.normal_update()
                cima += f.normal.dot(no)
    if not chiusa:
        out.faces.new(sez[0][0])
        out.faces.new(sez[-1][0][::-1])
    if cima < 0:
        bmesh.ops.reverse_faces(out, faces=out.faces[:])
    out.normal_update()
    return out


def prisma(bm, poli, asse, da, a):
    """Prisma: il poligono (coordinate nelle due direzioni diverse da `asse`, in ordine) tirato lungo `asse`."""
    giu = [bm.verts.new(_p3(u, v, da, asse)) for u, v in poli]
    su = [bm.verts.new(_p3(u, v, a, asse)) for u, v in poli]
    n = len(poli)
    nuove = [bm.faces.new((giu[i], giu[(i + 1) % n], su[(i + 1) % n], su[i])) for i in range(n)]
    nuove += [bm.faces.new(list(reversed(giu))), bm.faces.new(su)]
    bmesh.ops.recalc_face_normals(bm, faces=nuove)
    return nuove


def _p3(u, v, t, asse):
    c = [0.0, 0.0, 0.0]
    altri = [k for k in range(3) if k != asse]
    c[altri[0]], c[altri[1]], c[asse] = u, v, t
    return c


def cerchio(cu, cv, r, n=16):
    """Poligono tondo per decalco / taglia_vista."""
    return [(cu + r * math.cos(2 * math.pi * i / n), cv + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _tagli(poli, asse_taglio, valore, asse_val):
    """Valori di `asse_val` dove il poligono incrocia la retta asse_taglio = valore."""
    out = []
    n = len(poli)
    for i in range(n):
        a, b = poli[i], poli[(i + 1) % n]
        if (a[asse_taglio] - valore) * (b[asse_taglio] - valore) <= 0 and a[asse_taglio] != b[asse_taglio]:
            t = (valore - a[asse_taglio]) / (b[asse_taglio] - a[asse_taglio])
            out.append(a[asse_val] + t * (b[asse_val] - a[asse_val]))
    return out


class Sagome:
    """Misure lette dalle sagome di `scafo_da_sagome`, per appoggiare i dettagli sulla carrozzeria."""
    def __init__(self, sag):
        self.s = sag

    def muso(self, z):
        return min(_tagli(self.s["fianco"], 1, z, 0))

    def retro(self, z):
        return max(_tagli(self.s["fianco"], 1, z, 0))

    def mezza(self, z, y=None):
        w = max(abs(v) for v in _tagli(self.s["fronte"], 1, z, 0))
        if y is None:
            return w
        return min(w, max(abs(v) for v in _tagli(self.s["sopra"], 1, y, 0)))


def taglia(bm, piani):
    """Tagli dritti: [(punto, normale), ...] (per finestrini e sportelli dai bordi netti)."""
    for co, no in piani:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
    # se il piano cade su uno spigolo che c'è già restano facce di area zero, senza normale: i vetri le saltano e la
    # guarnizione ci gira attorno (sbarrette nere sui finestrini dell'Ape)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])


def scatola(bm, x0, x1, y0, y1, z0, z1, smusso=0.0):
    """Scatola allineata agli assi (smussata se `smusso` > 0). Ritorna le sue facce."""
    prima = set(bm.faces)
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r["verts"]
    for v in vs:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0),
                       (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if smusso > 0:
        es = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=es, offset=smusso, segments=1, affect="EDGES")
    return [f for f in bm.faces if f not in prima]


def tubo(bm, a, b, r, seg=8, r2=None):
    """Cilindro chiuso da `a` a `b` (tronco di cono se `r2`, il raggio in `b`, è diverso da `r`). Ritorna le sue
    facce."""
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation((a + b) / 2) @ rot
    prima = set(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length, matrix=m)
    return [f for f in bm.faces if f not in prima]


def disco(bm, centro, normale, r, seg=16, spessore=0.02):
    """Cilindro corto (fari, fanalini): faccia davanti verso `normale`."""
    n = Vector(normale).normalized()
    rot = n.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation(Vector(centro) - n * spessore / 2) @ rot
    r_ = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=spessore, matrix=m)
    bm.normal_update()
    return r_["verts"]


def luce_tonda(dest, centro, normale, r, rett, seg=16, spessore=0.02, fianchi=UV_NERO_LUCI, bombatura=0.0,
               anelli=3):
    """Faro o freccia tondi che non si appoggiano sulla carrozzeria: per i fari dentro un anello che sporge o su un
    angolo tondo (lì `luce` segue le normali della lamiera e il vetro viene a punte). Il vetro guarda verso
    `normale` e prende il ritaglio `rett` della texture delle luci; i fianchi sono neri, o del colore al punto
    `fianchi` della texture (una gemma che sporge: il centro del suo ritaglio). Finisce dentro `dest`.
    - piatto (`bombatura` = 0): un disco; `centro` è il centro della faccia davanti;
    - a cupola (`bombatura` = quanto sporge la cima): calotta di sfera con `anelli` giri; `centro` è il centro
      della base. I fari veri sono bombati: di lato un disco piatto sembra un tappo."""
    n = Vector(normale).normalized()
    out = bmesh.new()
    if bombatura <= 0:
        disco(out, centro, n, r, seg, spessore)
        davanti = [f for f in out.faces if f.normal.dot(n) > 0.9]
    else:
        c = Vector(centro)
        u = Vector((0, 0, 1)).cross(n).normalized()
        w = n.cross(u)
        R = (r * r + bombatura * bombatura) / (2 * bombatura)
        t_max = math.asin(min(1.0, r / R))
        giri = []
        for k in range(anelli):                                   # dalla base verso la cima
            t = t_max * (1 - k / anelli)
            rk, d = R * math.sin(t), R * math.cos(t) - (R - bombatura)
            giri.append([out.verts.new(c + n * d + (u * math.cos(2 * math.pi * i / seg) +
                                                    w * math.sin(2 * math.pi * i / seg)) * rk) for i in range(seg)])
        cima = out.verts.new(c + n * bombatura)
        base = [out.verts.new(v.co - n * spessore) for v in giri[0]]
        davanti = []
        for a, b in zip(giri, giri[1:]):
            davanti += [out.faces.new((a[i - 1], a[i], b[i], b[i - 1])) for i in range(seg)]
        davanti += [out.faces.new((giri[-1][i - 1], giri[-1][i], cima)) for i in range(seg)]
        for i in range(seg):
            out.faces.new((base[i - 1], base[i], giri[0][i], giri[0][i - 1]))
        out.normal_update()
        asse = c - n * spessore
        for f in out.faces:
            if f.normal.dot(f.calc_center_median() - asse) < 0:
                f.normal_flip()
        out.normal_update()
    uv_piano(out, davanti, Vector((0, 0, 1)).cross(n), (0, 0, 1), rett)
    uv_punto(out, [f for f in out.faces if f not in davanti], fianchi)
    unisci(dest, out)


def luce_avvolta(dest, bm_src, raggi, z0, z1, rett, sporge=0.012, righe=3, fianchi=UV_NERO_LUCI):
    """Fanale a nastro che gira attorno a un angolo tondo della scocca (di fianco se ne vede un pezzo): `luce` lì
    segue le normali e viene a punte. `raggi` = [((x, y), (dx, dy))] in ordine lungo il fanale, da sinistra a
    destra per chi lo guarda: da ogni origine, fuori dalla scocca, un raggio orizzontale cerca la lamiera a
    `righe` quote fra `z0` e `z1`. Il vetro sta `sporge` fuori dalla lamiera; la texture `rett` corre lungo il
    nastro (u = strada fatta, v = quota). I bordi tornano alla lamiera, neri. Ritorna False se un raggio manca
    la scocca. `raggi` può essere una funzione della quota, raggi(z) -> lista (sempre lungo uguale): per i fari col
    bordo interno obliquo."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(bm_src)
    zs = [float(z) for z in np.linspace(z0, z1, righe)]
    out = bmesh.new()
    fuori, dentro = [], []
    per_quota = [raggi(z) if callable(raggi) else raggi for z in zs]
    raggi = per_quota[0]
    for colonna in zip(*per_quota):
        dd = [Vector((dx, dy, 0.0)).normalized() for _, (dx, dy) in colonna]
        colpi = [albero.ray_cast(Vector((ox, oy, z)), d)[0] for z, d, ((ox, oy), _) in zip(zs, dd, colonna)]
        if None in colpi:
            out.free()
            return False
        fuori.append([out.verts.new(h - d * sporge) for h, d in zip(colpi, dd)])
        dentro.append([out.verts.new(h + d * 0.004) for h, d in zip(colpi, dd)])
    m = righe // 2
    strada = [0.0]
    for a, b in zip(fuori, fuori[1:]):
        strada.append(strada[-1] + (b[m].co - a[m].co).length)
    uv = out.loops.layers.uv.verify()
    u0, v0, u1, v1 = rett
    n = len(fuori)
    for i in range(n - 1):
        for k in range(righe - 1):
            f = out.faces.new((fuori[i][k], fuori[i + 1][k], fuori[i + 1][k + 1], fuori[i][k + 1]))
            for l, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                l[uv].uv = (u0 + (u1 - u0) * strada[ii] / strada[-1], v0 + (v1 - v0) * kk / (righe - 1))
    bordo = []
    for i in range(n - 1):                                   # sotto e sopra
        bordo.append(out.faces.new((fuori[i + 1][0], fuori[i][0], dentro[i][0], dentro[i + 1][0])))
        bordo.append(out.faces.new((fuori[i][-1], fuori[i + 1][-1], dentro[i + 1][-1], dentro[i][-1])))
    for k in range(righe - 1):                               # i due capi
        bordo.append(out.faces.new((fuori[0][k], fuori[0][k + 1], dentro[0][k + 1], dentro[0][k])))
        bordo.append(out.faces.new((fuori[-1][k + 1], fuori[-1][k], dentro[-1][k], dentro[-1][k + 1])))
    uv_punto(out, bordo, fianchi)
    out.normal_update()
    d0 = Vector((raggi[n // 2][1][0], raggi[n // 2][1][1], 0.0))
    if sum(f.normal.dot(d0) for f in out.faces if f not in bordo) > 0:      # il vetro guarda fuori
        for f in out.faces:
            f.normal_flip()
        out.normal_update()
    unisci(dest, out)
    return True


def uv_piano(bm, facce, asse_u, asse_v, rett, cornice=None):
    """UV planari: le facce prendono il rettangolo `rett` (u0, v0, u1, v1) proiettate sui due assi dati.
    `cornice` = (a0, a1, b0, b1) estremi della proiezione (se None: quelli delle facce)."""
    uv = bm.loops.layers.uv.verify()
    au, av = Vector(asse_u), Vector(asse_v)
    vs = {v for f in facce for v in f.verts}
    if cornice is None:
        us = [v.co.dot(au) for v in vs]
        ws = [v.co.dot(av) for v in vs]
        cornice = (min(us), max(us), min(ws), max(ws))
    a0, a1, b0, b1 = cornice
    u0, v0, u1, v1 = rett
    for f in facce:
        for l in f.loops:
            s = (l.vert.co.dot(au) - a0) / max(a1 - a0, 1e-6)
            t = (l.vert.co.dot(av) - b0) / max(b1 - b0, 1e-6)
            l[uv].uv = (u0 + s * (u1 - u0), v0 + t * (v1 - v0))


def rett_luce(nome, margine=4):
    """Rettangolo UV (0..1) del pezzo `nome` di LUCI nella texture da 2048."""
    x0, y0, x1, y1 = LUCI[nome]
    return ((x0 + margine) / 2048, 1 - (y1 - margine) / 2048, (x1 - margine) / 2048, 1 - (y0 + margine) / 2048)


UV_SCURO = (0.94, 0.95)        # punto nero della texture UCB_GenMaskTrim: fessure, guarnizioni, maniglie
UV_PLASTICA = (0.906, 0.781)   # grigio scuro pieno della texture UCB_BOTTOM_GT (materiale "sotto"): paraurti e fasce di
                               # plastica nera; accanto al nero delle fessure si legge


def uv_punto(bm, facce, punto=UV_SCURO):
    """Tutte le facce sullo stesso punto della texture (un colore pieno)."""
    uv = bm.loops.layers.uv.verify()
    for f in facce:
        for l in f.loops:
            l[uv].uv = punto


def uv_scatola(bm, facce, scala=1.0):
    """UV "a scatola" (per la vernice e i materiali a trama): ogni faccia proiettata sul suo piano principale."""
    uv = bm.loops.layers.uv.verify()
    for f in facce:
        n = f.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        a, b = [k for k in range(3) if k != ax]
        for l in f.loops:
            l[uv].uv = (l.vert.co[a] * scala, l.vert.co[b] * scala)


def apri_finestra(bm, scelta, rientro=0.006, cornice=0.016, fianchi=False):
    """Toglie dalla carrozzeria le facce scelte (finestrino) e ritorna (vetro, guarnizione) come bmesh nuovi:
    il vetro è la stessa forma, rientrata di `rientro`; la guarnizione è una striscia scura larga `cornice`
    lungo il bordo del buco, sul piano del vetro. `fianchi`: chiude anche i 3 mm fra la lamiera e la guarnizione
    (se no, guardando di sbieco, si vede attraverso)."""
    facce = [f for f in bm.faces if scelta(f)]
    if not facce:
        raise RuntimeError("finestra vuota: controlla i limiti")
    vetro, guarn = bmesh.new(), bmesh.new()
    mappa = {}
    for f in facce:
        vs = []
        for v in f.verts:
            if v not in mappa:
                mappa[v] = vetro.verts.new(v.co - v.normal * rientro)
            vs.append(mappa[v])
        vetro.faces.new(vs)
    insieme = set(facce)
    for f in facce:
        for e in f.edges:
            if sum(1 for g in e.link_faces if g in insieme) == 1:
                a, b = e.verts
                n = f.normal
                lungo = b.co - a.co
                if lungo.length < 1e-6:
                    continue
                dentro = n.cross(lungo.normalized())            # perpendicolare al bordo, sul piano del vetro
                if dentro.dot(f.calc_center_median() - (a.co + b.co) / 2) < 0:
                    dentro = -dentro
                if dentro.length < 1e-6:
                    continue
                dentro = dentro.normalized() * cornice
                pa, pb = a.co - n * rientro * 0.5, b.co - n * rientro * 0.5
                q = [guarn.verts.new(p) for p in (pa, pb, pb + dentro, pa + dentro)]
                fq = guarn.faces.new(q)
                fq.normal_update()                             # una faccia nuova ha la normale a zero
                if fq.normal.dot(n) < 0:
                    fq.normal_flip()
                if fianchi:
                    fq = guarn.faces.new([guarn.verts.new(p) for p in (a.co, b.co, pb, pa)])
                    fq.normal_update()
                    if fq.normal.dot(dentro) < 0:
                        fq.normal_flip()
    bmesh.ops.delete(bm, geom=facce, context="FACES")
    return vetro, guarn


def parete_interna(bm, spessore=0.025, scelta=None):
    """Copia girata verso dentro della carrozzeria (si vede dai finestrini) + bordi che chiudono lo spessore.
    `scelta`: solo le facce per cui è vera (per esempio non le vasche dei passaruota)."""
    dentro = bmesh.new()
    facce = [f for f in bm.faces if scelta is None or scelta(f)]
    scelte = set(facce)
    vs = {v for f in facce for v in f.verts}

    def verso(v):
        # solo le facce scelte: le guarnizioni dei vetri (girate di 90°) storcerebbero il bordo del guscio
        n = sum((f.normal for f in v.link_faces if f in scelte), Vector())
        return n.normalized() if n.length > 1e-6 else v.normal

    mappa = {v: dentro.verts.new(v.co - verso(v) * spessore) for v in vs}
    for f in facce:
        dentro.faces.new([mappa[v] for v in reversed(f.verts)])
    for e in bm.edges:
        if len(e.link_faces) == 1 and e.verts[0] in mappa and e.verts[1] in mappa:
            a, b = e.verts
            try:
                dentro.faces.new((mappa[b], mappa[a], dentro.verts.new(a.co), dentro.verts.new(b.co)))
            except ValueError:
                pass
    return dentro


def alleggerisci(bm, gradi=2.0):
    """Unisce le facce vicine quasi piane (sotto `gradi` di piega, stesso materiale): stessa forma, meno
    triangoli. Da fare dopo tagli e solchi, prima delle UV."""
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(gradi), verts=bm.verts[:], edges=bm.edges[:],
                             delimit={"MATERIAL"})


def liscia(o, angolo=40, pesata=False, vivi=False, morbidi=None):
    """Ombreggiatura morbida con spigoli vivi oltre `angolo` gradi (come i modelli della serie). `vivi`: restano vivi
    anche gli spigoli già marcati, più piatti di `angolo` (le pieghe della lamiera di `scafo_a_maglia`).
    `pesata`: le facce grandi contano di più (per la scocca delle ricette nuove). Dopo i tagli restano schegge larghe
    un capello con la normale a caso: senza peso storcono la luce delle facce vicine, e sembra un'ammaccatura.
    `morbidi(a, b)`: vero per gli spigoli (punti estremi) da tenere tondi anche se piegano più di `angolo`."""
    marcati = [e.index for e in o.data.edges if e.use_edge_sharp] if vivi else []
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(angolo))
    for i in marcati:
        o.data.edges[i].use_edge_sharp = True
    if morbidi:
        v = o.data.vertices
        for e in o.data.edges:
            if e.use_edge_sharp and morbidi(v[e.vertices[0]].co, v[e.vertices[1]].co):
                e.use_edge_sharp = False
    if pesata:
        m = o.modifiers.new("pesata", "WEIGHTED_NORMAL")
        m.mode, m.weight, m.keep_sharp = "FACE_AREA", 50, True
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=m.name)


def paraurti_a_profilo(pianta, profilo, lato, y_fine, scende=0.0, piega_z=(0.0, 0.0)):
    """Paraurti di plastica che avvolge muso o coda fino ai passaruota (anni '80 e '90): un guscio chiuso da scavare
    poi con `passaruota`, con gli archi della scocca. `pianta` = [(x, y)] del bordo più in fuori visto da sopra,
    dal centro (x = 0) al fianco sinistro; `profilo` = [(z, y)] al centro, letto di fianco, dal basso in alto;
    `lato` = [(z, rientro)] di quanto il fianco sta dentro la pianta a quelle quote (da davanti o da dietro);
    `y_fine`: dove si chiude, dentro il passaruota. `scende`: di quanto la piega (gli anelli fra le due quote
    `piega_z`) si abbassa arrivando al passaruota. Un anello per ogni quota del profilo."""
    y_punta, x_max = pianta[0][1], max(p[0] for p in pianta)
    corsa = abs(pianta[-1][1] - y_punta)
    verso = 1 if y_punta < y_fine else -1
    anelli = []
    for z, y in profilo:
        d, e = abs(y - y_punta), float(np.interp(z, *tab(lato)))
        giro = []
        for px, py in pianta:                # l'anello intero scorre indietro, sempre meno verso il fianco: spostando
            s = abs(py - y_punta)            # i punti lungo la normale gli angoli stretti si incrociano
            k = min(1.0, max(0.0, s / corsa * 1.15 - 0.15))
            giro.append((float(px * (1 - e / x_max)), float(py + verso * d * max(0.0, 1 - s / 0.40) ** 1.5),
                         z - (scende * k if piega_z[0] <= z <= piega_z[1] else 0.0)))
        giro.append((giro[-1][0], y_fine, giro[-1][2]))
        anelli.append(giro + [(-x, yy, zz) for x, yy, zz in reversed(giro[1:])])
    return loft(anelli)


# ---- pezzi comuni delle ricette delle auto (scocca a binari) -------------------------------------------------
def tab(pts):
    """[(a, b)] -> due array in ordine di a, con le a ripetute mediate (i gradini di pixel del tratto)."""
    d = {}
    for a, b in pts:
        d.setdefault(round(a, 4), []).append(b)
    a = np.array(sorted(d))
    return a, np.array([np.mean(d[k]) for k in sorted(d)])


def liscia_linea(pts, passo=0.02, finestra=5, da=None, a=None):
    """Ricampiona una linea [(y, z)] ogni `passo` e la liscia con una media mobile: via i gradini dei pixel."""
    y, z = tab(pts)
    da = y[0] if da is None else da
    a = y[-1] if a is None else a
    ys = np.arange(da, a + 1e-9, passo)
    zs = np.interp(ys, y, z)
    if finestra > 1:
        k = np.ones(finestra) / finestra
        zs = np.convolve(np.pad(zs, finestra // 2, mode="edge"), k, mode="valid")[:len(ys)]
    return [(float(p), float(q)) for p, q in zip(ys, zs)]


class Disegno:
    """Le misure lette dal disegno: `<nome>_disegno.json`, scritto da `Tools/tavola_disegno.py raccogli`.
    `D["ruote"]` dà le voci scritte a mano; i contorni si interrogano in metri:
    `mezza(y)` mezza larghezza da sopra, `fronte(z)` e `dietro(z)` mezza larghezza da davanti e da dietro,
    `sopra(y)` e `sotto(y)` profilo alto e basso del fianco. `linea(nome)` è una linea tracciata, lisciata;
    `vetro(nome)` il poligono di un vetro nella sua vista."""

    def __init__(self, percorso):
        self.d = json.load(open(percorso))
        self._t = {k: tab(v) for k, v in self.d["contorni"].items()}

    def __getitem__(self, k):
        return self.d[k]

    def get(self, k, altrimenti=None):
        return self.d.get(k, altrimenti)

    def _leggi(self, nome, a):
        return float(np.interp(a, *self._t[nome]))

    def mezza(self, y):
        return self._leggi("mezza", y)

    def fronte(self, z):
        return self._leggi("fronte", z)

    def dietro(self, z):
        return self._leggi("dietro", z)

    def sopra(self, y):
        return self._leggi("fianco_sopra", y)

    def sotto(self, y):
        return self._leggi("fianco_sotto", y)

    def punti(self, nome):
        return [tuple(p) for p in self.d["linee"][nome]["punti"]]

    def linea(self, nome, **k):
        return liscia_linea(self.punti(nome), **k)

    def vetro(self, nome):
        return [tuple(p) for p in self.d["vetri"][nome]["punti"]]


UV_INTERNI = (0.625, 0.8125)   # centro del pannello scuro liscio nella texture degli interni (UCB_BOTTOM_GT)


def uv_interni(bm, facce, metro=0.03):
    """UV di sedili, cruscotto e lamiera vista da dentro: proiezione a scatola rimpicciolita dentro il pannello scuro
    liscio della texture degli interni. Con `uv_scatola` le facce cadono a caso sull'atlante (fanalini, pannello
    bianco) e dai vetri si vedono rettangoli chiari."""
    uv = bm.loops.layers.uv.verify()
    for f in facce:
        n = f.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        a, b = [k for k in range(3) if k != ax]
        for l in f.loops:
            c = l.vert.co
            l[uv].uv = (UV_INTERNI[0] + max(-0.11, min(0.11, c[a] * metro)),
                        UV_INTERNI[1] + max(-0.05, min(0.05, (c[b] - (0.6 if b == 2 else 0.0)) * metro)))


def curva(pts):
    """Curva morbida che passa per i punti [(a, b)] senza sorpassarli (cubica monotona a tratti): ritorna la funzione
    b(a), ferma sui valori estremi fuori dai punti. Per piante e profili letti sul disegno a pochi punti: con
    l'interpolazione dritta (`tab` e np.interp) sulla lamiera si vedono le spezzate."""
    x, y = tab(pts)
    if len(x) == 1:
        return lambda a: float(y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(a):
        a = min(max(a, x[0]), x[-1])
        i = min(int(np.searchsorted(x, a, side="right")) - 1, len(h) - 1)
        t = (a - x[i]) / h[i]
        return float(y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 +
                     y[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1))
    return f


def scafo_a_maglia(maglia, colmo=None, vivi=(), vive=(), materiale=None):
    """Carrozzeria tonda fatta di linee che le girano tutt'attorno (500, maggiolini, auto anni '50): dove una piega o
    una cucitura corre sui fianchi E gira attorno a muso e coda, le sezioni di `scafo_a_binari` lì si schiacciano.
    `maglia[k][j]` = punto (x, y, z) della metà sinistra: `k` = anello, dal fondo al tetto; `j` = colonna, dal centro
    del muso (x = 0) lungo il fianco al centro della coda (x = 0), lo stesso numero in ogni anello. Le colonne si
    scelgono sulle linee che salgono: angolo del muso - piega del cofano - montante A è una colonna sola.
    Specchia, chiude il fondo (piano) e il tetto: `colmo(y)` = quota della mezzeria del tetto fra le due metà
    dell'ultimo anello. `vivi` = anelli e `vive` = colonne da marcare a spigolo vivo (vedi `liscia(vivi=True)`).
    `materiale(k, j)` = indice del materiale della faccia fra gli anelli k, k+1 e le colonne j, j+1: una cucitura che
    corre lungo un anello (il bordo del cofano) è una striscia sottile di facce nere, senza tagliare la lamiera."""
    bm = bmesh.new()
    M = len(maglia[0])
    if any(len(a) != M for a in maglia):
        raise ValueError("anelli con un numero di colonne diverso")
    giri = []
    for a in maglia:
        sx = [bm.verts.new(p) for p in a]
        dx = [sx[j] if j in (0, M - 1) else bm.verts.new((-a[j][0], a[j][1], a[j][2])) for j in range(M)]
        giri.append((sx, dx))
    for k in range(len(giri) - 1):
        for (a, b), verso in ((((giri[k][0]), giri[k + 1][0]), 1), ((giri[k][1], giri[k + 1][1]), -1)):
            for j in range(M - 1):
                q = [a[j], a[j + 1], b[j + 1], b[j]]
                f = bm.faces.new(q if verso > 0 else q[::-1])
                if materiale:
                    f.material_index = materiale(k, j)

    def tappo(sx, dx, z_mezzo):
        """Strisce da un fianco all'altro; davanti e dietro, dove la colonna guarda in avanti, un poligono solo."""
        a = max(range(1, M // 2), key=lambda j: sx[j].co.x / (1 + 9 * max(0.0, sx[j].co.y - sx[0].co.y)))
        b = max(range(M // 2, M - 1), key=lambda j: sx[j].co.x / (1 + 9 * max(0.0, sx[M - 1].co.y - sx[j].co.y)))
        mezzo = {j: bm.verts.new((0.0, sx[j].co.y, z_mezzo(sx[j].co.y))) if z_mezzo else None for j in range(a, b + 1)}
        fila = lambda j: [v for v in (sx[j], mezzo[j], dx[j]) if v is not None]
        for j in range(a, b):
            p, q = fila(j), fila(j + 1)
            for i in range(len(p) - 1):
                bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
        for giro in ([sx[j] for j in range(a + 1)] + fila(a)[1:] + [dx[j] for j in range(a - 1, 0, -1)],
                     [sx[j] for j in range(b, M)] + [dx[j] for j in range(M - 2, b, -1)] + fila(b)[1:][::-1]):
            bmesh.ops.triangulate(bm, faces=[bm.faces.new(giro)], ngon_method="BEAUTY")
    tappo(*giri[0], None)
    tappo(*giri[-1], colmo)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f.calc_center_median() - Vector((0, f.calc_center_median().y, 0.6))).dot(f.normal) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for lati in [[(g[j], g[j + 1]) for k in vivi for g in giri[k] for j in range(M - 1)],
                 [(giri[k][i][j], giri[k + 1][i][j]) for j in vive for i in (0, 1) for k in range(len(giri) - 1)]]:
        for a, b in lati:
            e = bm.edges.get((a, b))
            if e:
                e.smooth = False
    return bm


def tappi_in_triangoli(bm):
    """Subito dopo `scafo_a_binari`: le facce davanti e dietro escono come un poligono solo, e i tagli di griglia,
    fari e targa sborderebbero fino agli angoli. In triangoli."""
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY",
                          ngon_method="BEAUTY")


def apri_vetri(off, bm, prove, convesso=False):
    """Apre i vetri: `prove` = [(nome del pezzo, poligono, vista, segno, scelta delle facce)]. Taglio intero
    (non locale: sulle facce larghe del tetto il coltello locale fa vetri a gradini), soglia bassa per parabrezza
    e lunotto inclinati. Crea i pezzi di vetro e unisce le guarnizioni scure alla carrozzeria.
    I vetri degli sportelli davanti si chiamano Glass_Driver (sinistra) e Glass_Passanger (destra): il convertitore
    li affida agli sportelli che si aprono (linea del taglio in Modelli/sportelli.json).
    `convesso`: come in `taglia_vista`; per le ricette nuove conviene sempre (i contorni letti da `vetri` lo sono)."""
    guarnizioni = []
    for nome, poli, vista, s, scelta in prove:
        facce = set(taglia_vista(bm, poli, vista, s, scelta, locale=False, soglia=0.25 if vista == "fianco" else 0.08,
                                 convesso=convesso))
        if not facce:
            raise RuntimeError(f"{nome}: il poligono non trova la carrozzeria (controlla la scelta delle facce)")
        vetro, guarn = apri_finestra(bm, lambda f: f in facce, fianchi=convesso)
        off.oggetto(nome, vetro, off.m("vetro"))
        guarnizioni.append(guarn)
    for g in guarnizioni:
        unisci(bm, g, 1)
    bm.normal_update()


def scurisci_fondo(bm, dentro, y0, y1, z_max=0.33, soglia=0.09, materiale=1):
    """Il fondo scuro come nella serie: le facce girate in giù, sotto `z_max`, fra `y0` e `y1`, che arrivano
    almeno `soglia` metri dentro il fianco (`dentro(v)` = larghezza della scocca meno |x| del vertice).
    La soglia sotto le porte e il giro sotto muso e coda restano in tinta: scegliendo solo con la pendenza
    la soglia cambia colore a metà porta e gli spigoli tondi fanno una scaletta."""
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.z < -0.6 and c.z < z_max and y0 < c.y < y1 and max(dentro(v) for v in f.verts) > soglia:
            f.material_index = materiale


def guscio_interno(off, bm, archi, z_min=0.30, gradi=4.0, serve=None, materiali=(0,)):
    """`Interior_Shell`: la lamiera vista da dentro, scura. Da chiamare DOPO `alleggerisci(bm)` (se no pesa il
    triplo). Le facce si scelgono dai vertici e non dal centro: dopo `alleggerisci` la fiancata è una faccia sola
    e il suo centro può cadere vicino al passaruota. `archi` = [(y, z, r, ...)] dei passaruota (le vasche restano
    fuori). `serve(faccia)`: falso per la lamiera che dai vetri non si vede mai (vano motore, baule sotto la
    cappelliera): lì il guscio non si fa. Il convertitore non lo semplifica (a 2,5 cm dalla lamiera la bucherebbe),
    quindi i suoi triangoli arrivano tutti in gioco.
    `materiali`: gli indici di materiale da coprire (di serie la vernice; anche le guarnizioni larghe attorno ai
    vetri, se la ricetta le fa sulla lamiera: se no da dentro resta una fessura)."""
    vicino = lambda c: any(math.hypot(c.y - a[0], c.z - a[1]) < a[2] + 0.08 for a in archi)
    g = parete_interna(bm, scelta=lambda f: f.material_index in materiali and max(v.co.z for v in f.verts) > z_min and
                       not all(vicino(v.co) for v in f.verts) and (serve is None or serve(f)))
    alleggerisci(g, gradi)
    g.normal_update()
    uv_interni(g, g.faces)
    return off.oggetto("Interior_Shell", g, off.m("interni"))


RETT_PIANALE = (4 / 2048, 1 - 1533 / 2048, 1703 / 2048, 1 - 1027 / 2048)   # il pianale nella texture UCB_BOTTOM_GT
UV_SOTTO = (0.62, 0.81)                                                     # grigio scuro della stessa texture


def sottoscocca(off, y0, y1, mezza, z, assi, motore="davanti", trazione="davanti", scarico=1, luce=0.14,
                nome="Bottom"):
    """Il sotto del mezzo (`Bottom`): si vede quando l'auto si ribalta, e nella serie c'è sempre.
    Pianale con la texture del pianale della serie, fra `y0` e `y1`, mezza larghezza `mezza(y)` e quota `z(y)`
    (numeri o funzioni: di solito il bordo del fondo della scocca, 1 cm più su); assali (`assi` =
    [(y, z del centro ruota, carreggiata)]), coppa del motore e cambio dalla parte del `motore` ("davanti" o
    "dietro"), albero e differenziale se la `trazione` è dall'altra parte, scarico col silenziatore sul lato
    `scarico` (+1 sinistra), serbatoio. Niente scende sotto `luce` (altezza da terra della scheda).
    Circa 450 triangoli."""
    fz = z if callable(z) else (lambda y: z)
    fw = mezza if callable(mezza) else (lambda y: mezza)
    bm = bmesh.new()
    ys = np.linspace(y0, y1, 9)
    righe = [[bm.verts.new((x * fw(float(y)), float(y), fz(float(y)))) for x in (-1.0, -0.35, 0.35, 1.0)] for y in ys]
    piano = []
    for a, b in zip(righe, righe[1:]):
        for k in range(3):
            piano.append(bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])))     # normale in giù
    uv_piano(bm, piano, (0, 1, 0), (1, 0, 0), RETT_PIANALE)
    prima = set(bm.faces)
    ym = (y0 + y1) / 2
    for y, zr, car in assi:
        zz = max(zr, 0.16)
        tubo(bm, (-car / 2 + 0.06, y, zz), (car / 2 - 0.06, y, zz), 0.028, seg=6)
        for sx in (1, -1):                                                     # bracci verso il pianale
            tubo(bm, (sx * (car / 2 - 0.10), y, zz), (sx * 0.22, y + (0.22 if y < ym else -0.22), fz(y) - 0.02), 0.018, seg=5)
    davanti = motore == "davanti"
    ya = min(a[0] for a in assi) if davanti else max(a[0] for a in assi)        # asse dalla parte del motore
    yt = max(a[0] for a in assi) if davanti else min(a[0] for a in assi)
    s = 1 if davanti else -1
    zp = fz(ya)
    scatola(bm, -0.22, 0.16, ya - 0.20, ya + 0.20, zp - 0.10, zp + 0.02, smusso=0.03)             # coppa
    scatola(bm, -0.11, 0.11, ya + s * 0.20, ya + s * 0.52, zp - 0.07, zp + 0.02, smusso=0.03)     # cambio
    if (trazione == "davanti") != davanti:                                       # albero e differenziale
        tubo(bm, (0, ya + s * 0.52, zp - 0.03), (0, yt, max(assi[0][1], 0.16)), 0.022, seg=6)
        scatola(bm, -0.09, 0.09, yt - 0.10, yt + 0.10, max(assi[0][1], 0.16) - 0.09, max(assi[0][1], 0.16) + 0.09,
                smusso=0.04)
    xs = scarico * 0.26
    coda = y1 - 0.02
    if davanti:
        tubo(bm, (xs * 0.4, ya + 0.22, zp - 0.05), (xs, ym - 0.2, fz(ym) - 0.05), 0.020, seg=6)
        tubo(bm, (xs, ym - 0.2, fz(ym) - 0.05), (xs, yt - 0.30, fz(yt) - 0.05), 0.020, seg=6)
        ysil = yt + 0.18
    else:
        ysil = ya + 0.30
    tubo(bm, (xs, ysil - 0.26, fz(ysil) - 0.07), (xs, ysil + 0.16, fz(ysil) - 0.07), 0.065, seg=8)   # silenziatore
    tubo(bm, (xs, ysil + 0.16, fz(ysil) - 0.07), (xs, coda, fz(coda) - 0.05), 0.022, seg=6)          # terminale
    yser = yt - 0.42 if davanti else min(a[0] for a in assi) + 0.30                                  # serbatoio
    scatola(bm, -scarico * 0.38, -scarico * 0.02, yser - 0.18, yser + 0.18, fz(yser) - 0.07, fz(yser) + 0.02,
            smusso=0.03)
    nuove = [f for f in bm.faces if f not in prima]
    for v in {v for f in nuove for v in f.verts}:
        v.co.z = max(v.co.z, luce)
    uv_punto(bm, nuove, UV_SOTTO)
    bm.normal_update()
    return off.oggetto(nome, bm, off.m("sotto"))
