"""
Chiesa Madre dei SS. Pietro e Paolo (Galatina): facciata low-poly sulla sagoma OSM, con texture generate.
Riferimenti: foto Wikimedia Commons (CC BY-SA) "Galatina - Chiesa parrocchiale dei Ss. Pietro e Paolo - 0 Facciata.jpg",
"Galatina - Santi Pietro e Paolo.jpg", "Galatina - Chiesa dei Santi Pietro e Paolo - 2023-09-09 09-15-27 001.jpg".
Misure ricavate dalle foto in proporzione alla larghezza OSM della facciata (29 m): sono stime.

    blender -b Modelli/galatina_chiesa_madre.blend --python Modelli/galatina_chiesa_madre.py
Rigenera l'oggetto "facciata", le texture in Modelli/textures/ e salva il .blend.
Poi: blender -b Modelli/galatina_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector

# lato della facciata nella sagoma OSM (coordinate del .blend)
A, B = (-12.9, -1.3), (16.1, 1.2)
L = math.dist(A, B)
UX, UY = (B[0] - A[0]) / L, (B[1] - A[1]) / L
NX, NY = UY, -UX  # normale verso la piazza
CX, CY = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
HALF = L / 2

LOW, UP = 17.0, 25.2   # cima dei cornicioni: ordine inferiore e superiore
ATTIC = LOW + 1.3      # fascia d'attico su cui poggiano le volute
TOP_W = 7.4            # mezza larghezza dell'ordine superiore
BODY_H = LOW           # i fianchi arrivano al cornicione inferiore
NAVE_H = 22.0          # navata centrale

COLORS = {
    "pietra": (0.886, 0.745, 0.502),   # come PietraLeccese in SalentoMaterials.cs (stessa tavolozza di Modelli/kit.py)
    "zoccolo": (0.70, 0.59, 0.41),
    "legno": (0.51, 0.37, 0.235),
    "grata": (0.45, 0.38, 0.26),
    "statua": (0.93, 0.83, 0.64),
    "ombra": (0.52, 0.42, 0.27),   # fondo di nicchie e scanalature
    "ferro": (0.20, 0.20, 0.22),
    "lettere": (0.27, 0.20, 0.11),      # lettere incise dei fregi
}
TILE = {"pietra": 4.0, "zoccolo": 3.0, "legno": 1.3, "grata": 0.6, "statua": 2.0}  # metri per ripetizione
parts = {k: ([], []) for k in COLORS}


# ---- primitive ---------------------------------------------------------------
def P(x, z, d):
    """x lungo la facciata (0 = centro), z in alto, d verso la piazza."""
    return (CX + UX * x + NX * d, CY + UY * x + NY * d, z)


def add(mat, verts, faces):
    vs, fs = parts[mat]
    o = len(vs)
    vs.extend(verts)
    fs.extend([[i + o for i in f] for f in faces])


def box(mat, x0, x1, z0, z1, d0, d1):
    v = [P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    add(mat, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def prism(mat, outline, d0, d1):
    """poligono (x, z) estruso in profondità."""
    n = len(outline)
    v = [P(x, z, d0) for x, z in outline] + [P(x, z, d1) for x, z in outline]
    f = [list(range(n))[::-1], list(range(n, 2 * n))]
    f += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    add(mat, v, f)


def cyl(mat, x, d, z0, z1, r0, r1=None, seg=12):
    """cilindro / tronco di cono verticale."""
    r1 = r0 if r1 is None else r1
    v = []
    for z, r in ((z0, r0), (z1, r1)):
        v += [P(x + r * math.cos(a), z, d + r * math.sin(a)) for a in (2 * math.pi * i / seg for i in range(seg))]
    f = [list(range(seg))[::-1], list(range(seg, 2 * seg))]
    f += [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)]
    add(mat, v, f)


def arc_pts(x, z, a, b, t0=0.0, t1=math.pi, n=20):
    return [(x + a * math.cos(t), z + b * math.sin(t)) for t in (t0 + (t1 - t0) * i / n for i in range(n + 1))]


def disc(mat, x, z, r, d0, d1, seg=16):
    prism(mat, arc_pts(x, z, r, r, 0, 2 * math.pi, seg)[:-1], d0, d1)


def half_disc(mat, x, z, r, d0, d1, seg=12):
    prism(mat, arc_pts(x, z, r, r, 0, math.pi, seg), d0, d1)


def arch_band(mat, x, z, a, b, t, d0, d1, n=24, t0=0.0, t1=math.pi):
    """fascia ad arco (ellisse a, b) spessa t: a pezzi convessi."""
    out, inn = arc_pts(x, z, a, b, t0, t1, n), arc_pts(x, z, a - t, b - t, t0, t1, n)
    for i in range(n):
        prism(mat, [out[i], inn[i], inn[i + 1], out[i + 1]], d0, d1)


def lathe(mat, x, d, z, profile, k=1.0, seg=14, squash=1.0, folds=None):
    """solido di rotazione: profile = [(altezza, raggio)]; squash schiaccia la profondità;
    folds = (numero, ampiezza, altezza): pieghe del panneggio che svaniscono salendo."""
    v = []
    for h, r in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = r
            if folds and h < folds[2]:
                rr *= 1 + folds[1] * (1 - h / folds[2]) * math.cos(folds[0] * a)
            v.append(P(x + rr * k * math.cos(a), z + h * k, d + rr * k * squash * math.sin(a)))
    n = len(profile)
    f = [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
    for j in range(n - 1):
        f += [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for i in range(seg)]
    add(mat, v, f)


_font = None


def inscription(text, x0, x1, zc, hmax, d):
    """lettere capitali incise: il testo diventa una mesh piatta, scalata per stare tra x0 e x1."""
    global _font
    if _font is None:
        path = "C:/Windows/Fonts/times.ttf"
        _font = bpy.data.fonts.load(path) if os.path.exists(path) else False
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = text
    cu.resolution_u = 1
    if _font:
        cu.font = _font
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    sc = min(hmax / (max(ys) - min(ys)), (x1 - x0) / (max(xs) - min(xs)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    add("lettere", [P((x0 + x1) / 2 + (v.co.x - cx) * sc, zc + (v.co.y - cy) * sc, d) for v in me.vertices],
        [list(p.vertices) for p in me.polygons])
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)


def dentils(x0, x1, z0, z1, d0, d1, pitch=0.42, w=0.2):
    n = int((x1 - x0) / pitch)
    for i in range(n):
        cx = x0 + (x1 - x0) * (i + 0.5) / n
        box("pietra", cx - w / 2, cx + w / 2, z0, z1, d0, d1)


def leaf(mat, x, z, ang, ln, w, d0, d1):
    """foglia d'acanto: sagoma seghettata lungo un asse inclinato di ang."""
    side = [(0.0, 0.0), (0.25, 0.5), (0.4, 0.3), (0.55, 0.45), (0.72, 0.22), (0.85, 0.3), (1.0, 0.0)]
    pts = side + [(t, -o) for t, o in side[-2:0:-1]]
    c, s = math.cos(ang), math.sin(ang)
    prism(mat, [(x + (t * ln) * c - (o * w) * s, z + (t * ln) * s + (o * w) * c) for t, o in pts], d0, d1)


