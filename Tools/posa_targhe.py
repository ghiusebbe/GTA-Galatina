"""Trova dove attaccare le targhe italiane (davanti e dietro) su ogni veicolo.

I modelli scaricati hanno la targa americana (30 x 15 cm). Qui si cerca il posto per quella italiana, con le sue misure
vere: parte da dov'è la targa del modello e la sposta di pochi centimetri finché sta appoggiata alla lamiera senza
coprire i fari. Dietro sceglie fra lunga (52 x 11) e quadrata (30 x 21) quella che ci sta meglio. Se il modello non ha
la targa (o ne ha una sola) la cerca al centro del paraurti.

Legge Resources/Salento/veicoli.json (campo "targa" = tipo di targa) e Resources/Salento/targhe.json (misure dei formati,
da Tools/genera_targhe.py). Scrive Resources/Salento/targhe_veicoli.json, che Core/Targhe.cs usa per montarle.
Le misure sono nel sistema delle ruote, le stesse di Tools/posa_stemmi.py: f avanti, u in alto, l verso il lato di Ruota1,
pitch in gradi, "su" il pezzo su cui sta la targa (così cade col paraurti), "fondo" quanto è spessa dietro per arrivare
alla lamiera. Dopo questo va rilanciato Tools/posa_stemmi.py: la scritta del modello gira attorno alla targa.

Uso (da rilanciare quando si rifà un veicolo; con dei numeri rifà solo quelli):
  blender -b --python Tools/posa_targhe.py -- [numeri...]
  blender -b --python Tools/posa_targhe.py -- anteprima <immagine.png> [numeri...]     # primi piani, davanti e dietro
"""
import collections
import json
import math
import os
import re
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posa_stemmi as ps  # noqa: E402

RISORSE = os.path.join(ps.ROOT, "Assets", "Salento", "Resources", "Salento")
FOGLIO, MISURE = os.path.join(RISORSE, "targhe.png"), os.path.join(RISORSE, "targhe.json")
OUT = os.path.join(RISORSE, "targhe_veicoli.json")
FARI = ("Fari", "Frecce", "Faro")
STACCO = 0.003                      # la targa sta 3 mm davanti al punto più sporgente della lamiera
# Modelli con la targa dipinta nella texture: quella nuova ci va sopra. Punto (l, f, u) e inclinazione in gradi.
DIPINTE = {(462, "post"): (-0.018, -0.90, 0.157, 24.0), (422, "post"): (0.0, -2.38, 0.15, 0.0)}
# Auto vere con la targa di lato (lo scudetto dell'Alfa sta in mezzo): resta dov'è nel modello, non viene verso il centro.
DI_LATO = {(540, "ant")}


def carica(percorso):
    with open(percorso, encoding="utf-8") as f:
        return json.load(f)


def tipo_di(v):
    """Tipo di targa di un veicolo: quello scritto in veicoli.json, se no la moderna (da moto per moto e Ape)."""
    return v.get("targa") or ("moto" if v.get("tipo") in ("moto", "ape") else "moderna")


