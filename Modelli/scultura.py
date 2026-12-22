"""
Sculture e modanature per facciate ricche (chiese barocche, guglie, fontane, portali). Si usa insieme a kit.py.
Nato con San Domenico a Nardò (`nardo_san_domenico` in citta_salento.py), che è l'esempio completo.

  import scultura
  D = scultura.figure()                                   # catalogo pronto: si calcola una volta, circa 5 secondi
  scultura.posa("pietra", D["santo"], x, z, d, k=1.0)     # x lungo il muro, z base, d sporgenza; s=-1 specchia
  scultura.colonna("pietra", "pietra_scan", x, d, z0, h, r)
  scultura.cornicione("pietra", "tetto", "ombra", x0, x1, z, sporto=0.9, alto=1.1)
  ob = kit.build("id"); scultura.togli_nascoste(ob)       # sempre, prima di esportare

Catalogo di figure() (altezza a k = 1): palla, libro, mani (nudi seduti, 0,90), nudo (telamone a braccia alzate, 1,10),
erma (busto barbuto con le foglie, 1,33), piede (ricciolo sotto l'erma, 1,20), cherubino (con ali e festone, largo 1,05;
origine al centro del viso), angelo (disteso, origine sul bacino), stemma (cartoccio alto 1, origine al centro),
capitello (corinzio, 0,44, per un fusto di raggio 0,20), santo e santa (1,72), santo_lontano e santa_lontano (leggeri, per i tetti).
Una figura nuova si fa con scolpisci() e, per la testa, viso().
"""
import math
import os

import bmesh
import bpy
import numpy as np

import kit

_SCULTURE = {}      # nome: (vertici, facce), riempito da scolpisci()
_CATALOGO = {}


