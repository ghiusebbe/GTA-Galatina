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


def _media(v, n):
    """Media mobile (toglie il rumore dei pixel del disegno)."""
    v = np.asarray(v, dtype=float)
    if n <= 1 or len(v) < n:
        return v
    k = np.ones(n) / n
    p = np.pad(v, (n // 2, n - 1 - n // 2), mode="edge")
    return np.convolve(p, k, mode="valid")


def scafo_da_viste(prof, passo_z=0.03, griglia_y=None, media=7):
    """Carrozzeria uguale a un disegno in proiezione ortogonale: è la parte comune alle tre viste (fianco, fronte,
    sopra), costruita a fette orizzontali. `prof` viene da Tools/sagome_da_proiezioni.py:
      fette  [(z, y muso, y retro, mezza larghezza vista di fronte), ...] una per riga del disegno
      pianta [(y, mezza larghezza vista da sopra), ...]
    Ogni fetta: da y muso a y retro, larga quanto il minimo fra fronte (a quella z) e sopra (a quella y).
    Tutte le fette hanno gli stessi punti in y (griglia comune, schiacciata dentro la fetta): poi i doppioni
    si fondono e le facce piane si uniscono."""
    f = sorted(prof["fette"])
    z = np.array([r[0] for r in f])
    yd, yr, w = (_media([r[i] for r in f], media) for i in (1, 2, 3))
    pi = sorted(prof["pianta"])
    py = np.array([r[0] for r in pi])
    pt = _media([r[1] for r in pi], media)
    if griglia_y is None:
        a, b = yd.min(), yr.max()
        griglia_y = sorted(set(np.round(np.concatenate([np.arange(a, a + 0.68, 0.025),
                                                         np.arange(a + 0.68, b, 0.06), [b]]), 4)))
    livelli = list(np.arange(z.min(), z.max(), passo_z)) + [z.max()]
    fette = []
    for zz in livelli:
        y0, y1, ww = (float(np.interp(zz, z, v)) for v in (yd, yr, w))
        ys = [min(max(g, y0), y1) for g in griglia_y]
        ys[0], ys[-1] = y0, y1
        hw = [max(0.004, min(ww, float(np.interp(y, py, pt)))) for y in ys]
        pts = [(h, y) for h, y in zip(hw, ys)] + [(-h, y) for h, y in reversed(list(zip(hw, ys)))]
        fette.append((float(zz), pts))
    bm = guscio_a_fette(fette)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0005)
    bmesh.ops.dissolve_limit(bm, verts=bm.verts, edges=bm.edges, angle_limit=math.radians(1.5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


class Sagome:
    """Misure lette dai profili di `scafo_da_viste`, per appoggiare i dettagli sulla carrozzeria."""
    def __init__(self, prof, media=7):
        f = sorted(prof["fette"])
        self.z = np.array([r[0] for r in f])
        self.yd, self.yr, self.w = (_media([r[i] for r in f], media) for i in (1, 2, 3))
        pi = sorted(prof["pianta"])
        self.py = np.array([r[0] for r in pi])
        self.pt = _media([r[1] for r in pi], media)

    def muso(self, z):
        return float(np.interp(z, self.z, self.yd))

    def retro(self, z):
        return float(np.interp(z, self.z, self.yr))

    def mezza(self, z, y=None):
        w = float(np.interp(z, self.z, self.w))
        return w if y is None else min(w, float(np.interp(y, self.py, self.pt)))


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
