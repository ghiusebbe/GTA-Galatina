"""Fa la versione da lontano di ogni veicolo: un pezzo solo, senza interni, coi colori nei vertici.

Il modello intero ha una ventina di pezzi e quasi trenta materiali: con settanta auto parcheggiate in un paese il
processore passa il tempo a disegnare quelle. Oltre i 40 m il gioco (Core/AutoLontana.cs) mostra al loro posto
Assets/Salento/Resources/Salento/VeicoliLontani/<n>.bytes, che esce da qui.

  - si tengono solo le facce che si vedono da fuori (via interni, sotto, motore), poi si semplificano;
  - le ruote diventano dischi a 12 lati, con il colore vero di gomma e cerchio;
  - la carrozzeria da verniciare resta bianca e segnata: il colore glielo dà il gioco, lo stesso dell'auto intera;
  - le livree dipinte (Gazzella, ambulanza, taxi...) si semplificano meno e usano il materiale dell'auto intera;
  - al posto della targa del modello ci sono due rettangoli dove il gioco monta le sue (Tools/posa_targhe.py), col loro
    colore medio: una targa nera non deve diventare bianca allontanandosi;
  - moduli opzionali e lampeggianti restano fuori: i primi sono spenti, i secondi li disegna sempre il gioco.

Le misure sono nel sistema delle ruote (centro delle quattro ruote; x a destra, y in alto, z avanti), come in
Tools/posa_stemmi.py: così non conta come Unity gira gli FBX.

Uso (da rilanciare quando si rifà un veicolo; senza numeri li fa tutti, saltando quelli già aggiornati):
  blender -b --python Tools/veicoli_lontani.py -- [numeri...]
  blender -b --python Tools/veicoli_lontani.py -- anteprima <immagine.png> <metri> <numeri...>
L'anteprima mette l'auto intera (dietro) e quella lontana (davanti) viste a <metri> con le 720 righe del gioco, ingrandite.
"""
import collections
import glob
import hashlib
import json
import math
import os
import re
import struct
import sys
import uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RISORSE = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento")
VEICOLI = os.path.join(RISORSE, "Veicoli")
USCITA = os.path.join(RISORSE, "VeicoliLontani")

MAGIA, VERSIONE = b"VLON", 1
TRIANGOLI = 1400                 # carrozzeria, vetri e fanali; le ruote se ne aggiungono circa 400
TRIANGOLI_LIVREA = 3000
LATI_RUOTA = 12
# Categoria del vertice, scritta nella trasparenza del colore: la legge VeicoloLontano.shader
FISSO, LUCE, ROSSO, VETRO, VERNICE = 0, 64, 128, 191, 255
# Stesso ordine di Looks.s_bodyPaints: il primo che il modello ha è quello che si vernicia
VERNICI = ("vernice", "blu_cc", "azzurro_ps", "giallo_taxi", "bianco_auto", "verde_fse", "arancio_trattore")


def impronta(fbx):
    """sha256 del modello, anche quando è solo il segnaposto di Git LFS (che la riporta)."""
    with open(fbx, "rb") as f:
        dati = f.read()
    if dati.startswith(b"version https://git-lfs"):
        return dati.split(b"oid sha256:")[1][:64].decode()
    return hashlib.sha256(dati).hexdigest()


