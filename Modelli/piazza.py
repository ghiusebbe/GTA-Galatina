"""
Piazza San Pietro, Piazza Alighieri e i luoghi intorno, con gli id di world.json:
galatina_piazza, galatina_bar (Bar Sport), galatina_pasticceria (Pasticceria De Paolis),
galatina_pupa (la "Lampada senza luce" nella fontana di Piazza Alighieri).
Lo script capisce cosa costruire dal nome del .blend aperto:

    blender -b --python Tools/blender_landmark.py -- crea galatina_bar          (una volta sola)
    blender -b Modelli/galatina_bar.blend --python Modelli/piazza.py
    blender -b Modelli/galatina_bar.blend --python Tools/blender_landmark.py -- esporta

Bar e pasticceria sono luoghi di fantasia: hanno l'ingombro del segnaposto del gioco (12 x 9 m, facciata 0,5 m
dietro il punto del luogo). La Cappella di San Paolo ha il suo script: Modelli/galatina_cappella.py.
"""
import json
import random
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, prism, wedge, tube, disc, half_disc, arch_band, lathe, ball  # noqa: E402

RES = os.path.join(kit.HERE, "..", "Assets", "Salento", "Resources", "Salento")


def seg_dist(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    t = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / (((bx - ax) ** 2 + (by - ay) ** 2) or 1)))
    return math.hypot(p[0] - ax - t * (bx - ax), p[1] - ay - t * (by - ay))


def inside(poly, p):
    hit = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > p[1]) != (yj > p[1]) and p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


# ---- la piazza: basolato e arredi lungo il bordo --------------------------------
def piazza():
    town = json.load(open(os.path.join(RES, "towns", "galatina.json"), encoding="utf-8"))
    f = next(a for a in town["areas"] if a["name"] == "Piazza San Pietro")["points"]
    ring = [(f[i], f[i + 1]) for i in range(0, len(f) - 1, 2)]
    if ring[0] == ring[-1]:
        ring.pop()
    if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1])) < 0:
        ring.reverse()
    roads = []
    for w in town["ways"]:
        if w["kind"] != "footway":
            p = w["points"]
            roads += [((p[i], p[i + 1]), (p[i + 2], p[i + 3])) for i in range(0, len(p) - 3, 2)]

    kit.slab("basolato", ring, -0.2, 0.04)
    kit.build("basolato")

    lamp = kit.prop("street_lamp_01", 450)
    bench = kit.panchina()
    bin_ = kit.prop("metal_trash_can", 150, key="cestino", keep=lambda n: n in (
        "metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right"))

    def free(p, margin):
        """dentro la piazza, lontano dalle strade, dal centro (dove compare il giocatore) e dal sagrato della chiesa."""
        return (inside(ring, p) and all(seg_dist(p, a, b) > margin for a, b in roads)
                and math.hypot(*p) > 7 and not (p[0] > 8 and -16 < p[1] < 23))

    # si cammina lungo il bordo: un lampione ogni 13 m, una panchina a metà strada, un cestino ogni due lampioni
    lamps, benches, walked, n = [], [], 0.0, 0
    for a, b in zip(ring, ring[1:] + ring[:1]):
        ln = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        ix, iy = -uy, ux                                  # verso l'interno (anello antiorario)
        t = (-walked) % 6.5
        while t < ln:
            k = round((walked + t) / 6.5)
            if k % 2 == 0:
                p = (a[0] + ux * t + ix * 2.5, a[1] + uy * t + iy * 2.5)
                if free(p, 4.0) and all(math.dist(p, q) > 9 for q in lamps):
                    lamps.append(p)
                    kit.place(lamp, p[0], p[1], rot=math.atan2(uy, ux), scale=1.2)
                    n += 1
                    if n % 2 == 0:
                        kit.place(bin_, p[0] + ux * 0.9, p[1] + uy * 0.9)
            else:
                p = (a[0] + ux * t + ix * 3.2, a[1] + uy * t + iy * 3.2)
                if free(p, 4.5) and all(math.dist(p, q) > 9 for q in benches):
                    benches.append(p)
                    kit.place(bench, p[0], p[1], rot=math.atan2(ix, -iy))   # la seduta guarda il centro
            t += 6.5
        walked += ln
    print(f"piazza: {len(lamps)} lampioni, {len(benches)} panchine")


