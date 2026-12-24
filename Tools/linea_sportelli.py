"""Legge sul modello la linea degli sportelli davanti e controlla come vengono. Metodo: skill salento-modelli-3d,
veicoli-stile.md, "Sportelli apribili". Le linee stanno in Modelli/sportelli.json, il taglio in Modelli/sportelli.py.

  blender -b --python Tools/linea_sportelli.py -- vista <cartella> <id>...
      <cartella>/linea_<id>.png: fianco sinistro dell'auto senza sportelli tagliati, 1,5 mm per pixel. Griglia ogni
      10 cm con i valori (y in alto, z a sinistra), solchi in rosso, pieghe in nero, linea attuale in verde.
  blender -b --python Tools/linea_sportelli.py -- segui <id> "-0.74,0.26 -0.74,0.71 -0.70,1.00! ..."
      giro fatto coi punti letti sulla vista (basso davanti, su per il montante, tetto, giù dietro). Ogni punto scatta
      sul solco più vicino (15 mm) e fra due punti la linea segue il solco. Un punto con "!" resta dov'è e il tratto
      che parte da lui è dritto. Scrive la linea in Modelli/sportelli.json e tiene le altre opzioni della voce.
  blender -b --python Tools/linea_sportelli.py -- prova <cartella> <id>...
      dall'FBX del gioco: <cartella>/sportelli_<id>.png con lo sportello chiuso, aperto da davanti e da dietro, e la
      cerniera da vicino. Il retro delle facce non si disegna, come in Unity: un buco qui è un buco nel gioco.
  blender -b --python Tools/linea_sportelli.py -- controlla <id>...
      costruisce l'auto senza e con gli sportelli e guarda da fuori con una griglia di raggi: a sportelli chiusi deve
      sembrare la stessa. Stampa quanti raggi vedono fodera, guarnizione o interni dove prima c'era la carrozzeria.

Solo numpy e Blender: gira anche sul PC dell'utente.
"""
import copy
import heapq
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINEE = os.path.join(ROOT, "Modelli", "sportelli.json")
VEICOLI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
PASSO = 0.003
CIFRE = dict(zip("0123456789.-", (31599, 11415, 29671, 29647, 23497, 31183, 31215, 29330, 31727, 31695, 2, 448)))  # 3 x 5


def costruisci(mid, tagliata):
    """L'auto dal convertitore, con o senza gli sportelli. Senza livrea: la pellicola copre i solchi."""
    sys.path.insert(0, os.path.join(ROOT, "Modelli"))
    import veicoli_esterni as ve
    voce = copy.deepcopy(next(v for v in ve.CFG["modelli"] if v["id"] == mid))
    voce.pop("livrea", None)
    linea = ve.LINEE.get(mid)
    if not tagliata:
        ve.LINEE.pop(mid, None)
    finali = ve.costruisci(voce)
    if linea:
        ve.LINEE[mid] = linea
    bpy.context.view_layer.update()
    return finali


