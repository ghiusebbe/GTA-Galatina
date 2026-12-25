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
Catalogo di santi() (nato con la Chiesa Madre di Galatina; altri 6 secondi): immacolata, pietro (chiavi e libro), giuseppe (col Bambino),
orante, soldato (tunica corta e asta), palma, mano_alzata (tutti 1,72); putto_ala (seduto con le ali e il bastone, 0,95),
testina (testa con due ali, larga 0,85, origine al centro del viso), stemma_corona (scudo coronato, alto 1, origine al centro),
grappolo (mazzo di frutta e foglie, 1,5 x 1,4, origine al centro), pigna (vaso baccellato con la pigna, 3,15),
capitello_lesena (composito per lesena larga 1,6: alto 1,5, largo 2,4, sporge 0,45; origine in basso sul filo della lesena).
Catalogo di bestiario() (nato con Santa Croce a Lecce; una decina di secondi). Balconata, alti 1: telamone_su, telamone_lato, telamone_ginocchio,
turco, leone, pantera, orso, grifone, drago, ippogrifo; drago_fianco (sporge verso destra da uno spigolo). Capitelli per un fusto di raggio 0,32, larghi
1,45: capitello_figure (alto 1,05), capitello_aquila, capitello_foglie (alti 1,15); anello_foglie (a un terzo del fusto). Rilievi con l'origine al
centro: testina_piccola, fiore, alloro (leggeri, da ripetere in cerchio con posa(..., giro=)), girale, foglia_soffitto (con inc=pi/2 guarda in giù),
testa_fastigio, conchiglia, croce_fiorita; con l'origine in basso: leone_passante, vaso_fregio, sirena, angelo_cartiglio; acanto_angolo e
drago_angolo (pennacchi, angolo in 0,0). Statue da 1,72: fede, fortezza.
Una figura nuova si fa con scolpisci() e, per la testa, viso().
Gotico (nato con la Guglia di Soleto): cordone() (colonnine e archi tortili), punte() (file di punte di diamante).
Linee: nastro() (striscia rilevata lungo una linea), chiocciola() (voluta), curva() (linea morbida per i punti dati).
Piante mosse (nate col Duomo di Maglie): corsa() (modanatura che segue una pianta con risalti), scosta(), su_faccia() (lavora su una faccia storta);
vani di ogni forma: muro_forato(), anello() (mostra a gola attorno al vano), specchia() (contorno intero da mezzo).
Facciate curve (nate con San Matteo a Lecce): Filo (linea curva misurata in metri), volto() (gira il piano di lavoro), muro_curvo(), onda() (cornice che
sale e scende), sagoma() (cornice lungo archi e frontoni del prospetto), squame(), punte_curve(), fusto_strigilato(), mazzo() (vaso di fiori).
Interni: volta_stella() (volta leccese a stella).
"""
import math
import os

import bmesh
import bpy
import numpy as np

import kit

_SCULTURE = {}      # nome: (vertici, facce), riempito da scolpisci()
_CATALOGO = {}
_SANTI = {}
_BESTIARIO = {}


def scolpisci(nome, pezzi, voxel=0.016, tris=800, liscia=3):
    """Scultura morbida, come di creta: i pezzi si fondono in una pelle sola, si lisciano e si alleggeriscono a `tris` triangoli.
    pezzi = ("u", centro, raggi[, inclinazione]) uovo; ("c", p0, p1, r0, r1) braccio affusolato dalle punte tonde;
    ("t", p0, p1, r0, r1) lo stesso ma tagliato netto (vesti, dischi, vasi); ("b", centro, mezzi lati) blocco;
    ("m", vertici, facce) pezzo già pronto e chiuso (statue.filo: con centinaia di tratti è molto più svelto di tanti "c").
    Coordinate (x, z, d) con z = 0 alla base e d verso chi guarda. Rende (vertici, facce) e li ricorda per nome."""
    if nome in _SCULTURE:
        return _SCULTURE[nome]
    from mathutils import Matrix, Vector
    bm, pronti = bmesh.new(), [q[1:] for q in pezzi if q[0] == "m"]
    for t, *q in (q for q in pezzi if q[0] != "m"):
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
            for p, rr in ((p0, r0), (p1, r1)) if t == "c" else ():
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    if pronti:
        v, f = [tuple(q.co) for q in me.vertices], [tuple(q.vertices) for q in me.polygons]
        for vv, ff in pronti:
            k = len(v)
            v += [(x, d, z) for x, z, d in vv]
            f += [tuple(i + k for i in q) for q in ff]
        me.clear_geometry()
        me.from_pydata(v, [], f)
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


def leggera(nome, tris):
    """copia di una scultura già fatta, ridotta a circa `tris` triangoli: per le figure piccole o ripetute tante volte."""
    k = f"{nome}@{tris}"
    if k not in _SCULTURE:
        v, f = _SCULTURE[nome]
        me = bpy.data.meshes.new(k)
        me.from_pydata([(a, e, h) for a, h, e in v], [], f)
        ob = bpy.data.objects.new(k, me)
        bpy.context.scene.collection.objects.link(ob)
        m = ob.modifiers.new("alleggerisci", "DECIMATE")
        m.ratio = min(1.0, tris / sum(len(q) - 2 for q in f))
        bpy.context.view_layer.update()
        m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        _SCULTURE[k] = ([(q.co.x, q.co.z, q.co.y) for q in m2.vertices], [list(q.vertices) for q in m2.polygons])
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        bpy.data.meshes.remove(m2)
    return _SCULTURE[k]


def posa(mat, scultura, x, z, d, k=1.0, s=1, kz=None, giro=0.0, inc=0.0):
    """mette una scultura nel piano di facciata: k = scala, s = -1 la specchia; giro = rotazione nel piano (radianti, antioraria
    per chi guarda); inc = quanto si piega in avanti verso terra (pi/2 = guarda in giù, per i soffitti)."""
    v, f = scultura
    kz = kz or k
    cg, sg, ci, si = math.cos(giro), math.sin(giro), math.cos(inc), math.sin(inc)
    out = []
    for a, h, e in v:
        a, h, e = s * k * a, kz * h, k * e
        h, e = h * ci - e * si, h * si + e * ci
        out.append(kit.P(x + a * cg - h * sg, z + a * sg + h * cg, d + e))
    kit.add(mat, out, f)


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


def _ritto(gomiti, mani, viso_, extra=(), gonna=True, manto=1):
    """pezzi di una figura in piedi alta 1,72: gomiti e mani = ((x, z, d) di sinistra, di destra di chi guarda); gonna=False
    scopre le gambe; manto = verso in cui il mantello attraversa il petto (0 = niente mantello)."""
    q = [("b", (0, 0.035, 0), (0.27, 0.035, 0.20)), ("u", (0.02, 1.14, 0.0), (0.20, 0.20, 0.13)), ("u", (0.02, 1.265, -0.01), (0.225, 0.085, 0.11)), ("u", (0.02, 1.345, 0.0), (0.125, 0.065, 0.085)),
         ("c", (0.02, 1.32, 0.01), (0.02, 1.43, 0.03), 0.062, 0.058)]
    if gonna:
        q += [("t", (0, 0.05, 0), (0.02, 0.62, 0), 0.215, 0.185), ("t", (0.02, 0.60, 0), (0.02, 1.08, 0), 0.188, 0.140), ("u", (0.08, 0.60, 0.10), (0.085, 0.20, 0.085)),       # il ginocchio che spinge la veste
              ("u", (-0.10, 0.075, 0.19), (0.05, 0.035, 0.09)), ("u", (0.12, 0.075, 0.21), (0.05, 0.035, 0.09))]
        for e in range(11):                                # pieghe lunghe, disuguali, che si aprono verso terra
            t = math.pi * (e + 0.35) / 10.8
            k = 1.0 + 0.07 * math.sin(e * 2.4)
            q.append(("c", (0.250 * k * math.cos(t), 0.085, 0.235 * k * math.sin(t)), (0.02 + 0.15 * math.cos(t + 0.3), 0.92 + 0.06 * (e % 3), 0.135 * math.sin(t + 0.3)), 0.036 + 0.012 * (e % 2), 0.018))
    else:
        q += [("t", (0, 0.54, 0), (0.02, 1.04, 0), 0.215, 0.14)]
        q += [("c", (0.21 * math.cos(t), 0.55, 0.20 * math.sin(t)), (0.14 * math.cos(t), 0.96, 0.125 * math.sin(t)), 0.034, 0.02) for t in (math.pi * (e + 0.5) / 9 for e in range(9))]
        for l, a in ((-0.105, 0.02), (0.115, 0.07)):
            q += [("c", (l, 0.62, 0.02), (l * 1.05, 0.40, a), 0.085, 0.062), ("c", (l * 1.05, 0.40, a), (l * 1.1, 0.12, 0.02), 0.064, 0.042),
                  ("u", (l * 1.15, 0.09, 0.08), (0.05, 0.04, 0.105))]
        q += [("c", (0.17 * n, 0.10, -0.12), (0.17 * n, 1.25, -0.09), 0.06, 0.05) for n in (-1, 0, 1)]
    if manto:
        q += [("u", (0.02, 0.84, 0.075), (0.195, 0.36, 0.125)), ("u", (0.10 * manto, 0.62, 0.09), (0.13, 0.26, 0.11))]                    # la massa del mantello
        for a, b, r in ((1.20, 0.90, 0.030), (1.12, 0.74, 0.036), (0.98, 0.62, 0.028), (0.88, 0.43, 0.036), (0.70, 0.33, 0.026)):      # pieghe di traverso
            q += [("c", (-0.18 * manto, a, 0.06), (0.03 * manto, (a + b) / 2 - 0.05, 0.215), r * 0.55, r), ("c", (0.03 * manto, (a + b) / 2 - 0.05, 0.215), (0.215 * manto, b + 0.06, 0.09), r, r * 0.8)]
        q += [("c", (0.225 * manto + 0.03 * manto * n, 1.00 - 0.03 * n, 0.09 - 0.07 * n), (0.245 * manto + 0.03 * manto * n, 0.30 + 0.09 * n, 0.11 - 0.07 * n), 0.036, 0.044) for n in range(3)]   # e il lembo che cade
        q += [("c", (-0.185 * manto, 1.27, 0.03), (-0.05 * manto, 1.03, 0.14), 0.050, 0.034), ("c", (-0.12 * manto, 1.31, 0.05), (0.06 * manto, 1.10, 0.15), 0.036, 0.026)]
    for l, g, m in zip((-1, 1), gomiti, mani):
        q += [("c", (0.02 + l * 0.205, 1.24, 0.0), g, 0.075, 0.066), ("c", g, m, 0.066, 0.038), ("u", m, (0.040, 0.046, 0.040)),
              ("c", g, (g[0] * 0.93, g[1] - 0.17, g[2] - 0.02), 0.066, 0.050), ("c", tuple(0.55 * i + 0.45 * j for i, j in zip(g, m)), (g[0] * 0.88, g[1] - 0.13, g[2] + 0.05), 0.058, 0.044)]                                              # la manica che ricade
    return q + viso_ + list(extra)


def santi():
    """catalogo dei santi col loro attributo e degli ornamenti delle chiese (nomi e misure in cima al file)."""
    D = _SANTI
    if D:
        return D
    B, V = viso(0.02, 1.535, 0.045, 0.124, 0.10), viso(0.02, 1.535, 0.045, 0.120)
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.115, 1.54, -0.02), (0.02 + l * 0.165, 1.20, 0.02), 0.045, 0.055) for l in (-1, 1)]
    corona = [("u", (0.02 + 0.095 * math.cos(t), 1.695, 0.02 + 0.095 * math.sin(t)), (0.024, 0.045, 0.024)) for t in (math.pi * k / 4 for k in range(8))]
    luna = [("c", (0.36 * math.cos(a), 0.33 + 0.27 * math.sin(a), 0.10 + 0.13 * abs(math.sin(a))), (0.36 * math.cos(b), 0.33 + 0.27 * math.sin(b), 0.10 + 0.13 * abs(math.sin(b))), r0, r1)
            for a, b, r0, r1 in ((3.35, 3.85, 0.018, 0.045), (3.85, 4.40, 0.045, 0.062), (4.40, 5.02, 0.062, 0.062), (5.02, 5.57, 0.062, 0.045), (5.57, 6.07, 0.045, 0.018))]
    chiavi = [("c", (-0.25, 1.10, 0.23), (-0.27, 1.44, 0.21), 0.017, 0.017), ("b", (-0.225, 1.40, 0.21), (0.045, 0.030, 0.014)), ("u", (-0.245, 1.06, 0.23), (0.045, 0.045, 0.018))]
    bimbo = [("u", (0.25, 1.21, 0.12), (0.085, 0.12, 0.08)), ("u", (0.25, 1.10, 0.13), (0.09, 0.07, 0.09)), ("c", (0.21, 1.10, 0.17), (0.17, 0.96, 0.25), 0.042, 0.028),
             ("c", (0.30, 1.10, 0.17), (0.29, 0.94, 0.25), 0.042, 0.028), ("c", (0.19, 1.27, 0.14), (0.09, 1.34, 0.15), 0.032, 0.024), ("c", (0.32, 1.27, 0.12), (0.37, 1.16, 0.19), 0.032, 0.024)] + viso(0.255, 1.41, 0.13, 0.075)
    verga = [("c", (-0.30, 0.06, 0.20), (-0.29, 1.25, 0.18), 0.020, 0.018)] + [("u", (-0.29 + 0.05 * math.cos(t), 1.31 + 0.055 * math.sin(t), 0.18 + 0.02 * math.cos(3 * t)), (0.036, 0.036, 0.036)) for t in (math.pi * k / 3 for k in range(6))]
    palma = [("c", (0.29, 0.90, 0.21), (0.37, 1.50, 0.13), 0.020, 0.016), ("u", (0.345, 1.34, 0.155), (0.055, 0.27, 0.022), 0.13)]
    asta = [("c", (0.33, 0.05, 0.17), (0.30, 1.66, 0.12), 0.019, 0.017), ("u", (0.30, 1.68, 0.12), (0.035, 0.07, 0.02))]
    cappello = [("u", (0.02, 1.655, 0.0), (0.17, 0.028, 0.15)), ("u", (0.02, 1.69, -0.01), (0.095, 0.065, 0.09)), ("c", (0.09, 1.70, 0.0), (0.21, 1.76, -0.05), 0.030, 0.018)]
    libro = [("b", (0.27, 0.96, 0.17), (0.075, 0.115, 0.032))]
    giu = lambda l: (l * 0.29, 0.97, 0.05)
    for nome, pezzi in (
            ("immacolata", _ritto((giu(-1), giu(1)), ((-0.02, 1.17, 0.215), (0.05, 1.17, 0.215)), V + corona, velo + luna)),
            ("pietro", _ritto((giu(-1), giu(1)), ((-0.245, 1.14, 0.205), (0.23, 0.87, 0.18)), B, chiavi + libro, manto=-1)),
            ("giuseppe", _ritto((giu(-1), giu(1)), ((-0.275, 0.98, 0.195), (0.20, 1.02, 0.20)), B, bimbo + verga)),
            ("orante", _ritto((giu(-1), giu(1)), ((0.09, 1.12, 0.175), (-0.05, 1.04, 0.19)), V, velo)),
            ("soldato", _ritto(((-0.31, 0.99, 0.0), (0.32, 1.02, 0.05)), ((-0.24, 0.80, 0.14), (0.31, 1.06, 0.18)), viso(0.02, 1.535, 0.045, 0.120, 0.03), cappello + asta, gonna=False, manto=0)),
            ("palma", _ritto((giu(-1), giu(1)), ((-0.04, 1.06, 0.20), (0.30, 0.98, 0.21)), V, palma)),
            ("mano_alzata", _ritto(((-0.34, 1.12, 0.10), giu(1)), ((-0.33, 1.38, 0.17), (0.30, 0.98, 0.21)), B, palma, manto=-1))):
        D[nome] = scolpisci("ritto_" + nome, pezzi, 0.0105, 3400, 2)
    # angioletto seduto sulla voluta: una gamba piegata, il bastone in mano, le ali aperte
    q = [("u", (0, 0.13, -0.01), (0.14, 0.12, 0.12)), ("u", (-0.02, 0.33, 0.0), (0.115, 0.18, 0.095)), ("u", (-0.03, 0.49, 0.01), (0.14, 0.10, 0.09)), ("c", (-0.03, 0.56, 0.02), (-0.04, 0.66, 0.04), 0.05, 0.045),
         ("c", (-0.07, 0.13, 0.02), (-0.19, 0.17, 0.22), 0.082, 0.062), ("c", (-0.19, 0.17, 0.22), (-0.22, -0.12, 0.19), 0.060, 0.040), ("c", (-0.22, -0.13, 0.18), (-0.27, -0.16, 0.26), 0.038, 0.030),
         ("c", (0.07, 0.13, 0.03), (0.10, 0.12, 0.25), 0.082, 0.062), ("c", (0.10, 0.12, 0.25), (0.02, -0.14, 0.20), 0.060, 0.040), ("c", (0.02, -0.15, 0.19), (0.02, -0.18, 0.28), 0.038, 0.030),
         ("c", (-0.15, 0.52, 0.0), (-0.24, 0.34, 0.08), 0.055, 0.045), ("c", (-0.24, 0.34, 0.08), (-0.10, 0.25, 0.20), 0.044, 0.034), ("c", (0.10, 0.52, 0.0), (0.27, 0.50, 0.08), 0.055, 0.045),
         ("c", (0.27, 0.50, 0.08), (0.36, 0.68, 0.12), 0.044, 0.032), ("c", (0.26, 0.02, 0.14), (0.42, 0.98, 0.10), 0.017, 0.017), ("b", (0.41, 0.90, 0.10), (0.055, 0.014, 0.014)),
         ("c", (-0.12, 0.06, 0.10), (0.16, 0.10, 0.12), 0.06, 0.05)] + viso(-0.04, 0.76, 0.05, 0.112)
    for ln, an in ((0.40, 0.95), (0.42, 0.62), (0.36, 0.30), (0.28, 0.0)):
        q += [("c", (l * 0.05 - 0.02, 0.44, -0.06), (l * (0.05 + ln * math.cos(an)) - 0.02, 0.40 + ln * math.sin(an), -0.11), 0.055, 0.030) for l in (-1, 1)]
    D["putto_ala"] = scolpisci("putto_ala", q, 0.0115, 2200, 2)
    q = viso(0, 0.0, 0.10, 0.155)
    for l in (-1, 1):                                      # penne a ventaglio, più lunghe in alto
        for ln, an, r in ((0.40, 0.95, 0.050), (0.42, 0.70, 0.052), (0.39, 0.45, 0.050), (0.32, 0.18, 0.046), (0.22, -0.12, 0.040)):
            q.append(("c", (l * 0.08, -0.03, 0.03), (l * (0.08 + ln * math.cos(an)), 0.02 + ln * math.sin(an), 0.035), r * 0.8, r))
    D["testina"] = scolpisci("testina", q, 0.0115, 1100, 1)
    # stemma coronato: scudo ovale con le chiavi, cartocci arricciati, corona a punte
    ov = lambda t, a, b: (a * math.cos(t), 0.02 + b * math.sin(t))
    q = [("u", (0, 0.02, 0.0), (0.27, 0.31, 0.09)), ("u", (0, 0.0, 0.0), (0.37, 0.42, 0.055)), ("c", (-0.10, -0.12, 0.09), (0.11, 0.17, 0.085), 0.017, 0.017), ("c", (0.10, -0.12, 0.09), (-0.11, 0.17, 0.085), 0.017, 0.017),
         ("u", (-0.11, 0.17, 0.085), (0.04, 0.03, 0.02)), ("u", (0.11, 0.17, 0.085), (0.04, 0.03, 0.02)), ("u", (0, -0.17, 0.08), (0.05, 0.06, 0.025))]
    q += [("c", (*ov(a, 0.23, 0.27), 0.075), (*ov(a + math.pi / 9, 0.23, 0.27), 0.075), 0.024, 0.024) for a in (math.pi * k / 9 for k in range(18))]
    for l in (-1, 1):
        for x, z, r in ((0.31, 0.20, 0.075), (0.37, 0.03, 0.055), (0.33, -0.15, 0.08), (0.17, -0.33, 0.07), (0.17, 0.33, 0.05)):
            q += [("t", (l * x, z, -0.02), (l * x, z, 0.095), r, r * 0.9), ("t", (l * x, z, 0.09), (l * x, z, 0.125), r * 0.45, r * 0.38)]
        q += [("c", (l * 0.33, -0.15, 0.03), (l * 0.17, -0.33, 0.03), 0.04, 0.04), ("c", (l * 0.31, 0.20, 0.03), (l * 0.33, -0.15, 0.03), 0.035, 0.04), ("c", (l * 0.17, -0.38, 0.02), (0, -0.44, 0.03), 0.045, 0.05)]
    q += [("b", (0, 0.385, 0.05), (0.21, 0.028, 0.06))] + [("c", (x, 0.40, 0.06), (x * 1.18, 0.52, 0.07), 0.022, 0.026) for x in (-0.19, -0.115, -0.04, 0.04, 0.115, 0.19)]
    D["stemma_corona"] = scolpisci("stemma_corona", q, 0.0125, 2600, 1)
    rng = np.random.default_rng(1770)
    q = [("u", (0, 0, 0.0), (0.55, 0.42, 0.09))]
    for k in range(34):                                    # mazzo di frutta: palle di grandezze diverse, più grosse in mezzo
        t, rr = 2.399963 * k, math.sqrt((k + 0.5) / 34)
        r = 0.135 - 0.045 * rr + 0.02 * rng.uniform(-1, 1)
        q.append(("u", (0.62 * rr * math.cos(t), 0.50 * rr * math.sin(t), 0.13 * (1 - rr * rr) + 0.05), (r, r, r)))
    for k in range(9):
        t = 2 * math.pi * k / 9 + 0.2
        q.append(("u", (0.70 * math.cos(t), 0.58 * math.sin(t), 0.03), (0.15, 0.065, 0.03), -t))
    D["grappolo"] = scolpisci("grappolo", q, 0.022, 2000, 1)
    # pigna: piede, coppa baccellata, collare e corpo a scaglie
    q = [("t", (0, 0.0, 0), (0, 0.10, 0), 0.40, 0.40), ("t", (0, 0.08, 0), (0, 0.36, 0), 0.27, 0.22), ("t", (0, 0.34, 0), (0, 0.72, 0), 0.24, 0.45), ("t", (0, 0.72, 0), (0, 1.04, 0), 0.45, 0.40),
         ("t", (0, 1.02, 0), (0, 1.12, 0), 0.50, 0.50), ("t", (0, 1.12, 0), (0, 1.70, 0), 0.44, 0.40), ("t", (0, 1.70, 0), (0, 2.72, 0), 0.40, 0.10), ("c", (0, 2.72, 0), (0, 2.88, 0), 0.06, 0.10), ("u", (0, 3.00, 0), (0.10, 0.15, 0.10))]
    q += [("c", (0.25 * math.cos(t), 0.36, 0.25 * math.sin(t)), (0.46 * math.cos(t), 0.80, 0.46 * math.sin(t)), 0.035, 0.075) for t in (math.pi * k / 7 for k in range(14))]
    for j in range(8):
        z = 1.24 + 0.185 * j
        rr = 0.44 - 0.03 * j if j < 3 else 0.40 - 0.30 * (z - 1.70) / 1.02
        n = max(5, round(13 * rr / 0.44))
        q += [("u", (rr * math.cos(t), z, rr * math.sin(t)), (0.085, 0.10, 0.085)) for t in (2 * math.pi * (k + 0.5 * (j % 2)) / n for k in range(n))]
    D["pigna"] = scolpisci("pigna", q, 0.032, 2200, 1)
    # capitello composito di lesena: due giri di foglie, festone, volute agli angoli, conchiglia, abaco incurvato
    q = [("b", (0, 0.62, 0.0), (0.78, 0.60, 0.10)), ("b", (0, 0.05, 0.02), (0.82, 0.05, 0.14))]
    for z, alt, n, sp in ((0.12, 0.42, 5, 0.12), (0.46, 0.46, 6, 0.15)):
        for e in range(n):
            x = (e - (n - 1) / 2) * 1.56 / n
            q += [("u", (x, z + alt * 0.45, sp), (0.125, alt * 0.52, 0.055)), ("c", (x, z, sp + 0.03), (x, z + alt * 0.85, sp + 0.06), 0.022, 0.030),
                  ("c", (x - 0.085, z + alt * 0.94, sp + 0.13), (x + 0.085, z + alt * 0.94, sp + 0.13), 0.055, 0.055)]
    q += [("u", (x, 0.99 - 0.035 * math.cos(x * 9.0), 0.25), (0.072, 0.062, 0.072)) for x in (-0.66 + 0.132 * k for k in range(11))]
    for l in (-1, 1):
        q += [("t", (l * 0.93, 1.16, 0.0), (l * 0.93, 1.16, 0.35), 0.245, 0.235), ("t", (l * 0.93, 1.16, 0.34), (l * 0.93, 1.16, 0.41), 0.15, 0.13), ("t", (l * 0.93, 1.16, 0.40), (l * 0.93, 1.16, 0.45), 0.07, 0.05), ("c", (l * 0.93, 0.93, 0.18), (l * 0.86, 0.62, 0.14), 0.085, 0.045),
              ("t", (l * 0.32, 1.13, 0.05), (l * 0.32, 1.13, 0.35), 0.145, 0.14), ("t", (l * 0.32, 1.13, 0.34), (l * 0.32, 1.13, 0.41), 0.075, 0.06), ("c", (l * 0.92, 1.38, 0.22), (l * 0.34, 1.22, 0.22), 0.06, 0.05)]
    q += [("c", (0.10 * math.cos(t), 1.06, 0.28), (0.36 * math.cos(t), 1.08 + 0.40 * math.sin(t), 0.33), 0.022, 0.050) for t in (math.pi * (k + 0.5) / 8 for k in range(8))]
    q += [("b", (0, 1.44, 0.10), (1.05, 0.055, 0.20))] + [("b", (l * 1.06, 1.44, 0.18), (0.14, 0.055, 0.25)) for l in (-1, 1)]
    D["capitello_lesena"] = scolpisci("capitello_lesena", q, 0.021, 3600, 1)
    return D


def _penne(l, x, z, d, n, lung, a0, a1, r=0.05):
    """ala a ventaglio: n penne lunghe `lung` fra gli angoli a0 e a1 (radianti dall'orizzontale), dal lato l (-1, 1)."""
    q = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / max(1, n - 1)
        ln = lung * (0.72 + 0.28 * math.sin(math.pi * (i + 0.8) / (n + 0.6)))
        q.append(("c", (l * x, z, d), (l * (x + ln * math.cos(a)), z + ln * math.sin(a), d - 0.03), r * 1.15, r * 0.75))
    return q


def _squame(x, z, d, rx, rz, rd, giri, per_giro, r):
    """bozze a squama o ciuffo sulla metà davanti di un uovo: penne, pelo, criniere."""
    q = []
    for j in range(giri):
        b = -0.95 + 1.9 * (j + 0.5) / giri
        for i in range(per_giro):
            a = math.pi * (i + 0.5 * (j % 2) + 0.25) / per_giro
            cx, cz, cd = x + rx * math.cos(b) * math.cos(a), z + rz * math.sin(b), d + rd * math.cos(b) * math.sin(a)
            q.append(("c", (cx, cz + r, cd), (cx * 1.02 - 0.02 * x, cz - r * 1.1, cd + r * 0.25), r * 0.55, r * 0.8))
    return q


def _seduta(grosso=1.0):
    """corpo di bestia seduta di fronte: cosce, tronco, zampe davanti, piedi."""
    g = grosso
    q = [("u", (0, 0.20, -0.16), (0.20 * g, 0.20, 0.24)), ("c", (0, 0.26, -0.12), (0, 0.55, 0.08), 0.19 * g, 0.155 * g)]
    for l in (-1, 1):
        q += [("c", (l * 0.085 * g, 0.52, 0.13), (l * 0.085 * g, 0.24, 0.19), 0.070 * g, 0.052), ("c", (l * 0.085 * g, 0.24, 0.19), (l * 0.09 * g, 0.05, 0.19), 0.052, 0.048),
              ("u", (l * 0.09 * g, 0.035, 0.25), (0.058, 0.036, 0.080)), ("u", (l * 0.175 * g, 0.19, 0.0), (0.085, 0.16, 0.16)), ("u", (l * 0.195 * g, 0.04, 0.13), (0.055, 0.038, 0.10))]
        q += [("c", (l * 0.09 * g + 0.03 * n, 0.03, 0.27), (l * 0.09 * g + 0.032 * n, 0.018, 0.335), 0.018, 0.014) for n in (-1, 0, 1)]
    return q


def _zampe(z=0.26):
    """zampe d'uccello con gli artigli."""
    q = []
    for l in (-1, 1):
        q += [("c", (l * 0.09, z, 0.08), (l * 0.095, 0.05, 0.12), 0.062, 0.034)]
        q += [("c", (l * 0.095, 0.045, 0.12), (l * 0.095 + 0.06 * n, 0.016, 0.22 - 0.02 * abs(n)), 0.026, 0.014) for n in (-1, 0, 1)]
    return q


def _uomo(testa, petto, bacino, gomiti, mani, ginocchia, piedi, barba=0.0, capelli=1, extra=()):
    """telamone alto circa 1 in qualunque posa: punti (x, z, d); gomiti, mani, ginocchia, piedi = (sinistra, destra di chi guarda)."""
    q = [("c", bacino, petto, 0.135, 0.145), ("u", bacino, (0.150, 0.115, 0.135)), ("u", (petto[0], petto[1] + 0.03, petto[2]), (0.175, 0.105, 0.115)),
         ("c", petto, testa, 0.075, 0.062)]
    q += viso(testa[0], testa[1], testa[2], 0.098, barba, capelli)
    for l, g, m, gi, pi in zip((-1, 1), gomiti, mani, ginocchia, piedi):
        spalla = (petto[0] + l * 0.150, petto[1] + 0.055, petto[2])
        q += [("c", spalla, g, 0.062, 0.050), ("c", g, m, 0.048, 0.034), ("u", m, (0.044, 0.040, 0.044)),
              ("c", (bacino[0] + l * 0.075, bacino[1], bacino[2] + 0.02), gi, 0.092, 0.066), ("c", gi, pi, 0.062, 0.040), ("u", (pi[0], pi[1], pi[2] + 0.045), (0.042, 0.030, 0.080))]
    return q + list(extra)


def bestiario():
    """catalogo nato con Santa Croce a Lecce: telamoni e bestie della balconata, capitelli figurati, rilievi (nomi in cima al file)."""
    D = _BESTIARIO
    if D:
        return D
    V, FI = 0.0125, 1900
    manto = [("c", (0.15, 0.62, -0.08), (0.24, 0.06, -0.10), 0.045, 0.055), ("c", (0.06, 0.62, -0.12), (0.13, 0.05, -0.14), 0.06, 0.07), ("c", (-0.10, 0.60, -0.12), (-0.13, 0.05, -0.14), 0.06, 0.07)]
    panno = [("c", (-0.12, 0.27, 0.10), (0.14, 0.25, 0.12), 0.055, 0.055), ("c", (0.0, 0.26, 0.14), (0.02, 0.05, 0.17), 0.070, 0.085), ("c", (0.06, 0.24, 0.12), (0.10, 0.05, 0.15), 0.045, 0.060), ("c", (-0.06, 0.24, 0.12), (-0.05, 0.05, 0.15), 0.045, 0.060)]
    D["telamone_su"] = scolpisci("telamone_su", _uomo((-0.01, 0.80, 0.13), (0, 0.56, 0.02), (0, 0.24, 0.0), ((-0.27, 0.70, 0.10), (0.27, 0.70, 0.10)), ((-0.23, 0.95, 0.08), (0.23, 0.95, 0.08)),
                                                        ((-0.11, 0.38, 0.25), (0.14, 0.09, 0.22)), ((-0.12, 0.035, 0.20), (0.15, 0.05, -0.08)), 0.07, 1, panno + manto), V, FI, 1)
    D["telamone_lato"] = scolpisci("telamone_lato", _uomo((-0.13, 0.79, 0.16), (-0.03, 0.56, 0.05), (0.08, 0.24, -0.02), ((-0.32, 0.72, 0.12), (0.22, 0.42, 0.10)), ((-0.23, 0.93, 0.08), (0.06, 0.28, 0.26)),
                                                            ((-0.10, 0.34, 0.27), (0.24, 0.11, 0.20)), ((-0.13, 0.035, 0.18), (0.26, 0.05, -0.06)), 0.04, 1, panno + manto), V, FI, 1)
    cappuccio = [("u", (0, 0.83, 0.07), (0.125, 0.125, 0.115)), ("c", (-0.10, 0.74, 0.08), (-0.13, 0.60, 0.05), 0.05, 0.06), ("c", (0.10, 0.74, 0.08), (0.13, 0.60, 0.05), 0.05, 0.06)]
    D["telamone_ginocchio"] = scolpisci("telamone_ginocchio", _uomo((0, 0.78, 0.15), (0, 0.55, 0.04), (0, 0.22, 0.0), ((-0.27, 0.45, 0.07), (0.27, 0.47, 0.07)), ((-0.10, 0.25, 0.28), (0.13, 0.33, 0.30)),
                                                                      ((-0.13, 0.13, 0.25), (0.14, 0.31, 0.27)), ((-0.15, 0.05, -0.05), (0.14, 0.035, 0.22)), 0.06, 0, cappuccio + manto + panno[1:]), V, FI, 1)
    turbante = [("c", (0.10 * math.cos(a) , 0.90, 0.08 + 0.09 * math.sin(a)), (0.10 * math.cos(a + 0.9), 0.915, 0.08 + 0.09 * math.sin(a + 0.9)), 0.042, 0.042) for a in (0.9 * k for k in range(7))] + [("u", (0, 0.94, 0.08), (0.08, 0.05, 0.08))]
    gonna = [("t", (0, 0.02, 0.02), (0, 0.36, 0.02), 0.215, 0.135)] + [("c", (0.215 * math.cos(a), 0.03, 0.02 + 0.20 * math.sin(a)), (0.13 * math.cos(a), 0.35, 0.02 + 0.13 * math.sin(a)), 0.036, 0.018) for a in (math.pi * (k + 0.5) / 7 for k in range(7))]
    D["turco"] = scolpisci("turco", [p for p in _uomo((0, 0.80, 0.11), (0, 0.58, 0.02), (0, 0.32, 0.0), ((-0.28, 0.69, 0.10), (0.28, 0.69, 0.10)), ((-0.23, 0.95, 0.06), (0.23, 0.95, 0.06)),
                                                          ((-0.07, 0.2, 0.05), (0.07, 0.2, 0.05)), ((-0.07, 0.1, 0.05), (0.07, 0.1, 0.05)), 0.05, 0)] + turbante + gonna + manto, V, FI, 1)
    # bestie
    muso = lambda x, z, d, r, lm: [("u", (x, z, d), (r, r * 0.95, r)), ("u", (x, z - r * 0.35, d + r * 0.8), (r * 0.55, r * 0.42, r * lm)), ("u", (x, z - r * 0.18, d + r * (0.8 + lm * 0.85)), (r * 0.22, r * 0.14, r * 0.14))] + \
        [("u", (x + l * r * 0.45, z + r * 0.25, d + r * 0.80), (r * 0.26, r * 0.12, r * 0.18)) for l in (-1, 1)]
    q = _seduta(1.0) + [("u", (0, 0.66, 0.08), (0.20, 0.23, 0.17))] + muso(0, 0.83, 0.17, 0.115, 0.75) + _squame(0, 0.62, 0.08, 0.20, 0.30, 0.18, 6, 7, 0.042)
    q += [("u", (l * 0.105, 0.93, 0.12), (0.035, 0.045, 0.03)) for l in (-1, 1)]
    D["leone"] = scolpisci("leone", q, V, FI, 1)
    q = _seduta(0.85) + [("c", (0, 0.55, 0.08), (-0.03, 0.80, 0.14), 0.12, 0.088)] + muso(-0.03, 0.87, 0.20, 0.098, 0.8) + [("c", (-0.03 + l * 0.065, 0.93, 0.16), (-0.03 + l * 0.095, 1.00, 0.14), 0.034, 0.014) for l in (-1, 1)]
    q += [("c", (0.17, 0.05, -0.05), (0.27, 0.06, 0.08), 0.03, 0.03), ("c", (0.27, 0.06, 0.08), (0.24, 0.20, 0.10), 0.03, 0.024)]
    D["pantera"] = scolpisci("pantera", q, V, 1700, 1)
    q = _seduta(1.12) + [("c", (0, 0.52, 0.08), (0.02, 0.80, 0.14), 0.165, 0.105)] + muso(0.02, 0.87, 0.19, 0.105, 0.95) + [("u", (0.02 + l * 0.085, 0.955, 0.14), (0.034, 0.036, 0.024)) for l in (-1, 1)]
    q += _squame(0, 0.50, 0.03, 0.20, 0.34, 0.20, 6, 6, 0.050)
    D["orso"] = scolpisci("orso", q, V, FI, 1)

    def alato(testa):
        ali = [p for l in (-1, 1) for p in [("c", (l * 0.13, 0.55, 0.0), (l * 0.24, 0.78, -0.08), 0.075, 0.060)] + _penne(l, 0.22, 0.76, -0.10, 6, 0.66, -1.75, -1.18, 0.040)]
        return [("u", (0, 0.40, 0.03), (0.165, 0.235, 0.165)), ("c", (0, 0.30, -0.10), (0, 0.10, -0.22), 0.11, 0.07)] + _zampe() + ali + _squame(0, 0.42, 0.04, 0.165, 0.24, 0.165, 5, 6, 0.042) + testa
    q = [("c", (0, 0.55, 0.06), (0, 0.84, 0.09), 0.115, 0.075), ("u", (0, 0.88, 0.12), (0.080, 0.078, 0.095)), ("c", (0, 0.88, 0.19), (0, 0.85, 0.28), 0.046, 0.030), ("c", (0, 0.85, 0.28), (0, 0.79, 0.29), 0.028, 0.012)]
    q += [("u", (l * 0.05, 0.915, 0.18), (0.026, 0.016, 0.03)) for l in (-1, 1)] + [("c", (0, 0.95, 0.09 - 0.05 * n), (0, 0.99 - 0.05 * n, 0.05 - 0.06 * n), 0.028, 0.014) for n in range(3)]
    D["grifone"] = scolpisci("grifone", alato(q), V, 1700, 1)
    q = [("c", (0, 0.55, 0.06), (0.0, 0.80, 0.07), 0.125, 0.095), ("u", (0.02, 0.88, 0.11), (0.105, 0.095, 0.115)), ("c", (0.03, 0.89, 0.20), (0.07, 0.88, 0.36), 0.062, 0.040), ("c", (0.03, 0.80, 0.17), (0.07, 0.755, 0.31), 0.044, 0.028),
         ("u", (0.075, 0.915, 0.36), (0.035, 0.024, 0.024)), ("c", (0.05, 0.82, 0.22), (0.075, 0.81, 0.33), 0.020, 0.012)]
    q += [("u", (0.02 + l * 0.06, 0.935, 0.19), (0.032, 0.020, 0.034)) for l in (-1, 1)] + [("c", (0.02 + l * 0.085, 0.93, 0.08), (0.02 + l * 0.14, 1.00, 0.02), 0.030, 0.012) for l in (-1, 1)]
    q += [("u", (0, 0.60 + 0.06 * n, 0.175 - 0.015 * n), (0.085 - 0.008 * n, 0.020, 0.035)) for n in range(4)]
    D["drago"] = scolpisci("drago", alato(q), V, 1700, 1)
    q = [("c", (0, 0.52, 0.05), (0.02, 0.84, 0.05), 0.135, 0.095), ("c", (0.02, 0.89, 0.10), (-0.05, 0.71, 0.31), 0.085, 0.050), ("u", (-0.055, 0.695, 0.325), (0.050, 0.042, 0.042)), ("c", (0.0, 0.80, 0.09), (-0.03, 0.72, 0.22), 0.060, 0.042)]
    q += [("c", (0.02 + l * 0.05, 0.95, 0.08), (0.02 + l * 0.065, 1.04, 0.07), 0.026, 0.011) for l in (-1, 1)] + [("c", (0.06 + 0.012 * n, 0.94 - 0.09 * n, 0.03), (0.13 + 0.01 * n, 0.86 - 0.09 * n, 0.04), 0.034, 0.018) for n in range(5)]
    D["ippogrifo"] = scolpisci("ippogrifo", alato(q), V, 1700, 1)
    # drago che sporge dal fianco dell'ordine alto: origine sullo spigolo, guarda verso destra (alto 1.5, sporge 0.85)
    q = [("c", (0.0, 0.0, 0.0), (0.16, 0.45, 0.02), 0.13, 0.19), ("c", (0.16, 0.45, 0.02), (0.30, 0.85, 0.04), 0.19, 0.15), ("u", (0.38, 0.98, 0.05), (0.18, 0.15, 0.15)), ("c", (0.48, 1.02, 0.05), (0.74, 0.98, 0.05), 0.105, 0.075),
         ("c", (0.44, 0.88, 0.05), (0.68, 0.78, 0.05), 0.075, 0.050), ("c", (0.28, 1.10, 0.05), (0.16, 1.24, 0.03), 0.07, 0.035), ("u", (0.48, 1.09, 0.13), (0.05, 0.035, 0.04))]
    q += [("c", (0.20, 0.70, 0.08), (0.20 - 0.10 * n - 0.02, 0.02 + 0.10 * n, 0.12), 0.07, 0.045) for n in range(5)]
    D["drago_fianco"] = scolpisci("drago_fianco", q, 0.022, 1300, 1)
    # capitelli figurati (misure vere: fusto di raggio 0.32, alti 1.05, larghi 1.45): campana, foglie, figure; l'abaco è a parte
    corona = lambda zz: [p for z, rr, n, f, a in zz for e in range(n) for t in [2 * math.pi * e / n + f] for p in
                         (("c", (rr * math.cos(t), z - 0.14 * a, rr * math.sin(t)), ((rr + 0.04) * math.cos(t), z + 0.10 * a, (rr + 0.04) * math.sin(t)), 0.085 * a, 0.075 * a),
                          ("u", ((rr + 0.12 * a) * math.cos(t), z + 0.13 * a, (rr + 0.12 * a) * math.sin(t)), (0.075 * a, 0.055 * a, 0.075 * a)))]
    volute = lambda x, z, d, r: [("t", (l * x, z, d - 0.12), (l * x, z, d + 0.02), r, r * 0.95) for l in (-1, 1)] + [("t", (l * x, z, d), (l * x, z, d + 0.07), r * 0.5, r * 0.4) for l in (-1, 1)]
    campana = [("t", (0, 0.0, 0), (0, 0.55, 0), 0.32, 0.36), ("t", (0, 0.50, 0), (0, 0.98, 0), 0.36, 0.46)]
    busto = [("u", (0, 0.50, 0.40), (0.13, 0.17, 0.12)), ("u", (0, 0.64, 0.42), (0.165, 0.10, 0.10))] + viso(0, 0.83, 0.47, 0.105)
    for l in (-1, 1):
        busto += [("c", (l * 0.14, 0.66, 0.42), (l * 0.32, 0.58, 0.46), 0.055, 0.045), ("c", (l * 0.32, 0.58, 0.46), (l * 0.44, 0.74, 0.44), 0.045, 0.040),
                  ("u", (l * 0.50, 0.55, 0.34), (0.13, 0.16, 0.13)), ("u", (l * 0.50, 0.76, 0.36), (0.085, 0.095, 0.085)), ("u", (l * 0.42, 0.40, 0.20), (0.12, 0.14, 0.14))]
    D["capitello_figure"] = scolpisci("capitello_figure", campana + corona(((0.18, 0.345, 9, 0.17, 1.0),)) + busto + volute(0.53, 0.72, 0.43, 0.13), 0.020, 2000, 1)
    aquila = [("u", (0, 0.66, 0.44), (0.13, 0.20, 0.12)), ("c", (0, 0.80, 0.46), (0.02, 1.02, 0.50), 0.075, 0.055), ("u", (0.0, 1.06, 0.53), (0.065, 0.055, 0.075)), ("c", (-0.03, 1.05, 0.57), (-0.09, 0.99, 0.60), 0.030, 0.012)]
    aquila += [p for l in (-1, 1) for p in _penne(l, 0.10, 0.66, 0.42, 6, 0.62, 0.12, 0.78, 0.042)]
    rng = np.random.default_rng(1646)
    uva = [("u", (l * (0.50 + 0.10 * rng.uniform(-1, 1)), 0.66 - 0.05 * k + 0.02 * rng.uniform(-1, 1), 0.38 + 0.07 * rng.uniform(-1, 1)), (0.062, 0.062, 0.062)) for l in (-1, 1) for k in range(8)]
    uva += [("u", (0.11 * rng.uniform(-1, 1), 0.52 - 0.032 * k, 0.44 + 0.03 * rng.uniform(-1, 1)), (0.055, 0.055, 0.055)) for k in range(9)]
    D["capitello_aquila"] = scolpisci("capitello_aquila", campana + corona(((0.18, 0.345, 9, 0.17, 1.0),)) + aquila + uva, 0.020, 2200, 1)
    D["capitello_foglie"] = scolpisci("capitello_foglie", campana + [("t", (0, 0.95, 0), (0, 1.12, 0), 0.44, 0.44)] + corona(((0.16, 0.345, 10, 0.0, 0.9), (0.42, 0.40, 8, 0.39, 1.25), (0.80, 0.50, 6, 0.52, 1.5))), 0.022, 1900, 1)
    # anello a foglie a un terzo della colonna (raggio del fusto 0.29, alto 0.72, origine in basso)
    q = [("t", (0, 0.22, 0), (0, 0.40, 0), 0.34, 0.38)]
    for e in range(12):
        t = 2 * math.pi * e / 12
        a = 0.62 + 0.13 * (e % 2)
        q += [("c", (0.35 * math.cos(t), 0.34, 0.35 * math.sin(t)), (0.42 * math.cos(t + 0.08), a, 0.42 * math.sin(t + 0.08)), 0.080, 0.032), ("u", (0.41 * math.cos(t + 0.26), 0.20 + 0.07 * (e % 2), 0.41 * math.sin(t + 0.26)), (0.095, 0.095, 0.095))]
    D["anello_foglie"] = scolpisci("anello_foglie", q, 0.021, 900, 1)
    # rilievi del rosone e dei fregi: origine al centro, dorso a d = 0
    q = viso(0, 0.0, 0.08, 0.10, 0.0, 1) + [("c", (l * 0.06, -0.02, 0.03), (l * (0.06 + 0.21 * math.cos(a)), 0.21 * math.sin(a), 0.03), 0.035, 0.032) for l in (-1, 1) for a in (0.75, 0.3, -0.2)]
    D["testina_piccola"] = scolpisci("testina_piccola", q, 0.015, 170, 1)
    q = [("u", (0.115 * math.cos(t), 0.115 * math.sin(t), 0.05), (0.095, 0.070, 0.040), -t) for t in (2 * math.pi * k / 6 for k in range(6))] + [("u", (0, 0, 0.09), (0.048, 0.048, 0.05))]
    D["fiore"] = scolpisci("fiore", q, 0.014, 84, 1)
    q = [("u", (0.0, l * 0.085, 0.05), (0.145, 0.052, 0.045), l * 0.42) for l in (-1, 1)] + [("u", (0.02, 0.0, 0.085), (0.13, 0.050, 0.055)), ("u", (-0.13, 0.05, 0.09), (0.05, 0.05, 0.05))]
    D["alloro"] = scolpisci("alloro", q, 0.018, 52, 1)
    spirale = lambda cx, cz, r, s, n, r0, f=0.0: [("c", (cx + r * (1 - 0.8 * i / n) * math.cos(f + s * 4.6 * i / n), cz + r * (1 - 0.8 * i / n) * math.sin(f + s * 4.6 * i / n), 0.05),
                                                   (cx + r * (1 - 0.8 * (i + 1) / n) * math.cos(f + s * 4.6 * (i + 1) / n), cz + r * (1 - 0.8 * (i + 1) / n) * math.sin(f + s * 4.6 * (i + 1) / n), 0.05), r0, r0 * 0.9) for i in range(n)]
    foglia = lambda x, z, a, ln, r: [("c", (x, z, 0.045), (x + ln * math.cos(a), z + ln * math.sin(a), 0.06), r * 0.7, r), ("u", (x + ln * math.cos(a), z + ln * math.sin(a), 0.08), (r * 1.1, r * 1.1, r * 0.9))]
    q = spirale(0, 0, 0.27, 1, 9, 0.034, -2.6) + [("u", (0.02, 0.0, 0.08), (0.075, 0.075, 0.06))]
    for k in range(7):
        t, rr = -2.6 + 0.62 * k, 0.27 * (1 - 0.8 * 0.62 * k / 4.6)
        q += foglia(rr * math.cos(t), rr * math.sin(t), t + 0.6, 0.11, 0.046)
    D["girale"] = scolpisci("girale", q, 0.016, 240, 1)
    q = [("c", (-0.20, 0.30, 0.09), (0.15, 0.34, 0.10), 0.095, 0.115), ("u", (0.24, 0.45, 0.13), (0.125, 0.14, 0.09)), ("u", (0.30, 0.46, 0.20), (0.075, 0.08, 0.07)), ("u", (0.37, 0.43, 0.21), (0.05, 0.04, 0.05)),
         ("c", (-0.26, 0.34, 0.07), (-0.38, 0.46, 0.05), 0.028, 0.022), ("c", (-0.38, 0.46, 0.05), (-0.33, 0.58, 0.05), 0.022, 0.034)]
    q += [("c", (x, 0.27, 0.09 + e), (x + 0.03, 0.03, 0.08 + e), 0.058, 0.036) for x, e in ((-0.23, 0.0), (-0.12, 0.03), (0.10, 0.03), (0.20, 0.0))]
    D["leone_passante"] = scolpisci("leone_passante", q, 0.015, 620, 1)
    q = [("t", (0, 0.0, 0.08), (0, 0.05, 0.08), 0.16, 0.13), ("t", (0, 0.05, 0.08), (0, 0.14, 0.08), 0.055, 0.055), ("t", (0, 0.13, 0.08), (0, 0.30, 0.08), 0.09, 0.22), ("t", (0, 0.30, 0.08), (0, 0.36, 0.08), 0.24, 0.24), ("t", (0, 0.36, 0.08), (0, 0.46, 0.08), 0.10, 0.08), ("t", (0, 0.46, 0.08), (0, 0.55, 0.08), 0.15, 0.17)]
    q += [("c", (l * 0.10, 0.44, 0.08), (l * 0.25, 0.50, 0.08), 0.022, 0.022) for l in (-1, 1)] + [("c", (l * 0.25, 0.50, 0.08), (l * 0.22, 0.34, 0.08), 0.022, 0.022) for l in (-1, 1)]
    D["vaso_fregio"] = scolpisci("vaso_fregio", q, 0.015, 420, 1)
    # sirena distesa: guarda a destra, braccio teso al vaso, coda arricciata a sinistra (larga 1.1, alta 0.6)
    q = [("c", (0.0, 0.14, 0.10), (0.05, 0.36, 0.10), 0.10, 0.095), ("c", (0.05, 0.36, 0.10), (0.07, 0.44, 0.11), 0.05, 0.05), ("c", (0.10, 0.38, 0.12), (0.26, 0.44, 0.12), 0.040, 0.034), ("c", (0.26, 0.44, 0.12), (0.40, 0.52, 0.10), 0.034, 0.028),
         ("c", (0.0, 0.36, 0.11), (-0.12, 0.24, 0.13), 0.040, 0.032), ("c", (-0.02, 0.12, 0.10), (-0.22, 0.09, 0.10), 0.11, 0.085), ("c", (-0.22, 0.09, 0.10), (-0.42, 0.12, 0.08), 0.085, 0.060),
         ("c", (-0.42, 0.12, 0.08), (-0.54, 0.28, 0.07), 0.060, 0.044), ("c", (-0.54, 0.28, 0.07), (-0.44, 0.42, 0.07), 0.044, 0.035), ("c", (-0.44, 0.42, 0.07), (-0.34, 0.34, 0.08), 0.035, 0.05)] + viso(0.085, 0.52, 0.12, 0.075)
    D["sirena"] = scolpisci("sirena", q, 0.0135, 820, 1)
    # angelo che regge il cartiglio: si vedono testa, ali e gambe (alto 0.72; il cartiglio passa a 0.18-0.42)
    q = viso(0, 0.60, 0.10, 0.075) + [("u", (0, 0.44, 0.06), (0.10, 0.09, 0.07)), ("c", (0, 0.42, 0.05), (0, 0.22, 0.05), 0.09, 0.09)]
    for l in (-1, 1):
        q += _penne(l, 0.05, 0.47, 0.03, 4, 0.34, -0.12, 0.55, 0.030) + [("c", (l * 0.05, 0.20, 0.08), (l * 0.07 - 0.03, 0.02, 0.08), 0.052, 0.034), ("u", (l * 0.07 - 0.03 + l * 0.03, 0.012, 0.10), (0.052, 0.022, 0.035))]
    D["angelo_cartiglio"] = scolpisci("angelo_cartiglio", q, 0.0135, 440, 1)
    # rosone di foglie dei soffitti (largo 1.2, origine al centro)
    q = [("u", (0, 0, 0.05), (0.13, 0.13, 0.07))] + [("u", (0.25 * math.cos(t), 0.25 * math.sin(t), 0.03), (0.24, 0.125, 0.035), -t) for t in (2 * math.pi * k / 8 for k in range(8))] + [("t", (0, 0, 0.0), (0, 0, 0.03), 0.40, 0.40)]
    q += [("c", (0.42 * math.cos(t), 0.42 * math.sin(t), 0.03), (0.55 * math.cos(t), 0.55 * math.sin(t), 0.055), 0.115, 0.070) for t in (2 * math.pi * k / 12 for k in range(12))]
    D["foglia_soffitto"] = scolpisci("foglia_soffitto", q, 0.024, 320, 2)
    # pennacchi del rosone: acanto con fiore (in basso) e testa di drago tra le foglie (in alto). Largo 1.7, alto 2.1; angolo esterno in (0, 0)
    def ramo(punti, r0, r1, ln, rf):
        """ramo d'acanto: uno stelo lungo la linea morbida e foglie larghe alternate ai lati, più piccole verso la punta."""
        c, out = curva(punti, 4), []
        for i in range(len(c) - 1):
            t0 = i / (len(c) - 1)
            r = r0 + (r1 - r0) * t0
            out.append(("c", (*c[i], 0.05), (*c[i + 1], 0.05), r, r))
            if i % 2 == 0:
                a = math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0])
                for l in (-1, 1):
                    out += foglia(c[i][0], c[i][1], a + l * 0.95, ln * (1 - 0.45 * t0), rf * (1 - 0.35 * t0))
        return out + foglia(*c[-1], a, ln * 0.6, rf * 0.8)
    q = ramo([(0.50, 0.55), (0.22, 0.95), (0.30, 1.40), (0.14, 1.85), (0.34, 2.05)], 0.075, 0.04, 0.23, 0.095)
    q += ramo([(0.50, 0.50), (0.85, 0.20), (1.20, 0.26), (1.60, 0.10)], 0.075, 0.04, 0.20, 0.090) + ramo([(0.45, 0.50), (0.20, 0.25), (0.10, 0.10)], 0.07, 0.05, 0.16, 0.08)
    q += [("u", (0.50 + 0.18 * math.cos(t), 0.52 + 0.18 * math.sin(t), 0.12), (0.16, 0.11, 0.05), -t) for t in (2 * math.pi * k / 6 for k in range(6))] + [("u", (0.50, 0.52, 0.18), (0.085, 0.085, 0.07))]
    D["acanto_angolo"] = scolpisci("acanto_angolo", q, 0.024, 1700, 1)
    q = [("c", (0.42, 0.58, 0.08), (0.72, 0.50, 0.14), 0.22, 0.16), ("c", (0.72, 0.53, 0.16), (1.02, 0.55, 0.20), 0.125, 0.075), ("c", (0.68, 0.36, 0.14), (0.95, 0.30, 0.18), 0.085, 0.05), ("u", (0.74, 0.62, 0.27), (0.06, 0.04, 0.04)),
         ("u", (1.03, 0.60, 0.22), (0.05, 0.045, 0.045)), ("c", (0.60, 0.68, 0.12), (0.48, 0.90, 0.10), 0.075, 0.03)]
    q += ramo([(0.40, 0.60), (0.20, 0.90), (0.32, 1.25), (0.16, 1.60), (0.26, 1.80)], 0.08, 0.04, 0.22, 0.095) + ramo([(0.45, 0.45), (0.70, 0.12), (1.10, 0.14), (1.50, 0.12)], 0.075, 0.04, 0.17, 0.08)
    q += [("c", (0.35, 0.60, 0.07), (0.16 + 0.10 * n, 0.42 - 0.12 * n, 0.10), 0.09, 0.06) for n in range(3)]
    D["drago_angolo"] = scolpisci("drago_angolo", q, 0.024, 1700, 1)
    # testa coronata con le grandi ali del fastigio (larga 2.6, origine al centro del viso) e conchiglia sotto
    q = viso(0, 0, 0.16, 0.30) + [("c", (0, -0.25, 0.10), (0, -0.55, 0.08), 0.17, 0.20)] + [("u", (0.20 * math.cos(t), 0.27 + 0.05 * math.sin(3 * t), 0.18 + 0.12 * math.sin(t)), (0.075, 0.085, 0.07)) for t in (math.pi * k / 5 for k in range(6))]
    for l in (-1, 1):
        q += [("c", (l * 0.26, 0.10, 0.12), (l * 0.29, -0.40, 0.12), 0.08, 0.06), ("c", (l * 0.30, -0.45, 0.08), (l * 0.55, 0.12, 0.10), 0.16, 0.15), ("c", (l * 0.55, 0.12, 0.10), (l * 0.95, 0.10, 0.08), 0.14, 0.10)]
        q += [("c", (l * (0.45 + 0.13 * n), 0.06 - 0.01 * n, 0.14), (l * (0.52 + 0.17 * n), -0.62 + 0.05 * n, 0.12), 0.085, 0.065) for n in range(6)] + [("c", (l * (0.42 + 0.14 * n), 0.08, 0.20), (l * (0.46 + 0.17 * n), -0.28 + 0.03 * n, 0.18), 0.07, 0.055) for n in range(5)]
    D["testa_fastigio"] = scolpisci("testa_fastigio", q, 0.026, 3200, 1)
    q = [("c", (0.02 * n, 0.32, 0.06), (0.125 * n, -0.24 + 0.022 * n * n, 0.17), 0.030, 0.056) for n in range(-3, 4)] + [("t", (l * 0.17, -0.25, 0.02), (l * 0.17, -0.25, 0.22), 0.11, 0.10) for l in (-1, 1)] + [("u", (0, 0.10, 0.0), (0.24, 0.26, 0.07))]
    D["conchiglia"] = scolpisci("conchiglia", q, 0.018, 300, 1)
    # croce fiorita del fastigio: quattro bracci dritti e otto steli con le rose (larga e alta 2.3, origine al centro)
    q = [("b", (0, 0, 0.05), (0.13, 0.95, 0.05)), ("b", (0, 0, 0.05), (0.95, 0.13, 0.05)), ("u", (0, 0, 0.12), (0.17, 0.17, 0.10))]
    q += [("b", (l * 0.95, 0, 0.05), (0.06, 0.17, 0.07)) for l in (-1, 1)] + [("b", (0, l * 0.95, 0.05), (0.17, 0.06, 0.07)) for l in (-1, 1)]
    q += [("u", (0.17 * math.cos(t), 0.17 * math.sin(t), 0.16), (0.045, 0.045, 0.045)) for t in (math.pi * k / 4 for k in range(8))]
    for k in range(4):
        t = math.pi / 4 + math.pi * k / 2
        q += [("c", (0.10 * math.cos(t), 0.10 * math.sin(t), 0.06), (0.80 * math.cos(t), 0.80 * math.sin(t), 0.08), 0.050, 0.045)]
        for rr, dt in ((0.98, 0.0), (0.72, 0.30), (0.72, -0.30)):
            cx, cz = rr * math.cos(t + dt), rr * math.sin(t + dt)
            q += [("u", (cx, cz, 0.12), (0.075, 0.075, 0.08))] + [("u", (cx + 0.075 * math.cos(b), cz + 0.075 * math.sin(b), 0.09), (0.060, 0.045, 0.045), -b) for b in (2 * math.pi * j / 5 for j in range(5))]
            q += [("c", (0.5 * math.cos(t), 0.5 * math.sin(t), 0.07), (cx, cz, 0.08), 0.035, 0.03)]
    D["croce_fiorita"] = scolpisci("croce_fiorita", q, 0.019, 2300, 1)
    # le due statue ai lati: la Fede e la Fortezza coronata
    B = viso(0.02, 1.535, 0.045, 0.122)
    chioma = [("u", (0.02 + l * 0.10, 1.52, -0.02), (0.05, 0.12, 0.07)) for l in (-1, 1)]
    corona_ = [("c", (0.02 + 0.115 * math.cos(t), 1.63, 0.02 + 0.10 * math.sin(t)), (0.02 + 0.135 * math.cos(t), 1.76 + 0.03 * (k % 2), 0.02 + 0.12 * math.sin(t)), 0.034, 0.022) for k, t in enumerate(2 * math.pi * j / 9 for j in range(9))]
    svolazzo = [("c", (0.18, 0.75, 0.05), (0.36, 0.38, 0.04), 0.10, 0.075), ("c", (0.36, 0.38, 0.04), (0.44, 0.22, 0.02), 0.075, 0.04)]
    D["fede"] = scolpisci("fede", _ritto(((-0.30, 1.02, 0.08), (0.32, 1.00, 0.05)), ((-0.12, 0.98, 0.22), (0.36, 0.78, 0.12)), B, chioma + svolazzo + [("u", (-0.17, 0.98, 0.20), (0.09, 0.12, 0.07))]), 0.0125, 2600, 2)
    D["fortezza"] = scolpisci("fortezza", _ritto(((-0.31, 0.98, 0.05), (0.31, 0.97, 0.06)), ((-0.36, 0.74, 0.10), (0.16, 0.84, 0.21)), B, chioma + corona_ + [("t", (0.30, 0.05, 0.02), (0.30, 0.42, 0.02), 0.10, 0.09), ("c", (0.30, 0.42, 0.02), (0.36, 0.55, 0.06), 0.08, 0.05)], manto=-1), 0.0125, 2600, 2)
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


