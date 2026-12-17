"""Confronta due veicoli nel formato della serie (zip glTF, come in Modelli/veicoli_esterni/): quanto si somigliano.

Serve a misurare un veicolo fatto in officina (Modelli/officina/) contro quello vero della serie, o due versioni
dello stesso veicolo. Scrive nella cartella di uscita:
- `sagome_<vista>.png` (fianco, fronte, sopra): grigio = tutti e due, rosso = solo A, blu = solo B; e la
  percentuale di sovrapposizione (intersezione / unione) per vista;
- `scarti_<vista>.png` (fianco, sopra): i punti della carrozzeria di A colorati per distanza dalla carrozzeria
  di B (verde fino a 1 cm, giallo 3 cm, rosso da 6 cm in su);
- `render_<A|B>_<inquadratura>.png`: le due auto nelle stesse inquadrature, con la stessa luce;
- `confronto.json`: misure d'ingombro, sovrapposizioni, distanze (media, mediana, 90%) nei due versi,
  triangoli pezzo per pezzo (i pezzi del gioco, come li chiama Modelli/veicoli_esterni.py), e per capire
  **da cosa è fatto lo scarto**:
  - `zone`: per ogni zona (porte, minigonne, cofano, muso, tetto, parafanghi, vetri...) quanta superficie, la
    distanza mediana, di quanto A sporge fuori (+) o sta dentro (-) B, e che parte dei punti lontani più di
    3 cm sta lì;
  - `misure_m`: le stesse misure prese nello stesso punto sulle due auto (passo, ruote, larghezza alle porte e
    ai parafanghi, tetto, cofano), da confrontare con la scheda tecnica: anche la serie può sbagliare.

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
    return p, cr[k] / np.maximum(np.linalg.norm(cr[k], axis=1, keepdims=True), 1e-12), k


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


def distanze(punti, normali, alb):
    """Distanza di ogni punto dalla superficie dell'altra auto, col segno: + se il punto sta fuori (sporge)."""
    d = np.zeros(len(punti))
    for i, (p, n) in enumerate(zip(punti, normali)):
        w = Vector(p) - alb.find_nearest(Vector(p))[0]
        d[i] = w.length if w.dot(Vector(n)) >= 0 else -w.length
    return d


def assi(tri, pezzi):
    """y dei due assi, z dei centri e diametro, dalle ruote."""
    ru = tri[[p == "Ruota" for p in pezzi]].reshape(-1, 3)
    out = {}
    for nome, sel in (("ant", ru[:, 1] < 0), ("post", ru[:, 1] > 0)):
        q = ru[sel]
        out[nome] = {"y": float((q[:, 1].min() + q[:, 1].max()) / 2), "diam": float(q[:, 2].max() - q[:, 2].min()),
                     "fuori": float(np.abs(q[:, 0]).max())}
    return out


def zona(p, n, pz, a):
    """Nome della zona di un punto della carrozzeria (muso verso -Y, terra a z = 0)."""
    x, y, z = p
    lun = {"ParaurtiAnt": "paraurti davanti", "ParaurtiPost": "paraurti dietro", "Vetro_Parabrezza": "parabrezza",
           "Vetro_Lunotto": "lunotto", "FariAnt": "fari e fanali", "FariPost": "fari e fanali", "Targhe": "fari e fanali"}
    if pz in lun:
        return lun[pz]
    if pz.startswith("Vetro_"):
        return "vetri laterali"
    if "Spoiler" in pz:
        return "spoiler"
    ya, yp, diam = a["ant"]["y"], a["post"]["y"], a["ant"]["diam"]
    if y < ya - 0.42:
        return "muso"
    if y > yp + 0.34:
        return "coda e portellone"
    if n[2] > 0.55 and y < ya + 0.48:
        return "cofano"
    if n[2] > 0.55 and z > 1.15:
        return "tetto"
    if abs(n[0]) > 0.45:
        if abs(y - ya) < 0.42:
            return "parafango davanti"
        if abs(y - yp) < 0.42:
            return "parafango dietro"
        if z < 0.6 * diam:
            return "minigonne"
        return "porte" if z < 0.92 else "fiancata alta e montanti"
    return "raccordi (spalle, montanti)"


