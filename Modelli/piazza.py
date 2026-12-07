"""
Piazza San Pietro, Piazza Alighieri e i luoghi intorno, con gli id di world.json:
galatina_piazza, galatina_bar (Bar Sport), galatina_pasticceria (Pasticceria De Paolis), galatina_cappella,
galatina_pupa (la "Lampada senza luce" nella fontana di Piazza Alighieri).
Lo script capisce cosa costruire dal nome del .blend aperto:

    blender -b --python Tools/blender_landmark.py -- crea galatina_bar          (una volta sola)
    blender -b Modelli/galatina_bar.blend --python Modelli/piazza.py
    blender -b Modelli/galatina_bar.blend --python Tools/blender_landmark.py -- esporta

Bar e pasticceria sono luoghi di fantasia: hanno l'ingombro del segnaposto del gioco (12 x 9 m, facciata 0,5 m
dietro il punto del luogo). La cappella è una ricostruzione verosimile, non presa da foto.
"""
import json
import random
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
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
    bench = kit.prop("modular_street_seating", 400, key="panchina", keep=lambda n: n in (
        "arm_rest_01", "arm_rest_02", "back_support_l", "back_support_r", "crossbar", "legs_double", "legs_single",
        "seat", "seat_back", "suspended_support_01"))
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


# ---- Cappella di San Paolo ----------------------------------------------------------
def cappella():
    kit.set_origin(0, 1.0)                                # facciata 1 m dietro il punto del luogo
    W, D, H = 3.6, 7.0, 7.0
    box("pietra", -W, W, 0, H, -D, 0)
    box("zoccolo", -W - 0.04, W + 0.04, 0, 0.9, -D - 0.04, 0.08)
    for i in range(2):                                    # due gradini
        box("pietra", -1.6 - 0.3 * (1 - i), 1.6 + 0.3 * (1 - i), 0, 0.15 * (i + 1), 0.0, 0.9 - 0.35 * i)
    for s in (-1, 1):                                     # lesene d'angolo
        box("pietra", s * 2.8, s * (W + 0.03), 0.9, 1.3, 0.0, 0.3)
        box("pietra", s * 2.9, s * W, 1.3, 4.9, 0.0, 0.22)
        box("pietra", s * 2.82, s * (W + 0.05), 4.9, 5.4, 0.0, 0.34)
    kit.entablature(-W, W, 6.3, 0.9)
    # frontone curvo con oculo, e campanile a vela con la campana
    prism("pietra", kit.arc_pts(0, H, W, 2.1), -0.8, 0.0)
    arch_band("pietra", 0, H, W + 0.15, 2.25, 0.35, 0.0, 0.4)
    box("pietra", -W - 0.1, W + 0.1, H - 0.12, H + 0.1, 0.0, 0.45)
    disc("pietra", 0, H + 0.95, 0.62, 0.0, 0.2)
    disc("grata", 0, H + 0.95, 0.44, 0.2, 0.22)
    for s in (-1, 1):
        box("pietra", s * 0.75, s * 0.45, H + 2.0, H + 3.3, -0.55, -0.1)
        lathe("pietra", s * (W - 0.3), -0.2, H + 0.1, [(0, 0.22), (0.25, 0.22), (0.3, 0.3), (0.55, 0.26), (0.95, 0.03)])
    arch_band("pietra", 0, H + 3.3, 0.75, 0.75, 0.3, -0.55, -0.1, 8)
    box("pietra", -0.75, 0.75, H + 1.9, H + 2.05, -0.6, -0.05)
    lathe("bronzo", 0, -0.32, H + 2.45, [(0, 0.3), (0.08, 0.27), (0.3, 0.17), (0.5, 0.13), (0.6, 0.05)], seg=10)
    tube("ferro", (0, H + 3.05, -0.32), (0, H + 3.5, -0.32), 0.02)
    box("ferro", -0.035, 0.035, H + 4.05, H + 5.0, -0.36, -0.29)                        # croce
    box("ferro", -0.3, 0.3, H + 4.6, H + 4.67, -0.36, -0.29)

    # portale con timpano spezzato, nicchia di S. Paolo, due finestrelle con la grata
    box("pietra", -1.15, 1.15, 0, 3.3, 0.0, 0.2)
    box("legno", -0.78, 0.78, 0.3, 3.0, 0.2, 0.23)
    for s in (-1, 1):
        box("pietra", s * 0.95, s * 1.3, 0.3, 3.05, 0.0, 0.34)
        pts = [(s * 1.45, 3.4), (s * 0.45, 3.4), (s * 0.45, 3.95), (s * 1.45, 3.55)]
        prism("pietra", pts[::-s], 0.05, 0.45)
        kit.spiral("pietra", s * 0.52, 3.9, 0.24, 0.45, 0.52, -s, 1.2, 0.08)
        x = s * 2.0
        box("pietra", x - 0.5, x + 0.5, 2.0, 3.4, 0.0, 0.14)
        box("grata", x - 0.33, x + 0.33, 2.2, 3.2, 0.14, 0.16)
    box("pietra", -1.5, 1.5, 3.05, 3.4, 0.0, 0.5)
    box("ombra", -0.5, 0.5, 3.75, 4.75, 0.0, 0.04)                                      # nicchia
    half_disc("ombra", 0, 4.75, 0.5, 0.0, 0.04)
    arch_band("pietra", 0, 4.75, 0.64, 0.64, 0.14, 0.0, 0.2, 8)
    for s in (-1, 1):
        box("pietra", s * 0.5, s * 0.64, 3.75, 4.75, 0.0, 0.2)
    box("pietra", -0.8, 0.8, 3.6, 3.75, 0.0, 0.4)
    kit.statue(0, 3.75, 0.2, 1.3, sword=True)
    kit.build("cappella")
    lantern = kit.prop("street_lamp_02", 250)
    for s in (-1, 1):
        kit.place(lantern, s * 2.0, 1.0 - 0.14 - 0.4, 3.7)


