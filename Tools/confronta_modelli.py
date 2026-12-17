"""Confronta due veicoli nel formato della serie (zip glTF, come in Modelli/veicoli_esterni/): quanto si somigliano.

Serve a misurare un veicolo fatto in officina (Modelli/officina/) contro quello vero della serie, o due versioni
dello stesso veicolo. Scrive nella cartella di uscita:
- `sagome_<vista>.png` (fianco, fronte, sopra): grigio = tutti e due, rosso = solo A, blu = solo B; e la
  percentuale di sovrapposizione (intersezione / unione) per vista;
- `scarti_<vista>.png` (fianco, sopra): i punti della carrozzeria di A colorati per distanza dalla carrozzeria
  di B (verde fino a 1 cm, giallo 3 cm, rosso da 6 cm in su);
- `render_<A|B>_<inquadratura>.png`: le due auto nelle stesse inquadrature, con la stessa luce;
- `confronto.json`: misure d'ingombro, sovrapposizioni, distanze (media, mediana, 90%) nei due versi e
  triangoli pezzo per pezzo (i pezzi del gioco, come li chiama Modelli/veicoli_esterni.py).

Le due auto vengono girate col muso verso -Y, centrate e appoggiate a terra (z = 0 sotto le ruote).
Le distanze si misurano fra i punti della carrozzeria (tutto tranne ruote, interni e sotto) che si vedono da
fuori, e la superficie dell'altra auto (tutto tranne gli interni).

Uso: blender -b --python Tools/confronta_modelli.py -- <A.zip> <muso A> <B.zip> <muso B> <cartella>
     muso = da che parte guarda il davanti dopo l'import (+X, -X, +Y, -Y), come "muso" in veicoli_esterni.json
"""
import json
import math
import os
import shutil
import sys
import tempfile
import zipfile

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "Modelli"))
import veicoli_esterni as ve                                    # noqa: E402  (nomi dei pezzi del gioco)

PX_M = 200                                                      # pixel per metro delle sagome
GIRI = {"-Y": 0.0, "+X": -90.0, "+Y": 180.0, "-X": 90.0}        # gradi attorno a Z per portare il muso a -Y
FUORI = {"Interni", "DettagliScocca", "Ruota", None}            # non contano per la distanza fra carrozzerie


def pezzo(nome):
    return "Ruota" if ve.RUOTA.search(nome) else ve.regola(nome)[0]


