"""
Logge del piano nobile dei palazzi storici: larghe due campate (7.6 m) e profonde 2 m, alte un piano nobile (4.3 m).
Il gioco (OsmTownBuilder) toglie dal muro le due campate centrali della facciata e ci mette la loggia, scalata
sulla larghezza e l'altezza vere. Origine: al centro in basso, sul filo del muro; +y (Blender) = fuori.

Ogni variante in due pezzi:
  loggia_<n>_vano  arcata, pavimento, pareti e soffitto: si disegna sempre (se no resta il buco nel muro)
  loggia_<n>       cornici in pietra, porte, persiane, balaustra o ringhiera, travi, arredi: solo da vicino

Varianti: 1 tre archi su pilastri con balaustra a colonnine, 2 quattro archi su colonne con ringhiera a riccioli,
3 architrave dritta su pilastri con tre aperture e ringhiera panciuta.

Texture: l'intonaco (arcata, pareti, soffitto) nel gioco diventa quello della casa (stessa texture e tinta della
facciata); pavimento a cementine, portefinestre e persiane disegnate qui (Textures/props/loggia_*.png);
cornici, capitelli e balaustre in pietra leccese.

    blender -b --python Tools/modelli/logge.py
Anteprima in Docs/Salento/modelli/logge.png e logge_dentro.png.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (RADICE, _mesh_da_bmesh, arco_a_tutto_sesto, box, cilindro, esporta_prop,  # noqa: E402
                     materiale, nuova_scena, render_anteprima, sottrai, srgb, uv_cubo)

LW, LD, P1 = 7.6, 2.0, 4.3      # larghezza, profondità, altezza del piano nobile
T = 0.5                         # spessore dell'arcata
TEX = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures")


# ------------------------------------------------------------------ texture disegnate

def salva(arr, nome):
    """arr float (H, W, 3), riga 0 in basso."""
    h, w, _ = arr.shape
    im = bpy.data.images.new(nome, w, h, alpha=False)
    im.pixels[:] = np.concatenate([np.clip(arr, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    im.file_format = "PNG"
    im.filepath_raw = os.path.join(TEX, "props", nome + ".png")
    im.save()
    bpy.data.images.remove(im)


def rect(a, x0, y0, x1, y1, c):
    a[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)] = c


def cementine():
    """Pavimento a cementine (20 cm): rosone a quattro petali, bordo e angoli, come nelle case dell'800 salentine."""
    rng = np.random.default_rng(3)
    t = 64
    yy, xx = np.mgrid[0:t, 0:t] / (t - 1) - 0.5
    r = np.hypot(xx, yy)
    ang = np.arctan2(yy, xx)
    petali = r < 0.30 * (0.55 + 0.45 * np.abs(np.cos(2 * ang)))
    crema, rosso, verde, nero = (0.86, 0.80, 0.68), (0.62, 0.20, 0.14), (0.24, 0.38, 0.30), (0.16, 0.15, 0.14)
    tile = np.ones((t, t, 3)) * crema
    tile[(np.abs(xx) > 0.43) | (np.abs(yy) > 0.43)] = verde
    tile[np.hypot(np.abs(xx) - 0.5, np.abs(yy) - 0.5) < 0.2] = rosso
    tile[petali] = rosso
    tile[r < 0.07] = nero
    out = np.zeros((256, 256, 3))
    for i in range(4):
        for j in range(4):
            out[i * t:(i + 1) * t, j * t:(j + 1) * t] = tile * (0.93 + 0.1 * rng.random())
    out[::t] *= 0.6
    out[:, ::t] *= 0.6
    out *= 0.92 + 0.08 * rng.random((256, 256, 1))
    salva(out, "loggia_cementine")