# ---- bottega a due piani: bar e pasticceria ----------------------------------------
def shop(wall, awning, sign, bar):
    kit.set_origin(0, -0.5)                               # la facciata sta 0,5 m dietro il punto del luogo
    W, D, G, H = 6.0, 9.0, 4.0, 7.2
    box(wall, -W, W, 0, H, -D, 0)
    box("zoccolo", -W - 0.04, W + 0.04, 0, 0.9, -D - 0.04, 0.06)
    for s in (-1, 1):
        box("pietra", s * (W - 0.55), s * (W + 0.05), 0.9, H - 0.65, 0.0, 0.1)          # cantonali
        box(wall, s * (W - 0.25), s * W, H, H + 0.8, -D, -0.25)                         # parapetto del terrazzo
    box("pietra", -W, W, G - 0.12, G + 0.12, 0.0, 0.14)                                 # marcapiano
    kit.entablature(-W, W, H + 0.25, 0.9)
    box(wall, -W, W, H + 0.25, H + 0.8, -0.25, 0.0)
    box(wall, -W, W, H, H + 0.8, -D, -D + 0.25)
    box("pietra", -W - 0.03, W + 0.03, H + 0.8, H + 0.9, -0.3, 0.05)

    # piano terra: porta a vetri, due vetrine, insegna e tenda
    box("pietra", -1.25, 1.25, 0, 3.05, 0.0, 0.16)
    box("vetrina", -0.95, 0.95, 0.05, 2.75, 0.16, 0.18)
    box("legno", -0.05, 0.05, 0.05, 2.75, 0.18, 0.21)
    box("legno", -0.95, 0.95, 2.15, 2.25, 0.18, 0.21)
    box("bronzo", 0.1, 0.14, 1.0, 1.35, 0.21, 0.25)                                     # maniglia
    for s in (-1, 1):
        x = s * 3.6
        box("pietra", x - 1.55, x + 1.55, 0.75, 3.05, 0.0, 0.16)
        box("vetrina", x - 1.3, x + 1.3, 1.0, 2.8, 0.16, 0.18)
        box("pietra", x - 1.65, x + 1.65, 0.65, 0.78, 0.0, 0.26)
    box("insegna", -3.4, 3.4, 3.2, 3.85, 0.0, 0.1)
    for z in (3.2, 3.82):
        box("lettere_oro", -3.4, 3.4, z, z + 0.03, 0.1, 0.115)                          # filetto dorato
    kit.inscription(sign, -3.1, 3.1, 3.52, 0.36, 0.105, "lettere_oro")
    wedge(awning, -5.2, 5.2, [(0.1, 3.15), (2.1, 2.55), (2.1, 2.3), (2.05, 2.3), (2.05, 2.5), (0.1, 3.09)])
    for s in (-1, 1):
        tube("ferro", (s * 5.1, 3.05, 0.1), (s * 5.1, 2.5, 2.05), 0.02)

    # primo piano: balcone al centro, persiane
    for x in (-3.6, 0.0, 3.6):
        box("pietra", x - 0.8, x + 0.8, 4.4, 6.75, 0.0, 0.14)
        box("pietra", x - 0.95, x + 0.95, 6.75, 6.9, 0.0, 0.3)
        if x == 0.0:                                                                    # porta-finestra aperta
            box("vetrina", -0.58, 0.58, 4.45, 6.6, 0.14, 0.16)
            for s in (-1, 1):
                box("persiana", s * 0.62, s * 1.18, 4.45, 6.6, 0.14, 0.19)
        else:
            for s in (-1, 1):
                box("persiana", x + s * 0.02, x + s * 0.6, 4.55, 6.6, 0.14, 0.19)
            box("pietra", x - 0.9, x + 0.9, 4.4, 4.52, 0.0, 0.26)
    box("pietra", -1.7, 1.7, 4.25, 4.42, 0.0, 1.0)                                      # balcone
    for s in (-1, 1):
        wedge("pietra", s * 1.2 - 0.12, s * 1.2 + 0.12, [(0.1, 3.88), (0.1, 4.25), (0.85, 4.25)])
        tube("ferro", (s * 1.65, 5.35, 0.0), (s * 1.65, 5.35, 0.95), 0.025)
        tube("ferro", (s * 1.65, 4.5, 0.0), (s * 1.65, 4.5, 0.95), 0.015)
        for i in range(1, 7):
            box("ferro", s * 1.65 - 0.012, s * 1.65 + 0.012, 4.42, 5.35, i * 0.135 - 0.012, i * 0.135 + 0.012)
    tube("ferro", (-1.65, 5.35, 0.95), (1.65, 5.35, 0.95), 0.025)
    tube("ferro", (-1.65, 4.5, 0.95), (1.65, 4.5, 0.95), 0.015)
    for i in range(25):
        x = -1.65 + 3.3 * i / 24
        box("ferro", x - 0.012, x + 0.012, 4.42, 5.35, 0.938, 0.962)
    kit.build("bottega")

    # arredi: lanterne a muro; fuori dal bar tavolini, sedie di plastica e cestino; alla pasticceria due vasi
    lantern = kit.prop("street_lamp_02", 250)
    for s in (-1, 1):
        kit.place(lantern, s * 4.95, -0.5 - 0.1 - 0.4, 4.6)
    if bar:
        table = kit.prop("outdoor_table_chair_set_01", 500)
        chair = kit.prop("plastic_monobloc_chair_01", 200)
        bin_ = kit.prop("metal_trash_can", 150, key="cestino", keep=lambda n: n in (
            "metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right"))
        for x, y, r in ((-3.7, -2.3, 1.45), (3.3, -2.3, 1.7)):          # sotto la tenda, fuori dalla strada
            kit.place(table, x, y, rot=r)
        for x, r in ((-5.5, 0.2), (5.0, -0.15)):
            kit.place(chair, x, -1.2, rot=r)
        kit.place(bin_, 5.7, -1.0)
    else:
        plant = kit.prop("potted_plant_02", 400)
        for s in (-1, 1):
            kit.place(plant, s * 1.75, -1.05, scale=1.6)


# ---- Lampada senza luce, "la Pupa" (Gaetano Martinez, 1928; nella fontana di Piazza Alighieri dal 1936) -----------
# Misure prese da quattro foto (Tools/sorgenti/galatina_pupa: misure.json e LEGGIMI.md) e dalla foto aerea.
# x = verso destra per chi guarda la statua (nord-nord-ovest), d = verso chi guarda (est-nord-est), z = dal marciapiede
# dell'isola, che sta a PUPA_Z da terra. L'acqua e i getti NON sono nel modello: si muovono, li fa il gioco
# (campo "fontana" del luogo in world.json, Scripts/World/Fontana.cs).
PUPA_HEADING = 240                              # la statua guarda a est-nord-est (heading del luogo in world.json)
PUPA_Z = 0.14                                   # marciapiede dell'isola
PUPA_GETTI = [(-1.5, 1.45), (1.45, 1.45), (1.5, -1.6), (-1.5, -1.6)]      # (x, d) degli ugelli, gli stessi del campo "fontana" in world.json
# isola e aiuole ricalcate dalla foto aerea: metri veri (est, nord) dal centro della vasca
PUPA_ISOLA = [(-16.3, 10.6), (-16.4, 12.6), (-15.6, 14.9), (-14.0, 16.6), (-12.0, 17.3), (-9.0, 17.4), (-4.0, 17.0), (1.1, 16.3), (3.7, 15.3), (5.4, 13.2),
              (10.0, 2.4), (14.4, -8.2), (14.5, -9.9), (13.4, -11.2), (6.0, -13.8), (-1.4, -16.2), (-3.3, -15.8), (-4.7, -13.8), (-9.4, -3.4)]