def crown(x, z, w, d0, d1, mat="pietra", n=5):
    """corona: fascia e fioroni con le perle."""
    box(mat, x - w / 2, x + w / 2, z, z + w * 0.16, d0, d1)
    dm = (d0 + d1) / 2
    for i in range(n):
        cx = x + w * (i / (n - 1) - 0.5) * 0.88
        hh = w * (0.42 if i % 2 == 0 else 0.3)
        prism(mat, [(cx - w * 0.07, z + w * 0.16), (cx + w * 0.07, z + w * 0.16), (cx + w * 0.03, z + hh * 0.75),
                    (cx - w * 0.03, z + hh * 0.75)], d0, d1)
        ball(mat, cx, z + hh * 0.86, dm, w * 0.06, 6)
        for c in (-1, 1):
            ball(mat, cx + c * w * 0.075, z + hh * 0.62, dm, w * 0.045, 6)


def crossed_keys(x, z, sc, d, mat="pietra"):
    """le chiavi di S. Pietro incrociate, con gli ingegni in alto."""
    for s in (-1, 1):
        bow, tip = (x - s * 0.42 * sc, z - 0.4 * sc), (x + s * 0.42 * sc, z + 0.44 * sc)
        tube(mat, (bow[0], bow[1], d), (tip[0], tip[1], d), 0.045 * sc, seg=6)
        arch_band(mat, bow[0] - s * 0.1 * sc, bow[1] - 0.1 * sc, 0.16 * sc, 0.16 * sc, 0.06 * sc,
                  d - 0.04 * sc, d + 0.04 * sc, 10, 0, 2 * math.pi)                          # impugnatura
        dx, dz, px, pz = s * 0.707, 0.707, s * 0.707, -0.707
        q = [tip, (tip[0] + px * 0.2 * sc, tip[1] + pz * 0.2 * sc),
             (tip[0] + px * 0.2 * sc - dx * 0.18 * sc, tip[1] + pz * 0.2 * sc - dz * 0.18 * sc),
             (tip[0] - dx * 0.18 * sc, tip[1] - dz * 0.18 * sc)]
        prism(mat, q, d - 0.035 * sc, d + 0.035 * sc)                                       # ingegno


def ball(mat, x, z, d, r, seg=12):
    lathe(mat, x, d, z - r, [(r * (1 - math.cos(t)), r * math.sin(t)) for t in (math.pi * i / 6 for i in range(1, 6))], seg=seg)


def tube(mat, p0, p1, r0, r1=None, seg=8):
    """cilindro tra due punti (x, z, d): braccia, bastoni."""
    r1 = r0 if r1 is None else r1
    ax = [b - a for a, b in zip(p0, p1)]
    ln = math.sqrt(sum(c * c for c in ax))
    ax = [c / ln for c in ax]
    ref = (0, 1, 0) if abs(ax[1]) < 0.9 else (1, 0, 0)
    u = [ax[1] * ref[2] - ax[2] * ref[1], ax[2] * ref[0] - ax[0] * ref[2], ax[0] * ref[1] - ax[1] * ref[0]]
    ul = math.sqrt(sum(c * c for c in u))
    u = [c / ul for c in u]
    w = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    v = []
    for p, r in ((p0, r0), (p1, r1)):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append(P(*(p[j] + r * (math.cos(a) * u[j] + math.sin(a) * w[j]) for j in range(3))))
    f = [list(range(seg))[::-1], list(range(seg, 2 * seg))]
    f += [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)]
    add(mat, v, f)


def spiral(mat, x, z, r, d0, d1, s=1, turns=1.6, t=0.2):
    """ricciolo a spirale in rilievo."""
    n = int(turns * 18)
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        rr = r * (1 - 0.8 * i / n)
        pts.append(((x + s * rr * math.cos(a), z - rr * math.sin(a)),
                    (x + s * (rr - t * rr / r - 0.04) * math.cos(a), z - (rr - t * rr / r - 0.04) * math.sin(a))))
    for (o0, i0), (o1, i1) in zip(pts, pts[1:]):
        prism(mat, [o0, i0, i1, o1], d0, d1)


# ---- elementi ----------------------------------------------------------------
BODY_PROFILE = [(0.0, 0.30), (0.06, 0.31), (0.35, 0.25), (0.62, 0.215), (0.82, 0.20), (0.98, 0.235),
                (1.10, 0.27), (1.18, 0.20), (1.24, 0.09), (1.29, 0.075)]
HEAD_PROFILE = [(1.27, 0.07), (1.34, 0.125), (1.43, 0.14), (1.52, 0.115), (1.58, 0.05)]


