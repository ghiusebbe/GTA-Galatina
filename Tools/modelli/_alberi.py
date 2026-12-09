"""
Attrezzi per gli alberi in stile PS2 (usati da props_campagna.py e alberi_citta.py):
  - chiome a "carte": quadrati con una texture di foglie ritagliata (alpha), girati a caso dentro dei ciuffi
    ellissoidali; normali sferiche (luce morbida come una chioma vera) e doppia faccia, impostate all'export;
  - tronchi nodosi con corteccia e UV vere (u attorno al tronco, v lungo);
  - texture da 128 px generate qui: grappoli di foglie, aghi di pino, fronde di palma, corteccia.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from _comune import RADICE, _mesh_da_bmesh, materiale, srgb

CARTELLA_TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props")
N = 128


def rumore(n, celle, rng):
    g = rng.uniform(-1, 1, (celle, celle))
    xs = np.linspace(0, celle, n, endpoint=False)
    i0 = np.floor(xs).astype(int) % celle
    i1 = (i0 + 1) % celle
    f = xs - np.floor(xs)
    f = f * f * (3 - 2 * f)
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
    b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def salva_tex(nome, rgb, alpha=None):
    n = rgb.shape[0]
    img = bpy.data.images.new(nome, n, n, alpha=alpha is not None)
    px = np.ones((n, n, 4), dtype=np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None:
        px[..., 3] = alpha
    img.pixels[:] = px.ravel()
    os.makedirs(CARTELLA_TEX, exist_ok=True)
    img.filepath_raw = os.path.join(CARTELLA_TEX, nome + ".png")
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return "props/" + nome


def tex_chioma(nome, scuro, chiaro, seed, foglia=(9.0, 2.4), n=320, aghi=False):
    """Grappolo di foglie su fondo trasparente: più fitto e più scuro al centro, foglie che puntano verso fuori."""
    rng = np.random.default_rng(seed)
    scuro, chiaro = np.array(scuro) / 255, np.array(chiaro) / 255
    y, x = np.mgrid[0:N, 0:N] + 0.5
    rgb = np.zeros((N, N, 3))
    a = np.zeros((N, N))
    R = N * 0.44
    for _ in range(n):
        r = R * math.sqrt(rng.random())
        t = rng.uniform(0, 2 * math.pi)
        cx, cy = N / 2 + r * math.cos(t), N / 2 + r * math.sin(t)
        gruppo = 9 if aghi else 1                     # gli aghi del pino vanno a ciuffetti
        for _ in range(gruppo):
            ang = t + rng.normal(0, 0.7 if not aghi else 1.6)
            L = foglia[0] * rng.uniform(0.75, 1.25)
            W = foglia[1] * rng.uniform(0.8, 1.2)
            ox, oy = (cx + math.cos(ang) * L * 0.8, cy + math.sin(ang) * L * 0.8) if aghi else (cx, cy)
            dx, dy = x - ox, y - oy
            u = dx * math.cos(ang) + dy * math.sin(ang)
            v = -dx * math.sin(ang) + dy * math.cos(ang)
            m = (u / L) ** 2 + (v / W) ** 2 < 1
            k = rng.random() ** 1.4
            col = scuro * (1 - k) + chiaro * k
            col = col * (0.7 + 0.3 * r / R)            # dentro la chioma c'è più ombra
            luce = 0.9 + 0.2 * np.clip(u[m] / L, -1, 1)  # la foglia schiarisce verso la punta
            rgb[m] = col[None, :] * luce[:, None]
            a[m] = 1
    return salva_tex(nome, rgb, a)


def tex_fronda(nome, scuro, chiaro, seed):
    """Fronda di palma: u attraverso (rachide a 0.5), v lungo; foglioline inclinate, più corte in punta."""
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[0:N, 0:N] / N
    du = np.abs(u - 0.5)
    inviluppo = 0.5 * np.sin(np.pi * np.clip(v * 1.05, 0, 1)) ** 0.5
    fase = (v * 26 - du * 7) % 1
    foglioline = (fase < 0.5) & (du < inviluppo)
    rachide = du < 0.025
    a = (foglioline | rachide).astype(float)
    k = (0.5 + 0.5 * rumore(N, 8, rng)) * (1 - du * 0.8)
    scuro, chiaro = np.array(scuro) / 255, np.array(chiaro) / 255
    rgb = scuro[None, None, :] * (1 - k[..., None]) + chiaro[None, None, :] * k[..., None]
    rgb[rachide] = chiaro * 1.1
    return salva_tex(nome, rgb, a)


def tex_corteccia(nome, colore, seed, squame=False, fessure=0.25):
    """Corteccia: righe verticali scure (fessure) su una base macchiata."""
    rng = np.random.default_rng(seed)
    base = np.array(colore, dtype=np.float32) / 255
    righe = np.tile(rng.uniform(-1, 1, (1, N)), (N, 1))
    v = 0.85 + 0.15 * np.repeat(rumore(N, 32, rng)[:, :8], 16, axis=1) + 0.12 * righe + rng.uniform(-0.07, 0.07, (N, N))
    v -= fessure * (rumore(N, 24, rng) > 0.45)
    if squame:   # cicatrici a rombo delle palme
        y, x = np.mgrid[0:N, 0:N]
        v *= 0.8 + 0.25 * (np.abs(((x + y) % 32) - 16) > 3) * (np.abs(((x - y) % 32) - 16) > 3)
    return salva_tex(nome, base[None, None, :] * v[..., None])


def mat_tex(nome, tex, cutout=False):
    m = materiale(nome, srgb(255, 255, 255))
    m["tex"] = tex
    if cutout:
        m["cutout"] = 1
    return m


def tronco(nome, punti, raggi, mat, rng, lati=8, nodi=0.18, metri_tex=1.2):
    """Tubo nodoso lungo una polilinea: ogni vertice dell'anello spostato a caso (tronco contorto), UV di corteccia."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    anelli, lunghezza = [], [0.0]
    for i in range(1, len(punti)):
        lunghezza.append(lunghezza[-1] + (Vector(punti[i]) - Vector(punti[i - 1])).length)
    gobbe = [rng.uniform(1 - nodi, 1 + nodi) for _ in range(lati)]
    for i, p in enumerate(punti):
        p = Vector(p)
        d = (Vector(punti[min(i + 1, len(punti) - 1)]) - Vector(punti[max(i - 1, 0)])).normalized()
        a = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))).normalized()
        b = d.cross(a).normalized()
        anello = []
        for k in range(lati + 1):                    # +1: cucitura UV
            ang = 2 * math.pi * k / lati
            g = gobbe[k % lati] * rng.uniform(1 - nodi * 0.4, 1 + nodi * 0.4)
            anello.append(bm.verts.new(p + (a * math.cos(ang) + b * math.sin(ang)) * raggi[i] * g))
        anelli.append(anello)
    giro = 2 * math.pi * max(raggi[0], 0.05)
    for i in range(len(anelli) - 1):
        for k in range(lati):
            f = bm.faces.new([anelli[i][k], anelli[i][k + 1], anelli[i + 1][k + 1], anelli[i + 1][k]])
            for loop, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                loop[uvl].uv = (kk / lati * giro / metri_tex, lunghezza[ii] / metri_tex)
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def chioma(nome, ciuffi, mat, rng, lato=1.5, densita=1.0):
    """
    Chioma a carte: per ogni ciuffo (centro, (rx, ry, rz)) tante carte quadrate dentro l'ellissoide, spinte verso
    la superficie e girate più o meno verso fuori. All'export le normali diventano sferiche e le facce doppie.
    """
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    for c, (rx, ry, rz) in ciuffi:
        c = Vector(c)
        n = max(5, int(densita * 2.2 * (rx * ry + ry * rz + rx * rz) / (lato * lato) * 2.2))
        for _ in range(n):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            s = rng.random() ** 0.4
            p = c + Vector((d.x * rx, d.y * ry, d.z * rz)) * s
            nrm = (d + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * 0.7).normalized()
            t1 = nrm.orthogonal().normalized()
            t2 = nrm.cross(t1)
            ang = rng.uniform(0, 2 * math.pi)
            e1 = (t1 * math.cos(ang) + t2 * math.sin(ang)) * lato * rng.uniform(0.4, 0.6)
            e2 = nrm.cross(e1)
            vs = [bm.verts.new(p + e1 * sx + e2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(vs)
            for loop, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                loop[uvl].uv = uv
            for q in (c - Vector((rx, ry, rz)), c + Vector((rx, ry, rz))):
                lo = Vector(map(min, lo, q))
                hi = Vector(map(max, hi, q))
    ob = _mesh_da_bmesh(nome, bm, mat)
    ob["centro_chioma"] = list((lo + hi) / 2)
    ob["raggi_chioma"] = list((hi - lo) / 2)
    ob["doppia"] = 1
    return ob


def mostra(nomi, larghezza):
    """Ricostruisce in scena gli oggetti esportati (JSON), con texture, trasparenza e normali dell'export: l'anteprima
    è quello che vedrà il gioco. larghezza(nome) = spazio in fila."""
    import json
    from _comune import CARTELLA_PROPS, nuova_scena
    nuova_scena()
    x = 0
    for nome in nomi:
        d = json.load(open(os.path.join(CARTELLA_PROPS, nome + ".json")))
        x += larghezza(nome) / 2
        for p in d["parts"]:
            m = d["materials"][p["m"]]
            col = tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in m["color"])
            mat = materiale(m["name"] + "_ant", col)
            if m.get("tex"):
                img = bpy.data.images.load(os.path.join(CARTELLA_TEX, m["tex"].split("/")[-1] + ".png"), check_existing=True)
                nt = mat.node_tree
                tn = nt.nodes.new("ShaderNodeTexImage")
                tn.image = img
                tn.interpolation = "Closest" if m.get("cutout") else "Linear"
                bsdf = nt.nodes["Principled BSDF"]
                nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
                if m.get("cutout"):
                    nt.links.new(tn.outputs["Alpha"], bsdf.inputs["Alpha"])
            bm = bmesh.new()
            uvl = bm.loops.layers.uv.new()
            vs = [bm.verts.new((p["v"][i] + x, p["v"][i + 2], p["v"][i + 1])) for i in range(0, len(p["v"]), 3)]
            uv = p.get("uv") or []
            facce = []
            for i in range(0, len(p["t"]), 3):
                idx = (p["t"][i], p["t"][i + 2], p["t"][i + 1])
                try:
                    f = bm.faces.new([vs[j] for j in idx])
                except ValueError:
                    continue     # retro delle carte: Blender disegna già le due facce
                f.smooth = True
                facce.append(idx)
                if uv:
                    for loop, j in zip(f.loops, idx):
                        loop[uvl].uv = (uv[2 * j], uv[2 * j + 1])
            o = _mesh_da_bmesh(nome, bm, mat)
            n = p["n"]
            o.data.normals_split_custom_set_from_vertices([(n[i], n[i + 2], n[i + 1]) for i in range(0, len(n), 3)])
        x += larghezza(nome) / 2
