"""Officina: attrezzi per fare veicoli NOSTRI nello stesso formato dei modelli "Low poly model" della serie
Sketchfab (Daniel Zhabotinsky), così passano dallo stesso convertitore (Modelli/veicoli_esterni.py) e
escono identici agli altri: stessi nomi dei pezzi, stesse texture comuni del "Low Poly Car material System"
(Modelli/veicoli_esterni/low_poly_car_material_system.zip), stessi sportelli, targa, ruote e budget.

Una ricetta (es. Modelli/officina/ape50.py) chiama questi attrezzi e alla fine `esporta_zip`: lo zip va in
Modelli/veicoli_esterni/ e la sua voce in Modelli/veicoli_esterni.json, come un modello scaricato.

Convenzioni (come i modelli della serie dopo il convertitore): metri veri, muso verso -Y, sinistra = +X,
terra a z = 0. Nomi dei pezzi che il convertitore riconosce (vedi REGOLE in veicoli_esterni.py):
  Body (carrozzeria, materiale *_Bodymat), Glass_Driver / Glass_Passanger (vetri degli sportelli: servono per
  ritagliare gli sportelli), Windshield, Glass_Rear, Headlights, Blinkers, Taillights, Numberplate_*,
  Interior*, Bottom*/Suspension*, *Trim* (guarnizioni), Wheel_FL/FR/RL/RR.

Uso: blender -b --python Modelli/officina/<ricetta>.py
"""
import math
import os
import shutil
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
}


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
    def esporta_zip(self, nome_zip):
        for o in self._raccolta:
            bpy.data.objects.remove(o, do_unlink=True)
        for o in list(bpy.context.scene.objects):
            if o not in self.pezzi:
                bpy.data.objects.remove(o, do_unlink=True)
        out = tempfile.mkdtemp(prefix="officina_out_")
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, "scene.gltf"), export_format="GLTF_SEPARATE",
                                  export_texture_dir="textures", use_selection=True, export_yup=True)
        dest = os.path.join(SORGENTI, nome_zip)
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
            for radice, _, files in os.walk(out):
                for f in files:
                    p = os.path.join(radice, f)
                    z.write(p, os.path.relpath(p, out))
        shutil.rmtree(out, ignore_errors=True)
        tris = sum(len(p.vertices) - 2 for o in self.pezzi for p in o.data.polygons)
        print(f"[officina] {nome_zip}: {len(self.pezzi)} pezzi, {tris} triangoli")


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


