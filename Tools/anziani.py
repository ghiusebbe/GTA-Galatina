"""
Gli anziani (passanti e personaggi): la testa di un modello che è vecchio davvero, attaccata a un corpo Rocketbox. Gira in Blender.

    blender -b --python-exit-code 1 --python Tools/anziani.py -- --scaricati <cartella> --mpfb <mpfb.zip> --assets <makehuman_system_assets_cc0.zip>
            [--ricetta <prova.json>] [--cartella <prove>] [id ...]

Senza id: tutte le voci della ricetta con "vecchio" (Modelli/personaggi/folla_salento.json). L'ordine è Tools/genera_folla_rocketbox.py, questo, e per
ultimo, solo per i passanti, Tools/corporature.py. In <scaricati> ogni testa ha la sua cartella col nome che ha in "teste" della ricetta, e dentro lo
scene.gltf di Sketchfab ("fonte"). Provati e scartati dall'utente: i capelli bianchi su una faccia giovane («sembrano giovani coi capelli bianchi e
basta») e la faccia giovane deformata coi tratti di un vecchio MakeHuman («non sembrano umani»).

Come funziona: la testa scaricata si mette sugli occhi e sulla bocca di quella Rocketbox; il suo collo si fonde in una superficie sola col petto
Rocketbox (che sta giusto nei vestiti), si alleggerisce e le due texture si cuociono in una, sfumate. Pesi ed espressioni del viso si portano da
quella Rocketbox; la bocca, che in questi modelli è solo disegnata, si taglia lungo la riga delle labbra e dentro ci vanno il buio e i denti. Il corpo
diventa quello di un anziano (MakeHuman, CC0) con le regole di Tools/corporature.py. Una voce "vecchio" ha:
    testa   quale di "teste"                                        corpo   quanto invecchia il corpo (1; 0 = resta com'è)
    tacco   altezza a cui abbassare i tacchi, in metri              gonna   quanto allungare la gonna (1 = com'è)
    fondo   fin dove si tiene il petto sotto il taglio, in metri (chi ha la giacca chiusa: 0.085)
    guanti  vero = le mani non si toccano, se no prendono il tono del viso
"teste": per ognuna fonte, titolo, autore e licenza (vanno anche in Docs/Salento/CREDITI.md) e, in coordinate del modello (altezza totale 1, x e z visti
da davanti; si leggono su una foto con la griglia):
    occhi, naso, bocca, mento   [x, z] (gli occhi e gli angoli della bocca sono due: sinistra e destra di chi guarda)
    taglio      [davanti, dietro]: sotto si butta via          capelli   sotto questa altezza non ci sono più capelli, solo collo
    gira        di quanti gradi va girata perché guardi avanti (-y di Blender): un numero, o [di fianco, di lato, avanti] per chi è in posa
    foulard     vero se la testa è coperta fino al collo: sotto l'orlo comincia il collo nostro
    via         riquadri [x0, x1, z0, z1] da buttare: nodi, colletti, borse
    scala       quanto è grande rispetto alla testa Rocketbox (1)      sposta   ritocco del posto, in metri
    salda       per chi è fatto di pezzi staccati: quanto gonfiarli per chiudere le fessure, in metri
    liscia      quanti giri di lisciatura sulla giuntura del collo (12)
    triangoli   della testa (3000)
    pelle       per quanto si moltiplica il colore [1, 1, 1]            uniforme   0-1, quanto togliere le chiazze larghe
    bianchi     quanto sono chiari i capelli da sbiancare              stoffa     da quanto un colore lontano dalla pelle è un vestito (.30)
    tingi       [r, g, b] dei capelli di chi li ha castani o biondi     ciocche    quanto si vedono le ciocche (.8)
    chioma      da dove a dove un colore smette di essere pelle e diventa capelli, 0-1 ([.35, .60])
    occhiali    vero se li porta: si tolgono dalla faccia (la pelle sotto si ricostruisce) e si rifanno sullo stesso contorno, attaccati alla testa
    largo       quanto lontano dal collo Rocketbox una cosa è un vestito da buttare, in metri (.013; di più per una faccia larga)
    colletto    vero = collo e capelli che bucano il colletto si spingono sotto la stoffa; un numero = fin dove, in metri sopra "capelli" (.010; meno di zero se
                sfrangia un caschetto)
    sfuma       per i capelli corti: in quanti metri, sulla nuca, diventano pelle (0 = taglio netto)
    distendi    {forma del viso: quanto}: ferma la faccia in un'espressione più calma
"""
import argparse
import heapq
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from corpo_makehuman import Libreria                                  # noqa: E402
from fbx_corpo import PERSONAGGI, Arr, Corpo                          # noqa: E402

RICETTA = os.path.join(QUI, "..", "Modelli", "personaggi", "folla_salento.json")
SEGNO = b" + anziani.py"
TRIANGOLI, LATO, MARGINE = 3000, 512, .03
INTERNO, DENTI = np.array([.20, .07, .06]), np.array([.74, .69, .60])
# il corpo di chi ha ottant'anni, in MakeHuman: spalle, seno, vita
CORPO = {"female": (dict(anni=1., muscoli=.35, peso=.62, seno=.62, altro={"stomach/stomach-pregnant-decr": .55, "torso/measure-waist-circ-incr": .4, "torso/torso-vshape-decr": .4}), (1.25, 1.2, 1.2)),
         "male": (dict(anni=1., muscoli=.35, peso=.55, altro={"stomach/stomach-pregnant-decr": .30, "torso/measure-waist-circ-incr": .25, "torso/torso-vshape-decr": .5}), (1.2, 1.2, 1.2))}
# occhi, base del naso, bocca, angoli della bocca e mento sulla texture di ogni testa Rocketbox (1024 di lato)
NOSTRI = {"occhi": [(442, 291), (582, 291)], "naso": [(512, 377)], "bocca": [(465, 416), (512, 414), (559, 416)], "mento": [(512, 480)]}


def gradino(x, da, a):
    u = np.clip((x - da) / (a - da), 0, 1)
    return u * u * (3 - 2 * u)


def sfoca(m, r):
    """Tre medie mobili, r in pixel."""
    r = max(1, int(round(r)))
    m = m.astype(np.float64)
    for _ in range(3):
        for asse in (0, 1):
            c = np.cumsum(np.pad(m, [(r + 1, r) if i == asse else (0, 0) for i in range(m.ndim)], mode="edge"), axis=asse)
            n = m.shape[asse]
            m = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), asse) - np.take(c, range(0, n), asse)) / (2 * r + 1)
    return m


def su_mappa(U, V, xy):
    """I punti nello spazio che stanno sotto le coordinate xy della texture. U, V: [triangolo, angolo, ...]."""
    A, B, C = U[:, 0], U[:, 1], U[:, 2]
    d = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    fuori = []
    for x, y in xy:
        s = ((x - A[:, 0]) * (C[:, 1] - A[:, 1]) - (y - A[:, 1]) * (C[:, 0] - A[:, 0])) / d
        t = ((B[:, 0] - A[:, 0]) * (y - A[:, 1]) - (B[:, 1] - A[:, 1]) * (x - A[:, 0])) / d
        k = int(np.argmax(np.minimum(np.minimum(s, t), 1 - s - t)))      # dentro, o il più vicino
        fuori.append(V[k, 0] * (1 - s[k] - t[k]) + V[k, 1] * s[k] + V[k, 2] * t[k])
    return np.array(fuori)


def piega(da, a):
    """La deformazione morbida che porta i punti "da" sui punti "a" (spline di lamina sottile nello spazio)."""
    n = len(da)
    K = np.linalg.norm(da[:, None] - da[None], axis=2) + np.eye(n) * 1e-3
    P = np.c_[np.ones(n), da]
    w = np.linalg.lstsq(np.block([[K, P], [P.T, np.zeros((4, 4))]]), np.r_[a, np.zeros((4, 3))], rcond=1e-6)[0]
    return lambda q: np.linalg.norm(q[:, None] - da[None], axis=2) @ w[:n] + np.c_[np.ones(len(q)), q] @ w[n:]


# lo spazio di Blender e quello di Unity (posa a T): x cambia segno, z di Blender è l'altezza
def a_blender(v):
    return np.stack([-v[..., 0], -v[..., 2], v[..., 1]], -1)


def a_unity(v):
    return np.stack([-v[..., 0], v[..., 2], -v[..., 1]], -1)


# ---------- immagini, senza Pillow ----------
def leggi(file):
    im = bpy.data.images.load(file)
    im.colorspace_settings.name = "Non-Color"                           # i numeri come stanno nel file
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1].astype(np.float64)
    bpy.data.images.remove(im)
    return a