def statue(x, z, d, h=1.7, pose="santo", s=1):
    """figura panneggiata con testa, braccia e attributo. pose: santo, prega (Immacolata), chiavi (S. Pietro),
    bambino (S. Giuseppe), vescovo, spada (S. Paolo), angelo. s = -1 la specchia."""
    k = h / 1.72
    box("statua", x - 0.33 * k, x + 0.33 * k, z, z + 0.1 * k, d - 0.26 * k, d + 0.26 * k)   # plinto
    zb = z + 0.1 * k
    lathe("statua", x, d, zb, BODY_PROFILE, k, 20, 0.72, (7, 0.09, 0.95))
    lathe("statua", x, d, zb, HEAD_PROFILE, k, 12, 0.9)
    tube("statua", (x, zb + 1.47 * k, d + 0.11 * k), (x, zb + 1.41 * k, d + 0.165 * k), 0.012 * k, 0.03 * k, 5)   # naso

    def pt(px, pz, pd):
        return (x + s * px * k, zb + pz * k, d + pd * k)

    def arm(side, hand):
        elbow = pt(side * 0.33, 0.80, 0.08)
        tube("statua", pt(side * 0.25, 1.08, 0.0), elbow, 0.075 * k, 0.065 * k)
        tube("statua", elbow, pt(*hand), 0.065 * k, 0.05 * k)

    def staff(px, pd, top, r=0.022):
        tube("statua", pt(px, 0.0, pd), pt(px, top, pd), r * k)

    def book(px, pz, pd):
        cx, cz, cd = pt(px, pz, pd)
        box("statua", cx - 0.1 * k, cx + 0.1 * k, cz - 0.13 * k, cz + 0.13 * k, cd, cd + 0.07 * k)

    if pose == "prega":
        arm(1, (0.03, 1.0, 0.27))
        arm(-1, (-0.03, 1.0, 0.27))
        lathe("statua", x, d, zb, [(1.55, 0.11), (1.60, 0.12), (1.68, 0.15)], k, 8)       # corona
        out = arc_pts(x, zb + 0.28 * k, 0.5 * k, 0.3 * k, math.pi, 2 * math.pi, 8)        # falce di luna
        inn = arc_pts(x, zb + 0.36 * k, 0.42 * k, 0.26 * k, math.pi, 2 * math.pi, 8)
        for i in range(8):
            prism("statua", [out[i], out[i + 1], inn[i + 1], inn[i]], d + 0.2 * k, d + 0.3 * k)
        for c in (-1, 1):                                                                # putti ai piedi
            ball("statua", x + c * 0.48 * k, zb + 0.5 * k, d + 0.12 * k, 0.09 * k, 8)
            lathe("statua", x + c * 0.48 * k, d + 0.12 * k, zb + 0.08 * k, [(0, 0.07), (0.15, 0.11), (0.33, 0.07)], k, 8)
    elif pose == "chiavi":
        arm(1, (0.36, 1.12, 0.2))
        tube("statua", pt(0.36, 0.92, 0.22), pt(0.36, 1.42, 0.22), 0.022 * k)             # chiave
        tube("statua", pt(0.29, 1.42, 0.22), pt(0.43, 1.42, 0.22), 0.05 * k, 0.05 * k, 8)
        arm(-1, (-0.12, 0.95, 0.22))
        book(-0.12, 0.95, 0.24)
    elif pose == "bambino":
        arm(-1, (-0.1, 0.93, 0.26))
        tube("statua", pt(-0.08, 0.86, 0.27), pt(-0.2, 1.05, 0.27), 0.06 * k, 0.075 * k)   # il Bambino
        bx, bz, bd = pt(-0.22, 1.16, 0.27)
        ball("statua", bx, bz, bd, 0.075 * k, 8)
        arm(1, (0.38, 0.9, 0.15))
        staff(0.38, 0.15, 1.75)                                                          # bastone fiorito
        fx, fz, fd = pt(0.38, 1.8, 0.15)
        ball("statua", fx, fz, fd, 0.07 * k, 6)
    elif pose == "vescovo":
        lathe("statua", x, d, zb, [(1.54, 0.12), (1.64, 0.145), (1.86, 0.02)], k, 8, 0.5)  # mitra
        arm(1, (0.28, 1.25, 0.2))                                                        # benedice
        arm(-1, (-0.38, 0.9, 0.15))
        staff(-0.38, 0.15, 1.8)                                                          # pastorale
        tube("statua", pt(-0.38, 1.8, 0.15), pt(-0.28, 1.92, 0.15), 0.022 * k)
        tube("statua", pt(-0.28, 1.92, 0.15), pt(-0.2, 1.82, 0.15), 0.022 * k)
    elif pose == "spada":
        arm(1, (0.3, 0.78, 0.2))
        tube("statua", pt(0.3, 0.0, 0.22), pt(0.3, 0.98, 0.22), 0.028 * k)               # spada puntata a terra
        tube("statua", pt(0.2, 0.8, 0.22), pt(0.4, 0.8, 0.22), 0.022 * k)
        arm(-1, (-0.12, 0.95, 0.22))
        book(-0.12, 0.95, 0.24)
    elif pose == "angelo":
        for c in (-1, 1):                                                                # ali
            wing = [(x + c * 0.08 * k, zb + 1.15 * k), (x + c * 0.5 * k, zb + 1.55 * k), (x + c * 0.62 * k, zb + 1.1 * k),
                    (x + c * 0.3 * k, zb + 0.65 * k)]
            prism("statua", wing[::c], d - 0.14 * k, d - 0.06 * k)
        arm(1, (0.3, 1.2, 0.2))
        tube("statua", pt(0.3, 0.4, 0.25), pt(0.3, 1.95, 0.15), 0.02 * k)                # asta
        arm(-1, (-0.3, 0.7, 0.15))
    else:
        arm(1, (0.05, 1.0, 0.25))                                                        # mano sul petto
        arm(-1, (-0.3, 0.72, 0.18))
        book(-0.3, 0.66, 0.2)


def cherub(x, z):
    """testa d'angelo con le ali."""
    ball("statua", x, z, 0.14, 0.16, 8)
    for s in (-1, 1):
        wing = [(x + s * 0.1, z - 0.06), (x + s * 0.32, z + 0.2), (x + s * 0.64, z + 0.24), (x + s * 0.52, z + 0.02),
                (x + s * 0.3, z - 0.14)]
        prism("statua", wing[::s], 0.0, 0.1)
        prism("statua", [(x + s * 0.12, z - 0.1), (x + s * 0.42, z - 0.12), (x + s * 0.2, z - 0.26)][::s], 0.0, 0.07)