def carica(zip_path, muso, tag):
    """Importa il glTF dello zip; ritorna (radice, triangoli N x 3 x 3, pezzo per triangolo, oggetti)."""
    cartella = tempfile.mkdtemp(prefix=f"confronto_{tag}_")
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(cartella)
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(cartella, "scene.gltf"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    radice = bpy.data.objects.new(f"radice_{tag}", None)
    bpy.context.scene.collection.objects.link(radice)
    for o in nuovi:
        if o.parent is None:
            o.parent = radice
    bpy.context.view_layer.update()
    giro = Matrix.Rotation(math.radians(GIRI[muso]), 4, "Z")
    dg = bpy.context.evaluated_depsgraph_get()
    tri, nomi = [], []
    for o in nuovi:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.calc_loop_triangles()
        m = giro @ o.matrix_world
        vs = np.array([tuple(m @ v.co) for v in me.vertices])
        for t in me.loop_triangles:
            tri.append(vs[list(t.vertices)])
            nomi.append(pezzo(o.name))
        oe.to_mesh_clear()
    tri = np.array(tri)
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    sposta = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    tri = tri + sposta
    radice.matrix_world = Matrix.Translation(Vector(sposta)) @ giro
    shutil.rmtree(cartella, ignore_errors=True)
    return radice, tri, np.array(nomi, dtype=object), [o for o in nuovi if o.type == "MESH"]


# ---- sagome con Workbench (veloce): camera ortogonale, sfondo trasparente -> maschera -------------------------
VISTE_SAGOMA = {"fianco": ((6.0, 0.0, 0.0), (0.0, 0.0, 1.0)), "fronte": ((0.0, -6.0, 0.0), (0.0, 0.0, 1.0)),
                "sopra": ((0.0, 0.0, 6.0), (0.0, -1.0, 0.0))}


def maschera(oggetti, vista, cartella, centro, lato_m):
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o not in oggetti
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = int(lato_m * PX_M)
    cam = sc.camera
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = lato_m
    pos, su = VISTE_SAGOMA[vista]
    cam.location = Vector(centro) + Vector(pos)
    cam.rotation_euler = (Vector(centro) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if vista == "sopra":
        cam.rotation_euler = (0.0, 0.0, 0.0)
    out = os.path.join(cartella, f"_maschera_{vista}.png")
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(out)
    a = np.array(img.pixels[:]).reshape(img.size[1], img.size[0], 4)[::-1, :, 3] > 0.5
    bpy.data.images.remove(img)
    os.remove(out)
    return a


def salva_png(arr, percorso):
    """arr: H x W x 3 in 0..255 (riga 0 in alto)."""
    h, w, _ = arr.shape
    img = bpy.data.images.new("out", w, h, alpha=True)
    px = np.ones((h, w, 4), np.float32)
    px[:, :, :3] = arr[::-1] / 255.0
    img.pixels[:] = px.ravel()
    img.filepath_raw = percorso
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


# ---- distanze fra le carrozzerie ------------------------------------------------------------------------------
def punti_su(tri, n=20000, seme=1):
    """Punti a caso sulla superficie (fitti uguali ovunque) e la normale del triangolo di ognuno."""
    rng = np.random.default_rng(seme)
    cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    aree = 0.5 * np.linalg.norm(cr, axis=1)
    k = rng.choice(len(tri), size=n, p=aree / aree.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s = np.sqrt(r1)
    p = (1 - s)[:, None] * tri[k, 0] + (s * (1 - r2))[:, None] * tri[k, 1] + (s * r2)[:, None] * tri[k, 2]
    return p, cr[k] / np.maximum(np.linalg.norm(cr[k], axis=1, keepdims=True), 1e-12)


DIREZIONI = [Vector(d) for d in ((0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0.7, 0, 0.7),
                                 (-0.7, 0, 0.7), (0, 0.7, 0.7), (0, -0.7, 0.7))]


def visibili(punti, normali, alb_tutto):
    """Vero per i punti che si vedono da fuori (da sopra, dai lati, davanti o dietro): la carrozzeria vera, non
    il fondo, l'interno dei passaruota o le facce nascoste dietro altri pezzi."""
    ok = np.zeros(len(punti), bool)
    for i, (p, n) in enumerate(zip(punti, normali)):
        p, n = Vector(p), Vector(n)
        for d in DIREZIONI:
            if abs(d.dot(n)) < 0.05:
                continue
            dd = d if d.dot(n) > 0 else None             # la faccia può guardare dall'altra parte (normali girate)
            if dd is None:
                continue
            if alb_tutto.ray_cast(p + dd * 0.004, dd, 20.0)[0] is None:
                ok[i] = True
                break
        if not ok[i]:
            for d in DIREZIONI:                          # normali girate: prova anche dall'altra faccia
                if -d.dot(n) > 0.05 and alb_tutto.ray_cast(p + d * 0.004, d, 20.0)[0] is None:
                    ok[i] = True
                    break
    return ok


def albero(tri):
    vs = tri.reshape(-1, 3)
    return BVHTree.FromPolygons([tuple(v) for v in vs], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tri))])


def distanze(punti, alb):
    return np.array([(Vector(p) - alb.find_nearest(Vector(p))[0]).length for p in punti])


def colore_scarto(d):
    t = np.clip(d / 0.06, 0, 1)
    r = np.clip(2 * t, 0, 1)
    g = np.clip(2 - 2 * t, 0, 1) * np.where(d < 0.01, 1.0, 0.85)
    return np.stack([r, g, np.zeros_like(t)], 1) * 230


def mappa_scarti(punti, d, vista, percorso):
    a, b = {"fianco": (1, 2), "sopra": (1, 0)}[vista]
    W, H = int(4.4 * PX_M), int(2.0 * PX_M)
    img = np.full((H, W, 3), 255.0)
    u = (punti[:, a] + 2.2) * PX_M
    v = (punti[:, b] + 0.1) * PX_M if vista == "fianco" else (punti[:, b] + 1.0) * PX_M
    ordine = np.argsort(d)                                       # i punti lontani disegnati sopra
    col = colore_scarto(d)
    for i in ordine:
        x, y = int(u[i]), H - 1 - int(v[i]) if vista == "fianco" else int(v[i])
        img[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2] = col[i]
    salva_png(img, percorso)


