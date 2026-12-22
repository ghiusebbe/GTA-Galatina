"""
Attrezzi comuni per costruire i modelli del Salento in Blender da script:
primitive low-poly, texture generate, scritte, arredi CC0 di Poly Haven (Modelli/props_cc0/), salvataggio.

Tutte le primitive lavorano in un "piano di facciata": x lungo il muro, z in alto, d verso chi guarda.
Di base la facciata guarda -Y (la vista frontale di Blender) e passa per l'origine; si sposta con set_origin / set_frame.
"""
import glob
import math
import os

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# Stessa tavolozza di SalentoMaterials.cs, così i modelli stanno bene accanto alle case generate dal gioco.
COLORS = {
    "pietra": (0.886, 0.745, 0.502),         # PietraLeccese
    "zoccolo": (0.70, 0.59, 0.41),           # carparo: Tufo più scuro
    "basolato": (0.76, 0.69, 0.57),          # Basolato
    "intonaco_bianco": (0.94, 0.925, 0.886), # Calce
    "intonaco_giallo": (0.87, 0.77, 0.59),   # Ocra
    "intonaco_panna": (0.91, 0.86, 0.77),    # Panna
    "legno": (0.51, 0.37, 0.235),            # Legno
    "persiana": (0.235, 0.39, 0.35),         # Infisso
    "tenda_rossa": (0.67, 0.16, 0.16),       # Tenda
    "tenda_verde": (0.20, 0.42, 0.30),
    "vetrina": (0.16, 0.20, 0.24),
    "grata": (0.45, 0.38, 0.26),
    "statua": (0.93, 0.83, 0.64),
    "ombra": (0.52, 0.42, 0.27),
    "ferro": (0.20, 0.20, 0.22),             # Ferro, un po' più scuro
    "insegna": (0.12, 0.22, 0.19),
    "lettere": (0.27, 0.20, 0.11),
    "lettere_oro": (0.85, 0.68, 0.25),
    "bronzo": (0.17, 0.12, 0.06),
    "bronzo_patina": (0.24, 0.34, 0.30),     # bronzo con la patina verde (verderame)
    "acqua": (0.07, 0.47, 0.59),             # Mare
    "prato": (0.44, 0.50, 0.27),             # Prato
    "terra": (0.47, 0.30, 0.19),             # TerraRossa, per le aiuole
    "schiuma": (0.86, 0.93, 0.95),           # getti d'acqua
    "foglie": (0.36, 0.46, 0.27),            # palme a ventaglio: verde grigio
    "chioma_pino": (0.17, 0.27, 0.13),       # aghi dei pini domestici (come foglie_pino di Tools/modelli/alberi_citta.py)
    "foglie_secche": (0.42, 0.31, 0.18),     # gonna di foglie secche delle Washingtonia
    "tronco": (0.37, 0.31, 0.24),            # Tronco
    "maiolica": (0.86, 0.84, 0.78),          # tegole maiolicate policrome (cupola Guglia di Soleto)
    "verde_fse": (0.16, 0.45, 0.22),         # verde pieno Ferrovie del Sud Estremo (pensilina e cartelli stazione)
    # veicoli (Modelli/veicoli.py). "vernice" il gioco la ricolora per ogni veicolo (Core/Looks.cs)
    "vernice": (0.80, 0.80, 0.78),
    "bianco_auto": (0.92, 0.92, 0.90),       # taxi e ambulanza: bianco fisso
    "vetro_auto": (0.10, 0.13, 0.16),
    "gomma": (0.05, 0.05, 0.05),
    "cerchione": (0.55, 0.55, 0.57),
    "plastica": (0.13, 0.13, 0.14),          # paraurti, mascherina, specchietti
    "fanale": (0.95, 0.93, 0.80),
    "fanale_rosso": (0.62, 0.06, 0.05),
    "freccia": (0.95, 0.55, 0.10),
    "targa": (0.92, 0.92, 0.88),
    "cromo": (0.78, 0.79, 0.80),             # paraurti e mascherine cromate delle auto anni '70
    "telone": (0.33, 0.36, 0.25),            # cappotta di tela (Campagnolo, cassone del 615)
}
# metri per ripetizione della texture; i materiali senza voce sono a tinta unita
TILE = {"pietra": 4.0, "zoccolo": 3.0, "basolato": 4.0, "intonaco_bianco": 5.0, "intonaco_giallo": 5.0,
        "intonaco_panna": 5.0, "legno": 1.3, "persiana": 0.6, "tenda_rossa": 0.5, "tenda_verde": 0.5,
        "vetrina": 3.0, "grata": 0.6, "statua": 2.0, "tronco": 1.2, "maiolica": 1.6}