def scrivi_png(file, a):
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones(a.shape[:2])])
    im = bpy.data.images.new("x", a.shape[1], a.shape[0], alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.clip(a[::-1], 0, 1).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = file, "PNG"
    im.save()
    bpy.data.images.remove(im)


# ---------- il personaggio Rocketbox ----------
class Persona:
    def __init__(self, percorso):
        self.c = c = Corpo(percorso)
        self.V = c.posa()
        self.pelle = np.array(["head" in c.mat[m] for m in c.m])
        self.U = c.uvc * [1024, -1024] + [0, 1024]
        ut = self.U[c.c]
        bulbi = np.hypot(ut[:, :, 0].mean(1) - 269, ut[:, :, 1].mean(1) - 955) < 60
        y = self.V[c.t][:, :, 1]
        petto = y.max(1) < self.V[:, 1].max() - .30                          # nelle donne il fondo dello scollo sta più giù, nella mappa, accanto alla bocca
        self.linguetta = bool((self.pelle & petto).any())
        self.viso = self.pelle & ~bulbi & ((ut[:, :, 1].max(1) < 760) | petto)   # le facce della mappa del viso, del collo e del petto
        self.pelle_sola = np.zeros(len(self.V), bool)
        self.pelle_sola[c.t[self.pelle]] = True
        self.pelle_sola[c.t[~self.pelle]] = False
        self.punti = {k: su_mappa(self.U[c.c[self.viso]], self.V[c.t[self.viso]], xy) for k, xy in NOSTRI.items()}
        self.occhio = self.punti["occhi"].mean(0)


def corpo(L, P, nome, quanto):
    """Vita, seno, spalle e braccia di una persona anziana: la differenza fra due corpi di MakeHuman, con le regole di Tools/corporature.py."""
    from bagnanti import sulle_ossa
    from corporature import GRUPPI, MEDIO, OSSA, donna, forme
    sesso = "female" if donna(nome) else "male"
    p, nomi = sulle_ossa(L, P.c, sesso, MEDIO)[:2]
    g = np.array([p.w[:, [k for k, n in enumerate(nomi) if any(x in OSSA[n] for x in G)]].sum(1) for G in GRUPPI]).T
    dati, calca = CORPO[sesso]
    D = {"vecchio": (sulle_ossa(L, P.c, sesso, dati)[0].v - p.v, tuple(quanto * x for x in calca), 0)}
    return forme(P.c, p.v, g, D)[1]["vecchio"]


def piedi(P, V, tacco):
    """Le scarpe col tacco diventano basse: la suola del calcagno scende a "tacco" metri e lo spillo si accorcia e si allarga."""
    c, V = P.c, V.copy()
    for s in ("L", "R"):
        k = np.where((c.pesi("foot." + s, "toe." + s) > .35) & (V[:, 1] < .16))[0]
        q = V[k]
        punta = q[(q[:, 1] < .006) & (q[:, 2] < -.04)]                       # dove lo spillo tocca terra
        if not len(punta):
            continue
        centro = punta[:, [0, 2]].mean(0)
        r = np.hypot(q[:, 0] - centro[0], q[:, 2] - centro[1])
        dietro = q[:, 2] < -.035
        suola = q[dietro & (r > .0195), 1].min()                             # la suola del calcagno, senza lo spillo
        spillo = dietro & (r <= .0195) & (q[:, 1] < suola + .008)
        pianta = c.osso("DEF-toe." + s)[2] - .060
        giu = (suola - tacco) * (1 - gradino(q[:, 2], -.060, pianta))
        n = q.copy()
        n[:, 1] -= giu * (1 - np.clip((q[:, 1] - suola - .004) / (.135 - suola), 0, 1))
        n[spillo, 1] = np.clip(q[spillo, 1], 0, None) * tacco / suola
        for y in np.unique(np.round(q[spillo, 1], 2)):                       # anello per anello, fino alla larghezza del calcagno
            i = spillo & (np.abs(q[:, 1] - y) < .006)
            o = q[i][:, [0, 2]] - centro
            n[np.ix_(np.where(i)[0], [0, 2])] = centro + o * max(1, .021 / max(np.hypot(*o.T).max(), 1e-4))
        V[k] = n
    return V


def gonna(P, V, quanto):
    """La gonna più lunga: i suoi pezzi di texture (larghi, con l'orlo attorno al ginocchio) si stirano dalla vita in giù, e l'orlo segue lo stinco."""
    c = P.c
    k = ~P.pelle
    _, inv = np.unique(np.c_[P.V[c.vc].round(4), c.uvc.round(4)], axis=0, return_inverse=True)
    ang, p = inv.ravel()[c.c[k]], np.arange(inv.max() + 1)

    def capo(i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i
    for x, y, z in ang:
        p[capo(y)] = p[capo(z)] = capo(x)
    t, isola = c.t[k], np.array([capo(i) for i in ang[:, 0]])
    suoi = np.zeros(len(V), bool)
    for x in set(isola):
        i = np.unique(t[isola == x])
        if .38 < P.V[i, 1].min() < .62 and np.ptp(P.V[i, 0]) > .15:
            suoi[i] = True
    if not suoi.any():
        raise SystemExit(P.c.nome + ": gonna non trovata")
    posti = {tuple(x) for x in P.V[suoi].round(4)}                             # anche i vertici doppi delle cuciture
    suoi = np.array([tuple(x) in posti for x in P.V.round(4)])
    V, vita = V.copy(), P.V[suoi, 1].max()
    V[suoi, 1] = vita - (vita - V[suoi, 1]) * (1 + (quanto - 1) * gradino(vita - V[suoi, 1], 0, .15))
    stinco = .95 * (1 - gradino(V[:, 1], .38, .55))
    for s in ("L", "R"):
        a, b = c.pesi("thigh." + s), c.pesi("shin." + s)
        nuovo = np.where(suoi, np.maximum(b, (a + b) * stinco), b)
        for o, x in (("DEF-shin." + s, nuovo), ("DEF-thigh." + s, a + b - nuovo)):
            i = np.where(x > 1e-4)[0]
            c.w[o] = (i, x[i], c.w[o][2])
    return V


def normali_di(v, t):
    """Le normali (verso l'esterno, spazio Unity) della superficie saldata: i vertici nello stesso posto hanno la stessa."""
    _, i = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    i = i.ravel()
    f = np.cross(v[t[:, 2]] - v[t[:, 0]], v[t[:, 1]] - v[t[:, 0]])
    n = np.zeros((i.max() + 1, 3))
    for k in range(3):
        np.add.at(n, i[t[:, k]], f)
    n = n[i]
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


# ---------- la testa scaricata ----------
def oggetto(nome, v, t):
    m = bpy.data.meshes.new(nome)
    m.from_pydata(v.tolist(), [], [tuple(int(x) for x in k) for k in t])
    o = bpy.data.objects.new(nome, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def solo(o, *altri):
    bpy.ops.object.select_all(action="DESELECT")
    for x in (*altri, o):
        x.select_set(True)
    bpy.context.view_layer.objects.active = o


def punti_di(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(np.float64)


def carica(file, gira=0):
    """Il modello scaricato in una mesh sola, alto 1, coi piedi a zero, e col colore che si cuoce così com'è."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=file)
    M = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    posate = [bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for o in M]     # chi ha le ossa sta nella sua posa
    for o, m in zip(M, posate):
        mw = o.matrix_world.copy()
        o.modifiers.clear()
        o.data, o.parent, o.matrix_world = m, None, mw
    solo(M[0], *M[1:])
    if len(M) > 1:
        bpy.ops.object.join()
    A = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.context.scene.objects):
        if o != A:
            bpy.data.objects.remove(o)
    v = punti_di(A)
    for g, asse in zip(np.atleast_1d(gira), "ZYX"):
        v = v @ np.array(Matrix.Rotation(math.radians(g), 3, asse)).T
    lo, hi = v.min(0), v.max(0)
    v = (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) / (hi[2] - lo[2])
    A.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    for m in A.data.materials:
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        n = b.inputs["Base Color"].links[0].from_node
        while n.type != "TEX_IMAGE":
            n = next(l.from_node for i in n.inputs for l in i.links)
        n.image.colorspace_settings.name = "Non-Color"
        luce(m, n.outputs[0])
    return A


def luce(m, uscita):
    """Il materiale emette quel colore: la cottura EMIT lo copia senza luci."""
    nt = m.node_tree
    e = next((x for x in nt.nodes if x.type == "EMISSION"), None) or nt.nodes.new("ShaderNodeEmission")
    u = next((x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(uscita, e.inputs[0])
    nt.links.new(e.outputs[0], u.inputs[0])


def su_rocketbox(A, D, P):
    """La testa scaricata sugli occhi e sulla bocca della nostra. Torna i suoi punti e i nostri (Blender)."""
    sopra = BVHTree.FromObject(A, bpy.context.evaluated_depsgraph_get())

    def davanti(x, z):
        p = sopra.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]
        return np.array(p)
    loro = {"occhi": [davanti(*q) for q in D["occhi"]], "naso": [davanti(*D["naso"])], "mento": [davanti(*D["mento"])],
            "bocca": [davanti(*D["bocca"][0]), davanti((D["bocca"][0][0] + D["bocca"][1][0]) / 2, (D["bocca"][0][1] + D["bocca"][1][1]) / 2), davanti(*D["bocca"][1])]}
    nostri = {k: a_blender(v) for k, v in P.punti.items()}
    nostri["occhi"], nostri["bocca"] = (np.array(sorted(nostri[k], key=lambda q: q[0])) for k in ("occhi", "bocca"))
    alto = lambda q: np.mean([x[2] for x in q["occhi"]]) - q["mento"][0][2]
    s = alto(nostri) / alto(loro) * D.get("scala", 1.0)
    oa, ob = np.mean(loro["occhi"], 0), nostri["occhi"].mean(0)
    ob = ob + np.array(D.get("sposta", (0, 0, 0)))
    v = (punti_di(A) - oa) * s + ob
    A.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    A.data.update()
    f = lambda z: (z - oa[2]) * s + ob[2]
    print(f"  scala {s:.3f}, occhi a {np.ptp([x[0] for x in loro['occhi']]) * s * 1000:.0f} mm (nostri {np.ptp(nostri['occhi'][:, 0]) * 1000:.0f})")
    chiavi = ("occhi", "naso", "bocca", "mento")
    loro, nostri = np.concatenate([(np.array(loro[k]) - oa) * s + ob for k in chiavi]), np.concatenate([nostri[k] for k in chiavi])
    # e fronte, tempie e guance, alla stessa distanza dagli occhi: senza, le sopracciglia finirebbero altrove
    m, n = loro[:2].mean(0), nostri[:2].mean(0)
    c = P.c
    pelle = BVHTree.FromPolygons([tuple(x) for x in a_blender(P.V)], [tuple(int(i) for i in t) for t in c.t[P.viso]])
    sopra = BVHTree.FromObject(A, bpy.context.evaluated_depsgraph_get())
    for x, z in ((0, .042), (.03, .020), (-.03, .020), (.043, -.035), (-.043, -.035)):
        a, b = (t.ray_cast(Vector((q[0] + x, -5, q[2] + z)), Vector((0, 1, 0)))[0] for t, q in ((sopra, m), (pelle, n)))
        if a and b and abs(a.y - m[1]) < .05:
            loro, nostri = np.r_[loro, [a]], np.r_[nostri, [b]]
    return loro, nostri, [f(z) for z in D["taglio"]], f(D["capelli"])


def chiudi(bm):
    """Ogni buco si chiude a ventaglio sul suo centro: con gli orli storti il tappo di Blender ne lascia qualcuno aperto."""
    resto = {e for e in bm.edges if e.is_boundary}
    while resto:
        coda, giro = [resto.pop()], []
        while coda:
            e = coda.pop()
            giro.append(e)
            for x in e.verts:
                for k in x.link_edges:
                    if k in resto:
                        resto.discard(k)
                        coda.append(k)
        punti = {x for e in giro for x in e.verts}
        centro = bm.verts.new(sum((x.co for x in punti), Vector()) / len(punti))
        for e in giro:
            a, b = e.verts
            try:
                bm.faces.new((b, a, centro))
            except ValueError:
                pass


def buchi(bm):
    """Chiude i buchini lasciati dai tappi: resta aperto solo l'orlo più lungo, in fondo al petto."""
    resto, giri = {e for e in bm.edges if e.is_boundary}, []
    while resto:
        coda, giro = [resto.pop()], []
        while coda:
            e = coda.pop()
            giro.append(e)
            for x in e.verts:
                for k in x.link_edges:
                    if k in resto:
                        resto.discard(k)
                        coda.append(k)
        giri.append(giro)
    for giro in sorted(giri, key=len)[:-1]:
        bmesh.ops.holes_fill(bm, edges=giro, sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])


def fondi(A, P, V, D, taglio, capelli, fondo, sporge, occhiali=None):
    """Una superficie sola: la testa scaricata sopra, il collo e il petto Rocketbox sotto (fin dove si vede: fondo, in metri sotto il taglio)."""
    c, v, morbido = P.c, a_blender(V), not D.get("foulard")
    pelle = c.t[P.viso]
    vicino = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in t) for t in pelle])
    q = punti_di(A)
    y = q[:, 1]
    viso = y[q[:, 2] > max(taglio) + .03].min()                          # la punta del naso o la visiera
    fronte, nuca = viso + .06, viso + .19
    piano = taglio[0] + (taglio[1] - taglio[0]) * np.clip((y - fronte) / (nuca - fronte), 0, 1)
    via = (q[:, 2] < piano) | sporge
    for i in np.where(~via & (q[:, 2] < capelli))[0]:                      # vestiti attorno al collo
        p, n, _, d = vicino.find_nearest(Vector(q[i]))
        if (Vector(q[i]) - p).dot(n) > D.get("largo", .013):
            via[i] = True
    bm = bmesh.new()
    bm.from_mesh(A.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(via)[0]], context="VERTS")
    bm.to_mesh(A.data)
    bm.free()
    # il collo nostro, sotto
    dietro = lambda p: np.clip((p[..., 1] - fronte) / (nuca - fronte), 0, 1)
    limite = lambda p: taglio[0] + (taglio[1] - taglio[0]) * dietro(p) + (.012 if morbido else .030 * dietro(p))
    sotto = pelle[(v[pelle][:, :, 2] < limite(v[pelle])).all(1) & (v[pelle][:, :, 2] > taglio[0] - fondo).any(1)]
    usati, t = np.unique(sotto, return_inverse=True)
    N = oggetto("collo", v[usati], t.reshape(-1, 3))
    bm = bmesh.new()
    bm.from_mesh(N.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    if P.linguetta:                                                       # lo scollo delle donne finisce a punta: si allunga sotto i vestiti, così l'orlo storto non si vede
        orlo = [e for e in bm.edges if e.is_boundary and all(x.co.z < taglio[0] - .02 and x.co.y < (fronte + nuca) / 2 for x in e.verts)]
        nuovi = [x for x in bmesh.ops.extrude_edge_only(bm, edges=orlo)["geom"] if isinstance(x, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=nuovi, vec=(0, .004, -.022))
    # in cima il nostro collo si stringe (o si allarga) fino al suo: niente gradino
    suo = BVHTree.FromObject(A, bpy.context.evaluated_depsgraph_get())
    for x in bm.verts:
        h = x.co.z - piano_a(x.co.y, taglio, fronte, nuca)
        k = float(gradino(h, -.055, -.004))
        p, n, _, d = suo.find_nearest(x.co)
        if morbido and k > 0 and d < .045:
            x.co = x.co.lerp(p - n * .0008, k)
        elif not morbido:                                                 # dentro il foulard, dietro il mento
            x.co.y += .016 * float(gradino(h, -.030, .008)) * float(gradino(-x.co.y, -.05, .02))
    bm.to_mesh(N.data)
    vere = [BVHTree.FromBMesh(bm), suo]
    bm.free()
    B = A.copy()
    B.data = A.data.copy()
    bpy.context.scene.collection.objects.link(B)
    B.data.materials.clear()
    for o in (B, N):                                                      # chiuse, se no non hanno un dentro
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5 if o is B else 1e-4)
        chiudi(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
    solo(B, N, *([occhiali.togli(B)] if occhiali else []))
    bpy.ops.object.join()
    # chi è fatto di pezzi staccati (cappello, orecchie) ha gallerie strette in cui la texture non si stende: si gonfia, si salda e si sgonfia
    for gonfia in ([D["salda"], -D["salda"]] if D.get("salda") else [0]):
        r = B.modifiers.new("r", "REMESH")
        r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", .0017, True
        bpy.ops.object.modifier_apply(modifier="r")
        if gonfia:
            v_, n_ = punti_di(B), np.empty(len(B.data.vertices) * 3, np.float32)
            B.data.vertices.foreach_get("normal", n_)
            B.data.vertices.foreach_set("co", (v_ + n_.reshape(-1, 3) * gonfia).astype(np.float32).ravel())
            B.data.update()
    bm = bmesh.new()
    bm.from_mesh(B.data)
    # solo il pezzo più grande, e via i tappi: quello che non sta vicino a una pelle vera
    visti, pezzi = set(), []
    for x in bm.verts:
        if x.index in visti:
            continue
        coda, p = [x], []
        visti.add(x.index)
        while coda:
            k = coda.pop()
            p.append(k)
            for e in k.link_edges:
                z = e.other_vert(k)
                if z.index not in visti:
                    visti.add(z.index)
                    coda.append(z)
        pezzi.append(p)
    pezzi.sort(key=len, reverse=True)
    tappo = []
    for x in pezzi[0]:
        if x.co.z < piano_a(x.co.y, taglio, fronte, nuca) - .002:
            if min(b.find_nearest(x.co)[3] for b in vere) > (.007 if D.get("salda") else .004):
                tappo.append(x)
    bmesh.ops.delete(bm, geom=[x for p in pezzi[1:] for x in p] + tappo, context="VERTS")
    buchi(bm)
    # il gradino fra i due colli si liscia
    for _ in range(D.get("liscia", 12) if morbido else 0):
        fascia = [x for x in bm.verts if not x.is_boundary and -.016 < x.co.z - piano_a(x.co.y, taglio, fronte, nuca) < .024 and x.co.z < capelli + .004]
        bmesh.ops.smooth_vert(bm, verts=fascia, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(B.data)
    bm.free()
    return B, (fronte, nuca)


def piano_a(y, taglio, fronte, nuca):
    return taglio[0] + (taglio[1] - taglio[0]) * min(1, max(0, (y - fronte) / (nuca - fronte)))


def alleggerisci(B, triangoli):
    solo(B)
    d = B.modifiers.new("d", "DECIMATE")
    d.ratio, d.use_collapse_triangulate = triangoli / sum(len(p.vertices) - 2 for p in B.data.polygons), True
    bpy.ops.object.modifier_apply(modifier="d")
    # i lembi piegati (due facce sugli stessi tre punti) e i pezzetti staccati bloccano la stesura della texture: via
    bm = bmesh.new()
    bm.from_mesh(B.data)
    uguali = {}
    for f in bm.faces:
        uguali.setdefault(frozenset(f.verts), []).append(f)
    bmesh.ops.delete(bm, geom=[f for g in uguali.values() if len(g) > 1 for f in g], context="FACES")
    resto, pezzi = set(bm.faces), []
    while resto:
        coda = [resto.pop()]
        pezzi.append(coda)
        for f in coda:
            vicine = {k for e in f.edges for k in e.link_faces if k in resto}
            resto -= vicine
            coda.extend(vicine)
    pezzi.sort(key=len, reverse=True)
    bmesh.ops.delete(bm, geom=[f for p in pezzi[1:] for f in p], context="FACES")
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context="VERTS")
    bm.to_mesh(B.data)
    bm.free()


def sotto_i_vestiti(B, P, V, capelli, sopra=.010, margine=.004):
    """Collo e punte dei capelli che bucano il colletto tornano dentro: ogni punto non sta più lontano dall'asse del collo della stoffa più esterna."""
    c, v = P.c, a_blender(V)
    corpo = np.array(["head" not in n for n in c.mat])[c.m]
    vestito = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in t) for t in c.t[corpo & ~P.viso]])
    q = punti_di(B)
    basso = np.where(q[:, 2] < capelli + sopra)[0]
    collo = q[(q[:, 2] < capelli) & (q[:, 2] > capelli - .04)]
    asse = (collo[:, :2].min(0) + collo[:, :2].max(0)) / 2
    for i in basso:
        r = q[i, :2] - asse
        quanto = np.linalg.norm(r)
        if quanto < .02:
            continue
        r = r / quanto
        p = vestito.ray_cast(Vector((*(asse + r * .5), q[i, 2])), Vector((*-r, 0)), .5 - .02)[0]
        if p is not None:
            stoffa = np.linalg.norm(np.array(p[:2]) - asse)
            if quanto > stoffa - margine:
                q[i, :2] = asse + r * max(.02, stoffa - margine)
    B.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
    B.data.update()