def tornito(mat, x, z, profilo, seg=40):
    """anello tornito attorno a un asse che guarda chi osserva: profilo chiuso [(raggio, d)]. Rosoni e oculi strombati."""
    n, v = len(profilo), []
    for i in range(seg):
        c, s = math.cos(2 * math.pi * i / seg), math.sin(2 * math.pi * i / seg)
        v += [kit.P(x + r * c, z + r * s, d) for r, d in profilo]
    kit.add(mat, v, [[i * n + k, ((i + 1) % seg) * n + k, ((i + 1) % seg) * n + (k + 1) % n, i * n + (k + 1) % n] for i in range(seg) for k in range(n)])


def lastra(mat, pianta, z0, z1):
    """poligono in pianta (x, d) del piano di facciata, alto da z0 a z1: abachi, nicchie curve, basi sagomate."""
    n = len(pianta)
    v = [kit.P(x, z, d) for z in (z0, z1) for x, d in pianta]
    kit.add(mat, v, [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])


def abaco(mat, x, d, z0, z1, lato, scavo=0.2):
    """abaco corinzio: quadrato di mezzo lato `lato` coi fianchi incavati e gli angoli smussati."""
    p, m = [], lato * (1 - scavo)
    for k in range(4):
        c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        for a, b in ((-0.86 * lato, lato), (-0.45 * lato, lato - 0.8 * (lato - m)), (0.0, m), (0.45 * lato, lato - 0.8 * (lato - m)), (0.86 * lato, lato)):
            p.append((x + a * c + b * s, d - a * s + b * c))
    lastra(mat, p, z0, z1)