PUPA_AIUOLE = [[(-12.5, 13.0), (-6.4, 12.4), (-4.5, 7.4), (-6.2, 5.3), (-7.8, 3.2)], [(-4.5, 11.9), (-3.3, 12.0), (1.6, 11.4), (2.9, 7.6), (0.3, 8.0), (-2.4, 7.6)],
               [(-4.6, -6.5), (-2.1, -11.4), (2.6, -10.6), (2.3, -7.7), (-0.5, -7.8), (-3.0, -7.1)], [(4.4, -6.8), (5.1, -9.7), (8.9, -8.9), (9.0, -6.0), (7.4, -3.8), (6.2, -5.2)]]
PUPA_PALME = [(-9.6, 10.6, 8.6), (-7.0, 10.4, 9.4), (-7.3, 7.6, 7.9), (-2.4, 10.2, 9.0), (0.6, 9.6, 8.2), (-1.6, -9.3, 8.8), (0.9, -9.2, 7.8),
              (6.0, -8.2, 9.2), (7.6, -7.4, 8.0), (7.4, -5.3, 8.7)]


def W(x, y, z):
    """coordinate del modello (x est, y nord se heading 0, z alto) nel piano di facciata di kit."""
    return (x, z, -y)


def palm(px, py, h, seed):
    """palma Washingtonia come quelle di Piazza Alighieri: tronco grosso a squame (le basi delle foglie tagliate),
    qualche foglia secca sotto la chioma, chioma fitta di ventagli divisi in lame, con quelli bassi che pendono."""
    rng = random.Random(seed)
    lean = (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6))

    def axis(z):
        return px + lean[0] * (z / h) ** 2, py + lean[1] * (z / h) ** 2

    for i in range(10):                                  # tronco che si assottiglia appena
        z0, z1 = h * i / 10, h * (i + 1) / 10
        (x0, y0), (x1, y1) = axis(z0), axis(z1)
        tube("pup_tronco", W(x0, y0, z0), W(x1, y1, z1), 0.32 - 0.07 * i / 10, 0.32 - 0.07 * (i + 1) / 10, 9)
    tx, ty = axis(h)

    def sheet(mat, quads):
        """quadrilateri a due facce (per lame e foglie secche, viste da sopra e da sotto)."""
        verts, faces = [], []
        for q in quads:
            o = len(verts)
            verts += q
            faces += [[o, o + 1, o + 2, o + 3], [o + 3, o + 2, o + 1, o]]
        kit.add(mat, verts, faces)

    dead = []                                            # le poche foglie secche non ancora tagliate
    for k in range(11):
        a = 2 * math.pi * (k + rng.uniform(-0.4, 0.4)) / 11
        ca, sa = math.cos(a), math.sin(a)
        top, ln = h + rng.uniform(-0.05, 0.10), rng.uniform(0.5, 1.0)
        r0, r1, w0, w1 = 0.24, rng.uniform(0.34, 0.48), 0.05, rng.uniform(0.12, 0.20)
        p0 = (tx + ca * r0, ty + sa * r0, top)
        p1 = (tx + ca * r1, ty + sa * r1, top - ln)
        dead.append([(p0[0] - sa * w0, p0[1] + ca * w0, p0[2]), (p0[0] + sa * w0, p0[1] - ca * w0, p0[2]),
                     (p1[0] + sa * w1, p1[1] - ca * w1, p1[2]), (p1[0] - sa * w1, p1[1] + ca * w1, p1[2])])
    sheet("foglie_secche", dead)
    lathe("foglie_secche", tx, -ty, h - 0.35, [(0.0, 0.26), (0.35, 0.34), (0.60, 0.20), (0.65, 0.0)], seg=8)

    # chioma: ventagli su piccioli che partono dalla cima, in tutte le direzioni e a varie altezze
    blades = []
    for k in range(24):
        a = 2 * math.pi * (k * 0.382 + rng.uniform(-0.03, 0.03))
        el = 1.15 - 2.0 * k / 23 + rng.uniform(-0.12, 0.12)       # inclinazione: i ventagli giovani in su, i vecchi che pendono
        ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(el), math.sin(el)
        ln = rng.uniform(0.8, 1.25)
        cx, cy, cz = tx + ca * ce * ln, ty + sa * ce * ln, h + 0.25 + se * ln
        tube("foglie", W(tx, ty, h + 0.2), W(cx, cy, cz), 0.03, 0.022, 3)
        # base del ventaglio: d = direzione del picciolo, u = orizzontale di lato, n = normale
        d = (ca * ce, sa * ce, se)
        u = (-sa, ca, 0.0)
        nrm = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        for i in range(11):                              # lame del ventaglio, aperte a 220 gradi
            b = math.radians(-110 + 220 * i / 10)
            dirx = [d[j] * math.cos(b) + u[j] * math.sin(b) for j in range(3)]
            pleat = 0.05 if i % 2 else -0.05
            L = rng.uniform(0.95, 1.25)
            pts = []
            for t, w in ((0.0, 0.03), (0.55, 0.075), (1.0, 0.01)):
                droop = (-0.45 if el > -0.2 else -0.70) * t * t                     # le punte ricadono
                c = [(cx, cy, cz)[j] + dirx[j] * L * t + nrm[j] * pleat * t for j in range(3)]
                c[2] += droop
                side = [u[j] * math.cos(b) - d[j] * math.sin(b) for j in range(3)]
                pts.append(([c[j] - side[j] * w for j in range(3)], [c[j] + side[j] * w for j in range(3)]))
            for (l0, r0), (l1, r1) in zip(pts, pts[1:]):
                blades.append([tuple(l0), tuple(r0), tuple(r1), tuple(l1)])
    sheet("foglie", blades)