def stendi(B, coperta=None, modo="ANGLE_BASED"):
    """Una cucitura sola, dietro, dalla cima al petto. Con un foulard (coperta: la testa scaricata) anche l'orlo, e collo e sottogola fanno un
    pezzo a parte: torna quali facce sono del pezzo grande."""
    me = B.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    grande = np.ones(len(bm.faces), bool)
    if coperta:
        b = BVHTree.FromObject(coperta, bpy.context.evaluated_depsgraph_get())
        bm.normal_update()
        sua = set()
        for f in bm.faces:
            p, n, _, d = b.find_nearest(f.calc_center_median())
            if d < .005 and n.dot(f.normal) > .2:
                sua.add(f)
        pezzi = []
        while sua:
            coda, p = [sua.pop()], []
            while coda:
                f = coda.pop()
                p.append(f)
                for e in f.edges:
                    for k in e.link_faces:
                        if k in sua:
                            sua.discard(k)
                            coda.append(k)
            pezzi.append(p)
        grande[:] = False
        grande[[f.index for f in max(pezzi, key=len)]] = True
        for e in bm.edges:
            if len(e.link_faces) == 2 and grande[e.link_faces[0].index] != grande[e.link_faces[1].index]:
                e.seam = True
    cima = max(bm.verts, key=lambda x: x.co.z)
    dietro = max((x for x in bm.verts if x.is_boundary), key=lambda x: x.co.y - 3 * abs(x.co.x))
    D, da, q = {cima: 0}, {}, [(0, cima.index, cima)]
    while q:
        d, _, x = heapq.heappop(q)
        if x is dietro:
            break
        if d > D[x]:
            continue
        for e in x.link_edges:
            y = e.other_vert(x)
            c = d + e.calc_length() * (1 + 120 * abs(x.co.x + y.co.x)) + (0 if y.co.y > cima.co.y - .01 else 1)
            if c < D.get(y, 1e9):
                D[y], da[y] = c, (x, e)
                heapq.heappush(q, (c, y.index, y))
    x = dietro
    while x in da:
        x, e = da[x]
        e.seam = True
    bm.to_mesh(me)
    bm.free()
    solo(B)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    if modo == "ANGLE_BASED":
        bpy.ops.uv.unwrap(method=modo, margin=.01)
    else:
        bpy.ops.uv.unwrap(method=modo, margin=.01, no_flip=True, iterations=40)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth()
    u = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", u)
    u = u.reshape(-1, 2).astype(np.float64)
    li = np.array([l.vertex_index for l in me.loops])
    return u, li, punti_di(B), np.repeat(grande, 3)