def scolpisci(nome, pezzi, voxel=0.016, tris=800, liscia=3):
    """Scultura morbida, come di creta: i pezzi si fondono in una pelle sola, si lisciano e si alleggeriscono a `tris` triangoli.
    pezzi = ("u", centro, raggi[, inclinazione]) uovo; ("c", p0, p1, r0, r1) braccio affusolato; ("b", centro, mezzi lati) blocco.
    Coordinate (x, z, d) con z = 0 alla base e d verso chi guarda. Rende (vertici, facce) e li ricorda per nome."""
    if nome in _SCULTURE:
        return _SCULTURE[nome]
    from mathutils import Matrix, Vector
    bm = bmesh.new()
    for t, *q in pezzi:
        if t == "u":
            (x, z, d), (rx, rz, rd), inc = q[0], q[1], (q[2] if len(q) > 2 else 0.0)
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((x, d, z)) @ Matrix.Rotation(inc, 4, "Y") @ Matrix.Diagonal((rx, rd, rz, 1)))
        elif t == "b":
            (x, z, d), (hx, hz, hd) = q
            bmesh.ops.create_cube(bm, size=2.0, matrix=Matrix.Translation((x, d, z)) @ Matrix.Diagonal((hx, hd, hz, 1)))
        else:
            p0, p1, r0, r1 = Vector((q[0][0], q[0][2], q[0][1])), Vector((q[1][0], q[1][2], q[1][1])), q[2], q[3]
            v = p1 - p0
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r0, radius2=r1, depth=v.length,
                                  matrix=Matrix.Translation((p0 + p1) / 2) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4())
            for p, rr in ((p0, r0), (p1, r1)):
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    f = ob.modifiers.new("fondi", "REMESH")
    f.mode, f.voxel_size = "VOXEL", voxel
    g = ob.modifiers.new("liscia", "SMOOTH")
    g.iterations, g.factor = liscia, 0.5
    bpy.context.view_layer.update()
    n = sum(len(p.vertices) - 2 for p in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    e = ob.modifiers.new("alleggerisci", "DECIMATE")
    e.ratio = min(1.0, tris / max(1, n))
    bpy.context.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    _SCULTURE[nome] = ([(v.co.x, v.co.z, v.co.y) for v in m2.vertices], [list(p.vertices) for p in m2.polygons])
    for o in (ob,):
        bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(m2)
    return _SCULTURE[nome]


def posa(mat, scultura, x, z, d, k=1.0, s=1, kz=None):
    """mette una scultura nel piano di facciata: k = scala, s = -1 la specchia."""
    v, f = scultura
    kz = kz or k
    kit.add(mat, [kit.P(x + s * k * a, z + kz * h, d + k * e) for a, h, e in v], f)


def viso(x, z, d, r, barba=0.0, capelli=1):
    """pezzi di una testa di raggio r: cranio, guance, naso, sopracciglia, capelli a ciocche, barba lunga `barba`."""
    q = [("u", (x, z, d), (r * 0.82, r * 1.05, r * 0.88)), ("u", (x, z - r * 0.35, d + r * 0.25), (r * 0.62, r * 0.6, r * 0.62)),
         ("c", (x, z + r * 0.15, d + r * 0.84), (x, z - r * 0.20, d + r * 0.97), r * 0.10, r * 0.15),
         ("c", (x - r * 0.45, z + r * 0.22, d + r * 0.72), (x + r * 0.45, z + r * 0.22, d + r * 0.72), r * 0.17, r * 0.17)]
    q += [("u", (x + n * r * 0.42, z - r * 0.28, d + r * 0.62), (r * 0.26, r * 0.24, r * 0.26)) for n in (-1, 1)]
    if capelli:
        for n in range(7):
            t = math.pi * n / 6
            q.append(("u", (x + r * 0.80 * math.cos(t), z + r * 0.18 + r * 0.80 * math.sin(t), d - r * 0.02), (r * 0.34, r * 0.34, r * 0.55)))
    if barba:
        for n in (-1, 0, 1):
            q.append(("c", (x + n * r * 0.42, z - r * 0.55, d + r * 0.55), (x + n * r * 0.16, z - r * 0.6 - barba, d + r * 0.6), r * 0.36, r * 0.14))
        for n in (-1, 1):
            q.append(("c", (x, z - r * 0.42, d + r * 0.92), (x + n * r * 0.5, z - r * 0.62, d + r * 0.72), r * 0.15, r * 0.08))
    return q


def figure():
    """catalogo delle sculture pronte (nomi e altezze in cima al file); la prima volta le scolpisce tutte, poi le ricorda."""
    D = _CATALOGO
    if D:
        return D
    for nome, cosa in (("palla", ("u", (0, 0.31, 0.25), (0.10, 0.10, 0.10))), ("libro", ("b", (0, 0.38, 0.25), (0.11, 0.085, 0.02))), ("mani", None)):
        q = [("u", (0, 0.14, -0.02), (0.15, 0.13, 0.13)), ("u", (0, 0.34, 0.0), (0.125, 0.19, 0.10)), ("u", (0, 0.50, 0.01), (0.15, 0.11, 0.10)),
             ("c", (0, 0.58, 0.02), (0, 0.68, 0.04), 0.055, 0.05)] + viso(0, 0.77, 0.05, 0.115)
        for l in (-1, 1):
            q += [("c", (l * 0.08, 0.15, 0.03), (l * 0.135, 0.33, 0.20), 0.085, 0.066), ("c", (l * 0.135, 0.33, 0.20), (l * 0.09, 0.06, 0.17), 0.062, 0.046),
                  ("c", (l * 0.09, 0.04, 0.16), (l * 0.10, 0.025, 0.27), 0.042, 0.036), ("c", (l * 0.155, 0.53, 0.0), (l * 0.205, 0.34, 0.07), 0.062, 0.05),
                  ("c", (l * 0.205, 0.34, 0.07), (l * 0.075, 0.29, 0.25), 0.05, 0.04)]
        D[nome] = scolpisci("seduto_" + nome, q + ([cosa] if cosa else []), 0.011, 1500, 2)
    q = [("u", (0, 0.50, 0.03), (0.13, 0.11, 0.105)), ("u", (0, 0.63, 0.05), (0.12, 0.13, 0.10)), ("u", (0, 0.77, 0.03), (0.145, 0.10, 0.09)),
         ("u", (0.0, 0.40, 0.12), (0.03, 0.05, 0.03))] + viso(0, 0.985, 0.06, 0.115)
    for l in (-1, 1):
        q += [("c", (l * 0.075, 0.46, 0.03), (l * 0.085, 0.25, 0.06), 0.088, 0.06), ("c", (l * 0.085, 0.25, 0.06), (l * 0.075, 0.05, 0.03), 0.058, 0.04),
              ("c", (l * 0.075, 0.03, 0.03), (l * 0.09, 0.02, 0.13), 0.042, 0.034), ("c", (l * 0.14, 0.80, 0.02), (l * 0.27, 0.90, 0.05), 0.056, 0.048),
              ("c", (l * 0.27, 0.90, 0.05), (l * 0.17, 1.10, 0.06), 0.046, 0.038)]
    D["nudo"] = scolpisci("nudo", q, 0.011, 1800, 2)
    # erma: testa barbuta col turbante, collana, spalle a voluta, tronco vestito di foglie d'acanto (alta 1.33)
    q = [("c", (0, 0.88, 0.0), (0, 0.16, 0.0), 0.15, 0.085), ("u", (0, 0.10, 0.02), (0.13, 0.07, 0.13)), ("u", (0, 1.285, 0.02), (0.155, 0.05, 0.15)),
         ("u", (0, 0.90, 0.02), (0.17, 0.09, 0.12))]
    q += viso(0, 1.13, 0.075, 0.135, 0.0, 0)
    for n in range(5):                                     # barba a ciocche, lunga in mezzo
        t = (n - 2) / 2.0
        q.append(("c", (0.085 * t, 1.055 - 0.015 * abs(t), 0.155 - 0.03 * abs(t)), (0.05 * t, 0.90 + 0.06 * abs(t), 0.175 - 0.03 * abs(t)), 0.034, 0.014))
    for l in (-1, 1):
        q += [("c", (0.0, 1.075, 0.205), (l * 0.075, 1.055, 0.165), 0.018, 0.010),                                   # baffi
              ("c", (l * 0.125, 1.20, 0.05), (l * 0.135, 1.00, 0.05), 0.035, 0.03),                                  # capelli ai lati
              ("c", (l * 0.175, 0.86, -0.04), (l * 0.175, 0.86, 0.09), 0.075, 0.07), ("c", (l * 0.175, 0.86, 0.09), (l * 0.175, 0.86, 0.13), 0.034, 0.03)]
    for z, w, lung, sp in ((0.80, 0.17, 0.26, 0.115), (0.58, 0.145, 0.24, 0.10), (0.37, 0.115, 0.20, 0.085)):          # tre giri di foglie sovrapposte
        for e in (-1, 0, 1):
            x = e * w * 0.72
            q += [("u", (x, z - lung * 0.35, sp - 0.045 * abs(e)), (w * 0.40, lung * 0.55, 0.035)), ("u", (x * 0.96, z - lung * 0.82, sp + 0.035 - 0.045 * abs(e)), (w * 0.27, 0.030, 0.030)),
                  ("c", (x, z, sp + 0.02 - 0.045 * abs(e)), (x * 0.96, z - lung * 0.8, sp + 0.04 - 0.045 * abs(e)), 0.014, 0.010)]
    D["erma"] = scolpisci("erma", q, 0.0095, 3200, 1)
    # piede dell'erma: ricciolo a terra, foglia che lo copre, listello con la voluta (alto 1.2)
    q = [("c", (-0.10, 0.13, 0.05), (0.10, 0.13, 0.05), 0.125, 0.125), ("c", (-0.145, 0.13, 0.05), (0.145, 0.13, 0.05), 0.05, 0.05), ("b", (0, 0.45, -0.02), (0.075, 0.30, 0.07)),
         ("b", (0, 0.90, -0.02), (0.105, 0.30, 0.08)), ("c", (-0.10, 0.62, 0.07), (0.10, 0.62, 0.07), 0.062, 0.062)]
    q += [("u", (x, 0.40, 0.075 - 0.15 * abs(x)), (0.045, 0.16, 0.035)) for x in (-0.065, 0.0, 0.065)] + [("u", (0, 0.265, 0.14), (0.10, 0.035, 0.05))]
    q += [("u", (x, 0.92, 0.075 - 0.15 * abs(x)), (0.045, 0.20, 0.03)) for x in (-0.06, 0.0, 0.06)] + [("u", (0, 0.735, 0.11), (0.09, 0.03, 0.04))]
    D["piede"] = scolpisci("piede", q, 0.012, 1000, 1)
    # cherubino con le ali aperte e il festone (largo 1.05)
    q = viso(0, 0.0, 0.10, 0.12)
    for l in (-1, 1):
        for x, z, rx, rz, inc in ((0.22, 0.05, 0.17, 0.085, -0.30), (0.36, 0.09, 0.17, 0.07, -0.25), (0.24, -0.04, 0.15, 0.06, 0.05), (0.33, -0.02, 0.13, 0.05, 0.10)):
            q.append(("u", (l * x, z, 0.03), (rx, rz, 0.045), l * inc))
    for n in range(13):                                    # festone di frutti da un'ala all'altra
        t = (n - 6) / 6.0
        q.append(("u", (0.44 * t, -0.30 + 0.24 * t * t, 0.03), (0.055, 0.055, 0.055)))
    D["cherubino"] = scolpisci("cherubino", q, 0.012, 1500, 1)
    # angelo disteso sull'arco (il lunettone sta alla sua destra): origine sul bacino
    q = [("u", (0, 0, 0), (0.15, 0.14, 0.13)), ("c", (0, 0, 0), (-0.15, 0.30, 0.03), 0.13, 0.125), ("c", (0.02, -0.02, 0), (0.17, -0.24, 0.07), 0.13, 0.08),
         ("c", (0.17, -0.24, 0.07), (0.10, -0.50, 0.05), 0.08, 0.05), ("c", (-0.02, -0.04, 0.05), (0.02, -0.34, 0.12), 0.11, 0.07),
         ("c", (-0.20, 0.36, 0.05), (-0.40, 0.42, 0.10), 0.055, 0.045), ("c", (-0.40, 0.42, 0.10), (-0.58, 0.38, 0.08), 0.045, 0.035),
         ("c", (-0.08, 0.36, 0.05), (0.08, 0.16, 0.14), 0.055, 0.04), ("c", (-0.17, 0.36, 0.04), (-0.19, 0.45, 0.05), 0.05, 0.045)] + viso(-0.20, 0.53, 0.07, 0.105)
    for ln, an in ((0.42, 1.05), (0.44, 0.75), (0.40, 0.45), (0.32, 0.15)):
        q.append(("c", (-0.06, 0.28, -0.04), (-0.06 + ln * math.cos(an), 0.28 + ln * math.sin(an), -0.05), 0.06, 0.035))
    D["angelo"] = scolpisci("angelo", q, 0.016, 1200)
    # stemma a cartoccio (alto 1, largo 0.8)
    q = [("u", (0, 0, 0.02), (0.27, 0.36, 0.10)), ("u", (0, 0.02, 0.10), (0.17, 0.23, 0.05)), ("b", (0, 0.44, 0.03), (0.16, 0.05, 0.05))]
    q += [("u", (x, 0.52, 0.04), (0.045, 0.07, 0.045)) for x in (-0.15, -0.05, 0.05, 0.15)]
    for l in (-1, 1):
        q += [("c", (l * 0.30, 0.34, 0.0), (l * 0.30, 0.34, 0.11), 0.085, 0.075), ("c", (l * 0.33, 0.26, 0.03), (l * 0.36, 0.02, 0.05), 0.05, 0.045),
              ("c", (l * 0.36, 0.02, 0.05), (l * 0.29, -0.20, 0.05), 0.045, 0.05), ("c", (l * 0.27, -0.28, 0.0), (l * 0.27, -0.28, 0.10), 0.08, 0.07), ("c", (l * 0.22, -0.36, 0.03), (0, -0.48, 0.04), 0.045, 0.05)]
    D["stemma"] = scolpisci("stemma", q, 0.017, 900, 2)
    # capitello corinzio: campana, due giri di foglie arricciate, volute, abaco (alto 0.44, raggio del fusto 0.2)
    q = [("c", (0, 0.02, 0), (0, 0.34, 0), 0.19, 0.23), ("b", (0, 0.41, 0), (0.26, 0.035, 0.26))]
    for z, rr, n, fase in ((0.10, 0.205, 8, 0.0), (0.23, 0.225, 8, math.pi / 8)):
        for e in range(n):
            t = 2 * math.pi * e / n + fase
            x, y = math.cos(t), math.sin(t)
            q += [("c", (x * rr, z - 0.07, y * rr), (x * (rr + 0.03), z + 0.06, y * (rr + 0.03)), 0.045, 0.04), ("u", (x * (rr + 0.07), z + 0.075, y * (rr + 0.07)), (0.042, 0.035, 0.042))]
    q += [("u", (x * 0.235, 0.345, y * 0.235), (0.065, 0.065, 0.065)) for x in (-1, 1) for y in (-1, 1)]
    D["capitello"] = scolpisci("capitello", q, 0.017, 750, 1)
    # i due santi delle nicchie (alti 1.72)
    for nome, velo in (("santo", 0), ("santa", 1)):
        q = [("b", (0, 0.04, 0), (0.27, 0.04, 0.2)), ("c", (0, 0.12, 0), (0.02, 0.95, 0), 0.24, 0.17), ("u", (0.02, 1.18, 0.0), (0.22, 0.17, 0.14)), ("c", (0.02, 1.30, 0.0), (0.02, 1.42, 0.03), 0.065, 0.06)]
        for e in range(9):                                 # pieghe della veste, un po' di traverso
            t = math.pi * (e + 0.2) / 8.4
            q.append(("c", (0.255 * math.cos(t), 0.10, 0.215 * math.sin(t)), (0.02 + 0.15 * math.cos(t + 0.25), 0.98, 0.13 * math.sin(t + 0.25)), 0.045, 0.025))
        q += [("c", (-0.20, 1.10, 0.10), (0.20, 0.62, 0.17), 0.05, 0.06), ("c", (-0.22, 1.00, 0.08), (0.18, 0.50, 0.19), 0.04, 0.05)]    # manto di traverso
        q += [("c", (-0.20, 1.24, 0.0), (-0.29, 0.95, 0.06), 0.085, 0.07), ("c", (-0.29, 0.95, 0.06), (-0.05, 1.02, 0.22), 0.068, 0.045),
              ("c", (0.23, 1.24, 0.0), (0.32, 0.96, 0.04), 0.085, 0.07), ("c", (0.32, 0.96, 0.04), (0.13, 0.86 + 0.26 * velo, 0.22), 0.065, 0.045)]
        q += viso(0.02, 1.55, 0.04, 0.125, 0.0 if velo else 0.08, 1)
        if velo:
            q += [("u", (0.02, 1.58, -0.03), (0.15, 0.17, 0.13))] + [("c", (0.02 + l * 0.12, 1.58, 0.0), (0.02 + l * 0.19, 1.12, 0.03), 0.055, 0.07) for l in (-1, 1)]
        else:
            q += [("b", (0.12, 0.88, 0.24), (0.075, 0.10, 0.03))]
        D[nome] = scolpisci(nome, q, 0.02, 1600, 2)
        D[nome + "_lontano"] = scolpisci(nome + "_lontano", q, 0.03, 420, 1)
    return D


def arco(mat, x, z, a, b, t, d0, d1, n=16, t1=math.pi):
    """come kit.arch_band ma in un pezzo solo, senza le facce tra un concio e l'altro."""
    v, giro = [], abs(t1 - 2 * math.pi) < 1e-6
    n = max(n, 20 if t1 < 4 else 28)
    for i in range(n if giro else n + 1):
        c, s = math.cos(t1 * i / n), math.sin(t1 * i / n)
        v += [kit.P(x + (a - q) * c, z + (b - q) * s, d) for q, d in ((0, d0), (0, d1), (t, d1), (t, d0))]
    f = []
    for i in range(n):
        p, q = 4 * i, 4 * ((i + 1) % n if giro else i + 1)
        f += [[p + k, q + k, q + (k + 1) % 4, p + (k + 1) % 4] for k in range(4)]
    if not giro:
        f += [[0, 1, 2, 3], [4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n]]
    kit.add(mat, v, f)


def allarga(poly, r):
    """poligono in pianta (antiorario) allargato di r verso fuori."""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        l1, l2 = math.dist(a, b), math.dist(b, c)
        n1, n2 = ((b[1] - a[1]) / l1, (a[0] - b[0]) / l1), ((c[1] - b[1]) / l2, (b[0] - c[0]) / l2)
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((b[0] + r * (n1[0] + n2[0]) / k, b[1] + r * (n1[1] + n2[1]) / k))
    return out


def colonna(mat, scanalato, x, d, z0, h, r, zoccolo=True, seg=16):
    """colonna corinzia alta h (dado e abaco compresi) con fusto di raggio r: toro, fusto rastremato, collarino, capitello
    scolpito. `scanalato` è il materiale del fusto (texture passata in righe(); se non c'è, lo stesso di `mat`)."""
    dado, k = (0.8 * r if zoccolo else 0.0), r * 0.88 / 0.20
    if zoccolo:
        kit.box(mat, x - 1.25 * r, x + 1.25 * r, z0, z0 + dado, d - 1.25 * r, d + 1.25 * r)
    z1, zc = z0 + dado, z0 + h - 0.44 * k
    kit.lathe(mat, x, d, z1, [(0.0, 1.20 * r), (0.10 * r, 1.26 * r), (0.24 * r, 1.20 * r), (0.32 * r, 1.08 * r), (0.45 * r, r)], seg=seg)
    f = zc - z1 - 0.55 * r
    kit.lathe(scanalato, x, d, z1 + 0.45 * r, [(0.0, r), (f * 0.4, 0.985 * r), (f, 0.88 * r)], seg=seg)
    kit.lathe(mat, x, d, zc - 0.12 * r, [(0.0, 0.88 * r), (0.06 * r, 0.98 * r), (0.12 * r, 0.88 * r)], seg=seg)
    posa(mat, figure()["capitello"], x, zc, d, k)


def cornicione(mat, scuro, ombra, x0, x1, z, sporto, alto, d=0.0, lati=(1, 1), passo=0.75, fregio=None):
    """cornicione di coronamento alto `alto` che finisce alla quota z e sporge di `sporto`: architrave, fregio, mensole alte,
    soffitto in ombra e lastra sottile scura in cima. Non è una soletta: la lastra è circa 1/6 dell'altezza.
    lati = 1 dove la cornice gira l'angolo, 0 dove continua."""
    l, r = lati
    a, b = z - alto, z - alto * 0.17                     # base dell'architrave, sotto la lastra
    m = a + (b - a) * 0.36

    def fascia(mt, z0, z1, s, dietro=0.4):
        kit.box(mt, x0 - s * l, x1 + s * r, z0, z1, d - dietro, d + s)

    fascia(mat, a, a + (m - a) * 0.45, 0.16 * sporto)
    fascia(mat, a + (m - a) * 0.45, m, 0.24 * sporto)
    fascia(fregio or mat, m, b, 0.20 * sporto)
    fascia(ombra, b - 0.04, b, 0.82 * sporto)
    fascia(mat, b, b + (z - b) * 0.38, 0.90 * sporto)
    fascia(scuro, b + (z - b) * 0.38, z, sporto)
    n = max(2, round((x1 - x0) / passo))
    w = 0.16 * (x1 - x0) / n * 1.6
    s0, s1, hh = 0.20 * sporto, 0.74 * sporto, b - 0.04 - m
    profilo = [(d, m), (d + s0 + 0.35 * (s1 - s0), m + 0.04 * hh), (d + s0 + 0.55 * (s1 - s0), m + 0.30 * hh),
               (d + s0 + 0.60 * (s1 - s0), m + 0.52 * hh), (d + s1, m + 0.70 * hh), (d + s1, b - 0.04), (d, b - 0.04)]
    for i in range(n):
        c = x0 + (i + 0.5) * (x1 - x0) / n
        kit.wedge(mat, c - w / 2, c + w / 2, profilo)


def righe(img, righe, buio):
    """scurisce strisce verticali regolari in una texture già fatta e la risalva."""
    w, h = img.size
    t = np.array(img.pixels[:]).reshape(h, w, 4)
    f = (np.arange(w) * righe / w) % 1.0
    k = np.where(f < 0.40, buio + (1 - buio) * np.abs(f - 0.20) / 0.20 * 0.5, 1.03)
    t[..., :3] = np.clip(t[..., :3] * k[None, :, None], 0, 1)
    img.pixels[:] = t.astype(np.float32).ravel()
    img.save()


def girali(nome, file, n=256):
    """fregio a girali fitti di foglie, in rilievo morbido: tanti riccioli di grandezze diverse che si ripetono senza giunte."""
    rng = np.random.default_rng(1743)
    yy, xx = np.mgrid[0:n, 0:n] / n
    h = np.zeros((n, n))

    def tocco(cx, cy, r, alto):
        dx, dy = np.abs(xx - cx % 1.0), np.abs(yy - cy % 1.0)
        d2 = np.minimum(dx, 1 - dx) ** 2 + np.minimum(dy, 1 - dy) ** 2
        np.maximum(h, alto * np.clip(1 - d2 / (r * r), 0, 1) ** 0.5, out=h)

    for i in range(4):
        for j in range(4):                                 # un girale per casella, a versi alterni
            cx, cy, s = (i + 0.5) / 4, (j + 0.5) / 4, 1 if (i + j) % 2 else -1
            for t in np.linspace(0, 1, 26):
                a, rr = s * (2.6 * math.pi * t) + math.pi * j, 0.115 * (1 - 0.82 * t)
                tocco(cx + rr * math.cos(a), cy + rr * math.sin(a), 0.017, 0.75)
            for q in range(5):                             # foglie che escono dal girale
                a = s * 1.25 * q + rng.uniform(-0.2, 0.2)
                for t in (0.10, 0.125, 0.145):
                    tocco(cx + t * math.cos(a), cy + t * math.sin(a), 0.030 - 0.10 * (t - 0.10), 0.95)
            tocco(cx, cy, 0.030, 1.0)
    luce = np.clip((h - np.roll(np.roll(h, 2, 0), -2, 1)) * 0.9, -0.35, 0.35)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (0.72 + 0.32 * h + 0.45 * luce + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", file)
    img.file_format = "PNG"
    img.save()
    return img


def togli_nascoste(ob, passo=0.35, raggi=22):
    """toglie le facce che nessuno può vedere (retro dei pezzi appoggiati al muro, solidi uno dentro l'altro, sotto terra):
    da punti sparsi su ogni faccia si lanciano raggi; se nessuno esce all'aperto la faccia non serve."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    albero = BVHTree.FromBMesh(bm)
    phi = math.pi * (3 - math.sqrt(5))
    sfera = [Vector((math.cos(phi * i) * math.sqrt(1 - z * z), math.sin(phi * i) * math.sqrt(1 - z * z), z))
             for i, z in ((i, 1 - 2 * (i + 0.5) / (2 * raggi)) for i in range(2 * raggi))]

    def aperta(f):
        n, c = f.normal, f.calc_center_median()
        v = [p.co for p in f.verts]
        punti = [c]
        for i in range(len(v)):
            a, b = v[i], v[(i + 1) % len(v)]
            k = min(14, max(1, int((a - b).length / passo)))
            m = min(8, max(1, int((c - a).length / passo)))
            for q in range(k + 1):
                e = a.lerp(b, q / k)
                punti += [c.lerp(e, 0.97 * (w + 1) / m) for w in range(m)]
        for p in punti:
            o = p + n * 0.002
            if o.z < 0.001:
                continue
            for d in sfera:
                if d.dot(n) > 0.05 and albero.ray_cast(o, d)[0] is None:
                    if d.z > -0.02 or o.z + d.z / max(1e-6, -d.z) * o.z >= -0.01:
                        return True
        return False

    via = [f for f in bm.faces if not aperta(f)]
    quante = len(via)
    bmesh.ops.delete(bm, geom=via, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return quante