def niche(x, z, w=1.1, h=2.0, cherubim=True, pose="santo", s=1):
    r = w / 2
    zc = z + h - r
    box("ombra", x - r, x + r, z, zc, 0.0, 0.04)                                # fondo in ombra
    half_disc("ombra", x, zc, r, 0.0, 0.04)
    for i in range(1, 8):                                                      # costole della conchiglia
        t = math.pi * i / 8
        prism("pietra", [(x, zc + 0.04), (x + r * 0.96 * math.cos(t - 0.1), zc + r * 0.96 * math.sin(t - 0.1)),
                         (x + r * 0.96 * math.cos(t + 0.1), zc + r * 0.96 * math.sin(t + 0.1))], 0.04, 0.08)
    for c in (-1, 1):
        box("pietra", x + c * r, x + c * (r + 0.14), z, zc, 0.0, 0.22)          # stipiti
    arch_band("pietra", x, zc, r + 0.14, r + 0.14, 0.14, 0.0, 0.22, 8)          # arco
    box("pietra", x - 0.1, x + 0.1, zc + r + 0.02, zc + r + 0.28, 0.0, 0.3)     # chiave dell'arco
    box("pietra", x - r - 0.3, x + r + 0.3, z - 0.22, z, 0.0, 0.42)             # mensola
    box("pietra", x - r - 0.15, x + r + 0.15, z - 0.4, z - 0.22, 0.0, 0.28)
    statue(x, z, 0.2, (h - 0.25) * 0.92, pose, s)
    if cherubim:
        cherub(x, z + h + 0.5)


def pigna(x, z, d=0.0, s=1.0):
    """pinnacolo a pigna su piedistallo: il corpo ha le scaglie accennate da anelli."""
    box("pietra", x - 0.5 * s, x + 0.5 * s, z, z + 1.3 * s, d - 0.5 * s, d + 0.5 * s)
    box("pietra", x - 0.6 * s, x + 0.6 * s, z + 1.3 * s, z + 1.5 * s, d - 0.6 * s, d + 0.6 * s)
    lathe("pietra", x, d, z + 1.5 * s, [(0, 0.3), (0.1, 0.2), (0.25, 0.2), (0.3, 0.32)], s)
    prof = []
    for i in range(13):
        u = i / 12
        env = 0.6 * math.sin(math.pi * (0.16 + 0.8 * u)) ** 0.9
        prof.append((0.3 + 1.9 * u, env * (1.0 if i % 2 == 0 else 0.9)))
    lathe("pietra", x, d, z + 1.5 * s, prof, s)
    ball("pietra", x, z + 3.75 * s, d, 0.09 * s, 6)


def column(x, d, z0, z1, r, seg=16):
    """colonna con base, fascia decorata a un terzo e capitello corinzio."""
    h = z1 - z0
    lathe("pietra", x, d, z0, [
        (0, r * 1.3), (0.08, r * 1.35), (0.16, r * 1.08), (0.2, r),
        (h * 0.3, r * 0.98), (h * 0.3 + 0.03, r * 1.2), (h * 0.3 + 0.2, r * 1.2), (h * 0.3 + 0.23, r * 0.95),
        (h - 0.64, r * 0.85), (h - 0.6, r * 1.02), (h - 0.42, r * 0.95), (h - 0.38, r * 1.2),
        (h - 0.14, r * 1.45), (h - 0.1, r * 1.55), (h, r * 1.55)], 1.0, seg)


def entablature(x0, x1, top, h, d=0.0):
    """architrave, fregio (più scuro, con l'iscrizione) e cornice a gradini; top = cima della cornice."""
    box("pietra", x0, x1, top - h, top - h * 0.72, d, d + 0.5)
    box("pietra", x0, x1, top - h * 0.72, top - h * 0.30, d, d + 0.38)
    box("pietra", x0 - 0.1, x1 + 0.1, top - h * 0.30, top - h * 0.18, d, d + 0.6)
    box("pietra", x0 - 0.25, x1 + 0.25, top - h * 0.18, top - h * 0.08, d, d + 0.85)
    box("pietra", x0 - 0.4, x1 + 0.4, top - h * 0.08, top, d, d + 1.05)
    dentils(x0, x1, top - h * 0.30 - 0.16, top - h * 0.30, d + 0.38, d + 0.52)


def pilaster(x0, x1, z0, z1, cap=1.0, flutes=0):
    s = 1 if x1 > x0 else -1
    x0, x1 = min(x0, x1), max(x0, x1)
    box("pietra", x0 - 0.1, x1 + 0.1, z0, z0 + 0.5, 0.0, 0.6)                   # base
    box("pietra", x0, x1, z0 + 0.5, z1 - cap, 0.0, 0.45)                        # fusto
    for i in range(flutes):                                                    # scanalature
        fx = x0 + (x1 - x0) * (i + 0.5) / flutes
        box("ombra", fx - 0.07, fx + 0.07, z0 + 0.9, z1 - cap - 0.3, 0.45, 0.46)
    box("pietra", x0 - 0.08, x1 + 0.08, z1 - cap, z1 - cap * 0.55, 0.0, 0.55)   # capitello
    box("pietra", x0 - 0.22, x1 + 0.22, z1 - cap * 0.55, z1, 0.0, 0.72)
    n = max(3, int((x1 - x0) / 0.4))
    for i in range(n):                                                          # foglie del capitello
        leaf("pietra", x0 + (x1 - x0) * (i + 0.5) / n, z1 - cap, math.pi / 2, cap * 0.5, 0.3, 0.55, 0.62)
    for xx in (x0 - 0.1, x1 + 0.1):                                            # volute del capitello
        disc("pietra", xx, z1 - cap * 0.4, cap * 0.22, 0.6, 0.8, 8)