def ingrandisci(B, u, li, v, viso, grande):
    """Il viso al centro e più largo: vicino al naso la texture è fitta, ai capelli e al petto rada."""
    tutti = u
    u, li = u[grande], li[grande]
    vicini_a = lambda p: u[np.argsort(np.linalg.norm(v[li] - p, axis=1))[:20]].mean(0)
    centro = vicini_a(viso)
    # dritta: l'alto del viso in su
    g = math.atan2(*(vicini_a(viso + [0, .02, .06]) - vicini_a(viso + [0, .02, -.06])))
    x = (u - centro) @ np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]).T
    r = np.linalg.norm(x, axis=1)
    k = 6.5 / r.max()
    x = x * (np.arcsinh(k * r) / np.maximum(k * r, 1e-9))[:, None]
    lo, hi = x.min(0), x.max(0)
    x = .008 + .984 * (x - lo) / (hi - lo)
    if not grande.all():                                                   # collo e sottogola in una striscia in fondo
        fuori = np.empty_like(tutti)
        fuori[grande] = x * [1, .80] + [0, .20]
        q = tutti[~grande]
        fuori[~grande] = .008 + (q - q.min(0)) / np.ptp(q, 0) * [.984, .175]
        x = fuori
    B.data.uv_layers[0].data.foreach_set("uv", x.astype(np.float32).ravel())
    return x


def largo_del_viso(uv, li, v, viso):
    """Quanta parte della texture ha il viso (entro 5 cm dal naso, davanti)."""
    t, q = uv.reshape(-1, 3, 2), v[li].reshape(-1, 3, 3).mean(1)
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    vicini = (np.linalg.norm((q - viso)[:, [0, 2]], axis=1) < .05) & (q[:, 1] < viso[1] + .04)
    return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])[vicini].sum() / 2


def cuoci(B, da, lato, tipo="EMIT", raggio=.008, lontano=.022, galleggia=False):
    """La cottura da un oggetto a B: [lato, lato, 4], riga 0 in alto."""
    im = bpy.data.images.new("cotta", lato, lato, alpha=True, float_buffer=galleggia)
    im.colorspace_settings.name = "Non-Color"
    if not B.data.materials:
        m = bpy.data.materials.new("bersaglio")
        m.use_nodes = True
        m.node_tree.nodes.new("ShaderNodeTexImage").name = "dove"
        B.data.materials.append(m)
    n = B.data.materials[0].node_tree.nodes["dove"]
    n.image = im
    B.data.materials[0].node_tree.nodes.active = n
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.samples, sc.cycles.device = "CYCLES", 4, "CPU"
    k = sc.render.bake
    k.margin, k.use_selected_to_active, k.cage_extrusion, k.max_ray_distance = 10, da is not None, raggio, lontano
    solo(B, *([da] if da else []))
    bpy.ops.object.bake(type=tipo)
    a = np.empty(lato * lato * 4, np.float32)
    im.pixels.foreach_get(a)
    n.image = None
    bpy.data.images.remove(im)
    return a.reshape(lato, lato, 4)[::-1].astype(np.float64)


def tinta_unita(o, colore=None, posizione=False):
    """Un materiale per le maschere: bianco, o la posizione nello spazio."""
    m = bpy.data.materials.new("maschera")
    m.use_nodes = True
    if posizione:
        luce(m, m.node_tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"])
    else:
        r = m.node_tree.nodes.new("ShaderNodeRGB")
        r.outputs[0].default_value = colore
        luce(m, r.outputs[0])
    o.data.materials.clear()
    o.data.materials.append(m)


def mezza(a):
    n = a.shape[0] // 2
    return a.reshape(n, 2, n, 2, -1).mean((1, 3))


def texture(A, B, P, V, D, taglio, estremi, capelli, naso, mento, cartella, occhiali=None):
    """Il colore della testa scaricata e, sotto, la pelle del petto Rocketbox portata allo stesso tono."""
    nome = next(n for n in P.c.mat if "head" in n)
    nuovo = mezza(cuoci(B, A, LATO * 2))[..., :3] * np.array(D.get("pelle", (1, 1, 1)))
    N = cuoci(B, A, LATO, "NORMAL")[..., :3]
    vecchi = list(A.data.materials)
    tinta_unita(A, (1, 1, 1, 1))
    c_e = mezza(cuoci(B, A, LATO * 2))[..., 0]
    # la pelle nostra
    c = P.c
    pelle = P.viso
    O = oggetto("pelle", a_blender(V)[c.t[pelle]].reshape(-1, 3), np.arange(pelle.sum() * 3).reshape(-1, 3))
    O.data.uv_layers.new().data.foreach_set("uv", c.uvc[c.c[pelle]].astype(np.float32).ravel())
    m = bpy.data.materials.new("pelle")
    m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(cartella, nome + "_color.png"))
    t.image.colorspace_settings.name = "Non-Color"
    luce(m, t.outputs[0])
    O.data.materials.append(m)
    petto = mezza(cuoci(B, O, LATO * 2, raggio=.03, lontano=.08))[..., :3]
    p = posizioni(B, LATO)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ok = np.isfinite(z)
    x, y, z = (np.nan_to_num(k, nan=-9.) for k in (x, y, z))
    if occhiali:
        k = occhiali.dipingi(p, ok, nuovo, c_e)[..., None]
        N = N * (1 - k) + np.array([.5, .5, 1.]) * k
    piano = taglio[0] + (taglio[1] - taglio[0]) * np.clip((y - estremi[0]) / (estremi[1] - estremi[0]), 0, 1)
    # il tono del collo suo, appena sopra il taglio e davanti
    fascia = ok & (c_e > .9) & (z > piano + .012) & (z < piano + .035) & (y < estremi[1] - .03)
    if fascia.sum() < 50 or D.get("foulard"):                              # il collo suo non si vede: si va a guance
        fascia = ok & (c_e > .9) & (np.abs(z - naso[2]) < .02) & (np.abs(np.abs(x - naso[0]) - .035) < .010) & (y < naso[1] + .06)
    tono = np.median(nuovo[fascia], 0)
    gote = ok & (c_e > .9) & (np.abs(z - naso[2]) < .02) & (np.abs(np.abs(x - naso[0]) - .040) < .012) & (y < naso[1] + .08)
    guancia = np.median(nuovo[gote], 0)
    tono = tono * (guancia / guancia.mean() / (tono / tono.mean())) ** .5     # a metà fra il collo e le guance
    # sotto il mento c'è spesso un'ombra dipinta: il collo non può essere molto più scuro delle guance
    chiaro = .86 * guancia.mean()
    lum = nuovo.sum(2) / 3
    if tono.mean() < chiaro:
        largo = sfoca(np.where(ok, lum, chiaro), LATO / 40)
        guida = np.clip(chiaro / np.maximum(largo, .05), 1, 2.2) ** (.9 * (1 - gradino(z, mento[2] - .022, mento[2] + .004)) * (y < estremi[1] + .02))
        nuovo, lum, tono = nuovo * guida[..., None], lum * guida, tono * chiaro / tono.mean()
    croma = np.abs(nuovo / np.maximum(lum, 1e-3)[..., None] - tono / tono.mean()).sum(2)
    if D.get("uniforme"):                                                    # macchie rosa e brune: il colore largo torna quello medio, le rughe restano
        cr = nuovo / np.maximum(lum, 1e-3)[..., None]
        medio = np.median(cr[ok & (z > mento[2])], 0)
        largo = sfoca(np.where(ok[..., None], cr, medio), LATO / 30)
        nuovo = np.clip(nuovo * (medio / np.maximum(largo, .2)) ** D["uniforme"], 0, 1)
    if D.get("bianchi"):                                                     # capelli, baffi e sopracciglia: meno saturi della pelle
        sat = (nuovo[..., 0] - nuovo[..., 2]) / np.maximum(nuovo.max(2), .05)
        k = (sfoca(gradino(-sat, -.40, -.30), 1.5) * ((z > capelli) & ((z > naso[2] - .004) | (y > naso[1] + .09))))[..., None]
        nuovo = nuovo * (1 - k) + np.clip(lum[..., None] * np.array([1.02, 1., .97]) * D["bianchi"], 0, .92) * k
    if D.get("tingi"):                                                       # capelli castani: dal colore della pelle a quello dei capelli
        capo = ok & (c_e > .9) & (y > naso[1] + .10) & (z > naso[2] + .02)
        tratti = np.dstack([np.log(np.maximum(lum, .03)) * .5, np.log(np.maximum(nuovo[..., 2], .02) / np.maximum(nuovo[..., 0], .02))])
        qui, la = np.median(tratti[gote], 0), np.median(tratti[capo], 0)
        pieno = ok & (c_e > .5)                                              # si sfuma solo fra punti veri, se no resta una riga lungo la cucitura
        dentro = lambda m, q, r: sfoca(np.where(q if m.ndim < 3 else q[..., None], m, 0), r) / np.maximum(sfoca(q.astype(float), r), 1e-3).reshape(q.shape + (1,) * (m.ndim - 2))
        t = ((dentro(tratti, pieno, 1) - qui) @ (la - qui)) / ((la - qui) ** 2).sum()
        # occhi, bocca, narici e ombre del viso no: un ovale attorno al naso, che in alto si ferma alle sopracciglia
        ovale = np.hypot((x - naso[0]) / .060, (z - naso[2] - .005) / np.where(z > naso[2], .062, .085)) + 9 * (y > naso[1] + .085)
        k = gradino(t, *D.get("chioma", (.35, .60))) * gradino(ovale, .85, 1.05) * (z > capelli - .012) * (c_e > .5)
        cima = np.maximum(gradino(z, naso[2] + .115, naso[2] + .125), gradino(y, naso[1] + .145, naso[1] + .155) * (z > capelli))
        k = np.maximum(k, cima)                                              # lì la pelle non c'è, qualunque colore abbia
        k = dentro(k, pieno, 1.2)[..., None]
        # all'attaccatura il colore è mezzo pelle e mezzo capelli, più chiaro: la luce si prende dai capelli lì accanto
        veri = pieno & (t > .85)
        accanto = np.where(sfoca(veri.astype(float), 5) > .02, dentro(lum, veri, 5), np.median(lum[capo]))
        orlo = gradino(dentro((pieno & (t < .3) & (cima < .5)).astype(float), pieno, 3), .02, .15)
        orlo = np.maximum(orlo, gradino(-t, -.6, -.3))
        luci = lum * (1 - orlo) + np.minimum(lum, accanto) * orlo
        ciocche = np.clip(luci / np.maximum(np.median(lum[capo]), .05), .3, 1.7) ** D.get("ciocche", .8)
        nuovo = nuovo * (1 - k) + np.clip(ciocche[..., None] * np.array(D["tingi"]), 0, .93) * k
        lum = nuovo.sum(2) / 3
    r = lum / tono.mean()                                                    # vicino al taglio anche i resti troppo chiari (camicia) o troppo scuri (colletto)
    resti = (croma > D.get("stoffa", .30)) | ((z < piano + .035) & ((r > 1.18) | (r < .60)))
    resti &= (z < mento[2] + .004) | (y > naso[1] + .075)                     # il viso no: i baffi bianchi non sono stoffa
    pulito = 1 - np.clip(sfoca((resti & (z < capelli) & ok).astype(float), 2) * 3, 0, 1)
    su = gradino(z, piano + .002, piano + .020) * np.clip(c_e * 1.5 - .5, 0, 1) * np.where(z < capelli, pulito, 1)
    su = np.where(z > capelli, np.clip(c_e * 3, 0, 1), sfoca(su, 2))
    if D.get("sfuma"):
        su = np.where(y > naso[1] + .09, su * gradino(z + .004 * np.sin(x * 900) * np.sin(x * 370), piano + .002, piano + D["sfuma"]), su)
    vuoti = ok & (c_e < .34) & (z > capelli)
    if D.get("foulard"):
        su, vuoti = np.clip(c_e * 1.5 - .5, 0, 1), ok & (c_e < .34) & (petto.sum(2) < .15)
    base = petto[ok & (z < piano + .02) & (petto.sum(2) > .3)]
    medio = np.median(base, 0) if len(base) else np.ones(3)
    petto = np.where((petto.sum(2) > .78 * medio.sum())[..., None], petto, medio)   # sulla nuca la pelle Rocketbox ha i capelli dipinti
    petto = tono * np.clip(sfoca(petto, 1.5) / medio, .75, 1.3) ** .8
    col = nuovo * su[..., None] + petto * (1 - su[..., None])
    if D.get("foulard"):                                                      # l'orlo di sotto, dove tocca il collo, è stoffa in ombra
        orlo = ok & (c_e < .5) & (z > piano - .010) & (y > naso[1] + .085)
        stoffa = ok & (c_e > .9) & (y > naso[1] + .085)
        col[orlo] = np.median(nuovo[stoffa], 0) * .7
        vuoti &= ~orlo & (z > piano - .035)                                   # più giù c'è solo il petto, mai la stoffa
    else:                                                                     # dietro le orecchie, fra cappello e nuca: i capelli della nuca
        nuca = ok & (c_e > .9) & (y > naso[1] + .10) & (z > capelli) & (z < capelli + .025)
        if nuca.any():
            col = np.where(sfoca(vuoti.astype(float), 1.5)[..., None] > .3, np.median(nuovo[nuca], 0), col)
            vuoti[:] = False
    col = allarga(col, ok & ~vuoti)
    for i, tinta in enumerate((occhiali.tinta if occhiali else tono, INTERNO, DENTI)):       # tre quadretti in fondo a sinistra: montatura, bocca, denti
        k = LATO * MARGINE
        col[-int(k * .95):, round(i * k):round((i + 1) * k), :3] = tinta
    scrivi_png(os.path.join(cartella, nome + "_color.png"), col)
    piatta = np.array([.5, .5, 1.])
    N = piatta + (N - piatta) * (su * .7)[..., None]
    scrivi_png(os.path.join(cartella, nome + "_normal.png"), mezza(allarga(N, ok)))
    f = os.path.join(cartella, nome + "_specular.png")
    if os.path.exists(f):
        s = leggi(f)
        scrivi_png(f, np.broadcast_to(np.median(s.reshape(-1, 4), 0), (256, 256, 4)))
    A.data.materials.clear()
    for m in vecchi:
        A.data.materials.append(m)
    return tono