def muro_tondo(mat, xc, zc, r, x0, x1, z0, z1, d0, d1, n=16):
    """muro rettangolare con un foro tondo (rosoni, oculi)."""
    arco_muro(mat, xc, zc, r, x0, x1, z1, d0, d1, n)
    kit.box(mat, x0, xc - r, z0, zc, d0, d1)
    kit.box(mat, xc + r, x1, z0, zc, d0, d1)
    pts = kit.arc_pts(xc, zc, r, r, math.pi, 2 * math.pi, n)
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        kit.prism(mat, [(xa, z0), (xb, z0), (xb, zb), (xa, za)], d0, d1)


def nastro(mat, punti, largo, d0, d1):
    """striscia che segue una linea spezzata (x, z), larga `largo` (numero o elenco): volute, riccioli, bordi curvi."""
    n = len(punti)
    w = largo if isinstance(largo, (list, tuple)) else [largo] * n
    v = []
    for i, (x, z) in enumerate(punti):
        (xa, za), (xb, zb) = punti[max(0, i - 1)], punti[min(n - 1, i + 1)]
        ln = math.hypot(xb - xa, zb - za)
        nx, nz = -(zb - za) / ln * w[i] / 2, (xb - xa) / ln * w[i] / 2
        v += [kit.P(x + nx, z + nz, d0), kit.P(x + nx, z + nz, d1), kit.P(x - nx, z - nz, d1), kit.P(x - nx, z - nz, d0)]
    f = [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)]
    kit.add(mat, v, f + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])