def porta():
    """Portafinestra a due ante: telaio, tre vetri a riquadri per anta, specchiatura in basso, sopraluce."""
    h, w = 256, 128
    legno, scuro, vetro = np.array((0.36, 0.22, 0.13)), np.array((0.22, 0.13, 0.08)), np.array((0.13, 0.17, 0.22))
    a = np.ones((h, w, 3)) * legno
    rect(a, 0, 0, w, 4, scuro)
    rect(a, 0, h - 4, w, h, scuro)
    rect(a, 62, 0, 66, 212, scuro)                     # battuta fra le ante
    rect(a, 0, 210, w, 214, scuro)                     # traverso del sopraluce
    for x0 in (8, 70):
        rect(a, x0 + 4, 12, x0 + 46, 58, scuro)        # specchiatura
        rect(a, x0 + 8, 16, x0 + 42, 54, legno * 1.12)
        for k in range(3):                             # tre vetri per anta
            y0 = 68 + k * 47
            rect(a, x0, y0, x0 + 50, y0 + 41, vetro)
            rect(a, x0 + 4, y0 + 24, x0 + 14, y0 + 38, vetro + 0.12)   # riflesso
    for k in range(5):                                 # sopraluce a vetri
        rect(a, 8 + k * 23, 220, 8 + k * 23 + 19, 250, vetro)
    rect(a, 56, 120, 60, 140, (0.7, 0.6, 0.3))         # maniglia in ottone
    salva(a, "loggia_porta")


def persiana():
    """Persiana a stecche verdi con la cornice."""
    h, w = 256, 64
    verde = np.array((0.20, 0.36, 0.27))
    a = np.ones((h, w, 3)) * verde
    for y in range(10, h - 10, 7):
        rect(a, 6, y, w - 6, y + 2, verde * 0.62)
        rect(a, 6, y + 2, w - 6, y + 3, verde * 1.25)
    for x0, x1 in ((0, 6), (w - 6, w)):
        rect(a, x0, 0, x1, h, verde * 0.85)
    rect(a, 0, 0, w, 10, verde * 0.85)
    rect(a, 0, h - 10, w, h, verde * 0.85)
    rect(a, 0, 120, w, 128, verde * 0.85)
    salva(a, "loggia_persiana")


# ------------------------------------------------------------------ materiali

def mat_tex(nome, tex, colore=(1, 1, 1)):
    """Materiale con texture: nel gioco la texture Resources/Salento/Textures/<tex>; qui anche nel render."""
    m = materiale(nome, colore)
    if m.get("tex"):
        return m
    m["tex"] = tex
    nodi = m.node_tree.nodes
    img = nodi.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX, tex + ".png"), check_existing=True)
    m.node_tree.links.new(img.outputs["Color"], nodi.get("Principled BSDF").inputs["Base Color"])
    return m


def mats():
    return dict(
        intonaco=mat_tex("loggia_intonaco", "intonaco_calce"),     # nel gioco: l'intonaco della casa
        pietra=mat_tex("loggia_pietra", "pietra_leccese"),
        liscia=materiale("loggia_pietra_liscia", srgb(222, 190, 138)),   # pezzi piccoli e tondi: senza texture, più leggeri
        pavimento=mat_tex("loggia_cementine", "props/loggia_cementine"),
        porta=mat_tex("loggia_porta", "props/loggia_porta"),
        persiana=mat_tex("loggia_persiana", "props/loggia_persiana"),
        marmo=materiale("loggia_marmo", srgb(222, 220, 212)),
        legno=materiale("loggia_legno", srgb(96, 62, 38)),
        travi=materiale("loggia_travi", srgb(78, 52, 34)),
        ferro=materiale("loggia_ferro", srgb(38, 38, 42)),
        vetro=materiale("vetro_loggia", srgb(230, 200, 130)),       # "vetro*": nel gioco il vetro caldo dei lampioni
        vaso=materiale("loggia_vaso", srgb(160, 82, 52)),
        foglie=materiale("loggia_foglie", srgb(40, 82, 30)),
        gerani=materiale("loggia_gerani", srgb(206, 34, 40)),
        limoni=materiale("loggia_limoni", srgb(232, 208, 52)),
    )


def con_uv(ob, metri):
    uv_cubo(ob, metri)
    return ob