def il_piu_vicino(A, q):
    """Il colore di A nel punto più vicino a ognuno dei q, e quanto è lontano."""
    me = A.data
    me.calc_loop_triangles()
    T, Lo = np.array([x.vertices[:] for x in me.loop_triangles]), np.array([x.loops[:] for x in me.loop_triangles])
    materiale = np.array([x.material_index for x in me.loop_triangles])
    v = punti_di(A)
    u = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", u)
    u = u.reshape(-1, 2)
    immagini = []
    for m in me.materials:
        im = next(x for x in m.node_tree.nodes if x.type == "EMISSION").inputs[0].links[0].from_node.image
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        immagini.append(a.reshape(im.size[1], im.size[0], 4))
    albero = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in t) for t in T])
    colori, lontani = np.zeros((len(q), 3)), np.ones(len(q))
    for i, x in enumerate(q):
        p, _, t, lontani[i] = albero.find_nearest(Vector(x))
        a, b, c = v[T[t]]
        w = np.linalg.lstsq(np.stack([b - a, c - a], 1), np.array(p) - a, rcond=None)[0]
        uv = u[Lo[t]].T @ np.array([1 - w.sum(), *w])
        im = immagini[materiale[t]]
        colori[i] = im[int(np.clip(uv[1] % 1 * im.shape[0], 0, im.shape[0] - 1)), int(np.clip(uv[0] % 1 * im.shape[1], 0, im.shape[1] - 1)), :3]
    return colori, lontani


def riempi(a, buco):
    """I quadretti di "buco" presi da quelli attorno, senza gradini (come una membrana tesa)."""
    a = np.array(a, float)
    a = a if a.ndim == 3 else a[..., None]
    for passo in (16, 8, 4, 2, 1):                                           # prima da lontano, poi si rifinisce
        if passo == 16:
            pieno, k = np.where(buco[..., None], 0, a), (~buco).astype(float)
            r = 2
            fatto = k > 0
            while not fatto.all():
                m = sfoca(pieno, r) / np.maximum(sfoca(k, r), 1e-9)[..., None]
                ora = ~fatto & (sfoca(k, r) > 1e-3)
                a[ora], fatto, r = m[ora], fatto | ora, r * 2
        for _ in range(120):
            b = np.pad(a, ((passo, passo), (passo, passo), (0, 0)), mode="edge")
            a[buco] = ((b[2 * passo:, passo:-passo] + b[:-2 * passo, passo:-passo] + b[passo:-passo, 2 * passo:] + b[passo:-passo, :-2 * passo]) / 4)[buco]
    return a.squeeze()