def cordone(mat, punti, r, passo, seg=6, cavo=0.42, capi=2):
    """colonnina o cornice tortile che segue i punti (x, z, d): `capi` fili attorcigliati, un giro di filo ogni `passo` metri.
    passo = 0: tondino liscio. Colonnine a cordone, archi e ghimberghe gotiche."""
    P = [np.array(p, float) for p in punti]
    lung = [0.0]
    for a, b in zip(P, P[1:]):
        lung.append(lung[-1] + float(np.linalg.norm(b - a)))
    if passo:
        n = max(2, round(lung[-1] / passo * 3))
        ss = [lung[-1] * i / n for i in range(n + 1)]
        P = [np.array([np.interp(s, lung, [p[j] for p in P]) for j in range(3)]) for s in ss]
        lung = ss
    v, n, ref = [], len(P), np.array((0.0, 0.0, 1.0))
    for i, p in enumerate(P):
        t = P[min(n - 1, i + 1)] - P[max(0, i - 1)]
        t /= np.linalg.norm(t)
        u = np.cross(t, ref if abs(t[2]) < 0.95 else np.array((1.0, 0.0, 0.0)))
        u /= np.linalg.norm(u)
        w = np.cross(u, t)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rr = r * (1 - cavo * (0.5 - 0.5 * math.cos(capi * a - 2 * math.pi * lung[i] / passo))) if passo else r
            v.append(kit.P(*(p + rr * (math.cos(a) * u + math.sin(a) * w))))
    f = [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
    f += [[j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k] for j in range(n - 1) for k in range(seg)]
    kit.add(mat, v, f)


def punte(mat, x0, x1, z, d, n, lato, alto, dritto=False):
    """fila di n punte di diamante sul muro (4 triangoli l'una); dritto = in verticale: x0, x1 sono quote e z è la posizione lungo il muro."""
    v, f = [], []
    for i in range(n):
        c = x0 + (x1 - x0) * i / max(1, n - 1)
        x, h = (z, c) if dritto else (c, z)
        o = len(v)
        v += [kit.P(x + a, h + b, d - 0.004) for a, b in ((-lato, -lato), (lato, -lato), (lato, lato), (-lato, lato))] + [kit.P(x, h, d + alto)]
        f += [[o + k, o + (k + 1) % 4, o + 4] for k in range(4)] + [[o + 3, o + 2, o + 1, o]]
    kit.add(mat, v, f)


def chiocciola(mat, x, z, r, d0, d1, s=1, giri=1.6, spesso=0.24):
    """ricciolo a spirale in un pezzo solo, che si assottiglia verso il centro; s = verso."""
    n = int(giri * 16)
    raggi = [r * (1 - 0.86 * i / n) for i in range(n + 1)]
    nastro(mat, [(x + s * q * math.cos(2 * math.pi * giri * i / n), z - q * math.sin(2 * math.pi * giri * i / n)) for i, q in enumerate(raggi)],
           [spesso * r * (1.1 - 0.7 * i / n) for i in range(n + 1)], d0, d1)


def curva(punti, n=5):
    """linea morbida (Catmull-Rom) per i punti dati."""
    out, q = [], [punti[0]] + list(punti) + [punti[-1]]
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + [punti[-1]]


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


def girali(nome, file, n=256, forza=1.0):
    """forza = contrasto fra rilievo e fondo. fregio a girali fitti di foglie, in rilievo morbido: tanti riccioli di grandezze diverse che si ripetono senza giunte."""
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
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (1 + forza * (0.32 * h + 0.45 * luce - 0.28) + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", file)
    img.file_format = "PNG"
    img.save()
    return img


def _unione_in_parallelo(insieme, quanti):
    """unione degli insiemi di numeri insieme(i) per i < quanti, calcolata come in _in_parallelo."""
    n = min(4, os.cpu_count() or 1) if hasattr(os, "fork") else 1
    figli = []
    for k in range(1, n):
        leggi, scrivi = os.pipe()
        pid = os.fork()
        if pid == 0:
            esito = 1
            try:
                with os.fdopen(scrivi, "wb") as f:
                    f.write(np.array(sorted(set().union(*(insieme(i) for i in range(k, quanti, n)))), np.int32).tobytes())
                esito = 0
            finally:
                os._exit(esito)
        os.close(scrivi)
        figli.append((pid, leggi))
    tutti = set().union(*(insieme(i) for i in range(0, quanti, n)))
    for pid, leggi in figli:
        with os.fdopen(leggi, "rb") as f:
            tutti.update(np.frombuffer(f.read(), np.int32).tolist())
        if os.waitpid(pid, 0)[1] != 0:
            raise RuntimeError("togli_nascoste: un processo si è fermato a metà")
    return tutti


def _in_parallelo(prova, quanti):
    """numeri i < quanti per cui prova(i) è vera, in ordine. Su Linux il lavoro si divide fra più processi (stesso risultato, un terzo del tempo)."""
    n = min(4, os.cpu_count() or 1) if hasattr(os, "fork") and quanti > 5000 else 1
    figli = []
    for k in range(1, n):
        leggi, scrivi = os.pipe()
        pid = os.fork()
        if pid == 0:                                       # nel figlio: niente uscita normale, chiuderebbe Blender due volte
            esito = 1
            try:
                with os.fdopen(scrivi, "wb") as f:
                    f.write(np.array([i for i in range(k, quanti, n) if prova(i)], np.int32).tobytes())
                esito = 0
            finally:
                os._exit(esito)
        os.close(scrivi)
        figli.append((pid, leggi))
    veri = [i for i in range(0, quanti, n) if prova(i)]
    for pid, leggi in figli:
        with os.fdopen(leggi, "rb") as f:
            veri += np.frombuffer(f.read(), np.int32).tolist()
        if os.waitpid(pid, 0)[1] != 0:
            raise RuntimeError("togli_nascoste: un processo si è fermato a metà")
    return sorted(veri)


def _viste_da_fuori(albero, punti, passo=0.10):
    """numeri delle facce che un raggio da fuori colpisce per prime, da terra e dall'alto tutto intorno: i raggi di togli_nascoste
    partono dalle facce e mancano le fessure strette (un fiore fra due mensole), questi no."""
    from mathutils import Vector
    lo, hi = ([f(p[k] for p in punti) for k in range(3)] for f in (min, max))
    c, mezzo = Vector([(a + b) / 2 for a, b in zip(lo, hi)]), Vector([(b - a) / 2 for a, b in zip(lo, hi)])
    raggi = []
    for az, inc in [(a, i) for a in range(-75, 76, 15) for i in (12, 38)] + [(a, i) for a in (-60, -20, 20, 60) for i in (0, -30)] + [(a, i) for a in (90, 135, 180, 225, 270) for i in (15, -30)]:
        a, e = math.radians(az), math.radians(inc)
        d, r = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))), Vector((math.cos(a), -math.sin(a), 0))
        u = r.cross(d)
        lr, lu = (sum(abs(w[k]) * mezzo[k] for k in range(3)) for w in (r, u))
        nr, nu = (min(260, int(2 * w / passo) + 1) for w in (lr, lu))
        raggi += [(d, c - d * 150 + r * lr * (2 * (i + 0.5) / nr - 1), u * lu * 2 / nu, nu) for i in range(nr)]

    def colonna(k):
        d, o, u, n = raggi[k]
        viste = set()
        for j in range(n):
            p = o + u * (j + 0.5 - n / 2)
            if p.z < 0.02:                                 # sotto terra: si parte da dove il raggio esce
                if d.z < 0.01:
                    continue
                p = p + d * ((0.02 - p.z) / d.z)
                if lo[0] < p.x < hi[0] and lo[1] < p.y < hi[1]:
                    continue
            q = albero.ray_cast(p, d)
            if q[0] is not None:
                viste.add(q[2])
        return viste
    return _unione_in_parallelo(colonna, len(raggi))