def window(x, z0, w, h, arched=False):
    box("pietra", x - w / 2 - 0.35, x + w / 2 + 0.35, z0 - 0.3, z0 + h + 0.3, 0.0, 0.25)    # cornice
    box("grata", x - w / 2, x + w / 2, z0, z0 + h, 0.25, 0.27)
    top = z0 + h
    if arched:
        half_disc("pietra", x, top, w / 2 + 0.35, 0.0, 0.25)
        half_disc("grata", x, top, w / 2, 0.25, 0.27)
        top += w / 2
    for s in (-1, 1):                                                                      # colonnine
        cyl("pietra", x + s * (w / 2 + 0.55), 0.3, z0 - 0.3, z0 + h + 0.3, 0.14, 0.12, 6)
    box("pietra", x - w / 2 - 0.8, x + w / 2 + 0.8, z0 - 0.6, z0 - 0.3, 0.0, 0.55)          # davanzale
    box("pietra", x - w / 2 - 0.5, x + w / 2 + 0.5, z0 - 0.95, z0 - 0.6, 0.0, 0.35)
    box("pietra", x - w / 2 - 0.85, x + w / 2 + 0.85, top + 0.3, top + 0.6, 0.0, 0.6)       # cimasa
    for s in (-1, 1):                                                                      # mensole sotto il davanzale
        box("pietra", x + s * (w / 2 + 0.15), x + s * (w / 2 + 0.45), z0 - 1.35, z0 - 0.95, 0.0, 0.3)
    if not arched:
        broken_pediment(x, top + 0.6, w / 2 + 0.7, 0.3, 0.55, 0.05, 0.45)
        cherub(x, top + 0.95)
    return top + 0.6


def door(x, w, h, frame=0.4):
    box("pietra", x - w / 2 - frame, x + w / 2 + frame, 0, h + frame, 0.0, 0.3)
    box("legno", x - w / 2, x + w / 2, 0, h, 0.3, 0.32)


def broken_pediment(x, z, half, gap, rise, d0=0.1, d1=0.8):
    """timpano spezzato con volute, come sui portali."""
    for s in (-1, 1):
        pts = [(x + s * half, z), (x + s * gap, z), (x + s * gap, z + rise * 0.8), (x + s * half, z + rise * 0.22)]
        prism("pietra", pts[::-s], d0, d1)
        disc("pietra", x + s * (gap + rise * 0.1), z + rise * 0.78, rise * 0.34, d0, d1, 10)   # ricciolo in cima
        spiral("pietra", x + s * (gap + rise * 0.1), z + rise * 0.78, rise * 0.33, d1, d1 + 0.08, -s, 1.3, rise * 0.1)


# ---- gradinata e ordine inferiore -------------------------------------------
box("pietra", -HALF - 1, HALF + 1, -1.0, 0.0, 0.0, 3.6)
for i in range(5):
    box("pietra", -HALF - 1, HALF + 1, -0.85 + i * 0.17, -0.68 + i * 0.17, 0.0, 3.6 - i * 0.5)

box("pietra", -HALF, HALF, 0, LOW, -1.5, 0.0)            # muro
box("zoccolo", -HALF, HALF, 0, 1.3, 0.0, 0.15)           # zoccolo in carparo
ENT = 2.6
entablature(-HALF, HALF, LOW, ENT)
# iscrizione dedicatoria del 1633, letta dalle foto (le lettere tra parentesi sono rovinate sull'originale):
# PRIN[CIPI A]POSTOLOR[VM] - ORDO SACER ET CIVES GALATINAE VRBIS REAEDIFICAVERE - AÑO DÑI MDCXXX[III]
FZ = LOW - ENT * 0.56
inscription("PRINCIPI APOSTOLORVM", -11.9, -7.6, FZ, 0.5, 0.395)
inscription("ORDO SACER ET CIVES GALATINAE VRBIS REAEDIFICAVERE", -5.1, 5.1, FZ, 0.5, 0.395)
inscription("AÑO DÑI MDCXXXIII", 7.6, 11.9, FZ, 0.5, 0.395)
for ex in (-13.95, -12.8, -6.3, 6.3, 12.8, 13.95):                     # chiavi incrociate sopra le lesene
    crossed_keys(ex, FZ - 0.08, 0.5, 0.42)
    crown(ex, FZ + 0.2, 0.3, 0.38, 0.44, n=3)
for s in (-1, 1):
    pilaster(s * 12.2, s * HALF, 0, LOW - ENT, 1.1)      # lesene d'angolo
    pilaster(s * 5.4, s * 7.2, 0, LOW - ENT, 1.1)        # lesene della campata centrale

# portale maggiore
door(0, 2.6, 5.5)
for s in (-1, 1):
    box("zoccolo", s * 1.7, s * 3.15, 0, 1.4, 0.0, 0.85)                  # basamenti
    for cx in (1.97, 2.8):
        column(s * cx, 0.5, 1.4, 6.3, 0.27)                               # colonne binate
    box("pietra", s * 1.55, s * 3.25, 6.3, 6.9, 0.0, 0.95)                # trabeazione sporgente
    statue(s * 2.45, 8.0, 0.5, 1.15, "angelo", s)                         # angeli sul timpano
    niche(s * 4.35, 6.4, 1.0, 2.1, True, "chiavi" if s < 0 else "bambino")   # S. Pietro e S. Giuseppe
box("pietra", -1.6, 1.6, 6.3, 6.9, 0.0, 0.6)
broken_pediment(0, 6.9, 3.3, 1.2, 1.5)
prism("pietra", [(-0.5, 7.5), (0, 7.05), (0.5, 7.5), (0.55, 8.05), (-0.55, 8.05)], 0.3, 0.6)             # stemma del portale
prism("statua", [(-0.36, 7.55), (0, 7.22), (0.36, 7.55), (0.4, 7.92), (-0.4, 7.92)], 0.6, 0.66)
niche(0, 8.2, 1.3, 2.5, True, "prega")                                     # Immacolata

# campate laterali
for s in (-1, 1):
    x = s * 9.7
    door(x, 1.9, 3.9, 0.45)
    for c in (-1, 1):
        column(x + c * 1.25, 0.4, 0.9, 4.2, 0.15, 8)                      # colonnine
        box("zoccolo", x + c * 1.0, x + c * 1.5, 0, 0.9, 0.0, 0.65)
    box("pietra", x - 1.6, x + 1.6, 4.35, 4.75, 0.0, 0.7)
    broken_pediment(x, 4.75, 1.6, 0.55, 0.8, 0.1, 0.6)
    niche(x, 5.9, 0.95, 2.0, False, "santo" if s < 0 else "vescovo", s)   # santi sopra le porte
    window(x, 9.6, 1.6, 2.5)