class Occhiali:
    """Gli occhiali del modello scaricato: dove sono, che pelle c'è sotto, e quelli nuovi. Si guarda da davanti, a quadretti di mezzo millimetro."""
    P, L, H = .0005, 160, 80

    def __init__(self, A, occhi, pelle):
        self.c = (occhi[0] + occhi[1]) / 2
        X, Z = np.meshgrid(np.arange(-self.L, self.L + 1) * self.P + self.c[0], np.arange(-self.H, self.H + 1) * self.P + self.c[2])
        A.data.calc_loop_triangles()
        albero = BVHTree.FromPolygons([tuple(x) for x in punti_di(A)], [tuple(t.vertices) for t in A.data.loop_triangles])
        colpi = [albero.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0] for x, z in zip(X.ravel(), Z.ravel())]
        preso = np.array([k is not None for k in colpi])
        q = np.array([k if k is not None else (0, self.c[1] + .10, 0) for k in colpi], float)
        col = np.zeros((len(q), 3))
        col[preso] = il_piu_vicino(A, q[preso])[0] * pelle
        fondo, col = q[:, 1].reshape(X.shape), col.reshape(*X.shape, 3)
        # le lenti: dall'occhio in fuori, finché non c'è lo scalino della montatura
        self.lenti = [self.lente(fondo, *self.quadretto(o)) for o in occhi]
        buchi_ = self.lenti[0] | self.lenti[1]
        orlo = self.largo(buchi_, .0065) & ~self.stretto(buchi_, .0005)
        (_, x0), (_, x1) = (np.argwhere(l).max(0) if i == 0 else np.argwhere(l).min(0) for i, l in enumerate(self.lenti))
        zz = np.argwhere(buchi_)[:, 0]
        alto, basso = zz.max(), zz.min()
        orlo[int(alto - .55 * (alto - basso)):alto + 9, x0:x1] = True                   # il ponte
        fuori = np.zeros_like(orlo)                                                      # gli angoli, da dove partono le stanghette
        fuori[int(alto - .45 * (alto - basso)):alto + 12, :np.argwhere(self.lenti[0])[:, 1].min()] = True
        fuori[int(alto - .45 * (alto - basso)):alto + 12, np.argwhere(self.lenti[1])[:, 1].max():] = True
        orlo |= fuori & (np.abs(X - self.c[0]) < .074)
        self.orlo, self.davanti = orlo, fondo
        self.sotto = riempi(fondo, orlo)
        lum = col.mean(2)
        segno = lum < .55 * np.median(lum[buchi_])
        sporco = orlo | (segno & self.largo(~buchi_, .0015))
        self.via = self.largo(sporco, .0005)
        self.colore = riempi(col, self.via)
        scuri = col[orlo & segno]
        self.tinta = np.median(scuri, 0) if len(scuri) else np.array([.08, .06, .06])
        self.X, self.Z = X, Z

    def quadretto(self, p):
        r = np.round(np.stack([(np.asarray(p)[..., 2] - self.c[2]) / self.P + self.H, (np.asarray(p)[..., 0] - self.c[0]) / self.P + self.L], -1)).astype(int)
        return np.clip(r, 0, [2 * self.H, 2 * self.L]).tolist() if r.ndim == 1 else np.clip(r, 0, [2 * self.H, 2 * self.L])

    def largo(self, m, quanto):
        """La macchia allargata di tot metri."""
        r = int(round(quanto / self.P))
        e = np.pad(m, r)
        n = np.zeros_like(m)
        for dz in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dz * dz + dx * dx <= r * r:
                    n |= e[r + dz:r + dz + m.shape[0], r + dx:r + dx + m.shape[1]]
        return n

    def stretto(self, m, quanto):
        return ~self.largo(~m, quanto)

    def lente(self, fondo, i, j):
        """Dall'occhio in fuori finché la superficie è dolce: lo scalino fra viso e montatura ferma."""
        g = np.zeros_like(fondo)
        for asse in (0, 1):
            d = np.abs(np.diff(fondo, axis=asse))
            g = np.maximum(g, np.maximum(np.pad(d, [(0, 1 - asse), (0, asse)]), np.pad(d, [(1 - asse, 0), (asse, 0)])))
        m = np.zeros(fondo.shape, bool)
        m[i, j], coda = True, [(i, j)]
        while coda:
            i, j = coda.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < m.shape[0] and 0 <= b < m.shape[1] and not m[a, b] and g[a, b] < .0006:
                    m[a, b] = True
                    coda.append((a, b))
        m = self.stretto(self.largo(m, .003), .0025)                          # tondo, senza buchini
        lati = np.ptp(np.argwhere(m), 0) * self.P * 1000
        print(f"  lente {lati[1]:.0f} x {lati[0]:.0f} mm")
        if not (25 < lati[1] < 62 and 18 < lati[0] < 52):
            raise SystemExit("occhiali: non trovo il contorno delle lenti")
        return m

    def dentro(self, p):
        return (np.abs(p[..., 0] - self.c[0]) < self.L * self.P) & (np.abs(p[..., 2] - self.c[2]) < self.H * self.P) & (p[..., 1] < self.c[1] + .06)

    def togli(self, B):
        """La montatura rientra nella testa e davanti le si mette la pelle ricostruita (un blocchetto pieno, che poi si salda col resto)."""
        v = punti_di(B)
        r = self.quadretto(v)
        s = self.sotto[r[:, 0], r[:, 1]]
        k = self.dentro(v) & self.largo(self.orlo, .001)[r[:, 0], r[:, 1]] & (v[:, 1] < s - .0004)
        v[k, 1] = s[k] + .005
        B.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        B.data.update()
        celle = self.largo(self.orlo, .002) & (self.sotto < self.c[1] + .016)
        bm = bmesh.new()
        n = {}
        for i in range(0, celle.shape[0] - 2, 2):
            for j in range(0, celle.shape[1] - 2, 2):
                if celle[i, j] and celle[i + 2, j] and celle[i, j + 2] and celle[i + 2, j + 2]:
                    f = []
                    for a in ((i, j), (i, j + 2), (i + 2, j + 2), (i + 2, j)):
                        if a not in n:
                            n[a] = bm.verts.new((self.X[a], self.sotto[a], self.Z[a]))
                        f.append(n[a])
                    bm.faces.new(f)
        e = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces), use_keep_orig=True)
        for x in e["geom"]:
            if isinstance(x, bmesh.types.BMVert):
                x.co.y += .012
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("pelle_sotto")
        bm.to_mesh(me)
        bm.free()
        K = bpy.data.objects.new("pelle_sotto", me)
        bpy.context.scene.collection.objects.link(K)
        return K

    def dipingi(self, p, ok, nuovo, c_e):
        """Nella texture, dove c'era la montatura, la pelle."""
        q = np.nan_to_num(p, nan=9.)
        r = self.quadretto(q.reshape(-1, 3)).reshape(*q.shape[:2], 2)
        peso = np.clip(sfoca(self.largo(self.via, .0006).astype(float), 1.2) * 1.4, 0, 1)[r[..., 0], r[..., 1]]
        k = (ok & self.dentro(q) & (q[..., 1] < self.sotto[r[..., 0], r[..., 1]] + .006) & (q[..., 1] < self.c[1] + .022)) * peso
        nuovo[:] = nuovo * (1 - k[..., None]) + self.colore[r[..., 0], r[..., 1]] * k[..., None]
        c_e[k > .3] = 1
        return k

    def nuovi(self, B):
        """Due cerchi, il ponte e le stanghette, sullo stesso contorno."""
        V, T = [], []

        def tubo(linea, su, largo, alto, chiuso=False):
            """Una striscia a sezione rettangolare: linea [n, 3], su = direzione dell'altezza, per ogni punto."""
            linea = np.array(linea, float)
            avanti = np.roll(linea, -1, 0) - np.roll(linea, 1, 0) if chiuso else np.gradient(linea, axis=0)
            avanti /= np.linalg.norm(avanti, axis=1)[:, None]
            su = np.broadcast_to(np.asarray(su, float), linea.shape)
            su = su - avanti * (su * avanti).sum(1)[:, None]
            su = su / np.linalg.norm(su, axis=1)[:, None]
            lato = np.cross(avanti, su)
            base, n = len(V), len(linea)
            for i in range(n):
                V.extend(linea[i] + lato[i] * a * largo / 2 + su[i] * b * alto / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
            for i in range(n if chiuso else n - 1):
                a, b = base + i * 4, base + (i + 1) % n * 4
                for k in range(4):
                    T.extend([(a + k, a + (k + 1) % 4, b + (k + 1) % 4), (a + k, b + (k + 1) % 4, b + k)])
            if not chiuso:
                a, b = base, base + (n - 1) * 4
                T.extend([(a, a + 2, a + 1), (a, a + 3, a + 2), (b, b + 1, b + 2), (b, b + 2, b + 3)])

        # quanto sta avanti la montatura: una curva dolce sui punti dell'originale
        anello = [self.largo(l, .003) & ~self.largo(l, .001) for l in self.lenti]
        a = anello[0] | anello[1]
        x = self.X[a] - self.c[0]
        M = np.stack([np.ones(len(x)), x, x * x], 1)
        k = np.linalg.lstsq(M, self.davanti[a], rcond=None)[0]
        resto = np.abs(M @ k - self.davanti[a])
        k = np.linalg.lstsq(M[resto < .003], self.davanti[a][resto < .003], rcond=None)[0]
        piano = lambda x: k[0] + k[1] * (x - self.c[0]) + k[2] * (x - self.c[0]) ** 2 + .0012
        giri = []
        for l in self.lenti:
            z, x = self.Z[l], self.X[l]
            cx, cz = (x.min() + x.max()) / 2, (z.min() + z.max()) / 2
            t = np.arange(180) / 180 * 2 * np.pi
            raggi = np.arange(0, .045, self.P / 2)
            r = []
            for c_, s_ in zip(np.cos(t), np.sin(t)):
                q = self.quadretto(np.stack([cx + raggi * c_, 0 * raggi, cz + raggi * s_], 1))
                fuori = ~l[q[:, 0], q[:, 1]]
                r.append(raggi[np.argmax(fuori)])
            F = np.fft.rfft(r)
            F[9:] = 0                                                         # senza seghettature
            r = np.fft.irfft(F, 180)[::6] + .0018
            t = t[::6]
            x, z = cx + r * np.cos(t), cz + r * np.sin(t)
            giro = np.stack([x, piano(x), z], 1)
            giri.append(giro)
            radiale = giro - [cx, 0, cz]
            radiale[:, 1] = 0
            tubo(giro, radiale, .0036, .0040, True)
        # il ponte: dove i due cerchi sono più vicini, un po' sopra la metà
        a, b = (g[np.argmin(np.abs(g[:, 2] - (g[:, 2].min() + .72 * np.ptp(g[:, 2]))) + 9 * (m * (g[:, 0] - g[:, 0].mean()) < 0))] for g, m in zip(giri, (1, -1)))
        u = np.linspace(0, 1, 6)[:, None]
        ponte = a * (1 - u) + b * u + np.array([0, 0, .0022]) * (4 * u * (1 - u))
        q = self.quadretto(ponte)
        ponte[:, 1] = np.minimum(ponte[:, 1], self.sotto[q[:, 0], q[:, 1]] - .0008)
        tubo(ponte, (0, 0, 1), .0034, .0040)
        # le stanghette: dall'angolo, lungo la tempia, fin dietro l'orecchio o dentro i capelli
        albero = BVHTree.FromObject(B, bpy.context.evaluated_depsgraph_get())
        for g, m in zip(giri, (-1, 1)):
            p = g[np.argmin(np.abs(g[:, 2] - (g[:, 2].min() + .74 * np.ptp(g[:, 2]))) + 9 * (m * (g[:, 0] - g[:, 0].mean()) < 0))]
            linea = [p, p + [m * .0035, .0012, .0004]]
            ys = np.arange(p[1] + .010, self.c[1] + .100, .008)
            lato = []
            for i, y in enumerate(ys):
                h = albero.ray_cast(Vector((self.c[0] + m * .2, y, p[2])), Vector((-m, 0, 0)))[0]
                lato.append(m * (h.x - self.c[0]) if h else 0)
            da = m * (linea[-1][0] - self.c[0])
            for y, l in zip(ys, lato):
                if l > da + .007 and y > p[1] + .03:                          # capelli od orecchio: ci entra
                    linea.append([self.c[0] + m * (da + .001), y + .004, p[2]])
                    break
                da = max(l + .0012, da - .0006)
                linea.append([self.c[0] + m * da, y, p[2]])
            tubo(linea, (0, 0, 1), .0024, .0042)
        G = oggetto("occhiali", np.array(V), np.array(T))
        bm = bmesh.new()
        bm.from_mesh(G.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(G.data)
        bm.free()
        u = G.data.uv_layers.new(name=B.data.uv_layers[0].name)
        u.data.foreach_set("uv", np.full(len(G.data.loops) * 2, .5 * MARGINE, np.float32))
        solo(G)
        bpy.ops.object.shade_smooth()
        return G


class Bocca:
    """La bocca si apre: un taglio lungo la linea delle labbra (la riga più scura fra gli angoli, vista da davanti), e dietro l'interno e i denti."""

    def __init__(self, A, punti, pelle):
        self.da, self.a = sorted((punti[0], punti[2]), key=lambda p: p[0])
        x = np.linspace(self.da[0], self.a[0], 46)[2:-2]
        dz = np.arange(-20, 21) * .0004
        corda = np.interp(x, [self.da[0], self.a[0]], [self.da[2], self.a[2]])
        A.data.calc_loop_triangles()
        albero = BVHTree.FromPolygons([tuple(q) for q in punti_di(A)], [tuple(t.vertices) for t in A.data.loop_triangles])
        q = np.array([albero.ray_cast(Vector((a, -5, c + d)), Vector((0, 1, 0)))[0] or (a, self.da[1], c + d) for a, c in zip(x, corda) for d in dz], float)
        lum = (il_piu_vicino(A, q)[0] * pelle).mean(1).reshape(len(x), len(dz))
        costo = lum / np.median(lum) + (dz / .008) ** 2 * .15
        # il cammino più scuro che non salta
        salto = np.abs(np.subtract.outer(np.arange(len(dz)), np.arange(len(dz)))) * .05
        tot, chi = costo[0], []
        for c in costo[1:]:
            k = (tot + salto).argmin(1)
            chi.append(k)
            tot = (tot + salto).min(1) + c
        i = [int(tot.argmin())]
        for k in chi[::-1]:
            i.append(int(k[i[-1]]))
        z = corda + dz[i[::-1]]
        self.u = lambda x: (np.asarray(x) - self.da[0]) / (self.a[0] - self.da[0]) * 2 - 1
        self.curva = np.polyfit(np.r_[-1, self.u(x), 1], np.r_[self.da[2], z, self.a[2]], 4, w=np.r_[4, np.ones(len(x)), 4])
        self.profondo = np.polyfit(self.u(x), q.reshape(len(x), len(dz), 3)[np.arange(len(x)), i[::-1], 1], 2)
        print(f"  bocca {1000 * (self.a[0] - self.da[0]):.0f} mm, la linea si scosta di {1000 * np.abs(np.polyval(self.curva, self.u(x)) - corda).max():.1f} mm")

    def linea(self, x):
        return np.polyval(self.curva, np.clip(self.u(x), -1, 1))

    def davanti(self, x):
        return np.polyval(self.profondo, np.clip(self.u(x), -1, 1))

    def taglia(self, B):
        """Torna per ogni vertice di B: 1 labbro di sopra, -1 di sotto, 0 il resto; e chi sta fermo con la testa (denti, fondo della bocca)."""
        bm = bmesh.new()
        bm.from_mesh(B.data)
        uv = bm.loops.layers.uv.active
        qui = lambda p: self.da[0] < p.x < self.a[0] and abs(p.z) < .016 and p.y < self.davanti(p.x) + .012
        for x in bm.verts:
            x.co.z -= float(self.linea(x.co.x))                              # la linea diventa dritta
        facce = [f for f in bm.faces if qui(f.calc_center_median()) and f.normal.y < .2]
        geom = list({e for f in facce for e in (*f.verts, *f.edges)}) + facce
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), dist=.0003)
        sulla = {x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMVert)}
        for x in sulla:
            x.co.z = 0
        bordo = [e for e in bm.edges if e.verts[0] in sulla and e.verts[1] in sulla and len(e.link_faces) == 2]
        bordo = [e for e in bordo if (e.link_faces[0].calc_center_median().z > 0) != (e.link_faces[1].calc_center_median().z > 0)]
        bmesh.ops.split_edges(bm, edges=bordo)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        lati = [e for e in bm.edges if e.is_boundary and all(abs(x.co.z) < 1e-6 and x.co.y < self.davanti(x.co.x) + .02 for x in e.verts)]
        labbro = {}
        for x in bm.verts:
            if self.da[0] - .002 < x.co.x < self.a[0] + .002 and abs(x.co.z) < .035 and x.co.y < self.davanti(x.co.x) + .02:
                labbro[x] = np.sign(np.mean([f.calc_center_median().z for f in x.link_faces]))
        for x in {x for e in lati for x in e.verts}:                          # gli angoli restano uniti
            if len({f.calc_center_median().z > 0 for e in x.link_edges if e in lati for f in e.link_faces}) > 1:
                labbro[x] = 0

        def pezzo(punti, quadretto):
            f = bm.faces.new(punti)
            f.smooth = True
            for l in f.loops:
                l[uv].uv = ((quadretto + .5) * MARGINE, .5 * MARGINE)
        # l'interno: da ogni labbro un foglio scuro che rientra
        fermi, copia, fondo = set(), {}, {}
        for e in lati:
            su = e.link_faces[0].calc_center_median().z > 0
            a, b = sorted(e.verts, key=lambda x: x.co.x)
            for x in (a, b):
                if x not in copia:
                    copia[x] = bm.verts.new(x.co)
                    labbro[copia[x]] = labbro.get(x, 0)
                    c = (self.da[0] + self.a[0]) / 2
                    fondo[x] = bm.verts.new((c + (x.co.x - c) * .8, x.co.y + .020, 0))
                    fermi.add(fondo[x])
            giro = [copia[a], copia[b], fondo[b], fondo[a]]                   # quello di sopra guarda in giù, quello di sotto in su
            pezzo(giro[::-1] if su else giro, 1)
        # i denti di sopra: una striscia dietro il labbro
        colonne = []
        for x in np.linspace(self.da[0], self.a[0], 9)[1:-1]:
            y = float(self.davanti(x)) + .0055
            colonne.append([bm.verts.new((x, y, z)) for z in (.004, -.0045)])
            fermi.update(colonne[-1])
        for (a, b), (c, d) in zip(colonne, colonne[1:]):
            pezzo([a, b, d, c], 2)
        for x in bm.verts:
            x.co.z += float(self.linea(x.co.x))
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.verts.index_update()
        L, F = np.zeros(len(bm.verts)), np.zeros(len(bm.verts), bool)
        for x, k in labbro.items():
            L[x.index] = k
        F[[x.index for x in fermi]] = True
        bm.to_mesh(B.data)
        bm.free()
        print(f"  tagliata in {len(lati) // 2} pezzi")
        return L, F