_LONTANO = []


def lontano(mat, v, f, quante=None):
    """pezzo semplice che si vede solo da lontano (LOD1), al posto di uno fine in un materiale messo in ob["lod1_via"].
    v = punti già nel mondo (kit.P); le prime `quante` facce guardano fuori dal piano di lavoro (se no si gira tutto il pezzo)."""
    from mathutils import Vector
    w = [Vector(p) for p in v]
    fuori = Vector(kit.P(0, 0, 1)) - Vector(kit.P(0, 0, 0))
    n = sum(((w[q[i]] - w[q[0]]).cross(w[q[i + 1]] - w[q[0]]) for q in f[:quante] for i in range(1, len(q) - 1)), Vector())
    _LONTANO.append((mat, v, f if n.dot(fuori) > 0 else [q[::-1] for q in f]))


def lontano_fine(ob, nome):
    """i pezzi di `lontano` in una mesh sola, nella collezione "Lontano": l'esportatore li aggiunge intatti al LOD1 e basta."""
    cc = bpy.data.collections.get("Lontano")
    if not cc:
        cc = bpy.data.collections.new("Lontano")
        bpy.context.scene.collection.children.link(cc)
    for o in list(cc.objects):
        bpy.data.objects.remove(o)
    v, f, idx = [], [], []
    nomi = sorted({m for m, _, _ in _LONTANO})
    for m, a, b in _LONTANO:
        f += [[i + len(v) for i in q] for q in b]
        idx += [nomi.index(m)] * len(b)
        v += a
    _LONTANO.clear()
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], f)
    for m in nomi:
        me.materials.append(ob.data.materials[m])
    me.polygons.foreach_set("material_index", idx)
    kit._unwrap(me, nomi)
    cc.objects.link(bpy.data.objects.new(nome, me))
    cc.hide_render = True