# ---- Lampada senza luce, "la Pupa" (Gaetano Martinez, 1928) in Piazza Alighieri -----------
# Bagnante mezza distesa su un manto che le fa da schienale, appoggiata al braccio destro, gambe piegate con la mano
# sinistra sul ginocchio, capelli corti anni '20; sotto il piede un volto (la tradizione ci vede il Duce).
# La lastra di bronzo poggia su un basamento di pietre a secco al centro di una vasca a due gradini, in un'aiuola
# chiusa da una ringhiera ad archetti, tra palme Washingtonia.
# Riferimenti (solo per guardare, non ridistribuiti): foto del Comune di Galatina (galatina.it, 2025),
# LeccePrima (2025), PaesiOnline; Wikimedia Commons "Piazza Galatina.jpg" (pubblico dominio).
def W(x, y, z):
    """coordinate del modello (x est, y nord se heading 0, z alto) nel piano di facciata di kit."""
    return (x, z, -y)


def palm(px, py, h, seed):
    """palma Washingtonia come quelle di Piazza Alighieri: tronco alto e sottile a squame, gonna di foglie secche
    che pendono, chioma tonda di ventagli divisi in lame che ricadono."""
    rng = random.Random(seed)
    lean = (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6))

    def axis(z):
        return px + lean[0] * (z / h) ** 2, py + lean[1] * (z / h) ** 2

    for i in range(10):                                  # tronco che si assottiglia appena
        z0, z1 = h * i / 10, h * (i + 1) / 10
        (x0, y0), (x1, y1) = axis(z0), axis(z1)
        tube("tronco", W(x0, y0, z0), W(x1, y1, z1), 0.3 - 0.09 * i / 10, 0.3 - 0.09 * (i + 1) / 10, 8)
    tx, ty = axis(h)

    def sheet(mat, quads):
        """quadrilateri a due facce (per lame e foglie secche, viste da sopra e da sotto)."""
        verts, faces = [], []
        for q in quads:
            o = len(verts)
            verts += q
            faces += [[o, o + 1, o + 2, o + 3], [o + 3, o + 2, o + 1, o]]
        kit.add(mat, verts, faces)

    # gonna: foglie secche appese sotto la chioma, fitte, che si allargano un po' in fondo
    dead = []
    for k in range(26):
        a = 2 * math.pi * (k + rng.uniform(-0.4, 0.4)) / 26
        ca, sa = math.cos(a), math.sin(a)
        top = h - rng.uniform(0.1, 0.4)
        ln = rng.uniform(1.6, 2.6)
        r0, r1 = 0.32, 0.32 + rng.uniform(0.25, 0.5)
        w0, w1 = 0.12, rng.uniform(0.22, 0.32)
        p0 = (tx + ca * r0, ty + sa * r0, top)
        p1 = (tx + ca * r1, ty + sa * r1, top - ln)
        dead.append([(p0[0] - sa * w0, p0[1] + ca * w0, p0[2]), (p0[0] + sa * w0, p0[1] - ca * w0, p0[2]),
                     (p1[0] + sa * w1, p1[1] - ca * w1, p1[2]), (p1[0] - sa * w1, p1[1] + ca * w1, p1[2])])
    sheet("foglie_secche", dead)
    lathe("foglie_secche", tx, -ty, h - 2.2, [(0.0, 0.3), (1.4, 0.42), (2.3, 0.45), (2.45, 0.0)], seg=8)

    # chioma: ventagli su piccioli che partono dalla cima, in tutte le direzioni e a varie altezze
    blades = []
    for k in range(16):
        a = 2 * math.pi * (k + rng.uniform(-0.35, 0.35)) / 16
        el = rng.uniform(-0.55, 0.85)                    # inclinazione: alcuni ventagli in su, altri che ricadono
        ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(el), math.sin(el)
        ln = rng.uniform(1.0, 1.5)
        cx, cy, cz = tx + ca * ce * ln, ty + sa * ce * ln, h + 0.25 + se * ln
        tube("tronco", W(tx, ty, h + 0.2), W(cx, cy, cz), 0.03, 0.022, 4)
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
                droop = -0.45 * t * t                     # le punte ricadono
                c = [(cx, cy, cz)[j] + dirx[j] * L * t + nrm[j] * pleat * t for j in range(3)]
                c[2] += droop
                side = [u[j] * math.cos(b) - d[j] * math.sin(b) for j in range(3)]
                pts.append(([c[j] - side[j] * w for j in range(3)], [c[j] + side[j] * w for j in range(3)]))
            for (l0, r0), (l1, r1) in zip(pts, pts[1:]):
                blades.append([tuple(l0), tuple(r0), tuple(r1), tuple(l1)])
    sheet("foglie", blades)