def allarga(a, ok):
    """Il colore oltre il bordo dei pezzi, così da lontano non entra il nero."""
    a, prima, ok = a.copy(), ok, ok.copy()
    for _ in range(40):
        peso = sum(np.roll(ok, s, k) for s in (1, -1) for k in (0, 1)).astype(float)
        somma = sum(np.roll(a * ok[..., None], s, k) for s in (1, -1) for k in (0, 1))
        nuovi = ~ok & (peso > 0)
        a[nuovi] = (somma / np.maximum(peso, 1)[..., None])[nuovi]
        ok |= nuovi
    a[~ok] = np.median(a[ok], 0)
    return np.where(prima[..., None], a, sfoca(a, 3))


def posizioni(B, n):
    """Dove sta nello spazio ogni pixel della texture di B; fuori dai pezzi è nan."""
    me = B.data
    me.calc_loop_triangles()
    v = punti_di(B)
    u = np.array([x.uv[:] for x in me.uv_layers[0].data])
    T, Lo = np.array([x.vertices[:] for x in me.loop_triangles]), np.array([x.loops[:] for x in me.loop_triangles])
    return stendi_su(u[Lo], v[T], n)


def stendi_su(uv, V, n):
    """V [triangolo, angolo, k] portato sulla texture larga n; il resto è nan."""
    dove = np.full((n, n, V.shape[2]), np.nan)
    for q, v in zip(uv * [n, -n] + [0, n], V):
        x0, y0 = np.maximum(np.floor(q.min(0) - 1).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0) + 1).astype(int), n - 1)
        if x0 > x1 or y0 > y1:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        a, b, c = q
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9:
            continue
        s = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d
        t = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d
        k = (s > -.02) & (t > -.02) & (s + t < 1.02)
        dove[y0:y1 + 1, x0:x1 + 1][k] = (v[0] * (1 - s - t)[..., None] + v[1] * s[..., None] + v[2] * t[..., None])[k]
    return dove