def togli_nascoste(ob, passo=0.35, raggi=22, tieni=None, occhi=(), suolo=0.0, gira=True):
    """toglie le facce che nessuno può vedere (retro dei pezzi appoggiati al muro, solidi uno dentro l'altro, sotto terra):
    da punti sparsi su ogni faccia si lanciano raggi; se nessuno esce all'aperto la faccia non serve.
    tieni(centro) = True dove non si tocca niente: gli interni in cui si entra, che il cielo non lo vedono.
    occhi = punti (x, y, z) in cui può stare chi guarda dentro un cortile o un fossato: resta tutto quello che si vede da lì, anche il
    sotto delle cornici, che ha davanti il pavimento e quindi non "esce all'aperto".
    suolo = quota del fondo per i modelli scavati (un'arena, un ipogeo scoperto): sotto zero una faccia si vede se guarda il cielo.
    gira = False se il verso lo decide già la ricetta (muri aperti da un lato, rovine): le facce viste solo da dietro non si rovesciano."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    albero = BVHTree.FromBMesh(bm)
    phi = math.pi * (3 - math.sqrt(5))
    sfera = [Vector((math.cos(phi * i) * math.sqrt(1 - z * z), math.sin(phi * i) * math.sqrt(1 - z * z), z))
             for i, z in ((i, 1 - 2 * (i + 0.5) / (2 * raggi)) for i in range(2 * raggi))]

    occhi = [Vector(o) for o in occhi]

    def aperta(f, verso=1):
        n, c = f.normal * verso, f.calc_center_median()
        v = [p.co for p in f.verts]
        punti = [c]
        for i in range(len(v)):
            a, b = v[i], v[(i + 1) % len(v)]
            k = min(14, max(1, int((a - b).length / passo)))
            m = min(8, max(3 if len(v) > 4 else 1, int((c - a).length / passo)))     # dischi: anche punti a metà raggio (centro e orlo possono essere coperti)
            for q in range(k + 1):
                e = a.lerp(b, q / k)
                punti += [c.lerp(e, 0.97 * (w + 1) / m) for w in range(m)]
        for p in punti:
            o = p + n * 0.002
            if o.z < suolo + 0.001:
                continue
            for d in sfera:
                if o.z < 0.001 and d.z < 0.3:
                    continue
                if d.dot(n) > 0.05 and albero.ray_cast(o, d)[0] is None:
                    if o.z < 0.001 or d.z > -0.02 or o.z + d.z / max(1e-6, -d.z) * o.z >= -0.01:
                        return True
            for e in occhi:
                v = e - o
                if v.dot(n) > 0 and v.length < 60 and albero.ray_cast(o, v.normalized(), v.length)[0] is None:
                    return True
        return False

    facce = list(bm.faces)
    toccabile = [i for i, f in enumerate(facce) if not (tieni and tieni(f.calc_center_median()))]
    chiuse = [toccabile[k] for k in _in_parallelo(lambda k: not aperta(facce[toccabile[k]]), len(toccabile))]
    rovesce = {chiuse[k] for k in _in_parallelo(lambda k: aperta(facce[chiuse[k]], -1), len(chiuse))}
    if rovesce and not gira:
        print("facce che si vedono solo da dietro (lasciate com'erano):", len(rovesce))
        rovesce = set()
    if rovesce:                                            # si vedono solo da dietro: hanno il verso sbagliato, si girano
        print("facce col verso sbagliato, girate:", len(rovesce))
        bmesh.ops.reverse_faces(bm, faces=[facce[i] for i in rovesce])
    viste = _viste_da_fuori(albero, [v.co for v in bm.verts])
    via = [facce[i] for i in chiuse if i not in rovesce and i not in viste]
    quante = len(via)
    bmesh.ops.delete(bm, geom=via, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return quante


def arco_muro(mat, xc, zs, r, x0, x1, zt, d0, d1, n=10):
    """muro tra x0 e x1, da zs a zt, con un arco a tutto sesto (raggio r, imposta a zs) aperto in mezzo."""
    if x0 < xc - r - 1e-3:
        kit.box(mat, x0, xc - r, zs, zt, d0, d1)
    if x1 > xc + r + 1e-3:
        kit.box(mat, xc + r, x1, zs, zt, d0, d1)
    pts = kit.arc_pts(xc, zs, r, r, 0, math.pi, n)
    for i in range(n):
        (xa, za), (xb, zb) = pts[i], pts[i + 1]
        kit.prism(mat, [(xa, za), (xb, zb), (xb, zt), (xa, zt)], d0, d1)


def scosta(pl, o):
    """linea spezzata (x, d) spostata di o verso chi guarda, con gli angoli a quartabuono."""
    n = []
    for (xa, da), (xb, db) in zip(pl, pl[1:]):
        q = math.hypot(xb - xa, db - da)
        n.append((-(db - da) / q, (xb - xa) / q))
    out = []
    for i, (x, d) in enumerate(pl):
        a, b = n[max(0, i - 1)], n[min(len(n) - 1, i)]
        k = max(0.35, 1 + a[0] * b[0] + a[1] * b[1])
        out.append((x + o * (a[0] + b[0]) / k, d + o * (a[1] + b[1]) / k))
    return out


def incrocio(a, b, c, e):
    x1, y1, x2, y2, x3, y3, x4, y4 = *a, *b, *c, *e
    k = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / ((x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4))
    return (x1 + k * (x2 - x1), y1 + k * (y2 - y1))


def corsa(mat, pl, prof, dietro=-0.25):
    """modanatura che segue la pianta pl: prof = [(sporgenza, z)] dal basso in alto. Un solido chiuso, senza sovrapposizioni agli angoli."""
    giro = list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]
    n, v, f = len(giro), [], []
    linee = [scosta(pl, o) for o, z in giro]
    for i in range(len(pl)):
        v += [kit.P(linee[j][i][0], giro[j][1], linee[j][i][1]) for j in range(n)]
    for i in range(len(pl) - 1):
        f += [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for j in range(n)]
    kit.add(mat, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]])


def su_faccia(p, q, s=1):
    """porta il piano di lavoro sulla faccia p -> q della pianta (specchiata se s = -1): x = 0 in mezzo. Rende mezza larghezza e piano di prima."""
    if s < 0:
        p, q = (-q[0], q[1]), (-p[0], p[1])
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    ln = math.dist(p, q)
    tx, td, mx, md = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    kit.frame[:] = [cx + mx * ux + md * nx, cy + mx * uy + md * ny, tx * ux + td * nx, tx * uy + td * ny, -td * ux + tx * nx, -td * uy + tx * ny]
    return ln / 2, prima


def anello(mat, dentro, fuori, prof):
    """mostra attorno a un vano: dentro e fuori sono due contorni con gli stessi punti, prof = [(t, d)] con t da 0 (vano) a 1 (bordo)."""
    n, m, v = len(dentro), len(prof), []
    for (xa, za), (xb, zb) in zip(dentro, fuori):
        v += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, d) for t, d in prof]
    kit.add(mat, v, [[i * m + k, ((i + 1) % n) * m + k, ((i + 1) % n) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n) for k in range(m)])


def muro_forato(mat, x0, x1, z0, z1, foro, d0, d1):
    """muro rettangolare con un vano di qualunque forma (a stella rispetto al suo centro), in un solido solo."""
    cx, cz = sum(p[0] for p in foro) / len(foro), sum(p[1] for p in foro) / len(foro)
    ang = lambda p: math.atan2(p[1] - cz, p[0] - cx)
    bordo = sorted(foro, key=ang)
    fuori = []
    for x, z in bordo:
        k = min((q - c) / e for e, c, lim in ((x - cx, cx, (x0, x1)), (z - cz, cz, (z0, z1))) for q in lim if abs(e) > 1e-9 and (q - c) / e > 0)
        fuori.append((cx + (x - cx) * k, cz + (z - cz) * k))
    giro = [(ang(p), p, q) for p, q in zip(bordo, fuori)]
    for c in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
        a = ang(c)
        if min(abs(a - g[0]) for g in giro) < 1e-6:
            continue
        i = next((i for i, g in enumerate(giro) if g[0] > a), 0)
        (a0, p0, _), (a1, p1, _) = giro[i - 1], giro[i]
        ca, sa = math.cos(a), math.sin(a)
        p = incrocio(p0, p1, (cx, cz), (cx + ca, cz + sa))
        giro = sorted(giro + [(a, p, c)])
    n, v = len(giro), []
    for _, p, q in giro:
        v += [kit.P(*p, d0), kit.P(*q, d0), kit.P(*q, d1), kit.P(*p, d1)]
    kit.add(mat, v, [[4 * i + k, 4 * ((i + 1) % n) + k, 4 * ((i + 1) % n) + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n) for k in range(4)])


def _dentro(p, poli):
    c = False
    for (x0, y0), (x1, y1) in zip(poli, poli[1:] + poli[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def taglia(bordo, buchi):
    """triangoli del poligono bordo senza i buchi: (punti, facce)."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    pt, lati = [], []
    for c in [bordo] + buchi:
        o = len(pt)
        pt += [Vector(p) for p in c]
        lati += [(o + i, o + (i + 1) % len(c)) for i in range(len(c))]
    v, _, f, _, _, _ = delaunay_2d_cdt(pt, lati, [], 0, 1e-5)
    v = [tuple(p) for p in v]
    buone = []
    for t in f:
        c = (sum(v[i][0] for i in t) / 3, sum(v[i][1] for i in t) / 3)
        if _dentro(c, bordo) and not any(_dentro(c, b) for b in buchi):
            buone.append(list(t))
    return v, buone