PUPA_TESTA = (0.430, 1.690, 0.000)              # centro del cranio (x, z, d)


def _pupa_viso(tris=2000):
    """viso, orecchie e collo: una testa generica già nel gioco (passante folla_donna_03, Microsoft Rocketbox, licenza MIT) senza
    capelli né vestiti, chinata appena verso i piedi. Rende (vertici, facce) come scultura.scolpisci."""
    prima = {k: set(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials", "images", "armatures", "actions")}
    bpy.ops.import_scene.fbx(filepath=os.path.join(RES, "Personaggi", "folla_donna_03.fbx"))
    nuovi = [o for o in bpy.data.objects if o not in prima["objects"]]
    for o in nuovi:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    bpy.context.view_layer.update()
    ob = next(o for o in nuovi if o.type == "MESH")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    testa = next(i for i, m in enumerate(ob.data.materials) if m.name.split(".")[0].endswith("_head"))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != testa], context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    pezzi, visti = [], set()                                                                  # il pezzo più grande è la testa: la coda di capelli e gli occhi si staccano
    for v in bm.verts:
        if v in visti:
            continue
        isola, coda = {v}, [v]
        while coda:
            for e in coda.pop().link_edges:
                for w in e.verts:
                    if w not in isola:
                        isola.add(w)
                        coda.append(w)
        visti |= isola
        pezzi.append(isola)
    cima = max(v.co.z for v in max(pezzi, key=len))
    avanti = max(v.co.y for v in max(pezzi, key=len))
    tieni = set(max(pezzi, key=len))
    for p in pezzi:                                                                           # gli occhi: isole piccole nella metà davanti del viso
        if len(p) < 200 and min(v.co.y for v in p) > avanti - 0.09 and min(v.co.z for v in p) > cima - 0.18:
            tieni |= p
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in tieni or v.co.z < cima - 0.265], context="VERTS")
    me = bpy.data.meshes.new("pupa_viso")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("pupa_viso", me)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("alleggerisci", "DECIMATE")
    d.ratio = min(1.0, tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons)))
    bpy.context.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    cx = sum(v.co.x for v in m2.vertices) / len(m2.vertices)
    giu, giro, k = math.radians(7), math.radians(-6), 1.10                                    # testa china, girata appena verso la lucerna
    verts = []
    for v in m2.vertices:
        x, z, d = -(v.co.x - cx) * k, (v.co.z - cima) * k + 0.112, (v.co.y - avanti) * k + 0.112
        z, d = z * math.cos(giu) - d * math.sin(giu), z * math.sin(giu) + d * math.cos(giu)
        x, d = x * math.cos(giro) - d * math.sin(giro), x * math.sin(giro) + d * math.cos(giro)
        verts.append((PUPA_TESTA[0] + x, PUPA_TESTA[1] + z, PUPA_TESTA[2] + d))
    facce = [list(p.vertices) for p in m2.polygons]
    for k in ("objects", "meshes", "materials", "images", "armatures", "actions"):
        for x in [x for x in getattr(bpy.data, k) if x not in prima[k]]:
            getattr(bpy.data, k).remove(x)
    return verts, facce