def bersaglio(objs):
    """Tutte le mesh in un albero solo: (albero, per ogni faccia (pezzo, materiale))."""
    vs, fs, chi = [], [], []
    for o in objs:
        if o.type != "MESH":
            continue
        n0 = len(vs)
        vs += [o.matrix_world @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            fs.append([n0 + i for i in p.vertices])
            m = o.data.materials[p.material_index] if o.data.materials else None
            chi.append((o.name, m.name.split(".")[0] if m else ""))
    return BVHTree.FromPolygons(vs, fs), chi, vs


# ---------------------------------------------------------------- mappa del fianco e solchi

def mappa(mid):
    objs = [o for o in costruisci(mid, False) if o.type == "MESH" and not o.name.startswith("Interni")]
    albero, chi, vs = bersaglio(objs)
    vetri = [(o.matrix_world @ v.co) for o in objs if o.name in ("Vetro_Lato0", "Vetro_Lato1") for v in o.data.vertices]
    vetri = [v.y for v in vetri if v.x > 0] or [-0.6, 0.4]
    ys = np.arange(min(vetri) - 0.55, max(vetri) + 0.6, PASSO)
    zs = np.arange(0.15, max(v.z for v in vs) + 0.02, PASSO)
    X = np.zeros((len(zs), len(ys)), np.float32)
    N = np.zeros((len(zs), len(ys), 3), np.float32)
    T = np.zeros((len(zs), len(ys)), np.int8)               # 0 vuoto, 1 carrozzeria, 2 vetro, 3 altro
    d = Vector((-1, 0, 0))
    for a, z in enumerate(zs.tolist()):
        for b, y in enumerate(ys.tolist()):
            p, n, j, _ = albero.ray_cast(Vector((4, y, z)), d)
            if p is not None:
                X[a, b], N[a, b] = p.x, n[:]
                T[a, b] = 2 if chi[j][0].startswith("Vetro") else 1 if chi[j][0] == "Scocca" else 3
    return ys, zs, X, N, T, solchi(X, N)


def solchi(X, N):
    """0 liscio, 1 piega (la normale cambia di oltre 14 gradi), 2 solco (rientra di oltre 1,2 mm), contro la mediana."""
    def mediana(A):
        w = np.lib.stride_tricks.sliding_window_view(np.pad(A, 7, mode="edge"), (15, 15))
        return np.median(w.reshape(*A.shape, -1)[..., ::5], axis=-1)
    dentro = mediana(X) - X
    M = np.stack([mediana(N[..., k]) for k in range(3)], -1)
    M /= np.linalg.norm(M, axis=-1, keepdims=True) + 1e-9
    ang = np.degrees(np.arccos(np.clip((M * N).sum(-1), -1, 1)))
    s = np.zeros(X.shape, np.int8)
    s[(ang > 14) & (np.abs(dentro) < 0.03)] = 1
    s[dentro > 0.0012] = 2
    s[dentro < -0.004] = 0
    return s


def scrivi_png(img, percorso):
    """img: alto x largo x 3, da 0 a 1, riga 0 in alto."""
    h, w = img.shape[:2]
    im = bpy.data.images.new("linea", w, h)
    im.pixels.foreach_set(np.dstack([img, np.ones((h, w))])[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = percorso, "PNG"
    im.save()
    bpy.data.images.remove(im)


def leggi_png(percorso):
    im = bpy.data.images.load(percorso)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3].copy()
    bpy.data.images.remove(im)
    return a


def scritta(img, testo, r, c, colore=(0, 0, 0.7), k=3):
    for t in testo:
        for i in range(15):
            if CIFRE[t] >> (14 - i) & 1:
                img[r + i // 3 * k:r + (i // 3 + 1) * k, c + i % 3 * k:c + (i % 3 + 1) * k] = colore
        c += 4 * k


def segmento(img, p, q, colore, largo=1):
    n = int(max(abs(p[0] - q[0]), abs(p[1] - q[1]))) + 1
    r = np.linspace(p[0], q[0], n).round().astype(int)
    c = np.linspace(p[1], q[1], n).round().astype(int)
    for i in range(-(largo // 2), largo - largo // 2):
        for j in range(-(largo // 2), largo - largo // 2):
            ok = (r + i >= 0) & (r + i < img.shape[0]) & (c + j >= 0) & (c + j < img.shape[1])
            img[r[ok] + i, c[ok] + j] = colore


def vista(cartella, mid, linea=None):
    ys, zs, X, N, T, s = mappa(mid)
    luce = np.array([0.75, -0.35, 0.55]) / np.linalg.norm([0.75, -0.35, 0.55])
    img = np.repeat((np.clip((N * luce).sum(-1), 0, 1) * 0.47 + 0.43)[..., None], 3, -1)
    img[T == 2] *= (0.6, 0.85, 1.1)
    img[T == 3] *= (1.05, 0.92, 0.6)
    img[s == 1] *= 0.35
    img[s == 2] = (0.84, 0, 0)
    img[T == 0] = 1
    img = np.clip(img, 0, 1)[::-1].repeat(2, 0).repeat(2, 1)
    px = lambda y, z: (img.shape[0] - 1 - (z - zs[0]) / PASSO * 2, (y - ys[0]) / PASSO * 2)
    for asse, vals in ((0, ys), (1, zs)):
        for k in range(math.ceil(vals[0] * 10), int(vals[-1] * 10) + 1):
            c = (0, 0.35, 1) if k % 5 == 0 else (0.6, 0.73, 1)
            if asse == 0:
                x = px(k / 10, 0)[1]
                segmento(img, (0, x), (img.shape[0] - 1, x), c)
                scritta(img, f"{k / 10:.1f}", 4, min(int(x) + 3, img.shape[1] - 50))
            else:
                r = px(0, k / 10)[0]
                segmento(img, (r, 0), (r, img.shape[1] - 1), c)
                scritta(img, f"{k / 10:.1f}", min(int(r) + 3, img.shape[0] - 16), 4)
    linea = linea or json.load(open(LINEE, encoding="utf-8"))["veicoli"].get(mid, {}).get("linea")
    if linea:
        P = [px(*p) for p in linea]
        for i, p in enumerate(P):
            segmento(img, P[i - 1], p, (0, 0.6, 0), 2)
            segmento(img, p, p, (0, 0.4, 0), 6)
    os.makedirs(cartella, exist_ok=True)
    scrivi_png(img, os.path.join(cartella, f"linea_{mid}.png"))
    print(f"[linea] {mid}: {os.path.join(cartella, f'linea_{mid}.png')}")


# ---------------------------------------------------------------- dai punti letti alla linea

def snellisci(P, e):
    """Meno punti, senza scostarsi più di `e` pixel (Ramer-Douglas-Peucker)."""
    if len(P) < 3:
        return P
    A = np.array(P, float)
    d = A[-1] - A[0]
    n = np.hypot(*d)
    q = A - A[0]
    h = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / n if n > 1e-9 else np.hypot(q[:, 0], q[:, 1])
    i = int(h.argmax())
    return [P[0], P[-1]] if h[i] < e else snellisci(P[:i + 1], e)[:-1] + snellisci(P[i:], e)


def cammino(costo, p, q, m=14):
    """Strada più corta da p a q (riga, colonna): sul solco costa un quarto, lontano dalla retta p-q un po' di più."""
    r0, c0 = max(0, min(p[0], q[0]) - m), max(0, min(p[1], q[1]) - m)
    C = costo[r0:max(p[0], q[0]) + m + 1, c0:max(p[1], q[1]) + m + 1]
    a, b = (p[0] - r0, p[1] - c0), (q[0] - r0, q[1] - c0)
    d = np.subtract(b, a) / max(1e-9, np.hypot(*np.subtract(b, a)))
    D, prima, coda = np.full(C.shape, 1e9), {}, [(0.0, a)]
    D[a] = 0
    while coda:
        v, x = heapq.heappop(coda)
        if x == b:
            break
        if v > D[x]:
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                y = (x[0] + i, x[1] + j)
                if (i or j) and 0 <= y[0] < C.shape[0] and 0 <= y[1] < C.shape[1]:
                    w = v + math.hypot(i, j) * (C[y] + 0.012 * abs((y[0] - a[0]) * d[1] - (y[1] - a[1]) * d[0]))
                    if w < D[y] - 1e-9:
                        D[y], prima[y] = w, x
                        heapq.heappush(coda, (w, y))
    out = [b]
    while out[-1] != a:
        out.append(prima[out[-1]])
    return [(x[0] + r0, x[1] + c0) for x in out[::-1]]


def segui(mid, testo, scatto=5):
    ys, zs, X, N, T, s = mappa(mid)
    punti, fermi = [], []
    for t in testo.split():
        y, z = (float(v) for v in t.rstrip("!").split(","))
        a = min(max(int(round((z - zs[0]) / PASSO)), 0), len(zs) - 1)
        b = min(max(int(round((y - ys[0]) / PASSO)), 0), len(ys) - 1)
        if not t.endswith("!"):
            r, c = np.nonzero(s[max(a - scatto, 0):a + scatto + 1, max(b - scatto, 0):b + scatto + 1])
            if len(r):
                r, c = r + max(a - scatto, 0), c + max(b - scatto, 0)
                k = int(np.hypot(r - a, c - b).argmin())
                a, b = int(r[k]), int(c[k])
        punti.append((a, b))
        fermi.append(t.endswith("!"))
    costo = np.where(s > 0, 0.22, 1.0)
    giro = []
    for k, p in enumerate(punti):
        q = punti[(k + 1) % len(punti)]
        giro += [p] if fermi[k] else snellisci(cammino(costo, p, q), 1.6)[:-1]
    linea = []
    for a, b in giro:
        p = [round(float(ys[b]), 3), round(float(zs[a]), 3)]
        if not linea or math.dist(p, linea[-1]) > 0.012:
            linea.append(p)
    with open(LINEE, encoding="utf-8") as f:
        dati = json.load(f)
    dati["veicoli"].setdefault(mid, {})["linea"] = linea
    with open(LINEE, "w", encoding="utf-8") as f:
        f.write('{\n  "note": ' + json.dumps(dati["note"], ensure_ascii=False) + ',\n  "veicoli": {\n')
        f.write(",\n".join(f'    "{i}": ' + json.dumps(dati["veicoli"][i], ensure_ascii=False) for i in sorted(dati["veicoli"])))
        f.write("\n  }\n}\n")
    sul_solco = sum(bool(s[p]) for p in giro) / len(giro)
    print(f"[linea] {mid}: {len(linea)} punti, {sul_solco:.0%} su un solco o una piega")


# ---------------------------------------------------------------- controlli sull'auto finita

def prova(cartella, mid, gradi=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(VEICOLI, mid + ".fbx"))
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    for m in bpy.data.materials:
        for n in m.node_tree.nodes if m.use_nodes else []:
            if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
                m.diffuse_color = (*[x ** 0.45 for x in n.inputs["Base Color"].default_value[:3]], 1)
            if n.type == "TEX_IMAGE":
                m.node_tree.nodes.active = n
        if m.name.startswith("vernice"):
            m.diffuse_color = (0.72, 0.12, 0.10, 1)
        if m.name.startswith("vetro"):
            m.diffuse_color = (0.35, 0.5, 0.62, 1)
    porte = [o for o in bpy.data.objects if re.fullmatch(r"Porta[01]", o.name)]
    if not porte:
        print(f"[linea] {mid}: nessuno sportello")
        return
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_backface_culling, sh.show_cavity = "STUDIO", "TEXTURE", True, True
    sc.world = bpy.data.worlds.new("cielo")
    sc.world.color, sh.background_type = (0.35, 0.95, 0.35), "WORLD"
    sc.render.resolution_x, sc.render.resolution_y = 1000, 650
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera, cam.data.clip_start = cam, 0.02
    p0 = next(o for o in porte if o.name == "Porta0")
    b = [p0.matrix_world @ Vector(c) for c in p0.bound_box]
    y0, y1 = min(v.y for v in b), max(v.y for v in b)
    z0, z1 = min(v.z for v in b), max(v.z for v in b)
    q = Vector((max(v.x for v in b) * 0.7, (y0 + y1) / 2, (z0 + z1) / 2))
    k = max(y1 - y0, z1 - z0)
    giu, su = Vector((0, 0, z0 - q.z)), Vector((0, 0, k * 0.9))
    viste = [(q + Vector((2.6, -1.1, 0)) * k + su, q, 40), (q + Vector((2.0, -2.0, 0)) * k + su, q + Vector((0.2, 0, 0)) * k, 34),
             (q + Vector((1.9, 1.9, 0)) * k + su, q + Vector((0.2, -0.2, 0)) * k, 34),
             (p0.matrix_world.translation + Vector((1.1, -1.0, 0.5)) * k, p0.matrix_world.translation + giu * 0.1, 45)]
    fogli = []
    for i, (da, verso, lente) in enumerate(viste):
        if i == 1:
            for o in porte:
                m = o.matrix_world.copy()
                if any(c.name.startswith("Verso_Su") for c in o.children):       # si alza: la coda dello sportello va in su
                    giro = Matrix.Rotation(math.radians(gradi), 4, "X")
                else:
                    dietro = any(c.name.startswith("Verso_Dietro") for c in o.children)      # controvento: gira al contrario
                    giro = Matrix.Rotation(math.radians(-gradi if (o.name == "Porta0") != dietro else gradi), 4, "Z")
                perno = Matrix.Translation(m.translation)
                o.matrix_world = perno @ giro @ perno.inverted() @ m
        cam.location, cam.data.lens = da, lente
        cam.rotation_euler = (verso - da).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(bpy.app.tempdir, f"v{i}.png")
        bpy.ops.render.render(write_still=True)
        fogli.append(leggi_png(sc.render.filepath))
    os.makedirs(cartella, exist_ok=True)
    out = os.path.join(cartella, f"sportelli_{mid}.png")
    scrivi_png(np.vstack([np.hstack(fogli[:2]), np.hstack(fogli[2:])]), out)
    print(f"[linea] {mid}: {out}")


def controlla(mid):
    nuovi = {"fodera", "interni_porta", "plastica_porta", "cromo_porta"}
    prima, dopo = (bersaglio(costruisci(mid, t))[:2] for t in (False, True))

    def primo(t, o, d):
        for _ in range(12):
            p, n, j, _d = t[0].ray_cast(o, d)
            if p is None:
                return None
            if n.dot(d) < 0:                               # di fronte: le facce girate Unity non le disegna
                return t[1][j]
            o = p + d * 1e-4

    conta, raggi = {}, 0
    for d, punti in ((Vector((-s, 0, 0)), [Vector((4 * s, y, z)) for y in np.arange(-2.8, 2.8, 0.02) for z in np.arange(0.1, 2.3, 0.02)])
                     for s in (1, -1)):
        for o in punti:
            a, b = primo(prima, o, d), primo(dopo, o, d)
            raggi += 1
            if a and a[1] not in nuovi and (b is None or b[1] in nuovi):
                k = (a[1], b[1] if b else "vuoto")
                conta[k] = conta.get(k, 0) + 1
    peggio = ", ".join(f"{a} -> {b} {n}" for (a, b), n in sorted(conta.items(), key=lambda x: -x[1])[:5])
    vern = sum(n for (a, _), n in conta.items() if a.startswith(("vernice", "bianco", "livrea")))
    print(f"[linea] {mid}: {vern} raggi su {raggi} vedono altro al posto della carrozzeria ({peggio or 'nessuno'})")


if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(arg) >= 3 and arg[0] in ("vista", "prova"):
        for x in arg[2:]:
            {"vista": vista, "prova": prova}[arg[0]](os.path.abspath(arg[1]), x)
    elif len(arg) == 3 and arg[0] == "segui":
        segui(arg[1], arg[2])
    elif len(arg) >= 2 and arg[0] == "controlla":
        for x in arg[1:]:
            controlla(x)
    else:
        print(__doc__)
        sys.exit(1)