def _salda(v, f):
    """unisce i vertici uguali: il solido è chiuso e le normali non si sbagliano."""
    idx, vv, mappa = {}, [], []
    for p in v:
        k = tuple(round(c, 4) for c in p)
        if k not in idx:
            idx[k] = len(vv)
            vv.append(p)
        mappa.append(idx[k])
    out = []
    for q in f:
        q = [mappa[i] for i in q]
        q = [a for i, a in enumerate(q) if a != q[i - 1]]
        if len(set(q)) > 2:
            out.append(q)
    return vv, out


def solido(mat, bordo, fori, d0, d1, dove=None):
    """lastra piana con fori veri: bordo e fori sono contorni (x, z), fori = [(contorno, fondo)]; fondo None = da parte a parte, altrimenti la
    quota d a cui la nicchia si ferma. dove(x, z, d) = punto nello spazio (di norma il piano di facciata). I fori non toccano il bordo."""
    dove = dove or kit.P
    va, fa = taglia(bordo, [c for c, _ in fori])
    vd, fd = taglia(bordo, [c for c, f in fori if f is None])
    v = [dove(x, z, d1) for x, z in va] + [dove(x, z, d0) for x, z in vd]
    o, n = len(va), len(bordo)
    f = [list(t) for t in fa] + [[o + i for i in t[::-1]] for t in fd]
    a = len(v)
    v += [dove(x, z, d) for d in (d0, d1) for x, z in bordo]
    f += [[a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i] for i in range(n)]
    for c, fondo in fori:
        a, n = len(v), len(c)
        v += [dove(x, z, d) for d in (d0 if fondo is None else fondo, d1) for x, z in c]
        f += [[a + i, a + n + i, a + n + (i + 1) % n, a + (i + 1) % n] for i in range(n)]
        if fondo is not None:
            f.append([a + i for i in range(n)])
    kit.add(mat, *_salda(v, f))


def specchia(mezzo, c=0.0):
    """contorno intero da mezzo contorno [(x, z)] dall'alto in basso, x >= 0."""
    return [(c + x, z) for x, z in mezzo] + [(c - x, z) for x, z in mezzo[::-1] if x > 1e-6]