def _pupa_bronzo():
    """la statua a pezzi (x, z, d in metri come misure.json): corpo, testa, mani coi piedi, appoggio col panno, lucerna.
    Le articolazioni vengono dalle foto. Rende [(scultura, materiale)]."""
    S = scultura.scolpisci
    lerp = lambda a, b, t: tuple(i + (j - i) * t for i, j in zip(a, b))
    # assi del busto: s da spalla a spalla, n verso dove guarda il petto (di tre quarti, verso i piedi)
    s, n = (0.647, 0.0, 0.763), (-0.763, 0.0, 0.647)

    def tr(c, r, largo, avanti=0.0):
        """rotolo da un fianco all'altro del busto: così gli ovali seguono la torsione."""
        c = tuple(i + avanti * k for i, k in zip(c, n))
        return ("c", tuple(i - largo * k for i, k in zip(c, s)), tuple(i + largo * k for i, k in zip(c, s)), r, r)

    spS, goS, poS = (0.585, 1.425, 0.155), (0.895, 1.275, 0.255), (0.785, 0.985, 0.250)          # braccio sulla lucerna
    spD, goD, poD = (0.265, 1.410, -0.225), (0.020, 1.185, -0.265), (-0.335, 1.225, -0.115)       # braccio sul ginocchio
    anS, giS, caS = (0.200, 0.905, 0.095), (-0.250, 1.245, 0.015), (-0.735, 0.835, 0.075)         # gamba davanti
    anD, giD, caD = (0.225, 0.890, -0.115), (-0.415, 1.115, -0.125), (-0.775, 0.785, -0.150)      # gamba dietro
    q = [tr((0.430, 1.385, -0.032), 0.100, 0.160), tr((0.434, 1.300, -0.032), 0.122, 0.122), tr((0.428, 1.205, -0.030), 0.116, 0.098),
         tr((0.408, 1.110, -0.024), 0.114, 0.080), tr((0.360, 1.010, -0.016), 0.128, 0.082), ("c", (0.265, 0.925, -0.090), (0.245, 0.930, 0.085), 0.140, 0.140),
         ("c", (0.235, 0.895, 0.085), (0.100, 0.925, 0.085), 0.152, 0.142), ("c", (0.250, 0.885, -0.115), (0.140, 0.910, -0.115), 0.142, 0.134),          # fianchi
         ("c", (0.430, 1.390, -0.030), (0.428, 1.590, -0.015), 0.082, 0.068), ("c", (0.430, 1.460, -0.035), spS, 0.074, 0.076), ("c", (0.430, 1.460, -0.035), spD, 0.074, 0.070)]
    for l in (-1, 1):
        q.append(("u", tuple(c + 0.082 * n[i] + l * 0.082 * s[i] for i, c in enumerate((0.432, 1.302, -0.030))), (0.060, 0.062, 0.060)))
    for sp, go, po, k in ((spS, goS, poS, 1.08), (spD, goD, poD, 1.0)):
        q += [("u", sp, (0.086 * k, 0.084 * k, 0.086 * k)), ("c", sp, go, 0.080 * k, 0.060 * k), ("c", lerp(sp, go, 0.25), lerp(sp, go, 0.65), 0.082 * k, 0.073 * k),
              ("c", go, po, 0.060 * k, 0.037 * k), ("u", lerp(go, po, 0.27), (0.064 * k, 0.080 * k, 0.064 * k))]
    for an, gi, ca, k in ((anS, giS, caS, 1.0), (anD, giD, caD, 0.96)):
        q += [("c", an, gi, 0.146 * k, 0.086 * k), ("c", lerp(an, gi, 0.15), lerp(an, gi, 0.60), 0.154 * k, 0.124 * k), ("u", gi, (0.090 * k, 0.086 * k, 0.086 * k)),
              ("c", gi, ca, 0.082 * k, 0.046 * k), ("c", tuple(a + b for a, b in zip(lerp(gi, ca, 0.18), (0.020, -0.028, 0))), tuple(a + b for a, b in zip(lerp(gi, ca, 0.48), (0.016, -0.018, 0))), 0.084 * k, 0.074 * k)]
    corpo = S("pupa_corpo", q, 0.0115, 5200, 5)

    # capelli corti anni '20 a onde, con il ciuffo che gira sulla fronte (il viso è in _pupa_viso). Misure dal centro del cranio
    H = PUPA_TESTA
    q = [("u", (0, 0.040, -0.030), (0.092, 0.092, 0.094)), ("u", (0, 0.066, 0.016), (0.080, 0.050, 0.078)), ("u", (0, -0.030, -0.062), (0.070, 0.062, 0.048))]

    def linea(punti, r0, r1):
        k = len(punti) - 1
        return [("c", u, v, r0 + (r1 - r0) * i / k, r0 + (r1 - r0) * (i + 1) / k) for i, (u, v) in enumerate(zip(punti, punti[1:]))]
    for su, dietro, r in ((-0.004, -0.010, 0.0120), (0.015, -0.016, 0.0135), (0.027, -0.038, 0.0135), (0.030, -0.066, 0.0130)):                                   # ciuffo: ciocche affiancate
        q += linea([(x * (1 + su * 1.5), z + su, d + dietro) for x, z, d in ((-0.066, 0.070, 0.074), (-0.030, 0.088, 0.088), (0.020, 0.094, 0.092), (0.062, 0.082, 0.080), (0.090, 0.050, 0.052), (0.100, 0.008, 0.022))], r, r * 0.8)
    q += linea([(-0.066, 0.070, 0.074), (-0.088, 0.044, 0.046), (-0.096, 0.010, 0.014), (-0.092, -0.034, -0.012)], 0.016, 0.017)
    for z, r in ((0.118, 0.058), (0.090, 0.088), (0.054, 0.100), (0.016, 0.104), (-0.022, 0.098), (-0.058, 0.080)):                                        # onde dietro
        giro = [(0.94 * r * math.cos(t), z + 0.006 * math.sin(5 * t), -0.024 + 1.04 * r * math.sin(t)) for t in (math.pi * (0.96 + 1.08 * e / 10) for e in range(11))]
        q += linea(giro, 0.0165, 0.0165)
    q = [(t, *(tuple(c + (H[i] if k < (2 if t == "c" else 1) else 0) for i, c in enumerate(v)) if isinstance(v, tuple) else v for k, v in enumerate(r))) for t, *r in q]
    capelli = S("pupa_capelli", q, 0.0045, 3000, 1)

    # mani e piedi, con le dita
    q = [("c", poS, (0.785, 0.850, 0.262), 0.034, 0.036), ("u", (0.785, 0.845, 0.265), (0.046, 0.055, 0.026)), ("c", (0.820, 0.860, 0.262), (0.836, 0.785, 0.285), 0.014, 0.012)]
    for x, x1, z1 in ((0.755, 0.722, 0.700), (0.772, 0.755, 0.690), (0.790, 0.788, 0.695), (0.808, 0.815, 0.712)):
        q += [("c", (x, 0.820, 0.270), (x1 * 0.6 + x * 0.4, 0.765, 0.298), 0.0135, 0.0125), ("c", (x1 * 0.6 + x * 0.4, 0.765, 0.298), (x1, z1, 0.290), 0.0125, 0.0105)]
    q += [("c", poD, (-0.425, 1.205, -0.060), 0.034, 0.036), ("u", (-0.430, 1.200, -0.055), (0.050, 0.030, 0.044))]
    for d, d1, z1 in ((-0.090, -0.085, 1.085), (-0.068, -0.058, 1.070), (-0.045, -0.030, 1.075), (-0.024, -0.004, 1.090)):
        q += [("c", (-0.455, 1.195, d), (-0.500, 1.155, d1), 0.0135, 0.0125), ("c", (-0.500, 1.155, d1), (-0.512, z1, d1), 0.0125, 0.0105)]
    for (cx, cz, cd), k, giu in ((caS, 1.0, 0.0), (caD, 0.96, -0.055)):
        px, pz = cx - 0.165, cz - 0.080
        q += [("c", (cx, cz, cd), (cx + 0.030, cz - 0.060, cd), 0.043 * k, 0.040 * k), ("c", (cx, cz - 0.010, cd), (px + 0.045, pz + 0.010, cd + 0.005), 0.042 * k, 0.030 * k), ("c", (cx + 0.030, cz - 0.066, cd), (px + 0.040, pz - 0.008, cd), 0.036 * k, 0.030 * k),
              ("c", (px + 0.040, pz, cd - 0.030), (px + 0.040, pz, cd + 0.034), 0.026, 0.026)]
        q += [("c", (px + 0.035, pz - 0.004, cd - 0.036 + 0.018 * e), (px - 0.030 + 0.010 * abs(e - 3), pz - 0.014, cd - 0.042 + 0.021 * e), 0.0145 + 0.002 * (e == 4), 0.0125 + 0.003 * (e == 4)) for e in range(5)]
    mani = S("pupa_mani", q, 0.0068, 2800, 1)

    # appoggio dietro la schiena: massa liscia tagliata a piombo davanti e dietro, e il panno che ci passa sopra
    q = [("b", (-0.170, 0.640, 0.0), (0.785, 0.045, 0.320))]
    q += [("t", (x, z, -0.325), (x, z, 0.300 if x < 0.6 else 0.205), r, r) for x, z, r in ((0.700, 0.880, 0.205), (0.560, 0.800, 0.200), (0.440, 0.735, 0.165), (0.300, 0.690, 0.130), (0.160, 0.670, 0.100), (0.790, 0.790, 0.170), (0.740, 0.700, 0.170), (0.560, 0.680, 0.150), (0.400, 0.660, 0.120))]
    q += [("c", (-0.700, 0.705, 0.120), (-0.930, 0.700, 0.118), 0.040, 0.044), ("c", (-0.700, 0.705, 0.070), (-0.930, 0.700, 0.062), 0.040, 0.044)]          # rotolo sotto il piede
    q += [("u", (0.080, 0.775, 0.0), (0.260, 0.060, 0.260)), ("u", (-0.520, 0.700, 0.0), (0.190, 0.040, 0.230))]
    cima = [(-0.560, 0.695), (-0.400, 0.715), (-0.200, 0.742), (0.000, 0.758), (0.170, 0.772), (0.320, 0.812), (0.440, 0.890), (0.535, 0.990), (0.620, 1.070), (0.710, 1.092), (0.810, 1.058), (0.885, 0.960), (0.925, 0.830)]
    for j, (d, giu, r) in enumerate(((0.285, 0.000, 0.026), (0.296, 0.040, 0.022), (0.300, 0.078, 0.017), (0.235, -0.006, 0.026), (0.180, -0.002, 0.024), (0.120, -0.008, 0.026), (0.050, -0.004, 0.026), (-0.030, -0.008, 0.028),
                                     (-0.110, -0.004, 0.026), (-0.190, -0.008, 0.026), (-0.250, 0.000, 0.026), (-0.300, 0.030, 0.024), (-0.318, 0.075, 0.020))):
        c = [(x, z - giu * (1.0 + 0.25 * math.sin(4.0 * x + j)), d + 0.010 * math.sin(7.0 * x + 1.7 * j) - (0.085 * min(1.0, max(0.0, (x - 0.50) / 0.18)) if d > 0.1 else 0.0)) for x, z in cima]
        q += [("c", a, b, r, r) for a, b in zip(c, c[1:])]
    for j in range(6):                                                                        # panno teso sotto le cosce, a pieghe che scendono verso i piedi
        d = -0.17 + 0.075 * j
        q += [("c", (0.060, 0.800, d), (-0.200, 0.868 - 0.012 * (j % 2), d + 0.010), 0.036, 0.024), ("c", (-0.200, 0.868 - 0.012 * (j % 2), d + 0.010), (-0.480, 0.715, d + 0.020), 0.024, 0.022)]
    q += [("u", (-0.180, 0.775, 0.0), (0.260, 0.080, 0.200))]
    appoggio = S("pupa_appoggio", q, 0.0115, 5000, 2)

    # la lucerna spenta: coppa a barchetta col beccuccio a sinistra e il manico arricciato a destra
    lx, lz, ld = 0.755, 0.615, 0.285
    q = [("u", (lx, lz + 0.034, ld), (0.112, 0.040, 0.072)), ("t", (lx, lz - 0.004, ld), (lx, lz + 0.022, ld), 0.052, 0.046)]
    q += [("c", (lx + 0.116 * math.cos(a), lz + 0.066, ld + 0.074 * math.sin(a)), (lx + 0.116 * math.cos(b), lz + 0.066, ld + 0.074 * math.sin(b)), 0.0105, 0.0105) for a, b in ((math.pi * k / 8, math.pi * (k + 1) / 8) for k in range(16))]
    q += [("c", (lx - 0.085, lz + 0.046, ld), (lx - 0.180, lz + 0.070, ld), 0.032, 0.019)]
    m = [(0.105, 0.045), (0.150, 0.062), (0.172, 0.098), (0.156, 0.134), (0.122, 0.136), (0.112, 0.112)]
    q += [("c", (lx + a[0], lz + a[1], ld), (lx + b[0], lz + b[1], ld), 0.016, 0.015) for a, b in zip(m, m[1:])]
    lucerna = S("pupa_lucerna", q, 0.0068, 900, 1)
    # il volto sul bordo della lastra, dietro i piedi (la tradizione ci vede il Duce)
    volto = S("pupa_volto", scultura.viso(0, 0, 0, 0.062), 0.0068, 500, 1)
    return corpo, capelli, mani, appoggio, lucerna, volto