def quadro(nome, x0, x1, z0, z1, y, mat):
    """Riquadro piatto con la texture intera (porte, persiane), rivolto verso +y."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0))]
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    uv = bm.loops.layers.uv.new()
    for loop in f.loops:
        co = loop.vert.co
        loop[uv].uv = ((co.x - x0) / (x1 - x0), (co.z - z0) / (z1 - z0))
    return _mesh_da_bmesh(nome, bm, mat)


def sfera(nome, centro, raggio, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=raggio, location=centro)
    o = bpy.context.object
    o.name = nome
    o.data.materials.append(mat)
    return o


# ------------------------------------------------------------------ geometria

def aperture(var):
    """Centri e luci delle aperture e dei sostegni (x)."""
    n, sost = {1: (3, 0.55), 2: (4, 0.34), 3: (3, 0.6)}[var]
    luce = (LW - (n + 1) * sost) / n
    centri = [-LW / 2 + sost + luce / 2 + k * (luce + sost) for k in range(n)]
    sostegni = [-LW / 2 + sost / 2 + k * (luce + sost) for k in range(n + 1)]
    return centri, luce, sostegni, sost


def imposta(var, luce):
    return 3.1 if var == 3 else (3.4 - luce / 2 if var == 2 else 2.6)


def guscio(var, M):
    """Arcata (o architrave) a filo del muro, pavimento, pareti, soffitto e fondo."""
    centri, luce, _, _ = aperture(var)
    fronte = box("arcata", (0, -T / 2, 0), (LW, T, P1), M["intonaco"])
    for k, x in enumerate(centri):
        if var == 3:
            buco = box(f"apertura{k}", (x, -T / 2, 0), (luce, T * 3, imposta(var, luce)), M["intonaco"])
        else:
            buco = arco_a_tutto_sesto(f"arco{k}", (x, -T / 2, 0), luce, imposta(var, luce), T * 3, M["intonaco"], lati=12)
        sottrai(fronte, buco)
    con_uv(fronte, 4.0)
    y = -T - LD / 2
    con_uv(box("pavimento", (0, y, -0.05), (LW, LD + 0.02, 0.05), M["pavimento"]), 0.8)
    con_uv(box("soffitto", (0, y, P1 - 0.3), (LW, LD + 0.02, 0.05), M["intonaco"]), 4.0)
    for s in (-1, 1):
        con_uv(box(f"fianco{s}", (s * (LW / 2 - 0.1), y, 0), (0.2, LD + 0.02, P1 - 0.25), M["intonaco"]), 4.0)
    con_uv(box("fondo", (0, -T - LD - 0.1, 0), (LW, 0.2, P1 - 0.25), M["intonaco"]), 4.0)


def pietra(nome, centro, dim, M):
    return con_uv(box(nome, centro, dim, M["pietra"]), 1.5)


def sostegni_e_archi(var, M):
    centri, luce, sostegni, sost = aperture(var)
    imp = imposta(var, luce)
    for k, x in enumerate(sostegni):
        if var == 2 and 0 < k < len(sostegni) - 1:
            # colonna vera: plinto, base, fusto rastremato, capitello a echino e abaco
            pietra(f"plinto{k}", (x, 0.0, 0), (0.44, 0.44, 0.16), M)
            con_uv(cilindro(f"base{k}", (x, 0.0, 0.16), 0.2, 0.1, M["pietra"], 10, 0.16), 1.5)
            con_uv(cilindro(f"fusto{k}", (x, 0.0, 0.26), 0.15, imp - 0.5, M["pietra"], 10, 0.125), 1.5)
            con_uv(cilindro(f"echino{k}", (x, 0.0, imp - 0.24), 0.13, 0.12, M["pietra"], 10, 0.2), 1.5)
            pietra(f"abaco{k}", (x, 0.0, imp - 0.12), (0.46, 0.46, 0.12), M)
            continue
        # pilastro: base a due gradini, lesena, capitello a tre modanature
        w = sost + 0.06
        pietra(f"base{k}a", (x, 0.02, 0), (w + 0.1, 0.12, 0.14), M)
        pietra(f"base{k}b", (x, 0.02, 0.14), (w + 0.04, 0.09, 0.08), M)
        pietra(f"lesena{k}", (x, 0.015, 0.22), (w, 0.03, imp - 0.42), M)
        pietra(f"cap{k}a", (x, 0.02, imp - 0.2), (w + 0.04, 0.07, 0.06), M)
        pietra(f"cap{k}b", (x, 0.03, imp - 0.14), (w + 0.1, 0.1, 0.07), M)
        pietra(f"cap{k}c", (x, 0.04, imp - 0.07), (w + 0.16, 0.12, 0.07), M)
    if var == 3:
        # architrave con fregio e cornice aggettante
        pietra("architrave", (0, 0.02, imp), (LW, 0.08, 0.3), M)
        pietra("fregio", (0, 0.015, imp + 0.3), (LW, 0.05, 0.36), M)
        pietra("cornice_a", (0, 0.05, imp + 0.66), (LW + 0.12, 0.12, 0.08), M)
        pietra("cornice_b", (0, 0.08, imp + 0.74), (LW + 0.2, 0.18, 0.1), M)
        return
    r = luce / 2
    for k, x in enumerate(centri):
        # archivolto: fascia in pietra che segue l'arco, sporgente di qualche centimetro
        anello = arco_a_tutto_sesto(f"archivolto{k}", (x, 0.02, 0), luce + 0.36, imp, 0.06, M["pietra"], lati=12)
        sottrai(anello, arco_a_tutto_sesto(f"luce{k}", (x, 0.02, 0), luce, imp, 0.4, M["pietra"], lati=12))
        sottrai(anello, box(f"taglio{k}", (x, 0.02, -0.1), (luce + 1, 0.4, imp + 0.1), M["pietra"]))
        con_uv(anello, 1.5)
        # chiave a trapezio, più larga in alto
        bm = bmesh.new()
        zc = imp + r - 0.06
        pts = [(-0.11, zc), (0.11, zc), (0.16, zc + 0.42), (-0.16, zc + 0.42)]
        fr = [bm.verts.new((x + px, 0.09, pz)) for px, pz in pts]
        re = [bm.verts.new((x + px, -0.02, pz)) for px, pz in pts]
        bm.faces.new(fr)
        bm.faces.new(list(reversed(re)))
        for i in range(4):
            bm.faces.new((fr[i], re[i], re[(i + 1) % 4], fr[(i + 1) % 4]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        con_uv(_mesh_da_bmesh(f"chiave{k}", bm, M["pietra"]), 1.5)
    # cornice marcapiano sopra gli archi
    pietra("cornice_su", (0, 0.04, P1 - 0.42), (LW + 0.1, 0.1, 0.12), M)


def parapetto(var, M):
    centri, luce, _, _ = aperture(var)
    for k, x in enumerate(centri):
        if var == 1:
            # balaustra: zoccolo, colonnine tornite (a vaso, ottagonali), corrimano modanato
            pietra(f"zoccolo{k}", (x, -0.12, 0), (luce, 0.32, 0.16), M)
            pietra(f"corr{k}a", (x, -0.12, 0.86), (luce, 0.3, 0.06), M)
            pietra(f"corr{k}b", (x, -0.12, 0.92), (luce + 0.04, 0.36, 0.1), M)
            n = int(luce / 0.2)
            for i in range(n):
                cx = x - luce / 2 + (i + 0.5) * luce / n
                box(f"dado{k}_{i}", (cx, -0.12, 0.16), (0.13, 0.13, 0.06), M["liscia"])
                cilindro(f"piede{k}_{i}", (cx, -0.12, 0.22), 0.05, 0.08, M["liscia"], 6, 0.08)
                cilindro(f"pancia{k}_{i}", (cx, -0.12, 0.3), 0.08, 0.26, M["liscia"], 6, 0.045)
                cilindro(f"collo{k}_{i}", (cx, -0.12, 0.56), 0.045, 0.22, M["liscia"], 6, 0.06)
                box(f"testa{k}_{i}", (cx, -0.12, 0.78), (0.13, 0.13, 0.08), M["liscia"])
            continue
        fe = M["ferro"]
        yy = -0.08 if var == 3 else -T / 2
        box(f"corr{k}", (x, yy, 0.92), (luce, 0.06, 0.05), fe)
        box(f"trav{k}", (x, yy, 0.08), (luce, 0.03, 0.03), fe)
        n = max(4, int(luce / 0.14))
        for i in range(n + 1):
            bx = x - luce / 2 + i * luce / n
            if var == 3:
                # ringhiera panciuta: la bacchetta esce in avanti a metà altezza
                for j, (z0, z1, dy) in enumerate(((0.08, 0.3, 0.04), (0.3, 0.6, 0.1), (0.6, 0.92, 0.04))):
                    box(f"b{k}_{i}_{j}", (bx, yy + dy, z0), (0.022, 0.022, z1 - z0), fe)
            else:
                box(f"b{k}_{i}", (bx, yy, 0.08), (0.022, 0.022, 0.84), fe)
        if var == 2:
            # fascia di riccioli: due anelli fra una bacchetta e l'altra
            box(f"fascia{k}", (x, yy, 0.38), (luce, 0.02, 0.02), fe)
            box(f"fascia2{k}", (x, yy, 0.62), (luce, 0.02, 0.02), fe)
            for i in range(n):
                cx = x - luce / 2 + (i + 0.5) * luce / n
                for zc in (0.44, 0.56):
                    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.009, major_segments=8,
                                                     minor_segments=3, location=(cx, yy, zc),
                                                     rotation=(math.pi / 2, 0, 0))
                    bpy.context.object.data.materials.append(fe)


def dentro(var, M):
    fondo = -T - LD
    # tre portefinestre in fondo: cornice in pietra con l'architrave, soglia in marmo, persiane aperte sul muro
    for k, x in enumerate((-2.5, 0.0, 2.5)):
        for s in (-1, 1):
            pietra(f"stipite{k}{s}", (x + s * 0.65, fondo + 0.04, 0), (0.14, 0.08, 2.75), M)
            xa = x + s * 0.72
            quadro(f"persiana{k}{s}", min(xa, xa + s * 0.56), max(xa, xa + s * 0.56), 0.02, 2.7, fondo + 0.03,
                   M["persiana"])
        pietra(f"architrave{k}", (x, fondo + 0.05, 2.75), (1.5, 0.1, 0.16), M)
        box(f"soglia{k}", (x, fondo + 0.08, 0), (1.3, 0.16, 0.03), M["marmo"])
        quadro(f"porta{k}", x - 0.58, x + 0.58, 0.02, 2.75, fondo + 0.02, M["porta"])
    # soffitto a travi di legno
    for i in range(7):
        x = -LW / 2 + 0.55 + i * (LW - 1.1) / 6
        box(f"trave{i}", (x, -T - LD / 2 + 0.25, P1 - 0.5), (0.16, LD, 0.2), M["travi"])
    # arredi: tavolino tondo e due sedie in ferro, gerani lungo il fondo, un limone in vaso
    tx, ty = -1.25, -T - 1.05
    cilindro("piano_tavolo", (tx, ty, 0.7), 0.32, 0.03, M["marmo"], 12)
    cilindro("gamba_tavolo", (tx, ty, 0.05), 0.025, 0.66, M["ferro"], 6)
    cilindro("piede_tavolo", (tx, ty, 0), 0.2, 0.05, M["ferro"], 8)
    for s in (-1, 1):
        sx = tx + s * 0.6
        box(f"seduta{s}", (sx, ty, 0.44), (0.4, 0.4, 0.03), M["ferro"])
        box(f"schienale{s}", (sx + s * 0.19, ty, 0.47), (0.03, 0.4, 0.45), M["ferro"])
        for gx in (-0.17, 0.17):
            for gy in (-0.17, 0.17):
                box(f"gamba{s}{gx}{gy}", (sx + gx, ty + gy, 0), (0.025, 0.025, 0.44), M["ferro"])
    for k, x in enumerate((-3.2, -0.9, 0.9, 3.2)):
        cilindro(f"vaso{k}", (x, fondo + 0.3, 0), 0.16, 0.3, M["vaso"], 8, 0.2)
        cilindro(f"foglie{k}", (x, fondo + 0.3, 0.3), 0.24, 0.2, M["foglie"], 8, 0.18)
        cilindro(f"fiori{k}", (x, fondo + 0.3, 0.46), 0.18, 0.07, M["gerani"], 8, 0.1)
    lx, ly = 2.4, -T - 0.9
    cilindro("vaso_limone", (lx, ly, 0), 0.26, 0.5, M["vaso"], 10, 0.32)
    cilindro("tronco_limone", (lx, ly, 0.5), 0.04, 0.6, M["legno"], 6)
    sfera("chioma_limone", (lx, ly, 1.45), 0.5, M["foglie"])
    for i, (dx, dy, dz) in enumerate(((0.3, 0.3, 0.1), (-0.25, 0.35, -0.15), (0.1, 0.4, 0.3), (-0.35, 0.1, 0.2))):
        sfera(f"limone{i}", (lx + dx, ly + dy, 1.45 + dz), 0.06, M["limoni"])
    # lanterna in ferro coi vetri, appesa al centro
    cilindro("catena", (0, -T - 0.7, 3.05), 0.01, P1 - 3.6, M["ferro"], 4)
    box("lanterna_tetto", (0, -T - 0.7, 3.0), (0.3, 0.3, 0.05), M["ferro"])
    box("lanterna_vetro", (0, -T - 0.7, 2.66), (0.22, 0.22, 0.34), M["vetro"])
    for sx in (-0.11, 0.11):
        for sy in (-0.11, 0.11):
            box(f"montante{sx}{sy}", (sx, -T - 0.7 + sy, 2.62), (0.025, 0.025, 0.4), M["ferro"])
    box("lanterna_fondo", (0, -T - 0.7, 2.6), (0.26, 0.26, 0.06), M["ferro"])


def dettagli(var, M):
    sostegni_e_archi(var, M)
    parapetto(var, M)
    dentro(var, M)


def costruisci(var, parte, M):
    if parte != "dettagli":
        guscio(var, M)
    if parte != "vano":
        dettagli(var, M)
    # normali verso fuori su tutti i pezzi chiusi: i tronchi di cono che si stringono escono girati, e nel gioco
    # (che non disegna il retro delle facce) sparirebbero; i riquadri delle porte (una faccia sola) restano come sono
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and len(ob.data.polygons) > 1:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(ob.data)
            bm.free()


cementine()
porta()
persiana()
for var in (1, 2, 3):
    for parte, suff in (("vano", "_vano"), ("dettagli", "")):
        nuova_scena()
        costruisci(var, parte, mats())
        esporta_prop(f"loggia_{var}{suff}")

# anteprima: le tre varianti affiancate su un muro, poi l'interno da vicino
nuova_scena()
M = mats()
for i, var in enumerate((1, 2, 3)):
    prima = set(bpy.context.scene.objects)
    costruisci(var, None, M)
    for o in set(bpy.context.scene.objects) - prima:
        o.location.x += (i - 1) * 10.5
        o.location.z += 4.3
for i in range(3):
    x = (i - 1) * 10.5
    for s in (-1, 1):
        con_uv(box(f"muro{i}{s}", (x + s * 4.6, -0.25, 0), (1.6, 0.5, 9.0), M["intonaco"]), 4.0)
    con_uv(box(f"terra{i}", (x, -0.25, 0), (7.6, 0.5, 4.3), M["intonaco"]), 4.0)
    con_uv(box(f"sopra{i}", (x, -0.25, 8.6), (7.6, 0.5, 0.4), M["intonaco"]), 4.0)
render_anteprima("logge", distanza=40, altezza_camera=6.5, larga=True)
scena = bpy.context.scene
cam = scena.camera
cam.location = (-12.6, 6.0, 5.2)
cam.rotation_euler = (Vector((-10.0, -1.6, 5.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 30
scena.render.resolution_x, scena.render.resolution_y = (1280, 900)
scena.render.filepath = os.path.join(RADICE, "Docs", "Salento", "modelli", "logge_dentro.png")
bpy.ops.render.render(write_still=True)
print("FATTO")