def passaruota(bm, ruote, seg=24, x_fuori=0.93):
    """Taglia i passaruota nella carrozzeria: per ogni ruota (y, z, raggio, x_dentro) un cilindro lungo X da
    ±x_dentro verso fuori, a destra e a sinistra. Ritorna (carrozzeria nuova, vasche dei passaruota), le vasche
    sono il mezzo cilindro dentro l'arco (materiale del sotto), da x_dentro a `x_fuori` (appena dentro la fiancata)."""
    cilindri = []
    vasche = bmesh.new()
    for y, z, r, xd in ruote:
        for s in (1, -1):
            c = bmesh.new()
            giro = [(y + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg))
                    for i in range(seg)]
            _prisma(c, giro, 0, *sorted((s * xd, s * 3.0)))
            cilindri.append(c)
            # vasca: mezzo cilindro sopra il mozzo, da x_dentro a x_fuori
            anelli = []
            for i in range(seg // 2 + 3):
                a = math.pi * (i - 1) / (seg // 2)
                anelli.append([(s * xd, y + r * 0.995 * math.cos(a), z + r * 0.995 * math.sin(a)),
                               (s * x_fuori, y + r * 0.995 * math.cos(a), z + r * 0.995 * math.sin(a))])
            vv = [[vasche.verts.new(p) for p in a] for a in anelli]
            for a, b in zip(vv, vv[1:]):
                f = vasche.faces.new((a[0], a[1], b[1], b[0]))
                if (f.calc_center_median() - Vector((s * xd, y, z))).dot(f.normal) > 0:
                    f.normal_flip()
            fondo = [vasche.verts.new((s * xd, y + r * math.cos(math.pi * i / (seg // 2)),
                                       z + r * math.sin(math.pi * i / (seg // 2)))) for i in range(seg // 2 + 1)]
            f = vasche.faces.new(fondo)
            if f.normal.x * s < 0:
                f.normal_flip()
    out = _booleano(bm, cilindri)
    for c in cilindri:
        c.free()
    bm.free()
    return out, vasche


def taglia_vista(bm, poli, vista, segno=1, scelta=None):
    """Taglia la carrozzeria lungo i lati del poligono `poli` (coordinate della vista: fianco (y, z), fronte e
    dietro (x, z), sopra (x, y)), solo sulle facce che guardano verso chi osserva (o scelte da `scelta`), e ritorna
    le facce che stanno dentro il poligono: per finestrini, sportelli, pannelli disegnati sulla vista."""
    d = _direzione(vista, segno)
    (a, b), _ = _VISTE[vista]
    def guarda(f):
        return f.normal.dot(d) > 0.25 and (scelta is None or scelta(f))
    for i in range(len(poli)):
        (u0, v0), (u1, v1) = poli[i - 1], poli[i]
        p0, p1 = _da_vista(vista, u0, v0, 0), _da_vista(vista, u1, v1, 0)
        no = (p1 - p0).cross(d)
        if no.length < 1e-9:
            continue
        bm.normal_update()
        facce = [f for f in bm.faces if guarda(f)]
        geom = list({v for f in facce for v in f.verts}) + list({e for f in facce for e in f.edges}) + facce
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=no.normalized())
    bm.normal_update()
    return [f for f in bm.faces if guarda(f) and _dentro((f.calc_center_median()[a], f.calc_center_median()[b]), poli)]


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
            origine = _da_vista(vista, uu, vv, 0) + d * 5.0
            hit, no, _, _ = albero.ray_cast(origine, -d, 10.0)
            if hit is None:
                out.free()
                return None
            giro.append(out.verts.new(hit + no * scostamento))
        giri.append(giro)
    origine = _da_vista(vista, cu, cv, 0) + d * 5.0
    hit, no, _, _ = albero.ray_cast(origine, -d, 10.0)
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


def tubo(bm, a, b, r, seg=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation((a + b) / 2) @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length, matrix=m)


def disco(bm, centro, normale, r, seg=16, spessore=0.02):
    """Cilindro corto (fari, fanalini): faccia davanti verso `normale`."""
    n = Vector(normale).normalized()
    rot = n.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation(Vector(centro) - n * spessore / 2) @ rot
    r_ = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=spessore, matrix=m)
    bm.normal_update()
    return r_["verts"]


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


def apri_finestra(bm, scelta, rientro=0.006, cornice=0.016):
    """Toglie dalla carrozzeria le facce scelte (finestrino) e ritorna (vetro, guarnizione) come bmesh nuovi:
    il vetro è la stessa forma, rientrata di `rientro`; la guarnizione è una striscia scura larga `cornice`
    lungo il bordo del buco, sul piano del vetro."""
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
                dentro = f.calc_center_median() - (a.co + b.co) / 2
                n = f.normal
                dentro = (dentro - n * dentro.dot(n))
                if dentro.length < 1e-6:
                    continue
                dentro = dentro.normalized() * cornice
                pa, pb = a.co - n * rientro * 0.5, b.co - n * rientro * 0.5
                q = [guarn.verts.new(p) for p in (pa, pb, pb + dentro, pa + dentro)]
                fq = guarn.faces.new(q)
                if fq.normal.dot(n) < 0:
                    fq.normal_flip()
    bmesh.ops.delete(bm, geom=facce, context="FACES")
    return vetro, guarn


def parete_interna(bm, spessore=0.025):
    """Copia girata verso dentro della carrozzeria (si vede dai finestrini) + bordi che chiudono lo spessore."""
    dentro = bmesh.new()
    mappa = {v: dentro.verts.new(v.co - v.normal * spessore) for v in bm.verts}
    for f in bm.faces:
        dentro.faces.new([mappa[v] for v in reversed(f.verts)])
    for e in bm.edges:
        if len(e.link_faces) == 1:
            a, b = e.verts
            try:
                dentro.faces.new((mappa[b], mappa[a], dentro.verts.new(a.co), dentro.verts.new(b.co)))
            except ValueError:
                pass
    return dentro


def liscia(o, angolo=40):
    """Ombreggiatura morbida con spigoli vivi oltre `angolo` gradi (come i modelli della serie)."""
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(angolo))