def leggi(path):
    """Rilegge un .bytes (per anteprime e controlli). Stesso formato di AutoLontana.Leggi."""
    with open(path, "rb") as f:
        d = f.read()
    if d[:4] != MAGIA or d[4] != VERSIONE:
        raise ValueError("formato sconosciuto")
    r = {"impronta": d[5:37].hex()}
    scala, nv, n0, quanti = struct.unpack_from("<fHIB", d, 37)
    p, livree = 37 + 11, []
    for _ in range(quanti):                 # materiali propri: nome e numero di indici
        ln = d[p]
        livree.append((d[p + 1:p + 1 + ln].decode(), struct.unpack_from("<I", d, p + 1 + ln)[0]))
        p += 5 + ln

    def blocco(fmt, k, n):
        nonlocal p
        v = struct.unpack_from("<%d%s" % (k * n, fmt), d, p)
        p += struct.calcsize("<%d%s" % (k * n, fmt))
        return [v[i:i + k] for i in range(0, k * n, k)]
    r["pos"] = [tuple(c * scala / 32767 for c in v) for v in blocco("h", 3, nv)]
    r["nor"] = [tuple(c / 127 for c in v) for v in blocco("b", 3, nv)]
    r["col"] = blocco("B", 4, nv)
    r["uv"] = blocco("f", 2, nv) if livree else []
    r["tri"] = blocco("H", 3, n0 // 3)
    r["livree"] = [(nome, blocco("H", 3, n // 3)) for nome, n in livree]
    if p != len(d):
        raise ValueError("file di lunghezza sbagliata")
    return r


def scrivi_meta(path):
    """Il .meta di Unity, con un identificativo che dipende solo dal nome: rifare il file non lo cambia."""
    if os.path.exists(path + ".meta"):
        return
    guid = uuid.uuid5(uuid.NAMESPACE_URL, "salento/" + os.path.relpath(path, ROOT).replace("\\", "/")).hex
    cartella = os.path.isdir(path)
    with open(path + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write("fileFormatVersion: 2\nguid: %s\n" % guid)
        f.write("folderAsset: yes\nDefaultImporter:\n" if cartella else "TextScriptImporter:\n")
        f.write("  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


# --------------------------------------------------------------------------------------------- Blender

def categoria(nome, tinta):
    if nome.startswith(tinta):
        return VERNICE
    if nome.startswith("vetro_auto"):
        return VETRO
    if nome.startswith("fanale_rosso"):
        return ROSSO
    if nome.startswith(("fanale", "retromarcia")):
        return LUCE
    return FISSO


class Materiali:
    """Colore (come lo vede Unity) di ogni materiale: numero scritto nell'FBX, o media della texture sulla faccia."""

    def __init__(self):
        self.d = {}

    def get(self, m):
        import numpy as np
        if m.name in self.d:
            return self.d[m.name]
        col, img = (0.5, 0.5, 0.5), None
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
        if b:
            s = b.inputs["Base Color"]
            col = tuple(s.default_value[:3])
            if s.links and s.links[0].from_node.type == "TEX_IMAGE":
                im = s.links[0].from_node.image
                if im and im.size[0]:
                    img = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], -1)
                    col = (1.0, 1.0, 1.0)
        self.d[m.name] = (col, img)
        return self.d[m.name]


CAMPIONI = [(1 / 3, 1 / 3), (0.6, 0.2), (0.2, 0.6), (0.2, 0.2), (0.45, 0.45), (0.1, 0.45), (0.45, 0.1)]
FITTI = [((i + 1 / 3) / 8, (j + 1 / 3) / 8) for i in range(8) for j in range(8 - i)]     # per la media di una texture


def media(img, uv):
    h, w = img.shape[:2]
    tot = [0.0, 0.0, 0.0]
    for a, b in FITTI:
        u = uv[0][0] * (1 - a - b) + uv[1][0] * a + uv[2][0] * b
        v = uv[0][1] * (1 - a - b) + uv[1][1] * a + uv[2][1] * b
        p = img[int((v % 1.0) * h) % h, int((u % 1.0) * w) % w]
        for i in range(3):
            tot[i] += float(p[i])
    return tuple(t / len(FITTI) for t in tot)


def direzioni():
    from mathutils import Vector
    out = []
    for elev, n in ((3, 16), (22, 12), (50, 8), (80, 4)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (elev == 22)) / n
            e = math.radians(elev)
            out.append(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))))
    return out


def targhe_di(numero):
    """Le targhe che il gioco monta su un veicolo: quattro angoli (x destra, y avanti, z su) e colore medio di ognuna."""
    import bpy
    import numpy as np
    from mathutils import Vector

    def carica(nome):
        with open(os.path.join(RISORSE, nome), encoding="utf-8") as f:
            return json.load(f)
    posto = next((v for v in carica("targhe_veicoli.json")["veicoli"] if str(v["model"]) == numero), None)
    if posto is None:
        return []
    v = next(v for v in carica("veicoli.json")["veicoli"] if str(v["model"]) == numero)
    tipo = v.get("targa") or ("moto" if v.get("tipo") in ("moto", "ape") else "moderna")
    d, out = carica("targhe.json"), []
    im = bpy.data.images.load(os.path.join(RISORSE, "targhe.png"))
    larg, alt = im.size
    px = np.empty(larg * alt * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(alt, larg, 4)
    for lato, verso in (("ant", 1), ("post", -1)):
        p = posto.get(lato)
        if not p:
            continue
        f = next(x for x in d["formati"] if x["id"] == p["formato"])
        c = next(x for x in d["targhe"] if x["tipo"] == tipo and x["formato"] == p["formato"])
        y, x = int(c["v"] * alt), int(c["u"] * larg)
        col = tuple(float(k) for k in px[y:y + int(c["h"] * alt), x:x + int(c["w"] * larg), :3].mean((0, 1)))
        a = math.radians(p["pitch"])
        n = Vector((0, verso * math.cos(a), math.sin(a)))
        su = Vector((0, -verso * math.sin(a), math.cos(a))) * f["alt"] / 2
        dx = su.cross(n).normalized() * f["larg"] / 2
        m = Vector((p["l"], p["f"], p["u"]))
        out.append(((m - dx - su, m + dx - su, m + dx + su, m - dx + su), col))
    return out


def fai(fbx, fuori):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    ob = {o.name: o for o in bpy.data.objects}
    ruote = [ob.get("Ruota%d" % i) for i in range(4)]
    if None in ruote:
        return None

    # sistema delle ruote
    w = [r.matrix_world.translation.copy() for r in ruote]
    centro = sum(w, Vector()) / 4
    avanti = (w[0] + w[1] - w[2] - w[3]) / 2
    avanti.z = 0
    avanti.normalize()
    su = Vector((0, 0, 1))
    destra = avanti.cross(su)
    assi = Matrix((destra, avanti, su))      # destrorso: x destra, y avanti, z su (y e z si scambiano solo scrivendo)

    def dentro(o, gruppo):
        while o:
            if o.name.startswith(gruppo):
                return True
            o = o.parent
        return False

    nomi = [m.name for o in ob.values() if o.type == "MESH" for m in o.data.materials if m]
    tinta = next((v for v in VERNICI if any(n.startswith(v) for n in nomi)), "vernice")
    mat = Materiali()
    targhe = targhe_di(os.path.splitext(os.path.basename(fbx))[0])

    # tutti i triangoli: (posizioni, normale, uv, materiale, è_di_ruota)
    tri, tri_ruota = [], [[] for _ in range(4)]
    for o in ob.values():
        if o.type != "MESH" or dentro(o, ("Mod_Opt_", "Mod_Lampeggiante")):
            continue
        me = o.data
        me.calc_loop_triangles()
        mw = o.matrix_world
        rov = mw.determinant() < 0
        pt = [assi @ (mw @ v.co - centro) for v in me.vertices]
        uvl = me.uv_layers.active.data if me.uv_layers.active else None
        r = next((i for i in range(4) if dentro(o, ("Ruota%d" % i,))), None)
        for t in me.loop_triangles:
            idx, lo = list(t.vertices), list(t.loops)
            if rov:
                idx.reverse()
                lo.reverse()
            a, b, c = (pt[i] for i in idx)
            n = (b - a).cross(c - a)
            if n.length < 1e-10:
                continue
            uv = [tuple(uvl[i].uv) for i in lo] if uvl else [(0, 0)] * 3
            m = me.materials[t.material_index] if me.materials else None
            if targhe and m and m.name.startswith("targa"):
                continue
            v = ((a, b, c), n.normalized(), uv, m, n.length / 2)
            tri.append(v) if r is None else tri_ruota[r].append(v)

    # facce visibili da fuori: basta un raggio che scappa via
    tutti = tri + [t for r in tri_ruota for t in r]
    vv = [p for t in tutti for p in t[0]]
    bvh = BVHTree.FromPolygons(vv, [(i, i + 1, i + 2) for i in range(0, len(vv), 3)])
    dirz = direzioni()

    def visibile(t):
        (a, b, c), n = t[0], t[1]
        g = (a + b + c) / 3
        for p in (g, g * 0.4 + a * 0.6, g * 0.4 + b * 0.6, g * 0.4 + c * 0.6):
            p = p + n * 0.003
            for d in dirz:
                if d.dot(n) > 0.06 and bvh.ray_cast(p, d)[0] is None:
                    return True
        return False
    vis = [t for t in tri if visibile(t)]

    # livree e scritte dipinte: materiali con texture che coprono una parte grande di quello che si vede
    aree = collections.Counter()
    for t in vis:
        if t[3] and mat.get(t[3])[1] is not None and not t[3].name.startswith(("plastica", "gomma", "interni", "griglia")):
            aree[t[3].name] += t[4]
    tot = sum(t[4] for t in vis)
    livree = {n: [] for n, a in aree.most_common(3) if a > tot * 0.08}

    gruppi = collections.defaultdict(list)
    for t in vis:
        if t[3] and t[3].name in livree:
            livree[t[3].name].append(t)
            continue
        cat = categoria(t[3].name if t[3] else "", tinta)
        col, img = mat.get(t[3]) if t[3] else ((0.5,) * 3, None)
        if img is not None:
            col = media(img, t[2])
        elif cat == VERNICE:
            col = (1.0, 1.0, 1.0)
        gruppi[cat, t[3].name if t[3] else ""].append((t[0], col))   # un gruppo per materiale: la targa non si mescola col paraurti

    for i, ((a, b, c, d), col) in enumerate(targhe):
        gruppi[FISSO, "targa_%d" % i] = [((a, b, c), col), ((a, c, d), col)]

    # vertici d'uscita, uniti quando sono uguali in tutto
    vert, indici, ind0, ind_livree = [], {}, [], []

    def aggiungi(lista, pts, nor, col, cat, uv=None):
        # y e z si scambiano: il sistema diventa sinistrorso come quello di Unity, e il giro dei vertici si inverte
        for i in (0, 2, 1):
            p, n = pts[i], nor[i]
            k = (round(p.x, 4), round(p.z, 4), round(p.y, 4), round(n.x * 127), round(n.z * 127), round(n.y * 127),
                 *(max(0, min(255, round(c * 255))) for c in col), cat, *(uv[i] if uv else (0.0, 0.0)))
            if k not in indici:
                indici[k] = len(vert)
                vert.append(k)
            lista.append(indici[k])

    def a_mesh(pezzi, angolo, obiettivo):
        """Salda i triangoli, li semplifica fino a "obiettivo" e dà le normali morbide sotto "angolo" gradi."""
        me = bpy.data.meshes.new("g")
        pp = [p for t in pezzi for p in t[0]]
        me.from_pydata(pp, [], [(i, i + 1, i + 2) for i in range(0, len(pp), 3)])
        if len(pezzi[0]) > 2:                       # livrea: le UV viaggiano con gli angoli
            l = me.uv_layers.new(name="uv").data
            for i, u in enumerate(u for t in pezzi for u in t[2]):
                l[i].uv = u
        o = bpy.data.objects.new("g", me)
        bpy.context.scene.collection.objects.link(o)
        m = o.modifiers.new("salda", "WELD")
        m.merge_threshold = 0.0015
        if obiettivo < len(pezzi):
            m = o.modifiers.new("semplifica", "DECIMATE")
            m.ratio = obiettivo / len(pezzi)
            m.use_collapse_triangulate = True
        ris = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ris.polygons.foreach_set("use_smooth", [True] * len(ris.polygons))
        ris.set_sharp_from_angle(angle=math.radians(angolo))
        ris.calc_loop_triangles()
        return ris

    semplici = sum(len(g) for g in gruppi.values())
    for (cat, _), g in gruppi.items():
        ob_t = max(min(len(g), 200), round(len(g) * min(1.0, TRIANGOLI / semplici)))   # targhe e pezzi piccoli restano interi
        me = a_mesh(g, 40, ob_t)
        uno = len({c for _, c in g}) == 1
        if not uno:
            pp = [p for t in g for p in t[0]]
            vicino = BVHTree.FromPolygons(pp, [(i, i + 1, i + 2) for i in range(0, len(pp), 3)])

            def faccia(q, n):
                """La faccia vera più vicina che guarda dalla stessa parte (il retro della targa è a un centimetro)."""
                _, m, i, _ = vicino.find_nearest(q)
                if m.dot(n) < 0.5:
                    altre = [(d, k) for _, m, k, d in vicino.find_nearest_range(q, 0.05) if m.dot(n) >= 0.5]
                    if altre:
                        return min(altre)[1]
                return i
        for t in me.loop_triangles:
            pts = [me.vertices[i].co for i in t.vertices]
            if uno:
                col = g[0][1]
            else:                                   # colore delle facce vere che stavano lì
                cc = []
                for a, b in CAMPIONI:
                    q = pts[0] * (1 - a - b) + pts[1] * a + pts[2] * b
                    cc.append(g[faccia(q, t.normal)][1])
                col = tuple(sum(c[i] for c in cc) / len(cc) for i in range(3))
                col = tuple(round(c * 24) / 24 for c in col)   # pochi colori: i vertici vicini si uniscono
            aggiungi(ind0, pts, [me.corner_normals[i].vector for i in t.loops], col, cat)
    for nome, pezzi in livree.items():
        me = a_mesh(pezzi, 40, min(len(pezzi), TRIANGOLI_LIVREA))
        ind_livree.append((nome.encode(), []))
        uvl = me.uv_layers[0].data
        for t in me.loop_triangles:
            aggiungi(ind_livree[-1][1], [me.vertices[i].co for i in t.vertices], [me.corner_normals[i].vector for i in t.loops],
                     (1, 1, 1), FISSO, [tuple(round(x, 5) for x in uvl[i].uv) for i in t.loops])

    # ruote: due facce tonde (gomma e cerchio) e il battistrada
    for r in tri_ruota:
        if not r:
            continue
        pp = [p for t in r for p in t[0]]
        lo = Vector([min(p[i] for p in pp) for i in range(3)])
        hi = Vector([max(p[i] for p in pp) for i in range(3)])
        c, raggio, mezza = (lo + hi) / 2, max(hi.y - lo.y, hi.z - lo.z) / 2, (hi.x - lo.x) / 2
        somma = {True: [0.0] * 4, False: [0.0] * 4}
        for t in r:
            if abs(t[1].x) < 0.35:
                continue
            g = (t[0][0] + t[0][1] + t[0][2]) / 3 - c
            q = math.hypot(g.y, g.z) / raggio
            if 0.62 < q < 0.78:
                continue
            col, img = mat.get(t[3]) if t[3] else ((0.1,) * 3, None)
            if img is not None:
                col = media(img, t[2])
            s = somma[q <= 0.62]
            for i in range(3):
                s[i] += col[i] * t[4]
            s[3] += t[4]
        cerchio, gomma = (tuple(s[i] / s[3] for i in range(3)) if s[3] else (0.06,) * 3 for s in (somma[True], somma[False]))

        def giro(rr, x):
            return [c + Vector((x, math.cos(2 * math.pi * i / LATI_RUOTA) * rr, math.sin(2 * math.pi * i / LATI_RUOTA) * rr))
                    for i in range(LATI_RUOTA)]
        for lato in (1, -1):
            x, n = mezza * lato, Vector((lato, 0, 0))
            est, inte, mozzo = giro(raggio, x * 0.92), giro(raggio * 0.66, x), c + Vector((x, 0, 0))
            for i in range(LATI_RUOTA):
                j = (i + 1) % LATI_RUOTA
                for f, col in (((est[i], est[j], inte[j]), gomma), ((est[i], inte[j], inte[i]), gomma), ((inte[i], inte[j], mozzo), cerchio)):
                    aggiungi(ind0, f if lato > 0 else (f[0], f[2], f[1]), [n] * 3, col, FISSO)
        a, b = giro(raggio, -mezza * 0.92), giro(raggio, mezza * 0.92)
        for i in range(LATI_RUOTA):
            j = (i + 1) % LATI_RUOTA
            na, nb = (a[i] - c), (a[j] - c)
            na.x = nb.x = 0
            na.normalize()
            nb.normalize()
            aggiungi(ind0, (a[i], a[j], b[j]), (na, nb, nb), gomma, FISSO)
            aggiungi(ind0, (a[i], b[j], b[i]), (na, nb, na), gomma, FISSO)

    if len(vert) > 65000:
        raise ValueError("troppi vertici: %d" % len(vert))
    scala = max(abs(c) for v in vert for c in v[:3])
    with open(fuori, "wb") as f:
        f.write(MAGIA + bytes([VERSIONE]) + bytes.fromhex(impronta(fbx)))
        f.write(struct.pack("<fHIB", scala, len(vert), len(ind0), len(ind_livree)))
        for nome, ii in ind_livree:
            f.write(bytes([len(nome)]) + nome + struct.pack("<I", len(ii)))
        f.write(np.array([[round(c / scala * 32767) for c in v[:3]] for v in vert], "<i2").tobytes())
        f.write(np.array([v[3:6] for v in vert], "i1").tobytes())
        f.write(np.array([v[6:10] for v in vert], "u1").tobytes())
        if ind_livree:
            f.write(np.array([v[10:12] for v in vert], "<f4").tobytes())
        f.write(np.array(ind0 + [i for _, ii in ind_livree for i in ii], "<u2").tobytes())
    scrivi_meta(fuori)
    return len(tutti), len(ind0) // 3, sum(len(ii) for _, ii in ind_livree) // 3, len(vert), ", ".join(livree)


def anteprima(png, metri, numeri):
    """Due file di auto, intere e lontane, alla distanza vera e con le righe del gioco (campo visivo 60 gradi)."""
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    tinte = [(0.7, 0.1, 0.1), (0.35, 0.55, 0.75), (0.9, 0.9, 0.88), (0.3, 0.45, 0.3), (0.85, 0.75, 0.45), (0.15, 0.25, 0.5)]
    lin = lambda c: tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

    def materiale(nome, colore, met, lis, img=None, vernice=(1, 1, 1)):
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = met, 1 - lis
        if img:
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = img
            x = m.node_tree.nodes.new("ShaderNodeMix")          # come in gioco: texture per vernice
            x.data_type, x.blend_type, x.inputs[0].default_value = "RGBA", "MULTIPLY", 1
            x.inputs[7].default_value = (*lin(vernice), 1)
            m.node_tree.links.new(t.outputs[0], x.inputs[6])
            m.node_tree.links.new(x.outputs[2], b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*lin(colore), 1)
        return m

    LISCIO = {VERNICE: (0.28, 0.72), VETRO: (0.16, 0.9)}
    passo, n = 3.4, len(numeri)
    gira = Matrix.Rotation(math.radians(35), 4, "Z")
    for i, num in enumerate(numeri):
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(VEICOLI, num + ".fbx"))
        nuovi = [o for o in bpy.data.objects if o not in prima]
        ob = {o.name.split(".")[0]: o for o in nuovi}
        w = [ob["Ruota%d" % k].matrix_world.translation.copy() for k in range(4)]
        c, av = sum(w, Vector()) / 4, (w[0] + w[1] - w[2] - w[3]) / 2
        av.z = 0
        av.normalize()
        assi = Matrix((av.cross(Vector((0, 0, 1))), av, Vector((0, 0, 1)))).to_4x4() @ Matrix.Translation(-c)
        posto = Vector(((i - (n - 1) / 2) * passo, 0, 0))
        d = leggi(os.path.join(USCITA, num + ".bytes"))
        terra = Vector((0, 0, -min(p[1] for p in d["pos"])))
        base = Matrix.Translation(posto + terra) @ gira
        nomi = [m.name for o in nuovi if o.type == "MESH" for m in o.data.materials if m]
        tinta = next((v for v in VERNICI if any(x.startswith(v) for x in nomi)), "vernice")
        colore = tinte[i % len(tinte)]
        fissi, img_livrea = {}, {}
        for o in nuovi:
            if o.type != "MESH":
                continue
            if o.name.startswith("Mod_Opt_"):
                o.hide_render = True
            for k, m in enumerate(o.data.materials):
                if m.name not in fissi:
                    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]
                    img = b.links[0].from_node.image if b.links else None
                    cat = categoria(m.name, tinta)
                    col = colore if m.name.startswith("vernice") else tuple(b.default_value[:3])
                    fissi[m.name] = materiale("v_" + m.name, col, *LISCIO.get(cat, (0, 0.2)), img,
                                                 colore if m.name.startswith("vernice") else (1, 1, 1))
                    img_livrea[re.sub(r"\.\d{3}$", "", m.name)] = img      # Blender numera i nomi già usati da un'altra auto
                    if tinta != "vernice" and m.name.startswith(tinta) and not img:
                        colore = col
                    elif tinta != "vernice" and m.name.startswith(tinta):
                        colore = (1, 1, 1)
                o.data.materials[k] = fissi[m.name]
        for o in nuovi:
            if o.parent is None:
                o.matrix_world = Matrix.Translation((0, 6.5, 0)) @ base @ assi @ o.matrix_world
        # la lontana: un materiale per categoria e colore, come farà lo shader
        me = bpy.data.meshes.new("lontana")
        tri = d["tri"] + [t for _, tt in d["livree"] for t in tt]
        di_chi = [None] * len(d["tri"]) + [nome for nome, tt in d["livree"] for _ in tt]
        me.from_pydata([(p[0], p[2], p[1]) for p in d["pos"]], [], [(a, c_, b_) for a, b_, c_ in tri])
        me.polygons.foreach_set("use_smooth", [True] * len(tri))
        me.normals_split_custom_set_from_vertices([(q[0], q[2], q[1]) for q in d["nor"]])
        slot = {}
        uv = me.uv_layers.new(name="uv").data if d["uv"] else None
        for k, p in enumerate(me.polygons):
            cat = di_chi[k] or d["col"][p.vertices[0]]
            if cat not in slot:
                slot[cat] = len(me.materials)
                if isinstance(cat, str):
                    me.materials.append(materiale("livrea", (1, 1, 1), 0.28, 0.72, img_livrea.get(cat),
                                                   colore if cat.startswith("vernice") else (1, 1, 1)))
                else:
                    col = tuple(x / 255 for x in cat[:3])
                    if cat[3] == VERNICE:
                        col = tuple(a * b_ for a, b_ in zip(col, colore))
                    me.materials.append(materiale("l", col, *LISCIO.get(cat[3], (0, 0.2))))
            p.material_index = slot[cat]
            if uv:
                for l in p.loop_indices:
                    uv[l].uv = d["uv"][me.loops[l].vertex_index]
        o = bpy.data.objects.new("lontana", me)
        sc.collection.objects.link(o)
        o.matrix_world = base
    bpy.ops.mesh.primitive_plane_add(size=400)
    bpy.context.object.data.materials.append(materiale("asfalto", (0.42, 0.41, 0.4), 0, 0.1))
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy, sole.rotation_euler = 3.5, (math.radians(48), 0, math.radians(35))
    sc.collection.objects.link(sole)
    sc.world = bpy.data.worlds.new("cielo")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.7, 0.9, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.sensor_fit, cam.data.angle, cam.data.clip_end = "VERTICAL", math.radians(60), 1000
    mira = Vector((0, 3.2, 0.6))
    cam.location = mira + Vector((0, -math.cos(math.radians(9)), math.sin(math.radians(9)))) * metri
    cam.rotation_euler = (mira - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 8
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    larg = min(1.0, (n * passo * 1.15 + 5) / (2 * metri * math.tan(math.radians(30)) * 1280 / 720))
    alt = min(1.0, 7.5 / (2 * metri * math.tan(math.radians(30))))
    sc.render.use_border = sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x = 0.5 - larg / 2, 0.5 + larg / 2
    sc.render.border_min_y, sc.render.border_max_y = max(0, 0.5 - alt / 2), min(1, 0.5 + alt / 2)
    sc.render.filepath = os.path.abspath(png)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath)       # ingrandita a quadretti, senza sfumare: si giudica quello che c'è
    k = max(1, round(1500 / im.size[0]))
    import numpy as np
    px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4).repeat(k, 0).repeat(k, 1)
    g = bpy.data.images.new("grande", px.shape[1], px.shape[0])
    g.pixels = px.ravel()
    g.filepath_raw, g.file_format = sc.render.filepath, "PNG"
    g.save()


def main():
    chiesti = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if chiesti and chiesti[0] == "anteprima":
        anteprima(chiesti[1], float(chiesti[2]), chiesti[3:])
        return
    os.makedirs(USCITA, exist_ok=True)
    scrivi_meta(USCITA)
    for fbx in sorted(glob.glob(os.path.join(VEICOLI, "*.fbx"))):
        n = os.path.splitext(os.path.basename(fbx))[0]
        fuori = os.path.join(USCITA, n + ".bytes")
        if not n.isdigit() or (chiesti and n not in chiesti):
            continue
        if not chiesti and os.path.exists(fuori) and leggi(fuori)["impronta"] == impronta(fbx):
            continue
        if os.path.getsize(fbx) < 1000:
            print("SALTO", n, "è un segnaposto: git lfs pull --include=%s" % os.path.relpath(fbx, ROOT))
            continue
        r = fai(fbx, fuori)
        print("LONTANO", n, "senza quattro ruote: niente versione lontana" if r is None else
              "da %d a %d triangoli%s, %d vertici, %d KB" % (r[0], r[1], " + %d di livrea (%s)" % (r[2], r[4]) if r[2] else "",
                                                            r[3], os.path.getsize(fuori) // 1024))


if __name__ == "__main__":
    main()