def pietre_texture(prefisso, seme, spec):
    """Texture di pietra generate e salvate in Modelli/textures: spec = {materiale: ("conci", lato, corsi, per_riga,
    variazione, fuga, macchie), ("rumore", lato, forza, punti) oppure ("colature", lato, forza, colore) = righe d'acqua in verticale
    (bronzo che inverdisce, muri di fontana) oppure ("squame", lato, corsi, per_riga) = tronco di palma}."""
    rng = np.random.default_rng(seme)

    def sfuma(n, celle):
        a = np.kron(rng.uniform(-1, 1, (celle, celle)), np.ones((n // celle, n // celle)))
        k = max(1, n // celle // 3)
        for _ in range(3):
            a = (a + np.roll(a, k, 0) + np.roll(a, -k, 0) + np.roll(a, k, 1) + np.roll(a, -k, 1)) / 5
        return a

    def conci(nome, n, corsi, per_riga, var, fuga, macchie, var_corso=0, giunti=True):
        y, x = np.mgrid[0:n, 0:n]
        corso = y * corsi // n
        xo = (x + (corso % 2) * (n // (2 * per_riga)) + corso * 29) % n
        tono = 1 + rng.uniform(-var, var * 0.8, (corsi, per_riga))[corso, xo * per_riga // n]
        if var_corso:                                  # corsi interi più chiari o più scuri
            tono = tono + rng.uniform(-var_corso, var_corso, corsi)[corso]
        grana = np.kron(rng.uniform(-0.035, 0.035, (64, 64)), np.ones((n // 64, n // 64)))
        t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (tono + grana + sfuma(n, 8) * macchie)[..., None]
        t[((y * corsi % n) < corsi * 1.3) | (((xo * per_riga % n) < per_riga * 1.3) & giunti)] *= fuga
        return t

    def rumore(nome, n, forza, punti):
        t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (1 + sfuma(n, 16) * forza + sfuma(n, 4) * forza
                                                               + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
        t[rng.random((n, n)) < punti] *= 0.72
        return t

    def colature(nome, n, forza, colore):
        righe = np.repeat(sfuma(n, 32)[:1], n, 0) + 0.6 * np.repeat(rng.uniform(-1, 1, (1, n)), n, 0)     # una riga per colonna, che si perde qua e là
        quanto = np.clip(0.25 + righe * (0.6 + sfuma(n, 8)) + sfuma(n, 8) * 0.8, 0, 1)[..., None] * min(1.0, forza * 2)
        t = np.array(kit.COLORS[nome]) * (1 - quanto) + np.array(colore) * quanto
        return t * (1 + sfuma(n, 16) * forza * 0.5 + rng.uniform(-0.03, 0.03, (n, n)))[..., None]

    def squame(nome, n, corsi, per_riga):
        y, x = np.mgrid[0:n, 0:n]
        v, corso = y * corsi / n % 1.0, y * corsi // n
        xo = x * per_riga / n + (corso % 2) * 0.5
        u, qui = np.abs(xo % 1.0 - 0.5), xo.astype(int) % per_riga
        punta = 0.5 - 0.34 * v                                                                 # base di foglia tagliata: larga sotto, chiara in cima
        luce = np.where(u < punta, 0.72 + 0.55 * v ** 1.5 - 0.25 * u, 0.48)
        luce = luce * (1 + rng.uniform(-0.16, 0.16, (corsi, per_riga))[corso, qui]) * (1 + np.repeat(rng.uniform(-0.10, 0.10, (1, n)), n, 0))
        return np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * luce[..., None]

    immagini = {}
    for nome, (tipo, *arg) in spec.items():
        t = {"conci": conci, "rumore": rumore, "colature": colature, "squame": squame}[tipo](nome, *arg)
        h, w = t.shape[:2]
        if nome in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[nome])
        img = bpy.data.images.new(nome, w, h)
        img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
        img.filepath_raw = os.path.join(kit.HERE, "textures", prefisso + nome.split("_", 1)[1] + ".png")
        img.file_format = "PNG"
        img.save()
        immagini[nome] = img
    return immagini


def volta_stella(mat, x0, x1, d0, d1, zi, top, H=1.72, h=1.30, uc=0.90, vt=0.40, n=12):
    """volta a stella leccese (nata con la bottega della cartapesta): quattro spicchi che dai muri si stringono a punta verso il centro, e in mezzo
    la stella. zi = imposta, H = quanto sale il centro, h = quanto sale lo spicchio sul muro, top = piano di sopra. Un solido chiuso, piatto sopra."""
    cx, cd, a, b = (x0 + x1) / 2, (d0 + d1) / 2, (x1 - x0) / 2, (d1 - d0) / 2
    vela = lambda u, v: zi + H * (1 - (u * u + v * v) / 2)
    s0 = vela(uc, 1.0) - zi
    muro = lambda u: zi + s0 + (h - s0) * math.sqrt(max(0.0, 1 - (u / uc) ** 2))
    us = [-uc * math.cos(math.pi * i / n) for i in range(n + 1)]
    piega = lambda u: vt + (1 - vt) * abs(u) / uc
    V, C, bordo, filo = [], [], [], []
    q = lambda u, v, z: kit.P(cx + a * u, z, cd + b * v)
    for k in range(4):
        r = lambda u, v, k=k: ((u, -v), (v, u), (-u, v), (-v, -u))[k]  # i quattro lati, girando sempre nello stesso verso
        w = [r(u, 1.0) + (muro(u),) for u in us]
        c = [r(u, piega(u)) + (vela(u, piega(u)),) for u in us]
        for i in range(n):
            o = len(V)
            V.extend(q(*p) for p in (w[i], w[i + 1], c[i + 1], c[i]))
            C.append([o, o + 1, o + 2, o + 3])
        ang = r(-1.0, 1.0)
        bordo += [ang + (vela(*ang),)] + w
        filo += [ang + (vela(*ang),)] + c
    anelli = [filo] + [[(u * t, v * t, vela(u * t, v * t)) for u, v, _ in filo] for t in (0.72, 0.45, 0.20)]
    m = len(filo)
    for p, s in zip(anelli, anelli[1:]):
        for i in range(m):
            o = len(V)
            V.extend(q(*e) for e in (p[i], p[(i + 1) % m], s[(i + 1) % m], s[i]))
            C.append([o, o + 1, o + 2, o + 3])
    o = len(V)
    V.extend(q(*e) for e in anelli[-1])
    C.append(list(range(o, o + m)))
    m = len(bordo)
    for i in range(m):
        o = len(V)
        g, e = bordo[i], bordo[(i + 1) % m]
        V.extend(q(*p) for p in (g, e, e[:2] + (top,), g[:2] + (top,)))
        C.append([o, o + 1, o + 2, o + 3])
    o = len(V)
    V.extend(q(*p[:2], top) for p in bordo)
    C.append(list(range(o, o + m)))
    kit.add(mat, *_salda(V, C))


_COLL = {"on": False, "v": [], "f": [], "add": None}


def collisioni_inizio():
    """da qui i pezzi aggiunti mentre l'interruttore è acceso finiscono anche nella mesh delle collisioni; rende l'interruttore."""
    _COLL.update(on=True, v=[], f=[], add=kit.add)

    def add_doppio(mat, verts, faces):
        _COLL["add"](mat, verts, faces)
        if _COLL["on"]:
            o = len(_COLL["v"])
            _COLL["v"].extend(verts)
            _COLL["f"].extend([[i + o for i in f] for f in faces])

    kit.add = add_doppio
    return lambda v: _COLL.__setitem__("on", v)


def collisioni_fine(nome):
    """mesh delle collisioni fatta dei soli pezzi strutturali, nella collezione "Collider": l'esportatore la usa così com'è."""
    kit.add = _COLL["add"]
    cc = bpy.data.collections.get("Collider")
    if not cc:
        cc = bpy.data.collections.new("Collider")
        bpy.context.scene.collection.children.link(cc)
    for o in list(cc.objects):
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(nome)
    me.from_pydata(_COLL["v"], [], _COLL["f"])
    me.update()
    cc.objects.link(bpy.data.objects.new(nome, me))
    cc.hide_render = True
    _COLL["v"], _COLL["f"] = [], []


def vesti(ob, immagini):
    """collega le texture {materiale: immagine} ai materiali dell'oggetto già costruito da kit.build()."""
    for nome, im in immagini.items():
        k = ob.data.materials.find(nome)
        if k < 0:
            continue
        m = ob.data.materials[k]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = im
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- facciate curve (nate con San Matteo a Lecce) ------------------------------------------------------------------------
def volto(x, d, az):
    """porta il piano di lavoro su un punto della pianta, girato di az (0 = verso chi guarda, positivo = verso destra). Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    c, s = math.cos(az), math.sin(az)
    kit.frame[:] = [cx + x * ux + d * nx, cy + x * uy + d * ny, c * ux - s * nx, c * uy - s * ny, s * ux + c * nx, s * uy + c * ny]
    return prima


class Filo:
    """linea curva della pianta [(x, d)] da sinistra a destra, percorsa in metri: serve a mettere squame, punte, dentelli e mensole su un muro che gira."""

    def __init__(self, pl):
        self.pl, self.l = list(pl), [0.0]
        for a, b in zip(pl, pl[1:]):
            self.l.append(self.l[-1] + math.dist(a, b))
        self.lungo = self.l[-1]
        self.n = [(q[0] - p[0], q[1] - p[1]) for p, q in zip(scosta(self.pl, 0.0), scosta(self.pl, 1.0))]

    def in_(self, t):
        """punto e normale a t metri dall'inizio."""
        i = min(max(0, next((k for k, v in enumerate(self.l) if v >= t), len(self.l) - 1) - 1), len(self.pl) - 2)
        u = (t - self.l[i]) / (self.l[i + 1] - self.l[i])
        x, d, a, b = (p + (q - p) * u for p, q in zip(self.pl[i] + self.n[i], self.pl[i + 1] + self.n[i + 1]))
        g = math.hypot(a, b)
        return x, d, a / g, b / g

    def p(self, t, z, o=0.0):
        """vertice sul muro: t metri lungo la linea, quota z, o in fuori."""
        x, d, a, b = self.in_(t)
        return kit.P(x + o * a, z, d + o * b)

    def a_x(self, x):
        """a quanti metri dall'inizio si passa per x."""
        for (p, q), t in zip(zip(self.pl, self.pl[1:]), self.l):
            if min(p[0], q[0]) <= x <= max(p[0], q[0]):
                return t + math.dist(p, q) * (x - p[0]) / (q[0] - p[0])
        return 0.0 if x < self.pl[0][0] else self.lungo

    def tratto(self, a, b):
        """i punti della linea fra a e b metri."""
        return [self.in_(a)[:2]] + [p for p, t in zip(self.pl, self.l) if a + 1e-4 < t < b - 1e-4] + [self.in_(b)[:2]]

    def volto(self, t, o=0.0):
        x, d, a, b = self.in_(t)
        return volto(x + o * a, d + o * b, math.atan2(a, b))

    def ogni(self, passo, fai, a=0.0, b=None):
        """chiama fai(i, t) ogni `passo` metri, col piano di lavoro girato sul muro."""
        b = self.lungo if b is None else b
        n = max(1, round((b - a) / passo))
        for i in range(n):
            t = a + (b - a) * (i + 0.5) / n
            prima = self.volto(t)
            fai(i, t)
            kit.frame[:] = prima


def muro_curvo(mat, pl, z0, z1, dietro):
    """muro pieno dalla linea pl fino al piano d = dietro."""
    lastra(mat, [(pl[0][0], dietro), (pl[-1][0], dietro)] + list(pl)[::-1], z0, z1)


def onda(mat, pl, prof, dz, dietro=-0.25):
    """come corsa(), ma la cornice sale e scende: dz = quanto si alza a ogni punto di pl; prof = [(sporgenza, z[, quanto segue l'onda])]."""
    giro = [(*p, 1.0)[:3] for p in prof]
    giro += [(dietro, *giro[-1][1:]), (dietro, *giro[0][1:])]
    n, v = len(giro), []
    linee = [scosta(pl, g[0]) for g in giro]
    for i in range(len(pl)):
        v += [kit.P(linee[j][i][0], giro[j][1] + dz[i] * giro[j][2], linee[j][i][1]) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(pl) - 1) for j in range(n)]
    kit.add(mat, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]])


def sagoma(mat, linea, prof, piano=0.0, dietro=-0.2):
    """cornice che segue una linea del prospetto [(x, z)] (archi, frontoni spezzati): prof = [(h sopra la linea, sporgenza)] dal basso in alto;
    piano = sporgenza del muro, numero o funzione di x."""
    f0 = piano if callable(piano) else (lambda x: piano)
    giro = list(prof) + [(prof[-1][0], None), (prof[0][0], None)]
    n, v = len(giro), []
    linee = [scosta(linea, h) for h, _ in giro]
    for i in range(len(linea)):
        v += [kit.P(linee[j][i][0], linee[j][i][1], f0(linee[j][i][0]) + (dietro if giro[j][1] is None else giro[j][1])) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(linea) - 1) for j in range(n)]
    kit.add(mat, v, f + [list(range(n)), list(range((len(linea) - 1) * n, len(linea) * n))[::-1]])


def squame(mat, filo, a, b, z0, z1, largo, alto, sporge, libero=None):
    """muro a squame di pesce: file sfalsate, ogni squama esce in basso. libero(x, z) = False dove non servono."""
    righe = round((z1 - z0) / alto)
    n = round((b - a) / largo)
    w, h = (b - a) / n, (z1 - z0) / righe
    giro = [(-0.47, 1.12), (-0.47, 0.36), (-0.34, 0.12), (-0.13, 0.0), (0.13, 0.0), (0.34, 0.12), (0.47, 0.36), (0.47, 1.12)]
    for j in range(righe):
        for i in range(n + j % 2):
            t = a + w * (i + 0.5 * (1 - j % 2))
            if not a - 0.01 <= t <= b + 0.01 or (libero and not libero(filo.in_(t)[0], z0 + h * (j + 0.5))):
                continue
            v = []
            for q, e in giro:
                u, z = min(b, max(a, t + q * w)), z0 + h * (j + e)
                v += [filo.p(u, z, -0.01), filo.p(u, z, sporge * (1.15 - e) + 0.004)]
            m = len(giro)
            kit.add(mat, v, [[2 * k + 1 for k in range(m)]] + [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(m - 1)])


def punte_curve(mat, filo, a, b, z0, z1, passo, alto, sporge, libero=None):
    """bugnato a punta di diamante su un muro curvo: 4 triangoli l'una. libero(t, z) = False dove non servono."""
    n, righe = round((b - a) / passo), round((z1 - z0) / alto)
    w, h = (b - a) / n, (z1 - z0) / righe
    for j in range(righe):
        for i in range(n):
            t, z = a + w * (i + 0.5), z0 + h * (j + 0.5)
            if libero and not libero(t, z):
                continue
            v = [filo.p(t + p * w * 0.47, z + q * h * 0.44, 0.002) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [filo.p(t, z, sporge)]
            kit.add(mat, v, [[k, (k + 1) % 4, 4] for k in range(4)])


def fusto_strigilato(mat, x, d, z0, z1, r0, r1, solchi, giro, cavo, righe=8):
    """tratto di colonna coi solchi inclinati: solchi = quanti, giro = di quanti radianti girano da z0 a z1 (positivo = salendo vanno a sinistra)."""
    seg, v = solchi * 4, []
    for j in range(righe + 1):
        t = j / righe
        for i in range(seg):
            a = 2 * math.pi * i / seg + giro * t
            r = r0 + (r1 - r0) * t - cavo * (0.0, 0.75, 1.0, 0.75)[i % 4]
            v.append(kit.P(x + r * math.cos(a), z0 + (z1 - z0) * t, d + r * math.sin(a)))
    kit.add(mat, v, [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(righe) for i in range(seg)])


def mazzo(mat, foglia, x, d, z0, z1, r, seme, dietro=-0.85, bocciolo=0.092):
    """cono fitto di fiori (vasi delle facciate): un cuore liscio e tanti boccioli in giro. foglia = scultura leggera da alternare ai fiori."""
    h, k0 = z1 - z0, bocciolo / 0.092
    prof = [(0.0, 0.62 * r), (0.12 * h, 0.90 * r), (0.32 * h, 1.0 * r), (0.55 * h, 0.90 * r), (0.76 * h, 0.66 * r), (0.92 * h, 0.40 * r), (h, 0.10 * r)]
    kit.lathe(mat, x, d, z0, [(z, q * 0.93) for z, q in prof], seg=12)
    raggio = lambda t: next(ra + (rb - ra) * (t * h - za) / (zb - za) for (za, ra), (zb, rb) in zip(prof, prof[1:]) if t * h <= zb + 1e-6)
    righe = max(6, round(h / (0.165 * k0)))
    for j in range(righe):
        t = (j + 0.6) / righe
        q = raggio(min(t, 0.999))
        n = max(4, round(2 * math.pi * q / (0.215 * k0)))
        for i in range(n):
            az = 2 * math.pi * (i + 0.5 * (j % 2) + 0.13 * math.sin(seme + i * 2.7 + j)) / n
            if math.cos(az) < dietro:
                continue
            prima = volto(x, d, az)
            k, z = bocciolo + 0.016 * k0 * math.sin(seme + 5 * i + 3 * j), z0 + t * h
            if (i + 2 * j) % 5:
                kit.add(mat, [kit.P(k * math.cos(a) * w, z + k * math.sin(a) * w, q * 0.93 + e * k0) for e, w in ((-0.05, 0.60), (0.085, 1.0), (0.030, 0.42)) for a in (0.4 * math.pi * m for m in range(5))],
                        [[5 * u + m, 5 * u + (m + 1) % 5, 5 * u + 5 + (m + 1) % 5, 5 * u + 5 + m] for u in (0, 1) for m in range(5)] + [list(range(10, 15))])
            else:
                posa(mat, foglia, 0.0, z, q * 0.93 - 0.01, 0.80 * k0, 1, giro=math.pi / 2 + 0.3 * math.sin(i + j))
            kit.frame[:] = prima
