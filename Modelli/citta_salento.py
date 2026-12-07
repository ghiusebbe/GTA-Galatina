"""
Nuovi monumenti e luoghi delle citta' del Salento (pipeline kit.py + arredi CC0 Poly Haven):
- lecce_santa_croce   : Basilica di Santa Croce (Lecce) — facciata barocca e pianta sulla sagoma OSM
- corigliano_castello : Castello de' Monti (Corigliano d'Otranto) — 4 torrioni, scarpa, facciata barocca 1667
- melpignano_convento : Convento degli Agostiniani + Piazza della Pizzica (Melpignano)
- copertino_castello  : Castello di Copertino (1540) — fortezza stellare sui 21 vertici OSM, maschio e ponte

Uso:
    blender -b --python Tools/blender_landmark.py -- crea <id>       (una volta sola)
    blender -b Modelli/<id>.blend --python Modelli/citta_salento.py
    blender -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit import box, prism, wedge, slab, disc, half_disc, arch_band, lathe, cyl, ball, tube  # noqa: E402


# ---- helper riutilizzabili ----------------------------------------------------------
def column(x, d, z0, h, r0, r1, mat="pietra", seg=10):
    """Colonna corinzia stilizzata leggera: plinto, base, fusto rastremato e capitello."""
    w = r0 * 1.35
    box(mat, x - w, x + w, z0, z0 + 0.18, d - w, d + w)
    lathe(mat, x, d, z0 + 0.18, [(0.0, r0 * 1.24), (0.16, r0 * 1.04), (0.28, r0 * 1.14), (0.36, r0)], seg=seg)
    sh0 = z0 + 0.54
    sh_h = max(0.5, h - 1.34)
    lathe(mat, x, d, sh0, [(0.0, r0), (sh_h * 0.65, r0 * 0.94), (sh_h, r1)], seg=seg)
    zc = sh0 + sh_h
    lathe(mat, x, d, zc, [(0.0, r1 * 1.08), (0.45, r1 * 1.26), (0.68, r1 * 1.46)], seg=seg)
    aw = r1 * 1.48
    box(mat, x - aw, x + aw, zc + 0.66, zc + 0.80, d - aw, d + aw)


def window_frame(x, z0, z1, hw, d_wall, shutter_mat="persiana", arched=False):
    """Finestra con cornice in pietra leccese (stipiti/davanzale/architrave attorno al vano) e persiana/vetro visibili."""
    # fondo scuro del vano + persiana/vetro ben davanti al muro
    box("ombra", x - hw - 0.02, x + hw + 0.02, z0, z1 + 0.08, d_wall - 0.04, d_wall + 0.08)
    box(shutter_mat, x - hw + 0.02, x + hw - 0.02, z0 + 0.04, z1 + 0.04, d_wall + 0.04, d_wall + 0.14)
    # stipiti laterali, davanzale e architrave attorno alla persiana (non la coprono!)
    box("pietra", x - hw - 0.22, x - hw, z0, z1 + 0.14, d_wall - 0.02, d_wall + 0.22)
    box("pietra", x + hw, x + hw + 0.22, z0, z1 + 0.14, d_wall - 0.02, d_wall + 0.22)
    box("pietra", x - hw - 0.30, x + hw + 0.30, z0 - 0.16, z0 + 0.04, d_wall - 0.02, d_wall + 0.28)
    box("pietra", x - hw - 0.28, x + hw + 0.28, z1 + 0.06, z1 + 0.28, d_wall - 0.02, d_wall + 0.28)
    if arched:
        half_disc("pietra", x, z1 + 0.26, hw + 0.16, d_wall - 0.02, d_wall + 0.24, seg=8)


def poly_offset(pts, dist):
    """Espande (dist > 0) o restringe (dist < 0) un poligono 2D lungo le normali esterne."""
    # calcola orientamento (area firmata): >0 CCW, <0 CW
    area = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    sign = 1.0 if area > 0 else -1.0  # per CCW normale esterna a destra = (dy, -dx)
    out = []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p = pts[i]
        p_next = pts[(i + 1) % n]
        e1 = (p[0] - p_prev[0], p[1] - p_prev[1])
        e2 = (p_next[0] - p[0], p_next[1] - p[1])
        l1 = math.hypot(*e1) or 1.0
        l2 = math.hypot(*e2) or 1.0
        n1 = (sign * e1[1] / l1, -sign * e1[0] / l1)
        n2 = (sign * e2[1] / l2, -sign * e2[0] / l2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = math.hypot(bx, by)
        if bl < 1e-4:
            out.append((p[0] + n1[0] * dist, p[1] + n1[1] * dist))
        else:
            bx, by = bx / bl, by / bl
            cos_h = max(0.45, bx * n1[0] + by * n1[1])
            scale = min(abs(dist) / cos_h, abs(dist) * 2.2) * (1.0 if dist >= 0 else -1.0)
            out.append((p[0] + bx * scale, p[1] + by * scale))
    return out


def tapered_wall(mat, poly_bot, poly_top, z0, z1):
    """Parete inclinata (scarpa) tra due poligoni 2D corrispondenti a quote z0 e z1."""
    n = len(poly_bot)
    verts = [(x, y, z0) for x, y in poly_bot] + [(x, y, z1) for x, y in poly_top]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    kit.add(mat, verts, faces)


def ring_wall(mat, outer, inner, z0, z1):
    """Muro ad anello (parapetto/cortina) tra poligono esterno e interno."""
    n = len(outer)
    v = (
        [(x, y, z0) for x, y in outer]
        + [(x, y, z1) for x, y in outer]
        + [(x, y, z0) for x, y in inner]
        + [(x, y, z1) for x, y in inner]
    )
    f = []
    for i in range(n):
        ni = (i + 1) % n
        # faccia esterna
        f.append([i, ni, n + ni, n + i])
        # faccia interna
        f.append([2 * n + ni, 2 * n + i, 3 * n + i, 3 * n + ni])
        # bordo superiore
        f.append([n + i, n + ni, 3 * n + ni, 3 * n + i])
    kit.add(mat, v, f)


def sentry_garitta(x, y, z0):
    """Garitta angolare salentina in pietra leccese sul vertice del bastione."""
    kit.set_origin(x, y)
    # mensola conica sporgente
    lathe("pietra", 0.0, 0.0, z0 - 1.6, [(0.0, 0.25), (0.9, 0.75), (1.6, 1.35)], seg=8)
    # tamburo con feritoie
    cyl("pietra", 0.0, 0.0, z0, z0 + 2.5, 1.25, 1.25, seg=8)
    cyl("ombra", 0.0, 0.0, z0 + 1.1, z0 + 1.9, 1.28, 1.28, seg=8)
    # pilastrini attorno alle aperture
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        cyl("pietra", 1.12 * math.cos(a), 1.12 * math.sin(a), z0 + 1.0, z0 + 2.0, 0.22, 0.22, seg=6)
    # cupolino conico + pinnacolo
    lathe("pietra", 0.0, 0.0, z0 + 2.5, [(0.0, 1.42), (0.25, 1.38), (1.75, 0.20), (2.25, 0.04)], seg=8)
    ball("statua", 0.0, z0 + 4.82, 0.0, 0.20, seg=6)


# ---- 1. Basilica di Santa Croce, Lecce ----------------------------------------------
SANTA_CROCE_POLY = [
    (-12.45, -30.13), (-13.35, -18.83), (-9.95, -18.63), (-11.55, 0.47),
    (-15.15, 0.17), (-17.65, 29.47), (-11.85, 29.97), (-12.05, 31.77),
    (-8.15, 32.17), (-4.15, 32.47), (-2.55, 32.07), (-1.05, 30.97),
    (-0.15, 29.37), (0.05, 28.57), (1.05, 16.97), (0.15, 16.87),
    (0.55, 11.57), (8.25, 12.27), (9.05, 2.57), (7.85, 2.37),
    (9.65, -18.43), (12.95, -18.23), (13.45, -23.33), (12.55, -24.03),
    (11.65, -25.33), (11.15, -27.13), (11.15, -28.13),
]


def lecce_santa_croce():
    # 1. Corpo della basilica fedele alla sagoma OSM di Lecce
    slab("zoccolo", SANTA_CROCE_POLY, 0.0, 1.5)
    slab("pietra", SANTA_CROCE_POLY, 1.5, 13.6)

    # 2. Facciata barocca esattamente sul fronte reale di Via Umberto I
    half = kit.set_frame((-12.45, -30.13), (11.15, -28.13))  # ~11.84 m
    W = half

    # Navata centrale rialzata + transetto + cupola ottagonale dietro la facciata
    box("pietra", -5.8, 5.8, 13.4, 20.6, -54.0, -0.6)
    wedge("pietra", -6.0, 6.0, [(-54.0, 20.6), (-54.0, 22.8), (-0.6, 22.8), (-0.6, 20.6)])
    # contrafforti laterali sulla navata
    for sy in (-10.0, -18.0, -26.0, -34.0, -42.0):
        for s in (-1, 1):
            box("pietra", s * 5.8, s * 7.2, 13.4, 18.2, sy - 0.7, sy + 0.7)
            box("pietra", s * 3.8, s * 5.85, 15.8, 18.6, sy - 1.2, sy + 1.2)
    # tamburo e cupola sopra l'incrocio del transetto
    cyl("pietra", 0.0, -38.0, 20.5, 25.4, 5.6, 5.6, seg=8)
    for k in range(8):
        a = k * math.pi / 4
        cx, cd = 5.45 * math.cos(a), -38.0 + 5.45 * math.sin(a)
        cyl("pietra", cx, cd, 20.6, 25.4, 0.36, 0.34, seg=6)
    lathe("pietra", 0.0, -38.0, 25.4, [
        (0.0, 5.85), (0.35, 5.65), (1.8, 5.15), (3.4, 3.95), (4.7, 2.25), (5.4, 1.05),
    ], seg=12)
    cyl("pietra", 0.0, -38.0, 30.7, 33.4, 1.15, 1.10, seg=8)
    lathe("pietra", 0.0, -38.0, 33.4, [(0.0, 1.28), (1.1, 0.25), (1.5, 0.05)], seg=8)

    # 3. Gradinata e basamento del fronte su Piazzetta Riccardi
    for step, (z0, z1, dd) in enumerate(((0.0, 0.24, 2.1), (0.24, 0.48, 1.55), (0.48, 0.72, 1.0))):
        box("basolato", -W - 0.3, W + 0.3, z0, z1, 0.0, dd)
    box("zoccolo", -W - 0.15, W + 0.15, 0.72, 1.6, -0.4, 0.45)

    # 4. Ordine inferiore (z = 1.6..11.4 m): 6 grandi colonne corinzie, 3 portali e 2 nicchie
    box("pietra", -W, W, 1.6, 11.4, -0.6, 0.25)
    for cx in (-10.6, -7.2, -3.3, 3.3, 7.2, 10.6):
        box("pietra", cx - 0.62, cx + 0.62, 0.72, 2.85, 0.20, 1.15)
        box("pietra", cx - 0.72, cx + 0.72, 2.65, 2.95, 0.20, 1.25)
        column(cx, 0.78, 2.95, 7.65, 0.42, 0.36, mat="pietra", seg=10)

    # Portale centrale trionfale con doppie colonne, portone in legno ben visibile e stemma
    box("pietra", -2.45, -1.55, 0.72, 6.8, 0.20, 0.78)
    box("pietra", 1.55, 2.45, 0.72, 6.8, 0.20, 0.78)
    box("pietra", -2.45, 2.45, 5.45, 6.8, 0.20, 0.78)
    box("ombra", -1.55, 1.55, 0.72, 5.45, 0.20, 0.42)
    box("legno", -1.42, 1.42, 0.72, 5.32, 0.35, 0.54)
    box("ferro", -0.05, 0.05, 0.72, 5.32, 0.52, 0.58)
    for sx in (-2.05, 2.05):
        column(sx, 0.96, 1.4, 5.4, 0.28, 0.24, mat="pietra", seg=8)
    box("pietra", -2.55, 2.55, 6.8, 7.45, 0.20, 1.25)
    # timpano spezzato + stemma centrale
    prism("pietra", [(-2.5, 7.45), (-0.7, 7.45), (-0.7, 8.65)], 0.25, 1.15)
    prism("pietra", [(0.7, 7.45), (2.5, 7.45), (0.7, 8.65)], 0.25, 1.15)
    disc("statua", 0.0, 8.35, 0.85, 0.35, 0.95, seg=10)
    arch_band("pietra", 0.0, 5.35, 1.65, 1.15, 0.32, 0.35, 0.88, n=12)

    # Due portali laterali (x = +-5.25) con portoni in legno a vista
    for sx in (-5.25, 5.25):
        box("pietra", sx - 1.35, sx - 0.92, 0.72, 5.45, 0.20, 0.64)
        box("pietra", sx + 0.92, sx + 1.35, 0.72, 5.45, 0.20, 0.64)
        box("pietra", sx - 1.35, sx + 1.35, 4.15, 5.45, 0.20, 0.64)
        box("ombra", sx - 0.92, sx + 0.92, 0.72, 4.15, 0.20, 0.38)
        box("legno", sx - 0.82, sx + 0.82, 0.72, 4.05, 0.32, 0.48)
        box("pietra", sx - 1.45, sx + 1.45, 5.45, 5.95, 0.22, 0.95)
        prism("pietra", [(sx - 1.45, 5.95), (sx + 1.45, 5.95), (sx, 7.05)], 0.25, 0.90)
        disc("statua", sx, 8.2, 0.72, 0.25, 0.65, seg=10)

    # Due nicchie esterne con statue di santi (x = +-8.9)
    for sx in (-8.9, 8.9):
        box("ombra", sx - 0.72, sx + 0.72, 3.2, 6.2, -0.10, 0.26)
        half_disc("ombra", sx, 6.2, 0.72, -0.10, 0.26, seg=8)
        arch_band("pietra", sx, 6.2, 0.95, 0.95, 0.25, 0.22, 0.58, n=10)
        box("pietra", sx - 0.95, sx + 0.95, 2.8, 3.25, 0.22, 0.72)
        kit.statue(sx, 3.25, 0.35, h=2.35)

    # 5. Grande trabeazione + celebre balaustra sorretta da 13 mensole/telamoni
    kit.entablature(-W - 0.2, W + 0.2, 12.25, 1.65, mat="pietra", dentil=True)
    # iscrizione sul fregio libero sotto le mensole (senza sovrapposizioni)
    kit.inscription("BASILICA DI SANTA CROCE", -6.2, 6.2, 10.95, 0.36, 0.48, mat="lettere")

    # 13 mensole/telamoni scolpiti sotto la balaustra (fascia alta z = 11.45..12.25)
    for i in range(13):
        tx = -10.8 + i * (21.6 / 12.0)
        box("statua", tx - 0.24, tx + 0.24, 11.45, 12.25, 0.55, 1.38)
        ball("statua", tx, 11.98, 1.32, 0.22, seg=6)
        box("pietra", tx - 0.30, tx + 0.30, 12.25, 12.55, 0.45, 1.55)
    # Piano del balcone e balaustra continua
    box("pietra", -W - 0.3, W + 0.3, 12.25, 12.65, 0.20, 1.62)
    box("pietra", -W - 0.25, W + 0.25, 13.75, 14.05, 1.10, 1.58)
    for i in range(29):
        bx = -11.2 + i * (22.4 / 28.0)
        if i % 7 == 0:
            box("pietra", bx - 0.32, bx + 0.32, 12.65, 14.10, 1.05, 1.60)
            lathe("statua", bx, 1.32, 14.10, [(0.0, 0.28), (0.35, 0.14), (0.75, 0.26), (1.15, 0.06)], seg=8)
        else:
            lathe("statua", bx, 1.34, 12.65, [(0.0, 0.12), (0.45, 0.18), (0.85, 0.10), (1.10, 0.13)], seg=6)

    # 6. Ordine superiore (z = 12.65..24.2 m): enorme rosone barocco, nicchie, volute laterali
    UW = 6.8
    box("pietra", -UW, UW, 12.65, 23.6, -0.7, 0.35)
    # Colonne binate dell'ordine superiore
    for cx in (-6.2, -4.1, 4.1, 6.2):
        box("pietra", cx - 0.52, cx + 0.52, 12.65, 14.5, 0.30, 1.05)
        column(cx, 0.72, 14.5, 7.6, 0.36, 0.31, mat="pietra", seg=10)
    # Due nicchie superiori con statue
    for sx in (-5.15, 5.15):
        box("ombra", sx - 0.58, sx + 0.58, 15.2, 18.2, 0.0, 0.36)
        half_disc("ombra", sx, 18.2, 0.58, 0.0, 0.36, seg=8)
        arch_band("pietra", sx, 18.2, 0.78, 0.78, 0.22, 0.32, 0.65, n=8)
        kit.statue(sx, 15.25, 0.44, h=2.15)

    # GRANDE ROSONE BAROCCO al centro (z = 18.4 m, r = 3.15 m)
    rz = 18.4
    disc("ombra", 0.0, rz, 3.05, 0.05, 0.36, seg=20)
    disc("vetrina", 0.0, rz, 2.35, 0.18, 0.40, seg=20)
    arch_band("pietra", 0.0, rz, 3.35, 3.35, 0.42, 0.35, 0.92, n=20, t0=0.0, t1=2 * math.pi)
    arch_band("statua", 0.0, rz, 2.95, 2.95, 0.34, 0.38, 1.02, n=20, t0=0.0, t1=2 * math.pi)
    arch_band("pietra", 0.0, rz, 2.45, 2.45, 0.24, 0.40, 0.85, n=20, t0=0.0, t1=2 * math.pi)
    arch_band("statua", 0.0, rz, 1.10, 1.10, 0.22, 0.42, 0.88, n=14, t0=0.0, t1=2 * math.pi)
    disc("statua", 0.0, rz, 0.45, 0.42, 0.92, seg=10)
    # 12 raggi/colonnette del rosone + lobature
    for k in range(12):
        a = 2 * math.pi * k / 12.0
        ca, sa = math.cos(a), math.sin(a)
        tube("statua", (0.42 * ca, rz + 0.42 * sa, 0.68), (2.38 * ca, rz + 2.38 * sa, 0.68), 0.09, 0.09, 6)
        ball("statua", 3.16 * ca, rz + 3.16 * sa, 0.98, 0.22, seg=6)
    # 2 putti/statue ai lati del rosone in basso
    for sx in (-2.95, 2.95):
        box("pietra", sx - 0.42, sx + 0.42, 14.3, 14.8, 0.35, 0.95)
        kit.statue(sx, 14.8, 0.65, h=1.55)

    # Volute laterali di raccordo (da x = +-6.8 a +-11.2)
    for s in (-1, 1):
        prism("pietra", [
            (s * 6.8, 13.6), (s * 11.2, 13.6), (s * 10.6, 15.6),
            (s * 8.8, 18.2), (s * 7.4, 21.0), (s * 6.8, 22.4),
        ], -0.4, 0.65)
        kit.spiral("statua", s * 10.2, 15.1, 1.25, 0.55, 0.95, s=s, turns=1.3, t=0.26)
        kit.spiral("statua", s * 7.55, 20.6, 0.95, 0.55, 0.95, s=-s, turns=1.2, t=0.22)
        # pinnacoli/obelischi laterali sul bordo della balaustra
        box("pietra", s * 10.9 - 0.55, s * 10.9 + 0.55, 13.6, 15.6, -0.2, 0.85)
        lathe("statua", s * 10.9, 0.35, 15.6, [(0.0, 0.46), (1.8, 0.14), (2.2, 0.04)], seg=6)

    # 7. Trabeazione superiore + timpano barocco + croce sommitale
    kit.entablature(-UW - 0.35, UW + 0.35, 24.3, 1.5, mat="pietra", dentil=True)
    # Timpano mistilineo barocco
    prism("pietra", [(-UW - 0.2, 24.3), (UW + 0.2, 24.3), (2.8, 27.6), (-2.8, 27.6)], -0.5, 0.85)
    half_disc("pietra", 0.0, 27.2, 3.25, -0.4, 0.95, seg=12)
    arch_band("statua", 0.0, 27.2, 3.45, 3.45, 0.35, 0.55, 1.15, n=12)
    disc("statua", 0.0, 26.2, 1.35, 0.70, 1.12, seg=12)
    # Piedistallo e croce sommitale
    box("pietra", -0.65, 0.65, 30.2, 31.3, -0.1, 0.85)
    box("ferro", -0.12, 0.12, 31.3, 33.6, 0.30, 0.46)
    box("ferro", -0.85, 0.85, 32.55, 32.80, 0.30, 0.46)
    # Pinnacoli agli angoli superiori
    for sx in (-UW, UW):
        lathe("statua", sx, 0.45, 24.3, [(0.0, 0.44), (0.6, 0.22), (1.3, 0.38), (2.2, 0.06)], seg=8)

    kit.build("lecce_santa_croce")


# ---- 2. Castello de' Monti, Corigliano d'Otranto ------------------------------------
def corigliano_castello():
    kit.set_origin(0.0, 0.0)

    # 1. Piazzale perimetrale e parapetto del fossato asciutto (fuori dall'ingombro dei 4 torrioni r=4.75 a +-13)
    ring_wall("basolato",
              [(-22.2, -22.2), (22.2, -22.2), (22.2, 22.2), (-22.2, 22.2)],
              [(-18.3, -18.3), (18.3, -18.3), (18.3, 18.3), (-18.3, 18.3)],
              0.0, 0.12)
    # parapetto basso lungo il fossato (interrotto davanti al ponte a -Y)
    for x0, x1 in ((-18.95, -3.4), (3.4, 18.95)):
        box("pietra", x0, x1, 0.12, 0.95, 18.3, 18.95)
    for s in (-1, 1):
        box("pietra", s * 18.3, s * 18.95, 0.12, 0.95, -18.95, 18.95)
    box("pietra", -18.95, 18.95, 0.12, 0.95, -18.95, -18.3)

    # 2. Corpo quadrangolare fortificato (26 x 26 m) con scarpa in carparo e toro marcapiano
    bot = [(-13.8, -13.8), (13.8, -13.8), (13.8, 13.8), (-13.8, 13.8)]
    top = [(-12.9, -12.9), (12.9, -12.9), (12.9, 12.9), (-12.9, 12.9)]
    tapered_wall("zoccolo", bot, top, 0.0, 3.8)
    slab("pietra", poly_offset(top, 0.25), 3.8, 4.35)  # toro marcapiano
    slab("pietra", top, 4.35, 12.2)

    # Cornicione a beccatelli / caditoie sui 4 lati (z = 12.2..13.8 m)
    slab("pietra", poly_offset(top, 0.45), 12.5, 13.8)
    for side in range(4):
        if side == 0:
            kit.set_frame((-12.9, -12.9), (12.9, -12.9))
        elif side == 1:
            kit.set_frame((12.9, -12.9), (12.9, 12.9))
        elif side == 2:
            kit.set_frame((12.9, 12.9), (-12.9, 12.9))
        else:
            kit.set_frame((-12.9, 12.9), (-12.9, -12.9))
        # beccatelli lungo tutta la cortina
        for bx in range(-8, 9, 2):
            box("pietra", bx - 0.24, bx + 0.24, 11.45, 12.55, 0.0, 0.52)
        # finestre rinascimentali sul piano nobile (sui 3 lati non barocchi)
        if side != 0:
            for wx in (-6.5, -2.2, 2.2, 6.5):
                window_frame(wx, 7.2, 9.6, 0.72, 0.0, "persiana", arched=False)

    # Piano attico residenziale arretrato (corte interna e tetto)
    kit.set_origin(0.0, 0.0)
    box("intonaco_panna", -9.8, 9.8, 13.6, 16.4, -9.8, 9.8)
    box("pietra", -10.05, 10.05, 16.2, 16.75, -10.05, 10.05)
    for wx in (-6.0, -2.0, 2.0, 6.0):
        window_frame(wx, 14.3, 15.8, 0.58, 9.8, "persiana")
        window_frame(wx, 14.3, 15.8, 0.58, -9.8, "persiana")

    # 3. Quattro grandi torrioni cilindrici d'angolo (scarpa, fusto, caditoie, parapetto)
    for tx, ty in ((-13.0, -13.0), (13.0, -13.0), (13.0, 13.0), (-13.0, 13.0)):
        kit.set_origin(tx, ty)
        lathe("zoccolo", 0.0, 0.0, 0.0, [(0.0, 4.75), (3.8, 4.15)], seg=14)
        lathe("pietra", 0.0, 0.0, 3.8, [(0.0, 4.35), (0.45, 4.35), (0.6, 4.05)], seg=14)
        cyl("pietra", 0.0, 0.0, 4.35, 12.6, 4.02, 3.96, seg=14)
        # beccatelli radiali + corona sommitale
        for k in range(12):
            a = 2 * math.pi * k / 12.0
            ca, sa = math.cos(a), math.sin(a)
            box("pietra", ca * 4.0 - 0.28, ca * 4.0 + 0.28, 11.7, 12.85, sa * 4.0 - 0.28, sa * 4.0 + 0.28)
        lathe("pietra", 0.0, 0.0, 12.6, [(0.0, 4.42), (1.55, 4.42), (1.75, 4.52), (2.25, 4.52)], seg=14)
        cyl("basolato", 0.0, 0.0, 14.0, 14.2, 3.95, 3.95, seg=12)
        # 4 cannoniere / feritoie scure per torrione
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            ca, sa = math.cos(a), math.sin(a)
            box("ombra", ca * 3.98 - 0.24, ca * 3.98 + 0.24, 7.4, 9.2, sa * 3.98 - 0.24, sa * 3.98 + 0.24)

    # 4. Celebre facciata barocca d'ingresso (1667, Francesco Trane) sul fronte -Y + ponte
    kit.set_frame((-12.9, -12.9), (12.9, -12.9))
    # Ponte in pietra sul fossato (d = 0..9.2 m)
    box("basolato", -3.0, 3.0, 0.0, 0.55, 0.0, 9.2)
    for sx in (-3.0, 2.55):
        box("pietra", sx, sx + 0.45, 0.55, 1.55, 0.4, 9.2)
        for bd in (2.5, 5.8, 8.9):
            box("pietra", sx - 0.08, sx + 0.53, 0.55, 1.75, bd - 0.30, bd + 0.30)
            ball("statua", sx + 0.22, 1.96, bd, 0.22, seg=6)

    # Avancorpo barocco centrale (x = -6.8..6.8, z = 0..14.6 m)
    box("pietra", -6.8, 6.8, 0.0, 13.8, -0.3, 0.72)
    # Portale ad arco bugnato con portone chiodato in legno ben davanti allo sfondo scuro
    box("ombra", -2.0, 2.0, 0.55, 4.65, 0.40, 0.76)
    half_disc("ombra", 0.0, 4.65, 2.0, 0.40, 0.76, seg=12)
    box("legno", -1.86, 1.86, 0.55, 4.55, 0.60, 0.86)
    half_disc("legno", 0.0, 4.55, 1.86, 0.60, 0.86, seg=12)
    box("ferro", -0.06, 0.06, 0.55, 6.4, 0.84, 0.90)
    arch_band("pietra", 0.0, 4.65, 2.50, 2.50, 0.52, 0.68, 1.25, n=12)
    for sx in (-3.1, 3.1):
        column(sx, 1.05, 0.55, 6.65, 0.36, 0.32, mat="pietra", seg=8)
    # Nicchie con statue allegoriche ai lati del portale
    for sx in (-5.1, 5.1):
        box("ombra", sx - 0.68, sx + 0.68, 2.8, 5.8, 0.35, 0.74)
        half_disc("ombra", sx, 5.8, 0.68, 0.35, 0.74, seg=8)
        arch_band("pietra", sx, 5.8, 0.90, 0.90, 0.24, 0.68, 1.02, n=8)
        kit.statue(sx, 2.85, 0.78, h=2.25)

    # Balcone barocco sopra il portale + grande stemma De' Monti + timpano
    kit.entablature(-7.0, 7.0, 8.25, 1.05, mat="pietra", dentil=True)
    kit.inscription("CASTELLO DE MONTI", -5.2, 5.2, 7.68, 0.34, 1.02, mat="lettere")
    box("pietra", -3.4, 3.4, 8.25, 8.60, 0.65, 1.85)
    box("pietra", -3.3, 3.3, 9.50, 9.73, 1.45, 1.80)
    for i in range(9):
        bx = -3.0 + i * 0.75
        lathe("statua", bx, 1.62, 8.60, [(0.0, 0.11), (0.45, 0.16), (0.90, 0.11)], seg=6)
    window_frame(0.0, 8.65, 11.55, 1.05, 0.72, "vetrina", arched=True)
    for sx in (-4.8, 4.8):
        window_frame(sx, 9.0, 11.4, 0.75, 0.72, "persiana", arched=True)
    # Grande stemma scolpito e balaustra di coronamento con statue
    disc("statua", 0.0, 13.0, 1.05, 0.72, 1.32, seg=10)
    kit.entablature(-7.1, 7.1, 14.3, 1.05, mat="pietra", dentil=True)
    for sx in (-6.2, -2.6, 2.6, 6.2):
        box("pietra", sx - 0.45, sx + 0.45, 14.3, 15.0, 0.45, 1.15)
        kit.statue(sx, 15.0, 0.80, h=1.85)
    box("pietra", -6.2, 6.2, 14.3, 14.95, 0.65, 0.95)

    kit.build("corigliano_castello")

    # Arredi CC0 all'ingresso del ponte
    lamp = kit.prop("street_lamp_01", 340)
    bench = kit.prop("painted_wooden_bench", 320)
    for sx in (-4.6, 4.6):
        kit.place(lamp, sx, -21.2, 0.12, rot=0.0, scale=1.2)
    for sx in (-9.2, 9.2):
        kit.place(bench, sx, -20.6, 0.12, rot=0.0)


# ---- 3. Convento degli Agostiniani + Piazza della Pizzica, Melpignano ---------------
def melpignano_convento():
    # Nota: con kit.set_origin(0, 0), +d punta verso -Y (piazza) e -d verso +Y (dietro la facciata)
    kit.set_origin(0.0, 0.0)

    # 1. Grande piazzale in basolato della Notte della Taranta (world y = -22..4 -> d = -4..22)
    box("basolato", -24.0, 22.0, 0.0, 0.08, -4.0, 22.0)
    # muretti bassi in pietra leccese ai bordi laterali della piazza
    box("pietra", -24.2, -23.6, 0.0, 0.72, -2.0, 22.0)
    box("pietra", 21.6, 22.2, 0.0, 0.72, -2.0, 22.0)

    # 2. Chiesa Barocca degli Agostiniani sul lato destro (world x = 5..19, y = 2..26 -> d = -26..-2)
    box("zoccolo", 5.0, 19.0, 0.0, 1.3, -26.0, -2.0)
    box("pietra", 5.0, 19.0, 1.3, 14.2, -26.0, -2.0)
    wedge("pietra", 5.0, 19.0, [(-26.0, 14.2), (-26.0, 15.8), (-2.0, 15.8), (-2.0, 14.2)])
    # Facciata barocca rivolta a -Y (y = 2.0, +d verso piazza)
    kit.set_frame((5.0, 2.0), (19.0, 2.0))  # centro x=0 -> world x=12, half=7.0
    for step, (z0, z1, dd) in enumerate(((0.08, 0.28, 1.8), (0.28, 0.48, 1.25), (0.48, 0.68, 0.70))):
        box("basolato", -7.2, 7.2, z0, z1, 0.0, dd)
    # Ordine inferiore (z = 0.68..9.2 m)
    for px in (-6.4, -5.2, -2.5, 2.5, 5.2, 6.4):
        box("pietra", px - 0.36, px + 0.36, 0.68, 8.8, 0.0, 0.45)
        box("pietra", px - 0.46, px + 0.46, 0.68, 1.65, 0.0, 0.58)
        box("pietra", px - 0.46, px + 0.46, 8.45, 8.85, 0.0, 0.60)
    # Portale barocco centrale con stipiti + portone in legno ben visibile
    box("pietra", -1.95, -1.45, 0.68, 5.15, 0.0, 0.54)
    box("pietra", 1.45, 1.95, 0.68, 5.15, 0.0, 0.54)
    box("pietra", -1.95, 1.95, 4.65, 5.15, 0.0, 0.54)
    box("ombra", -1.45, 1.45, 0.68, 4.65, 0.0, 0.22)
    box("legno", -1.35, 1.35, 0.68, 4.55, 0.14, 0.34)
    box("pietra", -2.15, 2.15, 5.15, 5.65, 0.0, 0.85)
    prism("pietra", [(-2.1, 5.65), (-0.5, 5.65), (-0.5, 6.75)], 0.05, 0.78)
    prism("pietra", [(0.5, 5.65), (2.1, 5.65), (0.5, 6.75)], 0.05, 0.78)
    disc("statua", 0.0, 6.65, 0.72, 0.10, 0.65, seg=10)
    # Due nicchie laterali con statue
    for sx in (-3.85, 3.85):
        box("ombra", sx - 0.58, sx + 0.58, 2.5, 5.2, -0.04, 0.12)
        half_disc("ombra", sx, 5.2, 0.58, -0.04, 0.12, seg=8)
        arch_band("pietra", sx, 5.2, 0.78, 0.78, 0.22, 0.06, 0.44, n=8)
        kit.statue(sx, 2.55, 0.28, h=2.0)

    kit.entablature(-7.2, 7.2, 10.0, 1.2, mat="pietra", dentil=True)
    kit.inscription("CONVENTO DEGLI AGOSTINIANI", -5.6, 5.6, 9.35, 0.34, 0.48, mat="lettere")

    # Ordine superiore (x = -4.2..4.2, z = 10.0..16.2 m) + volute + timpano
    box("pietra", -4.2, 4.2, 10.0, 16.0, -0.4, 0.20)
    for px in (-3.7, -2.7, 2.7, 3.7):
        box("pietra", px - 0.32, px + 0.32, 10.0, 15.8, 0.15, 0.55)
    window_frame(0.0, 11.4, 14.3, 1.05, 0.20, "vetrina", arched=True)
    for s in (-1, 1):
        prism("pietra", [(s * 4.2, 10.0), (s * 6.8, 10.0), (s * 6.0, 12.2), (s * 4.2, 15.2)], -0.2, 0.42)
        kit.spiral("statua", s * 6.1, 11.2, 0.85, 0.35, 0.65, s=s, turns=1.2, t=0.20)
        lathe("statua", s * 6.65, 0.30, 10.0, [(0.0, 0.36), (1.3, 0.12), (1.6, 0.04)], seg=6)
    kit.entablature(-4.4, 4.4, 16.8, 0.95, mat="pietra", dentil=True)
    prism("pietra", [(-4.4, 16.8), (4.4, 16.8), (0.0, 19.3)], -0.3, 0.55)
    box("ferro", -0.10, 0.10, 19.3, 21.1, 0.18, 0.30)
    box("ferro", -0.65, 0.65, 20.25, 20.45, 0.18, 0.30)

    # Campanile a vela salentino sul fianco destro della chiesa
    box("pietra", 5.2, 8.0, 14.0, 19.2, -5.8, -4.6)
    for bx in (5.95, 7.25):
        box("ombra", bx - 0.42, bx + 0.42, 15.2, 17.6, -5.9, -4.5)
        lathe("bronzo", bx, -5.2, 16.0, [(0.0, 0.34), (0.25, 0.22), (0.75, 0.18), (0.90, 0.06)], seg=8)
    prism("pietra", [(5.0, 19.2), (8.2, 19.2), (6.6, 20.8)], -5.9, -4.5)

    # 3. Ala del Convento a sinistra (x = -22..5, y = 2..15) con porticato ad archi
    kit.set_frame((-22.0, 2.0), (5.0, 2.0))  # lunghezza 27 m -> x in -13.5..13.5
    # Corpo retrostante al porticato
    box("intonaco_panna", -13.5, 13.5, 0.08, 10.1, -13.0, -2.4)
    # Piano superiore aggettante sopra il loggiato (z = 4.6..10.1 m)
    box("intonaco_panna", -13.5, 13.5, 4.6, 10.1, -2.4, 0.0)
    box("pietra", -13.6, 13.6, 4.45, 4.95, -0.2, 0.35)   # fascia marcapiano
    kit.entablature(-13.6, 13.6, 10.65, 0.85, mat="pietra", dentil=True)
    box("pietra", -13.6, 13.6, 10.65, 11.2, -0.2, 0.25)  # parapetto lastrico solare
    box("basolato", -13.4, 13.4, 10.1, 10.3, -12.8, 0.0)

    # 6 grandi archi del porticato a piano terra (x = -13.5..13.5, passo 4.5 m)
    for i in range(7):
        px = -13.5 + i * 4.5
        box("zoccolo", px - 0.55, px + 0.55, 0.08, 0.95, -0.4, 0.35)
        box("pietra", px - 0.45, px + 0.45, 0.95, 3.15, -0.35, 0.25)
        box("pietra", px - 0.54, px + 0.54, 3.05, 3.30, -0.42, 0.34)
    for i in range(6):
        cx = -11.25 + i * 4.5
        arch_band("pietra", cx, 3.15, 1.95, 1.35, 0.42, -0.35, 0.25, n=10)
        # pennacchi tra gli archi
        box("pietra", cx - 2.25, cx + 2.25, 4.15, 4.65, -0.35, 0.22)
        # porta ad arco sul muro interno del chiostro
        box("legno", cx - 0.75, cx + 0.75, 0.08, 2.75, -2.45, -2.25)
        # finestra del piano superiore in asse con ogni arcata
        window_frame(cx, 5.9, 8.3, 0.72, 0.0, "persiana", arched=False)

    # 4. Palco della pizzica sulla piazza (world x = -8, y = -9.5; +d = -Y = fronte verso pubblico)
    kit.set_origin(-8.0, -9.5)
    box("legno", -6.5, 6.5, 0.08, 1.15, -3.5, 3.5)
    box("ferro", -6.6, 6.6, 0.08, 1.18, 3.45, 3.60)
    # scaletta frontale (verso +d = -Y)
    for s in range(4):
        box("legno", -1.4, 1.4, 0.08 + s * 0.27, 0.35 + s * 0.27, 3.5, 4.6 - s * 0.28)
    # 4 tralicci + tettoia con fascia scura leggibile per "NOTTE DELLA TARANTOLA"
    for tx in (-6.2, 6.2):
        for td in (-3.2, 3.2):
            box("ferro", tx - 0.16, tx + 0.16, 1.15, 6.4, td - 0.16, td + 0.16)
    box("tenda_rossa", -6.4, 6.4, 5.85, 6.55, -3.4, 3.4)
    box("insegna", -6.45, 6.45, 5.45, 6.50, 3.35, 3.55)
    kit.inscription("NOTTE DELLA TARANTOLA", -5.6, 5.6, 5.98, 0.42, 3.58, mat="lettere_oro")
    # casse audio ai lati del palco
    for sx in (-5.3, 5.3):
        box("ferro", sx - 0.6, sx + 0.6, 1.15, 2.75, 1.9, 2.9)

    kit.build("melpignano_convento")

    # Arredi CC0 sul piazzale
    lamp = kit.prop("street_lamp_01", 340)
    bench = kit.prop("painted_wooden_bench", 320)
    plant = kit.prop("potted_plant_02", 280)
    for lx in (-20.0, -8.0, 4.0, 18.0):
        kit.place(lamp, lx, -18.5, 0.08, scale=1.2)
    for bx in (-15.0, 11.0):
        kit.place(bench, bx, -17.5, 0.08, rot=0.0)
    for sx in (8.5, 15.5):
        kit.place(plant, sx, -0.5, 0.08, scale=1.4)


# ---- 4. Castello di Copertino (1540, Evangelista Menga) -----------------------------
COPERTINO_POLY = [
    (67.37, -29.89), (48.77, -2.89), (38.67, -5.29), (23.47, 34.61),
    (32.17, 39.01), (25.17, 75.71), (-3.43, 54.21), (-1.43, 47.81),
    (-9.63, 42.91), (-46.63, 20.71), (-51.43, 29.41), (-78.53, 21.41),
    (-54.93, 0.11), (-48.43, 2.91), (-22.23, -39.09), (-28.83, -42.69),
    (-21.53, -72.09), (-2.63, -51.99), (-6.43, -44.29), (32.77, -26.09),
    (35.77, -32.89),
]
COPERTINO_BASTION_TIPS = [
    (67.37, -29.89), (25.17, 75.71), (-78.53, 21.41), (-21.53, -72.09),
]


def copertino_castello():
    # 1. Fortezza stellare a 4 bastioni a lancia sui 21 vertici OSM reali
    outer_bot = poly_offset(COPERTINO_POLY, 1.8)
    outer_toro = poly_offset(COPERTINO_POLY, 0.35)
    inner_parapet = poly_offset(COPERTINO_POLY, -1.2)

    # Scarpa inclinata in carparo/tufo (z = 0..4.4 m)
    tapered_wall("zoccolo", outer_bot, COPERTINO_POLY, 0.0, 4.4)
    # Toro marcapiano continuo attorno a tutti e 4 i bastioni
    slab("pietra", outer_toro, 4.4, 5.05)
    # Cortine e bastioni verticali in pietra leccese (z = 5.05..11.8 m)
    slab("pietra", COPERTINO_POLY, 5.05, 11.8)
    # Piano camminamenti di ronda in basolato + parapetto perimetrale (z = 11.8..13.2 m)
    slab("basolato", inner_parapet, 11.75, 11.95)
    ring_wall("pietra", poly_offset(COPERTINO_POLY, 0.25), inner_parapet, 11.8, 13.25)

    # 2. 4 Garitte angolari in pietra leccese sulle punte dei 4 bastioni a lancia
    for tx, ty in COPERTINO_BASTION_TIPS:
        # leggero rientro verso l'interno così la garitta poggia bene sulla punta
        ln = math.hypot(tx, ty)
        sentry_garitta(tx * (1.0 - 2.2 / ln), ty * (1.0 - 2.2 / ln), 12.2)

    # 3. Ali rinascimentali interne attorno alla corte + Maschio Angioino (torre centrale)
    kit.set_origin(0.0, 0.0)
    # Ali residenziali sopraelevate rispetto al camminamento (z = 11.8..16.2 m)
    ring_wall("intonaco_panna",
              [(-24.0, -20.0), (20.0, -20.0), (20.0, 22.0), (-24.0, 22.0)],
              [(-16.0, -12.0), (12.0, -12.0), (12.0, 14.0), (-16.0, 14.0)],
              11.8, 15.8)
    ring_wall("pietra",
              [(-24.3, -20.3), (20.3, -20.3), (20.3, 22.3), (-24.3, 22.3)],
              [(-15.8, -11.8), (11.8, -11.8), (11.8, 13.8), (-15.8, 13.8)],
              15.7, 16.35)
    # Finestre sulle 4 facciate delle ali superiori
    for side_a, side_b in (
        ((-24.0, -20.0), (20.0, -20.0)),
        ((20.0, -20.0), (20.0, 22.0)),
        ((20.0, 22.0), (-24.0, 22.0)),
        ((-24.0, 22.0), (-24.0, -20.0)),
    ):
        half = kit.set_frame(side_a, side_b)
        for wx in (-12.0, -6.0, 0.0, 6.0, 12.0):
            if abs(wx) < half - 2.5:
                window_frame(wx, 12.8, 14.9, 0.72, 0.0, "persiana")

    # Maschio Angioino (grande torre quadrata medievale che svetta sopra i bastioni, z = 11.8..25.5 m)
    kit.set_origin(6.0, -2.0)
    box("pietra", -7.2, 7.2, 11.8, 23.6, -7.2, 7.2)
    box("pietra", -7.6, 7.6, 23.6, 25.4, -7.6, 7.6)  # coronamento aggettante
    # beccatelli e merlatura del maschio
    for s in (-1, 1):
        for bx in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0):
            box("pietra", bx - 0.35, bx + 0.35, 22.6, 23.65, s * 7.2, s * 7.75)
            box("pietra", s * 7.2, s * 7.75, 22.6, 23.65, bx - 0.35, bx + 0.35)
        for mx in (-6.0, -2.0, 2.0, 6.0):
            box("pietra", mx - 0.9, mx + 0.9, 25.4, 26.6, s * 7.0, s * 7.65)
            box("pietra", s * 7.0, s * 7.65, 25.4, 26.6, mx - 0.9, mx + 0.9)
    # feritoie e finestre sul maschio
    for s in (-1, 1):
        window_frame(0.0, 18.2, 20.4, 0.85, s * 7.2, "ombra", arched=True)
    # torretta di vedetta sommitale
    box("pietra", -2.2, 2.2, 25.4, 28.4, -2.2, 2.2)
    box("pietra", -2.4, 2.4, 28.4, 28.9, -2.4, 2.4)

    # 4. Portale trionfale rinascimentale (1540) + ponte in pietra sulla cortina NW
    # Allineato al percorso pedonale OSM (-9.63, 42.91) -> (-16.63, 55.91)
    half_c = kit.set_frame((-9.63, 42.91), (-46.63, 20.71))  # half ~21.55 m; il vertice (-9.63,42.91) e' a x = -half_c
    px = -half_c + 4.8  # vicino al punto esatto d'ingresso del sentiero OSM
    # Ponte ad archi sul fossato (d = 0..14.5 m)
    box("basolato", px - 2.9, px + 2.9, 0.0, 0.75, 0.0, 14.5)
    for sx in (px - 2.9, px + 2.4):
        box("pietra", sx, sx + 0.50, 0.75, 1.85, 0.5, 14.5)
        for bd in (3.5, 8.5, 13.8):
            box("pietra", sx - 0.08, sx + 0.58, 0.75, 2.05, bd - 0.35, bd + 0.35)
            ball("statua", sx + 0.25, 2.28, bd, 0.24, seg=6)
    # Portale catalano-rinascimentale (ricco arco di trionfo in pietra leccese con portone in legno visibile)
    box("pietra", px - 5.2, px + 5.2, 0.0, 11.4, -0.5, 1.35)
    box("ombra", px - 2.1, px + 2.1, 0.75, 5.05, 1.0, 1.40)
    half_disc("ombra", px, 5.05, 2.1, 1.0, 1.40, seg=12)
    box("legno", px - 1.92, px + 1.92, 0.75, 4.92, 1.24, 1.50)
    half_disc("legno", px, 4.92, 1.92, 1.24, 1.50, seg=12)
    box("ferro", px - 0.06, px + 0.06, 0.75, 6.8, 1.48, 1.55)
    arch_band("pietra", px, 5.05, 2.75, 2.75, 0.65, 1.25, 1.90, n=12)
    for sx in (px - 3.6, px + 3.6):
        column(sx, 1.72, 0.75, 7.6, 0.42, 0.36, mat="pietra", seg=8)
    # Rilievi, stemmi e fastigio del portale
    kit.entablature(px - 5.4, px + 5.4, 9.5, 1.2, mat="pietra", dentil=True)
    kit.inscription("CASTELLO DI COPERTINO", px - 4.5, px + 4.5, 8.85, 0.38, 1.88, mat="lettere")
    disc("statua", px, 10.6, 1.10, 1.25, 1.85, seg=10)
    for sx in (px - 3.4, px + 3.4):
        disc("statua", sx, 10.5, 0.68, 1.25, 1.72, seg=8)
    prism("pietra", [(px - 4.8, 11.4), (px + 4.8, 11.4), (px, 13.4)], 0.5, 1.55)

    kit.build("copertino_castello")


WHAT = {
    "lecce_santa_croce": lecce_santa_croce,
    "corigliano_castello": corigliano_castello,
    "melpignano_convento": melpignano_convento,
    "copertino_castello": copertino_castello,
}

name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