def _pupa_patina(ob):
    """bronzo senza giunte: una proiezione sola per tutta la figura, e niente spigoli finti fra i triangoli piccoli."""
    me, k = ob.data, ob.data.materials.find("pup_bronzo")
    uv, minuti = me.uv_layers[0].data, set()
    for p in me.polygons:
        if p.material_index != k:
            continue
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (c.x + 0.7 * c.y, c.z)
        if p.area < 0.004:
            minuti.update(p.edge_keys)
    for e in me.edges:
        if e.key in minuti:
            e.use_edge_sharp = False


def pupa():
    kit.set_origin(0, 0)
    kit.COLORS.update({
        "pup_bronzo": (0.330, 0.335, 0.290), "pup_vasca": (0.760, 0.690, 0.580), "pup_fondo": (0.800, 0.880, 0.870), "pup_sassi": (0.600, 0.500, 0.385),
        "pup_lastre": (0.740, 0.705, 0.630), "pup_cordolo": (0.690, 0.655, 0.590), "pup_erba": (0.350, 0.400, 0.220), "pup_tronco": (0.560, 0.430, 0.330), "pup_ottone": (0.720, 0.560, 0.200)})
    kit.TILE.update({"pup_bronzo": 1.0, "pup_vasca": 1.6, "pup_fondo": 3.0, "pup_sassi": 0.8, "pup_lastre": 4.0, "pup_cordolo": 2.0, "pup_tronco": 1.3, "pup_erba": 3.0})
    Z, rng = PUPA_Z, random.Random(1936)
    dur = scultura.collisioni_inizio()

    def loc(e, n):
        """da metri veri (est, nord) alle coordinate del modello, che nel gioco è girato di `heading` gradi."""
        h = math.radians(PUPA_HEADING)
        return e * math.cos(h) - n * math.sin(h), e * math.sin(h) + n * math.cos(h)

    def anello(mat, prof, seg=54):
        lathe(mat, 0, 0, 0.0, prof, seg=seg)

    # l'isola: cordolo, lastre chiare, aiuole con le palme
    isola = [loc(*p) for p in PUPA_ISOLA]
    kit.slab("pup_cordolo", isola, -0.35, Z - 0.004)
    dentro = [(x * (1 - 0.28 / math.hypot(x, y)), y * (1 - 0.28 / math.hypot(x, y))) for x, y in isola]
    kit.slab("pup_lastre", dentro, 0.0, Z)
    dur(False)
    for a in PUPA_AIUOLE:
        p = [loc(*q) for q in a]
        c = [sum(q[i] for q in p) / len(p) for i in (0, 1)]
        kit.slab("pup_cordolo", p, 0.0, Z + 0.10)
        kit.slab("pup_erba", [(c[0] + (x - c[0]) * 0.94, c[1] + (y - c[1]) * 0.94) for x, y in p], 0.0, Z + 0.13)
    anello("pup_cordolo", [(Z - 0.05, 5.95), (Z + 0.06, 5.95), (Z + 0.06, 5.80), (Z - 0.05, 5.80)])
    anello("pup_erba", [(Z - 0.05, 5.82), (Z + 0.045, 5.82), (Z + 0.07, 4.40), (Z - 0.05, 4.40)])
    n = 84                                                                                    # ringhiera bassa ad archetti
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0, p1 = (5.88 * math.cos(a0), 5.88 * math.sin(a0)), (5.88 * math.cos(a1), 5.88 * math.sin(a1))
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        for a, b in ((W(*p0, Z + 0.05), W(*p0, Z + 0.34)), (W(*p0, Z + 0.34), W(*m, Z + 0.43)), (W(*m, Z + 0.43), W(*p1, Z + 0.34))):
            tube("persiana", a, b, 0.011, 0.011, 4)

    # la vasca: due gradini, muro di lastre curve con l'orlo piano, dentro bianca e azzurra
    dur(True)
    anello("pup_vasca", [(0.0, 4.40), (Z + 0.10, 4.40), (Z + 0.12, 4.38), (Z + 0.12, 3.86), (Z + 0.23, 3.84), (Z + 0.23, 3.30), (0.0, 3.30)])
    anello("pup_vasca", [(Z + 0.10, 3.35), (Z + 0.635, 3.35), (Z + 0.665, 3.32), (Z + 0.665, 3.09), (Z + 0.645, 3.05), (Z + 0.10, 3.05)])
    anello("pup_fondo", [(0.0, 3.07), (Z + 0.12, 3.07), (Z + 0.12, 0.0)][:2])
    dur(False)
    anello("pup_fondo", [(Z + 0.10, 3.048), (Z + 0.60, 3.048), (Z + 0.60, 3.06), (Z + 0.10, 3.06)])
    n = 27
    for k in range(n):                                                                        # giunti fra le lastre
        a = 2 * math.pi * (k + 0.42) / n - math.pi / 2
        c, t = math.cos(a), math.sin(a)
        for r0, r1, z0, z1 in ((3.342, 3.353, 0.235, 0.655), (3.075, 3.345, 0.660, 0.6665)):
            v = [(r * c - e * t, r * t + e * c, Z + z) for r in (r0, r1) for z in (z0, z1) for e in (-0.005, 0.005)]
            kit.add("ombra", v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    # le due targhe d'ottone davanti
    for x0, x1, z0, z1, righe in ((-0.225, 0.275, 0.445, 0.580, (("Lampada senza luce", 0.512, 0.056),)),
                                  (-0.125, 0.180, 0.275, 0.410, (("Gaetano Martinez", 0.362, 0.040), ("1892 - 1951", 0.308, 0.026)))):
        k = 7                                                                                  # la targa segue la curva del muro
        for i in range(k):
            a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
            da, db = math.sqrt(3.35 ** 2 - a * a), math.sqrt(3.35 ** 2 - b * b)
            for mat, m, sp in (("ombra", 0.0, 0.008), ("pup_ottone", 0.008, 0.012)):
                a2, b2 = (a + m * (i == 0), b - m * (i == k - 1))
                kit._extrude(mat, [kit.P(a2, Z + z0 + m, da - 0.03), kit.P(b2, Z + z0 + m, db - 0.03), kit.P(b2, Z + z1 - m, db - 0.03), kit.P(a2, Z + z1 - m, da - 0.03)],
                             [kit.P(a2, Z + z0 + m, da + sp), kit.P(b2, Z + z0 + m, db + sp), kit.P(b2, Z + z1 - m, db + sp), kit.P(a2, Z + z1 - m, da + sp)])
        for testo, zc, alto in righe:
            kit.inscription(testo, x0 + 0.045, x1 - 0.045, Z + zc, alto, 3.35 + 0.0145)

    # basamento
    dur(True)
    box("pup_sassi", -0.96, 0.98, Z, Z + 0.525, -0.36, 0.36)
    dur(False)
    q = []
    giro = 2 * (1.96 + 0.74)                                                                  # pietrine irregolari affogate nella malta, cinque corsi dal fondo
    for z, r0, passo, fuori in ((0.150, 0.076, 0.125, 0.034), (0.240, 0.072, 0.115, 0.028), (0.325, 0.066, 0.105, 0.020), (0.415, 0.056, 0.088, 0.016), (0.490, 0.046, 0.076, 0.004)):
        n = int(giro / passo)
        for i in range(n):
            t = (i + rng.uniform(-0.25, 0.25)) * giro / n % giro
            f = fuori + rng.uniform(-0.012, 0.014)
            if t < 1.96:
                x, d = -0.98 + t, 0.36 + f
            elif t < 2.70:
                x, d = 0.98 + f, 0.36 - (t - 1.96)
            elif t < 4.66:
                x, d = 0.98 - (t - 2.70), -0.36 - f
            else:
                x, d = -0.98 - f, -0.36 + (t - 4.66)
            if x > 0.55:                                                                      # sotto la lucerna sporge di più
                x, d = x + 0.05, d * 1.12
            q.append(("u", (x, z + rng.uniform(-0.016, 0.016), d), tuple(r0 * rng.uniform(0.75, 1.25) for _ in range(3))))
    scultura.posa("pup_sassi", scultura.scolpisci("pupa_sassi", q, 0.013, 5200, 1), 0, Z, 0)
    # lastra di bronzo e gradino della lucerna
    dur(True)
    box("pup_bronzo", -0.950, 0.600, Z + 0.530, Z + 0.665, -0.330, 0.330)
    dur(False)
    kit.slab("pup_bronzo", [(0.59, 0.28), (0.59, -0.36), (0.88, -0.36), (0.94, -0.32), (0.965, -0.24), (0.965, 0.28)], Z + 0.525, Z + 0.612)
    corpo, capelli, mani, appoggio, lucerna, volto = _pupa_bronzo()
    for pezzo in (corpo, _pupa_viso(), capelli, mani, appoggio, lucerna):
        scultura.posa("pup_bronzo", pezzo, 0, Z, 0)
    scultura.posa("pup_bronzo", volto, -0.790, Z + 0.690, -0.275)
    dur(True)
    kit.add = scultura._COLL["add"]                                                          # collisione della figura: due blocchi, non i dettagli
    for x0, x1, z0, z1 in ((-0.90, 0.10, 0.6, 1.10), (0.10, 0.95, 0.6, 1.60)):
        o = len(scultura._COLL["v"])
        scultura._COLL["v"] += [kit.P(x, Z + z, d) for d in (-0.28, 0.28) for z in (z0, z1) for x in (x0, x1)]
        scultura._COLL["f"] += [[i + o for i in f] for f in ([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])]

    # quattro ugelli d'acciaio e, fra l'uno e l'altro, i fari sott'acqua
    for x, d in PUPA_GETTI:
        lathe("cromo", x, d, 0.0, [(Z + 0.10, 0.030), (Z + 0.55, 0.026), (Z + 0.60, 0.026), (Z + 0.645, 0.033), (Z + 0.650, 0.026)], seg=10)
        lathe("cromo", x, d, 0.0, [(Z + 0.10, 0.085), (Z + 0.135, 0.085), (Z + 0.15, 0.03)], seg=10)
    for x, d in ((0.0, 2.25), (2.35, -0.1), (0.0, -2.35), (-2.35, -0.1)):
        lathe("cromo", x, d, 0.0, [(Z + 0.10, 0.10), (Z + 0.19, 0.10), (Z + 0.19, 0.082), (Z + 0.10, 0.082)], seg=12)
        lathe("fanale", x, d, 0.0, [(Z + 0.10, 0.083), (Z + 0.183, 0.083)], seg=12)

    for k, (e, nn, h) in enumerate(PUPA_PALME):
        x, y = loc(e, nn)
        palm(x, y, h, k)
        o = len(scultura._COLL["v"])                                                          # tronco: un prisma per la collisione
        scultura._COLL["v"] += [(x + 0.30 * math.cos(t), y + 0.30 * math.sin(t), z) for z in (0.0, 4.0) for t in (math.pi * j / 3 for j in range(6))]
        scultura._COLL["f"] += [[j + o, (j + 1) % 6 + o, 6 + (j + 1) % 6 + o, 6 + j + o] for j in range(6)]
    kit.add = scultura._COLL["add"]
    ob = kit.build("pupa")
    tolte = scultura.togli_nascoste(ob)
    print("facce nascoste tolte:", tolte)
    _pupa_patina(ob)
    scultura.vesti(ob, scultura.pietre_texture("pupa_", 1936, {
        "pup_bronzo": ("rumore", 256, 0.13, 0.0), "pup_vasca": ("colature", 256, 0.16, (0.62, 0.52, 0.40)), "pup_fondo": ("rumore", 128, 0.05, 0.0),
        "pup_sassi": ("rumore", 128, 0.28, 0.05), "pup_lastre": ("conci", 256, 8, 4, 0.06, 0.78, 0.06), "pup_tronco": ("squame", 128, 7, 8), "pup_cordolo": ("rumore", 128, 0.08, 0.03), "pup_erba": ("rumore", 256, 0.12, 0.10)}))
    scultura.collisioni_fine("galatina_pupa_collisioni")

    bench = kit.panchina()                                                                    # panchine ai due capi, fra la ringhiera e le aiuole
    for g in (32, -32, 148, 212):
        t = math.radians(g)
        kit.place(bench, 6.75 * math.cos(t), 6.75 * math.sin(t), Z, rot=math.atan2(-math.cos(t), math.sin(t)))


WHAT = {
    "galatina_piazza": piazza,
    "galatina_bar": lambda: shop("intonaco_giallo", "tenda_rossa", "BAR SPORT", True),
    "galatina_pasticceria": lambda: shop("intonaco_panna", "tenda_verde", "PASTICCERIA DE PAOLIS", False),
    "galatina_pupa": pupa,
}
name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