# ---- ordine superiore ---------------------------------------------------------
box("pietra", -HALF, HALF, LOW, ATTIC, -1.2, 0.0)                         # attico
box("pietra", -HALF - 0.1, HALF + 0.1, ATTIC - 0.2, ATTIC, 0.0, 0.25)
box("pietra", -TOP_W, TOP_W, ATTIC, UP, -1.2, 0.0)
box("pietra", -TOP_W + 0.6, TOP_W - 0.6, LOW, NAVE_H, -44.0, -1.2)        # navata centrale
prism("zoccolo", [(-7.2, NAVE_H), (7.2, NAVE_H), (0, NAVE_H + 1.5)], -44.2, -1.2)   # tetto a due falde
for s in (-1, 1):
    box("pietra", s * 6.8, s * 7.2, NAVE_H - 0.4, NAVE_H, -44.0, -1.2)    # cornice della navata
    for k in range(6):                                                    # finestre alte della navata
        dk = -5.0 - k * 7.0
        box("pietra", s * 6.8, s * 6.95, 18.3, 20.9, dk - 1.0, dk + 1.0)
        box("ferro", s * 6.95, s * 6.97, 18.6, 20.6, dk - 0.7, dk + 0.7)
ENT2 = 1.8
entablature(-TOP_W, TOP_W, UP, ENT2)
# iscrizione del completamento (1770), letta dalle foto
inscription("INCHOATVM OLIM OPVS TANDEM PIETATE CIVIVM PERFECTVM A·D·1770 D·ANGELO VERNALEÕE SYNDICO",
            -7.0, 7.0, UP - ENT2 * 0.57, 0.36, 0.395)
WING_A, WING_H = 4.0, UP - ENT2 - 0.6 - ATTIC
for s in (-1, 1):
    pilaster(s * 5.6, s * TOP_W, ATTIC, UP - ENT2, 0.9, 3)                # lesene scanalate
    # ali a voluta: profilo concavo dall'ordine superiore fino al ricciolo
    prof = [(s * TOP_W, ATTIC)] + [
        (s * (TOP_W + WING_A * (1 - math.sin(a))), ATTIC + WING_H * (1 - math.cos(a)))
        for a in (math.pi / 2 * i / 8 for i in range(9))]
    prism("pietra", prof if s < 0 else prof[::-1], -0.9, 0.0)
    sx = s * (TOP_W + WING_A + 0.7)
    disc("pietra", sx, ATTIC + 1.1, 1.1, -0.9, 0.15)                      # ricciolo
    spiral("pietra", sx, ATTIC + 1.1, 1.05, 0.15, 0.4, s)
    disc("pietra", sx, ATTIC + 1.1, 0.2, 0.15, 0.5, 8)
    disc("pietra", s * (TOP_W + WING_A - 0.9), ATTIC + 0.55, 0.55, -0.9, 0.3, 10)
    pigna(sx, ATTIC + 2.1, -0.35, 0.8)
    niche(s * 3.9, ATTIC + 1.3, 1.0, 2.0, True, "santo" if s < 0 else "spada", s)

wtop = window(0, ATTIC + 0.9, 2.0, 2.0, arched=True)                      # finestrone
for s in (-1, 1):                                                          # fiamme ai lati del rosone
    cyl("pietra", s * 1.6, 0.3, wtop, wtop + 0.7, 0.2, 0.03, 6)
disc("pietra", 0, wtop + 0.55, 0.62, 0.0, 0.3)                            # rosone
disc("grata", 0, wtop + 0.55, 0.45, 0.3, 0.32)
for i in range(8):                                                        # raggi del rosone
    t = math.pi * i / 4
    c, sn = math.cos(t), math.sin(t)
    prism("pietra", [(-0.03 * sn, wtop + 0.55 + 0.03 * c), (0.03 * sn, wtop + 0.55 - 0.03 * c),
                     (0.45 * c + 0.03 * sn, wtop + 0.55 + 0.45 * sn - 0.03 * c),
                     (0.45 * c - 0.03 * sn, wtop + 0.55 + 0.45 * sn + 0.03 * c)], 0.32, 0.36)
disc("pietra", 0, wtop + 0.55, 0.1, 0.32, 0.4, 8)

# ---- frontone curvo, stemma, pigne, croce --------------------------------------
PA, PB = TOP_W - 0.1, 4.8
prism("pietra", arc_pts(0, UP, PA, PB), -1.0, 0.0)                        # timpano
arch_band("pietra", 0, UP, PA + 0.25, PB + 0.25, 0.6, 0.0, 0.75)          # cornice curva
arch_band("zoccolo", 0, UP, PA - 0.35, PB - 0.35, 0.25, 0.0, 0.3)
for i in range(0, 80, 2):                                                 # dentelli lungo la cornice curva
    t0 = math.pi * (i + 0.5) / 80
    arch_band("pietra", 0, UP, PA - 0.6, PB - 0.6, 0.18, 0.0, 0.2, 1, t0, t0 + math.pi / 80)

# stemma di Galatina: civetta coronata sotto le chiavi di S. Pietro incrociate, in cartiglio con corona
SZ = UP + 2.0
prism("pietra", arc_pts(0, SZ, 1.02, 1.25, 0, 2 * math.pi, 28)[:-1], 0.0, 0.28)      # cartiglio
prism("statua", arc_pts(0, SZ, 0.8, 1.02, 0, 2 * math.pi, 28)[:-1], 0.28, 0.36)      # campo ovale
arch_band("pietra", 0, SZ, 0.88, 1.1, 0.09, 0.28, 0.46, 28, 0, 2 * math.pi)          # bordo
crossed_keys(0, SZ + 0.38, 1.05, 0.45)
lathe("pietra", 0, 0.38, SZ - 0.92, [(0, 0.08), (0.06, 0.19), (0.22, 0.27), (0.4, 0.25), (0.5, 0.22), (0.58, 0.25),
                                    (0.7, 0.27), (0.8, 0.2), (0.86, 0.07)], 1.0, 14, 0.55)       # civetta