def tabella_zone(punti, normali, pezzi_punti, d, a):
    zz = np.array([zona(p, n, str(q), a) for p, n, q in zip(punti, normali, pezzi_punti)])
    lontani = max(int((np.abs(d) >= 0.03).sum()), 1)
    righe = {}
    for nome in sorted(set(zz)):
        m = zz == nome
        righe[nome] = {"superficie_%": round(100.0 * m.mean(), 1),
                       "mediana_mm": round(1000 * float(np.median(np.abs(d[m]))), 1),
                       "sporge_mm": round(1000 * float(np.median(d[m])), 1),
                       "entro_3cm_%": round(100.0 * float((np.abs(d[m]) < 0.03).mean()), 1),
                       "parte_dei_lontani_%": round(100.0 * float((np.abs(d[m]) >= 0.03).sum()) / lontani, 1)}
    return dict(sorted(righe.items(), key=lambda kv: -kv[1]["parte_dei_lontani_%"]))


def misure(tri, pezzi, a):
    """Misure prese con raggi da fuori, nello stesso punto su tutte le auto (carrozzeria senza ruote e interni)."""
    alb = albero(tri[[p not in ("Interni", "Ruota") for p in pezzi]])

    def colpo(o, d, k):
        h = alb.ray_cast(Vector(o), Vector(d), 20.0)[0]
        return None if h is None else abs(h[k])

    ya, yp = a["ant"]["y"], a["post"]["y"]
    ym, zf = (ya + yp) / 2, a["ant"]["diam"] + 0.12
    larghe = [colpo((3, ym, z), (-1, 0, 0), 0) for z in np.arange(0.25, 1.0, 0.025)]
    tetto = [colpo((0, y, 3), (0, 0, -1), 2) for y in np.arange(ym - 0.6, ym + 0.6, 0.05)]
    m = {"passo": yp - ya, "ruote: diametro": a["ant"]["diam"],
         "ruote: sporgenza per lato": max(a["ant"]["fuori"], a["post"]["fuori"]),
         "larghezza alle porte": 2 * max(v for v in larghe if v is not None),
         "larghezza al parafango davanti": 2 * (colpo((3, ya, zf), (-1, 0, 0), 0) or 0),
         "larghezza al parafango dietro": 2 * (colpo((3, yp, zf), (-1, 0, 0), 0) or 0),
         "altezza del tetto": max(v for v in tetto if v is not None),
         "cofano sopra l'asse davanti": colpo((0, ya, 3), (0, 0, -1), 2) or 0}
    return {k: round(float(v), 3) for k, v in m.items()}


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
    qa, qb = pa[[p not in FUORI for p in pa]], pb[[p not in FUORI for p in pb]]
    pa_, na, ka = punti_su(ca)
    pb_, nb, kb = punti_su(cb, seme=2)
    va, vb = visibili(pa_, na, albero(ta)), visibili(pb_, nb, albero(tb))
    pa_, na, qa = pa_[va], na[va], qa[ka[va]]
    pb_, nb, qb = pb_[vb], nb[vb], qb[kb[vb]]
    sup_a, sup_b = ta[[p != "Interni" for p in pa]], tb[[p != "Interni" for p in pb]]
    sa, sb = distanze(pa_, na, albero(sup_b)), distanze(pb_, nb, albero(sup_a))
    asse_a, asse_b = assi(ta, pa), assi(tb, pb)
    esito["zone"] = {"A_verso_B": tabella_zone(pa_, na, qa, sa, asse_a),
                     "B_verso_A": tabella_zone(pb_, nb, qb, sb, asse_b)}
    ma_, mb_ = misure(ta, pa, asse_a), misure(tb, pb, asse_b)
    esito["misure_m"] = {k: {"A": ma_[k], "B": mb_[k], "A-B_mm": round(1000 * (ma_[k] - mb_[k]))} for k in ma_}
    da, db = np.abs(sa), np.abs(sb)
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