def mani(P, cartella, tono):
    """Le mani del colore del viso, un po' più segnate."""
    c = P.c
    nome = next(n for n in c.mat if "body" in n)
    f = os.path.join(cartella, nome + "_color.png")
    a = leggi(f)
    n = a.shape[0]
    w = c.pesi("hand", "f_", "thumb")
    k = ~P.pelle
    m = np.nan_to_num(stendi_su(c.uvc[c.c[k]], w[c.t[k]][..., None], n)[..., 0])
    pelle = (a[..., 0] - a[..., 2] > .10) & (a[..., 0] > 1.1 * a[..., 1])
    m = sfoca((m > .35) & pelle, max(1, n // 512))
    if m.max() < .5:
        return
    medio = np.median(a[m > .8][:, :3], 0)
    nuovo = tono * .96 * np.clip(a[..., :3] / medio, 0, 1.6) ** 1.25
    a[..., :3] = a[..., :3] * (1 - m[..., None]) + nuovo * m[..., None]
    scrivi_png(f, a)


# ---------- tutto nell'FBX ----------
def vicini(q, W, largo, vietati=None):
    """Pesi dei punti W attorno al più vicino a ogni q, larghi "largo" metri, e la distanza del più vicino. vietati [q, W]: chi non si guarda."""
    d = np.sqrt(((q[:, None] - W[None]) ** 2).sum(2))
    if vietati is not None:
        d = d + vietati
    m = d.min(1)
    w = np.exp(-(d - m[:, None]) ** 2 / (2 * largo ** 2))
    return w / w.sum(1)[:, None], m


def scrivi(P, V, B, loro, nostri, uv, distendi, labbro, fermi):
    c = P.c
    me = B.data
    me.calc_loop_triangles()
    vb = punti_di(B)
    T, Lo = np.array([x.vertices[:] for x in me.loop_triangles]), np.array([x.loops[:] for x in me.loop_triangles])
    _, i, n = np.unique(np.sort(T, 1), axis=0, return_inverse=True, return_counts=True)
    T, Lo = (x[n[i.ravel()] == 1] for x in (T, Lo))                           # due facce sugli stessi tre punti (un lembo piegato): via tutte e due
    vn = a_unity(vb)
    nomi = list(c.w)
    W = np.zeros((len(c.v), len(nomi)))
    for k, o in enumerate(nomi):
        i, w, _ = c.w[o]
        W[i, k] += w
    W /= np.maximum(W.sum(1), 1e-9)[:, None]
    # pesi: dalla pelle Rocketbox; quello che sta fuori dal collo (capelli, crocchia, orecchie) segue la testa
    pv = np.unique(c.t[P.viso])
    k, d = vicini(vn, V[pv], .008)
    wn = k @ W[pv]
    testa = np.maximum(gradino(d, .018, .035), gradino(vn[:, 1], P.occhio[1] - .10, P.occhio[1] - .06))[:, None]
    solo_testa = np.zeros(len(nomi))
    solo_testa[nomi.index("DEF-head")] = 1
    testa[fermi] = 1                                                         # occhiali e denti: attaccati alla testa, senza espressioni
    wn = wn * (1 - testa) + solo_testa * testa
    # espressioni: ogni punto del viso nuovo cade su un punto del nostro (occhi su occhi, bocca su bocca) e ne prende il movimento
    f = piega(np.r_[loro, loro + [0, .06, 0]], np.r_[nostri, nostri + [0, .06, 0]])
    q = a_unity(f(vb))
    fronte = np.where((vn[:, 2] > P.occhio[2] - .075) & (vn[:, 1] > P.occhio[1] - .16) & (np.abs(vn[:, 0]) < .075) & ~fermi)[0]
    pf = pv[(V[pv, 2] > P.occhio[2] - .10)]
    shapes = [o for o in c.fbx.oggetti if o.nome == "Geometry" and o.p(2) == "Shape"]
    moto = {}
    for o in shapes:
        moto[o.id] = np.zeros((len(c.v), 3))
        np.add.at(moto[o.id], o.f("Indexes").p(0), o.f("Vertices").p(0).reshape(-1, 3))
    # le labbra: quello di sotto prende solo da chi scende con la mandibola, quello di sopra solo dagli altri
    giu = -next(moto[o.id] for o in shapes if o.etichetta.startswith("AK_25"))[pf][:, 2]
    giu = giu / giu.max()
    vietati = ((labbro[fronte] < 0)[:, None] & (giu < .30)) | ((labbro[fronte] > 0)[:, None] & (giu > .12))
    k, d = vicini(q[fronte], V[pf], .0022, vietati)
    k = k * (1 - gradino(d, .012, .030))[:, None]
    # corpo + testa
    corpo_t = ~P.pelle
    usati, t0 = np.unique(c.t[corpo_t], return_inverse=True)
    n0 = c.normali_angoli()[corpo_t]
    prima, dopo = normali_di(P.V, c.t)[c.t[corpo_t]], normali_di(V, c.t)[c.t[corpo_t]]
    x, cos = np.cross(prima, dopo), (prima * dopo).sum(-1)[..., None]           # la rotazione più corta da prima a dopo
    g = n0 * cos + np.cross(x, n0) + x * (x * n0).sum(-1)[..., None] / np.maximum(1 + cos, 1e-3)
    n0 = np.where(cos > -.5, g, n0)
    nn = np.array([l.vector[:] for l in me.corner_normals]) if hasattr(me, "corner_normals") else np.array([l.normal[:] for l in me.loops])
    nn = a_unity(nn)[Lo]
    mt = next(i for i, n in enumerate(c.mat) if "head" in n)
    forme = {}
    for o in shapes:
        x = forme[o.etichetta[:5]] = k @ moto[o.id][pf]
        i = np.where(np.linalg.norm(x, axis=1) > .02)[0]
        if not len(i):
            i, x = np.array([0]), np.zeros((len(fronte), 3))
        o.f("Indexes").prop[0] = ("i", Arr.da("i", fronte[i] + len(usati)))
        o.f("Vertices").prop[0] = ("d", Arr.da("d", x[i]))
        o.f("Normals").prop[0] = ("d", Arr.da("d", np.zeros((len(i), 3))))
        canale = next((l.p(2) for l in c.fbx.legami if l.p(1) == o.id), None)
        for s in c.fbx.oggetti:
            if s.prop and s.id == canale and s.f("FullWeights"):
                s.f("FullWeights").prop[0] = ("d", Arr.da("d", np.full(len(i), 100.)))
    riposo = sum((q * forme[f] for f, q in distendi.items()), np.zeros((len(fronte), 3)))       # lo sguardo torna calmo
    vn[fronte] += riposo @ c._riposo[:3, :3].T * [1, 1, -1]
    c.posa()
    c.cambia_mesh(np.r_[V[usati], vn], np.r_[W[usati], wn], nomi, np.r_[t0.reshape(-1, 3), T + len(usati)], np.r_[c.uvc[c.c[corpo_t]], uv[Lo]],
                  np.r_[n0, nn], np.r_[c.m[corpo_t], np.full(len(T), mt)])
    crea = c.fbx.f("Creator") if any(r.nome == "Creator" for r in c.fbx.radici) else c.fbx.f("FBXHeaderExtension").f("Creator")
    crea.prop[0] = ("S", crea.prop[0][1] + SEGNO)
    return len(T), corpo_t.sum()


def uno(L, nome, a, voce, teste):
    file = os.path.join(a.cartella, nome + ".fbx")
    if SEGNO in open(file, "rb").read():
        raise SystemExit(f"{nome}: ha già la testa nuova; prima va rifatto con genera_folla_rocketbox.py")
    from corporature import togli
    D = teste[voce["testa"]]
    P = Persona(file)
    togli(P.c)
    d = np.zeros_like(P.V)
    if voce.get("corpo", 1):
        d = corpo(L, P, nome, voce.get("corpo", 1))
    V = P.V + d
    # il petto che viene con la testa resta sotto i vestiti, che adesso hanno un'altra forma
    sotto = P.pelle_sola & (P.V[:, 1] < P.occhio[1] - .16)
    V[sotto] -= (normali_di(V, P.c.t) * (.012 * gradino(np.abs(P.V[:, 0]), .068, .088) * gradino(P.occhio[1] - P.V[:, 1], .16, .18))[:, None])[sotto]
    if voce.get("gonna"):
        V = gonna(P, V, voce["gonna"])
    if voce.get("tacco") is not None:
        V = piedi(P, V, voce["tacco"])
    P.c.posa()
    A = carica(os.path.join(a.scaricati, voce["testa"], "scene.gltf"), D.get("gira", 0))
    q, sporge = punti_di(A), np.zeros(len(A.data.vertices), bool)
    for x0, x1, z0, z1 in D.get("via", []):
        sporge |= (q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 2] > z0) & (q[:, 2] < z1)
    loro, nostri, taglio, capelli = su_rocketbox(A, D, P)
    occhiali = Occhiali(A, loro[:2], np.array(D.get("pelle", (1, 1, 1)))) if D.get("occhiali") else None
    bocca = Bocca(A, loro[3:6], np.array(D.get("pelle", (1, 1, 1))))
    B, estremi = fondi(A, P, V, D, taglio, capelli, voce.get("fondo", 1), sporge, occhiali)
    viso = (loro[0] + loro[1]) / 2 + [0, 0, -.025]
    intera = B.data
    # la stesa della texture riesce o no per un soffio, e non sempre allo stesso modo: si riprova con qualche triangolo in più o in meno
    prove = [("ANGLE_BASED", k * 23 * (-1) ** k) for k in range(9)] + [("MINIMUM_STRETCH", 0)]     # l'ultima è lenta e fa le pieghe
    for modo, di_piu in prove:
        B.data = intera.copy()
        alleggerisci(B, D.get("triangoli", TRIANGOLI) + di_piu)
        if D.get("colletto"):
            sotto_i_vestiti(B, P, V, capelli, .010 if D["colletto"] is True else D["colletto"])
        u, li, v, grande = stendi(B, A if D.get("foulard") else None, modo)
        uv = ingrandisci(B, u, li, v, viso, grande)
        if largo_del_viso(uv, li, v, viso) >= .03:
            break
    if (modo, di_piu) != prove[0]:
        print(f"  stesa {'di nuovo' if modo != 'ANGLE_BASED' else f'con {di_piu:+d} triangoli'}, viso {largo_del_viso(uv, li, v, viso):.3f}")
    if not np.isfinite(uv).all() or largo_del_viso(uv, li, v, viso) < .01:
        raise SystemExit(f"{nome}: la texture della testa non si stende (viso {largo_del_viso(uv, li, v, viso):.3f}); prova con \"salda\" o altri \"triangoli\"")
    uv = MARGINE + (1 - MARGINE) * uv                                        # un margine a sinistra e in basso, per i colori di montatura, bocca e denti
    B.data.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel())
    tex = os.path.join(a.cartella, nome + "_tex")
    tono = texture(A, B, P, V, D, taglio, estremi, capelli, loro[2], loro[6], tex, occhiali)
    if not voce.get("guanti"):
        mani(P, tex, tono)
    G = occhiali.nuovi(B) if occhiali else None
    labbro, fermi = bocca.taglia(B)
    if G:
        labbro, fermi = np.r_[labbro, np.zeros(len(G.data.vertices))], np.r_[fermi, np.ones(len(G.data.vertices), bool)]
        solo(B, G)
        bpy.ops.object.join()
    uv = np.empty(len(B.data.loops) * 2, np.float32)
    B.data.uv_layers[0].data.foreach_get("uv", uv)
    nt, nc = scrivi(P, V, B, loro, nostri, uv.reshape(-1, 2).astype(np.float64), D.get("distendi", {}), labbro, fermi)
    P.c.fbx.salva(file)
    print(f"[ANZIANO] {nome}: testa {voce['testa']} {nt} triangoli, corpo {nc}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--scaricati", required=True)
    a.add_argument("--mpfb", required=True)
    a.add_argument("--assets", required=True)
    a.add_argument("--ricetta", default=RICETTA)
    a.add_argument("--cartella", default=PERSONAGGI, help="dove stanno gli FBX (per le prove)")
    a.add_argument("id", nargs="*")
    a = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
    r = json.load(open(a.ricetta, encoding="utf-8"))
    voci = {p["id"]: p["vecchio"] for p in r["personaggi"] if p.get("vecchio") and p["vecchio"].get("testa")}
    L = Libreria(a.mpfb, a.assets)
    for n in a.id or voci:
        uno(L, n, a, voci[n], r["teste"])


if __name__ == "__main__":
    main()