for s in (-1, 1):
    disc("pietra", s * 0.115, SZ - 0.27, 0.095, 0.4, 0.55, 10)                        # occhi
    disc("ferro", s * 0.115, SZ - 0.27, 0.05, 0.55, 0.57, 8)
    prism("pietra", [(s * 0.1, SZ - 0.12), (s * 0.27, SZ - 0.13), (s * 0.24, SZ + 0.03)][::s], 0.38, 0.5)    # ciuffi
    prism("pietra", [(s * 0.2, SZ - 0.5), (s * 0.34, SZ - 0.75), (s * 0.24, SZ - 0.84)][::s], 0.4, 0.52)   # ali
prism("pietra", [(-0.045, SZ - 0.33), (0.045, SZ - 0.33), (0, SZ - 0.45)], 0.5, 0.6)  # becco
crown(0, SZ - 0.07, 0.36, 0.42, 0.52)                                                # coroncina della civetta
crown(0, SZ + 1.32, 1.5, 0.05, 0.4)                                                  # corona sopra lo scudo
for s in (-1, 1):
    for sz, sr, sd in ((SZ + 1.12, 0.36, s), (SZ - 1.2, 0.34, -s)):                   # cartocci
        disc("pietra", s * 0.62, sz, sr + 0.01, 0.0, 0.2, 14)
        spiral("pietra", s * 0.62, sz, sr, 0.2, 0.34, sd, 1.3, 0.11)
    for ang, ln in ((0.45, 0.7), (-0.45, 0.7)):         # foglie d'acanto
        leaf("pietra", s * 1.0, SZ, (ang if s > 0 else math.pi - ang), ln, 0.42, 0.0, 0.26)
    # cornucopia: corno che si allarga e rovescia frutti e foglie
    horn = [(s * (1.15 + 1.9 * u), SZ - 1.05 + 0.75 * u * u, 0.2) for u in (i / 6 for i in range(7))]
    for i in range(6):
        tube("pietra", horn[i], horn[i + 1], 0.07 + 0.065 * i, 0.07 + 0.065 * (i + 1), 10)
    for fx, fz, fr in ((3.25, -0.2, 0.3), (3.75, 0.15, 0.27), (3.6, -0.6, 0.25), (4.15, -0.3, 0.26), (4.35, 0.25, 0.23),
                       (3.95, 0.65, 0.23), (3.35, 0.45, 0.24), (4.75, -0.15, 0.2), (4.6, -0.7, 0.2), (4.05, -0.9, 0.2),
                       (4.85, 0.35, 0.17)):
        ball("pietra", s * fx, SZ + fz, 0.14, fr, 10)
    for ang, lx, lz in ((1.2, 3.5, 0.6), (0.7, 4.3, 0.5), (0.1, 4.7, 0.0), (-0.6, 4.7, -0.7), (1.7, 3.0, 0.5), (-1.2, 3.9, -1.0)):
        leaf("pietra", s * lx, SZ + lz, (ang if s > 0 else math.pi - ang), 0.7, 0.34, 0.0, 0.14)
    box("ferro", s * 5.55, s * 6.25, UP + 0.12, UP + 0.95, 0.0, 0.02)                # finestrelle ad arco
    half_disc("ferro", s * 5.9, UP + 0.95, 0.35, 0.0, 0.02)
    arch_band("pietra", s * 5.9, UP + 0.95, 0.47, 0.47, 0.12, 0.0, 0.12, 10)
    pigna(s * (TOP_W - 0.9), UP, -0.6, 1.5)                               # pigne dietro le estremità del frontone
TOPZ = UP + PB + 0.25
box("pietra", -1.1, 1.1, TOPZ - 0.3, TOPZ + 0.5, -0.9, 0.5)               # fastigio
cyl("pietra", 0, -0.2, TOPZ + 0.5, TOPZ + 1.0, 0.95, 0.9, 10)
cyl("pietra", 0, -0.2, TOPZ + 1.0, TOPZ + 1.9, 0.9, 0.3, 10)              # cupolino
ball("pietra", 0, TOPZ + 2.15, -0.2, 0.3)
box("ferro", -0.05, 0.05, TOPZ + 2.4, TOPZ + 4.6, -0.25, -0.15)           # croce con banderuola
box("ferro", -0.55, 0.55, TOPZ + 3.7, TOPZ + 3.8, -0.25, -0.15)
box("ferro", 0.05, 0.6, TOPZ + 4.2, TOPZ + 4.5, -0.21, -0.19)


# ---- fianchi e retro: zoccolo, cornicione e oculi lungo tutta la sagoma OSM ------
body = bpy.data.objects["galatina_chiesa_madre"]
floor = next(p for p in body.data.polygons if all(body.data.vertices[i].co.z < 0.01 for i in p.vertices))
ring = [(body.data.vertices[i].co.x, body.data.vertices[i].co.y) for i in floor.vertices]
if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1])) < 0:
    ring.reverse()                                       # antiorario: l'esterno resta a destra di ogni lato