# ---- render nelle stesse inquadrature -------------------------------------------------------------------------
INQUADRATURE = {"av": (5.2, -6.2, 2.1), "di": (-5.0, 6.4, 2.3), "fianco": (8.5, 0.0, 0.9)}


def prepara_luce():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.88, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sc.collection.objects.link(sole)
    sole.data.energy = 3.5
    sole.rotation_euler = (math.radians(50), 0, math.radians(35))


def render(oggetti, cartella, tag):
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o not in oggetti
    motori = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in motori else "BLENDER_EEVEE"
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 900, 560
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    cam = sc.camera
    cam.data.type = "PERSP"
    cam.data.lens = 50
    for nome, pos in INQUADRATURE.items():
        cam.location = Vector(pos)
        cam.rotation_euler = (Vector((0, 0, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(cartella, f"render_{tag}_{nome}.png")
        bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    za, ma, zb, mb, cartella = argv[:5]
    os.makedirs(cartella, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    _, ta, pa, oa = carica(za, ma, "A")
    _, tb, pb, ob = carica(zb, mb, "B")
    esito = {"A": os.path.basename(za), "B": os.path.basename(zb), "ingombro_m": {}, "sagome_%": {},
             "distanza_mm": {}, "triangoli": {}}
    for tag, t in (("A", ta), ("B", tb)):
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        esito["ingombro_m"][tag] = {"larghezza": round(hi[0] - lo[0], 3), "lunghezza": round(hi[1] - lo[1], 3),
                                    "altezza": round(hi[2] - lo[2], 3)}
    # sagome
    for vista, centro in (("fianco", (0, 0, 0.75)), ("fronte", (0, 0, 0.75)), ("sopra", (0, 0, 0))):
        A = maschera(oa, vista, cartella, centro, 4.4)
        B = maschera(ob, vista, cartella, centro, 4.4)
        esito["sagome_%"][vista] = round(100.0 * (A & B).sum() / max((A | B).sum(), 1), 1)
        img = np.full(A.shape + (3,), 255.0)
        img[A & B] = (150, 150, 150)
        img[A & ~B] = (225, 60, 60)
        img[B & ~A] = (60, 90, 230)
        salva_png(img, os.path.join(cartella, f"sagome_{vista}.png"))
    # distanze fra le carrozzerie: solo i punti che si vedono da fuori (niente fondo, vasche, interni)
    ca, cb = ta[[p not in FUORI for p in pa]], tb[[p not in FUORI for p in pb]]
    pa_, na = punti_su(ca)
    pb_, nb = punti_su(cb, seme=2)
    pa_ = pa_[visibili(pa_, na, albero(ta))]
    pb_ = pb_[visibili(pb_, nb, albero(tb))]
    sup_a, sup_b = ta[[p != "Interni" for p in pa]], tb[[p != "Interni" for p in pb]]
    da, db = distanze(pa_, albero(sup_b)), distanze(pb_, albero(sup_a))
    for tag, d in (("A_verso_B", da), ("B_verso_A", db)):
        esito["distanza_mm"][tag] = {"media": round(1000 * d.mean(), 1), "mediana": round(1000 * np.median(d), 1),
                                     "90%": round(1000 * np.percentile(d, 90), 1),
                                     "entro_1cm_%": round(100.0 * (d < 0.01).mean(), 1),
                                     "entro_3cm_%": round(100.0 * (d < 0.03).mean(), 1)}
    for vista in ("fianco", "sopra"):
        mappa_scarti(pa_, da, vista, os.path.join(cartella, f"scarti_{vista}.png"))
    # triangoli pezzo per pezzo
    for tag, p in (("A", pa), ("B", pb)):
        conti = {}
        for x in p:
            conti[str(x)] = conti.get(str(x), 0) + 1
        conti["totale"] = int(len(p))
        esito["triangoli"][tag] = dict(sorted(conti.items()))
    # render
    prepara_luce()
    terra = bpy.data.meshes.new("terra")
    terra.from_pydata([(-15, -15, 0), (15, -15, 0), (15, 15, 0), (-15, 15, 0)], [], [(0, 1, 2, 3)])
    ot = bpy.data.objects.new("terra", terra)
    sc.collection.objects.link(ot)
    render(oa + [ot], cartella, "A")
    render(ob + [ot], cartella, "B")
    with open(os.path.join(cartella, "confronto.json"), "w") as f:
        json.dump(esito, f, ensure_ascii=False, indent=1)
    print(json.dumps(esito, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