def apri(n):
    """Carica l'FBX: assi delle ruote, forme senza la targa del modello, e dove stava quella targa."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ps.VEICOLI, f"{n}.fbx"))
    ob = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    tutti = {o.name: o for o in bpy.data.objects}
    if not all(f"Ruota{i}" in tutti for i in range(4)):
        return None
    # le ruote delle moto a destra sono punti vuoti: il gioco legge il perno, qui lo stesso
    w = [tutti[f"Ruota{i}"].matrix_world.translation.copy() for i in range(4)]
    c = sum(w, Vector()) / 4
    fwd = (w[0] + w[1] - w[2] - w[3]) / 2
    fwd.z = 0
    fwd.normalize()
    lat = Vector((0, 0, 1)).cross(fwd) * -1          # verso Ruota1 (destra): vale anche per le moto, con le ruote in fila
    vert, tri, nomi, targa = [], [], [], []
    for o in ob.values():
        if any(p.name.startswith("Mod_Opt_") for p in [o, *antenati(o)]):
            continue
        me, mw = o.data, o.matrix_world
        me.calc_loop_triangles()
        base = len(vert)
        q = [(mw @ v.co) - c for v in me.vertices]
        q = [Vector((p.dot(lat), p.dot(fwd), p.z)) for p in q]          # x = l, y = f, z = u
        vert += q
        for t in me.loop_triangles:
            m = me.materials[t.material_index] if me.materials else None
            if m and m.name.startswith("targa"):
                targa.append([q[i] for i in t.vertices])
            else:
                tri.append([base + i for i in t.vertices])
                nomi.append(o.name)
    lati = np.unique(np.sort(np.array(tri)[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0)
    vv = np.array(vert)
    return BVHTree.FromPolygons(vert, tri), nomi, targa, vert, (vv[lati[:, 0]], vv[lati[:, 1]])


def nome_file(s):
    """Come Stemmi.Nome: "Alfa Remo" -> "alfa_remo"."""
    return "_".join(re.findall("[a-z0-9]+", s.lower()))


def antenati(o):
    while o.parent:
        o = o.parent
        yield o


def targa_vecchia(targa, verso):
    """Centro e inclinazione della targa del modello da quel lato (verso +1 davanti, -1 dietro)."""
    area, c, n = 0.0, Vector(), Vector()
    pp = []
    for a, b, d in targa:
        if (a.y + b.y + d.y) * verso <= 0:
            continue
        k = (b - a).cross(d - a)
        if k.length < 1e-9:
            continue
        if k.y * verso < 0:                          # i due lati della lastra: conta solo l'inclinazione
            k = -k
        if abs(k.normalized().y) < 0.5:
            continue
        s = k.length
        area += s
        c += (a + b + d) / 3 * s
        n += k
        pp += [a, b, d]
    if area < 1e-4:
        return None
    n.x = 0
    n.normalize()
    c = c / area
    fuori = max((p - c).dot(n) for p in pp)
    return c + n * fuori, n


def spigoli(lati, p, dx, dy, n, larg, alt):
    """Quanto sporgono lungo n gli spigoli che passano sotto il rettangolo: quelli sottili i raggi non li prendono."""
    assi = np.array((dx, dy, n)).T
    a, b = (lati[0] - np.array(p)) @ assi, (lati[1] - np.array(p)) @ assi
    d = b - a
    t0, t1 = np.zeros(len(a)), np.ones(len(a))
    for k, mezzo in ((0, larg / 2), (1, alt / 2)):               # taglia ogni segmento sui bordi del rettangolo
        with np.errstate(divide="ignore", invalid="ignore"):
            u, v = (-mezzo - a[:, k]) / d[:, k], (mezzo - a[:, k]) / d[:, k]
        fermo = np.abs(d[:, k]) < 1e-9
        fuori = fermo & (np.abs(a[:, k]) > mezzo)
        t0 = np.where(fermo, t0, np.maximum(t0, np.minimum(u, v)))
        t1 = np.where(fuori, -1, np.where(fermo, t1, np.minimum(t1, np.maximum(u, v))))
    ok = t0 <= t1
    alti = np.maximum(a[ok, 2] + d[ok, 2] * t0[ok], a[ok, 2] + d[ok, 2] * t1[ok])
    alti = alti[alti < 0.30]                                     # più in fuori partono i raggi: è un altro pezzo
    return alti.max() if len(alti) else -1.0


def valuta(bvh, nomi, lati, p, n, larg, alt):
    """Appoggia un rettangolo larg x alt in p: di quanto va spostato lungo n, quanto resta staccato, su che pezzo sta."""
    dx, dy = Vector((1, 0, 0)), n.cross(Vector((1, 0, 0)))
    if dy.z < 0:
        dy = -dy
    prof, chi, fari, vuoti = [], collections.Counter(), 0, 0
    nx, ny = round(larg / 0.02), round(alt / 0.01)   # fitti: un listello o lo spigolo di una nicchia non devono sfuggire
    for i in range(nx + 1):
        for j in range(ny + 1):
            q = p + dx * larg * (i / nx - 0.5) + dy * alt * (j / ny - 0.5)
            col, _nor, k, dist = bvh.ray_cast(q + n * 0.30, -n, 0.55)
            if col is None:
                vuoti += 1
                continue
            prof.append(0.30 - dist)
            chi[nomi[k]] += not nomi[k].startswith("Mod_")          # i pezzi "Mod_" si cambiano dal carrozziere
            fari += nomi[k].startswith(FARI)
    tutti = (nx + 1) * (ny + 1)
    if len(prof) < tutti * 0.2:
        return None
    vuoti, fari = round(vuoti * 91 / tutti), math.ceil(fari * 91 / tutti)
    for x in (-larg / 2 - 0.02, larg / 2 + 0.02):    # due centimetri d'aria fra la targa e i fanali
        for y in (-0.4, 0.0, 0.4):
            col, _nor, k, _d = bvh.ray_cast(p + dx * x + dy * alt * y + n * 0.30, -n, 0.40)
            fari += 3 * (col is not None and nomi[k].startswith(FARI))
    sporge = max(max(prof), float(spigoli(lati, p, dx, dy, n, larg, alt)))
    vicini = sorted(prof)[len(prof) // 2]
    # da dietro (o davanti) si guarda un po' dall'alto: un paraurti sopra la targa la nasconde
    vista = Vector((0, n.y, 0)).normalized() * math.cos(math.radians(18)) + Vector((0, 0, math.sin(math.radians(18))))
    coperti = 0
    for i in range(5):
        for j in range(5):
            q = p + dx * larg * (i / 4 - 0.5) * 0.95 + dy * alt * (j / 4 - 0.5) * 0.95 + n * (sporge + STACCO + 0.002)
            coperti += bvh.ray_cast(q, vista, 0.6)[0] is not None
    return sporge, sporge - vicini, vuoti, fari, chi.most_common(1)[0][0], coperti


def cerca(forme, verso, formati, moto, dipinta=None, di_lato=False):
    bvh, nomi, targa, vert, lati = forme
    vecchia = targa_vecchia(targa, verso)
    if dipinta:
        l, f, u, g = dipinta
        n = Vector((0, verso * math.cos(math.radians(g)), math.sin(math.radians(g))))
        vecchia = bvh.ray_cast(Vector((l, f, u)) + n * 0.12, -n)[0], n
    prove = []
    if vecchia:
        c, n = vecchia
        su = n.cross(Vector((1, 0, 0)))
        su = -su if su.z < 0 else su
        for k in range(-7, 8) if not dipinta else (0,):
            for h in ([0.0] if di_lato or abs(c.x) < 0.05 else [0.0, 0.25, 0.5, 1.0]):       # targa di lato: può venire verso il centro
                prove.append((c + su * 0.01 * k - Vector((c.x * h, 0, 0)), n, abs(k) * 0.002 + h * 0.012))
    elif moto and verso > 0:
        return None                                                              # le moto la targa davanti non ce l'hanno
    else:
        basso = min(p.z for p in vert)
        for k in range(18, 90, 2):
            z = basso + k / 100
            col, nor, i, _ = bvh.ray_cast(Vector((0, verso * 9, z)), Vector((0, -verso, 0)))
            if col is None or nomi[i].startswith(("Vetro",)):
                continue
            prove.append((col, Vector((0, verso, 0)), abs(k - (42 if verso > 0 else 60)) * 0.0006))
    migliore = None
    for nome, larg, alt, preferenza in formati:
        for p, n, costo in prove:
            r = valuta(bvh, nomi, lati, p, n, larg, alt)
            if r is None:
                continue
            sporge, stacco, vuoti, fari, pezzo, coperti = r
            avanti = max(0.0, sporge) if vecchia else sporge
            tot = costo + preferenza + stacco + avanti * 0.7 * bool(vecchia) + vuoti * 0.0012 + fari * 0.02 + coperti * 0.005
            if migliore is None or tot < migliore[0]:
                migliore = (tot, nome, p + n * (sporge + STACCO), n, pezzo, stacco, vuoti, fari, coperti)
    if migliore is None:
        return None
    _, nome, p, n, pezzo, stacco, vuoti, fari, coperti = migliore
    return {"f": round(p.y, 4), "u": round(p.z, 4), "l": round(p.x, 4), "pitch": round(math.degrees(math.asin(n.z)), 1),
            "fondo": round(min(0.05, round((stacco + STACCO) * 200) / 200), 3), "su": pezzo, "formato": nome}, (stacco, vuoti, fari, coperti)


def misura(v, tipi, dati_formati):
    forme = apri(v["model"])
    if forme is None:
        return None, "senza ruote"
    tipo = tipi[tipo_di(v)]
    moto = v.get("tipo") == "moto"
    r, nota = {}, []
    for lato, verso in (("ant", 1), ("post", -1)):
        nomi = tipo.get(lato) or []
        formati = [(f, dati_formati[f]["larg"], dati_formati[f]["alt"], 0.012 * i) for i, f in enumerate(nomi)]
        if not formati or (v.get("tipo") == "ape" and lato == "ant"):
            continue
        x = cerca(forme, verso, formati, moto, DIPINTE.get((v["model"], lato)), (v["model"], lato) in DI_LATO)
        if x:
            r[lato] = x[0]
            nota.append("%s %s su %s, stacco %.1f cm, vuoti %d, fari %d, coperti %d" % (lato, x[0]["formato"], x[0]["su"], x[1][0] * 100, *x[1][1:]))
    r["model"] = v["model"]
    return r, "; ".join(nota)


def lastra(f, fondo):
    """La stessa forma che fa Core/Targhe.cs ("Lastra"): davanti in z = 0 verso -z, angoli tondi, bordo spesso."""
    w, h, r, s = f["larg"] / 2, f["alt"] / 2, f["raggio"], max(f["spessore"], fondo)
    giro = [(sx * (w - r) + r * math.cos(a), sy * (h - r) + r * math.sin(a))
            for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
            for a in [math.pi / 2 * (q + k / 3) for k in range(4)]]
    return giro, s


def anteprima(png, numeri):
    d, posti = carica(MISURE), {x["model"]: x for x in carica(OUT)["veicoli"]}
    veicoli = [v for v in carica(os.path.join(RISORSE, "veicoli.json"))["veicoli"] if v["model"] in posti]
    veicoli = [v for v in veicoli if not numeri or str(v["model"]) in numeri]
    stemmi = {x["model"]: x for x in carica(ps.OUT)["veicoli"]}
    L, A = (480, 270) if len(veicoli) > 4 else (960, 540)
    strisce = []
    for v in veicoli:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(ps.VEICOLI, f"{v['model']}.fbx"))
        sc, tutti = bpy.context.scene, {o.name: o for o in bpy.data.objects}
        w = [tutti[f"Ruota{i}"].matrix_world.translation.copy() for i in range(4)]
        c = sum(w, Vector()) / 4
        fwd = (w[0] + w[1] - w[2] - w[3]) / 2
        fwd.z = 0
        fwd.normalize()
        lat = -Vector((0, 0, 1)).cross(fwd)
        for o in [o for o in tutti.values() if o.type == "MESH"]:          # via le targhe del modello, come in gioco
            via = [i for i, m in enumerate(o.data.materials) if m and m.name.startswith("targa")]
            if via:
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in via], context="FACES")
                bm.to_mesh(o.data)
                bm.free()
        for m in bpy.data.materials:                 # colori come in gioco, e una vernice per vedere i bordi
            m.diffuse_color = (0.55, 0.16, 0.13, 1) if m.name.startswith("vernice") else m.diffuse_color
            for x in (m.node_tree.nodes if m.use_nodes else []):
                if x.type == "BSDF_PRINCIPLED" and not x.inputs["Base Color"].is_linked:
                    k = x.inputs["Base Color"].default_value
                    x.inputs["Base Color"].default_value = (0.32, 0.05, 0.04, 1) if m.name.startswith("vernice") else (*(y ** 2.2 for y in k[:3]), 1)
        mt = bpy.data.materials.new("targhe")
        mt.use_nodes = True
        t = mt.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(FOGLIO)
        mt.node_tree.links.new(t.outputs[0], mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
        sole.data.energy = 2.5
        sc.collection.objects.link(sole)
        sc.world = bpy.data.worlds.new("cielo")
        sc.world.use_nodes = True
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.7, 0.75, 0.8, 1)
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.data.angle = math.radians(40)
        sc.collection.objects.link(cam)
        sc.camera = cam
        if len(veicoli) > 4:                         # tanti: motore veloce, senza ombre vere
            sc.render.engine = "BLENDER_WORKBENCH"
            sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "TEXTURE"
            sc.display.shading.show_cavity = True
        else:
            sc.render.engine = "BLENDER_EEVEE_NEXT"
            sc.eevee.taa_render_samples = 12
        sc.render.resolution_x, sc.render.resolution_y = L, A
        sc.view_settings.view_transform = "Standard"
        st = stemmi.get(v["model"], {})
        for lato, verso, im_p in (("ant", 1, os.path.join(RISORSE, "Marche", nome_file(v["marca"]) + ".png")),):
            q = st.get(lato)
            if q and os.path.exists(im_p):
                im = bpy.data.images.load(im_p)
                k = im.size[0] / im.size[1]
                larg_q = 0.14 * math.sqrt(k)
                a = math.radians(q["pitch"])
                n = fwd * verso * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
                pos = c + fwd * q["f"] + Vector((0, 0, q["u"])) + lat * q["l"] + n * 0.004
                su = (Vector((0, 0, 1)) - n * n.z).normalized()
                dx, dy = su.cross(n) * larg_q / 2, su * larg_q / k / 2
                me = bpy.data.meshes.new("s")
                me.from_pydata([pos - dx - dy, pos + dx - dy, pos + dx + dy, pos - dx + dy], [], [[0, 1, 2, 3]])
                for l, x in zip(me.uv_layers.new(name="uv").data, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    l.uv = x
                ms = bpy.data.materials.new("s")
                ms.use_nodes = True
                t = ms.node_tree.nodes.new("ShaderNodeTexImage")
                t.image = im
                b = ms.node_tree.nodes["Principled BSDF"]
                ms.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
                ms.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
                me.materials.append(ms)
                sc.collection.objects.link(bpy.data.objects.new("s", me))
        coppia = []
        for lato, verso in (("ant", 1), ("post", -1)):
            p = posti[v["model"]].get(lato)
            if not p:
                coppia.append(np.full((A, L, 4), 0.25, np.float32))
                continue
            f = next(x for x in d["formati"] if x["id"] == p["formato"])
            celle = [x for x in d["targhe"] if x["tipo"] == tipo_di(v) and x["formato"] == p["formato"]]
            cella = celle[v["model"] % len(celle)]
            a = math.radians(p["pitch"])
            n = fwd * verso * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
            pos = c + fwd * p["f"] + Vector((0, 0, p["u"])) + lat * p["l"]
            su = (Vector((0, 0, 1)) - n * n.z).normalized()
            destra = su.cross(n)                     # la destra di chi guarda la targa
            giro, s = lastra(f, p["fondo"])
            vv = [pos + destra * x + su * y for x, y in giro] + [pos + destra * x + su * y - n * s for x, y in giro]
            k = len(giro)
            facce = [list(range(k))] + [[i, i + k, (i + 1) % k + k, (i + 1) % k] for i in range(k)]
            me = bpy.data.meshes.new("t")
            me.from_pydata(vv, [], facce)
            uv = me.uv_layers.new(name="uv").data
            for poli in me.polygons:
                for l in poli.loop_indices:
                    x, y = giro[me.loops[l].vertex_index % k]
                    uv[l].uv = (cella["u"] + cella["w"] * (x / f["larg"] + 0.5), cella["v"] + cella["h"] * (y / f["alt"] + 0.5))
            me.materials.append(mt)
            sc.collection.objects.link(bpy.data.objects.new("t", me))
            occhio = pos + fwd * verso * 1.75 + lat * 0.55 + Vector((0, 0, 0.45))
            cam.location = occhio
            cam.rotation_euler = (pos - occhio).to_track_quat("-Z", "Y").to_euler()
            sole.rotation_euler = (-(fwd * verso * 1.0 + lat * 0.7 + Vector((0, 0, 1.1)))).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = png + f".{v['model']}{lato}.png"
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(sc.render.filepath)
            buf = np.empty(L * A * 4, np.float32)
            im.pixels.foreach_get(buf)
            coppia.append(buf.reshape(A, L, 4))
            os.remove(sc.render.filepath)
        strisce.append(np.concatenate(coppia, 1))
        print("[targhe] fotografato", v["model"], flush=True)
    colonne = 2 if len(strisce) > 4 else 1
    while len(strisce) % colonne:
        strisce.append(np.full_like(strisce[0], 0.25))
    righe = [np.concatenate(strisce[i:i + colonne], 1) for i in range(0, len(strisce), colonne)]
    tutto = np.concatenate(righe[::-1], 0)
    im = bpy.data.images.new("foglio", tutto.shape[1], tutto.shape[0])
    im.pixels.foreach_set(tutto.ravel())
    im.filepath_raw, im.file_format = png, "PNG"
    im.save()
    print("[targhe]", png, "— ordine:", " ".join(str(v["model"]) for v in veicoli))


def main(numeri):
    d = carica(MISURE)
    tipi, formati = {t["id"]: t for t in d["tipi"]}, {f["id"]: f for f in d["formati"]}
    fatti = {}
    if numeri and os.path.exists(OUT):
        fatti = {x["model"]: x for x in carica(OUT)["veicoli"]}
    for v in carica(os.path.join(RISORSE, "veicoli.json"))["veicoli"]:
        n = v["model"]
        fbx = os.path.join(ps.VEICOLI, f"{n}.fbx")
        if (numeri and str(n) not in numeri) or not os.path.exists(fbx) or v.get("tipo") == "trattore":
            continue
        if os.path.getsize(fbx) < 1000:
            print(f"[targhe] {n}: manca il modello, fai git lfs pull")
            continue
        r, nota = misura(v, tipi, formati)
        print(f"[targhe] {n} {v.get('modello')}: {nota}", flush=True)
        if r:
            fatti[n] = r
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write('{"note": "Generato da Tools/posa_targhe.py: non modificare a mano",\n "veicoli": [\n')
        f.write(",\n".join("  " + json.dumps(fatti[k], ensure_ascii=False) for k in sorted(fatti)))
        f.write("\n]}\n")


if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if arg[:1] == ["anteprima"]:
        anteprima(os.path.abspath(arg[1]), arg[2:])
    else:
        main(arg)