facade_frame = (CX, CY, UX, UY, NX, NY)
for p, q in zip(ring, ring[1:] + ring[:1]):
    le = math.dist(p, q)
    if le < 3 or (math.dist(p, A) < 0.3 and math.dist(q, B) < 0.3):
        continue                                         # lati corti e facciata
    UX, UY = (q[0] - p[0]) / le, (q[1] - p[1]) / le
    NX, NY = UY, -UX
    CX, CY = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    h = le / 2
    box("zoccolo", -h, h, 0, 1.3, 0.0, 0.12)
    box("pietra", -h, h, BODY_H - 1.0, BODY_H - 0.5, 0.0, 0.25)
    box("pietra", -h - 0.2, h + 0.2, BODY_H - 0.5, BODY_H, 0.0, 0.5)
    if le >= 10:
        n = int(le // 7)
        for i in range(n):
            ox = -h + le * (i + 0.5) / n
            disc("pietra", ox, 12.5, 1.0, 0.0, 0.18)     # oculo
            disc("ferro", ox, 12.5, 0.65, 0.18, 0.2, 12)
CX, CY, UX, UY, NX, NY = facade_frame


# ---- texture generate ----------------------------------------------------------
def textures():
    rng = np.random.default_rng(7)
    out = {}

    def base(name, n):
        return np.ones((n, n, 3)) * np.array(COLORS[name])

    # pietra leccese a conci: 12 filari sfalsati, giunti scuri, ogni concio con tono suo
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    course = y * 12 // n
    xo = (x + (course % 2) * (n // 10) + course * 37) % n
    block = xo * 5 // n
    tone = 1 + rng.uniform(-0.06, 0.05, (12, 5))[course, block]
    joint = ((y * 12 % n) < 26) | ((xo * 5 % n) < 11)
    grain = np.kron(rng.uniform(-0.03, 0.03, (64, 64)), np.ones((8, 8))) + np.kron(rng.uniform(-0.05, 0.04, (8, 8)), np.ones((64, 64)))
    t = base("pietra", n) * (tone + grain + rng.uniform(-0.012, 0.012, (n, n)))[..., None]
    t[joint] *= 0.86
    out["pietra"] = t

    # zoccolo in carparo: più scuro e butterato
    n = 256
    stain = np.kron(rng.uniform(-0.10, 0.08, (16, 16)), np.ones((16, 16)))
    t = base("zoccolo", n) * (1 + stain + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    t[rng.random((n, n)) < 0.07] *= 0.68
    t[(np.mgrid[0:n, 0:n][0] % 64) < 2] *= 0.8
    out["zoccolo"] = t

    # portone in legno a riquadri, schiarito dal sole
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    px, py = x % 128, y % 128
    grain = np.tile(rng.uniform(-0.10, 0.10, (1, n)), (n, 1))
    t = base("legno", n) * (1 + grain)[..., None]
    t[(px < 5) | (py < 5)] *= 0.7                                            # telaio
    inner = (px > 20) & (px < 113) & (py > 20) & (py < 113)
    t[inner] *= 1.18
    t[((px > 15) & (px <= 20) | (py > 15) & (py <= 20)) & (px > 15) & (py > 15) & (px < 118) & (py < 118)] *= 0.78
    t += np.array([0.02, 0.05, 0.05]) * (rng.random((n, n)) < 0.5)[..., None]  # patina verdastra
    out["legno"] = t

    # grata in pietra traforata: 3x3 fori per ripetizione
    n = 192
    y, x = np.mgrid[0:n, 0:n]
    hole = ((x % 64 - 32) ** 2 + (y % 64 - 32) ** 2) < 21 ** 2
    t = base("pietra", n) * 0.92
    t[hole] = (0.05, 0.05, 0.06)
    out["grata"] = t

    n = 64
    out["statua"] = base("statua", n) * (1 + rng.uniform(-0.05, 0.03, (n, n)))[..., None]

    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
    os.makedirs(folder, exist_ok=True)
    images = {}
    for name, t in out.items():
        hh, n = t.shape[0], t.shape[1]
        img_name = "galatina_" + name
        if img_name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[img_name])
        img = bpy.data.images.new(img_name, n, hh)
        rgba = np.concatenate([np.clip(t, 0, 1), np.ones((hh, n, 1))], axis=2)
        img.pixels[:] = rgba.astype(np.float32).ravel()
        img.filepath_raw = os.path.join(folder, img_name + ".png")
        img.file_format = "PNG"
        img.save()
        images[name] = img
    return images


def unwrap(me, mat_names):
    """UV a proiezione per facce, in metri: le texture hanno la stessa scala su tutto il modello."""
    uv = me.uv_layers.new(name="UVMap").data
    for p in me.polygons:
        tile = TILE.get(mat_names[p.material_index])
        if not tile:
            continue
        n = p.normal
        fn, fu = abs(n.x * NX + n.y * NY), abs(n.x * UX + n.y * UY)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            x = (co.x - CX) * UX + (co.y - CY) * UY
            d = (co.x - CX) * NX + (co.y - CY) * NY
            if fn >= fu and fn >= abs(n.z):
                uv[li].uv = (x / tile, co.z / tile)
            elif fu >= abs(n.z):
                uv[li].uv = (d / tile, co.z / tile)
            else:
                uv[li].uv = (x / tile, d / tile)


# ---- scrittura nel .blend ---------------------------------------------------
coll = bpy.data.collections["Modello"]
old = bpy.data.objects.get("facciata")
if old:
    bpy.data.objects.remove(old)
body = bpy.data.objects["galatina_chiesa_madre"]
for v in body.data.vertices:
    if v.co.z > 0:
        v.co.z = BODY_H

images = textures()
mats = []
for name, c in COLORS.items():
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*c, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*c, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    if name in images:
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = images[name]
        m.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    mats.append(m)

verts, faces, mat_idx = [], [], []
for i, (vs, fs) in enumerate(parts.values()):
    o = len(verts)
    verts += vs
    faces += [[j + o for j in f] for f in fs]
    mat_idx += [i] * len(fs)
me = bpy.data.meshes.new("facciata")
me.from_pydata(verts, [], faces)
for m in mats:
    me.materials.append(m)
for p, i in zip(me.polygons, mat_idx):
    p.material_index = i
me.update()
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
letter_index, outward = list(COLORS).index("lettere"), Vector((NX, NY, 0))
for f in bm.faces:                                   # le lettere sono fogli piatti: devono guardare la piazza
    f.normal_update()
    if f.material_index == letter_index and f.normal.dot(outward) < 0:
        f.normal_flip()
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(50))     # colonne, statue e pigne arrotondate, spigoli vivi sui muri
unwrap(me, list(COLORS))
ob = bpy.data.objects.new("facciata", me)
coll.objects.link(ob)

body.data.materials.clear()
body.data.materials.append(bpy.data.materials["pietra"])
while body.data.uv_layers:
    body.data.uv_layers.remove(body.data.uv_layers[0])
unwrap(body.data, ["pietra"])

print(f"facciata: {len(me.polygons)} facce, {sum(len(p.vertices) - 2 for p in me.polygons)} triangoli")
bpy.ops.wm.save_mainfile()