def pupa():
    kit.set_origin(0, 0)
    # vasca: due gradini larghi, bordo in pietra chiara, acqua e quattro getti intorno alla statua
    lathe("pietra", 0, 0, -0.2, [(0.0, 6.5), (0.32, 6.5), (0.32, 5.95), (0.46, 5.95), (0.46, 5.35), (0.95, 5.3),
                                 (1.0, 5.15), (1.0, 4.92), (0.0, 4.92)], seg=48)
    lathe("acqua", 0, 0, 0.0, [(0.0, 4.95), (0.62, 4.95)], seg=48)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = 2.9 * math.cos(a), 2.9 * math.sin(a)
        lathe("schiuma", x, -y, 0.6, [(0.0, 0.05), (0.6, 0.035), (1.3, 0.02), (1.45, 0.0)], seg=6)
        lathe("schiuma", x, -y, 0.6, [(0.0, 0.25), (0.05, 0.2), (0.08, 0.0)], seg=8)
    # aiuola d'erba con cordolo e ringhiera verde ad archetti
    lathe("zoccolo", 0, 0, -0.2, [(0.0, 8.55), (0.32, 8.55), (0.32, 8.35), (0.0, 8.35)], seg=48)
    lathe("prato", 0, 0, -0.2, [(0.0, 8.4), (0.28, 8.4), (0.33, 6.5), (0.0, 6.5)], seg=48)
    n = 90
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0, p1 = (8.4 * math.cos(a0), 8.4 * math.sin(a0)), (8.4 * math.cos(a1), 8.4 * math.sin(a1))
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        tube("persiana", W(p0[0], p0[1], 0.1), W(p0[0], p0[1], 0.42), 0.012, 0.012, 4)
        tube("persiana", W(p0[0], p0[1], 0.42), W(m[0], m[1], 0.52), 0.012, 0.012, 4)
        tube("persiana", W(m[0], m[1], 0.52), W(p1[0], p1[1], 0.42), 0.012, 0.012, 4)

    # basamento di pietre a secco (emerge dall'acqua), lastra di bronzo con la patina verde
    rng = random.Random(3)
    box("zoccolo", -0.98, 0.98, 0.0, 0.66, -0.48, 0.48)
    for i in range(44):
        t = i / 44
        per = 2 * (1.96 + 0.96)
        s = t * per
        if s < 1.96:
            x, y = -0.98 + s, -0.48
        elif s < 2.92:
            x, y = 0.98, -0.48 + (s - 1.96)
        elif s < 4.88:
            x, y = 0.98 - (s - 2.92), 0.48
        else:
            x, y = -0.98, 0.48 - (s - 4.88)
        for z in (0.6,):
            ball("zoccolo", x + rng.uniform(-0.04, 0.04), z, -y, rng.uniform(0.05, 0.075), 6)
    box("bronzo_patina", -0.92, 0.92, 0.66, 0.84, -0.42, 0.42)
    box("bronzo_patina", -0.95, 0.95, 0.66, 0.7, -0.45, 0.45)
    z0 = 0.84                                                                              # piano della lastra

    # manto: copre la lastra e dietro la schiena sale a fare da schienale, con le pieghe
    bumps = ((0.55, 0.26, 0.42, 0.26), (0.2, 0.28, 0.2, 0.3), (-0.2, 0.25, 0.1, 0.3), (0.05, 0.0, 0.07, 0.3))

    def drape(x, y):
        h = sum(a * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / (2 * s * s)) for bx, by, a, s in bumps)
        folds = (0.025 * math.sin(14.0 * x + 4.0 * y) + 0.015 * math.sin(23.0 * y - 6.0 * x)) * min(1.0, h * 6)
        edge = min(1.0, (0.4 - abs(y)) / 0.08, (0.9 - abs(x)) / 0.08)
        return z0 + 0.01 + (0.02 + h + folds) * max(0.0, edge)

    kit.heightfield("bronzo", -0.9, 0.9, -0.4, 0.4, 36, 18, drape, z0 - 0.02)

    # la figura (al vero, ~1,1 m da seduta): x lungo la lastra (gambe a -x, testa a +x), -y verso chi guarda
    J = {
        "bacino": (0.28, 0.04, z0 + 0.15, (0.2, 0.18)), "anca_s": (0.18, -0.08, z0 + 0.13, 0.13),
        "anca_d": (0.2, 0.15, z0 + 0.12, 0.13),
        "vita": (0.38, 0.03, z0 + 0.36, (0.15, 0.13)), "petto": (0.44, 0.0, z0 + 0.58, (0.18, 0.15)),
        "collo": (0.47, 0.0, z0 + 0.78, 0.055), "testa": (0.48, -0.01, z0 + 0.9, 0.09),
        "testa_su": (0.49, 0.0, z0 + 0.99, 0.085),
        "spalla_d": (0.6, 0.04, z0 + 0.7, 0.065), "gomito_d": (0.83, 0.06, z0 + 0.48, 0.05),
        "polso_d": (0.76, 0.12, z0 + 0.2, 0.038), "mano_d": (0.72, 0.14, z0 + 0.1, (0.055, 0.025)),
        "spalla_s": (0.3, -0.06, z0 + 0.7, 0.065), "gomito_s": (0.22, -0.26, z0 + 0.46, 0.05),
        "polso_s": (-0.05, -0.27, z0 + 0.5, 0.038), "mano_s": (-0.17, -0.25, z0 + 0.5, (0.055, 0.025)),
        "coscia_s": (0.0, -0.12, z0 + 0.32, 0.11), "ginocchio_s": (-0.2, -0.14, z0 + 0.5, 0.072),
        "polpaccio_s": (-0.38, -0.14, z0 + 0.3, 0.068), "caviglia_s": (-0.55, -0.14, z0 + 0.08, 0.04),
        "piede_s": (-0.7, -0.17, z0 + 0.06, (0.05, 0.03)),
        "coscia_d": (-0.05, 0.14, z0 + 0.18, 0.11), "ginocchio_d": (-0.3, 0.14, z0 + 0.3, 0.072),
        "polpaccio_d": (-0.48, 0.12, z0 + 0.18, 0.068), "caviglia_d": (-0.66, 0.1, z0 + 0.06, 0.04),
        "piede_d": (-0.82, 0.08, z0 + 0.04, (0.05, 0.03)),
    }
    bones = [("bacino", "anca_s"), ("bacino", "anca_d"), ("bacino", "vita"), ("vita", "petto"), ("petto", "collo"),
             ("collo", "testa"), ("testa", "testa_su"), ("petto", "spalla_s"), ("petto", "spalla_d")]
    for s in ("s", "d"):
        bones += [("spalla_" + s, "gomito_" + s), ("gomito_" + s, "polso_" + s), ("polso_" + s, "mano_" + s),
                  ("anca_" + s, "coscia_" + s), ("coscia_" + s, "ginocchio_" + s), ("ginocchio_" + s, "polpaccio_" + s),
                  ("polpaccio_" + s, "caviglia_" + s), ("caviglia_" + s, "piede_" + s)]
    kit.skin_body("bronzo", J, bones, "bacino", subdiv=2, ratio=0.5)

    hx, hy, hz = J["testa"][:3]
    ball("bronzo", hx + 0.02, hz + 0.05, -(hy + 0.02), 0.098, 12)                    # caschetto anni '20
    tube("bronzo", W(hx - 0.06, hy - 0.06, hz + 0.06), W(hx + 0.08, hy - 0.05, hz + 0.07), 0.014, 0.014, 5)  # fascia
    tube("bronzo", W(hx - 0.035, hy - 0.085, hz - 0.005), W(hx - 0.05, hy - 0.1, hz - 0.03), 0.013, 0.008, 6)  # naso
    px, py, pz = J["petto"][:3]
    for dx in (-0.065, 0.065):                                                       # seno, appena accennato
        ball("bronzo", px + dx, pz - 0.01, -(py - 0.085), 0.045, 10)
    # il volto sotto il piede sinistro, sul bordo della lastra
    vx, vy, vz = -0.72, -0.3, z0 + 0.02
    ball("bronzo", vx, vz, -vy, 0.09, 10)
    tube("bronzo", W(vx, vy - 0.08, vz + 0.0), W(vx, vy - 0.12, vz - 0.02), 0.02, 0.012, 6)

    # palme Washingtonia intorno all'aiuola, alte e sottili come quelle vere
    for k, (a, h) in enumerate(((15, 11.5), (70, 13.0), (125, 10.5), (200, 12.5), (255, 9.8), (320, 12.0))):
        r = 9.5 if k % 2 else 9.2
        palm(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), h, k)
    kit.build("pupa")

    bench = kit.prop("modular_street_seating", 400, key="panchina", keep=lambda n: n in (
        "arm_rest_01", "arm_rest_02", "back_support_l", "back_support_r", "crossbar", "legs_double", "legs_single",
        "seat", "seat_back", "suspended_support_01"))
    for a in (40, 160, 230, 290):                                                          # panchine fuori dalla ringhiera
        t = math.radians(a)
        kit.place(bench, 9.5 * math.cos(t), 9.5 * math.sin(t), rot=math.atan2(-math.cos(t), math.sin(t)))


WHAT = {
    "galatina_piazza": piazza,
    "galatina_bar": lambda: shop("intonaco_giallo", "tenda_rossa", "BAR SPORT", True),
    "galatina_pasticceria": lambda: shop("intonaco_panna", "tenda_verde", "PASTICCERIA DE PAOLIS", False),
    "galatina_cappella": cappella,
    "galatina_pupa": pupa,
}
name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