FLAT_SHEETS = ("lettere", "lettere_oro", "foglie", "foglie_secche")     # fogli piatti con verso deciso da noi (niente ricalcolo delle normali)

parts = {}
frame = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]      # CX, CY, UX, UY, NX, NY


# ---- piano di facciata ----------------------------------------------------------
def set_origin(cx=0.0, cy=0.0):
    frame[:] = [cx, cy, 1.0, 0.0, 0.0, -1.0]


def set_frame(a, b):
    """facciata lungo il lato a -> b: l'esterno resta a destra andando da a verso b."""
    ln = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    frame[:] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ux, uy, uy, -ux]
    return ln / 2


def P(x, z, d):
    cx, cy, ux, uy, nx, ny = frame
    return (cx + ux * x + nx * d, cy + uy * x + ny * d, z)


def add(mat, verts, faces):
    vs, fs = parts.setdefault(mat, ([], []))
    o = len(vs)
    vs.extend(verts)
    fs.extend([[i + o for i in f] for f in faces])


# ---- primitive ------------------------------------------------------------------
def box(mat, x0, x1, z0, z1, d0, d1):
    v = [P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    add(mat, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def _extrude(mat, a, b):
    n = len(a)
    f = [list(range(n))[::-1], list(range(n, 2 * n))]
    f += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    add(mat, a + b, f)


def prism(mat, outline, d0, d1):
    """poligono (x, z) estruso in profondità."""
    _extrude(mat, [P(x, z, d0) for x, z in outline], [P(x, z, d1) for x, z in outline])


def wedge(mat, x0, x1, profile):
    """profilo (d, z) estruso lungo il muro: tende, tetti, cornici inclinate."""
    _extrude(mat, [P(x0, z, d) for d, z in profile], [P(x1, z, d) for d, z in profile])


def slab(mat, pts, z0, z1):
    """poligono in pianta (coordinate del modello) estruso in altezza: pavimenti, basamenti."""
    _extrude(mat, [(x, y, z0) for x, y in pts], [(x, y, z1) for x, y in pts])


def arc_pts(x, z, a, b, t0=0.0, t1=math.pi, n=16):
    return [(x + a * math.cos(t), z + b * math.sin(t)) for t in (t0 + (t1 - t0) * i / n for i in range(n + 1))]


def disc(mat, x, z, r, d0, d1, seg=16):
    prism(mat, arc_pts(x, z, r, r, 0, 2 * math.pi, seg)[:-1], d0, d1)


def half_disc(mat, x, z, r, d0, d1, seg=10):
    prism(mat, arc_pts(x, z, r, r, 0, math.pi, seg), d0, d1)


def arch_band(mat, x, z, a, b, t, d0, d1, n=16, t0=0.0, t1=math.pi):
    """fascia ad arco (ellisse a, b) spessa t, a pezzi convessi."""
    out, inn = arc_pts(x, z, a, b, t0, t1, n), arc_pts(x, z, a - t, b - t, t0, t1, n)
    for i in range(n):
        prism(mat, [out[i], inn[i], inn[i + 1], out[i + 1]], d0, d1)


def lathe(mat, x, d, z, profile, k=1.0, seg=12, squash=1.0, folds=None):
    """solido di rotazione: profile = [(altezza, raggio)]; folds = (numero, ampiezza, altezza) per il panneggio."""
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


def cyl(mat, x, d, z0, z1, r0, r1=None, seg=12):
    lathe(mat, x, d, 0.0, [(z0, r0), (z1, r0 if r1 is None else r1)], seg=seg)


def ball(mat, x, z, d, r, seg=10):
    lathe(mat, x, d, z - r, [(r * (1 - math.cos(t)), r * math.sin(t)) for t in (math.pi * i / 6 for i in range(1, 6))], seg=seg)


def tube(mat, p0, p1, r0, r1=None, seg=8):
    """cilindro tra due punti (x, z, d): braccia, bastoni, ringhiere."""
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


def spiral(mat, x, z, r, d0, d1, s=1, turns=1.4, t=0.2):
    """ricciolo a spirale in rilievo."""
    n = int(turns * 16)
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        ro = r * (1 - 0.8 * i / n)
        ri = ro - t * ro / r - 0.03
        pts.append(((x + s * ro * math.cos(a), z - ro * math.sin(a)), (x + s * ri * math.cos(a), z - ri * math.sin(a))))
    for (o0, i0), (o1, i1) in zip(pts, pts[1:]):
        prism(mat, [o0, i0, i1, o1], d0, d1)


_font = None


def inscription(text, x0, x1, zc, hmax, d, mat="lettere", res=1):
    """scritta in capitali: il testo diventa una mesh piatta, scalata per stare tra x0 e x1."""
    global _font
    if _font is None:
        path = next((f for f in ("C:/Windows/Fonts/times.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
                                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") if os.path.exists(f)), None)
        _font = bpy.data.fonts.load(path) if path else False
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = text
    cu.resolution_u = res
    if _font:
        cu.font = _font
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    sc = min(hmax / (max(ys) - min(ys)), (x1 - x0) / (max(xs) - min(xs)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    add(mat, [P((x0 + x1) / 2 + (v.co.x - cx) * sc, zc + (v.co.y - cy) * sc, d) for v in me.vertices],
        [list(p.vertices) for p in me.polygons])
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)


def entablature(x0, x1, top, h, mat="pietra", dentil=True):
    """architrave, fregio e cornice a gradini; top = cima della cornice."""
    box(mat, x0, x1, top - h, top - h * 0.72, 0.0, 0.5 * h / 2)
    box(mat, x0, x1, top - h * 0.72, top - h * 0.30, 0.0, 0.38 * h / 2)
    box(mat, x0 - 0.05 * h, x1 + 0.05 * h, top - h * 0.30, top - h * 0.18, 0.0, 0.3 * h)
    box(mat, x0 - 0.1 * h, x1 + 0.1 * h, top - h * 0.18, top - h * 0.08, 0.0, 0.4 * h)
    box(mat, x0 - 0.15 * h, x1 + 0.15 * h, top - h * 0.08, top, 0.0, 0.5 * h)
    if dentil:
        n = int((x1 - x0) / 0.4)
        for i in range(n):
            cx = x0 + (x1 - x0) * (i + 0.5) / n
            box(mat, cx - 0.09, cx + 0.09, top - h * 0.30 - 0.14, top - h * 0.30, 0.19 * h, 0.19 * h + 0.12)


def statue(x, z, d, h=1.7, sword=False):
    """santo panneggiato con libro; sword=True gli mette la spada (S. Paolo)."""
    k = h / 1.72
    box("statua", x - 0.33 * k, x + 0.33 * k, z, z + 0.1 * k, d - 0.26 * k, d + 0.26 * k)
    zb = z + 0.1 * k
    lathe("statua", x, d, zb, [(0.0, 0.30), (0.06, 0.31), (0.35, 0.25), (0.62, 0.215), (0.82, 0.20), (0.98, 0.235),
                               (1.10, 0.27), (1.18, 0.20), (1.24, 0.09), (1.29, 0.075)], k, 16, 0.72, (7, 0.09, 0.95))
    lathe("statua", x, d, zb, [(1.27, 0.07), (1.34, 0.125), (1.43, 0.14), (1.52, 0.115), (1.58, 0.05)], k, 10, 0.9)

    def pt(px, pz, pd):
        return (x + px * k, zb + pz * k, d + pd * k)

    def arm(side, hand):
        elbow = pt(side * 0.33, 0.80, 0.08)
        tube("statua", pt(side * 0.25, 1.08, 0.0), elbow, 0.075 * k, 0.065 * k)
        tube("statua", elbow, pt(*hand), 0.065 * k, 0.05 * k)

    arm(-1, (-0.12, 0.95, 0.22))
    bx, bz, bd = pt(-0.12, 0.95, 0.24)
    box("statua", bx - 0.1 * k, bx + 0.1 * k, bz - 0.13 * k, bz + 0.13 * k, bd, bd + 0.07 * k)   # libro
    if sword:
        arm(1, (0.3, 0.78, 0.2))
        tube("statua", pt(0.3, 0.0, 0.22), pt(0.3, 0.98, 0.22), 0.028 * k)
        tube("statua", pt(0.2, 0.8, 0.22), pt(0.4, 0.8, 0.22), 0.022 * k)
    else:
        arm(1, (0.05, 1.0, 0.25))


# ---- texture generate -----------------------------------------------------------
def _textures(names):
    rng = np.random.default_rng(7)
    out = {}

    def base(name, n):
        return np.ones((n, n, 3)) * np.array(COLORS[name])

    def blocks(name, n, courses, per_row, jitter, joint):
        y, x = np.mgrid[0:n, 0:n]
        course = y * courses // n
        xo = (x + (course % 2) * (n // (2 * per_row)) + course * 37) % n
        block = xo * per_row // n
        tone = 1 + rng.uniform(-jitter, jitter * 0.8, (courses, per_row))[course, block]
        grain = np.kron(rng.uniform(-0.03, 0.03, (64, 64)), np.ones((n // 64, n // 64)))
        stain = np.kron(rng.uniform(-0.05, 0.04, (8, 8)), np.ones((n // 8, n // 8)))
        t = base(name, n) * (tone + grain + stain + rng.uniform(-0.012, 0.012, (n, n)))[..., None]
        t[((y * courses % n) < courses * 1.4) | ((xo * per_row % n) < per_row * 1.4)] *= joint
        return t

    if "pietra" in names:
        out["pietra"] = blocks("pietra", 256, 12, 5, 0.06, 0.84)
    if "basolato" in names:
        out["basolato"] = blocks("basolato", 256, 8, 4, 0.09, 0.74)
    if "zoccolo" in names:
        n = 256
        stain = np.kron(rng.uniform(-0.10, 0.08, (16, 16)), np.ones((16, 16)))
        t = base("zoccolo", n) * (1 + stain + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
        t[rng.random((n, n)) < 0.07] *= 0.68
        t[(np.mgrid[0:n, 0:n][0] % 64) < 2] *= 0.8
        out["zoccolo"] = t
    for name in ("intonaco_bianco", "intonaco_giallo", "intonaco_panna"):
        if name in names:                       # intonaco a calce: macchie larghe e grana fine
            n = 256
            stain = np.kron(rng.uniform(-0.06, 0.04, (8, 8)), np.ones((32, 32)))
            out[name] = base(name, n) * (1 + stain + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    if "legno" in names:
        n = 256
        y, x = np.mgrid[0:n, 0:n]
        px, py = x % 128, y % 128
        t = base("legno", n) * (1 + np.tile(rng.uniform(-0.10, 0.10, (1, n)), (n, 1)))[..., None]
        t[(px < 5) | (py < 5)] *= 0.7
        t[(px > 20) & (px < 113) & (py > 20) & (py < 113)] *= 1.18
        t[((px > 15) & (px <= 20) | (py > 15) & (py <= 20)) & (px > 15) & (py > 15) & (px < 118) & (py < 118)] *= 0.78
        out["legno"] = t
    if "persiana" in names:                     # persiana a stecche
        n = 128
        y = np.mgrid[0:n, 0:n][0]
        t = base("persiana", n) * (1 + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
        t[(y % 16) < 4] *= 0.6
        t[(y % 16) > 12] *= 1.2
        out["persiana"] = t
    for name in ("tenda_rossa", "tenda_verde"):
        if name in names:                       # tenda a righe
            n = 64
            x = np.mgrid[0:n, 0:n][1]
            t = base(name, n)
            t[x >= n // 2] = (0.95, 0.93, 0.88)
            out[name] = t * (1 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    if "vetrina" in names:                      # vetro scuro con un riflesso in diagonale
        n = 256
        y, x = np.mgrid[0:n, 0:n]
        t = base("vetrina", n) * (0.8 + 0.5 * y / n)[..., None]
        t[np.abs((x + y) % n - n // 2) < 14] += 0.12
        out["vetrina"] = t
    if "grata" in names:
        n = 192
        y, x = np.mgrid[0:n, 0:n]
        t = base("pietra", n) * 0.92
        t[((x % 64 - 32) ** 2 + (y % 64 - 32) ** 2) < 21 ** 2] = (0.05, 0.05, 0.06)
        out["grata"] = t
    if "tronco" in names:                       # tronco di palma: squame incrociate (le basi delle foglie tagliate)
        n = 128
        y, x = np.mgrid[0:n, 0:n]
        u, v = (x + y) % 32, (x - y) % 32
        t = np.ones((n, n, 3)) * np.array(COLORS["tronco"]) * (1 + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
        t[(u < 4) | (v < 4)] *= 0.62
        t[((u > 10) & (u < 18)) & ((v > 10) & (v < 18))] *= 1.18
        out["tronco"] = t
    if "statua" in names:
        out["statua"] = base("statua", 64) * (1 + rng.uniform(-0.05, 0.03, (64, 64)))[..., None]
    if "maiolica" in names:                     # maioliche a spina di pesce (bianco, verde, bruno, ocra: Soleto)
        n = 128
        y, x = np.mgrid[0:n, 0:n]
        zig = (y + np.abs((x % 32) - 16)) % 32
        t = np.ones((n, n, 3)) * np.array((0.92, 0.90, 0.85))
        t[(zig >= 8) & (zig < 16)] = (0.14, 0.36, 0.22)     # verde smaltato
        t[(zig >= 16) & (zig < 24)] = (0.44, 0.24, 0.14)    # bruno terracotta
        t[(zig >= 24) & (zig < 32)] = (0.82, 0.64, 0.24)    # giallo ocra
        # fughe sottili tra le tegole
        t[(zig % 8) == 0] *= 0.65
        t[(x % 8) == 0] *= 0.82
        out["maiolica"] = t * (1 + rng.uniform(-0.03, 0.03, (n, n)))[..., None]

    folder = os.path.join(HERE, "textures")
    os.makedirs(folder, exist_ok=True)
    images = {}
    for name, t in out.items():
        h, w = t.shape[0], t.shape[1]
        img_name = "salento_" + name
        if img_name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[img_name])
        img = bpy.data.images.new(img_name, w, h)
        img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
        img.filepath_raw = os.path.join(folder, img_name + ".png")
        img.file_format = "PNG"
        img.save()
        images[name] = img
    return images


def _unwrap(me, names):
    """UV a proiezione per facce lungo gli assi, in metri: stessa scala delle texture su tutto il modello."""
    uv = me.uv_layers.new(name="UVMap").data
    for p in me.polygons:
        tile = TILE.get(names[p.material_index])
        if not tile:
            continue
        n = p.normal
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
                uv[li].uv = (co.x / tile, co.y / tile)
            elif abs(n.x) >= abs(n.y):
                uv[li].uv = (co.y / tile, co.z / tile)
            else:
                uv[li].uv = (co.x / tile, co.z / tile)


# ---- collezione, costruzione, salvataggio ---------------------------------------
def collection():
    c = bpy.data.collections.get("Modello")
    if not c:
        c = bpy.data.collections.new("Modello")
        bpy.context.scene.collection.children.link(c)
    return c


def start():
    """svuota la collezione Modello: lo script rigenera tutto ogni volta."""
    for o in list(collection().objects):
        bpy.data.objects.remove(o)
    parts.clear()
    set_origin()


def build(name):
    """trasforma le parti accumulate in un oggetto con materiali, texture, UV e normali."""
    names = [n for n in COLORS if n in parts]
    images = _textures(names)
    verts, faces, idx = [], [], []
    for i, n in enumerate(names):
        vs, fs = parts[n]
        o = len(verts)
        verts += vs
        faces += [[j + o for j in f] for f in fs]
        idx += [i] * len(fs)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for n in names:
        if n in bpy.data.materials:
            bpy.data.materials.remove(bpy.data.materials[n])
        m = bpy.data.materials.new(n)
        m.diffuse_color = (*COLORS[n], 1)
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*COLORS[n], 1)
        bsdf.inputs["Roughness"].default_value = 0.9
        if n in images:
            node = m.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = images[n]
            m.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        me.materials.append(m)
    for p, i in zip(me.polygons, idx):
        p.material_index = i
    me.update()
    flat = {i for i, n in enumerate(names) if n in FLAT_SHEETS}
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index not in flat])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50))
    _unwrap(me, names)
    ob = bpy.data.objects.new(name, me)
    collection().objects.link(ob)
    parts.clear()
    return ob


def triangles():
    return sum(len(p.vertices) - 2 for o in collection().objects if o.type == "MESH" for p in o.data.polygons)


# ---- arredi CC0 di Poly Haven ---------------------------------------------------
_props = {}


def prop(pid, tris, keep=None, key=None):
    """mesh alleggerita di un modello in Modelli/props_cc0/<pid>: parti unite, centrata, appoggiata a terra,
    materiali ridotti al solo colore. keep(nome) sceglie le parti; tris = triangoli da tenere (circa)."""
    key = key or pid
    if key in _props:
        return _props[key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glob.glob(os.path.join(HERE, "props_cc0", pid, "*.gltf"))[0])
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    bm = bmesh.new()
    mats = []
    for o in new:
        if o.type != "MESH" or (keep and not keep(o.name)):
            continue
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        remap = []
        for m in tmp.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        for p in tmp.polygons:
            p.material_index = remap[p.material_index]
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    xs, ys, zs = zip(*[v.co for v in bm.verts])
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-(max(xs) + min(xs)) / 2, -(max(ys) + min(ys)) / 2, -min(zs)))
    full = bpy.data.meshes.new(key + "_full")
    bm.to_mesh(full)
    count = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    for m in mats:
        full.materials.append(_simple_material(m))
    tmp_ob = bpy.data.objects.new(key + "_tmp", full)
    bpy.context.scene.collection.objects.link(tmp_ob)
    mod = tmp_ob.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, tris / count)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp_ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name = key
    bpy.data.objects.remove(tmp_ob)
    bpy.data.meshes.remove(full)
    for o in new:
        bpy.data.objects.remove(o)
    _props[key] = me
    return me


# ---- panchina da piazza ----------------------------------------------------------
# Fianchi: strisce di ghisa curvate, ognuna una linea (y, z) nel piano del fianco; schienale verso +Y, seduta verso -Y.
_GHISA = (
    [(-0.275, 0.0), (-0.262, 0.09), (-0.212, 0.19), (-0.192, 0.29), (-0.235, 0.405)],                       # gamba davanti
    [(0.305, 0.0), (0.288, 0.09), (0.222, 0.19), (0.185, 0.29), (0.195, 0.41)],                             # gamba dietro
    [(-0.262, 0.392), (-0.15, 0.413), (0.0, 0.405), (0.15, 0.398), (0.212, 0.44), (0.245, 0.55), (0.285, 0.70),
     (0.318, 0.815), (0.350, 0.838), (0.372, 0.812)],                                                       # sotto la seduta, poi su per lo schienale
    [(-0.205, 0.20), (-0.115, 0.285), (0.0, 0.315), (0.115, 0.285), (0.215, 0.20)],                         # arco fra le gambe
    [(0.268, 0.635), (0.14, 0.668), (-0.02, 0.672), (-0.17, 0.655), (-0.262, 0.612), (-0.288, 0.545), (-0.272, 0.47), (-0.238, 0.40)],   # bracciolo
    [(-0.250, 0.60), (-0.170, 0.603), (-0.142, 0.555), (-0.178, 0.515), (-0.215, 0.538), (-0.198, 0.565)],  # ricciolo sotto il bracciolo
)
_SEDUTA = [(-0.252, 0.424, 0.55), (-0.182, 0.449, 0.12), (-0.108, 0.452, -0.03), (-0.034, 0.447, -0.06), (0.040, 0.442, -0.05), (0.114, 0.441, 0.03)]
_SCHIENALE = [(0.196, 0.520, 1.30), (0.222, 0.609, 1.30), (0.249, 0.698, 1.29), (0.275, 0.787, 1.28)]
PANCHINA_LUNGA, PANCHINA_FIANCO = 1.80, 0.76      # listelli da 1,80 m; i fianchi stanno a 76 cm dal centro


def panchina_pixel():
    """texture 256 x 128 della panchina (righe dal basso): 32 di ghisa, poi 8 listelli da 12 con venature e bulloni."""
    rng = np.random.default_rng(21)
    t = np.ones((128, 256, 3))
    t[:32] = np.array(COLORS["ferro"]) * (1 + np.kron(rng.uniform(-0.10, 0.10, (8, 64)), np.ones((4, 4))))[..., None]
    for k in range(8):
        r = 32 + 12 * k
        vena = np.cumsum(rng.normal(0, 0.035, (12, 256)), axis=1)
        vena = np.clip(vena - vena.mean(axis=1, keepdims=True), -0.12, 0.12) * 0.6 + rng.uniform(-0.07, 0.07, (12, 1))
        listello = np.array(COLORS["legno"]) * (1 + rng.uniform(-0.12, 0.10) + vena)[..., None]
        listello[[0, 11]] *= 0.78                                       # spigoli scuri: si legge lo stacco fra i listelli
        for u in (0.5 - PANCHINA_FIANCO / PANCHINA_LUNGA, 0.5 + PANCHINA_FIANCO / PANCHINA_LUNGA):
            c = round(u * 256)
            listello[5:7, c - 1:c + 1] = np.array(COLORS["ferro"]) * 0.8
        t[r:r + 12] = listello
    return np.clip(t, 0, 1)


def panchina():
    """Panchina da piazza in ghisa e listelli di legno (1,80 m, seduta a 45 cm), come mesh da mettere con place().
    È la stessa degli arredi delle vie (Tools/modelli/props_citta.py). Un materiale solo, "panchina"."""
    if "panchina" in _props:
        return _props["panchina"]
    verts, faces, uvs = [], [], []

    def quad(a, b, c, d, uv):
        o = len(verts)
        verts.extend((a, b, c, d))
        faces.append((o, o + 1, o + 2, o + 3))
        uvs.append(uv)

    def listello(y, z, ang, k):
        """asse lungo X, largo 6,2 cm e spesso 2,6: ang è l'inclinazione nel piano (y, z), radianti."""
        c, s, m, h = math.cos(ang), math.sin(ang), PANCHINA_LUNGA / 2, 0.026
        su = (-s, c)
        p = [(y + a * c * 0.031 + b * su[0] * h, z + a * s * 0.031 + b * su[1] * h) for a, b in ((-1, 0), (1, 0), (1, -1), (-1, -1))]
        v0, v1 = (32 + 12 * k) / 128, (44 + 12 * k) / 128
        for i, (va, vb) in enumerate(((v0, v1), (v1 - 0.02, v1), (v1, v0), (v0, v0 + 0.02))):
            a, b = p[i], p[(i + 1) % 4]
            quad((-m, *a), (m, *a), (m, *b), (-m, *b), ((0, va), (1, va), (1, vb), (0, vb)))
        for x, giro in ((m, (0, 3, 2, 1)), (-m, (0, 1, 2, 3))):
            quad(*[(x, *p[i]) for i in giro], ((0.01, v0), (0.02, v0), (0.02, v1), (0.01, v1)))

    def striscia(linea, x0, x1, spessa):
        """la linea diventa una barra: spessa nel suo piano, larga da x0 a x1. Lati a vertici separati: spigoli netti."""
        bordi, lunga = [], 0.0
        for i, (y, z) in enumerate(linea):
            a, b = linea[max(i - 1, 0)], linea[min(i + 1, len(linea) - 1)]
            ln = math.dist(a, b)
            ny, nz = -(b[1] - a[1]) / ln * spessa / 2, (b[0] - a[0]) / ln * spessa / 2
            lunga += math.dist(linea[i - 1], (y, z)) if i else 0.0
            bordi.append(((y + ny, z + nz), (y - ny, z - nz), lunga / 2))
        for i in range(len(bordi) - 1):
            (a, b, u), (c, d, w) = bordi[i], bordi[i + 1]
            uv = ((u, 0.02), (w, 0.02), (w, 0.2), (u, 0.2))
            quad((x0, *a), (x0, *c), (x1, *c), (x1, *a), uv)
            quad((x1, *b), (x1, *d), (x0, *d), (x0, *b), uv)
            quad((x1, *a), (x1, *c), (x1, *d), (x1, *b), uv)
            quad((x0, *b), (x0, *d), (x0, *c), (x0, *a), uv)
        for (a, b, u), gira in ((bordi[0], False), (bordi[-1], True)):
            q = [(x0, *a), (x1, *a), (x1, *b), (x0, *b)]
            quad(*(q[::-1] if gira else q), ((u, 0.02), (u + 0.02, 0.02), (u + 0.02, 0.1), (u, 0.1)))

    for k, (y, z, ang) in enumerate(_SEDUTA + _SCHIENALE):
        listello(y, z, ang, (k * 3) % 8)
    for x in (-PANCHINA_FIANCO, PANCHINA_FIANCO):
        for i, linea in enumerate(_GHISA):
            m = 0.016 if i in (3, 5) else 0.022                         # arco e ricciolo più sottili
            striscia(linea, x - m, x + m, 0.022 if i in (3, 5) else 0.032)
    striscia([(-0.016, 0.300), (0.016, 0.300)], -PANCHINA_FIANCO, PANCHINA_FIANCO, 0.022)        # tirante fra i fianchi

    me = bpy.data.meshes.new("panchina")
    me.from_pydata(verts, [], faces)
    strato = me.uv_layers.new(name="UVMap").data
    for p in me.polygons:
        for li, uv in zip(p.loop_indices, uvs[p.index]):
            strato[li].uv = uv
    bm = bmesh.new()                                                     # lungo le curve i pezzi si saldano (ombra morbida)
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    vicini = {}
    for v in bm.verts:
        n = v.link_faces[0].normal
        vicini.setdefault(tuple(round(c, 4) for c in v.co), []).append((v, n.copy()))
    coppie = {}
    for gruppo in vicini.values():
        for i, (v, n) in enumerate(gruppo):
            for w, m in gruppo[:i]:
                if n.dot(m) > 0.5 and w not in coppie:
                    coppie[v] = w
                    break
    bmesh.ops.weld_verts(bm, targetmap=coppie)
    bm.to_mesh(me)
    bm.free()

    if "salento_panchina" in bpy.data.images:
        bpy.data.images.remove(bpy.data.images["salento_panchina"])
    t = panchina_pixel()
    img = bpy.data.images.new("salento_panchina", t.shape[1], t.shape[0])
    img.pixels[:] = np.concatenate([t, np.ones((*t.shape[:2], 1))], axis=2).astype(np.float32).ravel()
    folder = os.path.join(HERE, "textures")
    os.makedirs(folder, exist_ok=True)
    img.filepath_raw = os.path.join(folder, "salento_panchina.png")
    img.file_format = "PNG"
    img.save()
    if "panchina" in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials["panchina"])
    mat = bpy.data.materials.new("panchina")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.8
    nodo = mat.node_tree.nodes.new("ShaderNodeTexImage")
    nodo.image = img
    mat.node_tree.links.new(nodo.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.append(mat)
    _props["panchina"] = me
    return me


def _low_res(image, size=256):
    """copia a bassa risoluzione: gli arredi CC0 sono fotografici, così pesano poco e si intonano al resto."""
    name = "cc0_" + image.name.split(".")[0]
    if name in bpy.data.images:
        return bpy.data.images[name]
    im = image.copy()
    im.name = name
    im.scale(size, size)
    folder = os.path.join(HERE, "textures")
    os.makedirs(folder, exist_ok=True)
    im.filepath_raw = os.path.join(folder, name + ".png")
    im.file_format = "PNG"
    im.save()
    return im


_made = set()


def _simple_material(src):
    name = "cc0_" + src.name.split(".")[0]
    if name in _made:
        return bpy.data.materials[name]
    if name in bpy.data.materials:                      # rimasto da un salvataggio precedente: si rifà
        bpy.data.materials.remove(bpy.data.materials[name])
    _made.add(name)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.7
    image = next((n.image for n in src.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "diff" in n.image.name), None)
    if image:
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = _low_res(image)
        m.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        col = src.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:] if src.use_nodes else (0.5, 0.5, 0.5, 1)
        bsdf.inputs["Base Color"].default_value = col
        m.diffuse_color = col
    return m


def place(me, x, y, z=0.0, rot=0.0, scale=1.0):
    """mette una copia dell'arredo (stessa mesh condivisa) nel modello."""
    ob = bpy.data.objects.new(me.name, me)
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, rot)
    ob.scale = (scale, scale, scale)
    collection().objects.link(ob)
    return ob


def save():
    bpy.ops.wm.save_mainfile()


# ---- forme organiche (statue, panneggi) ------------------------------------------
def _append_object(mat, ob, ratio=1.0):
    """valuta i modificatori dell'oggetto temporaneo e ne aggiunge la mesh alle parti; poi lo cancella."""
    if ratio < 1.0:
        ob.modifiers.new("dec", "DECIMATE").ratio = ratio
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(ob.matrix_world)
    add(mat, [tuple(v.co) for v in me.vertices], [list(p.vertices) for p in me.polygons])
    data = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(data)
    bpy.data.meshes.remove(me)


def skin_body(mat, joints, bones, root, subdiv=2, ratio=1.0):
    """corpo continuo da uno scheletro: joints = {nome: (x, y, z, raggio)} in coordinate del modello,
    bones = [(nome, nome)]. Modificatore Skin + Subdivision: forme morbide senza giunture visibili."""
    names = list(joints)
    me = bpy.data.meshes.new("skin")
    me.from_pydata([joints[n][:3] for n in names], [(names.index(a), names.index(b)) for a, b in bones], [])
    ob = bpy.data.objects.new("skin", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("skin", "SKIN")
    for i, n in enumerate(names):
        sv = me.skin_vertices[0].data[i]
        r = joints[n][3]
        sv.radius = (r, r) if isinstance(r, (int, float)) else r
        sv.use_root = n == root
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = subdiv
    _append_object(mat, ob, ratio)


def heightfield(mat, x0, x1, y0, y1, nx, ny, top, bottom):
    """lastra con il piano superiore modellato da top(x, y) -> z e il fondo piatto a quota bottom."""
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            verts.append((x, y, top(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append([a, a + 1, a + nx + 2, a + nx + 1])
    ring = [j * (nx + 1) for j in range(ny, -1, -1)] + list(range(1, nx + 1)) + \
           [j * (nx + 1) + nx for j in range(1, ny + 1)] + list(range(ny * (nx + 1) + nx - 1, ny * (nx + 1), -1))
    o = len(verts)
    for k in ring:                                       # fondo e bordi chiusi
        x, y, _ = verts[k]
        verts.append((x, y, bottom))
    n = len(ring)
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        faces.append([a, b, o + (k + 1) % n, o + k])
    faces.append(list(range(o + n - 1, o - 1, -1)))
    add(mat, verts, faces)


def heightfield_ellipse(mat, cx, cy, ax, ay, rings, seg, top, bottom):
    """come heightfield, ma su un'ellisse (centro cx, cy; semiassi ax, ay): per panneggi su basamenti ovali."""
    verts, faces = [(cx, cy, top(cx, cy))], []
    for i in range(1, rings + 1):
        f = i / rings
        for j in range(seg):
            a = 2 * math.pi * j / seg
            x, y = cx + ax * f * math.cos(a), cy + ay * f * math.sin(a)
            verts.append((x, y, top(x, y)))
    for j in range(seg):
        faces.append([0, 1 + j, 1 + (j + 1) % seg])
    for i in range(rings - 1):
        a0, a1 = 1 + i * seg, 1 + (i + 1) * seg
        for j in range(seg):
            faces.append([a0 + j, a1 + j, a1 + (j + 1) % seg, a0 + (j + 1) % seg])
    o, last = len(verts), 1 + (rings - 1) * seg
    for j in range(seg):
        x, y, _ = verts[last + j]
        verts.append((x, y, bottom))
    for j in range(seg):
        faces.append([last + (j + 1) % seg, last + j, o + j, o + (j + 1) % seg])
    faces.append(list(range(o + seg - 1, o - 1, -1)))
    add(mat, verts, faces)
